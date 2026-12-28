"""Moving scenery of floor 2 (DEATH BY CATERING): python props/scene2.py <id> [--draft] [--look] [--install]"""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import Frame, rot
import numpy as np
slab = plate                                                                                                                      # the kit's plate(): the name below belongs to the sushi


@scene
def shutter():
    """Roller shutter 4 x 4 with a face on both sides; the slats go up into the box."""
    f = S('shutter', 4.0, 2, 'open shut', tex=2048, open_=.12, pen=.0110, outline=1.2, light=(-.35, .75, .56), show=dict(far=8, zoom=.95, views=((0, 2), (34, 8), (90, 6), (180, 2)), close=dict(yaw=12, pitch=2, zoom=1.7, at=(0, 2.9, 0)), close2=dict(yaw=24, pitch=6, zoom=.95, clip='open', frame=12), strip=(14, 4)))
    N, H, Y0 = 9, .362, .245; f.bone('box', 'root', (0, 3.76, 0)); [f.bone('s%d' % k, 'root', (0, Y0 + H * (k + .5), 0)) for k in range(N)]
    f.add('rail', rounded((.140, 3.62, .100), .016, at=(-1.930, 1.81, .055)), 'steel', 'root', contact=.4); f.mirror('rail') if False else f.again('rail', 'railR', 'root', pos=(3.860, 0, 0))
    for k in range(N): f.add('slat%d' % k, rounded((3.760, H - .004, .050), .014, at=(0, Y0 + H * (k + .5), .026)), 'slat', 's%d' % k, contact=.15, line=.8, dens=1.0)
    f.add('jaw', rounded((3.760, .120, .120), .034, at=(0, .205, .040)), 'lip', 's0', contact=.4); f.add('teeth', teeth([(-1.78, .180, .070), (0, .180, .070), (1.78, .180, .070)], 15, .178, (0, -1, 0), .088, jitter=.05, shrink=0), 'bone', 's0', contact=.1, line=.8)
    f.eye('eyeL', (-.560, 3.700, .130), .200, 'box', deg=(4, 0, 0), flat=.80, iris='#ffd21f', pupil=.32, irisr=.60, white='#fffbe8', lid='#ff5fa8', lidopen=24, lidtilt=-16, glow=.7, veins=9, dens=1.3, n=16); clean(f, 'eyeL'); f.deepen(1.08, 'lidL')
    f.coat('steel', '#6a7ab8', shade='#2c2c7c', hi='#d8e8ff', shine=.2, scuff=.4); f.coat('cap', '#ffc21f', shade='#b8541c', shine=.1); f.coat('box', '#ff3f8c', shade='#9c1464', hi='#ffc0dc', shine=.05); f.coat('slat', '#2cc4cc', shade='#1c6ab0', hi='#c0fff4', shine=.03, scuff=.7, dots=.4, ao=.05, light=.3); f.coat('lip', '#ff4f7c', shade='#a00f4a', hi='#ffd0dc', shine=.2); f.coat('bone', '#fffbe8', shade='#e6a85a', shine=.3)

    @f.under
    def pat(t):
        P = t.P; s = t.at('slat'); t.fill(s * (P[:, 1] < Y0 + H * .62) * t.bands(P[:, 0] + P[:, 1], .52, .5), '#ffc21f'); t.fill(s * (P[:, 1] < Y0 + H * .62) * (1 - t.bands(P[:, 0] + P[:, 1], .52, .5)), '#2a1a5c'); t.fill(t.at('rail') * t.bands(P[:, 1] + P[:, 2], .44, .5), '#ffc21f')

    def mug(cv):
        """A bouncer: heavy brow, broken nose, a grin with a gold tooth. 100 units = 1.45 m to each side."""
        for s in (-1, 1):
            cv.shape([(s * 16, 26), (s * 30, 47), (s * 58, 52), (s * 82, 40), (s * 80, 20), (s * 58, 8), (s * 30, 10)], '#fffbe8', 4.5, tone='#e8b0a0'); cv.put(cv.mask(ellipse((s * 40, 27), 15.5)), INK); cv.put(cv.mask(ellipse((s * 40, 27), 14)), '#ffd21f'); cv.put(cv.mask(ellipse((s * 40, 27), 11)), '#ff5a1f'); cv.put(cv.mask(ellipse((s * 40, 27), 7)), INK); cv.put(cv.mask(ellipse((s * 40 + 4, 33), 3.6)), '#ffffff')
            cv.shape([(s * 8, 33, 1), (s * 32, 52), (s * 66, 60), (s * 94, 52, 1), (s * 90, 72), (s * 56, 82), (s * 22, 70), (s * 4, 48, 1)], '#ff3f8c', 4.5, tone='#9c1464'); cv.brush([(s * 26, 8), (s * 54, 1), (s * 80, 12)], 2.6); cv.brush([(s * 34, 2), (s * 54, -5), (s * 72, 1)], 1.8)
            [cv.brush([(s * (66 + 6 * k), 26 - 2 * k), (s * (72 + 5 * k), 30 - 3 * k)], .9, '#ff3f6c') for k in (0, 1)]
        cv.shape([(-10, 34), (-13, 14), (-22, 2), (-16, -8), (0, -6), (16, -8), (22, 2), (13, 14), (8, 26), (14, 34), (0, 42)], '#5fd8d0', 4, tone='#1c6ab0'); [cv.put(cv.mask(ellipse((s * 9, -2), 4.6, 3.2)), INK) for s in (-1, 1)]; cv.brush([(-12, 20), (0, 25), (13, 20)], 2.2)
        cv.shape([(-84, -16, 1), (-60, -24), (0, -28), (60, -24), (84, -14, 1), (72, -48), (40, -66), (0, -71), (-40, -66), (-72, -48)], '#6a0a40', 6)
        up = [(-74, -21), (-58, -25), (-41, -27), (-23, -28), (-4, -28.5), (15, -28), (33, -27), (51, -25), (68, -21), (78, -18)]; lo = [(-66, -52), (-50, -60), (-30, -66), (-9, -69), (12, -69), (33, -65), (52, -58), (67, -50)]
        for k in range(len(up) - 1): a, b = up[k], up[k + 1]; h = (15, 20, 17, 24, 18, 23, 17, 20, 13)[k]; cv.shape([(a[0] + .6, a[1], 1), (b[0] - .6, b[1], 1), ((a[0] + b[0]) / 2 + 1, min(a[1], b[1]) - h, 1)], '#ffc21f' if k == 6 else '#fffbe8', 3, smooth=False)
        for k in range(len(lo) - 1): a, b = lo[k], lo[k + 1]; h = (12, 16, 14, 17, 14, 16, 12)[k]; cv.shape([(a[0] + .6, a[1], 1), (b[0] - .6, b[1], 1), ((a[0] + b[0]) / 2 - 1, max(a[1], b[1]) + h, 1)], '#fff0c8', 3, smooth=False)
        cv.brush([(-84, -16), (-60, -24), (0, -28), (60, -24), (84, -14)], 5.5, '#ff4f7c'); cv.brush([(-92, -8), (-84, -17), (-82, -26)], 3.4); cv.brush([(92, -6), (84, -15), (82, -24)], 3.4)

    def small(cv):
        with cv.at((0, 2), .505): mug(cv)

    @f.over
    def ink(t):
        t.decal((0, 2.03, .05), (0, 0, 1), 3.70, lambda cv: small(cv), on='slat', depth=.03)
        for s in (-1, 1):
            for z in (-1, 1): t.stroke([(s * .22, 3.76, z * .24), (s * .46, 3.90, z * .20), (s * .86, 3.88, z * .20)], .040, on='boxf', depth=.10, taper=(.1, .4)); [t.stroke([(s * (1.20 + .16 * k), 3.64, z * .21), (s * (1.30 + .16 * k), 3.86, z * .21)], .026, '#ffd23a', on='boxf', depth=.10) for k in range(4)]
    f.both(); f.add('boxf', turned([(0, -1.985), (.215, -1.985), (.235, -1.965), (.235, 1.965), (.215, 1.985), (0, 1.985)], 12, axis=(1, 0, 0), zones=['cap', 'cap', 'box', 'cap', 'cap']).at((0, 3.755, 0)), 'box', 'box', contact=.5)

    def up(p, D, sh=0.):
        for k in range(N): c = Y0 + H * (k + .5) + D; q = float(np.clip((c + H / 2 - 3.56) / H, 0, 1)); p.move('s%d' % k, y=min(c, 3.66 if k else 3.64) - (Y0 + H * (k + .5)), x=.012 * sh * (-1) ** k).size('s%d' % k, 1 - .035 * q, 1 - (.62 if k else .55) * q, 1 - .25 * q)

    def lids(p, u, d):
        for b in ('lidL', 'lidR', 'b_lidL', 'b_lidR'):
            if b in f.sk.names: p.rot(b, d)
    f.clip('idle', 3.6, loop=True, fn=lambda p, t, u: lids(p, u, 80 * bump(u, .5, .56))); f.clip('open', .9, fn=lambda p, t, u: [up(p, key(t, (0, 0), (.08, .05), (.62, 3.40, 'in'), (.70, 3.28, 'out'), (.80, 3.40, 'in'), (.9, 3.40)), np.sin(t * 90) * bump(t, 0, .62)), p.squash('box', 1 + .07 * bump(t, .60, .8)), lids(p, u, -18 * ramp(u, .1, .6))], events=[(0., 'rattle'), (.62, 'clang')])
    f.clip('shut', .7, fn=lambda p, t, u: [up(p, key(t, (0, 3.40), (.40, 0, 'in'), (.48, .16, 'out'), (.56, 0, 'in'), (.7, 0)), np.sin(t * 90) * bump(t, 0, .4)), p.squash('box', 1 - .05 * bump(t, .38, .6)), lids(p, u, 50 * bump(u, .5, 1))], events=[(0., 'rattle'), (.40, 'slam')]); return f


