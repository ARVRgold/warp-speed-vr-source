"""DISC JOCKEY: a pizza that thinks it is a record. The disc spins, the melted face and the headphones stay upright. A side: extra cheese. B side: burnt black, with grooves. Proud of: his taste. Hit: the cheese slips."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

R = .70; C = V3(0, R, 0); GAP = (22., 68.)                                                                                        # wheel radius, middle, the loose slice (degrees, 0 = its right, 90 = up)
f = Foe('discjockey', 'DISC JOCKEY', 'Takes requests. Never plays them.', floor=2, size=1.4, radius=.55, height=1.5, tex=1024, pen=.0062, accent='#ff5a2a', stats=dict(hp=340, speed=4.8), stride=round(TAU * R, 3), aim='', aimLimit=(0, 0), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('lean', 'root', (0, 0, 0)); f.bone('wheel', 'lean', C); f.bone('disc', 'wheel', C); f.bone('slice', 'disc', C + (.38, .38, 0)); f.bone('face', 'wheel', C + (0, 0, .08)); f.bone('jaw', 'face', (0, .56, .16)); f.bone('nose', 'face', (.0, .715, .22))
f.bone('band', 'face', (0, 1.30, .02))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('cup' + S_, 'face', (s * .735, .72, .03)); f.bone('arm' + S_, 'face', (s * .36, .50, .13)); f.bone('fore' + S_, 'arm' + S_, (s * .60, .33, .22)); f.bone('hand' + S_, 'fore' + S_, (s * .80, .47, .32)); f.bone('drip' + S_, 'face', (s * .24, .46, .15))
for i, q in enumerate(((-.76, .52, .03), (-.80, .42, .05), (-.74, .31, .08), (-.80, .20, .10))): f.bone('cord%d' % i, 'cupL' if not i else 'cord%d' % (i - 1), q)


def polar(a, r, z=0.): a = np.radians(a); return C + V3(np.cos(a) * r, np.sin(a) * r, z)
def wedge(g=0.): a = np.radians(np.linspace(GAP[0] + g, GAP[1] - g, 5)); return [(.10 + g * .004, .10 + g * .004)] + [(np.cos(q) * .9, np.sin(q) * .9) for q in a]               # noqa: E302,E704


def sector(a0, a1, n):
    """A piece of the pizza as a lathe: base, puffed crust, cheese; both cuts closed."""
    pr = [(.02, .050), (.27, .056), (.500, .050), (.532, .074), (.585, .100), (.645, .088), (.692, .045), (.702, -.008), (.684, -.058), (.635, -.086), (.578, -.080), (.545, -.060), (.30, -.058), (.02, -.056)]; zn = ['cheese'] * 2 + ['crust'] * 9 + ['base'] * 3; m = len(pr); a = np.radians(np.linspace(a0, a1, n + 1)); V = []
    for q in a:
        for r, z in pr: k = (r > .52); w = noise(np.array([[np.cos(q) * 3.1, np.sin(q) * 3.1, 7.]]), 1.6, 2, 5)[0] - .5; r2 = r + k * w * .050; V.append(C + (np.cos(q) * r2, np.sin(q) * r2, z * (1 + k * w * .7)))
    V = np.array(V); F, Z = [], []
    for i in range(n):
        for j in range(m): b = (j + 1) % m; F += [(i * m + j, i * m + b, (i + 1) * m + b), (i * m + j, (i + 1) * m + b, (i + 1) * m + j)]; Z += [zn[j]] * 2
    from foekit_mesh import ears, Mesh
    T = ears(pr); F += [tuple(t) for t in T] + [tuple(t[::-1] + n * m) for t in T]; Z += ['crumb'] * (2 * len(T)); F = np.array(F); s = np.einsum('ij,ij->i', np.cross(V[F[0::1, 0]] - C, V[F[:, 1]] - C), V[F[:, 2]] - C).sum(); F = F if s > 0 else F[:, ::-1]; e = [np.r_[V[k * m:(k + 1) * m], V[k * m:k * m + 1]] for k in (0, n)]; return Mesh(V, F, np.zeros((len(V), 2)), e, Z)


def pizza(S):
    lump = lambda P: .016 * (noise(P * (1, 1, .3), 9, 2, 3) - .5)                                                                 # noqa: E731
    S.add(cyl(C + (0, 0, -.015), .60, .070, .02, (90, 0, 0)), 0, 'base').add(torus(C, .605, .088, (90, 0, 0)), .025, 'crust').add(cyl(C + (0, 0, .030), .565, .052, .024, (90, 0, 0)), .012, 'cheese').add(cyl(C + (0, 0, -.062), .585, .020, .008, (90, 0, 0)), .004, 'base')
    for a, r in ((8, .09), (57, .085), (100, .10), (150, .085), (196, .095), (243, .08), (290, .10), (331, .085)): S.add(ball(polar(a, .635, .01), r), .05, 'crust')
    S.disp(lump); return S


PEP = ((95, .44), (138, .47), (180, .47), (216, .46), (258, .47), (318, .47), (357, .46), (46, .42))


f.add('disc', sector(GAP[1], GAP[0] + 360, 34), None, 'disc', wobble=.05); f.add('slice', sector(GAP[0] + 1.2, GAP[1] - 1.2, 5), None, 'slice', contact=0)

# ---- the face: molten mozzarella that slides a little when he is hit
S = Sculpt(res=.0095, zone='mozz', bone='face')
S.add(ell((0, .73, .080), (.355, .290, .095))).pair(ell((-.19, .86, .12), (.17, .155, .09)), .06).add(ell((0, .515, .115), (.285, .125, .110)), .035, 'mozz', 'jaw')
for a, r0, r1, w in ((30, .30, .575, .026), (108, .24, .565, .032), (142, .30, .50, .022), (165, .32, .575, .028), (-3, .32, .50, .024)): S.add(cone(polar(a, r0, .085), polar(a, r1, .060), w * 1.7, w), .07).add(ball(polar(a, r1, .058), w * 1.35), .03)
for x, y, l, r, b in ((-.30, .60, .24, .050, 'dripL'), (.33, .62, .17, .043, 'dripR'), (-.13, .46, .20, .046, 'jaw'), (.12, .45, .13, .050, 'jaw'), (.22, .52, .24, .036, 'dripR')): S.add(cone((x, y, .10), (x * 1.04, y - l * .75, .105), r, r * .72), .05, 'mozz', b).add(ball((x * 1.04, y - l * .80, .112), r * 1.02), .03, 'mozz', b)
SMILE = [(-.27, .055), (-.15, .000), (0, -.018), (.15, .012), (.30, .100), (.285, .020), (.20, -.075), (.06, -.125), (-.08, -.120), (-.20, -.060)]
S.cut(extrude((0, .605, .20), SMILE, .115, .008), .012, 'maw', 'face').add(ell((-.20, 1.005, .165), (.135, .030, .050), (0, 0, 17)), .012, 'brow').add(ell((.19, 1.030, .160), (.125, .030, .050), (0, 0, 14)), .012, 'brow')
S.disp(lambda P: .010 * (noise(P, 7, 2, 11) - .5))
f.sculpt('face', S, tris=1900, weights=Soft(.05), dens=1.25, wobble=.22, contact=0)
f.add('grill', teeth([(-.235, .640, .168), (-.12, .605, .192), (0, .592, .200), (.13, .615, .192), (.255, .675, .162)], 8, [.052, .062, .070, .062, .050], (0, -1, .05), .029, jitter=.12, sharp=False, k=5, flat=.55), 'gold', 'face', line=.7, contact=.6, dens=1.2)
f.add('strings', merge(*[pipe([(x, y0, .165), (x + .006, (y0 + y1) / 2, .150), (x * .97, y1, .160)], [.013, .0065, .014], 4, 4, cap='flat') for x, y0, y1 in ((-.17, .600, .520), (.075, .600, .485), (.205, .640, .550))]), 'mozz', lambda V: (lambda k: dict(face=k, jaw=1 - k))(ss(.52, .61, V[:, 1])), line=.5, contact=.3)
f.add('nose', globe((.0, .715, .232), (.060, .056, .056), 10, 6), 'tomato', 'nose', line=.8); f.add('stalk', merge(*[horn((0, .762, .235), (.050 * np.sin(a), .775, .235 + .050 * np.cos(a)), .011, (0, .012, 0), 4, 3, .5) for a in np.arange(5) * TAU / 5 + .3]), 'basil', 'nose', line=.5, contact=0)
f.eye('eyeL', (-.180, .870, .175), .122, 'face', deg=(-3, -5, 0), iris='#8fc22e', pupil=.40, irisr=.60, lid='#ffb52a', lidopen=16, lidtilt=-10, both=False, glow=.25, dens=1.3, n=13)
f.eye('eyeR', (.170, .885, .175), .100, 'face', deg=(-3, 6, 0), iris='#8fc22e', pupil=.34, irisr=.60, lid='#ffb52a', lidopen=30, lidtilt=8, both=False, glow=.25, dens=1.3, n=12)
f.add('goatee', merge(*[sheet(lambda u, v, a=a, l=l: (lambda w, d: np.stack([w * np.cos(np.radians(a)) + d * np.sin(np.radians(a)), .425 - d * np.cos(np.radians(a)) + w * np.sin(np.radians(a)), .215 + .05 * np.sin(v * 2.6) - .10 * (w / .06) ** 2 * .3], -1))((u - .5) * 2 * .066 * np.sin(np.pi * np.clip(v, .03, .985)) ** .7, v * l), 2, 4, .012) for a, l in ((0, .20), (-42, .15), (42, .15))]), 'basil', 'jaw', wobble=.4, line=.8)

# ---- headphones, wide as a cinema
f.add('band', pipe([polar(a, .825, .02) for a in (12, 40, 65, 90, 115, 140, 168)], [.030, .036, .050, .056, .050, .036, .030], 5, 14, flat=[1.2, 1.5, 1.9, 2.1, 1.9, 1.5, 1.2], up=(1, 0, 0), cap='flat'), 'teal', lambda V: (lambda a: dict(cupR=a, cupL=1 - a) if False else dict(band=1 - np.abs(a - .5) * 2 * .0, face=0 * a))(ss(-.7, .7, V[:, 0])), line=1.)
CUP = turned([(0, -.075), (.150, -.075), (.178, -.045), (.172, -.018), (.150, -.012), (.150, .010), (.200, .018), (.212, .050), (.190, .085), (.120, .100), (.100, .092), (0, .092)], 14, zones=['pad'] * 4 + ['dark'] * 2 + ['teal'] * 3 + ['label'] * 2)
f.add('cupL', CUP.at((-.775, .72, .03), R=look((-1, .06, .30))), 'teal', 'cupL', dens=1.1); f.mirror('cupL')
f.add('cord', pipe([(-.80, .56, .05), (-.76, .52, .03), (-.80, .42, .05), (-.74, .31, .08), (-.80, .21, .10)], .016, 4, 12), 'tomato', Chain(['cupL', 'cord0', 'cord1', 'cord2', 'cord3'], (-.80, .13, .1), .9), wobble=.5, line=.7); f.add('plug', turned([(0, -.055), (.010, -.052), (.012, -.030), (.012, -.012), (.026, -.008), (.028, .045), (.016, .058), (0, .058)], 7).at((-.80, .170, .10)), 'gold', 'cord3', line=.7)

# ---- arms of pulled cheese
f.add('armL', pipe([(-.28, .54, .10), (-.42, .43, .14), (-.60, .33, .22), (-.72, .38, .28), (-.80, .46, .32)], [.060, .040, .036, .034, .046], 6, 9), 'mozz', Chain(['face', 'armL', 'foreL', 'handL'], (-.90, .60, .36), .8), wobble=.4); f.mirror('armL')
H = V3(-.80, .47, .32); S = Sculpt(res=.0095, zone='mozz', bone='handL'); S.add(ell(H + (-.02, .055, .01), (.060, .070, .042)))
for a, l in ((-58, .125), (-22, .165), (10, .165), (42, .14)): d = V3(np.sin(np.radians(a)), np.cos(np.radians(a)), .12); S.add(cone(H + (-.02, .06, .01) + d * .03, H + (-.02, .06, .01) + d * l, .025, .030), .022)
f.sculpt('handL', S, tris=230, weights='handL', wobble=.2); f.mirror('handL')

f.coat('crust', '#f0a848', shade='#a8481c', hi='#ffe2a0', ao=.3, dots=.9, light=.7, shine=.06, scuff=0, grime=.1); f.coat('crumb', '#ffe2a8', shade='#d98a3a', scuff=0, light=0); f.coat('cheese', '#ffc53a', shade='#d9681c', hi='#fff2b0', ao=.15, shine=.18, scuff=0, grime=0, dots=.7); f.coat('base', '#33243a', shade='#150d1c', hi='#6a5488', shine=.18, light=.3, scuff=0, grime=0, dots=.4, ao=0); f.coat('pep', '#e2341e')
f.coat('brow', '#7a2a1c', shade='#3a1016', hi='#d8792a', scuff=0, grime=0); f.coat('mozz', '#ffe88e', shade='#ea8f1e', hi='#ffffff', shine=.35, dots=.9, scuff=0, grime=0, crease=.7); f.coat('maw', '#8c1220', shade='#4a0818', light=0, scuff=0, grime=0, ao=.6); f.coat('gold', '#ffc21f', shade='#a8551a', shine=.7, scuff=0, grime=0); f.coat('tomato', '#ff4a26', shade='#a3122a', hi='#ffc0a0', shine=.7, scuff=0, grime=0); f.coat('basil', '#6cb52a', shade='#24581e', hi='#d2f07a', shine=.2, scuff=0, grime=0)
f.coat('lidL', '#ffb52a', shade='#c2541a', scuff=0, shine=.2); f.coat('lidR', '#ffb52a', shade='#c2541a', scuff=0, shine=.2); f.coat('teal', '#1fb8a9', shade='#0c4a5e', hi='#b8fff0', shine=.35, scuff=.3, grime=0); f.coat('pad', '#2f2846', shade='#15101f', scuff=0); f.coat('dark', '#241d38', scuff=0); f.coat('label', '#ff4a26', shade='#a3122a', shine=.3, scuff=0)


@f.under
def pattern(t):
    d = t.P - C; r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0]); c = t.at('cheese'); n = t.noise(9, 2, 4); t.fill(c * ss(.53, .55, n), '#ffe07a'); t.fill(c * ss(.66, .68, n), '#fff0b0'); t.fill(c * t.edge(.528 + .022 * np.sin(a * 17) - r), '#e23a1e')
    # B side: grooves and a label
    b = t.at('base') * (d[:, 2] < -.03); t.fill(b * t.bands(r, .034, .22) * (r > .22), '#5d4a7c'); t.fill(b * t.edge(np.abs(r - .40) - .012), '#150d1c'); t.fill(b * t.edge(r - .205), '#ff4a26'); t.fill(b * t.edge(r - .205) * t.edge(-r + .178), '#fff0b4'); t.fill(b * t.edge(r - .165), '#1fb8a9'); t.fill(b * t.edge(r - .165) * (np.mod(a / TAU * 6, 1) < .5), '#ffc21f'); t.fill(b * t.edge(r - .030), '#150d1c')
    k = t.at('crust'); q = t.noise(7, 3, 9); t.fill(k * ss(.62, .64, q), '#d8792a'); t.fill(k * ss(.73, .75, q), '#4a2220')


@f.over
def drawings(t):
    d = t.P - C; r = np.hypot(d[:, 0], d[:, 1]); a = np.arctan2(d[:, 1], d[:, 0])
    for s in range(8):                                                                                                            # the cuts of the pizza wheel
        q = 22 + 46 * 0 + 45 * s
        if s in (0, 1): continue
        t.stroke([polar(q, x, .07) for x in (.10, .30, .54)], .0055, '#a8481c', on='cheese', depth=9)
    def pep(cv):                                                                                                                  # a slice of sausage: dark rim, curled edge, fat
        rng = np.random.default_rng(7); M = cv.shape([(46 * np.cos(q) * (1 + .03 * np.sin(q * 5)), 46 * np.sin(q)) for q in np.arange(24) * TAU / 24], '#c4241c', 5, tone='#7a0f26', depth=.35); cv.put(cv.mask(ellipse((-2, 3), 37)), '#ee4024'); cv.put(cv.mask(ellipse((-1, 2), 33)), '#e2341e')
        for i in range(13): b, d = rng.uniform(0, TAU), 29 * rng.uniform(0, 1) ** .5; cv.put(cv.mask(ellipse((np.cos(b) * d, np.sin(b) * d), rng.uniform(2.2, 5), rng.uniform(1.5, 3.5), rng.uniform(0, 90))), ['#ffb08a', '#ffd2ae', '#8c1228'][i % 3])
        cv.brush([(-34, 10), (-26, 25), (-10, 34)], 3.4, '#ffd9c0')
    for q, x in PEP: t.decal(polar(q, x - .06, .06), (0, 0, 1), .195, pep, on='cheese', depth=.06, up=(np.sin(q), np.cos(q), 0))
    def olive(cv): cv.put(cv.mask(ellipse((0, 0), 47))); cv.put(cv.mask(ellipse((0, 0), 40)), '#3b3466'); cv.put(cv.mask(ellipse((0, 0), 22))); cv.put(cv.mask(ellipse((0, 0), 17)), '#ffcf4a'); cv.brush([(-28, 12), (-20, 24), (-8, 30)], 3.4, '#a9a2e0')                      # noqa: E306
    for q, x in ((117, .50), (160, .53), (199, .53), (238, .53), (288, .50), (338, .53), (18, .52), (74, .53), (28, .52), (303, .53)): t.decal(polar(q, x, .07), (0, 0, 1), .080, olive, on='cheese', depth=.05)
    def herb(cv): cv.shape([(-42, 0), (0, 18), (42, 2), (0, -17)], '#6cb52a', 4); cv.brush([(-34, 0), (32, 1)], 2.4)                # noqa: E306
    for i, (q, x) in enumerate(((125, .42), (170, .56), (250, .55), (300, .42), (345, .56), (88, .54), (35, .53))): t.decal(polar(q, x, .07), (0, 0, 1), .070, herb, on=['cheese'], depth=.05, up=(np.sin(i * 2.), np.cos(i * 2.), 0))
    m = t.at('mozz'); t.fill(m * ss(.70, .72, t.noise(8, 2, 21)), '#ffd873'); t.fill(m * ss(.79, .81, t.noise(8, 2, 21)), '#d8792a')
    t.stroke([(-.295, .665, .15), (-.33, .69, .13), (-.325, .73, .13)], .008, on='mozz'); t.stroke([(.315, .715, .14), (.36, .735, .10), (.36, .78, .10)], .008, on='mozz')
    for s in (-1, 1): t.stroke([(s * .05, .985 + .0 * s, .20), (s * .055, .955, .22)], .006, '#c2641a', on='mozz', depth=8)
    def spin(cv): [cv.put(cv.mask(ellipse((0, 0), w)), c) for w, c in ((47, INK), (43, '#ff4a26'), (27, INK), (23, '#fff0b4'), (8, INK))]; [cv.brush([(np.cos(b) * 29, np.sin(b) * 29), (np.cos(b + .5) * 41, np.sin(b + .5) * 41)], 2.4, '#ffc21f') for b in np.arange(6) * TAU / 6]           # noqa: E306
    n = V3(-1, .06, .30); n = n / np.linalg.norm(n); t.decal(V3(-.775, .72, .03) + n * .095, n, .24, spin, on='label', depth=.04)
    t.stroke([polar(a, .90, .07) for a in np.linspace(55, 125, 9)], .007, '#ff4a26', on='band', depth=9); g = t.at('grill'); t.fill(g * ss(.90, .93, t.N @ V3(.3, .5, .81)), '#fff6c0')


# ---- moves. The disc spins, the face stays: S(p, deg) turns the disc, W(p, yaw) the whole wheel
SW = [(['cord0', 'cord1', 'cord2', 'cord3'], 1.9, .22, .8), (['dripL', 'dripR'], 2.8, .2), ('nose', 3.5, .2)]
HL, HR = V3(-.70, .98, .22), V3(.86, .82, .34)                                                                                    # left hand at the ear, right one marks the beat


def hands(p, l=HL, r=HR, wl=(0, 0, 0), wr=(0, 0, 0), ref='face'):
    """Hand places are given in the face's own space, so they follow the wheel."""
    p.ik('armL', 'foreL', 'handL', p.where(ref, l), p.world()[0][p.sk.i(ref)] @ V3(-.4, -1, .3), flat=False); p.ik('armR', 'foreR', 'handR', p.where(ref, r), p.world()[0][p.sk.i(ref)] @ V3(.4, -1, .3), flat=False); G = p.world()[0][p.sk.i(ref)]; G = G / np.cbrt(abs(np.linalg.det(G))); p.face('handL', G @ rot(wl)); p.face('handR', G @ rot(wr)); return p


