"""GRAVE DANCER: a hoofer who did not let a small thing like his funeral end the run. His ribs are a toy xylophone, his grin is a keyboard, and his tap shoes (hot green) are what keeps him going: shoot the shoes and his legs go on without the floor."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403

f = Foe('gravedancer', 'GRAVE DANCER', 'Two left feet. Neither of them his.', floor=FLOOR, size=1.7, radius=.32, height=1.95, tex=1024, pen=.0058, accent='#ff4ac0', stats=dict(hp=90, speed=1.8), stride=.90, aim='head', aimLimit=(60, 30), outline=.95, pitch=6)
B = Biped(f, (0, .80, 0), (0, 1.00, 0), (0, 1.25, .0), (0, 1.335, .03), (-.150, 1.165, 0), (-.290, .965, .0), (-.365, .755, .045), (-.070, .775, 0), (-.088, .450, .015), (-.098, .125, -.012))
EY = V3(-.062, 1.470, .098)
for q, s in (('L', 1), ('R', -1)): m = V3(s, 1, 1); f.bone('eye' + q, 'head', EY * m); f.bone('lid' + q, 'head', EY * m); f.bone('tail' + q, 'hips', V3(-.090, .86, -.105) * m); f.bone('tip' + q, 'tail' + q, V3(-.105, .60, -.135) * m)
f.bone('hat', 'head', (.02, 1.615, -.02)); HR = B.ha * (-1, 1, 1); f.bone('cane', 'handR', HR + (.02, -.065, .03)); f.bone('tie', 'chest', (0, 1.205, .070))

# ---- bones: every long bone the same dog bone, knobs at both ends
def bone(a, b, r, k=1.5, n=6):                                                                                                    # noqa: E302
    a, b = V3(*a), V3(*b); L = np.linalg.norm(b - a); return turned([(0, -.4 * r), (k * r * .75, -.1 * r), (k * r, .5 * r), (k * r * .8, 1.3 * r), (r * .82, 2.6 * r), (r * .78, L * .5), (r * .82, L - 2.6 * r), (k * r * .8, L - 1.3 * r), (k * r, L - .5 * r), (k * r * .75, L + .1 * r), (0, L + .4 * r)], n, edge=99).at(a, R=look(b - a))


f.add('uarmL', bone(B.sh, B.el, .024), 'bone', 'armL', line=.9); f.add('farmL', bone(B.el, B.ha, .021), 'bone', 'foreL', line=.9); f.add('thighbL', bone(B.hi + (0, -.02, 0), B.kn, .029), 'bone', 'thighL', line=.9); f.add('shinbL', bone(B.kn, B.an, .025), 'bone', 'shinL', line=.9); f.add('kneeL', globe(B.kn + (0, .005, .034), (.030, .034, .022), 8, 5), 'bone', 'shinL', line=.7); f.mirror('uarmL', 'farmL', 'thighbL', 'shinbL', 'kneeL')
S = Sculpt(res=.0065, zone='bone', bone='hips'); S.pair(ell((-.072, .815, -.005), (.068, .066, .050), (0, 0, 24)), .02).add(ell((0, .775, .010), (.050, .034, .040)), .02).pair(ell((-.058, .812, .045), (.026, .030, .05)), .010, 'socket', op=1); f.sculpt('pelvis', S, tris=250, weights='hips')
VY = np.linspace(.86, 1.315, 8); f.add('spine', same([turned([(0, -.017), (.026, -.017), (.034, -.004), (.034, .006), (.024, .017), (0, .017)], 6, at=(0, y, -.020)) for y in VY]), 'bone', lambda V: (lambda k, h: dict(chest=k * (1 - h), hips=1 - k, head=h))(ss(.90, 1.02, V[:, 1]), .8 * ss(1.25, 1.33, V[:, 1])), line=.7, contact=.4)
f.add('cord', pipe([(0, 1.19, -.022), (0, 1.26, -.020), (0, 1.37, -.012)], [.019, .019, .021], 6, 4), 'bone', lambda V: (lambda h: dict(chest=1 - h, head=h))(ss(1.23, 1.33, V[:, 1])), line=.6, contact=.2)
RB = [(1.150, .150, .074, 'x1'), (1.098, .158, .084, 'x2'), (1.046, .150, .084, 'x3'), (.994, .134, .078, 'x4'), (.944, .112, .068, 'x5')]
for i, (y, w, d, z) in enumerate(RB):
    P = [(np.sin(a) * w, y - .010 * np.cos(a), np.cos(a) * d - .004) for a in np.linspace(-1.95, 1.95, 11)]; f.add('rib%d' % i, pipe(P, [.013, .017, .020, .020, .020, .017, .013], 5, 9, flat=.62, up=(0, 1, 0), cap='flat'), z, 'chest', line=.8, contact=.4, dens=1.1)
f.add('rails', merge(*[pipe([(s * .052, 1.17, .070), (s * .050, 1.05, .086), (s * .040, .93, .070)], .0085, 5, 5) for s in (-1, 1)]), 'gold', 'chest', line=.4, contact=.3)

# ---- gloves with fingers for the claps
S = Sculpt(res=.0056, zone='glove', bone='handL'); H = B.ha; d = (H - B.el) / np.linalg.norm(H - B.el); S.add(cone(H - d * .035, H + d * .012, .038, .030)).add(ell(H + d * .055, (.034, .050, .044), (0, 0, -20)), .014)
for z, l in ((.036, .088), (.012, .104), (-.012, .100), (-.036, .082)): a = H + d * .080 + (0, 0, z); S.add(cone(a, a + d * l * .52 + (0, 0, z * .22), .0155, .0145), .006).add(cone(a + d * l * .52 + (0, 0, z * .22), a + d * l + (.012, 0, z * .3), .0145, .0120), .004)
S.add(cone(H + d * .02 + (0, 0, .036), H + d * .072 + (.012, 0, .082), .0155, .0135), .008); S.groove(plane(-d, -(d @ (H - d * .004))), .004, .004); f.sculpt('gloveL', S, tris=340, weights='handL', dens=1.1); f.mirror('gloveL')

# ---- tap shoes: spats above, everything that glows below
S = Sculpt(res=.0062, zone='shoe', bone='footL'); A = B.an; S.add(ell(A + (0, -.075, .085), (.050, .040, .098))).add(ell(A + (0, -.055, .010), (.044, .058, .062)), .03).add(ell(A + (0, -.052, .140), (.046, .036, .048)), .02).add(box(A + (0, -.108, -.028), (.034, .018, .034), .008), .006, 'steel')
S.add(cone(A + (0, -.055, .006), A + (0, .035, -.002), .052, .036), .008, 'spat').add(box(A + (0, -.115, .110), (.040, .010, .064), .008), .004, 'steel').cut(box((0, -.2, 0), (2, .2, 2)), .0); f.sculpt('shoeL', S, tris=330, weights='footL', dens=1.1); f.mirror('shoeL')

# ---- the head: a light bulb with a keyboard in it
S = Sculpt(res=.0064, zone='bone', bone='head'); S.add(ell((0, 1.500, -.010), (.140, .142, .142))).add(ell((0, 1.415, .045), (.098, .070, .085)), .04).pair(ell((-.092, 1.425, .060), (.040, .026, .046)), .02).pair(ell((-.062, 1.560, .100), (.050, .018, .030), (0, 0, 8)), .018)
S.pair(ell((-.062, 1.470, .128), (.046, .050, .050)), .008, 'socket', op=1).cut(ell((-.013, 1.418, .140), (.011, .022, .040), (0, 0, -16)), .003, 'socket').cut(ell((.013, 1.418, .140), (.011, .022, .040), (0, 0, 16)), .003, 'socket')
S.add(ell((0, 1.330, .040), (.092, .046, .086)), .008, 'bone', 'jaw').pair(tube([(-.074, 1.335, .030), (-.090, 1.365, -.020), (-.098, 1.425, -.030)], [.026, .022, .020]), .015, 'bone', 'jaw').cut(extrude((0, 0, .12), [(-.092, 1.392), (-.050, 1.378), (.050, 1.378), (.092, 1.392), (.080, 1.348), (0, 1.330), (-.080, 1.348)], .078, .004), .004, 'socket', 'head'); f.sculpt('skull', S, tris=800, weights=Soft(.012), dens=1.35)
f.add('keys', teeth([(-.088, 1.392, .086), (-.050, 1.380, .118), (0, 1.377, .130), (.050, 1.380, .118), (.088, 1.392, .086)], 9, .030, (0, -1, .04), .0118, sharp=False, k=4, jitter=.04, gap=.02, flat=.5, shrink=.1), 'key', 'head', line=.4, contact=.3, dens=1.2)
f.add('keysl', teeth([(-.080, 1.340, .084), (-.045, 1.330, .112), (0, 1.327, .124), (.045, 1.330, .112), (.080, 1.340, .084)], 8, .026, (0, 1, .04), .0118, sharp=False, k=4, jitter=.04, gap=.02, flat=.5, shrink=.1), 'key', 'jaw', line=.4, contact=0, dens=1.2)
for q, s in (('L', 1), ('R', -1)): zeye(f, 'ball' + q, EY * (s, 1, 1), .043, 'eye' + q, (0, s * -4, 0), .80, '#ff4ac0', .34, .56, lid='bonelid', lidopen=(26, 12)[q == 'R'], lidbone='lid' + q, tilt=s * -8, n=12, glow=.75, dens=1.5)
f.add('browL', pipe([(-.112, 1.548, .098), (-.070, 1.575, .122), (-.030, 1.560, .134)], [.006, .012, .007], 5, 6), 'coat', 'head', line=.4, contact=.3); f.mirror('browL')

# ---- hat, tie, coat, cane
bend = lambda V: V + np.stack([.55 * np.clip(V[:, 1] - 1.64, 0, 1) ** 1.6, 0 * V[:, 0], -.25 * np.clip(V[:, 1] - 1.64, 0, 1) ** 1.6], 1)      # noqa: E731
HAT = turned([(0, 1.615), (.105, 1.610), (.190, 1.622), (.196, 1.634), (.108, 1.634), (.104, 1.70), (.118, 1.84), (.134, 1.875), (.126, 1.888), (.05, 1.876), (0, 1.880)], 16, zones=['hat', 'hat', 'hat', 'hat', 'band', 'hat', 'hat', 'hat', 'hat', 'hat'], shape=lambda a, y: 1 + .02 * np.cos(a * 3 + y * 40)).warp(bend).at((0, -1.615, 0)).at((-.012, 1.600, -.022), (-9, 0, 9)); f.add('hat', HAT, 'hat', 'hat', line=1., contact=.6)
FL = V3(.080, 1.690, .088); f.add('flower', merge(*[globe(FL + (.024 * np.cos(a), .024 * np.sin(a), -.010 * np.cos(a)), (.0175, .0175, .011), 6, 4) for a in np.arange(5) / 5 * TAU]), 'petal', 'hat', line=.5, contact=.3); f.add('bud', globe(FL + (.003, 0, .010), .014, 6, 4), 'gold', 'hat', line=.4, contact=.2)
f.add('tie', merge(*[plate([(s * .008, -.014), (s * .078, -.040), (s * .092, 0), (s * .078, .040), (s * .008, .014)], .026, .007, at=(0, 1.205, .078)) for s in (-1, 1)], globe((0, 1.205, .084), (.018, .020, .018), 7, 5)), 'tie', 'tie', line=.8, contact=.4)


def coat(u, v):
    """Back and flanks of a tail coat: u from its left lapel round the back to the right one, v from collar to hem."""
    a = np.pi + (u - .5) * 3.75; k = np.abs(u - .5) * 2; bot = .88 - .02 * k; y = 1.205 + (bot - 1.205) * v; w = .172 - .045 * v + .012 * np.sin(np.pi * v); return np.stack([np.sin(a) * (w + .012 * k * (1 - v)), y + .030 * k ** 3 * (1 - v) ** 2, np.cos(a) * (.112 - .02 * v) - .008], 1)
f.add('coat', sheet(coat, 11, 4, .020, zones=('lining', 'coat')), 'coat', lambda V: (lambda k: dict(chest=k, hips=1 - k))(ss(.88, 1.0, V[:, 1])), line=1., contact=.5, wobble=lambda V: .2 * ss(1.0, .88, V[:, 1]))                    # noqa: E305
f.add('lapelL', plate([(-.020, 1.225), (-.075, 1.235), (-.142, 1.150), (-.118, 1.120), (-.134, 1.095), (-.092, .985), (-.078, 1.00)], .016, .005, rings=1).warp(lambda V: np.stack([V[:, 0], V[:, 1], .092 - .55 * np.clip(np.abs(V[:, 0]) - .055, 0, 1) + V[:, 2]], 1)), 'lining', 'chest', line=.8, contact=.4); f.mirror('lapelL')
f.add('tailL', sheet(lambda u, v: np.stack([-.012 - .125 * u * (1 - .55 * v ** 2) - .02 * v, .905 - .43 * v + .03 * u * v, -.112 - .030 * np.sin(np.pi * u) - .060 * v ** 1.5], 1), 2, 5, .018, zones=('lining', 'coat')), 'coat', lambda V: (lambda h, k: dict(hips=1 - h, tailL=h * (1 - k), tipL=h * k))(ss(.90, .82, V[:, 1]), ss(.70, .54, V[:, 1])), line=1., contact=.4, wobble=lambda V: .4 * ss(.8, .5, V[:, 1])); f.mirror('tailL')
f.add('shoulderL', globe(B.sh + (.004, .012, -.004), (.062, .046, .062), 9, 6), 'coat', 'chest', line=.9, contact=.5); f.mirror('shoulderL')
CN = HR + V3(.020, -.065, .030); f.add('cane', pipe([CN + (0, 0, -.16), CN + (0, 0, .62)], [.0125, .0125], 7, 3, cap='flat', smooth=False), 'cane', 'cane', line=.8, contact=.3); f.add('knob', globe(CN + (0, 0, -.185), .034, 9, 6), 'gold', 'cane', line=.8, contact=.4); f.add('ferrule', pipe([CN + (0, 0, .60), CN + (0, 0, .665)], [.018, .014], 7, 2), 'gold', 'cane', line=.6, contact=.3)

# ---- colors: warm ivory under a hot pink coat, cold blue in the depths
N0 = dict(grime=0, scuff=0)
f.coat('bone', '#fff2cc', shade='#a884d8', hi='#ffffff', shine=.15, glow=.10, dots=.8, solid=.4, grime=.1, scuff=0); f.coat('bonelid', '#ffe0b0', shade='#a884d8', **N0); f.coat('socket', '#4a1268', shade='#2a0840', light=0, crease=0, ao=.4, **N0); f.coat('key', '#fffdf2', shade='#c8b4e4', shine=.5, glow=.3, ao=0, crease=0, **N0)
f.coat('glove', '#28d4e8', shade='#1868b8', hi='#d8fcff', **N0); green(f, 'shoe', glow=.95); f.coat('spat', '#fff6e8', shade='#b090d0', **N0); f.coat('steel', '#c8d4f8', shade='#5a6ab8', shine=.6, **N0); f.coat('gold', '#ffd040', shade='#c8602a', hi='#fff8c0', shine=.5, **N0)
f.coat('coat', '#f02a94', shade='#8a127a', hi='#ffb8dc', dots=.85, shine=.05, **N0); f.coat('lining', '#7a3af0', shade='#3a1498', hi='#d0b0ff', **N0); f.coat('hat', '#7a3af0', shade='#3a1498', hi='#d0b0ff', shine=.10, **N0); f.coat('band', '#28d4e8', shade='#1868b8', **N0); f.coat('petal', '#ff8ad0', shade='#c03a98', **N0); f.coat('tie', '#28d4e8', shade='#1868b8', hi='#d8fcff', **N0); f.coat('cane', '#fff6e8', shade='#b090d0', **N0)
for z, c, d in (('x1', '#ff4a5a', '#a0184a'), ('x2', '#ff9a2a', '#b84a2a'), ('x3', '#30d890', '#187888'), ('x4', '#38b0ff', '#2050b8'), ('x5', '#b060ff', '#5a28a8')): f.coat(z, c, shade=d, shine=.4, glow=.15, dots=.6, **N0)


@f.under
def pattern(t):
    x, y, z = t.P.T; m = t.at('tie'); t.fill(m * (np.hypot(np.mod(x + .5, .036) - .018, np.mod(y, .036) - .018) < .0075), '#ffffff'); c = t.at('coat'); t.fill(c * t.bands(np.arctan2(x, -z) * .16, .046, .16), '#ff6ab8'); n = t.at('cane'); t.fill(n * t.bands(z + .35 * np.arctan2(x - CN[0], y - CN[1]) * .10, .11, .5), '#f02a94')
    for i, (yy, w, d, zz) in enumerate(RB): k = t.at(zz); [t.fill(k * t.edge(np.hypot(np.abs(x) - q, y - yy) - .0055) * (z > 0), '#fff8d0') for q in (.050,)]
    b = t.at('spat'); [t.fill(b * t.edge(np.linalg.norm(t.P - (A + V3(-.050 + .006 * k, -.035 + .028 * k, .012)), axis=1) - .0075), '#f02a94') for k in range(3)]; s = t.at('shoe'); t.fill(s * t.edge(np.abs(np.mod(z - A[2], .030) - .015) - .0045) * (np.abs(x + .098) < .024) * (z - A[2] > .045) * (z - A[2] < .115) * (y > .055), '#2f8a14')
    sk = t.at('skull') * t.at('bone'); t.fill(sk * ss(.040, .012, np.linalg.norm((np.abs(x) - .100, y - 1.425, z - .085), axis=0)) * .9, '#ff9ac8')


@f.over
def drawings(t):
    x, y, z = t.P.T; k = t.at('key'); t.fill(k * t.at('keys') * t.edge(np.abs(np.mod(np.arctan2(x, z - .02) + .13, .26) - .13) - .026) * (y > 1.372), '#1a0a30')                    # the black keys
    [t.stroke([V3(s * .030 + .01, 1.605, .085), V3(s * .062, 1.60, .075), V3(s * .075, 1.575, .085)], .004, '#a884d8', on='skull') for s in (1,)]; q = [(.075, 1.62, .03), (.060, 1.585, .078), (.082, 1.560, .080), (.066, 1.535, .108)]; t.stroke(q, .0035, '#7a4ab0', on='skull', smooth=False)
    t.decal((-.098, 1.415, .10), (-.7, 0, 1), .050, lambda cv: cv.brush([(np.cos(a) * (6 + 5.2 * a), np.sin(a) * (6 + 5.2 * a)) for a in np.linspace(0, 6.6, 22)], 5, '#f02a94'), on='skull', depth=.05); [t.stitch([V3(-.15, 1.13, .10), V3(-.16, 1.05, .06)], on='coat', color='#ffd0f0') for _ in (0,)]
    g = t.at('gloveL'); d_ = (H - B.el) / np.linalg.norm(H - B.el); [t.stroke([H + d_ * .040 + V3(-.034, 0, zz), H + d_ * .075 + V3(-.034, 0, zz * 1.1)], .0032, '#0e4a88', on='gloveL') for zz in (-.020, 0, .020)]


# ================================================================================================ moves
F0 = V3(-.115, .125, .0); FM = V3(-1, 1, 1)
D0 = B(hip=(0, -.050, 0), hr=(0, 0, 0), cr=(-3, 0, 0), dr=(2, 0, 0), jaw=2., l=V3(-.40, .84, .14), r=V3(.34, .92, .26), pl=(-.8, -.3, -1), pr=(.8, -.3, -1), wl=(-30, 0, -50), wr=(-20, 0, 0), a=F0, b=F0 * FM, ya=-22, yb=22, lid=(8, 14))
SW = [(['tailL', 'tipL'], 2.4, .22), (['tailR', 'tipR'], 2.4, .22), ('hat', 3.4, .3, .4), ('tie', 4., .25, .6)]


def out(p, q, cane=(58, 0, 0), sp=None):
    """Pose, then the cane at a fixed attitude (degrees from +Z: x 90 = straight down)."""
    B.put(p, q); g = p.world()[0][0]; p.face('cane', g @ rot(cane)) if cane is not None else p.size('cane', .01); return p


def grooveq(u, k=1.):
    """The swing he is never without: weight from foot to foot, a snap on two and four."""
    s = wave(u, 1); d = abs(np.sin(TAU * u)); return B(D0, hip=(.045 * s * k, -.055 + .022 * d * k, 0), hr=(0, 7 * s * k, 7 * s * k), cr=(-3, -10 * s * k, -11 * s * k), dr=(2 - 4 * d, 6 * s * k, 11 * s * k), l=V3(-.40 + .03 * s, .86 + .05 * d, .16), jaw=2 + 6 * d, ta=-0., tb=0., lid=(8 + 64 * bump(u, .60, .68), 14 + 64 * bump(u, .62, .70)))


def idle(p, t, u): out(p, grooveq(u), (62 + 5 * wave(u, 1), 14 * wave(u, 1), 0))                                                  # noqa: E302
f.clip('idle', 2.0, loop=True, fn=idle, follow=SW)


def move(p, t, u):                                                                                                                # one tap step per half second: the free foot brushes, the toes come down first
    ft = B.walk(u, .90, .11, .54, 26, .010); s = -np.cos(TAU * (u - .08)); d = abs(np.sin(TAU * (u - .06))); q = B(D0, hip=(.030 * s, -.075 + .050 * d, 0), hr=(0, 14 * s, 6 * s), cr=(-7, -20 * s, -8 * s), dr=(-2, 8 * s, 10 * s), l=V3(-.40, .98 + .10 * s, .10 + .12 * s), r=V3(.38, 1.02 - .06 * s, .24 - .10 * s), jaw=4 + 8 * d, ya=-14, yb=14, **ft); out(p, q, (40 + 30 * s, 0, 0))


f.clip('move', 1.0, loop=True, fn=move, events=[(0., 'step'), (.5, 'step')], follow=SW)


def tap(p, t, u):                                                                                                                 # four taps a loop: heel, toe, heel, toe, arms like windmills
    n = int(u * 4) % 4; w = (u * 4) % 1; h = np.sin(np.pi * w) ** 1.3; s = -1 if n < 2 else 1; k = wave(u, 1); a, b = F0 + 0, F0 * FM; ta = tb = 0.; f1 = V3((0, .06, .10)[0], .115 * h, .13 * (1 if n % 2 else -.5) * h)
    if s < 0: a = a + f1 * (-1, 1, 1) + (-.05 * h, 0, 0); ta = (-34 if n % 2 else 40) * h
    else: b = b + f1 + (.05 * h, 0, 0); tb = (-34 if n % 2 else 40) * h
    q = B(D0, hip=(-.05 * s * (.6 + .4 * h), -.075 + .055 * h, 0), hr=(0, 10 * k, -6 * s), cr=(-10, -16 * k, 9 * s), dr=(-6 + 8 * h, 0, -10 * s), l=V3(-.52, 1.20 + .20 * k, .08), r=V3(.52, 1.20 - .20 * k, .08), pl=(-.4, -1, -.4), pr=(.4, -1, -.4), wl=(0, 0, -20), wr=(0, 0, 0), jaw=14 * h, a=a, b=b, ta=ta, tb=tb, lid=(-6, -6)); out(p, q, (-10, 360 * u, 0))


f.clip('tap', 1.0, loop=True, fn=tap, events=[(0., 'step'), (.25, 'step'), (.5, 'step'), (.75, 'step')], follow=SW)


def clap(p, t, u):                                                                                                                # hands high, cane under the arm; claps on both beats
    c = np.cos(TAU * u * 2) * .5 + .5; c = c ** 2.2; s = wave(u, 1); q = B(D0, hip=(.04 * s, -.05 + .03 * (1 - c), 0), hr=(0, 0, 5 * s), cr=(-6, 0, -6 * s), dr=(-8 + 8 * c, 0, 9 * s), l=V3(-.055 - .24 * (1 - c), 1.46 - .03 * c, .34), r=V3(.055 + .24 * (1 - c), 1.46 - .03 * c, .34), pl=(-1, -.6, 0), pr=(1, -.6, 0), wl=(-40, 0, 10), wr=(-40, 0, -10), jaw=16 * (1 - c), ta=14 * (1 - c) * (s > 0), tb=14 * (1 - c) * (s <= 0)); out(p, q, None)


f.clip('clap', 1.0, loop=True, fn=clap, follow=SW)
SL_ = B(D0, hip=(-.10, -.20, 0), hr=(0, 0, 16), cr=(-6, 0, 14), dr=(0, 0, -20), l=V3(-.62, 1.20, .05), r=V3(.52, .78, .10), a=V3(-.16, .125, 0), b=V3(.60, .125, .0), tb=-28, ya=-10, yb=60, jaw=18, lid=(30, 30), pl=(-.4, -1, -.3), pr=(.4, -1, -.3))
f.clip('slide', .8, fn=lambda p, t, u: out(p, B.seq(t, (0, grooveq(0.)), (.12, B(D0, hip=(.08, -.14, 0), hr=(0, 0, -8))), (.30, SL_, 'back'), (.58, SL_), (.8, grooveq(0.))), lerp(V3(62, 0, 0), V3(90, 0, 0), bump(u, .1, .9))), follow=SW)
KB = B(D0, hip=(.05, -.03, -.06), hr=(-10, -24, 0), cr=(-16, -20, -10), dr=(10, 36, 4), l=V3(-.50, 1.44, .06), r=V3(.54, 1.26, -.08), a=V3(-.10, .40, -.40), ta=70, b=F0 * FM, jaw=20, lid=(-10, -10), pl=(-.4, -1, -.3), pr=(.4, -1, -.3)); KF = B(D0, hip=(.03, -.01, .02), hr=(-22, 10, 0), cr=(-22, 14, 6), dr=(24, -14, 0), l=V3(-.56, 1.02, -.20), r=V3(.50, 1.30, .12), a=V3(-.06, 1.02, .62), ta=-70, b=F0 * FM, tb=20, jaw=28, lid=(-14, -14), pl=(-.4, -1, -.3), pr=(.4, -1, -.3))
f.clip('tell_kick', .6, fn=lambda p, t, u: (out(p, B.seq(t, (0, grooveq(0.)), (.10, B(D0, hip=(0, -.12, 0), cr=(10, 0, 0))), (.38, KB, 'back'), (.6, KB)), lerp(V3(62, 0, 0), V3(-40, 40, 0), ramp(t, .1, .35))), p.rot('thighL', 5 * tremble(t, .38, .45, .6))), follow=SW)
f.clip('do_kick', .7, fn=lambda p, t, u: out(p, B.seq(t, (0, KB), (.20, KF, 'in'), (.34, B(KF, a=V3(-.06, 1.06, .60), hr=(-26, 10, 0)), 'out'), (.7, grooveq(0.))), lerp(V3(-40, 40, 0), V3(62, 0, 0), ramp(t, .1, .6))), events=dict(strike=.20), follow=SW)
UPS = B(D0, root=(0, .30, 0), rr=(-46, 0, 0), hip=(0, 0, 0), dr=(26, 0, 0), l=V3(-.60, 1.30, .1), r=V3(.60, 1.30, .1), a=V3(-.12, .50, .52), b=V3(.12, .34, .60), ta=-40, tb=-40, jaw=30, lid=(-16, -16), pl=(-.4, -1, -.3), pr=(.4, -1, -.3))


def floorq(u):                                                                                                                    # on his back, the legs run on without the floor
    a, b = TAU * (u * 2), TAU * (u * 2 + .5); return B(D0, root=(0, .13, .38), rr=(-82, 0, 0), hip=(0, 0, 0), hr=(0, 0, 4 * wave(u, 2)), cr=(18, 0, 6 * wave(u, 1)), dr=(34, 0, 10 * wave(u, 1)), l=V3(-.52, 1.00 + .06 * wave(u, 2), .02), r=V3(.52, 1.00 - .06 * wave(u, 2), .02), pl=(-.4, -1, 0), pr=(.4, -1, 0), a=V3(-.09, .30 + .13 * np.cos(a), .42 + .16 * np.sin(a)), b=V3(.09, .30 + .13 * np.cos(b), .42 + .16 * np.sin(b)), ka=(0, 1, .6), kb=(0, 1, .6), ta=20 * np.sin(a), tb=20 * np.sin(b), jaw=14 + 10 * wave(u, 4), lid=(-16, -16))


f.clip('slip', 1.0, fn=lambda p, t, u: out(p, B.seq(t, (0, grooveq(0.)), (.10, B(D0, hr=(-8, 0, 0), jaw=28, lid=(-16, -16), l=V3(-.6, 1.2, .1), r=V3(.6, 1.2, .1))), (.34, UPS, 'out'), (.60, B(floorq(0.), root=(0, .11, .38)), 'in'), (.70, B(floorq(0.), root=(0, .20, .36)), 'out'), (.82, floorq(0.), 'in'), (1.0, floorq(0.))), (0, 90, 0)), events=dict(land=.60), follow=SW)
f.clip('floor', 1.0, loop=True, fn=lambda p, t, u: (out(p, floorq(u), (0, 90, 0)), spin_eyes(p, u, 22, 1)), follow=SW)
f.clip('up', .7, fn=lambda p, t, u: (out(p, B.seq(t, (0, floorq(0.)), (.16, B(floorq(0.), a=V3(-.1, .62, .60), b=V3(.1, .62, .60), rr=(-96, 0, 0)), 'ease'), (.40, B(D0, root=(0, .12, 0), hip=(0, 0, 0), a=V3(-.15, .20, .05), b=V3(.15, .20, .05), l=V3(-.5, 1.4, .1), r=V3(.5, 1.4, .1)), 'out'), (.52, B(D0, hip=(0, -.16, 0)), 'in'), (.7, grooveq(0.))), lerp(V3(0, 90, 0), V3(62, 0, 0), ramp(u, .3, .9)))), follow=SW)


def spawn(p, t, u):                                                                                                               # drilled up out of the ground, turning; the hat comes later
    y = key(t, (0, -1.95), (.50, .22, 'out'), (.72, 0, 'in'), (.82, 0)); a = key(t, (0, -720), (.72, 0, 'out')); q = B.seq(t, (0, B(D0, l=V3(-.10, 1.20, .16), r=V3(.10, 1.20, .16), a=V3(-.06, .125, 0), b=V3(.06, .125, 0))), (.45, B(D0, l=V3(-.10, 1.20, .16), r=V3(.10, 1.20, .16), a=V3(-.06, .10, 0), b=V3(.06, .10, 0), ta=40, tb=40)), (.76, B(D0, hip=(0, -.17, 0), l=V3(-.62, 1.20, .1), r=V3(.62, 1.20, .1), pl=(-.4, -1, -.3), pr=(.4, -1, -.3), jaw=22), 'out'), (1.1, grooveq(0.)))
    q['root'] = (0, y, 0); out(p, q, (62, 0, 0)); p.turn('root', rot((0, a, 0))); p._w = None; g = p.world()[0][0]; p.face('cane', g @ rot((62, 0, 0))); p.move('hat', y=key(t, (.40, 0), (.62, .52, 'out'), (.92, 0, 'in')))


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.72), follow=SW, floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: (out(p, B.mix(grooveq(0.), B(D0, hip=(0, -.03, -.07), cr=(-16, 14, 0), dr=(-20, -10, 12), jaw=30, l=V3(-.58, 1.14, .1), r=V3(.52, 1.12, .1), lid=(-14, -14)), hit(u))), p.move('hat', y=.10 * hit(u))), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(D0, hip=(.05 * wave(u, 1), -.12, .03 * wave(u, 1, .25)), hr=(4, 0, 9 * wave(u, 1)), cr=(8 * wave(u, 1, .25), 0, 12 * wave(u, 1)), dr=(12 * wave(u, 1, .25), 0, 22 * wave(u, 1, .1)), jaw=18, l=V3(-.40, .74, .06 * wave(u, 1)), r=V3(.42, .80, .16 - .06 * wave(u, 1)), wl=(0, 0, 0), lid=(16, 20)), (80, 0, 0)), spin_eyes(p, u, 26, 2)), follow=SW)


def taunt(p, t, u):                                                                                                               # lifts the hat, bows, the hat goes back on
    bow = B(D0, hip=(0, -.06, -.08), hr=(24, 0, 0), cr=(26, 0, 0), dr=(-16, 0, 8), r=V3(.50, .92, .20), l=V3(-.36, 1.02, .62), a=F0 + (0, 0, .20), ta=-24, jaw=10, lid=(40, 40)); up = B(D0, l=V3(-.20, 1.72, .12), dr=(-6, 0, -8), jaw=20, pl=(-1, -.2, -.2)); q = B.seq(t, (0, grooveq(0.)), (.25, up, 'out'), (.36, up), (.62, bow, 'ease'), (.86, bow), (1.10, up, 'ease'), (1.3, grooveq(0.))); out(p, q, lerp(V3(62, 0, 0), V3(84, 0, 0), bump(u, .2, .9)))
    k = ramp(t, .28, .36) * (1 - ramp(t, 1.04, 1.12))
    if k > 0: at = p.where('handL') + p.world()[0][p.sk.i('handL')] @ V3(-.02, -.10, .02); h0 = p.where('hat'); put(p, 'hat', lerp(h0, at, k)); p.rot('hat', 0, 0, 0)


f.clip('taunt', 1.3, fn=taunt, follow=[c for c in SW if c[0] != 'hat'])
_R = np.random.default_rng(7); HEAP = dict(hips=((0, .10, -.02), (20, 40, 0)), chest=((.02, .19, .03), (74, 20, 0)), head=((-.04, .27, .16), (6, -14, 12)), armL=((-.30, .05, .14), (0, 30, 80)), foreL=((-.52, .05, .22), (0, 70, 88)), handL=((-.44, .06, .42), (70, 20, 0)), armR=((.30, .05, .04), (0, 10, -84)), foreR=((.30, .05, .34), (80, 30, 0)), handR=((.50, .07, .26), (60, -40, 0)), thighL=((-.22, .06, -.22), (80, -30, 0)), shinL=((-.40, .05, -.04), (84, 50, 0)), footL=((-.34, .125, .56), (0, -40, 0)), thighR=((.22, .06, -.24), (78, 36, 0)), shinR=((.46, .05, -.10), (86, -60, 0)), footR=((.32, .125, .58), (0, 34, 0)), hat=((.0, .47, .12), (-12, 20, 16)), cane=((.62, .03, -.05), (0, -20, 0)))


def die(p, t, u):                                                                                                                 # one last pose, then he remembers what he is: everything lets go at once
    q = B.seq(t, (0, grooveq(0.)), (.16, B(D0, l=V3(-.56, 1.50, .1), r=V3(.56, 1.50, .1), jaw=30, dr=(-14, 0, 0), lid=(-16, -16), hip=(0, .03, 0), ta=20, tb=20, pl=(-.4, -1, -.3), pr=(.4, -1, -.3)), 'out'), (.34, B(D0, l=V3(-.56, 1.46, .1), r=V3(.56, 1.46, .1), jaw=8, dr=(6, 0, 0), lid=(-16, -16), pl=(-.4, -1, -.3), pr=(.4, -1, -.3)))); out(p, q, (0, 60, 0)); A0, T0 = [np.array(x) for x in p.world()]
    if t <= .30: return
    from foekit_anim import _ortho; from scipy.spatial.transform import Rotation as Ro                                            # noqa: E401,E702
    for b in ['hips', 'chest', 'head', 'armL', 'foreL', 'handL', 'armR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'hat', 'cane']:
        i = p.sk.i(b); at, dg = HEAP[b]; h = T0[i][1]; dl = .30 + .10 * min(h, 1.6) * (.9 if b != 'hat' else 1.6); T = .11 + .20 * np.sqrt(max(h, .1)); k = np.clip((t - dl) / T, 0, 1); bo = .07 * np.sin(np.pi * np.clip((t - dl - T) / .16, 0, 1)) * (b not in ('footL', 'footR')); R0 = Ro.from_matrix(_ortho(A0[i])); R1 = Ro.from_matrix(rot(dg)); M = (R0 * Ro.from_rotvec((R0.inv() * R1).as_rotvec() * k)).as_matrix(); x = lerp(T0[i], V3(*at), k); x[1] = h + (at[1] - h) * k * k + bo; p.D[i] = None; p.c[i, :3] = 0; put(p, b, x, M)
    p.rot('jaw', 14 * bump(t, .80, .95) + 10 * bump(t, .98, 1.1)); [p.rot('lid' + s, 60 * ramp(t, 1.0, 1.2)) for s in 'LR']


f.clip('die', 1.3, fn=die, events=dict(land=.72), follow=SW[:2])
f.hit('footL', 'sphere', .165, (0, -.03, .06), 'weak'); f.hit('footR', 'sphere', .165, (0, -.03, .06), 'weak'); f.hit('head', 'capsule', (.19, .62), (0, .30, .01)); f.hit('chest', 'box', (.42, .42, .32), (0, .07, 0)); f.hit('hips', 'box', (.34, .50, .34), (0, -.14, -.04)); f.hit('handL', 'sphere', .16, (0, -.06, .02)); f.hit('handR', 'sphere', .16, (0, -.06, .05)); f.hit('root', 'box', (.52, .60, .34), (0, .40, .02))
f.point('shoeL', 'footL', B.an + (0, -.06, .07), model=True); f.point('shoeR', 'footR', (B.an + (0, -.06, .07)) * FM, model=True); f.point('mouth', 'jaw', (0, 1.36, .14), model=True)

if __name__ == '__main__': f.main()
