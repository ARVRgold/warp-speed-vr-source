"""Moving scenery of floor 1 (LOST AND FOUND): python props/scene1.py <id> [--draft] [--look] [--install]"""
from _scene import *                                                                                                              # noqa: F401,F403
import numpy as np


@scene
def radio():
    f = S('radio', .46, 1, 'talk', pen=.0017, outline=.7, light=(-.4, .65, .65), show=dict(far=3, close=dict(yaw=20, pitch=12, zoom=1.25), close2=dict(yaw=-40, pitch=30, zoom=1.25), strip=(24, 10)))
    f.bone('body', 'root', (0, .01, 0)); f.bone('mouth', 'body', (0, .092, .050)); f.bone('jaw', 'mouth', (0, .092, .050)); f.bone('ant', 'body', (.052, .272, -.010)); f.bone('ant1', 'ant', (.060, .350, -.012)); f.bone('knob', 'body', (-.040, .280, 0)); f.bone('strap', 'body', (-.094, .230, -.010)); f.bone('strap1', 'strap', (-.128, .150, -.010))
    f.add('case', rounded((.170, .235, .098), .020, at=(0, .140, 0), taper=1.04), 'case', 'body', dens=1.1); f.add('bump', [rounded((.190, .046, .116), .014, at=(0, .026, 0)), rounded((.194, .044, .116), .014, at=(0, .252, 0))], 'rubber', 'body', contact=.5)
    f.add('hole', turned([(0, .046), (.070, .046), (.070, .054), (0, .054)], 20, scale=(1, 1, .60), axis=None).at(deg=(90, 0, 0)).at((0, .092, 0)), 'throat', 'mouth', contact=.2, line=.5)
    w = lambda a0, a1, n: [(np.cos(a) * .072, .092 + np.sin(a) * .044, .055) for a in np.linspace(a0, a1, n)]                    # noqa: E731
    f.add('lipU', pipe(w(0, np.pi, 9), .0095, 7, 14), 'lip', 'mouth', contact=.4); f.add('lipD', pipe(w(0, -np.pi, 9), .0100, 7, 14), 'lip', 'jaw', contact=.4)
    f.add('teethU', teeth([(-.062, .108, .056), (-.03, .126, .058), (0, .131, .059), (.03, .126, .058), (.062, .108, .056)], 7, [.022, .032, .026, .032, .022], (0, -1, .15), .0082, jitter=.15, shrink=0), 'bone', 'mouth', contact=.15, line=.7); f.add('teethD', teeth([(-.052, .068, .056), (0, .054, .059), (.052, .068, .056)], 5, [.020, .026, .020], (0, 1, .15), .0080, jitter=.15, shrink=0, skip=(3,)), 'bone', 'jaw', contact=.15, line=.7)
    f.eye('eyeL', (-.036, .192, .050), .031, 'body', deg=(-4, -6, 0), flat=.62, iris='#22c4f0', pupil=.36, irisr=.62, white='#fffbe8', lid='#ff8a1f', lidopen=20, lidtilt=-20, glow=.5, veins=5, dens=1.4); clean(f, 'eyeL'); f.deepen(1.12, 'lidL')
    f.add('ant', pipe([(.052, .268, -.010), (.054, .300, -.011), (.058, .350, -.012), (.064, .410, -.014)], [.0135, .0100, .0075, .0060], 9, 9), 'rubber', Chain(['ant', 'ant1'], (.064, .41, -.014)), contact=.5); f.add('coil', [ring((.0535 + .0006 * k, .292 + .012 * k, -.011), .0118 - .0006 * k, .0030, 10, 5) for k in range(4)], 'brass', 'ant', line=.6, contact=.4); f.add('bulb', globe((.066, .424, -.014), .0190, 12, 8), 'bulb', 'ant1')
    f.add('knobs', [turned([(0, 0), (.0230, 0), (.0240, .008), (.0200, .022), (0, .024)], 14, at=(-.044, .272, 0), shape=lambda a, y: 1 + .05 * np.cos(a * 7))], 'pink', 'knob', contact=.5); f.add('ptt', rounded((.018, .070, .046), .006, at=(-.092, .160, 0)), 'pink', 'body', contact=.5)
    f.add('strap', pipe([(-.090, .236, -.010), (-.122, .222, -.004), (-.136, .170, .004), (-.128, .110, -.002), (-.104, .066, -.012), (-.088, .046, -.010)], .0085, 6, 13, flat=.45, up=(0, 0, 1)), 'strap', Chain(['strap', 'strap1'], (-.10, .06, -.01)), wobble=.4); f.add('clip', rounded((.050, .120, .014), .005, at=(0, .150, -.062), deg=(5, 0, 0)), 'brass', 'body', contact=.5)
    f.coat('case', '#ffb01f', shade='#c8481c', hi='#fff0a0', shine=.06, scuff=.7); f.coat('rubber', '#4a3090', shade='#1e1050', hi='#a890f0', shine=.10); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#ff3f7c', shade='#a00f4a', hi='#ffd0dc', shine=.4); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.4); f.coat('brass', '#ffd84a', shade='#a8601c', shine=.6); f.coat('bulb', '#ff3a2a', shade='#a00f3a', hi='#ffe0c0', shine=.5, glow=.6); f.coat('pink', '#28c8c8', shade='#1a5cb0', hi='#d0fff4', shine=.3); f.coat('strap', '#ff4fb0', shade='#8f1a8c')

    @f.under
    def pat(t): P = t.P; t.fill(t.at('throat') * t.bands(np.hypot(P[:, 0], (P[:, 1] - .092) / .6), .016, .4), '#a81a5a'); t.fill(t.at('case') * (np.abs(P[:, 1] - .150) < .004) * (np.abs(P[:, 2]) < .044), '#c8481c'); t.fill(t.at('strap') * t.bands(P[:, 1] + P[:, 0], .022, .35), '#ffe04a')

    def tape(cv):
        for a in (40, -38):
            with cv.at((0, 0), 1, a): cv.shape([(-46, -10, 1), (-42, 0, 1), (-46, 10, 1), (46, 10, 1), (42, 0, 1), (46, -10, 1)], '#dfe6f4', 3, tone='#7a7ac0', smooth=False); cv.brush([(-32, 3), (30, 3)], 1.2, '#ffffff')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .008, .214, .055), (s * .034, .236, .056), (s * .070, .230, .050)], .0052, on='case', depth=.03, taper=(.1, .4)); [t.stroke([(s * (.052 + .009 * k), .150 - .006 * k, .052), (s * (.050 + .009 * k), .140 - .006 * k, .052)], .0016, on='case', depth=.02) for k in range(3)]
        t.decal((.060, .140, -.05), (0, 0, -1), .080, tape, on='case', depth=.02); t.decal((-.086, .200, 0), (-1, 0, 0), .06, tape, on='case', depth=.015); t.stroke([(.086, .10, .030), (.088, .115, .005), (.086, .105, -.010), (.086, .125, -.030)], .0018, on='case', depth=.02)

    def talk(p, t, u):
        o = max(0., .55 * abs(np.sin(TAU * u * 3)) + .45 * abs(np.sin(TAU * u * 5 + .6))) * (1 - .8 * bump(u, .86, 1.0)); p.squash('body', 1 + .05 * wave(u, 4)).rot('body', 4 * wave(u, 2), 7 * wave(u, 1), 5 * wave(u, 2, .2)).move('jaw', y=-.022 * o, z=.004 * o).size('mouth', 1 + .10 * (1 - o), 1 + .10 * o, 1); p.rot('ant', 8 * wave(u, 4, .1), 0, 10 * wave(u, 2, .1)).rot('ant1', 12 * wave(u, 4, -.05), 0, 16 * wave(u, 2, -.05)).rot('strap', 0, 0, 10 * wave(u, 2, .1)).rot('strap1', 0, 0, 14 * wave(u, 2, -.05)).rot('knob', 0, 40 * wave(u, 1), 0)
        for n in 'LR': p.rot('lid' + n, 24 * wave(u, 2, .3) + 60 * bump(u, .40, .47)).rot('eye' + n, 0, 10 * wave(u, 1), 0)
    f.clip('idle', 3., loop=True, fn=lambda p, t, u: p.squash('body', 1 + .015 * wave(u, 1)).rot('ant', 0, 0, 3 * wave(u, 1)).rot('ant1', 0, 0, 5 * wave(u, 1, -.1)).move('jaw', y=.010).rot('lidL', 34 + 50 * bump(u, .6, .66)).rot('lidR', 34 + 50 * bump(u, .6, .66)).rot('strap', 0, 0, 3 * wave(u, 1))); f.clip('talk', 1.6, loop=True, fn=talk); return f


