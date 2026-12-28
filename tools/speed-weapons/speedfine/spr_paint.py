"""SWARM paint for the SPR: a plague of locusts. Every finish and motif is a procedure of the texel's model position
(mm), normal, baked occlusion and convexity; nothing is sampled from images. No letters, numbers or logos.

Dark, pitted gunmetal with an ochre-rust bloom and dry dust packed in the recesses; a dull bone-tan stock and grip.
Bordered, engraved panels on the receiver flanks, the magwell flanks, the handguard, the magazine and the suppressor
carry raised locusts rubbed bright on their high points: veined wings, segmented abdomens, herringbone hind femora,
spined tibiae. Poses (perched, leaping, in flight with a fanned hindwing), sizes and headings vary; positions come from
a blue-noise scatter whose spacing shrinks toward the muzzle, so the swarm is sparse at the stock and thickest on the
handguard and the can. The butt carries a few dark etched locusts and gnawed, husk-dry wheat stems.
"""
import zlib
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import spr_model as M
from . import shapes as S
from .mk18_paint import edge_wear, crevice, scratches, up, bright_metal, F32

AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]

GUNMETAL = srgb('#26292a'); SHADOW = srgb('#111213'); INSIDE = srgb('#0d0d0e')
RUST = srgb('#7a4a1c'); RUST_DEEP = srgb('#4a2a12'); DUST = srgb('#8a7a5c')
BRIGHT = srgb('#a7a59b'); RELIEF_DARK = srgb('#4b4c47'); RELIEF_BRIGHT = srgb('#d2cbb5'); TARNISH = srgb('#7d6a3f')
BONE = srgb('#8c7d61'); BONE_DARK = srgb('#5c4f39'); BONE_LIT = srgb('#a99a7b'); SEPIA = srgb('#2e2115'); SEPIA_LIT = srgb('#5a4128')
BRASS = srgb('#a88a4e'); BRASS_DARK = srgb('#4d3d22'); STEEL = srgb('#8d8c86')


def metallic(chart):
    return {'steel': .45, 'brass': .7, 'brasscase': .8, 'copper': .8, 'lips': .45, 'carrier': .5, 'carrier_dark': .3, 'barrel': .2}.get(chart.material, 0.)


def H(h): return (np.asarray(h, F32) * .001).astype(F32)


# ============================================================================================ drawing helpers
def smooth_path(points, closed=False, length=.6):
    points = np.asarray(points, float)
    if closed: points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    keep = np.r_[True, np.diff(stops) > 1e-6]; points, stops = points[keep], stops[keep]
    if len(points) < 3: return points
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1] / length)), endpoint=not closed))


def new_canvas(w, h, ppm):
    cv = E.Canvas(w, h, ppm=ppm)
    for k in ('height', 'polish', 'ink', 'border', 'channel'): setattr(cv, k, np.zeros_like(cv.panel))
    return cv


def _put(cv, win, d, height, polish, soft=.12):
    if win is None: return
    y0, y1, x0, x1 = win
    cov = ss(-soft, soft + .35, d); form = ss(0, 1.6, d)
    sl = np.s_[y0:y1, x0:x1]
    sep = ss(-.55, -.05, d) * (1 - cov) * .5                    # a hairline shadow where a new piece overlaps an old one
    cv.height[sl] = cv.height[sl] * (1 - sep) + (height * (.35 + .65 * form) - cv.height[sl] * (1 - sep)) * cov
    cv.polish[sl] = cv.polish[sl] * (1 - sep) + (polish * (.4 + .6 * form) - cv.polish[sl] * (1 - sep)) * cov
    cv.cut[sl] *= 1 - cov * .9; cv.ink[sl] *= 1 - cov


def fill_shape(cv, contour, height, polish):
    contour = np.asarray(contour, float); win = cv._window(contour, 1.5)
    if win is None: return
    x0, y0, x1, y1 = win
    X, Y = np.meshgrid(cv.xs[x0:x1], cv.ys[y0:y1])
    from fine.kit import _inside
    m = _inside(contour, np.column_stack((X.ravel(), Y.ravel()))).reshape(X.shape)
    if not m.any(): return
    d = ((distance_transform_edt(m) - distance_transform_edt(~m)) / cv.ppm).astype(np.float32)
    _put(cv, (y0, y1, x0, x1), d, height, polish)


def fill_stroke(cv, pts, widths, height, polish):
    pts = np.asarray(pts, np.float32); widths = np.broadcast_to(np.asarray(widths, np.float32), (len(pts),)).copy()
    win = cv._window(pts, float(widths.max()) + 1.0)
    if win is None: return
    x0, y0, x1, y1 = win
    _put(cv, (y0, y1, x0, x1), cv._dist(pts, widths, win), height, polish)


