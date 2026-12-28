"""Paint jewel glass, relief engraving and carved walnut onto SHATTERGLASS."""

from functools import lru_cache

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image, ImageDraw

from . import m1911_model as M, shapes as S
from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, to_srgb, value

BLUE = srgb('#282a34')
SHADE = srgb('#14141b')
WORN = srgb('#626877')
OXIDE = srgb('#614037')
LEAD = srgb('#111420')
LEAD_EDGE = srgb('#454858')
SILVER = srgb('#bab8b0')
TARNISH = srgb('#5a505b')
BRASS = srgb('#aa8452')
COPPER = srgb('#a07451')
COPPER_DEEP = srgb('#4f372c')
PIGMENT = srgb('#7b2b34')
WOOD_DEEP = srgb('#2f151d')
WOOD_BARE = srgb('#965b48')
F32 = np.float32
PALETTE = {
    'ruby': ('#35031b', '#ff3455'),
    'wine': ('#21051e', '#bd1b59'),
    'cobalt': ('#08154d', '#3d72ff'),
    'sapphire': ('#050d3d', '#25b8ff'),
    'emerald': ('#042c23', '#29dfa1'),
    'amber': ('#6c2404', '#ffbb2d'),
    'topaz': ('#4a0612', '#ff8b2e'),
    'honey': ('#9b552b', '#ffedb0'),
    'violet': ('#250a46', '#b465ff'),
    'amethyst': ('#200a49', '#852ee6'),
    'pearl': ('#624d5f', '#ffe0ad'),
}
METAL = {'rubbing', 'magsteel', 'bronze', 'gunmetal', 'stud', 'port'}
AO_GROUPS = [(lambda ch, g=g: ch.group == g, lambda ch, g=g: ch.group == g) for g in M.GROUPS]


def metallic(chart):
    if chart.material in ('ornament', 'crown'):
        # The maps share one metallic value per chart. Preserve coloured
        # transmission in the panes while retaining reflection in the steel.
        return .36
    return float(chart.material in METAL)


def ellipse(cx, cy, rx, ry, start=0, stop=2*np.pi, n=48):
    a = np.linspace(start, stop, n)
    return np.column_stack([cx + rx*np.cos(a), cy + ry*np.sin(a)])


def rounded_panel(points, radii):
    return S.ccw(M.rounded(points, radii))


def paint_cells(cv, perimeter, panes, voids=(), bead=.96, inset=2.45):
    """Build a lead seam and an independent transmission gradient per pane."""
    fragment = Image.new('L', (cv.w, cv.h))
    draw = ImageDraw.Draw(fragment)

    def polygon(vertices, label):
        draw.polygon([tuple(point) for point in (np.asarray(vertices)*cv.ppm-.5)], fill=label)

    for i, (vertices, _) in enumerate(panes, 1):
        polygon(vertices, i)
    for vertices in voids:
        polygon(vertices, 0)
    face = E.polygon_mask(cv, S.offset(perimeter, -inset))
    ids = np.where(face, np.asarray(fragment), 0)
    gray = np.zeros(ids.shape, F32)
    edge = np.zeros((*ids.shape, 3), F32)
    center = np.zeros_like(edge)
    for i, (_, color) in enumerate(panes, 1):
        pane = ids == i
        rows, cols = np.nonzero(pane)
        if not len(rows):
            continue
        area = np.s_[max(0, rows.min()-1):rows.max()+2, max(0, cols.min()-1):cols.max()+2]
        gray[area] += distance_transform_edt(pane[area]).astype(F32) / cv.ppm
        edge[pane], center[pane] = (srgb(c) for c in PALETTE[color])
    cv.fill(E.polygon_mask(cv, perimeter))
    cv.wall = gray - bead
    cv.edge, cv.center = edge, center
    cv.broken = face & (ids == 0)
    cv.line(perimeter, .36, 'cut', closed=True)
    cv.line(S.offset(perimeter, -.96), .48, 'gold', closed=True)
    return cv


def quarries(x, y, colors, seed):
    """Fit adjacent glass quarries around the figure using shared corners."""
    rng = np.random.default_rng(seed)
    z, h = np.meshgrid(x, y)
    corners = np.stack((z, h), axis=-1).astype(F32)
    corners[1:-1, 1:-1] += rng.uniform((-6.5, -3.7), (6.5, 3.7), corners[1:-1, 1:-1].shape)
    return [
        (corners[[row, row, row+1, row+1], [col, col+1, col+1, col]], color)
        for row, band in enumerate(colors) for col, color in enumerate(band)
    ]


