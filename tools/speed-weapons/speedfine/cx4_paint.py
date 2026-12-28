"""HOWL paint for the CX4: a werewolf's carbine. Every finish and motif is a procedure of the texel's model position
(mm), normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

Finishes: midnight slate-blue polymer, through-coloured (it never chips to another colour: it wears by whitening
where it is scuffed and stressed, polishing darker with hand oil where it is held, and filling its scratches with
grime); a moulded stipple on the grip; the receiver tube in black anodised aluminium worn bright on its edges;
tarnished sterling silver on every touch point (charging knob, trigger, safety, magazine base, the silver-tipped round)
and on a row of pyramid studs along each flank of the comb; a strip of red wool wound round the stock's lower bar;
a blued steel magazine; black oxide rails, parkerised sights.
Motif: a big hand-painted full moon on each flank of the butt with a black wolf sitting on a crag in front of it,
howling at the muzzle; four claw gashes raked down across each flank of the receiver tube and forend (stress-white
torn polymer, bright aluminium through the anodising); muddy paw prints walking up the comb.

Matte finishes are dielectric (fine/PROCEDURE.md); the metals are silver, the magazine, bright steel parts, the round
and the lips.
"""
import numpy as np
from fine.noise import fbm, value, ridged, cells, smoothstep, mix, srgb, warp
from . import cx4_model as M
from .mk18_paint import (F32, frac, sd_circle, sd_box, sd_polyline, sd_polygon, hand, edge_wear, crevice, scratches, up, aa, brushed,
                         enamel, parkerised, bright_metal, paint_cavity, paint_brass, paint_carrier, paint_carrier_dark,
                         paint_lips, paint_steel_in, paint_rubber, GRIME, SOOT, STEEL, STEEL_DARK, NICKEL)

# ------------------------------------------------------------------------------------------- palette (linear)
SLATE = srgb('#2a3140'); SLATE_LIT = srgb('#56617a'); SLATE_OIL = srgb('#151820'); SLATE_IN = srgb('#0f1116'); DUST = srgb('#6f6c66')
STRESS = srgb('#a9b0bd'); STRESS_DIM = srgb('#7a8294')
MOON = srgb('#ddd5bd'); MOON_SHADE = srgb('#9d9682'); MOON_LIT = srgb('#f3eee0'); MOON_DIRT = srgb('#6b6452'); GLOW = srgb('#7d879c')
NIGHT = srgb('#101218')
WOLF = srgb('#08090b'); WOLF_RIM = srgb('#33405c'); EYE = srgb('#d9930f'); EYE_LIT = srgb('#ffd56a')
ANOD = srgb('#121316'); ALU_BARE = srgb('#9a9da3')
SILVER = np.array([.84, .83, .80], F32); TARNISH = srgb('#2b241c')
WOOL = srgb('#5c0b10'); WOOL_DEEP = srgb('#2a0407'); WOOL_LIT = srgb('#86201d'); MUD = srgb('#4b3b29'); MUD_DRY = srgb('#7a6a55')
BLUED = np.array([.13, .15, .21], F32)

METAL = {'steel', 'steel_in', 'carrier', 'carrier_dark', 'lips', 'brass', 'silver', 'mag'}


def metallic(chart): return 1.0 if chart.material in METAL else 0.0


def _box(z, y, z0, z1, y0, y1, soft):
    return smoothstep(z0 - soft, z0 + soft, z) * smoothstep(z1 + soft, z1 - soft, z) * smoothstep(y0 - soft, y0 + soft, y) * smoothstep(y1 + soft, y1 - soft, y)