def ink_line(cv, pts, half, strength=1.0):
    pts = np.asarray(pts, np.float32); win = cv._window(pts, half + .3)
    if win is None: return
    x0, y0, x1, y1 = win; d = cv._dist(pts, np.full(len(pts), half, np.float32), win)
    v = np.clip(d / (1.2 / cv.ppm) + .5, 0, 1) * strength
    cv.ink[y0:y1, x0:x1] = np.maximum(cv.ink[y0:y1, x0:x1], v)


# ============================================================================================ the locust
# Local frame: +u toward the head, +v up; one unit is one millimetre at scale 1 (body ~ 47 units head to wing tip).
ABDOMEN = [(4, 1.6), (-4, 3.2), (-12, 3.3), (-20, 2.5), (-25, 1.2), (-27.2, -.5), (-25, -2.3), (-18, -3.5), (-8, -3.9), (2, -3.3), (5, -1)]
THORAX = [(3, -3.8), (2.2, 2.4), (4, 5.6), (9, 6.5), (13, 5.7), (14.2, 2.2), (13.6, -2.6), (10, -4.8), (5, -5.0)]
HEAD = [(13.2, 4.6), (15.8, 6.6), (18.6, 6.2), (20.4, 3.0), (21.0, -1.5), (20.2, -5.6), (18.4, -8.4), (15.6, -8.2), (14.0, -4.5), (13.0, .5)]
TEGMEN = [(10, 6.4), (2, 8.0), (-10, 7.8), (-24, 6.0), (-35, 3.4), (-37.4, 1.4), (-34, .0), (-20, .9), (-6, 1.6), (7, 2.6)]


def _rot(pts, deg):
    t = np.radians(deg); c, s = np.cos(t), np.sin(t); p = np.asarray(pts, float)
    return np.column_stack((p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c))


def _femur(hip, knee, w0, w1):
    hip, knee = np.asarray(hip, float), np.asarray(knee, float); d = knee - hip; L = np.linalg.norm(d); t = d / L; n = np.array([-t[1], t[0]])
    s = np.linspace(0, 1, 9); w = w0 * (1 - s) ** .7 + w1 * s + 1.2 * np.sin(np.pi * s) * w0 * .25
    top = hip + np.outer(s, d) + np.outer(w, n); bot = hip + np.outer(s, d) - np.outer(w * .8, n)
    return np.vstack((top, bot[::-1]))


