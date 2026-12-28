"""WITCHMOTH paint for the PX4: a night moth settled on the pistol. Every finish and motif is a procedure of the
texel's model position (mm), normal, baked occlusion and convexity. Nothing is sampled from images. No letters,
numbers or logos anywhere.

Finishes: the slide in deep aubergine cerakote (violet-black), worn to dark steel on its sharpest edges, holster-rubbed
on the flanks' lower front, carbon round the port and the muzzle; a black through-coloured polymer frame with
hand-stippled grip panels melted in with a hot iron (ragged burnt edges, the punk part), polished by the hand; old brass
on the trigger, hammer, decocker levers and magazine base plate (tarnished in its hollows, bright where it is touched);
black oxide magazine, dark parkerised small parts and sights (a red dot on the front post, two pale dots on the rear).
Motif: the moth faces the muzzle with its furry body down the slide top (the shooter's view: ember chevrons pointing
at the target, red eyes either side of the front sight, feathered antennae feeling forward past it) and its wings
spread down both flanks, swept back like a delta. On each flank an ash forewing with the hawk-moth's dark apical streak
and a scalloped dark margin, and behind it a blood-ember hindwing with dark veins whose great eyespot (black ring, bone
ring, a glowing ember iris) has a goat's slit pupil: the ejection port itself on the right, painted on the left. Moth
dust is rubbed off where the hand racks.

Matte finishes are dielectric (fine/PROCEDURE.md); the metals are the brass, the steel parts, the lips and the round.
"""
import numpy as np
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from . import px4_model as M
from .mk18_paint import (F32, sd_circle, sd_box, sd_polyline, sd_polygon, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         parkerised, bright_metal, paint_cavity, GRIME, SOOT, STEEL, STEEL_DARK, BONE, BRASS, COPPER)

# ------------------------------------------------------------------------------------------- palette (linear)
AUB = srgb('#2e1b33'); AUB_LIT = srgb('#5a3f63'); AUB_DEEP = srgb('#150b18'); AUB_IN = srgb('#120b14'); DUST = srgb('#6a6560')
WORN = STEEL * .17                                                     # dark steel under the cerakote
ASH = srgb('#c4bba7'); ASH_LIT = srgb('#ebe4d2'); ASH_SHADE = srgb('#857c6c'); ASH_DIRT = srgb('#5c5446')
CHAR = srgb('#1c1718'); UMBER = srgb('#4b3527')
EMBER = srgb('#d9541a'); EMBER_LIT = srgb('#ff9a3c'); EMBER_DEEP = srgb('#6e1a0a')
HEMBER = srgb('#b23a12'); BLOOD = srgb('#6a0f08')
FUR = srgb('#221d20'); FUR_LIT = srgb('#6a5f5c'); RED_EYE = srgb('#d01c0c'); RED_LIT = srgb('#ff6a3a'); GLINT = np.array([.95, .93, .88], F32)
ANTENNA = srgb('#9a6a34'); ANTENNA_LIT = srgb('#d6a868')
POLY = srgb('#19191c'); POLY_LIT = srgb('#3c3c42'); POLY_OIL = srgb('#0d0d0f'); BURN = srgb('#2b170c'); BURN_GLOSS = srgb('#120a06')
OLDBRASS = BRASS * np.array([.86, .82, .74], F32); TARNISH = srgb('#2e2416'); VERDI = srgb('#3e4a3a')
OXIDE = srgb('#16171a')

METAL = {'oldbrass', 'steel_dark', 'barrel', 'mag', 'lips', 'casing', 'bullet', 'sight'}


def metallic(chart):
    return 1.0 if chart.material in METAL and chart.material not in ('steel_dark', 'sight') else 0.0


# ------------------------------------------------------------------------------------------- slide unwrap
def _profile():
    """The slide's cross-section from the top centre line down the flank, in (|x|, y) mm: top flat, the upper tier's
    rounded shoulder, its flank, the ledge, the lower tier's flank. Arc length along it is the design's v."""
    r = M.SL_B; xs = M.UP_HW - r; ys = M.SL_TOP - r
    pts = [(0.0, M.SL_TOP), (xs, M.SL_TOP)] + [(xs + r * np.sin(a), ys + r * np.cos(a)) for a in np.linspace(0, np.pi / 2, 13)[1:]]
    pts += [(M.UP_HW, M.LEDGE_Y), (M.SL_HW, M.LEDGE_Y), (M.SL_HW, M.SL_BOT)]
    return np.array(pts, F32)


PROFILE = _profile()
_seg = np.r_[0, np.cumsum(np.hypot(*np.diff(PROFILE, axis=0).T))]
V_SHOULDER = float(_seg[1]); V_FLANK = float(_seg[13]); V_LEDGE = float(_seg[14]); V_LOWER = float(_seg[15]); V_BOTTOM = float(_seg[16])


def slide_v(x, y):
    _, along, _ = sd_polyline(np.abs(x).astype(F32), np.asarray(y, F32), PROFILE); return along


def flank_y(v):
    """Inverse on the flanks: the height y of design row v (upper flank, then lower)."""
    v = np.asarray(v, float)
    return np.where(v < V_LEDGE, M.SL_TOP - M.SL_B - (v - V_FLANK), M.LEDGE_Y - (v - V_LOWER))


# ------------------------------------------------------------------------------------------- the moth (design space u = z, v = arc from the top centre)
def _spline(ctrl, n=10):
    """Closed Catmull-Rom through the control points: a smooth hand-drawn outline."""
    p = np.asarray(ctrl, float); m = len(p); out = []
    for i in range(m):
        p0, p1, p2, p3 = p[i - 1], p[i], p[(i + 1) % m], p[(i + 2) % m]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out, F32)


def _mirror(half):
    """A body outline given as its v >= 0 half from front to back: mirrored into a closed loop."""
    h = np.asarray(half, float); return np.vstack([h, h[::-1][1:-1] * np.array([1, -1])])


def _ellipse(cu, cv, a, b, n=120):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.stack([cu + a * np.cos(t), cv + b * np.sin(t)], 1).astype(F32)


