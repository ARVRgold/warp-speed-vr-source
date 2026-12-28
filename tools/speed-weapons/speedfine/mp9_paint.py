"""WIDOW paint for the MP9: a crypt gun. Every finish and motif is a procedure of the texel's model position (mm),
normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

The receiver is hand-painted like the old bronze of a tomb gate gone green: a mottled, powdery verdigris, crusted
dark in every hollow, streaked by run-off, rubbed through to warm copper on the sharpest edges and where hands work.
A black web is brushed across each flank from a hub ahead of the port (long radials, sagging spiral threads), and a
black widow sits in it on each side facing the muzzle: glossy black, a blood-red hourglass on the abdomen, eight
thick jointed legs. Black polymer lower, grip and stock (the grip and foregrip stippled by hand), blood-red enamel on
every reload touch point, black-oxide rail, a heat-tinted blackened suppressor, galvanised barbed wire gone rusty.

Matte finishes are dielectric (fine/PROCEDURE.md); worn copper on the receiver is a lighter, smoother dielectric.
"""
import numpy as np
from fine.noise import fbm, value, cells, smoothstep, mix, srgb, warp
from . import mp9_model as M
from .mk18_paint import (F32, sd_circle, sd_polyline, sd_polygon, smin, hand, edge_wear, crevice, scratches, up, aa, brushed, enamel,
                         bright_metal, paint_cavity, GRIME, SOOT, STEEL, STEEL_DARK, BRASS, COPPER)
from .px4_paint import polymer, dark_park, _spline, _ellipse, POLY, POLY_LIT, POLY_OIL, DUST

# ------------------------------------------------------------------------------------------- palette (linear)
VERD = srgb('#5f8d79'); VERD_PALE = srgb('#93bba6'); VERD_DARK = srgb('#335a4b'); VERD_CRUST = srgb('#15241f'); VERD_BROWN = srgb('#3d3a2a')
CU = srgb('#b0683d'); CU_DARK = srgb('#5e3520'); CU_LIT = srgb('#dd9663')
WEB = srgb('#0d0e0e'); WIDOW = srgb('#0a0a0b'); WIDOW_SHEEN = srgb('#8d9aa0'); HOUR = srgb('#c1160c'); HOUR_LIT = srgb('#ff4a2a'); HOUR_DEEP = srgb('#5d0805')
RED = srgb('#8e0f0b'); RED_LIT = srgb('#cf2a1c'); RED_DEEP = srgb('#3e0604')
OXIDE = srgb('#16171a'); MAG_POLY = srgb('#1b1b1e')
SUPP = srgb('#1a1a1c'); STRAW = srgb('#8a6a34'); HEATBLUE = srgb('#26385e'); HEATPURPLE = srgb('#4a2c4e')
GALV = np.array([.50, .51, .52], F32); RUST = srgb('#6b3517'); RUST_LIT = srgb('#a8592a')
INSIDE = srgb('#101312')

METAL = {'steel', 'steel_in', 'carrier', 'carrier_dark', 'lips', 'brass', 'copper', 'wire'}


def metallic(chart):
    return 1.0 if chart.material in METAL else 0.0


# ------------------------------------------------------------------------------------------- design space on the receiver
def rec_v(P, N, name):
    """Unwrapped height on the upper receiver: y on the flanks, continued over the rounded top edge onto the top
    strip beside the rail (so radials and legs carry on over the edge), and under the bottom edge."""
    x, y = P[..., 0], P[..., 1]; ax = np.abs(x)
    if name.startswith('skirt') or name.startswith('nose'): return y
    over = np.maximum(0.0, M.RHW - ax)
    return np.where(y > 60.0, y + over, np.where(y < 30.0, y - over, y))


HUB = (150.0, 48.0)
RADIALS = np.radians([6.0, 33.0, 64.0, 92.0, 121.0, 151.0, 178.0, 205.0, 236.0, 266.0, 296.0, 327.0])
RINGS = [27.0, 35.0, 44.0, 54.0, 65.5, 78.5, 93.5, 111.0, 131.0, 155.0, 184.0, 218.0]   # a free zone round the hub, then wider apart outward


