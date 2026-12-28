"""NIGHTJAR paint: a poacher's crossbow with a bird for a bow (original work; the v0.3.0 repaint).

The wings, head and shoulders are a painted figurehead: umber flight feathers barred rust and buff, white flashes on the outer
primaries, black-arrowed buff-tipped coverts laid like shingles, a streaked crown, a pale moustache and throat, huge dark eyes ringed
in amber and a red gape open under the bolt. The stock is one tarred oar loom, blue-black, rubbed to silvered wood on the edges and
warm brown where the hands go; on each side a nightjar hawks moths across a full moon. Rails, latch, rowlock, stirrup and fittings
are old bronze, bright where rubbed, green only in the seams. The spyglass is brass and leather with tinted, opaque lenses.
No lettering, digits, logos, tally marks or barcode-like rows anywhere.
"""
import numpy as np
from scipy.ndimage import gaussian_filter

from fine.noise import fbm, mix, ridged, smoothstep as ss, srgb, value, warp, ramp
from . import gl40_paint as GP
from . import pump12_paint as PB
from . import xbow_art as A
from . import xbow_model as M
from . import xbow_datums as D

AO_GROUPS = tuple((lambda c, slot=slot: c.part == slot, lambda c, slot=slot: c.part == slot) for slot in M.SLOTS)

# tar and wood
TAR = srgb('#141110')
TAR_SHEEN = srgb('#1f1a16')
TAR_BROWN = srgb('#3a2c20')
WOOD_GREY = srgb('#8c867b')
WOOD_SILVER = srgb('#aaa497')
WOOD_DARK = srgb('#5c564c')
DUST = srgb('#7d7466')
GRIME = srgb('#2a241e')
# nightjar camouflage
CAM_GB = srgb('#6b5c4b')       # grey-brown
CAM_GREY = srgb('#837a6c')     # bark grey
CAM_BUFF = srgb('#b39a72')     # buff
CAM_RUST = srgb('#87482a')     # rust
CAM_BLACK = srgb('#1a1612')    # vermiculation
CAM_PALE = srgb('#d9d2bf')     # throat / wing-bar white
# limbs
ASH = srgb('#8c7350')
VARNISH = srgb('#5e3f1f')
VARNISH_DK = srgb('#4e3519')
BAND = srgb('#66332a')
BAND_FADE = srgb('#7a5246')
FLASH = srgb('#dcd8cb')
# metals
BRZ = srgb('#6e4f2c')
BRZ_DARK = srgb('#3e2d1b')
BRZ_BRIGHT = srgb('#a8804a')
PATINA = srgb('#4a5e45')
VERDI = srgb('#6aa48a')
VERDI_PALE = srgb('#9cc4ac')
BRASS = srgb('#5a4420')
BRASS_DARK = srgb('#3a2c16')
BRASS_BRIGHT = srgb('#c4a04a')
IRON = srgb('#2b2927')
RUST = srgb('#6e3a1c')
# soft goods
LEATHER = srgb('#3d2918')
LEATHER_DK = srgb('#24180f')
LEATHER_WORN = srgb('#6e4e32')
CORD = srgb('#1e1a16')
CORD_FRAY = srgb('#5e5140')
WHIP = srgb('#a69878')
HORN = srgb('#c9b78f')
HORN_DK = srgb('#5a4630')
GLASS = srgb('#0f1f21')
GLASS_EDGE = srgb('#24393a')
SKY = srgb('#9fb3b8')


def metallic(chart):
    m = chart.material
    if m == 'bronze': return .75
    if m == 'brass': return .6
    if m == 'iron': return .4
    if m == 'glass': return .1
    return 0.


def H(d): return (np.asarray(d, np.float32) * .001).astype(np.float32)


def _wear(ctx, k=1.3):
    cvx = gaussian_filter(ctx.cvx, k * ctx.ss); edge = ss(.02, .08, cvx); cav = 1 - ss(.5, .93, ctx.ao)
    return edge, cav


def _f3(*a):
    return np.stack(np.broadcast_arrays(*[np.asarray(v, np.float32) for v in a]), -1)


