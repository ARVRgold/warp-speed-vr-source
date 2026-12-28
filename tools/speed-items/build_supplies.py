"""Warp Speed 0.2.0 supplies: RATTLE TINS (pistol, smg, rifle, shells, sniper ammo), SCRAP BUNDLE (builds), STASH PACK (backpack).

Usage: python build_supplies.py [pistol smg rifle shells sniper builds backpack ...] [--install]
Ammo tins: a round steel paint tin sprayed in the family's tracer colour (R26TracerStyles), the family's stencil mark
front and back (pistol dot, smg lightning bolt, rifle chevrons, shells pellet cluster, sniper crosshair; no text or numbers) and that
family's cartridges bursting up through a torn lid. Supplies are collected by reach (no collider); drop placement uses the
mesh bounds, so the bottoms stay at y = -75 mm like the old boxes. Manifests drop the separate glyph quad.
"""
import json, os, sys
import numpy as np
import itemkit as K
import itempaint as IP
import geo as G
from itempaint import PAL, FAMILY, mix, ss, fbm, value, warp, srgb

TAU = 2 * np.pi
TIN_R = 74.0
TIN_BOT = -75.0
TIN_TOP = 44.0
HOLE_R = 34.0

# cartridge profiles (axial h, r) mm, base at 0; deliberately oversized so the family reads from across a room
def _case(r, body, shoulder=None, neck_r=None, neck=0, bullet=0, nose=.55, rim=None):
    rim = rim or r * 1.04
    p = [(0, 0), (0, rim), (1.6, rim), (2.2, r * .86), (3.4, r * .86), (4.0, r), (body, r)]
    top = body
    if shoulder:
        p += [(body + shoulder, neck_r), (body + shoulder + neck, neck_r)]; top = body + shoulder + neck; br = neck_r * .97
    else:
        br = r * .93
    # bullet: ogive from br to a point/round nose
    n = 9
    for k in range(1, n + 1):
        t = k / n; h = top + bullet * t
        rr = br * np.sqrt(max(0.0, 1 - t ** (1 / nose) if nose < 1 else 1 - t ** 2))
        p.append((h, max(rr, .05) if k < n else 0))
    return p, top


CARTS = {
    'pistol': dict(n=8, spread=24, tilt=.22, prof=_case(7.2, 26, bullet=13, nose=.9), sink=8),
    'smg': dict(n=10, spread=26, tilt=.30, prof=_case(6.6, 28, bullet=16, nose=.55), sink=10),
    'rifle': dict(n=6, spread=22, tilt=.20, prof=_case(7.6, 40, shoulder=6, neck_r=4.6, neck=9, bullet=22, nose=.42), sink=30),
    'shells': dict(n=5, spread=22, tilt=.22, prof=None, sink=22),
    'sniper': dict(n=4, spread=17, tilt=.12, prof=_case(9.0, 58, shoulder=8, neck_r=5.4, neck=11, bullet=30, nose=.38), sink=50),
}


def shell_profile():
    """Shotgun hull: brass head + ribbed plastic hull + star crimp (flat top)."""
    r = 10.6
    p = [(0, 0), (0, 11.4), (1.8, 11.4), (2.3, r), (13, r), (13.4, r - .25), (13.8, r)]
    p += [(h, r) for h in np.linspace(16, 56, 6)] + [(58.5, r - .6), (59.6, r - 2.6), (60, 4), (59.2, 0)]
    return p, 13.4