def web_sd(u, v, seed):
    """Signed distance (mm, negative inside the paint) of the brushed web in design space: radials from the hub and
    sagging spiral threads between them, each thread a stroke of slowly varying width."""
    du, dv = u - HUB[0], v - HUB[1]; r = np.hypot(du, dv); th = np.mod(np.arctan2(dv, du), 2 * np.pi)
    rad = RADIALS + np.radians(3.0) * np.sin(np.arange(len(RADIALS)) * 2.3 + seed)
    # radials: distance to the nearest spoke (only on its outward side)
    d_rad = np.full(u.shape, 1e9, F32)
    for a in rad:
        c, s = np.cos(a), np.sin(a); along = du * c + dv * s; across = np.abs(-du * s + dv * c)
        w = 1.15 + .25 * np.sin(along * .05 + a * 3)
        d_rad = np.minimum(d_rad, np.where(along > 4.0, across - w, 1e9))
    # spiral threads: between spoke i and i+1 the thread at ring k sags toward the hub (a catenary-ish arc)
    order = np.argsort(np.mod(rad, 2 * np.pi)); ra = np.mod(rad[order], 2 * np.pi)
    ra_next = np.r_[ra[1:], ra[0] + 2 * np.pi]
    thx = np.where(th < ra[0], th + 2 * np.pi, th)
    idx = np.clip(np.searchsorted(ra, thx, side='right') - 1, 0, len(ra) - 1)
    a0 = ra[idx]; a1 = ra_next[idx]; f = np.clip((thx - a0) / (a1 - a0), 0, 1)
    sag = np.sin(np.pi * f)
    d_ring = np.full(u.shape, 1e9, F32)
    for k, rk in enumerate(RINGS):
        rr = rk * (1 + .045 * np.sin(idx * 1.7 + k * .9 + seed)) * (1 - .13 * sag)
        w = .85 + .2 * np.sin(thx * 3.0 + k)
        d_ring = np.minimum(d_ring, np.abs(r - rr) - w)
    return np.minimum(d_rad, d_ring), r


# the widow, dorsal view, facing the muzzle (+z), centred on the web's hub
CEPH_C, CEPH_A, CEPH_B = (154.5, 48.0), 10.0, 8.2
ABD = _spline([(143.0, 48.0), (141.0, 56.5), (133.5, 63.5), (121.0, 66.0), (107.5, 63.0), (99.0, 55.0), (97.5, 45.0), (102.0, 36.0),
               (113.0, 30.5), (128.0, 31.0), (139.0, 38.0)], 10)
HOURGLASS = _spline([(110.5, 56.5), (115.0, 59.4), (121.0, 60.3), (127.0, 59.4), (131.5, 56.5), (124.6, 48.7), (124.6, 47.3), (131.5, 39.5), (127.0, 36.6),
                     (121.0, 35.7), (115.0, 36.6), (110.5, 39.5), (117.4, 47.3), (117.4, 48.7)], 5)   # round bulbs, a wide neck: a red blob at range, never a glyph
LEGS_UP = [[(160.0, 53.0), (172.0, 67.0), (190.0, 74.5), (205.0, 72.0), (214.0, 65.5)],
           [(157.5, 55.5), (162.0, 70.0), (173.0, 78.0), (188.0, 79.5)],
           [(151.5, 55.8), (146.0, 70.0), (135.0, 77.5), (123.0, 77.0)],
           [(148.5, 54.0), (139.0, 66.5), (118.0, 72.5), (97.0, 69.0), (89.0, 63.0)]]
LEG_W = [(4.4, 1.7), (4.0, 1.7), (3.8, 1.6), (4.4, 1.7)]


