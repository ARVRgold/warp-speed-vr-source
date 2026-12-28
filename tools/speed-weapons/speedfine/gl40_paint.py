"""CALLIOPE paint: a fairground steam organ that throws grenades (original work, no lettering, numerals or logos).

Black hammered boiler iron with a gilt flourish and red-and-gold coach lines; bright worn brass with verdigris in the seams; the
eight whistles heat-tinted at their mouths; oxblood fairground lacquer on the stock with a singing mouth whose teeth are organ pipes,
in a rope of gold among carved scrolls; a horn of red and cream petals with gilt edges; a quilted oxblood leather hand rest."""
import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, mix, smoothstep as ss, srgb, value
from . import gl40_art as A
from . import gl40_datums as D
from . import gl40_model as M
from . import pump12_paint as PB

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)
IRON, IRON_L, IRON_EDGE, SOOT = srgb('#17181b'), srgb('#2b2d32'), srgb('#6d7078'), srgb('#060607')
LAC, LAC_D, LAC_L, PRIMER, WOOD = srgb('#7d1213'), srgb('#4a090c'), srgb('#a02220'), srgb('#2a1712'), srgb('#6b4526')
CREAM, CREAM_D = srgb('#e6d6ac'), srgb('#b89d6a')
GILT, GILT_L, GILT_D = srgb('#c98f2c'), srgb('#f3cf74'), srgb('#6b4313')
LEATHER, LEATHER_D, LEATHER_L = srgb('#3a1210'), srgb('#190706'), srgb('#6a2a20')
EBONY, EBONY_L = srgb('#15100f'), srgb('#3a2c26')
STRAW, HEATV, HEATB = srgb('#d8a03c'), srgb('#7a3a6a'), srgb('#2f5a86')
BY = D.BORE_Y


def metallic(chart):
    m = chart.material
    if m in ('brass', 'pipe', 'rivet', 'hornin', 'round', 'scroll'): return .8
    if m == 'steel': return .65
    if m in ('iron', 'bore'): return .35
    return 0.


def _edge(ctx, a=.015, b=.05, s=1.0): return ss(a, b, gaussian_filter(ctx.cvx, s * ctx.ss))


def _cav(ctx): return 1 - ss(.45, .92, ctx.ao)


def bright_brass(ctx, seed, wear=.16):
    """The Pallbearer brass, kept brighter: fairground men polish what the crowd can see."""
    a, g, d = PB.brass(ctx, seed, wear); P = ctx.P; sw = value(P * (1.4, 1.4, .2), seed + 9)
    a = a * (1.08 + .14 * (sw - .5))[..., None]; return a, g + .06, d


def lacquer(ctx, seed, base=LAC, dark=LAC_D, light=LAC_L, wear=1.0):
    P = ctx.P; big = fbm(P * .02, 3, seed=seed); cv = _edge(ctx, .02, .07, 1.4); cav = _cav(ctx)
    a = mix(base, dark, .5 * ss(.4, .75, big)); a = mix(a, light, .25 * ss(.55, .8, fbm(P * .05, 2, seed=seed + 1)))
    scr = ss(.80, .84, value(np.stack([P[..., 2] * .07, P[..., 1] * .8, P[..., 0] * .8], -1), seed + 2)) * ss(.5, .68, fbm(P * .03, 2, seed=seed + 3))
    chip = cv * ss(.42, .60, fbm(P * .11, 3, seed=seed + 4) + .1) * wear
    a = mix(a, light, .5 * scr); a = mix(a, PRIMER, ss(.25, .5, chip)); a = mix(a, WOOD, ss(.6, .8, chip)); a = mix(a, dark * .4, .55 * cav)
    return a, .74 - .16 * scr - .4 * ss(.25, .5, chip) - .15 * cav, -.02 * scr - .12 * ss(.25, .5, chip), ss(.25, .5, chip)


def decal(ctx, a, gloss, depth, art, u, v, on, chip, seed, gild=True):
    """Lay an illustration on a finish: sign-painter's enamel, slightly raised, worn off where the ground is chipped, dirt in its edges."""
    C, cov, rel = art.sample(u, v); P = ctx.P
    rubbed = ss(.62, .74, fbm(P * .09, 4, seed=seed)) * ss(.45, .7, fbm(P * .018, 2, seed=seed + 1))
    k = cov * on * (1 - .85 * chip) * (1 - .55 * rubbed); shade = .9 + .2 * fbm(P * .25, 2, seed=seed + 2)
    a = mix(a, C * shade[..., None], k); return a, gloss + .05 * k - .06 * rubbed * cov * on, depth + (rel + .06) * k


