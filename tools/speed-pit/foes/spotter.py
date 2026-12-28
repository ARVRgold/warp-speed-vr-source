"""SPOTTER: a theater searchlight that has seen better shows. One bulb of an eye, barn doors for lashes, two rotors for ears, a bow tie, one eyebrow, and an opinion about you.
Drifts like a waiter, looks down its nose; when it has found somebody every flap flies open. Weak: the lamp in its red ring. Clip `dark` is its idle after the lamp has gone out."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403

f = Foe('spotter', 'SPOTTER', 'It has seen better. It says so.', floor=FLOOR, size=.8, radius=.34, height=.82, tex=1024, pen=.0045, accent='#ffe45a', stats=dict(hp=60, speed=2.6), stride=1.4, aim='body', aimLimit=(60, 40), outline=.75, pitch=6, ground=False)
Y, RD = .42, .185                                                                                                                 # middle and radius of the drum
f.bone('root', None, (0, Y, 0)); f.bone('body', 'root', (0, Y, 0)); f.bone('brow', 'body', (0, Y + .24, .19)); f.bone('dead', 'body', (0, Y, .10)); f.bone('yoke', 'body', (0, Y, -.02)); f.bone('tie', 'yoke', (0, .165, .06))
for n, a, x, y in (('doorT', None, 0, RD), ('doorB', None, 0, -RD), ('doorL', None, -RD, 0), ('doorR', None, RD, 0)): f.bone(n, 'body', (x * 1.02, Y + y * 1.02, .135))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('ear' + q, 'body', (s * .12, Y + .15, -.05)); f.bone('rot' + q, 'ear' + q, (s * .325, .700, -.05))
for i, c in enumerate([(0, Y - .02, -.19), (0, .30, -.27), (.02, .17, -.29), (.03, .07, -.27)]): f.bone('cable%d' % i, 'body' if not i else 'cable%d' % (i - 1), c)

Z = look(V3(0, 0, 1))
f.add('drum', turned([(0, -.185), (.060, -.180), (.115, -.155), (.150, -.115), (.158, -.10), (.150, -.092), (.166, -.075), (.170, -.052), (.158, -.044), (.174, -.028), (.176, -.004), (.166, .004), (.182, .020), (.186, .075), (.186, .112)], 22, zones=['dome'] * 3 + ['drum'] * 9 + ['drum', 'drum']).at((0, Y, 0), R=Z), 'drum', 'body')
f.add('mouthS', turned([(0, .03), (.150, .06), (.160, .128), (.200, .128), (.207, .118), (.207, .098), (.186, .090)], 22, zones=['pit', 'hot', 'hot', 'hot', 'hot', 'hot']).at((0, Y, 0), R=Z), 'hot', 'body', contact=.2)
f.eye('eye', (0, Y, .072), .158, 'body', deg=(0, 0, 0), flat=.52, white='#fff3a0', iris='#ff4a1a', pupil=.30, irisr=.50, ring='#6a1020', lid='#12a3a0', lidopen=14, lidtilt=0, glow=.9, both=False, n=18, dens=1.3)
f.add('deadG', globe((0, Y, .075), (.140, .140, .045), 12, 6), 'dead', 'dead', line=.6, contact=0)
f.add('bolts', same([globe((np.sin(a) * .205, Y + np.cos(a) * .205, .112), .016, 6, 4) for a in np.arange(8) / 8 * TAU + .39]), 'brass', 'body', line=.5, contact=.4)


# ---- barn doors: four flaps on hinges; on a searchlight they are blinkers, on this one they are lashes
def door(w0, w1, h): return plate([(-w0, 0), (-w1, h * .92), (-w1 * .86, h), (w1 * .86, h), (w1, h * .92), (w0, 0)], .013, .004)              # noqa: E302,E704


f.add('doorT', merge(door(.115, .185, .165).at((0, Y + RD * 1.05, .135), deg=(38, 0, 0)), rounded((.10, .022, .026), .006, None, (0, Y + RD * 1.03, .130)).zoned('brass')), 'flap', 'doorT', line=.8)
f.add('doorB', merge(door(.115, .165, .120).at((0, Y - RD * 1.05, .135), deg=(142, 0, 0)), rounded((.10, .022, .026), .006, None, (0, Y - RD * 1.03, .130)).zoned('brass')), 'flap', 'doorB', line=.8)
f.add('doorL', merge(door(.105, .145, .110).at(deg=(0, 0, 90)).at((-RD * 1.05, Y, .135), deg=(0, 42, 0)), rounded((.022, .09, .026), .006, None, (-RD * 1.03, Y, .130)).zoned('brass')), 'flap', 'doorL', line=.8); f.mirror('doorL')
S = Sculpt(res=.006, zone='brow', bone='brow')                                                                                    # the eyebrow does most of the acting
S.add(tube([(-.150, Y + .212, .205), (-.085, Y + .262, .236), (.010, Y + .270, .242), (.090, Y + .238, .226), (.160, Y + .196, .196)], [.013, .029, .034, .026, .010], 9)); f.sculpt('brow', S, tris=240, weights='brow')

# ---- yoke, clamp, bow tie
f.add('yoke', pipe([(-.205, Y, -.02), (-.212, Y - .08, -.02), (-.180, .215, -.02), (-.090, .165, -.015), (0, .155, -.01), (.090, .165, -.015), (.180, .215, -.02), (.212, Y - .08, -.02), (.205, Y, -.02)], .018, 6, 17, flat=1.7, up=(0, 0, 1), cap='flat'), 'steel', 'yoke', line=.8)
f.add('knobL', turned([(0, 0), (.036, 0), (.040, .012), (.036, .026), (.018, .030), (.016, .040), (0, .043)], 9, shape=lambda a, y: 1 + .10 * np.cos(a * 3) * (y < .028)).at((-.208, Y, -.02), R=look(V3(-1, 0, 0))), 'brass', 'yoke', line=.7); f.mirror('knobL')
f.add('clamp', pipe([(0, .150, -.01), (0, .110, -.01), (0, .070, -.035), (0, .030, -.025), (0, .014, .012), (0, .032, .045)], [.024, .024, .022, .021, .020, .017], 7, 9, flat=1.3), 'steel', 'yoke', line=.8)
f.add('screw', merge(pipe([(0, .066, .050), (0, .046, .012)], .009, 6, 2, cap='flat'), rounded((.060, .016, .012), .005, (40, 0, 0), (0, .070, .056))), 'brass', 'yoke', line=.6)
S = Sculpt(res=.0055, zone='tie', bone='tie'); S.pair(ell((-.056, .172, .055), (.056, .042, .024), (0, 0, 8)), .012).add(ball((0, .170, .065), .021), .006, 'knot').cut(ell((-.108, .172, .070), (.016, .030, .03)), .008).cut(ell((.108, .172, .070), (.016, .030, .03)), .008); f.sculpt('tie', S, tris=330, weights='tie', line=.8)

# ---- ears: two fans in rings, held up by brass arms
AX = V3(-.30, .95, .10); AX /= np.linalg.norm(AX); RT = look(AX); HB = V3(-.325, .700, -.05)
f.add('armL', pipe([(-.10, Y + .13, -.05), (-.20, Y + .17, -.05), (-.29, .640, -.05), HB - AX * .02], [.022, .018, .017, .022], 6, 6, cap='flat'), 'brass', 'earL', line=.7); f.add('ringL', ring(HB, .160, .0125, 20, 6, sq=.45).at(-HB, deg=(0, 0, 0)).at(HB, R=RT), 'guard', 'earL', line=.8, contact=0)
f.add('spokesL', same([pipe([HB - AX * .012 + RT @ V3(np.sin(a) * .02, 0, np.cos(a) * .02), HB - AX * .008 + RT @ V3(np.sin(a) * .155, 0, np.cos(a) * .155)], .0058, 4, 2, cap='flat') for a in np.arange(3) / 3 * TAU]), 'guard', 'earL', line=.4, contact=0)
f.add('hubL', turned([(0, -.02), (.030, -.018), (.034, .006), (.024, .026), (.010, .040), (0, .046)], 9).at(HB, R=RT), 'hub', 'rotL', line=.6)
bl = plate([(.012, .014), (.060, .040), (.128, .036), (.140, .012), (.120, -.022), (.050, -.020), (.012, -.012)], .008, .0025).at(deg=(90, 0, 0)).at(deg=(16, 0, 0)); f.add('bladesL', same([bl.at((0, .014, 0), deg=(0, d, 0)).at(HB, R=RT) for d in (0, 120, 240)]), 'blade', 'rotL', line=.6, contact=0)
f.mirror('armL', 'ringL', 'spokesL', 'hubL', 'bladesL')

# ---- the cable it was torn off with
f.add('cable', pipe([(0, Y - .02, -.165), (0, .345, -.235), (.005, .26, -.285), (.02, .17, -.29), (.03, .10, -.275)], .0135, 6, 13, cap='flat'), 'cable', Chain(['cable0', 'cable1', 'cable2', 'cable3'], (.03, .0, -.26)), line=.7, wobble=lambda V: .5 * ss(.3, .1, V[:, 1]))
f.add('plug', merge(turned([(0, .055), (.018, .052), (.030, .034), (.032, 0), (0, 0)], 8), same([rounded((.010, .036, .014), .003, None, (x, -.016, 0)) for x in (-.014, .014)]).zoned('brass')).at((.031, .050, -.262), deg=(-14, 0, -6)), 'plug', 'cable3', line=.7)

f.coat('dome', '#12a3a0', shade='#174a78', hi='#a8fff0', shine=.25, grime=.1); f.coat('drum', '#18c4b8', shade='#1a5a8c', hi='#c4fff4', shine=.2, grime=.1); hot(f, 'pit', '#ff3a2a', solid=0, dots=.35, ao=0); hot(f, 'hot', shine=.4); f.coat('dead', '#3a3560', shade='#1a1536', hi='#8a86c8', shine=.6, grime=0); f.coat('brass', '#ffc23a', shade='#b0561a', shine=.45, grime=0)
f.coat('flap', '#2a2f6e', shade='#141238', hi='#7a86e0', shine=.08, grime=0, scuff=.5); f.coat('brow', '#2a1440', shade='#120822', hi='#8a5ac8', shine=.15, grime=0); f.coat('steel', '#b8c4dc', shade='#565a8c', shine=.4, grime=.1); f.coat('tie', '#ff3f9a', shade='#a0145a', grime=0); f.coat('knot', '#ff7ab8', shade='#a0145a', grime=0)
f.coat('guard', '#fff0c8', shade='#c08a6a', shine=.2, grime=0); f.coat('hub', '#ff3f9a', shade='#a0145a', shine=.4, grime=0); f.coat('blade', '#ff7ab8', shade='#b02a6a', grime=0); f.coat('cable', '#ff8a2a', shade='#a83a1a', grime=0); f.coat('plug', '#fff0c8', shade='#c08a6a', grime=0)
f.get('eye').contact = 0; q = f.coats_['lid']; q.ao = q.crease = 0; q.line = .3; f.coats_['eye'].shade = rgb('#ffc84a'); f.coats_['eye'].solid = .1


@f.under
def pattern(t):
    q = t.P - V3(0, Y, 0); a = np.arctan2(q[:, 0], q[:, 1]); d = t.at('drum'); t.fill(d * (q[:, 2] > .034) * (q[:, 2] < .050), '#fff0c8'); t.fill(d * (q[:, 2] > .076) * (q[:, 2] < .092), '#fff0c8')
    for z0, z1 in ((-.128, -.095), (-.082, -.048), (-.034, 0)): t.fill(d * t.edge(np.abs(q[:, 2] - (z0 + z1) / 2) - .006) * (np.abs(np.mod(a * 10 / TAU, 1) - .5) < .30), '#0e3a5c')                 # vents
    t.fill(t.at('dome') * t.edge(np.hypot(q[:, 0], q[:, 1]) - .034), '#ffc23a')
    b = t.at('flap'); zz = np.hypot(q[:, 0], q[:, 1]); nn = (t.N * (V3(0, Y, .45) - t.P)).sum(1); t.fill(b * (nn > .02), '#ffe6a0'); t.fill(b * (nn > .02) * (zz > .322), '#ff9a2a'); t.fill(b * (nn <= .02) * (zz > .315), '#ff9a2a')
    y = t.at('cable'); t.fill(y * t.bands(t.P[:, 1] + t.P[:, 2] * .6 + .012 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2] + .27)), .06, .4), '#fff0c8')


@f.over
def ink(t):
    t.decal((0, Y, .155), (0, 0, 1), .30, lambda cv: [cv.brush([(np.cos(a) * r0, np.sin(a) * r0), (np.cos(a) * 46, np.sin(a) * 46)], 1.6, '#ffae2a') for a, r0 in [(k / 24 * TAU, 34 + 5 * (k % 2)) for k in range(24)]], on='eye', depth=.4)
    t.decal((0, Y, .12), (0, 0, 1), .28, lambda cv: (cv.brush([(-4, 44), (6, 14), (-8, -4), (4, -44)], 3.4, '#c8d0ff'), cv.brush([(6, 14), (40, 26)], 2.6, '#c8d0ff'), cv.brush([(-8, -4), (-44, 4)], 2.8, '#c8d0ff'), cv.brush([(-8, -4), (28, -30)], 2.2, '#c8d0ff'), cv.brush([(-12, 0), (-4, 10), (2, 0), (8, 10), (14, 0)], 3, '#ff5a3a')), on='dead', depth=.4)
    for s in (-1, 1): t.stroke([(s * .02, .172, .08), (s * .07, .188, .078)], .0024, '#a0145a', on='tie'); t.stroke([(s * .02, .168, .08), (s * .07, .156, .078)], .0024, '#a0145a', on='tie')
    for i in range(5): x = -.11 + .055 * i; t.stroke([(x, Y + .236 + .014 * (1 - abs(i - 2) / 2), .255), (x + .02, Y + .266 + .014 * (1 - abs(i - 2) / 2), .262)], .003, '#8a5ac8', on='brow', depth=.05)


# ---- moves
FO = [(['cable1', 'cable2', 'cable3'], 2.4, .2), (['tie'], 6., .3), (['yoke'], 3.2, .28, .6)]; AXR = AX * (-1, 1, 1)
def spin_(p, deg): p.turn('rotL', about(AX, deg)); p.turn('rotR', about(AXR, -deg)); return p                                      # noqa: E302,E704
def doors(p, k, top=None): t = k if top is None else top; p.rot('doorT', -46 * t); p.rot('doorB', 40 * k); p.rot('doorL', 0, -44 * k); p.rot('doorR', 0, 44 * k); return p     # noqa: E302,E704  k = 1: flung open; < 0: narrowed
def brow(p, up=0., tilt=-9.): p.move('brow', y=up, z=.012 * (up > .02)); p.rot('brow', 0, 0, tilt); return p                       # noqa: E302,E704


def hover(p, t, u, T, turns): spin_(p, 360 * turns * u); p.move('root', y=.022 * wave(u, 1), x=.010 * wave(u, 1, .3)); p.move('dead', z=-.05); p.size('dead', .5); return p


f.clip('idle', 1.8, loop=True, fn=lambda p, t, u: doors(brow(hover(p, t, u, 1.8, 5), .012 + .014 * bump(u, .5, .8), -10 - 6 * bump(u, .5, .8)), .04 * wave(u, 1, .2)).rot('body', -9 + 2 * wave(u, 1, .2), 7 * wave(u, 1, .1), 3 * wave(u, 1, .4)).rot('lid', 40 * bump(u, .30, .37) + 6), follow=FO)
def fly(p, t, u): doors(brow(hover(p, t, u, 1.2, 4), .006, -12), -.10 + .10 * wave(u, 2)).rot('body', 20 + 3 * wave(u, 1, .2), 0, 4 * wave(u, 1, .3)).rot('lid', 8); [p.rot('ear' + q, 14, 0, s * 4 * wave(u, 1)) for q, s in (('L', -1), ('R', 1))]      # noqa: E302,E704
f.clip('move', 1.2, loop=True, fn=fly, follow=FO); f.clip('fly', 1.2, loop=True, fn=fly, follow=FO)


def search(p, t, u):
    y = 34 * np.clip(1.5 * wave(u, 1), -1, 1); doors(brow(hover(p, t, u, 2.4, 7), .010 + .03 * abs(wave(u, 1, .25)) ** 4, -8 + 14 * wave(u, 1, .1)), -.32, -.12).rot('body', 16 + 10 * wave(u, 2, .1), y, 8 * wave(u, 1, -.2)).rot('eye', 0, 14 * wave(u, 1, .1)); p.rot('lid', 14 + 30 * bump(u, .46, .52))


f.clip('search', 2.4, loop=True, fn=search, follow=FO)


def lock(p, t, u):
    k = key(t, (0, 0), (.10, -.5, 'out'), (.24, 1.15, 'back'), (.38, 1), (.6, 1)); hover(p, t, u, .6, 2); doors(p, 1.0 * max(k, -.5)); brow(p, .055 * max(k, 0), -10 - 14 * max(k, 0)); p.rot('body', -9 + 14 * k, 0, tremble(t, .28, .34, .6, 11) * 5); p.size('eye', 1 + .10 * max(k, 0)); p.rot('lid', key(t, (0, 6), (.10, 40), (.2, -40))); p.move('root', y=.06 * max(k, 0), z=.05 * k); p.squash('body', 1 + .08 * k); [p.rot('ear' + q, 0, 0, s * 24 * max(k, 0)) for q, s in (('L', -1), ('R', 1))]


f.clip('lock', .6, fn=lock, events=dict(open=.22), follow=FO)
def dead(p): gone(p, 'eye', 'lid'); return p.move('dead', z=.02)                                                          # noqa: E302,E704


def lampout(p, t, u):
    p.sk; hover(p, t, u, .8, 2); k = key(t, (0, 0), (.08, 1, 'out'), (.34, .4), (.8, 0)); doors(p, key(t, (0, 0), (.08, 1.3, 'out'), (.4, -.9, 'bounce'), (.8, -.55)), None); brow(p, .07 * k, 26 * ramp(t, .1, .5)); p.rot('body', -9 - 34 * k + 26 * ramp(t, .4, .75), 16 * np.sin(t * 40) * k, 10 * k)
    if t < .12: g = key(t, (0, 1), (.09, 1.45, 'out')); p.size('eye', g); p.rot('lid', -40)
    else: p.size('dead', 1); dead(p)


def dark(p, t, u): hover(p, t, u, 1.6, 4); p.size('dead', 1); dead(p); doors(p, -.55 + .06 * wave(u, 2), -.75); brow(p, .0, 26 + 4 * wave(u, 1)); p.rot('body', 17 + 6 * wave(u, 1), 22 * wave(u, 1, .2), 8 * wave(u, 2)); p.move('root', x=.05 * wave(u, 1, .1))


f.clip('lampout', .8, fn=lampout, events=dict(shut=.10), follow=FO); f.clip('dark', 1.6, loop=True, fn=dark, follow=FO)
f.clip('spawn', .9, fn=lambda p, t, u: (hover(p, t, u, .9, 5), doors(p, key(t, (0, -1), (.45, -1), (.62, .7, 'back'), (.9, 0))), brow(p, key(t, (0, -.03), (.5, -.03), (.65, .05, 'back'), (.9, .012)), -10), p.move('root', y=key(t, (0, -.9), (.45, .12, 'out'), (.9, 0))), p.rot('body', key(t, (0, 40), (.45, -30, 'ease'), (.9, -9)), 360 * ramp(t, .0, .55)), p.rot('lid', key(t, (0, 80), (.5, 80), (.6, -20, 'back'), (.9, 6)))), events=dict(open=.55), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (hover(p, t, 0, 1, 0), spin_(p, 150 * u), doors(p, .6 * hit(u)), brow(p, .012 + .05 * hit(u), -10 + 24 * hit(u)), p.rot('body', -9 - 28 * hit(u), 0, 22 * hit(u)), p.rot('lid', 6 - 40 * hit(u)), p.size('eye', 1 - .15 * hit(u))), follow=FO)
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: doors(brow(hover(p, t, u, 1.4, 2), .01 + .02 * wave(u, 2), 20 * wave(u, 1)), .3 * wave(u, 2)).rot('body', 16 * wave(u), 14 * wave(u, 1, .1), 22 * wave(u, 1, .25)).rot('eye', 22 * wave(u, 2), 22 * wave(u, 2, .25)).rot('lid', 26), follow=FO)
f.clip('taunt', 1.4, fn=lambda p, t, u: (hover(p, t, u, 1.4, 4), doors(p, .5 * bump(u, .5, .75)), brow(p, .012 + .05 * bump(u, .1, .9), -10 - 16 * bump(u, .1, .9)), p.rot('body', key(t, (0, -9), (.35, -36, 'back'), (.9, -36), (1.4, -9)), key(t, (0, 0), (.35, 0), (.6, 62, 'back'), (1.0, 62), (1.4, 0)), -8 * bump(u, .1, .9)), p.rot('lid', 6 + 26 * bump(u, .08, .95)), p.rot('tie', 0, 0, 26 * np.sin(t * 26) * bump(u, .4, .8))), follow=FO)


def die(p, t, u):
    hover(p, t, 0, 1, 0); spin_(p, 900 * u ** .5); k = ramp(t, .1, .5); p.rot('body', key(t, (0, -9), (.12, -46, 'out'), (1.1, 96, 'ease')), 300 * ramp(t, .1, 1.0), 40 * k); doors(p, key(t, (0, 0), (.1, 1.4, 'out'), (.4, -.6, 'bounce'), (1.1, .4))); brow(p, .10 * bump(t, .05, .6) + .02, -10 + 60 * k); [p.rot('ear' + q, 0, 0, -s * 60 * k) for q, s in (('L', -1), ('R', 1))]
    if t < .14: p.size('eye', 1 + .5 * t / .14)
    else: p.size('dead', 1); dead(p)


f.clip('die', 1.1, fn=die, events=dict(land=1.0), follow=FO)
f.hit('body', 'capsule', (.20, .36), (0, 0, -.03)); f.hit('body', 'sphere', .22, (0, 0, .13), 'weak'); f.hit('rotL', 'box', (.36, .16, .36), (0, -.04, 0)); f.hit('rotR', 'box', (.36, .16, .36), (0, -.04, 0)); f.hit('yoke', 'box', (.34, .34, .20), (0, -.24, .02)); f.hit('cable2', 'capsule', (.07, .3), (0, .03, 0))
f.point('mouth', 'body', (0, Y, .20), model=True); f.point('lamp', 'body', (0, Y, .17), model=True); f.point('weak', 'body', (0, Y, .15), model=True)

if __name__ == '__main__': f.main()
