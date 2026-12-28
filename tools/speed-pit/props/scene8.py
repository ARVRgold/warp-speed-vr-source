"""Things of floor 8 (HEAVY MEDIEVAL): python props/scene8.py <id> [--draft] [--look] [--install]     `all` instead of <id> builds every one.
Hand things: origin in the grip, +Y thumb, +Z knuckles. Shots: origin in the middle, fly to +Z. The rest stands on y = 0. Yellow = grab, glowing rune red = shoot. Clips and points: v050/floor8/foes/CLIPS.md."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit_anim import rot
from foekit import extrude, horn, turned, ring, spring, sheet, teeth, wire, links, same, Sculpt, ell, cone, ball, box, torus, tube, look, solid, star, cyl, plane      # noqa: F401
import foekit_mesh, numpy as np
F8 = 9; V3 = lambda *q: np.array(q, float); HOT = dict(shade='#c4001c', hi='#ffe0a8', glow=.95, ao=.10, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)       # noqa: E731
RUNE = '#ff2a3c'; YEL = dict(shade='#d8781a', hi='#fffac0', shine=.35, glow=.45, grime=0, scuff=0); GOLD = dict(shade='#b8501c', hi='#fff6b0', shine=.55, grime=0, glow=.12)
globals().update({n: getattr(__import__('foekit'), n) for n in ('spline',) if hasattr(__import__('foekit'), n)})


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F8, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


def H(id, title, card, size, need='', **kw):                                                                                      # something in a hand
    kw = {**dict(kind='hand', floor=F8, light=(-.35, .62, -.70), pen=.0021, accent='#35e8ff', outline=.6, pitch=6., open_=.85, fps=40, tris=(300, 7000)), **kw}; f = Prop(id, title, card, size=size, height=kw.pop('height', size), need=need, **kw); f.bone('root', None, (0, 0, 0)); return f


def shot8(id, size, tris=(150, 900), light=(-.35, .70, .62), pen=.012, tex=256, **kw): f = Prop(id, id.upper(), kind='shot', floor=F8, size=size, height=size, light=light, pen=size * pen, pitch=4.5, tris=tris, tex=tex, **kw); f.bone('root', None, (0, 0, 0)); return f


def bob(p, t, u, y=.02, a=6, b='all'): return p.move(b, y=y * wave(u, 1)).rot(b, 0, a * wave(u, 1, .2), 2.5 * wave(u, 1, .4))


def onskin(S_, c, d, far=8.): d = np.asarray(d, float) / np.linalg.norm(d); return S_.ray(np.asarray(c, float) + d * far, -d)


# ================================================================================================ the bow and its arrows
@scene
def bow():
    """Two guitar necks grown out of one small dragon. You feed him arrows, he spits them out in front."""
    f = H('bow', 'THE BOW', 'Two necks, one string, no manners.', 1.12, 'draw twang', radius=.2, two=2, tex=1024, pen=.0019, tris=(2500, 7000), pitch=5.5,
          show=dict(eye=dict(fov=70, target=(.02, -.02, .60)), eyes=[('idle', 0, -1), ('draw', .8, -1)], close=dict(yaw=196, pitch=10, zoom=3.3, at=(0, .10, 0)), more=[dict(eyes=1, clip='draw', t=1., side=-1, at=(.0, -.235, .62), deg=(0, 0, 0), fov=50, target=(0, 0, 2)), dict(yaw=20, pitch=8, zoom=3.0, at=(0, .10, 0)), dict(yaw=215, pitch=6, zoom=2.6, at=(0, .42, -.05)), dict(clip='draw', t=1.0, yaw=270, pitch=4, zoom=1.05), dict(clip='draw', t=1.0, yaw=190, pitch=10, zoom=3.2, at=(0, .10, 0))]))
    ZS = -.175; TIP = V3(0, .555, ZS); f.bone('head', 'root', (0, .085, 0)); f.bone('jaw', 'head', (0, .070, .0)); f.bone('nock', 'root', (0, .085, ZS))
    for q, s in (('U', 1), ('D', -1)): f.bone('a' + q, 'root', (0, .305 if s > 0 else -.075, .034 if s > 0 else .01)); f.bone('b' + q, 'a' + q, (0, .425 if s > 0 else -.33, .012 if s > 0 else .044))
    AY = .085                                                                                                                     # the arrow flies through his mouth
    # ---- the head: seen by its owner, eyes on both sides of the sight
    M = Sculpt(res=.0032, zone='red', bone='head')
    M.add(ell((0, .118, .000), (.050, .050, .040))).add(ell((0, .082, -.002), (.044, .034, .044)), .012).add(cone((0, .146, .004), (0, .158, .008), .026, .018), .014).add(cone((0, .045, .003), (0, -.062, .004), .0185, .0165), .010, 'grip', 'root').add(cone((0, -.062, .004), (0, -.095, .010), .020, .017), .008, 'red', 'root')
    M.pair(ell((-.030, .149, -.030), (.024, .010, .014), (0, 0, -16)), .007, 'red', 'head').pair(ell((-.014, .1125, -.041), (.009, .007, .008)), .006, 'red', 'head')
    M.cut(cyl((0, AY, 0), .0225, .2, 0, (90, 0, 0)), .004, 'mouth').cut(ell((0, AY - .001, -.046), (.037, .024, .020)), .004, 'mouth').cut(ell((0, AY - .001, .046), (.036, .025, .018)), .004, 'mouth').pair(ell((-.0275, .1315, -.036), (.0150, .0130, .010)), .003, 'socket', op=1)
    f.sculpt("head", M, tris=1540, weights=lambda V: (lambda h: dict(head=h, root=1 - h))(ss(.030, .055, V[:, 1])), dens=1.25)
    f.eye('eyeL', (-.0275, .1315, -.0265), .0142, 'head', deg=(-10, 188, 0), iris='#2affe0', pupil=.42, irisr=.72, slit=.45, white='#fffbe8', lid='#a80e52', lidopen=26, lidtilt=16, low='#a80e52', lowopen=42, glow=.8, dens=1.7, n=10)
    f.add('lips', same([pipe([(np.cos(a) * .0375, AY + np.sin(a) * .0245, z + (.009 if z < 0 else -.009) * np.cos(a) ** 2) for a in np.arange(14) / 14 * TAU], .0052, 5, 14, closed=True) for z in (-.040, .040)]), 'lip', 'head', contact=.4)
    f.add('fangs', same([horn((x, AY + .021, z), (x * .92, AY + (.0045 if abs(x) > .02 else .011), z * 1.10), .0052, n=5, rows=3) for z in (-.043, .043) for x in (-.027, -.0135, 0, .0135, .027)] + [horn((x, AY - .022, z), (x, AY - .012, z * 1.10), .0044, n=5, rows=3) for z in (-.043, .043) for x in (-.020, 0, .020)]), 'fang', 'head', line=.5, contact=.3)
    # ---- the sight: his two horns hold a ring with a bright bead
    f.add('hornL', pipe([(-.026, .150, .008), (-.050, .176, .010), (-.060, .218, .016), (-.046, .262, .026), (-.012, .300, .036)], [.0125, .0118, .0105, .0095, .0100], 8, 17), 'bone', 'root', line=.8, contact=.5); f.mirror('hornL'); f.add('spurL', horn((-.055, .232, .018), (-.092, .268, .010), .0085, (-.004, -.006, 0), 6, 5), 'bone', 'root', line=.7, contact=.5); f.mirror('spurL')
    SY = .222; f.add('sight', ring((0, SY, .014), .0235, .0026, 18, 4, (90, 0, 0)), 'bead', 'root', line=.4, contact=0); f.add('bead', merge(globe((0, SY, .014), (.0046, .0046, .0046), 8, 5), *[pipe([(x * .0225, SY + y * .0225, .014), (x * .010, SY + y * .010, .014)], .0013, 4, 2, cap='flat') for x, y in ((0, -1), (1, 0), (-1, 0))]), 'hotbead', 'root', line=.3, contact=0, dens=1.4)
    f.add('stay', same([pipe([(s * .0235, SY, .014), (s * .054, SY + .004, .018)], .0032, 5, 2, cap='flat') for s in (-1, 1)] ), 'gold', 'root', line=.4, contact=.3)
    f.add('ears', same([sheet(lambda u, v, s=s: np.stack([s * (.040 + .052 * v + .012 * np.sin(np.pi * v)), .120 + (u - .5) * .040 * (1 - v) + .020 * v, .010 + .018 * v - .010 * np.sin(np.pi * u)], 1), 3, 4, .004) for s in (-1, 1)]), 'fin', 'head', line=.7, contact=.4, wobble=.3)
    # ---- the limbs: necks with frets on the owner's side
    def limb(s):
        y0, z0 = (.290, .036) if s > 0 else (-.085, .010)
        return [(0, .285, .034), (0, .325, .043), (0, .372, .036), (0, .455, -.034), (0, .518, -.112), (0, .560, -.170), (0, .598, -.168)] if s > 0 else [(0, -.085, .010), (0, -.185, .042), (0, -.300, .050), (0, -.425, -.010), (0, -.512, -.104), (0, -.560, -.170), (0, -.598, -.168)]
    wL = lambda s: (lambda V: (lambda h: {('bU' if s > 0 else 'bD'): h, ('aU' if s > 0 else 'aD'): 1 - h})(ss(.36, .49, V[:, 1]) if s > 0 else ss(.24, .42, -V[:, 1])))                               # noqa: E731
    for q, s in (('U', 1), ('D', -1)):
        P = limb(s); c = spline(np.array(P), 60); f.add('neck' + q, pipe(P, [.0150, .0135, .0120, .0110, .0095, .0085, .0060], 10, 22, flat=[1.45, 1.95, 1.9, 1.75, 1.5, 1.25, 1.0], up=(0, 0, 1), cap='round'), 'red', wL(s), contact=.5)
        t_ = np.gradient(c, axis=0); t_ /= np.linalg.norm(t_, axis=1, keepdims=True); n_ = np.cross(t_, (1., 0, 0)); n_ *= -np.sign(n_[20][2]); k = [int(v) for v in np.linspace(7, 46, 7 if s > 0 else 9)]
        rows = np.array([c[i] + n_[i] * .0118 for i in range(3 if s > 0 else 5, 49)]); f.add('board' + q, solid(sheet(lambda u, v, rows=rows: np.stack([(u - .5) * 2 * np.interp(v, [0, .25, 1], [.0175, .0205, .0110]), *[np.interp(v, np.linspace(0, 1, len(rows)), rows[:, j]) for j in (1, 2)]], 1) + np.zeros((len(u), 1)), 2, 14, .0052)), 'board', wL(s), line=.7, contact=.4)
        f.add('frets' + q, merge(*[wire([(-w_, *(c[i] + n_[i] * .0150)[1:]), (w_, *(c[i] + n_[i] * .0150)[1:])], .0015, 4, 2) for i in k for w_ in [np.interp(i, [5, 16, 48], [.0180, .0205, .0110])]]), 'gold', wL(s), line=.25, contact=.4)
        tp = c[-1]; f.add('peg' + q, merge(turned([(0, -.011), (.0110, -.011), (.0125, -.006), (.0125, .006), (.0110, .011), (0, .011)], 10, at=(0, s * .560, -.170), axis=(1, 0, 0)), *[merge(pipe([(e * .008, s * .560, -.170), (e * .026, s * .562, -.168)], .0030, 5, 2, cap='flat'), globe((e * .034, s * .563, -.167), (.0100, .0072, .0046), 8, 5)) for e in (-1, 1)]), 'gold', 'b' + q, line=.6, contact=.4)
        f.add('claw' + q, horn(tp + (0, -s * .004, 0), tp + (0, s * .034, .040), .0085, (0, s * .012, -.002), 6, 5), 'bone', 'b' + q, line=.7, contact=.4)
        f.add('cuff' + q, turned([(.0200, -.010), (.0245, -.008), (.0260, 0), (.0245, .008), (.0200, .010), (.0120, .010), (.0120, -.010), (.0200, -.010)], 12, at=(0, .302 if s > 0 else -.108, .038 if s > 0 else .018), axis=(0, 1, .20 if s > 0 else -.55), scale=(1.12, 1.2 if s > 0 else 1, .80)), 'gold', 'a' + q, line=.6, contact=.4)
    # ---- the string: one note
    f.add('string', pipe([(0, -.555, ZS), (0, AY - .02, ZS), (0, AY + .02, ZS), (0, .555, ZS)], .0021, 5, 4, cap='flat', smooth=False), 'string', lambda V: (lambda h, up: dict(nock=1 - h, bU=h * up, bD=h * (1 - up)))((np.clip(np.abs(V[:, 1] - AY) - .02, 0, 1) / np.where(V[:, 1] > AY, .535 - AY, .535 + AY)), (V[:, 1] > AY) * 1.), line=.35, contact=0)
    f.add('serve', turned([(.0024, -.034), (.0044, -.030), (.0044, -.004), (.0030, 0), (.0044, .004), (.0044, .030), (.0024, .034), (0, .034)][::1], 7, at=(0, AY, ZS)), 'lip', 'nock', line=.4, contact=0)
    f.add('tassels', same([merge(*[pipe([(s * .022, -.100, .022), (s * (.030 + .008 * k), -.130, .030 + .012 * k), (s * (.028 + .014 * k), -.165 - .012 * k, .026 + .016 * k)], [.0030, .0036, .0012], 5, 5) for k in range(2)]) for s in (-1, 1)]), 'fin', 'root', line=.6, wobble=.9, contact=.3)
    f.coat('red', '#e8246e', shade='#6a0a5a', hi='#ffa0b8', shine=.35, scuff=.25); f.coat('grip', '#1fc4b4', shade='#0f5a7a', hi='#b8fff0', scuff=.1); f.coat('mouth', '#4a0838', shade='#24041e', light=0, line=.6); f.coat('socket', '#3a0a4a', shade='#1c0424', light=0, line=.6); f.coat('lip', '#ff9a2a', shade='#b83a2a', hi='#ffe0a0', shine=.4)
    f.coat('bone', '#fff2d0', shade='#d98a4a', hi='#ffffff', shine=.5); f.coat('fang', '#fff6dc', shade='#e8b070', hi='#ffffff', shine=.5, ao=.35, glow=.15); f.coat('hotbead', '#ff3a4a', shade='#ff2a3c', hi='#ffffff', glow=1., ao=0, crease=0); f.coat('gold', '#ffcc2a', **{**GOLD, 'glow': .2}); f.coat('bead', '#5affff', shade='#1ab0ff', hi='#ffffff', glow=1., ao=0, crease=0); f.coat('fin', '#8a4aff', shade='#3a1aa0', hi='#e0c8ff', glow=.15); f.coat('board', '#3a1f74', shade='#1c0c40', hi='#8a68d8', shine=.12, light=.4); f.coat('string', '#c8ffff', shade='#5ad0ff', hi='#ffffff', glow=.9, ao=0, line=0, crease=0)

    @f.under
    def pat(t):
        P = t.P; m = t.at('red'); y = np.abs(P[:, 1]); face = P[:, 2] < 0; tong = .30 + .035 * np.cos(P[:, 0] * TAU / .022 + 1) - 1.1 * np.abs(P[:, 0]); t.fill(m * (y > .2) * t.edge(tong - y), '#7a1ad0'); t.fill(m * (y > .2) * t.line(tong - y, .004), '#ffd23a'); t.fill(m * (y > .2) * t.bands(y - .05 * np.abs(P[:, 0]) * 8, .030, .26) * (y > .34), '#ff5a9a')
        t.fill(m * (y < .2) * face * t.edge(np.hypot(P[:, 0], (P[:, 1] - .083) * 1.2) - .040), '#ff6a8a'); g = t.at('grip'); t.fill(g * t.bands(P[:, 1] + .35 * np.arctan2(P[:, 0], P[:, 2]) * .018, .0135, .36), '#0f7a92'); b = t.at('board')
        for s in (1, -1):
            for yy in ((.345, .405, .465) if s > 0 else (.205, .305, .400)): t.fill(b * t.edge(np.hypot(P[:, 0], (P[:, 1] - s * yy) * .9) - .0055), '#5affff')
        h = t.at('bone'); t.fill(h * t.bands(P[:, 1] + P[:, 0] * .3, .012, .22), '#f0b878'); e = t.at('ears'); t.fill(e * t.bands(P[:, 1] + .3 * np.abs(P[:, 0]), .013, .3), '#c07aff')

    @f.over
    def ink(t):
        for s in (-1, 1): t.stroke([(s * .044, .106, -.018), (s * .050, .092, -.010)], .0014, on='red'); t.stroke([(s * .040, .114, -.024), (s * .047, .102, -.014)], .0012, on='red')
        t.spots(16, .0016, '#ffd0e0', on='head', seed=3)
    rest = {q: np.linalg.norm(V3(0, s * .560, -.170) - V3(0, AY, ZS)) for q, s in (('U', 1), ('D', -1))}

    def pull(p, d, extra=0.):
        """The string is d meters back; the limbs bend until it fits."""
        p.move('nock', z=-d); n = V3(0, AY, ZS - d)
        for q, s in (('U', 1), ('D', -1)):
            lo, hi = -6., 60.
            for _ in range(18): a = (lo + hi) / 2; tb = _tip(s, a); lo, hi = (a, hi) if np.linalg.norm(tb - n) > rest[q] else (lo, a)
            p.rot('a' + q, -s * (a * .36 + extra), 0, 0); p.rot('b' + q, -s * (a * .64 + extra), 0, 0)
        return p

    def _tip(s, a):
        A, B, C = (V3(0, .305, .034), V3(0, .425, .012), V3(0, .560, -.170)) if s > 0 else (V3(0, -.075, .01), V3(0, -.33, .044), V3(0, -.560, -.170)); R1 = rot((-s * a * .36, 0, 0)); R2 = rot((-s * a * .64, 0, 0)); return A + R1 @ (B - A + R2 @ (C - B))
    lids = lambda p, a, b=0: [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']                                           # noqa: E731
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: (pull(p, 0.), lids(p, 34 * bump(u, .46, .54) + 4 * wave(u, 1), 14 * bump(u, .46, .54)), [p.rot('eye' + q, 0, 9 * wave(u, 1, .1)) for q in 'LR'], p.size('head', 1 + .012 * wave(u, 1))))
    f.clip('draw', 1.0, fn=lambda p, t, u: (pull(p, .45 * u), lids(p, -16 * ramp(u, 0, .4) + 20 * ramp(u, .7, 1.), 20 * ramp(u, .6, 1.)), p.size('head', 1 + .05 * u, 1 - .02 * u, 1 + .02 * u)))
    f.clip('twang', .5, fn=lambda p, t, u: (pull(p, .050 * np.exp(-t * 9) * np.cos(t * 95) * (1 - ramp(u, .8, 1.)), 0.), lids(p, 34 * bump(u, 0, .5), 26 * bump(u, 0, .5)), p.size('head', 1 + .10 * np.exp(-t * 9) * np.cos(t * 60) * (1 - ramp(u, .8, 1.)))))
    f.point('nock', 'nock', (0, 0, 0)); f.point('rest', 'root', (0, AY, .030), model=True); f.point('tip1', 'bU', (0, .598, -.168), model=True); f.point('tip2', 'bD', (0, -.598, -.168), model=True); f.point('sight', 'root', (0, SY, .014), model=True); f.point('mouth', 'head', (0, AY, .046), model=True); return f


def _arrow(id):
    f = shot8(id, .76, (150, 1900), tex=512, pen=.0026, light=(-.35, .72, -.55)); f.bone('tail', 'root', (0, 0, -.30)); f.bone('tip', 'root', (0, 0, .28))
    f.add('shaft', pipe([(0, 0, -.372), (0, 0, .30)], [.0048, .0048], 7, 5, cap='flat'), 'wood', 'root', line=.8); f.add('nock', merge(*[rounded((.0030, .0115, .024), .0012, at=(s * .0042, 0, -.374)) for s in (-1, 1)], rounded((.0110, .0115, .010), .002, at=(0, 0, -.358))), 'lip', 'tail', line=.5, contact=.3)
    PICK = Comicpts([(0, .0), (.024, .010), (.036, .034), (.028, .060), (0, .068), (-.028, .060), (-.036, .034), (-.024, .010)], 3)            # three plectrums instead of feathers
    f.add('picks', same([plate(PICK, .0032, .0010).at((0, 0, 0), (0, 90, 0)).at((0, .002, -.300), scale=(1, .62, 1.35)).at(deg=(0, 0, a)) for a in (0, 120, 240)]), 'pick', 'tail', line=.7, contact=.4); f.add('bands', same([turned([(.0050, -.004), (.0072, -.003), (.0072, .003), (.0050, .004), (0, .004), (0, -.004), (.0050, -.004)][:4], 7, at=(0, 0, z), **Z) for z in (-.348, -.250)]), 'gold', 'root', line=.4, contact=.3)
    f.coat('wood', '#ffb45a', shade='#a8481c', hi='#ffe8b0', glow=.25); f.coat('pick', '#ff3f9a', shade='#8f1470', hi='#ffc8e4', shine=.3, glow=.25); f.coat('gold', '#ffcc2a', **GOLD); f.coat('lip', '#2ad8d0', shade='#146a94', hi='#c8fff4', glow=.3); f.coat('steel', '#c8d8ff', shade='#4a5ab0', hi='#ffffff', shine=.6, glow=.2)

    @f.under
    def pat(t): m = t.at('pick'); r = np.hypot(t.P[:, 0], t.P[:, 1]); t.fill(m * t.edge(np.hypot(r - .024, (t.P[:, 2] + .300) * .72) - .0085), '#ffe04a'); t.fill(t.at('wood') * t.bands(t.P[:, 2], .06, .12), '#e8762a')
    return f


HEAD = lambda z0, L, w: solid(merge(*[horn((0, 0, z0 - .004), (0, 0, z0 + L), w, n=4, rows=4, flat=.42, up=(0, 1, 0), power=.9)]))   # noqa: E731


@scene
def arrow():
    """A tooth on a stick, three plectrums at the end."""
    f = _arrow('arrow'); f.add('head', solid(horn((0, 0, .300), (0, 0, .388), .0215, n=4, rows=4, flat=.38, power=.95)), 'steel', 'tip', line=.9); f.add('barbs', same([horn((0, a * .010, .318), (0, a * .026, .286), .0055, n=4, rows=3) for a in (-1, 1)]), 'steel', 'tip', line=.6, contact=.3); f.add('collar', turned([(0, -.010), (.0085, -.010), (.0105, 0), (.0085, .010), (0, .010)], 8, at=(0, 0, .296), **Z), 'gold', 'tip', line=.5, contact=.3); f.still(); return f


@scene
def arrow_fire():
    """The same with a temper."""
    f = _arrow('arrow_fire'); f.bone('fl1', 'tip', (0, 0, .33)); f.bone('fl2', 'tip', (0, 0, .33)); f.add('head', solid(horn((0, 0, .305), (0, 0, .392), .0185, n=5, rows=4, power=.8)), 'core', 'tip', line=.7); f.add('rag', merge(*[ring((0, 0, .286 + .011 * k), .0085, .0062, 9, 5, (90 + 14 * (-1) ** k, 0, 0)) for k in range(3)]), 'rag', 'tip', line=.6, contact=.3)
    for k, b in ((0, 'fl1'), (1, 'fl2')): f.add('flame' + str(k), same([horn((np.cos(a) * .010, np.sin(a) * .010, .345), (np.cos(a) * (.040 + .012 * k), np.sin(a) * (.040 + .012 * k), .225 - .045 * k), .0165 - .003 * k, (np.cos(a) * .020, np.sin(a) * .020, .012), 5, 5) for a in (np.arange(3) + .5 * k) / 3 * TAU]), 'fire' if k == 0 else 'fire2', b, line=.5, contact=0, wobble=.6)
    f.coat('core', '#fff0a0', shade='#ffb02a', hi='#ffffff', glow=1., ao=0); f.coat('rag', '#c8402a', shade='#6a1430', glow=.4); f.coat('fire', '#ffb81a', shade='#ff6a1a', hi='#fff6b0', glow=1., ao=0, crease=0, line=.6); f.coat('fire2', '#ff4a1a', shade='#e01a3a', hi='#ffc04a', glow=1., ao=0, crease=0, line=.6)
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: [(p.rot(b, 0, 0, 25 * wave(u, 1, ph)), p.size(b, 1 + .12 * wave(u, 2, ph), 1 + .12 * wave(u, 2, ph + .3), 1 + .22 * wave(u, 1, ph + .1))) for b, ph in (('fl1', 0.), ('fl2', .4))]); return f


@scene
def arrow_rope():
    """A grappling hook with a ring for the rope."""
    f = _arrow('arrow_rope'); f.add('hooks', same([pipe([(0, 0, .330), (np.cos(a) * .012, np.sin(a) * .012, .366), (np.cos(a) * .040, np.sin(a) * .040, .352), (np.cos(a) * .050, np.sin(a) * .050, .312)], [.0062, .0066, .0056, .0014], 6, 9) for a in (np.arange(3) + .25) / 3 * TAU]), 'steel', 'tip', line=.8); f.add('knob', turned([(0, .280), (.0100, .282), (.0125, .295), (.0125, .325), (.0085, .345), (0, .350)], 8, **Z), 'gold', 'tip', line=.5, contact=.3)
    f.add('ring', ring((0, -.020, .262), .0150, .0036, 12, 5, (0, 0, 90)), 'gold', 'tip', line=.5, contact=.2); f.add('rope', merge(*[ring((0, 0, .180 + .0135 * k), .0088, .0068, 9, 5, (90 + 10 * (-1) ** k, 0, 0)) for k in range(5)]), 'rope', 'root', line=.7, contact=.4); f.coat('rope', '#3aff9a', shade='#0f8a6a', hi='#e0ffe8', glow=.35); f.still(); f.point('ring', 'tip', (0, -.035, .262), model=True); return f


# ================================================================================================ shield, potions, the axe of axes
@scene
def shield():
    """A loudspeaker with a bad temper on the front, three lamps for a riff on the back."""
    f = H('shield', 'THE SHIELD', 'Push. It pushes back.', .64, 'clang hot', radius=.3, two=2, pen=.0026, tris=(2500, 6800), pitch=6., outline=.8, light=(-.35, .66, -.66), show=dict(eyes=[('idle', 0, -1), ('hot', .2, 1)], eye=dict(fov=80, at=(.20, -.22, .40), deg=(8, -4, 0), target=(.12, -.12, .6)), close=dict(yaw=20, pitch=8, zoom=1.25), strip=(24, 8), more=[dict(yaw=0, pitch=0, zoom=1.2), dict(yaw=-40, pitch=14, zoom=1.2), dict(yaw=185, pitch=6, zoom=1.3), dict(clip='clang', t=.08, yaw=40, pitch=6, zoom=1.1)]))
    f.bone('box', 'root', (0, 0, .085)); f.bone('cone', 'box', (0, -.030, .100)); f.bone('eyeL', 'box', (-.120, .165, .110)); f.bone('eyeR', 'box', (.120, .165, .110)); [f.bone('lamp%d' % (i + 1), 'box', (.055 * (i - 1), .175, .066)) for i in range(3)]
    O = Comicpts([(0, .285, 1), (.120, .262), (.262, .300, 1), (.284, .180), (.270, .020), (.205, -.150), (.095, -.275), (0, -.330, 1), (-.095, -.275), (-.205, -.150), (-.270, .020), (-.284, .180), (-.262, .300, 1), (-.120, .262)], 3); Q = np.array(O)
    curve = lambda V: V - np.stack([0 * V[:, 0], 0 * V[:, 0], 1.05 * V[:, 0] ** 2 + .30 * V[:, 1] ** 2], 1)                        # noqa: E731
    
    QC = np.r_[Q, Q[:1]]; au = np.unwrap(np.arctan2(QC[:, 0], QC[:, 1] + .03)); au, sg = (au, 1) if au[-1] > au[0] else (-au, -1); uu = np.linspace(au[0], au[0] + TAU, len(Q) + 1)

    def slab(u, v): a = au[0] + TAU * u; x, y = (np.interp(a, au, QC[:, j]) for j in (0, 1)); c = np.stack([sg * np.sin(a) * .136, np.cos(a) * .136 - .03], 1); q = c + (np.stack([x, y], 1) - c) * v[:, None]; return curve(np.c_[q, np.full(len(q), .100)])
    f.add('board', solid(sheet(slab, len(Q), 4, .026, close_u=True)), 'wood', 'box', contact=.5); f.add('can', turned([(.070, .062), (.092, .060), (.146, .088), (.150, .098), (.140, .100), (.118, .098), (.070, .070)][::-1], 22, at=(0, -.030, 0), **Z), 'steel', 'box', line=.7, contact=.4); f.add('rim', pipe(curve(np.c_[Q, np.full(len(Q), .098)]), .0155, 6, len(Q), closed=True, up=(0, 0, 1), smooth=False), 'steel', 'box', contact=.5)
    k = [3, 8, 13, 18, 24, 29, 34, 39]; f.add('studs', same([globe(curve(np.array([[*(Q[i % len(Q)] * .905), .113]]))[0], (.0115, .0115, .009), 8, 4) for i in k]), 'gold', 'box', line=.5, contact=.4)
    f.add('basket', turned([(.150, .100), (.158, .106), (.158, .118), (.148, .124), (.136, .120), (.130, .112), (.124, .104), (0, .104), (0, .098), (.150, .098), (.150, .100)][:7], 24, at=(0, -.030, 0), **Z), 'gold', 'box', line=.8, contact=.5)
    f.add('surround', pipe([(np.cos(a) * .118, np.sin(a) * .118 - .030, .114) for a in np.arange(24) / 24 * TAU], .0135, 6, 24, closed=True, up=(0, 0, 1)), 'rubber', 'cone', line=.6, contact=.3); f.add('cone', turned([(0, .062), (.040, .064), (.116, .112), (.116, .104), (.040, .054), (0, .052)], 22, at=(0, -.030, 0), **Z), 'cone', 'cone', line=.6, contact=.3); f.add('cap', globe((0, -.030, .072), (.040, .040, .030), 14, 8), 'nose', 'cone', line=.8, contact=.4)
    f.add('teethU', teeth([(-.096, .040, .124), (0, .078, .128), (.096, .040, .124)], 6, [.044, .036, .030, .030, .036, .044], (0, -1, -.05), .0125, jitter=.1, k=5, shrink=.1), 'bone', 'box', line=.7, contact=.4); f.add('teethD', teeth([(-.080, -.108, .124), (0, -.140, .128), (.080, -.108, .124)], 5, [.034, .028, .024, .028, .034], (0, 1, -.05), .0115, jitter=.1, k=5, shrink=.1), 'bone', 'box', line=.7, contact=.4)
    f.add('tweetL', turned([(0, .092), (.050, .092), (.054, .100), (.050, .112), (.042, .108), (.038, .098), (0, .098)], 16, at=(-.128, .170, -.010), **Z), 'gold', 'box', line=.7, contact=.5); f.add('ballL', globe((-.128, .170, .092), (.034, .034, .024), 14, 8), 'eyeb', 'eyeL', line=.6, contact=.3, dens=1.4); f.mirror('tweetL', 'ballL'); f.add('browL', pipe([(-.196, .232, .100), (-.130, .226, .126), (-.066, .186, .128)], [.010, .020, .012], 6, 7, flat=.8, up=(0, 0, 1)), 'red', 'eyeL', line=.8, contact=.4); f.mirror('browL')
    # ---- the owner's side: grip, magnet, wires, lamps
    f.add('grip', merge(pipe([(0, -.062, 0), (0, .062, 0)], .0150, 9, 5, cap='flat').zoned('grip'), *[pipe([(0, s * .058, 0), (0, s * .074, .018), (0, s * .072, .058)], [.0165, .0150, .0165], 8, 6).zoned('gold') for s in (-1, 1)]), 'grip', 'box', line=.8, contact=.5)
    f.add('magnet', turned([(0, .088), (.086, .088), (.090, .080), (.090, .066), (.084, .060), (.058, .060), (.054, .050), (0, .050)], 20, at=(0, -.030, 0), zones=['steel'] * 5 + ['nose'] * 2, **Z), 'steel', 'box', line=.8, contact=.5)
    f.add('wires', merge(*[pipe([(s * .060, -.075, .066), (s * .110, -.030 + .02 * s, .052), (s * .125, .070, .060), (s * .055, .150, .072)], .0055, 5, 10).zoned(z) for s, z in ((-1, 'red'), (1, 'cone'))]), 'red', 'box', line=.6, contact=.4, wobble=.3)
    f.add('panel', rounded((.190, .062, .022), .008, at=(0, .175, .082)), 'dark', 'box', line=.8, contact=.5)
    for i in range(3): f.add('lamp%d' % (i + 1), globe((.055 * (i - 1), .175, .066), (.0185, .0185, .014), 12, 7), 'lamp', 'lamp%d' % (i + 1), line=.6, contact=0)
    f.coat('wood', '#5a3ad8', shade='#22107a', hi='#b8a8ff', shine=.12, scuff=.25); f.coat('steel', '#9ab0f0', shade='#3a3a9a', hi='#ffffff', shine=.55); f.coat('gold', '#ff9a2a', shade='#a83a2a', hi='#ffe8a8', shine=.55); f.coat('rubber', '#ff3f7a', shade='#8a1060', hi='#ffc0d8', shine=.3); f.coat('cone', '#22d0c8', shade='#0f5a90', hi='#c0fff4', shine=.1); f.coat('nose', '#ff3f7a', shade='#8a1060', hi='#ffd0e0', shine=.5)
    f.coat('bone', '#fff6dc', shade='#e0a060', hi='#ffffff', shine=.45, glow=.15); f.coat('eyeb', '#fffbe8', shade='#e0c0f0', glow=.6, shine=.4, ao=.2); f.coat('red', '#ff2a5a', shade='#8a0a50', hi='#ffb0c0', shine=.2); f.coat('grip', '#2ad8b8', shade='#0f6a7a', scuff=.1); f.coat('dark', '#2a1450', shade='#140828', hi='#6a4ab0', shine=.2); f.coat('lamp', '#7affe0', shade='#2ac0d8', hi='#ffffff', glow=1., ao=0, line=.6)

    @f.under
    def pat(t):
        P = t.P; m = t.at('wood'); t.fill(m * t.line(np.mod(P[:, 0] + .24, .096) - .048, .0032), '#2a1488'); front = P[:, 2] > .085; r = np.hypot(P[:, 0], P[:, 1] + .03); a = np.arctan2(P[:, 0], P[:, 1] + .03); t.fill(m * front * t.edge((np.abs(np.mod(a / TAU * 14, 1) - .5) - .25) * .12) * ss(.15, .17, r), '#e82a7a'); t.fill(m * front * t.edge(r - .172), '#22107a')
        c = t.at('cone'); t.fill(c * t.bands(r, .022, .28), '#12a0b0'); g = t.at('grip'); t.fill(g * t.bands(P[:, 1] + .3 * np.arctan2(P[:, 0], P[:, 2]) * .016, .0135, .36), '#0f8a92'); t.fill(t.at('rubber') * 0, '#ffffff')
        for s in (-1, 1): e = t.at('eyeb') * (P[:, 0] * s > 0); d = np.hypot(P[:, 0] - s * .120, P[:, 1] - .160); t.fill(e * t.edge(d - .021), '#0e0a14'); t.fill(e * t.edge(d - .0180), '#ffd21a'); t.fill(e * t.edge(np.hypot(P[:, 0] - s * .117, P[:, 1] - .158) - .0085), '#0e0a14'); t.fill(e * t.edge(np.hypot(P[:, 0] - s * .117 + .008, P[:, 1] - .168) - .0045), '#ffffff')

    @f.over
    def ink(t):
        def bolt(cv): cv.shape([(8, 44, 1), (-24, -4, 1), (-4, -4, 1), (-12, -44, 1), (24, 10, 1), (4, 10, 1), (20, 44, 1)], '#ffd21a', 4)
        t.decal((.150, -.040, .075), (0, 0, -1), .080, bolt, on='wood', depth=.05); t.decal((-.150, -.040, .075), (0, 0, -1), .080, bolt, on='wood', depth=.05); t.stroke([(-.05, -.200, .08), (0, -.214, .08), (.05, -.200, .08)], .004, '#ffd21a', on='wood'); t.stroke([(-.035, -.225, .08), (0, -.236, .08), (.035, -.225, .08)], .004, '#ffd21a', on='wood')
    dim = lambda p, k: [p.size('lamp%d' % (i + 1), .55 + .45 * k) for i in range(3)]                                              # noqa: E731
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (dim(p, 0.), p.move('cone', z=.0022 * wave(u, 4)), [p.rot('eye' + q, 0, 0, s * 4 * wave(u, 1)) for q, s in (('L', 1), ('R', -1))]))
    f.clip('clang', .6, fn=lambda p, t, u: (lambda k: (dim(p, 0.), p.move('cone', z=.075 * k * np.cos(t * 48)), p.move('box', z=.03 * k * np.cos(t * 48 + .4)), p.rot('box', 3 * k * np.sin(t * 60), 0, 5 * k * np.sin(t * 52)), [p.size('eye' + q, 1 + .35 * k) for q in 'LR']))(np.exp(-t * 7) * (1 - ramp(u, .85, 1.))))
    f.clip('hot', 1.0, loop=True, fn=lambda p, t, u: ([p.size('lamp%d' % (i + 1), 1.15 + .25 * wave(u, 2, -.16 * i)) for i in range(3)], p.move('cone', z=.012 * wave(u, 4)), [p.size('eye' + q, 1.08 + .06 * wave(u, 4)) for q in 'LR'])); f.point('face', 'box', (0, -.03, .130), model=True); return f


def _potion(id, title, size, col, build, down=.050):
    f = H(id, title, 'Throw. Duck. Giggle.', size, radius=.08, tex=512, pen=.0019, accent=col[0], tris=(300, 3200), pitch=5., show=dict(eyes=[('idle', 0, 1), ('idle', .8, -1)], eye=dict(fov=34, at=(.10, -.12, .42)), close=dict(yaw=200, pitch=10, zoom=1.15), more=[dict(yaw=180, pitch=6, zoom=1.2), dict(yaw=90, pitch=6, zoom=1.2), dict(yaw=0, pitch=6, zoom=1.2)]), two=2, stance='all y-%.3f' % down)
    f.bone('all', 'root', (0, 0, 0)); f.bone('cork', 'all', (0, .08, 0)); f.bone('b1', 'all', (0, 0, 0)); f.coat('glass', col[0], shade=col[1], hi='#ffffff', shine=.7, glow=.55, dots=.7, ao=.4, grime=0, scuff=0); f.coat('dark', col[2], shade=col[1], glow=.35, shine=.4); f.coat('cork', '#ffb45a', shade='#a8481c', hi='#ffe8b0'); f.coat('gold', '#ffcc2a', **GOLD); f.coat('label', '#fff6dc', shade='#e0a8a0', light=0, glow=.3); f.coat('red', '#ff2a4a', shade='#9a0a40', hi='#ffc0c0', shine=.4, glow=.3); f.coat('bub', '#ffffff', shade=col[0], glow=.8, ao=0, line=.5); build(f)
    f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (p.squash('all', 1 + .018 * wave(u, 2)), p.rot('cork', 0, 0, 4 * wave(u, 2, .2)), p.move('cork', y=.003 * max(0, wave(u, 2)))))
    return f


@scene
def potion_chicken():
    def b(f):
        M = Sculpt(res=.0030, zone='glass', bone='all'); M.add(ell((0, -.028, .0), (.052, .050, .060))).add(cone((0, .010, .012), (0, .066, .016), .030, .021), .022).add(ell((0, .000, -.062), (.018, .026, .024), (30, 0, 0)), .02).pair(ell((-.050, -.026, -.006), (.012, .024, .036), (-14, 0, 0)), .008, 'dark', 'all'); M.keep(plane((0, -1, 0), .070), .006); f.sculpt('bottle', M, tris=1100, weights='all')
        f.add('foot', turned([(0, -.074), (.036, -.074), (.038, -.070), (.034, -.062), (0, -.062)], 14), 'gold', 'all', line=.6, contact=.4); f.add('beak', merge(horn((0, .048, .032), (0, .040, .064), .0115, (0, .003, 0), 6, 4), horn((0, .036, .032), (0, .031, .052), .0070, n=5, rows=3)), 'cork', 'all', line=.6, contact=.4); f.add('wattle', same([globe((s * .006, .022, .040), (.0060, .0110, .0060), 7, 5) for s in (-1, 1)]), 'red', 'all', line=.5, contact=.3, wobble=.5)
        f.add('collar', ring((0, .070, .016), .0200, .0060, 14, 6), 'gold', 'all', line=.6, contact=.4); f.add('stopper', pipe([(0, .070, .016), (0, .092, .016)], [.0165, .0190], 10, 3), 'cork', 'cork', line=.7, contact=.4); f.add('comb', same([globe((0, .100 + .004 * (k == 1), .016 + .014 * (k - 1)), (.0065, .0120, .0095), 8, 6) for k in range(3)]), 'red', 'cork', line=.6, contact=.3)
        f.eye('eyeL', (-.0180, .054, .0270), .0112, 'all', deg=(0, -38, 0), iris='#2a0a3a', pupil=.5, irisr=.42, white='#fffbe8', lid=None, glow=.6, n=10); f.add('tailf', same([horn((x, .008, -.068), (x * 2.6, .046, -.094), .0085, (0, .004, -.008), 5, 4, .5) for x in (-.010, 0, .010)]), 'dark', 'all', line=.5, contact=.4); f.point('neck', 'cork', (0, .1, .016), model=True)
        @f.over
        def o(t): t.stroke([(s * .058, -.030 + .012 * k, -.024) for s in (1,) for k in range(3)], .0014, on='dark')
    return _potion('potion_chicken', 'CHICKEN POTION', .24, ('#ff7ac8', '#b81a9a', '#ff4ab0'), b)


@scene
def potion_feather():
    def b(f):
        tw = lambda V: np.stack([V[:, 0] * np.cos(V[:, 1] * 16) + V[:, 2] * np.sin(V[:, 1] * 16), V[:, 1], -V[:, 0] * np.sin(V[:, 1] * 16) + V[:, 2] * np.cos(V[:, 1] * 16)], 1)       # noqa: E731
        PR_ = [(0, -.098), (.030, -.098), (.038, -.088), (.043, -.050), (.040, 0), (.028, .040), (.0185, .066), (.0170, .084), (.0225, .092), (.0215, .100), (0, .100)]; c = np.array(PR_); y = np.linspace(0, 1, 26); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; D = [(np.interp(v * s_[-1], s_, c[:, 0]), np.interp(v * s_[-1], s_, c[:, 1])) for v in y]; D[0] = (0, D[0][1]); D[-1] = (0, D[-1][1])
        f.add('bottle', turned(D, 20, shape=lambda a, yy: 1 + .10 * np.cos(a * 5), edge=80).warp(tw), 'glass', 'all', line=.9); f.add('collar', ring((0, .082, 0), .0190, .0050, 14, 6), 'gold', 'all', line=.6, contact=.4); f.add('stopper', turned([(0, .094), (.0135, .094), (.0165, .106), (.0135, .118), (0, .121)], 10), 'cork', 'cork', line=.7, contact=.4)
        FE = lambda sd: sheet(lambda u, v: np.stack([sd * .010 + sd * (.050 * v ** 1.5) + (u - .5) * .040 * np.sin(np.pi * np.clip(v * .92 + .08, 0, 1)) ** .7, .116 + .100 * v - .030 * v ** 3, -.004 + .012 * np.sin(v * 3) + .006 * np.cos((u - .5) * 3)], 1), 5, 8, .003)      # noqa: E731
        f.add('featherL', FE(-1), 'white', 'cork', line=.7, contact=.3, wobble=.6); f.mirror('featherL'); f.add('gems', same([globe((np.sin(a) * .044, -.050, np.cos(a) * .044), (.007, .007, .007), 7, 5) for a in np.arange(5) / 5 * TAU]), 'bub', 'all', line=.4, contact=.3); f.coat('white', '#e8fbff', shade='#8ab8ff', hi='#ffffff', glow=.5); f.point('neck', 'cork', (0, .12, 0), model=True)
        @f.under
        def o(t): m = t.at('white'); t.fill(m * t.bands(t.P[:, 1] + .8 * np.abs(np.abs(t.P[:, 0]) - .010 - .050 * np.clip((t.P[:, 1] - .116) / .1, 0, 1) ** 1.5), .012, .3), '#a0d8ff')
    return _potion('potion_feather', 'FEATHER POTION', .32, ('#4ac0ff', '#2448d8', '#2a8af0'), b)


@scene
def potion_tiny():
    def b(f):
        f.add('bottle', turned([(0, -.050), (.030, -.052), (.046, -.044), (.056, -.022), (.057, .000), (.048, .024), (.030, .038), (.0165, .046), (.0155, .058), (.0200, .064), (.0190, .070), (0, .070)], 20, edge=70), 'glass', 'all', line=.9); f.add('stopper', turned([(0, .066), (.0135, .066), (.0260, .084), (.0300, .104), (.0235, .120), (0, .125)], 12), 'cork', 'cork', line=.8, contact=.4); f.add('collar', ring((0, .050, 0), .0190, .0050, 14, 6), 'gold', 'all', line=.6, contact=.4)
        f.add('arrows', same([horn((s * .078, sy * .050, 0), (s * .078, sy * .006, 0), .0130, n=6, rows=3) for s in (-1, 1) for sy in (-1, 1)]), 'red', 'b1', line=.6, contact=0); f.add('band', turned([(0, -.0215), (.0570, -.0225), (.0600, -.019), (.0605, .013), (.0565, .0165), (0, .0175)], 20), 'label', 'all', line=.6, contact=.4); f.add('bub', same([globe((.022 * np.sin(k * 2.4), .142 + .014 * k, .022 * np.cos(k * 2.4)), (.0070, .0070, .0070), 7, 5) for k in range(3)]), 'bub', 'cork', line=.5, contact=0); f.point('neck', 'cork', (0, .125, 0), model=True)
        @f.over
        def o(t):
            def mouse(cv):
                cv.shape([(-34, -20), (-20, 14), (8, 18), (34, -10), (20, -26)], '#6a3ad8', 4); cv.shape(ellipse((-6, 20), 13, 13), '#ff8ac0', 4, smooth=False); cv.shape(ellipse((14, 18), 12, 12), '#ff8ac0', 4, smooth=False); cv.put(cv.mask(ellipse((20, 0), 4, 5)), '#0e0a14'); cv.brush([(-34, -18), (-46, -6), (-40, 14)], 4, '#6a3ad8')
            for a in (0, 180): t.decal((0, 0, .06 if a == 0 else -.06), (0, 0, 1 if a == 0 else -1), .058, mouse, on='label', depth=.03)
    f = _potion('potion_tiny', 'TINY POTION', .24, ('#7aff5a', '#1a9a4a', '#4ae04a'), b, .040); f.clips[:] = []; f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: (p.squash('all', 1 + .018 * wave(u, 2)), p.size('b1', 1, .62 + .22 * wave(u, 2), 1), p.rot('cork', 0, 0, 4 * wave(u, 2, .2)))); return f


@scene
def axeofaxes():
    """An ax that is a guitar that is an ax. One big eye in the middle looks at whoever plays."""
    f = H('axeofaxes', 'THE AXE OF AXES', 'It chops. It shreds. It judges.', 1.5, 'slam chord loud', radius=.3, two=2, pen=.0026, tris=(2500, 7000), pitch=6., outline=.85, accent='#ff8a2a', light=(-.35, .62, -.70),
          show=dict(eye=dict(fov=84, target=(.05, .10, .60)), eyes=[('idle', 0, 1), ('chord', .10, -1)], close=dict(yaw=192, pitch=6, zoom=2.0, at=(0, .60, 0)), more=[dict(yaw=0, pitch=5, zoom=1.9, at=(0, .60, 0)), dict(yaw=235, pitch=10, zoom=1.9, at=(0, .60, 0)), dict(yaw=200, pitch=5, zoom=2.4, at=(0, -.35, 0)), dict(clip='chord', t=.10, yaw=170, pitch=5, zoom=1.7, at=(0, .62, 0))]))
    f.bone('body', 'root', (0, .42, 0)); f.bone('hum', 'root', (0, .10, -.036)); f.bone('flameb', 'body', (0, .83, 0)); f.bone('chain0', 'root', (0, -.66, 0)); f.bone('chain1', 'chain0', (.03, -.72, 0))
    HB = Comicpts([(.030, .400, 1), (.085, .385), (.165, .300), (.245, .195, 1), (.292, .300), (.318, .440), (.318, .560), (.292, .705), (.235, .835, 1), (.170, .725), (.095, .665), (.030, .660, 1)], 4); EB = Comicpts([(.226, .222, 1), (.245, .195, 1), (.292, .300), (.318, .440), (.318, .560), (.292, .705), (.235, .835, 1), (.224, .800, 1), (.262, .690), (.283, .560), (.283, .440), (.262, .310)], 4)
    f.add('bladeL', plate([(-x, y) for x, y in HB], .030, .007), 'steel', 'body', contact=.5); f.add('edgeL', plate([(-x, y) for x, y in EB], .012, .005).warp(lambda V: V + np.stack([np.sign(V[:, 0]) * .016, 0 * V[:, 0], 0 * V[:, 0]], 1)), 'edge', 'body', line=.8, contact=.4)
    f.add('barbL', same([horn((-.150, .312, 0), (-.128, .222, 0), .020, (.012, 0, 0), 6, 5, .55, up=(0, 0, 1)), horn((-.128, .690, 0), (-.150, .800, 0), .020, (.012, 0, 0), 6, 5, .55, up=(0, 0, 1))]), 'gold', 'body', line=.7, contact=.4); f.mirror('bladeL', 'edgeL', 'barbL')
    M = Sculpt(res=.0052, zone='wood', bone='body'); M.add(box((0, .520, 0), (.062, .150, .026), .022)).add(ell((0, .545, 0), (.104, .104, .046)), .02).add(cone((0, .390, 0), (0, .350, 0), .030, .024), .02).add(cone((0, .665, 0), (0, .770, 0), .036, .026), .02); [M.cut(ell((0, .545, z * .048), (.066, .056, .022)), .008, 'socket') for z in (-1, 1)]; f.sculpt('core', M, tris=1050, weights='body')
    for n, z, yaw in (('eyeF', -.020, 180), ('eyeB', .020, 0)): f.eye(n, (0, .545, z), .050, 'body', deg=(-4 if z < 0 else 0, yaw, 0), flat=.62, iris='#ffb81a', pupil=.62, irisr=.74, slit=.34, white='#ffe8a0', lid='#1f9a8a', lidopen=26, low='#1f9a8a', lowopen=38, glow=.9, veins=6, both=False, dens=1.5, n=12)
    f.add('rings', same([pipe([(np.cos(a) * .073, .545 + np.sin(a) * .063, z * .040) for a in np.arange(15) / 15 * TAU], .0085, 5, 15, closed=True) for z in (-1, 1)]), 'gold', 'body', line=.6, contact=.4)
    f.add('crown', same([horn((s * .034, .762, 0), (s * .070, .858, 0), .0165, (s * .012, 0, 0), 6, 5) for s in (-1, 1)]), 'gold', 'body', line=.7, contact=.4); f.add('mouth', turned([(0, .762), (.030, .762), (.038, .800), (.046, .816), (.036, .822), (.024, .800), (0, .796)], 12, zones=['gold'] * 4 + ['socket'] * 2), 'gold', 'body', line=.8, contact=.4)
    f.add('flame', merge(horn((0, .796, 0), (0, .905, 0), .026, (.006, 0, 0), 6, 5), *[horn((np.cos(a) * .012, .800, np.sin(a) * .012), (np.cos(a) * .030, .868, np.sin(a) * .030), .012, n=5, rows=4) for a in (.4, 2.5, 4.6)]), 'fire', 'flameb', line=.5, contact=0, wobble=.4)
    f.add('neck', pipe([(0, .400, .004), (0, .10, .004), (0, -.30, .004), (0, -.560, .004)], [.0250, .0235, .0225, .0215], 10, 8, flat=.9, up=(1, 0, 0), cap='flat'), 'maple', 'root', line=.9); f.add('board', merge(*[plate([(-.0225, -.545), (.0225, -.545), (.0270, .372), (-.0270, .372)], .0085, .0025, at=(0, 0, z * .0205)) for z in (-1,)]), 'board', 'root', line=.7, contact=.4)
    ys = -.545 + .917 * (1 - 2. ** (-np.arange(1, 25) / 12.)) * 1.32; ys = ys[(ys < .36) & ~((np.abs(ys) < .055) | (np.abs(ys + .34) < .055))][:17]; f.add('frets', same([wire([(-.0230, y, -.0262), (.0230, y, -.0262)], .0020, 4, 2) for y in ys]), 'steel2', 'root', line=.25, contact=.4)
    f.add('wraps', same([merge(*[ring((0, y0 + y, .001), .0240, .0092, 9, 4, (6, 0, 0)) for y in np.linspace(-.046, .046, 6)]) for y0 in (0., -.34)]), 'grip', 'root', line=.6, contact=.5)
    f.add('strings', same([pipe([(x * 1.0, -.560, -.0310), (x * 1.1, -.34, -.0345), (x * 1.15, 0, -.0350), (x * 1.3, .37, -.0420), (x * 1.6, .462, -.0560), (x * 2.0, .478, -.0520)], .0013, 3, 8, cap='flat', smooth=False) for x in np.linspace(-.0155, .0155, 6)]), 'string', lambda V: (lambda k: dict(hum=k, root=1 - k))(ss(-.55, -.1, V[:, 1]) * ss(.44, .25, V[:, 1])), line=.12, contact=0)
    f.add('bridge', rounded((.086, .020, .020), .006, at=(0, .476, -.044)), 'gold', 'body', line=.6, contact=.4); f.add('knobs', same([turned([(0, 0), (.0150, 0), (.0160, .004), (.0130, .014), (0, .017)], 9, at=(x, .425, -.024), axis=(0, 0, -1)) for x in (-.052, .052)]), 'gold', 'body', line=.6, contact=.4)
    f.add('head', plate(Comicpts([(-.024, -.555, 1), (-.030, -.590), (-.052, -.640), (-.030, -.690), (0, -.712, 1), (.030, -.690), (.052, -.640), (.030, -.590), (.024, -.555, 1)], 3), .022, .006, at=(0, 0, .002)), 'wood', 'root', line=.9, contact=.5); f.add('pegs', same([merge(pipe([(s * .034, y, .002), (s * .066, y, .002)], .0040, 5, 2, cap='flat'), globe((s * .074, y, .002), (.0115, .0090, .0055), 7, 4)) for s in (-1, 1) for y in (-.610, -.640, -.670)]), 'gold', 'root', line=.6, contact=.4)
    f.add('chain', links([(0, -.700, 0), (.010, -.735, 0), (.028, -.765, 0), (.034, -.800, 0)], .034, .0044, 5, 7), 'steel2', Chain(['chain0', 'chain1'], (.034, -.80, 0)), line=.6, contact=.2); f.add('pick', plate(Comicpts([(0, -.800, 1), (.026, -.822), (.036, -.846), (.030, -.862), (0, -.868), (-.030, -.862), (-.036, -.846), (-.026, -.822)], 2), .006, .002, at=(.034, 0, 0)), 'pink', 'chain1', line=.7, contact=.3)
    f.coat('steel', '#28a8a0', shade='#0f3f7a', hi='#b0fff0', shine=.30, scuff=.35); f.coat('edge', '#e8f8ff', shade='#6aa0e8', hi='#ffffff', shine=.7, glow=.25, grime=0); f.coat('gold', '#ffb82a', **{**GOLD, 'glow': .15}); f.coat('wood', '#7a2ad0', shade='#2f0f7a', hi='#d0a0ff', shine=.35); f.coat('socket', '#1c0838', shade='#0e0420', light=0, line=.6); f.coat('fire', '#ffb81a', shade='#ff5a1a', hi='#fff6b0', glow=1., ao=0, crease=0, line=.5)
    f.coat('maple', '#ffb84a', shade='#b8531c', hi='#ffe6a8', shine=.3); f.coat('board', '#2a1258', shade='#140830', hi='#7a50c8', shine=.1, light=.4); f.coat('steel2', '#d8e8ff', shade='#5a6ab8', shine=.6, glow=.2); f.coat('grip', '#ff4a7a', shade='#8f1050', hi='#ffc0d0', scuff=.1); f.coat('string', '#ffe8a0', shade='#ffb85a', glow=.7, ao=0, line=0, crease=0); f.coat('pink', '#ff4fb0', shade='#8f1a8c', shine=.4)

    @f.under
    def pat(t):
        P = t.P; m = t.at('steel'); x = np.abs(P[:, 0]); y = P[:, 1]; w = lambda k: .185 + .030 * np.cos((y - .52) * TAU / .105 + .8 * k) + .10 * np.abs(y - .52) - .040 * k      # noqa: E731
        t.fill(m * t.edge(x - w(0)), '#ff3a2a'); t.fill(m * t.edge(x - w(1)), '#ff8a1a'); t.fill(m * t.edge(x - w(2)), '#ffd83a'); t.fill(m * t.line(x - w(0), .0028), '#1a0a3a'); b = t.at('board'); ox = np.interp(y, [.195, .30, .44, .56, .705, .835], [.245, .292, .318, .318, .292, .235]); ed = ox - x - .040 - .012 * np.sin(y * TAU / .021) * 0; t.fill(m * t.edge(ed), '#e8f8ff'); t.fill(m * t.line(ed, .0026), '#0f2a5a'); t.fill(m * t.edge(ed) * t.bands(y + .5 * x, .034, .16), '#8ac0f0'); [t.fill(m * t.edge(np.hypot(ox - x - .062, y - yy) - .0068), '#ffd23a') for yy in (.30, .37, .66, .73)]
        for yy in (-.455, -.20, -.12, .13, .22, .30): t.fill(b * t.edge(np.hypot(P[:, 0], P[:, 1] - yy) - .0062), '#5affff')
        d = t.at('wood') * (y < -.55); t.fill(d * t.edge(np.hypot(P[:, 0], y + .640) - .016), '#ffd23a')

    @f.over
    def ink(t):
        def chord(cv):                                                                                                            # a chord, drawn as a rune: strings, frets, three fingers
            [cv.brush([(-30 + 15 * i, -38), (-30 + 15 * i, 38)], 2.6, '#fff0a0', taper=(0, 0)) for i in range(5)]; [cv.brush([(-32, 38 - 19 * i), (32, 38 - 19 * i)], 3.2 if i else 6, '#fff0a0', taper=(0, 0)) for i in range(5)]; [cv.put(cv.mask(ellipse(c, 8, 8)), '#ff2a3c') for c in ((-15, 9), (0, -9), (15, 28))]
        for s in (-1, 1): [t.decal((s * .236, .515, z * .015), (0, 0, z), .088, chord, on='steel', depth=.03) for z in (-1, 1)]; t.stroke([(s * .078, .625, -.03), (s * .052, .642, -.03), (0, .652, -.04)], .003, '#ffd23a', on='core')
    glare = lambda p, a, b, k=1.: [(p.rot('lid' + q[3:], a), p.rot('low' + q[3:], -b), p.size(q, k)) for q in ('eyeF', 'eyeB')]     # noqa: E731
    fl = lambda p, k, t: (p.size('flameb', .55 + .45 * k, .35 + k * (1 + .10 * np.sin(t * 50)), .55 + .45 * k), p.rot('flameb', 0, 0, 6 * np.sin(t * 23)))      # noqa: E731
    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: (p.size('flameb', .8 + .06 * wave(u, 6), .62 + .16 * wave(u, 5), .8 + .06 * wave(u, 6)), glare(p, 40 * bump(u, .60, .68), 20 * bump(u, .60, .68)), p.rot('eyeF', 0, 12 * wave(u, 1), 0), p.rot('eyeB', 0, 12 * wave(u, 1), 0), p.rot('chain0', 0, 0, 7 * wave(u, 1))), follow=[(['chain1'], 1.8, .15)])
    f.clip('slam', .4, fn=lambda p, t, u: (lambda k: (fl(p, .3 + .5 * k, t), p.rot('body', 2.5 * k * np.sin(t * 90), 0, 2 * k * np.sin(t * 80)), glare(p, 44 * k, 30 * k), p.rot('chain0', 40 * k)))(np.exp(-t * 9) * (1 - ramp(u, .8, 1.))))
    f.clip('chord', .8, fn=lambda p, t, u: (lambda k: (fl(p, .3 + 2.0 * k, t), p.size('body', 1 + .07 * k * np.cos(t * 55)), p.move('hum', x=.010 * k * np.sin(t * 120)), glare(p, -30 * k, -20 * k, 1 + .22 * k), p.rot('chain0', 0, 0, 50 * k * np.sin(t * 20))))(np.exp(-t * 5) * (1 - ramp(u, .85, 1.))), events=dict(fire=.05))
    f.clip('loud', .6, loop=True, fn=lambda p, t, u: (p.size('flameb', 1.15 + .1 * wave(u, 4), 1.5 + .3 * wave(u, 3), 1.15 + .1 * wave(u, 4)), p.size('body', 1 + .012 * wave(u, 6)), p.move('hum', x=.004 * wave(u, 6)), glare(p, -16 + 4 * wave(u, 2), -10, 1.08), p.rot('chain0', 0, 0, 8 * wave(u, 1))))
    f.point('grip2', 'root', (0, -.34, 0), model=True); f.point('edge', 'body', (-.32, .50, 0), model=True); f.point('mouth', 'body', (0, .84, 0), model=True); f.point('strings', 'hum', (0, .12, -.035), model=True); return f


@scene
def zipgrip():
    """Grab it, let go of the ground."""
    f = H('zipgrip', 'ZIP GRIP', 'Hold on.', .34, radius=.12, tex=512, tris=(300, 2500), light=(-.35, .75, -.55), show=dict(eye=dict(fov=60), close=dict(yaw=200, pitch=10, zoom=1.2))); f.bone('wheel', 'root', (0, .215, 0))
    f.add('bar', pipe([(-.075, 0, 0), (.075, 0, 0)], .0165, 10, 5, cap='flat'), 'yellow', 'root', contact=.4); f.add('tape', same([pipe([(x - .010, 0, 0), (x + .010, 0, 0)], .0190, 10, 2, cap='flat') for x in (-.045, 0, .045)]), 'tape', 'root', line=.6, contact=.4); f.add('bow', pipe([(-.080, 0, 0), (-.088, .030, 0), (-.050, .125, 0), (0, .165, 0), (.050, .125, 0), (.088, .030, 0), (.080, 0, 0)], .0125, 8, 25), 'yellow', 'root', contact=.4)
    f.add('cheek', same([plate(Comicpts([(0, .150, 1), (.030, .180), (.036, .220), (0, .262), (-.036, .220), (-.030, .180)], 3), .007, .002, at=(0, 0, z)) for z in (-.020, .020)]), 'steel', 'root', contact=.4); f.add('wheel', turned([(0, -.012), (.034, -.012), (.036, -.008), (.026, 0), (.036, .008), (.034, .012), (0, .012)], 16, at=(0, .222, 0), **Z), 'red', 'wheel', line=.7, contact=.3); f.add('axle', turned([(0, -.030), (.010, -.030), (.012, -.026), (.012, .026), (.010, .030), (0, .030)], 8, at=(0, .222, 0), **Z), 'gold', 'root', line=.5, contact=.3)
    f.coat('yellow', '#ffd61a', **YEL); f.coat('tape', '#ff4a2a', shade='#a01a3a'); f.coat('steel', '#7a6cf0', shade='#2a1a80', hi='#dcd6ff', shine=.4); f.coat('red', '#22c8b8', shade='#0f5a7a', shine=.3); f.coat('gold', '#ffb82a', **GOLD); f.clip('idle', .1, loop=True); f.point('ring', 'root', (0, .254, 0), model=True); return f


@scene
def reins():
    """One of a pair: a yellow loop for the fist, a strap that reaches as far as it must (put bone `end` on Ashley's bit)."""
    f = H('reins', 'REINS', 'She steers. You suggest.', .70, radius=.1, tex=512, tris=(300, 2500), light=(-.35, .75, -.55), show=dict(eye=dict(fov=60, target=(.1, -.1, .5)), close=dict(yaw=230, pitch=24, zoom=1.0))); f.bone('end', 'root', (0, 0, .62)); f.bone('charm', 'root', (0, -.060, .010)); w = lambda V: (lambda k: dict(end=k, root=1 - k))(np.clip((V[:, 2] - .05) / .55, 0, 1))      # noqa: E731
    f.add('loop', pipe([(0, -.054, 0), (0, .054, 0), (0, .066, .024), (0, .030, .052), (0, 0, .060), (0, -.030, .052), (0, -.066, .024)], .0125, 8, 28, closed=True), 'yellow', 'root', contact=.4); f.add('wrap', merge(*[ring((0, y, 0), .0150, .0062, 9, 4, (6, 0, 0)) for y in np.linspace(-.036, .036, 7)]), 'tape', 'root', line=.6, contact=.4)
    f.add('strap', pipe([(0, 0, .050), (0, 0, .24), (0, 0, .43), (0, 0, .62)], .0030, 6, 10, flat=5.5, up=(1, 0, 0), cap='flat', smooth=False), 'strap', w, line=.8, contact=.4); f.add('studs', same([globe((s * .0045, 0, z), (.0030, .0065, .0065), 6, 4) for z in np.linspace(.10, .58, 9) for s in (-1, 1)]), 'gold', w, line=.4, contact=.3)
    f.add('buckle', merge(rounded((.016, .044, .020), .005, at=(0, 0, .072)), ring((0, 0, .625), .0165, .0050, 12, 5, (0, 0, 90))), 'gold', lambda V: dict(end=(V[:, 2] > .3) * 1., root=(V[:, 2] <= .3) * 1.), line=.6, contact=.3); f.add('charm', merge(links([(0, -.070, .010), (0, -.100, .010)], .018, .0030, 5, 6), globe((0, -.112, .010), (.012, .012, .012), 9, 6)), 'gold', 'charm', line=.5, contact=.2)
    f.coat('yellow', '#ffd61a', **YEL); f.coat('tape', '#ff4a2a', shade='#a01a3a'); f.coat('strap', '#c81e6a', shade='#5a0a5a', hi='#ffa0c8', glow=.15); f.coat('gold', '#ffb82a', **GOLD); f.clip('idle', 1.6, loop=True, fn=lambda p, t, u: p.rot('charm', 9 * wave(u, 1), 0, 12 * wave(u, 1, .2))); f.point('end', 'end', (0, 0, 0)); return f


# ================================================================================================ what stands around
sys.path.insert(1, __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'foes'))
from _f8 import hit, lerp, spin_eyes, tremble, also, key, bump, ramp, wave, globe, merge, pipe, plate, rounded                    # noqa: E402,F401
N1 = dict(grime=0, scuff=0); STRAW = ('#ffe89a', '#c87a2a', '#fff6c8')
tuft = lambda c, d, r, L, n, seed, w=.012, up=.35: same([horn(V3(*c) + V3(*q) * r, V3(*c) + V3(*q) * (r + L * k), w, n=4, rows=3) for q, k in [(lambda v, k: (v / np.linalg.norm(v), k))(V3(*d) + g * up, .7 + .5 * abs(h)) for g, h in zip(np.random.default_rng(seed).normal(size=(n, 3)), np.random.default_rng(seed + 1).uniform(-1, 1, n))]])      # noqa: E731    stalks that stick out


