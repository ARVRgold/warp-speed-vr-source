"""MOSHPIT paint: a drum shotgun put together from the wreckage of the last basement show (original work).

Receiver and stock are clad in black pebbled speaker-cabinet tolex, torn and peeled at the edges to raw plywood, with steel
cabinet corners. The drum is a stage monitor: a blown paper cone, torn and patched, with a dented dust cap and a perished,
crumbling foam surround behind a bent and punched wire grille, in a tolex ring. Heat shield and fore-end are galvanised
crowd-barrier steel, scuffed silver by boot rubber. A coiled instrument cable is wound round the grip with its jack plug
tucked under; oxblood pyramid-stud belts are riveted along the stock, studs missing. Over everything the pit itself:
boot-tread scuffs and black rubber marks where it was kicked and trodden on, dried beer pooled in the recesses, a few
cigarette burns, and on each receiver side one big boot print pressed deep into the tolex. No lettering, numbers, logos or
maker badges anywhere; the tread blocks are plain hexagons and radial blocks.
"""
from functools import lru_cache

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import drum12_model as M
from . import drum12_art as A
from . import gl40_paint as GP
from . import drum12_datums as D
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# tolex and plywood
TOLEX = srgb('#141414')
TOLEX_HI = srgb('#2a2a29')
TOLEX_SCUFF = srgb('#4a4845')
PLY = srgb('#b49a72')
PLY_LATE = srgb('#8c7250')
PLY_DIRTY = srgb('#5e4c36')
GLUE = srgb('#7a5a2a')
DUST = srgb('#7d7566')
PRINT_DUST = srgb('#6e675b')
DUST_DARK = srgb('#5a5448')
SOOT = srgb('#1c1712')
# beer, burns
BEER = srgb('#7a5418')
BEER_DEEP = srgb('#3e2608')
BURN = srgb('#0b0806')
BURN_LIP = srgb('#5a4a3a')
# galvanised barrier steel
ZINC = srgb('#6c7074')
ZINC_DARK = srgb('#4e5154')
ZINC_SPANGLE = srgb('#868a8d')
ZINC_WHITE = srgb('#b8b8b0')
SCUFF = srgb('#d0d4d6')
RUBBER_MARK = srgb('#141312')
# steel
GUNMETAL = srgb('#26282b')
GUN_DARK = srgb('#111214')
GUN_EDGE = srgb('#8a8d92')
BLUE = srgb('#1a1f28')
RUST = srgb('#5a2f1c')
RUST_DEEP = srgb('#2e160c')
NICKEL = srgb('#9c9d99')
NICKEL_BRIGHT = srgb('#dcdcd6')
NICKEL_DARK = srgb('#3e3d3a')
BRASSY = srgb('#8a7444')
# speaker
CONE = srgb('#9a8460')
CONE_DARK = srgb('#6e5a3e')
CONE_LIGHT = srgb('#b49e78')
PATCH = srgb('#7c6040')
FOAM = srgb('#4a4238')
FOAM_DARK = srgb('#221e1a')
BAFFLE = srgb('#161616')
WIRE = srgb('#1e1f20')
# leather, cable, rubber, knob
OXBLOOD = srgb('#4c1512')
OX_DARK = srgb('#1e0807')
OX_LIGHT = srgb('#74302a')
CABLE = srgb('#0e0e0f')
RUBBER = srgb('#151514')
KNOB = srgb('#0f0f10')
HULL = srgb('#7a1612')
HEAD = srgb('#9c7a3c')


def metallic(chart):
    m = chart.material
    if m in ('corner', 'stud', 'plug', 'bead', 'handle'): return .85
    if m in ('dish', 'portframe'): return .75
    if m in ('galv',): return .6
    if m in ('steel', 'rib', 'sight', 'muzzle', 'barrel', 'boltsteel', 'neck', 'galv_in', 'grille'): return .6
    if m in ('cavity', 'rec_in', 'port'): return .3
    if m == 'pewter': return .15
    if m == 'beltring': return .2
    return 0.          # tolex, ply, cone, cab, leather, rubber, cable, pad, knob, shell


def _hash(a, b, seed):
    return np.mod(np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453, 1.0)


def _sdist(cv, poly):
    filled = E.polygon_mask(cv, poly)
    return ((distance_transform_edt(filled) - distance_transform_edt(~filled)) / cv.ppm).astype(np.float32)


def _out(a, gloss, depth, chart, lo=.06, hi=.86):
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, lo, hi), height=(np.asarray(depth) * .001).astype(np.float32), metallic=metallic(chart))


# ------------------------------------------------------------------------------------------------ the boot print (emblem)
BOOT_L = 150.0
BOOT_PAD = 6.0
BOOT_HALF = 36.0
HEEL = [(0.0, -14.0), (6.0, -21.0), (42.0, -22.5), (45.0, -20.0), (45.0, 20.0), (42.0, 22.5), (6.0, 21.0), (0.0, 14.0)]
HEEL_R = [6.0, 8.0, 5.0, 4.0, 4.0, 5.0, 8.0, 6.0]
FORE = [(63.0, -17.0), (86.0, -25.0), (110.0, -28.0), (130.0, -26.5), (143.0, -20.0), (150.0, -7.0), (150.0, 6.0), (145.0, 18.0), (130.0, 27.0),
        (108.0, 30.0), (84.0, 28.0), (63.0, 21.0)]
FORE_R = [7.0, 14.0, 14.0, 10.0, 8.0, 6.0, 6.0, 8.0, 10.0, 14.0, 14.0, 7.0]


