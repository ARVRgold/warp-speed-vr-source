"""CARRION paint for the UMP: a scarecrow's gun. Every finish and motif is a procedure of the texel's model position
(mm), normal, baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

Finishes: ash-grey polymer, through-coloured and sun-bleached (it never chips to another colour: it wears by
whitening where it is scuffed and stressed, polishing and darkening with hand oil where it is held, and filling its
scratches and texture with grime); a moulded stipple on the grip; charcoal polymer magazine; jute burlap wrapped round
the stock's top bar (plain weave, frayed ends, oil and dirt stains) bound with hemp twine; blackened steel on the
rails, pins and sights; oxblood enamel on every reload touch point (trigger, charging knob, magazine base).
Motif (W3b, bold): on each flank a slash of chalky whitewash brushed up and back across the receiver's rear half and
the hinge block, with drips; a big black crow swoops down out of it toward the muzzle, wings flung up and back,
talons out, red eye, the whitewash cut in round its wingtips; a smaller rimmed crow flies ahead over the handguard;
two shed feathers lie on the slash. Bleached feathers lie along the stock's bars and fall down the magazine.

Matte finishes are dielectric (fine/PROCEDURE.md); the only metals are bright steel parts, the round and the lips.
"""
import numpy as np
from fine.noise import fbm, value, ridged, cells, smoothstep, mix, srgb, warp
from . import ump_model as M
from .mk18_paint import (F32, frac, sd_circle, sd_polyline, sd_polygon, smin, bezier, hand, edge_wear, crevice, scratches, up, aa, brushed,
                         enamel, parkerised, bright_metal, paint_cavity, paint_brass, paint_copper, paint_carrier, paint_carrier_dark,
                         paint_lips, paint_steel_in, paint_rubber, GRIME, SOOT, STEEL, STEEL_DARK, NICKEL)

# ------------------------------------------------------------------------------------------- palette (linear)
ASH = srgb('#4a4944'); ASH_LIT = srgb('#6c6960'); ASH_OIL = srgb('#262422'); ASH_IN = srgb('#1a1917'); DUST = srgb('#857e70')
CHAR = srgb('#2c2c2b'); CHAR_LIT = srgb('#5f5d58')
CROW = srgb('#0b0c0f'); SHEEN = srgb('#2a3e66'); SHEEN_V = srgb('#3d3358'); EYE = srgb('#cc1712'); EYE_LIT = srgb('#ff6a4a')
WASH = srgb('#d3cdbf'); WASH_DIRT = srgb('#8f8572')
PALE = srgb('#bdb5a3'); PALE_SHADE = srgb('#857d6d'); PALE_DIRT = srgb('#5c5446')
OX = srgb('#5e1517'); OX_DEEP = srgb('#2e080a'); OX_LIT = srgb('#93352c')
JUTE = srgb('#76603f'); JUTE_DARK = srgb('#3d2f20'); JUTE_PALE = srgb('#9a8460'); TWINE = srgb('#a08f69'); OIL = srgb('#241b12')

METAL = {'steel', 'steel_in', 'carrier', 'carrier_dark', 'lips', 'brass', 'copper'}


def metallic(chart): return 1.0 if chart.material in METAL else 0.0


def _box(z, y, z0, z1, y0, y1, soft):
    return smoothstep(z0 - soft, z0 + soft, z) * smoothstep(z1 + soft, z1 - soft, z) * smoothstep(y0 - soft, y0 + soft, y) * smoothstep(y1 + soft, y1 - soft, y)


# ------------------------------------------------------------------------------------------- where hands work the gun
def handled(P):
    """0..1: the grip (all of it), the left flank round the charging slot, the magazine well and the guard's front
    (the reload hand), the handguard's underside and lower flanks where the support hand holds, the stock's top bar
    behind the burlap (the cheek)."""
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    m = _box(z, y, -110, 60, -160, 4, 10) * .85
    m = np.maximum(m, _box(z, y, M.SLOT['z'][0] - 20, M.SLOT['z'][1] + 25, M.SLOT['y'][0] - 18, M.SLOT['y'][1] + 14, 10) * smoothstep(0, -10, x))
    m = np.maximum(m, _box(z, y, 120, 250, -62, 14, 10) * .7)
    m = np.maximum(m, _box(z, y, 290, 412, -10, 30, 14) * .8)
    m = np.maximum(m, _box(z, y, -150, -112, 80, 112, 8) * .5)
    return m


