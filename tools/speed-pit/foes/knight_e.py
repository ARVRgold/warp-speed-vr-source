"""SIR PLUS: the fifth knight of the round table. Four arms, two helmets, one of everything too many, and a sack of spare parts he throws. No two plates have the same color. Glowing crest = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8k import *                                                                                                                # noqa: F401,F403

f = knight('knight_e', 'SIR PLUS', 'Comes with spares.', '#ffb01f', W=1.12, belly=.03, crest=(0, 2.105, -.03), jaw_at=(0, 1.53, .05), hand=210, bones=[('head2', 'head', (0, 1.80, 0)), ('sack', 'hips', (0, .98, -.26)), ('spare', 'handR', (.4, .9, .2))])
S2, E2, W2 = V3(-.262, 1.130, .02), V3(-.440, 1.000, .04), V3(-.470, .870, .20)
for s, q in ((-1, 'L'), (1, 'R')): m = V3(-s, 1, 1); f.bone('brm' + q, 'chest', S2 * m); f.bone('bfr' + q, 'brm' + q, E2 * m); f.bone('bnd' + q, 'bfr' + q, W2 * m)
GR = f.HOLE * (-1, 1, 1); f.sk.head[f.sk.i('spare')] = GR; f.headr, f.headc = .25, (0, .32, .01)
f.more = [('bndL', 'capsule', (.13, .62), (0, .04, .16), 'soft'), ('bndR', 'capsule', (.13, .62), (0, .04, .10), 'soft'), ('sack', 'sphere', .24, (0, .03, -.07), 'soft'), ('handR', 'sphere', .15), ('handL', 'sphere', .15)]
f.crestmid = plume(f, ((0, -.02, .0), (-.02, .10, .02), (.07, .16, -.02), (.02, .235, -.04), (.10, .30, -.07)), (.028, .052, .046, .040, .008))
# ---- two helmets, one on the other, and somebody in each
def helmet(y, r, z1, z2, b, tag):                                                                                                   # noqa: E302
    f.add('helm' + tag, turned([(0, y), (r * .92, y), (r, y + .02), (r * 1.02, y + .17), (r * .90, y + .27), (r * .5, y + .325), (0, y + .335)], 16, zones=['maw', z2, z1, z1, z1, z1]), z1, b, line=1., contact=.5)
    f.add('slit' + tag, sheet(lambda u, v: np.stack([np.sin(np.radians(120 * (u - .5))) * (r * 1.035), y + .135 + .088 * v, np.cos(np.radians(120 * (u - .5))) * (r * 1.035)], 1), 7, 1, .014), 'dark', b, line=.5, contact=.1)
helmet(1.445, .172, 'steel', 'plate', 'head', ''); helmet(1.775, .140, 'plate', 'green', 'head2', '2')                              # noqa: E305
f.eye('eyeL', (-.060, 1.626, .148), .050, 'head', deg=(0, -10, 0), iris='#ff6a1f', pupil=.36, irisr=.56, white='#ffffff', lid='#c83a9a', lidopen=54, lidtilt=6, low=None, glow=1., dens=1.5, n=10)
f.eye('eyeL2', (-.052, 1.952, .112), .052, 'head2', deg=(0, -10, 0), iris='#2ac8f0', pupil=.36, irisr=.56, white='#ffffff', lid=None, low=None, glow=1., dens=1.5, n=10, both=False); f.eye('eyeR2', (.052, 1.956, .114), .046, 'head2', deg=(0, 10, 0), iris='#2ac8f0', pupil=.36, irisr=.56, white='#ffffff', lid=None, low=None, glow=1., dens=1.5, n=10, both=False)
for n in ('eyeL', 'eyeL2', 'eyeR2'): f.get(n).contact = 0; f.get(n).line = .4
f.add('grille', merge(*[rounded((.030, .072, .020), .006, at=(np.sin(np.radians(a)) * .178, 1.510, np.cos(np.radians(a)) * .178), deg=(0, a, 0)) for a in (-36, -12, 12, 36)]), 'green', 'jaw', line=.6, contact=.2); f.add('spout', pipe([(0, 1.86, .135), (0, 1.855, .20), (0, 1.88, .245)], [.034, .026, .032], 7, 5), 'steel', 'head2', line=.7, contact=.3)
# ---- the second pair of arms, thinner, and what they hold
f.add('brmL', pipe([S2 + (.05, 0, 0), S2, E2, W2], [.044, .046, .038, .036], 6, 7), 'mail', Chain(['brmL', 'bfrL'], tuple(W2), .6), line=.8, contact=.5); f.mirror('brmL'); f.add('bvamL', turned([(.040, 0), (.054, 0), (.064, .10), (.050, .104)], 9, at=tuple(lerp(E2, W2, .35)), R=look(W2 - E2)), 'pink', 'bfrL', line=.7, contact=.4); f.mirror('bvamL')
f.again('handL', 'bhandL', 'bndL', pos=tuple(W2 - f.WR)); bh = f.again('handL', 'bhandR', 'bndR'); bh.xf, bh.flip = (lambda m: m.flip().at(tuple((W2 - f.WR) * (-1, 1, 1)))), True
H2 = f.HOLE + W2 - f.WR; f.add('ladle', merge(pipe([H2 + (0, -.05, -.13), H2, H2 + (0, .06, .20), H2 + (0, .10, .30)], [.014, .016, .013, .012], 5, 6), cupola(.078, 0, 88, 9, 4, .010).at((0, 0, 0), (90, 0, 0)).at(tuple(H2 + (0, .10, .37)))), 'green', 'bndL', line=.7, contact=.3)
H3 = H2 * (-1, 1, 1); f.add('spanner', merge(plate([(-.020, -.14), (.020, -.14), (.020, .16), (.058, .20), (.058, .27), (.022, .235), (-.022, .235), (-.058, .27), (-.058, .20), (-.020, .16)], .026, .007).at((0, 0, 0), (78, 0, 0)).at(tuple(H3))), 'steel', 'bndR', line=.7, contact=.3)
# ---- the sack on his back; the part he is about to throw
f.add('sack', merge(turned([(0, .84), (.150, .86), (.195, .97), (.170, 1.10), (.090, 1.17), (.110, 1.215), (0, 1.20)], 11, at=(0, 0, -.335)).zoned('sack'), rounded((.09, .20, .09), .02, (18, 20, -14), (-.05, 1.26, -.34)).zoned('pink'), spring((.05, 1.17, -.33), (.09, 1.36, -.36), .040, .011, 3, 4, 16).zoned('green')), 'sack', 'sack', line=.9, contact=.4)
f.add('spare', merge(turned([(.040, -.12), (.062, -.12), (.078, .02), (.060, .03)], 9).zoned('steel'), globe((0, -.165, 0), (.060, .064, .060), 8, 6).zoned('plate'), ring((0, .05, 0), .056, .018, 9, 4).zoned('pink')).at((0, 0, 0), (90, 0, 0)).at(tuple(GR)), 'steel', 'spare', line=.8, contact=.2); ghost(f, 'spare')
f.add('patch', merge(rounded((.11, .10, .016), .006, (-4, -14, 8), (-.120, 1.17, .225)).zoned('pink'), rounded((.09, .11, .016), .006, (2, 16, -10), (.125, 1.07, .238)).zoned('green')), 'pink', 'chest', line=.8, contact=.4)

paint(f, ('#2ab0e0', '#1a2f9a', '#d0fbff'), ('#ff9a2a', '#b82a4a', '#ffeeb0'), ('#8a4ae0', '#34128a', '#dcb8ff'), ('#9ae82a', '#1f8a5a', '#f2ffc0'), ('#ffd8a8', '#d8607a', '#ffffff')); f.coat('glove', '#ffd8a8', shade='#e0708a', hi='#ffffff', ao=.15, crease=.2, line=.8, **N0); f.coat('pink', '#ff5fb0', shade='#9a1a8a', hi='#ffd8ec', shine=.2, **N0); f.coat('green', '#a0f03a', shade='#1f8a5a', hi='#f6ffd0', shine=.2, **N0); f.coat('sack', '#e08a5a', shade='#8a2a5a', hi='#ffd8a0', **N0); f.coat('dark', '#24105a', shade='#120638', light=0, **N0)


@f.under
def pattern(t):
    P = t.P; rings(t, 'mail', '#4a1a9a'); T = t.at('torso') * t.at('steel'); t.fill(T * (P[:, 0] > .02 + .03 * np.sin(P[:, 1] * 30)), '#ff9a2a'); t.fill(t.at('tassL') * (P[:, 0] < 0) * (P[:, 2] > 0), '#ffb84a'); t.fill(t.at('sack') * t.bands(P[:, 1] + P[:, 0], .06, .3) * .5, '#ffb07a')


@f.over
def ink(t): t.stitch([(.02, 1.33, .17), (.045, 1.25, .21), (-.005, 1.15, .25), (.045, 1.05, .25), (.01, .96, .2)], w=.0045, color='#24105a', cross=True, on='torso')


def low(p, a=0., b=0., la=0., lb=0.): p.rot('brmL', a, 0, -la); p.rot('brmR', b, 0, lb); return p                                 # the second pair of arms: a, b forward (-), la, lb sideways


def carry(p, u, k): arm2(p, 'L', -34 + 14 * k, 40, 66, 4); arm2(p, 'R', -34 - 14 * k, 40, 66, 4); low(p, 6 - 22 * k, 6 + 22 * k, 20, 20); return p


def plus(p, t, u, n):
    p.rot('head2', 4 * wave(u, 2), -34 * wave(u, 1, .1) if n in ('idle', 'sit', 'stun') else 0, 6 * wave(u, 2, .3) if n in ('idle', 'sit', 'move') else 0)
    if n not in ('tell_trick', 'do_trick'): put(p, 'spare', p.where('sack', (0, 1.0, -.33))); gone(p, 'spare')
    if n == 'idle': blink(p, u, .62, .68)
    if n in ('stagger', 'flung'): w = TAU * u; low(p, 50 * np.cos(w), -50 * np.cos(w), 50 + 20 * np.sin(w), 50 - 20 * np.sin(w)); p.move('head2', y=.05 + .03 * np.sin(2 * w)); p.rot('jaw', 14)
    if n == 'stun': spin_eyes(p, u, 22, 2); p.rot('head2', 0, 360 * u, 0)
    if n == 'hurt': p.move('head2', y=.07 * hit(u)); p.rot('jaw', 20 * hit(u))
    if n == 'jump': p.move('head2', y=.08 * bump(t, .55, .85)); low(p, -40 * bump(t, .15, .7), -40 * bump(t, .15, .7), 40 * bump(t, .15, .7), 40 * bump(t, .15, .7))
    if n == 'die': h = ramp(t, .4, .85); low(p, 20 * h, 20 * h, 24 * h, 24 * h); p.move('head2', y=.18 * h, x=.06 * h); p.rot('head2', 20 * h, 0, 30 * h)


add = common(f, carry, plus, SW=[(['sack'], 2.0, .3, .5)])
add('taunt', 1.4, lambda p, t, u: (lambda k, w: (stand(p, .02 * abs(w)), carry(p, 0, 0), arm2(p, 'L', -40 * k, 30 * k, 60 * k, 40 * k, 14 * w), arm2(p, 'R', -40 * k, 30 * k, 60 * k, 40 * k, 14 * w), low(p, -30 * k, -30 * k, (34 + 18 * w) * k, (34 - 18 * w) * k), p.rot('head', 0, 14 * w, 7 * w), p.rot('head2', 0, -28 * w, -12 * w), p.rot('jaw', 10 * k)))(key(t, (0, 0), (.22, 1, 'back'), (1.1, 1), (1.4, 0)), np.sin(t * 17) * bump(t, .05, 1.35)))
ARMS = [('R', 'handR', f.HOLE * (-1, 1, 1)), ('L', 'handL', f.HOLE), ('R2', 'bndR', H3)]


def loaded(p, k): stand(p, -.05 * k, -.04 * k, .08, .05 + .08 * k); carry(p, 0, 0); p.rot('chest', -13 * k); p.rot('head', 6 * k); arm2(p, 'R', -150 * k, 24 * k, 60 * k); arm2(p, 'L', -150 * k, 24 * k, 60 * k); low(p, 0, -120 * k, 26 * k, 30 * k); p.rot('bfrL', 0, 0, 0); return p


def inhand(p, i, k=1.): _, b, h = ARMS[i]; put(p, 'spare', p.where(b, h), (70, 0, 0)); return p.size('spare', max(.02, k))


def tell(p, t, u): k = key(t, (0, 0), (.16, 0), (.46, 1, 'back'), (.8, 1)); b = bump(t, 0, .32); loaded(p, k); arm2(p, 'R', 60 * b, 0, 0); arm2(p, 'L', 60 * b, 0, 0); p.rot('chest', 10 * b); inhand(p, 0, ramp(t, .16, .3)); s = tremble(t, .46, .55, .8); p.rot('head2', 0, 30 * s, 0); p.rot('chest', 1.5 * s)


add('tell_trick', .8, tell)


def do(p, t, u):
    k = 1 - ramp(t, .60, .95); loaded(p, k); T = (.15, .35, .55); a = [key(t, (0, 0), (max(0, x - .10), 0), (x + .02, 1, 'in'), (x + .12, 1), (x + .34, 0)) * min(1, k * 1.5) for x in T]; arm2(p, 'R', 100 * a[0], -14 * a[0], -50 * a[0]); arm2(p, 'L', 100 * a[1], -14 * a[1], -50 * a[1]); p.rot('brmR', 60 * a[2], 0, 0); p.rot('bfrR', -30 * a[2]); p.rot('chest', 16 * max(a), 24 * (a[1] - a[0] - .6 * a[2]), 0); p.rot('head2', 0, 20 * (a[0] - a[1]), 0); p.rot('jaw', 18 * max(a))
    i = next((j for j, x in enumerate(T) if t < x - 1e-3), None)
    if i is None: put(p, 'spare', p.where('sack', (0, 1.0, -.33))); gone(p, 'spare')                                              # noqa: E702
    else: inhand(p, i, 1. if i == 0 else ramp(t, T[i - 1] + .02, T[i - 1] + .08))


add('do_trick', 1.0, do, events=[(.15, 'fire'), (.35, 'fire'), (.55, 'fire')])
f.point('mouth', 'jaw', (0, 1.51, .19), model=True); f.point('trick', 'spare', tuple(GR), model=True)
if __name__ == '__main__': f.main()
