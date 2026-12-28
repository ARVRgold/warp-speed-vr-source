"""PALLBEARER paint: a coffin-maker's pump gun.

Black coffin lacquer, crazed and scuffed, on the stock, grip and fore-end; tarnished-brass coffin hardware
(studs, swing-bail handles, butt plate, finial); the two receiver escutcheons carry raised repoussé of drooping
lilies and thorned briar running front to back, rubbed bright on the highs, with plum lining-silk colour only in
the deepest ground. Dark gunmetal barrel and tubes, verdigris where steel meets brass. No lettering anywhere.
"""
from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import pump12_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

LACQUER = srgb('#100e11')
LACQUER_SCUFF = srgb('#2c282c')
CRAZE = srgb('#3b3437')
WOOD_UNDER = srgb('#3d2519')
WOOD_PALM = srgb('#24140e')
BRASS = srgb('#a8894b')
BRASS_BRIGHT = srgb('#e6c97f')
BRASS_TARN = srgb('#57452a')
BRASS_DEEP = srgb('#1e170e')
VERDI = srgb('#4b8670')
VERDI_PALE = srgb('#86b8a0')
PLUM = srgb('#45163a')
PLUM_DEEP = srgb('#260a20')
GUNMETAL = srgb('#2a2e33')
GUN_DARK = srgb('#141619')
GUN_EDGE = srgb('#727880')
RUST = srgb('#4a2c20')
HULL = srgb('#3d1418')


def metallic(chart):
    m = chart.material
    if m in ('brass', 'plate', 'cartouche', 'shellbrass'): return .8
    if m in ('rec', 'steel', 'steel_dark', 'barrel', 'tube', 'boltsteel'): return .6
    if m in ('cavity', 'rec_in'): return .3
    return 0.


def spline(points, n_per_mm=1.5):
    p = np.asarray(points, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return CubicSpline(s, p, axis=0, bc_type='natural')(np.linspace(0, s[-1], max(6, int(s[-1] * n_per_mm))))


def _rot(v, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])


# ------------------------------------------------------------------------------------------------ escutcheon repoussé
U0, V0 = -60.0, 29.0          # canvas origin in model (z, y) mm
CW, CH, PPM = 224.0, 64.0, 10.0


def briar(cv, pts, w, rng, thorn=2.6, pitch=5.5, phase=0):
    path = spline(pts); cv.stroke(path, np.full(len(path), w, np.float32))
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]
    for k, d in enumerate(np.arange(pitch * .6, s[-1] - 2, pitch)):
        i = int(np.searchsorted(s, d)); i = min(max(i, 1), len(path) - 2)
        t = path[i + 1] - path[i - 1]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]) * (1 if (k + phase) % 2 else -1)
        L = thorn * rng.uniform(.8, 1.15); tip = path[i] + n * (w + L) - t * L * .55
        cv.stroke(np.array([path[i] + t * .5, path[i] + n * w * .8, tip], np.float32), np.array([w * .95, w * .55, .04], np.float32))
    return path


def bezier(p0, p1, p2, p3, n=60):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def lily(cv, base, calyx, top, size, lean=0.0):
    """A drooping trumpet lily: the stem rises from the briar, arcs over in a shepherd's crook and hangs the bloom
    mouth-down, petals recurved, stamens trailing."""
    b, c = np.asarray(base, float), np.asarray(calyx, float); dx = c[0] - b[0]
    stem = bezier(b, (b[0] + .1 * dx, top), (c[0] - .05 * dx, top + 1.5), c)
    cv.stroke(stem, np.linspace(1.0, .7, len(stem)).astype(np.float32) * min(size, 1.15))
    down = _rot(np.array([0.0, -1.0]), lean)
    cv.stroke(np.array([c, c + down * 2.6 * size], np.float32), np.array([1.0, 1.45], np.float32) * size)   # the tube
    throat = c + down * 2.6 * size
    for a, L, wmax in ((-44, 8.0, 1.3), (-24, 9.8, 1.55), (-8, 10.6, 1.65), (8, 10.6, 1.65), (24, 9.8, 1.55), (44, 8.0, 1.3)):
        d = _rot(down, a); side = np.sign(a)
        mid = throat + d * L * .55 * size
        tip = throat + d * L * size
        curl = tip + _rot(d, 105 * side) * 2.2 * size
        p = spline([throat, mid, tip, curl], 3.0)
        w = np.interp(np.linspace(0, 1, len(p)), [0, .45, .8, 1], [.6, wmax, .75, .15]) * size
        cv.stroke(p, w.astype(np.float32))
        cv.line(spline([throat + d * 1.5 * size, mid, tip], 3.0), .12 * size, 'cut')    # petal midrib
    for a, L in ((-10, 13.0), (0, 14.5), (10, 13.0)):                               # stamens with anthers
        d = _rot(down, a); e = throat + d * L * size
        cv.stroke(np.array([throat + d * 3 * size, e], np.float32), np.array([.28, .22], np.float32) * size); cv.dot(e, .75 * size)