def widow_layers(u, v):
    """Signed distances (mm) of the widow's parts in design space."""
    L = {}
    L['ceph'] = np.hypot((u - CEPH_C[0]) / CEPH_A, (v - CEPH_C[1]) / CEPH_B) * min(CEPH_A, CEPH_B) - min(CEPH_A, CEPH_B)
    L['abd'] = sd_polygon(u, v, ABD)
    L['abd_lit'] = sd_polygon(u + 1.4, v - 2.0, ABD); L['abd_dark'] = sd_polygon(u - 1.0, v + 1.6, ABD)
    L['fangs'] = np.minimum(sd_circle(u, v, 165.0, 50.4, 2.3), sd_circle(u, v, 165.0, 45.6, 2.3))
    L['pedicel'] = np.hypot((u - 143.0) / 4.0, (v - 48.0) / 2.6) * 2.6 - 2.6
    legs = np.full(u.shape, 1e9, F32)
    for side in (1, -1):
        for pts, (w0, w1) in zip(LEGS_UP, LEG_W):
            p = np.array(pts, F32); p[:, 1] = HUB[1] + side * (p[:, 1] - HUB[1])
            d, along, total = sd_polyline(u, v, p); t = np.clip(along / total, 0, 1)
            w = (w0 + (w1 - w0) * t ** .8) / 2
            legs = np.minimum(legs, d - w)
            for j in (1, 2):                                       # knees: a small swelling at each joint
                legs = np.minimum(legs, sd_circle(u, v, p[j, 0], p[j, 1], (w0 + (w1 - w0) * j / len(p)) / 2 + .7))
    L['legs'] = legs
    body = smin(smin(L['ceph'], L['abd'], 1.5), L['pedicel'], 1.2); body = smin(body, L['fangs'], .8)
    L['body'] = body; L['all'] = smin(body, legs, 1.0)
    L['hour'] = sd_polygon(u, v, HOURGLASS)
    # gloss: a crescent along the abdomen's upper front rim (the inner outline minus a copy moved back and down)
    L['shine'] = np.maximum(np.maximum(L['abd'] + 1.6, -sd_polygon(u + 2.2, v + 2.8, ABD)), 110.0 - u)
    L['ceph_shine'] = np.hypot((u - 156.0) / 4.0, (v - 52.0) / 1.4) * 1.4 - 1.4
    return L


