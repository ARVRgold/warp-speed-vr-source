"""STRIX paint for the AWP: the night bird. Every finish and motif is a procedure of the texel's model position (mm),
normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

An old walnut sporter stock painted by hand in midnight ink-blue, chipped and rubbed through to the wood on every edge
and wherever hands work it. On each butt flank a barn owl swoops out of the dark: a bone-white heart-shaped face with
two black eyes, a tawny ruff, a pale flecked breast, the near wing spread forward along the wrist in long barred
golden feathers, the far wing raised behind the head. Loose feathers drift down the fore-end. Rust-blued action and
barrel (rust freckles, heat tint at the octagonal brake), a polished bolt, tarnished brass on the reload touch points
(knob, trigger, release, magazine plate), black leather cheek riser with nickel studs, a scope in worn black.

Matte finishes are dielectric (fine/PROCEDURE.md).
"""
import numpy as np
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from fine.paint_dt11 import walnut
from . import awp_model as M
from .mk18_paint import (F32, sd_circle, sd_polyline, sd_polygon, sd_segment, smin, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         bright_metal, anodised, paint_cavity, frac, GRIME, SOOT, STEEL, STEEL_DARK, BRASS, COPPER, DUST, ALU)
from .px4_paint import dark_park, _spline, _ellipse

# ------------------------------------------------------------------------------------------- palette (linear)
INK = srgb('#1c2436'); INK_LIT = srgb('#2f3a52'); INK_DEEP = srgb('#0e121c'); INK_DIRT = srgb('#1d1a17')
BONE = srgb('#d9caa8'); BONE_SHADE = srgb('#9c8b68'); BONE_LIT = srgb('#e9ddc0'); KOHL = srgb('#2a211c'); BONE_DIRT = srgb('#6e6048')
TAWNY = srgb('#b07a3a'); TAWNY_DEEP = srgb('#6b4320'); GOLD = srgb('#c9a05a'); GOLD_LIT = srgb('#e3c78c'); VEIL = srgb('#8d8a86')
BAR = srgb('#3b3029'); RUST_EYE = srgb('#8a5a44'); EYE = srgb('#070707'); EYE_GLINT = srgb('#d8dde2'); BEAK = srgb('#c9b28c')
BLUED = srgb('#1a1d24'); RUST = srgb('#6b3517'); RUST_LIT = srgb('#a8592a'); STRAW = srgb('#8a6a34'); HEATBLUE = srgb('#26385e')
LEATHER = srgb('#141212'); LEATHER_SCUFF = srgb('#4a3a2c'); NICKEL = np.array([.62, .61, .58], F32)
HORN = srgb('#0d0b0a'); HORN_AMBER = srgb('#3a2414'); SPACER = srgb('#d6ccb4')
RUBBER = srgb('#0f0f10'); GLASS = srgb('#0b1418'); GLASS_COAT = srgb('#2a2440')
TARNISH = srgb('#3a2e1a')

METAL = {'steel', 'boltsteel', 'brass', 'brasspaint', 'stud', 'lips', 'copper', 'primer'}


_q = np.array([[.36, .48, -.8], [-.8, .6, 0.0], [.48, .64, .6]]); ROT = np.linalg.qr(_q)[0].astype(F32)


def cells3(P, N, seed):
    """Worley cells on the plane the surface faces (fine.noise.cells is 2D: on raw 3D points it would smear along z)."""
    ax = np.argmax(np.abs(N), -1)
    out = [cells(np.stack([P[..., a], P[..., b]], -1), seed + k) for k, (a, b) in enumerate(((1, 2), (0, 2), (0, 1)))]
    d = np.choose(ax, [o[0] for o in out]); r = np.choose(ax, [o[1] for o in out])
    return d.astype(F32), r.astype(F32)


def metallic(chart):
    return 1.0 if chart.material in METAL else 0.0


# ------------------------------------------------------------------------------------------- the owl (design space: u = z, v = y, mm)
C = (-301.0, 17.0)                       # centre of the facial disc


def _feathers(root0, root1, tips, w0, w1):
    roots = [np.array(root0) + (np.array(root1) - np.array(root0)) * k / max(1, len(tips) - 1) for k in range(len(tips))]
    ws = np.linspace(w0, w1, len(tips))
    return [(tuple(r), tuple(t), w) for r, t, w in zip(roots, tips, ws)]


NEAR = _feathers((-268.0, 8.0), (-282.0, -27.0),
                 [(-124.0, 20.0), (-128.0, 6.0), (-137.0, -7.0), (-150.0, -18.0), (-168.0, -28.0), (-190.0, -37.0), (-214.0, -45.0), (-238.0, -52.0),
                  (-258.0, -59.0)], 10.5, 8.5)
