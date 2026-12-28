"""KERNEL: an unpopped grain of corn, drafted yesterday. A leaf folded into a cap, boots three sizes too big, terrified. Proud of: the boots. Hit: a dent. Swells: something white looks out under the cap."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('kernel', 'KERNEL', 'Drafted yesterday. Popping today.', floor=2, size=.45, radius=.17, height=.46, tex=512, pen=.0036, accent='#ff5a2a', stats=dict(hp=10, speed=4.3), stride=.46, aim='body', aimLimit=(30, 20), outline=.42, pitch=5)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .105, 0)); f.bone('top', 'body', (0, .25, 0)); f.bone('cap', 'top', (0, .365, 0)); f.bone('pop', 'body', (0, .21, 0))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('foot' + S_, 'root', (s * .062, .05, .0)); f.bone('arm' + S_, 'body', (s * .125, .205, .0)); f.bone('hand' + S_, 'arm' + S_, (s * .172, .150, .02))

S = Sculpt(res=.0055, zone='corn', bone='body'); S.add(ell((0, .178, 0), (.146, .108, .112))).add(cone((0, .22, 0), (0, .345, -.004), .098, .040), .055, 'corn', 'top')
S.add(ell((0, .135, .085), (.070, .035, .035)), .02).cut(ell((0, .136, .128), (.050, .017, .040)), .004, 'maw')
f.sculpt('grain', S, tris=560, weights=lambda V: (lambda k: dict(top=k, body=1 - k))(ss(.20, .32, V[:, 1])), wobble=.1)
f.add('teeth', same([rounded((.024, h, .014), .005, at=(x, .141, .114)) for x, h in ((-.0135, .024), (.0135, .028))]), 'tooth', 'body', line=.5, contact=.4)
f.eye('eyeL', (-.054, .218, .076), .052, 'body', deg=(-4, -12, 0), flat=.97, iris='#2f8f8a', pupil=.34, irisr=.44, lid='#f0a01e', lidopen=40, lidtilt=16, glow=.1, dens=1.5, n=12)
S = Sculpt(res=.0055, zone='boot', bone='footL'); S.add(cone((-.062, .100, -.012), (-.062, .045, -.008), .040, .036)).add(torus((-.062, .108, -.012), .037, .012), .004, 'cuff').add(ell((-.064, .036, .038), (.047, .040, .078), (0, -7, 0)), .018).keep(plane((0, -1, 0), 0), .003)
f.sculpt('bootL', S, tris=210, weights='footL'); f.mirror('bootL')
f.add('armL', merge(pipe([(-.118, .205, 0), (-.150, .186, .004), (-.170, .152, .018)], .0135, 5, 4, cap='flat'), globe((-.176, .138, .024), (.026, .028, .026), 7, 5).zoned('glove'), pipe([(-.166, .142, .036), (-.150, .140, .052)], .011, 4, 2).zoned('glove')), 'corn', Chain(['armL', 'handL'], (-.180, .11, .03), .5), line=.8, contact=.5); f.mirror('armL')
MC = rot((-6, 0, 11)); CP = V3(.004, .352, -.002)
f.add('cap', merge(plate([(-.090, -.012), (.098, -.012), (.112, .022), (.040, .070), (-.050, .062), (-.098, .018)], .088, .026).at(CP, R=MC @ rot((0, -90, 0))).zoned('husk'), plate([(-.096, -.018), (.104, -.018), (.120, .018), (.0, .010), (-.106, .014)], .108, .014).at(CP, R=MC @ rot((0, -90, 0))).zoned('band')), 'husk', 'cap', line=.9)
f.add('tuft', globe(CP + MC @ V3(0, .030, .122), (.022, .022, .022), 7, 5), 'red', 'cap', line=.8)
S = Sculpt(res=.0085, zone='pop', bone='pop'); Q = V3(0, .22, 0)
for i, (d, r) in enumerate((((0, 0, 0), .085), ((.095, .045, .02), .068), ((-.095, .030, .035), .072), ((.02, .115, -.02), .070), ((.0, -.02, .095), .072), ((-.04, .06, -.090), .068), ((.075, -.060, -.03), .060), ((-.070, -.065, .0), .058), ((-.05, .095, .055), .052), ((.065, .06, .070), .050))): S.add(ball(Q + V3(*d), r), .014)
f.sculpt('blossom', S, tris=430, weights='pop', wobble=.3, contact=0)

f.coat('corn', '#ffc21f', shade='#d0581a', hi='#fff6b8', shine=.12, dots=.9, scuff=0, grime=0, crease=.5, ao=.35, light=.7); f.coat('maw', '#5a0c1e', shade='#2a0612', light=0, scuff=0, grime=0); f.coat('tooth', '#fff6dc', shade='#d9a24a', scuff=0, grime=0); f.coat('boot', '#4a3568', shade='#1e1236', hi='#b6a0ff', shine=.3, scuff=.2, grime=.3); f.coat('cuff', '#1f8f96', shade='#0e3f5a', scuff=0)
f.coat('glove', '#fff3d8', shade='#b98a5a', scuff=0, grime=.1); f.coat('husk', '#8cc63a', shade='#2c6a30', hi='#e2f59a', scuff=0, grime=0); f.coat('band', '#f2401f', shade='#8c1234', hi='#ff9a70', scuff=0, grime=0); f.coat('red', '#ffd23a', shade='#b0601a', hi='#fffbd0', scuff=0, grime=0); f.coat('pop', '#fff8e4', shade='#e2ab5a', hi='#ffffff', scuff=0, grime=0, ao=.6); f.coat('lidL', '#ff9a2e', shade='#d0581a', hi='#ffe0a0', scuff=0, grime=0, ao=.0, crease=0); f.coat('lidR', '#ff9a2e', shade='#d0581a', hi='#ffe0a0', scuff=0, grime=0, ao=.0, crease=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; c = t.at('grain'); w = {'a': ('#ffe9a0', '#ff9a1c', '#ffd54a'), 'b': ('#ffd0b0', '#b81838', '#ff6a4a'), 'c': ('#d8d0ff', '#3a3aa8', '#8a90ff')}[f.variant or 'a']
    t.fill(c * t.edge(.305 + .012 * np.sin(np.arctan2(x, z) * 5) - y), w[0]); t.dots(c, np.clip((.16 - y) * 9, 0, .8), w[1]); t.fill(c * t.bands(np.arctan2(x, z) * .10 + .006 * np.sin(y * 60), .030, .22, .001) * (y > .12) * (y < .29), w[2]); g = t.at('husk'); t.fill(g * t.bands(y + .3 * z, .016, .22, .001), '#5ea02c')


@f.over
def drawings(t):
    m = (t.at('corn') > .5) & (t.P[:, 2] > 0); Q = t.P[m]
    for s in (-1, 1): t.stroke([tuple(Q[np.argmin((Q[:, 0] - s * x_) ** 2 + (Q[:, 1] - y_) ** 2)]) for x_, y_ in ((.012, .314), (.026, .315), (.040, .309), (.054, .297))], .0066, on='corn', depth=6)                    # brows of a boy who heard a noise
    for s in (-1, 1): [t.stroke([(s * (.088 + .012 * i), .165, .09), (s * (.094 + .012 * i), .152, .09)], .003, '#e0561a', on='corn', depth=8) for i in range(3)]
    p = t.at('pop'); t.fill(p * ss(.66, .68, t.noise(34, 2, 4)), '#ffdf8a')
    for x in (-.036, .036): t.decal((x, .215, .17), (0, 0, 1), .052, lambda cv: [cv.brush(q, 12, INK) for q in ([(-32, -32), (32, 32)], [(-32, 32), (32, -32)])], on='pop', depth=.05)
    t.decal((0, .168, .165), (0, 0, 1), .05, lambda cv: cv.brush([(-34, 8), (0, -14), (34, 8)], 10, INK), on='pop', depth=.06)
    for s in (-1, 1): t.stroke([(s * .062 - .022, .070, .05), (s * .062 + .022, .070, .05)], .0035, '#d9c8ff', on='boot', depth=8); t.stroke([(s * .062 - .022, .058, .075), (s * .062 + .022, .058, .075)], .0035, '#d9c8ff', on='boot', depth=8)


@f.skin('b')
def ruby(c): c.coat('corn', '#e23a48', shade='#7a1040', hi='#ffd0c0', shine=.12, dots=.9, scuff=0, grime=0, crease=.5, ao=.35, light=.7); c.coat('lidL', '#ff6a5a', shade='#a01a48', hi='#ffd0c0', scuff=0, grime=0, ao=.0, crease=0); c.coat('lidR', '#ff6a5a', shade='#a01a48', hi='#ffd0c0', scuff=0, grime=0, ao=.0, crease=0)


@f.skin('c')
def blue(c): c.coat('corn', '#6a70e8', shade='#2a2480', hi='#e0e4ff', shine=.12, dots=.9, scuff=0, grime=0, crease=.5, ao=.35, light=.7); c.coat('lidL', '#9aa0ff', shade='#4038b0', hi='#e8eaff', scuff=0, grime=0, ao=.0, crease=0); c.coat('lidR', '#9aa0ff', shade='#4038b0', hi='#e8eaff', scuff=0, grime=0, ao=.0, crease=0)


# ---- moves
SW = [('top', 5., .22, .7), ('cap', 4.5, .25), (['armL', 'armR'], 4., .3, .6)]


def hide(p, k=.02): p.size('pop', k); return p


def feet(p, u, length, lift, duty=.5, toe=24):
    hide(p)
    for n, ph in (('L', 0.), ('R', .5)):
        z, y, on = stride(u, length, lift, duty, ph); p.move('foot' + n, z=z, y=y)
        if not on: p.rot('foot' + n, -toe * np.sin(np.pi * min(y / lift, 1) * .5))


def idle(p, t, u): hide(p); p.squash('body', 1 + .035 * wave(u, 2)); p.rot('top', 0, 14 * wave(u), 5 * wave(u, 1, .2)); p.rot('body', 0, 5 * wave(u)); p.rot('eyeL', 0, 22 * wave(u, 1, .05)); p.rot('eyeR', 0, 22 * wave(u, 1, .05)); p.add('arm* rz-16; hand* rx-20'); b = bump(u, .55, .62) + bump(u, .66, .73); p.rot('lidL', 90 * b); p.rot('lidR', 90 * b); p.rot('footR', -22 * max(0, wave(u, 4)) * (u > .5))


f.clip('idle', 1.4, loop=True, fn=idle, follow=SW)


def gait(length, lift, lean, arms, duty=.5):
    def fn(p, t, u): feet(p, u, length, lift, duty); w = wave(u); p.move('body', y=.022 * abs(wave(u, 1, .1))); p.rot('body', lean, 10 * w, 9 * wave(u, 1, .25)); p.squash('body', 1 + .06 * wave(u, 2, .1)); p.rot('top', -lean * .5, -8 * w, 0); p.rot('armL', arms * w, 0, -12); p.rot('armR', -arms * w, 0, 12)
    return fn


f.clip('move', .30, loop=True, fn=gait(.46, .07, 12, 50), events=[(.02, 'step'), (.17, 'step')], follow=SW)


def march(p, t, u): gait(.40, .13, -6, 0, .55)(p, t, u); w = wave(u); p.rot('armL', -70 * max(w, 0) + 30 * max(-w, 0), 0, -6); p.rot('armR', 70 * min(w, 0) + 30 * max(w, 0), 0, 6); p.rot('top', -4); p.rot('lidL', -6); p.rot('lidR', -6)


f.clip('march', .42, loop=True, fn=march, events=[(.02, 'step'), (.23, 'step')], follow=SW)


def run(p, t, u): gait(.52, .10, 24, 0, .42)(p, t, u); p.rot('armL', -150 + 26 * wave(u), 0, -34); p.rot('armR', -150 - 26 * wave(u), 0, 34); p.size('eyeL', 1.12); p.size('eyeR', 1.12); p.move('cap', y=.03 * abs(wave(u))); p.rot('cap', -16)


f.clip('run', .24, loop=True, fn=run, events=[(.02, 'step'), (.14, 'step')], follow=SW)


def spawn(p, t, u): hide(p); y = key(t, (0, .0), (.22, .30, 'out'), (.42, 0, 'in')); g = key(t, (0, .05), (.18, 1.05, 'out'), (.3, 1)); p.size('root', g); p.move('root', y=y); p.rot('root', 0, key(t, (0, -200), (.42, 0, 'out'))); p.squash('body', 1 + .20 * bump(t, .02, .3) - .30 * bump(t, .42, .62) + .10 * bump(t, .62, .76)); p.add('arm* rz-90', bump(t, .05, .6)); p.move('cap', y=.10 * bump(t, .36, .62)); p.rot('lidL', 60 * bump(t, .42, .6)); p.rot('lidR', 60 * bump(t, .42, .6))


f.clip('spawn', .75, fn=spawn, events=[(.02, 'open'), (.42, 'land')], follow=SW)


def hurt(p, t, u): hide(p); k = hit(u); p.squash('body', 1 - .24 * k); p.rot('body', -20 * k, 0, 10 * k); p.rot('lidL', 90 * k); p.rot('lidR', 90 * k); p.add('arm* rz-70', k); p.move('cap', y=.06 * k); p.rot('cap', -20 * k)


f.clip('hurt', .22, fn=hurt)


def stun(p, t, u): hide(p); p.rot('body', 8 * wave(u), 0, 12 * wave(u, 1, .25)); p.rot('top', 14 * wave(u, 1, .1), 0, 16 * wave(u, 1, .35)); p.rot('eyeL', 30 * wave(u, 1), 30 * wave(u, 1, .25)); p.rot('eyeR', 30 * wave(u, 1, .5), 30 * wave(u, 1, .75)); p.rot('cap', 20, 0, 14 * wave(u, 1, .5)); p.add('arm* rz-24')


f.clip('stun', 1., loop=True, fn=stun, follow=SW)


def taunt(p, t, u): hide(p); k = key(t, (0, 0), (.14, 1, 'back'), (.62, 1), (.82, 0)); p.squash('body', 1 + .12 * k); p.rot('body', -6 * k); p.rot('armR', -96 * k, -30 * k, 60 * k); p.rot('handR', -40 * k, 0, -70 * k); p.rot('armL', 10 * k); p.rot('lidL', -8 * k); p.rot('lidR', -8 * k); p.move('root', y=.02 * bump(t, .05, .2)); p.rot('footL', 0, -14 * k); p.rot('footR', 0, 14 * k)


f.clip('taunt', .9, fn=taunt, follow=SW)


def swell(p, t, u):                                                                                                               # cooks: jumps from foot to foot, grows, the white comes out under the cap
    k = ramp(u, .02, .9); s = np.sin(t * TAU * 11) * (1 - ramp(u, .9, 1)); g = 1 + .52 * k + .05 * s * k; p.size('body', g, 1 + .30 * k - .04 * s * k, g); p.size('pop', .02 + .74 * ss(.35, .95, u) + .04 * s * k); p.move('pop', y=.085 * ss(.35, .95, u)); p.move('cap', y=.075 * ss(.35, .95, u)); p.rot('cap', -16 * k + 6 * s * k, 0, 10 * k); p.size('eyeL', 1 + .25 * k); p.size('eyeR', 1 + .25 * k); p.rot('lidL', -14 * k); p.rot('lidR', -14 * k); p.rot('armL', 0, 0, -78 * k + 10 * s); p.rot('armR', 0, 0, 78 * k + 10 * s); q = np.sin(t * TAU * 4.5) * (1 - ramp(u, .9, 1)); p.move('footL', x=-.05 * k, y=.05 * max(q, 0)); p.move('footR', x=.05 * k, y=.05 * max(-q, 0)); p.move('body', y=.025 * k); p.rot('body', 0, 0, 7 * q)


for n in ('swell', 'tell_swell'): f.clip(n, .62, fn=swell, follow=SW[2:])


def die(p, t, u):                                                                                                                 # POP. What lands is a snack
    k = key(t, (0, 0), (.07, 1, 'out')); h = key(t, (.0, 0), (.24, .42, 'out'), (.48, 0, 'in'), (.58, .07, 'out'), (.68, 0, 'in')); b = key(t, (0, 1.3), (.05, 1.6), (.09, .10, 'in')); p.size('body', b); p.size('pop', key(t, (0, .4), (.08, 1.45, 'out'), (.16, 1.12), (.48, 1.05), (.54, 1.22), (.66, 1.05)) / b); sq = 1 - .30 * bump(t, .46, .58) - .16 * bump(t, .66, .76); p.size('pop', sq ** -.5, sq, sq ** -.5); y = .10 + h - .085 * ramp(t, .2, .48); p.move('body', y=y - .02); p.rot('pop', key(t, (0, 0), (.48, -350, 'out'), (.68, -385))); p.move('pop', y=.03 * (1 - ramp(t, .2, .48)) / b)
    for s, n in ((-1, 'L'), (1, 'R')): a = key(t, (0, 0), (.42, 1, 'out')); p.move('foot' + n, x=s * .30 * a, y=.45 * bump(t, 0, .44) + .0 * a, z=-.08 * a); p.rot('foot' + n, 300 * s * a if s > 0 else -80 * a, 0, s * (90 * a if s < 0 else 60 * a)); p.size('arm' + n, 1 - .99 * k)
    c = key(t, (0, 0), (.32, .62, 'out'), (.78, .0, 'in')); W = p.where('body'); put(p, 'cap', V3(-.05 - .16 * u, .10 + c + .26 * (1 - ramp(t, .1, .78)), -.10 * u), (20 * np.sin(t * 7), 90 * u, 24 * np.sin(t * 9) * (1 - u))); p.size('cap', 1 / max(b, .1)); _ = W


f.clip('die', .85, fn=die, events=dict(pop=.03, land=.48))
f.hit('body', 'sphere', .16, (0, .08, 0)); f.hit('top', 'sphere', .10, (0, .06, 0))
f.point('mouth', 'body', (0, .14, .13), model=True); f.point('top', 'cap', (0, .42, 0), model=True)

if __name__ == '__main__': f.main()
