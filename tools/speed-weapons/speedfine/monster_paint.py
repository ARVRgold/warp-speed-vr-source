"""MIDNIGHT MONSTERS painter (0.3.1): wraps the flat posters of monster_kit over a gun and writes albedo + surface maps.

Side faces take the poster straight on, so the drawing is exact from the side and runs over part borders like a real wrap. Where a face
turns up, down, to the front or to the back, the poster is unrolled on: draw 20 to 30 mm past the silhouette and it carries over the top.
An art file may also give a `top(cv)` poster (u = z, v = x, right side of the gun up) for the faces that look up: the shooter's view.

Coat: gloss enamel (candy flake where the art asks for it) with matte brush ink on top, both with real thickness at their edges; ink wash
in the creases, dry-brushed edges, bare metal only where hands and holsters rub.
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

from . import common as C  # noqa: F401
from . import monster_geo as G
from . import monster_kit as K
from fine.noise import cells, fbm, mix, smoothstep as ss, srgb, value

#            color      gloss metal keeps (share of the old skin's relief and light-dark detail)
FINISH = dict(black=('#131216', .30, 0.0, .5), rubber=('#0c0c0e', .16, 0.0, .8), grip=('#141317', .24, 0.0, 1.0), steel=('#4a4d55', .56, .80, .6), bright=('#a2a5ab', .70, .88, .5), dark=('#1d1e23', .42, .35, .5), brass=('#c09a48', .66, .85, .5))
WEAR_METAL = srgb('#8f9298')


def rule(finish, z=None, y=None, x=None, slot=None, face=None, isl=None):
    """A quiet part: `finish` (a FINISH name, '#rrggbb' enamel, or 'art' to give the poster back) inside a box in model mm. x is |x| unless
    given as signed numbers with x=('s', lo, hi). face: 'top', 'bottom', 'side', 'front', 'back'. slot: part number(s). Later rules win."""
    return dict(finish=finish, z=z, y=y, x=x, slot=slot, face=face, isl=isl)


def select(t, r):
    m = np.ones(len(t.idx), bool); x, y, z = t.P.T
    for v, k in ((z, 'z'), (y, 'y')):
        if r[k] is not None: m &= (v >= r[k][0]) & (v <= r[k][1])
    if r['x'] is not None: q = r['x']; m &= ((x >= q[1]) & (x <= q[2])) if q[0] == 's' else ((np.abs(x) >= q[0]) & (np.abs(x) <= q[1]))
    if r['slot'] is not None: want = np.atleast_1d(r['slot']); m &= np.isin(t.slot, [i for i, k in enumerate(t.keys) if k[1] in want or '%s#%d' % k in want])
    if r['isl'] is not None: m &= np.isin(t.isl, r['isl'])
    if r['face'] is not None: m &= t.face == dict(side=0, top=1, bottom=2, front=3, back=4)[r['face']]
    return m


def unroll(t):
    """face (0 side, 1 top, 2 bottom, 3 front, 4 back), side (+1 right, -1 left) and poster coordinates u, v of every texel."""
    x, y, z = t.P.T; nx, ny, nz = t.N.T; t.face = np.where(np.abs(nx) >= .58, 0, np.where(np.abs(ny) >= np.abs(nz), np.where(ny > 0, 1, 2), np.where(nz > 0, 3, 4))).astype(np.int8); f = t.face
    t.side = np.where(f == 0, np.sign(nx), np.where(x >= 0, 1, -1)).astype(np.int8); ax = np.abs(x); bins = np.where(f <= 2, z, y); b = np.floor(bins / 5).astype(np.int64)
    key = ((t.isl.astype(np.int64) * 8 + f) * 2 + (t.side > 0)) * 4096 + (b + 2048); uq, inv = np.unique(key, return_inverse=True); w0 = np.zeros(len(uq), np.float32); np.maximum.at(w0, inv, ax); roll = np.where(f > 0, w0[inv] - ax, 0)
    t.u = z + np.where(f == 3, roll, 0) - np.where(f == 4, roll, 0); t.v = y + np.where(f == 1, roll, 0) - np.where(f == 2, roll, 0); return t


def _plates(cv, u, v, blur):
    """Poster color (linear), ink, flake, lift at texels, filtered to the texel size (blur in mm)."""
    x = (u - cv.u0) * cv.k - .5; y = (cv.v0 + cv.h - v) * cv.k - .5; c = np.array([y, x]); s = blur * cv.k; lut = srgb(np.arange(256, dtype=np.float32) / 255)
    one = lambda f: map_coordinates(gaussian_filter(f(), s, truncate=2.5), c, order=1, mode='nearest').astype(np.float32)                # noqa: E731
    jobs = [lambda i=i: lut[cv.rgb[..., i]] for i in range(3)] + [lambda a=a: a.astype(np.float32) / 255 for a in (cv.ink, cv.flake, cv.lift)]
    with ThreadPoolExecutor(3) as ex: r = list(ex.map(one, jobs))
    return np.stack(r[:3], -1), r[3], r[4], r[5]


def poster(art, t, name, seed):
    """The flat canvas for one side ('right', 'left') or the top, sized to the gun with a margin to wrap."""
    lo, hi = t.lo, t.hi; L = hi[2] - lo[2]; ppm = getattr(art, 'PPM', 8 if L > 600 else 10)
    if name == 'top': cv = K.Comic(lo[2] - 20, lo[0] - 10, L + 40, hi[0] - lo[0] + 20, art.INK, art.GROUND, ppm, seed)
    else: cv = K.Comic(lo[2] - 40, lo[1] - 30, L + 80, hi[1] - lo[1] + 75, art.INK, art.GROUND, ppm, seed)
    getattr(art, name)(cv); return cv


def paint(art, t, slots, size=G.SIZE):
    """albedo, surface (uint8, rows top down) and the slots with their new metalness."""
    n = len(t.idx); unroll(t)
    for r in getattr(art, 'FLAT', ()): t.cvx = np.where(select(t, r), 0, t.cvx)          # optional: parts whose curvature is unusable (loose layers); no edge wear there
    col = np.empty((n, 3), np.float32); ink = np.empty(n, np.float32); flake = np.empty(n, np.float32); lift = np.empty(n, np.float32); blur = .30 / t.scale; art.posters = {}
    with ThreadPoolExecutor(2) as ex: both = list(ex.map(lambda q: poster(art, t, q[1], 11 + q[0]), ((1, 'right'), (-1, 'left'))))
    for s, name, cv in ((1, 'right', both[0]), (-1, 'left', both[1])):
        art.posters[name] = cv; m = t.side == s
        for a, b in zip((col, ink, flake, lift), _plates(cv, t.u[m], t.v[m], blur)): a[m] = b
    if hasattr(art, 'top'):
        cv = poster(art, t, 'top', 13); art.posters['top'] = cv; m = (t.face == 1) & (np.abs(t.P[:, 0]) < getattr(art, 'TOP_X', 45.0))
        for a, b in zip((col, ink, flake, lift), _plates(cv, t.P[m, 2], t.P[m, 0], blur)): a[m] = b
    P = t.P; INK = srgb(art.INK)
    with ThreadPoolExecutor(5) as ex: big, fine, peel, patch, grit, dust = ex.map(lambda q: fbm(P * q[0], q[1], seed=q[2]), ((.02, 2, 3), (.22, 2, 5), (.5, 1, 8), (.06, 2, 21), (.16, 3, 31), (.035, 2, 41)))
    # enamel
    c = col * (.93 + .14 * big)[:, None]; fl, frnd, fv = cells(np.stack([t.u, t.v], -1) * 1.15, seed=9); sp = flake * ss(.55, .2, fl); c = c * (1 + sp * (1.1 * frnd - .30))[:, None]
    c = mix(c, INK * (.9 + .25 * fine)[:, None], ink); gloss = .56 - .16 * ss(.45, .9, t.N[:, 1]) + .05 * big + .08 * flake - .32 * ink - .05 * (fine - .5);      # upward faces duller: the sky would wash the color out of the shooter's view
    height = .10 * lift + .05 * ink + .012 * (peel - .5); slope = np.zeros((n, 2), np.float32); slope += ((fv + 0) * (.10 * sp * (frnd - .2))[:, None]) * (1 - ink[:, None]); metal = np.zeros(n, np.float32); quiet = np.zeros(n, bool)
    # quiet parts
    lum = t.old @ np.array([.3, .59, .11], np.float32); mean = np.bincount(t.isl, lum, t.islands) / np.maximum(np.bincount(t.isl, minlength=t.islands), 1); rel = np.clip(lum / np.maximum(mean[t.isl], 1e-3), .45, 1.9)
    for r in art.QUIET:
        m = select(t, r)
        if r['finish'] == 'art': quiet &= ~m; continue
        hexcol, g, mt, keep = FINISH[r['finish']] if r['finish'] in FINISH else (r['finish'], .62, 0.0, .15); a = srgb(hexcol) * (1 + keep * .6 * (rel[m] - 1))[:, None] * (.85 + .3 * big[m])[:, None]
        c[m] = a; gloss[m] = g + .08 * (big[m] - .5) + .15 * keep * (t.old_smooth[m] - .45); metal[m] = mt; height[m] = .012 * fine[m]; slope[m] = t.old_slope[m] * keep; quiet |= m; ink[m] = 0
    # form: ink wash in creases, dry-brushed edges, shadowed recesses
    crease = np.clip(ss(.05, .16, -t.cvx) * .7 + ss(.55, .15, t.ao) * .55, 0, 1); c = mix(c, INK, crease * np.where(quiet, .45, .8)); edge = ss(.05, .13, t.cvx) * ss(.32, .6, patch); tint = np.where(quiet[:, None], c * 2.6 + .03, c + (srgb('#ffffff') - c) * .5); c = mix(c, tint, edge * np.where(ink > .5, .10, .42))
    # wear: bare metal on edges and small chips where hands rub (art.WEAR = [((x, y, z) mm, radius mm, amount)])
    w = np.zeros(n, np.float32)
    for p, rad, amt in getattr(art, 'WEAR', ()): w = np.maximum(w, amt * np.clip(1 - np.linalg.norm(P - np.asarray(p, np.float32), axis=1) / rad, 0, 1) ** .6)
    k = grit + 2.6 * np.clip(t.cvx, 0, .16) + .24 * (w - .7) - .07 * (t.cvx < .02); on = (w > .02) * (~quiet); chip = ss(.64, .70, k) * on; lip = np.clip(ss(.59, .64, k) * on - chip, 0, 1)
    c = mix(c, WEAR_METAL * (.7 + .5 * fine)[:, None], chip); c = mix(c, c * .55, lip * .7); gloss = mix(gloss, .50, chip); height -= .14 * chip; dust = ss(.5, .8, dust) * (1 - ink) * .06; gloss -= dust; c = np.clip(c, 0, 1)
    if hasattr(art, 'finish'): c, gloss, height, metal = art.finish(t, c, gloss, height, metal, ink)
    # atlas images
    ok = np.zeros(size * size, bool); ok[t.idx] = True; ok = ok.reshape(size, size); hg = np.zeros(size * size, np.float32); hg[t.idx] = height; hg = hg.reshape(size, size); ppm = t.scale * 1.0; sl = np.zeros((size, size, 2), np.float32)
    for ax, k in ((1, 0), (0, 1)):
        f, b = np.roll(hg, -1, ax), np.roll(hg, 1, ax); fo, bo = np.roll(ok, -1, ax), np.roll(ok, 1, ax); f, b = np.where(fo, f, hg), np.where(bo, b, hg); sl[..., k] = (f - b) / np.maximum(fo.astype(np.float32) + bo, 1) * ppm
    s2 = np.clip(sl.reshape(-1, 2)[t.idx] + slope, -1.2, 1.2); nt = np.concatenate([-s2, np.ones((n, 1), np.float32)], 1); nt /= np.linalg.norm(nt, axis=1, keepdims=True); from_ = lambda a: _image(t.idx, a, ok, size)                    # noqa: E731
    lin = np.clip(c, 0, 1); alb = np.where(lin <= .0031308, lin * 12.92, 1.055 * np.maximum(lin, 1e-6) ** (1 / 2.4) - .055); ao = .25 + .75 * t.ao
    albedo = from_(np.concatenate([alb, ao[:, None]], 1)); surface = from_(np.concatenate([nt * .5 + .5, np.clip(gloss, .06, .88)[:, None]], 1))
    # metalness is per vertex: a chart is metal when most of it is a metal finish
    isl = np.bincount(t.isl, metal, t.islands) / np.maximum(np.bincount(t.isl, minlength=t.islands), 1); share = np.bincount(t.isl, metal > .01, t.islands) / np.maximum(np.bincount(t.isl, minlength=t.islands), 1); isl = np.where(share > .55, isl / np.maximum(share, 1e-3), 0)
    out = [(k, dict(d, M=isl[d['label']] if len(d['T']) else d['M'])) for k, d in slots]; t.quiet = quiet; return albedo, surface, out


def _image(idx, a, ok, size):
    im = np.zeros((size * size, a.shape[1]), np.float32); im[idx] = a; im = G.fill(im.reshape(size, size, -1), ok); return np.clip(np.round(im * 255), 0, 255).astype(np.uint8)[::-1]
