"""Paint, mycelium and relief engraving for SPORE."""

from functools import lru_cache
from types import SimpleNamespace

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from fine import engrave as E
from fine.noise import cells, fbm, mix, smoothstep, srgb, value

from . import p90_model as M
from .mk18_paint import aa, brushed, crevice, edge_wear, hand, scratches, sd_polygon


CHARCOAL = srgb('#191e22')
SLATE = srgb('#35444d')
RUBBER = srgb('#151a1e')
STEEL = srgb('#29343d')
BLACKENED = srgb('#20282d')
SILVER = srgb('#a4afb0')
GROUND = srgb('#141c1d')
BONE = srgb('#c2b99e')
GLASS = srgb('#253e41')
JADE = srgb('#588f82')
JADE_DARK = srgb('#2e5a53')
SHADE = srgb('#667a74')
GILLS = srgb('#becdbf')
IVORY = srgb('#eee9d2')

AO_GROUPS = [(lambda c, slot=s: c.part == slot, lambda c, slot=s: c.part == slot)
             for s in (M.BODY, M.MAG, M.BOLT)]


def metallic(chart):
    return {
        'etch': .72, 'saddlepanel': .62, 'brass': .48,
        'pin': .69, 'bead': .18, 'steel': .14, 'darksteel': .10,
    }.get(chart.material, 0.)


def softly_worn_context(ctx):
    return SimpleNamespace(P=ctx.P, N=ctx.N, cvx=gaussian_filter(ctx.cvx, 1.15 * ctx.ss),
                           ao=ctx.ao, mm_per_texel=ctx.mm_per_texel, chart=ctx.chart)


def finish(ctx, colour, seed, gloss=.23, edge=.25, wear=None, contact=0.):
    """Quiet base finish with seam dirt and continuous wear on touched edges."""
    p = ctx.P
    grain = value(p * 1.32, seed)
    mottle = fbm(p * .062, 3, seed=seed + 1)
    recess = crevice(ctx)
    rub = edge_wear(ctx, .012, .038, seed + 5) * (edge + contact * .35)
    touch = contact * smoothstep(.46, .71, fbm(p * .15, 3, seed=seed + 7))
    a = colour * (.87 + .27 * mottle + .12 * (grain - .5))[..., None]
    a *= (1 - .26 * recess - .13 * touch)[..., None]
    a = mix(a, colour * 1.85 if wear is None else wear, rub)
    s = gloss + .20 * rub + .09 * touch - .067 * recess + .024 * (grain - .5)
    h = .013 * (grain - .5) - .035 * recess
    return a, s, h


# Each overlapping bracket has a growth crust above a curled rim and a fan of gills below it.
CAP = [
    (-1., .00), (-.96, .13), (-.81, .29), (-.61, .38), (-.39, .465), (-.08, .49), (.16, .46),
    (.36, .40), (.51, .352), (.67, .28), (.83, .20), (.94, .10), (1., .012), (.96, -.06),
    (.82, -.09), (.62, -.11), (.35, -.15), (.08, -.16), (-.15, -.14), (-.37, -.12),
    (-.56, -.085), (-.74, -.076), (-.90, -.049),
]
UNDERSIDE = [
    (-1., .016), (-.9, .035), (-.66, .021), (-.4, -.014), (-.17, -.021), (.1, -.03),
    (.39, -.024), (.59, -.01), (.83, .025), (1., .025), (.92, -.087), (.85, -.14),
    (.68, -.275), (.46, -.344), (.24, -.395), (.03, -.413), (-.18, -.39), (-.39, -.343),
    (-.64, -.268), (-.81, -.17), (-.94, -.08),
]
CHEEK_SHELVES = [
    (-420., -60., 31., -.33), (-374., -26., 48., -.26), (-323., -22., 39., .23),
    (-290., -49., 31., .32), (-357., -50., 52., .08), (-395., -62., 32., -.27),
    (-315., -65., 31., .22), (-272., -62., 22., .32),
]
FRAME_SHELVES = [
    (-243., -103., 26., -.11), (-204., -106., 38., -.03), (-158., -103., 24., .41),
    (-89., 10., 17., .18), (-64., 14., 21., -.24), (-45., 8., 14., .13),
    (121., -28., 18., .46), (147., -11., 23., .36), (160., 3., 17., -.13),
]
LID_SHELVES = [
    (-220., -5., 20., -.31), (-180., 9., 27., .31), (-142., 8., 23., -.30),
    (-198., 0., 29., .18), (-154., -8., 26., -.30), (-114., 1., 22., .24),
]