# ------------------------------------------------------------------------------------------- where hands work the gun
def handled(P):
    """0..1: the grip, the left flank round the charging slot, the magazine well's mouth, the forend's underside and
    lower flanks where the support hand holds, the comb's nose under the cheek."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    m = _box(z, y, -70, 70, -160, 16, 10) * .85
    m = np.maximum(m, _box(z, y, M.SLOT['z'][0] - 20, M.SLOT['z'][1] + 25, M.SLOT['y'][0] - 16, M.SLOT['y'][1] + 12, 10) * smoothstep(0, -10, x))
    m = np.maximum(m, _box(z, y, 300, 440, -10, 30, 14) * .8)
    m = np.maximum(m, _box(z, y, -170, -60, 66, 100, 10) * .55)
    return m


# ------------------------------------------------------------------------------------------- slate polymer
def slate_polymer(ctx, seed=1, tone=SLATE, lit=SLATE_LIT, oil=SLATE_OIL, stipple=0.0, hands=None, scuff=1.0, dust=1.0):
    """Through-coloured polymer: mottled, a fine moulded bead texture, satin; stress-whitened scuffs in streaks along
    the gun, hairline scratches pale, deeper gouges filled with grime; edges rubbed smooth and darker, the sharpest
    corners scuffed pale; hand oil darkens and polishes it where it is held; grime in hollows; dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    m = fbm(P * .045, 4, seed=seed); n = value(P * 3.3, seed + 1); big = fbm(P * .012, 2, seed=seed + 2); fleck = value(P * 7.0, seed + 19)
    alb = tone * (.86 + .3 * (m - .5) + .1 * (n - .5) + .2 * (big - .5) + .07 * (fleck - .5) + .14)[..., None]
    smooth = .3 + .04 * (m - .5) + .03 * (n - .5); h = .004 * (n - .5)
    u = up(ctx); alb = mix(alb, tone * np.array([1.12, 1.12, 1.1], F32), .35 * u * (.6 + .4 * big))
    alb = mix(alb, tone * np.array([.84, .84, .86], F32), .25 * smoothstep(.2, .8, -ctx.N[..., 1]))
    bead, _, _ = cells(P * 2.2, seed=seed + 3); h = h + .004 * smoothstep(.5, .1, bead)
    if stipple:
        d, _, _ = cells(np.stack([z * 1.05 + x * .6, y * 1.05 - x * .45, x * .3], -1), seed=seed + 4)
        bump = smoothstep(.55, .12, d); h = h + stipple * bump; alb = alb * (1 + .1 * bump)[..., None]; smooth = smooth - .07 * bump
    st = fbm(np.stack([z * .03, y * .5, x * .5], -1), 4, seed=seed + 5) + .1 * (big - .5)
    sc = smoothstep(.7, .8, st) * scuff * (.2 + .8 * smoothstep(.2, .7, np.abs(ctx.N[..., 0]) + .4 * smoothstep(-.3, -.8, ctx.N[..., 1])))
    alb = mix(alb, lit * (.92 + .16 * n)[..., None], .3 * sc); smooth = smooth - .06 * sc; h = h - .004 * sc
    s = scratches(P, .35, seed + 6, px=px); alb = mix(alb, lit * 1.1, .3 * s); h = h - .006 * s; smooth = smooth - .04 * s
    g2 = scratches(P * np.array([.8, .8, .8], F32), .22, seed + 7, scale=.35, px=px)
    alb = mix(alb, lit * 1.1, .3 * g2); alb = mix(alb, GRIME, .35 * smoothstep(.5, 1, g2)); h = h - .015 * g2
    w = np.clip(edge_wear(ctx, .012, .05, seed + 8) + edge_wear(ctx, .04, .1, seed + 9, .3, (.5, .66)) * .6, 0, 1)
    alb = mix(alb, oil * (1.1 + .2 * n)[..., None], .4 * w); smooth = mix(smooth, .52, w)
    wp = edge_wear(ctx, .035, .08, seed + 18); alb = mix(alb, lit * (.95 + .1 * n)[..., None], .4 * np.clip(wp, 0, 1))
    if hands is not None:
        o = hands * (.55 + .6 * fbm(warp(P * .1, 1.2, 1.0, seed=seed + 10, octaves=2), 3, seed=seed + 11))
        o = np.clip(o, 0, 1); alb = mix(alb, oil * (.9 + .2 * m)[..., None], .55 * o); smooth = smooth + .2 * o
        alb = mix(alb, alb * .8, .35 * smoothstep(.15, .35, o) * smoothstep(.55, .35, o))
    patch = smoothstep(.6, .75, fbm(P * .03, 3, seed=seed + 13)) * smoothstep(.2, .6, np.abs(ctx.N[..., 0]))
    ms = scratches(P * 1.6, .9, seed + 14, px=px * 1.6) * patch; alb = mix(alb, lit * 1.05, .35 * ms); smooth = smooth - .05 * ms
    side_f = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
    streak = smoothstep(.55, .8, fbm(np.stack([z * .11, y * .015, x * .1], -1), 3, seed=seed + 15)) * smoothstep(.35, .7, fbm(P * .02, 2, seed=seed + 16))
    alb = mix(alb, GRIME * 1.1, .22 * streak * side_f)
    low = smoothstep(.15, .6, -ctx.N[..., 1]) + .5 * side_f * smoothstep(.55, .85, fbm(np.stack([z * .06, y * .12], -1), 3, seed=seed + 17)) * smoothstep(.0, -.2, ctx.N[..., 1])
    alb = mix(alb, GRIME, .3 * np.clip(low, 0, 1))
    g = crevice(ctx); alb = mix(alb, GRIME * .8, .6 * g); smooth = smooth - .12 * g
    d = u * smoothstep(.55, .85, fbm(P * .09, 3, seed=seed + 12)) * .13 * dust; alb = mix(alb, DUST, d); smooth = smooth - .12 * d
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


# ------------------------------------------------------------------------------------------- the moon and the wolf
# design space (u, v) before scaling: the wolf sits on a crag at v = 0 facing +u (the muzzle), head thrown back, the
# muzzle 54 degrees up, the short lower jaw dropped (the howl), one ear laid back, three shaggy tufts on the throat and
# three on the nape, a bushy tail lying along the crag. The moon is big enough that the whole sitting wolf is
# silhouetted on it (only the paws and the tail reach past its rim): that is what makes it read from a distance.
WOLF_PTS = [(32, 0), (32.6, 2.2), (29.2, 4.2), (27.4, 7), (26.6, 16), (26.8, 26), (28.6, 33), (31.2, 39.5), (32.8, 46.5), (33.0, 54.0), (35.4, 57.6),
            (33.2, 66.0), (36.4, 68.4), (32.6, 77.4), (35.8, 79.2), (31.6, 86.6), (31.8, 90.6), (36.8, 99.4), (36.6, 100.6), (29.4, 94.0),
            (36.0, 105.8), (35.4, 107.6), (33.6, 108.8), (32.4, 108.4), (21.0, 94.8), (18.6, 97.0), (15.8, 97.6), (15.0, 97.2), (7.8, 103.6), (10.0, 94.0),
            (7.6, 91.4), (2.4, 89.2), (5.6, 86.0), (-1.0, 80.4), (2.6, 77.6), (-5.6, 69.6), (-3.4, 66.8), (-9, 58), (-15, 49.5),
            (-21, 41.5), (-25.6, 34), (-29.4, 26), (-31.2, 18), (-30.8, 11), (-35.6, 10.6), (-41.6, 9.6), (-47.2, 7.6), (-51.6, 5.2), (-54.2, 6.0),
            (-57.0, 3.4), (-55.0, 1.6), (-51.4, .5), (-45, 0), (10.5, 0), (10.8, 2.3), (8, 4.2), (12, 9), (16, 15), (19.6, 21.5), (21.0, 14), (21.5, 6),
            (22.5, 2.8), (24, 0)]
CRAG = [(-52, -3.0), (-46, -1.0), (-38, .6), (-28, -.8), (-16, .9), (-4, -.5), (7, .7), (19, -.4), (30, .6), (37, -1.6), (43, -4.4), (48, -8.6),
        (52, -14), (54, -34), (-54, -34)]
EYE_UV, EYE_R = (21.6, 92.0), 1.5
MOON_UV, MOON_R = (12.0, 60.0), 58.0
CRATERS = [((-28, 96), 5.0), ((54, 86), 4.0), ((-36, 36), 3.4), ((52, 40), 3.0), ((-8, 110), 2.8), ((62, 62), 2.4), ((-22, 70), 2.2)]
MARIA = [((-18, 90), 20.0, 13.0, .4), ((50, 68), 11.0, 18.0, .2), ((-32, 52), 12.0, 9.0, -.3), ((24, 112), 10.0, 4.5, .1), ((44, 100), 7.0, 5.0, .6)]
STOCK_FRAME = dict(c=(-406.6, -26.5), s=.72)      # model (z, y) of the design origin; scale mm per design unit


def _frame(z, y):
    c, s = STOCK_FRAME['c'], STOCK_FRAME['s']; return (z - c[0]) / s, (y - c[1]) / s