# The moth faces the muzzle with its body down the slide top (the shooter's view) and its wings spread down both flanks,
# swept back like a delta: on each flank an ash forewing runs from the thorax at the top down and back to its hooked
# apex at the slide's bottom edge, and behind it the ember hindwing carries a great eyespot whose slit pupil is the
# ejection port on the right (painted on the left). Feathered antennae feel forward past the front sight; two red eyes
# sit just behind it.
HEAD = _spline(_mirror([(244.5, 0), (243.5, 4.6), (239.5, 8.6), (232.5, 9.2), (228.5, 7.0), (227.5, 0)]), 6)
EYE_C, EYE_R = (236.5, 7.3), 4.4
THORAX = _spline(_mirror([(230.0, 0), (228.0, 8.4), (220.0, 13.0), (210.0, 13.6), (201.0, 11.4), (195.5, 6.0), (194.0, 0)]), 6)
ABDOMEN = _spline(_mirror([(199.0, 0), (198.0, 9.6), (182.0, 10.6), (162.0, 9.9), (140.0, 8.3), (122.0, 6.0), (108.0, 3.0), (100.0, 0)]), 6)
FORE_CTRL = [(232.0, 11.0), (233.5, 22.0), (230.0, 34.0), (223.0, 47.0), (214.5, 59.0), (208.5, 67.5), (205.5, 72.2), (199.0, 72.9), (190.0, 72.6),
             (178.0, 71.8), (166.0, 70.4), (157.5, 67.0), (157.0, 62.0), (164.0, 55.5), (172.0, 49.0), (178.0, 40.0), (184.0, 30.0), (192.0, 20.0),
             (204.0, 11.0), (218.0, 10.0)]
FORE = _spline(FORE_CTRL, 8)
FORE_BASE, FORE_APEX = np.array([218.0, 11.0]), np.array([203.0, 72.0])
TERMEN = np.array([(209.0, 66.0), (205.5, 72.2), (199.0, 72.9), (190.0, 72.6), (178.0, 71.8), (166.0, 70.4), (157.5, 67.0), (157.0, 62.0), (161.0, 58.0)], F32)
HIND = _spline([(204.0, 10.8), (199.0, 24.0), (191.0, 40.0), (183.0, 57.0), (176.0, 68.5), (166.0, 72.8), (150.0, 73.4), (132.0, 72.9),
                (116.0, 70.2), (102.0, 64.5), (92.0, 55.5), (86.0, 45.0), (85.0, 34.0), (88.0, 24.0), (95.0, 16.0), (106.0, 11.2), (125.0, 9.6),
                (165.0, 9.4)], 8)
HIND_BASE = np.array([182.0, 9.5])
# the eyespot round the port: the port is the pupil (v from the port's y on the upper flank)
PORT_U = (M.PORT['z'][0] + M.PORT['z'][1]) / 2
PORT_V = V_FLANK + (M.SL_TOP - M.SL_B) - (M.PORT['y'][0] + M.PORT['y'][1]) / 2
PORT_HU, PORT_HV, PORT_R = (M.PORT['z'][1] - M.PORT['z'][0]) / 2 + .9, (M.PORT['y'][1] - M.PORT['y'][0]) / 2 + .9, 3.0 + .9
SPOT_C, SPOT_A, SPOT_B = (PORT_U, PORT_V + 2.6), 35.0, 18.8
SPOT = _ellipse(SPOT_C[0], SPOT_C[1], SPOT_A, SPOT_B)
ANT_PTS = np.array([(243.0, 3.6), (248.5, 7.4), (257.0, 11.4), (267.0, 14.6), (276.5, 17.4), (283.5, 20.2)], F32)


def wing_coords(u, v):
    """(s, c): 0 at the forewing's base to 1 at its apex along its axis; c the distance across it (mm)."""
    ax = FORE_APEX - FORE_BASE; L = float(np.hypot(*ax)); e = ax / L; n = np.array([-e[1], e[0]])
    du, dv = u - FORE_BASE[0], v - FORE_BASE[1]
    return (du * e[0] + dv * e[1]) / L, du * n[0] + dv * n[1]


def wavy(s, c, s0, amp=.018, k=.55, ph=0.0):
    """Signed distance-ish (in s units) to a wavy cross-band at s0: zigzag scallops across the wing."""
    return s - (s0 + amp * np.sin(c * k + ph) + .6 * amp * np.sin(c * k * 2.3 + 1.7 + ph))


def moth_layers(u, v):
    """Signed distances (mm, negative inside) of every moth layer in design space."""
    L = {}
    L['fore'] = sd_polygon(u, v, FORE)
    L['fore_dark'] = sd_polygon(u + 1.6, v + 2.4, FORE); L['fore_lit'] = sd_polygon(u - 1.2, v - 1.8, FORE)
    L['hind'] = sd_polygon(u, v, HIND)
    L['spot'] = sd_polygon(u, v, SPOT)
    L['pupil'] = sd_box(u, v, PORT_U, PORT_V, PORT_HU, PORT_HV, PORT_R)
    L['head'] = sd_polygon(u, v, HEAD); L['thorax'] = sd_polygon(u, v, THORAX); L['abdomen'] = sd_polygon(u, v, ABDOMEN)
    L['eye'] = sd_circle(u, v, EYE_C[0], EYE_C[1], EYE_R)
    d, along, total = sd_polyline(u, v, ANT_PTS); t = np.clip(along / total, 0, 1)
    L['ant'] = d - (2.7 * (1 - t) ** .7 + .55); L['ant_t'] = t; L['ant_along'] = along; L['ant_shaft'] = d - .5 * (1 - .5 * t)
    L['termen'], _, _ = sd_polyline(u, v, TERMEN)
    L['hindtail'] = L['hind']
    s, c = wing_coords(u, v); L['s'], L['c'] = s, c
    return L


