"""coat_hot_wax_art: the paintings of HOT WAX's second coat. The wax got out of the presses: it drips, it grew eyes, and every line in the factory
is a groove. One rule makes the whole style: a creature is flat glossy wax with a black edge, and the grooves of the wall bend round it like the
grooves of a record round a hole. No dots, no hatching. Every painting is drawn in meters, as you stand in front of it (coat_ink)."""
import functools
import math

import numpy as np
from PIL import Image, ImageChops

from coat_ink import BLACK, Ink, oval, smooth, tube

PINK, YELLOW, ORANGE, BLUE, AQUA, LIME, GRAPE, RED, MILK, MINT = "#ff2f8e", "#ffe01a", "#ff7414", "#2a74ff", "#18d8e0", "#a6f01e", "#8f46f0", "#f0223a", "#fff6ee", "#5cf0b0"
DARK = {PINK: "#a80e5c", YELLOW: "#f08a0a", ORANGE: "#b8300e", BLUE: "#1430a8", AQUA: "#0c7a9e", LIME: "#3f9a12", GRAPE: "#4a1a9e", RED: "#7a0a2e", MILK: "#c9a8d8", MINT: "#149a78"}
W1, SHADE, GROOVE = "#ffffff", "#a8708c", "#d9a0b8"                                    # SHADE, GROOVE: printed on white strips, they turn into a warmer, darker shade of the room's own wax
KEY = (3, 251, 7)                                                                      # "nothing here": the grooves will fill it


# ================================================================================================= grooves
def dist(b, mask, per=None, g=32.0, both=False):
    """Meters from every point to the edge of the mask, negative inside."""
    w, h = max(12, int(b.w * g)), max(12, int(b.h * g)); a = np.asarray(mask.resize((w, h), Image.BILINEAR), np.float32) > 127; x, y = (np.arange(w) + 0.5) / w * b.w, b.h - (np.arange(h) + 0.5) / h * b.h; e = np.zeros_like(a)
    d = a[1:] != a[:-1]; e[1:] |= d; e[:-1] |= d; d = a[:, 1:] != a[:, :-1]; e[:, 1:] |= d; e[:, :-1] |= d; e &= a; j, i = np.nonzero(e)
    if not len(j):
        return np.full((b.H, b.W), 99.0, np.float32)
    P = np.stack([x[i], y[j]], 1).astype(np.float32); P = np.concatenate([P + [s, 0] for s in (-per, 0, per)]).astype(np.float32) if per else P; P = np.concatenate([P + np.float32([0, s]) for s in (-b.h, 0, b.h)]) if both else P; P = P[:: max(1, len(P) // 2600)]; X, Y = np.meshgrid(x, y); Q = np.stack([X.ravel(), Y.ravel()], 1).astype(np.float32); out = np.empty(len(Q), np.float32)
    for s in range(0, len(Q), 4000):
        q = Q[s:s + 4000]; out[s:s + 4000] = np.sqrt(((q[:, None] - P[None]) ** 2).sum(2).min(1))
    D = np.where(a, -out.reshape(h, w), out.reshape(h, w)); return np.asarray(Image.fromarray(D.astype(np.float32), "F").resize((b.W, b.H), Image.BICUBIC))


def rings(b, D, step, share, start=0.0, far=None):
    """Lines of equal distance, `share` of `step` wide."""
    f = (D - start) / step; q = np.abs((f - share / 2 + 0.5) % 1.0 - 0.5); m = np.clip((share / 2 - q) * step * b.kx + 0.5, 0, 1) * (D > start - 0.01)
    if far is not None:
        m = m * (D < far)
    return Image.fromarray((m * 255).astype(np.uint8))


def field(b, back, line, step=0.36, share=0.40, start=0.16, per=None, warp=0.05, seed=3, both=False):
    """Everything still in the KEY color becomes wall: grooves that run round whatever was painted."""
    a = np.asarray(b.im); m = Image.fromarray(((a != np.array(KEY, np.uint8)).any(2) * 255).astype(np.uint8)); D = dist(b, m, per, both=both).copy(); y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); x /= b.kx; y /= b.ky; k = 2 * math.pi / (per or b.w)
    D += warp * (np.sin(x * k * 2 + 1.3 * np.sin(y * (2 * math.pi / b.h if both else 1.7)) + seed) + np.sin(y * (2 * math.pi / b.h if both else 2.1) + 1.7 * np.sin(x * k) + 2 * seed)) * np.clip(D / 0.6, 0, 1)
    im = Image.new("RGB", (b.W, b.H), b.col(back)); im.paste(b.col(line), (0, 0, b.W, b.H), rings(b, D, step, share, start)); im.paste(b.im, (0, 0), m); b.im = im


def hot(back, line, step=0.36, share=0.40, skirt=True, **kw):
    """The frame of a wall painting."""
    def deco(f):
        def g(b):
            b.im.paste(KEY, (0, 0, b.W, b.H)); f(b); field(b, back, line, step, share, **kw)
            if skirt:                                                        # the black foot of the wall runs on under the picture
                x = np.linspace(-0.1, b.w + 0.1, int(b.w * 5)); b.fill(np.concatenate([[(-0.1, -0.1)], np.stack([x, 0.20 + 0.05 * np.sin(x * 4.1) + 0.03 * np.sin(x * 9.7)], 1), [(b.w + 0.1, -0.1)]]), BLACK, 0)
        return functools.wraps(f)(g)
    return deco


# ================================================================================================= wax
def wax(b, pts, color, line=0.09, n=3, step=0.17, share=0.42, ang=-55, sm=True, dark=None):
    """A lump of wax: flat color, a few grooves along the edge on the side that lies in the shadow."""
    q = smooth(pts, 10) if sm else np.asarray(pts, float); m = b.fill(q, color, 0); dark = dark or DARK.get(color, "#5a4a60")
    if n:
        D = dist(b, ImageChops.invert(m)); u = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]); s = q @ u; y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); t = ((x / b.kx) * u[0] + (b.h - y / b.ky) * u[1] - s.min()) / max(np.ptp(s), 1e-6)
        f = D / step; w = np.clip((t - 0.34) * 1.9, 0, 1) * share; r = np.abs((f % 1.0) - 0.5); k = np.clip((w / 2 - r) * step * b.kx + 0.5, 0, 1) * (f < n) * (w > 0.02) * (D > 0); b.lay(ImageChops.multiply(m, Image.fromarray((k * 255).astype(np.uint8))), dark)
    if line:
        b.stroke(np.concatenate([q, q[:1]]), line, wob=0.25)
    return q


def limb(b, pts, widths, color, n=2, **kw):
    return wax(b, tube(pts, widths), color, sm=False, n=n, **kw)


def shine(b, pts, w=0.10, color=W1):
    b.stroke(smooth(pts, 8, False) if len(pts) > 2 else pts, w, color, 0.1, taper=True)


def drips(x0, x1, y, lens, up=0.5):
    """The outline of a lip of wax: from (x0, y + up) to (x1, y + up), with one finger hanging down for every length."""
    n = len(lens); w = (x1 - x0) / n; q = [(x0, y + up), (x1, y + up), (x1, y + 0.02)]
    for i in range(n - 1, -1, -1):
        c, h, d = x0 + (i + 0.5) * w, 0.27 * w, max(lens[i], 0.06); q += [(c + h * 1.05, y - 0.35 * min(d, 0.5)), (c + h * 1.12, y - d + h * 0.6), (c, y - d - h * 0.45), (c - h * 1.12, y - d + h * 0.6), (c - h * 1.05, y - 0.35 * min(d, 0.5))]
        q += [(x0 + i * w, y + 0.06)] if i else [(x0, y + 0.02)]
    top, rest = q[:2], q[2:]; return np.concatenate([top, smooth(rest, 8, False)])


def record(b, x, y, r, label=PINK, ry=None, turn=0.0, rings_=4, gloss=True, hole=True, line=0, ink=BLACK):
    """The real thing."""
    ry = r if ry is None else ry; b.disc(x, y, r, ink, line, ry=ry, turn=turn)
    for i in range(rings_):
        k = 0.90 - i * 0.135; q = oval(x, y, r * k, ry * k, turn); b.stroke(np.concatenate([q, q[:1]]), max(r * 0.028, 0.012), "#4c4658", 0)
        if gloss:
            for a in (35, 215):
                b.stroke(oval(x, y, r * k, ry * k, turn, 12, a - 13 + 3 * i, a + 13 - 2 * i), max(r * 0.05, 0.016), W1, 0, taper=True)
    b.disc(x, y, r * 0.36, label, r * 0.03, ry=ry * 0.36, turn=turn)
    if hole:
        b.disc(x, y, r * 0.055, BLACK, 0, ry=ry * 0.055)


def eye(b, x, y, r, label=PINK, look=(0.0, 0.0), lid=0.0, lidc=BLACK, turn=0.0, ball=W1):
    """Everybody here has records for pupils."""
    b.disc(x, y, r, ball, r * 0.15); ix, iy = x + look[0] * r * 0.38, y + look[1] * r * 0.38; m = b.mask(oval(x, y, r * 0.95)); keep = b.clip; b.clip = m if keep is None else ImageChops.multiply(m, keep)
    b.disc(ix, iy, r * 0.62, BLACK, 0); q = oval(ix, iy, r * 0.46); b.stroke(np.concatenate([q, q[:1]]), r * 0.035, "#6a6478", 0); b.disc(ix, iy, r * 0.27, label, 0); b.disc(ix, iy, r * 0.075, BLACK, 0); b.stroke(oval(ix, iy, r * 0.48, None, 0, 10, 28, 72), r * 0.10, W1, 0)
    if lid:
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); y0 = r * (1 - 2 * lid); b.fill([(x + a * c - e * s, y + a * s + e * c) for a, e in ((-1.3 * r, y0), (1.3 * r, y0), (1.3 * r, 1.5 * r), (-1.3 * r, 1.5 * r))], lidc, r * 0.13)
    b.clip = keep; q = oval(x, y, r); b.stroke(np.concatenate([q, q[:1]]), r * 0.15)


def sleep(b, x, y, r, w=0.09, up=False):
    q = oval(x, y, r, r * 0.6, 0, 12, 0 if up else 180, 180 if up else 360); b.stroke(q, w)


