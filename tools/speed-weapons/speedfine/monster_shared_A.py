"""Helpers of part A (akm spr px4 m1014 p90 mp5 mp9 tec9 1911 magnum): big eyes, jaws, clenched grins, flames, slime, feathers.
All points are in the canvas' current coordinates (gun millimeters, or local ones inside `with cv.at(...)`)."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, normals, resample

BONE, BONE_D = '#fff0d2', '#d59a5e'


def eye(cv, c, a, b=None, deg=0, ball=BONE, shade='#d8a878', iris='#ffd21f', iris_d='#ff7a12', r=.62, look=(0, 0), pupil='dot', line=3.0, lid=None, lid_y=(.35, .35), low=None, low_y=(-.6, -.6), veins=0, seed=0):
    """A big eye: ball, iris with rays, pupil ('dot', 'slit' or 'wide'), two glints. lid / low: color of a lid that covers the eye above / below the line
    lid_y (heights at the left and right end, as fractions of b)."""
    b = a if b is None else b
    with cv.at(c, 1.0, deg):
        M = cv.shape(ellipse((0, 0), a, b), ball, line, tone=shade, R=b * .7, depth=.45, smooth=False)
        with cv.inside(M):
            rng = np.random.default_rng(seed)
            for t in np.linspace(0, 2 * np.pi, veins, endpoint=False) if veins else (): t += rng.normal(0, .15); cv.brush([(a * 1.02 * np.cos(t), b * 1.02 * np.sin(t)), (a * .82 * np.cos(t + .12), b * .82 * np.sin(t + .12)), (a * .66 * np.cos(t - .05), b * .66 * np.sin(t - .05))], 1.2, '#e0284a', taper=(0, .8))
            R = r * b; q = np.array(look, float); I = cv.shape(ellipse(q, R), iris, line * .75, tone=iris_d, R=R * .8, depth=.6, smooth=False)
            with cv.inside(I): cv.rays(q, R * .62, R * 1.02, 18, 1.0, seed=seed)
            cv.put(cv.mask(ellipse(q, *dict(dot=(R * .42, R * .42), slit=(R * .20, R * .92), wide=(R * .92, R * .22))[pupil]))); g = q + (-.36 * R, .42 * R); cv.put(cv.mask(ellipse(g, R * .24, R * .20, 30)), '#ffffff'); cv.put(cv.mask(ellipse(q + (.34 * R, -.36 * R), R * .10)), '#ffffff')
            for col, (l, rr), up in ((lid, lid_y, 1), (low, low_y, -1)):
                if col: cv.put(cv.mask(np.array([(-a * 1.2, l * b), (a * 1.2, rr * b), (a * 1.2, up * b * 1.6), (-a * 1.2, up * b * 1.6)], float)), col); cv.brush([(-a * 1.1, l * b), (0, (l + rr) / 2 * b + up * b * .06), (a * 1.1, rr * b)], line * 1.05, taper=(0, 0))
    return M


def _along(p, t): s = np.linspace(0, 1, len(p)); return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], -1)


def jaws(cv, lip, jaw, up, lo, gum='#4d0716', fill=BONE, tone=BONE_D, line=1.4, lean=0.0, tongue=None):
    """An open mouth between two curves that both run from the corner to the front. up / lo: teeth as (place 0..1 along the curve, length, width).
    tongue(cv): draws inside the mouth, behind the teeth."""
    L, J = resample(path(lip), 1.0), resample(path(jaw), 1.0); P = np.vstack([L, J[::-1]]); cv.brush(np.vstack([P, P[:2]]), line * 1.7, taper=(0, 0), smooth=False); M = cv.put(cv.mask(P), gum)
    if tongue:
        with cv.inside(M): tongue(cv)
    for t, h, w in lo: q = _along(J, t); cv.tooth(q + (0, -2.5), q + (lean, h), w, fill=fill, tone=tone, line=line)
    for t, h, w in up: q = _along(L, t); cv.tooth(q + (0, 2.5), q + (lean, -h), w, fill=fill, tone=tone, line=line)
    return M


def grin(cv, up, lo, n, fill=BONE, tone=BONE_D, line=2.4, heavy=1.5, skew=0.0, bite=.86):
    """Clenched fangs that lock into each other: a light band with one zigzag, the kind of mouth that reads from far away. up / lo run left to right."""
    U, W = resample(path(up), .8), resample(path(lo), .8); P = np.vstack([U, W[::-1]]); cv.brush(np.vstack([P, P[:2]]), line * heavy, taper=(0, 0), smooth=False); M = cv.put(cv.mask(P), fill)
    with cv.inside(M):
        cv.screen(M, .22, tone, 2.4); z = []
        for i in range(2 * n + 1): t = np.clip((i + skew) / (2 * n), 0, 1); a, b = _along(U, t), _along(W, t); z.append(a + (b - a) * (bite if i % 2 else 1 - bite))
        cv.brush(z, line, taper=(0, 0), smooth=False, wob=.08)
    return M


def flame(cv, a, b, w, fill, tone=None, line=2.0, wave=.10, turns=1.25, ph=0.0, **k):
    """One long tongue of fire (or hair, or weed) from a to b: w = width at the foot."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / L; t = np.linspace(0, 1, 60); p = a + d * t[:, None] + n * (wave * L * np.sin(2 * np.pi * turns * t + ph) * t * (1.15 - t))[:, None]
    return cv.shape(ribbon(p, np.interp(t, [0, .3, .65, 1], [w * .5, w * .46, w * .26, .25])), fill, line, tone=tone, R=w * .5, smooth=False, **k)