def fan_basis(u, v, shelf):
    z, y, scale, angle = shelf
    c, s = np.cos(angle), np.sin(angle)
    u0, v0 = u - z, v - y
    return c * u0 + s * v0, -s * u0 + c * v0, scale


def shell_fields(fwd, side, scale):
    cap = sd_polygon(fwd / scale, side / scale, CAP) * scale
    underside = sd_polygon(fwd / scale, side / scale, UNDERSIDE) * scale
    phase = np.hypot(fwd * .69, side + scale * .40) / scale
    return cap, underside, phase


def gill_fields(fwd, side, scale):
    angle = np.arctan2(fwd * .49, side + scale * .66)
    phase = angle * (scale * .32 + 1.1) + .26 * np.sin(angle * 5.5) + fwd * .021
    return smoothstep(.12, .88, np.cos(phase * 2 * np.pi))


def cropped_ctx(ctx, mask):
    return SimpleNamespace(P=ctx.P[mask], N=ctx.N[mask], cvx=ctx.cvx[mask], ao=ctx.ao[mask],
                           mm_per_texel=ctx.mm_per_texel, chart=ctx.chart)


def fungus(ctx, a, s, h, u, v, face, spec, seed, dim=1., gloss=.27):
    q, w, scale = fan_basis(u, v, spec)
    inside = (np.abs(q) < scale + 4.) & (np.abs(w) < scale * .56 + 4.) & (face > .01)
    if not inside.any():
        return a, s, h
    local = cropped_ctx(ctx, inside)
    q, w, mask = q[inside], w[inside], face[inside]
    ac, sc, hc = a[inside], s[inside], h[inside]
    cap, under, phase = shell_fields(q, w, scale)
    bite = (value(local.P * .48, seed + 11) - .5) * 1.1
    dark_edge = aa(np.minimum(cap, under) - 1.3 + bite, local) * mask
    ac = mix(ac, GROUND, dark_edge * .55)

    gills = gill_fields(q, w, scale) * smoothstep(scale * .03, -scale * .25, w)
    under_colour = mix(GILLS * dim, SHADE * dim, gills * .64)
    under_colour = mix(under_colour, JADE_DARK * dim, .42 * smoothstep(.54, .21, phase))
    ac, sc, hc, under_cov = brushed(ac, sc, hc, under + bite, q, w, under_colour, local, seed,
                                    mask=mask, width=2.5, dry=.52, chip=.14, gloss=gloss,
                                    thick=.10, wear_edges=.10, dirt=SHADE)
    hc -= .10 * gills * under_cov

    annular = phase + .018 * np.sin(q / scale * 13.) + .024 * fbm(local.P * .37, 3, seed=seed + 60)
    band = (.5 + .5 * np.cos(2 * np.pi * annular * 5.1)) ** 3
    pigment = mix(SHADE, BONE, smoothstep(.28, .71, annular))
    pigment = mix(pigment, GILLS, .47 * band * smoothstep(.20, .58, annular))
    lit = smoothstep(.23, -.70, q / scale) + .26 * band
    pigment = mix(pigment, IVORY, smoothstep(.56, .89, annular) * np.minimum(1., .63 + .45 * lit))
    tangential = np.arctan2(q * .69, w + scale * .41) * scale
    ac, sc, hc, _ = brushed(ac, sc, hc, cap + bite, tangential, annular * scale, pigment * dim,
                            local, seed + 61, mask=mask, width=2.6, dry=.66, chip=.18,
                            gloss=gloss, thick=.13, wear_edges=.12, dirt=SHADE)
    lip = aa(np.abs(cap + 1.1 + bite) - .65, local) * smoothstep(scale * .07, -scale * .16, w)
    ac = mix(ac, IVORY * dim, lip * mask * (.52 + .24 * band))
    hc += .10 * lip * mask
    a[inside], s[inside], h[inside] = ac, sc, hc
    return a, s, h


