"""THE GOOD: the first knight of the round table. A jaw like a drawbridge, teeth that ring, and a halo made of neon tube on a wire. He throws the halo; it comes back. Glowing crest = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8k import *                                                                                                                # noqa: F401,F403

HL = V3(0, 2.045, -.01)
f = knight('knight_a', 'THE GOOD', 'His halo is battery powered.', '#4ab8ff', W=1.04, belly=.0, crest=(0, 1.855, -.10), bones=[('halo', 'head', tuple(HL)), ('glint', 'head', (.045, 1.565, .20)), ('browL', 'head', (-.06, 1.725, .15)), ('browR', 'head', (.06, 1.725, .15))])
f.crestmid = plume(f, ((0, -.03, 0), (0, .07, -.06), (0, .06, -.20), (0, -.10, -.32)), (.045, .070, .070, .012))
S = Sculpt(res=.0092, zone='skin', bone='head'); S.add(ell((0, 1.650, .02), (.140, .150, .135))).add(rounded_ := box((0, 1.520, .075), (.088, .045, .062), .035), .045, 'skin', 'jaw').add(ell((0, 1.478, .118), (.050, .034, .036)), .025, 'skin', 'jaw').add(cone((0, 1.68, .130), (0, 1.628, .185), .026, .030), .02).add(cone((0, 1.46, .0), (0, 1.36, .0), .085, .095), .02, 'mail', 'head').cut(ell((0, 1.565, .165), (.080, .030, .060), (0, 0, 0)), .006, 'maw')
f.sculpt('head', S, tris=1000, weights=Soft(.03), dens=1.3)
f.eye('eyeL', (-.056, 1.680, .112), .048, 'head', deg=(0, -8, 0), iris='#2a8aff', pupil=.40, irisr=.60, white='#ffffff', lid='#f09a6a', lidopen=36, lidtilt=-4, low='#f09a6a', lowopen=44, glow=.95, dens=1.5, n=10); clean = [setattr(f.get('eyeL'), k, v) for k, v in (('contact', 0), ('line', .4))]
f.add('teeth', merge(*[rounded((.029, .044, .014), .005, at=(x, 1.567, .182 - 2.2 * x * x), deg=(0, x * 330, 0)) for x in (-.060, -.030, 0, .030, .060)]), 'tooth', 'head', line=.25, contact=0, dens=1.6)
f.add('browL', pipe([(-.112, 1.722, .118), (-.066, 1.746, .150), (-.018, 1.722, .160)], [.008, .017, .012], 5, 6), 'gold', 'browL', line=.7, contact=.3); f.mirror('browL')
f.add('glint', plate(star((0, 0), .010, .062, 4, jitter=0), .012, .004, at=(.045, 1.565, .215)), 'light', 'glint', line=.3, contact=0)
f.add('helm', turned([(.150, 1.50), (.176, 1.49), (.184, 1.62), (.180, 1.72), (.160, 1.80), (.105, 1.862), (0, 1.885)], 16, zones=['steel'] * 6).warp(lambda P: P + np.stack([0 * P[:, 0], ss(.05, .16, P[:, 2]) * np.maximum(0, 1.755 - P[:, 1]) * ss(.15, .08, np.abs(P[:, 0])), -.03 * (P[:, 2] < 0) * (P[:, 1] < 1.6)], 1)), 'steel', 'head', line=1., contact=.4)
f.add('brim', pipe([(-.172, 1.60, .055), (-.150, 1.745, .110), (0, 1.782, .185), (.150, 1.745, .110), (.172, 1.60, .055)], .017, 5, 11), 'gold', 'head', line=.8, contact=.4)
f.add('wingL', merge(*[solid(horn((-.176, 1.70 - .02 * k, -.01), (-.30 - .02 * k, 1.94 - .10 * k, -.13), .046 - .004 * k, bend=(-.05, .0, 0), n=5, rows=4, flat=.4)) for k in range(3)]), 'plate', 'head', line=.8, contact=.4); f.mirror('wingL')
f.add('halo', ring(tuple(HL), .185, .026, 20, 6, (10, 0, 0)), 'neon', 'halo', line=.5, contact=0, dens=1.1); f.add('wire', pipe([(0, 1.76, -.185), (0, 1.92, -.235), (0, 2.02, -.205)], .010, 4, 5, cap='flat'), 'gold', 'head', line=.5, contact=.2)
f.add('sun', plate(star((0, 0), .052, .105, 12, jitter=0), .018, .006, at=(0, 1.165, .222), deg=(-4, 0, 0)), 'gold', 'chest', line=.8, contact=.4); f.add('cape', sheet(lambda u, v: np.stack([(u - .5) * (.40 + .30 * v), 1.335 - .80 * v + .02 * np.cos(u * 19) * v, -.232 - .14 * v + .035 * v * np.cos(u * 19)], 1), 9, 4, .012, zones=('strap', 'lining')), 'strap', lambda V: (lambda k: dict(chest=1 - k, hips=k))(.75 * ss(1.25, .70, V[:, 1])), line=.9, contact=.3, wobble=.35)

paint(f, ('#f2f6ff', '#6a8af0', '#ffffff'), ('#ffcf3a', '#c0501c', '#fff8c0'), ('#5a6ad8', '#26208a', '#c0d0ff'), ('#2a9aff', '#1a2fb0', '#c0f0ff'), ('#ffffff', '#7a90f0', '#ffffff')); f.coat('lining', '#ff5fa8', shade='#a01a8a', **N0)
f.coat('skin', '#ffb27a', shade='#d8486a', hi='#fff0c8', dots=.7, **N0); f.coat('maw', '#8a1048', shade='#50062a', light=0, line=.6, **N0); f.coat('tooth', '#ffffff', shade='#c8d8ff', hi='#ffffff', glow=1., ao=0, crease=0, line=.25, dots=0, light=0, **N0); f.coat('gold', '#ffc62a', shade='#c0481c', hi='#fff8c0', shine=.5, **N0); f.coat('light', '#ffffff', glow=1., ao=0, light=0, **N0); f.coat('neon', '#8affff', shade='#5ae0ff', hi='#ffffff', glow=1., ao=0, crease=0, dots=0, **N0)


@f.under
def pattern(t):
    P = t.P; rings(t, 'mail', '#2a2a9a'); T = t.at('torso') * t.at('steel'); t.fill(T * (P[:, 2] > 0) * t.edge(np.abs(P[:, 0]) - .055 - .5 * np.maximum(0, P[:, 1] - 1.16)), '#8ac8ff'); s = t.at('skin'); t.fill(s * t.edge(np.hypot(np.abs(P[:, 0]) - .090, P[:, 1] - 1.605) - .026) * (P[:, 2] > .04) * .7, '#ff6a7a'); t.fill(t.at('neon') * t.edge(.45 - np.abs(t.N[:, 1])) * 0, '#ffffff')


@f.over
def ink(t):
    P = t.P; T = t.at('torso') * t.at('steel'); t.fill(T * (P[:, 2] > 0) * t.line(np.abs(P[:, 0]) - .055 - .5 * np.maximum(0, P[:, 1] - 1.16), .0045), '#1a2070'); t.stroke([(-.012, 1.478, .150), (0, 1.462, .150), (.012, 1.478, .150)], .003, '#a0304a', on='head')


def carry(p, u, k): arm2(p, 'L', -4 + 22 * k, 10, 26, 34); p.rot('foreL', 0, 0, 0); arm2(p, 'R', -4 - 22 * k, 10, 26, 34); return p


def hero(p, t, u, n):                                                                                                             # a gleam runs over his teeth now and then
    g = bump(u, .30, .52) if n in ('idle', 'sit') else bump(t, .35, .8) if n == 'taunt' else 0; grow(p, 'glint', .01 + 1.2 * g); p.rot('glint', 0, 0, 200 * u)
    if n == 'idle': blink(p, u, .70, .76)
    if n in ('stagger', 'flung', 'hurt'): p.rot('jaw', 22); p.rot('browL', 0, 0, 20); p.rot('browR', 0, 0, -20)
    if n == 'stun': spin_eyes(p, u, 22, 2); p.move('halo', y=-.02); p.rot('halo', 22 * wave(u, 1), 0, 22 * wave(u, 1, .25))
    if n == 'die': h = ramp(t, .4, .9); p.move('halo', y=.55 * h, x=-.1 * h); p.rot('jaw', 14); p.rot('lidL', 80 * h); p.rot('lidR', 80 * h)


add = common(f, carry, hero, SW=[(['halo'], 3.0, .25, .5)])
add('taunt', 1.3, lambda p, t, u: (lambda k: (stand(p), p.rot('chest', -14 * k), p.squash('chest', 1 + .05 * k), p.rot('head', -10 * k, 24 * np.sin(t * 7) * k, 0), arm2(p, 'L', -20, 46 * k, 100 * k, 70 * k), arm2(p, 'R', -20, 46 * k, 100 * k, 70 * k), p.move('browL', y=.02 * k), p.move('browR', y=.02 * k)))(key(t, (0, 0), (.22, 1, 'back'), (1., 1), (1.3, 0))))


def ringed(p, k, a=0.):                                                                                                           # the halo comes off his head and turns round his finger
    h = p.where('handR', f.HOLE * (-1, 1, 1)); put(p, 'halo', lerp(p.where('halo'), h + V3(.10 * np.cos(np.radians(a)), .10, .10 * np.sin(np.radians(a))), k), (0, a * k, -14 * k)); return p


def tell(p, t, u, k, tr=0.): stand(p, -.05 * k, -.05 * k, .07, .05 + .10 * k); p.rot('hips', 0, 26 * k); p.rot('chest', -8 * k, 22 * k); p.rot('head', -4 * k, -44 * k, 0); arm2(p, 'L', -4 - 60 * k, 10, 26, 34 * (1 - k)); arm2(p, 'R', -4 - 10 * k, 10 + 96 * k + 3 * tr, 26 + 50 * k, 34 * (1 - k)); return p


add('tell_trick', .8, lambda p, t, u: (lambda k: (tell(p, t, u, k, tremble(t, .5, .55, .8)), ringed(p, ramp(t, .12, .34), 1080 * ramp(t, .15, .8)), p.move('browL', y=.01 * k), p.rot('browR', 0, 0, 14 * k)))(key(t, (0, 0), (.32, 1, 'back'), (.8, 1))))


def do(p, t, u):
    k = 1 - ramp(t, .0, .16); g = bump(t, .02, .5); c = ramp(t, .52, .74) * (1 - ramp(t, .86, 1.)); tell(p, t, u, k); p.rot('hips', 0, -30 * g); p.rot('chest', 10 * g, -34 * g); p.rot('head', 0, 34 * g, 0); arm2(p, 'R', -76 * g - 150 * c, 20 * g + 12 * c, -20 * g); p.rot('head', -26 * c)
    if t < .149: ringed(p, 1, 1080 + 200 * t / .15)
    elif t < .799: gone(p, 'halo')
    else: h = p.where('halo'); q = p.where('handR', f.HOLE * (-1, 1, 1)); put(p, 'halo', lerp(q + V3(-.10, .12, 0), h, ramp(t, .82, .96)), (0, 720 * (1 - ramp(t, .8, 1.)), 0))
    return p


add('do_trick', 1.0, do, events=[(.15, 'fire'), (.80, 'catch')])
f.point('mouth', 'jaw', (0, 1.56, .20), model=True); f.point('trick', 'halo', tuple(HL), model=True)
if __name__ == '__main__': f.main()