@scene
def dryer_door():
    f = S('dryer_door', 1.0, 1, 'open shut thump', height=1.0, pen=.0040, extra=dict(hinge='+x'), show=dict(far=3, lift=1.1, views=((0, 6), (40, 12), (-50, 10), (180, 6)), close=dict(yaw=20, pitch=8, zoom=1.1), close2=dict(yaw=10, pitch=12, zoom=.8, clip='open', frame=99), strip=(18, 10)))
    H = .485; f.bone('door', 'root', (H, 0, .020)); f.bone('glass', 'door', (0, 0, .050)); f.bone('eyes', 'glass', (0, .02, .060))
    f.add('drum', turned([(0, -.030), (.400, -.030), (.4300, 0), (.4300, .012), (.390, .012), (.370, -.012), (0, -.020)], 26, zones=['tin'] * 4 + ['dark'] * 2, **Z), 'tin', 'root', contact=.3)
    f.add('ring', turned([(0, .012), (.150, .010), (.330, .014), (.440, .016), (.455, .032), (.450, .060), (.425, .078), (.375, .084), (.345, .070), (.336, .030), (0, .030)], 34, zones=['back'] * 3 + ['chrome'] * 6 + ['back'], **Z), 'chrome', 'door', dens=1.05)
    f.add('glass', turned([(0, .020), (.342, .020), (.350, .050), (.310, .088), (.220, .122), (.110, .140), (0, .145)], 30, zones=['wash'] * 2 + ['glass'] * 4, **Z), 'glass', 'glass', contact=.4, dens=1.2)
    f.add('hinge', sum([[rounded((.090, .070, .036), .010, at=(H - .024, y, .030)), pipe([(H + .002, y - .055, .040), (H + .002, y + .055, .040)], .018, 9, 3)] for y in (-.170, .170)], []), 'brass', 'door', contact=.4); f.add('grip', merge(pipe([(-.440, -.085, .060), (-.470, -.080, .105), (-.470, .080, .105), (-.440, .085, .060)], .0165, 8, 9)), 'pink', 'door', contact=.4)
    f.eye('eyeL', (-.090, .055, .118), .082, 'eyes', deg=(-2, -6, 0), flat=.60, iris='#8dff2a', pupil=.34, irisr=.60, white='#fffbe8', lid='#ff5fa8', lidopen=22, lidtilt=-16, glow=.6, veins=6, dens=1.4); clean(f, 'eyeL'); f.deepen(1.12, 'lidL')
    f.add('bolts', same([turned([(0, 0), (.018, 0), (.015, .010), (0, .013)], 8, at=(np.sin(a) * .402, np.cos(a) * .402, .079), **Z) for a in np.arange(8) / 8 * TAU + .39]), 'brass', 'door', line=.6, contact=.4)
    f.coat('tin', '#a8c4d8', shade='#4a4ca0', shine=.3); f.coat('dark', '#3a2070', shade='#140830', light=0); f.coat('chrome', '#ccdcf4', shade='#5058b0', hi='#ffffff', shine=.35, scuff=.4); f.coat('back', '#7a5ae0', shade='#3a1c8c', shine=.05, ao=.1, dots=.4); f.coat('wash', '#3a1a70', shine=0, light=0); f.coat('glass', '#3a1a78', shade='#1c0a4c', shine=.05, light=0, glow=.35, crease=0, ao=.2, dots=0, solid=0); f.coat('brass', '#ffc02a', shade='#b0501c', hi='#fff0a8', shine=.6); f.coat('pink', '#ff4fb0', shade='#8f1a8c', hi='#ffd0ea', shine=.3)

    def socks(cv):
        cv.put(cv.mask(ellipse((0, 0), 50)), '#2a1260')
        for k, (c, d) in enumerate((('#ff4f9c', '#ffffff'), ('#ffd22a', '#e0641c'), ('#5af0ff', '#2a7ad8'), ('#ff7a2a', '#ffe04a'), ('#8df03a', '#1f9c5a'))):
            with cv.at((0, 0), 1, 72 * k + 8): cv.shape([(9, 18), (6, 34), (-8, 42), (-26, 40), (-32, 30), (-24, 25), (-12, 28), (-8, 16), (0, 13)], c, 1.8); [cv.brush([(-7 + 1 * j, 19 + 7 * j), (9 - 2 * j, 21 + 7 * j)], 3.2, d, taper=(0, 0)) for j in (0, 1, 2)]; cv.shape([(-26, 40), (-32, 30), (-24, 25), (-19, 32)], d, 1.6)
        for a in (20, 140, 260): cv.brush([(47 * np.cos(np.radians(a + q)), 47 * np.sin(np.radians(a + q))) for q in (0, 25, 50)], 1.4, '#8a6af0')

    @f.under
    def hole(t): r = np.hypot(t.P[:, 0], t.P[:, 1]); b = t.at('back'); t.fill(b * t.bands(r, .11, .30), '#ff5fa8'); t.fill(b * (r < .06), '#ffd23a'); d = t.at('dark'); t.fill(d * t.bands(r, .075, .16), '#6a4ac0'); a = np.arctan2(t.P[:, 0], t.P[:, 1]); t.fill(d * (np.hypot((np.mod(a * 14 / TAU, 1) - .5) * r * TAU / 14, np.mod(r, .075) - .045) < .012), '#0c0420')

    @f.over
    def ink(t):
        t.decal((0, 0, .15), (0, 0, 1), .690, socks, on='glass', depth=.14); a = np.linspace(-1.35, -.35, 9); t.stroke([(np.sin(q) * .285, np.cos(q) * .285, .11) for q in a], .020, '#e8f8ff', on='glass', depth=.10, taper=(.4, .4)); t.stroke([(np.sin(q) * .285, np.cos(q) * .285, .11) for q in np.linspace(-.18, 0, 4)], .016, '#e8f8ff', on='glass', depth=.10); t.stroke([(np.sin(q) * .300, np.cos(q) * .300, .10) for q in np.linspace(1.9, 2.7, 7)], .009, '#b8a0ff', on='glass', depth=.10)
        for s in (-1, 1): t.stroke([(s * .018, .120, .15), (s * .085, .165, .14), (s * .180, .140, .13)], .014, on='glass', depth=.10, taper=(.1, .4))
        t.stroke([(.17, -.23, .10), (.20, -.17, .11), (.15, -.13, .12), (.19, -.06, .12)], .0045, '#e8f8ff', on='glass', depth=.10)

    def look(p, u, k=1.):
        for n, s in (('L', -1), ('R', 1)): p.rot('eye' + n, 5 * wave(u, 1) * k, 16 * key(u, (0, 0), (.3, 0), (.36, 1), (.56, 1), (.62, -1), (.84, -1), (.9, 0), (1, 0)) * k, 0).rot('lid' + n, 80 * bump(u, .16, .22) * k)
    f.clip('idle', 3.6, loop=True, fn=lambda p, t, u: look(p, u)); sq = lambda t, a, b: float(np.exp(-9 * max(t - a, 0)) * np.sin((t - a) * b)) if t > a else 0.                                  # noqa: E731

    def thump(p, t, u): w = sq(t, 0, 42) + .7 * sq(t, .22, 42); p.rot('door', 0, 7 * abs(w), 2 * w).size('glass', 1 + .05 * w, 1 + .05 * w, 1 + .55 * abs(w)).move('eyes', z=.012 * abs(w)); [p.size('eye' + n, 1 + .22 * abs(w)).rot('lid' + n, -14 * abs(w)) for n in 'LR']
    f.clip('thump', .6, fn=thump, events=[(0., 'thump'), (.22, 'thump')]); f.clip('open', .55, fn=lambda p, t, u: [p.rot('door', 0, key(t, (0, 0), (.24, 138, 'out'), (.36, 122, 'ease'), (.46, 131, 'ease'), (.55, 128, 'ease')), 0)] + [p.rot('lid' + n, -16 * ramp(u, 0, .4)) for n in 'LR']); f.clip('shut', .45, fn=lambda p, t, u: [p.rot('door', 0, key(t, (0, 128), (.22, 0, 'in'), (.30, 9, 'out'), (.38, 0, 'in'), (.45, 0)), 0)] + [p.rot('lid' + n, 70 * bump(u, .4, .9)) for n in 'LR'], events=[(.22, 'slam')]); return f