# ================================================================================================ the stock: tar, camouflage, emblem
def hand_zone(P, nm):
    """Where hands and cheek wear the stock: the whole grip, the thumb wrap above it, the cheek on the stock top."""
    x, y, z = np.moveaxis(P, -1, 0)
    if nm.startswith('grip'): return np.clip(.25 + .35 * ss(-100.0, -10.0, y), 0, 1)
    thumb = ss(-60.0, -35.0, z) * (1 - ss(35.0, 60.0, z)) * ss(20.0, 45.0, y)
    cheek = ss(-250.0, -215.0, z) * (1 - ss(-150.0, -120.0, z)) * ss(64.0, 70.0, y)
    butt = ss(-322.0, -312.0, -z) * 0.0
    return np.clip(.5 * thumb + .7 * cheek + butt, 0, 1)


NIGHT, NIGHT_L = srgb('#12141b'), srgb('#20242e'); BROWN_WORN = srgb('#5a3a22')
F_UMBER, F_DARK, F_RUST, F_BUFF, F_PALE, F_GREY = (srgb(h) for h in ('#33211a', '#130d0b', '#8f4622', '#c99658', '#efe3c6', '#6d5a49'))
GAPE, GAPE_D, GAPE_RIM = srgb('#9c2a26'), srgb('#3a0b0c'), srgb('#e0a184')


def tar_paint(ctx):
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); _, cav = _wear(ctx); seed = 101 + sum(map(ord, nm.split('.')[0])) % 13
    vertical = nm.startswith(('grip', 'butt')); run = y if vertical else z; across = z if vertical else y
    grain = .5 + .5 * np.sin((across * .7 + x * .6) + 6.0 * fbm(_f3(run * .01, x * .08, across * .02), 3, seed=seed)); t1 = fbm(_f3(run * .02, x * .1, across * .1), 3, seed=seed + 2)
    a = mix(NIGHT, NIGHT_L, .8 * ss(.35, .75, t1)); a = a * (.9 + .2 * grain)[..., None]; wood = mix(WOOD_GREY, WOOD_DARK, .55 * ss(.6, .95, grain) + .2)
    hz = hand_zone(P, nm); edge = ss(.02, .06, gaussian_filter(ctx.cvx, 1.3 * ctx.ss)); worn = np.clip(hz * (.5 + .9 * ss(.3, .7, fbm(P * .04, 3, seed=seed + 6))), 0, 1); chip = edge * ss(.45, .62, fbm(P * .09, 3, seed=seed + 7) + .06)
    a = mix(a, BROWN_WORN * (.7 + .5 * grain)[..., None], .85 * worn); gloss = .55 + .1 * t1 - .1 * worn; depth = .03 * (grain - .5)
    scr = ss(.80, .84, value(_f3(run * .06, across * .9, x * .9), seed + 8)) * ss(.5, .7, fbm(P * .03, 2, seed=seed + 9)); a = mix(a, NIGHT_L * 2.0, .5 * scr); depth = depth - .02 * scr
    if nm.startswith('loom'): a, gloss, depth = GP.decal(ctx, a, gloss, depth, A.stock_art(), z, y, ss(.35, .6, np.abs(N[..., 0])), chip, seed + 20)
    a = mix(a, wood, .8 * chip); gloss = gloss - .25 * chip; depth = depth - .08 * chip; a = mix(a, GRIME * .5, .5 * cav); return a, gloss - .1 * cav, depth


def peg_paint(ctx):
    P = ctx.P; edge, cav = _wear(ctx)
    r = np.hypot(P[..., 1] - np.round(P[..., 1]), P[..., 2]) * 0
    t = fbm(P * .4, 3, seed=131)
    a = mix(BROWN_WORN * .8, WOOD_DARK * .8, .6 * t); a = mix(a, TAR, .45 * ss(.55, .75, fbm(P * .2, 2, seed=132)))
    a = mix(a, GRIME, .5 * cav)
    return a, .3 + .1 * t + 0 * r, .03 * (t - .5)


# ================================================================================================ the bird
def scallops(u, v):
    """Overlapping small feathers: u along their growth (tips toward +u), v across, both in feather units. (0 root .. 1 tip, id noise)."""
    r = np.floor(v); fy = v - r - .5; q = u + .5 * np.mod(r, 2) + 1.7 * fy * fy; i = np.floor(q)
    return q - i, value(_f3(i * 7.3 + .5, r * 5.1 + .5, 0 * u + .5), 77)