def add_locust(cv, center, scale, angle, pose, facing=1, flipv=False, rng=None, etched=False):
    """Draws one locust into the canvas. pose: 'perch', 'leap' or 'fly'. Returns nothing."""
    rng = rng or np.random.default_rng(0)
    phi = np.radians(angle); R = np.array(((np.cos(phi), np.sin(phi)), (-np.sin(phi), np.cos(phi))))
    o = np.asarray(center, float); sv = -1 if flipv else 1

    def mv(pts):
        p = np.asarray(pts, float); return np.column_stack((p[:, 0] * scale * facing, p[:, 1] * scale * sv)) @ R + o
    hmul = .8 if etched else 1.0
    jit = lambda: rng.uniform(-1, 1)  # noqa: E731

    # hindwing fan (flight and leap): a membrane, radial veins, cross veins, a scalloped edge
    if pose in ('fly', 'leap'):
        base = np.array([5.0, 5.0]); Rw = (25.0 if pose == 'fly' else 17.0) * (1 + .08 * jit())
        a0, a1 = (np.radians(98 + 8 * jit()), np.radians(172 + 6 * jit())) if pose == 'fly' else (np.radians(140), np.radians(186))
        ang = np.linspace(a0, a1, 40); r = Rw * (1 - .05 * np.abs(np.sin(ang * 9)))
        fan = np.vstack((base, base + np.column_stack((np.cos(ang) * r, np.sin(ang) * r))))
        fill_shape(cv, mv(smooth_path(fan, True, .8)), .45 * hmul, .45)
        for k, a in enumerate(np.linspace(a0 + .06, a1 - .04, 9)):
            tip = base + Rw * .96 * np.array([np.cos(a), np.sin(a)])
            cv.line(mv([base, base + (tip - base) * .5 + [.6 * np.sin(k), .4], tip]), max(.1, .13 * scale), 'cut')
        for rr in (.42, .7):
            arc = base + rr * Rw * np.column_stack((np.cos(ang), np.sin(ang)))
            cv.line(mv(arc[::2]), max(.08, .09 * scale), 'cut')
        # the forewing raised over it
        lift = (62 + 14 * jit()) if pose == 'fly' else (24 + 8 * jit())
        teg = _rot(np.asarray(TEGMEN) - (10, 4), -lift) + (8, 5)
        fill_shape(cv, mv(smooth_path(teg, True, .8)), .72 * hmul, .65)
        vein = _rot(np.array([(-2, 4.8), (-14, 4.7), (-26, 3.6), (-35, 1.9)]) - (10, 4), -lift) + (8, 5)
        cv.line(mv(smooth_path(vein, False, .8)), max(.1, .13 * scale), 'cut')
        for t in rng.uniform(.25, .9, 4):
            p = vein[0] + (vein[-1] - vein[0]) * t; ink_line(cv, mv([p, p + [.3, .2]]), max(.25, .45 * scale), .8)
    # legs on the far side (low)
    far = [(4, -3.5), (1, -8.5), (3.5, -10.5)] if pose == 'perch' else [(4, -3.5), (-2, -8), (-5, -10)]
    fill_stroke(cv, mv(smooth_path(far, False, .5)), .45 * scale, .32 * hmul, .5)
    # abdomen with its segment rings
    fill_shape(cv, mv(smooth_path(ABDOMEN, True, .6)), .92 * hmul, .9)
    for u in (-2.0, -6.0, -10.0, -14.0, -18.0, -21.8, -24.6):
        top = np.interp(u, [-27, -20, -12, -4, 4], [-.3, 2.4, 3.2, 3.1, 1.6]); bot = np.interp(u, [-27, -18, -8, 2], [-.6, -3.4, -3.8, -3.2])
        cv.line(mv([(u + .5, top - .2), (u - .2, (top + bot) / 2), (u + .3, bot + .2)]), max(.09, .12 * scale), 'cut')
    # folded forewing over the abdomen (perch)
    if pose == 'perch':
        fill_shape(cv, mv(smooth_path(TEGMEN, True, .7)), .98 * hmul, .95)
        for line in ([(8, 5.1), (-6, 5.3), (-22, 4.1), (-34, 2.1)], [(6, 3.9), (-8, 3.6), (-24, 2.6), (-33, 1.3)]):
            cv.line(mv(smooth_path(line, False, .7)), max(.09, .12 * scale), 'cut')
        for t in rng.uniform(0, 1, 5):
            p = np.array([-4 - 26 * t, 3.6 - 1.6 * t + rng.uniform(-.6, .6)]); ink_line(cv, mv([p, p + [.4, .1]]), max(.28, .5 * scale), .85)
    # thorax (pronotum saddle), its keel and sulcus
    fill_shape(cv, mv(smooth_path(THORAX, True, .6)), 1.05 * hmul, 1.0)
    cv.line(mv(smooth_path([(4.5, 5.6), (9, 6.3), (13, 5.5)], False, .5)), max(.09, .12 * scale), 'cut')
    cv.line(mv(smooth_path([(9.4, 6.0), (8.6, 1.0), (9.4, -3.8)], False, .5)), max(.09, .13 * scale), 'cut')
    # head, eye, mouthparts, antennae
    fill_shape(cv, mv(smooth_path(HEAD, True, .5)), 1.0 * hmul, .95)
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    eye = np.column_stack((17.8 + 1.5 * np.cos(a), 2.9 + 2.1 * np.sin(a)))
    cv.line(mv(eye), max(.1, .14 * scale), 'cut', closed=True)
    ink_line(cv, mv([(17.8, 2.3), (17.8, 3.5)]), max(.3, 1.15 * scale), 1.0)                       # a dull black eye, no glint
    ink_line(cv, mv([(20.0, -5.8), (19.2, -7.6)]), max(.22, .5 * scale), .9)                        # dark mandibles
    cv.line(mv(smooth_path([(20.6, -3.4), (19.6, -5.6), (17.8, -7.0)], False, .4)), max(.09, .11 * scale), 'cut')
    for ant, bend in (([(18.5, 5.6), (23, 9.8), (28.5, 12.6)], .32), ([(17.8, 6.1), (21.5, 11.5), (24.8, 16.0)], .28)):
        fill_stroke(cv, mv(smooth_path(ant, False, .4)), np.linspace(bend, .18, len(smooth_path(ant, False, .4))) * scale, .7 * hmul, .9)
    # hind leg: club femur with herringbone, spined tibia, tarsus
    if pose == 'perch':
        hip, knee, foot, toe = (4, -1.5), (-17.5 + jit(), 8.2 + .6 * jit()), (-8.5, -8.6), (-3.5, -9.2)
    elif pose == 'leap':
        hip, knee, foot, toe = (4, -1.5), (-15, -6.5), (-31 + jit(), -15 + jit()), (-35, -16.5)
    else:
        hip, knee, foot, toe = (4, -1.5), (-13, -5.5), (-27, -10.5 + jit()), (-31, -11.5)
    fem = _femur(hip, knee, 3.3 if pose == 'perch' else 2.5, 1.1)
    fill_shape(cv, mv(smooth_path(fem, True, .5)), 1.12 * hmul, 1.0)
    hk = np.array(knee, float) - hip; tl = hk / np.linalg.norm(hk); nl = np.array([-tl[1], tl[0]])
    for s in np.linspace(.18, .82, 7):
        c0 = np.asarray(hip) + hk * s; w = 2.4 * (1 - s) + .9
        cv.line(mv([c0 + nl * w * .7 - tl * .9, c0, c0 - nl * w * .55 - tl * .9]), max(.08, .1 * scale), 'cut')
    tib = smooth_path([knee, (np.asarray(knee) + foot) / 2 + nl * .4, foot], False, .4)
    fill_stroke(cv, mv(tib), np.linspace(.75, .5, len(tib)) * scale, .9 * hmul, .95)
    td = np.asarray(foot, float) - knee; tn = np.array([-td[1], td[0]]) / np.linalg.norm(td)
    side = 1 if pose == 'perch' else -1
    for s in np.linspace(.2, .9, 6):
        p = np.asarray(knee) + td * s + side * tn * .55; q = p + side * tn * .9 - td / np.linalg.norm(td) * .7
        fill_stroke(cv, mv([p, q]), [.24 * scale, .12 * scale], .75 * hmul, .8)
    fill_stroke(cv, mv(smooth_path([foot, (np.asarray(foot) + toe) / 2 + (0, -.3), toe], False, .4)), .42 * scale, .85 * hmul, .9)
    # near middle and front legs
    if pose == 'perch':
        legs = ([(7.5, -4.2), (5.0, -8.0), (8.0, -10.0)], [(11.5, -4.2), (13.5, -8.0), (16.5, -9.6)])
    elif pose == 'leap':
        legs = ([(7.5, -4.2), (4.0, -8.5), (1.0, -10.5)], [(11.5, -4.2), (15.0, -7.0), (18.5, -7.0)])
    else:
        legs = ([(7.5, -4.2), (5.5, -7.8), (2.5, -9.0)], [(11.5, -4.2), (13.5, -7.5), (12.0, -10.0)])
    for leg in legs:
        p = smooth_path(leg, False, .4); fill_stroke(cv, mv(p), np.linspace(.62, .42, len(p)) * scale, .88 * hmul, .9)


