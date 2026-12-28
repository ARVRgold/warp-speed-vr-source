"""ELF ESTEEM: an archer who only shoots when he likes himself in the mirror on his bow. He usually does. Red jewel on the back of the mirror = hit it. Origin between the feet.
The bow stands beside him in the bind pose and is put into his left hand by every clip (hold)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8 import *                                                                                                                 # noqa: F401,F403

f = Foe('elfesteem', 'ELF ESTEEM', 'Never misses. A mirror, that is.', floor=FLOOR, size=1.9, radius=.32, height=2.0, tex=1024, pen=.0070, accent='#ff5fa8', stats=dict(hp=95, speed=2.2), stride=1.25, aim='head', aimLimit=(50, 25), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .98, 0)); f.bone('chest', 'hips', (0, 1.13, 0)); f.bone('head', 'chest', (0, 1.485, .005)); f.bone('jaw', 'head', (0, 1.555, .05)); f.bone('quiff', 'head', (0, 1.72, .04)); f.bone('quiff2', 'quiff', (0, 1.88, .10))
SH, EL, WR = V3(-.175, 1.405, .0), V3(-.262, 1.185, -.02), V3(-.262, .985, .050); HD, HS = (-10, 0, 0), .165
for s, q in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + q, 'chest', SH * m); f.bone('fore' + q, 'arm' + q, EL * m); f.bone('hand' + q, 'fore' + q, WR * m); f.bone('leg' + q, 'hips', (s * .085, .94, 0)); f.bone('shin' + q, 'leg' + q, (s * .095, .53, .020)); f.bone('foot' + q, 'shin' + q, (s * .100, .115, -.01)); f.bone('ear' + q, 'head', (s * .100, 1.610, -.005)); f.bone('brow' + q, 'head', (s * .045, 1.672, .10))
BW = V3(-.80, 1.05, .0); f.bone('bow', 'root', tuple(BW)); f.bone('nock', 'bow', tuple(BW + (0, 0, -.200))); f.bone('mirror', 'bow', tuple(BW + (0, .20, .035))); AR = V3(.75, 1.05, 0); f.bone('arrow', 'root', tuple(AR)); HOLE = mitt_hole(WR, HD, HS)

S = Sculpt(res=.0062, zone='skin', bone='head'); S.add(ell((0, 1.632, .008), (.104, .118, .112))).add(cone((0, 1.565, .035), (0, 1.522, .078), .068, .030), .035, 'skin', 'jaw').add(cone((0, 1.50, .0), (0, 1.40, -.005), .046, .050), .015, 'skin', 'head').add(cone((0, 1.640, .100), (0, 1.602, .152), .017, .017), .016).pair(ell((-.058, 1.585, .070), (.030, .024, .028)), .02)
S.pair(cone((-.088, 1.612, -.005), (-.225, 1.668, -.040), .036, .024), .012, 'skin', 'earL').pair(cone((-.225, 1.668, -.040), (-.375, 1.745, -.085), .024, .006), .01, 'skin', 'earL').cut(ell((.006, 1.553, .115), (.043, .0135, .050), (0, 0, 9)), .003, 'maw', 'jaw')
f.sculpt('head', S, tris=1120, weights=Soft(.022), dens=1.5); f.eye('eyeL', (-.049, 1.640, .076), .046, 'head', deg=(0, -9, 0), iris='#9a4aff', pupil=.40, irisr=.60, white='#ffffff', lid='#c86ae0', lidopen=30, lidtilt=-4, low='#ffb088', lowopen=48, glow=.95, dens=1.7, n=10); f.get('eyeL').contact = 0; f.get('eyeL').line = .3; f.get('lidL').line = .4; f.get('lowL').line = .4
f.add('lashL', pipe([(-.010, 1.662, .118), (-.050, 1.682, .122), (-.092, 1.676, .100), (-.120, 1.700, .080)], [.004, .008, .008, .003], 4, 7), 'dark', 'lidL', line=.3, contact=0); f.mirror('lashL')
f.add('browL', pipe([(-.014, 1.702, .116), (-.054, 1.734, .110), (-.098, 1.714, .078)], [.007, .010, .004], 5, 6), 'hair', 'browL', line=.7, contact=.3); f.mirror('browL')
# ---- the quiff: a wave about to break
H = Sculpt(res=.0095, zone='hair', bone='head'); H.add(ell((0, 1.690, -.035), (.118, .100, .110))).add(cone((0, 1.62, -.105), (0, 1.505, -.115), .070, .030), .03, 'hair', 'head').add(tube([(0, 1.72, .02), (0, 1.80, .02), (.01, 1.885, .055), (.015, 1.925, .135), (.012, 1.885, .205), (.005, 1.835, .200)], [.100, .108, .104, .085, .058, .028], 24), .03, 'hair', 'quiff').add(tube([(-.03, 1.74, -.08), (-.04, 1.84, -.10), (-.03, 1.93, -.06), (-.01, 1.98, .02)], [.080, .072, .052, .020], 18), .025, 'hair', 'quiff2').pair(cone((-.098, 1.66, .02), (-.104, 1.56, .035), .024, .008), .012, 'hair', 'head').cut(ell((0, 1.622, .10), (.092, .085, .085)), .01, 'hair')
f.sculpt('hair', H, tris=640, weights=Soft(.05), line=1., wobble=.12)
# ---- clothes: a tunic of leaves, a collar turned up as far as it goes
f.add('torso', turned([(0, .955), (.112, .958), (.106, 1.040), (.118, 1.130), (.152, 1.260), (.176, 1.360), (.150, 1.420), (.070, 1.448), (0, 1.450)], 14).at(scale=(1, 1, .72)), 'tunic', lambda V: (lambda k: dict(hips=1 - k, chest=k))(ss(1.0, 1.12, V[:, 1])), line=1., contact=.5)
f.add('skirt', sheet(lambda u, v: np.stack([np.sin(TAU * u) * (.112 + .085 * v), .990 - v * (.150 + .055 * np.cos(TAU * u * 6)), np.cos(TAU * u) * (.084 + .080 * v)], 1), 24, 2, .012, close_u=True, zones=('trim', 'trim2')), 'trim', lambda V: (lambda k: dict(hips=1 - k, legL=k * (V[:, 0] < 0), legR=k * (V[:, 0] >= 0)))(.4 * ss(.93, .80, V[:, 1])), line=.9, contact=.5, wobble=.2)
f.add('belt', ring((0, .990, 0), .114, .017, 14, 5).at(scale=(1, 1, .76)), 'gold', 'hips', line=.7, contact=.5)
f.add('collarL', sheet(lambda u, v: np.stack([-(.012 + .150 * np.sin(np.pi * .5 * (.1 + .9 * u)) * (1 + .38 * v)), 1.405 + .015 * u + v * (.110 + .085 * u), .118 * np.cos(np.pi * (.05 + .95 * u)) * (1 + .25 * v) + .012], 1), 6, 2, .012, zones=('trim2', 'trim')), 'trim', 'chest', line=.9, contact=.4); f.mirror('collarL')
f.add('padL', solid(horn((-.120, 1.400, 0), (-.330, 1.450, -.005), .078, bend=(0, .035, 0), n=7, rows=4, flat=.6)), 'trim', lambda V: dict(chest=.4 + 0 * V[:, 0], armL=.6 + 0 * V[:, 0]), line=.9, contact=.5); f.mirror('padL')
f.add('armL', pipe([SH + (.05, 0, 0), SH, EL, WR], [.046, .048, .038, .036], 7, 9), 'tunic', Chain(['armL', 'foreL'], tuple(WR), .6), line=.8, contact=.5); f.mirror('armL'); f.add('cuffL', turned([(.040, 0), (.050, 0), (.066, .115), (.050, .118)], 9, at=tuple(lerp(EL, WR, .95)), R=look(EL - WR)), 'trim', 'foreL', line=.8, contact=.4); f.mirror('cuffL')
G = Sculpt(res=.0078, zone='skin', bone='handL'); mitt(G, WR, HD, HS, 'handL', 'skin', curl=.95, cuff=False); f.sculpt('handL', G, tris=260, weights='handL', dens=1.1); f.mirror('handL')
f.add('legL', pipe([(-.075, .99, 0), (-.085, .94, 0), (-.095, .53, .020), (-.100, .115, -.01)], [.076, .084, .056, .040], 8, 9), 'hose', Chain(['legL', 'shinL'], (-.100, .115, -.01), .7), line=.8, contact=.6); f.mirror('legL')
f.add('bootL', merge(turned([(.044, 0), (.056, .02), (.070, .27), (.082, .30), (.066, .305)], 10, at=(-.100, .115, -.005)).zoned('boot')), 'boot', 'shinL', line=.8, contact=.5); f.mirror('bootL')
f.add('shoeL', merge(pipe([(-.100, .110, -.045), (-.100, .100, .0), (-.106, .055, .085), (-.112, .035, .165), (-.116, .050, .235), (-.116, .100, .262), (-.114, .118, .235)], [.034, .054, .046, .034, .020, .012, .005], 7, 11).zoned('boot'), horn((-.100, .085, -.045), (-.100, .002, -.035), .024, n=5, rows=3, power=.35).zoned('gold')), 'boot', 'footL', line=.8, contact=.5); f.mirror('shoeL')
# ---- the bow with the mirror: he looks into it from behind, we see the jewel
X, Y, Z = BW; f.add('bow', merge(pipe([(X, Y + s * a, Z + z) for s, a, z in ((1, .640, -.150), (1, .615, -.215), (1, .50, -.150), (1, .30, .010), (1, .10, .030), (1, 0, .0), (-1, .10, .030), (-1, .30, .010), (-1, .50, -.150), (-1, .615, -.215), (-1, .640, -.150))], [.008, .013, .020, .026, .024, .027, .024, .026, .020, .013, .008], 7, 25).zoned('gold'), pipe([(X, Y - .075, Z + .012), (X, Y, Z), (X, Y + .075, Z + .012)], .034, 7, 4).zoned('hose')), 'gold', 'bow', line=.9, contact=.3)
f.add('string', merge(*[pipe([(X, Y + s * .600, Z - .213), (X, Y, Z - .200)], .0045, 4, 2, cap='flat') for s in (-1, 1)]), 'string', lambda V: (lambda k: dict(nock=1 - k, bow=k))(np.clip(np.abs(V[:, 1] - Y) / .6, 0, 1)), line=.2, contact=0)
MC = BW + (0, .245, .035); f.add('mirror', merge(ring(tuple(MC), .108, .021, 16, 6, (90, 0, 0)).warp(lambda P: (P - MC) * (.86, 1.18, 1) + MC).zoned('gold'), plate([(np.cos(a) * .096, np.sin(a) * .130) for a in np.arange(14) / 14 * TAU], .012, .003, at=tuple(MC - (0, 0, .004))).zoned('glass')), 'gold', 'mirror', line=.8, contact=.2, dens=1.2)
f.add('jewel', merge(turned([(0, .058), (.045, .044), (.080, .010), (.076, -.004), (0, -.004)], 8, edge=20).at((0, 0, 0), (90, 0, 0)).warp(lambda P: P * (.86, 1.18, 1) + MC + (0, 0, .006))), 'rune', 'mirror', line=.8, contact=.1, dens=1.3)
f.add('mirrorleaf', merge(*[horn(tuple(MC + (s * .02, .120, 0)), tuple(MC + (s * .085, .215, -.01)), .026, n=5, rows=3, flat=.5) for s in (-1, 1)], horn(tuple(MC + (0, .12, 0)), tuple(MC + (0, .250, 0)), .026, n=5, rows=3, flat=.5)), 'gold', 'mirror', line=.7, contact=.2)
f.add('arrow', merge(pipe([AR, AR + (0, 0, .74)], .0085, 5, 2, cap='flat').zoned('hose'), solid(horn(AR + (0, 0, .72), AR + (0, 0, .86), .030, n=4, rows=3, flat=.4)).zoned('gold'), *[plate([(.004, 0), (.050, -.03), (.050, .07), (.004, .13)], .005, .0015).at((0, 0, 0), (90, 0, 0)).at((0, 0, 0), (0, 0, a)).at(tuple(AR + (0, 0, .02))).zoned('trim') for a in (90, 210, 330)]), 'gold', 'arrow', line=.5, contact=.1)
ghost(f, 'arrow')

f.coat('skin', '#ffb088', shade='#e0508a', hi='#fff0d0', dots=.7, glow=.05, **N0); f.coat('maw', '#c02060', shade='#8a1050', light=0, line=.35, crease=0, ao=.2, glow=.2, **N0); f.coat('dark', '#2a0f50', shade='#1a0838', **N0); f.coat('hair', '#ff4f9a', shade='#a0149a', hi='#ffd0e8', shine=.15, **N0); f.coat('tunic', '#7a34e0', shade='#34108a', hi='#d0a8ff', shine=.08, **N0); f.coat('trim', '#ff8a4a', shade='#d02a6a', hi='#ffe8b0', shine=.08, **N0); f.coat('trim2', '#ffd0a0', shade='#e0607a', **N0)
f.coat('hose', '#4ae0d8', shade='#1f6ac0', hi='#e0ffff', **N0); f.coat('boot', '#5a22b8', shade='#26087a', hi='#c8a0ff', shine=.25, **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.5, glow=.05, **N0); f.coat('string', '#ffffff', shade='#c8b0ff', glow=.5, ao=0, **N0); f.coat('glass', '#c8f8ff', shade='#6ac0f8', hi='#ffffff', shine=.6, glow=.4, ao=0, **N0); hotrune(f, 'rune')


@f.under
def pattern(t):
    P = t.P; T = t.at('torso'); v = (P[:, 2] > 0) * t.edge(np.abs(P[:, 0]) - .075 * ss(1.17, 1.43, P[:, 1])) * (P[:, 1] > 1.17); t.fill(T * v, '#ffb088'); g = np.mod(np.floor((P[:, 1]) / .052), 2); t.fill(T * (1 - v) * t.edge(np.abs(np.mod(np.arctan2(P[:, 0], P[:, 2] * 1.4) / TAU * 9 + .5 * g, 1) - .5) * .09 + (np.mod(P[:, 1] / .052, 1)) * .036 - .030) * .7, '#9a5af8')
    h = t.at('hose') * t.at('legL', 'legR'); t.fill(h * t.bands(P[:, 1] + .02 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 2), .105, .45), '#ff5fa8'); q = t.at('hair'); a = np.arctan2(P[:, 1] - 1.74, P[:, 2] - .02); r = np.hypot(P[:, 1] - 1.74, P[:, 2] - .02); t.fill(q * t.edge(np.abs(np.mod(r * 15 + a * 1.1 + np.abs(P[:, 0]) * 4, 1) - .5) * .06 - .008), '#ff9ad0'); t.fill(q * t.edge(np.abs(np.mod(r * 15 + a * 1.1 + np.abs(P[:, 0]) * 4 + .5, 1) - .5) * .06 - .005), '#c01a9a')
    s = t.at('head') * t.at('skin'); t.fill(s * t.edge(np.hypot(np.abs(P[:, 0]) - .066, P[:, 1] - 1.588) - .022) * (P[:, 2] > .02) * .8, '#ff6a8a'); t.fill(s * ss(.24, .36, np.abs(P[:, 0])) * .7, '#ff5a8a')
    d = P - MC; m = t.at('glass'); t.fill(m * (np.abs(np.mod((d[:, 0] + d[:, 1]) / .11, 1) - .3) < .14), '#ffffff')


@f.over
def ink(t):
    P = t.P; T = t.at('torso'); t.fill(T * (P[:, 2] > 0) * (P[:, 1] > 1.165) * t.line(np.abs(P[:, 0]) - .075 * ss(1.17, 1.43, P[:, 1]), .0042), '#2a0a5a'); t.stroke([(.028, 1.556, .122), (.046, 1.566, .112), (.054, 1.582, .100)], .0028, '#a0184a', on='head')


def noarrow(p): put(p, 'arrow', p.where('hips')); return gone(p, 'arrow')                                                          # noqa: E302
SW = [(['quiff', 'quiff2'], 2.6, .22, .8), (['earL'], 3., .2, .8), (['earR'], 3., .2, .8)]


def hold(p, M=(0, 0, 0), draw=0., glass=1.):
    """Bow in the left hand with attitude M; draw 0..1 = string pulled; glass = size of the mirror (0 = broken)."""
    R = rot(M); p.face('handL', R @ rot((-90, 0, 0))); put(p, 'bow', p.where('handL', HOLE), M)
    if glass < .02: gone(p, 'mirror')
    elif glass != 1: p.size('mirror', glass)
    return p


def reach(p, q, at, pole=None, M=(0, 0, 0)): p.ik('arm' + q, 'fore' + q, 'hand' + q, at, pole or ((-1 if q == 'L' else 1) * .9, -.8, -.4)); p.face('hand' + q, rot(M) @ rot((-90, 0, 0))); return p
def smug(p, k=1.): p.rot('browL', 0, 0, 10 * k); p.move('browL', y=.012 * k); p.rot('browR', 0, 0, 16 * k); return p              # noqa: E302
def aimed(p, k, pull, kiss=0., glass=1.):
    """k = how far he stands in the shot (sideways, bow up), pull = string at the cheek, kiss = right hand at the lips."""
    p.move('hips', y=-.035 * k, z=-.02 * k); p.rot('hips', 0, 62 * k); legs(p, (.05 * k, 0, .17 * k, 0), (.05 * k, 0, -.17 * k, 0)); p.rot('chest', -4 * k, 14 * k, 0); p.rot('head', 0, -70 * k, 5 * k); c = p.where('chest', (0, 1.41, 0)); L0, R0 = p.where('handL'), p.where('handR')
    p.ik('armL', 'foreL', 'handL', lerp(L0, c + V3(-.02, .02, .58), k), (-1, -.5, 0)); hold(p, (0, 0, -8 * k), 0, glass); n0 = p.where('nock'); cheek = p.where('jaw') + V3(.075, .0, .02); n = lerp(n0, cheek + V3(0, 0, .02), pull)
    if pull > .01: put(p, 'nock', n)
    h = lerp(R0, n + V3(.02, 0, -.10), min(1, k * 1.2) if kiss <= 0 else min(1, pull * 1.6)); h = lerp(h, p.where('jaw') + V3(.0, .0, .10), kiss); p.ik('armR', 'foreR', 'handR', h, (1, .2, -.8)); w = max(pull, kiss)
    if w > .05: p.face('handR', rot((-90 * w, -20 * kiss, 0)))
    if pull > .05: d = p.where('bow') + V3(.0, .03, .02) - n; d /= np.linalg.norm(d); put(p, 'arrow', n); p.face('arrow', look(d) @ rot((90, 0, 0)).T if False else rot((-np.degrees(np.arcsin(d[1])), np.degrees(np.arctan2(d[0], d[2])), 0)))
    else: noarrow(p)
    return p


def idle(p, t, u): b = wave(u, 2); noarrow(p); p.rot('hips', 0, 14, -5 + 2 * wave(u, 1)); p.move('hips', x=.02, y=-.012); legs(p, (.05, 0, .09, 0), (.02, 0, -.02, 0)); p.rot('chest', -4 + 1.5 * b, -8, 7); p.rot('head', -8, -6 + 20 * wave(u, 1), -7 + 5 * wave(u, 1, .2)); blink(p, u, .48, .56); smug(p, .8); hip = p.where('hips') + V3(.15, .03, .02); p.ik('armR', 'foreR', 'handR', hip, (1, .1, -.5)); p.rot('armL', -38 + 3 * b, 0, -14); p.rot('foreL', -58); hold(p, (6, 10, 8 + 2 * b))
f.clip('idle', 2.4, loop=True, fn=idle, follow=SW)


def move(p, t, u): c, s_ = np.cos(TAU * u), wave(u, 1); noarrow(p); p.move('hips', x=.03 * s_, y=-.02 + .018 * np.cos(TAU * 2 * u)); p.rot('hips', 0, 12 * c, 8 * s_); gait2(p, u, 1.25, .13, .56, 24, side=-.035); p.rot('chest', -6, -20 * c, -7 * s_); p.rot('head', -6, 8 * c, 5 * s_); arm2(p, 'R', 28 * c, 8, 20 + 14 * c); p.rot('armL', -40 - 10 * c, 0, -14); p.rot('foreL', -52); smug(p, .7); hold(p, (8, 10, 8 + 3 * s_))
f.clip('move', .95, loop=True, fn=move, events=dict(step=.02), follow=SW)


def look_in(p, u, k=1., glass=1.):                                                                                                 # the mirror at eye level, one hand for the hair
    b = wave(u, 2); p.rot('hips', 0, 24 * k, -4 * k); p.move('hips', x=.02 * k, y=-.012); legs(p, (.05 * k, 0, .10 * k, 0), (.02 * k, 0, -.03 * k, 0)); p.rot('chest', -6 * k, -6 * k, 5 * k + 1.5 * b); p.rot('head', -4 * k, (-22 + 16 * wave(u, 1)) * k, (8 * wave(u, 1, .25)) * k); L0, R0 = p.where('handL'), p.where('handR'); c = p.where('head', (0, 1.64, .08))
    p.ik('armL', 'foreL', 'handL', lerp(L0, c + V3(-.10, -.36, .40), k), (-1, -.8, 0)); hold(p, (-6 * k, -8 * k, 0), 0, glass); q = p.where('quiff', (.10, 1.86, .09)); p.ik('armR', 'foreR', 'handR', lerp(R0, q + V3(.03, .04 * wave(u, 2, .1), .09 * wave(u, 2, .35)), k), (1, .1, -.3)); p.rot('handR', 0); p.face('handR', rot((-150 * k, 0, 30 * k))); noarrow(p); smug(p, 1.2 * k); return p


f.clip('admire', 2.4, loop=True, fn=lambda p, t, u: (p.rot('lidL', 12 + 8 * wave(u, 1)), p.rot('lidR', 12 + 8 * wave(u, 1) + 60 * bump(u, .66, .76)), look_in(p, u)), follow=SW)
f.clip('spawn', 1.1, fn=lambda p, t, u: (lambda k: (p.size('root', key(t, (0, .02), (.25, 1.05, 'out'), (.4, 1), (1.1, 1))), p.rot('root', 0, 720 * (1 - key(t, (0, 0), (.6, 1, 'out'), (1.1, 1)))), p.move('hips', y=.10 * bump(t, .3, .6) - .05 * bump(t, .55, .75)), look_in(p, u * 0 + .2, k), p.rot('lidL', 20 * k), p.rot('lidR', 20 * k)))(key(t, (0, 0), (.4, 0), (.7, 1, 'back'), (.9, 1), (1.1, .0))), follow=SW)
f.clip('hurt', .25, fn=lambda p, t, u: (noarrow(p), p.rot('chest', -14 * hit(u), 12 * hit(u)), p.rot('head', -16 * hit(u), 0, 14 * hit(u)), p.rot('jaw', 30 * hit(u)), p.rot('lidL', -14 * hit(u)), p.rot('lidR', -14 * hit(u)), arm2(p, 'R', -40 * hit(u), 40 * hit(u), 60 * hit(u)), p.rot('armL', -38, 0, -14), p.rot('foreL', -58), hold(p, (6 - 10 * hit(u), 10, 8))), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (noarrow(p), p.move('hips', y=-.05), p.rot('hips', 7 * wave(u, 1), 0, 8 * wave(u, 1, .25)), legs(p, (.08, 0, .05, 0), (.08, 0, -.06, 0)), p.rot('chest', 16, 0, 9 * wave(u, 1, .1)), p.rot('head', 12, 0, 16 * wave(u, 1)), spin_eyes(p, u, 24, 2), p.rot('jaw', 22), p.rot('lidL', -10), p.rot('lidR', -10), arm2(p, 'R', -10, 10 + 6 * wave(u, 1), 10), p.rot('armL', -14 + 8 * wave(u, 1), 0, -10), p.rot('foreL', -20), p.rot('earL', 0, 0, 34), p.rot('earR', 0, 0, -34), hold(p, (28, 10, 20 + 8 * wave(u, 1)))), follow=SW)


def taunt(p, t, u):                                                                                                               # throws the hair back, blows on his nails
    k = key(t, (0, 0), (.22, 1, 'back'), (1.1, 1), (1.4, 0)); w = key(t, (0, 0), (.28, -1), (.42, 1, 'out'), (.60, 0), (1.4, 0)); noarrow(p); p.rot('hips', 0, 14, -5 - 5 * k); p.move('hips', x=.02, y=-.012); legs(p, (.05, 0, .09, 0), (.02, 0, -.02, 0)); p.rot('chest', -4 - 8 * k, -8, 7); p.rot('head', -8 - 10 * k - 8 * w, -6 + 30 * w, -7 + 10 * k); p.rot('quiff', -20 * w, 0, 22 * w); R0 = p.where('hips') + V3(.15, .03, .02); j = p.where('jaw') + V3(.07, -.03, .16); p.ik('armR', 'foreR', 'handR', lerp(R0, j, k), (1, -.3, -.3)); p.face('handR', rot((-120 * k, -40 * k, 0))); p.rot('lidL', 26 * k); p.rot('lidR', 26 * k); smug(p, .8 + .8 * k); p.rot('jaw', 10 * bump(t, .6, .9)); p.rot('armL', -38, 0, -14); p.rot('foreL', -58); hold(p, (6, 10, 8))


f.clip('taunt', 1.4, fn=taunt, follow=SW)
f.clip('tell_shoot', .9, fn=lambda p, t, u: (aimed(p, key(t, (0, 0), (.22, 1, 'back'), (.9, 1)), key(t, (0, 0), (.44, 0), (.64, 1, 'out'), (.9, 1)) + .015 * tremble(t, .6, .66, .9, 14), key(t, (0, 0), (.16, 1), (.28, 1), (.42, 0))), smug(p, 1), p.rot('lidL', 34 * bump(t, .10, .42)), p.rot('lidR', 34 * bump(t, .10, .42)), p.rot('jaw', 14 * bump(t, .26, .42))), follow=SW)
f.clip('do_shoot', .7, fn=lambda p, t, u: (lambda k, l: (aimed(p, k, l), arm2(p, 'R', 46 * bump(t, .1, .5), 30 * bump(t, .1, .5), -10 * bump(t, .1, .5)) if l <= .01 else None, smug(p, 1), p.rot('chest', -8 * bump(t, .08, .4)), p.rot('nock', 0)))(1 - ramp(t, .34, .7), 1. if t < .099 else 0.), events=dict(fire=.10), follow=SW)


def cheeks(p, k, w=0.):                                                                                                           # both hands at the face, mouth wide open
    p.rot('jaw', 34 * k); p.rot('lidL', -12 * k); p.rot('lidR', -12 * k); p.move('browL', y=.022 * k); p.move('browR', y=.022 * k); p.rot('earL', 0, 0, -20 * k); p.rot('earR', 0, 0, 20 * k); j = p.where('head', (0, 1.585, .055))
    for q, s in (('L', -1), ('R', 1)): h = p.where('hand' + q); p.ik('arm' + q, 'fore' + q, 'hand' + q, lerp(h, j + V3(s * (.120 + .01 * w), -.13, .03), k), (s, -.7, .1)); p.face('hand' + q, rot((-160 * k, 0, 0)))
    return p


def laybow(p, k, at=(-.42, .035, .10), M=(4, 30, 90)):                                                                             # the bow on the floor beside him
    a = p.where('handL', HOLE); put(p, 'bow', lerp(a, V3(*at), k) + V3(0, .10 * np.sin(np.pi * min(1, max(0, k))), 0), tuple(np.array(M, float) * k)); gone(p, 'mirror'); return p


def sitpose(p, k): p.move('hips', y=-.855 * k, z=-.10 * k); p.rot('hips', -8 * k); legs(p, (.02 * k, 0, .42 * k, 0), (.02 * k, 0, .34 * k, 0), pole=(0, .6, 1), out=.35); return p


def crossed(p, k):
    if k < .01: return p
    c = p.where('chest', (0, 1.25, .10))
    for q, s, y in (('L', -1, .015), ('R', 1, -.035)): h = p.where('hand' + q); p.ik('arm' + q, 'fore' + q, 'hand' + q, lerp(h, c + V3(-s * .085, y, .085 + .02 * (s > 0)), k), (s, -.6, .25)); p.face('hand' + q, rot((-90 * k, s * 70 * k, 0)))
    return p


f.clip('shatter', .8, fn=lambda p, t, u: (lambda k, s: (noarrow(p), p.rot('chest', -14 * k * (1 - s)), p.rot('head', -12 * k * (1 - s) + 14 * s, 0, 5 * np.sin(t * 40) * k * (1 - s)), sitpose(p, s), cheeks(p, k * (1 - .9 * ramp(t, .62, .8)), np.sin(t * 40)), crossed(p, ramp(t, .62, .8)), laybow(p, key(t, (0, 0), (.1, 0), (.36, 1, 'in'), (.8, 1))) if t > .11 else (p.rot('armL', -38, 0, -14), p.rot('foreL', -58), hold(p, (6, 10, 8)))))(key(t, (0, 0), (.08, 0), (.2, 1, 'out'), (.8, 1)), ramp(t, .42, .72)), events=dict([('break', .10)]), follow=SW)
f.clip('sulk', 2.0, loop=True, fn=lambda p, t, u: (noarrow(p), sitpose(p, 1), p.squash('chest', 1 + .04 * bump(u, .1, .35) - .04 * bump(u, .35, .7)), p.rot('chest', 8 - 10 * bump(u, .1, .35) + 5 * bump(u, .35, .7)), p.rot('head', -10 + 14 * bump(u, .3, .8), 46 - 22 * bump(u, .55, .9), 8), p.rot('lidL', 30), p.rot('lidR', 30), p.rot('browL', 0, 0, -18), p.rot('browR', 0, 0, 18), p.move('browL', y=-.012), p.move('browR', y=-.012), p.rot('earL', 0, 0, 30), p.rot('earR', 0, 0, -30), p.rot('quiff', 14, 0, 0), p.rot('footR', -16 * max(0, wave(u, 4))), crossed(p, 1), laybow(p, 1)), follow=SW)
f.clip('getup', .8, fn=lambda p, t, u: (lambda s, k: (noarrow(p), sitpose(p, s), p.rot('chest', 8 * s), p.rot('head', -10, 46 * s, 8 * s), crossed(p, s * (1 - ramp(t, .0, .2))), p.ik('armL', 'foreL', 'handL', lerp(p.where('handL'), p.where('chest') + V3(-.16, .10, .38), k), (-1, -.8, 0)), laybow(p, 1 - ramp(t, .1, .36)) if t < .36 else hold(p, (-4, 0, 0), 0, key(t, (.36, .0), (.44, .1), (.54, 1.35, 'out'), (.66, 1), (.8, 1))), p.rot('jaw', 16 * bump(t, .45, .75)), smug(p, k), p.rot('lidL', 30 * s), p.rot('lidR', 30 * s)))(1 - ramp(t, .12, .46), key(t, (0, 0), (.2, 0), (.45, 1), (.62, 1), (.8, .3))), events=dict(mirror=.45), follow=SW)


def vault(p, t, u):
    c = bump(t, 0, .24) + bump(t, .70, .9); a = bump(t, .20, .75); w = -360 * ramp(t, .20, .72); p.move('hips', y=-.16 * c); g = .62 * a; legs(p, (.02, g, .12 * a, -20 * a), (.02, g, .02 * a, -20 * a)); p.rot('chest', 22 * c + 20 * a); p.rot('head', 10 * a); arm2(p, 'R', -60 * a + 40 * c, 40 * a); p.rot('armL', -40, 0, -30 * a); p.rot('foreL', -50); noarrow(p); hold(p, (6, 10, 8)); M = rot((-w, 0, 0)); C = V3(0, .95, 0); p.turn('root', M); q = C - M @ C; p.move('root', q[0], q[1] + .34 * a, q[2])
    return p


f.clip('vault', .9, fn=vault, events=dict(step=.20, land=.75), follow=SW)


def die(p, t, u):                                                                                                                 # a hand to the brow, a turn, and down. He has practiced
    k = key(t, (0, 0), (.20, 1, 'back'), (1.3, 1)); d = key(t, (0, 0), (.52, 0), (.98, 1, 'in'), (1.3, 1)); noarrow(p); p.rot('root', -88 * d, 0, 0); p.move('root', y=.10 * d, z=.52 * d); p.rot('hips', 0, 300 * ramp(t, .16, .62) - 300 * 0 - 300 * (t > 9), 0) if False else None; p.rot('chest', -12 * k * (1 - d), 0, 8 * k); p.rot('head', -18 * k * (1 - d), 0, 14 * k); legs(p, (.02, .10 * d, .04 * d, 30 * d), (.02, 0, 0, 30 * d)) if d < .05 else None; b = p.where('head', (.02, 1.70, .10)); p.ik('armR', 'foreR', 'handR', lerp(p.where('handR'), b + V3(.05, .02, .06) if d < .5 else b + V3(.05, .06, -.02), k), (1, .4, 0)); p.face('handR', rot((-88 * d, 0, 0)) @ rot((-150, 0, 60 * k))); p.rot('jaw', 16 * k); p.rot('lidL', 60 * k); p.rot('lidR', 60 * k); p.rot('quiff', 30 * d); p.rot('quiff2', 30 * d); L = p.where('handL'); p.rot('armL', -38 * (1 - d), 0, -14 - 50 * d); p.rot('foreL', -58 * (1 - d)); h = p.where('handL', HOLE)
    hold(p, (6 * (1 - d) - 84 * d, 10, 8)); return p


f.clip('die', 1.3, fn=die, follow=SW[:0])
f.hit('chest', 'capsule', (.20, .52), (0, .13, 0)); f.hit('head', 'sphere', .20, (0, .16, .02)); f.hit('quiff', 'sphere', .15, (0, .09, .03)); f.hit('hips', 'box', (.36, .34, .32), (0, -.08, 0)); f.hit('shinL', 'capsule', (.10, .74), (0, -.12, 0)); f.hit('shinR', 'capsule', (.10, .74), (0, -.12, 0)); f.hit('mirror', 'sphere', .20, (0, .05, .02), 'weak'); f.hit('bow', 'box', (.10, 1.1, .16), (0, 0, -.04), 'soft')
f.point('mouth', 'jaw', (0, 1.55, .125), model=True); f.point('arrow', 'bow', tuple(BW + (0, .03, .10)), model=True); f.point('mirror', 'mirror', tuple(MC), model=True)

if __name__ == '__main__': f.main()
