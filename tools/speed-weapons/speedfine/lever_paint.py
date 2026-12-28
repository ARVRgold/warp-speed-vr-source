"""HANGMAN paint: a lever rifle built from a gallows (original work, no lettering, digits, logos or tally marks; the rope is only ever
a lashing, a grip or a cut end).

The frame stock and fore-end are weathered gallows timber: silver-gray raised grain over warm brown, long black checks, blue-black
iron stain under the forged straps, rope-worn grooves over the beam. The receiver is old brass with a bright plate each side, engraved
and filled in black: a headsman's hood on oxblood enamel in a ring of rope, with a crow on the rope at either hand. Barrel, tube,
lever and straps are black forged iron worn to steel. Hemp rope (with one red rogue's yarn) lashes the joints and wraps the lever; its
ends are whipped in oxblood twine. The execution bell hangs in the frame, cracked."""
import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, mix, ridged, smoothstep as ss, srgb, value
from . import lever_art as A
from . import lever_model as M
from . import lever_datums as D
from . import pump12_paint as PB

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)
SILVER, GRAY, WARM, WOOD_D, CHECK, HAND = (srgb(c) for c in ('#a89f90', '#6f675b', '#5e4229', '#2b211a', '#0b0806', '#77583a'))
STAIN = srgb('#15161b')
IRON, IRON_L, IRON_EDGE, SOOT, RUST = (srgb(c) for c in ('#1b1c1f', '#33353a', '#8b8f96', '#070708', '#6a3a1e'))
HEMP, HEMP_L, HEMP_D, GREASE = (srgb(c) for c in ('#b08f5c', '#dcc494', '#4d3a20', '#3a2c1b'))
OX, OX_L, OX_D = (srgb(c) for c in ('#7d1513', '#a83227', '#33070a'))


def metallic(chart):
    m = chart.material
    if m in ('bronze', 'crown', 'bell', 'bellin'): return .75
    if m in ('iron', 'barrel', 'tube', 'lever', 'dark'): return .35
    if m in ('steel', 'bolt', 'hammer'): return .6
    return 0.


def _edge(ctx, a=.015, b=.05, s=1.0): return ss(a, b, gaussian_filter(ctx.cvx, s * ctx.ss))


def _cav(ctx): return 1 - ss(.45, .92, ctx.ao)


def _f3(a, b, c): return np.stack(np.broadcast_arrays(a, b, c), -1).astype(np.float32)


