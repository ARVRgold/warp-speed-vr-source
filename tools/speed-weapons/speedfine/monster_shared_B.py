"""MIDNIGHT MONSTERS, part B: a few extra stamps on top of monster_kit for rfb fal s85 smaw dt11 awp m60 uzis matadors gl40."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals


def ramp(a, ta, b, tb, ax='u'):
    """Halftone tone that runs from ta at a to tb at b along u (or v)."""
    return lambda u, v: np.clip(ta + ((u if ax == 'u' else v) - a) / (b - a) * (tb - ta), min(ta, tb), max(ta, tb)) + 0 * u + 0 * v


def glow(c, r0, t0, r1, t1, sq=1.0):
    """Tone by distance from a point (world mm)."""
    return lambda u, v: np.clip(t0 + (np.hypot(u - c[0], (v - c[1]) / sq) - r0) / (r1 - r0) * (t1 - t0), min(t0, t1), max(t0, t1))


def lid(cv, pts, fill, tone=None, line=2.2, pitch=1.9, amount=None):
    """An eye opening: thick ink round it, color inside. Returns its mask for the pupil."""
    e = path(pts, True); cv.brush(np.vstack([e, e[:2]]), line, taper=(0, 0), smooth=False); E = cv.put(cv.mask(e), fill)
    if tone: cv.screen(E, .35 if amount is None else amount, tone, pitch)
    return E


def dot(cv, c, a, b=None, deg=0, color=None): return cv.put(cv.mask(ellipse(c, a, b, deg)), color)


def heart(cv, c, s, fill, tone, line=1.4, deg=0):
    with cv.at(c, s, deg): return cv.shape([(0, -10, 1), (-6, -4), (-11, 3), (-8, 9.5), (-3, 9.5), (0, 5, 1), (3, 9.5), (8, 9.5), (11, 3), (6, -4)], fill, line, tone=tone, R=5, hi='#ffffff')


def spines(cv, p, side, L, w, gap, fill, tone, lean=.4, line=1.1, seed=0, a=.05, b=.95, vary=.35):
    """A row of thorns standing on one side of a path (points as drawn, already smooth); L, w: number or values along it."""
    p = resample(np.asarray(p, float), 1.0); n = normals(p) * side; t = np.stack([n[:, 1], -n[:, 0]], 1) * side; rng = np.random.default_rng(seed); s = a * len(p); q = np.linspace(0, 1, len(p)); LL = np.interp(q, np.linspace(0, 1, np.size(L)), np.ravel(L)); W = np.interp(q, np.linspace(0, 1, np.size(w)), np.ravel(w))
    while s < b * len(p) - 1: i = int(s); l = LL[i] * (1 + vary * (rng.random() - .5)); cv.shape(horn(p[i] - n[i] * 2, p[i] + n[i] * l + t[i] * l * lean, W[i], 0), fill, line, tone=tone, R=W[i] * .5, smooth=False, pitch=2.0); s += gap * (1 + .2 * (rng.random() - .5))


def feather(cv, a, b, w, fill, tone, line=1.5, bend=0.0, quill=True, hi=None, notch=None):
    """One feather from its root a to its tip b."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; m = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-6); f = lambda t, o: tuple(a + d * t + m * (o * w + bend * np.sin(np.pi * t)))                       # noqa: E731
    M = cv.shape([f(0, .12) + (1,), f(.28, .44), f(.62, .5), f(.88, .3), f(1, 0) + (1,), f(.88, -.3), f(.62, -.5), f(.28, -.44), f(0, -.12) + (1,)], fill, line, tone=tone, R=w * .5, hi=hi)
    if quill: cv.brush([f(.02, 0), f(.5, 0), f(.92, 0)], [line * .75, line * .6, line * .4], taper=(0, .6))
    if notch:
        with cv.inside(M):
            for t in notch: cv.brush([f(t, .02), f(t - .10, .5)], line * .55, taper=(0, .6)); cv.brush([f(t + .06, -.02), f(t - .04, -.5)], line * .55, taper=(0, .6))
    return M