def maw(b, x, y, w, h, teeth=6, tongue=PINK, curve=0.35, tooth=W1, low=0, turn=0.0):
    """A wide open mouth with teeth like piano keys."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); T = lambda q: [(x + a * c - e * s, y + a * s + e * c) for a, e in q]                   # noqa: E731
    top = lambda u: h * (curve * u * u * 0.9)                                                                                                                 # noqa: E731
    q = smooth(T([(-w / 2, top(-1)), (-w / 4, top(-0.5)), (0, 0), (w / 4, top(0.5)), (w / 2, top(1)), (w * 0.40, -h * 0.45), (w * 0.16, -h * 0.92), (-w * 0.16, -h * 0.92), (-w * 0.40, -h * 0.45)]), 8); m = b.fill(q, BLACK, 0.08); keep = b.clip; b.clip = m if keep is None else ImageChops.multiply(m, keep)
    if tongue:
        b.disc(*T([(0, -h * 0.86)])[0], w * 0.27, tongue, 0, ry=h * 0.34, turn=turn); b.stroke(T([(0, -h * 0.62), (0, -h * 0.98)]), 0.05, DARK.get(tongue, BLACK), 0)
    for i in range(teeth):
        u = (i + 0.5) / teeth * 2 - 1; g = w / teeth * 0.45; a = u * w / 2; t = top(u); d = h * 0.30; b.fill(T([(a - g, t + 0.1), (a + g, t + 0.1), (a + g, t - d * 0.8), (a + g * 0.7, t - d), (a - g * 0.7, t - d), (a - g, t - d * 0.8)]), tooth, 0)
    for i in range(low):
        u = (i + 0.5) / low * 1.2 - 0.6; g = w / low * 0.22; a = u * w / 2; t = -h * (0.92 - 0.25 * u * u); b.fill(T([(a - g, t - 0.1), (a + g, t - 0.1), (a + g, t + h * 0.2), (a - g, t + h * 0.2)]), tooth, 0)
    b.clip = keep; b.stroke(np.concatenate([q, q[:1]]), 0.09)


def shoe(b, x, y, d=1, k=0.4, color=YELLOW):
    """A fat boot with a wax sole."""
    f = lambda q: [(x + d * a * k, y + e * k) for a, e in q]                                                                                                 # noqa: E731
    b.fill(smooth(f([(-0.45, 0.35), (-0.5, -0.4), (0.5, -0.45), (1.35, -0.4), (1.25, 0.1), (0.75, 0.25), (0.45, 0.4)]), 6), color, 0.075); b.fill(f([(-0.6, -0.62), (1.45, -0.62), (1.45, -0.34), (-0.6, -0.34)]), BLACK, 0)


# ================================================================================================= the cellar
@hot("#ff9a1f", "#f0481e")
def candle(b):
    """Ash pit: he burns the midnight wax and sleeps through it. His flame does not."""
    wax(b, [(0.5, 0.1), (0.8, 0.62), (2.0, 0.72), (4.0, 0.72), (5.1, 0.66), (5.6, 0.1)], MILK); wax(b, [(2.05, 0.35), (2.0, 1.6), (2.05, 2.75), (2.4, 3.05), (3.6, 3.05), (3.95, 2.75), (4.0, 1.6), (3.95, 0.35)], MILK, n=4)
    wax(b, drips(1.92, 4.08, 2.62, [0.9, 0.35, 0.2, 0.6, 1.25], 0.42), PINK, n=0); shine(b, [(2.25, 2.85), (3.0, 2.92), (3.6, 2.86)], 0.08)
    for e in (-1, 1):
        sleep(b, 3.0 + e * 0.42, 1.95, 0.25, 0.09); limb(b, [(3 + e * 0.95, 1.7), (3 + e * 1.55, 1.25), (3 + e * 1.35, 0.72)], [0.24, 0.2, 0.26], MILK, 1)
    b.disc(3.05, 1.42, 0.17, BLACK, 0, ry=0.22); b.disc(3.75, 1.55, 0.30, AQUA, 0.05); shine(b, [(3.62, 1.70), (3.72, 1.76)], 0.06)
    wax(b, [(3.05, 4.42), (3.35, 3.95), (3.72, 3.65), (3.6, 3.1), (3.0, 2.92), (2.4, 3.1), (2.3, 3.62), (2.62, 3.75), (2.7, 4.1)], YELLOW, n=1); eye(b, 2.78, 3.48, 0.20, RED, (0.3, -0.3)); eye(b, 3.25, 3.50, 0.20, RED, (0.3, -0.3)); b.stroke(smooth([(2.7, 3.18), (3.0, 3.08), (3.35, 3.2)], 6, False), 0.06)


@hot("#a884ff", "#6a3ae8", skirt=False)
def bat(b):
    """Record crypt, on the ceiling: what flies when a record breaks in two."""
    for e in (-1, 1):
        x = 3.75 + e * 1.9; record(b, x, 2.35, 1.80, YELLOW, rings_=5)
        for i, (u, v, r) in enumerate(((-1.35, -1.55, 0.62), (-0.25, -1.95, 0.66), (0.95, -1.65, 0.70))):
            b.disc(x + e * -u, 2.35 + v, r, KEY_, 0)
        b.stroke(smooth([(x + e * 0.0, 4.15), (x + e * 0.35, 4.32), (x + e * 0.5, 4.1)], 5, False), 0.10)
    wax(b, [(3.75, 3.3), (4.35, 3.1), (4.55, 2.2), (4.2, 1.2), (3.75, 0.85), (3.3, 1.2), (2.95, 2.2), (3.15, 3.1)], PINK)
    for e in (-1, 1):
        wax(b, [(3.75 + e * 0.15, 3.1), (3.75 + e * 0.72, 4.0), (3.75 + e * 0.68, 2.85)], PINK, n=0); eye(b, 3.75 + e * 0.33, 2.55, 0.30, AQUA, (-e * 0.3, -0.2), 0.25, PINK, -e * 12); b.stroke([(3.75 + e * 0.2, 1.0), (3.75 + e * 0.3, 0.6)], 0.09)
    maw(b, 3.75, 2.02, 1.0, 0.55, 4, None, 0.3)


KEY_ = "#%02x%02x%02x" % KEY


def _neck(b, x, y0, y1, w0, w1):
    y = np.linspace(y0, y1, 6); limb(b, [(x + 0.16 * math.sin(q * 1.15), q) for q in y], [w0, w1], MILK, 3)


def _spots(b, pts):
    for x, y, r, c in pts:
        b.disc(x, y, r, c, 0.05, ry=r * 0.86); b.disc(x, y, r * 0.42, BLACK, 0, ry=r * 0.36)


GIR, GIRL = "#ffb81f", "#ff7a1a"


@hot(GIR, GIRL)
def giraffe0(b):
    """Freight lift, bottom: four boots and a belly."""
    for x, d, c in ((1.0, -1, AQUA), (1.75, 1, PINK), (2.75, -1, AQUA), (3.4, 1, PINK)):
        limb(b, [(x, 1.9), (x + 0.03 * d, 1.1), (x, 0.52)], [0.34, 0.26, 0.3], MILK, 1); shoe(b, x, 0.46, d, 0.34, c)
    _neck(b, 2.85, 2.0, 4.8, 1.3, 1.0); wax(b, [(0.6, 1.7), (0.75, 2.6), (1.7, 2.85), (2.9, 2.95), (3.6, 2.4), (3.65, 1.7), (2.8, 1.45), (1.4, 1.42)], MILK, n=3); b.stroke(smooth([(0.72, 2.4), (0.3, 2.0), (0.42, 1.45)], 6, False), 0.10); b.disc(0.42, 1.32, 0.16, PINK, 0.05)
    _spots(b, ((1.3, 2.25, 0.30, PINK), (2.1, 2.0, 0.25, AQUA), (2.8, 2.45, 0.33, PINK), (2.78, 3.35, 0.27, AQUA), (3.12, 4.0, 0.27, PINK)))


@hot(GIR, GIRL)
def giraffe1(b):
    """Freight lift, middle: only neck, and a scarf."""
    _neck(b, 2.85, -0.3, 4.8, 1.0, 0.85); _spots(b, ((2.75, 0.75, 0.27, AQUA), (3.08, 1.45, 0.27, PINK), (2.72, 3.2, 0.25, PINK), (3.0, 3.95, 0.24, AQUA)))
    wax(b, [(2.05, 2.35), (2.9, 2.12), (3.72, 2.32), (3.7, 1.95), (2.9, 1.72), (2.08, 1.95)], RED, n=1); wax(b, [(2.3, 2.1), (1.6, 1.5), (1.35, 0.8), (0.95, 0.95), (1.15, 1.7), (2.05, 2.3)], RED, n=1)
    for i in range(3):
        b.stroke([(0.98 + 0.13 * i, 0.9 - 0.02 * i), (0.90 + 0.14 * i, 0.62)], 0.07)


@hot(GIR, GIRL, skirt=False)
def giraffe2(b):
    """Freight lift, top: the head, and it is not amused by your music."""
    _neck(b, 2.85, -0.3, 2.6, 0.85, 0.8); _spots(b, ((2.75, 0.7, 0.24, PINK), (3.02, 1.4, 0.22, AQUA)))
    for e in (-1, 1):
        b.stroke([(2.5 + e * 0.32, 3.5), (2.5 + e * 0.42, 4.05)], 0.12); b.disc(2.5 + e * 0.43, 4.1, 0.16, PINK, 0.06)
    wax(b, [(2.0, 3.5), (2.8, 3.72), (3.3, 3.3), (3.3, 2.5), (2.5, 1.95), (1.2, 1.72), (0.62, 2.1), (0.85, 2.7), (1.5, 2.95)], MILK, n=3); eye(b, 2.05, 3.0, 0.32, BLUE, (-0.5, -0.4), 0.45, MILK); eye(b, 2.72, 3.12, 0.32, BLUE, (-0.5, -0.4), 0.45, MILK)
    for x in (0.95, 1.25):
        b.disc(x, 2.45, 0.055, BLACK, 0)
    b.stroke(smooth([(0.75, 2.05), (1.3, 2.12), (1.9, 1.98)], 6, False), 0.08); wax(b, [(1.0, 2.0), (1.35, 1.9), (1.45, 1.2), (1.2, 0.98), (0.95, 1.2)], PINK, n=1)
    b.stroke(oval(2.65, 3.1, 0.95, 0.85, 0, 24, 25, 150), 0.12); wax(b, oval(3.42, 3.0, 0.30, 0.48), AQUA, n=1, sm=False)


@hot("#3f86ff", "#1c4fd8")
def pipeworm(b):
    """Pipe gallery: nobody ever asked what the pipes are for."""
    b.fill([(-0.1, 0.9), (1.0, 0.9), (1.0, 2.7), (-0.1, 2.7)], "#5a5468", 0.09); b.fill([(0.75, 0.7), (1.25, 0.7), (1.25, 2.9), (0.75, 2.9)], "#8a8498", 0.09); b.disc(1.25, 1.8, 0.25, BLACK, 0, ry=0.95)
    limb(b, [(1.2, 1.8), (2.1, 1.5), (2.8, 2.6), (3.6, 3.2), (4.3, 2.5), (4.4, 1.7)], [1.25, 1.2, 1.1, 1.05, 1.0, 1.0], PINK, 3)
    for x, y in ((1.9, 1.62), (2.55, 2.2), (3.3, 3.05), (4.05, 2.85)):
        b.disc(x, y, 0.15, YELLOW, 0.05)
    wax(b, [(3.5, 1.9), (4.1, 2.5), (5.0, 2.45), (5.5, 1.8), (5.3, 1.0), (4.5, 0.62), (3.7, 1.0)], PINK); eye(b, 4.25, 2.08, 0.34, YELLOW, (0.4, -0.2)); eye(b, 4.98, 2.02, 0.34, YELLOW, (0.4, -0.2)); maw(b, 4.6, 1.5, 1.25, 0.62, 6, AQUA, 0.3)
    shine(b, [(1.55, 2.0), (2.1, 1.9), (2.5, 2.5)], 0.10); shine(b, [(3.0, 3.35), (3.6, 3.55), (4.1, 3.3)], 0.10)


@hot("#4cf09a", "#14a870")
def snail(b):
    """Pump room: carries its whole collection, all one of it."""
    wax(b, [(0.4, 0.15), (0.75, 0.62), (2.2, 0.75), (4.4, 0.85), (5.35, 1.5), (5.5, 2.5), (6.1, 2.7), (6.55, 2.2), (6.3, 1.0), (5.6, 0.25), (3.0, 0.12)], PINK); record(b, 3.05, 2.45, 1.85, YELLOW, rings_=5)
    b.stroke([(3.05 + 0.02 * a * math.cos(a), 2.45 + 0.02 * a * math.sin(a)) for a in np.linspace(3, 30, 90)], 0.07, YELLOW, 0)
    for x, y, u in ((5.62, 2.55, -0.35), (6.2, 2.6, 0.12)):
        b.stroke(smooth([(x, y), (x + u * 0.6, y + 0.55), (x + u, y + 1.05)], 6, False), 0.16, BLACK, 0.1); b.stroke(smooth([(x, y), (x + u * 0.6, y + 0.55), (x + u, y + 1.05)], 6, False), 0.07, PINK, 0); eye(b, x + u, y + 1.22, 0.30, LIME, (0.3, -0.4), 0.3, PINK)
    b.stroke(smooth([(5.75, 1.75), (6.05, 1.62), (6.38, 1.8)], 6, False), 0.08); shine(b, [(4.7, 1.05), (5.15, 1.4), (5.25, 1.9)], 0.10)


@hot("#ffcf2a", "#f59a14", skirt=False)
def reel(b):
    """Master vault, on the ceiling: the king of all tapes. Hugs itself, nobody else may."""
    b.stroke(smooth([(1.0, 0.4), (0.4, 1.6), (0.6, 3.4), (0.35, 4.8), (1.2, 5.6)], 10, False), 0.34, BLACK, 0.1); b.stroke(smooth([(4.9, 0.35), (5.6, 1.5), (5.35, 3.2), (5.65, 4.7), (4.8, 5.7)], 10, False), 0.34, BLACK, 0.1)
    wax(b, oval(3.0, 2.8, 2.25), RED, sm=False, n=4)
    for i in range(3):
        a = math.radians(90 + 120 * i); b.disc(3.0 + 1.42 * math.cos(a), 2.8 + 1.42 * math.sin(a), 0.42, BLACK, 0)
    b.disc(3.0, 2.8, 0.92, YELLOW, 0.08); sleep(b, 2.68, 2.95, 0.2, 0.08); sleep(b, 3.32, 2.95, 0.2, 0.08); b.stroke(smooth([(2.65, 2.45), (3.0, 2.28), (3.35, 2.45)], 6, False), 0.08); b.disc(3.0, 2.68, 0.1, PINK, 0.03)
    b.fill([(1.95, 4.75), (1.7, 5.75), (2.4, 5.3), (3.0, 5.92), (3.6, 5.3), (4.3, 5.75), (4.05, 4.75)], YELLOW, 0.09)
    for x, c in ((2.35, PINK), (3.0, AQUA), (3.65, PINK)):
        b.disc(x, 4.98, 0.13, c, 0.04)
    for e in (-1, 1):
        limb(b, [(3 + e * 2.15, 3.1), (3 + e * 2.6, 1.9), (3 + e * 1.5, 1.15), (3 + e * 0.55, 1.45)], [0.36, 0.34, 0.32, 0.36], MILK, 1)
        for j in range(3):
            b.stroke([(3 + e * 0.55, 1.35 + 0.11 * j), (3 + e * 0.30, 1.35 + 0.12 * j)], 0.12)


# ================================================================================================= the works
@hot("#ffd21a", "#ff8a1a")
def fire(b):
    """Boiler room: it eats what does not sell."""
    wax(b, [(0.5, 0.1), (0.35, 1.5), (0.9, 2.2), (0.8, 3.2), (1.6, 2.7), (2.1, 3.3), (2.2, 4.3), (3.1, 3.4), (3.9, 4.42), (4.6, 3.4), (5.5, 4.35), (5.7, 3.2), (6.4, 2.7), (7.1, 3.3), (7.0, 2.2), (7.6, 1.5), (7.4, 0.1)], RED, n=4)
    wax(b, [(1.6, 0.1), (1.5, 1.4), (2.3, 2.1), (2.7, 2.9), (3.6, 2.6), (4.1, 3.2), (4.6, 2.6), (5.3, 2.9), (5.7, 2.0), (6.5, 1.4), (6.4, 0.1)], ORANGE, n=2, line=0.06)
    eye(b, 3.05, 2.45, 0.48, YELLOW, (0.3, -0.4), 0.28, RED, -14); eye(b, 4.95, 2.45, 0.48, YELLOW, (-0.3, -0.4), 0.28, RED, 14); maw(b, 4.0, 1.85, 3.6, 1.6, 9, None, 0.22, YELLOW)
    record(b, 3.45, 0.72, 0.52, AQUA, ry=0.42, turn=12, rings_=2); record(b, 4.6, 0.80, 0.52, PINK, ry=0.36, turn=-15, rings_=2)


@hot("#c88aff", "#8a44ec")
def flask(b):
    """Chemical store: the experiment had twins."""
    limb(b, [(2.5, 2.9), (2.1, 3.4), (1.35, 3.55)], [0.62, 0.58, 0.8], LIME, 2); limb(b, [(3.1, 2.9), (3.6, 3.6), (4.3, 3.65)], [0.62, 0.58, 0.8], LIME, 2)
    b.fill([(2.25, 2.0), (2.25, 3.25), (2.05, 3.42), (3.55, 3.42), (3.35, 3.25), (3.35, 2.0)], MILK, 0.09); wax(b, oval(2.8, 1.42, 1.42, 1.25), MILK, sm=False, n=0); keep = b.clip; b.clip = b.mask(oval(2.8, 1.42, 1.34, 1.17))
    wax(b, [(1.2, 1.7), (1.9, 1.88), (2.7, 1.6), (3.5, 1.9), (4.4, 1.65), (4.4, 0.0), (1.2, 0.0)], LIME, n=2); b.clip = keep
    for x, y, r in ((2.2, 1.2, 0.18), (3.2, 0.95, 0.24), (2.75, 0.65, 0.13), (3.55, 1.45, 0.12)):
        b.disc(x, y, r, MILK, 0.05)
    wax(b, drips(2.0, 3.6, 3.2, [0.5, 0.95, 0.3, 0.7], 0.3), LIME, n=0)
    for x, y, c, e in ((1.2, 3.62, PINK, -1), (4.5, 3.72, YELLOW, 1)):
        eye(b, x - 0.2, y + 0.14, 0.24, c, (e * 0.4, 0.1)); eye(b, x + 0.24, y + 0.14, 0.24, c, (e * 0.4, 0.1)); b.stroke(smooth([(x - 0.2, y - 0.24), (x + 0.05, y - 0.30), (x + 0.28, y - 0.2)], 5, False), 0.07)
    shine(b, [(1.62, 1.2), (1.75, 1.95), (2.15, 2.4)], 0.13)


@hot("#ffb83a", "#ff861e")
def needle(b):
    """Cutting room: the arm that writes the records is a heron with one very sharp beak."""
    record(b, 1.75, 0.55, 1.65, PINK, ry=0.42, rings_=4); limb(b, [(5.6, 1.6), (5.55, 0.9), (5.7, 0.28)], [0.15, 0.12, 0.12], BLACK, 0, line=0); limb(b, [(6.0, 1.6), (6.2, 1.0), (6.1, 0.28)], [0.15, 0.12, 0.12], BLACK, 0, line=0)
    for x in (5.7, 6.1):
        b.stroke([(x - 0.35, 0.26), (x + 0.25, 0.26)], 0.10)
    wax(b, [(4.6, 2.1), (5.2, 2.65), (6.2, 2.6), (6.75, 2.0), (6.4, 1.45), (5.4, 1.35)], BLUE); wax(b, [(5.2, 2.2), (6.0, 2.3), (6.85, 1.75), (6.0, 1.7)], AQUA, n=1); limb(b, [(4.95, 2.1), (4.35, 2.7), (4.75, 3.5), (3.9, 4.0), (3.0, 3.55), (2.45, 2.85)], [0.62, 0.45, 0.36, 0.34, 0.36, 0.5], BLUE, 2)
    b.fill([(1.62, 2.95), (2.42, 3.3), (2.95, 2.5), (2.2, 2.05)], MILK, 0.09); b.stroke([(2.05, 2.15), (1.72, 0.72)], [0.22, 0.05]); eye(b, 2.32, 2.72, 0.30, PINK, (-0.3, -0.5), 0.3, MILK, 20)
    b.stroke(smooth([(3.2, 3.85), (2.85, 4.25), (2.4, 4.3)], 6, False), 0.10); b.stroke(smooth([(3.4, 3.95), (3.1, 4.4), (2.8, 4.45)], 6, False), 0.10); shine(b, [(5.0, 2.35), (5.5, 2.5), (6.0, 2.42)], 0.09)
    for a in (150, 175, 200, 340, 5):
        r = math.radians(a); b.stroke([(1.72 + 0.35 * math.cos(r), 0.85 + 0.35 * abs(math.sin(r)) + 0.1), (1.72 + 0.75 * math.cos(r), 0.85 + 0.75 * abs(math.sin(r)) + 0.15)], 0.07, YELLOW, 0)


@hot("#5cf0b0", "#18b888")
def echo(b):
    """Echo chamber: a scream, and the scream it heard, and so on."""
    def head(x, y, k, i):
        c = (PINK, YELLOW, AQUA, ORANGE)[i]; q = [(x + u * k, y + v * k) for u, v in ((-2.7, -1.6), (-2.75, 0.6), (-2.0, 1.75), (0, 2.02), (2.0, 1.75), (2.75, 0.6), (2.7, -1.6), (1.2, -2.05), (-1.2, -2.05))]; wax(b, q, c, 0.10 * max(k, 0.45), 2 if i < 2 else 0, 0.17 * max(k, 0.5))
        for e in (-1, 1):
            if i < 3:
                eye(b, x + e * 1.05 * k, y + 1.22 * k, 0.42 * k, (YELLOW, PINK, RED)[i], (-e * 0.3, -0.5), 0.2, c, e * -10)
        q = smooth([(x + u * k, y + v * k) for u, v in ((-1.9, 0.2), (0, 0.72), (1.9, 0.2), (1.95, -1.0), (0, -1.75), (-1.95, -1.0))], 8); b.fill(q, BLACK, 0.06 * k)
        for e in range(7):
            u = (e + 0.5) / 7 * 2 - 1; b.fill([(x + (u * 1.7 - 0.2) * k, y + (0.62 - 0.40 * u * u) * k), (x + (u * 1.7 + 0.2) * k, y + (0.62 - 0.40 * u * u) * k), (x + (u * 1.65 + 0.16) * k, y + (0.32 - 0.38 * u * u) * k), (x + (u * 1.65 - 0.16) * k, y + (0.32 - 0.38 * u * u) * k)], W1, 0)
        if i < 3:
            head(x, y - 0.62 * k, k * 0.42, i + 1)
    head(3.1, 2.25, 1.02, 0)


@hot("#ff5a44", "#c81e34")
def dog(b):
    """The grinder's face: the machine in front of this wall is his mouth."""
    for e in (-1, 1):
        wax(b, [(4 + e * 1.6, 4.1), (4 + e * 2.9, 4.3), (4 + e * 3.65, 3.2), (4 + e * 3.45, 1.7), (4 + e * 2.7, 1.5), (4 + e * 2.3, 2.8)], GRAPE, n=3)
    wax(b, [(1.5, 0.1), (1.25, 1.8), (1.9, 3.6), (3.0, 4.3), (5.0, 4.3), (6.1, 3.6), (6.75, 1.8), (6.5, 0.1)], MILK, n=3); wax(b, [(4.35, 3.95), (5.3, 4.05), (6.0, 3.3), (5.6, 2.55), (4.6, 2.7)], GRAPE, n=1)
    eye(b, 3.05, 3.2, 0.50, RED, (0.3, -0.5), 0.3, MILK, -14); eye(b, 5.0, 3.25, 0.50, YELLOW, (-0.3, -0.5), 0.3, GRAPE, 14); b.fill(smooth([(3.35, 2.72), (4.0, 2.88), (4.65, 2.72), (4.45, 2.36), (4.0, 2.2), (3.55, 2.36)], 8), BLACK, 0.06); shine(b, [(3.62, 2.68), (4.0, 2.75)], 0.08)
    for e in (-1, 1):
        wax(b, drips(4 + e * 2.35 - 0.45, 4 + e * 2.35 + 0.45, 1.25, [0.95, 0.5] if e < 0 else [0.45, 1.0], 0.25), AQUA, n=0)
        for y in (1.75, 2.1):
            b.stroke([(4 + e * 2.05, y - 0.05), (4 + e * 2.95, y + 0.1)], 0.05)


