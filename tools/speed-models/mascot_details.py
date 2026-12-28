"""What the general paint of mascot_kit does not know: the drawing on each creature's own skin. detail(c, get) runs before the ink pass."""
from mascot_kit import *
H = lambda q, k=300: np.clip(q * k + .5, 0, 1)

def _sockets(c, get):
    for x, y, rx, ry in c.data.get('sockets', ()):
        for s in ((-1, 1) if x else (1,)): c.put(H(1 - np.hypot((c.x - s * x) / rx, (c.y - y - .10 * s * (c.x - s * x) * (1 if x else 0)) / ry), 14) * (c.z > 0), INK, 0, .4)
def cinder_scout(c, get):
    if c.tag == 'skin': r = c.y + .016 * np.sin(np.arctan2(c.x, c.z) * 7); c.put(H(1.655 - r) * 0 + H(.105 - np.hypot(c.x * 1.0, (c.y - 1.735) * .92)) * (c.z > 0), get('b')); c.put(H(np.abs(np.hypot(c.x, (c.y - 1.735) * .92) - .105) * -1 + .0028) * (c.z > 0), INK); c.emis += get('a') * .10
def slag_warden(c, get):
    if c.tag == 'skin':
        for y in (1.555, 1.850): c.put(H(.0022 - np.abs(c.y - y)), INK)
        a, b = np.mod(c.x, .056) - .028, np.minimum(np.abs(c.y - 1.535), np.abs(c.y - 1.875)); c.put(H(.0075 - np.hypot(a, b)), get('metal'), .5, .6, h=.002); c.put(H(.0100 - np.hypot(a, b)) * H(np.hypot(a, b) - .0075), INK); c.put(smooth(.58, .66, c.n(16, 4, 3)) * .5, get('trim'))
def ember_courier(c, get):
    if c.tag == 'skin':
        x, y = np.abs(c.x), c.y; f = c.N[..., 2] > .4; bk = c.N[..., 2] < -.4; c.put(f * H(.0030 - np.abs((y - 1.560) - (.215 - x) * .62)) * (y < 1.69), INK); c.put(f * (1 - H((y - 1.560) - (.215 - x) * .62)) * .5 * (y < 1.69), get('wood'))
        st = bk * (np.abs(c.x + .13) < .045) * (np.abs(y - 1.790) < .040); c.put(st, get('a')); c.put(bk * H(.0028 - np.abs(np.maximum(np.abs(c.x + .13) - .045, np.abs(y - 1.790) - .040))), INK)
        for i in range(3): c.put(bk * H(.0035 - np.abs(y - 1.720 + .032 * i - .004 * np.sin(c.x * 90))) * (np.abs(c.x + .01) < .10 - .02 * i), INK)
        c.put(H(.010 - np.abs(np.maximum(np.abs(c.x) - .205, np.abs(y - 1.705) - .140))) * (np.mod((c.x + y) * 26, 1) < .5) * bk, get('a'))
def kiln_duelist(c, get):
    _sockets(c, get)
    if c.tag == 'skin': c.put(H(.0020 - np.abs(np.abs(c.x) - .030 - .02 * np.sin(c.y * 70))) * (c.y > 1.79) * (c.z > .02), INK)
def glasswalker(c, get):
    if c.tag == 'skin':
        d = nrm3(c.P - V3(0, 1.72, 0)); a = np.arccos(np.clip(d[..., 2], -1, 1)); t = np.arctan2(d[..., 1], d[..., 0]); q = c.n(20, 3, 2)
        v = H(.05 - np.abs(np.mod(t * 9 / (2 * PI) + .25 * np.sin(a * 6) + .3 * q, 1) - .5), 24) * smooth(.60, .72, a) * smooth(1.35, .9, a); c.put(v, get('c')); c.put(H(.52 - a, 40), get('b')); c.put(H(.52 - a, 40) * smooth(.4, .5, np.abs(np.mod(t * 26 / (2 * PI), 1) - .5)) * smooth(.24, .34, a), get('a')); c.put(H(.022 - np.abs(a - .52), 60), INK); c.put(H(.23 - a, 40), INK, 0, .8); c.emis += get('b') * (H(.50 - a, 40) * H(a - .24, 40) * .35)[..., None]
        for x0, y0 in ((-.35, .42),): c.put(H(.13 - np.hypot(d[..., 0] - x0 * .5, d[..., 1] - y0 * .55), 40) * (d[..., 2] > 0), V3(1, 1, 1), 0, .8)
        k = np.abs(np.arctan2(d[..., 1] - .15, d[..., 0] - .20) - .8 - .5 * np.sin(np.hypot(d[..., 0] - .2, d[..., 1] - .15) * 14)); c.put(H(.035 - k * np.hypot(d[..., 0] - .2, d[..., 1] - .15), 60) * (d[..., 2] > .2), INK)
    if c.data.get('facet'): c.albedo *= (.82 + .30 * c.n(9, 1, 5))[..., None]