TAIL = _feathers((-310.0, -50.0), (-296.0, -54.0), [(-338.0, -86.0), (-324.0, -84.0), (-310.0, -79.0)], 9.5, 9.0)
NEAR_COVERT = _spline([(-292.0, -30.0), (-286.0, 4.0), (-266.0, 19.0), (-236.0, 24.0), (-202.0, 23.0), (-196.0, 15.0), (-214.0, 4.0), (-240.0, -14.0),
                       (-262.0, -34.0), (-280.0, -42.0)], 8)
BODY = _spline([(-301.0, -8.0), (-276.0, -24.0), (-280.0, -52.0), (-300.0, -66.0), (-318.0, -58.0), (-326.0, -30.0)], 10)
BAR_PERIOD = 13.0


def feather_field(u, v, feathers):
    """Signed distance to a fan of tapered feathers, and the nearest feather's stroke coordinates and index."""
    sd = np.full(u.shape, 1e9, F32); along = np.zeros(u.shape, F32); across = np.zeros(u.shape, F32); idx = np.zeros(u.shape, F32); tt = np.zeros(u.shape, F32)
    for k, (r, t, w) in enumerate(feathers):
        d, s = sd_segment(u, v, r, t); L = float(np.hypot(t[0] - r[0], t[1] - r[1]))
        wk = w * (.45 + .55 * smoothstep(0.0, .3, s)) * (1 - .25 * smoothstep(.75, 1.0, s))
        f = d - wk / 2
        ex, ey = (t[0] - r[0]) / L, (t[1] - r[1]) / L; ac = -(u - r[0]) * ey + (v - r[1]) * ex
        m = f < sd; sd = np.where(m, f, sd); along = np.where(m, s * L, along); across = np.where(m, ac, across); idx = np.where(m, k, idx); tt = np.where(m, s, tt)
    return sd, along, across, idx, tt


def owl_layers(u, v):
    L = {}
    cu, cv = C
    lobes = smin(sd_circle(u, v, cu - 13.0, cv + 12.0, 21.0), sd_circle(u, v, cu + 13.0, cv + 12.0, 21.0), 3.0)
    chin = sd_polygon(u, v, [(cu - 31.0, cv + 10.0), (cu + 31.0, cv + 10.0), (cu + 2.0, cv - 38.0)])
    L['face'] = smin(lobes, chin, 7.0)
    L['face_dark'] = smin(smin(sd_circle(u - 2.0, v + 3.0, cu - 13.0, cv + 12.0, 21.0), sd_circle(u - 2.0, v + 3.0, cu + 13.0, cv + 12.0, 21.0), 3.0),
                          sd_polygon(u - 2.0, v + 3.0, [(cu - 31.0, cv + 10.0), (cu + 31.0, cv + 10.0), (cu + 2.0, cv - 38.0)]), 7.0)
    L['head'] = L['face'] - 6.5
    eyes = []; tears = []
    for sgn in (-1, 1):
        ex, ey = cu + sgn * 12.5, cv + 5.0; a = np.radians(-sgn * 22.0)
        du, dv = u - ex, v - ey; ru = du * np.cos(a) + dv * np.sin(a); rv = -du * np.sin(a) + dv * np.cos(a)
        e = np.hypot(ru / 6.6, rv / 5.2) * 5.2 - 5.2
        e = np.maximum(e, (v - (ey + 2.6 + .5 * sgn * du)) * .9)          # the upper lid slants down to the beak: a scowl
        eyes.append(e)
        L['patch%+d' % sgn] = np.hypot((u - ex) / 12.5, (v - ey + 1.0) / 11.0) * 11.0 - 11.0
        L['glint%+d' % sgn] = sd_circle(u, v, ex - 2.0, ey + 1.6, .9)
        tx = ex + sgn * 1.2; ln = 15.0 if sgn < 0 else 10.5
        d, s = sd_segment(u, v, (tx, ey - 2.0), (tx + sgn * .6, ey - 4.0 - ln)); w = 2.3 - 1.0 * s
        tears.append(smin(d - w / 2, sd_circle(u, v, tx + sgn * .6, ey - 4.0 - ln, 1.7), 1.2))
    L['eyes'] = np.minimum(*eyes); L['tears'] = np.minimum(*tears)
    L['beak'] = sd_polygon(u, v, [(cu - 2.6, cv - 1.0), (cu + 2.6, cv - 1.0), (cu + .8, cv - 15.0)])
    L['ridge'], _, _ = sd_polyline(u, v, [(cu, cv + 25.0), (cu + .3, cv + 8.0), (cu + .4, cv - 1.0)])
    L['body'] = sd_polygon(u, v, BODY)
    L['near'], L['near_al'], L['near_ac'], L['near_i'], L['near_t'] = feather_field(u, v, NEAR)
    L['tail'], L['tail_al'], L['tail_ac'], L['tail_i'], L['tail_t'] = feather_field(u, v, TAIL)
    L['near_cov'] = sd_polygon(u, v, NEAR_COVERT)
    L['all'] = np.minimum.reduce([L['head'], L['body'], L['near'], L['tail'], L['near_cov']])
    return L


