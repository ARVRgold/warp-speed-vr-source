"""GALLOWS: blackened case-hardened steel, a gallows under a low moon, twisted hemp rope, iron lanterns, tar-dark timber."""

from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import magnum_model as M, shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot)
                  for slot in (M.BODY, M.DRUM))
BLACK = srgb('#1d2023')
BLUE = srgb('#2f383f')
BRONZE = srgb('#4b3e35')
SHADOW = srgb('#0f1113')
RUST = srgb('#5c3424')
RUST_DEEP = srgb('#2f1a12')
BRIGHT = srgb('#a7aaa4')
STEEL = srgb('#5b5f5e')
RELIEF_DARK = srgb('#383f42')
RELIEF_MID = srgb('#6d706b')
RELIEF_BRIGHT = srgb('#c9c0aa')
MOON = srgb('#d8d0b8')
ROPE_DARK = srgb('#3b372f')
ROPE_BRIGHT = srgb('#c2b89e')
AMBER = srgb('#c98d3e')
AMBER_DEEP = srgb('#7a4a1c')
GRIME = srgb('#17130f')
WOOD = srgb('#24180f')
WOOD_DEEP = srgb('#0c0806')
WOOD_RAW = srgb('#6e5944')
EBONY = srgb('#120d0b')
BRASS = srgb('#a8874f')


def metallic(chart):
    return {'steel': .45, 'hammer': .38, 'crane': .45, 'rod': .5, 'swatch': .8}.get(chart.material, 0.)


def lerp(a, b, t):
    return a + (b - a) * t


def smooth_path(points, closed=False, step=.4):
    points = np.asarray(points, float)
    if closed:
        points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1] / step)), endpoint=not closed))


# ------------------------------------------------------------------------------------------------ rope
def rope(s, t, hw, pitch=None, lean=1.0):
    """Twisted three-strand hemp in relief along a path (s along it, t across it, mm).
    Returns coverage, height (0..1), polish (0..1), groove (0..1)."""
    pitch = pitch or 1.55 * hw
    cover = 1 - ss(hw - .35, hw + .12, np.abs(t))
    tn = np.clip(t / hw, -1, 1)
    prof = np.sqrt(np.clip(1 - tn * tn, 0, 1))
    phase = (s - lean * t) / pitch
    g = phase - np.floor(phase)
    bulge = np.sin(np.pi * g) ** .8
    groove = (1 - ss(0., .2, np.minimum(g, 1 - g))) * cover
    fibre = value(np.stack((g * 3.0 + np.floor(phase) * 5.3, (s + lean * t) * 1.3, s * .05), -1), seed=41)
    fibre = ss(.5, .85, fibre) * .30
    height = cover * prof * (.48 + .52 * bulge) * (1 - .35 * groove)
    polish = cover * np.clip(.25 + .70 * bulge * prof - fibre, 0, 1)
    return cover, height, polish, groove


# ------------------------------------------------------------------------------------------------ canvases
def new_canvas(w, h, ppm=7.0):
    cv = E.Canvas(w, h, ppm=ppm)
    for name in ('height', 'polish', 'cut', 'glow', 'halo', 'hatch', 'moon', 'dim'):
        setattr(cv, name, np.zeros_like(cv.panel))
    return cv


def field(cv, pts, hw):
    """Signed inside distance (mm) of a variable-width stroke over the whole canvas."""
    pts = np.asarray(pts, np.float32)
    hw = np.broadcast_to(np.asarray(hw, np.float32), (len(pts),))
    out = np.full(cv.panel.shape, -1e3, np.float32)
    win = cv._window(pts, float(hw.max()) + 1.5)
    if win is None:
        return out
    x0, y0, x1, y1 = win
    out[y0:y1, x0:x1] = cv._dist(pts, hw, win)
    return out


def poly_field(cv, poly):
    mask = E.polygon_mask(cv, poly)
    return ((distance_transform_edt(mask) - distance_transform_edt(~mask)) / cv.ppm).astype(np.float32)


def raise_shape(cv, d, height, polish, outline=.45, shoulder=.9):
    """Lay a raised shape (signed distance d) over what is there, with a dark cut outline round it."""
    cover = ss(-.12, .30, d)
    form = ss(0, shoulder, d)
    rim = ss(0, .35, d) * (1 - ss(.35, .9, d))
    cv.height = lerp(cv.height, height * (.35 + .65 * form), cover)
    cv.polish = lerp(cv.polish, polish * (.55 + .45 * form) + .35 * rim, cover)
    cv.moon *= 1 - cover
    if outline:
        ring = ss(-outline - .25, -outline * .4, d) * (1 - ss(-.05, .12, d))
        cv.cut = np.maximum(cv.cut, ring)