@hot("#ffe04a", "#ffb01e")
def laugh(b):
    """The catwalk: the factory finds you funny."""
    q = smooth([(0.5, 3.0), (1.5, 4.1), (3.1, 4.3), (4.0, 3.9), (4.9, 4.3), (6.5, 4.1), (7.5, 3.0), (6.8, 1.4), (5.3, 0.5), (4.0, 0.32), (2.7, 0.5), (1.2, 1.4)], 10); wax(b, q, RED, sm=False, n=3, step=0.2)
    m = smooth([(1.15, 2.95), (2.4, 3.45), (4.0, 3.2), (5.6, 3.45), (6.85, 2.95), (6.0, 1.6), (4.8, 1.0), (3.2, 1.0), (2.0, 1.6)], 10); k = b.fill(m, BLACK, 0.09); b.clip = k
    for i in range(9):
        u = (i + 0.5) / 9 * 2 - 1; x = 4 + u * 2.75; y = 3.28 - 0.10 * abs(u) + 0.12 * math.sin(abs(u) * 3); g = 0.27; b.fill([(x - g, y + 0.5), (x + g, y + 0.5), (x + g, y - 0.42), (x + g * 0.6, y - 0.55), (x - g * 0.6, y - 0.55), (x - g, y - 0.42)], W1, 0.05)
    b.clip = None; record(b, 4.0, 0.98, 1.22, PINK, ry=0.92, rings_=4, line=0.0); b.clip = k; b.clip = None
    b.stroke(oval(4.0, 0.98, 1.22, 0.92, 0, 30, 178, 362), 0.09, RED, 0); shine(b, [(1.1, 3.35), (1.8, 3.9), (2.7, 4.02)], 0.13); shine(b, [(5.4, 4.05), (6.1, 3.95)], 0.13)
    for x, d in ((1.35, 0.7), (6.7, 0.95)):
        wax(b, drips(x - 0.28, x + 0.28, 1.6, [d], 0.4), RED, n=0)


