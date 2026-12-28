"""UNDERTOW paint for the M1014: the drowned kraken. Every finish and motif is a procedure of the texel's model position
(mm), normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

A shotgun that came back up from the sea bed. Stock and fore-end in bottle-green-black boat enamel over wood bleached
to grey driftwood, chipped and rubbed through wherever hands and edges work it. On each butt flank a bone-white kraken
in profile: a heavy mantle up the butt, one amber eye with a bar pupil, five arms reaching forward along the stock and
curling, oxblood suckers along their inner sides. One loose arm winds along each fore-end flank.

The steel is black and salt-bloomed (pale mineral crust in the hollows and low down, rust freckles). The receiver
carries raised steel side plates engraved in deep relief: tentacle scrolls with sucker pearls on a blackened,
stippled ground, inside a rope border; the relief is rubbed bright by handling. The left plate's front panel holds a
kraken's eye with a bronze-inlaid iris and a bar pupil, ringed with pearls. Cast bronze (the tentacle band and its
tentacle, the magazine cap, the guard, the trigger, the grip cap, the charging knob) has a brown patina with
verdigris in the hollows, rubbed to bright metal where hands touch.

Matte black finishes are dielectric (fine/PROCEDURE.md); the engraved plates, bronze, the bolt and bright steel are metal.
"""
import numpy as np
from scipy.ndimage import distance_transform_edt
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from fine.paint_dt11 import walnut
from fine import engrave as E
from . import m1014_model as M
from .mk18_paint import (F32, sd_circle, sd_polyline, sd_polygon, sd_segment, smin, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         bright_metal, paint_cavity, frac, GRIME, SOOT, STEEL, BRASS, DUST)
from .px4_paint import dark_park

# ------------------------------------------------------------------------------------------- palette (linear)
SEA = srgb('#16231e'); SEA_LIT = srgb('#24382f'); SEA_DEEP = srgb('#0b1310'); SEA_DIRT = srgb('#1a1c16')
BONE = srgb('#d9d0b4'); BONE_SHADE = srgb('#8a8768'); BONE_LIT = srgb('#ece5cf'); BONE_DIRT = srgb('#575843')
OXBLOOD = srgb('#5c1716'); OXBLOOD_DEEP = srgb('#2e0a0b'); KOHL = srgb('#1c1a16')
AMBER = srgb('#c98216'); AMBER_LIT = srgb('#f2b64a'); AMBER_DEEP = srgb('#6e3a08'); PUPIL = srgb('#070606'); GLINT = srgb('#e8e4d6')
BLACKSTEEL = srgb('#17191b'); SALT = srgb('#aaa99d'); RUST = srgb('#4a2612'); RUST_LIT = srgb('#7b4020'); PIT = srgb('#0c0a09')
BRONZE = srgb('#9a6e3e'); BRONZE_LIT = srgb('#c79a62'); PATINA = srgb('#33261a'); VERDIGRIS = srgb('#4b8a70'); VERD_DEEP = srgb('#2a5446')
BRIGHT = np.array([.42, .42, .41], F32)                 # relief rubbed to bare steel
GROUND = np.array([.018, .017, .016], F32)              # blackened engraving ground
INLAY = srgb('#b98a4c')                                 # bronze wire / inlay
HULL = srgb('#4a1414'); RUBBER = srgb('#0f0f10'); SPACER = srgb('#cfc6ab')

METAL = {'plate', 'steel', 'boltsteel', 'bronze', 'brass'}

_q = np.array([[.36, .48, -.8], [-.8, .6, 0.0], [.48, .64, .6]]); ROT = np.linalg.qr(_q)[0].astype(F32)


def metallic(chart):
    return 1.0 if chart.material in METAL else 0.0


def cells3(P, N, seed):
    """Worley cells on the plane the surface faces (fine.noise.cells is 2D)."""
    ax = np.argmax(np.abs(N), -1)
    out = [cells(np.stack([P[..., a], P[..., b]], -1), seed + k) for k, (a, b) in enumerate(((1, 2), (0, 2), (0, 1)))]
    d = np.choose(ax, [o[0] for o in out]); r = np.choose(ax, [o[1] for o in out])
    return d.astype(F32), r.astype(F32)