def wing_bars(L, wing):
    """Broad chevron bars across the flight feathers, phase-shifted feather to feather so no rows line up, only on the outer part."""
    al, ac, i, t = L[wing + '_al'], L[wing + '_ac'], L[wing + '_i'], L[wing + '_t']
    ph = (al + .55 * np.abs(ac)) / BAR_PERIOD + .37 * i + .13 * i * i
    return smoothstep(.55, .72, np.abs(np.sin(ph * np.pi))) * smoothstep(.32, .46, t) * smoothstep(.97, .88, t)


LOOSE = [((282.0, 22.0), (408.0, 3.0), 15.0, 1.1)]                      # one big feather falling down the fore-end (a pair read as dashes)


def loose_feathers(u, v):
    """Signed distance of the loose feathers on the fore-end (each a curved quill with a barred vane) and stroke coords."""
    sd = np.full(u.shape, 1e9, F32); along = np.zeros(u.shape, F32); across = np.zeros(u.shape, F32); quill = np.full(u.shape, 1e9, F32)
    for (a, b, w, bend) in LOOSE:
        a = np.array(a, F32); b = np.array(b, F32); L = float(np.hypot(*(b - a))); t = (b - a) / L; n = np.array([-t[1], t[0]], F32)
        pts = [a + t * L * s + n * bend * 6.0 * np.sin(np.pi * s) for s in np.linspace(0, 1, 9)]
        d, al, tot, sg = sd_polyline(u, v, pts, signed=True); s = al / tot
        wk = w * np.sqrt(np.clip(np.sin(np.pi * np.clip(s * .92 + .06, 0, 1)), 0, 1)) * (smoothstep(.08, .18, s))
        wk = wk * np.where(sg > 0, 1.0, .82)
        f = d - wk / 2
        m = f < sd; sd = np.where(m, f, sd); along = np.where(m, al, along); across = np.where(m, d * sg, across)
        quill = np.minimum(quill, d - .7 * smoothstep(1.0, .2, s) - .35)
    return sd, along, across, quill


# ------------------------------------------------------------------------------------------- the stock: walnut under midnight ink
def hand_rub(P, N):
    """0..1 where hands and cheek wear the paint: the grip, the wrist, the comb under the cheek, the fore-end belly."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    grip = smoothstep(-8.0, -28.0, y) * smoothstep(-110.0, -88.0, z) * smoothstep(10.0, -10.0, z)
    wrist = smoothstep(-200.0, -150.0, z) * smoothstep(-30.0, -60.0, z) * .6
    cheek = smoothstep(55.0, 65.0, y) * smoothstep(-350.0, -330.0, z) * smoothstep(-200.0, -240.0, z) * smoothstep(.2, -.6, N[..., 0]) * .35
    fore = smoothstep(260.0, 320.0, z) * smoothstep(440.0, 400.0, z) * smoothstep(12.0, -6.0, y)
    return np.clip(.9 * grip + wrist + cheek + .9 * fore, 0, 1)


def ink_ground(ctx, seed=11):
    """Walnut first, then the ink: brushed on thick, lifted a little by the grain, chipped through to the wood, rubbed off
    as one worn line on every edge and in ragged islands where hands work, grime in the hollows."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    walb, wsm, wh = walnut(P, seed=3)
    walb = walb * .9
    m = fbm(warp(P * .03, 1.0, 1.0, seed=seed, octaves=2), 4, seed=seed + 1); fine = fbm(P * .25, 3, seed=seed + 2)
    col = mix(INK_DEEP, INK, smoothstep(.25, .65, m)); col = mix(col, INK_LIT, .35 * smoothstep(.62, .82, m + .2 * (fine - .5)))
    col = col * (.92 + .1 * (fine - .5))[..., None]
    hr = hand_rub(P, ctx.N)
    col = mix(col, INK_LIT * .9, .45 * hr * smoothstep(.3, .7, fbm(P * .1, 3, seed=seed + 9)))
    rub = hr * smoothstep(.64, .7, fbm(warp(P * .22, 1.0, 1.0, seed=seed + 3, octaves=2), 3, seed=seed + 4) + .35 * smoothstep(.0, .04, ctx.cvx) - .06)
    cov = np.clip(1 - rub, 0, 1)
    alb, smooth, h, c = enamel(walb, wsm, wh, cov, col, ctx, seed + 5, angle=0.0, streak=.6, chip=.15, gloss=.42, thick=.05, wear_edges=1.3,
                               dirt=INK_DIRT, age=np.array([.95, .93, .9], F32))
    polish = hand_rub(P, ctx.N) * (1 - c); smooth = mix(smooth, .62, .6 * polish)
    alb = mix(alb, GRIME, .25 * smoothstep(.6, .85, fbm(P * .05, 3, seed=seed + 6)) * smoothstep(-20.0, -90.0, y))
    d = up(ctx) * smoothstep(.62, .85, fbm(P * .08, 3, seed=seed + 7)) * .1; alb = mix(alb, DUST, d)
    s = scratches(P, .3, seed + 8, px=max(ctx.mm_per_texel)); alb = mix(alb, walb * 1.2, .35 * s * c)
    return alb, smooth, h