def curls(cv, M, pitch, r, w, color=None, seed=0, turns=1.6, light=None):
    """Wool: little spirals packed over a mask."""
    rng = np.random.default_rng(seed); u, v = cv._uv(M); h, k = M.m.shape; row = 0
    with cv.inside(M):
        for b in np.arange(v.min(), v.max() + pitch, pitch * .86):
            row += 1
            for a in np.arange(u.min() + (row % 2) * pitch * .5, u.max() + pitch, pitch):
                q = np.array([a, b]) + rng.normal(0, pitch * .10, 2); i, j = int((cv.v0 + cv.h - q[1]) * cv.k) - M.y0, int((q[0] - cv.u0) * cv.k) - M.x0
                if not (0 <= i < h and 0 <= j < k) or not M.m[i, j]: continue
                s = rng.choice([-1, 1]); a0 = rng.uniform(-.5, 1.6); t = np.linspace(0, 1, 26); g = a0 + s * t * 2 * np.pi * turns; R = r * (1 - .86 * t) * rng.uniform(.88, 1.12); P = q + np.stack([R * np.cos(g), R * np.sin(g)], 1)
                if light: cv.brush(P + (-.8, .9), w * .8, light, taper=(.1, .4), smooth=False)
                cv.brush(P, [w, w * .9, w * .6], color, taper=(.08, .3), smooth=False)


def rivets(cv, pts, r, fill, tone, line=1.0):
    for q in pts: cv.shape(ellipse(q, r), fill, line, tone=tone, R=r, smooth=False); cv.put(cv.mask(ellipse(np.asarray(q, float)[:2] + (-r * .3, r * .35), r * .28)), '#ffffff')


def puff(cv, c, r, fill, tone, n=9, line=1.6, seed=0, squash=.8):
    """A comic cloud: a closed row of lobes."""
    rng = np.random.default_rng(seed); out = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False) + rng.random()
    for i in range(n):
        g0, g1 = a[i], a[i] + 2 * np.pi / n; k = r * rng.uniform(.9, 1.12); p0 = np.array([np.cos(g0), np.sin(g0) * squash]) * r * .82; p1 = np.array([np.cos(g1), np.sin(g1) * squash]) * r * .82; g = (g0 + g1) / 2; m = np.array([np.cos(g), np.sin(g) * squash]) * k * 1.32; t = np.linspace(0, 1, 9)[:-1, None]; out.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * m + t * t * p1)
    return cv.shape(np.vstack(out) + np.asarray(c, float), fill, line, tone=tone, R=r * .5, smooth=False)


def fleece(cv, M, pitch, r, w, fill, tone, light=None, seed=0, turns=1.25, line=1.3):
    """Thick wool: round locks laid over each other from the bottom up, each with its curl drawn in."""
    rng = np.random.default_rng(seed); u, v = cv._uv(M); h, k = M.m.shape; row = 0
    with cv.inside(M):
        for b in np.arange(v.min() - r, v.max() + r, pitch * .80):
            row += 1
            for a in np.arange(u.min() - r + (row % 2) * pitch * .5, u.max() + r, pitch):
                q = np.array([a, b]) + rng.normal(0, pitch * .09, 2); i, j = int(np.clip((cv.v0 + cv.h - q[1]) * cv.k - M.y0, 0, h - 1)), int(np.clip((q[0] - cv.u0) * cv.k - M.x0, 0, k - 1))
                if not M.m[max(0, i - int(r * cv.k)):i + int(r * cv.k) + 1, max(0, j - int(r * cv.k)):j + int(r * cv.k) + 1].any(): continue
                R = r * rng.uniform(.9, 1.12); sg = rng.choice([-1, 1]); a0 = rng.uniform(-.3, 1.2) if sg < 0 else rng.uniform(1.9, 3.4); cv.put(cv.mask(ellipse(q, R + line))); L = cv.put(cv.mask(ellipse(q, R)), fill); cv.screen(L, lambda x, y, q=q, R=R: np.clip(.34 - ((y - q[1]) * .8 - (x - q[0]) * .45) / R * .5, 0, .85) + 0 * x + 0 * y, tone, 2.4)
                t = np.linspace(0, 1, 24); g = a0 + sg * t * 2 * np.pi * turns; k_ = R * (1 - .84 * t) * .80; P = q + np.stack([k_ * np.cos(g), k_ * np.sin(g)], 1); cv.brush(P, [w, w, w * .6], taper=(.12, .3), smooth=False)
                if light: g = np.radians(np.linspace(95, 165, 9)); cv.brush(q + np.stack([np.cos(g), np.sin(g)], 1) * R * .84, w * .75, light, taper=(.3, .3), smooth=False)