# ------------------------------------------------------------------------------------------- the receiver: verdigris
def hand_rub(P):
    """0..1 where hands work the receiver: round the charging slot (left), along the top edges, the front edges."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    slot = smoothstep(-12.0, -19.0, x) * smoothstep(22.0, 6.0, np.abs(y - 64.0)) * smoothstep(-10.0, 4.0, z) * smoothstep(125.0, 108.0, z)
    top = smoothstep(70.0, 78.0, y) * smoothstep(14.0, 19.0, np.abs(x))
    return np.clip(.8 * slot + .5 * top, 0, 1)


def verdigris(ctx, seed=11):
    """A powdery, mottled patina over copper: three greens in blotches, a fine grain, dark crust packed into every
    hollow and run-off streaks below features, brown grime low down; rubbed through to copper as a line on the sharp
    edges and where hands work; pale hairline scratches; a little dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    blot = fbm(warp(P * .035, 1.2, 1.0, seed=seed, octaves=2), 4, seed=seed + 1); fine = fbm(P * .2, 3, seed=seed + 2); grain = value(P * 2.2, seed + 3)
    pock = fbm(warp(P * .11, .8, 1.0, seed=seed + 12, octaves=2), 3, seed=seed + 13)        # small powdery blooms, not sky-like clouds
    alb = mix(VERD_DARK, VERD, smoothstep(.32, .58, blot + .3 * (pock - .5)))
    alb = mix(alb, VERD_PALE, .55 * smoothstep(.64, .74, pock + .2 * (blot - .5) + .1 * (fine - .5) + .05 * (grain - .5)))   # crusty, sharp-edged blooms
    side = np.abs(ctx.N[..., 0]) > .5
    pd, pr, _ = cells(np.stack([z * .7, np.where(side, y, x) * .7], -1), seed + 15)                   # round dark pits in the crust
    spk = smoothstep(.26, .14, pd) * smoothstep(.55, .75, pr) * smoothstep(.35, .6, fine + .2)
    alb = alb * (.88 + .16 * (fine - .5) + .12 * (grain - .5) - .22 * spk)[..., None]
    smooth = .26 + .05 * (fine - .5); h = .006 * (grain - .5) + .01 * (blot - .5)
    # crust in hollows, and dark run-off streaks hanging below the port, the slot, the pins and the rail
    g = crevice(ctx); alb = mix(alb, VERD_CRUST, .75 * g); smooth = smooth - .08 * g; h = h + .01 * g
    run = smoothstep(.55, .8, fbm(np.stack([z * .07, y * .012, x * .07], -1), 4, seed=seed + 4)) * smoothstep(.35, .6, np.abs(ctx.N[..., 0]))
    alb = mix(alb, VERD_CRUST * 1.3, .5 * run * smoothstep(75.0, 30.0, y))
    alb = mix(alb, VERD_BROWN, .45 * smoothstep(40.0, 8.0, y) * smoothstep(.35, .7, fbm(P * .06, 3, seed=seed + 5)))
    alb = mix(alb, VERD_BROWN * .7, .3 * smoothstep(.6, .85, fbm(P * .045, 3, seed=seed + 14)))       # handled grime, anywhere
    # copper through the patina: the sharpest edges as one line, hand-worked areas as ragged islands
    w = np.clip(edge_wear(ctx, .025, .065, seed + 6) * 1.5, 0, 1)
    rub = hand_rub(P) * smoothstep(.52, .62, fbm(warp(P * .14, 1.0, 1.0, seed=seed + 7, octaves=2), 3, seed=seed + 8) + .25 * smoothstep(.01, .05, ctx.cvx))
    cu = np.clip(w + .8 * rub, 0, 1)
    cucol = mix(CU_DARK, CU, smoothstep(.2, .7, fine)); cucol = mix(cucol, CU_LIT, .5 * smoothstep(.05, .09, ctx.cvx))
    alb = mix(alb, cucol, cu); smooth = mix(smooth, .55, cu); h = h - .012 * cu
    s = scratches(P, .4, seed + 9, px=px); alb = mix(alb, VERD_PALE * 1.15, .3 * s); h = h - .005 * s
    d = up(ctx) * smoothstep(.62, .85, fbm(P * .08, 3, seed=seed + 10)) * .12; alb = mix(alb, DUST, d)
    return alb.astype(F32), np.clip(smooth, .05, .8).astype(F32), h.astype(F32), cu