# ================================================================================================ gallows timber
def timber(ctx, seed=201):
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); cav = _cav(ctx); ed = _edge(ctx, .02, .09, 1.4)
    # g runs along the timber's own grain, h across its flank
    if nm.startswith('post'): g, h, off = y, z, 31.0
    elif nm.startswith('brace'): d, up = M.brace_dir(); g, h, off = z * d[0] + y * d[1], z * up[0] + y * up[1], 67.0
    else: g, h, off = z, y, 0.0 if nm.startswith('beam') else 113.0
    big = fbm(P * .018, 3, seed=seed); wob = 5.0 * (fbm(_f3(g * .008, h * .03 + off, x * .03), 3, seed=seed + 1) - .5)
    rr = np.hypot(h + 46.0 + wob + off * .1, x * 1.0 + 30.0 + .6 * wob); ring = np.mod(rr / 6.4 + 2.6 * fbm(_f3(g * .0035, h * .022, x * .022 + off), 3, seed=seed + 2) + .35 * fbm(_f3(g * .015, h * .25, x * .25 + off), 2, seed=seed + 5), 1.0)
    late = ss(.25, .85, ring) * (1 - ss(.88, 1.0, ring)) * (.35 + .65 * fbm(_f3(g * .012, h * .06, x * .06 + off), 2, seed=seed + 6))                                      # latewood stands proud and goes silver
    fib = value(_f3(g * .045, h * 1.7 + off, x * 1.7), seed + 3); fib2 = fbm(_f3(g * .02, h * .7 + off, x * .7), 3, seed=seed + 4)
    sun = np.clip(.52 + .38 * N[..., 1] + .9 * (big - .5), 0, 1)                                 # bleached from above, warm below
    a = mix(WARM, GRAY, .30 + .62 * sun); a = mix(a, WOOD_D, .55 * (1 - late) * ss(.25, .8, fib2 + .15)); a = mix(a, SILVER, (.22 + .50 * sun) * late * (.5 + .7 * fib) + .10 * sun * fib)
    a = a * (.80 + .40 * fib)[..., None]
    fine = value(_f3(g * .07, h * 4.2 + off, x * 4.2), seed + 7); a = a * (.90 + .2 * fine)[..., None]; depth = .10 * late + .10 * (fib - .5) + .05 * (fine - .5)
    cr = 1 - np.abs(2 * value(_f3(g * .0045 + off, h * .13, x * .13), seed + 8) - 1); gate = ss(.44, .66, fbm(_f3(g * .009 + off, h * .02, x * .02), 2, seed=seed + 9)); wid = .965 - .045 * gate
    chk = ss(wid, wid + .012, cr) * ss(.1, .4, gate); halo = ss(wid - .07, wid, cr) * ss(.1, .4, gate) * (1 - chk)
    a = mix(a, WOOD_D, .5 * halo); a = mix(a, CHECK, .95 * chk); depth = depth - .9 * chk - .15 * halo
    kerf = ss(.55, .95, np.sin(g * 1.45 + 1.2 * np.sin(h * .09 + off)) * .5 + .5) * ss(.52, .68, fbm(P * .022 + 5.0, 2, seed=seed + 10)) * ss(.6, .9, np.abs(N[..., 0])); depth = depth - .10 * kerf; a = mix(a, WOOD_D, .22 * kerf)
    gloss = .24 + .08 * late - .12 * chk
    # iron stain under the straps, bands and square bolts, weeping down the flank
    st = np.zeros_like(x); fl = ss(.4, .7, np.abs(N[..., 0]))
    if nm.startswith('fore'): st = np.maximum(np.exp(-(np.maximum(np.abs(z - 275.5) - 7.0, 0) / 4.0) ** 2), np.exp(-(np.maximum(403.0 - z, 0) / 5.0) ** 2)); st = np.maximum(st, np.exp(-(np.maximum(z - 150.0, 0) / 4.0) ** 2))
    else:
        for bz, by in M.STAINS:
            run = np.exp(-((z - bz) / 4.2) ** 2) * ss(by + 2, by - 4, y) * ss(by - 30, by - 8, y); st = np.maximum(st, fl * np.maximum(np.exp(-(np.maximum(np.hypot(z - bz, y - by) - 7.5, 0) / 3.6) ** 2), .75 * run))
        for lp in M.strap_outlines():
            st = np.maximum(st, .9 * fl * np.exp(-(np.maximum(_loop_dist(z, y, lp), 0) / 2.4) ** 2)) if nm.startswith(('beam', 'post', 'brace')) else st
    st = st * (.45 + .75 * fbm(P * .13, 3, seed=seed + 11)); a = mix(a, STAIN, np.clip(.85 * st, 0, .85)); a = mix(a, RUST, .28 * ss(.2, .5, st) * ss(.55, .75, fbm(P * .2, 2, seed=seed + 12)))
    # polished by hands at the wrist and the fore-end's belly; rounded, burnished arrises
    if nm.startswith('beam'): hand = ss(-50.0, -62.0, z) * ss(-122.0, -100.0, z)
    elif nm.startswith('fore'): hand = ss(312.0, 334.0, z) * ss(402.0, 384.0, z) * ss(.8, -.2, N[..., 1])
    else: hand = np.zeros_like(x)
    hand = hand * (.62 + .5 * big); a = mix(a, HAND * (.62 + .5 * fib)[..., None], .42 * hand * (1 - chk)); gloss = gloss + .26 * hand * (1 - chk); depth = depth * (1 - .6 * hand)
    a = mix(a, HAND * 1.15, .45 * ed * ss(.35, .65, fbm(P * .05, 2, seed=seed + 13)) * (1 - chk)); gloss = gloss + .08 * ed
    if nm.startswith('beam'):                                                                # where bell ropes ran over the beam for years
        for z0, w in ((-187.0, 3.0), (-198.0, 2.4), (-227.0, 3.2)):
            q = (z - z0 + .10 * (y - 45.0)) / w; k = np.sqrt(np.clip(1 - q * q, 0, 1)) * ss(22.0, 40.0, y); depth = depth - 1.0 * k; a = mix(a, WARM * .8, .55 * ss(0, .5, k)); gloss = gloss + .22 * ss(0, .5, k); a = mix(a, WOOD_D, .5 * (1 - ss(.12, .34, np.abs(np.abs(q) - 1.0))) * ss(22.0, 40.0, y))
    a = mix(a, CHECK, .6 * cav); return a, gloss - .08 * cav, depth


