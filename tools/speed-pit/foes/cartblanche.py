"""CART BLANCHE: a rusty shopping cart that thinks it is a bull. Baguettes for horns, a broom for a mane, one wonky wheel, a soft pink belly."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
import numpy as np

f = Foe('cartblanche', 'CART BLANCHE', 'No brakes. No list. No mercy.', floor=1, size=1.5, radius=.55, height=1.45, tex=1024, pen=.0068, accent='#ff3f8e', stats=dict(hp=180, speed=1.65), stride=1.32, aim='head', aimLimit=(45, 25), outline=1., pitch=6)
AX, LEG = .105, dict(B=((.250, .60, -.52), (.300, .24, -.76)), F=((.190, .68, .22), (.262, .24, .30)))                               # wheel radius; hip and caster of the hind and front legs (right side)
f.bone('root', None, (0, 0, 0)); f.bone('base', 'root', (0, AX, -.76)); f.bone('body', 'base', (0, .74, -.12)); f.bone('junk', 'body', (0, .80, -.10)); f.bone('belly', 'body', (0, .56, -.12))
f.bone('neck', 'body', (0, .90, .36)); f.bone('head', 'neck', (0, .97, .58)); f.bone('jaw', 'head', (0, .86, .70))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('horn' + S_, 'head', (s * .17, 1.10, .66)); f.bone('ear' + S_, 'head', (s * .19, 1.03, .62))
f.bone('handle', 'body', (0, .98, -.70)); f.bone('tail', 'handle', (0, 1.13, -.93)); f.bone('tail1', 'tail', (0, .96, -.97)); f.bone('tail2', 'tail1', (0, .80, -.98))
for e, (hip, ca) in LEG.items():
    for s, S_ in ((-1, 'L'), (1, 'R')): k = e + S_; f.bone('leg' + k, 'body', (s * hip[0], hip[1], hip[2])); f.bone('fork' + k, 'leg' + k, (s * ca[0], ca[1], ca[2])); f.bone('wheel' + k, 'fork' + k, (s * ca[0], AX, ca[2] - .045))


# ---- the basket: real wire, few and fat. q(z, h): half width and height of the wall at z, h = 0 bottom .. 1 rim
def q(z, h): k = (z + .72) / 1.12; b = .52 + .13 * k; return (.325 - .095 * k) * (.80 + .20 * h), b + (.985 + .02 * k - b) * h                                                                                    # noqa: E302,E704


def loop(h, r, n=4):                                                                                                            # its left half; the mirror shares the paint
    (a, y), (b, Y) = q(.40, h), q(-.72, h); return pipe([(0, y, .40), (.05 - a, y, .40), (-a, y, .35), (-b, Y, -.67), (.05 - b, Y, -.72), (0, Y, -.72)], r, n, 6, smooth=False, cap='flat')


def hoop(z): (a, y1), (b, y0) = q(z, 1), q(z, 0); m, ym = q(z, .5); return wire([(-a, y1, z), (-m, ym, z), (-b, y0 + .035, z), (-b + .04, y0, z), (b - .04, y0, z), (b, y0 + .035, z), (m, ym, z), (a, y1, z)], .0105, 4, 8, smooth=False)    # noqa: E302,E704


def post(x, z): w, y1 = q(z, 1); b, y0 = q(z, 0); return wire([(x * w, y1, z), (x * b, y0, z)], .0105, 4, 2, smooth=False)                                                                                              # noqa: E302,E704


f.add('rimL', loop(1, .021, 6), 'wire', 'body', contact=.5); f.add('railsL', merge(loop(.66, .011), loop(.33, .011), loop(0, .015)), 'wire', 'body', line=.6, contact=0); f.mirror('rimL', 'railsL')
f.add('hoops', same([hoop(z) for z in np.linspace(-.58, .27, 7)]), 'wire', 'body', line=.6, contact=0)
f.add('postsB', same([post(x, -.72) for x in (-.6, -.2, .2, .6)]), 'wire', 'body', line=.6, contact=0); f.add('postsF', same([post(x, .40) for x in (-.62, .62)]), 'wire', 'body', line=.6, contact=0)

# ---- what it carries: trash bags swollen to a bull's hump, a leek; and the belly nobody should see
S = Sculpt(res=.017, zone='junk')
S.add(ell((0, .80, -.12), (.225, .215, .56))).add(ell((.01, 1.02, .13), (.215, .175, .235), (0, 12, 0)), .05).add(ell((-.04, .96, -.26), (.215, .150, .24)), .04, 'junk2').add(ell((.07, .92, -.53), (.17, .13, .17)), .03, 'junk')
S.disp(lambda P: .030 * (np.abs(noise(P * (1, .8, 1), 7, 1, 3) - .5) * 2 - .3))
f.sculpt('junk', S, tris=520, weights='junk', wobble=.35, dens=.75)
f.add('knots', merge(horn((.03, 1.16, .10), (.10, 1.29, .05), .05, (0, .02, 0), 5, 3, .5), horn((.01, 1.16, .10), (-.07, 1.27, .07), .05, (0, .02, 0), 5, 3, .5)), 'junk', 'junk', wobble=.6, line=.7)
f.add('leek', pipe([(-.12, .98, -.38), (-.17, 1.14, -.47), (-.21, 1.25, -.53)], [.036, .034, .046], 7, 4), 'leek', 'junk', line=.8)
f.add('leaves', merge(*[horn((-.205, 1.23, -.525), t, .046, b, 5, 4, .30, .55) for t, b in (((-.36, 1.36, -.52), (.02, .05, 0)), ((-.22, 1.44, -.70), (0, .03, .03)), ((-.10, 1.40, -.50), (0, .03, 0)))]), 'leaf', 'junk', wobble=.7, line=.7)
f.add('belly', globe((0, .555, -.13), (.205, .150, .40), 12, 7), 'belly', 'belly', wobble=.4, dens=.85)

# ---- neck: a dryer hose. head: a tin skull with a wide muzzle and an underbite
f.add('neck', pipe([(0, .86, .34), (0, .875, .385), (0, .89, .42), (0, .905, .455), (0, .92, .49), (0, .935, .525), (0, .95, .56), (0, .965, .60)], [.150, .125, .155, .125, .155, .125, .150, .12], 9, 8, smooth=False, cap='flat'), 'hose', Chain(['body', 'neck', 'head'], (0, .97, .62), .8), line=.8)
S = Sculpt(res=.0095, zone='tin', bone='head')
S.add(box((0, 1.015, .66), (.150, .120, .130), .07, (8, 0, 0))).add(cone((0, .985, .74), (0, .895, .925), .135, .108), .05).add(ell((0, .885, .965), (.135, .082, .078)), .04, 'nose').pair(ell((-.112, 1.118, .765), (.100, .036, .064), (10, 14, -30)), .02, 'tin')
S.add(cone((0, .795, .74), (0, .745, .965), .100, .080), .0, 'tin', 'jaw').add(ell((0, .740, 1.010), (.138, .046, .075)), .03, 'tin', 'jaw').pair(ell((-.055, .905, 1.040), (.026, .020, .030), (0, 0, 24)), .008, 'dark', 'head', op=1)
S.cut(box((0, .815, .93), (.20, .0125, .20), .008, (10, 0, 0)), .008, 'dark', 'head').groove(box((0, 1.12, .60), (.004, .3, .3)), .010, .008)
f.sculpt('head', S, tris=1000, weights=Soft(.018), dens=1.25)
f.eye('eyeL', (-.100, 1.048, .795), .070, 'head', deg=(-2, -14, 0), iris='#ffd21f', pupil=.30, irisr=.62, lid='#8a2c14', lidopen=30, lidtilt=-34, veins=6, glow=.5, dens=1.5, n=12)
f.add('lower', teeth([(-.122, .765, .965), (-.095, .768, 1.040), (0, .770, 1.072), (.095, .768, 1.040), (.122, .765, .965)], 6, [.150, .075, .050, .075, .150], (0, 1, .02), .024, jitter=.12, k=5, shrink=0), 'bone', 'jaw', line=.8, contact=.7)
f.add('upper', teeth([(-.090, .838, .950), (0, .835, 1.018), (.090, .838, .950)], 4, .034, (0, -1, .1), .015, jitter=.2, k=5), 'bone', 'head', line=.7, contact=.7)
f.add('ring', pipe([(-.030, .880, 1.036), (-.055, .835, 1.075), (0, .780, 1.095), (.055, .835, 1.075), (.030, .880, 1.036)], .0125, 5, 11, cap='flat'), 'brass', 'head', line=.8)
ROLL = [(-.10, 1.085, .645), (-.24, 1.120, .650), (-.385, 1.185, .690), (-.455, 1.310, .750), (-.440, 1.455, .830)]
f.add('hornL', pipe(ROLL, [.052, .064, .072, .064, .030], 7, 9), 'bread', 'hornL', dens=1.1)
f.add('hornR', pipe([(-x, y, z) for x, y, z in ROLL[:4]], [.052, .064, .072, .058], 7, 7), 'bread', 'hornR', dens=1.1)
f.add('crumb', horn((.448, 1.290, .742), (.462, 1.375, .785), .057, (0, 0, 0), 7, 3, 1., .35), 'crumb', 'hornR', line=.8)
TAG = [(-.045, -.035), (-.045, .035), (0, .072), (.115, .062), (.105, .030), (.125, .004), (.105, -.030), (.118, -.066), (0, -.072)]
f.add('earL', plate(TAG, .012, .004).at((-.225, 1.005, .610), (0, 160, 26)), 'tag', 'earL', wobble=.5, contact=0); f.mirror('earL')
f.add('mane', teeth([(0, 1.135, .700), (0, 1.135, .585), (0, 1.09, .47), (0, 1.13, .31), (0, 1.19, .12)], 9, [.10, .17, .20, .20, .13], [(0, 1, .35), (0, 1, 0), (0, 1, -.2), (0, 1, -.3), (0, 1, -.6)], .034, jitter=.22, k=5, flat=.6, gap=-.1, shrink=.2), 'mane', Chain(['junk', 'neck', 'head'], (0, 1.1, .70), .7), wobble=.4, line=.8, contact=.5)

# ---- push bar, chain tail with a coin lock
f.add('arms', same([pipe([(s * .305, .985, -.68), (s * .318, 1.06, -.82), (s * .318, 1.150, -.915)], .020, 6, 5) for s in (-1, 1)]), 'wire', 'handle', line=.8)
f.add('grip', pipe([(-.345, 1.160, -.925), (0, 1.165, -.935), (.345, 1.160, -.925)], .031, 8, 4), 'grip', 'handle')
f.add('chain', links([(0, 1.14, -.935), (0, .96, -.970), (0, .78, -.980)], .090, .0125, 4, 6), 'brass', Chain(['tail', 'tail1', 'tail2'], (0, .74, -.98)), line=.7, contact=0)
f.add('lock', merge(rounded((.075, .115, .040), .012, at=(0, .700, -.980)), rounded((.052, .010, .046), .003, at=(0, .712, -.980))), 'grip', 'tail2', line=.8)

# ---- legs: bent tube, haunches of tin, casters
for e, (hip, ca) in LEG.items():
    x, y, z = hip; X, Y, Z = ca; k = e + 'L'; d = -1 if e == 'B' else 1
    f.add('leg' + k, pipe([(-x, y + .02, z), (-(x + .045), y - .11, z + d * .10), (-(X + .012), Y + .13, Z + d * .035), (-X, Y - .012, Z)], [.036, .034, .029, .027], 6, 5, cap='flat'), 'wire', 'leg' + k); f.mirror('leg' + k)
    f.add('hip' + k, globe((-(x + .038), y, z), (.040, .105, .125) if e == 'B' else (.036, .085, .090), 8, 5, (0, 0, -10)), 'tin', 'leg' + k, dens=.8); f.mirror('hip' + k)
FORK = merge(turned([(0, .212), (.036, .216), (.028, .250), (0, .250)], 7), pipe([(-.046, .085, -.045), (-.050, .165, -.030), (-.046, .205, 0), (.046, .205, 0), (.050, .165, -.030), (.046, .085, -.045)], .022, 4, 6, flat=.45, up=(0, 0, 1), smooth=False, cap='flat'))
def WHEEL(tire, hub='hub'): return turned([(0, -.028), (.064, -.022), (.073, -.034), (.099, -.028), (AX, 0), (.099, .028), (.073, .034), (.064, .022), (0, .028)], 12, zones=[hub] + [tire] * 6 + [hub]).at(deg=(0, 0, 90))                         # noqa: E302,E704


for k in ('BL', 'BR', 'FR', 'FL'):
    X, Y, Z = LEG[k[0]][1]; X *= -1 if k[1] == 'L' else 1
    if k == 'BL': f.add('forkBL', FORK.at((X, 0, Z)), 'tin', 'forkBL', line=.8); f.add('wheelBL', WHEEL('rubber').at((X, AX, Z - .045)), 'rubber', 'wheelBL', line=.9); continue
    f.again('forkBL', 'fork' + k, 'fork' + k, pos=(X + LEG['B'][1][0], 0, Z - LEG['B'][1][2]))
    if k == 'FL': f.add('wheelFL', WHEEL('wonk').warp(lambda V: V * (1.25, 1, 1) + np.c_[.022 * np.sin(np.arctan2(V[:, 1], V[:, 2]) * 2) * (np.hypot(V[:, 1], V[:, 2]) > .05), 0 * V[:, 0], 0 * V[:, 0]]).at((X, AX, Z - .045)), 'wonk', 'wheelFL')   # the wonky one
    else: f.again('wheelBL', 'wheel' + k, 'wheel' + k, pos=(X + LEG['B'][1][0], 0, Z - LEG['B'][1][2]))

# ---- colors
f.coat('wire', '#efe2bd', shade='#8f6a58', shine=.5, scuff=.2, grime=.5); f.coat('junk', '#7d9a2c', shade='#33480f', dots=.8, shine=.03, grime=.2, crease=.8); f.coat('junk2', '#3a2f4e', shade='#171022', hi='#7a6aa8', shine=.10, grime=.1, crease=.8); f.coat('belly', '#ff4f96', shade='#a3195f', hi='#ffc0d8', shine=.10, dots=.9, scuff=0, grime=.1)
f.coat('tin', '#cf4a1a', shade='#6e1c1c', shine=.14, scuff=.5, grime=.6); f.coat('nose', '#f1d9a6', shade='#a8685a', shine=.14, grime=.4); f.coat('dark', '#2a0c1c', light=0, grime=0, scuff=0); f.coat('hose', '#c9c2b4', shade='#574b62', shine=.5, grime=.5, scuff=.4); f.coat('bone', '#fff3d6', shade='#c9a05a', shine=.5, grime=.1); f.coat('lidL', '#8a2c14', shine=.05, scuff=0); f.coat('lidR', '#8a2c14', shine=.05, scuff=0)
f.coat('bread', '#f0a53a', shade='#a34f14', hi='#ffd98a', dots=.9, shine=.12, grime=0, scuff=0); f.coat('crumb', '#fff0c8', shade='#d9a860', grime=0); f.coat('tag', '#ffc91f', shade='#b8600f', shine=.05, grime=.2); f.coat('mane', '#ffc21f', shade='#b3560f', grime=.2); f.coat('leek', '#f4f0d0', shade='#a8b45a'); f.coat('leaf', '#5fae2e', shade='#1f5a2a')
f.coat('grip', '#ff3f8e', shade='#94145a', shine=.6, grime=.3); f.coat('brass', '#e0b23a', shade='#7a4a14', shine=.8); f.coat('hub', '#e9dfc8', shade='#8a7a86', shine=.4, grime=.6); f.coat('rubber', '#33283f', shade='#150e1c', grime=.2); f.coat('wonk', '#ff3f8e', shade='#94145a', shine=.2, grime=.4)


@f.under
def base(t):
    n = t.noise(6, 3, 5); t.fill(t.at('wire', 'hose') * ss(.60, .63, n), '#c2561c'); t.fill(t.at('wire', 'hose') * ss(.68, .70, n), '#7d2c14'); m = t.at('tin'); t.fill(m * ss(.60, .62, t.noise(9, 3, 2)), '#8a2c14'); t.fill(m * ss(.685, .70, t.noise(9, 3, 2)), '#4f1614')
    x, y, z = t.P.T; h = t.at('head'); t.fill(h * m * t.edge(np.abs(x) - .034 - .02 * ss(1., 1.12, y)) * (y > .9), '#ffc21f')                                                                                 # a racing stripe down the skull
    b = t.at('belly'); t.fill(b * ss(.50, .46, y) * .55, '#ff86b8'); t.fill(t.at('mane') * ss(.55, .60, t.st[:, 0] / .15 if hasattr(t, 'st') else 0 * x), '#f4381c')


@f.over
def print_(t):
    for s in (-1, 1):                                                                                                            # scores in the crust
        P = np.array(ROLL if s < 0 else ROLL[:4]) * (-s, 1, 1)
        for i, (a, b) in enumerate(zip(np.linspace(.12, .74 if s < 0 else .72, 5), np.linspace(.22, .86 if s < 0 else .84, 5))):
            c = np.stack([np.interp(np.linspace(a, b, 7) * (len(P) - 1), range(len(P)), P[:, k]) for k in range(3)], 1); w = np.linspace(-1, 1, 7)[:, None]; c = c + np.array([0, .5, .9]) * .075 + np.array([0, -.35, .15]) * .085 * w
            t.stroke(c, .013, '#a34f14', on='bread', depth=6); t.stroke(c, .009, '#ffe9b0', on='bread', depth=6)
    def belly(cv):                                                                                                               # "hit me here", drawn by nobody in particular
        cv.put(cv.mask(ellipse((0, 0), 30, 30)), '#fff0dc'); cv.put(cv.mask(ellipse((0, 0), 22, 22)), '#d61f6a'); cv.put(cv.mask(ellipse((0, 0), 13, 13)), '#fff0dc'); cv.brush([(-7, -7), (7, 7)], 2.6, '#1a0a14'); cv.brush([(-7, 7), (7, -7)], 2.6, '#1a0a14')
    t.decal((0, .42, -.13), (0, -1, 0), .44, belly, up=(0, 0, 1), on='belly', depth=.12)
    t.stitch([(0, .41, .14), (.01, .43, .20), (0, .48, .235)], w=.005, color='#fff0dc', on='belly', cross=True); t.stitch([(-.15, .47, -.42), (-.17, .50, -.20), (-.19, .53, .0)], w=.005, color='#fff0dc', on='belly', cross=True); t.stitch([(.15, .47, -.42), (.17, .50, -.20), (.19, .53, .0)], w=.005, color='#fff0dc', on='belly', cross=True)
    def hub(cv): cv.put(cv.mask(star((0, 0), 12, 27, 5, deg=90, jitter=0)), '#cf4a1a'); cv.put(cv.mask(ellipse((0, 0), 7))); cv.put(cv.mask(ellipse((-1, 1), 4.5)), '#ffc21f')                                     # noqa: E306
    X, _, Z = LEG['B'][1]
    for s in (-1, 1): t.decal((-X + s * .03, AX, Z - .045), (s, 0, 0), .115, hub, on='wheelBL', depth=.03)
    X, _, Z = LEG['F'][1]
    for s in (-1, 1): t.decal((-X + s * .03, AX, Z - .045), (s, 0, 0), .20, lambda cv: (cv.shape([(-44, -9), (-46, 9), (44, 10), (46, -8)], '#f1d9a6', 2), cv.shape([(-12, -10, 1), (-12, 11, 1), (12, 11, 1), (12, -10, 1)], '#fff3dc', 1.4)), up=(0, 1, .7), on='wheelFL', depth=.06)
    for s in (-1, 1):                                                                                                            # rivets and a dent on the skull, a price on the ear
        for y, z in ((1.115, .60), (1.02, .57), (.93, .60), (.955, .80)): p = np.array([s * .165, y, z]); t.stroke([p + (0, .004, 0), p - (0, .004, 0)], .0075, on='tin', depth=5, taper=(0, 0)); t.stroke([p + (0, .005, .001), p + (0, .002, .001)], .0045, '#ffb98a', on='tin', depth=5, taper=(0, 0))
        t.stroke([(s * .02, .93, 1.03), (s * .06, .955, 1.0), (s * .10, .94, .98)], .004, on='nose'); t.stroke([(s * .05, 1.0, .87), (s * .10, .99, .85)], .004, on='tin')
        t.decal((s * .28, 1.03, .61), (0, 0, 1), .19, lambda cv: (cv.put(cv.mask(ellipse((-26, 0), 5))), [cv.brush([(-8 + 7 * i, -17), (-8 + 7 * i, 17)], [2.2, 1.2, 2.8, 1.2, 2.][i], taper=(0, 0)) for i in range(5)]), up=(0, 1, 0), on='tag', depth=.05, flip=s < 0, back=True)
    t.stroke([(.075 * s_, .985 + .0 * s_, .0) for s_ in (-1, 1)], .004, on='junk')
    for z in (-.50, -.38, -.05, .20): t.stroke([(.19, 1.06, z), (.225, .93, z + .03), (.235, .80, z + .01)], .006, '#c6dd6a', on='junk'); t.stroke([(-.19, 1.06, z), (-.225, .93, z + .04), (-.235, .80, z)], .006, '#c6dd6a', on='junk')
    for x in np.linspace(-.28, .28, 9): t.stroke([(x - .02, 1.14, -.90), (x + .02, 1.185, -.93), (x + .03, 1.16, -.965)], .004, '#94145a', on='grip')
    for a in np.linspace(0, TAU, 12)[:-1]: X, _, Z = LEG['B'][1]; c, s = np.cos(a), np.sin(a); t.stroke([(-X - .03, AX + c * .100, Z - .045 + s * .100), (-X + .03, AX + np.cos(a + .25) * .100, Z - .045 + np.sin(a + .25) * .100)], .005, '#6a5a80', on='rubber')


# ---- moves
FEET = ('BL', 'BR', 'FL', 'FR'); SW = [(['tail', 'tail1', 'tail2'], 1.7, .12), (['earL', 'earR'], 3.5, .2)]


def wheels(p, turns, wonk=1.):
    for k in FEET: p.rot('wheel' + k, 360 * turns)
    return p


def rattle(p, t, a=1.): p.rot('body', .9 * a * np.sin(t * 61), 0, 1.3 * a * np.sin(t * 47)); p.rot('handle', 2.5 * a * np.sin(t * 71)); return p                                                                    # noqa: E302,E704


f.clip('idle', 2., loop=True, keys={0: 'head rx6; jaw rx4', 1.: ('body y.012; head rx-2 y.01; jaw rx10; junk sy1.05', 'ease'), 2.: 'head rx6; jaw rx4'}, fn=lambda p, t, u: p.rot('head', 0, 7 * wave(u, 1, .1), 5 * wave(u, 1, .3)).rot('jaw', 0, 6 * wave(u, 2)).rot('forkFL', 0, 24 * wave(u, 2) * bump(u, .1, .9)).rot('wheelFL', 0, 0, 7 * wave(u, 3)).rot('lidL', 50 * bump(u, .60, .68)).rot('lidR', 50 * bump(u, .60, .68)).rot('earL', 0, 0, 30 * bump(u, .3, .4) + 24 * bump(u, .42, .5)).squash('belly', 1 + .05 * wave(u, 1)), follow=SW)


def roll(p, t, u):
    wheels(p, 2 * u); p.rot('forkFL', 0, 34 * wave(u, 2)); p.rot('wheelFL', 0, 0, 12 * wave(u, 2, .25)); p.move('base', y=.010 * abs(wave(u, 2))); p.rot('body', 1.5 * wave(u, 2), 0, 2.6 * wave(u, 2, .15)); p.rot('neck', 5 + 5 * wave(u, 1), 6 * wave(u, 1, .2)); p.rot('head', 8 - 5 * wave(u, 1, .1), 0, 6 * wave(u, 1, .3)); p.rot('jaw', 6 + 5 * wave(u, 2)); p.squash('junk', 1 + .05 * wave(u, 2, .3)); p.squash('belly', 1 + .08 * wave(u, 2, .4)); p.rot('handle', 3 * wave(u, 4))
    for i, k in enumerate(FEET): p.rot('leg' + k, 5 * wave(u, 1, .25 * i))


f.clip('move', .8, loop=True, fn=roll, events=[(.02, 'step'), (.42, 'step')], follow=SW)
SPLAY = 'legBL rz-24; legBR rz24; legFL rz-24; legFR rz24'
f.clip('spawn', 1.2, keys={0: 'root y1.8 rx-20; head rx-30; jaw rx20; lid* rx-20', .32: ('root y0 rx0; head rx-30; jaw rx24; lid* rx-20; ' + 'legBL rz10; legBR rz-10; legFL rz10; legFR rz-10', 'in'), .42: ('body y-.10; junk q.75; belly q.7; head rx40; jaw rx30; lid* rx40; ' + SPLAY, 'out'), .60: ('root y.10; junk q1.18; head rx-10; jaw rx6', 'back'), .72: ('body y-.02; junk q.95; head rx10', 'in'), 1.2: ('head rx6; jaw rx4', 'ease')}, fn=lambda p, t, u: p.rot('head', 0, 26 * np.sin(t * 34) * bump(t, .70, 1.12), 14 * np.sin(t * 34 + 1) * bump(t, .70, 1.12)), events=dict(land=.32), follow=SW)
f.clip('hurt', .25, keys={0: 'head rx6; jaw rx4', .08: ('root z-.06; base rx-5; body rz5; head rx-24 ry16 rz10; jaw rx26; lid* rx45; junk q.88', 'out'), .25: 'head rx6; jaw rx4'}, follow=SW[:1])
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: p.add('head rx6; jaw rx24; lidL rx36; lidR rx6; body y-.03; ' + SPLAY, .7).rot('body', 3 * wave(u, 1), 0, 6 * wave(u, 1, .25)).rot('neck', 10 * wave(u, 1), 14 * wave(u, 1, .25)).rot('head', 12 * wave(u, 1, .1), 0, 18 * wave(u, 1, .35)).rot('eyeL', 28 * wave(u, 2), 28 * wave(u, 2, .25)).rot('eyeR', 28 * wave(u, 2, .5), 28 * wave(u, 2, .75)).rot('wheelFL', 360 * u).rot('forkFL', 0, 40 * wave(u, 1)), follow=SW)
f.clip('taunt', 1.4, keys={0: 'head rx6; jaw rx4', .2: ('base rx3; neck rx22; head rx24; jaw rx2; lid* rx26', 'ease'), .42: ('base rx-24; neck rx-16; head rx-24; jaw rx34; legF* rx-34; lid* rx-10', 'back'), .72: ('base rx-20; neck rx-20; head rx-30; jaw rx38; legF* rx-20; lid* rx-10', 'ease'), .88: ('base rx0; body y-.03; neck rx10; head rx20; jaw rx10; junk q.85; belly q.8', 'in'), 1.4: ('head rx6; jaw rx4', 'back')}, fn=lambda p, t, u: p.rot('head', 0, 12 * np.sin(t * 40) * bump(t, .40, .80)).rot('legFL', 26 * np.sin(t * 22) * bump(t, .35, .85)).rot('legFR', -26 * np.sin(t * 22) * bump(t, .35, .85)), events=dict(land=.88), follow=SW)


def die(p, t, u):
    for i, k in enumerate(FEET): w = key(t, (.30 + .05 * i, 0), (.52 + .05 * i, 1, 'out')); s = -1 if k[1] == 'L' else 1; p.rot('leg' + k, 0, 0, s * 84 * w); p.rot('fork' + k, 0, 0, s * 20 * w); p.rot('wheel' + k, 900 * ramp(t, .3, 1.4))


f.clip('die', 1.4, keys={0: 'head rx6; jaw rx4', .14: ('root y.10; body rx-8 q1.05; neck rx-26; head rx-34; jaw rx40; lid* rx-20', 'out'), .30: ('root y.04; head rx-20; jaw rx30', 'in'), .58: ('body y-.34 rx2; neck rx-30; head rx-20; jaw rx36; junk q.62; belly sy.4; lid* rx30', 'in'), .74: ('body y-.30 rx-3; neck rx-10; head rx-10 rz10; jaw rx20; junk q.80; belly sy.5; lid* rx40', 'out'), 1.05: ('body y-.34; neck rx6; head rx12 rz24; jaw rx8; junk q.62; belly sy.4; hornL rz34; hornR rz-50; lid* rx95; handle rx-26', 'bounce'), 1.4: 'body y-.34; neck rx6; head rx12 rz24; jaw rx8; junk q.58; belly sy.4; hornL rz34; hornR rz-50; lid* rx95; handle rx-26'}, fn=die, events=dict(fall=.55, land=1.0), follow=SW[:1])

LOW = 'root z-.22; base rx2; body rx3; neck rx32; head rx2; jaw rx12; lid* rx22; ear* rz-30'                                    # horns down, aimed at you
RUN = 'base rx1; neck rx30; head rx4; jaw rx20; lid* rx14; ear* rz-40; body sz1.05 sy.97'


def paw(p, t, u):                                                                                                              # up on the hind wheels, down, then the front wheel scrapes backward
    g = ramp(t, .52, .62); p.rot('wheelFR', -1440 * (max(t - .5, 0) / .5) ** 1.5); p.rot('legFR', -16 * g + 20 * g * np.sin((t - .5) * 25)); p.rot('legFL', 24 * np.sin(t * 24) * bump(t, .12, .5)); p.rot('legFR', -24 * np.sin(t * 24) * bump(t, .12, .5)); g *= 1 - ramp(t, .88, 1.); rattle(p, t, 1.4 * g); p.rot('forkFL', 0, 30 * np.sin(t * 40) * g)


f.clip('tell_charge', 1., keys={0: 'head rx6; jaw rx4', .26: ('root z-.10; base rx-34; neck rx-14; head rx-20; jaw rx40; legF* rx-30; lid* rx-20; ear* rz20; junk q1.08', 'back'), .40: ('root z-.12; base rx-31; neck rx-16; head rx-26; jaw rx42; legF* rx-24; lid* rx-20; ear* rz20', 'ease'), .52: (LOW + '; body y-.03; junk q.85', 'in'), .64: (LOW, 'back'), 1.: LOW}, fn=paw, events=[(.52, 'land'), (.62, 'spark'), (.76, 'spark'), (.90, 'spark')], follow=SW)
f.clip('do_charge', .4, keys={0: LOW, .10: ('root z-.10; base rx-12; neck rx26; head rx8; jaw rx36; body sz1.12 sy.94; ear* rz-50; legF* rx-26', 'snap'), .24: ('base rx3; neck rx32; head rx12; jaw rx24; body sz1.08 sy.96; lid* rx14; ear* rz-44', 'in'), .4: RUN}, fn=lambda p, t, u: (wheels(p, 3 * u ** 1.5), rattle(p, t * (1 - u))), events=dict(step=.05, land=.24), follow=SW)


def gallop(p, t, u):
    wheels(p, 3 * u); p.add(RUN); p.move('base', y=.035 * abs(wave(u, 1))); p.rot('base', 4 * wave(u, 1, .1)); p.rot('neck', -6 * wave(u, 1, .2)); p.rot('head', 5 * wave(u, 1, .05), 0, 4 * wave(u, 2)); p.squash('junk', 1 + .10 * wave(u, 1, .3)); p.squash('belly', 1 + .12 * wave(u, 1, .4)); p.rot('handle', 4 * wave(u, 4)); p.rot('body', 0, 0, 1.6 * wave(u, 3)); p.rot('forkFL', 0, 40 * wave(u, 2)); p.rot('wheelFL', 0, 0, 14 * wave(u, 2, .25))
    for i, k in enumerate(FEET): p.rot('leg' + k, (12 if k[0] == 'F' else -12) * wave(u, 1, .06 * (i % 2)))


f.clip('run', .4, loop=True, fn=gallop, events=[(.02, 'step'), (.22, 'step')], follow=SW)
BACK = 'body rz180 y-.10; neck rx-24; head rx-30 rz10; jaw rx24; horn* rz-22; ear* rz30; junk q.80; belly q1.12; lidL rx34; lidR rx6'                                                       # belly up


def kick(p, t, w=1.):
    a = TAU * t / 1.2
    for i, k in enumerate(FEET): p.rot('leg' + k, 20 * w * np.sin(a * 2 + i * 1.7), 0, (-1 if k[1] == 'L' else 1) * (10 + 10 * np.sin(a * 2 + i)) * w); p.rot('wheel' + k, (1080 if k != 'FL' else 720) * t / 1.2)
    p.rot('body', 0, 0, 5 * w * np.sin(a)); p.rot('head', 8 * w * np.sin(a * 2), 12 * w * np.sin(a), 0); p.rot('eyeL', 26 * w * np.sin(a), 26 * w * np.cos(a)); p.rot('eyeR', 26 * w * np.cos(a), 26 * w * np.sin(a)); p.squash('belly', 1 + .10 * w * np.sin(a * 2)); return p


f.clip('crash', 1., keys={0: RUN, .07: ('root z.10; base rx14; body sz.72 sy1.12; neck rx10 z-.12; head rx-10 z-.05; jaw rx44; lid* rx70; junk q1.2 z.10; horn* rz26', 'snap'), .30: ('root z-.30 y.55; body rx-24 rz60; neck rx-30; head rx-20; jaw rx40; lid* rx-20; legF* rx-30; legB* rx30', 'out'), .56: ('root z-.42 y0; body rz176 y-.10; neck rx-20; head rx-24; jaw rx34; horn* rz-10; lid* rx-20; junk q1.1; belly q1.3; legF* rx-20; legB* rx20', 'in'), .68: ('root z-.45; body rz184 y-.16; neck rx-26; head rx-34; jaw rx30; horn* rz-26; lid* rx50; junk q.66; belly q.80', 'out'), 1.: ('root z-.45; ' + BACK, 'back')}, fn=lambda p, t, u: kick(p, 0 * t, ramp(t, .6, 1.)) if t > .6 else p, events=dict(crash=.03, land=.56), follow=SW[:1])
f.clip('flail', 1.2, loop=True, fn=lambda p, t, u: kick(p.add('root z-.45; ' + BACK), t), follow=SW)
f.clip('up', 1., keys={0: 'root z-.45; ' + BACK, .22: ('root z-.45; body rz200 y-.12; neck rx-10; head rx-10; jaw rx10; junk q.8; lid* rx40; legF* rx30; legB* rx-30', 'ease'), .50: ('root z-.28 y.34; body rz70; neck rx-10; head rx-10; jaw rx20; lid* rx-10; legF* rx-20; legB* rx20', 'out'), .70: ('root z-.06; body rz-6 y-.05; junk q.82; belly q.8; head rx24; jaw rx14; ' + SPLAY, 'in'), 1.: ('head rx6; jaw rx4', 'back')}, fn=lambda p, t, u: kick(p, 0 * t, 1 - ramp(t, 0, .2)) if t < .2 else p, events=dict(step=.26, land=.70), follow=SW[:1])

f.hit('body', 'box', (.66, .72, 1.24), (0, .18, -.04), 'armor'); f.hit('belly', 'box', (.50, .34, .86), (0, -.02, 0), 'weak', 'down'); f.hit('head', 'sphere', .31, (0, -.06, .19)); f.hit('head', 'box', (1.04, .46, .36), (0, .26, .13)); f.hit('handle', 'box', (.76, .62, .34), (0, -.04, -.20), 'armor')
for (hip, ca) in LEG.values(): f.hit('body', 'box', (.72, .62, .40), (0, -.44, .12 + (hip[2] + ca[2]) / 2 - .02), 'armor')      # one box for each pair of legs: 8 shapes are the limit
f.point('wheel', 'wheelFR', (LEG['F'][1][0], .02, LEG['F'][1][2] - .10), model=True); f.point('mouth', 'jaw', (0, .82, 1.02), model=True)

if __name__ == '__main__': f.main()
