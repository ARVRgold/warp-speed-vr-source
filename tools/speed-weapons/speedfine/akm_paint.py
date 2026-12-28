"""VIGIL paint for the AKM: the wake. Every finish and motif is a procedure of the texel's model position (mm), normal,
baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

A rifle that lay on the coffin through a night-long wake. Candle smoke blackened its walnut; the stain rubs through to
warm wood on every edge and wherever hands work it. On each butt flank a cream beeswax pillar candle burns on a
gilt roundel, its wax running over the lip, with white funeral lilies across its foot. A lily vine trails along the
lower handguard to a black mourning band, and a stem of lilies runs down each magazine flank. The steel is blackened and worn bright on the edges; real beeswax has run
from the top cover down both flanks and over the rear sight. Each receiver flank carries an engraved coffin-shaped
cartouche: lily scroll in raised relief on a blackened ground, rubbed bright on its high points, a gilt line round it
and a gold-inlaid candle flame at its heart. Tarnished gilt on the reload touch points (charging knob, magazine
release, magazine base plate); a bell-bronze brake gone dark with patina, verdigris and soot.

Matte black finishes are dielectric (fine/PROCEDURE.md).
"""
import numpy as np
from scipy.ndimage import gaussian_filter
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from fine.paint_dt11 import walnut
from fine import engrave as E
from . import akm_model as M
from . import shapes as S
from .mk18_paint import (F32, sd_circle, sd_box, sd_polyline, sd_polygon, sd_segment, smin, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         bright_metal, dark_inside, frac, full, GRIME, SOOT, STEEL, DUST, BRASS, COPPER, NICKEL,
                         paint_cavity, paint_lips, paint_brass, paint_copper, paint_carrier, paint_carrier_dark, paint_follower)

# ------------------------------------------------------------------------------------------- palette (linear)
BLACK_STEEL = srgb('#1b1a19'); BLACK_IN = srgb('#0c0b0b'); WORN_STEEL = srgb('#8d8b86'); RUST = srgb('#4a2614'); RUST_LIT = srgb('#7a3d1c')
SOOTWOOD = srgb('#1d130d'); SOOTWOOD_LIT = srgb('#33231a'); WOOD_DIRT = srgb('#140d09')
WAX = srgb('#d6c8a0'); WAX_DEEP = srgb('#9c7d45'); WAX_DIRT = srgb('#5c4a2f')
CANDLE = srgb('#e8dcbc'); CANDLE_SHADE = srgb('#a8916a'); CANDLE_LIT = srgb('#f6efdc')
HALO = srgb('#c9a964'); HALO_LIT = srgb('#e2c98e'); FLAME = srgb('#f0a73a'); FLAME_CORE = srgb('#fff4d6'); FLAME_TIP = srgb('#c4521c'); WICK = srgb('#151110')
LILY = srgb('#eeeadf'); LILY_SHADE = srgb('#a9a796'); LILY_THROAT = srgb('#b9c48a'); STAMEN = srgb('#5a2d14'); LEAF = srgb('#3e4a2a'); LEAF_DEEP = srgb('#232a18')
CREPE = srgb('#0d0c0c'); CREPE_LIT = srgb('#2a2726')
GILT = np.array([.66, .50, .24], F32); GILT_TARNISH = srgb('#3f3117'); GOLD = np.array([.78, .60, .30], F32)
BRONZE = np.array([.42, .28, .17], F32); VERDIGRIS = srgb('#4f6f62')

METAL = {'engr', 'steel', 'gilt', 'bronze', 'lips', 'brass', 'copper', 'carrier', 'carrier_dark'}


def metallic(chart):
    return 1.0 if chart.material in METAL else 0.0


def H(h): return (np.asarray(h, F32) * .001).astype(F32)     # mm -> metres for the bake


# ------------------------------------------------------------------------------------------- beeswax that ran on the steel
# (z of the drip, side +1 right / -1 left, lowest y, width mm). Wax runs over the shoulder of the cover on one side only;
# no pools on the top (pools with drips both sides read as spiders and letters at 1:1).
DRIPS = [(-31.0, -1, 58.0, 3.6), (121.0, -1, 19.0, 5.0), (163.0, -1, 47.0, 3.2), (-41.0, 1, 63.0, 3.8)]
SHEETS = [(108.0, 176.0, -1)]     # wax that ran along the shoulder before it fell: z from, z to, side