# Roots are authored in side projection so a branch meets the same position on either side of a panel seam.
SIDE_ROOTS = [
    (3.2, .4, [(-467,-67),(-436,-53),(-397,-58),(-365,-49),(-322,-65),(-284,-60),(-242,-77),(-206,-105),(-158,-105),(-116,-94),(-81,-70)]),
    (2.5, .2, [(-367,-46),(-327,-29),(-296,-8),(-259,13),(-220,22),(-184,23),(-147,16),(-112,23),(-82,15),(-51,18),(-13,18),(31,16),(65,22),(100,19),(137,9),(162,-1)]),
    (1.9, .16, [(-337,-60),(-305,-83),(-274,-85),(-241,-97),(-212,-113),(-182,-123),(-152,-116),(-123,-110)]),
    (1.62,.14, [(-425,-55),(-430,-39),(-443,-25),(-447,-9),(-438,6),(-446,17)]),
    (1.75,.15, [(-399,-58),(-409,-76),(-427,-79),(-443,-86),(-452,-100)]),
    (1.45,.16, [(-304,-70),(-275,-67),(-253,-63),(-234,-52),(-216,-57)]),
    (1.17,.10, [(-262,-87),(-250,-101),(-232,-107),(-222,-116),(-207,-119)]),
    (1.4,.15, [(-201,-110),(-195,-92),(-182,-84),(-168,-86),(-152,-80),(-136,-67)]),
    (1.25,.13, [(-185,22),(-163,30),(-148,25),(-133,31),(-117,40)]),
    (1.1,.11, [(-146,17),(-131,12),(-114,10),(-101,3),(-97,-7)]),
    (1.46,.12, [(-66,17),(-61,34),(-51,51),(-44,73),(-39,84),(-40,109)]),
    (1.48,.13, [(-48,58),(-40,63),(-33,75),(-24,87)]),
    (1.6,.15, [(-52,17),(-76,2),(-89,-22),(-94,-42),(-90,-55),(-96,-66)]),
    (1.33,.14, [(11,18),(27,27),(44,28),(65,39),(74,52)]),
    (1.4,.11, [(78,22),(102,25),(119,39),(132,49),(134,72),(129,89)]),
    (2.1,.24, [(169,21),(153,5),(142,-7),(132,-26),(114,-45),(107,-65),(83,-87),(76,-103),(54,-111)]),
    (1.17,.12, [(132,-27),(144,-37),(159,-42),(176,-34)]),
    (1.04,.10, [(112,-49),(98,-44),(92,-32),(86,-19),(83,-6)]),
]
TOP_ROOTS = [
    (2.5,.25, [(-278,2),(-247,-7),(-220,1),(-193,-11),(-173,-15),(-148,-5),(-121,8),(-95,4),(-66,-12),(-35,-9),(-6,-17),(21,-9),(52,-12),(74,-3)]),
    (1.4,.13, [(-247,-7),(-237,-14),(-214,-18),(-195,-24),(-175,-24),(-158,-30)]),
    (1.5,.12, [(-207,-5),(-195,11),(-173,16),(-155,24),(-132,21),(-118,26)]),
    (1.5,.12, [(-153,-7),(-137,-14),(-113,-20),(-93,-19),(-75,-24)]),
    (1.07,.12, [(-96,4),(-77,12),(-59,14),(-41,10),(-20,17),(2,22),(30,18)]),
    (1.07,.12, [(13,-12),(31,-2),(45,10),(65,9),(77,15)]),
]


def curved_stroke(canvas, points, start, end):
    points = np.asarray(points)
    knots = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    t = np.linspace(0, knots[-1], max(10, int(knots[-1] / 2.4)))
    widths = end + (start - end) * (1. - t / knots[-1]) ** .68
    canvas.stroke(CubicSpline(knots, points, axis=0, bc_type='natural')(t), widths)


@lru_cache(maxsize=2)
def root_canvas(top):
    roots = TOP_ROOTS if top else SIDE_ROOTS
    all_points = np.vstack([points for _, _, points in roots])
    origin = all_points.min(axis=0) - 12
    size = all_points.max(axis=0) + 12 - origin
    canvas = E.Canvas(*size, 4.5)
    for start, end, points in roots:
        curved_stroke(canvas, points - origin, start, end)
    field = np.clip(canvas.inside, -10, None)
    return origin, canvas, field