def moon_layers(z, y):
    """Signed distances (model mm) for the butt motif: moon (with shade / lit offsets), maria (darker seas), craters,
    wolf, crag, eye; and v (design height) for the crag's dry-brushed fade."""
    s = STOCK_FRAME['s']; u, v = _frame(z, y)
    out = {'v': v}
    out['moon'] = sd_circle(u, v, MOON_UV[0], MOON_UV[1], MOON_R) * s
    out['moon_dark'] = sd_circle(u, v, MOON_UV[0] + 6.0, MOON_UV[1] + 6.0, MOON_R) * s     # shade crescent: away from the light (upper front)
    out['moon_lit'] = sd_circle(u, v, MOON_UV[0] - 4.5, MOON_UV[1] - 4.5, MOON_R) * s
    mar = np.full(u.shape, 1e9, F32)
    for (cu, cv), a, b, rot in MARIA:
        ca, sa = np.cos(rot), np.sin(rot); du, dv = u - cu, v - cv; p = (du * ca + dv * sa) / a; q = (-du * sa + dv * ca) / b
        mar = np.minimum(mar, (np.hypot(p, q) - 1.0) * min(a, b))
    out['maria'] = mar * s
    cr = np.full(u.shape, 1e9, F32); lip = np.full(u.shape, 1e9, F32)
    for (cu, cv), rr in CRATERS:
        cr = np.minimum(cr, np.hypot(u - cu, v - cv) - rr)
        lip = np.minimum(lip, np.hypot(u - cu + .45 * rr, v - cv + .45 * rr) - rr)    # the crater's floor seen from the light: its lit far wall
    out['crater'] = cr * s; out['crater_lit'] = np.maximum(cr, -lip) * s
    out['wolf'] = sd_polygon(u, v, WOLF_PTS) * s
    out['crag'] = sd_polygon(u, v, CRAG) * s
    out['rim'] = np.minimum(sd_polygon(u + 1.1, v - 1.4, WOLF_PTS), sd_polygon(u + 1.1, v - 1.4, CRAG)) * s   # silhouette moved down-back: its top-front edge
    out['eye'] = sd_circle(u, v, EYE_UV[0], EYE_UV[1], EYE_R) * s
    out['glint'] = sd_circle(u, v, EYE_UV[0] + .45, EYE_UV[1] + .45, .5) * s
    return out