# ------------------------------------------------------------------------------------------- ash-grey polymer
def ash_polymer(ctx, seed=1, tone=ASH, lit=ASH_LIT, stipple=0.0, hands=None, scuff=1.0, dust=1.0):
    """Through-coloured polymer, sun-bleached: mottled, a fine moulded texture, satin; scuffed pale (stress-whitened)
    in streaks along the gun, hairline scratches pale, a few deeper gouges filled with grime; edges rounded off pale
    and a little glossier; hand oil darkens and polishes it where it is held; grime in hollows; dust on top."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; px = max(ctx.mm_per_texel)
    m = fbm(P * .045, 4, seed=seed); n = value(P * 3.3, seed + 1); big = fbm(P * .012, 2, seed=seed + 2)
    fleck = value(P * 7.0, seed + 19)                                                   # through-coloured: a fine fleck in the mix
    alb = tone * (.86 + .3 * (m - .5) + .1 * (n - .5) + .2 * (big - .5) + .07 * (fleck - .5) + .14)[..., None]
    smooth = .27 + .04 * (m - .5) + .03 * (n - .5); h = .004 * (n - .5)
    # bleached by the sun on what faces up, darker and browner low down
    u = up(ctx); alb = mix(alb, tone * np.array([1.14, 1.13, 1.1], F32), .4 * u * (.6 + .4 * big))
    alb = mix(alb, tone * np.array([.86, .83, .78], F32), .25 * smoothstep(.2, .8, -ctx.N[..., 1]))
    # moulded texture: a fine bead finish everywhere, a stipple where the mould asks for grip
    bead, _, _ = cells(P * 2.2, seed=seed + 3); h = h + .004 * smoothstep(.5, .1, bead)
    if stipple:
        d, _, _ = cells(np.stack([z * 1.05 + x * .6, y * 1.05 - x * .45, x * .3], -1), seed=seed + 4)
        bump = smoothstep(.55, .12, d); h = h + stipple * bump; alb = alb * (1 + .1 * bump)[..., None]; smooth = smooth - .07 * bump
    # stress-whitened scuffs: streaks along z where the gun is dragged and set down
    st = fbm(np.stack([z * .035, y * .22, x * .22], -1), 4, seed=seed + 5) + .12 * (big - .5)
    sc = smoothstep(.62, .82, st) * scuff * (.5 + .5 * smoothstep(.2, .7, np.abs(ctx.N[..., 0]) + .4 * smoothstep(-.3, -.8, ctx.N[..., 1])))
    alb = mix(alb, lit * (.92 + .16 * n)[..., None], .45 * sc); smooth = smooth - .06 * sc; h = h - .004 * sc
    s = scratches(P, .35, seed + 6, px=px); alb = mix(alb, lit * 1.05, .28 * s); h = h - .006 * s; smooth = smooth - .04 * s
    g2 = scratches(P * np.array([.8, .8, .8], F32), .22, seed + 7, scale=.35, px=px)     # gouges: deeper, dirt in the bottom
    alb = mix(alb, lit * 1.05, .3 * g2); alb = mix(alb, GRIME, .35 * smoothstep(.5, 1, g2)); h = h - .015 * g2
    # outside edges worn round: paler, a little smoother (never another colour underneath)
    # outside edges worn: rubbed smooth and polished darker by hands and kit, the sharpest corners scuffed pale
    w = np.clip(edge_wear(ctx, .012, .05, seed + 8) + edge_wear(ctx, .04, .1, seed + 9, .3, (.5, .66)) * .6, 0, 1)
    alb = mix(alb, ASH_OIL * (1.1 + .2 * n)[..., None], .4 * w); smooth = mix(smooth, .5, w)
    wp = edge_wear(ctx, .035, .08, seed + 18); alb = mix(alb, lit * (.95 + .1 * n)[..., None], .35 * np.clip(wp, 0, 1))
    if hands is not None:   # hand oil: darker, browner, polished; it collects at the edge of the held zone
        o = hands * (.55 + .6 * fbm(warp(P * .1, 1.2, 1.0, seed=seed + 10, octaves=2), 3, seed=seed + 11))
        o = np.clip(o, 0, 1); alb = mix(alb, ASH_OIL * (.9 + .2 * m)[..., None], .55 * o); smooth = smooth + .2 * o
        alb = mix(alb, alb * .8, .35 * smoothstep(.15, .35, o) * smoothstep(.55, .35, o))
    # scuffed patches: clusters of fine scratches where the gun rubs on kit
    patch = smoothstep(.6, .75, fbm(P * .03, 3, seed=seed + 13)) * smoothstep(.2, .6, np.abs(ctx.N[..., 0]))
    ms = scratches(P * 1.6, .9, seed + 14, px=px * 1.6) * patch; alb = mix(alb, lit * 1.05, .5 * ms); smooth = smooth - .05 * ms
    # weathering: grime washed down the flanks in streaks from the edges above, darker toward the bottom edges
    side_f = smoothstep(.5, .8, np.abs(ctx.N[..., 0]))
    streak = smoothstep(.55, .8, fbm(np.stack([z * .11, y * .015, x * .1], -1), 3, seed=seed + 15)) * smoothstep(.35, .7, fbm(P * .02, 2, seed=seed + 16))
    alb = mix(alb, GRIME * 1.1, .22 * streak * side_f)
    low = smoothstep(.15, .6, -ctx.N[..., 1]) + .5 * side_f * smoothstep(.55, .85, fbm(np.stack([z * .06, y * .12], -1), 3, seed=seed + 17)) * smoothstep(.0, -.2, ctx.N[..., 1] - .0)
    alb = mix(alb, GRIME, .32 * np.clip(low, 0, 1))
    g = crevice(ctx); alb = mix(alb, GRIME, .6 * g); smooth = smooth - .12 * g
    d = u * smoothstep(.45, .8, fbm(P * .07, 3, seed=seed + 12)) * .3 * dust; alb = mix(alb, DUST, d); smooth = smooth - .12 * d
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


# ------------------------------------------------------------------------------------------- the crows (W3b: bold)
# One big crow on each flank swoops down out of a slash of whitewash, wings flung up and back, talons out, toward the
# muzzle. Black on chalk-white is the strongest value contrast on the gun, so the bird reads across a room (W3's
# charcoal birds on the grey read as blots past 3 m). Where the bird leaves the slash the painter whitewashed round it
# (a pale rim), and one smaller crow flies ahead over the handguard, rimmed the same way. Design units: mm at scale 1,
# u forward (to the muzzle), v up, the body's centre at the origin; the hero spans u -55..50, v -22..77.
CROW_BODY = [(50, -1.2), (45.5, 2.6), (40.5, 5.6), (35.5, 8.0), (31, 10.0), (25, 11.2), (19, 10.6), (13, 8.8), (4, 8.6), (-8, 8.0), (-17, 5.4),
             (-26, 6.0), (-38, 8.6), (-46, 8.2), (-49.5, 6.6), (-52.5, 4.0), (-50.8, 2.8), (-56, .8), (-50.6, -1.4), (-52.2, -3.4), (-47, -6.0),
             (-38, -6.2), (-26, -3.2), (-17, -4.4), (-6, -10.4),
             (6, -11.6), (16, -10.2), (22, -7.6), (25.5, -8.8), (29, -7.2), (32, -4.6), (35.5, -2.8), (42, -2.8)]   # heavy beak, flat crown, shaggy throat, wedge tail
CROW_EYE = (29.5, 5.2)


def crow_wing(u, v, sweep=0.0, lift=1.0):
    """The near wing raised and swept back: a broad arm from the shoulder up to the wrist, six fingered primaries
    fanning up and back from the hand, short secondaries raked back along the trailing edge. Returns the signed
    distance and the painter's sheen strokes (one down each primary, one along the coverts' edge)."""
    wrist = np.array([2.0, 40.0 * lift]); hand_end = np.array([-14.0, 35.0 * lift])
    sd = sd_polygon(u, v, [(18.0, 6.0), (14.0, 22.0 * lift), tuple(wrist), tuple(hand_end), (-21.0, 28.0 * lift), (-26.0, 6.0)])
    lines = np.full(u.shape, 1e9, F32)
    angs = np.array([122.0, 133.0, 144.0, 155.0, 166.0, 177.0]) + sweep; lens = np.array([44.0, 48.0, 48.0, 44.0, 38.0, 31.0])
    for k in range(6):
        base = wrist + (hand_end - wrist) * (k / 5.0)
        a = np.radians(angs[k]); d = np.array([np.cos(a), np.sin(a)]); bend = np.array([-d[1], d[0]]) * 2.4
        r = sd_polyline(u, v, [tuple(base - d * 4.0), tuple(base + d * lens[k] * .55 + bend), tuple(base + d * lens[k])]); tt = np.clip(r[1] / r[2], 0, 1)
        sd = smin(sd, r[0] - (4.3 * (1 - tt) ** .55 + .7), 1.0)                       # each finger tapers to a point
        r = sd_polyline(u, v, [tuple(base - d * 2.0), tuple(base + d * lens[k] * .5 + bend * .9), tuple(base + d * lens[k] * .74)]); tt = np.clip(r[1] / r[2], 0, 1)
        lines = np.minimum(lines, r[0] - (.55 * (1 - tt) + .2))
    for k in range(4):                                                   # secondaries raked back along the trailing edge
        a = np.array([-16.0 - .8 * k, 26.0 * lift - 5.4 * k]); b = a + np.array([-10.0 + 1.2 * k, -1.6 - .4 * k])
        r = sd_polyline(u, v, [tuple(a), tuple(b)]); tt = np.clip(r[1] / r[2], 0, 1)
        sd = smin(sd, r[0] - (2.8 * (1 - tt) ** .6 + .5), .7)
    r = sd_polyline(u, v, bezier((12.0, 22.0 * lift), (2.0, 31.0 * lift), (-10.0, 30.0 * lift), (-19.0, 25.0 * lift), n=10)); tt = np.clip(r[1] / r[2], 0, 1)
    lines = np.minimum(lines, r[0] - (.6 * np.sin(np.pi * tt) + .15))
    return sd, lines


def crow_legs(u, v):
    """Both legs thrust forward under the body, toes spread, claws hooked."""
    sd = np.full(u.shape, 1e9, F32)
    for (a, b, c), w in ((((6.0, -9.0), (12.0, -14.0), (17.0, -17.0)), 2.2), (((-2.0, -9.0), (3.0, -15.0), (8.0, -18.5)), 2.0)):
        r = sd_polyline(u, v, [a, b, c]); tt = np.clip(r[1] / r[2], 0, 1); sd = smin(sd, r[0] - (w * (1 - .6 * tt) + .5), .6)
        for dd in ((6.5, 2.0), (7.0, -2.4), (4.6, -5.6), (-4.0, -3.2)):        # three toes forward, one back
            e = (c[0] + dd[0], c[1] + dd[1]); r2 = sd_polyline(u, v, [c, ((c[0] + e[0]) / 2 + .6, (c[1] + e[1]) / 2 + .8), e])
            t2 = np.clip(r2[1] / r2[2], 0, 1); sd = smin(sd, r2[0] - (1.0 * (1 - .7 * t2) + .25), .4)
    return sd


def crow(u, v, sweep=0.0, lift=1.0, legs=True):
    """One crow in its own frame: dict(black, eye, glint, sheen) signed distances (design units)."""
    wing, lines = crow_wing(u, v, sweep, lift)
    sil = smin(sd_polygon(u, v, CROW_BODY), wing, 2.5)
    if legs: sil = np.minimum(sil, crow_legs(u, v))
    return dict(black=sil, eye=sd_circle(u, v, CROW_EYE[0], CROW_EYE[1], 1.9), glint=sd_circle(u, v, CROW_EYE[0] + .55, CROW_EYE[1] + .6, .6), sheen=lines)


def M_ellipse(a, b, ca, cb, ra, rb, rot=0.0):
    c, s = np.cos(rot), np.sin(rot); u = (a - ca) * c + (b - cb) * s; v = -(a - ca) * s + (b - cb) * c
    k = np.hypot(u / ra, v / rb); return (k - 1) * min(ra, rb)


def feather(u, v, L, W, bend=0.0, seed=0):
    """A loose flight feather lying along +u from its quill at the origin: a curved shaft, a vane wider on one side,
    one or two splits in the vane, a bare quill. Returns dict(vane sd, shaft sd)."""
    pts = bezier((0, 0), (L * .35, bend * .6), (L * .7, bend), (L, bend * .7), n=16)
    d, al, tot, sg = sd_polyline(u, v, pts, signed=True); t = np.clip(al / tot, 0, 1)
    side_w = np.where(sg > 0, W * .6, W * .4)                         # the leading vane is narrower
    rise = smoothstep(.1, .36, t) ** .6; tip = np.sqrt(np.clip(1 - (np.clip(t - .7, 0, 1) / .3) ** 2, 0, 1))
    prof = rise * tip * (1 - .15 * t)                                 # full from a third of the way, a rounded tip
    vane = d - side_w * prof
    vane = np.where(t < .1, 1e3, vane)
    down = smoothstep(.3, .12, t) * smoothstep(.06, .12, t)            # the downy base: barbs loose and wispy
    vane = vane + down * (value(np.stack([al * 2.5, d * 3.0], -1), seed + 9) - .35) * 2.0
    rng = np.random.default_rng(seed)
    ts = rng.uniform(.45, .75); s = rng.choice([-1.0, 1.0])            # one split in the vane, raked along the barbs
    cut = np.abs((t - ts) * tot - d * 1.3) - .22 * (1 + .6 * d)
    vane = np.maximum(vane, -np.where((sg * s > 0) & (d > .6), cut, 1e3))
    vane = vane + (value(np.stack([al * .9, d * 2.0], -1), seed + 7) - .5) * .5 * smoothstep(.3, 1.0, d / np.maximum(side_w, .1))   # ragged barbs
    shaft = d - (.42 * (1 - t) + .16)
    shaft = np.where(t > .97, 1e3, shaft)
    q = al - d * 1.5                                                  # the barbs leave the shaft raked toward the tip
    barbs = np.abs(frac(q / 1.7) - .5) * 1.7 - .28
    barbs = np.where(d > .5, barbs, 1e3)
    return dict(vane=vane, shaft=shaft, barbs=barbs)


# the crows on each flank (the same model (z, y) on both sides, so the left is the mirror image): body origin (z, y),
# mm per design unit, rotation (deg, + = nose up), wing sweep (deg), wing lift, legs, whitewash rim round it (mm).
# The hero stays 4 mm clear of the left charging slot (z 37+, y 83+) and below the top edge's round (y 107).
CROWS = [((26.0, 32.0), .93, -4.0, 0.0, 1.0, True, 2.0), ((318.0, 74.0), .4, 4.0, 8.0, .85, False, 1.6)]   # hero: z -25..72, y 8.5..106; rim 6.5 mm off the slot
# the whitewash slash: three strokes laid from the loaded end low at the front, up and back over the receiver's end
# and across the hinge block, where the brush runs dry: (start (z, y), end (z, y), half width at start, at end)
SLASH = [((118.0, 24.0), (-114.0, 90.0), 20.0, 31.0), ((96.0, 12.0), (-110.0, 56.0), 10.0, 16.0), ((40.0, 70.0), (-112.0, 108.0), 7.0, 11.0),
         ((354.0, 69.0), (282.0, 91.0), 12.5, 6.5)]          # the last: a short tapering swipe behind the small crow
DRIPS = [(74.0, 9.0), (36.0, 14.0), (8.0, 11.0), (-34.0, 18.0), (-62.0, 10.0)]     # (z, length mm) run down from the lower stroke's edge
SHED = [((-46.0, 50.0), 24.0, 6.0, 198.0, 2.0), ((-86.0, 74.0), 21.0, 5.4, 186.0, -1.6)]   # two feathers shed on the slash: quill (z, y), L, W, angle, bend


def _crow_frame(z, y, c, s, rot):
    a = np.radians(rot); dz, dy = z - c[0], y - c[1]
    return (dz * np.cos(a) + dy * np.sin(a)) / s, (-dz * np.sin(a) + dy * np.cos(a)) / s


def _stroke_edge_y(z, k=1):
    """y of the lower edge of slash stroke k at z (where the drips leave it)."""
    (z0, y0), (z1, y1), w0, w1 = SLASH[k]; t = np.clip((z - z0) / (z1 - z0), 0, 1); d = np.array([z1 - z0, y1 - y0]); d = d / np.linalg.norm(d)
    return y0 + (y1 - y0) * t - (w0 + (w1 - w0) * t) / abs(d[0])


def _stroke(z, y, a, b, w0, w1, k=7.0):
    """One straight brush stroke from a to b, its width w0 -> w1, both ends square (the brush lands and lifts flat)
    with corners rounded k: signed distance, along (mm from the start, unclamped), across (signed), t (0..1)."""
    a = np.asarray(a, F32); d = np.asarray(b, F32) - a; L = float(np.hypot(*d)); d = d / L
    s = (z - a[0]) * d[0] + (y - a[1]) * d[1]; n = -(z - a[0]) * d[1] + (y - a[1]) * d[0]; t = np.clip(s / L, 0, 1)
    sd = -smin(-(np.abs(n) - (w0 + (w1 - w0) * t)), -np.maximum(-s, s - L), k)
    return sd, s, n, t


def slash_layers(z, y):
    """The whitewash in (z, y): sd (mm, the slash and its drips), along / across (stroke coordinates of the nearest
    stroke), t (0 at the loaded end, 1 where it ran dry), drip (sd of the drips alone), rim (sd of the pale rims round
    the crows)."""
    sd = np.full(z.shape, 1e9, F32); along = np.zeros(z.shape, F32); across = np.zeros(z.shape, F32); tt = np.zeros(z.shape, F32); start = None
    for k, (a, b, w0, w1) in enumerate(SLASH):
        d, sa, n, t = _stroke(z, y, a, b, w0, w1)
        m = d < sd; sd = np.where(m, d, sd); along = np.where(m, sa + 300.0 * k, along); across = np.where(m, n, across); tt = np.where(m, t, tt)
        start = np.where(m, sa, start) if k else sa
    drip = np.full(z.shape, 1e9, F32)
    for k, (zd, L) in enumerate(DRIPS):
        y0 = float(_stroke_edge_y(zd)) + 2.5; zw = z - .6 * np.sin((y - y0) * .35 + k)            # a little wobble down the run
        r = sd_polyline(zw, y, [(zd, y0), (zd, y0 - L)]); t = np.clip(r[1] / r[2], 0, 1)
        drip = np.minimum(drip, smin(r[0] - (1.25 - .35 * t), sd_circle(zw, y, zd, y0 - L, 1.7), 1.2))
    m = drip < sd; along = np.where(m, y * 3.0, along); across = np.where(m, z, across)    # bristles run down a drip
    sd = np.minimum(sd, drip)
    rim = np.full(z.shape, 1e9, F32)
    for c, s, rot, sweep, lift, lg, rw in CROWS:
        u, v = _crow_frame(z, y, c, s, rot)
        wr = rw * (.6 + .8 * fbm(np.stack([z * .09, y * .09], -1), 2, seed=77))          # cut in by hand: 1.2 to 2.8x as wide here as there
        rim = np.minimum(rim, crow(u, v, sweep, lift, lg)['black'] * s - wr)
    return dict(sd=sd, along=along, across=across, t=tt, start=start, drip=drip, rim=rim)


def crow_layers(z, y):
    """All the crows and the shed feathers in (z, y), signed distances in mm."""
    out = {k: np.full(z.shape, 1e9, F32) for k in ('black', 'eye', 'glint', 'sheen', 'fvane', 'shaft', 'barbs')}
    for c, s, rot, sweep, lift, lg, rw in CROWS:
        u, v = _crow_frame(z, y, c, s, rot); L = crow(u, v, sweep, lift, lg)
        for k in ('black', 'eye', 'glint', 'sheen'): out[k] = np.minimum(out[k], L[k] * s)
    for k, ((qz, qy), Lf, Wf, ang, bend) in enumerate(SHED):
        a = np.radians(ang); u = (z - qz) * np.cos(a) + (y - qy) * np.sin(a); v = -(z - qz) * np.sin(a) + (y - qy) * np.cos(a)
        f = feather(u, v, Lf, Wf, bend, seed=40 + k)
        out['fvane'] = np.minimum(out['fvane'], f['vane']); out['shaft'] = np.minimum(out['shaft'], f['shaft'])
        out['barbs'] = np.minimum(out['barbs'], np.where(f['vane'] < -.4, f['barbs'], 1e3))
    return out


def paint_whitewash(alb, smooth, h, ctx, mask, seed=540):
    """Chalky whitewash slapped on with a wide brush: bristle streaks along each stroke, the paint load drifting, the
    edges ragged with the bristles, a blunt loaded start and a dry end that breaks into streaks; drips run down from
    the lower edge; the rims round the crows cut in neat with a small brush. Then it ages as enamel: chips to the grey,
    rubbed on edges and where the hands work, yellowed, grimy low down, streaked with dirt washed down the flank."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]; zz, yy = hand(z, y, seed, .5, .1)
    S = slash_layers(zz, yy); al, ac = S['along'], S['across']
    # bristle bands 1 to 3 mm across (finer ones alias into dotted hairlines at 2 px/mm), the load drifting along
    bristle = .6 * value(np.stack([al * .04, ac * .45], -1), seed + 1) + .4 * value(np.stack([al * .018, ac * 1.0], -1), seed + 2)
    load = value(np.stack([al * .012, ac * .15], -1), seed + 3); load2 = value(np.stack([al * .03, ac * .12], -1), seed + 11)
    rag = (bristle - .5) * 1.8 + (load - .5) * .9 + (fbm(np.stack([zz * .12, yy * .12], -1), 3, seed=seed + 4) - .5) * 2.4
    rag = rag + (bristle - .5) * 7.0 * smoothstep(10.0, 0.0, np.abs(S['start']))      # the brush lands bristle by bristle: a jagged start
    cov = aa(S['sd'] + rag * (1 - .8 * smoothstep(2.0, 0.0, S['drip'])), ctx)                    # drips keep their line
    dry = smoothstep(.5, 1.0, S['t']) * smoothstep(-1.0, 1.0, S['drip'])        # the brush running out (not on the drips)
    thr = .12 + .42 * dry + .12 * smoothstep(.4, .1, load)
    cov = cov * (1 - .92 * smoothstep(thr, thr - .07, bristle))
    cov = cov * (1 - .28 * smoothstep(.42, .16, load2) * (1 - aa(S['rim'], ctx)))                  # thin passages: the grey ghosts through
    rim = aa(S['rim'] + (value(np.stack([zz * .8, yy * .8], -1), seed + 5) - .5) * .6, ctx)
    cov = np.maximum(cov, rim) * mask
    sc = scratches(P, .45, seed + 12, px=max(ctx.mm_per_texel)); cov = cov * (1 - .85 * sc)           # scratched through to the polymer
    hands = handled(P); cov = cov * (1 - .7 * hands * smoothstep(.45, .7, fbm(P * .12, 3, seed=seed + 6)))
    col = WASH * (.93 + .12 * (load - .5) + .06 * (bristle - .5))[..., None]
    col = mix(col, WASH_DIRT, .45 * smoothstep(40.0, 4.0, y) + .2 * smoothstep(.55, .8, fbm(np.stack([z * .03, y * .2], -1), 3, seed=seed + 7)))
    alb, smooth, h, c = enamel(alb, smooth, h, cov, col, ctx, seed + 8, angle=np.radians(-16.0), streak=.7, chip=.42, gloss=.16, thick=.05, wear_edges=1.0,
                               dirt=GRIME, age=np.array([.95, .91, .82], F32))
    streak = smoothstep(.55, .8, fbm(np.stack([z * .11, y * .015, P[..., 0] * .1], -1), 3, seed=seed + 9)) * smoothstep(.35, .7, fbm(P * .02, 2, seed=seed + 10))
    alb = mix(alb, GRIME * 1.2, .4 * streak * c)                                        # dirt washed down over the paint
    fleck = smoothstep(.82, .92, value(P * .5, seed + 14)) * smoothstep(.5, .7, fbm(P * .04, 2, seed=seed + 15)); alb = mix(alb, GRIME, .5 * fleck * c)   # grit
    smudge = smoothstep(.55, .78, fbm(P * .05, 3, seed=seed + 13)); alb = mix(alb, mix(alb, WASH_DIRT * .8, .6), .4 * smudge * c)   # grubby hand smudges
    return alb, smooth, h, c