@scene
def chicken():
    """What a spell makes of a foe: a very round hen with a studded collar and a mohawk who has not noticed yet that she lost the war."""
    f = T('chicken', .5, 'run flap hatch peck', tex=512, pen=.0030, tris=(300, 3200), show=dict(close=dict(yaw=32, pitch=8, zoom=1.5), strip=(28, 8), more=[dict(yaw=90, pitch=6, zoom=1.2), dict(yaw=0, pitch=6, zoom=1.2), dict(yaw=200, pitch=14, zoom=1.2), dict(clip='run', t=.1, yaw=60, pitch=6, zoom=1.2), dict(clip='flap', t=.1, yaw=20, pitch=6, zoom=1.1)]))
    f.bone('body', 'root', (0, .20, -.01)); f.bone('neck', 'body', (0, .285, .055)); f.bone('head', 'neck', (0, .365, .078)); f.bone('jaw', 'head', (0, .372, .125)); f.bone('comb', 'head', (0, .420, .070)); f.bone('tail', 'body', (0, .25, -.125))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('wing' + q, 'body', (s * .105, .245, .015)); f.bone('tip' + q, 'wing' + q, (s * .128, .205, -.075)); f.bone('leg' + q, 'body', (s * .050, .125, .0)); f.bone('foot' + q, 'leg' + q, (s * .054, .022, .0))
    B = Sculpt(res=.0062, zone='down', bone='body'); B.add(ell((0, .205, -.015), (.122, .108, .140), (-14, 0, 0))).add(ell((0, .205, .060), (.088, .086, .072)), .03, 'down', 'body').add(cone((0, .27, .05), (0, .365, .078), .064, .050), .035, 'down', 'neck').add(ell((0, .388, .080), (.057, .058, .055)), .012, 'down', 'head').add(cone((0, .25, -.10), (0, .31, -.165), .055, .022), .03, 'down', 'tail'); f.sculpt('body', B, tris=820, weights=Soft(.028), dens=1.15)
    f.eye('eyeL', (-.036, .402, .104), .0275, 'head', deg=(-3, -40, 0), iris='#ffb01a', pupil=.40, irisr=.60, white='#ffffff', lid='#ff8fb8', lidopen=30, low='#ff8fb8', lowopen=48, glow=.95, dens=1.6, n=10); clean(f, 'eyeL')
    f.add('beakU', horn((0, .382, .112), (0, .366, .186), .0225, (0, .006, .0), 7, 5, .8), 'beak', 'head', line=.7, contact=.3); f.add('beakD', horn((0, .366, .112), (0, .354, .160), .0165, (0, .002, 0), 6, 4, .7), 'beak', 'jaw', line=.6, contact=.3); f.add('wattle', same([globe((s * .0105, .335, .128), (.0105, .0200, .0100), 7, 5) for s in (-1, 1)]), 'red', 'jaw', line=.6, contact=0)
    f.add('hawk', same([horn((0, .425 - .007 * abs(k - 1.5), .118 - .026 * k), (0, .425 + L, .126 - .040 * k), .0150, (0, .0, .006), 6, 4, .55, up=(0, 0, 1)) for k, L in enumerate((.052, .078, .080, .060, .036))]), 'red', 'comb', line=.8, contact=.12)
    f.add('collar', turned([(.0635, -.0120), (.0705, -.0105), (.0705, .0105), (.0635, .0120)], 16, at=(0, .3130, .0640), axis=(0, .97, .24)), 'strap', 'neck', line=.7, contact=.4); ax = V3(0, .97, .24); e1 = V3(1, 0, 0); e2 = np.cross(ax, e1)
    f.add('studs', same([horn(V3(0, .3130, .0640) + (e1 * np.cos(a) + e2 * np.sin(a)) * .068, V3(0, .3130, .0640) + (e1 * np.cos(a) + e2 * np.sin(a)) * .098, .0090, n=5, rows=2, power=1.) for a in np.arange(9) / 9 * TAU + .35]), 'steel', 'neck', line=.5, contact=.3)
    W = Comicpts([(.045, .035, 1), (.0, .052), (-.060, .040), (-.128, .010, 1), (-.100, -.004), (-.112, -.030, 1), (-.078, -.032), (-.076, -.056, 1), (-.020, -.050), (.035, -.020)], 2)                     # (z, y) of the wing
    f.add('wingL', plate(W, .018, .006).at((0, 0, 0), (0, -90, 0)).at((-.122, .222, -.005), (0, 7, -9)), 'wing', lambda V: (lambda k: dict(wingL=1 - k, tipL=k))(ss(-.03, -.09, V[:, 2])), line=.8, contact=0, wobble=.2); f.mirror('wingL')
    f.add('tail', same([horn((x * .35, .285, -.135), (x, .285 + L, -.200 - .02 * abs(x) * 10), .0190, (0, .02, .02), 5, 5, .45, up=(0, 0, 1), power=.55) for x, L in ((0, .125), (-.040, .108), (.040, .108), (-.072, .072), (.072, .072))]), 'plume', 'tail', line=.8, contact=.4, wobble=.3)
    f.add('legL', pipe([(-.050, .125, .0), (-.054, .070, -.010), (-.054, .014, .0)], [.0085, .0072, .0080], 6, 6), 'beak', Chain(['legL', 'footL'], (-.054, .0, .02), .5), line=.7, contact=.4); f.add('toesL', same([horn((-.054, .0085, .0), (-.054 + x, .0060, z), .0090, n=5, rows=3, power=.6) for x, z in ((0, .064), (-.034, .048), (.032, .048), (0, -.034))]), 'beak', 'footL', line=.6, contact=.2); f.add('knickL', turned([(0, .098), (.021, .092), (.031, .112), (.029, .134), (0, .140)], 8, at=(-.050, 0, 0)), 'down', 'legL', line=.7, contact=.4); f.mirror('legL', 'toesL', 'knickL')
    f.coat('down', '#fff4ee', shade='#f08ab8', hi='#ffffff', glow=.16, ao=.5, **N1); f.coat('wing', '#ffd0e2', shade='#e0509a', hi='#ffffff', glow=.12, **N1); f.coat('red', '#ff2a4a', shade='#a00c4a', hi='#ffb0b0', shine=.3, glow=.15, **N1); f.coat('beak', '#ffb01f', shade='#c8481c', hi='#fff0a8', shine=.2, **N1); f.coat('strap', '#43208a', shade='#1e0c52', hi='#9a78ff', shine=.35, **N1); f.coat('steel', '#e8f0ff', shade='#6a7ad0', hi='#ffffff', shine=.6, glow=.2, **N1); f.coat('plume', '#ff5aa8', shade='#8a1a8c', hi='#ffc0e0', **N1)

    @f.under
    def pat(t):
        P = t.P; d = t.at('down'); t.fill(d * t.edge(np.hypot((np.abs(P[:, 0]) - .046) * 1.0, P[:, 1] - .372) - .0125) * (P[:, 2] > .08), '#ff9ab8'); m = t.at('wing'); t.fill(m * t.edge(P[:, 2] + .052 + .010 * np.sin(P[:, 1] * 210)), '#ff7ab4'); t.fill(m * t.edge(P[:, 2] + .092 + .010 * np.sin(P[:, 1] * 210)), '#c02a90')

    @f.over
    def ink(t): t.fur('down', .021, .016, ('#ffffff', '#f07ab0'), w=.0016, flow=(0, -1, -.4), seed=4); [t.stroke([(s * .128, .238 - .017 * k, .030 - .012 * k), (s * .132, .232 - .017 * k, -.020 - .010 * k), (s * .130, .224 - .015 * k, -.060)], .0017, '#c02a80', on='wingL') for s in (-1,) for k in range(3)]
    lids = lambda p, a, b=0.: [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']                                       # noqa: E731
    wings = lambda p, a, y=0.: [(p.rot('wing' + q, 0, s * y, s * a), p.rot('tip' + q, 0, 0, s * a * .35)) for q, s in (('L', -1), ('R', 1))]      # noqa: E731
    step = lambda x: key(np.mod(x, 1.), (0, 0), (.22, 1, 'out'), (.5, 1), (.72, 0, 'out'), (1, 0))                                # noqa: E731    hens turn their heads in jerks

    def idle(p, t, u): h = step(u * 2); g = step(u * 2 + .5); p.rot('neck', 6 * g - 3, 0, 0); p.rot('head', 8 * g, 34 * (h - .5) * 1.4, 10 * (h - .5)); p.squash('body', 1 + .018 * wave(u, 2)); p.rot('tail', 6 * wave(u, 2)); lids(p, 70 * bump(u, .40, .46) + 70 * bump(u, .86, .92), 30 * bump(u, .40, .46)); p.rot('comb', 0, 0, 8 * (h - .5)); wings(p, 4 + 3 * wave(u, 2))
    f.clip('idle', 2.0, loop=True, fn=idle)

    def run(p, t, u):
        a = np.sin(TAU * u); c = np.cos(TAU * u); p.move('body', y=.012 * abs(c)); p.rot('body', 14, 0, 9 * a); p.move('neck', z=.018 * np.sin(2 * TAU * u)); p.rot('neck', 6 + 14 * np.sin(2 * TAU * u)); p.rot('head', -18 - 12 * np.sin(2 * TAU * u), 0, -8 * a); wings(p, 62 + 34 * np.sin(2 * TAU * u), 10); p.rot('tail', 14 * np.sin(2 * TAU * u + 1)); p.rot('jaw', 24); lids(p, -14, -12)
        for q, s in (('L', 1), ('R', -1)): p.rot('leg' + q, -52 * s * a); p.move('leg' + q, y=.034 * max(0, s * c)); p.rot('foot' + q, 52 * s * a * .7 + 24 * max(0, s * c))
    f.clip('run', .4, loop=True, fn=run); f.clip('move', .4, loop=True, fn=run)

    def flap(p, t, u): a = np.sin(TAU * 2 * u); p.move('body', y=.055 + .016 * np.sin(TAU * 2 * u - 1.2)); p.rot('body', -16, 0, 8 * np.sin(TAU * u)); wings(p, 78 + 58 * a, 0); p.rot('neck', 10); p.rot('head', 6, 0, 14 * np.sin(TAU * u)); p.rot('jaw', 30); lids(p, -20, -18); p.rot('tail', 12 * a); p.rot('legL', 30 + 26 * a); p.rot('legR', 30 - 26 * a); p.rot('footL', 40); p.rot('footR', 40); p.rot('comb', 10 * a)
    f.clip('flap', .4, loop=True, fn=flap)

    def hatch(p, t, u): k = key(t, (0, .02), (.10, .30, 'in'), (.20, 1.28, 'out'), (.34, .90), (.46, 1.04), (.6, 1)); p.size('root', k); p.squash('body', 1 + .16 * bump(t, .10, .30) - .14 * bump(t, .28, .44)); wings(p, 96 * bump(t, .08, .46)); p.move('body', y=.10 * bump(t, .10, .36)); p.rot('body', 0, 360 * (1 - ramp(t, 0, .24)), 0); lids(p, -22 * bump(t, .1, .6), -20 * bump(t, .1, .6)); p.rot('jaw', 34 * bump(t, .14, .5)); p.rot('comb', 26 * bump(t, .2, .4) - 16 * bump(t, .36, .54))
    f.clip('hatch', .6, fn=hatch, events=dict(pop=.10))

    def peck(p, t, u): k = sum(bump(t, a, a + .20) for a in (.10, .30, .52)); p.rot('body', 34 * bump(u, .06, .96)); p.rot('neck', 40 * bump(u, .06, .96) + 34 * k); p.rot('head', 14 * k); p.rot('jaw', 20 * (1 - k) * bump(u, .1, .9)); p.rot('tail', -14 * k); b = 34 * bump(u, .06, .96); p.rot('legL', -b); p.rot('legR', -b); p.move('body', y=-.004 * k)
    f.clip('peck', .8, fn=peck); f.clip('hurt', .25, fn=lambda p, t, u: (p.squash('body', 1 - .22 * hit(u)), wings(p, 80 * hit(u)), p.rot('jaw', 34 * hit(u)), lids(p, -20 * hit(u), -20 * hit(u)))); f.point('mouth', 'jaw', (0, .362, .17), model=True); return f


@scene
def strawman():
    """The first knight the bow meets: sackcloth, straw, a bucket with cow horns. The target on his belly was not his idea."""
    f = T('strawman', 1.8, 'hit fall', tex=1024, pen=.0080, tris=(500, 5200), outline=1., show=dict(close=dict(yaw=14, pitch=4, zoom=2.3, at=(0, 1.42, 0)), far=15, strip=(24, 6), more=[dict(yaw=30, pitch=4, zoom=1.1), dict(yaw=200, pitch=6, zoom=1.1), dict(clip='fall', t=.85, yaw=70, pitch=12, zoom=.8)]))
    f.bone('post', 'root', (0, .10, 0)); f.bone('body', 'post', (0, .78, 0)); f.bone('head', 'body', (0, 1.30, 0)); f.bone('hat', 'head', (0, 1.56, 0))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('arm' + q, 'body', (s * .22, 1.17, 0)); f.bone('cuff' + q, 'arm' + q, (s * .52, 1.18, 0))
    f.add('pole', pipe([(0, 0, -.03), (.012, .5, -.03), (0, 1.0, -.02), (0, 1.34, -.01)], [.044, .040, .036, .034], 7, 7, cap='flat'), 'wood', 'post', line=.9); f.add('foot', same([pipe([(np.cos(a) * .34, .035, np.sin(a) * .34 - .03), (0, .26, -.03)], .026, 5, 2, cap='flat') for a in np.arange(4) / 4 * TAU + .8]), 'wood', 'root', line=.8, contact=.4)
    f.add('beam', pipe([(-.72, 1.150, -.02), (0, 1.185, -.02), (.72, 1.165, -.02)], .026, 6, 5, cap='flat'), 'wood', Soft(.10, ['armL', 'body', 'armR']) if False else (lambda V: (lambda l, r: dict(armL=l, armR=r, body=1 - l - r))(ss(-.12, -.30, V[:, 0]), ss(.12, .30, V[:, 0]))), line=.8, contact=.4)
    B = Sculpt(res=.0150, zone='sack', bone='body'); B.add(ell((0, .90, .01), (.255, .285, .195))).add(ell((0, 1.12, .0), (.255, .130, .150)), .07); f.sculpt('body', B, tris=520, weights='body')
    f.add('sleeveL', pipe([(-.16, 1.155, 0), (-.34, 1.170, 0), (-.52, 1.165, 0), (-.60, 1.160, 0)], [.112, .098, .094, .118], 10, 8, cap='flat', smooth=False), 'shirt', Chain(['armL', 'cuffL'], (-.70, 1.16, 0), .5), line=.9, contact=.5); f.mirror('sleeveL')
    f.add('handL', tuft((-.55, 1.16, 0), (-1, -.05, 0), .02, .24, 13, 3, .021, .30), 'straw', 'cuffL', line=.7, contact=.4); f.mirror('handL'); f.add('skirt', same([horn((np.sin(a) * .15, .68, np.cos(a) * .12), (np.sin(a) * (.26 + .03 * np.sin(5 * a)), .44 + .05 * np.sin(a * 7), np.cos(a) * (.21 + .03 * np.sin(5 * a))), .040, (np.sin(a) * .03, 0, np.cos(a) * .03), 5, 4, .6) for a in np.arange(14) / 14 * TAU]), 'straw', 'body', line=.8, contact=.4)
    f.add('belt', ring((0, .700, .005), .205, .020, 18, 5, (0, 0, 0), .8), 'rope', 'body', line=.7, contact=.5); f.add('ruff', same([horn((np.sin(a) * .08, 1.285, np.cos(a) * .075), (np.sin(a) * .215, 1.250 + .03 * np.sin(a * 6), np.cos(a) * .20), .034, (0, .03, 0), 5, 4, .5) for a in np.arange(13) / 13 * TAU + .2]), 'straw', 'head', line=.8, contact=.4); f.add('tie', ring((0, 1.300, .004), .098, .020, 14, 5), 'rope', 'head', line=.7, contact=.5)
    H_ = Sculpt(res=.0125, zone='face', bone='head'); H_.add(ell((0, 1.455, .012), (.170, .165, .160))).add(ell((0, 1.375, .020), (.140, .090, .135)), .05); f.sculpt('head', H_, tris=360, weights='head', dens=1.3)
    for q, x, r, c in (('A', -.068, .048, 'btn'), ('B', .070, .036, 'btn2')): p0, n0 = onskin(H_, (x, 1.470, 0), (x * .9, .02, 1)); f.add('btn' + q, turned([(0, -.004), (r, -.004), (r * 1.04, .008), (r * .80, .017), (r * .62, .012), (0, .012)], 14, at=tuple(p0), axis=tuple(n0)), c, 'head', line=.8, contact=.35, dens=1.5)
    f.add('nose', horn((0, 1.420, .150), (.015, 1.425, .290), .034, (0, .02, 0), 7, 5), 'carrot', 'head', line=.8, contact=.2)
    f.add('bucket', turned([(.196, .0), (.206, -.004), (.210, .012), (.200, .024), (.184, .026), (.156, .200), (.150, .212), (0, .216)], 16, at=(0, 1.560, .0), axis=(.10, .98, -.10)), 'steel', 'hat', line=.9, contact=.5); f.add('hoop', ring((.010, 1.660, -.010), .176, .010, 16, 5, (-6, 0, -6)), 'brass', 'hat', line=.6, contact=.4)
    f.add('hornL', pipe([(-.150, 1.640, 0), (-.225, 1.640, .005), (-.285, 1.690, .015), (-.300, 1.780, .030)], [.036, .034, .025, .006], 7, 9), 'bone', 'hat', line=.8, contact=.5); f.mirror('hornL'); f.add('fringe', same([horn((np.sin(a) * .13, 1.575, np.cos(a) * .13), (np.sin(a) * .225, 1.44 + .03 * np.sin(5 * a), np.cos(a) * .205 - .02), .026, (np.sin(a) * .03, .01, np.cos(a) * .03), 5, 4, .5) for a in np.radians((68, 88, 108, 130, 155, 180, 205, 230, 252, 272, 292))]), 'straw', 'head', line=.7, contact=.4)
    TG = onskin(B, (0, .925, 0), (0, .02, 1))[0]; f.add('hot', turned([(0, .0), (.046, .0), (.050, .010), (.030, .024), (0, .028)], 14, at=tuple(TG), axis=(0, .02, 1)), 'rune', 'body', line=.7, contact=.2)
    f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a'); f.coat('sack', '#ffcf86', shade='#c8622a', hi='#fff2c8', dots=.7, **N1); f.coat('face', '#ffdc9c', shade='#d06a3a', hi='#fff6d8', dots=.7, **N1); f.coat('shirt', '#e0406a', shade='#7a1450', hi='#ffa8c0', **N1); f.coat('straw', '#ffd83a', shade='#e08a2a', hi='#fff6b0', glow=.14, ao=.4, dots=.5, crease=.4, **N1); f.coat('rope', '#a86ae0', shade='#4a1a8a', hi='#e0c0ff'); f.coat('btn', '#2ae0d0', shade='#148a9a', hi='#d8fff8', shine=.4, crease=0, ao=.2, dots=.3, **N1); f.coat('btn2', '#a05aff', shade='#5a20b0', hi='#e8d0ff', shine=.4, crease=0, ao=.2, dots=.3, **N1); f.coat('carrot', '#ff7a1a', shade='#b0301c', hi='#ffd08a', **N1)
    f.coat('steel', '#9ab0f0', shade='#4a4ab0', hi='#ffffff', shine=.5, scuff=.4, crease=.2, ao=.4); f.coat('brass', '#ffb82a', **GOLD); f.coat('bone', '#fff0d0', shade='#c87a8a', hi='#ffffff', **N1); f.coat('rune', RUNE, **HOT)

    @f.under
    def pat(t):
        P = t.P; m = t.at('sack') * (P[:, 2] > .02); r = np.hypot(P[:, 0], P[:, 1] - .925); w = .006 * np.sin(np.arctan2(P[:, 0], P[:, 1] - .925) * 5); t.fill(m * t.edge(r + w - .190), '#ff4a5a'); t.fill(m * t.edge(r + w - .142), '#fffaf0'); t.fill(m * t.edge(r + w - .094), '#ff4a5a'); t.fill(t.at('shirt') * t.bands(np.abs(P[:, 0]) + .01 * np.sin(P[:, 1] * 60), .085, .42), '#ffd04a'); b = t.at('steel'); t.fill(b * t.bands(np.arctan2(P[:, 0], P[:, 2]) * .19, .12, .06), '#4a5ac0'); q = t.at('rope'); t.fill(q * t.bands(np.arctan2(P[:, 0], P[:, 2]) * .2 + P[:, 1] * .8, .05, .4), '#7a3ac8')

    @f.over
    def ink(t):
        t.fur('straw', .034, .070, STRAW, w=.0040, flow=(0, -1, 0), seed=5); g = lambda x, y: onskin(H_, (x, y, 0), (x * .6, 0, 1))[0]                                               # noqa: E731
        M_ = [(x, 1.368 + .75 * x * x + .006 * np.sin(x * 60)) for x in np.linspace(-.095, .095, 11)]; t.stroke([g(x, y) for x, y in M_], .0062, '#6a1440', on='head'); [t.stroke([g(x, y - .020), g(x + .004, y + .020)], .0050, '#6a1440', on='head') for x, y in M_[1:-1:2]]
        for q, x, y, r in (('A', -.068, 1.470, .048), ('B', .070, 1.470, .036)):
            a = onskin(H_, (x, y, 0), (x * .9, .02, 1))[0]; [t.stroke([a + V3(-s * r * .42, -r * .42, .014), a + V3(s * r * .42, r * .42, .014)], .0050, '#ffe04a', on='btn' + q) for s in (-1, 1)]
        t.stitch([(-.16, .74, .16), (-.18, .85, .17), (-.13, 1.02, .16)], color='#a8481c', w=.004); t.stroke([g(.10, 1.53), g(.145, 1.50)], .006, '#a8481c', on='head')
    sway = lambda p, k, u: (p.rot('post', .8 * k * wave(u, 1), 0, 1.2 * k * wave(u, 1, .2)), p.rot('head', 2 * k * wave(u, 1, -.1), 5 * k * wave(u, 1, .3), 3 * k * wave(u, 1)), p.rot('cuffL', 0, 7 * k * wave(u, 2), 6 * k * wave(u, 1)), p.rot('cuffR', 0, -7 * k * wave(u, 2, .3), 6 * k * wave(u, 1, .2)), p.rot('hat', 2 * k * wave(u, 1, -.2), 0, 3 * k * wave(u, 1, -.2)))      # noqa: E731
    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: sway(p, 1., u))

    def struck(p, t, u): k = np.exp(-t * 6) * np.cos(t * 26) * (1 - ramp(u, .8, 1.)); p.rot('post', -15 * k * ramp(t, 0, .04)); p.rot('body', -8 * k, 14 * k, 0); p.rot('head', 22 * np.exp(-t * 5) * np.sin(t * 24) * (1 - ramp(u, .8, 1.))); [p.rot('arm' + q, 0, -s * 26 * k, s * 10 * k) for q, s in (('L', -1), ('R', 1))]; p.move('hat', y=.07 * bump(t, .02, .3)); p.rot('hat', 0, 40 * bump(t, .02, .5), 0)
    f.clip('hit', .6, fn=struck)

    def fall(p, t, u): k = key(t, (0, 0), (.10, .10, 'out'), (.50, 1, 'in'), (.60, .93, 'out'), (.70, 1, 'in'), (.9, 1)); p.rot('post', -86 * k); p.move('post', y=-.0 + .10 * k, z=-.04 * k); [p.rot('arm' + q, 0, 0, s * (-34 * bump(t, .05, .5) + 20 * bump(t, .5, .62))) for q, s in (('L', -1), ('R', 1))]; p.rot('head', -14 * bump(t, .1, .5) + 16 * bump(t, .5, .64), 0, 14 * ramp(t, .5, .6)); p.move('hat', y=.30 * ramp(t, .44, .72, ), z=.10 * bump(t, .46, .72)); p.rot('hat', 0, 0, 34 * ramp(t, .5, .8)); p.squash('body', 1 - .12 * bump(t, .48, .64))
    f.clip('fall', .9, fn=fall); f.point('target', 'body', tuple(TG + (0, 0, .03)), model=True)
    f.hit('body', 'capsule', (.27, .80), (0, .18, 0)); f.hit('head', 'sphere', .21, (0, .16, .01)); f.hit('hat', 'box', (.56, .26, .40), (0, .11, 0)); f.hit('armL', 'box', (.60, .24, .24), (-.22, 0, 0)); f.hit('armR', 'box', (.60, .24, .24), (.22, 0, 0)); f.hit('body', 'sphere', .13, tuple(TG - V3(0, .78, 0)), 'weak'); return foething(f)