def open_spline(ctrl, n=12):
    """Open Catmull-Rom through the control points."""
    p = np.asarray(ctrl, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(p[-2]); return np.array(out, F32)


def curl_path(pts, dirn, R0, turns, m=48):
    """Continue a path into a tightening curl (dirn +1 turns left / counter-clockwise)."""
    h = pts[-1] - pts[-2]; ang = float(np.arctan2(h[1], h[0])); pos = pts[-1].astype(float); total = turns * 2 * np.pi; out = []
    for k in range(1, m + 1):
        R = R0 * (1 - .72 * k / m); ang += dirn * total / m; pos = pos + R * total / m * np.array([np.cos(ang), np.sin(ang)]); out.append(pos.copy())
    return np.vstack([pts, np.array(out, F32)]).astype(F32)


# ------------------------------------------------------------------------------------------- the kraken (design space: u = z, v = y, mm)
MANTLE = dict(c=(-372.0, 38.0), axis=(-.6, .8), a=38.0, b=25.0)
HEAD = dict(c=(-345.0, 6.0), r=21.0)
EYE_C = (-341.0, 10.0)
ARMS = [  # control points, (root width, tip width) mm, curl (direction, radius, turns)
    dict(ctrl=[(-338.0, 10.0), (-305.0, 26.0), (-268.0, 30.0), (-232.0, 42.0), (-196.0, 46.0), (-170.0, 57.0)], w=(19.0, 3.0), curl=(1, 9.0, 1.3)),
    dict(ctrl=[(-330.0, -4.0), (-292.0, 2.0), (-252.0, -2.0), (-212.0, 8.0), (-170.0, 6.0), (-132.0, 16.0), (-102.0, 26.0)], w=(18.0, 2.8), curl=(-1, 9.0, 1.4)),
    dict(ctrl=[(-334.0, -16.0), (-306.0, -34.0), (-276.0, -36.0), (-252.0, -26.0)], w=(15.0, 3.0), curl=(1, 7.0, 1.3)),
    dict(ctrl=[(-352.0, -22.0), (-356.0, -48.0), (-372.0, -66.0), (-396.0, -74.0)], w=(15.0, 3.0), curl=(-1, 7.0, 1.25)),
    dict(ctrl=[(-368.0, -6.0), (-390.0, -20.0), (-404.0, -32.0)], w=(12.0, 3.0), curl=(1, 6.0, 1.2)),
]
FORE_ARM = dict(ctrl=[(236.0, 36.0), (280.0, 26.0), (330.0, 30.0), (380.0, 24.0), (425.0, 33.0), (454.0, 43.0)], w=(17.0, 3.4), curl=(1, 7.5, 1.3))


def _arm(spec):
    p = curl_path(open_spline(spec['ctrl'], 12), *spec['curl'])
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; L = s[-1]
    w0, w1 = spec['w']; w = w0 + (w1 - w0) * (s / L) ** .8
    q = np.r_[0, np.cumsum(seg / (.46 * .5 * (w[1:] + w[:-1])))]           # sucker index: one per 0.46 w along the arm
    return dict(path=p, s=s, L=L, w=w, q=q, side=float(spec['curl'][0]))


_ARMS = [_arm(a) for a in ARMS]; _FORE = _arm(FORE_ARM)


def _ellipse_sd(u, v, c, axis, a, b):
    ax = np.asarray(axis, float) / np.hypot(*axis); du, dv = u - c[0], v - c[1]
    p = du * ax[0] + dv * ax[1]; q = -du * ax[1] + dv * ax[0]; k = np.hypot(p / a, q / b)
    return ((k - 1) * min(a, b)).astype(F32)


def arms_field(u, v, arms):
    """Nearest arm: signed distance, arc length, across (+ left), local width, sucker distance and radial coordinate."""
    sd = np.full(u.shape, 1e9, F32); out = {k: np.zeros(u.shape, F32) for k in ('al', 'ac', 'w', 't', 'suck', 'sr', 'side')}
    out['suck'] += 1e9
    for A in arms:
        d, al, tot, sg = sd_polyline(u, v, A['path'], signed=True)
        w = np.interp(al, A['s'], A['w']).astype(F32); f = d - w / 2
        m = f < sd
        if not m.any(): continue
        q = np.interp(al, A['s'], A['q']); fq = frac(q) - .5; rs = .2 * w; off = A['side'] * .25 * w; ac = d * sg
        ds = np.hypot(fq * .46 * w, ac - off) - rs
        t = al / tot; ds = np.where((t > .1) & (t < .93), ds, 1e9)
        sd = np.where(m, f, sd)
        for k, val in (('al', al), ('ac', ac), ('w', w), ('t', t), ('suck', ds), ('sr', np.hypot(fq * .46 * w, ac - off) / np.maximum(rs, 1e-3)),
                       ('side', np.full(u.shape, A['side'], F32))):
            out[k] = np.where(m, val, out[k]).astype(F32)
    out['sd'] = sd
    return out


def eye_layers(u, v, c, s=1.0):
    """A kraken's eye at c: a lens between two discs (the lids), an iris, a bar pupil. s scales it."""
    cx, cy = c
    lids = np.maximum(sd_circle(u, v, cx, cy - 9.0 * s, 17.0 * s), sd_circle(u, v, cx, cy + 11.0 * s, 17.0 * s))
    iris = sd_circle(u, v, cx + .5 * s, cy + .8 * s, 7.6 * s)
    du, dv = np.abs(u - cx - .5 * s) - 4.4 * s, np.abs(v - cy - .6 * s) - 1.3 * s
    pupil = (np.hypot(np.maximum(du, 0), np.maximum(dv, 0)) + np.minimum(np.maximum(du, dv), 0) - .5 * s).astype(F32)
    glint = sd_circle(u, v, cx - 2.6 * s, cy + 4.0 * s, 1.1 * s)
    return dict(lids=lids.astype(F32), iris=np.maximum(iris, lids).astype(F32), pupil=np.maximum(pupil, lids), glint=glint.astype(F32))


def kraken_layers(u, v):
    L = arms_field(u, v, _ARMS)
    mantle = _ellipse_sd(u, v, MANTLE['c'], MANTLE['axis'], MANTLE['a'], MANTLE['b'])
    head = sd_circle(u, v, HEAD['c'][0], HEAD['c'][1], HEAD['r'])
    L['head'] = smin(mantle, head, 9.0); L['mantle'] = mantle
    L['body'] = smin(L['head'], L['sd'], 6.0)
    L.update(eye_layers(u, v, EYE_C, .95))
    return L


# ------------------------------------------------------------------------------------------- wood: driftwood under bottle-green boat enamel
def hand_rub(P, N):
    """0..1 where hands and cheek wear the paint: the grip, the wrist, the comb under the cheek, the fore-end belly."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    grip = smoothstep(-6.0, -24.0, y) * smoothstep(-115.0, -95.0, z) * smoothstep(5.0, -15.0, z)
    wrist = smoothstep(-175.0, -130.0, z) * smoothstep(-40.0, -75.0, z) * .6
    cheek = smoothstep(70.0, 80.0, y) * smoothstep(-340.0, -320.0, z) * smoothstep(-190.0, -230.0, z) * .25
    fore = smoothstep(270.0, 320.0, z) * smoothstep(450.0, 410.0, z) * smoothstep(26.0, 6.0, y)
    return np.clip(.9 * grip + wrist + cheek + .9 * fore, 0, 1)


def driftwood(P, seed=3):
    """Walnut bleached grey by salt water: the figure survives as darker lines, the grain is raised."""
    walb, wsm, wh = walnut(P, seed=seed, figure=.7)
    lum = walb.mean(-1, keepdims=True); grey = lum * np.array([1.0, .99, .93], F32) * 1.1 + .01
    alb = mix(walb, grey, .78); return alb.astype(F32), (wsm * .55).astype(F32), (wh * 1.3).astype(F32)


def sea_ground(ctx, seed=11):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    walb, wsm, wh = driftwood(P)
    m = fbm(warp(P * .03, 1.0, 1.0, seed=seed, octaves=2), 4, seed=seed + 1); fine = fbm(P * .25, 3, seed=seed + 2)
    col = mix(SEA_DEEP, SEA, smoothstep(.25, .65, m)); col = mix(col, SEA_LIT, .35 * smoothstep(.62, .82, m + .2 * (fine - .5)))
    col = col * (.92 + .1 * (fine - .5))[..., None]
    hr = hand_rub(P, ctx.N)
    col = mix(col, SEA_LIT * .9, .45 * hr * smoothstep(.3, .7, fbm(P * .1, 3, seed=seed + 9)))
    rub = hr * smoothstep(.63, .7, fbm(warp(P * .08, 1.0, 1.0, seed=seed + 3, octaves=2), 3, seed=seed + 4) + .3 * smoothstep(.0, .04, ctx.cvx) - .05)
    cov = np.clip(1 - rub, 0, 1)
    alb, smooth, h, c = enamel(walb, wsm, wh, cov, col, ctx, seed + 5, angle=0.0, streak=.6, chip=.06, gloss=.4, thick=.05, wear_edges=1.4,
                               dirt=SEA_DIRT, age=np.array([.95, .96, .92], F32))
    polish = hr * (1 - c); smooth = mix(smooth, .5, .6 * polish)
    # salt: a pale bloom dried in the low hollows and along the bottom edges
    salt = (.5 * crevice(ctx) + .3 * smoothstep(.0, -.7, ctx.N[..., 1])) * smoothstep(.55, .8, fbm(P * .06, 3, seed=seed + 6))
    alb = mix(alb, SALT * .7, .35 * np.clip(salt, 0, 1)); smooth = smooth - .15 * np.clip(salt, 0, 1)
    d = up(ctx) * smoothstep(.62, .85, fbm(P * .08, 3, seed=seed + 7)) * .1; alb = mix(alb, DUST, d)
    s = scratches(P, .3, seed + 8, px=max(ctx.mm_per_texel)); alb = mix(alb, walb, .4 * s * c)
    return alb, smooth, h


def paint_kraken(alb, smooth, h, ctx, seed=600):
    """The kraken on a butt flank, brushed: the bone-white body with a shadow under every form, mottled skin, oxblood
    suckers with pale rims along the arms' inner sides, the amber eye with its bar pupil and a heavy brow."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .45, .08)
    L = kraken_layers(uu, vv)
    if np.all(L['body'] > 8.0) or face.max() == 0: return alb, smooth, h
    Ld = kraken_layers(uu, vv - 3.8)                                       # the shape moved toward the light: shadow side
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.2
    kw = dict(chip=.24, wear_edges=1.0, dirt=BONE_DIRT, age=np.array([.93, .92, .84], F32))
    # skin: bone with a grey-green mottle, darker towards the arm tips, pale on the crown of the mantle
    col = mix(BONE, BONE_LIT, .5 * smoothstep(-5.0, -25.0, L['mantle']))
    col = mix(col, BONE_SHADE, .35 * smoothstep(.5, .95, L['t']) * (L['head'] > 2.0))
    sp2, sr2, _ = cells(np.stack([uu * .22, vv * .22], -1), seed + 4)
    mot = fbm(warp(np.stack([uu * .07, vv * .07], -1), .8, 1.0, seed=seed + 5, octaves=2), 4, seed=seed + 6)
    col = mix(col, BONE_SHADE * .8, .55 * smoothstep(.55, .7, mot))
    col = mix(col, BONE_SHADE * .6, .5 * smoothstep(.2, .1, sp2) * smoothstep(.6, .75, sr2))
    col = mix(col, BONE_SHADE * .8, .35 * smoothstep(1.2, .3, np.abs(L['mantle'] + 8.0)) * smoothstep(MANTLE['c'][1] + 10.0, MANTLE['c'][1] - 20.0, vv) * (L['mantle'] < 0))
    col = mix(col, BONE_SHADE * .8, .25 * smoothstep(1.0, .3, np.abs(L['mantle'] + 15.0)) * smoothstep(MANTLE['c'][1] + 4.0, MANTLE['c'][1] - 24.0, vv) * (L['mantle'] < 0))
    along = np.where(L['head'] < 0, vv, L['al']); across = np.where(L['head'] < 0, uu, L['ac'])
    alb, smooth, h, cb = brushed(alb, smooth, h, L['body'] + jag, along, across, col, ctx, seed + 3, width=2.0, dry=.75, mask=face, gloss=.45,
                                 thick=.045, **kw)
    # shadow crescent under each form (where the body is but the lifted body is not), laid on as a thin glaze
    shadow = smoothstep(-.5, 1.5, Ld['body'] + jag * .5) * smoothstep(.5, -1.0, L['body']) * cb
    alb = mix(alb, BONE_SHADE * .75, .7 * shadow)
    # an inked contour just inside the edge, as a tattoo flash has
    ink = smoothstep(-1.6, -.9, L['body'] + jag) * smoothstep(.3, -.2, L['body'] + jag) * cb
    alb = mix(alb, KOHL, .7 * ink)
    # the mantle's edge where it overlaps the arms: a dark line so the head reads in front
    rim = smoothstep(1.6, .4, np.abs(L['head'] + .6)) * smoothstep(-1.0, 2.0, L['sd'] * -1.0) * cb
    alb = mix(alb, KOHL, .12 * rim)
    # tattoo dotwork in the shade: dots on a jittered grid, bigger the deeper the shade, gone on the lit side
    L9 = arms_field(uu, vv - 9.0, _ARMS)['sd']; L9 = smin(smin(_ellipse_sd(uu, vv - 9.0, MANTLE['c'], MANTLE['axis'], MANTLE['a'], MANTLE['b']),
                                                         sd_circle(uu, vv - 9.0, HEAD['c'][0], HEAD['c'][1], HEAD['r']), 9.0), L9, 6.0)
    shade = np.clip(smoothstep(-3.0, 7.0, L9) * smoothstep(1.0, -2.0, L['body']), 0, 1)
    dd, dr, _ = cells(np.stack([uu * .55, vv * .55], -1), seed + 20, jitter=.7)
    dots = smoothstep(.05, -.05, dd - (.1 + .32 * shade)) * smoothstep(.05, .2, shade) * cb
    alb = mix(alb, BONE_SHADE * .45, .8 * dots)
    # suckers: oxblood cups, pale rims, a dark pit
    sk = (L['suck'] + jag * .15) * 1.0; cup = aa(sk, ctx) * cb * (L['head'] > 1.0)
    alb = mix(alb, mix(OXBLOOD, OXBLOOD_DEEP, smoothstep(.2, .7, 1 - L['sr'])), .9 * cup * smoothstep(.95, .7, L['sr']))
    alb = mix(alb, BONE_LIT, .55 * cup * smoothstep(.72, .9, L['sr'])); h = h + .02 * cup * smoothstep(.6, .95, L['sr'])
    alb = mix(alb, OXBLOOD_DEEP * .6, .8 * cup * smoothstep(.32, .2, L['sr']))
    # the eye: socket ring, amber iris, bar pupil, glint, heavy brow over it
    sock = smoothstep(5.0, 0.0, L['lids']) * smoothstep(-1.0, .5, L['lids']) * cb
    alb = mix(alb, BONE_SHADE * .7, .6 * sock * smoothstep(EYE_C[1] + 2.0, EYE_C[1] - 6.0, vv))
    alb, smooth, h, ce = enamel(alb, smooth, h, aa(L['lids'] + jag * .2, ctx) * face, KOHL, ctx, seed + 12, streak=0.0, chip=.0, gloss=.6, thick=.05,
                                wear_edges=.3, dirt=GRIME, age=np.ones(3, F32))
    r = np.hypot(uu - EYE_C[0], vv - EYE_C[1]); ic = mix(AMBER_LIT, AMBER, smoothstep(1.5, 5.5, r)); ic = mix(ic, AMBER_DEEP, smoothstep(4.5, 6.0, r))
    th = np.arctan2(vv - EYE_C[1], uu - EYE_C[0]); fib = smoothstep(.55, .9, value(np.stack([th * 9.0, r * .4], -1), seed + 13))
    ic = mix(ic, AMBER_DEEP, .35 * fib)
    alb, smooth, h, ci = enamel(alb, smooth, h, aa(L['iris'], ctx) * face, ic, ctx, seed + 14, streak=0.0, chip=.05, gloss=.7, thick=.05, wear_edges=.3,
                                dirt=GRIME, age=np.ones(3, F32))
    alb, smooth, h, cp = enamel(alb, smooth, h, aa(L['pupil'], ctx) * face, PUPIL, ctx, seed + 15, streak=0.0, chip=.0, gloss=.8, thick=.05, wear_edges=.2,
                                dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, GLINT * .8, .7 * aa(L['glint'], ctx) * face)
    brow = smoothstep(2.2, .6, np.abs(L['lids'] - 1.4)) * smoothstep(EYE_C[1] + 1.0, EYE_C[1] + 6.0, vv) * cb
    alb = mix(alb, KOHL, .7 * brow)
    # the sea's grime over the whole animal: a dirty wash in blooms, heavier low down, and salt in the hollows
    gw = smoothstep(.5, .85, fbm(P * .05, 3, seed=seed + 16)) * .28 + .12 * smoothstep(-20.0, -90.0, y)
    alb = mix(alb, BONE_DIRT * .55, gw * cb)
    return alb, smooth, h


def paint_fore_arm(alb, smooth, h, ctx, seed=700):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.4, .65, np.abs(ctx.N[..., 0]))
    uu, vv = hand(z, y, seed + int(x.mean() > 0), .35, .06)
    L = arms_field(uu, vv, [_FORE])
    if np.all(L['sd'] > 6.0): return alb, smooth, h
    Ld = arms_field(uu, vv - 3.2, [_FORE])
    jag = (fbm(np.stack([uu * .3, vv * .3], -1), 3, seed=seed + 1) - .5) * 1.0
    col = mix(BONE, BONE_SHADE, .35 * smoothstep(.55, .95, L['t']))
    alb, smooth, h, cb = brushed(alb, smooth, h, L['sd'] + jag, L['al'], L['ac'], col, ctx, seed + 2, width=1.8, dry=.8, mask=face, chip=.22, gloss=.45,
                                 thick=.045, wear_edges=1.0, dirt=BONE_DIRT, age=np.array([.93, .92, .84], F32))
    shadow = smoothstep(-.5, 1.5, Ld['sd'] + jag * .5) * smoothstep(.5, -1.0, L['sd']) * cb
    alb = mix(alb, BONE_SHADE * .75, .7 * shadow)
    ink = smoothstep(-1.4, -.8, L['sd'] + jag) * smoothstep(.3, -.2, L['sd'] + jag) * cb; alb = mix(alb, KOHL, .7 * ink)
    cup = aa(L['suck'] + jag * .15, ctx) * cb
    alb = mix(alb, mix(OXBLOOD, OXBLOOD_DEEP, smoothstep(.2, .7, 1 - L['sr'])), .9 * cup * smoothstep(.95, .7, L['sr']))
    alb = mix(alb, BONE_LIT, .55 * cup * smoothstep(.72, .9, L['sr'])); alb = mix(alb, OXBLOOD_DEEP * .6, .8 * cup * smoothstep(.32, .2, L['sr']))
    gw = smoothstep(.5, .85, fbm(P * .05, 3, seed=seed + 3)) * .28; alb = mix(alb, BONE_DIRT * .55, gw * cb)
    return alb, smooth, h


