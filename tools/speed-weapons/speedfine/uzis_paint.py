"""COTTONMOUTH paint for the DUAL UZIS: swamp twins. Every finish and motif is a procedure of the texel's model
position (mm), normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos.

The receiver is hand-painted in old machinery mustard (an ochre enamel over black steel), now grimy, brush-streaked,
chipped to dark steel and rust on its edges and where hands work. On each flank a cottonmouth is brushed in dark
olive-black: a thick body waving from the tail at the rear to the neck under the port, crossbands blotched darker,
the back lit a little paler, and the head thrown forward on the nose with the mouth gaping white and a pale fang. The
gun has been under swamp water: below a ragged tide line the ochre is stained brown, dark parts carry a pale dried
silt film, and a few broad runs hang below the line.

Steel lower frame and straps blackened and rubbed; dark-brown hard-rubber grip panels; ochre magazine base plate;
blackened shroud and compensator, sooty round their vents; bright cone studs; a tarnished brass padlock.
Matte finishes are dielectric (fine/PROCEDURE.md).
"""
import numpy as np
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from . import uzis_model as M
from .mk18_paint import (F32, sd_circle, sd_polyline, sd_polygon, smin, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         bright_metal, paint_cavity, GRIME, SOOT, STEEL, STEEL_DARK, BRASS)
from .px4_paint import polymer, dark_park, _spline

# ------------------------------------------------------------------------------------------- palette (linear)
OCHRE = srgb('#8c6c2a'); OCHRE_LIT = srgb('#a3843f'); OCHRE_DARK = srgb('#5f4820'); OCHRE_GRIME = srgb('#3f321b')
RUST = srgb('#5e2f14'); RUST_LIT = srgb('#8e4a1f')
SNAKE = srgb('#1d1b13'); SNAKE_LIT = srgb('#3a3824'); SNAKE_BAND = srgb('#0f0e0a'); SNAKE_BELLY = srgb('#6b5f3e')
MOUTH = srgb('#e2cbbd'); MOUTH_SHADE = srgb('#9c766c'); FANG = srgb('#f7f2e2'); EYE = srgb('#c8861c'); EYE_DARK = srgb('#5a2f08')
CHEEK = srgb('#8d8462')
SILT = srgb('#5d5646'); STAIN = srgb('#4b3e24'); TIDE = srgb('#2a2214')
RUBBER = srgb('#2a1c13'); RUBBER_LIT = srgb('#4d3826'); RUBBER_OIL = srgb('#170f0a')
BLACKENED = srgb('#1c1c1e'); BONE_POST = srgb('#e2d8bc')
HEAT_STRAW = srgb('#8a6a34'); HEAT_BLUE = srgb('#26385e'); HEAT_PURPLE = srgb('#4a2c4e')
INSIDE = srgb('#121212')

METAL = {'steel', 'stud', 'carrier', 'brass'}


def metallic(chart):
    return 1.0 if chart.material in METAL else 0.0


# ------------------------------------------------------------------------------------------- design space on the flanks
CH = M.REC_BEV
RT2 = np.sqrt(2.0)


def flank_v(P, N):
    """Unwrapped height on the receiver: y on the flat flanks, continued over the 45 deg chamfers (arc length) onto
    the top and the bottom, so the snake's back can carry over the top edge into the shooter's view."""
    x, y = P[..., 0], P[..., 1]; d = np.clip(M.RHW - np.abs(x), 0, None)
    upper = (y - d) + RT2 * np.minimum(d, CH) + np.maximum(d - CH, 0)
    lower = (y + d) - RT2 * np.minimum(d, CH) - np.maximum(d - CH, 0)
    return np.where(N[..., 1] > .25, upper, np.where(N[..., 1] < -.25, lower, y))


def _open_spline(ctrl, n=12):
    """Open Catmull-Rom through the control points (end tangents mirrored)."""
    p = np.asarray(ctrl, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2]); return np.array(out, F32)


# the body's centreline from the tail tip (rear) to the neck; 2.5 waves, the back cresting over the top edge, the
# second trough running under the port, the neck rising into the head on the nose
SPINE = _open_spline([(-102.0, 66.0), (-90.0, 59.0), (-73.0, 48.0), (-53.0, 42.5), (-32.0, 48.0), (-13.0, 63.0), (6.0, 77.0), (26.0, 70.0), (42.0, 53.0),
                      (58.0, 41.5), (80.0, 37.5), (104.0, 37.5), (126.0, 40.0), (144.0, 44.5), (160.0, 49.0), (172.0, 51.0)], 14)