# ------------------------------------------------------------------------------------------- slide cerakote
def cerakote(ctx, seed=1, tone=AUB):
    """Thin ceramic coating: an even satin with a faint mottle and orange peel; it wears through to dark steel as a
    clean line on the sharp edges, in long holster-rubbed streaks on the flanks' lower front, and lifts in a few
    chips; hairline scratches go pale; grime in the corners; a little dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    m = fbm(P * .05, 4, seed=seed); n = value(P * 3.0, seed + 1); big = fbm(P * .015, 2, seed=seed + 2)
    alb = tone * (.9 + .22 * (m - .5) + .06 * (n - .5) + .16 * (big - .5))[..., None]
    smooth = .42 + .05 * (m - .5) + .03 * (n - .5); h = .003 * (n - .5)
    alb = mix(alb, tone * 1.18, .25 * up(ctx) * (.5 + .5 * big))
    w = np.clip(edge_wear(ctx, .03, .08, seed + 3) * .8, 0, 1)
    holster = (smoothstep(.62, .8, fbm(np.stack([z * .025, y * .3, x * .2], -1), 4, seed=seed + 4)) * smoothstep(.5, .85, np.abs(ctx.N[..., 0]))
               * smoothstep(150, 240, z) * smoothstep(48, 26, y))
    w = np.clip(w + .7 * holster, 0, 1)
    alb = mix(alb, WORN * (.85 + .3 * n)[..., None], w); smooth = mix(smooth, .4, w); h = h - .01 * w
    s = scratches(P, .45, seed + 5, px=px); alb = mix(alb, AUB_LIT * 1.2, .35 * s); smooth = smooth - .04 * s
    g = crevice(ctx); alb = mix(alb, GRIME * .7, .55 * g); smooth = smooth - .1 * g
    d = up(ctx) * smoothstep(.6, .85, fbm(P * .08, 3, seed=seed + 6)) * .1; alb = mix(alb, DUST, d)
    return alb.astype(F32), np.clip(smooth, .05, .9).astype(F32), h.astype(F32)


def rack_rub(P):
    """0..1: where the support hand grabs the slide to rack it (the game draws the glove at the charging point)."""
    z, y = P[..., 2], P[..., 1]
    zc = M.D.CHARGING[2]
    return smoothstep(30.0, 12.0, np.abs(z - zc)) * smoothstep(M.SL_TOP - 12.0, M.SL_TOP - 4.0, y)


MOTIF_CHARTS = ('slide.lo.c', 'slide.lo.rim', 'slide.up.c', 'slide.up.rim')


def paint_moth(alb, smooth, h, ctx, seed=700):
    """The moth in hand-brushed enamel: hindwing first (blood-ember, deep at its root, dark veins, a dark scalloped
    margin with a pale fringe), its eyespot (black ring, bone ring, a glowing ember iris with radial fibres round the
    slit pupil: the port on the right, painted on the left), then the forewing (ash with sign-painter shading, umber
    along the inner margin, a pale costa, the dark apical streak, a scalloped dark termen), then the furry body with
    ember chevrons and a pale collar, the red eyes, the feathered antennae. Dark over pale goes on as flat enamel (no
    thinning streaks)."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    face = smoothstep(.75, .45, np.abs(ctx.N[..., 2]))                      # not on the slide's end faces
    v0 = slide_v(x, y); zz, vv = hand(z, v0, seed, .35, .07)
    L = moth_layers(zz, vv)
    right = x > 0
    rub = rack_rub(P) * smoothstep(.45, .7, fbm(warp(P * .12, 1.0, 1.0, seed=seed + 1, octaves=2), 3, seed=seed + 2))
    keep = face * (1 - .3 * np.clip(rub, 0, 1))
    s, c = L['s'], L['c']
    # --- hindwing: strokes radiate from its root
    rb = np.hypot(zz - HIND_BASE[0], vv - HIND_BASE[1]); ang = np.arctan2(vv - HIND_BASE[1], HIND_BASE[0] - zz)
    tail_m = 0.0
    along = rb; across = ang * 34.0
    nz = fbm(np.stack([zz * .07, vv * .07], -1), 2, seed=seed + 3)
    hcol = mix(EMBER_DEEP, HEMBER, smoothstep(6.0, 36.0, rb + 8.0 * (nz - .5)))
    hcol = mix(hcol, EMBER, .45 * smoothstep(9.0, 2.0, L['spot']) * smoothstep(-1.0, 1.5, L['spot']))      # glow round the eyespot
    vein = smoothstep(1.0, .35, np.abs(np.mod(ang * 9.0 / np.pi + .5, 1.0) - .5) * rb * np.pi / 9.0) * smoothstep(14.0, 26.0, rb) * smoothstep(-.5, 1.0, L['spot'])
    hcol = mix(hcol, EMBER_DEEP * .7, .6 * vein * (1 - tail_m))
    marg = smoothstep(-4.8, -3.6, L['hind'] + .9 * np.sin(zz * .62 + vv * .3)) * (1 - tail_m)
    hcol = mix(hcol, CHAR, .92 * marg)
    hcol = mix(hcol, ASH_SHADE, .75 * smoothstep(-1.15, -.55, L['hindtail']))                                # pale fringe
    alb, smooth, h, cov_h = brushed(alb, smooth, h, L['hindtail'], along, across, hcol, ctx, seed + 4, width=2.6, dry=.4, mask=keep, chip=.14,
                                    gloss=.3, thick=.045, wear_edges=.45, under=WORN, dirt=GRIME, age=np.array([1.0, .95, .9], F32))
    # --- the eyespot (flat enamel rings)
    inside = smoothstep(.2, -.6, L['hind']) * keep
    sp = L['spot']
    alb, smooth, h, _ = enamel(alb, smooth, h, aa(sp, ctx) * inside, CHAR, ctx, seed + 5, streak=0.0, chip=.06, gloss=.12, thick=.03, wear_edges=.8,
                               dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, BONE * .9, aa(sp + 3.0, ctx) * inside)
    rp = np.clip(L['pupil'], 0, None)                                         # distance from the pupil outward
    fib = value(np.stack([np.arctan2(vv - PORT_V, (zz - PORT_U) * .55) * 16.0, rp * .35], -1), seed + 6)
    iris = mix(EMBER_LIT, HEMBER, smoothstep(1.5, 10.0, rp + 2.5 * (fib - .5)))
    iris = mix(iris, BLOOD, smoothstep(7.0, 12.5, rp)); iris = iris * (.85 + .3 * fib)[..., None]
    alb = mix(alb, iris, aa(sp + 5.6, ctx) * inside); smooth = mix(smooth, .36, aa(sp, ctx) * inside)
    pup = aa(L['pupil'] - 1.4, ctx) * inside
    alb = mix(alb, CHAR * .45, pup); smooth = mix(smooth, .55, pup)
    gl = aa(np.hypot((zz - (PORT_U + PORT_HU - 7.0)) * .8, vv - (PORT_V - PORT_HV - 2.6)) - 1.9, ctx) * inside
    alb = mix(alb, GLINT, .9 * gl)
    gl2 = aa(np.hypot(zz - (PORT_U + PORT_HU - 12.0), vv - (PORT_V - PORT_HV + 2.2)) - 1.3, ctx) * inside * (~right)
    alb = mix(alb, GLINT * .8, .8 * gl2); smooth = mix(smooth, .6, gl2)
    # --- forewing
    a = np.arctan2(FORE_APEX[1] - FORE_BASE[1], FORE_APEX[0] - FORE_BASE[0]); along = zz * np.cos(a) + vv * np.sin(a); across = -zz * np.sin(a) + vv * np.cos(a)
    wn = fbm(np.stack([s * 9.0, c * .12], -1), 3, seed=seed + 7)
    fcol = ASH * (.92 + .16 * (wn - .5))[..., None]
    fcol = mix(fcol, ASH_SHADE, .5 * smoothstep(.16, .0, s))                                    # darker base
    fcol = mix(fcol, ASH_SHADE, .45 * smoothstep(5.0, 16.0, c))                                # shaded toward the inner margin
    fcol = mix(fcol, UMBER, .5 * smoothstep(9.0, 15.0, c + 2.0 * (wn - .5)) * smoothstep(.15, .35, s))   # umber along the inner margin
    fcol = mix(fcol, ASH_LIT, .45 * smoothstep(-6.0, -12.0, c - 4.0 * s))                      # pale costa
    alb, smooth, h, cov_f = brushed(alb, smooth, h, L['fore'], along, across, fcol, ctx, seed + 8, sd_dark=L['fore_dark'], sd_lit=L['fore_lit'],
                                    dark=ASH_SHADE, lit=ASH_LIT, width=3.0, dry=.5, mask=keep, chip=.16, gloss=.3, thick=.05, wear_edges=.45,
                                    under=WORN, dirt=ASH_DIRT, age=np.array([1.0, .96, .88], F32))
    inner = cov_f * smoothstep(-.8, -2.0, L['fore'])
    dark = np.clip(np.maximum(fore_streaks(s, c), smoothstep(3.9, 2.7, L['termen'] + 1.0 * np.sin(zz * .7 + vv * .5))), 0, 1) * inner
    alb, smooth, h, _ = enamel(alb, smooth, h, dark, CHAR, ctx, seed + 9, streak=0.0, chip=.05, gloss=.14, thick=.03, wear_edges=.8, dirt=GRIME, age=np.ones(3, F32))
    # --- body: abdomen with ember rings, thorax with a pale collar and pale side lines, head
    fur_dir = .65 * value(np.stack([zz * .35, vv * 2.4], -1), seed + 10) + .35 * value(np.stack([zz * .9, vv * 5.0], -1), seed + 16)
    body = np.minimum.reduce([L['abdomen'], L['thorax'], L['head']])
    bcol = FUR * (.85 + .35 * fur_dir)[..., None]
    ring = abdomen_bands(zz, vv) * smoothstep(-.4, -1.8, L['abdomen'])
    bcol = mix(bcol, HEMBER * (.85 + .3 * fur_dir)[..., None], .9 * ring)
    bcol = mix(bcol, ASH * .9, .85 * smoothstep(1.4, .4, np.abs(zz - 228.0)) * smoothstep(-.5, -1.5, L['thorax']))     # collar
    fuzz = (fbm(np.stack([zz * .7, vv * .7], -1), 2, seed=seed + 11) - .5) * 1.1
    alb, smooth, h, cov_b = enamel(alb, smooth, h, aa(body + fuzz, ctx) * keep, bcol, ctx, seed + 12, angle=0.0, streak=.6, chip=.08, gloss=.16, thick=.05,
                                   wear_edges=.9, under=WORN, dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, FUR_LIT, .22 * smoothstep(.55, .9, fur_dir) * cov_b * smoothstep(-3.0, -.5, body))     # hair catching light at the fringe
    # eyes: red, darker below, a glint toward the light
    eye = aa(L['eye'], ctx) * face
    ecol = mix(RED_LIT, RED_EYE, smoothstep(-3.5, 2.0, zz - EYE_C[0] + (vv - EYE_C[1]))); ecol = mix(ecol, EMBER_DEEP, .6 * smoothstep(-1.5, 0.0, L['eye']))
    alb, smooth, h, _ = enamel(alb, smooth, h, eye, ecol, ctx, seed + 13, streak=0.0, chip=.02, gloss=.7, thick=.06, wear_edges=.4, dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, GLINT, .95 * aa(np.hypot(zz - EYE_C[0] - 1.4, vv - EYE_C[1] + 1.2) - 1.0, ctx) * face)
    # antennae: feathered, a dark shaft with barbs slanting back
    barb = smoothstep(.55, .2, np.abs(np.mod(L['ant_along'] / 1.5, 1.0) - .5) * 2.0)
    acol = mix(ANTENNA, ANTENNA_LIT, .5 * barb)
    acov = aa(L['ant'] + .8 * (1 - barb) * smoothstep(-.6, -1.6, L['ant']), ctx) * face
    alb, smooth, h, _ = enamel(alb, smooth, h, acov, acol, ctx, seed + 14, streak=0.0, chip=.06, gloss=.25, thick=.03, wear_edges=.8, dirt=GRIME, age=np.ones(3, F32))
    alb = mix(alb, UMBER * .7, .9 * aa(L['ant_shaft'], ctx) * face)
    # moth dust: pale scales smeared off the wing by the racking hand
    dust = np.clip(rub, 0, 1) * smoothstep(.55, .8, fbm(np.stack([z * .3, y * .08, x * .1], -1), 3, seed=seed + 15)) * smoothstep(6.0, -2.0, L['fore']) * face
    alb = mix(alb, ASH_SHADE, .3 * dust)
    return alb, smooth, h