@hot("#ffc4e0", "#ff96c8")
def splat(b):
    """Ink store: the drum burst. The ink looked round and liked it here."""
    g = np.random.default_rng(5); a = np.sort(np.concatenate([np.linspace(0, 2 * math.pi, 15, endpoint=False)])); q = []
    for i, t in enumerate(a):
        r = (1.95, 1.05)[i % 2] * g.uniform(0.85, 1.12); q.append((3.5 + 1.5 * r * math.cos(t), 2.25 + 0.95 * r * math.sin(t)))
    wax(b, q, PINK, n=4)
    for x, y, r in ((0.5, 3.6, 0.26), (0.45, 1.2, 0.18), (6.6, 3.7, 0.24), (6.65, 1.0, 0.3), (1.35, 4.15, 0.13), (5.6, 4.2, 0.15)):
        wax(b, oval(x, y, r), PINK, sm=False, n=0, line=0.07)
    for x, y, r, c, l in ((3.4, 2.75, 0.52, YELLOW, 0), (2.35, 2.35, 0.34, AQUA, 0.3), (4.5, 2.5, 0.40, AQUA, 0), (2.9, 1.75, 0.26, LIME, 0), (4.0, 1.75, 0.30, YELLOW, 0.4), (1.75, 1.85, 0.20, YELLOW, 0), (5.25, 2.05, 0.24, LIME, 0.2), (2.5, 3.1, 0.20, LIME, 0), (4.4, 3.25, 0.22, PINK, 0), (3.45, 1.25, 0.18, AQUA, 0), (5.55, 2.65, 0.16, YELLOW, 0)):
        eye(b, x, y, r, c, ((3.5 - x) * 0.25, -0.4), l, PINK)


@hot("#ffe452", "#ffbe22")
def roller(b):
    """Label print shop: the press is a dragon made of rollers, and it prints with its tongue."""
    w = smooth([(-0.2, 0.75), (1.4, 0.6), (3.2, 0.72), (5.0, 0.55), (8.2, 0.8)], 10, False); b.stroke(w, 0.62, BLACK, 0); b.stroke(w, 0.46, PINK, 0)
    for x in (0.6, 1.7, 2.8, 3.9, 5.0, 6.1, 7.3):
        b.disc(x, 0.68, 0.15, W1, 0); b.disc(x, 0.66, 0.06, BLACK, 0)
    for x, y, r in ((0.95, 1.75, 0.72), (2.3, 1.95, 0.85), (3.75, 2.3, 0.95)):
        wax(b, oval(x, y, r), BLUE, sm=False, n=3, ang=-60); b.disc(x, y, r * 0.24, YELLOW, 0.07); b.disc(x, y, r * 0.07, BLACK, 0)
    for x, y in ((0.95, 2.62), (2.3, 2.95), (3.75, 3.4)):
        b.fill([(x - 0.3, y - 0.1), (x + 0.05, y + 0.42), (x + 0.3, y - 0.12)], RED, 0.07)
    wax(b, [(4.5, 1.9), (4.4, 3.2), (5.2, 3.95), (6.4, 3.7), (7.3, 3.0), (7.55, 2.3), (6.6, 2.12), (5.9, 1.8), (5.3, 1.5)], BLUE); wax(b, [(5.4, 1.75), (6.4, 1.72), (7.1, 1.55), (6.6, 1.2), (5.5, 1.15)], BLUE, n=1)
    limb(b, [(6.0, 1.95), (6.9, 1.85), (7.45, 1.35), (7.3, 0.85)], [0.36, 0.34, 0.32, 0.3], RED, 1); eye(b, 5.5, 3.1, 0.42, PINK, (0.4, -0.4), 0.3, BLUE, -12); eye(b, 6.35, 3.05, 0.34, PINK, (0.4, -0.4), 0.3, BLUE, -12)
    for x, y in ((7.0, 2.62), (7.2, 2.58)):
        b.disc(x, y, 0.05, BLACK, 0)
    for x in (6.0, 6.35, 6.7, 7.05):
        b.fill([(x - 0.12, 2.12 + (x - 6) * 0.1), (x + 0.12, 2.14 + (x - 6) * 0.1), (x, 1.86 + (x - 6) * 0.1)], W1, 0.04)
    for e in (0, 1):
        b.stroke(smooth([(4.95 + e * 0.45, 3.75), (4.75 + e * 0.5, 4.2), (4.95 + e * 0.6, 4.4)], 6, False), 0.13)


@hot("#ffb27a", "#ff8a4a")
def pigeon(b):
    """Loading bay: express delivery. Ate the address."""
    for x, d in ((3.4, 1), (4.3, 1)):
        limb(b, [(x, 1.2), (x + 0.05, 0.8), (x, 0.5)], [0.15, 0.13, 0.13], ORANGE, 0); [b.stroke([(x, 0.45), (x + u, 0.24)], 0.10) for u in (-0.25, 0.1, 0.4)]
    wax(b, [(0.6, 1.8), (1.3, 2.4), (2.6, 2.75), (4.2, 3.3), (5.3, 3.0), (5.6, 2.1), (4.9, 1.2), (3.6, 0.85), (2.3, 1.0), (1.2, 1.35)], BLUE); wax(b, [(4.2, 2.6), (4.35, 3.6), (5.0, 4.0), (5.75, 3.7), (5.75, 3.0), (5.55, 2.2), (4.8, 1.9)], LIME, n=2); wax(b, [(4.45, 3.3), (4.5, 3.9), (5.1, 4.15), (5.75, 3.85), (5.8, 3.3), (5.2, 3.0)], BLUE, n=1)
    b.fill([(5.72, 3.62), (6.5, 3.38), (5.72, 3.2)], YELLOW, 0.08); b.stroke([(5.74, 3.4), (6.2, 3.38)], 0.05); eye(b, 5.25, 3.55, 0.34, RED, (0.4, 0.0)); b.fill(smooth([(4.35, 3.95), (4.6, 4.4), (5.35, 4.42), (5.75, 4.05), (5.0, 3.98)], 6), RED, 0.08); b.stroke([(5.3, 3.98), (6.15, 3.95)], 0.12)
    record(b, 3.35, 1.95, 1.05, PINK, ry=0.98, rings_=4); wax(b, [(1.5, 2.2), (2.6, 2.65), (3.6, 2.45), (3.3, 1.75), (2.5, 1.45), (1.7, 1.6)], AQUA, n=2)
    for i in range(3):
        b.stroke(smooth([(1.7 + 0.1 * i, 2.1 - 0.2 * i), (2.3 + 0.1 * i, 2.2 - 0.22 * i), (2.9, 2.15 - 0.2 * i)], 5, False), 0.05)
    for x, y in ((6.6, 1.3), (7.2, 2.3), (0.7, 3.4)):
        limb(b, [(x - 0.25, y - 0.12), (x, y + 0.06), (x + 0.3, y + 0.02)], [0.05, 0.2, 0.04], MILK, 0, line=0.06)


@hot("#94f02a", "#4cc01e")
def jelly(b):
    """Plating room: they live in the baths and light up when the current is on."""
    def one(x, y, k, c, d, look):
        g = np.random.default_rng(int(x * 10))
        for i in range(6):
            u = (i + 0.5) / 6 * 2 - 1; z = np.linspace(y - 0.1, 0.0, 8); p = [(x + u * 1.15 * k + 0.16 * k * math.sin(q * 3.2 + i * 1.4), q) for q in z]; limb(b, p, [0.30 * k, 0.16 * k], d if i % 2 else c, 0, line=0.07)
        for i in range(2):
            u = -0.4 + 0.8 * i; p = [(x + u * k, y - 0.2)]
            for j in range(5):
                p.append((x + (u + (0.28 if j % 2 else -0.28)) * k, y - 0.2 - (j + 1) * 0.36))
            b.stroke(p, 0.17, BLACK, 0); b.stroke(p, 0.08, YELLOW, 0)
        wax(b, [(x - 1.6 * k, y - 0.05), (x - 1.45 * k, y + 0.9 * k), (x - 0.75 * k, y + 1.55 * k), (x, y + 1.75 * k), (x + 0.75 * k, y + 1.55 * k), (x + 1.45 * k, y + 0.9 * k), (x + 1.6 * k, y - 0.05), (x + 1.0 * k, y + 0.10), (x + 0.5 * k, y - 0.15), (x, y + 0.08), (x - 0.5 * k, y - 0.15), (x - 1.0 * k, y + 0.10)], c, n=3)
        for e in (-1, 1):
            eye(b, x + e * 0.48 * k, y + 0.72 * k, 0.32 * k, YELLOW, (look, -0.3), 0.15, c)
        b.stroke(smooth([(x - 0.25 * k, y + 0.28 * k), (x, y + 0.20 * k), (x + 0.25 * k, y + 0.28 * k)], 5, False), 0.07); shine(b, [(x - 1.15 * k, y + 0.8 * k), (x - 0.75 * k, y + 1.28 * k), (x - 0.25 * k, y + 1.48 * k)], 0.12); del g
    one(2.3, 2.25, 1.18, PINK, GRAPE, 0.6); one(6.6, 2.55, 1.02, BLUE, AQUA, -0.6); one(4.55, 1.5, 0.55, YELLOW, ORANGE, 0.0)


@hot("#9db0ff", "#6478f4")
def broken(b):
    """Reject room: it was a clean break. They still share a label."""
    for e, x, look in ((-1, 2.35, -0.5), (1, 5.65, 0.5)):
        c = oval(x, 2.55, 1.6, 1.6, 0, 40, 90, 270) if e < 0 else oval(x, 2.55, 1.6, 1.6, 0, 40, -90, 90); z = [(x + e * -u, 2.55 + v) for u, v in ((0.35, -1.15), (-0.1, -0.7), (0.42, -0.2), (0.0, 0.25), (0.38, 0.75), (-0.05, 1.2))]; z = z if e < 0 else z[::-1]
        for u, d in ((-0.55, 1), (-0.05, 0)):
            limb(b, [(x + e * (0.45 + u + 0.5), 1.2), (x + e * (0.7 + u * 1.5 + 0.35), 0.8), (x + e * (0.65 + u * 1.7 + 0.35), 0.52)], [0.2, 0.17, 0.2], MILK, 0); shoe(b, x + e * (0.65 + u * 1.7 + 0.35), 0.44, e, 0.32, PINK if e < 0 else YELLOW)
        m = b.fill(np.concatenate([c, z]), BLACK, 0); keep = b.clip; b.clip = m
        for i in range(5):
            r = 1.45 - i * 0.2; q = oval(x, 2.55, r); b.stroke(np.concatenate([q, q[:1]]), 0.035, "#4c4658", 0); b.stroke(oval(x, 2.55, r, None, 0, 10, 150 if e < 0 else 20, 172 if e < 0 else 42), 0.06, W1, 0, taper=True)
        b.disc(x, 2.55, 0.62, YELLOW if e < 0 else PINK, 0); b.clip = keep; eye(b, x + e * 0.72, 3.05, 0.36, AQUA, (e * 0.2, -0.6), 0.42, "#2c2638", e * 14); b.stroke(smooth([(x + e * 0.45, 1.85), (x + e * 0.75, 2.02), (x + e * 1.05, 1.88)], 6, False), 0.09, W1, 0)
        limb(b, [(x + e * 1.45, 2.3), (x + e * 1.95, 1.9), (x + e * 1.7, 1.45)], [0.17, 0.15, 0.2], MILK, 0); wax(b, [(x + e * 1.05, 2.72), (x + e * 1.22, 2.4), (x + e * 1.05, 2.25), (x + e * 0.90, 2.4)], AQUA, n=0, line=0.05)
    for x, y, r in ((3.75, 3.2, 40), (4.2, 2.3, -20), (3.95, 1.3, 65), (4.1, 3.95, 10)):
        q = oval(0, 0, 0.26, 0.16, r, 4) + [x, y]; b.fill(q, BLACK, 0)