@scene
def table_round():
    """Laid for two: the plates are its eyes, the folds of the cloth its mouth. Tipped over it looks at whoever shoots at it."""
    f = S('table_round', 1.7, 2, 'tip', height=1.35, pen=.0065, tex=2048, show=dict(far=5, views=((0, 24), (35, 30), (90, 10), (180, 14)), close=dict(yaw=14, pitch=8, zoom=1.10, clip='tip', frame=99), close2=dict(yaw=205, pitch=14, zoom=1.0, clip='tip', frame=99), strip=(30, 18)))
    f.bone('table', 'root', (0, .83, 0)); f.bone('leg', 'table', (0, .80, 0)); nb = 10; A = [k * TAU / nb for k in range(nb)]; R = .850
    for k, a in enumerate(A): f.bone('c%d' % k, 'table', (np.sin(a) * (R - .02), .835, np.cos(a) * (R - .02)))
    f.bone('cand', 'table', (0, .85, -.44)); f.bone('glass', 'table', (.60, .85, -.10)); f.bone('fork', 'table', (-.66, .85, .16)); f.bone('eyeL_', 'table', (-.30, .86, -.08)); f.bone('eyeR_', 'table', (.30, .86, -.08))

    def skirt(V):
        a = np.arctan2(V[:, 0], V[:, 2]) / TAU * nb; d = np.clip((.84 - V[:, 1]) / .06, 0, 1); k0 = np.floor(a); w = a - k0; w = w * w * (3 - 2 * w); o = {'table': 1 - d}
        for q, v in ((k0, 1 - w), (k0 + 1, w)):
            for i in range(nb): o['c%d' % i] = o.get('c%d' % i, 0) + np.where(np.mod(q, nb) == i, v * d, 0)
        return o
    fold = lambda a, d: 1 + d * (.050 * np.cos(a * 15) + .022 * np.cos(a * 4 + 1))                                                # noqa: E731

    def cloth(a, y): d = np.clip((.80 - y) / .34, 0, 1); return fold(a, d)
    f.add('cloth', turned([(0, .820), (.800, .820), (.822, .800), (.850, .640), (.880, .475), (.892, .440), (.900, .440), (.892, .478), (.866, .640), (.846, .800), (.836, .838), (.812, .850), (.40, .850), (0, .850)], 60, zones=['under'] * 5 + ['cloth'] * 8, edge=60, shape=cloth), 'cloth', skirt, dens=1.0, contact=0)
    f.add('post', turned([(0, .10), (.085, .10), (.110, .16), (.070, .26), (.055, .42), (.085, .52), (.060, .62), (.110, .74), (.300, .80), (.300, .822), (0, .822)], 14), 'wood', 'leg', contact=.4)
    for a in (0, 120, 240): f.add('claw%d' % a, [merge(pipe([(0, .20, .05), (0, .22, .20), (0, .10, .33), (0, .055, .42)], [.055, .050, .042, .060], 8, 7)).at(deg=(0, a, 0))] + [horn((x, .045, .455), (x * 1.5, .008, .550), .024, (0, .02, 0), 6, 3).at(deg=(0, a, 0)) for x in (-.040, 0, .040)], 'wood', 'leg', contact=.4)
    pl = lambda x: turned([(0, .850), (.120, .850), (.200, .872), (.206, .880), (.198, .882), (.125, .864), (0, .862)], 28, at=(x, 0, -.08))    # noqa: E731
    f.add('plateL', pl(-.30), 'china', 'eyeL_', contact=.5); f.mirror('plateL') if 'plateR' in () else f.add('plateR', pl(.30), 'china', 'eyeR_', contact=.5)
    f.add('yolkL', turned([(0, .860), (.088, .862), (.094, .874), (.070, .892), (.030, .902), (0, .903)], 18, at=(-.285, 0, -.060)), 'yolk', 'eyeL_', contact=.4); f.add('yolkR', turned([(0, .860), (.088, .862), (.094, .874), (.070, .892), (.030, .902), (0, .903)], 18, at=(.285, 0, -.060)), 'yolk', 'eyeR_', contact=.4)
    f.add('oliveL', turned([(0, .895), (.036, .897), (.040, .908), (.026, .922), (0, .926)], 12, at=(-.275, 0, -.045)), 'olive', 'eyeL_', contact=.4); f.add('oliveR', turned([(0, .895), (.036, .897), (.040, .908), (.026, .922), (0, .926)], 12, at=(.275, 0, -.045)), 'olive', 'eyeR_', contact=.4)
    f.add('candle', turned([(0, .85), (.085, .85), (.090, .865), (.030, .885), (.022, .960), (.040, .985), (.045, 1.010), (.024, 1.015), (.024, 1.190), (.018, 1.202), (0, 1.196)], 14, at=(0, 0, -.44), zones=['gold'] * 6 + ['wax'] * 4), 'gold', 'cand', contact=0); f.add('flame', horn((0, 1.195, -.44), (.010, 1.320, -.44), .030, (.012, 0, 0), 8, 5, power=.55), 'flame', 'cand', line=.7)
    f.add('glassp', turned([(0, .85), (.060, .85), (.062, .858), (.012, .868), (.010, .935), (.030, .955), (.062, .990), (.066, 1.050), (.054, 1.050), (.048, 1.030), (0, 1.026)], 16, at=(.60, 0, -.10), zones=['glass'] * 8 + ['wine'] * 2), 'glass', 'glass', contact=0, line=.7)
    f.add('forkp', [slab([(-.010, -.12), (.010, -.12), (.008, .03), (.026, .05), (.026, .13), (.016, .13), (.014, .07), (.005, .07), (.004, .13), (-.004, .13), (-.005, .07), (-.014, .07), (-.016, .13), (-.026, .13), (-.026, .05), (-.008, .03)], .010, .002).at((-.66, .858, .02), (90, -14, 0))], 'gold', 'fork', contact=0, line=.6)
    f.coat('cloth', '#fff4dc', shade='#e89a9c', hi='#ffffff', shine=.02, scuff=0, dots=.5, ao=.08); f.coat('under', '#c84a6a', shade='#5a1450', ao=.4); f.coat('wood', '#a8502c', shade='#4c1840', hi='#ffc890', shine=.2); f.coat('china', '#ffffff', shade='#a8a0e8', shine=.12); f.coat('yolk', '#ffc21f', shade='#f0701c', hi='#fff6a8', shine=.4); f.coat('olive', '#3a2a6a', shade='#140a30', shine=.7); f.coat('gold', '#ffc62a', shade='#b0501c', hi='#fff4b0', shine=.5); f.coat('wax', '#ff5fa8', shade='#a0246c'); f.coat('flame', '#ffd23a', shade='#ff6a1f', shine=0, glow=1.); f.coat('glass', '#a8ecf4', shade='#4a8ad0', shine=.6); f.coat('wine', '#c81e5a', shade='#7a0a40')

    @f.under
    def pat(t):
        P = t.P; r = np.hypot(P[:, 0], P[:, 2]); c = t.at('cloth'); a = np.arctan2(P[:, 0], P[:, 2]); t.fill(c * (P[:, 1] < .79) * (t.bands(a, TAU / 15, .5)), '#e8274c'); t.fill(c * t.line(P[:, 1] - .475, .012) * (r > .8), '#ffc21f'); t.fill(t.at('plateL', 'plateR') * t.line(np.hypot(np.abs(P[:, 0]) - .30, P[:, 2] + .08) - .165, .008), '#3a5ad8')

    def grin(cv):
        """The mouth of the table: stitched on the cloth, below the plates."""
        cv.shape([(-60, 16, 1), (-34, 4), (0, 0), (34, 4), (60, 16, 1), (54, -16), (30, -36), (0, -42), (-30, -36), (-54, -16)], '#7a0c48', 4.6)
        up = [(-52, 11), (-37, 5), (-20, 2), (-3, 1), (14, 1.5), (30, 4), (45, 9), (55, 13)]
        for k in range(7): a, b = up[k], up[k + 1]; cv.shape([(a[0] + .5, a[1], 1), (b[0] - .5, b[1], 1), ((a[0] + b[0]) / 2, a[1] - (12, 17, 14, 19, 14, 17, 11)[k], 1)], '#ffc21f' if k == 1 else '#fffdf0', 2.6, smooth=False)
        cv.shape([(-26, -34), (-14, -22), (2, -25), (16, -21), (28, -34), (0, -41)], '#ff6a8c', 2.6); cv.brush([(-68, 24), (-60, 15), (-58, 5)], 3); cv.brush([(68, 24), (60, 15), (58, 5)], 3)

    @f.over
    def ink(t):
        t.decal((0, .86, .42), (0, 1, 0), .74, grin, up=(0, 0, -1), on='cloth', depth=.03)
        for s in (-1, 1): t.stroke([(s * .10, .85, -.20), (s * .26, .85, -.36), (s * .52, .85, -.38)], .026, on='cloth', depth=.05, taper=(.1, .4)); [t.stroke([(s * (.56 + .05 * k), .85, .12 + .02 * k), (s * (.60 + .05 * k), .85, .17 + .02 * k)], .008, '#e8274c', on='cloth', depth=.05) for k in range(3)]
        t.stroke([(-.06, .85, .20), (0, .85, .23), (.06, .85, .20)], .010, on='cloth', depth=.05)
    f.still(); down = [np.array([0, -(.30 + .70 * max(np.cos(a), 0)), 1. - .92 * max(np.cos(a), 0)]) for a in A]

    def lean(d):
        """Rotation that takes straight down to d."""
        d = d / np.linalg.norm(d); a = np.array([0., -1, 0]); v = np.cross(a, d); c = a @ d; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)

    def fly(p, b, t, to, turn, t0=.10, T=.36):
        q = float(np.clip((t - t0) / T, 0, 1)); w = p.where('table') - f.sk.pos('table'); h = f.sk.pos(b); g = h + (np.asarray(to, float) - h) * q + (0, .55 * 4 * q * (1 - q), 0)
        if t > t0: M = rot(tuple(np.asarray(turn, float) * q)); T_ = p.delta(f.sk.i('table')); p.turn(b, T_.T @ M); off = T_.T @ (g - p.where('table')) - (h - f.sk.pos('table')); p.move(b, *off)

    def tip(p, t, u):
        a = key(t, (0, 0), (.06, -5, 'out'), (.27, 97, 'in'), (.35, 86, 'out'), (.43, 91.5, 'ease'), (.50, 90, 'ease')); q = a / 90; p.rot('table', a).move('table', y=.045 * max(q, 0) + .16 * bump(t, .05, .28), z=0); s = key(t, (0, 0), (.27, .55, 'ease'), (.40, 1.12, 'out'), (.50, 1, 'ease')); fl = bump(t, .05, .34)
        for k, d in enumerate(down): v = np.array([0, -1., 0]) * (1 - s) + d * s + np.array([np.sin(A[k]), 0, np.cos(A[k])]) * .8 * fl; p.turn('c%d' % k, lean(v))
        p.size('leg', 1, 1 - .66 * ramp(t, .10, .34), 1); [p.size('eye%s_' % n, 1 + .22 * bump(t, .24, .5), 1 + .5 * bump(t, .24, .5), 1 + .22 * bump(t, .24, .5)) for n in 'LR']
        fly(p, 'cand', t, (.34, .06, 1.15), (100, 40, 0)); fly(p, 'glass', t, (.95, .06, .80), (90, 0, 250), .08); fly(p, 'fork', t, (-.80, .012, 1.05), (0, 300, 0), .08)
    f.clip('tip', .5, fn=tip, events=[(.27, 'crash')]); return f


