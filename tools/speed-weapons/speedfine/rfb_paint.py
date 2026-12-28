"""LAMPREY: coiled lampreys in raised, rubbed-bright relief on wet bottle-green-black metal, a bone-pale grip.

The relief is drawn once per flank on millimetre canvases in model (z, y) and sampled by every chart that faces
that flank, so the bodies wind across panel borders from the muzzle end to the butt.
"""

from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import rfb_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot)
                  for slot in (M.BODY, M.MAG, M.BOLT))

WET = srgb('#0c1411')
WET_GREEN = srgb('#132a20')
SHADOW = srgb('#080c0b')
SILT = srgb('#605d50')
SILT_PALE = srgb('#8a8676')
OIL_VIOLET = srgb('#2a2335')
EDGE = srgb('#4a564f')
RELIEF_DARK = srgb('#34433c')
RELIEF_BRIGHT = srgb('#c3c6b4')
TARNISH = srgb('#243a31')
BORDER = srgb('#8c7a52')
VERDIGRIS = srgb('#4f7a6a')
GILL = srgb('#8fd3c4')
THROAT = srgb('#040606')
TOOTH = srgb('#ddd5bc')
BONE = srgb('#b9ad8b')
BONE_DEEP = srgb('#7d6f52')
BONE_PALE = srgb('#e6dfca')
BONE_DIRT = srgb('#4e4737')
STEEL = srgb('#6f736f')
PARK = srgb('#202426')
BRONZE = srgb('#8e7546')
RUBBER = srgb('#191a1a')


def metallic(chart):
    return {'bronze': .62, 'steel': .45, 'knob': .5, 'barrel': .3, 'rail': .25}.get(chart.material, 0.)


def mixs(a, b, t):
    return a + (b - a) * t


def smooth_path(points, closed=False, length=.7):
    points = np.asarray(points, float)
    if closed:
        points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1]/length)), endpoint=not closed))


# ----------------------------------------------------------------------------------------------- canvases
FIELDS = ('height', 'polish', 'body', 'cut', 'gill', 'teeth', 'dark', 'border', 'channel')


class Field(E.Canvas):
    def __init__(self, origin, size, ppm=6.5):
        super().__init__(*size, ppm=ppm)
        self.origin = np.asarray(origin, float)
        for name in FIELDS:
            setattr(self, name, np.zeros_like(self.panel))

    def window(self, pts, margin):
        return self._window(np.asarray(pts, float) - self.origin, margin)

    def local(self, pts):
        return np.asarray(pts, float) - self.origin


def add_panels(cv, outlines, rim=2.1):
    for outline in outlines:
        filled = E.polygon_mask(cv, cv.local(outline))
        inset = distance_transform_edt(filled) / cv.ppm
        outer = distance_transform_edt(~filled) / cv.ppm
        cv.panel = np.maximum(cv.panel, ss(-.25, .4, inset - outer))
        cv.border = np.maximum(cv.border, ss(.05, .6, inset)*(1-ss(rim-.45, rim+.15, inset)))
        cv.channel = np.maximum(cv.channel, ss(rim+.35, rim+.9, inset)*(1-ss(rim+1.3, rim+2.0, inset)))