# ============================================================================================ layout: a blue-noise swarm with a gradient
def swarm_density(z):
    """0 (stock) .. 1 (muzzle): how thick the swarm is at model z."""
    return float(np.clip(np.interp(z, [-200, -60, 60, 160, 300, 470, 690], [.0, .18, .38, .58, .78, .92, 1.0]), 0, 1))


def scatter(w, h, z_of, seed, spacing, size, keep=None):
    """Blue-noise centres inside a w x h canvas; spacing(g) and size(g) from the local swarm density g."""
    rng = np.random.default_rng(seed); pts = []
    for _ in range(9000):
        p = rng.uniform((0, 0), (w, h)); g = swarm_density(z_of(p[0], p[1])); r = spacing(g)
        if keep is not None and not keep(p): continue
        if all(np.hypot(*(p - q[0])) >= .5 * (r + q[1]) for q in pts): pts.append((p, r, g))
    out = []
    for p, r, g in pts:
        pose = rng.choice(['fly', 'perch', 'leap'], p=[.55 - .25 * (1 - g), .25 + .25 * (1 - g), .2])
        ang = rng.normal(0, 17) + (14 if pose == 'fly' else 6 if pose == 'leap' else 0); facing = 1 if rng.random() > .1 else -1
        out.append(dict(center=p, scale=size(g) * rng.uniform(.82, 1.15), angle=float(np.clip(ang, -42, 50)) * facing, pose=pose, facing=facing,
                        seed=int(rng.integers(1 << 30))))
    out.sort(key=lambda d: d['scale'])                          # small ones behind, big ones in front
    return out


def cast_border(cv, outline):
    filled = E.polygon_mask(cv, outline)
    inset = distance_transform_edt(filled) / cv.ppm; outer = distance_transform_edt(~filled) / cv.ppm
    cv.panel = ss(-.2, .3, inset - outer)
    cv.border = ss(.05, .6, inset) * (1 - ss(1.1, 1.7, inset))
    cv.channel = ss(1.5, 2.0, inset) * (1 - ss(2.4, 2.9, inset))


# (u0, v0, w, h) of each canvas: canvas u = z - u0 and v = y - v0 (flanks), sheared or unwrapped where noted.
def _pk(p): return (p[0], p[2], p[1] - p[0], p[3] - p[2])