@hot("#a4dcff", "#58aaff")
def crane(b):
    """Sleeve store: somebody was bored and folded a sleeve. It flew."""
    P = lambda q, c: b.fill(q, c, 0.08)                                                                                                                       # noqa: E731
    P([(3.6, 1.9), (1.2, 4.25), (0.55, 2.6)], YELLOW); P([(3.6, 1.9), (1.2, 4.25), (3.9, 3.0)], ORANGE); P([(4.3, 1.8), (6.6, 4.35), (4.0, 3.0)], YELLOW); P([(4.3, 1.8), (6.6, 4.35), (7.1, 2.9)], ORANGE); P([(3.3, 1.3), (4.0, 3.05), (4.8, 1.25), (4.0, 0.55)], MILK); P([(4.0, 3.05), (4.8, 1.25), (4.0, 0.55)], PINK)
    P([(3.45, 1.5), (0.6, 0.65), (3.6, 1.05)], PINK); P([(4.6, 1.55), (6.1, 1.35), (6.55, 2.35), (6.3, 1.1), (4.7, 1.0)], MILK); P([(6.55, 2.38), (6.0, 1.9), (6.28, 1.45)], PINK); P([(6.55, 2.38), (7.5, 1.85), (6.42, 1.9)], YELLOW)
    record(b, 6.42, 2.02, 0.11, YELLOW, rings_=0, gloss=False)
    for p, q in (((2.0, 3.3), (3.55, 2.2)), ((1.0, 2.9), (3.3, 1.95)), ((6.0, 3.6), (4.4, 2.1)), ((6.85, 3.3), (4.7, 2.0))):
        b.stroke([p, q], 0.04)
    record(b, 1.1, 1.55, 0.42, PINK, rings_=2); record(b, 7.3, 0.85, 0.34, YELLOW, rings_=2); b.stroke([(3.98, 2.9), (4.0, 0.7)], 0.05)


@hot("#46e8e0", "#18b4c4")
def camel(b):
    """Wax store: crosses the black dunes once a year, with one bootleg in every hump."""
    b.fill(smooth([(-0.2, -0.2), (-0.2, 0.7), (1.0, 0.95), (2.4, 0.6), (4.2, 0.85), (6.0, 0.55), (7.4, 0.95), (8.3, 0.6), (8.3, -0.2)], 10), BLACK, 0)
    for x, y in ((0.4, 0.5), (1.2, 0.62), (2.2, 0.42), (3.4, 0.55), (4.5, 0.6), (5.5, 0.4), (6.9, 0.6), (7.6, 0.55)):
        b.disc(x, y, 0.07, W1, 0)
    for x in (2.0, 2.65, 4.4, 5.0):
        limb(b, [(x, 2.0), (x + 0.1, 1.3), (x, 0.68)], [0.42, 0.26, 0.32], ORANGE, 1)
    for x in (2.6, 4.2):
        record(b, x, 2.65, 1.0, PINK if x < 3 else YELLOW, rings_=4)
    limb(b, [(5.0, 2.1), (5.8, 1.9), (6.2, 2.7), (6.15, 3.4)], [0.95, 0.75, 0.6, 0.6], ORANGE, 2); wax(b, [(1.45, 2.0), (1.6, 2.6), (2.5, 2.72), (3.4, 2.5), (4.3, 2.72), (5.1, 2.6), (5.4, 2.0), (4.6, 1.6), (2.4, 1.6)], ORANGE, n=3); b.stroke(smooth([(1.5, 2.3), (1.05, 1.9), (1.1, 1.35)], 6, False), 0.10); b.disc(1.1, 1.3, 0.14, RED, 0.05)
    wax(b, [(5.75, 3.5), (6.0, 4.05), (6.7, 4.0), (7.5, 3.5), (7.55, 3.05), (6.9, 2.9), (6.1, 3.0)], ORANGE, n=1); eye(b, 6.35, 3.78, 0.27, LIME, (0.4, -0.3), 0.45, ORANGE); b.stroke(smooth([(6.75, 3.12), (7.1, 3.05), (7.5, 3.22)], 5, False), 0.07); b.disc(7.3, 3.42, 0.05, BLACK, 0); wax(b, [(5.8, 3.9), (5.45, 4.3), (6.05, 4.15)], ORANGE, n=0)
    shine(b, [(1.75, 2.45), (2.4, 2.52), (3.1, 2.36)], 0.09)


# ================================================================================================= upstairs
@hot("#a8f0ff", "#6cd0f0")
def mole(b):
    """Stamper archive: has heard everything, seen nothing."""
    wax(b, [(1.7, 0.1), (1.6, 1.8), (2.3, 3.4), (4.0, 4.1), (5.7, 3.4), (6.4, 1.8), (6.3, 0.1)], GRAPE, n=4)
    for e in (-1, 1):
        x = 4 + e * 0.92; b.disc(x, 2.85, 0.80, MILK, 0.10); record(b, x, 2.85, 0.64, YELLOW, rings_=3); b.stroke([(4 + e * 1.7, 2.95), (4 + e * 2.05, 3.1)], 0.13)
    b.stroke([(3.88, 2.95), (4.12, 2.95)], 0.16); b.stroke(oval(4.0, 2.7, 2.35, 1.62, 0, 30, 20, 160), 0.20); [wax(b, oval(4 + e * 2.3, 2.95, 0.36, 0.68), RED, sm=False, n=1) for e in (-1, 1)]
    for a in range(9):
        t = a / 9 * 6.283; b.stroke([(4.0 + 0.18 * math.cos(t), 2.0 + 0.16 * math.sin(t)), (4.0 + 0.42 * math.cos(t), 2.0 + 0.38 * math.sin(t))], 0.15, PINK, 0.1)
    b.disc(4.0, 2.0, 0.24, PINK, 0.06); b.stroke(smooth([(3.55, 1.45), (4.0, 1.32), (4.45, 1.45)], 6, False), 0.08)
    for e in (-1, 1):
        wax(b, [(4 + e * 2.1, 1.3), (4 + e * 3.0, 1.9), (4 + e * 3.5, 1.3), (4 + e * 3.0, 0.7), (4 + e * 2.3, 0.7)], PINK, n=1); [b.stroke([(4 + e * (2.75 + 0.22 * j), 1.72 - 0.1 * j), (4 + e * (2.9 + 0.3 * j), 2.3 - 0.18 * j)], [0.15, 0.05]) for j in range(3)]


@hot("#fff06a", "#ffcc2a")
def noodles(b):
    """Canteen: today it is tape again."""
    wax(b, [(2.0, 1.5), (1.6, 3.0), (2.6, 4.1), (4.5, 4.35), (6.4, 4.1), (7.4, 3.0), (7.0, 1.5), (4.5, 1.05)], RED, n=4); g = np.random.default_rng(4)
    for i in range(9):
        u = (i + 0.5) / 9 * 2 - 1; q = smooth([(4.5 + u * 0.55, 2.15), (4.5 + u * 1.0 + g.uniform(-0.2, 0.2), 1.7), (4.5 + u * 1.5 + g.uniform(-0.25, 0.25), 1.25), (4.5 + u * 1.9, 0.9)], 8, False); b.stroke(q, 0.20, BLACK, 0); b.stroke(q, 0.10, ("#d8884a", YELLOW, "#d8884a")[i % 3], 0)
    b.fill(smooth([(3.75, 2.3), (4.5, 2.62), (5.25, 2.3), (5.1, 2.02), (4.5, 1.92), (3.9, 2.02)], 8), BLACK, 0.10); b.stroke(smooth([(3.9, 2.12), (4.5, 1.98), (5.1, 2.12)], 6, False), 0.16, PINK, 0); b.stroke(smooth([(3.85, 2.33), (4.5, 2.6), (5.15, 2.33)], 6, False), 0.14, PINK, 0)
    eye(b, 3.45, 3.3, 0.52, YELLOW, (0.3, -0.7), 0.15, RED); eye(b, 5.5, 3.35, 0.60, YELLOW, (-0.3, -0.7), 0.15, RED); wax(b, [(2.0, 1.05), (2.3, 0.25), (4.5, 0.05), (6.7, 0.25), (7.0, 1.05), (4.5, 0.85)], AQUA, n=2)
    for x in (2.75, 3.6, 4.5, 5.4, 6.25):
        b.disc(x, 0.52, 0.13, MILK, 0.05)
    limb(b, [(7.1, 2.0), (7.9, 1.7), (7.8, 2.6)], [0.34, 0.3, 0.36], RED, 1); b.stroke([(7.8, 2.4), (7.95, 4.0)], 0.11); [b.stroke([(7.77 + 0.13 * j, 3.55), (7.8 + 0.14 * j, 4.2)], 0.07) for j in range(3)]
    limb(b, [(1.9, 2.0), (1.1, 1.7), (1.2, 2.6)], [0.34, 0.3, 0.36], RED, 1); b.disc(1.1, 3.35, 0.24, MILK, 0.07, ry=0.36); b.stroke([(1.2, 2.4), (1.13, 3.0)], 0.10)


@hot("#d4b4ff", "#aa80fa")
def elephant(b):
    """Hopper loft: somebody has to blow the pellets into the hopper."""
    for x in (3.3, 4.2, 5.2):
        limb(b, [(x, 1.6), (x, 0.9), (x, 0.35)], [0.75, 0.62, 0.7], AQUA, 1)
    wax(b, [(2.6, 1.2), (2.7, 2.9), (3.8, 3.7), (5.2, 3.5), (6.1, 2.6), (6.0, 1.3), (4.4, 0.95)], AQUA, n=4); limb(b, [(2.6, 2.9), (1.6, 2.4), (1.0, 1.7), (0.75, 2.6), (0.95, 3.3)], [1.0, 0.62, 0.5, 0.46, 0.5], AQUA, 2); wax(b, [(1.9, 2.4), (2.0, 3.5), (2.9, 3.95), (3.8, 3.5), (3.7, 2.4), (2.8, 1.95)], AQUA, n=1); record(b, 4.15, 2.75, 1.02, PINK, rings_=4)
    eye(b, 2.45, 3.15, 0.30, YELLOW, (-0.5, 0.2), 0.2, AQUA); b.disc(0.97, 3.38, 0.27, BLACK, 0, ry=0.12); b.stroke(smooth([(2.3, 2.1), (2.6, 1.9), (2.95, 2.0)], 5, False), 0.08); b.fill(smooth([(2.35, 2.25), (1.95, 1.7), (1.75, 1.75), (2.0, 2.4)], 5), W1, 0.06); b.stroke(smooth([(6.05, 2.4), (6.3, 1.9), (6.2, 1.5)], 5, False), 0.09)
    for x, y, r in ((0.95, 3.75, 0.09), (0.6, 4.0, 0.11), (1.35, 4.05, 0.10), (0.95, 4.25, 0.09), (1.8, 4.25, 0.08), (0.3, 4.3, 0.08)):
        b.disc(x, y, r, BLACK, 0)


@hot("#e4eeff", "#a8c8ff")
def cyclops(b):
    """Inspection: found a scratch. It was you."""
    wax(b, [(0.6, 0.1), (0.7, 1.7), (1.7, 2.7), (2.9, 2.5), (3.6, 1.5), (3.7, 0.1)], LIME, n=3); limb(b, [(3.2, 1.2), (4.6, 0.55), (6.6, 0.8), (6.75, 1.5)], [0.42, 0.36, 0.34, 0.4], LIME, 1); limb(b, [(6.85, 1.3), (6.35, 2.0)], [0.22, 0.22], ORANGE, 0)
    b.disc(4.6, 2.75, 1.62, BLACK, 0); b.disc(4.6, 2.75, 1.42, W1, 0); b.clip = b.mask(oval(4.6, 2.75, 1.42)); wax(b, oval(4.35, 2.7, 1.55), LIME, sm=False, n=0, line=0); b.clip = None; eye(b, 4.5, 2.72, 1.12, PINK, (0.2, -0.1), 0.12, LIME); shine(b, [(3.5, 3.1), (3.75, 3.62), (4.2, 3.9)], 0.16)
    q = oval(4.6, 2.75, 1.52); b.stroke(np.concatenate([q, q[:1]]), 0.13, ORANGE, 0); b.stroke(smooth([(1.5, 1.25), (2.1, 1.08), (2.7, 1.3)], 6, False), 0.09)
    for i in range(3):
        b.stroke(smooth([(1.4 + 0.35 * i, 2.6), (1.2 + 0.4 * i, 3.1), (1.35 + 0.45 * i, 3.4)], 6, False), 0.09); b.disc(1.35 + 0.45 * i, 3.48, 0.12, PINK, 0.04)