def paint_owl(alb, smooth, h, ctx, seed=600):
    """The owl on a butt flank, brushed in layers back to front: far wing, near wing (barred flight feathers, then the
    coverts), breast, golden head, the bone-white face with its tawny ruff, the eye patches, the black eyes, the beak."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .45, .08)
    L = owl_layers(uu, vv)
    if np.all(L['all'] > 8.0) or face.max() == 0: return alb, smooth, h
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.4
    kw = dict(chip=.22, wear_edges=1.0, dirt=BONE_DIRT, age=np.array([.93, .88, .78], F32))
    # flight feathers: golden with dark bars across them, grey-veiled near the tips
    for wing in ('tail', 'near'):
        al, ac, t = L[wing + '_al'], L[wing + '_ac'], L[wing + '_t']
        bars = wing_bars(L, wing)
        col = mix(GOLD, GOLD_LIT, .35 * smoothstep(.4, .9, fbm(np.stack([al * .05, ac * .2], -1), 2, seed=seed + 2)))
        col = mix(col, VEIL, .45 * smoothstep(.55, .95, t)); col = mix(col, BAR, .8 * bars)
        col = col * (1 - .15 * (wing == 'tail'))
        sd = L[wing] + jag * .6
        alb, smooth, h, _ = brushed(alb, smooth, h, sd, al, ac, col, ctx, seed + 3, width=1.8, dry=.8, mask=face, gloss=.45, thick=.04, **kw)
        # a dark shaft line down each feather's middle
        shaft = aa(np.abs(ac) - .55, ctx) * smoothstep(.15, .3, t) * (L[wing] < -1.0) * face
        alb = mix(alb, TAWNY_DEEP, .55 * shaft)
        if wing == 'tail': continue
        cov = L[wing + '_cov'] + jag
        cc = mix(GOLD, TAWNY, .5 * smoothstep(.4, .7, fbm(np.stack([uu * .06, vv * .06], -1), 3, seed=seed + 4)))
        sp, sr, _ = cells(np.stack([uu * .16, vv * .16], -1), seed + 5); spots = np.where(sr > .45, sp, 1.0)
        cc = mix(cc, VEIL, .35 * smoothstep(.45, .7, fbm(np.stack([uu * .1, vv * .1], -1), 2, seed=seed + 6)))
        cc = mix(cc, BONE_LIT, .6 * smoothstep(.15, .1, spots))
        alb, smooth, h, _ = brushed(alb, smooth, h, cov, uu * .8 + vv * .6, -uu * .6 + vv * .8, cc, ctx, seed + 7, width=2.2, dry=.8, mask=face, gloss=.45,
                                    thick=.04, **kw)
    # breast: pale buff, a few dark flecks (>= 1.5 mm)
    fl, fr, _ = cells(np.stack([uu * .22, vv * .22], -1), seed + 8)
    bc = mix(BONE, srgb('#e2c99a'), .5 * smoothstep(-40.0, -80.0, vv)); bc = mix(bc, BAR, .85 * smoothstep(.2, .12, fl) * smoothstep(.5, .7, fr))
    alb, smooth, h, _ = brushed(alb, smooth, h, L['body'] + jag, vv, uu, bc, ctx, seed + 9, width=2.0, dry=.7, mask=face, gloss=.45, thick=.04,
                                sd_dark=L['body'] + 4.0 - (uu - C[0]) * .0, dark=BONE_SHADE, **kw)
    # golden head behind the face, then the face: radial strokes from the beak (the disc's feathering)
    alb, smooth, h, _ = brushed(alb, smooth, h, L['head'] + jag * .7, vv, uu, mix(TAWNY, GOLD, .4), ctx, seed + 10, width=2.0, dry=.7, mask=face, gloss=.45,
                                thick=.04, **kw)
    r = np.hypot(uu - C[0], vv - C[1] + 4.0); th = np.arctan2(vv - C[1] + 4.0, uu - C[0])
    fc = mix(BONE_LIT, BONE, smoothstep(10.0, 30.0, r)); fc = mix(fc, BONE_SHADE, .5 * smoothstep(-6.0, 0.0, -L['face_dark']) * smoothstep(-8.0, -1.0, L['face']))
    alb, smooth, h, cf = brushed(alb, smooth, h, L['face'] + jag * .5, r, th * 18.0, fc, ctx, seed + 11, width=1.6, dry=.6, mask=face, gloss=.5, thick=.045, **kw)
    ruff = smoothstep(-4.5, -2.5, L['face']) * smoothstep(.5, -.5, L['face']) * face
    alb = mix(alb, TAWNY, .7 * ruff)
    for sgn in (-1, 1):
        alb = mix(alb, mix(RUST_EYE, KOHL, .5), .6 * smoothstep(0.0, -6.0, L['patch%+d' % sgn]) * cf)
    alb = mix(alb, TAWNY_DEEP, .35 * aa(L['ridge'] - 1.2, ctx, 2.0) * cf)
    # eyes: flat glossy black (dark over pale goes on as enamel, no streaks), one cold glint each
    alb, smooth, h, ce = enamel(alb, smooth, h, aa(L['eyes'], ctx) * face, EYE, ctx, seed + 12, streak=0.0, chip=.0, gloss=.75, thick=.05, wear_edges=.3,
                                dirt=GRIME, age=np.ones(3, F32))
    alb, smooth, h, ct = enamel(alb, smooth, h, aa(L['tears'] + jag * .15, ctx) * face, EYE * 1.6, ctx, seed + 14, streak=0.0, chip=.1, gloss=.7, thick=.05,
                               wear_edges=.5, dirt=GRIME, age=np.ones(3, F32))
    g = np.maximum(aa(L['glint-1'], ctx), aa(L['glint+1'], ctx)) * ce
    alb = mix(alb, EYE_GLINT * .7, .55 * g)
    # the whole bird gets the gun's grime: a dirty wash in blooms, heavier low down
    gw = smoothstep(.5, .85, fbm(P * .05, 3, seed=seed + 15)) * .3 + .12 * smoothstep(-20.0, -90.0, y)
    alb = mix(alb, BONE_DIRT * .55, gw * smoothstep(2.0, -2.0, L['all']) * face)
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(L['beak'] + jag * .3, ctx) * face, mix(BEAK, BONE_SHADE, smoothstep(-2.0, -12.0, vv - C[1])), ctx, seed + 13,
                               streak=0.0, chip=.05, gloss=.5, thick=.04, wear_edges=.5, dirt=GRIME, age=np.ones(3, F32))
    return alb, smooth, h


def paint_loose(alb, smooth, h, ctx, seed=700):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .35, .06)
    sd, al, ac, quill = loose_feathers(uu, vv)
    if np.all(sd > 6.0): return alb, smooth, h
    bars = smoothstep(.6, .78, np.abs(np.sin((al + .5 * np.abs(ac)) / 11.0 * np.pi))) * smoothstep(14.0, 26.0, al)
    col = mix(GOLD, GOLD_LIT, .3 * smoothstep(.4, .9, fbm(np.stack([al * .05, ac * .2], -1), 2, seed=seed + 1))); col = mix(col, BAR, .75 * bars)
    col = mix(col, BONE, .6 * smoothstep(-1.0, -4.0, -np.abs(ac) + 0.0) * 0)
    alb, smooth, h, c = brushed(alb, smooth, h, sd, al, ac, col, ctx, seed + 2, width=1.6, dry=.9, mask=face, chip=.1, gloss=.45, thick=.04, wear_edges=.7,
                                dirt=BONE_DIRT, age=np.array([.97, .94, .88], F32))
    q = aa(quill, ctx) * face
    alb = mix(alb, BONE, .85 * q)
    return alb, smooth, h


def paint_wood(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = ink_ground(ctx)
    if name.startswith('stock'):
        if z.min() < -110.0: alb, smooth, h = paint_owl(alb, smooth, h, ctx)
        if z.max() > 240.0: alb, smooth, h = paint_loose(alb, smooth, h, ctx)
    # grime packed where the stock meets the action, the bottom metal and the pad
    seat = smoothstep(29.0, 33.0, y) * smoothstep(-40.0, -20.0, z) * smoothstep(250.0, 230.0, z)
    alb = mix(alb, GRIME * .6, .4 * seat)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .8), height=h * .001)


# ------------------------------------------------------------------------------------------- metal
def rust_blue(ctx, seed, tone=BLUED, freckle=1.0):
    """Rust blue: deep blue-black, a faint brown mottle, satin; the sharpest edges rub to dull steel; small rust freckles
    (>= 1.5 mm) gathered in patches and low down; grime in the hollows."""
    P = ctx.P; y = P[..., 1]
    a, s, h = dark_park(ctx, tone, seed)
    m = fbm(P * .04, 3, seed=seed + 1); a = mix(a, a * np.array([1.25, 1.05, .9], F32), .4 * smoothstep(.5, .8, m)); s = np.clip(s + .08, .05, .46)
    k = .3 / max(1.0, max(ctx.mm_per_texel) / .5)                        # freckles stay >= 3 texels across on coarse charts
    sp = fbm((P @ ROT) * k, 2, seed=seed + 2)                               # 3D spots; rotated so the noise lattice's weak z hash cannot streak them
    patch = smoothstep(.55, .78, fbm(P * .02, 3, seed=seed + 3)) + .3 * smoothstep(.0, -1.0, ctx.N[..., 1])
    fr = smoothstep(.74, .8, sp + .08 * np.clip(patch, 0, 1)) * np.clip(patch * 1.5, 0, 1) * freckle
    rc = mix(RUST, RUST_LIT, value(P * 1.5, seed + 4)); a = mix(a, rc, .75 * fr); s = mix(s, .15, fr); h = h + .02 * fr
    return a, s, h


def paint_rec(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = rust_blue(ctx, 101, freckle=.6)
    # hand polish round the handle slot and the bolt release; carbon blown back from the port
    pol = smoothstep(12.0, 16.0, x) * smoothstep(14.0, 4.0, np.abs(y - 47.0)) * smoothstep(-40.0, 0.0, z) * smoothstep(110.0, 80.0, z)
    a = mix(a, STEEL * .3, .35 * pol * smoothstep(.45, .7, fbm(P * .15, 3, seed=102))); s = s + .1 * pol
    port = smoothstep(12.0, 16.0, x) * np.exp(-((z - 100.0) / 22.0) ** 2) * np.exp(-((y - 50.0) / 10.0) ** 2)
    a = mix(a, SOOT, .5 * np.clip(port * 1.5, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=103)))
    return dict(albedo=a, smooth=np.clip(s, .05, .5), height=h * .001)


def paint_rec_in(ctx):
    P = ctx.P; m = fbm(P * .08, 3, seed=41); a = srgb('#101114') * (.8 + .4 * m)[..., None]
    a = mix(a, SOOT, .5 * smoothstep(.4, .75, fbm(P * .12, 3, seed=42)) + .3 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .3, F32), height=np.zeros(m.shape, F32))


def paint_rail(ctx):
    a, s, h = rust_blue(ctx, 111, tone=srgb('#17191d'), freckle=.4); return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel_dark(ctx):
    a, s, h = rust_blue(ctx, 121, tone=srgb('#1d1e22'), freckle=.5); return dict(albedo=a, smooth=s, height=h * .001)


def paint_barrel(ctx):
    """Long rust-blued octagon barrel: freckles of rust low and toward the muzzle, a soft heat tint ahead of the brake."""
    P = ctx.P; z = P[..., 2]
    a, s, h = rust_blue(ctx, 131, freckle=1.0 + .6 * smoothstep(600.0, 930.0, z))
    hp = fbm(P * np.array([.05, .05, .02], F32), 3, seed=132); t = np.clip(smoothstep(820.0, 935.0, z) * (.5 + .9 * (hp - .5)), 0, 1)
    tint = mix(STRAW * .5, HEATBLUE * .8, smoothstep(.3, .7, t)); a = mix(a, tint, .25 * smoothstep(.05, .4, t))
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_brake(ctx):
    P = ctx.P; z = P[..., 2]
    a, s, h = rust_blue(ctx, 141, tone=srgb('#16171a'), freckle=.5)
    soot = smoothstep(.4, .75, fbm(P * .15, 3, seed=142)) * (.5 + .5 * crevice(ctx)) + .6 * smoothstep(1000.0, 1010.0, z)
    a = mix(a, SOOT, .65 * np.clip(soot, 0, 1)); s = s - .1 * np.clip(soot, 0, 1)
    return dict(albedo=a, smooth=np.clip(s, .05, .4), height=h * .001)


def paint_steel(ctx):
    a, s, h = bright_metal(ctx, STEEL * .5, 151, .45, fouling=.3); return dict(albedo=a, smooth=s, height=h)


def paint_boltsteel(ctx):
    """The bolt body: polished steel gone oily and dark, a bright line where it rides the raceway."""
    P = ctx.P; y = P[..., 1]
    a, s, h = bright_metal(ctx, STEEL * .55, 161, .6, fouling=.45)
    ride = smoothstep(4.0, 8.5, np.abs(y - M.BORE_Y) * 0 + P[..., 0]) * .5
    a = mix(a, STEEL * .8, .3 * ride)
    return dict(albedo=a, smooth=s, height=h)


def tarnished_brass(ctx, seed, polish=1.0):
    """Old brass: brown tarnish in patches and hollows, rubbed bright where fingers work (convex, the knob's crown)."""
    P = ctx.P
    a, s, h = bright_metal(ctx, BRASS * .82, seed, .5)
    t = .55 * smoothstep(.35, .8, fbm(P * .12, 3, seed=seed + 1)) + .9 * crevice(ctx) + .25 * smoothstep(.0, -.6, ctx.N[..., 1])
    a = mix(a, TARNISH, .55 * np.clip(t, 0, 1)); s = s - .2 * np.clip(t, 0, 1)
    rub = np.clip(smoothstep(.0, .05, ctx.cvx) * polish, 0, 1); a = mix(a, BRASS * 1.05, .5 * rub); s = mix(s, .7, .6 * rub)
    return a, np.clip(s, .1, .8), h


def paint_brass(ctx):
    a, s, h = tarnished_brass(ctx, 171); return dict(albedo=a, smooth=s, height=h)


def paint_brasspaint(ctx):
    a, s, h = tarnished_brass(ctx, 181, .7); return dict(albedo=a, smooth=s, height=h)


def paint_primer(ctx):
    a, s, h = bright_metal(ctx, NICKEL * .8, 191, .55); return dict(albedo=a, smooth=s, height=h)


def paint_copper(ctx):
    a, s, h = bright_metal(ctx, COPPER * .85, 192, .6); return dict(albedo=a, smooth=s, height=h)


def paint_lips(ctx):
    a, s, h = bright_metal(ctx, STEEL * .45, 193, .4, fouling=.6); return dict(albedo=a, smooth=s, height=h)


def paint_mag(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = rust_blue(ctx, 201, freckle=.7)
    w = edge_wear(ctx, .02, .05, 202); a = mix(a, STEEL * .35, .5 * w); s = s + .1 * w
    return dict(albedo=a, smooth=np.clip(s, .05, .5), height=h * .001)


def paint_stud(ctx):
    P = ctx.P; a, s, h = bright_metal(ctx, NICKEL, 211, .6)
    r = smoothstep(.5, .75, fbm(P * .4, 3, seed=212)) * .5 + .6 * crevice(ctx); a = mix(a, RUST, .6 * np.clip(r, 0, 1))
    return dict(albedo=a, smooth=s, height=h)


def paint_scope(ctx):
    """Worn black scope: satin anodising rubbed to grey aluminium on the edges and the turret crowns, the turret skirts
    knurled (grooves only: no marks or numbers anywhere)."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    a, s, h = anodised(ctx, tone=srgb('#141518'), seed=221, wear=.8, gloss=.36)
    knurl = None
    if name.startswith('turret.top'):
        th = np.arctan2(z - M.TURRET_Z, x); r = np.hypot(x, z - M.TURRET_Z); band = smoothstep(12.2, 12.7, r) * smoothstep(M.SC_Y + 16.0 + 10.6, M.SC_Y + 16.0 + 11.4, y)
        knurl = band * smoothstep(.5, .2, np.abs(frac(th * 48 / (2 * np.pi)) - .5) * 2)
    elif name.startswith('turret.right') or name.startswith('turret.left'):
        th = np.arctan2(y - M.SC_Y, z - M.TURRET_Z); r = np.hypot(y - M.SC_Y, z - M.TURRET_Z); R = 11.4 if 'right' in name else 15.5
        band = smoothstep(R - .5, R - .1, r) * smoothstep(17.0 + 3.5, 17.0 + 5.0, np.abs(x)) * (1 if 'right' in name else 1)
        knurl = band * smoothstep(.5, .2, np.abs(frac(th * (44 if 'right' in name else 56) / (2 * np.pi)) - .5) * 2)
    if knurl is not None:
        h = h - .08 * knurl; a = a * (1 - .35 * knurl)[..., None]
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_ringsteel(ctx):
    a, s, h = rust_blue(ctx, 231, tone=srgb('#18191c'), freckle=.3); return dict(albedo=a, smooth=s, height=h * .001)


def paint_glass(ctx):
    """Dark coated glass: a violet-green bloom toward the rim, a faint smudge; nothing drawn on it."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; r = np.hypot(x, y - M.SC_Y)
    rim = smoothstep(10.0, 26.0, r); a = mix(GLASS, GLASS_COAT, .55 * rim)
    smudge = smoothstep(.55, .8, fbm(P * .15, 3, seed=241)); a = mix(a, DUST * .4, .25 * smudge)
    return dict(albedo=a.astype(F32), smooth=(.92 - .3 * smudge).astype(F32), height=np.zeros(r.shape, F32))


def paint_rubber(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=61); a = RUBBER * (.85 + .3 * m)[..., None]
    a = mix(a, GRIME * .8, .5 * smoothstep(.55, .8, fbm(P * .05, 3, seed=62)) + .3 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .18, F32), height=(.01 * (value(P * 3, 63) - .5)).astype(F32) * .001)


def paint_leather(ctx):
    """Black leather: a fine pebble grain, creases, the edges and the cheek face scuffed brown."""
    P = ctx.P; d, rnd = cells3(P * 1.4, ctx.N, 251); grain = smoothstep(.1, .45, d)
    m = fbm(P * .08, 3, seed=252); a = LEATHER * (.85 + .25 * m + .1 * (grain - .5))[..., None]; h = .02 * grain
    w = edge_wear(ctx, .02, .06, 253) + .5 * smoothstep(.6, .85, fbm(P * .1, 3, seed=254)) * smoothstep(.2, .9, np.abs(ctx.N[..., 0]))
    a = mix(a, LEATHER_SCUFF, .6 * np.clip(w, 0, 1)); s = .32 - .1 * np.clip(w, 0, 1) + .05 * grain
    crease = smoothstep(.62, .7, fbm(np.stack([P[..., 2] * .25, P[..., 1] * .05, P[..., 0] * .05], -1), 3, seed=255)); a = a * (1 - .3 * crease)[..., None]; h = h - .03 * crease
    return dict(albedo=a.astype(F32), smooth=np.clip(s, .05, .6).astype(F32), height=(h * .001).astype(F32))


def paint_horn(ctx):
    P = ctx.P; m = fbm(np.stack([P[..., 0] * .3, P[..., 1] * .03, P[..., 2] * .3], -1), 4, seed=261)
    a = mix(HORN, HORN_AMBER, .5 * smoothstep(.5, .8, m)); w = edge_wear(ctx, .02, .05, 262); a = mix(a, HORN_AMBER * 1.4, .5 * w)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .55, F32), height=np.zeros(m.shape, F32))