CANVAS = {
    'upper-l': _pk(M.UP_PANEL_L), 'upper-ra': _pk(M.UP_PANEL_RA), 'upper-rb': _pk(M.UP_PANEL_RB),
    'lower': _pk(M.LOW_PANEL), 'hg': _pk(M.HG_PANEL),
    'mag': (0.0, -130.0, 50.0, 138.0),                           # u = z - mag_zc(y) + 25, v = y + 130
    'can': (M.CAN_Z[0] + 13.0, 0.0, M.CAN_Z[1] - 6.0 - M.CAN_Z[0] - 13.0, 2 * np.pi * M.CAN_R),
    'stock': (-212.0, -66.0, 144.0, 128.0),
}


@lru_cache(maxsize=None)
def canvas(key, side=1):
    u0, v0, w, h = CANVAS[key]; ppm = 8.0
    cv = new_canvas(w, h, ppm)
    seed = zlib.crc32(('%s/%d' % (key, side)).encode()) % 100000 + 7
    if key == 'can':
        cv.panel[:] = 1.0; X, Y = cv.grid()
        cv.border = (ss(.3, .9, X) * (1 - ss(1.6, 2.2, X)) + ss(w - 2.2, w - 1.6, X) * (1 - ss(w - .9, w - .3, X)))
        cv.channel = ss(2.8, 3.2, X) * (1 - ss(3.6, 4.0, X)) + ss(w - 4.0, w - 3.6, X) * (1 - ss(w - 3.2, w - 2.8, X))
        z_of = lambda u, v: u + u0  # noqa: E731
        spots = scatter(w, h, z_of, seed, lambda g: 17.0 - 6.0 * g, lambda g: .44 - .06 * g)
        for s in spots:
            flip = s['center'][1] > h / 2                    # the far half of the wrap runs the other way round the can
            add_locust(cv, s['center'], s['scale'], s['angle'] * (-1 if flip else 1), s['pose'], s['facing'], flip, np.random.default_rng(s['seed']))
    elif key == 'stock':
        stock_art(cv, side)
        return cv
    else:
        if key == 'mag':
            outline = S.fillet_loop([(3, 3), (47, 3), (47, 135), (3, 135)], 6)
        else:
            outline = E.rect_path(.6, .6, w - .6, h - .6, 5.0)
        cast_border(cv, outline)
        if key == 'mag': z_of = lambda u, v: 116.0  # noqa: E731
        else: z_of = lambda u, v: u + u0  # noqa: E731
        sp = {'hg': (lambda g: 26.0 - 12.0 * g, lambda g: .54 - .1 * g), 'mag': (lambda g: 21.0, lambda g: .52)}.get(
            key, (lambda g: 24.0 - 10.0 * g, lambda g: .53 - .06 * g))
        keep = (lambda p: 11 < p[0] < 39 and 12 < p[1] < 126) if key == 'mag' else (lambda p: 2 < p[1] < h - 2)
        spots = scatter(w, h, z_of, seed, *sp, keep=keep)
        for s in spots:
            ang, face = s['angle'], s['facing']
            if key == 'mag': ang, face = 48 + 1.4 * s['angle'], 1         # on the magazine they climb toward the receiver
            add_locust(cv, s['center'], s['scale'], ang, s['pose'], face, False, np.random.default_rng(s['seed']))
    clear = ss(.2, .95, cv.panel) * (1 - cv.border) * (1 - cv.channel)
    for name in ('height', 'polish', 'cut', 'ink'): getattr(cv, name)[:] *= clear
    body = ss(.05, .4, cv.height)                                # a halo just outside each insect: where dust packs
    cv.halo = np.clip(gaussian_filter(body, 1.4 * ppm) * 2.2 - body, 0, 1) * clear
    return cv


# ============================================================================================ the butt: wheat and a few etched locusts
WHEAT = [  # (root z, root y, list of control points (dz, dy) up the stem, head length, gnawed fraction, lean)
    (-206.0, -58.0, [(6, 20), (14, 44), (22, 66), (27, 84)], 22.0, .55, 1),
    (-200.0, -60.0, [(10, 16), (22, 36), (34, 52), (45, 63)], 18.0, .8, 1),
    (-190.0, -50.0, [(4, 18), (5, 40), (2, 58)], 16.0, .35, -1),
]


