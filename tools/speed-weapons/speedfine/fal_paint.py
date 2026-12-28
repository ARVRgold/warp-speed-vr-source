"""WICKER paint for the FAL: harvest fire, folk horror.

Blackened, scorched steel with soot, ember-orange heat colour round the gas block and the muzzle. Dark, oil-stained
wood carved in a tight woven-wicker relief; woven straw bands with small glowing embers in the weave. On each receiver
flank a bordered relief panel: a wicker-man effigy (a humanoid cage of woven sticks) rising from flames, corn dolls on
stakes in a stubble field and the smoke of the fire, raised and rubbed bright on a stippled black ground with ember
glints. A large corn doll on each magazine flank. Every finish is a procedure of the texel's model position (mm),
normal, occlusion and convexity. No letters, numbers, logos or tally marks anywhere.
"""
from functools import lru_cache

from . import common  # noqa: F401  (puts fine on sys.path)

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import fal_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot)
                  for slot in (M.BODY, M.MAG, M.BOLT))

F32 = np.float32
BLACK = srgb('#1f1f1e')
SCORCH = srgb('#171514')
SHADOW = srgb('#0f0e0e')
SOOT = srgb('#0b0a0a')
RUST = srgb('#4b2a1a')
BRIGHT = srgb('#a4a097')
HEAT = srgb('#5a2810')
HEAT_HOT = srgb('#9a4a1a')
HEAT_BLUE = srgb('#2a3046')
RELIEF_DARK = srgb('#4a4640')
RELIEF_BRIGHT = srgb('#d3c8ac')
EMBER = srgb('#ff6a12')
EMBER_CORE = srgb('#ffc35a')
EMBER_DARK = srgb('#7a1a06')
BRASS = srgb('#a98a52')
BRASS_DARK = srgb('#4a3a24')
WOOD = srgb('#3a2416')
WOOD_DEEP = srgb('#140b07')
WOOD_LIT = srgb('#6a4a30')
STRAW = srgb('#b49658')
STRAW_DARK = srgb('#6e5530')
STRAW_SOOT = srgb('#2e2418')

METAL = {'steel': .0, 'brass': .75, 'copper': .8, 'carrier': .5, 'carrier_dark': .3, 'handle': .7, 'barrel': .0}


def metallic(chart):
    return METAL.get(chart.material, 0.)


def mix_s(a, b, t):
    return a + (b - a) * t


# ============================================================================================ relief drawing
def smooth_path(points, closed=False, step=.6):
    from scipy.interpolate import CubicSpline
    points = np.asarray(points, float)
    if closed:
        points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1] / step)), endpoint=not closed))


