"""Helpers of part C (pump12 hand50 drum45 vec amr50 hyper2 drum12 xbow lever): eyes, jaws, plates, spikes, feathers, tones.
All points are in the canvas' current coordinates (gun millimeters, or local ones inside `with cv.at(...)`)."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, normals, resample

BONE, BONE_D = '#fff0d2', '#d59a5e'


def ramp(a, ta, b, tb, ax='u'):
    """Halftone tone from ta at a to tb at b along u (or v), gun millimeters."""
    return lambda u, v: np.clip(ta + ((u if ax == 'u' else v) - a) / (b - a) * (tb - ta), min(ta, tb), max(ta, tb)) + 0 * u + 0 * v


def glow(c, r0, t0, r1, t1, sq=1.0): return lambda u, v: np.clip(t0 + (np.hypot(u - c[0], (v - c[1]) / sq) - r0) / (r1 - r0) * (t1 - t0), min(t0, t1), max(t0, t1))


def dot(cv, c, a, b=None, deg=0, color=None): return cv.put(cv.mask(ellipse(c, a, b, deg)), color)


def panel(cv, z0, z1, y0, y1, fill, tone=None, amount=None, pitch=2.8):
    M = cv.rect(z0, z1, y0, y1); cv.put(M, fill)
    if tone: cv.screen(M, amount, tone, pitch)
    return M


def both(cv):
    """for f in both(cv): draws the block twice, mirrored about the local axis u = 0."""
    for flip in (False, True):
        with cv.at((0, 0), 1.0, 0, flip): yield -1 if flip else 1


def line(cv, pts, w, color=None): cv.brush(pts, w, color, taper=(0, 0), smooth=False)


def outline(cv, P, w, color=None): cv.brush(np.vstack([P, P[:2]]), w, color, taper=(0, 0), smooth=False)


def eye(cv, c, a, b=None, deg=0, ball=BONE, shade='#d8a878', iris='#ffd21f', iris_d='#ff7a12', r=.62, look=(0, 0), pupil='dot', line=3.0, lid=None, lid_y=(.35, .35), low=None, low_y=(-.6, -.6), veins=0, vein='#e0284a', seed=0, sag=.06):
    """A big eye: ball, iris with rays, pupil ('dot', 'slit', 'wide', 'pin'), two glints; lid / low = color of a lid above / below the line lid_y
    (heights at the left and right end, fractions of b)."""
    b = a if b is None else b
    with cv.at(c, 1.0, deg):
        M = cv.shape(ellipse((0, 0), a, b), ball, line, tone=shade, R=b * .7, depth=.45, smooth=False)
        with cv.inside(M):
            rng = np.random.default_rng(seed)
            for t in np.linspace(0, 2 * np.pi, veins, endpoint=False) if veins else (): t += rng.normal(0, .15); cv.brush([(a * 1.02 * np.cos(t), b * 1.02 * np.sin(t)), (a * .82 * np.cos(t + .12), b * .82 * np.sin(t + .12)), (a * .66 * np.cos(t - .05), b * .66 * np.sin(t - .05))], 1.2, vein, taper=(0, .8))
            R = r * b; q = np.array(look, float); I = cv.shape(ellipse(q, R), iris, line * .7, tone=iris_d, R=R * .8, depth=.6, smooth=False)
            with cv.inside(I): cv.rays(q, R * .62, R * 1.02, 18, 1.0, seed=seed)
            cv.put(cv.mask(ellipse(q, *dict(dot=(R * .46, R * .46), slit=(R * .22, R * .92), wide=(R * .92, R * .24), pin=(R * .26, R * .26))[pupil]))); g = q + (-.36 * R, .42 * R); cv.put(cv.mask(ellipse(g, R * .25, R * .20, 30)), '#ffffff'); cv.put(cv.mask(ellipse(q + (.36 * R, -.36 * R), R * .11)), '#ffffff')
            for col, (l, rr), up in ((lid, lid_y, 1), (low, low_y, -1)):
                if col: t = np.linspace(-1.2, 1.2, 25); y = (l + (rr - l) * (t + 1) / 2 + up * sag * (1 - t * t)) * b; cv.put(cv.mask(np.vstack([np.stack([t * a, y], 1), [(a * 1.3, up * b * 1.7), (-a * 1.3, up * b * 1.7)]])), col); cv.brush(np.stack([t * a, y], 1), line * 1.05, taper=(0, 0), smooth=False)
    return M


def along(p, t): p = np.asarray(p, float); s = np.linspace(0, 1, len(p)); return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], -1)


def jaws(cv, lip, jaw, up, lo, gum='#4d0716', fill=BONE, tone=BONE_D, line=1.4, lean=0.0, tongue=None, edge=1.7):
    """An open mouth between two curves that both run from the corner to the front. up / lo: teeth as (place 0..1, length, width). tongue(cv) draws behind the teeth."""
    L, J = resample(path(lip), 1.0), resample(path(jaw), 1.0); P = np.vstack([L, J[::-1]]); cv.brush(np.vstack([P, P[:2]]), line * edge, taper=(0, 0), smooth=False); M = cv.put(cv.mask(P), gum)
    if tongue:
        with cv.inside(M): tongue(cv)
    for t, h, w in lo: q = along(J, t); cv.tooth(q + (0, -2.5), q + (lean, h), w, fill=fill, tone=tone, line=line)
    for t, h, w in up: q = along(L, t); cv.tooth(q + (0, 2.5), q + (lean, -h), w, fill=fill, tone=tone, line=line)
    return M


def grin(cv, up, lo, n, fill=BONE, tone=BONE_D, line=2.4, heavy=1.5, skew=0.0, bite=.86):
    """Clenched fangs that lock: a light band with one zigzag. up / lo run left to right."""
    U, W = resample(path(up), .8), resample(path(lo), .8); P = np.vstack([U, W[::-1]]); outline(cv, P, line * heavy); M = cv.put(cv.mask(P), fill)
    with cv.inside(M):
        cv.screen(M, .22, tone, 2.4); z = []
        for i in range(2 * n + 1): t = np.clip((i + skew) / (2 * n), 0, 1); a, b = along(U, t), along(W, t); z.append(a + (b - a) * (bite if i % 2 else 1 - bite))
        cv.brush(z, line, taper=(0, 0), smooth=False, wob=.08)
    return M


def spike(cv, base, tip, w, fill=BONE, tone=BONE_D, ring='#ffc22e', ring_d='#b5661a', line=1.8):
    """A cone stud on leather: brass ring at the foot, one lit and one shaded face."""
    a, b = np.asarray(base, float), np.asarray(tip, float); d = (b - a) / np.linalg.norm(b - a); g = np.degrees(np.arctan2(d[1], d[0])) - 90; cv.shape(ellipse(a, w * .66, w * .34, g), ring, line, tone=ring_d, R=w * .25, smooth=False); n = np.array([-d[1], d[0]]); e = ellipse(a, w * .5, w * .22, g, 40); e = e[((e - a) @ d) <= .01]; e = e[np.argsort((e - a) @ n)]
    P = np.vstack([b[None], e]); M = cv.shape(P, fill, line, tone=tone, R=w * .45, depth=.5, smooth=False)
    with cv.inside(M): cv.put(cv.mask(np.array([b, a - n * w * .12 - d * w * .3, a - n * w * .7 - d * w * .3])), tone); cv.brush([a + n * w * .22 + d * 3, b - d * 9 + n * w * .05], 1.3, '#ffffff', taper=(.2, .6))
    return M


def feather(cv, a, b, w, fill, tone, bend=0.0, line=2.0, nick=(), shaft=True, tip=None, tip_at=.68, **k):
    """A flight feather from a to b; nick = places (0..1) where the vane is split; tip = color of its end."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); n = np.array([-d[1], d[0]]) / L; t = np.linspace(0, 1, 50); p = a + d * t[:, None] + n * (4 * bend * t * (1 - t))[:, None]; ww = w * .5 * np.interp(t, [0, .12, .55, .85, .95, 1], [.35, .75, 1.0, .86, .5, .05]); M = cv.shape(ribbon(p, ww), fill, line, tone=tone, R=w * .45, smooth=False, **k); m = normals(p)
    with cv.inside(M):
        if tip: i = int(tip_at * 49); cv.put(cv.mask(ribbon(p[i:], w)), tip); cv.brush([p[i] + m[i] * w, p[i] - m[i] * w], line * .5, taper=(0, 0), smooth=False)
        if shaft: cv.brush(p[2:44], line * .8, taper=(0, .8), smooth=False)
        for q in nick: i = int(q * 49); s = 1 if i % 2 else -1; cv.brush([p[i] + m[i] * s * w * .58, p[max(0, i - 3)] + m[i] * s * w * .3, p[max(0, i - 6)] + m[i] * s * w * .06], line * .9, taper=(0, .8))
    return M


