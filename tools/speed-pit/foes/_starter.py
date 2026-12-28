"""STARTER: a small complete foe (a grumpy flower pot). Copy it, rename it, change everything. Not in the game."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('_starter', 'STARTER', 'One line for the card.', floor=1, size=1.2, radius=.40, height=1.2, tex=1024, accent='#ff4c99', stats=dict(hp=60, speed=1.2), stride=.6, aim='body')

# 1 bones: name, parent, place in the bind pose. Feet hang on root, so they can stay on the floor while the body moves
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .32, 0)); f.bone('jaw', 'body', (0, .62, .12)); f.bone('leaf', 'body', (0, .92, 0)); f.bone('leaf1', 'leaf', (0, 1.06, -.05))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('arm' + S_, 'body', (s * .33, .66, .02)); f.bone('fore' + S_, 'arm' + S_, (s * .50, .52, .05)); f.bone('hand' + S_, 'fore' + S_, (s * .52, .36, .14)); f.bone('foot' + S_, 'root', (s * .15, .08, .03))

# 2 soft shapes: a distance field; every shape has a paint zone and a bone
S = Sculpt(res=.011, zone='clay', bone='body')
S.add(cone((0, .36, 0), (0, .72, 0), .22, .31)).add(torus((0, .86, 0), .30, .055, sq=.8), .03, 'rim').cut(ell((0, .98, 0), (.27, .13, .27)), .02, 'soil')
S.add(ell((0, .52, .24), (.19, .055, .13)), .02, 'clay', 'jaw').cut(box((0, .60, .34), (.17, .028, .20), .02), .012, 'mouth')
f.sculpt('body', S, tris=1700, weights=Soft(.05))

# 3 hard pieces: closed meshes. A name ending in L can be mirrored; the mirror shares the paint
f.add('teeth', teeth([(-.15, .635, .23), (0, .640, .33), (.15, .635, .23)], 6, [.09, .06, .05, .06, .09], (0, -1, 0), .022), 'bone', 'body', line=.8)
f.add('armL', pipe([(-.27, .68, .01), (-.44, .62, .02), (-.52, .50, .06), (-.52, .38, .13)], [.045, .038, .036, .04], 7, 9), 'stalk', Chain(['armL', 'foreL', 'handL'], (-.52, .28, .18))); f.mirror('armL')
f.add('clawL', same([horn((-.52 + .03 * i, .37, .14), (-.52 + .07 * i, .20, .24), .026, (0, 0, .03), 5, 4) for i in (-1, 0, 1)]), 'bone', 'handL', line=.8); f.mirror('clawL')
f.add('shoeL', solid(rounded((.17, .13, .29), .045, at=(-.15, .066, .05))), 'shoe', 'footL'); f.add('legL', pipe([(-.13, .36, 0), (-.15, .22, .01), (-.15, .12, .0)], .05, 7, 5), 'stalk', lambda V: dict(body=ss(.14, .30, V[:, 1]), footL=1 - ss(.14, .30, V[:, 1]))); f.mirror('shoeL', 'legL')
f.add('leaves', merge(*[horn((0, .88, 0), (np.sin(a) * .20, 1.16 + .05 * (i % 2), np.cos(a) * .16 - .04), .055, (0, .05, 0), 5, 5, .35) for i, a in enumerate(np.arange(5) / 5 * TAU)]), 'leaf', Chain(['leaf', 'leaf1'], (0, 1.2, -.08)), wobble=.8, line=.8)
f.eye('eyeL', (-.115, .765, .255), .088, 'body', deg=(-6, -12, 0), iris='#ffd21f', pupil=.36, lid='#b8431f', lidtilt=-24, glow=.4)

# 4 colors: a Coat per zone; @f.under = patterns below the drawn shade, @f.over = drawings on top of it
f.coat('clay', '#dd5a2a', shade='#7a2320'); f.coat('rim', '#f07a34', shade='#8f2f1c'); f.coat('soil', '#3a2230', light=0); f.coat('mouth', '#3a0a1c', light=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.5); f.coat('stalk', '#7fae2e', shade='#2f5a1a'); f.coat('leaf', '#a8d63a', shade='#3f7a1e'); f.coat('shoe', '#2b2440', shine=.4)


@f.under
def pattern(t): t.fill(t.at('clay') * t.bands(t.P[:, 1] + .02 * np.sin(np.arctan2(t.P[:, 0], t.P[:, 2]) * 8), .16, .30, .004), '#ffc21f')


@f.over
def drawings(t):
    t.stitch([(.10, .50, .24), (.17, .44, .19), (.22, .36, .12)], cross=True, on='clay')
    t.decal((-.17, .42, .18), (-.7, -.1, .7), .15, lambda cv: cv.shape([(-30, -20), (-34, 18), (30, 24), (34, -18)], '#ff4c99', 3), on='clay')


# 5 moves: pose strings between keys, or fn(p, t, u) for everything that swings. do_X begins in the pose in which tell_X ends
SW = [(['leaf', 'leaf1'], 2.4, .2)]
f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: p.squash('body', 1 + .03 * wave(u)).rot('body', 0, 4 * wave(u, 1, .2), 2 * wave(u, 1, .3)).rot('jaw', 6 + 4 * wave(u, 1, .1)).rot('lidL', 60 * bump(u, .6, .7)).rot('lidR', 60 * bump(u, .6, .7)), follow=SW)


def walk(p, t, u):
    for b, ph in (('footL', 0.), ('footR', .5)): z, y, on = stride(u, .6, .12, .56, ph); p.move(b, z=z, y=y)
    p.move('body', y=.03 * abs(np.sin(TAU * (u - .28)))); p.rot('body', 5, -8 * wave(u), 7 * np.cos(TAU * (u - .28))); p.rot('armL', 24 * wave(u)); p.rot('armR', -24 * wave(u))


f.clip('move', .5, loop=True, fn=walk, events=[(.01, 'step'), (.26, 'step')], follow=SW)
f.clip('spawn', .9, keys={0: 'root y1.2 q1.2', .3: ('root q1.2', 'in'), .4: ('root q.6; jaw rx30', 'out'), .6: ('root q1.1', 'back'), .9: 'jaw rx6'}, events=dict(land=.3), follow=SW)
f.clip('hurt', .25, keys={0: 'jaw rx6', .08: ('body rx-16 q.88; jaw rx28; lid* rx50; arm* rz-30', 'out'), .25: 'jaw rx6'}, follow=SW)
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: p.add('jaw rx20; lidL rx40').rot('body', 9 * wave(u), 0, 9 * wave(u, 1, .25)).rot('eyeL', 26 * wave(u, 2), 26 * wave(u, 2, .25)).rot('eyeR', 26 * wave(u, 2, .5), 26 * wave(u, 2, .75)), follow=SW)
f.clip('taunt', 1., keys={0: 'jaw rx6', .25: ('body rx-10 q1.08; arm* rz-70; jaw rx30', 'back'), .7: 'body rx-10 q1.08; arm* rz-70; jaw rx30', 1.: 'jaw rx6'}, fn=lambda p, t, u: p.rot('body', 0, 0, 7 * np.sin(t * 30) * bump(u, .2, .8)), follow=SW)
f.clip('die', 1., keys={0: 'jaw rx6', .2: ('root y.15; body q1.1 rx-12; jaw rx30', 'out'), .55: ('body rx70 y-.12 z.10 q.9; lid* rx90', 'in'), .7: ('body rx80 y-.14 z.10; lid* rx90', 'out'), 1.: 'body rx84 y-.14 z.10; lid* rx90'}, events=dict(land=.55), follow=SW)
UP = 'body rx-18 q1.08; armL rx-150 rz-20; armR rx-150 rz20; jaw rx34; lid* rx-20'
f.clip('tell_bonk', .7, keys={0: 'jaw rx6', .4: (UP, 'back'), .7: UP}, fn=lambda p, t, u: p.rot('body', 0, 0, 3 * np.sin(t * 60) * ramp(u, .5, .7) * ramp(u, 1, .88)), follow=SW)
f.clip('do_bonk', .7, keys={0: UP, .12: ('body rx34 z.12; arm* rx-60; jaw rx10', 'snap'), .4: ('body rx30 z.12; arm* rx-55; jaw rx10', 'ease'), .7: 'jaw rx6'}, events=dict(strike=.12), follow=SW)

# 6 what can be hit (2 to 8 shapes), points for the game
f.hit('body', 'sphere', .42, (0, .30, .02)); f.hit('leaf', 'sphere', .22, (0, .12, 0), 'weak'); f.hit('handL', 'sphere', .22, (0, .04, 0)); f.hit('handR', 'sphere', .22, (0, .04, 0)); f.hit('root', 'box', (.60, .34, .50), (0, .16, .03))
f.point('mouth', 'jaw', (0, .60, .36), model=True)

if __name__ == '__main__': f.main()