def stock_line(z, y):
    """Distance inside the stock's side outline (mm)."""
    zz = np.clip(z, M.STOCK[-1, 0], M.STOCK[0, 0]); return np.minimum(np.minimum(M._st[0](zz) - y, y - M._st[1](zz)), z - M.STOCK[-1, 0] + 1.0)


def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name; P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); N = ctx.N
    depth = np.zeros_like(x); cav = _cav(ctx)
    if m in ('iron', 'bore'):
        ham = fbm(P * .22, 2, seed=11); mot = fbm(P * .035, 3, seed=12); ed = _edge(ctx)
        a = mix(IRON, IRON_L, .55 * ss(.35, .75, mot)); a = a * (.85 + .3 * ham)[..., None]
        a = mix(a, SOOT, .6 * cav); a = mix(a, IRON_EDGE, .6 * ed); gloss = .42 + .12 * ham + .15 * ed - .2 * cav; depth = .10 * (ham - .5)
        a = mix(a, srgb('#54301c'), .5 * cav * ss(.5, .7, fbm(P * .12, 3, seed=13)))
        if nm.startswith('boiler'):
            v = np.arctan2(y - BY, np.abs(x)) * M.BOIL_R
            for z0, w, col in ((-42.6, .75, GILT), (-40.6, .4, LAC_L), (-3.4, .75, GILT), (-5.4, .4, LAC_L), (27.0, .75, GILT), (29.0, .4, LAC_L), (81.0, .75, GILT), (79.0, .4, LAC_L)):
                k = (1 - ss(w, w + .35, np.abs(z - z0))) * (1 - .7 * ss(.55, .7, fbm(P * .1, 3, seed=14))); a = mix(a, col, k); gloss = gloss + .1 * k
            a, gloss, depth = decal(ctx, a, gloss, depth, A.boiler_art(), z, v, 1.0, 0.0, 15)
            hot = ss(70.0, 104.0, z) * .5; a = mix(a, srgb('#3a2417'), .5 * hot * mot)
        elif nm.startswith(('tube', 'chamber')):
            hot = np.exp(-((z - 208.0) / 26.0) ** 2) + np.exp(-((z - 470.0) / 18.0) ** 2); a = mix(a, srgb('#33221c'), .55 * hot * (.6 + .8 * (mot - .5)))
        if m == 'bore': a = a * .5; gloss = gloss * .7
    elif m == 'dark': a = np.broadcast_to(SOOT, P.shape) * (.6 + .5 * value(P * .3, 21))[..., None]; gloss = np.full_like(x, .15)
    elif m == 'rivet':
        a, gloss, depth = bright_brass(ctx, 31, .3); a = mix(a, PB.BRASS_DEEP, .4 * ss(.45, .7, fbm(P * .3, 2, seed=32)))
    elif m == 'steel':
        brush = value(P * (1.4, 1.4, .06), 41); mot = fbm(P * .05, 3, seed=42); ed = _edge(ctx)
        a = mix(srgb('#3d434d'), srgb('#23272f'), ss(.3, .75, mot)) * (.88 + .24 * brush)[..., None]; a = mix(a, SOOT, .55 * cav); a = mix(a, srgb('#a9adb4'), .65 * ed)
        gloss = .5 + .1 * brush + .15 * ed - .2 * cav; depth = .006 * (brush - .5)
        a = mix(a, srgb('#5a3420'), .5 * cav * ss(.5, .7, fbm(P * .14, 3, seed=43)))
        if nm.startswith(('frame.', 'fork.r', 'fork.l')) and not nm.startswith('fork.floor'):
            on = ss(.85, .95, np.abs(N[..., 0])); lo = np.where(z < 88, -8.0, -22.0); hi = 2.0
            k = (1 - ss(.35, .7, np.abs(y - (lo + 2.6)))) * on * ((z < 80) | (z > 104)); a = mix(a, GILT, .85 * k); gloss = gloss + .1 * k
    elif m in ('brass', 'hornin'):
        a, gloss, depth = bright_brass(ctx, 51, .2 if nm.startswith(('dome', 'butt', 'guard', 'comb')) else .12)
        if nm.startswith('butt'):
            on = ss(.8, .95, -N[..., 2]); q = np.hypot(x / 15.0, (y + 2.5) / 56.0); k = (1 - ss(.012, .03, np.abs(q - .82))) * on; depth = depth - .35 * k; a = mix(a, PB.BRASS_DEEP, .8 * k)
        if nm.startswith('horn.in'):
            th = np.arctan2(x, y - BY); deep = 1 - ss(545.0, 615.0, z); a = mix(a, SOOT, .75 * deep ** 1.5); gloss = gloss - .15 * deep
            rib = np.abs(np.sin(4 * th)); a = mix(a, PB.BRASS_DEEP, .45 * (1 - ss(.0, .22, np.abs(np.cos(4 * th))))); depth = depth + .1 * rib
            k = ss(.4, .7, fbm(np.stack([th * 3.0, z * .03, 0 * z], -1), 3, seed=52)) * ss(560.0, 618.0, z); a = mix(a, srgb('#1b1210'), .45 * k)      # powder streaks
    elif m == 'pipe':
        a, gloss, depth = bright_brass(ctx, 61, .28); zt = M.PIPE_Z; q = z - zt
        h1 = np.exp(-((q - 4.0) / 4.5) ** 2); h2 = np.exp(-((q - 11.0) / 4.0) ** 2); h3 = np.exp(-((q - 18.0) / 6.0) ** 2); j = .75 + .5 * fbm(P * .15, 2, seed=62)
        a = mix(a, HEATB, .55 * np.clip(h1 * j, 0, 1)); a = mix(a, HEATV, .5 * np.clip(h2 * j, 0, 1)); a = mix(a, STRAW, .4 * np.clip(h3 * j, 0, 1))
    elif m == 'scroll':
        a, gloss, depth = bright_brass(ctx, 71, .15); v = M.VOLUTE; r = np.hypot(z - v['z'], y - v['y']); th = np.arctan2(y - v['y'], z - v['z'])
        on = ss(.8, .95, np.abs(N[..., 0])) * ss(6.0, 6.8, r) * (1 - ss(v['r'] - 3.4, v['r'] - 2.6, r)); s = np.mod(r / 4.1 - th / (2 * np.pi), 1.0); k = (1 - ss(.16, .28, np.abs(s - .5))) * on
        a = mix(a, LAC_D, .9 * k); gloss = gloss - .1 * k; depth = depth - .5 * k + .15 * on * (1 - k)
        rim = 1 - ss(.55, .8, np.abs(N[..., 0])); a2, g2, d2, _ = lacquer(ctx, 72); a = mix(a, a2, rim * ss(v['r'] - 1.6, v['r'] - .6, r)); gloss = mix(gloss, g2, rim)
    elif m == 'gauge':
        gy, gz = 38.0, 52.0; u, w = z - gz, y - gy; r = np.hypot(u, w); th = np.degrees(np.arctan2(w, u)); a = mix(CREAM, CREAM_D, .6 * ss(8.0, 13.5, r) + .3 * ss(.5, .8, fbm(P * .2, 2, seed=81))); gloss = np.full_like(x, .82)
        sweep = np.mod(th + 45.0, 360.0); inside = sweep < 270.0
        arc = lambda step, off: np.abs(np.mod(sweep + off, step) - off) * np.pi / 180 * r  # noqa: E731
        lim = lambda lo, hi: ss(lo - .15, lo + .15, r) * (1 - ss(hi - .15, hi + .15, r)) * inside  # noqa: E731
        red = lim(9.4, 11.5) * (1 - ss(61.0, 63.0, sweep)); tick = np.maximum((1 - ss(.28, .52, arc(22.5, 11.25))) * lim(9.3, 11.8), (1 - ss(.55, .8, arc(90.0, 45.0))) * lim(8.0, 11.8))
        a = mix(a, srgb('#b3161a'), red); a = mix(a, SOOT, tick)
        na = np.radians(-5.0); al = u * np.cos(na) + w * np.sin(na); ac = -u * np.sin(na) + w * np.cos(na); hw = np.interp(al, [-4, 0, 10.4], [1.2, 1.1, .3]); ndl = ss(-4.2, -3.8, al) * (1 - ss(10.2, 10.6, al)) * (1 - ss(-.12, .14, np.abs(ac) - hw))
        a = mix(a, srgb('#111012'), ndl); hub = 1 - ss(1.8, 2.1, r); a = mix(a, GILT, hub); depth = .15 * ndl + .3 * hub
        a = mix(a, srgb('#5b4a30'), .5 * cav)
    elif m == 'redpaint':
        a, gloss, depth, _ = lacquer(ctx, 91, base=srgb('#8f1615'), wear=1.2)
    elif m == 'lacquer':
        a, gloss, depth, chip = lacquer(ctx, 101); flank = ss(.55, .82, np.abs(N[..., 0])); e = stock_line(z, y)
        grain = value(P * (1.2, .35, .03), 102); depth = depth + .02 * (grain - .5)
        front = ss(-84.0, -96.0, z)                                         # coach lines stop short of the boiler
        for off, w, col in ((5.2, .95, GILT), (7.6, .42, CREAM)):
            k = (1 - ss(w, w + .35, np.abs(e - off))) * flank * front * (1 - .8 * chip) * (1 - .6 * ss(.6, .75, fbm(P * .1, 3, seed=103))); a = mix(a, col, k); depth = depth + .05 * k
        inlay = ss(9.0, 9.6, e)
        a, gloss, depth = decal(ctx, a, gloss, depth, A.stock_art(), z, y, flank * np.maximum(inlay, ss(-200, -196, z) * 0 + inlay), chip, 104)
    elif m == 'griplacq':
        a = mix(EBONY, EBONY_L, .35 * ss(.4, .7, fbm(P * (.06, .02, .06), 3, seed=111))); ed = _edge(ctx, .02, .08); gloss = .5 + 0 * x
        lat = np.where(np.abs(N[..., 0]) > .5, z + .31 * y, x); u1 = (lat + y) / 3.0; u2 = (lat - y) / 3.0; d1 = np.abs(np.mod(u1, 1) - .5); d2 = np.abs(np.mod(u2, 1) - .5)
        panel = ss(-14.0, -18.0, y) * (1 - ss(-112.0, -108.0, -(-y)) * 0) * ss(-122.0, -118.0, y); pyr = np.clip(1 - 2 * np.maximum(d1, d2), 0, 1); groove = np.maximum(ss(.38, .47, d1), ss(.38, .47, d2)) * panel
        a = mix(a, SOOT, .75 * groove); a = mix(a, EBONY_L * 1.4, .35 * ss(.4, .8, pyr) * panel * ss(.35, .65, fbm(P * .04, 2, seed=112))); depth = depth + .35 * pyr * panel; gloss = gloss - .15 * groove
        for yy in (-15.5, -120.5): k = 1 - ss(.7, 1.05, np.abs(y - yy)); a = mix(a, GILT, .85 * k); depth = depth + .1 * k
        a = mix(a, EBONY_L * 1.6, .4 * ed)
    elif m == 'petal':
        k = np.clip((z - M.HORN_Z[0]) / (M.HORN_Z[1] - M.HORN_Z[0]), 0, 1); th = np.arctan2(x, y - BY); q = th * 8 / (2 * np.pi); idx = np.round(q); s = (q - idx) * 2; even = np.mod(idx, 2) < .5
        a, gloss, depth, chip = lacquer(ctx, 121, wear=.8); cr = mix(CREAM, CREAM_D, .5 * ss(.4, .75, fbm(P * .05, 3, seed=122))); cr = mix(cr, srgb('#4a3018'), .5 * cav)
        a = np.where(even[..., None], a, mix(cr, PRIMER, chip)); R = M.horn_base(z)[0]; mm = np.pi / 8 * R                      # half a petal's width in mm
        edge = (1 - np.abs(s)) * mm; k1 = 1 - ss(1.5, 1.9, edge); a = mix(a, SOOT, 1 - ss(2.0, 2.5, edge)); a = mix(a, GILT, k1); a = mix(a, GILT_L, .7 * (1 - ss(.4, .9, np.abs(edge - .9))))
        # a flame licks up every petal from the throat, in the other color, gilt-edged
        zz = z + 7.5 * k ** 3 * (1 - M.horn_petal(th)); f = np.clip((zz - 486.0) / 118.0, 0, 1); hw = (.62 * np.clip(np.sin(np.pi * np.clip(f, 0, 1) ** .8), 0, 1) ** .8 * (1 - .15 * f)) * mm + 0.01; off = np.abs(s) * mm - hw; live = (zz > 486.0) & (zz < 604.0)
        fl = (1 - ss(-.2, .2, off)) * live; ol = (1 - ss(.0, .4, np.abs(off + .1) - .75)) * live; inner = (1 - ss(-.2, .2, np.abs(s) * mm - .42 * hw)) * live * ss(498, 506, zz) * (1 - ss(584, 590, zz))
        a = mix(a, np.where(even[..., None], cr, LAC), fl); a = mix(a, np.where(even[..., None], LAC, GILT), inner); a = mix(a, SOOT, .9 * (1 - ss(1.1, 1.5, np.abs(off + .1))) * live); a = mix(a, GILT, ol); a = mix(a, GILT_L, .5 * ol * ss(.4, .8, fbm(P * .2, 2, seed=123)))
        a = mix(a, PRIMER, .9 * chip); depth = depth + .12 * ol + .15 * k1; gloss = gloss + .04 - .3 * chip
        soot = ss(600.0, 622.0, z) * ss(.45, .7, fbm(P * .12, 3, seed=124)); a = mix(a, SOOT, .55 * soot); gloss = gloss - .2 * soot
    elif m == 'leather':
        th = np.arctan2(x, y - BY); u = th / (2 * np.pi) * 12; w = (z - 362.0) / 14.2; p, r = u + w, u - w; d1 = np.abs(np.mod(p, 1) - .5); d2 = np.abs(np.mod(r, 1) - .5)   # d = .5 on a seam
        puff = np.clip((.5 - d1) * (.5 - d2) * 4, 0, 1) ** .5; seam = np.maximum(ss(.455, .49, d1), ss(.455, .49, d2)); stitch = np.maximum(ss(.415, .43, d1) * (1 - ss(.445, .455, d1)) * (np.mod(r * 7, 1) < .6), ss(.415, .43, d2) * (1 - ss(.445, .455, d2)) * (np.mod(p * 7, 1) < .6))
        gr = value(P * 1.8, 131); mot = fbm(P * .06, 3, seed=132); a = mix(LEATHER, LEATHER_D, .5 * ss(.35, .7, mot)); a = mix(a, LEATHER_L, .55 * ss(.45, .95, puff) * ss(.3, .6, mot)); a = a * (.88 + .24 * gr)[..., None]
        a = mix(a, LEATHER_D * .5, .85 * seam); a = mix(a, CREAM_D, .75 * stitch); depth = .9 * puff + .05 * gr - .2 * seam + .1 * stitch; gloss = .42 + .2 * puff * ss(.3, .7, mot) - .15 * seam
        cu, cw = np.mod(p + .5, 1) - .5, np.mod(r + .5, 1) - .5; du = np.abs(cu + cw) / 2 * (2 * np.pi * 27 / 12); dw = np.abs(cu - cw) / 2 * 14.2; stud = 1 - ss(1.6, 2.0, np.hypot(du, dw))   # brass buttons at the seam crossings
        a = mix(a, mix(GILT, GILT_L, 1 - ss(.3, 1.2, np.hypot(du, dw))), stud); depth = depth + .6 * stud; gloss = gloss + .2 * stud; a = mix(a, SOOT, .5 * cav)
    elif m == 'bead': a = mix(CREAM, srgb('#ffffff'), .4) * np.ones_like(P); gloss = np.full_like(x, .7)
    elif m == 'round':
        a, gloss, depth = bright_brass(ctx, 141, .3); r = np.hypot(x, y - BY); nose = ss(180.4, 180.9, z)
        a2, g2, d2, _ = lacquer(ctx, 142, base=srgb('#8f1615'), wear=.7); band = (1 - ss(1.2, 1.5, np.abs(z - 188.5))); a2 = mix(a2, CREAM, band); tip = ss(200.2, 200.8, z); a2 = mix(a2, GILT, tip)
        a = mix(a, a2, nose); gloss = mix(gloss, g2, nose); pr = (1 - ss(3.0, 3.4, r)) * ss(.8, .95, -N[..., 2]); a = mix(a, srgb('#8a3a1c'), .7 * pr)
        th = np.arctan2(x, y - BY); ank = np.exp(-((z - 170.0) / 9.0) ** 2) * (.6 + .8 * fbm(P * .1, 2, seed=143)); a = mix(a, HEATV, .25 * np.clip(ank, 0, 1) * (1 - nose))
    else: raise ValueError('no paint for %s (%s)' % (m, nm))
    return dict(albedo=np.clip(a, 0, 1).astype(np.float32), smooth=np.clip(gloss, .05, .95).astype(np.float32), height=(depth * .001).astype(np.float32))