def bud(cv, base, tip_pt, top, size):
    b, t = np.asarray(base, float), np.asarray(tip_pt, float); dx = t[0] - b[0]
    p = bezier(b, (b[0] + .15 * dx, top), (t[0] - .1 * dx, top + 1), t, 40)
    cv.stroke(p, np.full(len(p), .7, np.float32) * size)
    d = p[-1] - p[-4]; d /= np.linalg.norm(d)
    cv.stroke(np.array([p[-1], p[-1] + d * 3.5 * size, p[-1] + d * 7.5 * size], np.float32), np.array([.8, 1.6, .25], np.float32) * size)
    cv.line(np.array([p[-1] + d * 1.2 * size, p[-1] + d * 6.5 * size]), .1 * size, 'cut')


def leaf(cv, base, pts, w):
    p = spline([base, *pts], 2.0)
    cv.stroke(p, np.interp(np.linspace(0, 1, len(p)), [0, .3, .7, 1], [.4, w, w * .8, .1]).astype(np.float32))
    cv.line(p[3:-4], .13, 'cut')


def tendril(cv, start, centre, r, turns, rng, w=.55):
    """A briar shoot that leaves the stem at `start` and curls round `centre`, with thorns."""
    s = np.asarray(start, float); c = np.asarray(centre, float); v = s - c
    a0 = np.arctan2(v[1], v[0]); rho0 = max(np.linalg.norm(v), r); dirn = rng.choice((-1, 1))
    t = np.linspace(0, 1, 70); th = a0 + dirn * 2 * np.pi * turns * t; rho = rho0 + (r * .28 - rho0) * (1 - (1 - t) ** 1.6)
    p = np.stack([c[0] + rho * np.cos(th), c[1] + rho * np.sin(th)], 1)
    cv.stroke(p, np.linspace(w, .22, len(p)).astype(np.float32))
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for k, dd in enumerate(np.arange(2.2, seg[-1] * .7, 3.0)):
        i = int(np.searchsorted(seg, dd)); i = min(max(i, 1), len(p) - 2)
        tg = p[i + 1] - p[i - 1]; tg /= np.linalg.norm(tg); nn = np.array([-tg[1], tg[0]]) * (1 if k % 2 else -1)
        ww = np.interp(dd, seg, np.linspace(w, .22, len(p)))
        cv.stroke(np.array([p[i], p[i] + nn * (ww + 1.4) - tg * .9], np.float32), np.array([ww * .9, .04], np.float32))


# Layouts in canvas mm (u = z + 60, v = y - 29). Right plate: rear block u 4..126 (full height), under-port strip
# u 126..220, v 4..26. Left plate: u 4..220, v 4..60.
RIGHT = dict(
    briar=[[(8, 30), (30, 40), (56, 22), (82, 36), (104, 26), (124, 15), (152, 12), (184, 17), (216, 13)]],
    lilies=[((30, 40), (52, 36), 55, 1.6, -6), ((82, 36), (104, 40), 56, 1.55, 5)],
    buds=[],
    leaves=[((56, 22), [(48, 14), (36, 9), (26, 10)], 2.0), ((104, 26), [(112, 18), (120, 9)], 1.8), ((8, 30), [(10, 42), (18, 50)], 1.8),
            ((124, 15), [(134, 20), (142, 22)], 1.4), ((216, 13), [(208, 7), (196, 6)], 1.3)])
