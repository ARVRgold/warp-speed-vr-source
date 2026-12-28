"""SUNNY SIDE: a fried egg that wants to be on your face. Proud of its runny grin; skates on its own grease; hides a second, kissing face underneath. Hit: the yolk slops back like jelly."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('sunnyside', 'SUNNY SIDE', 'Best served on your face.', floor=2, size=.6, radius=.27, height=.32, tex=512, pen=.0032, accent='#ff5a1f', stats=dict(hp=15, speed=3.4), stride=.8, aim='head', aimLimit=(60, 30), outline=.45, pitch=5.5)
f.bone('root', None, (0, 0, 0)); f.bone('white', 'root', (0, .03, 0)); f.bone('head', 'white', (0, .075, 0)); f.bone('jaw', 'head', (0, .140, .03)); f.bone('kiss', 'white', (0, .03, -.052))
AN = [k * TAU / 8 for k in range(8)]
for k, a in enumerate(AN): f.bone('p%d' % k, 'white', (np.sin(a) * .115, .03, np.cos(a) * .115))
R = lambda a: .272 * (1 + .10 * np.sin(3 * a + .9) + .075 * np.sin(5 * a + 2.2) + .035 * np.sin(9 * a))                              # noqa: E731    rim of the white, a from +z to +x

# ---- the white: a puddle with a thick rim, hollow underneath, where the other face lives
a = np.linspace(0, TAU, 60, endpoint=False); S = Sculpt(res=.0058, zone='white', bone='white')
S.add(extrude((0, .0155, 0), np.stack([np.sin(a) * R(a), -np.cos(a) * R(a)], 1), .0125, .011, (-90, 0, 0))).add(ell((0, .034, 0), (.190, .052, .180)), .05)
for x, z, r in ((-.19, .08, .034), (.20, -.06, .040), (.10, -.19, .030), (-.12, -.18, .038), (.17, .12, .026), (-.225, -.04, .022)): S.add(ell((x, .026, z), (r, r * .62, r)), .012)
S.cut(ell((0, -.030, 0), (.205, .058, .20)), .02, 'belly').add(torus((0, .022, -.052), .034, .0175, (0, 0, 0), .9), .006, 'lips', 'kiss').cut(ell((0, .012, -.052), (.022, .030, .011)), .006, 'maw', 'kiss')
S.disp(lambda P: .007 * (noise(P, 17, 2, 3) - .5))


def skirt(V):
    x, y, z = V.T; r = np.hypot(x, z); u = np.mod(np.arctan2(x, z) / TAU * 8, 8); s = ss(.10, .215, r); k0 = ss(.062, .044, np.hypot(x, z + .052)) * (y < .040); w = dict(white=(1 - s) * (1 - k0), kiss=k0)
    for k in range(8): d = np.minimum(np.mod(u - k, 8), np.mod(k - u, 8)); w['p%d' % k] = s * np.clip(1 - d, 0, 1) * (1 - k0)
    return w


f.sculpt('white', S, tris=1180, weights=skirt, wobble=lambda V: .5 * ss(.15, .28, np.hypot(V[:, 0], V[:, 2])), maxedge=.075)

# ---- the yolk is the head
S = Sculpt(res=.0050, zone='yolk', bone='head')
S.add(ell((0, .143, .0), (.133, .125, .130)))
S.cut(tube([(-.122, .205, .062), (-.080, .158, .108), (-.01, .137, .134), (.065, .150, .118), (.114, .190, .070)], [.004, .017, .026, .020, .005], 14), .006, 'maw', 'head')
DR = [[S.ray((x, y, 1), (0, 0, -1))[0] for x, y in q] for q in (((-.066, .134), (-.072, .112), (-.076, .092)), ((.022, .110), (.026, .096), (.030, .084)))]
S.add(tube([*DR[0], DR[0][-1] + (-.002, -.013, .002)], [.007, .011, .012, .0165], 12), .008, 'drip', 'jaw').add(tube([*DR[1], DR[1][-1] + (.001, -.008, .002)], [.006, .010, .012, .015], 10), .008, 'drip', 'jaw').keep(plane((0, -1, 0), -.050), .004)
mouthy = lambda V: ss(.004, -.012, V[:, 1] - np.interp(V[:, 0], [-.122, -.080, -.01, .065, .114], [.205, .158, .137, .150, .190])) * ss(-.02, .06, V[:, 2])                                     # noqa: E731
f.sculpt('yolk', S, tris=640, weights=lambda V: dict(jaw=mouthy(V), head=1 - mouthy(V)), wobble=.35, dens=1.35)
f.eye('eyeL', (-.054, .252, .048), .050, 'head', deg=(-4, -12, 0), iris='#16b8b0', pupil=.36, irisr=.60, lid='#ffb514', lidopen=30, lidtilt=-20, both=False, n=10, dens=1.5, glow=.25)
f.eye('eyeR', (.052, .243, .056), .038, 'head', deg=(-4, 12, 0), iris='#16b8b0', pupil=.34, irisr=.60, lid='#ffb514', lidopen=12, lidtilt=24, both=False, n=10, dens=1.5, glow=.25)
clean_eyes(f)
f.add('teeth', teeth([(-.082, .182, .096), (-.012, .164, .130), (.074, .174, .106)], 5, [.030, .040, .026, .038, .028], (0, -1, .10), .0150, jitter=.15, k=4, shrink=0, seed=3), 'shell', 'head', line=.7, contact=.6)

# ---- colors
f.coat('white', '#fffaf0', shade='#a99fd6', shine=.35, light=.8, dots=.8, grime=0, scuff=0); f.coat('belly', '#f3c06a', shade='#b0602a', shine=.12, light=0, dots=.7, grime=0, scuff=0, ao=.25); f.coat('lips', '#ff4a2a', shade='#a0122a', shine=.8, light=.8, ao=.2, grime=0, scuff=0); f.coat('maw', '#7a0f22', shade='#3a0514', light=0, ao=.6)
f.coat('yolk', '#ffb514', shade='#e8590c', hi='#fff2a0', shine=.9, light=.4, dots=.9, grime=0, scuff=0); f.coat('drip', '#ffc93a', shade='#f07a10', shine=.9, light=1, grime=0, scuff=0, ao=.5); f.coat('shell', '#fff3dc', shade='#d99a6a', shine=.3, ao=.4)
for z in ('lidL', 'lidR'): f.coat(z, '#ffc22a', shade='#e8590c', hi='#fff2a0', shine=.6, light=.4, ao=.3, crease=0, scuff=0, grime=0)


@f.under
def fried(t):
    x, z = t.P[:, 0], t.P[:, 2]; r = np.hypot(x, z) / R(np.arctan2(x, z)); n = t.noise(26, 3, 2) - .5; w = t.at('white'); c = dict(b=('#f2c26a', '#b9691f', '#6b2f10'), c=('#8a4a22', '#4a2418', '#1c0e12')).get(f.variant, ('#ffe6b0', '#eda03a', '#9a4a14'))
    lace = lambda e: ss(e, e + .02, r + .17 * n)                                                                                  # noqa: E731    crispy lace toward the rim
    t.fill(w * lace(.89), c[0]); t.fill(w * lace(.97), c[1]); t.fill(w * lace(1.035), c[2])
    if f.variant == 'b': t.fill(w * ss(.60, .63, t.noise(11, 2, 8)), '#ffdf9a')
    b = t.at('belly'); t.fill(b * ss(.55, .58, t.noise(30, 2, 5)), dict(c='#3a1c18').get(f.variant, '#ffe3a6')); t.fill(b * ss(.63, .66, t.noise(24, 2, 15)), dict(c='#1c0e12').get(f.variant, '#c4722a'))


@f.over
def print_(t):
    sockets(t, 'yolk')
    t.spots(26, (.0022, .0042), '#3a2a35', on='white', seed=4); t.spots(9, (.002, .0035), '#3a2a35', on='yolk', seed=6)
    for q, w in (([(-.113, .175, -.045), (-.104, .212, -.030), (-.080, .240, -.020)], .0085), ([(-.121, .150, -.050), (-.122, .156, -.048)], .007), ([(.108, .205, -.03), (.092, .228, -.03)], .006), ([(-.016, .236, .082), (.010, .238, .083)], .0075)): t.stroke(q, w, '#fff6c0', on='yolk')
    for c, k in (('#e8590c', .0035), ('#ffc22a', 0), ('#fff2a0', -.0095)):                                                          # what ran out of the grin
        for q, w in (([(-.074, .07, .125), (-.082, .06, .150), (-.080, .05, .175), (-.092, .04, .200)], [.008, .010, .011, .017]), ([(.030, .07, .128), (.036, .06, .150), (.034, .05, .166)], [.008, .010, .015])): t.stroke(np.array(q) + ((0, 0, 0) if k > -.005 else (-.004, 0, .004)), np.maximum(np.array(w) + k, .0012), c, taper=(0, 0), wob=.1, on='white', depth=5)
    for x, z, r in ((-.19, .08, .034), (.20, -.06, .040), (.10, -.19, .030), (-.12, -.18, .038), (.17, .12, .026), (-.225, -.04, .022)):                                   # blisters
        t.stroke([(x + np.cos(q) * r * .95, .06, z + np.sin(q) * r * .95) for q in np.linspace(-.6, 2.6, 7)], .0022, '#c4722a' if f.variant != 'c' else '#1c0e12', on='white')

    def other(cv):                                                                                                                # the face you get to know from 15 centimeters
        for s, r, px in ((-1, 25, 9), (1, 20, -7)):
            c = (s * 24, 26 + (s > 0) * 3); cv.put(cv.mask(ellipse(c, r + 2.6, r * .92 + 2.6))); cv.put(cv.mask(ellipse(c, r, r * .92)), '#fffaf0'); cv.screen(cv.mask(ellipse(c, r, r * .92)), lambda u, v, c=c, r=r: np.clip((c[1] - v) / r * .5, 0, .5), '#c9b8e8', 3.4)
            p = (c[0] + px, c[1] - 5); cv.put(cv.mask(ellipse(p, r * .52))); cv.put(cv.mask(ellipse(p, r * .42)), '#16b8b0'); cv.put(cv.mask(ellipse(p, r * .24))); cv.put(cv.mask(ellipse((p[0] - r * .16, p[1] + r * .2), r * .11)), '#ffffff')
            cv.brush([(c[0] - r - 2, c[1] + r * .5), (c[0], c[1] + r * 1.12), (c[0] + r + 2, c[1] + r * .7)], [2, 3.6, 2]); [cv.brush([(c[0] + r * np.cos(a), c[1] + r * np.sin(a)), (c[0] + r * 1.42 * np.cos(a + .12 * s), c[1] + r * 1.38 * np.sin(a + .12 * s))], 1.8) for a in (np.pi / 2 - .5, np.pi / 2, np.pi / 2 + .5)]
        for s in (-1, 1): cv.put(cv.mask(ellipse((s * 40, -8), 9, 7)), '#ff7a4a'); [cv.brush([(s * 40 + d - 3, -12), (s * 40 + d + 3, -4)], .9, '#c4301e') for d in (-4, 1, 6)]
    t.decal((0, .03, .010), (0, -1, 0), .250, other, up=(0, 0, 1), on='belly', depth=.10)


@f.skin('b')
def _(f): f.coat('white', '#ffe9b8', shade='#b8703a', shine=.25, light=.4, grime=0, scuff=0); f.coat('yolk', '#ffcf6e', shade='#d9713a', hi='#fff6d8', shine=.6, light=1, grime=0, scuff=0); f.coat('drip', '#ffa51f', shade='#e0600c', shine=.9, light=1, grime=0, scuff=0, ao=.5); [f.coat(z, '#ffcf6e', shade='#d9713a', light=.4, ao=.3, crease=0, scuff=0, grime=0) for z in ('lidL', 'lidR')]; f.coat('belly', '#fff0cc', shade='#c9814a', light=0, ao=.25, grime=0, scuff=0)


@f.skin('c')
def _(f): f.coat('white', '#a8683a', shade='#4a2030', hi='#d99a5a', shine=.06, light=.4, grime=0, scuff=0); f.coat('yolk', '#ff6a1a', shade='#9c1a18', hi='#ffd08a', shine=.7, light=1, grime=0, scuff=0, glow=.35); f.coat('drip', '#ff9a2a', shade='#e0400c', shine=.9, light=1, grime=0, scuff=0, ao=.5); [f.coat(z, '#d8431a', shade='#7a1220', light=.4, ao=.3, crease=0, scuff=0, grime=0) for z in ('lidL', 'lidR')]; f.coat('belly', '#6b3420', shade='#2a1018', light=0, ao=.25, grime=0, scuff=0)


# ---- moves
def lift(p, k, d): p.rot('p%d' % k, -d * np.cos(AN[k]), 0, d * np.sin(AN[k]))


def rim(p, d, n=1, u=0., amp=0.): [lift(p, k, d + amp * wave(u, n, -k / 8 * 2)) for k in range(8)]


JELLY = [('head', 3.2, .22, .3)]


def idle(p, t, u):
    rim(p, 2, 1, u, 7); p.squash('head', 1 + .05 * wave(u, 2)).rot('head', 3 * wave(u, 1), 9 * wave(u, 1, .2), 5 * wave(u, 1, .4)).rot('jaw', 5 + 5 * wave(u, 1, .1)); p.rot('lidL', 60 * bump(u, .62, .74)).rot('lidR', 60 * bump(u, .62, .74)); p.rot('eyeL', 0, 8 * wave(u, 1, .1)).rot('eyeR', 0, 8 * wave(u, 1, .1))


f.clip('idle', 1.6, loop=True, fn=idle)


def skate(p, t, u):
    """Grips, bunches up, shoots off on a film of grease."""
    p.move('root', y=.022 * bump(u, .50, 1.), z=hopz(u, .8, .02, .52)); g = bump(u, .02, .55); s = bump(u, .45, 1.); p.size('white', 1 - .10 * g + .02 * s, 1 + .35 * g - .10 * s, 1 - .20 * g + .22 * s); p.rot('white', -7 * s)
    for k in range(8): c = np.cos(AN[k]); lift(p, k, 4 + 26 * s * (c < -.3) + 20 * s * (c > .3) + 10 * g * wave(u, 2, k / 8))
    p.rot('head', 14 * g - 8 * s, 0, 0).rot('jaw', 4 + 18 * s)


f.clip('move', .5, loop=True, fn=skate, events=dict(step=.26), follow=JELLY)
f.clip('spawn', .9, keys={0: 'white y1.0 rx-180 q1.1; jaw rx20', .36: ('white y.06 rx0 q1.2; jaw rx20', 'in'), .46: ('white q.35; head q.55; jaw rx-4', 'out'), .62: ('white y.05 q1.15; head q1.35; jaw rx24; lidL rx-20; lidR rx-20', 'back'), .9: 'jaw rx5'}, fn=lambda p, t, u: rim(p, -30 * ramp(t, .30, .0) + 36 * bump(t, .36, .60)), events=dict(land=.38), follow=JELLY)
f.clip('hurt', .25, keys={0: 'jaw rx5', .08: ('white rx-20 q.8; head rx-34 q.8; jaw rx34; lidL rx60; lidR rx60', 'out'), .25: 'jaw rx5'}, fn=lambda p, t, u: rim(p, 34 * bump(u, 0, .9)))
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: (rim(p, 5, 1, u, 14), p.add('jaw rx20; lidL rx30; lidR rx8').rot('white', 6 * wave(u), 0, 6 * wave(u, 1, .25)).rot('head', 20 * wave(u), 0, 22 * wave(u, 1, .25)).rot('eyeL', 28 * wave(u, 2), 28 * wave(u, 2, .25)).rot('eyeR', 28 * wave(u, 2, .5), 28 * wave(u, 2, .75))))
f.clip('taunt', 1.1, keys={0: 'jaw rx5', .22: ('white rx-26 q1.1; head rx-10 q1.12; jaw rx32; lidL rx24; lidR rx24', 'back'), .85: 'white rx-26 q1.1; head rx-10 q1.12; jaw rx30; lidL rx24; lidR rx24', 1.1: 'jaw rx5'}, fn=lambda p, t, u: (rim(p, 14 * bump(u, .1, .9), 3, u, 20 * bump(u, .1, .9)), p.rot('head', 0, 0, 14 * np.sin(t * 24) * bump(u, .15, .9))), follow=JELLY)
f.clip('die', .9, keys={0: 'jaw rx5', .12: ('white y.16 q1.25; head q1.3; jaw rx40; lidL rx-20; lidR rx-20', 'out'), .34: ('white q.4; head sx1.5 sy.5 sz1.5; jaw rx10; lidL rx60; lidR rx60; eye* s.9', 'in'), .55: ('white sx1.25 sy.4 sz1.25; head sx1.75 sy.52 sz1.6; eyeL s.85 x-.03; eyeR s.85 x.03; lidL rx80; lidR rx80', 'out'), .9: 'white sx1.3 sy.35 sz1.3; head sx1.8 sy.48 sz1.65; eyeL s.8 x-.03; eyeR s.8 x.03; lidL rx80; lidR rx80'}, fn=lambda p, t, u: rim(p, 30 * bump(t, .05, .4)), events=dict(land=.34))
UP = 'white rx84 s1.14; head rx-78 q1.12 y.03; jaw rx34; lidL rx-24; lidR rx-24'
f.clip('tell_flip', .65, keys={0: 'jaw rx5', .16: ('white q.55 rx-6; head q.7; jaw rx-6; lidL rx30; lidR rx30', 'out'), .40: (UP, 'back'), .65: UP}, fn=lambda p, t, u: (rim(p, 24 * ramp(t, .2, .42), 2, t * 2, 14 * ramp(t, .3, .45) * ramp(t, .65, .55)), p.rot('white', 0, 5 * np.sin(t * 60) * ramp(t, .40, .5) * ramp(t, .65, .58))), follow=JELLY)


def grab(p, t, u): rim(p, 24 * ramp(t, .16, .02) - 58 * ramp(t, .14, .28) * ramp(t, .52, .38) + 30 * bump(t, .5, .72))


f.clip('do_flip', .85, keys={0: UP, .10: ('white rx120 y.10; head rx-80 q1.1; jaw rx34', 'out'), .30: ('white rx272 y.14; head q.9; jaw rx10', 'lin'), .40: 'white rx278 y.14; head q.9; jaw rx10', .59: ('white rx360 y.02; head q.8', 'in'), .67: ('white rx360 q.6; head q.6', 'out'), .85: ('white rx360; jaw rx5', 'back')}, fn=grab, events=dict(step=.04, strike=.30, land=.60))


STICK = .05 - 2 * f.sk.pos('white')[1]


def stuck(p, t, u):
    """For the frame the code gives it: origin a hand in front of the eyes, +y toward the face, +z up. So the egg hangs upside down round its origin, belly up; the rim holds on to your ears, the lips do not stop."""
    p.add('white rz180 y%.3f' % STICK); rim(p, -52, 1, u, 8); s = max(0, wave(u, 2)); p.size('kiss', 1.15 - .25 * s, 1 + 1.1 * s, 1.15 - .1 * s); p.rot('white', 0, 0, 5 * wave(u)); p.size('white', 1 + .04 * wave(u, 2), 1, 1 - .04 * wave(u, 2)); p.rot('head', 14 * wave(u, 2), 0, 14 * wave(u))


f.clip('stuck', 1.0, loop=True, fn=stuck, floor=None)


def sizzle(p, t, u): p.move('white', y=.018 * abs(wave(u, 3)), x=.004 * wave(u, 9)); rim(p, 8, 3, u, 16); p.squash('head', 1 + .10 * wave(u, 3)).rot('head', -6, 14 * wave(u), 6 * wave(u, 4)).rot('jaw', 14 + 8 * wave(u, 3)); p.add('lidL rx-14; lidR rx-14')


f.clip('sizzle', 1.0, loop=True, fn=sizzle)

f.hit('head', 'sphere', .19, (0, .06, .01)); f.hit('white', 'box', (.64, .14, .64), (0, .02, 0)); f.point('mouth', 'jaw', (0, .14, .14), model=True); f.point('belly', 'white', (0, .02, 0), model=True)

if __name__ == '__main__': f.main()