@scene
def gong():
    f = S('gong', 1.4, 2, 'hit', pen=.0060, height=1.4, show=dict(far=5, lift=1.8, views=((0, 2), (38, 10), (80, 6), (180, 4)), close=dict(yaw=16, pitch=6, zoom=1.25), close2=dict(yaw=-34, pitch=-14, zoom=1.2), strip=(18, 6)))
    f.bone('swing', 'root', (0, .70, 0)); f.bone('disc', 'swing', (0, 0, 0)); f.bone('nose', 'disc', (0, -.04, .10)); f.bone('jaw', 'disc', (0, -.22, .08)); f.bone('tL', 'disc', (-.50, .40, 0)); f.bone('tR', 'disc', (.50, .40, 0))
    f.add('dish', turned([(0, -.055), (.560, -.050), (.660, -.075), (.695, -.070), (.700, -.040), (.690, .020), (.655, .045), (.600, .030), (.560, .036), (.300, .064), (0, .072)], 44, zones=['back'] * 3 + ['rim'] * 5 + ['gold'] * 2, **Z), 'gold', 'disc', dens=1.1, contact=.4)
    f.add('nose', turned([(0, .040), (.150, .040), (.142, .085), (.095, .135), (.040, .158), (0, .160)], 20, at=(0, -.030, 0), **Z), 'nose', 'nose', contact=.5); f.add('ropeL', pipe([(-.360, .585, 0), (-.395, .640, .006), (-.430, .720, 0)], .024, 7, 5), 'rope', 'swing', contact=.4); f.mirror('ropeL'); f.add('knotL', globe((-.362, .590, .010), (.052, .048, .060), 10, 7), 'rope', 'swing', contact=.4); f.mirror('knotL')
    f.eye('eyeL', (-.225, .165, .075), .150, 'disc', deg=(0, -4, 0), flat=.62, iris='#22c4f0', pupil=.28, irisr=.56, white='#fffbe8', lid='#ff5a2a', lidopen=30, lidtilt=-22, glow=.5, veins=8, dens=1.4, n=16); clean(f, 'eyeL'); f.deepen(1.08, 'lidL')
    f.add('teethU', teeth([(-.330, -.185, .068), (-.17, -.225, .082), (0, -.238, .088), (.17, -.225, .082), (.330, -.185, .068)], 9, [.05, .09, .07, .10, .08, .10, .07, .09, .05], (0, -1, .10), .034, jitter=.12, shrink=0), 'bone', 'disc', contact=.1, line=.8); f.add('lipU', pipe([(-.360, -.165, .060), (-.18, -.210, .080), (0, -.224, .088), (.18, -.210, .080), (.360, -.165, .060)], .028, 8, 13), 'lip', 'disc', contact=.4)
    f.add('teethD', teeth([(-.27, -.350, .068), (0, -.405, .078), (.27, -.350, .068)], 7, [.05, .08, .07, .09, .07, .08, .05], (0, 1, .10), .034, jitter=.12, shrink=0), 'bone', 'jaw', contact=.1, line=.8); f.add('lipD', pipe([(-.355, -.190, .060), (-.29, -.345, .064), (-.14, -.415, .068), (0, -.430, .070), (.14, -.415, .068), (.29, -.345, .064), (.355, -.190, .060)], .030, 8, 17), 'lip', 'jaw', contact=.4)
    f.add('stacheL', pipe([(-.030, -.120, .130), (-.140, -.140, .135), (-.300, -.110, .115), (-.420, -.170, .100), (-.470, -.300, .090)], [.036, .048, .042, .030, .008], 8, 12, flat=.7, up=(0, 0, 1)), 'hair', 'nose', contact=.4); f.mirror('stacheL')
    f.add('tassL', [turned([(0, 0), (.026, 0), (.034, .02), (.022, .04), (0, .04)], 8, at=(-.665, -.02, .02)), horn((-.665, 0, .02), (-.665, -.30, .02), .040, (0, 0, .03), 8, 5, power=.3)], 'tass', 'disc', contact=.4); f.mirror('tassL')
    f.coat('gold', '#ffbe2a', shade='#c8481c', hi='#fff4b0', shine=.05, scuff=.3); f.coat('rim', '#e8641c', shade='#8a1c3c', hi='#ffd08a', shine=.2); f.coat('back', '#c86a2a', shade='#5a1c50', shine=.05); f.coat('nose', '#ff5a2a', shade='#a81c3c', hi='#ffd0a0', shine=.25); f.coat('rope', '#e8274c', shade='#7a0c48', hi='#ffa8b8'); f.coat('bone', '#fffbe8', shade='#f0c080', shine=.3, ao=.1, light=.3, dots=.3); f.coat('lip', '#e8246a', shade='#6a0a40', hi='#ffa8c8', shine=.3); f.coat('hair', '#3a2470', shade='#140a34', hi='#a890f0', shine=.15); f.coat('tass', '#e8274c', shade='#7a0c48', hi='#ffa8b8')

    @f.under
    def pat(t):
        P = t.P; g = t.at('gold'); r = np.hypot(P[:, 0], P[:, 1]); a = np.arctan2(P[:, 0], P[:, 1]); t.fill(g * (r > .455 + .035 * np.abs(np.sin(a * 9))), '#ff8a1f'); m = ((P[:, 0] / .325) ** 2 + ((P[:, 1] + .285) / .115) ** 2 < 1) * (P[:, 1] < -.185); t.fill(g * m, '#5a0a3c')
        t.fill(t.at('rim') * (np.hypot((np.mod(a * 20 / TAU, 1) - .5) * .20, r - .672) < .017) * (P[:, 2] > 0), '#ffe08a'); t.fill(t.at('back') * t.bands(r, .16, .2), '#8a3a50')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .05, .235, .08), (s * .17, .345, .08), (s * .36, .335, .07), (s * .44, .270, .07)], .034, on='dish', depth=.06, taper=(.1, .4)); t.stroke([(s * .10, .010, .08), (s * .24, -.020, .08), (s * .38, .045, .07)], .012, on='dish', depth=.06); t.stroke([(s * .42, .16, .07), (s * .49, .19, .06)], .010, on='dish', depth=.06); t.stroke([(s * .42, .12, .07), (s * .50, .12, .06)], .010, on='dish', depth=.06)
        t.stroke([(-.03, .27, .08), (-.02, .38, .07), (-.035, .43, .07)], .011, on='dish', depth=.06); t.stroke([(.03, .27, .08), (.02, .38, .07), (.035, .43, .07)], .011, on='dish', depth=.06)

    def hit(p, t, u):
        w = np.sin(t * 13) * np.exp(-t * 2.0) * (1 - ramp(u, .7, 1)); v = np.sin(t * 70) * np.exp(-t * 3.0) * (1 - ramp(u, .7, 1)); o = key(t, (0, 0), (.05, 1, 'out'), (.8, .75), (1.4, 0, 'ease'), (1.6, 0)); p.rot('swing', -22 * w).size('disc', 1 + .035 * v, 1 - .035 * v, 1).move('jaw', y=-.075 * o + .010 * v).move('nose', x=.012 * v); p.size('nose', 1 + .08 * v, 1 - .08 * v, 1)
        for n, s in (('L', -1), ('R', 1)): p.size('eye' + n, 1 + .18 * o).rot('eye' + n, 20 * v, 22 * s * v, 0).rot('lid' + n, -24 * o + 90 * bump(u, .78, .86))
    f.clip('idle', 3.6, loop=True, fn=lambda p, t, u: [p.rot('swing', 1.4 * wave(u, 1)), p.move('nose', x=.004 * wave(u, 2))] + [p.rot('lid' + n, 6 + 80 * bump(u, .42, .48)).rot('eye' + n, 0, 12 * key(u, (0, 0), (.5, 0), (.56, 1), (.72, 1), (.78, -1), (.92, -1), (1, 0))) for n in 'LR']); f.clip('hit', 1.6, fn=hit, events=[(0., 'gong')]); return f