def wax_field(P, N, seed=900):
    """Signed distance (mm, negative inside) to the beeswax: each run starts as a smear over the shoulder of the cover
    (or the rear sight base) and runs straight down the flank under gravity, narrowing, beading, ending in a round drop."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    sd = np.full(z.shape, 1e3, F32)
    wob = (fbm(np.stack([z * .08, y * .08, x * .08], -1), 3, seed=seed) - .5) * 1.6
    for k, (zc, sgn, ylo, w) in enumerate(DRIPS):
        top_y = 95.0 if zc < 205 else 103.0
        side = sgn * x > 5.0
        rope_z = zc + 1.6 * np.sin(y * .11 + k) + .6 * np.sin(y * .37 + 2 * k)
        t = np.clip((top_y - y) / max(1.0, top_y - ylo), 0, 1)
        ww = w * (1.5 - .95 * np.sqrt(t)) * (1 + .2 * np.sin(y * .5 + k * 1.7)) + .5      # wide at its source, a thread below
        d = np.maximum(np.maximum(np.abs(z - rope_z) - ww * .5, ylo - y), y - (top_y - 3.0))
        bead = np.sqrt((x - sgn * 9.0) ** 2 * .35 + (y - top_y + 3.5) ** 2 + (z - zc) ** 2) - w * .95     # where it gathered on the shoulder
        d = smin(d, bead, 2.0)
        drop = np.hypot(z - rope_z, (y - ylo - w * .35) * 1.1) - w * .62
        f = smin(d, drop, 1.2) + wob
        sd = np.minimum(sd, np.where(side, f, 1e3))
    for (z0, z1, sgn) in SHEETS:
        edge = 91.0 - 2.5 * np.sin((z - z0) * .09) - 1.5 * np.sin((z - z0) * .23 + 1.0)       # its lower edge wanders
        edge = edge + 7.0 * (1 - smoothstep(0.0, 14.0, np.minimum(z - z0, z1 - z)))            # and rises to nothing at its ends
        f = np.maximum(np.maximum(z0 - z, z - z1), edge - y) + wob
        sd = np.minimum(sd, np.where(sgn * x > 5.0, smin(f, sd, 1.5), 1e3))
    return sd.astype(F32)


def lay_wax(alb, smooth, h, ctx, seed=910):
    P = ctx.P; sd = wax_field(P, ctx.N, seed)
    if np.all(sd > 3): return alb, smooth, h
    cov = aa(sd, ctx, 1.2)
    depth = np.clip(-sd, 0, 4.0)
    dome = np.sqrt(np.clip(depth / 2.2, 0, 1))
    m = fbm(P * .12, 3, seed=seed + 1)
    col = mix(WAX_DEEP, WAX, .35 + .5 * dome + .2 * (m - .5))
    col = mix(col, WAX_DIRT, .55 * smoothstep(.5, .0, depth) * cov + .3 * smoothstep(.55, .8, fbm(P * .05, 3, seed=seed + 2)))
    thin = smoothstep(1.2, .0, depth)                                   # translucent where thin: the steel shows through
    alb = mix(alb, mix(col, alb, .45 * thin), cov); smooth = mix(smooth, .48 + .1 * (m - .5), cov); h = h + cov * (.5 * dome + .05 * (m - .5))
    return alb.astype(F32), smooth.astype(F32), h.astype(F32)


# ------------------------------------------------------------------------------------------- blackened steel
def blackened(ctx, tone=BLACK_STEEL, seed=1, wear=1.0, gloss=.3, rust=1.0):
    """Blackened steel, old and handled: a brown-black mottle, satin where hands polish it, every edge rubbed through
    to grey steel as one continuous line, rust bloom in the creases and low corners, soot and dust."""
    P = ctx.P; mott = fbm(P * .05, 4, seed=seed); micro = value(P * 2.0, seed + 3)
    alb = tone * (.8 + .4 * mott + .06 * (micro - .5))[..., None]; h = .004 * (micro - .5)
    cool = smoothstep(.45, .7, fbm(P * .02, 3, seed=seed + 40)); alb = mix(alb, srgb('#16191d'), .5 * cool)          # cold blue-black patches
    warm = smoothstep(.55, .8, fbm(P * .035, 3, seed=seed + 41)); alb = mix(alb, srgb('#2a2119'), .45 * warm)        # brown bloom
    smooth = gloss + .06 * (mott - .5) + .1 * (fbm(P * .012, 2, seed=seed + 30) - .5)
    sc = scratches(P, .5, seed + 7, px=max(ctx.mm_per_texel)); alb = mix(alb, WORN_STEEL * .3, .5 * sc); smooth = smooth + .08 * sc
    w = edge_wear(ctx, seed=seed + 11) * wear
    alb = mix(alb, WORN_STEEL * (.3 + .1 * micro)[..., None], .8 * w); smooth = mix(smooth, .48, w)
    g = crevice(ctx)
    r = rust * g * smoothstep(.45, .7, fbm(warp(P * .09, 1.0, 1.0, seed=seed + 14, octaves=2), 3, seed=seed + 15))
    alb = mix(alb, mix(RUST, RUST_LIT, smoothstep(.3, .8, micro)), .7 * r); smooth = smooth - .2 * r
    alb = mix(alb, GRIME, .45 * g * (1 - r)); smooth = smooth - .15 * g
    d = up(ctx) * smoothstep(.5, .8, fbm(P * .07, 3, seed=seed + 21)) * .12; alb = mix(alb, DUST, d); smooth = smooth - .12 * d
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


PANELS = {'gasblock': (453.0, 37.0, 25.0, 42.0), 'fsight': (656.0, 26.0, 40.0, 23.0), 'rsight': (230.0, 62.0, 34.0, 29.0)}  # z0, y0, w, h
_pv = {}


def panel_canvas(key):
    """A small engraved panel: a gilt line round a cut line, lily scroll on a cut-away ground."""
    if key in _pv: return _pv[key]
    _, _, w, hh = PANELS[key]; cv = E.Canvas(w, hh, 9.0); X, Y = cv.grid()
    cv.line(E.rect_path(1.0, 1.0, w - 1.0, hh - 1.0, 2.5), .38, 'gold', closed=True)
    cv.line(E.rect_path(2.2, 2.2, w - 2.2, hh - 2.2, 1.8), .14, 'cut', closed=True)
    panel = (X > 2.8) & (X < w - 2.8) & (Y > 2.8) & (Y < hh - 2.8); cv.fill(panel, 'panel')
    E.scroll_field(cv, panel, r_max=min(w, hh) * .26, r_min=2.4, gap=.3, seed=len(key) * 7 + 3, fill=.85)
    _pv[key] = cv; return cv


def engraved_panel(alb, smooth, h, ctx, key):
    """Engraving cut into a dielectric black part: the relief rubbed to steel grey, the ground black, a gilt line."""
    z0, y0, w, hh = PANELS[key]; P = ctx.P
    face = smoothstep(.75, .9, np.abs(ctx.N[..., 0]))
    if face.max() == 0: return alb, smooth, h
    a = P[..., 2] - z0; b = P[..., 1] - y0
    relief, cut, gold, ground = [L * face for L in panel_canvas(key).at(a, b)]
    m = fbm(P * .2, 3, seed=111)
    alb = mix(alb, WORN_STEEL * (.36 + .08 * m)[..., None], .85 * smoothstep(.25, .9, relief))
    alb = mix(alb, np.array([.018, .016, .015], F32), .9 * ground); alb = alb * (1 - .7 * cut * (1 - gold))[..., None]
    alb = mix(alb, mix(GOLD, GILT_TARNISH, .45 * m) * .8, gold)
    smooth = smooth + .2 * relief - .08 * ground; smooth = mix(smooth, .6, gold)
    h = h + .22 * relief - .12 * cut * (1 - gold) + .05 * gold - .03 * ground
    return alb, smooth, h


def paint_rec(ctx):
    alb, smooth, h = blackened(ctx, seed=11)
    key = ctx.chart.name.split('.')[0]
    if key in PANELS: alb, smooth, h = engraved_panel(alb, smooth, h, ctx, key)
    alb, smooth, h = lay_wax(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=H(h))


def paint_rec_in(ctx):
    a, s, h = dark_inside(ctx, BLACK_IN); return dict(albedo=a, smooth=s, height=h)


def paint_steel_dark(ctx):
    alb, smooth, h = blackened(ctx, tone=srgb('#1f1e1d'), seed=21, wear=.9, gloss=.34)
    alb, smooth, h = lay_wax(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=H(h))


def paint_rivet(ctx):
    alb, smooth, h = blackened(ctx, tone=srgb('#262422'), seed=31, wear=1.0, gloss=.4)
    top = smoothstep(.6, .95, np.abs(ctx.N[..., 0])) * smoothstep(.45, .7, fbm(ctx.P * .8, 2, seed=32))
    alb = mix(alb, WORN_STEEL * .4, .6 * top); smooth = mix(smooth, .5, top)
    return dict(albedo=alb, smooth=smooth, height=H(h))


def paint_magsteel(ctx):
    P = ctx.P; alb, smooth, h = blackened(ctx, tone=srgb('#1d1c1b'), seed=41, wear=1.0, gloss=.27, rust=1.3)
    u = M.MAG_TOP_Y - P[..., 1]; calm = smoothstep(M.MAG_U - 18.0, M.MAG_U - 34.0, u)    # the rib ends by the base plate: no bright spots
    base, _, _ = blackened(ctx, tone=srgb('#1d1c1b'), seed=41, wear=0.0, gloss=.27, rust=1.3); alb = mix(base, alb, calm)
    # the pressed ribs rubbed bright along their crests by pouches and hands
    crest = smoothstep(.015, .05, ctx.cvx) * smoothstep(.5, .75, np.abs(ctx.N[..., 0]))
    rub = crest * calm * smoothstep(.4, .65, fbm(np.stack([P[..., 1] * .05, P[..., 2] * .05, P[..., 0]], -1), 3, seed=42))
    alb = mix(alb, WORN_STEEL * .4, .6 * rub); smooth = mix(smooth, .48, rub)
    alb, smooth, h = paint_mag_lily(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=H(h))


# a single stem of lily painted down each magazine flank (design space: across the magazine toward its front, and up)
MAG_STEM = [(-9.0, -62.0), (-6.0, -84.0), (-1.0, -108.0), (3.0, -134.0), (4.0, -158.0), (1.0, -184.0)]
MAG_BLOOMS = [((-1.0, -92.0), 12.0, 20.0)]
MAG_BUDS = [((3.0, -134.0), -70.0, 15.0, 6.0)]
MAG_LEAVES = [((-1.0, -108.0), 205.0, 17.0, .45), ((4.0, -158.0), -25.0, 15.0, -.4), ((1.0, -184.0), 200.0, 12.0, .35)]


def paint_mag_lily(alb, smooth, h, ctx, seed=760):
    P = ctx.P; face = smoothstep(.5, .75, np.abs(ctx.N[..., 0]))
    if face.max() == 0: return alb, smooth, h
    u = M.MAG_TOP_Y - P[..., 1]; across = P[..., 2] - M.mag_zc(u)
    uu, vv = hand(across, -u, seed + int(P[..., 0].mean() > 0), .3, .06)
    d, _, _ = sd_polyline(uu, vv, MAG_STEM)
    Lf = dict(stem=d - 1.1, leaves=leaf_field(uu, vv, MAG_LEAVES, 2.2))
    Lf['petals'], Lf['pal'], Lf['pac'], Lf['stamens'], Lf['tube'] = flowers(uu, vv, MAG_BLOOMS, MAG_BUDS)
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.0
    kw = dict(chip=.3, wear_edges=1.2, age=np.array([.93, .88, .8], F32))
    return paint_lilies(alb, smooth, h, ctx, uu, vv, Lf, face, jag, seed + 2, kw)


def paint_barrel(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = blackened(ctx, tone=srgb('#1a1a1b'), seed=51, wear=.8, gloss=.36)
    heat = smoothstep(560, 700, z); alb = mix(alb, srgb('#241b26'), .35 * heat)
    soot = smoothstep(640, 700, z) * smoothstep(.4, .7, fbm(P * .2, 3, seed=52)); alb = mix(alb, SOOT, .5 * soot)
    return dict(albedo=alb, smooth=smooth - .1 * soot, height=H(h))


def paint_steel(ctx):
    a, s, h = bright_metal(ctx, STEEL * .7, 61, .5, fouling=.35); return dict(albedo=a, smooth=s, height=h)


def paint_gilt(ctx):
    """Tarnished gilt brass: dark brown tarnish in the hollows and on the broad faces, warm bright metal where thumbs
    and edges rub."""
    P = ctx.P; m = fbm(P * .09, 3, seed=71); micro = value(P * 2.5, 72)
    alb = GILT * (.85 + .25 * m + .05 * (micro - .5))[..., None]; smooth = .62 + .08 * (m - .5)
    t = smoothstep(.4, .75, fbm(warp(P * .07, 1.0, 1.0, seed=73, octaves=2), 3, seed=74)) * .7 + crevice(ctx) * .8
    t = np.clip(t, 0, 1); alb = mix(alb, GILT_TARNISH, .75 * t); smooth = smooth - .25 * t
    w = edge_wear(ctx, .012, .035, 75); alb = mix(alb, GOLD * 1.05, w); smooth = mix(smooth, .78, w)
    sc = scratches(P, .5, 76, px=max(ctx.mm_per_texel)); alb = mix(alb, GOLD, .4 * sc)
    return dict(albedo=alb.astype(F32), smooth=np.clip(smooth, .05, .95).astype(F32), height=H(.004 * (micro - .5)))


def paint_bronze(ctx):
    """Old bell bronze: a brown-black patina over everything, verdigris in the hollows and under the waist, soot inside
    the mouth, bright metal only on the lip and the crests of the rings where it has been handled."""
    P = ctx.P; N = ctx.N; z = P[..., 2]; dx, dy = P[..., 0], P[..., 1] - M.BORE_Y; r = np.hypot(dx, dy) + 1e-3
    inward = smoothstep(.1, -.4, (N[..., 0] * dx + N[..., 1] * dy) / r)          # faces looking at the bore: the mouth
    m = fbm(P * .1, 3, seed=81); micro = value(P * 2.0, 85)
    alb = BRONZE * (.75 + .35 * m)[..., None]; smooth = .5 + .1 * (m - .5)
    pat = np.clip(.55 + .35 * smoothstep(.35, .7, fbm(warp(P * .08, 1.0, 1.0, seed=86, octaves=2), 3, seed=87)), 0, 1)
    alb = mix(alb, srgb('#2a1d14'), .8 * pat); smooth = smooth - .2 * pat
    g = crevice(ctx); vg = np.clip(g * 1.4 + .55 * smoothstep(.55, .78, fbm(P * .15, 3, seed=82)) * (1 - up(ctx)), 0, 1)
    alb = mix(alb, VERDIGRIS * (.5 + .3 * micro)[..., None], .7 * vg); smooth = smooth - .25 * vg
    w = edge_wear(ctx, .012, .04, 83); alb = mix(alb, BRONZE * 1.6, .85 * w); smooth = mix(smooth, .66, w)
    soot = np.clip(inward * (.7 + .3 * smoothstep(745, 758, z)) + smoothstep(12.0, 7.0, r), 0, 1) * (.65 + .35 * fbm(P * .3, 3, seed=84))
    alb = mix(alb, SOOT, .9 * soot); smooth = smooth - .3 * soot
    return dict(albedo=alb.astype(F32), smooth=np.clip(smooth, .05, .95).astype(F32), height=H(.006 * (micro - .5) - .02 * vg))


# ------------------------------------------------------------------------------------------- the engraved cartouche
EZ0, EY0, EW, EH = -47.0, 13.0, 151.0, 47.0      # canvas origin and size in model (z, y) mm
_cv = {}


def cartouche():
    """Engraving canvas over the coffin panel (canvas x = z - EZ0, y = y - EY0): a gilt line and a cut line inside the
    coffin's outline, a gold-inlaid candle flame in an oval reserve at the shoulders, lily scroll on a cut-away ground."""
    if 'c' in _cv: return _cv['c']
    cv = E.Canvas(EW, EH, 9.0); X, Y = cv.grid()
    loop = M.F(M.COFFIN, M.COFFIN_R, 1.0) - np.array([EZ0, EY0])
    cv.line(S.offset(S.ccw(loop), -1.5), .42, 'gold', closed=True)
    cv.line(S.offset(S.ccw(loop), -2.7), .16, 'cut', closed=True)
    panel = E.polygon_mask(cv, S.offset(S.ccw(loop), -3.3)); cv.fill(panel, 'panel')
    # the reserve: an oval at the shoulders with a gold rim, a short candle in relief, a gold flame above its wick
    cx, cy = 66.0 - EZ0, 36.5 - EY0; ra, rb = 10.5, 8.6
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    cv.line(np.column_stack((cx + ra * np.cos(a), cy + rb * np.sin(a))), .38, 'gold', closed=True)
    cv.line(np.column_stack((cx + (ra - 1.3) * np.cos(a), cy + (rb - 1.3) * np.sin(a))), .14, 'cut', closed=True)
    for yy in np.arange(cy - 6.6, cy - 1.0, .35):                                         # the candle, a wide block in relief
        cv.stroke(np.array([[cx - 2.4, yy], [cx + 2.4, yy]]), [.45, .45])
    cv.stroke(np.array([[cx - 1.4, cy - 1.0], [cx - 1.5, cy - 3.6]]), [.45, .3])           # a run of wax down its side
    cv.line(np.array([[cx, cy - .8], [cx, cy + .2]]), .18, 'cut')                        # wick
    for k, t in enumerate(np.linspace(0, 1, 44)):                                         # flame: a tall gold teardrop
        r = 1.5 * np.sin(np.pi * min(1.0, t * 1.15 + .06)) ** .6 * (1 - .7 * t)
        yy = cy + .9 + 6.2 * t
        cv.line(np.array([[cx - r + .5 * t * t, yy], [cx + r + .5 * t * t, yy]]), .16, 'gold')
    reserve = ((X - cx) / (ra + .9)) ** 2 + ((Y - cy) / (rb + .9)) ** 2 > 1
    E.scroll_field(cv, panel & reserve, r_max=6.2, r_min=1.7, gap=.25, seed=7, fill=.9)
    _cv['c'] = cv; return cv