def tephra_diver(c, get):
    if c.tag == 'skin':
        c.put(H(c.y - 1.815 - .018 * np.cos(c.x * 40)), INK); c.put(H(.030 - np.abs(c.x) - .22 * (1.70 - c.y)) * H(c.y - 1.655) * H(1.735 - c.y) * (c.z > 0), INK); c.put(H(.0035 - np.abs(c.y - 1.605 - 1.2 * c.x ** 2)) * (c.z > 0) * (np.abs(c.x) < .05), INK); c.put((c.z < -.02) * H(np.sin(c.y * 70) - .1, 6), INK)
    if c.data.get('hoops'): v = c.y if c.part == 'Jacket' else c.vv * 1.6; c.put(H(np.sin(v * (2 * PI / .1900) + 1.0) - .20, 9), INK)
    if c.data.get('veins'): a = np.abs(c.S - .5); c.put(H(.018 - np.abs(np.mod(c.T * 5 - a * 3.2, 1) - .5) * .5, 40) + H(.012 - a, 90), INK)
def caldera_knight(c, get):
    if c.data.get('scales'):
        if c.tag == 'skin': a = np.arctan2(c.x, c.z); c.put(pattern('scales', a * 1.6, c.y * 1.25) * ((c.z < .10) | (c.y > 1.70)), get('pat')); c.put(H(1.592 - c.y) * (c.z > 0), get('belly'))
        else: c.put(pattern('scales', c.u * 2 * PI, c.vv), get('pat')); c.put(H(.13 - np.abs(np.mod(c.u + .25, 1) - .5), 40) * 0, get('belly'))
    if c.data.get('rings'): c.put(H(np.sin(c.vv * 190) - .6, 6), get('wood'))
    if c.data.get('print') == 'bib2': stamp(c, face_art('caldera_knight', ('#22A06B', '#F0461D', '#FFD84A')), 0, 1.350, .20, (c.N[..., 2] > .1) * 1.)
def soot_sparrow(c, get):
    if c.tag == 'skin': c.put(H(1.700 - c.y - .10 * (np.abs(c.x) > .075) * 0 - .35 * np.maximum(0, .05 - np.abs(c.x))) * (c.z > -.02) * H(np.abs(c.x) - .02 - 0 * c.y), get('c')); a = np.arctan2(c.x, c.z); c.put(pattern('scales', a * 1.5, c.y * 1.1) * (c.z < .02), get('pat'))
def pumice_monk(c, get):
    if c.tag == 'skin':
        c.put(H(1.628 - c.y) * H(c.y - 1.535) * (c.z > .02) * H(.012 - np.abs(np.mod(c.x + .0125, .025) - .0125) * 1.0 - .0088), INK); c.put(H(.0026 - np.abs(c.y - 1.580)) * (c.z > .02) * (np.abs(c.x) < .07), INK); e = np.hypot(c.x / .034, (c.y - 1.808) / .022); c.put(H(1 - e, 12) * (c.z > 0), get('a')); c.put(H(.12 - np.abs(e - 1), 12) * (c.z > 0), INK); c.put(H(.38 - e, 12) * (c.z > 0), INK); c.put(H(.0022 - np.abs(c.x - .075 - .018 * np.sin(c.y * 120))) * (c.y > 1.765) * (c.z > 0), INK)
    _sockets(c, get)