def paint_widow(alb, smooth, h, ctx, seed=600):
    """The web and the widow, hand-brushed in black enamel over the verdigris (dark over pale goes on flat: no
    thinning streaks), the hourglass in blood red, a cold gloss highlight on the abdomen."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    face = smoothstep(.55, .38, np.abs(ctx.N[..., 2]))                     # not on the end faces or the rear slope (a clipped stroke there)
    face = face * (1 - smoothstep(-74.0, -80.0, z) * smoothstep(52.0, 58.0, y))   # nor the rear slope's rim, where the unwrap jumps
    v0 = rec_v(P, ctx.N, name); sgn = np.sign(x) + (x == 0)
    zz, vv = hand(z, v0, seed + int(sgn.mean() > 0), .4, .08)
    # --- the web: a dark ground glow round the hub first (the painter's lighter ground for the spider)
    wd, r = web_sd(zz, vv, seed=1.0 if x.mean() > 0 else 2.3)
    glow = smoothstep(70.0, 25.0, r) * face
    alb = mix(alb, VERD_PALE, .3 * glow * smoothstep(.3, .6, fbm(P * .05, 2, seed=seed + 1)))
    L = widow_layers(zz, vv)
    keep = smoothstep(-1.0, 2.0, L['all'])                                # the web stops at the spider's outline
    webcov = aa(wd + .35 * (value(np.stack([zz * .3, vv * .3], -1), seed + 2) - .5), ctx) * face * keep
    alb, smooth, h, _ = enamel(alb, smooth, h, webcov, WEB, ctx, seed + 3, streak=0.0, chip=.12, gloss=.2, thick=.025, wear_edges=.7,
                               dirt=VERD_CRUST, age=np.ones(3, F32))
    # --- the widow: flat glossy black, chipped little
    cov = aa(L['all'] + .25 * (value(np.stack([zz * .5, vv * .5], -1), seed + 4) - .5), ctx) * face
    alb, smooth, h, cw = enamel(alb, smooth, h, cov, WIDOW, ctx, seed + 5, streak=0.0, chip=.05, gloss=.12, thick=.05, wear_edges=.5,
                                dirt=GRIME, age=np.ones(3, F32))
    # body form: a cold gloss crescent along the abdomen's lit rim and a small one on the cephalothorax
    sheen = aa(L['shine'], ctx, 2.5) * cw * (.6 + .4 * smoothstep(110.0, 130.0, zz))
    alb = mix(alb, WIDOW_SHEEN, .38 * sheen); smooth = mix(smooth, .55, sheen)
    alb = mix(alb, WIDOW_SHEEN * .8, .4 * aa(L['ceph_shine'], ctx, 2.0) * cw)
    # the hourglass, blood red, lit above, deep below
    hc = mix(HOUR_LIT, HOUR, smoothstep(57.0, 50.0, vv)); hc = mix(hc, HOUR_DEEP, .55 * smoothstep(44.0, 38.0, vv))
    hcov = aa(L['hour'], ctx) * face
    alb, smooth, h, _ = enamel(alb, smooth, h, hcov, hc, ctx, seed + 6, streak=0.0, chip=.06, gloss=.45, thick=.04, wear_edges=.6, dirt=GRIME,
                               age=np.ones(3, F32))
    return alb, smooth, h


def paint_rec(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h, cu = verdigris(ctx)
    if not name.startswith('nose'):                                       # the web stays on the receiver; the nose block is plain patina
        alb, smooth, h = paint_widow(alb, smooth, h, ctx)
    # carbon blown out of the port onto the right flank behind and below it; soot round the nose
    pz, py = M.PORT['z'], M.PORT['y']
    port = smoothstep(14, 20, x) * np.exp(-((z - pz[0] + 6) / 24) ** 2) * np.exp(-((y - py[0] - 4) / 12) ** 2)
    carbon = np.clip(port * 1.4, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=31))
    alb = mix(alb, SOOT, .55 * carbon); smooth = smooth - .12 * carbon
    nose = smoothstep(M.NOSE_Z[1] - 3, M.NOSE_Z[1] - .5, z) * smoothstep(.4, .9, ctx.N[..., 2]) * smoothstep(.3, .7, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .6 * nose)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_rec_in(ctx):
    P = ctx.P; m = fbm(P * .08, 3, seed=41); a = INSIDE * (.8 + .4 * m)[..., None]
    a = mix(a, SOOT, .5 * smoothstep(.4, .75, fbm(P * .12, 3, seed=42)) + .3 * crevice(ctx))
    w = edge_wear(ctx, .014, .04, 43); a = mix(a, CU_DARK, .6 * w)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .25, F32), height=np.zeros(m.shape, F32))


# ------------------------------------------------------------------------------------------- black polymer
def lower_hands(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    trig = smoothstep(30.0, 8.0, np.abs(z - 92.0)) * smoothstep(-40.0, 0.0, y)
    return np.clip(.6 * trig, 0, 1)


def paint_poly(ctx):
    P = ctx.P; name = ctx.chart.name
    hands = lower_hands(P) if name.startswith('frame') else None
    alb, smooth, h = polymer(ctx, seed=21, hands=hands, scuff=.8 if not name.startswith(('butt', 'stockarm')) else 1.0)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def _panel_sd(z, y, back, front, top, bot, r=5.0, inset=8.0):
    dz = np.maximum(back + inset - z, z - (front - inset)); dy = np.maximum(y - top, bot - y)
    q = np.stack([np.maximum(dz + r, 0), np.maximum(dy + r, 0)], -1)
    return np.hypot(q[..., 0], q[..., 1]) + np.minimum(np.maximum(dz, dy) + r, 0) - r


def stipple(alb, smooth, h, ctx, sd, seed):
    """A panel stippled by hand with a hot iron: a dense field of small melted pits, the border ragged and burnt."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    side_m = smoothstep(.25, .55, np.abs(ctx.N[..., 0]))
    inside = smoothstep(.4, -.4, sd) * side_m
    d, rnd, _ = cells(np.stack([z * .62 + x * .2, y * .62, x * .3], -1), seed=seed)
    pit = smoothstep(.42, .12, d) * (.7 + .3 * rnd)
    h = h - .1 * pit * inside + .03 * smoothstep(.5, .7, d) * inside
    alb = mix(alb, alb * .62, .7 * pit * inside); smooth = mix(smooth, .22 + .1 * pit, inside)
    alb = mix(alb, POLY_LIT * .9, .25 * smoothstep(.62, .8, d) * inside * smoothstep(.003, .02, ctx.cvx))
    burn = smoothstep(2.4, .4, np.abs(sd + .6)) * side_m * (.6 + .5 * fbm(np.stack([z * .5, y * .5], -1), 3, seed=seed + 1))
    alb = mix(alb, srgb('#22150c'), .75 * np.clip(burn, 0, 1)); smooth = mix(smooth, .48, .6 * np.clip(burn, 0, 1)); h = h + .05 * np.clip(burn, 0, 1)
    return alb, smooth, h