def eye_panes(cx, cy, scale=1., direction=1):
    """Cut the eye as pale sclera and overlapping amber iris sectors."""
    x = np.linspace(-1, 1, 51)
    lens = np.stack([x, .98*(1-x*x)**1.18*(1-.17*x)], -1)
    lower = np.stack([x, -.81*(1-x*x)**1.40*(1+.13*x)], -1)[::-1]
    eye = np.concatenate([lens, lower]) * [52*direction*scale, 16.7*scale] + [cx, cy]
    ix = cx + 4.5*direction*scale
    iy = cy + .85*scale
    iris = ellipse(ix, iy, 16.1*scale, 13.5*scale)
    colors = ('amber', 'topaz', 'wine', 'topaz', 'amber', 'honey')
    sectors = []
    angles = np.radians([-36, 13, 71, 153, 212, 277, 324])
    for a, b, color in zip(angles[:-1], angles[1:], colors):
        arc = ellipse(ix, iy, 16.1*scale, 13.5*scale, a, b, n=16)
        sectors.append((np.vstack(([ix, iy], arc)), color))
    pupil = ellipse(ix+1.2*direction*scale, iy+.45*scale, 6.6*scale, 8.65*scale)
    return [(eye, 'pearl'), (iris, 'amber'), *sectors], pupil


def fractures(cv, paths):
    cv.crack = np.zeros((cv.h, cv.w), F32)
    for points in paths:
        cv.line(points, .20, 'crack')


def scroll_rail(cv, start, end, y, direction, seed, spacing=16., depth=4.):
    """Chase a vine with offset acanthus leaves and a few larger scrolls."""
    rng = np.random.default_rng(seed)
    count = max(1, round((end-start)/spacing))
    centers = np.linspace(start, end, 2*count+1)[1::2]
    runner_x = np.linspace(start, end, max(12, int(end-start)))
    phase = (runner_x - start) * (2*np.pi / spacing)
    runner = np.column_stack([runner_x, y + direction * (.76*np.sin(phase*.51) + .27*np.sin(phase*1.23))])
    cv.stroke(runner, .50 * np.sin(np.linspace(.12, np.pi-.12, len(runner)))**.35)
    for i, x in enumerate(centers):
        x += rng.uniform(-2., 2.)
        stem_y = np.interp(x, runner[:, 0], runner[:, 1])
        curl = direction * rng.choice((-1, 1))
        r = depth * rng.uniform(.74, 1.)
        if i % 3 != 1:
            center = (x, y+curl*.35)
            pts, widths, _, _ = E.spiral(center, r, rng.uniform(.97, 1.34), curl,
                                        np.pi+curl*rng.uniform(.12, .58), n=52)
            cv.stroke([(x-r-1.8, stem_y), (x-r, (stem_y+pts[0, 1])/2), pts[0]], [.33, .43, .52])
            cv.stroke(pts, widths*1.55)
            cv.dot(pts[-1], .48)
            cv.line(pts[6:26], .075)
        for dx, angle, length, bend, width in (
            (.65, curl*rng.uniform(.46, .73), rng.uniform(1.08, 1.53)*r, curl*.38, 1.05),
            (1.17, -curl*rng.uniform(.53, .78), rng.uniform(.78, 1.13)*r, -curl*.59, .78),
            (-.62, -curl*1.04, rng.uniform(.73, 1.05)*r, curl*.55, .85),
        ):
            root = (x+dx*r, np.interp(x+dx*r, runner[:, 0], runner[:, 1]))
            leaf, thickness = E.leaf(root, angle, length, bend, width)
            cv.stroke(leaf, thickness)
            cv.line(leaf[3:-4], .065)


SIDE_ORIGIN = (147, 24)


