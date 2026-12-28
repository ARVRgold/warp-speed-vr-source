"""SKITTER paint: a skate-punk's gun built out of a broken skateboard (original work).

The flank cheeks are two snapped pieces of an old maple deck, graphic side out: a grinning crescent moon with its eye
stitched shut over a field of flames, screen-printed in faded hot pink, acid yellow and cream with black keylines on a
black ground, ground off by years of grinds into long scrapes of bare ply and chipped at the edges; every cut edge shows
the stacked plies (maple, dark glue lines, one black and one pink dyed veneer). The top deck and the kicktail butt's
shoulder face are black griptape, worn grey where shoes rubbed and torn back to the wood at the edges. The magazine is
sticker-bombed with image-only stickers (lightning bolts, a one-eyed sun, a safety pin, a sheet ghost, a broken heart,
stars), sun-faded, torn and peeling, on a half urethane skate wheel. The charging handle is a truck kingpin assembly;
the grips are wound in black electrical tape. No lettering, numbers, logos or tally marks anywhere.
"""
from functools import lru_cache

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import vec_model as M
from . import vec_datums as D

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# maple and ply
MAPLE = srgb('#d2b285')
MAPLE_OLD = srgb('#a7845a')
MAPLE_GRAIN = srgb('#8a6942')
MAPLE_DIRT = srgb('#5e4930')
GLUE = srgb('#3c2c1c')
PLY_BLACK = srgb('#1b1817')
PLY_PINK = srgb('#b4446e')
# deck graphic (screen print)
INK_BLACK = srgb('#141313')
INK_BLACK_FADE = srgb('#2e2b29')
PINK = srgb('#e0438a')
PINK_FADE = srgb('#c97796')
ACID = srgb('#cfdc1e')
ACID_FADE = srgb('#c9cc6a')
CREAM = srgb('#ece1b2')
MOON = srgb('#e6d68e')
MOON_SHADE = srgb('#c2a95e')
# griptape
GRIT = srgb('#1a1a1b')
GRIT_WORN = srgb('#3d3c3a')
GRIT_DUST = srgb('#4e4a43')
# stickers
WHITE = srgb('#e9e5d6')
BACKING = srgb('#c9c3b2')
RESIDUE = srgb('#bdb6a2')
CYAN = srgb('#1fb8cf')
CYAN_FADE = srgb('#8fcdd2')
PIN_STEEL = srgb('#9ea2a6')
# metal
GUNMETAL = srgb('#202224')
GUN_DARK = srgb('#0f1011')
GUN_EDGE = srgb('#73767a')
SOOT = srgb('#221d18')
RUST = srgb('#5a3320')
ZINC = srgb('#a3a6a6')
ZINC_DARK = srgb('#545553')
# tape, urethane
TAPE = srgb('#121213')
TAPE_DUST = srgb('#3a3732')
TAPE_PINK = srgb('#b05a7c')
GRIP_POLY = srgb('#2a2a2b')
URETH = srgb('#e2dbbf')
URETH_DIRT = srgb('#6e6655')
BUSHING = srgb('#c5c23a')
HUB = srgb('#3aa3b3')


def metallic(chart):
    m = chart.material
    if m in ('steel', 'steel_dark', 'shroud', 'frame', 'rec', 'boltsteel', 'bolt'): return .45
    if m in ('washer', 'nut', 'kingpin', 'bearing', 'shellbrass'): return .8
    if m in ('cavity', 'rec_in'): return .3
    return 0.          # deck, tape, magbox (stickers; the bare metal between them is set darker and glossier), urethane, hub, bushing


def _hash(a, b, seed):
    return np.mod(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453, 1.0)


def _sdist(cv, poly):
    filled = E.polygon_mask(cv, poly)
    return ((distance_transform_edt(filled) - distance_transform_edt(~filled)) / cv.ppm).astype(np.float32)


def _ellipse(c, a, b, ang=0.0, n=48):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); d = np.array([np.cos(ang), np.sin(ang)]); p = np.array([-d[1], d[0]])
    return np.asarray(c, float) + np.outer(a * np.cos(t), d) + np.outer(b * np.sin(t), p)


def _rot(pts, ang):
    c, s = np.cos(ang), np.sin(ang); p = np.asarray(pts, float); return np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c], 1)


# ================================================================================================ the deck graphic (cheeks)
DG = dict(U0=-72.0, V0=-52.0, W=262.0, H=150.0, ppm=8.0)


def _flame_paths(rng, side):
    """Flame tongues rising from the bottom of each cheek region and trailing back (the board moves forward)."""
    paths = []
    def tongue(u0, base, h, w0, lean, curl):
        t = np.linspace(0, 1, 26)
        u = u0 - lean * h * t ** 1.5 - curl * np.sin(np.pi * t ** 2) * 4.0
        v = base + h * t
        return np.stack([u, v], 1), w0 * (1 - t) ** .75 + .25
    # upper band: base under the cheek's bottom edge (y 16) behind the well; lower region: base under the chin
    for u0 in np.arange(-66.0, 70.0, 11.0) + rng.uniform(-2, 2):
        paths.append(tongue(u0 + 10, 4.0, rng.uniform(26, 44), rng.uniform(5.5, 7.5), rng.uniform(.35, .6), rng.uniform(-1, 1)))
    for u0 in np.arange(68.0, 190.0, 11.0) + rng.uniform(-2, 2):
        base = -52.0 if u0 < 140 else -52.0 + (u0 - 140) * 1.1
        paths.append(tongue(u0 + 10, base, rng.uniform(70, 105), rng.uniform(6.5, 8.5), rng.uniform(.35, .6), rng.uniform(-1, 1)))
    return paths


MOON_C = {1: (8.0, 53.0), -1: (4.0, 53.0)}
MOON_R = 36.0