def lamprey(cv, anchors, w, radius, seed, tilt=0.):
    """One lamprey: oral disc facing out at anchors[0], a rounded body winding to a finned tail."""
    rng = np.random.default_rng(seed)
    path = smooth_path(anchors)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    total = s[-1]
    t = s / total
    widths = w * (.86 + .14*ss(0, radius*1.4/total, t)) * (1 - .82*ss(.5, .985, t))
    widths *= 1 + .05*np.sin(s/23. + seed)
    fin = ss(.88, .94, t) * (1 - ss(.975, 1., t))
    widths = np.maximum(widths + .9*w*.32*fin, .35)
    local = cv.local(path)
    win = cv._window(local, w + radius + 2)
    if win is None:
        return
    x0, y0, x1, y1 = win
    region = np.s_[y0:y1, x0:x1]
    full, center = tube(cv, local, widths, win)
    rel = np.clip(-center / np.maximum(full - center, 1e-3), 0, 1)
    profile = np.sqrt(np.clip(1 - rel*rel, 0, 1))
    cover = ss(-.12, .38, full)
    sep = ss(-.85, -.05, full) * (1 - cover)
    for name in ('height', 'polish'):
        getattr(cv, name)[region] *= 1 - .75*sep
    cv.body[region] *= 1 - .8*sep
    cv.dark[region] = np.maximum(cv.dark[region], .55*sep)
    height = .30 + .66*profile
    polish = .30 + .62*profile**2
    cv.height[region] = mixs(cv.height[region], height, cover)
    cv.polish[region] = mixs(cv.polish[region], polish, cover)
    cv.body[region] = np.maximum(cv.body[region], cover)
    for name in ('cut', 'gill', 'teeth', 'dark'):
        getattr(cv, name)[region] *= 1 - cover

    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    normal = np.column_stack((-tangent[:, 1], tangent[:, 0]))
    # Lateral line along the upper flank of the body.
    lo, hi = np.searchsorted(t, (.10, .62))
    lat = path[lo:hi] + normal[lo:hi] * (widths[lo:hi, None] * .38)
    line(cv, cv.local(lat), .26, 'cut')
    # Seven gill pores behind the disc, irregular in size and spacing.
    at = radius * 1.05 + w * .55
    for k in range(7):
        at += w * rng.uniform(.40, .52)
        i = np.searchsorted(s, at)
        if i >= len(path):
            break
        p = path[i] + normal[i] * widths[i] * (.10 + .10*np.sin(1.9*k) + rng.uniform(-.05, .05))
        r = w * rng.uniform(.11, .15)
        pore = cv.local([p, p + tangent[i] * .05])
        line(cv, pore, r * .55, 'cut')
        line(cv, pore, r * 1.0, 'gill')

    # The oral disc, turned toward the viewer and set a little ahead of the neck.
    d0 = tangent[0]
    c = path[0] - d0 * radius * .28
    e_major = np.array([-d0[1], d0[0]])
    phi = np.radians(tilt)
    e_minor = d0 * np.cos(phi) + e_major * np.sin(phi)
    e_major = np.array([-e_minor[1], e_minor[0]])
    win = cv.window([c - radius*1.3, c + radius*1.3], 1)
    if win is None:
        return
    x0, y0, x1, y1 = win
    region = np.s_[y0:y1, x0:x1]
    X, Y = np.meshgrid(cv.xs[x0:x1], cv.ys[y0:y1])
    q = np.stack((X, Y), -1) - cv.local([c])[0]
    a = q @ e_minor / (.80 * radius)
    b = q @ e_major / radius
    rho = np.hypot(a, b)
    theta = np.arctan2(b, a)
    ph = rng.uniform(0, 6.3, 6)
    edge = (1 + .045*np.sin(3*theta + ph[0]) + .03*np.sin(7*theta + ph[1]) + .028*np.sin(11*theta + ph[2])
            + .022*np.sin(17*theta + ph[3] + np.sin(2*theta)) + .018*np.sin(26*theta + ph[4] + 2*np.sin(3*theta + ph[5])))
    disc = ss(edge + .03, edge - .05, rho)
    lip = ss(.62, .80, rho) * (1 - ss(edge - .16, edge - .02, rho))
    throat = 1 - ss(.12, .34, rho)
    funnel = .12 + .40 * ss(.16, .72, rho)
    dh = mixs(funnel, .92 + .06*np.cos(rho*9), lip)
    dp = mixs(.18 + .3*ss(.3, .7, rho), .86, lip)
    sep = ss(edge + .22, edge + .02, rho) * (1 - disc)
    cv.height[region] *= 1 - .7*sep
    cv.dark[region] = np.maximum(cv.dark[region], .5*sep)
    cv.height[region] = mixs(cv.height[region], dh, disc)
    cv.polish[region] = mixs(cv.polish[region], dp, disc)
    cv.body[region] = np.maximum(cv.body[region], disc)
    cv.dark[region] = mixs(cv.dark[region], np.maximum(throat, .55*(1 - lip)*(1 - ss(.55, .75, rho))), disc)
    cv.cut[region] *= 1 - disc
    cv.gill[region] *= 1 - disc

    def at_polar(r, th):
        return (c + e_minor * (np.cos(th) * r * .80 * radius) + e_major * (np.sin(th) * r * radius))

    teeth = np.zeros_like(rho)
    rings = ((rng.integers(13, 17), (.54, .63), (.13, .19), .085), (rng.integers(7, 10), (.33, .41), (.10, .15), .11))
    if radius < 7:  # small discs: a few large teeth, so they never alias into glyphs
        rings = ((rng.integers(7, 9), (.52, .60), (.20, .26), .14),)
    for count, (r0, r1), (l0, l1), base in rings:
        offset = rng.uniform(0, 6.3)
        for k in range(count):
            if rng.random() < .13:
                continue
            th = offset + 2*np.pi*(k + rng.uniform(-.28, .28))/count
            rr = rng.uniform(r0, r1)
            length = rng.uniform(l0, l1)
            hook = rng.choice((-1, 1)) * rng.uniform(.10, .26)
            pts = np.array([at_polar(rr + .02, th), at_polar(rr - .55*length, th + .25*hook),
                            at_polar(rr - length, th + hook)])
            half = radius * base * rng.uniform(.8, 1.2)
            wid = np.array([half, half*.62, half*.18], np.float32)
            tw = cv._dist(cv.local(pts), wid, win)
            teeth = np.maximum(teeth, ss(-.05, .25, tw) * (.75 + .25*ss(0, half, tw)))
    teeth *= disc
    cv.teeth[region] = np.maximum(cv.teeth[region], teeth)
    cv.height[region] = mixs(cv.height[region], .70 + .2*teeth, teeth)
    cv.polish[region] = mixs(cv.polish[region], .92, teeth)
    cv.dark[region] *= 1 - teeth