def abdomen_bands(u, v):
    """0..1: ember side patches on the abdomen, five pairs either side of a dark dorsal line, narrowing to the tail."""
    ph = np.mod(u - 112.0 + .9 * np.abs(v), 16.0) / 16.0; wd = .17 + .08 * smoothstep(115.0, 185.0, u)     # chevrons pointing at the muzzle
    band = smoothstep(wd + .07, wd, np.abs(ph - .5)) * smoothstep(118.0, 124.0, u) * smoothstep(194.0, 188.0, u)
    return band * smoothstep(1.0, 2.2, np.abs(v))


def fore_streaks(s, c):
    """0..1 dark: the hawk-moth's apical streak, a wedge that grows from nothing at the wing's root to its widest two
    thirds out and runs, tapering, into the hooked apex (one bold mark, never a row of thin slashes)."""
    t = np.clip((s - .1) / .88, 0, 1)
    w = 3.6 * np.sin(np.pi * t ** 1.4) ** .8 * (s > .1) * (s < .98)
    d = np.abs(c - (1.0 + 1.5 * s + 1.4 * np.sin(s * 4.0)))
    return smoothstep(w + .3, w - .3, d) * (w > .05)


def mix_s(a, b, t):
    return a + (b - a) * t


def paint_slide(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = cerakote(ctx, seed=11)
    if name.startswith(MOTIF_CHARTS):
        alb, smooth, h = paint_moth(alb, smooth, h, ctx)
    # carbon blown out of the port onto the right flank behind and below it; soot on the nose round the muzzle
    pz, py = M.PORT['z'], M.PORT['y']
    port = smoothstep(10, 20, x) * np.exp(-((z - pz[0] + 4) / 22) ** 2) * np.exp(-((y - py[0] - 2) / 9) ** 2)
    carbon = np.clip(port * 1.5, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=31))
    alb = mix(alb, SOOT, .5 * carbon); smooth = smooth - .15 * carbon
    r = np.hypot(x, y - M.BORE_Y)
    nose = smoothstep(M.SL_Z[1] - 3, M.SL_Z[1] - .5, z) * smoothstep(.4, .9, ctx.N[..., 2]) * smoothstep(26, 10, r) * smoothstep(.3, .7, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .65 * nose)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_slide_in(ctx):
    P = ctx.P; m = fbm(P * .08, 3, seed=41); a = AUB_IN * (.8 + .4 * m)[..., None]
    a = mix(a, SOOT, .55 * smoothstep(.4, .75, fbm(P * .12, 3, seed=42)) + .3 * crevice(ctx))
    w = edge_wear(ctx, .014, .04, 43); a = mix(a, WORN, .6 * w)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .25, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- black polymer frame