def verdant_reclaimer(c, get):
    if c.tag == 'bulb': d1, _, i = cellular(c.P * 26, 3); c.put(H(.30 - d1, 14) * (i > .35), get('c'))
    if c.tag == 'throat': c.put(H(.55 - np.hypot(c.x / .15, (c.y - 1.690) / .085), 5), INK)
    if c.data.get('spots') and hasattr(c, 'front'): d1, _, i = cellular(c.P * 26, 3); c.put(H(.30 - d1, 14) * c.front * (i > .35), get('c')); c.put(~c.front * H(.0 + np.sin(c.S * 90) - .55, 5) * .5, get('tongue'))
    if c.data.get('veins'): a = np.abs(c.S - .5); c.put(H(.014 - a, 90) + H(.016 - np.abs(np.mod(c.T * 5 - a * 2.6, 1) - .5) * .4, 40), INK)
def neon_smelter(c, get):
    if c.tag == 'screen': x, y = c.x, c.y - 1.770; f = c.N[..., 2] > .5; X = lambda q: x - q * .062; w = sum((np.abs(X(q)) < .036) * (y > -.024) * (y < .016 + .42 * X(q) * q) * (1 - (np.abs(X(q) + q * .010) < .0065) * (y < .012)) for q in (-1, 1)); c.put(f * w, get('c')); c.emis += get('c') * (f * w * .9)[..., None]; c.put(f * (np.mod(y, .010) < .0022) * (1 - w), V3(.17, .13, .24)); c.smooth[:] = .7
    if c.tag == 'grille': f = c.N[..., 2] > .5; c.put(f * (H(.0024 - np.abs(np.mod(c.x + .0125, .025) - .0125)) + H(.0022 - np.abs(c.y - 1.625))), INK)
    if c.tag == 'skin': c.put(H(.0022 - np.abs(c.y - 1.850)), INK); a, b = np.abs(np.abs(c.x) - .148), np.minimum(np.abs(c.y - 1.838), np.abs(c.y - 1.56)); c.put(H(.0065 - np.hypot(a, b)) * (np.abs(c.N[..., 2]) > .5), INK)
def frostline_surveyor(c, get):
    if c.data.get('puffy'): c.put(H(np.sin(c.y * 78) - .94, 8) * (1 - (np.abs(c.x) < .19) * (np.abs(c.y - 1.235) < .17) * (c.N[..., 2] < -.1)), INK); c.height += .010 * np.abs(np.sin(c.y * 39 + .8)) ** .5
    if c.data.get('rings'): c.put(H(np.sin(c.vv * 170) - .5, 6), get('paper'))
    if c.data.get('col') == 'fur' and c.tag in ('cloth',): c.put(smooth(.60, .66, c.n(V3(60, 14, 60), 3, 2)) * .6, get('a'))

def _palms(c, get):             # a loud vacation shirt: palms and records
    if c.data.get('palms') is None or c.data.get('col') != 'main': return
    u, v = plane(c.W, c.NW); q = .135; keep = 1 - ((np.abs(c.x) < .19) * (np.abs(c.y - 1.235) < .17) * (c.N[..., 2] < -.1) if c.part == 'Jacket' else 0)
    r = np.floor(v / q); a, b = np.mod(u / q + .5 * np.mod(r, 2), 1) - .5, np.mod(v / q, 1) - .5; k = np.mod(np.floor(u / q + .5 * np.mod(r, 2)) + r, 2) < 1; an = np.arctan2(b - .12, a); rr = np.hypot(a, b - .12)
    leaf_ = H(.10 + .24 * np.abs(np.sin(an * 3.5 + .4)) ** 1.2 - rr, 30) * H(b + .16, 30); trunk = H(.030 - np.abs(a + .05 * np.sin(b * 6)), 60) * (b < .12) * H(b + .42, 40); c.put(k * keep * np.maximum(leaf_, 0), get('c')); c.put(k * keep * trunk, get('b')); r2 = np.hypot(a, b); c.put(~k * keep * H(.30 - r2, 30), get('trim')); c.put(~k * keep * H(.20 - r2, 30), get('a')); c.put(~k * keep * H(.05 - r2, 30), INK)