def paint_grip(ctx):
    """Grip and foregrip: black polymer with a hand-stippled panel on each side, polished straps, grime at the base."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = polymer(ctx, seed=41, hands=np.clip(.5 + .5 * smoothstep(-15, -50, y), 0, 1), scuff=.5, dust=.2)
    zz, yy = hand(z, y, 47, .6, .15); jag = (fbm(np.stack([zz * .35, yy * .35], -1), 3, seed=48) - .5) * 2.4
    if name.startswith('fgrip'):
        zc = M.fg_zc(yy); sd = _panel_sd(zz, yy, zc - 21.0, zc + 21.0, -14.0, M.FG_Y[1] + 10.0, inset=7.0) + jag; base_y = M.FG_Y[1]
    else:
        yb = np.clip(yy, M.GRIP_Y[1], -12.0)
        sd = _panel_sd(zz, yy, M.grip_back(yb), M.grip_front(yb), -16.0, M.GRIP_Y[1] + 10.0, inset=8.0) + jag; base_y = M.GRIP_Y[1]
    alb, smooth, h = stipple(alb, smooth, h, ctx, sd, 44)
    base = smoothstep(base_y + 9, base_y + 1, y); alb = mix(alb, GRIME, .35 * base * smoothstep(.4, .7, fbm(P * .1, 3, seed=43)))
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .7), height=h * .001)


def paint_poly_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=51); a = POLY * .55 * (.8 + .4 * m)[..., None]; a = mix(a, SOOT, .5 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .2, F32), height=np.zeros(m.shape, F32))


def paint_rubber(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=61); a = srgb('#0f0f10') * (.85 + .3 * m)[..., None]
    a = mix(a, GRIME * .8, .5 * smoothstep(.55, .8, fbm(P * .05, 3, seed=62)) + .3 * crevice(ctx))
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .18, F32), height=(.01 * (value(P * 3, 63) - .5)).astype(F32) * .001)


# ------------------------------------------------------------------------------------------- red touch points
def paint_red(ctx):
    """Blood-red enamel brushed over steel on every reload touch point: chipped, rubbed to dark steel on the edges
    and the faces the fingers work, darker and dirtier in the hollows."""
    P = ctx.P
    base, s0, h0 = dark_park(ctx, STEEL_DARK, 351)
    m = fbm(P * .12, 3, seed=352)
    col = mix(RED_DEEP, RED, smoothstep(.2, .6, m)); col = mix(col, RED_LIT, .35 * up(ctx) * smoothstep(.5, .8, m))
    alb, smooth, h, c = enamel(base, s0, h0, np.ones(m.shape, F32), col, ctx, 353, streak=.2, chip=.3, gloss=.5, thick=.04, wear_edges=1.0,
                               under=STEEL * .35, dirt=GRIME, age=np.array([.9, .85, .85], F32))
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- steel parts
def paint_rail(ctx):
    a, s, h = dark_park(ctx, OXIDE, 161)
    a = mix(a, VERD_CRUST, .25 * crevice(ctx) * smoothstep(.5, .75, fbm(ctx.P * .1, 3, seed=162)))      # patina crept onto the rail
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel_dark(ctx):
    a, s, h = dark_park(ctx, STEEL_DARK, 171); return dict(albedo=a, smooth=s, height=h * .001)


def paint_steel(ctx):
    a, s, h = bright_metal(ctx, STEEL * .55, 181, .5, fouling=.2); return dict(albedo=a, smooth=s, height=h)


def paint_steel_in(ctx):
    a, s, h = bright_metal(ctx, STEEL * .35, 182, .4, fouling=.6); return dict(albedo=a, smooth=s, height=h)


def paint_carrier(ctx):
    a, s, h = bright_metal(ctx, STEEL * .3, 183, .5, fouling=.65); return dict(albedo=a, smooth=s, height=h)


def paint_carrier_dark(ctx):
    a, s, h = bright_metal(ctx, STEEL * .2, 184, .35, fouling=.7); return dict(albedo=a, smooth=s, height=h)


def paint_supp(ctx):
    """Blackened steel can: heat tint creeping back from the front (straw, then blue and purple bands), carbon at the
    crown, the rear clean; the turned rings rubbed to steel on their edges."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    a, s, h = dark_park(ctx, SUPP, 191)
    # heat tint in ragged patches where the first baffles sit, not a smooth band: straw at the patch edges, then
    # purple and blue in the hottest cores; the blacking survives between them
    band = smoothstep(280.0, 320.0, z) * smoothstep(395.0, 335.0, z)
    hp = fbm(P * np.array([.05, .05, .025], F32), 3, seed=194)
    t = np.clip(band * (.45 + .8 * (hp - .5)), 0, 1)
    tint = mix(STRAW * .45, HEATPURPLE * .8, smoothstep(.15, .45, t)); tint = mix(tint, HEATBLUE * .85, smoothstep(.45, .8, t))
    a = mix(a, tint, .3 * smoothstep(.05, .35, t))
    crown = smoothstep(405.0, 420.0, z) * smoothstep(.4, .8, fbm(P * .2, 3, seed=193))
    a = mix(a, SOOT, .7 * crown)
    return dict(albedo=a, smooth=np.clip(s + .06 * t, .05, .45), height=h * .001)


