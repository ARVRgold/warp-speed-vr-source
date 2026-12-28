"""Hand-drawn sewer-rat relief, blackened steel, brass and oxblood timber."""

from functools import lru_cache

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter
from PIL import Image

from fine import engrave as E
from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import tec9_model as M
from . import shapes as S

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot)
                  for slot in (M.BODY, M.MAG, M.BOLT))
BLACK = srgb('#222628')
GUNMETAL = srgb('#303537')
SHADOW = srgb('#151819')
RUST = srgb('#593728')
BRIGHT = srgb('#aaaba1')
RELIEF_DARK = srgb('#424d4a')
RELIEF_BRIGHT = srgb('#bdb4a0')
BRASS = srgb('#b39257')
BRASS_DARK = srgb('#52422b')
OXIDE = srgb('#416c5a')
RUBY = srgb('#6e252b')
RUBY_WEAR = srgb('#b05354')
WOOD = srgb('#60292a')
WOOD_DEEP = srgb('#2b1517')
WOOD_RAW = srgb('#96755c')


def metallic(chart):
    return .72 if chart.material == 'brass' else .42 if chart.material == 'steel' else 0.


def smooth_path(points, closed=False, length=1.2):
    points = np.asarray(points, float)
    if closed:
        points = np.vstack((points, points[0]))
    stops = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(stops, points, axis=0, bc_type='periodic' if closed else 'natural')(
        np.linspace(0, stops[-1], max(4, int(stops[-1]/length)), endpoint=not closed))


def shape_distance(canvas, contour):
    """Signed distance to a hand-cut outline, restricted to its footprint."""
    win = canvas._window(contour, 2.)
    if win is None:
        return None, None
    u0, v0, u1, v1 = win
    x, y = np.meshgrid(canvas.xs[u0:u1], canvas.ys[v0:v1])
    from fine.kit import _inside
    mask = _inside(contour, np.column_stack((x.ravel(), y.ravel()))).reshape(x.shape)
    distance = (distance_transform_edt(mask)-distance_transform_edt(~mask))/canvas.ppm
    return np.s_[v0:v1, u0:u1], distance.astype(np.float32)


# The rat artwork is cut in local coordinates with +u toward its nose.
# Two poses have different forelimbs and neck angles. Each scene rotates and
# scales these poses by hand, and each tail has its own world-space path.
BODY = [(-23, 1), (-20, 8), (-13, 11), (-5, 9.4), (3, 6.0), (9, 5.4),
        (14, 5.6), (19, 3.5), (24, .9), (26.0, -.35), (23, -2.2), (17, -3.4),
        (12, -4.4), (6, -5.2), (-3, -5.5), (-12, -6.6), (-20, -4.8)]
EAR = [(7.0, 4.2), (6.3, 8.3), (8.2, 10.3), (10.1, 9.35), (11.1, 9.7), (12.4, 7.1), (11.2, 4.0)]
HAUNCH = [(-16.7, -.7), (-12.0, -4.6), (-11.5, -7.1), (-4.2, -9.3),
          (-.4, -8.5), (.35, -9.5), (-.8, -10.4), (-5.4, -11.15), (-14.7, -9.5), (-18.2, -5.9)]
FORELEG = [(5.4, -1.6), (10.5, -.4), (10.6, -4.8), (14.5, -7.5),
           (19.4, -6.9), (20.5, -8.2), (16., -9.7), (11.7, -10.), (5.2, -5.9)]
CLIMB_LEG = [(6, .8), (11.0, 1.3), (15.5, 1.0), (19, 5.8),
             (23.0, 6.3), (24.0, 5.5), (20.2, 4.3), (18.0, -2.4), (11.5, -4.8)]
FAR_LEG = [(-1.4, -4), (2.5, -3.9), (7.9, -9), (10.1, -11),
           (9.3, -12.0), (6.2, -11.7), (2.0, -9.7), (-1.7, -7.)]


