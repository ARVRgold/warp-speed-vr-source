"""BANSHEE paint for the MP5: a punk's leather jacket turned into a gun, with a wailing ghost brushed on its back.
Every finish and motif is a procedure of the texel's model position (mm), normal, baked occlusion and convexity.
Nothing is sampled from images. No letters, numbers or logos anywhere.

Finishes: black stoving paint over grey-green phosphate on steel (thinned to phosphate where hands work it, rubbed
to bright steel on the sharpest edges, carbon round the port and muzzle), bare steel drum and claw mount, black
pebble-grain leather with creases and brown rub-through, red tartan cloth (frayed ends, a seam underneath, grime
where the hand grips), black cloth friction tape in a spiral on the grip (frayed edges, palm polish), blued steel
magazine rubbed to metal on its ribs, chrome studs, red cord laces, signal-red enamel on every reload touch point.
Motif: a bone-white banshee brushed on both flanks of the leather sleeve: a long wailing face with hollow eyes and
black tear streaks, a red throat, hair and shroud streaming back to the butt in dry-brush trails, the paint crazed
the way paint on an old leather jacket crazes.

Matte black finishes are dielectric (fine/PROCEDURE.md: metal glares white at grazing angles); bright steel on them
is painted as a light, smoother dielectric.
"""
import numpy as np
from fine.noise import fbm, value, ridged, cells, smoothstep, mix, srgb, warp
from . import mp5_model as M
from .mk18_paint import (F32, frac, full, sd_circle, sd_polyline, smin, bezier, hand, edge_wear, crevice, scratches, up, side, polymer,
                         parkerised, bright_metal, enamel, chips, aa, brushed, paint_cavity, paint_brass, paint_copper, paint_carrier,
                         paint_carrier_dark, paint_lips, paint_steel_in, paint_stud, paint_follower, paint_rubber, paint_pinsteel,
                         GRIME, DUST, SOOT, STEEL, STEEL_DARK, NICKEL, BONE, BONE_DIRT, BONE_SHADE, BONE_LIT, YELLOW, POLY)

# ------------------------------------------------------------------------------------------- palette (linear)
BLACK = srgb('#18191b'); BLACK_IN = srgb('#0c0c0d'); PHOS = srgb('#3e413b'); BARE = srgb('#8c8e91')
LEATHER = srgb('#151314'); LEATHER_BROWN = srgb('#4d3121'); LEATHER_RUB = srgb('#2c1f18')
RED = srgb('#c41d1b'); RED_DEEP = srgb('#6a0c0d'); RED_LIT = srgb('#ef5f4a')
BLUED = srgb('#171c27'); BLUED_WORN = srgb('#5d6670')
TAPE = srgb('#191919'); TAPE_FUZZ = srgb('#55534d')
T_RED = srgb('#a8141a'); T_BLACK = srgb('#121212'); T_GREEN = srgb('#1d3a2b'); T_NAVY = srgb('#18213f'); T_YELLOW = srgb('#d2ad2c'); T_WHITE = srgb('#d9d6cb')
GHOST = srgb('#e8e3d3')

HG_C = 40.0         # the handguard's section centre height (the tartan's seam and the threads go round it)

METAL = {'steel', 'steel_in', 'pinsteel', 'stud', 'carrier', 'carrier_dark', 'lips', 'brass', 'copper', 'drum', 'rail', 'eyelet'}


def metallic(chart): return 1.0 if chart.material in METAL else 0.0


def _box(z, y, z0, z1, y0, y1, soft):
    return smoothstep(z0 - soft, z0 + soft, z) * smoothstep(z1 + soft, z1 - soft, z) * smoothstep(y0 - soft, y0 + soft, y) * smoothstep(y1 + soft, y1 - soft, y)