def dune_signal(c, get):
    _palms(c, get)
    if c.tag == 'skin': c.put(H(.006 - np.abs(np.abs(c.x) - .100 + .3 * (c.y - 1.70) ** 2)) * 0, INK); c.put(H(.030 - np.hypot(np.abs(c.x) - .100, (c.y - 1.690) * 1.2)) * (c.z > 0), get('b'))
    if c.tag == 'lens': x = c.x * 1.; c.put(H(.006 - np.abs((x - c.y) - (1 if x.mean() > 0 else -1) * .066 + 1.752 + .012)) * (c.N[..., 2] > .1), get('c')); c.put(H(.003 - np.abs((x - c.y) - (1 if x.mean() > 0 else -1) * .066 + 1.752 - .006)) * (c.N[..., 2] > .1), PAPER); c.smooth[:] = .8
    if c.tag == 'sock': c.put(H(np.sin(c.y * 110) - .2, 6), get('trim'))
def tidewrecker(c, get):
    if c.tag == 'skin': d1, _, i = cellular(c.P * V3(18, 18, 18), 2); c.put(H(.26 - d1, 14) * (i > .45) * (c.y > 1.60), get('c')); c.put(H(1.60 - c.y - .02 * np.sin(c.x * 40)) * .9, get('pat'))
    if c.data.get('fin'): c.put(H(.10 - np.abs(np.mod(c.S * 5, 1) - .5), 12) * smooth(.05, .2, c.T), INK)
def koi_lancer(c, get):
    if c.tag == 'skin':
        a = np.arctan2(c.x, c.z); b = smooth(.50, .515, fbm(np.stack([np.sin(a) * 1.5, c.y * 8, np.cos(a) * 1.5], -1) + 7.3, 2, 5) + .9 * (c.y - 1.735)); c.put(b, get('a')); c.put(smooth(.012, .0, np.abs(b - .5)) * 0, INK); c.put(pattern('scales', a * 1.5, c.y) * (c.z < .06), INK)
    if c.data.get('fin'): c.put(H(.10 - np.abs(np.mod(c.S * 5, 1) - .5), 12) * smooth(.05, .2, c.T), get('b'))
    if c.data.get('laced') is not None:
        u, v = plane(c.W, c.NW); m = np.abs(np.mod(u, .046) - .023); d = c.v if not hasattr(c, 'v01') else c.v01; c.put(H(.0075 - m) * (np.mod(d * 3 + (np.mod(u, .092) > .046) * .5, 1) < .62), get('trim')); c.put(H(.0100 - m) * H(m - .0075), INK)
def static_owl(c, get):
    if c.tag == 'skin': a = np.arctan2(c.x, c.z); c.put(pattern('scales', a * 1.5, c.y) * ((c.z < .02) | (c.y < 1.66)), get('trim2')); c.put(H(.030 - np.abs(c.x) - .3 * np.abs(c.y - 1.80)) * (c.y > 1.76) * (c.z > 0), get('trim2'))
    if c.tag == 'record':
        n, q = c.data['n'], c.P - c.data['at']; r = np.linalg.norm(q - (q @ n)[..., None] * n, axis=-1); f = c.v > .45; e1 = nrm3(np.cross([0, 1., 0], n)); t = np.arctan2(q[..., 1], q @ e1); c.put(f * H(.068 - r), INK, 0, .7); c.put(f * H(.064 - r) * H(r - .030) * (np.mod(r, .0075) < .0018), V3(.34, .30, .42)); sh = f * H(.066 - r) * H(r - .030) * (np.abs(np.mod(t * 2 / (2 * PI) + .10, 1) - .5) < .055); c.put(sh * .55, PAPER); lab = f * H(.029 - r); c.put(lab, get(c.data['lab'])); c.emis += get(c.data['lab']) * (lab * .55)[..., None]; c.put(f * H(.0065 - r), INK); c.emis *= (1 - f * H(.0065 - r))[..., None]; c.put(f * H(.0025 - np.abs(r - .022)), INK); c.put((~f) | (r > .072), get('paper')); c.put(H(.0022 - np.abs(r - .070)), INK)