def paint_wood(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = sea_ground(ctx)
    if name.startswith('stock'): alb, smooth, h = paint_kraken(alb, smooth, h, ctx)
    if name.startswith('fore'): alb, smooth, h = paint_fore_arm(alb, smooth, h, ctx)
    seat = smoothstep(14.0, 20.0, y) * smoothstep(-70.0, -55.0, z) * smoothstep(250.0, 240.0, z) * name.startswith('grip')
    alb = mix(alb, GRIME * .6, .3 * seat)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .75), height=h * .001)


# ------------------------------------------------------------------------------------------- black salt-bloomed steel
def black_steel(ctx, seed, tone=BLACKSTEEL, salt=1.0, freckle=1.0):
    """Black oxide gone dull in sea water: a faint brown mottle, salt crust in the hollows and on the undersides,
    rust freckles (>= 3 texels) gathered in patches and low down, the sharpest edges rubbed to dull steel."""
    P = ctx.P
    a, s, h = dark_park(ctx, tone, seed)
    m = fbm(P * .04, 3, seed=seed + 1); a = mix(a, a * np.array([1.25, 1.08, .92], F32), .4 * smoothstep(.5, .8, m)); s = np.clip(s - .02, .05, .4)
    k = .3 / max(1.0, max(ctx.mm_per_texel) / .5)
    sp = fbm((P @ ROT) * k, 2, seed=seed + 2)
    patch = smoothstep(.55, .78, fbm(P * .02, 3, seed=seed + 3)) + .3 * smoothstep(.0, -1.0, ctx.N[..., 1])
    fr = smoothstep(.77, .81, sp + .07 * np.clip(patch, 0, 1)) * np.clip(patch * 1.5, 0, 1) * freckle
    halo = smoothstep(.72, .77, sp + .07 * np.clip(patch, 0, 1)) * np.clip(patch * 1.5, 0, 1) * freckle * (1 - fr)
    rc = mix(RUST, RUST_LIT, .6 * value(P * 1.5, seed + 4)); a = mix(a, PIT, .35 * halo); a = mix(a, rc, .6 * fr); s = mix(s, .15, fr); h = h + .02 * fr - .01 * halo
    # salt: crust packed into the hollows and corners, a thin dry bloom on the undersides, broken by a fine grain
    grain = fbm((P @ ROT) * (.45 / max(1.0, max(ctx.mm_per_texel) / .35)), 3, seed=seed + 5); broad = smoothstep(.4, .7, fbm(P * .03, 2, seed=seed + 7))
    bloom = .8 * crevice(ctx) * smoothstep(.35, .55, grain) + .5 * smoothstep(.0, -.8, ctx.N[..., 1]) * broad * smoothstep(.5, .65, grain)
    bloom = np.clip(bloom, 0, 1) * salt
    a = mix(a, SALT * (.5 + .3 * value(P * 2.0, seed + 6))[..., None], .45 * bloom); s = mix(s, .1, bloom); h = h + .015 * bloom
    return a.astype(F32), s.astype(F32), h.astype(F32)