def slime(z0, z1, y, drips, top):
    """Outline of a coat that runs down from `top` to the line y (a number, or f(z)) with drips [(z, length, width)], left to right."""
    f = y if callable(y) else (lambda z: y); p = [(z0, top, 1), (z0, f(z0), 1)]
    for z, L, w in drips: h = w / 2; q = f(z); p += [(z - h * 1.7, q + .5), (z - h * .95, q - min(.3 * L, 8)), (z - h * .72, q - .62 * L), (z - h * .8, q - L + h * .7), (z, q - L), (z + h * .8, q - L + h * .7), (z + h * .72, q - .62 * L), (z + h * .95, q - min(.3 * L, 8)), (z + h * 1.7, q + .5)]
    return p + [(z1, f(z1), 1), (z1, top, 1)]


def feather(cv, a, b, w, fill, tone, bend=0.0, line=2.0, nick=(), shaft=True, tip=None, **k):
    """A flight feather from a to b; nick = places (0..1) where the vane is split; tip = color of its last third."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / L; t = np.linspace(0, 1, 50); p = a + d * t[:, None] + n * (4 * bend * t * (1 - t))[:, None]; ww = w * .5 * np.interp(t, [0, .12, .55, .85, .95, 1], [.35, .75, 1.0, .86, .5, .05]); M = cv.shape(ribbon(p, ww), fill, line, tone=tone, R=w * .45, smooth=False, **k); m = normals(p)
    with cv.inside(M):
        if tip: i = int(.68 * 49); cv.put(cv.mask(ribbon(p[i:], w)), tip)
        if shaft: cv.brush(p[2:44], line * .8, taper=(0, .8), smooth=False)
        for q in nick: i = int(q * 49); s = 1 if i % 2 else -1; cv.brush([p[i] + m[i] * s * w * .58, p[max(0, i - 3)] + m[i] * s * w * .3, p[max(0, i - 6)] + m[i] * s * w * .06], line * .9, taper=(0, .8))
    return M


def bubbles(cv, box, n, r, fill, line=1.3, seed=0, hi='#ffffff'):
    rng = np.random.default_rng(seed); z0, z1, y0, y1 = box
    for _ in range(n): c = (rng.uniform(z0, z1), rng.uniform(y0, y1)); s = rng.uniform(*r); cv.shape(ellipse(c, s), fill, line, R=s * .7, smooth=False); cv.put(cv.mask(ellipse((c[0] - s * .35, c[1] + s * .35), s * .24)), hi)


def bolt(cv, pts, w, fill, tone=None, line=2.0, **k):
    """A comic lightning bolt along a zigzag: thick at the first point, sharp at the last. Runs along the zigzag's overall direction."""
    p = np.asarray(pts, float); d = p[-1] - p[0]; d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]); t = np.linspace(1, 0, len(p))[:, None] ** .7; q = n * w * .5 * t + d * w * .35 * t; return cv.shape(np.vstack([p + q, (p - q)[::-1][1:]]), fill, line, tone=tone, R=w * .5, smooth=False, **k)


def plume(cv, a, b, w, fill, tone, bend=0.0, line=2.0, **k):
    """A pointed body feather or leaf from a to b: fattest at a third, sharp at the end."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / L; t = np.linspace(0, 1, 40); p = a + d * t[:, None] + n * (4 * bend * t * (1 - t))[:, None]
    return cv.shape(ribbon(p, w * .5 * np.interp(t, [0, .3, .65, 1], [.7, 1.0, .72, .02])), fill, line, tone=tone, R=w * .45, smooth=False, **k)


def gem(cv, c, r, fill, tone, light, line=3.0, squash=.9, deg=0):
    """A cut stone seen from the front: six sides, a table and facets."""
    with cv.at(c, 1.0, deg):
        h = lambda q, a0=0: np.array([(q * np.cos(np.radians(a0 + i * 60)), q * squash * np.sin(np.radians(a0 + i * 60))) for i in range(6)])     # noqa: E731
        O, T = h(r), h(r * .55); M = cv.shape(O, fill, line, tone=tone, R=r * .6, depth=.6, smooth=False)
        with cv.inside(M):
            cv.put(cv.mask(np.array([O[1], O[2], T[2], T[1]])), light); cv.put(cv.mask(np.array([O[4], O[5], T[5], T[4]])), tone); [cv.brush([a, b], line * .4, taper=(0, 0), smooth=False) for a, b in zip(O, T)]; cv.brush(np.vstack([T, T[:2]]), line * .45, taper=(0, 0), smooth=False)
            cv.put(cv.mask(np.array([T[2] * .8, T[2] * .8 + (r * .16, 0), T[3] * .5 + (r * .16, 0), T[3] * .5]) + (r * .1, 0)), '#ffffff')
    return M