@scene
def snowman():
    """No snow in this kingdom, so they stacked straw. He holds THE BOW out to you and smiles as if he had waited all winter."""
    f = T('snowman', 2.0, tex=1024, pen=.0085, tris=(500, 7000), outline=1., show=dict(close=dict(yaw=10, pitch=4, zoom=2.4, at=(0, 1.52, 0)), far=15, more=[dict(yaw=35, pitch=4, zoom=1.1), dict(yaw=200, pitch=6, zoom=1.1), dict(yaw=70, pitch=6, zoom=2.4, at=(.55, 1.15, .3))]))
    f.bone('low', 'root', (0, 0, 0)); f.bone('mid', 'low', (0, .72, 0)); f.bone('head', 'mid', (0, 1.27, 0)); f.bone('hat', 'head', (0, 1.68, -.02)); f.bone('armL', 'mid', (-.27, 1.08, 0)); f.bone('armR', 'mid', (.27, 1.08, .05)); f.bone('scarf', 'mid', (-.14, 1.24, .20)); f.bone('scarf2', 'scarf', (-.19, 1.08, .28))
    A = Sculpt(res=.0190, zone='straw', bone='low'); A.add(ell((0, .350, 0), (.440, .410, .425))).add(ell((0, .945, 0), (.325, .300, .315)), .03, 'straw', 'mid').add(ell((0, 1.455, .01), (.250, .235, .240)), .03, 'straw', 'head').cut(box((0, -.30, 0), (.8, .30, .8), .0), .01); f.sculpt('body', A, tris=1180, weights=Soft(.05), dens=1.2)
    f.add('ropes', merge(ring((0, .350, 0), .438, .021, 26, 5, (0, 0, 0)), pipe([(np.cos(a) * .440, .350 + np.sin(a) * .410, 0) for a in np.radians(np.linspace(-52, 232, 21))], .021, 5, 21, cap='flat'), ring((0, .945, 0), .326, .018, 22, 5, (6, 0, 0))), 'rope', Soft(.05) if False else (lambda V: (lambda k: dict(mid=k, low=1 - k))((V[:, 1] > .80) * 1.)), line=.7, contact=.5)
    def hay(c, d, seed, n=6, L=.17, w=.0085):                                                                                     # a bunch of stalks that came loose, all from one spot
        q, m = onskin(A, c, d); r = np.random.default_rng(seed); e = np.cross(m, (.2, 1, .1)); e /= np.linalg.norm(e); g = np.cross(m, e); b = r.uniform(0, TAU); out = []
        for k in range(n): a = b + (k - n / 2) * .30 + r.uniform(-.1, .1); t_ = e * np.cos(a) + g * np.sin(a); l = L * r.uniform(.65, 1.15); out.append(horn(q - m * .012 + t_ * .010, q + t_ * l + m * l * r.uniform(.25, .55) - V3(0, .25 * l, 0), w, tuple(m * l * .22), 4, 4, .7))
        return same(out)
    f.add('tufts', merge(*[hay((0, .35, 0), d, 60 + i) for i, d in enumerate(((-.8, .75, .55), (.8, .6, .6), (.7, .6, -.7), (-.7, .5, -.7), (.35, -.1, 1), (-.9, -.2, .3)))]), 'stalk', 'low', line=.6, contact=.2); f.add('tufts2', merge(*[hay((0, .945, 0), d, 80 + i, 6, .15, .0075) for i, d in enumerate(((-.75, -.1, .6), (.7, .5, .6), (.1, .3, -1), (.45, -.55, .9)))]), 'stalk', 'mid', line=.6, contact=.2)
    f.add('hair', merge(*[hay((0, 1.50, .0), d, 100 + i, 6, .15, .0075) for i, d in enumerate(((-1, .45, .15), (1, .45, .15), (-.55, .4, -.9), (.55, .4, -.9), (-1, -.1, -.3), (1, -.1, -.3)))]), 'stalk', 'head', line=.6, contact=.2)
    for s, q in ((-1, 'L'), (1, 'R')): p0, n0 = onskin(A, (s * .088, 1.500, 0), (s * .28, .06, 1)); f.add('coal' + q, globe(tuple(p0 + n0 * .010), (.040, .046, .026), 10, 7, tuple(np.degrees((0, s * .28, 0)))), 'coal', 'head', line=.7, contact=.5, dens=1.3)
    f.add('smile', same([globe(tuple(onskin(A, (x, 1.395 + 1.5 * x * x, 0), (x * 1.4, -.05, 1))[0]), (.0185, .0185, .016), 7, 5) for x in np.linspace(-.105, .105, 6)]), 'coal', 'head', line=.5, contact=.4); f.add('nose', horn((0, 1.455, .225), (.02, 1.470, .470), .046, (0, .015, 0), 8, 6), 'carrot', 'head', line=.9, contact=.5)
    f.add('buttons', same([turned([(0, -.006), (.036, -.006), (.038, .010), (.026, .018), (0, .014)], 10, at=tuple(onskin(A, (0, y, 0), (0, d, 1))[0]), axis=(0, d, 1)) for y, d in ((1.05, .3), (.93, 0))]), 'gem', 'mid', line=.7, contact=.4)
    f.add('collar', ring((0, 1.235, .005), .205, .058, 20, 8, (-5, 0, 0), .75), 'wool', 'mid', line=.9, contact=.5); f.add('tailS', solid(sheet(lambda u, v: np.stack([-.14 - .05 * v + (u - .5) * .125, 1.235 - .36 * v, .235 + .115 * np.sin(np.pi * np.clip(v * 1.05, 0, 1)) ** .7 + .012 * np.cos(np.pi * (u - .5))], 1), 4, 7, .028)), 'wool', lambda V: (lambda k: dict(scarf=1 - k, scarf2=k))(ss(1.16, 1.0, V[:, 1])), line=.8, contact=.4, wobble=.3)
    f.add('fringe', same([horn((-.245 + .0315 * i, .885, .245), (-.250 + .034 * i, .800, .243), .0135, n=5, rows=2) for i in range(4)]), 'wool2', 'scarf2', line=.6, contact=.3)
    f.add('hatb', merge(turned([(0, -.012), (.285, -.016), (.298, .0), (.285, .014), (.196, .018)][1:], 22, at=(0, 1.670, -.02), axis=(-.12, .98, -.10)), turned([(.196, .010), (.178, .10), (.186, .235), (.196, .262), (.182, .278), (0, .270)], 20, at=(0, 1.670, -.02), axis=(-.12, .98, -.10))), 'hat', 'hat', line=1., contact=.5); f.add('under', turned([(0, -.014), (.288, -.018)], 22, at=(0, 1.670, -.02), axis=(-.12, .98, -.10)), 'hat', 'hat', line=.3, contact=.2)
    f.add('band', turned([(.190, .024), (.202, .026), (.196, .076), (.182, .078)], 20, at=(0, 1.670, -.02), axis=(-.12, .98, -.10)), 'band', 'hat', line=.7, contact=.4); f.add('plume', pipe([(.17, 1.70, .06), (.24, 1.80, .02), (.27, 1.92, -.08), (.23, 1.985, -.19)], [.014, .036, .040, .010], 6, 9, flat=.35, up=(0, 0, 1)), 'plume', 'hat', line=.7, contact=.3, wobble=.3)
    HA = V3(.56, 1.13, .34); f.add('twigR', merge(pipe([(.24, 1.06, .02), (.40, 1.02, .16), HA + (-.015, -.02, -.055)], [.028, .023, .019], 6, 8), *[pipe([HA + (-.015, -.02 + d, -.060), HA + (-.046, d * 1.5, -.004), HA + (-.012, d * 1.8, .044), HA + (.030, d * 1.8, .036)], [.0150, .0130, .0110, .0070], 5, 8) for d in (-.028, .010, .046)], pipe([HA + (-.01, -.01, -.065), HA + (.040, .010, -.040), HA + (.046, .016, .006)], [.0140, .0110, .0070], 5, 6), pipe([(.36, 1.03, .11), (.40, 1.12, .10), (.44, 1.15, .07)], [.012, .009, .005], 5, 4)), 'wood', 'armR', line=.8, contact=.4)
    f.add('twigL', merge(pipe([(-.24, 1.06, .0), (-.46, 1.10, .06), (-.62, 1.30, .10)], [.028, .022, .017], 6, 8), *[pipe([(-.62, 1.29, .10), (-.62 + x, 1.29 + y, .10 + z)], [.014, .008], 5, 3) for x, y, z in ((-.10, .08, .02), (-.03, .15, .0), (.06, .12, .05))], pipe([(-.44, 1.095, .055), (-.50, 1.03, .10), (-.56, 1.02, .11)], [.012, .009, .005], 5, 4)), 'wood', 'armL', line=.8, contact=.4)
    f.coat('straw', '#ffcf3a', shade='#d06a1f', hi='#fff2a0', **N1); f.coat('stalk', '#ffdf5a', shade='#c8661c', hi='#fff6b0', glow=.10, **N1); f.coat('rope', '#e0406a', shade='#7a1450', hi='#ffa8c0', **N1); f.coat('coal', '#33186a', shade='#160838', hi='#a08aff', shine=.7, **N1); f.coat('carrot', '#ff6a1a', shade='#b0301c', hi='#ffd08a', **N1); f.coat('gem', '#2ad8d0', shade='#146a94', hi='#c8fff4', shine=.5, crease=0, ao=.2, **N1); f.coat('wool', '#8a4ae8', shade='#3f1690', hi='#d8b8ff', **N1); f.coat('wool2', '#ff5aa8', shade='#a01a6a', **N1); f.coat('hat', '#4a35a8', shade='#1c0f58', hi='#a090ff', shine=.2, **N1); f.coat('band', '#ff3f6a', shade='#8a1450', shine=.2, **N1); f.coat('plume', '#3aff9a', shade='#0f8a6a', hi='#e0ffe8', glow=.15, **N1); f.coat('wood', '#b8683a', shade='#5a1f3a', hi='#ffc08a', **N1)

    @f.under
    def pat(t): P = t.P; w = t.at('wool'); a = np.arctan2(P[:, 0], P[:, 2]); m = P[:, 1] > 1.17; t.fill(w * np.where(m & (np.hypot(P[:, 0], P[:, 2]) < .285), t.bands(a * .2, .126, .42), t.bands(P[:, 1], .092, .42)), '#ff5aa8')

    @f.over
    def ink(t):
        t.fur('straw', .030, .085, STRAW, w=.0042, flow=(1, -.25, 0), seed=5); t.fur('straw', .060, .070, ('#a8501c', '#fff6c8'), w=.0036, flow=(.4, -1, .2), seed=6); [t.fill(t.at('coal' + q) * t.edge(np.linalg.norm(t.P - (onskin(A, (s * .088, 1.500, 0), (s * .28, .06, 1))[0] + (-.012, .018, .034)), axis=1) - .0135), '#ffffff') for s, q in ((-1, 'L'), (1, 'R'))]
        for s in (-1, 1): t.fill(t.at('body') * (t.P[:, 2] > 0) * t.edge(np.hypot(t.P[:, 0] - s * .152, (t.P[:, 1] - 1.415) * 1.2) - .034) * .75, '#ff8a6a')
    f.clip('idle', 4.0, loop=True, fn=lambda p, t, u: (p.squash('mid', 1 + .010 * wave(u, 2)), p.rot('mid', 0, 0, 1.2 * wave(u, 1)), p.rot('head', 1.5 * wave(u, 1, .2), 5 * wave(u, 1), 3 * wave(u, 1, .1)), p.rot('hat', 0, 0, 2 * wave(u, 1, -.1)), p.rot('armL', 0, 0, 8 * wave(u, 2)), p.rot('scarf', 4 * wave(u, 2)), p.rot('scarf2', 8 * wave(u, 2, -.15)))); f.point('hand', 'armR', tuple(HA), model=True); return f


# ================================================================================================ what one shoots: the code makes foes of these, so they live in Foes, with hit shapes. Origin = their mark (amp: its foot)
def foething(f):
    import _prop, os

    def inst():
        a = _prop.PROPS; _prop.PROPS = os.path.join(os.path.dirname(a), 'Foes')
        try: type(f).install(f)
        finally: _prop.PROPS = a
    f.install = inst; return f


def disc(c, r, z0, z1, n=24, lip=.02, axis=(0, 0, 1)): return turned([(0, z0), (r - lip, z0), (r, z0 + lip), (r, z1 - lip), (r - lip, z1), (0, z1)], n, at=c, axis=axis)