def paint_moon(alb, smooth, h, ctx, mask, seed=500):
    """The hand-painted moon on the butt: a soft cold moonglow on the slate round it; the disc in cream enamel laid in
    straight diagonal strokes, with a sign-painter's shade crescent on the lower rear and a paler lit edge on the upper
    front, grey seas and soft craters; then the wolf and its crag laid in thick, flat, gloss-poor black (no streaks:
    thin black over cream reads as grey bars), the crag's foot dry-brushed away into the slate, a cold moonlit edge
    along the silhouette's top where it stands against the slate, and an amber eye."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]
    zz, yy = hand(z, y, seed, .35, .06)
    L = moon_layers(zz, yy)
    out = np.maximum(L['moon'], 0)
    glow = (np.exp(-(out / 7.0) ** 2) * .30 + np.exp(-(out / 20.0) ** 2) * .16) * smoothstep(-.5, 1.0, L['moon'])
    glow = glow * mask * (.75 + .5 * fbm(np.stack([zz * .07, yy * .07], -1), 3, seed=seed + 8))
    alb = mix(alb, GLOW, np.clip(glow, 0, 1)); smooth = smooth + .04 * glow
    a = np.deg2rad(28.0); along = zz * np.cos(a) + yy * np.sin(a); across = -zz * np.sin(a) + yy * np.cos(a)
    alb, smooth, h, cov = brushed(alb, smooth, h, L['moon'], along, across, MOON, ctx, seed + 1, sd_dark=L['moon_dark'], sd_lit=L['moon_lit'],
                                  dark=MOON_SHADE * 1.05, lit=MOON_LIT, width=4.2, dry=.5, mask=mask, chip=.16, gloss=.3, thick=.05, wear_edges=1.0,
                                  age=np.array([1.0, .97, .9], F32), dirt=MOON_DIRT)
    inside = cov * smoothstep(-1.0, -3.0, L['moon'])
    sea = smoothstep(1.5, -2.5, L['maria'] + (fbm(np.stack([zz * .12, yy * .12], -1), 3, seed=seed + 2) - .5) * 4.0) * inside
    alb = mix(alb, MOON_SHADE * (.9 + .2 * value(np.stack([zz * .5, yy * .5], -1), seed + 3))[..., None], .52 * sea)
    crat = smoothstep(.6, -.6, L['crater']) * inside; clit = smoothstep(.4, -.4, L['crater_lit']) * inside
    alb = mix(alb, MOON_SHADE * .85, .4 * crat); alb = mix(alb, MOON_LIT, .35 * clit); h = h - .01 * crat
    # the wolf and the crag: one flat black mass, the crag fading out in dry horizontal strokes below its top
    rag = (value(np.stack([zz * .9, yy * .9], -1), seed + 11) - .5) * .35
    dry = (L['v'] + 26.0) / 22.0 + (value(np.stack([zz * .05, yy * .7], -1), seed + 12) - .5) * .9 + (value(np.stack([zz * .3, yy * 2.2], -1), seed + 13) - .5) * .5
    crag = aa(L['crag'] + rag, ctx) * np.clip(dry, 0, 1)
    blk = np.maximum(aa(L['wolf'] + rag, ctx), crag) * mask
    col = WOLF * (.85 + .12 * value(np.stack([zz * .35, yy * .35], -1), seed + 14))[..., None]
    alb, smooth, h, _ = enamel(alb, smooth, h, blk, col, ctx, seed + 4, streak=0.0, chip=.06, gloss=.12, thick=.05, wear_edges=.8,
                               under=MOON * .6, dirt=GRIME, age=np.ones(3, F32))
    rim = blk * smoothstep(-.2, .6, L['rim']) * smoothstep(-.5, 1.5, L['moon'])          # only where it stands on the slate, not on the moon
    alb = mix(alb, WOLF_RIM, .7 * rim)
    alb, smooth, h, _ = brushed(alb, smooth, h, L['eye'], zz, yy, EYE, ctx, seed + 5, width=.8, dry=.2, mask=mask, chip=.0, gloss=.7, thick=.05)
    alb = mix(alb, EYE_LIT, .85 * aa(L['glint'], ctx) * mask)
    return alb, smooth, h


# ------------------------------------------------------------------------------------------- claw gashes
def _claws(side):
    """Four gashes raked down and back across the flank: (polyline (z, y), max half width, unit normal pointing up)."""
    out = []
    zc, yc = (318.0, 50.0) if side > 0 else (296.0, 50.0)
    d = np.array([-.6, -.8]); d = d / np.linalg.norm(d); n = np.array([-d[1], d[0]])
    if n[1] < 0: n = -n
    for k, (L, w, lead) in enumerate(((84.0, 3.0, -7.0), (114.0, 4.0, 5.0), (110.0, 3.9, 3.0), (76.0, 2.8, -9.0))):
        c = np.array([zc, yc]) + np.array([d[1], -d[0]]) * (k - 1.5) * 15.5 + d * lead
        pts = [c + d * (t - .5) * L + np.array([d[1], -d[0]]) * 5.0 * np.sin(np.pi * t) for t in np.linspace(0, 1, 11)]
        out.append((np.array(pts, F32), w, n))
    return out


def claw_layers(z, y, side):
    """sd: gash interior (negative inside), core: distance to the gash's centre line relative to its width, grain:
    distance along it, off: signed offset across it relative to its width, + toward the upper wall (the gashes run
    down and back, so the upper wall is on the right of the direction of travel)."""
    sd = np.full(z.shape, 1e9, F32); core = np.full(z.shape, 1e9, F32); grain = np.zeros(z.shape, F32); off = np.zeros(z.shape, F32)
    for pts, w, _ in _claws(side):
        dist, along, total, sgn = sd_polyline(z, y, pts, signed=True)
        t = np.clip(along / total, 0, 1); hw = w * np.sin(np.pi * np.clip(t * .92 + .04, 0, 1)) ** .6 * (1 - .35 * t)
        s_ = dist - hw; m = s_ < sd; sd = np.where(m, s_, sd); core = np.where(m, dist / np.maximum(hw, .2), core); grain = np.where(m, along, grain)
        off = np.where(m, -sgn * dist / np.maximum(hw, .2), off)
    return sd, core, grain, off


def paint_claws(alb, smooth, h, ctx, metal_under=False, seed=560):
    """Gashes torn into the flank, lit from above: the upper wall of each cut is in shadow, the lower wall catches the
    light; a raised burr along the upper lip catches a thin highlight, the lower lip a thin shadow. On polymer the
    torn material is stress-whitened and fibrous with grime packed into the bottom of the cut; on the anodised tube the
    cut is bright aluminium with tool striations along it."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; side = np.where(x >= 0, 1, -1)
    mask = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
    zz, yy = hand(z, y, seed, .5, .12)
    R = claw_layers(zz, yy, 1); Lf = claw_layers(zz, yy, -1)
    sd, core, along, off = (np.where(side > 0, r, l) for r, l in zip(R, Lf))
    tear = (fbm(np.stack([along * .25, along * .02 + 3.1], -1), 3, seed=seed + 1) - .5) * 1.1
    cut = aa(sd + tear, ctx) * mask
    lip = smoothstep(1.8, .2, sd + tear) * (1 - cut) * mask
    fib = value(np.stack([along * .15, core * 6.0], -1), seed + 2)
    wall_up = smoothstep(-.1, .7, off) * cut; wall_lo = smoothstep(.1, -.7, off) * cut
    if metal_under:
        stri = value(np.stack([along * .05, core * 9.0], -1), seed + 4)
        alb = mix(alb, ALU_BARE * (.72 + .3 * fib + .12 * stri)[..., None], cut); smooth = mix(smooth, .6, cut)
        alb = mix(alb, ALU_BARE * .3, .75 * wall_up); alb = mix(alb, ALU_BARE * 1.15, .35 * wall_lo)
        alb = mix(alb, ANOD * .55, .5 * lip * (off < 0))
        alb = mix(alb, ALU_BARE * .55, .45 * lip * (off > 0) * smoothstep(1.4, .4, sd + tear))
    else:
        torn = mix(STRESS, STRESS_DIM, .7 * fib) * (.82 + .2 * fib)[..., None]
        alb = mix(alb, torn, .85 * cut); smooth = mix(smooth, .14, cut)
        alb = mix(alb, SLATE_IN * 1.6, .8 * wall_up); alb = mix(alb, STRESS * 1.08, .3 * wall_lo)
        up_lip = lip * (off > 0) * smoothstep(1.4, .3, sd + tear); lo_lip = lip * (off < 0)
        alb = mix(alb, mix(SLATE_LIT, STRESS_DIM, .5), .55 * up_lip)          # the burr: polymer pushed up and whitened, catching the light
        alb = mix(alb, SLATE_OIL, .45 * lo_lip)
    deep = smoothstep(.5, .0, core) * cut
    alb = mix(alb, GRIME * .7, .5 * deep * smoothstep(.35, .7, fbm(P * .2, 3, seed=seed + 3)))
    h = h - .35 * cut * (1 - .6 * np.clip(core, 0, 1)) + .08 * lip
    return alb, smooth, h


# ------------------------------------------------------------------------------------------- moon phases on the comb
PHASES = [(-142.0, .62), (-186.0, .02), (-230.0, -.55), (-274.0, -1.02)]     # (z centre, terminator k): crescent, half, gibbous, full
PHASE_R = 7.8


def phase_layers(z, x):
    """The moon's phases down the comb's top, waxing toward the butt (where the full moon is): each a disc of dull
    dark enamel (the moon's night side, so every one reads as a disc, never as a letter), its lit part in cream."""
    disc = np.full(z.shape, 1e9, F32); lit = np.full(z.shape, 1e9, F32)
    for zc, k in PHASES:
        dz, dx = z - zc, x; d = np.hypot(dz, dx) - PHASE_R
        f = dz - k * np.sqrt(np.clip(PHASE_R ** 2 - dx ** 2, 0, None))       # lit toward the muzzle; the terminator is half an ellipse
        disc = np.minimum(disc, d); lit = np.minimum(lit, np.maximum(d, -f))
    return disc, lit


def paint_phases(alb, smooth, h, ctx, seed=590):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    top = smoothstep(.6, .85, ctx.N[..., 1]) * smoothstep(-10.0, -4.0, y - M.comb_y(z))    # the comb's top only (not the lower bar)
    zz, xx = hand(z, x, seed, .2, .05)
    disc, lit = phase_layers(zz, xx)
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(disc, ctx) * top, NIGHT, ctx, seed + 1, streak=.5, chip=.18, gloss=.3, thick=.04, wear_edges=.8,
                               dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, MOON_SHADE * .55, .5 * aa(np.abs(disc + .4) - .4, ctx) * top)       # a faint earthshine rim: every phase reads as a whole disc
    a = np.deg2rad(20.0); along = zz * np.cos(a) + xx * np.sin(a); across = -zz * np.sin(a) + xx * np.cos(a)
    alb, smooth, h, _ = brushed(alb, smooth, h, lit, along, across, MOON, ctx, seed + 2, width=2.2, dry=.4, mask=top, chip=.2, gloss=.3, thick=.045,
                                wear_edges=1.0, age=np.array([1.0, .97, .9], F32), dirt=MOON_DIRT)
    return alb, smooth, h


