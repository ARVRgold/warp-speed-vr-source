"""THE OFF SWITCH, third body: what is left. A tiny red lamp on two wires, half a meter high with everything on, a bow tie, the same eyes. It is shy now, and it hums along."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _off import *                                                                                                                # noqa: F401,F403

f = Foe('offlamp', 'THE OFF SWITCH', 'It only wanted to hear one more song.', floor=FLOOR, size=.5, radius=.15, height=.5, tex=1024, pen=.0021, accent='#ff4a4a', stats=dict(hp=40, speed=.6), stride=.3, aim='', outline=.32, pitch=7)
HIP, KNEE, FOOT = V3(-.050, .240, 0), V3(-.082, .125, .030), V3(-.062, .014, 0); DY = .372
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .245, 0)); f.bone('dome', 'body', (0, .262, 0)); f.bone('glow', 'dome', (0, .37, 0)); f.bone('rays', 'dome', (0, .40, -.03)); f.bone('tie', 'body', (0, .262, .132))
for k, g in (('L', 1), ('R', -1)):
    m = V3(g, 1, 1); f.bone('leg' + k, 'body', tuple(HIP * m)); f.bone('shin' + k, 'leg' + k, tuple(KNEE * m)); f.bone('foot' + k, 'shin' + k, tuple(FOOT * m)); x = -.046 * g
    for b in ('eye', 'hap', 'lid'): f.bone(b + k, 'dome', (x, DY + .006, .121 if b != 'lid' else .30))
f.bone('mouth', 'dome', (0, DY - .050, .128))
DP = [(.118, .268), (.122, .30), (.1225, .37), (.120, .395), (.1135, .420), (.102, .444), (.086, .465), (.066, .481), (.044, .492), (.022, .498), (0, .50)]
f.add('dome', turned([(0, .262)] + DP, 32, edge=60).at(deg=(0, 200, 0)), 'glass', 'dome', line=1., contact=0, dens=1.); f.add('glow', turned([(0, .260)] + [(r * 1.035 + .001, .37 + (y - .37) * 1.035) for r, y in DP], 32, edge=60).at(deg=(0, 200, 0)), 'fire', 'glow', line=1., contact=0, dens=.7)
f.add('collar', closed([(.10, .236), (.140, .236), (.150, .243), (.150, .262), (.143, .271), (.118, .273), (.10, .262)], 32), 'lilac', 'body', line=1., contact=.4); f.add('bottom', turned([(0, .226), (.085, .226), (.100, .238), (0, .250)], 24), 'cream', 'body', line=.7, contact=.3)
f.add('legL', merge(ring(tuple(HIP + (0, -.006, 0)), .016, .007, 12, 6), pipe([HIP + (0, .004, 0), HIP * .5 + KNEE * .5 + (-.012, .004, .010), KNEE], .0105, 8, 9)), 'wire', 'legL', line=.8, contact=.3); f.add('shinL', merge(globe(tuple(KNEE), (.0155, .0155, .0155), 10, 7), pipe([KNEE, KNEE * .5 + FOOT * .5 + (-.008, 0, .004), FOOT + (0, .006, 0)], .0100, 8, 8)), 'wire', 'shinL', line=.8, contact=.3)
a = np.linspace(np.radians(180), np.radians(-150), 15); f.add('footL', pipe([FOOT + (0, .006, 0), FOOT + (0, -.002, .010)] + [FOOT + (.030 * np.cos(q) * .85 + .000, -.004, .042 - .036 * np.cos(q - np.radians(180)) * 0 + .036 * np.sin(q)) for q in a], .0100, 8, 30), 'wire', 'footL', line=.8, contact=0); f.mirror('legL', 'shinL', 'footL')
O = lambda x, y, z, r, n=14, m=9: globe((x, y, z), r, n, m)                                                                         # noqa: E731
f.add('eyeL', merge(O(-.046, DY + .006, .1155, (.021, .034, .011), 18, 10).zoned('mint'), O(-.040, DY + .020, .1235, (.0066, .0088, .0045), 10, 6).zoned('spark')), 'mint', 'eyeL', line=.6, contact=0, dens=1.6)
f.add('hapL', pipe([(-.046 + .029 * np.cos(q), DY - .006 + .029 * np.sin(q), .1225 - .004 * abs(np.cos(q))) for q in np.radians(np.linspace(172, 8, 11))], .0084, 8, 14), 'mint', 'hapL', line=.6, contact=0, dens=1.3)
f.add('lidL', plate(np.array([(-.030, 0), (.030, 0), (.030, .034), (.020, .050), (-.020, .050), (-.030, .034)]), .003, .001, at=(-.046, DY + .006, .30), deg=(0, -20, 0)), 'lid', 'lidL', line=0, contact=0, dens=.4); f.mirror('eyeL', 'hapL', 'lidL')
f.add('mouth', pipe([(x, DY - .050 - .014 * (1 - (x / .030) ** 2) + .010, .1265 - 1.9 * x * x) for x in np.linspace(-.030, .030, 9)], [.004, .0062, .0066, .0066, .0066, .0066, .0066, .0062, .004], 8, 11), 'mint', 'mouth', line=.6, contact=0, dens=1.4)
f.add('tie', merge(*[plate(np.array([(.006 * g, -.009), (.050 * g, -.024), (.054 * g, 0), (.050 * g, .024), (.006 * g, .009)]), .016, .005, at=(0, .254, .152), deg=(0, 16 * g, 0)) for g in (-1, 1)], O(0, .254, .156, (.0135, .0135, .011), 12, 8).zoned('navy')), 'tie', 'tie', line=.8, contact=.3, dens=1.5)
f.add('rays', merge(*[horn(V3(0, .385, -.02) + V3(np.sin(q), np.cos(q), 0) * .150, V3(0, .385, -.02) + V3(np.sin(q), np.cos(q), 0) * (.205 if i % 2 else .185), .011, n=5, rows=2, flat=.7) for i, q in enumerate(np.radians((-100, -75, -50, -25, 0, 25, 50, 75, 100)))]), 'ray', 'rays', line=.6, contact=0, dens=.6)
lit = dict(light=0, ao=0, crease=0, dots=0, solid=0, **N0); f.coat('glass', '#ff3c50', shade='#a0106a', hi='#ffc8b8', shine=.7, glow=.75, dots=.6, ao=0, **N0); f.coat('fire', '#ff5a4a', shade='#ff2a50', hi='#ffe0a0', glow=1., shine=.3, light=.4, ao=0, crease=0, dots=.3, solid=.1, **N0); f.coat('ray', '#ff6a4a', glow=1., **lit); f.coat('mint', MINT, shade=MINT, hi='#ffffff', glow=1., line=.6, **lit); f.coat('spark', '#ffffff', glow=1., **lit)
f.coat('lid', '#ff3c50', shade='#ff3c50', glow=.75, line=0, **{**lit, 'light': .6}); f.coat('lilac', LILAC, shade='#4a3ab0', hi='#ffffff', shine=.55, **N0); f.coat('cream', CREAM, shade='#a878b8', **N0); f.coat('wire', '#d8e0ff', shade='#5048b0', hi='#ffffff', shine=.8, dots=.6, **N0); f.coat('tie', '#2f62f0', shade='#16187a', hi='#b0d0ff', shine=.3, **N0); f.coat('navy', '#ffd21f', shade='#a8502a', hi='#fff8c0', shine=.5, **N0)


@f.over
def drawings(t):
    P = t.P; m = t.at('glass') + t.at('fire'); a = np.arctan2(P[:, 0], P[:, 2])
    for k in (-1, 1): t.fill(m * t.edge((np.hypot((P[:, 0] - k * .080) / 1.2, P[:, 1] - DY + .036) - .0125)) * (P[:, 2] > 0), '#ffb080')
    s = m * (P[:, 1] > .40) * (P[:, 1] < .478); t.fill(s * t.edge(np.abs(np.degrees(a) - 42) / 400. - .030 + .10 * np.abs(P[:, 1] - .440)), '#fff0e8')                                                                                  # a window of light on the glass
    q = t.at('tie'); t.fill(q * t.edge(np.hypot(np.mod(P[:, 0] + .0065, .017) - .0085, np.mod(P[:, 1] + .004, .017) - .0085) - .0034), '#ffffff')


# ---- moves
def legs(p, L=(0, 0, 0), R=(0, 0, 0), up=(0, 0), out=.6, flat=True, turn=(0, 0)):
    """Feet at their places plus offsets (x + = outward), y is height; knees bend forward and out."""
    for k, g, o, t in (('L', -1, L, turn[0]), ('R', 1, R, turn[1])): p.rot('foot' + k, t); p.ik('leg' + k, 'shin' + k, 'foot' + k, (g * (-FOOT[0] + o[0]), FOOT[1] + max(o[1], 0), FOOT[2] + o[2]), pole=(g * out, 0, 1), flat=flat)


def pose(p, y=0., z=0., x=0., nod=0., yaw=0., tilt=0., q=1., open=1., happy=0., blink=0., look=(0, 0), wide=1., grin=1., lid=0., brow=0., shine=0., ray=0., tie=0., legs_=None, dome=0., mouth=1.):
    p.move('body', x, y, z); p.rot('body', nod, yaw, tilt); p.size('dome', q ** -.5, q, q ** -.5); p.rot('dome', dome); p.size('glow', 1 if shine > .5 else .001); p.move('glow', y=0 if shine > .5 else -.06); p.size('rays', max(ray, .001)); p.rot('tie', 0, 0, tie); p.size('mouth', grin, grin * mouth, 1)
    for k, g in (('L', -1), ('R', 1)):
        p.move('eye' + k, .006 * look[0], .006 * look[1], -.03 * (open < .05)); p.size('eye' + k, max(open, .001) * wide, max(open, .001) * wide * max(1 - .93 * blink, .08), max(open, .05)); p.move('hap' + k, z=-.03 * (happy < .05)); p.size('hap' + k, max(happy, .001)); up = lid > .02 and open > .5
        p.size('lid' + k, 1 if up else .001, (.35 + .8 * min(lid, 1.2)) if up else .001, 1 if up else .001); p.move('lid' + k, .006 * look[0], (.040 - .040 * lid) * wide, -.1665 if up else -.24); p.rot('lid' + k, 0, 0, -g * brow)
    legs(p, **(legs_ or {})); return p


BL = lambda u, *c: sum(bump(u, q, q + .05) for q in c)                                                                              # noqa: E731
f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: pose(p, y=-.010 + .006 * wave(u, 2), tilt=3 * wave(u), yaw=8 * wave(u, 1, .1), q=1 + .02 * wave(u, 2, .1), look=(1.2 * np.sign(wave(u)) * abs(wave(u)) ** .4, .4), blink=BL(u, .20, .70, .77), tie=4 * wave(u, 2)))


def move(p, t, u):                                                                                                                # tiny quick steps, the lamp nods over them
    S = .3; c = {}
    for k, ph in (('L', 0.), ('R', .5)): v = np.mod(u + ph, 1.); z = S * (.25 - v) if v < .5 else S * (-.25 + (v - .5)); c[k] = (0, .055 * np.sin(np.pi * (v - .5) / .5) if v >= .5 else 0, z)
    pose(p, y=-.026 + .012 * abs(wave(u, 1, .0)), nod=7, tilt=7 * wave(u, 1, .1), yaw=5 * wave(u), q=1 + .03 * wave(u, 2), tie=9 * wave(u, 1, .3), look=(0, .3), legs_=dict(L=c['L'], R=c['R'], turn=(26 * bump(np.mod(u, 1), .5, 1.), 26 * bump(np.mod(u + .5, 1), .5, 1.))))


f.clip('move', .5, loop=True, fn=move, events=dict(step=.0))
f.clip('spawn', 1.2, fn=lambda p, t, u: (lambda h, s: pose(p, y=h - .06 * bump(t, .42, .66), q=1 - .20 * bump(t, .42, .62) + .10 * bump(t, .60, .82), tilt=10 * tremor(t, .5, 1.05, 5), open=ss(.72, .80, t), blink=bump(t, .84, .94), wide=1 + .12 * bump(t, .74, 1.2), grin=.5 + .5 * ss(.9, 1.1, t), shine=1 if .72 < t < .80 or .86 < t < .94 else 0, ray=.9 * bump(t, .72, .96), look=(1.5 * np.sin(TAU * (t - .9) * 2.4) * bump(t, .85, 1.2), 0), legs_=dict(L=(.01, s, 0), R=(.01, s, 0))))(key(t, (0, .9), (.42, 0, 'in'), (1.2, -.010)), key(t, (0, .9), (.42, 0, 'in'), (1.2, 0))), events=[(.42, 'land'), (.72, 'click')])
f.clip('hurt', .25, fn=lambda p, t, u: (p.move('body', z=-.02 * hit(u)), p.rot('body', -12 * hit(u), 0, 6 * hit(u)), [p.size('eye' + k, 1.1, 1 - .85 * hit(u), 1) if False else p.size('eye' + k, 1 + .1 * hit(u), 1 - .85 * hit(u), 1) for k in 'LR']))
f.clip('stun', 1.4, loop=True, fn=lambda p, t, u: pose(p, y=-.03 + .006 * wave(u, 2), tilt=13 * wave(u), nod=7 * wave(u, 1, .25), look=(1.7 * np.sin(TAU * u), 1.4 * np.cos(TAU * u)), lid=.7, brow=14, grin=.7, tie=20 * wave(u, 1, .2), legs_=dict(L=(.03, 0, .02), R=(.03, 0, -.01))))
f.clip('taunt', 1.0, fn=lambda p, t, u: (lambda w: pose(p, y=-.01 + .035 * abs(wave(u, 2)), tilt=14 * wave(u, 2) * w, open=1 - w, happy=w, grin=1 + .15 * w, tie=16 * wave(u, 2, .2) * w, legs_=dict(L=(0, .03 * max(0, wave(u, 2)), 0), R=(0, .03 * max(0, -wave(u, 2)), 0))))(ss(.05, .2, t) * (1 - ss(.8, .95, t))))


def sat(p, y=0., legs_up=0., spread=0., swing=0., **k):
    """Sits on its collar; legs forward (0) up to the feet before the eyes (1), spread = feet apart."""
    e = legs_up; F_ = [(-.020 + .012 * (1 - e) + .055 * spread, lerp(0., DY - .226 - .014 - .035, e) + s * swing, lerp(.165, .150, e)) for s in (1, -1)]; pose(p, y=-.226 + y, legs_=dict(L=F_[0], R=F_[1], out=1.2, turn=(-84 * e - 30 * (1 - e),) * 2), **k)


f.clip('shy', 2.0, loop=True, fn=lambda p, t, u: sat(p, .002 * wave(u, 8), 1., .0, .003 * wave(u, 8), nod=7, q=.96 + .008 * wave(u, 8), lid=.35, brow=22, wide=1.05, look=(.9 * wave(u), -.4), blink=BL(u, .3, .62), grin=.45))
f.clip('peek', 1.0, fn=lambda p, t, u: (lambda w: sat(p, 0, 1., 1.0 * w, 0, nod=7 - 12 * w, q=.96 + .06 * w, lid=.35 * (1 - w), brow=22, wide=1.05 + .12 * w, look=(1.6 * np.sin(TAU * 1.5 * (t - .25)) * w, .2 * w), blink=bump(t, .46, .54), grin=.45 + .25 * w))(ss(.08, .24, t) * (1 - ss(.80, .96, t))))
f.clip('nod', .8, fn=lambda p, t, u: (lambda w: pose(p, y=-.01 - .02 * abs(np.sin(TAU * 1.5 * t)) * w, nod=20 * abs(np.sin(TAU * 1.25 * t)) * w, open=1 - w, happy=w, grin=1 + .12 * w, tie=8 * np.sin(TAU * 2.5 * t) * w))(ss(0, .10, t) * (1 - ss(.66, .8, t))))
f.clip('hum', 1.2, loop=True, fn=lambda p, t, u: (lambda b: pose(p, x=.016 * wave(u), y=-.014 + .014 * b, tilt=15 * wave(u), nod=-4, q=1 + .035 * b, open=0, happy=1.05, grin=1.15 + .1 * b, shine=1 if b > .55 else 0, ray=.55 + .45 * b, tie=12 * wave(u, 1, .2), legs_=dict(L=(0, .022 * max(0, wave(u, 1, 0)), 0), R=(0, .022 * max(0, -wave(u, 1, 0)), 0))))(abs(wave(u, 1, .25))))


def jump(p, t, u):
    h = .30 * max(0., 1 - ((t - .37) / .23) ** 2) if .14 < t < .60 else 0.; c = bump(t, 0, .16) + 1.1 * bump(t, .58, .74); f_ = h * .92 + .03 * (h > 0); w = ss(.12, .2, t) * (1 - ss(.70, .78, t)); pose(p, y=h - .055 * c - .008, q=1 - .15 * c + .10 * (h > .02), tilt=8 * np.sin(TAU * 1.2 * t) * (h > 0), open=1 - w, happy=w, grin=1 + .2 * w, shine=1 if .24 < t < .50 else 0, ray=bump(t, .18, .60), legs_=dict(L=(.05 * bump(t, .16, .60), f_, 0), R=(.05 * bump(t, .16, .60), f_, 0), turn=(30 * bump(t, .16, .6),) * 2))


f.clip('jump', .8, fn=jump, events=dict(land=.60)); f.clip('sit', 2.0, loop=True, fn=lambda p, t, u: sat(p, 0, .10 + .02 * wave(u, 2), .55, .024 * wave(u, 2), nod=-6 + 2 * wave(u, 2), tilt=6 * wave(u), look=(.8 * wave(u), .9), blink=BL(u, .35, .82), lid=.15, tie=6 * wave(u, 1, .2), grin=1.05))
f.clip('wave', 1.0, fn=lambda p, t, u: (lambda w, s: pose(p, x=-.026 * w, y=-.008, tilt=8 * w, open=1 - w, happy=w, grin=1 + .15 * w, tie=8 * s * w, shine=1 if w > .6 and s > 0 else 0, ray=.8 * w * max(s, 0), legs_=dict(L=(-.030 * w, 0, 0), R=((.10 + .035 * s) * w, .235 * w, .06 * w), turn=(0, -50 * w))))(ss(.02, .22, t) * (1 - ss(.80, .98, t)), np.sin(TAU * 3 * t)))
f.clip('bow', 1.4, fn=lambda p, t, u: (lambda w: pose(p, y=-.030 * w - .008, z=-.035 * w, nod=40 * w, open=1 - ss(.2, .3, t) * (1 - ss(1.1, 1.2, t)), happy=ss(.2, .3, t) * (1 - ss(1.1, 1.2, t)), grin=1 + .1 * w, tie=6 * w, legs_=dict(L=(-.01 * w, 0, -.01 * w), R=(.01 * w, 0, .035 * w))))(key(t, (0, 0), (.45, 1, 'ease'), (.85, 1), (1.25, 0, 'ease'), (1.4, 0))))
f.clip('die', 1.2, fn=lambda p, t, u: (lambda d: sat(p, .235 * (1 - d) + .02 * bump(t, .40, .55), .0, .9 * d, 0, tilt=10 * tremor(t, 0, .4, 6) + 6 * d, nod=-8 * d, lid=.4 + .9 * ss(.6, .9, t), brow=8, grin=1, ray=0., tie=30 * d))(key(t, (0, 0), (.40, 1, 'in'), (1.2, 1))), events=dict(land=.40))
f.hit('dome', 'sphere', .13, (0, .10, 0), 'weak'); f.hit('body', 'box', (.30, .07, .30), (0, .01, 0), 'body')
for k in 'LR': f.hit('shin' + k, 'sphere', .05, (0, -.05, 0), 'body')
f.point('lamp', 'dome', (0, .25, 0))
if __name__ == '__main__': f.main()