class Relief:
    """A panel canvas in mm with height, polish, cut, ember and hollow layers."""

    def __init__(self, w, h, ppm=8.0):
        self.cv = E.Canvas(w, h, ppm)
        shape = self.cv.panel.shape
        self.height, self.polish, self.cut, self.ember, self.hollow, self.border = (np.zeros(shape, F32) for _ in range(6))
        self.X, self.Y = self.cv.grid()

    # signed inside distance (mm, + inside) of primitives over the whole canvas
    def stroke(self, pts, widths):
        pts = np.asarray(pts, F32); widths = np.broadcast_to(np.asarray(widths, F32), (len(pts),))
        out = np.full(self.X.shape, -1e3, F32)
        win = self.cv._window(pts, float(widths.max()) + 3)
        if win is None:
            return out
        x0, y0, x1, y1 = win
        out[y0:y1, x0:x1] = self.cv._dist(pts, widths, win)
        return out

    def polygon(self, poly):
        mask = E.polygon_mask(self.cv, np.asarray(poly, float))
        return ((distance_transform_edt(mask) - distance_transform_edt(~mask)) / self.cv.ppm).astype(F32)

    def disc(self, c, r):
        return (r - np.hypot(self.X - c[0], self.Y - c[1])).astype(F32)

    def lay(self, inside, height, polish, form=1.6, soft=(-.15, .45), floor=.3):
        cover = ss(soft[0], soft[1], inside)
        shape = ss(0, form, inside)
        self.height = mix_s(self.height, height * (floor + (1 - floor) * shape), cover).astype(F32)
        self.polish = mix_s(self.polish, polish * (.35 + .65 * shape), cover).astype(F32)
        self.cut *= 1 - cover * .95
        self.ember *= 1 - cover
        self.hollow *= 1 - cover
        return cover

    def line(self, pts, half, layer='cut'):
        d = self.stroke(pts, half)
        v = np.clip(d * self.cv.ppm / 1.2 + .5, 0, 1)
        setattr(self, layer, np.maximum(getattr(self, layer), v.astype(F32)))


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return mix_s(b, a, h) - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def wicker_man(R, at, s=1.0, seed=1):
    """A humanoid cage of woven sticks: arms raised, round head with dark eye hollows."""
    ox, oy = at

    def P(pts):
        return [(ox + u * s, oy + v * s) for u, v in pts]
    legs = np.maximum(R.stroke(P([(-3.6, .5), (-3.3, 7), (-3.9, 12.5)]), [2.4 * s, 2.5 * s, 2.9 * s]),
                      R.stroke(P([(3.6, .5), (3.3, 7), (3.9, 12.5)]), [2.4 * s, 2.5 * s, 2.9 * s]))
    torso = R.polygon(P([(-6.0, 11.5), (6.0, 11.5), (7.6, 18), (9.4, 24.5), (6.5, 26.3), (-6.5, 26.3), (-9.4, 24.5), (-7.6, 18)]))
    arms = np.maximum(R.stroke(P([(-8.0, 24.0), (-14.0, 27.5), (-20.0, 33.5)]), [2.5 * s, 2.1 * s, 1.7 * s]),
                      R.stroke(P([(8.0, 24.0), (14.0, 27.5), (20.0, 33.5)]), [2.5 * s, 2.1 * s, 1.7 * s]))
    neck = R.stroke(P([(0, 25), (0, 28)]), 1.9 * s)
    head = R.disc((ox, oy + 31.6 * s), 4.4 * s)
    body = smax(np.maximum(legs, arms), torso, .8 * s)
    body = smax(smax(body, neck, .6 * s), head, .7 * s)
    R.lay(body, .82, .78, form=1.2 * s, floor=.55)
    inside = body > .95 * s
    # the woven lattice: two families of sticks, each about 1 mm wide, with dark hollows between
    u = (R.X - ox) / s; v = (R.Y - oy) / s
    pitch = 2.9
    fa = np.abs(np.mod((u * .62 + v * .78) / pitch, 1) - .5) * pitch
    fb = np.abs(np.mod((-u * .62 + v * .78) / pitch, 1) - .5) * pitch
    bar = np.minimum(fa, fb)
    over = np.mod(np.floor((u * .62 + v * .78) / pitch) + np.floor((-u * .62 + v * .78) / pitch), 2)
    lift = np.where(fa < fb, over, 1 - over)          # over-under: the upper stick at each crossing is higher
    hole = ss(.45, .85, bar) * inside
    R.height = np.where(inside, mix_s(R.height, .22, hole) + .14 * (1 - hole) * lift, R.height).astype(F32)
    R.polish = np.where(inside, mix_s(R.polish, .1, hole) + .12 * (1 - hole) * lift, R.polish).astype(F32)
    R.hollow = np.maximum(R.hollow, (hole * ss(.9 * s, 1.6 * s, body)).astype(F32))
    # ember glow deep inside the lower cage, fading upward
    glow = hole * (1 - ss(oy + 6 * s, oy + 20 * s, R.Y)) * ss(.55, .8, fbm(np.stack([R.X * .35, R.Y * .35, 0 * R.X + seed], -1), 2, seed=seed))
    R.ember = np.maximum(R.ember, (glow * .9).astype(F32))
    # bound outline sticks and binding knots
    rim = ss(-.1, .3, body) * (1 - ss(.75 * s, 1.15 * s, body))
    R.height = np.maximum(R.height, (.95 * rim).astype(F32)); R.polish = np.maximum(R.polish, (.88 * rim).astype(F32))
    for kx, ky in ((0, 26), (-8.2, 24.2), (8.2, 24.2), (-20, 33.5), (20, 33.5), (-5.6, 12), (5.6, 12), (-3.4, 6.5), (3.4, 6.5)):
        k = R.disc((ox + kx * s, oy + ky * s), 1.15 * s)
        R.lay(k, 1.0, 1.0, form=.6, floor=.6)
        R.line(P([(kx - .9, ky - .3), (kx + .9, ky + .3)]), .18 * s)
    # eye hollows in the head cage
    for ex in (-1.6, 1.6):
        e = R.stroke(P([(ex - .5, 31.9), (ex + .5, 31.6)]), .95 * s)
        cover = ss(-.1, .3, e)
        R.height = mix_s(R.height, .1, cover).astype(F32); R.polish = mix_s(R.polish, 0, cover).astype(F32)
        R.hollow = np.maximum(R.hollow, cover.astype(F32))
        R.ember = np.maximum(R.ember, (ss(.4, .9, e) * .8).astype(F32))
    return body


def flames(R, at, width, tall, seed=3):
    """Tongues of fire, raised relief with an ember-enamel core."""
    rng = np.random.default_rng(seed)
    ox, oy = at
    n = 7
    us = np.linspace(-width / 2, width / 2, n) + rng.uniform(-1.2, 1.2, n)
    order = np.argsort(np.abs(us))[::-1]
    for i in order:
        u0 = us[i]; h = tall * (1 - .55 * (abs(u0) / (width / 2)) ** 1.4) * rng.uniform(.8, 1.05)
        lean = rng.uniform(-.25, .25) * h + .12 * u0
        t = np.linspace(0, 1, 14)
        pts = np.stack([ox + u0 + lean * t ** 1.6 + .9 * np.sin(t * 5 + i), oy + h * t], 1)
        w = 2.4 * (1 - t) ** .75 * (.65 + .35 * np.sin(np.pi * np.clip(t * 1.4, 0, 1))) + .15
        d = R.stroke(pts, w)
        R.lay(d, .72, .7, form=1.1, floor=.5)
        core = ss(.9, 1.7, d) * (1 - ss(.45, .8, (R.Y - oy) / max(h, 1)))
        R.ember = np.maximum(R.ember, (core * .95).astype(F32))
        R.line(pts[2:11] + (0.0, 0.0), .16)