@lru_cache(maxsize=None)
def deck_canvas(side):
    cv = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm']); rng = np.random.default_rng(11 if side > 0 else 23)
    X, Y = cv.grid(); U = X + DG['U0']; V = Y + DG['V0']
    to_cv = lambda p: np.asarray(p, float) - (DG['U0'], DG['V0'])  # noqa: E731
    # flames: outer (pink), middle (acid), core (cream), each a set of tapering strokes
    paths = _flame_paths(rng, side)
    layers = []
    for k, (scale, short) in enumerate(((1.0, 1.0), (.62, .8), (.3, .58))):
        c = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm'])
        for pth, w in paths:
            n = max(3, int(len(pth) * short)); c.stroke(to_cv(pth[:n]), w[:n] * scale + (0 if k == 0 else 0.0))
        layers.append(c.inside)
    fl_out, fl_mid, fl_core = layers
    # the crescent moon with a profile face on its inner edge, looking forward (+z)
    cz, cy = MOON_C[side]; R = MOON_R; k = R / 33.0
    outer = _ellipse((cz, cy), R, R, 0, 160)
    inner_c = np.array([cz + 15.0 * k, cy + 3.0 * k]); r_in = 29.0 * k
    d_out = _sdist(cv, to_cv(outer)); d_in = _sdist(cv, to_cv(_ellipse(inner_c, r_in, r_in, 0, 160)))
    face_x = inner_c[0] - r_in                                         # the inner edge's rearmost point (the face line)
    f = lambda pts: to_cv(np.array([(face_x + a * k, cy + b * k) for a, b in pts]))  # noqa: E731
    nose = f([(-3.0, 6.0), (7.5, -1.0), (-1.5, -3.5)])
    chin = to_cv(_ellipse((face_x + 1.0 * k, cy - 17.0 * k), 5.5 * k, 4.0 * k, -.5, 40))
    lip = to_cv(_ellipse((face_x + 2.0 * k, cy - 9.5 * k), 3.6 * k, 2.4 * k, 0, 32))
    moon = np.maximum.reduce([np.minimum(d_out, -d_in), _sdist(cv, nose), _sdist(cv, chin), _sdist(cv, lip)])
    moon = np.minimum(moon, d_out + 6.0)
    # grin: a wide black mouth cut back into the crescent, curving up at the back, with a row of rounded teeth
    mouth = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm'])
    mp = f([(3.5, -9.0), (-2.0, -12.0), (-8.0, -11.5), (-13.0, -8.0), (-15.5, -3.0)])
    mouth.stroke(mp, np.array([1.6, 2.8, 3.0, 2.4, 1.3]) * k)
    teeth = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm'])
    tp = f([(1.0, -8.6), (-2.6, -9.6), (-6.2, -9.4), (-9.6, -7.6), (-12.4, -4.8)])
    for j, q in enumerate(tp):
        teeth.stroke(np.array([q, q + (0, -1.6 * k)]), np.full(2, (1.25 - .08 * j) * k))
    # the eye: a closed lid line with three hand stitches across it (uneven angles), a brow above
    eye = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm'])
    lid = f([(-11.5, 12.0), (-8.5, 10.4), (-5.0, 10.6), (-2.5, 12.2)])
    eye.line(lid, .6 * k, 'cut')
    for (t, ang, L) in ((.3, 84.0, 4.6), (.72, 96.0, 4.2)):          # two near-upright hand stitches, slightly bowed: no X
        q = lid[0] + (lid[-1] - lid[0]) * t + (0, -.3 * k); d = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        nrm = np.array([-d[1], d[0]])
        eye.line(np.array([q - d * L * k / 2, q + nrm * .45 * k, q + d * L * k / 2]), .55 * k, 'cut')
    eye.line(f([(-13.0, 16.5), (-8.0, 18.6), (-3.0, 17.8)]), .55 * k, 'gold')
    eye.line(f([(-6.0, -2.0), (-9.5, -5.5)]), .45 * k, 'gold')
    cv.moon = moon; cv.mouth = mouth.inside; cv.teeth = teeth.inside; cv.lid = eye.cut; cv.brow = eye.gold
    cv.fl_out, cv.fl_mid, cv.fl_core = fl_out, fl_mid, fl_core
    cv.moon_shade = (np.hypot(U - (cz - 8.0), V - (cy - 6.0)) / R).astype(np.float32)
    # grinds: long scrapes along the board, mostly low (rails) and along the top edge, plus broad ground-off runs
    scr = E.Canvas(DG['W'], DG['H'], ppm=DG['ppm'])
    for _ in range(52):
        low = rng.random() < .65
        v = rng.uniform(-44, 34) if low else rng.uniform(70, 92)
        if low and v > 14 and rng.random() < .6: v = rng.uniform(14, 34)
        u = rng.uniform(-70, 180); L = rng.uniform(12, 110); a = np.radians(rng.normal(0, 2.0))
        d = np.array([np.cos(a), np.sin(a)]); n = 9; t = np.linspace(-.5, .5, n)
        pts = np.array([(u, v)]) + np.outer(t * L, d) + np.stack([np.zeros(n), rng.normal(0, .2, n)], 1)
        w = rng.uniform(.35, 1.4) * (1.6 if rng.random() < .2 else 1.0)
        prof = np.sin(np.pi * np.clip(np.linspace(0, 1, n) * rng.uniform(.8, 1.2), 0, 1)) ** .6 * (1 - .35 * np.linspace(0, 1, n))
        scr.stroke(to_cv(pts), w * prof + .02)
    sc = np.clip(scr.inside / .2, 0, 1)
    P2 = np.stack([U * .02, V * .2, np.zeros_like(U)], -1)
    band = np.maximum(ss(30.0, 8.0, V) * (V < 32), ss(82.0, 90.0, V))      # low rail zone, top edge
    streak = ss(.35, .65, value(np.stack([U * .03, V * 2.5, np.zeros_like(U)], -1), 33 + side))
    broad = ss(.58, .64, fbm(P2, 4, seed=31 + side)) * band * (.4 + .6 * streak)
    cv.scrape = np.clip(np.maximum(sc, broad), 0, 1).astype(np.float32)
    cv.scrape_fine = gaussian_filter(sc, 1.5)
    # the cheek outline's own distance (for chips along the edges)
    cv.edge = _sdist(cv, to_cv(M.cheek_outline()))
    return cv


def deck_sample(side, z, y, name):
    cv = deck_canvas(side); return cv.sample(z - DG['U0'], y - DG['V0'], getattr(cv, name))


def maple(ctx, along, across, seed, dirt=.0):
    """Bare maple ply: pale, aged warm, fine grain running `along` (mm), dirt in the grain."""
    P = ctx.P
    Q = np.stack([along * .035, across * .9, np.zeros_like(along)], -1)
    grain = fbm(Q, 3, seed=seed); fine = value(np.stack([along * .1, across * 2.2, np.zeros_like(along)], -1), seed + 1)
    tone = fbm(P * .03, 3, seed=seed + 2)
    a = mix(MAPLE, MAPLE_OLD, .45 + .4 * (tone - .5))
    a = mix(a, MAPLE_GRAIN, .35 * ss(.5, .75, grain) + .12 * fine)
    a = mix(a, MAPLE_DIRT, np.clip(dirt, 0, 1))
    return a, .28 + .08 * fine, .02 * (grain - .5) - .01 * fine


def plies(ctx, t, seed, broken=None):
    """End of the ply stack: t in 0..1 across the board's thickness (7 veneers), glue lines between them."""
    k = np.clip(np.floor(t * 7), 0, 6); f = t * 7 - k
    along = ctx.P[..., 2] + ctx.P[..., 0] * .3
    a, gloss, depth = maple(ctx, along, t * 6.0, seed)
    vary = _hash(k, 3.0, seed)
    a = a * (.86 + .22 * vary)[..., None]
    a = mix(a, PLY_BLACK, (k == 2) * .92)
    a = mix(a, PLY_PINK, (k == 4) * .8)
    glue = 1 - ss(.0, .16, np.minimum(f, 1 - f))
    a = mix(a, GLUE, .55 * glue * (t > .02) * (t < .98))
    grime = ss(.45, .75, fbm(ctx.P * .08, 2, seed=seed + 5))
    a = mix(a, MAPLE_DIRT, .4 * grime)
    if broken is not None:                                     # the snapped end: torn fibres, lighter fresh wood
        fib = value(np.stack([ctx.P[..., 1] * 1.6, t * 30.0, ctx.P[..., 2] * .2], -1), seed + 7)
        a = mix(a, MAPLE * 1.05, .35 * broken); a = mix(a, MAPLE_DIRT, .5 * broken * ss(.55, .8, fib))
        depth = depth - .25 * broken * fib
    return a, gloss - .05 * glue, depth - .04 * glue