def paint_engr(ctx):
    """The cartouche floor: blackened steel engraved in relief, the relief rubbed bright, the ground stippled black."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]
    relief, cut, gold, ground = cartouche().at(z - EZ0, y - EY0)
    m = fbm(P * .08, 3, seed=101); stip = value(P * 6.0, 102)
    base = BLACK_STEEL * 1.6 * (.8 + .4 * m)[..., None]
    rub = smoothstep(.25, .9, relief) * (.55 + .45 * smoothstep(.35, .7, fbm(P * .2, 3, seed=103)))
    col = mix(base, STEEL * (.62 + .1 * m)[..., None], .85 * rub)
    col = mix(col, np.array([.022, .019, .017], F32) * (1 + 1.4 * stip)[..., None], .92 * ground)
    col = col * (1 - .7 * cut * (1 - gold))[..., None]
    gt = smoothstep(.45, .75, fbm(P * .15, 3, seed=104)) * .55
    col = mix(col, mix(GOLD, GILT_TARNISH, gt), gold)
    smooth = .42 + .3 * rub - .1 * ground; smooth = smooth * (1 - .4 * cut * (1 - gold)); smooth = mix(smooth, .78 - .3 * gt, gold)
    h = .3 * relief - .14 * cut * (1 - gold) + .06 * gold - ground * (.03 + .04 * stip)
    g = crevice(ctx); col = mix(col, GRIME * .5, .4 * g)
    col, smooth, h = lay_wax(col, smooth, h, ctx)
    return dict(albedo=np.clip(col, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .95).astype(F32), height=H(h))


# ------------------------------------------------------------------------------------------- soot-blackened walnut
def hand_rub(P, N):
    """0..1 where hands and the cheek rub the soot stain back to the wood: the grip, the wrist, the comb, the lower
    handguard round the support hand."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    grip = smoothstep(5.0, -10.0, y) * smoothstep(-90.0, -60.0, z) * smoothstep(15.0, 0.0, z) * .8
    wrist = smoothstep(-185.0, -150.0, z) * smoothstep(-90.0, -125.0, z) * .55
    cheek = smoothstep(38.0, 48.0, y) * smoothstep(-340.0, -300.0, z) * smoothstep(-180.0, -230.0, z) * smoothstep(.0, -.6, N[..., 0]) * .45
    fore = smoothstep(236.0, 260.0, z) * smoothstep(330.0, 290.0, z) * smoothstep(30.0, 10.0, y) * .9
    return np.clip(grip + wrist + cheek + fore, 0, 1)