def _loop_dist(u, v, lp):
    """Signed distance to a closed loop (negative inside)."""
    d = np.full(u.shape, 1e9, np.float32); ins = np.zeros(u.shape, bool); n = len(lp)
    if u.min() > lp[:, 0].max() + 12 or u.max() < lp[:, 0].min() - 12 or v.min() > lp[:, 1].max() + 12 or v.max() < lp[:, 1].min() - 12: return d
    for i in range(n):
        (a0, b0), (a1, b1) = lp[i], lp[(i + 1) % n]; ex, ey = a1 - a0, b1 - b0; t = np.clip(((u - a0) * ex + (v - b0) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(u - a0 - ex * t, v - b0 - ey * t)); c = (b0 > v) != (b1 > v); ins ^= c & (u < ex * (v - b0) / (ey if abs(ey) > 1e-9 else 1e-9) + a0)
    return np.where(ins, -d, d)


# ================================================================================================ metals
def iron(ctx, seed, rub=1.0, tone=1.0):
    """Black forged iron: hammer dapple, steel showing on the arrises, rust in the seams."""
    P = ctx.P; ed = _edge(ctx); cav = _cav(ctx); ham = fbm(P * .2, 2, seed=seed); mot = fbm(P * .035, 3, seed=seed + 1)
    a = mix(IRON, IRON_L, .6 * ss(.35, .75, mot)) * tone; a = a * (.82 + .36 * ham)[..., None]; a = mix(a, SOOT, .6 * cav)
    a = mix(a, RUST, .55 * cav * ss(.45, .65, fbm(P * .13, 3, seed=seed + 2)) + .22 * ss(.66, .8, fbm(P * .07, 3, seed=seed + 3)))
    a = mix(a, IRON_EDGE, np.clip(.62 * ed * rub * (.5 + .7 * mot), 0, 1)); return a, .40 + .14 * ham + .18 * ed - .2 * cav, .10 * (ham - .5)


def steel(ctx, seed, polish=0.0):
    P = ctx.P; ed = _edge(ctx); cav = _cav(ctx); brush = value(P * (1.4, 1.4, .06), seed); mot = fbm(P * .05, 3, seed=seed + 1)
    a = mix(srgb('#5a5e66'), srgb('#2b2e34'), ss(.3, .75, mot) * (1 - .6 * polish)) * (.88 + .24 * brush)[..., None]; a = mix(a, SOOT, .55 * cav); a = mix(a, srgb('#b9bdc4'), .6 * ed + .15 * polish)
    return a, .5 + .1 * brush + .15 * ed - .2 * cav, .006 * (brush - .5)


def old_brass(ctx, seed, wear):
    a, g, d = PB.brass(ctx, seed, wear); P = ctx.P; sw = value(P * (1.4, 1.4, .2), seed + 9); return a * (1.06 + .14 * (sw - .5))[..., None], g + .05, d


def plate_paint(ctx):
    """The bright engraved plate: black-filled graving, oxblood enamel, the unfilled cuts showing as a darker scratch."""
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); a, gloss, depth = old_brass(ctx, 11, .30); on = ss(.9, .97, np.abs(N[..., 0])) * (np.abs(x) > M.WALL_X[1] + 1.0)
    C, cov, rel = A.plate_art().sample(z, y); rub = ss(.66, .8, fbm(P * .11, 4, seed=15)) * ss(.5, .75, fbm(P * .02, 2, seed=16)); inr = 1 - ss(20.0, 20.8, np.hypot(z - A.C0[0], y - A.C0[1])); scr = ss(.86, .89, value(_f3(z * .12 + y * .42, y * 2.4 - z * .67, 0 * x), 18)) * ss(.45, .65, fbm(P * .04, 2, seed=19)); k = cov * on * (1 - (.55 * rub + .0 * scr) * (1 - inr)) * (1 - .28 * scr)
    red = ss(.02, .06, C[..., 0] - C[..., 1]) * (C[..., 0] < .5); a = mix(a, C * (.9 + .22 * fbm(P * .3, 2, seed=17))[..., None], k)
    gloss = mix(gloss, .62 + .16 * inr, .8 * k); depth = depth + (rel - .12 * (1 - inr)) * k + .05 * red * k
    return a, gloss, depth, k


