"""BONEYARD paint for the MK18: every finish and every motif is a procedure of the texel's model position (mm), normal,
baked occlusion and convexity. Nothing is sampled from images. No letters, numbers or logos anywhere.

Layers, bottom up: the part's own finish (hard-anodised black aluminium, parkerised steel, black polymer, bright
steel) -> hand-brushed bone-white enamel (ribcage, skull and crossbones, spider web, stock) -> black enamel flames ->
fluorescent pink accents on what the hands touch to reload (charging knob, magazine baseplate, trigger, magazine
catch), the skull's eyes and their drips, the spider -> handling wear, grime, dust and carbon.

Matte black finishes are dielectric (fine/PROCEDURE.md: metal glares white at grazing angles); worn-through
aluminium on them is painted as a light, smoother dielectric, which reads as bare metal in the game's light.
"""
import numpy as np
from fine.noise import fbm, value, ridged, cells, smoothstep, mix, srgb, warp
from . import mk18_model as M

F32 = np.float32

# ------------------------------------------------------------------------------------------- palette (linear)
ANOD = srgb('#17181b'); ANOD_IN = srgb('#0b0b0c'); ALU = srgb('#a9abae'); GRIME = srgb('#2b261f'); DUST = srgb('#5a554b'); SOOT = srgb('#0a0908')
PARK = srgb('#2b2c2d'); POLY = srgb('#18191b'); POLY_MAG = srgb('#1d1e20'); RUBBER = srgb('#0f0f10')
BONE = srgb('#e4dcc4'); BONE_OLD = srgb('#c3b48d'); BONE_DIRT = srgb('#6e5f40'); ENAMEL_BLACK = srgb('#0e0e0f')
PINK = srgb('#ff2a8a'); PINK_DEEP = srgb('#c8126a'); PINK_LIT = srgb('#ff86bd')
BONE_SHADE = srgb('#93855f'); BONE_LIT = srgb('#f7f2e4')   # a painter's shadow and highlight tones for bone
YELLOW = BONE_OLD / BONE                                    # what age does to bone-white enamel
STEEL = np.array([.56, .56, .57], F32); STEEL_DARK = srgb('#26272a'); NICKEL = np.array([.66, .65, .62], F32); CHROME = np.array([.78, .78, .80], F32)
BRASS = np.array([.80, .60, .30], F32); COPPER = np.array([.80, .45, .30], F32)

METAL = {'steel', 'steel_in', 'pinsteel', 'stud', 'carrier', 'carrier_dark', 'lips', 'brass', 'copper'}


def metallic(chart): return 1.0 if chart.material in METAL else 0.0


# ------------------------------------------------------------------------------------------- helpers
def frac(x): return x - np.floor(x)


def full(ctx, c): return np.broadcast_to(np.asarray(c, F32), ctx.P.shape).astype(F32).copy()


def sd_circle(u, v, cx, cy, r): return np.hypot(u - cx, v - cy) - r


def sd_box(u, v, cx, cy, hw, hh, r=0.0):
    qx = np.abs(u - cx) - hw + r; qy = np.abs(v - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_segment(u, v, a, b):
    ax, ay = a; bx, by = b; ex, ey = bx - ax, by - ay; L2 = ex * ex + ey * ey + 1e-9
    t = np.clip(((u - ax) * ex + (v - ay) * ey) / L2, 0, 1); return np.hypot(u - ax - ex * t, v - ay - ey * t), t


def sd_polyline(u, v, pts, signed=False):
    """Distance to a polyline, the arc length (mm) of the closest point, and the total length. signed: also the
    side (+1 left of the direction of travel, -1 right) of each point."""
    pts = np.asarray(pts, F32); best = np.full(u.shape, 1e9, F32); along = np.zeros(u.shape, F32); acc = 0.0; sgn = np.ones(u.shape, F32)
    for i in range(len(pts) - 1):
        d, t = sd_segment(u, v, pts[i], pts[i + 1]); L = float(np.hypot(*(pts[i + 1] - pts[i])))
        m = d < best; best = np.where(m, d, best); along = np.where(m, acc + t * L, along); acc += L
        if signed:
            ex, ey = pts[i + 1] - pts[i]; sgn = np.where(m, np.where(ex * (v - pts[i][1]) - ey * (u - pts[i][0]) >= 0, 1.0, -1.0), sgn)
    return (best, along, acc, sgn.astype(F32)) if signed else (best, along, acc)


def sd_polygon(u, v, poly):
    poly = np.asarray(poly, F32); d = np.full(u.shape, 1e18, F32); inside = np.zeros(u.shape, bool); n = len(poly)
    for i in range(n):
        a = poly[i]; b = poly[(i + 1) % n]; ex, ey = b[0] - a[0], b[1] - a[1]; wx, wy = u - a[0], v - a[1]
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); dx, dy = wx - ex * t, wy - ey * t; d = np.minimum(d, dx * dx + dy * dy)
        c1 = v >= a[1]; c2 = v < b[1]; c3 = ex * wy > ey * wx; inside ^= (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
    return np.where(inside, -1.0, 1.0).astype(F32) * np.sqrt(d)


def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)


