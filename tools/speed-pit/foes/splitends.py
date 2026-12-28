"""SPLIT ENDS: two brides who had their hair done together and never came apart. This is one of them (skin a pink, skin b teal); the braid between them is the prop `braid`. Cut the bow in the middle and both sit down very suddenly."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7 import *                                                                                                                 # noqa: F401,F403

f = Foe('splitends', 'SPLIT ENDS', 'Braided together till death. Then some.', floor=FLOOR, size=1.8, radius=.42, height=1.98, tex=1024, pen=.0060, accent='#ff4aa8', stats=dict(hp=130, speed=1.2), stride=.80, aim='head', aimLimit=(50, 30), outline=1., pitch=6)
B = Biped(f, (0, .90, 0), (0, 1.06, 0), (0, 1.29, -.005), (0, 1.385, .035), (-.135, 1.215, 0), (-.250, 1.030, .0), (-.320, .840, .040), (-.075, .860, 0), (-.085, .480, .015), (-.090, .112, -.010))
f.bone('hem', 'hips', (0, .55, 0)); f.bone('hive', 'head', (0, 1.60, -.02)); f.bone('hive1', 'hive', (.01, 1.78, -.04)); f.bone('veil', 'head', (0, 1.66, -.17)); f.bone('veil1', 'veil', (0, 1.28, -.30)); f.bone('stub', 'head', (0, 1.46, -.17)); HR = B.ha * (-1, 1, 1); f.bone('posy', 'handR', HR + (.02, -.07, .03))
EY = V3(-.066, 1.462, .118)
for q, s in (('L', 1), ('R', -1)): f.bone('eye' + q, 'head', EY * (s, 1, 1)); f.bone('lid' + q, 'head', EY * (s, 1, 1))

# ---- the dress: a cake that was left standing for forty years
def flute(k, n, ph=0.): return lambda a, y: 1 + k * np.cos(a * n + ph + y * 2)                                                    # noqa: E302


SKW = lambda V: (lambda h: dict(hips=1 - h, hem=h))(ss(.88, .40, V[:, 1]))                                                        # noqa: E731
f.add('under', turned([(0, .56), (.30, .44), (.405, .10), (.425, .075), (.435, .095), (.42, .16), (.352, .32), (.24, .50), (0, .56)], 18, zones=['petti', 'petti', 'petti', 'frill', 'frill', 'frill', 'frill', 'frill'], shape=flute(.050, 9)), 'frill', SKW, line=1., contact=.4, wobble=lambda V: .3 * ss(.5, .1, V[:, 1]))
f.add('over', turned([(0, .60), (.30, .48), (.385, .290), (.400, .285), (.398, .310), (.335, .480), (.282, .660), (.186, .840), (.104, .960), (.100, 1.0), (0, 1.0)], 18, zones=['petti', 'petti', 'trim', 'trim', 'trim', 'gown', 'gown', 'gown', 'gown', 'gown'], shape=flute(.045, 9, 1.2)), 'gown', SKW, line=1., contact=.6, dens=1.05, wobble=lambda V: .3 * ss(.6, .3, V[:, 1]))
f.add('roses', same([globe((np.sin(a) * .372, .335, np.cos(a) * .372), (.036, .034, .034), 7, 5) for a in np.radians([-150, -105, -62, -21, 21, 62, 105, 150])]), 'rose', 'hem', line=.7, contact=.4)
S = Sculpt(res=.0075, zone='bodice', bone='chest'); S.add(ell((0, 1.120, .010), (.132, .115, .100))).add(ell((0, .990, 0), (.106, .110, .086)), .05, 'bodice', 'hips').add(cone((-.105, 1.195, 0), (.105, 1.195, 0), .052, .052), .04, 'bodice', 'chest').add(cone((0, 1.20, -.004), (0, 1.36, .0), .046, .043), .02, 'felt', 'chest').add(ell((0, 1.232, .036), (.085, .038, .052)), .010, 'felt', 'chest'); S.welt(plane((0, 1, 0), .975), .010, .008); f.sculpt('bodice', S, tris=520, weights=Soft(.06))
S = Sculpt(res=.0070, zone='felt', bone='armL'); H = B.ha; d = (H - B.el) / np.linalg.norm(H - B.el); S.add(cone(B.sh * .5 + B.el * .5, B.el, .036, .036)).add(cone(B.el, H, .036, .030), .010, 'felt', 'foreL').add(ell(B.sh + (-.030, .0, 0), (.080, .078, .080)), .010, 'puff', 'armL').add(cone(B.el * .45 + H * .55, H + d * .01, .042, .038), .004, 'glove', 'foreL').add(ell(H + d * .045, (.030, .052, .042), (0, 0, -20)), .010, 'glove', 'handL')
for k, (z, l) in enumerate(((.034, .078), (.004, .090), (-.026, .078))): a_ = H + d * .070 + (0, 0, z); S.add(cone(a_, a_ + d * l + (.01, 0, z * .2 + .010), .0165, .0125), .006, 'glove', 'handL')
S.add(cone(H + d * .015 + (0, 0, .030), H + d * .062 + (.014, 0, .078), .0160, .0130), .007, 'glove', 'handL'); f.sculpt('armL', S, tris=470, weights=Chain(['armL', 'foreL', 'handL'], tuple(H + d * .2), .5), contact=.4); f.mirror('armL')
S = Sculpt(res=.0075, zone='sock', bone='shinL'); A = B.an; S.add(cone(B.kn + (0, -.02, 0), A, .046, .042)).add(ell(A + (0, -.055, .072), (.050, .046, .098)), .0, 'boot', 'footL').add(ell(A + (0, -.030, .002), (.048, .066, .056)), .02, 'boot', 'footL').add(box(A + (0, -.090, -.030), (.026, .022, .022), .006), .006, 'boot', 'footL').cut(plane((0, 1, 0), .004), 0); f.sculpt('legL', S, tris=300, weights=Chain(['shinL', 'footL'], tuple(A + (0, -.1, .02)), .6)); f.mirror('legL')

# ---- head
S = Sculpt(res=.0068, zone='felt', bone='head'); S.add(ell((0, 1.470, .0), (.132, .140, .128))).add(ell((0, 1.385, .040), (.082, .070, .080)), .05).pair(ell((-.082, 1.408, .068), (.044, .036, .040)), .02).pair(ell((-.066, 1.466, .094), (.058, .058, .034)), .012, 'shadow').add(ell((0, 1.425, .128), (.018, .026, .030)), .012)
S.cut(ell((0, 1.371, .118), (.034, .015, .040)), .004, 'mouth').add(ell((0, 1.332, .045), (.066, .040, .068)), .012, 'felt', 'jaw'); f.sculpt('skull', S, tris=600, weights=Soft(.012), dens=1.3)
f.add('lipu', pipe([(-.046, 1.376, .108), (-.024, 1.389, .124), (0, 1.381, .129), (.024, 1.389, .124), (.046, 1.376, .108)], [.004, .0095, .0085, .0095, .004], 6, 9), 'lip', 'head', line=.5, contact=0, dens=1.3); f.add('lipl', pipe([(-.036, 1.364, .112), (0, 1.352, .122), (.036, 1.364, .112)], [.004, .0105, .004], 6, 7), 'lip', 'jaw', line=.5, contact=0, dens=1.3)
f.add('teeth', same([rounded((.018, .022, .012), .004, at=(x, 1.373, .114)) for x in (-.010, .011)]), 'tooth', 'head', line=.5, contact=0)
for q, s in (('L', 1), ('R', -1)):
    e = EY * (s, 1, 1); zeye(f, 'ball' + q, e, .046, 'eye' + q, (-2, s * -8, 0), .74, '#2ad0c0', .40, .54, lid='shadow', lidopen=(30, 16)[q == 'R'], lidbone='lid' + q, tilt=s * 10, n=12, glow=.5, dens=1.5)
    f.add('lash' + q, same([horn(e + rot((-(24, 10)[q == 'R'], 0, s * 10)) @ V3(np.sin(a) * .050, .004, np.cos(a) * .038), e + rot((-(24, 10)[q == 'R'], 0, s * 10)) @ V3(np.sin(a) * .088, .022, np.cos(a) * .070), .0085, (0, -.006, 0), 4, 3) for a in np.radians([-66, -22, 22, 66])]), 'lash', 'lid' + q, line=.4, contact=0)
# ---- beehive with a crack in it, veil, stub of the braid
HV = [((0, 1.585, -.030), .158, .066), ((.003, 1.668, -.036), .156, .066), ((.008, 1.750, -.042), .142, .062), ((.016, 1.826, -.048), .112, .056), ((.024, 1.884, -.052), .070, .044)]
S = Sculpt(res=.0078, zone='hair', bone='hive'); S.add(ell((0, 1.560, -.035), (.150, .100, .142)), 0, 'hair', 'head')
for (c, R_, r_), b in zip(HV, ('head', 'hive', 'hive', 'hive1', 'hive1')): S.add(ell(c, (R_, r_, R_)), .022, 'hair', b)
S.add(ell((0, 1.47, -.105), (.110, .10, .085)), .03, 'hair', 'head'); f.sculpt('hive', S, tris=560, weights=Soft(.05), dens=1.05, wobble=.1)
for q, s in (('L', 1), ('R', -1)): f.add('curl' + q, pipe([(s * -.120, 1.560, .070), (s * -.150, 1.490, .075), (s * -.140, 1.420, .085), (s * -.160, 1.365, .090), (s * -.135, 1.335, .100)], [.022, .025, .020, .020, .007], 6, 8), 'hair', 'head', line=.7, contact=.3)
f.add('stub', merge(globe((0, 1.470, -.190), (.070, .066, .052), 8, 5), globe((0, 1.455, -.245), (.054, .052, .044), 8, 5)), 'hair', 'stub', line=.9, contact=.5); f.add('ring', ring((0, 1.452, -.272), .044, .016, 12, 6, (90, 0, 0)), 'gold', 'stub', line=.7, contact=.3)
def veil(u, v): a = (u - .5) * 2.5; w = .150 + .165 * v; y = 1.665 - .88 * v + .035 * np.cos(u * 21) * v ** 3; return np.stack([np.sin(a) * w * 1.15, y, -.05 - np.cos(a) * w * (.95 + .10 * np.cos(u * 22) * v) - .10 * v], 1)                       # noqa: E302,E704
f.add('veil', sheet(veil, 11, 5, .012, zones=('veil', 'veil')), 'veil', lambda V: (lambda h, k: dict(head=1 - h, veil=h * (1 - k), veil1=h * k))(ss(1.66, 1.46, V[:, 1]), ss(1.40, 1.05, V[:, 1])), line=.8, contact=.3, wobble=lambda V: .4 * ss(1.3, .8, V[:, 1]))              # noqa: E305
f.add('crown', same([globe((np.sin(a) * .158, 1.655 + .018 * np.cos(a * 3), np.cos(a) * .158 - .03), (.026, .026, .024), 7, 5) for a in np.radians([-125, -88, -52, -17, 18, 53, 88, 125])]), 'rose', 'head', line=.6, contact=.4)
# ---- a bunch of flowers that had a better day once
P = HR + V3(.020, -.065, .030); f.add('stems', merge(*[pipe([P + (0, -.02, -.10), P + (x * .3, .0, .02), P + (x, y - .02, .13)], [.012, .013, .012], 4, 3) for x, y in ((-.045, .03), (0, .06), (.045, .03))]), 'stem', 'posy', line=.6, contact=.3)
f.add('blooms', merge(*[globe(P + V3(x, y, z), (.044, .042, .034), 7, 4) for x, y, z in ((-.055, .030, .150), (.0, .070, .160), (.055, .030, .150), (0, -.030, .150))]), 'bloom', 'posy', line=.8, contact=.4); f.add('leaves', merge(*[horn(P + V3(x * .4, y * .4, .06), P + V3(x, y, .10), .026, (0, 0, .03), 4, 4, .35) for x, y in ((-.115, -.020), (.115, -.020), (0, .120), (-.03, -.110))]), 'stem', 'posy', line=.6, contact=.3)

# ---- colors (skin a)
N0 = dict(grime=0, scuff=0); PAL = dict(a=('#ff4ab0', '#8a1488', '#ffc8ea'), b=('#18c8c8', '#0c4a90', '#c0fff4'))
def dress(f, k):                                                                                                                  # noqa: E302
    c, sh, hi = PAL[k]; f.coat('hair', c, shade=sh, hi=hi, dots=.85, shine=.10, **N0); f.coat('frill', c, shade=sh, hi=hi, dots=.8, grime=.1, scuff=0); f.coat('glove', c, shade=sh, hi=hi, **N0); f.coat('trim', c, shade=sh, hi=hi, **N0); f.coat('sock', c, shade=sh, hi=hi, **N0)


f.coat('felt', '#c4f6dc', shade='#5aa8b8', hi='#ffffff', dots=.7, solid=.25, ao=.45, grime=0, scuff=0); f.coat('shadow', '#b088ff', shade='#6a48c8', hi='#e8d8ff', light=0, ao=.2, crease=0, **N0); f.coat('gown', '#fff2e2', shade='#a88ad0', hi='#ffffff', dots=.9, grime=.3, scuff=0); f.coat('bodice', '#fff2e2', shade='#a88ad0', hi='#ffffff', dots=.9, grime=.1, scuff=0); f.coat('puff', '#fff2e2', shade='#a88ad0', hi='#ffffff', dots=.9, **N0); f.coat('petti', '#5a1a7c', shade='#2c0a4a', light=0, ao=.5, **N0)
f.coat('veil', '#f0e4ff', shade='#9a80d8', hi='#ffffff', dots=.7, glow=.15, **N0); f.coat('rose', '#ff8a2a', shade='#b03a2a', hi='#ffe0a0', **N0); f.coat('bloom', '#ff5a3a', shade='#a01a4a', hi='#ffd0a0', **N0); f.coat('stem', '#58b848', shade='#1a5a50', hi='#d0ff9a', **N0); f.coat('boot', '#4a2a9c', shade='#1c1058', hi='#b8a0f8', shine=.5, **N0); f.coat('lip', '#ff4a80', shade='#b01a5a', hi='#ffd0dc', shine=.5, ao=.2, **N0); f.coat('mouth', '#4a0a30', shade='#2a0420', light=0, **N0)
f.coat('tooth', '#fff6de', shade='#d8b8d8', ao=0, glow=.3, **N0); f.coat('lash', '#2a1250', shade='#140828', **N0); f.coat('gold', '#ffb02a', shade='#b04a1c', shine=.5, **N0); dress(f, 'a')


@f.skin('a')
def _(f): dress(f, 'a')


@f.skin('b')
def _(f): dress(f, 'b'); f.coat('rose', '#ff5ab0', shade='#a01a80', hi='#ffd0ec', **N0); f.coat('bloom', '#8a5aff', shade='#3a1a98', hi='#dcc8ff', **N0); f.coat('lip', '#ff5a2a', shade='#a01a3a', hi='#ffd0b0', shine=.6, **N0); f.eyes = [e[:5] + (rgb('#ff8a2a'),) + e[6:] for e in f.eyes]


@f.under
def pattern(t):
    x, y, z = t.P.T; a = np.arctan2(x, z); h = t.at('hair'); t.fill(h * t.bands(y + .055 * np.sin(a + .6) + .016 * np.sin(a * 5) + t.noise(7, 2, 5) * .03, .044, .16, .3), hexc(f.coat_of('hair').shade * .5 + f.coat_of('hair').color * .5)); s = t.at('sock'); t.fill(s * t.bands(y, .062, .5), '#fff2e2')
    g = t.at('gown'); w = np.mod(a / TAU * 9 + .5, 1) - .5; r_ = np.hypot(x, z); t.fill(g * t.edge(np.abs(y - .56 + .06 * np.cos(a * 9)) - .007), hexc(f.coat_of('hair').color)); t.fill(g * t.edge(np.hypot(w * TAU / 9 * r_, y - .46) - .016), hexc(f.coat_of('hair').color)); f_ = t.at('frill'); t.fill(f_ * t.edge(np.abs(y - .20 + .02 * np.cos(a * 22)) - .010), '#fff2e2')
    v = t.at('veil'); t.fill(v * t.edge(np.hypot(np.mod(x + .5 + np.floor(y / .075) * .0375, .075) - .0375, np.mod(y, .075) - .0375) - .010), '#c8a8f8'); k = t.at('skull') * t.at('felt'); t.fill(k * ss(.044, .018, np.linalg.norm((np.abs(x) - .088, y - 1.402, z - .100), axis=0)) * .85, '#ff8ac8')


@f.over
def drawings(t):
    p = t.at('bodice'); [t.stroke([V3(s * .030, y, .115), V3(-s * .030, y - .030, .115)], .0042, '#8a3a9c', on='bodice', face=(0, 0, 1)) for y in (1.150, 1.105, 1.060, 1.015) for s in (-1, 1)]; [t.stroke([V3(s * .052, 1.17, .11), V3(s * .038, .985, .10)], .0040, '#8a6ac0', on='bodice', face=(0, 0, 1)) for s in (-1, 1)]
    patch(t, 'over', (.20, .52, .30), (.6, .3, 1), .15, '#ffd0a0', deg=12); t.stitch([(.055, 1.545, .118), (.085, 1.505, .112), (.098, 1.455, .100)], on='skull', cross=True, color='#ff6ab8') if False else None; dab_ = t.at('skull') * t.edge(np.linalg.norm(t.P - V3(.040, 1.365, .125), axis=1) - .0065) if False else None
    q = t.at('bloom'); c = P + V3(0, .02, .15); [t.fill(q * t.edge(np.abs(np.linalg.norm(t.P - (P + V3(*o)), axis=1) - r_) - .0025), '#8a1a3a') for o in ((-.055, .030, .182), (0, .070, .192), (.055, .030, .182), (0, -.030, .182)) for r_ in (.010, .022)]


# ================================================================================================ moves
F0 = V3(-.095, .112, .0); FM = V3(-1, 1, 1); SW = [(['veil', 'veil1'], 2.0, .28), (['hive', 'hive1'], 3.4, .30, .5), ('hem', 2.6, .30, .5)]
D0 = B(hip=(0, -.02, 0), hr=(0, 0, 3), cr=(-4, 6, -5), dr=(3, -6, 4), l=V3(-.150, .955, .115), pl=(-1, .1, -.3), wl=(0, 60, 50), r=V3(.26, 1.02, .24), pr=(1, -.5, -.3), wr=(-30, 0, 20), a=F0, b=F0 * FM, ya=-16, yb=16, jaw=1., lid=(6, 10))


def out(p, q, posy=1., sk=1.):
    """Pose, bouquet upright; the skirt hangs from the hips to where the feet are (sk 0 = it follows the hips only)."""
    B.put(p, q)
    if sk > 0:
        from scipy.spatial.transform import Rotation as Ro
        A = p.world()[0][0]; hp = p.where('hips'); m = p.where('root', (V3(*q['a']) + V3(*q['b'])) / 2 * (1, 0, 1) + (0, .10, 0)); d = hp - m; d /= np.linalg.norm(d); y0 = V3(0, 1, 0); ax = np.cross(y0, d); n = np.linalg.norm(ax); R = Ro.from_rotvec(ax / max(n, 1e-9) * np.arctan2(n, y0 @ d)).as_matrix() @ A if n > 1e-6 else A; H0 = p.world()[0][p.sk.i('hips')]; R1 = (Ro.from_matrix(H0) * Ro.from_rotvec((Ro.from_matrix(H0).inv() * Ro.from_matrix(R)).as_rotvec() * sk)).as_matrix(); put(p, 'hem', hp - R1 @ V3(0, .35, 0), R1)
    g = p.world()[0][0]; p.face('posy', g @ rot((-38, -14, 0))); (p.size('posy', max(.01, posy)) if posy < 1 else None); return p


def idleq(u): s = wave(u, 1); return B(D0, hip=(.022 * s, -.02 + .010 * wave(u, 2), 0), hr=(0, 0, 3 + 4 * s), cr=(-4 + 1.5 * wave(u, 2), 6, -5 - 4 * s), dr=(3, -6 + 6 * wave(u, 1, .2), 4 + 5 * s), r=V3(.26, 1.02 + .02 * wave(u, 2), .24), lid=(6 + 64 * bump(u, .30, .37) + 64 * bump(u, .40, .47), 10 + 60 * bump(u, .30, .37) + 60 * bump(u, .40, .47)))


f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: out(p, idleq(u)), follow=SW)


def move(p, t, u): s = -np.cos(TAU * (u - .06)); d = abs(np.sin(TAU * (u - .06))); out(p, B(D0, hip=(.02 * s, -.050 + .035 * d, 0), hr=(6, 10 * s, 6 * s), cr=(2, -14 * s, -6 * s), dr=(-6, 6 * s, 4 * s), l=V3(-.32, .98 + .02 * d, .12 - .12 * s), pl=(-1, -.2, -.4), wl=(0, 0, -30), r=V3(.24, 1.06 + .03 * d, .26 + .03 * s), jaw=3, lid=(0, 4), **B.walk(u, .80, .045, .60, 14, -.010)))     # noqa: E704


f.clip('move', .8, loop=True, fn=move, events=[(0., 'step'), (.4, 'step')], follow=SW)
WB = B(D0, hip=(0, -.05, -.06), hr=(-10, 0, 0), cr=(-24, -20, 0), dr=(-28, -10, 0), l=V3(-.46, 1.36, .02), r=V3(.48, 1.30, .04), pl=(-1, -.4, -.4), pr=(1, -.4, -.4), wl=(0, 0, -60), wr=(0, 0, 0), a=F0 + (-.05, 0, .10), b=(F0 + (-.05, 0, -.12)) * FM, jaw=14, lid=(-8, -8)); WF = B(D0, hip=(0, -.08, -.02), hr=(24, 0, 0), cr=(38, 18, 0), dr=(42, 10, 0), l=V3(-.42, .72, .34), r=V3(.44, .84, .36), pl=(-1, .4, -.4), pr=(1, .3, -.4), a=F0 + (-.05, 0, .16), b=(F0 + (-.05, 0, -.14)) * FM, jaw=24, lid=(40, 40))
f.clip('tell_whip', .7, fn=lambda p, t, u: (out(p, B.seq(t, (0, idleq(0.)), (.12, B(D0, hip=(0, -.08, 0), hr=(8, 0, 0), cr=(12, 0, 0), dr=(18, 0, 0))), (.44, WB, 'back'), (.7, WB))), p.rot('hive', 0, 0, 5 * tremble(t, .44, .5, .7)), p.rot('chest', 0, -8 * ramp(t, .45, .7), 0)), follow=SW)


def do_whip(p, t, u):                                                                                                             # the oldest move of heavy metal: all of it from the neck
    b2 = B(WB, cr=(-24, -28, 0)); q = B.seq(t, (0, b2), (.10, B(WB, dr=(-44, -20, 0), cr=(-28, -28, 0))), (.30, WF, 'in'), (.42, B(WF, dr=(50, 24, 0), hip=(0, -.10, 0))), (.62, B(D0, dr=(-20, -10, 0), cr=(-10, 0, 0), jaw=16, lid=(-8, -8)), 'out'), (.9, idleq(0.))); out(p, q)


f.clip('do_whip', .9, fn=do_whip, events=dict(strike=.30), follow=SW)
TAUT = B(D0, root=(0, 0, 0), rr=(0, 0, 0), hip=(0, -.13, -.26), hr=(-22, 0, 0), cr=(-12, 0, 0), dr=(26, 0, 0), l=V3(-.050, 1.14, .30), r=V3(.060, 1.08, .24), pl=(-1, -.3, 0), pr=(1, -.3, 0), wl=(-90, 0, 0), wr=(-90, 0, 0), a=F0 + (-.05, 0, .24), b=(F0 + (-.05, 0, .10)) * FM, ta=-22, tb=-12, ka=(-.2, 0, 1), kb=(.2, 0, 1), jaw=10, lid=(14, 14))
def tautq(u): k = wave(u, 2); return B(TAUT, hip=(0, -.13 + .008 * k, -.26 - .035 * k), hr=(-22 - 3 * k, 0, 2 * wave(u, 1)), dr=(26, 0, 7 * wave(u, 1)), jaw=10 + 5 * k)                                       # noqa: E302,E704
f.clip('taut', 1.0, loop=True, fn=lambda p, t, u: out(p, tautq(u), 0.), follow=SW)                                                # noqa: E305
SIT = B(D0, root=(0, 0, -.10), hip=(0, -.735, -.05), hr=(-12, 0, 0), cr=(6, 0, 0), dr=(6, 0, 0), l=V3(-.40, .16, -.06), r=V3(.40, .16, -.06), pl=(-1, .5, -.4), pr=(1, .5, -.4), wl=(0, 0, 30), wr=(0, 0, -30), a=V3(-.26, .13, .62), b=V3(.26, .13, .62), ta=-68, tb=-68, ya=-16, yb=16, ka=(-.3, 1, .2), kb=(.3, 1, .2), jaw=12, lid=(20, 30))


def flat(p, k, legs=False):
    """The skirt spreads out on the ground: k 0..1."""
    p.size('hem', 1 + .36 * k, 1 - .56 * k, 1 + .36 * k); p.move('hem', y=.21 * k); p.rot('hem', 12 * k, 0, 0)
    if legs: [p.size(b, .01) for b in ("shinL", "shinR")]


def cutfall(p, t, u):                                                                                                             # nobody at the other end any more: heels over hive
    q = B.seq(t, (0, tautq(0.)), (.10, B(TAUT, hip=(0, -.22, -.40), hr=(-40, 0, 0), jaw=34, lid=(-16, -16), l=V3(-.5, 1.3, .1), r=V3(.5, 1.3, .1), pl=(-1, -.4, -.4), pr=(1, -.4, -.4))), (.34, B(SIT, root=(0, 0, 0), hip=(0, -.42, -.40), hr=(-70, 0, 0), a=V3(-.20, .95, .30), b=V3(.24, 1.10, .20), ta=-70, tb=-60, ka=(-.2, 0, 1), kb=(.2, 0, 1), l=V3(-.56, .95, -.3), r=V3(.56, .95, -.3), jaw=34, lid=(-16, -16)), 'out'), (.60, B(SIT, hip=(0, -.78, -.05), jaw=30, lid=(60, 60), dr=(24, 0, 0)), 'in'), (.74, B(SIT, hip=(0, -.70, -.05), jaw=20, dr=(-6, 0, 0)), 'out'), (1.0, SIT)); out(p, q, 0., 1 - ramp(t, .04, .16)); flat(p, ramp(t, .44, .66))


f.clip('cutfall', 1.0, fn=cutfall, events=dict(land=.60), follow=SW, floor='above')
f.clip('sit', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(SIT, cr=(6 + 5 * wave(u, 1, .25), 0, 7 * wave(u, 1)), dr=(6 + 8 * wave(u, 1, .3), 0, 16 * wave(u, 1, .05)), ta=-68 + 9 * wave(u, 2), tb=-68 - 9 * wave(u, 2)), 0., 0.), flat(p, 1.), spin_eyes(p, u, 24, 2)), follow=SW, floor='above')
f.clip('up', .8, fn=lambda p, t, u: (out(p, B.seq(t, (0, SIT), (.16, B(SIT, cr=(26, 0, 0), dr=(16, 0, 0))), (.42, B(D0, hip=(0, -.22, .0), hr=(20, 0, 0), cr=(14, 0, 0), l=V3(-.34, .80, .20), r=V3(.34, .80, .20)), 'ease'), (.60, B(D0, hip=(0, .01, 0), cr=(-8, 0, 0), l=V3(-.30, .85, .0), r=V3(.30, .85, .0))), (.8, idleq(0.))), ramp(t, .5, .75), ramp(t, .30, .50)), flat(p, 1 - ramp(t, .10, .40))), follow=SW, floor='above')


def spawn(p, t, u):                                                                                                               # out of her own skirt like a doll from a box
    k = key(t, (0, 0), (.34, 0), (.60, 1.10, 'out'), (.74, .97), (.88, 1)); g = key(t, (0, .01), (.26, 1.12, 'out'), (.36, 1)); q = B.seq(t, (0, B(D0, l=V3(-.2, .7, .1), r=V3(.2, .7, .1), lid=(60, 60))), (.42, B(D0, l=V3(-.3, .9, .1), r=V3(.3, .9, .1), lid=(60, 60))), (.66, B(D0, l=V3(-.56, 1.34, .1), r=V3(.56, 1.34, .1), pl=(-1, -.4, -.4), pr=(1, -.4, -.4), jaw=24, lid=(-10, -10))), (1.1, idleq(0.)))
    q['hip'] = tuple(V3(*q['hip']) + (0, -.70 * (1 - min(k, 1)) + .08 * max(0, k - 1), 0)); out(p, q, 1., 0.); flat(p, 1 - min(1, k), k < .9); s = max(.01, min(1, k * 1.6)); p.size('chest', s); p.size('root', g)


f.clip('spawn', 1.1, fn=spawn, events=dict(land=.26), follow=SW, floor=None)
f.clip('hurt', .25, fn=lambda p, t, u: out(p, B.mix(idleq(0.), B(D0, hip=(0, -.05, -.08), cr=(-14, 14, 0), dr=(-22, -10, 14), jaw=30, l=V3(-.44, 1.2, .1), r=V3(.46, 1.2, .16), pl=(-1, -.4, -.4), pr=(1, -.4, -.4), lid=(-14, -14)), hit(u))), follow=SW)
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (out(p, B(D0, hip=(.05 * wave(u, 1), -.08, 0), hr=(0, 0, 8 * wave(u, 1)), cr=(8 * wave(u, 1, .25), 0, 10 * wave(u, 1)), dr=(12 * wave(u, 1, .25), 0, 20 * wave(u, 1, .1)), l=V3(-.34, .84, .06 * wave(u, 1)), r=V3(.36, .90, .16), wl=(0, 0, 0), jaw=16, lid=(16, 22))), spin_eyes(p, u, 24, 2)), follow=SW)


def taunt(p, t, u):                                                                                                               # pats the hive into shape, then blows a kiss
    pat = B(D0, l=V3(-.21, 1.70, .02), pl=(-1, .1, -.2), wl=(0, 0, 130), cr=(-6, 0, 8), dr=(0, 14, -14), lid=(40, 40), hr=(0, 0, 8)); kiss = B(D0, l=V3(-.07, 1.36, .26), pl=(-1, -.6, .1), wl=(-60, 0, 90), dr=(6, 0, 6), lid=(66, 10), hr=(0, 0, -6)); blow = B(D0, l=V3(-.18, 1.36, .56), pl=(-1, -.5, 0), wl=(-60, 0, 60), dr=(-6, 0, 10), cr=(6, 0, 0), jaw=10, lid=(66, 10), hr=(0, 0, -8)); out(p, B.seq(t, (0, idleq(0.)), (.22, pat, 'out'), (.52, pat), (.78, kiss), (.90, kiss), (1.06, blow, 'out'), (1.24, blow), (1.5, idleq(0.)))); p.squash('hive', 1 - .16 * (bump(t, .24, .36) + bump(t, .38, .50)))


f.clip('taunt', 1.5, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # back of the hand to the brow, a sigh, and the dress is empty but for the hair
    sw = B(D0, hip=(0, -.02, -.04), hr=(-6, 0, 8), cr=(-16, 0, 8), dr=(-22, 0, 14), r=V3(.10, 1.60, .20), pr=(1, .2, 0), wr=(0, 0, 90), l=V3(-.44, .92, -.1), pl=(-1, 0, -.5), jaw=16, lid=(70, 70)); k = ramp(t, .46, .92) ** 1.4; q = B.seq(t, (0, idleq(0.)), (.24, sw, 'out'), (.44, B(sw, dr=(-26, 0, 20), hr=(-8, 0, 12)))); q['hip'] = tuple(V3(*q['hip']) + (0, -.78 * k, 0)); q['l'] = q['l'] - (0, .78 * k, 0); q['r'] = q['r'] - (0, .80 * k, 0); out(p, q, 1 - k, 1 - ramp(t, .44, .5)); flat(p, k * 1.15, t > .5); s = max(.01, 1 - ramp(t, .56, .88))
    [p.size(b, s) for b in ('armL', 'armR')]; c = 1 - .70 * ramp(t, .60, .92); p.size('chest', c)
    if t > .46: x0 = p.where('head'); put(p, 'head', V3(0, lerp(1.27, .08, ramp(t, .46, .96) ** 1.8), lerp(-.10, .02, k)), rot((lerp(-40, 14, ramp(t, .5, .96)), 0, 20 * (1 - ramp(t, .6, .96))))); p.size('head', 1 / c)
    p.squash('hive', 1 - .30 * bump(t, .94, 1.10)); p.rot('veil', 40 * k, 0, 0)


f.clip('die', 1.35, fn=die, events=dict(land=.94), follow=SW, floor=None)
f.hit('head', 'capsule', (.18, .72), (0, .26, -.01)); f.hit('chest', 'box', (.36, .34, .28), (0, .08, 0)); f.hit('hips', 'box', (.36, .34, .34), (0, -.08, 0)); f.hit('hem', 'box', (.72, .46, .72), (0, -.22, 0)); f.hit('foreL', 'capsule', (.08, .40), (-.02, -.10, .02)); f.hit('foreR', 'capsule', (.08, .40), (.02, -.10, .02)); f.hit('footL', 'sphere', .11, (0, -.04, .05)); f.hit('footR', 'sphere', .11, (0, -.04, .05))
f.point('hair', 'stub', (0, 1.450, -.285), model=True); f.point('mouth', 'jaw', (0, 1.365, .14), model=True); f.point('hold', 'chest', (0, 1.14, .30), model=True)

if __name__ == '__main__': f.main()
