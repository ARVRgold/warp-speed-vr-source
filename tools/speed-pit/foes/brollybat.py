"""BROLLY BAT: an umbrella that went feral. Hangs folded by its handle; opens into a painted grin that stops bullets; folds and spears."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('brollybat', 'BROLLY BAT', 'Brings its own bad weather.', floor=1, size=1.0, radius=.35, height=1.0, tex=1024, pen=.0050, accent='#ff4a1c', stats=dict(hp=40, speed=3.2), stride=1.8, stance='shaft rx18', aim='head', aimLimit=(70, 50), outline=.75, pitch=6, ground=False)
APEX, RS, TH = .80, .75, 55.                                                                                                      # canopy: a cap of a ball
f.bone('root', None, (0, .5, 0)); f.bone('shaft', 'root', (0, .5, 0)); f.bone('hook', 'shaft', (0, .12, 0)); f.bone('head', 'shaft', (0, .835, 0)); f.bone('jaw', 'head', (0, .868, .02)); f.bone('earL', 'head', (-.075, .965, 0)); f.bone('earR', 'head', (.075, .965, 0)); f.bone('crown', 'shaft', (0, APEX, 0))
cap = lambda ph, th, d=0.: np.stack([(RS - d) * np.sin(th) * np.sin(ph), APEX - RS + (RS - d) * np.cos(th), (RS - d) * np.sin(th) * np.cos(ph)], -1)                   # noqa: E731
RIB = [k * np.pi / 4 for k in range(8)]
for k, a in enumerate(RIB): f.bone('a%d' % k, 'crown', cap(a, .02)); f.bone('b%d' % k, 'a%d' % k, cap(a, np.radians(TH / 2)))


def canopy(u, v):
    x = np.mod(u * 8, 1); m = 1 - np.abs(2 * x - 1) ** 1.7; th = np.radians(TH) * (.04 + .96 * v) * (1 - .20 * m * v ** 2); q = cap(u * TAU, th); q[:, [0, 2]] *= (1 - .07 * m * v)[:, None]; q[:, 1] -= .035 * m * v; return q


def ribs(V):
    u = np.mod(np.arctan2(V[:, 0], V[:, 2]) / TAU * 8, 8); r = np.arccos(np.clip((V[:, 1] - APEX + RS) / np.maximum(np.linalg.norm(V - [0, APEX - RS, 0], axis=1), 1e-6), -1, 1)); s = ss(.42, .58, r / np.radians(TH)); w = {}
    for k in range(8): d = np.minimum(np.mod(u - k, 8), np.mod(k - u, 8)); g = np.clip(1 - d, 0, 1); w['a%d' % k] = g * (1 - s); w['b%d' % k] = g * s
    return w


f.add('canopy', sheet(canopy, 40, 7, .012, True, zones=('lining', 'cloth')), 'cloth', ribs, wobble=lambda V: .7 * ss(.2, .6, np.hypot(V[:, 0], V[:, 2])), contact=0)
f.add('ribs', same([wire(cap(np.full(5, a), np.radians(np.linspace(2, TH * 1.015, 5)), .014), .0075, 4, 7) for a in RIB]), 'steel', ribs, line=.5, contact=0)
f.add('tips', same([globe(cap(a, np.radians(TH * 1.02), .008), .017, 7, 5) for a in RIB]), 'steel', ribs, line=.7, contact=0)
f.add('shaft', pipe([(0, .10, 0), (0, .45, 0), (0, .83, 0)], .013, 7, 3), 'steel', 'shaft', line=.7, contact=0)
f.add('hub', turned([(0, .775), (.040, .775), (.046, .79), (.040, .812), (.020, .826), (0, .826)], 10), 'steel', 'crown', line=.7)
f.add('hook', pipe([(0, .20, 0), (0, .10, 0), (0, .045, .012), (0, .012, .055), (0, .022, .105), (0, .062, .125), (0, .088, .118)], [.021, .023, .025, .026, .026, .025, .020], 9, 15), 'wood', 'hook')

# ---- the head: pig nose, ears of cloth, the metal tip as a spike hairdo
S = Sculpt(res=.0055, zone='fur', bone='head')
S.add(ell((0, .915, -.005), (.118, .100, .098))).add(ell((0, .892, .080), (.060, .040, .040)), .03).pair(ell((-.070, .880, .050), (.046, .040, .044)), .03).add(ell((0, .846, .040), (.066, .030, .056)), .02, 'fur', 'jaw')
S.pair(ell((-.118, 1.010, -.012), (.052, .105, .022), (0, 0, 28)), .025, 'fur', 'earL').pair(ell((-.120, 1.012, .016), (.032, .078, .018), (0, 0, 28)), .008, 'earin', 'earL', op=1)
S.cut(ell((0, .866, .095), (.090, .017, .075), (6, 0, 0)), .008, 'mouth', 'head').pair(ell((-.020, .900, .122), (.0105, .015, .014), (0, 0, -18)), .004, 'mouth', 'head', op=1)
f.sculpt('head', S, tris=1500, weights=Soft(.03), dens=1.35)
f.add('tip', turned([(0, .99), (.024, .99), (.026, 1.012), (.016, 1.024), (.011, 1.06), (0, 1.115)], 8), 'steel', 'head', line=.8)
f.eye('eyeL', (-.055, .945, .068), .044, 'head', deg=(-6, -12, 0), iris='#d8f03a', pupil=.46, irisr=.86, slit=.42, white='#fff3c0', lid='#4a1f4d', lidopen=24, lidtilt=-22, glow=.55, dens=1.6)
f.add('fangs', teeth([(-.050, .866, .098), (0, .872, .128), (.050, .866, .098)], 4, [.050, .020, .050], (0, -1, .1), .0125, jitter=.05, k=5, shrink=0), 'bone', 'head', line=.7, contact=.6)
f.add('under', teeth([(-.030, .858, .090), (0, .856, .102), (.030, .858, .090)], 3, .018, (0, 1, .1), .008, jitter=.2, k=4), 'bone', 'jaw', line=.6, contact=.6)
f.add('ruff', same([horn((np.sin(a) * .045, .845, np.cos(a) * .045), (np.sin(a) * (.135 + .02 * (k % 2)), .800 - .02 * (k % 2), np.cos(a) * (.135 + .02 * (k % 2))), .036, (0, .018, 0), 4, 3, .55) for k, a in enumerate(np.arange(11) / 11 * TAU)]), 'ruff', 'head', wobble=.5, line=.8, contact=.5)

# ---- colors
f.coat('cloth', '#f0401a', shade='#8f1430', dots=.8, scuff=.3, grime=0, shine=.03, light=.3); f.coat('lining', '#ff5fa2', shade='#7a1552', dots=.9, solid=.6, light=0, grime=0, scuff=0); f.coat('steel', '#c9ced6', shade='#565a70', shine=.8, grime=0); f.coat('wood', '#ffb52a', shade='#b3560f', shine=.5, grime=0)
f.coat('fur', '#4a1f4d', shade='#1f0b26', hi='#8a4a90', grime=0, scuff=0); f.coat('earin', '#ff6f9f', shade='#a01e58', light=0); f.coat('mouth', '#4a0820', light=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.5, grime=0); f.coat('ruff', '#fff0d0', shade='#c98a6a', grime=0)


@f.under
def panels(t):
    k = np.floor(np.mod(np.arctan2(t.P[:, 0], t.P[:, 2]) / TAU * 8, 8)); m = t.at('cloth'); r = np.hypot(t.P[:, 0], t.P[:, 2]); t.fill(m * (k % 2 == 0), '#2b1730'); t.fill(m * t.line(r - .60 + .035 * np.cos(np.arctan2(t.P[:, 0], t.P[:, 2]) * 8), .012), '#ffc21f')


@f.over
def print_(t):
    def grin(cv):                                                                                                                # the face the shield shows
        for s in (-1, 1):
            with cv.at((s * 17, 13), 1, 0, s < 0):
                cv.shape([(-13, 5, 1), (-6, 12), (6, 11), (13, 2), (8, -8), (-3, -9), (-11, -3)], '#fff0b0', 1.8, tone='#ff9a2a', depth=.6); cv.put(cv.mask(ellipse((0, 0), 6.6))); cv.put(cv.mask(ellipse((0, 0), 5.2)), '#d8f03a'); cv.put(cv.mask(ellipse((0, 0), 1.7, 4.8))); cv.brush([(-16, 9), (-5, 17), (9, 14), (17, 5)], [1.6, 3.4, 3.0, 1.0], taper=(.2, .4))
        up = [(-32, -7), (-18, -12), (0, -14), (18, -12), (32, -7)]; dn = [(-30, -13), (-16, -26), (0, -30), (16, -26), (30, -13)]
        M = cv.shape(np.vstack([path(up), path(dn)[::-1]]), '#3a0616', 1.8, smooth=False)
        with cv.inside(M):
            p, q = path(up), path(dn)
            for i in range(9): j = int((i + .5) / 9 * (len(p) - 1)); cv.tooth(p[j] + [0, 2], p[j] + [0, -9 - 3 * (i % 2)], 7, line=.8)
            for i in range(8): j = int((i + .8) / 9 * (len(q) - 1)); cv.tooth(q[j] - [0, 2], q[j] + [0, 7 + 2 * (i % 2)], 6, line=.8)
    t.decal((0, .7, 0), (0, 1, 0), 1.24, grin, up=(0, 0, -1), on='cloth', depth=.6, ppm=9)
    for a in RIB: t.stroke(cap(np.full(9, a), np.radians(np.linspace(3, TH, 9))), .0055, on='cloth', taper=(0, 0)); t.stroke(cap(np.full(9, a), np.radians(np.linspace(3, TH, 9))), .010, '#7a1552', on='lining', taper=(0, 0))
    t.stitch(cap(np.linspace(1.95, 2.75, 12), np.radians(np.full(12, 41.))), color='#ffc21f', w=.0035, on='cloth', cross=True)
    for a, b in ((.2, .5), (.9, 1.3), (1.7, 2.), (2.6, 3.1), (3.3, 3.6)): w = np.linspace(a, b, 6) * 1.6; t.stroke(np.stack([np.sin(w) * .024, .05 + .03 * w, np.cos(w) * .024], 1), .003, '#8a3d0a', on='wood')
    for s in (-1, 1):
        for i in range(3): t.stroke([(s * (.075 + .012 * i), .872 - .008 * i, .092 - .012 * i), (s * (.115 + .01 * i), .868 - .016 * i, .05 - .01 * i)], .0022, '#8a4a90', on='fur')
        for i in range(4): t.stroke([(s * (.02 + .02 * i), 1.0 - .006 * i, .045), (s * (.03 + .025 * i), .975 - .006 * i, .075)], .0035, on='fur')


# ---- moves. A, B = angle of the inner and outer half of a rib from the folded shaft (0 folded, 90 flat, > 110 blown inside out)
def spread(p, A, B, flap=0., whip=0., fan=None):
    for k, a in enumerate(RIB):
        d = np.array([np.sin(a), 0, np.cos(a)]); ax = np.cross(d, [0, 1., 0]); s = abs(np.sin(a)) ** 1.5; o = fan[k] if fan is not None else 0.; x = A + flap * s + o; y = B + whip * s + o * 1.4; p.turn('a%d' % k, about(ax, x - 76)); p.turn('b%d' % k, about(ax, y - 48.7 - (x - 76)))
    return p


EARS = [(['earL', 'earR'], 4., .25)]
def fly(p, t, u, n=2, big=26, A=70, B=52): s, c = wave(u, n), wave(u, n, -.13); p.move('root', y=-.05 * wave(u, n, -.05)); return spread(p, A + big * s * .8, B + big * 1.5 * c, big * .5 * s, big * .9 * c)                                # noqa: E302,E704


f.clip('idle', 1.2, loop=True, fn=lambda p, t, u: fly(p, t, u).rot('shaft', 4 * wave(u, 1), 0, 5 * wave(u, 1, .2)).rot('head', -18 - 4 * wave(u, 1), 0, -5 * wave(u, 1, .2)).rot('jaw', 6 + 4 * wave(u, 2)).rot('lidL', 60 * bump(u, .5, .62)).rot('lidR', 60 * bump(u, .5, .62)), follow=EARS)
f.clip('move', .55, loop=True, fn=lambda p, t, u: fly(p, t, u, 1, 34, 62, 44).rot('shaft', 34 + 4 * wave(u, 1, .2)).rot('head', -50).rot('jaw', 10), follow=EARS)


def shut(p, w=1.): return spread(p, 76 - 70 * w, 48.7 - 43 * w)


def spawn(p, t, u):
    w = key(t, (0, 1), (.42, 1), (.62, 0, 'elastic')); spread(p, 76 - 70 * w + 14 * bump(t, .45, .8), 48.7 - 43 * w); p.move('root', y=key(t, (0, 1.5), (.42, -.18, 'in'), (.75, .06), (1.1, 0))); p.rot('shaft', key(t, (0, 160), (.42, 150), (.66, -26, 'out'), (1.1, 0)), key(t, (0, 500), (.45, 0, 'lin')), 0); p.rot('head', key(t, (0, 0), (.6, -30), (1.1, -18))); p.rot('jaw', key(t, (.4, 0), (.6, 26, 'back'), (1.1, 6)))


f.clip('spawn', 1.1, fn=spawn, events=dict(open=.45), follow=EARS)
f.clip('hurt', .25, fn=lambda p, t, u: spread(p, 76 + 34 * bump(u, -.2, 1), 52 + 50 * bump(u, -.2, 1)).rot('shaft', -34 * bump(u, 0, 1), 0, 24 * bump(u, 0, 1)).rot('head', -18 - 14 * bump(u, 0, 1), 0, 20 * bump(u, 0, 1)).rot('jaw', 6 + 24 * bump(u, 0, 1)))
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: spread(p, 118 + 5 * wave(u, 2), 150 + 9 * wave(u, 2, .2)).rot('shaft', 14 * wave(u, 1), 0, 16 * wave(u, 1, .25)).rot('head', 12 * wave(u, 1, .3), 0, 26 * wave(u, 1, .05)).rot('jaw', 22).rot('eyeL', 28 * wave(u, 2), 28 * wave(u, 2, .25)).rot('eyeR', 28 * wave(u, 2, .5), 28 * wave(u, 2, .75)).rot('lidL', 24).rot('lidR', -8), follow=[(['earL', 'earR'], 2.2, .15)])
f.clip('taunt', 1.2, fn=lambda p, t, u: spread(p, key(t, (0, 76), (.2, 10, 'out'), (.36, 98, 'back'), (.56, 98), (.7, 10, 'out'), (.86, 98, 'back'), (1.2, 76)), key(t, (0, 50), (.2, 8, 'out'), (.36, 84, 'back'), (.56, 84), (.7, 8, 'out'), (.86, 84, 'back'), (1.2, 50))).rot('shaft', 0, 360 * ramp(t, .1, 1.1)).rot('head', key(t, (0, -18), (.36, -44, 'back'), (.9, -40), (1.2, -18)), -360 * ramp(t, .1, 1.1)).rot('jaw', key(t, (0, 6), (.36, 34), (.5, 10), (.7, 30), (.86, 10), (1.2, 6))), follow=EARS)
FAN = np.array([20, -35, 60, -10, 30, -50, 5, 45.])
f.clip('die', 1.2, fn=lambda p, t, u: spread(p, key(t, (0, 76), (.15, 128, 'back'), (.6, 120), (1.0, 40, 'bounce')), key(t, (0, 50), (.15, 160, 'back'), (.6, 140), (1.0, 26, 'bounce')), fan=FAN * ramp(t, .1, .5)).rot('shaft', key(t, (0, 0), (.6, 40), (1.0, 72, 'bounce')), 540 * ramp(t, .1, 1.0), key(t, (0, 0), (1.0, 18))).move('root', y=key(t, (0, 0), (.15, .15, 'out'), (.8, -.42, 'in'))).rot('head', key(t, (0, -18), (.15, -50), (1., 20))).rot('jaw', 30).rot('lidL', 70 * ramp(t, .5, .9)).rot('lidR', 30 * ramp(t, .5, .9)), events=dict(open=.12, land=.8), follow=EARS)
f.clip('hang', 2.4, loop=True, fn=lambda p, t, u: shut(p, .96 + .04 * wave(u, 1)).rot('shaft', -18, 0, 180 + 5 * wave(u, 1)).rot('head', -8 + 3 * wave(u, 1, .1), 0, 4 * wave(u, 1, .2)).rot('lidL', 72 - 14 * bump(u, .55, .62)).rot('lidR', 72), follow=[(['earL', 'earR'], 2, .3)])


def wake(p, t, u):
    w = key(t, (0, 1), (.42, 1), (.60, 0, 'back')); spread(p, 76 - 70 * w, 48.7 - 43 * w); p.rot('shaft', key(t, (0, -18), (.30, -26), (.52, 40), (.9, 0, 'back')), 0, key(t, (0, 180), (.30, 194), (.64, -14, 'ease'), (.9, 0, 'out'))); p.move('root', y=key(t, (0, 0), (.34, 0), (.56, -.35, 'in'), (.9, 0, 'back'))); p.rot('head', key(t, (0, -8), (.10, -50, 'back'), (.4, -46), (.7, -18))); p.rot('lidL', key(t, (0, 72), (.07, -26, 'back'), (.5, 0))); p.rot('lidR', key(t, (.03, 72), (.10, -26, 'back'), (.5, 0))); p.rot('jaw', key(t, (0, 0), (.12, 34, 'back'), (.6, 20), (.9, 6)))


f.clip('wake', .9, fn=wake, events=dict(open=.50), follow=EARS)
f.clip('open', .8, loop=True, fn=lambda p, t, u: spread(p, 87 + 3 * wave(u, 2), 74 + 6 * wave(u, 2, -.1)).rot('shaft', 66 + 3 * wave(u, 1), 0, 4 * wave(u, 1, .25)).move('root', y=.03 * wave(u, 1), z=.06).move('crown', y=.21).rot('head', -58).rot('jaw', 10))
POINT = dict(z=-.42, y=.12)


def tell(p, t, u):
    g = key(t, (0, 76), (.14, 14, 'out'), (.42, 84, 'back'), (.6, 80)); spread(p, g, g * .86); k = key(t, (0, 0), (.30, 1, 'back'));   # it whirls up into a pinwheel: seen from the front the tell must grow, not shrink
    p.rot('shaft', 66 * k, 0, 0); p.rot('head', -18 - 38 * k); p.move('root', y=POINT['y'] * k + .012 * np.sin(t * 75) * ramp(u, .55, .7), z=POINT['z'] * k); p.rot('jaw', 40 * k); p.rot('lidL', 18 * k); p.rot('lidR', 18 * k); p.rot('hook', 40 * k); p.size('shaft', 1, 1 - .12 * k, 1); p.rot('crown', 0, key(t, (.15, 0), (.6, 720, 'in'))); p.size('head', 1 + .25 * k)


def swoop(p, t, u):
    g = key(t, (0, 80), (.08, 6, 'out'), (.42, 6), (.58, 84, 'back'), (.85, 76)); spread(p, g, key(t, (0, 80 * .86), (.08, 6, 'out'), (.42, 6), (.58, 60, 'back'), (.85, 50))); k = key(t, (0, 1), (.42, 1), (.85, 0)); p.size('head', 1 + .25 * k); p.rot('shaft', 66 * k - 30 * bump(t, .42, .8), 0, 0); p.rot('head', -18 - 38 * k); g = key(t, (0, 1), (.08, 0, 'snap')); p.move('root', y=POINT['y'] * k, z=POINT['z'] * g + .20 * bump(t, .02, .5)); p.rot('jaw', key(t, (0, 40), (.42, 44), (.85, 6))); p.rot('hook', key(t, (0, 40), (.08, -30, 'out'), (.6, 0))); p.size('shaft', 1, key(t, (0, .88), (.08, 1.22, 'snap'), (.42, 1.1), (.6, 1)), 1); p.rot('crown', 0, key(t, (0, 0), (.42, 1080, 'lin')))


f.clip('tell_swoop', .6, fn=tell, events=dict(shut=.12, open=.36), follow=EARS)
f.clip('do_swoop', .85, fn=swoop, events=dict(shut=.05, step=.05, strike=.24, open=.46), follow=EARS)

f.hit('crown', 'box', (1.36, .36, 1.36), (0, -.02, 0), 'armor', 'open'); f.hit('shaft', 'capsule', (.13, .82), (0, -.05, 0)); f.hit('head', 'sphere', .20, (0, .08, .01)); f.hit('hook', 'sphere', .14, (0, -.05, .05))
f.hit('crown', 'sphere', .42, (0, -.34, 0)); f.point('mouth', 'jaw', (0, .86, .12), model=True); f.point('hook', 'hook', (0, .03, .06), model=True)

if __name__ == '__main__': f.main()