@hot("#ff6a80", "#e03058", skirt=False)
def ear(b):
    """Listening room, on the ceiling: the best listener in town. Do not ask what the wax is made of."""
    S = "#ffc49a"; wax(b, [(2.2, 1.1), (1.3, 2.4), (1.2, 4.0), (2.2, 5.3), (3.9, 5.5), (5.0, 4.6), (5.1, 3.3), (4.4, 2.4), (4.2, 1.4), (3.4, 0.7)], S, n=0, line=0.11)
    b.stroke(smooth([(1.95, 2.3), (1.8, 3.9), (2.6, 4.85), (3.8, 4.85), (4.4, 4.1), (4.35, 3.3), (3.75, 2.7)], 10, False), 0.24, "#e0704a", 0.1); b.stroke(smooth([(2.6, 3.6), (3.1, 4.1), (3.7, 3.9), (3.8, 3.35)], 8, False), 0.18, "#e0704a", 0.1)
    b.fill(smooth([(2.5, 3.2), (3.1, 3.55), (3.5, 3.1), (3.2, 2.4), (2.6, 2.3)], 8), BLACK, 0.05); eye(b, 2.82, 3.02, 0.24, LIME, (0.2, -0.3)); eye(b, 3.22, 2.86, 0.18, LIME, (0.2, -0.3)); wax(b, drips(2.35, 3.45, 2.42, [0.9, 1.75, 0.6], 0.22), YELLOW, n=1); b.disc(2.9, 0.62, 0.13, YELLOW, 0.05)
    for y, d in ((4.6, 1), (3.4, 1), (2.2, 1)):
        for i in range(3):
            b.stroke(oval(6.9, y, 0.5 + 0.34 * i, None, 0, 14, 140, 220), 0.12)
    b.fill(smooth([(0.35, 3.0), (0.6, 3.5), (0.9, 3.2), (0.75, 2.7)], 6), BLACK, 0); b.stroke([(0.8, 3.1), (0.95, 4.2), (1.15, 4.0)], 0.08)


@hot("#5cf0a4", "#22c884")
def glove(b):
    """Locker room: the night shift lost a glove. The glove did not lose them."""
    c = YELLOW
    for x0, x1, y1, w in ((2.75, 2.05, 3.75, 0.62), (3.45, 3.2, 4.12, 0.64), (4.2, 4.3, 4.15, 0.64), (4.95, 5.35, 3.85, 0.60)):
        limb(b, [(x0, 2.2), ((x0 + x1) / 2, 3.1), (x1, y1)], [w, w * 0.92, w], c, 1)
    limb(b, [(5.1, 1.5), (6.0, 1.9), (6.7, 2.7)], [0.75, 0.62, 0.62], c, 1); wax(b, [(2.5, 0.4), (2.35, 1.6), (2.6, 2.7), (3.9, 2.95), (5.2, 2.6), (5.4, 1.5), (5.1, 0.4)], c, n=3, line=0.0); b.stroke(smooth([(2.42, 2.45), (2.35, 1.6), (2.5, 0.5)], 8, False), 0.09); b.stroke(smooth([(5.25, 1.25), (5.1, 0.5)], 8, False), 0.09)
    wax(b, [(2.3, 0.1), (2.2, 0.62), (3.9, 0.75), (5.4, 0.62), (5.3, 0.1)], PINK, n=1); eye(b, 3.4, 2.45, 0.40, BLUE, (0.3, 0.3)); eye(b, 4.4, 2.45, 0.40, BLUE, (0.3, 0.3)); maw(b, 3.9, 1.75, 1.35, 0.62, 5, PINK, 0.35)
    for x, y in ((2.05, 3.85), (3.2, 4.2), (4.3, 4.22), (5.35, 3.95)):
        shine(b, [(x - 0.12, y - 0.3), (x - 0.10, y - 0.02)], 0.09)


@hot("#ffbcd0", "#ff90b4")
def flamingo(b):
    """Drying loft: stands very still so that nobody sees it is not a clothes stand."""
    b.stroke(smooth([(-0.2, 3.75), (2.0, 3.45), (4.6, 3.4), (7.2, 3.85)], 10, False), 0.07)
    for x, y, c in ((0.75, 2.95, YELLOW), (5.35, 2.85, AQUA), (6.4, 3.05, YELLOW)):
        record(b, x, y, 0.46, c, rings_=2); b.fill([(x - 0.07, y + 0.35), (x + 0.07, y + 0.35), (x + 0.07, y + 0.72), (x - 0.07, y + 0.72)], ORANGE, 0.05)
    limb(b, [(3.3, 1.9), (3.35, 1.1), (3.3, 0.25)], [0.16, 0.13, 0.13], ORANGE, 0); limb(b, [(3.7, 1.9), (4.2, 1.35), (3.5, 1.15)], [0.16, 0.13, 0.13], ORANGE, 0); b.stroke([(3.0, 0.25), (3.65, 0.25)], 0.12)
    wax(b, [(2.4, 2.0), (2.7, 2.8), (3.7, 2.85), (4.7, 2.5), (5.1, 1.85), (4.0, 1.55), (2.9, 1.5)], RED, n=3); limb(b, [(2.75, 2.2), (2.0, 2.0), (1.75, 2.7), (2.4, 3.3), (2.35, 3.95)], [0.58, 0.42, 0.36, 0.34, 0.36], RED, 1)
    wax(b, [(2.0, 3.85), (2.25, 4.32), (2.8, 4.25), (2.95, 3.85), (2.5, 3.6)], RED, n=0); b.fill(smooth([(2.8, 4.1), (3.35, 3.95), (3.42, 3.5), (3.15, 3.42), (3.05, 3.7), (2.8, 3.8)], 6), BLACK, 0.04); eye(b, 2.45, 3.98, 0.20, LIME, (0.3, -0.2), 0.3, RED); shine(b, [(3.0, 2.6), (3.6, 2.64), (4.2, 2.48)], 0.10)
    for i in range(3):
        b.stroke(smooth([(3.3 + 0.35 * i, 2.35 - 0.08 * i), (3.7 + 0.35 * i, 2.15 - 0.08 * i), (4.1 + 0.3 * i, 2.15 - 0.08 * i)], 5, False), 0.05)


@hot("#b8f060", "#7ed030")
def walrus(b):
    """The office: the boss. His tusks have burned down a little since the last strike."""
    wax(b, [(0.9, 0.1), (0.9, 1.4), (1.7, 2.6), (2.1, 3.7), (3.5, 4.25), (4.9, 3.7), (5.3, 2.6), (6.1, 1.4), (6.1, 0.1)], GRAPE, n=4); eye(b, 2.85, 3.35, 0.36, YELLOW, (0.2, -0.5), 0.45, GRAPE, -10); eye(b, 4.15, 3.35, 0.36, YELLOW, (-0.2, -0.5), 0.45, GRAPE, 10)
    for e in (-1, 1):
        limb(b, [(3.5 + e * 0.45, 2.3), (3.5 + e * 0.5, 1.6), (3.5 + e * 0.45, 0.95)], [0.32, 0.28, 0.24], MILK, 1); wax(b, [(3.5 + e * 0.45, 0.42), (3.5 + e * 0.64, 0.75), (3.5 + e * 0.45, 0.98), (3.5 + e * 0.26, 0.75)], YELLOW, n=0, line=0.06); b.disc(3.5 + e * 0.45, 0.72, 0.07, ORANGE, 0)
    for e in (-1, 1):
        wax(b, [(3.5 + e * 0.02, 2.75), (3.5 + e * 0.6, 2.95), (3.5 + e * 1.15, 2.5), (3.5 + e * 0.85, 2.0), (3.5 + e * 0.12, 2.1)], PINK, n=1)
        for x, y in ((0.4, 2.6), (0.65, 2.4), (0.42, 2.3), (0.8, 2.62)):
            b.disc(3.5 + e * x, y, 0.045, BLACK, 0)
        for j in range(3):
            b.stroke([(3.5 + e * 1.0, 2.55 - 0.17 * j), (3.5 + e * 1.75, 2.72 - 0.32 * j)], [0.07, 0.03])
        wax(b, [(3.5 + e * 2.3, 1.5), (3.5 + e * 3.1, 1.2), (3.5 + e * 3.2, 0.5), (3.5 + e * 2.5, 0.4)], GRAPE, n=1)
    b.disc(3.5, 2.85, 0.26, BLACK, 0, ry=0.18); b.fill(smooth([(2.7, 4.0), (2.75, 4.42), (4.25, 4.42), (4.3, 4.0), (3.5, 4.12)], 6), BLACK, 0); b.fill([(3.32, 0.95), (3.68, 0.95), (3.78, 0.2), (3.5, 0.02), (3.22, 0.2)], RED, 0.07); limb(b, [(4.5, 2.05), (5.35, 1.85)], [0.24, 0.24], ORANGE, 0); b.disc(5.42, 1.83, 0.14, RED, 0.04)


# ================================================================================================= the hall
def bigrecord(b):
    """The floor of the press hall: the record they never stopped pressing, on its sleeve. Its label is watching."""
    c, y, x = 8.0, *np.mgrid[0:b.H, 0:b.W].astype(np.float32); D = np.hypot(x / b.kx - c, b.h - y / b.ky - c); t = np.arctan2(b.h - y / b.ky - c, x / b.kx - c); D = D + 0.05 * np.sin(5 * t) + 0.03 * np.sin(11 * t + 2)
    b.im.paste(b.col("#ffd9a8"), (0, 0, b.W, b.H)); b.lay(rings(b, D - 7.7, 0.62, 0.42, 0.25), "#ff9a5a"); [b.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], BLACK, 0) for x0, y0, x1, y1 in ((0, 0, 16, 0.26), (0, 15.74, 16, 16), (0, 0, 0.26, 16), (15.74, 0, 16, 16))]; b.disc(c, c, 7.75, BLACK, 0); b.disc(c, c, 7.45, "#ff6f32", 0); m = b.mask(oval(c, c, 7.4)); b.clip = m; b.lay(rings(b, D, 0.55, 0.36, 2.9), "#d8431c")
    for a in (38, 218):                                                      # the light on the vinyl: two fans of brighter grooves
        q = [(c, c)] + [(c + 9 * math.cos(math.radians(a + u)), c + 9 * math.sin(math.radians(a + u))) for u in (-13, 0, 13)]; b.lay(ImageChops.multiply(b.mask(q), rings(b, D, 0.55, 0.36, 2.9)), "#ffd23a")
    z = [(c + 2.7, c - 1.5), (c + 3.6, c - 2.5), (c + 4.1, c - 2.2), (c + 5.0, c - 3.4), (c + 5.5, c - 3.1), (c + 6.6, c - 4.4)]; b.stroke(z, 0.22, BLACK, 0.2); b.clip = None
    b.disc(c, c, 2.75, PINK, 0.20); b.lay(rings(b, D, 0.42, 0.30, 1.95, 2.55), "#c4125e"); eye(b, c, c, 1.75, YELLOW, (0.0, 0.0)); [b.stroke([(c + 1.95 * math.cos(math.radians(a)), c + 1.95 * math.sin(math.radians(a))), (c + 2.5 * math.cos(math.radians(a)), c + 2.5 * math.sin(math.radians(a)))], [0.22, 0.08]) for a in range(30, 160, 20)]