# ------------------------------------------------------------------------------------------- the treeline in the forend panels
SKY_TOP = srgb('#141924'); SKY_LOW = srgb('#7b88a2')


def _pines():
    """A ragged treeline of pines along each recessed forend panel: (polygon (z, y)) per tree, heights 5.5 to 14 mm,
    irregular spacing, a few leaning, the tallest near the middle of the run so the line rises and falls like a ridge."""
    rng = np.random.default_rng(17); out = []; z = M.PANEL['z'][0] + 4.0; y0 = M.PANEL['y'][0] + 1.6
    while z < M.PANEL['z'][1] - 4.0:
        t = (z - M.PANEL['z'][0]) / (M.PANEL['z'][1] - M.PANEL['z'][0])
        H = (7.5 + 4.0 * np.sin(np.pi * (t * .8 + .1)) ** 2) * rng.uniform(.85, 1.15); W = H * rng.uniform(.55, .7); lean = rng.uniform(-.06, .06) * H
        tiers = [(.1, .5), (.3, .4), (.5, .3), (.7, .19), (.86, .1)]
        L = [(z - W * .07, y0 - 1.0), (z - W * .07, y0 + .12 * H)]; R = [(z + W * .07, y0 + .12 * H), (z + W * .07, y0 - 1.0)]
        for k, (f, hw) in enumerate(tiers):
            j = rng.uniform(.8, 1.2)
            L += [(z - W * hw * j + lean * f, y0 + (f + rng.uniform(-.02, .02)) * H), (z - W * hw * .6 + lean * (f + .1), y0 + (f + .07) * H)]
            R = [(z + W * hw * .6 + lean * (f + .1), y0 + (f + .07) * H), (z + W * hw * j * rng.uniform(.85, 1.15) + lean * f, y0 + (f + rng.uniform(-.02, .02)) * H)] + R
        out.append(np.array(L + [(z + lean, y0 + H)] + R, F32))
        z += rng.uniform(2.2, 3.8)
    return out


PINES = _pines()


def paint_treeline(alb, smooth, h, ctx, seed=620):
    """A moonlit pine ridge hand-painted into the recessed forend panel: a cold sky darkening upward from a pale
    horizon, laid in long horizontal strokes, then the trees in flat black over it (no thinning), on a black ground
    band; inset 2 mm from the panel's edge so a slate margin frames it."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]
    zz, yy = hand(z, y, seed, .25, .05)
    cz, cy = (M.PANEL['z'][0] + M.PANEL['z'][1]) / 2, (M.PANEL['y'][0] + M.PANEL['y'][1]) / 2
    hw, hh = (M.PANEL['z'][1] - M.PANEL['z'][0]) / 2, (M.PANEL['y'][1] - M.PANEL['y'][0]) / 2
    frame = sd_box(zz, yy, cz, cy, hw - 2.0, hh - 2.0, 6.0)
    mask = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
    t = smoothstep(M.PANEL['y'][1] - 7.0, M.PANEL['y'][1] - 1.5, yy)
    sky = mix(SKY_LOW, SKY_TOP, t ** .8)
    sky = mix(sky, SKY_LOW * 1.12, .25 * smoothstep(.55, .8, fbm(np.stack([zz * .02, yy * .25], -1), 3, seed=seed + 1)) * (1 - t))
    alb, smooth, h, _ = brushed(alb, smooth, h, frame, zz, yy, sky, ctx, seed + 2, width=2.4, dry=.45, mask=mask, chip=.14, gloss=.3, thick=.04,
                                wear_edges=1.0, age=np.ones(3, F32), dirt=GRIME)
    tree = np.full(z.shape, 1e9, F32)
    for poly in PINES:
        if poly[:, 0].max() < float(zz.min()) - 1 or poly[:, 0].min() > float(zz.max()) + 1: continue
        tree = np.minimum(tree, sd_polygon(zz, yy, poly))
    ground = yy - (M.PANEL['y'][0] + 4.6 + 1.0 * np.sin(zz * .045) + .5 * np.sin(zz * .17 + 1.0))
    blk = aa(np.maximum(np.minimum(tree, ground) + (value(np.stack([zz * .9, yy * .9], -1), seed + 3) - .5) * .25, frame), ctx) * mask
    alb, smooth, h, _ = enamel(alb, smooth, h, blk, WOLF * .95, ctx, seed + 4, streak=0.0, chip=.06, gloss=.12, thick=.04, wear_edges=.8,
                               under=SKY_LOW, dirt=GRIME, age=np.ones(3, F32))
    return alb, smooth, h


# ------------------------------------------------------------------------------------------- polymer painters
STOCK_MOTIF = ('stock.c0', 'stock.c1', 'stock.rim')


def paint_poly(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = slate_polymer(ctx, seed=11, hands=handled(P), stipple=.012 if name.startswith('house') else 0.0)
    # carbon blown out of the port and back along the right flank; soot round the barrel on the nose
    port = smoothstep(4, 18, x) * np.exp(-((z - (M.PORT['z'][0] - 6)) / 26) ** 2) * np.exp(-((y - (M.PORT['y'][1] + 2)) / 12) ** 2)
    carbon = np.clip(port * 1.4, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=31)); alb = mix(alb, SOOT, .45 * carbon); smooth = smooth - .15 * carbon
    r = np.hypot(x, y - M.BORE_Y)
    face = smoothstep(M.UP_Z[1] - 2, M.UP_Z[1] + 6, z) * smoothstep(.4, .9, ctx.N[..., 2]) * smoothstep(30, 12, r) * smoothstep(.3, .7, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .6 * face)
    if name.startswith('up.f1.p1') or name.startswith('up.f5.p0'):     # the recessed forend panels: dirt packed in, then the treeline
        alb = mix(alb, GRIME * 1.2, .3 * smoothstep(.35, .75, fbm(P * .08, 3, seed=35)) + .12)
        alb, smooth, h = paint_treeline(alb, smooth, h, ctx)
    if name.startswith(('up.', 'nose', 'deflector')):
        alb, smooth, h = paint_claws(alb, smooth, h, ctx)
    if name.startswith(STOCK_MOTIF):
        alb, smooth, h = paint_moon(alb, smooth, h, ctx, smoothstep(.45, .75, np.abs(ctx.N[..., 0])), seed=500)
        alb, smooth, h = paint_phases(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_poly_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=5); a = SLATE_IN * (.8 + .4 * m)[..., None]
    g = crevice(ctx); a = mix(a, SOOT, .5 * g)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .2, F32), height=np.zeros(m.shape, F32))


def paint_grip(ctx):
    """The grip: slate polymer with a deep moulded stipple, black with hand oil and grime on the front strap's finger
    ridges and the back strap, polished on the high points."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = slate_polymer(ctx, seed=41, hands=np.clip(.55 + .45 * smoothstep(-20, -60, y), 0, 1), scuff=.6, dust=.3)
    d, _, _ = cells(np.stack([z * .55 + x * .3, y * .55, x * .4], -1), seed=44)
    bump = smoothstep(.5, .15, d) * smoothstep(0, -12, y) * smoothstep(M.GRIP_Y[1] + 4, M.GRIP_Y[1] + 12, y)
    h = h + .08 * bump; alb = mix(alb, alb * 1.25, .5 * bump * smoothstep(.003, .02, ctx.cvx)); smooth = smooth - .05 * bump
    zc = (M.grip_back(y) + M.grip_front(y)) / 2
    front = smoothstep(0, 6, z - zc); back = smoothstep(0, 6, zc - z)
    worn = smoothstep(.003, .02, ctx.cvx) * (.5 + .5 * np.maximum(front, back))
    alb = mix(alb, SLATE_OIL * 1.2, .4 * worn); smooth = smooth + .15 * worn
    base = smoothstep(M.GRIP_Y[1] + 8, M.GRIP_Y[1] + 1, y); alb = mix(alb, GRIME, .35 * base * smoothstep(.4, .7, fbm(P * .1, 3, seed=43)))
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_follower(ctx):
    a, s, h = slate_polymer(ctx, seed=71, tone=SLATE * .7, scuff=.2, dust=0.0); return dict(albedo=a, smooth=s, height=h * .001)