@lru_cache(maxsize=None)
def boot_canvas():
    """A heavy lug-soled boot print in its own frame: a from the heel (0) to the toe (150), b across. Layers: sole (signed mm
    inside the heel and forefoot), waist (the faint arch contact), lug (tread block coverage, soft-edged)."""
    W, H = BOOT_L + 2 * BOOT_PAD, 2 * BOOT_HALF; cv = E.Canvas(W, H, ppm=10.0)
    off = np.array([BOOT_PAD, BOOT_HALF])
    heel = S.fillet_loop(S.ccw(np.asarray(HEEL) + off), HEEL_R, .4); fore = S.fillet_loop(S.ccw(np.asarray(FORE) + off), FORE_R, .4)
    sh, sf = _sdist(cv, heel), _sdist(cv, fore)
    cv.sole = np.maximum(sh, sf)
    X, Y = cv.grid(); a = X - off[0]; b = Y - off[1]
    cv.waist = (ss(42.0, 47.0, a) * (1 - ss(60.0, 65.0, a)) * ss(-13.0, -9.0, b) * (1 - ss(14.0, 18.0, b))).astype(np.float32)
    # perimeter blocks: radial capsules every ~9 mm, 5 mm in from the edge
    blocks = E.Canvas(W, H, ppm=10.0)
    centres = []
    for loop, step in ((heel, 8.6), (fore, 9.0)):
        dense = S.densify(S.ccw(loop), .5); vn = S.vertex_normals(dense)
        k = 17; pad = np.vstack([vn[-k:], vn, vn[:k]]); ker = np.ones(2 * k + 1) / (2 * k + 1)
        vn = np.stack([np.convolve(pad[:, j], ker, 'same')[k:-k] for j in range(2)], 1); vn /= np.linalg.norm(vn, axis=1, keepdims=True)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([dense, dense[:1]]), axis=0), axis=1))]
        n = int(seg[-1] // step)
        for kk in range(n):
            i = int(np.searchsorted(seg, (kk + .5) * seg[-1] / n)) % len(dense); nn = vn[i]; p = dense[i] - nn * 5.6
            if any(np.hypot(*(p - q)) < 6.4 for q in centres): continue
            centres.append(p); blocks.stroke(np.array([p - nn * 2.4, p + nn * 2.4]), np.array([2.3, 2.3]))
    cv.block = blocks.inside
    # interior: hexagon lugs on a staggered lattice, 11 mm in from the edge
    pitch_a, pitch_b = 9.2, 8.0
    row = np.round(b / pitch_b); ca = a - (np.round((a - (row % 2) * pitch_a / 2) / pitch_a) * pitch_a + (row % 2) * pitch_a / 2); cb = b - row * pitch_b
    dirs = np.array([[1, 0], [.5, .8660254], [-.5, .8660254]])
    dhex = np.max(np.abs(np.stack([ca * d[0] + cb * d[1] for d in dirs], 0)), 0)
    rnd = _hash(np.round((a - (row % 2) * pitch_a / 2) / pitch_a), row, 5)
    hexr = 2.9 + .5 * rnd
    inner = cv.sole > 10.5
    lug_in = np.where(inner, hexr - dhex, -1e3)
    cv.lug_inside = np.maximum(cv.block, lug_in).astype(np.float32)
    cv.lug = np.clip(cv.lug_inside / .25 + .5, 0, 1).astype(np.float32) * (cv.sole > .8)
    return cv


def boot_sample(z, y, place, layer):
    """place: (heel z, heel y, angle deg, mirror, scale). Returns the boot canvas layer at model (z, y)."""
    z0, y0, ang, mir, sc = place; t = np.radians(ang); ca, sa = np.cos(t), np.sin(t)
    dz, dy = (z - z0) / sc, (y - y0) / sc
    a = dz * ca + dy * sa; b = (-dz * sa + dy * ca) * mir
    cv = boot_canvas(); lay = getattr(cv, layer)
    from scipy.ndimage import map_coordinates
    v = map_coordinates(lay, [(np.asarray(b) + BOOT_HALF) * cv.ppm - .5, (np.asarray(a) + BOOT_PAD) * cv.ppm - .5], order=1, mode='nearest').astype(np.float32)
    if layer in ('sole', 'lug_inside'):
        outside = (a < -BOOT_PAD + .5) | (a > BOOT_L + BOOT_PAD - .5) | (np.abs(b) > BOOT_HALF - .5)
        v = np.where(outside, -50.0, v)
    return v


# heel position, angle (toe up positive), mirror (+1 right boot as seen, -1 left), scale
EMBLEM = {+1: (-56.0, 36.0, 6.0, 1.0, 1.0), -1: (-50.0, 46.0, -7.0, -1.0, 1.0)}


def boot_ab(z, y, place):
    z0, y0, ang, mir, sc = place; t = np.radians(ang); ca, sa = np.cos(t), np.sin(t)
    dz, dy = (z - z0) / sc, (y - y0) / sc
    return dz * ca + dy * sa, (-dz * sa + dy * ca) * mir


# skid direction (model z, y) and the second, partial print for each side
SKID = {+1: (.93, -.36), -1: (.9, -.44)}
EMBLEM2 = {+1: (-8.0, 14.0, -24.0, 1.0, .97), -1: (-26.0, 66.0, 20.0, -1.0, .97)}


def boot_print(z, y, side, P):
    """A print a dirty boot left on the vinyl: dust and grime deposited only on the tread contacts, the edges broken up,
    the forefoot skidded and smeared in the direction of the kick, a second partial print overlapping it.
    Returns (deposit 0..1, smear 0..1, press 0..1)."""
    pl = EMBLEM[side]
    contact = lambda zz, yy, plc: ss(-.15, .15, boot_sample(zz, yy, plc, 'lug_inside'))
    sole = boot_sample(z, y, pl, 'sole'); a, b = boot_ab(z, y, pl)
    near_edge = 1 - ss(2.0, 12.0, sole)
    keep = ss(.42, .6, fbm(warp_p(P * .08, 231 + side), 3, seed=231 + side) - .25 * near_edge + .1)
    load = (.35 + .65 * ss(.3, .7, fbm(P * .045, 2, seed=233 + side))) * (.55 + .45 * value(P * .16, 235 + side))
    dep = contact(z, y, pl) * keep * load
    # skid: the forefoot contacts dragged along the kick, striated and fading
    dz, dy = SKID[side]; smear = 0
    for k in range(1, 6):
        o = 2.2 * k; smear = np.maximum(smear, contact(z - dz * o, y - dy * o, pl) * (1 - k / 6.5))
    across = -z * dy + y * dz; along = z * dz + y * dy
    stri = ss(.58, .72, value(np.stack([across * 1.1, along * .05, np.zeros_like(z) + side], -1), 237))
    fore = ss(80.0, 100.0, a) * ss(.35, .55, fbm(P * .06, 2, seed=239 + side) + .1)
    smear = .35 * smear * fore * stri * (1 - contact(z, y, pl))
    # the second, partial print: forefoot only, fainter, broken
    pl2 = EMBLEM2[side]; a2, b2 = boot_ab(z, y, pl2)
    dep2 = contact(z, y, pl2) * ss(68.0, 90.0, a2) * ss(.45, .62, fbm(P * .07, 3, seed=241 + side)) * .5
    press = ss(-.2, .2, sole)
    return np.clip(np.maximum(dep, dep2), 0, 1), np.clip(smear, 0, 1), press


# ------------------------------------------------------------------------------------------------ shared wear layers
def frac(x): return x - np.floor(x)


def streaks(P, px, ang, scale, w, density, seed, gate_len=.05):
    """Straight scuff lines in one direction (angle in the z-y plane): one line per 1/scale mm band at a random offset,
    wandering a little, present on stretches gate_len apart. Box-filtered for a texel of px mm (never dashes or salt)."""
    x, y, z = np.moveaxis(P, -1, 0); c, s_ = np.cos(ang), np.sin(ang)
    u = z * c + y * s_ + .4 * x; v = -z * s_ + y * c + .4 * x
    vv = v + (value(np.stack([u * .03, v * .03, 0 * u + seed % 7], -1), seed + 20) - .5) * 1.2
    band = np.floor(vv * scale); o = .2 + .6 * value(np.stack([band * 1.37 + .5, band * .71 + .5, 0 * u], -1), seed)
    dist = np.abs(frac(vv * scale) - o) / scale
    gate = value(np.stack([u * gate_len, band * 1.1 + .5, 0 * u], -1), seed + 9)
    taper = ss(1 - .2 * density, 1.0, gate)
    ww = w * (.4 + .6 * taper)
    return np.clip((ww + .5 * px - dist) / px, 0, 1) * min(1.0, 2.5 * w / px) * ss(.0, .25, taper)


def kicks(ctx, a, gloss, depth, weight, seed=401, on_dark=True):
    """Boot scuffs where the gun was kicked and trodden on, clustered by `weight` (0..1): crisp abrasion lines in two
    directions, broad black rubber smears with a streaky tail, and a few heavy rubber strokes."""
    P = ctx.P; px = float(max(ctx.mm_per_texel)); weight = np.asarray(weight, np.float32)
    clump = ss(.38, .62, fbm(warp_p(P * .018, seed), 3, seed=seed + 2))
    w = weight * clump
    sc = np.maximum(streaks(P, px, .32 + .1 * (seed % 3), .55, .22, .9, seed), .8 * streaks(P, px, -.55, .35, .3, .7, seed + 3))
    abr = np.clip(sc * w * 1.6, 0, 1)
    Q = rot_stretch(P, .25 + .2 * (seed % 2), (.05, .16, .12))
    smear = ss(.6, .72, fbm(warp_p(Q, seed + 4), 3, seed=seed + 5)) * w
    tail = streaks(P, px, .25, .9, .45, .9, seed + 6) * ss(.45, .62, fbm(warp_p(Q, seed + 4), 3, seed=seed + 5)) * w
    heavy = streaks(P, px, .3, .12, 1.1, .6, seed + 8, gate_len=.08) * w
    rub = np.clip(.8 * smear + .7 * tail + .9 * heavy, 0, 1)
    if on_dark:
        a = mix(a, TOLEX_SCUFF * 1.3, .65 * abr); gloss = gloss - .12 * abr
        a = mix(a, srgb('#060606'), .6 * rub); gloss = gloss + .12 * rub          # rubber on vinyl: blacker and a little shinier
    else:
        a = mix(a, SCUFF, .75 * abr); gloss = gloss + .22 * abr
        a = mix(a, RUBBER_MARK, .85 * rub); gloss = gloss - .2 * rub
    depth = depth - .02 * abr + .01 * rub
    return a, gloss, depth


def warp_p(P, seed, strength=None):
    from fine.noise import warp
    return warp(P, 1.6, 1.0, seed=seed, octaves=2)


def rot_stretch(P, ang, sc):
    x, y, z = np.moveaxis(P, -1, 0); c, s_ = np.cos(ang), np.sin(ang)
    u = z * c + y * s_; v = -z * s_ + y * c
    return np.stack([u * sc[0], v * sc[1], x * sc[2]], -1)


def beer(ctx, a, gloss, depth, amount=1.0, seed=301, base_dark=False):
    """Dried spilled beer, few and decisive: a sticky amber film in a sharp-edged pool with a darker tide-line rim where it
    dried, pooled preferentially in recesses and seams, and a couple of drip runs hanging down from the pool's lower edge."""
    P = ctx.P; px = float(max(ctx.mm_per_texel)); x, y, z = np.moveaxis(P, -1, 0)
    cav = 1 - ss(.35, .85, ctx.ao)
    def pool(Q):
        W = Q + 16.0 * (np.stack([fbm(Q * .03, 2, seed=seed + 20 + i) for i in range(3)], -1) - .5)     # lobes, not discs
        return value(W * .016, seed) + .05 * (fbm(Q * .12, 2, seed=seed + 12) - .5) + .02 * (fbm(Q * .4, 2, seed=seed + 13) - .5)
    f = pool(P); th = .8 - .2 * cav
    m = ss(th - .004, th + .004, f) * amount
    e = np.eye(3, dtype=np.float32) * .5
    gr = np.sqrt(sum(((pool(P + e[i]) - f) / .5) ** 2 for i in range(3)))
    dmm = (f - th) / np.maximum(gr, 1e-3)                                       # distance inside the pool edge, mm
    rim = (1 - ss(.7, 1.8, dmm)) * m                                     # ~1 mm tide line just inside the edge
    up = np.zeros_like(P); up[..., 1] = 1.0
    hang = 0
    for k, L in enumerate((5.0, 11.0, 18.0, 26.0, 34.0)):                    # drips: the pool L mm above, fading with length
        hang = np.maximum(hang, ss(th - .004, th + .004, pool(P + up * L)) * (1 - L / 40.0))
    drip = streaks(P, px, 1.5708, .14, .75, .95, seed + 7, gate_len=.02) * hang * (1 - m / max(amount, 1e-3)) * amount
    film = BEER * (.85 if base_dark else 1.0)
    inner = ss(.3, .7, fbm(P * .05, 2, seed=seed + 14))                     # uneven film, thicker in places
    ring2 = (1 - ss(.2, .7, np.abs(dmm - 6.0 - 2.0 * fbm(P * .05, 2, seed=seed + 16)))) * m * ss(.35, .6, fbm(P * .06, 2, seed=seed + 15))   # an inner, older tide line
    a = mix(a, film, (.5 + .2 * inner) * m + .45 * drip)
    a = mix(a, BEER_DEEP * .6, .92 * rim + .55 * ring2)
    gloss = gloss + .42 * m + .3 * drip + .1 * rim
    depth = depth + .025 * m + .04 * rim + .02 * ring2 + .02 * drip
    return a, gloss, depth


# ------------------------------------------------------------------------------------------------ materials
# torn and peeled vinyl, by flank: (part, side, z, y, rz, ry). Each sits on an edge so the tear runs in from it.
PEELS = [('rec', 1, 230.0, 3.0, 26.0, 17.0), ('rec', 1, 160.0, 94.0, 34.0, 10.0), ('rec', 1, -68.0, 2.0, 22.0, 12.0),
         ('rec', -1, -70.0, 92.0, 24.0, 15.0), ('rec', -1, 120.0, 0.0, 36.0, 12.0), ('rec', -1, 232.0, 60.0, 14.0, 24.0),
         ('stock', 1, -232.0, 84.0, 40.0, 10.0), ('stock', 1, -362.0, -33.0, 28.0, 22.0), ('stock', 1, -175.0, -7.0, 26.0, 11.0),
         ('stock', -1, -336.0, 81.5, 30.0, 11.0), ('stock', -1, -128.0, 3.0, 30.0, 11.0), ('stock', -1, -364.0, 22.0, 14.0, 26.0)]


TOP_PEELS = [('stock', -262.0, 19.0, 34.0, 12.0), ('stock', -150.0, -19.0, 20.0, 9.0), ('rec', -40.0, -25.0, 26.0, 10.0)]


def hand_rub(P, n, part):
    """Where hands and cheek rub the vinyl smooth: the stock comb and wrist, the receiver flank above the grip."""
    x, y, z = np.moveaxis(P, -1, 0)
    if part == 'stock':
        comb = ss(.5, .85, n[..., 1]) * ss(-330.0, -250.0, z) * (1 - ss(-150.0, -90.0, z))
        wrist = ss(-190.0, -120.0, z) * ss(.6, .9, np.abs(n[..., 0])) * (1 - ss(20.0, 50.0, y))
        return np.clip(comb + .8 * wrist, 0, 1) * ss(.3, .6, fbm(P * .03, 2, seed=91) + .15)
    if part == 'rec':
        return ss(.6, .9, np.abs(n[..., 0])) * (1 - ss(-20.0, 60.0, z)) * (1 - ss(10.0, 45.0, y)) * ss(.3, .6, fbm(P * .03, 2, seed=93) + .15)
    return np.zeros_like(x)


def tolex(ctx, seed, part='rec', peel_amt=1.0):
    """Black pebbled speaker-cabinet vinyl. Returns (albedo, gloss, depth, raw, lip): raw marks the plywood showing where
    the vinyl is torn and peeled back (a few big tears running in from the edges, chips along the corners), lip the
    lifted, curled vinyl edge round each tear."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N; cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    peb = value(P * .62, seed + 8); peb2 = value(P * 1.15, seed + 9)            # pebble ~1.6 mm cells (reads at this texel size), finer second grain
    tops = ss(.45, .8, peb)                                                     # the tops of the pebbles, rubbed shiny
    hands = hand_rub(P, n, part)
    t = fbm(P * .025, 3, seed=seed + 2); big = fbm(P * .008, 2, seed=seed + 7)
    cav = 1 - ss(.4, .9, ctx.ao)
    rub = ss(.012, .05, cvx) * ss(.42, .62, fbm(P * .04, 3, seed=seed + 3))
    a = TOLEX * (.86 + .2 * t + .15 * (big - .5) + .16 * peb)[..., None]
    a = mix(a, TOLEX_HI * 1.25, .35 * hands * tops)
    a = mix(a, TOLEX_HI, .3 * ss(.55, .8, big))
    a = mix(a, TOLEX_SCUFF, .5 * rub)                                         # rubbed grey on the edges, in patches
    a = mix(a, DUST_DARK, .4 * cav * ss(.3, .6, fbm(P * .05, 2, seed=seed + 4) + .15))
    gloss = .22 + .08 * t - .1 * cav + .08 * ss(.5, .8, big) - .08 * rub + .16 * tops + .22 * hands * (.5 + .5 * tops)
    depth = (.16 * peb + .06 * peb2) * (1 - .55 * hands)
    rag = fbm(P * .16, 3, seed=seed + 6) - .5
    chip = ss(.035, .09, cvx) * ss(.62, .7, fbm(P * .05, 3, seed=seed + 5) + .4 * rag)      # chips on corners, not a trim line
    d = np.full(x.shape, 9.0, np.float32)
    flank = np.abs(n[..., 0]) > .6
    for (pp, sd, zc, yc, rz, ry) in PEELS:
        if pp != part: continue
        dd = np.hypot((z - zc) / rz, (y - yc) / ry) + 1.1 * rag
        d = np.where(flank & (np.sign(x) == sd), np.minimum(d, dd), d)
    top = n[..., 1] > .6
    for (pp, zc, xc, rz, rx) in TOP_PEELS:
        if pp != part: continue
        d = np.where(top, np.minimum(d, np.hypot((z - zc) / rz, (x - xc) / rx) + 1.1 * rag), d)
    raw = np.maximum(1 - ss(.97, 1.0, d), chip) * peel_amt
    lip = ((1 - ss(1.0, 1.09, d)) * ss(.97, 1.0, d)) * peel_amt
    return a, gloss, depth, raw, lip


# round-1 versions, kept for the speaker drum's tolex ring (reviewed and frozen)
def _tolex_r1(ctx, seed, part='rec', peel_amt=1.0):
    """Black pebbled speaker-cabinet vinyl. Returns (albedo, gloss, depth, raw, lip): raw marks the plywood showing where
    the vinyl is torn and peeled back (a few big tears running in from the edges, chips along the corners), lip the
    lifted, curled vinyl edge round each tear."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N; cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    grain = value(P * 1.3, seed + 1); peb = value(P * .55, seed + 8)            # pebble: fine in height, coarse mottle in colour
    t = fbm(P * .025, 3, seed=seed + 2); big = fbm(P * .008, 2, seed=seed + 7)
    cav = 1 - ss(.4, .9, ctx.ao)
    rub = ss(.012, .05, cvx) * ss(.42, .62, fbm(P * .04, 3, seed=seed + 3))
    a = TOLEX * (.84 + .22 * t + .15 * (big - .5) + .22 * peb)[..., None]
    a = mix(a, TOLEX_HI, .3 * ss(.55, .8, big))
    a = mix(a, TOLEX_SCUFF, .5 * rub)                                         # rubbed grey on the edges, in patches
    a = mix(a, DUST_DARK, .4 * cav * ss(.3, .6, fbm(P * .05, 2, seed=seed + 4) + .15))
    gloss = .26 + .1 * t - .1 * cav + .1 * ss(.5, .8, big) - .08 * rub + .1 * peb
    depth = .05 * grain + .04 * peb
    rag = fbm(P * .16, 3, seed=seed + 6) - .5
    chip = ss(.035, .09, cvx) * ss(.62, .7, fbm(P * .05, 3, seed=seed + 5) + .4 * rag)      # chips on corners, not a trim line
    d = np.full(x.shape, 9.0, np.float32)
    flank = np.abs(n[..., 0]) > .6
    for (pp, sd, zc, yc, rz, ry) in PEELS:
        if pp != part: continue
        dd = np.hypot((z - zc) / rz, (y - yc) / ry) + 1.1 * rag
        d = np.where(flank & (np.sign(x) == sd), np.minimum(d, dd), d)
    top = n[..., 1] > .6
    for (pp, zc, xc, rz, rx) in TOP_PEELS:
        if pp != part: continue
        d = np.where(top, np.minimum(d, np.hypot((z - zc) / rz, (x - xc) / rx) + 1.1 * rag), d)
    raw = np.maximum(1 - ss(.97, 1.0, d), chip) * peel_amt
    lip = ((1 - ss(1.0, 1.09, d)) * ss(.97, 1.0, d)) * peel_amt
    return a, gloss, depth, raw, lip


def _beer_r1(ctx, a, gloss, depth, amount=1.0, seed=301, base_dark=False):
    """Dried spilled beer: a few big splash pools with irregular edges and darker tide lines, gathered in the recesses
    and running down in drips; a sticky amber film, glossier than what it lies on."""
    P = ctx.P; px = float(max(ctx.mm_per_texel))
    cav = 1 - ss(.35, .85, ctx.ao)
    f = value(P * .02, seed) + .05 * (fbm(P * .15, 2, seed=seed + 12) - .5)     # single-octave blobs: no ring- or letter-like pools
    th = .76 - .2 * cav
    m = ss(th - .015, th + .015, f) * amount
    edge = (1 - ss(.0, .03, np.abs(f - th - .01))) * amount * ss(.4, .7, fbm(P * .1, 2, seed=seed + 11))
    drip = streaks(P, px, 1.5708, .25, .9, .9, seed + 7, gate_len=.07) * ss(th - .06, th, value((P + np.array([0, 9.0, 0])) * .02, seed)) * amount
    m = np.clip(np.maximum(m, .8 * drip) + .3 * cav * amount * ss(.5, .7, f), 0, 1)
    film = BEER * .55 if base_dark else BEER
    a = mix(a, film, .62 * m)
    a = mix(a, BEER_DEEP * (.6 if base_dark else 1.0), .22 * edge)
    gloss = gloss + .3 * m + .1 * edge
    depth = depth + .02 * m + .015 * edge
    return a, gloss, depth


def plywood(ctx, u, v, seed, edge_layers=None):
    """Raw birch ply: long face grain along u, glue residue, dirt; edge_layers (mm across the thickness) draws the plies."""
    P = ctx.P
    Q = np.stack([u * .04, v * 1.1, np.zeros_like(u)], -1)
    g = fbm(Q, 3, seed=seed); g2 = value(np.stack([u * .02, v * 3.0, np.zeros_like(u)], -1), seed + 1)
    a = mix(PLY, PLY_LATE, .55 * ss(.4, .75, g) + .2 * g2)
    glue = ss(.55, .75, fbm(P * .06, 3, seed=seed + 2))
    a = mix(a, GLUE, .45 * glue)
    dirt = ss(.4, .8, fbm(P * .05, 3, seed=seed + 3)) * .5 + .4 * (1 - ss(.4, .9, ctx.ao))
    a = mix(a, PLY_DIRTY, np.clip(dirt, 0, .85))
    gloss = .18 + .1 * glue - .05 * dirt
    depth = .04 * (g - .5) - .02 * g2
    if edge_layers is not None:
        ply = np.mod(edge_layers / .7, 1.0); line = 1 - ss(.0, .18, np.minimum(ply, 1 - ply))
        a = mix(a, PLY_DIRTY * .6, .6 * line); depth = depth - .03 * line
    return a, gloss, depth


def steel(ctx, tone, seed, rust=.35, edge_amt=.6):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    brush = value(P * (1.4, 1.4, .03), seed); t = fbm(P * .03, 3, seed=seed + 1)
    cavity = 1 - ss(.5, .92, ctx.ao); edge = ss(.02, .08, cvx)
    t2 = fbm(P * .09, 2, seed=seed + 2)
    a = tone * (.85 + .3 * brush)[..., None]
    a = mix(a, BLUE, .3 * (1 - edge))
    a = mix(a, GUN_DARK, .5 * cavity + .2 * t)
    a = mix(a, SOOT, .35 * ss(.45, .75, t2) + .4 * cavity * ss(.3, .6, t2 + .2))
    a = mix(a, RUST, (rust + .25) * cavity * ss(.4, .75, t))
    a = mix(a, GUN_EDGE, edge_amt * edge * ss(.3, .6, fbm(P * .05, 2, seed=seed + 3) + .15))
    gloss = .4 + .15 * brush + .2 * edge - .2 * cavity - .12 * ss(.45, .75, t2)
    depth = .006 * (brush - .5)
    return a, gloss, depth


def nickel(ctx, seed, wear=0.0):
    """Dull nickel plate on steel: rubbed bright on edges, dark in the recesses, worn through to a brassy flash and rust here
    and there, scratched."""
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    t = fbm(P * .06, 3, seed=seed); sc = ss(.8, .86, value(np.stack([P[..., 0] * .2, P[..., 1] * 1.6, P[..., 2] * .2], -1), seed + 1))
    cav = 1 - ss(.45, .9, ctx.ao); hi = np.clip(ss(.01, .06, cvx) + wear, 0, 1)
    a = mix(NICKEL, NICKEL_DARK, .45 * ss(.4, .8, t))
    a = mix(a, NICKEL_BRIGHT, .6 * hi)
    a = mix(a, BRASSY, .35 * hi * ss(.6, .8, fbm(P * .2, 2, seed=seed + 2)))
    a = mix(a, NICKEL_DARK * .5, .65 * cav)
    a = mix(a, RUST, .5 * cav * ss(.55, .8, fbm(P * .15, 2, seed=seed + 3)))
    a = mix(a, NICKEL_BRIGHT, .4 * sc)
    gloss = .5 + .25 * hi - .2 * cav - .15 * ss(.4, .8, t) + .1 * sc
    depth = .01 * (t - .5) - .01 * sc
    return a, gloss, depth


def galvanised(ctx, seed, kick=1.0):
    """Crowd-barrier steel: dull hot-dip zinc with broad soft spangle patches, chalky white rust in the recesses, scuffed
    silver and smeared with black boot rubber where boots hit it, dented where it was leaned on."""
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.2 * ctx.ss)
    sp = fbm(warp_p(P * .05, seed), 3, seed=seed); big = fbm(P * .012, 3, seed=seed + 2)
    cav = 1 - ss(.4, .9, ctx.ao); edge = ss(.015, .06, cvx)
    a = ZINC * (.86 + .22 * big)[..., None]
    a = mix(a, ZINC_SPANGLE, .35 * ss(.52, .66, sp))
    a = mix(a, ZINC_DARK, .45 * ss(.48, .7, fbm(warp_p(P * .03, seed + 3), 2, seed=seed + 3)))
    a = mix(a, ZINC_WHITE, .6 * cav * ss(.35, .6, fbm(P * .08, 2, seed=seed + 4) + .1))
    a = mix(a, SOOT, .4 * cav)
    a = mix(a, SCUFF, .4 * edge * ss(.35, .6, fbm(P * .05, 2, seed=seed + 5) + .1))
    gloss = .3 + .1 * (sp - .5) - .15 * cav + .12 * edge
    dents = ss(.6, .8, fbm(P * .045, 2, seed=seed + 6))
    depth = -.5 * dents
    a = mix(a, ZINC_DARK, .12 * dents)
    a, gloss, depth = kicks(ctx, a, gloss, depth, kick, seed=seed + 20, on_dark=False)
    return a, gloss, depth