def sooted_wood(ctx, seed=200):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    walb, wsm, wh = walnut(P, seed=5, figure=.7)
    m = fbm(warp(P * .03, 1.0, 1.0, seed=seed, octaves=2), 4, seed=seed + 1); fine = fbm(P * .3, 3, seed=seed + 2)
    stain = mix(SOOTWOOD, SOOTWOOD_LIT, smoothstep(.3, .7, m))
    # the grain shows through the stain as a darker figure
    lum = walb.mean(-1, keepdims=True) / max(1e-4, float(walb.mean())); alb = stain * (.75 + .3 * lum)
    soot = np.clip(up(ctx) * .7 + .3 * smoothstep(.55, .8, fbm(P * .04, 3, seed=seed + 3)), 0, 1)
    alb = mix(alb, srgb('#0c0907'), .55 * soot)
    hr = hand_rub(P, ctx.N)
    grain = fbm(np.stack([P[..., 2] * .012, P[..., 1] * .12, P[..., 0] * .12], -1), 3, seed=seed + 5)   # streaks along the grain
    rub = np.clip(hr * (.35 + .65 * smoothstep(.35, .7, grain)), 0, 1)
    edge = edge_wear(ctx, .02, .06, seed + 6, .3, (.4, .62)) * 1.1
    through = np.clip(np.maximum(.75 * rub, edge), 0, 1)
    alb = mix(alb, walb * .62, .8 * through)
    smooth = .3 + .08 * (fine - .5) + .12 * hr + .1 * through
    g = crevice(ctx); alb = mix(alb, WOOD_DIRT, .5 * g); smooth = smooth - .1 * g
    sc = scratches(P, .35, seed + 8, px=max(ctx.mm_per_texel)); alb = mix(alb, walb * .9, .5 * sc)
    h = wh + .01 * (fine - .5) - .02 * sc
    return alb.astype(F32), np.clip(smooth, .05, .9).astype(F32), h.astype(F32)