TOP_O = (-70.0, -12.0)                      # canvas origin (z, x) of the engraved panel on the receiver top behind the rail
_top = {}


def top_canvas():
    if 'cv' in _top: return _top['cv']
    cv = E.Canvas(110.0, 24.0, PPM); X, Y = cv.grid()
    poly = E.rect_path(4.0 - 0.0, 2.2, 104.0, 21.8, 4.0); mask = E.polygon_mask(cv, poly); edge = distance_transform_edt(mask) / cv.ppm
    band = np.where(mask, .7 - np.abs(edge - 1.9), -1e3).astype(np.float32); cv.inside = np.maximum(cv.inside, band)
    rope = np.abs(frac((X + Y) / 2.4) - .5) * 2.4 / 1.414
    cv.cut = np.maximum(cv.cut, np.clip((.2 - rope) * cv.ppm / 1.2 + .5, 0, 1) * np.clip(band / .25, 0, 1))
    panel = edge > 3.6; cv.fill(panel, 'panel')
    tentacle_field(cv, panel, r_max=7.5, r_min=1.6, seed=41)
    _top['cv'] = cv; return cv


def engrave_dielectric(a, s, h, P, layers, seed):
    """Engraving on the black (dielectric) receiver: the relief rubbed to a pale steel grey, the ground blackened."""
    relief, cut, gold, ground = layers; stipple = value(P * 7.0, seed)
    rubbed = np.clip(.35 + .7 * smoothstep(.3, .7, fbm(P * .05, 3, seed=seed + 1)), 0, 1)
    a = mix(a, BRIGHT * .75 * (.85 + .3 * fbm(P * .3, 3, seed=seed + 2))[..., None], relief * rubbed); s = mix(s, .55, relief * rubbed)
    a = mix(a, GROUND * (1 + 1.4 * stipple)[..., None], ground * .95); s = mix(s, .2, ground)
    a = a * (1 - .72 * cut)[..., None]; h = h + .2 * relief - .07 * cut - ground * (.04 + .03 * stipple)
    return a, s, h


def paint_rec(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    a, s, h = black_steel(ctx, 101, freckle=.6, salt=.8)
    if name == 'rec.f2' and z.min() < 40.0:
        up_ = smoothstep(.7, .9, ctx.N[..., 1]); lay = [L * up_ for L in top_canvas().at(z - TOP_O[0], x - TOP_O[1])]
        a, s, h = engrave_dielectric(a, s, h, P, lay, 401)
    if name in ('rec.f1', 'rec.f3'):                                     # a row of pearls down each top chamfer
        across = (-(np.abs(x) - 18.0) + (y - 92.5)) * .7071
        q = frac((z + 2.0) / 5.0) - .5; d = np.hypot(q * 5.0, across) / 1.45
        on = smoothstep(-66.0, -62.0, z) * smoothstep(232.0, 228.0, z) * smoothstep(.3, .5, np.minimum(np.abs(ctx.N[..., 0]), ctx.N[..., 1]))
        pearl = smoothstep(1.0, .8, d) * on; dome = np.sqrt(np.clip(1 - d * d, 0, 1)) * on
        ring = smoothstep(1.25, 1.05, d) * smoothstep(.85, 1.05, d) * on
        a = mix(a, BRIGHT * .5 * (.6 + .5 * dome)[..., None], pearl * .9); s = mix(s, .55, pearl); h = h + .25 * dome - .05 * ring
        a = a * (1 - .6 * ring)[..., None]
    # hand polish along the handle slot; carbon blown back from the port
    pol = smoothstep(18.0, 21.5, x) * smoothstep(14.0, 4.0, np.abs(y - 45.0)) * smoothstep(-20.0, 0.0, z) * smoothstep(125.0, 100.0, z)
    a = mix(a, STEEL * .3, .35 * pol * smoothstep(.45, .7, fbm(P * .15, 3, seed=102))); s = s + .1 * pol
    port = smoothstep(18.0, 21.5, x) * np.exp(-((z - 160.0) / 40.0) ** 2) * np.exp(-((y - 72.0) / 16.0) ** 2)
    a = mix(a, SOOT, .5 * np.clip(port * 1.5, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=103)))
    return dict(albedo=a, smooth=np.clip(s, .05, .45), height=h * .001)


def paint_rec_in(ctx):
    P = ctx.P; m = fbm(P * .08, 3, seed=41); a = srgb('#101114') * (.8 + .4 * m)[..., None]
    a = mix(a, SOOT, .5 * smoothstep(.4, .75, fbm(P * .12, 3, seed=42)) + .3 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .3, F32), height=np.zeros(m.shape, F32))