# width (mm) along the body's arc fraction: a pointed tail, full in the rear waves, slimmer under the port, a neck
W_T = np.array([0.0, .06, .16, .3, .5, .66, .8, .92, 1.0]); W_W = np.array([1.2, 7.0, 15.5, 22.0, 21.5, 18.0, 17.0, 15.0, 16.0])
# the head (z, y): a big viper wedge facing the muzzle with the mouth thrown open, the skull and upper jaw tilted
# up, the lower jaw dropped, swollen jaw angles behind the eye
HEAD_UP = _spline([(164.0, 57.0), (176.0, 63.5), (192.0, 67.0), (208.0, 67.6), (220.0, 65.6), (228.0, 62.4), (230.5, 59.6), (227.5, 57.0), (216.0, 55.4),
                   (201.0, 52.6), (188.0, 49.0), (178.0, 45.0), (169.0, 43.0), (162.0, 45.0)], 8)
HEAD_LOW = _spline([(168.0, 47.5), (180.0, 46.0), (194.0, 41.4), (207.0, 36.4), (218.0, 31.8), (224.5, 29.6), (223.0, 27.0), (212.0, 27.6), (197.0, 30.2),
                    (182.0, 33.6), (170.0, 38.0)], 8)
MOUTH_P = _spline([(183.0, 47.6), (196.0, 51.4), (210.0, 54.2), (221.0, 55.8), (225.0, 55.6), (219.5, 51.4), (215.0, 45.0), (215.2, 38.6), (220.5, 32.6),
                   (216.5, 32.2), (205.0, 36.8), (193.0, 42.0)], 8)          # the open front edge curves in toward the throat
FANG_P = [(221.2, 56.4), (221.9, 51.6), (221.0, 46.6), (219.2, 43.0), (217.6, 41.6)]          # the near fang, curving down and back
FANG2_P = [(212.2, 55.0), (212.6, 51.2), (211.8, 48.0), (210.6, 46.6)]                      # the far fang, shorter
EYE_C, EYE_A, EYE_B = (201.0, 61.0), 4.4, 2.9


# v2 proportions pass: the snake was drawn for the v1 flank (z -112..250, y 24..92). The v2 receiver is longer and
# taller, so the flank is mapped back into that design space: z stretched 1.3x with the head's tip held at the new
# nose, v stretched 1.12x from the receiver's bottom (shape stretch 1.16 : 1, within what reads as the same snake).
SN_SZ, SN_SV = 1.3, (M.REC_TOP - M.REC_BOT) / (92.0 - 24.0)
SN_TIP_OLD, SN_TIP_NEW = 230.0, M.REC_Z[1] - 16.0


def design_uv(z, v):
    """v2 flank (z, unwrapped v) -> the v1 design space the snake's control points are written in."""
    return (SN_TIP_OLD + (z - SN_TIP_NEW) / SN_SZ).astype(F32), (M.REC_BOT + (v - M.REC_BOT) / SN_SV).astype(F32)


def model_z(zd):
    """v1 design z -> v2 model z (for positions that follow the snake or the old receiver stations)."""
    return SN_TIP_NEW + (zd - SN_TIP_OLD) * SN_SZ


