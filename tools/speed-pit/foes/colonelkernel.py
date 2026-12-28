"""COLONEL KERNEL: a corn cob as a drum major. Shako, epaulettes, a mustache of corn silk, teeth that are his own grain; his peeled husk is the coat. Proud of: everything he made others do. Hit: the shako jumps and his chest caves in."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('colonelkernel', 'COLONEL KERNEL', 'Never popped under pressure. Has others for that.', floor=2, size=1.7, radius=.42, height=1.85, tex=1024, pen=.0066, accent='#ff5a2a', stats=dict(hp=650, speed=2.1), stride=1.16, stance='body rx-7; head rx5', aim='head', aimLimit=(45, 22), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .64, 0)); f.bone('body', 'hips', (0, .74, 0)); f.bone('head', 'body', (0, 1.06, .0)); f.bone('jaw', 'head', (0, 1.13, .13)); f.bone('cap', 'head', (0, 1.42, -.02)); f.bone('plume', 'cap', (0, 1.68, .02))
SH, EL, HA = V3(-.24, 1.00, .0), V3(-.40, .82, -.02), V3(-.42, .62, .08)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SH * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HA * m); f.bone('epa' + S_, 'body', (s * .22, 1.03, 0)); f.bone('leg' + S_, 'hips', (s * .115, .62, 0)); f.bone('shin' + S_, 'leg' + S_, (s * .135, .37, .025)); f.bone('foot' + S_, 'shin' + S_, (s * .135, .095, -.005))
    f.bone('must' + S_, 'head', (s * .03, 1.185, .235)); f.bone('must1' + S_, 'must' + S_, (s * .21, 1.155, .215)); f.bone('brow' + S_, 'head', (s * .09, 1.345, .19)); f.bone('tail' + S_, 'body', (s * .15, .76, -.14)); f.bone('coll' + S_, 'body', (s * .16, 1.02, -.12))
f.bone('crop', 'handR', (.42, .56, .10)); f.bone('crop1', 'crop', (.42, .60, .50))

# ---- the cob
NC, ROW = 15, .066


def cell(P):
    """Which grain: column and row numbers, place inside it (-.5..5), 0..1 how much grain there is here."""
    a = np.arctan2(P[:, 0], P[:, 2]) / TAU * NC; i = np.floor(a); b = P[:, 1] / ROW + .5 * np.mod(i, 2); j = np.floor(b); return i, j, a - i - .5, b - j - .5


def grain(P): i, j, u, v = cell(P); x, y, z = P.T; face = ss(.18, .10, np.hypot(x * .85, y - 1.255)) * (z > 0) * .75; return .011 * (1 - np.abs(2 * u) ** 3) * (1 - np.abs(2 * v) ** 3) * ss(.60, .68, y) * ss(1.46, 1.38, y) * (1 - face)                   # noqa: E302,E704


S = Sculpt(res=.0092, zone='corn', bone='body')
S.add(lathe((0, 0, 0), [(0, .56), (.15, .57), (.205, .66), (.232, .80), (.236, .96), (.228, 1.12), (.205, 1.28), (.165, 1.40), (.09, 1.47), (0, 1.485)], .012)).add(ell((0, .84, .06), (.215, .16, .20)), .08)
S.add(ell((0, 1.075, .125), (.135, .060, .125)), .025, 'corn', 'jaw').cut(extrude((0, 1.112, .26), [(-.128, .030), (0, .040), (.128, .030), (.115, -.012), (0, -.030), (-.115, -.012)], .13, .006), .012, 'maw', 'head')
S.disp(lambda P: grain(P))
f.sculpt('cob', S, tris=1500, weights=lambda V: (lambda h, j, k: dict(jaw=j, head=(1 - j) * h, body=(1 - j) * (1 - h) * k, hips=(1 - j) * (1 - h) * (1 - k)))(ss(.96, 1.10, V[:, 1]), ss(.06, .16, V[:, 2]) * ss(1.125, 1.095, V[:, 1]) * ss(.98, 1.05, V[:, 1]) * ss(.17, .12, np.abs(V[:, 0])), ss(.60, .74, V[:, 1])), dens=1.1, wobble=.04)
TOOTH = lambda p, h, w: rounded((w, h, .034), .012, at=p)                                                                         # noqa: E731
f.add('teeth', same([TOOTH((x, 1.128 - .006 * abs(i - 2.5), .243 - x * x * 2.2), .050, .037) for i, x in enumerate(np.linspace(-.098, .098, 6))]), 'tooth', 'head', line=.6, contact=.5)
f.add('unders', same([TOOTH((x, 1.082 + .006 * abs(i - 2), .240 - x * x * 2.2), .040, .038) for i, x in enumerate(np.linspace(-.080, .080, 5))]), 'tooth', 'jaw', line=.6, contact=.5)
f.eye('eyeL', (-.088, 1.268, .185), .078, 'head', deg=(-2, -10, 0), iris='#e8481c', pupil=.30, irisr=.52, lid='#f0a01e', lidopen=34, lidtilt=-26, both=False, glow=.3, dens=1.5, n=12, veins=5)
f.eye('eyeR', (.088, 1.268, .185), .066, 'head', deg=(-2, 10, 0), iris='#e8481c', pupil=.36, irisr=.56, lid='#f0a01e', lidopen=10, lidtilt=26, both=False, glow=.3, dens=1.5, n=12)
f.add('mustL', pipe([(-.004, 1.190, .262), (-.09, 1.200, .268), (-.21, 1.160, .230), (-.33, 1.130, .165), (-.43, 1.165, .120), (-.475, 1.245, .105), (-.440, 1.290, .105)], [.030, .056, .050, .040, .028, .016, .006], 6, 12, shape=lambda a: 1 + .20 * np.sin(a * 3)), 'silk', Chain(['mustL', 'must1L'], (-.46, 1.22, .10), .8), wobble=.45, line=.8, contact=.7); f.mirror('mustL')
f.add('browL', pipe([(-.022, 1.318, .235), (-.085, 1.340, .226), (-.150, 1.362, .185), (-.200, 1.366, .125)], [.022, .034, .028, .010], 5, 6, shape=lambda a: 1 + .12 * np.sin(a * 3)), 'silk', 'browL', wobble=.2, line=.7, contact=.6); f.mirror('browL')

# ---- shako with a popped grain on top
CAPD = (-7, 0, 5); CP = V3(0, 1.405, -.025); M = rot(CAPD)
f.add('shako', turned([(0, -.03), (.150, -.03), (.186, -.012), (.186, .030), (.172, .040), (.182, .205), (.200, .215), (.204, .238), (.186, .252), (0, .238)], 14, zones=['band', 'band', 'band', 'red', 'red', 'band', 'band', 'band', 'red']).at(CP, R=M), 'red', 'cap')
f.add('visor', sheet(lambda u, v: np.stack([np.sin((u - .5) * 2.3) * (.180 + .085 * v), -.012 - .055 * v ** 1.3 + .02 * ((u - .5) * 2) ** 2 * v, np.cos((u - .5) * 2.3) * (.180 + .110 * v)], -1), 8, 2, .014).at(CP, R=M), 'boot', 'cap', line=.8)
S = Sculpt(res=.0075, zone='pop', bone='plume'); Q = CP + M @ V3(0, .325, .06)
for i, (d, r) in enumerate((((0, 0, 0), .062), ((.055, .03, .02), .050), ((-.055, .015, .025), .052), ((.01, .070, -.01), .050), ((.0, -.01, .060), .046), ((-.02, .035, -.050), .048), ((.045, -.03, -.03), .042), ((-.045, .06, .03), .036))): S.add(ball(Q + V3(*d) * 1.15, r), .010)
f.sculpt('pompon', S, tris=230, weights='plume', wobble=.3)
f.add('badge', merge(ring(CP + M @ V3(0, .118, .192), .040, .011, 10, 5, (90 - 7, 0, 5)), turned([(0, -.008), (.034, -.008), (.040, 0), (.026, .012), (0, .014)], 10).at(CP + M @ V3(0, .118, .190), R=M @ rot((90, 0, 0)))), 'gold', 'cap', line=.8, dens=1.4)
f.add('cord', pipe([CP + M @ V3(np.sin(a) * .196, .150 - .075 * (1 - (a / 1.5) ** 2), np.cos(a) * .196 + .006) for a in np.linspace(-1.5, 1.5, 7)], .010, 4, 12, cap='flat'), 'gold', 'cap', line=.5)


# ---- husk: the coat he grew
def leaf(a, y, l, out, drop, w=.10, curl=0., up=1):
    """One leaf that starts at angle a (0 = front) and height y, runs l up or down and leans out."""
    q = np.radians(a); d = V3(np.sin(q), 0, np.cos(q)); s = V3(np.cos(q), 0, -np.sin(q)); r0 = np.interp(y, [.56, .66, .80, .96, 1.12], [.16, .21, .236, .240, .232])
    def g(u, v): e = (u - .5) * 2; wd = w * np.sin(np.pi * np.clip(.20 + .80 * v, 0, .985)) ** .75; o = r0 + .006 + out * v ** drop - .30 * wd * e * e * 0 - (1 - np.cos(e * wd / r0)) * r0 * (1 - .7 * v); return V3(0, y, 0) + d * o[:, None] + s * (np.sin(e * wd / r0 * .8) * r0 * 1.2)[:, None] + V3(0, 1, 0) * (up * l * v - curl * v ** 3)[:, None]       # noqa: E306,E704
    return sheet(g, 3, 4, .013, zones=('husk', 'inner') if up > 0 else ('inner', 'husk'))


f.add('collarL', merge(leaf(-58, .93, .25, .115, 1.3, .115, .02), leaf(-112, .93, .33, .115, 1.5, .125, .03)), 'husk', lambda V: (lambda k: dict(body=1 - k, collL=k))(ss(.94, 1.08, V[:, 1])), wobble=.3, line=.9); f.mirror('collarL')
f.add('collarM', leaf(180, .93, .38, .12, 1.7, .13, .04), 'husk', lambda V: (lambda k: dict(body=1 - k, collL=.5 * k, collR=.5 * k))(ss(.94, 1.08, V[:, 1])), wobble=.3, line=.9)
f.add('tailL', merge(leaf(-62, .80, .26, .115, 1.1, .12, 0, -1), leaf(-128, .82, .42, .130, 1.0, .13, 0, -1)), 'husk', lambda V: (lambda k: dict(body=1 - k, tailL=k))(ss(.78, .66, V[:, 1])), wobble=.5, line=.9); f.mirror('tailL')
f.add('belt', pipe([(np.sin(a) * .243, .775 + .012 * np.cos(a), np.cos(a) * .246 + .012) for a in np.arange(14) / 14 * TAU], .030, 4, 14, flat=.42, up=(0, 1, 0), closed=True), 'band', 'body', line=.8, contact=.6); f.add('buckle', rounded((.095, .075, .022), .008, (4, 0, 0), (0, .792, .272)), 'gold', 'body', line=.8, dens=1.3)
f.add('epaL', merge(turned([(0, -.012), (.085, -.012), (.102, .0), (.098, .018), (.05, .040), (0, .044)], 12).at((-.265, 1.045, 0), (0, 0, 20)), *[horn((-.265 + .098 * np.sin(a) * -1, 1.040 - .036 * abs(np.sin(a)), .098 * np.cos(a)), (-.265 - .118 * np.sin(a), .955 - .035 * abs(np.sin(a)), .118 * np.cos(a)), .026, (0, 0, 0), 4, 2, 1.) for a in np.linspace(.05, np.pi - .05, 6)]), 'gold', 'epaL', wobble=lambda V: ss(1.03, .95, V[:, 1]), line=.8); f.mirror('epaL')

# ---- arms, trousers, boots, crop
f.add('armL', pipe([SH + (.05, .02, 0), SH, (SH + EL) / 2, EL, (EL + HA) / 2, HA + (0, .02, 0)], [.050, .058, .054, .050, .046, .052], 7, 9), 'red', Chain(['armL', 'foreL', 'handL'], tuple(HA + (0, -.2, .02)), .7)); f.mirror('armL')
S = Sculpt(res=.0085, zone='husk', bone='handL'); S.add(cone(HA + (0, .045, -.01), HA + (0, .01, 0), .070, .046), 0, 'band').add(ell(HA + (0, -.055, .012), (.040, .056, .052)), .012)
for a, b, r in (((.0, -.075, -.022), (.028, -.145, -.028), .023), ((.0, -.085, .012), (.030, -.158, .012), .025), ((.0, -.07, .045), (.028, -.138, .055), .023), ((.018, -.03, .052), (.055, -.075, .075), .021)): S.add(cone(HA + a, HA + b, r, r), .014)
f.sculpt('handL', S, tris=180, weights='handL', dens=1.1); f.mirror('handL')
f.add('legL', pipe([(-.075, .66, 0), (-.125, .60, .005), (-.160, .50, .012), (-.145, .40, .022), (-.137, .335, .02)], [.105, .132, .138, .086, .062], 9, 8, shape=lambda a: 1 + .05 * np.sin(a * 5)), 'red', Chain(['hips', 'legL', 'shinL'], (-.135, .10, 0), .7)); f.mirror('legL')
S = Sculpt(res=.010, zone='boot', bone='shinL'); S.add(cone((-.136, .345, .018), (-.135, .13, .0), .083, .060)).add(torus((-.136, .365, .018), .074, .022, (6, 0, 0)), .008, 'band').add(ell((-.137, .070, .055), (.072, .068, .135), (4, -5, 0)), .035, 'boot', 'footL').add(ell((-.140, .072, .125), (.068, .058, .070)), .03, 'boot', 'footL').add(box((-.136, .032, -.045), (.052, .034, .040), .012), .008, 'boot', 'footL').keep(plane((0, -1, 0), 0), .004)
f.sculpt('bootL', S, tris=240, weights=lambda V: (lambda k: dict(shinL=k, footL=1 - k))(ss(.09, .17, V[:, 1]))); f.mirror('bootL')
f.add('crop', merge(pipe([(.42, .555, -.06), (.42, .560, .16)], [.019, .022], 6, 4), wire([(.42, .560, .15), (.42, .585, .42), (.42, .640, .70)], .0095, 5, 6)), 'boot', Chain(['crop', 'crop1'], (.42, .64, .75), .8), line=.7); f.add('flap', plate([(-.012, 0), (-.030, .05), (-.034, .125), (0, .155), (.034, .125), (.030, .05), (.012, 0)], .014, .004).at((.42, .634, .68), (78, 0, 0)), 'red', 'crop1', wobble=.6)
f.add('medal', merge(*[plate([(-.017, 0), (.017, 0), (.017, .060), (-.017, .060)], .010, .003).at(p, d) for p, d in (((-.112, .895, .222), (3, -24, 4)), ((-.160, .905, .190), (3, -36, 4)))]), 'band', 'body', line=.5, dens=1.3); f.add('coins', same([globe(p, (.024, .024, .014), 8, 4, d) for p, d in (((-.110, .885, .232), (0, -24, 0)), ((-.160, .895, .199), (0, -36, 0)))]), 'pop', 'body', line=.6, dens=1.3)

f.coat('corn', '#ffc928', shade='#d2611a', hi='#fff3a8', shine=.18, dots=.9, scuff=0, grime=.1, crease=.5); f.coat('maw', '#5a0c1e', shade='#2a0612', light=0, scuff=0, grime=0); f.coat('tooth', '#fff0b0', shade='#d99a2e', shine=.4, scuff=0, grime=0); f.coat('silk', '#f6dc9a', shade='#a8501e', hi='#fffbe0', scuff=0, grime=0); f.coat('husk', '#8cc63a', shade='#2c6a30', hi='#e2f59a', dots=.9, scuff=0, grime=.2); f.coat('inner', '#e6efa0', shade='#7aa83a', hi='#fffde0', scuff=0, grime=.2)
f.coat('red', '#f2401f', shade='#8c1234', hi='#ff9a70', scuff=0, grime=.1); f.coat('band', '#1f8f96', shade='#0e3f5a', hi='#8fe6da', scuff=0, grime=.1); f.coat('boot', '#43305e', shade='#1b1030', hi='#b6a0ff', shine=.35, light=.9, scuff=.2, grime=.3); f.coat('gold', '#ffd23a', shade='#b0601a', hi='#fffbd0', shine=.5, scuff=0, grime=0); f.coat('pop', '#fff8e4', shade='#e2ab5a', hi='#ffffff', scuff=0, grime=0); f.coat('lidL', '#f0a01e', shade='#a8481c', scuff=0); f.coat('lidR', '#f0a01e', shade='#a8481c', scuff=0)


@f.under
def pattern(t):
    c = t.at('corn'); i, j, u, v = cell(t.P); h = np.mod(np.sin(i * 12.9898 + j * 78.233) * 43758.5453, 1.); t.fill(c * (h > .72), '#ffdb5c'); t.fill(c * (h < .20), '#f8ad1c'); t.fill(c * (h > .965), '#e8481c'); q = (np.abs(2 * u) ** 3 + np.abs(2 * v) ** 3); t.fill(c * ss(.62, .80, q) * (v < 0), '#e8871a')
    x, y, z = t.P.T; r = t.at('red'); t.fill(r * t.at('legL') * t.edge(np.abs(np.arctan2(z - .012, -(x + .14))) - .22), '#ffd23a'); g = t.at('husk', 'inner'); a = np.arctan2(x, z); t.fill(g * t.bands(a * .30 + .02 * np.sin(y * 20), .034, .22, .002), '#5ea02c')


@f.over
def drawings(t):
    c = t.at('corn'); i, j, u, v = cell(t.P); x, y, z = t.P.T; q = np.abs(2 * u) ** 3.2 + np.abs(2 * v) ** 3.2; k = c * ss(.55, .60, y) * ss(1.475, 1.45, y); m = 1 - ss(.13, .09, np.hypot(x * .85, (y - 1.262) * 1.1)) * (z > 0) * .0
    t.fill(k * ss(.88, .98, q) * m, INK); t.fill(k * t.edge((np.hypot((u + .16) * 1.0, (v - .22) * 1.5) - .13) * ROW) * (t.lam > .05), '#fffbe0')
    t.fur('silk', .021, .085, ['#8a3a16', '#fffdf0', '#c9752a', '#5a2410'], .0044, flow=lambda P: np.stack([np.sign(P[:, 0]), -.25 + 0 * P[:, 0], -.3 + 0 * P[:, 0]], 1), curl=.15, open_=.1)
    for s in (-1, 1):                                                                                                            # braid across the chest
        for yy in (.880, .945): t.stroke([(s * .012, yy, .262), (s * .06, yy + .016, .255), (s * .105, yy + .008, .235)], .0095, INK, on='corn', depth=6, taper=(0, 0)); t.stroke([(s * .012, yy, .262), (s * .06, yy + .016, .255), (s * .105, yy + .008, .235)], .0058, '#ffffff', on='corn', depth=9, taper=(0, 0))
    for yy in (.88, .945, 1.005): t.decal((0, yy, .27), (0, 0, 1), .046, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 48))), cv.put(cv.mask(ellipse((0, 0), 36)), '#ffd23a'), cv.put(cv.mask(ellipse((-10, 12), 10)), '#fffbe0')), on='corn', depth=.12)
    n = M @ V3(0, 0, 1); t.decal(CP + M @ V3(0, .118, .20), n, .068, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 46)), '#8c1234'), cv.put(cv.mask(star((0, 0), 15, 42, 6, jitter=0)), '#fff3a8')), on='badge', depth=.03)
    p = t.at('pop'); t.fill(p * ss(.68, .70, t.noise(26, 2, 4)), '#ffdf8a'); b = t.at('medal'); t.fill(b * (np.mod((x + .3 * z) / .011, 1) < .5), '#ffd23a')
    t.stroke([(-.20, .25, .06), (-.19, .17, .05)], .006, '#d9c8ff', on='boot', depth=6); [t.stroke([(-.136 + .058 * np.sin(a), .10, .058 + .10 * np.cos(a)), (-.136 + .064 * np.sin(a), .125, .05 + .09 * np.cos(a))], .004, on='boot') for a in (-.5, 0, .5)]


# ---- moves
SW = [(['mustL', 'must1L', 'mustR', 'must1R'], 2.6, .25), ('plume', 3., .22), (['tailL', 'tailR'], 2.1, .28, .8), (['collL', 'collR'], 3., .3, .6), ('crop1', 4., .25, .6)]
LH, RH = V3(-.40, .70, .02), V3(.46, .66, .16)                                                                                    # left fist on the hip, right one with the crop


def legs(p, l=(-.135, .095, -.005), r=(.135, .095, -.005), tl=0., tr=0.):
    for n, q, a in (('L', l, tl), ('R', r, tr)): p.rot('foot' + n, a); p.ik('leg' + n, 'shin' + n, 'foot' + n, q, (0, .1, 1))
    return p


def hands(p, l=LH, r=RH, crop=(0, 0, 0), wl=(0, 0, 0), wr=(0, 0, 0), pl=(-1, -.1, -.5), pr=(1, -.1, -.5)): p.rot('handL', *wl); p.rot('handR', *wr); p.ik('armL', 'foreL', 'handL', l, pl, flat=False); p.ik('armR', 'foreR', 'handR', r, pr, flat=False); p.face('crop', *[rot(crop)]); return p                    # noqa: E302,E704


def idle(p, t, u):                                                                                                             # rocks on his heels, taps the boot with the crop
    p.move('hips', y=.008 * wave(u) - .012); p.rot('hips', 2 * wave(u)); p.squash('body', 1 + .018 * wave(u, 1, .1)); p.rot('head', 2 * wave(u, 1, .2), 10 * wave(u, 1, .05), 2 * wave(u, 1, .3)); p.rot('jaw', 3 + 3 * wave(u, 2)); tap = max(bump(u, .1, .24), bump(u, .34, .48)); k = bump(u, .66, .73); p.rot('lidL', 60 * k); p.rot('lidR', 60 * k); p.rot('mustL', 0, 0, -9 * bump(u, .5, .62)); p.rot('mustR', 0, 0, 9 * bump(u, .5, .62)); legs(p); hands(p, LH, RH, (34 - 26 * tap, -10, 0))


f.clip('idle', 2., loop=True, fn=idle, follow=SW)


def walk(p, t, u):                                                                                                             # parade: knees to the chest, crop as a baton
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, 1.16, .30, .55, ph); q[n] = (s * .125, .095 + y, z - .005); q['t' + n] = 0 if on else 26 * np.sin(np.pi * min(y / .30, 1)) * .8
    c = np.cos(TAU * (u - .28)); p.move('hips', y=.030 * abs(np.sin(TAU * (u - .28))) - .045, x=-.03 * c); p.rot('hips', -4, -8 * wave(u), 4 * c); p.rot('body', -4, 14 * wave(u), -5 * c); p.rot('head', 2, -7 * wave(u), 0); p.rot('jaw', 8 + 8 * wave(u, 2)); p.move('cap', y=.014 * abs(np.sin(TAU * (u - .18)))); legs(p, q['L'], q['R'], q['tL'], q['tR']); w = wave(u); hands(p, V3(-.36, .74 + .10 * max(-w, 0), .02 - .26 * w), V3(.42, .92 + .14 * abs(wave(u, 1, .0)), .28), (-62 + 24 * wave(u, 2), 0, 0))


f.clip('move', .78, loop=True, fn=walk, events=[(.01, 'step'), (.40, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                            # grows out of the floor, the husk peels down, the shako lands last
    g = key(t, (0, .02), (.35, 1.14, 'out'), (.50, .94), (.65, 1.)); p.size('root', min(1, g * 1.2), g, min(1, g * 1.2)); c = key(t, (.20, 1), (.62, 0, 'back')); p.rot('collL', 0, 0, -58 * c); p.rot('collR', 0, 0, 58 * c); p.rot('collL', 22 * c); p.rot('collR', 22 * c); p.move('cap', y=key(t, (0, .0), (.25, 0), (.55, .55, 'out'), (.82, 0, 'in'))); p.rot('cap', key(t, (.25, 0), (.82, 360, 'lin'))); p.rot('head', 22 * bump(t, .80, .98)); p.squash('body', 1 - .10 * bump(t, .80, .98)); p.rot('jaw', 6 + 24 * bump(t, .5, .82) + 26 * bump(t, .92, 1.15)); up = key(t, (.3, 0), (.55, 1, 'back'), (.85, 1), (1.15, 0)); legs(p); hands(p, lerp(LH, (-.50, 1.15, .1), up), lerp(RH, (.50, 1.25, .1), up), (34 - 110 * up, -10, 0))


f.clip('spawn', 1.15, fn=spawn, events=[(.05, 'open'), (.82, 'land')], follow=SW, floor=None)


def hurt(p, t, u): k = hit(u); p.rot('hips', -5 * k); p.rot('body', 24 * k, 8 * k); p.rot('head', -20 * k, 0, 10 * k); p.rot('jaw', 24 * k); p.move('cap', y=.13 * k); p.rot('cap', -14 * k, 0, 16 * k); p.rot('mustL', 0, 0, -34 * k); p.rot('mustR', 0, 0, 34 * k); p.rot('lidL', 40 * k); p.rot('lidR', 40 * k); p.move('hips', y=-.03 * k, z=-.05 * k); legs(p); hands(p, LH + V3(-.12, .12, .05) * k, RH + V3(.10, .20, -.02) * k, (34 - 40 * k, -10, 0))      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):
    p.move('hips', y=-.05, x=.03 * wave(u)); p.rot('hips', 5 * wave(u), 0, 6 * wave(u, 1, .25)); p.rot('body', 8 + 5 * wave(u, 1, .1), 0, 8 * wave(u, 1, .3)); p.rot('head', 10 + 8 * wave(u, 1, .2), 0, 13 * wave(u, 1, .4)); p.rot('jaw', 20); p.rot('cap', 9 * wave(u, 1, .1) + 10, 0, 13 * wave(u, 1, .55)); p.rot('mustL', 0, 0, 24); p.rot('mustR', 0, 0, -24)
    for n, h in (('L', 0), ('R', .5)): p.rot('eye' + n, 26 * wave(u, 2, h), 26 * wave(u, 2, h + .25)); p.rot('lid' + n, -10)
    legs(p); hands(p, V3(-.46, .60 + .03 * wave(u), .16), V3(.46, .58 - .03 * wave(u), .18), (38 + 8 * wave(u, 1, .3), 20, 0))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # salutes himself, then twirls the crop
    k = key(t, (0, 0), (.20, 1, 'back'), (.62, 1), (.80, 0)); w = key(t, (.62, 0), (.80, 1), (1.18, 1), (1.4, 0)); p.squash('body', 1 + .06 * k); p.rot('body', -8 * k); p.rot('head', -10 * k + 5 * w, 8 * w, 4 * w); p.rot('jaw', 22 * bump(t, .25, .60) + 14 * w * abs(np.sin(t * 14))); p.move('hips', y=.02 * k - .012); legs(p); hands(p, lerp(LH, (-.27, 1.33, .20), k), lerp(RH, (.50, .98, .30), w), (34 * (1 - w) - 40 * w, -10 + 0 * w, 0) if w < .5 else (-40, 0, 720 * ramp(t, .74, 1.24)), wl=(0, 0, 40 * k)); p.rot('lidL', 24 * k); p.rot('lidR', 24 * k)


f.clip('taunt', 1.4, fn=taunt, follow=SW)
# whistle: blows himself up, both arms high, the crop is the baton. Down: everybody runs
UP = V3(-.50, 1.42, .06)


def tell_whistle(p, t, u): k = key(t, (0, 0), (.14, -.15), (.46, 1, 'back'), (.75, 1)); s = tremble(t, .46, .55, .75); p.move('hips', y=.05 * k - .012); p.rot('body', -14 * k); p.size('body', 1 + .15 * max(k, 0), 1 + .08 * k, 1 + .20 * max(k, 0)); p.size('head', 1 / (1 + .10 * max(k, 0))); p.rot('head', -8 * k, 0, 2 * s); p.rot('jaw', -4 * k); p.rot('mustL', 0, 0, -30 * k + 3 * s); p.rot('mustR', 0, 0, 30 * k + 3 * s); p.rot('lidL', 40 * k); p.rot('lidR', 40 * k); p.rot('collL', 0, 0, -20 * k); p.rot('collR', 0, 0, 20 * k); legs(p); hands(p, lerp(LH, UP, k), lerp(RH, UP * (-1, 1, 1), k), (34 - 118 * k + 4 * s, 0, 0), pl=(-1, .1, -.2), pr=(1, .1, -.2))       # noqa: E302,E704


def do_whistle(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.03, 0), (.12, 1, 'in'), (.50, 1), (.90, 0)); o = max(1 - k - c, 0); sh = np.sin(t * 60) * bump(t, .08, .55); p.move('hips', y=.05 * k - .03 * c - .012 * o, z=.03 * c); p.rot('body', -14 * k + 22 * c); q = 1 + .15 * k - .05 * c; p.size('body', q, 1 + .08 * k - .05 * c, 1 + .20 * k - .05 * c); p.size('head', 1 / (1 + .10 * k)); p.rot('head', -8 * k - 22 * c, 2 * sh, 2 * sh); p.rot('jaw', -4 * k + 34 * c + 3 * sh); p.rot('mustL', 0, 0, -30 * k + 26 * c + 5 * sh); p.rot('mustR', 0, 0, 30 * k - 26 * c + 5 * sh); p.rot('lidL', 40 * k - 14 * c); p.rot('lidR', 40 * k + 6 * c); p.move('cap', y=.05 * c); p.rot('collL', 0, 0, -20 * k); p.rot('collR', 0, 0, 20 * k); legs(p)
    hands(p, UP * k + V3(-.52, .74, .20) * c + LH * o, UP * (-1, 1, 1) * k + V3(.36, 1.02, .58) * c + RH * o, (34 * o - 84 * k + 4 * c, 0, 0), pl=(-1, .1, -.2), pr=(1, .1, -.2))


f.clip('tell_whistle', .75, fn=tell_whistle, follow=SW); f.clip('do_whistle', .90, fn=do_whistle, events=[(.10, 'strike'), (.10, 'whistle')], follow=SW)


# crop: over the shoulder, across the player
def tell_crop(p, t, u): k = key(t, (0, 0), (.12, -.12), (.40, 1, 'back'), (.62, 1)); s = tremble(t, .40, .48, .62); p.rot('hips', 0, 16 * k); p.rot('body', -8 * k, 26 * k, 4 * k); p.rot('head', 2, -34 * k, -4 * k); p.rot('jaw', 22 * k); p.rot('lidR', -8 * k); p.move('hips', z=-.08 * k, y=.01 * k - .012); legs(p, (-.135, .095, .10 * k), (.135, .095, -.16 * k)); hands(p, LH + V3(-.06, .14, .28) * k, lerp(RH, (.62, 1.36, -.16), k), (34 - 150 * k + 3 * s, 24 * k, 0), pr=(1, -.1, -.4))                         # noqa: E302,E704


def do_crop(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.03, 0), (.12, 1, 'in'), (.30, 1), (.70, 0)); o = max(1 - k - c, 0); w = key(t, (.02, 0), (.12, 1, 'in'), (.24, 1.5, 'out'), (.7, 1.5)); p.rot('hips', 0, 16 * k - 14 * c); p.rot('body', -8 * k + 20 * c, 26 * k - 34 * c, 4 * k); p.rot('head', 2 - 12 * c, -34 * k + 26 * c, -4 * k); p.rot('jaw', 22 * k + 10 * c); p.move('hips', z=-.08 * k + .26 * c, y=-.012 - .05 * c); legs(p, (-.135, .095, .10 * k - .10 * c), (.135, .095 + .06 * bump(t, .02, .14), -.16 * k + .46 * c)); hands(p, LH + V3(-.06, .14, .28) * k + V3(-.10, .06, -.22) * c, V3(.62, 1.36, -.16) * k + V3(.30 - .22 * w, 1.10 - .08 * w, .66) * c + RH * o, (34 * o - 116 * k + 14 * c, 24 * k + (20 - 66 * w) * c, 0), pr=(1, -.1, -.4))


f.clip('tell_crop', .62, fn=tell_crop, follow=SW); f.clip('do_crop', .70, fn=do_crop, events=[(.10, 'step'), (.12, 'strike')], follow=SW)


# volley: one knee up, the crop points at you like a saber
def tell_volley(p, t, u): k = key(t, (0, 0), (.14, -.12), (.44, 1, 'back'), (.75, 1)); s = tremble(t, .44, .52, .75); p.rot('hips', 0, -10 * k); p.rot('body', -6 * k, -16 * k, -6 * k); p.rot('head', 0, 22 * k, 4 * k); p.rot('jaw', 4); p.rot('lidL', 26 * k); p.rot('lidR', 10 * k); p.move('hips', y=.02 * k - .012); legs(p, (-.135, .095 + .26 * k, .20 * k), (.135, .095, -.005), 14 * k); hands(p, LH, lerp(RH, (.34, 1.52, .10), k), (34 - 124 * k + 3 * s, 0, 0), pr=(1, .2, -.1)); p.move('cap', y=.03 * k)                            # noqa: E302,E704


def do_volley(p, t, u):
    k = key(t, (0, 1), (.12, 0, 'in')); c = key(t, (.03, 0), (.12, 1, 'in'), (.55, 1), (.95, 0)); o = max(1 - k - c, 0); sh = np.sin(t * 60) * bump(t, .08, .5); p.rot('hips', 0, -10 * k - 12 * c); p.rot('body', -6 * k + 12 * c, -16 * k - 22 * c, -6 * k); p.rot('head', -8 * c, 22 * k + 32 * c, 4 * k); p.rot('jaw', 4 * k + 36 * c + 3 * sh); p.rot('lidL', 26 * k - 12 * c); p.rot('lidR', 10 * k); p.move('hips', y=.02 * k - .03 * c - .012, z=.10 * c); legs(p, (-.135, .095 + .26 * k, .20 * k - .18 * c), (.135, .095, -.005 + .26 * c), 14 * k); hands(p, LH + V3(-.04, .05, -.2) * c, V3(.34, 1.52, .10) * k + V3(.22, 1.13, .62) * c + RH * o, (34 * o - 90 * k + 1 * c + 2 * sh, 0, 0), pr=(1, .2, -.1)); p.move('cap', y=.03 * k)


f.clip('tell_volley', .75, fn=tell_volley, follow=SW); f.clip('do_volley', .95, fn=do_volley, events=[(.10, 'land'), (.12, 'fire')], follow=SW)


def panic(p, t, u):                                                                                                            # nobody left to give orders to: holds the shako and runs on the spot
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, .7, .24, .42, ph); q[n] = (s * .16, .095 + y, z)
    w = wave(u); p.move('hips', y=.05 * abs(wave(u, 1, .1)) - .05); p.rot('hips', 6, -14 * w, 6 * w); p.rot('body', 14 + 4 * wave(u, 2), 16 * w, 0); p.rot('head', -14, 26 * wave(u, 1, .3), 8 * w); p.rot('jaw', 30 + 6 * wave(u, 2)); p.rot('lidL', -14); p.rot('lidR', -20); p.move('cap', y=.03 + .05 * abs(w)); p.rot('mustL', 0, 0, 22 * w); p.rot('mustR', 0, 0, 22 * w); legs(p, q['L'], q['R']); hands(p, V3(-.27, 1.52 + .05 * abs(w), .06), V3(.50, 1.28 + .16 * w, .12), (-80 + 40 * wave(u, 2), 0, 30 * w), pl=(-1, .1, -.1), pr=(1, .1, -.1))


f.clip('panic', .5, loop=True, fn=panic, events=[(.12, 'step'), (.37, 'step')], follow=SW)


def die(p, t, u):                                                                                                              # last salute, then he falls like a tree; the shako stays in the air a little longer
    k = key(t, (0, 0), (.20, 1, 'back'), (.50, 1), (.72, .2)); a = key(t, (.42, 0), (.90, -86, 'in'), (.98, -80, 'out'), (1.06, -86, 'in'), (1.4, -86)); b = -a / 86; p.rot('root', a); p.rot('body', 6 * b, 0, 0); p.rot('jaw', key(t, (0, 4), (.45, 4), (.6, 34, 'out'), (1.0, 14))); p.rot('lidL', key(t, (.05, 0), (.25, 24), (.5, -20), (.9, -20), (1.1, 100))); p.rot('lidR', key(t, (.05, 0), (.25, 24), (.5, -20), (.9, -20), (1.1, 100)))
    p.move('hips', y=-.012 * (1 - b)); W = p.where; G = p.world()[0][p.sk.i('root')]; legs(p, G @ V3(-.16, .095 - .02 * b, .02), G @ V3(.16, .095, .10 * b)); hands(p, lerp(LH, (-.27, 1.33, .20), k) if b < .02 else lerp(G @ lerp(LH, (-.27, 1.33, .20), k), G @ V3(-.58, .95, -.05), b), lerp(RH, G @ V3(.60, .98, -.02), b), (34 - 33 * b, 60 * b, 0), wl=(0, 0, 40 * k)); cx = key(t, (.50, 0), (.90, .55, 'out'), (1.18, 0, 'in')); p.move('cap', y=0 + .10 * b, z=cx + .04 * b); p.rot('cap', 40 * bump(t, .5, 1.18) + 16 * b, 0, 14 * b); p.rot('mustL', 0, 0, 20 * b); p.rot('mustR', 0, 0, -20 * b)


f.clip('die', 1.4, fn=die, events=dict(fall=.45, land=.90, hat=1.18), follow=SW[:2])

f.hit('body', 'capsule', (.33, .76), (0, .13, .02)); f.hit('head', 'sphere', .29, (0, .20, .05), 'weak'); f.hit('cap', 'sphere', .25, (0, .13, 0), 'weak'); f.hit('hips', 'sphere', .33, (0, -.12, 0)); f.hit('footL', 'sphere', .20, (0, .08, .05)); f.hit('footR', 'sphere', .20, (0, .08, .05)); f.hit('foreL', 'sphere', .19, (0, -.10, .05)); f.hit('foreR', 'sphere', .19, (0, -.10, .05))
f.point('mouth', 'jaw', (0, 1.11, .28), model=True); f.point('crop', 'crop1', (.42, .66, .80), model=True); f.point('hat', 'cap', (0, 1.66, 0), model=True)

if __name__ == '__main__': f.main()
