"""THE LATE: the fourth knight of the round table. Hollow, a little green light holds the plates together. His shield is an alarm clock, and his blow always comes later than you think. Glowing crest = hit it. Origin between the feet."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f8k import *                                                                                                                # noqa: F401,F403

f = knight('knight_d', 'THE LATE', 'Been dead for ages. Nobody told him in time.', '#6affb0', W=.98, belly=.0, limbs='ghost', thin=.52, speed=1.2, crest=(0, 1.845, -.05), jaw_at=(0, 1.55, .02), pauld=False, bones=[('clock', 'foreL', (-.44, 1.0, .20)), ('hour', 'clock', (-.44, 1.0, .20)), ('minute', 'clock', (-.44, 1.0, .20)), ('bells', 'clock', (-.44, 1.0, .20)), ('sword', 'handR', (.4, .9, .2)), ('wisp', 'head', (0, 1.66, .02))])
GR = f.HOLE * (-1, 1, 1); f.sk.head[f.sk.i('sword')] = GR; K = f.WR + V3(-.070, -.215, .075); [f.sk.head.__setitem__(f.sk.i(b), K) for b in ('clock', 'hour', 'minute', 'bells')]
f.more = [('clock', 'sphere', .34, (0, .08, 0), 'armor'), ('handR', 'sphere', .15), ('sword', 'box', (.12, 1.2, .34), (0, .40, 0), 'armor')]
f.crestmid = plume(f, ((0, -.02, .02), (0, .12, .0), (0, .16, -.14), (0, .02, -.30), (.02, -.12, -.33)), (.028, .062, .070, .050, .008))
# ---- head: a tall helmet with nobody in it
f.add('helm', turned([(.150, 1.47), (.166, 1.47), (.180, 1.60), (.178, 1.72), (.140, 1.815), (.060, 1.862), (0, 1.868)], 16, zones=['steel'] * 6).warp(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .035 * (P[:, 2] > .05) * ss(1.50, 1.62, P[:, 1]) * ss(1.86, 1.75, P[:, 1])], 1)), 'steel', 'head', line=1., contact=.4)
f.add('eyesock', merge(*[plate([(s * x, y) for x, y in ((.022, 1.630), (.050, 1.690), (.120, 1.712), (.132, 1.655), (.095, 1.612))][::s], .030, .006, at=(0, 0, .196), deg=(0, 0, 0)).warp(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], -1.7 * P[:, 0] ** 2], 1)) for s in (-1, 1)]), 'dark', 'head', line=.5, contact=.1)
f.add('eyes', same([globe((s * .072, 1.662, .206), (.024, .029, .014), 9, 6) for s in (-1, 1)]), 'light', 'wisp', line=.2, contact=0)
f.add('visor', turned([(.120, -.150), (.158, -.145), (.196, -.02), (.200, .015), (.186, .018), (.170, -.02)], 16, at=(0, 1.60, .010)).warp(lambda P: P + np.stack([0 * P[:, 0], 0 * P[:, 0], .060 * np.exp(-(P[:, 0] / .07) ** 2) * (P[:, 2] > 0) * ss(1.44, 1.56, P[:, 1])], 1)), 'plate', 'jaw', line=.9, contact=.3)
f.add('smoke', merge(solid(horn((0, 1.36, 0), (0, 1.62, .0), .085, n=7, rows=4, power=.5))), 'ghost', 'chest', line=.3, contact=0)
f.add('pauldL', merge(*[solid(horn(f.SH + V3(.045, -.02, 0), f.SH + V3(*q), .082, bend=(0, .035, 0), n=6, rows=4, flat=.55)) for q in ((-.19, .125, 0), (-.175, -.01, .02))]), 'plate', lambda V: dict(chest=.4 + 0 * V[:, 0], armL=.6 + 0 * V[:, 0]), line=.9, contact=.4); f.mirror('pauldL')
f.add('holes', merge(*[globe(q, r, 9, 6) for q, r in (((.105, 1.17, .172), (.036, .050, .022)), ((.045, 1.085, .200), (.022, .030, .016)), ((-.120, 1.235, .150), (.026, .022, .020)))]), 'light', 'chest', line=.5, contact=.5)
# ---- the alarm clock on his arm: twelve strokes, no figures
C = lambda m: m.at((0, 0, 0), (0, 0, 0)).at(tuple(K))                                                                              # noqa: E731
f.add('case', C(turned([(0, -.055), (.235, -.055), (.272, -.03), (.278, .035), (.245, .045), (.235, .015), (0, .015)], 22, deg=(90, 0, 0), zones=['plate', 'plate', 'plate', 'plate', 'plate', 'dial'])), 'plate', 'clock', line=.9, contact=0, dens=1.3)
f.add('hourh', C(plate([(-.013, -.03), (.013, -.03), (.020, .085), (0, .125), (-.020, .085)], .012, .003, at=(0, 0, .030))), 'dark', 'hour', line=.4, contact=.2); f.add('minuteh', C(plate([(-.009, -.04), (.009, -.04), (.012, .15), (0, .195), (-.012, .15)], .012, .003, at=(0, 0, .044))), 'dark', 'minute', line=.4, contact=.2); f.add('hub', C(globe((0, 0, .052), (.020, .020, .012), 7, 5)), 'gold', 'clock', line=.5, contact=.2)
f.add('bells', C(merge(*[cupola(.095, 0, 88, 10, 4, .012).at((0, 0, 0), (-90, 0, 0)).at((s * .135, .285, 0), (0, 0, -s * 30)) for s in (-1, 1)], *[pipe([(s * .10, .235, 0), (s * .135, .30, 0)], .014, 5, 2, cap='flat') for s in (-1, 1)], pipe([(0, .26, 0), (0, .36, 0)], .010, 5, 2, cap='flat'), globe((0, .375, 0), (.030, .030, .030), 7, 5))), 'gold', 'bells', line=.8, contact=.3)
# ---- a sword that has waited too long
X, Y, Z = GR; f.add('blade', plate([(-.040, .10), (.040, .10), (.046, .42), (.030, .47), (.045, .52), (.040, .84), (0, .98), (-.040, .84), (-.043, .66), (-.026, .62), (-.045, .57)], .026, .010, at=(X, Y, Z), deg=(0, 90, 0)), 'steel', 'sword', line=.8, contact=.2); f.add('hilt', merge(pipe([(X, Y - .15, Z), (X, Y + .10, Z)], .026, 7, 3).zoned('strap'), pipe([(X, Y + .115, Z - .16), (X, Y + .095, Z - .08), (X, Y + .095, Z + .08), (X, Y + .115, Z + .16)], [.018, .026, .026, .018], 6, 6).zoned('gold'), globe((X, Y - .17, Z), (.040, .040, .040), 8, 6).zoned('gold')), 'gold', 'sword', line=.8, contact=.3)

paint(f, ('#a8c8e8', '#4a4ab0', '#ffffff'), ('#6a7ae0', '#2a1a80', '#d0e0ff'), ('#3af0a0', '#1a9a9a', '#e0ffe8'), ('#c84ad8', '#5a1290', '#ffc0ff'), ('#6a7ae0', '#2a1a80', '#d0e0ff')); f.coat('ghost', '#5affa8', shade='#1ac8b0', hi='#f0fff0', glow=1., ao=0, crease=0, line=.5, dots=.3, **N0); f.coat('mail', '#5affa8', shade='#1ab8a8', hi='#f0fff0', glow=.9, ao=.1, crease=0, line=.6, **N0); f.coat('light', '#d8ffe0', shade='#7affb8', glow=1., ao=0, light=0, **N0)
f.coat('dark', '#1a1048', shade='#0c0628', light=0, **N0); f.coat('dial', '#fff6dc', shade='#e0b0a0', glow=.25, light=0, ao=0, crease=0, **N0); f.coat('gold', '#ffb02a', shade='#b03a2a', hi='#fff0b0', shine=.45, **N0)


@f.under
def pattern(t):
    P = t.P; s = t.at('steel'); t.fill(s * t.edge(t.noise(7, 3, 5) - .40) * .55, '#d87a4a'); t.fill(s * t.edge(t.noise(13, 2, 9) - .33) * .6, '#b04a5a'); d = P - K; r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 0], d[:, 1]) / TAU * 12; D = t.at('dial')
    t.fill(D * (np.abs(np.mod(a + .5, 1) - .5) * r * TAU / 12 < .0085) * (r > .165) * (r < .215), '#2a1a80'); t.fill(D * (np.abs(np.mod(a / 3 + .5, 1) - .5) * r * TAU / 4 < .014) * (r > .150) * (r < .215), '#2a1a80'); t.fill(D * t.edge(r - .06), '#ff9ad0')


@f.over
def ink(t):
    P = t.P; h = t.at('visor'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(h * (P[:, 2] > 0) * t.edge(np.maximum(np.abs(np.mod(a / .21 + .5, 1) - .5) * .21 * .19 - .009, np.abs(P[:, 1] - 1.527) - .034)) * (np.abs(a) < 1.0), '#14083a'); t.stroke([(-.03, 1.335, .13), (.00, 1.28, .17), (-.03, 1.24, .19), (.01, 1.19, .20)], .0045, '#1a0c50', on='torso')


def carry(p, u, k): arm2(p, 'L', -34 + 6 * k, 14, 52, 14); arm2(p, 'R', -6 - 12 * k, 12, 34); p.face('clock', y=-14, x=4); p.face('sword', x=16 + 5 * k, z=-20); return p


def ghosty(p, t, u, n):                                                                                                           # the plates hang in the air, each a little behind the other
    w = TAU * (u if n in ('idle', 'sit', 'stun', 'move', 'stagger', 'flung') else 0); p.move('head', y=.018 * np.sin(w * 2)); p.move('handR', y=.008 * np.sin(w * 2 + 1)); p.move('jaw', y=-.012 - .010 * np.sin(w * 2 + 2)); p.size('eyeL' if False else 'wisp', 1, 1 + .0 * w)
    m = {'idle': 360 * u, 'sit': 360 * u, 'move': 360 * u, 'stagger': 1080 * u, 'flung': -1080 * u, 'stun': -720 * u}.get(n, 0); p.rot('minute', 0, 0, -m)
    if n in ('idle', 'sit'): grow(p, 'wisp', 1 - .9 * bump(u, .52, .58)) if .52 < u < .58 else None
    if n in ('hurt', 'stagger', 'flung', 'stun'): r = np.sin(t * 90); p.rot('bells', 0, 0, 7 * r); p.rot('jaw', 16)
    if n == 'die': g = ramp(t, .5, 1.); p.size('smoke' if False else 'wisp', max(.02, 1 - g)); p.rot('bells', 0, 0, 7 * np.sin(t * 90) * bump(t, .7, 1.3)); p.face('sword', x=16 + 70 * ramp(t, .3, .7), z=-20); p.face('clock', y=-14, x=4 - 74 * ramp(t, .3, .7))


add = common(f, carry, ghosty, walk=1.10, lift=.07)
add('taunt', 1.4, lambda p, t, u: (lambda k: (stand(p), carry(p, 0, 0), arm2(p, 'L', -34 * k, 0, 30 * k, 26 * k), p.face('clock', y=-14 - 6 * k, x=4 - 10 * k), p.rot('head', 16 * k, -28 * k, -8 * k), arm2(p, 'R', -58 * k, -10 * k, 60 * k, 60 * k), p.face('sword', x=16 + 20 * k, z=-20 + 60 * k), p.rot('minute', 0, 0, -720 * ramp(t, .2, 1.1)), p.rot('hour', 0, 0, -60 * ramp(t, .2, 1.1)), p.rot('handR', 0, 0, 14 * k * np.sin(t * 24))))(key(t, (0, 0), (.25, 1, 'back'), (1.1, 1), (1.4, 0))))


def up(p, k, s=0.): stand(p, -.05 * k, -.05 * k, .07, .05 + .13 * k); carry(p, 0, 0); p.rot('hips', 0, -20 * k); p.rot('chest', -14 * k, -8 * k); p.rot('head', -4 * k, 26 * k); arm2(p, 'R', -176 * k, 10 * k, 10 * k); p.face('sword', x=16 - 62 * k + s, z=-20 * (1 - k)); return p


add('tell_trick', .8, lambda p, t, u: up(p, key(t, (0, 0), (.36, 1, 'back'), (.8, 1)), 3 * tremble(t, .4, .5, .8)))


def do(p, t, u):                                                                                                                  # nothing. A look at the clock. It rings. NOW
    k = key(t, (0, 1), (.62, 1.06), (.75, 0, 'in'), (1., 0)); g = key(t, (0, 0), (.66, 0), (.75, 1, 'in'), (.84, 1), (1., 0)); l = ramp(t, .06, .22) * (1 - ramp(t, .48, .6)); up(p, k); p.rot('head', 22 * l, -50 * l, 0); arm2(p, 'L', -30 * l, 0, 24 * l); p.face('clock', x=4 - 20 * l, y=-14); r = np.sin(t * 100) * bump(t, .40, .85); p.rot('bells', 0, 0, 9 * r); p.move('clock', x=.006 * r); p.rot('minute', 0, 0, -360 * ramp(t, .1, .42)); p.rot('hips', 20 * g, 10 * g); p.rot('chest', 26 * g, 14 * g); arm2(p, 'R', -58 * g, 0, 0); p.face('sword', x=(16 - 62 * k) * (1 - g) + 96 * g, z=-20 * (1 - max(k, g))); p.move('hips', y=-.12 * g, z=.12 * g)


add('do_trick', 1.0, do, events=dict(strike=.75))
f.point('mouth', 'jaw', (0, 1.54, .22), model=True); f.point('trick', 'sword', tuple(GR + (0, .98, 0)), model=True)
if __name__ == '__main__': f.main()