def bezier(p0, p1, p2, p3, n=12):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = (np.asarray(p, F32) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def hand(u, v, seed, amp=.35, fine=.08):
    """Hand-drawn wobble for a design's coordinates: a slow drift and a little tremor (mm)."""
    p = np.stack([u * .09, v * .09], -1); q = np.stack([u * .7, v * .7], -1)
    du = (fbm(p, 3, seed=seed) - .5) * 2 * amp + (value(q, seed + 5) - .5) * 2 * fine
    dv = (fbm(p + 13.7, 3, seed=seed + 1) - .5) * 2 * amp + (value(q + 7.1, seed + 6) - .5) * 2 * fine
    return u + du, v + dv


def edge_wear(ctx, lo=.016, hi=.04, seed=40, grain=.22, gate=(.46, .68)):
    """Finish rubbed off along outside edges as a line: on a well-worn stretch (a 10-20 mm rhythm) it is wide and
    bright, elsewhere it narrows to the sharpest part of the edge and fades, so an edge reads as one continuous worn
    line of varying width, never as dashes or salt."""
    n = fbm(ctx.P * (grain * .4), 2, seed=seed); fine = value(ctx.P * 1.4, seed + 1)
    g = smoothstep(gate[0] - .14, gate[1], n); shift = (1 - g) * (hi - lo) * 1.5
    return smoothstep(lo + shift, hi + shift, ctx.cvx) * (.3 + .7 * g) * (.88 + .12 * fine)


def crevice(ctx, lo=-.03, hi=-.14):
    return np.clip(smoothstep(lo, hi, ctx.cvx) + smoothstep(.78, .35, ctx.ao) * .7, 0, 1)


def scratches(P, density=.5, seed=70, scale=.9, px=.3):
    """Hairline scratches in three directions: one line per 1/scale mm band at a random offset, wandering a little,
    present on long stretches. Drawn box-filtered for a texel of px mm, so a 0.1 mm hairline is a faint continuous
    line, never a row of dots."""
    out = 0; w = .07
    for k in range(3):
        ang = 1.3 * k + .4; c, s = np.cos(ang), np.sin(ang); u = P[..., 2] * c + (P[..., 0] + P[..., 1]) * s * .7; v = -P[..., 2] * s + (P[..., 0] - P[..., 1]) * c
        vv = v + (value(np.stack([u * .03, v * .03, 0 * u + k], -1), seed + 20 + k) - .5) * .6
        band = np.floor(vv * scale); o = .2 + .6 * value(np.stack([band * 1.37 + .5, band * .71 + .5, 0 * u + k], -1), seed + k)
        dist = np.abs(frac(vv * scale) - o) / scale
        gate = value(np.stack([u * .06, band * 1.1 + .5, 0 * u + k], -1), seed + 9 + k)
        line = np.clip((w + .5 * px - dist) / px, 0, 1) * min(1.0, 2.5 * w / px)
        out = np.maximum(out, line * smoothstep(1 - .16 * density, 1.0, gate))
    return out


def up(ctx): return np.clip(ctx.N[..., 1], 0, 1)


def side(ctx, sign, lo=.35, hi=.6): return smoothstep(lo, hi, sign * ctx.N[..., 0])


# ------------------------------------------------------------------------------------------- base finishes
def anodised(ctx, tone=ANOD, seed=1, wear=1.0, gloss=.40):
    """Hard-anodised black aluminium: faint mottle, satin sheen, edges rubbed through to bright aluminium,
    hairline scratches, grime in creases, dust on what faces up."""
    P = ctx.P; mott = fbm(P * .05, 4, seed=seed); micro = value(P * 2.2, seed + 3)
    alb = tone * (.85 + .3 * mott + .06 * (micro - .5))[..., None]; h = .004 * (micro - .5)
    smooth = gloss + .06 * (mott - .5) + .12 * (fbm(P * .012, 2, seed=seed + 30) - .5)      # handling polish, slow patches
    sc = scratches(P, .55, seed + 7, px=max(ctx.mm_per_texel)); alb = mix(alb, ALU * .5, .6 * sc); smooth = smooth + .12 * sc; h = h - .006 * sc
    w = edge_wear(ctx, seed=seed + 11) * wear
    w = np.maximum(w, edge_wear(ctx, .05, .08, seed + 12, .3, (.5, .64)) * .7 * wear)
    alb = mix(alb, ALU * (.5 + .1 * micro)[..., None], .85 * w); smooth = mix(smooth, .62, w)
    g = crevice(ctx); alb = mix(alb, GRIME, .55 * g); smooth = smooth - .18 * g
    d = up(ctx) * smoothstep(.45, .8, fbm(P * .08, 3, seed=seed + 21)) * .22; alb = mix(alb, DUST, d); smooth = smooth - .15 * d
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


def dark_inside(ctx, tone=ANOD_IN):
    m = fbm(ctx.P * .06, 3, seed=5); return (tone * (.8 + .4 * m)[..., None]).astype(F32), np.full(m.shape, .22, F32), np.zeros(m.shape, F32)


def polymer(ctx, tone=POLY, seed=50, stipple=0.0, gloss=.30, wear=.6):
    P = ctx.P; m = fbm(P * .07, 3, seed=seed); n = value(P * 3.1, seed + 2)
    alb = tone * (.88 + .24 * m + .1 * (n - .5))[..., None]; smooth = gloss + .05 * (m - .5); h = .006 * (n - .5)
    if stipple:
        d, _, _ = cells(np.stack([P[..., 2] * .9 + P[..., 0] * .5, P[..., 1] * .9 - P[..., 0] * .4], -1), seed=seed + 4)
        bump = smoothstep(.55, .15, d); h = h + stipple * bump; alb = alb * (1 + .12 * bump)[..., None]; smooth = smooth - .08 * bump
    w = edge_wear(ctx, .014, .035, seed + 9) * wear; alb = mix(alb, tone * 2.6, w); smooth = mix(smooth, .5, w)
    g = crevice(ctx); alb = mix(alb, GRIME, .5 * g); smooth = smooth - .12 * g
    sc = scratches(P, .4, seed + 13, px=max(ctx.mm_per_texel)); alb = mix(alb, tone * 3.0, .5 * sc)
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


def parkerised(ctx, tone=PARK, seed=60):
    P = ctx.P; grain = value(P * 4.0, seed); m = fbm(P * .06, 3, seed=seed + 1)
    alb = tone * (.82 + .3 * m + .12 * (grain - .5))[..., None]; smooth = .28 + .06 * (grain - .5); h = .006 * (grain - .5)
    w = edge_wear(ctx, .014, .04, seed + 5) * .7; alb = mix(alb, STEEL * .55, w); smooth = mix(smooth, .5, w)
    g = crevice(ctx); alb = mix(alb, SOOT, .5 * g)
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), h.astype(F32)