def build_tin(fam):
    ch = []
    # body: rolled bottom chime, two swaged beads, top chime that holds the lid
    body = [(TIN_BOT, 0), (TIN_BOT, 62), (TIN_BOT + .6, 70), (TIN_BOT + 2.5, TIN_R + 1.2), (TIN_BOT + 5.5, TIN_R + 1.2), (TIN_BOT + 7, TIN_R)]
    for yb in (-46, -6):
        body += [(yb - 3, TIN_R), (yb - 1.6, TIN_R + 1.4), (yb + 1.6, TIN_R + 1.4), (yb + 3, TIN_R)]
    body += [(TIN_TOP - 6, TIN_R), (TIN_TOP - 3, TIN_R + 1.6), (TIN_TOP, TIN_R + 1.6), (TIN_TOP + 1.2, TIN_R + .4), (TIN_TOP + 1.2, TIN_R - 2.2),
             (TIN_TOP - 1.0, TIN_R - 2.6)]
    G.rev(ch, 'tin', body, 'Tin', 'tin', nseg=80)
    # lid: dished disc with a torn hole the cartridges burst through (petals of torn metal curl up round the hole)
    G.S.disc(ch, 'lid', (0, TIN_TOP - .4, 0), (0, 1, 0), TIN_R - 2.3, 'Tin', 'lid', 'item', r_in=HOLE_R + 4, tags={'prep': 0})
    npet = 9; rng = np.random.default_rng({'pistol': 1, 'smg': 2, 'rifle': 3, 'shells': 4, 'sniper': 5}[fam])
    for k in range(npet):
        a0 = k * TAU / npet + rng.uniform(-.05, .05); a1 = (k + 1) * TAU / npet - .07
        lift = rng.uniform(.35, 1.0); length = rng.uniform(9, 15)
        def f(U, V, a0=a0, a1=a1, lift=lift, length=length):
            U = np.clip(U, 0, 1); V = np.clip(V, 0, 1); w = np.abs(np.sin(np.pi * U)) ** .6   # petal narrows to a point
            rr = HOLE_R + 4 - V * length * (.35 + .65 * w)
            ang = a0 + (a1 - a0) * (.5 + (U - .5) * (1 - .55 * V))
            up = V ** 1.6 * length * lift * w
            return np.stack([np.cos(ang) * rr, TIN_TOP - .4 + up, -np.sin(ang) * rr], -1)
        c = K.kit.surface('petal%d' % k, f, np.linspace(0, 1, 9), np.linspace(0, 1, 6), 'Tin', 'lid', 'item', outward=('dir', (0, 1, 0)), tags={'prep': 0})
        ch.append(c)
    # dark tin floor seen through the hole
    G.S.disc(ch, 'hollow', (0, TIN_TOP - 22, 0), (0, 1, 0), HOLE_R + 6, 'Tin', 'hollow', 'item', tags={'prep': 0})
    # cartridges
    spec = CARTS[fam]; prof, case_top = spec['prof'] if spec['prof'] else shell_profile()
    pos = []
    for k in range(spec['n']):
        for _ in range(200):
            rr = spec['spread'] * np.sqrt(rng.uniform(0, 1)); a = rng.uniform(0, TAU)
            q = np.array([np.cos(a) * rr, -np.sin(a) * rr])
            if all(np.linalg.norm(q - p) > 2 * max(r for _, r in prof) + .8 for p in pos): pos.append(q); break
    for k, q in enumerate(pos):
        tilt = rng.uniform(0, spec['tilt']); ta = np.arctan2(q[1], q[0]) + rng.uniform(-.6, .6)
        axis = np.array([np.cos(ta) * np.sin(tilt), np.cos(tilt), np.sin(ta) * np.sin(tilt)])
        if fam == 'shells':   # shells stand brass-head up (the head is what reads as a shotgun shell); hull runs down into the tin
            base = np.array([q[0], TIN_TOP + rng.uniform(12, 22), q[1]])
            G.rev(ch, 'head%d' % k, prof[:7], 'Rounds', 'head', nseg=24, origin=tuple(base), axis=tuple(-axis), ref=(1, 0, 0), crisp=.05)
            G.rev(ch, 'hull%d' % k, [(13.4, 10.6)] + prof[7:], 'Rounds', 'hull', nseg=24, origin=tuple(base), axis=tuple(-axis), ref=(1, 0, 0), crisp=.05)
            continue
        base = np.array([q[0], TIN_TOP - spec['sink'] - rng.uniform(0, 8), q[1]])
        G.rev(ch, 'cart%d' % k, prof, 'Rounds', 'cart%d' % k, nseg=24, origin=tuple(base), axis=tuple(axis), ref=(1, 0, 0), crisp=.05)
    # bail handle: wire ears on both sides, handle folded down over the front
    # folded down until it rests on the back: a semicircle of radius R tilted phi below horizontal clears the wall
    R, phi, ey = TIN_R + 7.0, np.radians(14), 24.0
    for s in (-1, 1):
        G.rev(ch, 'ear%d' % s, [(0, 0), (0, 9), (1.6, 9), (2.6, 6.5), (2.6, 0)], 'Tin', 'wire', nseg=24, origin=(s * (TIN_R + .2), ey, 0), axis=(s, 0, 0), ref=(0, 1, 0))
    t = np.linspace(0, np.pi, 41)
    bail = np.stack([np.cos(t) * R, ey - np.sin(t) * R * np.sin(phi), np.sin(t) * R * np.cos(phi)], 1)   # folded to the back: front stencil stays clear
    G.tube(ch, 'bail', np.vstack([[TIN_R + 2.0, ey, 0], bail, [-(TIN_R + 2.0), ey, 0]]), 2.4, 'Tin', 'wire', nseg=10, step=2.0)
    G.tube(ch, 'grip', bail[15:27], 4.2, 'Tin', 'tape', nseg=14, step=1.5)
    return ch