# ------------------------------------------------------------------------------------------- black stoving paint
def handled(P):
    """Where hands work the gun (0..1): the left flank round the paddle, the magazine housing, the tube top where the
    support thumb rides, the sight block, the stock join."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    m = _box(z, y, -20, 135, 42, 86, 14) * smoothstep(0, -8, x)
    m = np.maximum(m, _box(z, y, 180, 272, -64, 12, 8) * .6)
    m = np.maximum(m, _box(z, y, 262, 520, 70, 96, 22) * .55)
    m = np.maximum(m, _box(z, y, 518, 560, 25, 130, 6) * .5)
    m = np.maximum(m, _box(z, y, -100, -40, 4, 100, 10) * .5)
    return m


def stoving(ctx, seed=1, hands=None, gloss=.36, tone=BLACK):
    """Black stoving paint over grey-green phosphate: faint orange peel, satin sheen, thinned to phosphate in soft
    patches where hands work it, chipped, rubbed to bright steel on the sharpest edges, grime, dust."""
    P = ctx.P; mott = fbm(P * .05, 4, seed=seed); micro = value(P * 2.2, seed + 3)
    alb = tone * (.86 + .28 * mott + .06 * (micro - .5))[..., None]
    smooth = gloss + .05 * (mott - .5) + .1 * (fbm(P * .012, 2, seed=seed + 30) - .5)
    h = .004 * (micro - .5) + .008 * (fbm(P * .9, 2, seed=seed + 5) - .5)
    if hands is not None:
        # worked by hands: the black polishes first, then breaks through to phosphate in small ragged islands that
        # start at the edges of the worked area's relief
        n = fbm(warp(P * .14, 1.4, 1.0, seed=seed + 40, octaves=2), 4, seed=seed + 41)
        th = hands * (.28 + .7 * n) + .06 * (value(P * 1.1, seed + 42) - .5) + .3 * hands * smoothstep(.004, .03, ctx.cvx)
        polish = smoothstep(.3, .55, th); through = smoothstep(.64, .67, th)
        alb = alb * (1 + .1 * polish)[..., None]; smooth = smooth + .12 * polish
        alb = mix(alb, PHOS * (.85 + .3 * micro)[..., None], through); smooth = smooth - .2 * through; h = h - .012 * through
    sc = scratches(P, .5, seed + 7, px=max(ctx.mm_per_texel)); alb = mix(alb, PHOS * 1.4, .55 * sc); smooth = smooth + .08 * sc; h = h - .006 * sc
    flake, ring = chips(ctx, .22, seed + 50); alb = mix(alb, PHOS * (.9 + .2 * micro)[..., None], flake); alb = mix(alb, alb * .7, .5 * ring); h = h - .02 * flake
    w = edge_wear(ctx, seed=seed + 11); w = np.maximum(w, edge_wear(ctx, .05, .08, seed + 12, .3, (.5, .64)) * .7)
    alb = mix(alb, PHOS * 1.2, .75 * smoothstep(0, .45, w)); alb = mix(alb, BARE * (.8 + .2 * micro)[..., None], .85 * smoothstep(.4, 1, w)); smooth = mix(smooth, .6, w)
    g = crevice(ctx); alb = mix(alb, GRIME, .55 * g); smooth = smooth - .18 * g
    d = up(ctx) * smoothstep(.45, .8, fbm(P * .08, 3, seed=seed + 21)) * .22; alb = mix(alb, DUST, d); smooth = smooth - .15 * d
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


def paint_paint(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = stoving(ctx, seed=11, hands=handled(P))
    # carbon blown out of the port and back along the right flank, soot on the sight block's face
    port = smoothstep(4, 16, x) * np.exp(-((z - 214) / 60) ** 2) * np.exp(-((y - 46) / 24) ** 2)
    carbon = np.clip(port * 1.7, 0, 1) * smoothstep(.3, .72, fbm(P * .12, 3, seed=31)); alb = mix(alb, SOOT, .6 * carbon); smooth = smooth - .2 * carbon
    face = smoothstep(548, 556, z) * smoothstep(.5, .9, ctx.N[..., 2]) * smoothstep(.35, .75, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .5 * face)
    if ctx.chart.name.startswith(('rec.f0', 'rec.f2')) and not ctx.chart.name.startswith(('rec.f0.p0', 'rec.f2.p0')):
        # bone-white banshee hair streaming back along both flanks, between the two pressed indents
        zz, yy = hand(z, y, 61, .45, .08); L = wisp_layers(zz, yy, coords=True); Ld = wisp_layers(zz - 1.0, yy - 1.2); Ll = wisp_layers(zz + .8, yy + 1.0)
        face = smoothstep(.6, .85, np.abs(ctx.N[..., 0]))
        alb, smooth, h, _ = brushed(alb, smooth, h, L['bone'], L['along'], L['across'], GHOST, ctx, 62, sd_dark=Ld['bone'], sd_lit=Ll['bone'],
                                    dark=BONE_SHADE, lit=BONE_LIT, width=1.6, dry=1.0, mask=face, chip=.34, gloss=.5, thick=.035, wear_edges=1.2,
                                    age=YELLOW, dirt=BONE_DIRT)
    if ctx.chart.name == 'tube':
        s = np.arctan2(x, y - M.TUBE_Y) * M.TUBE_R; zz, ss = hand(z, s, 41, .5, .08); sd = checker_sd(zz, ss)
        rub = smoothstep(.5, .8, handled(P) * fbm(P * np.array([.3, .3, .05], F32), 3, seed=42) * 1.4)        # the support thumb's track
        alb, smooth, h, _ = brushed(alb, smooth, h, sd, zz, ss, BONE, ctx, 43, width=1.8, dry=.7, mask=1 - .85 * rub, chip=.35, gloss=.55, thick=.04, age=YELLOW)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=h * .001)


# three long tapering strokes per flank, heads behind the magazine housing, tails dry-brushed out toward the stock:
# the banshee's hair carried forward from the stock onto the metal
WISPS = [((140, 44), (100, 56), (50, 27), (-40, 47), 3.0),
         ((124, 33), (86, 23), (30, 47), (-60, 30), 2.6),
         ((104, 51), (74, 40), (20, 56), (-24, 52), 1.9)]


def wisp_layers(z, y, coords=False):
    """The receiver wisps in flank space (z, y): dict(bone sd) and, with coords, stroke coordinates."""
    sd = np.full(z.shape, 1e9, F32); along = np.zeros(z.shape, F32); across = np.zeros(z.shape, F32)
    for k, (p0, p1, p2, p3, W) in enumerate(WISPS):
        pts = bezier(p0, p1, p2, p3, n=20); d, al, L, sg = sd_polyline(z, y, pts, signed=True); t = np.clip(al / L, 0, 1)
        w = W * smoothstep(0, .22, t) ** .6 * (1 - t) ** .8 * (.9 + .1 * np.sin(t * 11.0 + k)) + .25
        streak = (value(np.stack([d * sg * 1.6, al * .06 + k * 2.3], -1), 600 + k) - .42) * 4.5 * smoothstep(.5, 1.0, t)
        one = d - w + streak
        if coords: m = one < sd; along = np.where(m, al, along); across = np.where(m, d * sg, across)
        sd = np.minimum(sd, one)
    out = dict(bone=sd)
    if coords: out.update(along=along, across=across)
    return out


# hand-painted tartan in the trigger housing's side panels: the handguard's sett, coarser (no hairlines) and brushed
PAINT_SETT = [(T_RED, 7.0), (T_BLACK, 1.2), (T_RED, 1.2), (T_BLACK, 2.8), (T_GREEN, 3.0), (T_BLACK, 2.8), (T_YELLOW, 1.1), (T_BLACK, 2.8),
              (T_NAVY, 2.4), (T_WHITE, 1.1), (T_NAVY, 2.4)]
_PS_EDGES = np.cumsum([w for _, w in PAINT_SETT]); _PS_COL = np.array([c for c, _ in PAINT_SETT], F32); _PS_HALF = float(_PS_EDGES[-1])


def paint_sett(t):
    t = np.mod(t, 2 * _PS_HALF); t = np.where(t > _PS_HALF, 2 * _PS_HALF - t, t)
    return _PS_COL[np.clip(np.searchsorted(_PS_EDGES, t), 0, len(PAINT_SETT) - 1)]


def panel_sd(z, y):
    """Signed distance (mm) to the housing's side panel outline, inset 1.6 mm (negative inside)."""
    from .shapes import fillet_loop
    loop = fillet_loop(np.array(M.PANEL, float), M.PANEL_R, 1.0); d, _, _ = sd_polyline(z, y, np.vstack([loop, loop[:1]]))
    inside = np.zeros(z.shape, bool)
    for (z0, y0), (z1, y1) in zip(loop, np.roll(loop, -1, 0)):       # even-odd crossings of a ray toward +z
        if y0 == y1: continue
        cross = ((y0 > y) != (y1 > y)) & (z < z0 + (y - y0) * (z1 - z0) / (y1 - y0))
        inside ^= cross
    return np.where(inside, -d, d) + 2.6