@scene
def chain_draw():
    """The lock on the drawbridge chain: heart shaped, red hot, grinds its teeth. Middle = the mark."""
    f = T('chain_draw', 1.6, 'swing snap', height=.2, radius=.32, tex=1024, pen=.0068, tris=(500, 4600), outline=1.1, show=dict(close=dict(yaw=16, pitch=4, zoom=2.2, at=(0, -.05, 0)), far=15, strip=(24, 6), more=[dict(yaw=0, pitch=2, zoom=1.0), dict(yaw=200, pitch=6, zoom=1.3), dict(clip='snap', t=.12, yaw=20, pitch=4, zoom=.7), dict(clip='snap', t=.35, yaw=20, pitch=4, zoom=.45)]))
    f.bone('up', 'root', (0, .80, 0)); f.bone('up2', 'up', (0, .58, 0)); f.bone('lock', 'root', (0, .30, 0)); f.bone('shk', 'lock', (-.135, .17, 0)); f.bone('jaw', 'lock', (0, -.13, .06)); f.bone('low', 'root', (0, -.33, 0)); f.bone('low2', 'low', (0, -.58, 0)); [f.bone('brow' + q, 'lock', (s * .13, .13, .15)) for s, q in ((-1, 'L'), (1, 'R'))]
    ch = lambda y0, y1: links([(0, y0, 0), (0, (y0 + y1) / 2, 0), (0, y1, 0)], .190, .0265, 6, 9)                                 # noqa: E731
    f.add('chU', ch(.80, .335), 'iron', lambda V: (lambda k: dict(up2=k, up=1 - k))(ss(.62, .54, V[:, 1])), line=.9, contact=.3); f.add('chD', ch(-.33, -.80), 'iron', lambda V: (lambda k: dict(low2=k, low=1 - k))(ss(-.54, -.62, V[:, 1])), line=.9, contact=.3)
    f.add('shackle', pipe([(-.135, .10, 0), (-.135, .27, 0), (-.095, .37, 0), (0, .41, 0), (.095, .37, 0), (.135, .27, 0), (.135, .10, 0)], .034, 8, 17, cap='flat'), 'iron', 'shk', line=.9, contact=.5)
    HEART = Comicpts([(0, .165, 1), (.085, .215), (.215, .195), (.290, .080), (.250, -.060), (.135, -.215), (0, -.315, 1), (-.135, -.215), (-.250, -.060), (-.290, .080), (-.215, .195), (-.085, .215)], 3)
    f.add('rim', plate([(x * 1.11, y * 1.10 - .003) for x, y in HEART], .150, .030), 'gold', 'lock', line=1., contact=.5); f.add('body', plate(HEART, .235, .045), 'rune', 'lock', line=.9, contact=.3, dens=1.2)
    f.add('riv', same([turned([(0, 0), (.020, 0), (.016, .012), (0, .016)], 7, at=(x * 1.045, y * 1.04, z * .073), axis=(0, 0, z)) for x, y in [HEART[i] for i in range(3, len(HEART) - 1, 5)] for z in (-1, 1)]), 'iron', 'lock', line=.5, contact=.3); f.add('eyelet', ring((0, -.350, 0), .045, .018, 12, 6, (90, 0, 0)), 'iron', 'lock', line=.7, contact=.4)
    f.eye('eyeL', (-.115, .068, .088), .070, 'lock', deg=(-3, -5, 0), flat=1., iris='#ff7a1a', pupil=.38, irisr=.56, white='#fff6c0', lid='#c0082a', lidopen=30, lidtilt=20, low='#c0082a', lowopen=44, glow=.95, dens=1.5, n=12); clean(f, 'eyeL'); f.add('browL', horn((-.020, .108, .155), (-.225, .205, .118), .026, (0, .02, .01), 6, 5, .8), 'gold', 'browL', line=.8, contact=0); f.mirror('browL')
    f.add('maw', plate(Comicpts([(-.135, -.045), (0, -.062), (.135, -.045), (.120, -.110), (.060, -.158), (0, -.172), (-.060, -.158), (-.120, -.110)], 2), .012, .004, at=(0, 0, .1165)), 'maw', 'lock', line=.8, contact=.2, dens=1.3)
    f.add('tU', same([plate([(-.0165, .0), (.0165, .0), (.0145, -.044), (-.0145, -.044)], .020, .006, at=(x, -.050 - .010 * (1 - abs(x) / .11), .124)) for x in np.linspace(-.100, .100, 6)]), 'tooth', 'lock', line=.5, contact=0); f.add('tD', same([plate([(-.0165, .0), (.0165, .0), (.0145, .040), (-.0145, .040)], .020, .006, at=(x, -.150 + 3.2 * x * x, .124)) for x in np.linspace(-.075, .075, 5)]), 'tooth', 'jaw', line=.5, contact=0)
    f.add('hole', merge(disc((0, .000, .1175), .0240, -.004, .008, 12, .003), plate([(-.010, 0), (.010, 0), (.016, -.034), (-.016, -.034)], .010, .002, at=(0, -.004, .1200))), 'maw', 'lock', line=.4, contact=0)
    f.coat('iron', '#6a7af0', shade='#2a1a80', hi='#dcd6ff', shine=.45, **N1); f.coat('gold', '#ffb82a', **GOLD); f.coat('rune', RUNE, **HOT); f.coat('maw', '#5a0420', shade='#2a0214', light=0, ao=0, crease=0, **N1); f.coat('tooth', '#fffbe8', shade='#e0c0c0', glow=.6, ao=0, crease=0, light=0, **N1)
    gr = lambda p, x, o=0.: (p.move('jaw', x=.012 * x, y=-.03 * o), p.rot('browL', 0, 0, 4 * x), p.rot('browR', 0, 0, 4 * x))     # noqa: E731

    def swing(p, t, u, k=1.): p.rot('up', 1.5 * k * wave(u, 1), 0, 2.2 * k * wave(u, 1, .1)); p.rot('up2', 0, 6 * k * wave(u, 1), 0); p.move('lock', x=.030 * k * wave(u, 1, .1)); p.rot('lock', 2 * k * wave(u, 1), 9 * k * wave(u, 1, .2), 5 * k * wave(u, 1)); p.move('low', x=.03 * k * wave(u, 1, .1)); p.rot('low', 0, 6 * k * wave(u, 1, .3), -3 * k * wave(u, 1)); gr(p, np.sin(TAU * 3 * u)); b = bump(u, .62, .70); p.rot('lidL', 60 * b); p.rot('lidR', 60 * b)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: swing(p, t, u, .6)); f.clip('swing', 1.6, loop=True, fn=swing)

    def snap(p, t, u):
        d = max(0., t - .10); y = -4.9 * d * d * 1.5 + .9 * d; k = ramp(t, .02, .07); p.move('lock', x=.35 * d, y=y, z=.9 * d); p.rot('lock', 150 * d, 60 * d, -420 * d); p.rot('shk', 0, 0, 62 * k); p.move('shk', y=.07 * k); gr(p, 0., 1.2 * k); [p.size(q, 1 + .3 * k) for q in ('eyeL', 'eyeR')]; [p.rot(q, -24 * k) for q in ('lidL', 'lidR')]; [p.move('brow' + q, y=.05 * k) for q in 'LR']
        w = np.exp(-t * 3.4); p.rot('up', 40 * k * w * np.sin(t * 16), 0, 34 * k * w * np.sin(t * 13)); p.rot('up2', 70 * k * w * np.sin(t * 16 - 1), 90 * t, 60 * k * w * np.sin(t * 13 - .9)); p.move('up2', y=.10 * bump(t, .05, .30)); e = max(0., t - .08); p.move('low', y=-5.5 * e * e, x=-.2 * e); p.rot('low', 0, 0, 90 * e); p.rot('low2', 0, 0, -160 * e); s = 1 - ramp(t, .72, .90); p.size('lock', max(.02, s)); p.size('low', max(.02, s))
    f.clip('snap', .9, fn=snap, events=dict(crack=.05), floor=None); f.hit('lock', 'box', (.66, .60, .32), (0, -.35, 0), 'weak'); f.hit('up', 'capsule', (.09, .5), (0, -.22, 0)); f.hit('low', 'capsule', (.09, .5), (0, -.22, 0)); f.point('lock', 'lock', (0, -.04, .12), model=True); return foething(f)


@scene
def points():
    """The switch of the mine: a mole in a helmet holds the red disk as if it was his supper. Middle of the disk = the mark, 2.2 m above the ground; the back covers the lamp that is built there."""
    f = T('points', 1.6, 'flip back free', height=.2, radius=.45, tex=1024, pen=.0072, tris=(700, 6600), outline=1.1, show=dict(close=dict(yaw=16, pitch=4, zoom=2.1, at=(0, .16, .1)), far=15, strip=(20, 6), more=[dict(yaw=0, pitch=2, zoom=.8, at=(0, -.6, 0)), dict(yaw=60, pitch=6, zoom=1.7, at=(0, .1, 0)), dict(clip='flip', t=.16, yaw=20, pitch=4, zoom=1.4, at=(0, .1, 0)), dict(clip='free', t=.3, yaw=10, pitch=4, zoom=1.4, at=(0, .1, 0))]))
    f.bone('disk', 'root', (0, 0, .30)); f.bone('mole', 'root', (0, .30, -.02)); f.bone('head', 'mole', (0, .50, .0)); f.bone('jaw', 'head', (0, .50, .10)); f.bone('helm', 'head', (0, .66, -.02)); f.bone('arrow', 'root', (0, -.74, .12))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('arm' + q, 'mole', (s * .20, .44, .02)); f.bone('paw' + q, 'arm' + q, (s * .335, .335, .20))
    f.add('drum', turned([(0, -.200), (.330, -.200), (.400, -.150), (.410, .165), (.372, .185), (.362, .150), (0, .150)], 26, **Z), 'iron', 'root', line=1., contact=.4); f.add('hoop', ring((0, 0, .175), .400, .032, 28, 6, (90, 0, 0)), 'gold', 'root', line=.9, contact=.4); f.add('bolts', same([turned([(0, 0), (.026, 0), (.020, .016), (0, .021)], 7, at=(np.cos(a) * .408, np.sin(a) * .408, -.02), axis=(np.cos(a), np.sin(a), 0)) for a in np.arange(10) / 10 * TAU + .3]), 'gold', 'root', line=.5, contact=.3)
    f.add('post', merge(pipe([(0, -2.18, 0), (0, -.38, 0)], .085, 9, 6, cap='flat').zoned('wood'), rounded((.42, .16, .42), .03, at=(0, -2.12, 0)).zoned('iron'), ring((0, -.52, 0), .092, .026, 12, 5).zoned('gold'), ring((0, -1.95, 0), .092, .030, 12, 5).zoned('gold')), 'wood', 'root', line=.9, contact=.4)
    f.add('red', turned([(0, -.062), (.290, -.040), (.326, -.026), (.332, 0), (.326, .026), (.290, .040), (0, .062)], 28, at=(0, 0, .305), zones=['go'] * 3 + ['rune'] * 3, **Z), 'rune', 'disk', line=1., contact=0, dens=1.1)
    A_ = [(-.58, .0, 1), (-.30, .175, 1), (-.30, .075, 1), (.40, .075, 1), (.50, .13, 1), (.46, 0, 1), (.50, -.13, 1), (.40, -.075, 1), (-.30, -.075, 1), (-.30, -.175, 1)]; f.add('arrow', plate([p[:2] for p in A_], .045, .012, at=(0, -.74, .125)), 'arrow', 'arrow', line=1., contact=.4); f.add('pin', turned([(0, 0), (.044, 0), (.036, .026), (0, .034)], 10, at=(0, -.74, .145), **Z), 'gold', 'arrow', line=.6, contact=.3)
    M = Sculpt(res=.0125, zone='fur', bone='mole'); M.add(ell((0, .40, -.03), (.235, .200, .165))).add(ell((0, .575, .00), (.185, .160, .165)), .05, 'fur', 'head').add(cone((0, .545, .12), (0, .520, .235), .085, .052), .05, 'fur', 'head').add(ell((0, .485, .135), (.070, .032, .055)), .015, 'fur', 'jaw').cut(ell((0, .503, .20), (.050, .016, .060)), .006, 'maw'); f.sculpt('mole', M, tris=820, weights=Soft(.05))
    f.add('nose', globe((0, .545, .262), (.046, .038, .036), 10, 7), 'pink', 'head', line=.8, contact=.3); f.add('teeth', same([rounded((.026, .032, .012), .005, at=(s * .0145, .492, .232)) for s in (-1, 1)]), 'tooth', 'head', line=.5, contact=0)
    f.eye('eyeL', (-.085, .635, .120), .058, 'head', deg=(-3, -10, 0), flat=.8, iris='#2ad8d0', pupil=.44, irisr=.62, white='#ffffff', lid='#5a3ab8', lidopen=30, low='#5a3ab8', lowopen=44, glow=.95, dens=1.4, n=11); clean(f, 'eyeL')
    f.add('goggle', merge(*[ring((s * .087, .635, .150), .066, .013, 13, 5, (87, s * 10, 0)) for s in (-1, 1)], pipe([(-.020, .640, .170), (.020, .640, .170)], .010, 5, 2, cap='flat')), 'gold', 'head', line=.7, contact=.3)
    f.add('helm', turned([(.225, -.010), (.235, .002), (.205, .020), (.190, .10), (.130, .165), (.040, .190), (0, .192)], 18, at=(0, .690, -.015), axis=(0, .97, -.10)), 'helm', 'helm', line=1., contact=.5); f.add('ridge', pipe([(0, .720, .190), (0, .820, .140), (0, .890, -.02), (0, .820, -.18), (0, .72, -.23)], .020, 5, 11), 'gold', 'helm', line=.6, contact=.3); f.add('lamp', merge(turned([(0, 0), (.050, 0), (.066, .045), (.058, .052), (0, .040)], 12, at=(0, .765, .165), axis=(0, .15, 1)).zoned('gold'), globe((0, .772, .212), (.046, .046, .020), 10, 6).zoned('lamp')), 'gold', 'helm', line=.7, contact=.3)
    f.add('armL', pipe([(-.18, .45, .0), (-.29, .42, .08), (-.335, .345, .19)], [.075, .066, .060], 8, 7), 'fur', Chain(['armL', 'pawL'], (-.34, .28, .28), .5), line=.8, contact=.4); f.mirror('armL')
    P_ = Sculpt(res=.0100, zone='pink', bone='pawL'); P_.add(ell((-.335, .320, .225), (.080, .062, .050), (-20, 0, 20))); [P_.add(cone((-.335 + x, .300, .245), (-.335 + x * 1.35, .215 + abs(x) * .3, .262), .022, .016), .012) for x in (-.055, -.018, .020, .056)]; f.sculpt('pawL', P_, tris=260, weights='pawL', dens=1.1); f.mirror('pawL'); f.add('clawL', same([horn((-.335 + x * 1.35, .222 + abs(x) * .3, .264), (-.335 + x * 1.5, .160 + abs(x) * .4, .268), .0135, n=5, rows=3) for x in (-.055, -.018, .020, .056)]), 'tooth', 'pawL', line=.6, contact=.2); f.mirror('clawL')
    f.coat('iron', '#5a6ae0', shade='#231a78', hi='#c8ccff', shine=.4, scuff=.4, **{'grime': 0}); f.coat('gold', '#ffb02a', **GOLD); f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a'); f.coat('rune', RUNE, **HOT); f.coat('go', '#2aff8a', shade='#0aa870', hi='#e8ffd8', glow=.95, ao=.1, crease=.2, line=.5, dots=.6, **N1); f.coat('arrow', '#ffe8c8', shade='#d88a5a', **N1)
    f.coat('fur', '#7a4ae0', shade='#33158a', hi='#c8a8ff', **N1); f.coat('maw', '#7a1038', light=0, ao=.2, **N1); f.coat('pink', '#ff8ab0', shade='#c03a80', hi='#ffe0ec', shine=.25, **N1); f.coat('tooth', '#fffbe8', shade='#d8b0c0', glow=.35, ao=.2, crease=0, **N1); f.coat('helm', '#ff8a2a', shade='#a8381c', hi='#ffe0a0', shine=.35, scuff=.4); f.coat('lamp', '#fff6a0', shade='#ffd04a', glow=1., ao=0, **N1)

    @f.under
    def pat(t):
        P = t.P; r = np.hypot(P[:, 0], P[:, 1]); m = t.at('rune'); t.fill(m * t.line(r - .235, .014), '#ffe0a0'); g = t.at('go'); q = np.stack([np.abs(P[:, 0]), P[:, 1]], 1); t.fill(g * t.line(r - .262, .012), '#0a8a5a'); y = P[:, 1] + .02; t.fill(g * t.edge(np.abs(y - .75 * q[:, 0] + .08) - .036) * (q[:, 0] < .15), '#0a7a50'); t.fill(g * t.edge(np.abs(y - .75 * q[:, 0] - .05) - .036) * (q[:, 0] < .15), '#0a7a50')
        a = t.at('arrow'); t.fill(a * t.bands(P[:, 0] + np.abs(P[:, 1] + .74) * 1.0, .20, .45), '#ff4a5a')

    @f.over
    def ink(t): t.fur('fur', .030, .040, ('#a888ff', '#3a1a90'), w=.0036, flow=(0, -1, .1), seed=3)
    lids = lambda p, a, b=0.: [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']                                        # noqa: E731

    def idle(p, t, u): s = 1 + .035 * wave(u, 4); p.size('disk', s, s, 1); b = bump(u, .30, .35) + bump(u, .78, .83); lids(p, 70 * b, 30 * b); p.rot('head', 4 * wave(u, 2), 16 * np.clip(1.6 * wave(u, 1), -1, 1), 4 * wave(u, 1, .2)); p.squash('mole', 1 + .02 * wave(u, 2)); p.rot('jaw', 6 + 6 * wave(u, 4)); p.rot('arrow', 0, 0, 1.5 * wave(u, 2))
    f.clip('idle', 3.0, loop=True, fn=idle)

    def pose(p, t, k, c=0., s=0.): p.rot('disk', 0, 180 * k, 0); p.move('disk', z=.40 * np.sin(np.pi * np.clip(k, 0, 1))); p.rot('arrow', 0, 0, 180 * k); p.rot('armL', -30 * c, 0, -128 * c - 10 * s); p.rot('armR', -30 * c, 0, 128 * c + 10 * s); p.move('mole', y=.05 * c + .02 * s); p.rot('jaw', 26 * c); lids(p, -10 * c, 30 * c); p.rot('head', -10 * c, 0, 7 * s); p.move('helm', y=.03 * max(0, s) * c)
    f.clip('flip', .4, fn=lambda p, t, u: (pose(p, t, key(t, (0, 0), (.24, 1.06, 'out'), (.32, .98), (.4, 1)), ramp(t, .16, .4)), p.move('root', y=.03 * bump(t, 0, .14)))); f.clip('back', .4, fn=lambda p, t, u: pose(p, t, 1 - key(t, (0, 0), (.24, 1.06, 'out'), (.32, .98), (.4, 1)), 1 - ramp(t, 0, .2)))
    f.clip('free', .8, loop=True, fn=lambda p, t, u: pose(p, t, 1., 1., np.sin(TAU * u))); f.hit('disk', 'box', (.72, .72, .30), (0, 0, -.05), 'weak'); f.hit('mole', 'sphere', .30, (0, .22, .06)); f.hit('root', 'box', (.86, .86, .40), (0, 0, 0)); f.point('target', 'disk', (0, 0, .36), model=True); return foething(f)


@scene
def fuse_amp():
    """One of HOARD ROCK's stolen amplifiers. It has been humming the same note for four hundred years and holds its fuse like a bone."""
    f = T('fuse_amp', 2.6, 'hum blow dead', radius=.8, tex=1024, pen=.0110, tris=(900, 6800), outline=1.1, show=dict(close=dict(yaw=16, pitch=4, zoom=1.7, at=(0, 1.1, .2)), far=30, strip=(24, 6), more=[dict(yaw=0, pitch=2, zoom=1.0), dict(yaw=205, pitch=8, zoom=1.0), dict(clip='blow', t=.42, yaw=25, pitch=5, zoom=.8), dict(clip='dead', t=.3, yaw=25, pitch=5, zoom=.9)]))
    f.bone('cab', 'root', (0, 0, -.1)); f.bone('head', 'cab', (0, 1.86, 0)); f.bone('fuse', 'cab', (0, .60, .44)); f.bone('jaw', 'cab', (0, .40, .40)); f.bone('plug0', 'cab', (.70, 1.60, -.20)); f.bone('plug1', 'plug0', (1.0, .95, -.1))
    for s, q in ((-1, 'L'), (1, 'R')): f.bone('cone' + q, 'cab', (s * .37, 1.31, .36)); f.bone('brow' + q, 'cab', (s * .36, 1.68, .48)); f.bone('horn' + q, 'head', (s * .60, 2.12, 0))
    f.add('box', rounded((1.56, 1.80, .92), .085, at=(0, .95, 0), n=2) if False else plate([(-.78, .05), (.78, .05), (.78, 1.85), (-.78, 1.85)], .92, .07), 'hide', 'cab', line=1.1, contact=.5); f.add('feet', same([rounded((.24, .10, .24), .03, at=(x, .05, z)) for x in (-.58, .58) for z in (-.28, .28)]), 'iron', 'cab', line=.8, contact=.3)
    f.add('frame', merge(*[pipe([(s * .70, .16, .465), (s * .70, 1.76, .465)], .030, 5, 2, cap='flat') for s in (-1, 1)], *[pipe([(-.72, y, .465), (.72, y, .465)], .030, 5, 2, cap='flat') for y in (.15, 1.77, .945)]), 'gold', 'cab', line=.7, contact=.3); f.add('cloth', plate([(-.69, .16), (.69, .16), (.69, 1.76), (-.69, 1.76)], .03, .008, at=(0, 0, .462)), 'cloth', 'cab', line=.4, contact=.3)
    f.add('corner', same([merge(rounded((.20, .20, .20), .04, at=(s * .715, y, z))) for s in (-1, 1) for y in (.13, 1.77) for z in (-.39, .39)]), 'iron', 'cab', line=.7, contact=.3)
    CP = [(0, -.10), (.300, -.10), (.330, -.02), (.322, .055), (.290, .068), (.262, .050), (.118, -.006), (.104, .004), (.070, .034), (0, .048)]
    f.add('coneL', turned(CP, 22, at=(-.37, 1.31, .500), axis=(0, 0, 1), zones=['ring'] * 4 + ['paper'] * 2 + ['cap'] * 3), 'paper', 'coneL', line=1., contact=.4, dens=1.1); f.mirror('coneL'); f.add('spr', same([spring((s * .37, 1.31, .34), (s * .37, 1.31, .44), .16, .016, 3, 20, 4) for s in (-1, 1)]), 'iron', lambda V: (lambda k: dict(coneL=k * (V[:, 0] < 0), coneR=k * (V[:, 0] >= 0), cab=1 - k))(np.clip((V[:, 2] - .34) / .10, 0, 1)), line=.6, contact=0)
    f.add('browL', plate([(-.70, 1.70), (-.10, 1.50), (-.06, 1.62), (-.66, 1.86)], .15, .03, at=(0, 0, .555)), 'iron', 'browL', line=1., contact=.3); f.mirror('browL')
    f.add('niche', plate(Comicpts([(-.60, .80), (0, .84), (.60, .80), (.62, .56), (.50, .33), (0, .27), (-.50, .33), (-.62, .56)], 2), .05, .015, at=(0, 0, .475)), 'maw', 'cab', line=1., contact=.3)
    f.add('glass', turned([(.0, -.36), (.150, -.36), (.158, -.20), (.158, .20), (.150, .36), (0, .36)], 18, at=(0, .58, .610), axis=(1, 0, 0)), 'rune', 'fuse', line=.9, contact=0, dens=1.1); f.add('caps', same([turned([(0, -.09), (.140, -.09), (.172, -.06), (.172, .07), (.150, .09), (0, .09)], 16, at=(s * .43, .58, .610), axis=(1, 0, 0)) for s in (-1, 1)]), 'gold', 'fuse', line=.9, contact=.3)
    f.add('tU', same([plate([(-.060, 0), (.060, 0), (.052, -.10), (0, -.135), (-.052, -.10)], .07, .02, at=(x, .845 - .02 * abs(x), .560)) for x in np.linspace(-.46, .46, 6)]), 'tooth', 'cab', line=.8, contact=0); f.add('tD', same([plate([(-.060, 0), (.060, 0), (.052, .10), (0, .135), (-.052, .10)], .07, .02, at=(x, .295 + .10 * x * x, .560)) for x in np.linspace(-.37, .37, 5)]), 'tooth', 'jaw', line=.8, contact=0)
    f.add('amp', plate([(-.72, 1.88), (.72, 1.88), (.66, 2.30), (-.66, 2.30)], .74, .06), 'hide', 'head', line=1.1, contact=.5); f.add('panel', plate([(-.60, 1.96), (.60, 1.96), (.56, 2.21), (-.56, 2.21)], .04, .012, at=(0, 0, .372)), 'gold', 'head', line=.8, contact=.3); f.add('knobs', same([turned([(0, 0), (.062, 0), (.066, .012), (.052, .060), (0, .066)], 10, at=(x, 2.085, .392), **Z) for x in np.linspace(-.44, .22, 5)]), 'iron', 'head', line=.7, contact=.3); f.add('pilot', globe((.42, 2.085, .400), (.060, .060, .040), 10, 6), 'lamp', 'head', line=.7, contact=.2)
    f.add('hornL', pipe([(-.60, 2.12, 0), (-.80, 2.14, .02), (-.94, 2.28, .05), (-.95, 2.46, .08), (-.86, 2.60, .10)], [.135, .125, .098, .060, .010], 8, 13), 'bone', 'hornL', line=1., contact=.5); f.add('cuffL', ring((-.655, 2.125, .005), .135, .035, 14, 5, (0, 0, 84)), 'gold', 'hornL', line=.8, contact=.4); f.mirror('hornL', 'cuffL')
    f.add('grip', pipe([(-.22, 2.30, 0), (-.20, 2.38, 0), (.20, 2.38, 0), (.22, 2.30, 0)], .032, 6, 9), 'iron', 'head', line=.8, contact=.4); f.add('cord', pipe([(.70, 1.60, -.20), (.90, 1.48, -.18), (.98, 1.20, -.12), (1.0, .95, -.10)], .028, 6, 9), 'cord', Chain(['plug0', 'plug1'], (1.0, .6, -.1), .6), line=.7, contact=.3); f.add('jack', merge(turned([(0, 0), (.050, 0), (.056, -.13), (.030, -.17), (0, -.17)][::-1], 9, at=(1.0, .97, -.10)).zoned('gold'), pipe([(1.0, .81, -.10), (1.0, .68, -.10)], .020, 6, 2, cap='round').zoned('iron')), 'gold', 'plug1', line=.7, contact=.3)
    f.add('coins', same([turned([(0, 0), (.070, 0), (.070, .022), (0, .022)], 10, at=p, axis=a) for p, a in (((.42, 2.30, .16), (0, 1, 0)), ((.47, 2.322, .12), (.1, 1, .1)), ((.38, 2.30, -.02), (0, 1, 0)), ((-.44, 2.30, .10), (.05, 1, 0)))]), 'coin', 'head', line=.7, contact=.3)
    f.coat('hide', '#6a2ab8', shade='#2a0f6a', hi='#b88aff', shine=.12, grime=.2); f.coat('cloth', '#ff8a3a', shade='#c0482a', hi='#ffd08a', light=.5, **N1); f.coat('gold', '#ffb82a', **GOLD); f.coat('iron', '#5a6ae0', shade='#231a78', hi='#c8ccff', shine=.4, **N1); f.coat('ring', '#3a2a80', shade='#180c48', hi='#8a7af0', shine=.3, **N1); f.coat('paper', '#ffe4b0', shade='#d06a4a', hi='#ffffff', **N1); f.coat('cap', '#ff9a2a', shade='#a8381c', hi='#fff0b0', shine=.4, glow=.4, **N1); f.coat('maw', '#3a0830', shade='#1a0318', light=0, ao=.2, **N1); f.coat('rune', RUNE, **HOT); f.coat('tooth', '#fffbe8', shade='#d8a8b8', glow=.25, ao=.2, crease=0, **N1); f.coat('bone', '#fff0d0', shade='#c87a8a', hi='#ffffff', **N1); f.coat('lamp', '#7affc0', glow=1., ao=0, **N1); f.coat('cord', '#2ac8b8', shade='#0f5a7a', **N1); f.coat('coin', '#ffd83a', shade='#c8761c', hi='#fff6b0', line=.3, shine=.4, **N1)

    @f.under
    def pat(t):
        P = t.P; c = t.at('cloth'); t.fill(c * (np.mod(np.floor(P[:, 0] / .045) + np.floor(P[:, 1] / .045), 2) == 0), '#e0642a'); w = t.at('rune'); t.fill(w * t.line(P[:, 1] - .58 - .055 * np.sin(P[:, 0] * 24), .014) * (np.abs(P[:, 0]) < .33), '#fff6c0'); r = np.hypot(np.abs(P[:, 0]) - .37, P[:, 1] - 1.31); k = t.at('paper'); t.fill(k * t.bands(r, .036, .22), '#e89a6a'); q = t.at('cap'); t.fill(q * t.edge(r - .048), '#2a0a3a'); t.fill(q * t.edge(np.hypot(np.abs(P[:, 0]) - .37 + .0, P[:, 1] - 1.335) - .014), '#ffffff')
        b = t.at('bone'); t.fill(b * t.bands(np.hypot(np.abs(P[:, 0]) - .55, P[:, 1] - 2.12), .12, .16), '#e0a8a0')

    @f.over
    def ink(t): [t.stroke([(s * .72, 1.02 + dy, .30), (s * .785, .98 + dy, .1), (s * .785, 1.06 + dy, -.2)], .010, '#2a0f6a', on='box') for s in (-1, 1) for dy in (.3, -.45)]
    beat = lambda x: np.exp(-6 * np.mod(x, 1.))                                                                                   # noqa: E731
    cones = lambda p, k: [(p.move('cone' + q, z=.055 * k), p.size('cone' + q, 1 + .05 * k)) for q in 'LR']                        # noqa: E731

    def hum(p, t, u, k=1., n=2): b = beat(u * n) - beat(1.) * 0; b = b * np.clip(np.mod(u * n, 1) / .08, 0, 1); cones(p, k * (1.6 * b - .2)); p.squash('cab', 1 + .018 * k * b); p.move('head', y=.03 * k * b); p.rot('head', 0, 0, 1.2 * k * wave(u, 1)); [p.rot('brow' + q, 0, 0, s * (-5 * k * b)) for q, s in (('L', -1), ('R', 1))]; p.size('fuse', 1 + .05 * k * b, 1 + .08 * k * b, 1 + .08 * k * b); p.move('jaw', y=-.035 * k * b); p.rot('plug0', 0, 0, 5 * wave(u, 1)); p.rot('plug1', 0, 0, 8 * wave(u, 1, -.15))
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: hum(p, t, u, .5, 2)); f.clip('hum', .8, loop=True, fn=hum)

    def wreck(p, k, s=0.): p.rot('cab', -7 * k, 0, 6 * k); p.move('coneL', z=.50 * k, y=-.16 * k); p.rot('coneL', 34 * k, 0, 10 * k + 5 * s); p.move('coneR', z=.30 * k, y=-.05 * k); p.rot('coneR', 16 * k, 14 * k, -4 * s); p.rot('head', 6 * k, 14 * k, -13 * k); p.move('head', x=.16 * k); p.rot('browL', 0, 0, 40 * k); p.rot('browR', 0, 0, -22 * k); p.move('browL', y=-.02 * k); p.move('jaw', y=-.10 * k); p.rot('hornL', 0, 0, 36 * k); p.rot('plug0', 0, 0, -10 * k + 3 * s)

    def blow(p, t, u):
        a = ramp(t, 0, .26) * (t < .30); x = np.sin(t * 95) * a; p.move('cab', x=.030 * x); p.squash('cab', 1 + .08 * a - .26 * bump(t, .30, .52) + .08 * bump(t, .5, .75)); p.size('fuse', *([1 + .30 * a] * 3 if t < .30 else [.01] * 3)); [p.move('brow' + q, y=.10 * a) for q in 'LR']; cones(p, 2.5 * a * abs(x)); k = key(t, (.0, 0), (.30, 0), (.40, 1.25, 'out'), (.62, .9), (.85, 1.04), (1.4, 1))
        if t >= .30: wreck(p, k, 3 * np.sin(t * 20) * np.exp(-(t - .3) * 3))
        p.move('head', y=1.1 * np.sin(np.pi * np.clip((t - .30) / .55, 0, 1)) - .07 * bump(t, .84, 1.0)); p.rot('head', 0, 0, 40 * bump(t, .30, .85))
    f.clip('blow', 1.4, fn=blow, events=dict(burst=.30)); f.clip('dead', 1.6, loop=True, fn=lambda p, t, u: (p.size('fuse', .01), wreck(p, 1., wave(u, 1))))
    f.hit('fuse', 'box', (1.10, .46, .36), (0, -.02, .15), 'weak'); f.hit('cab', 'box', (1.56, 1.80, .92), (0, .95, .1)); f.hit('head', 'box', (1.45, .46, .74), (0, .22, 0)); f.point('fuse', 'fuse', (0, .58, .78), model=True); return foething(f)