LEFT = dict(
    briar=[[(8, 28), (34, 18), (64, 32), (94, 19), (126, 33), (156, 20), (188, 33), (216, 24)]],
    lilies=[((34, 18), (56, 41), 57, 1.6, -6), ((94, 19), (116, 40), 58, 1.6, 5), ((156, 20), (178, 41), 57, 1.6, -4)],
    buds=[((64, 32), (82, 44), 55, .9), ((126, 33), (142, 46), 56, .9), ((188, 33), (206, 46), 55, .9)],
    leaves=[((64, 32), [(70, 22), (82, 12), (94, 8)], 2.0), ((126, 33), [(132, 22), (144, 12), (156, 9)], 2.0),
            ((188, 33), [(194, 22), (204, 13), (214, 10)], 1.9), ((34, 18), [(24, 10), (12, 9)], 1.8), ((8, 28), [(10, 42), (16, 52)], 1.8)])


@lru_cache(maxsize=None)
def plate_canvas(side):
    cv = E.Canvas(CW, CH, ppm=PPM)
    outline_model = M.F(M.PLATE_R, M.PLATE_R_RADII) if side > 0 else M.F(M.PLATE_L, 3.0)
    outline = np.asarray(outline_model, float) - (U0, V0)
    filled = E.polygon_mask(cv, outline)
    inset = (distance_transform_edt(filled) / PPM).astype(np.float32); outside = (distance_transform_edt(~filled) / PPM).astype(np.float32)
    cv.sdist = inset - outside
    lay = RIGHT if side > 0 else LEFT; rng = np.random.default_rng(7 if side > 0 else 11)
    for b in lay['briar']: briar(cv, b, 1.15, rng, thorn=2.8)
    for base, calyx, top, size, lean in lay['lilies']: lily(cv, base, calyx, top, size, lean)
    for base, tip, top, size in lay['buds']: bud(cv, base, tip, top, size)
    for base, pts, w in lay['leaves']: leaf(cv, base, pts, w)
    # fill the open ground with curling thorned shoots, largest gap first (how a chaser fills a field)
    room = inset - 4.3
    for _ in range(90):
        orn = cv.inside > 0
        gap, idx = distance_transform_edt(~orn, return_indices=True)
        free = np.minimum(gap / PPM, room)
        j = np.unravel_index(np.argmax(free), free.shape); g = free[j]
        if g < 2.5: break
        c = np.array([cv.xs[j[1]], cv.ys[j[0]]]); s = np.array([cv.xs[idx[1][j]], cv.ys[idx[0][j]]])
        r = g * .8; c2 = c + (c - s) / max(np.linalg.norm(c - s), 1e-6) * (g * .1)
        tendril(cv, s, c2, r, rng.uniform(.9, 1.3), rng, w=float(np.clip(.25 * g, .45, .85)))
    field = ss(3.6, 4.1, inset)
    dome = ss(-.05, 1.0, cv.inside) ** .8
    relief = dome * field
    bead = E.Canvas(CW, CH, ppm=PPM)                                              # the beaded border, its own canvas
    border = S.offset(S.ccw(S.densify(outline, .5)), -2.5)
    E.beads(bead, np.vstack([border, border[:1]]), .65, 1.75)
    relief = np.maximum(relief, ss(-.05, .65, bead.inside) ** .8 * ss(1.4, 1.7, inset))
    cv.rim = ss(.15, .45, inset) * (1 - ss(1.25, 1.6, inset))
    cv.relief = relief
    cv.cut *= field
    orn = relief > .04
    gap = (distance_transform_edt(~orn) / PPM).astype(np.float32)
    cv.ground = ss(.2, .45, inset) * (1 - cv.rim) * (1 - ss(.0, .25, relief))
    cv.deep = cv.ground * field * ss(.9, 2.0, gap)                 # plum only in the deepest pockets of the ground
    X, Y = cv.grid(); rng2 = np.random.default_rng(5 + side)
    cv.punch = (gaussian_filter(rng2.random(X.shape).astype(np.float32), .7) > .53).astype(np.float32)   # chased matting punch
    return cv


def plate_sample(side, z, y, name):
    cv = plate_canvas(side); return cv.sample(z - U0, y - V0, getattr(cv, name))


# ------------------------------------------------------------------------------------------------ stock: coffin lid + cartouche
SU0, SV0, SW, SH = -450.0, -115.0, 400.0, 230.0    # covers the whole stock (z -450..-50), so no flank samples off the canvas