def polymer(ctx, seed=1, tone=POLY, lit=POLY_LIT, oil=POLY_OIL, hands=None, scuff=1.0, dust=1.0):
    """Through-coloured black polymer: a fine fleck and mottle, satin; stress-pale scuffs dragged along the gun,
    pale hairlines and grime-filled gouges; edges rubbed smooth and darker by hand oil, the sharpest corners scuffed
    pale; polished where it is held; grime in hollows; very little dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    m = fbm(P * .05, 4, seed=seed); n = value(P * 3.3, seed + 1); big = fbm(P * .014, 2, seed=seed + 2); fleck = value(P * 7.0, seed + 19)
    alb = tone * (1.0 + .3 * (m - .5) + .1 * (n - .5) + .18 * (big - .5) + .08 * (fleck - .5))[..., None]
    smooth = .3 + .04 * (m - .5) + .03 * (n - .5); h = .004 * (n - .5)
    bead, _, _ = cells(P * 2.2, seed=seed + 3); h = h + .004 * smoothstep(.5, .1, bead)
    st = fbm(np.stack([z * .03, y * .5, x * .5], -1), 4, seed=seed + 5) + .1 * (big - .5)
    sc = smoothstep(.7, .8, st) * scuff * (.2 + .8 * smoothstep(.2, .7, np.abs(ctx.N[..., 0])))
    alb = mix(alb, lit * (.92 + .16 * n)[..., None], .35 * sc); smooth = smooth - .05 * sc
    s = scratches(P, .35, seed + 6, px=px); alb = mix(alb, lit * 1.15, .35 * s); h = h - .006 * s
    w = np.clip(edge_wear(ctx, .012, .05, seed + 8) + edge_wear(ctx, .04, .1, seed + 9, .3, (.5, .66)) * .6, 0, 1)
    alb = mix(alb, oil * (1.1 + .2 * n)[..., None], .4 * w); smooth = mix(smooth, .5, w)
    wp = edge_wear(ctx, .035, .08, seed + 18); alb = mix(alb, lit * (.95 + .1 * n)[..., None], .45 * np.clip(wp, 0, 1))
    if hands is not None:
        o = np.clip(hands * (.55 + .6 * fbm(warp(P * .1, 1.2, 1.0, seed=seed + 10, octaves=2), 3, seed=seed + 11)), 0, 1)
        alb = mix(alb, oil * (.9 + .2 * m)[..., None], .5 * o); smooth = smooth + .18 * o
    g = crevice(ctx); alb = mix(alb, GRIME * .8, .55 * g); smooth = smooth - .1 * g
    d = up(ctx) * smoothstep(.6, .85, fbm(P * .09, 3, seed=seed + 12)) * .1 * dust; alb = mix(alb, DUST * .7, d)
    return alb.astype(F32), np.clip(smooth, .05, .7).astype(F32), h.astype(F32)


def frame_hands(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    grip = smoothstep(-4.0, -24.0, y) * smoothstep(M.GRIP_Y[1] - 2, M.GRIP_Y[1] + 12, y)
    thumb = smoothstep(26.0, 12.0, np.abs(z - 120.0)) * smoothstep(-14.0, 0.0, y) * smoothstep(16.0, 4.0, y) * smoothstep(8.0, 18.0, np.abs(x))
    return np.clip(.8 * grip + .6 * thumb, 0, 1)


def paint_frame(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = polymer(ctx, seed=21, hands=frame_hands(P))
    r = np.hypot(x, y - M.BORE_Y)
    face = smoothstep(M.FR_FRONT - 3, M.FR_FRONT - .5, z) * smoothstep(.4, .9, ctx.N[..., 2]) * smoothstep(.3, .7, fbm(P * .15, 3, seed=23))
    alb = mix(alb, SOOT, .4 * face * smoothstep(45, 20, r))
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def grip_panel_sd(z, y, x):
    """The hand-stippled panel on each grip side (z, y), mm: a rounded slab following the grip's rake, inset from the
    straps. Negative inside."""
    yb = np.clip(y, M.GRIP_Y[1], -12.0)
    zb = M.grip_back(yb) + 9.0; zf = M.grip_front(yb) - 9.0
    top, bot = -30.0, M.GRIP_Y[1] + 9.0
    dz = np.maximum(zb - z, z - zf); dy = np.maximum(y - top, bot - y)
    q = np.stack([np.maximum(dz + 5.0, 0), np.maximum(dy + 5.0, 0)], -1)
    return np.hypot(q[..., 0], q[..., 1]) + np.minimum(np.maximum(dz, dy) + 5.0, 0) - 5.0


def paint_grip(ctx):
    """The grip: black polymer, a panel on each side stippled by hand with a hot iron: a dense field of small melted
    pits, the panel's border ragged and burnt brown-black and a little glossy where the plastic flowed; the front and
    back straps polished by the hand; grime packed round the base."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = polymer(ctx, seed=41, hands=np.clip(.5 + .5 * smoothstep(-20, -60, y), 0, 1), scuff=.5, dust=.2)
    zz, yy = hand(z, y, 47, .6, .15)
    sd = grip_panel_sd(zz, yy, x) + (fbm(np.stack([zz * .35, yy * .35], -1), 3, seed=48) - .5) * 2.4
    side_m = smoothstep(.25, .55, np.abs(ctx.N[..., 0]))
    inside = smoothstep(.4, -.4, sd) * side_m
    d, rnd, _ = cells(np.stack([zz * .62 + x * .2, yy * .62, x * .3], -1), seed=44)
    pit = smoothstep(.42, .12, d) * (.7 + .3 * rnd)
    h = h - .1 * pit * inside + .03 * smoothstep(.5, .7, d) * inside
    alb = mix(alb, alb * .62, .7 * pit * inside); smooth = mix(smooth, .22 + .1 * pit, inside)
    alb = mix(alb, POLY_LIT * .9, .25 * smoothstep(.62, .8, d) * inside * smoothstep(.003, .02, ctx.cvx))
    burn = smoothstep(2.6, .4, np.abs(sd + .6)) * side_m
    burn = burn * (.6 + .5 * fbm(np.stack([zz * .5, yy * .5], -1), 3, seed=49))
    alb = mix(alb, mix(BURN, BURN_GLOSS, smoothstep(.5, 1.0, burn)), .8 * np.clip(burn, 0, 1)); smooth = mix(smooth, .5, .6 * np.clip(burn, 0, 1))
    h = h + .05 * np.clip(burn, 0, 1)
    zc = (M.grip_back(y) + M.grip_front(y)) / 2
    strap = smoothstep(0, 8, np.abs(z - zc) - 25.0) * smoothstep(.3, .0, np.abs(ctx.N[..., 0]))
    alb = mix(alb, POLY_OIL * 1.2, .35 * strap); smooth = smooth + .12 * strap
    base = smoothstep(M.GRIP_Y[1] + 9, M.GRIP_Y[1] + 1, y); alb = mix(alb, GRIME, .35 * base * smoothstep(.4, .7, fbm(P * .1, 3, seed=43)))
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .7), height=h * .001)


