"""THE TINY: the third knight of the round table. The armor was a present, he will grow into it. Two big eyes look out of the collar, and when he wants to say something the whole suit falls on you. Glowing crest = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8k import *                                                                                                                # noqa: F401,F403

HY = 1.590
f = knight('knight_c', 'THE TINY', 'Room to grow.', '#b06aff', W=1.62, belly=.05, arms=1.34, legsz=1.32, speed=1.4, crest=(0, HY + .188, -.05), head_at=(0, 1.40, .02), jaw_at=(0, HY - .035, .05), thin=.72, hand=300, bones=[('hatlid', 'head', (0, HY + .085, -.09)), ('gorget', 'chest', (0, 1.36, 0))])
f.headr, f.headc = .20, (0, .19, .02); f.crestmid = plume(f, ((0, -.02, 0), (0, .10, -.02), (-.02, .20, -.07), (-.05, .24, -.18)), (.030, .052, .060, .012), 6)
f.add('collar', turned([(.150, 1.345), (.235, 1.340), (.262, 1.400), (.268, 1.470), (.240, 1.478), (.218, 1.400), (.170, 1.372), (0, 1.372)], 18, zones=['plate'] * 4 + ['in', 'in', 'in']).at(scale=(1, 1, .92)), 'plate', 'gorget', line=1., contact=.3)
S = Sculpt(res=.0074, zone='skin', bone='head'); S.add(ell((0, HY, .015), (.118, .105, .108))).add(cone((0, 1.47, .0), (0, 1.36, .0), .062, .085), .02, 'cloth').pair(ell((-.075, HY - .035, .070), (.040, .034, .036)), .02).pair(ell((-.122, HY - .005, .0), (.024, .036, .024)), .01).cut(ell((0, HY - .052, .115), (.032, .013, .04), (0, 0, 0)), .004, 'maw')
f.sculpt('head', S, tris=820, weights=Soft(.025), dens=1.6); f.eye('eyeL', (-.050, HY + .022, .078), .050, 'head', deg=(0, -8, 0), iris='#2ad08a', pupil=.50, irisr=.68, white='#ffffff', lid='#ffb48a', lidopen=60, lidtilt=0, low='#ffb48a', lowopen=56, glow=.95, dens=1.7, n=10); [setattr(f.get('eyeL'), k, v) for k, v in (('contact', 0), ('line', .4))]
f.add('nose', globe((0, HY - .008, .128), (.024, .020, .022), 8, 6), 'nose', 'head', line=.4, contact=.15); f.add('hat', turned([(.128, .0), (.140, -.004), (.140, .020), (.128, .024), (.120, .075), (.080, .115), (0, .128)], 14, at=(0, HY + .076, -.012), deg=(-9, 0, 0), zones=['plate', 'plate', 'plate', 'steel', 'steel', 'steel']), 'steel', 'hatlid', line=.9, contact=.4); f.add('hatgrip', ring((0, HY + .208, -.034), .026, .010, 8, 4, (90, 0, 0)), 'plate', 'hatlid', line=.6, contact=.3)
f.add('ribbon', merge(*[pipe([(0, 1.215, .350), (s * .060, 1.262, .362), (s * .120, 1.250, .350), (s * .112, 1.200, .345), (s * .050, 1.196, .356), (0, 1.215, .350)], [.012, .024, .028, .026, .020, .012], 5, 10, flat=.45, up=(0, 0, 1)) for s in (-1, 1)], *[pipe([(0, 1.21, .350), (s * .040, 1.15, .362), (s * .062, 1.09, .368)], [.012, .020, .024], 4, 4, flat=.4, up=(0, 0, 1), cap='flat') for s in (-1, 1)], globe((0, 1.215, .362), (.030, .028, .022), 7, 5)), 'plate', 'chest', line=.8, contact=.4)
f.add('price', merge(plate([(-.045, -.075), (.045, -.075), (.045, .045), (0, .085), (-.045, .045)], .008, .002, at=(.200, 1.00, .315), deg=(-6, 14, -14)), pipe([(.170, 1.08, .310), (.165, 1.14, .312), (.18, 1.20, .30)], .004, 4, 3, cap='flat')), 'tag', 'chest', line=.6, contact=.3)

paint(f, ('#9a4af8', '#3a1296', '#e4c8ff'), ('#ffa43a', '#c03a3a', '#fff0b0'), ('#2ab8c8', '#1a4a9a', '#b8ffff'), ('#3ae0c0', '#1a6ab0', '#e0fff0'), ('#ffa43a', '#c03a3a', '#fff0b0')); f.coat('skin', '#ffb48a', shade='#e0507a', hi='#fff0d0', dots=.7, glow=.05, **N0); f.coat('nose', '#ff7a7a', shade='#c0306a', shine=.2, **N0); f.coat('cloth', '#3ae0c0', shade='#1a6ab0', **N0); f.coat('in', '#3a1a78', shade='#1a0a48', light=0, **N0); f.coat('tag', '#fff6e0', shade='#d8a0a0', **N0); f.coat('maw', '#8a1048', shade='#50062a', light=0, line=.6, **N0)


@f.under
def pattern(t):
    P = t.P; rings(t, 'mail', '#1a5a9a'); T = t.at('torso') * t.at('steel'); t.fill(T * t.bands(P[:, 1] + .10 * np.abs(P[:, 0]), .115, .42), '#7a2ae0'); s = t.at('skin'); t.fill(s * t.edge(np.hypot(np.abs(P[:, 0]) - .070, P[:, 1] - HY + .040) - .022) * (P[:, 2] > .02) * .8, '#ff6a80')


@f.over
def ink(t):
    P = t.P; T = t.at('torso') * t.at('steel'); t.fill(T * t.line(np.mod(P[:, 1] + .10 * np.abs(P[:, 0]), .115) - .002, .0040), '#1c0a58'); [t.stroke([(.185, 1.00 - .03 * k, .33), (.215, 1.005 - .03 * k, .33)], .004, '#c04a6a', on='price') for k in (0, 1)]


def carry(p, u, k): arm2(p, 'L', 6 + 30 * k, 10, 4); arm2(p, 'R', 6 - 30 * k, 10, 4); return p


def peek(p, k): p.move('head', y=-.17 * k); return p                                                                                # 1 = nothing but a hat in the collar


def tiny(p, t, u, n):                                                                                                             # he is his own passenger: always a beat later than the suit
    b = {'idle': .16 + .10 * wave(u, 1, .3), 'sit': .05 * wave(u, 2), 'move': .22 + .16 * wave(u, 2, -.12), 'hurt': hit(u), 'stun': .35 + .2 * wave(u, 1), 'stagger': .4 + .4 * wave(u, 2), 'flung': -.25, 'spawn': 1 - ramp(t, .55, .9), 'jump': .9 * bump(t, .55, .95) - .4 * bump(t, .2, .6), 'die': -.2 * bump(t, .1, .5)}.get(n, 0); peek(p, b)
    if n == 'idle': blink(p, u, .30, .36); blink(p, u, .40, .46)
    if n in ('flung', 'stagger', 'hurt', 'die'): p.rot('jaw', 24)
    if n == 'stun': spin_eyes(p, u, 24, 2); p.rot('hatlid', 0, 0, 16 * wave(u, 1))


add = common(f, carry, tiny, walk=1.05, lift=.09)
add('taunt', 1.4, lambda p, t, u: (lambda k, w: (stand(p), p.move('head', y=.10 * k, x=.03 * w), p.rot('head', 0, 22 * w, 10 * w), p.rot('hatlid', -34 * k), p.rot('jaw', 14 * k + 8 * w), carry(p, 0, 0), arm2(p, 'R', -10 * k, 10 + 100 * k, 0, 0, (30 + 24 * w) * k), p.rot('handR', 0, 0, 30 * w)))(key(t, (0, 0), (.22, 1, 'back'), (1.1, 1), (1.4, 0)), np.sin(t * 15) * bump(t, .1, 1.3)))


def lean(p, a, k): p.rot('root', a); arm2(p, 'L', -70 * k, 34 * k, 0); arm2(p, 'R', -70 * k, 34 * k, 0); return p


def tell(p, t, u): k = key(t, (0, 0), (.40, 1, 'back'), (.8, 1)); s = tremble(t, .4, .5, .8); stand(p, 0, 0, .06); carry(p, 0, 0); lean(p, -13 * k + 1.2 * s, 1.4 * k); peek(p, key(t, (0, 0), (.14, -.55), (.30, -.55), (.44, 1.05), (.8, 1.05))); p.rot('jaw', 16 * bump(t, .05, .4))


add('tell_trick', .8, tell, floor=None)


def do(p, t, u):                                                                                                                  # timber. Then the eyes come out of the collar, first left, then right
    a = key(t, (0, -13), (.10, 4), (.30, 88, 'in'), (.36, 84), (.40, 88), (.78, 88), (1.0, 0)); k = ramp(t, .16, .30) * (1 - ramp(t, .80, 1.)); d = ramp(t, .12, .30) * (1 - ramp(t, .80, 1.)); stand(p, 0, 0, .06); carry(p, 0, 0); p.rot('root', a); p.move('root', y=.31 * d, z=.10 * d); z = 1.4 * (1 - ramp(t, 0, .12)); arm2(p, 'L', -70 * z - 90 * k, 34 * z + 60 * k, 0); arm2(p, 'R', -70 * z - 90 * k, 34 * z + 60 * k, 0)
    peek(p, key(t, (0, 1.05), (.34, 1.05), (.46, -.55, 'back'), (.76, -.45), (.9, .6), (1.0, 0))); p.rot('head', -62 * bump(t, .36, .92), 30 * np.sin((t - .46) / .32 * TAU) * bump(t, .42, .84), 0); p.rot('hatlid', -20 * bump(t, .38, .8))


add('do_trick', 1.0, do, events=dict(strike=.30), floor=None)
f.point('mouth', 'jaw', (0, HY - .05, .13), model=True); f.point('trick', 'chest', (0, 1.2, .36), model=True)
if __name__ == '__main__': f.main()