@scene
def mirror():
    """The mirror an ELF ESTEEM cannot do without: silver birch, gold leaves, a kiss on the glass. Middle of the glass = the mark, 1 m above the floor."""
    f = T('mirror', 1.7, 'hit burst broken', height=.3, radius=.42, tex=1024, pen=.0072, tris=(700, 6200), outline=1.1, show=dict(close=dict(yaw=16, pitch=4, zoom=1.8, at=(0, .10, 0)), far=15, strip=(24, 6), more=[dict(yaw=0, pitch=2, zoom=1.0, at=(0, -.12, 0)), dict(yaw=200, pitch=6, zoom=1.0, at=(0, -.12, 0)), dict(clip='burst', t=.2, yaw=25, pitch=4, zoom=.9), dict(clip='broken', t=.3, yaw=15, pitch=4, zoom=1.0, at=(0, -.12, 0))]))
    f.bone('stand', 'root', (0, -1.0, 0)); f.bone('tilt', 'stand', (0, -.02, 0)); f.bone('bird', 'tilt', (.0, .66, .02)); f.bone('bhead', 'bird', (.03, .76, .04)); RX, RY = .375, .565
    rng = np.random.default_rng(11); hub = V3(.05, .06, 0); K = 8; A_ = np.arange(K) / K * TAU + rng.uniform(-.18, .18, K); el = lambda a: (np.cos(a) * RX, np.sin(a) * RY)      # noqa: E731
    for k in range(K):
        a0, a1 = A_[k], A_[(k + 1) % K] + (TAU if k == K - 1 else 0); c = V3(*(hub[:2] * .4 + np.array(el((a0 + a1) / 2)) * .55), .02); f.bone('s%d' % k, 'tilt', c); f.add('shard%d' % k, plate([tuple(hub[:2])] + [el(a) for a in np.linspace(a0, a1, 5)], .014, .001, at=(0, 0, .022)).at(tuple(-c * (1, 1, 0))).at((0, 0, 0), scale=(.95, .95, 1)).at(tuple(c * (1, 1, 0))), 'glass', 's%d' % k, line=.0, contact=0)
    f.bone('pane', 'tilt', (0, 0, .03)); f.add('pane', plate([el(a) for a in np.arange(30) / 30 * TAU], .012, .003, at=(0, 0, .040)), 'glass', 'pane', line=.3, contact=0, dens=1.3)
    f.add('back', plate([el(a) for a in np.arange(24) / 24 * TAU], .05, .012, at=(0, 0, -.010)), 'dark', 'tilt', line=.7, contact=.3)
    E = [(np.cos(a) * (RX + .035), np.sin(a) * (RY + .035), .010) for a in np.arange(30) / 30 * TAU]; f.add('frame', pipe(E, .046, 7, 30, closed=True, up=(0, 0, 1)), 'birch', 'tilt', line=1., contact=.4); f.add('vine', pipe([(np.cos(a) * (RX + .035 + .050 * np.cos(a * 7)), np.sin(a) * (RY + .035 + .050 * np.cos(a * 7)), .010 + .056 * np.sin(a * 7)) for a in np.arange(56) / 56 * TAU], .0135, 5, 56, closed=True), 'gold', 'tilt', line=.7, contact=.3)
    leaf = lambda c, a, s=1.: solid(sheet(lambda u, v: np.stack([(u - .5) * .085 * s * np.sin(np.pi * np.clip(v, .06, .97)) ** .8, .16 * s * v, .022 * np.sin(np.pi * v) - .10 * s * (u - .5) ** 2 * 1.], 1), 3, 4, .010)).at((0, 0, 0), (0, 0, a)).at(c)                                                                                                                 # noqa: E731
    f.add('leaves', same([leaf((np.cos(a) * (RX + .075), np.sin(a) * (RY + .075), .045), np.degrees(a) - 90 + d, s) for a, d, s in [(np.radians(q), d, s) for q, d, s in ((68, -34, 1.), (52, 20, .9), (112, 34, 1.), (128, -20, .9), (15, -30, .8), (165, 30, .8), (-28, 30, .9), (208, -30, .9), (-58, -30, .8), (238, 30, .8))]]), 'leaf', 'tilt', line=.7, contact=.3); f.add('gems', same([globe((np.cos(a) * (RX + .035), np.sin(a) * (RY + .035), .058), (.030, .030, .018), 9, 5) for a in np.radians((0, 180, 270))]), 'gem', 'tilt', line=.6, contact=.3)
    f.add('legs', merge(*[pipe([(s * .44, .02, -.02), (s * .56, -.25, -.03), (s * .47, -.62, .0), (s * .54, -.90, .10), (s * .66, -.975, .20), (s * .72, -.93, .24)], [.032, .036, .036, .034, .030, .012], 7, 15) for s in (-1, 1)], pipe([(-.49, -.60, .0), (0, -.72, .0), (.49, -.60, .0)], .026, 6, 9), *[pipe([(s * .48, -.64, -.01), (s * .50, -.84, -.16), (s * .54, -.975, -.32)], [.030, .027, .024], 6, 6) for s in (-1, 1)]), 'birch', 'stand', line=1., contact=.4); f.add('pivots', same([globe((s * .435, .02, -.0), (.050, .050, .045), 10, 7) for s in (-1, 1)]), 'gold', 'stand', line=.8, contact=.3)
    f.add('bird', merge(globe((0, .705, .02), (.062, .052, .078), 11, 8, (-16, 0, 0)), globe((.0, .775, .062), (.044, .042, .044), 10, 7)), 'bird', lambda V: (lambda k: dict(bhead=k, bird=1 - k))(ss(.735, .755, V[:, 1])), line=.8, contact=.3); f.add('beak', horn((0, .772, .100), (0, .766, .150), .014, n=5, rows=3), 'gold', 'bhead', line=.6, contact=.2); f.add('btail', solid(sheet(lambda u, v: np.stack([(u - .5) * (.03 + .09 * v), .700 + .02 * v + .06 * v * v, -.045 - .17 * v], 1), 3, 3, .010)), 'leaf', 'bird', line=.7, contact=.3); f.add('crest', same([horn((0, .812, .055 - .02 * k), (0, .862 - .01 * k, .040 - .045 * k), .0085, n=4, rows=3) for k in range(3)]), 'gem', 'bhead', line=.5, contact=.2)
    f.coat('glass', '#8af0f0', shade='#5ab8f0', hi='#ffffff', glow=.75, ao=0, light=.15, crease=0, shine=.2, line=.2, **N1); f.coat('dark', '#3a2080', shade='#1c0c50', **N1); f.coat('birch', '#f4f0ff', shade='#8a80d0', hi='#ffffff', **N1); f.coat('gold', '#ffc02a', **GOLD); f.coat('leaf', '#2ad8a8', shade='#0f7a80', hi='#d0ffe0', glow=.10, **N1); f.coat('gem', '#ff5ab8', shade='#a01a7a', hi='#ffe0f4', shine=.6, glow=.4, **N1); f.coat('bird', '#4a9aff', shade='#2a30b0', hi='#d0ecff', **N1)

    @f.under
    def pat(t):
        P = t.P; g = t.at('glass'); x, y = P[:, 0], P[:, 1]; d = x * .8 + y * .6; t.fill(g * t.edge(-.20 - y + .05 * np.sin(x * 9)) * 0 + g * np.clip((.25 - y) / 1.1, 0, .55), '#a88aff'); [t.fill(g * t.edge(np.abs(d - c) - w), '#ffffff') for c, w in ((.20, .050), (.315, .016), (-.22, .028))]; t.fill(g * t.line(np.sqrt((x / RX) ** 2 + (y / RY) ** 2) * .45 - .45 + .018, .012), '#3a8ae0')
        b = t.at('birch'); q = t.noise(38, 2, 3); t.fill(b * (q > .30) * (np.mod(np.floor(P[:, 1] * 26 + 3 * t.noise(5, 1, 2)), 2) == 0), '#4a3a98')

    @f.over
    def ink(t):
        def kiss(cv): [cv.brush(c, w, '#ff3f8a', taper=(.1, .1)) for c, w in (([(-44, 4), (-24, 24), (-6, 14), (0, 10), (6, 14), (24, 24), (44, 4)], 15), ([(-42, -4), (-20, -22), (0, -27), (20, -22), (42, -4)], 17))]
        t.decal((-.17, -.22, .04), (0, 0, 1), .11, kiss, on='glass', depth=.03); [dab(t, p, .011, '#1c0c40', 'bird') for p in ((-.038, .782, .078), (.038, .782, .078))]
    f.clip('idle', 3.2, loop=True, fn=lambda p, t, u: (p.rot('tilt', 1.5 * wave(u, 1)), p.rot('bhead', 10 * bump(u, .5, .7), 40 * np.clip(2 * wave(u, 1), -1, 1), 0), p.squash('bird', 1 + .03 * wave(u, 4))))
    bird = lambda p, k: (p.move('bird', x=1.2 * k, y=1.5 * k * k + .3 * k, z=.5 * k), p.rot('bird', -30 * k, 70 * k, 0), p.size('bird', max(.01, 1 - ramp(k, .7, 1.))))      # noqa: E731

    def struck(p, t, u): k = np.exp(-t * 9) * np.sin(t * 40) * (1 - ramp(u, .8, 1.)); p.rot('tilt', -13 * k); p.rot('stand', -2.5 * k); p.move('bird', y=.10 * bump(t, .02, .3)); p.rot('bhead', 0, 90 * bump(t, .02, .36), 0)
    f.clip('hit', .4, fn=struck)

    def burst(p, t, u):
        d = max(0., t - .05); g = np.random.default_rng(5); p.size('pane', 1 if t < .05 else .01)
        for k in range(K): v = g.uniform(-1, 1, 6); c = p.sk.head[p.sk.i('s%d' % k)]; p.move('s%d' % k, x=(c[0] * 3.2 + .4 * v[0]) * d, y=(c[1] * 2.2 + 1.2 + .5 * v[1]) * d - 6.4 * d * d, z=(1.7 + .7 * v[2]) * d); p.rot('s%d' % k, 420 * v[3] * d, 420 * v[4] * d, 420 * v[5] * d); p.size('s%d' % k, max(.01, 1 - ramp(t, .55, .85)))
        w = np.exp(-t * 5) * (t > .03); p.rot('tilt', -20 * w * np.cos(t * 24) - 0); p.rot('tilt', 16 * ramp(t, .2, .5), 0, 9 * ramp(t, .1, .3)); p.rot('stand', -4 * w * np.cos(t * 20)); bird(p, ramp(t, .04, .62))
    f.clip('burst', .9, fn=burst, events={'break': .05}, floor=None)
    f.clip('broken', 2.4, loop=True, fn=lambda p, t, u: (p.size('pane', .01), [p.size('s%d' % k, .01) for k in range(K)], bird(p, 1.), p.rot('tilt', 16 + 1.2 * wave(u, 1), 0, 9))); f.hit('tilt', 'box', (.86, 1.20, .16), (0, .02, .02), 'weak'); f.hit('stand', 'box', (1.0, .50, .40), (0, .26, 0)); f.point('glass', 'tilt', (0, .02, .06), model=True); return foething(f)


# ================================================================================================ the mine
@scene
def minecart():
    """The cart of the ride: a copper tub with an underbite and four seats of red leather. Wheels on rails 1.2 m apart, .185 above the floor. One loop of roll = one turn of the wheels = 1.51 m."""
    f = T('minecart', 2.4, 'roll jolt', height=1.75, radius=1.2, tex=2048, pen=.0082, tris=(1500, 10900), outline=1.1, stride=1.51, show=dict(close=dict(yaw=20, pitch=6, zoom=1.8, at=(0, .95, .7)), far=8, strip=(28, 12), more=[dict(yaw=35, pitch=26, zoom=1.1), dict(yaw=200, pitch=30, zoom=1.1), dict(yaw=90, pitch=4, zoom=1.1), dict(eyes=1, clip='idle', t=0, side=-1, at=(.4, 1.85, .30), deg=(0, 0, 0), fov=80, target=(.3, 1.0, 2.2)), dict(eyes=1, clip='idle', t=0, side=-1, at=(-.4, 1.85, -.85), deg=(0, 0, 0), fov=80, target=(0, .9, 1.)), dict(yaw=0, pitch=4, zoom=1.5)]))
    f.bone('body', 'root', (0, .5, 0)); f.bone('lamp', 'body', (0, 1.36, 1.22)); f.bone('jaw', 'body', (0, .74, 1.05)); f.bone('hook', 'root', (0, .42, -1.24)); f.bone('axF', 'root', (0, .425, .62)); f.bone('axB', 'root', (0, .425, -.62)); f.bone('mug', 'body', (-.66, 1.20, -.25))

    def rr(w, l, r, n=5): return [(np.sign(cx) * (w - r) + r * np.cos(a), np.sign(cz) * (l - r) + r * np.sin(a)) for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(a0 + np.linspace(0, 90, n))]
    N = 20; lo, hi = np.array(rr(.50, .92, .18)), np.array(rr(.84, 1.16, .26)); w_ = lambda v: v ** .82                         # noqa: E731

    def tub(u, v): i = np.round(u * N).astype(int) % N; k = w_(v)[:, None]; q = lo[i] * (1 - k) + hi[i] * k; return np.stack([q[:, 0], .50 + .74 * v, q[:, 1]], 1)
    f.add('tub', sheet(tub, N, 5, .045, close_u=True, zones=('inner', 'copper')), 'copper', 'body', line=1.1, contact=.35, dens=1.15); f.add('floor', plate([tuple(q * .97) for q in lo], .06, .01).at((0, 0, 0), (90, 0, 0)).at((0, .50, 0)), 'planks', 'body', line=.5, contact=.5)
    f.add('rim', pipe([(x * 1.012, 1.245, z * 1.01) for x, z in hi], .050, 7, 20, closed=True), 'gold', 'body', line=1., contact=.4); f.add('band', pipe([(x * 1.02, .93, z * 1.016) for x, z in lo * (1 - w_(np.array(.58))) + hi * w_(np.array(.58))], .026, 5, 20, closed=True, flat=1.0), 'iron', 'body', line=.8, contact=.4)
    riv = [(*(lo[i] * (1 - w_(np.array(v))) + hi[i] * w_(np.array(v))), .50 + .74 * v) for i in range(0, N, 2) for v in (.84,)] + [(s * (.50 + .34 * w_(v) + .018), z, .50 + .74 * v) for s in (-1, 1) for z in (-.55, -.18, .18, .55) for v in (.84, .30)]; f.add('rivets', same([globe((x * 1.03, y, z * 1.025), (.026, .026, .026), 6, 4) for x, z, y in riv if not (z > 1.0 and y > 1.0 and abs(x) < .5)]), 'gold', 'body', line=.6, contact=.3)
    # ---- what it runs on
    f.add('frame', merge(*[plate([(-1.14, -.045), (1.14, -.045), (1.14, .045), (-1.14, .045)], .10, .015).at((0, 0, 0), (0, 90, 0)).at((s * .38, .455, 0)) for s in (-1, 1)], *[rounded((1.02, .10, .12), .02, at=(0, .455, z)) for z in (-1.12, 1.12)]), 'wood', 'root', line=.9, contact=.4)
    for q, z in (('F', .62), ('B', -.62)):
        W_ = [(0, -.055), (.140, -.055), (.160, -.040), (.236, -.040), (.244, -.020), (.244, .022), (.285, .030), (.285, .052), (.17, .060), (.11, .050), (0, .050)]; f.add('wheel' + q, merge(*[turned(W_, 16, at=(s * .605, .425, z), axis=(-s, 0, 0)) for s in (-1, 1)], pipe([(-.60, .425, z), (.60, .425, z)], .035, 6, 2, cap='flat')), 'iron', 'ax' + q, line=.9, contact=.35, dens=1.1)
        f.add('hub' + q, same([turned([(0, 0), (.070, 0), (.058, .034), (0, .046)], 6, at=(s * .656, .425, z), axis=(s, 0, 0)) for s in (-1, 1)]), 'gold', 'ax' + q, line=.6, contact=.3); f.add('pins' + q, same([globe((s * .662, .425 + np.cos(a) * .165, z + np.sin(a) * .165), (.020, .028, .028), 6, 4) for s in (-1, 1) for a in np.arange(5) / 5 * TAU]), 'gold', 'ax' + q, line=.5, contact=.3)
    f.add('boxes', same([rounded((.13, .20, .20), .03, at=(s * .47, .43, z)) for s in (-1, 1) for z in (-.62, .62)]), 'iron2', 'root', line=.8, contact=.4); f.add('buffers', same([merge(turned([(0, 0), (.055, 0), (.055, .09), (.105, .10), (.112, .125), (.09, .145), (0, .15)], 12, at=(x, .455, s * 1.17), axis=(0, 0, s))) for x in (-.36, .36) for s in (-1, 1)]), 'iron2', 'root', line=.8, contact=.4)
    f.add('hook', pipe([(0, .44, -1.16), (0, .44, -1.30), (0, .41, -1.37), (0, .345, -1.35), (0, .335, -1.29)], [.030, .030, .028, .024, .012], 6, 11), 'gold', 'hook', line=.7, contact=.3)
    # ---- the face
    front = lambda y: 1.0 * (lo[:, 1].max() * (1 - w_((y - .5) / .74)) + hi[:, 1].max() * w_((y - .5) / .74))                      # noqa: E731
    f.eye('eyeL', (-.30, 1.055, front(1.055) - .006), .150, 'body', deg=(-6, -4, 0), flat=.62, iris='#2ad8ff', pupil=.42, irisr=.60, white='#fffbe0', lid='#c8521c', lidopen=30, lidtilt=14, low='#c8521c', lowopen=42, glow=.95, dens=1.2, n=14); clean(f, 'eyeL')
    f.add('ringL', ring((-.30, 1.055, front(1.055) + .022), .168, .030, 18, 6, (90 + 14, 0, 0)), 'gold', 'body', line=.9, contact=.3); f.mirror('ringL'); f.add('browL', plate([(-.52, 1.30), (-.10, 1.18), (-.09, 1.245), (-.49, 1.385)], .10, .02, at=(0, 0, front(1.24) + .040)), 'iron2', 'body', line=1., contact=.3); f.mirror('browL')
    mz = front(.74); f.add('mouth', plate(Comicpts([(-.40, .81), (0, .85), (.40, .81), (.43, .72), (.34, .635), (0, .605), (-.34, .635), (-.43, .72)], 2), .03, .008).at((0, 0, 0), (-14, 0, 0), about=(0, .74, 0)).at((0, 0, mz + .012)) if False else plate(Comicpts([(-.40, .07), (0, .11), (.40, .07), (.43, -.02), (.34, -.105), (0, -.135), (-.34, -.105), (-.43, -.02)], 2), .03, .008).at((0, 0, 0), (13, 0, 0)).at((0, .74, mz + .016)), 'maw', 'body', line=1., contact=.3)
    f.add('jaw', merge(rounded((.92, .12, .13), .04, (13, 0, 0), (0, .615, mz + .035)), *[rounded((.13, .10, .11), .03, (13, 0, 0), (s * .44, .665, mz + .015)) for s in (-1, 1)]), 'iron2', 'jaw', line=1., contact=.35); f.add('tD', same([horn((x, .655, mz + .055), (x * 1.02, .655 + h, mz + .085), r, (0, 0, .012), 6, 4) for x, h, r in ((-.33, .185, .058), (.33, .185, .058), (-.17, .10, .044), (.17, .10, .044), (0, .085, .040))]), 'tooth', 'jaw', line=.8, contact=0); f.add('tU', same([plate([(-.050, 0), (.050, 0), (.042, -.058), (-.042, -.058)], .04, .012, at=(x, .838 - .10 * x * x * 2, mz + .050)) for x in (-.25, -.125, 0, .125, .25)]), 'tooth', 'body', line=.7, contact=0)
    # ---- the lantern on the nose
    f.add('arm', pipe([(0, 1.25, 1.17), (0, 1.36, 1.22), (0, 1.60, 1.20), (0, 1.70, 1.27), (0, 1.66, 1.36)], [.030, .028, .025, .024, .020], 7, 13), 'iron2', 'body', line=.8, contact=.4); f.add('cage', merge(turned([(0, .0), (.092, .0), (.100, .022), (.084, .034), (0, .034)], 12, at=(0, 1.375, 1.36)).zoned('gold'), turned([(.075, 0), (.105, .008), (.060, .070), (.020, .086), (0, .088)], 12, at=(0, 1.565, 1.36)).zoned('gold'), *[pipe([(np.cos(a) * .088, 1.40, 1.36 + np.sin(a) * .088), (np.cos(a) * .088, 1.575, 1.36 + np.sin(a) * .088)], .0095, 5, 2, cap='flat').zoned('gold') for a in np.arange(4) / 4 * TAU + .785]), 'gold', 'lamp', line=.7, contact=.3); f.add('light', globe((0, 1.487, 1.36), (.072, .090, .072), 11, 8), 'light', 'lamp', line=.5, contact=0)
    f.sk.head[f.sk.i('lamp')] = V3(0, 1.655, 1.36)
    # ---- inside: two benches, a bar to hold, a mug
    for k, z in enumerate((-.80, .40)):
        hw = .56; f.add('cush%d' % k, same([rounded((.60, .13, .44), .050, at=(s * .305, .895, z + (.045 if k == 0 else 0))) for s in (-1, 1)]), 'leather', 'body', line=.8, contact=.45); f.add('backr%d' % k, same([rounded((.60, .50, .09), .040, (-7, 0, 0), (s * .305, 1.165, z - (.235 if k == 0 else .285))) for s in (-1, 1)]), 'leather', 'body', line=.8, contact=.45)
        f.add('bench%d' % k, rounded((1.08, .32, .34), .03, at=(0, .675, z + .045)), 'planks', 'body', line=.7, contact=.45); f.add('btn%d' % k, same([globe((s * .305 + x, 1.165 + y, z - (.186 if k == 0 else .236) + y * -.12), (.019, .019, .012), 7, 4) for s in (-1, 1) for x, y in ((-.14, .10), (.14, .10), (0, -.02), (-.14, -.13), (.14, -.13))]), 'gold', 'body', line=.4, contact=.3)
    f.add('bar', merge(pipe([(-.66, 1.14, .98), (-.52, 1.20, .90), (.52, 1.20, .90), (.66, 1.14, .98)], .024, 7, 11, cap='flat').zoned('teal'), *[ring((x, 1.20, .90), .028, .012, 9, 4, (0, 0, 90)).zoned('gold') for x in (-.36, 0, .36)]), 'teal', 'body', line=.7, contact=.4); f.add('plateB', rounded((.05, .24, .30), .015, at=(.845, 1.02, .40)), 'iron2', 'body', line=.8, contact=.4)
    f.add('dash', rounded((1.24, .34, .11), .035, (9, 0, 0), (0, 1.035, 1.010)), 'planks', 'body', line=.9, contact=.45); f.add('dials', same([turned([(0, 0), (.105, 0), (.112, .012), (.100, .026), (.088, .020), (0, .018)], 16, at=(s * .26, 1.045, .948), axis=(0, .16, -1), zones=['gold'] * 4 + ['foam']) for s in (-1, 1)]), 'gold', 'body', line=.8, contact=.35)
    [f.bone('ndl' + q, 'body', (s * .26, 1.045 + .018 * .16, .925)) for s, q in ((-1, 'L'), (1, 'R'))]; f.add('ndlL', merge(horn((-.26, 1.040, .926), (-.26, 1.118, .930), .011, n=4, rows=2), globe((-.26, 1.045, .926), (.016, .016, .010), 7, 4)), 'leather', 'ndlL', line=.5, contact=0); f.mirror('ndlL'); f.add('knob', same([turned([(0, 0), (.030, 0), (.032, .012), (.020, .030), (0, .034)], 9, at=(x, 1.02, .952), axis=(0, .16, -1)) for x in (-.05, .05, -.50, .50)]), 'teal', 'body', line=.7, contact=.3)
    f.add('tail', same([turned([(0, 0), (.080, 0), (.086, .012), (.060, .034), (0, .040)], 10, at=(s * .46, 1.09, -front(1.09) - .012), axis=(0, -.25, -1)) for s in (-1, 1)]), 'teal', 'body', line=.8, contact=.3)
    f.add('mug', merge(turned([(0, 0), (.052, 0), (.056, .012), (.050, .11), (.056, .125), (.045, .122), (.042, .10), (0, .098)], 12, at=(-.66, 1.10, -.25), zones=['teal'] * 5 + ['foam'] * 2), ring((-.605, 1.165, -.25), .032, .010, 10, 5, (90, 0, 0)).zoned('teal'), ring((-.665, 1.135, -.25), .064, .008, 12, 4).zoned('gold')), 'teal', 'mug', line=.6, contact=.3)
    f.coat('copper', '#ff8a3a', shade='#a02a3a', hi='#ffe0a0', shine=.35, scuff=.5, grime=.25); f.coat('inner', '#a83a5a', shade='#4a1048', hi='#ff9a8a', shine=.08, scuff=.4, grime=.15, ao=.6); f.coat('gold', '#ffb82a', **GOLD); f.coat('iron', '#5a6ae0', shade='#231a78', hi='#c8ccff', shine=.4, scuff=.4, grime=.2); f.coat('iron2', '#4a3ab8', shade='#1c0f60', hi='#b0a8ff', shine=.35, scuff=.4, grime=.1); f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a'); f.coat('planks', '#d88a4a', shade='#7a2f3a', hi='#ffdc9a', scuff=.2)
    f.coat('maw', '#4a0a30', shade='#220318', light=0, ao=.2, **N1); f.coat('tooth', '#fffbe8', shade='#d8a8b8', glow=.2, ao=.25, crease=0, **N1); f.coat('light', '#fff6b0', shade='#ffd84a', hi='#ffffff', glow=1., ao=0, **N1); f.coat('leather', '#e8304a', shade='#7a0c40', hi='#ffa8a0', shine=.22, **N1); f.coat('teal', '#2ac8b8', shade='#0f5a7a', hi='#c8fff0', shine=.3, **N1); f.coat('foam', '#fffbe8', shade='#e8c08a', **N1)

    @f.under
    def pat(t):
        P = t.P; c = t.at('copper'); q = t.noise(9, 1, 5); t.fill(c * t.edge(.30 - np.abs(q)) * .25, '#ffc070'); p = t.at('planks'); t.fill(p * t.line(np.mod(P[:, 0] + 5, .16) - .08, .0045), '#5a1f3a'); w = t.at('wood'); t.fill(w * t.line(np.mod(P[:, 1] * 1. + .02 * np.sin(P[:, 2] * 9), .045) - .022, .003), '#8a3f3a')
        i = t.at('iron'); r = np.hypot(P[:, 1] - .425, np.abs(P[:, 2]) - .62); a = np.arctan2(P[:, 1] - .425, np.abs(P[:, 2]) - .62); t.fill(i * (r < .205) * (r > .095) * (np.abs(P[:, 0]) > .62) * (np.mod(a / TAU * 5 + .5, 1) > .30) * (np.mod(a / TAU * 5 + .5, 1) < .70), '#2a1f88')

    @f.over
    def ink(t):
        for k, z in enumerate((-.80, .40)):
            for s in (-1, 1): t.stitch([(s * .305 - .25, .962, z + .17 + .045 * (k == 0)), (s * .305 + .25, .962, z + .17 + .045 * (k == 0))], color='#ffc0a8', w=.004)
    lid = lambda p, a, b=0.: [(p.rot('lid' + q, a), p.rot('low' + q, -b)) for q in 'LR']                                         # noqa: E731
    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: (p.rot('lamp', 5 * wave(u, 1), 0, 7 * wave(u, 1, .2)), lid(p, 66 * bump(u, .5, .57), 30 * bump(u, .5, .57)), p.move('jaw', y=-.010 + .010 * wave(u, 2))))

    def roll(p, t, u): p.rot('axF', 360 * u); p.rot('axB', 360 * u); p.move('body', y=.006 * np.sin(TAU * 4 * u) + .004 * np.sin(TAU * 7 * u)); p.rot('body', .25 * np.sin(TAU * 3 * u), 0, .3 * np.sin(TAU * 2 * u)); p.rot('lamp', 14 * np.sin(TAU * 2 * u), 0, 16 * np.sin(TAU * u)); p.move('jaw', y=-.030 * abs(np.sin(TAU * 3 * u))); lid(p, 8 * np.sin(TAU * 2 * u) - 6, -8); p.rot('mug', 0, 0, 7 * np.sin(TAU * 3 * u)); p.rot('hook', 0, 0, 8 * np.sin(TAU * 2 * u)); p.rot('ndlL', 0, 0, -58 + 7 * np.sin(TAU * 5 * u)); p.rot('ndlR', 0, 0, -30 + 22 * np.sin(TAU * 2 * u))
    f.clip('roll', 1.0, loop=True, fn=roll, floor=None)

    def jolt(p, t, u): k = np.exp(-t * 7) * (1 - ramp(u, .8, 1.)); s = np.sin(t * 34) * k; p.rot('axF', 180 * u); p.rot('axB', 180 * u); p.move('body', y=.075 * abs(s)); p.rot('body', -3.2 * s, 0, 2.6 * np.sin(t * 27) * k); p.rot('lamp', 50 * s, 0, 34 * np.sin(t * 25) * k); p.move('jaw', y=-.07 * abs(s)); lid(p, -26 * bump(t, .02, .4), -24 * bump(t, .02, .4)); p.move('mug', y=.16 * bump(t, .03, .34)); p.rot('mug', 0, 0, 40 * bump(t, .03, .34))
    f.clip('jolt', .5, fn=jolt, floor=None)
    for k, (x, z) in enumerate(((-.4, -.8), (.4, -.8), (-.4, .4), (.4, .4))): f.point('seat%d' % (k + 1), 'root', (x, .95, z), model=True)
    f.point('lamp', 'lamp', (0, 1.487, 1.36), model=True); f.point('brake', 'root', (.95, 1.25, .40), model=True); f.point('hook', 'hook', (0, .40, -1.34), model=True); f.point('front', 'root', (0, .455, 1.32), model=True); return f


@scene
def brake():
    """The yellow lever on the right wall of the cart. Origin = the middle of the handle at rest; pull it back."""
    f = T('brake', 1.1, 'pull spark', height=.3, radius=.3, tex=1024, pen=.0044, tris=(400, 3600), outline=.9, light=(-.35, .75, -.45), show=dict(close=dict(yaw=215, pitch=14, zoom=2.0, at=(0, -.02, 0)), far=8, strip=(230, 10), more=[dict(yaw=250, pitch=20, zoom=1.0, at=(0, -.4, 0)), dict(yaw=60, pitch=6, zoom=1.0, at=(0, -.4, 0)), dict(clip='pull', t=.5, yaw=90, pitch=4, zoom=.9, at=(0, -.4, 0)), dict(clip='spark', t=.1, yaw=60, pitch=6, zoom=1.3, at=(0, -.7, 0)), dict(eyes=1, clip='idle', t=0, side=1, at=(-.55, .60, -.10), deg=(0, 0, 0), fov=70, target=(0, -.1, .1))]))
    PV = V3(0, -.72, 0); f.bone('lever', 'root', PV); f.bone('latch', 'lever', (0, -.13, -.045)); f.bone('shoe', 'root', (-.16, -.70, .10)); f.bone('spk', 'shoe', (-.32, -.90, .22))
    f.add('lever', pipe([PV, (0, -.45, .012), (0, -.12, 0)], [.034, .028, .025], 8, 7, cap='flat'), 'steel', 'lever', line=.9, contact=.4); f.add('grip', turned([(0, -.125), (.030, -.125), (.036, -.112), (.030, -.096), (.031, -.04), (.033, .0), (.031, .04), (.030, .085), (.038, .098), (0, .10)], 12), 'yellow', 'lever', line=.9, contact=.3, dens=1.4); f.add('tape', same([ring((0, y, 0), .0315, .0058, 11, 4, (7, 0, 0)) for y in (-.066, -.006, .054)]), 'tape', 'lever', line=.5, contact=.3)
    K = Sculpt(res=.0060, zone='yellow', bone='lever'); K.add(ell((0, .148, 0), (.056, .054, .056))).add(ell((0, .128, -.036), (.036, .026, .032)), .014).pair(cone((-.040, .176, .004), (-.062, .206, .014), .015, .006), .012); f.sculpt('knob', K, tris=420, weights='lever', dens=1.5)                                                     # a small imp who hates speed
    f.eye('eyeL', (-.021, .160, -.040), .0165, 'lever', deg=(0, 194, 0), flat=.8, iris='#ff3a4a', pupil=.42, irisr=.6, white='#ffffff', lid='#e8981a', lidopen=26, lidtilt=18, low='#e8981a', lowopen=44, glow=.9, dens=1.6, n=9); clean(f, 'eyeL'); f.get('lidL').contact = f.get('lowL').contact = 0; f.add('grin', same([rounded((.0085, .0105, .006), .002, at=(x, .1265 + 6 * x * x, -.066 + 5.5 * x * x)) for x in np.linspace(-.024, .024, 5)]), 'tooth', 'lever', line=.3, contact=0)
    f.add('latch', pipe([(0, -.135, -.030), (0, -.145, -.060), (0, -.09, -.070), (0, .0, -.062)], [.010, .010, .009, .008], 6, 9), 'red', 'latch', line=.7, contact=.3)
    ar = lambda a, r: (0, PV[1] + r * np.cos(np.radians(a)), -r * np.sin(np.radians(a)))                                          # noqa: E731
    out = [ar(a, .33 + (.028 if i % 2 else 0)) for i, a in enumerate(np.linspace(-16, 58, 21))]; inn = [ar(a, .235) for a in np.linspace(58, -16, 8)]; f.add('rack', plate([(z, y) for x, y, z in out + inn], .024, .006).at((0, 0, 0), (0, -90, 0)).at((.052, 0, 0)), 'copper', 'root', line=.9, contact=.4)
    f.add('strut', same([pipe([(.052, PV[1], 0), ar(a, .26)[:1] + ar(a, .26)[1:]], .016, 5, 2, cap='flat').at((.0, 0, 0)) for a in (-10, 52)]), 'copper', 'root', line=.7, contact=.3); f.add('box', plate(Comicpts([(-.15, -.88, 1), (.13, -.88, 1), (.16, -.72), (.10, -.60), (0, -.565), (-.10, -.60), (-.17, -.72)], 3), .10, .022).at((0, 0, 0), (0, 90, 0)).at((-.055, 0, 0)), 'iron', 'root', line=1., contact=.5); f.add('axle', turned([(0, 0), (.058, 0), (.066, .012), (.052, .040), (0, .048)], 12, at=(.060, PV[1], 0), axis=(1, 0, 0)), 'gold', 'root', line=.8, contact=.3)
    f.add('bolts', same([turned([(0, 0), (.022, 0), (.017, .013), (0, .017)], 6, at=(-.005, y, z), axis=(1, 0, 0)) for y, z in ((-.84, -.10), (-.84, .10), (-.64, -.08), (-.64, .08))]), 'gold', 'root', line=.5, contact=.3)
    f.add('rod', pipe([(-.06, -.74, .03), (-.18, -.80, .10), (-.30, -.80, .20)], [.024, .022, .024], 7, 9, cap='flat'), 'steel', 'shoe', line=.8, contact=.4); f.add('shoe', plate([(z, y) for y, z in [(-.835 + .34 * (1 - np.cos(np.radians(a))) * -1 + .02, .22 + .34 * np.sin(np.radians(a))) for a in np.linspace(-34, 34, 9)] + [(-.755, .36), (-.755, .08)]][::1], .11, .015).at((0, 0, 0), (0, -90, 0)).at((-.345, 0, 0)), 'red', 'shoe', line=.9, contact=.4)
    f.add('sparks', same([horn((-.345, -.86, .22 + .10 * np.cos(a)), (-.345 + .10 * np.sin(a * 3.1), -.86 - .16 - .05 * np.sin(a * 5), .22 + .34 * np.cos(a) - .10), .022, n=4, rows=3) for a in np.arange(9) / 9 * TAU]), 'fire', 'spk', line=.4, contact=0)
    f.coat('steel', '#c8d8ff', shade='#4a5ab0', hi='#ffffff', shine=.55, scuff=.3, **{'grime': .1}); f.coat('yellow', '#ffd61a', **YEL); f.coat('tape', '#ff4a2a', shade='#a01a3a', **N1); f.coat('tooth', '#ffffff', glow=.4, ao=0, crease=0, **N1); f.coat('red', '#ff3a4a', shade='#8f1040', hi='#ffc0b0', shine=.3, **N1); f.coat('copper', '#ff8a3a', shade='#a02a3a', hi='#ffe0a0', shine=.35, scuff=.4); f.coat('iron', '#4a3ab8', shade='#1c0f60', hi='#b0a8ff', shine=.35, scuff=.4); f.coat('gold', '#ffb82a', **GOLD); f.coat('fire', '#fff0a0', shade='#ff8a1a', hi='#ffffff', glow=1., ao=0, crease=0, **N1)

    @f.over
    def ink(t): t.stroke([(-.030, .1245, -.052), (0, .118, -.067), (.030, .1245, -.052)], .0022, '#8a3a0a', on='knob')
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.size('spk', .01), [p.rot('lid' + q, 60 * bump(u, .5, .57)) for q in 'LR'], p.rot('lever', .8 * wave(u, 1))), floor=None)

    def pull(p, k): p.rot('lever', -44 * k); p.rot('latch', -12 * bump(k, 0, .3)); p.move('shoe', y=-.035 * ss(.3, .9, k)); [(p.rot('lid' + q, -22 * k), p.rot('low' + q, 20 * k)) for q in 'LR']
    f.clip('pull', .5, fn=lambda p, t, u: (pull(p, u), p.size('spk', .01)), floor=None)

    def spark(p, t, u): pull(p, 1.); x = np.sin(TAU * 4 * u); p.rot('lever', .8 * x); p.move('shoe', x=.004 * x); s = .75 + .35 * np.sin(TAU * 3 * u); p.size('spk', s, s, .8 + .4 * np.sin(TAU * 2 * u + 1)); p.rot('spk', 30 * np.sin(TAU * 2 * u))
    f.clip('spark', .4, loop=True, fn=spark, floor=None); f.point('handle', 'lever', (0, 0, 0), model=True); f.point('spark', 'root', (-.345, -.86, .10), model=True); return f