# ---------------------------------------------------------------------- the candle (design space u = z, v = y, mm)
CZ = -262.0
WICK_U = CZ - 4.0
FLAME_C = (WICK_U, 22.0)
HALO_C = (CZ - 2.0, 7.0); HALO_R = 36.0       # a gilt roundel behind the whole candle (a small disc behind the flame read as a light bulb)
CANDLE_DRIPS = [(-11.5, 13.0, 3.2), (-5.0, 24.0, 2.6), (5.5, 9.0, 2.4), (12.0, 19.0, 3.0)]   # u offset, length, width


def candle_top(u): return 6.0 - 2.6 * np.exp(-((u - WICK_U) / 6.0) ** 2) + .8 * np.sin(u * .5)


def candle_layers(u, v):
    L = {}
    body = np.maximum(np.abs(u - CZ) - 14.5, np.maximum(v - candle_top(u), -26.0 - v))
    drips = np.full(u.shape, 1e3, F32)
    for k, (du, ln, w) in enumerate(CANDLE_DRIPS):
        uc = CZ + du + .6 * np.sin(v * .4 + k)
        d = np.maximum(np.abs(u - uc) - w * (.5 - .12 * np.clip((6 - v) / ln, 0, 1)), np.maximum(v - 7.0, (6.0 - ln) - v))
        drop = sd_circle(u, v, uc, 6.0 - ln, w * .55)
        drips = np.minimum(drips, smin(d, drop, 1.0))
    L['body'] = body; L['drips'] = drips
    L['candle'] = np.minimum(body, drips)
    L['wick'], _ = sd_segment(u, v, (WICK_U, candle_top(np.array(WICK_U)) - .5), (WICK_U + .6, 12.5)); L['wick'] = L['wick'] - .8
    # flame: a teardrop leaning a little, white heart inside a gold body with an ember tip
    fu, fv = FLAME_C; t = np.clip((v - (fv - 8.0)) / 26.0, 0, 1)
    lean = 1.8 * t * t
    rad = 6.0 * np.sin(np.pi * np.clip(t * 1.05 + .04, 0, 1)) ** .65 * (1 - .62 * t)
    fl = np.abs(u - fu - lean) - rad
    fl = np.maximum(fl, np.maximum((fv - 8.0) - v, v - (fv + 18.0)))
    L['flame'] = smin(fl, sd_circle(u, v, fu, fv - 3.0, 5.6), 2.0)
    core = np.maximum(np.abs(u - fu - lean * .7) - rad * .45, np.maximum(v - (fv + 9.0), (fv - 5.0) - v))
    L['core'] = smin(core, sd_circle(u, v, fu, fv - 3.5, 2.6), 1.5)
    L['halo'] = sd_circle(u, v, HALO_C[0], HALO_C[1], HALO_R)
    return L