def add_rat(cv, center, scale, angle, facing, climbs):
    phi = np.radians(angle)
    transform = np.array(((np.cos(phi), np.sin(phi)), (-np.sin(phi), np.cos(phi))))
    origin = np.asarray(center, float)

    def moved(points):
        u, v = np.asarray(points, float).T
        if climbs:
            v = v + 2.9*ss(-8, 19, u) - .7
            u = u + 1.3*ss(-3, 21, u)
        return np.column_stack((u*scale*facing, v*scale)) @ transform + origin

    def piece(outline, height, highlight):
        window, d = shape_distance(cv, moved(smooth_path(outline, closed=True)))
        if window is None:
            return
        coverage = ss(-.15, .50, d)
        form = ss(0, max(.75, 3.2*scale), d)
        cv.height[window] = mix_scalar(cv.height[window], height*(.29+.71*form), coverage)
        cv.polish[window] = mix_scalar(cv.polish[window], highlight*(.30+.70*form), coverage)
        cv.cut[window] *= 1-coverage*.95
        cv.red[window] *= 1-coverage

    piece(FAR_LEG, .32, .62)
    piece(EAR, .62, .69)
    piece(BODY, 1.06, .92)
    piece(HAUNCH, .91, .85)
    piece(CLIMB_LEG if climbs else FORELEG, .91, .83)
    for contour, width in (
        ([(6.9, 5.5), (8.6, 7.9), (10.4, 8.0), (11.1, 6.4)], .38),
        ([(-17, 1.9), (-13, 1.7), (-10, -.7), (-9, -3.8)], .42),
        ([(1.6, 4.0), (4.9, 2.2), (6.3, -.7)], .31),
        ([(14.4, 2.6), (16.0, 3.2), (17.9, 2.6)], .34),
        ([(20.7, -1.3), (24.1, -1.05), (25.7, -.44)], .31),
    ):
        cv.line(moved(smooth_path(contour)), max(.16, scale*width), 'cut')
    rng = np.random.default_rng(int(29*center[0]+13*center[1]+angle+200))
    for _ in range(26):
        u = rng.uniform(-19., 9.)
        v = rng.uniform(-3.2, 6.) - .08*max(u, 0.)
        length = rng.uniform(1.1, 4.2)
        rake = rng.uniform(.2, 1.5) if v > 0 else rng.uniform(-.85, .44)
        fur = moved([(u-length, v-rake), (u-.36*length, v-.16), (u, v)])
        # Keep the smallest marks on the shoulder and stop them at its bevel.
        x = np.clip(np.round(fur[:, 0]*cv.ppm).astype(int), 0, cv.w-1)
        y = np.clip(np.round(fur[:, 1]*cv.ppm).astype(int), 0, cv.h-1)
        if np.min(cv.height[y, x]) > .56:
            cv.line(fur, scale*rng.uniform(.13, .25), 'hatch')
    for contour in (((22, 0), (26, 1.15), (29.4, 1.6)),
                    ((24, -.7), (27.1, -2.6), (30.3, -2.1)),
                    ((23.3, -.45), (26.0, -3.8), (28.1, -4.1))):
        cv.line(moved(smooth_path(contour)), max(.10, scale*.16), 'glint')
    toe = (22.0, 5.8) if climbs else (18.2, -8.3)
    for offset in (0, 1.3):
        cv.line(moved([toe, (toe[0]+2.7, toe[1]-.36-offset)]), max(.16, scale*.28), 'glint')
    dot = moved([(16.5, 2.10), (17.0, 2.06)])
    cv.line(dot, max(.50, .91*scale), 'red')
    cv.line(moved([(16.47, 2.57), (16.64, 2.56)]), max(.10, .27*scale), 'glint')
    return moved([(-22.1, 0)])[0]


def mix_scalar(a, b, t):
    return a + (b-a)*t