# ------------------------------------------------------------------------------------------- the receiver tube
def paint_alu(ctx):
    """Black anodised aluminium: a fine satin, worn through to bright metal on its edges and where the support hand
    and the charging hand rub, a little dust on top; claw gashes cut bright through it."""
    P = ctx.P; grain = value(P * 4.0, 301); m = fbm(P * .05, 3, seed=302)
    a = ANOD * (.85 + .3 * m + .1 * (grain - .5))[..., None]; s_ = .42 + .06 * (grain - .5); h = .003 * (grain - .5)
    w = np.clip(edge_wear(ctx, .015, .05, 303) + .5 * edge_wear(ctx, .05, .12, 304, .3, (.5, .66)), 0, 1)
    a = mix(a, ALU_BARE * .7, .55 * w); s_ = mix(s_, .58, w)
    sc = scratches(P, .45, 305, px=max(ctx.mm_per_texel)); a = mix(a, ALU_BARE * .55, .35 * sc)
    rub = handled(P) * smoothstep(.4, .75, fbm(P * .08, 3, seed=306)); a = mix(a, ALU_BARE * .5, .25 * rub); s_ = s_ + .08 * rub
    a = mix(a, DUST * .5, .1 * up(ctx) * smoothstep(.55, .85, fbm(P * .09, 3, seed=307)))
    g = crevice(ctx); a = mix(a, SOOT, .5 * g); s_ = s_ - .1 * g
    a, s_, h = paint_claws(a, s_, h, ctx, metal_under=True, seed=560)
    return dict(albedo=a.astype(F32), smooth=np.clip(s_, .05, .8).astype(F32), height=(h * .001).astype(F32))


def paint_alu_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=311); a = ANOD * .6 * (.8 + .4 * m)[..., None]; a = mix(a, SOOT, .5 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .3, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- tarnished silver
def paint_silver(ctx):
    """Sterling silver, tarnished: bright and warm where fingers and kit polish it (every high point and edge),
    brown-black tarnish settled in every hollow and on the faces nobody touches."""
    P = ctx.P; px = max(ctx.mm_per_texel)
    alb, smooth, h = bright_metal(ctx, SILVER, 331, .7)
    tar = np.clip(smoothstep(.55, .25, ctx.ao) * .8 + smoothstep(.0, -.08, ctx.cvx) * .8 + .45 * smoothstep(.45, .75, fbm(P * .25, 3, seed=332)), 0, 1)
    pol = np.clip(edge_wear(ctx, .01, .04, 333) * 1.4, 0, 1)
    tar = tar * (1 - pol)
    alb = mix(alb, TARNISH * (.8 + .4 * fbm(P * .5, 2, seed=334))[..., None], .7 * tar); smooth = smooth - .3 * tar
    alb = mix(alb, SILVER * 1.05, .4 * pol); smooth = mix(smooth, .82, pol)
    sc = scratches(P, .8, 335, px=px); alb = mix(alb, SILVER * .7, .35 * sc); smooth = smooth - .1 * sc
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h)