def mycelium(ctx, a, s, h, u, v, face, top=False, dim=1.):
    if not np.any(face > .01):
        return a, s, h
    origin, cv, dist = root_canvas(top)
    d = cv.sample(u - origin[0], v - origin[1], dist + 10.) - 10.
    p = ctx.P
    fleck = value(p * .74, 361)
    ribbon = smoothstep(-4.1, .7, d) * face
    a = mix(a, JADE_DARK * dim, ribbon * (.38 + .32 * fleck))
    network = aa(-d + .17 * (fleck - .5), ctx) * face
    core = mix(JADE, GILLS, smoothstep(-.1, 1.9, d) * (.67 + .28 * fleck)) * dim
    a = mix(a, core, network * (.72 + .24 * fleck))
    s = mix(s, .31, network * .72)
    h += .081 * network

    # Spore dust hugs the colonies, with a sparse drift down from the large gills.
    haze = np.exp(-((u + (175 if top else 369)) / (76 if top else 119)) ** 2
                  - ((v + (9 if top else 59)) / (19 if top else 29)) ** 2)
    speck, _, _ = cells(np.stack([u, v], axis=-1) * .34, seed=602)
    dust = smoothstep(.35, .13, speck) * smoothstep(.41, .69, fbm(p * .119, 3, seed=512))
    dust *= face * np.maximum(haze, .58 * ribbon)
    a = mix(a, GILLS * dim, dust * .83)
    return a, s, h + .022 * dust


def side_growth(ctx, a, s, h, shelves):
    p = ctx.P
    z, y = p[..., 2], p[..., 1]
    face = smoothstep(.30, .76, np.abs(ctx.N[..., 0]))
    if not np.any(face > .01):
        return a, s, h
    u, v = hand(z, y, 621, amp=.91, fine=.20)
    if p[..., 0].mean() < 0:
        v += 1.45 * np.sin((u + 409.) * .047)
    a, s, h = mycelium(ctx, a, s, h, u, v, face)
    for i, shelf in enumerate(shelves):
        a, s, h = fungus(ctx, a, s, h, u, v, face, shelf, 691 + i * 37)
    return a, s, h


# Panel coordinates follow the existing metal faces. Relief is baked from continuous rounded height fields.
RECEIVER_PANEL = [(1,43), (6,40), (100,40), (116,43), (118,52), (111,54), (7,53)]
NOSE_PANEL = [(139,57), (140,95), (147,103), (155,103), (160,92), (160,57), (154,51), (144,51)]


def panel_design(key):
    if key == 'bridge':
        return M.bridge_badge_outline(), [
            (-15,114,8.2,-.42), (1,118,9.,.25), (45,117,13.8,-.15),
            (61,112,10.,.24), (86,120,9.1,.23), (112,117,8.8,-.35),
        ], [(-27,116),(-1,111),(22,118),(46,110),(64,112),(86,115),(108,112),(131,118)]
    if key == 'receiver':
        return M.rounded(RECEIVER_PANEL, [2,2,4,2,2,2,2]), [
            (24,47.6,5.5,-.18), (51,47.8,6.1,.15), (58,46.1,4.7,.14), (94,47.3,5.8,-.11),
        ], [(8,48),(25,46),(39,48.1),(55,46),(71,46.7),(94,46.2),(111,48.7)]
    return M.rounded(NOSE_PANEL, [3,3,3,3,3,4,3,3]), [
        (150,64,6.7,-.26), (153,70,5.1,.22), (150,93,5.5,.26),
    ], [(149,56),(150,64),(154,72),(149,79),(150,88),(150,96)]