def paint_spacer(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=271); a = SPACER * (.85 + .2 * m)[..., None]; a = mix(a, BONE_DIRT, .4 * crevice(ctx) + .3 * smoothstep(.55, .8, m))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .4, F32), height=np.zeros(m.shape, F32))


PAINTERS = dict(wood=paint_wood, rec=paint_rec, rec_in=paint_rec_in, cavity=paint_cavity, rail=paint_rail, steel=paint_steel, steel_dark=paint_steel_dark,
                barrel=paint_barrel, brake=paint_brake, boltsteel=paint_boltsteel, brass=paint_brass, brasspaint=paint_brasspaint, primer=paint_primer,
                copper=paint_copper, lips=paint_lips, mag=paint_mag, stud=paint_stud, scope=paint_scope, ringsteel=paint_ringsteel, glass=paint_glass,
                rubber=paint_rubber, leather=paint_leather, horn=paint_horn, spacer=paint_spacer)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


# ------------------------------------------------------------------------------------------- flat design check
def design_preview(path, scale=3):
    """Flat sketch before any bake: the stock's right flank (z, y) in the ink with the owl and the loose feathers inside
    the stock outline, and the same resampled to the pixels a Quest 3 gives the 1.39 m gun at 3, 6 and 10 m."""
    from PIL import Image
    def to_img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    bg = np.array([.30, .32, .36], F32) ** 2.2
    zs = np.arange(-380.0, 480.0, 1 / scale, dtype=F32); ys = np.arange(80.0, -115.0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    im = np.zeros(Z.shape + (3,), F32) + INK
    L = owl_layers(Z, Y)
    for wing in ('tail', 'near'):
        col = mix(mix(GOLD, VEIL, .45 * smoothstep(.55, .95, L[wing + '_t'])), BAR, .8 * wing_bars(L, wing))
        im = np.where((L[wing] < 0)[..., None], col, im)
    im[L['near_cov'] < 0] = GOLD
    im[L['body'] < 0] = BONE; im[L['head'] < 0] = mix(TAWNY, GOLD, .4); im[L['face'] < 0] = BONE_LIT
    im[(L['face'] < 0) & (L['face'] > -3.5)] = TAWNY
    im[L['eyes'] < 0] = EYE; im[L['tears'] < 0] = EYE; im[(L['glint-1'] < 0) | (L['glint+1'] < 0)] = EYE_GLINT; im[L['beak'] < 0] = BEAK
    sd, al, ac, q = loose_feathers(Z, Y)
    lb = smoothstep(.6, .78, np.abs(np.sin((al + .5 * np.abs(ac)) / 11.0 * np.pi))) * smoothstep(14.0, 26.0, al)
    im = np.where((sd < 0)[..., None], mix(GOLD, BAR, .75 * lb), im); im[q < 0] = BONE
    ins = sd_polygon(Z, Y, M.stock_outline()) < 0
    im[~ins] = bg
    side = to_img(im)
    dist = []
    for metres in (3.0, 6.0, 10.0):
        px = 2 * np.degrees(np.arctan(1.395 / 2 / metres)) * 25.0; k = px / 1395.0 / scale
        sm = side.resize((max(1, round(side.width * k)), max(1, round(side.height * k))), Image.LANCZOS)
        upk = max(1, int(side.width / 3.2 / sm.width)); dist.append(sm.resize((sm.width * upk, sm.height * upk), Image.NEAREST))
    W = side.width; H = side.height + max(d.height for d in dist) + 40
    out = Image.new('RGB', (W, H), (20, 20, 22)); out.paste(side, (0, 0)); xo = 0
    for d in dist: out.paste(d, (xo, side.height + 20)); xo += d.width + 20
    out.save(path)
    return path


if __name__ == '__main__':
    import sys
    print(design_preview(sys.argv[1]))