@scene
def chandelier():
    """A diva with eight arms. Hangs from its origin; in `fall` it hits the floor under its origin at .06 s and stays there."""
    f = S('chandelier', 2.6, 2, 'shake fall', height=2.0, tex=2048, pen=.0075, outline=1.15, open_=.18, light=(-.4, .5, .76), tris=(3000, 14000), show=dict(far=7, lift=3.6, views=((0, -14), (35, -30), (120, 10), (180, -10)), close=dict(yaw=10, pitch=-16, zoom=1.7, at=(0, -1.15, 0)), close2=dict(yaw=24, pitch=22, zoom=1.0, clip='fall', frame=99), strip=(18, 6), more=[dict(clip='fall', t=9, yaw=0, pitch=12, zoom=1.1), dict(clip='fall', t=9, yaw=130, pitch=20, zoom=1.1), dict(clip='shake', t=.3, yaw=0, pitch=-20, zoom=1.2)]))
    f.bone('hang', 'root', (0, 0, 0)); f.bone('body', 'hang', (0, -1.10, 0)); f.bone('ch0', 'body', (0, -.60, 0)); f.bone('ch1', 'ch0', (0, -.40, 0)); f.bone('ch2', 'ch1', (0, -.20, 0)); f.bone('jaw', 'body', (0, -1.28, .30)); f.bone('drop', 'body', (0, -1.62, 0)); f.bone('rose', 'hang', (0, -.03, 0)); n = 8; rng = np.random.default_rng(4)
    for k in range(n): f.bone('a%d' % k, 'body', (np.sin(k * TAU / n + TAU / 16) * .24, -1.36 - .17, np.cos(k * TAU / n + TAU / 16) * .24)); a = k * TAU / n + TAU / 16; f.bone('w%d' % k, 'a%d' % k, (np.sin(a) * 1.13, -.96 - .17, np.cos(a) * 1.13))
    for k in range(7): f.bone('sh%d' % k, 'root', (0, 0, 0))
    f.add('rose', turned([(0, -.070), (.060, -.070), (.110, -.045), (.210, -.030), (.230, -.010), (.215, .0), (0, .0)], 20), 'gold', 'rose', contact=.4); f.add('links', links([(0, -.05, 0), (0, -.34, 0), (0, -.64, 0)], .105, .020, 5, 8), 'gold', lambda V: {'ch2': (V[:, 1] > -.20) * 1., 'ch1': ((V[:, 1] <= -.20) & (V[:, 1] > -.40)) * 1., 'ch0': (V[:, 1] <= -.40) * 1.}, contact=.3, line=.8)
    f.add('crown', turned([(0, -.60), (.045, -.62), (.055, -.66), (.030, -.69), (.120, -.725), (.235, -.70), (.262, -.735), (.225, -.775), (.150, -.79), (.120, -.83), (.0, -.83)], 24, zones=['gold'] * 4 + ['red'] + ['gold'] * 5), 'gold', 'body', contact=.5); f.add('spike', [horn((np.sin(a) * .215, -.725, np.cos(a) * .215), (np.sin(a) * .300, -.555, np.cos(a) * .300), .036, (0, 0, 0), 6, 3, flat=.6, up=(np.sin(a), 0, np.cos(a))) for a in np.arange(8) / 8 * TAU], 'gold', 'body', contact=.3, line=.8)
    f.add('body', turned([(0, -.80), (.150, -.80), (.260, -.84), (.355, -.92), (.405, -1.03), (.415, -1.14), (.385, -1.26), (.320, -1.37), (.235, -1.46), (.205, -1.50), (.235, -1.53), (.220, -1.565), (.120, -1.60), (.060, -1.63), (0, -1.635)], 30, zones=['skin'] * 8 + ['gold'] * 2 + ['red'] * 4), 'skin', 'body', dens=1.2, contact=.4)
    f.eye('eyeL', (-.155, -1.030, .345), .118, 'body', deg=(14, -10, 0), flat=.66, iris='#b06aff', pupil=.30, irisr=.62, white='#fffbe8', lid='#29c7d6', lidopen=24, lidtilt=12, glow=.5, veins=4, dens=1.6, n=16); clean(f, 'eyeL'); f.deepen(1.10, 'lidL')
    f.add('lashL', [horn((-.155 + x * .100, -1.030 + y * .100, .395), (-.155 + x * .175, -1.030 + y * .180, .440), .012, (0, .012, 0), 5, 3) for x, y in ((-.95, .30), (-.80, .62), (-.52, .88))], 'ink', 'lidL', contact=0, line=0); f.mirror('lashL')
    f.add('hole', turned([(0, -.030), (.134, -.030), (.134, -.012), (0, .010)], 20, scale=(1, 1, .68), edge=99).at(deg=(90 - 24, 0, 0)).at((0, -1.250, .372)), 'throat', 'body', contact=0, line=.4); lip = lambda a, k=1.: (np.cos(a) * .150 * k, -1.250 + np.sin(a) * .098 * k * .92, .378 + np.sin(a) * .098 * k * .40 - .055 * np.cos(a) ** 2)                  # noqa: E731
    f.add('lipU', pipe([lip(a) for a in np.linspace(-.1, np.pi + .1, 13)], [.014, .024, .030, .036, .038, .030, .024, .030, .038, .036, .030, .024, .014], 8, 13), 'lip', 'body', contact=.4); f.add('lipD', pipe([lip(a) for a in np.linspace(.1, -np.pi - .1, 11)], [.014, .026, .034, .040, .042, .042, .042, .040, .034, .026, .014], 8, 11), 'lip', 'jaw', contact=.4)
    f.add('teeth', teeth([lip(a, .84) for a in np.linspace(2.75, .39, 7)], 6, [.036, .066, .046, .046, .066, .036], (0, -1, .16), .0215, jitter=.1, shrink=0), 'bone', 'body', contact=0, line=.7)
    gem = lambda c, w, h: turned([(0, 0), (w * .55, -h * .10), (w, -h * .52), (w * .62, -h * .84), (0, -h)], 6, at=c, edge=10)   # noqa: E731
    f.add('drop', [gem((0, -1.62, 0), .085, .30)], 'gem', 'drop', contact=.3); f.add('ear', [gem((s * .425, -1.13, .06), .040, .20) for s in (-1, 1)], 'gem2', 'body', contact=.3)
    r0 = TAU / 16; D = np.degrees(r0); LOW = .17; T = lambda m: m.at((0, -LOW, 0), (0, D, 0))                                                          # noqa: E731
    f.add('arm', T(pipe([(0, -1.33, .16), (0, -1.50, .40), (0, -1.60, .66), (0, -1.55, .92), (0, -1.38, 1.09), (0, -1.24, 1.13)], [.052, .046, .040, .036, .032, .030], 8, 12)), 'gold', 'a0', contact=.4); f.add('curl', T(pipe([(0, -1.585, .60), (0, -1.44, .64), (0, -1.38, .74), (0, -1.45, .80), (0, -1.49, .74)], [.024, .022, .020, .018, .010], 6, 9)), 'gold', 'a0', contact=.3, line=.8)
    f.add('cup', T(turned([(0, -1.26), (.040, -1.26), (.070, -1.235), (.155, -1.215), (.165, -1.195), (.145, -1.190), (.060, -1.200), (.052, -1.165), (0, -1.165)], 16, at=(0, 0, 1.13))), 'gold', 'a0', contact=.4); f.add('wax', T(turned([(0, -1.20), (.040, -1.20), (.043, -1.03), (.034, -1.005), (0, -1.012)], 10, at=(0, 0, 1.13), shape=lambda a, y: 1 + .10 * np.cos(a * 3) * (y > -1.1))), 'wax', 'a0', contact=.4)
    f.add('flame', T(horn((0, -1.015, 1.13), (.012, -.815, 1.13), .046, (.018, 0, 0), 8, 6, power=.55)), 'flame', 'w0', line=.7, contact=0); f.add('gems', [T(gem((0, -1.625, .66), .042, .19))] + [T(gem((x, -1.225, 1.13 + z), .028, .13)) for x, z in ((-.135, .03), (.135, .03), (0, .150))], 'gem', 'a0', contact=.2, line=.8)
    f.add('swag', pipe([(0, -.755, .245), (0, -1.10, .44), (0, -1.33, .74), (0, -1.375, 1.00)], .018, 5, 10).at(deg=(0, D + 45, 0)), 'pearl', lambda V: (lambda w: {'body': 1 - w, 'a1': w})(np.clip((np.hypot(V[:, 0], V[:, 2]) - .26) / .5, 0, 1)), contact=.2, line=.7)
    for k in range(1, n):
        for q in ('arm', 'curl', 'cup', 'wax', 'gems'): f.again(q, '%s_%d' % (q, k), 'a%d' % k, deg=(0, 45. * k, 0))
        f.again('flame', 'flame_%d' % k, 'w%d' % k, deg=(0, 45. * k, 0))
        if 1 < k < 7: f.again('swag', 'swag_%d' % k, lambda V, k=k: (lambda w: {'body': 1 - w, 'a%d' % k: w})(np.clip((np.hypot(V[:, 0], V[:, 2]) - .26) / .5, 0, 1)), deg=(0, 45. * (k - 1), 0))
    f.add('shard0', [gem((0, .09, 0), .055, .18)], 'gem', 'sh0', contact=0); [f.again('shard0', 'shard%d' % k, 'sh%d' % k) for k in range(1, 7)]
    f.coat('gold', '#ffc02a', shade='#b8481c', hi='#fff4b0', shine=.35); f.coat('red', '#e8246a', shade='#7a0c48', hi='#ffa8c8', shine=.2); f.coat('skin', '#ffd8a0', shade='#f08a5a', hi='#fff8e0', shine=.06, scuff=0, ao=.1, dots=.35, light=.4, glow=.5); f.coat('lip', '#e8144a', shade='#8a0838', hi='#ffb0c0', shine=.5); f.coat('ink', '#1a1030', light=0); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('bone', '#fffbe8', shade='#f0c890', shine=.3, ao=.1, light=.3); f.coat('gem', '#8ae8ff', shade='#3a6ae0', hi='#ffffff', shine=.8, glow=.35); f.coat('gem2', '#ff7ad0', shade='#a02a9c', hi='#ffffff', shine=.8, glow=.25); f.coat('wax', '#fff4e0', shade='#e0a0b0'); f.coat('flame', '#ffd83a', shade='#ff6a1f', glow=1.); f.coat('pearl', '#fff0ff', shade='#b08ad8', shine=.4)

    @f.under
    def pat(t): P = t.P; t.fill(t.at('swag') * t.bands(np.hypot(P[:, 0], P[:, 2]) * 1.25, .044, .3), '#b08ad8'); r = np.linalg.norm(P - (0, -1.20, .40), axis=1); [t.fill(t.at('skin') * t.edge(np.linalg.norm(P - (s * .275, -1.175, .29), axis=1) - .062), '#ff8a8a') for s in (-1, 1)]; t.fill(t.at('flame') * t.edge(np.hypot(P[:, 0] - np.sin(r0) * 1.13, P[:, 2] - np.cos(r0) * 1.13) * 1.6 + np.abs(P[:, 1] + .965 + .17) - .055), '#fff8c0')

    def asleep(cv):
        """The back of the head: hair in rolls."""
        for x, y, r in ((-30, 26, 15), (0, 32, 17), (30, 26, 15), (-22, -2, 15), (12, 2, 17), (38, -4, 11), (-40, 4, 10), (-4, -28, 14), (22, -24, 11), (-28, -24, 11)): cv.shape(ellipse((x, y), r), '#8a3af0', 3.4, tone='#4a1490'); cv.brush([(x - r * .5, y), (x - r * .1, y + r * .5), (x + r * .5, y + r * .1), (x + r * .1, y - r * .4), (x - r * .1, y)], 2.2, '#2a0a5c'); cv.brush([(x - r * .6, y + r * .3), (x - r * .2, y + r * .7)], 1.8, '#e0c0ff')

    @f.over
    def ink(t):
        t.decal((0, -1.10, -.42), (0, 0, -1), .80, asleep, on='body', depth=.16)
        for s in (-1, 1): t.stroke([(s * .070, -.905, .35), (s * .160, -.868, .32), (s * .262, -.915, .28)], .012, on='body', depth=.06, taper=(.2, .5)); t.stroke([(s * .020, -1.135, .42), (s * .036, -1.150, .42), (s * .030, -1.165, .41)], .0055, on='body', depth=.05)
        dab(t, (.175, -1.225, .375), .0105, INK, 'body')

    def flick(p, u, k, q=1.): w = .5 + .5 * wave(u, 4 + k % 3, .37 * k); p.size('w%d' % k, q * (1 - .10 * w), q * (.84 + .30 * w), q * (1 - .10 * w)).rot('w%d' % k, 0, 0, 7 * wave(u, 2 + k % 2, .21 * k))

    def hide(p): [p.size('sh%d' % k, .001).move('sh%d' % k, y=-1.10) for k in range(7)]

    def idle(p, t, u): hide(p); p.rot('hang', 1.2 * wave(u, 1), 0, 1.0 * wave(u, 1, .25)).rot('drop', 4 * wave(u, 1, -.1)); [flick(p, u, k) for k in range(n)]; [p.rot('lid' + s, 74 * bump(u, .48, .55)).rot('eye' + s, 10, 10 * wave(u, 1)) for s in 'LR']; p.move('jaw', y=.022)

    def shake(p, t, u):
        hide(p); p.rot('hang', 5 * wave(u, 2, .1), 4 * wave(u, 4), 9 * wave(u, 2)).move('hang', y=-.03 * abs(wave(u, 4))).rot('body', 3 * wave(u, 6), 0, -5 * wave(u, 2, -.08)).rot('drop', 16 * wave(u, 4), 0, 20 * wave(u, 2, -.1)).move('jaw', y=-.030 - .012 * wave(u, 6), z=.004)
        for k in range(n): flick(p, u, k, 1.15); a = k * TAU / n + r0; p.rot('a%d' % k, 6 * np.cos(a) * wave(u, 6, .17 * k), 0, -6 * np.sin(a) * wave(u, 6, .17 * k))
        for s in 'LR': p.size('eye' + s, 1.12).rot('lid' + s, -16).rot('eye' + s, 16 + 6 * wave(u, 6), 14 * wave(u, 2))
    rest, FIN = {}, 1.500

    def settle(p, k, w):
        """Bends arm k until its cup and its lowest crystal lie on the floor."""
        a = k * TAU / n + r0; d = np.array([np.sin(a), 0, np.cos(a)]); tip = [tuple(d * r + (0, y - LOW, 0)) for r, y in ((1.13, -1.27), (.66, -1.66), (1.28, -1.33), (.92, -1.58), (.44, -1.55), (1.15, -1.0), (1.0, -1.21))]
        if k not in rest:
            best = None
            for g in np.arange(-96, 90, 2.):
                q = Frame(f.sk); q.c[:] = p.c; q.D = list(p.D); q.rot('a%d' % k, -g * np.cos(a), 0, g * np.sin(a)).size('a%d' % k, 1.04, .72, 1.04); y = min(q.where('a%d' % k, np.asarray(b, float))[1] for b in tip)
                if y > .004 and (best is None or abs(y - .015) + .0004 * abs(g) < best[0]): best = (abs(y - .015) + .0004 * abs(g), g)
            rest[k] = best[1] if best else 70.
        g = rest[k] * w; p.rot('a%d' % k, -g * np.cos(a), 0, g * np.sin(a)).size('a%d' % k, 1 + .04 * w, 1 - .28 * w, 1 + .04 * w)

    def fall(p, t, u):
        w = key(t, (0, 0), (.06, .55, 'lin'), (.14, 1.10, 'out'), (.26, .94, 'ease'), (.40, 1, 'ease')); y = key(t, (0, 2.60), (.06, FIN + .08, 'lin'), (.12, FIN - .05, 'out'), (.24, FIN + .10, 'out'), (.36, FIN, 'in'), (.44, FIN + .015, 'out'), (.52, FIN, 'in')); q = key(t, (0, 1), (.06, .80), (.12, .74, 'out'), (.24, 1.06, 'ease'), (.36, .97, 'ease'), (.5, 1, 'ease'))
        p.move('hang', y=FIN); p.rot('body', -30 * w, 0, 30 * w); [settle(p, k, 1.) if t > .05 or k in rest else None for k in range(n)]; p.move('hang', y=y - FIN)
        if t <= .05: [p.rot('a%d' % k, 0, 0, 0) for k in range(n)]
        p.size('body', q ** -.5, q, q ** -.5); p.rot('ch0', -40 * w, 0, 62 * w).rot('ch1', -20 * w, 0, 34 * w).rot('ch2', -14 * w, 0, 24 * w).size('drop', 1 - .97 * ramp(t, .04, .10)); e = float(np.clip((t - .04) / .46, 0, 1)); p.move('rose', -1.02 * e, (.13 - (FIN - .03)) * e + .55 * 4 * e * (1 - e) + (FIN - y), -.92 * e).rot('rose', 720 * e + 28 * ramp(t, .3, .5), 0, 200 * e); p.move('jaw', y=-.040 * bump(t, .04, .5) - .012 * w)
        for k in range(n): z = key(t, (0, 1), (.10, 1.3), (.30, .001)) if k != 2 else 1.; flick(p, min(t, 1.) * 1.0, k, z)
        for k in range(7): e = float(np.clip((t - .06) / (.42 + .03 * k), 0, 1)); a = k * TAU / 7 + .5; r = (1.45 + .16 * (k % 3)) * (1 - (1 - e) ** 2); s = .001 if t < .06 else 1.; p.size('sh%d' % k, s).move('sh%d' % k, np.sin(a) * r, .060 + (.50 + .12 * (k % 2)) * 4 * e * (1 - e), np.cos(a) * r).rot('sh%d' % k, 84 + 720 * (1 - e), 50 * k, 0)
        o = ramp(t, .5, .9); p.rot('lidL', -20 * (1 - o) + 62 * o).rot('lidR', -20 * (1 - o) + 24 * o + 40 * bump(t, .95, 1.1)).rot('eyeL', 14).rot('eyeR', 10, -12 * o)
        for s in 'LR': p.size('eye' + s, 1 + .16 * (1 - o))
    f.clip('idle', 3.2, loop=True, fn=idle); f.clip('shake', 1.6, loop=True, fn=shake); f.clip('fall', 1.2, fn=fall, events=[(.06, 'crash')]); return f