# ------------------------------------------------------------------------------------------- red wool
def wool_coords(P):
    """(along the bar, around the wrap in mm, turn phase): the strip is wound with a 13 mm pitch, 70 degrees to the bar."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; yc = (M.bar_bot(z) + M.bar_top(z)) / 2
    ang = np.arctan2(x, y - yc); around = ang * 16.0
    return z, around, (z + ang / (2 * np.pi) * 13.0) / 13.0


def paint_wool(ctx):
    """A strip of red wool wound round the lower bar: knitted ribs (V stitches) running along the strip, each turn
    overlapping the last with a dark shadow line where it tucks under, felted and pilled with use, fuzz catching the
    light, oil, mud and grime soaked into the hand-worn underside, the tied ends bunched."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    along, around, ph = wool_coords(P)
    turn = frac(ph); tuck = smoothstep(.12, .0, turn) + smoothstep(.9, 1.0, turn) * .6
    # knit: columns of V stitches along the strip (across = position along the turn, the strip runs round the bar)
    s_dir = np.arctan2(13.0, 2 * np.pi * 16.0)
    cu = around * np.cos(s_dir) + along * np.sin(s_dir); cv = turn * 13.0
    col = frac(cv / 2.6); row = frac(cu / 2.2 + np.where(np.mod(np.floor(cv / 2.6), 2) == 0, 0, .5))
    v_st = np.abs(np.abs(col - .5) * 2 - row)
    stitch = smoothstep(.55, .15, v_st)
    hair = value(P * 3.0, 401); pill = smoothstep(.82, .95, value(P * .9, 402)); fz = fbm(P * .6, 3, seed=403)
    alb = WOOL * (.55 + .35 * stitch + .18 * (hair - .5) + .2 * (fz - .5))[..., None]
    alb = mix(alb, WOOL_LIT, .15 * smoothstep(.5, .9, fz) * up(ctx)); alb = mix(alb, WOOL_LIT * 1.15, .3 * pill)
    alb = mix(alb, WOOL_DEEP, .75 * np.clip(tuck, 0, 1))
    h = .25 * stitch + .15 * pill - .45 * np.clip(tuck, 0, 1) + .08 * (hair - .5)
    alb = mix(alb, alb.mean(-1, keepdims=True) * np.array([1.2, .8, .78], F32), .15)    # faded a little
    sf = fbm(P * np.array([.05, .05, .03], F32), 4, seed=404); stain = smoothstep(.55, .72, sf)
    alb = mix(alb, WOOL_DEEP * .7, .45 * stain)
    under = smoothstep(.2, .8, -ctx.N[..., 1]); alb = mix(alb, mix(MUD, GRIME, .5), .4 * under * smoothstep(.4, .7, fbm(P * .09, 3, seed=405)))
    g = crevice(ctx); alb = mix(alb, WOOL_DEEP * .5, .5 * g)
    if ctx.chart.name.startswith('wrap.cap'):
        alb = WOOL_DEEP * (.7 + .5 * hair)[..., None]; h = h * 0
    smooth = .1 + .04 * hair + .08 * stain
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .4).astype(F32), height=(h * .001).astype(F32))


# ------------------------------------------------------------------------------------------- blued steel magazine
def paint_mag(ctx):
    """Blued steel: deep blue-black, rubbed to bright steel on its edges and in long streaks where it slides in and
    out of the well; holding oil, a few rust freckles low down."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = bright_metal(ctx, BLUED, 341, .55)
    slide = smoothstep(.6, .82, fbm(np.stack([x * .5, y * .02, z * .5], -1), 4, seed=342)) * smoothstep(-40, 0, y)
    w = np.clip(edge_wear(ctx, .012, .045, 343) * 1.2 + .5 * slide, 0, 1)
    alb = mix(alb, STEEL * .8, .6 * w); smooth = mix(smooth, .6, w)
    sc = scratches(P, .5, 344, px=max(ctx.mm_per_texel)); alb = mix(alb, STEEL * .7, .3 * sc)
    rust = smoothstep(.78, .9, fbm(P * .35, 3, seed=345)) * smoothstep(-150, -230, y)
    alb = mix(alb, srgb('#4a2a17'), .6 * rust); smooth = smooth - .3 * rust
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h)


# ------------------------------------------------------------------------------------------- steel
def blackened_steel(ctx, seed, tone=STEEL, gloss=.55, oxide=.5):
    alb, smooth, h = bright_metal(ctx, tone, seed, gloss)
    P = ctx.P; ox = smoothstep(.45, .75, fbm(P * .16, 4, seed=seed + 2)) * oxide * .7 * (1 - edge_wear(ctx, .01, .03, seed + 3))
    alb = mix(alb, tone * .3, ox); smooth = smooth - .15 * ox
    sc = scratches(P, .6, seed + 4, px=max(ctx.mm_per_texel)); alb = mix(alb, tone * 1.15, .5 * sc)
    return alb, smooth, h


def paint_rail(ctx):
    P = ctx.P; grain = value(P * 4.0, 192); m = fbm(P * .06, 3, seed=193)
    a = srgb('#1d1e20') * (.82 + .3 * m + .12 * (grain - .5))[..., None]
    s_ = .28 + .06 * (grain - .5); h = .006 * (grain - .5)
    w = edge_wear(ctx, .03, .07, 194) * .8; a = mix(a, STEEL * .28, .5 * w); s_ = mix(s_, .36, .6 * w)
    top = smoothstep(.75, .95, ctx.N[..., 1]) * smoothstep(.4, .7, fbm(P * np.array([.12, .2, .035], F32), 3, seed=193))
    a = mix(a, STEEL * .3, .35 * top); s_ = mix(s_, .36, .4 * top)
    g = crevice(ctx); a = mix(a, srgb('#2a1d14'), .4 * g)
    return dict(albedo=a.astype(F32), smooth=np.clip(s_, .05, .38).astype(F32), height=(h * .001).astype(F32))


def paint_steel(ctx):
    a, s, h = blackened_steel(ctx, 191); return dict(albedo=a, smooth=s, height=h)


def paint_steel_dark(ctx):
    a, s, h = parkerised(ctx, tone=STEEL_DARK, seed=161); return dict(albedo=a, smooth=s, height=h * .001)


def paint_barrel(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, seed=171)
    heat = smoothstep(560, 590, z); tint = mix(np.array([.06, .06, .09], F32), np.array([.10, .07, .05], F32), smoothstep(575, 590, z))
    alb = mix(alb, tint, .45 * heat)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_muzzle(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, tone=srgb('#252526'), seed=181)
    r = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
    soot = np.clip(smoothstep(606, 620, z) * (.5 + .5 * smoothstep(11.0, 6.0, r)) * (.6 + .4 * fbm(P * .3, 3, seed=182)), 0, 1)
    alb = mix(alb, SOOT, .75 * soot); smooth = smooth - .15 * soot
    tip = smoothstep(612, 620, z) * edge_wear(ctx, .015, .05, 183); alb = mix(alb, STEEL * .6, tip); smooth = mix(smooth, .5, tip)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_carrier_fouled(ctx):
    a, s_, h = bright_metal(ctx, NICKEL * .55, 196, .45, fouling=.65); return dict(albedo=a, smooth=s_, height=h)


def paint_lips_dull(ctx):
    a, s_, h = bright_metal(ctx, STEEL * .5, 197, .42, fouling=.6); return dict(albedo=a, smooth=s_, height=h)


def paint_rubber_pad(ctx):
    r = paint_rubber(ctx); P = ctx.P
    mud = smoothstep(.55, .75, fbm(P * .08, 3, seed=351)) * smoothstep(-.2, -.8, ctx.N[..., 2])
    r['albedo'] = mix(r['albedo'], MUD, .35 * mud).astype(F32); return r


PAINTERS = dict(poly=paint_poly, poly_in=paint_poly_in, cavity=paint_cavity, grip=paint_grip, mag=paint_mag, follower=paint_follower,
                wool=paint_wool, rail=paint_rail, steel=paint_steel, steel_dark=paint_steel_dark, steel_in=paint_steel_in, barrel=paint_barrel,
                muzzle=paint_muzzle, silver=paint_silver, rubber=paint_rubber_pad, lips=paint_lips_dull, brass=paint_brass, carrier=paint_carrier_fouled,
                carrier_dark=paint_carrier_dark, alu=paint_alu, alu_in=paint_alu_in)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


def _stock_outline():
    """The stock plate's side outline (z, y), as cx4_model.stock() builds it."""
    combs = [(float(z), float(M.comb_y(z))) for z in np.linspace(-70.0, M.BUTT_Z + 24.0, 28)]
    bots = [(float(z), float(M.bar_bot(z))) for z in np.linspace(-410.0, -70.0, 16)]
    tops = [(float(z), float(M.bar_top(z))) for z in np.linspace(-70.0, -326.0, 12)]
    pts = ([(-40.0, 54.0), (-48.0, 57.0), (-55.0, M.NOSE_Y)] + combs + [(M.BUTT_Z, float(M.comb_y(M.BUTT_Z))), (M.BUTT_Z, M.TOE)] + bots
           + [(-36.0, float(M.bar_bot(-36.0))), (-36.0, float(M.bar_top(-36.0)))] + tops + [(-402.0, -50.0), (-300.0, -4.0), (-150.0, 17.0), (-40.0, 22.0)])
    rad = ([0, 4.0, 10.0] + [0] * len(combs) + [12.0, 12.0] + [0] * len(bots) + [11.0, 11.0] + [0] * len(tops) + [24.0, 150.0, 150.0, 0])
    return np.asarray(M.F(pts, rad), F32)