def painted_tartan(alb, smooth, h, ctx, seed=640):
    P = ctx.P; z, y = P[..., 2], P[..., 1]; px = max(ctx.mm_per_texel)
    zz, yy = hand(z, y, seed, 1.0, .15)
    u = zz + 4.0; v = yy + 30.0; cu = 0; cv = 0
    for o in (-.33, 0.0, .33): cu = cu + paint_sett(u + o * px) / 3; cv = cv + paint_sett(v + o * px) / 3
    col = mix(cu, cv, .5) * (.94 + .12 * (value(np.stack([zz * .3, yy * .3], -1), seed + 1) - .5))[..., None]
    sd = panel_sd(zz, yy)
    return brushed(alb, smooth, h, sd, z, y - 30.0, col, ctx, seed + 2, width=2.2, dry=.8, chip=.3, gloss=.5, thick=.035, wear_edges=1.3,
                   age=np.array([.9, .86, .8], F32), dirt=GRIME)


CHECK, CHECK_Z = 8.5, (268.0, 514.0)


def checker_sd(z, s):
    """Hand-painted two-tone checks along the cocking tube's top: two squares across, bone on black. Negative inside
    the bone squares."""
    i = np.floor((z - CHECK_Z[0]) / CHECK); j = np.floor(s / CHECK)
    u = (z - CHECK_Z[0]) - (i + .5) * CHECK; v = s - (j + .5) * CHECK; m = np.maximum(np.abs(u), np.abs(v))
    bone = np.mod(i + j, 2) == 0
    sd = np.where(bone, m - CHECK / 2, CHECK / 2 - m)
    return np.maximum(np.maximum(sd, np.abs(s) - CHECK), np.maximum(CHECK_Z[0] - z, z - CHECK_Z[1]))


def paint_paint_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=5); a = BLACK_IN * (.8 + .4 * m)[..., None]
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .22, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- bare and dark steel
def blackened_steel(ctx, seed, tone=STEEL, gloss=.55, oxide=.5):
    """Bare steel that was once blackened: dark oxide left in patches and hollows, bright where rubbed."""
    alb, smooth, h = bright_metal(ctx, tone, seed, gloss)
    P = ctx.P; ox = smoothstep(.45, .75, fbm(P * .16, 4, seed=seed + 2)) * oxide * .7 * (1 - edge_wear(ctx, .01, .03, seed + 3))
    alb = mix(alb, tone * .32, ox); smooth = smooth - .15 * ox
    sc = scratches(P, .6, seed + 4, px=max(ctx.mm_per_texel)); alb = mix(alb, tone * 1.15, .5 * sc)
    return alb, smooth, h