def bright_metal(ctx, tone=STEEL, seed=80, gloss=.58, fouling=0.0):
    P = ctx.P; m = fbm(P * .1, 3, seed=seed); brush = value(np.stack([P[..., 0] * 3, P[..., 1] * 3, P[..., 2] * .2], -1), seed + 1)
    alb = tone * (.9 + .16 * m + .06 * (brush - .5))[..., None]; smooth = gloss + .08 * (brush - .5)
    if fouling:
        f = smoothstep(.45, .75, fbm(P * .09, 4, seed=seed + 3)) * fouling; alb = mix(alb, SOOT * 2, .8 * f); smooth = smooth - .25 * f
    g = crevice(ctx); alb = mix(alb, SOOT * 3, .5 * g); smooth = smooth - .2 * g
    return alb.astype(F32), np.clip(smooth, .05, .95).astype(F32), np.zeros(m.shape, F32)


# ------------------------------------------------------------------------------------------- brushed enamel
def enamel(alb, smooth, h, cov, colour, ctx, seed, angle=0.0, streak=1.0, chip=.35, gloss=.55, thick=.035, wear_edges=1.0, under=None, dirt=BONE_DIRT, shade=None, age=None):
    """Lays a hand-brushed enamel over (alb, smooth, h) where cov (0..1) says paint. Brush streaks run along `angle`
    (radians in the z-y plane), the paint pools a little at its edges, chips flake off (showing `under` or what was
    there), and convex edges rub through it."""
    P = ctx.P; z, y = P[..., 2], P[..., 1]
    ca, sa = np.cos(angle), np.sin(angle); a = z * ca + y * sa; b = -z * sa + y * ca
    st = fbm(np.stack([a * .07, b * 1.5, P[..., 0] * .3], -1), 4, seed=seed)           # streaks along the stroke
    hair = value(np.stack([a * .25, b * 6.0, P[..., 0]], -1), seed + 1)                   # bristle lines
    col = colour * (.9 + .16 * (st - .5) * streak + .05 * (hair - .5))[..., None]
    if shade is not None: col = col * shade[..., None]
    # yellowing and dirt worked into the brush ridges
    aged = smoothstep(.35, .85, fbm(P * .045, 3, seed=seed + 2))
    col = mix(col, colour * age if age is not None else (colour * YELLOW if colour is BONE else colour * .85), .45 * aged)
    flake, ring = chips(ctx, chip, seed + 3)
    rub = edge_wear(ctx, .012, .03, seed + 4) * wear_edges
    c = np.clip(cov * (1 - flake) * (1 - rub), 0, 1)
    edge_pool = smoothstep(.0, .45, cov) * smoothstep(1.0, .55, cov)
    col = col * (1 - .25 * edge_pool)[..., None]
    g = crevice(ctx); col = mix(col, dirt, .5 * g)
    new_alb = mix(alb if under is None else mix(alb, under, cov * flake), col, c)
    new_alb = mix(new_alb, new_alb * .6, ring * cov * .6)
    new_smooth = mix(smooth, gloss - .06 * (1 - st) - .2 * g, c)
    new_h = h + cov * (1 - flake) * (thick * (.75 + .5 * st) + .015 * edge_pool + .008 * hair) - ring * cov * .01
    return new_alb.astype(F32), new_smooth.astype(F32), new_h.astype(F32), c


def chips(ctx, amount, seed):
    """Paint knocked off: irregular flakes (domain-warped fractal noise over a threshold) that gather on edges and in
    a few knocked zones, with a lifted darker rim. Returns (flake, rim)."""
    P = ctx.P; q = warp(P * .2, 1.6, 1.0, seed=seed, octaves=2); n = fbm(q, 4, seed=seed + 1)
    zone = smoothstep(.5, .75, fbm(P * .025, 2, seed=seed + 2)); edge = smoothstep(.01, .035, ctx.cvx)
    lift = n + .2 * edge + .12 * zone - .32 * (1 - amount)
    return smoothstep(.735, .75, lift), smoothstep(.70, .735, lift) * smoothstep(.75, .735, lift)


def aa(sd, ctx, soft=1.0):
    px = max(ctx.mm_per_texel) * soft; return smoothstep(px, -px, sd)


def brushed(alb, smooth, h, sd, along, across, colour, ctx, seed, sd_dark=None, sd_lit=None, dark=None, lit=None, width=2.0, dry=1.0,
            mask=1.0, chip=.3, gloss=.55, thick=.035, wear_edges=1.0, under=None, dirt=BONE_DIRT, age=None):
    """A motif painted by hand with a brush. sd: the motif's signed distance (mm, negative inside); along / across: the
    stroke coordinates (mm) of the nearest part of the motif.
    - every stroke band (`width` mm across) carries its own load of paint, which drifts slowly along it;
    - the hairs leave streaks along the stroke;
    - the boundary follows the bristles, and thin, dry paint lets the black show through as streaks near the edge;
    - form shading as a sign painter does it: a darker crescent on the side away from the light (sd_dark: the motif's
      distance with the shape moved toward the light) and a paler one on the lit side (sd_lit: moved away), both with
      brushy edges.
    Then it goes on as enamel (chips, rubbed edges, edge pooling, crevice dirt, paint thickness)."""
    bb = across / width + (fbm(np.stack([along * .04, across * .04], -1), 2, seed=seed) - .5) * 1.2
    band = np.floor(bb)
    load = value(np.stack([band * 3.1 + .5, along * .025 + band * .37], -1), seed + 1)
    bristle = .6 * value(np.stack([along * .09, across * 1.8], -1), seed + 2) + .4 * value(np.stack([along * .035, across * 4.0], -1), seed + 3)
    rag = ((bristle - .5) * .75 + (load - .5) * .4) * dry
    inner = smoothstep(-2.2, 0.0, sd)
    cov = aa(sd + rag * inner, ctx) * mask
    thin = smoothstep(-1.6, 0.0, sd + rag) * .7 + smoothstep(.35, .1, load) * .35
    cov = cov * (1 - np.clip(thin, 0, 1) * smoothstep(.55, .25, bristle) * .8 * dry)
    col = colour * (.95 + .14 * (load - .5) + .1 * (bristle - .5))[..., None]
    if sd_dark is not None: col = mix(col, dark * (.95 + .1 * load)[..., None], .9 * smoothstep(-.4, .6, sd_dark + (bristle - .5) * .9))
    if sd_lit is not None: col = mix(col, lit, .75 * smoothstep(-.4, .6, sd_lit + (bristle - .5) * .9))
    return enamel(alb, smooth, h, cov, col, ctx, seed + 5, streak=0.0, chip=chip, gloss=gloss + .06 * (load - .5), thick=thick * (.8 + .4 * load),
                  wear_edges=wear_edges, under=under, dirt=dirt, age=age)