def smoke(R, pts, width, seed=5):
    """Billowing smoke: a trail of overlapping puffs that swell as they drift from the fire, laid as one soft mass."""
    rng = np.random.default_rng(seed)
    path = smooth_path(pts, step=.4)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    at, union = .0, np.full(R.X.shape, -1e3, F32)
    while at < L[-1] - 1:
        t = at / L[-1]
        r = width * (.45 + 1.15 * t ** .7) * rng.uniform(.8, 1.15) * (1 - .55 * ss(.85, 1., t))
        c = path[np.searchsorted(L, at)] + rng.normal(0, .3 * r, 2)
        union = np.maximum(union, R.disc(c, r))
        at += r * rng.uniform(.8, 1.1)
    cover = ss(-.15, .35, union) * (R.height < .5)
    dome = gaussian_filter(np.clip(union, 0, 3), 1.2 * R.cv.ppm) / 3
    R.height = np.maximum(R.height, (cover * (.2 + .3 * np.sqrt(np.clip(dome * 2, 0, 1)))).astype(F32))
    R.polish = np.maximum(R.polish, (cover * (.22 + .3 * dome)).astype(F32))
    edge = ss(-.15, .0, union) * (1 - ss(.0, .2, union)) * (R.height < .5)
    R.cut = np.maximum(R.cut, (edge * .5).astype(F32))


def corn_doll(R, at, s=1.0, stake=True, seed=7, tilt=0.0):
    """A corn dolly bound to a stake, faceless: a bulb of bound straw for a head with a spray of ears above it,
    limp plaited arms with tassels, a bound waist and a long ragged straw skirt. tilt: degrees, leaning on the stake."""
    ox, oy = at
    c, sn = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    lw = s ** .5
    rng = np.random.default_rng(seed)

    def P(pts):
        pts = np.asarray(pts, float)
        u, v = pts[:, 0] * s, pts[:, 1] * s
        return np.stack([ox + u * c - v * sn, oy + u * sn + v * c], 1)
    if stake:
        st = R.stroke(P([(0, -11), (.2, -18.5)]), .85 * s)
        R.lay(st, .5, .45, form=.6, floor=.6)
        R.line(P([(-1.4, -15.6), (1.4, -16.0)]), .2 * lw)
    hem = [(5.6, -13.0), (4.2, -14.2), (2.9, -13.1), (1.4, -14.6), (0, -13.4), (-1.5, -14.4), (-2.8, -13.0), (-4.3, -14.1), (-5.6, -12.9)]
    skirt = R.polygon(P([(-1.6, .3), (1.6, .3), (3.4, -5.5), *hem, (-3.4, -5.5)]))
    torso = R.stroke(P([(0, .2), (0, 6.4)]), [1.6 * s, 1.25 * s])
    arms = R.stroke(P([(-6.6, 1.6), (-3.4, 3.9), (0, 5.4), (3.4, 3.9), (6.6, 1.6)]), [.7 * s, .9 * s, 1.0 * s, .9 * s, .7 * s])
    hc = P([(0, 9.7)])[0]
    head = 2.2 * s - np.hypot((R.X - hc[0]) * c + (R.Y - hc[1]) * sn, ((R.Y - hc[1]) * c - (R.X - hc[0]) * sn) * 2.2 / 3.1)
    body = smax(smax(skirt, torso, .5 * s), arms, .45 * s)
    body = smax(body, head.astype(F32), .4 * s)
    R.lay(body, .9, .82, form=1.0 * s, floor=.5)
    # straw down the skirt, converging at the waist; each strand bends on its own
    for k, h in enumerate(hem[::-1]):
        if k in (0, len(hem) - 1):
            continue
        bend = rng.uniform(-.5, .5)
        R.line(P([(h[0] * .1, -.7), (h[0] * .5 + bend, -6.5), (h[0] * .92, h[1] + .9)]), .13 * lw)
    # bulb head: straw lines from the crown to the neck
    for k in (-1.4, -.5, .5, 1.4):
        R.line(P([(k * .25, 12.4), (k * 1.25, 9.8), (k * .45, 7.2)]), .12 * lw)
    # a spray of ears above the head
    for k, ang in enumerate(np.linspace(-.75, .75, 6) + rng.uniform(-.12, .12, 6)):
        L = 4.2 + 1.3 * np.cos(ang * 2) + rng.uniform(-.6, .6)
        tip = (L * np.sin(ang), 12.2 + L * np.cos(ang))
        mid = (.55 * tip[0] + .2 * np.sign(ang), 12.2 + .55 * (tip[1] - 12.2))
        d = R.stroke(P([(0, 12.2), mid, tip]), [.5 * s, .42 * s, .16 * s])
        R.lay(d, .76, .74, form=.3, floor=.7)
    # plait marks on the limp arms, tassels hanging from the hands
    for side in (-1, 1):
        for j in range(3):
            x = side * (1.7 + 1.6 * j); y = float(np.interp(abs(x), [0, 3.4, 6.6], [5.4, 3.9, 1.6]))
            R.line(P([(x - side * .4, y - .55), (x + side * .25, y + .65)]), .12 * lw)
        for a in (-.45, 0, .45):
            tip = (side * 6.6 + side * 2.0 * np.sin(.6 + a), 1.6 - 2.3 * np.cos(.6 + a))
            d = R.stroke(P([(side * 6.3, 1.8), tip]), [.5 * s, .17 * s])
            R.lay(d, .72, .7, form=.3, floor=.7)
    for y in (0, 6.6):
        R.line(P([(-1.9, y), (1.9, y)]), .26 * lw)
    # an ember glint caught at the heart
    hx = P([(0, 2.8)])[0]
    R.ember = np.maximum(R.ember, (ss(-.1, .5, R.disc(hx, .7 * lw)) * .9).astype(F32))
    return body