def feather_paint(ctx):
    c = ctx.chart; tg = c.tags or {}; kind, i, sgn = tg.get('kind', 'flight'), tg.get('i', 0), tg.get('sgn', 1); P = ctx.P; _, cav = _wear(ctx); under = '.under' in c.name
    Ls, Lt = c.grid[2][-1] * 1000, c.grid[3][-1] * 1000; t = np.clip(ctx.S / Ls, 0, 1); v = np.clip(ctx.T / Lt * 2 - 1, -1, 1); av = np.abs(v); mm = t * Ls; seed = 900 + i * 3 + (0 if kind == 'flight' else 60 if kind == 'covert0' else 120)
    n1 = fbm(_f3(mm * .06, v * 1.2, 0 * t + seed), 3, seed=seed); n2 = value(_f3(mm * .5, v * 5.0, 0 * t + seed), seed + 1); barb = .5 + .5 * np.sin(2 * np.pi * (mm * .55 - av * Lt * .30))
    if kind == 'flight':
        a = mix(F_UMBER, F_DARK, .35 + .5 * ss(.55, 1.0, t)); pit = 15.5; ph = np.mod((Ls - mm) / pit + .42 * av + .25 * (n1 - .5), 1.0); lead = np.clip(i / 9.0, 0, 1)
        reach = mix(1.0, ss(.12, .35, av), lead) * (1 - ss(.86, .94, av)); bar = ss(.30, .37, ph) * (1 - ss(.63, .70, ph)) * reach * ss(.08, .16, t) * (1 - ss(.90, .93, t)); rim = ss(.20, .30, ph) * (1 - ss(.70, .80, ph)) * reach
        a = mix(a, F_DARK, .7 * rim); a = mix(a, mix(F_RUST, F_BUFF, np.clip(.25 + 1.1 * n1 * ss(.2, .8, av + .3 * n2), 0, 1)), .95 * bar)
        if i >= 10: w = ss(.50, .53, t + .05 * v) * (1 - ss(.71, .74, t - .05 * v)) * (1 - ss(.88, .95, av)); a = mix(a, F_DARK, ss(.46, .49, t) * (1 - ss(.75, .78, t))); a = mix(a, F_PALE, w)
        tip = ss(.93, .955, t) * (1 - ss(.985, 1.0, t)); a = mix(a, F_BUFF, .8 * tip * (i < 10))
    else:
        rusty = (i % 3 == 1) if kind != 'covert1' else (i % 2 == 0); base = F_RUST if rusty else F_GREY * .8; a = mix(base * np.ones_like(P), F_UMBER, .55 * (1 - ss(.1, .5, t)) + .25 * n1)
        edge_t = ss(.74, .80, t + .16 * av * av); a = mix(a, F_BUFF if i % 4 else F_PALE, .95 * edge_t * (1 - ss(.985, 1.0, np.maximum(t, av))))
        arrow = 1 - ss(-.05, .03, av - .62 * np.clip((.90 - t) / .5, 0, 1) * ss(.1, .4, t)); a = mix(a, F_DARK, .95 * arrow)
        verm = ss(.66, .74, value(_f3(mm * .9, v * 3.0, 0 * t + seed), seed + 2)); a = mix(a, F_DARK, .35 * verm * (1 - arrow))
    rach = 1 - ss(.035, .075, av); a = mix(a, F_BUFF * .8, .75 * rach * (1 - ss(.86, .95, t))); a = mix(a, F_DARK * .6, .75 * ss(.90, .99, av)); a = a * (.86 + .16 * barb + .12 * (n2 - .5))[..., None]
    if under: a = mix(a, F_GREY * 1.1, .35)
    a = mix(a, F_DARK * .4, .75 * cav); nick = ss(.80, .86, value(_f3(mm * .22, v * .6, 0 * t + seed), seed + 4)) * ss(.55, .9, av); a = mix(a, F_DARK * .5, .6 * nick)
    return a, .30 + .10 * barb - .1 * cav, .05 * (barb - .5) + .22 * rach - .15 * nick


