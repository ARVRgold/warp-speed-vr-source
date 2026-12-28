"""NIGIRI: one bite of salmon sushi with the honor of a great house. Salmon hood and cape, seaweed mask and belt, crab-stick arms, two chopsticks with lemon guards. Proud, tiny, precise. Hit: the eyes go round, the honor is hurt more than the rice."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from foes._f2a import *                                                                                                           # noqa: F401,F403
import numpy as np

f = Foe('nigiri', 'NIGIRI', 'Small rice. Big sword. Bigger ego.', floor=2, size=1.1, radius=.30, height=1.12, tex=1024, pen=.0044, accent='#ff6a2a', stats=dict(hp=72, speed=3.4), stride=1.05, aim='body', aimLimit=(50, 20), outline=.8, pitch=6)
SH, EL, HA = np.array([-.180, .635, .0]), np.array([-.290, .520, -.02]), np.array([-.370, .400, .04])                             # shoulder, elbow, hand (left)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .36, 0)); f.bone('body', 'hips', (0, .50, 0)); f.bone('head', 'body', (0, .70, 0)); f.bone('knot', 'head', (0, .955, -.055)); f.bone('knot1', 'knot', (0, 1.03, -.075))
f.bone('cape', 'body', (0, .70, -.175)); f.bone('cape1', 'cape', (0, .50, -.205)); f.bone('cape2', 'cape1', (0, .33, -.250)); f.bone('sash', 'hips', (.09, .445, .135)); f.bone('sash1', 'sash', (.115, .35, .165))
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = np.array([-s, 1, 1]); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('sword' + S_, 'hand' + S_, HA * m); f.bone('brow' + S_, 'head', (s * .070, .835, .150))
    f.bone('leg' + S_, 'hips', (s * .085, .345, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .092, .195, .020)); f.bone('foot' + S_, 'shin' + S_, (s * .095, .050, -.010))

# ---- rice: a pressed block that stands up
sq = lambda w, d, e=3.2, n=36: [(np.sign(np.cos(a)) * abs(np.cos(a)) ** (2 / e) * w, np.sign(np.sin(a)) * abs(np.sin(a)) ** (2 / e) * d) for a in np.linspace(0, TAU, n, endpoint=False)]                                          # noqa: E731
S = Sculpt(res=.0078, zone='rice', bone='body')
S.add(box((0, .615, 0), (.202, .318, .152), .13)).add(ell((0, .48, .012), (.204, .20, .158)), .03)
S.disp(lambda P: .010 * (noise(P * (1, 1.6, 1), 30, 1, 3) - .5) + .006 * (noise(P, 11, 1, 8) - .5))
S.add(extrude((0, .455, .006), sq(.226, .176), .043, .010, (-90, 0, 0)), .003, 'nori').add(extrude((0, .672, .010), sq(.219, .170), .046, .010, (-90, 0, 0)), .003, 'nori')
f.sculpt('loaf', S, tris=1500, weights=lambda V: (lambda h, a: dict(hips=1 - h, body=h * (1 - a), head=h * a))(ss(.38, .54, V[:, 1]), ss(.58, .76, V[:, 1])), maxedge=.085)

# ---- salmon: a thick slice laid over head and back, a hood with a peak in front and a swallowtail behind
def drape():
    """The slice as rings of a rounded slab along its spine, sides hanging down, front edge in a peak, a notch in the tail."""
    sp = spline(np.array([(.275, .905), (.215, .952), (.11, .985), (-.03, .990), (-.145, .920), (-.200, .745), (-.215, .54), (-.255, .35), (-.345, .185)]), 120); n, m = 16, 19; a = np.arange(n) / n * TAU; c = np.sign(np.cos(a)) * abs(np.cos(a)) ** .75; e = np.sign(np.sin(a)) * abs(np.sin(a)) ** .75; V = []
    for u in np.linspace(0, 1, m):
        U = np.clip(u + .055 * (1 - u) ** 3 * c ** 2 - .19 * u ** 4 * (1 - abs(c)) ** 1.2, 0, 1); k = U * 119; i = np.minimum(k.astype(int), 118); f = (k - i)[:, None]; q = sp[i] * (1 - f) + sp[i + 1] * f; d = sp[i + 1] - sp[i]; d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], 1)
        w = np.interp(u, [0, .08, .3, .6, .85, 1], [.175, .215, .250, .245, .205, .165]); t = np.interp(u, [0, .06, .35, .85, 1], [.008, .026, .036, .026, .008]); dr = np.interp(u, [0, .25, .5, .8, 1], [.040, .085, .080, .045, .020]) * abs(c) ** 2.2; y = q + nn * (e * t + dr)[:, None]; V.append(np.stack([c * w, y[:, 1], y[:, 0]], 1))
    V = np.concatenate(V); j = np.arange(n); jn = (j + 1) % n; F = []
    for k in range(m - 1): F += [np.stack([k * n + j, k * n + jn, k * n + n + jn], 1), np.stack([k * n + j, k * n + n + jn, k * n + n + j], 1)]
    for o in (0, (m - 1) * n):
        g = [[o + x, o + x + 1, o + (n - x - 1) % n] for x in range(n // 2 - 1)] + [[o + x, o + (n - x - 1) % n, o + (n - x) % n] for x in range(1, n // 2)]; g = np.array(g); F.append(g[:, ::-1] if o == 0 else g)
    M = Mesh(V, np.concatenate(F)); q = V[M.F]; vol = np.einsum('ij,ij->i', np.cross(q[:, 0], q[:, 1]), q[:, 2]).sum(); return M if vol > 0 else Mesh(V, M.F[:, ::-1])


def slab(V):
    y, z = V[:, 1], V[:, 2]; b = ss(-.04, -.12, z); h = 1 - b * ss(.82, .68, y); r = 1 - h; c1 = ss(.60, .44, y); c2 = ss(.42, .27, y); return dict(head=h, cape=r * (1 - c1), cape1=r * c1 * (1 - c2), cape2=r * c1 * c2)


f.add('salmon', drape(), 'salmon', slab, wobble=lambda V: .5 * ss(.6, .3, V[:, 1]), line=1.)
f.add('ginger', merge(*[horn((np.sin(a) * .012, .985, -.055 + np.cos(a) * .012), (np.sin(a) * w, 1.060 + h, -.055 + np.cos(a) * w * .9), .044, (np.sin(a) * .035, .010, np.cos(a) * .035), 6, 5, .32, .5, up=(-np.cos(a), 0, np.sin(a))) for a, w, h in [(k / 5 * TAU + .3, .085, .055) for k in range(5)] + [(k / 3 * TAU, .035, .105) for k in range(3)]]), 'ginger', Chain(['knot', 'knot1'], (0, 1.13, -.08)), wobble=.5, line=.8)
f.add('tie', ring((0, .992, -.057), .034, .013, 9, 5, (6, 0, 0)), 'nori2', 'knot', line=.7)
f.add('roe', same([globe((np.sin(a) * .068, 1.030 + .004 * np.sin(a * 3), -.045 + np.cos(a) * .064), .031, 7, 5) for a in np.arange(7) / 7 * TAU]), 'roe', 'knot', line=.7, dens=1.2, glow=.75)

# ---- face: narrow eyes between hood and mask, brows cut from seaweed
for s, S_ in ((-1, 'L'), (1, 'R')): f.eye('eye' + S_, (s * .076, .782, .122), .061, 'head', deg=(0, 10 * s, 0), flat=.70, iris='#ff5a1f', pupil=.34, irisr=.60, lid='#1f4a38', lidopen=19, low='#1f4a38', lowopen=20, lidtilt=20 * s, both=False, n=12, dens=1.7, glow=.45)
clean_eyes(f); fat_lids(f, 1.03)
f.add('browL', solid(plate([(-.066, .010), (-.030, .026), (.022, .008), (.050, -.024), (.046, -.036), (.010, -.014), (-.034, .000), (-.060, -.006)], .024, .006).at((-.078, .846, .176), (-10, -16, 0))), 'nori2', 'browL', line=.8, contact=.6); f.mirror('browL')

# ---- shoulders: two dabs of wasabi; crab-stick arms; fists of rice
S = Sculpt(res=.0065, zone='wasabi', bone='armL'); S.add(ell(SH + (-.022, .030, 0), (.075, .052, .072), (0, 0, 18))).add(ell(SH + (-.026, .072, .004), (.050, .036, .048)), .012).add(cone(SH + (-.026, .092, .004), SH + (-.012, .140, -.012), .027, .008), .012)
f.sculpt('wasabiL', S, tris=260, weights='armL', contact=0)
f.add('armL', pipe([SH + (.03, 0, 0), SH, EL, HA + (.008, .012, -.006)], [.043, .043, .038, .035], 8, 9), 'crab', Chain(['armL', 'foreL', 'handL'], tuple(HA + (-.05, -.08, .04)), .8), line=.9)
S = Sculpt(res=.0065, zone='rice', bone='handL'); S.add(ell(HA, (.053, .050, .058))).add(ell(HA + (.030, .024, .022), (.024, .020, .032)), .010); S.disp(lambda P: .007 * (noise(P * (1, 1.6, 1), 34, 1, 5) - .5))
f.sculpt('fistL', S, tris=230, weights='handL', contact=0); f.mirror('wasabiL', 'armL', 'fistL')

# ---- chopsticks: lacquer, gold band, a slice of lemon as guard. They lie along +z in the bind pose
stick = merge(pipe([HA + (0, 0, z) for z in (-.150, -.05, .10)], [.0175, .0185, .0180], 4, 3, smooth=False, cap='flat').zoned('nori2'), pipe([HA + (0, 0, z) for z in (.10, .125)], .0215, 6, 2, cap='flat').zoned('gold'), pipe([HA + (0, 0, z) for z in (.125, .40, .70)], [.0180, .0135, .0065], 4, 6, smooth=False).zoned('lacquer'), pipe([HA + (0, 0, z) for z in (.40, .425)], .0165, 5, 2, cap='flat').zoned('gold'))
f.add('stickL', stick, 'lacquer', 'swordL', line=.8, dens=1.25)
f.add('lemonL', turned([(0, -.011), (.055, -.011), (.066, -.006), (.066, .006), (.055, .011), (0, .011)], 14, edge=80).at(HA + (0, 0, .088), (90, 0, 0)), 'lemon', 'swordL', line=.8, dens=1.3); f.mirror('stickL', 'lemonL')

# ---- legs in seaweed, split-toe socks, the ends of the belt
f.add('legL', pipe([(-.085, .38, 0), (-.090, .28, .012), (-.092, .195, .020), (-.095, .06, -.010)], [.055, .044, .031, .026], 7, 8), 'nori', lambda V: (lambda a, b: dict(hips=1 - a, legL=a * (1 - b), shinL=b))(ss(.37, .32, V[:, 1]), ss(.215, .175, V[:, 1])), contact=.5, line=.8)
S = Sculpt(res=.0062, zone='sock', bone='footL'); S.add(cone((-.095, .070, -.012), (-.095, .040, -.010), .032, .036)).add(cone((-.098, .034, .0), (-.116, .025, .088), .036, .027), .02).add(cone((-.090, .034, .02), (-.066, .025, .082), .030, .021), .008).keep(plane((0, -1, 0), 0), .004)
f.sculpt('sockL', S, tris=240, weights='footL'); f.mirror('legL', 'sockL')
f.add('bow', merge(ell_ := globe((.085, .455, .182), (.034, .036, .026), 8, 6)), 'nori2', 'hips', line=.8)
f.add('sash', [solid(pipe([(.085, .450, .182), (.115 + dx, .385, .196), (.105 + dx * 1.5, .29, .195), (.130 + dx * 2.2, .205 + dy, .205)], [.018, .028, .030, .034], 5, 6, flat=.26, up=(1, 0, 0), cap='flat')) for dx, dy in ((0, 0), (-.045, .03))], 'nori2', Chain(['sash', 'sash1'], (.12, .20, .19)), wobble=.8, line=.7)

# ---- colors
f.coat('rice', '#fffaf2', shade='#a9a4d8', shine=.12, light=.3, dots=.75, grime=0, scuff=0, crease=0, line=.9); f.coat('salmon', '#ff7a3c', shade='#c92a2c', hi='#ffd2a8', shine=.45, light=.7, dots=.8, grime=0, scuff=0, crease=.3); f.coat('nori', '#1f4a38', shade='#0d231f', hi='#4d8a5c', shine=.14, light=.5, grime=0, scuff=0); f.coat('nori2', '#1f4a38', shade='#0d231f', hi='#4d8a5c', shine=.25, light=.4, grime=0, scuff=0)
f.coat('ginger', '#ff9dbd', shade='#d43d78', shine=.35, light=.6, grime=0, scuff=0, ao=.5); f.coat('roe', '#ff6a1a', shade='#e0261a', hi='#ffe08a', shine=.9, glow=.6, grime=0, scuff=0, light=.8); f.coat('wasabi', '#a5d63f', shade='#4a8a24', shine=.4, light=.8, grime=0, scuff=0); f.coat('crab', '#ff4a30', shade='#c41f2c', shine=.35, light=.6, grime=0, scuff=0); f.coat('lacquer', '#e2202a', shade='#7a0a26', hi='#ffb0a0', shine=.8, light=.6, grime=0, scuff=.1); f.coat('gold', '#ffcb45', shade='#b8691a', shine=.8, grime=0); f.coat('lemon', '#ffe23a', shade='#d99a14', shine=.3, light=.2, grime=0, scuff=0); f.coat('sock', '#fff3e0', shade='#a9a4d8', light=.2, dots=.3, grime=.3, scuff=0)
for z in ('lidL', 'lidR', 'lowL', 'lowR'): f.coat(z, '#1f4a38', shade='#0d231f', shine=.2, light=.2, ao=.3, crease=0, scuff=0, grime=0)


@f.under
def flesh(t):
    x, y, z = t.P.T; c = np.mod(y * .75 - z * .6 + np.abs(x) * .55 + .006 * (t.noise(9, 2, 3) - .5), .088) - .044; m = t.at('salmon'); t.fill(m * t.line(c, .0085), '#ffe2c8'); t.fill(m * t.line(c - .015, .0022), '#ffb385'); t.fill(m * t.line(c + .015, .0022), '#ffb385')
    n = t.at('nori', 'nori2'); t.fill(n * ss(.60, .64, noise(t.P * (1, 2.6, 1), 26, 2, 7)), '#2a5f42'); t.fill(n * ss(.76, .79, noise(t.P * (1, 2.6, 1), 40, 2, 17)), '#4d8a5c')
    a = t.at('crab'); q = (t.P - SH) @ np.array([0, .2, 1.]); w = ss(.004, -.004, t.N[:, 1] * .8 + t.N[:, 0] * -.45 + .38); t.fill(a * w, '#ffb8a0')
    L = (t.P - HA - (0, 0, .088)); r = np.hypot(L[:, 0], L[:, 1]); an = np.arctan2(L[:, 1], L[:, 0]); k = t.at('lemon') * (np.abs(t.N[:, 2]) > .6); t.fill(k * t.edge(r - .056), '#fffbe0'); seg = np.abs(np.mod(an / TAU * 8, 1) - .5) * TAU / 8 * r; t.fill(k * t.edge(r - .050) * t.edge(-(r - .008)) * t.edge(.0032 - (TAU / 16 * r - seg)), '#ffe23a')
    _ = q


@f.over
def print_(t):
    sockets(t, 'rice')
    t.fur('rice', .024, .021, ['#ffffff', '#c3bde6', '#d9d4f0'], .0058, flow=lambda P: np.stack([np.sin(P[:, 1] * 90 + P[:, 0] * 40), np.cos(P[:, 0] * 70 + P[:, 2] * 50), np.sin(P[:, 0] * 60)], 1), curl=.1, open_=.2, seed=4)
    for s in (-1, 1): t.stroke([(s * .10, .965, .13), (s * .13, .97, .04), (s * .145, .94, -.06)], .009, '#fff2e0', taper=(.3, .5), on='salmon', depth=6)
    t.stroke([(-.17, .80, -.21), (-.18, .68, -.235), (-.17, .55, -.24)], .008, '#fff2e0', on='salmon', depth=6)

    def crest(cv):                                                                                                                # house sign on the belt: a fish that looks down on you
        cv.put(cv.mask(ellipse((0, 0), 46)), '#ffcb45'); cv.put(cv.mask(ellipse((0, 0), 38)), '#c81f2c'); cv.shape([(-28, 0), (-8, 15), (14, 8), (30, 18, 1), (25, 0), (30, -18, 1), (14, -8), (-8, -15)], '#fff3d6', 0); cv.put(cv.mask(ellipse((-15, 4), 4)))
    t.decal((-.045, .455, .165), (0, 0, 1), .080, crest, on='nori', depth=.05)
    for y in (.413, .497, .628, .716): t.stroke([(np.cos(a) * .22, y, np.sin(a) * .17) for a in np.linspace(.35, np.pi - .35, 9)], .0016, '#8fc47a', taper=(.1, .1), on='nori', depth=14)
    for q in np.linspace(.15, .85, 7): p = SH + (HA - SH) * q; t.stroke([p + (-.05, .03, -.03), p + (-.02, .05, .0), p + (.0, .03, .04)], .0022, '#ff9d80', on='crab', depth=12)


# ---- the duelist's rig: where the hands are and where the swords point, in the space of the body
V6 = lambda *v: np.array(v, float)                                                                                                # noqa: E731
IL, IR = V6(-.345, .455, -.03, -.72, .22, -.66), V6(.255, .485, .215, -.16, .90, .40)                                             # idle: one behind, one between you and it


def arms(p, L, R):
    for S_, s, h in (('L', -1, L), ('R', 1, R)):
        p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, p.where('body', h[:3]), (s * .7, -.6, -.5), flat=False); A = p.world()[0][p.sk.i('body')]; u, _, v = np.linalg.svd(A); w = u @ v @ (h[3:] / np.linalg.norm(h[3:])); p.face('sword' + S_, look(w, (0, 1, 0)) @ look((0, 0, 1), (0, 1, 0)).T)
    return p


def feet(p, L=(-.105, 0, -.075, -14, 0), R=(.105, 0, .085, 10, 0)):
    """Feet stay where they are told: x, y, z, yaw, pitch (+ = on the toes)."""
    for S_, q in (('L', L), ('R', R)):
        x, y, z, yw, pt = q; i = p.sk.i('foot' + S_); p.c[i, :2] += (pt, yw); a = np.radians(pt); p.ik('leg' + S_, 'shin' + S_, 'foot' + S_, (x, .050 + y + .075 * max(0, np.sin(a)), z - .02 * np.sin(a)), (0, 0, 1))
    return p


SW = [(['cape', 'cape1', 'cape2'], 2.6, .32, .8), (['sash', 'sash1'], 2.4, .22), (['knot', 'knot1'], 3.6, .25)]
STAND = 'hips y-.035 ry16; body rx-3; head ry-14 rx-6'
f.clip('idle', 1.8, loop=True, keys={0: STAND}, fn=lambda p, t, u: arms(feet(p.move('hips', y=-.008 * wave(u, 1)).squash('body', 1 + .018 * wave(u, 1)).rot('head', 0, 0, 2 * wave(u, 1, .2)).rot('lidL', 40 * bump(u, .66, .74)).rot('lidR', 40 * bump(u, .66, .74)).rot('browL', 0, 0, -10 * bump(u, .1, .5))), IL + (0, .010 * wave(u), 0, 0, .06 * wave(u, 1, .1), 0), IR + (0, .012 * wave(u, 1, .1), 0, .10 * wave(u, 1, .0), 0, 0)), follow=SW)


def run(p, t, u):
    """Tip-toe sprint: the body hangs still in the air, only the feet are busy; swords trail like wings."""
    q = []
    for ph in (0., .5): z, y, on = stride(u, 1.05, .16, .42, ph); q.append((z, y, 34 if on else 34 + 40 * np.sin(np.pi * min(1, y / .16))))
    p.move('hips', y=-.055 + .022 * abs(np.sin(TAU * (u - .2)))); p.rot('hips', 24, 7 * wave(u, 1, .1), 0); p.rot('body', 10, -7 * wave(u, 1, .1), 0); p.rot('head', -24); p.add('brow* rz8; lid* rx6')
    feet(p, (-.065, q[0][1], q[0][0], 0, q[0][2]), (.065, q[1][1], q[1][0], 0, q[1][2])); arms(p, V6(-.36, .50, -.16, -.42, .10 + .08 * wave(u, 1), -.90), V6(.36, .50, -.16, .42, .10 + .08 * wave(u, 1, .5), -.90))


f.clip('move', .4, loop=True, fn=run, events=[(.02, 'step'), (.22, 'step')], follow=SW)
UPR, UPL = V6(.20, .80, .10, .30, .92, -.20), V6(-.20, .80, .10, -.30, .92, -.20)
f.clip('spawn', 1.1, keys={0: 'root y1.5; hips rx-360; body rx20; head rx20', .34: ('root y0; hips rx0 y-.18; body rx26; head rx-20', 'in'), .60: 'hips y-.18; body rx24; head rx-26', 1.1: (STAND, 'back')}, fn=lambda p, t, u: arms(feet(p, *((-.05, 1.5 * (1 - (t / .34) ** 3) + .10, .02, 0, 40), (.05, 1.5 * (1 - (t / .34) ** 3) + .10, .02, 0, 40)) if t < .30 else ((-.21, 0, -.09, -24, 0), (.20, 0, .13, 20, 0)) if t < .62 else ((-.105 - .105 * ramp(t, 1., .62), .05 * bump(t, .7, 1.), -.075, -14, 0), (.105 + .095 * ramp(t, .9, .62), .05 * bump(t, .62, .9), .085, 10, 0))), key(t, (0, V6(-.16, .60, .16, .6, .4, .5)), (.30, V6(-.16, .60, .16, .6, .4, .5)), (.42, V6(-.38, .50, -.10, -.95, .25, -.2), 'back'), (.66, V6(-.38, .50, -.10, -.95, .25, -.2)), (1.1, IL)), key(t, (0, V6(.16, .60, .16, -.6, .4, .5)), (.30, V6(.16, .60, .16, -.6, .4, .5)), (.42, V6(.38, .52, .08, .85, .3, .45), 'back'), (.66, V6(.38, .52, .08, .85, .3, .45)), (1.1, IR))), events=dict(land=.34), follow=SW)
f.clip('hurt', .25, keys={0: STAND, .08: ('root z-.05; hips y-.05 ry16; body rx-26 rz8 q.9; head rx-24; lid* rx-24; low* rx-18; brow* y.03 rz-14; eye* s1.1', 'out'), .25: STAND}, fn=lambda p, t, u: arms(feet(p), key(t, (0, IL), (.08, V6(-.38, .62, .02, -.8, .6, .1), 'out'), (.25, IL)), key(t, (0, IR), (.08, V6(.38, .62, .06, .7, .7, .1), 'out'), (.25, IR))), follow=SW)


def dizzy(p, t, u):
    p.add('hips y-.05; lidL rx-14; lidR rx20; brow* y.02 rz-16').rot('hips', 7 * wave(u), 0, 9 * wave(u, 1, .25)).rot('body', 8 * wave(u, 1, .9), 0, 9 * wave(u, 1, .15)).rot('head', 10 * wave(u, 1, .8), 0, 12 * wave(u, 1, .05)).rot('eyeL', 26 * wave(u, 2), 26 * wave(u, 2, .25)).rot('eyeR', 26 * wave(u, 2, .5), 26 * wave(u, 2, .75))
    arms(feet(p, (-.13, 0, -.03, -20, 0), (.13, 0, .03, 20, 0)), V6(-.33, .40, .10, -.45, -.62, .55 + .1 * wave(u)), V6(.33, .40, .10, .45, -.62, .55 + .1 * wave(u, 1, .4)))


f.clip('stun', 1.5, loop=True, fn=dizzy, follow=SW)
PT = V6(.27, .66, .235, -.12, .16, .98)
f.clip('taunt', 1.4, keys={0: STAND, .25: ('hips y-.01 ry30; body rx-10; head ry-28 rx-14; lid* rx8; brow* y.012', 'back'), .55: 'hips y-.01 ry30; body rx-10; head ry-28 rx-16; lid* rx10; brow* y.012', .70: ('hips y-.01 ry30; body rx-8; head ry-28 rx2; lid* rx2', 'ease'), .85: ('hips y-.01 ry30; body rx-10; head ry-28 rx-16; lid* rx14; brow* y.012', 'ease'), 1.05: 'hips y-.01 ry30; body rx-10; head ry-28 rx-14; lid* rx10', 1.4: STAND}, fn=lambda p, t, u: arms(feet(p), key(t, (0, IL), (.25, V6(-.30, .45, -.16, -.35, .15, -.95), 'back'), (1.05, V6(-.30, .45, -.16, -.35, .15, -.95)), (1.4, IL)), key(t, (0, IR), (.25, PT, 'back'), (.50, PT), (.60, PT + (0, .02, 0, 0, .40, 0), 'ease'), (.70, PT, 'ease'), (.80, PT + (0, .02, 0, 0, .40, 0), 'ease'), (.90, PT, 'ease'), (1.05, PT), (1.4, IR))), follow=SW)
f.clip('die', 1.4, keys={0: STAND, .14: ('hips y-.02 ry0; body rx-20; head rx-24; lid* rx-24; low* rx-18; brow* y.03', 'out'), .34: ('hips y-.20 rx4; body rx6; head rx14; lid* rx4', 'in'), .60: 'hips y-.21 rx2; body rx-2; head rx-10; lid* rx14', .78: ('hips y-.21 rx2; body rx-2; head rx-8; lid* rx40; low* rx20', 'ease'), 1.02: ('hips y-.25 z.10 rx76; body rx8; head rx6; lid* rx44; low* rx20', 'in'), 1.12: ('hips y-.23 z.10 rx72; body rx6; head rx0; lid* rx44; low* rx20', 'out'), 1.4: 'hips y-.25 z.10 rx80; body rx6; head rx2; lid* rx44; low* rx20'}, fn=lambda p, t, u: arms(p.add('legL rx-80 ry10; shinL rx128; footL rx-20; legR rx-80 ry-10; shinR rx128; footR rx-20', ramp(t, .16, .34)) if t > .16 else feet(p), key(t, (0, IL), (.14, V6(-.40, .60, .02, -.7, .7, .1), 'out'), (.36, V6(-.30, .40, .16, -.25, -.45, .85)), (.78, V6(-.30, .40, .16, -.25, -.45, .85)), (1.02, V6(-.38, .58, .06, -.75, .45, -.05)), (1.4, V6(-.38, .58, .06, -.75, .45, -.05))), key(t, (0, IR), (.14, V6(.40, .60, .02, .7, .7, .1), 'out'), (.36, V6(.30, .40, .16, .25, -.45, .85)), (.78, V6(.30, .40, .16, .25, -.45, .85)), (1.02, V6(.38, .58, .06, .75, .45, -.05)), (1.4, V6(.38, .58, .06, .75, .45, -.05)))), events=dict(step=.34, land=1.02), follow=SW[1:])

# dash: a low split with both sticks straight out to the sides; then it is a line
LOW = 'hips y-.165 rx12; body rx16; head rx-24; lid* rx10; brow* rz10 y-.008'; WL, WR = V6(-.40, .60, .02, -1, .06, .04), V6(.40, .60, .02, 1, .06, .04); FL, FR = (-.215, 0, -.10, -30, 0), (.215, 0, .10, 30, 0)
mixq = lambda a, b, k: tuple(np.array(a, float) * (1 - k) + np.array(b, float) * k)                                                # noqa: E731
F0, F1 = (-.105, 0, -.075, -14, 0), (.105, 0, .085, 10, 0)
f.clip('tell_dash', .6, keys={0: STAND, .10: ('hips y.0; body rx-8; head rx-8', 'out'), .30: (LOW, 'back'), .6: LOW}, fn=lambda p, t, u: arms(feet(p, *[mixq(a, b, ramp(t, .08, .26)) for a, b in ((F0, FL), (F1, FR))]), key(t, (0, IL), (.10, V6(-.14, .60, .20, .5, .7, .3), 'out'), (.30, WL, 'back'), (.6, WL)) + (0, 0, 0, 0, .05 * np.sin(t * 58) * ramp(t, .32, .38) * ramp(t, .58, .5), 0), key(t, (0, IR), (.10, V6(.14, .60, .20, -.5, .7, .3), 'out'), (.30, WR, 'back'), (.6, WR)) + (0, 0, 0, 0, .05 * np.sin(t * 58) * ramp(t, .32, .38) * ramp(t, .58, .5), 0)), follow=SW)
LINE = 'hips y-.10 rx52 z.10; body rx14 sz1.0; head rx-56; lid* rx12; brow* rz10 y-.008'; CL, CR = V6(-.10, .72, .26, .50, .34, .80), V6(.10, .70, .28, -.50, .30, .80); SL, SR = V6(-.40, .56, -.02, -.80, -.05, -.55), V6(.40, .56, -.02, .80, -.05, -.55)
f.clip('do_dash', .95, keys={0: LOW, .08: (LINE, 'snap'), .40: LINE, .52: ('hips y-.15 rx-6 z-.02; body rx-8; head rx4; lid* rx14', 'out'), .70: 'hips y-.12 rx-2; body rx-4; head rx0; lid* rx16', .95: (STAND, 'ease')}, fn=lambda p, t, u: arms(feet(p, *([mixq(a, b, ramp(t, 0, .07)) for a, b in ((FL, (-.06, .02, -.42, 0, 60)), (FR, (.06, .06, -.34, 0, 64)))] if t < .40 else [mixq(a, b, ramp(t, .40, .48)) for a, b in (((-.06, .02, -.42, 0, 60), (-.16, 0, -.12, -20, 0)), ((.06, .06, -.34, 0, 64), (.14, 0, .24, 8, -8)))] if t < .70 else [mixq(a, b, ramp(t, .70, .92)) for a, b in (((-.16, 0, -.12, -20, 0), F0), ((.14, 0, .24, 8, -8), F1))])), key(t, (0, WL), (.10, CL, 'snap'), (.16, CL), (.24, SL, 'snap'), (.70, SL), (.95, IL)), key(t, (0, WR), (.10, CR, 'snap'), (.16, CR), (.24, SR, 'snap'), (.70, SR), (.95, IR))), events=[(.02, 'step'), (.15, 'strike'), (.48, 'land')], follow=SW)

# cut 1: from the roof of its house to the floor of yours;  cut 2: both sticks round the waist
C1 = 'hips y.015 ry10 z-.04; body rx-20; head rx6 ry-8; lid* rx-8; brow* rz6'; D1 = 'root z.36; hips y-.12 ry0; body rx34; head rx-16; lid* rx8'; O1, G1 = V6(.27, .86, .04, .30, .93, -.12), V6(-.27, .57, .20, .12, .10, 1.); X1, Y1 = V6(.10, .40, .28, -.10, -.28, .95), V6(-.36, .50, -.12, -.55, .3, -.8)
f.clip('tell_cut1', .5, keys={0: STAND, .26: (C1, 'back'), .5: C1}, fn=lambda p, t, u: arms(feet(p, F0, mixq(F1, (.09, .10, .10, 4, 18), ramp(t, .05, .24))), key(t, (0, IL), (.26, G1, 'back'), (.5, G1)), key(t, (0, IR), (.26, O1, 'back'), (.5, O1)) + (0, 0, 0, .05 * np.sin(t * 60) * ramp(t, .28, .34) * ramp(t, .48, .42), 0, 0)), follow=SW)
f.clip('do_cut1', .6, keys={0: C1, .10: (D1, 'snap'), .26: ('root z.34; hips y-.11; body rx30; head rx-14; lid* rx10', 'ease'), .6: (STAND, 'ease')}, fn=lambda p, t, u: arms(feet(p, mixq((-.105, 0, -.075, -14, 0), (-.12, 0, -.02, -14, 24), ramp(t, 0, .08) * ramp(t, .5, .3)), mixq((.09, .10, .10, 4, 18), (.10, 0, .56, 4, 0), ramp(t, 0, .08)) if t < .3 else mixq(F1, (.10, 0, .56, 4, 0), ramp(t, .55, .3))), key(t, (0, G1), (.10, Y1, 'snap'), (.28, Y1), (.6, IL)), key(t, (0, O1), (.05, V6(.10, .82, .24, 0, .55, .85), 'lin'), (.10, X1, 'out'), (.28, X1), (.6, IR))), events=dict(step=.02, strike=.09), follow=SW)
C2 = 'hips y-.06 ry-46; body ry-28 rx6; head ry60 rx-8; lid* rx4; brow* rz8'; D2 = 'root z.30; hips y-.09 ry44; body ry34 rx10; head ry-60 rx-8; lid* rx8'
B2L, B2R = V6(-.42, .58, -.02, -.96, .16, .22), V6(-.16, .52, .24, -.98, .10, .20); E2L, E2R = V6(.12, .56, .26, .80, .06, .45), V6(.42, .56, .02, .96, .08, .10)
f.clip('tell_cut2', .5, keys={0: STAND, .26: (C2, 'back'), .5: C2}, fn=lambda p, t, u: arms(feet(p, mixq(F0, (-.17, 0, -.06, -30, 0), ramp(t, .04, .22)), mixq(F1, (.15, 0, .10, -6, 14), ramp(t, .04, .22))), key(t, (0, IL), (.26, B2L, 'back'), (.5, B2L)) + (0, 0, 0, 0, .05 * np.sin(t * 60) * ramp(t, .28, .34) * ramp(t, .48, .42), 0), key(t, (0, IR), (.26, B2R, 'back'), (.5, B2R))), follow=SW)
f.clip('do_cut2', .65, keys={0: C2, .13: (D2, 'snap'), .30: ('root z.29; hips y-.08 ry48; body ry36 rx8; head ry-64 rx-8; lid* rx10', 'ease'), .65: (STAND, 'ease')}, fn=lambda p, t, u: arms(feet(p, mixq((-.17, 0, -.06, -30, 0), (-.14, 0, .34, 0, 0), ramp(t, 0, .10)) if t < .32 else mixq(F0, (-.14, 0, .34, 0, 0), ramp(t, .6, .32)), mixq((.15, 0, .10, -6, 14), (.15, 0, .16, 20, 0), ramp(t, 0, .1)) if t < .32 else mixq(F1, (.15, 0, .16, 20, 0), ramp(t, .6, .32))), key(t, (0, B2L), (.06, V6(-.20, .58, .30, -.30, .10, .95), 'lin'), (.13, E2L, 'out'), (.32, E2L), (.65, IL)), key(t, (0, B2R), (.06, V6(.10, .55, .34, .10, .08, 1.), 'lin'), (.13, E2R, 'out'), (.32, E2R), (.65, IR))), events=dict(step=.02, strike=.09), follow=SW)

XL, XR = V6(-.15, .60, .25, .60, .76, .22), V6(.15, .58, .27, -.60, .76, .22)
f.clip('parry', .6, keys={0: STAND, .08: ('root z-.05; hips y-.09; body rx-8 q.95; head rx4; lid* rx6; brow* rz10', 'snap'), .16: ('root z-.09; hips y-.07; body rx-12; head rx6; lid* rx2; brow* rz10', 'out'), .38: 'root z-.07; hips y-.07; body rx-8; head rx4; lid* rx6; brow* rz10', .6: STAND}, fn=lambda p, t, u: arms(feet(p, mixq(F0, (-.15, 0, -.18, -26, 0), bump(t, -.12, .72)), F1), key(t, (0, IL), (.08, XL, 'snap'), (.38, XL), (.6, IL)) + (0, 0, 0, .05 * np.sin(t * 70) * ramp(t, .30, .08) * (t > .05), 0, 0), key(t, (0, IR), (.08, XR, 'snap'), (.38, XR), (.6, IR)) + (0, 0, 0, -.05 * np.sin(t * 70) * ramp(t, .30, .08) * (t > .05), 0, 0)), events=[(.08, 'clang')], follow=SW)
f.clip('reel', .9, keys={0: STAND, .10: ('root z-.08; hips y-.05 ry40; body rx-18 ry20 rz16; head rx-10 ry-30 rz-10; lid* rx-26; low* rx-18; brow* y.03 rz-18; eye* s1.1', 'snap'), .35: ('root z-.12; hips y-.08 ry44; body rx-22 ry18 rz20; head rx-6 ry-34 rz-14; lid* rx-22; low* rx-14; brow* y.03 rz-18', 'ease'), .60: ('root z-.08; hips y-.07 ry22; body rx-6 rz-10; head rz8 ry-16; lid* rx-10; brow* y.02 rz-10', 'ease'), .9: (STAND, 'back')}, fn=lambda p, t, u: arms(feet(p, (-.13, .05 * bump(t, .08, .28), -.075 - .16 * bump(t, .05, .85), -20, 0), (.12, .06 * bump(t, .28, .52), .085 - .10 * bump(t, .25, .9), 24, 0)), key(t, (0, IL), (.10, V6(-.40, .66, .10, -.75, .6, .3), 'snap'), (.40, V6(-.40, .60, .12, -.85, .3, .4)), (.62, V6(-.38, .55, .06, -.8, .5, .1)), (.9, IL)), key(t, (0, IR), (.10, V6(.42, .72, -.10, .92, .35, -.45), 'snap'), (.40, V6(.42, .66, -.14, .88, .05, -.55)), (.62, V6(.40, .50, .02, .75, -.5, .3)), (.9, IR))), events=[(.02, 'clang')], follow=SW)
f.clip('bow', 1.4, keys={0: STAND, .30: ('hips y-.01; body rx4; head rx6; lid* rx20', 'ease'), .60: ('hips y-.03 rx20; body rx30; head rx14; lid* rx44', 'ease'), .95: 'hips y-.03 rx20; body rx30; head rx14; lid* rx44', 1.4: (STAND, 'ease')}, fn=lambda p, t, u: arms(feet(p, *[mixq(a, b, ramp(t, 0, .25) * ramp(t, 1.4, 1.1)) for a, b in ((F0, (-.075, 0, 0, -8, 0)), (F1, (.075, 0, 0, 8, 0)))]), key(t, (0, IL), (.35, V6(-.26, .42, .08, -.10, -.96, .2)), (1.0, V6(-.26, .42, .08, -.10, -.96, .2)), (1.4, IL)), key(t, (0, IR), (.35, V6(.26, .42, .08, .10, -.96, .2)), (1.0, V6(.26, .42, .08, .10, -.96, .2)), (1.4, IR))), follow=SW)

f.hit('body', 'capsule', (.25, .64), (0, .10, .0)); f.hit('knot', 'sphere', .12, (0, .05, -.01), 'weak'); f.hit('hips', 'box', (.36, .40, .36), (0, -.17, .0)); f.hit('cape1', 'box', (.40, .36, .16), (0, -.05, -.03)); f.hit('swordL', 'box', (.10, .10, .86), (0, 0, .28), 'armor'); f.hit('swordR', 'box', (.10, .10, .86), (0, 0, .28), 'armor'); f.hit('foreL', 'sphere', .12, (-.03, -.05, .02)); f.hit('foreR', 'sphere', .12, (.03, -.05, .02))
f.point('swordL', 'swordL', HA + (0, 0, .70), model=True); f.point('swordR', 'swordR', HA * (-1, 1, 1) + (0, 0, .70), model=True); f.point('mouth', 'head', (0, .68, .18), model=True)

if __name__ == '__main__': f.main()