PEWTER, PEWTER_L, PEWTER_D = srgb('#7f8287'), srgb('#d9dadb'), srgb('#141416')
OXB, OXB_L, OXB_D = srgb('#8c1514'), srgb('#c02a22'), srgb('#3d070a')
BONE, BONE_D = srgb('#dccba0'), srgb('#7a6442')


def cone_paint(ctx, side):
    """One drum face: the pit floor in oxblood enamel with darker rays, the speaker's black ring and rubber roll, a bone paper cone
    with a blown-out tear, a black dust cap."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); dy, dz = y - M.DRUM_C[1], z - M.DRUM_C[2]; rho = np.hypot(dy, dz); th = np.arctan2(dz, dy); cav = 1 - ss(.35, .9, ctx.ao); t = fbm(P * .05, 3, seed=501 + side)
    ray = ss(-.12, .12, np.cos(th * 20)); fa = mix(OXB, OXB_D, .8 * ray); fa = fa * (.86 + .3 * t)[..., None]; fa = mix(fa, OXB_L, .3 * ss(.5, .7, fbm(P * .3, 2, seed=503)) * (1 - ray))
    chip = ss(.70, .76, fbm(P * .45, 3, seed=505 + side)); fa = mix(fa, srgb('#1c0d0b'), .7 * chip); fa = mix(fa, SOOT, .72 * cav); fg = .52 - .25 * chip - .3 * cav
    ba = srgb('#141415') * (.8 + .5 * value(P * 1.2, 507))[..., None]; ba = mix(ba, TOLEX_SCUFF, .4 * ss(.55, .8, fbm(P * .15, 2, seed=509)))          # black ring and roll
    fib = value(np.stack([np.sin(th) * 24, np.cos(th) * 24, rho * .08], -1), 511); rings = .5 + .5 * np.cos(rho * 2 * np.pi / 3.1)
    ca = mix(BONE, BONE_D, .22 * t + .18 * rings + .55 * ss(20.0, 12.0, rho)) * (.9 + .16 * fib)[..., None]; spl = ss(.62, .70, fbm(P * .1, 3, seed=513 + side)); ca = mix(ca, ca * (BEER / .5), .6 * spl)
    dth = np.angle(np.exp(1j * (th - (2.2 if side > 0 else -.9)))) * rho; wob = 1.8 * (fbm(np.stack([rho * .3, 0 * rho + side, 0 * rho], -1), 2, seed=515) - .5); gap = (1 - ss(.35, .9, np.abs(dth - wob))) * ss(11.5, 14.0, rho) * (1 - ss(23.0, 25.0, rho)); torn = (1 - ss(.9, 2.2, np.abs(dth - wob))) * ss(11.5, 14.0, rho) * (1 - ss(23.0, 25.0, rho)) * (1 - gap)
    ca = mix(ca, BONE * 1.12, .5 * torn); ca = mix(ca, srgb('#060504'), gap); ca = mix(ca, SOOT, .35 * cav)
    cap = 1 - ss(M.CAP_R - .5, M.CAP_R, rho); ka = srgb('#0f0f10') * (.8 + .5 * t)[..., None]; ka = mix(ka, TOLEX_SCUFF, .25 * ss(.5, .8, fbm(P * .2, 2, seed=517)))
    wf = ss(M.FLOOR_R - .4, M.FLOOR_R + .2, rho); wb = ss(26.0, 26.5, rho) * (1 - wf); wc = 1 - wf - wb
    a = fa * wf[..., None] + ba * wb[..., None] + mix(ca, ka, cap) * wc[..., None]; gloss = fg * wf + (.30 + .1 * t) * wb + mix(.12 + .15 * spl, .5, cap) * wc
    depth = (.06 * ray - .12 * chip) * wf + (.05 * rings - .9 * gap + .15 * torn) * wc * (1 - cap); return a, gloss, depth


def pewter(ctx):
    """The dancers: cast figures painted like the print on the receiver (bone skin, black denim and boots, red hair), rubbed to bright
    pewter where the drum has been handled. Faces are painted in the head's own frame."""
    P = ctx.P; nm = ctx.chart.name; tg = ctx.chart.tags or {}; x, y, z = np.moveaxis(P, -1, 0); sd = 1 if x.mean() > 0 else -1; hi = ss(6.0, 12.5, np.abs(x) - (M.DRUM_HW - M.FLOOR_D)); g = value(P * .9, 531); t = fbm(P * .14, 3, seed=533)
    out = ss(.2, .95, ctx.N[..., 0] * sd); cav = 1 - ss(.22, .78, ctx.ao); q = int(nm.split('.')[1][0]); lo = '.b' in nm and '.boot' not in nm
    skin = mix(BONE, srgb('#b98f63'), .35 * (1 - out)); black = srgb('#17171b'); depth = .05 * (g - .5); gloss = .40 + 0 * x; a = np.broadcast_to(skin, P.shape).copy()
    if '.hair' in nm: a[:] = OXB_L if q in (0, 2, 4) else srgb('#101012')
    elif '.boot' in nm: a[:] = black * .7; gloss = gloss + .25
    elif '.leg' in nm:
        a = np.broadcast_to(black * 1.5 if q % 2 == 0 else srgb('#2c3442'), P.shape) * (.8 + .5 * g)[..., None]
    elif '.torso' in nm:
        u = ((P - tg['c']) * tg['up']).sum(-1); a[:] = black if q in (0, 3) else BONE if q in (2, 4) else skin
        if q in (2, 4): a = mix(a, black if q == 2 else OXB_D, ss(-.2, .2, np.sin(u * 1.9)))                    # striped shirts
        if q == 0: a = mix(a, BONE_D, .8 * ss(.8, .95, np.sin(u * 1.5)))
        a = mix(a, black, ss(-3.4, -4.2, u)); a = mix(a, PEWTER_L, (1 - ss(.35, .6, np.abs(u + 3.6))) * ss(.0, .3, np.sin(z * 4 + y * 4)))   # belt with studs
    elif '.arm' in nm or '.barm' in nm:
        s_ = ctx.S / max(ctx.chart.grid[2][-1] * 1000, 1e-6); k = (1 - ss(.045, .06, np.abs(s_ - .63))) if not lo else 0 * x; a = mix(a, black, k)                     # wristband
        if q in (0, 2, 4) and not lo: a = mix(a, black if q != 4 else BONE, 1 - ss(.24, .27, s_))
    if 'face' in tg:                                                                          # eyes screwed up, mouth wide open
        r = P - tg['c']; up = tg['up']; rt = np.cross(up, [sd, 0, 0]); u, v = (r * rt).sum(-1), (r * up).sum(-1); k = tg['face']; sc = 1.0 if k < 5 else .92; u, v = u / sc, v / sc
        mouth = (1 - ss(.8, 1.0, np.hypot(u / 1.15, (v + 1.5) / (1.35 if k % 2 == 0 else .9)))) * out; eye = np.zeros_like(u)
        for e in (-1.35, 1.35): eye = np.maximum(eye, 1 - ss(.75, 1.05, np.hypot((u - e) / .85, (v - 1.0 - .35 * np.sign(e) * (u - e)) / .42)))
        a = mix(a, srgb('#0b0909'), np.clip(mouth + eye * ss(.1, .4, out), 0, 1)); a = mix(a, OXB, .8 * (1 - ss(.35, .6, np.hypot(u / 1.0, (v + 2.1) / .8))) * mouth)
        a = mix(a, srgb('#1a1412') if k % 3 else OXB_L, ss(1.9, 2.6, v + .25 * np.abs(u)) * (1 if k >= 5 else 0))                    # cropped hair in the back row
    a = a * (.86 + .26 * g)[..., None]; a = mix(a, a * .42, (1 - hi) * .55 if lo else 0 * x)
    wear = np.clip(ss(.60, .72, t) * ss(.35, .8, out * hi) + .55 * ss(.03, .10, gaussian_filter(ctx.cvx, ctx.ss)) * hi, 0, .9); a = mix(a, mix(PEWTER, PEWTER_L, out), .8 * wear); a = mix(a, PEWTER_D, np.clip(.88 * cav, 0, .93))
    return a, gloss + .2 * wear - .25 * cav, depth