def snake_layers(u, v):
    """Signed distances (mm, negative inside) of the snake's parts in flank design space, plus stroke coordinates."""
    L = {}
    d, along, total, side = sd_polyline(u, v, SPINE, signed=True)
    t = np.clip(along / total, 0, 1); w = np.interp(t, W_T, W_W) / 2
    across = d * side                                    # + toward the back (up), - toward the belly
    L['t'] = t; L['along'] = along; L['across'] = across; L['w'] = w
    body = d - w
    up_ = smin(sd_polygon(u, v, HEAD_UP), body, 4.0)
    L['head_up'] = sd_polygon(u, v, HEAD_UP); L['head_low'] = sd_polygon(u, v, HEAD_LOW)
    head = smin(L['head_up'], L['head_low'], 1.2)
    L['mouth'] = sd_polygon(u, v, MOUTH_P)
    allb = smin(up_, L['head_low'], 1.5)
    allb = np.minimum(allb, L['mouth'] + 1.4)          # the mouth sits inside a dark lip outline
    L['body'] = body; L['head'] = head; L['all'] = allb
    # crossbands every ~21 mm of arc, wider at the back and belly edges (hourglass), blotchy
    s = along + 2.0 * (fbm(np.stack([u * .08, v * .08], -1), 2, seed=901) - .5) * 4
    k = np.floor(s / 21.0); ph = np.mod(s, 21.0) - 10.5 - 3.0 * (value(np.stack([k * 1.7, k * .3], -1), 903) - .5)
    rel = np.clip(np.abs(across) / np.maximum(w, 1e-3), 0, 1.4)
    bw = (2.6 + 3.4 * rel ** 2) * (.75 + .5 * value(np.stack([k * 2.3, k * .7], -1), 904)) + 1.6 * (fbm(np.stack([u * .15, v * .15], -1), 2, seed=902) - .5)
    L['band'] = np.where((t > .12) & (t < .93), np.abs(ph) - bw, 1e9)
    L['lit'] = across - w * .35                          # the back's lit third
    L['belly'] = -across - w * .62                       # the belly edge
    fd, fa, ft = sd_polyline(u, v, FANG_P); L['fang'] = fd - (1.6 * (1 - np.clip(fa / ft, 0, 1)) ** 1.1 + .12)
    fd, fa, ft = sd_polyline(u, v, FANG2_P); L['fang2'] = fd - (1.2 * (1 - np.clip(fa / ft, 0, 1)) ** 1.1 + .1)
    L['eye'] = np.hypot((u - EYE_C[0]) / EYE_A, (v - EYE_C[1]) / EYE_B) * EYE_B - EYE_B
    L['slit'] = np.hypot((u - EYE_C[0]) / .55, (v - EYE_C[1]) / 2.0) * .55 - .55
    L['brow'] = np.hypot((u - (EYE_C[0] - .6)) / 5.2, (v - (EYE_C[1] + 2.4)) / 1.6) * 1.6 - 1.6
    # the cottonmouth's mask: a dark band back from the eye to the jaw angle, a pale line under it
    md, ma, mt, ms = sd_polyline(u, v, [(EYE_C[0] + 3.0, EYE_C[1] - .3), (188.0, 55.5), (172.0, 50.0)], signed=True)
    tt = np.clip(ma / mt, 0, 1); wc = 2.3 * (1 - tt) ** .7 + .15
    L['cheek'] = md - wc                                                  # tapers to nothing at the jaw angle
    L['cheek_pale'] = np.where(ms > 0, np.abs(md - wc - 1.3) - .8 * (1 - tt) ** .5, 1e9)   # a pale line under it only
    return L


# ------------------------------------------------------------------------------------------- the receiver: ochre enamel
def tide_y(z, side_seed=0.0):
    """The ragged waterline (model y) the swamp left: low on the gun, wandering a few mm."""
    z = np.asarray(z, F32)
    return 39.0 + 3.0 * (fbm(np.stack([z * .012 + side_seed, np.zeros_like(z)], -1), 3, seed=911) - .5) * 2 + .9 * (value(np.stack([z * .2, z * 0 + side_seed], -1), 912) - .5)


def swamp(alb, smooth, h, ctx, dark=False, seed=920):
    """Below the tide line: light finishes stained brown and darker toward the bottom, dark finishes filmed with pale
    dried silt (thicker in hollows and on up-facing faces); a crusty tide mark at the line; a few broad runs below."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    ty = tide_y(z, 3.1 if x.mean() < 0 else 0.0)
    below = smoothstep(ty + .6, ty - .6, y)
    depth = smoothstep(ty, ty - 60.0, y)
    mott = fbm(warp(P * .05, .8, 1.0, seed=seed, octaves=2), 3, seed=seed + 1)
    # broad runs: a few per side hanging below the line, wobbling, of uneven length
    zz = z + 3.0 * (fbm(np.stack([y * .05, z * .02], -1), 2, seed=seed + 2) - .5)
    runs = 0.0
    for zc, ln, wd in [(M.REC_Z[0] + 32.0, 12.0, 4.0)] + [(model_z(a), b, c) for a, b, c in ((-58.0, 14.0, 4.5), (14.0, 9.0, 3.2), (83.0, 18.0, 5.0), (151.0, 11.0, 3.6),
                                                                                              (214.0, 15.0, 4.2))]:
        runs = np.maximum(runs, smoothstep(wd, wd * .45, np.abs(zz - zc)) * smoothstep(ty - ln, ty - ln * .4, y) * smoothstep(ty + 1.0, ty - 1.5, y))
    mark = (smoothstep(2.4, .6, np.abs(y - ty + 1.0)) * .55 + smoothstep(.9, .2, np.abs(y - ty)) * .45) * (.6 + .4 * mott)
    halo = smoothstep(3.5, .8, y - ty) * smoothstep(-.2, .6, y - ty) * .5      # a pale dried band just above the line
    if dark:
        film = np.clip(below * (.06 + .06 * smoothstep(.55, .85, mott)) + .35 * crevice(ctx) * below + .12 * up(ctx) * below + .12 * runs, 0, .5)
        alb = mix(alb, SILT * (.85 + .3 * mott)[..., None], film); smooth = mix(smooth, .14, film); h = h + .006 * film
        alb = mix(alb, SILT * 1.1, .2 * halo)
    else:
        st = np.clip(below * (.45 + .3 * depth + .2 * (mott - .5)) + .45 * runs, 0, .9)
        alb = mix(alb, STAIN * (.85 + .3 * mott)[..., None], st); smooth = mix(smooth, .2, st)
        alb = mix(alb, SILT * 1.3, .3 * halo * (1 - below))
    alb = mix(alb, TIDE, .65 * mark); smooth = mix(smooth, .12, mark)
    return alb.astype(F32), np.clip(smooth, .04, .9).astype(F32), h.astype(F32)


def hand_rub(P):
    """0..1 where hands work the receiver: round the knob slot (left), the top edges, the rear cap's corners."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    sy = sum(M.SLOT['y']) / 2; sz0, sz1 = M.SLOT['z']
    slot = smoothstep(-14.0, -21.0, x) * smoothstep(20.0, 6.0, np.abs(y - sy)) * smoothstep(sz0 - 16.0, sz0, z) * smoothstep(sz1 + 16.0, sz1, z)
    top = smoothstep(M.REC_TOP - 8.0, M.REC_TOP - 2.0, y) * smoothstep(12.0, 18.0, np.abs(x))
    rear = smoothstep(M.REC_Z[0] + 32.0, M.REC_Z[0] + 4.0, z)
    return np.clip(.8 * slot + .45 * top + .35 * rear, 0, 1)