def groove(p, u, a=1.):
    """Nods on the beat, twice per loop."""
    k = abs(wave(u, 1)); p.move('face', y=.030 * a * k); p.squash('face', 1 + .035 * a * (k - .5)); p.rot('face', 0, 0, 5 * a * wave(u, 1)); p.rot('jaw', 5 * a * k); p.move('band', y=.010 * a * k); return k


def idle(p, t, u): k = groove(p, u); p.rot('disc', 0, 0, 16 * wave(u, 1, .1) + 6 * wave(u, 2)); p.rot('lean', 0, 4 * wave(u, 1), 3 * wave(u, 1, .05)); p.rot('lidL', 55 * bump(u, .60, .70)); p.rot('lidR', 55 * bump(u, .60, .70)); hands(p, HL + V3(0, .01 * k, 0), HR + V3(.02 * k, .12 * k, 0), (0, 0, -40), (-6 + 26 * k, 0, 8))      # noqa: E302,E704


f.clip('idle', 1.8, loop=True, fn=idle, follow=SW)


def rolling(p, u, side, turns=1, lean=0., duck=0.):
    """side -1: face to its left, 1: face to its right. The rim touches down under the middle and rolls toward +Z."""
    p.rot('wheel', 0, 90 * side, 0); p.rot('disc', 0, 0, 360 * turns * u * side); p.rot('lean', 0, 0, lean * side); p.rot('face', 0, 0, 5 * wave(u, 2)); p.move('face', y=.02 * abs(wave(u, 2))); p.rot('jaw', 6 + 5 * abs(wave(u, 2))); p.rot('lidL', 12); return p


