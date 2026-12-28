"""HEADSTONE paint: a stonemason's hand cannon.

The slide is weathered pale grave marble, softly veined, rain-pitted and streaked, crusted with orange and grey-green
lichen in its recesses. Each slide flat carries a sunk panel carved in raised, worn relief: a winged hourglass (curved
glass bulbs in a turned, capped frame between two spread feathered wings), a weeping willow whose canopy trails toward the
muzzle, and a border of carved ivy. An ivy runner climbs the slide top. The frame is black wrought iron with low-relief
gate scrolls on the dust cover; the hammer and the magazine base plate are cemetery-gate finials rubbed bright on their
highs. Grip panels are dark slate with a fine chiselled cross-hatch. No text, numbers, dates or epitaphs anywhere.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value, warp
from . import hand50_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

MARBLE = srgb('#857f74')          # round 2: a step darker, aged grey-warm stone (was #aaa69c, near blown out in-game)
MARBLE_HI = srgb('#9e988c')
MARBLE_VEIN = srgb('#6d6961')
MARBLE_GRIME = srgb('#4c473e')
MARBLE_DEEP = srgb('#2e2b24')
LICHEN_OR = srgb('#a8692e')
LICHEN_OR2 = srgb('#bf8a40')
LICHEN_GG = srgb('#848f78')
LICHEN_GG2 = srgb('#66705c')
IRON = srgb('#1d1a18')            # round 2: warmer grey-black wrought iron
IRON_RUB = srgb('#6e675d')
IRON_HI = srgb('#958e84')
RUST = srgb('#5a2f1a')
RUST2 = srgb('#7d4421')
SLATE = srgb('#2c3237')
SLATE_CUT = srgb('#171a1d')
SLATE_CHIP = srgb('#59626a')
SLATE_CARVE = srgb('#69737a')    # chiselled slate: the carving reads paler than the dark polished ground
STEEL = srgb('#2c2f33')
BRASS_DULL = srgb('#6e5b36')


def metallic(chart):
    m = chart.material
    if m in ('steel', 'magsteel', 'bore'): return .55
    if m in ('iron', 'iron_bright', 'iron_finial', 'iron_plate', 'cavity'): return .2
    if m == 'brass': return .6
    return 0.


# ------------------------------------------------------------------------------------------------ drawing helpers
def spline(points, n_per_mm=1.5):
    p = np.asarray(points, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * n_per_mm))))


def _rot(v, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


def arclen(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def ivy_leaf(cv, base, direction, size):
    """A three-lobed ivy leaf on a short stalk: broad heart base, a long central lobe and two side lobes."""
    d = np.asarray(direction, float); d /= np.linalg.norm(d); b = np.asarray(base, float)
    stalk = b + d * .9 * size
    cv.stroke(np.array([b, stalk], np.float32), np.array([.22, .2], np.float32) * size)
    for ang, L, w in ((0, 2.5, .95), (52, 1.75, .8), (-52, 1.75, .8)):
        e = _rot(d, ang); tip = stalk + e * L * size
        cv.stroke(np.array([stalk, stalk + e * .45 * L * size, tip], np.float32), np.array([.55, w, .18], np.float32) * size)
    cv.dot(stalk + d * .35 * size, .78 * size)
    cv.line(np.array([stalk, stalk + d * 2.1 * size]), .07 * size, 'cut')


def ivy_vine(cv, path, rng, leaf=2.0, pitch=8.0, stem=.55, inward=None):
    cv.stroke(path, np.full(len(path), stem, np.float32))
    s = arclen(path); k = 0
    for d in np.arange(pitch * .5, s[-1] - 2, pitch):
        d = d + rng.uniform(-.18, .18) * pitch
        i = int(np.clip(np.searchsorted(s, d), 1, len(path) - 2)); t = path[i + 1] - path[i - 1]; t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]]) * (1 if k % 2 else -1); k += 1
        ivy_leaf(cv, path[i] + n * stem * .6, n * 1.0 + t * .55, leaf * rng.uniform(.85, 1.12))


# ------------------------------------------------------------------------------------------------ slide panel
PU0, PV0 = M.PANEL['z'][0], M.PANEL['y'][0]
PW, PH = M.PANEL['z'][1] - PU0, M.PANEL['y'][1] - PV0
PPM = 10.0
HG = np.array([84.0, PH / 2])      # hourglass centre in panel mm


def hourglass(cv):
    c = HG
    for sgn in (1, -1):        # caps: a broad slab and a narrower step, mouldings rolled at the ends
        cv.stroke(np.array([c + (-14.5, sgn * 19.5), c + (14.5, sgn * 19.5)], np.float32), np.float32(2.0))
        cv.stroke(np.array([c + (-9.5, sgn * 22.6), c + (9.5, sgn * 22.6)], np.float32), np.float32(1.2))
        cv.dot(c + (0, sgn * 24.2), 1.5)
        for sx in (-1, 1): cv.dot(c + (sx * 14.5, sgn * 19.5), 2.5)
    for sx in (-1, 1):        # turned posts with knops
        vs = np.linspace(-17.5, 17.5, 15); w = 1.05 + .75 * np.exp(-((np.abs(vs) - 12) / 1.6) ** 2) + .6 * np.exp(-(vs / 1.6) ** 2)
        cv.stroke(np.stack([np.full_like(vs, c[0] + sx * 11.5), c[1] + vs], 1).astype(np.float32), w.astype(np.float32))
    # glass: two full curved bulbs meeting at a narrow waist (filled, so it never reads as an X)
    vs = np.linspace(-16.8, 16.8, 70); a = np.abs(vs)
    w = .9 + 7.4 * np.sin(.5 * np.pi * np.clip((a - .6) / 15.4, 0, 1)) ** 1.35 * (1 - .32 * ss(13.8, 16.8, a))
    glass = E.Canvas(PW, PH, ppm=PPM); glass.stroke(np.stack([np.full_like(vs, c[0]), c[1] + vs], 1).astype(np.float32), w.astype(np.float32))
    cv.glass = glass.inside
    # the glass outline incised just inside its edge, the sand mound in the lower bulb, a little sand left in the upper
    for sgn in (1, -1):
        e = np.stack([c[0] + sgn * (w - .45), c[1] + vs], 1); cv.line(e, .13, 'cut')
    mound = np.stack([c[0] + np.linspace(-5.4, 5.4, 30), c[1] - 11.5 + 3.6 * np.cos(np.linspace(-1.3, 1.3, 30))], 1); cv.line(mound, .15, 'cut')
    rest = np.stack([c[0] + np.linspace(-5.6, 5.6, 20), c[1] + 10.5 - 1.0 * np.cos(np.linspace(-1.3, 1.3, 20))], 1); cv.line(rest, .13, 'cut')
    cv.line(np.array([c + (0, -1.0), c + (0, -8.6)]), .09, 'cut')                    # the falling thread of sand


def wing(cv, side, rng):
    """A spread feathered wing from the hourglass post outward: scalloped coverts on the leading edge, flight feathers
    fanning from straight down near the body to outward-down at the tip."""
    c = HG; s = side
    lead = spline([c + (s * 12.5, 8.5), c + (s * 24, 15.5), c + (s * 42, 18.5), c + (s * 58, 15.0), c + (s * 70, 7.5)], 2.0)
    cv.stroke(lead, np.interp(np.linspace(0, 1, len(lead)), [0, .5, 1], [2.6, 2.2, 1.1]).astype(np.float32))
    L = arclen(lead)
    # coverts: two rows of short rounded feathers hanging off the leading edge
    for row, (off, ln, wd, pitch) in enumerate(((1.2, 5.6, 1.55, 3.6), (5.4, 7.0, 1.75, 4.4))):
        for d in np.arange(1.5 + row * 1.8, L[-1] * (.92 - .1 * row), pitch):
            i = int(np.clip(np.searchsorted(L, d), 1, len(lead) - 2)); t = lead[i + 1] - lead[i - 1]; t /= np.linalg.norm(t)
            down = np.array([t[1], -t[0]]) * (1 if s > 0 else -1)
            if down[1] > 0: down = -down
            base = lead[i] + down * off; tip = base + (down * .85 + t * s * .0 + np.array([s * .25, 0])) / 1.0 * ln
            cv.stroke(np.array([base, (base + tip) / 2, tip], np.float32), np.array([wd * .8, wd, wd * .55], np.float32))
    # flight feathers, long and tapered, each split from its neighbour by an incised edge
    n = 11
    for k in range(n):
        f = k / (n - 1)
        d = L[-1] * (.06 + .9 * f); i = int(np.clip(np.searchsorted(L, d), 1, len(lead) - 2))
        ang = -90 + 62 * f ** 1.2                     # straight down near the body, outward-down at the tip
        dirn = np.array([s * np.cos(np.radians(ang)), np.sin(np.radians(ang))])
        ln = 15.0 + 13.0 * f ** .8 + rng.uniform(-.8, .8)
        base = lead[i] + np.array([0, -7.5 + 2.5 * f]); tip = base + dirn * ln
        mid = base + dirn * ln * .55 + np.array([s * .9, 0])
        p = spline([base, mid, tip], 3.0)
        w = np.interp(np.linspace(0, 1, len(p)), [0, .25, .8, 1], [1.5, 2.05, 1.6, .35]).astype(np.float32)
        cv.stroke(p, w)
        side_n = np.stack([-np.gradient(p[:, 1]), np.gradient(p[:, 0])], 1); side_n /= np.linalg.norm(side_n, axis=1, keepdims=True)
        edge = p + side_n * (w[:, None] - .25) * (-s)
        cv.line(edge[3:], .14, 'cut')                       # trailing edge: separates it from the next feather
        cv.line(p[2:-3], .07, 'cut')                        # the quill


WL_C, WL_HW = 240.0, 64.0          # willow centre z and crown half-width, panel mm (field y ~8 .. ~59)


def willow(cv, rng):
    """A weeping willow, carved so it reads at a glance (round 2: the old drifting crown read as a wave): a ground line,
    an upright trunk, an arched dome crown, and strands hanging straight down from it in parallel lines to an even hem
    just above the ground, parted at the trunk."""
    c, hw = WL_C, WL_HW
    ground = spline([(c - hw - 8, 9.6), (c - 20, 10.4), (c, 11.6), (c + 20, 10.4), (c + hw + 8, 9.6)], 2.0)
    cv.stroke(ground, np.interp(np.linspace(0, 1, len(ground)), [0, .08, .92, 1], [.5, 1.7, 1.7, .5]).astype(np.float32))
    trunk = spline([(c - .6, 11.0), (c - 1.2, 20), (c + .2, 30), (c + .4, 40), (c, 47)], 2.0)
    cv.stroke(trunk, np.interp(np.linspace(0, 1, len(trunk)), [0, .1, .55, 1], [5.4, 4.0, 3.4, 2.6]).astype(np.float32))
    for root in (((c - 1, 12.5), (c - 7, 10.8), (c - 13, 10.2)), ((c + 1, 12.5), (c + 7, 10.8), (c + 13, 10.2))):
        p = spline(root, 2.0); cv.stroke(p, np.linspace(1.9, .5, len(p)).astype(np.float32))
    cv.line(spline([(c - 1.4, 13), (c - 2.0, 22), (c - .8, 32), (c - .6, 40)], 2.0), .18, 'cut')       # bark split
    # the arched crown: a dome cap of leafy mass (top arch and its underside), highest over the trunk
    zs = np.linspace(c - hw, c + hw, 400); u = (zs - c) / hw
    top = 37.0 + 21.0 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) + .7 * np.sin(zs / 3.1)
    under = top - (7.5 - 3.0 * u ** 2)
    poly = np.vstack([np.stack([zs, top], 1), np.stack([zs[::-1], under[::-1]], 1)])
    mass = E.polygon_mask(cv, poly).astype(np.float32); cv.mass = gaussian_filter(mass, .2 * PPM)
    for k in range(-5, 6):            # short leaf grooves cut into the cap, radiating from the trunk top
        zz = c + k * hw / 6.2 + rng.uniform(-1.2, 1.2); y1 = np.interp(zz, zs, top) - 1.4; y0 = np.interp(zz, zs, under) + 1.2
        if y1 - y0 > 2.5: cv.line(np.array([(zz - .25 * k, y1), (zz, y0)]), .16, 'cut')
    # limbs: two arches from the trunk top out under the cap, so the crown hangs from them
    for sg in (-1, 1):
        p = spline([(c, 46), (c + sg * 14, 52.5), (c + sg * 34, 52.0), (c + sg * 52, 45.5), (c + sg * (hw - 4), 39.5)], 2.0)
        cv.stroke(p.astype(np.float32), np.linspace(1.8, .6, len(p)).astype(np.float32))
    # strands: straight down, parallel, from the cap's underside to an even hem; parted round the trunk
    hem = 17.0
    for z in np.arange(c - hw + 2.4, c + hw - 1.0, 2.9):
        if abs(z - c) < 7.0: continue
        z = z + rng.uniform(-.25, .25); y0 = np.interp(z, zs, under) + 1.0
        y1 = hem + rng.uniform(-1.2, 1.2) + 4.0 * (abs(z - c) / hw) ** 2           # the hem lifts a little at the sides
        if y0 - y1 < 4: continue
        ys = np.linspace(y0, y1, 24); zz = z + .25 * np.sin(ys / 4.0 + z)              # a breath of sway only
        w = np.interp(np.linspace(0, 1, 24), [0, .15, .85, 1], [.95, .8, .62, .22])
        cv.stroke(np.stack([zz, ys], 1).astype(np.float32), w.astype(np.float32))


@lru_cache(maxsize=None)
def panel_canvas():
    rng = np.random.default_rng(1913)
    outline = np.asarray(M.panel_loop(), float) - (PU0, PV0)
    base = E.Canvas(PW, PH, ppm=PPM); filled = E.polygon_mask(base, outline)
    inset = (distance_transform_edt(np.pad(filled, 1))[1:-1, 1:-1] / PPM).astype(np.float32)
    # ivy border vine in its own band (inset 1.8 .. 6.6)
    ivy = E.Canvas(PW, PH, ppm=PPM)
    border = S.offset(S.ccw(S.densify(outline, .6)), -4.1); border = np.vstack([border, border[:1]])
    ivy_vine(ivy, border, rng, leaf=1.55, pitch=10.5, stem=.7)
    # the main carving
    hg = E.Canvas(PW, PH, ppm=PPM); hourglass(hg); wing(hg, -1, rng); wing(hg, 1, rng)
    wl = E.Canvas(PW, PH, ppm=PPM); willow(wl, rng)
    field = ss(7.0, 7.8, inset)
    band = ss(1.4, 1.9, inset) * (1 - ss(6.6, 7.2, inset))
    r_ivy = ss(-.05, .55, ivy.inside) ** .8 * band
    r_hg = ss(-.05, .8, hg.inside) ** .75 * field
    r_gl = ss(-.05, 1.2, hg.glass) ** .6 * field
    r_wl = ss(-.05, .45, wl.inside) ** .8 * field
    r_can = wl.mass * field
    relief = np.maximum.reduce([.62 * r_ivy, 1.0 * r_hg, .72 * r_gl, np.maximum(.95 * r_wl, .55 * r_can)])
    # moulded fillet between the border band and the field
    mould = ss(6.9, 7.2, inset) * (1 - ss(7.3, 7.7, inset))
    relief = np.maximum(relief, .45 * mould)
    worn = gaussian_filter(relief, .35 * PPM)                 # rain-worn soft shoulders
    out = base
    out.relief = (.55 * relief + .45 * worn).astype(np.float32)
    out.cut = (np.maximum.reduce([hg.cut, wl.cut * field, ivy.cut * band]) * ss(.1, .4, relief)).astype(np.float32)
    out.ground = ((1 - ss(.02, .2, relief)) * ss(.3, .8, inset)).astype(np.float32)
    orn = relief > .05
    gap = (distance_transform_edt(~orn) / PPM).astype(np.float32)
    out.deep = (out.ground * ss(.5, 2.2, gap)).astype(np.float32)
    out.edge = (1 - ss(.2, 1.2, inset)).astype(np.float32)   # ground next to the pocket wall (lichen and grime)
    return out


def panel_sample(z, y, name):
    cv = panel_canvas(); return cv.sample(z - PU0, y - PV0, getattr(cv, name))


# ------------------------------------------------------------------------------------------------ slide top runner and left sprig
TU0, TX0, TW, TH = 44.0, -18.0, 438.0, 36.0


@lru_cache(maxsize=None)
def top_canvas():
    """Ivy climbing the slide top between the sights, model (z, x)."""
    rng = np.random.default_rng(77); cv = E.Canvas(TW, TH, ppm=8.0)
    zz = np.linspace(4, TW - 4, 80); xx = TH / 2 + 4.6 * np.sin(zz / 31.0) + 1.4 * np.sin(zz / 11.0 + 1)
    ivy_vine(cv, np.stack([zz, xx], 1).astype(np.float32), rng, leaf=2.1, pitch=10.5, stem=.6)
    cv.relief = (ss(-.05, .55, cv.inside) ** .8).astype(np.float32); cv.halo = ss(-1.4, -.05, cv.inside).astype(np.float32)
    return cv


SU0, SV0, SW, SH = 96.0, 34.0, 76.0, 64.0


@lru_cache(maxsize=None)
def sprig_canvas():
    """An ivy sprig on the left flat where the right side has the port, model (z, y)."""
    rng = np.random.default_rng(91); cv = E.Canvas(SW, SH, ppm=8.0)
    p = spline([(10, 8), (24, 20), (30, 36), (44, 46), (62, 44), (68, 34)], 2.0)
    ivy_vine(cv, p, rng, leaf=2.3, pitch=9.0, stem=.6)
    q = spline([(30, 36), (20, 46), (16, 56)], 2.0); ivy_vine(cv, q, rng, leaf=2.0, pitch=9.0, stem=.5)
    cv.relief = (ss(-.05, .55, cv.inside) ** .8).astype(np.float32); cv.halo = ss(-1.4, -.05, cv.inside).astype(np.float32)
    return cv


# ------------------------------------------------------------------------------------------------ dust-cover gate scrolls
DU0, DV0 = M.SCROLL_PANEL['z'][0], M.SCROLL_PANEL['y'][0]
DW, DH = M.SCROLL_PANEL['z'][1] - DU0, M.SCROLL_PANEL['y'][1] - DV0


def volute(cv, start, centre, turns, direction, w):
    """A wrought-iron curl: from start round the centre, shrinking inward, ending in a small round boss."""
    s = np.asarray(start, float); c = np.asarray(centre, float); v = s - c; a0 = np.arctan2(v[1], v[0]); rho0 = np.linalg.norm(v)
    t = np.linspace(0, 1, 120); th = a0 + direction * 2 * np.pi * turns * t; rho = rho0 * (1 - .78 * t ** .85)
    p = np.stack([c[0] + rho * np.cos(th), c[1] + rho * np.sin(th)], 1)
    cv.stroke(p.astype(np.float32), np.linspace(w, w * .8, len(p)).astype(np.float32)); cv.dot(p[-1], w * 1.3)


@lru_cache(maxsize=None)
def scroll_canvas():
    """Gate frieze: two rails and a running scroll between them, one continuous wavy stem with a volute branching off it
    into every bay, the way a smith forges a gate rail."""
    cv = E.Canvas(DW, DH, ppm=8.0); mid = DH / 2; P = 34.0; A = 6.0
    for r in (mid - 14.2, mid + 14.2):
        cv.stroke(np.array([(2, r), (DW - 2, r)], np.float32), np.float32(1.15))
    us = np.linspace(3, DW - 3, 600); stem = mid + A * np.sin(2 * np.pi * (us - 3) / P)
    cv.stroke(np.stack([us, stem], 1).astype(np.float32), np.float32(1.05))
    for k in range(-1, int(DW / P) + 2):
        for bay, sg in ((.75, 1), (.25, -1)):          # bay above each trough, below each crest
            uc = 3 + (k + bay) * P
            us0 = uc - .2 * P; st = (us0, mid + A * np.sin(2 * np.pi * (us0 - 3) / P))
            if not (4 < st[0] < DW - 4): continue
            volute(cv, st, (uc + 1.2, mid + sg * 4.2), 1.05, -sg, .85)
    cv.relief = (ss(-.05, .6, cv.inside) ** .8).astype(np.float32)
    return cv


SL_Z0, SL_Y0 = -60.0, -212.0


@lru_cache(maxsize=None)
def slate_canvas():
    """Distance (mm) inside the slate panel outline, model (z, y)."""
    cv = E.Canvas(190.0, 225.0, ppm=6.0)
    loop = np.asarray(M.rounded(M.GRIP_PANEL, [8, 12, 12, 10, 10, 11, 10, 10]), float) - (SL_Z0, SL_Y0)
    filled = E.polygon_mask(cv, loop)
    cv.inset = (distance_transform_edt(np.pad(filled, 1))[1:-1, 1:-1] / cv.ppm).astype(np.float32)
    return cv


MED_C, MED_TILT, MED_A = np.array([37.0, -106.0]), 18.0, (25.0, 35.0)   # centre (z, y), lean with the grip rake, semi-axes
MED_W, MED_H = 92.0, 100.0
MED_Z0, MED_Y0 = MED_C[0] - MED_W / 2, MED_C[1] - MED_H / 2


def _med_xf(uv):
    """Medallion local (u across the grip, v up the grip axis) mm -> medallion canvas mm."""
    uv = np.asarray(uv, float); t = np.radians(MED_TILT)
    eu = np.array([np.cos(t), -np.sin(t)]); ev = np.array([np.sin(t), np.cos(t)])
    p = MED_C + uv[..., :1] * eu + uv[..., 1:2] * ev
    return (p - (MED_Z0, MED_Y0)).astype(np.float32)


@lru_cache(maxsize=None)
def medallion_canvas():
    """Round 2: the slate grip medallion, carved in raised relief so the lower half carries the motif: a bevelled oval
    rim, a ring of pearls inside it, and an upright hourglass (capped frame, turned posts, full curved bulbs, so it never
    reads as an X) on a smooth sunk ground. Model (z, y); the same on both grips (it is symmetric)."""
    cv = E.Canvas(MED_W, MED_H, ppm=12.0); au, av = MED_A
    th = np.linspace(0, 2 * np.pi, 361)[:-1]
    oval = _med_xf(np.stack([au * np.cos(th), av * np.sin(th)], 1))
    inside = E.polygon_mask(cv, oval)
    d_in = distance_transform_edt(np.pad(inside, 1))[1:-1, 1:-1] / cv.ppm
    d_out = distance_transform_edt(np.pad(~inside, 1, constant_values=True))[1:-1, 1:-1] / cv.ppm
    d = np.where(inside, d_in, -d_out).astype(np.float32)
    # pearls
    E.beads(cv, _med_xf(np.stack([(au - 5.0) * np.cos(th), (av - 5.0) * np.sin(th)], 1)), .95, 3.3)
    # the hourglass, upright on the grip axis
    s = .82
    def P(*uv): return _med_xf(np.array(uv, float) * s)
    for sgn in (1, -1):
        cv.stroke(np.vstack([P(-14.5, sgn * 19.5), P(14.5, sgn * 19.5)]), np.float32(2.0 * s))
        cv.stroke(np.vstack([P(-9.5, sgn * 22.6), P(9.5, sgn * 22.6)]), np.float32(1.3 * s))
        cv.dot(P(0, sgn * 24.4), 1.5 * s)
        for sx in (-1, 1): cv.dot(P(sx * 14.5, sgn * 19.5), 2.5 * s)
    for sx in (-1, 1):
        vs = np.linspace(-17.5, 17.5, 15); w = 1.05 + .75 * np.exp(-((np.abs(vs) - 12) / 1.6) ** 2) + .6 * np.exp(-(vs / 1.6) ** 2)
        cv.stroke(_med_xf(np.stack([np.full_like(vs, sx * 11.5), vs], 1) * s), (w * s).astype(np.float32))
    vs = np.linspace(-16.8, 16.8, 70); a = np.abs(vs)
    w = .9 + 7.4 * np.sin(.5 * np.pi * np.clip((a - .6) / 15.4, 0, 1)) ** 1.35 * (1 - .32 * ss(13.8, 16.8, a))
    glass = E.Canvas(MED_W, MED_H, ppm=12.0)
    glass.stroke(_med_xf(np.stack([np.zeros_like(vs), vs], 1) * s), (w * s).astype(np.float32))
    for sgn in (1, -1):
        cv.line(_med_xf(np.stack([sgn * (w - .5), vs], 1) * s), .12, 'cut')
    cv.line(_med_xf(np.stack([np.linspace(-5.4, 5.4, 30), -11.5 + 3.6 * np.cos(np.linspace(-1.3, 1.3, 30))], 1) * s), .13, 'cut')
    # layers
    rim = ss(0.0, 1.0, d) * (1 - ss(2.5, 3.3, d))
    groove = (1 - ss(.15, .45, np.abs(d - 1.7))) * ss(.5, 1.0, d)          # the bevel line along the rim crown
    ground = ss(3.0, 3.4, d)
    motif = np.maximum(ss(-.05, .45, cv.inside) ** .8, .8 * ss(-.05, 1.0, glass.inside) ** .6) * ground
    relief = np.maximum(.85 * rim, motif)
    worn = gaussian_filter(relief, .3 * cv.ppm)
    cv.relief = (.6 * relief + .4 * worn).astype(np.float32)
    cv.cut = np.maximum(cv.cut * ground, .6 * groove).astype(np.float32)
    cv.ground = (ground * (1 - ss(.02, .2, motif))).astype(np.float32)
    cv.disk = ss(-1.4, -.4, d).astype(np.float32)                         # medallion plus a plain halo: no hatch here
    cv.ring = (ss(-.9, -.4, d) * (1 - ss(-.4, .1, d))).astype(np.float32)  # incised outline round the rim's foot
    return cv


FE_Z0, FE_Y0, FE_W, FE_H = -75.0, -105.0, 605.0, 135.0


@lru_cache(maxsize=None)
def frame_edge_canvas():
    """Round 2: distance (mm) inside the frame and trigger-guard side outlines, model (z, y), so the flat iron sides get a
    hand-rubbed band along every edge (the bevels alone are too thin to read at 1.5 m)."""
    cv = E.Canvas(FE_W, FE_H, ppm=5.0)

    def inset(*loops):
        m = E.polygon_mask(cv, np.asarray(loops[0], float) - (FE_Z0, FE_Y0))
        for h in loops[1:]: m &= ~E.polygon_mask(cv, np.asarray(h, float) - (FE_Z0, FE_Y0))
        return (distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] / cv.ppm).astype(np.float32)
    cv.frame = inset(M.rounded(M.FRAME_OUTLINE, M.FRAME_RADII))
    cv.guard = inset(M.rounded(M.GUARD, [8, 9, 7, 5, 6, 7, 8, 9]), M.rounded(M.GUARD_HOLE, [6, 7, 6, 4, 4, 5, 5, 6]))
    return cv


def med_sample(z, y, name):
    cv = medallion_canvas(); return cv.sample(z - MED_Z0, y - MED_Y0, getattr(cv, name))


# ------------------------------------------------------------------------------------------------ finishes
def marble(ctx, seed, relief=None, ground=None, moss=True):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    q = warp(P * .012, 1.4, seed=seed)
    vein = np.abs(fbm(q, 4, seed=seed + 1) - .5); vein2 = np.abs(fbm(q * 2.3, 3, seed=seed + 2) - .5)
    veins = np.maximum(1 - ss(.0, .028, vein), .45 * (1 - ss(.0, .02, vein2)))
    cloud = fbm(P * .02, 3, seed=seed + 3)
    grain = value(P * .9, seed + 4)
    pits = ss(.82, .93, value(P * (.8, .8, .8), seed + 5)) * ss(.4, .7, fbm(P * .03, 2, seed=seed + 6) + .15)
    streak = ss(.55, .85, fbm(warp(P, 9.0, .03, seed + 9) * (.09, .012, .09), 2, seed=seed + 7)) * ss(.45, .7, fbm(P * .02, 2, seed=seed + 8))
    cavity = 1 - ss(.5, .93, ctx.ao)
    edge = ss(.02, .08, cvx)
    a = mix(MARBLE, MARBLE_HI, .35 * ss(.4, .7, cloud))
    a = mix(a, MARBLE_VEIN, .55 * veins)
    a = a * (.96 + .08 * grain)[..., None]
    a = mix(a, MARBLE_GRIME, .3 * streak)
    a = mix(a, MARBLE_GRIME, .45 * pits)
    a = mix(a, MARBLE_GRIME, .65 * cavity)
    a = mix(a, MARBLE_HI, .25 * edge)
    gloss = .30 + .08 * (grain - .5) - .12 * pits - .1 * cavity + .08 * edge - .06 * streak
    depth = -.07 * pits + .012 * (grain - .5) - .02 * veins
    recess = cavity
    if ground is not None: recess = np.maximum(recess, ground)
    if moss: a, gloss, depth = lichen(ctx, a, gloss, depth, recess, seed + 20)
    return a, gloss, depth


def lichen(ctx, a, gloss, depth, recess, seed):
    P = ctx.P
    body = fbm(P * .06, 3, seed=seed); crust = value(P * 1.2, seed + 1); spot = fbm(P * .16, 2, seed=seed + 2)
    w = ss(.56, .66, body + .22 * recess - .08) * ss(.42, .58, spot + .18 * recess)
    w = w * (.1 + .9 * np.clip(recess * 1.4, 0, 1))
    orange = ss(.45, .6, fbm(P * .035, 2, seed=seed + 3))
    col = mix(mix(LICHEN_GG2, LICHEN_GG, crust), mix(LICHEN_OR, LICHEN_OR2, crust), orange)
    rim = w * (1 - ss(.25, .6, w))
    a = mix(a, col, .92 * ss(.15, .45, w)); a = mix(a, col * .7, .4 * rim)
    gloss = gloss * (1 - .7 * w) + .12 * w
    depth = depth + .09 * w * (.6 + .4 * crust)
    return a, gloss, depth


def iron(ctx, seed, rub=1.0):
    """Wrought iron: hammered, mottled grey-black with a warm cast, rust settled in the crevices, every convex edge
    rubbed to a lighter worn iron by hands (round 2: visible at 1.5 m)."""
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 2.0 * ctx.ss)       # round 2: wider rubbed bands, readable at 1.5 m
    ham = value(P * .35, seed); ham2 = value(P * .9, seed + 1)
    t = fbm(P * .025, 3, seed=seed + 2); mott = fbm(P * .012, 3, seed=seed + 6)
    cavity = 1 - ss(.5, .92, ctx.ao)
    edge = ss(.012, .05, cvx) * (.55 + .45 * ss(.35, .65, fbm(P * .04, 2, seed=seed + 3) + .2)) * rub
    rust = ss(.66, .82, t + .5 * cavity) * ss(.5, .72, fbm(P * .3, 2, seed=seed + 4) + .2 * cavity)
    crev = cavity * ss(.35, .6, fbm(P * .08, 2, seed=seed + 5))             # rust in the crevices
    a = IRON * (.78 + .44 * mott + .2 * (ham - .5))[..., None]
    a = mix(a, mix(RUST, RUST2, ham2), np.clip(.5 * rust + .55 * crev, 0, .75))
    a = mix(a, IRON * .5, .4 * cavity)
    a = mix(a, IRON_RUB, np.clip(.85 * edge, 0, 1)); a = mix(a, IRON_HI, np.clip(.4 * edge * edge, 0, 1))
    gloss = .30 + .07 * (ham - .5) - .15 * rust - .1 * crev + .25 * np.clip(edge, 0, 1) - .08 * cavity
    depth = .05 * (ham - .5) + .02 * (ham2 - .5) + .03 * rust + .02 * crev
    return a, gloss, depth, edge


def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    depth = np.zeros_like(x)
    if m == 'panel':
        rel = panel_sample(z, y, 'relief'); cut = panel_sample(z, y, 'cut'); ground = panel_sample(z, y, 'ground')
        deep = panel_sample(z, y, 'deep'); edge = panel_sample(z, y, 'edge')
        a, gloss, depth = marble(ctx, 11, ground=np.clip(.35 * deep + .7 * edge, 0, 1))
        a = mix(a, MARBLE_GRIME, .42 * ground)
        high = ss(.35, .95, rel)
        a = mix(a, MARBLE_HI, .38 * high)                                   # rain-washed highs, paler and cleaner
        a = mix(a, MARBLE_DEEP, .5 * cut)
        a = mix(a, MARBLE_DEEP, .45 * deep * (1 - high))
        gloss = gloss + .06 * high - .05 * cut
        depth = depth + .95 * rel - .14 * cut
    elif m in ('marble', 'marble_under', 'serration', 'port'):
        recess = None
        if m == 'serration': recess = np.full_like(x, .12)
        if m == 'port': recess = np.full_like(x, .4)
        a, gloss, depth = marble(ctx, 13 if m != 'serration' else 15, ground=recess, moss=m != 'serration')
        if m == 'port': a = mix(a, MARBLE_DEEP * .6, .55)
        if m == 'serration': a = mix(a, MARBLE_GRIME, .5)          # every groove the same even grime, no lichen
        if m == 'marble_under': a = mix(a, MARBLE_GRIME, .3)
        if m == 'marble' and nm.startswith('slide.f'):
            face = ss(.9, .98, np.abs(n[..., 0]))
            top = ss(.9, .98, n[..., 1]) * (np.abs(x) < 17.5)
            for cv, mask, u, v in ((sprig_canvas(), face * ((x < 0).mean() > .5), z - SU0, y - SV0), (top_canvas(), top, z - TU0, x - TX0)):
                if mask.max() <= 0: continue
                r = cv.sample(u, v, cv.relief) * mask
                halo = cv.sample(u, v, cv.halo) * mask * (1 - ss(.05, .4, r))      # grime settled round the carving
                a = mix(a, MARBLE_GRIME, .5 * halo); a = mix(a, MARBLE_HI, .45 * ss(.3, .9, r))
                gloss = gloss - .06 * halo; depth = depth + .6 * r
    elif m in ('iron', 'iron_bright', 'iron_finial', 'iron_plate'):
        a, gloss, depth, edge = iron(ctx, {'iron': 21, 'iron_bright': 23, 'iron_finial': 25, 'iron_plate': 27}[m],
                                     rub={'iron': 1.25, 'iron_plate': 1.3}.get(m, 1.4))
        if m == 'iron_finial':          # gate finials: high points rubbed bright by hands
            cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss); hi = ss(.006, .03, cvx)
            a = mix(a, IRON_RUB, .3); a = mix(a, IRON_HI, .75 * hi); gloss = gloss + .25 * hi + .05
        if m == 'iron_bright':
            a = mix(a, IRON_RUB, .25); gloss = gloss + .05
        if nm.startswith(('frame.core', 'guard')):          # round 2: rubbed band along the side outlines
            cv = frame_edge_canvas(); d = cv.sample(z - FE_Z0, y - FE_Y0, cv.frame if nm.startswith('frame') else cv.guard)
            side = ss(.9, .98, np.abs(n[..., 0]))
            brk = ss(.3, .62, fbm(P * (.05, .05, .05), 3, seed=29) + .15 * value(P * .5, 30))
            band = side * (d > 0) * (1 - ss(3.0, 5.6, d)) * (.3 + .7 * brk)     # the flat starts ~2.2 mm in (bevel)
            a = mix(a, IRON_RUB, .8 * band); a = mix(a, IRON_HI, .35 * band * band)
            gloss = gloss + .2 * band
        if nm.startswith('frame.core'):
            dz = (np.abs(x) > M.FRAME_HW - .6) & (z > DU0) & (z < DU0 + DW) & (y > DV0) & (y < DV0 + DH)
            side = ss(.9, .98, np.abs(n[..., 0])) * dz
            if side.max() > 0:
                cv = scroll_canvas(); r = cv.sample(z - DU0, y - DV0, cv.relief) * side
                hi = ss(.4, .95, r)
                a = mix(a, IRON_RUB, .55 * hi); a = mix(a, IRON * .45, .6 * ss(.0, .25, r) * (1 - ss(.25, .5, r)))
                gloss = gloss + .18 * hi; depth = depth + .55 * r
    elif m == 'slate':
        P2 = P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
        face = ss(.85, .97, np.abs(n[..., 0]))
        u1 = (z + y) / 2.6; u2 = (z - y) / 2.6                         # chiselled cross-hatch, 1.84 mm pitch each way
        g1 = 1 - ss(.0, .16, np.abs(u1 - np.round(u1))); g2 = 1 - ss(.0, .16, np.abs(u2 - np.round(u2)))
        # plain margin round the hatched field (distance to the panel outline in (z, y))
        cv = slate_canvas(); inset = cv.sample(z - SL_Z0, y - SL_Y0, cv.inset)
        field = ss(4.3, 4.9, inset); groove = (1 - ss(.25, .6, np.abs(inset - 3.5))) * face
        outer = face * (np.abs(x) > 28.0)                                   # the outside face of each tablet
        disk = med_sample(z, y, 'disk') * outer
        hatch = np.maximum(g1, g2) * face * ss(.92, .99, np.abs(n[..., 0])) * field * (1 - disk)
        strata = value(P2 * (.05, .6, .05), 31)
        mott = fbm(P2 * .04, 3, seed=33)
        chip = ss(.03, .09, cvx) * ss(.45, .7, fbm(P2 * .07, 2, seed=35) + .15)
        a = SLATE * (.85 + .25 * mott + .08 * strata)[..., None]
        margin = face * (1 - field) * (1 - groove)
        a = mix(a, SLATE_CUT, .7 * hatch); a = mix(a, SLATE * 1.25, .45 * margin); a = mix(a, SLATE_CUT * .7, .85 * groove); a = mix(a, SLATE_CHIP, .7 * chip)
        gloss = .34 - .12 * hatch - .1 * chip + .05 * (mott - .5) + .06 * margin - .1 * groove
        depth = -.22 * hatch - .1 * chip + .02 * (strata - .5) - .35 * groove
        # round 2: the carved medallion. Chiselled highs read pale and rubbed, the sunk ground dark, outline incised
        rel = med_sample(z, y, 'relief') * outer; cut = med_sample(z, y, 'cut') * outer
        mground = med_sample(z, y, 'ground') * outer; ring = med_sample(z, y, 'ring') * outer
        high = ss(.3, .9, rel)
        a = mix(a, SLATE * 1.1, .6 * disk)
        a = mix(a, SLATE_CUT * .85, .55 * mground)
        a = mix(a, SLATE_CARVE, .8 * high); a = mix(a, SLATE_CARVE * 1.25, .35 * ss(.75, 1.0, rel) * (.5 + .5 * mott))
        a = mix(a, SLATE_CUT * .6, .8 * np.maximum(cut, ring))
        gloss = gloss + .08 * high - .08 * np.maximum(cut, ring) + .04 * disk
        depth = depth + .85 * rel - .3 * mground - .18 * cut - .3 * ring
    elif m == 'steel':
        cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss); edge = ss(.02, .08, cvx); t = fbm(P * .03, 3, seed=51)
        a = STEEL * (.85 + .3 * value(P * (1.4, 1.4, .03), 52))[..., None]; a = mix(a, RUST, .25 * ss(.6, .8, t)); a = mix(a, IRON_HI, .4 * edge)
        gloss = .42 + .2 * edge; depth = np.zeros_like(x)
    elif m == 'magsteel':
        a, gloss, depth, _ = iron(ctx, 55, rub=.7); a = mix(a, STEEL, .4)
    elif m == 'brass':
        a = np.broadcast_to(BRASS_DULL, P.shape).copy(); gloss = np.full_like(x, .35)
    else:   # bore, cavity
        a = np.broadcast_to(IRON * .35, P.shape).copy(); gloss = np.full_like(x, .2)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .8), height=(np.asarray(depth) * .001).astype(np.float32),
                metallic=metallic(c))


def preview(out):
    """Flat pictures of the carving canvases (relief bright, cut dark, ground grey), with the 3 m and 6 m pixel sizes."""
    from PIL import Image
    import os
    os.makedirs(out, exist_ok=True)

    def save(cv, name, scale=1.0):
        img = .35 + .6 * cv.relief
        if hasattr(cv, 'cut'): img = img * (1 - .6 * cv.cut)
        im = Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1'))
        im.save(os.path.join(out, name + '.png'))
        # the panel is 179 x 37 world mm; at 3 m the gun is ~150 px for 328 mm -> ~0.46 px per world mm
        for metres, k in ((1.5, .92), (3, .46), (6, .23)):
            w = max(1, int(cv.relief.shape[1] / cv.ppm * .55 * k)); h = max(1, int(cv.relief.shape[0] / cv.ppm * .55 * k))
            small = im.resize((w, h), Image.LANCZOS).resize((w * 8, h * 8), Image.NEAREST); small.save(os.path.join(out, '%s-%gm.png' % (name, metres)))
    save(panel_canvas(), 'panel'); save(top_canvas(), 'top'); save(sprig_canvas(), 'sprig'); save(scroll_canvas(), 'scrolls'); save(medallion_canvas(), 'medallion')