def deck_face(ctx, side, z, y, edge=None):
    """The old underside graphic, faded and ground off."""
    P = ctx.P
    smp = lambda k: deck_sample(side, z, y, k)  # noqa: E731
    fo, fm, fc, moon, mouth, teeth, lid, brow, shade, scrape, sfine, _ = (smp(k) for k in (
        'fl_out', 'fl_mid', 'fl_core', 'moon', 'mouth', 'teeth', 'lid', 'brow', 'moon_shade', 'scrape', 'scrape_fine', 'scrape_fine'))
    if edge is None: edge = smp('edge')
    aa = .12
    a = mix(INK_BLACK, INK_BLACK_FADE, .5 * ss(.3, .7, fbm(P * .04, 3, seed=41)))
    # flames: black keyline round the outer tongues
    a = mix(a, PINK, ss(1.0, 1.0 + aa, fo)); a = mix(a, ACID, ss(.6, .6 + aa, fm)); a = mix(a, CREAM, ss(.4, .4 + aa, fc))
    # moon over the flames, keylined
    key = ss(-.05, .05, moon) * (1 - ss(1.2, 1.2 + aa, moon))
    mfill = ss(1.2, 1.2 + aa, moon)
    mc = mix(MOON, MOON_SHADE, .7 * ss(.55, 1.05, shade))
    a = mix(a, INK_BLACK, key); a = mix(a, mc, mfill)
    a = mix(a, INK_BLACK, ss(-.05, .07, mouth)); a = mix(a, CREAM, ss(-.02, .1, teeth) * ss(-.05, .07, mouth))
    a = mix(a, INK_BLACK, np.maximum(lid, .9 * brow))
    # sun-fade and misregistration-free age: colours drift toward a dusty pastel, ink thins in patches
    fade = ss(.3, .8, fbm(P * .02, 3, seed=43))
    lum = a.mean(-1, keepdims=True)
    a = mix(a, a * .72 + lum * .2 + .012, .3 + .3 * fade)
    fl = ss(.0, .3, fo)                                                     # the flame print
    a = mix(a, a * .62 + lum * .22 + .015, .35 * fl)                          # the neon inks have faded most
    flchip = fl * ss(.64, .69, fbm(P * .16, 3, seed=66)) * ss(.3, .6, fbm(P * .04, 2, seed=68))                 # sun-faded: colours lose chroma, black goes charcoal
    thin = ss(.66, .8, fbm(P * .12, 3, seed=45))
    # bare wood where the grinds took the print off, with fine striations along the board; chips at the edges and bolts
    wood, wg, wd = maple(ctx, z, y, 51 + side, dirt=.25 * ss(.4, .8, fbm(P * .06, 2, seed=53)))
    strio = .5 + .5 * np.sin(y * 2 * np.pi / .9 + 6.0 * fbm(np.stack([z * .01, y * .3, 0 * z], -1), 2, seed=55))
    rag = 2.4 * (fbm(P * .35, 3, seed=59) - .5)
    low = ss(-10.0, -38.0, y) + ss(20.0, 12.0, y) * ss(30.0, 22.0, y) * (z < 66.0)        # bottom edges that hit the rails
    chips = (1 - ss(.9, 1.3 + 3.0 * low * ss(.4, .6, fbm(P * .08, 2, seed=58)), edge + rag)) * ss(.35, .5, value(P * (.25, .4, .25), 57) + .15)
    cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    worn_edge = ss(.02, .06, cvx)
    micro = ss(.78, .86, value(np.stack([z * .05, y * 3.0, np.zeros_like(z)], -1), 60)) * ss(.35, .7, fbm(P * .03, 2, seed=62))
    fscr = fl * ss(.8, .84, value(np.stack([z * .03 + 3.0 * fbm(np.stack([z * .01, y * .1, 0 * z], -1), 2, seed=71), y * 1.6, np.zeros_like(z)], -1), 69)) * ss(.4, .6, fbm(P * .03, 2, seed=72))       # grind lines cutting the flames
    bare = np.clip(np.maximum.reduce([scrape, chips, worn_edge, .55 * micro, flchip, fscr]), 0, 1)
    aged = ss(.35, .75, value(np.stack([z * .015, y * .35, np.zeros_like(z)], -1), 64))
    wood = mix(wood, MAPLE_DIRT * .9, .55 * aged)                           # older grinds have gone grey-brown, fresh ones are pale
    a = mix(a, wood * (.9 + .15 * strio)[..., None], bare)
    # grime: dark in the scrape striations and along the scrape edges, darker toward the bottom of the board
    halo = np.clip(sfine * 2.0, 0, 1) * (1 - bare)
    grime = ss(.5, .85, fbm(P * .05, 3, seed=65)) * .4 + .35 * ss(10.0, -36.0, y) + .25 * low
    cavity = 1 - ss(.5, .92, ctx.ao)
    a = mix(a, MAPLE_DIRT * .55, np.clip(grime * bare + .45 * halo * 0 + .5 * cavity, 0, .8))
    a = a * (1 - .25 * grime * (1 - bare) - .3 * halo - .3 * fl * ss(.45, .8, fbm(P * .07, 2, seed=70)) * (1 - bare))[..., None]
    gloss = .34 - .1 * bare + .06 * (1 - fade) - .12 * cavity
    depth = -.12 * bare - .04 * strio * bare + .02 * (fbm(P * .3, 2, seed=67) - .5)
    return a, gloss, depth


# ================================================================================================ griptape
def griptape(ctx, inset, seed, wear_c=None, sticker=None):
    """Black griptape: visible grit speckle (pale and dark grains), pale scuffed patches where boots and hands wore it,
    torn back to the wood along the edge with deeper rips (inset = mm in from the edge)."""
    P = ctx.P
    g1 = value(P * 1.3, seed); g2 = value(P * 2.6, seed + 1); g3 = value(P * .7, seed + 6)
    a = GRIT * (.8 + .3 * g1 + .15 * g2)[..., None]
    hi = ss(.8, .9, g2 * .6 + g1 * .4); lo = ss(.25, .12, g1 * .5 + g3 * .5)
    a = mix(a, srgb('#6b6862'), .55 * hi); a = a * (1 - .35 * lo)[..., None]
    scuff = ss(.52, .7, fbm(P * (.035, .035, .014), 3, seed=seed + 2)) * (.6 + .4 * ss(.3, .7, value(P * (.3, .3, .05), seed + 7)))
    if wear_c is not None: scuff = np.clip(scuff + wear_c, 0, 1)
    a = mix(a, srgb('#5f5b55'), .65 * scuff)                                # grit worn flat and pale
    a = mix(a, GRIT_DUST, .3 * ss(.55, .8, fbm(P * .1, 2, seed=seed + 3)))
    rag = 3.0 * (fbm(P * .25, 3, seed=seed + 4) - .5) + 2.5 * (fbm(P * .06, 2, seed=seed + 5) - .5)
    rip = 7.0 * ss(.62, .78, fbm(P * .05, 2, seed=seed + 8))                # a few deeper rips in from the edge
    e = inset - 1.5 + rag - rip
    torn = 1 - ss(1.2, 1.6, e)
    gloss = .12 + .08 * scuff + .1 * hi
    depth = .09 * (g1 - .5) + .06 * (g2 - .5) + .05 * hi - .03 * scuff
    wood, wgl, wd = maple(ctx, P[..., 2], P[..., 0], seed + 9, dirt=.4)
    lip = (1 - ss(.0, .45, np.abs(e - 1.4))) * (1 - torn)                   # the torn tape edge lifts, curls and catches dust
    a = mix(a, GRIT_DUST * 1.3, .6 * lip)
    a = mix(a, wood, torn); gloss = gloss * (1 - torn) + wgl * torn; depth = depth * (1 - torn) - .2 * torn + .12 * lip
    return a, gloss, depth, torn