def paint_tin(fam):
    hue = FAMILY[fam]; mark = IP.MARKS[fam]
    def paint(ctx):
        m = ctx.chart.material; P = ctx.P; y = P[..., 1]
        if m == 'tape': return IP.tape(ctx, 7)
        if m == 'wire':
            r = IP.chrome(ctx, 3, dirt=.9, rust=.6); return r
        if m == 'hollow':
            g = fbm(P / 5, 3, seed=2)
            return dict(albedo=mix(srgb('#141210'), srgb('#3a2a1c'), .5 * g), smooth=.2 + 0 * g, height=0 * g, metallic=0.)
        if m == 'head':
            g = IP.grime(P, 6, 41)
            alb = mix(srgb('#c9a24a'), srgb('#7d5a22'), .45 * g); alb = mix(alb, srgb('#f3dc8a'), .3 * IP.scratches(P, ctx.N, 2.5, 4))
            return dict(albedo=alb, smooth=.75 - .3 * g, height=0 * g, metallic=1.)
        if m == 'hull':
            g = IP.grime(P, 6, 43); streak = fbm(np.stack([P[..., 0] * 1.5, P[..., 1] * .08, P[..., 2] * 1.5], -1), 3, seed=44)
            alb = mix(srgb('#17161a'), srgb('#34323a'), .35 * g + .25 * streak)
            return dict(albedo=alb, smooth=.4 - .1 * g, height=0 * g, metallic=0.)
        if m.startswith('cart'):
            return paint_cart(ctx, fam, int(m[4:]))
        th = np.arctan2(-P[..., 2], P[..., 0])
        # tracer-colour spray enamel over tinplate, chipped and scuffed, dirt climbing from the ground
        g = IP.grime(P, 20, 11); chips = ss(.70, .76, fbm(P / 9.0, 4, seed=13)) * .85 + .8 * IP.edge_wear(ctx.cvx, .12, .4)
        chips = np.clip(chips, 0, 1)
        sprayed = mix(hue, hue * .55, .35 * fbm(P / 30, 3, seed=5))
        steel = mix(srgb('#7f848b'), PAL['rust'], .6 * ss(.5, .78, fbm(P / 4, 4, seed=17)))
        alb = mix(sprayed, steel, chips)
        smooth = .48 * (1 - chips) + .62 * chips
        metal = 0.   # per-chart scalar in this pipeline: painted tin; chips read through albedo + smoothness
        if m == 'tin':
            # stencil mark front (-z) and back (+z), black, sprayed edge
            uf = ((th - np.pi / 2 + np.pi) % TAU - np.pi) * TIN_R; ub = ((th + np.pi / 2 + np.pi) % TAU - np.pi) * TIN_R
            front = np.abs(uf) < np.abs(ub); u = np.where(front, uf, -ub); v = y + 22
            sten = IP.overspray(mark(u, v, 62, aa=.6), P, 6) * ss(75, 55, np.abs(u)) * ss(-74, -70, y) * ss(36, 32, y)
            alb = mix(alb, PAL['black'], .93 * sten * (1 - .8 * chips))
            smooth = smooth * (1 - sten) + .36 * sten
            # drips of the spray coat
            drip = ss(.9, .97, value(np.stack([th * 9, y * 0, y * 0], -1), 3)) * ss(TIN_TOP, TIN_TOP - 30 - 40 * value(np.stack([th * 9, y * 0 + 1, y * 0], -1), 5), y)
            alb = mix(alb, hue * 1.05, .6 * drip * (1 - chips))
        # dirt from the ground up, dull dust on top
        dirt = np.clip(g * .8 + ss(-35, -75, y) * .7 + .15, 0, 1)
        alb = mix(alb, srgb('#3b342b'), .5 * dirt)
        smooth = smooth - .25 * dirt
        h = (fbm(P / 9, 3, seed=19) - .5) * .00018 - chips * .00004
        return dict(albedo=alb, smooth=smooth, height=h, metallic=metal)
    return paint


