"""SILVER SERVICE: a penguin waiter who despises you. Bowling-pin body, nose in the air, waxed mustache; the silver dome never tilts, whatever happens under it. Proud of: his posture. Hit: the mustache unrolls."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f2b import *                                                                                                                # noqa: F401,F403

f = Foe('silverservice', 'SILVER SERVICE', 'Would sir care for a bomb?', floor=2, size=1.5, radius=.48, height=1.55, tex=1024, pen=.0064, accent='#ff5a2a', stats=dict(hp=360, speed=2.1), stride=.70, aim='head', aimLimit=(55, 25), outline=1., pitch=6)
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .26, 0)); f.bone('body', 'hips', (0, .56, 0)); f.bone('neck', 'body', (0, .92, 0)); f.bone('neck1', 'neck', (0, 1.06, .005)); f.bone('head', 'neck1', (0, 1.20, .01)); f.bone('jaw', 'head', (0, 1.245, .10)); f.bone('hair', 'head', (0, 1.43, -.01)); f.bone('mustL', 'head', (-.03, 1.313, .20)); f.bone('mustR', 'head', (.03, 1.313, .20))
for s, S_ in ((-1, 'L'), (1, 'R')): f.bone('arm' + S_, 'body', (s * .20, .87, -.01)); f.bone('fore' + S_, 'arm' + S_, (s * .36, .68, .0)); f.bone('hand' + S_, 'fore' + S_, (s * .43, .47, .04)); f.bone('foot' + S_, 'root', (s * .14, .06, .02)); f.bone('tail' + S_, 'hips', (s * .09, .44, -.30))
f.bone('apron', 'hips', (0, .50, .33)); f.bone('apron1', 'apron', (0, .32, .37)); f.bone('knot', 'body', (0, .60, -.30)); f.bone('napkin', 'foreL', (-.40, .58, .02)); f.bone('napkin1', 'napkin', (-.42, .44, .03))
f.bone('tray', 'root', (.60, .98, .22)); f.bone('lid', 'tray', (.60, 1.0, .22)); f.bone('bomb', 'tray', (.60, 1.0, .22)); f.bone('fuse', 'bomb', (.60, 1.24, .22))

# ---- body: a pear with a long neck
S = Sculpt(res=.011, zone='coat', bone='body')
S.add(ell((0, .40, .01), (.345, .315, .325))).add(ell((0, .66, -.01), (.245, .30, .225)), .14).add(cone((0, .86, -.01), (0, 1.22, .0), .165, .092), .12)
S.add(ell((0, .26, -.30), (.13, .06, .17), (-22, 0, 0)), .10)


def spine(V):
    y = V[:, 1]; a, b, c, d = ss(.36, .62, y), ss(.84, .98, y), ss(1.00, 1.12, y), ss(1.14, 1.24, y); return dict(hips=1 - a, body=a * (1 - b), neck=b * (1 - c), neck1=c * (1 - d), head=d)


f.sculpt('body', S, tris=1080, weights=spine, wobble=.06, maxedge=.19)
# ---- head: beak in the air
S = Sculpt(res=.0078, zone='coat', bone='head')
S.add(ell((0, 1.33, -.005), (.158, .150, .155))).add(ell((0, 1.285, .075), (.115, .085, .08)), .05, 'cream')
S.add(tube([(0, 1.30, .09), (0, 1.335, .24), (0, 1.345, .37), (0, 1.300, .435), (0, 1.262, .432)], [.080, .064, .048, .028, .012], 16), .018, 'beak').add(tube([(0, 1.232, .08), (0, 1.262, .22), (0, 1.278, .34)], [.052, .042, .018], 10), .006, 'under', 'jaw')
S.cut(box((0, 1.275, .24), (.075, .007, .15), .002, (-8, 0, 0)), .008, 'maw', 'head').pair(ell((-.022, 1.392, .235), (.008, .006, .016), (0, 0, 20)), .004, 'maw', op=1)
S.pair(ell((-.082, 1.478, .070), (.074, .018, .040), (10, 10, 4)), .02)
f.sculpt('head', S, tris=860, weights=Soft(.03), dens=1.3)
f.eye('eyeL', (-.080, 1.392, .112), .084, 'head', deg=(-2, -8, 0), iris='#2fd0bf', pupil=.40, irisr=.58, lid='#7d74d8', lidopen=30, lidtilt=8, both=True, glow=.35, dens=1.5, n=12)
f.add('mustL', pipe([(-.012, 1.330, .228), (-.09, 1.300, .240), (-.17, 1.306, .205), (-.222, 1.358, .172), (-.200, 1.396, .172), (-.176, 1.373, .178)], [.022, .030, .021, .014, .010, .007], 5, 9), 'hair', 'mustL', line=.7, contact=.5); f.mirror('mustL')
f.add('hair', merge(*[pipe([(x, 1.465, z), (x * 1.3, 1.515, z - .05), (x * 1.7, 1.525, z - .13), (x * 2.2, 1.50 + .03 * k, z - .20), (x * 2.4, 1.535 + .03 * k, z - .235)], [.030, .032, .026, .016, .007], 5, 6, flat=.7) for k, (x, z) in enumerate(((-.045, .03), (0, .05), (.045, .03)))]), 'hair', 'hair', wobble=.4, line=.8)

# ---- arms: narrow sleeves, white gloves
f.add('armL', pipe([(-.165, .885, -.01), (-.26, .82, -.01), (-.36, .68, .0), (-.41, .54, .03), (-.428, .48, .04)], [.070, .082, .080, .068, .062], 7, 8, flat=[.85, .8, .75, .8, .9], up=(1, .4, 0)), 'coat', Chain(['armL', 'foreL', 'handL'], (-.46, .34, .06), .8)); f.mirror('armL')
f.add('cuffL', turned([(0, -.022), (.066, -.022), (.078, -.012), (.078, .016), (.068, .026), (0, .026)], 9).at((-.432, .468, .043), R=look((-.07, -.21, .04))), 'shirt', 'handL', line=.9); f.mirror('cuffL')
S = Sculpt(res=.0085, zone='glove', bone='handL'); S.add(ell((-.445, .395, .05), (.040, .062, .060)))
for a, b, r in (((-.448, .36, .005), (-.445, .268, -.012), .0215), ((-.452, .35, .04), (-.452, .245, .038), .023), ((-.450, .36, .080), (-.446, .262, .096), .0215), ((-.435, .41, .10), (-.405, .345, .145), .021)): S.add(cone(a, b, r, r * .92), .016)
f.sculpt('gloveL', S, tris=230, weights='handL', dens=1.1); f.mirror('gloveL')

# ---- legs, feet
S = Sculpt(res=.0095, zone='foot', bone='footL'); S.add(cone((-.13, .20, -.01), (-.14, .07, .0), .055, .045))
for a in (-34, -4, 26): d = V3(np.sin(np.radians(a)), 0, np.cos(np.radians(a))); S.add(cone(V3(-.14, .046, .0) + d * .03, V3(-.14, .030, .0) + d * .215, .040, .034), .055)
S.keep(plane((0, -1, 0), 0), .008); f.sculpt('footL', S, tris=210, weights=lambda V: dict(hips=ss(.12, .24, V[:, 1]), footL=1 - ss(.12, .24, V[:, 1]))); f.mirror('footL')

# ---- dress: bow tie, sash with a bow behind, apron, coat tails, napkin
S = Sculpt(res=.0075, zone='red', bone='neck'); S.add(ell((0, .955, .150), (.028, .030, .026))).pair(cone((-.03, .955, .150), (-.115, .960, .135), .016, .052), .012)
f.sculpt('tie', S, tris=190, weights='neck', dens=1.1)
SASH = [(np.sin(a) * .292, .565 + .012 * np.cos(a), np.cos(a) * .278 - .004) for a in np.arange(24) / 24 * TAU]
f.add('sash', pipe(SASH, .046, 5, 18, flat=.46, up=(0, 1, 0), closed=True), 'sash', lambda V: dict(hips=.35 + 0 * V[:, 0], body=.65 + 0 * V[:, 0]), contact=0)
f.add('bowL', merge(pipe([(-.01, .575, -.285), (-.10, .655, -.315), (-.20, .640, -.325), (-.17, .565, -.320), (-.02, .570, -.295)], [.022, .036, .044, .036, .022], 5, 7, flat=.4, up=(0, 0, 1)), pipe([(-.01, .57, -.295), (-.075, .47, -.33), (-.10, .35, -.375)], [.024, .034, .046], 5, 3, flat=.32, up=(0, 0, 1), cap='flat')), 'red', 'knot', wobble=.5, line=.8); f.mirror('bowL')


def apron(u, v): a = (u - .5) * 2 * (1.12 - .10 * v); y = .565 - .44 * v; r = np.interp(y, [.10, .20, .30, .40, .50, .60], [.350, .356, .362, .366, .350, .300]) + .018 + .030 * v + .012 * np.sin(u * 19) * v; return np.stack([np.sin(a) * r, y + .0 * u, np.cos(a) * r * .97 + .01], -1)


f.add('apron', sheet(apron, 10, 4, .016, zones=('apron', 'apron')), 'apron', Chain(['hips', 'apron', 'apron1'], (0, .10, .40), .9), wobble=lambda V: ss(.5, .15, V[:, 1]), contact=.0)


def tails(u, v): w = lerp(.115, .035, 1)[()] * 0 + .115 * (1 - .72 * v ** 1.6); x = -.10 + (u - .5) * 2 * w - .03 * v; return np.stack([x, .52 - .40 * v, -.285 - .15 * v + .02 * np.cos((u - .5) * 3)], -1)


f.add('tailL', sheet(tails, 3, 4, .020, zones=('coat', 'lining')), 'coat', Chain(['hips', 'tailL'], (-.13, .12, -.44), .6), wobble=.5, contact=.4); f.mirror('tailL')
f.add('napkin', sheet(lambda u, v: np.stack([-.385 - .075 * np.cos(u * np.pi) - .02 * np.sin(v * 3), .625 - .085 * np.abs(np.cos(u * np.pi)) ** 1.5 * (v * 0 + 1) - .20 * np.abs(np.cos(u * np.pi)) ** 1.2, .02 + (v - .5) * .20 + .012 * np.sin(u * 14)], -1), 8, 2, .014, zones=('cloth', 'cloth')), 'cloth', 'napkin', wobble=.6, contact=0)

# ---- the silver
T0 = V3(.60, .98, .22)
f.add('tray', turned([(0, -.014), (.30, -.014), (.345, -.004), (.400, .016), (.398, .030), (.350, .014), (.31, .006), (0, .006)], 18).at(T0), 'silver', 'tray')
f.add('lid', turned([(0, .280), (.215, .215), (.312, .080), (.322, .012), (.352, .008), (.352, .026), (.337, .036), (.324, .125), (.258, .226), (.140, .294), (.030, .314), (.022, .336), (.050, .366), (.036, .404), (0, .414)], 18, zones=['inside'] * 3 + ['silver'] * 11).at(T0), 'silver', 'lid', dens=1.1)
S = Sculpt(res=.0085, zone='pudding', bone='bomb'); S.add(ell(T0 + (0, .100, 0), (.170, .115, .170))).add(ell(T0 + (0, .168, 0), (.155, .052, .155)), .008, 'icing')
for a, l in ((.2, .10), (1.1, .06), (1.9, .11), (2.9, .07), (3.8, .10), (4.6, .05), (5.4, .09)): d = V3(np.cos(a), 0, np.sin(a)); S.add(cone(T0 + d * .135 + (0, .168, 0), T0 + d * .168 + (0, .168 - l, 0), .026, .019), .018, 'icing')
f.sculpt('pudding', S, tris=330, weights='bomb')
f.add('fuse', pipe([T0 + (0, .205, 0), T0 + (.02, .240, .01), T0 + (.075, .245, .02)], .011, 5, 4), 'rope', 'fuse', line=.7); f.add('spark', merge(*[horn(T0 + (.080, .245, .021), T0 + V3(.080, .245, .021) + rot((0, 0, a)) @ V3(0, .040, 0), .013, (0, 0, 0), 3, 3) for a in (0, 72, 144, 216, 288)]), 'fire', 'fuse', glow=1., line=.4, contact=0)

# ---- colors
f.coat('coat', '#37327a', shade='#17123c', hi='#7f8fe0', rim='#1f8f96', dots=.8, light=.55, shine=.05, scuff=0, grime=.1); f.coat('cream', '#ffb52a', shade='#c2541a', scuff=0, grime=0); f.coat('beak', '#ff8a1f', shade='#b8351c', hi='#ffe09a', shine=.35, scuff=0, grime=0); f.coat('under', '#ffc04a', shade='#c2541a', shine=.2, scuff=0, grime=0); f.coat('maw', '#4a0a1e', light=0, scuff=0, grime=0)
f.coat('sash', '#ff4a26', shade='#9c1230', scuff=0, grime=0, ao=.35, line=.6); f.coat('lidL', '#7d74d8', shade='#37327a', scuff=0, light=.5); f.coat('hair', '#1d1836', shade='#0c0918', hi='#7f8fe0', shine=.4, light=.8, scuff=0, grime=0)
f.coat('glove', '#fffaf0', shade='#a7a2cf', scuff=0, grime=.1); f.coat('shirt', '#fffaf0', shade='#a7a2cf', scuff=0, grime=0); f.coat('foot', '#ff8a1f', shade='#b8351c', scuff=.2, grime=.5); f.coat('red', '#ff4a26', shade='#9c1230', hi='#ffb08a', shine=.15, scuff=0, grime=0); f.coat('apron', '#fff6e2', shade='#9fb4c4', dots=.8, light=.2, scuff=0, grime=.35, crease=.4); f.coat('cloth', '#fffaf0', shade='#9fb4c4', scuff=0, grime=0, light=.2); f.coat('lining', '#ff4a26', shade='#9c1230', scuff=0)
f.coat('silver', '#a9bfcc', shade='#4a4f78', shine=.28, light=0, scuff=0, grime=0, dots=.25, solid=.1); f.coat('inside', '#ff7a3a', shade='#a3203a', light=.3, scuff=0, glow=.25); f.coat('pudding', '#d2352a', shade='#6a0f2c', glow=.35, shine=.35, scuff=0, grime=0); f.coat('icing', '#fff3df', shade='#d79ab0', shine=.5, scuff=0, grime=0); f.coat('rope', '#ffe0a0', scuff=0); f.coat('fire', '#ffd21f', shade='#ff5a1a', glow=1., scuff=0, grime=0, ao=0, crease=0, line=.3)


def bib(P): a = np.abs(np.arctan2(P[:, 0], P[:, 2])); y = P[:, 1]; w = np.interp(y, [.05, .20, .45, .70, .88, .98, 1.06], [.70, .95, 1.10, .92, .62, .42, .30]); return (a - w) * np.hypot(P[:, 0], P[:, 2])


@f.under
def pattern(t):
    b = t.at('body'); d = bib(t.P); x, y, z = t.P.T; t.fill(b * t.edge(d) * (y < 1.10), '#fff6e2'); t.fill(b * t.edge(np.abs(x) - .060) * (z > 0) * (y < .95) * (y > .5), '#ffffff')
    # the golden collar of his kind
    k = np.interp(y, [.98, 1.04, 1.14, 1.22], [.02, .06, .075, .03]); a = np.abs(np.arctan2(x, z)) * np.hypot(x, z); t.fill(b * t.edge(np.abs(a - .098) - k * .62) * (y > .99), '#ffb52a')
    h = (y - T0[1]) / .31; q = np.arctan2(x - T0[0], z - T0[2]); chrome(t, t.at('tray') * t.at('silver')); chrome(t, t.at('lid') * t.at('silver'), v=np.interp(h, [.0, .10, .42, .72, 1.0, 1.06, 1.35], [-.75, -.55, -.02, .30, .97, -.4, .9]) + .10 * np.sin(q * 2 + .8) * (h < .95), mid='#8fb3c4', wob=.03)
    ap = t.at('apron'); t.fill(ap * t.bands(y - .125, .60, .035), '#2fb7ab'); t.fill(ap * t.bands(y - .160, .60, .012), '#2fb7ab'); c = t.at('cloth'); t.fill(c * t.bands(z - .02, .20, .16), '#2fb7ab')


@f.over
def drawings(t):
    b = t.at('body'); d = bib(t.P); x, y, z = t.P.T; t.fill(b * t.line(d, .0062) * (y < 1.0), INK)
    for s in (-1, 1): t.stroke([(s * .085, .93, .16), (s * .075, .80, .22), (s * .068, .62, .25)], .0042, '#9f9ac8', on='body', depth=8)
    for yy in (.70, .80, .885): p = (0, yy, .27); t.decal(p, (0, .1, 1), .052, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 46))), cv.put(cv.mask(ellipse((0, 0), 34)), '#ff4a26'), cv.put(cv.mask(ellipse((-10, 12), 9)), '#ffd9c0')), on='body', depth=.15)
    spare(t, np.maximum(b * t.edge(d - .01), b * (y > 1.0)), lambda: t.fur('coat', .075, .050, ['#17123c', '#6a78cf'], .0042))
    # what the last guest left on the apron
    t.decal((.17, .37, .36), (.45, 0, .9), .22, splash, on='apron', depth=.2); t.decal((-.20, .27, .36), (-.5, 0, .9), .15, lambda cv: splash(cv, '#ff4a26', '#ffb08a', 5), on='apron', depth=.2); t.decal((-.02, .46, .36), (0, 0, 1), .10, lambda cv: splash(cv, '#7fae2e', '#d6ee7a', 9), on='apron', depth=.2)
    for a in (-.62, -.22, .30, .66): t.stroke([(np.sin(a) * .36, .46, np.cos(a) * .37), (np.sin(a * 1.04) * .40, .30, np.cos(a) * .40), (np.sin(a * 1.08) * .42, .16, np.cos(a) * .42)], .0045, '#7f93ab', on='apron', depth=9)
    t.stroke([(0, .960, .182), (0, .945, .180)], .004, on='tie')
    for s in (-1, 1): t.stroke([(s * .035, .958, .175), (s * .075, .966, .175)], .0045, on='tie', depth=6); t.stroke([(s * .035, .946, .175), (s * .070, .936, .175)], .0035, on='tie', depth=6); t.stroke([(s * .050, 1.355, .24), (s * .044, 1.362, .34)], .0035, '#ffe09a', on='beak', depth=5)
    # chrome: two hard window lights and dents
    def pane(cv):
        with cv.at((0, 0), 1, 8): [cv.put(cv.mask(path([(a, b, 1), (a + 34, b + 5, 1), (a + 34, b + 34, 1), (a, b + 30, 1)], True, )), '#ffffff') for a in (-37, 3) for b in (-34, 2)]
    t.decal(T0 + (-.17, .22, .20), (-.55, .55, .62), .15, pane, on='lid', depth=.12); t.decal(T0 + (.24, .15, -.14), (.75, .4, -.5), .10, pane, on='lid', depth=.12)
    for p, r in (((.24, .13, .19), .030), ((-.06, .10, .315), .020)): p = T0 + p; t.stroke([p + (-r, 0, 0), p + (0, -r * .5, 0), p + (r, .2 * r, 0)], .0045, '#262a4c', on='lid', depth=8); t.stroke([p + (-r * .8, -r * .45, 0), p + (0, -r, 0), p + (r * .8, -r * .3, 0)], .003, '#ffffff', on='lid', depth=8)
    # the pudding glows through its cracks
    rng = np.random.default_rng(2)
    for i in range(11):
        a = i * TAU / 11 + .2; q = T0 + V3(np.cos(a) * .165, .10 + .03 * rng.uniform(-1, 1), np.sin(a) * .165); w = [q + (rng.normal(0, .02), -.035 + .035 * k, rng.normal(0, .02)) for k in range(3)]; t.stroke(w, .0085, '#ff5a1a', on='pudding', depth=8); t.stroke(w, .0035, '#ffe25a', on='pudding', depth=12)


# ---- moves. The tray hangs on the root and goes where it is told; the right glove holds it from below, the left one is behind his back or on the lid
HOME = V3(.55, .90, .16); BACK = V3(-.20, .50, -.30); SW = [('hair', 3.2, .22), (['mustL', 'mustR'], 3.6, .22), (['tailL', 'tailR'], 2.0, .28), (['apron', 'apron1'], 2.4, .35, .4), ('knot', 2.6, .25)]
UPHAND = turnto((0, -1, 0), (-1, 0, 0), (.55, .15, .8), (0, 1, 0))                                                                # palm up under the tray


def serve(p, tray=HOME, tilt=(0, 0, 0), left=BACK, lm=None, lid=0., lidat=None, liddeg=(0, 0, 0), bomb=1., M=None, rm=None, grip=V3(-.05, -.105, -.03)):
    """Everything that has to do with hands: the tray at a place, the glove below it, the lid, the left hand."""
    M = rot(tilt) if M is None else M; put(p, 'tray', tray, M); p.ik('armR', 'foreR', 'handR', np.asarray(tray) + M @ grip, (.5, -1, -.3), flat=False); p.face('handR', M @ UPHAND if rm is None else rm)
    if lidat is not None: put(p, 'lid', lidat, rot(liddeg))
    elif lid: p.move('lid', y=lid)
    p.ik('armL', 'foreL', 'handL', left, (-1, -.3, -.6), flat=False)
    if lm is not None: p.face('handL', lm)
    p.face('napkin', x=0, y=0, z=6); p.size('bomb', max(bomb, .01)); return p


def breathe(p, u): p.squash('body', 1 + .018 * wave(u)); p.move('neck1', y=.012 * wave(u, 1, .1)); p.rot('head', -6 + 1.5 * wave(u, 1, .2)); return p                                # noqa: E302,E704


def idle(p, t, u): breathe(p, u); p.rot('neck', 0, 7 * wave(u, 1, .1), 3 * wave(u, 1, .3)); p.rot('head', 0, 9 * wave(u, 1, .05), 5 * wave(u, 1, .2)); k = max(bump(u, .55, .62), 0); p.rot('lidL', 50 * k); p.rot('lidR', 50 * k); p.rot('mustL', 0, 0, -10 * bump(u, .30, .37)); p.rot('mustR', 0, 0, 10 * bump(u, .30, .37)); serve(p, HOME + V3(0, .012 * wave(u, 1, .2), 0))      # noqa: E302,E704


f.clip('idle', 2.2, loop=True, fn=idle, follow=SW)


def walk(p, t, u):
    walkfeet(p, u, .70, .10, .56, 24); s = np.cos(TAU * (u - .28)); p.move('hips', x=-.040 * s, y=.022 * abs(np.sin(TAU * (u - .28)))); p.rot('hips', 0, -10 * wave(u), 9 * s); p.rot('body', -3, 6 * wave(u), -4 * s); p.rot('neck', 0, 0, -5 * s); p.rot('head', -8, 4 * wave(u), 0); p.rot('jaw', 0); serve(p, HOME + V3(-.02 * s, .012 * wave(u, 2), 0))


f.clip('move', .5, loop=True, fn=walk, events=[(.01, 'step'), (.26, 'step')], follow=SW)


def spawn(p, t, u):                                                                                                            # somebody left a dome on the floor. It rises, he is under it
    j = np.sin(t * 60) * bump(t, .05, .32); g = key(t, (0, .04), (.32, .05), (.58, 1.16, 'out'), (.72, .93), (.86, 1.)); p.size('hips', g ** .7, g, g ** .7); k = key(t, (.30, 0), (.60, 1, 'back'), (1.15, 1)); a = lerp((0, .035, .05), HOME, k) + V3(0, .55 * bump(t, .36, .86), 0)
    for s in 'LR': p.size('foot' + s, max(.06, min(1, g))); p.move('foot' + s, x=(1 - min(g, 1)) * (.12 if s == 'L' else -.12))
    p.rot('head', key(t, (0, 20), (.5, 26), (.8, -20, 'back'), (1.15, -6))); p.move('neck1', y=.07 * bump(t, .4, .75)); serve(p, a, (0, 0, 5 * j), left=BACK * min(g, 1) + V3(-.12, .5, .1) * bump(t, .4, .95)); p.move('lid', y=.02 * abs(j) + .06 * bump(t, .60, .78))


f.clip('spawn', 1.15, fn=spawn, events=[(.32, 'open'), (.70, 'land')], follow=SW)


def hurt(p, t, u): k = hit(u); p.rot('body', -12 * k, 8 * k); p.rot('neck', -14 * k); p.rot('head', -6 + 22 * k, 0, 16 * k); p.rot('jaw', 26 * k); p.rot('mustL', 0, 0, 40 * k); p.rot('mustR', 0, 0, -40 * k); p.rot('lidL', -20 * k); p.rot('lidR', -20 * k); p.squash('body', 1 - .08 * k); serve(p, HOME + V3(.05, .05, -.06) * k, left=BACK + V3(-.2, .25, .1) * k)      # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):
    p.rot('hips', 6 * wave(u), 0, 7 * wave(u, 1, .25)); p.rot('body', 6 * wave(u, 1, .9), 0, 6 * wave(u, 1, .15)); p.rot('neck', 12 + 14 * wave(u, 1, .1), 0, 18 * wave(u, 1, .35)); p.rot('neck1', 10, 0, 14 * wave(u, 1, .3)); p.rot('head', 8, 0, 14 * wave(u, 1, .2)); p.rot('jaw', 22)
    for s, h in (('L', 0), ('R', .5)): p.rot('eye' + s, 28 * wave(u, 2, h), 28 * wave(u, 2, h + .25)); p.rot('lid' + s, -14); p.rot('must' + s, 0, 0, 34 if s == 'L' else -34)
    serve(p, HOME + V3(.05 * wave(u, 1), .05 * wave(u, 2), .05 * wave(u, 1, .25)), (12 * wave(u), 0, 14 * wave(u, 1, .25)), left=V3(-.45, .55, .10) + V3(0, .05, .08) * wave(u)); p.rot('lid', 7 * wave(u, 2), 0, 7 * wave(u, 2, .25))


f.clip('stun', 1.6, loop=True, fn=stun, follow=SW)


def taunt(p, t, u):                                                                                                            # looks you up and down, twirls the mustache, turns the beak away
    k = key(t, (0, 0), (.25, 1, 'back'), (1.0, 1), (1.4, 0)); w = key(t, (.72, 0), (.90, 1, 'back'), (1.12, 1), (1.4, 0)); p.rot('body', -6 * k, 10 * k); p.rot('neck', -5 * k, -6 * k); p.rot('head', -6 + 16 * k * (1 - w) + 8 * wave(t, 1.6) * k * (1 - w) - 18 * w, 26 * w, 10 * k * (1 - w)); p.rot('lidL', 18 * k + 26 * w); p.rot('lidR', 18 * k + 26 * w); a = lerp(BACK, (-.30, 1.27, .27), k); tw = np.sin(t * 26) * k * (1 - w)
    p.rot('mustL', 0, 0, -16 * k - 18 * tw); p.rot('mustR', 0, 0, 10 * w); serve(p, HOME + V3(.03, .06, 0) * k, left=a + V3(0, .02 * tw, 0), lm=turnto((0, -1, 0), (1, 0, 0), (.75, .35, .35), (0, 0, -1)) if k > .5 else None); p.move('neck1', y=.03 * w)


f.clip('taunt', 1.4, fn=taunt, follow=SW)


def bow(p, t, u): k = key(t, (0, 0), (.12, -.10), (.45, 1, 'back'), (.80, 1), (1.2, 0)); p.rot('hips', 10 * k); p.move('hips', z=-.06 * k); p.rot('body', 34 * k); p.rot('neck', 24 * k); p.rot('head', -6 - 22 * k); p.rot('lidL', 40 * max(k, 0)); p.rot('lidR', 40 * max(k, 0)); serve(p, HOME + V3(.06, -.02, .16) * k, left=BACK + V3(.05, .10, -.06) * k); p.rot('tailL', -24 * k); p.rot('tailR', -24 * k)      # noqa: E302,E704


f.clip('bow', 1.2, fn=bow, follow=SW)
# guard: the dome comes to the front, handle to the player; only the disgusted eyes look over it
SHIELD = V3(0, .62, .46); FACE = rot((84, 0, 0)); HOLD = turnto((0, -1, 0), (-1, 0, 0), (-.5, .6, 0), (0, 0, 1))


def guardpose(p, k=1., t=0., push=0.):
    M = rot((84 * k, 0, 0)); p.rot('hips', 5 * k); p.move('hips', y=-.05 * k, z=-.05 * k); p.size('tray', 1 + .18 * k); p.squash('body', 1 - .10 * k); p.rot('neck', 4 * k); p.move('neck1', y=-.02 * k); p.rot('head', -6 + 6 * k, 0, 0); p.rot('lidL', 10 * k); p.rot('lidR', 10 * k); a = lerp(HOME, SHIELD, k) + V3(.12, .06, .16) * np.sin(np.pi * np.clip(k, 0, 1)) + V3(0, 0, push); serve(p, a, M=M, left=lerp(BACK, a + V3(-.18, -.02, -.08), k), grip=lerp((-.05, -.105, -.03), (.14, -.07, .0), k), rm=None if k < .4 else HOLD, lm=turnto((0, -1, 0), (1, 0, 0), (.5, .6, 0), (0, 0, 1)) if k > .6 else None); return p


f.clip('guard', 1.2, loop=True, fn=lambda p, t, u: guardpose(p, 1).rot('neck', 0, 7 * wave(u), 2 * wave(u, 1, .3)).squash('body', 1 + .02 * wave(u, 1, .2)), follow=SW)
# serve: the lid flies up, there is a bomb on the tray, he throws it
OUT = V3(.30, .92, .42); LIDUP = V3(-.52, 1.27, .10)


REACH = turnto((0, -1, 0), (1, 0, 0), (-.25, 1, .1), (1, .2, 0))


def tell_serve(p, t, u):
    k = key(t, (0, 0), (.14, -.10), (.46, 1, 'back'), (.80, 1)); s = tremble(t, .46, .56, .80); q = max(k, 0); tr = lerp(HOME, OUT, k); p.rot('hips', -4 * k, -8 * k); p.rot('body', -8 * k, -8 * k); p.move('neck1', y=.05 * k); p.rot('head', -6 - 10 * k, 14 * k, -8 * k); p.rot('jaw', 14 * k); p.rot('lidL', -8 * k); p.rot('lidR', -8 * k); l = lerp(tr + V3(0, .02, 0), LIDUP, q) + V3(.0, .20, 0) * np.sin(np.pi * np.clip(q, 0, 1))
    serve(p, tr + V3(0, .006 * s, 0), left=lerp(BACK, l + V3(.03, -.02, .0), min(1, q * 1.6)), lidat=l, liddeg=(-14 * q, 0, 16 * q + 2 * s), bomb=1 + .24 * q + .04 * s, lm=REACH if q > .3 else None); p.rot('fuse', 0, 0, 12 * s)


def do_serve(p, t, u):
    w = key(t, (0, 0), (.10, -.35, 'ease'), (.20, 1, 'in'), (.42, .85), (.80, 0)); c = key(t, (.45, 0), (.72, 1, 'in'), (.95, 1)); k = 1 - c; tr = lerp(HOME, OUT, k) + V3(-.05, .20, .34) * max(w, 0) + V3(0, -.10, -.12) * max(-w, 0); p.rot('hips', -4 * k + 8 * w, -8 * k); p.rot('body', -8 * k + 24 * w, -8 * k - 16 * w); p.move('neck1', y=.05 * k); p.rot('head', -6 - 10 * k - 6 * w, 14 * k, -8 * k); p.rot('jaw', 14 * k + 10 * max(w, 0)); l = lerp(LIDUP + V3(-.08, .05, -.10) * max(w, 0), tr + V3(0, .02, 0), c)
    serve(p, tr, (-26 * max(-w, 0) * 0 + 40 * w, 0, 0), left=lerp(l + V3(.03, -.02, 0), BACK, ramp(t, .50, .80)), lidat=l, liddeg=(-14 * k, 0, 16 * k), bomb=key(t, (0, 1.22), (.19, 1.22), (.20, .01)) if t < .70 else ramp(t, .74, .9), lm=REACH if t < .55 else None); p.squash('body', 1 - .05 * bump(t, .70, .86))


f.clip('tell_serve', .80, fn=tell_serve, events=dict(open=.30), follow=SW)
f.clip('do_serve', .95, fn=do_serve, events=[(.20, 'fire'), (.72, 'shut')], follow=SW)
# peck: the neck goes up and back like a cobra in evening dress, then a meter forward


def neckout(p, c, s): p.rot('neck', *(np.array([64., 0, 0]) * c)); p.move('neck1', y=.24 * c); p.move('head', y=.20 * c); p.rot('neck1', 8 * c); p.rot('head', -92 * c); return p                                                            # noqa: E302,E704


def tell_peck(p, t, u): k = key(t, (0, 0), (.12, -.08), (.42, 1, 'back'), (.65, 1)); s = tremble(t, .42, .5, .65); p.rot('hips', -8 * k); p.rot('body', -12 * k); p.rot('neck', -26 * k); p.move('neck1', y=.13 * k); p.rot('neck1', 24 * k); p.move('head', y=.09 * k); p.rot('head', -6 + 26 * k + 2 * s, 0, 2 * s); p.rot('jaw', 24 * k); p.rot('lidL', -8 * k); p.rot('lidR', -8 * k); serve(p, HOME + V3(.18, .22, -.06) * k, left=lerp(BACK, (-.72, 1.02, -.10), k))      # noqa: E302,E704


def do_peck(p, t, u):
    k = key(t, (0, 1), (.10, 0, 'in')); c = key(t, (.02, 0), (.10, 1, 'in'), (.24, .94), (.60, 0)); o = 1 - min(k + c, 1); p.rot('hips', -8 * k + 12 * c); p.rot('body', -12 * k + 24 * c); p.rot('neck', -26 * k); p.move('neck1', y=.13 * k); p.rot('neck1', 24 * k); p.move('head', y=.09 * k); p.rot('head', -6 * o + 20 * k); p.rot('jaw', 24 * k + 2 * c); neckout(p, c, 0); p.rot('lidL', -8 * k + 30 * c); p.rot('lidR', -8 * k + 30 * c); serve(p, HOME + V3(.18, .22, -.06) * k + V3(.16, .06, -.10) * c, left=lerp(BACK, (-.72, 1.02, -.10), k + .8 * c))


f.clip('tell_peck', .65, fn=tell_peck, follow=SW)
f.clip('do_peck', .65, fn=do_peck, events=dict(strike=.10), follow=SW)


def die(p, t, u):                                                                                                              # goes stiff as a board, falls on his back without bending, the dome lands on his belly
    a = key(t, (0, 0), (.14, 5, 'out'), (.30, -6, 'ease'), (.72, -88, 'in'), (.82, -82, 'out'), (.92, -88, 'in'), (1.3, -88)); k = -a / 88; p.rot('root', a); st = ramp(t, .05, .25); p.move('neck1', y=.05 * st); p.rot('head', -6 * (1 - st), 0, 0); p.rot('jaw', 24 * st); p.rot('lidL', key(t, (.05, 0), (.2, -30), (.9, -30), (1.15, 86))); p.rot('lidR', key(t, (.05, 0), (.2, -30), (.9, -30), (1.15, 86)))
    fly = key(t, (.08, 0), (.98, 1, 'lin')); q = lerp(HOME, (0, .43, -.42), fly) + V3(0, 1.0, 0) * np.sin(np.pi * fly) ** .9; q = q + V3(0, .05 * bump(t, .98, 1.10), 0); serve(p, q, (0, 0, 360 * fly + 10 * bump(t, .98, 1.14)), left=p.where('body', (-.34, .50, .0)), grip=V3(-.05, -.105, -.03)); p.ik('armR', 'foreR', 'handR', p.where('body', (.34, .50, .0)), (1, 0, 0), flat=False); p.D[p.sk.i('handR')] = None; p._w = None
    p.move('lid', y=.10 * bump(t, .98, 1.12)); p.rot('footL', 0, -14 * k); p.rot('footR', 0, 14 * k)
    for s in 'LR': i = p.sk.i('foot' + s); p.c[i, 3:6] += 0


f.clip('die', 1.3, fn=die, events=dict(fall=.30, land=.72, clang=.98), follow=SW[:3])

f.hit('hips', 'sphere', .40, (0, .16, .0)); f.hit('body', 'sphere', .30, (0, .16, 0)); f.hit('head', 'sphere', .27, (0, .13, .10), 'soft'); f.hit('tray', 'box', (.84, .44, .84), (0, .18, 0), 'armor', 'guard'); f.hit('bomb', 'sphere', .25, (0, .12, 0), 'weak', 'open'); f.hit('footL', 'sphere', .20, (0, .02, .08)); f.hit('footR', 'sphere', .20, (0, .02, .08)); f.hit('tray', 'sphere', .36, (0, .12, 0), 'armor')
f.point('mouth', 'jaw', (0, 1.27, .42), model=True); f.point('dome', 'lid', (.60, 1.20, .22), model=True); f.point('bomb', 'bomb', (.60, 1.12, .22), model=True)

if __name__ == '__main__': f.main()
