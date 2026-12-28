"""MAMA HOARD: a hermit crab who moved into a wrecked tour van and never threw anything away. Lipstick, blue eyeshadow, pearls, four legs in four lost shoes, a car door for a left claw and a shopping cart for a right one.
The van looks back at you as well: one headlight stares, the other hangs out on its spring. Three pink padlocks hold it on her. When they are gone the van leaves like a cork, and there she stands in her underpants: soft, pink, mortified, very fast.
Origin on the floor under her body; the bind pose carries the van high above her so that everything gets clean paint, the stance puts it on."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))                                   # noqa: E401,E702
from foekit import *                                                                                                              # noqa: F401,F403
from _f1b import *                                                                                                                # noqa: F401,F403
import numpy as np

UP, SIT, TILT = 3.1, 1.25, 14.                                                                                                    # height of the van floor in the bind pose, on her back, and how far its nose points up
f = Foe('mamahoard', 'MAMA HOARD', 'She kept your drums. She kept everybody\'s everything.', floor=1, size=7., radius=1.4, height=4.6, tex=2048, pen=.017, accent='#ff3f8e', stats=dict(hp=6000, speed=2.2), stride=2.2, stance='shell y-%.2f rx-%.0f; jaw rx-15; lidL rx22; lidR rx22' % (UP - SIT, TILT), aim='head', aimLimit=(25, 12), outline=1.7, pitch=9)
v = lambda x, y, z: (x, y + UP, z)                                                                                                # noqa: E731 places on the van: y from its floor
B = f.bone
B('root', None, (0, 0, 0)); B('body', 'root', (0, 1., 0)); B('head', 'body', (0, 1.1, .30)); B('jaw', 'head', (0, .98, .80)); B('tongue', 'jaw', (0, .92, 1.25)); B('belly0', 'body', (0, 1.05, .05)); B('belly1', 'belly0', (0, 1.0, -.70)); B('belly2', 'belly1', (0, 1.02, -1.42))
B('stalkL', 'head', (-.36, 1.55, 1.18)); B('tipL', 'stalkL', (-.52, 2.12, 1.42)); B('stalkR', 'head', (.36, 1.55, 1.18)); B('tipR', 'stalkR', (.52, 2.12, 1.42)); B('antL', 'head', (-.16, 1.62, 1.35)); B('antR', 'head', (.16, 1.62, 1.35))
SH, EL, WR = V3(.86, 1.02, .74), V3(1.62, .74, 1.62), V3(2.0, 1.45, 1.85)
for s, m in (('L', -1), ('R', 1)): B('arm' + s, 'body', SH * (m, 1, 1)); B('fore' + s, 'arm' + s, EL * (m, 1, 1)); B('claw' + s, 'fore' + s, WR * (m, 1, 1)); B('pinc' + s, 'claw' + s, (WR + (.06, .42, 0)) * (m, 1, 1))
HIP = {'FL': V3(-.72, 1.02, .42), 'BL': V3(-.70, .98, -.30)}; KNEE = {'FL': V3(-1.72, 1.72, .72), 'BL': V3(-1.80, 1.58, -.72)}; ANK = {'FL': V3(-1.92, .42, .95), 'BL': V3(-2.05, .42, -1.10)}
for k in ('FL', 'BL'): HIP[k[0] + 'R'] = HIP[k] * (-1, 1, 1); KNEE[k[0] + 'R'] = KNEE[k] * (-1, 1, 1); ANK[k[0] + 'R'] = ANK[k] * (-1, 1, 1)
for k in ('FL', 'FR', 'BL', 'BR'): B('thigh' + k, 'body', HIP[k]); B('shin' + k, 'thigh' + k, KNEE[k]); B('foot' + k, 'root', ANK[k])
B('shell', 'body', v(0, 0, -.95)); B('rack', 'shell', v(0, 1.80, -.95)); B('cym', 'rack', v(.72, 2.15, -1.05)); B('lampR', 'shell', v(.76, .55, 1.0)); LOCK = [v(0, .98, 1.12), v(-1.10, .98, -.28), v(1.10, .98, -.28)]
for i in range(3): B('lock%d' % i, 'shell', LOCK[i])

# ---- the crab: a hard shield, a face, and behind it everything she hides
C = Sculpt(res=.036, zone='crust', bone='head')
C.add(ell((0, 1.18, .50), (1.0, .52, .86))).add(ell((0, 1.10, 1.12), (.82, .56, .56)), .16).pair(ell((-.56, 1.0, 1.24), (.32, .30, .34)), .10).pair(ball((-.36, 1.52, 1.20), .19), .10).pair(cone((-.80, 1.32, .62), (-1.22, 1.62, .66), .14, .03), .06).pair(cone((-.84, 1.18, .28), (-1.26, 1.34, .16), .13, .03), .06)
C.add(ell((0, .74, 1.06), (.66, .27, .56)), .05, 'crust', 'jaw').cut(ell((0, .93, 1.62), (.50, .165, .62)), .03, 'maw')
C.add(ell((0, 1.02, -.30), (.74, .60, .52)), .06, 'skin', 'belly0').add(ell((0, .96, -.92), (.80, .68, .58)), .09, 'pants', 'belly1').add(ell((0, 1.02, -1.52), (.58, .54, .42)), .06, 'skin', 'belly2').add(ell((0, 1.20, -1.95), (.40, .38, .30)), .06, 'skin', 'belly2').add(tube([(0, 1.35, -2.10), (0, 1.66, -2.20), (0, 1.84, -2.02), (0, 1.74, -1.86)], [.26, .19, .12, .05], 12), .06, 'skin', 'belly2')
f.sculpt('crab', C, tris=4300, weights=Soft(.16), dens=1.15)
an = np.radians(np.linspace(0, 360, 31)[:-1]); MO = np.stack([np.sin(an) * .53, .93 + np.cos(an) * .185 + .05 * np.cos(2 * an), 1.655 - .30 * np.sin(an) ** 2 - .10 * np.abs(np.cos(an)) * (np.cos(an) < 0)], 1)
f.add('lips', pipe(MO, list(.062 + .030 * np.abs(np.cos(an))), 8, 30, closed=True), 'lips', lambda V: {'head': ss(.80, 1.04, V[:, 1]), 'jaw': 1 - ss(.80, 1.04, V[:, 1])}, line=1., dens=1.4, contact=.4)
g = np.linspace(-.40, .40, 15); f.add('teethA', teeth(np.stack([g, 1.075 - .10 * g ** 2 * 4, 1.56 - .9 * g ** 2], 1), 7, .17, (0, -1, .08), .062, seed=5, jitter=.25, sharp=False, k=5, flat=.7, gap=.03, skip=(2,), shrink=.2), 'tooth', 'head', line=.8, contact=.3); f.add('teethB', teeth(np.stack([g * .9, .775 + .08 * g ** 2 * 4, 1.52 - .9 * g ** 2], 1), 6, .14, (0, 1, .08), .058, seed=8, jitter=.25, sharp=False, k=5, flat=.7, gap=.05, skip=(4,), shrink=.2), 'tooth', 'jaw', line=.8, contact=.3)
f.add('tongue', pipe([(0, .84, 1.05), (0, .87, 1.30), (0, .86, 1.52)], [.085, .10, .075], 9, 6, flat=2.4), 'tongue', 'tongue', line=.8, contact=.3)


def stalk(): return pipe([(-.33, 1.50, 1.16), (-.42, 1.80, 1.30), (-.52, 2.12, 1.42), (-.62, 2.44, 1.46), (-.66, 2.62, 1.46)], [.15, .105, .10, .11, .13], 9, 12, cap='flat')                                                 # noqa: E302,E704


f.add('stalkL', stalk(), 'crust', Chain(['stalkL', 'tipL'], (-.66, 2.70, 1.46), .8), line=.9); f.mirror('stalkL')
f.eye('eyeL', (-.67, 2.80, 1.48), .315, 'tipL', deg=(0, -5, 0), flat=.92, white='#fff6e0', iris='#9a4af0', pupil=.44, irisr=.66, slit=1., lid='#38b6ff', lidopen=62, veins=4, glow=.30, n=18, dens=1.35, lidtilt=0)
for s in 'LR': f.coat('lid' + s, '#38b6ff', shade='#2a3fa8', hi='#d8f6ff', shine=.35, scuff=0, grime=0)
LR = rot((0, -5, 0))


def lash(a): r = .345; d = lambda e, q: V3(np.sin(e) * np.cos(q), np.sin(q), np.cos(e) * np.cos(q)); e = np.radians(a); q0 = np.radians(44); b = d(e, q0) * r * (1, 1, .96); return horn(b, b + V3(np.sin(e) * .19, .17, np.cos(e) * .10), .036, (0, .03, .05), 4, 4, .6)                              # noqa: E302,E704,E731


f.add('lashL', merge(*[lash(a) for a in (-62, -34, -6, 22, 50)]).at((-.67, 2.80, 1.48), R=LR), 'lash', 'lidL', line=.6, contact=0); f.mirror('lashL')
f.add('antL', pipe([(-.16, 1.58, 1.33), (-.22, 1.92, 1.56), (-.40, 2.12, 1.96), (-.70, 2.08, 2.34), (-.92, 1.86, 2.50)], [.040, .032, .026, .020, .012], 5, 12, cap='round'), 'claw', Chain(['antL'], (-.92, 1.86, 2.50), .5), wobble=lambda V: .8 * ss(1.6, 2.5, V[:, 2]), line=.8, dens=.8); f.mirror('antL')
PE = curve([(-.72, .80, 1.36), (-.56, .64, 1.54), (-.30, .52, 1.70), (0, .46, 1.75), (.30, .52, 1.70), (.56, .64, 1.54), (.72, .80, 1.36)], 11); f.add('pearls', same([globe(q, .072 + .022 * np.exp(-((i - 5) / 2.6) ** 2), 8, 5) for i, q in enumerate(PE)]), 'pearl', 'jaw', line=.8, contact=.2)


def frill(z, r0, r1, y): return sheet(lambda a, b: np.stack([np.sin(TAU * a) * (r0[0] + b * .10 + .025 * np.sin(TAU * a * 14) * b), y + np.cos(TAU * a) * (r0[1] + b * .10 + .025 * np.sin(TAU * a * 14) * b), z + r1 * b + 0 * a], -1), 42, 1, .02, close_u=True, zones=('lace', 'lace'))                       # noqa: E302,E704


f.add('frillA', frill(-.52, (.70, .60), .10, .99), 'lace', 'belly1', line=.7, contact=.3); f.add('frillB', frill(-1.30, (.64, .57), -.12, 1.0), 'lace', 'belly1', line=.7, contact=.3)

# ---- legs, and the shoes nobody came back for
for k, z in (('FL', 1), ('BL', -1)):
    H, K, A = HIP[k], KNEE[k], ANK[k]; f.add('thigh' + k, pipe([H, H * .55 + K * .45 + (0, .10, 0), K], [.17, .21, .15], 9, 6, cap='round'), 'crust', 'thigh' + k, line=.9); f.add('knee' + k, globe(K, .175, 9, 6), 'claw', 'thigh' + k, line=.8); f.add('shin' + k, pipe([K, K * .6 + A * .4 + (-.07, .02, 0), A + (0, .06, 0)], [.145, .165, .095], 9, 6, cap='flat'), 'crust', 'shin' + k, line=.9); f.add('spur' + k, horn(K + (0, .06, 0), K + (-.12, .36, 0), .10, (-.05, 0, 0), 6, 3), 'claw', 'thigh' + k, line=.7); f.mirror('thigh' + k, 'knee' + k, 'shin' + k, 'spur' + k)


def shoe(a, r, top=.62, toe=.36, n=9): x, _, z = a; return pipe([(x, top, z - .02), (x, .40, z - .02), (x, .20, z + .02), (x, .15, z + .20), (x, .14, z + toe)], r, n, 7, cap='round')                                            # noqa: E302,E704


def sole(a, w, l, h, zone, z0=.12): return rounded((w, h, l), min(.03, h * .4), at=(a[0], h / 2, a[2] + z0)).zoned(zone)               # noqa: E302,E704


a = ANK['FL']; f.add('boot', merge(shoe(a, [.20, .185, .19, .175, .145], .78).zoned('gum'), ring((a[0], .78, a[2] - .02), .19, .035, 12, 5).zoned('gumsole'), sole(a, .36, .74, .09, 'gumsole')), 'gum', 'footFL', line=.9)
a = ANK['FR']; f.add('sneaker', merge(shoe(a, [.165, .155, .175, .165, .150], .66).zoned('canvas'), sole(a, .37, .78, .12, 'rubber'), globe((a[0], .15, a[2] + .37), (.165, .10, .15), 10, 5).zoned('rubber')), 'canvas', 'footFR', line=.9)
a = ANK['BL']; f.add('flipper', merge(shoe(a, [.16, .15, .17, .16, .15], .52, .26).zoned('fin'), plate([(-.15, -.1), (.15, -.1), (.36, .74), (.20, .80), (.10, .70), (0, .82), (-.10, .70), (-.20, .80), (-.36, .74)], .055, .015, dome=.03).at((a[0], .075, a[2] + .10), (90, 0, 0)).zoned('fin')), 'fin', 'footBL', line=.9)
a = ANK['BR']; f.add('slipper', merge(shoe(a, [.17, .15, .22, .235, .20], .42, .30).zoned('fluff'), sole(a, .40, .72, .07, 'gumsole'), *[horn((a[0] + e * .09, .32, a[2] + .20), (a[0] + e * .20, .72, a[2] + .04), .075, (e * .06, 0, -.05), 6, 4, .5, .4).zoned('fluff') for e in (-1, 1)], *[globe((a[0] + e * .085, .30, a[2] + .44), .040, 6, 4).zoned('lash') for e in (-1, 1)], globe((a[0], .22, a[2] + .52), .05, 6, 4).zoned('tongue')), 'fluff', 'footBR', line=.9)

# ---- arms
w0 = WR * (-1, 1, 1); f.add('armL', pipe([SH * (-1, 1, 1), (-1.24, .84, 1.18), EL * (-1, 1, 1)], [.20, .215, .17], 9, 6, cap='round'), 'crust', 'armL', line=.9); f.add('elbowL', globe(EL * (-1, 1, 1), .20, 9, 6), 'claw', 'armL', line=.8); f.add('foreL', pipe([EL * (-1, 1, 1), (-1.84, 1.02, 1.78), w0 + (0, -.02, 0)], [.175, .215, .19], 9, 6, cap='round'), 'crust', 'foreL', line=.9)
PA = Sculpt(res=.03, zone='crust', bone='clawL'); PA.add(ell(w0 + (0, .24, 0), (.36, .38, .29))).add(ell(w0 + (.20, .46, 0), (.20, .24, .20)), .08).add(cone(w0 + (-.20, .10, 0), w0 + (-.52, .10, .02), .13, .03), .05); f.sculpt('palmL', PA, tris=360, weights='clawL')
f.add('fingerL', horn(w0 + (.24, .48, 0), w0 + (.30, 1.62, .04), .20, (.30, .10, 0), 8, 8, .8), 'claw', 'clawL', line=.9); f.add('nubsL', merge(*[horn(w0 + (.24 + .30 * np.sin(np.pi * q) * .95 - .12 * (1 - q), .48 + 1.12 * q, .02), w0 + (.24 + .30 * np.sin(np.pi * q) * .95 - .28 * (1 - q * .5), .50 + 1.12 * q, .02), .07 * (1.1 - q * .5), (0, 0, 0), 5, 2) for q in (.22, .42, .62)]), 'tooth', 'clawL', line=.7, contact=0); f.mirror('armL', 'elbowL', 'foreL', 'palmL', 'fingerL', 'nubsL')

# left: a car door
D0 = w0 + (-.06, .40, .0); dp = lambda q: [(-a, b) for a, b in q][::-1]                                                              # noqa: E731
f.add('door', rounded((1.12, .86, .17), .05, at=D0 + (-.50, .50, 0)), 'door', 'pincL', line=1., dens=1.1); FR = np.array([(-.02, .92, 0), (-.98, .92, 0), (-.88, 1.42, 0), (-.70, 1.60, 0), (-.30, 1.60, 0), (-.10, 1.36, 0)]); f.add('frame', pipe(FR + D0, .060, 6, 12, closed=True, smooth=False), 'door', 'pincL', line=.9)
f.add('pane', plate([(-.95, .93), (-.05, .93), (-.12, 1.36), (-.31, 1.56), (-.69, 1.56), (-.85, 1.41)], .035, .008).at(D0), 'glass', 'pincL', line=.8); f.add('doorbits', merge(rounded((.24, .07, .07), .018, at=D0 + (-.20, .74, .11)), rounded((.30, .20, .13), .05, at=D0 + (-.98, 1.05, .20)), pipe([D0 + (-.86, .92, .08), D0 + (-.92, 1.0, .18)], .035, 5, 3, cap='flat')), 'chrome', 'pincL', line=.8)

# right: a shopping cart
K0 = WR + (.10, .36, 0); bx = lambda y, a, b, z0, z1: [(-a, y, z0), (b, y, z0), (b, y, z1), (-a, y, z1)]                                 # noqa: E731
rows = [(.10, .34, .52, -.16, .20), (.62, .42, .62, -.24, .28), (1.10, .48, .70, -.30, .34), (1.52, .53, .78, -.36, .40)]
f.add('hoops', merge(*[pipe(V3(*K0) + np.array(bx(y, a, b, z0, z1)), .036 if i in (0, 3) else .024, 5, 4, closed=True, smooth=False) for i, (y, a, b, z0, z1) in enumerate(rows)]), 'steel', 'pincR', line=.8, dens=.8)
bars = []
for side in range(4):
    for q in ((.0, .25, .5, .75) if side in (0, 2) else (.0, .33, .66)): L0, L1 = [np.array(bx(*rows[i])) for i in (0, 3)]; bars.append(wire([K0 + L0[side] * (1 - q) + L0[(side + 1) % 4] * q, K0 + L1[side] * (1 - q) + L1[(side + 1) % 4] * q], .026 if q == 0 else .017, 4, 2))
L0 = np.array(bx(*rows[0])); bars += [wire([K0 + L0[0] * (1 - q) + L0[1] * q, K0 + L0[3] * (1 - q) + L0[2] * q], .018, 4, 2) for q in (.25, .5, .75)]; f.add('bars', merge(*bars), 'steel', 'pincR', line=.7, dens=.7, contact=0)
f.add('push', pipe([K0 + (-.42, -.02, .06), K0 + (.66, -.02, .06)], .062, 7, 3, cap='flat'), 'grip', 'pincR', line=.9); f.add('casters', same([merge(turned([(0, -.035), (.085, -.035), (.10, 0), (.085, .035), (0, .035)], 9).at(K0 + (x, y, -.52), (0, 0, 90)), rounded((.09, .10, .20), .02, at=K0 + (x, y, -.42))) for x, y in ((-.26, .22), (.44, .22), (-.32, 1.30), (.56, 1.30))]), 'gumsole', 'pincR', line=.7)
f.add('ball', globe(K0 + (.02, .60, .02), .25, 12, 8, (20, 0, 30)), 'beach', 'pincR', line=.8)

# ---- the van
W = Sculpt(res=.034, zone='van', bone='shell'); n_ = V3(0, .429, .903)
W.add(box(v(0, .95, -.95), (1.05, .82, 1.95), .24)).keep(plane(n_, n_ @ V3(0, .98 + UP, 1.0)), .05).cut(ball(v(1.42, 1.42, -1.55), .52), .10).cut(ball(v(-.45, 2.22, -2.1), .52), .12).cut(ball(v(1.38, .30, 1.35), .50), .10).cut(ball(v(-1.52, .62, -1.25), .50), .08)
W.cut(box(v(0, 1.375, .815), (.82, .255, .055), .06, (-25.4, 0, 0)), .012, 'glass').pair(box(v(-1.05, 1.34, .22), (.055, .235, .30), .06), .012, 'glass', op=1).pair(box(v(-1.05, 1.34, -.60), (.055, .235, .36), .06), .012, 'glass', op=1).pair(box(v(-1.05, 1.34, -1.80), (.055, .235, .62), .06), .012, 'glass', op=1)
W.cut(box(v(0, .95, -2.95), (.82, .64, .34), .10), .015, 'dark').pair(cyl(v(-1.02, -.02, .36), .47, .42, deg=(0, 0, 90)), .02, 'dark', op=1).pair(cyl(v(-1.02, -.02, -2.02), .47, .42, deg=(0, 0, 90)), .02, 'dark', op=1).cut(box(v(0, .52, 1.02), (.50, .20, .085), .05), .012, 'dark')
for s in (-1, 1): W.groove(box(v(s * 1.05, .92, .24), (.30, .72, .39), .08), .016, .016); W.groove(box(v(s * 1.05, .92, -.62), (.30, .72, .43), .08), .016, .016)
W.welt(plane((0, 1, 0), .98 + UP), .020, .026)
f.sculpt('hull', W, tris=3900, weights='shell', dens=1.)
f.add('slats', merge(*[rounded((1.02, .045, .07), .014, at=v(.0 + .02 * (i % 2), .38 + .095 * i, 1.0), deg=(0, 0, (0, -3, 0, 5)[i])) for i in range(4)]), 'chrome', 'shell', line=.8)
f.add('bumper', pipe([v(-1.16, .20, .62), v(-1.06, .16, 1.06), v(-.5, .13, 1.22), v(.3, .09, 1.24), v(.86, -.04, 1.20), v(1.22, -.26, .98)], [.075, .10, .115, .115, .10, .075], 8, 16, flat=.72), 'chrome', 'shell', line=.9)
f.eye('eye2L', v(-.76, .60, 1.0), .235, 'shell', deg=(-4, 0, 0), flat=.62, white='#ffe58a', iris='#ff9a1f', pupil=.24, irisr=.52, glow=.9, both=False, n=18, dens=1.3); f.add('sock2', merge(ring(v(-.76, .60, 1.02), .245, .045, 16, 5, (90, 0, 0)), ring(v(.76, .60, 1.0), .235, .045, 16, 5, (90, 0, 14))), 'chrome', 'shell', line=.9)
f.add('hole', turned([(0, -.02), (.20, -.02), (.20, .02), (0, .02)], 14).at(v(.76, .60, 1.0), (90, 0, 0)), 'dark', 'shell', line=.6)
LP = V3(*v(.92, .16, 1.42)); f.add('spring', spring(v(.76, .58, 1.0), LP - (.02, -.06, .10), .070, .020, 4, 4, 30), 'steel', Chain(['shell', 'lampR'], tuple(LP), .9), line=.7, contact=0); f.eye('eye2R', LP, .225, 'lampR', deg=(10, 14, 0), flat=.70, white='#e6ecf6', iris='#ff9a1f', pupil=.36, irisr=.46, both=False, n=16, dens=1.3)
f.add('wipers', merge(wire([v(-.40, 1.10, .98), v(-.16, 1.52, .80)], .018, 4, 3), wire([v(.35, 1.10, .98), v(.52, 1.34, 1.12), v(.74, 1.44, 1.30)], .018, 4, 4)), 'gumsole', 'shell', line=.6, contact=0); f.add('mirror', merge(pipe([v(-1.03, 1.10, .60), v(-1.24, 1.16, .72)], .03, 5, 3, cap='flat'), rounded((.20, .30, .10), .04, at=v(-1.34, 1.24, .74))), 'chrome', 'shell', line=.8)
WH = turned([(0, -.13), (.20, -.13), (.23, -.17), (.37, -.17), (.42, -.11), (.42, .11), (.37, .17), (0, .17)], 18, zones=['hub', 'hub', 'tire', 'tire', 'tire', 'tire', 'tire']); f.add('wheelA', WH.at(v(-.94, -.02, .36), (0, 0, -90)), 'tire', 'shell', line=.8); f.add('wheelB', WH.at(v(-.94, -.02, -2.02), (0, 0, -90)), 'tire', 'shell', line=.8); f.add('wheelC', WH.at(v(.94, -.02, -2.02), (0, 0, 90)), 'tire', 'shell', line=.8); f.add('axle', turned([(0, 0), (.16, 0), (.16, .07), (.06, .09), (.06, .22), (0, .22)], 10).at(v(.74, -.02, .36), (0, 0, -90)), 'steel', 'shell', line=.8)

# straps and the three locks
ST = [(-1.09, .02), (-1.09, .5), (-1.09, 1.0), (-1.09, 1.55), (-.86, 1.81), (0, 1.83), (.86, 1.81), (1.09, 1.55), (1.09, 1.0), (1.09, .5), (1.09, .02), (0, .06)]; f.add('strap', pipe([v(x, y, -.28) for x, y in ST], .075, 4, 26, flat=.28, closed=True, up=(0, 0, 1)), 'strap', 'shell', line=.8, contact=.5); f.add('chain', pipe([v(-.62, 1.10, .98), v(-.30, 1.03, 1.06), v(0, 1.0, 1.08), v(.30, 1.03, 1.06), v(.62, 1.10, .98)], .055, 6, 10, cap='round'), 'strap', 'shell', line=.8)


def lock(): return merge(rounded((.50, .44, .24), .06, at=(0, -.26, 0)).zoned('lock'), pipe([(-.15, -.06, 0), (-.15, .14, 0), (-.08, .25, 0), (.08, .25, 0), (.15, .14, 0), (.15, -.06, 0)], .046, 6, 10, cap='flat').zoned('chrome'), turned([(0, 0), (.085, 0), (.095, .02), (0, .028)], 12).at((0, -.24, .115), (90, 0, 0)).zoned('brass'))             # noqa: E302,E704


for i, d in enumerate((0, -90, 90)): f.add('padlock%d' % i, lock().at(deg=(0, d, 0)).at(V3(*LOCK[i]) + ((0, -.02, .10), (-.10, -.02, 0), (.10, -.02, 0))[i]), 'lock', 'lock%d' % i, line=1., dens=1.5, contact=.3)

# the roof: everything she ever found
f.add('rack0', merge(*[wire([v(x, 1.90, .18), v(x, 1.90, -2.62)], .034, 5, 2) for x in (-.80, .80)], *[wire([v(-.80, 1.90, z), v(.80, 1.90, z)], .028, 5, 2) for z in (.18, -.75, -1.7, -2.62)], *[wire([v(x, 1.70, z), v(x, 1.90, z)], .028, 5, 2) for x in (-.80, .80) for z in (.12, -1.2, -2.5)]), 'steel', 'shell', line=.7, dens=.7)
drum = lambda R, h, n: turned([(0, -h), (R * .94, -h), (R * 1.03, -h), (R * 1.03, -h + .07), (R, -h + .07), (R, h - .07), (R * 1.03, h - .07), (R * 1.03, h), (R * .94, h), (0, h)], n, zones=['skinhead', 'hoop', 'hoop', 'hoop', 'drum', 'hoop', 'hoop', 'hoop', 'skinhead'])                         # noqa: E731
f.add('bass', drum(.66, .27, 24).at(v(-.05, 2.58, -.30), (90 - 8, 0, 0)), 'drum', 'rack', line=.9, dens=1.1); f.add('tomA', drum(.36, .20, 16).at(v(-.50, 2.16, -1.18), (8, 0, -14)), 'drum2', 'rack', line=.9); f.add('tomB', drum(.30, .17, 16).at(v(.34, 2.14, -.98), (-12, 0, 16)), 'drum2', 'rack', line=.9)
f.add('case', rounded((1.20, .42, .66), .06, at=v(-.10, 2.14, -1.88), deg=(0, 8, 3)), 'case', 'rack', line=.9); f.add('carpet', turned([(0, -.95), (.20, -.95), (.23, -.92), (.23, .92), (.20, .95), (0, .95)], 12, zones=['roll', 'roll', 'carpet', 'roll', 'roll']).at(v(.05, 2.56, -2.0), (0, 14, 90)), 'carpet', 'rack', line=.9); f.add('cone', merge(turned([(0, .60), (.05, .60), (.20, .04), (0, .04)], 12), rounded((.52, .05, .52), .015, at=(0, .02, 0))).at(v(-.42, 2.38, -1.24), (6, 0, -12)), 'cone', 'rack', line=.8)
f.add('stand', wire([v(.70, 1.86, -1.05), v(.72, 2.60, -1.05), v(.72, 3.14, -1.05)], .026, 5, 3), 'steel', 'rack', line=.7); f.add('cymbal', turned([(0, .07), (.07, .06), (.11, .01), (.50, -.05), (.50, -.065), (0, -.02)], 20).at(v(.72, 3.10, -1.05), (10, 0, 12)), 'brass', 'cym', line=.9)
f.add('stuff', merge(drum(.40, .22, 16).at(v(-.30, .98, -2.92), (78, 0, 10)), globe(v(.36, .66, -2.80), (.40, .30, .30), 10, 6).zoned('beach'), rounded((.16, 1.0, .05), .02, at=v(.52, 1.16, -3.0), deg=(-24, 0, -22)).zoned('case')), 'drum', 'shell', line=.8); f.add('rears', merge(rounded((.80, 1.22, .07), .03, at=(0, 0, 0)).at(v(-1.16, .94, -3.20), (0, 62, 0)), rounded((.80, 1.22, .07), .03).at(v(1.14, .92, -3.18), (0, -52, 4))), 'van', 'shell', line=.9)

# ---- colors
c = f.coat
c('crust', '#ff7a1f', shade='#a01f3a', hi='#ffe08a', rim='#ffb060', shine=.22, scuff=.25, grime=.25); c('claw', '#ffe2a0', shade='#c0683a', hi='#fffaf0', shine=.35, scuff=.2, grime=.15); c('skin', '#ff6aa8', shade='#b81e6a', hi='#ffd6e6', rim='#ff9ac8', shine=.30, scuff=0, grime=0, glow=.12); c('pants', '#fff2d8', shade='#a886c8', scuff=0, grime=0); c('lace', '#ffffff', shade='#b09ad8', scuff=0, grime=0); c('maw', '#7a1440', shade='#38082c', light=.1, scuff=0, grime=0, dots=.3); c('lips', '#e0123e', shade='#6a0a30', hi='#ffb0c0', shine=.6, scuff=0, grime=0); c('tooth', '#fff3d0', shade='#c09a5a', shine=.3, scuff=0, grime=0, ao=.4); c('tongue', '#ff5a9a', shade='#a81e5e', shine=.35, scuff=0, grime=0, ao=.4); c('lash', '#1c1030', shade='#0c0618', scuff=0, grime=0); c('pearl', '#fff6ee', shade='#a090d0', hi='#ffffff', shine=.8, scuff=0, grime=0)
c('gum', '#3aa84a', shade='#14504a', shine=.4, scuff=.2, grime=.5); c('gumsole', '#4a3a5a', shade='#241a34', scuff=.3, grime=.3); c('canvas', '#e8303a', shade='#7a1440', scuff=.4, grime=.5); c('rubber', '#fff0d8', shade='#a890b8', scuff=.3, grime=.4); c('fin', '#ffd42a', shade='#c0601c', shine=.3, scuff=.3, grime=.3); c('fluff', '#ff9ac8', shade='#a83a8a', scuff=0, grime=.3)
c('door', '#8a4ae0', shade='#38187a', hi='#e0c4ff', shine=.35, scuff=.7, grime=.4); c('chrome', '#dce6f2', shade='#5a6a98', shine=.8, scuff=.3, grime=.2); c('steel', '#c8d2e4', shade='#58608c', shine=.5, scuff=.2, grime=.2); c('grip', '#ff4a2a', shade='#8a1a2a', shine=.3, scuff=.3, grime=0); c('beach', '#fff2d8', shade='#a886c8', shine=.3, scuff=0, grime=0); c('glass', '#3a2a6a', shade='#1c1440', hi='#a0b8ff', shine=.7, scuff=0, grime=.2)
c('van', '#25b7a6', shade='#0f4a68', hi='#c0fff0', rim='#60e0d0', shine=.22, scuff=1., grime=.8); c('dark', '#3a1a4a', shade='#1c0c28', light=0, scuff=0, grime=.2); c('tire', '#46405e', shade='#221c38', light=.3, scuff=0, grime=.5); c('hub', '#ffe8b8', shade='#a8703a', shine=.5, scuff=.6, grime=.3); c('strap', '#ffcb2a', shade='#b0561c', scuff=.4, grime=.2); c('lock', '#ff3f8e', shade='#a3125a', hi='#ffd0e4', shine=.5, glow=.45, scuff=.1, grime=0); c('brass', '#ffc93a', shade='#94561a', shine=.7, scuff=.2, grime=0)
c('drum', '#e8303a', shade='#6a1240', shine=.4, scuff=.3, grime=0); c('drum2', '#ffcb2a', shade='#b0561c', shine=.4, scuff=.3, grime=0); c('hoop', '#dce6f2', shade='#5a6a98', shine=.7, scuff=.2, grime=0); c('skinhead', '#fff4dc', shade='#b09a8a', scuff=.2, grime=.2); c('case', '#a8501f', shade='#4a1a30', scuff=.6, grime=.3); c('carpet', '#7a3fc0', shade='#30144e', scuff=0, grime=.3); c('roll', '#ffb0c8', shade='#8a3a7a', scuff=0, grime=0); c('cone', '#ff6a1f', shade='#9a2a2a', scuff=.3, grime=0)


@f.under
def prints(t):
    x, y, z = t.P.T; vy = y - UP; m = t.at('van')
    t.fill(m * t.edge(1.60 - vy), '#fff0cc')                                                                                          # a cream roof
    wv = .10 * np.sin(z * 1.9 + .6)
    for i, col in enumerate(('#ffcb2a', '#ff7a2a', '#e0305a')): t.fill(m * t.edge(np.abs(vy - (.80 - .125 * i + wv * (1 + .3 * i))) - .058) * (np.abs(x) > .80), col)
    r = noise(t.P * (1, 1, 1), 3.2, 3, 7); r2 = noise(t.P, 16., 2, 9); rust = r + .16 * (r2 - .5) - .32 * np.clip(1 - vy / .5, 0, 1); t.fill(m * t.edge((rust - .30) * .4), '#c8541c'); t.fill(m * t.edge((rust - .25) * .4), '#7a2a24')
    s = t.at('crust'); q = np.minimum.reduce([np.linalg.norm(t.P * (1, 1, 1) - (sx * a, b, c_), axis=1) - r_ for a, b, c_, r_ in ((.32, 1.70, .72, .10), (.62, 1.58, .86, .075), (.16, 1.72, .42, .085), (.72, 1.42, 1.18, .07), (.55, 1.60, .38, .09), (.78, 1.30, 1.42, .05), (.88, 1.34, .82, .06)) for sx in (-1, 1)]); t.fill(s * t.edge(q), '#a02a9a'); t.fill(s * t.edge(q + .035), '#ff9a3a')
    for k in HIP:                                                                                                                 # bands on the legs
        for a, b in ((HIP[k], KNEE[k]), (KNEE[k], ANK[k])): d = (b - a); ln = np.linalg.norm(d); w = (t.P - a) @ d / ln; e = np.linalg.norm(t.P - a - np.outer(w / ln, d), axis=1); t.fill(s * (e < .32) * (w > 0) * (w < ln) * t.edge(np.abs(np.mod(w / .30, 1) - .5) * .30 - .040) * t.at('thigh' + k[:1] + 'L', 'shin' + k[:1] + 'L'), '#a02a9a')
    b = t.at('pants'); a1 = np.arctan2(x, y - 1.0); uu, ww = a1 * .72, z; ro = np.floor(ww / .20); uu = uu + (ro % 2) * .13; cu, cw = np.mod(uu / .26, 1) - .5, np.mod(ww / .20, 1) - .5; t.fill(b * t.edge(np.hypot(cu * .26, cw * .20) - .058), '#ff3f8e')
    k = t.at('skin'); t.dots(k * ss(.75, .45, y), .5, '#ff9ac8')
    h = t.at('beach'); g = np.arctan2(x - K0[0] - .02, z - .02 - K0[2]); t.fill(h * (np.mod(g / TAU * 6, 2) < 1), '#ff4a6a')
    cp = t.at('carpet'); t.fill(cp * t.edge(np.abs(np.mod((x * .97) / .30, 1) - .5) * .30 - .05), '#ffcb2a'); cs = t.at('case'); t.fill(cs * t.edge(np.abs(np.mod(x / .42 + .5, 1) - .5) * .42 - .045), '#5a1a30'); cn = t.at('cone'); t.fill(cn * t.edge(np.abs(vy - 2.70) - .07), '#fff4dc')
    ft = t.at('canvas'); t.fill(ft * t.edge(.40 - y), '#ffffff' if False else '#e8303a')


def shine_(cv):                                                                                                                   # reflections on a pane
    for a, w in ((-22, 13), (2, 6)): cv.shape([(a - w, -60), (a + w, -60), (a + w + 34, 60), (a - w + 34, 60)], '#7a8ae8', 0)


@f.over
def ink(t):
    x, y, z = t.P.T
    N = V3(0, .429, .903)
    for a, w in ((-.52, .16), (-.22, .06), (.50, .10)): t.fill(t.at('van') * 0 + t.at('glass') * (np.abs(x - a - (y - UP - 1.37) * .55) < w * .5) * (z > .5) * (y > UP + .9), '#6a7ae0')
    for z0, w in ((.12, .12), (-.70, .14), (-1.62, .14), (-2.05, .05)): t.fill(t.at('glass') * (np.abs(z - z0 - (y - UP - 1.34) * .5) < w * .5) * (np.abs(x) > .9) * (y > UP), '#6a7ae0')
    c0 = V3(*v(.30, 1.42, .82))                                                                                                     # the windshield has met a stone
    for i, g_ in enumerate(np.arange(11) / 11 * TAU):
        L_ = (.40, .22, .34, .18, .45, .26, .30, .20, .38, .24, .32)[i]; e1, e2 = V3(1, 0, 0), np.cross(N, V3(1, 0, 0)); P = [c0 + (e1 * np.cos(g_ + .12 * (j % 2)) + e2 * np.sin(g_ + .12 * (j % 2))) * L_ * j / 3 for j in range(4)]; t.stroke(P, .009, '#f0f4ff', on='glass', smooth=False, depth=.12)
    for r in (.09, .19): t.stroke([c0 + (e1 * np.cos(g_) + e2 * np.sin(g_)) * r * (1 + .15 * (i % 2)) for i, g_ in enumerate(np.linspace(0, TAU, 14))], .007, '#f0f4ff', on='glass', smooth=False, depth=.12)
    for P in ([(-.62, 1.52), (-.50, 1.34), (-.66, 1.22), (-.46, 1.02)], [(-.50, 1.34), (-.28, 1.28), (-.20, 1.10)]): t.stroke([D0 + (a, b, .02) for a, b in P], .010, '#f0f4ff', on='pane', smooth=False, depth=.05)
    def kiss(cv):                                                                                                                 # she has kissed it good night
        c_ = '#e0123e'; cv.shape([(-44, 2), (-26, 20), (-10, 27), (0, 20), (10, 27), (26, 20), (44, 2), (24, 7), (8, 9), (0, 6), (-8, 9), (-24, 7)], c_, 0); cv.shape([(-42, -2), (-22, -5), (0, -7), (22, -5), (42, -2), (26, -22), (0, -31), (-26, -22)], c_, 0)
        for a in (-30, -20, -11, -3, 5, 13, 22, 31): cv.brush([(a, 24 - abs(a) * .3), (a * .94, 10)], 1.8, '#fff4dc'); cv.brush([(a * .95, -8), (a * .85, -26 + abs(a) * .3)], 1.8, '#fff4dc')
    dn = rot((-8, 0, 0)) @ V3(0, 0, 1); t.decal(V3(*v(-.05, 2.58, -.30)) + dn * .27, dn, .92, lambda cv: kiss(cv), on='skinhead', depth=.12)

    # face
    for s_ in (-1, 1):
        for a, b, r in ((.60, 1.10, .125),): d = np.hypot(np.hypot(x - s_ * a, y - b), 0); t.dots(t.at('crust') * (z > 1.1) * t.edge(d - r * 1.5), .55, '#ff3f6a')
        t.fill(t.at('crust') * (z > 1.3) * t.edge(np.hypot((x - s_ * .10) / .055, (y - 1.29 - s_ * (x - s_ * .1) * .5) / .032) * .03 - .03), INK)
    t.fill(t.at('crust') * (z > 1.2) * t.edge(np.hypot(x - .40, y - 1.24) - .034), '#3a0a2a')                                          # the beauty spot
    # keyholes, rivets, scratches
    for i, (n0, ax) in enumerate((((0, 0, 1), 0), ((-1, 0, 0), 2), ((1, 0, 0), 2))):
        p0 = V3(*LOCK[i]); w_ = (x - p0[0]) if ax == 0 else (z - p0[2]); h_ = y - p0[1] + .26; k_ = t.at('brass') * (np.linalg.norm(t.P - p0, axis=1) < .6); t.fill(k_ * t.edge(np.minimum(np.hypot(w_, h_ - .015) - .032, np.maximum(np.abs(w_) - .015, np.abs(h_ + .03) - .040))), INK)
    for s_ in (-1, 1):
        t.stroke([v(s_ * 1.06, .30, -.90), v(s_ * 1.06, .42, -1.20), v(s_ * 1.06, .36, -1.50), v(s_ * 1.06, .50, -1.76)], .013, INK, on='van', depth=.25); t.stroke([v(s_ * 1.06, .27, -.90), v(s_ * 1.06, .39, -1.20), v(s_ * 1.06, .33, -1.50)], .008, '#e8fff8', on='van', depth=.25)
    t.stroke([D0 + (-.95, .30, .1), D0 + (-.70, .42, .1), D0 + (-.52, .30, .1), D0 + (-.24, .40, .1)], .014, INK, on='door', depth=.15); t.fill(t.at('door') * t.edge(np.abs(y - D0[1] - .56) - .050) * (y < D0[1] + .9), '#ffe2a8')
    for i in range(4): t.stroke([(ANK['FR'][0] - .10, .60 - .07 * i, 1.12 - .0 * i + .02 * i), (ANK['FR'][0] + .10, .57 - .07 * i, 1.12 + .02 * i)], .016, '#fff4dc', on='canvas', depth=.12)
    k0 = np.array(MO); t.fill(t.at('skin') * t.line(np.abs(z + 1.76) , .010), '#a81e6a')


# ---- moves
FEET = ('FL', 'FR', 'BL', 'BR'); M = {'L': V3(-1, 1, 1), 'R': V3(1, 1, 1)}; LA, LF = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
SW = [(['cym'], 2.2, .10, 1.2), (['lampR'], 1.7, .10, 1.4), (['rack'], 2.8, .3, .35), (['antL', 'antR'], 2.2, .16, .9), (['tongue'], 2.4, .2, .6)]; SOFT = [(['belly1', 'belly2'], 2.2, .16, .8), (['antL', 'antR'], 2.6, .16, .9), (['tongue'], 2.4, .2, .6)]
GUARD = (V3(2.05, 1.42, 1.80), V3(10, 4, -8))


def arm(p, s, W_, D_, pole=(1., -.55, .10)):                                                                                        # wrist to a place of the world (given for the right side), claw at a fixed attitude; the elbow finds its own way, the arm stretches if it must
    m = M[s]; S = p.where('arm' + s); W_ = np.asarray(W_, float) * m; v_ = W_ - S; d = np.linalg.norm(v_); h = v_ / d; pl = np.asarray(pole, float) * m; pl = pl - h * (pl @ h); pl /= np.linalg.norm(pl)
    if d < (LA + LF) * .995: a = (LA * LA - LF * LF + d * d) / (2 * d); E = S + h * a + pl * np.sqrt(max(LA * LA - a * a, 0))
    else: E = S + v_ * LA / (LA + LF)
    lay(p, ['arm' + s, 'fore' + s], np.array([S, E, W_]), WR * m); p.face('claw' + s, x=D_[0], y=D_[1] * m[0], z=D_[2] * m[0]); return p


def mix(a, b, k): return tuple(np.asarray(q) * (1 - k) + np.asarray(r) * k for q, r in zip(a, b))                                     # noqa: E302,E704


def guard(p, k=1., bob=0.):
    for s in 'LR': W_, D_ = GUARD; arm(p, s, W_ + (0, .05 * bob * (1 if s == 'L' else -1), 0) + p.where('body') - (0, 1., 0), D_)
    return p


def legs(p, tuck=0.):                                                                                                             # knees up and out, shins to the shoes
    for k in FEET:
        m = -1 if k[1] == 'L' else 1; p.ik('thigh' + k, 'shin' + k, tuple(ANK[k]), p.where('foot' + k), pole=(m * (.75 - 1.6 * tuck), 1. - .85 * tuck, .12 if k[0] == 'F' else -.25), flat=False)
    return p


def dress(p, k=1.): p.size('belly0', 1 - .62 * k); p.move('belly0', y=.42 * k, z=.10 * k); return p                                  # noqa: E302,E704 what is under the van stays under the van


def bare(p): p.size('shell', .001); p.move('shell', y=.2 - 0 * UP); return p                                                        # noqa: E302,E704


def eyes(p, x=0., y=0., wide=0., sq=0.):
    for s in 'LR': p.rot('eye' + s, y, x); p.rot('lid' + s, -30 * wide + 40 * sq)
    return p


def stalks(p, fwd=0., out=0., side=0.):
    for s, m in (('L', -1), ('R', 1)): p.rot('stalk' + s, fwd * .55, 0, -m * out + side); p.rot('tip' + s, fwd * .45, 0, -m * out * .5 + side * .6)
    return p


def blink(p, u, a, w=.05):
    for s, o in (('L', 0), ('R', .012)): p.rot('lid' + s, 62 * bump(u, a + o, a + o + w))


def idle(p, t, u):                                                                                                                # breathes, counts her things, trusts nobody
    b = wave(u, 1); dress(p); p.move('body', y=.05 * b, x=.05 * wave(u, 1, .25)); p.rot('body', .8 * wave(u, 2, .1), 0, 1.6 * wave(u, 1, .25)); p.rot('shell', 1.2 * wave(u, 1, .3), 0, 1.6 * wave(u, 1, .1)); p.rot('head', 2 * wave(u, 1, .4), 5 * wave(u, 1, .1), 0); p.rot('jaw', 4 + 4 * wave(u, 2, .2)); stalks(p, 5 * wave(u, 1, .2), 4 * wave(u, 1), 5 * wave(u, 1, .35)); eyes(p, 20 * wave(u, 1, .1), 6 * wave(u, 2)); p.rot('eyeR', 0, -12 * wave(u, 1, .3)); p.rot('eye2L', 6 * wave(u, 2), 18 * wave(u, 1, .1)); blink(p, u, .42); blink(p, u, .86); guard(p, 1, wave(u, 1, .1)); p.rot('pincL', 0, 0, -8 - 8 * wave(u, 2)); p.rot('pincR', 0, 0, 6 + 6 * wave(u, 2, .3)); legs(p)


f.clip('idle', 3.2, loop=True, fn=idle, follow=SW)
PH = {'FL': 0., 'BR': .08, 'FR': .5, 'BL': .58}


def steps(p, u, L_, lift, duty=.6, sl=1.):
    for k, h in PH.items(): z, y, on = stride(u, L_, lift, duty, h); p.move('foot' + k, z=z * sl, y=y); p.rot('foot' + k, 0 if on else 20 * np.sin(np.pi * np.clip(y / lift, 0, 1)))


def move(p, t, u):                                                                                                                # a house that goes for a walk
    dress(p); steps(p, u, 2.2, .42); s = wave(u, 1, .05); b = abs(wave(u, 1, .05)); p.move('body', y=.09 * b - .02, x=-.10 * s); p.rot('body', 2 * wave(u, 2, .1), 3 * s, 5 * s); p.rot('shell', 2.4 * wave(u, 2, .25), 0, 3.5 * wave(u, 1, .92)); p.rot('head', -3, -4 * s, -3 * s); p.rot('jaw', 5 + 5 * wave(u, 2)); stalks(p, 8 * wave(u, 2, .3), 0, -8 * wave(u, 1, .95)); eyes(p, 0, 3); guard(p, 1, 1.6 * wave(u, 1, .2)); p.rot('pincL', 0, 0, -10); legs(p)


f.clip('move', 1., loop=True, fn=move, events=[(0., 'step'), (.5, 'step')], follow=SW)


def slam(p, s, k, d, b=0., t=0., soft=False):                                                                                      # k = drawn up high, d = down on the floor
    m = 1 if s == 'R' else -1; o = 'L' if s == 'R' else 'R'; (bare if soft else dress)(p); j = 1.25 if soft else 1.; p.rot('body', (-13 * k + 9 * d) * j, 0, (-9 * k + 5 * d) * m); p.move('body', y=.16 * k - .16 * d, z=-.16 * k + .30 * d, x=-.10 * m * k)
    p.rot('shell', -5 * k + 4 * d); p.rot('head', -8 * k + 2 * d, 10 * m * k, 0); p.rot('jaw', 24 * k + 8 * d); stalks(p, -14 * k + 16 * d, 6 * k, 10 * m * k); eyes(p, 14 * m * k, -20 * k + 8 * d, max(k, 0), .3 * d)
    at = np.array([GUARD[0] + p.where('body') - (0, 1., 0), V3(1.55, 3.30, .90), V3(.62, .62, 3.55)]); an_ = np.array([GUARD[1], V3(-34, 0, 10), V3(96, 0, 6)]); g_ = 1 - max(k, 0) - d; w_ = np.array([g_, max(k, 0), d]); W_ = w_ @ at; D_ = w_ @ an_ + (3 * b * np.sin(t * 50), 0, 3 * b * np.sin(t * 43))
    arm(p, s, W_, D_, (1., .2 + .6 * k, .1)); G = GUARD[0] + p.where('body') - (0, 1., 0); arm(p, o, G + (.15 * k, -.10 * k, -.25 * k), GUARD[1] + (20 * d, 0, -14 * k)); p.rot('pinc' + s, 0, 0, m * -14 * k); return p


def soft_pose(p, u=0., k=1.):                                                                                                     # the tail curls up behind her, the pants are the highest thing in the room
    p.rot('belly0', 10 * k); p.rot('belly1', 26 * k + 3 * wave(u, 1), 0, 3 * wave(u, 1, .2)); p.rot('belly2', 30 * k + 5 * wave(u, 1, .1)); return p


def slams(s, soft):
    q = ('soft_' if soft else '') + 'slam' + s; T1, T2 = (.55, .70) if soft else (.80, .95)

    def tell(p, t, u):
        a = t / T1; k = key(a, (0, 0), (.16, -.08, 'out'), (.60, 1, 'back'), (1, 1)); b = ramp(a, .62, .72) * (1 - ramp(a, .86, 1.)); slam(p, s, k, 0, b, t, soft)
        if soft: soft_pose(p, 0)
        legs(p)

    def do(p, t, u):
        a = t / T2; k = key(a, (0, 1), (.06, 1.05), (.17, 0, 'in')); d = key(a, (.06, 0), (.17, 1, 'in'), (.55, 1), (.92, 0)); slam(p, s, k, d, 0, t, soft); p.squash('body', 1 - .07 * bump(a, .16, .40)); p.move('body', x=.03 * np.sin(t * 60) * bump(a, .17, .40) + .04 * np.sin(t * 34) * bump(a, .50, .72))
        if soft: soft_pose(p, 0)
        legs(p)
    f.clip('tell_' + q, T1, fn=tell, follow=SOFT if soft else SW); f.clip('do_' + q, T2, fn=do, events=dict(strike=round(.17 * T2, 3)), follow=SOFT if soft else SW)


slams('L', False); slams('R', False); slams('L', True); slams('R', True)


def tell_sweep(p, t, u):                                                                                                          # winds up with the cart far behind her
    k = key(t, (0, 0), (.12, -.08, 'out'), (.46, 1, 'back'), (.75, 1)); b = ramp(t, .48, .56) * (1 - ramp(t, .64, .75)); swing(p, k, 0, b, t); legs(p)


def swing(p, k, a, b=0., t=0.):                                                                                                   # k = wound up; a 0..1 = how far round
    dress(p); y = 32 * k * (1 - a) - 40 * k * a; p.rot('body', 3 * k, y, (5 - 10 * a) * k); p.move('body', y=-.10 * k); p.rot('head', 2 * k, -y * .7); p.rot('jaw', 16 * k); eyes(p, -6 * k, 4 * k, .6 * k); stalks(p, 0, 0, (-10 + 26 * a) * k); g_ = np.radians(118 - 236 * a); R_ = 2.35 + 1.15 * np.sin(np.pi * np.clip(a, 0, 1)); W_, D_ = mix((GUARD[0] + p.where('body') - (0, 1., 0), GUARD[1]), (V3(np.sin(g_) * R_, 1.95, np.cos(g_) * R_ + .3), (90, 0, 0)), k)
    arm(p, 'R', W_, D_, (0, .7, -.4)); Q = rot((90, np.degrees(g_), 0)); G_ = rot(tuple(GUARD[1])); q = _slerp(G_, _yaw(g_) @ rot((90, 0, 0)), np.clip(k, 0, 1)); p.face('clawR', M=q @ rot((0, 0, 0))); p.rot('clawR', 0, 0, 0); arm(p, 'L', GUARD[0] + p.where('body') - (0, 1., 0) + (0, .15 * k, -.35 * k), GUARD[1] + (0, 0, -10 * k)); return p


def _yaw(a): c_, s_ = np.cos(a), np.sin(a); return np.array([[c_, 0, s_], [0, 1, 0], [-s_, 0, c_]])                                 # noqa: E302,E704


def _slerp(A, B_, k):                                                                                                             # turns A into B by share k
    R = B_ @ A.T; an_ = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if an_ < 1e-5: return B_ if k > .5 else A
    ax = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(an_)); X = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return (np.eye(3) + np.sin(an_ * k) * X + (1 - np.cos(an_ * k)) * X @ X) @ A


f.clip('tell_sweep', .75, fn=tell_sweep, follow=SW)
f.clip('do_sweep', .95, fn=lambda p, t, u: legs(swing(p, key(t, (0, 1), (.42, 1), (.95, 0)), key(t, (0, 0), (.06, -.04), (.36, 1, 'inout' if False else 'ease')))), events=dict(strike=.20), follow=SW)


def cough(p, k, o=0., b=0., t=0., soft=False):                                                                                     # rears up, cheeks full, claws wide
    (bare if soft else dress)(p); p.rot('body', -17 * k + 10 * o, 0, 1.5 * b * np.sin(t * 44)); p.move('body', y=.26 * k - .12 * o, z=-.25 * k + .38 * o); p.rot('shell', -5 * k + 5 * o); p.size('head', 1 + .10 * k, 1 + .05 * k, 1 + .04 * k); p.rot('head', -8 * k + 6 * o); p.rot('jaw', 18 * k + 34 * o); p.move('tongue', z=.20 * o); stalks(p, -16 * k + 22 * o, 14 * k, 0); eyes(p, 0, 12 * k, 1.2 * k + .6 * o)
    for s in 'LR': G = GUARD[0] + p.where('body') - (0, 1., 0); arm(p, s, G + (.75 * k + .30 * o, .55 * k - .25 * o, -.50 * k - .25 * o), GUARD[1] + (-8 * k, 0, -48 * k - 30 * o)); p.rot('pinc' + s, 0, 0, (-22 if s == 'R' else 22) * k)
    return p


def throws(soft):
    q = ('soft_' if soft else '') + 'throw'; T1 = .60 if soft else .80

    def tell(p, t, u):
        a = t / T1; k = key(a, (0, 0), (.14, -.10, 'out'), (.55, 1, 'back'), (1, 1)); cough(p, k, 0, ramp(a, .55, .66) * (1 - ramp(a, .85, 1)), t, soft)
        if soft: soft_pose(p)
        legs(p)

    def do(p, t, u):
        k = key(t, (0, 1), (.13, 0, 'in')); o = key(t, (.03, 0), (.14, 1, 'out'), (.30, .85), (.70, 0)); cough(p, k, o, 0, t, soft)
        if soft: soft_pose(p)
        legs(p)
    f.clip('tell_' + q, T1, fn=tell, follow=SOFT if soft else SW); f.clip('do_' + q, .75, fn=do, events=dict(fire=.13), follow=SOFT if soft else SW)


throws(False); throws(True)


def house(p, k, yaw=0., wob=0., G0=GUARD[0], G1=GUARD[1]):                                                                                                  # all of her inside, the van stands on its wheels
    dress(p); p.rot('body', 2.5 * wob, yaw, 2.5 * wob); h = 1 - k; p.move('shell', y=-.86 * k, z=.95 * k); p.rot('shell', TILT * k); p.size('head', 1 - .22 * k); p.move('head', y=.10 * k, z=-.40 * k); p.rot('jaw', -4 * k); stalks(p, 55 * k, -14 * k)
    for s in 'LR': p.size('stalk' + s, 1 - .45 * k); p.rot('lid' + s, 40 * k)
    A_ = rot((0, yaw, 0)); o = p.where('body')
    for s in 'LR':
        W_, D_ = mix((G0, G1), (V3(1.36, 1.02, .30), V3(0, 0, -2)), k); m = M[s]; L_ = A_ @ (W_ * m - (0, 1., 0)) + o; arm(p, s, L_ * m, D_, A_ @ V3(1 - 2.2 * k, -.55 + .75 * k, .10 - .5 * k) if yaw == 0 else (A_ @ (V3(-1.2, .2, -.4) * m)) * m); p.face('claw' + s, M=A_ @ rot((D_[0], D_[1] * m[0], D_[2] * m[0])))
    for q in FEET:
        a = ANK[q] * (.38, 1, .42) + (0, .30, .20); g_ = ANK[q] * h + (A_ @ (a - (0, 1, 0)) + (0, 1, 0)) * k; p.move('foot' + q, *(g_ - ANK[q])); p.size('foot' + q, 1 - .55 * k); p.rot('foot' + q, 0, yaw * k)
    legs(p, np.clip(k, 0, 1)); p.rot('eye2L', 0, 24 * wob); return p


def tell_vanspin(p, t, u): k = key(t, (0, 0), (.10, -.06, 'out'), (.42, 1, 'in'), (.95, 1)); w = key(t, (.40, 0), (.80, -58, 'out'), (.95, -58)); b = ramp(t, .5, .6) * (1 - ramp(t, .85, .95)); house(p, max(k, 0), w, .6 * b * np.sin(t * 55)); p.squash('shell', 1 - .08 * bump(t, .41, .60))                # noqa: E302,E704


f.clip('tell_vanspin', .95, fn=tell_vanspin, events=dict(land=.42), follow=[(['cym'], 2.2, .10, 1.2), (['rack'], 2.8, .3, .35)])
SPIN = .5                                                                                                                         # seconds for one turn


def do_vanspin(p, t, u): T_ = .75; a0, a1, v1 = -58., 720., 360. / SPIN; x = t / T_; house(p, 1, a0 + (a1 - a0 - v1 * T_) * (3 * x * x - 2 * x ** 3) + v1 * T_ * x * x * x * (2 - x) * 1. if x < 1 else a1, .5 * np.sin(TAU * x))                                                                                        # noqa: E302,E704


f.clip('do_vanspin', .75, fn=do_vanspin, events=dict(land=.04), follow=[])
f.clip('vanspin', SPIN * 2, loop=True, fn=lambda p, t, u: house(p, 1, 720 * u, .8 * wave(u, 1)), events=[(0., 'step'), (SPIN, 'step')], follow=[])


def crouch(p, k, g_=0., t=0.):
    dress(p); p.move('body', y=-.48 * k); p.rot('body', 0, 0, 1.2 * np.sin(t * 52) * k); p.rot('head', 0, 16 * g_, 0); eyes(p, 26 * g_, 0, .9 * k); stalks(p, 0, -8 * k, -12 * g_); p.rot('jaw', -6 * k)
    for s in 'LR': arm(p, s, GUARD[0] + (-.35 * k, .10 * k, -.30 * k), GUARD[1] + (0, 0, 16 * k))


def tell_bury(p, t, u):                                                                                                           # looks left, looks right, is not at home
    crouch(p, key(t, (0, 0), (.20, 1, 'back'), (.80, 1)), key(t, (.16, 0), (.30, -1, 'out'), (.44, -1), (.58, 1, 'ease'), (.72, 1), (.80, 0)), t * (t < .74)); legs(p)


f.clip('tell_bury', .80, fn=tell_bury, follow=SW)


def do_bury(p, t, u):                                                                                                             # slam, silence, somebody knocks from inside, up again
    k = key(t, (0, 0), (.20, 1, 'in'), (1.55, 1), (1.95, 0, 'back')); n = sum(bump(t, a, a + .16) for a in (.60, .82, 1.04)); d = 1 - min(k, 1) if t < .2 else 0.
    if d > 0: crouch(p, d); p.size('belly0', 1 / .38); p.move('belly0', y=-.42, z=-.10)
    house(p, max(k, 0), 0, 0, GUARD[0] + (-.35 * d, .10 * d, -.30 * d), GUARD[1] + (0, 0, 16 * d)); p.squash('shell', 1 - .13 * bump(t, .19, .42) + .05 * n); p.rot('shell', 0, 0, 2.4 * np.sin(t * 40) * n); p.rot('eye2L', 0, 26 * bump(t, .9, 1.2) - 26 * bump(t, 1.2, 1.5))


f.clip('do_bury', 2.0, fn=do_bury, events=dict(land=.20), follow=[(['cym'], 2.2, .10, 1.2), (['rack'], 2.8, .3, .35), (['lampR'], 1.7, .1, 1.4)])


def spawn(p, t, u):                                                                                                               # a wreck. One headlight turns to look at you. The wreck stands up
    k = key(t, (0, 1), (1.05, 1), (1.65, 0, 'back')); house(p, np.clip(k, 0, 1.), 0, 0); a = key(t, (.45, 0), (.62, 1, 'back'), (1.0, 1), (1.2, 0)); p.rot('eye2L', -14 * a, 30 * bump(t, .40, .62) - 24 * bump(t, .66, .98)); p.move('eye2L', z=.10 * a); p.rot('shell', 0, 0, 1.6 * np.sin(t * 46) * bump(t, .85, 1.25)); o = key(t, (1.55, 0), (1.80, 1, 'back'), (2.25, 1), (2.6, 0)); p.rot('body', -12 * o); p.rot('jaw', 40 * o + 4 * np.sin(t * 50) * bump(t, 1.7, 2.4)); p.move('tongue', z=.10 * o); eyes(p, 0, 8 * o, 1.2 * o); stalks(p, -10 * o, 12 * o)
    if o > 0: [arm(p, s, GUARD[0] + p.where('body') - (0, 1, 0) + (.55 * o, .60 * o, -.35 * o), GUARD[1] + (0, 0, -30 * o)) for s in 'LR']
    legs(p)


f.clip('spawn', 2.6, fn=spawn, events=dict(land=1.62, open=1.72), follow=SW, floor='above')


def hurt(p, t, u): k = bump(u, -.3, 1.); dress(p); p.rot('body', -7 * k, 0, 6 * k); p.move('body', z=-.16 * k, y=-.08 * k); p.rot('shell', 5 * k, 0, 6 * k); p.rot('jaw', 26 * k); eyes(p, 0, 0, 0, 1.3 * k); stalks(p, -22 * k, 12 * k); guard(p); legs(p)                                                                      # noqa: E302,E704


f.clip('hurt', .3, fn=hurt, follow=SW)


def stun(p, t, u):                                                                                                                # the van hangs on one side, the eyes go round and round each other
    c_, s_ = np.cos(TAU * u), np.sin(TAU * u); dress(p); p.move('body', y=-.42 + .03 * c_); p.rot('body', 5 + 2 * s_, 0, 6 + 3 * c_); p.rot('shell', 4, 0, 7 + 3 * s_); p.rot('head', 6 + 3 * s_, 5 * c_, 0); p.rot('jaw', 30 + 4 * s_); p.move('tongue', z=.32); p.rot('tongue', 22, 8 * s_)
    for s, h in (('L', 0), ('R', .5)): a = TAU * (u + h); p.rot('stalk' + s, 24 + 16 * np.sin(a), 0, 20 * np.cos(a)); p.rot('tip' + s, 14 * np.sin(a), 0, 14 * np.cos(a)); p.rot('eye' + s, 24 * np.sin(2 * a), 24 * np.cos(2 * a)); p.rot('lid' + s, 26)
    arm(p, 'L', (2.05, .55 + .03 * s_, 1.95), (52, 24, -42)); arm(p, 'R', (2.15, .60 - .03 * s_, 1.85), (48, 26, -50)); [p.move('foot' + k, x=(-.18 if k[1] == 'L' else .18)) for k in FEET]; legs(p)


f.clip('stun', 1.8, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                               # a solo on her own roof
    k = key(t, (0, 0), (.20, 1, 'back'), (1.12, 1), (1.40, 0)); dress(p); p.rot('body', -6 * k); p.rot('jaw', 14 * k + 10 * k * abs(np.sin(t * 13))); stalks(p, -6 * k, 8 * k, 14 * k * np.sin(t * 13)); eyes(p, 0, -6 * k, 0, .5 * k); p.move('body', y=.08 * k * abs(np.sin(t * 13)))
    for s, h in (('L', 0), ('R', np.pi / 2)): b = abs(np.sin(t * 13 + h)); G = (GUARD[0] + p.where('body') - (0, 1., 0), GUARD[1]); W_, D_ = mix(G, (V3(1.62, 2.75 + .55 * b, .95), V3(-10, 0, 62 - 50 * b)), k); arm(p, s, W_, D_, (1., .3, .2))
    p.rot('rack', 0, 0, 3 * k * np.sin(t * 26)); legs(p)


f.clip('taunt', 1.4, fn=taunt, events=dict(step=.36), follow=SW)

# ---- act three: without the van
SFEET = {'FL': V3(.42, 0, .10), 'FR': V3(-.42, 0, .10), 'BL': V3(.55, 0, .30), 'BR': V3(-.55, 0, .30)}


def modest(p, u, k=1., hide=1.):                                                                                                   # knees together, the door for a bathrobe, eyes over the edge
    bare(p); soft_pose(p, u); p.move('body', y=-.10 * k + .03 * wave(u, 2)); p.rot('body', -4 * k, 0, 2 * wave(u, 1)); p.rot('head', 0, -7 * k, 4 * k); stalks(p, 0, -8 * k, 0); arm(p, 'L', V3(1.02, .74 + .03 * wave(u, 2), 2.08) * hide + GUARD[0] * (1 - hide), V3(4, 0, 66) * hide + GUARD[1] * (1 - hide), (1, -.6, .3)); arm(p, 'R', V3(1.60, 1.25, .95) * hide + GUARD[0] * (1 - hide), V3(-16, 20, 6) * hide + GUARD[1] * (1 - hide))
    for q, d in SFEET.items(): p.move('foot' + q, *(d * k))
    return p


def soft_idle(p, t, u): modest(p, u); eyes(p, 20 * wave(u, 1), -4, .7 + .3 * wave(u, 1, .2)); blink(p, u, .3, .07); blink(p, u, .45, .07); p.rot('jaw', -3 + 3 * wave(u, 4)); p.rot('body', 0, 0, 1.2 * np.sin(TAU * 6 * u)); legs(p)                                                              # noqa: E302,E704


f.clip('soft_idle', 1.6, loop=True, fn=soft_idle, follow=SOFT)


def soft_move(p, t, u):                                                                                                           # tiptoe at the speed of shame
    bare(p); soft_pose(p, u); steps(p, u, 1.5, .34, .5, .8); [p.move('foot' + q, *(d * .5)) for q, d in SFEET.items()]; b = abs(wave(u, 1)); p.move('body', y=.02 + .14 * b); p.rot('body', 6, 5 * wave(u, 1), 6 * wave(u, 1, .1)); p.rot('head', -6, -5 * wave(u, 1), 0); p.rot('belly1', 0, 12 * wave(u, 1, .2)); p.rot('jaw', 12); eyes(p, 10 * wave(u, 1, .2), 0, 1.); stalks(p, -14 + 6 * wave(u, 2), 6, 6 * wave(u, 1))
    arm(p, 'L', V3(1.25, 1.35 + .12 * wave(u, 2), 1.70) + p.where('body') - (0, 1, 0), (10, 0, 14)); arm(p, 'R', V3(1.85, 1.50 - .12 * wave(u, 2), 1.45) + p.where('body') - (0, 1, 0), (0, 0, -20)); legs(p)


f.clip('soft_move', .42, loop=True, fn=soft_move, events=[(0., 'step'), (.21, 'step')], follow=[])


def ram(p, k, u=0.):                                                                                                              # head down, furniture first
    p.rot('body', 14 * k); p.move('body', y=-.20 * k); p.rot('head', -4 * k); stalks(p, 30 * k, -8 * k); eyes(p, 0, -26 * k, 0, .8 * k); p.rot('jaw', 14 * k)
    for s in 'LR': W_, D_ = mix((GUARD[0] + p.where('body') - (0, 1, 0), GUARD[1]), (V3(.98, .95, 2.35) + (0, .06 * wave(u, 2), 0), V3(66, 0, 12)), k); arm(p, s, W_, D_)


def tell_rush(p, t, u):                                                                                                           # scrapes the floor like a bull in slippers
    k = key(t, (0, 0), (.18, -.15, 'out'), (.42, 1, 'back'), (.75, 1)); bare(p); soft_pose(p, 0, 1 + .3 * k); ram(p, k); p.move('body', z=-.45 * max(k, 0)); q = bump(t, .22, .44) + bump(t, .44, .66); p.move('footFR', y=.30 * q, z=-.50 * np.sin((t - .22) / .22 * TAU) * (q > 0)); p.move('footBL', z=-.25 * max(k, 0)); p.move('footBR', z=-.25 * max(k, 0)); legs(p)


f.clip('tell_rush', .75, fn=tell_rush, events=[(.30, 'step'), (.52, 'step')], follow=SOFT)


def rush(p, t, u): bare(p); soft_pose(p, u, .8); steps(p, u, 2.4, .40, .42, .8); ram(p, 1, u); p.move('body', y=.12 * abs(wave(u, 1))); p.rot('body', 3 * wave(u, 2), 0, 4 * wave(u, 1)); p.rot('belly1', 10 * wave(u, 2)); legs(p)                                                                                           # noqa: E302,E704


f.clip('rush', .34, loop=True, fn=rush, events=[(0., 'step'), (.17, 'step')], follow=[])


def flat_(p, u, k=1.):                                                                                                            # on her back, four shoes in the air
    bare(p); p.rot('body', 0, 0, 176 * k + 5 * wave(u, 1)); p.move('body', y=.06 * k, z=0); p.rot('belly1', -10); p.rot('belly2', -22); p.rot('jaw', 24); p.move('tongue', z=.25)
    for q in FEET: m = -1 if q[1] == 'L' else 1; h = {'FL': 0, 'FR': .5, 'BL': .25, 'BR': .75}[q]; g_ = V3(-m * (.95 + .18 * wave(u, 2, h)), 2.05 + .22 * wave(u, 2, h + .25), ANK[q][2] * .9 + .20 * wave(u, 2, h)); p.move('foot' + q, *((g_ - ANK[q]) * k)); p.rot('foot' + q, 20 * wave(u, 2, h), 0, 170 * k)
    for q in FEET: m = -1 if q[1] == 'L' else 1; p.ik('thigh' + q, 'shin' + q, tuple(ANK[q]), p.where('foot' + q), pole=(-m * 1., .8, .1), flat=False)


def tangle(p, t, u):
    flat_(p, u); c_, s_ = np.cos(TAU * u), np.sin(TAU * u)
    for s, h in (('L', 0), ('R', .5)): a = TAU * (u + h); p.rot('stalk' + s, 78 + 6 * np.sin(a), 0, 14 * np.cos(a)); p.rot('tip' + s, 14); p.rot('eye' + s, -80 + 24 * np.sin(2 * a), 24 * np.cos(2 * a)); p.rot('lid' + s, -84)
    arm(p, 'L', (-2.05, .45, 1.55), (80, -30, 0), (-.2, 1, 0)); arm(p, 'R', (-2.10, .50, 1.45), (80, -34, 0), (-.2, 1, 0))


f.clip('tangle', 1.5, loop=True, fn=tangle, follow=[(['antL', 'antR'], 2.6, .16, .9), (['belly2'], 2.2, .16, .8)])


def soft_hurt(p, t, u): k = bump(u, -.3, 1.); bare(p); soft_pose(p); p.rot('body', -9 * k, 8 * k, 8 * k); p.move('body', y=.10 * k, z=-.2 * k); p.rot('belly1', -16 * k); p.squash('belly1', 1 - .16 * k); p.rot('jaw', 30 * k); eyes(p, 0, 0, 0, 1.4 * k); stalks(p, -24 * k, 14 * k); guard(p); legs(p)                                         # noqa: E302,E704


f.clip('soft_hurt', .3, fn=soft_hurt, follow=SOFT)


def out(p, t, u):                                                                                                                 # it will not come off. It will not come off. It comes off
    k = key(t, (0, 0), (.20, 1, 'back'), (.92, 1), (1.0, 0, 'in')); n = np.sin(t * 38) * bump(t, .18, .98); fly = max(0, t - .96); gone = t > 1.86
    w = 1 - ramp(t, .96, 1.10) if t > .96 else 1.; dress(p, w)
    p.rot('body', 9 * k, 0, 2.5 * n); p.move('body', z=.35 * k, y=-.16 * k); p.move('shell', z=-.22 * k, y=.10 * k + 13. * fly - 3.4 * fly * fly); p.rot('shell', 4 * k + 4 * n - 330 * fly * .9, 40 * fly, 3 * n + 60 * fly); p.squash('shell', 1 + .10 * k * abs(np.sin(t * 19)) + .22 * bump(t, .94, 1.2))
    p.size('shell', key(t, (0, 1), (1.42, 1), (1.86, .001, 'in')))
    h = key(t, (.96, 0), (1.12, 1, 'out'), (1.36, 0, 'in')); a = key(t, (1.42, 0), (1.74, 1, 'back')); sp = ramp(t, .98, 1.2); soft_pose(p, 0, sp); p.move('body', y=.55 * h - .10 * a, z=.30 * bump(t, .96, 1.6)); p.rot('body', 10 * h - 4 * a, 0, 0); p.squash('belly1', 1 + .22 * np.sin(max(t - 1.0, 0) * 22) * np.exp(-max(t - 1.0, 0) * 4) * (t > 1.)); p.rot('jaw', 22 * k + 34 * bump(t, .92, 1.6) - 3 * a)
    stalks(p, 16 * k - 26 * h, 8 * h - 8 * a, 0); eyes(p, 30 * bump(t, 1.34, 1.72), -34 * bump(t, 1.0, 1.4) + 20 * bump(t, 1.36, 1.6) - 4 * a, .9 * (t > .96) - 0 * a, 1.1 * k); p.rot('head', -4 * h, 24 * bump(t, 1.34, 1.74) - 7 * a, 4 * a)
    G = GUARD[0] + p.where('body') - (0, 1, 0); push = (V3(1.55, 1.05, 2.15), V3(60, 0, -10)); up_ = (V3(2.2, 2.3, 1.2), V3(-10, 0, -30))
    for s, W2, D2 in (('L', V3(1.02, .74, 2.08), V3(4, 0, 66)), ('R', V3(1.60, 1.25, .95), V3(-16, 20, 6))): Q = mix(mix(mix((G, GUARD[1]), push, max(k, 0)), up_, h), (W2, D2), a); arm(p, s, *Q, pole=(1, -.6, .3))
    for q, d in SFEET.items(): x_ = V3(.18 if q[1] == 'R' else -.18, 0, -.12) * k; p.move('foot' + q, *(d * a + x_ + (0, .40 * h, 0)))
    legs(p)


f.clip('out', 2.0, fn=out, events=dict(open=.96, land=1.36), follow=SOFT)


def die(p, t, u):                                                                                                                 # the back of a claw to the forehead, a turn, and down she goes
    a = key(t, (0, 0), (.25, 1, 'back'), (.80, 1), (1.05, 0)); k = key(t, (.85, 0), (1.25, 1, 'in'), (1.36, .94, 'out'), (1.48, 1, 'in'))
    if k <= .02:
        bare(p); soft_pose(p); p.rot('body', -10 * a, 0, 5 * np.sin(t * 9) * a); p.move('body', y=.12 * a); p.rot('head', -8 * a, 12 * a, 8 * a); p.rot('jaw', 14 * a); eyes(p, 0, -24 * a, 0, .8 * a); stalks(p, -18 * a, 6 * a); arm(p, 'R', *mix((GUARD[0], GUARD[1]), (V3(.95, 2.30, 1.55), V3(20, 0, 70)), a), pole=(1, .2, .2)); arm(p, 'L', *mix((GUARD[0], GUARD[1]), (V3(2.15, 1.0, .9), V3(20, 0, -60)), a)); legs(p)
    else:
        flat_(p, 0, k); p.move('body', y=.5 * bump(k, 0, 1)); s_ = 1 - k; [(p.rot('lid' + s, -84 * k + 62 * ramp(t, 1.45, 1.8)), p.rot('eye' + s, -80 * k)) for s in 'LR']; stalks(p, 170 * k, 16 * k); [arm(p, s, *mix((GUARD[0], GUARD[1]), (V3(-2.0, .45, 1.5), V3(80, -30, 0)), k), pole=(1 - 1.2 * k, 1 * k - .5 * s_, .1)) for s in 'LR']; p.size('belly1', 1 + .08 * np.sin(max(t - 1.3, 0) * 20) * np.exp(-max(t - 1.3, 0) * 5))


f.clip('die', 1.9, fn=die, events=dict(land=1.25), follow=SOFT)

f.hit('shell', 'box', (2.2, 3.0, 4.2), (0, 1.48, -.05), 'armor'); f.hit('head', 'box', (2.1, 1.35, 1.75), (0, .0, .60), 'body'); f.hit('head', 'box', (2.05, .85, .95), (0, 1.62, 1.05), 'weak'); f.hit('shell', 'box', (2.80, .85, .62), (0, .88, .67), 'weak')        # one box through the van for the locks on both sides
f.hit('belly1', 'box', (1.65, 1.5, 1.7), (0, 0, -.35), 'weak', 'open'); f.hit('clawL', 'box', (1.95, 2.45, .80), (-.28, .85, .04), 'body'); f.hit('clawR', 'box', (1.65, 2.45, 1.15), (.18, .85, -.04), 'body'); f.hit('body', 'box', (4.0, 1.15, 2.5), (0, .22, -.10), 'body')
f.point('mouth', 'head', (0, .95, 1.75), model=True); f.point('clawL', 'clawL', tuple(w0 + (-.30, 1.2, 0)), model=True); f.point('clawR', 'clawR', tuple(WR + (.10, 1.2, 0)), model=True); f.point('shell', 'shell', v(0, .95, -.95), model=True); f.point('belly', 'belly1', (0, 1.0, -1.0), model=True); f.point('roof', 'rack', v(0, 2.4, -1.0), model=True)
for i, o in enumerate(((0, -.24, .26), (-.26, -.24, 0), (.26, -.24, 0))): f.point('lock%d' % i, 'lock%d' % i, tuple(V3(*LOCK[i]) + o), model=True)

if __name__ == '__main__': f.main()