def bell_paint(ctx, inside=False):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); a, gloss, depth = old_brass(ctx, 71, .22 if not inside else 0.0); v = M.BELL['top'] - y; t = np.arctan2(x, z - M.BELL['z']); cav = _cav(ctx)
    if inside: return a * .5, gloss * .6, depth
    for q, w in ((13.2, .5), (14.9, .32), (27.0, .32), (28.7, .6), (34.0, .4)): k = 1 - ss(w, w + .3, np.abs(v - q)); depth = depth + .35 * k; a = mix(a, PB.BRASS_BRIGHT, .4 * k); a = mix(a, PB.BRASS_DEEP, .5 * (1 - ss(.1, .4, np.abs(np.abs(v - q) - w - .35))))
    w = 30 * t / (2 * np.pi) + (v - 21.0) * .22; f = np.abs(np.mod(w, 1) - .5) * 2; bn = 1 - ss(2.1, 2.5, np.abs(v - 21.0)); st = np.sqrt(np.clip(1 - f * f, 0, 1)) * bn       # a cast rope round the waist
    depth = depth + .5 * st; a = mix(a, PB.BRASS_DEEP, .75 * bn * (1 - ss(.1, .5, st))); a = mix(a, PB.BRASS_BRIGHT, .3 * st)
    pat = ss(.5, .72, fbm(P * _s3(.16, .05, .16), 3, seed=73)) * ss(2, 30, v); a = mix(a, mix(PB.VERDI, PB.VERDI_PALE, value(P * .7, 74)), .55 * pat); gloss = gloss - .2 * pat
    j = np.interp(v, [12, 16, 20, 25, 30, 38.5], [.0, .10, -.05, .09, -.02, .06]); r = 12.0
    for s0 in (np.pi / 2 + .25, -np.pi / 2 + .25):                                           # the crack, seen from both sides
        dd = np.abs(np.angle(np.exp(1j * (t - s0 - j)))) * r; wd = np.interp(v, [12, 16, 38.5], [0, .16, .55]); k = (1 - ss(wd, wd + .22, dd)) * (v > 12); a = mix(a, SOOT, .95 * k); depth = depth - .8 * k; gloss = gloss - .3 * k
    return a, gloss, depth


def _s3(a, b, c): return np.array([a, b, c], np.float32)