def ochre(ctx, seed=11, rub=None):
    """Mustard enamel brushed over blackened steel: brush streaks along the gun, a blotchy age (darker and browner
    in patches), grime packed in hollows and run down below features, chipped and rubbed to dark steel (rusty) on the
    edges and where hands work, hairline scratches, a little dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    base, s0, h0 = dark_park(ctx, BLACKENED, seed + 50)
    blot = fbm(warp(P * .03, 1.2, 1.0, seed=seed, octaves=2), 4, seed=seed + 1); fine = fbm(P * .18, 3, seed=seed + 2)
    col = mix(OCHRE_DARK, OCHRE, .55 + .35 * smoothstep(.3, .7, blot)); col = mix(col, OCHRE_LIT, .25 * smoothstep(.62, .8, blot + .3 * (fine - .5)))
    gr = fbm(warp(P * .06, .8, 1.0, seed=seed + 12, octaves=2), 4, seed=seed + 3)
    col = mix(col, OCHRE_GRIME, .45 * smoothstep(.5, .78, gr) + .2 * smoothstep(55.0, 25.0, y))                   # grime worked in, heavier low down
    col = col * (.9 + .14 * (fine - .5) + .08 * (value(P * 1.6, seed + 13) - .5))[..., None]
    rubbed = hand_rub(P) if rub is None else rub
    under = mix(base, RUST, .55 * smoothstep(.4, .7, fbm(P * .12, 3, seed=seed + 4)))
    alb, smooth, h, c = enamel(base, s0, h0, np.ones(blot.shape, F32), col, ctx, seed + 5, angle=0.0, streak=.9, chip=.14, gloss=.3, thick=.05,
                               wear_edges=.65, under=under, dirt=OCHRE_GRIME * .6, age=np.array([.88, .82, .72], F32))
    # hand-worn islands through the paint where it is handled (ragged, small)
    isl = rubbed * smoothstep(.5, .6, fbm(warp(P * .14, 1.0, 1.0, seed=seed + 7, octaves=2), 3, seed=seed + 8) + .25 * smoothstep(.01, .05, ctx.cvx))
    alb = mix(alb, mix(base, STEEL * .3, .4), isl); smooth = mix(smooth, .42, isl); h = h - .03 * isl
    g = crevice(ctx); alb = mix(alb, GRIME * .7, .55 * g)
    run = smoothstep(.58, .82, fbm(np.stack([z * .08, y * .014, x * .08], -1), 4, seed=seed + 9)) * smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    alb = mix(alb, OCHRE_GRIME * .8, .35 * run)
    s = scratches(P, .45, seed + 10, px=px); alb = mix(alb, OCHRE_LIT * 1.15, .25 * s * c); h = h - .004 * s
    d = up(ctx) * smoothstep(.62, .85, fbm(P * .08, 3, seed=seed + 11)) * .12; alb = mix(alb, srgb('#6b604c'), d)
    return alb.astype(F32), np.clip(smooth, .05, .8).astype(F32), h.astype(F32)


def paint_snake(alb, smooth, h, ctx, seed=600):
    """The cottonmouth, brushed over the ochre: the body and head in flat dark olive enamel (dark over pale goes on
    without streaks), the back's lit third a little paler, near-black blotchy crossbands, the cheek mask; the mouth
    gaping in off-white with a shaded throat, the fangs ivory, the eye amber with a dark slit."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.62, .45, np.abs(ctx.N[..., 2]))
    v0 = flank_v(P, ctx.N); left = x.mean() < 0
    zd, vd = design_uv(z, v0)
    zz, vv = hand(zd, vd, seed + (1 if left else 0), .35, .07)
    L = snake_layers(zz, vv)
    rag = .3 * (value(np.stack([zz * .45, vv * .45], -1), seed + 2) - .5)
    # body and head: one dark enamel shape
    cov = aa(L['all'] + rag, ctx) * face
    tone = mix(SNAKE, SNAKE_LIT, .55 * smoothstep(1.0, -2.0, L['lit']) * smoothstep(-1.0, 1.5, L['head']))      # the back paler (not on the head)
    tone = mix(tone, SNAKE_BELLY, .55 * smoothstep(.8, -.8, L['belly']) * smoothstep(.1, .2, L['t']) * smoothstep(-1.0, 1.5, L['head']))
    sc = cells(np.stack([L['along'] * .42, L['across'] * .5], -1), seed + 3)[0]                                   # faint scale texture
    tone = tone * (.96 + .06 * smoothstep(.15, .45, sc))[..., None]
    band = aa(L['band'] + 1.2 * (fbm(np.stack([zz * .2, vv * .2], -1), 2, seed=seed + 4) - .5), ctx, 1.5)
    tone = mix(tone, SNAKE_BAND, .85 * band)
    tone = mix(tone, SNAKE_BAND, .8 * aa(L['cheek'], ctx))
    tone = mix(tone, CHEEK, .7 * aa(L['cheek_pale'], ctx) * smoothstep(-.5, 1.0, -L['head_up']))
    tone = mix(tone, SNAKE_BAND, .7 * aa(L['brow'], ctx))
    alb, smooth, h, cs = enamel(alb, smooth, h, cov, tone, ctx, seed + 5, streak=0.0, chip=.1, gloss=.1, thick=.05, wear_edges=.6, dirt=GRIME,
                                age=np.ones(3, F32))
    # the mouth: off-white, the throat shaded deeper toward the hinge
    mcol = mix(MOUTH, MOUTH_SHADE, .8 * smoothstep(206.0, 184.0, zz))
    mcol = mix(mcol, MOUTH_SHADE * .75, .6 * smoothstep(-2.6, -.4, L['mouth']) * smoothstep(222.0, 214.0, zz))      # gums along the jaws
    mcol = mix(mcol, MOUTH_SHADE * .6, .5 * smoothstep(1.6, .2, np.abs(vv - (44.0 + .32 * (zz - 200.0)))) * smoothstep(218.0, 196.0, zz))  # the throat fold
    mcov = aa(L['mouth'] + rag * .6, ctx) * face
    alb, smooth, h, _ = enamel(alb, smooth, h, mcov, mcol, ctx, seed + 6, streak=.35, chip=.08, gloss=.42, thick=.05, wear_edges=.4, dirt=GRIME,
                               age=np.array([.96, .93, .86], F32))
    fcov = aa(np.minimum(L['fang'], L['fang2']), ctx, .8) * face
    alb = mix(alb, MOUTH_SHADE * .45, .5 * aa(np.minimum(L['fang'], L['fang2']) - .45, ctx, .8) * face * (1 - fcov))     # a soft shadow edge, not an outline
    alb, smooth, h, _ = enamel(alb, smooth, h, fcov, FANG, ctx, seed + 7, streak=0.0, chip=.0, gloss=.5, thick=.06, wear_edges=.2, dirt=GRIME)
    ecov = aa(L['eye'], ctx, .8) * face
    ecol = mix(EYE, EYE_DARK, .5 * smoothstep(EYE_C[1] + 1.5, EYE_C[1] - 2.0, vv))
    alb = mix(alb, ecol, ecov); alb = mix(alb, SNAKE_BAND, aa(L['slit'], ctx, .7) * ecov); smooth = mix(smooth, .7, ecov)
    alb = mix(alb, srgb('#f4e6b8'), .8 * aa(np.hypot(zz - EYE_C[0] - 1.3, vv - EYE_C[1] - .9) - .55, ctx, .6) * ecov)    # a glint
    return alb, smooth, h


