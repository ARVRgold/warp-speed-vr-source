"""SUPER NOVA's head, the same woman in three sizes: diva (6 m), red giant (26 m), white dwarf (60 cm). Not a foe.
Head units: the diva's meters, middle of the skull = 0; K = how many times as large, O = where the middle of the skull is."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f6 import *                                                                                                                 # noqa: F401,F403

SPIKES = ((0, 1.78, .30), (36, 1.30, .23), (72, 1.72, .29), (108, 1.24, .22), (144, 1.60, .27))                                     # a five-pointed star of fire: degrees from the top, length, thickness
EYE = dict(at=(-.232, .105, .392), r=.182, deg=(-3, -9, 0), flat=.84, open=27, tilt=9)
SKIN = {'nova': dict(skin=('#fff0c4', '#f07a7a', '#ffffff'), lips=('#f0186a', '#8a0a52', '#ffb0cc'), lid=('#8a4af0', '#3c1aa0', '#d8b8ff'), hair=('#ff8a1e', '#e0302a', '#ffe88a'), bands=('#ff8a1e', '#ffb82a', '#ffec6a', '#ff8a2a', '#ff2a7a'), iris='#ff7a1a', brow='#c81a8a', glow=.34, hglow=.92),
        'giant': dict(skin=('#ff5a34', '#980c40', '#ffd090'), lips=('#e8127e', '#7a0648', '#ffc0dc'), lid=('#a0106a', '#4a0440', '#ff9ac8'), lid2='#ffb42a', hair=('#e01a2e', '#7a0440', '#ffd070'), bands=('#b80c34', '#e0202a', '#ff4a1e', '#ff8a1e', '#ffe04a'), iris='#ffe23a', brow='#5a0648', glow=.42, hglow=.92),
        'dwarf': dict(skin=('#f0f6ff', '#8a8af0', '#ffffff'), lips=('#ff3a9a', '#a01a7a', '#ffc0e0'), lid=('#5ab8ff', '#2a5ad0', '#e0f8ff'), hair=('#8ae8ff', '#3a7aff', '#ffffff'), bands=('#ffffff', '#c8faff', '#6adcff', '#3a90ff', '#5a4af8'), iris='#ff4aa0', brow='#3a4ae0', glow=.60, hglow=1.)}


def bones(f, K, O, parent='chest', hair=True, neck=(0, -.50, -.06), cheeks=False):
    h = lambda x, y, z: V3(*O) + K * V3(x, y, z)                                                                                   # noqa: E731
    f.bone('head', parent, h(*neck)); f.bone('jaw', 'head', h(0, -.14, .06)); f.bone('lipU', 'head', h(0, -.19, .46)); f.bone('lipD', 'jaw', h(0, -.26, .44))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('brow' + q, 'head', h(s * .23, .36, .44)); f.bone('ear' + q, 'head', h(s * .575, -.16, .02)); cheeks and f.bone('cheek' + q, 'head', h(s * .20, -.075, .18))
    if hair:
        f.bone('hair0', 'head', h(0, .40, -.15))
        for s, q in ((-1, 'L'), (1, 'R')): f.bone('haira' + q, 'head', h(s * .36, .30, -.15)); f.bone('hairb' + q, 'head', h(s * .36, -.05, -.18))
    return h


def head(f, K, O, tris=3000, lashes=7, n=16, spikes=(9, 9), hairtris=700, teethn=8, look='nova', fringe=True, ears=True, S0=None, ms=1., star=SPIKES, extra=(), cheeks=False, soft=.038, throat=1.):
    """Skull, face, eyes, lids with lashes, brows, teeth, tongue, flame hair, earrings."""
    h = lambda x, y, z: V3(*O) + K * V3(x, y, z); v = lambda *q: tuple(K * x for x in q)                                           # noqa: E731
    mm = lambda x, y, z: h(x * ms, -.23 + (y + .23) * ms, z - x * x * (ms * ms - 1) * .9); mr = ms ** .7                                 # noqa: E731   the mouth, ms times as wide
    S = Sculpt(res=.0205 * K if S0 is None else S0, zone='skin', bone='head')
    S.add(ell(h(0, .07, 0), v(.545, .585, .515))).pair(ell(h(-.275, -.075, .275), v(.200, .135, .185)), .11 * K, 'skin', 'cheekL' if cheeks else 'head').add(ell(h(0, -.18, .27), v(.235, .16, .235)), .09 * K, 'skin', 'head').add(ell(h(0, -.325, .15), v(.285, .15, .265)), .08 * K, 'skin', 'jaw').add(ell(h(0, -.450, .305), v(.098, .085, .098)), .10 * K, 'skin', 'jaw')
    S.add(cone(h(0, .12, .470), h(0, -.030, .612), .034 * K, .040 * K), .05 * K, 'skin', 'head').add(ell(h(0, -.026, .632), v(.040, .036, .040)), .02 * K, 'skin', 'head').pair(ell(h(-.036, -.048, .585), v(.025, .020, .034)), .018 * K, 'skin', 'head')
    S.pair(ell(h(-.24, .245, .385), v(.19, .075, .10)), .07 * K, 'skin', 'head')
    U = [mm(-.190, -.226, .455), mm(-.120, -.196, .515), mm(-.045, -.168, .548), mm(0, -.182, .552), mm(.045, -.168, .548), mm(.120, -.196, .515), mm(.190, -.226, .455)]; D = [mm(-.182, -.232, .455), mm(-.100, -.272, .515), mm(0, -.290, .540), mm(.100, -.272, .515), mm(.182, -.232, .455)]
    S.cut(ell(mm(0, -.232, .44), v(.158 * ms, .040 * ms, .34)), .02 * K, 'maw', 'head')
    S.add(tube(U, [K * mr * r for r in (.010, .026, .034, .027, .034, .026, .010)], 18), .012 * K, 'lips', 'lipU').add(tube(D, [K * mr * r for r in (.010, .036, .048, .036, .010)], 18), .012 * K, 'lips', 'lipD')
    S.cut(ell(mm(0, -.228, .54), v(.130 * ms, .011, .20)), .008 * K, 'maw', 'head')
    f.sculpt('skull', S, tris=tris, weights=Soft(soft * K), contact=.35, dens=1.55, wobble=.06)
    f.add('teeth', teeth([mm(-.120, -.186, .420), mm(-.065, -.180, .470), mm(0, -.180, .488), mm(.065, -.180, .470), mm(.120, -.186, .420)], teethn, .050 * mr * K, (0, -1, .05), .021 * ms * K, jitter=.04, sharp=False, k=6, flat=.5, shrink=.25), 'tooth', 'head', line=.4, contact=0)
    f.add('teethD', teeth([mm(-.105, -.275, .400), mm(-.058, -.282, .445), mm(0, -.284, .460), mm(.058, -.282, .445), mm(.105, -.275, .400)], teethn - 1, .036 * mr * K, (0, 1, .05), .018 * ms * K, jitter=.04, sharp=False, k=5, flat=.5, shrink=.25), 'tooth', 'jaw', line=.4, contact=0)
    f.add('tongue', globe(mm(0, -.285, .310), v(.090 * ms, .036, .150), 10, 6, (10, 0, 0)), 'tongue', 'jaw', line=.5, contact=0); f.add('throat', globe(mm(0, -.215, .20), v(.085 * throat, .085 * throat, .03), 9 if throat == 1 else 12, 5), 'throat', 'head', line=.3, contact=0)
    c = SKIN[look]; E = EYE; at = h(*E['at']); r = E['r'] * K
    f.eye('eyeL', at, r, 'head', deg=E['deg'], flat=E['flat'], white='#fffdf4', iris=c['iris'], pupil=.30, irisr=.62, lid=c['lid'][0], lidopen=E['open'], lidtilt=E['tilt'], glow=.85, n=n, dens=1.9); deepen(f, 1.035, 'lidL')
    M = rot(E['deg']) @ rot((0, 0, E['tilt'])); op = np.radians(E['open'] - 3); La = []
    for i, a in enumerate(np.radians(np.linspace(-78, 58, lashes))):                                                              # outer lashes (toward -x) are the longest
        w = 1 - i / max(lashes - 1, 1); d = V3(np.sin(a), np.sin(op) * np.cos(a), np.cos(op) * np.cos(a) * E['flat']); o = V3(np.sin(a) * 1.0 - .18, .55 + .25 * np.cos(a), np.cos(a) * .85); o /= np.linalg.norm(o); b = at + M @ d * r * 1.12; La.append(horn(b, b + M @ o * r * (.42 + .52 * w), r * .085, M @ V3(-.02, .10, 0) * r, 5, 4, .55))
    f.add('lashL', same(La), 'lash', 'lidL', line=.3, contact=0); f.mirror('lashL')
    f.add('browL', pipe([h(-.440, .290, .335), h(-.375, .405, .400), h(-.250, .448, .455), h(-.095, .372, .508)], [K * q for q in (.005, .016, .024, .017)], 6, 9, flat=.75), 'brow', 'browL', line=.4, contact=.2); f.mirror('browL')
    # ---- the hair
    H = Sculpt(res=.036 * K, zone='hair', bone='head'); H.add(ell(h(0, .20, -.135), v(.655, .600, .555))).add(ell(h(0, -.16, -.24), v(.52, .42, .36)), .12 * K); f.sculpt('hairball', H, tris=hairtris, weights='head', contact=0, dens=.8, wobble=.25, line=0)
    def spike(a, L, r, bend, back):                                                                                              # noqa: E301,E306
        a = np.radians(a); d = V3(-np.sin(a), np.cos(a), -.10 - back); e = V3(-np.cos(a), -np.sin(a), 0); b = V3(0, .12, -.17); u = np.array([0, .18, .38, .58, .76, .90, 1.]); w = np.array([.80, 1.05, 1., .80, .54, .30, .07]) * r
        q = [h(*(b + d * (.36 + (L - .36) * k) + e * bend * np.sin(k * 5.2) * k)) for k in u]; return pipe(q, w * K, spikes[0], spikes[1], flat=.62, up=(0, 0, 1), cap='flat')
    more = lambda *a: [spike(x, L, r_, .07, .05) for x, L, r_ in extra if a[0] <= x < a[1]]                                        # noqa: E731   small flames between the points: (degrees, length, thickness)
    f.add('hairt', merge(spike(0, star[0][1], star[0][2], .12, 0), *more(-30, 30)), 'hair', 'hair0', contact=0, wobble=.2, line=.7)
    f.add('hairsL', merge(spike(*star[1], .10, .10), spike(*star[2], .13, 0), *more(30, 100)), 'hair', 'hairaL', contact=0, wobble=.2, line=.7); f.add('hairuL', merge(spike(*star[3], .10, .12), spike(*star[4], .13, .04), *more(100, 181)), 'hair', 'hairbL', contact=0, wobble=.2, line=.7); f.mirror('hairsL', 'hairuL')
    if fringe:
        f.add('fringe', merge(pipe([h(.10, .60, .36), h(-.16, .625, .47), h(-.42, .50, .455), h(-.60, .24, .36), h(-.665, -.04, .28), h(-.60, -.26, .27), h(-.51, -.27, .31)], [K * q for q in (.05, .125, .145, .120, .085, .050, .012)], 8, 14, flat=.7, up=(0, .3, 1)),
                              pipe([h(-.02, .61, .36), h(.24, .61, .45), h(.47, .45, .43), h(.625, .20, .34), h(.70, -.02, .28)], [K * q for q in (.05, .105, .115, .085, .012)], 8, 10, flat=.7, up=(0, .3, 1))), 'hair', 'head', contact=.25, wobble=.2)
    if ears:                                                                                                                      # small ringed planets
        p = h(-.600, -.375, .06); f.add('earL', merge(ring(h(-.588, -.215, .05), .034 * K, .009 * K, 8, 4, (90, 0, 0)), globe(p, v(.092, .092, .092), 11, 8)), 'pearl', 'earL', line=.6, contact=0); f.add('earrL', ring(p, .155 * K, .014 * K, 18, 5, (14, 0, 22), sq=.35), 'gold', 'earL', line=.6, contact=0); f.mirror('earL', 'earrL')
    # ---- colors
    f.coat('skin', c['skin'][0], shade=c['skin'][1], hi=c['skin'][2], shine=.22, glow=c['glow'], dots=.8, solid=.25, ao=.45, crease=.25, **N0); f.coat('lips', c['lips'][0], shade=c['lips'][1], hi=c['lips'][2], shine=.8, glow=.35, ao=.25, crease=0, **N0); f.coat('maw', '#7a0a4a', shade='#40062e', light=0, ao=.2, crease=0, glow=.25, **N0); f.coat('throat', '#ff8a2a', shade='#ff3a2a', hi='#fff0a0', glow=1., ao=0, light=0, crease=0, **N0)
    f.coat('tooth', '#ffffff', shade='#d0c0f8', shine=.6, glow=.55, ao=.1, crease=0, **N0); f.coat('tongue', '#ff5a8e', shade='#b01a62', shine=.5, glow=.3, ao=.15, **N0); f.coat('lash', mix(c['brow'], '#1a0850', .55), shade='#1a0850', light=.2, glow=.05, **N0); f.coat('brow', c['brow'], shade=mix(c['brow'], '#1a0850', .5), hi='#ffffff', shine=.2, glow=.2, **N0)
    f.coat('hair', c['hair'][0], shade=c['hair'][1], hi=c['hair'][2], glow=c['hglow'], ao=.05, crease=0, light=.35, dots=.6, shine=0, line=0, **N0); f.coat('pearl', '#7af0e8', shade='#2a6ad8', hi='#ffffff', shine=.7, glow=.4, **N0); f.coat('gold', '#ffd84a', shade='#d0601c', hi='#fffbd0', shine=.7, glow=.35, **N0)
    f.coats_['lidL'].shade = rgb(c['lid'][1]); f.coats_['lidL'].hi = rgb(c['lid'][2]); quiet(f, 'eyeL', 'lidL', 'eyeR', 'lidR', 'teeth', 'teethD'); f.coats_['lidL'].glow = .35; f.coats_['lidL'].shine = .5; f.coats_['lidL'].line = f.coats_['eyeL'].line = 0
    return h


def crown(f, at, R, k, bone='crown', n=6):
    """The crown for the two other bodies: at = middle of its band, R = how it sits, k = size (the diva's is 1.08)."""
    cr = lambda q: V3(*at) + R @ V3(*q) * k; A5 = np.radians((0, 72, 144, 216, 288)); H5 = (.62, .42, .34, .34, .42)               # noqa: E731
    f.add('band', same([pipe([cr((np.sin(a) * .30, 0, np.cos(a) * .30)) for a in np.linspace(b - .02, b + TAU / 3 + .02, 9)], .062 * k, 6, 9 if n > 4 else 6, flat=1.7 if n > 4 else 1.25, up=tuple(R @ V3(0, 1, 0)), cap='flat') for b in (0, TAU / 3, TAU * 2 / 3)]), 'gold', bone, contact=0, line=.8)
    f.add('spires', merge(*[horn(cr((np.sin(a) * .30, .01, np.cos(a) * .30)), cr((np.sin(a) * .40, t_, np.cos(a) * .40)), .110 * k, (0, 0, 0), n, 4, .5, power=.9) for a, t_ in zip(A5, H5)]), 'ice', bone, contact=0, line=.8)
    f.add('worlds', merge(*[globe(cr((np.sin(a) * .40, t_ + .04, np.cos(a) * .40)), .080 * k * (1.35 if i == 0 else 1), *((9, 6) if n > 4 else (7, 5))) for i, (a, t_) in enumerate(zip(A5, H5))]), 'worlds', bone, contact=0, line=.7)
    f.coat('ice', '#4af4ff', shade='#1a7af0', hi='#ffffff', shine=.6, glow=.95, ao=0, crease=0, dots=.4, **N0); f.coat('worlds', '#f4fdff', shade='#4a9af8', hi='#ffffff', shine=.9, glow=.75, ao=.1, **N0); return cr


def paint(t, f, K, O, look='nova', spots=(), ms=1.):
    """Colors under the light: fire in bands, blush, eye shadow, star pupils."""
    c = SKIN[look]; P = (t.P - V3(*O)) / K; x, y, z = P.T; m = t.at('hair'); a = np.arctan2(x, y); r = np.hypot(x, y - .10); g = r + .055 * np.sin(a * 11 + z * 6) + .04 * np.sin(a * 23 + r * 9)
    for lo, col in zip((.0, .66, .92, 1.17, 1.42), c['bands']): t.fill(m * t.edge((lo - g) * K), col)
    st = np.mod(a / TAU * 34 + .7 * np.sin(r * 5), 1); t.fill(m * t.edge((np.abs(st - .5) - .06) * r * .18 * K) * (r > .5) * (r < 1.35), mix(c['bands'][2], '#ffffff', .4)); t.fill(m * t.edge((np.abs(st - .02) - .035) * r * .18 * K) * (r > .5), c['bands'][4])
    s = t.at('skin'); ch = np.sqrt((np.abs(x) - .335) ** 2 + ((y + .085) * 1.15) ** 2 + ((z - .40) * .7) ** 2); t.fill(s * ss(.17, .05, ch) * .75, mix(c['skin'][1], '#ff5a8a', .5) if look != 'dwarf' else '#ff9ad8')
    sh = np.sqrt(((np.abs(x) - .245) / 1.35) ** 2 + ((y - .175) * 1.05) ** 2 + ((z - .42) * .4) ** 2); t.fill(s * ss(.215, .150, sh) * (y > .03), c['lid'][0]); t.fill(s * ss(.150, .125, sh) * (y > .10), c.get('lid2') or mix(c['lid'][0], '#2af0ff', .55))
    q = np.sqrt((np.abs(x) - .06) ** 2 * 6 + (y + .115) ** 2); lp = np.sqrt((x - .045) ** 2 + ((y + .285) * 2.2) ** 2); t.fill(t.at('lips') * (y < -.24) * (z > .5) * t.edge((lp - .030) * K), '#ffffff')
    t.fill(s * ((x / (.160 * ms)) ** 2 + ((y + .230 + .020 * ms) / (.086 * ms)) ** 2 < 1) * (z > -.1), '#5a083a')                         # behind the lips
    for d, w in spots: d = V3(*d) / np.linalg.norm(d); e = np.linalg.norm(P - d * .54, axis=1) + .02 * np.sin(np.arctan2(x, y) * 13); t.fill(s * t.edge((e - w) * K), c['skin'][1]); t.fill(s * t.edge((e - w * .55) * K), mix(c['skin'][1], '#2a0428', .45))
    if 'pearl' not in t.names: return
    pl = t.at('pearl'); t.fill(pl * t.bands((y + .25 * x) * K, .055 * K, .35), '#ffffff'); t.fill(pl * t.bands((y + .25 * x + .02) * K, .11 * K, .2), '#ff8ad8')


def ink(t, K, O, look='nova', mole=True):
    c = SKIN[look]; h = lambda x, y, z: V3(*O) + K * V3(x, y, z)                                                                   # noqa: E731
    E = EYE; at = h(*E['at']); M = rot(E['deg']); L = (t.P - at) @ M / (E['r'] * K); a = np.arctan2(L[:, 0], L[:, 1]); r = np.hypot(L[:, 0], L[:, 1]); e = t.at('eyeL') * (L[:, 2] > 0); w = E['r'] * K        # the pupil is a star with four points
    t.fill(e * t.edge((np.abs(r - .47) - .10 - .03 * np.sin(a * 12)) * w) * (r < .60), mix(c['iris'], '#fff08a', .75)); t.fill(e * t.edge((r - .16 - .30 * np.abs(np.cos(a * 2)) ** 7) * w), '#2a0a50'); t.fill(e * t.edge((np.hypot(L[:, 0] - .20, L[:, 1] - .24) - .125) * w), '#ffffff'); t.fill(e * t.edge((np.hypot(L[:, 0] + .20, L[:, 1] + .22) - .060) * w), '#ffffff')
    for s in (-1, 1): t.stroke([h(s * .125, -.005, .565), h(s * .072, -.090, .60), h(s * .030, -.080, .635)], .0065 * K, c['skin'][1], on='skull') if False else None; t.stroke([h(s * .222, -.200, .46), h(s * .240, -.226, .44), h(s * .232, -.256, .42)], .0065 * K, c['skin'][1], on='skull', depth=.12 * K)
    t.stroke([h(-.040, -.352, .47), h(0, -.360, .48), h(.040, -.352, .47)], .0055 * K, c['skin'][1], on='skull', depth=.12 * K)
    if mole:
        b = (t.P - h(.270, -.180, .44)) / K; q = np.hypot(b[:, 0], b[:, 1]); g = np.arctan2(b[:, 0], b[:, 1]); t.fill(t.at('skin') * (b[:, 2] > -.12) * t.edge((q - .017 - .016 * np.cos(g * 5)) * K), c['brow'])


# ================================================================================================ what a face does
def mouth(p, o=0., wide=0., pout=0.):
    """o: 0 shut .. 1 a high C. wide + = a grin, pout = a kiss."""
    p.rot('jaw', 34 * o); p.size('lipU', 1 - .34 * pout + .14 * wide - .12 * o, 1 + .16 * pout + .10 * o, 1 + .30 * pout); p.size('lipD', 1 - .34 * pout + .14 * wide - .12 * o, 1 + .16 * pout, 1 + .30 * pout); return p


def eyes(p, lid=0., x=0., y=0., brow=0., mad=0., wink=0.):
    """lid + = shut (90 shut, -20 wide), x + = looks to her left, y + = up; brow + = up; mad + = angry."""
    for s, q in ((-1, 'L'), (1, 'R')): p.rot('lid' + q, lid + (wink if q == 'L' else 0)); p.rot('eye' + q, -y, x, 0); p.rot('brow' + q, 0, 0, s * 16 * mad)
    return p


def brows(p, K, up=0.): p.move('browL', y=.075 * K * up); p.move('browR', y=.075 * K * up); return p


def fire(p, u, n=2, k=1., big=0.):
    """The hair burns: every spike breathes and leans for itself. n whole breaths per loop."""
    for i, b in enumerate(('hair0', 'hairaL', 'hairbL', 'hairbR', 'hairaR')): g = 1 + .055 * k * wave(u, n, i * .21) + big; p.size(b, g, g, g); p.rot(b, 0, 0, 4.5 * k * wave(u, n, i * .37 + .2))
    return p