def paint_crows(alb, smooth, h, ctx, mask, seed=500):
    """The crows over the whitewash: thick flat black enamel with almost no gloss and no brush streaks (thin black
    over white reads as grey bars), an oil-blue sheen stroke down each primary, a red eye with a glint; the shed
    feathers in the same black with a paler shaft."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]; zz, yy = hand(z, y, seed, .35, .07)
    L = crow_layers(zz, yy)
    rag = (value(np.stack([zz * .9, yy * .9], -1), seed + 1) - .5) * .3
    blk = np.maximum(aa(L['black'] + rag, ctx), aa(L['fvane'] + rag, ctx)) * mask
    col = CROW * (.85 + .15 * value(np.stack([zz * .3, yy * .3], -1), seed + 2))[..., None]
    alb, smooth, h, _ = enamel(alb, smooth, h, blk, col, ctx, seed + 3, streak=0.0, chip=.1, gloss=.08, thick=.05, wear_edges=.8, dirt=GRIME, age=np.ones(3, F32))
    sheen = aa(L['sheen'] + (value(np.stack([zz * .6, yy * .6], -1), seed + 4) - .5) * .4, ctx) * smoothstep(-.3, -1.2, L['black']) * mask
    alb = mix(alb, mix(SHEEN, SHEEN_V, .4), .5 * sheen); smooth = mix(smooth, .45, .5 * sheen)
    b = aa(L['barbs'], ctx, .8) * smoothstep(-.3, -1.0, L['fvane']) * mask; alb = mix(alb, mix(SHEEN, CROW, .4), .4 * b)
    alb = mix(alb, mix(SHEEN, ASH_LIT, .35), .8 * aa(L['shaft'], ctx) * mask)
    alb, smooth, h, _ = brushed(alb, smooth, h, L['eye'], zz, yy, EYE, ctx, seed + 5, width=1.0, dry=.2, mask=mask, chip=.0, gloss=.7, thick=.05)
    alb = mix(alb, EYE_LIT, .85 * aa(L['glint'], ctx) * mask)
    return alb, smooth, h


def feathers_on(alb, smooth, h, ctx, L, along, across, mask, seed, colour=CROW, barb=SHEEN, shaft_col=None, dark=None, dirt=GRIME, age=None):
    """Loose feathers brushed in one colour: the vane, a paler shaft, faint barb strokes raked toward the tip."""
    alb, smooth, h, _ = brushed(alb, smooth, h, L['fvane'], along, across, colour, ctx, seed, width=1.4, dry=.9, mask=mask, chip=.22, gloss=.24, thick=.035,
                                age=np.ones(3, F32) if age is None else age, dirt=dirt)
    b = aa(L['barbs'], ctx, .8) * smoothstep(-.3, -1.0, L['fvane']) * mask; alb = mix(alb, mix(barb, colour, .35), .45 * b)
    sh = aa(L['shaft'], ctx) * mask; alb = mix(alb, mix(SHEEN, ASH_LIT, .35) if shaft_col is None else shaft_col, .8 * sh)
    return alb, smooth, h


# ------------------------------------------------------------------------------------------- polymer painters
FLANKS = {'rec.f0': 1, 'rec.f1': 1, 'rec.f2': 1, 'rec.r2': 1, 'rec.f4': -1, 'rec.f5': -1, 'rec.f6': -1, 'rec.r5': -1, 'hinge.f0': 1, 'hinge.f2': -1}


def paint_poly(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = ash_polymer(ctx, seed=11, hands=handled(P), stipple=.012 if name.startswith(('guard', 'housing')) else 0.0)
    # the recessed handguard panels: dirt packed into them, darker
    if '.p1' in name and name.startswith('rec.f0') or name.startswith('rec.f6.p0'):
        alb = mix(alb, GRIME * 1.3, .35 * smoothstep(.35, .75, fbm(P * .08, 3, seed=35)) + .15)
    # the whitewash slash on each flank (on across the hinge block) and the crows over it
    if name in FLANKS:
        side = FLANKS[name]; mask = smoothstep(.7, .9, side * ctx.N[..., 0])
        alb, smooth, h, _ = paint_whitewash(alb, smooth, h, ctx, mask, seed=540 if side > 0 else 560)
        if name.startswith('rec'): alb, smooth, h = paint_crows(alb, smooth, h, ctx, mask, seed=500 if side > 0 else 520)
    # feathers lying along the stock's bars
    if name in ('stock.c0', 'stock.c1'):
        alb, smooth, h = paint_stock_feathers(alb, smooth, h, ctx)
    # carbon blown out of the port and back along the right flank (over the paint); soot round the barrel on the front face
    port = smoothstep(4, 18, x) * np.exp(-((z - (M.PORT['z'][0] - 6)) / 26) ** 2) * np.exp(-((y - (M.PORT['y'][1] + 2)) / 12) ** 2)
    carbon = np.clip(port * 1.4, 0, 1) * smoothstep(.35, .7, fbm(P * np.array([.2, .2, .07], F32), 3, seed=31)); alb = mix(alb, SOOT, .45 * carbon); smooth = smooth - .15 * carbon
    r = np.hypot(x, y - M.BORE_Y)
    face = smoothstep(M.REC_Z[1] - 4, M.REC_Z[1], z) * smoothstep(.5, .9, ctx.N[..., 2]) * smoothstep(34, 12, r) * smoothstep(.3, .7, fbm(P * .15, 3, seed=33))
    alb = mix(alb, SOOT, .6 * face)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def _lower_bar_y(z): return 43.0 + .268 * (z + 112.0)        # the stock's lower bar centre line


# feathers lying along the stock's bars: (quill z, y), length, width, angle (deg), bend. Bar flats are 11 to 16 mm wide.
STOCK_FEATHERS = [((-140.0, _lower_bar_y(-140.0)), 70.0, 7.6, 195.0, 2.0), ((-300.0, _lower_bar_y(-300.0)), 66.0, 7.6, 195.5, -1.8),
                  ((-284.0, 18.0), 66.0, 9.0, 127.0, -2.0), ((-431.0, 88.0), 76.0, 9.6, 268.0, 1.6)]   # lower bar front and rear, brace, butt bar


def stock_feather_layers(z, y):
    out = dict(fvane=np.full(z.shape, 1e9, F32), shaft=np.full(z.shape, 1e9, F32), barbs=np.full(z.shape, 1e9, F32))
    for k, ((qz, qy), L, W, ang, bend) in enumerate(STOCK_FEATHERS):
        a = np.radians(ang); u = (z - qz) * np.cos(a) + (y - qy) * np.sin(a); v = -(z - qz) * np.sin(a) + (y - qy) * np.cos(a)
        f = feather(u, v, L, W, bend, seed=70 + k)
        out['fvane'] = np.minimum(out['fvane'], f['vane']); out['shaft'] = np.minimum(out['shaft'], f['shaft'])
        out['barbs'] = np.minimum(out['barbs'], np.where(f['vane'] < -.4, f['barbs'], 1e3))
    return out


def paint_stock_feathers(alb, smooth, h, ctx, seed=600):
    P = ctx.P; z, y = P[..., 2], P[..., 1]; zz, yy = hand(z, y, seed, .3, .06)
    L = stock_feather_layers(zz, yy); mask = smoothstep(.75, .95, np.abs(ctx.N[..., 0]))     # bleached, like the magazine's: pale on the grey
    return feathers_on(alb, smooth, h, ctx, L, zz, yy, mask, seed + 1, colour=PALE, barb=PALE_SHADE * .7, shaft_col=PALE_SHADE * .75, dirt=PALE_DIRT,
                       age=np.array([.95, .9, .82], F32))


def paint_poly_in(ctx):
    m = fbm(ctx.P * .06, 3, seed=5); a = ASH_IN * (.8 + .4 * m)[..., None]
    g = crevice(ctx); a = mix(a, SOOT, .5 * g)
    return dict(albedo=a.astype(F32), smooth=np.full(m.shape, .2, F32), height=np.zeros(m.shape, F32))


def paint_grip(ctx):
    """The grip: the same ash polymer with a deep moulded stipple, black with hand oil and grime on the front strap's
    finger ridges and the back strap, polished on the high points."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = ash_polymer(ctx, seed=41, hands=np.clip(.55 + .45 * smoothstep(-20, -60, y), 0, 1), scuff=.6, dust=.3)
    d, _, _ = cells(np.stack([z * .55 + x * .3, y * .55, x * .4], -1), seed=44)          # a coarse moulded stipple, about 2 mm
    bump = smoothstep(.5, .15, d) * smoothstep(-6, -16, y) * smoothstep(M.GRIP_Y[1] + 4, M.GRIP_Y[1] + 12, y)
    h = h + .08 * bump; alb = mix(alb, alb * 1.25, .5 * bump * smoothstep(.003, .02, ctx.cvx)); smooth = smooth - .05 * bump
    zc = (M.grip_back(y) + M.grip_front(y)) / 2
    front = smoothstep(0, 6, z - zc) ; back = smoothstep(0, 6, zc - z)
    worn = smoothstep(.003, .02, ctx.cvx) * (.5 + .5 * np.maximum(front, back))      # the high points polished
    alb = mix(alb, ASH_OIL * 1.15, .4 * worn); smooth = smooth + .15 * worn
    base = smoothstep(M.GRIP_Y[1] + 8, M.GRIP_Y[1] + 1, y); alb = mix(alb, GRIME, .35 * base * smoothstep(.4, .7, fbm(P * .1, 3, seed=43)))
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- the magazine
MAG_FEATHERS = [(-92.0, 1.0, 72.0, 10.5, -3.0, 3.0), (-218.0, -2.0, 52.0, 8.5, 6.0, -2.5)]   # quill (y, offset across), length, width, angle off the axis, bend