def paint_rec(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = ochre(ctx)
    alb, smooth, h = paint_snake(alb, smooth, h, ctx)
    # carbon blown out of the port onto the right flank ahead of and below it
    pz, py = M.PORT['z'], M.PORT['y']
    port = smoothstep(18, 22, x) * np.exp(-((z - pz[1] - 4) / 22) ** 2) * np.exp(-((y - py[0]) / 14) ** 2)
    carbon = np.clip(port * 1.3, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=31))
    alb = mix(alb, SOOT, .5 * carbon); smooth = smooth - .1 * carbon
    nose = smoothstep(M.REC_Z[1] - 4, M.REC_Z[1] - .5, z) * smoothstep(.4, .9, ctx.N[..., 2]) * smoothstep(.3, .7, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .6 * nose)
    alb, smooth, h = swamp(alb, smooth, h, ctx)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_rec_in(ctx):
    P = ctx.P; m = fbm(P * .08, 3, seed=41); a = INSIDE * (.8 + .4 * m)[..., None]
    a = mix(a, SOOT, .5 * smoothstep(.4, .75, fbm(P * .12, 3, seed=42)) + .3 * crevice(ctx))
    w = edge_wear(ctx, .014, .04, 43); a = mix(a, OCHRE_DARK, .5 * w)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .25, F32), height=np.zeros(m.shape, F32))