def belt_ring(ctx):
    """The studded leather belt buckled round the drum."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); a, gloss, depth = leather(ctx, 755); th = np.arctan2(z - M.DRUM_C[2], y - M.DRUM_C[1]); rho = np.hypot(z - M.DRUM_C[2], y - M.DRUM_C[1]); a = mix(a, srgb('#100d0d'), .82)
    rim = 1 - ss(M.LIP_R + 1.4, M.LIP_R + 1.7, rho); na, ng, nd = nickel(ctx, 757, wear=.1); on = ss(M.LIP_R - 2.0, M.LIP_R - 1.6, rho)
    st = (1 - ss(.35, .6, np.abs(np.abs(x) - 29.6))) * (np.mod(th * 80 / (2 * np.pi), 1) < .62) * (1 - rim); a = mix(a, BONE_D * 1.2, .85 * st); depth = depth + .12 * st - .1 * (1 - ss(.5, 1.1, np.abs(np.abs(x) - 29.6))) * (1 - st) * (1 - rim)
    k = rim * on; a = mix(a, na, k); gloss = mix(gloss, ng, k); return a, gloss, depth * (1 - k)


CAP_R = M.CAP_R


def leather(ctx, seed):
    P = ctx.P; cvx = gaussian_filter(ctx.cvx, 1.0 * ctx.ss)
    t = fbm(P * .05, 3, seed=seed); g = value(P * 1.3, seed + 1)
    p0, p1, u, nrm = M.belt_frame(); s_ = P[..., 2] * u[0] + P[..., 1] * u[1]; t_ = P[..., 2] * nrm[0] + P[..., 1] * nrm[1]
    sw = s_ + 2.5 * (fbm(np.stack([t_ * .25, s_ * .05, P[..., 0] * .1], -1), 2, seed=seed + 3) - .5) + .35 * t_ * (value(np.stack([s_ * .08, t_ * 0, P[..., 0] * 0], -1), seed + 4) - .5)
    fold = ss(.8, .87, value(np.stack([sw * .4, t_ * .09, P[..., 0] * .1], -1), seed + 2)) * ss(.3, .6, fbm(np.stack([s_ * .1, t_ * .2, P[..., 0] * .1], -1), 2, seed=seed + 8))   # wavy, broken creases
    crack = (1 - ss(.0, .06, np.abs(fbm(np.stack([s_ * .9, t_ * .12, P[..., 0] * .1], -1), 2, seed=seed + 5) - .5))) * ss(.45, .7, fbm(P * .05, 2, seed=seed + 6))
    edge = ss(.012, .05, cvx); cav = 1 - ss(.4, .9, ctx.ao)
    a = OXBLOOD * (.85 + .3 * g)[..., None]
    a = mix(a, OX_LIGHT, .3 * ss(.55, .85, t))
    a = mix(a, OX_DARK, .7 * edge + .5 * cav + .5 * fold)
    a = mix(a, OX_DARK * .5, .7 * crack); a = mix(a, OX_LIGHT, .12 * ss(.5, .9, t) * (1 - fold))
    gloss = .38 + .1 * g - .1 * fold + .1 * edge - .15 * crack
    depth = .015 * g - .12 * fold - .12 * crack
    return a, gloss, depth


def stud_holes(z, y, x):
    """Torn holes left where studs were ripped out of the belt (M.belt_studs), each with the pressed outline of the stud
    base and a split running out of one corner."""
    out = np.zeros_like(z); side = 1 if np.mean(x) > 0 else -1
    p0, p1, u, nrm = M.belt_frame()
    for (c, missing) in M.belt_studs(side):
        if not missing: continue
        s_ = (z - c[0]) * u[0] + (y - c[1]) * u[1]; t_ = (z - c[0]) * nrm[0] + (y - c[1]) * nrm[1]
        d = np.maximum(np.abs(s_), np.abs(t_))
        out = np.maximum(out, 1 - ss(1.6, 2.1, d + .5 * np.sin(7.0 * s_ + 3.0 * t_)))
        out = np.maximum(out, .45 * (1 - ss(4.6, 5.3, d)) * ss(3.6, 4.4, d))
        out = np.maximum(out, .8 * (1 - ss(.15, .45, np.abs(t_ - .35 * s_ - .4))) * ss(1.5, 2.0, s_) * (1 - ss(5.5, 7.0, s_)))
    return out


# cigarette burns: (z, y, x side, r) on tolex
BURNS = [(-350.0, 66.0, 1, 5.0), (-330.0, -12.0, -1, 4.4), (166.0, 94.0, 0, 4.4), (214.0, 22.0, 1, 4.0)]


def burns(P, n):
    x, y, z = np.moveaxis(P, -1, 0); hole = np.zeros_like(x); lip = np.zeros_like(x); halo = np.zeros_like(x)
    for bz, by, bs, r in BURNS:
        if bs == 0:   # on the top
            if not (n[..., 1] > .7).any(): continue
            d = np.hypot(z - bz, x - 6.0) + 50.0 * (n[..., 1] < .7)
        else:
            d = np.hypot(z - bz, y - by) + 50.0 * (np.sign(x) != bs) + 50.0 * (np.abs(n[..., 0]) < .6)
        hole = np.maximum(hole, 1 - ss(r * .45, r * .62, d))
        lip = np.maximum(lip, (1 - ss(r * .62, r * .95, d)) * ss(r * .45, r * .62, d))
        halo = np.maximum(halo, (1 - ss(r * .8, r * 2.2, d)) * ss(r * .5, r * .8, d))
    return hole, lip, halo


# safety pins through a torn flap of tolex on the stock's left flank
FLAP = dict(z0=-232.0, z1=-176.0, y0=56.0, y1=80.0)
PINS = [(-221.0, 67.5, 74.0, 26.0), (-201.0, 69.0, 104.0, 23.0), (-184.0, 66.0, 62.0, 25.0)]      # centre z, y, angle deg, length


@lru_cache(maxsize=None)
def flap_canvas():
    f = FLAP; W, H = f['z1'] - f['z0'] + 20.0, f['y1'] - f['y0'] + 20.0; cv = E.Canvas(W, H, ppm=12.0)
    o = np.array([f['z0'] - 10.0, f['y0'] - 10.0])
    rng = np.random.default_rng(7)
    # an L-shaped tear: along the top then down the rear end, jagged
    zs = np.linspace(f['z0'] + 4, f['z1'] - 2, 30); ys = f['y1'] - 5 + 2.2 * np.sin(zs * .11) + rng.normal(0, .9, len(zs))
    top = np.stack([zs, ys], 1)
    ys2 = np.linspace(ys[0], f['y0'] + 3, 14); zs2 = f['z0'] + 4 + 1.8 * np.sin(ys2 * .4) + rng.normal(0, .8, len(ys2))
    down = np.stack([zs2, ys2], 1)
    tear = np.vstack([down[::-1], top]) - o
    cv.line(tear, .55, 'cut')
    cv.tear = gaussian_filter(cv.cut, .6).astype(np.float32)
    # the flap: the vinyl inside the tear, lifted a little
    poly = np.vstack([tear, [[f['z1'] - 2 - o[0], f['y0'] + 3 - o[1]]]])
    cv.flap = (np.clip(_sdist(cv, S.ccw(poly)) / 1.2, 0, 1) * np.clip(gaussian_filter(cv.cut, 3.0 * cv.ppm) * 8.0, 0, 1)).astype(np.float32)   # lifted only along the tear
    # pins: wire loop (two legs), a coil at one end, a clasp head at the other
    for (pz, py, ang, L) in PINS:
        t = np.radians(ang); d = np.array([np.cos(t), np.sin(t)]); p = np.array([-d[1], d[0]]); c = np.array([pz, py]) - o
        a0, a1 = c - d * L / 2, c + d * L / 2
        cv.line(np.array([a0 + p * 1.6, a1 + p * 1.2]), .45, 'gold')
        cv.line(np.array([a0 - p * 1.2, a1 - p * 1.2]), .45, 'gold')
        th = np.linspace(0, 2 * np.pi, 24); cv.line(a0 + 2.0 * np.stack([np.cos(th), np.sin(th)], 1), .45, 'gold', closed=True)
        head = np.array([a1 - d * 1.0 + p * 2.6, a1 + d * 3.6 + p * 2.4, a1 + d * 3.6 - p * 2.4, a1 - d * 1.0 - p * 2.6])
        cv.line(head, .7, 'gold', closed=True)
        cv.panel = np.maximum(cv.panel, _sdist(cv, S.ccw(head)) > 0)
    cv.pin = np.maximum(cv.gold, cv.panel).astype(np.float32)
    cv.pin_sh = np.clip(gaussian_filter(cv.pin, 1.4 * 12) * 2.0 - cv.pin, 0, 1).astype(np.float32)
    cv.o = o
    return cv


def flap_sample(z, y, layer):
    cv = flap_canvas(); return cv.sample(z - cv.o[0], y - cv.o[1], getattr(cv, layer))


# ------------------------------------------------------------------------------------------------ paint
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); n = ctx.N
    if m == 'tolex':
        if nm.startswith('rec.f0.slot'):                                         # the port's machined steel liner
            a, gloss, depth = steel(ctx, srgb('#1d1f22'), 881, rust=.1, edge_amt=.5)
            return _out(a, gloss + .08, depth, c)
        if '.slot' in nm or nm.startswith(('rec.front', 'rec.rear')):          # cut edges of the cabinet wall: plywood plies
            u = z + x * .3; a, gloss, depth = plywood(ctx, u, y + x, 601, edge_layers=np.hypot(x, y - 47.0))
            a = mix(a, SOOT, .35); return _out(a, gloss, depth, c)
        stock = nm.startswith('stock')
        a, gloss, depth, raw, lip = tolex(ctx, 611 if stock else 613, 'stock' if stock else 'rec')
        flank = np.abs(n[..., 0]) > .9
        # the ply under the peeled vinyl
        pu = np.where(flank, z, z); pv = np.where(flank, y, x)
        pa, pg, pd = plywood(ctx, pu, pv, 615)
        a = mix(a, pa, raw); gloss = gloss * (1 - raw) + pg * raw; depth = depth * (1 - raw) + (pd - .35) * raw
        a = mix(a, TOLEX_HI * 1.4, .5 * lip); depth = depth + .25 * lip
        if not stock and flank.any() and nm.startswith(('rec.f0', 'rec.f4')):          # the boot-print emblem
            side = 1 if nm.startswith('rec.f0') else -1
            on = ss(.8, .95, np.abs(n[..., 0])) * ss(M.REC_Z[0] + 8.0, M.REC_Z[0] + 9.0, z)
            a, gloss, depth = GP.decal(ctx, a, gloss, depth, A.crowd_art(), z, y, on, raw, 245 + side); inked = A.crowd_art().sample(z, y)[1] * on; gloss = gloss + .08 * inked
        if stock and (n[..., 0] < -.9).any():                                   # torn flap held with safety pins (left flank)
            sel = (n[..., 0] < -.9).astype(np.float32)
            tear, flap, pin, psh = (flap_sample(z, y, k) * sel for k in ('tear', 'flap', 'pin', 'pin_sh'))
            pa2, pg2, pd2 = plywood(ctx, z, y, 617)
            a = mix(a, pa2 * .6, tear); depth = depth - .5 * tear + .25 * flap
            a = mix(a, TOLEX_HI * 1.2, .25 * flap * ss(.3, .7, fbm(P * .2, 2, seed=619)))
            a = mix(a, SOOT * .4, .7 * psh)
            na, ng, nd = nickel(ctx, 621, wear=.2)
            a = mix(a, na, pin); gloss = gloss * (1 - pin) + (ng + .1) * pin; depth = depth - .2 * psh + .55 * pin
        hole, blip, halo = burns(P, n)
        a = mix(a, SOOT, .5 * halo); a = mix(a, BURN_LIP, .7 * blip); a = mix(a, BURN, hole)
        gloss = gloss + .2 * blip - .2 * hole; depth = depth - .6 * hole + .2 * blip
        # kicks: the receiver's lower front and bottom, the stock's toe and lower edge
        w = (ss(-10.0, 30.0, -y + 30.0) * .6 + .4 * ss(-.9, -.5, -n[..., 1]) * 0) if stock else ss(60.0, 230.0, z) * ss(-60.0, 30.0, -y + 20.0)
        w = np.clip(w + .7 * ss(.5, .9, -n[..., 1]), 0, 1)
        a, gloss, depth = kicks(ctx, a, gloss, depth, np.clip(.25 + 1.1 * w, 0, 1), seed=631 if stock else 633, on_dark=True)
        a, gloss, depth = beer(ctx, a, gloss, depth, .8, seed=641 if stock else 643, base_dark=True)
        return _out(a, gloss, depth, c)
    if m == 'cab':                                                # the drum's tolex ring: kicked low and at the front
        a, gloss, depth, raw, lip = _tolex_r1(ctx, 651, 'cab', peel_amt=.8)
        pa, pg, pd = plywood(ctx, np.arctan2(y - M.DRUM_C[1], z - M.DRUM_C[2]) * 70.0, x, 653)
        a = mix(a, pa, raw); gloss = gloss * (1 - raw) + pg * raw; depth = depth * (1 - raw) + (pd - .3) * raw
        a = mix(a, TOLEX_HI * 1.4, .5 * lip)
        low = ss(-110.0, -150.0, y) + .6 * ss(200.0, 232.0, z)
        a, gloss, depth = kicks(ctx, a, gloss, depth, np.clip(.4 + .8 * low, 0, 1), seed=655, on_dark=True)
        # a partial boot tread in black rubber over the low front of the ring
        lugi = boot_sample(np.arctan2(y - M.DRUM_C[1], z - M.DRUM_C[2]) * M.DRUM_R, x * 1.6, (-140.0, -40.0, 0.0, 1.0, 1.1), 'lug_inside')
        tread = ss(-.1, .1, lugi) * ss(.35, .55, fbm(P * .08, 2, seed=657) + .1)
        a = mix(a, TOLEX_SCUFF * 1.3, .5 * tread); depth = depth - .1 * tread
        a, gloss, depth = _beer_r1(ctx, a, gloss, depth, .5, seed=659, base_dark=True)
        return _out(a, gloss, depth, c)
    if m == 'ply':                                                # the receiver's raw plywood end panels
        a, gloss, depth = plywood(ctx, x * 1.0 + y * .15, y, 661 if z.mean() < 0 else 663)
        a = mix(a, SOOT, .25 + .3 * ss(.4, .8, fbm(P * .05, 2, seed=665)))
        a, gloss, depth = beer(ctx, a, gloss, depth, .8, seed=667)
        return _out(a, gloss, depth, c)
    if m == 'pewter': return _out(a=(q := pewter(ctx))[0], gloss=q[1], depth=q[2], chart=c)
    if m == 'beltring': return _out(a=(q := belt_ring(ctx))[0], gloss=q[1], depth=q[2], chart=c)
    if m == 'cone':
        side = 1 if x.mean() > 0 else -1
        a, gloss, depth = cone_paint(ctx, side)
        return _out(a, gloss, depth, c, hi=.7)
    if m == 'galv':
        weight = 1.0
        if nm.startswith(('fore', 'rail', 'clamp')): weight = np.clip(.5 + .8 * ss(30.0, -10.0, y), 0, 1)       # low: where boots hit
        elif nm.startswith('shroud'): weight = .45
        a, gloss, depth = galvanised(ctx, 701 if nm.startswith('shroud') else 703, kick=weight)
        if nm.startswith('fore'):                                 # a partial black-rubber boot tread on each fore-end flank
            side = 1 if x.mean() > 0 else -1
            lugi = boot_sample(z, y, (258.0, 12.0, 168.0 if side > 0 else 192.0, side, .95), 'lug_inside')
            sole = boot_sample(z, y, (258.0, 12.0, 168.0 if side > 0 else 192.0, side, .95), 'sole')
            tread = ss(-.1, .1, lugi) * ss(.0, .3, sole) * ss(.3, .55, fbm(P * .07, 2, seed=705 + side) + .1) * (np.abs(n[..., 0]) > .8)
            smear = ss(-2.0, 2.0, sole) * .35 * (np.abs(n[..., 0]) > .8) * ss(.35, .6, fbm(P * .05, 2, seed=707 + side))
            a = mix(a, RUBBER_MARK, np.clip(.85 * tread + smear, 0, 1)); gloss = gloss - .15 * tread
            # the long lean-bend: one broad crease along the panel
            bend = np.exp(-((y - 22.0 - .08 * (z - 300.0)) / 3.0) ** 2) * ss(250.0, 290.0, z) * (1 - ss(340.0, 368.0, z))
            depth = depth - 1.2 * bend; a = mix(a, SCUFF, .25 * bend * ss(.4, .7, fbm(P * .1, 2, seed=709)))
        a, gloss, depth = beer(ctx, a, gloss, depth, .45, seed=711)
        return _out(a, gloss, depth, c)
    if m == 'grille':                                             # black-painted wire, chipped to steel where bent and hit
        a, gloss, depth = steel(ctx, WIRE, 721, rust=.6, edge_amt=.0)
        chip = ss(.55, .75, fbm(P * .25, 2, seed=723)) * ss(.3, .6, fbm(P * .05, 2, seed=725) + .1)
        a = mix(a, GUN_EDGE * .9, .7 * chip); a = mix(a, RUST, .35 * ss(.6, .8, fbm(P * .3, 2, seed=727)))
        gloss = gloss * .75 + .1 * chip
        return _out(a, gloss, depth, c)
    if m in ('corner', 'stud', 'plug', 'bead'):
        seed = {'corner': 731, 'stud': 733, 'plug': 735, 'bead': 737}[m]
        a, gloss, depth = nickel(ctx, seed, wear=.15 if m == 'stud' else 0.)
        if m == 'corner':
            dents = ss(.6, .8, fbm(P * .2, 2, seed=739)); depth = depth - .3 * dents; a = mix(a, NICKEL_DARK, .2 * dents)
            a, gloss, depth = beer(ctx, a, gloss, depth, .5, seed=741)
        if m == 'plug':
            # along the plug axis: black strain-relief boot, knurled barrel, black insulator ring between tip and ring
            yb, zf = -124.0, float(M.grip_front(-124.0)) + 2.5
            ax = M._u((0, -92.0 - yb, float(M.grip_front(-92.0)) + 3.0 - zf))
            s_ = (y - yb) * ax[1] + (z - zf) * ax[2]
            boot = 1 - ss(-.3, .3, s_)
            ins = (1 - ss(.3, .7, np.abs(s_ - 38.8)))
            ang = np.arctan2(x, (y - yb) * ax[2] - (z - zf) * ax[1])
            knurl = ss(1.0, 21.0, s_) * (1 - ss(21.0, 22.0, s_)) * (.5 + .5 * np.cos(ang * 18 + s_ * 2.6)) * (.5 + .5 * np.cos(ang * 18 - s_ * 2.6))
            a = mix(a, NICKEL_DARK, .5 * knurl); depth = depth - .12 * knurl
            a = mix(a, RUBBER, np.clip(boot + ins, 0, 1)); gloss = gloss * (1 - boot) + .3 * boot
        return _out(a, gloss, depth, c)
    if m == 'leather':
        a, gloss, depth = leather(ctx, 751)
        holes = stud_holes(z, y, x) * (np.abs(n[..., 0]) > .8)
        a = mix(a, OX_DARK * .4, holes); depth = depth - .6 * holes; gloss = gloss - .2 * holes
        return _out(a, gloss, depth, c)
    if m == 'cable':
        t = fbm(P * .06, 3, seed=761); cav = 1 - ss(.4, .9, ctx.ao)
        a = CABLE * (.9 + .3 * value(P * 1.2, 763))[..., None]
        a = mix(a, DUST, .35 * cav * ss(.3, .6, t + .1)); a = mix(a, TOLEX_SCUFF, .3 * ss(.7, .85, fbm(P * .15, 2, seed=765)))
        gloss = .55 - .25 * cav - .15 * ss(.7, .85, fbm(P * .15, 2, seed=765))
        return _out(a, gloss, .01 * (t - .5), c)
    if m in ('rubber', 'pad'):
        t = fbm(P * .06, 3, seed=771); cav = 1 - ss(.4, .9, ctx.ao)
        a = RUBBER * (.85 + .3 * value(P * 1.6, 773))[..., None]
        a = mix(a, DUST_DARK, .4 * cav)
        gloss = .22 + .08 * t - .1 * cav
        if m == 'pad':
            a, gloss, depth = kicks(ctx, a, gloss, 0. * t, .7, seed=775, on_dark=True)
            return _out(a, gloss, depth, c)
        return _out(a, gloss, .02 * value(P * 1.6, 773), c)
    if m == 'knob':                                               # a skirted amp knob: plain skirt, fluted body, domed cap
        cy, cz = D.CHARGING[1], D.CHARGING[2]; s_ = -x - M.KNOB_S0; ang = np.arctan2(y - cy, z - cz)
        flute = (s_ > 7.2) * (s_ < 18.3) * (1 - ss(.15, .45, np.abs(np.mod(ang * 24 / (2 * np.pi), 1.0) - .5)))
        skirt = (s_ > 2.2) * (s_ < 5.6)
        t = fbm(P * .1, 2, seed=781)
        a = KNOB * (.9 + .2 * t)[..., None]
        a = mix(a, srgb('#8e8f8c'), .85 * skirt); a = mix(a, srgb('#050505'), .6 * flute)
        a = mix(a, TOLEX_SCUFF, .35 * ss(.02, .06, gaussian_filter(ctx.cvx, ctx.ss)) * (1 - skirt))
        gloss = .45 + .25 * skirt - .1 * flute
        return _out(a, gloss, -.15 * flute, c)
    if m == 'shell':
        head = (z < 139.5).astype(np.float32)
        a = mix(HULL * (.85 + .3 * value(P * .8, 791))[..., None], HEAD, head)
        return _out(a, .35 + .2 * head, 0. * z, c)
    if m == 'dish':                                               # pressed zinc-plated cabinet-handle cup: dull, scuffed, grime in the cup
        px = float(max(ctx.mm_per_texel)); cvx = gaussian_filter(ctx.cvx, ctx.ss); cav = 1 - ss(.4, .9, ctx.ao)
        t = fbm(warp_p(P * .05, 851), 3, seed=851)
        a = mix(ZINC * 1.15, ZINC_DARK, .5 * ss(.35, .75, t)); a = mix(a, NICKEL_BRIGHT, .5 * ss(.015, .06, cvx))
        scr = np.maximum(streaks(P, px, .5, .3, .12, .8, 857), .7 * streaks(P, px, -.9, .2, .1, .7, 859))
        a = mix(a, NICKEL_BRIGHT * .9, .35 * scr)
        gloss = .5 + .2 * ss(.015, .06, cvx) - .1 * ss(.35, .75, t) + .05 * scr; depth = .01 * (t - .5)
        a = mix(a, SOOT, .5 * cav * ss(.3, .6, fbm(P * .08, 2, seed=853) + .1)); gloss = gloss - .12 - .1 * cav
        # No beer on the bare steel: at this size a brown pool on grey metal reads as rust, not as a spill.
        return _out(a, gloss, depth, c)
    if m == 'handle':                                             # chromed bar handle, worn to steel where it is gripped
        a, gloss, depth = nickel(ctx, 861, wear=.25)
        grip = ss(.6, .9, -ctx.N[..., 1]) * ss(.4, .7, fbm(P * .2, 2, seed=863) + .1)
        a = mix(a, GUN_EDGE, .4 * grip); gloss = gloss + .1
        return _out(a, gloss, depth, c)
    if m == 'portframe':                                          # machined dark steel port frame: crisp bright edges, oil-dark faces
        a, gloss, depth = steel(ctx, srgb('#2b2e32'), 871, rust=.1, edge_amt=.9)
        cvx = gaussian_filter(ctx.cvx, .6 * ctx.ss); a = mix(a, srgb('#a9adb2'), .7 * ss(.03, .1, cvx)); gloss = gloss + .12
        return _out(a, gloss, depth, c)
    if m == 'cavity':
        return _out(np.broadcast_to(GUN_DARK * .5, P.shape).copy(), np.full_like(x, .2), 0. * x, c)
    # steel family: rec_in, steel, rib, sight, barrel, muzzle, port, neck, boltsteel, galv_in
    tone = {'steel': srgb('#33363a'), 'boltsteel': srgb('#5a5e63'), 'rib': srgb('#1d1f22'), 'sight': srgb('#1a1b1d'), 'rec_in': GUN_DARK,
            'barrel': srgb('#24262a'), 'muzzle': srgb('#2a2c2f'), 'port': srgb('#18191b'), 'neck': srgb('#2a2c2f'), 'galv_in': srgb('#2c2e30')}.get(m, GUNMETAL)
    a, gloss, depth = steel(ctx, tone, {'rib': 801, 'sight': 803, 'barrel': 805, 'muzzle': 807, 'boltsteel': 809}.get(m, 811))
    if m in ('muzzle', 'barrel'):                                 # soot and old heat toward the nose
        heat = ss(.35, .7, fbm(P * .05, 2, seed=813)) * ss(380.0, 432.0, z)
        a = mix(a, srgb('#3a3346'), .35 * heat); a = mix(a, SOOT * .5, .35 * ss(400.0, 432.0, z))
    if m == 'boltsteel':                                          # machined bolt: turned lines, crisp edges, dark grooves, sooty breech face
        mach = .5 + .5 * np.sin(P[..., 1] * 9.0 + .6 * value(P * .3, 891))
        a = mix(a, srgb('#9aa0a6'), .35 * (.6 + .4 * mach)); cav = 1 - ss(.45, .9, ctx.ao); a = mix(a, GUN_DARK * .6, .7 * cav)
        if nm.startswith('bolt.f2'):                                       # seen through the charging slot: in the receiver's shadow
            a = mix(a, GUN_DARK, .45)
        if nm.startswith('bolthead.end1'):
            rr = np.hypot(P[..., 0], P[..., 1] - 51.0)
            a = mix(a, SOOT * .6, .8 * (1 - ss(7.0, 8.0, rr))); a = mix(a, GUN_DARK * .3, 1 - ss(1.2, 1.7, rr))
            depth = depth - .2 * (1 - ss(1.2, 1.7, rr))
    if m == 'boltsteel':                                          # oiled, carbon-streaked bolt face and flank in the port
        a = mix(a, SOOT, .35 * ss(.4, .7, fbm(P * .08, 2, seed=815))); gloss = gloss + .12
    if m in ('steel',) and nm.startswith(('guard', 'housing', 'collar')):
        a, gloss, depth = kicks(ctx, a, gloss, depth, .35, seed=817, on_dark=True)
    # No beer on the bare steel: at this size a brown pool on grey metal reads as rust, not as a spill.
    return _out(a, gloss, depth, c)


def preview(out):
    """Flat pictures: the boot print, the receiver flanks with the print placed, and the safety-pin flap."""
    import os
    from PIL import Image
    os.makedirs(out, exist_ok=True)

    def save(img, name):
        Image.fromarray((np.clip(img[::-1], 0, 1) * 255).astype('u1')).save(os.path.join(out, name))
    cv = boot_canvas()
    img = np.zeros((*cv.sole.shape, 3), np.float32) + TOLEX * 2
    press = ss(-.2, .2, cv.sole); lug = ss(-.12, .12, cv.lug_inside) * press
    img = mix(img, DUST_DARK, .55 * press); img = mix(img, DUST, .9 * lug); img = mix(img, DUST_DARK, .4 * cv.waist)
    save(img, 'boot.png')
    for side in (1, -1):
        zs = np.arange(M.REC_Z[0], M.REC_Z[1], .25); ys = np.arange(0, M.REC_TOP, .25); Z, Y = np.meshgrid(zs, ys)
        Pp = np.stack([np.full_like(Z, side * M.RHW), Y, Z], -1)
        press, lug, rim, waist, dust = emblem_layers(Z, Y, side, Pp)
        img = np.zeros((*Z.shape, 3), np.float32) + TOLEX * 2
        img = mix(img, DUST_DARK, .55 * press * dust); img = mix(img, DUST, .85 * lug * dust); img = mix(img, TOLEX_SCUFF, .5 * rim)
        port = (Z > M.PORT['z'][0]) & (Z < M.PORT['z'][1]) & (Y > M.PORT['y'][0]) & (Y < M.PORT['y'][1]) if side > 0 else \
            (Z > M.CSLOT['z'][0]) & (Z < M.CSLOT['z'][1]) & (Y > M.CSLOT['y'][0]) & (Y < M.CSLOT['y'][1])
        img[port] = (.02, .02, .02)
        if side < 0: img = img[:, ::-1]
        save(img, 'flank-%s.png' % ('right' if side > 0 else 'left'))
    fc = flap_canvas(); img = np.zeros((*fc.pin.shape, 3), np.float32) + TOLEX * 2
    img = mix(img, PLY * .6, fc.tear); img = mix(img, NICKEL, fc.pin)
    save(img, 'flap.png')
    return out


if __name__ == '__main__':
    import sys
    print(preview(sys.argv[1]))