# ------------------------------------------------------------------------------------------- motifs (design space: z, y in mm)
RIB_Z = (234.0, 288.0, 340.0, 392.0, 444.0, 496.0, 549.0)   # the gaps between the handguard's side slots
SPINE_Y = 30.0                                                  # below the slot row (y 37.4 to 47.9)


def spine(z, y, z0, z1, yc, take=None):
    """Vertebrae 12.5 mm apart along z from z0 to z1 at height yc: spool-shaped bodies with narrow dark discs between
    them and a spinous process pointing down and back under each, which is what makes a row of bones read as a
    backbone. take(sd, along, across) collects stroke coordinates."""
    sd = np.full(z.shape, 1e9, F32)
    for zc in np.arange(z0, z1, 12.5):
        pinch = 1 - .08 * np.exp(-((z - zc) / 2.6) ** 2)
        v = sd_box(z, yc + (y - yc) / pinch, zc, yc, 5.0, 3.4, 1.6) * pinch
        v = smin(v, sd_polygon(z, y, [(zc - 2.2, yc - 2.0), (zc + 2.6, yc - 2.0), (zc - 6.8, yc - 9.2)]), .9)
        if take is not None: take(v, z, y - yc)
        sd = np.minimum(sd, v)
    return sd


def ribcage(z, y, coords=False):
    """A ribcage seen from the side on the handguard's flank: a spine of vertebrae below the slots, and bold ribs that
    rise from it through the gaps between the slots and sweep back to rounded ends near the top. Returns sd, or
    (sd, along, across) with the stroke coordinates of the nearest bone."""
    sd = np.full(z.shape, 1e9, F32); best = sd.copy(); al_ = np.zeros(z.shape, F32); ac_ = np.zeros(z.shape, F32)

    def take(d, al, ac):
        nonlocal best, al_, ac_
        if coords:
            m = d < best; best = np.where(m, d, best); al_ = np.where(m, al, al_); ac_ = np.where(m, ac, ac_)
    for k, z0 in enumerate(RIB_Z):
        lean = .65 if k in (0, len(RIB_Z) - 1) else 1.0
        tip = (z0 - 16.0 * lean, 61.8)
        pts = bezier((z0 + 9.0, SPINE_Y + 4.0), (z0 + 1.0, 39.0), (z0 + 1.0, 50.0), tip, n=14)
        r = sd_polyline(z, y, pts, signed=coords)
        t = np.clip(r[1] / r[2], 0, 1); w = 2.2 + 1.05 * np.sin(np.pi * t) ** .7
        rib = smin(smin(r[0] - w, sd_circle(z, y, z0 + 9.4, SPINE_Y + 3.6, 3.0), 1.3), sd_circle(z, y, tip[0] - .4, tip[1] + .2, 2.5), 1.0)
        if coords: take(rib, r[1], r[0] * r[3])
        sd = smin(sd, rib, .9)
    sd = np.minimum(sd, spine(z, y, 230.5, 552.0, SPINE_Y, take if coords else None))
    return (sd, al_, ac_) if coords else sd


FLUTE_Y, POUR_Y = 42.5, 58.5     # the left flute's centre (y 30 to 50); the lower edge of the poured band on the right relief panel (y 31 to 66)
DRIPS = [(-33.0, 8.0, 1.8), (-19.5, 18.5, 2.4), (-1.0, 11.0, 2.0), (14.0, 4.5, 1.5), (27.5, 20.5, 2.6), (47.0, 9.5, 1.9), (64.0, 15.0, 2.2)]


def pour_sd(z, y):
    """Bone-white paint poured along the top of the right relief panel and running down in drips of uneven length,
    each ending in a bead. Negative inside."""
    edge = POUR_Y - 1.8 * np.sin(z / 9.1 + .4) - 1.0 * np.sin(z / 3.9 + 1.0) - .5 * np.sin(z / 1.9)
    sd = edge - y
    for zc, L, w in DRIPS:
        d, al, tot = sd_polyline(z, y, [(zc, POUR_Y + 1.5), (zc + .4, POUR_Y - L * .5), (zc - .2, POUR_Y - L)])
        t = np.clip(al / tot, 0, 1); drip = smin(d - w * (1 - .3 * t), sd_circle(z, y, zc - .2, POUR_Y - L - w * .5, w * 1.3), .7)
        sd = smin(sd, drip, 1.6)
    return sd


SKULL_C = (168.0, -26.0)


