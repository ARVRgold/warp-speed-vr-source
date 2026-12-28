"""KING CONGA, the boss of floor 9: a gorilla as high as an office block, sewn together from old carpets (his body: _f9k.py). He is not angry. He drums on the roofs because nobody ever let him sit in.
Everything he does he does in rhythm: hands on his knees, hips from side to side, even up the wall."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f9k import *                                                                                                                # noqa: F401,F403
f = Foe('kingconga', 'KING CONGA', 'All he ever wanted was to sit in with the band.', floor=FLOOR, size=48., radius=11., height=41., tex=2048, pen=.105, accent='#ff7a2a', stats=dict(hp=8500, speed=4.), aim='head', aimLimit=(26, 14), outline=8., pitch=7, ground=False); manyhits()
build(f)
ID = lambda n: next(H for m, H in zip(f.sk.names, f.sk.head) if m == n)                                                           # noqa: E731
EYE = np.array(ID('eyeR'), float); TIP = IX[2] - WR                                                                               # tip of the left first finger seen from the wrist


def att(q, x):
    """Attitude of a hand from where the fingers point (3 numbers) and where the palm looks (3 numbers)."""
    d = np.asarray(q[:3], float); d = d / np.linalg.norm(d); n = np.asarray(q[3:], float); n = n - d * (n @ d); n = n / np.linalg.norm(n); X = n if x < 0 else -n; return np.stack([X, -d, np.cross(X, -d)], 1)


def before(p, g, to, Ro): g['lM'], g['rM'] = att(g['lq'], -1), att(g['rq'], 1); return g


def after(p, g, to, Ro):
    for q, x, c in (('L', -1, g['lg']), ('R', 1, g['rg'])):
        for b, k in zip(('th', 'ix', 'md'), c): p.rot(b + 'a' + q, 0, 0, -x * k); p.rot(b + 'b' + q, 0, 0, -x * k * 1.15)
        p.rot('lid' + q, g['lid'][0]); p.rot('low' + q, -g['low'][0]); p.rot('eye' + q, -g['look'][1], g['look'][0]); p.move('brow' + q, y=g['br_'][0]); p.rot('brow' + q, 0, 0, -x * g['br_'][1]); p.move('mou' + q, x=x * .30 * g['sm'][0], y=g['sm'][0], z=-.25 * abs(g['sm'][0]))
        p.rot('ear' + q, g['ear'][0], 0, x * g['ear'][1]); p.rot('bow' + q, 0, 0, -x * g['dr'][0])
    p.rot('hat', *g['hat'][:3]); p.move('hat', y=g['hat'][3]); k = g['bw'][0]; p.rot('bow', 0, 180 * k, 0); p.move('bow', y=4.3 * k - .5 * g['dr'][0] / 60, z=.55 * np.sin(np.pi * k)); p.size('bow', g['bs'][0])


R_ = Puppet(dict(hip=[0, -7.1, 0], hr=[-3, 0, 0], br=[4, 0, 0], hd=[0, 0, 0], LF=[-8.3, 2.5, 10.0], RF=[8.3, 2.5, 10.0], lf=[-70, -10, 0], rf=[-70, 10, 0], LH=[-12.4, 10.6, 7.4], RH=[12.4, 10.6, 7.4], le=[-1, -.1, -.5], re=[1, -.1, -.5], jaw=[3.],
                 lq=[.15, -.55, .85, -.25, -.85, -.5], rq=[-.15, -.55, .85, .25, -.85, -.5], lg=[12, 18, 18], rg=[12, 18, 18], lid=[0.], low=[0.], look=[0, 0], br_=[0, 4], sm=[.35], ear=[0, 0], hat=[0, 0, 0, 0], bw=[0.], dr=[0.], bs=[1.]), before=before, after=after, knee=(1, .75, .30), hands='root', pairs=(('lg', 'rg'),))
mk, on, track = R_.mk, R_.on, R_.track; SIT = mk()


def mir(d):
    """The same pose with the other hand."""
    q = R_.flip(d); m = V3(-1, 1, 1, -1, 1, 1) if False else np.array([-1, 1, 1, -1, 1, 1.]); q['lq'], q['rq'] = d['rq'] * m, d['lq'] * m; q['look'] = d['look'] * (-1, 1); q['hat'] = d['hat'] * (1, -1, -1, 1); return q


def mixp(a, b, k): return {n: a[n] * (1 - k) + b[n] * k for n in a}


def lively(p, u, n=2, k=1.):                                                                                                      # what hangs on him moves with the beat: hat, ears, bow tie
    p.rot('hat', 1.6 * k * wave(u, n, .15), 0, 2.2 * k * wave(u, n / 2 if n % 2 == 0 else n, .1)); [p.rot('ear' + q, 5 * k * wave(u, 2 * n, .1), 0, x * 5 * k * wave(u, 2 * n)) for q, x in (('L', -1), ('R', 1))]; [p.rot('bow' + q, 0, 0, x * 3 * k * wave(u, n, .2)) for q, x in (('L', -1), ('R', 1))]


def shiver(p, t, a, b, k=1., hz=7.):                                                                                              # the same after a knock, dying away
    e = np.exp(-(t - a) * 5.) * (t > a) * (t < b) * k; p.rot('hat', 7 * e * np.sin(t * TAU * hz * .5), 0, 6 * e * np.cos(t * TAU * hz * .5)); [p.rot('ear' + q, 22 * e * np.sin(t * TAU * hz), 0, x * 24 * e * np.sin(t * TAU * hz + 1)) for q, x in (('L', -1), ('R', 1))]


def blinks(p, u, *q): [p.rot('lid' + s, 62 * bump(u, a, b)) for s in 'LR' for a, b in q]


FO = {'hat': .35} if False else ()
# ---------------------------------------------------------------- act one: he sits


def sit(p, t, u):                                                                                                                 # a slow rumba: hips, shoulders, and two fingers on the knees
    s = wave(u, 2); c = wave(u, 1); b = max(0, wave(u, 4, .25)); on(p, mk(hr=[-3, 5 * s, 3.2 * s], br=[4 + 1.5 * wave(u, 4), -7 * s, -5.5 * s], hd=[-2 + 3 * wave(u, 4, .1), 14 * c, 5 * s], hip=[.55 * s, -7.1, 0], LH=[-12.4 + .3 * s, 10.6 - .4 * s, 7.4], RH=[12.4 + .3 * s, 10.6 + .4 * s, 7.4], lg=[12, 18 - 16 * max(0, wave(u, 4)), 18 - 12 * max(0, wave(u, 4, -.12))], rg=[12, 18 - 16 * max(0, wave(u, 4, .5)), 18 - 12 * max(0, wave(u, 4, .38))], look=[16 * c, 2], lf=[-70 + 5 * s, -10 - 4 * s, 0], rf=[-70 - 5 * s, 10 - 4 * s, 0], sm=[.45 + .1 * s], br_=[.15 * b, 4], jaw=[3 + 3 * b])); lively(p, u, 4); blinks(p, u, (.30, .35), (.80, .84), (.86, .90))


f.clip('sit', 4., loop=True, fn=sit, floor=None); also(f, idle='sit', move='sit')
UPL = dict(LH=[-14, 36.2, 2.6], lq=[-.10, .9, -.32, 0, .3, 1], lg=[4, -6, -6], le=[-1, -.1, .1]); LO = dict(LH=[-18.0, 26.5, 5.0], lq=[-.10, -.12, 1, 0, -1, -.1], lg=[8, 3, 3], le=[-1, .25, -.2])
UPR = dict(RH=[14, 36.2, 2.6], rq=[.10, .9, -.32, 0, .3, 1], rg=[4, -6, -6], re=[1, -.1, .1]); RO = dict(RH=[18.0, 26.5, 5.0], rq=[.10, -.12, 1, 0, -1, -.1], rg=[8, 3, 3], re=[1, .25, -.2])
TL = mk(**UPL, br=[0, 8, -7], hr=[-5, 4, -3], hd=[2, -36, -5], look=[-14, -6], jaw=[13], sm=[1.0], br_=[.7, 6], lid=[-10]); RL = mk(**LO, br=[9, -7, 5], hr=[-1, -3, 2], hd=[3, 16, 5], look=[10, 4], jaw=[2], sm=[.8], br_=[.2, 8], lid=[34], low=[14])
TB = mk(**UPL, **UPR, br=[-5, 0, 0], hr=[-7, 0, 0], hd=[2, 0, 0], jaw=[18], sm=[1.1], br_=[.8, 6], lid=[-12]); RB = mk(**LO, **RO, br=[12, 0, 0], hr=[0, 0, 0], hd=[-6, 0, 0], jaw=[3], sm=[.9], br_=[.3, 8], lid=[34], low=[14])


def telling(pose):
    dip = mk(pose, hip=[0, -7.5, 0], br=pose['br'] + V3(9, 0, 0), lid=[10], jaw=[4]); dip.update({k: SIT[k] * .8 + pose[k] * .2 for k in ('LH', 'RH', 'lq', 'rq')}); T = track([(0, SIT, None), (.20, dip, 'ease'), (.62, pose, 'back'), (1., pose, None)])

    def go(p, t, u): on(p, T(t)); k = ss(.55, .7, t); [p.rot(b, 0, 0, k * 2.2 * np.sin(t * TAU * 5.5) * s) for b, s in (('armL', pose['LH'][1] > 30), ('armR', pose['RH'][1] > 30))]; shiver(p, t, .5, 1., .5)
    return go


def drumming(up, down, hit_):
    w = mk(up, br=up['br'] + V3(-7, 0, 0), lid=[-14], jaw=[22]); w['LH'], w['RH'] = up['LH'] + V3(0, 1.2, -1.6) * (up['LH'][1] > 30), up['RH'] + V3(0, 1.2, -1.6) * (up['RH'][1] > 30); s = mk(down, br=down['br'] + V3(7, 0, 0), hip=[0, -7.7, 0], lid=[52], low=[24], jaw=[9], sm=[1.2]); s['LH'], s['RH'] = down['LH'] - V3(0, .5, 0) * (down['LH'][1] > 20), down['RH'] - V3(0, .5, 0) * (down['RH'][1] > 20)
    T = track([(0, up, None), (hit_ - .17, w, 'ease'), (hit_, s, 'in'), (hit_ + .10, s, None), (hit_ + .32, mk(down, hip=[0, -6.8, 0]), 'out'), (hit_ + .55, down, 'ease')]); return lambda p, t, u: (on(p, T(t)), shiver(p, t, hit_, 9, 1.))


def resting(down, l, r):
    def go(p, t, u): b = wave(u, 1); q = max(0, wave(u, 2)); d = mk(down, br=down['br'] + V3(1.2 * b, 0, 0), hd=down['hd'] + V3(3 * wave(u, 2, .2), 0, 3 * b), look=down['look'], lg=down['lg'] - (0, 5 * q * l, 0), rg=down['rg'] - (0, 5 * q * r, 0)); on(p, d); lively(p, u, 2, .7)
    return go


for q, a, b, h, l, r in (('l', TL, RL, .30, 1, 0), ('r', mir(TL), mir(RL), .30, 0, 1), ('b', TB, RB, .35, 1, 1)):
    f.clip('tell' + q, 1., fn=telling(a), floor=None); f.clip('drum' + q, 1.4 if q == 'b' else 1.1, fn=drumming(a, b, h), events=dict(shock=h), floor=None); f.clip('rest' + q, 1.6, loop=True, fn=resting(b, l, r), floor=None)

BLOW = dict(LH=[-7.6, 15.6, 14.0], RH=[7.6, 15.6, 14.0], lq=[.45, .85, .1, .55, -.1, -.8], rq=[-.45, .85, .1, -.55, -.1, -.8], lg=[4, 6, 6], rg=[4, 6, 6], le=[-1, -.6, -.1], re=[1, -.6, -.1])
OU = mk(LH=[-14.5, 31, 5.5], RH=[14.5, 31, 5.5], lq=[-.2, .95, 0, .3, 0, .95], rq=[.2, .95, 0, -.3, 0, .95], lg=[0, -14, -14], rg=[0, -14, -14], br=[-6, 0, 0], hd=[-9, 0, 0], jaw=[30], sm=[-.3], br_=[1.1, 20], lid=[-16]); BL = mk(**BLOW, br=[8, 0, 0], hd=[9, 0, 0], look=[0, -14], jaw=[10], sm=[-.9], br_=[.3, 20], lid=[22])


def ouch(p, t, u):
    on(p, track([(0, RB, None), (.16, OU, 'back'), (.62, OU, None), (.86, BL, 'ease'), (1.28, BL, None), (1.6, SIT, 'ease')])(t)); e = bump(t, .10, .72); [p.rot('hand' + q, 14 * e * np.sin(t * TAU * 6.5), 0, x * 24 * e * np.cos(t * TAU * 6.5)) for q, x in (('L', -1), ('R', 1))]; k = bump(t, .86, 1.30); p.rot('head', 5 * k * np.sin(t * TAU * 2.4), 9 * k * np.sin(t * TAU * 1.2 + .4)); shiver(p, t, .12, 9, .8)


f.clip('ouch', 1.6, fn=ouch, floor=None)
f.clip('hurt', .5, fn=lambda p, t, u: (on(p, track([(0, SIT, None), (.09, mk(br=[-8, 5, 3], hd=[-10, 8, 6], lid=[58], low=[20], jaw=[14], sm=[-.3], br_=[.2, 18], LH=[-12, 13.5, 8], RH=[12, 13.5, 8]), 'out'), (.5, SIT, 'ease')])(t)), shiver(p, t, .02, 9, .9)), floor=None)
f.clip('stun', 2., loop=True, fn=lambda p, t, u: (on(p, mk(hr=[-3 + 3 * wave(u, 1), 0, 4 * wave(u, 1, .25)], br=[7 + 4 * wave(u, 1, .05), 0, 5 * wave(u, 1, .3)], hd=[8 + 9 * wave(u, 1, .1), 0, 12 * wave(u, 1, .35)], lid=[30], low=[8], look=[24 * wave(u, 2), 16 * wave(u, 2, .25)], jaw=[16 + 3 * wave(u, 2)], sm=[.1], br_=[.5, 12], LH=[-12.8, 9.6, 6.6], RH=[12.8, 9.6, 6.6])), lively(p, u, 2, 1.8)), floor=None)


def spawn(p, t, u):                                                                                                               # asleep over his belly; he hears something, sits up, stretches
    z = mk(hr=[2, 0, 0], br=[20, 0, 0], hd=[30, 0, 5], lid=[70], low=[14], jaw=[5], sm=[.1], LH=[-11.5, 7.6, 10.5], RH=[11.5, 7.6, 10.5], hat=[10, 0, 0, 0]); y = mk(LH=[-15.5, 36.5, 0], RH=[15.5, 36.5, 0], lq=[-.3, .95, 0, .4, 0, .9], rq=[.3, .95, 0, -.4, 0, .9], lg=[30, 55, 55], rg=[30, 55, 55], br=[-9, 0, 0], hd=[-12, 0, 0], jaw=[36], lid=[58], low=[20], sm=[.2], br_=[.9, 14])
    on(p, track([(0, z, None), (.35, z, None), (.55, mk(z, hd=[8, -10, 0], lid=[14], hat=[0, 0, 0, .8]), 'back'), (.80, mk(z, hd=[4, 14, 0], lid=[14]), 'ease'), (1.25, y, 'ease'), (1.60, y, None), (2.0, SIT, 'ease')])(t)); shiver(p, t, .42, 9, .6)


f.clip('spawn', 2., fn=spawn, floor=None)


def taunt(p, t, u):                                                                                                               # a quick roll on his own knees, then: ta-daa
    a = max(0, np.sin(t * TAU * 5)) * (t < .72); b = max(0, -np.sin(t * TAU * 5)) * (t < .72); k = ss(.72, .92, t) * (1 - ss(1.30, 1.5, t)); d = mk(LH=[-12.4, 10.2 + 3.4 * a, 7.4], RH=[12.4, 10.2 + 3.4 * b, 7.4], br=[8, 0, 4 * (a - b)], hd=[4, 0, -4 * (a - b)], jaw=[10], sm=[.9], br_=[.4, 6]); e = mk(LH=[-18, 25, 7], RH=[18, 25, 7], lq=[-.6, .6, .5, .3, .5, .8], rq=[.6, .6, .5, -.3, .5, .8], lg=[0, -8, -8], rg=[0, -8, -8], br=[-4, 0, 0], hd=[-6, 0, 8], jaw=[26], sm=[1.3], br_=[1., 6], lid=[-12]); z = ss(1.30, 1.5, t); on(p, mixp(mixp(d, e, k), SIT, z)); shiver(p, t, .74, 9, .8)


f.clip('taunt', 1.5, fn=taunt, floor=None)
# ---------------------------------------------------------------- act two: up the wall (it stands at z +9.5)
WL = [-.10, 1, 0, 0, 0, 1]; WRQ = [.10, 1, 0, 0, 0, 1]
CL = mk(hip=[0, 0, -.7], hr=[2, 0, 0], br=[0, 0, 0], hd=[-13, 0, 0], LH=[-12.2, 38, 8.15], RH=[12.2, 38, 8.15], lq=WL, rq=WRQ, lg=[6, 5, 5], rg=[6, 5, 5], le=[-1, -.55, -.35], re=[1, -.55, -.35], LF=[-7.3, 7.2, 7.0], RF=[7.3, 7.2, 7.0], lf=[-82, -6, 0], rf=[-82, 6, 0], bw=[1.], jaw=[5], sm=[.6], br_=[.4, 6])


def climb(p, t, u):                                                                                                               # hand, hip, hand, hip: a rumba up a wall
    d = dict(CL); s = wave(u, 1, .05)
    for a, F_, y0, ph in (('LH', 'lq', 38., 0.), ('RH', 'rq', 38., .5), ('LF', 0, 7.2, .5), ('RF', 0, 7.2, 0.)):
        w, l, held = stride(u, 9., 2.6, .62, ph); d[a] = CL[a] + V3(0, w, -l if F_ else -l * .55)
        if F_ and not held: k = l / 2.6; d[F_] = CL[F_] + np.array([0, 0, -.5 * k, 0, 0, 0]); g_ = 'lg' if a[0] == 'L' else 'rg'; d[g_] = CL[g_] + np.array([0, 26, 26]) * k
    on(p, mk(d, hip=[1.3 * s, .35 * wave(u, 2, .1), -.7], hr=[2, 5 * s, 9 * s], br=[0, -7 * s, -10 * s], hd=[-13 + 3 * wave(u, 2), 9 * s, 7 * s], look=[8 * s, 12], jaw=[6 + 5 * max(0, wave(u, 2))])); lively(p, u, 2, 1.4); blinks(p, u, (.42, .48))


f.clip('climb', 2.4, loop=True, fn=climb, floor=None)
C0 = mk(CL, LH=[-12.2, 38 + 2.6, 8.15], RH=[12.2, 38 - 1.7, 8.15], LF=[-7.3, 6, 7.0], RF=[7.3, 8.6, 7.0]); HOLD = mk(CL, LH=[-12.6, 39, 8.15], RH=[12.6, 37.6, 8.15], LF=[-7.6, 6.2, 7.0], RF=[7.6, 7.6, 7.0], br=[1, 0, 0], hd=[-4, 0, 0], jaw=[3])


def cling(p, t, u, base=HOLD): b = wave(u, 1); s = wave(u, 1, .25); on(p, mk(base, hip=[.3 * s, .15 * b, -.7 - .15 * b], br=[1 - 1.4 * b, 1.5 * s, 1.2 * s], hd=[-4 + 2 * b, 16 * s, 4 * s], look=[20 * s, 0], jaw=[3 + 2 * b])); p.size('body', 1 + .012 * b, 1, 1 + .018 * b); lively(p, u, 1, .8); blinks(p, u, (.44, .49), (.52, .56))


f.clip('cling', 3., loop=True, fn=cling, floor=None)


def jump(p, t, u):
    a = mk(hip=[0, -7.6, 1.5], br=[20, 0, 0], hr=[4, 0, 0], hd=[-22, 0, 0], LF=[-7.6, 2.4, 7.5], RF=[7.6, 2.4, 7.5], lf=[-20, -10, 0], rf=[-20, 10, 0], LH=[-13, 7, -4], RH=[13, 7, -4], lq=[0, -.8, -.5, .9, 0, 0], rq=[0, -.8, -.5, -.9, 0, 0], jaw=[8], lid=[8]); b = mk(CL, hip=[0, -1.5, -2.2], br=[-7, 0, 0], hd=[-20, 0, 0], LF=[-5.5, 1.4, -1.5], RF=[5.5, 1.4, -1.5], lf=[34, -4, 0], rf=[34, 4, 0], LH=[-11.5, 42, 3.5], RH=[11.5, 42, 3.5], jaw=[26], sm=[1.], br_=[1., 6], lid=[-14], bw=[.35], lg=[0, -8, -8], rg=[0, -8, -8]); s = mk(CL, hip=[0, -1.0, .5], br=[3, 0, 0], hd=[2, 0, 0], jaw=[16], lid=[56], low=[20], bw=[1.])
    on(p, track([(0, SIT, None), (.20, a, 'ease'), (.36, mk(b, bw=[.05], hip=[0, .2, .4], LF=[-6, 1.8, 3.2], RF=[6, 1.8, 3.2]), 'out'), (.72, b, 'ease'), (.90, s, 'in'), (1.02, s, None), (1.4, C0, 'back')])(t)); shiver(p, t, .90, 9, 1.2)


f.clip('jump', 1.4, fn=jump, events=dict(land=.90), floor=None)


def shake(p, t, u):                                                                                                               # he squeezes himself against the wall (hold on!), then he beats himself like a rug
    a = mk(HOLD, hip=[0, -.9, .5], br=[8, 0, 0], hd=[14, 0, 0], lid=[64], low=[24], jaw=[0], sm=[.9], br_=[-.3, -8]); b = mk(HOLD, hip=[0, .3, -1.6], br=[-3, 0, 0], hd=[-8, 0, 0], lid=[40], jaw=[22], sm=[.9]); on(p, track([(0, HOLD, None), (.34, a, 'ease'), (.70, a, None), (.80, b, 'back'), (1.24, b, None), (1.6, HOLD, 'ease')])(t))
    q = ss(.36, .5, t) * (1 - ss(.66, .74, t)); p.rot('body', 0, 0, 1.3 * q * np.sin(t * TAU * 9)); e = ss(.70, .80, t) * np.exp(-max(0, t - .95) * 3.4) * (1 - ss(1.4, 1.6, t)); w = np.sin((t - .70) * TAU * 3.6); v = np.sin((t - .70) * TAU * 3.6 - .9); p.rot('hips', 0, 9 * e * w, 5 * e * w); p.rot('body', 0, 13 * e * v, 0); p.rot('head', 0, 20 * e * np.sin((t - .70) * TAU * 3.6 - 1.7), 9 * e * w); shiver(p, t, .72, 9, 1.6)
    A, T = p.world(); [p.ik('arm' + n, 'fore' + n, 'hand' + n, HOLD[n + 'H'], HOLD[n.lower() + 'e'], flat=False) for n in 'LR']; [p.face('hand' + n, att(HOLD[n.lower() + 'q'], x)) for n, x in (('L', -1), ('R', 1))]; [p.ik('leg' + n, 'shin' + n, 'foot' + n, HOLD[n + 'F'], V3(1, .75, .3) * (x, 1, 1), flat=False) for n, x in (('L', -1), ('R', 1))]; [p.face('foot' + n, rot(HOLD[n.lower() + 'f'])) for n in 'LR']


f.clip('shake', 1.6, fn=shake, events=dict(shock=.80), floor=None)


def reach(p, t, u):                                                                                                               # a hand comes round to his back, takes somebody very carefully and sets them down
    a = mk(HOLD, RH=[17, 33, -3], rq=[.3, .6, -.7, -.6, -.2, -.6], rg=[0, 0, 0], re=[1, .1, -.3], hd=[-2, 30, 0], look=[34, 4], br=[1, 10, 0]); b = mk(a, RH=[11.8, 24.5, -11.2], rq=[-1, .10, -.1, 0, -.1, 1], rg=[10, 12, 12], re=[1, .3, -.6]); c = mk(b, rg=[34, 30, 30]); d = mk(HOLD, RH=[17.6, 13.0, -5.0], rq=[.05, -.45, -1, 0, 1, -.45], rg=[24, 20, 20], re=[1, .2, -.4], hd=[8, 34, 0], look=[34, -18], br=[4, 14, 7], hip=[1.0, -1.0, -.7]); e = mk(d, rg=[-4, -4, -4])
    on(p, track([(0, HOLD, None), (.40, a, 'ease'), (.86, b, 'ease'), (1.04, c, 'ease'), (1.30, mk(a, rg=[34, 30, 30], RH=[18.2, 26, -5], rq=[.1, .1, -1, 0, 1, .1]), 'ease'), (1.75, d, 'ease'), (1.92, e, 'ease'), (2.4, HOLD, 'ease')])(t)); lively(p, u, 2, .4)


f.clip('reach', 2.4, fn=reach, events=dict(take=1.0, drop=1.9), floor=None)
f.clip('bowhurt', .8, fn=lambda p, t, u: (on(p, track([(0, HOLD, None), (.10, mk(HOLD, hip=[0, .5, -.2], br=[-7, 0, 5], hd=[-16, 10, 10], lid=[-18], jaw=[26], sm=[-.2], br_=[1.1, 20], bs=[1.28], dr=[-14]), 'out'), (.30, mk(HOLD, br=[3, 0, -4], hd=[4, -8, -8], lid=[56], low=[20], jaw=[10], bs=[.90], dr=[16]), 'ease'), (.8, HOLD, 'ease')])(t)), shiver(p, t, .02, 9, 1.2)), floor=None)
SADF = dict(LF=[-8.6, 2.5, 7.4], RF=[8.6, 2.5, 7.4]); SAD = mk(**SADF, hip=[0, -7.2, -1.0], br=[15, 0, 0], hr=[2, 0, 0], hd=[17, 0, 0], lid=[34], low=[4], look=[0, -10], jaw=[2], sm=[-1.35], br_=[.5, 24], ear=[10, -10], dr=[62], hat=[7, 0, 0, 0], LH=[-6.6, 9.2, 10.4], RH=[6.6, 9.2, 10.4], lq=[.35, .10, .93, .1, 1, -.2], rq=[-.35, .10, .93, -.1, 1, -.2], lg=[14, 20, 20], rg=[14, 20, 20], le=[-1, -.3, -.3], re=[1, -.3, -.3])
DROP = mk(SAD, LH=[-14.0, 3.6, 5.0], RH=[14.0, 3.6, 5.0], lq=[-.1, -.2, 1, 0, -1, -.2], rq=[.1, -.2, 1, 0, -1, -.2], lg=[8, 4, 4], rg=[8, 4, 4])


def slide(p, t, u):                                                                                                               # the bow comes undone and with it everything else
    a = mk(HOLD, bw=[.96], dr=[20], lid=[-14], jaw=[14], sm=[-.4], br_=[1.1, 22], hd=[-10, 0, 0]); b = mk(HOLD, hip=[0, -2.4, -.5], bw=[.25], dr=[50], lid=[20], jaw=[8], sm=[-1.], br_=[.9, 24], hd=[2, 0, 0], LH=[-12, 41.5, 8.15], RH=[12, 41.5, 8.15], LF=[-8.0, 5.0, 7.0], RF=[8.0, 5.0, 7.0]); c = mk(SAD, br=[2, 0, 0], hd=[-4, 0, 0], hip=[0, -7.4, -.6], LH=[-12, 34.5, 8.15], RH=[12, 34.5, 8.15], lq=WL, rq=WRQ, lg=[4, 0, 0], rg=[4, 0, 0], lid=[10], hat=[0, 0, 0, .7]); e = mk(c, hip=[0, -7.0, -1.], LH=[-13.5, 30.5, 8.15], RH=[13.5, 30.5, 8.15], br=[8, 0, 0], hd=[8, 0, 0], hat=[7, 0, 0, 0])
    on(p, track([(0, HOLD, None), (.18, a, 'out'), (.85, b, 'ease'), (1.30, c, 'in'), (1.6, e, 'out')])(t)); shiver(p, t, 1.30, 9, 1.1)


f.clip('slide', 1.6, fn=slide, events=dict(land=1.30), floor=None); SL = mk(SAD, hip=[0, -7.0, -1.], LH=[-13.5, 30.5, 8.15], RH=[13.5, 30.5, 8.15], lq=WL, rq=WRQ, lg=[4, 0, 0], rg=[4, 0, 0], br=[8, 0, 0], hd=[8, 0, 0], lid=[10])
# ---------------------------------------------------------------- act three: nobody fights any more


def sad(p, t, u): on(p, track([(0, SL, None), (.55, mk(SL, hd=[-6, 0, 0], br=[2, 0, 0], lid=[0], br_=[1.1, 26]), 'ease'), (.85, mk(SL, br=[4, 0, 0], LH=[-16.5, 22, 7], RH=[16.5, 22, 7], lg=[8, 14, 14], rg=[8, 14, 14]), 'in'), (1.2, mk(DROP, br=[19, 0, 0], hip=[0, -7.4, -1]), 'in'), (1.42, DROP, 'out'), (2.0, DROP, None), (3.0, SAD, 'ease')])(t)); shiver(p, t, 1.2, 9, .9); k = bump(t, 1.5, 2.8); p.rot('jaw', 1.8 * k * np.sin(t * TAU * 6))


f.clip('sad', 3., fn=sad, events=dict(thump=1.2), floor=None); also(f, die='sad')
f.clip('sadidle', 3., loop=True, fn=lambda p, t, u: (on(p, mk(SAD, br=[15 - 2.5 * wave(u, 1), 0, 0], hd=[17 + 2 * wave(u, 1, .1), 7 * wave(u, 1, .25), 0], look=[-14 * wave(u, 1, .25), -10], lg=[14, 20 + 10 * wave(u, 1), 20 + 10 * wave(u, 1, .1)], rg=[14, 20 + 10 * wave(u, 1), 20 + 10 * wave(u, 1, .1)], hip=[0, -7.2 + .15 * wave(u, 1), -1.0])), p.rot('jaw', 1.4 * bump(u, .1, .5) * np.sin(TAU * 12 * u)), blinks(p, u, (.60, .68), (.86, .92))), floor=None)
OFFQ = [-.35, .0, .94, 0, 1, 0]


def pointed(tip=(0, 12, 20), q=OFFQ, **k):
    """One finger, palm up, its tip exactly at a place."""
    return mk(RH=V3(*tip) - att(np.asarray(q, float), 1) @ (TIP * V3(-1, 1, 1)), rq=q, rg=[30, 0, 78], re=[1, -.5, .1], LH=[-12.4, 10.2, 7.4], **k)


FIN = pointed(br=[12, -9, -3], hr=[0, -3, 0], hd=[2, 6, 6], look=[-2, -14], br_=[.8, 20], sm=[.7], lid=[4], jaw=[4], dr=[62], hat=[2, 0, 0, 0])


def finger(p, t, u): s = wave(u, 1); on(p, mk(FIN, br=[12 + .8 * wave(u, 2), -9, -3], hd=[2 + 2 * wave(u, 2), 6 + 5 * s, 6 + 5 * s], look=[-2 + 6 * wave(u, 2, .2), -14], br_=[.8 + .25 * wave(u, 2), 20], sm=[.7 + .2 * s], jaw=[4 + 2 * wave(u, 2)], dr=[62 + 3 * wave(u, 1, .3)])); lively(p, u, 2, .5); blinks(p, u, (.36, .41), (.45, .50))


f.clip('offer', 2.4, fn=lambda p, t, u: (on(p, track([(0, SAD, None), (.45, mk(SAD, hd=[2, 0, 0], lid=[-8], br_=[1.1, 26], sm=[-.5]), 'ease'), (.95, mk(SAD, hd=[2, 14, 8], lid=[8], sm=[-.2], look=[12, -6]), 'ease'), (1.45, mk(FIN, RH=[10, 17, 7.5], rg=[34, 40, 80], br=[8, -3, 0], hd=[4, 2, 0]), 'ease'), (2.0, mk(FIN, br=[14, -9, -3]), 'ease'), (2.4, FIN, 'ease')])(t)), lively(p, u, 2, .4)), floor=None)
f.clip('finger', 4., loop=True, fn=finger, floor=None)
HAP = dict(dr=[-6], jaw=[12], sm=[1.2], br_=[.6, 6], hr=[-1, 0, 0]); HOV = mk(LH=[-17.2, 30.5, 4.8], RH=[17.2, 30.5, 4.8], lq=[-.1, .10, 1, 0, -1, .1], rq=[.1, .10, 1, 0, -1, .1], lg=[6, 4, 4], rg=[6, 4, 4], le=[-1, .1, -.2], re=[1, .1, -.2], br=[8, 0, 0], **HAP); HL = mk(HOV, LH=[-18.0, 26.3, 5.0], lq=LO['lq'], br=[10, -4, 4], hd=[4, -8, 5], look=[-10, 0]); HR = mir(HL)
for q, a in (('l', HL), ('r', HR)): f.clip('tap' + q, .5, fn=lambda p, t, u, a=a: (on(p, track([(0, HOV, None), (.05, mk(HOV, br=[5, 0, 0]), 'out'), (.14, a, 'in'), (.20, a, None), (.5, HOV, 'back')])(t)), shiver(p, t, .14, 9, .7)), events=dict(tap=.14), floor=None)
f.clip('listen', 2., loop=True, fn=lambda p, t, u: (on(p, mk(RH=[14.0, 23.5, 4.4], rq=[-.42, .9, .05, -.75, -.3, .6], rg=[10, 16, 16], re=[1, -.5, 0], br=[6, -8, -7], hd=[2 + 1.5 * wave(u, 2), -14, -12], look=[18, 6], lid=[4], jaw=[3], sm=[.7 + .15 * wave(u, 2)], br_=[.9, 10], dr=[-6])), p.rot('earR', 8 * wave(u, 4), 0, 22 + 6 * wave(u, 2)), blinks(p, u, (.55, .62))), floor=None)
f.clip('yes', 1.2, fn=lambda p, t, u: (on(p, track([(0, mk(**HAP), None), (.14, mk(**{**HAP, 'jaw': [20]}, hd=[-15, 0, 0], br=[1, 0, 0], lid=[-12]), 'ease'), (.34, mk(**HAP, hd=[19, 0, 0], br=[11, 0, 0], lid=[44], low=[20], hip=[0, -7.4, 0]), 'ease'), (.54, mk(**{**HAP, 'jaw': [20]}, hd=[-13, 0, 0], br=[1, 0, 0]), 'ease'), (.76, mk(**HAP, hd=[16, 0, 0], br=[10, 0, 0], lid=[44], low=[20]), 'ease'), (1.2, mk(**HAP), 'ease')])(t)), shiver(p, t, .3, 9, .6)), floor=None)


def dance(p, t, u):                                                                                                               # left, right, left, right: one drum a beat, the rest of him between the beats
    s = np.cos(TAU * 2 * u); d = mk(HOV, hr=[-1, 6 * s, 5 * s], br=[8 + 3 * wave(u, 4, .25), -8 * s, -4 * s], hd=[-3 + 5 * wave(u, 4, .25), 9 * wave(u, 1), 10 * s], hip=[.9 * s, -7.1 + .35 * abs(np.sin(TAU * 2 * u)), 0], jaw=[16 + 8 * wave(u, 4, .25)], sm=[1.3], look=[-10 * s, 2], lid=[8 + 26 * max(0, np.cos(TAU * u))], low=[10], lf=[-70 + 16 * max(0, s), -10 - 8 * s, 0], rf=[-70 + 16 * max(0, -s), 10 - 8 * s, 0])
    for a, q, x, k in (('LH', 'lq', -1, .5 + .5 * s), ('RH', 'rq', 1, .5 - .5 * s)): h = 1 - k ** 3; d[a] = V3(x * (18.0 - 1.6 * h), 26.3 + 9.0 * h, 5.0 - 2.0 * h); d[q] = np.array([x * .1, -.12 + .55 * h, 1, 0, -1, -.1 + .5 * h])
    on(p, d); lively(p, u, 4, 1.8)


f.clip('dance', 2., loop=True, fn=dance, events=[(.0, 'drum'), (.5, 'drum'), (1., 'drum'), (1.5, 'drum')], floor=None)


def put(p, bone, w, R, k):
    """Takes a bone to a place in the world (what he carries in his hand)."""
    A, T = p.world(); n = p.sk.i(bone); h = p.sk.parent[n]; w = T[n] + (np.asarray(w, float) - T[n]) * k; p.c[n, 3:6] = np.linalg.solve(A[h], w - T[h]) - (p.sk.head[n] - p.sk.head[h]); p._w = None
    if k > 0: o = p.world()[0][n]; o = o / np.cbrt(np.linalg.det(o)); u_, _, v_ = np.linalg.svd(o * (1 - k) + R * k); p.face(bone, u_ @ v_)


def band(p, t, u):                                                                                                                # the bow of a proud musician: hat off, down, hat on
    g = dict(rg=[20, 34, 34], re=[1, .1, -.1]); a = mk(**HAP, **g, RH=[8.6, 31.8, 5.2], rq=[-.55, .55, -.3, -.75, -.6, 0], hd=[-3, 0, 0]); b = mk(**{**HAP, 'sm': [1.4], 'hr': [6, 0, 0]}, **g, RH=[15.0, 16.5, 9.5], rq=[.35, -.2, .9, -.2, .9, .3], LH=[-3.5, 13.5, 12.5], lq=[.95, .1, .2, 0, 0, -1], le=[-1, -.2, .1], br=[24, 0, 0], hd=[13, 0, 0], lid=[60], low=[20]); o = mk(**HAP)
    on(p, track([(0, o, None), (.45, a, 'ease'), (.60, a, None), (1.15, b, 'ease'), (1.75, b, None), (2.35, a, 'ease'), (2.5, a, None), (3.0, o, 'ease')])(t)); k = ss(.52, .85, t) * (1 - ss(2.05, 2.40, t))
    if k > 0: A, T = p.world(); i = p.sk.i('handR'); M = A[i] / np.cbrt(np.linalg.det(A[i])); put(p, 'hat', T[i] + M @ V3(-3.6, -6.2, 1.2), M @ rot((0, 0, 96)), k)
    lively(p, u, 2, .4)


f.clip('band', 3., fn=band, floor=None)


def peek(p, t, u):                                                                                                                # his right eye is the origin: a big friendly eye in a window
    p.move('root', *(-EYE)); q = ss(.0, .08, u) * (1 - ss(.92, 1., u)); on(p, mk(HOLD, hip=[0, 0, 0], hr=[0, 0, 0], br=[0, 0, 0], hd=[0, 0, 0], bw=[0.], look=[30 * wave(u, 1), 9 * wave(u, 2, .1)], lid=[-8 - 6 * wave(u, 2)], low=[4], br_=[.6 + .4 * wave(u, 2), 10], sm=[.9 + .2 * wave(u, 1)], jaw=[4 + 3 * wave(u, 2)])); blinks(p, u, (.46, .52), (.55, .60)); p.rot('hat', 1.5 * wave(u, 2), 0, 2 * wave(u, 1))


f.clip('peek', 4., loop=True, fn=peek, floor=None)
PQ = np.array([-.30, 0, .95, 0, 1, 0]); PC = V3(13.85, 4.6, 1.9) - WR * V3(-1, 1, 1); PALM = mk(RH=V3(0, 11, 20) - att(PQ, 1) @ PC, rq=PQ, rg=[-6, 0, 0], re=[1, -.5, .1], LH=[-13.2, 9.6, 7.0], br=[19, -10, -2], hr=[5, -3, 0], hd=[-5, 6, 4], look=[-4, -18], sm=[1.1], jaw=[7], br_=[.8, 14], dr=[-6])
f.clip('palm', 3., loop=True, fn=lambda p, t, u: (on(p, mk(PALM, br=[19 + .8 * wave(u, 1), -10, -2], hd=[-5 + 2 * wave(u, 1, .1), 6 + 3 * wave(u, 1, .25), 4], rg=[-6 + 3 * wave(u, 1), 2 + 2 * wave(u, 1), 2 + 2 * wave(u, 1, .1)])), lively(p, u, 2, .5), blinks(p, u, (.3, .36), (.70, .76))), floor=None)

# ---------------------------------------------------------------- what can be hit, and the places the game asks for
f.hit('bow', 'sphere', 3.3, (0, 0, 7.6), 'weak')
for q, x in (('L', -1), ('R', 1)):
    m = V3(-x, 1, 1); f.hit('thb' + q, 'sphere', 1.7, (TH[1] * .35 + TH[2] * .65 - TH[1]) * m, 'weak'); f.hit('mdb' + q, 'sphere', 3.3, (V3(-14.9, .9, 1.8) - MD[1]) * m, 'weak')                                    # one ball round the three taped tips
f.hit('body', 'sphere', 9.4, (0, 4.6, -.9))  # round like his fur: as a box its back wall stood in front of the bow tie (measured, floor9/code/fur_best.py)
f.hit('hips', 'box', (18.0, 15.0, 19.4), (0, 1.6, -.6)); f.hit('head', 'box', (13.4, 11.4, 13.0), (0, 4.4, 2.4), 'head'); f.hit('hat', 'box', (7.4, 9.4, 7.6), (.6, 4.6, 0))
for q, x in (('L', -1), ('R', 1)):
    f.hit('arm' + q, 'sphere', 5.0, (x * 1.6, -3.2, -.3)); f.hit('fore' + q, 'sphere', 4.6, (x * -.1, -4., .8)); f.hit('hand' + q, 'box', (3.4, 6.6, 6.4), (-x * .6, -3.4, .4)); f.hit('foot' + q, 'box', (6.0, 5.2, 10.8), (x * .1, .1, 1.7))
P = lambda n, b, a: f.point(n, b, tuple(a), model=True)                                                                           # noqa: E731
P('mouth', 'jaw', (0, 31.2, 10.4)); P('eyeL', 'eyeL', ID('eyeL')); P('eyeR', 'eyeR', ID('eyeR')); P('bow', 'bow', (0, BY, 8.0)); P('finger', 'ixbR', IX[2] * V3(-1, 1, 1)); P('palm', 'handR', V3(13.85, 4.6, 1.9)); P('handL', 'handL', (-14.2, 6.2, 1.8)); P('handR', 'handR', (14.2, 6.2, 1.8)); P('hat', 'hat', HATB + f.hatR @ V3(0, 8.8, 0))
for i, (b, C) in enumerate((('thb', TH), ('ixb', IX), ('mdb', MD))): P('nail%d' % (i + 1), b + 'L', C[2]); P('nail%d' % (i + 4), b + 'R', C[2] * V3(-1, 1, 1))
for i, (b, c) in enumerate(f.hooks): P('hook%d' % (i + 1), b, c)
P('perch1', 'hips', (0, 14.1, -7.9)); P('perch2', 'hips', (0, 19.7, -8.7)); P('perch3', 'body', (-6.7, 29.65, -7.9)); P('perch4', 'body', (6.7, 29.65, -7.9)); P('perch5', 'hat', HATB + f.hatR @ V3(0, 8.8, 0))
if __name__ == '__main__': f.main()