def mag_layers(s, t):
    """Bleached feathers falling down the magazine flank, in (s along the magazine downward from y 0, t across: + toward
    the muzzle)."""
    out = dict(fvane=np.full(s.shape, 1e9, F32), shaft=np.full(s.shape, 1e9, F32), barbs=np.full(s.shape, 1e9, F32))
    for k, (ys, off, L, W, ang, bend) in enumerate(MAG_FEATHERS):
        a = np.radians(ang); s0 = -ys; u = (s - s0) * np.cos(a) + (t - off) * np.sin(a); v = -(s - s0) * np.sin(a) + (t - off) * np.cos(a)
        f = feather(u, v, L, W, bend, seed=90 + k)
        out['fvane'] = np.minimum(out['fvane'], f['vane']); out['shaft'] = np.minimum(out['shaft'], f['shaft'])
        out['barbs'] = np.minimum(out['barbs'], np.where(f['vane'] < -.4, f['barbs'], 1e3))
    return out


def mag_coords(P):
    """Magazine flank coordinates: s along the axis (down from y 0, mm), t across (toward the muzzle)."""
    y, z = P[..., 1], P[..., 2]; T = M.MAG_T; k = 1 / np.sqrt(1 + T * T)
    zc = M.mag_zc(y); s = -y / k; t = (z - zc) * k
    return s, t