@lru_cache(maxsize=None)
def stock_canvas():
    """Signed distance (mm, + inside) to the coffin-lid outline on the stock flanks, in model (z, y)."""
    cv = E.Canvas(SW, SH, ppm=5.0)
    outline = np.asarray(M.coffin_outline(), float) - (SU0, SV0)
    filled = E.polygon_mask(cv, outline)
    cv.sdist = ((distance_transform_edt(filled) - distance_transform_edt(~filled)) / cv.ppm).astype(np.float32)
    return cv


CA_W, CA_H, CA_PPM = 2 * M.CART_A + 4.0, 2 * M.CART_B + 4.0, 10.0
CART = dict(
    briar=[(0, -25.5), (-12, -25), (-26, -21.5), (-40, -14), (-49, -3), (-48, 9), (-39, 18), (-25, 23.5), (-10, 25.5), (0, 25.8)],
    lilies=[((-39, 18), (-25, 12.5), 29.0, 1.12, -10), ((0, 25.6), (0, 12.0), 26.0, 1.25, 0)],
    buds=[((-40, -14), (-31, -2), -7.0, .8)],
    leaves=[((-49, -3), [(-44, -10), (-36, -15), (-29, -14)], 1.9), ((-39, 18), [(-46, 16), (-52, 9)], 1.5), ((-26, -21.5), [(-21, -15), (-16, -12)], 1.4)])


@lru_cache(maxsize=None)
def cart_canvas():
    """The stock cartouche: a beaded rim round a field of two drooping lilies on a thorned briar wreath, mirror-symmetric
    about its short axis, so both flanks read the same. Canvas in the cartouche's own frame, origin at its lower rear."""
    cv = E.Canvas(CA_W, CA_H, ppm=CA_PPM)
    ox, oy = CA_W / 2, CA_H / 2
    outline = np.asarray(M.cartouche_local(), float) + (ox, oy)
    filled = E.polygon_mask(cv, outline)
    inset = (distance_transform_edt(filled) / CA_PPM).astype(np.float32); outside = (distance_transform_edt(~filled) / CA_PPM).astype(np.float32)
    cv.sdist = inset - outside
    rng = np.random.default_rng(23); o = np.array([ox, oy])
    sh = lambda pts: [tuple(np.asarray(q, float) + o) for q in pts]  # noqa: E731
    briar(cv, sh(CART['briar']), 1.25, rng, thorn=2.9, pitch=6.0)
    for base, calyx, top, size, lean in CART['lilies']: lily(cv, np.add(base, o), np.add(calyx, o), top + oy, size, lean)
    for base, tip, top, size in CART['buds']: bud(cv, np.add(base, o), np.add(tip, o), top + oy, size)
    for base, pts, w in CART['leaves']: leaf(cv, np.add(base, o), sh(pts), w)
    X, _ = cv.grid(); u = X - ox
    room = np.minimum(inset - 5.6, -u - .7)                    # fill the rear half only; the front half is its mirror
    for _ in range(60):
        orn = cv.inside > 0
        gap, idx = distance_transform_edt(~orn, return_indices=True)
        free = np.minimum(gap / CA_PPM, room)
        j = np.unravel_index(np.argmax(free), free.shape); g = free[j]
        if g < 2.6: break
        c = np.array([cv.xs[j[1]], cv.ys[j[0]]]); s0 = np.array([cv.xs[idx[1][j]], cv.ys[idx[0][j]]])
        r = g * .8; c2 = c + (c - s0) / max(np.linalg.norm(c - s0), 1e-6) * (g * .1)
        tendril(cv, s0, c2, r, rng.uniform(.9, 1.3), rng, w=float(np.clip(.25 * g, .5, .9)))
    cv.inside = np.maximum(cv.inside, cv.inside[:, ::-1]); cv.cut = np.maximum(cv.cut, cv.cut[:, ::-1])
    field = ss(5.2, 5.8, inset)
    relief = ss(-.05, 1.0, cv.inside) ** .8 * field
    bead = E.Canvas(CA_W, CA_H, ppm=CA_PPM)                    # a bold pearl border that reads across a room
    border = S.offset(S.ccw(S.densify(outline, .5)), -3.3)
    E.beads(bead, np.vstack([border, border[:1]]), 1.05, 2.7)
    bead.inside = np.maximum(bead.inside, bead.inside[:, ::-1])
    relief = np.maximum(relief, ss(-.05, .9, bead.inside) ** .8 * ss(1.9, 2.2, inset))
    cv.rim = ss(.15, .45, inset) * (1 - ss(1.6, 2.0, inset))
    cv.relief = relief
    cv.cut *= field
    orn = relief > .04
    gap = (distance_transform_edt(~orn) / CA_PPM).astype(np.float32)
    cv.ground = ss(.2, .45, inset) * (1 - cv.rim) * (1 - ss(.0, .25, relief))
    cv.deep = cv.ground * field * ss(.9, 2.0, gap)
    Xg, Yg = cv.grid(); rng2 = np.random.default_rng(29)
    cv.punch = (gaussian_filter(rng2.random(Xg.shape).astype(np.float32), .7) > .53).astype(np.float32)
    cv.punch = np.maximum(cv.punch, cv.punch[:, ::-1])
    return cv