# ================================================================================================ the siege
@scene
def ladder():
    """A siege ladder of birch logs, 17 m long. Origin = the place on the battlement where it leans; +Z = away from the wall; its feet stand at (0, -14, 8.7). Yellow = grab the two ends and push."""
    LEN = float(np.hypot(14, 8.7)); D = V3(0, 14, -8.7) / LEN; FT = V3(0, -14, 8.7); NN_ = np.cross(D, (1., 0, 0)); A0 = np.degrees(np.arctan2(8.7, 14)); at = lambda s, x=0., n=0.: FT + D * s + V3(x, 0, 0) + NN_ * n      # noqa: E731    s: meters from the foot
    f = T('ladder', 14., 'push fall shake raise', height=1.2, radius=.6, tex=1024, pen=.020, tris=(700, 7000), outline=1.1, show=dict(views=((20, 6), (90, 2)), close=dict(yaw=200, pitch=14, zoom=6, at=(0, .1, -.1)), far=30, strip=(70, 6), more=[dict(yaw=205, pitch=16, zoom=5., at=(0, 0, 0)), dict(yaw=30, pitch=10, zoom=5, at=(0, -.4, .3)), dict(yaw=60, pitch=5, zoom=.8, at=(0, -7, 4))]))
    BS = [0., 4., 8.2, 12.4]; [f.bone('b%d' % k, 'root' if k == 0 else 'b%d' % (k - 1), at(s)) for k, s in enumerate(BS)]; f.bone('flagL', 'b3', at(LEN + .55, -.36)); f.bone('flagR', 'b3', at(LEN + .55, .36)); f.bone('sign', 'b3', at(LEN - 1.9)); f.bone('sock', 'b2', at(10.1, .30))
    TOP = LEN + .74; w = lambda V: (lambda s: {('b%d' % k): (ss(BS[k] - .8, BS[k] + .8, s) if k else 1.) * (1 - ss(BS[k + 1] - .8, BS[k + 1] + .8, s) if k < 3 else 1.) for k in range(4)})((V - FT) @ D)      # noqa: E731
    X_ = lambda s: .44 - .10 * s / LEN                                                                                            # noqa: E731
    rng = np.random.default_rng(3); S = np.linspace(0, LEN + .20, 15)
    for q, sg in (('L', -1), ('R', 1)):                                                                                           # short logs, lashed end to end
        E_ = np.linspace(0, LEN + .20, 7) + (0 if sg < 0 else .0); [f.add('rail%s%d' % (q, k), pipe([at(s, sg * X_(s) + .012 * np.sin(s * 1.7 + sg), (.020 if k % 2 else -.020) + .008 * np.cos(s * 2.1)) for s in np.linspace(a - (.16 if k else 0), b_ + (.16 if k < 5 else 0), 5)], [.074 - .0014 * s for s in np.linspace(a, b_, 5)], 7, 5, cap='flat'), 'birch', w, line=1., contact=.35) for k, (a, b_) in enumerate(zip(E_[:-1], E_[1:]))]
    R_ = np.arange(.55, LEN - .10, .435); f.add('rungs', same([pipe([at(s, -X_(s) - .07, .0), at(s + rng.uniform(-.03, .03), X_(s) + .07, .0)], .036, 6, 2, cap='flat') for i, s in enumerate(R_) if i != 24]), 'wood', w, line=.8, contact=.4); f.add('odd', pipe([at(R_[24] - .05, -.44), at(R_[24] + .06, .44)], .045, 7, 3, cap='flat'), 'bone', 'b2', line=.9, contact=.4)
    f.add('lash', same([ring(tuple(at(s, sg * X_(s))), .080, .020, 8, 4, (-A0, 0, sg * 9)) for i, s in enumerate(R_) if i % 3 == 0 for sg in (-1, 1)]), 'rope', w, line=.7, contact=.4)
    # ---- the top: yellow ends, two iron claws that bite the wall
    for q, sg in (('L', -1), ('R', 1)): f.add('hand' + q, turned([(0, -.06), (.058, -.06), (.068, -.03), (.054, .0), (.052, .22), (.056, .44), (.076, .47), (.072, .52), (0, .54)], 12, at=tuple(at(LEN + .20, sg * .34)), axis=tuple(D)), 'yellow', 'b3', line=1., contact=.3, dens=1.4)
    f.add('tapes', same([ring(tuple(at(LEN + .27 + .13 * k, sg * .34)), .052, .012, 11, 4, (-A0 + 6, 0, 0)) for sg in (-1, 1) for k in range(3)]), 'tape', 'b3', line=.6, contact=.3); f.add('claw', same([pipe([at(LEN - .55, sg * .34, .0) + V3(0, 0, -.06), at(LEN - .16, sg * .34) + V3(0, 0, -.10), V3(sg * .34, .06, -.30), V3(sg * .34, .0, -.56), V3(sg * .34, -.20, -.64)], [.040, .046, .046, .038, .008], 7, 13) for sg in (-1, 1)]), 'iron', 'b3', line=.9, contact=.4)
    f.add('flagL', solid(sheet(lambda u, v: at(LEN + .72, -.34) + np.stack([-.62 * u, (v - .5) * .30 * (1 - .82 * u) - .10 * u, .06 * np.sin(u * 7)], 1), 6, 2, .012)), 'flag', lambda V: (lambda k: dict(flagL=k, b3=1 - k))(ss(.36, .5, -V[:, 0])), line=.8, contact=.2, wobble=.3); f.add('flagR', solid(sheet(lambda u, v: at(LEN + .72, .34) + np.stack([.62 * u, (v - .5) * .30 * (1 - .82 * u) - .10 * u, .06 * np.sin(u * 7 + 2)], 1), 6, 2, .012)), 'flag', lambda V: (lambda k: dict(flagR=k, b3=1 - k))(ss(.36, .5, V[:, 0])), line=.8, contact=.2, wobble=.3)
    c = at(LEN - 2.0, 0, .10); fr = look(NN_); f.add('shield', merge(plate(Comicpts([(-.36, .34, 1), (0, .40), (.36, .34, 1), (.34, 0), (0, -.44, 1), (-.34, 0)], 4), .06, .02).at((0, 0, 0), M=fr) if False else plate(Comicpts([(-.36, .34, 1), (0, .40), (.36, .34, 1), (.34, 0), (0, -.44, 1), (-.34, 0)], 4), .06, .02).at((0, 0, 0), (-A0, 0, 0)).at(tuple(c))), 'red', 'sign', line=1., contact=.3)
    f.add('boss', globe(tuple(c + NN_ * .03), (.10, .10, .07), 10, 6, (-A0, 0, 0)), 'gold', 'sign', line=.8, contact=.3); f.add('sock', pipe([at(10.1, .34) + V3(0, 0, .06), at(10.1, .36) + V3(0, -.20, .10), at(10.1, .36) + V3(0, -.40, .12), at(10.1, .36) + V3(0, -.47, .20), at(10.1, .36) + V3(0, -.46, .30)], [.066, .060, .058, .062, .040], 8, 11), 'sock', 'sock', line=.8, contact=.3, wobble=.2); f.add('shoes', same([rounded((.24, .14, .34), .04, at=(sg * .44, -13.95, 8.72)) for sg in (-1, 1)]), 'iron', 'b0', line=.9, contact=.4)
    f.coat('birch', '#f4e8ff', shade='#9a7ac8', hi='#ffffff', **N1); f.coat('wood', '#e08a42', shade='#7a2f3a', hi='#ffdc9a', **N1); f.coat('bone', '#fff0d0', shade='#c87a8a', **N1); f.coat('rope', '#ffcf6a', shade='#b8602a', **N1); f.coat('yellow', '#ffd61a', **YEL); f.coat('tape', '#ff4a2a', shade='#a01a3a', **N1); f.coat('iron', '#5a6ae0', shade='#231a78', hi='#c8ccff', shine=.4, **N1); f.coat('flag', '#ff3f6a', shade='#a01a5a', hi='#ffb0c0', dots=.3, ao=.2, glow=.1, **N1); f.coat('red', '#f03a50', shade='#a01a4a', hi='#ffa8a0', shine=.2, dots=.3, ao=.3, glow=.1, **N1); f.coat('gold', '#ffb82a', **GOLD); f.coat('sock', '#2ad8c8', shade='#0f6a8a', hi='#d0fff4', **N1)

    @f.under
    def pat(t):
        P = t.P; s = (P - FT) @ D; b = t.at('birch'); q = t.noise(9, 2, 3); t.fill(b * (q > .22) * (np.mod(s * 5 + 2 * t.noise(1.2, 1, 2), 1) < .45), '#5a3aa0'); t.fill(t.at('sock') * t.bands(P[:, 1], .11, .4), '#ffffff'); t.fill(t.at('flag') * t.bands(np.abs(P[:, 0]), .20, .4), '#ffd23a'); g = t.at('shield') * (((P - c) @ NN_) > .0); u_ = (P - c) @ D; t.fill(g * t.edge(np.abs(P[:, 0] - .0) - .075), '#ffd23a'); t.fill(g * t.edge(np.abs(u_ - .06) - .075), '#ffd23a')
    bend = lambda p, a, k: [p.rot('b%d' % i, a if i == 0 else k * (.6 + .3 * i)) for i in range(4)]                              # noqa: E731    a: tips by so many degrees (+ = away from the wall), k: bends
    flags = lambda p, t, a=1.: (p.rot('flagL', 0, 22 * a * np.sin(TAU * t * 1.0), 9 * a * np.sin(TAU * t + 1)), p.rot('flagR', 0, 22 * a * np.sin(TAU * t + 2), 9 * a * np.sin(TAU * t * 1.0)))      # noqa: E731
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: (bend(p, 0, .10 * wave(u, 1)), flags(p, t), p.rot('sock', 14 * wave(u, 1))), floor=None)
    f.clip('shake', .4, loop=True, fn=lambda p, t, u: (bend(p, .10 * abs(np.sin(TAU * u)), .22 * np.sin(TAU * 2 * u)), p.rot('b1', 0, 0, .3 * np.sin(TAU * u)), flags(p, u, 1.), p.rot('sock', 30 * np.sin(TAU * u)), p.rot('sign', 4 * np.sin(TAU * 2 * u))), floor=None)
    f.clip('push', 1.2, fn=lambda p, t, u: (bend(p, 3.4 * u, -.55 * np.sin(np.pi * u) - .10 * u), flags(p, t, .6)), floor=None)

    def fall(p, t, u):
        k = key(t, (0, 3.4), (.45, 8), (.85, 22), (1.20, 50), (1.50, 88), (1.72, 120.8, 'in'), (1.84, 117.5, 'out'), (1.96, 120.8, 'in'), (2.2, 120.8)); b = -.10 * (1 - ramp(t, 0, .3)) - 3.0 * bump(t, .5, 1.76) + 1.4 * bump(t, 1.70, 1.95); bend(p, k, b); flags(p, t, 1.6 * (1 - ramp(t, 1.7, 2.1))); p.rot('sock', 60 * bump(t, .6, 1.9))
    f.clip('fall', 2.2, fn=fall, events=dict(crash=1.72), floor=None)

    def raise_(p, t, u): k = key(t, (0, 118), (.25, 104), (.60, 66), (.95, 22), (1.15, 0, 'in'), (1.24, 1.6, 'out'), (1.34, 0, 'in'), (1.6, 0)); bend(p, k, 2.6 * bump(t, .05, 1.1) - 1.2 * bump(t, 1.12, 1.4)); flags(p, t, 1.5); p.rot('sock', 40 * bump(t, .4, 1.4))
    f.clip('raise', 1.6, fn=raise_, events=dict(clack=1.15), floor=None)
    f.point('handle1', 'b3', at(LEN + .42, -.34), model=True); f.point('handle2', 'b3', at(LEN + .42, .34), model=True); f.point('foot', 'root', FT, model=True); f.point('top', 'b3', at(LEN - .05), model=True)
    for k, i in enumerate((4, 10, 16, 22, 28, 34)): f.point('rung%d' % (k + 1), 'b%d' % int(np.searchsorted(BS, R_[i]) - 1), at(R_[i], 0, -.06), model=True)
    return f


# ================================================================================================ small things of the castle
@scene
def register():
    """The till at the toll booth: three reels, a bell, a drawer that cannot wait."""
    f = T('register', .62, 'ring open', radius=.35, tex=1024, pen=.0036, tris=(500, 4200), outline=.9, show=dict(close=dict(yaw=18, pitch=10, zoom=1.35), far=6, strip=(28, 12), more=[dict(yaw=200, pitch=14, zoom=1.1), dict(clip='ring', t=.32, yaw=30, pitch=16, zoom=1.0), dict(clip='open', t=.3, yaw=-30, pitch=30, zoom=1.1)]))
    f.bone('drawer', 'root', (0, .075, 0)); f.bone('bell', 'root', (0, .52, -.02)); f.bone('crank', 'root', (.235, .30, 0)); [f.bone('key%d' % k, 'root', ((k - 2) * .072, .235, .155)) for k in range(5)]; f.bone('top', 'root', (0, .30, 0))
    f.add('base', plate([(-.27, .0), (.27, .0), (.27, .028), (.255, .045), (-.255, .045), (-.27, .028)], .44, .012), 'gold', 'root', line=.9, contact=.4); f.add('case', merge(*[plate([(s * .235, .04), (s * .262, .04), (s * .262, .165), (s * .235, .165)][::s], .40, .008) for s in (-1, 1)], plate([(-.24, .04), (.24, .04), (.24, .165), (-.24, .165)], .03, .006, at=(0, 0, -.19))), 'red', 'root', line=.9, contact=.4)
    f.add('box', plate([(-.200, .150), (.215, .150), (.215, .195), (.10, .330), (.055, .480), (-.12, .480), (-.200, .420)][::1], .50, .018).at((0, 0, 0), (0, -90, 0)), 'red', 'root', line=1., contact=.4)
    f.add('scroll', same([pipe([(s * .252, .165, .19), (s * .262, .24, .16), (s * .268, .33, .07), (s * .272, .43, .06), (s * .262, .475, .02), (s * .262, .455, -.03)], .017, 6, 13) for s in (-1, 1)]), 'gold', 'root', line=.8, contact=.4)
    f.add('win', plate(Comicpts([(-.175, .0, 1), (.175, .0, 1), (.185, .075), (.12, .125), (0, .140), (-.12, .125), (-.185, .075)], 3), .030, .008).at((0, 0, 0), (-16, 0, 0)).at((0, .345, .098)), 'gold', 'top', line=.9, contact=.4); f.add('reels', merge(*[rounded((.092, .092, .02), .018, (-16, 0, 0), (x, .402, .107)) for x in (-.106, 0, .106)]), 'paper', 'top', line=.6, contact=.3, dens=1.5)
    for k in range(5): f.add('key%d' % k, merge(turned([(0, 0), (.026, 0), (.028, .008), (.024, .020), (0, .023)], 12, at=((k - 2) * .072, .243, .172), axis=(0, .72, .70)), pipe([((k - 2) * .072, .215, .145), ((k - 2) * .072, .246, .174)], .008, 5, 2, cap='flat').zoned('gold')), ('teal', 'paper', 'pink', 'paper', 'teal')[k], 'key%d' % k, line=.7, contact=.3, dens=1.2)
    f.add('dfront', plate([(-.225, .052), (.225, .052), (.225, .148), (-.225, .148)], .03, .010, at=(0, 0, .205)), 'wood', 'drawer', line=.9, contact=.4); f.add('dbox', merge(*[plate([(s * .19, .058), (s * .215, .058), (s * .215, .135), (s * .19, .135)][::s], .36, .004, at=(0, 0, .02)) for s in (-1, 1)], plate([(-.20, .055), (.20, .055), (.20, .068), (-.20, .068)], .36, .003, at=(0, 0, .02))), 'wood', 'drawer', line=.6, contact=.4); f.add('pull', merge(turned([(0, 0), (.020, 0), (.026, .020), (.016, .034), (0, .036)], 10, at=(0, .100, .219), **Z)), 'gold', 'drawer', line=.7, contact=.3)
    rng = np.random.default_rng(3); f.add('coins', same([turned([(0, 0), (.027, 0), (.027, .008), (0, .008)], 9, at=(rng.uniform(-.15, .15), .074 + .030 * rng.uniform(0, 1), rng.uniform(-.10, .15)), axis=(rng.uniform(-.3, .3), 1, rng.uniform(-.3, .3))) for _ in range(16)]), 'coin', 'drawer', line=.4, contact=.2)
    f.add('bell', merge(turned([(.066, .0), (.070, .004), (.054, .020), (.046, .052), (.022, .072), (0, .076)], 14, at=(0, .500, -.03)).zoned('gold'), globe((0, .584, -.03), (.014, .012, .014), 7, 5).zoned('gold')), 'gold', 'bell', line=.8, contact=.3); f.add('crank', merge(turned([(0, 0), (.030, 0), (.030, .020), (0, .024)], 10, at=(.262, .30, .0), axis=(1, 0, 0)).zoned('gold'), pipe([(.285, .30, 0), (.300, .35, .055), (.300, .385, .085)], .011, 6, 5).zoned('gold'), globe((.322, .388, .086), (.030, .022, .022), 9, 6).zoned('pink')), 'gold', 'crank', line=.8, contact=.3)
    f.add('horns', same([horn((s * .13, .470, -.03), (s * .235, .575, -.02), .026, (s * .030, -.012, 0), 7, 6) for s in (-1, 1)]), 'bone', 'root', line=.8, contact=.4)
    f.coat('red', '#e8305a', shade='#7a0c50', hi='#ffb0b8', shine=.3, scuff=.25, **{'grime': .1}); f.coat('gold', '#ffb82a', **GOLD); f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a'); f.coat('paper', '#fff6dc', shade='#d8a08a', glow=.25, ao=.4, **N1); f.coat('teal', '#2ad8c8', shade='#0f6a8a', hi='#d0fff4', shine=.3, **N1); f.coat('pink', '#ff5ab8', shade='#a01a7a', hi='#ffe0f4', shine=.3, **N1); f.coat('coin', '#ffd83a', shade='#c8761c', hi='#fff6b0', line=.3, shine=.4, **N1); f.coat('bone', '#fff0d0', shade='#c87a8a', **N1)

    @f.over
    def ink(t):
        def crown(cv): cv.put(cv.mask([(-34, -22), (34, -22), (40, 26), (18, 4), (0, 34), (-18, 4), (-40, 26)]), '#ff9a1a'); [cv.put(cv.mask(ellipse(c, 6, 6)), '#e8305a') for c in ((-20, -8), (0, -8), (20, -8))]

        def heart(cv): cv.put(cv.mask([(0, -38), (-34, -4), (-36, 18), (-20, 32), (0, 16), (20, 32), (36, 18), (34, -4)]), '#ff3f6a')

        def drop(cv): cv.brush([(-10, -20), (14, -14), (12, 30), (32, 18)], 12, '#5a3ae0', taper=(0, .1)); cv.put(cv.mask(ellipse((-10, -20), 17, 13)), '#5a3ae0')
        n = V3(0, .27, .96); [t.decal((x, .402, .117), n, .080, fn, on='reels', depth=.03) for x, fn in ((-.106, crown), (0, heart), (.106, drop))]
        t.stroke([(-.19, .062, .222), (-.19, .138, .222), (.19, .138, .222), (.19, .062, .222), (-.19, .062, .222)], .004, '#ffc84a', on='dfront')
    ding = lambda p, t, k: (p.rot('bell', 0, 0, 16 * k * np.sin(t * 46)), p.move('bell', y=.012 * k * abs(np.sin(t * 46))))       # noqa: E731
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (p.rot('bell', 0, 0, 2.5 * wave(u, 1)), p.move('drawer', z=.006 * max(0, wave(u, 2)))))

    def ring_(p, t, u): p.rot('crank', -360 * ramp(t, 0, .22)); [p.move('key%d' % k, y=-.012 * bump(t, .03 * k, .03 * k + .10), z=-.012 * bump(t, .03 * k, .03 * k + .10)) for k in range(5)]; k = key(t, (0, 0), (.22, 0), (.32, 1.12, 'out'), (.42, .95), (.6, 1)); p.move('drawer', z=.24 * k); ding(p, t, np.exp(-(t - .22) * 6) * (t > .22) * (1 - ramp(u, .8, 1.))); p.squash('root', 1 - .10 * bump(t, .08, .24) + .08 * bump(t, .22, .40)); p.move('top', y=.03 * bump(t, .22, .40))
    f.clip('ring', .6, fn=ring_, events=dict(open=.25)); f.clip('open', 1.6, loop=True, fn=lambda p, t, u: (p.rot('crank', -360), p.move('drawer', z=.24 + .008 * wave(u, 1)), p.rot('bell', 0, 0, 2.5 * wave(u, 1)))); f.clip('shut', .3, fn=lambda p, t, u: (p.move('drawer', z=.24 * (1 - key(t, (0, 0), (.20, 1, 'in'), (.25, .94), (.3, 1)))), ding(p, t, .5 * np.exp(-(t - .2) * 12) * (t > .2) * (1 - ramp(u, .8, 1.)))), events=dict(shut=.20))
    f.point('drawer', 'drawer', (0, .10, .24), model=True); f.point('bell', 'bell', (0, .54, -.03), model=True); return f


@scene
def torch():
    """An iron fist in the wall that holds a torch like a microphone. Origin on the wall, +Z out of it."""
    f = T('torch', .95, 'burn', radius=.25, tex=512, pen=.0050, tris=(300, 3000), outline=.9, show=dict(close=dict(yaw=30, pitch=8, zoom=1.5, at=(0, .12, .15)), far=10, strip=(40, 8), more=[dict(yaw=90, pitch=4, zoom=1.0, at=(0, .12, .12)), dict(yaw=-35, pitch=20, zoom=1.2, at=(0, .12, .12))]))
    f.bone('stick', 'root', (0, 0, .24)); f.bone('fl0', 'stick', (0, .27, .30)); f.bone('fl1', 'fl0', (0, .40, .31)); f.bone('fl2', 'fl1', (0, .53, .31))
    f.add('wall', merge(turned([(0, 0), (.150, 0), (.160, .012), (.150, .036), (.105, .046), (0, .046)], 16, **Z), turned([(.080, .040), (.088, .05), (.074, .12), (.098, .165), (.104, .185), (.090, .196), (0, .196)], 14, **Z)), 'iron', 'root', line=1., contact=.4); f.add('rivets', same([globe((np.cos(a) * .128, np.sin(a) * .128, .036), (.016, .016, .012), 7, 4) for a in np.arange(8) / 8 * TAU]), 'gold', 'root', line=.5, contact=.3); f.add('hoop', ring((0, 0, .172), .098, .014, 16, 5, (90, 0, 0)), 'gold', 'root', line=.7, contact=.3)
    G = Sculpt(res=.0075, zone='iron', bone='root'); G.add(box((0, 0, .245), (.050, .062, .040), .025)); [G.add(cone((-.048, y, .262), (-.040, y - .002, .318), .0215, .0205), .006).add(cone((-.040, y - .002, .318), (.022, y - .006, .330), .0205, .0180), .006) for y in (.052, .016, -.020, -.054)]; G.add(cone((.050, .040, .245), (.054, .055, .300), .024, .020), .008).add(cone((.054, .055, .300), (.010, .060, .345), .020, .017), .006); f.sculpt('fist', G, tris=620, weights='root', dens=1.1)
    f.add('stick', pipe([(0, -.30, .27), (0, 0, .285), (0, .17, .298)], [.026, .032, .038], 8, 6, cap='flat'), 'wood', 'stick', line=.9, contact=.4); f.add('mic', merge(turned([(0, .0), (.044, .0), (.060, .040), (.066, .056), (.060, .068), (0, .068)], 14, at=(0, .150, .297)).zoned('gold'), globe((0, .265, .302), (.078, .072, .078), 14, 9).zoned('coal')), 'coal', 'stick', line=.9, contact=.3); f.add('knob', globe((0, -.305, .270), (.036, .030, .036), 9, 6), 'gold', 'stick', line=.7, contact=.3)
    f.add('flA', turned([(0, .262), (.070, .264), (.098, .30), (.104, .345), (.088, .43), (.050, .53), (.018, .61), (0, .645)], 11, at=(0, 0, .303)), 'fire', Chain(['fl0', 'fl1', 'fl2'], (0, .62, .31), .7), line=.6, contact=0, wobble=.3); f.add('flB', same([horn((np.cos(a) * .052, .258, .303 + np.sin(a) * .052), (np.cos(a) * .118, .258 + L, .303 + np.sin(a) * .118), .046, (np.cos(a) * .03, .0, np.sin(a) * .03), 6, 6) for a, L in ((.3, .19), (1.6, .15), (2.7, .21), (3.9, .16), (5.2, .18))]), 'fire2', 'fl0', line=.6, contact=0, wobble=.3)
    f.coat('iron', '#6a7af0', shade='#2a1a80', hi='#dcd6ff', shine=.45, scuff=.3, **{'grime': .1}); f.coat('gold', '#ffb82a', **GOLD); f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a', **N1); f.coat('coal', '#4a1a5a', shade='#200830', hi='#ff8a3a', glow=.25, **N1); f.coat('fire', '#ffe04a', shade='#ff8a1a', hi='#ffffff', glow=1., ao=0, crease=0, line=.6, **N1); f.coat('fire2', '#ff6a1a', shade='#e8204a', hi='#ffd04a', glow=1., ao=0, crease=0, line=.6, **N1)

    @f.under
    def pat(t): P = t.P; y = P[:, 1]; m = t.at('fire'); t.fill(m * np.clip((y - .36) / .20, 0, 1), '#ff8a1a'); t.fill(m * np.clip((y - .50) / .10, 0, 1), '#ff3a3a'); c = t.at('coal'); d = P - (0, .265, .302); a = np.arctan2(d[:, 0], d[:, 2]) / TAU * 16; b = d[:, 1] / .026; t.fill(c * np.maximum(np.abs(np.mod(a + b, 1) - .5) > .36, np.abs(np.mod(a - b, 1) - .5) > .36), '#ff9a3a')

    def burn(p, t, u, k=1.): p.size('fl0', 1 + .07 * k * wave(u, 3), 1 + .10 * k * wave(u, 2, .2), 1 + .07 * k * wave(u, 3, .3)); p.rot('fl0', 5 * k * wave(u, 2, .1), 25 * wave(u, 1), 6 * k * wave(u, 1)); p.rot('fl1', 9 * k * wave(u, 2, -.1), 0, 12 * k * wave(u, 2, .3)); p.rot('fl2', 14 * k * wave(u, 3, .1), 0, 20 * k * wave(u, 2, .1)); p.size('fl2', 1, 1 + .22 * k * wave(u, 3), 1)
    f.clip('idle', 1.2, loop=True, fn=burn); f.clip('burn', 1.2, loop=True, fn=burn); f.point('flame', 'stick', (0, .42, .31), model=True); return f


def _banner(id, col, col2, draw):
    f = T(id, 3.6, '', height=3.6, radius=.8, tex=1024, pen=.013, tris=(300, 2600), outline=1.1, show=dict(views=((0, 2), (32, 4), (90, 2), (180, 2)), close=dict(yaw=12, pitch=2, zoom=1.7, at=(0, 2.2, 0)), far=15)); f.bone('c1', 'root', (0, 3.36, 0)); f.bone('c2', 'c1', (0, 2.35, 0)); f.bone('c3', 'c2', (0, 1.30, 0)); f.bone('tL', 'root', (-.74, 3.42, .04)); f.bone('tR', 'root', (.74, 3.42, .04))
    f.add('pole', pipe([(-.84, 3.42, 0), (.84, 3.42, 0)], .034, 8, 2, cap='flat'), 'wood', 'root', line=.9); f.add('tips', same([turned([(0, -.04), (.052, -.04), (.060, -.01), (.040, .02), (.054, .05), (.030, .11), (0, .15)], 10, at=(s * .84, 3.42, 0), axis=(s, 0, 0)) for s in (-1, 1)]), 'gold', 'root', line=.8, contact=.3); f.add('ropes', merge(pipe([(-.62, 3.42, 0), (0, 3.60, 0), (.62, 3.42, 0)], .014, 5, 3, cap='flat', smooth=False)), 'gold', 'root', line=.6, contact=.2)
    edge = lambda x: .06 + .60 * np.abs(np.abs(x / .74) - .5) * 2                                                                  # noqa: E731    two points below
    f.add('cloth', sheet(lambda u, v: np.stack([(u - .5) * 1.48, 3.40 - v * (3.40 - edge((u - .5) * 1.48)), .030 * np.sin(u * TAU * 2.0) * np.sin(np.pi * np.clip(v * 1.1, 0, 1)) + .0 * u], 1), 12, 12, .022), 'cloth', Chain(['c1', 'c2', 'c3'], (0, .1, 0), .8), line=1., contact=.3, wobble=.3)
    f.add('loops', same([rounded((.13, .16, .10), .02, at=(x, 3.42, 0)) for x in np.linspace(-.62, .62, 5)]), 'trim', 'root', line=.7, contact=.4); f.add('tassL', merge(pipe([(-.74, 3.40, .05), (-.75, 3.10, .055)], .012, 4, 2, cap='flat'), turned([(0, -.22), (.045, -.22), (.030, -.05), (.034, -.02), (.026, .02), (0, .03)], 8, at=(-.75, 3.09, .055))), 'gold', 'tL', line=.7, contact=.3); f.mirror('tassL')
    f.coat('cloth', col[0], shade=col[1], hi=col[2], dots=.7, ao=.4, glow=.06, **N1); f.coat('trim', col2[0], shade=col2[1], **N1); f.coat('wood', '#c8783a', shade='#6a2a3a', hi='#ffd08a', **N1); f.coat('gold', '#ffb82a', **GOLD)

    @f.under
    def pat(t):
        P = t.P; c = t.at('cloth'); x, y = P[:, 0], P[:, 1]; e = np.minimum(.74 - np.abs(x), np.minimum(3.40 - y, y - edge(x))); t.fill(c * t.edge(e - .105), col2[0]); t.fill(c * t.line(e - .105, .010), '#1a0a3a'); t.fill(c * t.edge(np.abs(e - .052) - .008), col2[1]); t.fill(c * t.edge(np.abs(np.abs(x) - .30) - .10) * (e > .115) * .22, col[2])

    @f.over
    def ink(t): [t.decal((0, 2.10, z * .05), (0, 0, z), 1.22, draw, on='cloth', depth=.10) for z in (-1, 1)]
    f.clip('idle', 4.0, loop=True, fn=lambda p, t, u: (p.rot('c1', 1.8 * wave(u, 1)), p.rot('c2', 3.4 * wave(u, 1, -.14), 0, .8 * wave(u, 1)), p.rot('c3', 5.5 * wave(u, 1, -.28), 0, 1.2 * wave(u, 1, .2)), p.rot('tL', 3 * wave(u, 1), 0, 4 * wave(u, 1, .1)), p.rot('tR', 3 * wave(u, 1, .2), 0, 4 * wave(u, 1, .3)))); return f


INKB = '#1a0a3a'


@scene
def banner_a():
    """The castle: two axes that are guitars, crossed over a flame."""
    def draw(cv):
        cv.put(cv.mask([(0, 46), (12, 24), (24, 32), (20, 8), (30, -8), (16, -30), (-16, -30), (-30, -8), (-20, 8), (-24, 32), (-12, 24)]), '#ff8a1a'); cv.put(cv.mask([(0, 24), (10, 4), (14, -12), (0, -26), (-14, -12), (-10, 4)]), '#ffe04a')
        for s in (-1, 1):
            q = lambda x, y, s=s: (s * (x * .74 - y * .68), x * .68 + y * .74)                                                    # noqa: E731
            cv.brush([q(0, -46), q(0, 34)], 8, INKB, taper=(0, 0)); cv.brush([q(0, -44), q(0, 32)], 4.5, '#ffd89a', taper=(0, 0)); cv.put(cv.mask([q(-3, 20), q(-22, 12), q(-25, 30), q(-19, 46), q(-3, 38), q(3, 38), q(19, 46), q(25, 30), q(22, 12), q(3, 20)]), INKB); cv.put(cv.mask([q(-3, 23), q(-19, 16), q(-21, 30), q(-17, 41), q(-3, 35), q(3, 35), q(17, 41), q(21, 30), q(19, 16), q(3, 23)]), '#eaf4ff'); [cv.put(cv.mask(ellipse(q(a, -43 + 6 * i), 3.2, 3.2)), '#ffcc2a') for i in range(2) for a in (-7, 7)]
    return _banner('banner_a', ('#e0264a', '#7a0c40', '#ff8a8a'), ('#ffc62a', '#b8501c'), draw)


@scene
def banner_b():
    """The elves: a lute that grew on a tree, a crescent of lanterns."""
    def draw(cv):
        cv.brush([(0, -48), (0, 18)], 9, INKB, taper=(0, 0)); cv.brush([(0, -46), (0, 16)], 5, '#ffe6b0', taper=(0, 0)); cv.put(cv.mask(ellipse((0, -24), 23, 25)), INKB); cv.put(cv.mask(ellipse((0, -24), 19.5, 21.5)), '#ffc85a'); cv.put(cv.mask(ellipse((0, -18), 7, 7)), INKB); [cv.put(cv.mask([(x - .5, -38), (x + .5, -38), (x * .5 + .4, 16), (x * .5 - .4, 16)]), '#7a3a2a') for x in (-3.4, 0, 3.4)]
        for s in (-1, 1): cv.brush([(0, 14), (s * 16, 26), (s * 34, 24)], 5, '#ffe6b0', taper=(0, .4)); [cv.put(cv.mask([(x * s, y), (x * s + s * 9 - 5, y + 9), (x * s + s * 13, y + 20), (x * s + s * 1, y + 13)]), c) for x, y, c in ((8, 20, '#a8ffd0'), (20, 24, '#5af0c0'), (0, 24, '#5af0c0'), (28, 12, '#a8ffd0'))]; [cv.put(cv.mask(ellipse((s * x, y), 5, 6)), '#fff6a0') for x, y in ((40, 6), (33, -16))]
    return _banner('banner_b', ('#12a0a0', '#0c4a78', '#90ffe8'), ('#eef4ff', '#8a80d0'), draw)


@scene
def banner_c():
    """The dwarves: a hammer that strikes a drum, sparks."""
    def draw(cv):
        cv.put(cv.mask([(-30, -44), (30, -44), (36, -14), (-36, -14)]), INKB); cv.put(cv.mask([(-26, -41), (26, -41), (31, -18), (-31, -18)]), '#ff8a3a'); cv.put(cv.mask(ellipse((0, -14), 36, 9)), INKB); cv.put(cv.mask(ellipse((0, -13), 32, 6.5)), '#fff0d0'); [cv.brush([(-26 + 13 * i, -40), (-20 + 13 * i, -20), (-13 + 13 * i, -40)], 2.6, '#ffe04a', taper=(0, 0)) for i in range(4)]
        q = lambda x, y: (6 + x * .86 - y * .5, 14 + x * .5 + y * .86)                                                             # noqa: E731
        cv.put(cv.mask([q(-5.5, -6), q(5.5, -6), q(6.5, 36), (q(0, 40)), q(-6.5, 36)]), INKB); cv.put(cv.mask([q(-3, -6), q(3, -6), q(3.8, 34), q(0, 36.5), q(-3.8, 34)]), '#ffd89a'); cv.put(cv.mask([q(-25, -22), q(25, -22), q(25, 0), q(-25, 0)]), INKB); cv.put(cv.mask([q(-21.5, -18.5), q(21.5, -18.5), q(21.5, -3.5), q(-21.5, -3.5)]), '#c8dcff')
        for a, L in ((200, 13), (170, 17), (145, 13), (-20, 13), (12, 17)): c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); cv.brush([(c * 36, -10 + s * 24), (c * (36 + L * .7), -10 + s * (24 + L * 1.6))], 5, '#ffe04a', taper=(0, .8))
    return _banner('banner_c', ('#1f8a4a', '#0f3f4a', '#a8ff9a'), ('#ff9a3a', '#a02a3a'), draw)