def circuit_jester(c, get):
    if c.data.get('split') or (c.tag == 'cloth' and c.part[1:] in ('UpperArm', 'Forearm')):
        s = c.x > 0 if c.part == 'Jacket' else c.ones * (0 if c.side >= 0 else 1); k = 1 - ((np.abs(c.x) < .16) * (np.abs(c.y - 1.245) < .17) if c.part == 'Jacket' else 0); c.put(s * 1., get('a'))
        if c.part == 'Jacket': u, v = c.x, c.y; d = H(.5 - (np.abs(np.mod(u / .075, 1) - .5) + np.abs(np.mod(v / .125, 1) - .5)), 20); c.put(d * k * .9, INK); c.put(H(.003 - np.abs(c.x)) * k, INK)
        else: a = np.arctan2(c.z, c.x); d = H(.5 - (np.abs(np.mod(a * 3 / (2 * PI) * 2, 1) - .5) + np.abs(np.mod(c.y / .115, 1) - .5)), 20); c.put(d * .9, INK)
    if c.tag == 'skin':
        bk = H(-.012 - c.z - .25 * np.maximum(0, 1.60 - c.y)); c.put(bk * (c.x < 0), get('a')); c.put(bk * (c.x >= 0), INK); c.put(bk * H(.004 - np.abs(c.x)), get('b'))
        for s, k in ((-1, 'a'), (1, 'ink')): c.put(H(1 - np.abs(c.x - s * .054) / .034 - np.abs(c.y - 1.735) / .066, 20) * (c.z > 0), get(k))
        c.put(H(.026 - np.hypot(np.abs(c.x) - .098, c.y - 1.672)) * (c.z > 0), get('c'))
        i = c.data['head'].inside(c.x, c.y) * (c.z > 0); c.put(i, get('b')); c.put(i * (np.abs(np.mod(c.x + .012, .024) - .012) < .0022), INK); hy = c.data['head']; m = (hy.lip(c.x, 's1') + hy.lip(c.x, 's2')) / 2; c.put(i * H(.0020 - np.abs(c.y - m)), INK)
def lantern_keeper(c, get):
    if c.tag == 'skin': c.put(smooth(.60, .68, c.n(V3(70, 24, 70), 2, 3)) * .6, get('rope')); c.put(H(.022 - np.abs(c.x) - .3 * (1.86 - c.y)) * (c.y > 1.76), get('b'))
    if c.data.get('wing'):
        s, top = c.data['wing']; t, a = c.T, c.S; cx, cy = (.52, .66) if top else (.50, .64); d = np.hypot((a - cx) * (.9 if top else .8), (t - cy) * .80)
        c.put(H(.050 - np.abs(np.mod(a * 6 + .12 * np.sin(t * 9), 1) - .5) * .8, 16) * (t > .10), INK); e = t > .84 - .05 * np.cos(a * 6 * 2 * PI); c.put(e, INK); c.put(H(.30 - np.hypot(np.mod(a * 9, 1) - .5, (t - .925) * 7.5), 12), get('b'))
        for r, k in ((.215, 'ink'), (.190, 'paper'), (.145, 'b'), (.085, 'ink')): c.put(H(r - d, 60), get(k))
        c.put(H(.022 - np.hypot((a - cx + .03) * .9, (t - cy - .05) * .8), 60), PAPER); c.emis += get('b') * (H(.145 - d, 60) * H(d - .085, 60) * .25)[..., None]
    if c.tag == 'lamp': g = (c.v > .22) * (c.v < .66); c.put(~g * 1., INK); c.emis += get('b') * (g * .9)[..., None]; c.put(g * (np.abs(np.mod(c.u * 6, 1) - .5) < .06), INK)