def paint_magbase(ctx):
    alb, smooth, h = ochre(ctx, seed=71, rub=np.full(ctx.P.shape[:2], .35, F32))
    alb, smooth, h = swamp(alb, smooth, h, ctx, seed=972)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- steel and rubber
def paint_frame(ctx):
    """Blackened steel lower frame and grip straps: rubbed to dull steel on the guard's front and the hook, the
    trigger-finger edge and the straps; silt below the tide line (all of it is under)."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = dark_park(ctx, BLACKENED, 171)
    held = smoothstep(18.0, 6.0, np.abs(z - 135.0)) * smoothstep(-10.0, -40.0, y)
    w = np.clip(held * (.35 + .65 * smoothstep(.005, .04, ctx.cvx)) * smoothstep(.2, .6, fbm(P * .05, 2, seed=173) + .3), 0, 1)
    a = mix(a, STEEL * .22, .45 * w); s = mix(s, .48, .7 * w)
    # the back strap is palm-polished as a whole (an even dull sheen, rubbed through only on its edges), not in islands
    strap = smoothstep(-40.0, -60.0, z) * smoothstep(0.0, -30.0, y) * smoothstep(.3, .7, fbm(P * .04, 2, seed=174) + .4)
    a = mix(a, STEEL * .2, .25 * strap + .35 * strap * smoothstep(.01, .04, ctx.cvx)); s = mix(s, .5, .6 * strap)
    a, s, h = swamp(a, s, h, ctx, dark=True, seed=930)
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_grip(ctx):
    """Dark-brown hard-rubber panels: a fine irregular pebble (no rows), rubbed smooth and darker with hand oil where
    the palm and fingers sit, the edges polished paler; dried silt in the pebble."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    hands_ = np.clip(.6 + .4 * smoothstep(-20, -60, y), 0, 1)
    alb, smooth, h = polymer(ctx, seed=41, tone=RUBBER, lit=RUBBER_LIT, oil=RUBBER_OIL, hands=hands_, scuff=.4, dust=.2)
    d, rnd, _ = cells(np.stack([z * 1.3 + x * .3, y * 1.3, x * .5], -1), seed=44)
    peb = smoothstep(.12, .42, d) * (.7 + .3 * rnd)
    side_m = smoothstep(.4, .7, np.abs(ctx.N[..., 0]))
    h = h + .025 * peb * side_m; alb = alb * (1 - .16 * (1 - peb) * side_m)[..., None]; smooth = mix(smooth, .26, .5 * side_m)
    alb, smooth, h = swamp(alb, smooth, h, ctx, dark=True, seed=940)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .6), height=h * .001)


def paint_steel_dark(ctx):
    a, s, h = dark_park(ctx, STEEL_DARK, 161)
    a, s, h = swamp(a, s, h, ctx, dark=True, seed=950)
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel(ctx):
    a, s, h = bright_metal(ctx, STEEL * .5, 181, .48, fouling=.25)
    rust = smoothstep(.6, .8, fbm(ctx.P * .3, 3, seed=182) + .3 * crevice(ctx)); a = mix(a, RUST, .5 * rust); s = mix(s, .2, rust)
    return dict(albedo=a, smooth=s, height=h)