# ================================================================================================ rope and twine
def rope(ctx, seed=301):
    """Three-strand hemp: S along, T round. One red rogue's yarn; darkened where hands and iron touch it."""
    c = ctx.chart; nm = c.name; P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); cav = _cav(ctx); Lt = c.grid[3][-1] * 1000 if c.grid else 0
    if Lt < 1:                                                                                # a cut end
        f = value(P * 1.6, seed); return mix(HEMP_D, HEMP_L, .35 + .5 * f), .16 + 0 * f, .2 * f
    s, v = ctx.S, ctx.T / Lt; lay = Lt * 1.02; q = 3 * (s / lay + v); f = np.mod(q, 1.0); idx = np.mod(np.floor(q), 3); rd = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    yarn = np.mod((f * 4.0 - s / lay * 2.2), 1.0); yr = np.sin(np.pi * yarn); hair = value(np.stack([s * .5, f * 9.0, idx * 7.0], -1), seed + 1); big = fbm(P * .05, 3, seed=seed + 2)
    a = mix(HEMP, HEMP_L, .55 * ss(.35, .75, big)); a = mix(a, HEMP_D, .85 * (1 - ss(.15, .62, rd))); a = a * (.74 + .26 * yr + .22 * hair)[..., None]
    red = (idx == 1) * (1 - ss(.30, .40, np.abs(np.mod(f * 4.0 - s / lay * 2.2 + .5, 4.0) - 2.0))); a = mix(a, OX_L * (.6 + .6 * yr)[..., None], .8 * red * ss(.3, .6, rd))
    fuzz = ss(.86, .95, value(np.stack([s * 1.1, v * 30.0, 0 * s], -1), seed + 3)); a = mix(a, HEMP_L * 1.08, .5 * fuzz)
    dirt = .35 * ss(.5, .75, fbm(P * .09, 3, seed=seed + 4))
    if nm.startswith('sally'): dirt = dirt + .55 * np.exp(-((z - D.CHARGING[2]) / 17.0) ** 2) * (.6 + .6 * big)
    a = mix(a, a * .35 + GREASE * .5, np.clip(dirt, 0, .85)); a = mix(a, SOOT, .55 * cav); return a, .14 + .06 * yr + .16 * np.clip(dirt, 0, 1), .85 * rd + .14 * yr + .05 * hair


def twine(ctx, seed=321):
    c = ctx.chart; s = ctx.S; Lt = c.grid[3][-1] * 1000; q = s / 1.35 + ctx.T / Lt; r = np.sin(np.pi * np.mod(q, 1.0)); tw = value(np.stack([s * 2.0, ctx.T * .9, 0 * s], -1), seed); P = ctx.P
    a = mix(OX_D, OX, .25 + .75 * r); a = mix(a, OX_L, .5 * r * ss(.4, .8, tw)); a = mix(a, SOOT, .5 * _cav(ctx)); return a, .34 + .14 * r, .3 * r + .05 * tw


def leather(ctx): a, g, d = twine(ctx); return a, g, d