def stock_art(cv, side):
    """Dark etched art on the bone-tan butt (canvas u = z + 212, v = y + 66): gnawed wheat stems rising from the heel
    of the toe and two or three locusts flying off them toward the receiver."""
    u0, v0 = 212.0, 66.0; rng = np.random.default_rng(31 + side)
    for k, (z, y, ctrl, head, gnaw, lean) in enumerate(WHEAT):
        root = np.array([z + u0, y + v0]); pts = np.vstack([root] + [root + c for c in ctrl])
        stem = smooth_path(pts, False, .5); ink_line(cv, stem, .55)
        # two dry leaves peeling off the stem, ragged
        for t, d in ((.3, 1), (.55, -1)):
            i = int(t * (len(stem) - 1)); p = stem[i]; tdir = stem[min(i + 3, len(stem) - 1)] - stem[i]; tdir /= np.linalg.norm(tdir)
            n = np.array([-tdir[1], tdir[0]]) * d
            leaf = smooth_path([p, p + tdir * 6 + n * 5, p + tdir * 13 + n * 10 + [0, -3]], False, .4)
            for j in range(len(leaf) - 1):
                ink_line(cv, leaf[j:j + 2], .55 * (1 - j / len(leaf)) + .15)
        # the head: paired grains up a rachis, most gnawed away, awns broken
        top = stem[-1]; tdir = stem[-1] - stem[-4]; tdir /= np.linalg.norm(tdir); n = np.array([-tdir[1], tdir[0]])
        ink_line(cv, [top, top + tdir * head], .4)
        for j, s in enumerate(np.linspace(1.5, head - 1.5, 8)):
            if rng.random() < gnaw:
                ink_line(cv, [top + tdir * s, top + tdir * s + n * (1.6 if j % 2 else -1.6)], .3)   # a gnawed stub
                continue
            for sg in (1, -1):
                c = top + tdir * s + n * sg * 1.9
                a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
                grain = c + np.outer(np.cos(a) * 2.3, tdir) + np.outer(np.sin(a) * 1.25, n)
                fill_shape(cv, grain, .5, .4)
                if rng.random() < .5: ink_line(cv, [c + tdir * 2.2, c + tdir * (5 + 4 * rng.random()) + n * sg * 1.5], .18)
    for (zc, yc, sc, ang, pose) in ((-150.0, 20.0, .42, 22, 'fly'), (-112.0, 40.0, .36, 8, 'fly'), (-176.0, -18.0, .34, 35, 'leap')):
        add_locust(cv, (zc + u0, yc + v0), sc, ang, pose, 1, False, np.random.default_rng(int(-zc)), etched=True)


# ============================================================================================ finishes
def base(ctx, tone, seed, pits=1.0):
    """Dark pitted gunmetal: an oily mottle, pits, an ochre-rust bloom in creases and low corners, dry dust packed in
    the recesses, edges rubbed through to grey steel as one continuous worn line."""
    p = ctx.P
    grime = fbm(p * .04, 3, seed=seed); oil = fbm(p * .016, 3, seed=seed + 3); grain = fbm(p * .55, 3, seed=seed + 9)
    pit = ss(.66, .8, fbm(p * .9, 2, seed=seed + 10)) * ss(.5, .75, grime) * pits * .7
    cav = crevice(ctx)
    from fine.noise import warp
    bloom = ss(.6, .82, fbm(warp(p * .035, 1.2, 1.0, seed=seed + 14, octaves=2), 4, seed=seed + 15)) * (.12 + .88 * cav) + .55 * cav * ss(.4, .7, grime)
    bloom = np.clip(bloom, 0, 1)
    a = tone * (.82 + .3 * oil + .12 * (grain - .5))[..., None]
    a = mix(a, SHADOW, .35 * cav)
    a = mix(a, mix(RUST_DEEP, RUST, ss(.3, .8, grain)), .62 * bloom)
    a = mix(a, SHADOW, .5 * pit)
    dust = cav * ss(.4, .7, fbm(p * .09, 3, seed=seed + 21)) * .55 + up(ctx) * ss(.62, .85, fbm(p * .05, 3, seed=seed + 22)) * .1
    a = mix(a, DUST, dust)
    w = edge_wear(ctx, .02, .05, seed=seed + 11)
    a = mix(a, BRIGHT * (.42 + .15 * grain)[..., None], .65 * w)
    sc = scratches(p, .45, seed + 7, px=max(ctx.mm_per_texel)); a = mix(a, BRIGHT * .6, .35 * sc)
    gloss = .3 + .1 * oil + .18 * w - .16 * pit - .12 * cav - .2 * bloom - .15 * dust
    depth = .01 * (grain - .5) - .12 * pit - .02 * bloom
    return a, gloss, depth, grime, oil