def skull_layers(z, y, coords=False):
    """Skull over crossed bones, for the left well panel. Returns dict(bone, black, pink sd) and, with coords, the
    stroke coordinates (along, across) of the nearest bone."""
    a = SKULL_C[0] - z; b = y - SKULL_C[1]     # a: +left of the skull as seen from the gun's left side
    cran = sd_circle(a, b, 0, 4.0, 12.5); jaw = sd_box(a, b, 0, -9.5, 8.6, 6.4, 3.4); cheek = sd_box(a, b, 0, -3.5, 11.2, 4.0, 4.0)
    skull = smin(smin(cran, jaw, 3.0), cheek, 2.0)
    bones = np.full(a.shape, 1e9, F32); along = b.copy(); across = a.copy()
    for sgn in (1, -1):
        th = np.radians(31 * sgn); ca, sa = np.cos(th), np.sin(th); s = a * ca + b * sa; t = -a * sa + b * ca
        shaft = sd_box(s, t, 0, 0, 23.0, 2.5, 2.5)
        k = np.minimum(np.minimum(sd_circle(s, t, 24.6, 2.5, 3.4), sd_circle(s, t, 24.6, -2.5, 3.4)),
                       np.minimum(sd_circle(s, t, -24.6, 2.5, 3.4), sd_circle(s, t, -24.6, -2.5, 3.4)))
        one = smin(shaft, k, 1.6)
        if coords: m = one < bones; along = np.where(m, s, along); across = np.where(m, t, across)
        bones = np.minimum(bones, one)
    if coords: m = skull < bones; along = np.where(m, b, along); across = np.where(m, a, across)
    bones = np.maximum(bones, -(skull - 1.3))          # a black gap separates the skull from the bones
    bone = np.minimum(bones, skull)
    eyes = np.minimum(sd_circle(a, (b + 1.0) * 1.08, -5.3, 0, 4.1), sd_circle(a, (b + .8) * 1.12, 5.1, 0, 3.7))
    nose = sd_polygon(a, b, [(-1.9, -7.4), (1.9, -7.4), (0.0, -4.1)])
    # a grin: a black mouth with rounded teeth hanging from the top and standing on the bottom
    mouth = sd_box(a, b, 0, -11.9, 6.3, 2.6, 1.3); teeth = np.full(a.shape, 1e9, F32)
    for ax in (-4.3, -1.45, 1.45, 4.3): teeth = np.minimum(teeth, sd_box(a, b, ax, -10.4, 1.05, 1.4, .6))
    for ax in (-2.9, 0.0, 2.9): teeth = np.minimum(teeth, sd_box(a, b, ax, -13.5, 1.05, 1.15, .55))
    mouth = np.maximum(mouth, -teeth)
    crack, _, _ = sd_polyline(a, b, [(-3.0, 16.6), (-4.4, 13.0), (-2.6, 10.6), (-4.2, 7.6), (-3.2, 5.6)]); crack = crack - .38
    cheekline = np.maximum(np.abs(sd_circle(a, b, 0, -1.0, 11.0)) - .35, -(b + 6.5))
    cheekline = np.maximum(cheekline, b + 2.0)
    black = np.minimum(np.minimum(nose, mouth), np.minimum(crack, cheekline))
    drips = np.full(a.shape, 1e9, F32)
    for ex, length, r_end, w0 in ((-5.0, 19.0, 1.45, 1.0), (5.3, 11.5, 1.25, .85), (-7.2, 7.0, 1.05, .7)):
        d, al, L = sd_polyline(a, b, [(ex, -3.0), (ex + .35, -3.0 - length * .45), (ex - .15, -3.0 - length * .8), (ex + .25, -3.0 - length)])
        t = np.clip(al / L, 0, 1); w = w0 * (1 - .35 * t) * (1 + .1 * np.sin(t * 13))
        drips = np.minimum(drips, smin(d - w, sd_circle(a, b, ex + .25, -3.0 - length - r_end * .55, r_end), .6))
    pink = np.minimum(eyes, drips)
    out = dict(bone=bone, black=black, pink=pink)
    if coords: out.update(along=along, across=across)
    return out


WEB_C = (131.5, -6.5)


def web_layers(z, y):
    """A spider web in the top rear corner of the right well panel and a pink spider on its thread."""
    cz, cy = WEB_C; ang = np.radians([-4, -24, -45, -66, -86]); rad = np.array([46, 40, 37, 38, 41], F32)
    lines = np.full(z.shape, 1e9, F32)
    spokes = [np.array([(cz, cy), (cz + r * np.cos(t), cy + r * np.sin(t))], F32) for t, r in zip(ang, rad)]
    for s in spokes:
        d, _, _ = sd_polyline(z, y, s); lines = np.minimum(lines, d - .45)
    for ring in (9.0, 16.5, 24.5, 33.0):
        pts = []
        for k in range(len(ang)):
            p = np.array([cz + ring * np.cos(ang[k]), cy + ring * np.sin(ang[k])])
            if k:
                q = np.array([cz + ring * np.cos(ang[k - 1]), cy + ring * np.sin(ang[k - 1])]); mid = (p + q) / 2; mid = mid + (np.array([cz, cy]) - mid) * .13
                pts.append(mid)
            pts.append(p)
        d, _, _ = sd_polyline(z, y, np.array(pts, F32)); lines = np.minimum(lines, d - .38)
    sx, sy = 191.0, -34.0
    thread, _ = sd_segment(z, y, (sx, sy + 3.0), (sx, -6.0)); lines = np.minimum(lines, thread - .3)
    body = smin(sd_circle(z, (y - sy) * 1.15 + sy, sx, sy - .8, 3.1), sd_circle(z, y, sx, sy + 3.0, 1.9), .8)
    legs = np.full(z.shape, 1e9, F32)
    for sgn in (1, -1):
        for k, (dy, reach, drop) in enumerate(((2.6, 6.5, 3.5), (1.2, 7.5, 1.5), (-.4, 7.2, -1.5), (-1.8, 6.0, -4.0))):
            p0 = (sx + sgn * 1.6, sy + dy); p1 = (sx + sgn * (reach * .55), sy + dy + 2.6); p2 = (sx + sgn * reach, sy + dy - drop)
            d, _, _ = sd_polyline(z, y, np.array([p0, p1, p2], F32)); legs = np.minimum(legs, d - .42)
    return lines, smin(body, legs, .4)