def wheat(R, base, tip, s=1.0, seed=11):
    """A wheat stalk with one ear: a curved stem and an ear of overlapping grain shapes."""
    base = np.asarray(base, float); tip = np.asarray(tip, float)
    axis = tip - base; L = np.linalg.norm(axis); e = axis / L; n = np.array([-e[1], e[0]])
    mid = base + axis * .5 + n * L * .06
    path = smooth_path([base, mid, tip], step=.5)
    d = R.stroke(path, .45 * s)
    R.lay(d, .55, .55, form=.3, floor=.7)
    for k in range(6):
        c = tip + e * (k * 1.7 * s)
        for side in (-1, 1):
            g = R.stroke([c, c + e * 2.0 * s + n * side * 1.0 * s], [.75 * s, .35 * s])
            R.lay(g, .78, .78, form=.5, floor=.55)
    awn = tip + e * 12.0 * s
    R.line([tip + e * 9.5 * s, awn], .12 * s)


def ground(R, y_of_u, seed=13):
    """A low raised field line along the bottom of a panel: rolling, with soft furrow shading (no tick marks)."""
    top = y_of_u(R.X)
    d = (top - R.Y).astype(F32)
    cover = ss(-.2, .5, d)
    tex = fbm(np.stack([R.X * .25, R.Y * .9, 0 * R.X + seed], -1), 3, seed=seed)
    R.height = np.maximum(R.height, (cover * (.34 + .16 * tex)).astype(F32))
    R.polish = np.maximum(R.polish, (cover * (.35 + .2 * tex)).astype(F32))


def bead_border(R, outline, inset=1.5, half=.55):
    loop = S.offset(S.ccw(np.asarray(outline, float)), -inset)
    d = R.stroke(np.vstack([loop, loop[:1]]), half)
    cover = ss(-.1, .3, d)
    R.border = np.maximum(R.border, cover.astype(F32))
    for name in ('height', 'polish', 'cut', 'ember', 'hollow'):
        arr = getattr(R, name)
        setattr(R, name, (arr * (1 - cover)).astype(F32))
    # keep the ornament clear of the border by a hairline gap
    inner = R.polygon(loop)
    keep = ss(.6, 1.2, inner)
    for name in ('height', 'polish', 'cut', 'ember', 'hollow'):
        setattr(R, name, (getattr(R, name) * keep).astype(F32))


# panel frames: (z0, y0, w, h) in model mm; outlines in panel coordinates
LEFT = (-82.0, 20.0, 296.0, 40.0)
RIGHT = (-82.0, 20.0, 296.0, 40.0)
MAGP = (M.MAG_Z - M.MAG_HD, -118.0, 2 * M.MAG_HD, 104.0)


def _outline(poly_zy, frame):
    z0, y0, _, _ = frame
    return [(z - z0, y - y0) for z, y in poly_zy]