def limb_paint(ctx):
    """The wing's leading edge: rows of small scale feathers lying outward, pale below, over the horn arm."""
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); _, cav = _wear(ctx); ax = np.abs(x); f, r = scallops(ax / 12.0, (y + 60.0 + .0 * z) / 6.4); low = ss(48.0, 34.0, y)
    a = mix(F_RUST * .8, F_UMBER, r); a = mix(a, F_GREY * 1.3, .55 * low * (1 - r)); a = mix(a, F_DARK, .85 * (1 - ss(.0, .30, f))); a = mix(a, mix(F_BUFF, F_PALE, low), .9 * ss(.72, .80, f) * (1 - ss(.93, .99, f))); a = mix(a, F_DARK, .8 * ss(.93, .99, f))
    a = a * (.9 + .2 * value(P * .9, 951))[..., None]; a = mix(a, F_DARK * .5, .6 * cav); return a, .32 + .06 * f, .30 * f * (1 - ss(.93, 1.0, f))


def plumage_paint(ctx):
    c = ctx.chart; jaw = c.name.startswith('jaw'); P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); _, cav = _wear(ctx); ax = np.abs(x); tab = M.JAW if jaw else M.HEAD; top = np.interp(z, tab[:, 0], tab[:, 2]); bot = np.interp(z, tab[:, 0], tab[:, 3])
    f, r = scallops(-z / 8.5 + 200, ctx.T / 7.0); a = mix(F_UMBER, F_RUST, .75 * r); a = mix(a, F_GREY, .5 * ss(.6, .9, value(P * .06, 961))); a = mix(a, F_DARK, .8 * (1 - ss(.0, .35, f))); a = mix(a, F_BUFF, .8 * ss(.70, .80, f) * (1 - ss(.92, .99, f)) * (.45 + .55 * r)); a = mix(a, F_DARK, .7 * ss(.93, .99, f))
    depth = .28 * f * (1 - ss(.93, 1.0, f)); gloss = .34 + 0 * z; n = value(P * .8, 962); up = ss(.55, .8, N[..., 1])
    if not jaw:
        for cx, w in ((0.0, 5.0), (17.0, 2.6), (30.0, 1.8)): k = (1 - ss(w - .8, w + .8, np.abs(ax - cx * np.clip((590 - z) / 75, .1, 1)) + 1.5 * (n - .5))) * up * (z < 575); a = mix(a, F_DARK, .85 * k)
        e = y - bot; stripe = ss(2.0, 3.0, e) * (1 - ss(7.0, 8.5, e + 1.5 * (n - .5))) * ss(500.0, 512.0, z) * (1 - ss(566.0, 574.0, z)) * ss(.0, .2, np.abs(N[..., 0]) + .4 * (N[..., 2] > .2)) * (N[..., 1] < .55); a = mix(a, F_PALE, .92 * stripe)
        mouth = ss(.45, .65, -N[..., 1]) * ss(502.0, 510.0, z); depth_in = ss(575.0, 515.0, z); bill = ss(576.0, 580.0, z + .15 * (y - 30))
    else:
        bib = (1 - ss(6.0, 8.0, np.abs(z - 524.0 - .012 * ax * ax + 3 * (n - .5)))) * ss(-.1, .15, -N[..., 1] + .2); a = mix(a, F_PALE, .92 * bib); mouth = ss(.45, .65, N[..., 1]) * ss(496.0, 503.0, z); depth_in = ss(560.0, 510.0, z); bill = ss(566.0, 569.0, z)
    crease = (1 - ss(.10, .24, np.abs(np.mod(ax / 7.0 * (1 + (575 - z) / 220), 1) - .5))) * mouth; a = mix(a, F_DARK, bill * (1 - mouth)); gloss = gloss + .3 * bill; depth = depth * (1 - np.maximum(bill, mouth)); a = mix(a, mix(GAPE, GAPE_D, depth_in) * (.85 + .3 * n)[..., None], mouth); a = mix(a, GAPE_D, .55 * crease); depth = depth - .25 * crease; gloss = mix(gloss, .72, mouth)
    rim = (1 - ss(1.2, 2.0, (y - bot) if not jaw else (top - y))) * ss(504.0, 512.0, z) * (1 - ss(562.0, 567.0, z)) * (1 - mouth); a = mix(a, GAPE_RIM, .85 * rim); gloss = gloss + .2 * rim
    return mix(a, F_DARK * .4, .7 * cav * (1 - .5 * mouth)), gloss, depth