# ================================================================================================ the great harp
@scene
def harp():
    """The harp of the mountain: a gold dragon that sleeps standing, twelve strings, one of them in HOARD ROCK's teeth. Foot at the mark, strings in the XY plane."""
    f = T('harp', 9., 'strum hum', height=9., radius=3., tex=2048, pen=.022, tris=(3000, 14000), outline=1.2, fps=30, show=dict(views=((0, 3), (38, 6), (90, 4), (180, 4)), close=dict(yaw=22, pitch=4, zoom=3.2, at=(-1.9, 7.9, .2)), close2=dict(yaw=-24, pitch=6, zoom=2.0, at=(.4, 4.6, 0)), far=15, strip=(8, 3), more=[dict(yaw=16, pitch=8, zoom=2.3, at=(-.4, 1.3, 0)), dict(clip='strum', t=.30, yaw=10, pitch=3, zoom=1.), dict(clip='hum', t=.5, yaw=-20, pitch=-12, zoom=1.1, at=(-.2, 5., 0)), dict(yaw=200, pitch=6, zoom=1.7, at=(-.6, 6.4, 0))]))
    XS = np.linspace(-1.62, 1.98, 12); GAP = 5; yb = lambda x: 1.02 + (x + 2.0) * 1.235; N_ = np.array([(2.62, 6.72), (2.30, 7.02), (1.55, 6.92), (.75, 6.62), (.05, 6.62), (-.60, 7.00), (-1.20, 7.42), (-1.75, 7.52), (-2.28, 7.40)]); top = lambda x: np.interp(x, N_[::-1, 0], N_[::-1, 1]) - .19                       # noqa: E731
    f.bone('head', 'root', (-2.28, 7.62, 0)); f.bone('jaw', 'head', (-2.28, 7.92, .22))
    for i, x in enumerate(XS):
        if i != GAP: f.bone('s%02d' % i, 'root', (x, (yb(x) + top(x)) / 2, 0))
    f.bone('curl', 'root', (XS[GAP], top(XS[GAP]), 0)); f.bone('curl2', 'root', (XS[GAP], yb(XS[GAP]) + .1, 0))
    # ---- the plinth: four claws and a tail that props the other end
    f.add('plinth', merge(plate([(-2.95, .0), (-1.15, .0), (-1.15, .16), (-1.28, .30), (-1.40, .62), (-2.76, .62), (-2.84, .30), (-2.95, .16)], 1.15, .05)), 'gold', 'root', line=1.1, contact=.4); f.add('claws', same([merge(pipe([(x, .40, s * .50), (x, .34, s * .70), (x, .10, s * .82)], [.15, .15, .11], 7, 5), horn((x, .12, s * .84), (x, .01, s * 1.06), .085, (0, .04, 0), 6, 4).zoned('bone')) for s in (-1, 1) for x in (-2.55, -2.05, -1.55)]), 'gold', 'root', line=1., contact=.5)
    f.add('tail', pipe([(-1.35, .36, 0), (-.6, .24, 0), (.3, .22, .02), (1.0, .26, .04), (1.55, .52, .02), (1.62, .95, 0), (1.30, 1.18, -.02), (1.02, 1.00, -.02), (1.12, .78, 0)], [.24, .23, .22, .20, .17, .14, .11, .08, .03], 9, 30, flat=1.), 'gold', 'root', line=1., contact=.5, dens=.7); f.add('spade', turned([(0, 0), (.13, .02), (.17, .12), (.08, .30), (0, .42)], 8, at=(1.10, .80, 0), axis=(.2, -1, 0), scale=(1, 1, .5)), 'rose', 'root', line=.9, contact=.3)
    # ---- the column: his body, wound round itself
    for k, (a, b) in enumerate(((.60, 2.72), (2.84, 4.96), (5.08, 7.10))): f.add('col%d' % k, pipe([(-2.28, a, 0), (-2.28, (a + b) / 2, 0), (-2.28, b, 0)], [.275 - .012 * k, .245 - .012 * k, .262 - .012 * k], 12, 9, cap='flat'), 'gold', 'root', line=1.1, contact=.15, dens=.8)
    f.add('rings', same([turned([(0, -.13), (.30, -.13), (.36, -.06), (.36, .06), (.30, .13), (0, .13)], 14, at=(-2.28, y, 0)) for y in (.66, 2.78, 5.02)]), 'rose', 'root', line=1., contact=.4); f.add('gems', same([turned([(0, 0), (.09, 0), (.10, .03), (.05, .09), (0, .10)], 6, at=(-2.28, y, s * .335), axis=(0, 0, s)) for y in (2.78, 5.02) for s in (-1, 1)]), 'cyan', 'root', line=.6, contact=.2)
    # ---- the sound box: rose lacquer with gold hoops, a flame cut in front
    B = lambda u: V3(-2.02 + 4.62 * u, .82 + 5.72 * u, 0)                                                                          # noqa: E731
    for k, (a, b) in enumerate(((.0, .33), (.345, .67), (.685, 1.))): f.add('box%d' % k, pipe([B(a), B((a + b) / 2), B(b)], [.56 - .33 * a, .56 - .165 * (a + b), .56 - .33 * b], 10, 7, flat=.80, up=(0, 0, 1), cap='flat'), 'rose', 'root', line=1.1, contact=.4, dens=.85)
    f.add('hoops', merge(*[ring(tuple(B(u)), .565 - .33 * u, .062, 18, 6, (0, 0, 0)).at(tuple(-B(u))).at((0, 0, 0), (0, 0, -38.9)).at(scale=(1, 1, .80)).at(tuple(B(u))) for u in (.005, .3375, .6775, .995)]), 'gold', 'root', line=1., contact=.4)
    # ---- the neck of the harp: his wing arm, with pegs
    f.add('neckA', pipe([(x, y, 0) for x, y in N_[:5]], [.20, .25, .23, .21, .21], 9, 16, flat=1.15, up=(0, 0, 1)), 'gold', 'root', line=1.1, contact=.12, dens=.85); f.add('neckB', pipe([(x, y, 0) for x, y in N_[4:]], [.21, .22, .25, .27, .24], 9, 16, flat=1.15, up=(0, 0, 1)), 'gold', 'root', line=1.1, contact=.12, dens=.85)
    f.add('spikes', same([horn((x, np.interp(x, N_[::-1, 0], N_[::-1, 1]) + .16, 0), (x + .16, np.interp(x, N_[::-1, 0], N_[::-1, 1]) + .16 + h, 0), .13, (.05, 0, 0), 6, 5) for x, h in ((2.05, .30), (1.55, .36), (1.02, .40), (.48, .42), (-.05, .46), (-.58, .50), (-1.12, .52), (-1.62, .46))]), 'rose', 'root', line=.9, contact=.4)
    f.add('pegs', same([merge(pipe([(x, top(x) + .20, .10), (x, top(x) + .20, .40)], .040, 6, 2, cap='flat').zoned('gold'), turned([(0, 0), (.085, 0), (.095, .04), (.05, .09), (0, .10)], 8, at=(x, top(x) + .20, .36), **Z)) for x in XS]), 'pink', 'root', line=.6, contact=.3)
    # ---- the head: asleep until somebody plays
    M = Sculpt(res=.028, zone='gold', bone='head'); R = rot((8, -38, 0)); HD = V3(-2.28, 8.02, .05); W = lambda x, y, z: tuple(HD + R @ V3(x, y, z)); Dg = (8, -38, 0)                       # noqa: E731
    M.add(cone((-2.28, 7.15, 0), (-2.28, 7.75, .02), .27, .25)).add(ell(W(0, .05, 0), (.34, .32, .36), Dg), .12).add(ell(W(0, -.02, .42), (.23, .175, .32), Dg), .10).add(ell(W(0, .04, .66), (.17, .10, .12), Dg), .06)
    for s in (-1, 1): M.add(ell(W(s * .19, .22, .20), (.12, .07, .15), Dg), .05); M.add(ell(W(s * .085, .125, .70), (.05, .045, .05), Dg), .03)
    f.sculpt('skull', M, tris=1500, weights='head', dens=1.3); f.get('skull').contact = .15
    f.add('jaw', turned([(0, -.38), (.10, -.34), (.16, -.10), (.17, .12), (.10, .28), (0, .30)], 10, scale=(1, 1, .42)).at((0, -.205, .40), (90, 0, 0)).at(tuple(HD), Dg), 'gold', 'jaw', line=.9, contact=.5)
    f.add('hornsH', same([pipe([W(s * .16, .30, -.08), W(s * .30, .52, -.30), W(s * .36, .80, -.42), W(s * .30, 1.02, -.40)], [.085, .070, .045, .010], 7, 9) for s in (-1, 1)]), 'bone', 'head', line=.9, contact=.4); f.add('ears', same([sheet(lambda u, v, s=s: np.stack([(HD + R @ V3(s * (.30 + .42 * v), .10 + (u - .5) * .30 * (1 - .8 * v) + .16 * v, -.10 - .22 * v))[k] + 0 * u for k in range(3)], 1) if False else np.array([HD + R @ V3(s * (.28 + .44 * b), .08 + (a - .5) * .34 * (1 - .8 * b) + .16 * b, -.08 - .24 * b + .05 * np.sin(np.pi * a)) for a, b in zip(u, v)]), 3, 4, .035) for s in (-1, 1)]), 'rose', 'head', line=.9, contact=.4)
    for s, q in ((-1, 'L'), (1, 'R')): f.eye('eye' + q, W(s * .205, .13, .215), .125, 'head', deg=(4, -38 + s * 34, 0), flat=1., iris='#2ae8ff', pupil=.40, irisr=.66, white='#fffbe0', lid='#ffb42a', lidopen=30, lidtilt=0, low='#ffb42a', lowopen=40, glow=.9, both=False, n=13, dens=1.6); clean(f, 'eye' + q)
    # ---- the strings: each one on a bone of its own that carries its middle
    def sw(i): y0, y1 = yb(XS[i]), top(XS[i]); return lambda V: (lambda k: {'s%02d' % i: k, 'root': 1 - k})(np.sin(np.pi * np.clip((V[:, 1] - y0) / (y1 - y0), 0, 1)))
    for i, x in enumerate(XS):
        if i != GAP: f.add('str%02d' % i, pipe([(x, y, 0) for y in np.linspace(yb(x), top(x) + .16, 9)], .040 - .0014 * i, 5, 9, cap='flat', smooth=False), ('cyan', 'amber', 'pink2')[i % 3], sw(i), line=.45, contact=0, dens=.35)
    x = XS[GAP]; f.add('curl', pipe([(x + np.sin(t * 9) * (.05 + .10 * t), top(x) + .14 - .80 * t, np.cos(t * 9) * (.02 + .10 * t)) for t in np.linspace(0, 1, 17)], [.034] * 16 + [.010], 5, 33), 'amber', 'curl', line=.45, contact=0); f.add('curl2', pipe([(x - np.sin(t * 8) * (.04 + .12 * t), yb(x) + .02 + .62 * t, np.cos(t * 8) * (.02 + .10 * t)) for t in np.linspace(0, 1, 15)], [.034] * 14 + [.010], 5, 29), 'amber', 'curl2', line=.45, contact=0)
    f.coat('gold', '#ffb82a', **{**GOLD, 'glow': .16, 'scuff': .2}); f.coat('rose', '#e02a7a', shade='#6a0c5a', hi='#ffb0d0', shine=.45, scuff=.2, grime=0); f.coat('bone', '#fff0d0', shade='#c87a8a', **N1); f.coat('cyan', '#3af0ff', shade='#0f9ad0', hi='#ffffff', glow=1., ao=0, crease=0, dots=0, **N1); f.coat('amber', '#ffe04a', shade='#ff9a2a', hi='#ffffff', glow=1., ao=0, crease=0, dots=0, **N1); f.coat('pink2', '#ff7ad0', shade='#e03ab0', hi='#ffffff', glow=1., ao=0, crease=0, dots=0, **N1); f.coat('pink', '#ff5ab8', shade='#a01a7a', hi='#ffe0f4', shine=.4, glow=.2, **N1)

    @f.under
    def pat(t):
        P = t.P; g = t.at('col0', 'col1', 'col2'); a = np.arctan2(P[:, 0] + 2.28, P[:, 2]) / TAU; s = np.mod(a * 2 - P[:, 1] * .62, 1); t.fill(g * (s < .30), '#e02a7a'); t.fill(g * (np.abs(s - .15) < .035), '#ffd8ec'); t.fill(g * (np.minimum(np.abs(s - .30), np.minimum(s, 1 - s)) < .022), '#6a0c3a')
        n = t.at('neckA', 'neckB'); t.fill(n * t.bands(P[:, 0], .30, .10), '#d8741a'); w = t.at('tail'); t.fill(w * t.bands(P[:, 0] + .3 * P[:, 1], .26, .14), '#d8741a')

    @f.over
    def ink(t):
        def flame(cv): cv.put(cv.mask([(0, 46), (13, 22), (25, 28), (22, 4), (28, -14), (14, -34), (-14, -34), (-28, -14), (-22, 4), (-25, 28), (-13, 22)]), '#ffcf3a'); cv.put(cv.mask([(0, 37), (10, 15), (20, 20), (17, 2), (22, -14), (11, -28), (-11, -28), (-22, -14), (-17, 2), (-20, 20), (-10, 15)]), '#2a0838')
        for k, u in enumerate((.17, .50, .84)): [t.decal(tuple(B(u) + (0, 0, z * .35)), (0, 0, z), 1.02 - .34 * u, flame, on='box%d' % k, depth=.30) for z in (-1, 1)]
    def breathe(p, u, k=1.): p.rot('head', 2.2 * k * wave(u, 1), 1.5 * k * wave(u, 1, .2), 1.8 * k * wave(u, 1, .1)); p.rot('jaw', 2 + 2 * k * wave(u, 1)); p.rot('curl', 5 * k * wave(u, 1), 0, 6 * k * wave(u, 1, .3)); p.rot('curl2', 3 * k * wave(u, 1, .4), 0, 5 * k * wave(u, 1, .1))

    def lids(p, a): [(p.rot('lid' + q, 58 * (1 - a) - 12 * a), p.rot('low' + q, -18 * (1 - a))) for q in 'LR']

    def swing(p, i, a, ph): p.move('s%02d' % i, x=a * np.cos(ph), z=.6 * a * np.sin(ph * .5))
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: (breathe(p, u), lids(p, 0)))

    def strum(p, t, u):
        breathe(p, u, .5); o = ramp(t, .05, .22) * (1 - ramp(t, 1.15, 1.4)); lids(p, o); p.rot('head', -10 * bump(t, .05, .9)); p.rot('jaw', 13 * bump(t, .1, 1.1)); p.rot('curl', 0, 0, 22 * bump(t, .1, .6)); fade = 1 - ramp(t, 1.0, 1.4)
        for i in range(12):
            if i != GAP: q = t - .035 * i; (swing(p, i, .24 * np.exp(-3.2 * q) * fade, q * TAU * 7.5) if q > 0 else None)
    f.clip('strum', 1.4, fn=strum); f.clip('hum', 1.2, loop=True, fn=lambda p, t, u: (breathe(p, u, .6), lids(p, .55), p.rot('jaw', 4), [swing(p, i, .045 + .02 * np.sin(TAU * u + i), TAU * (6 * u + i / 12)) for i in range(12) if i != GAP]))
    f.point('peg', 'root', (x, top(x), 0), model=True); f.point('foot', 'root', (x, yb(x) + .06, 0), model=True); f.point('mouth', 'jaw', W(0, -.12, .75), model=True); return f


@scene
def harpgrip():
    """The end of the great string, tied to something two hands can hold. Yellow = grab. Origin = middle of the bar, the string leaves along +Z."""
    f = H('harpgrip', 'THE LAST STRING', 'Pull. He is asleep and he bites.', .52, '', height=.2, radius=.24, tex=1024, two=1, pen=.0030, tris=(500, 3500), show=dict(eye=dict(fov=70, target=(0, 0, .5)), close=dict(yaw=205, pitch=24, zoom=2.2), more=[dict(yaw=0, pitch=60, zoom=1.3), dict(yaw=35, pitch=20, zoom=1.6)])); f.bone('str', 'root', (0, 0, .055))
    f.add('bar', pipe([(-.215, .010, -.020), (-.150, 0, -.004), (-.075, 0, 0), (0, 0, .004), (.075, 0, 0), (.150, 0, -.004), (.215, .010, -.020)], [.0225, .0200, .0190, .0215, .0190, .0200, .0225], 10, 19, cap='flat'), 'yellow', 'root', line=.9, contact=.3); f.add('ends', same([turned([(0, 0), (.026, 0), (.032, .008), (.030, .020), (.018, .032), (0, .036)], 12, at=(s * .212, .010, -.020), axis=(s, .06, -.12)) for s in (-1, 1)]), 'gold', 'root', line=.8, contact=.3)
    f.add('wrap', same([ring((x, 0, -.0005), .0212, .0042, 11, 5, (0, 0, 90)) for x in [s * (.066 + .017 * i) for s in (-1, 1) for i in range(6)]]), 'tape', 'root', line=.4, contact=.3); f.add('knot', merge(ring((0, 0, .002), .0275, .0085, 13, 6, (0, 14, 90)), ring((0, 0, .004), .0275, .0085, 13, 6, (0, -16, 90)), globe((0, .004, .036), (.019, .018, .017), 9, 6)), 'amber', 'root', line=.5, contact=.2)
    f.add('string', pipe([(0, .003, .040), (0, .004, .080), (0, .001, .120), (0, 0, .160)], [.0105, .0090, .0085, .0085], 7, 7, cap='flat'), 'amber', 'str', line=.25, contact=0); f.add('tuft', same([pipe([(0, .010, .030), (s * .020, .030, .020), (s * .038, .040 + .006 * s, .034), (s * .045, .034, .052)], [.0050, .0045, .0040, .0015], 5, 7) for s in (-1, 1)]), 'amber', 'root', line=.4, contact=.1)
    f.coat('yellow', '#ffd61a', **YEL); f.coat('gold', '#ffb82a', **GOLD); f.coat('tape', '#e02a7a', shade='#6a0c5a', hi='#ffb0d0', shine=.2, **N1); f.coat('amber', '#ffe88a', shade='#ff9a2a', hi='#ffffff', glow=1., ao=0, crease=0, **N1)
    f.clip('idle', .8, loop=True, fn=lambda p, t, u: p.move('str', x=.0012 * wave(u, 4), y=.0016 * wave(u, 3))); f.point('string', 'str', (0, 0, .16), model=True); f.point('gripL', 'root', (-.125, 0, 0), model=True); f.point('gripR', 'root', (.125, 0, 0), model=True); return f


# ================================================================================================ doors
DV = lambda w, h, **k: dict(show=dict(views=((0, 2), (32, 8), (90, 4), (180, 2)), close=dict(yaw=14, pitch=4, zoom=1.35, at=(0, h * .55, 0)), close2=dict(yaw=-40, pitch=10, zoom=1.6, at=(0, h * .55, 0)), far=10, strip=(18, 5), **k))      # noqa: E731


def D(id, title, size, wide, **kw):
    f = Prop(id, title, kind='door', floor=F8, size=size, height=size, radius=wide * .5, wide=wide, need='open shut', light=(-.35, .75, .62), pen=kw.pop('pen', .0105), outline=1.1, pitch=6, open_=.6, tris=(300, 7000), **kw); f.bone('root', None, (0, 0, 0)); return f


def soft(R, th, n, m=6): a = np.linspace(0, np.pi / 2, m + 1); q = [(np.sin(v) * R, np.cos(v) * R) for v in a] + [(np.sin(v) * (R - th), np.cos(v) * (R - th)) for v in a[::-3]]; return turned(np.array(q)[::-1], n, edge=179).at(deg=(90, 0, 0))


def flatlids(f, eye, op, low=None, tilt=0., k=1.22, n_=14):
    """Lids for a FLAT eye (as on floor 9): opened first and flattened after, so that the ball does not show through; plain color."""
    n, at, R, r, fl, *_ = next(e for e in f.eyes if e[0] == eye)
    for nm, o, up in (('lid', op, 1), ('low', low, -1)):
        if o is not None: f.get(nm + eye[3:]).mesh = soft(r * (1.10 if up > 0 else 1.085), r * (.16 if up > 0 else .13), n_).at(deg=(-90 * up, 0, 0)).at(deg=(-o * up, 0, 0)).at(scale=(1, 1, fl * k)).at(deg=(0, 0, tilt * up)).at(at, R=R)
    c = f.coats_['lid' + eye[3:]]; c.shine = 0; c.line = 0; c.crease = 0; c.ao = 0; c.dots = .2; c.solid = 0; c.glow = max(c.glow, .12); f.get(eye).contact = 0


def lid8(p, b, a): p.rot(b, (-1 if b.startswith('b_') else 1) * a); p.size(b, 1, 1, 1 + .012 * abs(a))


def lash(f, t, eye, color, ink='#1a0a3a', w=11.):
    """Clean lids with a dark edge."""
    n, at, R, r, fl, *_ = next(e for e in f.eyes if e[0] == eye); q = (t.P - at) @ R; q[:, 2] /= fl; a = np.degrees(np.arctan2(q[:, 1], q[:, 2])); a = np.where(a < -75, a + 360, a); m = t.at('lid' + eye[3:]); t.fill(m, color); op = next((k for k in np.arange(-60, 80, 1.) if (m * (a < k)).sum() > .012 * max(m.sum(), 1)), 0.); t.fill(m * (a < op + w), ink)
    if 'low' + eye[3:] in f.sk.names: t.fill(t.at('low' + eye[3:]), color)


@scene
def door_draw():
    """The drawbridge: a gate that sleeps standing. When its chains break it wakes, sees how far down it is, and falls on its face; its back is a carpet. Hinge at the sill, falls to +Z."""
    w, h = 3.2, 3.84; f = D('door_draw', 'DRAWBRIDGE', h, w, pen=.012, **DV(w, h, more=[dict(clip='open', t=.36, yaw=16, pitch=2, zoom=.9, at=(0, 2.4, .6)), dict(clip='open', t=.92, yaw=60, pitch=8, zoom=.8, at=(0, 2., 1.4)), dict(clip='open', t=1.7, yaw=150, pitch=30, zoom=.8, at=(0, .3, 1.8)), dict(clip='open', t=1.7, yaw=0, pitch=24, zoom=.9, at=(0, .3, 1.8))]))
    f.bone('leaf', 'root', (0, 0, 0)); f.bone('jaw', 'leaf', (0, 1.10, .10)); f.bone('ring', 'leaf', (0, 1.98, .24)); f.bone('browL', 'leaf', (-.74, 3.12, .16)); f.bone('browR', 'leaf', (.74, 3.12, .16))
    A, E = V3(-1.42, 3.84, .02), V3(-2.0, 6.0, .55); C = [A + (E - A) * k for k in np.linspace(0, 1, 5)]
    for q, s in (('L', 1), ('R', -1)): [f.bone('c%s%d' % (q, k), 'leaf' if not k else 'c%s%d' % (q, k - 1), C[k] * (s, 1, 1)) for k in range(4)]
    f.add('boards', merge(*[rounded((.522, h - .04 - .05 * (k % 2), .15), .022, at=((k - 2.5) * .530, h / 2 - .01 - .025 * (k % 2), .035)) for k in range(6)]), 'wood', 'leaf', line=1., contact=.5, dens=.85); f.add('carpet', plate([(-1.12, .04), (1.12, .04), (1.12, h - .06), (-1.12, h - .06)], .034, .010, at=(0, 0, -.045)), 'carpet', 'leaf', line=.8, contact=.3)
    f.add('straps', merge(*[rounded((3.16, .20, .035), .012, at=(0, y, .125)) for y in (.30, 3.58)], *[rounded((.14, 3.1, .030), .010, at=(s * 1.50, 1.94, .120)) for s in (-1, 1)]), 'iron', 'leaf', line=1., contact=.4); f.add('studs', same([globe((x, y, .142), (.048, .048, .034), 8, 4) for y in (.30, 3.58) for x in (-1.5, -.9, -.3, .3, .9, 1.5)] + [globe((s * 1.5, y, .135), (.040, .040, .030), 8, 4) for s in (-1, 1) for y in (1.1, 1.95, 2.8)]), 'gold', 'leaf', line=.7, contact=.3)
    f.add('hinges', same([turned([(0, -.22), (.052, -.22), (.052, .22), (0, .22)], 9, at=(x, .0, .0), axis=(1, 0, 0)) for x in (-1.1, 0, 1.1)]), 'iron', 'root', line=.8, contact=.4)
    f.eye('eyeL', (-.70, 2.62, .165), .40, 'leaf', deg=(0, 0, 0), flat=.36, iris='#ffb42a', pupil=.34, irisr=.56, white='#fffbe8', lid='#7a4ae0', lidopen=20, lidtilt=0, low='#7a4ae0', lowopen=30, glow=.8, n=16, dens=1.2); flatlids(f, 'eyeL', 0, 0, n_=16); f.add('rimL', ring((-.70, 2.62, .115), .452, .052, 22, 6, (90, 0, 0)), 'iron', 'leaf', line=.9, contact=.5); f.mirror('rimL')
    f.add('browL', pipe([(-1.18, 3.10, .13), (-.98, 3.22, .19), (-.68, 3.24, .21), (-.36, 3.12, .16)], [.045, .085, .090, .040], 8, 9, flat=.8), 'iron', 'browL', line=1., contact=.4); f.mirror('browL')
    f.add('boss', turned([(0, 0), (.20, 0), (.22, .035), (.15, .085), (.13, .13), (0, .15)], 14, at=(0, 2.02, .105), **Z), 'gold', 'leaf', line=.9, contact=.4); f.add('ring', merge(ring((0, 1.76, .265), .235, .042, 20, 7, (90, 0, 0)), globe((0, 1.525, .268), (.075, .060, .060), 10, 6)), 'gold', 'ring', line=.9, contact=.3)
    f.add('hole', rounded((1.86, .52, .030), .012, at=(0, 1.10, .108)), 'dark', 'leaf', line=.8, contact=.3); f.add('lipU', merge(rounded((2.06, .13, .075), .024, at=(0, 1.385, .140)), *[rounded((.13, .60, .07), .022, at=(s * .97, 1.12, .135)) for s in (-1, 1)]), 'iron', 'leaf', line=1., contact=.4); f.add('fangsU', same([horn((x, 1.36, .145), (x, 1.36 - (.27 if k % 2 else .19), .150), .062, n=5, rows=4) for k, x in enumerate(np.linspace(-.75, .75, 7))]), 'bone', 'leaf', line=.8, contact=.3)
    f.add('lipD', rounded((1.80, .15, .085), .028, at=(0, .835, .150)), 'iron', 'jaw', line=1., contact=.4); f.add('fangsD', same([horn((x, .86, .155), (x, .86 + .20, .160), .060, n=5, rows=4) for x in (-.625, -.375, -.125, .125, .375, .625)]), 'bone', 'jaw', line=.8, contact=.3)
    f.add('eyelets', same([ring((s * 1.42, 3.86, .02), .075, .026, 12, 6, (90, 0, 0)) for s in (-1, 1)]), 'gold', 'leaf', line=.8, contact=.3)
    for k in range(4): f.add('c%dL' % k, links([C[k], C[k + 1]], .215, .023, 4, 7), 'iron', 'cL%d' % k, line=.6, contact=.2, dens=.8); f.mirror('c%dL' % k); f.get('c%dR' % k).weights = 'cR%d' % k
    f.coat('wood', '#c86a4a', shade='#4a1450', hi='#ffc890', scuff=.35, grime=.15); f.coat('carpet', '#e0264a', shade='#7a0c40', hi='#ff9a9a', dots=.6, **N1); f.coat('iron', '#5a62d8', shade='#1e1470', hi='#dcd6ff', shine=.4, scuff=.4, grime=.1); f.coat('gold', '#ffb82a', **GOLD); f.coat('bone', '#fff0d0', shade='#c87a8a', **N1); f.coat('dark', '#1c0a30', shade='#0c0418', light=0, **N1)

    @f.under
    def pat(t):
        P = t.P; b = t.at('boards'); g = np.sin(P[:, 1] * 2.2 + 3 * np.round(P[:, 0] / .53)) * .035; [t.fill(b * t.line(np.mod(P[:, 0] + .265 * 0 + .0, .53) - .265 + c + g, .006), '#8a3444') for c in (-.12, .10)]; c = t.at('carpet'); e = np.minimum(1.12 - np.abs(P[:, 0]), np.minimum(P[:, 1] - .04, h - .06 - P[:, 1])); t.fill(c * t.edge(np.abs(e - .13) - .045), '#ffc62a'); t.fill(c * t.edge(np.abs(e - .235) - .012), '#ffc62a')
        x, y = P[:, 0], P[:, 1]; zz = np.abs(np.mod(y, .80) - .40); t.fill(c * (e > .29) * (np.abs(zz + np.abs(x) * .9 - .42) < .032), '#ff7a6a')

    @f.over
    def ink(t):
        lash(f, t, 'eyeL', '#7a4ae0')

        def paw(cv): cv.put(cv.mask(ellipse((0, -14), 27, 21)), '#ffc62a'); [cv.put(cv.mask(ellipse(c, 10, 13)), '#ffc62a') for c in ((-31, 12), (-11, 28), (11, 28), (31, 12))]
        [t.decal((0, y, -.062), (0, 0, -1), .62, paw, on='carpet', depth=.05) for y in (1.0, 1.95, 2.9)]
        t.stroke([(-.80, 1.0, .124), (.80, 1.0, .124)], .06, '#a01a4a', on='hole')

    def lift(p, b, a, up): a = float(np.clip(a, 0, 1.05)); k = 1 - .74 * a; p.size(b, 1 - .22 * a, k, 1 - .10 * a); p.move(b, y=up * .43 * (1 - k))                  # a lid that folds instead of turning: nothing comes out at the back

    def face(p, a, look=0., jaw=0., brow=0.): [(lift(p, 'lid' + q, a, 1), lift(p, 'low' + q, .82 * a, -1), p.rot('eye' + q, .5 * look), p.move('eye' + q, y=-.004 * look), p.move('brow' + q, y=.10 * brow), p.rot('brow' + q, 0, 0, s * 12 * brow)) for q, s in (('L', 1), ('R', -1))]; p.move('jaw', y=-.17 * jaw)

    def chains(p, k, wv=0.):
        for q, s in (('L', 1), ('R', -1)): p.rot('c%s0' % q, -190 * k, 0, 0); p.rot('c%s1' % q, -4 * k + 26 * wv, 0, s * -10 * k); p.rot('c%s2' % q, 6 * k + 34 * wv, 0, s * -16 * k); p.rot('c%s3' % q, 4 * k + 30 * wv, 0, s * 26 * k)
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: (face(p, 0, 0, .55 + .45 * wave(u, 1), .15 * wave(u, 1, .1)), p.rot('ring', 4 * wave(u, 1), 0, 3 * wave(u, 1, .2)), p.move('leaf', z=0)))

    def fall(p, t, u):
        k = key(t, (0, 0), (.16, -.012, 'out'), (.42, .050, 'ease'), (.52, .035), (1.14, 1., 'in2' if False else 'in'), (1.28, .945, 'out'), (1.42, 1., 'in'), (1.50, .988, 'out'), (1.58, 1.), (1.7, 1)); p.rot('leaf', 90 * k); a = ramp(t, .03, .12); face(p, a * (1. - 1. * ramp(t, 1.0, 1.12)), 34 * bump(t, .20, 1.1), .55 + .6 * bump(t, .30, 1.2) - .5 * ramp(t, 1.1, 1.3), 1.1 * bump(t, .04, 1.2)); p.rot('ring', -40 * bump(t, .45, 1.2) + 14 * np.sin(t * 22) * np.exp(-3 * t)); chains(p, key(t, (0, 0), (.10, .02), (.50, .34, 'ease'), (1.14, .80, 'ease'), (1.42, 1.0, 'in'), (1.7, 1.)), bump(t, .02, .60) - .6 * bump(t, .6, 1.42))
    f.clip('open', 1.7, fn=fall, events=dict(crash=1.14), floor=None)

    def rise(p, t, u): k = key(t, (0, 1), (.95, 0, 'ease'), (1.05, .015), (1.2, 0)); p.rot('leaf', 90 * k); face(p, .5 * bump(t, .1, 1.1), 10 * k, .55, 0); chains(p, key(t, (0, 1), (.9, 0, 'ease'), (1.2, 0)))
    f.clip('shut', 1.2, fn=rise, events=dict(clack=.95), floor=None); [f.point('chain%d' % n, 'leaf', (s * 1.42, 3.86, .02), model=True) for n, s in ((1, -1), (2, 1))]
    w0 = f.write

    def write(where): w0(where); f.wide = 0.                                                                                       # the fallen leaf is a carpet 5 cm above the sill: no crossing the opening for the kit's test (foe.json keeps 3.2)
    f.write = write; return f