# lilies across the candle's foot: (bloom base, direction deg, length, mouth width); a bud; a stem through them
LILIES = [((CZ + 27.0, -18.0), 12.5, 8.0), ((CZ - 30.0, -26.0), 11.0, 36.0)]
BUDS = [((CZ + 47.0, -8.0), 38.0, 14.0, 5.5)]
STEM = [(CZ - 58.0, -40.0), (CZ - 40.0, -30.0), (CZ - 20.0, -25.0), (CZ + 2.0, -22.5), (CZ + 22.0, -19.0), (CZ + 47.0, -8.0)]
LEAVES = [((CZ - 14.0, -24.0), 205.0, 24.0, .5), ((CZ + 6.0, -22.0), -25.0, 22.0, -.45), ((CZ - 44.0, -33.0), 222.0, 16.0, .4)]


def _rot(e, deg):
    a = np.radians(deg); return (e[0] * np.cos(a) - e[1] * np.sin(a), e[0] * np.sin(a) + e[1] * np.cos(a))


def trumpet(u, v, base, deg, length, width, bud=False):
    """A trumpet lily seen from the side: a narrow tube flaring to a mouth, two outer petals that curl back at their
    tips, a short centre petal and stamens standing out of the mouth. bud: a closed, pointed bud. Returns the
    flower's sd, along / across stroke coordinates (mm, the flower's own frame) and the stamens' sd."""
    e = (np.cos(np.radians(deg)), np.sin(np.radians(deg))); n = (-e[1], e[0])
    pt = lambda a, c: (base[0] + a * e[0] + c * n[0], base[1] + a * e[1] + c * n[1])
    a = (u - base[0]) * e[0] + (v - base[1]) * e[1]; c = (u - base[0]) * n[0] + (v - base[1]) * n[1]
    if bud:
        s = np.clip(a / length, 0, 1); hw = width * .5 * np.sin(np.pi * np.clip(s * .92 + .08, 0, 1)) ** .7 * (1 - .35 * s)
        return np.maximum(np.abs(c) - hw, np.maximum(-a, a - length)).astype(F32), a, c, np.full(u.shape, 1e3, F32)
    lt = .6 * length; s = np.clip(a / lt, 0, 1)
    hw = .8 + (width * .42 - .8) * s ** 1.8
    sd = np.maximum(np.abs(c) - hw, np.maximum(-a, a - lt))
    for sg in (1, -1):                                                  # outer petals: out, then back
        p0 = pt(lt - 1.5, sg * width * .3); d1 = _rot(e, sg * 32); d2 = _rot(e, sg * 80); d3 = _rot(e, sg * 135)
        p1 = (p0[0] + .24 * length * d1[0], p0[1] + .24 * length * d1[1]); p2 = (p1[0] + .16 * length * d2[0], p1[1] + .16 * length * d2[1])
        p3 = (p2[0] + .08 * length * d3[0], p2[1] + .08 * length * d3[1])
        d, al, tot = sd_polyline(u, v, [p0, p1, p2, p3]); t = al / tot
        sd = smin(sd, d - width * .25 * (1 - .75 * t) - .35, 1.0)
    d, al, tot = sd_polyline(u, v, [pt(lt - 2.0, 0), pt(lt + .26 * length, .6)]); t = al / tot     # the centre petal
    sd = smin(sd, d - width * .17 * (1 - .8 * t) - .3, 1.0)
    st = np.full(u.shape, 1e3, F32)
    for k, off in enumerate((-16.0, 2.0, 19.0)):                      # stamens: filaments and anthers past the mouth
        d0 = _rot(e, off); tip = (pt(lt, 0)[0] + (.3 + .04 * k) * length * d0[0], pt(lt, 0)[1] + (.3 + .04 * k) * length * d0[1])
        d, _ = sd_segment(u, v, pt(lt - 1, 0), tip); st = np.minimum(st, np.minimum(d - .4, sd_circle(u, v, tip[0], tip[1], 1.0)))
    return sd.astype(F32), a, c, st


def star_lily(u, v, c, r, rot):
    """An open lily seen from the front: six pointed petals (three broad outer, three narrower inner) round a green
    throat, their tips turned a little, a ring of stamens. Seen from the side a lily's two petals read as wings, so
    every open bloom faces the viewer. Returns sd, along / across (each petal's own frame), stamens sd, radial 0..1."""
    du, dv = u - c[0], v - c[1]; rad = np.hypot(du, dv); ang = np.arctan2(dv, du) - np.radians(rot)
    sd = np.full(u.shape, 1e3, F32); al = np.zeros(u.shape, F32); ac = np.zeros(u.shape, F32)
    for k in range(6):
        a0 = k * np.pi / 3 + np.radians((7.0, -5.0, 9.0, -8.0, 4.0, -6.0)[k]); ln = r * ((1.0, .8, .93, .84, 1.04, .78)[k]); w = r * (.42 if k % 2 == 0 else .32)
        e = (np.cos(a0 + np.radians(rot)), np.sin(a0 + np.radians(rot))); n = (-e[1], e[0])
        pa = du * e[0] + dv * e[1]; pc = du * n[0] + dv * n[1] - .12 * r * (np.clip(pa / ln, 0, 1) ** 3)      # tips turn
        t = np.clip(pa / ln, 0, 1); hw = w * .5 * np.sin(np.pi * np.clip(t * .85 + .1, 0, 1)) ** .75
        f = np.maximum(np.abs(pc) - hw, np.maximum(-pa, pa - ln))
        m = f < sd; sd = np.where(m, f, sd); al = np.where(m, pa, al); ac = np.where(m, pc, ac)
    st = np.full(u.shape, 1e3, F32)
    for k in range(6):
        a0 = (k + .5) * np.pi / 3 + np.radians(rot) + .15 * np.sin(k * 2.3); tip = (c[0] + .48 * r * np.cos(a0), c[1] + .48 * r * np.sin(a0))
        st = np.minimum(st, sd_circle(u, v, tip[0], tip[1], max(.9, .085 * r)))
    return sd.astype(F32), al, ac, st, np.clip(rad / r, 0, 1.4)