@lru_cache(maxsize=None)
def top_canvas():
    (z0, z1), hw = M.TOP['z'], M.TOP['hw']
    cv = E.Canvas(z1 - z0 + 4, 2 * hw + 4, ppm=8.0)
    loop = M.F([(z0, -hw), (z1, -hw), (z1, hw), (z0, hw)], [16.0, 5.0, 5.0, 16.0], 1.2) - (z0 - 2, -hw - 2)
    cv.inset = _sdist(cv, loop)
    return cv


def top_inset(z, x):
    (z0, _), hw = M.TOP['z'], M.TOP['hw']; cv = top_canvas(); return cv.sample(z - z0 + 2, x + hw + 2, cv.inset)


@lru_cache(maxsize=None)
def butt_canvas():
    cv = E.Canvas(60, 130, ppm=8.0)
    loop = M.S.ccw(M.F(M.BUTT_OUT, [3.0, 2.8, 2.8, 2.8, 2.8, 3.0, 12.0, 12.0], 1.0)) - (-30.0, -56.0)
    cv.inset = _sdist(cv, loop)
    return cv


def butt_inset(x, y):
    cv = butt_canvas(); return cv.sample(x + 30.0, y + 56.0, cv.inset)


# ================================================================================================ stickers
def _star(R, r, n=5, a0=np.pi / 2):
    a = a0 + np.arange(2 * n) * np.pi / n; rad = np.where(np.arange(2 * n) % 2 == 0, R, r)
    return np.stack([rad * np.cos(a), rad * np.sin(a)], 1)


def _heart(n=60):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)
    return np.stack([x, y + 3.0], 1) / 16.0 * 11.0, t


def _sticker_layers(kind, rng):
    """[(polygon local mm, colour key)] back to front; the die-cut follows their union. Each sticker is about 22-30 mm."""
    j = lambda p, s=.35: np.asarray(p, float) + rng.normal(0, s, np.shape(p))  # noqa: E731  hand-cut wobble
    if kind == 'bolt':     # thick, irregular hand-cut bolt: never a clean N or Z
        return [(j([(-3.5, 13.0), (6.5, 13.0), (2.6, 3.4), (8.0, 4.4), (-6.0, -14.0), (-1.2, -1.6), (-7.0, -2.4)], .45), 'acid')]
    if kind == 'star':
        return [(j(_star(11.0, 4.8), .25), 'cyan' if rng.random() < .5 else 'acid')]
    if kind == 'heart':
        h, t = _heart(); crack = np.array([(0.0, 7.6), (-1.6, 4.6), (1.4, 1.6), (-1.5, -1.6), (1.1, -4.6), (-.6, -7.2), (0.0, -9.2)])
        tip = h[np.argmin(h[:, 1])]; crack[-1] = tip; crack[0] = h[0]
        right = np.vstack([h[(t > 0) & (t < np.pi)], crack[::-1][:-1]]); left = np.vstack([h[t > np.pi], crack[:-1]])
        return [(_rot(left + (-1.3, 0), np.radians(6)), 'pink'), (_rot(right + (1.3, 0), np.radians(-7)), 'pink')]
    if kind == 'sun':
        return [(j(_star(13.0, 8.4, 11, rng.uniform(0, 1)), .3), 'pink'), (_ellipse((0, 0), 8.0, 8.0, 0, 48), 'acid')]
    if kind == 'pin':
        return [(_rot(np.array([(-15.0, -7.0), (15.0, -7.0), (15.0, 7.0), (-15.0, 7.0)]), 0.0), 'cyan')]
    if kind == 'ghost':        # a lumpy draped bedsheet, die-cut around the figure, one hand lifting the sheet at the right
        body = [(-10.0, -12.6), (-8.2, -10.6), (-7.1, -14.6), (-4.9, -11.4), (-2.3, -13.4), (-.6, -10.9), (1.6, -15.0), (3.4, -12.0),
                (5.9, -13.9), (7.2, -10.8), (9.4, -12.2), (9.7, -6.4), (8.3, -1.6), (9.6, 1.8), (12.2, 4.4), (13.4, 8.2), (11.8, 9.6),
                (10.2, 8.0), (8.4, 6.6), (6.9, 9.0), (5.9, 12.4), (3.4, 15.1), (.2, 15.6), (-2.9, 14.6), (-5.1, 12.4), (-5.6, 9.0),
                (-7.6, 7.4), (-8.4, 3.6), (-8.0, -.4), (-9.6, -4.4), (-10.8, -9.0)]
        b = j(body, .3); shadow = b * 1.0 + (1.4, -1.3)
        return [(shadow, 'pink'), (b, 'white')]
    raise ValueError(kind)


def _ink(kind, L, layer_sd, rng):
    """Inner drawing of a sticker in its local coordinates L (..., 2): (colour key or None, mask) list, front-most last."""
    x, y = L[..., 0], L[..., 1]; out = []
    if kind == 'sun':          # one big eye in the middle of the sun
        eye = (np.abs(x) / 6.0) ** 2 + (np.abs(y) / (2.9 * (1 - (x / 6.2) ** 2).clip(0, 1) ** .5 + 1e-3)) ** 2
        white = (np.abs(x) < 6.0) & (eye < 1.0)
        out += [('white', white.astype(np.float32)), ('cyan', (np.hypot(x, y) < 2.2) * white), ('black', (np.hypot(x - .3, y + .2) < 1.0) * white)]
        lid = np.abs(np.hypot(x, y + 4.5) - 7.4) < .45
        out += [('black', (lid & (y > 1.2) & (np.abs(x) < 5.8)).astype(np.float32))]
    if kind == 'pin':          # a closed safety pin across the label: coil at the back, two wires, a rounded clasp at the front
        a = np.radians(-14.0); u = x * np.cos(a) + y * np.sin(a); v = -x * np.sin(a) + y * np.cos(a)
        def seg(p0, p1, w):
            p0, p1 = np.asarray(p0, float), np.asarray(p1, float); e = p1 - p0
            t = np.clip(((u - p0[0]) * e[0] + (v - p0[1]) * e[1]) / (e @ e), 0, 1)
            return np.hypot(u - p0[0] - e[0] * t, v - p0[1] - e[1] * t) < w
        wire = seg((-9.0, -1.4), (10.0, -2.0), .62) | seg((-9.0, 1.4), (9.0, 1.9), .62)
        coil = np.abs(np.hypot(u + 10.6, v) - 2.1) < .62
        clasp = (np.abs(u - 10.4) / 2.3) ** 4 + (np.abs(v) / 3.4) ** 4 < 1
        steel = wire | coil | clasp
        key = gaussian_filter(steel.astype(np.float32), 1.4) > .04
        out += [('black', key.astype(np.float32)), ('steel', steel.astype(np.float32)),
                ('black', (np.abs((np.abs(u - 10.4) / 2.3) ** 4 + (np.abs(v) / 3.4) ** 4 - .55) < .12).astype(np.float32) * .6)]
    if kind == 'ghost':        # ragged cut-out eye holes (no pupils), drape folds falling from the head and the lifted hand
        ang = np.arctan2(y - 9.4, x + 2.6); r1 = np.hypot((x + 2.6) / 1.5, (y - 9.4) / 2.1) * (1 + .1 * np.sin(3 * ang + 1.3) + .06 * np.sin(5 * ang))
        ang2 = np.arctan2(y - 9.9, x - 1.9); r2 = np.hypot((x - 1.9) / 1.3, (y - 9.9) / 2.3) * (1 + .09 * np.sin(2 * ang2 + .4) + .07 * np.sin(5 * ang2 + 2.0))
        holes = (r1 < 1) | (r2 < 1)
        def fold(p0, p1, bend, w):
            t = np.clip(((x - p0[0]) * (p1[0] - p0[0]) + (y - p0[1]) * (p1[1] - p0[1])) / ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2), 0, 1)
            cx = p0[0] + (p1[0] - p0[0]) * t + bend * np.sin(np.pi * t); cy = p0[1] + (p1[1] - p0[1]) * t
            return (np.hypot(x - cx, y - cy) < w * (1 - .6 * t)).astype(np.float32)
        folds = np.maximum.reduce([fold((-4.2, 6.0), (-6.4, -10.5), -1.2, .45), fold((-.4, 4.6), (-.9, -10.0), .8, .4),
                                   fold((4.2, 5.2), (5.0, -10.4), 1.0, .42), fold((8.6, 6.0), (7.2, -2.0), .6, .35)])
        out += [('lilac', folds * .85), ('black', holes.astype(np.float32))]
    if kind == 'heart':        # a soft highlight on the left half
        out += [('white', ((x + 4.2) ** 2 / 2.4 ** 2 + (y - 6.5) ** 2 / 1.4 ** 2 < 1).astype(np.float32) * .8)]
    return out