def paint_mag(ctx):
    """Charcoal polymer magazine: scuffed pale in long streaks where it slides in and out of the well, its ribs worn,
    two bleached feathers falling down each flank."""
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]
    alb, smooth, h = ash_polymer(ctx, seed=61, tone=CHAR, lit=CHAR_LIT, scuff=.7, dust=.5)
    slide = smoothstep(.58, .8, fbm(np.stack([x * .5, y * .018, z * .5], -1), 4, seed=64)) * smoothstep(-30, 5, y)
    alb = mix(alb, CHAR_LIT, .4 * slide); smooth = smooth + .06 * slide
    s, t = mag_coords(P); ss, tt = hand(s, t, 66, .3, .06); L = mag_layers(ss, tt)
    mask = smoothstep(.6, .85, np.abs(ctx.N[..., 0])) * smoothstep(M.REC_BOT - 10, M.REC_BOT - 20, y)
    alb, smooth, h = feathers_on(alb, smooth, h, ctx, L, ss, tt, mask, 67, colour=PALE, barb=PALE_SHADE * .7, shaft_col=PALE_SHADE * .75,
                                 dirt=PALE_DIRT, age=np.array([.95, .9, .82], F32))
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_follower(ctx):
    a, s, h = ash_polymer(ctx, seed=71, tone=CHAR * .8, lit=CHAR_LIT, scuff=.2, dust=0.0); return dict(albedo=a, smooth=s, height=h * .001)