def tube(cv, local, widths, win, spacing=.12):
    """(width - distance, -distance) to a variable-width centreline, from the nearest densely resampled point."""
    seg = np.linalg.norm(np.diff(local, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    fine = np.linspace(0, s[-1], max(2, int(s[-1]/spacing)))
    pts = np.column_stack([np.interp(fine, s, local[:, k]) for k in (0, 1)])
    wid = np.interp(fine, s, widths)
    x0, y0, x1, y1 = win
    X, Y = np.meshgrid(cv.xs[x0:x1], cv.ys[y0:y1])
    d, i = cKDTree(pts).query(np.column_stack((X.ravel(), Y.ravel())), distance_upper_bound=wid.max()+3)
    far = ~np.isfinite(d)
    d[far] = 1e3
    i[far] = 0
    d = d.reshape(X.shape).astype(np.float32)
    return wid[i].reshape(X.shape).astype(np.float32) - d, -d


def line(cv, pts, half_width, layer):
    pts = np.asarray(pts, float)
    win = cv._window(pts, half_width + .3)
    if win is None:
        return
    full, _ = tube(cv, pts, np.full(len(pts), half_width), win, spacing=.08)
    target = getattr(cv, layer)[win[1]:win[3], win[0]:win[2]]
    np.maximum(target, np.clip(full * cv.ppm / 1.2 + .5, 0, 1), out=target)


def wavy(z0, z1, y, amp, period, phase, step=16):
    z = np.arange(z0, z1 + 1e-6, step if z1 > z0 else -step)
    return list(zip(z, y + amp*np.sin(z/period + phase)))


def warp(anchors, side):
    """The left flank reuses the right flank's layout, shifted so the two sides are not mirror copies."""
    if side > 0:
        return anchors
    return [(z + 6*np.sin(y/19.), y + 4.5*np.sin(z/43. + 1.1)) for z, y in anchors]


STOCK = [(-450, -50), (-372, -56), (-332, -50), (-306, -28), (-306, 56), (-450, 56)]
MID_R = [(-296, 18), (-152, 18), (-136, 2), (112, 2), (112, 40), (-16, 40), (-16, 58), (-296, 58)]
MID_L = [(-296, 18), (-152, 18), (-136, 2), (112, 2), (112, 58), (-296, 58)]
WELL = [(-274, -34), (-164, -34), (-164, 9), (-274, 9)]
COVER = [(-440, 69), (116, 69), (116, 82), (-440, 82)]
HANDGUARD = [(136, 7), (346, 7), (346, 65), (136, 65)]
MAG = [(-262, -166), (-176, -166), (-176, -46), (-262, -46)]
TOP = [(-436, -19), (-56, -19), (-56, 19), (-436, 19)]

LONG = [(322, 36), (300, 47), (276, 31), (250, 20), (222, 29), (200, 47), (176, 53), (154, 40), (138, 24),
        (120, 14), (96, 11), (70, 20), (44, 30), (20, 23), (-4, 12), (-32, 13), (-62, 28), (-92, 45),
        (-124, 45), (-152, 33), (-182, 29), (-214, 41), (-248, 45), (-278, 34), (-304, 22), (-332, 6),
        (-358, -16), (-388, -36), (-420, -38), (-438, -12), (-430, 20), (-408, 32), (-386, 22)]
NEST = [(-327, 30), (-338, 12), (-344, -14), (-362, -36), (-394, -46), (-426, -46), (-442, -22),
        (-444, 12), (-430, 44), (-398, 50), (-368, 42), (-356, 22), (-372, 4), (-398, 6)]
DRIFT = [(-268, 44), (-244, 33), (-214, 25), (-186, 38), (-160, 50), (-128, 52), (-100, 35), (-72, 19),
         (-44, 9), (-16, 18), (12, 34), (40, 22), (66, 8), (92, 12), (112, 26), (134, 44), (158, 57),
         (186, 56), (210, 40), (236, 44), (262, 58), (292, 58), (318, 60), (338, 50), (342, 32), (334, 18)]
WELL_COIL = [(-192, -12), (-210, -25), (-238, -27), (-262, -15), (-264, 2), (-244, 5), (-222, -6),
             (-200, 4), (-178, 4)]
# A swimming meander of about three waves down the magazine, so no single bend reads as a letter.
MAG_COIL = [(-208., -62.)] + [(-219 + (15 - .07*(-70 - y))*np.sin((y + 70)/7.2), y)
                                          for y in np.arange(-74., -182., -4.)]


@lru_cache(maxsize=None)
def flank(side):
    cv = Field((-470, -60), (840, 150))
    add_panels(cv, [STOCK, MID_R if side > 0 else MID_L, WELL, COVER, HANDGUARD])
    seed = 7 if side > 0 else 31
    lamprey(cv, warp(LONG, side), 6.2, 11.5, seed+1, tilt=-12)
    lamprey(cv, warp(NEST, side), 5.6, 10.5, seed+2, tilt=15)
    lamprey(cv, warp(DRIFT, side), 5.2, 10.0, seed+3, tilt=8)
    lamprey(cv, warp(WELL_COIL, side), 4.6, 9.2, seed+4, tilt=-20)
    lamprey(cv, wavy(-428, 112, 75.5, 2.6, 31, 1.3 if side > 0 else 2.6), 2.5, 5.6, seed+5)
    finish(cv)
    return cv


@lru_cache(maxsize=None)
def magazine_field(side):
    cv = Field((-268, -172), (100, 132))
    add_panels(cv, [MAG], rim=1.9)
    lamprey(cv, warp(MAG_COIL, side), 5.0, 10.0, 51 if side > 0 else 57, tilt=10)
    finish(cv)
    return cv


@lru_cache(maxsize=None)
def top_field():
    cv = Field((-442, -25), (392, 50))
    add_panels(cv, [TOP], rim=1.9)
    lamprey(cv, wavy(-412, -66, 1.5, 8.5, 33, .4), 4.3, 9.0, 77, tilt=0)
    finish(cv)
    return cv


def finish(cv):
    clearance = ss(.2, .95, cv.panel) * (1 - cv.border) * (1 - cv.channel)
    for name in ('height', 'polish', 'body', 'cut', 'gill', 'teeth', 'dark'):
        getattr(cv, name)[:] *= clearance


# ----------------------------------------------------------------------------------------------- finishes
def base(ctx, seed):
    p = ctx.P
    grime = fbm(p*.035, 3, seed=seed)
    oil = fbm(p*.012, 3, seed=seed+3)
    film = fbm(p*.006 + 3.1, 2, seed=seed+5)
    grain = value(p*.45, seed+9)
    scuff = value(p*(.5, .5, .12), seed+13)
    cvx = gaussian_filter(ctx.cvx, 1.2*ctx.ss)
    edges = ss(.014, .06, cvx)
    cavity = 1 - ss(.45, .92, ctx.ao)
    low = 1 - ss(-60, 40, p[..., 1])
    a = mix(WET, WET_GREEN, .55*oil)
    a = mix(a, OIL_VIOLET, .30*ss(.55, .80, film))
    a = mix(a, SHADOW, .35*cavity)
    silt = np.clip(.65*cavity*ss(.40, .70, grime) + .22*low*ss(.55, .78, grime), 0, 1)
    a = mix(a, SILT, .70*silt)
    a = mix(a, EDGE, .42*edges*(.4 + .6*ss(.35, .7, grime)) + .05*ss(.72, .92, scuff))
    a *= (.92 + .12*grain)[..., None]
    gloss = .50 + .14*oil - .22*silt + .08*edges - .06*ss(.6, .9, grain)
    depth = .010*(grain - .5) - .05*silt - .03*ss(.72, .92, scuff)
    return a, gloss, depth, grime, oil


def relieve(ctx, a, gloss, depth, grime, field, u, v, face):
    if not np.any(face > .05):
        return a, gloss, depth
    x, y = u - field.origin[0], v - field.origin[1]
    cast, rim, groove, ht, shine, body, line, gill, teeth, dark = [
        field.sample(x, y, getattr(field, f)) * face
        for f in ('panel', 'border', 'channel', 'height', 'polish', 'body', 'cut', 'gill', 'teeth', 'dark')]
    grit = value(ctx.P*.85, seed=321)
    patches = fbm(ctx.P*.11, 3, seed=115)
    tarnish = ss(.42, .74, .55*grime + .55*patches + .12*(grit - .5))
    shoulder = ss(.05, .35, ht) * (1 - ss(.45, .80, ht))
    crown = ss(.78, .96, ht)
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.18 + .62*shine - .38*tarnish, 0, 1))
    rubbed = mix(rubbed, TARNISH, .34*tarnish*(1 - crown))
    ground = SHADOW * (.75 + .30*grit + .08*patches)[..., None]
    ground = mix(ground, SILT, .22*ss(.62, .85, grime)*(.5 + .5*grit))
    a = mix(a, ground, .94*cast*(1 - body))
    a = mix(a, rubbed, body)
    a = mix(a, RELIEF_DARK*.6, .45*shoulder*body)
    a = mix(a, RELIEF_BRIGHT*1.04, .30*crown*body*(1 - .5*tarnish))
    a = mix(a, mix(BORDER, VERDIGRIS, .7*tarnish), .92*rim)
    a = mix(a, SHADOW, .80*groove + .62*line)
    a = mix(a, THROAT, .92*dark)
    a = mix(a, mix(TOOTH, RELIEF_BRIGHT, .3*tarnish), .95*teeth)
    a = mix(a, GILL, .42*gill*(1 - line))
    gloss = mixs(gloss, .30 + .32*shine - .12*tarnish, cast)
    gloss = mixs(gloss, .58, .9*rim)
    gloss = mixs(gloss, .12, dark)
    depth += .95*ht*body + .28*rim - .22*cast - .26*line - .16*groove - .20*dark + .08*teeth
    depth -= .06*cast*(1 - body)*ss(.6, .9, grit)
    return a, gloss, depth