def relieve(ctx, a, gloss, depth, grime, oil, cv, u, v, face):
    """Raised locust relief on a stippled dark ground: high points rubbed bright, shoulders darker, ochre tarnish in the
    low parts, a raised rim and a cut channel round the panel, dark specks on the wings."""
    if not np.any(face > .05): return a, gloss, depth
    cast, rim, groove, ht, shine, line, ink, halo = [cv.sample(u, v, getattr(cv, f)) * face for f in ('panel', 'border', 'channel', 'height', 'polish', 'cut', 'ink', 'halo')]
    grit = value(ctx.P * .9, seed=321); patches = fbm(ctx.P * .21, 3, seed=115)
    tarnish = ss(.45, .78, .5 * grime + .55 * patches + .1 * (grit - .5))
    body = ss(.05, .4, ht); crest = ss(.55, .95, ht) * (.6 + .4 * shine)
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.15 + .7 * shine * ss(.2, .9, ht) + .15 * oil - .3 * tarnish, 0, 1))
    rubbed = mix(rubbed, TARNISH, .35 * tarnish * (1 - crest))
    stip = value(ctx.P * 3.3, seed=77)
    ground = SHADOW * (.6 + .45 * stip + .05 * patches)[..., None]                                    # an even stippled dark
    ground = mix(ground, RUST_DEEP, .45 * halo + .3 * crevice(ctx))                                   # fine ochre only in the creases
    a = mix(a, ground, .94 * cast * (1 - body))
    a = mix(a, DUST * .75, .38 * cast * (1 - body) * halo * (.6 + .4 * grit))                           # dry dust packed round the swarm
    a = mix(a, rubbed, body)
    a = mix(a, RELIEF_BRIGHT * 1.08, .45 * crest * (1 - .4 * tarnish))
    a = mix(a, mix(STEEL, TARNISH, .5 * tarnish), .85 * rim)
    a = mix(a, SHADOW * .6, .8 * groove + .7 * line * (1 - rim))
    a = mix(a, SEPIA * .7, .85 * ink)
    gloss = gloss + cast * (.06 * stip - .08) + body * (.12 + .25 * shine * crest) + .2 * rim - .15 * line
    depth = depth + .8 * ht + .25 * rim - .12 * cast * (1 - body) - .14 * line - .14 * groove - .03 * cast * stip
    return a, gloss, depth


def bone_tan(ctx, seed):
    """Dull bone-tan polymer: through-coloured, a fine fleck and mottle, hand-oil darkened, rubbed smooth, grime in
    the recesses, dust where it faces up."""
    p = ctx.P; m = fbm(p * .05, 3, seed=seed); n = value(p * 2.4, seed + 2); f = fbm(p * .5, 3, seed=seed + 3)
    a = BONE * (.86 + .22 * m + .08 * (n - .5))[..., None]
    a = mix(a, BONE_DARK, .3 * ss(.55, .85, fbm(p * .02, 3, seed=seed + 5)))
    a = mix(a, BONE_DARK * .8, .25 * ss(.7, .9, f))
    cav = crevice(ctx); a = mix(a, srgb('#3b3122'), .6 * cav)
    w = edge_wear(ctx, .014, .035, seed + 9); a = mix(a, BONE_LIT, .4 * w)
    a = mix(a, DUST, up(ctx) * ss(.6, .85, fbm(p * .06, 3, seed=seed + 7)) * .15)
    gloss = .26 + .05 * (m - .5) + .1 * w - .1 * cav
    depth = .008 * (n - .5)
    return a, gloss, depth


def etched(ctx, a, gloss, depth, cv, u, v, face):
    """Scrimshaw-dark art on the tan: the raised locust parts and grains are dark sepia with paler cut lines, the ink
    lines a dark brown; slightly sunk, as if burnt into the polymer."""
    ht, line, ink, shine = [cv.sample(u, v, getattr(cv, f)) * face for f in ('height', 'cut', 'ink', 'polish')]
    body = ss(.05, .35, ht); m = fbm(ctx.P * .3, 3, seed=81)
    dark = mix(SEPIA, SEPIA_LIT, .35 * shine * ss(.4, 1, ht) + .15 * m)
    a = mix(a, dark, .9 * body); a = mix(a, BONE_DARK, .6 * line * body)
    a = mix(a, SEPIA, .85 * ink)
    gloss = gloss + .06 * body - .04 * ink; depth = depth - .08 * body - .06 * ink - .04 * line
    return a, gloss, depth