def cart_sample(z, y, name):
    cv = cart_canvas(); u, v = M.model_to_cart(z, y); return cv.sample(u + CA_W / 2, v + CA_H / 2, getattr(cv, name))


# ------------------------------------------------------------------------------------------------ fore-end: carved briar
FU0, FV0, FW, FH = 270.0, 0.0, 200.0, 72.0


@lru_cache(maxsize=None)
def fore_canvas():
    """A thorned briar carved low in the fore-end lacquer, winding under each coffin handle and putting out a leaf or a
    bud in every bay. Model (z, y) on the flanks."""
    cv = E.Canvas(FW, FH, ppm=8.0); rng = np.random.default_rng(43)
    zz = np.arange(296.0, 449.0, 8.0); yy = 35.0 + 7.5 * np.sin(np.pi * (zz - 282.0) / 40.0)
    briar(cv, [(z - FU0, y - FV0) for z, y in zip(zz, yy)], .9, rng, thorn=2.1, pitch=5.2)
    o = np.array([FU0, FV0])
    for base, pts, w in (((302, 42.5), [(308, 48), (316, 51)], 1.5), ((342, 27.5), [(348, 22), (356, 19)], 1.5),
                         ((382, 42.5), [(388, 48), (396, 51)], 1.5), ((422, 27.5), [(428, 22), (436, 19)], 1.5),
                         ((302, 42.5), [(296, 37), (293, 31)], 1.1), ((382, 42.5), [(376, 37), (372, 31)], 1.1)):
        leaf(cv, np.subtract(base, o), [tuple(np.subtract(q, o)) for q in pts], w)
    for base, tip in (((342, 27.5), (334, 18)), ((422, 27.5), (414, 18)), ((446, 36.5), (452, 46))):
        bud(cv, np.subtract(base, o), np.subtract(tip, o), tip[1] - FV0 + 2.0, .6)
    cv.relief = ss(-.05, .75, cv.inside) ** .8
    return cv


def fore_sample(z, y, name):
    cv = fore_canvas(); return cv.sample(z - FU0, y - FV0, getattr(cv, name))


def lacquer(ctx, a_seed, palm=None):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    big = fbm(P * .018, 3, seed=a_seed)
    c1 = np.abs(fbm(P * (.11, .11, .07), 3, seed=a_seed + 1) - .5)
    c2 = np.abs(fbm(P * (.26, .26, .2), 2, seed=a_seed + 2) - .5)
    craze = np.maximum(1 - ss(.0, .022, c1), .7 * (1 - ss(.0, .016, c2))) * ss(.45, .7, big + .1)
    streak = value(P * (.7, .7, .035), a_seed + 4) * value(P * (.18, .18, .01), a_seed + 5)
    scuff = ss(.32, .5, streak) * ss(.4, .7, fbm(P * .03, 2, seed=a_seed + 6))
    edge = ss(.02, .07, cvx) * ss(.45, .7, fbm(P * .05, 3, seed=a_seed + 7) + .2)
    cavity = 1 - ss(.5, .92, ctx.ao)
    a = mix(LACQUER, LACQUER_SCUFF, .55 * scuff)
    a = mix(a, CRAZE, .22 * craze)
    a = mix(a, WOOD_UNDER, .85 * edge)
    a = mix(a, LACQUER * .6, .6 * cavity)
    gloss = .72 - .28 * scuff - .25 * craze - .35 * edge - .1 * cavity + .04 * (big - .5)
    depth = -.035 * craze - .012 * scuff - .04 * edge
    if palm is not None:
        a = mix(a, WOOD_PALM, .75 * palm); gloss = gloss * (1 - palm) + .58 * palm
    return a, gloss, depth