@scene
def plate():
    """Two pieces and a blob, on their way round. They have opinions about it."""
    f = S('plate', .28, 2, '', open_=.6, height=.11, pen=.0015, outline=.6, tex=512, tris=(300, 2600), show=dict(far=3, views=((0, 22), (40, 30), (120, 24), (180, 22)), close=dict(yaw=14, pitch=20, zoom=1.35), close2=dict(yaw=-30, pitch=50, zoom=1.2)))
    f.bone('dish', 'root', (0, 0, 0)); f.bone('nig', 'dish', (-.040, .018, .012)); f.bone('roll', 'dish', (.062, .018, .010)); f.bone('blob', 'dish', (.018, .018, -.070))
    f.add('dish', turned([(0, 0), (.062, 0), (.066, .006), (.120, .017), (.139, .024), (.137, .028), (.116, .023), (.070, .015), (0, .014)], 30, zones=['foot'] * 2 + ['china'] * 6), 'china', 'dish', contact=.5)
    f.add('rice', rounded((.092, .034, .050), .014, at=(-.040, .031, .012), deg=(0, 12, 0)), 'rice', 'nig', contact=.5); f.add('fish', sheet(lambda u, v: np.stack([(u - .5) * .118, .052 + .010 * np.cos((u - .5) * 3.0) - .034 * np.abs(v - .5) ** 2 * 4 * .6 - .010 * (np.abs(u - .5) * 2) ** 4, (v - .5) * .070], -1), 9, 7, .009).at(deg=(0, 12, 0)).at((-.040, .003, .012)), 'fish', 'nig', contact=.4)
    f.add('roll', turned([(0, .014), (.034, .014), (.037, .018), (.037, .052), (.034, .056), (.026, .058), (0, .058)], 18, at=(.062, 0, .010), zones=['nori'] * 5 + ['rice']), 'nori', 'roll', contact=.5); f.add('core', globe((.062, .058, .010), (.015, .006, .015), 10, 6), 'fish', 'roll', contact=.3)
    f.eye('eyeL', (-.0140, .050, .0440), .0115, 'nig', deg=(0, 12, 0), flat=.8, iris='#ff3f6c', pupil=.40, irisr=.55, white='#fffbe8', lid='#ff7a3a', lidopen=22, lidtilt=-20, veins=0, dens=1.6, both=False, n=10); f.eye('eyeA', (-.0620, .050, .0540), .0115, 'nig', deg=(0, 12, 0), flat=.8, iris='#ff3f6c', pupil=.40, irisr=.55, white='#fffbe8', lid='#ff7a3a', lidopen=22, lidtilt=20, veins=0, dens=1.6, both=False, n=10); clean(f, 'eyeL', 'eyeA')
    f.add('blob', turned([(0, .014), (.026, .015), (.027, .022), (.018, .034), (.010, .044), (.004, .053), (0, .055)], 14, at=(.018, 0, -.070), shape=lambda a, y: 1 + .08 * np.cos(a * 5)), 'wasabi', 'blob', contact=.5)
    f.coat('china', '#ffffff', shade='#a8a0e8', shine=.10, dots=.3); f.coat('foot', '#3a5ad8', shade='#1c2a80'); f.coat('rice', '#fffbf0', shade='#e0b0a0', shine=.03); f.coat('fish', '#ff7a3a', shade='#d0304a', hi='#ffe0b0', shine=.10); f.coat('nori', '#1f7a5a', shade='#0c2a40', hi='#8ae8b0', shine=.10); f.coat('wasabi', '#a8e83a', shade='#3a9c3a', hi='#f4ffb0', shine=.2)

    @f.under
    def pat(t): P = t.P; r = np.hypot(P[:, 0], P[:, 2]); c = t.at('china'); t.fill(c * t.line(r - .124, .0045), '#3a5ad8'); t.fill(c * t.line(r - .108, .0018), '#ff3f6c'); t.fill(t.at('fish') * t.bands(P[:, 0] * .8 + P[:, 2] * .9 + .003 * np.sin(P[:, 2] * 200), .017, .28), '#ffd8b0')

    def maw(cv): cv.shape([(-34, 12, 1), (0, 6), (34, 12, 1), (24, -20), (0, -28), (-24, -20)], '#7a0c48', 5); [cv.shape([(x - 7, 10, 1), (x + 7, 10, 1), (x, -6, 1)], '#fffbe8', 2.6, smooth=False) for x in (-20, -4, 13)]; [(cv.shape(ellipse((s * 17, 30), 11), '#fffbe8', 3.4), cv.put(cv.mask(ellipse((s * 15, 28), 5.4)), INK), cv.brush([(s * 4, 38), (s * 28, 46)], 5)) for s in (-1, 1)]

    @f.over
    def ink(t): t.decal((.062, .034, .047), (0, 0, 1), .046, maw, on='roll', depth=.012); t.decal((.018, .032, -.050), (0, .3, 1), .034, maw, on='blob', depth=.012); t.stroke([(-.056, .0275, .041), (-.042, .0235, .040), (-.026, .0290, .034)], .0016, on='rice', depth=.012); t.stroke([(.018 - .02, .030, -.092), (.02, .040, -.085)], .0014, on='blob', depth=.012)
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: [p.squash('nig', 1 + .05 * wave(u, 2)), p.squash('roll', 1 + .05 * wave(u, 2, .3)), p.squash('blob', 1 + .09 * wave(u, 2, .6)), p.rot('nig', 0, 6 * wave(u, 1), 0), p.rot('blob', 0, 0, 8 * wave(u, 2, .2)), [p.rot(n, 70 * bump(u, .5, .62)) for n in ('lidL', 'lidA') if n in f.sk.names]]); return f