def eye_paint(ctx):
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); sgn = np.sign(x.mean()); c = np.array(M.EYE_AT) * [sgn, 1, 1]; n = np.array(M.EYE_N) * [sgn, 1, 1]; n = n / np.linalg.norm(n); d = P - c; rad = d - (d @ n)[..., None] * n; r = np.linalg.norm(rad, axis=-1)
    if ctx.chart.name.startswith('eyering'): a = mix(F_UMBER, F_GREY, value(P * .5, 971)); k = (1 - ss(.7, 1.1, np.abs(r - 13.3))); a = mix(a, F_BUFF, .9 * k); a = mix(a, F_DARK, .9 * (1 - ss(11.6, 12.4, r))); return a, .4, .1 * (value(P * .9, 972) - .5)
    up = np.array([0, 1.0, 0]) - n * n[1]; up /= np.linalg.norm(up); si = np.cross(up, n); th = np.arctan2(rad @ up, rad @ si); fib = .5 + .5 * np.sin(th * 34 + 4 * value(P * .6, 973)); iris = mix(srgb('#d06a14'), srgb('#7a2c08'), .5 * fib + .3 * ss(9.0, 10.8, r))
    a = mix(srgb('#050405'), iris, ss(8.0, 8.6, r) * (1 - ss(10.7, 11.2, r))); g = np.hypot(rad @ up - 3.4, rad @ si + 2.2 * sgn); a = mix(a, srgb('#f4f1e6'), .95 * (1 - ss(1.4, 1.9, g))); g2 = np.hypot(rad @ up + 3.6, rad @ si - 2.0 * sgn); a = mix(a, srgb('#7f8f98'), .6 * (1 - ss(.7, 1.3, g2))); return a, .9, 0.0


# ================================================================================================ metals
BRONZE_TINT = np.array([.86, .74, .62], np.float32)


def bronze_paint(ctx):
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); hot = nm.startswith(('rail', 'bar', 'carriage', 'trigger', 'cleat', 'rowlock', 'claw'))
    a, gloss, depth = PB.brass(ctx, 401 + sum(map(ord, nm.split('.')[0])) % 17, .22 if hot else .06); mot = fbm(P * .06, 3, seed=402); a = a * BRONZE_TINT * (.82 + .3 * mot)[..., None]
    if nm.startswith('rail'): run = (N[..., 1] > .7) * ss(.3, .6, fbm(_f3(z * .012, x * .3, y * .3), 2, seed=403)); a = mix(a, PB.BRASS_BRIGHT * BRONZE_TINT, .45 * run); gloss = gloss + .1 * run
    return a, gloss, depth


def brass_paint(ctx):
    P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0); edge, cav = _wear(ctx, 1.0)
    t = fbm(P * .06, 3, seed=501); t2 = fbm(P * .2, 2, seed=502)
    a = mix(BRASS, BRASS_DARK, .5 * t + .3 * cav)
    a = mix(a, srgb('#2e2616'), .3 * fbm(P * .025, 2, seed=503))       # soft tarnish
    a = mix(a, VERDI * .7, .45 * cav * ss(.5, .7, t2))
    # fingered bright: the draw-tube ends, the rims, the objective bell where it is gripped to focus
    finger = np.clip(edge + .6 * ss(140.0, 160.0, z) * ss(.35, .6, fbm(_f3(z * .03, x * .08, y * .08), 2, seed=504))
                     + .35 * (1 - ss(-30.0, -20.0, z)) * ss(-75.0, -60.0, z) * ss(.35, .65, fbm(P * .04, 2, seed=505)), 0, 1)
    a = mix(a, BRASS_BRIGHT * (.85 + .3 * t2)[..., None], .8 * finger * (1 - .7 * cav))
    # dents: a few soft round dents on the tube
    r = np.hypot(x, y - D.SCOPE_Y); ang = np.arctan2(x, y - D.SCOPE_Y)
    dent = np.zeros_like(z)
    for (zc, ac, rad) in ((-30.0, .9, 5.0), (95.0, -1.6, 6.0), (150.0, 2.4, 4.0), (25.0, 2.9, 4.5)):
        dent += np.exp(-(((z - zc) / rad) ** 2 + ((ang - ac) * r / rad) ** 2))
    dent = np.clip(dent, 0, 1) * (r > 14.5)
    a = mix(a, BRASS_DARK, .25 * dent)
    gloss = .45 + .3 * finger - .15 * cav + .05 * t
    depth = -.45 * dent + .03 * (t2 - .5)
    return a, gloss, depth