@lru_cache(maxsize=2)
def side_canvas(side):
    cv = E.Canvas(266, 50, 8)
    perimeter = rounded_panel([(13, 8), (29, 3), (221, 3), (250, 10),
                               (245, 36), (221, 44), (31, 44), (15, 34)],
                              [4, 4, 5, 5, 5, 5, 4, 3.5])
    panes = quarries([6, 40, 71, 96, 127, 156, 186, 214, 242, 256],
                    [1, 15, 29, 46], [
                        ('wine','cobalt','sapphire','ruby','wine','ruby','emerald','sapphire','cobalt'),
                        ('ruby','amber','emerald','sapphire','violet','violet','cobalt','emerald','amber'),
                        ('violet','ruby','sapphire','cobalt','emerald','ruby','amber','cobalt','violet'),
                    ], 21 if side > 0 else 34)
    cx, cy = (125, 23.5) if side > 0 else (128, 23)
    eye, pupil = eye_panes(cx, cy, direction=side)
    lid = eye[0][0]
    # Breaks interrupt the coloured side panes and nick the lower eyelid.
    voids = [
        [(44, 40), (51, 36), (55, 38), (62, 32), (64, 43)],
        [(181, 7), (196, 8), (189, 17), (187, 14), (179, 17)],
        [(212, 30), (220, 32), (227, 28), (223, 24), (230, 22), (214, 21)],
    ]
    if side < 0:
        voids = [np.asarray(piece)+[7*(-1)**i, 0] for i, piece in enumerate(voids)]
    def window(points):
        return np.asarray(points) * [1., .81] + [0., 6.1]

    paint_cells(cv, window(perimeter), [(window(p), c) for p, c in (*panes, *eye)],
                [window(p) for p in (*voids, pupil)], bead=1.05)
    cv.pupil = E.polygon_mask(cv, window(pupil))
    cv.reflex = E.polygon_mask(cv, window(ellipse(cx-1.5*side, cy+6.75, 2.9, 1.7, n=24)))
    breaks = [
        [(34, 18), (37, 21), (34, 25), (45, 30), (49, 33)],
        [(54, 10), (60, 12), (64, 9), (68, 10), (72, 15)],
        [(77, 24), (86, 22), (95, 26), (100, 25), (105, 22)],
        [(154, 18), (151, 21), (157, 25), (159, 29), (166, 32)],
        [(190, 17), (198, 19), (205, 16), (211, 16)],
        [(225, 35), (232, 36), (235, 32), (241, 32)],
    ]
    fractures(cv, [window(points) for points in breaks])
    cv.lid = np.zeros_like(cv.panel)
    cv.line(window(lid), .42, 'lid', closed=True)
    scroll_rail(cv, 29, 231, 4.6, side, 70, 16.3, 3.45)
    scroll_rail(cv, 27, 231, 45.95, -side, 90, 18.6, 3.32)
    # Paired acanthus scrolls terminate the window at its pointed ends.
    rng = np.random.default_rng(925)
    for x, y, r, d, tail in ((10, 14, 3.7, -1, (20, 7)), (10, 31, 4.4, 1, (19, 41)),
                              (242, 8, 3.7, 1, (234, 4.6)), (251, 15, 3.0, -1, (246, 10)),
                              (253, 31, 4.5, 1, (247, 39)), (245, 43, 4.4, -1, (235, 46))):
        E.scroll(cv, (x, y), r, d, d*np.pi*.75, rng, tail)
    cv.inside[cv.panel > 0] = -1000
    return cv


CROWN_ORIGIN = (63, -17)


@lru_cache(maxsize=1)
def crown_canvas():
    cv = E.Canvas(293, 34, 8)
    outline = rounded_panel([(4, 16), (21, 6), (259, 6), (287, 14), (287, 20),
                             (259, 28), (21, 28), (4, 19)], [2, 4, 5, 3, 3, 5, 4, 2])
    panes = quarries([3, 31, 49, 80, 107, 139, 165, 192, 215, 239, 264, 289],
                    [4, 17, 30], [
                        ('ruby','wine','sapphire','emerald','cobalt','amber','cobalt','violet','emerald','wine','ruby'),
                        ('amber','ruby','cobalt','violet','sapphire','amber','sapphire','cobalt','ruby','violet','amber'),
                    ], 23)
    lozenge = [(123, 17), (144, 27), (165, 17), (144, 7)]
    paint_cells(cv, outline, [*panes, (lozenge, 'ruby')], [[(219, 16), (232, 20), (229, 12)]], bead=.85)
    fractures(cv, [[(105, 21), (112, 16), (109, 11)], [(232, 21), (239, 24), (243, 20)]])
    scroll_rail(cv, 27, 261, 3.25, 1, 69, 14.8, 2.55)
    scroll_rail(cv, 27, 261, 30.2, -1, 84, 15.8, 2.55)
    cv.inside[cv.panel > 0] = -1000
    return cv