def cast_border(cv, outline):
    filled = E.polygon_mask(cv, outline)
    inset = distance_transform_edt(filled) / cv.ppm
    outer = distance_transform_edt(~filled) / cv.ppm
    cv.panel = ss(-.22, .36, inset - outer).astype(np.float32)
    cv.border = (ss(.04, .6, inset) * (1 - ss(1.25, 1.85, inset))).astype(np.float32)
    cv.channel = (ss(1.6, 2.1, inset) * (1 - ss(2.45, 3.0, inset))).astype(np.float32)


def grass(cv, ridge, rng, u0, u1, count):
    for _ in range(count):
        u = rng.uniform(u0, u1)
        v = ridge(u) - rng.uniform(.2, 1.6)
        length = rng.uniform(1.4, 3.2)
        lean = rng.uniform(-1.0, 1.2)
        cv.line(np.array([(u, v), (u + .4 * lean, v + .55 * length), (u + lean, v + length)]),
                rng.uniform(.17, .26), 'hatch')


PANEL_ORIGIN = (16.0, 0.0)
PANEL_SIZE = (48.0, 76.0)
SCENES = {
    # moon centre and radius, gallows post u, beam end u, noose swing (mm at the loop), mirror
    'panel-right': dict(moon=(30.5, 47.5, 12.6), post=12.5, beam=37.0, swing=-1.6, seed=7),
    'panel-left': dict(moon=(30.0, 45.0, 12.0), post=12.0, beam=36.0, swing=1.3, seed=19),
}