def move(p, t, u): rolling(p, u, 1); k = abs(wave(u, 2)); hands(p, HL + V3(0, .02 * k, 0), HR + V3(.02, .10 * k, .02), (0, 0, -40), (-6 + 20 * k, 0, 8))                                                                 # noqa: E302,E704


f.clip('move', 1.6, loop=True, fn=move, events=[(.4, 'step'), (1.2, 'step')], follow=SW[1:])


def roll(side):
    def go(p, t, u): rolling(p, u, side, 1, -13 + 2 * wave(u)); p.rot('lidL', 6); p.rot('lidR', 14); hands(p, V3(-.92, .82 + .04 * wave(u, 2), .10), V3(.92, .82 - .04 * wave(u, 2), .10), (0, 0, 52), (0, 0, -52)); p.rot('jaw', 8)       # noqa: E306,E704
    return go


f.clip('roll', .7, loop=True, fn=roll(1), events=[(.17, 'step'), (.52, 'step')], follow=SW[1:]); f.clip('rollL', .7, loop=True, fn=roll(-1), events=[(.17, 'step'), (.52, 'step')], follow=SW[1:])


def spawn(p, t, u):                                                                                                            # drops in like a coin, wobbles round, stands up and finds the beat
    y = key(t, (0, 2.2), (.30, 0, 'in')); a = key(t, (.30, 0), (.95, 1, 'out')); w = 26 * (1 - a) * (t > .3); p.move('root', y=y); p.rot('lean', w * np.cos(t * 17), 0, w * np.sin(t * 17)); p.rot('wheel', 0, key(t, (0, -540), (.95, 0, 'out'))); p.squash('lean', key(t, (0, 1.12), (.30, 1.12), (.38, .74, 'out'), (.58, 1.08, 'back'), (.8, 1))); p.rot('jaw', 18 * bump(t, .3, .9)); p.rot('lidL', -14 * (1 - a)); p.rot('lidR', -14 * (1 - a)); hands(p, lerp((-.80, 1.10, .15), HL, a), lerp((.80, 1.10, .15), HR, a), (0, 0, -40 * a), (-6, 0, 8))


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.30), follow=SW)