GRIP_ORIGIN = (0, -211)


@lru_cache(maxsize=2)
def grip_canvas(side):
    cv = E.Canvas(109, 220, 8)
    field = rounded_panel([(11, 25), (10, 188), (22, 198), (66, 190),
                           (75, 177), (91, 30), (86, 19), (25, 18)], [5, 5, 5, 8, 8, 6, 6, 6])
    cv.margin = distance_transform_edt(E.polygon_mask(cv, field)).astype(F32) / cv.ppm
    cv.check_cut = np.zeros_like(cv.panel)
    cv.line(field, .52, 'check_cut', closed=True)
    cx, cy = 47+2*side, 112+5*side
    outline = ellipse(cx, cy, 22, 29)[:-1]
    panes = []
    colors = ('cobalt', 'amethyst', 'ruby', 'wine', 'violet', 'sapphire', 'emerald', 'violet')
    for i, color in enumerate(colors):
        a = np.pi/4 * (i+.5)
        arc = ellipse(cx, cy, 22.5, 29.5, a-.40, a+.40, 15)
        middle = np.array([cx+8*np.cos(a), cy+10*np.sin(a)])
        panes.append((np.vstack((middle, arc, [cx, cy])), color))
    ray = np.linspace(np.pi/8, 2*np.pi+np.pi/8, 17)
    radius = 1+.32*np.cos(8*ray)
    petal = np.column_stack([cx+9.9*radius*np.cos(ray), cy+13.6*radius*np.sin(ray)])
    paint_cells(cv, outline, [*panes, (petal, 'ruby'), (ellipse(cx, cy, 5.5, 7.4), 'honey')],
                [[(cx+13, cy-15), (cx+19, cy-18), (cx+21, cy-10), (cx+18, cy-5)]], bead=.89)
    fractures(cv, [[(cx-16, cy+12), (cx-12, cy+11), (cx-13, cy+7), (cx-6, cy+3)]])
    for sign in (-1, 1):
        E.rosette(cv, (cx, cy+sign*34), 4, petals=4)
        for a in (-1, 1):
            E.scroll(cv, (cx+a*6.6, cy+sign*30), 2.6, a*sign, np.pi/2*sign,
                     np.random.default_rng(315+10*a+sign))
    return cv


FRAME_ORIGIN = (90, -20)
INSET_ORIGIN = (246, -20)
REAR_ORIGIN = (98, 34)


@lru_cache(maxsize=1)
def frame_canvas():
    cv = E.Canvas(309, 39, 8)
    # Split around the controls and put an uninterrupted vine under the window.
    for start, end, y in ((8, 29, 30), (110, 140, 29), (151, 298, 30)):
        scroll_rail(cv, start, end, y, -1, 127+start, 16., 4.30)
        cv.line([(start-2, y-5.5), (end+2, y-5.5)], .38, 'cut')
    return cv


@lru_cache(maxsize=1)
def inset_canvas():
    cv = E.Canvas(141, 26, 8)
    outline = rounded_panel(M.FRAME_INSET, [3, 3, 3, 2, 3, 4, 3])-INSET_ORIGIN
    cv.line(S.offset(outline, -1.55), .33, 'gold', closed=True)
    inner = E.polygon_mask(cv, S.offset(outline, -2.5))
    cv.fill(inner)
    rng = np.random.default_rng(455)
    for i, (x, y, r) in enumerate(((23, 9.6, 3.0), (33, 10.8, 4.9), (46, 11.4, 4.2),
                                    (60, 11.0, 5.4), (73, 11.2, 3.9), (86, 11.2, 5.4),
                                    (100, 11.9, 4.9), (114, 13, 5.2))):
        E.scroll(cv, (x, y), r, (-1)**i, np.pi*.81, rng, (x-r-2.3, y) if i else None)
    E.rosette(cv, (18, 9.8), 2.65, petals=5)
    E.rosette(cv, (123, 12.5), 2.6, petals=5)
    cv.inside[~inner] = -1000
    return cv


