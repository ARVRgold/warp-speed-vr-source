"""ODD SOCK: a sock puppet nobody wears. Stands on its cuff, the foot is the head, the zipper is the mouth. The worked example of FOEKIT.md."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('oddsock', 'ODD SOCK', 'Lost its twin in the dryer. Blames you.', floor=1, size=.5, radius=.20, height=.5, tex=512, pen=.0030, accent='#ff4c99', stats=dict(hp=12, speed=2.4), stride=.6, aim='head', aimLimit=(60, 35), outline=.42, pitch=5.5)

# ---- bones: cuff on the floor, up the leg, over the heel into the head
f.bone('root', None, (0, 0, 0)); f.bone('b0', 'root', (0, .01, -.05)); f.bone('b1', 'b0', (0, .09, -.055)); f.bone('b2', 'b1', (0, .165, -.06)); f.bone('head', 'b2', (0, .25, -.055)); f.bone('jaw', 'head', (0, .265, .01)); f.bone('tongue', 'jaw', (0, .250, .07)); f.bone('tongue1', 'tongue', (0, .252, .13)); f.bone('yarn', 'head', (0, .375, -.10)); f.bone('yarn1', 'yarn', (0, .42, -.12)); f.bone('pull', 'jaw', (-.076, .262, .10))
EYES = ((-1, .056, (-.052, .450, .072), (-.20, .16, .95)), (1, .043, (.054, .438, .090), (.24, .20, .93)))                      # side, radius, place, where it looks
for sx, r, c, n in EYES: f.bone('lid' + 'LxR'[sx + 1], 'head', c)

# ---- the sock
S = Sculpt(res=.0055, zone='wool')
S.add(cone((0, .035, -.05), (0, .09, -.055), .080, .066), .02, 'wool', 'b0').add(cone((0, .09, -.055), (0, .165, -.06), .066, .067), .03, 'wool', 'b1').add(cone((0, .165, -.06), (0, .26, -.055), .067, .078), .03, 'wool', 'b2')
S.add(ell((0, .295, -.092), (.076, .080, .070)), .03, 'heel', 'head')
S.add(tube([(0, .295, -.05), (0, .335, .05), (0, .352, .15)], [.080, .080, .076]), .035, 'wool', 'head').add(ell((0, .352, .185), (.079, .062, .064)), .02, 'toe', 'head')
S.add(tube([(0, .265, -.03), (0, .242, .06), (0, .222, .145)], [.060, .062, .060]), .03, 'wool', 'jaw').add(ell((0, .216, .165), (.068, .046, .058)), .02, 'toe', 'jaw')
S.cut(extrude((0, 0, 0), [(-.022, .272), (.30, .338), (.30, .228)], .2, .006).at(R=np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]])), .012, 'mouth', 'head')
S.add(torus((0, .026, -.05), .072, .024, sq=.9), .010, 'cuff', 'b0').add(torus((0, .062, -.05), .070, .016), .010, 'cuff', 'b0')
S.cut(box((0, -.1, 0), (.5, .1, .5)), .012, 'cuff', 'b0')
S.disp(lambda P: .0030 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .05) * 20) * ss(.085, .070, P[:, 1]) * ss(.004, .015, P[:, 1]) + .0035 * np.sin(P[:, 1] * 100 + 2 * np.sin(P[:, 0] * 30)) * ss(.09, .12, P[:, 1]) * ss(.24, .19, P[:, 1]))
f.sculpt('body', S, tris=1080, weights=Soft(.035), wobble=.15, maxedge=.07)

# ---- zipper, eyes, tongue, yarn
lip = lambda y0, y1, w, n=9: [(np.sin(a) * w, y0 + (y1 - y0) * np.cos(a) ** .6, -.004 + .238 * np.cos(a) ** .6) for a in np.linspace(-1.5, 1.5, n)]                                     # noqa: E731
f.add('zipU', teeth(lip(.285, .324, .080), 11, .024, (0, -1, .1), .0095, jitter=.05, sharp=False, k=5, flat=.75, shrink=.1), 'brass', 'head', line=.6, contact=.6)
f.add('zipD', teeth(lip(.262, .240, .072), 10, .022, (0, 1, .1), .0095, jitter=.05, sharp=False, k=5, flat=.75, shrink=.1), 'brass', 'jaw', line=.6, contact=.6)
for (sx, r, c, n), z in zip(EYES, ('button', 'button2')):
    M = look(n); f.add('eye' + 'LxR'[sx + 1], turned([(0, -.006), (r * .92, -.006), (r, 0), (r, .009), (r * .84, .013), (r * .70, .008), (0, .008)], 14, edge=80).at(c, R=M), z, 'head', dens=1.6)
    g = Mesh(*(lambda m: (m.V, m.F, m.st))(cupola(1., 0, 88, 9, 3, .16).at(deg=(-90, 0, 0)).at(deg=(-42, 0, 0)))); f.add('lid' + 'LxR'[sx + 1], g.at(scale=(r * 1.14, r * 1.14, r * .62)).at(deg=(0, 0, 20 * sx)).at(c, R=look(n) @ rot((-90, 0, 0)) @ np.diag([1., 1, 1])), 'lid', 'lid' + 'LxR'[sx + 1], line=.8, contact=0)
f.add('tongue', pipe([(0, .248, .05), (0, .256, .12), (0, .240, .21), (0, .196, .243)], [.026, .032, .032, .018], 7, 7, flat=.35, up=(1, 0, 0)), 'tongue', Chain(['tongue', 'tongue1'], (0, .20, .235)), wobble=.4)
f.add('yarn', [pipe([(0, .35, -.11), (.004, .40, -.125), (.03, .425, -.10), (.045, .405, -.08)], .0065, 4, 6, cap='flat'), pipe([(0, .35, -.10), (-.012, .405, -.13), (-.03, .435, -.15)], .0065, 4, 4, cap='flat')], 'yarn', Chain(['yarn', 'yarn1'], (0, .45, -.13)), wobble=1., line=.7)
f.add('pull', plate([(-.011, 0), (.011, 0), (.015, -.045), (.009, -.058), (-.009, -.058), (-.015, -.045)], .008, .002, at=(-.084, .264, .10), deg=(0, 90, 0)), 'brass', 'pull', line=.7)

# ---- colors
f.coat('wool', '#f6e6c2', shade='#c08a78', grime=.35, scuff=0); f.coat('heel', '#ffb21a', shade='#c2571a', scuff=.5); f.coat('toe', '#ffb21a', shade='#c2571a'); f.coat('cuff', '#ffb21a', shade='#c2571a', grime=.25, crease=0); f.coat('mouth', '#4a0c2a', shade='#1c0614', dots=.6, light=0); f.coat('brass', '#ffd75a', shade='#a8641c', shine=.8); f.coat('button', '#fffbee', shade='#9a90b8', shine=.35, light=0, scuff=0); f.coat('button2', '#35dcc4', shade='#0e7a80', shine=.35, light=0, scuff=0); f.coat('tongue', '#ff5f8f', shade='#b01a55', shine=.4); f.coat('yarn', '#ff3f8e'); f.coat('lid', '#ffb21a', shade='#c2571a')


@f.under
def pattern(t):
    s, d, a = t.along([(0, 0, -.05), (0, .09, -.055), (0, .165, -.06), (0, .26, -.055), (0, .315, .02), (0, .32, .10), (0, .32, .25)]); w = t.at('wool')
    if f.variant == '': t.fill(w * t.bands(s + .01, .070, .5, .004, 1), '#ff3f8e')
    if f.variant == 'b':                                                                                                     # dots in rows
        r = np.floor(s / .042); u, v = np.mod(a / TAU * 8 + r * .5, 1) - .5, s / .042 - r - .5; t.fill(w * t.edge(np.hypot(u * .052, v * .042) - .0125), '#ffe9b8')
    if f.variant == 'c':                                                                                                     # argyle: diamonds and a thin cross line
        u, v = np.mod(a / TAU * 5, 1) - .5, np.mod(s / .11, 1) - .5; q = np.abs(u) + np.abs(v) - .40; t.fill(w * t.edge(q * .07), '#ff3f8e'); t.fill(w * t.line((np.abs(np.abs(u) - np.abs(v))) * .06, .0022), '#ffd21f')
    for y0, y1 in ((.283, .334), (.258, .226)): t.fill(t.at('wool', 'toe') * t.line(t.P[:, 1] - np.interp(t.P[:, 2], [-.02, .23], [y0, y1]), .0115) * (t.P[:, 2] > -.02), '#2b2338' if f.variant != 'c' else '#ffd21f')      # the tape of the zipper


@f.over
def sewing(t):
    a = np.arctan2(t.P[:, 0], t.P[:, 2] + .05); t.fill(t.at('cuff') * t.line((np.mod(a / TAU * 20 + .25, 1) - .5) * TAU / 20 * .09, .0032 * ss(.0, .02, t.P[:, 1]) * ss(.092, .06, t.P[:, 1])), INK)      # ribs of the cuff
    t.stitch([(-.075, .33, -.085), (-.04, .372, -.085), (0, .385, -.08), (.04, .372, -.085), (.075, .33, -.085)], color='#fff3d6', w=.0026, on=('heel', 'wool'))
    for sx, r, c, n in EYES:
        def draw(cv):
            for u in (-15, 15):
                for v in (-15, 15): cv.put(cv.mask(ellipse((u, v), 9)))
            for a in (-1, 1): cv.brush([(-16, -16 * a), (16, 16 * a)], 5, '#ff3f8e' if sx < 0 else '#fff3d6', taper=(0, 0))
        t.decal(c, n, r * 2, draw, on=('button', 'button2'))


@f.skin('b')
def _(f): f.coat('wool', '#3b4a24', shade='#1c2413', scuff=0); f.coat('heel', '#ff5a1f'); f.coat('toe', '#ff5a1f'); f.coat('cuff', '#ff5a1f', crease=0); f.coat('lid', '#ff5a1f')


@f.skin('c')
def _(f): f.coat('wool', '#2a2333', shade='#120d1a', scuff=0); f.coat('heel', '#35dcc4'); f.coat('toe', '#35dcc4'); f.coat('cuff', '#35dcc4', crease=0); f.coat('lid', '#35dcc4'); f.coat('yarn', '#ffd21f')


# ---- moves
f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: p.squash('b0', 1 + .05 * wave(u, 1)).rot('b1', 4 * wave(u, 1, .1), 0, 5 * wave(u, 1, .25)).rot('head', -5 * wave(u, 1, .3), 0, -6 * wave(u, 1, .2)).rot('jaw', -14 + 8 * wave(u, 2, .1)).rot('lidL', 60 * bump(u, .60, .72)).rot('lidR', 60 * bump(u, .63, .75)), follow=[(['yarn', 'yarn1', 'pull'], 2.5, .2), (['tongue', 'tongue1'], 3, .3)])


def hop(p, t, u):
    """Inchworm: stretch forward, land the head low, pull the cuff after."""
    k = key(u, (0, 0), (.22, -1, 'ease'), (.50, 1, 'out'), (.78, .3), (1, 0)); y = .16 * bump(u, .25, .72); p.move('root', y=y, z=hopz(u, .6, .72, .27)); p.squash('b0', 1 - .30 * bump(u, 0, .32) + .25 * bump(u, .25, .6) - .28 * bump(u, .68, .95)); p.rot('b0', 14 * k); p.rot('b1', 20 * k); p.rot('b2', 14 * k); p.rot('head', -44 * k - 10 * bump(u, .7, 1)); p.rot('jaw', -16 + 26 * bump(u, .25, .7))


f.clip('move', .5, loop=True, fn=hop, events=dict(step=.1, land=.36), follow=[(['yarn', 'yarn1', 'pull'], 3, .2), (['tongue', 'tongue1'], 3.5, .3)])
f.clip('spawn', .9, keys={0: 'root y-.02 q.25; head rx40; jaw rx-20', .2: ('root y.35 q1.35; b1 rx-10; head rx-30; jaw rx30', 'out'), .45: ('root y0 q.6; head rx25', 'in'), .65: ('root q1.12; head rx-8', 'ease'), .9: ('jaw rx-14', 'ease')}, events=dict(land=.45))
f.clip('hurt', .25, keys={0: 'jaw rx-14', .08: ('b0 rx-25; b1 rx-20 rz12; head rx-25 rz20; jaw rx25', 'out'), .25: 'jaw rx-14'})
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: p.rot('b1', 14 * wave(u, 1), 0, 14 * wave(u, 1, .25)).rot('b2', 10 * wave(u, 1), 0, 10 * wave(u, 1, .25)).rot('head', 20 + 10 * wave(u, 1, .1), 0, 18 * wave(u, 1, .35)).rot('jaw', 12 + 5 * wave(u, 2)).rot('lidL', 34).rot('lidR', -14), follow=[(['yarn', 'yarn1'], 2, .2), (['tongue', 'tongue1'], 2, .2)])
f.clip('taunt', 1.1, keys={0: 'jaw rx-14', .2: 'root q.8; head rx20 rz20; jaw rx-20', .4: ('root q1.15 y.03; head rx-28 rz-15; jaw rx25', 'back'), .6: ('root q.85; head rx10 rz18; jaw rx-16', 'ease'), .8: ('root q1.12 y.03; head rx-25 rz-15; jaw rx25', 'back'), 1.1: 'jaw rx-14'}, follow=[(['tongue', 'tongue1'], 3, .2)])
f.clip('die', 1., keys={0: 'jaw rx-14', .15: ('root y.18 q1.3; head rx-40; jaw rx30', 'out'), .5: ('root y.0 q.7; b1 rx30 rz20; b2 rx40; head rx40 rz30', 'in'), .75: ('root q.35; b0 rx10; b1 rx55 rz20; b2 rx40; head rx20 rz40; jaw rx-10', 'bounce'), 1.: 'root q.32; b0 rx10; b1 rx55 rz20; b2 rx40; head rx20 rz40; jaw rx-10'}, events=dict(land=.5))
RISE = 'root q1.42 z-.05; b0 rx-6; b1 rx-10; b2 rx-8; head rx-22; jaw rx52; lid* rx-22'
f.clip('tell_leap', .65, keys={0: 'jaw rx-14', .18: ('root q.55; b1 rx10; head rx14; jaw rx-14; lid* rx20', 'out'), .42: (RISE, 'back'), .65: RISE}, fn=lambda p, t, u: p.rot('head', 0, 0, 7 * np.sin(t * 62) * ramp(u, .55, .75)), follow=[(['tongue', 'tongue1'], 4, .15), (['yarn', 'yarn1', 'pull'], 4, .2)])
f.clip('do_leap', .8, keys={0: RISE, .12: ('root q1.35 y.22; b0 rx35; b1 rx25; b2 rx15; head rx-45; jaw rx42; lid* rx-20', 'out'), .30: 'root q1.25 y.30; b0 rx50; b1 rx20; b2 rx10; head rx-55; jaw rx46', .5: ('root q.6; b0 rx10; b1 rx10; head rx10; jaw rx-14', 'in'), .8: ('jaw rx-14', 'back')}, events=dict(step=.02, strike=.28, land=.5), follow=[(['tongue', 'tongue1'], 3, .2)])
f.clip('sleep', 2., loop=True, fn=lambda p, t, u: p.add('b0 q.8; b1 rx52 q.9; b2 rx46; head rx-88 rz10; jaw rx-14; lid* rx62').rot('head', 5 * wave(u, 1)).squash('b1', 1 + .09 * wave(u, 1, .1)))

f.hit('head', 'sphere', .15, (0, .05, .10)); f.hit('b1', 'sphere', .14, (0, 0, 0)); f.point('mouth', 'jaw', (0, .28, .20), model=True)

if __name__ == '__main__': f.main()