@lru_cache(maxsize=None)
def panel(key):
    if key == 'left':
        R = Relief(LEFT[2], LEFT[3])
        ground(R, lambda u: 3.2 + 1.6 * np.sin(u * .045 + .5) + .8 * np.sin(u * .13))
        cx = 148
        smoke(R, [(cx - 13, 11), (cx - 20, 21), (cx - 32, 30), (cx - 48, 34), (cx - 62, 31.5), (cx - 61, 27), (cx - 55, 27.8)], 2.0, seed=2)
        smoke(R, [(cx + 13, 11), (cx + 21, 21), (cx + 36, 29), (cx + 54, 33.5), (cx + 72, 32.5), (cx + 79, 28.5), (cx + 74, 26.2)], 1.8, seed=4)
        flames(R, (cx, 3.0), 32, 14, seed=21)
        wicker_man(R, (cx, 3.0), s=.92, seed=5)
        for at, sc, tilt, seed in (((40, 21.0), .95, -4, 1), ((96, 19.5), .85, 6, 2), ((202, 20.0), .88, -7, 3), ((256, 21.0), .95, 3, 4)):
            corn_doll(R, at, s=sc, seed=seed, tilt=tilt)
        for b, t in (((14, 3), (10, 22)), ((68, 4), (72, 20)), ((230, 4), (226, 21)), ((284, 3), (288, 20))):
            wheat(R, b, t, s=.9)
        bead_border(R, _outline(M.PANEL_L, LEFT))
    elif key == 'right':
        R = Relief(RIGHT[2], RIGHT[3])
        ground(R, lambda u: 3.0 + 1.4 * np.sin(u * .05 + 2.0) + .7 * np.sin(u * .15 + 1))
        cx = 96
        smoke(R, [(cx - 13, 11), (cx - 21, 22), (cx - 35, 31), (cx - 52, 34), (cx - 66, 31), (cx - 64, 26.5), (cx - 58, 27.5)], 1.9, seed=6)
        smoke(R, [(cx + 13, 11), (cx + 21, 22), (cx + 35, 30), (cx + 52, 34), (cx + 66, 33), (cx + 71, 29), (cx + 66, 26.5)], 1.8, seed=8)
        corn_doll(R, (158, 19.5), s=.82, seed=11, tilt=8)
        flames(R, (cx, 3.0), 32, 14, seed=31)
        wicker_man(R, (cx, 3.0), s=.92, seed=9)
        corn_doll(R, (34, 21.0), s=.95, seed=5, tilt=5)
        corn_doll(R, (236, 10.5), s=.62, seed=6, stake=False, tilt=-84)     # a doll fallen in the stubble
        corn_doll(R, (276, 11.6), s=.5, seed=7, tilt=-5)
        for b, t in (((60, 4), (58, 21)), ((8, 3), (12, 19)), ((196, 3), (192, 15)), ((206, 3), (210, 14)), ((292, 3), (290, 14))):
            wheat(R, b, t, s=.8)
        bead_border(R, _outline(M.PANEL_R, RIGHT))
    else:  # magazine flank: one large corn doll in the stubble, flames at its feet
        R = Relief(MAGP[2], MAGP[3])
        ground(R, lambda u: 6.0 + 2.0 * np.sin(u * .09 + .4))
        flames(R, (42, 5.0), 40, 14, seed=41)
        corn_doll(R, (42, 48.0), s=2.8, stake=False, seed=9, tilt=-3)
        for b, t in (((8, 5), (6, 40)), ((76, 5), (78, 42))):
            wheat(R, b, t, s=1.1)
        outline = [(1.5, 1.5), (MAGP[2] - 1.5, 1.5), (MAGP[2] - 1.5, MAGP[3] - 1.5), (1.5, MAGP[3] - 1.5)]
        bead_border(R, S.fillet_loop(np.array(outline), 5, seg=1), inset=1.0)
    R.hollow = np.maximum(R.hollow, 0)
    return R


def relieve(ctx, a, gloss, depth, frame, key, u, v, face):
    if not np.any(face > .05):
        return a, gloss, depth
    R = panel(key)
    z0, y0, _, _ = frame
    uu, vv = u - z0, v - y0
    smp = lambda L: R.cv.sample(uu, vv, L) * face  # noqa: E731
    ht, shine, cut, ember, hollow, rim = (smp(L) for L in (R.height, R.polish, R.cut, R.ember, R.hollow, R.border))
    inside = smp(np.ones_like(R.height))
    grit = value(ctx.P * .9, seed=321)
    patches = fbm(ctx.P * .22, 3, seed=115)
    tarnish = ss(.45, .78, .6 * patches + .15 * (grit - .5) + .25 * fbm(ctx.P * .06, 2, seed=116))
    body = ss(.05, .4, ht)
    shoulder = ss(.08, .4, ht) * (1 - ss(.55, .9, ht))
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.22 + .7 * shine - .35 * tarnish, 0, 1))
    stipple = (.55 + .3 * grit + .3 * patches)
    a = mix(a, SHADOW * stipple[..., None], .92 * inside)
    a = mix(a, rubbed, body)
    a = mix(a, BRIGHT, .35 * shoulder * (1 - tarnish))
    a = mix(a, mix(BRASS, BRASS_DARK, .6 * tarnish), .9 * rim)
    a = mix(a, SOOT, .8 * cut + .85 * hollow)
    hot = np.clip(ember, 0, 1)
    a = mix(a, mix(EMBER_DARK, mix(EMBER, EMBER_CORE, ss(.75, 1, hot)), ss(.2, .7, hot)), .95 * ss(.05, .5, hot))
    gloss = mix_s(gloss, .24 + .34 * shine - .14 * tarnish, inside)
    gloss = mix_s(gloss, .55, .9 * rim)
    gloss = mix_s(gloss, .62, ss(.2, .6, hot))
    depth = depth + .62 * ht + .22 * rim - .14 * inside * (1 - body) * ss(.55, .85, grit) - .16 * cut - .18 * hollow
    return a, gloss, depth