def paint_stud(ctx):
    """Bright punk studs, polished on their points, rust weeping from their bases."""
    P = ctx.P; a, s, h = bright_metal(ctx, STEEL * .75, 185, .6)
    base = smoothstep(M.CAP_Z[0] - 2.5, M.CAP_Z[0] - .5, P[..., 2]) * smoothstep(.4, .7, fbm(P * .4, 3, seed=186))
    a = mix(a, RUST, .7 * base); s = mix(s, .2, base)
    return dict(albedo=a, smooth=s, height=h)


def paint_carrier(ctx):
    a, s, h = bright_metal(ctx, STEEL * .14, 183, .38, fouling=.8); return dict(albedo=a, smooth=s, height=h)


def paint_bone(ctx):
    a, s, h = dark_park(ctx, STEEL_DARK, 191)
    a, s, h, _ = enamel(a, s, h, np.ones(a.shape[:2], F32), BONE_POST, ctx, 192, streak=.3, chip=.2, gloss=.45, thick=.04, wear_edges=.6, dirt=GRIME,
                        age=np.array([.92, .88, .78], F32))
    return dict(albedo=a, smooth=s, height=h * .001)


def _vent_soot(P, holes_z, ap, cy=M.BORE_Y):
    """Soot round each vent: a halo blown forward from every hole."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; out = 0.0
    for zc in holes_z:
        out = np.maximum(out, np.exp(-(((z - zc - 3.0) / 9.0) ** 2)))
    return out


def paint_shroud(ctx, comp=False):
    """Blackened shroud and compensator: heat tint in ragged patches toward the front, carbon blown out of every vent
    and at the muzzle; rubbed edges."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = dark_park(ctx, BLACKENED, 195 if comp else 196)
    band = smoothstep(M.SHROUD_Z[0] + 4.0, M.SHROUD_Z[0] + 40.0, z) * smoothstep(460.0, 400.0, z)
    hp = fbm(P * np.array([.06, .06, .03], F32), 3, seed=197)
    t = np.clip(band * (.45 + .8 * (hp - .5)), 0, 1)
    tint = mix(HEAT_STRAW * .45, HEAT_PURPLE * .8, smoothstep(.15, .45, t)); tint = mix(tint, HEAT_BLUE * .85, smoothstep(.45, .8, t))
    a = mix(a, tint, .2 * smoothstep(.05, .35, t))
    holes = M.SHROUD_Z[0] + 16.0 + np.arange(7) * 10.5 if not comp else np.array([M.COMP_Z[0] + 16.0, M.COMP_Z[0] + 23.0, M.COMP_Z[0] + 31.0, M.COMP_Z[0] + 41.0, M.COMP_Z[0] + 46.0])
    soot = _vent_soot(P, holes, 19.0) * smoothstep(.3, .7, fbm(P * .2, 3, seed=198)) * (1.0 if comp else .6)
    a = mix(a, SOOT, .7 * np.clip(soot, 0, 1))
    muz = smoothstep(M.MUZZLE_Z - 14, M.MUZZLE_Z - 1, z) * smoothstep(.3, .7, fbm(P * .25, 3, seed=199))
    a = mix(a, SOOT, .7 * muz)
    return dict(albedo=a, smooth=np.clip(s + .05 * t - .1 * soot, .05, .45), height=h * .001)