@lru_cache(maxsize=None)
def frame_panel(key):
    sc = SCENES[key]
    w, h = PANEL_SIZE
    cv = new_canvas(w, h)
    outline = S.offset(S.fillet_loop(np.array(M.PANEL, float) - PANEL_ORIGIN, [3, 3, 3, 4, 4, 2, 4, 4, 3], seg=.6), -.9)
    cast_border(cv, outline)
    X, Y = cv.grid()
    rng = np.random.default_rng(sc['seed'])
    # Low moon: a big pale raised disc with soft maria and a thin cloud drawn across it.
    mu, mv, mr = sc['moon']
    dm = mr - np.hypot(X - mu, Y - mv)
    disc = ss(-.15, .35, dm)
    maria = fbm(np.stack((X * .22, Y * .22, np.full_like(X, sc['seed'])), -1), 3, seed=sc['seed'])
    cv.height = lerp(cv.height, .42 + .06 * ss(0, 3, dm), disc)
    cv.polish = lerp(cv.polish, .93 - .22 * ss(.52, .72, maria), disc)
    cv.moon = disc * (1 - .25 * ss(.52, .72, maria))
    cloud = smooth_path([(mu - mr - 3, mv - 4.5), (mu - 4, mv - 2.6), (mu + 3, mv - 4.8), (mu + mr + 3, mv - 3.4)])
    dc = field(cv, cloud, np.linspace(.35, 1.05, len(cloud)) * np.r_[np.linspace(.6, 1, len(cloud) // 2),
                                                                    np.linspace(1, .4, len(cloud) - len(cloud) // 2)])
    cloud_cover = ss(-.1, .25, dc) * disc
    cv.polish = lerp(cv.polish, .30, cloud_cover)
    cv.moon *= 1 - cloud_cover
    # Hill: a mid-height mound rising under the gallows, with ragged grass on the crest.
    post = sc['post']

    def ridge(u):
        return 14.5 + 6.5 * np.exp(-((u - post - 4) / 15.0) ** 2) + .8 * np.sin(u * .55 + sc['seed'])

    hill = ss(-.25, .4, ridge(X) - Y)
    crest = ss(0, .9, ridge(X) - Y) * (1 - ss(.9, 2.6, ridge(X) - Y))
    cv.height = lerp(cv.height, .40 + .12 * ss(0, 6, ridge(X) - Y), hill)
    cv.polish = lerp(cv.polish, .10 + .10 * fbm(np.stack((X * .4, Y * .4, X * 0), -1), 2, seed=3) + .45 * crest, hill)
    cv.moon *= 1 - hill
    cv.dim = (hill * (1 - crest)).astype(np.float32)
    grass(cv, ridge, rng, 4, 44, 26)
    # The gallows: post, beam, brace, platform and legs, all one timber-coloured relief.
    top = 57.0
    base = ridge(post)
    beam_end = sc['beam']
    platform = base + 10.0
    leg = beam_end - 2.0
    timbers = [
        ([(post, base - .8), (post, top + 1.6)], 1.75),
        ([(post - 3.2, top), (beam_end, top)], 1.5),
        ([(post + .5, top - 10.5), (post + 9.5, top - 1)], 1.0),
        ([(post - 1.5, platform), (leg + 1.8, platform)], 1.15),
        ([(leg, ridge(leg) - .8), (leg, platform)], .95),
    ]
    d = np.full(cv.panel.shape, -1e3, np.float32)
    for pts, hw in timbers:
        d = np.maximum(d, field(cv, np.array(pts, float), hw))
    raise_shape(cv, d, 1.0, .42, outline=.45)
    # Wood grain on the timbers, along each one, and the trapdoor seam.
    for pts, hw in timbers[:2]:
        (a0, b0), (a1, b1) = pts
        for k in (-.45, .45):
            off = np.array((-(b1 - b0), a1 - a0), float)
            off = off / np.linalg.norm(off) * hw * k
            q = np.array(pts, float) + off
            cv.line(np.array([q[0] + (q[1] - q[0]) * .08, q[0] + (q[1] - q[0]) * .55]), .13, 'hatch')
    gap = post + 6.5
    cv.line(np.array([(gap, platform - 1.0), (gap, platform + 1.0)]), .28, 'cut')
    # The noose: rope from the beam end, a coiled hangman's knot and the loop, swinging aside.
    sw = sc['swing']
    hang = beam_end - 2.2
    knot_top, knot_bot = top - 9.0, top - 14.5
    rope_pts = smooth_path([(hang, top - .8), (hang + .25 * sw, top - 6), (hang + .6 * sw, knot_top)])
    dr = field(cv, rope_pts, .62)
    coil = field(cv, np.array([(hang + .6 * sw, knot_top), (hang + .8 * sw, knot_bot)]), 1.45)
    lc = np.array((hang + 1.0 * sw, knot_bot - 4.3))
    t = np.linspace(0, 2 * np.pi, 60)
    loop = np.stack((lc[0] + 3.0 * np.sin(t), lc[1] + 3.9 * np.cos(t) - .3), -1)
    dl = field(cv, loop, .55)
    raise_shape(cv, np.maximum(np.maximum(dr, coil), dl), .95, .75, outline=.42)
    for k in range(5):   # coils across the knot, bent so they read as wraps, not a stack of bars
        v = knot_top - .7 - k * 1.18
        u = hang + (.6 + .2 * (knot_top - v) / 6) * sw
        cv.line(np.array([(u - 1.4, v + .25), (u, v - .12), (u + 1.4, v + .25)]), .17, 'cut')
    for k in range(9):   # twist marks on the hanging rope
        p = rope_pts[int((k + .5) / 9 * (len(rope_pts) - 1))]
        cv.line(np.array([(p[0] - .5, p[1] - .25), (p[0] + .5, p[1] + .25)]), .1, 'cut')
    # A couple of thin engraved wind lines in the sky (long, uneven, never a row).
    for (u0, v0, length, bend) in ((5, 56 + .03 * sc['seed'], 9, .8), (39 - .2 * sc['seed'] % 3, 31, 6, -.6)):
        pts = smooth_path([(u0, v0), (u0 + length * .5, v0 + bend), (u0 + length, v0 + .2)])
        cv.line(pts, .14, 'hatch')
    clearance = ss(.2, .95, cv.panel) * (1 - cv.border) * (1 - cv.channel)
    for name in ('height', 'polish', 'cut', 'hatch', 'moon', 'dim'):
        setattr(cv, name, getattr(cv, name) * clearance)
    return cv


LANTERNS = {1: ((218.0, -5.0), (318.0, 4.0)), -1: ((232.0, 4.0), (332.0, -5.0))}
LANTERN_ORIGIN, LANTERN_SIZE = (150.0, 50.0), (245.0, 36.0)


@lru_cache(maxsize=None)
def lantern_canvas(side):
    w, h = LANTERN_SIZE
    cv = new_canvas(w, h, ppm=7.0)
    cv.panel[:] = 0
    cv.border = np.zeros_like(cv.panel)
    cv.channel = np.zeros_like(cv.panel)
    X, Y = cv.grid()
    for zc, tilt in LANTERNS[side]:
        u0 = zc - LANTERN_ORIGIN[0]
        ring = np.array((u0, 74.0 - LANTERN_ORIGIN[1]))
        ang = np.radians(tilt)
        R = np.array(((np.cos(ang), -np.sin(ang)), (np.sin(ang), np.cos(ang))))

        def at(pts):
            return np.asarray(pts, float) @ R.T + ring

        hook = field(cv, np.array([(u0, 79.5 - LANTERN_ORIGIN[1]), (u0, 75.5 - LANTERN_ORIGIN[1])]), .5)
        d = hook
        t = np.linspace(0, 2 * np.pi, 30)
        d = np.maximum(d, field(cv, at(np.stack((1.3 * np.cos(t), 1.3 * np.sin(t) - .6), -1)), .42))
        cap = at([(-2.6, -2.3), (2.6, -2.3), (5.1, -5.8), (-5.1, -5.8)])
        d = np.maximum(d, poly_field(cv, cap))
        for a, b, hw in (((-5.3, -6.3), (5.3, -6.3), .65), ((-5.0, -18.0), (5.0, -18.0), .75),
                         ((-4.6, -6.3), (-4.6, -18.0), .55), ((4.6, -6.3), (4.6, -18.0), .55),
                         ((-4.6, -12.2), (4.6, -12.2), .32)):
            d = np.maximum(d, field(cv, at([a, b]), hw))
        d = np.maximum(d, poly_field(cv, at([(-3.8, -18.6), (3.8, -18.6), (2.2, -20.6), (-2.2, -20.6)])))
        raise_shape(cv, d, .95, .55, outline=.35)
        # Glass panes: faint amber with a small flame; a soft halo on the steel around.
        pane = poly_field(cv, at([(-4.0, -6.9), (4.0, -6.9), (4.0, -17.4), (-4.0, -17.4)]))
        glass = ss(-.05, .3, pane) * (1 - ss(-.2, .3, d))
        flame = poly_field(cv, smooth_path(at([(0, -9.2), (1.1, -12.6), (.5, -15.2), (-.5, -15.2), (-1.1, -12.6)]),
                                           closed=True, step=.3))
        cv.glow = np.maximum(cv.glow, glass * (.55 + .45 * ss(-.2, .5, flame)))
        cv.height = lerp(cv.height, .18, glass)
        centre = at([(0, -12.0)])[0]
        cv.halo = np.maximum(cv.halo, np.exp(-np.hypot(X - centre[0], Y - centre[1]) / 7.5) * (1 - ss(-.2, .3, d)))
    return cv


@lru_cache(maxsize=None)
def medallion_canvas():
    a, b = M.MEDALLION[2], M.MEDALLION[3]
    cv = new_canvas(2 * a + 1, 2 * b + 1, ppm=10.0)
    X, Y = cv.grid()
    u, v = X - a - .5, Y - b - .5
    r = np.hypot(u / a, v / b)
    cv.panel = (1 - ss(.96, 1.0, r)).astype(np.float32)
    cv.border = (ss(.80, .86, r) * (1 - ss(.93, .98, r))).astype(np.float32)
    cv.channel = np.zeros_like(cv.panel)
    oc = np.array((a + .5, b + .5))
    rope_in = smooth_path(np.array([(-.4, 9.2), (.2, 7.4), (0, 6.2)]) + oc)
    d = field(cv, rope_in, .8)
    for k in range(5):
        v0 = 5.6 - k * 1.45
        wide = 2.9 - .25 * abs(k - 2)
        coil = np.array([(-wide, v0 - .3), (-1.4, v0 + .3), (1.4, v0 + .3), (wide, v0 - .3)]) + oc
        d = np.maximum(d, field(cv, smooth_path(coil, step=.2), .72))
    t = np.linspace(0, 2 * np.pi, 72)
    loop = np.stack((3.5 * np.sin(t), -4.8 + 3.1 * np.cos(t)), -1) + oc
    d = np.maximum(d, field(cv, loop, .7))
    raise_shape(cv, d, 1.0, .8, outline=.3, shoulder=.6)
    for k in range(5):
        v0 = 5.6 - k * 1.45
        cv.line(np.array([(-2.6, v0 - .72), (2.6, v0 - .72)]) + oc, .13, 'cut')
    cv.panel *= 1 - cv.border
    return cv


def path_st(cv, pts):
    """Arc length s and signed offset t of every canvas pixel against a polyline."""
    X, Y = cv.grid()
    best = np.full(X.shape, 1e9, np.float32)
    s = np.zeros_like(best)
    t = np.zeros_like(best)
    start = 0.
    for a, b in zip(pts[:-1], pts[1:]):
        e = b - a
        L = float(np.hypot(*e))
        if L < 1e-9:
            continue
        k = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (L * L), 0, 1)
        dx, dy = X - (a[0] + e[0] * k), Y - (a[1] + e[1] * k)
        d = np.hypot(dx, dy)
        better = d < best
        best = np.where(better, d, best)
        s = np.where(better, start + k * L, s)
        t = np.where(better, np.sign(e[0] * dy - e[1] * dx) * d, t)
        start += L
    return s, t


GUARD_ORIGIN, GUARD_SIZE = (52.0, -54.0), (94.0, 54.0)
FRAME_ORIGIN, FRAME_SIZE = (74.0, -2.0), (94.0, 74.0)


@lru_cache(maxsize=None)
def frame_rope_canvas():
    """Rope laid along the frame under the cylinder window and up the front post, both sides."""
    cv = new_canvas(*FRAME_SIZE, ppm=8.0)
    cv.border = np.zeros_like(cv.panel)
    cv.channel = np.zeros_like(cv.panel)
    path = np.array([(81, 5.6), (138, 5.6), (148, 7.0), (152.4, 13.5), (152.6, 66.5)]) - FRAME_ORIGIN
    s, t = path_st(cv, smooth_path(path, step=.5))
    end = ss(0, 2.5, s) * (1 - ss(s.max() - 2.5, s.max(), s))
    cover, ht, shine, groove = rope(s, t, 2.1)
    cv.height = (ht * .8 * end).astype(np.float32)
    cv.polish = (shine * end).astype(np.float32)
    cv.cut = (groove * .8 * end).astype(np.float32)
    return cv


@lru_cache(maxsize=None)
def guard_canvas():
    """Twisted rope engraved round the trigger guard bow, both faces."""
    cv = new_canvas(*GUARD_SIZE, ppm=8.0)
    cv.border = np.zeros_like(cv.panel)
    cv.channel = np.zeros_like(cv.panel)
    mid = np.array([(61, -4), (66.5, -27), (78, -39.5), (97, -44.2), (116, -40.2), (128.5, -27), (134, -4)]) - GUARD_ORIGIN
    s, t = path_st(cv, smooth_path(mid, step=.5))
    cover, ht, shine, groove = rope(s, t, 2.1)
    cv.height = (ht * .8).astype(np.float32)
    cv.polish = shine.astype(np.float32)
    cv.cut = (groove * .8).astype(np.float32)
    return cv


# ------------------------------------------------------------------------------------------------ materials
def base(ctx, seed, muzzle_rust=False):
    p = ctx.P
    x, y, z = np.moveaxis(p, -1, 0)
    mottle = fbm(p * .075 + 4.0 * fbm(p * .03, 2, seed=seed + 7)[..., None], 3, seed=seed)
    tint = fbm(p * .11, 2, seed=seed + 5)
    grime = fbm(p * .04, 3, seed=seed + 1)
    oil = fbm(p * .016, 3, seed=seed + 3)
    grain = value(p * (.74, .81, .58), seed + 9)
    cvx = gaussian_filter(ctx.cvx, 1.1 * ctx.ss)
    edges = ss(.014, .058, cvx)
    cavity = 1 - ss(.47, .92, ctx.ao)
    tone = mix(BLACK, BLUE, .65 * ss(.40, .78, mottle))
    tone = mix(tone, BRONZE, .30 * ss(.60, .84, tint) * (1 - ss(.5, .7, mottle)))
    pit = ss(.60, .83, grain) * ss(.55, .79, grime) * (.2 + .8 * edges)
    corrosion = ss(.60, .83, grime) * (.18 + .6 * cavity + .25 * edges)
    a = mix(tone, SHADOW, .45 * cavity + .18 * (1 - oil))
    a = mix(a, GRIME, .35 * ss(.5, .8, grime) * cavity)
    a = mix(a, RUST, .45 * corrosion)
    a = mix(a, BRIGHT, .30 * edges * (.35 + .65 * oil))
    a = a * (.86 + .22 * oil + .10 * grain)[..., None]
    gloss = .27 + .12 * oil + .14 * edges - .15 * pit - .10 * cavity + .06 * ss(.45, .75, mottle)
    depth = .012 * (grain - .5) - .12 * pit
    if muzzle_rust:
        near = ss(318, 392, z)
        spots = ss(.50, .74, value(p * .55, seed + 31)) * ss(.35, .65, fbm(p * .09, 3, seed + 33))
        rust = near * spots
        a = mix(a, mix(RUST, RUST_DEEP, ss(.6, .9, grain)), .85 * rust)
        gloss = lerp(gloss, .10, rust)
        depth -= .16 * rust * ss(.5, .8, grain)
    return a, gloss, depth, grime, oil


def relieve(ctx, a, gloss, depth, cv, u, v, face, grime, border_metal=None):
    if not np.any(face > .05):
        return a, gloss, depth
    cast, rim, groove, ht, shine, line, hatch, glow, halo, moon, dim = [
        cv.sample(u, v, getattr(cv, f)) * face
        for f in ('panel', 'border', 'channel', 'height', 'polish', 'cut', 'hatch', 'glow', 'halo', 'moon', 'dim')]
    grit = value(ctx.P * .9, seed=321)
    patches = fbm(ctx.P * .21, 3, seed=115)
    tarnish = ss(.42, .74, .5 * grime + .55 * patches + .12 * (grit - .5))
    body = ss(.05, .40, ht)
    shoulder = ss(.06, .36, ht) * (1 - ss(.48, .84, ht))
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(shine - .28 * tarnish, 0, 1))
    rubbed = mix(rubbed, MOON, .55 * moon)
    rubbed = rubbed * (1 - .62 * dim)[..., None]
    ground = SHADOW * (.55 + .30 * grit + .30 * patches)[..., None]
    a = mix(a, ground, .92 * cast * (1 - body))
    a = mix(a, rubbed, body)
    a = mix(a, BRIGHT, shoulder * .08 * (.5 + .5 * grit) * (1 - .4 * tarnish))
    a = mix(a, border_metal if border_metal is not None else mix(RELIEF_MID, RELIEF_BRIGHT, .45 - .3 * tarnish), .9 * rim)
    a = mix(a, SHADOW, .80 * groove + .78 * line + .55 * hatch)
    a = mix(a, AMBER, .22 * halo * (1 - body))
    a = mix(a, mix(AMBER_DEEP, AMBER, .45 + .55 * glow), np.clip(glow * 1.25, 0, 1))
    gloss = lerp(gloss, .22 + .30 * shine - .12 * tarnish + .10 * shoulder, np.maximum(cast, body))
    gloss = lerp(gloss, .55, .9 * glow)
    depth = depth + .85 * ht + .22 * rim - .18 * cast * (1 - body) - .22 * line - .14 * hatch - .14 * groove
    depth = depth - .06 * cast * (1 - body) * ss(.6, .88, grit)
    return a, gloss, depth


def roped(ctx, a, gloss, depth, s, t, hw, weight, grime):
    cover, ht, shine, groove = rope(s, t, hw)
    cover, ht, shine, groove = cover * weight, ht * weight, shine * weight, groove * weight
    dirt = ss(.5, .8, grime)
    colour = mix(ROPE_DARK, ROPE_BRIGHT, np.clip(.15 + .85 * shine - .25 * dirt, 0, 1))
    a = mix(a, colour, cover)
    a = mix(a, SHADOW, .75 * groove)
    gloss = lerp(gloss, .28 + .22 * shine, cover)
    return a, gloss, depth + .75 * ht - .12 * groove


def wood(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    side = 1 if ctx.chart.name.startswith('wood-right') else -1
    u = z - .37 * y + 2.6 * np.sin(.05 * y) + 1.3 * np.sin(.12 * y + .5 * side)
    p = np.stack((x * .2, y * .03, u * .22), -1)
    figure = fbm(p, 4, seed=55)
    open_grain = value(p * (1.5, 1.7, 4.), seed=89)
    streak = ss(.58, .88, .79 * open_grain + .27 * figure)
    g = fbm(ctx.P * .06, 3, seed=71)
    a = mix(WOOD, WOOD_DEEP, .30 + .5 * figure + .12 * g)
    a = mix(a, WOOD_RAW, .10 * streak)
    gloss = .30 + .14 * figure - .12 * streak
    height = .05 * (figure - .5) - .10 * streak
    face = ss(.35, .85, np.abs(ctx.N[..., 0]))
    # Checkering inside an oval border, broken by the medallion and worn under the palm.
    q = u - 18
    dist = np.sqrt((q / 30) ** 2 + ((y + 50) / 40) ** 2)
    palm = np.exp(-((y + 50) / 20) ** 2 - ((q + 12) / 14) ** 2)
    med = np.hypot((z - M.MEDALLION[0]) / (M.MEDALLION[2] + 2.2), (y - M.MEDALLION[1]) / (M.MEDALLION[3] + 2.2))
    field_ = (1 - ss(.90, .96, dist)) * face * ss(1.0, 1.06, med) * (1 - .45 * palm)
    ga = np.abs(np.mod((u + .73 * y) / 2.2 + .5, 1) - .5) * 2
    gb = np.abs(np.mod((u - .73 * y) / 2.2 + .5, 1) - .5) * 2
    diamond = np.minimum(ga, gb)
    cuts = (1 - ss(.02, .30, diamond)) * field_
    ring = (ss(.965, .985, dist) - ss(.99, 1.02, dist)) * face + (ss(1.0, 1.04, med) - ss(1.06, 1.11, med)) * face
    a = mix(a, WOOD_DEEP * .4, .7 * cuts + .6 * np.clip(ring, 0, 1))
    a = mix(a, WOOD_RAW, .20 * field_ * ss(.55, .92, diamond))
    height = height + .5 * field_ * (diamond - .45) - .25 * ring
    # Cracks and checks along the grain: long dark splits that branch and fade.
    # Grain runs along the grip (slow in y, fast across u): cracks are long splits along it.
    crack_n = fbm(np.stack((u * .32, y * .022 + side * 3, x * .02), -1), 3, seed=93 + side)
    gate = ss(.56, .72, fbm(np.stack((u * .06, y * .035, x * .0 + side), -1), 2, seed=97))
    crack = (1 - ss(.0, .011, np.abs(crack_n - .5))) * gate * face
    lip = (1 - ss(.011, .022, np.abs(crack_n - .5))) * gate * face * (1 - crack) * .25
    a = mix(a, WOOD_DEEP * .3, .9 * crack)
    a = mix(a, WOOD_RAW, .25 * lip)
    height = height - .55 * crack + .08 * lip
    # Rubbed edges and tar sheen.
    cvx = gaussian_filter(ctx.cvx, 1.1 * ctx.ss)
    edge = ss(.02, .07, cvx)
    a = mix(a, WOOD_RAW * .8, .35 * edge)
    gloss = gloss + .12 * palm + .08 * edge
    return a, gloss, height


def inlay(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    side = np.sign(np.mean(x))
    cv = medallion_canvas()
    a_, b_ = M.MEDALLION[2], M.MEDALLION[3]
    u = (z - M.MEDALLION[0]) * side + a_ + .5
    v = y - M.MEDALLION[1] + b_ + .5
    face = ss(.5, .9, np.abs(ctx.N[..., 0]))
    grain = fbm(np.stack((z * .08, y * .9, x * .1), -1), 3, seed=141)
    a = mix(EBONY, WOOD, .3 * grain)
    gloss = .36 + .1 * grain
    depth = .03 * (grain - .5)
    ht, shine, line, rim = [cv.sample(u, v, getattr(cv, f)) * face for f in ('height', 'polish', 'cut', 'border')]
    body = ss(.05, .4, ht)
    a = mix(a, mix(ROPE_DARK, ROPE_BRIGHT, np.clip(shine, 0, 1)), body)
    a = mix(a, mix(WOOD_RAW, ROPE_BRIGHT, .3), .75 * rim)
    a = mix(a, SHADOW, .8 * line)
    gloss = lerp(gloss, .42, body)
    depth = depth + .8 * ht + .25 * rim - .2 * line
    return a, gloss, depth


def paint(ctx):
    m = ctx.chart.material
    n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    flank = ss(.72, .97, np.abs(n[..., 0]))
    top = ss(.80, .98, n[..., 1])
    if m == 'wood':
        a, gloss, depth = wood(ctx)
    elif m == 'inlay':
        a, gloss, depth = inlay(ctx)
    elif m in ('bore', 'wall'):
        a = np.broadcast_to(SHADOW * (.6 if m == 'bore' else 1.0), ctx.P.shape).copy()
        gloss = np.full_like(x, .2)
        depth = np.zeros_like(x)
    elif m == 'swatch':
        a = np.broadcast_to(BRASS, ctx.P.shape).copy()
        gloss = np.full_like(x, .55)
        depth = np.zeros_like(x)
    else:
        a, gloss, depth, grime, oil = base(ctx, 269, muzzle_rust=m in ('barrel', 'lug', 'rib', 'steel'))
        if m in ('steel', 'crane', 'rod'):
            a = mix(a, STEEL * (.8 + .3 * oil)[..., None], .55)
            gloss = gloss + .1
        if m == 'panel':
            key = 'panel-right' if np.mean(x) > 0 else 'panel-left'
            u, v = z - PANEL_ORIGIN[0], y - PANEL_ORIGIN[1]
            a, gloss, depth = relieve(ctx, a, gloss, depth, frame_panel(key), u, v, flank, grime)
        elif m == 'barrel':
            u, v = z - LANTERN_ORIGIN[0], y - LANTERN_ORIGIN[1]
            for side in (1, -1):
                face = ss(.30, .65, np.abs(n[..., 0])) * (np.sign(x) == side)
                a, gloss, depth = relieve(ctx, a, gloss, depth, lantern_canvas(side), u, v, face, grime)
        elif m == 'lug':
            # A single engraved border line following the lug's belly, inset from its edges.
            lower = 31 + np.clip((z - 178) / (384 - 178), 0, 1) * 14.5
            line = (1 - ss(.18, .42, np.abs(y - (lower + 3.2)))) * ss(158, 166, z) * (1 - ss(380, 386, z)) * flank
            a = mix(a, mix(RELIEF_MID, RELIEF_BRIGHT, .35), .8 * line)
            depth = depth - .12 * line
        elif m == 'rib':
            rib_top = 85.6
            a, gloss, depth = roped(ctx, a, gloss, depth, z, x, 2.9, top * ss(152, 158, z) * (1 - ss(386, 389, z)), grime)
            a, gloss, depth = roped(ctx, a, gloss, depth, z + 1.3, y - (rib_top - 4.6), 3.1,
                                    flank * ss(152, 158, z) * (1 - ss(386, 389, z)), grime)
        elif m == 'strap':
            a, gloss, depth = roped(ctx, a, gloss, depth, z, x, 2.9, top * ss(40, 46, z) * (1 - ss(160, 163, z)), grime)
        elif m == 'drum':
            r = np.hypot(x, y - M.AY)
            ang = np.arctan2(y - M.AY, x)
            flute = ss(.4, 1.8, M.DRUM_R - r) * ss(M.FLUTE_Z[0] + 1, M.FLUTE_Z[0] + 5, z) * (1 - ss(M.FLUTE_Z[1] - 5, M.FLUTE_Z[1] - 1, z))
            a = mix(a, GRIME, .55 * flute * ss(.35, .7, grime + .2))
            radial = ss(.6, .95, np.abs((n[..., 0] * np.cos(ang) + n[..., 1] * np.sin(ang))))
            for z0, z1 in M.ROPE_BANDS:
                a, gloss, depth = roped(ctx, a, gloss, depth, ang * r, z - (z0 + z1) / 2, (z1 - z0) / 2,
                                        np.ones_like(x) * (radial * .6 + .4), grime)
        elif m == 'frame' and ctx.chart.name.startswith('frame.c'):
            a, gloss, depth = relieve(ctx, a, gloss, depth, frame_rope_canvas(), z - FRAME_ORIGIN[0],
                                      y - FRAME_ORIGIN[1], flank, grime)
        elif m == 'frame' and ctx.chart.name.startswith('guard'):
            cv = guard_canvas()
            a, gloss, depth = relieve(ctx, a, gloss, depth, cv, z - GUARD_ORIGIN[0], y - GUARD_ORIGIN[1], flank, grime)
        elif m == 'hammer':
            spur = ss(83, 88, y) * ss(.5, .9, n[..., 1] + .4 * -n[..., 2])
            ga = np.abs(np.mod((z + .9 * x) / 1.5 + .5, 1) - .5) * 2
            gb = np.abs(np.mod((z - .9 * x) / 1.5 + .5, 1) - .5) * 2
            cuts = (1 - ss(.05, .35, np.minimum(ga, gb))) * spur
            a = mix(a, SHADOW, .6 * cuts)
            depth = depth - .25 * cuts
        elif m == 'drumface':
            r = np.hypot(x, y - M.AY)
            a = mix(a, GRIME, .4 * (1 - ss(6, 10, r)))
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .08, .8),
                height=(depth * .001).astype(np.float32), metallic=metallic(ctx.chart))


def preview(out):
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(k, frame_panel(k)) for k in SCENES] + [('lanterns-%d' % s, lantern_canvas(s)) for s in (1, -1)]
    jobs.append(('medallion', medallion_canvas()))
    for key, cv in jobs:
        image = np.empty((*cv.panel.shape, 3), dtype=np.float32)
        image[:] = (.12, .13, .14)
        image = mix(image, (.05, .05, .06), cv.panel * ss(.05, .3, 1 - cv.height))
        image = mix(image, (.30, .32, .32), ss(.04, .4, cv.height))
        image = mix(image, (.80, .76, .66), ss(.04, .4, cv.height) * cv.polish)
        image = mix(image, (.75, .72, .62), getattr(cv, 'border', np.zeros_like(cv.panel)))
        image = mix(image, (.03, .03, .03), np.clip(cv.cut + .6 * cv.hatch, 0, 1))
        image = mix(image, (.85, .55, .2), cv.glow)
        image = mix(image, (.6, .4, .15), .3 * cv.halo)
        img = Image.fromarray((np.clip(image[::-1], 0, 1) * 255).astype('u1'))
        img.save(out / f'{key}.png')
        small = img.resize((max(1, img.width // 7), max(1, img.height // 7)), Image.Resampling.LANCZOS)
        small.resize(img.size, Image.Resampling.NEAREST).save(out / f'{key}-coarse.png')
        print(out / f'{key}.png')