def paint_frame_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=51); a = POLY * .55 * (.8 + .4 * m)[..., None]; a = mix(a, SOOT, .5 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .2, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- old brass
def paint_oldbrass(ctx):
    """Old brass: dark and tarnished on the faces nobody touches and in every hollow (a touch of verdigris deep in
    them), bright and warm on the edges and the high points the fingers work (trigger face, lever paddles, hammer
    spur, the base plate's lip)."""
    P = ctx.P; px = max(ctx.mm_per_texel)
    alb, smooth, h = bright_metal(ctx, OLDBRASS, 331, .62)
    tar = np.clip(smoothstep(.6, .25, ctx.ao) * .8 + smoothstep(.0, -.08, ctx.cvx) * .8 + .5 * smoothstep(.4, .7, fbm(P * .22, 3, seed=332)), 0, 1)
    pol = np.clip(edge_wear(ctx, .01, .04, 333) * 1.5, 0, 1)
    tar = tar * (1 - pol)
    alb = mix(alb, TARNISH * (.8 + .4 * fbm(P * .5, 2, seed=334))[..., None], .65 * tar); smooth = smooth - .28 * tar
    alb = mix(alb, VERDI, .3 * tar * smoothstep(.65, .85, fbm(P * .3, 3, seed=336)) * smoothstep(.6, .3, ctx.ao))
    alb = mix(alb, BRASS * 1.08, .45 * pol); smooth = mix(smooth, .78, pol)
    sc = scratches(P, .7, 335, px=px); alb = mix(alb, BRASS * .75, .3 * sc); smooth = smooth - .08 * sc
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h)