@scene
def locker():
    f = S('locker', 2.0, 1, 'open shut', pen=.0065, show=dict(far=5, zoom=.80, close=dict(yaw=24, pitch=8, zoom=1.5, at=(0, 1.45, 0)), close2=dict(yaw=12, pitch=10, zoom=.80, clip='open', frame=99), strip=(24, 8, .82)))
    H = .238; f.bone('door', 'root', (H, 1., .238)); f.bone('hat', 'root', (0, 1.62, 0)); f.bone('tag', 'door', (-.10, .92, .27)); t_ = .024
    f.add('box', [rounded((.50, 2.0, t_), .006, at=(0, 1., -.238)), rounded((t_, 2.0, .47), .006, at=(-.238, 1., 0)), rounded((t_, 2.0, .47), .006, at=(.238, 1., 0)), rounded((.50, .040, .50), .010, at=(0, 1.985, 0)), rounded((.50, .070, .49), .010, at=(0, .035, 0)), rounded((.45, .018, .42), .004, at=(0, 1.52, 0))], 'tin', 'root', contact=.5, dens=.8)
    f.add('door', rounded((.458, 1.880, .026), .008, at=(0, 1.015, .250)), 'paint', 'door', dens=1.15, contact=.3); f.add('louver', [rounded((.250, .022, .030), .007, at=(0, y, .268), deg=(24, 0, 0)) for y in (1.66, 1.71, 1.76, .28, .33, .38)], 'paint', 'door', contact=.5, line=.8)
    f.add('handle', merge(rounded((.050, .170, .020), .007, at=(-.165, 1.02, .272)), pipe([(-.165, .97, .28), (-.165, .985, .312), (-.165, 1.055, .312), (-.165, 1.07, .28)], .011, 6, 7)), 'chrome', 'door', contact=.5); f.add('hinge', [pipe([(H, y - .05, .256), (H, y + .05, .256)], .014, 8, 3) for y in (.30, 1.02, 1.74)], 'chrome', 'door', contact=.4)
    f.add('hatb', turned([(0, 0), (.150, 0), (.155, .010), (.100, .022), (.095, .040), (.098, .110), (.080, .135), (.040, .125), (0, .130)], 18, at=(-.02, 1.53, -.01), zones=['hat'] * 3 + ['band'] + ['hat'] * 4), 'hat', 'hat', contact=.5); f.add('tie', plate([(-.018, .16), (.018, .16), (.012, .12), (.034, -.20), (0, -.26), (-.034, -.20), (-.012, .12)], .012, .004).at((.10, 1.33, .224), (0, 0, 4)), 'tie', 'door', contact=.5)
    f.add('tag', merge(ring((-.165, .945, .290), .020, .0045, 10, 5, deg=(0, 0, 90)), plate([(-.030, 0), (.030, 0), (.034, -.080), (0, -.100), (-.034, -.080)], .008, .003).at((-.165, .925, .290))), 'tag', 'tag', contact=.4, wobble=.3)
    f.coat('tin', '#3f8fb8', shade='#253a88', hi='#b8f0ff', shine=.06, scuff=.6); f.coat('paint', '#4ab8d8', shade='#2a4aa8', hi='#d0fbff', shine=.06, scuff=.8); f.coat('chrome', '#d4e0f0', shade='#5a5cb0', shine=.6); f.coat('hat', '#ff8a2a', shade='#a8301c', hi='#ffe0a0'); f.coat('band', '#5a2ad0', shade='#2a1078'); f.coat('tie', '#ff4f9c', shade='#9c1560'); f.coat('tag', '#ffe04a', shade='#e0801c', shine=.2)

    @f.under
    def inner(t):
        P = t.P; inn = t.at('tin') * (np.abs(P[:, 0]) < .228) * (P[:, 2] > -.228) * (P[:, 2] < .22) * (P[:, 1] > .06) * (P[:, 1] < 1.96); t.fill(inn, '#ffb85a'); t.fill(inn * t.bands(P[:, 1], .12, .5, .0), '#ffa03a'); b = t.at('door') * (P[:, 2] < .243); t.fill(b, '#7ad0e0')
        d = t.at('door') * (P[:, 2] > .255); t.fill(d * t.line(np.maximum(np.abs(P[:, 0]) - .195, np.abs(P[:, 1] - 1.015) - .905), .0060), '#2a6ac0'); t.fill(t.at('tie') * t.bands(P[:, 1] + P[:, 0], .070, .4), '#ffe04a')

    def honest(cv):
        """A friendly face made of dents: this one keeps your things and nothing else."""
        for s in (-1, 1): cv.brush([(s * 10, 16), (s * 21, 25), (s * 33, 16)], 3.6); cv.brush([(s * 12, 34), (s * 24, 38), (s * 36, 33)], 2.4)
        cv.brush([(-32, -8), (-16, -22), (0, -26), (16, -22), (32, -8)], 4.2, taper=(.2, .2)); cv.brush([(-37, -4), (-30, -7)], 2.6); cv.brush([(37, -4), (30, -7)], 2.6); [cv.put(cv.mask(ellipse((s * 38, 4), 6, 4)), '#ff8ab0') for s in (-1, 1)]

    def photo(cv): cv.shape([(-36, -44, 1), (-34, 44, 1), (36, 42, 1), (34, -46, 1)], '#fff8e8', 2.4); cv.shape([(-27, -20, 1), (-26, 36, 1), (28, 35, 1), (27, -21, 1)], '#8a5af0', 1.6); cv.shape([(-16, -20), (-18, 8), (0, 20), (18, 8), (16, -20)], '#ffc21f', 1.8); [cv.put(cv.mask(ellipse((s * 7, 4), 3.4)), INK) for s in (-1, 1)]; cv.brush([(-8, -7), (0, -11), (8, -7)], 2.2)

    def heart(cv): cv.shape([(0, -34, 1), (-34, 4), (-24, 30), (0, 16, 1), (24, 30), (34, 4)], '#ff3f7c', 4, tone='#a00f4a'); cv.brush([(-20, 12), (-14, 20)], 4, '#ffffff')

    @f.over
    def ink(t):
        t.decal((0, 1.36, .263), (0, 0, 1), .400, honest, on='door', depth=.02); t.decal((-.09, 1.34, .237), (0, 0, -1), .200, photo, on='door', depth=.012); t.decal((.12, .62, .263), (0, 0, 1), .130, heart, on='door', depth=.02); t.stroke([(-.17, .50, .263), (-.12, .60, .263), (-.15, .66, .263), (-.09, .78, .263)], .0042, on='door', depth=.02)
        for s in (-1, 1): t.stroke([(s * .25, .30, -.10), (s * .25, .42, 0), (s * .25, .38, .12)], .0050, on='box', depth=.02); t.stroke([(s * .25, 1.30, -.12), (s * .25, 1.36, .04)], .0040, on='box', depth=.02)
    f.still(); op = lambda t: key(t, (0, 0), (.26, 122, 'out'), (.42, 104, 'ease'), (.55, 112, 'ease'), (.7, 110, 'ease')); f.clip('open', .7, fn=lambda p, t, u: p.rot('door', 0, op(t), 0).rot('tag', 0, 0, 26 * np.sin(t * 16) * np.exp(-t * 3.5) * (t < .7)).rot('hat', 0, 0, 5 * bump(u, .3, .8)), events=[(.02, 'latch')]); f.clip('shut', .5, fn=lambda p, t, u: p.rot('door', 0, key(t, (0, 110), (.24, 0, 'in'), (.31, 6, 'out'), (.38, 0, 'in'), (.5, 0)), 0).rot('tag', 0, 0, 22 * np.sin(t * 18) * float(ss(.2, .24, t)) * float(1 - ss(.26, .5, t))), events=[(.24, 'slam')]); return f