@lru_cache(maxsize=3)
def engraving_canvas(key):
    outline, shelves, runner = panel_design(key)
    origin = outline.min(axis=0) - 1.5
    cv = E.Canvas(*(outline.max(axis=0) + 1.5 - origin), 7.)
    x, y = cv.grid()
    z, y = x + origin[0], y + origin[1]
    edge = distance_transform_edt(E.polygon_mask(cv, outline - origin)) / cv.ppm
    narrow = key != 'bridge'
    lip = 1.35 if narrow else 2.30
    width = .67 if narrow else 1.10
    band = smoothstep(width, .08, np.abs(edge - lip))
    braid = np.cos((z + .76 * y + edge * 1.3) * (3.0 if narrow else 2.35))
    cv.gold = (band * (1 - .52 * smoothstep(.67, .94, braid))).astype('f4')
    field = edge > lip + width + .75
    cv.fill(field)

    rng = np.random.default_rng({'bridge': 723, 'receiver': 816, 'nose': 337}[key])
    reserve = np.zeros(edge.shape, dtype=bool)
    for shelf in shelves:
        q, w, r = fan_basis(z, y, shelf)
        cap, under, phase = shell_fields(q, w, r)
        # A rounded cap flares at the outer rim. Its underside is cut into radiating folds.
        fan = np.maximum(np.minimum(-cap, .88), np.minimum(-under, .54))
        reserve |= (np.minimum(cap, under) < (.75 if narrow else 1.32))
        cv.inside = np.maximum(cv.inside, fan.astype('f4'))
        gills = gill_fields(q, w, r) * (under < -.14) * (cap > .12)
        growth = (.5 + .5 * np.cos(phase * 16.)) ** 6 * (cap < -.36)
        cv.cut = np.maximum(cv.cut, (.70 * gills + .23 * growth).astype('f4'))
        for _ in range(4):
            shift = rng.normal(0, [.60 * r, .21 * r]) + [0, -.46 * r]
            c = np.array(shelf[:2]) - origin + shift
            rad = rng.uniform(.21, .59) * min(1.4, r / 5)
            cv.dot(c, rad)

    # Fill between the gilled caps with densely branched scrollwork tied to one runner.
    runner = np.asarray(runner) - origin
    curved_stroke(cv, runner, .56 if narrow else .89, .31 if narrow else .44)
    E.scroll_field(cv, field & ~reserve, r_max=3.1 if narrow else 6.2,
                   r_min=1.5 if narrow else 2.25, gap=.30, seed=723,
                   limit=40, fill=1.05 if narrow else 1.58)
    cv.inside = np.minimum(cv.inside, edge - (lip + width + .82)).astype('f4')
    cv.cut *= field
    cv.cut = np.maximum(cv.cut, np.maximum(0., 1. - np.abs(edge - (lip + width + .33)) / .46))
    cv.layers(shoulder=.55)
    return origin, cv


def etched(ctx, a, s, h, key):
    p = ctx.P
    face = smoothstep(.61, .92, np.abs(ctx.N[..., 0]))
    if not np.any(face > .01):
        return a, s, h
    origin, cv = engraving_canvas(key)
    z, y = p[..., 2] - origin[0], p[..., 1] - origin[1]
    relief, cut, rim, ground = [layer * face for layer in cv.at(z, y)]
    grain = value(p * 3.6, 405)
    rub = .73 + .26 * smoothstep(.29, .69, fbm(p * .16, 3, seed=412))
    bright = SILVER * (.41 + .31 * rub + .11 * grain)[..., None]
    a = mix(a, GROUND * (.87 + .34 * grain)[..., None], ground * .91)
    a = mix(a, bright, relief * rub * (.60 + .40 * relief))
    a = mix(a, mix(SILVER, JADE, .36), rim * .78)
    a *= (1 - .60 * cut)[..., None]
    s = mix(s, .20, ground)
    s = mix(s, .53, relief * rub + rim * .53) - .15 * cut
    return a, s, h + .34 * relief + .21 * rim - .15 * cut - ground * (.10 + .045 * grain)