# ------------------------------------------------------------------------------------------- steel, sights, barrel
def dark_park(ctx, tone, seed):
    """Parkerised steel without parkerised()'s bright edge flare: only the sharpest edges rub to dull steel."""
    P = ctx.P; grain = value(P * 4.0, seed); m = fbm(P * .06, 3, seed=seed + 1)
    alb = tone * (.82 + .3 * m + .12 * (grain - .5))[..., None]; smooth = .28 + .06 * (grain - .5); h = .006 * (grain - .5)
    w = edge_wear(ctx, .03, .07, seed + 5) * .6; alb = mix(alb, STEEL * .38, w); smooth = mix(smooth, .38, w)
    g = crevice(ctx); alb = mix(alb, SOOT, .5 * g)
    return alb.astype(F32), np.clip(smooth, .05, .38).astype(F32), h.astype(F32)


def paint_steel_dark(ctx):
    a, s, h = dark_park(ctx, STEEL_DARK, 161); return dict(albedo=a, smooth=s, height=h * .001)


def paint_sight(ctx):
    """Parkerised sights; the front post carries a red dot on its rear face, each rear blade a pale dot either side of
    the notch (the shooter's view: two pale dots and a red one, framed by the moth's red eyes)."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = dark_park(ctx, STEEL_DARK * .8, 171); smooth = np.minimum(smooth, .34)
    back = smoothstep(-.6, -.85, ctx.N[..., 2])
    if name.startswith('fs') and not name.startswith('fs.base'):
        yc = float(M.D.sight_y(M.FRONT_SIGHT_Z[0])) - 2.6; d = np.hypot(x, y - yc) - 1.7
        dot = aa(d, ctx) * back
        alb = mix(alb, mix(RED_LIT, RED_EYE, smoothstep(-1.2, .5, d)), dot); smooth = mix(smooth, .6, dot)
    if name.startswith('rs.') and not name.startswith(('rs.base', 'rs.notch')):
        d = np.hypot(np.abs(x) - 6.0, y - (M.D.REAR_SIGHT[1] - .5)) - 1.6
        dot = aa(d, ctx) * back
        alb = mix(alb, BONE * .9, dot); smooth = mix(smooth, .5, dot)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_barrel(ctx):
    """Blackened steel, worn bright where the slide rides on the hood's top and the barrel's sides; fouled toward
    the chamber; the crown bright with carbon in the bore's mouth."""
    P = ctx.P; z = P[..., 2]; alb, smooth, h = bright_metal(ctx, STEEL * .32, 181, .5, fouling=.3)
    w = np.clip(edge_wear(ctx, .012, .04, 182) * 1.2 + .4 * up(ctx) * smoothstep(.5, .75, fbm(P * np.array([.4, .4, .03], F32), 3, seed=183)), 0, 1)
    alb = mix(alb, STEEL * .8, .6 * w); smooth = mix(smooth, .62, w)
    crown = smoothstep(M.MUZZLE_Z - 1.5, M.MUZZLE_Z - .2, z) * smoothstep(.6, .9, ctx.N[..., 2])
    r = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
    alb = mix(alb, STEEL * .85, .6 * crown * smoothstep(5.0, 6.0, r)); alb = mix(alb, SOOT, .7 * crown * smoothstep(5.6, 4.6, r))
    return dict(albedo=alb, smooth=smooth, height=h)


# ------------------------------------------------------------------------------------------- magazine
def paint_mag(ctx):
    """Black oxide steel: rubbed to bright steel on the edges and in long streaks where it slides in and out of the
    well, oily."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = bright_metal(ctx, OXIDE, 341, .5)
    slide = smoothstep(.62, .82, fbm(np.stack([x * .5, y * .02, z * .5], -1), 4, seed=342))
    w = np.clip(edge_wear(ctx, .012, .045, 343) * 1.1 + .45 * slide, 0, 1)
    alb = mix(alb, STEEL * .7, .55 * w); smooth = mix(smooth, .58, w)
    sc = scratches(P, .5, 344, px=max(ctx.mm_per_texel)); alb = mix(alb, STEEL * .6, .3 * sc)
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=h)


def paint_follower(ctx):
    a, s, h = polymer(ctx, seed=71, tone=POLY * 1.3, scuff=.2, dust=0.0); return dict(albedo=a, smooth=s, height=h * .001)


def paint_lips(ctx):
    a, s_, h = bright_metal(ctx, STEEL * .5, 197, .42, fouling=.6); return dict(albedo=a, smooth=s_, height=h)


def paint_casing(ctx):
    a, s_, h = bright_metal(ctx, BRASS, 198, .7); return dict(albedo=a, smooth=s_, height=h)


def paint_bullet(ctx):
    a, s_, h = bright_metal(ctx, COPPER * .9, 199, .62); return dict(albedo=a, smooth=s_, height=h)


PAINTERS = dict(slide=paint_slide, slide_in=paint_slide_in, cavity=paint_cavity, sight=paint_sight, oldbrass=paint_oldbrass, frame=paint_frame,
                frame_in=paint_frame_in, grip=paint_grip, steel_dark=paint_steel_dark, barrel=paint_barrel, mag=paint_mag, follower=paint_follower,
                lips=paint_lips, casing=paint_casing, bullet=paint_bullet)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


# ------------------------------------------------------------------------------------------- flat design check
def _flat(L, U, V, left=False):
    """A flat colour sketch of the moth layers (no brush), over the aubergine slide."""
    img = np.zeros(U.shape + (3,), F32) + AUB
    s, c = L['s'], L['c']
    hind = L['hindtail'] < 0
    rb = np.hypot(U - HIND_BASE[0], V - HIND_BASE[1])
    hc = mix(EMBER_DEEP, HEMBER, smoothstep(6.0, 36.0, rb))
    ang = np.arctan2(V - HIND_BASE[1], HIND_BASE[0] - U)
    vein = smoothstep(.9, .35, np.abs(np.mod(ang * 9.0 / np.pi + .5, 1.0) - .5) * rb * np.pi / 9.0) * smoothstep(14.0, 24.0, rb)
    hc = mix(hc, EMBER_DEEP, .5 * vein)
    marg = smoothstep(-4.6, -3.4, L['hind'] + .9 * np.sin(U * .62 + V * .3))
    hc = mix(hc, CHAR, marg)
    img[hind] = hc[hind]
    img[hind & (L['hindtail'] > -.9)] = ASH_SHADE
    spot = L['spot']; inside = hind & (spot < 0)
    img[inside] = CHAR
    img[inside & (spot < -3.0)] = BONE * .92
    rp = np.clip(L['pupil'], 0, None)
    iris = mix(mix(EMBER_LIT, HEMBER, smoothstep(1.5, 10.0, rp)), BLOOD, smoothstep(7.0, 12.5, rp))
    m = inside & (spot < -5.8); img[m] = iris[m]
    pup = L['pupil'] < 1.6; img[inside & pup] = CHAR * .6
    if not left: img[L['pupil'] < 0] = (.02, .02, .02)
    gl = np.hypot(U - (PORT_U + PORT_HU - 6.0), V - (PORT_V - PORT_HV - 3.4)) < 2.2; img[inside & gl] = GLINT
    fore = L['fore'] < 0; img[fore] = ASH
    img[fore & (fore_streaks(s, c) > .5)] = CHAR
    img[fore & (L['termen'] + 1.0 * np.sin(U * .7 + V * .5) < 3.3)] = CHAR
    body = (np.minimum.reduce([L['abdomen'], L['thorax'], L['head']]) < 0); img[body] = FUR
    img[body & (L['abdomen'] < -1) & (abdomen_bands(U, V) > .5)] = HEMBER
    img[(L['eye'] < 0)] = RED_EYE
    img[L['ant'] < 0] = ANTENNA
    return img


def _surface_x(y):
    """The right flank's x at height y (shoulder, upper tier, ledge, lower tier)."""
    ys = M.SL_TOP - M.SL_B
    return np.where(y > ys, M.UP_HW - M.SL_B + np.sqrt(np.clip(M.SL_B ** 2 - (y - ys) ** 2, 0, None)), np.where(y > M.LEDGE_Y, M.UP_HW, M.SL_HW))