def brass(ctx, seed, wear=0.0):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    t = fbm(P * .05, 3, seed=seed); g = value(P * .8, seed + 3)
    cavity = 1 - ss(.45, .9, ctx.ao)
    hi = np.clip(ss(.01, .06, cvx) + wear, 0, 1)
    tarn = ss(.35, .7, t) * (1 - .7 * hi)
    a = mix(BRASS, BRASS_TARN, .75 * tarn)
    a = mix(a, BRASS_BRIGHT, .7 * hi)
    verd = cavity * ss(.35, .65, t + .25 * (g - .5))
    a = mix(a, BRASS_DEEP, .55 * cavity)
    a = mix(a, mix(VERDI, VERDI_PALE, g), .8 * verd)
    gloss = .5 + .25 * hi - .2 * tarn - .3 * verd
    depth = .015 * (g - .5) + .05 * verd
    return a, gloss, depth


def steel(ctx, tone, seed):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = value(P * (1.6, 1.6, .03), seed); t = fbm(P * .03, 3, seed=seed + 1)
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx)
    a = tone * (.85 + .3 * brush)[..., None]
    a = mix(a, GUN_DARK, .5 * cavity + .2 * t)
    a = mix(a, RUST, .35 * cavity * ss(.55, .8, t))
    a = mix(a, GUN_EDGE, .55 * edge)
    gloss = .45 + .15 * brush + .2 * edge - .15 * cavity
    depth = .006 * (brush - .5)
    return a, gloss, depth


def verdigris_band(ctx, a, gloss, near):
    """Copper salts creeping onto steel where it meets brass (near: 0..1)."""
    g = fbm(ctx.P * .25, 3, seed=401)
    v = near * ss(.35, .6, g)
    v = v * ss(.45, .7, value(ctx.P * 1.3, 403))          # broken into specks, not a band
    return mix(a, mix(VERDI * .7, VERDI, g), .8 * v), gloss * (1 - v) + .15 * v, v


def band(z, z0, z1, w): return ss(z0 - w, z0, z) * (1 - ss(z1, z1 + w, z))


