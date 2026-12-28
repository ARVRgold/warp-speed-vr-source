"""B-SIDE: a slug who bought a jukebox for a house and never went back to being shy. Pompadour, heavy lids, sings along with everything it plays; the pink neck comes out only for the music.
The box is the snail shell (chrome spiral on both sides), its neon arch stands round the head like a halo. The tell: the horn swells over the roof and the tone arm rears up like a scorpion's sting; then the needle goes right across the record."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

f = Foe('bside', 'B-SIDE', 'It knows what you want to hear. It plays the other one.', floor=1, size=1.6, radius=.72, height=1.6, tex=1024, pen=.0085, accent='#ff3f8e', stats=dict(hp=250, speed=.7), stride=.35, stance='jaw rx-7', aim='head', aimLimit=(35, 20), outline=1.1, pitch=6)
FZ = [-.72, -.30, .10, .44]
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .20, -.15))
for i, z in enumerate(FZ): f.bone('foot%d' % i, 'root', (0, .05, z))
f.bone('neck0', 'body', (0, .18, .40)); f.bone('neck1', 'neck0', (0, .42, .56)); f.bone('head', 'neck1', (0, .66, .60)); f.bone('jaw', 'head', (0, .70, .68)); f.bone('quiff', 'head', (0, .90, .62))
f.bone('stalkL', 'head', (-.135, .88, .61)); f.bone('tipL', 'stalkL', (-.195, 1.00, .625)); f.bone('stalkR', 'head', (.135, .88, .61)); f.bone('tipR', 'stalkR', (.195, 1.00, .625))
f.bone('box', 'body', (0, .30, -.19)); f.bone('disc', 'box', (0, 1.065, .16)); f.bone('arm', 'box', (.385, 1.30, .20)); f.bone('horn', 'box', (0, 1.40, -.22)); f.bone('horn1', 'horn', (0, 1.78, -.27)); f.bone('bulbA', 'box', (0, 1.02, -.19)); f.bone('bulbB', 'box', (0, 1.02, -.19)); f.bone('glass', 'box', (0, .75, .15))

# ---- the slug
S = Sculpt(res=.015, zone='slug', bone='body')
S.add(ell((0, .07, -.06), (.36, .115, .60))).add(cone((0, .10, -.45), (0, .035, -.99), .20, .035), .12).add(ell((0, .11, .38), (.28, .15, .27)), .10).add(ell((0, .17, -.16), (.29, .13, .42)), .08).keep(plane((0, -1, 0), 0))
S.disp(lambda P: .017 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .05) * 15) * ss(.11, .04, P[:, 1]) * ss(.0, .03, P[:, 1]))


def sole(V):
    z = V[:, 2]; W = {}
    for i in range(4): W['foot%d' % i] = np.interp(z, FZ, np.eye(4)[i])
    k = ss(.10, .24, V[:, 1]) * .8 * ss(.34, .14, np.abs(z + .19)); W = {b: w * (1 - k) for b, w in W.items()}; W['body'] = k; return W


f.sculpt('foot', S, tris=760, weights=sole, wobble=.35, maxedge=.22)
f.add('neck', pipe([(0, .115, .40), (0, .27, .50), (0, .45, .58), (0, .62, .60), (0, .76, .62)], [.150, .176, .172, .150, .162, .138, .150, .130, .144, .128, .150], 11, 13, cap='flat'), 'throat', Chain(['neck0', 'neck1', 'head'], (0, .80, .62), .9), wobble=.2, dens=1.25, contact=.5)
H = Sculpt(res=.0095, zone='slug', bone='head')
H.add(ell((0, .815, .640), (.195, .150, .185))).add(ell((0, .755, .755), (.180, .085, .125)), .05).pair(ell((-.125, .760, .700), (.085, .075, .090)), .04)
H.add(tube([(-.165, .752, .765), (-.095, .748, .858), (.02, .752, .888), (.115, .768, .858), (.175, .800, .770)], [.018, .030, .034, .030, .016], 14), .008, 'lip').add(ell((0, .645, .725), (.150, .048, .125)), .0, 'slug', 'jaw').add(tube([(-.150, .668, .760), (-.088, .650, .838), (.0, .646, .862), (.088, .652, .838), (.150, .676, .765)], [.016, .026, .030, .026, .016], 14), .006, 'lip', 'jaw')
H.cut(box((0, .706, .79), (.142, .028, .13), .018, (8, 0, -2)), .010, 'maw', 'head').pair(ball((-.032, .822, .872), .010), .004, 'maw', op=1)
f.sculpt('head', H, tris=980, weights=Soft(.02), dens=1.5)
Q = Sculpt(res=.0095, zone='hair', bone='quiff')                                                                                   # the pompadour: a fat roll, combed back, one lock got away
Q.add(ell((0, .975, .590), (.140, .110, .175), (-22, 0, 0))).add(ell((.012, 1.085, .735), (.150, .098, .115), (14, 0, 7)), .03).add(ell((0, .890, .490), (.125, .100, .120)), .04)
for x in (-.085, -.032, .022, .078): Q.groove(tube([(x * .9, .93, .40), (x * 1.1, 1.09, .52), (x * 1.2 + .01, 1.19, .72), (x * 1.1 + .01, 1.08, .855)], .011, 12), .010, .008)
f.sculpt('quiff', Q, tris=436, weights='quiff', dens=1.3, wobble=.3)
f.add('lock', horn((.050, 1.050, .820), (-.050, .880, .850), .030, (.052, .010, .040), 5, 6, .8), 'hair', 'quiff', line=.8)
f.add('stalkL', pipe([(-.115, .84, .60), (-.150, .92, .615), (-.195, 1.00, .625), (-.225, 1.075, .635)], [.052, .040, .036, .044], 7, 7, cap='flat'), 'slug', Chain(['stalkL', 'tipL'], (-.225, 1.08, .635), .9), line=.9, dens=1.2); f.mirror('stalkL')
f.eye('eyeL', (-.232, 1.115, .650), .098, 'tipL', deg=(6, 0, 0), flat=.92, iris='#ff6a1f', pupil=.46, irisr=.64, lid='#7a3fd0', lidopen=6, low='#8fbf2a', lowopen=34, veins=0, glow=.35, dens=1.6, n=11, lidtilt=10)
f.add('tongue', globe((0, .672, .765), (.085, .022, .085), 9, 5, (4, 0, 0)), 'tongue', 'jaw', line=.6)
f.add('teeth', teeth([(-.118, .732, .800), (0, .730, .860), (.118, .744, .800)], 6, .034, (0, -1, .1), .0195, jitter=.05, sharp=False, k=5, flat=.7, shrink=.1), 'bone', 'head', line=.6, contact=.5, dens=1.3)

# ---- the jukebox
def arch(w, y0, y1, n, base=0.):                                                                                                  # outline from the lower right round the top to the lower left
    a = np.radians(np.linspace(0, 180, n)); return [(w + base, y0)] + [(np.cos(t) * w, y1 + np.sin(t) * w) for t in a] + [(-w - base, y0)]


f.add('box', plate(arch(.490, .27, 1.02, 15, .03), .60, .045).at((0, 0, -.19)), 'cherry', 'box', line=1.1)
f.add('plinth', rounded((1.12, .13, .70), .030, at=(0, .315, -.18)), 'chrome', 'box'); f.add('back', plate(arch(.40, .42, 1.02, 11), .05, .02).at((0, 0, -.50)), 'plum', 'box', line=.8)
f.add('field', plate(arch(.335, .42, 1.04, 13), .030, .010).at((0, 0, .115)), 'field', 'box', line=.7, dens=1.2)
P = [(.425, .40), (.425, .70), (.425, 1.02)] + [(np.cos(t) * .425, 1.02 + np.sin(t) * .425) for t in np.radians(np.linspace(18, 162, 9))] + [(-.425, 1.02), (-.425, .70), (-.425, .40)]
f.add('tube', pipe([(x, y, .125) for x, y in P], .052, 6, 21, cap='flat'), 'neon', 'box', line=.8, dens=1.1, glow=.9)
P2 = [(x * .825, (y - 1.02) * .825 + 1.02 if y > 1.02 else y) for x, y in P]; f.add('trim', pipe([(x, y, .135) for x, y in P2], .020, 4, 19, cap='flat'), 'chrome', 'box', line=.7)
f.add('disc', turned([(0, -.012), (.285, -.012), (.300, 0), (.285, .012), (.105, .014), (.100, .024), (.018, .026), (.016, .050), (0, .052)], 18, zones=['vinyl'] * 4 + ['label'] * 3 + ['chrome']).at((0, 1.065, .160), (90, 0, 0)), 'vinyl', 'disc', line=.8, dens=1.3)
f.add('door', plate(arch(.225, .385, .530, 9), .030, .008).at((0, 0, .140)), 'void', 'box', line=.4); f.add('doorframe', pipe([(.240, .385, .150), (.240, .530, .150)] + [(np.cos(t) * .240, .530 + np.sin(t) * .240, .150) for t in np.radians((36, 72, 108, 144))] + [(-.240, .530, .150), (-.240, .385, .150)], .026, 5, 11, cap='flat'), 'chrome', 'box', line=.8)
t = np.linspace(0, 1, 23); an = np.radians(250 + 660 * t); r = .290 * (1 - t) ** .75 + .02
f.add('shieldL', turned([(0, .014), (.262, .010), (.286, -.03)], 14).at((-.522, .915, -.19), R=look((-1, 0, 0)), scale=(1, 1, 1)), 'cream', 'box', line=.6, contact=.3); f.mirror('shieldL')
f.add('spiralL', pipe(np.stack([-.540 - .030 * t, .915 + np.sin(an) * r * 1.12, -.19 + np.cos(an) * r], 1), .042 - .012 * t, 5, 23, cap='flat', smooth=False), 'chrome', 'box', line=.9); f.mirror('spiralL')
for nm, A_ in (('bulbA', (38, 90, 142)), ('bulbB', (12, 64, 116, 168))): f.add(nm, same([globe((np.cos(np.radians(a)) * .498, 1.02 + np.sin(np.radians(a)) * .498, -.02), .042, 6, 4) for a in A_]), nm, nm, line=.7, glow=.9)
f.add('arm', merge(globe((.385, 1.30, .205), .055, 7, 5), pipe([(.385, 1.30, .225), (.345, 1.18, .245), (.260, 1.07, .245), (.200, 1.025, .240)], .0185, 5, 7, cap='flat'), horn((.460, 1.385, .215), (.375, 1.285, .215), .040, (0, 0, 0), 6, 3, .3)), 'chrome', 'arm', line=.8)
f.add('needle', merge(rounded((.070, .110, .050), .012, (0, 0, -55), (.172, 1.010, .240)), horn((.150, .995, .235), (.105, .955, .190), .022, n=5, rows=3)), 'hot', 'arm', line=.8)
f.add('stem', pipe([(0, 1.36, -.20), (0, 1.56, -.31), (0, 1.78, -.27), (0, 1.88, -.12), (0, 1.90, .00)], [.055, .060, .075, .100, .125], 8, 9, cap='flat'), 'enamel', Chain(['horn', 'horn1'], (0, 1.9, 0), .8), line=.9)
f.add('bell', turned([(0, -.02), (.060, .0), (.100, -.02), (.150, .10), (.230, .19), (.345, .245), (.352, .262), (.325, .262), (.215, .215), (.120, .130), (.060, .02)][2:] + [(0, .0)], 16, zones=['enamel'] * 4 + ['hornin'] * 5, shape=lambda a, y: 1 + .07 * np.cos(a * 8) * ss(.10, .25, y)).at((0, 1.895, -.03), R=look((0, .22, 1))), 'enamel', 'horn1', line=1.)

# ---- colors
f.coat('slug', '#b4dc32', shade='#3f7a2c', hi='#f2ffa0', shine=.22, scuff=0, grime=.2); f.coat('throat', '#ff3f8e', shade='#94145a', hi='#ffc0d8', shine=.12, scuff=0, grime=0, glow=.22, dots=.7); f.coat('lip', '#8a2fb8', shade='#431464', hi='#e8a8ff', shine=.45, scuff=0, grime=0); f.coat('maw', '#8a1440', shade='#3a0a24', light=0, scuff=0, grime=0, dots=.3); f.coat('tongue', '#ff9a4a', shade='#c2402a', shine=.3, scuff=0, grime=0); f.coat('hair', '#33245e', shade='#160c30', hi='#8f7ae0', rim='#6a5ae0', shine=.45, scuff=0, grime=0); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.4, scuff=0, grime=0)
f.coat('cherry', '#e23a26', shade='#7a1230', hi='#ffb08a', shine=.14, scuff=.6, grime=.35); f.coat('cream', '#ffe9b0', shade='#c98a4a', scuff=.3, grime=.2, ao=.35, shine=.05); f.coat('plum', '#5a2a4e', shade='#2c1230', scuff=.2); f.coat('chrome', '#d8dfe8', shade='#5d6a92', hi='#ffffff', shine=.8, scuff=.15, grime=.1); f.coat('field', '#3b1c56', shade='#1c0c30', scuff=0, grime=0, light=.2, glow=.18); f.coat('neon', '#ffb01f', shade='#ff5a2a', hi='#fff6c0', shine=.3, scuff=0, grime=0, ao=.2, crease=0); f.coat('vinyl', '#2d2348', shade='#140c26', hi='#8a7ac8', shine=.35, scuff=0, grime=0); f.coat('label', '#ff8a1f', shade='#c23a1a', shine=.1, scuff=0, grime=0)
f.coat('void', '#1c0a24', shade='#0c0414', light=0, scuff=0, grime=0, dots=.2); f.coat('bulbA', '#fff0a0', shade='#ffb01f', shine=.4, scuff=0, grime=0, ao=.2); f.coat('bulbB', '#7ff0e0', shade='#2aa8b8', shine=.4, scuff=0, grime=0, ao=.2); f.coat('hot', '#ff5a1f', shade='#a02414', shine=.4, scuff=0, grime=0); f.coat('enamel', '#35c4b8', shade='#13606e', hi='#c8fff0', shine=.25, scuff=.3, grime=0); f.coat('hornin', '#ffd84a', shade='#ff7a1f', light=.2, scuff=0, grime=0, glow=.45, ao=.5, crease=.4)


@f.under
def prints(t):
    x, y, z = t.P.T; a = np.arctan2(x, y - 1.065); r = np.hypot(x, y - 1.065); fl = t.at('field')
    t.fill(fl * ((np.mod(a / TAU * 14, 1) < .5) & (y > .70)), '#8a2f7a'); t.fill(fl * (y < .70), '#c9822a'); t.fill(fl * (y < .70) * (np.mod(x / .055, 1) < .42), '#5a2412')
    s, d, q = t.along([(px, py, .125) for px, py in P]); t.fill(t.at('neon') * ss(.42, .58, np.abs(s / s.max() - .5) * 2), '#ff5a7a'); t.fill(t.at('neon') * ss(.74, .90, np.abs(s / s.max() - .5) * 2), '#8a5aff')
    t.fill(t.at('slug') * (t.at('foot') > 0) * t.edge(y - .040 - .012 * np.sin(np.arctan2(x, z + .05) * 15)), '#f6efa0'); m = t.at('foot') * ss(.06, .10, y); n = t.noise(9, 2, 5); t.fill(m * t.edge((.60 - n) * .10), '#5f9a2a'); m = t.at('head', 'stalkL') * t.at('slug') * ss(.80, .86, y); t.fill(m * t.edge((.64 - t.noise(17, 2, 9)) * .06), '#5f9a2a')
    t.fill(t.at('throat') * ss(.03, -.03, z - np.interp(y, [.1, .26, .45, .62, .76], [.34, .50, .58, .60, .62]) + .06), '#c42878')
    c = t.at('cherry'); t.fill(c * t.edge(np.abs(np.abs(x) - .52) - .03) * (np.hypot(y - .915, z + .19) < .40) * 0, '#ffe0a0'); e = t.at('cream'); rr = np.hypot(y - .915, z + .19); t.fill(e * (np.mod(np.arctan2(y - .915, z + .19) / TAU * 10, 1) < .5), '#ffc23a'); h = t.at('hornin'); M = look((0, .22, 1)); q = (t.P - (0, 1.895, -.03)) @ M; g = np.hypot(q[:, 0], q[:, 2]); t.fill(h * (np.abs(np.mod(np.arctan2(q[:, 0], q[:, 2]) * 8 / TAU, 1) - .5) < .22 * ss(.36, .08, g) + .04), '#ff8a2a'); t.fill(h * t.edge(g - .085), '#7a1f3a')


@f.over
def ink(t):
    x, y, z = t.P.T; r = np.hypot(x, y - 1.065); v = t.at('vinyl')
    for k in (.135, .165, .195, .225, .255): t.fill(v * t.line(r - k, .0030), '#7a68c0')
    t.fill(v * (np.abs(np.mod(np.arctan2(x, y - 1.065) * 2 / TAU + .12, 1) - .5) < .055) * (r < .285) * .55, '#b8a8f0')
    def spiral(cv):                                                                                                              # the label: a snail shell
        th = np.linspace(0, 4.6 * np.pi, 46); cv.brush([(np.cos(q) * (2 + q * 2.35), np.sin(q) * (2 + q * 2.35)) for q in th], 3.4, '#5a1430', taper=(0, .2))
    t.decal((0, 1.065, .19), (0, 0, 1), .20, spiral, on='label', depth=.06)
    rng = np.random.default_rng(2); s, d, q = t.along([(px, py, .125) for px, py in P]); L = s.max(); ne = t.at('neon')                                                # bubbles in the tube
    for i in range(38): e = rng.uniform(.02, .98) * L; w = rng.uniform(-1.0, 1.0); rr = rng.uniform(.006, .017); t.fill(ne * t.edge(np.hypot(s - e, np.arctan2(np.sin(q - w - np.pi / 2), np.cos(q - w - np.pi / 2)) * .052) - rr), '#fff8d0')
    for yy in np.linspace(.20, .74, 8): t.stroke([(-.15, yy + .01, .60 + .06 * (yy < .3) * -1), (-.06, yy - .012, .73), (.06, yy - .012, .73), (.15, yy + .01, .60)], .0050, '#94145a', on='throat', depth=.4)
    t.spots(34, (.006, .014), '#f2ffa0', on='foot', seed=5); t.stroke([(-.10, .800, .84), (-.135, .785, .80), (-.150, .752, .77)], .006, '#3f7a2c', on='slug'); t.stroke([(.12, .835, .83), (.165, .82, .78), (.185, .79, .74)], .006, '#3f7a2c', on='slug')
    for e in (-1, 1): t.stroke([(e * .02, .862, .81), (e * .075, .872, .79), (e * .120, .862, .755)], .0065, '#3f7a2c', on='slug')
    for p in ([(-.30, 1.36, .10), (-.22, 1.42, .11), (-.12, 1.47, .11)], [(.44, .50, .11), (.455, .60, .11)], [(-.46, .80, .11), (-.45, .90, .11)]): t.stroke(p, .006, '#ffe0a0', on='cherry')
    t.fill(t.at('cream') * t.line(np.hypot(y - .915, z + .19) - .245, .005), INK)


# ---- moves
SW = [(['stalkL', 'tipL'], 3.2, .22, .8), (['stalkR', 'tipR'], 3.0, .22, .8), (['quiff'], 3.6, .25, .7)]


def horn_(p, k, big=1.):                                                                                                          # 0 in the box, 1 out
    k = max(k, 0.); s = max(.02, k * big); p.size('horn', s); p.move('horn', y=-.36 * (1 - min(k, 1.)) - .0)


def ooze(p, u, amp=1.):                                                                                                           # the sole: a wave of small steps
    for i in range(4): z, y, on = stride(u, .35 * amp, .045 * amp, .58, i * .27); p.move('foot%d' % i, z=z, y=y)


def neck(p, up=0., fwd=0., side=0.):                                                                                              # longer or shorter neck
    p.move('neck1', y=up * .45, z=fwd * .4, x=side * .4); p.move('head', y=up * .55, z=fwd * .6, x=side * .6)


def idle(p, t, u):
    horn_(p, 0); p.squash('body', 1 + .015 * wave(u, 1)); neck(p, .02 * wave(u, 1, .1)); p.rot('neck0', 3 * wave(u, 1, .2)); p.rot('head', 2 * wave(u, 1, .3), 12 * wave(u, 1), 5 * wave(u, 1, .2)); p.rot('stalkL', 0, 0, 5 * wave(u, 1, .4)); p.rot('stalkR', 0, 0, 5 * wave(u, 1, .1)); p.rot('lid*'[:3] + 'L', 60 * bump(u, .6, .68)); p.rot('lidR', 60 * bump(u, .61, .69)); p.rot('jaw', 5 * bump(u, .1, .4)); p.rot('disc', 0, 0, 0)


f.clip('idle', 2.6, loop=True, fn=idle, follow=SW)


def move(p, t, u):
    horn_(p, 0); ooze(p, u); p.move('body', z=.02 * wave(u, 1), y=.012 * wave(u, 1, .3)); p.rot('box', 2.5 * wave(u, 1, .1)); neck(p, .03 * wave(u, 1), .05 + .05 * wave(u, 1, .2)); p.rot('neck0', 6 + 4 * wave(u, 1, .1)); p.rot('head', -6 + 4 * wave(u, 1, .4))


f.clip('move', .5, loop=True, fn=move, follow=SW)


def groove(p, u, k=1.):                                                                                                           # two beats a loop; box, bulbs, horn and neck dance
    b = abs(np.sin(TAU * u)); s = np.sin(TAU * u); p.squash('body', 1 + .05 * k * (b - .5)); p.rot('box', 0, 0, 5 * k * s); p.move('box', y=.05 * k * b); p.rot('disc', 0, 0, -360 * u); p.rot('arm', 0, 0, 3 * wave(u, 4)); p.size('bulbA', 1 + .035 * k * np.sign(s) * min(1, abs(s) * 3)); p.size('bulbB', 1 - .035 * k * np.sign(s) * min(1, abs(s) * 3))
    horn_(p, k, 1 + .10 * (b - .5)); p.rot('horn', 0, 0, -9 * k * s); p.rot('horn1', -10 * k * b, 14 * k * s, 0); neck(p, (.20 + .06 * b) * k, .03 * k, .11 * k * s); p.rot('neck0', -4 * k, 0, 9 * k * s); p.rot('head', (-16 + 10 * b) * k, 10 * k * s, -20 * k * s); p.rot('jaw', (12 + 16 * abs(np.sin(TAU * u * 2 + .5))) * k); p.rot('lidL', 52 * k); p.rot('lidR', 34 * k); p.rot('stalkL', 0, 0, 14 * k * s); p.rot('stalkR', 0, 0, 14 * k * s)
    for i in range(4): p.move('foot%d' % i, x=.03 * k * np.sin(TAU * u + i * 1.4))


f.clip('play', 1.2, loop=True, fn=lambda p, t, u: groove(p, u), events=[(.02, 'beat'), (.62, 'beat')], follow=SW)


def home(p, k, peek=0.):                                                                                                          # k 0 outside .. 1 inside the box; peek = eyes on their stalks in the door
    if k <= 0: return
    p.move('body', y=-.255 * k, z=0); W0 = {b: p.where(b) for b in ('neck0', 'neck1', 'head')}; T_ = dict(neck0=V3(0, .10, -.26), neck1=V3(0, .12, -.18), head=V3(0, .10, -.10))
    s = 1 - .42 * k; p.size('neck0', s)
    for b in ('neck0', 'neck1', 'head'): put(p, b, W0[b] + (T_[b] - W0[b]) * k)
    p.rot('stalkL', 62 * k, 0, 4 * k); p.rot('stalkR', 62 * k, 0, -4 * k); [p.rot(b + e, -58 * k) for b in ('eye', 'lid', 'low') for e in 'LR']; p.move('tipL', y=(.06 + .20 * peek) * k); p.move('tipR', y=(.06 + .20 * peek) * k); p.size('quiff', 1 - .55 * k); p.size('tipL', 1 + .42 * k); p.rot('lidL', -26 * k); p.rot('lidR', -26 * k); p.size('tipR', 1 + .5 * k)
    for i, z in enumerate((-.32, -.25, -.18, -.10)): p.move('foot%d' % i, z=(z - FZ[i]) * k, y=-.02 * k); p.size('foot%d' % i, 1 - .30 * k, 1 - .80 * k, 1 - .70 * k)


def hide(p, t, u):
    k = key(t, (0, 0), (.10, -.10, 'out'), (.34, 1, 'in')); horn_(p, 1 - ramp(t, 0, .2) if t < .2 else 0); home(p, max(k, 0)); neck(p, .10 * max(-k, 0) * 5); q = bump(t, .30, .5); p.squash('box', 1 - .10 * q); p.rot('jaw', 24 * bump(t, 0, .3)); p.rot('box', 0, 0, 5 * bump(t, .32, .6) * np.sin(t * 40))


f.clip('hide', .6, fn=hide, events=dict(land=.34), follow=SW[2:])


def hidden(p, t, u):                                                                                                              # two eyes in the door look left, right; the box shivers
    horn_(p, 0); home(p, 1, key(u, (0, 0), (.12, 0), (.24, 1, 'back'), (.80, 1), (.86, 0), (1, 0))); a = key(u, (0, 0), (.2, -1), (.42, -1), (.55, 1), (.8, 1), (1, 0)); p.rot('eyeL', 0, 26 * a); p.rot('eyeR', 0, 26 * a); p.rot('lidL', 50 * bump(u, .44, .52)); p.rot('lidR', 50 * bump(u, .44, .52)); p.rot('box', 0, 0, .8 * np.sin(u * TAU * 12) * bump(u, .5, 1.)); p.rot('disc', 0, 0, 0)


f.clip('hidden', 2., loop=True, fn=hidden)


def out(p, t, u):
    k = key(t, (0, 1), (.18, 1.0), (.42, -.06, 'out'), (.6, 0)); horn_(p, 0); p.squash('box', 1 - .08 * bump(t, .02, .22)); home(p, max(k, 0), 1 - ramp(t, 0, .2)); neck(p, max(-k, 0) * 1.2 + .10 * bump(t, .35, .7)); p.rot('head', -8 * bump(t, .3, .7)); p.rot('jaw', 16 * bump(t, .3, .7))


f.clip('out', .7, fn=out, events=dict(open=.22), follow=SW)


def rear(p, k, b, t):                                                                                                             # the pose at the end of the tell
    horn_(p, k, 1 + .42 * k); p.rot('horn', -8 * k + 1.5 * b * np.sin(t * 57), 0, 1.5 * b * np.sin(t * 63)); p.rot('horn1', 10 * k); p.rot('body', -9 * k); p.move('body', z=-.05 * k); p.rot('box', -5 * k); neck(p, -.13 * k, -.12 * k); p.rot('neck0', -16 * k); p.rot('head', 22 * k, 0, 2 * b * np.sin(t * 60)); p.rot('jaw', 6 * k); p.size('jaw', 1 + .15 * k); p.rot('arm', 0, 0, 148 * k + 4 * b * np.sin(t * 50)); p.move('arm', z=.05 * k, x=.03 * k, y=.02 * k); p.size('arm', 1 + .55 * k)
    p.rot('stalkL', -10 * k, 0, 30 * k); p.rot('stalkR', -10 * k, 0, -30 * k); p.rot('lidL', -40 * k); p.rot('lidR', -40 * k); p.size('eyeL', 1 + .10 * k); p.size('eyeR', 1 + .10 * k); p.move('foot3', z=-.06 * k)


def tell(p, t, u):
    k = key(t, (0, 0), (.14, -.10, 'out'), (.50, 1, 'back'), (.80, 1)); b = ramp(t, .45, .6) * (1 - ramp(t, .70, .80)); rear(p, max(k, 0), b, t); neck(p, .12 * max(-k, 0) * 5); p.rot('disc', 0, 0, -200 * ramp(t, 0, .5))


f.clip('tell_shriek', .8, fn=tell, events=dict(open=.35), follow=SW)


def shriek(p, t, u):                                                                                                              # the needle across the grooves; everything that is loose flies forward
    k = key(t, (0, 1), (.10, 0, 'in')); s = key(t, (.02, 0), (.12, 1, 'out'), (.45, .85), (.85, 0)); n = np.sin(t * 75) * bump(t, .08, .62); rear(p, k, 0, t); q = 1 - k
    p.rot('disc', 0, 0, 160 * key(t, (.05, 0), (.20, 1, 'out')) - 200 + 200 * ramp(t, .5, 1.)); p.rot('arm', 0, 0, (-16 * s + 5 * n) * q); p.size('arm', 1 + .3 * s * q); p.rot('body', 3 * s); p.move('body', z=.05 * s, y=.03 * s); p.rot('box', 9 * s, 0, 2.5 * n); p.move('foot3', z=.06 * s)
    if k <= 0: p.size('horn', 1. / .02); p.move('horn', y=.36); p.size('horn', max(.02, s * (1.45 + .10 * n))); p.move('horn', y=-.36 * (1 - min(1, s * 1.3)))
    p.rot('horn', 14 * s * q, 0, 6 * n); p.rot('horn1', 12 * s * q); neck(p, .10 * s, .22 * s); p.rot('head', -20 * s, 0, 7 * n); p.rot('jaw', 40 * s); p.rot('lidL', -40 * s + 12 * n); p.rot('lidR', -40 * s - 12 * n); p.rot('stalkL', -26 * s, 0, 14 * s + 8 * n); p.rot('stalkR', -26 * s, 0, -14 * s + 8 * n); p.rot('quiff', -24 * s)


f.clip('do_shriek', 1., fn=shriek, events=dict(strike=.10), follow=SW)


def spawn(p, t, u):                                                                                                               # the box falls down; then somebody seems to be at home
    y = key(t, (0, 1.7), (.26, 0, 'in'), (.36, .10, 'out'), (.46, 0, 'in')); k = key(t, (0, 1), (.70, 1), (.95, -.08, 'out'), (1.15, 0)); horn_(p, 0); home(p, max(k, 0), bump(t, .5, .9)); p.move('body', y=y); q = bump(t, .24, .36) + .6 * bump(t, .45, .58); p.squash('box', 1 - .14 * q); p.rot('box', 0, 0, 7 * bump(t, .26, .5)); neck(p, max(-k, 0) * 1.4); p.rot('jaw', 14 * bump(t, .8, 1.2))
    for i in range(4): p.move('foot%d' % i, y=y)


f.clip('spawn', 1.2, fn=spawn, events=dict(land=.26, open=.78), floor=None)


def hurt(p, t, u): k = bump(u, -.3, 1.); horn_(p, 0); neck(p, -.12 * k, -.14 * k, .05 * k); p.rot('neck0', -10 * k); p.rot('head', -14 * k, 14 * k, 18 * k); p.rot('jaw', 30 * k); p.rot('lidL', 60 * k); p.rot('lidR', -40 * k); p.rot('box', -5 * k, 0, 4 * k); p.rot('stalkL', -8 * k, 0, 12 * k); p.rot('stalkR', -8 * k, 0, 16 * k)       # noqa: E704


f.clip('hurt', .3, fn=hurt, follow=SW)


def stun(p, t, u):                                                                                                                # the record hangs, the head goes round
    c, s = np.cos(TAU * u), np.sin(TAU * u); horn_(p, 1., .62); p.rot('horn', 0, 0, 16 * s); p.rot('horn1', 46 + 8 * c, 0, 0); neck(p, -.05 + .03 * c, .02 * c, .10 * s); p.rot('neck0', 6 + 6 * c, 0, 10 * s); p.rot('head', 14 + 10 * c, 0, 14 * s); p.rot('jaw', 22); p.rot('lidL', 34); p.rot('lidR', 10); p.rot('disc', 0, 0, 24 * abs(np.sin(TAU * u * 3))); p.rot('arm', 0, 0, 14 * abs(np.sin(TAU * u * 3))); p.rot('box', 0, 0, 3 * s); p.rot('eyeL', 24 * c, 24 * s); p.rot('eyeR', 24 * s, 24 * c); p.rot('stalkL', 20 * c, 0, 16 * s + 14); p.rot('stalkR', 20 * s, 0, 16 * c - 14)


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # combs the pompadour with one eye, then a wink
    k = key(t, (0, 0), (.22, 1, 'back'), (.95, 1), (1.2, 0)); c = key(t, (.22, 0), (.42, 1), (.52, 0), (.72, 1), (.82, .4), (1.2, 0)); horn_(p, 0); neck(p, .10 * k, -.03 * k); p.rot('neck0', -6 * k); p.rot('head', -10 * k, -16 * k, 10 * k); p.rot('box', 0, 0, -4 * k); p.move('tipR', x=-.10 * k, y=.14 * k); p.rot('stalkR', -10 - 34 * c if k > .5 else -10 * k, 0, 46 * k); p.rot('eyeR', 20 * c); p.rot('lidR', 40 * k); p.rot('lidL', 90 * bump(t, .86, 1.16) - 14 * k); p.rot('jaw', 12 * bump(t, .8, 1.3)); p.rot('quiff', -10 * c)
    p.rot('disc', 0, 0, -360 * ramp(t, .1, 1.3))


f.clip('taunt', 1.4, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # scratch, wrong speed, and the box goes over on its side
    a = key(t, (0, 0), (.14, 1, 'out'), (.42, .5)); b = key(t, (.36, 0), (.82, 1, 'in'), (.92, .94, 'out'), (1.02, 1, 'in')); horn_(p, key(t, (0, 0), (.2, 1, 'back'), (1.4, 1)), .9); p.rot('horn', 0, 0, 10 * a - 20 * b); p.rot('horn1', 20 * a + 40 * b); p.rot('disc', 0, 0, 240 * ramp(t, 0, .5)); p.rot('arm', 0, 0, 60 * a + 40 * b); p.rot('box', -8 * a, 0, -86 * b); p.move('box', x=.42 * b, y=.24 * b)
    neck(p, .26 * a - .30 * b, .04 * a + .14 * b, -.16 * b); p.rot('neck0', -14 * a + 58 * b, 0, 10 * b); p.rot('head', -20 * a - 38 * b, 0, 34 * b); p.rot('jaw', 40 * a - 8 * b); p.rot('lidL', -40 * a + 110 * b); p.rot('lidR', -40 * a + 70 * b); p.rot('stalkL', 40 * b, 0, 50 * b); p.rot('stalkR', 30 * b, 0, -46 * b)
    for i in range(4): p.size('foot%d' % i, 1 + .10 * b, 1 - .35 * b, 1)


f.clip('die', 1.4, fn=die, events=dict(land=.82), follow=SW)

f.hit('box', 'box', (1.16, 1.26, .72), (0, .60, 0), 'armor'); f.hit('neck1', 'capsule', (.20, .52), (0, .02, .0), 'weak'); f.hit('head', 'sphere', .27, (0, .16, .07)); f.hit('tipL', 'sphere', .14, (-.035, .11, .02)); f.hit('tipR', 'sphere', .14, (.035, .11, .02)); f.hit('body', 'box', (.76, .30, 1.60), (0, -.05, -.06)); f.hit('horn1', 'sphere', .36, (0, .14, .42), 'armor')
f.point('mouth', 'head', (0, .72, .90), model=True); f.point('horn', 'horn1', (0, 1.95, .24), model=True); f.point('neck', 'neck1', (0, .48, .70), model=True); f.point('needle', 'arm', (.105, .955, .19), model=True)

if __name__ == '__main__': f.main()