def magazine_window(ctx, a, s, h):
    """An elongated moulded window, tinted over a ribbed insert and a sediment line."""
    p = ctx.P
    z, y = p[..., 2], p[..., 1]
    face = smoothstep(.35, .87, np.abs(ctx.N[..., 0]))
    if not np.any(face > .01):
        return a, s, h
    window_dist = sd_polygon(z, y, [(-252,49),(-241,68),(-134,67),(64,64),(78,60),
                                     (66,47),(-128,45),(-240,44)])
    seam = aa(window_dist - .8, ctx) * face
    pane = aa(window_dist + 1.9, ctx) * face
    bevel = aa(np.abs(window_dist + .15) - .62, ctx) * face
    stripe = smoothstep(49, 53, y) * smoothstep(66, 56, y)
    wash = fbm(p * np.array([.40, .13, .08]), 3, seed=229)
    rib = z - .74 * (y - 54.) + 1.2 * np.sin(y * .29)
    ridges = smoothstep(.06, .53, np.cos(rib * .61)) ** 2
    mould = mix(GLASS, JADE_DARK, (.25 + .51 * stripe + .16 * wash) * ridges)
    sill = aa(np.abs(y - 48.9 - .005 * (z + 110)) - 1.08, ctx)
    mould = mix(mould, GILLS, sill * (.32 + .20 * wash))
    a = mix(a, GROUND, seam * .86)
    a = mix(a, mould, pane)
    a = mix(a, JADE, bevel * (.44 + .22 * wash))
    return a, s + .14 * pane + .08 * bevel, h - .22 * seam + .10 * bevel + .061 * ridges * pane


def cassette(ctx, material):
    p = ctx.P
    z, u, y = p[..., 2], p[..., 0], p[..., 1]
    cap = smoothstep(-264., -271., z)
    front = smoothstep(76., 85., z)
    if material == 'magcap':
        return finish(ctx, CHARCOAL, 101, gloss=.23, edge=.27, wear=SLATE, contact=.74 * cap)
    if material == 'cassette':
        a, s, h = finish(ctx, GLASS, 119, gloss=.29, edge=.20, wear=JADE, contact=cap * .84 + front * .51)
        a, s, h = magazine_window(ctx, a, s, h)
        a = mix(a, CHARCOAL, np.maximum(cap, front) * .92)
        seam = aa(np.minimum(np.abs(z + 268), np.abs(z - 82)) - 1.05, ctx)
        a = mix(a, GROUND, seam * .83)
        h -= .16 * seam
        lid = smoothstep(.36, .83, ctx.N[..., 1])
        rib = y - 42. - .007 * (z + 121.)
        rail = aa(np.abs(rib) - .74, ctx) * (1 - cap) * (1 - front) * (1 - lid)
        a = mix(a, JADE, .48 * rail)
        h += .09 * rail
    else:
        a, s, h = finish(ctx, BLACKENED, 751, gloss=.30, edge=.31, wear=JADE)
        lid = smoothstep(.49, .91, ctx.N[..., 1])
    if not np.any(lid > .01):
        return a, s, h
    zz, xx = hand(z, u, 521, .62, .17)
    a, s, h = mycelium(ctx, a, s, h, zz, xx, lid, top=True, dim=.85)
    for i, shelf in enumerate(LID_SHELVES):
        a, s, h = fungus(ctx, a, s, h, zz, xx, lid, shelf, 833 + i * 37, dim=.72, gloss=.19)
    return a, s, h


def matte_grip(ctx, material):
    p = ctx.P
    a, s, h = finish(ctx, RUBBER if material == 'rubber' else CHARCOAL, 49, edge=.14, contact=.84)
    if material == 'rubber':
        d, _, _ = cells(np.stack([p[..., 0] * .48, p[..., 1] * .49], -1), seed=610)
        dot = smoothstep(.49, .16, d) * smoothstep(.65, .98, np.abs(ctx.N[..., 2]))
        return a * (1 + .16 * dot)[..., None], s - .06 * dot, h + .053 * dot
    if ctx.chart.name.startswith('frame.') and ctx.chart.name.endswith('.floor'):
        y, z = p[..., 1], p[..., 2]
        i = (.84 * y + .56 * z) * .36
        j = (.88 * y - .64 * z) * .36
        lozenge = smoothstep(.43, .88, np.sin(np.pi * i) ** 2 * np.sin(np.pi * j) ** 2)
        worn = smoothstep(.65, .38, fbm(p * .19, 3, seed=541))
        return a * (1 + .32 * lozenge * worn)[..., None], s - .055 * lozenge, h + .14 * lozenge * worn
    stipple = smoothstep(.50, .83, value(p * .73, seed=23))
    return a * (1 + .21 * stipple)[..., None], s - .05 * stipple, h + .058 * stipple