def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    depth = np.zeros_like(x)
    if m == 'lacquer':
        if nm.startswith('stock'):
            cv = stock_canvas(); d = cv.sample(z - SU0, y - SV0, cv.sdist)
            flank = ss(.8, .95, np.abs(n[..., 0]))
            a, gloss, depth = lacquer(ctx, 31)
            # the coffin lid: a sunken bevel line on the coffin outline, the lid field inside it raised, its edge catching light
            groove = (1 - ss(.55, 1.05, np.abs(d))) * flank
            lid = ss(.9, 2.4, d) * flank
            lip = (ss(.9, 1.4, d) - ss(1.6, 2.6, d)) * flank
            a = mix(a, LACQUER * .35, .85 * groove); a = mix(a, LACQUER_SCUFF, .35 * lip); gloss = gloss - .22 * groove + .08 * lip
            depth = depth - .45 * groove + .25 * lid
            toe = (1 - ss(-60, -10, y)) * ss(.3, .7, fbm(P * .04, 2, seed=77))
            a = mix(a, LACQUER_SCUFF, .3 * toe)
        elif nm.startswith('grip'):
            palm = np.exp(-((y + 55) / 30) ** 2) * ss(.3, .9, np.abs(n[..., 0])) * ss(.4, .7, fbm(P * .06, 2, seed=91) + .2)
            a, gloss, depth = lacquer(ctx, 37, palm=.6 * palm)
        else:   # fore-end: worn where the support hand rides, bevel lines at both flanges, a carved briar between the handles
            hold = np.exp(-((z - 362) / 55) ** 2) * ss(-.2, .6, -n[..., 1] + .3) * ss(.35, .75, fbm(P * .05, 2, seed=93) + .15)
            a, gloss, depth = lacquer(ctx, 41, palm=.55 * hold)
            ring = np.zeros_like(z)
            for zc in (M.FORE_Z[0] + 14.0, M.FORE_Z[1] - 14.0):
                ring = np.maximum(ring, 1 - ss(.5, 1.1, np.abs(z - zc)))
            a = mix(a, LACQUER * .35, .8 * ring); depth = depth - .35 * ring; gloss = gloss - .15 * ring
            side = ss(.5, .75, np.abs(n[..., 0]))
            rel = fore_sample(z, y, 'relief') * side
            high = ss(.55, .95, rel) * ss(.3, .7, fbm(P * .09, 2, seed=97) + .25)
            a = mix(a, LACQUER * .5, .5 * ss(.0, .3, rel) * (1 - ss(.3, .6, rel)))     # dark carved edges
            a = mix(a, WOOD_UNDER, .7 * high); gloss = gloss - .18 * high
            depth = depth + .4 * rel
    elif m == 'cartouche':
        a, gloss, depth = brass(ctx, 65)
        x1 = M.cartouche_xs()[1]
        face = ss(.85, .97, np.abs(n[..., 0])) * ss(x1 - .5, x1 - .15, np.abs(x))
        smp = lambda k: cart_sample(z, y, k) * face  # noqa: E731
        rel, rim, cut, ground, deep, punch = (smp(k) for k in ('relief', 'rim', 'cut', 'ground', 'deep', 'punch'))
        t = fbm(P * .06, 3, seed=69)
        tarn = ss(.4, .7, t)
        high = ss(.45, .95, rel)
        a = mix(a, mix(BRASS, BRASS_TARN, .5 * tarn), ss(.05, .3, rel))
        a = mix(a, BRASS_BRIGHT, .85 * high * (1 - .3 * tarn))
        a = mix(a, BRASS_BRIGHT, .6 * rim)
        a = mix(a, mix(BRASS_TARN, BRASS_DEEP, .5) * (.8 + .4 * punch)[..., None], .85 * ground)
        a = mix(a, mix(PLUM, PLUM_DEEP, punch), .9 * deep)
        a = mix(a, BRASS_DEEP, .7 * cut)
        gloss = gloss * (1 - face) + face * (.32 + .45 * high + .25 * rim - .1 * ground - .15 * punch * ground)
        depth = depth + face * (.8 * rel + .3 * rim - .35 * ground - .1 * deep - .12 * cut - .04 * punch * ground)
    elif m == 'plate':
        side = 1 if x.mean() > 0 else -1
        a, gloss, depth = brass(ctx, 61)
        face = ss(.85, .97, np.abs(n[..., 0])) * ss(22.4, 22.9, np.abs(x))
        rel = plate_sample(side, z, y, 'relief') * face; rim = plate_sample(side, z, y, 'rim') * face
        cut = plate_sample(side, z, y, 'cut') * face; ground = plate_sample(side, z, y, 'ground') * face
        deep = plate_sample(side, z, y, 'deep') * face; punch = plate_sample(side, z, y, 'punch') * face
        t = fbm(P * .06, 3, seed=63)
        tarn = ss(.4, .7, t)
        high = ss(.45, .95, rel)
        a = mix(a, mix(BRASS, BRASS_TARN, .5 * tarn), ss(.05, .3, rel))
        a = mix(a, BRASS_BRIGHT, .8 * high * (1 - .35 * tarn))
        a = mix(a, BRASS_BRIGHT, .55 * rim)
        a = mix(a, mix(BRASS_TARN, BRASS_DEEP, .45) * (.8 + .4 * punch)[..., None], .8 * ground)
        a = mix(a, mix(PLUM, PLUM_DEEP, punch), .9 * deep)
        a = mix(a, BRASS_DEEP, .7 * cut)
        verd = ground * (1 - deep) * ss(.6, .8, t) * ss(.5, .75, value(P * 1.1, 67)) * (1 - ss(.0, .2, rel))
        a = mix(a, VERDI * .75, .5 * verd)
        gloss = gloss * (1 - face) + face * (.32 + .45 * high + .25 * rim - .1 * ground - .15 * punch * ground)
        depth = depth + face * (.75 * rel + .3 * rim - .35 * ground - .1 * deep - .12 * cut - .04 * punch * ground)
    elif m in ('brass', 'shellbrass'):
        wear = 0.0
        if nm.startswith('bail'): wear = .45 * ss(.2, .6, np.abs(n[..., 0]))       # hand-rubbed handle bars
        elif nm.startswith(('sstud', 'fstud', 'lug')): wear = .35 * ss(.6, .95, np.abs(n[..., 0]))
        elif nm.startswith('trigger'): wear = .4
        a, gloss, depth2 = brass(ctx, 71 if m == 'brass' else 75, wear); depth = depth + depth2
    elif m == 'hull':
        a = HULL * (.8 + .3 * value(P * .3, 81))[..., None]; gloss = np.full_like(x, .35)
    elif m == 'cavity':
        a = np.broadcast_to(GUN_DARK * .5, P.shape).copy(); gloss = np.full_like(x, .2)
    elif m == 'rec_in':
        a, gloss, depth = steel(ctx, GUN_DARK, 85)
        a = mix(a, PLUM_DEEP, .55)                       # lining-silk colour in the action's deep interior
    else:   # rec, steel, steel_dark, barrel, tube, boltsteel
        tone = {'steel': srgb('#4a4f55'), 'boltsteel': srgb('#5a5f66'), 'steel_dark': srgb('#202428')}.get(m, GUNMETAL)
        a, gloss, depth = steel(ctx, tone, {'rec': 21, 'barrel': 23, 'tube': 25}.get(m, 27))
        near = np.zeros_like(z)
        if m == 'rec':
            # verdigris creeping out from under the escutcheon edges (only on the flank faces the plates cover)
            cvr = plate_canvas(1); cvl = plate_canvas(-1)
            inside_canvas = (z > U0 + 1) & (z < U0 + CW - 1) & (y > V0 + 1) & (y < V0 + CH - 1)
            dr = cvr.sample(z - U0, y - V0, cvr.sdist); dl = cvl.sample(z - U0, y - V0, cvl.sdist)
            on_r = (x > 20.5) & (np.abs(n[..., 0]) > .7) & inside_canvas; on_l = (x < -20.5) & (np.abs(n[..., 0]) > .7) & inside_canvas
            d = np.where(on_r, dr, np.where(on_l, dl, -9.0))
            near = .5 * (1 - ss(.0, .7, -d)) * (d < .3)
        elif m == 'tube' and c.part == M.MAG:
            near = np.maximum(band(z, M.D.MAG_Z[0] + 10, M.D.MAG_Z[0] + 10, 7), band(z, M.D.MAG_Z[1] - 29, M.D.MAG_Z[1] - 29, 7))
        elif m == 'steel_dark' and nm.startswith('rib'):
            near = band(z, 748, 760, 6) * ss(.5, .9, n[..., 1])
        a, gloss, v = verdigris_band(ctx, a, gloss, near)
        depth = depth + .03 * v
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .86), height=(np.asarray(depth) * .001).astype(np.float32),
                metallic=metallic(c))