def leaf_field(u, v, leaves, w):
    lf = np.full(u.shape, 1e3, F32)
    for (b, deg, ln, bend) in leaves:
        a0 = np.radians(deg); pts = [b]
        for s in np.linspace(.25, 1, 4):
            a = a0 + bend * s; p = pts[-1]; pts.append((p[0] + ln / 4 * np.cos(a), p[1] + ln / 4 * np.sin(a)))
        dd, al, tot = sd_polyline(u, v, pts); s = al / tot
        lf = np.minimum(lf, dd - w * np.sin(np.pi * np.clip(s, 0, 1)) ** .7)
    return lf


def flowers(u, v, blooms, buds):
    sd = np.full(u.shape, 1e3, F32); al = np.zeros(u.shape, F32); ac = np.zeros(u.shape, F32); st = np.full(u.shape, 1e3, F32); tube = np.zeros(u.shape, F32)
    for (b, r, rot) in blooms:
        f, a1, c1, s1, t1 = star_lily(u, v, b, r, rot); m = f < sd
        sd = np.where(m, f, sd); al = np.where(m, a1, al); ac = np.where(m, c1, ac); st = np.minimum(st, s1); tube = np.where(m, t1 * 1.3, tube)
    for (b, deg, ln, w) in buds:
        f, a1, c1, _ = trumpet(u, v, b, deg, ln, w, bud=True); m = f < sd
        sd = np.where(m, f, sd); al = np.where(m, a1, al); ac = np.where(m, c1, ac); tube = np.where(m, .3 * a1 / ln, tube)
    return sd, al, ac, st, tube


def lily_layers(u, v):
    L = {}
    d, _, _ = sd_polyline(u, v, STEM); L['stem'] = d - 1.3
    L['leaves'] = leaf_field(u, v, LEAVES, 2.6)
    L['petals'], L['pal'], L['pac'], L['stamens'], L['tube'] = flowers(u, v, LILIES, BUDS)
    return L


def paint_lilies(alb, smooth, h, ctx, uu, vv, Lf, face, jag, seed, kw):
    """Leaves and stem, then the white trumpets shaded green-cream down the tube, a grey shadow on the far petal edge,
    then the stamens."""
    alb, smooth, h, _ = brushed(alb, smooth, h, Lf['leaves'] + jag * .4, uu, vv, LEAF, ctx, seed, width=1.8, dry=.6, mask=face, gloss=.4, thick=.03,
                                dirt=WOOD_DIRT, **kw)
    alb, smooth, h, _ = brushed(alb, smooth, h, Lf['stem'] + jag * .3, uu, vv, LEAF_DEEP * 1.4, ctx, seed + 1, width=1.5, dry=.4, mask=face, gloss=.4, thick=.03, **kw)
    t = np.clip(Lf['tube'], 0, 1.4)
    pcol = mix(LILY_THROAT, LILY, smoothstep(.15, .85, t)); pcol = mix(pcol, LILY_SHADE, .5 * smoothstep(1.0, 4.0, -Lf['pac']) * smoothstep(.5, 1.0, t))
    alb, smooth, h, _ = brushed(alb, smooth, h, Lf['petals'] + jag * .35, Lf['pal'], Lf['pac'], pcol, ctx, seed + 2, width=1.6, dry=.5, mask=face, gloss=.5,
                                thick=.045, sd_dark=Lf['petals'] + 1.4, dark=LILY_SHADE * .8, dirt=WAX_DIRT, **kw)
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(Lf['stamens'], ctx) * face, STAMEN, ctx, seed + 3, streak=0.0, chip=.05, gloss=.3, thick=.03)
    return alb, smooth, h


def paint_candle(alb, smooth, h, ctx, seed=600):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.45, .7, np.abs(ctx.N[..., 0]))
    if face.max() == 0 or z.max() < CZ - 90 or z.min() > CZ + 70: return alb, smooth, h
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .4, .07)
    C = candle_layers(uu, vv); Lf = lily_layers(uu, vv)
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.4
    kw = dict(chip=.18, wear_edges=1.0, age=np.array([.95, .9, .82], F32))
    # the roundel: old gilt laid in diagonal strokes, glowing pale round the flame and darkening to umber at its rim,
    # ragged at the edge; a dark ring a little inside the rim
    hd = C['halo'] + jag * 1.2 + (fbm(np.stack([uu * .08, vv * .08], -1), 2, seed=seed + 2) - .5) * 2.5
    ang = np.radians(35); a1 = uu * np.cos(ang) + vv * np.sin(ang); c1 = -uu * np.sin(ang) + vv * np.cos(ang)
    glow = np.hypot(uu - FLAME_C[0], (vv - FLAME_C[1] + 4.0) * .85) / HALO_R
    hcol = mix(HALO_LIT, HALO, smoothstep(.1, .55, glow)); hcol = mix(hcol, srgb('#6e4f22'), smoothstep(.5, 1.05, glow))
    alb, smooth, h, _ = brushed(alb, smooth, h, hd, a1, c1, hcol, ctx, seed + 3, width=2.6, dry=.8, mask=face, gloss=.42, thick=.04, dirt=WAX_DIRT, **kw)
    ring = np.abs(C['halo'] + 3.2) - .9 + jag * .4
    alb, smooth, h, _ = brushed(alb, smooth, h, ring, np.arctan2(vv - HALO_C[1], uu - HALO_C[0]) * HALO_R, C['halo'], srgb('#2b1d10'), ctx, seed + 13,
                                width=2.0, dry=.5, mask=face, gloss=.4, thick=.03, **kw)
    # candle body: cream beeswax with a shaded side away from the light, then the runs of wax in relief
    cd = C['candle'] + jag * .5
    shade = smoothstep(CZ - 2.0, CZ - 14.0, uu)
    ccol = mix(CANDLE, CANDLE_SHADE, .7 * shade) * (1 + .08 * smoothstep(CZ + 6.0, CZ + 13.0, uu))[..., None]
    alb, smooth, h, cov = brushed(alb, smooth, h, cd, vv, uu, ccol, ctx, seed + 4, width=3.0, dry=.5, mask=face, gloss=.5, thick=.06, dirt=WAX_DIRT, **kw)
    dr = aa(C['drips'] - .2, ctx) * face; dome = smoothstep(.0, -2.0, C['drips'])
    alb = mix(alb, CANDLE_LIT, .55 * dr * dome); h = h + .18 * dr * dome
    rim = aa(np.abs(C['drips'] + .5) - .45, ctx) * face * smoothstep(CZ - 20, CZ + 20, uu) * (vv < 5.5)
    alb = mix(alb, CANDLE_SHADE * .8, .55 * rim)
    alb = mix(alb, CANDLE_SHADE * .75, .5 * aa(np.abs(vv - candle_top(uu) + .8) - .7, ctx) * aa(np.abs(uu - CZ) - 14.0, ctx) * face)
    # wick and flame (painted as enamel with no streaks: bright, clean)
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(C['wick'], ctx) * face, WICK, ctx, seed + 5, streak=0.0, chip=.05, gloss=.2, thick=.02)
    fd = C['flame'] + jag * .4
    tip = smoothstep(FLAME_C[1] + 4.0, FLAME_C[1] + 17.0, vv)
    fcol = mix(FLAME, FLAME_TIP, .8 * tip)
    alb, smooth, h, _ = brushed(alb, smooth, h, fd, vv, uu - FLAME_C[0], fcol, ctx, seed + 6, width=2.0, dry=.3, mask=face, gloss=.5, thick=.04, chip=.08,
                                wear_edges=.6, age=np.array([.98, .96, .92], F32))
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(C['core'] + jag * .3, ctx, 1.4) * face, FLAME_CORE, ctx, seed + 7, streak=.2, chip=.05, gloss=.55, thick=.03)
    alb, smooth, h = paint_lilies(alb, smooth, h, ctx, uu, vv, Lf, face, jag, seed + 8, kw)
    # grime washed over the painting where hands do not reach
    g = smoothstep(.55, .8, fbm(P * .05, 3, seed=seed + 12)) * .25; alb = mix(alb, WOOD_DIRT * 2, g)
    return alb, smooth, h