def paint_rail(ctx):
    a, s, h = black_steel(ctx, 111, tone=srgb('#141618'), freckle=.4, salt=.6); return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel_dark(ctx):
    P = ctx.P; z = P[..., 2]; name = ctx.chart.name
    a, s, h = black_steel(ctx, 121, tone=srgb('#1a1c1e'), freckle=.5)
    if name.startswith('choke'):
        soot = smoothstep(.4, .75, fbm(P * .15, 3, seed=122)) * (.5 + .5 * crevice(ctx)) + .6 * smoothstep(M.MUZZLE_Z - 6.0, M.MUZZLE_Z, z)
        a = mix(a, SOOT, .65 * np.clip(soot, 0, 1)); s = s - .1 * np.clip(soot, 0, 1)
    return dict(albedo=a, smooth=np.clip(s, .05, .4), height=h * .001)


WAVE_Z = (252.0, 540.0); WAVE_O = (248.0, -11.0)          # canvas origin (z, arc mm from the barrel's top line)
_wave = {}


def wave_canvas():
    """A running-wave band along the barrel top: a raised baseline, crests that rise and curl forward into spirals,
    a cut border line and a row of pearls either side, the ground cut away and blackened."""
    if 'cv' in _wave: return _wave['cv']
    L = WAVE_Z[1] - WAVE_Z[0]; cv = E.Canvas(L + 8.0, 22.0, PPM); X, Y = cv.grid(); y0 = 11.0
    panel = (X > 4.0) & (X < L + 4.0) & (np.abs(Y - y0) < 6.6); cv.fill(panel, 'panel')
    for sgn in (-1, 1):
        cv.line(np.array([[4.0, y0 + sgn * 7.2], [L + 4.0, y0 + sgn * 7.2]]), .18)
        E.beads(cv, np.array([[5.0, y0 + sgn * 9.0], [L + 3.0, y0 + sgn * 9.0]]), 1.1, 3.6)
    # one long tentacle winding along the band (a continuous line: a row of identical curls would read as lettering)
    xs = np.linspace(5.0, L - 14.0, 260); ys = y0 + 3.0 * np.sin(2 * np.pi * (xs - 5.0) / 74.0) * (1 - .4 * xs / L)
    pts = np.stack([xs, ys], 1).astype(np.float32); u = (xs - xs[0]) / (xs[-1] - xs[0])
    pts = curl_path(pts, 1, 4.6, 1.3, m=50); n = len(pts); u = np.r_[u, np.ones(n - len(u))]
    w = (2.7 * (1 - .62 * u) * np.r_[np.ones(len(xs)), np.linspace(1, .5, n - len(xs))]).astype(np.float32)
    cv.stroke(pts, w); cv.dot(pts[-1], .55)
    tng = np.gradient(pts, axis=0); tng /= np.linalg.norm(tng, axis=1, keepdims=True); nrm = np.stack([-tng[:, 1], tng[:, 0]], 1)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); sarc = np.r_[0, np.cumsum(seg)]; pos = 3.0
    while pos < sarc[-1] - 6.0:
        i = int(np.searchsorted(sarc, pos)); rs = max(.9, .55 * w[i]); q = pts[i] + nrm[i] * (w[i] + rs * .75)
        cv.dot(q, rs); cv.line(np.array([q, q + [1e-3, 0]]), max(.28, .4 * rs), 'cut'); pos += 2.5 * rs
    cv.line((pts - nrm * (w * .45)[:, None])[4:len(xs)], .2, 'cut')
    _wave['cv'] = cv; return cv


def paint_barrel(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = black_steel(ctx, 131, freckle=1.0 + .5 * smoothstep(560.0, 740.0, z))
    if z.max() > WAVE_Z[0] and z.min() < WAVE_Z[1]:
        arc = np.arctan2(x, y - M.BORE_Y) * np.hypot(x, y - M.BORE_Y)
        on = smoothstep(.2, .5, ctx.N[..., 1]) * smoothstep(WAVE_Z[0] - 6.0, WAVE_Z[0], z)
        lay = [L_ * on for L_ in wave_canvas().at(z - WAVE_O[0], arc - WAVE_O[1])]
        a, s, h = engrave_dielectric(a, s, h, P, lay, 501)
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_tube(ctx):
    a, s, h = black_steel(ctx, 141, tone=srgb('#191b1d'), freckle=1.2, salt=1.2); return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel(ctx):
    """Bright steel: the cross-pin heads (each a small engraved rosette) and the front sight blade."""
    P = ctx.P; name = ctx.chart.name
    a, s, h = bright_metal(ctx, STEEL * .5, 151, .5, fouling=.35)
    if name.startswith('rpin') or name.startswith('pin'):
        for (zc, yc) in ((-50.0, 70.0), (216.0, 47.0), (-48.0, 21.5), (58.0, 21.5)):
            r = np.hypot(P[..., 2] - zc, P[..., 1] - yc)
            if r.min() > 6.0: continue
            th = np.arctan2(P[..., 1] - yc, P[..., 2] - zc); pet = np.abs(np.cos(4 * th))
            cut = smoothstep(.25, .1, pet) * smoothstep(1.0, 1.6, r) * smoothstep(3.6, 3.0, r) + smoothstep(.35, .15, np.abs(r - 3.6))
            a = a * (1 - .7 * np.clip(cut, 0, 1))[..., None]; h = h - .02 * np.clip(cut, 0, 1)
    return dict(albedo=a, smooth=s, height=h)


def paint_boltsteel(ctx):
    """The carrier and bolt head: polished steel gone oily and dark, a bright line where it rides."""
    P = ctx.P
    a, s, h = bright_metal(ctx, STEEL * .5, 161, .6, fouling=.45)
    ride = smoothstep(8.0, 11.5, np.abs(P[..., 0]))
    a = mix(a, STEEL * .75, .3 * ride)
    return dict(albedo=a, smooth=s, height=h)


def paint_brass(ctx):
    P = ctx.P; a, s, h = bright_metal(ctx, BRASS * .75, 171, .5)
    t = .5 * smoothstep(.35, .8, fbm(P * .12, 3, seed=172)) + .8 * crevice(ctx); a = mix(a, PATINA, .5 * np.clip(t, 0, 1))
    return dict(albedo=a, smooth=np.clip(s - .2 * t, .1, .8), height=h)


def paint_hull(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=181); a = HULL * (.85 + .3 * m)[..., None]
    a = mix(a, GRIME, .4 * crevice(ctx) + .25 * smoothstep(.55, .8, m))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .45, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- cast bronze
def bronze(ctx, seed, polish=1.0, verd=1.0):
    """Cast bronze out of the sea: brown patina in broad patches, verdigris packed in the hollows and on the
    undersides, rubbed back to bright metal on the convex edges and wherever hands work it."""
    P = ctx.P
    a, s, h = bright_metal(ctx, BRONZE * .85, seed, .55)
    pat = .75 + .25 * smoothstep(.3, .75, fbm(P * .08, 3, seed=seed + 1))
    a = mix(a, PATINA * (.65 + .7 * fbm(P * .5, 3, seed=seed + 2))[..., None], .92 * pat); s = mix(s, .22, pat)
    pd, pr = cells3(P * .55, ctx.N, seed + 8); pit = smoothstep(.14, .06, pd) * smoothstep(.7, .85, pr)
    a = mix(a, PIT, .6 * pit); s = mix(s, .1, pit); h = h - .02 * pit
    vg = (.9 * crevice(ctx) + .35 * smoothstep(.0, -.8, ctx.N[..., 1])) * smoothstep(.35, .65, fbm((P @ ROT) * .15, 3, seed=seed + 3))
    vg = np.clip(vg + .3 * smoothstep(.7, .8, fbm((P @ ROT) * .3, 2, seed=seed + 4)) * crevice(ctx)
                 + .35 * smoothstep(.68, .8, fbm((P @ ROT) * .09, 3, seed=seed + 9)), 0, 1) * verd
    a = mix(a, mix(VERDIGRIS, VERD_DEEP, value(P * 1.2, seed + 5)), .8 * vg); s = mix(s, .12, vg); h = h + .02 * vg
    rub = np.clip(edge_wear(ctx, .05, .12, seed + 6) * .7 * polish, 0, 1)
    a = mix(a, BRONZE_LIT, .75 * rub); s = mix(s, .66, .75 * rub)
    return a.astype(F32), np.clip(s, .08, .8).astype(F32), h.astype(F32)


def tentacle_suckers(ctx):
    """Sucker cups on the cast tentacle: two staggered rows either side of the line where it grips the barrel, and on
    the inside of the end curl. Returns (cup 0..1, rim 0..1, pit 0..1)."""
    P = ctx.P; path, rads = M.tentacle_path(); n_wrap = 120
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1); s_tab = np.r_[0, np.cumsum(seg)]
    flat = P.reshape(-1, 3); best = np.full(len(flat), 1e18); idx = np.zeros(len(flat), int)
    for i0 in range(0, len(path), 32):
        d = ((flat[:, None, :] - path[None, i0:i0 + 32, :]) ** 2).sum(-1); k = d.argmin(1); m = d[np.arange(len(flat)), k] < best
        best = np.where(m, d[np.arange(len(flat)), k], best); idx = np.where(m, i0 + k, idx)
    idx = idx.reshape(P.shape[:-1]); c = path[idx]; r = rads[idx]; rel = P - c
    # inward: toward the barrel/tube for the wound part, toward the curl centre for the end curl
    tip = path[n_wrap - 1]; ctr = tip + np.array([0, 9.0, 0])
    axis_pt = np.stack([np.zeros(c.shape[:-1]), np.where(c[..., 1] > (M.BORE_Y + M.TUBE_Y) / 2, M.BORE_Y, M.TUBE_Y), c[..., 2]], -1)
    inward = np.where((idx < n_wrap)[..., None], axis_pt - c, ctr - c); inward[..., 2] = np.where(idx < n_wrap, 0.0, inward[..., 2])
    inward = inward / np.maximum(np.linalg.norm(inward, axis=-1, keepdims=True), 1e-6)
    T = np.gradient(path, axis=0)[idx]; T = T / np.linalg.norm(T, axis=-1, keepdims=True)
    relp = rel - T * (rel * T).sum(-1, keepdims=True); relp = relp / np.maximum(np.linalg.norm(relp, axis=-1, keepdims=True), 1e-6)
    cosang = (relp * inward).sum(-1); side = np.sign((np.cross(inward, relp) * T).sum(-1))
    ang = np.arccos(np.clip(cosang, -1, 1))                                  # 0 = against the barrel
    al = s_tab[idx] + (rel * T).sum(-1)
    rs = .34 * r; pitch = 2.3 * rs
    out = np.zeros(P.shape[:-1], F32); rim = np.zeros_like(out); pit = np.zeros_like(out)
    for row, a0 in enumerate((.95, 1.45)):
        q = al / pitch + .5 * row; fq = frac(q) - .5
        dd = np.hypot(fq * pitch, (ang - a0) * r) / np.maximum(rs * (1 - .25 * row), 1e-3)
        live = (idx > 6) & (idx < len(path) - 4)
        out = np.maximum(out, smoothstep(1.05, .9, dd) * live); rim = np.maximum(rim, smoothstep(.65, .85, dd) * smoothstep(1.05, .9, dd) * live)
        pit = np.maximum(pit, smoothstep(.4, .25, dd) * live)
    wr = smoothstep(.3, .08, np.abs(frac(al / (1.1 * r + 1.2)) - .5) * (1.1 * r + 1.2)) * (1 - out) * (idx < len(path) - 4)
    return out.astype(F32), rim.astype(F32), pit.astype(F32), wr.astype(F32)