@scene
def bell():
    f = S('bell', .22, 0, 'ring hit', height=.20, pen=.0013, outline=.6, light=(-.4, .7, .6), show=dict(far=3, close=dict(yaw=20, pitch=14, zoom=1.2), close2=dict(yaw=-40, pitch=35, zoom=1.2), strip=(18, 14)))
    f.bone('dome', 'root', (0, .034, 0)); f.bone('knob', 'dome', (0, .140, 0)); f.bone('jaw', 'dome', (0, .040, .08))
    f.add('base', turned([(0, 0), (.098, 0), (.104, .006), (.102, .016), (.088, .024), (.060, .030), (0, .030)], 24), 'wood', 'root', contact=.5); f.add('dome', turned([(0, .030), (.094, .030), (.101, .033), (.1005, .041), (.0965, .056), (.0895, .073), (.0795, .090), (.0660, .106), (.0490, .119), (.0290, .128), (.0120, .1315), (0, .132)], 32), 'chrome', 'dome', dens=1.2)
    f.add('knob', turned([(0, .122), (.0100, .122), (.0095, .146), (.0230, .150), (.0265, .158), (.0200, .170), (0, .174)], 14, zones=['chrome'] * 2 + ['knob'] * 4), 'knob', 'knob', contact=.4)
    f.eye('eyeL', (-.0330, .0900, .0640), .0245, 'dome', deg=(-8, -10, 0), flat=.70, iris='#ff3f8c', pupil=.32, irisr=.60, white='#fffbe8', lid='#ffb01f', lidopen=22, lidtilt=-18, glow=.5, veins=5, dens=1.4); clean(f, 'eyeL'); f.deepen(1.10, 'lidL')
    f.add('teeth', teeth([(-.058, .057, .0850), (-.030, .051, .0985), (0, .049, .1030), (.030, .051, .0985), (.058, .057, .0850)], 7, [.014, .021, .017, .021, .014], (0, -1, .22), .0078, jitter=.15, shrink=0), 'bone', 'dome', contact=0, line=.7); f.add('lip', pipe([(-.064, .062, .0790), (-.032, .0560, .0960), (0, .0540, .1010), (.032, .0560, .0960), (.064, .062, .0790)], .0066, 7, 15), 'lip', 'dome', contact=.4)
    f.add('feet', [globe((np.sin(a) * .078, .004, np.cos(a) * .078), (.016, .012, .016), 8, 6) for a in np.arange(3) / 3 * TAU], 'rubber', 'root')
    f.coat('chrome', '#ffc62a', shade='#c8501c', hi='#ffee9a', shine=.10, scuff=.3); f.coat('wood', '#5a2ad0', shade='#2a1078', hi='#c0a0ff', shine=.2); f.coat('knob', '#ff3a4a', shade='#a00f3a', hi='#ffd0c0', shine=.6); f.coat('bone', '#ffffff', shade='#e6b46a', shine=.4, ao=.2, light=.5); f.coat('lip', '#ff3f7c', shade='#a00f4a', shine=.4); f.coat('rubber', '#3a2470', shade='#180c3c')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .008, .104, .082), (s * .032, .122, .062), (s * .060, .112, .044)], .0044, on='dome', depth=.03, taper=(.1, .4)); t.stroke([(s * .066, .066, .072), (s * .072, .058, .070), (s * .070, .050, .072)], .0018, on='dome', depth=.03)
        t.stroke([(np.sin(a) * .097, .036, np.cos(a) * .097) for a in np.linspace(2.4, 3.9, 9)], .0020, on='dome', depth=.02); t.stroke([(-.050, .105, -.052), (-.066, .086, -.050), (-.074, .070, -.052)], .0040, '#fffbe0', on='dome', depth=.03)

    def ding(p, t, u, n=1):
        w = np.sin(t * 60) * np.exp(-t * 6); h = bump(t, 0, .12) + (bump(t, .20, .32) if n > 1 else 0); p.move('knob', y=-.016 * h).squash('dome', 1 - .16 * h + .08 * w).rot('dome', 0, 0, 7 * w)
        for q in 'LR': p.size('eye' + q, 1 + .20 * abs(w) + .10 * bump(u, .1, .6)).rot('lid' + q, -16 * bump(u, .05, .7) + 40 * h)
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: [p.rot('lid' + n, 80 * bump(u, .42, .48) + 10).rot('eye' + n, 0, 14 * key(u, (0, 0), (.5, 0), (.55, 1), (.7, 1), (.75, -1), (.9, -1), (.95, 0), (1, 0)), 0) for n in 'LR'])
    f.clip('ring', .8, fn=lambda p, t, u: ding(p, t, u, 2), events=[(0., 'ding'), (.2, 'ding')]); f.clip('hit', .7, fn=ding, events=[(0., 'ding')]); return f