def paint_cart(ctx, fam, k):
    P = ctx.P
    g = IP.grime(P, 6, 30 + k)
    brass = mix(srgb('#c9a24a'), srgb('#7d5a22'), .45 * g)
    copper = mix(srgb('#b8683a'), srgb('#5e3018'), .4 * g)
    a = ctx.chart.tags['axis']; b = ctx.chart.tags['base']
    s = ((P - b) * a).sum(-1)                                   # height along the cartridge from its base, mm
    top = ctx.chart.tags.get('case_top', 1e9)
    is_bullet = s > top + .2
    alb = np.where(is_bullet[..., None], copper, brass)
    alb = mix(alb, srgb('#f3dc8a'), .25 * IP.scratches(P, ctx.N, 2.5, k))
    smooth = .78 - .35 * g
    return dict(albedo=alb, smooth=smooth, height=0 * g, metallic=1.)


# ================================================================================================ SCRAP BUNDLE (builds)
# Three scrap plates (raw rust, red-oxide primer, blued steel: the build-panel tiers) under four square-tube offcuts,
# strapped with two bands of bone-white gaffer. Flat and brown/white: nothing like the round neon tins.
PLATES = [  # (center, half, yaw deg, material)
    ((2, -71.0, -2), (108, 4.0, 74), 3, 'rust'),
    ((-4, -63.0, 3), (100, 3.6, 69), -6, 'primer'),
    ((5, -55.6, -1), (95, 3.6, 66), 8, 'blued'),
]
TUBES = [((-6, -35.0, -17.5), 112), ((7, -35.0, 17.5), 104), ((2, -2.0, -17.0), 108), ((-9, -2.0, 17.6), 100)]   # (centre, half length)


def build_scrap():
    ch = []
    for k, (c, h, yaw, m) in enumerate(PLATES):
        G.obox(ch, 'plate%d' % k, c, h, G.rot(np.radians(yaw)), 'Scrap', m, n=10.0)
    for k, (c, hl) in enumerate(TUBES):
        G.obox(ch, 'tube%d' % k, c, (15.6, hl, 15.6), G.rot(np.radians((-1) ** k * 1.5), 0, -np.pi / 2), 'Scrap', 'tube', n=14.0, cap_material='tubeend')   # lofted along the tube so the caps are its open ends
    loop = [(-75.8, -75.0), (-75.8, 75.0), (-52.0, 75.0), (14.4, 34.0), (14.4, -34.0), (-52.0, -75.0)]
    for k, x0 in enumerate((-58, 56)):
        G.band(ch, 'strap%d' % k, loop[::-1], x0, 38, 'Scrap', 'strap', offset=.9)
    return ch


