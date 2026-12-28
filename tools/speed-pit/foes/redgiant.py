"""SUPER NOVA, boss of floor 6, act two: she took it badly and swelled. A face as large as a house, two gloves that burst at the seams, a crown that is much too small now.
She wants everything. How does one fight a sun? Feed her until she is sick."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _nova import *                                                                                                               # noqa: F401,F403
import _nova as N
from _f3b import farsight; farsight()                                                                                             # noqa: E402,E702

f = Foe('redgiant', 'SUPER NOVA', 'She wants everything. Start with a moon.', floor=FLOOR, size=26., radius=8., height=26., tex=2048, pen=.052, accent='#ff4a1a', stats=dict(hp=7000, speed=0.), stride=0., aim='head', aimLimit=(22, 12), outline=7., pitch=4, ground=False); manyhits()
O = V3(0, -1.6, 0); K = 12.; MS = 1.45; HK = 8.2
f.bone('root', None, (0, 0, 0)); h = N.bones(f, K, O, parent='root', neck=(0, 0, 0), cheeks=True); CA = h(-.15, .765, .24); CT = rot((14, 0, 13)); f.bone('crown', 'head', CA); GU = h(0, -.300, .185); f.bone('gullet', 'head', GU)
HL = V3(-13.2, -6.2, 7.5); f.bone('floatL', 'root', HL); f.bone('floatR', 'root', HL * (-1, 1, 1))
STAR = ((0, 1.18, .31), (36, .98, .25), (72, 1.15, .30), (108, .97, .24), (144, 1.06, .28)); EX = ((17, .93, .17), (-17, .90, .16), (54, .92, .18), (90, .90, .17), (126, .90, .17), (165, .92, .19))
N.head(f, K, O, tris=4600, hairtris=600, n=18, look='giant', ms=MS, star=STAR, extra=EX, cheeks=True, soft=.075, throat=1.5, lashes=7, teethn=8)
cr = N.crown(f, CA, CT, 5.4)
f.add('whirl', plate([(np.cos(a) * .235 * K, np.sin(a) * .215 * K) for a in np.arange(20) / 20 * TAU], .03 * K, .008 * K, at=GU, deg=(34, 0, 0), rings=2), 'whirl', 'gullet', contact=0, line=0); f.coat('whirl', '#ffb02a', shade='#ff6a1a', hi='#ffffff', glow=1., ao=0, crease=0, light=0, dots=0, shine=0, line=0, **N0)      # the furnace: only there when the mouth is open

# ---- prominences: loops of plasma that rise from her rim, she wears them like curlers
def loop(a, r0, w, H, th):                                                                                                        # noqa: E302
    a = np.radians(a); b = np.linspace(-1, 1, 9); q = [h(-np.sin(a + w * x) * (r0 + H * (1 - x * x) ** .5), .06 + np.cos(a + w * x) * (r0 + H * (1 - x * x) ** .5), .02 + .10 * (1 - x * x)) for x in b]; return pipe(q, [th * K * k for k in (1.3, 1., .85, .8, .8, .8, .85, 1., 1.3)], 6, 9, cap='flat')


f.add('loopaL', merge(loop(56, .50, .15, .34, .026), loop(84, .50, .11, .22, .020)), 'plasma', 'hairaL', contact=0, line=.7); f.add('loopbL', merge(loop(118, .50, .14, .30, .024), loop(150, .48, .10, .20, .018)), 'plasma', 'hairbL', contact=0, line=.7); f.mirror('loopaL', 'loopbL')

# ---- two gloves without arms
hands = N.hand5(f, HL, HK, 'glove', parent='floatL', n=4, sides=9, rows=9, tris=560, fat=1.22, nails='sharp', line=.9)
f.add('cuffL', merge(globe(HL + (0, 0, -.25), (1.02, .98, .75), 11, 7), *[flame(HL + V3(np.cos(a) * .55, np.sin(a) * .55, -.25), HL + V3(np.cos(a) * (1.30 + .3 * (i % 2)), np.sin(a) * (1.30 + .3 * (i % 2)), -2.6 - 1.5 * (i % 2)), .62, (np.sin(a) * .35, -np.cos(a) * .35, 0), 6, 6, .7) for i, a in enumerate(np.arange(8) / 8 * TAU)]), 'plasma', 'handL', contact=0, line=.8); f.mirror('cuffL')
f.add('braceL', ring(HL + (0, 0, .30), 1.24, .25, 18, 6, (90, 0, 0)), 'gold', 'handL', contact=0, line=.8); f.mirror('braceL')

f.coat('plasma', '#ffa01a', shade='#ff2a4a', hi='#fff6b0', glow=1., ao=0, crease=0, light=.2, dots=.5, line=0, **N0); f.coat('glove', '#6a1af0', shade='#2a0890', hi='#d8a8ff', shine=.6, glow=.22, ao=.35, line=.7, **N0); f.coat('nail', '#2af0ff', shade='#1a90f0', hi='#ffffff', shine=.8, glow=.9, ao=0, **N0)
SPOT = (((-.52, .70, .50), .095), ((.66, .52, .56), .070), ((.80, -.42, .44), .080), ((-.74, -.50, .46), .062), ((-.88, .10, .50), .045), ((.30, .96, .10), .09), ((0, .1, -1), .12))


@f.under
def pattern(t):
    P = (t.P - O) / K; x, y, z = P.T; s = t.at('skin'); r = np.hypot(x, y - .02); n = t.noise(4.6 / K, 3, 5)
    q = r + .10 * (n - .5); t.fill(s * t.edge((q - .47) * K) * (z > -.1), '#ff7a3a'); t.fill(s * t.edge((q - .34) * K) * (z > .1), '#ff9a4a')                       # hotter toward the middle
    N.paint(t, f, K, O, 'giant', SPOT, MS)
    v = np.abs(np.mod(t.noise(5.2 / K, 3, 12) * 3.4, 1) - .5); t.fill(s * ss(.050, .018, v) * ss(.47, .58, r), '#ffd84a')                                            # hot cracks at the rim
    g = t.at('glove'); w = np.abs(np.mod(t.noise(.42, 3, 21) * 3.0, 1) - .5); t.fill(g * ss(.050, .022, w), '#ff8a1a'); t.fill(g * ss(.022, .008, w), '#fff08a')                   # the seams burst
    q = (t.P - GU) @ rot((34, 0, 0)); a = np.arctan2(q[:, 0], q[:, 1]); e = np.hypot(q[:, 0], q[:, 1]) / K; m = t.at('whirl'); sp = np.abs(np.mod(a / TAU * 5 + 2.6 * np.log(e + .02), 1) - .5)
    for lim, c in ((.30, '#5a062e'), (.185, '#c8102e'), (.140, '#ff5a1e'), (.095, '#ffb82a'), (.050, '#fffbd0')): t.fill(m * t.edge((e - lim) * K), c)
    t.fill(m * (e > .055) * t.edge((.13 - sp) * -e * K * .9), '#ffe06a'); t.fill(m * (e > .16) * (sp < .11), '#ff7a1e')                                                    # it turns, and everything goes in
    p = t.at('plasma'); t.fill(p * t.bands(t.P[:, 2] + .5 * t.P[:, 0], 2.2, .22), '#ffe86a')


@f.over
def ink_(t):
    N.ink(t, K, O, 'giant'); P = (t.P - O) / K; x, y, z = P.T; m = np.maximum(t.at('maw'), t.at('skin') * ((x / (.160 * MS)) ** 2 + ((y + .230 + .020 * MS) / (.086 * MS)) ** 2 < 1) * (z > -.1)); z = z + .03 * np.sin(x * 60)    # an oven: the deeper, the hotter
    for lim, c in ((9, '#8a0838'), (.50, '#d8142e'), (.42, '#ff5a1e'), (.33, '#ff9a2a'), (.24, '#ffd84a')): t.fill(m * t.edge((z - lim) * K), c)


# ================================================================================================ moves
FO = [(['earL'], 1.6, .2, .9), (['earR'], 1.6, .2, .9)]
RL, RR = V3(-13.6, -6.0, 8.0), V3(13.2, -4.0, 8.5); ML, MR = (-28, 24, 14), (-46, -28, -12)


def hands_(p, L=None, R=None, ml=None, mr=None):
    for q, at, m, s in (('L', L, ml, -1), ('R', R, mr, 1)):
        if at is not None: d = V3(*at) - HL * (-s, 1, 1); p.move('hand' + q, *d)
        if m is not None: p.turn('hand' + q, rot(tuple(m)))
    return p


def mouth(p, o=0., wide=0., pout=0., turn=0.):                                                                                   # with the furnace behind it
    g = float(np.clip((o - .22) / .8, 0, 1.15)); N.mouth(p, o, wide, pout); p.size('gullet', *([max(.004, min(1, g * 1.6))] * 3)); p.turn('gullet', rot((34, 0, 0)) @ rot((0, 0, turn)) @ rot((34, 0, 0)).T); return p


def cheeks(p, L=1., R=None): R = L if R is None else R; p.size('cheekL', L); p.size('cheekR', R); return p


def body(p, u, k=1.): p.move('root', y=.45 * k * wave(u, 1)); p.rot('head', 1.6 * k * wave(u, 1, .2), 3.5 * k * wave(u, 1, .1), 2.4 * k * wave(u, 1, .35)); N.fire(p, u, 3, .9 * k); p.rot('crown', 0, 0, 4 * k * wave(u, 2)); return p


def base(p, u, L=RL, R=RR, ml=ML, mr=MR, k=1., cl=(.20, .35, .2), cr_=(.10, .30, .2)): body(p, u, k); hands_(p, L, R, ml, mr); curl(p, 'L', *cl); curl(p, 'R', *cr_); return p


def idle(p, t, u):
    base(p, u, RL + V3(0, .7 * wave(u, 1, .3), .4 * wave(u, 1)), RR + V3(0, .7 * wave(u, 1, .05), .4 * wave(u, 1, .4)), lerp(V3(*ML), V3(-36, 20, 20), .5 + .5 * wave(u, 1, .2)), lerp(V3(*MR), V3(-36, -20, -20), .5 + .5 * wave(u, 1, .4)), cl=(.20 + .12 * wave(u, 2), .35 + .12 * wave(u, 2, .1), .2), cr_=(.12 + .10 * wave(u, 2, .3), .30 + .12 * wave(u, 2, .4), .2))
    mouth(p, .16 + .06 * wave(u, 2), .10); N.eyes(p, 4 + 82 * max(bump(u, .60, .655), 0), 15 * wave(u, 1, .2), -5, 0, .55); N.brows(p, K, .1 * wave(u, 1)); cheeks(p, 1.12 + .04 * wave(u, 2))


f.clip('idle', 4.0, loop=True, fn=idle, follow=FO); also(f, move='idle')


def pull(p, t, u):                                                                                                                # everything, now. Runs in a circle, the mouth never shuts
    j = np.sin(TAU * u * 6); a, b = wave(u, 1), wave(u, 1, .5); base(p, u, V3(-18.0 - 1.6 * a, -3.6 + 1.8 * wave(u, 1, .25), 8 + 4 * a), V3(18.0 + 1.6 * b, -3.6 + 1.8 * wave(u, 1, .75), 8 + 4 * b), (-58 - 22 * wave(u, 1, .3), 50, 10), (-58 - 22 * wave(u, 1, .8), -50, -10), .5, (.28 - .26 * wave(u, 1, .2), None, .2), (.28 - .26 * wave(u, 1, .7), None, .2))
    p.rot('head', -13 + .5 * j, 0, .5 * np.sin(TAU * u * 5)); mouth(p, 1.58 + .05 * j, .12, 0, 360 / 5 * 2 * u); p.size('lipU', 1.10, 1.1, 1.15); p.size('lipD', 1.10, 1.1, 1.15); cheeks(p, .90 + .03 * j); N.eyes(p, -20 + 2 * j, 0, -7, 0, 1.25); N.brows(p, K, .35); N.fire(p, u, 4, 1.7, -.05); p.move('root', z=.35 * a)


f.clip('pull', 1.6, loop=True, fn=pull, follow=FO)


def sweep(p, t, u):                                                                                                               # the back of a hand as long as a bus
    w = key(t, (0, 0), (.55, 1, 'out'), (.98, 1.08), (1.9, 1)); s = key(t, (.98, 0), (1.42, 1, 'in'), (1.9, 1)); e = ramp(t, 1.45, 1.88); A, B = V3(19.5, 5.5, 5), V3(17, -5.8, 18); base(p, 0, lerp(RL, V3(-14.5, -1.5, 9), w * (1 - e)))
    path = A if t < .80 else lerp(A, B, ramp(t, .80, 1.02)); at = lerp(RR, path, min(w, 1)); at = lerp(at, V3(-13.5, -5.6, 21), s) + V3(0, 0, 7) * np.sin(np.pi * s); at = lerp(at, RR, e); m = lerp(V3(*MR), V3(-10, 14, -88), min(w, 1)); m = lerp(m, V3(4, -34, -88), s); m = lerp(m, V3(*MR), e); hands_(p, None, None, None, None); p.move('handR', *(at - RR)); p.turn('handR', rot(tuple(m))); curl(p, 'R', .08 * (1 - e), .10 * (1 - e), 0.)
    k = 1 - e; p.rot('head', 2 * k, (16 * min(w, 1) - 34 * s) * k, (-9 * min(w, 1) + 16 * s) * k); mouth(p, .16 + (.10 * min(w, 1) + .55 * bump(t, .98, 1.55)) * 1., .5 * min(w, 1) * k); N.eyes(p, 14 * w * k, (22 * min(w, 1) - 40 * s) * k, -10 * k, 0, 1.1 * k); N.fire(p, t, 3, 1.3); cheeks(p, 1.05)


f.clip('sweep', 1.9, fn=sweep, events=dict(strike=1.20), follow=FO)


def swallow(p, t, u):                                                                                                             # what was that?
    sh = key(t, (0, 0), (.14, 1, 'in'), (1.1, 1)); g = key(t, (.55, 0), (.72, 1), (.95, .2), (1.1, 0)); chew = np.sin(max(t - .14, 0) * TAU * 3.2) * (.14 < t < .70); base(p, 0, lerp(RL, V3(-12.5, -2.5, 9), sh), lerp(RR, V3(12.5, -2.5, 9), sh)); mouth(p, 1.55 * (1 - sh) + .06 * abs(chew), -.1, .75 * sh); q = 1.62 * bump(t, .08, .80) ** .3 if .08 < t < .80 else 0.
    cheeks(p, 1 + .55 * min(q, 1) + .16 * chew + .16 * ramp(t, .8, 1.1), 1 + .55 * min(q, 1) - .16 * chew + .16 * ramp(t, .8, 1.1)); p.rot('head', -13 * (1 - sh) + 12 * g - 4 * ramp(t, .8, 1.1), 0, 3 * chew); N.eyes(p, -20 * (1 - sh) - 24 * ramp(t, .60, .85), 0, 4 * sh, 0, 1.2 * (1 - sh) - .9 * ramp(t, .6, .9)); N.brows(p, K, .7 * ramp(t, .6, .85)); N.fire(p, t, 2, 1., .06 * g); p.move('root', y=-.7 * g)


f.clip('swallow', 1.1, fn=swallow, events=dict(eat=.12), follow=FO)


def sick(p, t, u):                                                                                                                # Nova does not burp. Nova
    b = bump(u, .34, .72); up = ramp(u, .10, .36) * (1 - ramp(u, .36, .48)); w = wave(u, 1); base(p, u, V3(-9.2, 6.2 + .5 * w, 12.0), V3(8.6, -8.4 - .5 * w + 1.2 * up, 11.5), (-34, 82, -34), (-66, -74, 8), .6, (.25, .32, .1), (.30, .40, .3))
    p.rot('head', 7 - 12 * up + 13 * b, 7 * wave(u, 1, .1), -9 + 4 * w); mouth(p, .05 + .62 * b, -.25 * up, .55 + .3 * up - .3 * b); cheeks(p, 1.20 + .38 * up - .10 * b, 1.16 + .42 * up - .10 * b); [p.rot('eye' + q, 13 * np.sin(TAU * u + s), 15 * np.cos(TAU * u + s), 0) for s, q in ((0, 'L'), (2.4, 'R'))]; p.rot('lidL', 30 + 12 * w); p.rot('lidR', 12 - 12 * w); [p.rot('brow' + q, 0, 0, -s * 24) for s, q in ((-1, 'L'), (1, 'R'))]; N.brows(p, K, .5 + .5 * up); N.fire(p, u, 2, 1.3, -.13); p.size('root', 1 + .025 * up); p.rot('crown', 0, 0, -10)


f.clip('sick', 1.7, loop=True, fn=sick, follow=FO)


def burst(p, t, u):                                                                                                               # too much of everything
    k = ramp(t, .0, 1.55); s = np.sin(t * TAU * (5 + 5 * k)); e = ramp(t, 1.62, 1.98); q = min(k * 3, 1); base(p, 0, lerp(RL, V3(-17, 7, 7), q) + V3(0, .5 * s, 0), lerp(RR, V3(17, 7, 7), q) - V3(0, .5 * s, 0), lerp(V3(*ML), V3(-80, 20, -20), q), lerp(V3(*MR), V3(-80, -20, 20), q), 0.); p.size('root', max(.004, (1 + .24 * k * k + .018 * s * k) * (1 - e))); p.rot('root', 0, 0, 500 * e * e); p.move('root', x=.22 * s * k)
    cheeks(p, 1.25 + .45 * k * (1 - ramp(t, 1.30, 1.5)) + .05 * s); o = ramp(t, 1.30, 1.55); mouth(p, .06 + 1.2 * o, 0, .9 * (1 - o)); N.eyes(p, -28 * k, 0, 0, 0, -1.3); N.brows(p, K, .5 + .7 * k); N.fire(p, t, 6, 2.2, .34 * k); p.move('crown', y=5. * o); curl(p, 'L', .1 * (1 - k)); curl(p, 'R', .1 * (1 - k))


f.clip('burst', 2.4, fn=burst, events=dict(burst=1.60), follow=FO)


def spawn(p, t, u): k = key(t, (0, .30), (.62, 1.07, 'out'), (.90, 1)); q = ramp(t, .05, .62); o = bump(t, .20, 1.15) ** .6 if .20 < t < 1.15 else 0.; base(p, 0, lerp(V3(-6, -6, 8), RL, q) + V3(-1.5, 3, 0) * o, lerp(V3(6, -6, 8), RR, q) + V3(1.5, 3, 0) * o); p.size('root', k); mouth(p, .16 + .95 * o); N.eyes(p, 70 * (1 - q), 0, 0, 0, 1.2 * o + .5); N.fire(p, t, 4, 1.5, .25 * o); curl(p, 'L', -.05, 0, 0); curl(p, 'R', -.05, 0, 0)


f.clip('spawn', 1.2, fn=spawn, events=dict(flash=.30), follow=FO)
f.clip('hurt', .28, fn=lambda p, t, u: (base(p, 0), p.rot('head', -8 * hit(u), -8 * hit(u), 8 * hit(u)), mouth(p, .16 + .5 * hit(u)), N.eyes(p, 4 + 60 * hit(u), 0, 0, 0, .5 + .6 * hit(u)), N.fire(p, 0, 2, 1., -.10 * hit(u)), cheeks(p, 1 + .2 * hit(u))), follow=FO)


def stun(p, t, u): w = wave(u, 1); base(p, u, V3(-12.5, 3 + .8 * w, 9), V3(14, -9 - .8 * w, 7), (-70, 50, 20), (30, -20, 0), 1., (.4, .5, .3), (.35, .5, .3)); p.rot('head', 6, 7 * w, 11 * wave(u, 1, .25)); mouth(p, .34, 0, .3); [p.rot('eye' + q, 18 * np.sin(TAU * u * 2 + s), 18 * np.cos(TAU * u * 2 + s), 0) for s, q in ((0, 'L'), (2, 'R'))]; [p.rot('lid' + q, 26) for q in 'LR']; [p.rot('brow' + q, 0, 0, -s * 18) for s, q in ((-1, 'L'), (1, 'R'))]; N.fire(p, u, 3, 1.4, -.12)


f.clip('stun', 2.0, loop=True, fn=stun, follow=FO)


def taunt(p, t, u): b = bump(t, .10, 1.45) ** .4 if .10 < t < 1.45 else 0.; s = np.sin(t * 30); base(p, 0, lerp(RL, V3(-15, 1, 8), b), lerp(RR, V3(15, 1, 8), b), lerp(V3(*ML), V3(-84, 14, -14), b), lerp(V3(*MR), V3(-84, -14, 14), b)); p.rot('head', -12 * b + 1.6 * s * b, 0, 5 * np.sin(t * 5) * b); mouth(p, .16 + b * (.62 + .18 * s), .3 * b); N.eyes(p, 4 + 40 * b, 0, 0, 0, .55 - .9 * b); N.brows(p, K, .8 * b); cheeks(p, 1.04 + .12 * b); N.fire(p, t, 4, 1.5, .10 * b); p.move('root', y=.35 * s * b)


f.clip('taunt', 1.5, fn=taunt, follow=FO)


def die(p, t, u): k = ramp(t, 0, .45); e = ramp(t, .55, 1.0); base(p, 0, lerp(RL, V3(-17, 5, 7), k), lerp(RR, V3(17, 5, 7), k)); p.size('root', max(.004, (1 + .2 * k) * (1 - e))); p.rot('root', 0, 0, 400 * e * e); mouth(p, .16 + 1. * k); N.eyes(p, -26 * k, 0, 0, 0, -1.2 * k); N.brows(p, K, k); N.fire(p, t, 5, 2., .3 * k)


f.clip('die', 1.4, fn=die, events=dict(burst=.55), follow=FO)
f.hit('head', 'sphere', .60 * K, (0, .02 * K, .02 * K)); f.hit('jaw', 'sphere', .30 * K, (0, -.20 * K, .10 * K)); f.hit('crown', 'sphere', 2.6, (0, 1.4, 0), 'weak')
f.hit('hair0', 'sphere', .40 * K, (0, .42 * K, 0)); [f.hit('haira' + q, 'sphere', .40 * K, (s * .34 * K, .12 * K, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; [f.hit('hairb' + q, 'sphere', .40 * K, (s * .26 * K, -.28 * K, 0)) for s, q in ((-1, 'L'), (1, 'R'))]
for q, s in (('L', -1), ('R', 1)): f.hit('hand' + q, 'box', (.46 * HK, .26 * HK, 1.12 * HK), (0, 0, .24 * HK)); f.hit('fin' + q, 'box', (.40 * HK, .20 * HK, .62 * HK), (s * .01 * HK, 0, .28 * HK)); f.hit('idx' + q, 'box', (.18 * HK, .20 * HK, .66 * HK), (0, 0, .30 * HK)); f.hit('thb' + q, 'box', (.26 * HK, .20 * HK, .52 * HK), (-s * .08 * HK, 0, .22 * HK))
f.point('mouth', 'head', tuple(h(0, -.27, .46)), model=True); f.point('crown', 'crown', tuple(cr((0, .3, 0))), model=True)
for n_, s in (('eye1', -1), ('eye2', 1)): f.point(n_, 'head', tuple(h(s * .232, .105, .60)), model=True)
for q, s in (('L', -1), ('R', 1)): f.point('hand' + q, 'hand' + q, tuple(HL * (-s, 1, 1) + (0, -.6, .35 * HK)), model=True)

if __name__ == '__main__': f.main()