def design_preview(path, scale=5):
    """Flat sketches before any bake: the unwrapped slide (z along, v down from the top centre to both bottom edges),
    the right and left sides as they project (z, y) inside the slide's outline with the port, serrations and lever,
    the top (z, x), and the right side resampled to the pixels a Quest 3 gives the gun at 1.5, 3 and 6 m."""
    from PIL import Image
    def to_img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    bg = np.array([.30, .32, .36], F32) ** 2.2
    z0, z1 = M.SL_Z[0] - 6.0, M.SL_Z[1] + 6.0
    zs = np.arange(z0, z1, 1 / scale, dtype=F32)
    vs = np.arange(-V_BOTTOM, V_BOTTOM, 1 / scale, dtype=F32); Z, Vs = np.meshgrid(zs, vs)
    L = moth_layers(Z, np.abs(Vs)); img = _flat(L, Z, np.abs(Vs))
    for vb in (V_SHOULDER, V_FLANK, V_LEDGE, V_LOWER):
        for sg in (1, -1): img[np.abs(Vs - sg * vb) < .5 / scale * 2] = (.5, .5, .5)
    a = to_img(img)
    sides = []
    for left in (False, True):
        ys = np.arange(M.SL_TOP + 4.0, M.SL_BOT - 4.0, -1 / scale, dtype=F32); Z2, Y2 = np.meshgrid(zs, ys)
        V2 = slide_v(_surface_x(Y2), Y2); L2 = moth_layers(Z2, V2); im = _flat(L2, Z2, V2, left)
        lo = M.lower_outline(); up_ = M.upper_outline()
        ins = (sd_polygon(Z2, Y2, lo) < 0) | (sd_polygon(Z2, Y2, up_) < 0)
        if not left:
            port = sd_box(Z2, Y2, PORT_U, (M.PORT['y'][0] + M.PORT['y'][1]) / 2, PORT_HU - .9, PORT_HV - .9, 3.0) < 0; im[port] = (.03, .03, .035)
        for lp in M.serration_loops(): im[sd_polygon(Z2, Y2, lp) < 0] *= .45
        im[np.abs(Y2 - M.LEDGE_Y) < .25] *= .6
        lever = M.F([(81.0, 54.0), (81.0, 61.0), (75.0, 63.0), (60.5, 58.0), (58.5, 54.5), (62.0, 52.5)], [3.4, 3.4, 2.6, 2.0, 1.6, 2.2], seg=.8)
        im[sd_polygon(Z2, Y2, lever) < 0] = OLDBRASS * .8
        im[~ins] = bg
        if left: im = im[:, ::-1]
        sides.append(to_img(im))
    xs3 = np.arange(M.UP_HW, -M.UP_HW, -1 / scale, dtype=F32); Z3, X3 = np.meshgrid(zs, xs3)
    yy = np.where(np.abs(X3) < M.UP_HW - M.SL_B, M.SL_TOP, M.SL_TOP - M.SL_B + np.sqrt(np.clip(M.SL_B ** 2 - (np.abs(X3) - (M.UP_HW - M.SL_B)) ** 2, 0, None)))
    V3 = slide_v(X3, yy); L3 = moth_layers(Z3, V3); c3 = to_img(_flat(L3, Z3, V3))
    # game distance: the whole gun is ~282 model mm = 0.197 m in the world; Quest 3 ~25 px per degree
    dist = []
    for metres in (1.5, 3.0, 6.0):
        px = 2 * np.degrees(np.arctan(.197 / 2 / metres)) * 25.0; k = px / 282.0 / scale
        sm = sides[0].resize((max(1, round(sides[0].width * k)), max(1, round(sides[0].height * k))), Image.LANCZOS)
        up = max(1, int(sides[0].width / 2 / sm.width)); dist.append(sm.resize((sm.width * up, sm.height * up), Image.NEAREST))
    W = a.width; H = a.height + sum(s_.height for s_ in sides) + c3.height + max(d.height for d in dist) + 80
    out = Image.new('RGB', (W, H), (20, 20, 22)); yo = 0
    for im in [a] + sides + [c3]: out.paste(im, (0, yo)); yo += im.height + 20
    xo = 0
    for d in dist: out.paste(d, (xo, yo)); xo += d.width + 20
    out.save(path)
    return path