@lru_cache(maxsize=1)
def rear_cartouche():
    cv = E.Canvas(55, 37, 8)
    border = rounded_panel([(4, 14), (13, 6), (33, 7), (50, 17), (44, 31), (12, 33)], 3.2)
    inner = E.polygon_mask(cv, S.offset(border, -2.3))
    cv.fill(inner)
    cv.line(border, .32, 'gold', closed=True)
    rng = np.random.default_rng(58)
    for x, y, r, direction in ((16, 20, 6, 1),(35, 20, 6, -1),
                                (24, 11, 2.8, -1),(25, 28, 2.8, 1)):
        E.scroll(cv, (x, y), r, direction, -direction*np.pi*.2, rng)
    E.rosette(cv, (25.8, 20), 3.6, petals=5)
    cv.inside[~inner] = -1000
    return cv


def mix_scalar(a, b, weight):
    return a + (b-a)*weight


def glass_field(cv, u, v, field, seed):
    wall = cv.sample(u, v, cv.wall)
    pane = ss(-.22, .25, wall)
    face = cv.sample(u, v, cv.panel)
    broken = cv.sample(u, v, cv.broken.astype(F32))
    flow = value(field * (.19, .063, .15), seed)
    ripples = value(np.stack([.35*u+.30*v, .12*v], -1), seed+2)
    warp = .68*flow+.32*ripples
    glow = ss(-.3, 5.8, wall + 1.5*(warp-.5))
    edge, bright = (np.stack([cv.sample(u, v, arr[..., k]) for k in range(3)], -1)
                    for arr in (cv.edge, cv.center))
    color = mix(edge, bright, .04+.90*glow)
    # A broad water-glass ripple catches the light inside the clear surface.
    rolled = ss(.70, .875, warp) * ss(.55, 2.85, wall)
    color = mix(color, srgb('#d9eeff'), .25*rolled)
    crack = cv.sample(u, v, cv.crack)*pane
    flare = cv.sample(u+.33, v-.31, cv.crack)*pane*(1-crack)
    color = mix(color, LEAD, .68*crack)
    color = mix(color, srgb('#c9d5ea'), .21*flare)
    lead_rim = (1-ss(-.28, .24, wall))*ss(-1.10, -.32, wall)
    lead_lit = ss(-.10, .8, wall-cv.sample(u-.44, v-.64, cv.wall))
    ground = mix(LEAD, LEAD_EDGE, (.12+.49*lead_lit)*lead_rim)
    ground = mix(ground, SHADE*.27, broken)
    if hasattr(cv, 'pupil'):
        dark = cv.sample(u, v, cv.pupil.astype(F32))
        shine = cv.sample(u, v, cv.reflex.astype(F32))
        ground = mix(ground, srgb('#110a17'), dark)
        ground = mix(ground, srgb('#ffdea2'), shine*.94)
        glow_edge = cv.sample(u+.22, v-.44, cv.lid)
        ground = mix(ground, LEAD_EDGE, .22*glow_edge)
    smooth = mix_scalar(.25 + .06*lead_rim, .85 + .05*warp, pane)
    height = -.25*broken + .29*lead_rim + pane*(.09+.18*glow+.09*(ripples-.5)) - .056*crack
    return mix(ground, color, pane), smooth, height, face


def relief(ctx, a, gloss, height, cv, u, v, recess=False, strength=1.):
    """Chased metal, with oxide at the foot and polished, rounded crests."""
    raised, cut, wire, dark = cv.at(u, v)
    if not recess:
        dark = np.zeros_like(raised)
    grain = value(ctx.P * (.38, .65, .22), 153)
    age = fbm(ctx.P/19, octaves=3, seed=177)
    crest = raised**.78
    clean = ss(.26, .76, .55*age+.45*grain)
    alloy = mix(TARNISH, SILVER, np.clip(.21+.48*clean+.22*crest, 0, 1))
    foot = cv.sample(u-.25, v+.45, cv.layers()[0])*(1-raised)
    a = mix(a, SHADE*.71, .60*dark+.40*cut+.19*foot)
    a = mix(a, alloy, strength*crest)
    a = mix(a, mix(BRASS, SILVER, .21+.37*clean), .83*wire)
    gloss = mix_scalar(gloss, .23, dark*.75)
    gloss = mix_scalar(gloss, .50 + .17*clean, np.maximum(crest, wire))
    height += .56*raised + .25*wire - .13*cut - .11*dark
    return a, gloss, height