def bone(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    g = fbm(ctx.P*.05, 3, seed=61)
    fine = fbm(ctx.P*.32, 2, seed=63)
    pores = value(ctx.P*(1.1, .35, 1.1), seed=67)
    cvx = gaussian_filter(ctx.cvx, 1.2*ctx.ss)
    cavity = 1 - ss(.5, .92, ctx.ao)
    mottle = fbm(ctx.P*.09, 3, seed=65)
    a = mix(BONE, BONE_DEEP, .45*ss(.35, .75, g) + .22*fine + .45*cavity)
    a = mix(a, srgb('#9a7f4f'), .38*ss(.45, .75, mottle))
    a = mix(a, BONE_DIRT, .55*(1 - ss(-150, -110, y))*ss(.3, .7, g))
    a = mix(a, BONE_DIRT, .45*ss(.015, .05, cvx)*ss(.45, .75, fine))
    a = mix(a, BONE_PALE, .32*ss(.03, .08, cvx)*(1 - ss(.45, .75, fine)))
    gloss = .30 + .12*g
    height = .03*(fine - .5) - .05*ss(.7, .9, pores)
    face = ss(.4, .85, np.abs(ctx.N[..., 0]))
    # Fine checkering in a worn oval on both grip flanks.
    u = z + .28*y
    dist = np.sqrt(((u + 52)/30)**2 + ((y + 92)/52)**2)
    field = (1 - ss(.92, 1.0, dist)) * face
    pitch = 2.7
    ga = np.abs(np.mod((u + .62*y)/pitch + .5, 1) - .5)*2
    gb = np.abs(np.mod((u - .62*y)/pitch + .5, 1) - .5)*2
    diamond = np.minimum(ga, gb)
    palm = np.exp(-((y + 70)/26)**2 - ((u + 52)/22)**2)
    worn = ss(.35, .8, palm + .3*g)
    cuts = (1 - ss(.04, .30, diamond)) * field * (1 - .7*worn)
    edge = (ss(.985, 1.0, dist) - ss(1.0, 1.04, dist)) * face
    a = mix(a, BONE_DIRT*.7, .80*cuts + .65*edge)
    a = mix(a, BONE_PALE, .28*worn*field)
    gloss = gloss + .22*worn*field - .1*cuts
    height += .42*field*(1 - .7*worn)*(diamond - .45) - .25*edge
    # Old stains and a few hairline age cracks.
    stain = ss(.58, .80, fbm(ctx.P*.021, 3, seed=69))
    a = mix(a, BONE_DIRT*1.2, .55*stain*(1 - .6*worn))
    crack = 1 - ss(.0, .05, np.abs(fbm(ctx.P*(.03, .012, .03), 3, seed=71) - .5))
    crack *= ss(.5, .68, fbm(ctx.P*.02, 2, seed=73)) * face
    a = mix(a, BONE_DIRT*.6, .8*crack)
    height -= .12*crack
    return a, gloss, height


def steel_finish(ctx, tone, seed):
    p = ctx.P
    g = fbm(p*.04, 3, seed=seed)
    cvx = gaussian_filter(ctx.cvx, 1.2*ctx.ss)
    edges = ss(.014, .06, cvx)
    cavity = 1 - ss(.45, .92, ctx.ao)
    a = mix(tone, SHADOW, .35*cavity + .15*g)
    a = mix(a, EDGE*1.15, .5*edges)
    a = mix(a, SILT, .45*cavity*ss(.45, .75, g))
    gloss = .40 + .12*g + .1*edges - .15*cavity
    return a, gloss, .02*(g - .5)


def paint(ctx):
    m = ctx.chart.material
    n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    if m == 'bone':
        a, gloss, depth = bone(ctx)
    elif m == 'rubber':
        g = fbm(ctx.P*.08, 3, seed=91)
        stipple = value(ctx.P*.9, seed=93)
        a = mix(RUBBER, SILT*.5, .25*g + .25*(1 - ss(.5, .9, ctx.ao)))
        gloss, depth = .16 + .06*g, .04*(stipple - .5)
    elif m == 'cavity':
        a = np.broadcast_to(SHADOW, ctx.P.shape).copy()
        gloss, depth = .2, 0.
    elif m in ('steel', 'knob'):
        a, gloss, depth = steel_finish(ctx, STEEL if m == 'steel' else srgb('#7c7f78'), 101)
        if m == 'knob':
            grip = ss(.75, .95, np.abs(n[..., 0]))
            a = mix(a, srgb('#a7a99f'), .35*grip)
    elif m == 'bronze':
        a, gloss, depth = steel_finish(ctx, BRONZE, 103)
        patina = ss(.45, .72, fbm(ctx.P*.09, 3, seed=105)) * (.5 + .5*(1 - ctx.ao))
        a = mix(a, VERDIGRIS, .6*patina)
        gloss = gloss - .15*patina
    elif m in ('rail', 'barrel'):
        a, gloss, depth = steel_finish(ctx, PARK, 107)
        if m == 'barrel':
            heat = ss(540, 620, z) * ss(.4, .7, fbm(ctx.P*.05, 2, seed=109))
            a = mix(a, srgb('#2c2430'), .5*heat)
            slot = (np.abs(np.mod(np.arctan2(x, y - 45)*6/np.pi + .5, 1) - .5) < .11) * ss(560, 566, z) * (1 - ss(606, 612, z))
            a = mix(a, SHADOW, .9*slot)
            depth = depth - .25*slot
    else:
        a, gloss, depth, grime, oil = base(ctx, 269 if m != 'magazine' else 281)
        flank_w = ss(.80, .97, np.abs(n[..., 0]))
        top_w = ss(.80, .97, n[..., 1])
        if m == 'magazine':
            for side in (-1, 1):
                face = flank_w * (np.sign(n[..., 0]) == side)
                a, gloss, depth = relieve(ctx, a, gloss, depth, grime, magazine_field(side), z, y, face)
        elif m in ('metal', 'well'):
            for side in (-1, 1):
                face = flank_w * (np.sign(n[..., 0]) == side)
                a, gloss, depth = relieve(ctx, a, gloss, depth, grime, flank(side), z, y, face)
            if ctx.chart.name.startswith('cover'):
                a, gloss, depth = relieve(ctx, a, gloss, depth, grime, top_field(), z, x, top_w)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .08, .82),
                height=np.broadcast_to(np.asarray(depth, np.float32)*.001, x.shape).copy(),
                metallic=metallic(ctx.chart))