@scene
def drumkit():
    f = S('drumkit', 2.5, 1, 'rise play', height=1.95, tex=2048, pen=.0100, outline=1.2, light=(-.4, .72, .56), tris=(4000, 14000), show=dict(far=7, views=((0, 4), (38, 12), (90, 6), (180, 10)), close=dict(yaw=14, pitch=6, zoom=1.45, at=(0, .95, .3)), close2=dict(yaw=-38, pitch=26, zoom=1.35, at=(0, 1.2, 0)), strip=(16, 8), stripbox=((-1.3, 0, -.6), (1.3, 2.4, .7))))
    KY, KZ = .660, .420; f.bone('kit', 'root', (0, 0, 0)); f.bone('kick', 'kit', (0, .10, 0)); f.bone('mouth', 'kick', (0, .585, KZ)); f.bone('jaw', 'mouth', (0, .585, KZ)); f.bone('tongue', 'jaw', (0, .42, KZ + .02)); f.bone('tongue1', 'tongue', (0, .34, KZ + .16))
    for s, n in ((-1, 'L'), (1, 'R')):
        f.bone('tom' + n, 'kick', (s * .300, 1.22, .10)); f.bone('ftom' + n, 'kit', (s * .860, .10, .10)); f.bone('brow' + n, 'kit', (s * .470, 1.640, .10)); f.bone('ride' + n, 'kit', (s * .930, 1.330, -.06)); f.bone('fjaw' + n, 'ftom' + n, (s * .860, .36, .42))
        for k, q in enumerate(((.200, .90, -.36), (.420, 1.30, -.52), (.700, 1.70, -.46), (.800, 1.86, -.16))): f.bone('arm%d%s' % (k, n), 'kit' if k == 0 else 'arm%d%s' % (k - 1, n), (s * q[0], q[1], q[2]))
    # the big one: a kick drum with a mouth
    f.add('kick', turned([(0, -.300), (.500, -.300), (.545, -.306), (.585, -.300), (.585, -.225), (.548, -.215), (.548, .215), (.585, .225), (.590, .300), (.560, .312), (.520, .300), (.505, .262), (0, .270)], 40, zones=['head', 'hoop', 'hoop', 'hoop', 'hoop', 'shell', 'hoop', 'hoop', 'hoop', 'hoop', 'hoop', 'head'], **Z).at((0, KY, .10)), 'shell', 'kick', dens=1.0, contact=.5)
    oval = lambda a, rx, ry, z: (np.cos(a) * rx, .585 + np.sin(a) * ry, KZ + z)                                                  # noqa: E731
    f.add('hole', turned([(0, -.012), (.36, -.012), (.36, .010), (.20, -.002), (0, -.004)], 28, scale=(1, 1, .62), edge=99).at(deg=(90, 0, 0)).at((0, .585, KZ - .038)), 'throat', 'mouth', contact=0, line=.4)
    f.add('lipU', pipe([oval(a, .390, .250, -.022 - .02 * abs(np.cos(a))) for a in np.linspace(-.05, np.pi + .05, 17)], [.030] + [.044] * 15 + [.030], 9, 19), 'lip', 'mouth', contact=.4); f.add('lipD', pipe([oval(a, .392, .250, -.018 - .02 * abs(np.cos(a))) for a in np.linspace(.05, -np.pi - .05, 17)], [.030] + [.047] * 15 + [.030], 9, 19), 'lip', 'jaw', contact=.4)
    f.add('teethU', teeth([oval(a, .345, .210, .002) for a in np.linspace(2.90, .24, 9)], 9, [.10, .17, .13, .20, .15, .20, .13, .17, .10], (0, -1, .16), .040, jitter=.12, shrink=0, skip=(6,)), 'bone', 'mouth', contact=.15, line=.8); f.add('gold', horn((.150, .790, KZ + .004), (.158, .640, KZ + .040), .040, (0, 0, .01), 6, 4), 'hoop', 'mouth', contact=.15, line=.8)
    f.add('teethD', teeth([oval(a, .335, .205, .002) for a in np.linspace(-2.86, -.28, 9)], 8, [.09, .14, .11, .16, .16, .11, .14, .09], (0, 1, .16), .038, jitter=.12, shrink=0), 'bone', 'jaw', contact=.15, line=.8)
    f.add('tongue', pipe([(0, .440, KZ - .02), (0, .430, KZ + .06), (.004, .365, KZ + .13), (.02, .265, KZ + .15), (.05, .180, KZ + .19)], [.10, .115, .11, .09, .05], 10, 11, flat=.30, up=(0, 1, .3)), 'tongue', Chain(['tongue', 'tongue1'], (.05, .18, KZ + .19)), contact=.4)
    f.add('bulbs', same([globe((np.sin(a) * .572, KY + np.cos(a) * .572, .424), .0270, 7, 5) for a in np.arange(16) / 16 * TAU + .196]), 'bulb', 'kick', line=.6, contact=.3); f.add('spurL', brace((-.46, .36, .30), (-.66, .015, .46), .020), 'chrome', 'kick'); f.mirror('spurL')
    # two toms with an eye each, cymbals for brows
    tilt = (24, -10, 8); f.add('tomL', turned([(0, -.150), (.205, -.150), (.222, -.145), (.222, -.110), (.208, -.105), (.208, .105), (.224, .110), (.224, .148), (.206, .154), (.200, .140), (0, .142)], 26, zones=['head', 'hoop', 'hoop', 'hoop', 'shell2', 'hoop', 'hoop', 'hoop', 'hoop', 'head']).at((-.300, 1.330, .160), tilt), 'shell2', 'tomL', contact=.5); f.mirror('tomL')
    f.eye('eyeL', (-.292, 1.318, .272), .172, 'tomL', deg=(2, -8, 0), flat=.72, iris='#ffd21f', pupil=.30, irisr=.60, white='#fffbe8', lid='#29c7d6', lidopen=26, lidtilt=-20, glow=.5, veins=9, dens=1.5, n=18); clean(f, 'eyeL'); f.deepen(1.08, 'lidL')
    f.add('mount', [brace((0, 1.16, .02), (0, 1.36, .02), .030, 7), brace((-.20, 1.33, .02), (.20, 1.33, .02), .020)], 'chrome', 'kick')
    saw = lambda n, d: (lambda a, y: 1 - d * np.mod(a * n / TAU, 1.))                                                             # noqa: E731
    cym = lambda R, n: turned([(0, -.006), (R * .30, -.010), (R * .94, -.030), (R, -.032), (R * .97, -.020), (R * .32, .006), (R * .22, .030), (R * .10, .044), (0, .046)], n * 4, shape=saw(n, .13), edge=40)                     # noqa: E731
    f.add('browL', cym(.400, 9).at((-.470, 1.690, .120), (16, 0, -22)), 'brass', 'browL', dens=1.1); f.mirror('browL'); f.add('rideL', cym(.340, 9).at((-.930, 1.375, -.060), (10, 0, 14)), 'brass', 'rideL', dens=1.1); f.mirror('rideL')
    f.add('nutL', [globe((-.462, 1.752, .134), (.030, .036, .030), 8, 6), globe((-.940, 1.436, -.052), (.030, .036, .030), 8, 6)], 'lip', lambda V: {'browL': (V[:, 0] > -.7) * 1., 'rideL': (V[:, 0] <= -.7) * 1.}, line=.8); f.mirror('nutL')
    f.add('standL', [brace((-.470, 1.66, .10), (-.545, .55, -.14), .017), brace((-.930, 1.34, -.06), (-.800, .45, -.30), .017)] + [brace((-.545, .57, -.14), (-.545 + np.sin(a) * .26, .012, -.14 + np.cos(a) * .26), .014) for a in (.6, 2.7, 4.8)] + [brace((-.800, .47, -.30), (-.800 + np.sin(a) * .24, .012, -.30 + np.cos(a) * .24), .014) for a in (2.0, 3.6, 5.2)], 'chrome', 'kit', contact=.4); f.mirror('standL')
    # floor toms with faces of their own
    f.add('ftomL', turned([(0, .125), (.300, .125), (.322, .130), (.322, .175), (.304, .180), (.304, .575), (.322, .580), (.324, .632), (.300, .640), (.292, .622), (0, .626)], 30, zones=['head', 'hoop', 'hoop', 'hoop', 'shell3', 'hoop', 'hoop', 'hoop', 'hoop', 'head']).at((-.860, 0, .100)), 'shell3', 'ftomL', contact=.5); f.mirror('ftomL')
    f.add('legL', [pipe([(-.860 + np.sin(a) * .335, .50, .100 + np.cos(a) * .335), (-.860 + np.sin(a) * .345, .12, .100 + np.cos(a) * .345), (-.860 + np.sin(a) * .385, .016, .100 + np.cos(a) * .385)], .017, 6, 4) for a in (1.0, 2.9, 4.9)], 'chrome', 'ftomL', contact=.4); f.mirror('legL')
    f.add('fangL', teeth([(-1.01, .330, .374), (-.94, .318, .404), (-.86, .314, .412), (-.78, .318, .404), (-.71, .330, .374)], 6, [.05, .08, .06, .08, .06, .05], (0, 1, .10), .024, jitter=.2, shrink=0), 'bone', 'fjawL', contact=0, line=.7); f.mirror('fangL'); f.add('flipL', pipe([(-1.035, .345, .362), (-.95, .312, .402), (-.86, .304, .414), (-.77, .312, .402), (-.685, .345, .362)], .022, 7, 11), 'lip2', 'fjawL', contact=.4); f.mirror('flipL')
    # the drummer: two tentacles, nobody attached
    A = ['arm0L', 'arm1L', 'arm2L', 'arm3L']; path = [(-.170, .82, -.300), (-.240, .98, -.420), (-.420, 1.30, -.520), (-.620, 1.58, -.520), (-.720, 1.76, -.400), (-.800, 1.86, -.160), (-.790, 1.90, .020)]; f.add('armL', pipe(path, [.105, .100, .088, .074, .062, .050, .036], 10, 17), 'skin', Chain(A, path[-1])); f.mirror('armL')
    f.add('suckL', [globe(np.asarray(p, float), (r, r * .8, r), 7, 5) for p, r in (((-.260, 1.120, -.390), .034), ((-.380, 1.300, -.440), .032), ((-.520, 1.480, -.452), .029), ((-.640, 1.620, -.424), .026), ((-.720, 1.720, -.330), .023))], 'suck', Chain(A, path[-1]), line=.6, contact=.3); f.mirror('suckL')
    f.add('stickL', pipe([(-.835, 1.90, -.330), (-.800, 1.885, -.100), (-.745, 1.900, .300), (-.733, 1.904, .380), (-.728, 1.906, .420)], [.022, .021, .015, .022, .014], 7, 8), 'wood', 'arm3L'); f.mirror('stickL'); f.add('curlL', ring((-.795, 1.888, -.030), .032, .026, 10, 7, deg=(90, 8, 0)), 'skin', 'arm3L', line=.8); f.mirror('curlL'); f.add('base', turned([(0, .62), (.300, .62), (.330, .72), (.260, .86), (.120, .92), (0, .93)], 16, at=(0, .12, -.300), scale=(1, .9, .55)), 'skin', 'kit')
    f.coat('shell', '#ff2f6e', shade='#96125e', hi='#ffb0c8', shine=.10); f.coat('shell2', '#22b8d0', shade='#1c4a9c', hi='#c8fff4', shine=.10); f.coat('shell3', '#ff7a1f', shade='#b02a2a', hi='#ffe09a', shine=.06); f.coat('hoop', '#ffc62a', shade='#b8501c', hi='#fff4b0', shine=.30); f.coat('head', '#ffeec0', shade='#e08a5a', shine=.03, scuff=.5); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#ff4f9c', shade='#a00f5a', hi='#ffd8ea', shine=.35); f.coat('lip2', '#8a3af0', shade='#4a1490', hi='#e0c0ff', shine=.35); f.coat('bone', '#fffbe8', shade='#e6a85a', shine=.35); f.coat('tongue', '#ff6a7a', shade='#b01a5a', hi='#ffd0c8', shine=.20)
    f.coat('bulb', '#fff2a0', shade='#ffb03a', shine=.3, glow=.9); f.coat('chrome', '#c4d2ec', shade='#4a50a8', shine=.5); f.coat('brass', '#ffcf3a', shade='#c0561c', hi='#fffac0', shine=.12); f.coat('skin', '#7a3af0', shade='#34128a', hi='#d8b0ff', shine=.12); f.coat('suck', '#ffa8dc', shade='#c04a9c', shine=.2); f.coat('wood', '#ffb060', shade='#a84a28', hi='#fff0c8')

    @f.under
    def pat(t):
        P = t.P; k = t.at('shell'); a = np.arctan2(P[:, 0], P[:, 1] - KY); g = np.minimum(np.mod(a * 12 / TAU, 1), 1 - np.mod(a * 12 / TAU, 1)) * 2; t.fill(k * (np.abs(P[:, 2] - .10) < .19 * g), '#ffd23a'); t.fill(t.at('throat') * t.bands(np.hypot(P[:, 0], (P[:, 1] - .585) / .62), .10, .45), '#a8145a')
        for s in (-1, 1): e = np.hypot(P[:, 0] - s * .860, P[:, 2] - .10); t.fill(t.at('shell3') * (e > .2) * (P[:, 1] > .575 - .10 * np.abs(np.sin(np.arctan2(P[:, 0] - s * .860, P[:, 2] - .10) * 5)) - .02), '#ffe04a')
        for c, R in (((.470, 1.690, .120), .4), ((.930, 1.375, -.060), .34)): r = np.sqrt((np.abs(P[:, 0]) - c[0]) ** 2 + (P[:, 1] - c[1]) ** 2 + (P[:, 2] - c[2]) ** 2); t.fill(t.at('brass') * (r < R * 1.03) * t.bands(r, R / 5.5, .10), '#d8741c')

    def star(cv): cv.shape([(np.sin(k * TAU / 10) * (46 if k % 2 == 0 else 20), np.cos(k * TAU / 10) * (46 if k % 2 == 0 else 20), 1) for k in range(10)], '#29c7d6', 4, tone='#1c4a9c')

    def eyes2(cv):
        """Little eyes for the floor toms."""
        for s in (-1, 1):
            with cv.at((s * 22, 0)): cv.shape(ellipse((0, 0), 17, 19), '#fffbe8', 3.4); cv.put(cv.mask(ellipse((-s * 4, -3), 8.5)), '#ff2f6e'); cv.put(cv.mask(ellipse((-s * 5, -4), 4.6)), INK); cv.put(cv.mask(ellipse((-s * 1, 1), 2.2)), '#ffffff'); cv.brush([(-s * 20, 12), (0, 19), (s * 22, 29)], 6.5, taper=(.1, .3))

    @f.over
    def ink(t):
        t.decal((0, KY, -.21), (0, 0, -1), .78, star, on='kick', depth=.05); t.decal((-.860, .465, .42), (0, 0, 1), .34, eyes2, on='ftomL', depth=.10)
        for s in (-1, 1):
            t.stroke([(s * .030, .965, KZ - .05), (s * .062, .985, KZ - .05), (s * .074, .950, KZ - .05), (s * .050, .925, KZ - .05)], .017, on='kick', depth=.05, taper=(.1, .5)); [t.stroke([(s * (.13 + .055 * k), .925 - .020 * k, KZ - .05), (s * (.17 + .062 * k), .985 - .022 * k, KZ - .05), (s * (.16 + .066 * k), 1.035 - .030 * k, KZ - .05)], .011, on='kick', depth=.05, taper=(.2, .6)) for k in range(3)]; [t.stroke([(s * (.415 + .02 * k), .47 - .05 * k, KZ - .05), (s * (.450 + .012 * k), .44 - .05 * k, KZ - .05)], .010, on='kick', depth=.05) for k in range(3)]
        t.stroke([(0, .43, KZ + .10), (.004, .38, KZ + .17), (.018, .28, KZ + .18), (.04, .21, KZ + .21)], .012, '#c8245a', on='tongue', depth=.06)
        for k in range(7): u = k / 7; q = np.array(path[1]) * (1 - u) + np.array(path[4]) * u + (0, .05 * np.sin(u * 3), 0); dab(t, q + (-.05, .06, -.06), .030, '#b88aff', 'armL')

    def beat(p, u, k=1.):
        """One bar of four: kick on every beat, the arms turn about."""
        b = lambda ph=0., w=.5: float(np.exp(-((np.mod(u * 4 + ph, 1.)) * 3.2)) * (1 - np.exp(-np.mod(u * 4 + ph, 1.) * 40)))      # noqa: E731
        K = b() * k; p.size('kick', 1 + .050 * K, 1 - .045 * K, 1 + .10 * K).move('jaw', y=-.115 * K * 1.1 - .02 * k, z=.02 * K).move('mouth', y=.025 * K).rot('jaw', 6 * K).rot('tongue', -16 * K + 10 * wave(u, 4) * k, 14 * wave(u, 2) * k).rot('tongue1', -34 * K, 22 * wave(u, 2, -.1) * k, 18 * wave(u, 2, -.1) * k).move('kit', y=.018 * K)
        for s, n, ph in ((-1, 'L', 0), (1, 'R', .5)):
            h = np.mod(u * 4 / 2 + ph, 1.); d = key(h, (0, 1), (.16, .55, 'out'), (.52, -.55, 'ease'), (.80, -.70, 'ease'), (1, 1, 'in')) * k; w = float(np.exp(-h * 4.5)) * k; q = np.mod(u * 4 + .5, 1.)
            p.rot('arm0' + n, 6 * d, 0, s * 5 * d).rot('arm1' + n, 8 * d, 0, s * 4 * d).rot('arm2' + n, 14 * d + 6 * wave(u, 2, ph) * k, 0, s * 4 * wave(u, 2, ph) * k).rot('arm3' + n, 38 * d, 0, 0); p.rot('ride' + n, 20 * w * np.cos(h * 40), 0, s * 12 * w * np.cos(h * 34)); p.rot('brow' + n, -8 * K * np.cos(u * 60), 0, s * (10 * K - 5 * wave(u, 4)) * 1.); p.move('tom' + n, y=.030 * K).rot('tom' + n, -6 * K, 0, s * 5 * wave(u, 2) * k); p.squash('ftom' + n, 1 + .10 * float(np.exp(-q * 4)) * np.cos(q * 14) * k).move('fjaw' + n, y=-.045 * (1 - q) ** 2 * k)
            p.size('eye' + n, 1 + .10 * K).rot('eye' + n, 7 * wave(u, 2, .2) * k, 14 * wave(u, 1) * k).rot('lid' + n, -20 * K)

    def rise(p, t, u):
        y = key(t, (0, -2.60), (.62, .16, 'out'), (.78, -.02, 'ease'), (.90, .02, 'ease'), (1.0, 0, 'ease'), (1.6, 0)); p.move('root', y=y); o = ramp(t, .95, 1.20); sh = float(np.exp(-max(t - .74, 0) * 6) * np.sin(max(t - .74, 0) * 40)) if t > .74 else 0.; p.size('kick', 1 + .06 * sh, 1 - .08 * sh, 1)
        roar = bump(t, .98, 1.58); p.move('jaw', y=-.13 * roar + .035 * (1 - o)).rot('tongue', -14 * roar).rot('tongue1', -30 * roar)
        for s, n in ((-1, 'L'), (1, 'R')):
            p.rot('lid' + n, 100 * (1 - o) - 22 * roar).size('eye' + n, 1 + .10 * roar).rot('brow' + n, 0, 0, s * (-34 * (1 - o) + 12 * roar + 12 * sh)).rot('ride' + n, 14 * sh, 0, s * (24 * (1 - ramp(t, .7, 1.0)) + 16 * sh)); c = 1 - ramp(t, .80, 1.25); e = .8 * roar + (1 - bump(t, 1.2, 1.9)) * 0
            p.rot('arm0' + n, -10 * e, 0, s * 40 * c).rot('arm1' + n, -8 * e, 0, s * 52 * c).rot('arm2' + n, -14 * e, 0, s * 50 * c).rot('arm3' + n, -30 * e + 22 * ramp(t, 1.45, 1.6), 0, s * 40 * c); p.squash('ftom' + n, 1 - .12 * sh)
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: [p.move('jaw', y=-.012 - .012 * wave(u, 1)).size('kick', 1, 1 + .008 * wave(u, 1), 1).rot('tongue', 4 * wave(u, 1)).rot('tongue1', 6 * wave(u, 1, -.1))] + [p.rot('lid' + n, 8 + 70 * bump(u, .44, .50)).rot('eye' + n, 0, 12 * key(u, (0, 0), (.2, 0), (.26, 1), (.42, 1), (.50, -1), (.8, -1), (.86, 0), (1, 0))).rot('arm2' + n, 0, 0, s * 5 * wave(u, 1, .1 * s)).rot('arm3' + n, 8 * wave(u, 2, .2 * s), 0, 0).rot('brow' + n, 0, 0, s * 3 * wave(u, 1)) for s, n in ((-1, 'L'), (1, 'R'))])
    f.clip('rise', 1.6, fn=rise, events=[(.70, 'thud'), (1.0, 'roar')]); f.clip('play', 1.6, loop=True, fn=lambda p, t, u: beat(p, u), events=[(.4 * k, 'kick') for k in range(4)]); return f