def hurt(p, t, u): k = hit(u); p.rot('lean', -14 * k); p.rot('disc', 0, 0, 40 * k); p.move('face', y=-.09 * k, x=.03 * k); p.rot('face', 0, 0, 16 * k); p.squash('face', 1 - .12 * k); p.rot('jaw', 22 * k); p.rot('lidL', 50 * k); p.rot('lidR', 50 * k); p.rot('cupL', 0, 0, 14 * k); p.rot('cupR', 0, 0, -14 * k); hands(p, HL + V3(-.16, .10, 0) * k, HR + V3(.05, .20, 0) * k, (0, 0, -40), (-6, 0, 8))      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):
    p.rot('lean', 9 * wave(u, 1), 0, 10 * wave(u, 1, .25)); p.rot('disc', 0, 0, 50 * wave(u, 1, .3)); p.rot('face', 0, 0, 14 * wave(u, 1, .4)); p.move('face', y=-.05); p.rot('jaw', 24)
    for s, h in (('L', 0), ('R', .5)): p.rot('eye' + s, 28 * wave(u, 2, h), 28 * wave(u, 2, h + .25)); p.rot('lid' + s, -6)
    p.rot('band', 0, 0, 5 * wave(u, 2)); hands(p, V3(-.72, .30, .28) + V3(.0, .05, .05) * wave(u, 1, .2), V3(.72, .30, .28) + V3(0, .05, .05) * wave(u, 1, .6), (150, 0, 0), (150, 0, 0))