# ================================================================================================ paint
def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); sd = sum(map(ord, nm.split('.')[0])) % 13
    if m == 'timber': a, gloss, depth = timber(ctx)
    elif m == 'rope': a, gloss, depth = rope(ctx)
    elif m == 'twine': a, gloss, depth = twine(ctx)
    elif m == 'bell': a, gloss, depth = bell_paint(ctx)
    elif m == 'bellin': a, gloss, depth = bell_paint(ctx, True)
    elif m == 'bronze' and nm.startswith('plate'): a, gloss, depth, _ = plate_paint(ctx)
    elif m == 'bronze':
        a, gloss, depth = old_brass(ctx, 21 + sd, .22)
        if nm.startswith('screw'):                                                           # a slot across each screw head
            q = [p for p in M.SCREWS if abs(p[0] - z.mean()) < 6 and abs(p[1] - y.mean()) < 6][0]; t = np.radians(q[2]); d = np.abs((z - q[0]) * np.sin(t) - (y - q[1]) * np.cos(t)); k = (1 - ss(.4, .6, d)) * ss(.8, .95, np.abs(N[..., 0])); a = mix(a, SOOT, .9 * k); depth = depth - .5 * k
        if nm.startswith('butt'):
            on = ss(.8, .95, -N[..., 2]); hw, hh = M.POST['hw'], 75.0; q = np.maximum(np.abs(x) / hw, np.abs(y + 30.5) / hh); k = (1 - ss(.012, .03, np.abs(q - .80))) * on; depth = depth - .3 * k; a = mix(a, PB.BRASS_DEEP, .8 * k)
    elif m == 'crown':
        a, gloss, depth = old_brass(ctx, 61, .22)
        for z0, w in ((600.8, .5), (606.4, .35)): k = 1 - ss(w, w + .3, np.abs(z - z0)); a = mix(a, PB.BRASS_DEEP, .75 * k); depth = depth - .3 * k
    elif m == 'steel' and nm.startswith(('wall', 'chamber', 'core')):                            # the receiver is brass too, left dull round the bright plate
        a, gloss, depth = old_brass(ctx, 31, .05); a = a * .80; gloss = gloss - .04
        if nm.startswith('core'): a = a * .4
    elif m == 'steel': a, gloss, depth = iron(ctx, 41 + sd, 1.0)
    elif m == 'iron': a, gloss, depth = iron(ctx, 51 + sd, 1.15)
    elif m == 'bolt':
        a, gloss, depth = steel(ctx, 81, .6); k = ss(.7, .95, N[..., 1]) * ss(.4, .7, fbm(_f3(x * .4, 0 * x, z * .02), 2, seed=83)); a = mix(a, srgb('#c4c7cc'), .35 * k); gloss = gloss + .1 * k
    elif m == 'hammer':
        a, gloss, depth = old_brass(ctx, 91, .35)
    elif m == 'lever':
        a, gloss, depth = iron(ctx, 101, 1.3); h = M.RING_HOLE; q = np.hypot((z - h['cz']) / (h['length'] / 2), (y - h['cy']) / (h['width'] / 2)); pol = (np.abs(N[..., 0]) < .6) * (q < 1.25) * ss(.35, .65, fbm(P * .06, 2, seed=102)); a = mix(a, IRON_EDGE, .5 * pol); gloss = gloss + .15 * pol
        on = ss(.9, .97, np.abs(N[..., 0])); ld = _loop_dist(z, y, M.LEVER_LOOP); k = (1 - ss(.35, .65, np.abs(ld + 5.2))) * on; a = mix(a, PB.BRASS_BRIGHT, .8 * k * (1 - .7 * ss(.55, .72, fbm(P * .1, 3, seed=103)))); depth = depth + .05 * k     # a brass line let into the iron
    elif m == 'barrel':
        a, gloss, depth = iron(ctx, 111, 1.0, .9); R = ss(.85, .95, np.maximum(np.abs(N[..., 0]), np.abs(N[..., 1]))) * 0
        for z0, w in ((566.0, .8), (569.4, .4), (606.0, .4), (609.4, .8), (163.0, .8), (166.4, .4)): k = 1 - ss(w, w + .3, np.abs(z - z0)); a = mix(a, PB.BRASS_BRIGHT * .95, .85 * k * (1 - .6 * ss(.55, .72, fbm(P * .12, 3, seed=112)))); depth = depth + .06 * k + R
        a = mix(a, SOOT, .5 * ss(618.0, 640.0, z) * ss(.3, .6, fbm(P * (.2, .2, .03), 3, seed=113)))
    elif m == 'tube': a, gloss, depth = iron(ctx, 121, 1.0)
    elif m == 'dark': a = np.broadcast_to(SOOT * .6, P.shape).copy(); gloss = np.full(P.shape[:-1], .15, np.float32); depth = 0.0 * x
    else: raise ValueError('no paint for %s (%s)' % (m, nm))
    for q, nmq in ((a, 'albedo'), (gloss, 'gloss'), (depth, 'depth')): assert np.isfinite(q).all(), ('non-finite', nmq, nm)
    return dict(albedo=np.clip(a, 0, 1).astype(np.float32), smooth=np.clip(gloss, .06, .9).astype(np.float32), height=(np.broadcast_to(np.asarray(depth, np.float32), P.shape[:-1]) * .001).astype(np.float32), metallic=metallic(c))