def tail(cv, anchors, width):
    path = smooth_path(anchors)
    fade = np.linspace(1., .19, len(path)) ** .73
    win = cv._window(path, width+1.1)
    if win is None:
        return
    x0, y0, x1, y1 = win
    region = np.s_[y0:y1, x0:x1]
    widths = (width*fade).astype(np.float32)
    d = cv._dist(path, widths, win)
    mask = ss(-.2, .43, d)
    top = ss(.06, .86, d)
    # Drop a hairline separation around each new strand at an overlap.
    separation = ss(-.58, -.04, d)*(1-mask)*.57
    cv.height[region] = mix_scalar(cv.height[region]*(1-separation), .30+.40*top, mask)
    cv.polish[region] = mix_scalar(cv.polish[region]*(1-separation), .63+.24*top, mask)


def cast_border(cv, outline):
    filled = E.polygon_mask(cv, outline)
    inset = distance_transform_edt(filled) / cv.ppm
    outer = distance_transform_edt(~filled) / cv.ppm
    cv.panel = ss(-.22, .36, inset - outer)
    cv.border = ss(.04, .65, inset)*(1-ss(1.05, 1.70, inset))
    cv.channel = ss(1.45, 2.03, inset)*(1-ss(2.38, 3.02, inset))


# Canvas-local dimensions and pose layouts. Every entry is explicit so each
# group has its own silhouette and tail intersections.
YARD_RIGHT = (
    ((35, 25), .99, 5, -1, False, [(72, 20), (90, 12), (119, 10), (139, 15), (139, 23), (122, 22), (106, 16), (100, 8), (113, 6)]),
    ((83, 32), .81, 10, -1, True, [(108, 33), (132, 30), (145, 25), (141, 14), (128, 10), (109, 14), (102, 26), (117, 30), (142, 32)]),
    ((167, 17), .75, 8, 1, True, [(134, 11), (116, 16), (113, 23), (123, 25), (150, 20), (156, 12), (146, 7)]),
    ((216, 19), .89, -3, 1, False, [(182, 9), (159, 8), (147, 13), (153, 19), (163, 23), (152, 27), (135, 24)]),
)
YARD_LEFT = (
    ((34, 20), .90, -10, -1, True, [(63, 18), (83, 13), (112, 8), (124, 10), (123, 19), (104, 23), (95, 19), (96, 12), (117, 11)]),
    ((80, 26.5), .82, -6, -1, False, [(105, 27), (132, 30), (145, 25), (137, 18), (113, 16), (110, 24), (118, 29)]),
    ((161, 19), .88, 11, 1, False, [(136, 13), (115, 11), (106, 14), (104, 25), (116, 28), (141, 20), (149, 13)]),
    ((219, 18), .80, 10, 1, True, [(191, 13), (171, 7), (146, 8), (133, 13), (134, 20), (153, 25), (140, 27), (124, 25)]),
)
CROWN_RATS = (
    ((39, 14), .64, 4, -1, False, [(64, 14), (81, 7), (99, 8), (106, 16), (101, 21), (84, 17), (87, 10), (121, 7), (141, 13)]),
    ((147, 14), .70, 4, 1, True, [(121, 21), (108, 21), (99, 15), (108, 9), (128, 12)]),
    ((186, 13), .57, -4, 1, False, [(165, 8), (154, 5), (140, 5), (125, 13), (134, 19), (153, 20), (166, 18)]),
)
SHROUD_RATS = (
    ((36, 11), .53, 1, 1, True, [(20, 8), (14, 6), (8, 7), (6.5, 10), (8, 13.5), (12.5, 14.5)]),
    ((95, 11), .63, 2, 1, False, [(72, 10), (65, 6), (50, 4), (45, 7), (48, 10), (55, 11), (65, 10)]),
)
WELL_RATS = (
    ((25, 30), .86, 116, 1, True, [(30, 12), (40, 9), (53, 15), (54, 25), (44, 29), (39, 26), (41, 17), (57, 13)]),
    ((48, 39), .83, 61, 1, False, [(42, 17), (30, 8), (17, 10), (20, 17), (36, 23), (46, 20)]),
)
MAG_RATS = (
    ((20, 48), .84, 100, 1, True, [(27, 24), (35, 19), (33, 13), (25, 9),
                                  (15, 9), (8, 13), (8.5, 20), (14, 25), (17, 26)]),
    ((24, 100), .86, 74, 1, False, [(18, 73), (13, 63), (15, 54), (28, 48), (35, 37),
                                   (30, 28), (21, 27), (14, 33), (12, 38)]),
)
REAR_RATS = (
    ((20, 34), .73, 104, 1, True, [(27, 16), (35, 11), (39, 17), (35, 27), (26, 30), (19, 25), (22, 18), (31, 14)]),
)