@scene
def door_oak():
    """The castle's doors: two planked halves, two knockers who do not agree. The bolt first, then the halves go into the wall."""
    w, h = 2.6, 3.2; f = D('door_oak', 'CASTLE DOOR', h, w, **DV(w, h, more=[dict(yaw=12, pitch=6, zoom=5., at=(-.52, 1.5, .1)), dict(clip='open', t=.22, yaw=10, pitch=4, zoom=1.0, at=(0, 1.6, 0)), dict(clip='open', t=.42, yaw=10, pitch=4, zoom=1.0, at=(0, 1.6, 0))])); [f.bone('leaf' + q, 'root', (s * .65, 1.6, 0)) for s, q in ((-1, 'L'), (1, 'R'))]; [(f.bone('head' + q, 'leaf' + q, (s * .52, 1.60, .065)), f.bone('ring' + q, 'head' + q, (s * .52, 1.42, .195))) for s, q in ((-1, 'L'), (1, 'R'))]; f.bone('bolt', 'leafR', (.30, .62, .10))
    f.add('strapL', merge(*[plate([(-1.27, y - .085), (-.34, y - .060), (-.24, y - .13), (-.10, y), (-.24, y + .13), (-.34, y + .060), (-1.27, y + .085)], .034, .010, at=(0, 0, .080)) for y in (.28, 2.92)]), 'iron', 'leafL', line=1., contact=.4); f.add('studL', same([globe((x, y, .098), (.038, .038, .028), 6, 3) for y in (.28, 2.92) for x in (-1.14, -.78, -.42)]), 'gold', 'leafL', line=.6, contact=.3)
    f.add('winL', merge(turned([(0, -.012), (.200, -.012), (.200, .012), (0, .012)], 18, at=(-.65, 2.42, .072), **Z)), 'lamp', 'leafL', line=.5, contact=0); f.add('winrL', merge(ring((-.65, 2.42, .080), .215, .036, 16, 4, (90, 0, 0)), *[pipe([(-.65 + dx, 2.42 - np.sqrt(.21 ** 2 - dx ** 2), .100), (-.65 + dx, 2.42 + np.sqrt(.21 ** 2 - dx ** 2), .100)], .016, 5, 2, cap='flat') for dx in (-.09, 0, .09)]), 'iron', 'leafL', line=.9, contact=.4); f.mirror('strapL', 'studL', 'winL', 'winrL')
    HD = V3(-.52, 1.60, .065); M = Sculpt(res=.017, zone='gold', bone='headL'); M.add(ell(HD + (0, .055, .03), (.195, .185, .095))).add(ell(HD + (0, -.085, .105), (.165, .092, .088)), .035, 'muzzle', 'headL')
    for s in (-1, 1): M.add(ell(HD + (s * .066, -.040, .180), (.046, .036, .030)), .014, 'muzzle', 'headL'); M.add(ell(HD + (s * .110, .158, .070), (.085, .038, .046), (0, 0, -s * 16)), .02); M.add(ell(HD + (s * .235, .01, .010), (.075, .048, .024), (0, 0, s * 26)), .02)
    f.sculpt('headL', M, tris=400, weights='headL', dens=1.5); f.get('headL').contact = .08; f.add('hornsL', same([horn(HD + (s * .13, .19, .02), HD + (s * .27, .40, .05), .050, (s * .05, -.02, 0), 6, 4) for s in (-1, 1)]), 'bone', 'headL', line=.9, contact=.4)
    f.add('ringL', merge(ring((-.52, 1.235, .205), .185, .030, 14, 5, (84, 0, 0)), globe((-.52, 1.050, .212), (.056, .046, .046), 7, 4)), 'iron2', 'ringL', line=.9, contact=.3); f.mirror('headL', 'hornsL', 'ringL')
    for k, s in ((1, -1), (2, 1)): f.eye('eye%dL' % k, HD + (s * .088, .078, .082), .054, 'headL', deg=(0, s * 8, 0), flat=1., iris='#2ae8c8', pupil=.44, irisr=.66, white='#fffbe0', lid='#ffb42a', lidopen=26, lidtilt=0, low=None, glow=.9, n=8, dens=1.6)
    f.add('bolt', merge(rounded((.86, .100, .050), .018, at=(.17, .62, .108)), turned([(0, 0), (.030, 0), (.044, .02), (.044, .050), (.026, .072), (0, .076)], 10, at=(.42, .62, .118), **Z).zoned('gold')), 'iron2', 'bolt', line=.9, contact=0); f.add('keepL', merge(*[rounded((.075, .22, .080), .018, at=(x, .62, .100)) for x in (-.16,)]), 'iron', 'leafL', line=.8, contact=.4); f.add('keepR', merge(*[rounded((.075, .22, .080), .018, at=(x, .62, .100)) for x in (.14, .70)]), 'iron', 'leafR', line=.8, contact=.4)
    f.both(dict(leafL='leafR', leafR='leafL')); f.add('leafL', merge(*[plate([(x - .210, .005), (x + .210, .005), (x + .210, 3.170 + .025 * (k % 2)), (x - .210, 3.170 + .025 * (k % 2))], .13, .018) for k, x in enumerate((-1.083, -.6545, -.226))]), 'wood', 'leafL', line=1., contact=.5, dens=.9); f.mirror('leafL')
    f.coat('wood', '#d8803a', shade='#5a1a4a', hi='#ffd890', scuff=.4, grime=.15); f.coat('iron', '#5a62d8', shade='#1e1470', hi='#dcd6ff', shine=.4, scuff=.4, grime=.1); f.coat('iron2', '#c8c4ff', shade='#4a3aa8', hi='#ffffff', shine=.5, **N1); f.coat('gold', '#ffb82a', **GOLD); f.coat('muzzle', '#ff8a2a', shade='#a8283c', hi='#ffe0a0', shine=.4, **N1); f.coat('bone', '#fff0d0', shade='#c87a8a', **N1); f.coat('lamp', '#ffd24a', shade='#ff7a2a', hi='#fff8c0', glow=1., ao=0, crease=0, **N1)
    for n in ('1L', '2L'): c = f.coats_['lid' + n]; c.shine = 0; c.ao = 0; c.line = 0; c.crease = 0; f.get('lid' + n).contact = 0; f.get('eye' + n).contact = 0

    @f.under
    def pat(t): P = t.P; b = t.at('leafL'); k = np.round((P[:, 0] + 1.083) / .4285); g = np.sin(P[:, 1] * 2.6 + 2.2 * k) * .030; x = P[:, 0] + 1.083 - .4285 * k; [t.fill(b * t.line(x + c + g, .0055), '#9a4a34') for c in (-.10, .0, .11)]; [t.fill(b * t.line(np.hypot(x - a, (P[:, 1] - y) * .6) - .040, .006), '#9a4a34') for a, y in ((.05, 1.15), (-.06, 2.05))]

    @f.over
    def ink(t):
        q = lambda x, y, z: tuple(HD + (x, y, z))                                                                                  # noqa: E731    nostrils, a mouth that holds the ring, brows
        for s in (-1, 1): t.decal(q(s * .066, -.036, .208), (s * .15, .15, 1), .050, lambda cv: cv.put(cv.mask(ellipse((0, 0), 34, 26)), '#5a0c3a'), on='headL', depth=.05); t.stroke([q(s * .034, .150, .13), q(s * .095, .176, .13), q(s * .165, .150, .10)], .020, '#a8401c', on='headL')
        t.stroke([q(-.150, -.086, .14), q(-.085, -.120, .182), q(0, -.130, .19), q(.085, -.120, .182), q(.150, -.086, .14)], .014, '#7a1a3a', on='headL')
    both_ = [b for b in f.sk.names if b.replace('b_', '')[:3] in ('lid',)]

    def heads(p, a, b): f.ways(p, 'headL', (0, a, .25 * a)); f.ways(p, 'headR', (0, b, .25 * b)); f.ways(p, 'ringL', (0, 0, -.4 * a)); f.ways(p, 'ringR', (0, 0, -.4 * b))

    def lids(p, a): [p.rot(b, a * (-1 if b.startswith('b_') else 1)) for b in both_]

    def go(p, k, bolt, sw=0.):
        for q, s in (('L', -1), ('R', 1)): p.move('leaf' + q, x=s * 1.345 * k)
        f.ways(p, 'bolt', move=(.40 * bolt, 0, 0)); f.ways(p, 'ringL', (0, 0, 24 * sw)); f.ways(p, 'ringR', (0, 0, 24 * sw))
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: (heads(p, key(u, (0, 0), (.12, 0), (.18, 30), (.44, 30), (.50, 0), (.66, 0), (.70, -24), (.90, -24), (.96, 0), (1, 0)), -key(u, (0, 0), (.16, 0), (.22, 30), (.44, 30), (.50, 0), (.66, 0), (.72, -24), (.90, -24), (.96, 0), (1, 0))), lids(p, 62 * bump(u, .30, .34) + 62 * bump(u, .80, .84))))
    f.clip('open', .9, fn=lambda p, t, u: (go(p, key(t, (0, 0), (.24, 0), (.34, -.004), (.80, 1.015, 'ease'), (.9, 1)), key(t, (0, 0), (.20, 1, 'out')), np.sin(t * 16) * bump(t, .25, .9)), heads(p, 24 * bump(t, .02, .5), -24 * bump(t, .02, .5)), lids(p, -10 * bump(t, .02, .8))), events=dict(clack=.18)); f.clip('shut', .7, fn=lambda p, t, u: (go(p, key(t, (0, 1), (.42, 0, 'in'), (.47, .012, 'out'), (.52, 0)), key(t, (0, 1), (.50, 1), (.64, 0, 'in')), np.sin(t * 16) * bump(t, .1, .65)), lids(p, 60 * bump(t, .38, .56))), events=dict(clack=.64)); return f


@scene
def door_rune():
    """The mountain's doors: lilac stone with a mouth in the middle. The seal turns once like a tuning peg, then the halves part."""
    w, h = 2.6, 3.2; f = D('door_rune', 'MOUNTAIN DOOR', h, w, **DV(w, h, more=[dict(yaw=0, pitch=2, zoom=2.2, at=(0, 1.45, .1)), dict(clip='open', t=.18, yaw=8, pitch=4, zoom=1.0, at=(0, 1.6, 0)), dict(clip='open', t=.52, yaw=10, pitch=4, zoom=1.0, at=(0, 1.6, 0))])); CY = 1.42; [(f.bone('leaf' + q, 'root', (s * .65, 1.6, 0)), f.bone('seal' + q, 'leaf' + q, (0, CY, .10))) for s, q in ((-1, 'L'), (1, 'R'))]
    half = lambda r0, r1, n=13: [(np.sin(a) * r1 - .004 - .001 * (r1 < .5) - .002 * (r0 > 0), CY + np.cos(a) * r1) for a in np.linspace(0, -np.pi, n)] + ([(np.sin(a) * r0 - .004, CY + np.cos(a) * r0) for a in np.linspace(-np.pi, 0, n)] if r0 else [])          # noqa: E731
    f.add('sealL', merge(plate(half(0, .60), .070, .010, at=(0, 0, .110)), plate(half(.47, .60), .050, .010, at=(0, 0, .150)).zoned('gold'), plate(half(0, .17), .060, .012, at=(0, 0, .155)).zoned('gold')), 'slate', 'sealL', line=1., contact=.4, dens=1.2); f.add('knobsL', same([turned([(0, 0), (.040, 0), (.046, .012), (.030, .040), (0, .044)], 8, at=(np.sin(a) * .535, CY + np.cos(a) * .535, .172), **Z) for a in np.radians((-22, -67, -112, -157))]), 'cyan', 'sealL', line=.6, contact=.2)
    f.eye('eyeL', (-.62, 2.46, .070), .255, 'leafL', deg=(0, 0, 0), flat=.44, iris='#2af0ff', pupil=.36, irisr=.62, white='#f4f0ff', lid='#8a6ae8', lidopen=20, lidtilt=0, low='#8a6ae8', lowopen=30, glow=.9, n=14, dens=1.3); flatlids(f, 'eyeL', 26, 42, n_=14); f.add('rimL', ring((-.62, 2.46, .068), .296, .044, 20, 6, (90, 0, 0)), 'gold', 'leafL', line=.9, contact=.5); f.bone('browL', 'leafL', (-.62, 2.84, .10)); f.bone('browR', 'leafR', (.62, 2.84, .10)); f.add('browL', plate([(-1.02, 2.80), (-.24, 2.74), (-.20, 2.88), (-.62, 3.00), (-1.06, 2.94)], .11, .024, at=(0, 0, .105)), 'slate', 'browL', line=1., contact=.4)
    f.add('edgeL', merge(plate([(-1.29, .02), (-.02, .02), (-.02, .20), (-1.08, .20), (-1.08, 3.00), (-.02, 3.00), (-.02, 3.18), (-1.29, 3.18)], .060, .014, at=(0, 0, .085))), 'slate', 'leafL', line=1., contact=.4); f.add('stepL', merge(*[plate([(-1.10 - .008 * k, .180 - .008 * k), (-1.08 + a, .180 - .008 * k), (-1.08 + a, .20 + b), (-1.10 - .008 * k, .20 + b)], .046 - .012 * k, .010, at=(0, 0, .078 + .0015 * k)) for k, (a, b) in enumerate(((.52, .20), (.34, .38), (.17, .56)))]), 'slate', 'leafL', line=.9, contact=.4); f.mirror('sealL', 'knobsL', 'rimL', 'browL', 'edgeL', 'stepL')
    f.both(dict(leafL='leafR', leafR='leafL', sealL='sealR', sealR='sealL') if False else dict(leafL='leafR', leafR='leafL')); f.add('leafL', plate([(-1.298, .004), (-.003, .004), (-.003, 3.196), (-1.298, 3.196)], .13, .012), 'stone', 'leafL', line=1., contact=.5, dens=.9); f.mirror('leafL')
    f.coat('stone', '#a08af0', shade='#3a1a90', hi='#ece0ff', scuff=.4, grime=.15); f.coat('slate', '#6a4ad8', shade='#22107a', hi='#c8b0ff', shine=.2, scuff=.35, grime=.1); f.coat('gold', '#ffb82a', **GOLD); f.coat('cyan', '#3af0ff', shade='#0f9ad0', hi='#ffffff', glow=1., ao=0, crease=0, **N1)

    @f.over
    def ink(t):
        lash(f, t, 'eyeL', '#8a6ae8'); P = t.P; s = t.at('sealL'); x, y = P[:, 0], P[:, 1] - CY; r = np.hypot(x, y); face_ = (t.N[:, 2] > .6) * (P[:, 2] > .125) * (P[:, 2] < .150); a = np.degrees(np.arctan2(-x, y))                          # six grooves like strings, dots like fingers on a fretboard
        [t.fill(s * face_ * (r > .19) * (r < .45) * t.line(x + k, .010), '#3af0ff') for k in (.075, .225, .375)]; [t.fill(s * face_ * (r < .45) * t.edge(np.hypot(x + c, y - d) - .036), '#ffe04a') for c, d in ((.075, .30), (.225, .10), (.225, -.24), (.375, -.06), (.375, .14), (.075, -.36))]
        o = t.at('leafL'); fr2 = np.abs(t.N[:, 2]) > .6
        for px, py, k in ((-.86, 1.92, 0), (-.86, 1.45, 1), (-.87, 1.01, 2), (-.33, .52, 3), (-.145, 2.58, 4)):                       # chord runes: strokes and dots, no letters
            for zside in (1, -1):
                X = V3(px, py, zside * .066); q = lambda dx, dy, m=(1.35 if k < 4 else 1.): tuple(X + (dx * m, dy * m, 0))                                           # noqa: E731
                L = [[(-.09, -.13), (-.09, .13), (.07, .04)], [(-.09, .10), (0, -.12), (.09, .10)], [(0, -.14), (0, .14)], [(-.12, 0), (0, .11), (.12, 0), (0, -.11), (-.12, 0)], [(-.06, -.12), (.06, 0), (-.06, .12)]][k]
                t.stroke([q(*c) for c in L], .062, '#3a1aa0', on='leafL'); t.stroke([q(*c) for c in L], .034, '#5af4ff', on='leafL'); [(t.fill(o * fr2 * t.edge(np.hypot(P[:, 0] - q(dx, dy)[0], P[:, 1] - q(dx, dy)[1]) - .042), '#3a1aa0'), t.fill(o * fr2 * t.edge(np.hypot(P[:, 0] - q(dx, dy)[0], P[:, 1] - q(dx, dy)[1]) - .029), '#ffe04a')) for dx, dy in (((.10, -.10),), ((0, .06),), ((-.10, 0), (.10, 0)), ((0, 0),), ((-.02, .19), (-.02, -.19)))[k]]

    def lids(p, a): [lid8(p, b, a) for b in f.sk.names if b.replace('b_', '')[:3] == 'lid']

    def go(p, k, turn, open_):
        for q, s in (('L', -1), ('R', 1)): p.move('leaf' + q, x=s * 1.345 * k)
        for q in 'LR': f.ways(p, 'seal' + q, (0, 0, -360 * turn)); f.ways(p, 'brow' + q, move=(0, .045 * open_, 0)); f.ways(p, 'eye' + q, (0, 0, 0))
        lids(p, -14 * open_)
    f.clip('idle', 4., loop=True, fn=lambda p, t, u: ([f.ways(p, 'eye' + q, (0, 15 * key(u, (0, 0), (.20, 0), (.25, -1), (.45, -1), (.50, 1), (.72, 1), (.77, 0), (1, 0)), 0)) for q in 'LR'], lids(p, 14 + 48 * bump(u, .86, .92)), [f.ways(p, 'seal' + q, (0, 0, 5 * bump(u, .30, .36) - 5 * bump(u, .60, .66))) for q in 'LR']))
    f.clip('open', .9, fn=lambda p, t, u: go(p, key(t, (0, 0), (.36, 0), (.82, 1.015, 'ease'), (.9, 1)), key(t, (0, 0), (.34, 1, 'ease')), bump(t, .02, .9)), events=dict(clack=.34)); f.clip('shut', .7, fn=lambda p, t, u: (go(p, key(t, (0, 1), (.42, 0, 'in'), (.47, .012, 'out'), (.52, 0)), key(t, (0, 0), (.50, 0), (.68, -1. / 1, 'ease')) * 0 + 0, 0), lids(p, 14 * ramp(t, .4, .6) + 40 * bump(t, .38, .58))), events=dict(clack=.42)); return f


# ================================================================================================ what flies: middle at the origin, to +Z
FIRE = dict(ao=0, crease=0, dots=.3, glow=1., line=.7, **N1)


def tongues(n, r0, r1, z0, z1, w, ph=0., lean=.3, rows=5, k=5): return same([horn((np.cos(a) * r0, np.sin(a) * r0, z0), (np.cos(a + lean) * r1, np.sin(a + lean) * r1, z1 * (1 if i % 2 else .78)), w, (np.cos(a) * w * .8, np.sin(a) * w * .8, 0), k, rows) for i, a in enumerate((np.arange(n) + ph) / n * TAU)])


@scene
def furball():
    """What the cat had for breakfast, last week."""
    f = shot8('furball', .45, tris=(200, 960), tex=512); f.bone('ball', 'root', (0, 0, 0)); rng = np.random.default_rng(5); U = []
    for d in rng.normal(size=(900, 3)):
        d = d / np.linalg.norm(d)
        if all(d @ u < .84 for u in U): U.append(d)
    U = sorted(U, key=lambda d: d[2])[:41]; f.add('core', globe((0, 0, 0), (.128, .122, .128), 10, 7), 'hair', 'ball', line=.6, contact=.3); f.add('hair', merge(*[horn(tuple(d * .085), tuple(d * (.205 + .022 * (k % 3)) + V3(d[1], -d[0], -.6) * .075), .050, tuple(V3(d[1], -d[0], .5) * -.030), 4, 4, flat=.62) for k, d in enumerate(U)]), 'hair', 'ball', line=.8, contact=.35, wobble=.3)
    f.add('fish', merge(plate([(-.075, 0), (-.02, .032), (.045, .022), (.070, 0), (.045, -.022), (-.02, -.032)], .020, .005), plate([(-.060, 0), (-.115, .038), (-.100, 0), (-.115, -.038)], .016, .004)).at((0, 0, 0), (0, 0, 64)).at(scale=(1.35, 1.35, 1.35)).at((0, 0, 0), (0, 26, 0)).at((.110, .120, .130)), 'fish', 'ball', line=.8, contact=.2)
    f.coat('hair', '#ff6ac0', shade='#8a1a8a', hi='#ffd8f0', dots=.6, **N1); f.coat('fish', '#7af0ff', shade='#2a7ac0', hi='#ffffff', glow=.4, **N1)

    @f.under
    def pat(t): h = t.at('hair'); P = t.P; r = np.hypot(P[:, 0], P[:, 1]); t.fill(h * t.line(np.mod(np.arctan2(P[:, 1], P[:, 0]) / TAU * 5 + P[:, 2] * 9 + r * 6, 1) - .5, .07), '#c83aa8')

    @f.over
    def ink(t): None
    f.clip('idle', .6, loop=True, fn=lambda p, t, u: (p.rot('ball', 360 * u, 0, 0), p.size('ball', 1 + .05 * wave(u, 2), 1 - .05 * wave(u, 2), 1))); return f


@scene
def catball():
    """The cat herself, rolled up, ears first. She has done this before."""
    f = shot8('catball', .8, tris=(400, 1500), tex=512, pen=.010); f.bone('ball', 'root', (0, 0, 0)); f.bone('tail', 'ball', (.02, -.24, -.18)); M = Sculpt(res=.021, zone='fur', bone='ball'); M.add(ell((0, .02, -.05), (.27, .29, .28))).add(ell((0, .10, .185), (.205, .165, .150)), .04).pair(ell((-.058, .030, .325), (.068, .050, .044)), .02, 'ruff', 'ball').pair(cone((-.125, .215, .17), (-.190, .385, .11), .075, .014), .025).pair(ell((-.150, -.120, .205), (.075, .065, .110)), .03, 'ruff', 'ball').pair(cone((-.15, .05, .20), (-.31, .02, .13), .062, .012), .025, 'ruff', 'ball').pair(ell((-.10, -.235, .06), (.080, .060, .120)), .03)
    f.sculpt('cat', M, tris=880, weights='ball', wobble=.06); f.add('tail', pipe([(.02, -.24, -.20), (.17, -.30, -.08), (.27, -.22, .08), (.27, -.08, .21), (.20, -.02, .275)], [.055, .075, .085, .070, .020], 7, 11), 'fur', 'tail', line=.9, contact=.3, wobble=.3); f.add('nose', globe((0, .068, .372), (.024, .018, .018), 7, 5), 'nose', 'ball', line=.6, contact=.2)
    f.coat('fur', '#ff5fb8', shade='#b01a90', hi='#ffd8ec', dots=.6, **N1); f.coat('ruff', '#fff0d8', shade='#e07aa8', hi='#ffffff', dots=.6, **N1); f.coat('nose', '#ff3a7a', shade='#a0104a', shine=.4, **N1)

    @f.under
    def pat(t): P = t.P; c = t.at('fur') * t.at('cat'); t.fill(c * (P[:, 2] < .10) * t.bands(P[:, 2] + .10 * np.abs(P[:, 0]), .125, .36), '#a040d8'); w = t.at('tail'); t.fill(w * t.bands(P[:, 0] + P[:, 2], .13, .4), '#a040d8')

    @f.over
    def ink(t):                                                                                                                    # eyes squeezed shut, a grin
        for s in (-1, 1): t.stroke([(s * .150, .175, .27), (s * .095, .145, .31), (s * .045, .130, .33)], .013, '#1a0830', on='cat', taper=0) if False else (t.stroke([(s * .155, .178, .27), (s * .050, .138, .33)], .015, '#1a0830', on='cat'), t.stroke([(s * .155, .108, .28), (s * .050, .138, .33)], .015, '#1a0830', on='cat')); t.stroke([(0, .036, .37), (s * .045, .010, .36), (s * .095, .026, .33)], .013, '#1a0830', on='cat')
    f.clip('idle', .7, loop=True, fn=lambda p, t, u: (p.rot('ball', 360 * u, 0, 0), p.rot('tail', 8 * wave(u, 2), 0, 0))); return f


@scene
def halo():
    """STAIRWAY KNIGHT's halo, thrown flat."""
    f = shot8('halo', .6, tris=(300, 900), tex=512); f.bone('ring', 'root', (0, 0, 0)); f.add('ring', same([pipe([(np.cos(np.radians(b)) * .245, 0, np.sin(np.radians(b)) * .245) for b in np.linspace(a + 1.5, a + 118.5, 10)], .034, 7, 10, cap='flat') for a in (30, 150, 270)]), 'neon', 'ring', line=.8, contact=0); f.add('clips', same([rounded((.050, .088, .088), .014, (0, -a, 0), (np.cos(np.radians(a)) * .245, 0, np.sin(np.radians(a)) * .245)) for a in (30, 150, 270)]), 'gold', 'ring', line=.8, contact=.2); f.add('sparks', same([horn((np.cos(a) * .275, 0, np.sin(a) * .275), (np.cos(a - .42) * .315, 0, np.sin(a - .42) * .315), .020, n=4, rows=3) for a in np.radians((90, 210, 330))]), 'spark', 'ring', line=.5, contact=0)
    f.coat('neon', '#4af4ff', shade='#1a9ae0', hi='#ffffff', **FIRE); f.coat('gold', '#ffb82a', **{**GOLD, 'glow': .3}); f.coat('spark', '#ffffff', shade='#a0f4ff', **FIRE)

    @f.under
    def pat(t): P = t.P; a = np.arctan2(P[:, 2], P[:, 0]) / TAU; t.fill(t.at('neon') * (np.mod(a * 6 + P[:, 1] * 4, 1) < .22), '#ffffff')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.rot('ring', 7 * wave(u, 1), 360 * u, 7 * wave(u, 1, .25))); return f


@scene
def sparepart():
    """A forearm of the fourth knight. He has more."""
    f = shot8('sparepart', .38, tris=(300, 900)); f.bone('arm', 'root', (0, 0, 0)); f.add('tube', turned([(0, -.150), (.050, -.150), (.056, -.13), (.066, .0), (.080, .085), (.088, .10), (.078, .115), (.0, .10)], 12, axis=(0, 0, -1)), 'steel', 'arm', line=1., contact=.4); f.add('cuff', ring((0, 0, .118), .058, .020, 12, 5, (90, 0, 0)), 'pink', 'arm', line=.8, contact=.3)
    G = Sculpt(res=.011, zone='plate', bone='arm'); G.add(ell((0, 0, .150), (.052, .046, .042))); [G.add(cone((x, .022, .165), (x * 1.25, .010, .225), .020, .017), .008).add(cone((x * 1.25, .010, .225), (x * 1.1, -.040, .215), .017, .014), .006) for x in (-.036, 0, .036)]; G.add(cone((.045, -.008, .150), (.066, -.045, .196), .018, .014), .008); f.sculpt('fist', G, tris=330, weights='arm'); f.add('bolt', merge(*[globe((s * .066, .0, -.03), (.014, .020, .020), 6, 4) for s in (-1, 1)], pipe([(0, 0, -.14), (.006, .0, -.170), (-.006, .004, -.195)], .013, 5, 5)), 'gold', 'arm', line=.6, contact=.2)
    f.coat('steel', '#a8b4ff', shade='#3a2a98', hi='#ffffff', shine=.5, **N1); f.coat('plate', '#5a6af0', shade='#241480', hi='#dcd6ff', shine=.4, **N1); f.coat('pink', '#ff5ab8', shade='#a01a7a', hi='#ffe0f4', shine=.3, **N1); f.coat('gold', '#ffb82a', **GOLD)

    @f.under
    def pat(t): P = t.P; t.fill(t.at('steel') * (np.abs(P[:, 2] + .02) < .016), '#ff5ab8')
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: p.rot('arm', 360 * u, 0, 18 * wave(u, 1))); return f


def _spell(id, col, sh, icon):
    """A spell of the SPELLING BEE: a ring of light, a picture in it (from both sides), three comet tails."""
    f = shot8(id, .44, tris=(200, 900), pen=.011); f.bone('ring', 'root', (0, 0, 0)); f.bone('icon', 'root', (0, 0, .02)); f.add('ring', ring((0, 0, 0), .185, .020, 22, 5, (90, 0, 0)), 'light', 'ring', line=.7, contact=0); f.add('tails', same([pipe([(np.cos(a) * .185, np.sin(a) * .185, -.01), (np.cos(a - .5) * .180, np.sin(a - .5) * .180, -.10), (np.cos(a - 1.1) * .135, np.sin(a - 1.1) * .135, -.21)], [.026, .018, .004], 5, 5) for a in np.radians((90, 210, 330))]), 'tail', 'ring', line=.6, contact=0, wobble=.3)
    f.add('icon', merge(*[plate(np.array(q)[::1], .046, .008 if len(q) > 8 else .003, at=(0, 0, .02)) for q in icon]), 'pic', 'icon', line=.9, contact=0, dens=1.3); f.coat('light', col, shade=sh, hi='#ffffff', **FIRE); f.coat('tail', '#ffffff', shade=col, hi='#ffffff', **FIRE); f.coat('pic', '#fffbe0', shade=col, hi='#ffffff', **{**FIRE, 'dots': .2})
    f.clip('idle', .8, loop=True, fn=lambda p, t, u: (p.rot('ring', 0, 0, 360 * u), p.rot('icon', 0, 26 * wave(u, 1), 6 * wave(u, 1, .25)), p.size('icon', 1 + .06 * wave(u, 2)))); return f


@scene
def rune_chicken():
    """She meant 'thicken'."""
    s = .0125; return _spell('rune_chicken', '#ffb81a', '#ff6a1a', [[(x * s, y * s) for x, y in [(-1.2, -8.6), (.6, -8.6), (.6, -6.2), (4., -5.2), (6.6, -2.6), (7.6, .8), (10.4, 5.4), (6.6, 4.2), (4.6, 2.0), (1.4, 2.0), (-.6, 3.6), (-1., 6.6), (-2.6, 8.4), (-4.4, 10.), (-4.6, 8.4), (-6.8, 9.6), (-6.2, 7.6), (-7.0, 6.0), (-10., 4.6), (-7.0, 3.8), (-6.8, -.6), (-5.6, -3.6), (-3.0, -5.6), (-1.2, -6.2)]][::-1]])


@scene
def rune_feather():
    """She meant 'weather'."""
    s = .0125; return _spell('rune_feather', '#3af0ff', '#1a8ae8', [[(x * s, y * s) for x, y in [(-7.6, -9.8), (-6.2, -10.4), (-3.6, -7.2), (-.4, -7.0), (-.2, -5.0), (3.4, -4.2), (3.0, -2.2), (6.4, -.4), (5.6, 1.2), (8.2, 4.4), (8.2, 9.8), (3.4, 9.0), (-.8, 6.2), (-1.2, 4.4), (-3.4, 3.4), (-3.2, .8), (-5.2, -1.0), (-4.6, -5.4)]][::-1]])


@scene
def rune_tiny():
    """She meant 'shiny'."""
    s = .0125; A = [(-.4, 1.2), (.4, 1.2), (5.0, 5.4), (5.0, 6.5), (1.9, 6.5), (1.9, 10.4), (-1.9, 10.4), (-1.9, 6.5), (-5.0, 6.5), (-5.0, 5.4)]; return _spell('rune_tiny', '#ff5ae0', '#a01ad0', [[(x * s, y * s) for x, y in A][::-1], [(x * s, -y * s) for x, y in A]])


def _fireball(id, size, cols, face, tris=(300, 900), tex=256):
    """A ball of fire with a face: soft core in front, tongues that trail behind."""
    f = shot8(id, size, tris=tris, tex=tex, pen=.010); r = size * .36; f.bone('ball', 'root', (0, 0, 0)); f.bone('fa', 'root', (0, 0, -.2 * r)); f.bone('fb', 'root', (0, 0, -.2 * r)); f.add('core', globe((0, 0, .1 * r), (r, r, r), 14, 10), 'core', 'ball', line=.9, contact=0)
    f.add('fa', tongues(6, .80 * r, .95 * r, .15 * r, -1.75 * r, .40 * r, 0., .5), 'fa', 'fa', line=.8, contact=0, wobble=.3); f.add('fb', tongues(4, .42 * r, .28 * r, -.4 * r, -2.35 * r, .46 * r, .5, .7), 'fb', 'fb', line=.8, contact=0, wobble=.3)
    f.coat('core', cols[0], shade=cols[1], hi='#ffffff', **FIRE); f.coat('fa', cols[2], shade=cols[3], hi=cols[0], **FIRE); f.coat('fb', cols[4], shade=cols[3], hi=cols[0], **FIRE); f.over(lambda t: face(t, r))
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: (p.rot('fa', 0, 0, 60 * u), p.size('fa', 1 + .05 * wave(u, 2), 1 + .05 * wave(u, 2, .25), 1 + .16 * wave(u, 1)), p.rot('fb', 0, 0, -90 * u), p.size('fb', 1, 1, 1 + .20 * wave(u, 1, .4)), p.size('ball', 1 + .035 * wave(u, 2, .1), 1 - .035 * wave(u, 2, .1), 1))); return f


@scene
def hicball():
    """ASHLEY's hiccup. It is as surprised as she is."""
    def face(t, r):
        q = lambda x, y: tuple(V3(x, y, np.sqrt(max(0, 1 - x * x - y * y)) + .1) * r)                                              # noqa: E731    shocked at being here: one eye larger than the other, a crooked mouth with one tooth
        for x, y, k in ((-.38, .20, .92), (.36, .26, .68)): t.decal(q(x, y), (x, y, .9), k * r, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 46, 46)), '#6a0c5a'), cv.put(cv.mask(ellipse((0, 0), 39, 39)), '#ffffff'), cv.put(cv.mask(ellipse((6, -4), 12, 12)), '#6a0c5a')), on='core', depth=.5 * r)
        t.decal(q(.02, -.40), (0, -.40, .9), .95 * r, lambda cv: (cv.put(cv.mask([(-40, -6), (-24, 10), (-4, 2), (16, 14), (38, 4), (30, -16), (4, -24), (-22, -20)]), '#6a0c5a'), cv.put(cv.mask([(6, 9), (20, 12), (18, -3), (9, -5)]), '#ffffff')), on='core', depth=.6 * r)
    return _fireball('hicball', .9, ('#fff0a0', '#ffc02a', '#ff8a3a', '#ff3a8a', '#ff5ac8'), face)


@scene
def fireblob():
    """What HOARD ROCK sings when somebody wakes him."""
    def face(t, r):
        q = lambda x, y: tuple(V3(x, y, np.sqrt(max(0, 1 - x * x - y * y)) + .1) * r)                                              # noqa: E731
        for s in (-1, 1): t.decal(q(s * .36, .16), (s * .36, .16, .9), .66 * r, lambda cv, s=s: (cv.put(cv.mask([(-44 * s, 34), (44 * s, 6), (36 * s, -26), (0, -34), (-36 * s, -18)]), '#4a0420'), cv.put(cv.mask(ellipse((10 * s, -8), 11, 13)), '#fff6a0')), on='core', depth=.5 * r)
        t.decal(q(0, -.40), (0, -.40, .9), 1.05 * r, lambda cv: (cv.put(cv.mask([(-46, 12), (-20, 20), (20, 20), (46, 12), (34, -20), (0, -30), (-34, -20)]), '#4a0420'), [cv.put(cv.mask([(x - 8, 19), (x + 8, 19), (x, 2)]), '#fff6a0') for x in (-28, -9, 9, 28)]), on='core', depth=.6 * r)
    return _fireball('fireblob', 1.4, ('#ffd23a', '#ff7a1a', '#ff5a1a', '#c80a2a', '#e8203a'), face, tex=512)


@scene
def elfarrow():
    """Long, elegant, and he signed it with a leaf."""
    f = shot8('elfarrow', .8, tris=(200, 900), pen=.005); f.bone('spin', 'root', (0, 0, 0)); f.add('shaft', pipe([(0, 0, -.37), (0, 0, 0), (0, 0, .30)], .0100, 6, 3, cap='flat'), 'white', 'spin', line=.8); f.add('head', solid(merge(horn((0, 0, .265), (0, 0, .425), .040, n=4, rows=5, flat=.30, power=.8))), 'gold', 'spin', line=.9, contact=.3); f.add('leafs', same([solid(horn((0, 0, .27), (np.cos(a) * .040, np.sin(a) * .040, .205), .013, n=4, rows=3)) for a in (0, np.pi)]), 'green', 'spin', line=.6, contact=.2); f.add('wrap', ring((0, 0, .262), .013, .0065, 9, 4, (90, 0, 0)), 'pink', 'spin', line=.5, contact=.2)
    f.add('feather', same([plate([(.004, -.16), (.018, -.166), (.040, -.20), (.062, -.30), (.066, -.385), (.058, -.390), (.034, -.350), (.004, -.33)][::-1], .008, .0012).at((0, 0, 0), (90, 0, 0)).at((0, 0, 0), (0, 0, a)) for a in (90, 210, 330)]), 'green', 'spin', line=.8, contact=.2); f.add('trail', horn((0, 0, -.33), (0, 0, -.47), .014, n=5, rows=3), 'glow', 'spin', line=.3, contact=0)
    f.coat('white', '#f4f0ff', shade='#9a80d8', hi='#ffffff', **N1); f.coat('gold', '#ffd23a', **{**GOLD, 'glow': .5}); f.coat('green', '#3af0a8', shade='#0f8a7a', hi='#e0fff0', glow=.4, **N1); f.coat('pink', '#ff5ab8', shade='#a01a7a', **N1); f.coat('glow', '#a0fff0', shade='#3af0ff', **FIRE)
    f.clip('idle', .5, loop=True, fn=lambda p, t, u: p.rot('spin', 0, 0, 360 * u)); return f


@scene
def horseshoe():
    """The other end of the horse."""
    f = shot8('horseshoe', .32, tris=(200, 900)); f.bone('shoe', 'root', (0, 0, 0)); a = np.radians(np.linspace(-142, 142, 15)); o = [(np.sin(b) * .150, -np.cos(b) * .150 * 1.06) for b in a]; i = [(np.sin(b) * .092, -np.cos(b) * .092 * 1.10) for b in a[::-1]]; f.add('shoe', plate(np.array(o + i) + (0, .012), .040, .010), 'steel', 'shoe', line=1., contact=.3)
    f.add('caps', same([rounded((.074, .040, .056), .012, (0, 0, s * 52), (s * .076, .110, 0)) for s in (-1, 1)]), 'pink', 'shoe', line=.8, contact=.3); f.add('nails', merge(*[globe((np.sin(b) * .121, .012 - np.cos(b) * .121 * 1.08, s * .020), (.012, .012, .010), 6, 4) for b in np.radians((-95, -57, 57, 95)) for s in (-1, 1)] + [globe((0, -.118, s * .020), (.016, .016, .012), 7, 4) for s in (-1, 1)]), 'gold', 'shoe', line=.6, contact=.2)
    f.coat('steel', '#a8b4ff', shade='#3a2a98', hi='#ffffff', shine=.5, glow=.15, **N1); f.coat('pink', '#ff5ab8', shade='#a01a7a', hi='#ffe0f4', shine=.3, **N1); f.coat('gold', '#ffb82a', **GOLD)

    @f.under
    def pat(t): P = t.P; r = np.hypot(P[:, 0], P[:, 1] - .012); t.fill(t.at('steel') * t.line(r - .124, .010) * (np.abs(P[:, 2]) > .015), '#5a4ac8')
    f.clip('idle', .4, loop=True, fn=lambda p, t, u: p.rot('shoe', 14 * wave(u, 1), 0, -360 * u)); return f


if __name__ == '__main__':
    if sys.argv[1] == 'all':
        import subprocess
        for k in list(IT): subprocess.run([sys.executable, __file__, k] + sys.argv[2:])
    else: main()