def iron_paint(ctx):
    P = ctx.P; edge, cav = _wear(ctx, 1.0); t = fbm(P * .3, 3, seed=601)
    a = mix(IRON, RUST, .5 * ss(.5, .75, t) + .3 * cav); a = mix(a, srgb('#6a6560'), .4 * edge)
    return a, .3 + .2 * edge, .04 * (t - .5)


def glass_paint(ctx):
    """Tinted glass, never see-through: deep green-grey, paler toward the rim, a soft painted sky reflection crescent."""
    P = ctx.P; x, y, z = np.moveaxis(P, -1, 0)
    r = np.hypot(x, y - D.SCOPE_Y); R = 19.0 if z.mean() > 0 else 11.0
    a = mix(GLASS, GLASS_EDGE, ss(.5, 1.0, r / R))
    sx, sy = x / R + .25, (y - D.SCOPE_Y) / R - .3
    cres = (1 - ss(.0, .18, np.abs(np.hypot(sx, sy) - .55))) * ss(.0, .3, sy + .2) * ss(-.2, .3, -sx + .3)
    a = mix(a, SKY, .45 * cres)
    a = mix(a, srgb('#3a4a3c'), .25 * ss(.55, .8, fbm(P * .4, 2, seed=611)))      # a faint film of grime
    return a, np.full(z.shape, .88, np.float32) - .1 * ss(.6, .8, fbm(P * .4, 2, seed=611)), 0.0


# ================================================================================================ soft goods and the bolt
def leather_paint(ctx):
    c = ctx.chart; nm = c.name; P = ctx.P; N = ctx.N; x, y, z = np.moveaxis(P, -1, 0)
    edge, cav = _wear(ctx, 1.0); seed = 701 + len(nm)
    t = fbm(P * .08, 3, seed=seed); peb = fbm(P * .9, 2, seed=seed + 1)
    a = mix(LEATHER, LEATHER_DK, .5 * t)
    a = mix(a, TAR, .28 * ss(.5, .8, fbm(P * .04, 3, seed=seed + 2)))           # tar stains from the loom
    grip = (nm.startswith('sleeve')) * ss(25.0, 5.0, y) * ss(330.0, 345.0, z) * (1 - ss(400.0, 420.0, z))
    worn = np.clip(.8 * edge + .7 * grip * ss(.3, .6, t), 0, 1)
    a = mix(a, LEATHER_WORN, .7 * worn)
    scuff = ss(.55, .95, fbm(P * .07, 2, seed=seed + 3)) * .5
    a = mix(a, LEATHER_WORN * 1.2, .5 * scuff)
    a = mix(a, GRIME, .4 * cav)
    gloss = .25 + .25 * worn + .08 * t
    depth = .05 * (peb - .5) - .04 * scuff
    return a, gloss, depth


def string_paint(ctx):
    c = ctx.chart; nm = c.name; P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); ax = np.abs(x)
    ang = np.arctan2(y - D.STRING_Y, np.where(nm.startswith('srest'), z - D.TIP_NOCK[2], x * 0 + 1.0) * 1.0)
    along = ax + np.abs(z - D.TIP_NOCK[2]) * .3
    if c.material == 'serving':     # the lighter whipping in the middle: tight helical wraps
        wrap = .5 + .5 * np.sin(along * 3.2 + ang)
        a = mix(WHIP, WHIP * .7, .5 * (1 - wrap)); a = mix(a, CORD, .25 * ss(.5, .8, fbm(P * .3, 2, seed=801)))
        return a, .3 + .1 * wrap, .06 * (wrap - .5)
    twist = .5 + .5 * np.sin(along * 1.6 + 2 * ang)
    fray = ss(250.0, 310.0, ax) * ss(.4, .6, fbm(_f3(ax * .5, y * 2, z * 2), 2, seed=802))
    a = mix(CORD, CORD * 1.8, .4 * twist); a = mix(a, CORD_FRAY, .75 * fray)
    return a, .35 + .1 * twist - .2 * fray, .05 * (twist - .5) + .04 * fray