INK = dict(lilac=(srgb('#a99bb2'), srgb('#b4aebb')), acid=(ACID, ACID_FADE), pink=(PINK, PINK_FADE), cyan=(CYAN, CYAN_FADE), white=(WHITE, WHITE), black=(INK_BLACK, INK_BLACK_FADE),
           steel=(PIN_STEEL, PIN_STEEL))


def sticker_canvas(W, H, u0, v0, specs, seed, ppm=10.0):
    """Lays stickers back to front on a face canvas (u, v mm with origin u0, v0). spec: (kind, cu, cv, rot deg, scale, fade,
    tear (None or (angle deg, offset mm)), peel (None or (angle deg, offset mm)))."""
    cv = E.Canvas(W, H, ppm=ppm); rng = np.random.default_rng(seed)
    X, Y = cv.grid(); U = X + u0; V = Y + v0
    col = np.zeros(X.shape + (3,), np.float32); cover = np.zeros(X.shape, np.float32); edge = np.zeros(X.shape, np.float32)
    residue = np.zeros(X.shape, np.float32); peel = np.zeros(X.shape, np.float32); fold = np.zeros(X.shape, np.float32)
    lift = np.zeros(X.shape, np.float32)
    for kind, cu, cvv, rot, s, fade, tear, pl in specs:
        th = np.radians(rot); c, sn = np.cos(th), np.sin(th)
        Lx = ((U - cu) * c + (V - cvv) * sn) / s; Ly = (-(U - cu) * sn + (V - cvv) * c) / s; L = np.stack([Lx, Ly], -1)
        to_canvas = lambda p: (_rot(np.asarray(p, float) * s, th) + (cu, cvv)) - (u0, v0)  # noqa: E731
        layers = _sticker_layers(kind, rng)
        sds = [_sdist(cv, to_canvas(p)) / s for p, _ in layers]
        un = np.maximum.reduce(sds)
        border = 1.5 + .5 * (fbm(np.stack([U * .3, V * .3, np.full_like(U, seed + cu)], -1), 2, seed=seed) - .5)
        die = ss(-border - .08, -border + .08, un)
        sc = np.broadcast_to(WHITE, col.shape).copy()
        for sd, (_, key) in zip(sds, layers):
            fresh, old = INK[key]; ink = mix(fresh, old, fade)
            sc = mix(sc, INK_BLACK, ss(-.05, .05, sd)); sc = mix(sc, ink, ss(.75, .85, sd))
        for key, m in _ink(kind, L, un, rng):
            fresh, old = INK[key]; sc = mix(sc, mix(fresh, old, fade), np.clip(m, 0, 1))
        sc = mix(sc, WHITE * .95, .25 * fade)                                 # sun-bleached
        m = die
        if tear is not None:                                                    # a torn-off part: paper residue left behind
            ta = np.radians(tear[0]); d = Lx * np.cos(ta) + Ly * np.sin(ta)
            rag = 2.2 * (fbm(np.stack([U * .5, V * .5, np.full_like(U, cu)], -1), 3, seed=seed + 3) - .5)
            gone = ss(tear[1] - .1, tear[1] + .1, d + rag) * m
            residue = np.maximum(residue * (1 - m), gone * (.72 + .28 * ss(.3, .7, fbm(np.stack([U * .9, V * .25, np.full_like(U, 2 * cu)], -1), 2, seed=seed + 4))))
            m = m * (1 - gone)
        else:
            residue = residue * (1 - m)
        pk = np.zeros_like(m)
        if pl is not None:                                                      # a lifted corner: backing paper shows, fold shadow
            pa = np.radians(pl[0]); d = Lx * np.cos(pa) + Ly * np.sin(pa)
            pk = ss(pl[1] - .05, pl[1] + .05, d) * m
            fold = np.maximum(fold * (1 - m), (1 - ss(0, .6, np.abs(d - pl[1]))) * m)
            lift = np.maximum(lift * (1 - m), pk * np.clip((d - pl[1]) * .12, 0, .6))
        else:
            fold = fold * (1 - m); lift = lift * (1 - m)
        col = mix(col, sc, m); cover = np.maximum(cover, m); peel = np.maximum(peel * (1 - m), pk)
        edge = np.maximum(edge * (1 - m), (1 - ss(0, .45, np.abs(un + border))) * die)
    cv.col = col; cv.cover = cover; cv.edge = edge; cv.residue = residue; cv.peel = peel; cv.fold = fold; cv.lift = lift
    return cv


def _scs(cv, a, b, name):
    if name == 'col':
        return np.stack([cv.sample(a, b, cv.col[..., i]) for i in range(3)], -1)
    return cv.sample(a, b, getattr(cv, name))