# ============================================================================================ base finishes
def base(ctx, tone, seed, wear=1.0):
    """Blackened steel, scorched: soot blooms and runs, brown scorch, pitting and rust in the creases, a hand-rubbed
    satin where hands work it, and edges rubbed through to grey steel as one continuous line."""
    p = ctx.P
    grime = fbm(p * .04, 3, seed=seed)
    oil = fbm(p * .016, 3, seed=seed + 3)
    grain = value(p * (.74, .81, .58), seed + 9)
    cvx = gaussian_filter(ctx.cvx, 1.05 * ctx.ss)
    edges = ss(.016, .06, cvx) * ss(.35, .6, fbm(p * .03, 2, seed=seed + 40))
    cavity = 1 - ss(.47, .92, ctx.ao)
    corrosion = ss(.56, .8, grime) * (.2 + .6 * cavity + .25 * edges)
    soot = ss(.38, .7, fbm(p * .025, 3, seed=seed + 20)) * (.55 + .45 * cavity)
    pits = ss(.62, .8, value(p * 1.1, seed + 50)) * ss(.45, .7, grime)
    mott = fbm(p * .09, 3, seed=seed + 23)
    a = mix(tone, SCORCH, .5 * (1 - oil))
    a = mix(a, srgb('#33291f'), .5 * ss(.48, .78, fbm(p * .03, 3, seed=seed + 21)))       # brown scorch bloom
    a = mix(a, srgb('#2c2d2f'), .35 * ss(.5, .75, mott))                                    # grey ash dusting
    a = mix(a, SHADOW, .45 * cavity)
    a = mix(a, SOOT, .7 * soot)
    streak = ss(.5, .82, fbm(p * (.012, .09, .012), 3, seed=seed + 22))                    # soot run down the flanks
    a = mix(a, SOOT, .45 * streak)
    a = mix(a, RUST, .6 * corrosion)
    a = mix(a, SOOT, .7 * pits)
    a = mix(a, BRIGHT, .42 * edges * (.35 + .65 * oil) * wear)
    a = a * (.8 + .28 * oil + .12 * grain)[..., None]
    gloss = .2 + .16 * oil * (1 - soot) + .18 * edges * wear - .12 * soot - .1 * cavity - .08 * streak - .1 * pits
    depth = .012 * (grain - .5) - .06 * corrosion - .08 * pits
    z = p[..., 2]
    # heat colour: ember orange at the gas block and the muzzle, a blue-purple temper fringe outside it
    wob = fbm(p * .05, 3, seed=seed + 30)
    patch = fbm(p * .11, 3, seed=seed + 31)
    heat = np.maximum(np.exp(-((z - 498) / 30) ** 2), np.exp(-((z - 738) / 26) ** 2)) * (.45 + .75 * wob) * (.55 + .6 * patch)
    heat = np.clip(heat, 0, 1)
    a = mix(a, HEAT_BLUE, .4 * ss(.2, .4, heat) * (1 - ss(.45, .62, heat)))
    a = mix(a, mix(HEAT, HEAT_HOT, ss(.8, 1.0, heat)), .62 * ss(.45, .85, heat))
    a = mix(a, SOOT, .5 * ss(.5, .75, fbm(p * .08, 3, seed=seed + 32)) * ss(.2, .5, heat))
    gloss = gloss + .04 * ss(.45, .8, heat)
    return a, gloss, depth


# ---- wood: carved wicker weave
def weave(s, t, pitch, seed=3):
    """Plain weave: strands along s and along t, each going over then under. Returns height (0..1), gap (0..1) and
    a per-strand random tone (0..1)."""
    fs, ft = s / pitch, t / pitch
    i, j = np.floor(fs), np.floor(ft)
    us, ut = fs - i, ft - j
    prof_t = np.sqrt(np.clip(1 - (2 * ut - 1) ** 2 / .86, 0, 1))       # across a warp strand (warp runs along s)
    prof_s = np.sqrt(np.clip(1 - (2 * us - 1) ** 2 / .86, 0, 1))       # across a weft strand
    hw = prof_t * (.62 + .38 * np.sin(np.pi * (fs + j)))
    hf = prof_s * (.62 + .38 * np.sin(np.pi * (ft + i + 1)))
    h = np.maximum(hw, hf)
    warp = hw >= hf
    gap = 1 - ss(.05, .35, h)
    rnd = np.where(warp, np.sin(j * 12.9898 + seed) * 43758.5453, np.sin(i * 78.233 + seed * 3) * 43758.5453)
    tone = rnd - np.floor(rnd)
    along = np.where(warp, fs, ft)
    return h, gap, tone, along, warp


