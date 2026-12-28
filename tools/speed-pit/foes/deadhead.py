"""DEADHEAD: a roadie who followed the band for so long that his head has a tour of its own. He unscrews it, throws it, and then the rest of him goes to look for it."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403
import _f7head as H7

f = Foe('deadhead', 'DEADHEAD', 'Loses his head at every show.', floor=FLOOR, size=1.8, radius=.42, height=1.92, tex=1024, pen=.0060, accent='#ff7212', stats=dict(hp=110, speed=1.3), stride=.90, aim='head', aimLimit=(55, 30), outline=1., pitch=6)
C = V3(0, 1.585, .020); B = Biped(f, (0, .90, 0), (0, 1.06, 0), C - (0, .165, .02), C + (0, -.095, .02), (-.180, 1.265, 0), (-.305, 1.020, .0), (-.355, .770, .045), (-.080, .860, 0), (-.092, .480, .020), (-.098, .105, -.010))
f.bone('spring', 'chest', (0, 1.385, 0)); f.bone('ball', 'spring', (0, 1.500, 0)); f.bone('pass', 'chest', (0, 1.255, .125)); f.bone('tape', 'hips', (-.165, .930, .06)); H7.head(f, C)

# ---- body: slouch, belly, bell-bottoms
S = Sculpt(res=.0085, zone='shirt', bone='chest'); S.add(ell((0, 1.175, .0), (.170, .165, .122))).add(ell((0, 1.010, .035), (.172, .135, .158)), .05, 'shirt', 'hips').add(cone((-.135, 1.262, 0), (.135, 1.262, 0), .072, .072), .04, 'shirt', 'chest').add(ell((0, .885, .0), (.158, .095, .135)), .012, 'jeans', 'hips').add(torus((0, 1.345, .006), .076, .024, (10, 0, 0)), .012, 'collar', 'chest'); S.welt(ell((0, .98, .025), (.176, .075, .160)), .008, .008) if False else None; f.sculpt('body', S, tris=760, weights=Soft(.09))
f.add('hem', turned([(.160, .945), (.188, .925), (.192, .938), (.172, .985)], 14, zones=['shirt'] * 3, shape=lambda a, y: 1 + .035 * np.cos(a * 7)).at((0, 0, .022)), 'shirt', 'hips', line=.8, contact=.4)
f.add('belt', merge(ring((0, .905, .010), .158, .016, 14, 5)), 'belt', 'hips', line=.7, contact=.4); f.add('tape', merge(ring((-.185, .868, .055), .052, .024, 12, 5, (0, 0, 90))), 'tape', 'tape', line=.8, contact=.4); f.add('tape2', ring((-.188, .855, -.040), .040, .017, 9, 5, (0, 14, 90)), 'cuff', 'tape', line=.7, contact=.4)
S = Sculpt(res=.0090, zone='jeans', bone='thighL'); A = B.an; S.add(cone(B.hi, B.kn, .088, .064)).add(cone(B.kn, A + (0, .15, 0), .064, .078), .02, 'jeans', 'shinL').add(cone(A + (0, .15, 0), A + (0, .010, .010), .078, .122), .02, 'jeans', 'shinL').cut(plane((0, 1, 0), A[1] - .055), .004).add(ell(A + (0, -.055, .085), (.066, .058, .108)), 0, 'boot', 'footL').add(ell(A + (0, -.05, -.01), (.056, .055, .068)), .02, 'boot', 'footL').cut(plane((0, 1, 0), .004), 0); f.sculpt('legL', S, tris=370, weights=Soft(.06)); f.mirror('legL')
S = Sculpt(res=.0078, zone='felt', bone='armL'); Hd = B.ha; d = (Hd - B.el) / np.linalg.norm(Hd - B.el); S.add(cone(B.sh, B.el, .046, .040)).add(cone(B.el, Hd, .040, .033), .012, 'felt', 'foreL').add(cone(B.sh, B.sh * .42 + B.el * .58, .070, .078), .008, 'sleeve', 'armL').add(ell(Hd + d * .052, (.034, .062, .050), (0, 0, -10)), .012, 'felt', 'handL')
for k, (z, l) in enumerate(((.040, .088), (.006, .102), (-.030, .088))): a_ = Hd + d * .084 + (0, 0, z); S.add(cone(a_, a_ + d * l + (.012, 0, z * .3 + .012), .0195, .0155), .006, 'felt', 'handL')
S.add(cone(Hd + d * .020 + (0, 0, .034), Hd + d * .072 + (.014, 0, .096), .0190, .0150), .008, 'felt', 'handL'); f.sculpt('armL', S, tris=430, weights=Chain(['armL', 'foreL', 'handL'], tuple(Hd + d * .2), .5), contact=.4); f.mirror('armL')
f.add('cuffs', ring(Hd - d * .015, .038, .016, 9, 5, (0, 0, -11)), 'cuff', 'handL', line=.6, contact=.3); f.mirror('cuffs')
# ---- the neck: a brass socket and a spring with a green idea on top; as long as the head is on, all that sits inside it
f.add('socket', turned([(0, 1.36), (.074, 1.36), (.080, 1.375), (.076, 1.405), (.062, 1.412), (.056, 1.400), (0, 1.395)], 14), 'brass', 'chest', line=.8, contact=.4)
f.add('coil', pipe([(np.sin(a) * .036, 1.395 + .085 * a / (TAU * 3), np.cos(a) * .036) for a in np.linspace(0, TAU * 3, 19)], .012, 4, 19), 'steel', lambda V: (lambda h: dict(spring=1 - h, ball=h))(ss(1.40, 1.48, V[:, 1])), line=.6, contact=0); f.add('ball', globe((0, 1.515, 0), (.056, .056, .056), 12, 8), 'gem', 'ball', line=.8, contact=0)
f.add('cord', pipe([(-.080, 1.350, .030), (-.070, 1.300, .105), (-.022, 1.225, .148), (0, 1.205, .156), (.022, 1.225, .148), (.070, 1.300, .105), (.080, 1.350, .030)], .0075, 5, 10), 'cuff', 'chest', line=.4, contact=.2); f.add('pass', plate([(-.050, 0), (.050, 0), (.050, -.130), (-.050, -.130)], .014, .004).at((0, 1.205, .160), (-15, 0, 0)), 'pass', 'pass', line=.7, contact=.3, dens=1.6)

N0 = dict(grime=0, scuff=0)
f.coat('shirt', '#ff3f9c', shade='#6a1a9c', hi='#ffd0ec', dots=.7, solid=.35, grime=.1, scuff=0); f.coat('sleeve', '#ff3f9c', shade='#6a1a9c', hi='#ffd0ec', dots=.7, solid=.35, **N0); f.coat('collar', '#18c8c0', shade='#0a4a90', hi='#c0fff4', **N0); f.coat('jeans', '#3a6aff', shade='#1a1a90', hi='#b8d0ff', dots=.85, grime=.15, scuff=0); f.coat('boot', '#ff8a2a', shade='#8a2a3c', hi='#ffe0b0', **N0); f.coat('belt', '#4a1a7c', shade='#200a48', hi='#c0a0ff', **N0)
f.coat('tape', '#fff2e2', shade='#a88ad0', hi='#ffffff', **N0); f.coat('cuff', '#18c8c0', shade='#0a4a90', hi='#c0fff4', **N0); f.coat('steel', '#d8d0ff', shade='#5a4ab0', hi='#ffffff', shine=.6, **N0); f.coat('pass', '#fff6e8', shade='#a898d8', hi='#ffffff', shine=.2, **N0)
SWIRL = [hexc(rgb(c)) if False else c for c in ('#ff3f9c', '#ff9a2a', '#fff2d8', '#18c8c0', '#7a3af0')]


@f.under
def pattern(t):
    x, y, z = t.P.T; H7.paint(t, C); m = t.at('shirt') + t.at('sleeve')
    for on, (cx, cy) in (('shirt', (0, 1.075)), ('sleeve', (0, 0))):
        if on == 'shirt': r_ = np.hypot(x * 1.0, y - cy); a = np.arctan2(y - cy, x * np.where(z > 0, 1, -1))
        else: r_ = np.linalg.norm(t.P - B.sh * np.stack([np.where(x < 0, 1., -1.), 1 + 0 * x, 1 + 0 * x], 1), axis=1); a = np.arctan2(z, x) * 1.
        u = a / TAU * 5 + 6.0 * np.log(r_ + .05) + t.noise(7, 2, 3) * .35; k = np.mod(np.floor(u), 5).astype(int); e = np.abs(np.mod(u, 1) - .5)
        for i, c in enumerate(SWIRL[1:], 1): t.fill(t.at(on) * (k == i), c)
        t.fill(t.at(on) * (e > .455), '#fff6e8')
    j = t.at('jeans'); t.fill(j * t.edge(np.abs(y - .085) - .007) * (y < .12), '#ffd0a0'); b = t.at('coil') if False else None


@f.over
def drawings(t):
    patch(t, 'legL', B.kn + (-.015, .0, .062), (-.1, 0, 1), .12, '#ff8a2a', deg=10); None

    def face(cv): cv.put(cv.mask(ellipse((0, -4), 26)), '#ff7212'); [cv.put(cv.mask(ellipse((s * 9, 1), 4)), '#2a0a4a') for s in (-1, 1)]; cv.put(cv.mask(ellipse((0, -12), 12, 6)), '#2a0a4a'); [cv.put(cv.mask(ellipse((s * 22, 10 - k * 12), 8)), '#ff7212') for s in (-1, 1) for k in range(3)]; [cv.put(cv.mask(ellipse((k * 9 - 18, 38), 3.5)), '#18c8c0') for k in range(5)]
    t.decal((0, 1.142, .186), (0, .26, 1), .125, face, on='pass', depth=.03)
    t.stitch([V3(-.10, y, .10) for y in (.82, .74, .66)], on='legL', color='#ffd0a0')


# ================================================================================================ moves
F0 = V3(-.115, .105, .0); FM = V3(-1, 1, 1); SW = [(['hairL'], 3.0, .32, .7), (['hairR'], 3.0, .32, .7), ('hairT', 3.6, .28, .8), ('pass', 2.4, .22), ('tape', 2.6, .3)]
D0 = B(hip=(0, -.05, .02), hr=(-8, 0, 0), cr=(14, 0, 0), dr=(4, 0, 0), l=V3(-.36, .83, .10), r=V3(.36, .83, .10), pl=(-1, .1, -.7), pr=(1, .1, -.7), a=F0, b=F0 * FM, ya=-20, yb=20, jaw=4., lid=(4, 4))
HM = np.eye(3)


def tip(p): return p.where('handR') + p.world()[0][p.sk.i('handR')] @ V3(.030, -.155, .027)                                          # noqa: E302
def fly_(p, at, R): put(p, 'head', at, p.world()[0][0] @ R); return p                                                            # the head somewhere in the frame of root, turned by R
def off(p, u=0., k=1.): p.size('head', .01); w = wave(u, 2); p.rot('spring', 14 * k * wave(u, 1), 0, 16 * k * wave(u, 1, .25)); p.size('ball', 1.25 + .10 * w); p.move('ball', 0, .03 + .02 * w * k, 0); return p      # noqa: E302,E704
def idleq(u): s = wave(u, 1); n = abs(wave(u, 2)); return B(D0, hip=(.025 * s, -.05 - .012 * n, .02), hr=(-8, 0, 3 * s), cr=(14 + 3 * n, 0, -4 * s), dr=(2 + 14 * n, 0, 6 * s), l=V3(-.36, .83 + .02 * n, .10 + .02 * s), r=V3(.36, .83 + .02 * n, .10 - .02 * s), jaw=4 + 6 * n, lid=(4 + 50 * bump(u, .1, .2), 4 + 50 * bump(u, .1, .2)))       # noqa: E302,E704


f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: B.put(p, idleq(u)), follow=SW)                                                  # noqa: E305


def lope(u, headless=0.):
    s = -np.cos(TAU * (u - .06)); d = abs(np.sin(TAU * (u - .06))); q = B(D0, hip=(.03 * s, -.075 + .055 * d, 0), hr=(-4, 8 * s, 5 * s), cr=(14, -14 * s, -6 * s), dr=(-4 + 14 * d, 6 * s, 5 * s), l=V3(-.34, .86 + .04 * d, .10 - .20 * s), r=V3(.34, .86 + .04 * d, .10 + .20 * s), jaw=8 * d, **B.walk(u, .90, .09, .60, 20, -.01))
    if headless: q.update(l=V3(-.22 + .10 * s, 1.24 + .06 * wave(u, 2), .48), r=V3(.22 + .10 * s, 1.18 - .06 * wave(u, 2), .48), pl=np.array((-1, -.5, 0.)), pr=np.array((1, -.5, 0.)), wl=np.array((-60 + 20 * wave(u, 2), 0, 0.)), wr=np.array((-60 - 20 * wave(u, 2), 0, 0.)), cr=np.array((4, 22 * wave(u, 1, .1), 0.)))
    return q


f.clip('move', .72, loop=True, fn=lambda p, t, u: B.put(p, lope(u)), events=[(0., 'step'), (.36, 'step')], follow=SW)
BOTH = B(D0, l=V3(-.20, 1.60, .10), r=V3(.20, 1.60, .10), pl=(-1, -.3, .3), pr=(1, -.3, .3), wl=(0, 0, 24), wr=(0, 0, -24), cr=(4, 0, 0), dr=(0, 0, 0), jaw=14, lid=(-10, -10))
UP = B(BOTH, hip=(0, -.02, 0), l=V3(-.20, 1.78, .16), r=V3(.20, 1.78, .16)); BK = B(D0, hip=(.02, -.10, -.06), hr=(-6, -24, 0), cr=(-6, -40, 10), l=V3(-.10, 1.34, .52), pl=(-1, -.4, 0), wl=(-80, 0, 0), r=V3(.52, 1.46, -.30), pr=(1, -.6, -.4), wr=(40, 0, -60), a=F0 + (-.02, 0, .24), b=(F0 + (-.04, 0, -.18)) * FM)
def inv(p, w): A = p.world()[0][0]; return A.T @ (w - p.where('root'))


def tell_throw(p, t, u):                                                                                                          # both hands up, two turns to the left, plop, and a pitcher's windup
    q = B.seq(t, (0, idleq(0.)), (.10, BOTH), (.24, UP), (.44, BK, 'back'), (.70, B(BK, hip=(.02, -.12, -.09), cr=(-10, -46, 12), r=V3(.52, 1.44, -.36)))); B.put(p, q); k = ramp(t, .22, .44)
    if t > .08: h0 = V3(0, 1.42 + .20 * ramp(t, .10, .24), .06); fly_(p, lerp(h0, inv(p, tip(p)) + V3(0, .02 + .012 * tremble(t, .46, .5, .7), 0), k) + (0, .30 * bump(t, .22, .44), 0), rot((-16 * k, 30 * k, 0)) @ rot((0, 720 * ramp(t, .08, .24), 0))); p.rot('jaw', 14 + 16 * abs(np.sin(t * 34))); p.rot('spring', 0, 0, 30 * np.sin(t * 40) * np.exp(-max(0, t - .24) * 7) * (t > .24))
    p.size('head', 1 + .12 * k)


f.clip('tell_throw', .7, fn=tell_throw, follow=SW[:4])
HL = B(D0, hip=(0, -.06, .02), hr=(-4, 0, 0), cr=(6, 0, 0), l=V3(-.24, 1.20, .46), r=V3(.24, 1.14, .46), pl=(-1, -.5, 0), pr=(1, -.5, 0), wl=(-60, 0, 0), wr=(-60, 0, 0))
def hlq(u): s = wave(u, 1); return B(HL, hip=(.03 * s, -.06 + .01 * wave(u, 2), .02), cr=(6 + 6 * wave(u, 1, .2), 24 * s, 0), l=V3(-.24 + .12 * wave(u, 1), 1.20 + .10 * wave(u, 2), .46), r=V3(.24 + .12 * wave(u, 1), 1.14 - .10 * wave(u, 2), .46), wl=(-60 + 26 * wave(u, 2, .1), 0, 0), wr=(-60 - 26 * wave(u, 2, .1), 0, 0))                                  # noqa: E302,E704


def do_throw(p, t, u):                                                                                                            # noqa: E302
    E = B(BK, hip=(.02, -.12, -.09), cr=(-10, -46, 12), r=V3(.52, 1.44, -.36)); F_ = B(D0, hip=(0, -.12, .12), hr=(16, 24, 0), cr=(26, 34, -8), l=V3(-.40, 1.0, -.20), pl=(-1, .1, -.6), r=V3(.12, 1.16, .62), pr=(1, -.4, 0), wr=(-70, 0, 0), a=F0 + (-.02, 0, .24), b=(F0 + (-.04, .03, -.22)) * FM, tb=30)
    q = B.seq(t, (0, E), (.05, E), (.18, F_, 'in'), (.32, B(F_, hip=(0, -.16, .16), r=V3(-.10, .84, .52), cr=(34, 40, -8)), 'out'), (.8, hlq(0.))); B.put(p, q)
    if t < .165: k = ramp(t, .04, .16) ** 1.3; fly_(p, inv(p, tip(p)) + V3(0, .02, .12 * k), rot((-16 * (1 - k), 30 * (1 - k), 0))); p.size('head', 1.12); p.rot('jaw', 40)
    else: off(p, u, 1.); p.rot('spring', 30 * np.sin(t * 30) * np.exp(-(t - .16) * 4), 0, 0)


f.clip('do_throw', .8, fn=do_throw, events=dict(fire=.16), follow=SW[3:])
f.clip('headless', 1.6, loop=True, fn=lambda p, t, u: off(B.put(p, hlq(u)), u), follow=SW[3:])
f.clip('search', 1.0, loop=True, fn=lambda p, t, u: off(B.put(p, lope(u, 1.)), u), events=[(0., 'step'), (.5, 'step')], follow=SW[3:])


def chase(p, t, u):
    s = -np.cos(TAU * (u - .05)); d = abs(np.sin(TAU * (u - .05))); B.put(p, B(D0, hip=(0, -.10 + .10 * d, 0), hr=(16, 10 * s, 0), cr=(12, -14 * s, 0), l=V3(-.30, 1.62 + .10 * wave(u, 2), .16), r=V3(.30, 1.62 - .10 * wave(u, 2), .16), pl=(-1, -.2, 0), pr=(1, -.2, 0), wl=(0, 0, 30 * wave(u, 2)), wr=(0, 0, 30 * wave(u, 2)), **B.walk(u, 1.40, .22, .40, 34, -.06))); off(p, u, 1.6)


f.clip('chase', .6, loop=True, fn=chase, events=[(0., 'step'), (.3, 'step')], follow=SW[3:])
DN = B(D0, hip=(0, -.36, -.10), hr=(40, 0, 0), cr=(44, 0, 0), l=V3(-.15, .30, .50), r=V3(.15, .30, .50), pl=(-1, 0, -.3), pr=(1, 0, -.3), wl=(-20, 0, 40), wr=(-20, 0, -40), a=F0 + (-.06, 0, .06), b=(F0 + (-.06, 0, .06)) * FM)


def fetch(p, t, u):                                                                                                               # picks it up, screws it on: two turns, click, a nod to see whether it holds
    q = B.seq(t, (0, hlq(0.)), (.20, DN), (.28, DN), (.48, B(UP, l=V3(-.19, 1.70, .12), r=V3(.19, 1.70, .12))), (.70, B(BOTH, hip=(0, -.08, .02), jaw=4, lid=(60, 60)), 'in'), (.78, B(BOTH, hip=(0, -.05, .02), jaw=20, lid=(-14, -14))), (1.0, idleq(0.))); B.put(p, q)
    if t < .16: off(p, 0, 1 - t * 5)
    elif t < .70: g = V3(0, .20, .52); top = V3(0, 1.66, .06); on = p.where('head'); at = key(t, (.16, g), (.28, g), (.46, top), (.52, top)); k = ramp(t, .50, .70); A = p.world()[0][p.sk.i('chest')]; put(p, 'head', lerp(p.where('root', at), on, k), A @ rot((0, -720 * k, 0)) if t > .46 else rot((40 * (1 - ramp(t, .28, .46)), 0, 0))); p.size('head', ramp(t, .15, .20)); p.rot('jaw', 10 + 14 * abs(np.sin(t * 30)))


f.clip('fetch', 1.0, fn=fetch, events=dict(snap=.70), follow=SW)


def spawn(p, t, u):                                                                                                               # the body comes first, out of the ground like toast; the head has the later train
    y = key(t, (0, -2.1), (.22, .42, 'out'), (.42, 0, 'in'), (1.1, 0)); sq = B(HL, hip=(0, -.26, -.02), cr=(26, 0, 0), l=V3(-.42, .86, .22), r=V3(.42, .86, .22), wl=(0, 0, 0), wr=(0, 0, 0)); hu = B(HL, l=V3(-.30, 1.72, .10), r=V3(.30, 1.72, .10), pl=(-1, -.2, 0), pr=(1, -.2, 0), wl=(0, 0, -20), wr=(0, 0, 20))
    q = B.seq(t, (0, hu), (.24, hu), (.44, sq), (.58, B(HL, cr=(-8, 0, 0))), (.70, B(HL, cr=(-8, 0, 0), hip=(0, -.05, 0))), (.78, B(D0, hip=(0, -.20, 0), cr=(20, 0, 0), dr=(20, 0, 0), lid=(70, 70), jaw=30), 'out'), (.90, B(D0, hip=(0, -.03, 0), dr=(-6, 0, 0), lid=(-14, -14), jaw=16)), (1.1, idleq(0.))); q['root'] = (0, y, 0); B.put(p, q)
    if t < .24: off(p, 0, 0)
    elif t < .72: h = p.where('head'); k = (.72 - t) / .48; put(p, 'head', h + V3(0, 3.0 * k, 0), rot((720 * k, 0, 0))); p.rot('jaw', 30)


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.42, snap=.72), follow=SW, floor=None)


def loose(p, dy, R): h = p.where('head'); A = p.world()[0][p.sk.i('head')]; put(p, 'head', h + V3(0, dy, 0), A @ R)


def hurt(p, t, u): k = hit(u); B.put(p, B.mix(idleq(0.), B(D0, hip=(-.02, -.06, -.06), hr=(-10, 0, 0), cr=(-4, 10, 6), jaw=34, lid=(-16, -16), l=V3(-.44, 1.0, .10), r=V3(.44, 1.0, .10)), k)); loose(p, .10 * k, rot((-26 * k, 40 * k, 14 * k)))


f.clip('hurt', .25, fn=hurt, follow=SW)


def stun(p, t, u): B.put(p, B(D0, hip=(.05 * wave(u, 1), -.08, .02), hr=(-4, 0, 6 * wave(u, 1)), cr=(8, 0, 8 * wave(u, 1, .2)), l=V3(-.40, .84, .06), r=V3(.40, .84, .06), jaw=20, lid=(20, 40))); loose(p, .07 + .02 * wave(u, 2), rot((18 * wave(u, 1, .25), 360 * u, 18 * wave(u, 1)))); spin_eyes(p, u, 22, 2)


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # spins it on one finger like a ball, grinning all the way round
    FI = B(D0, hip=(-.04, -.05, 0), cr=(0, 0, -8), r=V3(.42, 1.50, .16), pr=(1, -.8, 0), wr=(0, 0, 0), l=V3(-.30, .92, .10), pl=(-1, .2, -.4), wl=(0, 40, 60)); q = B.seq(t, (0, idleq(0.)), (.14, BOTH), (.26, UP), (.42, FI), (1.0, FI), (1.18, UP), (1.30, B(BOTH, jaw=6)), (1.45, idleq(0.))); B.put(p, q)
    if .12 < t < 1.30:
        b = V3(0, 1.44 + .22 * ramp(t, .14, .26) - .18 * ramp(t, 1.18, 1.30), .06); a = inv(p, tip(p)) + (0, .045, 0); k = ramp(t, .26, .44) * (1 - ramp(t, .98, 1.18)); fly_(p, lerp(b, a, k) + (0, .20 * bump(t, .26, .46) + .20 * bump(t, .96, 1.2), 0), rot((8 * k * np.sin(t * 20), 360 * 4 * ramp(t, .16, 1.28), 8 * k))); p.rot('jaw', 26)
        p.rot('spring', 12 * np.sin(t * 18), 0, 12 * np.cos(t * 18))


f.clip('taunt', 1.45, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # pop goes the head; the body sits down, holds out both hands and actually catches it; then they fall over together, content
    ST = B(D0, hip=(0, -.76, -.05), hr=(-14, 0, 0), cr=(16, 0, 0), l=V3(-.18, .62, .36), r=V3(.18, .62, .36), pl=(-1, -.4, -.2), pr=(1, -.4, -.2), wl=(-60, 0, 70), wr=(-60, 0, -70), a=V3(-.24, .12, .60), b=V3(.24, .12, .60), ta=-70, tb=-70, ka=(-.4, 1, .2), kb=(.4, 1, .2)); LY = B(ST, rr=(-74, 0, 0), root=(0, .20, .10), hip=(0, -.76, -.05), hr=(-14, 0, 0), cr=(0, 0, 0), l=V3(-.20, .50, .34), r=V3(.20, .50, .34))
    q = B.seq(t, (0, idleq(0.)), (.12, B(D0, hip=(0, .02, 0), l=V3(-.46, 1.2, .1), r=V3(.46, 1.2, .1), pl=(-1, -.3, -.3), pr=(1, -.3, -.3))), (.42, ST, 'in'), (.52, B(ST, hip=(0, -.72, -.05))), (.74, ST), (.82, B(ST, hip=(0, -.77, -.05), l=V3(-.18, .52, .34), r=V3(.18, .52, .34)), 'out'), (.98, ST), (1.3, LY, 'in'), (1.4, LY)); B.put(p, q); h0 = V3(0, 1.42, .02); la = p.where('root', V3(0, .53, .40)) if t < 1. else None
    if t > .06:
        y = key(t, (.06, 1.42), (.38, 2.7, 'out'), (.76, .56, 'in'), (.82, .46, 'out'), (.98, .56)); at = V3(0, y, lerp(.02, .40, ramp(t, .06, .76))); R = rot((-720 * ramp(t, .06, .76), 0, 0)) @ rot((0, 180 * 0, 0)); A = p.world()[0][0]; put(p, 'head', p.where('root', at), A @ R); p.rot('jaw', 40 * (1 - ramp(t, .76, 1.0)) + 6 * bump(t, .9, 1.3)); [p.rot('lid' + s, -14 + 110 * ramp(t, .95, 1.25)) for s in 'LR']; p.rot('spring', 40 * np.sin(t * 26) * np.exp(-t * 3), 0, 0)


f.clip('die', 1.4, fn=die, events=dict(pop=.08, land=.42), follow=SW, floor=None)
f.hit('head', 'sphere', .22, (0, .165, .0), 'weak'); f.hit('ball', 'sphere', .10, (0, .015, 0), 'weak'); f.hit('chest', 'box', (.42, .40, .30), (0, .12, .02)); f.hit('hips', 'box', (.38, .30, .34), (0, .04, .02)); f.hit('foreL', 'capsule', (.075, .52), (-.02, -.13, .03)); f.hit('foreR', 'capsule', (.075, .52), (.02, -.13, .03)); f.hit('shinL', 'capsule', (.11, .62), (0, -.02, .02)); f.hit('shinR', 'capsule', (.11, .62), (0, -.02, .02))
f.point('neck', 'ball', (0, 1.515, 0), model=True); f.point('head', 'head', C, model=True); f.point('handR', 'handR', B.ha * (-1, 1, 1) + (.01, -.10, .03), model=True); f.point('mouth', 'jaw', C + (0, -.10, .16), model=True)

if __name__ == '__main__': f.main()
