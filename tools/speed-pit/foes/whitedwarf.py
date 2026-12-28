"""SUPER NOVA, boss of floor 6, act three: what is left of a star. Sixty centimeters of rage, most of it head. She has legs after all, she never wanted anybody to know.
THE ECHO still glows in her belly. How does one catch that? She comes to you to complain, and then two hands are quicker."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _nova import *                                                                                                               # noqa: F401,F403
import _nova as N

f = Foe('whitedwarf', 'SUPER NOVA', 'Sixty centimeters. Do not mention it.', floor=FLOOR, size=.62, radius=.22, height=.62, tex=1024, pen=.0024, accent='#8ae8ff', stats=dict(hp=60, speed=7.), stride=.5, aim='head', aimLimit=(50, 30), outline=.55, pitch=5, ground=False)
K = .205; O = V3(0, .085, 0)
f.bone('root', None, (0, -.06, 0)); f.bone('hips', 'root', (0, -.125, 0)); f.bone('chest', 'root', (0, -.075, 0)); h = N.bones(f, K, O, parent='chest', cheeks=True); f.bone('skirt', 'hips', (0, -.135, 0)); f.bone('echo', 'hips', (0, -.112, .045))
SL, EL, HL = V3(-.046, -.040, .0), V3(-.104, -.088, .006), V3(-.122, -.060, .078); LG = [V3(-.027, -.150, 0), V3(-.031, -.196, .010), V3(-.033, -.238, 0)]
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', SL * m); f.bone('fore' + q, 'arm' + q, EL * m)
    for n_, p_, c in (('leg', 'hips', LG[0]), ('shin', 'leg' + q, LG[1]), ('foot', 'shin' + q, LG[2])): f.bone(n_ + q, p_, c * m)
CA = h(.13, .77, .14); CT = rot((12, 0, -17)); f.bone('crown', 'head', CA)
STAR = ((0, 1.30, .27), (36, 1.00, .21), (72, 1.26, .26), (108, .96, .20), (144, 1.12, .24))
N.head(f, K, O, tris=1350, hairtris=190, n=11, look='dwarf', star=STAR, spikes=(6, 6), lashes=4, teethn=6, ears=False, cheeks=True, soft=.06, ms=1.25)
cr = N.crown(f, CA, CT, .118, n=4)

# ---- the rest of her
S = Sculpt(res=.0042, zone='gown', bone='chest'); S.add(cone((0, -.030, -.004), (0, -.080, 0), .026, .034)).add(ell((0, -.112, .006), (.056, .046, .052)), .022, 'gown', 'hips'); f.sculpt('body', S, tris=330, weights=Soft(.025), contact=.4)
f.add('hem', sheet(lambda u, v: (lambda a, L: np.stack([np.sin(a) * (.046 + .074 * L), -.128 - .030 * L, .004 + np.cos(a) * (.044 + .072 * L)], 1))(TAU * u, v * (1 + .42 * (1 - np.abs(np.mod(u * 8, 1) * 2 - 1)) * v)), 24, 2, .004, close_u=True, zones=('lining', 'gown')), 'gown', 'skirt', contact=0, line=.8)
f.add('echo', globe((0, -.108, .046), (.034, .034, .022), 14, 7), 'echo', 'echo', contact=0, line=.8)
f.add('armL', pipe([SL + (.012, .004, 0), lerp(SL, EL, .4), lerp(SL, EL, .8)], [.0135, .012, .0115], 6, 3, cap='flat'), 'skin', 'armL', contact=0, line=.8); f.mirror('armL')
f.add('gloveL', pipe([lerp(SL, EL, .55), lerp(SL, EL, .62), EL, lerp(EL, HL, .5), lerp(EL, HL, .8), HL + (0, 0, .006)], [.021, .0225, .0165, .0185, .0145, .0150], 7, 7, cap='flat'), 'glove', Chain(['armL', 'foreL', 'handL'], tuple(HL + (0, 0, .05)), .4), contact=.2, line=.8); f.mirror('gloveL')          # they were made for a larger lady
N.hand5(f, HL, .088, 'glove', n=3, sides=5, rows=5, tris=100, fat=1.35, simple=True, line=.8)
f.add('legL', pipe([LG[0] + (0, .02, 0), LG[0], LG[1], LG[2] + (0, .004, 0)], [.0165, .0165, .0145, .0125], 7, 7, cap='flat'), 'sock', Chain(['legL', 'shinL'], tuple(LG[2]), .35), contact=0, line=.8); f.mirror('legL')
f.add('shoeL', merge(globe(LG[2] + (0, -.008, .014), (.0185, .0150, .0330), 9, 6), horn(LG[2] + (0, -.004, -.012), LG[2] + (0, -.034, -.016), .0075, (0, 0, 0), 5, 2, .9)), 'shoe', 'footL', contact=0, line=.8); f.mirror('shoeL')

f.coat('gown', '#5a4af8', shade='#2a1aa8', hi='#c8f0ff', shine=.35, glow=.45, dots=.7, ao=.3, **N0); f.coat('lining', '#8ae8ff', shade='#3a7aff', hi='#ffffff', glow=.8, ao=0, crease=0, **N0); f.coat('echo', '#7adfff', shade='#3a90ff', hi='#ffffff', glow=1., ao=0, crease=0, light=.2, shine=.7, **N0)
f.coat('glove', '#ff4aa8', shade='#a01a80', hi='#ffd0ea', shine=.55, glow=.30, ao=.3, **N0); f.coat('sock', '#ffffff', shade='#b0b8ff', glow=.45, ao=.2, **N0); f.coat('shoe', '#ffd84a', shade='#e0601a', hi='#fffbd0', shine=.8, glow=.5, ao=.2, **N0)


@f.under
def pattern(t):
    N.paint(t, f, K, O, 'dwarf', (), 1.25); P = t.P; e = np.hypot(P[:, 0], P[:, 1] + .108); m = t.at('echo')
    for lim, c in ((.0290, '#3a4af0'), (.0258, '#7adfff'), (.0225, '#ffd03a'), (.0190, '#7adfff'), (.0160, '#5a3af8'), (.0128, '#aef4ff'), (.0100, '#ff5ac8'), (.0062, '#ffffff')): t.fill(m * (P[:, 2] > .046) * t.edge(e - lim), c)   # the rings of the orb she swallowed
    t.fill(t.at('sock') * t.bands(P[:, 1], .020, .45), '#ff4aa8'); g = t.at('gown'); a = np.arctan2(P[:, 0], P[:, 2]); rr = np.hypot(P[:, 0], P[:, 2] - .004) + .003 * np.sin(a * 16); lo = P[:, 1] < -.126; t.fill(g * lo * t.edge(.092 - rr), '#8ae8ff'); t.fill(g * lo * t.edge(.116 - rr), '#ffffff')
    t.fill(g * (rr < .088) * t.edge(near(P, (0, -.10, 0), 90, 4) * .055 - .0045), '#c8f0ff')


@f.over
def ink_(t): N.ink(t, K, O, 'dwarf', mole=True)


# ================================================================================================ moves
RL, RR = V3(-.098, -.105, .060), V3(.098, -.105, .060); ML, MR = (30, 70, -40), (30, -70, 40)                                     # fists on the hips
FL, FR = V3(-.036, -.238, 0), V3(.036, -.238, 0)


def base(p, u=0., L=RL, R=RR, ml=ML, mr=MR, fl=FL, fr=FR, cl=.8, cr_=.8, k=1.):
    arms(p, L, R, ml, mr, (-1, -.1, -.5), (1, -.1, -.5)); curl(p, 'L', cl, None, .5); curl(p, 'R', cr_, None, .5); N.fire(p, u, 3, 1.3 * k)
    for q, at in (('L', fl), ('R', fr)): p.ik('leg' + q, 'shin' + q, 'foot' + q, V3(*at), (0, 0, 1), flat=False)
    return p


def shout(p, o, lid=-8., mad=1.4): N.mouth(p, o, .15); N.eyes(p, lid, 0, 0, 0, mad); return p


def idle(p, t, u):
    p.move('root', y=.010 * wave(u, 1)); p.rot('hips', 0, 6 * wave(u, 1), 3 * wave(u, 1)); tap = max(0, np.sin(TAU * u * 5)) * .014; base(p, u, fr=FR + V3(.012, .004 + tap, .022)); p.rot('footR', -22 * tap / .014, 14, 0); p.rot('head', 5, 8 * wave(u, 1, .2), 5 * wave(u, 1, .1)); shout(p, .06, 14 + 74 * max(bump(u, .55, .61), 0)); p.size('echo', 1 + .06 * wave(u, 2)); p.size('cheekL', 1.05); p.size('cheekR', 1.05)


f.clip('idle', 2.0, loop=True, fn=idle)


def run(p, t, u):                                                                                                                 # on nothing at all, and very fast
    a, b = TAU * u, TAU * u + np.pi; ft = lambda w: V3(0, -.205 + .040 * max(0, np.sin(w)), .062 * np.cos(w)); p.move('root', y=.012 * abs(np.sin(a))); p.rot('root', 20, 0, 0); p.rot('hips', 0, 12 * np.cos(a), 0); p.rot('chest', 4, -14 * np.cos(a), 0)                 # noqa: E731
    base(p, u, V3(-.095, -.075 + .030 * np.cos(b), .010 + .075 * np.cos(b)), V3(.095, -.075 + .030 * np.cos(a), .010 + .075 * np.cos(a)), (-60, 30, 0), (-60, -30, 0), FL * (1, 0, 0) + ft(a), FR * (1, 0, 0) + ft(b), 1., 1.); p.rot('footL', 30 * np.sin(a)); p.rot('footR', 30 * np.sin(b)); p.rot('head', -16, 5 * np.cos(a), 5 * np.sin(a)); shout(p, .42 + .12 * np.sin(a * 2), -4); p.rot('skirt', -30); p.size('hair0', 1, .92, 1); N.fire(p, u, 4, 1.4)


f.clip('run', .40, loop=True, fn=run); also(f, move='run')


def squeak(p, t, u):                                                                                                              # and ANOTHER thing!
    y = abs(np.sin(TAU * u * 3)); s = np.sin(TAU * u * 12); st = max(0, np.sin(TAU * u * 3)) ** .7; p.move('root', y=.012 * y); p.rot('root', 9, 0, 0); jab = .5 + .5 * np.sin(TAU * u * 3 + .6); base(p, u, V3(-.120, -.030 + .030 * y, .075), V3(.060, -.030 + .012 * jab, .110 + .038 * jab), (-70, 40, 20), (-8, -8, -70), FL + V3(-.008, .004, 0), FR + V3(.010, .046 * st, .030 * st), 1., .75)
    p.rot('finR', -40); p.rot('head', -10 + 6 * y, 9 * wave(u, 1), 8 * wave(u, 1, .2) + 1.2 * s); shout(p, .55 + .50 * y + .04 * s, -12 - 6 * y, 1.6); N.fire(p, u, 6, 1.4, .10 * y); p.size('echo', 1 + .22 * y); p.rot('crown', 0, 0, 8 * s); p.size('cheekL', 1.08); p.size('cheekR', 1.08)


f.clip('squeak', 1.2, loop=True, fn=squeak)


def dodge(p, t, u): k = bump(u, 0, 1); a = 360 * ramp(u, .05, .80); p.move('root', x=.16 * k, y=.10 * k); p.rot('root', 0, a, -22 * k); base(p, u, lerp(RL, V3(-.10, .035, .05), k), lerp(RR, V3(.10, .035, .05), k), fl=FL + V3(0, .055, -.02) * k, fr=FR + V3(0, .055, .03) * k, cl=.8 - .8 * k, cr_=.8 - .8 * k); shout(p, .06 + .3 * k, 14 + 24 * k, 1. - .6 * k); N.mouth(p, 0, .5 * k); p.size('root', 1 - .10 * k, 1 + .16 * k, 1 - .10 * k); p.rot('skirt', 0, 0, 20 * k)


f.clip('dodge', .55, fn=dodge)


def caught(p, t, u):                                                                                                              # let! her! go!
    a = TAU * u * 2; s = np.sin(a); c = np.cos(a); z = np.sin(TAU * u * 3); p.rot('root', -8 + 5 * c, 13 * np.sin(TAU * u), 9 * z); base(p, u, V3(-.110 + .02 * c, -.020 + .050 * s, .085 + .035 * c), V3(.110 + .02 * c, -.020 - .050 * s, .085 - .035 * c), (-50 + 40 * s, 30, 0), (-50 - 40 * s, -30, 0), V3(-.034, -.200 + .024 * c, .015 + .072 * s), V3(.034, -.200 - .024 * c, .015 - .072 * s), .55, .55); p.rot('footL', -20 * s); p.rot('footR', 20 * s)
    p.rot('head', -10, 24 * np.sin(TAU * u * 2 + .5), 12 * z); shout(p, .85 + .2 * s, 40 + 44 * np.sin(TAU * u), 1.6); N.fire(p, u, 4, 2.); p.size('echo', 1.12 + .14 * np.sin(TAU * u * 4)); p.rot('skirt', 12 * s, 0, 8 * z); p.rot('crown', 0, 0, 14 * z)


f.clip('caught', 1.0, loop=True, fn=caught)


def give(p, t, u):                                                                                                                # fine. FINE.
    k = ramp(t, .25, .75); q = ramp(t, .75, 1.15); sh = np.sin(t * 40) * (1 - k); base(p, u, lerp(V3(-.10, -.02, .07), V3(-.052, -.108, .105), k) + V3(0, .02, .03) * q, lerp(V3(.10, -.02, .07), V3(.052, -.108, .105), k) + V3(0, .02, .03) * q, lerp(V3(-60, 20, 0), V3(-10, 20, 78), k), lerp(V3(-60, -20, 0), V3(-10, -20, -78), k), cl=.8 - .5 * k, cr_=.8 - .5 * k)
    p.rot('head', 14 * k, 30 * q, -8 * q + 4 * sh); N.mouth(p, .5 * (1 - k), -.2 * k, .6 * k); N.eyes(p, 14 + 30 * q, -18 * q, 0, 0, 1.4 - 2.2 * k); N.brows(p, K, .4 * k); p.move('echo', z=.030 * q); p.size('echo', 1 + .30 * q); N.fire(p, t, 2, 1., -.16 * k); p.size('cheekL', 1 + .2 * q); p.size('cheekR', 1 + .2 * q); p.move('root', y=-.012 * k)


f.clip('give', 1.4, fn=give, events=dict(give=1.15))


def spawn(p, t, u): k = key(t, (0, 0), (.30, 1.25, 'out'), (.46, .92), (.60, 1), (.8, 1)); e = ramp(t, .45, .8); base(p, u, lerp(V3(-.13, .02, .04), RL, e), lerp(V3(.13, .02, .04), RR, e), lerp(V3(-70, 20, 0), V3(*ML), e), lerp(V3(-70, -20, 0), V3(*MR), e), cl=.8 * e, cr_=.8 * e); p.size('root', max(.01, k)); p.rot('root', 0, 720 * (1 - ramp(t, 0, .42)), 0); shout(p, .06 + .9 * bump(t, .25, .75), 14 - 20 * (1 - e), 1.4)


f.clip('spawn', .8, fn=spawn, events=dict(pop=.22))
f.clip('hurt', .25, fn=lambda p, t, u: (base(p, 0), p.rot('root', -16 * hit(u), 14 * hit(u), 0), p.rot('head', -14 * hit(u), 0, 14 * hit(u)), shout(p, .06 + .8 * hit(u), 14 + 60 * hit(u), 1.4)))


def stun(p, t, u): base(p, u, V3(-.11, -.13 + .01 * wave(u, 1), .02), V3(.11, -.13 - .01 * wave(u, 1), .02), (40, 20, 0), (40, -20, 0), cl=.3, cr_=.3); p.rot('root', 0, 0, 8 * wave(u, 1)); p.rot('head', 10 * wave(u, 1, .25), 0, 16 * wave(u, 1)); N.mouth(p, .3, 0, .3); [p.rot('eye' + q, 22 * np.sin(TAU * u * 2 + s), 22 * np.cos(TAU * u * 2 + s), 0) for s, q in ((0, 'L'), (2, 'R'))]; [p.rot('lid' + q, 22) for q in 'LR']; [p.rot('brow' + q, 0, 0, -s * 18) for s, q in ((-1, 'L'), (1, 'R'))]


f.clip('stun', 1.4, loop=True, fn=stun)


def taunt(p, t, u): b = bump(t, .05, .98) ** .5 if .05 < t < .98 else 0.; s = np.sin(t * 38); base(p, u, lerp(RL, V3(-.125, .055, .035), b), lerp(RR, V3(.125, .055, .035), b), lerp(V3(*ML), V3(-90, 30, 30), b), lerp(V3(*MR), V3(-90, -30, -30), b), cl=.8 - .75 * b, cr_=.8 - .75 * b); p.rot('hips', 0, 0, 12 * s * b); p.rot('head', -4 * b, 0, -6 * s * b); N.mouth(p, .10 + .22 * b, .2 * b, .3 * b); p.move('tongue', z=.030 * b, y=-.004 * b) if 'tongue' in p.sk.names else None; N.eyes(p, 14 + 60 * b, 0, 0, 0, 1.4 - b); N.fire(p, t, 4, 1.5)


f.clip('taunt', 1.0, fn=taunt)


def die(p, t, u): k = key(t, (0, 0), (.30, 1, 'out'), (.42, 1), (.78, -1, 'in'), (1.0, -1)); a, b = max(k, 0), max(-k, 0); base(p, u, lerp(RL, V3(-.12, .04, .04), a), lerp(RR, V3(.12, .04, .04), a), cl=.1, cr_=.1); p.size('root', max(.01, (1 + .2 * a) * (1 - b))); p.rot('root', 0, 900 * b, 0); shout(p, .06 + 1.1 * a, -10, -1.2 * a)


f.clip('die', 1.0, fn=die, events=dict(pop=.44))
f.hit('head', 'sphere', .60 * K, (0, .50 * K, .08 * K)); f.hit('hair0', 'sphere', .42 * K, (0, .38 * K, 0)); [f.hit('haira' + q, 'sphere', .42 * K, (s * .48 * K, .14 * K, 0)) for s, q in ((-1, 'L'), (1, 'R'))]
f.hit('hips', 'box', (.21, .13, .20), (0, -.010, 0)); f.hit('chest', 'box', (.26, .10, .16), (0, 0, .03)); f.hit('hips', 'box', (.10, .13, .10), (0, -.090, .01))
f.point('mouth', 'head', tuple(h(0, -.24, .60)), model=True); f.point('echo', 'echo', (0, -.108, .070), model=True)

if __name__ == '__main__': f.main()