@scene
def burner():
    """Five little devils under a grate, 1.2 x 5. `glow` warns (.7 s), `flare` is the fire (1.1 s)."""
    f = S('burner', 5.0, 2, 'glow flare', height=1.9, tex=2048, pen=.0085, outline=1.1, light=(-.35, .80, .48), tris=(2000, 12000), show=dict(far=7, views=((0, 24), (35, 30), (70, 20), (90, 60)), close=dict(yaw=50, pitch=24, zoom=1.15, clip='flare', frame=9), close2=dict(yaw=28, pitch=36, zoom=1.4, clip='glow', frame=99), strip=(56, 16), more=[dict(clip='flare', t=.4, yaw=90, pitch=4, zoom=1.2), dict(clip='idle', t=0, yaw=20, pitch=50, zoom=2.6, at=(0, .05, 1.9)), dict(clip='flare', t=.5, yaw=15, pitch=8, zoom=1.7, at=(0, .8, 1.2))]))
    Zs = [-2., -1., 0., 1., 2.]; f.bone('hot', 'root', (0, .02, 0)); [f.bone('d%d' % k, 'root', (0, .02, z)) for k, z in enumerate(Zs)]; [f.bone('f%d' % k, 'root', (0, .035, z)) for k, z in enumerate(Zs)]; [f.bone('g%d' % k, 'root', (0, .035, z)) for k, z in enumerate(Zs)]
    f.add('pan', rounded((1.200, .020, 5.000), .006, at=(0, .010, 0)), 'pit', 'root', contact=.2); f.add('side', [rounded((.075, .050, 5.000), .012, at=(s * .5625, .025, 0)) for s in (-1, 1)] + [rounded((1.050, .050, .075), .012, at=(0, .025, s * 2.4625)) for s in (-1, 1)], 'steel', 'root', contact=.3)
    bars = [z for z in np.arange(-2.30, 2.31, .20) if min(abs(z - q) for q in Zs) > .25]; f.add('bars', [rounded((1.060, .022, .050), .007, at=(0, .034, z)) for z in bars], 'steel', 'root', contact=.3, line=.8); f.add('hotb', [rounded((1.054, .020, .056), .006, at=(0, .012, z)) for z in bars], 'hot', 'hot', contact=0, line=.8)
    f.add('devil', turned([(0, .012), (.300, .012), (.325, .024), (.318, .038), (.285, .044), (.265, .036), (.180, .040), (0, .046)], 24, at=(0, 0, 2.), zones=['ring'] * 5 + ['face'] * 2), 'face', 'd4', contact=.4, dens=1.6); f.add('horns', [horn((s * .215, .040, 1.80), (s * .350, .052, 1.64), .050, (s * .03, 0, .02), 7, 4, flat=.35, up=(0, 1, 0)) for s in (-1, 1)], 'ring', 'd4', contact=.2)
    def tongue(x, h, r, side=1., z=0., seed=0):
        """A flame: fat below, an S that thins out."""
        u = np.linspace(0, 1, 13); q = [(x + side * h * (.052 * np.sin(k * 6.4 + .4) * (.3 + k) + .10 * k ** 3), .026 + h * k, z) for k in u]; R = [r * w for w in np.interp(u, [0, .10, .24, .42, .58, .72, .85, 1], [.62, .92, 1.0, .80, .52, .34, .19, .03])]; return pipe(q, R, 10, 13, flat=.72, up=(0, 0, 1), smooth=False, cap='flat')
    f.add('fire', tongue(0, 1.75, .335), 'fire', 'f2', contact=0, dens=1.25); f.add('lick', [tongue(-.400, 1.05, .150, -.8, .05), tongue(.410, 1.22, .155, 1., -.04), tongue(-.20, .50, .120, -1., .29), tongue(.22, .56, .120, 1., -.29)], 'fire2', 'g2', contact=0)
    for k in range(4): f.again('devil', 'devil%d' % k, 'd%d' % k, pos=(0, 0, Zs[k] - 2.)); f.again('horns', 'horns%d' % k, 'd%d' % k, pos=(0, 0, Zs[k] - 2.))
    for k in (0, 1, 3, 4): f.again('fire', 'fire%d' % k, 'f%d' % k, pos=(0, 0, Zs[k]), deg=(0, (0, 90, 0, -90, 180)[k], 0)); f.again('lick', 'lick%d' % k, 'g%d' % k, pos=(0, 0, Zs[k]), deg=(0, (0, 90, 0, -90, 180)[k], 0))
    f.coat('pit', '#3a1458', shade='#16062c', light=0); f.coat('steel', '#6a78b8', shade='#2a2870', hi='#d8e8ff', shine=.15, scuff=.5); f.coat('ring', '#ff5a2a', shade='#9c1c3c', hi='#ffd08a', shine=.10, ao=.3); f.coat('face', '#ff8a2a', shade='#c83a2a', shine=.05, ao=.2); f.coat('hot', '#ffd23a', shade='#ff5a1f', glow=1., ao=0); f.coat('fire', '#ff7a1f', shade='#e8283a', hi='#ffe04a', glow=1., ao=0, light=0, dots=.3); f.coat('fire2', '#ffb01f', shade='#ff5a1f', glow=1., ao=0, light=0, dots=.3)

    @f.under
    def pat(t):
        P = t.P; b = t.at('fire'); y = P[:, 1]; u = np.clip((y - .026) / 1.75, 0, 1); x = P[:, 0] - 1.75 * (.052 * np.sin(u * 6.4 + .4) * (.3 + u) + .10 * u ** 3); R = .335 * np.interp(u, [0, .10, .24, .42, .58, .72, .85, 1], [.62, .92, 1.0, .80, .52, .34, .19, .03]); t.fill(b * t.edge(np.abs(x) - R * .70 + .02 * np.sin(y * 14)) * (u < .80), '#ffc21f'); t.fill(b * t.edge(np.abs(x) - R * .46 + .015 * np.sin(y * 17 + 1)) * (u < .56), '#fff2a0'); q = t.at('fire2'); t.fill(q * (y < .26 + .05 * np.sin(P[:, 0] * 40)), '#fff2a0')

    def devil(cv):
        """Seen from above, looking up."""
        for s in (-1, 1): cv.shape([(s * 6, 8, 1), (s * 20, 20), (s * 36, 26, 1), (s * 34, 8), (s * 18, 2)], '#fff2a0', 4); cv.put(cv.mask(ellipse((s * 21, 11), 5)), INK); cv.brush([(s * 3, 14), (s * 20, 28), (s * 38, 36)], 6, taper=(.1, .4))
        cv.shape([(-38, -6, 1), (-18, -14), (0, -16), (18, -14), (38, -6, 1), (28, -30), (0, -40), (-28, -30)], '#5a0a3c', 4.4); [cv.shape([(x - 6, y, 1), (x + 6, y, 1), (x, y - 13, 1)], '#fffbe8', 2.4, smooth=False) for x, y in ((-24, -11), (-10, -14), (4, -15), (18, -13))]

    def rage(cv):
        """The face in the flame."""
        for s in (-1, 1): cv.shape([(s * 5, 6, 1), (s * 22, 22), (s * 34, 30, 1), (s * 33, 10), (s * 18, 1)], '#fffbe8', 4); cv.put(cv.mask(ellipse((s * 19, 11), 5.5)), INK); cv.brush([(s * 2, 12), (s * 20, 30), (s * 38, 42)], 6.5, taper=(.1, .4))
        cv.shape([(-32, -10, 1), (-14, -4), (0, -7), (14, -4), (32, -10, 1), (24, -40), (0, -50), (-24, -40)], '#7a0c3c', 5); [cv.shape([(x - 6, y, 1), (x + 6, y, 1), (x, y - 14, 1)], '#fffbe8', 2.6, smooth=False) for x, y in ((-20, -8), (-7, -7), (7, -7), (20, -8))]; [cv.shape([(x - 6, y, 1), (x + 6, y, 1), (x, y + 12, 1)], '#fffbe8', 2.6, smooth=False) for x, y in ((-12, -43), (0, -46), (12, -43))]

    @f.over
    def ink(t):
        t.decal((0, .046, 2.), (0, 1, 0), .50, devil, up=(0, 0, -1), on='devil', depth=.02); t.decal((.03, .56, .2), (0, 0, 1), .56, rage, on='fire', depth=.17); t.decal((.03, .56, -.2), (0, 0, -1), .56, rage, on='fire', depth=.17)

    def fire(p, u, big, lick, T=1.):
        for k in range(5): w = wave(u, 5, .23 * k); v = wave(u, 7, .31 * k); b, l = max(big(k), .012), max(lick(k), .012); p.size('f%d' % k, b ** .6 * (1 - .07 * w), b * (1 + .12 * w), b ** .6 * (1 - .07 * w)).rot('f%d' % k, 0, 0, 5 * v * T).size('g%d' % k, l ** .6 * (1 - .06 * v), l * (1 + .20 * v), l ** .6 * (1 - .06 * v)).rot('g%d' % k, 0, 0, -5 * w * T); 0 if b > .02 else p.move('f%d' % k, y=-.025); 0 if l > .02 else p.move('g%d' % k, y=-.025)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: fire(p, u, lambda k: 0, lambda k: 0)); f.clip('glow', .7, fn=lambda p, t, u: [p.move('hot', y=.024 * ramp(t, 0, .18)), fire(p, u, lambda k: .02 + .05 * ramp(t, .3, .7), lambda k: .10 * ramp(t, .05 + .03 * k, .3) + .06 * ramp(t, .5, .7)), [p.size('d%d' % k, 1 + .05 * wave(u, 6, .2 * k) * ramp(t, 0, .3), 1, 1 + .05 * wave(u, 6, .2 * k) * ramp(t, 0, .3)) for k in range(5)]])

    def flare(p, t, u):
        up = lambda k: key(t, (0, .07), (.07 + .015 * k, 1.12, 'out'), (.20 + .01 * k, .94, 'ease'), (.86, 1.0, 'ease'), (1.04 + .015 * k, .001, 'in'), (1.15, .001))                     # noqa: E731
        p.move('hot', y=.024 * (1 - ramp(t, .85, 1.15))); fire(p, u * 1.15 / 1.15, up, lambda k: up(k) * .98 if t < .95 else up(k) * .9)
    f.clip('flare', 1.15, fn=flare, events=[(0., 'fire')]); return f