def local_mm(ctx):
    tg = ctx.chart.tags; return (ctx.P - tg['center']) @ tg['R']


def paint_scrap(ctx):
    m = ctx.chart.material; P = ctx.P
    rust = mix(srgb('#3e2115'), srgb('#7e4321'), ss(.3, .75, fbm(P / 9, 5, seed=3)))
    rust = mix(rust, srgb('#22150f'), .55 * ss(.55, .85, fbm(P / 3, 4, seed=7)))
    pits = fbm(P / 1.6, 3, seed=9)
    if m == 'strap':
        g = IP.grime(P, 14, 5); weave = (np.sin(P[..., 0] * 3.4) * np.sin((P[..., 1] + P[..., 2]) * 3.4)) * .5 + .5
        alb = mix(PAL['bone'], PAL['bone_dirty'], .55 * g + .12 * weave)
        alb = mix(alb, rust * .8, .25 * ss(.6, .9, fbm(P / 5, 3, seed=6)))   # rust bleeding into the tape
        return dict(albedo=alb, smooth=.32 - .1 * g, height=weave * .00003, metallic=0.)
    if m == 'tubeend':
        L = local_mm(ctx); h = ctx.chart.tags['half']
        inner = np.maximum(np.abs(L[..., 0]), np.abs(L[..., 2])) < h[0] - 2.6
        alb = np.where(inner[..., None], srgb('#120d0a'), mix(srgb('#8d8a86'), rust, .5))
        return dict(albedo=alb, smooth=np.where(inner, .1, .5), height=np.where(inner, -.0004, 0.), metallic=0.)
    if m == 'tube':
        L = local_mm(ctx)
        scale = ss(.55, .7, fbm(P / 14, 4, seed=21))            # grey mill scale left on the rust
        alb = mix(rust, srgb('#55575a'), .7 * scale)
        mark = ss(5, 3.5, np.abs(L[..., 1] - 4 + 5 * np.sign(L[..., 2])))   # between the straps    # a sprayed cut line across every tube
        mark = IP.overspray(mark, P, 12)
        alb = mix(alb, PAL['bone'], .9 * mark)
        return dict(albedo=alb, smooth=.3 + .2 * scale - .1 * pits, height=(pits - .5) * .0002, metallic=0.)
    edge = IP.edge_wear(ctx.cvx, .1, .4)
    if m == 'rust':
        return dict(albedo=rust, smooth=.22 - .08 * pits, height=(pits - .5) * .00025, metallic=0.)
    if m == 'primer':
        chips = np.clip(ss(.62, .7, fbm(P / 8, 4, seed=31)) + edge, 0, 1)
        alb = mix(mix(srgb('#7a2a19'), srgb('#5a1e12'), .4 * fbm(P / 20, 3, seed=2)), rust, chips)
        return dict(albedo=alb, smooth=.34 - .12 * chips, height=-chips * .00006, metallic=0.)
    # blued steel: heat-tinted dark blue-grey with rust bloom at the edges
    tint = fbm(P / 25, 3, seed=40)
    alb = mix(srgb('#1f2836'), srgb('#3c3a52'), .6 * tint)
    alb = mix(alb, rust, np.clip(.8 * edge + .6 * ss(.66, .8, fbm(P / 6, 4, seed=41)), 0, 1))
    return dict(albedo=alb, smooth=.55 - .2 * edge, height=(pits - .5) * .00008, metallic=0.)