PANELS = {
    'receiver-right': (-8, 23, 257, 52, YARD_RIGHT),
    'receiver-left': (-8, 23, 257, 52, YARD_LEFT),
    'crown': (32, -13.0, 211, 26, CROWN_RATS),
    'shroud': (277, 42, 124, 21, SHROUD_RATS),
    'shroud-crown': (279, -12.4, 118, 24.8, SHROUD_RATS),
    'well': (M.MAG_Z-35.5, -60, 71, 68, WELL_RATS),
    'magazine': (M.MAG_Z-23.5, -234, 47, 157, MAG_RATS),
    'rear': (-22, 13, 44, 69, REAR_RATS),
}


@lru_cache(maxsize=None)
def panel(key):
    _, _, w, h, rats = PANELS[key]
    cv = E.Canvas(w, h, ppm=7.0)
    cv.red, cv.glint, cv.height, cv.polish, cv.hatch = (np.zeros_like(cv.panel) for _ in range(5))
    outline = E.rect_path(1.35, 1.1, w-1.35, h-1.1, min(7, h*.28))
    if key == 'receiver-left':
        outline = S.fillet_loop([(4, 2), (242, 2), (251, 11), (251, 40), (233, 46), (221, 36),
                                 (94, 36), (82, 46), (15, 46), (4, 37)], 5.3)
    elif key == 'receiver-right':
        outline = S.fillet_loop([(4, 2), (243, 2), (251, 11), (251, 28), (237, 33),
                                 (152, 33), (138, 45), (13, 46), (4, 36)], 5)
    elif key == 'rear':
        outline = S.fillet_loop([(7, 3), (37, 3), (43, 15), (43, 54), (31, 65), (13, 65), (1, 54), (1, 15)], 6.)
    cast_border(cv, outline)
    for i, (center, scale, angle, face, climbs, anchors) in enumerate(rats):
        cv_before = cv.height.copy()
        polish_before = cv.polish.copy()
        start = add_rat(cv, center, scale, angle, face, climbs)
        painted = cv.height > cv_before + .008
        rat_h, rat_p = cv.height.copy(), cv.polish.copy()
        cv.height, cv.polish = cv_before, polish_before
        tail(cv, [start, *anchors], 1.9*scale + .15)
        cv.height[painted], cv.polish[painted] = rat_h[painted], rat_p[painted]
        # Break the sharpness of a few tails at the high-contact crossing.
        if key.startswith('receiver') and i == 2:
            cv.polish *= .97
    clearance = ss(.2, .95, cv.panel)*(1-cv.border)*(1-cv.channel)
    for name in ('red', 'glint', 'height', 'polish', 'cut', 'hatch'):
        getattr(cv, name)[:] *= clearance
    return cv


def base(ctx, tone, seed):
    p = ctx.P
    grime = fbm(p*.040, 3, seed=seed)
    oil = fbm(p*.016, 3, seed=seed+3)
    grain = value(p*(.74, .81, .58), seed+9)
    scuff = value(p*(.94, 1.64, .043), seed+13)
    cvx = gaussian_filter(ctx.cvx, 1.05*ctx.ss)
    edges = ss(.014, .058, cvx)
    cavity = 1-ss(.47, .92, ctx.ao)
    abrasion = ss(.72, .92, scuff)*ss(.52, .75, grime)
    exposed = edges*(.32+.68*oil)
    pit = ss(.59, .83, grain)*ss(.57, .79, grime)*(.18+.82*edges)
    corrosion = ss(.59, .82, grime)*(.18+.63*cavity+.27*edges)
    a = mix(tone, SHADOW, .42*cavity+.21*(1-oil))
    a = mix(a, RUST, .57*corrosion)
    a = mix(a, BRIGHT, .27*exposed+.055*abrasion)
    a *= (.83+.27*oil+.14*grain)[..., None]
    gloss = .29 + .12*oil + .14*exposed - .17*pit - .10*cavity
    depth = .012*(grain-.5)-.125*pit-.050*abrasion
    return a, gloss, depth, grime, oil