@scene
def bass():
    """The stolen bass. Four strings, two horns, one mood. Stands on its strap button at the origin and is turned by the game."""
    f = S('bass', 1.2, 2, '', height=1.22, tex=2048, pen=.0042, tris=(3000, 9000), show=dict(far=4, lift=1.0, zoom=.78, views=((0, 4), (38, 8), (90, 4), (180, 4)), close=dict(yaw=14, pitch=6, zoom=2.0, at=(0, .27, 0)), close2=dict(yaw=-24, pitch=6, zoom=2.6, at=(0, 1.08, 0)), strip=(20, 6, .8)))
    f.bone('all', 'root', (0, 0, 0)); f.bone('neck', 'all', (0, .48, 0)); f.bone('head', 'neck', (0, 1.00, 0)); f.bone('jaw', 'all', (0, .150, .035)); f.bone('strap', 'all', (.16, .30, -.05))
    body = [(-.02, .005), (-.115, .012), (-.190, .060), (-.212, .135), (-.178, .215), (-.158, .275), (-.176, .345), (-.215, .425), (-.232, .520), (-.215, .585, 1), (-.165, .520), (-.110, .455), (-.050, .428), (.030, .432), (.085, .455), (.128, .500), (.175, .530, 1), (.186, .455), (.168, .370), (.146, .300), (.168, .225), (.205, .145), (.192, .065), (.120, .012)]
    f.add('body', slab(Comicpts(body), .058, .014), 'red', 'all', dens=1.1, contact=.4); f.add('guard', slab(Comicpts([(-.060, .410), (.060, .418), (.120, .440), (.140, .370), (.115, .300), (.085, .245), (.100, .200), (.055, .175), (-.055, .175), (-.100, .215), (-.075, .270), (-.110, .330)]), .010, .003).at((0, 0, .032)), 'guard', 'all', contact=.4)
    f.add('neck', rounded((.056, .620, .030), .010, at=(0, .700, .030), taper=.80), 'wood', Chain(['all', 'neck', 'head'], (0, 1.05, .03)), contact=.4); f.add('board', rounded((.052, .600, .010), .003, at=(0, .705, .048), taper=.80), 'board', Chain(['all', 'neck', 'head'], (0, 1.05, .03)), contact=.3)
    f.add('head', slab(Comicpts([(-.024, .985, 1), (.024, .985, 1), (.050, 1.020), (.058, 1.075), (.046, 1.140), (.070, 1.205, 1), (.010, 1.180), (-.040, 1.195), (-.090, 1.180, 1), (-.056, 1.120), (-.060, 1.050), (-.046, 1.012)]), .030, .008).at((0, 0, .026)), 'red', 'head', contact=.4)
    f.add('pegs', [merge(brace((s * .050, y, .026), (s * .098, y + .006, .026), .0065, 6), rounded((.018, .034, .020), .005, at=(s * .108, y + .008, .026))) for s, y in ((-1, 1.060), (-1, 1.112), (1, 1.052), (1, 1.106))], 'gold', 'head', contact=.3); f.add('posts', [turned([(0, 0), (.0100, 0), (.0100, .012), (.0070, .016), (0, .017)], 8, at=(s * .026, y, .041), **Z) for s, y in ((-1, 1.060), (-1, 1.112), (1, 1.052), (1, 1.106))], 'gold', 'head', line=.7)
    f.add('strings', [pipe([(x * 1.10, .205, .052), (x, .60, .0570), (x * .78, 1.000, .0535), (x * 1.5, 1.05 + .05 * (k % 2), .056)], .0021 - .0002 * k, 4, 9) for k, x in enumerate((-.0195, -.0065, .0065, .0195))], 'string', Chain(['all', 'neck', 'head'], (0, 1.05, .05)), line=.5, contact=0)
    f.add('bridge', rounded((.076, .034, .026), .006, at=(0, .205, .044)), 'gold', 'all', contact=.4); f.add('nut', rounded((.050, .010, .014), .003, at=(0, 1.000, .050)), 'bone', 'head', contact=.3)
    f.eye('eyeL', (-.066, .338, .046), .044, 'all', deg=(0, -4, 0), flat=.66, iris='#ffd21f', pupil=.32, irisr=.62, white='#fffbe8', lid='#ff2f5c', lidopen=22, lidtilt=-20, glow=.5, veins=6, dens=1.5); clean(f, 'eyeL'); f.deepen(1.10, 'lidL')
    f.add('hole', turned([(0, 0), (.108, 0), (.108, .006), (0, .006)], 20, scale=(1, 1, .42), edge=99).at(deg=(90, 0, 0)).at((0, .116, .030)), 'throat', 'jaw', contact=0, line=.4); f.add('teeth', teeth([(-.098, .138, .040), (-.05, .150, .044), (0, .153, .045), (.05, .150, .044), (.098, .138, .040)], 9, [.022, .034, .028, .038, .030, .038, .028, .034, .022], (0, -1, .1), .0115, jitter=.12, shrink=0), 'bone', 'all', contact=.1, line=.8)
    f.add('teethD', teeth([(-.085, .090, .040), (0, .070, .044), (.085, .090, .040)], 7, [.020, .028, .024, .030, .024, .028, .020], (0, 1, .1), .0105, jitter=.12, shrink=0), 'bone', 'jaw', contact=.1, line=.8); w = lambda a0, a1, n: [(np.cos(a) * .114, .116 + np.sin(a) * .049, .036) for a in np.linspace(a0, a1, n)]                     # noqa: E731
    f.add('lipU', pipe(w(0, np.pi, 11), .0100, 7, 13), 'lip', 'all', contact=.4); f.add('lipD', pipe(w(0, -np.pi, 11), .0110, 7, 13), 'lip', 'jaw', contact=.4); f.add('knobs', [turned([(0, 0), (.0150, 0), (.0155, .010), (.0120, .018), (0, .019)], 12, at=(x, y, .029), **Z) for x, y in ((.150, .110), (.160, .165))], 'gold', 'all', contact=.4)
    f.add('strap', pipe([(-.215, .560, -.020), (-.250, .50, -.080), (-.150, .34, -.115), (.02, .19, -.110), (.13, .08, -.085), (.075, .020, -.035)], .034, 6, 15, flat=.16, up=(0, 0, 1)), 'strap', lambda V: (lambda s: {'strap': s, 'all': 1 - s})(np.clip((-V[:, 2] - .03) / .08, 0, 1)), contact=.3, wobble=.3)
    f.coat('red', '#ff2f5c', shade='#8a0c50', hi='#ffb8b0', shine=.08); f.coat('guard', '#fff4dc', shade='#e09a9c', hi='#ffffff', shine=.05); f.coat('wood', '#e89a4a', shade='#8a3a2a', hi='#ffe0a8'); f.coat('board', '#6a2a48', shade='#2c0c30', shine=.05); f.coat('gold', '#ffc62a', shade='#b0501c', hi='#fff4b0', shine=.5); f.coat('string', '#e8f0ff', shade='#8a90c8', shine=.5); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.3); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#7a2ae8', shade='#3a0c8a', hi='#d8b0ff', shine=.35); f.coat('strap', '#29c7d6', shade='#1c4a9c')

    @f.under
    def pat(t):
        P = t.P; b = t.at('board'); d = np.array([.4 + .6 * (1 - 2 ** (-k / 12.)) / (1 - 2 ** (-15 / 12.)) for k in range(16)]); [t.fill(b * t.line(P[:, 1] - y, .0022), '#ffd88a') for y in d + .02]; [t.fill(b * t.edge(np.hypot(P[:, 0], P[:, 1] - y) - .008) * (P[:, 2] > .05), '#29c7d6') for y in (.565, .655, .765, .892)]
        r = t.at('body'); t.fill(r * (P[:, 2] < -.02) * (np.abs(P[:, 0] - .3 * (P[:, 1] - .25)) < .030), '#ffd23a'); t.fill(t.at('strap') * t.bands(P[:, 1] - P[:, 0], .060, .4), '#ffe04a')

    def skull(cv): cv.shape([(-26, -6), (-30, 20), (-16, 38), (0, 42), (16, 38), (30, 20), (26, -6), (15, -14, 1), (14, -34, 1), (-14, -34, 1), (-15, -14, 1)], '#fffbe8', 4, tone='#e09ac0'); [cv.shape(ellipse((s * 12, 8), 8, 9), INK, 1) for s in (-1, 1)]; cv.shape([(0, -2, 1), (-4, -10, 1), (4, -10, 1)], INK, 1); [cv.brush([(x, -16), (x, -32)], 2) for x in (-7, 0, 7)]

    @f.over
    def ink(t):
        t.decal((0, .30, -.03), (0, 0, -1), .24, skull, on='body', depth=.02)
        for s in (-1, 1): t.stroke([(s * .016, .372, .038), (s * .060, .402, .038), (s * .118, .392, .038)], .0100, on=None, depth=.02, taper=(.1, .4)); t.stroke([(s * .125, .150, .030), (s * .140, .126, .030), (s * .134, .100, .030)], .0044, on='body', depth=.02); t.stroke([(s * .035, .285, .038), (s * .066, .280, .038), (s * .096, .292, .038)], .0034, on='guard', depth=.02)
        t.stroke([(-.205, .545, .030), (-.212, .470, .030), (-.190, .400, .030)], .0060, '#ffe0d8', on='body', depth=.02)
    f.clip('idle', 1.4, loop=True, fn=lambda p, t, u: [p.squash('all', 1 + .022 * wave(u, 2)).rot('all', 0, 0, 2.5 * wave(u, 1)).rot('neck', 0, 0, -4 * wave(u, 1, -.08)).rot('head', 0, 0, -8 * wave(u, 1, -.16)).move('jaw', y=-.020 * abs(wave(u, 2)) + .006).rot('strap', 0, 8 * wave(u, 1, -.1), 0)] + [p.rot('lid' + n, -6 + 70 * bump(u, .52, .62)).rot('eye' + n, 0, 10 * wave(u, 1)) for n in 'LR']); return f


if __name__ == '__main__': main()
