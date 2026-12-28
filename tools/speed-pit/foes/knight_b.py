"""THE GLAD: the second knight of the round table. A round helmet that is one wide laugh, a round belly, and a hammer that goes squeak. He laughs so hard that it throws you over. Glowing crest = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8k import *                                                                                                                # noqa: F401,F403

HC = V3(0, 1.655, .01); R = .222
f = knight('knight_b', 'THE GLAD', 'Laughs at everything. Including the ending.', '#ff9a2a', W=1.22, belly=.075, arms=1.05, legsz=1.08, crest=(0, HC[1] + .20, -.02), jaw_at=(0, 1.62, -.10), bones=[('hammer', 'handR', (.44, .9, .2)), ('puff', 'hammer', (.44, 1.6, .2))])
f.headr, f.headc = .26, (0, .25, .02); GR = f.HOLE * (-1, 1, 1); f.sk.head[f.sk.i('hammer')] = GR; f.sk.head[f.sk.i('puff')] = GR + (0, .72, 0)
f.more = [('puff', 'sphere', .24, (0, 0, 0), 'soft'), ('handR', 'sphere', .16), ('handL', 'sphere', .16)]
c = f.sk.pos('crest'); f.crestmid = V3(0, .11, -.02); M = lambda m: m.at((0, 0, 0), (-10, 0, -9)).at(tuple(c + (0, -.035, 0)))        # noqa: E731
f.add('hat', M(turned([(0, 0), (.112, 0), (.116, .014), (.030, .262), (0, .27)], 12)), 'rune', 'crest', line=.9, contact=.3, dens=1.2); f.add('pom', M(globe((0, .285, 0), (.048, .048, .048), 9, 7)), 'glove', 'crest', line=.7, contact=.3)
# the helmet opens where he laughs: the lower third is the jaw
CUT = 1.600; prof = [(R * np.cos(a), R * np.sin(a) * 1.02) for a in np.radians([-90, -66, -45, -28, -14.5])]; up = [(R * np.cos(a), R * np.sin(a) * 1.02) for a in np.radians([-14, 6, 26, 46, 66, 90])]
f.add('helm', turned([(0, up[0][1]), (up[0][0] * .86, up[0][1])] + up[:-1] + [(0, up[-1][1])], 20, at=tuple(HC), zones=['maw', 'plate'] + ['face'] * 5), 'face', 'head', line=1., contact=.3, dens=1.3)
f.add('chin', turned([(0, prof[0][1])] + prof[1:] + [(prof[-1][0] * .86, prof[-1][1]), (0, prof[-1][1])], 20, at=tuple(HC), zones=['face'] * 4 + ['plate', 'maw']), 'face', 'jaw', line=1., contact=.3, dens=1.2); f.add('tongue', globe((0, 1.600, .100), (.075, .022, .085), 9, 6), 'tongue', 'jaw', line=.6, contact=.2)
f.add('gullet', turned([(0, -.045), (.190, -.045), (.190, .040), (0, .040)], 14, at=(0, CUT, .008)), 'maw', 'head', line=.3, contact=0); f.add('bars', same([rounded((.014, .062, .014), .004, at=(np.sin(np.radians(a)) * (R + .004), 1.598, .01 + np.cos(np.radians(a)) * (R + .004)), deg=(0, a, 0)) for a in (-52, -31, -10, 10, 31, 52)]), 'plate', 'head', line=.4, contact=.1); f.add('ears', same([turned([(0, -.02), (.052, -.02), (.045, .03), (0, .034)], 10, at=(s * .222, 1.67, .0), deg=(0, 0, -90 * s)) for s in (-1, 1)]), 'plate', 'head', line=.7, contact=.4)
f.add('neck', turned([(.10, 1.36), (.115, 1.38), (.105, 1.45), (0, 1.455)], 12), 'mail', 'chest', line=.7, contact=.4)
# ---- the hammer: a bellows between two pink cushions
X, Y, Z = GR; f.add('handle', pipe([(X, Y - .24, Z), (X, Y + .62, Z)], [.028, .026], 7, 3).zoned('strap'), 'strap', 'hammer', line=.8, contact=.4); f.add('knob', globe((X, Y - .26, Z), (.045, .045, .045), 8, 6), 'plate', 'hammer', line=.7, contact=.3)
f.add('mallet', turned([(0, -.255), (.120, -.250), (.150, -.215), (.140, -.135), (.105, -.120), (.128, -.090), (.105, -.060), (.128, -.030), (.105, 0), (.128, .030), (.105, .060), (.128, .090), (.105, .120), (.140, .135), (.150, .215), (.120, .250), (0, .255)], 14, at=(X, Y + .72, Z), deg=(90, 0, 0), zones=['toy'] * 4 + ['toy2'] * 8 + ['toy'] * 4), 'toy', 'puff', line=1., contact=.3)
f.add('badge', plate([(.085 * np.cos(a), .085 * np.sin(a)) for a in np.arange(16) / 16 * TAU], .022, .008, at=(0, 1.145, .300), deg=(-3, 0, 0)), 'plate', 'chest', line=.8, contact=.4, dens=1.3)

paint(f, ('#ff8a1f', '#c01a5a', '#ffe8a0'), ('#b8f03a', '#1f8a6a', '#ffffd0'), ('#4a34d8', '#1c0f7a', '#b8a8ff'), ('#ff4fb0', '#9a1290', '#ffd0ec'), ('#fff0d8', '#d87a9a', '#ffffff')); f.coat('face', '#ff8a1f', shade='#c01a5a', hi='#ffe8a0', dots=.8, shine=.03, **N0); f.coat('toy', '#ff4fb0', shade='#9a1290', hi='#ffe0f4', shine=.4, **N0); f.coat('toy2', '#3ad8f0', shade='#2a4ad8', hi='#e8ffff', shine=.3, **N0); f.coat('tongue', '#ff5a7a', shade='#b01a5a', shine=.3, **N0)


def laugh(cv):
    for s in (-1, 1): cv.brush([(s * 26 + 13 * np.cos(a), 10 + 15 * np.sin(a)) for a in np.linspace(np.pi * .02, np.pi * .98, 9)], 7.5, '#24105a')


def grin(cv): cv.brush([(28 * np.cos(a), 22 * np.sin(a) + 4) for a in np.linspace(np.pi * 1.08, np.pi * 1.92, 9)], 8, '#24105a'); [cv.brush([(s * 13 + 7 * np.cos(a), 14 + 9 * np.sin(a)) for a in np.linspace(.1, np.pi - .1, 6)], 6, '#24105a') for s in (-1, 1)]


@f.under
def pattern(t):
    P = t.P; rings(t, 'mail', '#24189a'); T = t.at('torso') * t.at('steel'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(T * (np.mod(np.floor(a / TAU * 14 + .5), 2) == 0), '#ffc04a'); h = t.at('helm') * t.at('face'); t.fill(h * t.edge(np.abs(np.hypot(P[:, 0], P[:, 1] - 1.93) - .0) - .10), '#ffc04a')


@f.over
def ink(t): t.decal((0, 1.70, .232), (0, .10, 1), .40, laugh, on='helm', depth=.16, bend=0); t.decal((0, 1.145, .315), (0, 0, 1), .15, grin, on='badge', depth=.05)


def carry(p, u, k): arm2(p, 'L', -2 + 24 * k, 16, 30, 20); arm2(p, 'R', -8 - 10 * k, 14, 34); p.face('hammer', x=-10 + 4 * k, z=-24); return p


def glad(p, t, u, n):
    w = {'idle': 9 + 8 * wave(u, 4) * (u > .45), 'sit': 12 + 9 * wave(u, 6), 'move': 7 + 5 * wave(u, 2), 'stun': 26, 'hurt': 28 * hit(u), 'flung': 34, 'stagger': 24, 'spawn': 26 * bump(t, .4, 1.), 'die': 26 * bump(t, 0, .9), 'jump': 24 * bump(t, .1, .8)}.get(n, 0); p.rot('jaw', w)
    if n in ('stagger', 'flung', 'jump'): p.face('hammer', x=-30, z=-50 - (30 * np.sin(TAU * u) if n != 'jump' else 0))
    if n == 'die': p.face('hammer', x=-10 + 84 * ramp(t, .3, .7), z=-24 - 40 * ramp(t, .3, .7))
    if n == 'stun': p.face('hammer', x=30, z=-60)


add = common(f, carry, glad)


def ha(p, t, k, hz=5.5): w = np.sin(t * TAU * hz); stand(p, -.03 * k + .012 * w * k, 0, .05 + .03 * k); p.squash('chest', 1 + .05 * w * k); p.rot('chest', (-16 + 5 * w) * k); p.rot('head', (-20 + 6 * w) * k, 0, 6 * np.sin(t * 9) * k); p.rot('jaw', (30 + 10 * w) * k); return w


add('taunt', 1.4, lambda p, t, u: (lambda k: (lambda w: (carry(p, 0, 1 - k), arm2(p, 'L', -44 * k, 2 - 10 * k, 52 * k, 60 * k), p.move('handL', y=.02 * w * k)))(ha(p, t, k)))(key(t, (0, 0), (.2, 1, 'back'), (1.1, 1), (1.4, 0))))


def tell(p, t, u):                                                                                                                # breathes in: the belly grows, the head goes back
    k = key(t, (0, 0), (.42, 1, 'back'), (.8, 1)); s = tremble(t, .4, .5, .8); stand(p, .02 * k, 0, .05 + .05 * k); p.size('chest', 1 + .24 * k + .01 * s, 1 + .10 * k, 1 + .30 * k + .01 * s); p.size('head', 1 / (1 + .16 * k)); p.rot('chest', -16 * k); p.rot('head', -20 * k + 2 * s); p.rot('jaw', 10 * bump(t, .05, .45)); carry(p, 0, 0); arm2(p, 'L', 20 * k, 50 * k, 20 * k); arm2(p, 'R', 20 * k, 50 * k, 10 * k); p.face('hammer', x=-10 - 30 * k, z=-24 - 40 * k); return p


add('tell_trick', .8, tell)


def do(p, t, u):
    k = 1 - ramp(t, .04, .2); g = key(t, (0, 0), (.10, 0), (.22, 1, 'out'), (.8, 1), (1., 0)); w = np.sin(t * TAU * 6); stand(p, .02 * k - .06 * g + .015 * w * g, 0, .05 + .05 * max(k, g)); p.size('chest', 1 + .24 * k, 1 + .10 * k, 1 + .30 * k); p.size('head', 1 / (1 + .16 * k)); p.rot('chest', -16 * k + (18 + 7 * w) * g); p.rot('head', -20 * k + (-16 + 7 * w) * g); p.rot('jaw', (36 + 9 * w) * g); carry(p, 0, 0); arm2(p, 'L', 20 * k - 50 * g, 50 * k + 10 * g, 20 * k + 34 * g, 50 * g); arm2(p, 'R', 20 * k - 30 * g, 50 * k + 30 * g, 10 * k + 30 * g); p.face('hammer', x=-10 - 30 * k, z=-24 - 40 * k + 14 * w * g)


add('do_trick', 1.0, do, events=[(.20, 'fire'), (.20, 'shock')])
f.point('mouth', 'jaw', (0, 1.60, .24), model=True); f.point('trick', 'jaw', (0, 1.60, .24), model=True)
if __name__ == '__main__': f.main()