# ---------------------------------------------------------------------- the lower handguard: lily vine and mourning band
VINE = [(286.0, 16.0), (300.0, 24.0), (318.0, 30.0), (338.0, 31.0), (356.0, 36.0), (372.0, 42.0), (388.0, 44.0)]
VINE_BLOOMS = [((320.0, 24.0), 9.5, 12.0), ((357.0, 29.0), 8.0, 40.0)]
VINE_BUDS = [((388.0, 44.0), -45.0, 10.0, 4.4)]
VINE_LEAVES = [((300.0, 24.0), 230.0, 15.0, .5), ((338.0, 31.0), -35.0, 14.0, -.4), ((372.0, 42.0), 210.0, 11.0, .4)]
BAND_Z = (398.0, 418.0)


def paint_vine(alb, smooth, h, ctx, seed=700):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.4, .7, np.abs(ctx.N[..., 0]))
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .3, .06)
    d, _, _ = sd_polyline(uu, vv, VINE); stem = d - 1.1
    Lf = dict(stem=stem, leaves=leaf_field(uu, vv, VINE_LEAVES, 2.2))
    Lf['petals'], Lf['pal'], Lf['pac'], Lf['stamens'], Lf['tube'] = flowers(uu, vv, VINE_BLOOMS, VINE_BUDS)
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.0
    kw = dict(chip=.2, wear_edges=1.0, age=np.array([.95, .9, .82], F32))
    alb, smooth, h = paint_lilies(alb, smooth, h, ctx, uu, vv, Lf, face, jag, seed + 2, kw)
    # the mourning band: black crepe wound round the handguard, crinkled, its edges frayed, shadow on the wood beside it
    zz = z + (fbm(np.stack([y * .2, x * .2], -1), 2, seed=seed + 5) - .5) * 2.5
    inband = smoothstep(BAND_Z[0] - .5, BAND_Z[0] + .5, zz) * smoothstep(BAND_Z[1] + .5, BAND_Z[1] - .5, zz)
    shadow = (smoothstep(BAND_Z[0] - 4.0, BAND_Z[0], zz) * smoothstep(BAND_Z[1] + 4.0, BAND_Z[1], zz)) * (1 - inband)
    alb = alb * (1 - .45 * shadow)[..., None]
    crinkle = fbm(np.stack([z * .9, (y + x) * .25], -1), 4, seed=seed + 6); weave = np.abs(np.sin(z * 2.2)) * np.abs(np.sin((y - x) * 2.2))
    ccol = mix(CREPE, CREPE_LIT, .5 * smoothstep(.45, .8, crinkle) + .15 * weave)
    alb = mix(alb, ccol, inband); smooth = mix(smooth, .18, inband); h = h + inband * (.35 + .12 * crinkle + .03 * weave)
    wrap = smoothstep(.45, .35, np.abs(frac((zz - BAND_Z[0]) / 6.7 + (y - x) * .02) - .5)) * inband
    alb = alb * (1 - .35 * wrap)[..., None]; h = h - .08 * wrap
    return alb, smooth, h


def paint_wood(ctx):
    alb, smooth, h = sooted_wood(ctx)
    name = ctx.chart.name
    if name.startswith('stock'): alb, smooth, h = paint_candle(alb, smooth, h, ctx)
    if name.startswith('hg.'): alb, smooth, h = paint_vine(alb, smooth, h, ctx)
    if name.startswith(('stock', 'uhg')): alb, smooth, h = lay_wax(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=H(h))


PAINTERS = dict(rec=paint_rec, rec_in=paint_rec_in, cavity=paint_cavity, engr=paint_engr, steel=paint_steel, steel_dark=paint_steel_dark, rivet=paint_rivet,
                wood=paint_wood, gilt=paint_gilt, barrel=paint_barrel, bronze=paint_bronze, magsteel=paint_magsteel, follower=paint_follower, lips=paint_lips,
                brass=paint_brass, copper=paint_copper, carrier=paint_carrier, carrier_dark=paint_carrier_dark)


def paint(ctx):
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]
