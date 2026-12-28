"""PUFFER PUNK: a puffer fish with a mohawk, black lipstick and a safety pin through the cheek. Small, bored and offended; then it takes three gulps and is a ball of spikes that cannot steer:
fins that are suddenly far too short, eyes that know it was a mistake. The spikes sit on one bone inside the skin and come out when it swells. Tail and fins are torn tartan."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403

BIG = 3.3                                                                                                                         # how much the body grows when it is round
f = Foe('pufferpunk', 'PUFFER PUNK', 'Anarchy in the aquarium.', floor=FLOOR, size=.5, radius=.24, height=.48, tex=1024, pen=.0030, accent='#c8ff2a', stats=dict(hp=40, speed=2.4), stride=1.2, aim='body', aimLimit=(60, 40), outline=.6, pitch=6, ground=False)
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, 0, 0)); f.bone('spikes', 'body', (0, 0, 0)); f.bone('lips', 'body', (0, -.030, .155)); f.bone('jaw', 'lips', (0, -.045, .155)); f.bone('tongue', 'lips', (0, -.036, .150)); f.bone('pin', 'body', (.105, -.055, .115))
f.bone('hawk0', 'body', (0, .125, .085)); f.bone('hawk1', 'body', (0, .140, .010)); f.bone('hawk2', 'body', (0, .120, -.075)); f.bone('tail', 'body', (0, .005, -.150)); f.bone('tail1', 'tail', (0, .005, -.225))
for s, q in ((-1, 'L'), (1, 'R')): f.bone('fin' + q, 'body', (s * .140, -.030, .010)); f.bone('fin2' + q, 'fin' + q, (s * .215, -.025, -.025)); f.bone('brow' + q, 'body', (s * .072, .115, .115))

R0 = V3(.150, .140, .160)
S = Sculpt(res=.0060, zone='skin', bone='body')
S.add(ell((0, 0, 0), R0)).add(ell((0, -.030, .120), (.082, .062, .060)), .045).add(cone((0, .005, -.10), (0, .008, -.215), .075, .030), .05, 'skin', 'tail').add(ell((0, -.040, .02), (.142, .108, .135)), .04)
S.cut(ell((0, -.034, .185), (.040, .020, .050)), .008, 'maw', 'lips')
f.sculpt('body', S, tris=1300, weights=Soft(.035), dens=1.35)
Pn = [(np.cos(a) * .058, -.034 + np.sin(a) * (.036 if np.sin(a) > 0 else .032) + .010 * np.exp(-(np.cos(a) / .25) ** 2) * -np.sign(np.sin(a)) * (np.sin(a) > 0), .172 - .10 * abs(np.cos(a)) ** 2.5 * .30) for a in np.arange(18) / 18 * TAU]   # a cupid's bow
f.add('lips', pipe(Pn, [.0135 + .0050 * abs(np.sin(a)) for a in np.arange(18) / 18 * TAU], 7, 22, closed=True), 'lips', lambda V: dict(lips=ss(-.045, -.028, V[:, 1]), jaw=1 - ss(-.045, -.028, V[:, 1])), line=.8, contact=.5, dens=1.5)
f.add('toothL', rounded((.021, .026, .012), .004, at=(-.0115, -.019, .176)), 'tooth', 'lips', line=.5, contact=.5, dens=1.6); f.add('toothR', rounded((.021, .026, .012), .004, at=(.0115, -.019, .176)), 'gold', 'lips', line=.5, contact=.5, dens=1.6)
f.add('tongue', plate([(-.020, 0), (-.022, .035), (-.012, .056), (0, .060), (.012, .056), (.022, .035), (.020, 0)], .010, .003, at=(0, -.052, .128), deg=(84, 0, 0), dome=.004), 'tongue', 'tongue', line=.5, contact=.3); f.add('stud', globe((0, -.046, .176), (.006, .006, .006), 6, 4), 'steel', 'tongue', line=.4, contact=0)

f.eye('eyeL', (-.082, .058, .108), .050, 'body', deg=(-4, -30, 0), iris='#ff2f7a', pupil=.42, irisr=.70, white='#fffbe0', lid='#6a2ae0', lidopen=14, lidtilt=-7, glow=.35, n=13, dens=1.5)
f.get('eyeL').contact = 0
f.add('browL', pipe([(-.120, .104, .108), (-.080, .117, .138), (-.036, .096, .163)], [.006, .011, .012], 5, 5), 'lips', 'browL', line=.6, contact=.3); f.mirror('browL')

# mohawk: seven spikes in one plane, fat at the root, tips bent back
HAWK = [(62, .105, 'hawk0'), (81, .140, 'hawk0'), (99, .165, 'hawk1'), (118, .165, 'hawk1'), (137, .140, 'hawk2'), (155, .105, 'hawk2')]
for i, (a, L, b) in enumerate(HAWK):
    a = np.radians(a); n = V3(0, np.sin(a), np.cos(a)); base = n * R0 * .90; f.add('hawk%d' % i, horn(base, base + n * L + V3(0, 0, -.030), .027, (0, .004, .010), 6, 4, .55, up=(1, 0, 0)), 'hawk', b, line=.9, contact=.6, wobble=lambda V, n=n: .35 * ss(.17, .27, np.linalg.norm(V, axis=1)))
# spikes, all on one bone
D = sphere_points(74, 1.3); keep = [d for d in D if not (abs(d[0]) < .26 and d[1] > .15) and not (d[2] > .52 and abs(d[0]) < .80 and d[1] < .85) and not (d[2] < -.86) and not (abs(d[0]) > .85 and -.45 < d[1] < .15 and abs(d[2]) < .45)]
f.add('spikes', same([horn(d * R0 * .86, d * R0 * 1.34 + V3(0, 0, -.012), .0135, n=4, rows=2, power=1.) for d in keep]), 'spike', 'spikes', line=.6, contact=.4, dens=1.6)

FIN = ragged([(.0, .034), (.060, .052), (.118, .040), (.128, -.004), (.108, -.044), (.052, -.050), (.0, -.028)], .10, 3, 4)
f.add('finL', plate([(-x, y) for x, y in FIN], .012, .004, at=(-.132, -.030, .012), deg=(0, -34, 0)), 'tartan', lambda V: dict(finL=1 - ss(.19, .23, -V[:, 0]), fin2L=ss(.19, .23, -V[:, 0])), line=.8, contact=.4, dens=1.25); f.mirror('finL')
TAIL = ragged([(.0, .024), (-.060, .085), (-.125, .118), (-.112, .045), (-.092, .0), (-.112, -.045), (-.125, -.118), (-.060, -.080), (.0, -.024)], .09, 3, 7)
f.add('tail', plate(TAIL, .012, .004, at=(0, .006, -.195), deg=(0, -90, 0)), 'tartan', lambda V: dict(tail=1 - ss(.225, .27, -V[:, 2]), tail1=ss(.225, .27, -V[:, 2])), line=.8, contact=.4, dens=1.25)
f.add('pin', wire([(.100, -.020, .128), (.118, -.030, .118), (.136, -.062, .100), (.137, -.074, .098), (.128, -.076, .108), (.108, -.044, .133), (.092, -.030, .138)], .0042, 5, 12), 'steel', 'pin', line=.5, contact=.3); f.add('pinhead', globe((.099, -.022, .131), (.011, .011, .009), 7, 4), 'steel', 'pin', line=.5, contact=.3)

f.coat('skin', '#ff7a2e', shade='#b01f6a', hi='#ffe08a', rim='#ff5ad0', grime=0, scuff=0, shine=.12, dots=.8); f.coat('maw', '#5a0a3a', shade='#2a0424', ao=.3, crease=0, light=0, grime=0); f.coat('lips', '#2a1440', shade='#120620', hi='#b58aff', rim='#7a4aff', shine=.45, grime=0, scuff=0); f.coat('tooth', '#fffbe8', shade='#c8a0d8', grime=0, scuff=0, shine=.3); f.coat('gold', '#ffc62a', shade='#c0601a', shine=.7, grime=0)
f.coat('tongue', '#ff4a8a', shade='#a01050', grime=0, scuff=0, shine=.2); f.coat('steel', '#e4ecff', shade='#5a629a', shine=.8, grime=0, scuff=0, glow=.15); f.coat('hawk', '#c8ff2a', shade='#2fa83a', hi='#ffffd0', glow=.55, grime=0, scuff=0, ao=.5); f.coat('spike', '#fff4c8', shade='#ff5a3a', hi='#ffffff', glow=.25, grime=0, scuff=0, ao=.5, shine=.2); f.coat('tartan', '#ff2a3e', shade='#8a0a4a', hi='#ff9a8a', grime=0, scuff=0, shine=.05)


@f.under
def pattern(t):
    s = t.at('skin'); P = t.P; g = .012 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 7) + .008 * (t.noise(30, 2, 3) - .5)
    t.fill(s * t.edge(P[:, 1] + .062 + g - .05 * ss(.05, .16, P[:, 2])), '#fff3c4'); t.fill(s * t.line(P[:, 1] + .062 + g - .05 * ss(.05, .16, P[:, 2]), .004), '#ff4a5a')
    rng = np.random.default_rng(5)                                                                                               # leopard rosettes over the back
    for d in sphere_points(46, .4):
        if d[1] < .02 or (d[2] > .55 and abs(d[0]) < .75) or abs(d[0]) < .14: continue
        c = d * R0; r = .017 + .006 * rng.random(); q = np.linalg.norm((P - c) * (1, 1.15, .9), axis=1); a = np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0] + P[:, 2] - c[2]); t.fill(s * t.edge(q - r * (1 + .16 * np.sin(a * 3 + 9 * d[0]))), '#5a1a8a'); t.fill(s * t.edge(q - r * .50), '#ff3f8a')
    h = t.at('hawk'); L = np.linalg.norm(P, axis=1); t.fill(h * t.edge(L - .178 - .006 * np.sin(P[:, 2] * 400)), '#ff2fb0'); t.fill(h * t.edge(.262 - L), '#fbffb0')
    k = t.at('spike'); t.fill(k * t.edge(np.linalg.norm(P / R0, axis=1) - 1.10), '#ff4a3a')
    m = t.at('tartan'); x = np.where(np.abs(P[:, 0]) > .1, np.abs(P[:, 0]), P[:, 2]); y = P[:, 1]
    for c, per, w in (('#2a1440', .042, .30), ('#2a1440', .042, .30)): pass
    t.fill(m * t.bands(x, .040, .34) * .75, '#2a1440'); t.fill(m * t.bands(y + .006, .040, .34) * .75, '#2a1440'); t.fill(m * t.bands(x + .020, .040, .07), '#ffe04a'); t.fill(m * t.bands(y + .026, .040, .07), '#ffe04a'); t.fill(m * t.bands(x + .012, .040, .05), '#ffffff')


@f.over
def ink(t):
    for s in (-1, 1): t.stroke([(s * .052, -.010, .165), (s * .082, .004, .150), (s * .100, -.012, .132)], .0026, '#8a1050', on='skin'); [t.stroke([(s * .150, .040 - k * .030, .045 - k * .004), (s * .146, .026 - k * .030, .058 - k * .004), (s * .150, .012 - k * .030, .045 - k * .004)], .0026, '#8a1050', on='skin') for k in range(3)]
    t.stitch([(-.118, .012, .098), (-.128, -.018, .080), (-.126, -.050, .072)], w=.0022, color='#2a1440', on='skin', cross=True)


# ---- moves
FO = [(['tail', 'tail1'], 3.4, .35, .6), (['hawk0', 'hawk1', 'hawk2'], 5., .3, .5), (['pin'], 4., .2, .8)]


def fins(p, u, n=2, up=26, ph=0., back=0.):
    for q, s in (('L', -1), ('R', 1)): a = wave(u, n, ph); p.rot('fin' + q, 14 * wave(u, n, ph + .25), s * back, s * (up * a - 8)); p.rot('fin2' + q, 0, 0, s * up * .9 * wave(u, n, ph - .16))
    return p


def swell(p, k, out=None):
    """0 = flat, 1 = a ball. What sits on the skin grows less than the skin."""
    s = 1 + (BIG - 1) * k; p.size('body', s * (1 + .04 * min(k, 1)), s, s * (1 - .07 * min(k, 1))); o = k if out is None else out; p.size('spikes', .80 + .20 * np.clip(o, 0, 1.3))
    for b, c in (('eyeL', .62), ('eyeR', .62), ('lidL', .62), ('lidR', .62), ('lips', .52), ('hawk0', .60), ('hawk1', .60), ('hawk2', .60), ('tail', .46), ('finL', .46), ('finR', .46), ('browL', .6), ('browR', .6), ('pin', .5)): p.size(b, 1 / (1 + (s - 1) * (1 - c) / (BIG - 1) * (1 / c)) if s > 1 else 1)
    e = 1 / (1 + (s - 1) * .38 / (BIG - 1) / .62) if s > 1 else 1                                                                  # brows stay with the eyes
    for n, x in (('browL', -1), ('browR', 1)): p.move(n, x * .010 * (1 - e), -.057 * (1 - e), -.004 * (1 - e))
    p.move('lips', z=.030 * (1 - e), y=-.002 * (1 - e))
    return p


def lids(p, a): [p.rot(n, a) for n in ('lidL', 'lidR')]; return p


def swim(p, t, u, k=1.): swell(p, 0); fins(p, u, 2, 28); p.move('root', y=.018 * wave(u, 1) * k, x=.008 * wave(u, 1, .25)); p.rot('body', 5 * wave(u, 1, .2), 9 * wave(u, 2, .1) * k, 6 * wave(u, 1, .3)); p.rot('tail', 0, 26 * wave(u, 2, -.08) * k); p.rot('tail1', 0, 30 * wave(u, 2, -.24) * k); p.rot('jaw', 5 + 5 * wave(u, 2)); blink(p, u, a=.62, b=.72, deg=48)


f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: swim(p, t, u, .7), follow=FO)
f.clip('swim', .8, loop=True, fn=lambda p, t, u: (swim(p, t, u, 1.3), p.rot('body', 6)), follow=FO)


def puff(p, t, u):
    k = key(t, (0, 0), (.10, -.06), (.24, .16, 'back'), (.32, .12), (.46, .34, 'back'), (.54, .29), (.70, .52, 'back'), (.80, .46, 'in'), (.86, 1.16, 'out'), (.90, 1.0)); swell(p, k, key(t, (0, 0), (.60, .5), (.80, .7), (.86, 1.3), (.90, 1)))
    g = sum(bump(t, a, a + .16) for a in (.06, .28, .52)); p.size('lips', 1 - .30 * g, 1 + .50 * g, 1 + .3 * g); p.rot('jaw', 34 * g + 26 * ramp(t, .80, .86)); lids(p, -30 * ramp(t, .1, .5)); fins(p, t * 4 / 3.6, 4, 40); p.rot('body', key(t, (0, 0), (.12, 14), (.24, -16, 'out'), (.46, -10), (.70, -22), (.86, 0))); p.move('root', x=.012 * tremble(t, .55, .7, .9, 13), y=-.02 * g)
    for n, s in (('browL', -1), ('browR', 1)): p.rot(n, 0, 0, s * -24 * ramp(t, .1, .5)); p.move(n, y=.010 * ramp(t, .1, .5))


f.clip('puff', .9, fn=puff, events=dict(burst=.85), follow=FO)


def round_(p, t, u, k=1.):
    w = wave(u, 2); swell(p, 1 + .035 * w * k); p.size('body', 1 + .035 * wave(u, 1, .2) * k, 1 - .045 * wave(u, 1, .2) * k, 1); fins(p, u, 6, 46); p.rot('tail', 0, 34 * wave(u, 6)); p.rot('body', 5 * wave(u, 1), 0, 9 * wave(u, 1, .3) * k); p.move('root', y=.03 * wave(u, 1)); lids(p, -26); p.rot('jaw', 10 + 8 * wave(u, 6))
    for n, s in (('browL', -1), ('browR', 1)): p.rot(n, 0, 0, s * -26); p.move(n, y=.012)
    a = np.sign(wave(u, 1)) * abs(wave(u, 1)) ** .3; [p.rot(e, 4, 20 * a) for e in ('eyeL', 'eyeR')]


f.clip('round', 1.6, loop=True, fn=round_, follow=FO)
f.clip('spin', .6, loop=True, fn=lambda p, t, u: (swell(p, 1), fins(p, u, 3, 50), spin_eyes(p, u, 22, 2), lids(p, -34), p.rot('jaw', 40), p.rot('root', 360 * u, 0, 14 * wave(u, 1)), p.size('body', 1 - .05 * wave(u, 2), 1 + .05 * wave(u, 2), 1)))
def flat(p, t, u):                                                                                                                # noqa: E302
    k = key(t, (0, 1), (.10, 1.08, 'out'), (.44, -.10, 'in'), (.56, .06), (.8, 0)); swell(p, k); b = 1 - ramp(t, .44, .7); p.rot('jaw', 34 * b * ramp(t, .04, .1)); p.size('lips', 1 + .16 * tremble(t, .08, .12, .5, 11)); p.rot('root', 0, 0, 360 * ramp(t, .10, .50)); p.move('root', x=.10 * bump(t, .1, .5) * wave(t, 3.), y=.12 * bump(t, .1, .5)); fins(p, t / .8, 3, 40); p.rot('body', 24 * bump(t, .44, .8)); lids(p, -30 * b + 30 * bump(t, .46, .8))


f.clip('flat', .8, fn=flat, follow=FO)
f.clip('spawn', .8, fn=lambda p, t, u: (swell(p, .45 * bump(t, .30, .60)), fins(p, u, 4, 40), p.size('root', key(t, (0, .05), (.34, 1.12, 'out'), (.8, 1))), p.rot('root', 0, key(t, (0, -300), (.45, 14, 'out'), (.8, 0))), p.rot('jaw', 40 * bump(t, .25, .6))), events=dict(open=.34), follow=FO)
f.clip('hurt', .25, fn=lambda p, t, u: (swell(p, 0), p.rot('body', -22 * hit(u), 0, 26 * hit(u)), p.squash('body', 1 - .20 * hit(u)), p.rot('jaw', 40 * hit(u)), p.size('eyeL', 1 + .25 * hit(u)), p.size('eyeR', 1 + .1 * hit(u)), lids(p, -34 * hit(u))), follow=FO)
f.clip('stun', 1.2, loop=True, fn=lambda p, t, u: (swell(p, .04 + .04 * wave(u, 2)), fins(p, u, 1, 12), spin_eyes(p, u, 24), p.rot('body', 14 * wave(u, 1), 0, 30 + 20 * wave(u, 1, .25)), p.rot('jaw', 24), p.move('tongue', z=.030, y=-.004), p.rot('tongue', 20 + 10 * wave(u, 2)), lids(p, 10)), follow=FO)
def taunt(p, t, u):                                                                                                               # noqa: E302  headbanging, then the tongue
    b = bump(u, 0, .62); swell(p, 0); fins(p, u, 2, 20); p.rot('body', 44 * wave(u, 5) * b * (u < .62), 0, 0); p.move('root', y=.03 * wave(u, 5, .2) * b); k = key(u, (0, 0), (.62, 0), (.72, 1, 'back'), (.90, 1), (1, 0)); p.move('tongue', z=.042 * k, y=-.004 * k); p.rot('tongue', 30 * k); p.rot('jaw', 26 * k + 10 * b); p.rot('body', -12 * k, 24 * k, 8 * k); lids(p, 14 * k)


f.clip('taunt', 1.5, fn=taunt, follow=FO)
def die(p, t, u):                                                                                                                 # noqa: E302  one last bang, then an empty skin on its back
    k = key(t, (0, 0), (.14, .9, 'out'), (.20, 1.1), (.30, -.16, 'in'), (1.2, -.14)); swell(p, k, key(t, (0, 0), (.14, 1.2), (.30, 0))); e = ramp(t, .26, .5); p.rot('root', 0, 80 * e, 172 * ramp(t, .22, .75)); p.move('root', x=.06 * bump(t, .24, .7) * wave(t, 4), y=key(t, (0, 0), (.2, .06), (1.2, -.05))); fins(p, t, 5 * 1, 40 * (1 - e)); p.size('body', 1 + .10 * e, 1 - .34 * e, 1); p.rot('jaw', 40); p.move('tongue', z=.045 * e); p.rot('tongue', -30 * e); lids(p, -30 + 90 * ramp(t, .5, .8)); [p.rot(n, -50 * e) for n in ('hawk0', 'hawk1', 'hawk2')]


f.clip('die', 1.2, fn=die, follow=FO); also(f, move='swim')
f.hit('body', 'sphere', .175); f.hit('hawk1', 'sphere', .10, (0, .06, 0)); f.hit('tail', 'sphere', .11, (0, 0, -.09))
f.point('mouth', 'lips', (0, -.034, .19), model=True)

if __name__ == '__main__': f.main()