# Flame tongues: (base, control 1, control 2, tip, half width at the base). They lick back from a black mass at the
# stock's nose: fat S-curved bodies that taper to curled points, laid along the top bar and down the strut.
TONGUES = [((-160, 60), (-205, 49), (-245, 72), (-302, 63), 9.0),
           ((-162, 41), (-215, 30), (-268, 55), (-348, 44), 11.0),
           ((-168, 51), (-198, 45), (-222, 58), (-246, 54), 5.0),
           ((-165, 24), (-198, 15), (-228, 33), (-268, 29), 6.5),
           ((-172, 16), (-212, 4), (-250, -32), (-322, -62), 7.5),
           ((-178, 4), (-200, -6), (-214, -10), (-238, -24), 4.0)]


def flames_sd(z, y):
    """Black hot-rod flames licking back from the stock's nose. Negative inside the flames."""
    out = (-166.0 + 6.0 * np.sin(y / 8.5) + 3.0 * np.sin(y / 3.7 + 1.3)) - z
    for b, c1, c2, tip, W in TONGUES:
        pts = bezier(b, c1, c2, tip, n=16); d, al, L = sd_polyline(z, y, pts); t = al / L
        w = 1.3 * W * (1 - t) ** .8 * (.85 + .15 * np.sin(t * 7.0))
        out = smin(out, d - w, 4.0)
    return out


# ------------------------------------------------------------------------------------------- painters
def paint_anod(ctx):
    P = ctx.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; name = ctx.chart.name
    alb, smooth, h = anodised(ctx)
    # carbon blown back around the ejection port
    port = smoothstep(.0, .6, x / 30) * smoothstep(-8, 0, -np.abs(z - 154) + 54) * smoothstep(-8, 0, -np.abs(y - 49.5) + 20)
    carbon = port * smoothstep(.35, .7, fbm(P * .12, 3, seed=31)); alb = mix(alb, SOOT, .55 * carbon); smooth = smooth - .2 * carbon
    sideways = np.maximum(side(ctx, 1), side(ctx, -1))
    if name.startswith('hg.') and not name.startswith('hg.in'):
        zz, yy = hand(z, y, 7, .45, .09); sd, al, ac = ribcage(zz, yy, coords=True); face = smoothstep(.3, .55, np.abs(ctx.N[..., 0]))
        alb, smooth, h, _ = brushed(alb, smooth, h, sd, al, ac, BONE, ctx, 101, sd_dark=ribcage(zz - 1.0, yy - 1.4), sd_lit=ribcage(zz + .7, yy + 1.0),
                                    dark=BONE_SHADE, lit=BONE_LIT, width=1.7, mask=face, chip=.4, age=YELLOW)
    if name == 'upper.f4.p1.floor':
        zz, yy = hand(z, y, 15, .35, .07); al = np.zeros(z.shape, F32); ac = np.zeros(z.shape, F32); best = np.full(z.shape, 1e9, F32)

        def take(d, a_, c_):
            nonlocal best, al, ac
            m = d < best; best = np.where(m, d, best); al = np.where(m, a_, al); ac = np.where(m, c_, ac)
        sd = spine(zz, yy, -36.0, 204.0, FLUTE_Y, take)
        alb, smooth, h, _ = brushed(alb, smooth, h, sd, al, ac, BONE, ctx, 141, sd_dark=spine(zz - 1.0, yy - 1.4, -36.0, 204.0, FLUTE_Y),
                                    sd_lit=spine(zz + .7, yy + 1.0, -36.0, 204.0, FLUTE_Y), dark=BONE_SHADE, lit=BONE_LIT, width=1.7, chip=.4, age=YELLOW)
    if name == 'upper.f0.p1.floor':
        zz, yy = hand(z, y, 16, .3, .06); sd = pour_sd(zz, yy)
        alb, smooth, h, _ = brushed(alb, smooth, h, sd, yy, zz, BONE, ctx, 151, sd_dark=pour_sd(zz - .9, yy - 1.3), sd_lit=pour_sd(zz + .6, yy + .9),
                                    dark=BONE_SHADE, lit=BONE_LIT, width=1.6, dry=.6, chip=.35, gloss=.6, thick=.05, age=YELLOW)
    if name.startswith('lower.left'):
        zz, yy = hand(z, y, 11, .34, .08); face = side(ctx, -1)
        L = skull_layers(zz, yy, coords=True); Ld = skull_layers(zz - 1.5, yy - 2.0); Ll = skull_layers(zz + 1.0, yy + 1.3)
        alb, smooth, h, cov = brushed(alb, smooth, h, L['bone'], L['along'], L['across'], BONE, ctx, 111, sd_dark=Ld['bone'], sd_lit=Ll['bone'],
                                      dark=BONE_SHADE, lit=BONE_LIT, width=2.2, dry=.7, mask=face, chip=.35, age=YELLOW)
        rag = (value(np.stack([zz * .9, yy * .9], -1), 114) - .5) * .4
        cb = aa(L['black'] + rag, ctx, .8) * face * smoothstep(.0, .3, cov); alb = mix(alb, ENAMEL_BLACK, cb); smooth = mix(smooth, .45, cb); h = h - .02 * cb
        alb, smooth, h, _ = brushed(alb, smooth, h, L['pink'], yy, zz, PINK, ctx, 112, sd_dark=Ld['pink'], sd_lit=Ll['pink'], dark=PINK_DEEP * .75,
                                    lit=PINK_LIT, width=1.2, dry=.6, mask=face, chip=.25, gloss=.62, thick=.045)
    if name.startswith('lower.right'):
        zz, yy = hand(z, y, 13, .15, .04); lines, spider = web_layers(zz, yy); face = side(ctx, 1)
        panel = smoothstep(.5, -.5, np.maximum(np.maximum(127.5 - z, z - 208.5), np.maximum(-54.5 - y, y + 2.5)))
        cov = aa(lines, ctx, .9) * face * panel * (.55 + .45 * smoothstep(.25, .6, fbm(P * .3, 3, seed=121)))
        alb, smooth, h, _ = enamel(alb, smooth, h, cov, BONE, ctx, seed=122, angle=np.radians(-40), chip=.2, thick=.02)
        cp = aa(spider, ctx, .8) * face; alb, smooth, h, _ = enamel(alb, smooth, h, cp, PINK, ctx, seed=123, angle=0.0, chip=.15, gloss=.62)
    if name.startswith('rail'):
        top = smoothstep(.7, .9, ctx.N[..., 1]) * smoothstep(86.6, 87.2, y)
        scuff = top * smoothstep(.35, .7, fbm(P * np.array([.12, .2, .035], F32), 3, seed=131))   # long polished runs along the rail, not stripes across it
        alb = mix(alb, ALU * .55, .35 * scuff); smooth = mix(smooth, .58, scuff)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_anod_in(ctx):
    a, s, h = dark_inside(ctx); return dict(albedo=a, smooth=s, height=h)