def relieve(ctx, a, gloss, depth, texture, oil, key, x, y, face):
    if not np.any(face > .05):
        return a, gloss, depth
    u0, v0, _, _, _ = PANELS[key]
    cv = panel(key)
    u, v = x-u0, y-v0
    cast, rim, groove, ht, shine, line, red, glint, hatch = [
        cv.sample(u, v, getattr(cv, field))*face
        for field in ('panel', 'border', 'channel', 'height', 'polish', 'cut', 'red', 'glint', 'hatch')]
    stud_wear = ss(.38, .64, oil)
    grit = value(ctx.P*.91, seed=321)
    patches = fbm(ctx.P*.23, 3, seed=115)
    tarnish = ss(.41, .73, .48*texture+.57*patches+.12*(grit-.5))
    shoulder = ss(.06, .38, ht)*(1-ss(.50, .84, ht))
    body = ss(.06, .47, ht)
    rubbed = mix(RELIEF_DARK, RELIEF_BRIGHT, np.clip(.30+.49*shine + .15*stud_wear-.36*tarnish, 0, 1))
    rubbed = mix(rubbed, OXIDE, .29*tarnish*(1-shoulder))
    a = mix(a, SHADOW*(.49+.27*grit+.33*patches)[..., None], .93*cast)
    a = mix(a, rubbed, body)
    a = mix(a, BRIGHT, shoulder*.53*(.48+.48*grit)*(1-.32*tarnish))
    metal_rim = mix(BRASS, OXIDE, .77*tarnish)
    a = mix(a, metal_rim, .91*rim)
    a = mix(a, SHADOW, .77*groove+.55*line*(1-rim)+.38*hatch)
    a = mix(a, mix(RUBY, RUBY_WEAR, .30*grit), red)
    a = mix(a, RELIEF_BRIGHT, .62*glint)
    gloss = mix_scalar(gloss, .21+.30*shine-.15*tarnish+.11*shoulder, cast)
    gloss = mix_scalar(gloss, .57+.19*red, np.maximum(red, .88*rim))
    depth += .91*ht + .24*rim - .19*cast - .24*line - .17*hatch - .13*groove + .12*red
    depth -= .063*cast*(1-body)*ss(.62, .88, grit)
    return a, gloss, depth


def wood(ctx):
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    side = 1 if ctx.chart.name.startswith('wood-right') else -1
    u = z-.37*y+2.7*np.sin(.047*y)+1.3*np.sin(.121*y+.5*side)
    p = np.stack((x*.20, y*.028, u*.22), -1)
    figure = fbm(p, 4, seed=55)
    open_grain = value(p*(1.5, 1.7, 4.), seed=89)
    streak = ss(.58, .88, .79*open_grain+.27*figure)
    g = fbm(ctx.P*.057, 3, seed=71)
    palm = np.exp(-((y+74)/36)**2-((u-63)/26)**2)
    a = mix(WOOD, WOOD_DEEP, .26+.55*figure+.13*g)
    a = mix(a, WOOD_RAW, .095*streak+.13*palm)
    gloss = .25+.13*figure+.11*palm-.12*streak
    height = .045*(figure-.5)-.10*streak
    face = ss(.35, .85, np.abs(ctx.N[..., 0]))
    dist = np.sqrt(((u-62)/33)**2+((y+82)/55)**2)
    field = (1-ss(.91, 1.02, dist))*face*(1-.49*palm-.35*ss(.53, .82, g))
    groove_a = np.abs(np.mod((u+.73*y)/3.04+.5, 1)-.5)*2
    groove_b = np.abs(np.mod((u-.73*y)/3.04+.5, 1)-.5)*2
    diamond = np.minimum(groove_a, groove_b)
    cuts = (1-ss(.02, .27, diamond))*field
    edge = (ss(.98, 1.012, dist)-ss(1.015, 1.065, dist))*face
    a = mix(a, WOOD_DEEP*.43, .68*cuts+.64*edge)
    a = mix(a, WOOD_RAW, .24*field*ss(.55, .91, diamond))
    height += .53*field*(diamond-.45)-.27*edge
    for i, (yy, zz, radius) in enumerate(((-114, -15, 3.6), (-111, -13, 2.4), (-103, -10, 4.0),
                                         (-98, -8, 2.4), (-142, 49, 3.8), (-140, 51, 2.9), (-136, 56, 2.6))):
        v = y-yy+(2.5*side if i < 3 else 0)
        q = z-zz
        rake = .73 if i < 4 else -.46
        gouge = np.abs(q-rake*v)*1.31+np.abs(v)*.63+.88*g
        nick = (1-ss(radius-.92, radius+.55, gouge))*face
        splinter = (ss(radius-1.1, radius+.06, gouge)-ss(radius+.10, radius+1.17, gouge))*face
        lift = ss(-.7, 1.9, .66*q+v)*ss(.29, .71, open_grain)
        a = mix(a, WOOD_RAW, .66*splinter*lift)
        a = mix(a, WOOD_DEEP*.59, .75*nick)
        height += .27*splinter-.56*nick
    return a, gloss, height