def heel_ivory(p):
    grain = fbm(p * np.array([.38, .065, .37]), 3, seed=425)
    pores = smoothstep(.59, .76, grain)
    return BONE * (.77 - .28 * pores)[..., None], .20 - .06 * pores, -.046 * pores


def hardware(ctx, material):
    p = ctx.P
    name = ctx.chart.name
    if material == 'cavity':
        return finish(ctx, GROUND * .29, 981, gloss=.13, edge=.02)
    if material == 'bead':
        return finish(ctx, BONE, 607, gloss=.37, edge=.14)
    if material == 'brass':
        return finish(ctx, JADE_DARK, 701, gloss=.40, edge=.28, wear=SILVER)
    if material == 'control':
        return finish(ctx, JADE_DARK, 535, gloss=.27, edge=.25, wear=JADE, contact=.64)
    if name.startswith('heel.spacer'):
        return heel_ivory(p)
    if material == 'pin':
        return finish(ctx, SILVER * .42, 104, gloss=.39, edge=.27, wear=SILVER)

    a, s, h = finish(ctx, STEEL if material == 'steel' else BLACKENED,
                     355, gloss=.28, edge=.28, wear=SILVER * .64)
    if name.startswith('muzzle'):
        z = p[..., 2]
        collar = aa(np.abs(z - 224.) - 2.9, ctx)
        carbon = smoothstep(223., 241., z) * .61
        a = mix(a, SILVER * .49, collar * .87)
        a = mix(a, GROUND * .6, carbon)
        s += .19 * collar - .097 * carbon
    if material == 'etch':
        return etched(ctx, a, s, h, 'bridge')
    if name.startswith('charge.guide'):
        return etched(ctx, a, s, h, 'receiver')
    if material == 'saddlepanel':
        return etched(ctx, a, s, h, 'nose')
    if name.startswith(('saddle.rear', 'saddle.front', 'bed.lip')):
        return side_growth(ctx, a, s, h, ())
    return a, s, h


def frame(ctx, material):
    p = ctx.P
    z, y = p[..., 2], p[..., 1]
    thumb = np.exp(-((z + 80.) / 43.) ** 2 - ((y + 59.) / 34.) ** 2)
    support = np.exp(-((z - 92.) / 38.) ** 2 - ((y + 74.) / 37.) ** 2)
    shoulder = .5 * smoothstep(-414, -489, z)
    contact = np.maximum(np.maximum(thumb, support), shoulder)
    col = {'polymer': CHARCOAL, 'stock': SLATE, 'portrait': STEEL}[material]
    a, s, h = finish(ctx, col, 173, gloss=.24, edge=.12, wear=SLATE * 1.45, contact=contact)
    scuff = scratches(p, .31, 182, scale=.27, px=max(ctx.mm_per_texel)) * contact
    a = mix(a, SILVER * .25, scuff * .35)
    if material == 'portrait':
        edge = -sd_polygon(z, y, M.cheek_outline())
        border = aa(np.abs(edge - 2.10) - .74, ctx)
        a = mix(a, JADE, border * .69)
        h += .11 * border
    shelves = CHEEK_SHELVES if material != 'polymer' else FRAME_SHELVES
    a, s, h = side_growth(ctx, a, s, h, shelves)
    if ctx.chart.name.startswith('stock.'):
        # Carry the bone finish across the two coplanar surfaces at the heel's lap joint.
        overlap = smoothstep(-474.7, -476.2, z)
        ivory, gloss, height = heel_ivory(p)
        a, s, h = mix(a, ivory, overlap), mix(s, gloss, overlap), mix(h, height, overlap)
    return a, s, h


def paint(ctx):
    local = softly_worn_context(ctx)
    material = ctx.chart.material
    if material in ('cassette', 'cassetterelief', 'magcap'):
        a, s, h = cassette(local, material)
    elif material in ('grip', 'rubber'):
        a, s, h = matte_grip(local, material)
    elif material in ('portrait', 'stock', 'polymer'):
        a, s, h = frame(local, material)
    else:
        a, s, h = hardware(local, material)
    return dict(albedo=np.clip(a, 0, 1).astype('f4'), smooth=np.clip(s, .055, .69).astype('f4'),
                height=(h * .001).astype('f4'))