def rivet_bruiser(c, get):
    if c.tag == 'skin' or c.data.get('brindle'): p = c.W if c.tag == 'skin' else c.P; a = np.arctan2(p[..., 0] if c.tag == 'skin' else c.x, c.z); c.put(pattern('tiger', a, c.y * .8, 1) * ((c.z < .03) if c.tag == 'skin' else 1) * .85, col('#8A3F14')); 
    if c.tag == 'skin': c.put(H(.034 - np.abs(c.x) - .22 * (1.86 - c.y)) * (c.z > 0) * (c.y > 1.70) + 0, get('fur')); c.put(H(.056 - np.hypot(c.x - .068, (c.y - 1.755) * .9)) * (c.z > 0), get('fur'))
    if c.data.get('jowl'): q = np.hypot(np.mod(c.x, .020) - .010, np.mod(c.y, .020) - .010); c.put(H(.0030 - q) * (c.N[..., 2] > .3) * (c.y > 1.61), INK)
    if c.tag == 'chain': c.put(np.mod(c.vv, .030) < .009, INK, 0, .3); c.height += .004 * np.abs(np.sin(c.vv * PI / .030))
def aurora_medic(c, get):
    if c.tag == 'skin': g = H(.0065 - np.abs(np.hypot((c.x + .055) * 1.0, (c.y - 1.765)) - .090)) * (c.x < -.085) * (c.y > 1.775) * (c.z > 0); c.put(g, PAPER); [c.put(H(.0032 - np.abs((c.x + .112) * .55 + (c.y - 1.625) * s - .0)) * (np.hypot(c.x + .112, c.y - 1.625) < .030) * (c.z > 0), INK) for s in (.5, -.9)]
    if c.tag == 'plaster': q = c.P - c.data['at']; t = q @ c.data['ax']; m = np.abs(t) < .022; c.put(m, PAPER); d = np.hypot(np.mod(t, .0095) - .00475, np.mod(c.vv * 0 + q[..., 1] - .6 * q[..., 0], .0095) - .00475); c.put(~m * H(.0016 - d), INK); c.put(H(.0016 - np.abs(np.abs(t) - .022)), INK)
    if c.tag == 'kitbag': y, z = c.y - .860, c.z - .01; f = np.abs(c.N[..., 0]) > .6; h = np.abs(z) + 0 * y; r = np.hypot(np.abs(z) - .018, y - .012); m = (H(.0205 - r) + H(.034 - np.abs(z) * 1.05 - (.012 - y)) * (y < .012)) > .5; c.put(f * m, get('a')); c.put(np.abs(c.y - .925) < .0025, INK)
def thunderhead(c, get):
    if c.tag == 'puff': d = nrm3(c.P - c.data['c']); a = np.arctan2(d[..., 1], d[..., 0]); g = (np.abs(np.hypot(d[..., 0], d[..., 1]) - .62) < .055) * (np.abs(a - 2.2) < .45) * (d[..., 2] > 0); c.put(g, PAPER); c.put(smooth(-.35, -.6, d[..., 1]) * .55, get('trim2'))
def mirage_thief(c, get):
    if c.tag == 'skin' and c.data.get('raccoon'):
        x, y = np.abs(c.x), c.y; f = c.z > -.01; m = H(1 - np.hypot((x - .080) / .092, (y - 1.712 - .20 * (x - .07)) / .050), 14) * f; c.put(m, INK); b = H(.012 - np.abs(np.hypot((x - .080) / .092, (y - 1.712 - .20 * (x - .07)) / .050) - 1.16) * .05, 200) * f * (y > 1.71); c.put(b, get('fur')); c.put(H(.012 - x) * (y > 1.72) * f, INK); c.put(H(x - .070) * H(1.655 - y) * f, get('fur'))
    if c.data.get('ringed'): c.put(np.mod(c.vv, .150) < .070, INK)
    if c.tag == 'sack': q = c.P - V3(-.02, 1.180, -.235); f = c.N[..., 2] < -.2; w = np.abs(q[..., 0]); s = (np.abs(np.hypot(q[..., 0], q[..., 1] - .024) - .030) < .008) * (q[..., 0] < .012) + (np.abs(np.hypot(q[..., 0], q[..., 1] + .030) - .030) < .008) * (q[..., 0] > -.012) * 0; e = H(1 - np.hypot(w - .034, 0 * w + (q[..., 1] - .012) * .8) / .022, 12) * f; c.put(H(.062 - np.hypot(q[..., 0], q[..., 1])) * f, get('b')); c.put(e, INK); c.put(H(.0045 - np.abs(q[..., 1] + .022 - 8 * q[..., 0] ** 2)) * f * (w < .036), INK); c.put(H(.0035 - np.abs(np.hypot(q[..., 0], q[..., 1]) - .062)) * f, INK)