def paint_mag(ctx):
    """Parkerised magazine body rubbed bright in long streaks where it slides in the well; silt below (all of it)."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = dark_park(ctx, BLACKENED * 1.1, 81)
    slide = smoothstep(.6, .82, fbm(np.stack([x * .5, y * .02, z * .5], -1), 4, seed=82)) * smoothstep(-200.0, -168.0, y)
    a = mix(a, STEEL * .3, .5 * slide); s = s + .12 * slide
    a, s, h = swamp(a, s, h, ctx, dark=True, seed=960)
    return dict(albedo=a, smooth=np.clip(s, .05, .6), height=h * .001)


def paint_brass(ctx):
    """A tarnished brass padlock: dark brown tarnish, green in the corners, rubbed bright on its edges."""
    P = ctx.P; a, s, h = bright_metal(ctx, BRASS * .55, 198, .45)
    tarn = smoothstep(.35, .7, fbm(P * .2, 3, seed=199)); a = mix(a, BRASS * .22, .6 * tarn); s = mix(s, .3, tarn)
    a = mix(a, srgb('#3f5b48'), .6 * crevice(ctx)); w = edge_wear(ctx, .02, .06, 200); a = mix(a, BRASS * .8, .6 * w); s = mix(s, .6, w)
    return dict(albedo=a, smooth=s, height=h)


PAINTERS = dict(rec=paint_rec, rec_in=paint_rec_in, cavity=paint_cavity, carrier=paint_carrier, steel=paint_steel, steel_dark=paint_steel_dark,
                stud=paint_stud, frame=paint_frame, grip=paint_grip, mag=paint_mag, magbase=paint_magbase, bone=paint_bone,
                shroud=lambda c: paint_shroud(c, False), comp=lambda c: paint_shroud(c, True), brass=paint_brass)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


# ------------------------------------------------------------------------------------------- flat design check
def _flat(U0, V0):
    img = np.zeros(U0.shape + (3,), F32) + OCHRE
    U, V = design_uv(U0, V0)
    L = snake_layers(U, V)
    tone = np.zeros(U.shape + (3,), F32) + SNAKE
    tone = mix(tone, SNAKE_LIT, .7 * (L['lit'] < 0) * (L['head'] > 0)); tone = mix(tone, SNAKE_BELLY, .55 * (L['belly'] < 0) * (L['t'] > .15) * (L['head'] > 0))
    tone = mix(tone, SNAKE_BAND, .85 * (L['band'] < 0)); tone = mix(tone, SNAKE_BAND, .8 * (L['cheek'] < 0))
    tone = mix(tone, CHEEK, .7 * ((L['cheek_pale'] < 0) & (L['head_up'] < 0))); tone = mix(tone, SNAKE_BAND, .7 * (L['brow'] < 0))
    m = L['all'] < 0; img[m] = tone[m]
    img[L['mouth'] < 0] = mix(MOUTH, MOUTH_SHADE, .7 * smoothstep(200.0, 186.0, U))[L['mouth'] < 0]
    f = np.minimum(L['fang'], L['fang2']); img[f < 0] = FANG
    img[L['eye'] < 0] = EYE; img[(L['slit'] < 0) & (L['eye'] < 0)] = SNAKE_BAND
    ty = tide_y(U0[0]); below = V0 < ty[None, :]
    img[below] = mix(img[below], STAIN, .5)
    img[np.abs(V0 - ty[None, :]) < .8] = TIDE
    return img


def design_preview(path, scale=4):
    """Flat sketch before any bake: the right flank as it projects (z, unwrapped v) inside the receiver's outline
    with the port, and the left with the slot and knob, then the right side at the pixels a Quest 3 gives the gun
    at 1.5, 3 and 6 m."""
    from PIL import Image
    def to_img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    bg = np.array([.30, .32, .36], F32) ** 2.2
    zs = np.arange(M.REC_Z[0] - 3.0, M.REC_Z[1] + 5.0, 1 / scale, dtype=F32); ys = np.arange(M.REC_TOP + 8.0, 18.0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    prof = M.F(M.REC_PROFILE, M.REC_PROFILE_R)
    ins = sd_polygon(Z, Y, prof) < 0
    sides = []
    for left in (False, True):
        im = _flat(Z, Y)
        cyz = lambda a: (a[0] + a[1]) / 2  # noqa: E731
        if not left:
            port = (np.abs(Z - cyz(M.PORT['z'])) < 30) & (np.abs(Y - cyz(M.PORT['y'])) < 12); im[port] = (.03, .03, .035)
        else:
            slot = (np.abs(Z - cyz(M.SLOT['z'])) < 30) & (np.abs(Y - cyz(M.SLOT['y'])) < 5); im[slot] = (.03, .03, .035)
            im[np.hypot(Z - M.KNOB_Z, Y - M.KNOB_Y) < 8.8] = (.25, .25, .27)
        edge = (sd_polygon(Z, Y, prof) > -M.REC_BEV) & ins; im[edge] *= .8
        im[~ins] = bg
        if left: im = im[:, ::-1]
        sides.append(to_img(im))
    dist = []
    length = (M.MUZZLE_Z - M.REC_Z[0] + 30.0) * .65436
    for metres in (1.5, 3.0, 6.0):
        px = 2 * np.degrees(np.arctan(length / 1000 / 2 / metres)) * 25.0; k = px / (length / .65436) / scale
        sm = sides[0].resize((max(1, round(sides[0].width * k)), max(1, round(sides[0].height * k))), Image.LANCZOS)
        upk = max(1, int(sides[0].width / 3 / sm.width)); dist.append(sm.resize((sm.width * upk, sm.height * upk), Image.NEAREST))
    W = sides[0].width; H = sum(s_.height for s_ in sides) + max(d.height for d in dist) + 60
    out = Image.new('RGB', (W, H), (20, 20, 22)); yo = 0
    for im in sides: out.paste(im, (0, yo)); yo += im.height + 20
    xo = 0
    for d in dist: out.paste(d, (xo, yo)); xo += d.width + 20
    out.save(path)
    return path


if __name__ == '__main__':
    import sys
    print(design_preview(sys.argv[1]))