# ================================================================================================ STASH PACK (backpack)
# A slouchy acid-yellow / black tartan rucksack: soft body, a flap draped over the top and down the front with studs
# along its edge, two short straps with buckles, a big front pocket with a skull patch and safety pins, padded straps.
PACK_CZ = 8.0


def _pack_dims(v):
    v = np.asarray(v, float); s = np.sin(np.pi * (.15 + .7 * v)); top = 1 - .25 * ss(.85, 1.0, v)
    return (105 + 30 * s) * top, (70 + 22 * s) * top


def _pack_body(v, t):
    hx, hz = _pack_dims(v); x, z = S_superellipse(t, 1.0, 1.0, 3.2)
    y = -160 + 320 * np.asarray(v, float)
    return np.stack([x * hx, np.broadcast_to(y, np.shape(x)), PACK_CZ - z * hz], -1)


def S_superellipse(t, a, b, n):
    return G.S.superellipse(np.asarray(t, float), a, b, n)


FLAP_PATH = np.array([(150, 72), (166, 40), (172, 4), (164, -50), (146, -84), (118, -97), (80, -101), (46, -102)], float)  # (y, z)


def _flap_outline(thick=4.0):
    P = G.resample(np.c_[np.zeros(len(FLAP_PATH)), FLAP_PATH], 2.0)[:, 1:]
    tg = np.gradient(P, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    n = np.stack([-tg[:, 1], tg[:, 0]], 1)
    out = (P - np.array([20, 0])) ; n *= np.sign((n * out).sum(1))[:, None]      # point away from the bag's middle
    return np.vstack([P + n * thick, (P - n * thick)[::-1]])


def build_pack():
    ch = []
    G.S.loft(ch, 'body', _pack_body, np.linspace(0, 1, 9), 'Pack', 'tartan', 'item', nu=72, tags={'prep': 0})
    L = _flap_outline(); Lc = np.vstack([L, L[:1]]); seg = np.linalg.norm(np.diff(Lc, axis=0), axis=1); s = np.r_[0, np.cumsum(seg)] / seg.sum()

    def flap(v, t):
        t = np.asarray(t, float) % 1.0; v = np.asarray(v, float)
        y = np.interp(t, s, Lc[:, 0]); z = np.interp(t, s, Lc[:, 1])
        half = 96 + 8 * ss(60, -100, z)                      # narrower than the bag on top, a little wider where it hangs down the front
        x = (-1 + 2 * v) * half
        return np.stack([x, y, z], -1)
    G.S.loft(ch, 'flap', flap, np.linspace(0, 1, 5), 'Pack', 'tartan', 'item', nu=96, tags={'prep': 0}, max_len=200)
    G.obox(ch, 'pocket', (0, -88, -95), (98, 54, 24), np.eye(3), 'Pack', 'tartan', n=4.0)
    G.obox(ch, 'patch', (-18, -82, -119.6), (34, 34, 1.0), G.rot(0, 0, np.radians(-8)), 'Pack', 'patch', n=10.0)
    for k, x in enumerate((-62, 62)):   # flap straps lying on the flap, buckles at its edge
        G.obox(ch, 'strap%d' % k, (x, 76, -106.8), (13, 30, 1.6), np.eye(3), 'Pack', 'webbing', n=10.0)
        G.obox(ch, 'buckle%d' % k, (x, 44, -107.0), (16, 8, 3.0), np.eye(3), 'Pack', 'chrome', n=6.0)
    for k, x in enumerate(np.linspace(-96, 96, 9)):   # studs along the flap's front edge
        if abs(abs(x) - 62) < 14: continue
        G.rev(ch, 'stud%d' % k, [(0, 0), (0, 5.2), (1.4, 5.2), (6.0, .4), (6.1, 0)], 'Pack', 'stud', nseg=16, origin=(x, 52, -105.4), axis=(0, 0, -1), ref=(0, 1, 0))
    G.safety_pin(ch, 'pin0', (40, -56, -119.0), (1, -.25, 0), (0.25, 1, 0), (0, 0, -1), 46, 'Pack', 'chrome', wire=1.4)
    G.safety_pin(ch, 'pin1', (-92, 112, -98.5), (.2, -1, 0), (1, .2, 0), (0, 0, -1), 40, 'Pack', 'chrome', wire=1.3)
    for sgn in (-1, 1):   # padded shoulder straps on the back (+z)
        path = np.array([(sgn * 52, 138, 84), (sgn * 62, 100, 118), (sgn * 72, 10, 126), (sgn * 84, -90, 116), (sgn * 92, -146, 88)], float)
        G.tube(ch, 'shoulder%d' % sgn, path, 10.0, 'Pack', 'padded', nseg=14, step=3.0)
    G.tube(ch, 'grab', np.array([(-26, 158, 66), (-12, 182, 72), (12, 182, 72), (26, 158, 66)], float), 5.0, 'Pack', 'webbing', nseg=10, step=2.0)
    return ch


SETT = [('k', 14), ('y', 22), ('k', 4), ('p', 2.2), ('k', 4), ('y', 22), ('k', 14), ('w', 1.6)]
TARTAN = dict(k=srgb('#121113'), y=srgb('#cfdc1e'), p=srgb('#ff2e93'), w=srgb('#e8e2cf'))


def _sett(u):
    w = np.array([x for _, x in SETT]); edges = np.r_[0, np.cumsum(w)]; period = edges[-1]
    q = np.mod(u, period); idx = np.clip(np.searchsorted(edges, q, side='right') - 1, 0, len(SETT) - 1)
    pal = np.stack([TARTAN[c] for c, _ in SETT]); return pal[idx]


def paint_pack(ctx):
    m = ctx.chart.material; P = ctx.P
    g = IP.grime(P, 22, 61)
    if m == 'chrome': return IP.chrome(ctx, 62, dirt=.6, rust=.1)
    if m == 'stud': return IP.chrome(ctx, 63, dirt=.3, rust=0)
    if m in ('webbing', 'padded'):
        rib = np.sin((ctx.S if m == 'webbing' else ctx.T) * 2.2) * .5 + .5
        alb = mix(srgb('#141416'), srgb('#2a2a2e'), .3 * rib + .3 * g)
        return dict(albedo=alb, smooth=.3 - .1 * g, height=rib * .00004, metallic=0.)
    if m == 'patch':
        L = local_mm(ctx); sk = IP.skull(L[..., 0], L[..., 1], 54, .5)
        alb = mix(mix(PAL['bone'], PAL['bone_dirty'], .5 * g), PAL['black'], .92 * sk)
        stitch = ss(.6, .9, np.sin((L[..., 0] + L[..., 1]) * 1.4)) * ss(29, 30.5, np.maximum(np.abs(L[..., 0]), np.abs(L[..., 1])))
        alb = mix(alb, TARTAN['p'], .9 * stitch)
        return dict(albedo=alb, smooth=.25 + 0 * g, height=sk * .00005, metallic=0.)
    # tartan fabric, following each panel's own surface coordinates (seams fall on the panel edges like real cloth)
    u, v = ctx.S, ctx.T
    cu, cv = _sett(u), _sett(v)
    twill = (np.mod((u + v) / 1.1, 2.0) < 1.0).astype(np.float32)
    alb = mix(cu, cv, .5 + .3 * (twill[..., None] * 2 - 1)[..., 0])
    weave = (np.sin(u * 2.6) * np.sin(v * 2.6)) * .5 + .5
    alb = alb * (.86 + .14 * weave)[..., None]
    fade = ss(.4, .9, fbm(P / 40, 3, seed=64))
    alb = mix(alb, alb * .62 + srgb('#3a352c') * .38, .45 * fade + .6 * g)
    alb = mix(alb, srgb('#2b261f'), .5 * ss(-120, -160, P[..., 1]))     # scuffed bottom
    return dict(albedo=alb, smooth=.18 + .05 * weave, height=weave * .00006 + (fbm(P / 12, 3, seed=65) - .5) * .0004, metallic=0.)


SUPPLY_MANIFEST = dict(anchor=[0, 0, 0], heldOffset=[0, 0, 0])
ITEMS = {fam: dict(id=fam, build=(lambda f=fam: build_tin(f)), paint=paint_tin(fam), size=1024, center=(0, 0, 0), radius=.12,
                   title='%s ROUNDS (supply-%s)' % (fam.upper(), fam) if fam != 'shells' else 'BUCKSHOT (supply-shells)')
         for fam in ('pistol', 'smg', 'rifle', 'shells', 'sniper')}
ITEMS['backpack'] = dict(id='backpack', build=build_pack, paint=paint_pack, size=1024, center=(0, .01, 0), radius=.2, title='STASH PACK (backpack)')
ITEMS['builds'] = dict(id='builds', build=build_scrap, paint=paint_scrap, size=1024, center=(0, -.03, 0), radius=.12, title='SCRAP BUNDLE (supply-builds)')


def tag_carts(ch, fam):
    """Give each cartridge chart its axis/base so paint can tell case from bullet."""
    spec = CARTS[fam]; prof, case_top = spec['prof'] if spec['prof'] else shell_profile()
    for c in ch:
        if c.material.startswith('cart'):
            # the revolve's first ring sits on the base; recover the axis from the chart's own points
            pts = np.asarray(c.P, float) * 1000; cen = pts.mean(0)   # chart points are metres; paint works in mm
            u, s_, vt = np.linalg.svd(pts - cen, full_matrices=False); ax = vt[0]
            if ax[1] < 0: ax = -ax
            proj = (pts - cen) @ ax; base = cen + ax * proj.min()
            c.tags = dict(c.tags or {}, axis=ax, base=base, case_top=case_top)
    return ch


def run(key, install):
    it = ITEMS[key]; ch = it['build']()
    if key in CARTS: tag_carts(ch, key)
    bad = K.kit.validate(ch)
    if bad: print('validate:', bad[:8])
    res, a, s = K.bake_item('sup_' + key, ch, it['paint'], size=it['size'])
    print(key, 'coverage %.2f' % res['coverage'], 'charts', len(ch))
    sh = K.shader_for(a, s)
    new = K.views(ch, sh, it['center'], it['radius'], it['title'])
    d = os.path.join(K.WORK, 'sup_' + key)
    for n, im in new.items(): im.save(os.path.join(d, 'new_%s.png' % n))
    orig = os.path.join(K.WORK, 'orig_sup'); os.makedirs(orig, exist_ok=True); src = K.itemio.SUP + it['id']
    if not os.path.exists(os.path.join(orig, it['id'] + '.meshbin')) and open(src + '.meshbin', 'rb').read(4) == (0x52323343).to_bytes(4, 'little'):
        for ext in ('.json', '.meshbin'): K.shutil.copy2(src + ext, os.path.join(orig, it['id'] + ext))
    old = K.old_views(os.path.join(orig, it['id']), it['center'], it['radius'])
    K.compare_sheet(it['title'], old, new, it['title'] + ': old vs new', os.path.join(K.EVID, 'compare_supply_%s.png' % it['id']))
    if install:
        st = K.write_fine(src, it.get('manifest', SUPPLY_MANIFEST), ch, a, s)
        print('installed', it['id'], json.dumps(st))
        rc, ai, si = K.read_fine(src)
        P = np.concatenate([c.P for c in rc]); print("readback bounds mm", (P.min(0) * 1000).round(1), (P.max(0) * 1000).round(1))
    return ch


if __name__ == '__main__':
    keys = [k for k in sys.argv[1:] if not k.startswith('--')] or list(ITEMS)
    for k in keys: run(k, '--install' in sys.argv)
