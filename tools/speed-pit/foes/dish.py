"""DISH BEST SERVED COLD: the good china, grown up into a satellite dish. Blue-and-white plate for a face, one eye on the feed arm that looks back at it, three crow legs in feather bloomers, icicles on the rim.
Struts like a crow on ice; turns its plate to every shot. Before it fires, frost rings run inward and the eye bulges. Weak: the red heater box on its back, which is why it never turns round."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f4 import *                                                                                                                 # noqa: F401,F403

f = Foe('dish', 'DISH BEST SERVED COLD', 'Revenge, with a view.', floor=FLOOR, size=2.2, radius=.80, height=2.2, tex=1024, pen=.0095, accent='#6ff0ff', stats=dict(hp=220, speed=1.1), stride=1.0, aim='neck', aimLimit=(25, 20), outline=1.1, pitch=6)
C, TILT, RP = V3(0, 1.50, .02), -14., .74                                                                                         # middle of the plate, how far it leans back, its radius
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .84, -.06)); f.bone('neck', 'hips', (0, 1.02, -.12)); f.bone('plate', 'neck', C - V3(0, 0, .10)); f.bone('box', 'plate', (0, 1.44, -.34)); f.bone('jaw', 'plate', (0, 1.06, .30))
f.bone('arm', 'plate', (0, .92, .26)); f.bone('eye', 'arm', (0, 1.50, .80)); f.bone('tail', 'hips', (0, .82, -.34)); f.bone('ant', 'box', (.12, 1.66, -.44)); f.bone('ant1', 'ant', (.20, 1.90, -.52))
LEG = dict(L=(-1, -.30, .10), R=(1, .30, .10), B=(0, 0, -.42))
for q, (s, x, z) in LEG.items(): f.bone('leg' + q, 'hips', (x * .75, .80, z * .55 - .04)); f.bone('foot' + q, 'root', (x * 1.25, .10, z * 1.1))

RT = rot((TILT, 0, 0)) @ look(V3(0, 0, 1)); at = lambda *v: C + rot((TILT, 0, 0)) @ V3(*v)                                             # noqa: E731
# ---- the plate: a real dish, so shots have somewhere to bounce; dented rim, icicles below, thin blue pattern
def rim(a, y): return 1 + .018 * np.cos(a * 16) * ss(.45, 1., np.abs(y) * 6)                                                      # noqa: E302
f.add('plate', turned([(0, -.150), (.20, -.140), (.42, -.095), (.62, .005), (.70, .075), (.745, .115), (.735, .142), (.690, .118), (.60, .045), (.42, -.052), (.22, -.098), (0, -.108)], 36, zones=['back'] * 5 + ['rim'] * 2 + ['face'] * 4).at(C, R=RT), 'face', 'plate', dens=1.15)
f.add('ribs', same([pipe([at(np.sin(a) * r, np.cos(a) * r, z) for r, z in ((.17, -.165), (.42, -.118), (.62, -.018), (.70, .060))], [.026, .024, .020, .014], 5, 6, cap='flat') for a in np.arange(8) / 8 * TAU + .39]), 'back', 'plate', line=.7, contact=.5)
ICE = [(-.46, .15, .030), (-.33, .23, .038), (-.20, .16, .030), (-.08, .30, .042), (.07, .18, .032), (.19, .26, .040), (.33, .15, .032), (.45, .20, .034)]
f.add('ice', [horn(at(x, -np.sqrt(.715 ** 2 - x * x) + .02, .125), at(x, -np.sqrt(.715 ** 2 - x * x), .125) - V3(0, L, 0), r, (0, 0, .01), 5, 3) for x, L, r in ICE], 'ice', 'plate', line=.8)
# the mouth: a slot on the plate with a lower lip that can drop, two chipped teeth; brows straight on the china
f.add('lip', pipe([at(-.24, -.31, .055), at(-.13, -.37, .035), at(0, -.385, .030), at(.13, -.37, .035), at(.24, -.31, .055)], [.018, .036, .042, .036, .018], 7, 11), 'lip', 'jaw', line=.9); f.add('lipu', pipe([at(-.26, -.27, .075), at(-.12, -.275, .040), at(0, -.255, .025), at(.12, -.275, .040), at(.26, -.27, .075)], [.014, .030, .024, .030, .014], 7, 11), 'lip', 'plate', line=.9)
S = Sculpt(res=.012, zone='brow', bone='plate'); S.pair(tube([at(-.46, .30, .10), at(-.30, .36, .065), at(-.07, .22, .02)], [.022, .052, .040], 7)); f.sculpt('brows', S, tris=300, weights='plate', line=.9)

# ---- the feed arm: comes out from under the chin like a fork, and the eye sits on it
f.add('arm', pipe([(0, .93, .20), (0, .86, .42), (0, .94, .66), (0, 1.18, .80), (0, 1.37, .82)], [.040, .036, .032, .032, .040], 7, 12), 'gold', Chain(['arm', 'eye'], (0, 1.55, .82), .35), line=.9); f.add('strutL', wire([at(-.52, -.44, .10), (-.30, 1.02, .55), (-.05, 1.20, .80)], .014, 5, 6), 'gold', lambda V: dict(plate=1 - ss(.3, .75, V[:, 2]), arm=ss(.3, .75, V[:, 2])), line=.6, contact=.4); f.mirror('strutL')
f.add('can', turned([(0, -.02), (.10, -.02), (.150, .02), (.160, .09), (.175, .11), (.175, .150), (.150, .160), (.13, .13), (0, .10)], 14).at((0, 1.52, .74), R=look(V3(0, .03, 1))), 'can', 'eye', line=.9); f.add('canB', turned([(0, 0), (.055, 0), (.075, .05), (.06, .12), (0, .13)], 10).at((0, 1.52, .73), R=look(V3(0, 0, -1))), 'gold', 'eye', line=.8)
f.eye('eyeb', (0, 1.52, .845), .148, 'eye', deg=(0, 0, 0), flat=.80, white='#f4fbff', iris='#22c8f0', pupil=.36, irisr=.64, lid='#1f3fae', lidopen=16, lidtilt=0, glow=.45, both=False, n=14, veins=3); f.get('eyeb').contact = 0

# ---- behind: the heater that keeps it from freezing. The only warm thing about it
f.add('box', rounded((.50, .40, .26), .045, (TILT, 0, 0), (0, 1.47, -.36)), 'case', 'box', line=1.); f.add('coil', merge(*[pipe([(-.17, y, 0), (0, y, .035), (.17, y, 0)], .026, 5, 4) for y in (-.105, -.035, .035, .105)]).at((0, 1.505, -.515), deg=(TILT, 180, 0)), 'hot', 'box', line=.6, contact=.3)
f.add('frame', merge(rounded((.46, .035, .05), .012).at((0, .165, 0)), rounded((.46, .035, .05), .012).at((0, -.165, 0)), rounded((.035, .33, .05), .012).at((-.215, 0, 0)), rounded((.035, .33, .05), .012).at((.215, 0, 0))).at((0, 1.505, -.500), deg=(TILT, 0, 0)), 'steel', 'box', line=.8)
f.add('lamp', globe((.17, 1.74, -.36), .052, 9, 6), 'hot', 'box', line=.7); f.add('ant', pipe([(-.12, 1.66, -.42), (-.15, 1.80, -.47), (-.20, 2.0, -.56)], [.016, .013, .010], 5, 5, cap='flat').flip(), 'steel', Chain(['ant', 'ant1'], (.24, 2.1, -.6)), line=.7); f.add('antB', globe((.20, 2.02, -.57), .045, 8, 6), 'gold', 'ant1', line=.7)
f.add('neckP', pipe([(0, .86, -.10), (0, 1.06, -.20), (0, 1.24, -.24), (0, 1.40, -.20)], [.110, .085, .080, .11], 9, 10, shape=None), 'steel', Chain(['hips', 'neck', 'plate'], (0, 1.5, -.1)), line=.9)

# ---- a crow from the waist down: feather bloomers, thin scaly shins, big toes; the third leg is a kickstand
S = Sculpt(res=.014, zone='plume', bone='hips'); S.add(ell((0, .81, -.14), (.33, .21, .28))).add(ell((0, .80, -.34), (.15, .11, .19), (20, 0, 0)), .06)
for q, (s, x, z) in LEG.items(): S.add(cone((x * .75, .80, z * .55 - .04), (x * 1.02, .52, z * .85 - .02), .175, .105), .05, 'plume', 'leg' + q)
S.disp(lambda P: -.016 * np.abs(np.sin(np.arctan2(P[:, 0], P[:, 2] + .061) * 7 + 2 * np.sin(P[:, 1] * 19))) * ss(1.0, .86, P[:, 1])); f.sculpt('bloom', S, tris=960, weights=Soft(.09), wobble=.25)
f.add('tufts', [horn((np.sin(a) * .20, .94, -.08 + np.cos(a) * .20), (np.sin(a) * (.42 + .05 * (k % 2)), .86 + .05 * (k % 2), -.08 + np.cos(a) * (.42 + .05 * (k % 2))), .085, (0, .055, 0), 5, 4, .4) for k, a in enumerate(np.radians(np.linspace(62, 298, 9)))], 'plume2', 'hips', line=.9, wobble=.5, contact=.6)
f.add('tail', [plate([(-.035, 0), (-.060, .16), (-.055, .30), (0, .36), (.055, .30), (.060, .16), (.035, 0)], .022, .007).at((0, .84, -.42 - .012 * abs(i)), deg=(-118 + 5 * abs(i), i * 26, 0)) for i in (0, -1, 1)], 'plume2', 'tail', line=.9, wobble=.3)
def leg(x, z): k, g, h = V3(x * 1.02, .54, z * .85 - .02), V3(x * 1.32, .30, z * 1.2 - .07), V3(x * 1.25, .075, z * 1.1); return [k + V3(0, .06, 0), k, g, h]    # noqa: E302,E704
def toes(x, z, yaw): h = V3(x * 1.25, .062, z * 1.1); R = rot((0, yaw, 0)); return merge(*[pipe([h, h + R @ V3(a * .5, .012, b * .5), h + R @ V3(a, -.026, b)], [.042, .036, .030], 6, 3) for a, b in ((-.125, .16), (0, .22), (.125, .16), (0, -.15))]), merge(*[horn(h + R @ V3(a * .92, -.012, b * .92), h + R @ V3(a * 1.38, -.056, b * 1.38), .030, (0, .022, 0), 5, 3) for a, b in ((-.125, .16), (0, .22), (.125, .16), (0, -.15))])     # noqa: E302,E704
for q, yaw in (('L', -16), ('B', 180)):
    _, x, z = LEG[q]; f.add('shin' + q, pipe(leg(x, z), [.044, .040, .036, .044], 7, 9, cap='flat'), 'shin', lambda V, q=q: dict([('leg' + q, ss(.20, .52, V[:, 1])), ('foot' + q, 1 - ss(.20, .52, V[:, 1]))]), line=.8); a, b = toes(x, z, yaw); f.add('toes' + q, a, 'shin', 'foot' + q, line=.8); f.add('nails' + q, b, 'nail', 'foot' + q, line=.7)
f.mirror('shinL', 'toesL', 'nailsL')

f.coat('face', '#f6faff', shade='#8fa4e8', hi='#ffffff', solid=.35, shine=.10, scuff=0, grime=0, ao=.5); f.coat('rim', '#2f5ae0', shade='#1a2a8a', shine=.4, grime=0); f.coat('back', '#2f56d8', shade='#1b2478', hi='#a8c4ff', shine=.12, grime=.1); f.coat('ice', '#a8f4ff', shade='#4a9ae8', hi='#ffffff', shine=.8, glow=.25, grime=0, scuff=0); f.coat('lip', '#2f5ae0', shade='#1a2a8a', hi='#a8c4ff', shine=.3, grime=0); f.coat('brow', '#1f3fae', shade='#121f66', hi='#8ab0ff', shine=.2, grime=0)
f.coat('gold', '#ffc23a', shade='#b0561a', shine=.5, grime=.05); f.coat('can', '#f6faff', shade='#7f90d8', shine=.3, grime=0); f.coat('case', '#4a3f78', shade='#221a4a', hi='#a89ae0', shine=.15); hot(f, 'hot'); f.coat('steel', '#c0c8e0', shade='#585c90', shine=.4)
f.coat('plume', '#3a2c6a', shade='#1a1040', hi='#8a7ae0', light=.35, scuff=0, shine=.08, grime=.1); f.coat('plume2', '#54409a', shade='#22144e', hi='#a89aff', grime=0); f.coat('shin', '#ff8a2a', shade='#a83a1a', hi='#ffd89a', shine=.1, grime=.2); f.coat('nail', '#2a1c4a', shade='#120a26', hi='#a89ae0', shine=.6, grime=0); f.coats_['lideyeb' if 'lideyeb' in f.coats_ else 'lidb'].ao = .2


def local(t): q = (t.P - C) @ rot((TILT, 0, 0)); return q[:, 0], q[:, 1], q[:, 2]                                                    # noqa: E302,E704


@f.under
def china(t):
    x, y, z = local(t); r = np.hypot(x, y); a = np.arctan2(x, y); m = t.at('face'); B = '#2f5ae0'; t.fill(m * t.line(r - .655, .012), B); t.fill(m * t.line(r - .515, .007), B)
    t.fill(m * (r > .53) * (r < .645) * t.edge(np.abs(r - .5875 - .036 * np.sin(a * 12)) - .009), B); t.fill(m * t.edge(np.hypot(np.mod(a * 12 / TAU + .25, 1) * TAU / 12 * .59 - .154, r - .5875) - .020), B); t.fill(m * t.edge(np.hypot(np.mod(a * 12 / TAU - .25, 1) * TAU / 12 * .59 - .154, r - .5875) - .020), '#ff9a2a')
    b = t.at('back'); t.fill(b * t.line(r - .50, .016), '#f6faff'); t.fill(b * t.line(r - .60, .008), '#f6faff'); s = t.at('shin'); t.fill(s * t.bands(t.P[:, 1] + .01 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 3), .055, .16), '#c8501a')
    t.fill(t.at('case') * t.edge(np.abs(t.P[:, 1] - 1.33) - .020), '#ffc23a')


@f.over
def ink(t):
    def cold(cv):                                                                                                                 # frost flowers, one on each cheek
        for s in (-1, 1):
            with cv.at((s * 27, -7), 1, 12 * s):
                for k in range(6): c, d = np.cos(k * TAU / 6), np.sin(k * TAU / 6); cv.brush([(0, 0), (c * 8, d * 8)], 1.3, '#4fd8f4'); cv.brush([(c * 5 - d * 2.4, d * 5 + c * 2.4), (c * 3.4, d * 3.4), (c * 5 + d * 2.4, d * 5 - c * 2.4)], 1., '#4fd8f4')
        M = cv.shape([(-16.5, -20.5), (-8, -20.6), (0, -19.4), (8, -20.6), (16.5, -20.5), (8, -25.5), (0, -26.5), (-8, -25.5)], '#141a4a', 1)
        with cv.inside(M): cv.tooth((-6, -19), (-6.4, -23.4), 4, line=.6); cv.tooth((6.5, -19), (6.2, -24), 4.4, line=.6)
        for p in ([(9, 33), (5, 27), (9, 22), (4, 16)], [(5, 27), (0, 25)]): cv.brush(p, 1.1)                                         # a crack in the good china
    t.decal(at(0, 0, .1), rot((TILT, 0, 0)) @ V3(0, 0, 1), 1.45, cold, on='face', depth=.4)
    for s in (-1, 1): t.stroke([at(s * .30, -.22, .09), at(s * .325, -.29, .09), at(s * .29, -.35, .09)], .007, '#1a2a8a', on='face', depth=.1)


# ---- moves
FO = [(['ant', 'ant1'], 2.6, .15), (['tail'], 3.2, .25)]; L_ = 'legL footL'.split()
def rest(p, u, k=1.): p.move('hips', y=-.012 + .012 * k * wave(u, 1)); p.rot('plate', 2 * k * wave(u, 1, .1), 0, 2.5 * k * wave(u, 1, .3)); p.rot('eye', -3 * wave(u, 1, .15)); return p


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: rest(p, u).rot('neck', 0, 9 * np.clip(1.8 * wave(u, 1), -1, 1)).rot('eyeb', 5 * wave(u, 2), 16 * np.clip(1.8 * wave(u, 1, -.06), -1, 1)).rot('lidb', 60 * bump(u, .44, .50)).rot('jaw', 3 * wave(u, 1)), follow=FO)


def walk(p, t, u):
    for q, ph in (('L', 0.), ('R', .5), ('B', .25)):
        z, y, on = stride(np.mod(u * 2, 1), .5, .15, .60, ph); p.move('foot' + q, z=z, y=y)
        if not on: p.rot('foot' + q, -26 * np.sin(np.pi * min(y / .15, 1) * .5) * (1 if q != 'B' else -.4))
    b = wave(u, 2, .1); p.move('hips', y=-.03 + .035 * abs(wave(u, 2, .05)), x=.05 * b); p.rot('hips', 6, 7 * b, 6 * b); p.rot('neck', 0, -7 * b, -5 * b); w = wave(u, 4, .1); p.move('neck', z=.05 * np.sign(w) * abs(w) ** .6); p.rot('plate', 4 * w); p.rot('eye', 5 * wave(u, 4, .3)); p.rot('tail', 10 * wave(u, 4))


f.clip('move', 1.4, loop=True, fn=walk, events=[(.02, 'step'), (.37, 'step'), (.72, 'step'), (1.07, 'step')], follow=FO); f.clip('walk', 1.4, loop=True, fn=walk, events=[(.02, 'step'), (.37, 'step'), (.72, 'step'), (1.07, 'step')], follow=FO)


def turn(p, t, u):                                                                                                                # little offended steps on the spot
    for q, ph in (('L', 0.), ('R', .33), ('B', .66)): h = max(0, np.sin(TAU * (u * 2 - ph))); p.move('foot' + q, y=.11 * h); p.rot('foot' + q, -18 * h)
    p.move('hips', y=-.03 + .03 * abs(np.sin(TAU * u * 3))); p.rot('neck', 0, 26 * bump(u, 0, 1)); p.rot('plate', -4, 10 * bump(u, 0, .8), 5 * np.sin(TAU * u * 3)); p.rot('lidb', -14 * bump(u, 0, 1))


f.clip('turn', .8, fn=turn, events=[(.18, 'step'), (.45, 'step'), (.7, 'step')], follow=FO)


def aimed(p, k, big=0.):                                                                                                          # what the tell ends in: squat wide, plate thrown forward, eye swollen, jaw down
    p.move('hips', y=-.16 * k, z=-.10 * k); p.rot('hips', 10 * k); p.rot('neck', -4 * k); p.move('plate', y=.24 * k, z=.10 * k); p.size('plate', 1 + .26 * k); p.move('footL', x=-.24 * k, z=.10 * k); p.move('footR', x=.24 * k, z=.10 * k); p.move('footB', z=-.18 * k); p.rot('footL', 0, -14 * k); p.rot('footR', 0, 14 * k)
    p.size('eyeb', 1 + .55 * k + big); p.size('lidb', 1 + .55 * k + big); p.rot('lidb', -46 * k); p.rot('jaw', 6 * k); p.move('jaw', y=-.13 * k); p.move('eye', z=.05 * k); p.rot('tail', -50 * k); return p


def charge(p, t, u): k = key(t, (0, 0), (.16, -.35, 'out'), (.55, 1.12, 'back'), (.75, 1), (1.2, 1)); q = tremble(t, .55, .7, 1.2, 11); aimed(p, k, .10 * ramp(t, .55, 1.1)); p.rot('plate', 1.5 * q, 0, 3.5 * q + 34 * bump(t, .12, .55) - 34 * bump(t, .5, .95)); p.move('eye', x=.008 * q)


f.clip('charge', 1.2, fn=charge, events=dict(open=.4), follow=FO)
def fire(p, t, u): k = key(t, (0, 1), (.12, 1.05), (.20, -.55, 'snap'), (.45, -.25), (1.0, 0)); aimed(p, k, .10 * (1 - ramp(t, .1, .2))); b = key(t, (.10, 0), (.18, 1, 'out'), (1.0, 0)); p.rot('hips', -16 * b); p.move('hips', z=-.12 * b); p.rot('plate', -10 * b); p.rot('eye', 26 * np.sin(t * 24) * b); p.rot('lidb', 50 * b)       # noqa: E302,E704


f.clip('fire', 1.0, fn=fire, events=dict(fire=.15), follow=FO)
f.clip('spawn', 1.1, fn=lambda p, t, u: (p.move('root', y=key(t, (0, 2.0), (.38, 0, 'in'), (1.1, 0))), p.squash('hips', key(t, (0, 1.12), (.38, 1), (.46, .74, 'out'), (.68, 1.06), (1.1, 1))), p.rot('plate', key(t, (0, -40), (.40, 24, 'in'), (.62, -12, 'back'), (1.1, 0)), 0, 14 * np.sin(t * 30) * bump(t, .38, 1.0)), p.rot('lidb', key(t, (0, 60), (.55, 60), (.68, -30, 'back'), (1.1, 0)))), events=dict(land=.38), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (p.rot('hips', -8 * hit(u)), p.rot('plate', -16 * hit(u), 0, 18 * hit(u)), p.move('jaw', y=-.07 * hit(u)), p.rot('lidb', 60 * hit(u)), p.rot('eye', 20 * hit(u)), p.move('hips', y=-.05 * hit(u), z=-.05 * hit(u))), follow=FO)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (p.move('hips', y=-.10 + .03 * wave(u, 2), x=.06 * wave(u, 1)), p.rot('hips', 8, 0, 6 * wave(u, 1, .1)), p.rot('neck', 18, 16 * wave(u, 1), 0), p.rot('plate', 10, 0, 24 * wave(u, 1, .2)), p.move('jaw', y=-.08), p.rot('eyeb', 26 * wave(u, 2), 26 * wave(u, 2, .25)), p.rot('lidb', 22), p.rot('eye', 14 * wave(u, 2, .3)), p.move('footL', x=-.08), p.move('footR', x=.08)), follow=FO)
f.clip('taunt', 1.4, fn=lambda p, t, u: (p.rot('neck', -10 * bump(u, 0, 1), 0, 0), p.rot('plate', -8 * bump(u, 0, 1), 0, 360 * key(t, (.15, 0), (.80, 1, 'ease'))), p.move('hips', y=-.08 * bump(u, .05, .3) + .05 * bump(u, .3, .9)), p.move('jaw', y=-.07 * abs(wave(u, 4)) * bump(u, .2, 1)), p.rot('lidb', 30 * bump(u, .1, .95)), p.rot('tail', -60 * bump(u, .1, .9), 24 * wave(u, 5) * bump(u, .1, .9)), p.move('footL', y=.14 * bump(u, .6, .8)), p.rot('footL', 24 * bump(u, .6, .8))), events=dict(step=1.1), follow=FO)


def die(p, t, u):
    k = key(t, (.30, 0), (.72, 1, 'in'), (.86, .93), (1.0, 1)); a = bump(t, 0, .34); p.rot('hips', -14 * a - 74 * k); p.move('hips', y=.10 * a - .56 * k, z=-.30 * k); p.rot('plate', -16 * a - 8 * k, 0, 40 * k); p.rot('neck', -8 * k); p.move('jaw', y=-.12 * min(1, t * 6)); p.rot('lidb', -40 * a + 70 * ramp(t, .7, .9)); p.rot('eye', 30 * a + 40 * k + 10 * np.sin(t * 26) * bump(t, .7, 1.3))
    for q, s in (('L', -1), ('R', 1), ('B', 0)): p.move('foot' + q, y=(.34 if s else .55) * k + .05 * np.sin(t * 40 + s) * bump(t, .7, 1.2), z=.16 * k * (1 if s else 1.6), x=s * .10 * k); p.rot('foot' + q, (-70 if s else -60) * k)


f.clip('die', 1.3, fn=die, events=dict(land=.72), follow=FO, floor='above')
f.hit('box', 'box', (.56, .56, .40), (0, .06, -.06), 'weak'); f.hit('plate', 'box', (1.50, 1.46, .30), (0, .02, .14), 'armor'); f.hit('eye', 'sphere', .19, (0, .02, .02), 'body'); f.hit('hips', 'box', (.72, .54, .74), (0, -.04, -.06)); f.hit('footL', 'box', (.36, .56, .46), (.02, .18, .04)); f.hit('footR', 'box', (.36, .56, .46), (-.02, .18, .04)); f.hit('footB', 'box', (.36, .56, .46), (0, .18, .0)); f.hit('neck', 'capsule', (.16, .6), (0, .12, -.08))
f.point('mouth', 'eye', (0, 1.52, .98), model=True); f.point('eye', 'eye', (0, 1.52, .95), model=True); f.point('weak', 'box', (0, 1.50, -.54), model=True)

if __name__ == '__main__': f.main()
