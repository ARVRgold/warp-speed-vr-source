"""LOANSHARK: a banker who happens to be a shark. Pinstripe suit, acid waistcoat, gold teeth, a bowler that swims ahead of the fin. The carpet is his sea. Proud of: his interest rate. Hit: belly up, waistcoat first."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('loanshark', 'LOAN SHARK', 'Low interest. High appetite.', floor=3, size=3.0, radius=.8, height=1.7, tex=2048, pen=.0095, accent='#b8f52a', stats=dict(hp=760, speed=4.2), stride=0, outline=1.5, pitch=7, ground=False)
PV, HC = V3(0, .60, -.10), V3(0, .62, .46)                                                                                       # middle of the body, neck joint; the bind pose swims: nose +Z, belly down
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', PV); f.bone('front', 'body', (0, .60, .0)); f.bone('head', 'front', HC); f.bone('jaw', 'head', (0, .50, .56)); f.bone('tongue', 'jaw', (0, .47, .66)); f.bone('hat', 'head', (0, 1.045, .47))
f.bone('rear', 'body', (0, .62, -.52)); f.bone('tail0', 'rear', (0, .67, -.86)); f.bone('tail1', 'tail0', (0, .71, -1.14)); f.bone('fin', 'body', (0, 1.02, -.10)); f.bone('fin1', 'fin', (0, 1.32, -.24)); f.bone('square', 'fin', (.05, 1.27, -.10)); f.bone('coin', 'body', (0, .62, 0))
TI = [V3(0, .150, .390), V3(0, .085, .210), V3(0, .050, .030)]; f.bone('tie0', 'front', TI[0]); f.bone('tie1', 'tie0', TI[1]); f.bone('tie2', 'tie1', TI[2]); f.bone('watch', 'body', (.235, .150, -.33))
SH, EL, WR, FN = V3(.36, .56, .20), V3(.72, .44, .08), V3(.985, .36, -.03), V3(1.115, .325, -.075)
for s, n in ((1, 'L'), (-1, 'R')): m = V3(s, 1, 1); f.bone('arm' + n, 'front', SH * m); f.bone('fore' + n, 'arm' + n, EL * m); f.bone('hand' + n, 'fore' + n, WR * m); f.bone('fing' + n, 'hand' + n, FN * m); f.bone('brow' + n, 'head', V3(.17, 1.02, .97) * m)

SUIT, VEST = (V3(0, .62, -.08), V3(.46, .46, .66)), (V3(0, .57, -.10), V3(.35, .47, .57))


def belly(x, z, up=.0):
    """Height of the underside at (x, z)."""
    y = []
    for c, r in (SUIT, VEST): q = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2; y.append(c[1] - r[1] * np.sqrt(np.maximum(q, 0)))
    return np.minimum(*y) - up


# ---- the suit
S = Sculpt(res=.0170, zone='suit', bone='body'); S.add(ell(*SUIT)).add(cone((0, .63, -.30), (0, .665, -.80), .385, .235), .10).cut(box((0, .66, -1.02), (.6, .6, .24)), .012).cut(box((0, .62, .72), (.6, .6, .32)), .02, 'lapel').add(ell(*VEST), .008, 'vest')
W_ = lambda V: (lambda a, b: dict(front=a, rear=b, body=1 - a - b))(ss(-.22, .24, V[:, 2]), ss(-.36, -.72, V[:, 2]))            # noqa: E731
f.sculpt('torso', S, tris=1900, weights=W_)
f.add('bib', sheet(lambda u, v: (lambda z: (lambda x: np.c_[x, belly(x, z, .010), z])((2 * u - 1) * (.012 + .36 * (z + .07))))(.385 - .455 * v), 6, 9, .012), 'shirt', W_, line=.8, contact=.2)
S = Sculpt(res=.0130, zone='finsuit', bone='fin'); FO = [(.26, 1.00), (.10, 1.16), (-.08, 1.38), (-.30, 1.60), (-.40, 1.635), (-.36, 1.48), (-.355, 1.30), (-.42, 1.12), (-.50, 1.00)]                                                              # (z, y)
S.add(extrude((0, 0, 0), [(-z, y) for z, y in FO], .034, .022, (0, 90, 0))).add(ell((0, 1.05, -.12), (.10, .12, .36)), .06)
f.sculpt('fin', S, tris=620, weights=lambda V: (lambda k: dict(fin1=k, fin=1 - k))(ss(1.18, 1.46, V[:, 1])))
f.add('pocket', plate([(-.105, -.125), (.0, -.155), (.105, -.125), (.105, .0), (-.105, .0)], .026, .006, (.062, 1.255, -.115), R=rot((0, 90, 0))), 'pocket', 'fin', line=.9, contact=.5)
f.add('square', same([plate([(-.040, -.03), (.040, -.03), (.022, .07), (.0, .115)], .014, .003, (.064, 1.262, -.115 - x), R=rot((0, 90, 0)) @ rot((0, 0, d))) for x, d in ((-.052, 14), (.0, -3), (.052, -18))]), 'square', 'square', line=.8, contact=.4)
E = lambda v: .115 + .235 * np.sin(np.minimum(v * 1.15, 1) * np.pi / 2)                                                          # noqa: E731
def lapel(u, v): z = .375 - .80 * v; w = np.interp(v, (0, .28, .30, .46, .72, 1), (.150, .215, .130, .165, .070, .040)); x = E(v) + w * u; return np.c_[x, belly(x, z, .012 + .028 * np.sin(np.pi * np.clip(u, 0, 1)) * (1 - v)), z]                    # noqa: E302,E704
f.add('lapelL', sheet(lapel, 3, 13, .020), 'lapel', lambda V: (lambda k: dict(front=k, body=1 - k))(ss(-.22, .24, V[:, 2])), line=.9, contact=.5); f.mirror('lapelL')
f.add('hem', turned([(.232, -.030), (.262, -.034), (.282, .0), (.300, .060)], 22, edge=99).at((0, .664, -.775), (90, 0, 0)), 'lapel', 'rear', line=.8, contact=.5)
f.add('collar', turned([(.375, -.07), (.415, -.055), (.425, .02), (.405, .085), (.380, .080)], 24, edge=99).at((0, .62, .385), (90, 0, 0)), 'shirt', 'front', line=.9, contact=0)
f.add('wingL', plate([(.015, .06), (.235, .10), (.285, -.02), (.105, -.150)], .024, .006, (0, .158, .345), R=rot((-78, 0, 0)) @ rot((0, -22, 0))), 'shirt', 'front', line=.9, contact=.6); f.mirror('wingL')
f.add('knot', rounded((.115, .080, .095), .02, (8, 0, 0), (0, .118, .375), .8), 'tie', 'front', line=.9, contact=.4)
f.add('tie', pipe([(0, .110, .37), (0, .072, .22), (0, .036, .06), (0, .022, -.08), (0, .024, -.165)], [.036, .062, .080, .088, .006], 8, 11, flat=.24, up=(1, 0, 0), cap='flat'), 'tie', Chain(['tie0', 'tie1', 'tie2'], (0, .03, -.16), .8), line=.9, contact=.5)
f.add('buttons', same([turned([(0, -.012), (.030, -.012), (.034, .0), (.026, .012), (0, .008)], 10).at((0, belly(0, z), z), (180 + a, 0, 0)) for z, a in ((-.235, -18), (-.350, -30), (-.465, -46))]), 'gold', 'body', line=.7, contact=.4)
CP = [(0., -.350), (.06, -.405), (.13, -.425), (.20, -.395), (.235, -.33)]; f.add('chain', pipe([(x, belly(x, z, .012), z) for x, z in CP], .013, 5, 15), 'gold', 'body', line=.6, contact=.3)
f.add('watch', turned([(0, -.020), (.060, -.020), (.072, -.004), (.066, .016), (.050, .020), (0, .018)], 16).at((.235, belly(.235, -.33, .012), -.33), R=look((.52, -.80, -.26))), 'gold', 'watch', line=.8, contact=.4)
# ---- fish
S = Sculpt(res=.0140, zone='skin', bone='rear'); S.add(cone((0, .655, -.62), (0, .705, -1.16), .245, .080))
S.add(extrude((0, 0, 0), [(1.02, .70), (1.18, .84), (1.40, 1.16), (1.56, 1.38), (1.60, 1.34), (1.50, 1.06), (1.36, .78), (1.36, .66), (1.46, .46), (1.52, .28), (1.47, .26), (1.30, .42), (1.14, .58)], .026, .020, (0, 90, 0)), .05).add(extrude((0, 0, 0), [(.78, .86), (.86, 1.02), (.96, 1.08), (.98, .84)], .016, .012, (0, 90, 0)), .03)
f.sculpt('rear', S, tris=760, weights=lambda V: (lambda a, b: dict(rear=1 - a, tail0=a * (1 - b), tail1=a * b))(ss(-.70, -.98, V[:, 2]), ss(-1.0, -1.30, V[:, 2])))
S = Sculpt(res=.0130, zone='skin', bone='head'); S.add(ell(HC + (0, .01, .0), (.385, .400, .360))).add(cone((0, .74, .62), (0, .755, 1.12), .315, .185), .10).add(ell((0, .775, 1.25), (.165, .120, .190)), .06).add(ell((0, .640, .87), (.375, .165, .410)), .08)
for s in (-1, 1): S.cut(ell((s * .075, .820, 1.40), (.030, .020, .045), (0, s * 25, 0)), .012, 'maw')
S.cut(box((0, .270, 1.02), (.60, .290, .46), .03), .008, 'maw').cut(ell((0, .545, .86), (.265, .085, .300)), .015, 'maw')
f.sculpt('head', S, tris=1650, weights='head', dens=1.2, contact=.2)
S = Sculpt(res=.0120, zone='skin', bone='jaw'); S.add(ell((0, .500, .815), (.315, .175, .385))).cut(box((0, .80, .8), (.6, .275, .6), .0), .012, 'maw').cut(ell((0, .540, .830), (.235, .115, .290)), .012, 'maw'); f.sculpt('jaw', S, tris=760, weights='jaw', dens=1.1)
f.add('tongue', pipe([(0, .455, .62), (0, .478, .78), (0, .492, .95), (0, .490, 1.04)], [.115, .135, .120, .070], 9, 6, flat=.40, up=(1, 0, 0)), 'tongue', 'tongue', line=.7, contact=.3)
A1 = np.radians(np.linspace(-108, 108, 15)); A2 = np.radians(np.linspace(-100, 100, 12)); up = lambda a, r=.95: V3(.352 * r * np.sin(a), .575, .87 + .385 * r * np.cos(a)); lo = lambda a, r=.90: V3(.300 * r * np.sin(a), .505, .815 + .365 * r * np.cos(a))                                                       # noqa: E731
TT = [horn(up(a), up(a, .97) + (0, -.112 - .022 * np.cos(a), .012), .052, (0, 0, 0), 5, 3, .55, .85, up=(np.cos(a), 0, -np.sin(a))) for a in A1]; TB = [horn(lo(a), lo(a, .97) + (0, .086, 0), .044, (0, 0, 0), 5, 3, .55, .85, up=(np.cos(a), 0, -np.sin(a))) for a in A2]
f.add('teethU', same([q for i, q in enumerate(TT) if i not in (5, 9, 10)]), 'tooth', 'head', line=.6, contact=0, dens=1.1); f.add('goldU', same([TT[i] for i in (5, 9, 10)]), 'goldt', 'head', line=.6, contact=0, dens=1.1); f.add('teethL', same([q for i, q in enumerate(TB) if i not in (4, 8)]), 'tooth', 'jaw', line=.6, contact=0, dens=1.1); f.add('goldL', same([TB[i] for i in (4, 8)]), 'goldt', 'jaw', line=.6, contact=0, dens=1.1)
EY = V3(.168, .940, .850); f.eye('eyeL', tuple(EY), .128, 'head', deg=(-4, 10, 0), flat=.82, white='#fff6d0', iris='#ff8a1f', irisr=.58, pupil=.40, lid='#8a5ae0', lidopen=34, lidtilt=16, n=14)
f.add('browL', pipe([(.040, .955, 1.000), (.140, 1.010, .995), (.250, 1.062, .945), (.315, 1.085, .880)], [.034, .042, .034, .016], 7, 6, flat=.7), 'brow', 'browL', line=.9, contact=.2); f.mirror('browL')
f.bone('mono', 'head', EY * (-1, 1, 1)); RM = rot((-6, -13, 0)); f.add('mono', merge(pipe([RM @ V3(np.cos(a) * .146, np.sin(a) * .146, .062) + EY * (-1, 1, 1) for a in np.arange(18) / 18 * TAU], .017, 6, 18, closed=True), pipe([RM @ V3(-.146, -.02, .062) + EY * (-1, 1, 1), EY * (-1, 1, 1) + (-.205, -.12, .02), EY * (-1, 1, 1) + (-.235, -.27, -.07), EY * (-1, 1, 1) + (-.225, -.39, -.20)], .009, 4, 9)), 'gold', 'mono', line=.6, contact=.2)
f.add('hat', turned([(0, .006), (.165, .0), (.235, .010), (.272, .046), (.262, .058), (.222, .030), (.178, .026), (.180, .060), (.182, .085), (.176, .150), (.140, .205), (.075, .232), (0, .238)], 22, edge=60, zones=['hat', 'hat', 'hat', 'hat', 'hat', 'hat', 'band', 'band', 'hat', 'hat', 'hat', 'hat']).at((0, 1.045, .47), (-15, 0, 0), scale=(1, 1, 1.12)), 'hat', 'hat', line=1., contact=0)
# ---- arms: sleeves, white cuffs, gold links, fins with fingers
f.add('sleeveL', pipe([SH + (-.10, .03, .02), SH + (.06, -.01, 0), (SH + EL) / 2, EL, EL * .5 + WR * .5, WR + (-.045, .010, .014)], [.150, .158, .140, .125, .122, .130], 11, 10, cap='flat'), 'sleeve', Chain(['armL', 'foreL'], tuple(WR), .5), line=1., contact=0)
AX = (FN - WR) / np.linalg.norm(FN - WR); f.add('cuffL', turned([(.090, -.05), (.112, -.045), (.124, .010), (.122, .055), (.100, .058)], 14, edge=99).at(WR + AX * -.020, R=look(AX)), 'shirt', 'handL', line=.8, contact=.4); f.add('linkL', turned([(0, -.012), (.026, -.012), (.030, .004), (.018, .014), (0, .014)], 8).at(WR + AX * .0 + (.03, .0, .128), (90, 0, 0)), 'gold', 'handL', line=.6, contact=.2)
S = Sculpt(res=.0100, zone='skin', bone='handL'); S.add(ell(WR + AX * .105, (.115, .052, .108), (0, 0, -16)))
for z, L, w in ((-.075, .175, -.075), (.0, .205, -.012), (.072, .180, .058)): a = WR + AX * .150 + (0, 0, z); S.add(cone(a, a + AX * L * .55 + (0, 0, w * .5), .046, .043), .020).add(cone(a + AX * L * .55 + (0, 0, w * .5), a + AX * L + (0, -.022, w), .043, .026), .012)
S.add(cone(WR + AX * .060 + (0, 0, .070), WR + AX * .125 + (0, -.015, .190), .044, .030), .020); f.sculpt('handL', S, tris=430, weights=lambda V: (lambda k: dict(fingL=k, handL=1 - k))(ss(.120, .175, (V - WR) @ AX)), dens=1.1)
f.mirror('sleeveL', 'cuffL', 'linkL', 'handL'); f.add('ring', ring(FN * (-1, 1, 1) + AX * (-1, 1, 1) * .062 + (0, .0, -.006), .050, .014, 12, 5, (0, 0, 90 - 16)), 'gold', 'fingR', line=.6, contact=.2)
f.add('coin', turned([(0, -.018), (.105, -.018), (.128, -.012), (.128, .012), (.105, .018), (0, .018)], 16).at((0, .62, 0), (90, 0, 0)), 'coin', 'coin', line=.7, contact=0)

f.coat('suit', '#5f38d2', shade='#3f22a0', hi='#8f6cff', dots=.6, solid=.35, scuff=0, grime=0, ao=.6); f.coat('finsuit', '#5a34c8', shade='#2a1470', hi='#8f6cff', dots=.7, scuff=0, grime=0, ao=.5); f.coat('sleeve', '#5f38d2', shade='#3f22a0', hi='#8f6cff', dots=.6, solid=.35, scuff=0, grime=0, ao=.6); f.coat('pocket', '#5a34c8', shade='#2a1470', hi='#8f6cff', scuff=0, grime=0, ao=.4)
f.coat('lapel', '#2c1470', shade='#1d0c4a', hi='#6c4ae0', shine=.15, scuff=0, grime=0, ao=.5); f.coat('vest', '#c2ff30', shade='#86cf2a', hi='#f2ffb0', dots=.6, solid=.25, scuff=0, grime=0, ao=.6); f.coat('shirt', '#ffffff', shade='#c9bdf2', dots=.6, solid=.25, scuff=0, grime=0, ao=.5); f.coat('tie', '#ff7a1f', shade='#e04a2a', hi='#ffc07a', shine=.5, dots=.6, solid=.2, scuff=0, grime=0, ao=.4); f.coat('square', '#ff7a1f', shade='#e04a2a', hi='#ff9a3f', light=0, dots=.3, solid=.1, scuff=0, grime=0, ao=.3)
f.coat('gold', '#ffc21f', shade='#a8481f', hi='#fff6b0', shine=1., dots=0, solid=0, light=0, scuff=0, grime=0, ao=.3); f.coat('goldt', '#ffc21f', shade='#d0702a', hi='#fff6b0', shine=1., dots=.4, light=.4, scuff=0, grime=0, ao=.05, glow=.12); f.coat('coin', '#ffd23f', shade='#e08a1f', hi='#fff6b0', shine=.8, dots=.3, solid=0, scuff=0, grime=0, ao=0, glow=.35); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.4, dots=.5, light=0, scuff=0, grime=0, ao=.08, glow=.12)
f.coat('skin', '#c39cff', shade='#7a4fd0', hi='#f0e2ff', shine=.6, dots=.8, scuff=0, grime=0, ao=.7); f.coat('maw', '#8a1258', shade='#420736', light=0, scuff=0, grime=0, ao=.5, glow=.2); f.coat('tongue', '#ff4f9a', shade='#a01a78', hi='#ffc0dc', shine=.8, scuff=0, grime=0, ao=.3, glow=.1); f.coat('brow', '#2a1166', shade='#160834', hi='#6a4bd0', scuff=0, grime=0)
f.coat('hat', '#2c1470', shade='#150632', hi='#7a5cf0', shine=.5, scuff=0, grime=0, ao=.5); f.coat('band', ACID, shade='#4f9a2a', scuff=0, grime=0, ao=.3)
STR = '#c9b4ff'


@f.under
def cloth(t):
    x, y, z = t.P.T; q = t.at('suit'); t.fill(q * t.bands(np.arctan2(x, y - .63) * .42 + .001, .092, .15), STR)
    d = t.at('finsuit'); t.fill(d * t.bands(z + .52 * (y - 1.02), .066, .17), STR); k = t.at('pocket') * (np.abs(t.N[:, 0]) > .4); t.fill(k * t.bands(z + .52 * (y - 1.02), .066, .17), STR); t.fill(t.at('pocket') * t.edge(np.abs(y - 1.243) - .010), '#2c1470')
    s = t.at('sleeve'); a = np.mod(t.st[:, 1] * 9, 1); t.fill(s * np.clip(.5 + (.085 - np.abs(a - .5)) * 9, 0, 1), STR)
    v = t.at('vest'); w = v; dd = np.minimum(np.abs(np.mod((x + z) / .095, 1) - .5), np.abs(np.mod((x - z) / .095, 1) - .5)); t.fill(w * np.clip(.5 + (.045 - dd) * 14, 0, 1), '#8fce1e')
    h = t.at('skin') * ((z > .2) * (np.abs(x) < .5)); cut = .600 + .018 * np.sin(z * 26) + .03 * (z - .8); t.fill(h * t.edge(y - cut), '#f7ecff'); r = t.at('skin') * (z < -.5); t.fill(r * t.edge(y - .610 - .012 * np.sin(z * 30)) * (z > -1.25), '#f7ecff'); t.fill(r * t.edge(-(y - 1.20 + .1 * np.sin(z * 40) * .3)), '#8a5ae0')
    g = t.at('tie'); t.fill(g * t.bands(z + x * .9, .115, .34), '#ffd23f')


@f.over
def drawings(t):
    chrome(t, t.at('gold'), sky='#fffbd0', mid='#ffc62a', horizon='#7a2f1a', ground='#ffa21f', deep='#a8481f'); x, y, z = t.P.T
    for s in (-1, 1):
        for i, zz in enumerate((.60, .655, .71)): t.stroke([(s * .39, .80 - .02 * i, zz - .02), (s * .40, .72 - .02 * i, zz), (s * .39, .64 - .01 * i, zz - .015)], .0085, '#4a2494', on='skin', depth=4)                                 # gills
        t.stroke([(s * .10, .885, 1.02), (s * .13, .84, 1.13), (s * .15, .80, 1.24)], .006, '#8a5ae0', on='skin', depth=4)
    for zz in (.985, 1.045): t.stroke([(-.085, .952 - (zz - .98) * .3, zz), (0, .965 - (zz - .98) * .3, zz + .02), (.085, .952 - (zz - .98) * .3, zz)], .0065, '#7a4fd0', on='skin', depth=4)                                      # wrinkled nose
    t.decal((.235, belly(.235, -.33, .02), -.33), (.52, -.80, -.26), .125, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 40)), '#ffffff'), [cv.put(cv.mask(ellipse((np.cos(a) * 31, np.sin(a) * 31), 3.6)), '#2c1470') for a in np.arange(12) / 12 * TAU], cv.put(cv.mask(path([(-3, 0), (0, 27), (3, 0)], True)), '#2c1470'), cv.put(cv.mask(path([(0, -3), (19, 6), (0, 3)], True)), '#ff4f9a')), up=(0, 0, 1), on='gold', depth=.05)
    m = t.at('coin'); rr = np.hypot(x, y - .62); t.fill(m * t.edge(np.abs(rr - .088) - .006), '#b8641a'); [t.decal((0, .62, zz), (0, 0, zz), .13, lambda cv: cv.put(cv.mask(star((0, 0), 17, 40, 5, deg=90, jitter=0)), '#b8641a'), on='coin', depth=.03) for zz in (-.018, .018)]
    c = t.at('hat'); t.fill(c * t.edge(np.hypot((x + .07) / .05, (y - 1.19) / .035, (z - .60) * 0) * .05 - .05) * (z > .55), '#7a5cf0')


# ---- moves. Under the carpet only the fin, the tip of the tail and the bowler can be seen
SW = [(['tie0', 'tie1', 'tie2'], 2.0, .25), ('square', 3.0, .25, .8)]
YU, YD = -1.17, -1.60; HF, HB = V3(0, .012, .92), V3(.86, .012, .62)                                                              # how deep he swims, how deep he waits; where the hat swims, where it lies when he is belly up


def lying(rx=0., ry=0., rz=0.): return rot((0, ry, 0)) @ rot((rx, 0, 0)) @ rot((0, 0, rz))                                      # noqa: E302,E704


def arms(p, l, r, pl=(1, -.3, -.4), pr=(-1, -.3, -.4), wl=(0, 0, 0), wr=(0, 0, 0)):
    """Hands at places given from the shoulders, in the world."""
    for n, a, q, w in (('L', l, pl, wl), ('R', r, pr, wr)): p.rot('hand' + n, *w); p.ik('arm' + n, 'fore' + n, 'hand' + n, p.where('arm' + n) + V3(*a), V3(*q), flat=False)
    return p


def tuck(p): p.rot('armL', 0, 40, -34); p.rot('armR', 0, -40, 34); return p                                                       # noqa: E302,E704


def under(p, u, a=1., n=1):
    s, c = wave(u, n), wave(u, n, .25); p.turn('body', lying(0, 5 * a * s, 4 * a * c)); p.move('body', y=YU + .02 * wave(u, 2 * n), x=.03 * a * s); p.rot('rear', 0, -10 * a * c); p.rot('tail0', 0, -16 * a * wave(u, n, .12)); p.rot('tail1', 0, -20 * a * s); p.move('fin', y=.14); p.rot('fin1', 0, 5 * a * s, 6 * a * c); p.rot('square', 0, 8 * wave(u, 2 * n), 0); return tuck(p)


def hatat(p, at, M=(0, 0, 0), k=1.):
    """The hat by itself: at a place in the world (k = 0: on the head)."""
    if k <= 0: return p
    w = p.where('hat'); return put(p, 'hat', at=lerp(w, at, k), M=M)


def upright(p, rx=-82., y=0., z=0., bend=8., head=66., jaw=8.): p.turn('body', lying(rx)); p.move('body', y=y, z=z); p.rot('front', bend); p.rot('head', head); p.rot('jaw', jaw); return p                                                        # noqa: E302,E704


def clip(name, sec, fn, coin=False, **kw):
    def g(p, t, u):
        if not coin: gone(p, 'coin')
        fn(p, t, u)
    kw.setdefault('floor', None); f.clip(name, sec, fn=g, **kw)


def fin(p, t, u): under(p, u); hatat(p, HF + (.03 * wave(u, 1, .2), .012 + .012 * wave(u, 2), 0), (4 * wave(u, 1, .1), 0, 5 * wave(u, 1, .4)))                      # noqa: E302,E704


def move(p, t, u): under(p, u, 1.5); hatat(p, HF + (.05 * wave(u, 1, .2), .016 + .016 * wave(u, 2), .04), (6 + 5 * wave(u, 2), 0, 8 * wave(u, 1, .4)))                # noqa: E302,E704


clip('fin', 1.4, fin, loop=True, follow=[SW[1]]); clip('move', .8, move, loop=True, follow=[SW[1]])


def gent(p, u=0., k=1.):                                                                                                       # up to the waist out of the carpet: one hand on the lapel, one on the monocle
    b = wave(u); upright(p, -82 + 1.5 * b, .012 * wave(u, 2), 0, 8, 66 - 2 * b, 7 + 3 * wave(u, 2)); p.rot('front', 0, 0, 3 * wave(u, 1, .2)); g = bump(u, .45, .95)
    arms(p, (-.02, -.26, .42), lerp((-.30, -.34, .22), (.02, .22, .52), g), pl=(1, -.5, -.2), pr=(-1, -.6, 0), wl=(-30, 40, 0), wr=(-20, -20, 0)); p.rot('head', 0, 0, 6 * g); p.rot('browR', 0, 0, -8 * g); p.rot('hat', 0, 0, 4 * b); p.rot('rear', 0, 6 * b); return p


clip('idle', 2.4, lambda p, t, u: gent(p, u), loop=True, follow=SW)


def surface(p, t, a, b, over=.0, hat=True):
    """From swimming to standing between a and b: dips first, then comes up."""
    k = key(t, (a, 0), (b, 1, 'back')); return k


def rise(p, t, u):
    if t < .10: under(p, 0); p.move('body', y=-.8 * t / .10); hatat(p, HF); return
    k = key(t, (.10, 0), (.46, 1, 'back')); gent(p, 0); p.move('body', y=-2.0 * (1 - k)); hatat(p, HF + (0, .5 * bump(t, .08, .5), 0), (0, 360 * k, 0), 1 - ramp(t, .12, .50))


clip('rise', .60, rise, follow=SW)


def spawn(p, t, u):                                                                                                            # the fin, then out of the carpet like a cork, then the hat
    if t < .12: under(p, 0); p.move('body', y=-.8 * t / .12); hatat(p, HF); return
    y = key(t, (.12, -2.0), (.34, .42, 'out'), (.58, -.10, 'in'), (.76, 0)); gent(p, 0); p.move('body', y=y); o = bump(t, .16, .62); arms(p, lerp((-.02, -.26, .42), (.46, .36, .10), o), lerp((-.30, -.34, .22), (-.46, .36, .10), o), pl=(1, -.5, -.2), pr=(-1, -.6, 0), wl=(-30, 40, 0), wr=(-20, -20, 0)); p.rot('jaw', 40 * o + 10 * bump(t, .76, .95)); w = p.where('hat'); k = ramp(t, .12, .80)
    if t < .80: hatat(p, lerp(HF, w, k) + (0, 1.15 * 4 * k * (1 - k), 0), (0, 720 * k, 0))
    p.rot('head', 8 * bump(t, .78, .95))


clip('spawn', 1.0, spawn, events=[(.12, 'open'), (.58, 'land'), (.80, 'clack')], follow=SW)


def hurt(p, t, u): k = hit(u); gent(p, 0); p.rot('front', -14 * k, 0, 8 * k); p.rot('head', -14 * k, 12 * k); p.rot('jaw', 26 * k); p.move('hat', y=.10 * k); p.rot('hat', -14 * k, 0, 10 * k); p.rot('rear', 12 * k); p.move('mono', z=.05 * k); p.rot('fin1', 0, 0, 16 * k)                            # noqa: E302,E704


clip('hurt', .25, hurt)


def stun(p, t, u):
    a, b = np.cos(TAU * u), np.sin(TAU * u); upright(p, -80 + 9 * b, -.04, 0, 6 + 6 * b, 60 + 8 * a, 26 + 5 * wave(u, 2)); p.rot('front', 0, 0, 13 * a); p.rot('head', 0, 0, 14 * b); p.rot('tongue', -4); p.size('tongue', 1, 1, 1.45); spin_eyes(p, u, 20, 1); p.rot('lidL', 16); p.rot('lidR', -14); p.rot('browL', 0, 0, 16); p.rot('browR', 0, 0, -16)
    p.move('hat', y=.03 + .02 * wave(u, 2)); p.rot('hat', 9 * a, 360 * u, 9 * b); arms(p, (.24 + .05 * a, -.50, .14 + .10 * b), (-.24 + .05 * a, -.50, .14 - .10 * b), wl=(0, 0, -30), wr=(0, 0, 30)); p.move('mono', y=-.02, x=-.03)


clip('stun', 1.5, stun, loop=True, follow=SW)


def taunt(p, t, u):                                                                                                            # flips a coin, catches it with his teeth, bites: real
    gent(p, 0); a = key(t, (0, 0), (.16, 1, 'back'), (.80, 1), (1.05, 0)); fl = key(t, (.16, 0), (.26, -1, 'in'), (.34, .8, 'out'), (.60, 0)); g = key(t, (.40, 0), (.62, 1), (.80, 1), (.84, 0, 'in'), (1.25, 0))
    p.rot('head', -30 * g + 8 * bump(t, .80, 1.0), 0, 0); p.rot('jaw', 46 * g); arms(p, (-.02, -.26, .42), lerp((-.30, -.34, .22), V3(-.10, -.06 + .16 * fl, .54), a), pl=(1, -.5, -.2), pr=(-1, -.6, 0), wl=(-30, 40, 0), wr=(-60 * a - 20 * (1 - a), -20, 0)); H = p.where('fingR') + (0, .09, .02); M = p.where('tongue', (0, .56, .98)); k = float(np.clip((t - .32) / .48, 0, 1))
    if t < .81: put(p, 'coin', at=lerp(H, M, k) + (0, .75 * 4 * k * (1 - k), 0), M=(70 + 1080 * k, 0, 0))
    else: gone(p, 'coin')
    p.rot('browL', 0, 0, -8 * a); p.rot('browR', 0, 0, 8 * a); p.move('hat', y=.03 * bump(t, .80, .95))


clip('taunt', 1.25, taunt, coin=True, events=[(.32, 'coin'), (.81, 'clack')], follow=SW)


# breach: the fin shivers, he dives, a ring of teeth comes up around your shoes
def deep(p, k=1., s=0.): p.turn('body', lying(-90, 0, 2 * s)); p.move('body', y=YD, z=.02); p.rot('front', -6 * k); p.rot('head', -30 * k); p.rot('jaw', 66 * k); p.rot('tongue', -10 * k); return arms(p, (.20, -.52, -.20), (-.20, -.52, -.20))                                       # noqa: E302,E704


def tell_breach(p, t, u):
    if t < .30:
        s = np.sin(t * TAU * 14) * ramp(t, 0, .06); k = key(t, (0, 0), (.08, -.12, 'out'), (.30, 1, 'in')); under(p, 0); p.rot('fin1', 0, 0, 14 * s); p.rot('fin', -30 * max(k, 0)); p.move('body', y=-.75 * max(k, 0)); p.move('fin', y=.8 * max(-k, 0)); hatat(p, HF + (0, .30 * bump(t, .0, .24) - .50 * ramp(t, .20, .30), 0), (0, 300 * t, 14 * s)); return
    k = key(t, (.30, 0), (.52, 1, 'back'), (.80, 1)); deep(p, k, tremble(t, .50, .58, .80)); p.move('body', y=-.60 * (1 - k)); hatat(p, (0, -.5, .2))


def belly_up(p, u, a=1.):
    """On his back on the carpet, waistcoat to the ceiling, gasping."""
    s, c = wave(u) * a, wave(u, 1, .25) * a; p.turn('body', lying(-3 + 5 * s, 7 * c, 180 + 9 * c)); p.move('body', y=-.115 + .055 * max(wave(u, 2), 0) * a); p.rot('fin', 0, 0, 84); p.rot('front', 9 * s); p.rot('head', -10 + 12 * s, 6 * c); p.rot('rear', -8 + 16 * wave(u, 1, .1) * a); p.rot('tail0', 22 * wave(u, 1, .0) * a); p.rot('tail1', 26 * wave(u, 1, -.1) * a); p.rot('jaw', 30 + 16 * wave(u, 2) * a); p.rot('tongue', -10); p.size('tongue', 1, 1, 1.15)
    arms(p, (-.42 + .10 * s, .34 + .10 * c, .06 + .14 * c), (.42 + .10 * s, .34 - .10 * c, .06 - .14 * c), pl=(-1, .2, -.2), pr=(1, .2, -.2), wl=(0, 40 * s, 0), wr=(0, 40 * s, 0)); p.rot('browL', 0, 0, 22); p.rot('browR', 0, 0, -22); p.rot('lidL', -14); p.rot('lidR', -14); return p


def beached(p, t, u): belly_up(p, u); hatat(p, HB, (0, 24, 0))                                                                 # noqa: E302,E704


def do_breach(p, t, u):                                                                                                        # the game carries him 2.6 m forward over 1.5 m of air
    k = key(t, (0, 0), (.14, 1, 'out')); j = key(t, (0, 66), (.09, 78), (.13, -4, 'in'), (.34, -4), (.60, 30)); q = key(t, (.34, 0), (.68, 1)); y = lerp(YD, -.30, k); y = lerp(y, -.115, ramp(t, .14, .62)); rx = key(t, (0, -90), (.14, -84), (.40, -14, 'ease'), (.60, 20, 'ease'), (.70, -3)); belly_up(p, 0); p.c[p.sk.i('body'), 3:6] = 0; p.D[p.sk.i('body')] = None
    p.turn('body', lying(rx, 0, 180 * q)); p.move('body', y=y, z=.02); w = 1 - q; p.rot('front', -6 * w); p.rot('head', (-20 + 24 * k) * w); p.rot('jaw', j - 30); p.rot('fin', 0, 0, -84 * w); p.rot('rear', 26 * bump(t, .05, .45)); p.rot('tail1', 30 * bump(t, .10, .5))
    a = ramp(t, .0, .12); arms(p, lerp((-.42, .34, .06), (.20, -.52, -.20), w), lerp((.42, .34, .06), (-.20, -.52, -.20), w), pl=lerp((-1, .2, -.2), (1, -.3, -.4), w), pr=lerp((1, .2, -.2), (-1, -.3, -.4), w)); h = ramp(t, .06, .70); hatat(p, lerp((0, -.5, .2), HB, h) + (0, 1.2 * 4 * h * (1 - h), 0), (0, 24 - 720 * (1 - h), 0))


clip('tell_breach', .80, tell_breach, follow=[SW[0]]); clip('do_breach', .75, do_breach, events=[(.12, 'strike'), (.70, 'land')], follow=[SW[0]]); clip('beached', 1.0, beached, loop=True, follow=[SW[0]])


# chomp: comes up in front of you, leans back, opens; then the whole banker falls on you
def rear_up(p, k=1., s=0.): upright(p, -82 - 20 * k, .16 * k + .006 * s, -.16 * k, 8 - 10 * k, 66 - 32 * k, 8 + 52 * k); p.rot('front', 0, 0, 1.5 * s); p.rot('tongue', -8 * k); arms(p, lerp((-.02, -.26, .42), (.50, .36, .16), k), lerp((-.30, -.34, .22), (-.50, .36, .16), k), pl=(1, -.5, -.2), pr=(-1, -.6, 0), wl=lerp((-30, 40, 0), (-40, 0, 30), k), wr=lerp((-20, -20, 0), (-40, 0, -30), k)); p.rot('lidL', -10 * k); p.rot('lidR', -10 * k); return p                 # noqa: E302,E704


def tell_chomp(p, t, u):
    if t < .10: under(p, 0); p.move('body', y=-.8 * t / .10); hatat(p, HF); return
    k = key(t, (.10, 0), (.40, 1, 'back')); r = key(t, (.34, 0), (.68, 1, 'back')); rear_up(p, r, tremble(t, .66, .74, .95)); p.move('body', y=-2.0 * (1 - k)); hatat(p, HF + (0, .5 * bump(t, .08, .44), 0), (0, 360 * k, 0), 1 - ramp(t, .12, .44))


def do_chomp(p, t, u):
    q = key(t, (.46, 0), (.86, 1)); k = key(t, (0, 1), (.14, 0, 'in')); c = 1 - k; rx = lerp(-102, -14, c) + 11 * key(t, (.60, 0), (.9, 1)); z = -.16 * k + .82 * c * (1 - key(t, (.42, 0), (.88, 1))); y = .16 * k - .115 * c - .06 * bump(t, .10, .30) + .18 * bump(t, .46, .84)
    if t < .46: rear_up(p, 1); p.c[p.sk.i('body'), 3:6] = 0; p.turn('body', lying(rx)); p.move('body', y=y, z=z); s = np.sin(t * TAU * 8) * ramp(t, .14, .18) * (1 - ramp(t, .34, .44)); p.rot('front', 6 * c); p.rot('head', -30 * c, 9 * s, 0); p.rot('jaw', key(t, (0, 0), (.08, 8), (.14, -62, 'in'), (.46, -56))); arms(p, lerp((.34, -.30, .30), (.50, .36, .16), k), lerp((-.34, -.30, .30), (-.50, .36, .16), k), pl=(1, .5, -.2), pr=(-1, .5, -.2), wl=(-40 * k, 0, 30 * k), wr=(-40 * k, 0, -30 * k)); p.rot('fin1', 0, 0, 10 * s)
    else:
        w = 1 - q; belly_up(p, 0); p.c[p.sk.i('body'), 3:6] = 0; p.turn('body', lying(rx, 0, 180 * q)); p.move('body', y=y, z=z); p.rot('fin', 0, 0, -84 * w); p.rot('front', 4 * w); p.rot('head', 14 * w); p.rot('jaw', -26 * w); arms(p, lerp((-.42, .34, .06), (.34, -.30, .30), w), lerp((.42, .34, .06), (-.34, -.30, .30), w), pl=lerp((-1, .2, -.2), (1, .5, -.2), w), pr=lerp((1, .2, -.2), (-1, .5, -.2), w))
    if t > .16: h = ramp(t, .16, .80); hatat(p, lerp(p.where('hat'), HB, h) + (0, .5 * 4 * h * (1 - h), 0), (0, 24 - 360 * (1 - h), 0), min(1, (t - .16) / .06))


clip('tell_chomp', .95, tell_chomp, follow=SW); clip('do_chomp', 1.0, do_chomp, events=[(.14, 'strike'), (.84, 'land')], follow=[SW[0]])


def die(p, t, u):                                                                                                              # one last flop, then flat; the coin he took comes out again
    a = 1 - key(t, (0, 0), (.50, 1)); belly_up(p, 0, a); h = bump(t, .06, .48); p.move('body', y=.34 * h); p.rot('front', 24 * h - 6 * (1 - a)); p.rot('rear', 34 * h + 8 * (1 - a)); p.rot('tail0', 30 * h); c = key(t, (.48, 0), (.72, 1, 'out')); arms(p, lerp((-.42, .34, .06), (-.62, -.16, .14), c), lerp((.42, .34, .06), (.62, -.16, .14), c), pl=(-1, .4, -.2), pr=(1, .4, -.2)); p.rot('jaw', 24 * bump(t, .5, .95) + 6 * c); p.rot('tongue', -14 * c); p.size('tongue', 1, 1, 1 + .5 * c); p.rot('lidL', 14 + 40 * c); p.rot('lidR', 14 + 24 * c)
    p.size('body', 1 + .06 * c, 1 - .10 * c, 1); hatat(p, HB, (0, 24, 0)); k = float(np.clip((t - .62) / .46, 0, 1)); m = p.where('tongue', (0, .56, .95)); b = p.where('body', (.10, .10, .02)) + (0, .02, 0); q = lerp(m, b, k) + (0, .62 * 4 * k * (1 - k), 0)
    if t < .62: gone(p, 'coin')
    else: put(p, 'coin', at=q, M=(90 + 900 * (1 - k), 0, 0))


clip('die', 1.35, die, coin=True, events=[(.48, 'land'), (1.08, 'clack')], follow=[SW[0]])

f.hit('body', 'box', (.90, .86, .86), (0, .02, -.06)); f.hit('body', 'sphere', .36, (0, -.26, .10), 'weak', 'open'); f.hit('head', 'box', (.74, .62, 1.00), (0, .08, .36)); f.hit('jaw', 'box', (.60, .24, .74), (0, -.06, .26)); f.hit('tail0', 'box', (.26, .70, .80), (0, .06, -.20)); f.hit('fin', 'box', (.20, .62, .72), (0, .26, -.12)); f.hit('foreL', 'sphere', .30, inbone(f, 'foreL', EL + (.18, -.05, -.05))); f.hit('foreR', 'sphere', .30, inbone(f, 'foreR', (EL + (.18, -.05, -.05)) * (-1, 1, 1)))
f.point('mouth', 'head', (0, .54, 1.16), model=True); f.point('eyes', 'head', (0, .93, .93), model=True); f.point('fin', 'fin1', (0, 1.60, -.36), model=True)

if __name__ == '__main__': f.main()