def paint_cavity(ctx):
    return dict(albedo=full(ctx, (.012, .012, .012)), smooth=np.full(ctx.P.shape[:2], .15, F32))


def paint_rail(ctx): return paint_anod(ctx)


def paint_tube(ctx):
    alb, smooth, h = anodised(ctx, seed=141, gloss=.44); return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_control(ctx):
    alb, smooth, h = anodised(ctx, tone=srgb('#1c1d20'), seed=151, wear=1.6, gloss=.42)
    if ctx.chart.plane is not None:   # cross ribs on the flat of a lever
        rib = smoothstep(.5, .2, np.abs(frac(ctx.S / 1.6) - .5) * 2); alb = alb * (1 - .25 * rib)[..., None]; h = h - .04 * rib
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_steel_dark(ctx):
    alb, smooth, h = parkerised(ctx, tone=STEEL_DARK, seed=161); return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_barrel(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, seed=171)
    heat = smoothstep(560, 640, z); tint = mix(np.array([.06, .06, .09], F32), np.array([.10, .07, .05], F32), smoothstep(590, 640, z))
    alb = mix(alb, tint, .45 * heat); soot = smoothstep(600, 640, z) * smoothstep(.4, .7, fbm(P * .2, 3, seed=172)); alb = mix(alb, SOOT, .5 * soot)
    return dict(albedo=alb, smooth=smooth - .1 * soot, height=h * .001)


def paint_muzzle(ctx):
    P = ctx.P; z = P[..., 2]; alb, smooth, h = parkerised(ctx, tone=srgb('#252526'), seed=181)
    r = np.hypot(P[..., 0], P[..., 1] - M.BORE_Y)
    soot = np.clip(smoothstep(648, 668, z) * (.5 + .5 * smoothstep(12.0, 6.5, r)) * (.6 + .4 * fbm(P * .3, 3, seed=182)), 0, 1)
    alb = mix(alb, SOOT, .75 * soot); smooth = smooth - .15 * soot
    tip = smoothstep(676, 688, z) * edge_wear(ctx, .015, .05, 183); alb = mix(alb, STEEL * .6, tip); smooth = mix(smooth, .5, tip)
    bands = np.abs(np.sin(z * .9)) * smoothstep(624, 634, z) * smoothstep(652, 644, z) * .15; alb = mix(alb, np.array([.09, .07, .12], F32), bands)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_steel(ctx):
    a, s, h = bright_metal(ctx, STEEL, 191, .56); return dict(albedo=a, smooth=s, height=h)


def paint_steel_in(ctx):
    a, s, h = bright_metal(ctx, STEEL * .6, 192, .45, fouling=.8); return dict(albedo=a, smooth=s, height=h)


def paint_pinsteel(ctx):
    a, s, h = bright_metal(ctx, NICKEL, 193, .72); return dict(albedo=a, smooth=s, height=h)


def paint_stud(ctx):
    a, s, h = bright_metal(ctx, CHROME, 194, .8)
    w = edge_wear(ctx, .015, .05, 195); a = mix(a, CHROME * 1.1, w); s = mix(s, .9, w)
    return dict(albedo=a, smooth=s, height=h)


def paint_carrier(ctx):
    a, s, h = bright_metal(ctx, NICKEL, 196, .64, fouling=.18); return dict(albedo=a, smooth=s, height=h)


def paint_carrier_dark(ctx):
    a, s, h = bright_metal(ctx, NICKEL * .35, 197, .4, fouling=.8); return dict(albedo=a, smooth=s, height=h)


def paint_lips(ctx):
    a, s, h = bright_metal(ctx, STEEL * .8, 198, .5); return dict(albedo=a, smooth=s, height=h)


def paint_brass(ctx):
    a, s, h = bright_metal(ctx, BRASS, 199, .74)
    return dict(albedo=a, smooth=s, height=h)


def paint_copper(ctx):
    a, s, h = bright_metal(ctx, COPPER, 200, .7); return dict(albedo=a, smooth=s, height=h)


def pink_part(ctx, seed, base_under=ANOD, grip_ribs=False):
    """Fluorescent pink enamel on a reload touch point, chipped and thumbed down to the black underneath."""
    alb, smooth, h = anodised(ctx, tone=base_under, seed=seed, wear=1.2)
    cov = np.ones(ctx.P.shape[:2], F32)
    alb, smooth, h, _ = enamel(alb, smooth, h, cov, PINK, ctx, seed=seed + 1, angle=np.radians(80), chip=.22, gloss=.6, thick=.04, wear_edges=1.1)
    return alb, smooth, h