def paint_steel(ctx):
    a, s, h = blackened_steel(ctx, 191); return dict(albedo=a, smooth=s, height=h)


def paint_rail(ctx):
    P = ctx.P; a, s, h = blackened_steel(ctx, 192, oxide=.6)
    top = smoothstep(.7, .9, ctx.N[..., 1]) * smoothstep(M.RAIL_TOP - .6, M.RAIL_TOP - .1, P[..., 1])
    scuff = top * smoothstep(.35, .7, fbm(P * np.array([.12, .2, .035], F32), 3, seed=193)); a = mix(a, STEEL * 1.1, .5 * scuff); s = mix(s, .7, scuff)
    return dict(albedo=a, smooth=s, height=h)


def paint_drum(ctx):
    """Bare steel drum, knurled on both rims."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; a, s, h = blackened_steel(ctx, 201, gloss=.6, oxide=.35)
    y0 = M.REC_TOP + 4.0; ang = np.arctan2(x, z + 46.0)
    rim = np.maximum(_box(y, y, y0 + .5, y0 + 3.0, -1e9, 1e9, .2), _box(y, y, y0 + 19.5, y0 + 22.0, -1e9, 1e9, .2)) * smoothstep(.5, .8, 1 - np.abs(ctx.N[..., 1]))
    kn = np.abs(frac(ang * 72 / (2 * np.pi)) - .5) * 2; ridge = smoothstep(.2, .7, kn) * rim
    h = h - .06 * ridge; a = a * (1 - .3 * ridge)[..., None]
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel_dark(ctx):
    a, s, h = parkerised(ctx, tone=STEEL_DARK, seed=161); return dict(albedo=a, smooth=s, height=h * .001)


def paint_eyelet(ctx):
    a, s, h = bright_metal(ctx, NICKEL * .9, 211, .6)
    t = smoothstep(.45, .75, fbm(ctx.P * .3, 3, seed=212)); a = mix(a, NICKEL * .35, .5 * t); s = s - .15 * t
    return dict(albedo=a, smooth=s, height=h)


def paint_barrel(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, seed=171)
    heat = smoothstep(566, 600, z); tint = mix(np.array([.06, .06, .09], F32), np.array([.10, .07, .05], F32), smoothstep(585, 600, z))
    alb = mix(alb, tint, .45 * heat); soot = smoothstep(585, 601, z) * smoothstep(.4, .7, fbm(P * .2, 3, seed=172)); alb = mix(alb, SOOT, .5 * soot)
    return dict(albedo=alb, smooth=smooth - .1 * soot, height=h * .001)


def paint_muzzle(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, tone=srgb('#252526'), seed=181)
    r = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
    soot = np.clip(smoothstep(606, 619, z) * (.5 + .5 * smoothstep(11.0, 6.0, r)) * (.6 + .4 * fbm(P * .3, 3, seed=182)), 0, 1)
    alb = mix(alb, SOOT, .75 * soot); smooth = smooth - .15 * soot
    tip = smoothstep(612, 620, z) * edge_wear(ctx, .015, .05, 183); alb = mix(alb, STEEL * .6, tip); smooth = mix(smooth, .5, tip)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- signal red touch points
def paint_red(ctx):
    """Signal-red enamel over the black, chipped and thumbed down to it."""
    alb, smooth, h = stoving(ctx, seed=221)
    alb, smooth, h, _ = enamel(alb, smooth, h, np.ones(ctx.P.shape[:2], F32), RED, ctx, seed=222, angle=np.radians(80), chip=.26, gloss=.58,
                               thick=.04, wear_edges=1.15, age=np.array([.8, .78, .8], F32), dirt=GRIME)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- polymer
def loose_threads(z, v):
    """A few red threads come loose from the tartan's frayed ends and lie curled on the handguard (z, around mm)."""
    sd = np.full(z.shape, 1e9, F32)
    za, zb = M.WRAP_Z
    for z0, sgn, v0, L, bend in ((za, -1, -18.0, 9.0, 3.0), (za, -1, 7.0, 6.0, -2.5), (za, -1, 24.0, 7.5, 2.0),
                                 (zb, 1, -24.0, 8.0, -2.0), (zb, 1, -6.0, 10.5, 3.0), (zb, 1, 15.0, 6.0, 2.0), (zb, 1, 31.0, 7.0, -3.0)):
        pts = bezier((z0 - sgn * 1.0, v0), (z0 + sgn * L * .4, v0 + bend), (z0 + sgn * L * .7, v0 - bend * .6), (z0 + sgn * L, v0 + bend * .8), n=10)
        d, _, _ = sd_polyline(z, v, pts); sd = np.minimum(sd, d - .28)
    return sd