# magazine faces: sides in (z, y), ends in (x, y); only y < -40 shows below the well
MAG_SIDE = dict(W=46.0, H=120.0, u0=83.0, v0=-150.0)
MAG_END = dict(W=32.0, H=120.0, u0=-16.0, v0=-150.0)
STICKERS = {
    'r': [('star', 93.0, -136.0, 12.0, .85, .55, None, None), ('sun', 113.0, -121.0, 0.0, 1.15, .5, None, (-40.0, 9.0)),
          ('ghost', 104.0, -62.0, -8.0, 1.2, .35, (200.0, 9.0), None), ('heart', 112.0, -95.0, -10.0, 1.05, .4, (-70.0, 8.0), None),
          ('bolt', 98.0, -99.0, 32.0, 1.2, .3, None, None), ('star', 121.0, -50.0, -20.0, .55, .6, None, None)],
    'l': [('heart', 116.0, -128.0, 8.0, .9, .5, None, None), ('sun', 105.0, -66.0, 10.0, 1.3, .4, None, (150.0, 11.0)),
          ('star', 94.0, -122.0, 30.0, .8, .35, None, None), ('pin', 104.0, -98.0, -32.0, 1.05, .45, None, None),
          ('bolt', 115.0, -88.0, -30.0, .95, .55, (90.0, 5.0), None)],
    'f': [('star', -1.0, -64.0, 0.0, .75, .45, None, None), ('ghost', -1.0, -128.0, 4.0, .95, .5, None, None),
          ('bolt', 2.0, -98.0, -28.0, 1.0, .35, None, (60.0, 7.0))],
    'b': [('heart', 0.0, -70.0, 6.0, .9, .4, None, None), ('sun', 2.0, -128.0, 0.0, .85, .45, None, None),
          ('star', -2.0, -100.0, -14.0, .75, .6, (0.0, 4.0), None)],
}


@lru_cache(maxsize=None)
def mag_canvas(face):
    P = MAG_SIDE if face in 'rl' else MAG_END
    return sticker_canvas(P['W'], P['H'], P['u0'], P['v0'], STICKERS[face], {'r': 3, 'l': 5, 'f': 7, 'b': 9}[face])


# small stickers elsewhere: the shroud flanks and the top deck (shooter's view)
SHROUD_ST = {1: [('star', 236.0, 45.0, 15.0, .55, .5, (120.0, 4.0), None)], -1: [('bolt', 236.0, 45.0, -18.0, .55, .45, None, None)]}
TOP_ST = [('sun', 112.0, 2.0, 0.0, .8, .65, (-30.0, 8.0), None)]


@lru_cache(maxsize=None)
def shroud_canvas(side):
    return sticker_canvas(40.0, 34.0, 216.0, 28.0, SHROUD_ST[side], 13 if side > 0 else 17)


@lru_cache(maxsize=None)
def top_sticker_canvas():
    return sticker_canvas(40.0, 34.0, 92.0, -15.0, TOP_ST, 19)


def stickered(ctx, base, gloss, depth, cv, a, b):
    """Composite a sticker canvas over a painted base."""
    col, cover, edge, res, peel, fold, lift = (_scs(cv, a, b, k) for k in ('col', 'cover', 'edge', 'residue', 'peel', 'fold', 'lift'))
    P = ctx.P
    scratch = ss(.7, .76, value(np.stack([a * .25, b * 2.2, np.zeros_like(a)], -1), 71)) * ss(.4, .7, fbm(P * .08, 2, seed=73))
    sc = mix(col, WHITE * .9, .75 * scratch)                       # scratches through the ink show the white vinyl
    sc = mix(sc, BACKING, peel)
    dirt = ss(.5, .85, fbm(P * .07, 3, seed=75))
    sc = mix(sc, srgb('#5a5245'), .18 * dirt + .45 * edge)
    a_ = mix(base, mix(RESIDUE, srgb('#8f8878'), .4 * dirt), .85 * res)
    a_ = mix(a_, sc, cover)
    a_ = mix(a_, INK_BLACK, .5 * fold * cover)
    g = gloss * (1 - cover) + (.42 - .2 * scratch - .2 * dirt - .25 * peel) * cover
    g = g * (1 - res) + .2 * res
    d = depth * (1 - cover) + cover * (.09 + 1.0 * lift - .03 * scratch) + .04 * res
    return a_, g, d


# ================================================================================================ steel, tape, wheel, handle
def steel(ctx, tone, seed, rust=.25):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = value(P * (1.2, 1.2, .03), seed); t = fbm(P * .03, 3, seed=seed + 1)
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx)
    t2 = fbm(P * .09, 2, seed=seed + 2)
    a = tone * (.85 + .3 * brush)[..., None]
    a = mix(a, GUN_DARK, .45 * cavity + .2 * t)
    a = mix(a, SOOT, .3 * ss(.45, .75, t2) + .4 * cavity * ss(.3, .6, t2 + .2))
    a = mix(a, RUST, rust * cavity * ss(.45, .75, t))
    a = mix(a, GUN_EDGE, .55 * edge)
    scr = ss(.74, .8, value(np.stack([P[..., 2] * .06, P[..., 1] * 1.8, P[..., 0] * 1.8], -1), seed + 3)) * ss(.5, .7, fbm(P * .05, 2, seed=seed + 4))
    scr = scr * (1 - ss(.6, .85, np.abs(ctx.N[..., 2])))
    a = mix(a, GUN_EDGE * .8, .4 * scr)
    gloss = .36 + .12 * brush + .2 * edge - .18 * cavity - .1 * ss(.45, .75, t2) + .1 * scr
    depth = .006 * (brush - .5) - .02 * scr
    return a, gloss, depth


def tape(ctx, along, ang, pitch, seed, colour=TAPE, end=None, pink_band=None):
    """Glossy electrical tape wound in a helix: each wrap steps .25 mm over the one below with a dark crease under its
    edge and a bright rolled lip, stretch wrinkles across the wraps, dust packed into the steps; `end` = the `along` value
    where the winding stops in a ragged, frayed, lifted last turn over the bare grip polymer."""
    P = ctx.P
    ph = along / pitch + ang / (2 * np.pi)
    f = np.mod(ph, 1.0)
    step = .25 * f
    crease = 1 - ss(.0, .06, f)
    lip = (1 - ss(.0, .07, 1 - f)) * ss(.0, .02, 1 - f)
    wr = fbm(np.stack([along * .4, ang * 6.0, np.zeros_like(along)], -1), 2, seed=seed) - .5
    wrinkle = ss(.62, .8, value(np.stack([along * .15, ang * 9.0, np.zeros_like(along)], -1), seed + 7)) * (.5 + .5 * np.sin(f * 2 * np.pi * 3.0))
    col = np.broadcast_to(colour, P.shape).copy()
    if pink_band is not None:
        wrap = np.floor(ph); col = mix(col, TAPE_PINK, ((wrap >= pink_band[0]) & (wrap <= pink_band[1])).astype(np.float32))
    dust = ss(.55, .85, fbm(P * .09, 2, seed=seed + 1))
    a = col * (.85 + .3 * wr)[..., None]
    a = mix(a, GUN_DARK * .4, .7 * crease)
    a = mix(a, TAPE_DUST, .55 * crease * dust + .15 * dust)
    a = mix(a, a * 2.2 + .03, .55 * lip + .25 * wrinkle)
    gloss = .66 - .35 * crease + .12 * lip - .25 * dust + .06 * wr - .1 * wrinkle
    depth = step + .03 * wr + .04 * wrinkle
    if end is not None:
        rag = 1.8 * (fbm(np.stack([ang * 8.0, along * .2, np.zeros_like(ang)], -1), 3, seed=seed + 2) - .5)
        teeth = .8 * (value(np.stack([ang * 40.0, np.zeros_like(ang), np.zeros_like(ang)], -1), seed + 3) - .5)
        e = (end + rag + teeth) - along                                       # > 0 where the tape still covers the grip
        bare = 1 - ss(-.15, .15, e)
        fray = (1 - ss(0, 2.5, e)) * (1 - bare)                              # stretched, lifted last turn: grey, dusty, fibrous
        fib = ss(.5, .8, value(np.stack([ang * 60.0, along * .3, np.zeros_like(ang)], -1), seed + 6))
        poly = GRIP_POLY * (.8 + .3 * value(P * 1.4, seed + 4))[..., None]
        glue = ss(.45, .75, fbm(P * .2, 2, seed=seed + 5)) * (1 - ss(0, 9.0, -e))
        poly = mix(poly, srgb('#4a4236'), .7 * glue)                          # old adhesive smeared on the grip below the tape
        a = mix(a, mix(TAPE_DUST * 1.5, srgb('#77736a'), fib), .75 * fray)
        a = mix(a, poly, bare)
        gloss = gloss * (1 - bare) * (1 - .5 * fray) + (.2 + .25 * glue) * bare
        depth = depth * (1 - bare) - .3 * bare + .25 * fray
    return a, gloss, depth


