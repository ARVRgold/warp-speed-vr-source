"""ALLEYGATOR: he lives in the trash can, wears the lid as a hat and rubber boots against the wet. He eats whatever flies into his mouth, also what is not food; then his belly swells out over the rim, hot pink, and he holds it with both hands."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9 import *                                                                                                                 # noqa: F401,F403
from _f1b import lay

f = Foe('alleygator', 'ALLEYGATOR', 'Collection is on Tuesdays. He collects.', floor=FLOOR, size=2.1, radius=.55, height=2.2, tex=1024, pen=.0092, accent='#3ae06a', stats=dict(hp=280, speed=1.1), stride=.8, aim='body', aimLimit=(34, 14), outline=1.05, pitch=6); manyhits()
J = V3(0, 1.72, .02); NB_ = ['neck', 'neck1', 'neck2']; A0 = V3(0, .98, -.02); LEAN = -13
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .30, 0)); f.bone('body', 'hips', (0, .60, 0)); f.bone('belly', 'body', (0, .82, .02))


def swan(h, fwd, up=.34, back=.24, a=A0): return a, a + (0, up, -.12), h - np.asarray(fwd) * back + (0, .02, 0), h                 # noqa: E302
def bez(a, b, c, d, t): t = np.asarray(t, float)[..., None]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d                                                    # noqa: E302


NR = bez(*swan(J, V3(0, .15, 1)), np.linspace(0, 1, 4)); [f.bone(b, 'body' if k == 0 else NB_[k - 1], tuple(NR[k])) for k, b in enumerate(NB_)]
f.bone('head', 'neck2', tuple(J)); f.bone('jaw', 'head', (0, 1.700, .07)); f.bone('tongue', 'jaw', (0, 1.705, .30)); f.bone('tongue1', 'tongue', (0, 1.700, .52)); f.bone('lid', 'head', (0, 2.03, -.03))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('arm' + q, 'body', (s * .30, 1.02, .08)); f.bone('fore' + q, 'arm' + q, (s * .58, .98, .20)); f.bone('hand' + q, 'fore' + q, (s * .40, 1.13, .42)); f.bone('leg' + q, 'hips', (s * .17, .32, 0)); f.bone('shin' + q, 'leg' + q, (s * .18, .21, .02)); f.bone('foot' + q, 'shin' + q, (s * .18, .09, 0))
TL = [V3(0, .44, -.34), V3(0, .30, -.60), V3(0, .20, -.88), V3(0, .24, -1.16), V3(0, .42, -1.36)]; [f.bone('tail' + (str(k) if k else ''), 'body' if k == 0 else 'tail' + (str(k - 1) if k > 1 else ''), tuple(TL[k])) for k in range(4)]; TB = ['tail', 'tail1', 'tail2', 'tail3']

# ---- the can
f.add('can', turned([(0, .215), (.325, .215), (.340, .225), (.345, .270), (.332, .285), (.350, .480), (.366, .495), (.368, .530), (.356, .545), (.376, .780), (.392, .795), (.394, .830), (.381, .845), (.398, 1.050), (.424, 1.058), (.428, 1.085), (.412, 1.104), (.384, 1.090), (.372, .980), (.340, .700), (0, .690)], 20, zones=['can'] * 16 + ['in'] * 4), 'can', 'body', line=1., contact=.5)
f.add('earsL', pipe([(-.375, .70, .0), (-.455, .70, .0), (-.470, .82, .0), (-.392, .82, .0)], .017, 6, 7), 'can', 'body', line=.8, contact=.4); f.mirror('earsL')
f.add('fish', merge(pipe([(.24, 1.065, .375), (.255, .96, .405), (.245, .81, .385)], .009, 4, 4), *[pipe([(.255 - w * .5 + dx, y - .012, .400), (.255 + dx, y + .010, .412), (.255 + w * .5 + dx, y - .012, .390)], .0065, 3, 2) for y, w, dx in ((1.00, .070, 0), (.95, .100, 0), (.90, .085, 0), (.85, .055, -.004))], plate([(-.055, -.075), (0, -.045), (.055, -.075), (.032, 0), (-.032, 0)], .012, .003, at=(.243, .805, .387), deg=(-8, 0, 0)), globe((.235, 1.085, .388), (.052, .058, .020), 8, 4)), 'bone', 'body', line=.7, contact=.3)

# ---- the belly he keeps in there
f.add('belly', globe((0, .82, .02), (.315, .30, .315), 16, 10), 'hot', 'belly', line=1., contact=.2, dens=.9); f.add('navel', ring((0, .80, .330), .034, .012, 9, 4, deg=(90, 0, 0)), 'hot', 'belly', line=.7, contact=.3)

# ---- the gator: neck, long face, eyes on stalks
f.add('neck', pipe(bez(*swan(J, V3(0, .15, 1)), np.linspace(0, 1, 14)), [.150, .150, .148, .146, .145, .145, .148, .150, .150, .148, .145, .140, .135, .130], 11, 13, cap='flat'), 'skin', Chain(NB_ + ['head'], tuple(J + (0, .02, .3)), .8), line=1., contact=.5)
f.add('spikes', same([horn(tuple(q + (0, 0, -.135)), tuple(q + (0, .035, -.225)), .040, n=5, rows=3, flat=.6) for q in bez(*swan(J, V3(0, .15, 1)), np.array([.32, .50, .68]))]), 'ridge', Chain(NB_, tuple(J), .3), line=.8, contact=.4)
U = Sculpt(res=.0105, zone='skin', bone='head'); U.add(ell((0, 1.800, .13), (.190, .150, .215))).add(ell((0, 1.775, .45), (.150, .092, .42)), .05).add(ell((0, 1.775, .77), (.128, .086, .115)), .04); U.pair(ell((-.108, 1.940, .165), (.098, .092, .098)), .03).pair(ell((-.056, 1.858, .800), (.044, .034, .046)), .02); U.cut(box((0, 1.610, .62), (.30, .098, .56), .0), .006, 'maw'); U.pair(ell((-.056, 1.880, .845), (.016, .014, .024)), .006, 'maw', op=1) if False else None
f.sculpt('skull', U, tris=770, weights='head', contact=.6)
L = Sculpt(res=.0105, zone='skin', bone='jaw'); L.add(ell((0, 1.690, .43), (.146, .078, .40))).add(ell((0, 1.688, .75), (.124, .070, .11)), .04).add(ell((0, 1.690, .10), (.135, .095, .12)), .05); L.cut(box((0, 1.805, .55), (.30, .100, .60)), .006, 'maw').cut(ell((0, 1.720, .46), (.105, .040, .34)), .01, 'maw'); f.sculpt('jaw', L, tris=390, weights='jaw', contact=.6)
def rim_(y, k=1.): return [(s * x * k, y, z) for s, x, z in ((-1, .130, .30), (-1, .128, .50), (-1, .118, .72), (-1, .085, .835), (1, .0, .868), (1, .085, .835), (1, .118, .72), (1, .128, .50), (1, .130, .30))]                  # noqa: E302
f.add('teethU', teeth(rim_(1.712), 15, .062, r=.020, seed=2, sharp=True, k=4), 'bone', 'head', line=.7, contact=.3); f.add('teethD', teeth(rim_(1.704, .93), 12, .052, out=(0, 1, 0), r=.018, seed=5, sharp=True, k=4), 'bone', 'jaw', line=.7, contact=.3)
f.add('tongue', pipe([(0, 1.700, .16), (0, 1.712, .34), (0, 1.710, .52), (0, 1.700, .68)], [.060, .072, .070, .040], 8, 7, flat=.36, up=(0, 1, 0)), 'tongue', Chain(['tongue', 'tongue1'], (0, 1.70, .7), .8), line=.8, contact=.3, wobble=.4)
f.eye('eyeL', (-.108, 1.955, .195), .086, 'head', deg=(-4, -8, 0), iris='#ffb01a', pupil=.60, irisr=.70, slit=.42, white='#fffbe0', lid='#25a85a', lidopen=28, lidtilt=12, glow=.75, n=12, dens=1.4); c = f.coats_['lidL']; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = .22; f.get('eyeL').contact = 0; puffy(f)

# ---- the hat
HM = lambda m: m.at(pos=(0, -2.03, 0)).at(deg=(LEAN, 0, 5)).at(pos=(0, 2.03, -.05))                                                 # noqa: E731
f.add('lid', HM(turned([(0, 1.990), (.392, 1.990), (.400, 1.985), (.436, 1.985), (.444, 2.000), (.444, 2.032), (.430, 2.044), (.370, 2.050), (.330, 2.075), (.315, 2.080), (.200, 2.110), (0, 2.122)], 18, zones=['in'] * 2 + ['can'] * 9)), 'can', 'lid', line=1., contact=.5); f.add('knob', HM(pipe([(-.090, 2.095, 0), (-.085, 2.160, 0), (.085, 2.160, 0), (.090, 2.095, 0)], .017, 6, 8)), 'can', 'lid', line=.8, contact=.4)

# ---- arms that hold the rim, boots, a tail out of the back
f.add('armL', pipe([(-.22, .98, .02), (-.36, 1.05, .10), (-.55, .99, .19), (-.52, 1.06, .33), (-.40, 1.13, .42)], [.075, .074, .070, .062, .056], 7, 9), 'skin', Chain(['armL', 'foreL', 'handL'], (-.32, 1.16, .46), .5), line=.9, contact=.5)
H = Sculpt(res=.0090, zone='skin', bone='handL'); H.add(ell((-.385, 1.140, .425), (.072, .058, .062))); [H.add(tube([(-.385 + x, 1.150, .400 + .02 * abs(x) / .05), (-.375 + x * 1.2, 1.150, .355), (-.372 + x * 1.25, 1.110, .335)], .027), .012) for x in (-.050, .002, .052)]; f.sculpt('handL', H, tris=190, weights='handL', contact=.5)
f.add('clawL', same([horn((-.372 + x * 1.25, 1.112, .338), (-.370 + x * 1.3, 1.055, .336), .017, n=5, rows=3) for x in (-.050, .002, .052)]), 'bone', 'handL', line=.6, contact=.3); f.mirror('armL', 'handL', 'clawL')
B = Sculpt(res=.0105, zone='boot', bone='footL'); B.add(ell((-.185, .085, .075), (.105, .075, .155))).add(cone((-.180, .11, -.01), (-.178, .245, .0), .092, .100), .04).keep(plane((0, -1, 0), -.030), .01); B.welt(plane((0, 1, 0), .235), .012, .014); f.sculpt('bootL', B, tris=230, weights=lambda V: (lambda k: dict(footL=1 - k, shinL=k))(ss(.15, .27, V[:, 1])), contact=.6); f.add('soleL', plate([(np.sin(a) * .115, np.cos(a) * .185) for a in np.arange(14) / 14 * TAU], .036, .010, at=(-.185, .020, .055), deg=(90, 0, 0)), 'sole', 'footL', line=.9, contact=.4); f.mirror('bootL', 'soleL')
f.add('tail', pipe([V3(0, .50, -.24)] + TL, [.135, .128, .110, .086, .056, .010], 8, 13), 'skin', Chain(TB, tuple(TL[4]), .8), line=1., contact=.5); tq = spline(np.array(TL), 40); f.add('fins', same([horn(tuple(tq[k] + (0, .10 - .0016 * k, 0)), tuple(tq[k] + (0, .20 - .0022 * k, -.05)), .040 - .0005 * k, n=5, rows=3, flat=.55) for k in (3, 10, 17, 24, 31)]), 'ridge', Chain(TB, tuple(TL[4]), .5), line=.8, contact=.4)

N0 = dict(grime=0, scuff=0); f.coat('skin', '#34d862', shade='#0f5a78', hi='#e0ffb0', shine=.12, glow=.05, grime=.1, scuff=.1); f.coat('ridge', '#ff7a2a', shade='#9a2a4a', hi='#ffe0a8', shine=.2, glow=.08, **N0); f.coat('can', '#a8a8ff', shade='#3a2a9a', hi='#ffffff', shine=.55, grime=.35, scuff=.6); f.coat('in', '#3a2a7a', shade='#160c40', light=0, grime=0); f.coat('bone', '#fff6e0', shade='#c890c0', hi='#ffffff', glow=.15, **N0); pink(f, 'hot'); f.coat('maw', '#a01850', shade='#4a0630', glow=.10, light=.2, **N0)
f.coat('tongue', '#ff7ab0', shade='#a82a7a', hi='#ffd8ea', shine=.5, glow=.12, **N0); f.coat('boot', '#ff4a3a', shade='#8a1050', hi='#ffd0b8', shine=.6, glow=.05, **N0); f.coat('sole', '#ffe8c8', shade='#b87ab0', **N0)


@f.under
def pattern(t):
    P = t.P; s = t.at('skin'); X, Y, Z = P.T; a = np.abs(X); face = (Y > 1.60) * (Z > .02); neck_ = (Y > .9) * (Y < 1.72) * (Z < .16) * (a < .17); tail = (Z < -.2) * (Y < .7)
    C = bez(*swan(J, V3(0, .15, 1)), np.linspace(0, 1, 60)); k = near(P, C); front = neck_ * (Z > C[k, 2] + .045); t.fill(s * front, '#ffe9b0'); t.fill(s * front * (np.mod(Y / .062, 1) < .13), '#d8a05a')
    t.fill(s * face * (Y < 1.690) * (Z > .1), '#ffe9b0'); q = spline(np.array(TL), 60); j = near(P, q); t.fill(s * tail * (Y < q[j, 1] - .035), '#ffe9b0')
    n = t.noise(9, 1, 4); t.fill(s * (n > .62) * ~((face * (Y < 1.70)) > 0) * ~(front > 0) * ~((tail * (Y < q[j, 1] - .02)) > 0), '#1fae62'); [t.fill(s * t.edge(np.hypot(X - sx * .056, Z - .838) - .017) * (Y > 1.86), '#0f3a50') for sx in (-1, 1)]
    h = t.at('hot'); t.fill(h * (np.mod(Y / .075, 1) < .16) * (Z > .05), '#ffc0e2'); c = t.at('can'); an = np.arctan2(X, Z); t.fill(c * (Y < 1.05) * (np.mod(an / TAU * 22, 1) < .10) * (np.abs(np.mod((Y - .33) / .30, 1) - .30) < .26), '#6a5ad8')


@f.over
def ink(t): lids(t, f, color='#25a85a', lines=())


# ================================================================================================ moves: a barrel that waddles, a neck that does what it wants
def _o(M): u, _, v = np.linalg.svd(M); return u @ v


def before(p, g, to, Ro):
    A, T = p.world(); k = p.sk.i('body'); own = lambda q: T[k] + A[k] @ (np.asarray(q, float) - p.sk.head[k]); R = Ro @ rot(g['HA']); h = to(g['HP']); d = R @ V3(0, .15, 1); a = own(A0 + (0, g['nk'][2], 0)); u = _o(A[k]) @ V3(0, 1, -.35)                # noqa: E731
    Q = bez(a, a + u * g['nk'][0], h - d * g['nk'][1], h, np.linspace(0, 1, 40)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; Q = np.stack([np.interp(np.linspace(0, L[-1], 4), L, Q[:, j]) for j in range(3)], 1); lay(p, NB_, list(Q), tuple(J)); p.face('head', R); A2, T2 = p.world(); e, n = p.sk.i('neck2'), p.sk.i('head'); p.c[n, 3:6] += np.linalg.solve(A2[e], h - T2[n]); p._w = None
    [p.rot(b, 0, g['tl'][0], 0) for b in TB]; [p.rot(b, g['tl'][1]) for b in TB]; p.size('tail', 1, 1, g['tl'][2]); return g


R_ = Puppet(dict(LH=[-.40, 1.13, .42], RH=[.40, 1.13, .42], LF=[-.18, .09, 0], RF=[.18, .09, 0], lf=[0, -14, 0], rf=[0, 14, 0], le=[-1, .1, -.1], re=[1, .1, -.1], HP=J, HA=[4, 0, 0], nk=[.34, .24, 0], tl=[0., 0., 1.], lid=[0.], hat=[0., 0., 0.], look=[0., 0.], bl=[.80, 0., 0.], tg=[0.], hs=[1.]), knee=(.6, 0, 1), before=before,
            after=lambda p, g, to, Ro: ([p.rot('lid' + q, g['lid'][0]) for q in 'LR'], p.move('lid', y=g['hat'][0]), p.rot('lid', g['hat'][1], 0, g['hat'][2]), [p.rot('eye' + q, -g['look'][1], g['look'][0]) for q in 'LR'], p.size('belly', g['bl'][0]), p.move('belly', y=g['bl'][1], z=g['bl'][2]), p.rot('tongue', g['tg'][0]), p.size('head', g['hs'][0])))
mk, on, track = R_.mk, R_.on, R_.track; I0 = mk(); FO = [(['lid'], 3.6, .35, .3), (['tongue', 'tongue1'], 3., .3, .4)]


def idle(p, t, u):
    s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[.02 * s, 0, 0], hr=[0, 0, 1.6 * s], HP=J + (.05 * s, .02 * np.sin(2 * TAU * u), .02 * c), HA=[4 + 3 * np.sin(2 * TAU * u + 1), 14 * np.sin(TAU * u + .4), -4 * s], jaw=5 + 5 * np.sin(TAU * u * 2 + .6), look=[14 * np.sin(TAU * u + 1.), 0], tl=[7 * np.sin(TAU * u), 0, 1])); [p.rot(b, 0, 8 * np.sin(TAU * u - .8 * k), 0) for k, b in enumerate(TB)]; blink(p, u, .28, .34, 66); blink(p, u, .37, .42, 66)


f.clip('idle', 2.4, loop=True, fn=idle, follow=FO)


def waddle(p, t, u):
    s, c = np.sin(TAU * u), np.cos(TAU * u); g = {}
    for q, ph, x in (('L', 0., -1), ('R', .5, 1)): z, y, down = stride(u, .8, .13, .58, ph); g[q + 'F'] = [x * .18, .09 + y, z]; g[q.lower() + 'f'] = [0 if down else -16 * bump((u + ph) % 1., .7, 1.0) + 18 * bump((u + ph) % 1., .56, .76), x * 14, 0]
    on(p, mk(hip=[.05 * c, .02 + .03 * abs(s), 0], hr=[3, 13 * s, 10 * c], HP=J + (.02 * c, .02 * abs(s), .06 + .03 * np.sin(2 * TAU * u)), HA=[2 + 5 * np.sin(2 * TAU * u), -6 * s, 4 * c], jaw=8 + 8 * abs(s), look=[0, 0], LH=V3(-.40, 1.13, .42) + (.05 * c, .06 * c, -.06 * s), RH=V3(.40, 1.13, .42) + (.05 * c, -.06 * c, .06 * s), tl=[-9 * s, 0, 1], hat=[.03 * abs(s), 0, 3 * c], **g)); [p.rot(b, 0, -12 * np.sin(TAU * u - .9 * k), 0) for k, b in enumerate(TB)]


f.clip('move', 1.0, loop=True, fn=waddle, events=[(.02, 'step'), (.52, 'step')], follow=FO)
# only the can: boots in, tail in, head in, lid down, two eyes in the gap
HI = mk(hip=[0, -.215, 0], LF=[-.17, .30, .02], RF=[.17, .30, .02], HP=V3(0, .60, -.10), HA=[82, 0, 0], hs=.52, nk=[.02, .05, -.50], jaw=0, LH=[-.16, .66, .10], RH=[.16, .66, .10], tl=[0, 0, .12], hat=[0, 0, 0], bl=[.50, -.18, 0], lid=0, lf=[0, 0, 0], rf=[0, 0, 0])


def seat(p, bone, at, R, k, size=1.):
    """Puts a bone at a place of the can (bind-pose coordinates) whatever its parents do. k = how much."""
    A, T = p.world(); b, n = p.sk.i('body'), p.sk.i(bone); h = p.sk.parent[n]; g = T[b] + A[b] @ (np.asarray(at, float) - p.sk.head[b]); w = T[n] + (g - T[n]) * k; sc = np.cbrt(np.linalg.det(A[h])); own = np.cbrt(np.linalg.det(A[n])); p.c[n, 3:6] = np.linalg.solve(A[h], w - T[h]) - (p.sk.head[n] - p.sk.head[h]); p.c[n, 6:] = (own + (size - own) * k) / sc; p._w = None
    if k > .5: p.face(bone, _o(A[b]) @ R)


def hide(p, k, gap=.085, turn=0., shut=0., tilt=0.):                                                                              # everything that would stick out of the can gets small; the lid lies on the rim, two eyes sit in the gap
    if k <= 0: return
    for b in ('legL', 'legR'): p.size(b, 1 - .55 * k)
    for b in ('armL', 'armR'): p.size(b, 1 - .62 * k)
    p.size('tail', 1 - .7 * k); p.move('tail', z=.22 * k, y=.10 * k); up = lambda b: next(H for n, H in zip(p.sk.names, p.sk.head) if n == b)                                                                      # noqa: E731
    seat(p, 'lid', (0, 1.104 + .045 + gap, 0), rot((-5 - 40 * max(0, gap - .085), 0, tilt)) @ rot((LEAN, 0, 5)).T, k)
    for x, q in ((-1, 'L'), (1, 'R')) if k > .6 else (): seat(p, 'eye' + q, (x * .100, 1.104 + gap * .62, .275), rot((0, turn, 0)), 1, .92); seat(p, 'lid' + q, (x * .100, 1.104 + gap * .62, .275), rot((shut, 0, 0)), 1, .92)


def hidden(p, t, u): s = np.sin(TAU * u); on(p, HI); sh = max(bump(u, .30, .35), bump(u, .66, .70), bump(u, .73, .77)); hide(p, 1, .082 + .012 * s, 26 * float(np.interp(u, (0, .15, .25, .45, .55, .85, 1), (0, 0, 1, 1, -1, -1, 0))), 60 * sh, 1.2 * s)
f.clip('hidden', 2.4, loop=True, fn=hidden)                                                                                       # noqa: E305
f.clip('peek', .8, fn=lambda p, t, u: (on(p, HI), hide(p, 1, key(t, (0, .082), (.18, .20, 'back'), (.58, .20), (.66, .082, 'in'), (.8, .082)), key(t, (0, 0), (.18, 0), (.30, 34, 'ease'), (.44, -34, 'ease'), (.58, 0, 'ease')), -12 * bump(t, .1, .62) + 60 * bump(t, .62, .74), key(t, (0, 0), (.18, 3), (.58, -3), (.66, 0))), p.move('hips', y=.02 * bump(t, .62, .76))))
UPP = mk(hip=[0, .10, 0], HP=J + (0, .30, .04), HA=[-30, 0, 0], jaw=52, LH=[-.66, 1.50, .16], RH=[.66, 1.50, .16], LF=[-.20, .16, .0], RF=[.20, .16, .0], hat=[.46, -20, 0], lid=-20, tl=[0, -18, 1], tg=-20); po = track([(0, HI, None), (.09, mk(HI, hip=[0, -.25, 0]), 'ease'), (.24, UPP, 'out'), (.36, mk(I0, hip=[0, -.04, 0], jaw=20, hat=[.10, 0, 0]), 'in'), (.60, I0, 'ease')])


def pop(p, t, u): on(p, po(t)); hide(p, 1 - ramp(t, .10, .20)); p.squash('body', key(t, (0, 1), (.09, .88), (.20, 1.12), (.38, .92), (.6, 1)))
f.clip('pop', .6, fn=pop, events=dict(burst=.12), follow=FO[1:])                                                                  # noqa: E305
dk = track([(0, I0, None), (.10, mk(hip=[0, .06, 0], HP=J + (0, .10, 0), hat=[.20, 0, 0], lid=-16, LH=[-.5, 1.4, .2], RH=[.5, 1.4, .2]), 'out'), (.32, HI, 'in'), (.5, HI, None)]); f.clip('duck', .5, fn=lambda p, t, u: (on(p, dk(t)), hide(p, ramp(t, .16, .30)), p.rot('root', 0, 0, 5 * np.sin(t * 40) * bump(t, .30, .5)), p.squash('body', 1 - .06 * bump(t, .28, .44))), events=dict(clack=.32))
WI = mk(hip=[0, -.02, -.05], hr=[-6, 0, 0], HP=J + (0, .08, -.22), HA=[-22, 0, 0], jaw=62, LH=[-.62, 1.34, .30], RH=[.62, 1.34, .30], lid=-8, hat=[.04, -8, 0], tg=-14, tl=[0, -10, 1], LF=[-.20, .09, .10], RF=[.20, .09, -.10]); BI = mk(hip=[0, .02, .16], hr=[16, 0, 0], HP=V3(0, 1.38, .84), HA=[6, 0, 0], jaw=2, nk=[.42, .34, 0], LH=[-.55, 1.0, -.06], RH=[.55, 1.0, -.06], lid=30, hat=[.06, 10, 0], tl=[0, 14, 1.1], LF=[-.20, .09, .24], RF=[.20, .09, -.20], rf=[24, 14, 0])
t_ = track([(0, I0, None), (.12, mk(HP=J + (0, -.10, .04), jaw=0, HA=[12, 0, 0], hip=[0, -.04, 0], lid=24), 'ease'), (.36, WI, 'back'), (.6, WI, None)]); b_ = track([(0, WI, None), (.18, mk(BI, jaw=58, HP=V3(0, 1.46, .76), lid=-10), 'in'), (.22, BI, 'in'), (.34, mk(BI, HP=V3(0, 1.32, .82), HA=[14, 0, 0]), 'out'), (.46, mk(BI, HP=V3(0, 1.40, .70), HA=[-4, 0, 0], jaw=8), 'ease'), (.9, I0, 'ease')])
f.clip('tell', .6, fn=lambda p, t, u: (on(p, t_(t)), p.rot('head', 0, 0, 2.4 * tremble(t, .30, .36, .59, 9)), p.rot('jaw', 3 * tremble(t, .30, .36, .59, 7))), follow=FO)
f.clip('bite', .9, fn=lambda p, t, u: (on(p, b_(t)), p.rot('head', 0, 0, 9 * np.sin((t - .22) * 40) * bump(t, .22, .46))), events=dict(strike=.22), follow=FO)
TS = mk(hip=[0, -.03, 0], hr=[4, 44, 0], ry=0, HP=J + (.10, -.08, .02), HA=[6, 30, 0], jaw=16, LH=[-.44, 1.06, .40], RH=[.60, 1.04, .10], tl=[26, 6, 1.1], lid=22, look=[-30, 0]); f.clip('tellsweep', .6, fn=lambda p, t, u: (on(p, track([(0, I0, None), (.30, TS, 'back'), (.6, TS, None)])(t)), [p.rot(b, 0, 9 * tremble(t, .28, .34, .59, 7), 0) for b in TB[1:]]), follow=FO)


def sweep(p, t, u):                                                                                                               # once all the way round, the tail long and flat
    k = ramp(t, .05, .14) * (1 - ramp(t, .50, .80)); on(p, track([(0, TS, None), (.10, mk(TS, tl=[-6, 8, 1.75]), 'in'), (.48, mk(hip=[0, .02, 0], HP=J + (0, .02, 0), HA=[0, 10, 8], jaw=30, tl=[-14, 8, 1.75], LH=[-.80, 1.16, .10], RH=[.80, 1.16, .10], lid=-10), None), (.9, I0, 'ease')])(t)); p.rot('root', 0, 360 * key(t, (0, 0), (.08, .02), (.50, .96, 'ease'), (.62, 1, 'out')), 0); [p.size(b, 1, 1, 1 + .06 * k) for b in TB[1:]]; [p.rot(b, 5 * k) for b in TB[2:]]


f.clip('sweep', .9, fn=sweep, events=dict(strike=.28), follow=FO[:1])
FU = mk(hip=[0, -.05, -.02], hr=[-7, 0, 0], HP=J + (0, .10, -.16), HA=[-10, 0, 6], jaw=10, LH=[-.50, 1.12, .50], RH=[.50, 1.12, .50], le=[-1, -.3, -.2], re=[1, -.3, -.2], bl=[1.62, .24, .10], lid=26, look=[0, -20], LF=[-.26, .09, .06], RF=[.26, .09, .06], tl=[0, -6, 1], nk=[.40, .22, .06])


def munch(p, t, u):
    CH = mk(HP=J + (0, .02, .04), HA=[0, 0, 0], jaw=4, lid=10, bl=[.8, 0, 0]); on(p, track([(0, WI, None), (.07, CH, 'in'), (.46, CH, None), (.54, mk(HP=J + (0, .20, -.06), HA=[-34, 0, 0], jaw=0, lid=34), 'back'), (.72, mk(HP=J + (0, .14, -.06), HA=[-10, 0, 0], lid=-20, bl=[.95, .05, 0]), 'ease'), (1.0, FU, 'back')])(t)); k = bump(t, .07, .48); p.rot('jaw', 16 * abs(np.sin(t * 28)) * k); p.rot('head', 0, 7 * np.sin(t * 28) * k, 5 * np.cos(t * 28) * k); [(lambda q: (p.size(('neck2', 'neck1', 'neck')[j], q), p.size(('head', 'neck2', 'neck1')[j], 1 / q)))(1 + .55 * bump(t, .52 + .07 * j, .68 + .07 * j)) for j in range(3)]; p.move('lid', y=.06 * k * abs(np.sin(t * 28)))


f.clip('munch', 1.0, fn=munch, events=dict(gulp=.55), follow=FO[1:])


def full(p, t, u): s = np.sin(TAU * u); on(p, mk(FU, bl=[1.62 + .07 * s, .24 + .01 * s, .10], hr=[-7 + 1.5 * s, 0, 2 * np.sin(TAU * u)], HA=[-10 + 4 * s, 0, 6 * np.sin(TAU * u + .6)], jaw=10 + 8 * max(s, 0), LH=[-.50 - .02 * s, 1.12 + .03 * s, .50 + .02 * s], RH=[.50 + .02 * s, 1.12 - .03 * s, .50 + .02 * s])); p.rot('belly', 0, 0, 2 * s); blink(p, u, .4, .56, 30)
f.clip('full', 1.6, loop=True, fn=full, follow=FO)                                                                                # noqa: E305
BU = mk(hip=[0, .06, .04], hr=[8, 0, 0], HP=J + (0, .04, .20), HA=[-14, 0, 0], jaw=68, bl=[.95, .04, 0], lid=46, hat=[.34, -30, 0], LH=[-.52, 1.10, .20], RH=[.52, 1.10, .20], tg=-24, tl=[0, 12, 1]); f.clip('burp', .7, fn=lambda p, t, u: (on(p, track([(0, FU, None), (.12, mk(FU, HP=J + (0, .06, -.24), jaw=0, lid=40, bl=[1.72, .26, .10]), 'ease'), (.20, BU, 'in'), (.42, mk(BU, hat=[.22, -10, 0]), None), (.7, I0, 'ease')])(t)), p.rot('jaw', 6 * np.sin(t * 90) * bump(t, .18, .48)), p.rot('tongue', 14 * np.sin(t * 80) * bump(t, .18, .48)), p.size('neck1', 1 + .3 * bump(t, .1, .26))), events=dict(shock=.20), follow=FO[:0])
sp = track([(0, HI, None), (.16, mk(HI, hip=[0, -.215, 0]), None), (.44, mk(HI, hip=[0, -.24, 0]), None), (.60, UPP, 'out'), (.74, mk(I0, hip=[0, -.04, 0], jaw=20, hat=[.10, 0, 0]), 'in'), (1.1, I0, 'ease')]); f.clip('spawn', 1.1, fn=lambda p, t, u: (on(p, sp(t)), hide(p, 1 - ramp(t, .46, .56)), p.move('root', y=1.6 * max(0, 1 - (t / .16) ** 2)), p.rot('root', 0, 0, 7 * np.sin(t * 36) * bump(t, .16, .5)), p.squash('body', key(t, (0, 1.05), (.16, 1.08), (.21, .84), (.32, 1.03), (.44, .88), (.56, 1.10), (.76, .94), (1.1, 1)))), events=dict(land=.16, burst=.48), follow=FO[1:])
f.clip('hurt', .3, fn=lambda p, t, u: on(p, mk(hip=[0, -.02 * hit(u), -.05 * hit(u)], hr=[-8 * hit(u), 0, 6 * hit(u)], HP=J + V3(.05, .02, -.18) * hit(u), HA=[4 - 34 * hit(u), 16 * hit(u), 14 * hit(u)], jaw=34 * hit(u), lid=40 * hit(u), hat=[.16 * hit(u), -10 * hit(u), 0], tl=[0, -12 * hit(u), 1])))


def stun(p, t, u): s, c = np.sin(TAU * u), np.cos(TAU * u); on(p, mk(hip=[.03 * s, -.02, 0], hr=[3 * c, 0, 7 * s], HP=J + (.16 * s, -.10 + .03 * c, .06 + .08 * c), HA=[16 + 8 * c, 0, 18 * np.sin(TAU * u + .5)], jaw=26, tg=16, LH=[-.52, .74, .14], RH=[.52, .74, .14], le=[-1, .4, -.2], re=[1, .4, -.2], lid=20, hat=[.0, 0, 8 * np.sin(TAU * u + 1)], LF=[-.24, .09, .04], RF=[.24, .09, -.04], tl=[10 * s, 4, 1])); spin_eyes(p, u, 24, 2)
f.clip('stun', 1.6, loop=True, fn=stun, follow=FO)                                                                                # noqa: E305
TA = mk(hip=[0, 0, .05], hr=[8, 0, 0], HP=J + (0, .02, .16), HA=[8, 0, 0], jaw=0, LH=[-.36, 1.06, .46], RH=[.24, 1.06, .50], lid=14)


def taunt(p, t, u):                                                                                                               # snap, snap, and a pat on the empty can
    k = ramp(t, .1, .2) * (1 - ramp(t, 1.0, 1.2)); on(p, track([(0, I0, None), (.18, TA, 'back'), (1.0, TA, None), (1.3, I0, 'ease')])(t)); s = max(0, np.sin(TAU * t / .32)) ** .5; p.rot('jaw', 40 * s * k); p.rot('head', -14 * s * k, 0, 10 * np.sin(TAU * t / .64) * k); p.move('lid', y=.10 * s * k); p.rot('armR', 0, 12 * np.sin(TAU * t / .32) * k); p.rot('body', 0, 0, 3 * np.sin(TAU * t / .64) * k)


f.clip('taunt', 1.3, fn=taunt, follow=FO[1:])


def die(p, t, u):                                                                                                                 # the can takes him back, falls over and the lid closes the matter
    on(p, track([(0, I0, None), (.16, UPP, 'out'), (.42, HI, 'in'), (1.4, HI, None)])(t)); hide(p, ramp(t, .26, .40), .082 + .30 * bump(t, .84, 1.25), 0, 60 * ramp(t, 1.15, 1.35) - 14 * bump(t, .5, 1.1), 14 * bump(t, .84, 1.2)); k = key(t, (.46, 0), (.82, 1, 'in'), (.92, .94, 'out'), (1.02, 1, 'in')); p.rot('root', -88 * k); p.move('root', y=.385 * k, z=.30 * k);  p.squash('body', 1 - .10 * bump(t, .40, .54)); None


f.clip('die', 1.4, fn=die, events=dict(land=.82), follow=())
f.hit('belly', 'sphere', .36, (0, 0, 0), 'full', when='full'); f.hit('body', 'box', (.88, .92, .88), (0, .06, 0)); f.hit('head', 'box', (.42, .34, .40), (0, .12, .10), 'head'); f.hit('head', 'box', (.32, .20, .62), (0, .08, .56), 'head'); f.hit('jaw', 'box', (.32, .14, .74), (0, -.05, .42), 'head'); f.hit('lid', 'box', (.92, .24, .92), (0, .03, -.02)); f.hit('neck1', 'sphere', .22, (0, 0, .0)); f.hit('neck2', 'sphere', .22, (0, 0, .0))
for q in 'LR': f.hit('fore' + q, 'sphere', .17, (0, .0, 0)); f.hit('hand' + q, 'sphere', .14, (0, 0, 0)); f.hit('foot' + q, 'box', (.26, .32, .42), (0, .04, .05))
f.hit('tail', 'sphere', .20, (0, -.04, -.10)); f.hit('tail1', 'sphere', .19, (0, 0, -.10)); f.hit('tail2', 'sphere', .18, (0, .04, -.12)); f.hit('tail3', 'sphere', .15, (0, .08, -.10))
f.point('mouth', 'jaw', (0, 1.72, .50), model=True); f.point('belly', 'belly', (0, .84, .30), model=True); f.point('lid', 'lid', (0, 2.14, -.05), model=True); f.point('tail', 'tail3', tuple(TL[4]), model=True)
if __name__ == '__main__': f.main()