@hot("#e8323a", "#a8142e", 0.55, 0.42, False, start=0.25, warp=0.09)
def mother(b):
    """The ceiling of the press hall: where all the wax comes from."""
    g = np.random.default_rng(11); n = 13; q = []
    for i in range(n):
        t = i / n * 2 * math.pi; l = g.uniform(0.86, 1.0); f = lambda r, d: (7 + r * 6.7 * math.cos(t + d), 5 + r * 4.75 * math.sin(t + d))                    # noqa: E731
        q += [f(0.52, -0.21), f(0.72 * l, -0.085), f(0.95 * l, -0.07), f(1.0 * l, 0.0), f(0.95 * l, 0.07), f(0.72 * l, 0.085)]
    wax(b, q, YELLOW, line=0.17, n=4, step=0.30)
    for x, y, r, c, lid in ((5.55, 5.75, 0.92, PINK, 0), (8.35, 5.95, 1.10, AQUA, 0), (7.0, 7.05, 0.50, ORANGE, 0.3), (4.3, 6.5, 0.42, AQUA, 0), (9.95, 6.6, 0.46, PINK, 0.2), (4.05, 4.95, 0.50, LIME, 0.35), (10.1, 5.0, 0.42, LIME, 0), (6.9, 5.3, 0.36, RED, 0), (3.3, 5.9, 0.26, PINK, 0), (10.9, 5.75, 0.26, ORANGE, 0)):
        eye(b, x, y, r, c, ((7 - x) * 0.1, -0.35), lid, YELLOW)
    maw(b, 7.0, 4.35, 5.0, 1.9, 11, PINK, 0.42, W1, 5); shine(b, [(5.0, 7.0), (5.8, 7.5), (6.7, 7.75)], 0.22)


# ================================================================================================= doors, arches, lamps
def door_a(b):
    """Round a door of 2.1 x 2.8 m: a lip of wax, and somebody who looks down on you from the lintel."""
    b.fill(smooth([(0.26, -0.3), (0.24, 1.3), (0.30, 2.75), (0.60, 3.10), (1.6, 3.12), (2.60, 3.10), (2.90, 2.75), (2.96, 1.3), (2.94, -0.3)], 8), BLACK, 0); q = [(0.37, -0.2), (0.37, 2.7), (0.68, 2.98), (2.52, 2.98), (2.83, 2.7), (2.83, -0.2)]; b.stroke(smooth(q, 8, False), 0.075, W1, 0)
    for x, d in ((0.14, 0.75), (3.06, 1.2)):
        b.stroke([(x + (0.12 if x < 1 else -0.12), 2.75), (x, 2.6), (x, 2.6 - d)], [0.24, 0.17, 0.21], BLACK, 0)
    b.fill(smooth([(0.95, 2.95), (1.15, 3.38), (1.6, 3.46), (2.05, 3.38), (2.25, 2.95)], 8), BLACK, 0)
    for e in (-1, 1):
        b.disc(1.6 + e * 0.23, 3.2, 0.17, W1, 0); b.disc(1.6 + e * 0.21, 3.15, 0.10, BLACK, 0); b.disc(1.6 + e * 0.21, 3.15, 0.035, W1, 0)


def arch_a(b):
    """Round an archway of 4.4 x 3.6 m: the edge of a record."""
    b.im.paste(b.col(W1), (0, 0, b.W, b.H)); y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); x = x / b.kx - 2.6; y = b.h - y / b.ky; D = np.where(y > 1.5, np.hypot(x / 2.2, (y - 1.5) / 2.1) * 2.2, np.abs(x)); q = (D < 2.56) & (D > 1.9); b.lay(Image.fromarray((q * 255).astype(np.uint8)), BLACK)
    for r in (2.30, 2.44):
        b.lay(Image.fromarray((np.clip(0.5 + (0.026 - np.abs(D - r)) * b.kx, 0, 1) * 255).astype(np.uint8)), W1)
    b.disc(2.6, 3.86, 0.46, BLACK, 0); b.disc(2.6, 3.86, 0.36, W1, 0); b.disc(2.6, 3.80, 0.21, BLACK, 0); b.disc(2.6, 3.80, 0.07, W1, 0)


def lid(b):
    """Every lamp hangs from a record."""
    record(b, 0.8, 0.8, 0.76, W1, rings_=4)


PAPER = "#ffffff"
WALLS = {"candle": (6.0, 4.5, candle, PAPER), "bat": (7.5, 4.4, bat, PAPER), "giraffe0": (4.4, 4.5, giraffe0, PAPER), "giraffe1": (4.4, 4.5, giraffe1, PAPER), "giraffe2": (4.4, 4.5, giraffe2, PAPER), "pipeworm": (6.0, 4.5, pipeworm, PAPER), "snail": (7.0, 4.4, snail, PAPER), "reel": (6.0, 6.0, reel, PAPER, 56),
         "fire": (8.0, 4.5, fire, PAPER), "flask": (5.6, 4.5, flask, PAPER), "needle": (7.0, 4.5, needle, PAPER), "echo": (6.2, 4.5, echo, PAPER), "dog": (8.0, 4.5, dog, PAPER), "laugh": (8.0, 4.5, laugh, PAPER), "splat": (7.0, 4.5, splat, PAPER), "roller": (8.0, 4.5, roller, PAPER), "pigeon": (7.6, 4.5, pigeon, PAPER), "jelly": (9.0, 4.5, jelly, PAPER),
         "broken": (8.0, 4.5, broken, PAPER), "crane": (7.8, 4.5, crane, PAPER), "camel": (8.0, 4.5, camel, PAPER), "mole": (8.0, 4.5, mole, PAPER), "noodles": (9.0, 4.5, noodles, PAPER), "elephant": (6.5, 4.5, elephant, PAPER), "cyclops": (7.4, 4.5, cyclops, PAPER), "ear": (7.0, 6.0, ear, PAPER, 56), "glove": (7.6, 4.5, glove, PAPER), "flamingo": (7.0, 4.5, flamingo, PAPER),
         "walrus": (7.0, 4.5, walrus, PAPER), "bigrecord": (16.0, 16.0, bigrecord, PAPER, 44), "mother": (14.0, 10.0, mother, PAPER, 46), "door_a": (3.2, 3.5, door_a, PAPER, 74), "arch_a": (5.2, 4.4, arch_a, PAPER, 62), "lid": (1.6, 1.6, lid, PAPER, 84)}


# ================================================================================================= strips that repeat every 5 m (white takes the color of the room). Nothing man-high is black: players must stay the darkest thing on a wall
MUD = "#7c5168"


def _bar(b, y0, y1, color=BLACK):
    b.fill([(-0.1, y0), (5.1, y0), (5.1, y1), (-0.1, y1)], color, 0)


def _lip(b, y, lens, color=BLACK, up=0.6):
    """Wax hangs over the edge."""
    for s in (-5, 0, 5):
        b.fill(drips(s, s + 5, y, lens, up), color, 0)


SHORT = [0.10, 0.22, 0.12, 0.34, 0.16, 0.10, 0.26, 0.14, 0.40, 0.18, 0.10, 0.28]


def strip(step=0.34, share=0.42, start=0.13, warp=0.05, line=GROOVE):
    def deco(f):
        def g(b):
            b.im.paste(KEY, (0, 0, b.W, b.H)); f(b); field(b, W1, line, step, share, start=start, per=5.0, warp=warp)
        return functools.wraps(f)(g)
    return deco


@strip()
def flow(b):
    """The corridors: fat wax worms, all on their way to the press hall (to the right). The grooves stream past them."""
    _lip(b, 3.12, SHORT)
    for x, y, l in ((0.15, 2.22, 2.9), (2.75, 0.98, 2.8)):
        for s in (-5, 0, 5):
            u = np.linspace(0, l - 0.35, 7); q = [(x + s + v, y + 0.17 * math.sin(v * 2.5 + x)) for v in u]; o = tube(q, [0.12, 0.42, 0.54, 0.56, 0.58]); b.fill(o, SHADE, 0.055); hx, hy = q[-1]
            for v in (0.7, 1.15, 1.6, 2.0):
                k = np.array([np.interp(v, u, [c[0] for c in q]), np.interp(v, u, [c[1] for c in q])]); b.stroke(smooth([(k[0] - 0.06, k[1] - 0.20), (k[0] + 0.05, k[1]), (k[0] - 0.06, k[1] + 0.20)], 5, False), 0.05, W1, 0)
            b.fill(smooth([(hx - 0.25, hy + 0.36), (hx + 0.30, hy + 0.45), (hx + 0.68, hy + 0.12), (hx + 0.55, hy - 0.30), (hx + 0.05, hy - 0.42), (hx - 0.32, hy - 0.25)], 8), SHADE, 0.055); b.disc(hx + 0.20, hy + 0.16, 0.19, W1, 0.04); b.disc(hx + 0.26, hy + 0.15, 0.095, BLACK, 0); b.disc(hx + 0.26, hy + 0.15, 0.035, W1, 0)
            b.stroke(smooth([(hx + 0.20, hy - 0.22), (hx + 0.42, hy - 0.16), (hx + 0.58, hy + 0.0)], 5, False), 0.05)


@strip()
def longdrips(b):
    """It comes through the ceiling."""
    lens = [0.5, 1.3, 0.35, 0.9, 1.75, 0.55, 0.3, 1.15, 0.7]; _lip(b, 2.98, lens)
    for i in (1, 4, 7):
        x = (i + 0.5) / 9 * 5; y = 2.98 - lens[i]
        for e in (-1, 1):
            b.disc(x + e * 0.085, y + 0.03, 0.072, W1, 0); b.disc(x + e * 0.075, y + 0.01, 0.032, BLACK, 0)
    for i, x in enumerate((0.85, 2.0, 3.6, 4.5)):
        y = (0.55, 0.9, 0.5, 1.05)[i]; b.fill(smooth([(x, y + 0.36), (x + 0.16, y), (x, y - 0.17), (x - 0.16, y)], 6), BLACK, 0)


@strip(0.30, 0.40, 0.10)
def records(b):
    """A wall of records; every third one is awake."""
    for j in range(2):
        for i in range(-1, 5):
            x, y = 0.625 + 1.25 * i + 0.625 * j, 0.80 + 1.32 * j; record(b, x, y, 0.55, W1, rings_=3, ink=MUD)
            if (i + 2 * j) % 3 == 0:
                b.disc(x, y, 0.30, W1, 0.045); b.disc(x + 0.05, y - 0.03, 0.155, BLACK, 0); b.disc(x + 0.05, y - 0.03, 0.055, W1, 0)
    _lip(b, 3.12, SHORT)


def riley(b):
    """Vertical grooves that will not stand still."""
    y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); x /= b.kx; y /= b.ky; f = (x + 0.15 * np.sin(y * 3.4) + 0.05 * np.sin(y * 7.0 + 1)) / 0.625; q = np.abs((f % 1.0) - 0.5); w = 0.24 + 0.06 * np.sin(y * 3.4 + 1.2); b.lay(Image.fromarray((np.clip((w - q) * 0.625 * b.kx + 0.5, 0, 1) * 255).astype(np.uint8)), "#d093ae"); _lip(b, 3.12, SHORT)


def fans(b):
    """Half records, laid like roof tiles."""
    b.im.paste(b.col(W1), (0, 0, b.W, b.H))
    for j in range(8, -1, -1):
        for i in range(-1, 6):
            x, y = 0.5 + i * 1.0 + 0.5 * (j % 2), -0.12 + j * 0.42; b.disc(x, y, 0.56, W1, 0.05)
            for r, c in ((0.43, GROOVE), (0.29, GROOVE)):
                q = oval(x, y, r); b.stroke(np.concatenate([q, q[:1]]), 0.075, c, 0)
            b.disc(x, y, 0.16, SHADE, 0)
    _lip(b, 3.12, SHORT)


def wedge(b):
    """Sound foam: pyramid studs, all lit from above, with a black joint between them."""
    n, h = 10, 0.5
    for j in range(7):
        for i in range(n):
            x, y = i * h, j * h; c = (x + h / 2, y + h * 0.54); e = 0.022; k = [(x + e, y + e), (x + h - e, y + e), (x + h - e, y + h - e), (x + e, y + h - e)]
            b.fill([(x, y), (x + h, y), (x + h, y + h), (x, y + h)], BLACK, 0)
            for (p, q), col in zip(((0, 1), (1, 2), (2, 3), (3, 0)), (MUD, "#c98ba6", W1, "#e8c4d4")):
                b.fill([k[p], k[q], c], col, 0)
    _lip(b, 3.12, SHORT)