def preview(out):
    """The two escutcheon canvases as flat pictures (relief bright, ground dark, plum deep ground)."""
    from PIL import Image
    import os
    os.makedirs(out, exist_ok=True)
    for side in (1, -1):
        cv = plate_canvas(side)
        img = np.zeros((*cv.relief.shape, 3), np.float32) + np.array([.5, .4, .2])
        img = mix(img, np.array([.95, .8, .5]), cv.relief)
        img = mix(img, np.array([.1, .08, .05]), cv.ground)
        img = mix(img, np.array([.27, .08, .22]), cv.deep)
        img = mix(img, np.array([.05, .04, .03]), cv.cut)
        img = mix(img, np.array([.9, .8, .5]), cv.rim)
        img *= (cv.sdist > 0)[..., None]
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, 'plate-%s.png' % ('right' if side > 0 else 'left')))
    cv = cart_canvas()
    img = np.zeros((*cv.relief.shape, 3), np.float32) + np.array([.5, .4, .2])
    img = mix(img, np.array([.95, .8, .5]), cv.relief); img = mix(img, np.array([.1, .08, .05]), cv.ground)
    img = mix(img, np.array([.27, .08, .22]), cv.deep); img = mix(img, np.array([.05, .04, .03]), cv.cut); img = mix(img, np.array([.9, .8, .5]), cv.rim)
    img *= (cv.sdist > 0)[..., None]
    Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, 'cartouche.png'))
    cv = fore_canvas()
    img = mix(np.zeros((*cv.relief.shape, 3), np.float32) + .06, np.array([.24, .15, .1]), cv.relief)
    Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, 'fore-briar.png'))