def bolt_paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name; P = ctx.P; x, y, z = np.moveaxis(P, -1, 0); edge, cav = _wear(ctx, 1.0)
    if m == 'shaft':
        g = .5 + .5 * np.sin(np.arctan2(x, y - D.BORE_Y) * 3 + z * .04 + 5 * fbm(_f3(z * .01, x * .2, y * .2), 2, seed=811))
        a = mix(srgb('#7d6040'), srgb('#5a4229'), .45 * g); a = mix(a, TAR, .5 * ss(36.0, 60.0, -z + 100.0) * 0 + .3 * ss(.6, .8, fbm(P * .1, 2, seed=812)))
        return a, .35 + .1 * g, .02 * (g - .5)
    if m == 'nock':
        t = fbm(P * .5, 2, seed=821); a = mix(HORN, HORN_DK, .6 * ss(.5, .8, t)); return a, .5, .02 * (t - .5)
    # vanes: buff parchment fletching mottled like the bird (the down vane paler)
    ph = np.mod(z / 11.0 + .05 * np.hypot(x, y - D.BORE_Y), 1.0); a = mix(F_PALE if nm.startswith('vane0') else F_BUFF, F_UMBER, .9 * ss(.5, .56, ph) * (1 - ss(.86, .92, ph))); a = mix(a, GRIME, .3 * cav + .2 * edge)
    return a, .25, .02 * (fbm(P * .6, 2, seed=831) - .5)


def knob_paint(ctx):
    P = ctx.P; edge, cav = _wear(ctx, 1.0); t = fbm(_f3(P[..., 0] * .05, P[..., 1] * .3, P[..., 2] * .3), 3, seed=901)
    a = mix(HORN, HORN_DK, .55 * ss(.45, .8, t)); a = mix(a, HORN * 1.1, .3 * edge); a = mix(a, GRIME, .4 * cav)
    return a, .55 + .15 * edge, .02 * (t - .5)


def paint(ctx):
    c = ctx.chart; m = c.material; nm = c.name; P = ctx.P; met = metallic(c)
    if m == 'tar': a, gloss, depth = tar_paint(ctx)
    elif m == 'peg': a, gloss, depth = peg_paint(ctx)
    elif m == 'limb': a, gloss, depth = limb_paint(ctx)
    elif m == 'bronze': a, gloss, depth = bronze_paint(ctx)
    elif m == 'feather': a, gloss, depth = feather_paint(ctx)
    elif m == 'plumage': a, gloss, depth = plumage_paint(ctx)
    elif m in ('eye', 'eyering'): a, gloss, depth = eye_paint(ctx)
    elif m == 'brow': f, r = scallops(-P[..., 2] / 6.0 + 200, ctx.T / 6.0); a = mix(F_DARK, F_UMBER, r); a = mix(a, F_BUFF, .8 * ss(.70, .80, f) * (1 - ss(.92, .99, f))); gloss = .34 + 0 * f; depth = .2 * f
    elif m == 'bristle': a = np.broadcast_to(F_DARK, P.shape).copy(); gloss = np.full(P.shape[:-1], .45, np.float32); depth = 0.0
    elif m == 'brass': a, gloss, depth = brass_paint(ctx)
    elif m == 'iron': a, gloss, depth = iron_paint(ctx)
    elif m == 'glass': a, gloss, depth = glass_paint(ctx)
    elif m == 'leather': a, gloss, depth = leather_paint(ctx)
    elif m in ('string', 'serving'): a, gloss, depth = string_paint(ctx)
    elif m in ('shaft', 'nock', 'vane'): a, gloss, depth = bolt_paint(ctx)
    elif m == 'knob': a, gloss, depth = knob_paint(ctx)
    elif m == 'cavity':
        a = np.broadcast_to(BRZ_DARK * .3, P.shape).copy(); gloss = np.full(P.shape[:-1], .2, np.float32); depth = 0.0
    else: raise ValueError('unpainted material %s (%s)' % (m, nm))
    a = np.broadcast_to(np.asarray(a, np.float32), P.shape); gloss = np.broadcast_to(np.asarray(gloss, np.float32), P.shape[:-1])
    assert np.isfinite(a).all() and np.isfinite(gloss).all() and np.isfinite(depth).all(), ('non-finite paint', nm)
    return dict(albedo=np.clip(a, 0, 1), smooth=np.clip(gloss, .06, .92), height=H(np.broadcast_to(np.asarray(depth, np.float32), P.shape[:-1])), metallic=met)