def wheel(ctx, x, y, z):
    P = ctx.P; cy, cz = D.MAG_BOT, M.MAG_C
    ang = np.arctan2(y - cy, z - cz); rr = np.hypot(y - cy, z - cz)
    tread = ss(M.WHEEL_R - 2.0, M.WHEEL_R - .5, rr) * ss(M.WHEEL_HW - 4.0, M.WHEEL_HW - 6.0, np.abs(x))
    scuff = ss(.6, .8, value(np.stack([x * 1.6, ang * M.WHEEL_R * .07, np.zeros_like(x)], -1), 81))
    dirt = ss(.4, .8, fbm(P * .08, 3, seed=83))
    yel = ss(.3, .7, fbm(P * .05, 2, seed=85))
    a = mix(URETH, srgb('#d6c48e'), .5 * yel)
    a = mix(a, URETH_DIRT, .55 * tread + .3 * dirt + .2 * (1 - ss(.5, .92, ctx.ao)))
    a = mix(a, URETH * 1.05, .3 * scuff * tread)
    chunk = ss(.7, .76, value(P * .35, 87)) * ss(.02, .06, gaussian_filter(ctx.cvx, ctx.ss))
    a = mix(a, URETH_DIRT * .6, .7 * chunk)
    gloss = .3 - .12 * tread + .1 * scuff - .15 * chunk
    depth = -.06 * scuff * tread - .3 * chunk + .02 * (fbm(P * .4, 2, seed=89) - .5)
    return a, gloss, depth