def glazed(ctx, a, gloss, height, cv, u, v, field=None):
    color, smooth, profile, face = glass_field(cv, u, v, ctx.P if field is None else field, 107)
    a = mix(a, color, face)
    gloss = mix_scalar(gloss, smooth, face)
    height += profile*face - .15*face
    return relief(ctx, a, gloss, height, cv, u, v)


def steel(ctx, seed, tone=BLUE, edge_strength=.76):
    p, n = ctx.P, ctx.N
    haze = fbm(p / 64.0, octaves=3, seed=seed)
    patina = fbm(p / 8.7, octaves=3, seed=seed+1)
    grain = value(p * (.59, .76, .18), seed+4)
    scratches = value(p * (.58, 1.78, .031), seed+11)
    crevice = (1 - ss(.42, .88, ctx.ao)) * (.52 + .34*patina)
    high = ss(.024, .062, gaussian_filter(ctx.cvx, .85*ctx.ss))
    oil = ss(.46, .71, haze)
    rub = high * (.35 + .65*oil) * edge_strength
    abrasion = ss(.64, .91, scratches) * ss(.48, .73, patina)
    oxidation = ss(.50, .83, .69*patina+.31*grain) * (.10 + .85*crevice)
    a = mix(tone, SHADE, .21*crevice+.17*(1-haze))
    a = mix(a, OXIDE, oxidation*.43)
    a = mix(a, WORN, np.clip(rub + .14*abrasion, 0, .63))
    a *= (.86+.13*grain+.16*haze)[..., None]
    gloss = .285+.08*haze+.18*rub-.10*crevice-.12*oxidation
    height = .010*(grain-.5)-.049*abrasion-.032*oxidation
    return a, gloss, height


def grip_coordinates(z, y):
    return z - .40*(y+105) + 13, y - GRIP_ORIGIN[1]


def wood(ctx):
    p = ctx.P
    u, v = grip_coordinates(p[..., 2], p[..., 1])
    side = 1 if ctx.chart.name.startswith('scale.1') else -1
    cv = grip_canvas(side)
    seed = 311 if side > 0 else 347
    field = p.copy()
    field[..., 2] = u + 2.6*np.sin(v*.057+.4*side) + 1.2*np.sin(v*.127)
    field[..., 1] = v
    body = fbm(field*(.13, .021, .28), octaves=4, seed=seed)
    grain = fbm(field*(.20, .033, .66), octaves=3, seed=seed+1)
    pores = ss(.61, .81, value(field*(.30, .125, 1.70), seed+2))
    stain = fbm(field*(.03, .043, .047), octaves=3, seed=seed+3)
    edge = ss(.021, .052, gaussian_filter(ctx.cvx, .85*ctx.ss))
    rings = ss(.64, .92, grain+.09*np.cos(.63*field[..., 2]+.85*body))
    palm = np.exp(-((u-64)/22)**2-((v-116)/44)**2)
    a = mix(PIGMENT, WOOD_DEEP, .22+.44*body+.25*stain)
    a = mix(a, WOOD_BARE, .16*rings+.15*edge+.15*palm)
    a *= (.88+.22*grain)[..., None]
    gloss = .30+.11*body+.13*edge-.13*pores
    height = .062*(grain-.5)-.068*pores

    margin = cv.sample(u, v, cv.margin)
    medal = cv.sample(u, v, cv.panel)
    border = cv.sample(u, v, cv.check_cut)
    check = ss(.65, 1.9, margin) * (1-medal)
    check *= 1-.55*ss(.42, .71, stain)-.31*palm
    for z, y in M.SCREWS:
        check *= ss(6.2, 9.3, np.hypot(p[..., 2]-z, p[..., 1]-y))
    ca = np.abs(np.mod((u + .86*v + .3*stain)/3.38+.5, 1)-.5)*2
    cb = np.abs(np.mod((u - .86*v + .3*stain)/3.38+.5, 1)-.5)*2
    peak = np.minimum(ca, cb)
    groove = (1-ss(.02, .19, peak))*check
    height += .48*check*(peak-.50) - .20*border
    a = mix(a, WOOD_DEEP*.55, .56*groove+.70*border)
    a = mix(a, WOOD_BARE, .17*check*ss(.56, .93, peak))
    return glazed(ctx, a, gloss, height, cv, u, v, field)


def plate_relief(ctx, a, gloss, h, cv, origin, recess=False):
    return relief(ctx, a, gloss, h, cv, ctx.P[..., 2]-origin[0], ctx.P[..., 1]-origin[1], recess)