def flat(cv):
    image = np.empty((*cv.panel.shape, 3), dtype=np.float32)
    image[:] = (.07, .10, .09)
    image = mix(image, (.03, .04, .04), cv.panel*(1 - cv.body))
    image = mix(image, np.array((.26, .32, .29)) + .5*cv.polish[..., None], cv.body)
    image = mix(image, (.55, .47, .32), cv.border)
    image = mix(image, (0, 0, 0), .8*cv.channel + .7*cv.cut + .9*cv.dark)
    image = mix(image, (.86, .83, .74), cv.teeth)
    image = mix(image, (.56, .83, .77), .6*cv.gill)
    return Image.fromarray((np.clip(image[::-1], 0, 1)*255).astype('u1'))


def preview(out):
    out.mkdir(parents=True, exist_ok=True)
    for name, cv in (('flank-right', flank(1)), ('flank-left', flank(-1)), ('magazine-right', magazine_field(1)),
                     ('top', top_field())):
        img = flat(cv)
        img.save(out / f'{name}.png')
        for meters, px in ((3, 600 * 840 / 1104 / 2), (6, 300 * 840 / 1104 / 2)):
            small = img.resize((round(px), round(px*img.height/img.width)), Image.Resampling.LANCZOS)
            small.save(out / f'{name}-{meters}m.png')
        print(out / f'{name}.png')