# ============================================================================================ dispatch
def paint(ctx):
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    m = ctx.chart.material; name = ctx.chart.name; n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    flank = ss(.75, .95, np.abs(n[..., 0]))
    if m in ('stock', 'grip'):
        a, gloss, depth = bone_tan(ctx, 401 if m == 'stock' else 402)
        if m == 'stock':
            side = 1 if np.mean(x) >= 0 else -1
            for sd in (1, -1):
                f = ss(.3, .7, sd * n[..., 0])
                if f.max() > 0: a, gloss, depth = etched(ctx, a, gloss, depth, canvas('stock', sd), z + 212.0, y + 66.0, f)
            del side
    elif m == 'rubber':
        p = ctx.P; mm = fbm(p * .1, 3, seed=251)
        a = srgb('#141414') * (.85 + .3 * mm)[..., None]; a = mix(a, DUST * .6, crevice(ctx) * .5); gloss = .18 + .04 * mm; depth = .01 * (mm - .5)
    elif m in ('cavity',):
        a = np.broadcast_to(np.asarray((.012, .012, .012), F32), ctx.P.shape).copy(); gloss = np.full(y.shape, .15); depth = np.zeros(y.shape)
    elif m == 'metal_in':
        mm = fbm(ctx.P * .06, 3, seed=5); a = INSIDE * (.8 + .4 * mm)[..., None]; gloss = np.full(y.shape, .22); depth = np.zeros(y.shape)
    elif m in ('steel', 'lips', 'carrier', 'carrier_dark', 'copper', 'brasscase'):
        tone = {'steel': STEEL * .62, 'lips': STEEL * .55, 'carrier': STEEL * .8, 'carrier_dark': STEEL * .3,
                'copper': srgb('#b3683f'), 'brasscase': srgb('#b8924f')}[m]
        a, gloss, depth = bright_metal(ctx, tone, 90 + len(m), .5, fouling=.35 if m in ('steel', 'carrier', 'carrier_dark') else 0)
        g, *_ = base(ctx, tone, 95)
        if m == 'steel': a = mix(a, g, .45)
    elif m == 'brass':
        a, gloss, depth, grime, oil = base(ctx, GUNMETAL, 501)
        col = mix(BRASS_DARK, BRASS, .3 + .55 * oil)
        patina = ss(.45, .72, grime) * (.5 + .4 * (1 - ctx.ao))
        a = mix(col, srgb('#3f4a33'), .55 * patina); a = mix(a, SHADOW, .4 * crevice(ctx))
        gloss = .55 - .25 * patina; depth = -.05 * patina
    else:
        tone = {'rail': GUNMETAL * .85, 'bipod': GUNMETAL * .8, 'barrel': GUNMETAL * .9, 'mag': GUNMETAL * 1.05, 'can': GUNMETAL,
                'follower': GUNMETAL * .7}.get(m, GUNMETAL)
        a, gloss, depth, grime, oil = base(ctx, tone, 269 + (31 if m == 'mag' else 0))
        if m == 'panel':
            face = ss(.85, .97, np.abs(n[..., 0])); sd = 1 if np.mean(x) > 0 else -1
            if name.startswith('upper'):
                key = 'upper-l' if sd < 0 else ('upper-ra' if np.mean(z) < 45 else 'upper-rb')
            elif name.startswith('lower'): key = 'lower'
            else: key = 'hg'
            u0, v0, _, _ = CANVAS[key]
            a, gloss, depth = relieve(ctx, a, gloss, depth, grime, oil, canvas(key, sd), z - u0, y - v0, face)
        elif m == 'mag':
            u = z - M.mag_zc(y) + 25.0; v = y + 130.0
            for sd in (1, -1):
                f = ss(.8, .95, sd * n[..., 0])
                if f.max() > 0: a, gloss, depth = relieve(ctx, a, gloss, depth, grime, oil, canvas('mag', sd), u, v, f)
        elif m == 'can':
            ang = np.arctan2(x, y - M.BORE_Y); u = z - CANVAS['can'][0]; v = M.CAN_R * (np.pi - ang)
            a, gloss, depth = relieve(ctx, a, gloss, depth, grime, oil, canvas('can'), u, v, np.ones_like(u))
            soot = ss(M.CAN_Z[1] - 40, M.CAN_Z[1], z) * .5; a = mix(a, SHADOW * .5, soot); gloss = gloss - .1 * soot
        elif m == 'barrel':
            heat = ss(.4, .8, fbm(ctx.P * .05, 3, seed=611)) * ss(M.HG_Z[1], M.CAN_Z[0], z)
            a = mix(a, srgb('#3a2c3f'), .35 * heat)
    gloss = np.clip(gloss, .08, .85)
    return dict(albedo=np.clip(np.asarray(a, F32), 0, 1), smooth=np.asarray(gloss, F32), height=H(depth), metallic=metallic(ctx.chart))


def preview(out):
    """Flat previews of every canvas (fast; for checking the swarm before a bake)."""
    from pathlib import Path
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for key, sd in (('hg', 1), ('upper-l', -1), ('upper-ra', 1), ('upper-rb', 1), ('lower', 1), ('mag', 1), ('can', 1), ('stock', 1)):
        cv = canvas(key, sd)
        img = np.empty((*cv.panel.shape, 3), np.float32)
        if key == 'stock':
            img[:] = (.62, .55, .42); img = mix(img, (.18, .13, .08), ss(.05, .35, cv.height)); img = mix(img, (.18, .13, .08), cv.ink)
        else:
            img[:] = (.08, .085, .09); img = mix(img, (.55, .54, .5), ss(.05, .4, cv.height)); img = mix(img, (.85, .82, .74), ss(.55, .95, cv.height) * cv.polish)
            img = mix(img, (.55, .52, .45), cv.border); img = mix(img, (.1, .1, .1), cv.cut * .8); img = mix(img, (.2, .15, .1), cv.ink)
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(out / f'{key}.png'); print(out / f'{key}.png')