def magma_golem(c, get):
    if c.tag in ('rock', 'skin') or (c.data.get('col') == 'main' and c.tag == 'flat'):
        p = c.W; q = np.abs(fbm(p * 13 + 3, 3, 4) - .5); k = 1 - ((np.abs(c.x) < .15) * (np.abs(c.y - 1.245) < .16) if c.part == 'Jacket' else 0); m = H(.013 - q, 90) * k; w = H(.026 - q, 70) * k; c.put(w * (1 - m), INK); c.put(m, get('b')); c.put(H(.005 - q, 160) * k, get('c')); c.emis += get('b') * (m * .85)[..., None]; c.height -= w * .004
def paper_crane(c, get):
    if c.data.get('tri'): s = c.s; e = [np.linalg.norm(np.cross(c.P - a, nrm3(b - a)), axis=-1) for a, b in ((s.a, s.b), (s.b, s.c), (s.c, s.a))]; d = np.minimum(np.minimum(e[0], e[1]), e[2]); c.put(H(.0030 - d), INK); c.albedo *= (.94 + .12 * c.n(40, 2, 3))[..., None]

def _tips(c, get, k='c', at=.66):
    if c.data.get('tips'): c.put(smooth(at - .04, at + .04, c.v01 if hasattr(c, 'v01') else c.v), get(k)); c.emis += get(k) * (smooth(at - .04, at + .04, c.v01 if hasattr(c, 'v01') else c.v) * .25)[..., None]
def volt_mohawk(c, get):
    _tips(c, get)
    if c.tag == 'skin' or c.data.get('scales'):
        a = np.arctan2(c.x, c.z) if c.tag == 'skin' else c.u * 2 * PI; y = c.y if c.tag == 'skin' else c.vv; m = ((c.z < .03) | (c.y > 1.79)) if c.tag == 'skin' else 1; c.put(pattern('scales', a * 1.6, y * 1.25) * m, get('scale'))
    if c.data.get('disc') is not None: q = c.P - c.data['disc']; r = np.hypot(q[..., 1], q[..., 2]); c.put(H(.011 - r), INK); c.put(H(.0025 - np.abs(r - .024)), INK)
def crimson_reaper(c, get):
    if c.tag == 'skin': c.put(H(c.y - 1.722 - .42 * np.abs(c.x) * (1 - 5.2 * np.abs(c.x)) - .02) * (c.z > .0), INK); c.put(smooth(.60, .68, c.n(V3(70, 24, 70), 2, 3)) * .5, get('fur'))
    if c.data.get('batwing'):
        a, t = c.S, c.T; k = np.abs(np.mod(a * 3 + .5, 1) - .5); c.put(H(.045 - k, 30) * (t > .06), get('trim')); c.put(H(.012 - np.abs(k - .060), 50) * (t > .06), INK); c.put(~c.front * 1., get('a')); c.put(~c.front * H(.05 - k, 30), INK); c.put(H(np.sin(t * 40 + 3 * k) - .86, 6) * c.front * .8, get('fur'))
def turbo_ghost(c, get):
    if c.data.get('sheet'):
        x = np.abs(c.x); up = c.y > 1.40 if c.part == 'Jacket' else c.ones; back = c.N[..., 2] < 0; m = H(.0095 - np.abs(x - .030)); c.put(m * (up if c.part != 'Belt' else 1), get('a'))
    if c.tag == 'lens': X = c.x - np.sign(c.x.mean()) * .064; y = c.y - 1.748; f = c.N[..., 2] > .1; c.emis += get('b') * (f * .55)[..., None]; g = (np.abs(X * .8 + y * .62 + .012) < .0075) + (np.abs(X * .8 + y * .62 - .004) < .0028) > 0; c.put(H(1 - np.hypot((X + np.sign(c.x.mean()) * .012) / .010, y / .026), 14) * f, INK); c.put(g * f, PAPER); c.emis *= (1 - H(1 - np.hypot((X + np.sign(c.x.mean()) * .012) / .010, y / .026), 14) * f)[..., None]; c.smooth[:] = .8
    if c.tag == 'tongue': c.put(H(.003 - np.abs(c.x)) * (c.N[..., 2] > 0), INK)