def paint(ctx):
    m = ctx.chart.material
    n = ctx.N
    x, y, z = np.moveaxis(ctx.P, -1, 0)
    if m == 'wood':
        a, gloss, depth = wood(ctx)
    else:
        tone = GUNMETAL if m in ('receiver', 'well', 'shroud', 'magazine') else BLACK
        if m == 'steel':
            tone = srgb('#5e625f') if not ctx.chart.name.startswith('carrier') else srgb('#45443c')
        a, gloss, depth, stain, oil = base(ctx, tone, 269)
        flank = ss(.78, .98, np.abs(n[..., 0]))
        top = ss(.78, .98, n[..., 1])
        if m == 'brass':
            color = mix(BRASS_DARK, BRASS, .27+.52*oil)
            patina = ss(.47, .73, stain)*(.55+.32*(1-ctx.ao))
            a = mix(color, OXIDE, patina)
            gloss = .51-.22*patina
            depth -= .11*patina
        elif m == 'sight':
            a = np.broadcast_to(srgb('#b4a978'), a.shape).copy()
            gloss = np.full_like(y, .38)
        elif m == 'receiver':
            key = 'receiver-left' if ctx.chart.tags.get('face') == 6 else 'receiver-right'
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, key, z, y, flank)
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'crown', z, x, top)
        elif m == 'shroud':
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'shroud', z, y, flank)
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'shroud-crown', z, x, top)
        elif m == 'well':
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'well', z, y, flank)
        elif m == 'magazine':
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'magazine', z, y, flank)
            heel = 1-ss(-244, -239, y)
            a = mix(a, mix(BRASS_DARK, OXIDE, stain*.70), heel*.70)
            gloss = mix_scalar(gloss, .37, heel)
        elif m == 'rear':
            a, gloss, depth = relieve(ctx, a, gloss, depth, stain, oil, 'rear', x, y, ss(.82, .99, -n[..., 2]))
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .08, .81),
                height=(depth*.001).astype(np.float32), metallic=metallic(ctx.chart))


def preview(out):
    out.mkdir(parents=True, exist_ok=True)
    for key in PANELS:
        cv = panel(key)
        image = np.empty((*cv.panel.shape, 3), dtype=np.float32)
        image[:] = (.10, .11, .12)
        image = mix(image, (.53, .52, .48), ss(.04, .53, cv.height))
        image = mix(image, (.50, .41, .25), cv.border)
        image = mix(image, (.17, .16, .15), cv.cut*.72)
        image = mix(image, (.72, .28, .31), cv.red)
        Image.fromarray((np.clip(image[::-1], 0, 1)*255).astype('u1')).save(out / f'{key}.png')