def paint_wire(ctx):
    """Galvanised wire gone rusty in patches, the barbs' points rusted through."""
    P = ctx.P; a, s, h = bright_metal(ctx, GALV * .38, 201, .32)
    rust = smoothstep(.38, .65, fbm(P * .25, 3, seed=202) + .25 * crevice(ctx))
    a = mix(a, mix(RUST, RUST_LIT, value(P * 2.0, 203)), .8 * rust); s = mix(s, .2, rust)
    return dict(albedo=a, smooth=s, height=h)


# ------------------------------------------------------------------------------------------- magazine
def paint_mag(ctx):
    """Black polymer magazine: rubbed smooth and darker in long streaks where it slides in the well, edges scuffed."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = polymer(ctx, seed=81, tone=MAG_POLY, scuff=.7, dust=.3)
    slide = smoothstep(.6, .82, fbm(np.stack([x * .5, y * .02, z * .5], -1), 4, seed=82)) * smoothstep(-130.0, -100.0, y)
    alb = mix(alb, POLY_OIL, .4 * slide); smooth = smooth + .15 * slide
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .7), height=h * .001)


def paint_follower(ctx):
    a, s, h = polymer(ctx, seed=71, tone=POLY * 1.3, scuff=.2, dust=0.0); return dict(albedo=a, smooth=s, height=h * .001)


def paint_lips(ctx):
    a, s_, h = bright_metal(ctx, STEEL * .5, 197, .42, fouling=.6); return dict(albedo=a, smooth=s_, height=h)


def paint_brass(ctx):
    a, s_, h = bright_metal(ctx, BRASS, 198, .7); return dict(albedo=a, smooth=s_, height=h)


def paint_copper(ctx):
    a, s_, h = bright_metal(ctx, COPPER * .9, 199, .62); return dict(albedo=a, smooth=s_, height=h)


PAINTERS = dict(rec=paint_rec, rec_in=paint_rec_in, cavity=paint_cavity, poly=paint_poly, poly_in=paint_poly_in, grip=paint_grip, red=paint_red,
                rail=paint_rail, steel=paint_steel, steel_in=paint_steel_in, steel_dark=paint_steel_dark, carrier=paint_carrier,
                carrier_dark=paint_carrier_dark, supp=paint_supp, wire=paint_wire, rubber=paint_rubber, mag=paint_mag, follower=paint_follower,
                lips=paint_lips, brass=paint_brass, copper=paint_copper)


def paint(ctx):
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


# ------------------------------------------------------------------------------------------- flat design check
def _flat(U, V, seed):
    img = np.zeros(U.shape + (3,), F32) + VERD
    wd, r = web_sd(U, V, seed); L = widow_layers(U, V)
    img[r < 70] = mix(img[r < 70], VERD_PALE, .3)
    img[(wd < 0) & (L['all'] > 1.0)] = WEB
    img[L['all'] < 0] = WIDOW
    img[(L['shine'] < 0) & (L['all'] < 0)] = mix(WIDOW, WIDOW_SHEEN, .5)
    img[L['hour'] < 0] = HOUR
    return img


def design_preview(path, scale=4):
    """Flat sketches before any bake: the right and left flanks as they project (z, y) inside the receiver's outline
    with the port and slot, and the right side resampled to the pixels a Quest 3 gives the gun at 1.5, 3 and 6 m."""
    from PIL import Image
    def to_img(a): return Image.fromarray((np.clip(a, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    bg = np.array([.30, .32, .36], F32) ** 2.2
    zs = np.arange(-110.0, 270.0, 1 / scale, dtype=F32); ys = np.arange(90.0, 0.0, -1 / scale, dtype=F32); Z, Y = np.meshgrid(zs, ys)
    sides = []
    prof = M.F(M.REC_PROFILE, M.REC_PROFILE_R)
    for left in (False, True):
        im = _flat(Z, Y, 2.3 if left else 1.0)
        ins = (sd_polygon(Z, Y, prof) < 0) | ((Y > M.REC_BOT) & (Y < M.STEP_Y) & (Z > -95) & (Z < 236))
        cyz = lambda a: (a[0] + a[1]) / 2  # noqa: E731
        if not left:
            port = (np.abs(Z - cyz(M.PORT['z'])) < 28) & (np.abs(Y - cyz(M.PORT['y'])) < 13); im[port] = (.03, .03, .035)
        else:
            slot = (np.abs(Z - cyz(M.SLOT['z'])) < 55) & (np.abs(Y - cyz(M.SLOT['y'])) < 5); im[slot] = (.03, .03, .035)
            im[np.hypot(Z - 100.0, Y - 64.0) < 8.4] = RED
        im[np.abs(Y - M.STEP_Y) < .3] *= .5
        im[~ins] = bg
        if left: im = im[:, ::-1]
        sides.append(to_img(im))
    dist = []
    for metres in (1.5, 3.0, 6.0):
        px = 2 * np.degrees(np.arctan(.818 / 2 / metres)) * 25.0; k = px / 818.0 / scale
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