# ------------------------------------------------------------------------------------------- burlap and twine
def burlap_coords(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; top, bot = M.stock_top(z); yc = (top + bot) / 2
    ang = np.arctan2(x, y - yc); return z, ang * 16.0, ang       # along (z), around (mm at the wrap's mean radius), angle


def paint_burlap(ctx):
    """Jute burlap: a coarse, loose plain weave of slubby hairy yarns (each yarn its own width and tone, the rows
    wandering), dark gaps where the polymer shows through, stray fibres, a sun-bleached top, oil and dirt stains, the
    cheek's grime, a torn hole, frayed ends with loose yarns."""
    P = ctx.P; x = P[..., 0]; u, v, ang = burlap_coords(P); pitch = 3.3; top_y = M.stock_top(P[..., 2])[0]
    uu = u + (fbm(np.stack([u * .04, v * .06], -1), 3, seed=701) - .5) * 3.0; vv = v + (fbm(np.stack([u * .06 + 3, v * .04], -1), 3, seed=702) - .5) * 3.0
    i = np.floor(uu / pitch); j = np.floor(vv / pitch); fu = frac(uu / pitch) - .5; fv = frac(vv / pitch) - .5
    fv = fv - (value(np.stack([j * 1.9, j * .3], -1), 711) - .5) * .22     # each yarn sits a little off its row
    fu = fu - (value(np.stack([i * 1.7, i * .3], -1), 712) - .5) * .22
    over = np.mod(i + j, 2) == 0                                         # warp (along) on top in these cells
    warp_w = .33 + .15 * value(np.stack([j * 1.7, u * .14], -1), 703) ** 1.5; weft_w = .33 + .15 * value(np.stack([i * 1.3, v * .14], -1), 704) ** 1.5   # slubs
    ragged = (value(np.stack([uu * 1.3, vv * 1.3], -1), 716) - .5) * .12; warp_w = warp_w + ragged; weft_w = weft_w - ragged
    in_warp = smoothstep(warp_w + .07, warp_w - .05, np.abs(fv)); in_weft = smoothstep(weft_w + .07, weft_w - .05, np.abs(fu))
    hw = in_warp * (np.cos(np.pi * fu) * .5 + .5) ** .5; hf = in_weft * (np.cos(np.pi * fv) * .5 + .5) ** .5
    top = np.where(over, np.maximum(hw, hf * .6), np.maximum(hf, hw * .6)); is_warp = np.where(over, hw >= hf * .6, hw * .6 > hf)
    tone_w = .7 + .55 * value(np.stack([j * 2.3, u * .02], -1), 705); tone_f = .7 + .55 * value(np.stack([i * 2.1, v * .02], -1), 706)
    hair = value(np.stack([u * 3.0, v * 3.0, x * 3.0], -1), 707)
    crown = np.where(is_warp, hw, hf)                                   # light on the yarn's crown, dark where it dives under
    yarn = JUTE * np.where(is_warp, tone_w, tone_f)[..., None] * (.8 + .25 * hair)[..., None] * (.45 + .65 * crown)[..., None]
    fibre = np.where(is_warp, frac(uu * 2.2 + fv * 1.5), frac(vv * 2.2 + fu * 1.5)); yarn = yarn * (1 - .2 * smoothstep(.72, .95, fibre))[..., None]   # the yarn's twist
    gap = 1 - np.clip(in_warp + in_weft, 0, 1)
    alb = mix(yarn, mix(ASH_IN, JUTE_DARK, .4), gap * .7); h = .3 * top - .12 * gap
    # stray fibres lying across the weave, catching the light
    st = ridged(warp(np.stack([u * .22, v * .22, x * .1], -1), 1.5, 1.0, seed=713, octaves=2), 2, seed=714)
    fib = smoothstep(.93, .985, st); alb = mix(alb, JUTE_PALE * 1.1, .55 * fib); h = h + .05 * fib
    alb = mix(alb, alb.mean(-1, keepdims=True) * np.array([1.06, 1.0, .9], F32), .25)                 # weathered, less saturated
    upw = smoothstep(.2, .8, ctx.N[..., 1]); alb = mix(alb, JUTE_PALE * (.85 + .25 * hair)[..., None], .3 * upw * (1 - gap))
    # oil and dirt soaked in: big blotches, darker at their tide lines; the twine bindings' grime; the cheek
    sf = fbm(P * np.array([.04, .04, .025], F32), 4, seed=708); stain = smoothstep(.52, .7, sf); tide = smoothstep(.5, .53, sf) * smoothstep(.58, .53, sf)
    alb = mix(alb, OIL, .55 * stain + .25 * tide)
    z0, z1 = M.WRAP_Z; zm = (z0 + z1) / 2
    bind = np.exp(-((u - (z0 - 6.6)) / 9) ** 2) + np.exp(-((u - zm) / 8) ** 2) + np.exp(-((u - (z1 + 6.4)) / 9) ** 2)
    alb = mix(alb, GRIME * .9, .35 * np.clip(bind, 0, 1) * (.6 + .4 * hair))
    cheek = smoothstep(-.2, -.7, ctx.N[..., 0]) * _box(P[..., 2], P[..., 1], -300, -200, 80, 125, 14)
    alb = mix(alb, JUTE_DARK * .7, .4 * cheek)
    g = crevice(ctx); alb = mix(alb, GRIME * .6, .5 * g)
    # a torn hole on the right flank: yarn ends curling into it, the grey polymer under
    hole = M_ellipse(u, P[..., 1], -262.0, top_y - 9.5, 7.5, 4.2, np.radians(8)) + (fbm(np.stack([u * .4, P[..., 1] * .4], -1), 3, seed=715) - .5) * 2.4
    hole = np.where(x > 4, hole, 1e3)
    torn = smoothstep(.4, -.4, hole); ring = smoothstep(1.8, 0.0, hole) * (1 - torn)
    under = ASH * (.8 + .2 * hair)[..., None]
    alb = mix(alb, alb * .55, .6 * ring); alb = mix(alb, under, torn * (1 - .6 * in_warp * smoothstep(-1.6, 0, hole))); h = h - .3 * torn
    # frayed ends: the weave loosens and the weft is gone, yarn ends hang over the polymer
    de = np.minimum(z0 - u, u - z1) + (fbm(np.stack([v * .35, u * .05], -1), 3, seed=709) - .5) * 3.0
    fray = smoothstep(3.6, 1.0, de); gone = fray * (1 - in_warp * smoothstep(-.8, .4, de))
    alb = mix(alb, ASH_IN * 1.5, .8 * gone); h = h - .1 * gone
    if ctx.chart.name.startswith('burlap.cap'):
        alb = mix(JUTE_DARK, ASH_IN, .4) * (.7 + .5 * hair)[..., None]; h = h * 0
    smooth = .12 + .05 * hair - .05 * gap + .12 * stain + .1 * cheek
    return dict(albedo=np.clip(alb, 0, 1).astype(F32), smooth=np.clip(smooth, .05, .9).astype(F32), height=(h * .001).astype(F32))


def paint_twine(ctx):
    P = ctx.P; u, v, ang = burlap_coords(P)
    ply = np.abs(frac((v * .8 + u * 1.6) / 1.5) - .5) * 2                # two plies twisted: diagonal grooves
    hair = value(P * 3.5, 721); m = fbm(P * .2, 3, seed=722)
    alb = TWINE * (.75 + .3 * m + .2 * (hair - .5))[..., None] * (1 - .45 * smoothstep(.7, .95, ply))[..., None]
    fuzz = smoothstep(.8, .95, value(P * 6.0, 724)); alb = mix(alb, TWINE * 1.25, .4 * fuzz)
    g = crevice(ctx); alb = mix(alb, GRIME * .7, .6 * g); alb = mix(alb, OIL * 1.3, .4 * smoothstep(.5, .78, fbm(P * .1, 3, seed=723)))
    return dict(albedo=alb.astype(F32), smooth=np.full(m.shape, .18, F32), height=(-.1 * smoothstep(.7, .95, ply)).astype(F32) * .001)


# ------------------------------------------------------------------------------------------- steel
def blackened_steel(ctx, seed, tone=STEEL, gloss=.55, oxide=.5):
    alb, smooth, h = bright_metal(ctx, tone, seed, gloss)
    P = ctx.P; ox = smoothstep(.45, .75, fbm(P * .16, 4, seed=seed + 2)) * oxide * .7 * (1 - edge_wear(ctx, .01, .03, seed + 3))
    alb = mix(alb, tone * .3, ox); smooth = smooth - .15 * ox
    sc = scratches(P, .6, seed + 4, px=max(ctx.mm_per_texel)); alb = mix(alb, tone * 1.15, .5 * sc)
    return alb, smooth, h


def paint_rail(ctx):
    """The rails: black oxide finish (dielectric, so it stays black at grazing angles), worn to grey steel on the
    teeth's edges and tops where mounts slid, rust-brown grime in the slots."""
    P = ctx.P; grain = value(P * 4.0, 192); m = fbm(P * .06, 3, seed=193)     # parkerised base without its bright edge wear:
    a = srgb('#1d1e20') * (.82 + .3 * m + .12 * (grain - .5))[..., None]       # the side rails' ribs are all edge at this size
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
    heat = smoothstep(420, 450, z); tint = mix(np.array([.06, .06, .09], F32), np.array([.10, .07, .05], F32), smoothstep(435, 450, z))
    alb = mix(alb, tint, .45 * heat)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_muzzle(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, tone=srgb('#252526'), seed=181)
    r = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
    soot = np.clip(smoothstep(448, 460, z) * (.5 + .5 * smoothstep(11.0, 6.0, r)) * (.6 + .4 * fbm(P * .3, 3, seed=182)), 0, 1)
    alb = mix(alb, SOOT, .75 * soot); smooth = smooth - .15 * soot
    tip = smoothstep(452, 460, z) * edge_wear(ctx, .015, .05, 183); alb = mix(alb, STEEL * .6, tip); smooth = mix(smooth, .5, tip)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


# ------------------------------------------------------------------------------------------- oxblood touch points
def paint_red(ctx):
    """Oxblood enamel, brushed on over black, chipped and thumbed through on the edges."""
    P = ctx.P; base = STEEL_DARK if ctx.chart.name.startswith(('trigger', 'knob')) else CHAR
    a, s, h = parkerised(ctx, tone=base, seed=221)
    a, s, h, _ = enamel(a, s, h, np.ones(P.shape[:2], F32), OX, ctx, seed=222, angle=np.radians(75), chip=.24, gloss=.6, thick=.04, wear_edges=1.15,
                        age=np.array([.85, .8, .8], F32), dirt=GRIME, shade=(1 + .5 * smoothstep(.2, .9, ctx.N[..., 1]) * smoothstep(.4, .8, fbm(P * .08, 3, seed=223))))
    return dict(albedo=a, smooth=s, height=h * .001)


def paint_carrier_fouled(ctx):
    a, s_, h = bright_metal(ctx, NICKEL * .55, 196, .45, fouling=.65); return dict(albedo=a, smooth=s_, height=h)



def paint_lips_dull(ctx):
    """The magazine's feed lips: blued spring steel, dulled and oily (they face up into the port, so bright steel
    there flares white at every light)."""
    a, s_, h = bright_metal(ctx, STEEL * .5, 197, .42, fouling=.6); return dict(albedo=a, smooth=s_, height=h)


PAINTERS = dict(poly=paint_poly, poly_in=paint_poly_in, cavity=paint_cavity, grip=paint_grip, mag=paint_mag, follower=paint_follower,
                burlap=paint_burlap, twine=paint_twine, rail=paint_rail, steel=paint_steel, steel_dark=paint_steel_dark, steel_in=paint_steel_in,
                barrel=paint_barrel, muzzle=paint_muzzle, red=paint_red, rubber=paint_rubber, lips=paint_lips_dull, brass=paint_brass,
                copper=paint_copper, carrier=paint_carrier_fouled, carrier_dark=paint_carrier_dark)


def paint(ctx):
    # convexity is noisy texel to texel; a light blur turns edge wear into lines instead of salt
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]