def paint_bronze(ctx):
    P = ctx.P; name = ctx.chart.name; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    polish = 1.0; verd = 1.0
    if name.startswith('knob'): polish = 2.2; verd = .5
    elif name.startswith('trigger'): polish = 1.6; verd = .5
    elif name.startswith('gripcap'): polish = 1.3
    a, s, h = bronze(ctx, 301 + 7 * len(name), polish, verd)
    if name.startswith('knob'):                                            # the crown worn smooth and bright by the palm
        crown = smoothstep(64.0, 72.0, x); a = mix(a, BRONZE * 1.05, .7 * crown * smoothstep(.3, .6, fbm(P * .2, 3, seed=311))); s = mix(s, .66, .6 * crown)
        grip = np.abs(np.cos(np.arctan2(y - 45.0, z - 100.0) * 9.0)); flute = smoothstep(.6, .9, grip) * smoothstep(54.0, 56.0, x) * smoothstep(66.0, 64.0, x)
        a = a * (1 - .35 * flute)[..., None]; h = h - .03 * flute
    if name.startswith('tentacle'):
        cup, rim, pit, wr = tentacle_suckers(ctx)
        a = a * (1 - .35 * wr)[..., None]; h = h - .035 * wr
        a = mix(a, mix(VERD_DEEP, PATINA, .5) * .8, .8 * cup); a = mix(a, BRONZE_LIT, .75 * rim); a = mix(a, VERD_DEEP * .4, .9 * pit)
        s = mix(s, .6, rim); s = mix(s, .15, pit); h = h + .05 * rim - .06 * pit - .03 * cup
        crown = smoothstep(.3, .9, ctx.N[..., 1]) * smoothstep(.4, .7, fbm(P * .08, 3, seed=321)); a = mix(a, BRONZE * .95, .45 * crown); s = mix(s, .55, .4 * crown)
    return dict(albedo=a, smooth=s, height=h * .001)


# ------------------------------------------------------------------------------------------- the engraved side plates
PPM = 8.0
CV_O = (-66.0, 31.0); CV_W, CV_H = 296.0, 59.0
PLATE_RADII = dict(r=[6.0, 4.0, 3.0, 4.0, 12.0, 6.0], l=[6.0, 4.0, 3.0, 4.0, 3.0, 4.0, 12.0, 6.0])
PINS = dict(r=[(-50.0, 70.0), (216.0, 47.0)], l=[(-50.0, 70.0), (216.0, 47.0)])
PEYE = (172.0, 60.5)                       # the kraken's eye on the left plate's front panel (z, y)
_cv = {}


def tentacle_scroll(cv, c, r, direction, theta0, rng, tail_to=None):
    """One engraved tentacle: a tapering stem winding in to a tight curl, a row of sucker pearls (each with a cut
    pit) along its inner side, a cut line down its outer edge."""
    c = np.asarray(c, np.float32); turns = 1.7 if r > 5 else 1.4
    n = 150; u = np.linspace(0, 1, n); th = theta0 + direction * 2 * np.pi * turns * u; rho = r * (.08 + .9 * (1 - u) ** .8)
    pts = np.stack([c[0] + rho * np.cos(th), c[1] + rho * np.sin(th)], 1).astype(np.float32)
    w = (max(.6, .15 * r) * (.24 + .76 * (1 - u) ** 1.1)).astype(np.float32)
    cv.stroke(pts, w)
    if tail_to is not None:
        t = np.asarray(tail_to, np.float32); mid = (pts[0] + t) / 2 + direction * .2 * np.array([-(t - pts[0])[1], (t - pts[0])[0]])
        k = np.linspace(0, 1, 11)[:, None]; curve = (1 - k) ** 2 * t + 2 * k * (1 - k) * mid + k ** 2 * pts[0]; cv.stroke(curve, np.linspace(.65 * w[0], w[0], 11))
    cv.dot(pts[-1], max(.4, w[-1] * 1.15))
    inward = c - pts; inward /= np.maximum(np.linalg.norm(inward, axis=1, keepdims=True), 1e-6)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; pos = 0.0
    while True:
        i = int(np.searchsorted(s, pos));
        if i >= n - 1 or u[i] > .78: break
        rs = .62 * w[i]
        if rs < .38: break
        if u[i] > .04:
            q = pts[i] + inward[i] * (w[i] + rs * .8); cv.dot(q, rs); cv.line(np.array([q, q + [1e-3, 0]]), max(.2, .38 * rs), 'cut')
        pos += 2.3 * rs
    if r > 2.5:
        outer = pts - inward * (w * .45)[:, None]; cv.line(outer[3:int(.7 * n)], max(.13, .07 * r), 'cut')