def paint(ctx):
    p = ctx.P
    mat = ctx.chart.material
    name = ctx.chart.name
    if mat == 'wood':
        a, gloss, h = wood(ctx)
    elif mat in ('ivory', 'ember'):
        tone = srgb('#c0b39c' if mat == 'ivory' else '#c76e38')
        a, gloss, h = steel(ctx, 43, tone, edge_strength=0)
    elif mat in ('cavity', 'serration'):
        tone = '#211d21' if mat == 'cavity' else '#25252b'
        a, gloss, h = steel(ctx, 61, srgb(tone), edge_strength=.02)
    elif mat == 'bronze':
        a, gloss, h = steel(ctx, 69, COPPER_DEEP, .38)
        grime = fbm(p/3.4, octaves=3, seed=67)
        polish = .18+.19*ss(.40, .75, grime) + .25*ss(.02, .067, ctx.cvx)
        a = mix(a, COPPER, polish)
        gloss = .27 + .20*polish
    elif mat in METAL:
        seed, tone = {
            'stud': (69, srgb('#60524c')), 'rubbing': (83, srgb('#554b4a')),
            'port': (82, srgb('#353031')), 'magsteel': (98, srgb('#403a41')),
            'gunmetal': (97, srgb('#3a3438')),
        }[mat]
        a, gloss, h = steel(ctx, seed, tone, .45)
        if name.startswith('underlug.'):
            a, gloss, h = plate_relief(ctx, a, gloss, h, inset_canvas(), INSET_ORIGIN, recess=True)
        elif mat == 'stud':
            screw_d = np.minimum.reduce([np.hypot(p[..., 2]-z, p[..., 1]-y) for z, y in M.SCREWS])
            across = np.minimum.reduce([np.abs(.80*(p[..., 2]-z) + .60*(p[..., 1]-y)) for z, y in M.SCREWS])
            slot = (1-ss(.5, 1.0, across))*(1-ss(3.5, 4.8, screw_d))
            a = mix(a, SHADE, slot*.88)
            h -= .29*slot
    else:
        a, gloss, h = steel(ctx, 54, BLUE, .5)
        if mat == 'ornament':
            side = -1 if name.startswith('cheek.left') else 1
            if name.endswith('.c1' if side < 0 else '.c0'):
                u, v = p[..., 2]-SIDE_ORIGIN[0], p[..., 1]-SIDE_ORIGIN[1]
                a, gloss, h = glazed(ctx, a, gloss, h, side_canvas(side), u, v)
                if side < 0:
                    a, gloss, h = plate_relief(ctx, a, gloss, h, rear_cartouche(), REAR_ORIGIN, recess=True)
        elif name.startswith('crown.'):
            u, v = p[..., 2]-CROWN_ORIGIN[0], p[..., 0]-CROWN_ORIGIN[1]
            a, gloss, h = glazed(ctx, a, gloss, h, crown_canvas(), u, v)
        elif name in ('frame.core.c0', 'frame.core.c1'):
            a, gloss, h = plate_relief(ctx, a*.68, gloss, h, frame_canvas(), FRAME_ORIGIN)
        elif mat == 'sight':
            a *= .64
            gloss *= .75
        elif mat == 'blued':
            a *= .66
    return dict(albedo=a.astype(F32), smooth=np.clip(gloss, .12, .91).astype(F32),
                height=(np.asarray(h)*.001).astype(F32), metallic=metallic(ctx.chart))


def preview(path):
    tiles = []
    for cv in (side_canvas(1), side_canvas(-1), crown_canvas(), grip_canvas(1)):
        u, v = cv.grid()
        field = np.stack([np.zeros_like(u), v, u], -1)
        color, _, _, face = glass_field(cv, u, v, field, 107)
        a = mix(BLUE, color, face)
        raised, _, wire, _ = cv.layers()
        a = mix(a, SILVER, .83*raised)
        a = mix(a, BRASS, .83*wire)
        image = Image.fromarray(np.uint8(to_srgb(a[::-1])*255))
        image.thumbnail((1200, 550), Image.Resampling.LANCZOS)
        tiles.append(image)
    canvas = Image.new('RGB', (1200, sum(i.height + 12 for i in tiles)), '#262427')
    y = 0
    for image in tiles:
        canvas.paste(image, ((1200-image.width)//2, y))
        y += image.height+12
    canvas.save(path)