f.clip('stun', 1.5, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # one hand on the disc: wicka wicka
    k = key(t, (0, 0), (.18, 1, 'back'), (1.0, 1), (1.3, 0)); w = np.sin(t * TAU * 3.) * k * (t < 1.02); p.rot('disc', 0, 0, 34 * w); p.rot('lean', -6 * k, 0, 6 * k + 3 * w); p.rot('face', 0, 0, -10 * k + 4 * w); p.rot('jaw', 14 * k + 8 * abs(w)); p.rot('lidL', 22 * k); p.rot('lidR', -8 * k); hands(p, HL, lerp(HR, (.52 + .10 * w, 1.10 - .10 * w, .18), k), (0, 0, -40), (-6 - 50 * k, 0, 8 - 30 * k))


f.clip('taunt', 1.3, fn=taunt, events=[(.25, 'scratch'), (.58, 'scratch'), (.91, 'scratch')], follow=SW)


def flat(p, t, u, up=False):                                                                                                    # tips over like a plate and slaps down on his face
    a = key(t, (0, 0), (.16, -12, 'out'), (.48, 90, 'in'), (.58, 82, 'out'), (.68, 90, 'in'), (1., 90)); k = np.clip(a / 90, 0, 1); p.rot('lean', a); p.move('lean', y=.27 * k, z=-.35 * k); p.rot('disc', 0, 0, 30 * ramp(t, .3, .7)); p.rot('jaw', 20 * bump(t, .1, .5)); p.rot('lidL', -14 * bump(t, 0, .5) + 60 * k); p.rot('lidR', -14 * bump(t, 0, .5) + 60 * k); hands(p, lerp(HL, (-1.0, .86, .10), max(k, bump(t, 0, .5))), lerp(HR, (1.0, .86, .10), max(k, bump(t, 0, .5))), (0, 0, 50 * k), (0, 0, -50 * k)); p.squash('face', 1 - .10 * bump(t, .46, .66))


f.clip('flat', 1.0, fn=flat, events=dict(land=.48), follow=SW[:1]); f.clip('flatidle', 1.2, loop=True, fn=lambda p, t, u: flat(p, 1., 1.).rot('lean', 1.5 * wave(u)) if False else (flat(p, 1., 1.), p.rot('disc', 0, 0, 5 * wave(u)), hands(p, (-1.0, .86 + .10 * wave(u, 1), .10), (1.0, .86 - .10 * wave(u, 1), .10), (0, 0, 50), (0, 0, -50))), follow=())
f.clip('getup', .7, fn=lambda p, t, u: flat(p, .48 * (1 - key(t, (0, 0), (.5, .80, 'ease'), (.7, 1))), 0), events=dict(step=.1), follow=SW[:1])

# slice: pulls the loose slice out of himself, winds up behind the ear, throws it like a card
PULL = V3(.80, 1.16, .14)


def held(p, k):
    """The loose slice between the disc (k = 0) and the right hand (k = 1): k = 1 stands beside the head."""
    if k <= 0: return
    G = p.world()[0][p.sk.i('face')]; a = p.where('slice'); put(p, 'slice', lerp(a, p.where('handR', (.80, .56, .36)) + G @ V3(0, .30, .02), k), G @ rot((-10 * k, -8 * k, 45 * k)))


def tell_slice(p, t, u):
    k = key(t, (0, 0), (.14, -.12), (.42, 1, 'back'), (.70, 1)); s = tremble(t, .42, .5, .70); p.rot('lean', -8 * k, -12 * k, -8 * k); p.rot('face', 0, 6 * k, 8 * k + 2 * s); p.rot('disc', 0, 0, -14 * k); p.rot('jaw', 18 * k); p.rot('lidL', 24 * k); p.rot('lidR', -10 * k); hands(p, HL + V3(-.10, .22, .1) * k, lerp(HR, PULL, k) + V3(0, .10, .12) * bump(t, .10, .42), (0, 0, -40 + 20 * k), (-6 - 40 * k, 0, 8 - 26 * k)); held(p, max(k, 0)); p.size('slice', 1 + .30 * max(k, 0))


def do_slice(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.02, 0), (.12, 1, 'in'), (.40, 1), (.75, 0)); p.rot('lean', -8 * k + 12 * c, -12 * k + 34 * c, -8 * k + 6 * c); p.rot('face', 0, 6 * k - 14 * c, 8 * k - 6 * c); p.rot('disc', 0, 0, -14 * k + 60 * c); p.rot('jaw', 18 * k + 10 * c); p.rot('lidL', 24 * k); p.rot('lidR', -10 * k + 10 * c); o = 1 - max(min(k + c, 1), 0)
    hands(p, HL + V3(-.10, .22, .1) * k, PULL * k + V3(.30, .72, .82) * c + HR * o, (0, 0, -40 + 20 * k), (-6 - 40 * k + 60 * c, 0, 8 - 26 * k + 40 * c)); held(p, 1 if t < .13 else 0); p.size('slice', 1.3 if t < .11 else key(t, (.12, .01), (.62, .01), (.78, 1.12, 'back'), (.9, 1.)))


