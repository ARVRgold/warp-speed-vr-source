"""SUPER NOVA, boss of floor 6, act one: a diva who really is a star. Hair of fire with five points, a gown of plasma that never ends in feet, planets for jewels.
When is she not dangerous? When she looks at herself. Then her crown is soft."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _nova import *                                                                                                               # noqa: F401,F403
import _nova as N

f = Foe('supernova', 'SUPER NOVA', 'The biggest star there is. Ask her.', floor=FLOOR, size=6.0, radius=1.5, height=6.0, tex=2048, pen=.0125, accent='#ff8a1a', stats=dict(hp=7000, speed=1.5), stride=3., aim='head', aimLimit=(35, 18), outline=1.7, pitch=4, ground=False); manyhits()
O = V3(0, 1.28, .06); K = 1.08
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, -.80, 0)); f.bone('waist', 'hips', (0, -.32, 0)); f.bone('chest', 'waist', (0, .12, 0)); f.bone('train', 'hips', (0, -1.55, 0)); f.bone('train1', 'train', (0, -2.15, -.05)); f.bone('orbit', 'hips', (0, -.62, 0))
h = N.bones(f, K, O); f.bone('crown', 'head', h(0, .56, .22)); SL, EL, HL = V3(-.50, .50, -.03), V3(-1.02, .02, -.08), V3(-1.10, .12, .74)
for s, q in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', SL * m); f.bone('fore' + q, 'arm' + q, EL * m)
N.head(f, K, O, tris=3000, hairtris=640)

# ---- the crown: small worlds on five points, ice blue: the one cold thing on her
CR = V3(0, .47, .235); CT = rot((16, 0, 0)); cr = lambda q: h(*(CR + CT @ V3(*q)))                                                 # noqa: E731
A5 = np.radians((-74, -38, 0, 38, 74)); H5 = (.27, .40, .62, .40, .27)
f.add('band', pipe([cr((np.sin(a) * .40, .035 + .03 * np.cos(a), np.cos(a) * .22 - .10)) for a in np.radians(np.linspace(-100, 100, 13))], .034 * K, 6, 15, flat=1.5, up=(0, 1, 0)), 'gold', 'crown', contact=.2, line=.8)
f.add('spires', merge(*[horn(cr((np.sin(a) * .40, .05, np.cos(a) * .22 - .10)), cr((np.sin(a) * (.44 + .10 * abs(np.sin(a))), .05 + t_, np.cos(a) * .22 - .12)), .125 * K, (0, 0, 0), 6, 4, .5, power=.9) for a, t_ in zip(A5, H5)]), 'ice', 'crown', contact=0, line=.8)
f.add('worlds', merge(*[globe(cr((np.sin(a) * (.44 + .10 * abs(np.sin(a))), .09 + t_, np.cos(a) * .22 - .12)), .072 * K * (1.40 if i == 2 else 1), 9, 6) for i, (a, t_) in enumerate(zip(A5, H5))]), 'worlds', 'crown', contact=0, line=.7)
f.add('halo', ring(cr((0, .71, .10)), .165 * K, .016 * K, 16, 5, (12, 0, 14), sq=.4), 'gold', 'crown', contact=0, line=.6); f.add('gem', globe(cr((0, .09, .155)), (.060 * K, .085 * K, .040 * K), 9, 6), 'worlds', 'crown', contact=.2, line=.7)

# ---- the body
S = Sculpt(res=.024, zone='gown', bone='chest')
S.add(ell((0, .20, .03), (.440, .31, .29))).pair(ell((-.185, .235, .165), (.205, .185, .185)), .14, 'gown', 'chest').add(ell((0, .47, -.01), (.50, .135, .19)), .07, 'skin').add(cone((0, .46, 0), (0, .86, .04), .150, .125), .07, 'skin').add(cone((0, .05, .02), (0, -.42, 0), .25, .200), .10).add(ell((0, -.84, -.02), (.570, .47, .46)), .15).add(cone((0, -1.05, -.02), (0, -1.80, 0), .44, .26), .14)
WB_ = lambda V: (lambda y: (lambda a, b, c, d, e: dict(train=1 - a, hips=a * (1 - b), waist=a * b * (1 - c), chest=a * b * c * (1 - d), head=a * b * c * d))(ss(-1.75, -1.35, y), ss(-.72, -.28, y), ss(-.18, .22, y), ss(.66, .92, y), 0))(V[:, 1])      # noqa: E731
f.sculpt('body', S, tris=1700, weights=WB_, contact=0, dens=1.05, wobble=.08)
BP, BN = onskin(S, (0, .27, .03), (0, .04, 1), 3.); star8 = lambda R, k, n, th, at, zr=0.: plate([(np.sin(a + zr) * R * (1 if i % 2 == 0 else k), np.cos(a + zr) * R * (1 if i % 2 == 0 else k)) for i, a in enumerate(np.arange(2 * n) / (2 * n) * TAU)][::-1], th, th * .3, at=at, dome=.02)      # noqa: E731   a star on her heart
f.add('brooch', star8(.255, .42, 8, .05, BP + BN * .035), 'hot', 'chest', contact=.3, line=.8); f.add('broochg', globe(BP + BN * .075, (.085, .085, .045), 10, 6), 'worlds', 'chest', contact=.3, line=.7)
BE = [onskin(S, (0, .60, .02), (np.sin(a), .34 - .52 * np.cos(a), np.cos(a)), 3.)[0] for a in np.arange(13) / 13 * TAU]; BR = [.050 + .030 * max(0, np.cos(a)) for a in np.arange(13) / 13 * TAU]
f.add('beads', merge(*[globe(p_, r_, 9, 6) for p_, r_ in zip(BE, BR)]), 'worlds', 'chest', contact=.4, line=.7)


def skirt(u, v):                                                                                                                  # twelve tongues of flame hang from the hem
    a = TAU * u; z_ = 1 - np.abs(np.mod(u * 12, 1) * 2 - 1); L = v * (1 + (.46 + .16 * np.sin(3 * a + 1)) * z_ * ss(.30, 1., v)); e = np.maximum(L - 1, 0); r = .245 + .80 * np.minimum(L, 1) ** 1.7 + .34 * e + .05 * (z_ - .5) * v; return np.stack([np.sin(a + .16 * e) * r, -1.62 - .90 * L, np.cos(a + .16 * e) * r - .06 * v], 1)


TW_ = lambda V: (lambda k: dict(train=1 - k, train1=k))(ss(-1.75, -2.45, V[:, 1]))                                                  # noqa: E731,E305
f.add('skirt', sheet(skirt, 48, 7, .030, close_u=True, zones=('lining', 'gown')), 'gown', TW_, contact=.25, wobble=.3, line=.9)
f.add('swirl', merge(*[pipe([V3(np.sin(g + b * 4.4) * (.44 - .38 * b), -2.50 - .66 * b, np.cos(g + b * 4.4) * (.44 - .38 * b)) for b in np.linspace(0, 1, 9)], [.17, .19, .18, .16, .13, .10, .07, .04, .01], 7, 11, flat=.7) for g in (0, TAU / 3, TAU * 2 / 3)]), 'plasma', 'train1', contact=0, line=.8)

# ---- arms in long gloves, a flame at the top of each
SM = lerp(SL, EL, .45); f.add('armL', pipe([SL + (.12, .02, 0), SL, SM, lerp(SL, EL, .60)], [.120, .135, .108, .100], 9, 6, cap='flat'), 'skin', 'armL', contact=0, line=.9); f.mirror('armL')
f.add('gloveL', pipe([lerp(SL, EL, .52), lerp(SL, EL, .60), EL + (-.01, 0, 0), lerp(EL, HL, .5), HL + (0, 0, -.02), HL + (0, 0, .05)], [.128, .122, .108, .092, .066, .068], 10, 14, cap='flat'), 'glove', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, 0, .3)), .5), contact=.15, line=.9); f.mirror('gloveL')
hands = N.hand5(f, HL, .66, 'glove', n=4, sides=7, rows=7, tris=300, fat=.86, nails='sharp')
DA = (EL - SL) / np.linalg.norm(EL - SL); B1 = np.cross(DA, (0, 0, 1)); B1 /= np.linalg.norm(B1); B2 = np.cross(DA, B1)
f.add('tuftL', merge(*[(lambda o, b: flame(b, b + o * .22 - DA * (.20 + .08 * (i % 2)), .058, tuple(np.cross(o, DA) * .05), 5, 5, .6))(B1 * np.cos(a) + B2 * np.sin(a), lerp(SL, EL, .55) + (B1 * np.cos(a) + B2 * np.sin(a)) * .10) for i, a in enumerate(np.arange(7) / 7 * TAU)]), 'plasma', 'armL', contact=0, line=.7); f.mirror('tuftL')
f.add('braceL', ring(lerp(EL, HL, .84), .092, .020, 13, 5, (90, 0, 0)), 'gold', 'foreL', contact=.3, line=.7); f.mirror('braceL')

# ---- a belt of seven planets on a thin orbit
OT = rot((13, 0, -9)); OC = V3(0, -.62, 0); PA = np.arange(7) / 7 * TAU; PR = (.150, .085, .115, .070, .175, .095, .125); PC = (('#3ad8f0', '#1a4ac8'), ('#ff8ad0', '#a01a90'), ('#9af04a', '#1a8a6a'), ('#ffffff', '#8a8af0'), ('#ffd24a', '#e0501a'), ('#ff5a5a', '#8a0a5a'), ('#b88aff', '#4a1ac0'))
PP = [OC + OT @ V3(np.sin(a) * 1.18, 0, np.cos(a) * 1.18) for a in PA]
f.add('wire', same([pipe([OC + OT @ V3(np.sin(b) * 1.18, 0, np.cos(b) * 1.18) for b in np.linspace(a - .01, a + TAU / 4 + .01, 9)], .014, 4, 9, cap='flat') for a in np.arange(4) / 4 * TAU]), 'gold', 'orbit', contact=0, line=.5)
for i, p_ in enumerate(PP): f.add('planet%d' % i, globe(p_, PR[i], 10, 7), 'pl%d' % i, 'orbit', contact=0, line=.7); f.coat('pl%d' % i, PC[i][0], shade=PC[i][1], hi='#ffffff', glow=.35, shine=.4, **N0)
f.add('saturn', merge(ring(PP[4], .275, .020, 16, 5, (22, 0, 14), sq=.35), ring(PP[1], .150, .012, 14, 5, (-16, 0, 20), sq=.35)), 'gold', 'orbit', contact=0, line=.6)

# ---- the hand mirror (hidden unless she looks into it): she holds it upright in her left hand, the glass toward her
MB = HL + V3(-.02, -.03, .40); f.bone('mirror', 'handL', MB); MC = MB + V3(-.62, 0, 0)
f.add('mhandle', pipe([MB + V3(.24, 0, 0), MB, MB + V3(-.26, 0, 0)], [.040, .030, .046], 7, 6), 'gold', 'mirror', contact=0, line=.7); E9 = np.arange(18) / 18 * TAU
f.add('mframe', plate([(np.cos(a) * (.385 + .045 * (i % 2)), np.sin(a) * (.330 + .045 * (i % 2))) for i, a in enumerate(E9)], .055, .016, at=MC, deg=(0, 0, 0)), 'gold', 'mirror', contact=0, line=.8); f.add('mglass', plate([(np.cos(a) * .325, np.sin(a) * .272) for a in E9], .068, .008, at=MC), 'glass', 'mirror', contact=0, line=.7)
ghost(f, 'mhandle', 'mframe', 'mglass', 'handpalmL', 'handidxL', 'handfinL', 'handthbL', 'handpalmL_r', 'handidxL_r', 'handfinL_r', 'handthbL_r', 'gloveL', 'gloveL_r', 'wire', 'saturn', *['planet%d' % i for i in range(7)])

f.coat('gown', '#8a22ec', shade='#3a0a98', hi='#f0a8ff', shine=.35, glow=.30, dots=.8, ao=.4, **N0); f.coat('lining', '#ffd23a', shade='#ff5a1a', hi='#fffbd0', glow=.9, ao=0, crease=0, light=.2, **N0); f.coat('plasma', '#ff8a1a', shade='#ff2a5a', hi='#fff6b0', glow=1., ao=0, crease=0, light=.2, dots=.5, **N0); f.coat('hot', '#ffe04a', shade='#ff7a1a', hi='#ffffff', glow=.95, ao=0, crease=0, **N0)
f.coat('glove', '#5a22e8', shade='#220a88', hi='#c8a8ff', shine=.55, glow=.18, ao=.35, **N0); f.coat('nail', '#2af0ff', shade='#1a90f0', hi='#ffffff', shine=.8, glow=.9, ao=0, **N0); f.coat('ice', '#4af4ff', shade='#1a7af0', hi='#ffffff', shine=.6, glow=.95, ao=0, crease=0, dots=.4, **N0); f.coat('worlds', '#f4fdff', shade='#4a9af8', hi='#ffffff', shine=.9, glow=.75, ao=.1, **N0); f.coat('glass', '#c8f8ff', shade='#6ab0ff', hi='#ffffff', glow=1., ao=0, shine=.4, **N0)


@f.under
def pattern(t):
    N.paint(t, f, K, O, 'nova'); P = t.P; x, y, z = P.T; a = np.arctan2(x, z); n = t.noise(3.2, 3, 7); g = t.at('gown'); q = y + .34 * (n - .5) + .05 * np.sin(a * 8)
    for lvl, c in ((-.55, '#c81ed0'), (-1.05, '#ff2a8a'), (-1.62, '#ff5a2a'), (-1.98, '#ffb02a'), (-2.26, '#ffec6a')): t.fill(g * t.edge(q - lvl), c)
    b_ = y + .035 * np.sin(a * 31); [t.fill(g * t.edge(b_ - lvl), c) for lvl, c in ((-2.60, '#ff8a2a'), (-2.78, '#ff2a7a'))]
    v = np.abs(np.mod(t.noise(4.6, 3, 12) * 3.2, 1) - .5); t.fill(g * ss(.055, .02, v) * ss(-.2, -.9, y), '#ffe88a'); t.fill(g * ss(.055, .02, v) * ss(-.9, -.2, y) * .8, '#e07aff')
    t.fill(g * (y > .1) * t.edge(np.abs(y - .425 + .05 * np.cos(a)) - .020), '#ffd84a')
    st = np.abs(np.modf(np.sin(np.floor(a * 7) * 12.9 + np.floor(y * 9) * 78.2) * 43758.5)[0]); u = np.mod(a * 7, 1) - .5; w = np.mod(y * 9, 1) - .5; d = np.abs(u) * np.abs(w) * 26 + np.hypot(u, w); t.fill(g * (st > .72) * (y > -1.3) * t.edge((d - .30) * .10), '#ffffff')
    w_ = t.at('swirl'); t.fill(w_ * t.bands(y + .22 * a, .30, .30), '#ffe04a'); t.fill(w_ * t.bands(y + .22 * a + .10, .30, .16), '#ff2a7a')
    gl = t.at('glove'); t.fill(gl * t.edge(near(P, (0, 0, 0), 420, 3) * 1.3 - .020), '#4af0ff')
    b = [t.at('pl%d' % i) for i in range(7)]; e = [P - q_ for q_ in PP]
    t.fill(b[0] * (t.noise(9, 2, 3) > .56), '#8af08a'); t.fill(b[1] * t.bands(e[1][:, 1] + .2 * e[1][:, 0], .05, .4), '#ffe0f4'); t.fill(b[2] * (t.noise(12, 2, 5) > .58), '#ffe84a'); craters(t, b[3], PP[3], PR[3], [((.4, .3, .8), .022), ((-.6, -.2, .7), .018), ((.2, -.6, -.7), .03)], '#a8a8f0'); t.fill(b[4] * t.bands(e[4][:, 1] + .02 * np.sin(e[4][:, 0] * 30), .075, .4), '#ff8a3a'); t.fill(b[5] * t.bands(e[5][:, 1] - .3 * e[5][:, 0], .06, .3), '#ffb04a'); t.fill(b[6] * (t.noise(10, 2, 9) > .55), '#e8d0ff')
    m = t.at('mglass'); t.fill(m * t.bands((P - MC)[:, 0] + (P - MC)[:, 1], .26, .32), '#ffffff')


@f.over
def ink_(t): N.ink(t, K, O, 'nova')


# ================================================================================================ moves
FO = [(['earL'], 2.6, .2, .9), (['earR'], 2.6, .2, .9), (['train', 'train1'], 1.1, .3, .6)]
RL, RR = V3(-1.32, .30, .62), V3(1.32, .55, .60)                                                                                    # hands at rest: one hangs, one shows
OPEN = (V3(-1.55, .95, .45), V3(1.55, .95, .45))


def body(p, u, amp=1.): p.move('root', y=.09 * wave(u, 1)); p.rot('hips', 0, 0, 5 * amp * wave(u, 1, .1)); p.rot('waist', 0, 0, -6 * amp * wave(u, 1, .1)); p.rot('chest', 2 * wave(u, 2), 4 * wave(u, 1, .2), 3 * amp * wave(u, 1, .1)); p.rot('train', 5 * wave(u, 1, .3), 0, 6 * wave(u, 1, -.1)); p.rot('train1', 6 * wave(u, 1, .15), 24 * wave(u, 1, .4), 7 * wave(u, 1, -.25)); p.rot('orbit', 0, 360 / 7 * 0 + 360 * u, 0) if False else spinbelt(p, 360 * u); return p


def spinbelt(p, a): p.turn('orbit', OT @ rot((0, a, 0)) @ OT.T); return p
def nomirror(p): p.size('mirror', .004); return p                                                                                 # noqa: E302


def base(p, u, L=RL, R=RR, ml=(20, 30, -40), mr=(-30, -40, 50), k=1., cl=(.12, .30, .2), cr=(.05, .35, .2)):
    nomirror(p); body(p, u, k); N.fire(p, u, 3); arms(p, L, R, ml, mr, (-1, -.5, -.4), (1, -.5, -.4)); curl(p, 'L', *cl); curl(p, 'R', *cr); return p


def idle(p, t, u):
    base(p, u, RL + V3(0, .07 * wave(u, 1, .3), 0), RR + V3(0, .08 * wave(u, 1, .1), 0)); p.rot('head', -4 + 3 * wave(u, 2, .1), 9 * wave(u, 1, .15), 6 * wave(u, 1, .3)); N.mouth(p, .05 + .05 * wave(u, 2), .3); N.eyes(p, 6 + 74 * max(bump(u, .55, .61), 0), 10 * wave(u, 1, .2), 0, 0, .2); N.brows(p, K, .3 + .2 * wave(u, 1)); p.rot('crown', 0, 0, 2 * wave(u, 2))


f.clip('idle', 4.0, loop=True, fn=idle, follow=FO)
f.clip('float', 3.0, loop=True, fn=lambda p, t, u: (idle(p, t, u), p.rot('hips', 9), p.rot('train', 14), p.rot('chest', -4)), follow=FO); also(f, move='float')


def sing(p, t, u):                                                                                                                # breath, hands to the heart, and then the high note. It arrives as a ring
    a = key(t, (0, 0), (.62, 1, 'out'), (.86, 1.08), (.98, 0, 'in'), (2.0, 0)); b = key(t, (.86, 0), (1.00, 1, 'out'), (1.70, .92), (2.1, 0)); vib = np.sin(t * TAU * 6.5) * b
    base(p, 0, lerp(lerp(RL, V3(-.30, .36, .66), a), OPEN[0] + V3(-.05, .25, 0), b), lerp(lerp(RR, V3(.30, .30, .74), a), OPEN[1] + V3(.05, .25, 0), b), lerp(lerp(V3(20, 30, -40), V3(-20, 70, -20), a), V3(-50, -30, 60), b), lerp(lerp(V3(-30, -40, 50), V3(-20, -70, 20), a), V3(-50, 30, -60), b), 0.)
    p.rot('chest', -9 * a - 12 * b + vib); p.size('chest', 1 + .07 * a, 1 + .05 * a, 1 + .10 * a); p.rot('head', 16 * a - 20 * b, 0, 1.5 * vib); N.mouth(p, .06 * (1 - b) + b * (1. + .08 * vib), 0, .7 * a); N.eyes(p, 88 * a + 52 * b, 0, 0, 0, -1.2 * b); N.brows(p, K, .4 * a + 1. * b); N.fire(p, t, 5, 1 + b, -.10 * a + .34 * b); p.move('root', y=-.10 * a + .16 * b); curl(p, 'L', .3 * a, None, .2); curl(p, 'R', .3 * a, None, .2); p.rot('train1', -10 * b)


f.clip('sing', 2.1, fn=sing, events=dict(shock=1.00), follow=FO)
LIP = tuple(h(0.05, -.22, .72))


def flare(p, t, u):                                                                                                               # a kiss for you. It burns
    a = key(t, (0, 0), (.34, 1, 'out'), (.60, 1), (.80, 0, 'in'), (1.5, 0)); b = key(t, (.62, 0), (.82, 1, 'out'), (1.10, .9), (1.5, 0)); m_ = max(a, b); base(p, 0, lerp(RL, V3(-1.30, .02, .35), a + b * .5), None, cr=(.05, .35 - .27 * m_, .2)); A, T = p.world(); i = p.sk.i('head'); lip = T[i] + A[i] @ (V3(*LIP) - p.sk.head[i])
    p.rot('chest', 3 * a - 4 * b, -10 * a + 20 * b, 0); p.rot('head', 8 * a - 12 * b, 10 * a - 12 * b, 8 * a - 6 * b); A, T = p.world(); lip = T[i] + A[i] @ (V3(*LIP) - p.sk.head[i]); R = lerp(lerp(RR, lip + V3(.10, -.40, .10), a), V3(.75, .72, 1.55), b)
    arms(p, None, R, mr=lerp(lerp(V3(-30, -40, 50), V3(-78, -40, 40), a), V3(-24, -10, 0), b), pr=(1, -.6, 0)); curl(p, 'R', .03 * a, .02 * a, .1); N.mouth(p, .16 * b, 0, 1.0 * a + .7 * b); N.eyes(p, 40 * a - 8 * b, 0, 0, 0, .2, 70 * b); N.brows(p, K, .3 + .7 * b); N.fire(p, t, 4, 1., .12 * b)


f.clip('flare', 1.5, fn=flare, events=dict(fire=.82), follow=FO)


def point(p, t, u):                                                                                                               # YOU. Light on this one
    k = key(t, (0, 0), (.16, -.25), (.42, 1.06, 'back'), (1.2, 1)); q = max(k, 0); m = max(-k, 0); base(p, 0, lerp(RL, V3(-.66, -.62, .18), q), lerp(RR, V3(1.02, .66, 1.40), q) + V3(0, .5, -.6) * m, lerp(V3(20, 30, -40), V3(30, 80, -50), q), lerp(V3(-30, -40, 50), V3(2, -24, -72), q)); curl(p, 'R', .05 * (1 - q), .35 + .6 * q, .2 + .6 * q); curl(p, 'L', .4 * q, None, .3)
    p.rot('chest', 0, 10 * q - 14 * m, -4 * q); p.rot('head', 2 * q, -8 * q, -8 * q); N.mouth(p, .30 * bump(t, .3, .8), .4 * q); N.eyes(p, 22 * q, 0, 0, 0, 1. * q); p.rot('lidL', 10 * q); N.brows(p, K, .2 - .2 * q); p.rot('browR', 0, 0, -20 * q); p.move('browR', y=.07 * q); N.fire(p, t, 4, 1.2, .06 * q); p.rot('hips', 0, 0, 8 * q)


f.clip('point', 1.2, fn=point, events=dict(point=.42), follow=FO)
MH = V3(-1.12, .62, 1.02)                                                                                                           # where she holds the mirror
MIR = rot((0, 0, -90)) @ rot((0, 0, 0))


def vain(p, t, u):                                                                                                                # nobody else is in this room
    k = key(t, (0, 0), (.45, 1, 'back'), (3.05, 1), (3.4, 0)); a = float(np.clip(k, 0, 1)); s = wave(max(t - .4, 0) / 1.5, 1); base(p, 0); p.size('mirror', 250 * max(a, .004)) if a > .02 else None
    p.rot('hips', 0, 8 * a, 9 * a + 2 * s * a); p.rot('chest', -2 * a, -10 * a, -7 * a); p.rot('head', 6 * a - 2 * abs(s) * a, -26 * a + 13 * s * a, 12 * s * a); A, T = p.world()
    arms(p, lerp(RL, MH, a), None, pl=(-1, -.7, 0)); e = T[p.sk.i('head')] + V3(0, .55, .3); aim = e - (MH + V3(0, .62, 0)); aim /= np.linalg.norm(aim); X = V3(0, -1, 0); Z = aim - X * (aim @ X); Z /= np.linalg.norm(Z); G = np.stack([X, np.cross(Z, X), Z], 1); p.face('handL', G) if a > .5 else p.face('handL', rot(tuple(lerp(V3(20, 30, -40), V3(0, 180, -90), a)))); curl(p, 'L', .86 * a, None, .7 * a)
    g = bump(t, .7, 1.7) ** .5 if .7 < t < 1.7 else 0.; w = bump(t, 1.9, 2.9) ** .5 if 1.9 < t < 2.9 else 0.; hair = T[p.sk.i('head')] + V3(.98, .62 + .10 * np.sin(t * 9), .28); chk = T[p.sk.i('head')] + V3(.70, -.02, .62); arms(p, None, lerp(lerp(lerp(RR, V3(1.05, .30, .75), a), hair, g), chk, w), mr=lerp(lerp(V3(-30, -40, 50), V3(-90, -60, 40), g), V3(-80, -70, 30), w), pr=(1, -.5, -.2)); curl(p, 'R', .2, .3, .2)
    N.mouth(p, .05, .5 * a * (1 - w), .9 * w); N.eyes(p, 8 * a + 80 * bump(t, 1.72, 1.90), -20 * a, -2 * a, 0, -.3 * a, 60 * bump(t, 2.3, 2.75)); N.brows(p, K, .8 * a); N.fire(p, t, 2, 1.); p.rot('crown', 0, 0, 5 * np.sin(t * 5) * a); p.size('crown', 1 + .10 * a + .06 * a * np.sin(t * 8))


f.clip('vain', 3.4, fn=vain, events=[(.45, 'open'), (3.05, 'shut')], follow=FO)


def swell(p, t, u):                                                                                                               # she takes it badly
    k = ramp(t, .3, 3.2); g = k * k; s = np.sin(t * TAU * (4 + 5 * u)) * (.4 + k); base(p, 0, lerp(RL, V3(-1.05, 1.15, .55), min(k * 3, 1)), lerp(RR, V3(1.05, 1.15, .55), min(k * 3, 1)), lerp(V3(20, 30, -40), V3(-80, 60, 20), min(k * 3, 1)), lerp(V3(-30, -40, 50), V3(-80, -60, -20), min(k * 3, 1))); p.size('root', 1 + 1.25 * g + .03 * s); p.move('root', x=.03 * s, y=.5 * g); p.size('head', 1 + .30 * k + .03 * s); p.size('chest', 1 + .20 * k, 1 + .06 * k, 1 + .20 * k); p.size('hips', 1 + .28 * k, 1, 1 + .28 * k)
    p.rot('head', -14 * k, 6 * np.sin(t * 9) * (1 - k), 0); N.mouth(p, .25 + .85 * k + .06 * s, 0, .3 * (1 - k)); N.eyes(p, -24 * k, 0, 0, 0, 1.3 * k - 1.2 * (1 - k) * min(k * 5, 1)); N.brows(p, K, .6); N.fire(p, t, 5, 1.6, .55 * k); spinbelt(p, 900 * g); p.size('orbit', 1 + .6 * g); p.size('crown', 1 - .25 * k); curl(p, 'L', .3 + .5 * k); curl(p, 'R', .3 + .5 * k)


f.clip('swell', 3.2, fn=swell, events=dict(rumble=.3), follow=FO)


def spawn(p, t, u): k = key(t, (0, 0), (.56, 1.08, 'out'), (.78, 1)); q = min(k, 1); base(p, 0, lerp(V3(-.35, .5, .6), OPEN[0], q), lerp(V3(.35, .5, .6), OPEN[1], q), (-50, -20, 40), (-50, 20, -40), 0.); p.size('root', max(k, .02)); p.move('root', y=2.6 * (1 - q) ** 2); p.rot('root', 0, -540 * (1 - q), 0); N.fire(p, t, 4, 1., .5 * bump(t, .3, .95)); N.mouth(p, .5 * bump(t, .4, 1.1), .6); N.eyes(p, 60 * (1 - q), 0, 0, 0, -.4); N.brows(p, K, .8 * q); e = ramp(t, .85, 1.18); arms(p, lerp(OPEN[0], RL, e), lerp(OPEN[1], RR, e), lerp(V3(-50, -20, 40), V3(20, 30, -40), e), lerp(V3(-50, 20, -40), V3(-30, -40, 50), e))


f.clip('spawn', 1.2, fn=spawn, events=dict(flash=.45), follow=FO)
f.clip('hurt', .28, fn=lambda p, t, u: (base(p, 0), p.rot('chest', -12 * hit(u), 8 * hit(u), 0), p.rot('head', -16 * hit(u), -14 * hit(u), 12 * hit(u)), N.mouth(p, .7 * hit(u)), N.eyes(p, 60 * hit(u), 0, 0, 0, 1. * hit(u)), N.fire(p, 0, 2, 1., -.12 * hit(u)), p.move('crown', y=.10 * hit(u))), follow=FO)


def stun(p, t, u): base(p, u, V3(-1.05, .75 + .08 * wave(u, 1), .75), V3(1.15, -.25 + .08 * wave(u, 1, .3), .35), (-70, 70, 30), (60, -20, 0)); p.rot('hips', 8, 0, 9 * wave(u, 1)); p.rot('chest', 10, 0, -10 * wave(u, 1)); p.rot('head', 10 * wave(u, 1, .25), 0, 16 * wave(u, 1)); N.mouth(p, .30, 0, .3); [p.rot('eye' + q, 22 * np.sin(TAU * u * 2 + s), 22 * np.cos(TAU * u * 2 + s), 0) for s, q in ((0, 'L'), (2, 'R'))]; [p.rot('lid' + q, 24) for q in 'LR']; [p.rot('brow' + q, 0, 0, -s * 18) for s, q in ((-1, 'L'), (1, 'R'))]; N.fire(p, u, 3, 1.6, -.14); p.rot('crown', 0, 0, 14); p.move('crown', x=-.05)


f.clip('stun', 2.0, loop=True, fn=stun, follow=FO)


def taunt(p, t, u):                                                                                                               # throws the hair back, laughs down at you
    a = bump(t, .02, .60) ** .5 if .02 < t < .60 else 0.; b = bump(t, .50, 1.48) ** .4 if .50 < t < 1.48 else 0.; base(p, 0); p.rot('head', 14 * a - 20 * b + 2.5 * np.sin(t * 34) * b, 30 * a - 10 * b, -14 * a); p.rot('chest', -8 * b + 1.5 * np.sin(t * 34) * b, 0, 0); arms(p, lerp(RL, V3(-.66, -.62, .18), max(a, b)), lerp(lerp(RR, V3(1.05, 1.45, .55), a), V3(.36, .66, 1.05), b), lerp(V3(20, 30, -40), V3(30, 80, -50), max(a, b)), lerp(lerp(V3(-30, -40, 50), V3(-80, -40, 40), a), V3(-40, -100, 20), b)); curl(p, 'L', .4 * max(a, b), None, .3)
    N.mouth(p, .75 * b * (.75 + .25 * np.sin(t * 34)), .5 * b); N.eyes(p, 30 * a + 46 * b, 0, 0, 0, -.6 * b); N.brows(p, K, 1. * b); N.fire(p, t, 4, 1.4, .10 * a)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u):                                                                                                                 # out like a light: big, then a point
    k = key(t, (0, 0), (.45, 1, 'out'), (.60, 1), (1.05, -1, 'in'), (1.4, -1)); a, b = max(k, 0), max(-k, 0); base(p, 0, lerp(RL, OPEN[0], a), lerp(RR, OPEN[1], a), (-50, -20, 40), (-50, 20, -40)); p.size('root', max(.01, (1 + .35 * a) * (1 - b))); p.rot('root', 0, 900 * b * u, 0); N.fire(p, t, 5, 1.5, .4 * a); N.mouth(p, 1. * a, 0, 0); N.eyes(p, -26 * a, 0, 0, 0, -1.2 * a); N.brows(p, K, a); spinbelt(p, 800 * u * u); p.size('orbit', 1 + 1.2 * a)


f.clip('die', 1.4, fn=die, events=dict(flash=.50), follow=FO)
f.hit('head', 'sphere', .62 * K, (0, .52 * K, .06)); f.hit('crown', 'sphere', .50 * K, (0, .24 * K, .04), 'weak'); f.hit('chest', 'box', (.92, .80, .62), (0, .16, .04)); f.hit('hips', 'box', (1.02, 1.50, .92), (0, -.10, 0)); f.hit('train1', 'cyl' if False else 'box', (2.3, .95, 2.3), (0, -.32, 0))
f.hit('hair0', 'sphere', .42, (0, .55, 0)); [f.hit('haira' + q, 'sphere', .46, (s * .58, .28, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; [f.hit('hairb' + q, 'sphere', .42, (s * .45, -.38, 0)) for s, q in ((-1, 'L'), (1, 'R'))]
for q, s in (('L', -1), ('R', 1)): f.hit('arm' + q, 'sphere', .26, (s * .26, -.24, 0)); f.hit('fore' + q, 'sphere', .24, (0, .05, .35)); f.hit('hand' + q, 'sphere', .26, (0, 0, .28))
f.point('mouth', 'head', tuple(h(0, -.24, .62)), model=True); f.point('crown', 'crown', tuple(cr((0, .30, .05))), model=True); f.point('handL', 'handL', tuple(HL + (0, 0, .36)), model=True); f.point('handR', 'handR', tuple(HL * (-1, 1, 1) + (0, 0, .36)), model=True)

if __name__ == '__main__': f.main()