def riot_spark(c, get):
    if c.tag == 'skin': a = np.arctan2(c.y - 1.70, c.x); g = H(.009 - np.abs(np.hypot(c.x, c.y - 1.70) - .143)) * H(.34 - np.abs(a - 2.42), 40) * (c.z > 0) + H(.011 - np.hypot(c.x + .1435 * np.cos(PI - 1.90), c.y - 1.70 - .1435 * np.sin(1.90))) * (c.z > 0); c.put(g, PAPER); c.smooth[:] = .62
    if c.tag == 'fuse': c.put(np.mod(c.vv + c.uu * .8, .022) < .007, INK)
    if c.tag == 'creeper': c.put(np.mod(c.z, .030) < .006, INK)
def nitro_fang(c, get):
    if c.tag == 'skin':
        c.put(H(1.672 - c.y - .10 * np.abs(c.x)) * (c.z > -.05), get('c'))
        for i in range(3): c.put(H(.0030 - np.abs(c.z + .010 + .024 * i - .20 * (c.y - 1.66) ** 2 * 10)) * (np.abs(c.y - 1.660) < .040 - .005 * i) * (np.abs(c.x) > .08), INK)
    if c.tag == 'tank': v = c.v01 if hasattr(c, 'v01') else c.v; c.put((np.abs(v - .60) < .030) + (np.abs(v - .34) < .018) > 0, PAPER)
    if c.data.get('fin'): c.put(H(.10 - np.abs(np.mod(c.S * 5, 1) - .5), 12) * smooth(.05, .2, c.T) * .8, INK)
def ash_drifter(c, get):
    if c.tag == 'skin': c.put(smooth(.60, .68, c.n(V3(80, 26, 80), 2, 3)) * .5, get('fur')); c.put(H(1 - np.hypot((c.x + .058) / .044, (c.y - 1.735) / .044), 12) * (c.z > 0) * .75, get('fur'))
    if c.data.get('poncho'):
        t = c.T; a = c.S * 2 * PI
        for t0, t1, k in ((.14, .20, 'c'), (.27, .30, 'ink'), (.80, .86, 'c'), (.90, 1.1, 'trim'), (.70, .73, 'ink')): c.put((t > t0) * (t < t1), get(k))
        z = np.abs(np.mod(c.S * 26, 1) - .5) * 2; c.put((t > .755 + .035 * z) * (t < .80), get('trim')); c.put((t > .20) * (t < .27) * (np.abs(z - .5) < .25), get('trim')); c.put(H(np.sin(c.vv * 520) - .7, 3) * .18, INK)
    if c.data.get('patch') and c.part.endswith('Thigh'): a = np.arctan2(c.z, c.x * (c.side or 1)); d = np.maximum(np.abs(a + PI / 2) * .09, np.abs(c.y - .02)); c.put(H(.050 - d), get('trim')); c.put(H(.0022 - np.abs(d - .043)) * (np.mod((a * .09 + c.y) * 90, 1) < .55), PAPER)
def oxblood_ace(c, get):
    if c.data.get('rings'): c.put(smooth(.55, .75, c.v), INK); c.put(H(np.sin(c.vv * 150) - .72, 6), get('wood'))
    if c.tag == 'skin': c.put(smooth(.60, .68, c.n(V3(70, 24, 70), 2, 3)) * .4, col('#6E1022'))
    if c.data.get('muzzle'): c.put(H(.0032 - np.abs(c.y - 1.578 + 1.4 * (np.abs(c.x) - .02) ** 2 * 2)) * (c.N[..., 2] > .2) * (np.abs(c.x) < .062), INK)