f.clip('tell_slice', .70, fn=tell_slice, follow=SW); f.clip('do_slice', .90, fn=do_slice, events=dict(fire=.11), follow=SW)


# scratch: holds the disc back with both hands until it screams, then the whole wheel spins on the spot like a coin
def tell_scratch(p, t, u): k = key(t, (0, 0), (.14, -.1), (.45, 1, 'back'), (.80, 1)); s = tremble(t, .40, .5, .80, 9.5); p.rot('disc', 0, 0, -120 * k + 5 * s); p.squash('lean', 1 - .20 * k); p.size('lean', 1 + .06 * k, 1, 1); p.rot('face', 0, 0, 8 * k + 2 * s); p.rot('jaw', 26 * k); p.rot('lidL', 26 * k); p.rot('lidR', 26 * k); hands(p, lerp(HL, (-.98, 1.06, .16), k), lerp(HR, (.98, 1.06, .16), k), (0, 0, -40 + 20 * k), (-6, 0, 8 - 20 * k)); p.size('cupL', 1 + .18 * k); p.size('cupR', 1 + .18 * k)      # noqa: E302,E704


def do_scratch(p, t, u):
    g = key(t, (0, 0), (.12, 20, 'in'), (1.0, 740, 'lin'), (1.25, 720, 'out')); k = key(t, (0, 1), (.14, 0)); c = key(t, (.04, 0), (.16, 1, 'back'), (1.0, 1), (1.3, 0)); p.rot('lean', 7 * c * np.cos(t * 13), 0, 7 * c * np.sin(t * 13)); p.rot('wheel', 0, g); p.rot('disc', 0, 0, -120 * k); p.squash('lean', 1 - .20 * k + .06 * c); p.size('lean', 1 + .06 * k, 1, 1); p.rot('face', 0, 0, 8 * k); p.rot('jaw', 26 * k + 22 * c); p.rot('lidL', 26 * k - 10 * c); p.rot('lidR', 26 * k - 10 * c); o = max(1 - k - c, 0)
    hands(p, V3(-.98, 1.06, .16) * k + V3(-1.08, .74, .12) * c + HL * o, V3(.98, 1.06, .16) * k + V3(1.08, .74, .12) * c + HR * o, (0, 0, -40 + 20 * k + 100 * c), (-6, 0, 8 - 20 * k - 60 * c)); p.size('cupL', 1 + .18 * k); p.size('cupR', 1 + .18 * k)