# ================================================================================================ paint
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    depth = np.zeros_like(x); met = metallic(c)
    if m == 'deck':
        if nm.startswith('cheek'):
            side = 1 if x.mean() > 0 else -1
            outer = (np.abs(n[..., 0]) > .9) & (side * n[..., 0] > 0) & (np.abs(x) > M.CHEEK_X[1] - .2)
            t = np.clip((np.abs(x) - M.CHEEK_X[0]) / (M.CHEEK_X[1] - M.CHEEK_X[0]), 0, 1)
            broken = ss(-46.0, -52.0, z) * (y > 14.0)
            pa, pg, pd = plies(ctx, t, 101 + side, broken)
            fa, fg, fd = deck_face(ctx, side, z, y)
            w = outer.astype(np.float32)
            # the rounded outer bevel: the print wraps on, worn through to the top veneer
            bev = (~outer) & (t > .7); wood, wgl, wd = maple(ctx, z, y, 107 + side, dirt=.3)
            a = np.where(w[..., None] > .5, fa, np.where(bev[..., None], mix(wood, fa, .25 * ss(.95, 1.0, t)), pa))
            gloss = np.where(outer, fg, np.where(bev, wgl, pg)); depth = np.where(outer, fd, np.where(bev, wd, pd))
        elif nm.startswith('top'):
            t = np.clip((y - M.TOP['y'][0]) / (M.TOP['y'][1] - M.TOP['y'][0]), 0, 1)
            pa, pg, pd = plies(ctx, t, 111)
            ins = top_inset(z, x)
            heel = .5 * ss(.4, .7, fbm(P * (.05, .05, .02), 2, seed=113)) * ss(-40.0, 0.0, z) * ss(160.0, 120.0, z)
            ga, gg, gd, torn = griptape(ctx, ins, 115, heel)
            ga, gg, gd = stickered(ctx, ga, gg, gd, top_sticker_canvas(), z - 92.0, x + 15.0)
            up = n[..., 1] > .9
            a = np.where(up[..., None], ga, pa); gloss = np.where(up, gg, pg); depth = np.where(up, gd, pd)
        else:   # the kicktail butt: griptape on the shoulder face, the old graphic's flames on the front, plies round the rim
            t = np.clip((z - M.BUTT_Z[0]) / (M.BUTT_Z[1] - M.BUTT_Z[0]), 0, 1)
            broken = ss(-38.0, -44.0, y)
            pa, pg, pd = plies(ctx, 1 - t, 121, broken)
            ins = butt_inset(x, y)
            ga, gg, gd, torn = griptape(ctx, ins, 123)
            fa, fg, fd = deck_face(ctx, 1, x * 1.6 + 120.0, y * .8 - 10.0, edge=ins)
            wa, wg2, wd2 = maple(ctx, y, x, 125, dirt=.35 * ss(.4, .8, fbm(P * .06, 2, seed=126)))
            wa = wa * (1 - .35 * (1 - ss(.5, .92, ctx.ao)))[..., None]
            frag = 1 - ss(.9, 1.1, np.hypot((x - 9.0) / 11.0, (y + 30.0) / 16.0) + .35 * (fbm(P * .15, 2, seed=127) - .5))
            fa = mix(wa, fa, frag); fg = wg2 * (1 - frag) + fg * frag; fd = wd2 * (1 - frag) + fd * frag
            back, front = n[..., 2] < -.9, n[..., 2] > .9
            a = np.where(back[..., None], ga, np.where(front[..., None], fa, pa))
            gloss = np.where(back, gg, np.where(front, fg, pg)); depth = np.where(back, gd, np.where(front, fd, pd))
        return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .86), height=(np.asarray(depth) * .001).astype(np.float32), metallic=0.)
    if m == 'magbox':
        a, gloss, depth = steel(ctx, srgb('#1c1d1f'), 131, rust=.1)
        side_face = np.abs(n[..., 0]) >= np.abs(n[..., 2])
        A = np.zeros_like(a); G = np.zeros_like(gloss); Dd = np.zeros_like(depth)
        for face, sel in (('r', side_face & (x > 0)), ('l', side_face & (x <= 0)), ('f', ~side_face & (z > M.MAG_C)), ('b', ~side_face & (z <= M.MAG_C))):
            Pm = MAG_SIDE if face in 'rl' else MAG_END
            ua = z - Pm['u0'] if face in 'rl' else x - Pm['u0']
            sa, sg, sd = stickered(ctx, a, gloss, depth, mag_canvas(face), ua, y - Pm['v0'])
            A = np.where(sel[..., None], sa, A); G = np.where(sel, sg, G); Dd = np.where(sel, sd, Dd)
        a, gloss, depth = A, G, Dd
        # the hidden top half (in the well) stays plain worn metal with feed-lip wear
        a = mix(a, srgb('#3a3c3e'), .3 * ss(-44.0, -36.0, y))
    elif m == 'urethane' or nm.startswith('wheel.cut'):
        a, gloss, depth = wheel(ctx, x, y, z)
        if nm.startswith('wheel.cut'): a = a * .82; met = 0.
    elif m == 'hub':
        a = mix(HUB, srgb('#6a8f94'), .45 * ss(.3, .8, fbm(P * .06, 2, seed=141)))
        a = mix(a, GUN_DARK, .35 * (1 - ss(.5, .92, ctx.ao)) + .2 * ss(.6, .85, fbm(P * .2, 2, seed=143)))
        gloss = .3 + .1 * (value(P * .8, 145) - .5); depth = -.02 * ss(.6, .85, fbm(P * .2, 2, seed=143))
    elif m == 'bearing':
        rr = np.hypot(y - D.MAG_BOT, z - M.MAG_C)
        a = np.where((rr > 7.6)[..., None], ZINC * .9, np.where((rr > 3.6)[..., None], srgb('#191818'), np.where((rr > 2.2)[..., None], ZINC, GUN_DARK)))
        a = mix(a, SOOT, .3 * ss(.4, .8, fbm(P * .3, 2, seed=147)))
        gloss = np.where(rr > 7.6, .55, np.where(rr > 3.6, .3, .5)); depth = -.2 * ((rr > 7.4) & (rr < 7.8)) - .3 * (rr < 2.2)
    elif m == 'tape':
        if nm.startswith('fgrip'):
            zc = (M.fgrip_back(y) + M.fgrip_front(y)) / 2
            a, gloss, depth = tape(ctx, -y, np.arctan2(x, z - zc), 9.0, 151, pink_band=(5, 6))
        else:
            zc = (M.grip_back(y) + M.grip_front(y)) / 2
            a, gloss, depth = tape(ctx, -y, np.arctan2(x, z - zc), 10.0, 153, end=111.0)
            palm = ss(.3, .7, -n[..., 2]) * ss(-95.0, -40.0, y)
            a = mix(a, a * 1.5 + .01, .35 * palm); gloss = gloss + .12 * palm
    elif m in ('washer', 'nut', 'kingpin'):
        a, gloss, depth = steel(ctx, ZINC, {'washer': 161, 'nut': 163, 'kingpin': 165}[m], rust=.15)
        a = mix(a, ZINC_DARK, .35 * ss(.4, .8, fbm(P * .1, 2, seed=167)))
        if m == 'kingpin':
            th = .5 + .5 * np.sin(-x * 2 * np.pi / 1.25); a = a * (.8 + .3 * th)[..., None]; depth = depth + .12 * th
        gloss = gloss + .12
    elif m == 'bushing':
        a = mix(BUSHING, srgb('#9a9548'), .45 * ss(.3, .8, fbm(P * .1, 2, seed=171)))
        a = mix(a, URETH_DIRT * .7, .45 * (1 - ss(.5, .92, ctx.ao)) + .3 * ss(.55, .85, fbm(P * .15, 2, seed=173)))
        crack = ss(.75, .8, value(np.stack([x * .2, np.arctan2(y - D.CHARGING[1], z - D.CHARGING[2]) * 8.0, np.zeros_like(x)], -1), 175))
        a = mix(a, URETH_DIRT * .5, .5 * crack)
        gloss = .32 - .1 * crack; depth = -.1 * crack
    elif m == 'cavity':
        a = np.broadcast_to(GUN_DARK * .5, P.shape).copy(); gloss = np.full_like(x, .2)
    elif m == 'shellbrass':
        a = np.broadcast_to(srgb('#8a6a32'), P.shape).copy(); gloss = np.full_like(x, .5)
    else:   # rec, rec_in, steel, steel_dark, shroud, frame, boltsteel, bolt
        tone = {'boltsteel': srgb('#45484c'), 'steel_dark': srgb('#17181a'), 'rec_in': GUN_DARK, 'bolt': srgb('#4a4c4e')}.get(m, GUNMETAL)
        a, gloss, depth = steel(ctx, tone, {'shroud': 181, 'frame': 183, 'rec': 185}.get(m, 187))
        if m == 'bolt':                     # truck bolt heads: an allen socket worn bright round its rim
            a = mix(a, GUN_EDGE, .3); gloss = gloss + .1
        if nm.startswith('shroud.f2'):      # a strip of griptape cut to fit the shroud top
            ins = np.minimum.reduce([np.abs(x + 9.0), np.abs(9.0 - x), z - 182.0, 256.0 - z])
            ga, gg, gd, torn = griptape(ctx, ins + 1.0, 191)
            strip = ss(0.0, .2, ins)
            a = mix(a, ga, strip); gloss = gloss * (1 - strip) + gg * strip; depth = depth * (1 - strip) + (gd + .15) * strip
        elif nm.startswith(('shroud.f0', 'shroud.f4')):
            side = 1 if x.mean() > 0 else -1
            a, gloss, depth = stickered(ctx, a, gloss, depth, shroud_canvas(side), z - 216.0, y - 28.0)
        if m == 'frame' and nm.startswith('rod'):   # tape wraps on the stock: black at the hinge end, pink near the butt
            for z0, z1, colr, sd in ((-112.0, -86.0, TAPE, 193), (-238.0, -222.0, TAPE_PINK, 195)):
                band = ss(z0, z0 + .4, z) * ss(z1, z1 - .4, z)
                ta, tg, td = tape(ctx, z, np.arctan2(x, y), 7.0, sd, colour=colr)
                a = mix(a, ta, band); gloss = gloss * (1 - band) + tg * band; depth = depth * (1 - band) + (td + .3) * band
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .86), height=(np.asarray(depth) * .001).astype(np.float32), metallic=met)


def preview(out):
    """Flat pictures of the canvases: both deck graphics (with grinds) and the four magazine faces."""
    import os
    from PIL import Image
    os.makedirs(out, exist_ok=True)

    def save(img, name, k=1):
        im = Image.fromarray((np.clip(img[::-1], 0, 1) ** (1 / 2.2) * 255).astype('u1'))
        if k != 1: im = im.resize((im.width * k, im.height * k), Image.NEAREST)
        im.save(os.path.join(out, name))
    for side in (1, -1):
        cv = deck_canvas(side)
        a = np.zeros(cv.moon.shape + (3,), np.float32) + INK_BLACK
        a = mix(a, PINK, ss(1.0, 1.1, cv.fl_out)); a = mix(a, ACID, ss(.6, .7, cv.fl_mid)); a = mix(a, CREAM, ss(.4, .5, cv.fl_core))
        a = mix(a, INK_BLACK, ss(-.05, .05, cv.moon)); a = mix(a, mix(MOON, MOON_SHADE, .7 * ss(.55, 1.05, cv.moon_shade)), ss(1.2, 1.3, cv.moon))
        a = mix(a, INK_BLACK, ss(-.05, .07, cv.mouth)); a = mix(a, CREAM, ss(-.02, .1, cv.teeth) * ss(-.05, .07, cv.mouth))
        a = mix(a, INK_BLACK, np.maximum(cv.lid, cv.brow))
        a = mix(a, MAPLE, cv.scrape)
        a = a * (cv.edge > 0)[..., None] + .15 * (cv.edge <= 0)[..., None]
        save(a, 'deck-%s.png' % ('right' if side > 0 else 'left'))
    for face in 'rlfb':
        cv = mag_canvas(face); a = mix(np.zeros_like(cv.col) + srgb('#1c1d1f'), cv.col, cv.cover); a = mix(a, RESIDUE, cv.residue * (1 - cv.cover))
        a = mix(a, BACKING, cv.peel)
        save(a, 'mag-%s.png' % face, 2)