def paint_pink(ctx):
    alb, smooth, h = pink_part(ctx, 211); return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_grip(ctx):
    P = ctx.P; y = P[..., 1]
    alb, smooth, h = polymer(ctx, POLY, 221, stipple=.0, gloss=.32)
    # stippled panel all round, below the top band, polished a little where the palm sits
    d, _, _ = cells(np.stack([P[..., 2] * 1.3 + P[..., 0] * .7, P[..., 1] * 1.3 - P[..., 0] * .6], -1), seed=222)
    zone = smoothstep(-30, -38, y) * smoothstep(-150, -143, y)
    bump = smoothstep(.6, .2, d) * zone; h = h + .12 * bump; alb = alb * (1 + .18 * bump - .1 * zone)[..., None]; smooth = smooth - .1 * zone + .1 * bump * smoothstep(-.2, .5, -ctx.N[..., 2])
    border = zone * (1 - smoothstep(-36, -40, y)) + zone * (1 - smoothstep(-149, -145, y)); h = h - .05 * border
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=h * .001)


def paint_polymer(ctx):
    P = ctx.P; alb, smooth, h = polymer(ctx, POLY_MAG, 231, stipple=.04, gloss=.34, wear=.8)
    # dry-brushed bone on the raised ribs of the lower half, the way a painter picks out relief
    y = P[..., 1]; rib = 0
    for yc in np.arange(-92, -190, -16.5): rib = np.maximum(rib, np.exp(-((y - yc) / 1.3) ** 2))
    crest = rib * smoothstep(.4, .7, np.abs(ctx.N[..., 0]))
    dry = crest * smoothstep(.5, .78, fbm(np.stack([P[..., 2] * .22, P[..., 1] * 1.4, P[..., 0] * .5], -1), 4, seed=232))
    dry = dry * smoothstep(.3, .6, value(np.stack([P[..., 2] * 1.6, P[..., 1] * 5.0, P[..., 0]], -1), 233))
    alb = mix(alb, BONE * .7, .7 * dry); smooth = mix(smooth, .4, dry)
    return dict(albedo=alb, smooth=smooth, height=h * .001)


def paint_follower(ctx):
    a, s, h = polymer(ctx, srgb('#3a3d36'), 241, gloss=.4, wear=.2); return dict(albedo=a, smooth=s, height=h * .001)


def paint_rubber(ctx):
    P = ctx.P; m = fbm(P * .1, 3, seed=251); rib = np.abs(frac(P[..., 1] / 3.4) - .5) * 2
    alb = RUBBER * (.85 + .3 * m)[..., None] * (1 - .25 * smoothstep(.3, .1, rib))[..., None]; h = -.12 * smoothstep(.35, .1, rib) * smoothstep(.6, .9, np.abs(ctx.N[..., 2]))
    g = crevice(ctx); alb = mix(alb, GRIME, .4 * g)
    return dict(albedo=alb.astype(F32), smooth=np.full(m.shape, .18, F32), height=h * .001)


def paint_stock(ctx):
    P = ctx.P; y, z = P[..., 1], P[..., 2]
    alb, smooth, h = polymer(ctx, POLY, 261, gloss=.3, wear=.4)
    face = np.ones(z.shape, F32)
    # bone-white coat over the whole stock, rubbed back to black on its edges
    age = np.clip(.55 * smoothstep(-250, -370, z) * smoothstep(20, -90, y) + .35 * smoothstep(.45, .8, fbm(P * .03, 3, seed=266)), 0, 1)
    shade = 1 - .22 * age
    alb, smooth, h, bone = brushed(alb, smooth, h, np.full(z.shape, -20.0, F32), z, y, BONE * shade[..., None], ctx, 262, width=3.2, dry=.3,
                                   chip=.4, gloss=.5, thick=.05, wear_edges=1.4, age=YELLOW)
    # black enamel flames over the bone, with a pink pinstripe
    zz, yy = hand(z, y, 17, .5, .07); fsd = flames_sd(zz, yy)
    alb, smooth, h, _ = brushed(alb, smooth, h, fsd, z, y, ENAMEL_BLACK, ctx, 263, width=2.4, dry=0.0, chip=.2, gloss=.6, thick=.04, dirt=GRIME)
    stripe = aa(np.abs(fsd + .2) - .55, ctx, .8) * (.75 + .25 * smoothstep(.3, .6, fbm(P * .5, 3, seed=264))) * smoothstep(.45, .7, np.abs(ctx.N[..., 0]))
    alb, smooth, h, _ = enamel(alb, smooth, h, stripe, PINK, ctx, seed=265, angle=0.0, chip=.2, gloss=.62, thick=.02, wear_edges=1.2)
    return dict(albedo=alb, smooth=np.clip(smooth, .05, .95), height=h * .001)


PAINTERS = dict(anod=paint_anod, anod_in=paint_anod_in, cavity=paint_cavity, rail=paint_rail, tube=paint_tube, control=paint_control,
                steel_dark=paint_steel_dark, barrel=paint_barrel, muzzle=paint_muzzle, steel=paint_steel, steel_in=paint_steel_in,
                pinsteel=paint_pinsteel, stud=paint_stud, carrier=paint_carrier, carrier_dark=paint_carrier_dark, lips=paint_lips,
                brass=paint_brass, copper=paint_copper, pink=paint_pink, grip=paint_grip, polymer=paint_polymer, follower=paint_follower,
                rubber=paint_rubber, stock=paint_stock)


def paint(ctx):
    # convexity is noisy texel to texel; a light blur turns edge wear into lines instead of salt
    from scipy.ndimage import gaussian_filter
    ctx.cvx = gaussian_filter(ctx.cvx.astype(F32), 1.3 * ctx.ss, mode='nearest')
    r = PAINTERS[ctx.chart.material](ctx); r['metallic'] = metallic(ctx.chart)
    r['albedo'] = np.clip(np.asarray(r['albedo'], F32), 0, 1); return r


AO_GROUPS = [(lambda c, g=g: c.group == g, lambda c, g=g: c.group == g) for g in M.GROUPS]