f.clip('tell_scratch', .80, fn=tell_scratch, follow=SW); f.clip('do_scratch', 1.35, fn=do_scratch, events=[(.18 + .14 * i, 'fire') for i in range(6)], follow=SW[1:])


def die(p, t, u):                                                                                                              # the record runs down: he circles like a dropped lid, faster and flatter, on his back
    a = key(t, (0, 0), (.25, 0), (1.05, 1, 'in'), (1.4, 1)); s = np.radians(key(t, (0, 0), (1.05, 900, 'in'), (1.4, 900))); w = key(t, (0, 0), (.12, -14, 'out'), (.35, -30), (1.05, -90, 'in'), (1.4, -90)); p.rot('lean', w, 0, 0); p.move('lean', y=.17 * a, z=.45 * a); q = 11 * bump(t, .2, 1.05); p.rot('wheel', q * np.cos(s), q * np.sin(s), 0); p.rot('disc', 0, 0, key(t, (0, 0), (1.1, 420, 'out'))); p.move('face', y=-.10 * a); p.squash('face', 1 - .22 * a); p.rot('jaw', key(t, (0, 0), (.15, 30, 'out'), (1.05, 10), (1.2, 18))); p.rot('lidL', key(t, (0, 0), (.15, -20), (.9, -10), (1.15, 90))); p.rot('lidR', key(t, (0, 0), (.15, -20), (.9, -10), (1.25, 90)))
    hands(p, lerp(HL, (-.98, .52, .10), ramp(t, .1, .9)), lerp(HR, (.98, .52, .10), ramp(t, .1, .9)), (0, 0, 60 * a), (0, 0, -60 * a)); p.move('cupL', x=-.10 * a); p.move('cupR', x=.10 * a); p.rot('band', 0, 0, 8 * a)


f.clip('die', 1.4, fn=die, events=dict(fall=.35, land=1.05), follow=SW[:1])

f.hit('wheel', 'box', (1.10, 1.10, .34), (0, 0, .03), 'soft'); f.hit('disc', 'sphere', .73, (0, 0, 0)); f.hit('cupL', 'sphere', .24, (-.03, 0, 0)); f.hit('cupR', 'sphere', .24, (.03, 0, 0)); f.hit('band', 'box', (.95, .34, .22), (0, .16, 0)); f.hit('handL', 'sphere', .20, (0, .07, 0)); f.hit('handR', 'sphere', .20, (0, .07, 0)); f.hit('jaw', 'sphere', .30, (0, -.06, 0), 'soft')
f.point('mouth', 'jaw', (0, .58, .26), model=True); f.point('slice', 'handR', (.80, .80, .34), model=True); f.point('rim', 'wheel', (0, .05, 0), model=True)

if __name__ == '__main__': f.main()