def paint_polymer(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    moulded = name.startswith(('housing', 'guard'))
    alb, smooth, h = polymer(ctx, POLY, 231, stipple=.07 if moulded else 0.0, gloss=.3, wear=.9 if moulded else .7)
    if moulded:     # scuffed pale where gloves and the support hand rub, a smear of grime along the lower edge
        sc = smoothstep(.62, .8, fbm(np.stack([z * .05, y * .2, x * .05], -1), 4, seed=234)) * smoothstep(.3, .6, np.abs(ctx.N[..., 0]))
        alb = mix(alb, POLY * 2.2, .35 * sc); smooth = smooth - .08 * sc
        alb = mix(alb, GRIME, .3 * smoothstep(-30, -50, y) * smoothstep(.4, .7, fbm(P * .1, 3, seed=235)))
    if name.startswith('hg.'):
        v = np.arctan2(x, y - HG_C) * 21.0; th = aa(loose_threads(z, v), ctx, .8) * smoothstep(.0, .3, np.abs(np.cos(np.arctan2(x, y - HG_C))) + .3)
        alb = mix(alb, T_RED * .8, .85 * th); smooth = mix(smooth, .22, th); h = h + .05 * th
        grip = _box(z, y, 290, 470, -10, 25, 10); alb = mix(alb, GRIME, .25 * grip)
    if name.startswith('housing.') and name.endswith('.h0.floor'):
        alb, smooth, h, _ = painted_tartan(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- tartan cloth
SETT = [(T_RED, 8.5), (T_BLACK, .9), (T_RED, 1.1), (T_BLACK, 3.2), (T_GREEN, 3.4), (T_BLACK, 3.2), (T_YELLOW, .55), (T_BLACK, 3.2),
        (T_NAVY, 2.6), (T_WHITE, .5), (T_NAVY, 2.6)]
_SETT_EDGES = np.cumsum([w for _, w in SETT]); _SETT_COL = np.array([c for c, _ in SETT], F32); _SETT_HALF = float(_SETT_EDGES[-1])


def sett(t):
    """Tartan colour at position t (mm) across the sett (mirrored about each pivot, as a tartan is)."""
    t = np.mod(t, 2 * _SETT_HALF); t = np.where(t > _SETT_HALF, 2 * _SETT_HALF - t, t)
    return _SETT_COL[np.clip(np.searchsorted(_SETT_EDGES, t), 0, len(SETT) - 1)]


def paint_tartan(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    ang = np.arctan2(x, y - HG_C); v = ang * 21.0; u = z      # around (seam underneath, where the wrap's ends meet) and along
    warp_c = 0; weft_c = 0
    for o in (-.33, 0.0, .33):           # box-filter the thin stripes over a texel
        warp_c = warp_c + sett(u + o * px) / 3; weft_c = weft_c + sett(v + 6.0 + o * px) / 3
    tw = np.sin(2 * np.pi * (u + v) / 1.5)          # 2/2 twill: diagonal ridges
    col = mix(warp_c, weft_c, (.5 + .2 * tw)[..., None])
    fuzz = value(P * 3.2, 241); slub = fbm(np.stack([u * .5, v * .08], -1), 3, seed=242)
    col = col * (.82 + .22 * fuzz + .12 * (slub - .5))[..., None]
    col = mix(col, col.mean(-1, keepdims=True) * np.array([1.05, .98, .92], F32), .12 * smoothstep(.2, .8, ctx.N[..., 1])[..., None])   # sun-faded on top
    h = .03 * tw + .03 * (fuzz - .5)
    # grime: everywhere a little, worked in where the support hand grips the underside and in the seam
    dirt = .33 + .45 * _box(z, y, 312, 436, -20, 26, 14) + .3 * smoothstep(.6, .95, np.abs(ang) / np.pi)
    dirt = dirt * (.6 + .6 * fbm(P * .09, 3, seed=243)); col = mix(col, GRIME * .8, np.clip(dirt, 0, 1) * .45)
    # the seam underneath: the overlapping end, a little proud, its edge frayed
    seam = smoothstep(.985, .995, np.abs(ang) / np.pi); col = mix(col, col * .55, seam); h = h + .05 * seam
    # frayed ends: the weft is gone, the warp hangs loose over the polymer
    de = np.minimum(z - M.WRAP_Z[0], M.WRAP_Z[1] - z) + (fbm(np.stack([v * .4, z * .05], -1), 3, seed=244) - .5) * 2.4
    fray = smoothstep(3.2, 1.2, de); thread = smoothstep(.62, .38, np.abs(frac(v / .9 + .2 * value(np.stack([v * .3, z], -1), 245)) - .5) * 2)
    gone = fray * (1 - thread * smoothstep(-.6, .6, de))
    col = mix(col, mix(col, warp_c, .8), fray); col = mix(col, POLY * .7, gone); h = h - .1 * gone
    if ctx.chart.name.startswith('wrap.cap'): col = mix(T_RED * .5, POLY, .5 * thread); h = h * 0
    smooth = .16 + .06 * fuzz - .06 * dirt
    return dict(albedo=np.clip(col, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h.astype(F32) * .001)


# ------------------------------------------------------------------------------------------- cloth friction tape on the grip
def paint_tape(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    zc = (M.grip_back(y) + M.grip_front(y)) / 2; ang = np.arctan2(x, z - zc)
    pitch = 15.0; ph = (-y - 46.0) / pitch + ang / (2 * np.pi)
    jit = (fbm(np.stack([ang * 6.0, y * .05], -1), 3, seed=251) - .5) * .05     # the edge wanders a little
    f = frac(ph + jit)
    edge = smoothstep(.05, .0, f)                                                 # the exposed (lower) edge of each wrap
    shadow = smoothstep(.93, 1.0, f)                                              # the wrap below, in the edge's shadow
    h = .3 * f + .35 * smoothstep(.0, .025, f)
    weave = value(np.stack([ang * 21.0 * 2.2, y * 2.2, x * .2], -1), 252); fuzz = value(P * 3.0, 253)
    across = np.abs(frac((ang * 21.0 + y * .3) / .7) - .5) * 2; along = np.abs(frac(f * pitch / .7) - .5) * 2
    cloth = smoothstep(.3, .8, across) * .5 + smoothstep(.3, .8, along) * .5
    alb = TAPE * (.8 + .22 * weave + .12 * (fuzz - .5) + .14 * cloth)[..., None]; h = h + .025 * cloth
    fibres = edge * smoothstep(.25, .65, value(np.stack([ang * 60.0, y * .8], -1), 254))
    alb = mix(alb, TAPE_FUZZ, .8 * fibres); h = h + .05 * fibres; alb = alb * (1 - .45 * shadow)[..., None]
    # polished and darkened by the palm on the back strap and flanks; grime in the steps
    palm = _box(y, y, -175, -70, -1e9, 1e9, 18) * (.4 + .6 * smoothstep(.0, -.7, ctx.N[..., 2]))
    smooth = .18 + .3 * palm * (1 - edge) + .04 * weave
    alb = mix(alb, TAPE * .7, .35 * palm)
    g = smoothstep(.06, .0, f) * .6 + crevice(ctx) * .5; alb = mix(alb, GRIME * .6, np.clip(g, 0, 1) * .5)
    # the cut end of the tape above the flared base; bare polymer below it
    cut = smoothstep(-201.0, -203.5, y + 2.0 * np.sin(ang * 1.0) + (value(np.stack([ang * 10.0, y], -1), 255) - .5) * 1.2)
    pa, ps, ph_ = polymer(ctx, POLY, 256, gloss=.3, wear=.5)
    alb = mix(alb, pa, cut); smooth = mix(smooth, ps, cut); h = mix(h, ph_, cut) - .2 * cut
    return dict(albedo=alb.astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h.astype(F32) * .001)


# ------------------------------------------------------------------------------------------- blued magazine
def paint_magsteel(ctx):
    P = ctx.P; y = P[..., 1]; m = fbm(P * .05, 4, seed=261); micro = value(P * 2.0, 262)
    alb = BLUED * (.92 + .14 * m + .06 * (micro - .5))[..., None]; smooth = .5 + .06 * (m - .5); h = .003 * (micro - .5)
    # bluing thinned in long streaks where it slides in and out of the well, and on the ribs and edges
    slide = smoothstep(.55, .8, fbm(np.stack([P[..., 0] * .5, P[..., 1] * .02, P[..., 2] * .5], -1), 4, seed=264)) * smoothstep(-40, 10, y)
    alb = mix(alb, mix(BLUED, BLUED_WORN, .45), .5 * slide); smooth = smooth + .1 * slide
    w = np.maximum(edge_wear(ctx, .012, .034, 265) * 1.2, edge_wear(ctx, .006, .02, 266) * .6)
    alb = mix(alb, BLUED_WORN * (.9 + .2 * micro)[..., None], np.clip(w, 0, 1)); smooth = mix(smooth, .62, np.clip(w, 0, 1))
    sc = scratches(P, .9, 267, px=max(ctx.mm_per_texel)); alb = mix(alb, BLUED_WORN, .6 * sc); h = h - .006 * sc
    g = crevice(ctx); alb = mix(alb, GRIME, .5 * g)
    return dict(albedo=alb.astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h.astype(F32) * .001)


# ------------------------------------------------------------------------------------------- laces
def paint_lace(ctx):
    P = ctx.P; tw = np.abs(frac((P[..., 2] * .8 + P[..., 0] * .9 + P[..., 1] * .6) / 1.7) - .5) * 2
    m = fbm(P * .2, 3, seed=271); alb = RED * .75 * (.75 + .3 * m)[..., None] * (1 - .35 * smoothstep(.6, .9, tw))[..., None]
    g = crevice(ctx); alb = mix(alb, GRIME * .7, .5 * g)
    return dict(albedo=alb.astype(F32), smooth=np.full(m.shape, .25, F32), height=(-.06 * smoothstep(.6, .9, tw)).astype(F32) * .001)


# ------------------------------------------------------------------------------------------- leather and the banshee
FACE = (-215.0, 37.0)      # the banshee's face centre on the sleeve flank (z, y)
TENDRILS = [((-203, 72), (-232, 95), (-276, 75), (-332, 88), 6.0),
            ((-212, 67), (-250, 82), (-292, 52), (-356, 70), 8.5),
            ((-224, 57), (-262, 64), (-305, 30), (-373, 46), 9.5),
            ((-230, 42), (-270, 40), (-318, 10), (-374, 17), 9.5),
            ((-228, 27), (-266, 20), (-312, -12), (-370, -10), 8.5),
            ((-219, 11), (-250, 2), (-292, -32), (-347, -38), 7.5),
            ((-206, -3), (-224, -14), (-252, -18), (-292, -34), 4.0)]


def _ellipse(a, b, ca, cb, ra, rb, rot=0.0):
    c, s = np.cos(rot), np.sin(rot); u = (a - ca) * c + (b - cb) * s; v = -(a - ca) * s + (b - cb) * c
    k = np.hypot(u / ra, v / rb); return (k - 1) * min(ra, rb)


def banshee_layers(z, y, coords=False):
    """The banshee in sleeve-flank space (z toward the muzzle, y up): dict(bone, red sd), and with coords the
    stroke coordinates (along, across) of the nearest stroke. Holes (eyes, nose, mouth, tear streaks) are gaps in the
    bone where the black leather shows."""
    a = z - FACE[0]; b = y - FACE[1]
    rot = np.radians(-9.0); c, s = np.cos(rot), np.sin(rot); ar = a * c + b * s; br = -a * s + b * c     # the head leans forward
    head = smin(_ellipse(ar, br, 0, 11, 22.0, 26.0), _ellipse(ar, br, 1.0, -16.0, 15.5, 26.5), 8.0)       # the jaw hangs open
    sil = head; along = br.copy(); across = ar.copy(); best = head.copy()
    for k, (p0, p1, p2, p3, W) in enumerate(TENDRILS):
        pts = bezier(p0, p1, p2, p3, n=18); d, al, L, sg = sd_polyline(z, y, pts, signed=True); t = np.clip(al / L, 0, 1)
        w = W * (1 - t) ** .75 * (.88 + .12 * np.sin(t * 9.0 + k)) + .4
        streak = (value(np.stack([d * sg * 1.3, al * .05 + k * 3.1], -1), 300 + k) - .42) * 6.0 * smoothstep(.45, 1.0, t)   # dry-brush tail
        one = d - w + streak
        if coords: m = one < best; best = np.where(m, one, best); along = np.where(m, al, along); across = np.where(m, d * sg, across)
        sil = smin(sil, one, 4.5)
    eyes = np.minimum(_ellipse(ar, br, -10.2, 8.0, 6.2, 9.8, np.radians(32)), _ellipse(ar, br, 10.5, 8.0, 6.2, 9.8, np.radians(-32)))
    brows = np.full(z.shape, 1e9, F32)
    for sg in (-1, 1):          # sorrowful brows: the inner ends raised
        d, al, tot = sd_polyline(ar, br, [(sg * 3.4, 26.0), (sg * 10.0, 23.6), (sg * 17.8, 16.0)]); t = np.clip(al / tot, 0, 1)
        brows = np.minimum(brows, d - 1.3 * (1 - .55 * t))
    tears = np.full(z.shape, 1e9, F32)
    for ex, L, w0 in ((-11.2, 22.0, 1.15), (11.6, 15.0, 1.0), (-7.6, 11.0, .75), (8.4, 8.0, .6)):
        d, al, tot = sd_polyline(ar, br, [(ex, 2.0), (ex + .5, 2.0 - L * .5), (ex - .3, 2.0 - L)]); t = np.clip(al / tot, 0, 1)
        tears = np.minimum(tears, d - w0 * (1 - .45 * t))
    mouth = _ellipse(ar, br, .9, -22.0, 7.4, 17.0)
    holes = np.minimum(np.minimum(eyes, tears), np.minimum(mouth, brows))
    bone = np.maximum(sil, -holes)
    red = _ellipse(ar, br, 1.0, -25.0, 4.9, 11.8)                            # the throat, red inside the black mouth
    for dx, L, w0 in ((-2.0, 13.0, 1.1), (3.4, 8.5, .9)):                    # and running out of it, down the chin
        d, al, tot = sd_polyline(ar, br, [(dx, -36.5), (dx + .5, -36.5 - L * .5), (dx - .3, -36.5 - L)]); t = np.clip(al / tot, 0, 1)
        red = smin(red, smin(d - w0 * (1 - .3 * t), sd_circle(ar, br, dx - .3, -36.5 - L - w0 * .6, w0 * 1.35), .5), .8)
    out = dict(bone=bone, red=red)
    if coords: out.update(along=along, across=across)
    return out


def leather(ctx, seed=300):
    """Black pebble-grain leather: grain, creases running round the stock, brown rub-through on the edges and where
    the cheek rests, a polished sheen in patches."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    gs, _, _ = cells(np.stack([z, y], -1) * 1.5, seed=seed); gt, _, _ = cells(np.stack([z + .37, x], -1) * 1.5, seed=seed + 7)
    wx = smoothstep(.3, .7, np.abs(ctx.N[..., 0])); d = gs * wx + gt * (1 - wx)
    pebble = smoothstep(.75, .25, d)
    mott = fbm(P * .04, 3, seed=seed + 1)
    alb = LEATHER * (.82 + .32 * mott)[..., None] * (1 + .07 * (pebble - .5))[..., None]
    smooth = .38 + .04 * pebble + .1 * (fbm(P * .02, 2, seed=seed + 2) - .5); h = .022 * pebble
    cr = ridged(np.stack([z * .07, y * .011, x * .011], -1), 3, seed=seed + 3)
    zone = .45 + .55 * np.maximum(smoothstep(-185, -165, z), smoothstep(-350, -372, z))
    crease = smoothstep(.86, .97, cr) * zone; h = h - .09 * crease; alb = alb * (1 - .35 * crease)[..., None]
    lip = smoothstep(.8, .86, cr) * smoothstep(.97, .9, cr) * zone; alb = mix(alb, LEATHER_RUB, .4 * lip)
    w = edge_wear(ctx, .01, .03, seed + 5); alb = mix(alb, LEATHER_BROWN * (.8 + .4 * mott)[..., None], .8 * w); smooth = mix(smooth, .5, w)
    cheek = _box(z, y, -340, -220, 55, 100, 18) * smoothstep(-.2, -.6, ctx.N[..., 0]) * smoothstep(.4, .75, fbm(P * .05, 3, seed=seed + 6))
    alb = mix(alb, LEATHER_RUB, .6 * cheek); smooth = smooth + .15 * cheek
    g = crevice(ctx); alb = mix(alb, GRIME * .6, .5 * g)
    return alb.astype(F32), np.clip(smooth, .05, .9).astype(F32), h.astype(F32)


def paint_leather(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = leather(ctx)
    if ctx.chart.name.startswith('sleeve.s'):
        face = smoothstep(.3, .55, np.abs(ctx.N[..., 0]))
        zz, yy = hand(z, y, 21, .5, .09)
        L = banshee_layers(zz, yy, coords=True); Ld = banshee_layers(zz - 1.4, yy - 1.8); Ll = banshee_layers(zz + 1.0, yy + 1.2)
        craze = smoothstep(.9, .975, ridged(P * np.array([.32, .32, .32], F32), 3, seed=311)) * 3.0          # paint crazed on flexing leather
        alb, smooth, h, cov = brushed(alb, smooth, h, L['bone'] + craze, L['along'], L['across'], GHOST, ctx, 312, sd_dark=Ld['bone'], sd_lit=Ll['bone'],
                                      dark=BONE_SHADE, lit=BONE_LIT, width=2.4, dry=1.0, mask=face, chip=.3, gloss=.5, thick=.04, wear_edges=1.2,
                                      age=YELLOW, dirt=BONE_DIRT)
        alb, smooth, h, _ = brushed(alb, smooth, h, L['red'] + craze * .5, yy, zz, RED, ctx, 313, sd_dark=Ld['red'], sd_lit=Ll['red'], dark=RED_DEEP,
                                    lit=RED_LIT, width=1.4, dry=.6, mask=face, chip=.2, gloss=.58, thick=.04)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


PAINTERS = dict(paint=paint_paint, paint_in=paint_paint_in, cavity=paint_cavity, steel=paint_steel, rail=paint_rail, drum=paint_drum,
                steel_dark=paint_steel_dark, steel_in=paint_steel_in, barrel=paint_barrel, muzzle=paint_muzzle, polymer=paint_polymer,
                tape=paint_tape, leather=paint_leather, tartan=paint_tartan, rubber=paint_rubber, red=paint_red, stud=paint_stud,
                pinsteel=paint_pinsteel, eyelet=paint_eyelet, lace=paint_lace, magsteel=paint_magsteel, follower=paint_follower,
                lips=paint_lips, brass=paint_brass, copper=paint_copper, carrier=paint_carrier, carrier_dark=paint_carrier_dark)


def paint(ctx):
    # convexity is noisy texel to texel; a light blur turns edge wear into lines instead of salt
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


def design_preview(path):
    """The banshee drawn flat over the sleeve flank's outline (z, y), to check the drawing before a bake."""
    from PIL import Image, ImageDraw
    zs = np.arange(-450.0, -120.0, .5); ys = np.arange(-90.0, 110.0, .5); Z, Y = np.meshgrid(zs, ys[::-1])
    L = banshee_layers(Z, Y); img = np.zeros(Z.shape + (3,), F32) + .08
    bot, top, _ = M.stock_section(Z, 1.7); inside = (Y > bot) & (Y < top) & (Z < -158) & (Z > -378); img[inside] = .16
    img[L['bone'] < 0] = (.9, .88, .8); img[L['red'] < 0] = (.8, .1, .1)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((Z.shape[1] * 2, Z.shape[0] * 2), Image.LANCZOS)
    dr = ImageDraw.Draw(im)
    for zz in np.arange(-180.0, -357.0, -35.2):     # rivet row for reference
        b_, _, _ = M.stock_section(np.array(zz), 1.7); px = (zz + 450) * 4; py = (110 - (float(b_) + 13)) * 4; dr.ellipse([px - 7, py - 7, px + 7, py + 7], outline=(150, 150, 160))
    im.save(path)