@scene
def liftdoor():
    """The way down: a big friendly shark of a freight lift. Stand in its mouth. The floor's own arch (posts at x 2.2, beam at 3.9) stands at z 1.3."""
    f = S('liftdoor', 4.1, 1, 'open shut', height=3.9, tex=2048, pen=.0110, outline=1.2, light=(-.35, .75, .56), show=dict(far=8, zoom=.95, views=((0, 4), (34, 8), (70, 8), (180, 8)), close=dict(yaw=10, pitch=-4, zoom=2.0, at=(0, 3.2, 1.3)), close2=dict(yaw=22, pitch=8, zoom=1.0, clip='shut', frame=99), strip=(16, 6)))
    ZF = 1.30; f.bone('face', 'root', (0, 3.30, ZF)); f.bone('jaw', 'root', (0, .04, ZF)); f.bone('arrow', 'face', (0, 3.60, ZF + .20))
    for s, n in ((-1, 'L'), (1, 'R')): [f.bone('g%d%s' % (k, n), 'root', (s * (2.00 - .058 * k), 0, 1.16)) for k in range(8)]
    f.add('head', plate([(-2.00, 3.86), (2.00, 3.86), (2.00, 2.84), (1.86, 2.80), (1.50, 2.98), (.80, 3.10), (0, 3.13), (-.80, 3.10), (-1.50, 2.98), (-1.86, 2.80), (-2.00, 2.84)], .30, .030).at((0, 0, ZF - .05)), 'face', 'face', dens=1.1)
    edge = [(-1.90, 2.82), (-1.50, 2.985), (-.80, 3.105), (0, 3.135), (.80, 3.105), (1.50, 2.985), (1.90, 2.82)]; f.add('gum', pipe([(x, y, ZF + .05) for x, y in edge], .070, 9, 21), 'lip', 'face', contact=.5); f.add('teeth', teeth([(x * .975, y - .03, ZF + .05) for x, y in edge], 13, [.26, .34, .28, .40, .30, .36, .30, .36, .30, .40, .28, .34, .26], (0, -1, .04), .105, jitter=.12, shrink=0, skip=(4,)), 'bone', 'face', contact=.2)
    f.add('sill', rounded((4.00, .050, .56), .016, at=(0, .025, ZF - .10)), 'steel', 'jaw', contact=.4); f.add('teethD', [horn((x, .045, ZF + .02), (x + .01, .045 + h, ZF + .05), .060, n=6, rows=3) for x, h in ((-1.93, .26), (-1.80, .18), (1.80, .18), (1.93, .26))], 'bone', 'jaw', contact=.2)
    f.eye('eyeL', (-.98, 3.46, ZF + .10), .270, 'face', deg=(4, 0, 0), flat=.62, iris='#4affc8', pupil=.32, irisr=.60, white='#fffbe8', lid='#ff9a1f', lidopen=26, lidtilt=-14, glow=.7, veins=9, dens=1.4, n=18); clean(f, 'eyeL'); f.deepen(1.10, 'lidL')
    f.add('dial', turned([(0, .06), (.250, .06), (.285, .090), (.285, .130), (.245, .140), (.230, .115), (0, .115)], 26, zones=['steel'] * 4 + ['dial'] * 2, **Z).at((0, 3.52, ZF)), 'steel', 'face', contact=.4); f.add('arrow', plate([(-.030, .02), (-.030, -.10), (-.080, -.10), (0, -.215), (.080, -.10), (.030, -.10), (.030, .02), (0, .06)], .030, .008).at((0, 3.57, ZF + .15)), 'lamp', 'arrow', contact=.4)
    f.add('bulbs', same([globe((s * x, 3.735, ZF + .11), .050, 8, 6) for x in (.42, 1.36, 1.60, 1.84) for s in (-1, 1)]), 'lamp', 'face', contact=.3, line=.7)
    for k in range(8): f.add('bar%dL' % k, [rounded((.040, 2.72, .050), .008, at=(-(2.00 - .058 * k), 1.42, 1.16))] + ([rounded((.058, .20, .090), .012, at=(-(2.00 - .058 * k), 1.20, 1.18))] if k == 7 else []), 'gate' if k < 7 else 'lip', 'g%dL' % k, line=.8, contact=.3); f.mirror('bar%dL' % k)
    for k in range(7):
        for j in range(3):
            for d in (-1, 1): f.add('x%d%d%dL' % (k, j, d + 1), brace((-(2.00 - .058 * k), .62 + .84 * j - .30 * d, 1.16 + .034 * d), (-(2.00 - .058 * (k + 1)), .62 + .84 * j + .30 * d, 1.16 + .034 * d), .013, 4), 'steel', (lambda V, k=k: (lambda w: {'g%dL' % k: 1 - w, 'g%dL' % (k + 1): w})(np.clip((V[:, 0] + (2.00 - .058 * k)) / .058, 0, 1))), line=.6, contact=.2); f.mirror('x%d%d%dL' % (k, j, d + 1))
    f.coat('face', '#ffb01f', shade='#c8441c', hi='#fff0a0', shine=.03, scuff=.8); f.coat('lip', '#ff3f7c', shade='#a00f4a', hi='#ffd0dc', shine=.30); f.coat('bone', '#fffbe8', shade='#e6a85a', shine=.3); f.coat('steel', '#8a9cd0', shade='#3a3a90', hi='#e8f4ff', shine=.2, scuff=.4, ao=.25, light=.8); f.coat('gate', '#38d0e0', shade='#1c5cb0', hi='#d8fff8', shine=.10, ao=.25, light=.8); f.coat('dial', '#3a1a70', shade='#1c0a4c', light=0); f.coat('lamp', '#fff27a', shade='#ffb03a', shine=.3, glow=.9)

    @f.under
    def pat(t): P = t.P; t.fill(t.at('face') * (P[:, 1] > 3.80), '#3a1a70'); t.fill(t.at('steel') * (P[:, 1] < .06) * t.bands(P[:, 0] + P[:, 2], .40, .5), '#ffc21f')

    @f.over
    def ink(t):
        for s in (-1, 1):
            t.stroke([(s * .44, 3.62, ZF + .1), (s * .80, 3.80, ZF + .1), (s * 1.32, 3.74, ZF + .1)], .048, on='head', depth=.06, taper=(.1, .4)); t.stroke([(s * 1.36, 3.24, ZF + .1), (s * 1.56, 3.16, ZF + .1), (s * 1.80, 3.18, ZF + .1)], .018, on='head', depth=.06); t.stroke([(s * .62, 3.24, ZF + .1), (s * .90, 3.165, ZF + .1), (s * 1.20, 3.17, ZF + .1)], .014, on='head', depth=.06); [dab(t, (s * (1.52 + .09 * k), 3.42 - .06 * (k % 2), ZF + .1), .028, '#c8441c', 'head') for k in range(4)]
        a = np.linspace(-2.2, 2.2, 9); [t.stroke([(np.sin(q) * .175, 3.52 + np.cos(q) * .175, ZF + .115), (np.sin(q) * .210, 3.52 + np.cos(q) * .210, ZF + .115)], .010, '#ffd84a', on='dial', depth=.05) for q in a]

    def gate(p, w, lag=0.):
        for s, n in ((-1, 'L'), (1, 'R')): [p.move('g%d%s' % (k, n), x=-s * w * 1.555 * k / 7) for k in range(1, 8)]

    def blink(p, u, a, b, q=80):
        for n in 'LR': p.rot('lid' + n, q * bump(u, a, b))
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: [blink(p, u, .45, .51), p.move('arrow', y=-.018 * abs(wave(u, 2))), [p.rot('eye' + n, 6 + 10 * bump(u, .1, .9), 8 * wave(u, 1)) for n in 'LR']])
    f.clip('shut', 1.2, fn=lambda p, t, u: [gate(p, key(t, (0, 0), (.80, 1, 'in'), (.92, .955, 'out'), (1.05, 1, 'in'), (1.2, 1))), p.rot('face', 0, 0, .5 * np.sin(max(t - .8, 0) * 50) * np.exp(-max(t - .8, 0) * 8)), [p.rot('lid' + n, 34 * ramp(u, .3, .75)).rot('eye' + n, 14 * ramp(u, 0, .3)) for n in 'LR']], events=[(.8, 'clang')])
    f.clip('open', 1.0, fn=lambda p, t, u: [gate(p, key(t, (0, 1), (.62, 0, 'in'), (.72, .03, 'out'), (.84, 0, 'in'), (1., 0))), [p.rot('lid' + n, 34 * (1 - ramp(u, 0, .4))).rot('eye' + n, 14 * (1 - ramp(u, .5, 1))) for n in 'LR']], events=[(.62, 'clang')]); return f


if __name__ == '__main__': main()