def melt(b):
    """Bricks that stood too close to the furnace."""
    b.im.paste(b.col(MUD), (0, 0, b.W, b.H)); g = np.random.default_rng(3); h = 0.41; R = g.uniform(-1, 1, (9, 8, 3))
    for j in range(8):
        for i in range(-1, 8):
            a = R[j, i % 8]; x = (i + 0.5 * (j % 2)) * 0.625 * 1.0 + 0.02; y = 0.02 + j * h; w = 0.565; s = 0.05 * a[0]; d = 0.10 * max(a[1], 0)
            b.fill(smooth([(x + 0.03, y + 0.04 + s * 0.4), (x + w * 0.45, y + 0.03 - d), (x + w - 0.03, y + 0.05 - s * 0.4), (x + w, y + h * 0.5), (x + w - 0.04, y + h - 0.04), (x + w * 0.5, y + h - 0.03 - 0.02 * a[2]), (x + 0.04, y + h - 0.05), (x, y + h * 0.5)], 6), W1 if a[2] > -0.6 else "#e2b8ca", 0)
    _lip(b, 3.12, SHORT)


def _rail(b, y=1.16):
    _bar(b, y, 1.4); _bar(b, -0.2, 0.13)


@strip(0.22, 0.42, 0.08, 0.02)
def puddle(b):
    """Skirting: a puddle that looks at your shoes."""
    _rail(b); x = np.linspace(-0.2, 5.2, 110); y = 0.30 + 0.16 * np.sin(x * 2 * math.pi / 2.5) + 0.12 * np.sin(x * 2 * math.pi / 1.25 + 1.0) + 0.05 * np.sin(x * 2 * math.pi / 0.625); b.fill(np.concatenate([[(-0.2, -0.2)], np.stack([x, y], 1), [(5.2, -0.2)]]), BLACK, 0)
    for c in (0.42, 2.92, 1.68, 4.18):
        y = 0.24 + 0.16 * math.sin(c * 2 * math.pi / 2.5) + 0.12 * math.sin(c * 2 * math.pi / 1.25 + 1.0); [(b.disc(c + e * 0.10, y, 0.082, W1, 0), b.disc(c + e * 0.10 + 0.02, y + 0.02, 0.036, BLACK, 0)) for e in (-1, 1)]


@strip(0.22, 0.42, 0.08, 0.02)
def lip(b):
    """Skirting, edges of holes, steps: wax runs over the rail."""
    _bar(b, -0.2, 0.13); _lip(b, 1.08, [0.25, 0.55, 0.18, 0.38, 0.70, 0.30, 0.16, 0.48, 0.22, 0.62, 0.34, 0.20], up=0.4)


def wave(b):
    """The sound of the room."""
    _rail(b)
    for i in range(24):
        x = (i + 0.5) * 5 / 24; h = 0.10 + 0.33 * abs(math.sin(i * 2 * math.pi / 24 * 3) * math.cos(i * 2 * math.pi / 24 * 2 + 0.4)) + 0.05 * (i % 2); b.fill([(x - 0.062, 0.64 - h), (x + 0.062, 0.64 - h), (x + 0.062, 0.64 + h), (x - 0.062, 0.64 + h)], BLACK if i % 3 else MUD, 0)


def candy(b):
    """Candle stripes."""
    for i in range(-3, 9):
        b.fill([(i * 0.625, -0.1), (i * 0.625 + 0.3125, -0.1), (i * 0.625 + 1.35, 1.35), (i * 0.625 + 1.0375, 1.35)], "#c98ba6", 0)
    _rail(b)


def runner(b):
    """The way to the hall: drops of wax, running (+x)."""
    b.im.paste(b.col(BLACK), (0, 0, b.W, b.H)); a = Image.new("L", (b.W, b.H), 0)
    for s in (-5, -2.5, 0, 2.5, 5):
        x = 1.75 + s; q = smooth([(x + 0.50, 1.2), (x + 0.28, 1.66), (x - 0.18, 1.70), (x - 0.75, 1.36), (x - 1.45, 1.2), (x - 0.75, 1.04), (x - 0.18, 0.70), (x + 0.28, 0.74)], 8); a = ImageChops.lighter(a, b.mask(q))
    D = dist(b, a, 5.0); b.lay(rings(b, D, 0.20, 0.34, 0.14, 0.75), "#8a8a8a"); b.lay(a, W1); _bar(b, 0.07, 0.16, W1); _bar(b, 2.24, 2.33, W1)
    for s in (-2.5, 0, 2.5):
        for e in (-1, 1):
            b.disc(1.88 + s, 1.2 + e * 0.17, 0.115, BLACK, 0); b.disc(1.91 + s, 1.2 + e * 0.16, 0.04, W1, 0)


STRIPS = {"flow": (3.25, 260, flow), "drips": (3.25, 215, longdrips), "records": (3.25, 230, records), "riley": (3.25, 125, riley), "fans": (3.25, 215, fans), "wedge": (3.25, 150, wedge), "melt": (3.25, 190, melt), "puddle": (1.25, 110, puddle), "lip": (1.25, 105, lip), "wave": (1.25, 90, wave), "candy": (1.25, 80, candy), "runner": (2.4, 145, runner)}


# ================================================================================================= patterns for floors and ceilings (one tile = 2.5 m)
CALM, SHADOW = "#e9c8d4", "#b38b9f"                                                   # third coat: floors and ceilings step back behind the wall


def _tile(size, back=W1):
    b = Ink(2.5, 2.5, back, size=(size, size), ss=3); y, x = np.mgrid[0:b.H, 0:b.W].astype(np.float32); return b, x / b.kx, b.h - y / b.ky


def _im(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def vinyl(size):
    """Floor: quarter records in every square, so that the grooves wander off."""
    b, x, y = _tile(size); c = 1.25; i, j = np.floor(x / c).astype(int), np.floor(y / c).astype(int); u, v = x - i * c, y - j * c; t = (i + j) % 2 == 1; u = np.where(t, c - u, u); r0, r1 = np.hypot(u, v), np.hypot(c - u, c - v); near = r0 < c - 0.0; r = np.where(near, r0, r1); f = r / 0.25; q = np.abs((f % 1.0) - 0.5)
    b.lay(_im((0.24 - q) * 0.25 * b.kx + 0.5), CALM); b.lay(_im((0.030 - np.abs(r0 - c)) * b.kx + 0.5), BLACK); b.lay(_im((0.125 - np.minimum(r0, r1)) * b.kx + 0.5), BLACK); return b.array(0.03, 1)


def pools(size):
    """Floor: puddles, and the grooves that run round them."""
    b, x, y = _tile(size); b.im.paste(KEY, (0, 0, b.W, b.H))
    for px, py, k, s in ((0.70, 0.75, 0.42, 1), (1.95, 1.80, 0.36, 2), (0.55, 1.98, 0.17, 3), (1.90, 0.55, 0.20, 4), (1.28, 1.32, 0.11, 5)):
        a = np.linspace(0, 2 * math.pi, 9, endpoint=False); r = k * (1 + 0.22 * np.sin(a * 3 + s) + 0.12 * np.sin(a * 2 + 2 * s)); q = np.stack([px + 1.18 * r * np.cos(a), py + 0.9 * r * np.sin(a)], 1)
        for dx in (-2.5, 0, 2.5):
            for dy in (-2.5, 0, 2.5):
                b.fill(smooth(q + [dx, dy], 8), SHADOW, 0.045, wob=0); b.stroke(oval(px + dx, py + dy, k * 0.75, k * 0.55, 0, 10, 115, 165), 0.045, W1, 0, taper=True)
    field(b, W1, CALM, 0.25, 0.40, start=0.09, per=2.5, warp=0.03, both=True); return b.array(0.03, 2)


def check(size):
    """Floor: a chessboard that got warm."""
    b, x, y = _tile(size); k = 2 * math.pi / 2.5; X, Y = x + 0.075 * np.sin(2 * k * y) + 0.03 * np.sin(3 * k * x), y + 0.075 * np.sin(2 * k * x + 1.0) + 0.03 * np.sin(3 * k * y); w = math.pi / 0.625; s = np.sin(X * w) * np.sin(Y * w); g = np.hypot(*np.gradient(s)) + 1e-4; b.lay(_im(-s / g + 0.5), SHADOW); b.lay(_im((0.022 * b.kx * g - np.abs(s)) / g + 0.5), BLACK); return b.array(0.03, 3)


def swirl(size):
    """Ceiling: smoke, or the grain of something that was never wood."""
    b, x, y = _tile(size); k = 2 * math.pi / 2.5; F = 3.2 * (np.sin(k * x + 1.4 * np.sin(k * y)) + 0.7 * np.sin(k * (y + x) + 0.9 * np.sin(k * x) + 2) + 0.35 * np.sin(2 * k * y - k * x + 1)); q = np.abs((F % 1.0) - 0.5); g = np.hypot(*np.gradient(F)) + 1e-4; b.lay(_im((0.25 - q) / g + 0.5), CALM); return b.array(0.03, 4)


def rain(size):
    """Ceiling: drops fall into a ceiling full of wax."""
    b, x, y = _tile(size); D = np.full(x.shape, 9.0, np.float32)
    P = ((0.55, 0.60, 0.0), (1.75, 0.45, 0.10), (2.15, 1.55, 0.05), (1.05, 1.70, 0.14), (0.15, 2.25, 0.02))
    for px, py, o in P:
        d = np.hypot((x - px + 1.25) % 2.5 - 1.25, (y - py + 1.25) % 2.5 - 1.25); D = np.minimum(D, d + 0 * o)
    b.lay(rings(b, D, 0.21, 0.42, 0.10), CALM)
    for px, py, o in P:
        for dx in (-2.5, 0, 2.5):
            for dy in (-2.5, 0, 2.5):
                b.disc(px + dx, py + dy, 0.10, BLACK, 0)
    return b.array(0.03, 5)


def pellets(size):
    """A heap of wax beads, one tile = 1.25 m: dark beads with a light, now and then a colored one, now and then one that is awake."""
    b = Ink(1.25, 1.25, "#0c0818", size=(size, size), ss=4); g = np.random.default_rng(5); n = 8; q = 1.25 / n; cs = ["#4a3a8c"] * 5 + ["#5c49a8"] * 4 + ["#ff3f8e", "#18c4cc", "#ffd21a", "#ff7a1a"]
    for j in range(n):
        for i in range(n):
            x, y = (i + 0.5 * (j % 2) + 0.25) * q + g.uniform(-0.012, 0.012), (j + 0.5) * q + g.uniform(-0.012, 0.012); c = cs[int(g.integers(len(cs)))]; r = q * g.uniform(0.42, 0.50); a = g.uniform(0, 180)
            for dx in (-1.25, 0, 1.25):
                b.disc(x + dx, y, r, c, 0.012); b.disc(x + dx - r * 0.35, y + r * 0.35, r * 0.20, W1, 0)
    return b.array(0.0, 1)


def scrap(size):
    """A hill of broken records, one tile = 2.5 m."""
    b = Ink(2.5, 2.5, "#0c0818", size=(size, size), ss=4); g = np.random.default_rng(9); n = 7; q = 2.5 / n; cs = ["#3c2f7c"] * 5 + ["#54429c"] * 4 + ["#ff3f8e", "#18c4cc", "#ffd21a", "#8f4df2", "#ff7a1a"]
    for i in g.permutation(n * n):
        x, y = (i % n + 0.5) * q + g.uniform(-0.06, 0.06), (i // n + 0.5) * q + g.uniform(-0.06, 0.06); a = g.uniform(0, 6.28); r = q * g.uniform(1.05, 1.35); c = cs[int(g.integers(len(cs)))]; w = g.uniform(0.9, 1.7); t = np.linspace(a, a + w, 5)
        for dx in (-2.5, 0, 2.5):
            for dy in (-2.5, 0, 2.5):
                o = np.array([x + dx - 0.5 * r * math.cos(a + w / 2), y + dy - 0.5 * r * math.sin(a + w / 2)]); arc = lambda f: o + f * r * np.stack([np.cos(t), np.sin(t)], 1)      # noqa: E731
                b.fill(np.concatenate([[o], arc(1.0)]), c, 0.026); b.stroke(arc(0.72), 0.018, W1 if c not in cs[:9] else "#a08cf0", 0)
    return b.array(0.0, 2)


WRAPS = {"vinyl": vinyl, "pools": pools, "check": check, "swirl": swirl, "rain": rain}