def wood_coords(ctx):
    """(s along the part, t around it) in mm for the weave, from the part's own axis."""
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    name = ctx.chart.name
    if name.startswith('grip'):
        zc = (M.grip_back(y) + M.grip_front(y)) / 2
        th = np.arctan2(z - zc, x)
        return y, th * 18.0
    if name.startswith('stock'):
        yc = (M.stock_top(z) + M.stock_bot(z)) / 2
        r = (M.stock_top(z) - M.stock_bot(z)) / 2
        th = np.arctan2((y - yc) / np.maximum(r, 1), x / M.stock_hw(z))
        return z, th * (r + M.stock_hw(z)) * .5
    yc = (M.HG_Y[0] + M.HG_Y[1]) / 2
    th = np.arctan2((y - yc) / 27.0, x / 23.0)
    return z, th * 25.0


def wood(ctx):
    p = ctx.P
    s, t = wood_coords(ctx)
    h, gap, tone, along, warp = weave(s, t, 5.2, seed=7)
    grain = fbm(np.stack([along * 2.5, tone * 9.0, p[..., 0] * .02], -1), 3, seed=55)
    oil = fbm(p * .02, 3, seed=71)
    stain = ss(.45, .75, fbm(p * .045, 3, seed=72))
    a = mix(WOOD, WOOD_DEEP, .35 + .3 * tone + .25 * (grain - .5))
    a = mix(a, WOOD_LIT, .22 * ss(.55, .95, h) * (.5 + .5 * oil))          # rubbed crowns of the strands
    a = mix(a, WOOD_DEEP * .45, .85 * gap)
    a = mix(a, WOOD_DEEP * .6, .35 * stain)                                 # oil stains
    gloss = .3 + .16 * oil + .12 * h - .18 * gap + .1 * stain
    depth = .55 * h - .35 * gap + .04 * (grain - .5)
    # a plain rolled margin at the ends of the handguard and stock so the weave reads as carved into the wood
    z = p[..., 2]; name = ctx.chart.name
    if name.startswith('hg') or name.startswith('stock'):
        z0, z1 = (M.HG_Z if name.startswith('hg') else M.STOCK_Z)
        margin = ss(4.0, 8.0, np.minimum(z - z0, z1 - z))
        a = mix(mix(WOOD, WOOD_DEEP, .5), a, margin)
        depth = depth * margin
        gloss = mix_s(.34, gloss, margin)
    # embers in the weave, near the straw bands
    zz = p[..., 2]
    nearest = np.min([np.abs(zz - (za + zb) / 2) - (zb - za) / 2 for za, zb in M.BANDS_HG + M.BANDS_STOCK], axis=0)
    near = 1 - ss(4.0, 16.0, nearest)
    emb = embers(ctx, s, t, 5.2, .07) * near
    a = mix(a, mix(EMBER_DARK, mix(EMBER, EMBER_CORE, ss(.7, 1, emb)), ss(.15, .6, emb)), ss(.05, .5, emb))
    gloss = mix_s(gloss, .6, ss(.2, .6, emb))
    return a, gloss, depth


def embers(ctx, s, t, pitch, rate, seed=91):
    """Small glowing coals lodged in the gaps of a weave: one per chosen cell, at the cell corner."""
    i, j = np.floor(s / pitch + .5), np.floor(t / pitch + .5)
    rnd = np.sin(i * 12.9898 + j * 78.233 + seed) * 43758.5453
    rnd = rnd - np.floor(rnd)
    pick = rnd < rate
    du, dv = s / pitch + .5 - i - .5, t / pitch + .5 - j - .5
    r = np.hypot(du, dv) * pitch
    size = 1.0 + .5 * (rnd / max(rate, 1e-6))
    return (pick * (1 - ss(size * .55, size, r))).astype(F32)