def design_preview(path, scale=4):
    """The butt motif over the stock's side outline (grey: the bevel band, where the motif fades), the claw layout and
    the comb-top phases, flat, at `scale` px per mm, for checking shapes before a bake."""
    from PIL import Image
    z0, z1, y0, y1 = -470.0, -300.0, -95.0, 80.0
    zs = np.arange(z0, z1, 1 / scale, dtype=F32); ys = np.arange(y1, y0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    out = sd_polygon(Z, Y, _stock_outline()); img = np.zeros(Z.shape + (3,), F32) + srgb('#1a1a1c')
    img[out < 0] = SLATE; img[(out < 0) & (out > -M.STOCK_B)] = SLATE * .7
    L = moon_layers(Z, Y); inside = (out < -M.STOCK_B * .6)
    o = np.maximum(L['moon'], 0); g = np.exp(-(o / 7.0) ** 2) * .3 + np.exp(-(o / 20.0) ** 2) * .16
    img = mix(img, GLOW, (g * (L['moon'] > 0) * inside)[..., None] * np.ones(3, F32))
    img = mix(img, MOON, 1.0 * ((L['moon'] < 0) & inside)); img = mix(img, MOON_SHADE, .42 * ((L['maria'] < 0) & (L['moon'] < 0) & inside))
    img = mix(img, MOON_SHADE * .85, .4 * ((L['crater'] < 0) & (L['moon'] < 0) & inside))
    fade = np.clip((L['v'] + 26.0) / 22.0, 0, 1)
    img = mix(img, WOLF, (((L['wolf'] < 0) * 1.0 + (L['crag'] < 0) * fade).clip(0, 1) * inside)[..., None] * np.ones(3, F32))
    img = mix(img, EYE, 1.0 * ((L['eye'] < 0) & inside))
    a = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    z0, z1, y0, y1 = 170.0, 470.0, 0.0, 100.0
    zs = np.arange(z0, z1, 1 / scale, dtype=F32); ys = np.arange(y1, y0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    sd, core, _, off = claw_layers(Z, Y, 1); img = np.zeros(Z.shape + (3,), F32) + SLATE
    pz, py = (M.PANEL['z'][0] + M.PANEL['z'][1]) / 2, (M.PANEL['y'][0] + M.PANEL['y'][1]) / 2
    fr = sd_box(Z, Y, pz, py, (M.PANEL['z'][1] - M.PANEL['z'][0]) / 2 - 2.0, (M.PANEL['y'][1] - M.PANEL['y'][0]) / 2 - 2.0, 6.0) < 0
    t = smoothstep(M.PANEL['y'][1] - 7.0, M.PANEL['y'][1] - 1.5, Y)[..., None]; img = np.where(fr[..., None], SKY_LOW * (1 - t ** .8) + SKY_TOP * t ** .8, img)
    tr = np.full(Z.shape, 1e9, F32)
    for poly in PINES: tr = np.minimum(tr, sd_polygon(Z, Y, poly))
    img[fr & ((tr < 0) | (Y < M.PANEL['y'][0] + 4.6 + 1.0 * np.sin(Z * .045) + .5 * np.sin(Z * .17 + 1.0)))] = WOLF
    img[(Y > M.TUBE_BOT + 6)] = ANOD; cut = sd < 0
    img = mix(img, STRESS, 1.0 * cut); img = mix(img, SLATE_IN * 1.6, .62 * (cut & (off > .1))); img = mix(img, GRIME * .7, .5 * (cut & (core < .3)))
    b = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    z0, z1, x0, x1 = -320.0, -100.0, -18.0, 18.0
    zs = np.arange(z0, z1, 1 / scale, dtype=F32); xs = np.arange(x1, x0, -1 / scale, dtype=F32); Z, X = np.meshgrid(zs, xs)
    disc, lit = phase_layers(Z, X); img = np.zeros(Z.shape + (3,), F32) + SLATE
    img[np.abs(X) > M.STOCK_T - M.STOCK_B] = SLATE * .7
    img = mix(img, NIGHT, 1.0 * (disc < 0)); img = mix(img, MOON, 1.0 * (lit < 0))
    c = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    W = a.width + b.width + 20; H = max(a.height, b.height) + c.height + 20; out = Image.new('RGB', (W, H), (20, 20, 22))
    out.paste(a, (0, 0)); out.paste(b, (a.width + 20, 0)); out.paste(c, (a.width + 20, b.height + 20))
    out.save(path)