def tentacle_field(cv, mask, r_max=12.0, r_min=2.4, gap=.6, seed=1, limit=200, fill=.9):
    """Like engrave.scroll_field (largest empty circle first), with tentacles for scrolls and curled tendrils to fill."""
    rng = np.random.default_rng(seed); free = mask.copy(); placed = []; X, Y = cv.grid(); direction = 1
    for _ in range(limit):
        d = distance_transform_edt(free) / cv.ppm; r = float(d.max())
        if r < r_min: break
        cand = np.argwhere(d > r * .97); iy, ix = cand[rng.integers(len(cand))]; r = min(r, r_max); c = np.array([X[iy, ix], Y[iy, ix]])
        tail = None
        if placed:
            near = min(placed, key=lambda p: np.hypot(p[0] - c[0], p[1] - c[1]) - p[2]); v = np.array([near[0] - c[0], near[1] - c[1]]); dist = np.linalg.norm(v)
            theta0 = float(np.arctan2(v[1], v[0])) + rng.normal(0, .18)
            if dist - near[2] - r < 3.0: tail = np.array([near[0], near[1]]) - v / dist * near[2] * .9
        else: theta0 = rng.uniform(0, 2 * np.pi)
        tentacle_scroll(cv, c, r * .95, direction, theta0, rng, tail); placed.append((c[0], c[1], r)); direction = -direction
        free &= ((X - c[0]) ** 2 + (Y - c[1]) ** 2) > (r + gap) ** 2
    for _ in range(400):
        bare = mask & (cv.inside < -.02); d, (iy, ix) = distance_transform_edt(bare, return_indices=True); d = d / cv.ppm; r = float(d.max())
        if r < fill: break
        cy, cx = np.unravel_index(np.argmax(d), d.shape); root = np.array([X[iy[cy, cx], ix[cy, cx]], Y[iy[cy, cx], ix[cy, cx]]]); tip = np.array([X[cy, cx], Y[cy, cx]])
        v = tip - root; L = np.linalg.norm(v)
        if L < 1e-3: cv.dot(tip, r * .7); continue
        ang = float(np.arctan2(v[1], v[0])); bend = rng.choice([-1, 1]) * rng.uniform(1.6, 2.4); length = L + r * .9
        lp, lw = E.leaf(root, ang - bend * .4, length, bend, min(r * .6, .22 * length), n=24); cv.stroke(lp, lw)
    return placed


def _bez(a, c, b, n=40):
    t = np.linspace(0, 1, n)[:, None]; a, c, b = (np.asarray(p, np.float32) for p in (a, c, b)); return ((1 - t) ** 2 * a + 2 * t * (1 - t) * c + t ** 2 * b).astype(np.float32)


def plate_eye(cv, c):
    """The engraved kraken's eye: heavy raised lids, a lid fold, a bronze-inlaid iris with cut fibres, a black bar
    pupil cut to the ground, a raised glint, a ring of pearls round it. Returns its keep-out distance field."""
    X, Y = cv.grid(); cx, cy = c; A = (cx - 21.0, cy - .6); B = (cx + 21.0, cy + .4)
    up_ = _bez(A, (cx, cy + 24.5), B); lo = _bez(A, (cx + 2.0, cy - 19.0), B)
    tw = np.sin(np.linspace(0, np.pi, 40)) ** .7
    cv.stroke(up_, .45 + 1.45 * tw); cv.stroke(lo, .4 + 1.0 * tw)
    cv.line(_bez((cx - 23.5, cy + .8), (cx + 1.0, cy + 31.0), (cx + 23.0, cy + 1.8))[4:-4], .22, 'cut')          # lid fold
    almond = np.vstack([up_, lo[::-1]]); inside = E.polygon_mask(cv, almond)
    edge_in = distance_transform_edt(inside) / cv.ppm
    r = np.hypot(X - cx - .5, Y - cy - .5)
    iris = np.clip((9.6 - r) * cv.ppm / 1.2 + .5, 0, 1) * np.clip((edge_in - 1.3) * cv.ppm / 1.2 + .5, 0, 1)
    du, dv = np.abs(X - cx - .5) - 5.0, np.abs(Y - cy - .5) - 1.5
    psd = np.hypot(np.maximum(du, 0), np.maximum(dv, 0)) + np.minimum(np.maximum(du, dv), 0) - .55
    pupil = np.clip(-psd * cv.ppm / 1.2 + .5, 0, 1)
    th = np.arctan2(Y - cy - .5, X - cx - .5)
    fib = smoothstep(.16, .06, np.abs(frac(th * 30 / (2 * np.pi) + .08 * r) - .5) * 2 * np.pi * np.maximum(r, 1) / 30) * smoothstep(3.5, 4.5, r) * smoothstep(9.0, 8.0, r)
    cv.gold = np.maximum(cv.gold, iris * (1 - pupil))
    cv.cut = np.maximum(cv.cut, np.clip(fib * iris * (1 - pupil), 0, 1))
    cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(r - 9.6) / .22, 0, 1) * np.clip((edge_in - 1.0) * cv.ppm, 0, 1))
    cv.fill(np.clip(inside * 1.0, 0, 1), 'panel')
    cv.eye_pupil = pupil * inside                                           # forced to the ground in plate_layers
    cv.eye_inside = inside.astype(np.float32)
    cv.dot((cx - 3.2, cy + 4.6), 1.25)                                      # glint
    # pearls round the eye, 3.6 mm outside the lids
    out = ~inside; d_out = distance_transform_edt(out) / cv.ppm
    loop = np.vstack([_bez(A, (cx, cy + 24.5), B, 60), _bez(B, (cx + 2.0, cy - 19.0), A, 60)])
    cen = loop.mean(0); off = loop + (loop - cen) / np.linalg.norm(loop - cen, axis=1, keepdims=True) * 4.4
    E.beads(cv, off, .95, 2.9)
    return d_out


def plate_canvas(side):
    if side in _cv: return _cv[side]
    cv = E.Canvas(CV_W, CV_H, PPM); X, Y = cv.grid()
    poly = M.F(M.PLATE_R if side == 'r' else M.PLATE_L, PLATE_RADII[side]) - np.array(CV_O)
    mask = E.polygon_mask(cv, poly)
    if side == 'r': mask = mask | E.polygon_mask(cv, M.F(M.PLATE_R2, M.PLATE_R2_RADII) - np.array(CV_O))
    edge = distance_transform_edt(mask) / cv.ppm
    # rope border: a raised band with diagonal cuts, a cut line inside it
    band = np.where(mask, .8 - np.abs(edge - 2.4), -1e3).astype(np.float32); cv.inside = np.maximum(cv.inside, band)
    rope = np.abs(frac((X + Y) / 2.6) - .5) * 2.6 / 1.414
    cv.cut = np.maximum(cv.cut, np.clip((.2 - rope) * cv.ppm / 1.2 + .5, 0, 1) * np.clip(band / .25, 0, 1))
    cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(edge - 4.1) / .17, 0, 1) * mask)
    panel = edge > 4.7
    for (pz, py) in PINS[side]:
        d = np.hypot(X - (pz - CV_O[0]), Y - (py - CV_O[1]))
        cv.inside = np.maximum(cv.inside, (.55 - np.abs(d - 6.0)).astype(np.float32)); cv.cut = np.maximum(cv.cut, np.clip(1 - np.abs(d - 7.4) / .17, 0, 1))
        panel &= d > 8.1
    cv.fill(panel, 'panel')
    free = panel.copy()
    if side == 'l':
        d_eye = plate_eye(cv, (PEYE[0] - CV_O[0], PEYE[1] - CV_O[1])); free &= d_eye > 6.4
    tentacle_field(cv, free, r_max=13.0, r_min=1.7, seed=17 if side == 'r' else 29)
    _cv[side] = cv; return cv