def straw(ctx):
    """Woven straw wrap: a herringbone plait of pale strands, sooted, with glowing embers caught in it."""
    p = ctx.P
    name = ctx.chart.name
    z = p[..., 2]
    if name.startswith('hband'):
        za, zb = next(b for b in M.BANDS_HG if b[0] - 1 <= np.median(z) <= b[1] + 1)
        _, t = wood_coords(type('c', (), dict(P=p, chart=type('n', (), dict(name='hg'))()))())
    else:
        za, zb = next(b for b in M.BANDS_STOCK if b[0] - 1 <= np.median(z) <= b[1] + 1)
        _, t = wood_coords(type('c', (), dict(P=p, chart=type('n', (), dict(name='stock'))()))())
    mid = (za + zb) / 2
    s = z - mid
    pitch = 3.6
    k = np.abs(s)
    strand = (t + np.sign(s) * k * 1.1) / pitch          # chevrons meeting at the band's centre line
    f = strand - np.floor(strand)
    prof = np.sqrt(np.clip(1 - (2 * f - 1) ** 2 / .9, 0, 1))
    tone = np.sin(np.floor(strand) * 12.9898 + np.sign(s) * 7) * 43758.5453; tone = tone - np.floor(tone)
    fibre = value(np.stack([strand * 3, k * .3, p[..., 0] * .1], -1), seed=5)
    soot = ss(.35, .7, fbm(p * .05, 3, seed=33)) * .8 + .3 * (1 - ctx.ao) + .15
    a = mix(STRAW_DARK, STRAW, .45 + .45 * prof + .15 * (tone - .5) + .1 * (fibre - .5))
    a = mix(a, STRAW_SOOT, .75 * soot)
    a = mix(a, STRAW_SOOT * .5, .8 * (1 - ss(.05, .35, prof)))
    centre = 1 - ss(.0, .7, k)
    a = mix(a, STRAW_SOOT * .6, .6 * centre)
    gloss = .22 + .14 * prof - .1 * soot
    depth = .35 * prof - .2 * centre
    emb = embers(ctx, z - za + 1.8, t, 3.6, .05, seed=17)
    a = mix(a, mix(EMBER_DARK, mix(EMBER, EMBER_CORE, ss(.7, 1, emb)), ss(.15, .6, emb)), ss(.05, .5, emb))
    gloss = mix_s(gloss, .6, ss(.2, .6, emb))
    return a, gloss, depth


# ============================================================================================ dispatch
def paint(ctx):
    m = ctx.chart.material
    n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    if m in ('wood', 'wood_end'):
        if m == 'wood':
            a, gloss, depth = wood(ctx)
        else:
            rings = fbm(np.stack([np.hypot(x, y - 20) * .6, z * .0, x * .05], -1), 3, seed=4)
            a = mix(WOOD_DEEP, WOOD, .4 + .4 * rings); gloss = .3 + 0 * x; depth = 0 * x
    elif m == 'straw':
        a, gloss, depth = straw(ctx)
    elif m in ('cavity', 'rec_in'):
        a = np.broadcast_to(SOOT * (.7 if m == 'cavity' else 1.1), ctx.P.shape).astype(F32).copy()
        gloss = .2 + 0 * x; depth = 0 * x
    else:
        tone = {'rec': BLACK, 'panel': BLACK, 'steel': srgb('#1c1c1b'), 'barrel': srgb('#191918'), 'magazine': srgb('#1e1e1d'),
                'magbase': srgb('#232220'), 'follower': srgb('#2b2a28'), 'carrier': srgb('#56544e'), 'carrier_dark': srgb('#2a2926'),
                'handle': BRASS, 'brass': BRASS, 'copper': srgb('#8c5236')}.get(m, BLACK)
        a, gloss, depth = base(ctx, tone, 269, wear=1.0 if m not in ('carrier', 'carrier_dark') else .4)
        flank = ss(.78, .98, np.abs(n[..., 0]))
        if m in ('brass', 'handle', 'copper'):
            stain = fbm(ctx.P * .06, 3, seed=9)
            oil = fbm(ctx.P * .02, 3, seed=10)
            col = BRASS if m != 'copper' else srgb('#8c5236')
            a = mix(mix(BRASS_DARK, col, .35 + .5 * oil), SOOT, .45 * ss(.45, .8, stain) * (1 - ss(.02, .06, ctx.cvx)))
            gloss = .48 - .2 * ss(.45, .8, stain) + .1 * ss(.02, .06, ctx.cvx)
        elif m == 'panel':
            side = 'left' if x.mean() < 0 else 'right'
            a, gloss, depth = relieve(ctx, a, gloss, depth, LEFT if side == 'left' else RIGHT, side, z, y, flank)
        elif m == 'magazine':
            # the panel only below the well: the magazine top is hidden in the receiver
            a, gloss, depth = relieve(ctx, a, gloss, depth, MAGP, 'mag', z, y, flank * ss(-10, -12, y))
    return dict(albedo=np.clip(a, 0, 1).astype(F32), smooth=np.clip(gloss, .06, .85).astype(F32),
                height=(np.asarray(depth) * .001).astype(F32), metallic=metallic(ctx.chart))


def preview(out):
    from pathlib import Path
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for key in ('left', 'right', 'mag'):
        R = panel(key)
        img = np.empty((*R.height.shape, 3), F32); img[:] = (.08, .08, .08)
        img = mix(img, np.array([.8, .76, .66], F32), ss(.04, .5, R.height))
        img = img * (.6 + .4 * R.polish)[..., None]
        img = mix(img, np.array([.6, .48, .25], F32), R.border)
        img = mix(img, np.array([.03, .03, .03], F32), np.clip(R.cut * .8 + R.hollow * .9, 0, 1))
        img = mix(img, np.array([1, .42, .07], F32), ss(.05, .5, R.ember))
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(out / f'panel-{key}.png')
        print(out / f'panel-{key}.png')


if __name__ == '__main__':
    import sys
    preview(sys.argv[1])