def design_preview(path, scale=4):
    """The flank motifs drawn flat (z, y) over the receiver's upper flank and the charging slot, both sides, plus the
    stock's feathers and one magazine flank: a cheap check of the drawing before any bake."""
    from PIL import Image
    tiles = []
    zs = np.arange(-100.0, 414.0, 1.0 / scale); ys = np.arange(2.0, 116.0, 1.0 / scale); Z, Y = np.meshgrid(zs, ys[::-1])
    zs = np.arange(-120.0, 414.0, 1.0 / scale); Z, Y = np.meshgrid(zs, ys[::-1])
    S = slash_layers(Z, Y); L = crow_layers(Z, Y)
    blk = L['black'] < 0
    print('crows: y %.1f..%.1f; nearest z to the slot at y > %.1f: %.1f (slot from z %.1f)' % (Y[blk].min(), Y[blk].max(), M.SLOT['y'][0] - 4,
          Z[blk & (Y > M.SLOT['y'][0] - 4) & (Z < 200)].max(), M.SLOT['z'][0]))
    for side in (1, -1):
        img = np.zeros(Z.shape + (3,), F32) + ASH ** (1 / 2.2)
        face = (Y > M.REC_BOT + 3) & (Y < M.REC_TOP - 5) & (Z > M.REC_Z[0]); hinge = (Z > M.HINGE_Z[0]) & (Z < M.HINGE_Z[1]) & (Y > 13) & (Y < 106)
        img[~(face | hinge)] = .35; img[np.abs(Y - M.STEP_Y[0]) < .6] = .4
        img[((S['sd'] < 0) | (S['rim'] < 0)) & (face | hinge)] = WASH ** (1 / 2.2)
        if side < 0: img[(Z > M.SLOT['z'][0]) & (Z < M.SLOT['z'][1]) & (Y > M.SLOT['y'][0]) & (Y < M.SLOT['y'][1])] = .05
        else: img[(Z > M.PORT['z'][0]) & (Z < M.PORT['z'][1]) & (Y > M.PORT['y'][0]) & (Y < M.PORT['y'][1])] = .05
        img[(L['black'] < 0) | (L['fvane'] < 0)] = (.05, .05, .06); img[(L['sheen'] < 0) & (L['black'] < -.3)] = (.2, .3, .5); img[L['shaft'] < 0] = (.3, .32, .4)
        img[L['eye'] < 0] = (.85, .1, .08)
        if side < 0: img = img[:, ::-1]
        tiles.append(img)
    zs = np.arange(-450.0, -100.0, 1.0 / scale); ys = np.arange(-55.0, 116.0, 1.0 / scale); Z, Y = np.meshgrid(zs, ys[::-1])
    L = stock_feather_layers(Z, Y); img = np.zeros(Z.shape + (3,), F32) + .2
    st = [c for c in M.build() if c.name == 'stock.c1'][0]; Q = st.P[:, [2, 1]] * 1000
    for a, b, c in Q[st.T]:            # rasterise the stock's flat face
        lo = np.floor(np.minimum(np.minimum(a, b), c)); hi = np.ceil(np.maximum(np.maximum(a, b), c))
        mz = (Z[0] >= lo[0]) & (Z[0] <= hi[0]); my = (Y[:, 0] >= lo[1]) & (Y[:, 0] <= hi[1])
        if not mz.any() or not my.any(): continue
        zz, yy = np.meshgrid(Z[0][mz], Y[:, 0][my]); v0, v1 = b - a, c - a; den = v0[0] * v1[1] - v0[1] * v1[0]
        if abs(den) < 1e-9: continue
        l1 = ((zz - a[0]) * v1[1] - (yy - a[1]) * v1[0]) / den; l2 = ((yy - a[1]) * v0[0] - (zz - a[0]) * v0[1]) / den
        ins = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1); sub = img[np.ix_(my, mz)]; sub[ins] = .55; img[np.ix_(my, mz)] = sub
    img[L['fvane'] < 0] = PALE ** (1 / 2.2); img[L['shaft'] < 0] = PALE_SHADE ** (1 / 2.2)
    tiles.append(img)
    ss = np.arange(-10.0, 340.0, 1.0 / scale); tt = np.arange(-30.0, 30.0, 1.0 / scale); S_, T_ = np.meshgrid(ss, tt)
    L = mag_layers(S_, T_); img = np.zeros(S_.shape + (3,), F32) + .3; img[L['fvane'] < 0] = (.85, .82, .75); img[L['shaft'] < 0] = (.5, .48, .42)
    tiles.append(np.ascontiguousarray(np.transpose(img, (1, 0, 2))[:, ::-1]))
    W = max(t.shape[1] for t in tiles); out = []
    for t in tiles:
        pad = np.zeros((t.shape[0] + 8, W, 3), F32) + .1; pad[4:4 + t.shape[0], :t.shape[1]] = t; out.append(pad)
    im = Image.fromarray((np.clip(np.vstack(out), 0, 1) * 255).astype(np.uint8)); im.save(path); return path


def crow_preview(path, scale=8):
    """The hero crow alone, flat, and the same image at the pixels it gets in a Quest 3 at 3 and 6 m."""
    from PIL import Image
    us = np.arange(-60.0, 56.0, 1.0 / scale); vs = np.arange(-26.0, 82.0, 1.0 / scale); U, V = np.meshgrid(us, vs[::-1])
    L = crow(U, V); img = np.zeros(U.shape + (3,), F32) + WASH ** (1 / 2.2)
    img[L['black'] < 0] = (.04, .04, .05); img[(L['sheen'] < 0) & (L['black'] < -.3)] = (.2, .3, .5); img[L['eye'] < 0] = (.85, .1, .08)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)); out = [im]
    for pxmm in (.342, .171):
        w, hh = max(4, round(im.width / scale * pxmm)), max(4, round(im.height / scale * pxmm)); k = max(1, im.height // hh // 2)
        out.append(im.resize((w, hh), Image.LANCZOS).resize((w * k, hh * k), Image.NEAREST))
    W = sum(o.width for o in out) + 40; sheet = Image.new('RGB', (W, im.height), (26, 26, 30)); xo = 0
    for o in out: sheet.paste(o, (xo, 0)); xo += o.width + 20
    sheet.save(path); return path