def spines(cv, p, side, L, w, gap, fill, tone, lean=.4, line=1.1, seed=0, a=.05, b=.95, vary=.35):
    """A row of thorns on one side of a path (dense points); L, w: number or values along it."""
    p = resample(np.asarray(p, float), 1.0); n = normals(p) * side; t = np.stack([n[:, 1], -n[:, 0]], 1) * side; rng = np.random.default_rng(seed); s = a * len(p); q = np.linspace(0, 1, len(p)); LL = np.interp(q, np.linspace(0, 1, np.size(L)), np.ravel(L)); W = np.interp(q, np.linspace(0, 1, np.size(w)), np.ravel(w))
    while s < b * len(p) - 1: i = int(s); l = LL[i] * (1 + vary * (rng.random() - .5)); cv.shape(horn(p[i] - n[i] * 2, p[i] + n[i] * l + t[i] * l * lean, W[i], 0), fill, line, tone=tone, R=W[i] * .5, smooth=False, pitch=2.0); s += gap * (1 + .2 * (rng.random() - .5))


def drop(cv, c, s, fill, tone, line=1.4):
    """A falling drop, tip up."""
    with cv.at(c, s): M = cv.shape([(0, 12, 1), (-4, 2), (-6, -5), (0, -11), (6, -5), (4, 2)], fill, line, tone=tone, R=5); dot(cv, (-2, -4), 1.5, 2.4, 20, '#ffffff'); return M


def bone(cv, a, b, w, fill=BONE, tone=BONE_D, line=2.0, knob=1.0, **k):
    """A cartoon bone from a to b, shaft half width w."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a); L = np.linalg.norm(d); g = np.degrees(np.arctan2(d[1], d[0])); r = w * 1.25 * knob
    with cv.at(a, 1.0, g): return cv.shape([(r * .3, r * 1.75), (r * 1.5, r * 1.5), (r * 2.1, w * .95), (L * .5, w * .8), (L - r * 2.1, w * .95), (L - r * 1.5, r * 1.5), (L - r * .3, r * 1.75), (L + r * .5, r * .95), (L - r * .1, 0), (L + r * .5, -r * .95), (L - r * .3, -r * 1.75), (L - r * 1.5, -r * 1.5), (L - r * 2.1, -w * .95), (L * .5, -w * .8), (r * 2.1, -w * .95), (r * 1.5, -r * 1.5), (r * .3, -r * 1.75), (-r * .5, -r * .95), (r * .1, 0), (-r * .5, r * .95)], fill, line, tone=tone, R=w * 1.2, **k)