def plate_layers(side, z, y):
    cv = plate_canvas(side); a, b = z - CV_O[0], y - CV_O[1]
    relief, cut, gold, ground = cv.at(a, b)
    if hasattr(cv, 'eye_pupil'):
        pup = cv.sample(a, b, cv.eye_pupil.astype(np.float32)); relief = relief * (1 - pup); gold = gold * (1 - pup); ground = np.maximum(ground, pup)
    return relief, cut, gold, ground


def paint_plate(ctx):
    """Raised steel side plates: black salt-bloomed steel, engraved in deep relief, the relief rubbed bright."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    a, s, h = black_steel(ctx, 201, freckle=.4, salt=.5)
    side = 'r' if x.mean() > 0 else 'l'
    face = smoothstep(.6, .85, np.abs(ctx.N[..., 0]))
    relief, cut, gold, ground = [L * face for L in plate_layers(side, z, y)]
    stipple = value(P * 7.0, 202)
    # relief: bare steel where rubbed, keeping a darker skin in the sheltered parts and on its shoulders
    rubbed = np.clip(.3 + .75 * smoothstep(.3, .7, fbm(P * .05, 3, seed=203)) + .2 * smoothstep(.0, .03, ctx.cvx), 0, 1)
    bright = BRIGHT * (.85 + .3 * fbm(P * .3, 3, seed=204))[..., None]
    a = mix(a, bright, relief * rubbed * (.55 + .45 * relief)); s = mix(s, .62, relief * rubbed)
    # ground: blackened, stippled, salt packed into some of it
    salt = smoothstep(.62, .8, fbm((P @ ROT) * .1, 3, seed=205)) * .5
    g = mix(GROUND * (1 + 1.4 * stipple)[..., None], SALT * .35, salt[..., None] * .4)
    a = mix(a, g, ground * .95); s = mix(s, .2, ground)
    # bronze inlay (the eye's iris), then the cuts dark through everything
    inl = mix(INLAY, PATINA, .35 * smoothstep(.4, .8, fbm(P * .2, 3, seed=206)))
    a = mix(a, inl, gold); s = mix(s, .55, gold)
    a = a * (1 - .72 * cut)[..., None]; s = s * (1 - .4 * cut)
    h = h + .2 * relief - .07 * cut + .05 * gold - ground * (.04 + .03 * stipple)
    # plate edges (rims) rubbed to steel as one worn line
    w = edge_wear(ctx, .02, .05, 207); a = mix(a, BRIGHT * .9, .5 * w); s = s + .15 * w
    return dict(albedo=np.clip(a, 0, 1).astype(F32), smooth=np.clip(s, .05, .75).astype(F32), height=(h * .001).astype(F32))


# ------------------------------------------------------------------------------------------- the rest
def paint_rubber(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=61); a = RUBBER * (.85 + .3 * m)[..., None]
    a = mix(a, GRIME * .8, .5 * smoothstep(.55, .8, fbm(P * .05, 3, seed=62)) + .3 * crevice(ctx))
    a = mix(a, SALT * .4, .25 * smoothstep(.65, .85, fbm(P * .08, 3, seed=64)))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .18, F32), height=(.01 * (value(P * 3, 63) - .5)).astype(F32) * .001)


def paint_spacer(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=271); a = SPACER * (.85 + .2 * m)[..., None]; a = mix(a, BONE_DIRT, .4 * crevice(ctx) + .3 * smoothstep(.55, .8, m))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .4, F32), height=np.zeros(m.shape, F32))


PAINTERS = dict(wood=paint_wood, rec=paint_rec, rec_in=paint_rec_in, cavity=paint_cavity, rail=paint_rail, plate=paint_plate, steel=paint_steel,
                steel_dark=paint_steel_dark, barrel=paint_barrel, tube=paint_tube, bronze=paint_bronze, boltsteel=paint_boltsteel, brass=paint_brass,
                hull=paint_hull, rubber=paint_rubber, spacer=paint_spacer)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


# ------------------------------------------------------------------------------------------- flat design check
def design_preview(path, scale=3):
    """Flat sketch before any bake: the stock's right flank with the kraken, the fore-end flank with its arm, both
    engraved plates (relief bright, ground black), and the stock at the pixels a Quest 3 gives the gun at 3, 6, 10 m."""
    from PIL import Image
    def to_img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    bg = np.array([.30, .32, .36], F32) ** 2.2

    def paint_flat(Z, Y, L):
        im = np.zeros(Z.shape + (3,), F32) + SEA
        body = L['body'] if 'body' in L else L['sd']
        im = np.where((body < 0)[..., None], BONE, im)
        if 'head' in L:
            Ld = kraken_layers(Z, Y - 3.8); sh = (Ld['body'] > 0) & (body < 0); im[sh] = BONE_SHADE * .9
        cup = (L['suck'] < 0) & (body < 0) & ((L['head'] > 1.0) if 'head' in L else True)
        im[cup] = OXBLOOD; im[cup & (L['sr'] > .75)] = BONE_LIT; im[cup & (L['sr'] < .3)] = OXBLOOD_DEEP
        if 'lids' in L:
            im[L['lids'] < 0] = KOHL; im[L['iris'] < 0] = AMBER; im[L['pupil'] < 0] = PUPIL; im[L['glint'] < 0] = GLINT
        return im
    zs = np.arange(-432.0, -40.0, 1 / scale, dtype=F32); ys = np.arange(96.0, -104.0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    im = paint_flat(Z, Y, kraken_layers(Z, Y)); im[sd_polygon(Z, Y, M.stock_outline()) > 0] = bg
    stock = to_img(im)
    zs = np.arange(240.0, 490.0, 1 / scale, dtype=F32); ys = np.arange(76.0, 0.0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    im = paint_flat(Z, Y, arms_field(Z, Y, [_FORE]))
    fore = to_img(im)
    plates = []
    for side in ('r', 'l'):
        cv = plate_canvas(side); relief, cut, gold, ground = cv.layers()
        pup = getattr(cv, 'eye_pupil', np.zeros_like(relief)); relief = relief * (1 - pup); gold = gold * (1 - pup); ground = np.maximum(ground, pup)
        a = np.zeros(relief.shape + (3,), F32) + BLACKSTEEL * 1.6
        a = mix(a, BRIGHT, relief[..., None]); a = mix(a, GROUND, ground[..., None]); a = mix(a, INLAY, gold[..., None]); a = a * (1 - .72 * cut)[..., None]
        img = to_img(a[::-1]); img = img.resize((int(img.width * scale / PPM), int(img.height * scale / PPM)), Image.LANCZOS); plates.append(img)
    dist = []
    for metres in (3.0, 6.0, 10.0):
        px = 2 * np.degrees(np.arctan(1.215 / 2 / metres)) * 25.0; k = px / 1215.0 / scale
        sm = stock.resize((max(1, round(stock.width * k)), max(1, round(stock.height * k))), Image.LANCZOS)
        upk = max(1, int(stock.width / 3.2 / sm.width)); dist.append(sm.resize((sm.width * upk, sm.height * upk), Image.NEAREST))
    W = max(stock.width + fore.width + 20, plates[0].width); H = stock.height + 20 + sum(p.height + 20 for p in plates) + max(d.height for d in dist) + 20
    out = Image.new('RGB', (W, H), (20, 20, 22)); out.paste(stock, (0, 0)); out.paste(fore, (stock.width + 20, 0)); yo = stock.height + 20
    for p in plates: out.paste(p, (0, yo)); yo += p.height + 20
    xo = 0
    for d in dist: out.paste(d, (xo, yo)); xo += d.width + 20
    out.save(path)
    return path


if __name__ == '__main__':
    import sys
    print(design_preview(sys.argv[1]))
