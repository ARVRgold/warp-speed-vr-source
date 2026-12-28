"""CEASE and DESIST: one firm, one set of bones and clips, two bodies. Not a foe; cease.py and desist.py call build(id).
Two courthouse golems in pinstripe jackets, legs like columns (nobody could find trousers for them). Their necks are the handles of their heads: CEASE is a gavel, DESIST a rubber stamp with the pad up.
For `gavel` they bow and hit the floor with their own head."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

BOTH = dict(
    cease=dict(title='CEASE', card='He objects to everything that is fired.', acc='#4fdcff', lh=1.00, sh=1.86, sw=.52, tw=.47, bw=.34, d=.285, hy=2.44, lx=.20, lr=.150, mask=(.255, .345, .20), stride=1.75,
               cloth=('#2f62e8', '#141c78', '#9cc4ff'), line='#a8d0ff', tie=('#ffcf33', '#b4541c'), stone=('#e4ecff', '#6a74c4'), vein='#a8b6ee', glow='#4fdcff', wood=('#ff9a3c', '#a83a2e', '#ffdc9a'), iris='#2f8cff', drop=-.40, bend=88., nod=(0, 90, 0), ext=.34),
    desist=dict(title='DESIST', card='He objects to everything that touches him.', acc='#ff4a3a', lh=.80, sh=1.62, sw=.72, tw=.66, bw=.54, d=.37, hy=2.09, lx=.30, lr=.205, mask=(.340, .285, .21), stride=1.75,
                cloth=('#e8283c', '#6a0a3c', '#ff9a8a'), line='#ffc4b0', tie=('#3a1c5e', '#1c0c34'), stone=('#fff0dc', '#b4647c'), vein='#f0c4b4', glow='#ff8a2a', wood=('#5a34a8', '#24104e', '#b89cff'), iris='#ff5a1f', drop=-.12, bend=92., nod=(84, 0, 0), ext=.36))


def build(id):
    Q = BOTH[id]; I = id == 'cease'; lh, sh, sw, hy, lx, D_ = Q['lh'], Q['sh'], Q['sw'], Q['hy'], Q['lx'], Q['d']
    f = Foe(id, Q['title'], Q['card'], floor=3, size=2.7, radius=.70 if I else .85, height=2.7, tex=2048, pen=.0115, accent=Q['acc'], stats=stats(id), stride=Q['stride'], aim='head', aimLimit=(40, 18), outline=1.4, pitch=8)
    NK = V3(0, sh + .03, .03); HB = V3(0, hy - .33, .05)
    f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, lh, 0)); f.bone('body', 'hips', (0, lh + .10, 0)); f.bone('neck', 'body', NK); f.bone('head', 'neck', HB); f.bone('jaw', 'head', (0, hy - .10, .14)); f.bone('scroll', 'head', (0, hy - .185, .33)); f.bone('tie', 'body', (0, sh - .06, D_ + .02))
    SL, EL, HL = V3(-sw, sh - .13, 0), V3(-sw - .17, sh - .58, -.04), V3(-sw - .19, sh - 1.00, .08); KL, AL = V3(-lx - .03, lh * .52, .04), V3(-lx - .04, .17, 0)
    for s, S_ in ((-1, 'L'), (1, 'R')):
        m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HL * m); f.bone('idx' + S_, 'hand' + S_, (HL + V3(-.03, -.14, .072) * (1.28 if I else 1.51)) * m); f.bone('leg' + S_, 'hips', (s * lx, lh - .02, 0)); f.bone('shin' + S_, 'leg' + S_, KL * m); f.bone('foot' + S_, 'shin' + S_, AL * m)
        f.bone('coat' + S_, 'body', (s * .2, lh + .10, 0)); f.bone('brow' + S_, 'head', (s * .10, hy + .10, .34)); f.bone('wig' + S_, 'head', (s * (.30 if I else .40), hy + .12, .08))

    # ---- jacket: a block with shoulders, cut so well that it nearly hides the masonry
    tw, bw = Q['tw'], Q['bw']; S = Sculpt(res=.021, zone='cloth', bone='body')
    S.add(extrude((0, 0, 0), [(-tw - .04, sh - .10), (-tw + .04, sh + .02), (-.14, sh + .07), (.14, sh + .07), (tw - .04, sh + .02), (tw + .04, sh - .10), (bw, lh + .02), (-bw, lh + .02)], D_ - .03, .10)).add(ell((0, sh - .32, .06), (tw * .82, .34, D_)), .10)
    if not I: S.add(ell((0, lh + .22, .10), (.50, .30, .40)), .12)
    f.sculpt('jacket', S, tris=1300, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(lh, lh + .16, V[:, 1])), maxedge=.28, contact=.5)
    sk = lambda a: (np.abs(np.cos(a)) ** 3.2 + np.abs(np.sin(a)) ** 3.2) ** (-1 / 3.2)                                             # noqa: E731
    f.add('hem', turned([(bw * .86, lh + .16), (bw * 1.03, lh + .15), (bw * 1.10, lh + .02), (bw * 1.28, lh - .24), (bw * 1.22, lh - .27), (bw * 1.12, lh - .22)], 24, shape=lambda a, y: sk(a), edge=60).at(scale=(1, 1, (D_ + .03) / bw)), 'cloth', lambda V: (lambda k, l: {'body': 1 - k, 'coatL': k * l, 'coatR': k * (1 - l)})(ss(lh + .08, lh - .12, V[:, 1]), ss(.08, -.08, V[:, 0])), wobble=.2, line=.9, contact=.4)
    y0, y1 = lh + .28, sh + .06; VX = lambda y: .015 + (.155 if I else .20) * ss(y0, y1, y)                                         # noqa: E731

    def lap(u, v): y = y0 + (y1 - y0) * v; w = .02 + (.16 if I else .21) * np.sin(np.pi * np.minimum(v * .74, 1)) ** .9 * (v < .72) + .10 * (v >= .72); return onto(S, -VX(y) - w * u, y, .014 + .018 * np.sin(np.pi * u))    # noqa: E306,E704
    f.add('lapelL', sheet(lap, 3, 8, .026), 'cloth', 'body', line=1., contact=.7); f.mirror('lapelL')
    f.add('butL', same([turned([(0, 0), (.038, 0), (.042, .012), (.030, .020), (0, .014)], 8, edge=80).at(onto(S, x, y, .010), R=look((x * .3, 0, 1))) for x, y in ((-.155, y0 - .02), (-.165, y0 - .17))]), 'gold', 'body', line=.8, contact=.4); f.mirror('butL')
    f.add('collar', sheet(lambda u, v: (lambda a, w: np.stack([np.sin(a) * (.150 + .05 * v), sh + .02 + (.135 - .05 * w ** 2) * (1 - v) + .02 * v, .03 + np.cos(a) * (.135 + .07 * v)], -1))(np.radians(-168 + 336 * u), np.abs(u * 2 - 1)), 14, 2, .022).at(), 'shirt', 'body', line=.9, contact=.4) if False else f.add('collar', merge(*[plate([(0, .0), (s * .13, .055), (s * .165, -.03), (s * .05, -.115)], .030, .010).at((0, sh + .075, D_ - .02 if I else D_ + .01), (-24, s * 20, 0)) for s in (-1, 1)], turned([(.125, sh), (.155, sh), (.150, sh + .10), (.125, sh + .10)], 16, edge=70).at((0, 0, .03))), 'shirt', 'body', line=.9, contact=.5)
    TZ = [onto(S, 0, y, .030) for y in np.linspace(sh + .01, y0 + .06, 5)]
    f.add('tie', merge(rounded((.095, .085, .07), .022, at=TZ[0] + (0, .035, .02)), pipe([TZ[0], TZ[1], TZ[2], TZ[3], TZ[4], TZ[4] + (0, -.06, 0)], [.036, .052, .062, .070, .060, .008], 6, 7, flat=.35, up=(0, 0, 1))), 'tie', lambda V: (lambda k: dict(body=1 - k, tie=k))(ss(sh, sh - .22, V[:, 1])), line=.9, wobble=.2, contact=.5)

    # ---- arms in sleeves, fists of marble with light in the cracks
    r = 1. if I else 1.18; fr_ = 1.28
    f.add('armL', pipe([SL + (.10, .03, 0), SL + (-.03, -.01, 0), (SL + EL) / 2 + (-.02, 0, 0), EL, (EL + HL) / 2, HL + (0, .07, -.01)], [.13 * r, .165 * r, .148 * r, .135 * r, .138 * r, .148 * r], 11, 9), 'cloth', Chain(['armL', 'foreL'], tuple(HL), .5), contact=.4, wobble=.05); f.mirror('armL')
    f.add('cuffL', turned([(.09, -.05), (.142 * r, -.055), (.148 * r, .0), (.138 * r, .06), (.09, .06)], 12, edge=70).at(HL + (0, .035, 0), R=look(EL - HL)), 'shirt', 'foreL', line=.9); f.mirror('cuffL')
    H_ = Sculpt(res=.0145 if I else .016, zone='stone', bone='handL'); H_.add(box(HL + (0, -.125 * r * fr_, .012), (.085 * r * fr_, .105 * r * fr_, .125 * r * fr_), .035)).add(box(HL + (.095 * r * fr_, -.10 * r * fr_, .085 * r * fr_), (.036 * r * fr_, .075 * r * fr_, .042 * r * fr_), .02, (0, 0, 14)), .012)
    for z in (-.072, -.002): H_.add(box(HL + V3(-.030, -.225, z + .0) * r * fr_, (.058 * r * fr_, .062 * r * fr_, .030 * r * fr_), .016), .004)
    f.sculpt('fistL', H_, tris=430, weights='handL', wobble=0); f.mirror('fistL')
    f.add('idxL', pipe([HL + V3(-.03, -.14, .072) * r * fr_, HL + V3(-.032, -.23, .074) * r * fr_, HL + V3(-.030, -.36, .074) * r * fr_], [.040 * r * fr_, .040 * r * fr_, .034 * r], 6, 4, shape=None), 'stone', 'idxL', line=.8, contact=.4); f.mirror('idxL')

    # ---- column legs: shaft, joint of light, shaft, base
    lr = Q['lr']; flute = lambda a, y: 1 + .045 * np.abs(np.cos(a * 5))                                                             # noqa: E731
    ky = lh * .52; f.add('thighL', turned([(0, ky + .03), (lr * .80, ky + .03), (lr * .92, ky + .07), (lr, ky + .11), (lr * 1.04, lh + .02), (0, lh + .02)], 20, zones=['stone'] * 5, edge=75, shape=flute).at((-lx - .012, 0, .02)), 'stone', 'legL', line=.9, contact=.5)
    f.add('shinL', turned([(0, .13), (lr * 1.02, .13), (lr * 1.06, .17), (lr * .98, .22), (lr * .94, ky - .09), (lr * .86, ky - .05), (0, ky - .05)], 20, edge=75, shape=flute).at((-lx - .036, 0, .02)), 'stone', 'shinL', line=.9, contact=.5)
    f.add('kneeL', globe((-lx - .025, ky - .01, .025), (lr * .74, .085, lr * .74), 12, 6), 'glow', 'shinL', line=.5, contact=0)
    f.add('plinthL', merge(rounded((lr * 2.75, .085, lr * 3.1), .022, at=(-lx - .04, .044, .04)), turned([(lr * .9, .08), (lr * 1.30, .085), (lr * 1.36, .115), (lr * 1.28, .150), (lr * .95, .155)], 18, edge=70).at((-lx - .04, 0, .02))), 'stone', 'footL', line=1., contact=.5); f.mirror('thighL', 'shinL', 'kneeL', 'plinthL')

    # ---- neck = the turned handle, head = the tool
    f.add('neck', turned([(0, sh - .42), (.060, sh - .42), (.066, sh - .05), (.085, sh + .02), (.062, sh + .07), (.058, hy - .36), (.095, hy - .33), (.10, hy - .28), (0, hy - .28)], 12, zones=['wood'] * 5 + ['gold'] * 3, edge=60).at((0, 0, .035)), 'wood', lambda V: (lambda k: dict(neck=1 - k, head=k))(ss(hy - .42, hy - .34, V[:, 1])), line=.9)
    if I:                                                                                                                          # gavel
        P = [(0, -.64), (.250, -.64), (.300, -.615), (.312, -.56), (.312, -.44), (.332, -.43), (.332, -.36), (.285, -.345), (.262, -.30), (.262, .30), (.285, .345), (.332, .36), (.332, .43), (.312, .44), (.312, .56), (.300, .615), (.250, .64), (0, .64)]
        f.add('tool', turned(P, 26, zones=['wood', 'wood', 'wood', 'wood', 'gold', 'gold', 'gold', 'wood', 'wood', 'wood', 'gold', 'gold', 'gold', 'wood', 'wood', 'wood', 'wood'], edge=62).at((0, hy, .035), (0, 0, 90)), 'wood', 'head', line=.9, contact=.4)
    else:                                                                                                                          # stamp, pad up
        f.add('tool', turned([(.10, hy - .29), (.30, hy - .27), (.375, hy - .16), (.375, hy + .20), (.44, hy + .235), (.46, hy + .27), (.46, hy + .32), (.40, hy + .32), (0, hy + .32)], 28, zones=['wood', 'wood', 'wood', 'wood', 'gold', 'gold', 'gold', 'gold'], shape=lambda a, y: (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** (-1 / 5), edge=60).at((0, 0, .02), scale=(1.14, 1, .84)), 'wood', 'head', line=.9, contact=.4)
        f.add('pad', rounded((.92, .115, .66), .035, at=(0, hy + .365, .02)), 'ink', 'head', line=.9, contact=.3)
        f.add('drips', merge(*[pipe([(x, hy + .325, z), (x * 1.01, hy + .28 - l * .3, z + .012), (x * 1.01, hy + .27 - l, z + .010)], [.030, .026, .034], 6, 5) for x, l, z in ((-.36, .06, .36), (-.25, .15, .385), (.19, .06, .39), (.31, .19, .375))]), 'ink', 'head', line=.7, contact=.2)
    M_ = Q['mask']; mx, my, mz = M_; mc = V3(0, hy - .01, .20 if I else .235); H = Sculpt(res=.0135, zone='stone', bone='head')
    H.add(ell(mc, (mx, my, mz))); ez = .345 if I else .385; ex = .105 if I else .145; ey = hy + .055
    H.pair(ell((-ex, ey - .13, ez - .02), (.095, .075, .07)), .035)
    if I: H.add(tube([(0, hy + .10, .37), (0, hy + .01, .455), (0, hy - .075, .470)], [.040, .056, .066], 9), .020).pair(ball((-.045, hy - .072, .425), .036), .012).pair(tube([(-.015, hy + .135, .395), (-.10, hy + .175, .375), (-.205, hy + .155, .290)], [.046, .052, .034], 9), .012, 'stone', 'browL')
    else: H.add(ell((0, hy - .015, .455), (.092, .070, .075)), .020).pair(ball((-.075, hy - .03, .425), .042), .012).pair(tube([(-.02, hy + .125, .415), (-.13, hy + .160, .410), (-.265, hy + .120, .320)], [.056, .062, .044], 9), .012, 'stone', 'browL')
    mw = .150 if I else .215; H.add(ell((0, hy - .285, .235 if I else .27), (mw + .055, .090, .155)), .0, 'stone', 'jaw').cut(box((0, hy - .185, .42), (mw, .026, .20), .016), .010, 'maw', 'head')
    f.sculpt('mask', H, tris=1750, weights=Soft(.022), dens=1.35, wobble=0, contact=.4)
    f.eye('eyeL', (-ex, ey, ez + .012), .088 if I else .098, 'head', deg=(0, -6, 0), iris=Q['iris'], pupil=.34, irisr=.60, lid=Q['stone'][0], lidopen=42, low=Q['stone'][0], lowopen=36, lidtilt=-13 if I else -20, glow=.35, dens=1.5, n=13)
    f.add('teethU', teeth([(-mw * .82, hy - .165, ez + .015), (0, hy - .165, ez + .055), (mw * .82, hy - .165, ez + .015)], 6 if I else 5, .042 if I else .060, (0, -1, .05), .028 if I else .044, jitter=.15, seed=4, sharp=False, k=5, flat=.6, shrink=.05), 'ivory', 'head', line=.7, contact=.4)
    f.add('scroll', sheet(lambda u, v: np.stack([(u - .5) * (.23 if I else .30), hy - .185 + .03 * np.sin(v * 5) - .30 * v ** 2, .33 + .42 * v - .10 * v ** 3], -1), 3, 9, .012), 'paper', 'scroll', line=.9, wobble=.3, contact=0)
    # the wig: rolls of curls down both sides, a parting, and two tails with a bow behind
    W = Sculpt(res=.017, zone='wig', bone='head')
    if I: W.add(ell((0, hy + .27, -.02), (.300, .150, .335))).pair(tube([(-.012, hy + .315, .270), (-.13, hy + .345, .270), (-.255, hy + .275, .240), (-.310, hy + .17, .215)], [.075, .085, .080, .060], 12), .02).keep(plane((0, -1, 0), -(hy + .10)), .01).disp(lambda P: .010 * np.sin(P[:, 2] * 42 + np.abs(P[:, 0]) * 12))
    else: W.pair(ell((-.405, hy + .10, .06), (.085, .16, .28)), .0).add(ell((0, hy + .02, -.285), (.38, .24, .075)), .05)
    f.sculpt('wig', W, tris=620, weights='head', wobble=.08, contact=.5)
    cx = .318 if I else .455; roll = lambda y, w, r_: merge(turned([(0, -w), (r_ * .5, -w), (r_ * .95, -w * .8), (r_, 0), (r_ * .95, w * .8), (r_ * .5, w), (0, w)], 9, edge=80).at((-cx, y, .275 if I else .16), (90, 0, 0)))                                                                      # noqa: E731
    f.add('curlL', merge(*[roll(hy + .165 - .118 * i, .125 - .006 * i, .068 - .002 * i) for i in range(5 if I else 4)]), 'wig', 'wigL', line=.9, wobble=.15, contact=.6); f.mirror('curlL')
    f.add('tails', merge(*[pipe([(s * .06, hy - .10, -.27 if I else -.36), (s * .085, hy - .26, -.33 if I else -.42), (s * .075, hy - .44, -.34 if I else -.44)], [.060, .066, .030], 7, 6) for s in (-1, 1)]), 'wig', 'head', line=.9, wobble=.2); f.add('ribbon', merge(*[plate([(0, .025), (s * .13, .07), (s * .14, -.06), (0, -.025)], .035, .012).at((0, hy - .12, -.345 if I else -.435)) for s in (-1, 1)]), 'tie', 'head', line=.9)

    cl, st, wd = Q['cloth'], Q['stone'], Q['wood']
    f.coat('cloth', cl[0], shade=cl[1], hi=cl[2], rim='#5a8cff' if I else '#d8306a', scuff=0, grime=.08, dots=.9, shine=.05); f.coat('stone', st[0], shade=st[1], hi='#ffffff', rim='#ffd0f0', scuff=.15, grime=.12, dots=.9, shine=.10); f.coat('shirt', '#ffffff', shade='#a49ae0', hi='#ffffff', scuff=0, grime=0); f.coat('tie', Q['tie'][0], shade=Q['tie'][1], shine=.35, scuff=0, grime=0); f.coat('gold', '#ffcf33', shade='#b4541c', hi='#fffbd0', shine=.65, scuff=0, grime=0)
    f.coat('wood', wd[0], shade=wd[1], hi=wd[2], shine=.40, scuff=.12, grime=0, dots=.8); f.coat('maw', '#5a1040', shade='#2a0620', light=0, scuff=0, grime=0); f.coat('ivory', '#fff6dc', shade='#c99a9a', shine=.3, scuff=0, grime=0); f.coat('wig', '#fff6e8', shade='#a894d8', hi='#ffffff', scuff=0, grime=0, dots=1.); f.coat('paper', '#fffdf0', shade='#c8b4d8', hi='#ffffff', scuff=0, grime=0, ao=.2)
    f.coat('glow', Q['glow'], shade=Q['glow'], hi='#ffffff', glow=1., ao=.0, crease=0, solid=0, scuff=0, grime=0, light=.5); f.coat('ink', '#ff1f4e', shade='#a8003c', hi='#ffb0c0', shine=.8, glow=.35, scuff=0, grime=0); f.coat('lidL', st[0], shade=st[1], ao=.15, dots=.4); f.coat('lidR', st[0], shade=st[1], ao=.15, dots=.4); f.coat('lowL', st[0], shade=st[1], ao=.15, dots=.4); f.coat('lowR', st[0], shade=st[1], ao=.15, dots=.4)

    @f.under
    def pattern(t):
        x, y, z = t.P.T; c = t.at('cloth'); arm = t.at('armL'); j = c * t.at('jacket', 'hem'); g = .078 if I else .092; pinstripe(t, j * (np.abs(t.N[:, 0]) < .8), x, g, .0050, Q['line']); pinstripe(t, j * (np.abs(t.N[:, 0]) >= .8), z, g, .0050, Q['line'])
        s, d, a = t.along([SL, EL, HL]); pinstripe(t, c * arm, a * .14, .070, .0045, Q['line']); l = c * t.at('lapelL'); t.fill(l, cl[0]); t.dots(l, .25, cl[2], pitch=6)
        fr = t.at('jacket') * (z > .05) * t.edge(np.abs(x) - VX(y)) * (y > y0) * (y < y1 + .1); t.fill(fr, '#ffffff'); w = t.at('stone'); n = t.noise(3.0 if I else 2.6, 3, 7); v = np.abs(np.mod(n * 5 + (x * .6 + y * .9 + z * .5) * 1.7, 1) - .5); t.fill(w * ss(.060, .030, v) * .85, Q['vein']); t.fill(w * ss(.016, .008, v), st[1])
        q = t.at('wood') * t.at('tool', 'neck'); b = np.sin((np.hypot(y - hy, z) if I else y) * (46 if I else 34) + 5 * t.noise(3.2, 2, 3) + (x * 3 if I else x * 5)); t.fill(q * ss(.55, .75, b), '#e86f24' if I else '#472494')
        e = t.at('tie'); t.fill(e * t.bands(y + x * .9, .075, .36), '#2f62e8' if I else '#ff8a2a'); t.fill(t.at('wig') * t.at('wig') * t.bands(x * .2 + y + .02 * np.sin(z * 22), .062, .18), '#d4c4f0')

    @f.over
    def ink(t):
        x, y, z = t.P.T; j = t.at('jacket'); t.fill(j * (z > .05) * t.line(np.abs(x) - VX(y), .006) * (y > y0) * (y < sh), INK); t.fill(j * (z > .05) * t.edge(np.abs(x + .05 * (y - y0)) - .005) * (y < y0), INK)
        for s in (-1, 1):                                                                                                           # pocket flaps, a folded cloth
            px, py = s * bw * .70, lh + .20; pz = D_ + .1; t.stroke([(px - .09, py, pz), (px + .09, py + .01, pz)], .009, INK, on='jacket', depth=.4, taper=(0, 0)); t.stroke([(px - .09, py - .045, pz), (px + .09, py - .035, pz)], .007, INK, on='jacket', depth=.4, taper=(0, 0))
        w = t.at('curlL'); r_ = np.hypot(np.abs(x) - cx, np.mod(y - hy - .165 + .059, .118) - .059); zc = .375 if I else .265; t.fill(w * (z > zc) * t.line(r_ - .038, .005), '#6a58b0'); t.fill(w * (z > zc) * t.edge(r_ - .014), '#6a58b0'); t.fill(w * (z < .27) * t.edge(np.abs(np.mod(y - hy - .165 + .059, .118) - .059) - .004) * 0, INK)
        # cracks full of light, chips, and ink for the knuckles
        k = 1.28 if I else 1.51; [t.stroke([HL + V3(-.10, -.06, .06) * k, HL + V3(-.11, -.11, .02) * k, HL + V3(-.105, -.15, .05) * k, HL + V3(-.11, -.20, .0) * k], .012, Q['glow'], on='fistL', depth=.06), t.stroke([HL + V3(.0, -.05, .14) * k, HL + V3(-.03, -.10, .15) * k, HL + V3(.01, -.14, .15) * k], .010, Q['glow'], on='fistL', depth=.06)]
        for s in (-1, 1):
            t.stroke([(s * mx * .80, hy + .26 * (1 if I else .62), .26), (s * mx * .62, hy + .20 * (1 if I else .85), .33), (s * mx * .74, hy + .165, .33)], .011, Q['glow'], on='mask', depth=.12) if s < 0 else None; t.stroke([(s * .055, hy - .09, .47), (s * (.125 if I else .19), hy - .125, .42), (s * (.165 if I else .245), hy - .205, .36)], .009, st[1], on='mask', depth=.12); t.stroke([(s * .03, hy + .215, .38), (s * .09, hy + .235, .37), (s * .15, hy + .215, .34)], .007, st[1], on='mask', depth=.12)
        t.stroke([(-.03, hy - .315, .39), (0, hy - .335, .40), (.03, hy - .315, .39)], .009, st[1], on='mask', depth=.12); lg = t.at('thighL', 'shinL'); a = np.arctan2(x + lx + .024, z - .02); t.fill(lg * t.edge(np.abs(np.mod(a * 5 / np.pi, 1) - .5) * .11 - .009), st[1]); [t.stroke([(-lx - .02 + lr * .5, ky + .30, .3), (-lx + lr * .1, ky + .22, .3), (-lx + lr * .4, ky + .14, .3), (-lx, ky + .08, .3)], .010, Q['glow'], on='thighL', depth=.3)]
        pa = t.at('paper'); t.fill(pa * t.edge(np.abs(np.mod(z / .042, 1) - .5) * .042 - .005) * (np.abs(x + .02 * np.sin(z * 90)) < .075) * t.edge(-np.abs(np.mod(x * 31 + z * 7, 1) - .5) + .10), '#6a58b0'); t.fill(pa * t.edge(np.hypot(x - .055, z - .66) - .028), '#ff1f4e')
        if I:                                                                                                                      # rings of the blows on both ends
            en = t.at('tool') * (np.abs(x) > .60); rr = np.hypot(y - hy, z - .035); t.fill(en * t.line(np.mod(rr, .062) - .031, .005), '#a83a2e'); t.fill(en * t.edge(rr - .05), '#ffdc9a')
        else:                                                                                                                      # what the pad prints: a hand that says no
            def palm(cv): cv.put(cv.mask(ellipse((0, -12), 22, 24)), '#7a0030'); [cv.brush([(u * .55, 4), (u, v)], 9, '#7a0030', taper=(0, 0)) for u, v in ((-20, 34), (-7, 42), (7, 42), (20, 34))]; cv.brush([(16, -14), (38, 8)], 9, '#7a0030', taper=(0, 0))                                                          # noqa: E704
            t.decal((0, hy + .43, .02), (0, 1, 0), .46, palm, up=(0, 0, 1), on='pad', depth=.05); pm = t.at('pad'); t.fill(pm * (y > hy + .40) * t.line(np.maximum(np.abs(x) - .385, np.abs(z - .02) - .255), .010), '#7a0030')

    # ---- moves
    SC = 0 if I else 1; hx = sw + .20; hyy = sh - 1.00

    def after(p, g, to, Ro):
        p.rot('neck', *g['nr']); p.move('neck', y=g['nk'][0]); [p.rot('idx' + n, 0, 0, -s * g['i' + n.lower()][0]) for n, s in (('L', -1), ('R', 1))]; [p.size('idx' + n, 1, 1 - .2 * g['i' + n.lower()][0] / 110, 1) for n in 'LR']; p.rot('browL', 0, 0, -g['brow'][0]); p.rot('browR', 0, 0, g['brow'][0]); p.move('browL', y=-.012 * g['brow'][0] / 10); p.move('browR', y=-.012 * g['brow'][0] / 10); p.rot('lidL', g['lid'][0]); p.rot('lidR', g['lid'][0]); k = max(g['roll'][0], .001); p.size('scroll', max(min(k * 2, 1), .001), max(min(k * 1.4, 1), .001), k); p.move('scroll', z=-.10 * (1 - min(k * 3, 1))); p.rot('eyeL', 0, g['look'][0]); p.rot('eyeR', 0, g['look'][0])
    R = Puppet(dict(LH=[-hx, hyy + .04, .16], RH=[hx, hyy + .04, .16], LF=[-lx - .06, .17, 0], RF=[lx + .06, .17, 0], lf=[0, -9, 0], rf=[0, 9, 0], le=[-1, -.1, -.6], re=[1, -.1, -.6], lw=[-14, 0, 0], rw=[-14, 0, 0], nr=[0, 0, 0], nk=0., il=110., ir=110., brow=0., lid=0., roll=0., look=0.), None, after, hands='root', pairs=(('il', 'ir'),))
    mk, on, track, P0 = R.mk, R.on, R.track, R.P0; B0 = mk(); T1 = V3(.03, sh - .10, D_ + .24)                                          # hand at the knot of the tie
    SW = [(['coatL', 'coatR'], 2.4, .25, .9), ('tie', 2.6, .22, .9), (['wigL', 'wigR'], 3.4, .22, .8)]

    def idle(p, t, u):                                                                                                         # taps a plinth, straightens the tie, looks across to the partner
        a, b = np.sin(TAU * u), np.sin(TAU * 2 * u); k = bump(u, .42, .80); tap = max(np.sin(TAU * 4 * u), 0) * bump(u, .02, .46); on(p, mk(hip=[-.03 * k + .015 * a, -.02 + .010 * b, 0], hr=[0, 0, 1.2 * a], br=[1.5 * b, 5 * a, -1.5 * a], hd=[4 * k - 1, -12 * bump(u, .05, .40) + 6 * k, 3 * a], RH=lerp(P0['RH'], T1, k), rw=lerp([-14, 0, 0], [-150, 0, -30], k), re=lerp(P0['re'], [1, -.4, -.1], k), RF=[lx + .06, .17 + .03 * tap, 0], rf=[-14 * tap, 9, 0], look=-22 * bump(u, .05, .40), brow=4 * a, lid=6 * k)); p.rot('tie', 0, 0, 9 * np.sin(TAU * 6 * u) * k)

    f.clip('idle', 3.0, loop=True, fn=idle, events=[(.375 * .5, 'step'), (.375 * 1.5, 'step')] if False else None, follow=SW)

    def move(p, t, u):                                                                                                         # columns do not bend much: he marches from side to side
        q = {}; L = Q['stride']
        for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, ok = stride(u, L, .17, .52, ph); q[n] = ([s * (lx + .03), .17 + y, z], [0 if ok else 20 * np.sin(np.pi * min(y / .17, 1)), s * 5, 0])
        w = wave(u, 1, -.02); c = np.cos(TAU * (u - .26)); b = abs(np.sin(TAU * (u - .26))); on(p, mk(hip=[-.055 * c, -.10 - .03 * SC + .05 * b, 0], hr=[5, -9 * w, 6 * c], br=[5, 16 * w, -9 * c], hd=[-7, -8 * w, 5 * c], LF=q['L'][0], RF=q['R'][0], lf=q['L'][1], rf=q['R'][1], LH=[-hx - .02, hyy + .12, .10 + .36 * w], RH=[hx + .02, hyy + .12, .10 - .36 * w], lw=[-20 - 24 * w, 0, 0], rw=[-20 + 24 * w, 0, 0], brow=6)); [p.rot('coat' + n, -34 * q[n][0][2] / .45 * (1 if q[n][0][2] > 0 else .6) - 60 * max(q[n][0][1] - .17, 0)) for n in 'LR']

    f.clip('move', Q['stride'] / 2.6, loop=True, fn=move, events=[(.01, 'step'), (Q['stride'] / 5.2, 'step')], follow=SW)
    X1 = mk(hip=[0, -.02, 0], br=[-5, 0, 0], hd=[7, 0, 0], LH=[.02 if I else -.02, sh - .42, D_ + .24], RH=[-.02 if I else .02, sh - .52, D_ + .34], lw=[-90, 90, 0], rw=[-90, -90, 0], le=[-1, .05, -.2], re=[1, .05, -.2], brow=10, lid=8)                                                                    # arms crossed

    def guard(p, t, u): k = key(t, (0, 0), (.09, 1, 'out'), (.30, 0, 'back'), (2.0, 0)); a = np.sin(TAU * u); on(p, mk(X1, hip=[.012 * a, -.02 - .16 * k, 0], br=[-5 + 8 * k + 1.5 * a, 0, 0], hd=[7 + 6 * k, 8 * a, 0], look=14 * a)); p.squash('body', 1 - .05 * k)                                                       # noqa: E306,E704

    f.clip('guard', 2.0, loop=True, fn=guard, events=[(.09, 'step')], follow=SW)

    def hurt(p, t, u): k = hit(u); on(p, mk(hip=[0, -.02 * k, -.07 * k], br=[-13 * k, 10 * k, 4 * k], hd=[-14 * k, -14 * k, 14 * k], nr=[-10 * k, 0, 0], jaw=18 * k, lid=26 * k, brow=-10 * k, LH=lerp(P0['LH'], [-hx - .16, hyy + .26, .30], k), RH=lerp(P0['RH'], [hx + .16, hyy + .26, .30], k)))                              # noqa: E306,E704
    f.clip('hurt', .28, fn=hurt)

    def stun(p, t, u):                                                                                                         # the head spins on its handle like a loose screw
        a = TAU * u; on(p, mk(hip=[.05 * np.sin(a), -.16 + .02 * np.sin(2 * a), 0], hr=[5, 0, 3 * np.sin(a)], br=[14 + 4 * np.sin(2 * a), 8 * np.sin(a), 6 * np.sin(a + .5)], nr=[8 * np.cos(a), 0, 12 * np.sin(a)], nk=.10 + .03 * np.sin(2 * a), hd=[6, 0, 8 * np.sin(a + 1)], LF=[-lx - .14, .17, .06], RF=[lx + .14, .17, -.05], lf=[0, 16, 0], rf=[0, -16, 0], LH=[-hx + .05 + .05 * np.sin(a), hyy - .16, .26], RH=[hx - .05 + .05 * np.sin(a), hyy - .16, .26], lw=[8, 0, 0], rw=[8, 0, 0], jaw=16 + 5 * np.sin(3 * a), brow=-12, lid=14)); p.turn('head', rot((6, 360 * u, 8 * np.sin(a + 1))))
    f.clip('stun', 1.8, loop=True, fn=stun, follow=SW)
    OB1 = mk(hip=[0, -.05, -.08], hr=[0, 12, 0], br=[-8, 26, 0], hd=[-4, -34, 0], RH=[hx - .05, sh + .30, -.15], rw=[-170, 0, 0], ir=0., LH=[-sw + .02, lh + .16, .12], lw=[0, 0, 60], le=[-1, 0, -.4], brow=12, jaw=6); OB2 = mk(OB1, hip=[0, -.12, .14], hr=[4, -14, 0], br=[8, -28, 0], hd=[-4, 38, 0], RH=[.12, sh - .10, .98 if I else 1.02], rw=[-90, 0, 0], jaw=30, brow=16, lid=-6, LF=[-lx - .10, .17, .22], RF=[lx + .10, .17, -.26], rf=[20, 9, 0])
    g_ta = track([(0, B0, None), (.28, OB1, 'ease'), (.40, OB2, 'back'), (1.02, OB2, None), (1.35, B0, 'ease')])                    # objection

    def taunt(p, t, u): on(p, g_ta(t)); k = ramp(t, .40, .46) * (1 - ramp(t, .90, 1.0)); p.rot('jaw', 10 * k * np.sin(t * 34)); p.rot('head', 0, 0, 5 * k * np.sin(t * 17))                                                                                                                                   # noqa: E306,E704
    f.clip('taunt', 1.35, fn=taunt, events=[(.40, 'pose')], follow=SW)

    # falls in like a stamp, then the head comes up out of the collar
    AIR = mk(hip=[0, .02, 0], LF=[-lx + .02, .17, 0], RF=[lx - .02, .17, 0], lf=[0, 0, 0], rf=[0, 0, 0], LH=[-hx - .22, sh + .20, 0], RH=[hx + .22, sh + .20, 0], lw=[0, 0, -120], rw=[0, 0, 120], le=[-1, .2, 0], re=[1, .2, 0], nk=-.40, brow=10); LND = mk(hip=[0, -.30, 0], hr=[6, 0, 0], br=[20, 0, 0], LF=[-lx - .16, .17, .04], RF=[lx + .16, .17, .04], LH=[-hx - .12, hyy - .14, .20], RH=[hx + .12, hyy - .14, .20], nk=-.40, brow=10)
    g_sp = track([(0, AIR, None), (.26, AIR, None), (.32, LND, 'out'), (.52, LND, None), (.72, mk(hip=[0, .02, 0], br=[-6, 0, 0], nk=.16, hd=[-8, 0, 0], jaw=12, lid=-8), 'back'), (.90, mk(RH=T1, rw=[-150, 0, -30], re=[1, -.4, -.1], hd=[4, 0, 0]), 'ease'), (1.18, B0, 'ease')])

    def spawn(p, t, u): on(p, g_sp(t)); p.move('root', y=key(t, (0, 3.2), (.28, 0, 'in'))); p.squash('body', key(t, (.27, 1), (.34, .86, 'out'), (.52, .92), (.66, 1.05), (.8, 1)))                                                                                                                              # noqa: E306,E704
    f.clip('spawn', 1.2, fn=spawn, events=[(.28, 'land'), (.66, 'tick')], follow=SW)

    # gavel: his own head
    nx, ny, nz = Q['nod']; GU = mk(hip=[0, .02, -.10], hr=[-6, 0, 0], br=[-22, 0, 0], nr=[-8, 0, 0], nk=Q['ext'], hd=[24, 0, 0] if not I else [16, 90, 0], LH=[-hx - .26, sh + .22, -.10], RH=[hx + .26, sh + .22, -.10], lw=[0, 0, -130], rw=[0, 0, 130], le=[-1, .1, -.2], re=[1, .1, -.2], jaw=22, brow=18, lid=-8, LF=[-lx - .12, .17, .10], RF=[lx + .12, .17, -.16], rf=[8, 12, 0])
    GD = mk(hip=[0, Q['drop'], .10], hr=[22, 0, 0], br=[Q['bend'] - 22, 0, 0], nk=Q['ext'], hd=[nx, ny, nz], LH=[-hx - .10, .62, -.50], RH=[hx + .10, .62, -.50], lw=[70, 0, 0], rw=[70, 0, 0], le=[-1, .6, 0], re=[1, .6, 0], jaw=4, lid=50, brow=16, LF=[-lx - .12, .17, .16], RF=[lx + .12, .17, -.30], rf=[24, 12, 0])
    WO = mk(hip=[0, -.06, 0], br=[8, 0, 6], nr=[0, 0, 14], nk=.12, hd=[6, 0, 10], jaw=10, lid=20, brow=-10)
    g_tg = track([(0, B0, None), (.18, mk(hip=[0, -.16, 0], br=[16, 0, 0], hd=[6, 0, 0], nk=-.10, LH=[-hx, hyy + .1, .3], RH=[hx, hyy + .1, .3], brow=10), 'ease'), (.48, GU, 'back'), (.85, GU, None)]); g_dg = track([(0, GU, None), (.12, GD, 'in'), (.19, mk(GD, br=[Q['bend'] - 32, 0, 0]), 'out'), (.27, GD, 'in'), (.50, GD, None), (.78, WO, 'back'), (1.10, B0, 'ease')])

    def tell_gavel(p, t, u): on(p, g_tg(t)); p.rot('neck', 0, 0, 2.2 * tremble(t, .46, .54, .85, 9))                                     # noqa: E306,E704
    def do_gavel(p, t, u): on(p, g_dg(t)); p.rot('head', 0, 0, 12 * np.sin(t * 24) * bump(t, .60, 1.05))                              # noqa: E306
    f.clip('tell_gavel', .85, fn=tell_gavel, follow=SW); f.clip('do_gavel', 1.10, fn=do_gavel, events=[(.12, 'strike')], follow=SW)

    # stamp: the game carries him; he makes himself as straight as a stamp
    SQ = mk(hip=[0, -.36 if I else -.26, -.04], hr=[8, 0, 0], br=[22, 0, 0], hd=[-22, 0, 0], nk=-.12, LH=[-hx - .10, hyy + .02, -.40], RH=[hx + .10, hyy + .02, -.40], lw=[50, 0, 0], rw=[50, 0, 0], LF=[-lx - .14, .17, .06], RF=[lx + .14, .17, .06], brow=16, lid=4); ST = mk(AIR, hip=[0, .06, 0], nk=.20, br=[-6, 0, 0], jaw=26); TU = mk(AIR, hip=[0, .10, 0], nk=.10, LF=[-lx, .46, .10], RF=[lx, .46, .10], jaw=20, br=[8, 0, 0], brow=14)
    g_st = track([(0, B0, None), (.22, SQ, 'out'), (.38, mk(SQ, hip=[0, SQ['hip'][1] + .08, -.04]), 'ease'), (.50, SQ, 'ease'), (.65, SQ, None)]); g_ds = track([(0, SQ, None), (.08, ST, 'out'), (.30, TU, 'ease'), (.46, TU, None), (.60, mk(AIR, nk=0.), 'in'), (.68, mk(LND, nk=0.), 'in'), (.80, mk(LND, nk=0.), None)])

    def tell_stamp(p, t, u): on(p, g_st(t)); p.move('hips', y=.012 * tremble(t, .30, .36, .65, 11)); p.squash('body', key(t, (0, 1), (.22, .92), (.65, .92)))                                                                                                                                                 # noqa: E306,E704
    def do_stamp(p, t, u): on(p, g_ds(t)); p.squash('body', key(t, (0, .92), (.08, 1.08), (.3, 1), (.66, 1), (.72, .92)))                 # noqa: E306
    f.clip('tell_stamp', .65, fn=tell_stamp, follow=SW); f.clip('do_stamp', .80, fn=do_stamp, events=[(.02, 'step'), (.68, 'land')], follow=SW)

    # papers: he has the whole file in his mouth
    PU = mk(hip=[0, -.04, -.08], hr=[-4, 0, 0], br=[-14, 0, 0], hd=[-12, 0, 0], LH=[-.36, sh - .42, D_ - .04], RH=[.36, sh - .42, D_ - .04], lw=[-60, 80, 0], rw=[-60, -80, 0], le=[-1, .25, .25], re=[1, .25, .25], jaw=34, roll=1., brow=14, lid=-10); PF = mk(PU, hip=[0, -.10, .12], hr=[4, 0, 0], br=[20, 14, 0], hd=[6, 18, 0], roll=.25, LH=[-hx - .14, sh - .20, .52], RH=[hx + .14, sh - .20, .52], lw=[-90, 0, -40], rw=[-90, 0, 40], lid=10, RF=[lx + .1, .17, -.24], LF=[-lx - .08, .17, .14], rf=[18, 9, 0])
    g_tp = track([(0, B0, None), (.20, mk(hip=[0, -.10, .02], br=[12, 0, 0], hd=[12, 0, 0], LH=[-.20, sh - .30, D_ + .2], RH=[.20, sh - .30, D_ + .2], lw=[-90, 30, 0], rw=[-90, -30, 0], lid=10), 'ease'), (.46, PU, 'back'), (.75, PU, None)]); g_dp = track([(0, PU, None), (.10, mk(PF, hd=[6, -22, 0], br=[18, -14, 0]), 'in'), (.26, PF, 'ease'), (.42, mk(PF, roll=0., jaw=6), 'ease'), (.80, B0, 'ease')])

    def tell_papers(p, t, u): on(p, g_tp(t)); q = tremble(t, .44, .52, .75, 12); p.rot('jaw', 3 * q); p.rot('scroll', 5 * q)                # noqa: E306,E704
    def do_papers(p, t, u): on(p, g_dp(t))                                                                                       # noqa: E306
    f.clip('tell_papers', .75, fn=tell_papers, follow=SW); f.clip('do_papers', .80, fn=do_papers, events=[(.10, 'fire')], follow=SW)

    # link: low, both hands out to the partner at the height of the line of light; do_link steps to his left (he faces the partner), five seconds, ends in the working pose
    LK = mk(hip=[0, -.30 if I else -.18, -.06], hr=[14, 0, 0], br=[30, 0, 0], hd=[-36, 0, 0], LH=[-.20, .66, .74 if I else .86], RH=[.20, .66, .74 if I else .86], lw=[-90, 0, -24], rw=[-90, 0, 24], il=0., ir=0., le=[-1, .2, 0], re=[1, .2, 0], LF=[-lx - .20, .17, .02], RF=[lx + .20, .17, .02], jaw=20, brow=18, lid=-6)
    g_tl = track([(0, B0, None), (.40, mk(LH=[-hx - .30, sh + .16, .10], RH=[hx + .30, sh + .16, .10], lw=[-20, 0, -110], rw=[-20, 0, 110], il=0., ir=0., le=[-1, .2, -.2], re=[1, .2, -.2], br=[-10, 0, 0], hd=[-8, 0, 0], jaw=24, brow=14), 'back'), (.62, LK, 'in'), (.80, LK, None)])

    def tell_link(p, t, u): on(p, g_tl(t)); p.move('hips', y=.010 * tremble(t, .60, .64, .80, 12))                                         # noqa: E306,E704

    def do_link(p, t, u):
        q = {}; k = ramp(t, 0, .25) * (1 - ramp(t, 4.8, 5.0)); w = t / .46
        for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, ok = stride(w % 1., .52, .08, .5, ph); q[n] = LK[n + 'F'] + V3(-z, y, 0) * k
        b = np.sin(TAU * 2 * w); on(p, mk(LK, LF=q['L'], RF=q['R'], hip=LK['hip'] + V3(.02 * np.sin(TAU * w), .025 * b, 0) * k, hr=LK['hr'] + V3(0, 0, 4 * np.sin(TAU * w)) * k, LH=LK['LH'] + V3(0, .015 * b, .02 * np.sin(t * 40)) * k, RH=LK['RH'] + V3(0, .015 * b, -.02 * np.sin(t * 40)) * k, jaw=20 + 6 * np.sin(t * 21) * k))
    f.clip('tell_link', .80, fn=tell_link, follow=SW); f.clip('do_link', 5.0, fn=do_link, events=[(.02, 'fire')], follow=SW)

    # the case is closed: the columns fall apart, the jacket sits down, the head goes last
    def die(p, t, u):
        on(p, mk(hip=[0, 0, -.06 * ramp(t, 0, .2)], br=[-12 * bump(t, 0, .4), 0, 0], hd=[-10 * bump(t, 0, .4), 0, 0], LH=lerp(P0['LH'], [-hx - .30, sh, .10], bump(t, 0, .5)), RH=lerp(P0['RH'], [hx + .30, sh, .10], bump(t, 0, .5)), jaw=26, brow=-14, lid=40 * ramp(t, .9, 1.2))); fall = key(t, (.20, 0), (.52, 1, 'in'), (.60, .95, 'out'), (.68, 1, 'in')); p.move('hips', y=-(lh - .16) * fall); p.rot('hips', -8 * fall, 0, 5 * fall)
        for n, s in (('L', -1), ('R', 1)):
            a = key(t, (.12, 0), (.56, 86, 'in'), (.64, 80, 'out'), (.72, 86, 'in')); put(p, 'leg' + n, (s * (lx + .10 + .30 * a / 86), max(lh * (1 - a / 86) - .02, lr * 1.06), .10 * s), rot((0, 0, s * a))); p.turn('shin' + n, rot((0, 0, s * 8 * a / 86))); p.move('shin' + n, y=-.07 * a / 86); p.turn('foot' + n, rot((0, 0, 0))); p.move('foot' + n, y=-.10 * a / 86, x=s * .0)
            A, T = p.world(); i = p.sk.i('arm' + n); k = ramp(t, .35, .70); p.ik('arm' + n, 'fore' + n, 'hand' + n, lerp(T[p.sk.i('hand' + n)], V3(s * (hx + .22), .30, .34), k), (s, .5, -.4), flat=False); p.face('hand' + n, rot((-90 * k, 0, 0)))
        h = key(t, (.20, 0), (.52, .55, 'in'), (.78, 1, 'out'), (1.10, .0, 'in'), (1.17, .06, 'out'), (1.24, 0, 'in')); z = key(t, (.5, 0), (1.10, .86), (1.24, .95)); y = lh + (sh - lh) if t < .2 else None; del y
        if t > .5: q = ramp(t, .5, 1.1); r0 = .345 if I else .33; A, T = p.world(); put(p, 'neck', lerp(T[p.sk.i('neck')], V3(.12, r0 + .06, .30 + z * .75), q) + V3(0, .55 * h * ramp(t, .5, .62), 0)); p.face('neck', rot((-88 * q, 14 * q, 0)))

    f.clip('die', 1.35, fn=die, events=[(.12, 'step'), (.54, 'land'), (1.10, 'land')], follow=SW)
    f.hit('head', 'box', (1.24, .66, .62) if I else (1.02, .78, .74), (0, .33 if I else .36, .02)); f.hit('body', 'box', (tw * 2 + .10, sh - lh + .06, D_ * 2 + .12), (0, (sh - lh) / 2 - .06, .03)); f.hit('hips', 'box', (bw * 2.4, .30, D_ * 2.3), (0, -.10, 0)); f.hit('foreL', 'capsule', (.19 * r, .86), (0, -.32, .05)); f.hit('foreR', 'capsule', (.19 * r, .86), (0, -.32, .05)); f.hit('shinL', 'capsule', (lr * 1.25, lh * .98), (0, -.02, 0)); f.hit('shinR', 'capsule', (lr * 1.25, lh * .98), (0, -.02, 0)); f.hit('armL', 'sphere', .23 * r, (0, -.04, 0))
    f.point('mouth', 'head', (0, hy - .19, .46), model=True); f.point('hand', 'handR', tuple((HL + (0, -.2, .06)) * V3(-1, 1, 1)), model=True); f.point('head', 'head', (0, hy, .3), model=True)
    return f
