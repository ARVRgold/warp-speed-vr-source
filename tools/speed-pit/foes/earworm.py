"""THE EARWORM: sixty meters of a song you cannot get rid of; this is the end that hums. Headphones for a crown, an equalizer that dances on it, piano keys for teeth, and in both ears a green plug, because even he cannot stand it any more."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f7worm import *                                                                                                             # noqa: F401,F403
from _f4 import manyhits

f = Foe('earworm', 'THE EARWORM', 'Once in, never out.', floor=FLOOR, size=9., radius=1.9, height=9.4, tex=2048, pen=.0230, accent='#ff5cc4', stats=dict(hp=7500, speed=0.), aim='head', aimLimit=(30, 16), outline=3.0, pitch=10, ground=False); manyhits()
OY = -.75; h = lambda x, y, z: V3(x, y + OY, z)                                                                                   # noqa: E731
f.bone('root', None, (0, 0, 0)); K = 10; HB = h(0, 6.35, -.35); NB = [(0, HB[1] - 12.2, HB[2]), (0, HB[1], HB[2])]
CH = Chain7(f, ['n%d' % i for i in range(K)] + ['head'], NB, 12.2 - 10. + np.arange(K + 1) * 1.0); RN = 1.0
R_ = rings(f, CH, 2.2 - .4, 12.35, .66, RN, 20, name='ring', off=1); LG = legs(f, CH, [6.2, 7.5, 8.8, 10.1, 11.2], RN, 1.0, 1.35)
for n, pa, at in (('jaw', 'head', h(0, 6.86, -.35)), ('tongue', 'jaw', h(0, 6.55, .15)), ('eyeL', 'head', h(-.70, 7.86, 1.12)), ('eyeR', 'head', h(.70, 7.86, 1.12)), ('lidL', 'head', h(-.70, 7.86, 1.12)), ('lidR', 'head', h(.70, 7.86, 1.12)), ('lump', 'root', (0, -7.2, 0)), ('cord', 'head', h(1.70, 7.55, -.70))): f.bone(n, pa, at)

# ---- the head: a soft pink face, cut along its smile
smile = lambda x: h(0, 6.74, 0)[1] + .34 * (np.minimum(np.abs(x), 1.5) / 1.45) ** 2                                               # noqa: E731
XS = np.linspace(-2.6, 2.6, 41); up_ = [(x, float(smile(x))) for x in XS]; ABOVE = extrude((0, 0, 1.40), up_ + [(2.6, 9.), (-2.6, 9.)], 1.95, 0.); BELOW = extrude((0, 0, 1.40), [(-2.6, 2.), (2.6, 2.)] + up_[::-1], 1.95, 0.)


def face(S, b):
    return S.add(ell(h(0, 7.50, .05), (1.56, 1.42, 1.42)), 0, 'pinkz', b).add(ell(h(0, 6.98, .85), (1.30, .74, 1.02)), .40, 'pinkz', b).pair(ell(h(-.98, 7.02, .72), (.62, .54, .66)), .28, 'pinkz', b).add(ell(h(0, 6.55, .40), (1.16, .52, 1.20)), .30, 'pinkz', b)


SF = face(Sculpt(res=.06, zone='pinkz', bone='head'), 'head')


def surf(x, y, S=SF, z1=2.6):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); sh = x.shape; Z = np.linspace(z1, -.6, 161); P = np.stack([np.repeat(x.ravel(), 161), np.repeat(y.ravel(), 161), np.tile(Z, x.size)], 1); d = np.asarray(S(P)).reshape(-1, 161); i = np.argmax(d < 0, 1); return Z[np.where((d < 0).any(1), i, 160)].reshape(sh)


S = face(Sculpt(res=.052, zone='pinkz', bone='head'), 'head'); S.cut(BELOW, .03, 'mouth').cut(ell(h(0, 6.66, .62), (1.02, .60, 1.12)), .03, 'mouth').pair(ell(h(-.70, 7.86, 1.02), (.70, .66, .36)), .10, 'bag').pair(ell(h(-.24, 7.24, 1.88), (.10, .07, .16), (0, 0, 24)), .03, 'mouth', op=1); f.sculpt('skull', S, tris=2900, weights=Soft(.08), dens=1.25)
S = face(Sculpt(res=.052, zone='pinkz', bone='jaw'), 'jaw'); S.cut(ABOVE, .03, 'mouth').cut(plane((0, 0, 1), -.42), 0, 'mouth').cut(ell(h(0, 6.86, .66), (1.02, .46, 1.08)), .03, 'mouth'); f.sculpt('chin', S, tris=1300, weights=Soft(.08), dens=1.15)
f.add('gullet', globe(h(0, 6.72, -.42), (.86, .72, .26), 14, 7), 'gullet', 'head', line=0, contact=0)
_ao = f.ao; f.ao = lambda P, N, *a, **k: _ao(P, N, *a, **k) * np.where((np.abs(P[:, 1] - smile(P[:, 0])) < .030) & (np.abs(P[:, 0]) < 1.7) & (P[:, 2] > -.60), 0., 1.)                       # the flat faces where the head is cut never see light
# ---- eighty-eight keys, most of them his
xs = np.linspace(-1.22, 1.22, 15)
for nm, o, b in (('lipU', .055, 'head'), ('lipD', -.055, 'jaw')): P = np.stack([xs, smile(xs) + o, surf(xs, smile(xs) + o) - .02], 1); f.add(nm, pipe(P, list(.050 + .062 * (1 - (np.abs(xs) / 1.24) ** 2)), 7, 24, up=(0, 0, 1)), 'lip', b, line=.9, contact=.5)
XT = np.linspace(-1.02, 1.02, 11); ZT = surf(XT, smile(XT)) - .20; PU = np.stack([XT, smile(XT) + .10, ZT], 1); PD = np.stack([XT, smile(XT) - .10, ZT], 1)
f.add('keysU', teeth(PU, 12, .40, (0, -1, .02), .092, seed=1, sharp=False, k=4, jitter=.03, gap=.02, flat=.45, shrink=.15), 'key', 'head', line=.8, contact=0, dens=1.1); f.add('keysD', teeth(PD, 12, .34, (0, 1, .02), .092, seed=2, sharp=False, k=4, jitter=.03, gap=.02, flat=.45, shrink=.15), 'key', 'jaw', line=.8, contact=0, dens=1.1)
PB = PU + (0, .02, .055); f.add('black', teeth(PB[:, :] * (.915, 1, 1), 11, .24, (0, -1, .02), .058, seed=1, sharp=False, k=4, jitter=.02, gap=.02, flat=.60, shrink=.1, skip=(2, 6, 9)), 'black', 'head', line=.7, contact=0)
f.add('tongue', globe(h(0, 6.60, .82), (.68, .15, .96), 18, 8).warp(lambda V: V + np.stack([0 * V[:, 0], .14 * np.clip(V[:, 2] - .4, 0, 9) ** 2, 0 * V[:, 0]], 1)), 'tongue', 'tongue', line=.8, contact=.3, dens=1.1)
# ---- eyes that go round and round
for q, s in (('L', -1), ('R', 1)):
    e = h(s * .70, 7.86, 1.12); r = (.60, .54)[q == 'R']; Re = rot((-3, s * 12, 0)); f.add('ball' + q, globe((0, 0, 0), (r, r, r * .80), 20, 12).at(e, R=Re), 'eyew', 'eye' + q, line=.9, contact=0, dens=1.6)
    f.add('lid' + q, cupola(r * 1.10, 0, 90, 16, 5, r * .12).at(deg=(-90, 0, 0)).at(deg=(-(26, 14)[q == 'R'], 0, 0), scale=(1, 1, .86)).at(deg=(0, 0, s * -9)).at(e, R=Re), 'lid', 'lid' + q, line=.8, contact=0)
    f.add('brow' + q, pipe([(s * 1.42, OY + 8.42, .70), (s * 1.02, OY + 8.74, .98), (s * .40, OY + 8.60, 1.32)], [.07, .15, .09], 7, 9), 'plumz', 'head', line=.9, contact=.4)
EYE = {q: (h(s * .70, 7.86, 1.12), rot((-3, s * 12, 0)), r) for q, s, r in (('L', -1, .60), ('R', 1, .54))}

# ---- ears and what is stuck in them; a hook for an earring
NE = V3(-.60, .04, .80); NE /= np.linalg.norm(NE); EC = h(-1.92, 7.45, .02); f.bone('earL', 'head', h(-1.45, 7.40, -.15)); f.bone('earR', 'head', h(1.45, 7.40, -.15)); Me, eat = ear(f, EC, NE, 1.02, 'earL'); f.mirror('earL')
f.add('stalkL', pipe([h(-1.30, 7.40, -.20), h(-1.66, 7.42, -.16), h(-1.90, 7.42, -.12)], [.42, .34, .30], 9, 4), 'pinkz', 'earL', line=.6, contact=.4); f.mirror('stalkL')
PC = eat(.02, .02, .10); f.bone('plugL', 'earL', PC); f.bone('plugR', 'earR', PC * (-1, 1, 1)); f.add('plugL', turned([(0, -.10), (.30, -.10), (.33, .06), (.34, .30), (.31, .46), (.235, .60), (.12, .68), (0, .70)], 14, at=PC, R=aim(NE)), 'plug', 'plugL', line=1., contact=0, dens=1.2); f.mirror('plugL')
HK = eat(-.16, -.86, .06); f.bone('hook', 'earL', HK); k_ = lambda x, y, z: HK + V3(x, y, z)                                      # noqa: E731
f.add('hook', merge(ring(k_(0, -.02, .02), .11, .032, 12, 6, (90, 40, 0)), pipe([k_(0, -.12, .04), k_(0, -.50, .05), k_(0, -.78, .06), k_(.10, -.98, .10), k_(.28, -1.02, .16), k_(.40, -.88, .20), k_(.40, -.66, .20)], [.045, .052, .055, .058, .055, .050, .040], 8, 20), horn(k_(.40, -.70, .20), k_(.38, -.46, .20), .052, n=7, rows=3), horn(k_(.40, -.72, .20), k_(.27, -.60, .16), .034, n=5, rows=3)), 'hook', 'hook', line=.9, contact=0, dens=1.2)
# ---- headphones: the band is the crown, the equalizer its points
CB = h(0, 7.62, -.66); arc = np.radians(np.linspace(196, -16, 15)); BD = np.stack([np.cos(arc) * 1.72, CB[1] + np.sin(arc) * 1.44, 0 * arc + CB[2] + .22 * np.sin(arc)], 1); f.add('band', pipe(BD, .15, 8, 26, flat=1.5, up=(0, 0, 1)), 'phone', 'head', line=1., contact=.4)
f.add('cups', merge(*[turned([(0, -.20), (.52, -.20), (.60, -.10), (.60, .06), (.50, .20), (.30, .26), (0, .27)], 18, zones=['pad', 'pad', 'phone', 'phone', 'trim', 'trim']).at(deg=(0, 0, -s * 90)).at((s * 1.74, CB[1] - .30, CB[2])) for s in (-1, 1)]), 'phone', 'head', line=1., contact=.4)
EQ = []
for i, (a, l) in enumerate(zip((148, 126, 106, 88, 70, 50, 28), (.62, .95, .72, 1.18, .84, 1.02, .58))):
    a_ = np.radians(a); b0 = V3(np.cos(a_) * 1.72, CB[1] + np.sin(a_) * 1.44, CB[2] + .22 * np.sin(a_)); d = V3(np.cos(a_) * .55, 1., 0); d /= np.linalg.norm(d); f.bone('eq%d' % i, 'head', b0); f.add('eq%d' % i, rounded((.27, l + .10, .25), .05).at((0, l / 2 + .06, 0)).at(R=turn(V3(0, 1, 0), d)).at(b0), 'eqz', 'eq%d' % i, line=.9, contact=.3); EQ.append((b0, d))
f.add('cord', pipe([h(1.74, 7.10, -.70) + V3(.13 * np.sin(k * 1.9), -k * .115, .13 * np.cos(k * 1.9)) for k in range(16)] + [h(1.74, 5.20, -.70)], .045, 5, 48), 'trim', 'cord', line=.7, contact=.2); f.add('jack', turned([(0, -.62), (.05, -.60), (.075, -.50), (.045, -.44), (.075, -.38), (.075, -.12), (.13, -.10), (.14, .16), (.08, .22), (0, .22)], 10, zones=['hook'] * 5 + ['trim'] * 4, at=h(1.74, 5.10, -.70)), 'trim', 'cord', line=.7, contact=.2)
f.add('lump', globe((0, -7.2, 0), (1.32, .95, 1.32), 18, 9), 'pinkz', 'lump', line=1., contact=0)

# ---- colors
N0 = dict(grime=0, scuff=0); coats(f); f.coat('bag', '#c83ae0', shade='#5a1490', hi='#ffc8ff', light=0, ao=.3, crease=.3, **N0); f.coat('mouth', '#4c0a48', shade='#220424', light=0, **N0); f.coat('gullet', '#2a0430', shade='#120216', light=0, ao=0, **N0); f.coat('lip', '#d01a86', shade='#5a0a5c', hi='#ffb8dc', shine=.6, **N0); f.coat('tongue', '#ff7a8c', shade='#a0207c', hi='#ffe0e0', shine=.4, ao=.2, **N0)
f.coat('key', '#fff8ea', shade='#c8a8d8', hi='#ffffff', shine=.5, glow=.35, ao=0, **N0); f.coat('black', '#1c1040', shade='#0a0620', hi='#8a7ae0', shine=.7, ao=0, **N0); f.coat('eyew', '#fff8e4', shade='#b0a0e0', hi='#ffffff', shine=.8, glow=.6, dots=.3, light=0, ao=.1, crease=0, **N0); f.coat('lid', PLUM, shade=PLUMS, hi=PLUMH, light=0, ao=0, crease=0, **N0)
f.coat('earin', '#7a24c0', shade='#2c0c5c', hi='#d8a8ff', light=0, **N0); f.coat('earin2', '#ff8ad8', shade='#a02a9a', hi='#ffe0f6', **N0); green(f, 'plug', glow=.95); f.coat('hook', YEL7, shade='#c06a10', hi='#fffbd0', glow=.60, shine=.6, ao=.1, crease=.2, dots=.5, **N0) if 'YEL7' in globals() else f.coat('hook', '#ffc81a', shade='#c0600f', hi='#fffbd0', glow=.60, shine=.6, ao=.1, crease=.2, dots=.5, **N0)
f.coat('phone', '#12b8c4', shade='#0a3a88', hi='#c8fff8', shine=.55, **N0); f.coat('pad', '#2a1a70', shade='#120a3c', hi='#9a8af0', **N0); f.coat('trim', '#fff2e2', shade='#a88ad0', hi='#ffffff', shine=.3, **N0); f.coat('eqz', '#ff8a1e', shade='#c02a4a', hi='#fff0b0', glow=.75, ao=0, crease=.2, **N0)


@f.under
def pattern(t):
    x, y, z = t.P.T; socks(t, LG, 1.35)
    for q, (e, Re, r) in EYE.items():                                                                                             # the spiral: two arms, a small hole in the middle
        v = (t.P - e) @ Re; rr = np.hypot(v[:, 0], v[:, 1]) / r; a = np.arctan2(v[:, 1], v[:, 0]) / TAU; k = np.abs(np.mod(a * 2 + rr * 3.1, 1) - .5) * 2; w = t.at('ball' + q) * (v[:, 2] > 0); t.fill(w * ss(.46, .54, k) * (rr < .97), '#8a1af0'); t.fill(w * t.edge((rr - .17) * r), '#1a0838')
    ta = t.at('tongue'); d = np.hypot(x, z - 1.18); t.fill(ta * (t.N[:, 1] > 0) * t.edge(np.abs(np.mod(d, .105) - .052) - .012) * (d > .30), '#c02a6a'); t.fill(ta * (t.N[:, 1] > 0) * t.edge(d - .27), '#ff9a1e'); t.fill(ta * (t.N[:, 1] > 0) * t.edge(d - .05), '#4c0a48')
    for i, (b0, d) in enumerate(EQ): q = (t.P - b0) @ d; e = t.at('eq%d' % i); t.fill(e * (q > .46), '#ff4a7a'); t.fill(e * (q > .78), '#ff5cc4'); t.fill(e * t.edge(np.abs(np.mod(q + .02, .16) - .08) - .014), '#5a0a5c')
    nm = [n for n, a, b in R_]; ry = y - HB[1] + 12.2
    for i, (n, a, b) in enumerate(R_):                                                                                            # every ring wears a lighter bib in front
        m = t.at(n); t.fill(m * t.edge((np.hypot(x / .50, (ry - (a + b) / 2) / (.40 * (b - a))) - 1) * .2) * (z > HB[2]), PEACH if i % 2 == 1 - 0 else '#c880ff')
    k = t.at('skull') * t.at('pinkz') + t.at('chin') * t.at('pinkz'); t.fill(np.clip(k, 0, 1) * ss(.42, .16, np.linalg.norm((np.abs(x) - 1.16, y - OY - 7.12, z - 1.15), axis=0)) * .75, '#ff2a94'); s_ = t.at('skull') * t.at('pinkz'); c = [(-.35, 8.62), (.05, 8.72), (.42, 8.60), (-.12, 8.45), (.24, 8.42)]
    for cx, cy in c: t.fill(s_ * (z > 0) * t.edge(np.hypot(x - cx, y - OY - cy) - .075), PLUM)
    p = t.at('plugL')
    q = t.P - PC; al = q @ NE; ra = np.linalg.norm(q - al[:, None] * NE, axis=1); t.fill(p * t.edge(np.abs(al - .30) - .022), '#e8ffb0'); t.fill(p * t.edge(np.abs(ra - .14) - .016) * (al > .5), '#3a9a10')


@f.over
def drawings(t):
    [t.stitch([V3(s * 1.50, y + OY, .10 - .25 * (y - 7.9)) for y in (8.30, 8.12, 7.94)], on='skull', color='#ffe0f6') for s in (-1, 1)]
    for i, col in ((6, '#ff8a1e'), (9, '#12b8c4'), (12, '#ff8a1e')): n, a, b = R_[i]; t.at(n); s = 1 if i % 2 else -1; patch(t, n, V3(s * .78, (a + b) / 2 - 12.2 + HB[1], HB[2] + .62), (s * .78, 0, .62), .46, col, deg=12 * s, seed=i)


# ================================================================================================ moves: a pose = the line of the neck (six points), the attitude of the head, jaw, lids, crown
SW = [('cord', 1.6, .22, .9), (['earL'], 2.6, .20, .5), (['earR'], 2.6, .20, .5), ('hook', 2.0, .22, .8)]
LEGS = [q[0] for q in LG]


def Q(pts, h=(0, 0, 0), jaw=0., lid=(0., 0.), eq=1., br=0.): return dict(pts=np.array(pts, float), h=np.array(h, float), jaw=float(jaw), lid=np.array(lid, float), eq=float(eq), br=float(br))
def mix7(a, b, k): return {n: a[n] + (b[n] - a[n]) * k for n in a}                                                                # noqa: E302


def seq(t, *ks):
    if t <= ks[0][0]: return dict(ks[0][1])
    for a, b in zip(ks[:-1], ks[1:]):
        if t <= b[0]: return mix7(a[1], b[1], key(t, (a[0], 0.), (b[0], 1., b[2] if len(b) > 2 else 'ease')))
    return dict(ks[-1][1])


def q_(q, d=(0, 0, 0), **kw):
    """Same pose, the head end moved by d (the lower points less and less), other keys replaced."""
    o = dict(q); d = np.asarray(d, float); o['pts'] = q['pts'] + np.array([0, 0, .12, .42, .80, 1.])[:, None] * d
    for k, v in kw.items(): o[k] = np.array(v, float) if np.ndim(v) else float(v)
    return o


def put7(p, q, t=0., spin=0., beat=None, lump=None, step=1., plug=1.):
    """Applies a pose. spin = degrees the spirals have turned; beat = phase of the music in beats (the crown dances); lump = 0 (throat) to 1 (ground)."""
    H = rot(q['h']); CH.pose(p, q['pts'], end=H); p.rot('jaw', float(q['jaw'])); p.rot('tongue', -.16 * float(q['jaw']))
    for s, l, sg in (('L', q['lid'][0], 1), ('R', q['lid'][1], -1)): p.rot('lid' + s, float(l)); p.turn('eye' + s, EYE[s][1] @ rot((0, 0, -spin * 1.)) @ EYE[s][1].T); p.size('plug' + s, plug)
    for i in range(7): b = t * 2 if beat is None else beat; v = .74 + .42 * abs(np.sin(np.pi * (b + i * .37))) * (1 if i % 2 else .8) + .10 * np.sin(i * 2.1 + b * 5); p.size('eq%d' % i, 1, max(.12, v * q['eq']), 1)
    for i, n in enumerate(LEGS): p.rot(n, 26 * step * np.sin(TAU * (t * 1.0 - i // 2 * .17 + (i % 2) * .5)), 0, 10 * step * np.cos(TAU * (t - i // 2 * .17)))
    if lump is None: p.size('lump', .01)
    else:
        C = Curve(q['pts']); x = C.L - .5 - lump * 6.6; at = C.at(x); M = turn(V3(0, 1, 0), C.tan(x)); j = p.sk.i('lump'); p.D[j] = M; p.c[j, 3:6] = at - p.sk.head[j]; k = min(1, (1 - lump) * 6 + .05); p.size('lump', k, 1, k)
    p._w = None; return p


I0 = Q([(0, -7, 0), (0, -2.4, 0), (0, .8, -.10), (0, 2.9, -.95), (0, 4.5, -.85), (0, 5.60, -.25)], (4, 0, 0), 9, (6, 6))


def idle_(u): s = wave(u, 1); return q_(I0, (.42 * s, .10 * wave(u, 2), .10 * wave(u, 2, .2)), h=(4 + 3 * wave(u, 2), 5 * s, -5 * s), jaw=9 + 3 * abs(wave(u, 1)), lid=(6 + 60 * bump(u, .44, .50), 6 + 60 * bump(u, .44, .50)))


f.clip('idle', 4.0, loop=True, fn=lambda p, t, u: put7(p, idle_(u), t, 360 * u, beat=t * 2), follow=SW)
f.clip('move', 2.0, loop=True, fn=lambda p, t, u: put7(p, q_(I0, (.9 * wave(u, 1), -.12 * abs(wave(u, 1)), .3 * wave(u, 2)), h=(4, 14 * wave(u, 1, .1), -9 * wave(u, 1))), t, 180 * u, beat=t * 2, step=1.5), follow=SW)


def hum(p, t, u): b = abs(wave(u, 2)); s = wave(u, 1); put7(p, q_(I0, (.75 * s, -.30 * b, .16 * wave(u, 2, .1)), h=(8 + 5 * b, 4 * s, -13 * s), jaw=5, lid=(44, 44), eq=1.25), t, 180 * u, beat=t * 2, step=1.4)                                                            # noqa: E704


f.clip('hum', 2.0, loop=True, fn=hum, follow=SW)
DEEP = Q([(0, -30, 0), (0, -24, 0), (0, -18, 0), (0, -13, 0), (0, -9, 0), (0, -5.6, 0)], (0, 0, 0), 0, (60, 60), .3); HIGH = Q([(0, -7, 0), (0, -2.0, 0), (0, 1.2, 0), (0, 3.4, -.15), (0, 5.4, -.2), (0, 7.1, .0)], (-26, 0, 0), 46, (-12, -12), 1.5)
f.clip('hidden', 1.0, loop=True, fn=lambda p, t, u: put7(p, DEEP, t, 180 * u), floor=None)


def rise(p, t, u): q = seq(t, (0, DEEP), (.42, q_(DEEP, h=(-20, 0, 0))), (.78, HIGH, 'out'), (1.15, q_(HIGH, (0, -.3, .1), jaw=50)), (1.80, idle_(0.))); q['h'] = q['h'] + V3(0, 0, 9 * np.sin(t * 13) * bump(t, .5, 1.5)); put7(p, q, t, 360 * u)                  # noqa: E704


f.clip('rise', 1.8, fn=rise, events=dict(shock=.50, land=.50), follow=SW, floor=None)
f.clip('spawn', 1.8, fn=rise, events=dict(shock=.50, land=.50), follow=SW, floor=None)
f.clip('sink', 1.4, fn=lambda p, t, u: put7(p, seq(t, (0, idle_(0.)), (.30, q_(I0, (0, .8, .1), h=(-12, 0, 0), lid=(-12, -12), jaw=16), 'out'), (.42, q_(I0, (0, .85, .1), h=(-10, 0, 0), lid=(-12, -12), jaw=16)), (1.15, DEEP, 'in'), (1.4, DEEP)), t, 200 * u), follow=SW, floor=None)
# ---- strike: rears, slams the ground, lies there
REAR = Q([(0, -7, 0), (0, -2.4, 0), (0, .9, -.55), (0, 3.0, -1.9), (0, 4.9, -2.7), (0, 6.5, -2.0)], (30, 0, 0), 26, (-12, -12), 1.5); HITQ = Q([(0, -7, 0), (0, -1.6, 0), (0, 1.5, .75), (0, 2.6, 2.7), (0, 1.62, 4.7), (0, .72, 6.25)], (13, 0, 0), 0, (70, 70), .4)


def tell_strike(p, t, u): q = seq(t, (0, idle_(0.)), (.18, q_(I0, (0, -.5, .5), h=(20, 0, 0), lid=(30, 30))), (.55, REAR, 'back'), (.90, q_(REAR, (0, .12, -.2)))); put7(p, q_(q, (.05 * tremble(t, .5, .6, .9), 0, 0)), t, 240 * u, plug=1 + .20 * bump(t, .4, 1.2))    # noqa: E704


f.clip('tell_strike', .9, fn=tell_strike, follow=SW)


def do_strike(p, t, u):
    q = seq(t, (0, q_(REAR, (0, .12, -.2))), (.10, q_(REAR, (0, .35, -.4), h=(18, 0, 0), jaw=40)), (.30, HITQ, 'in'), (.40, q_(HITQ, (0, .30, 0), h=(4, 0, 0), jaw=12), 'out'), (.52, HITQ, 'in'), (.92, HITQ), (1.25, q_(I0, (0, .2, .8), h=(10, 0, 0), lid=(20, 20))), (1.6, idle_(0.))); put7(p, q, t, 90 * u, beat=t * 2 if t > .9 else 0)


f.clip('do_strike', 1.6, fn=do_strike, events=dict(strike=.30, shock=.32), follow=SW)


def stuck(p, t, u):                                                                                                               # chin in the lawn, pulls and pulls; both ears stand open to the front
    k = bump(u, .05, .45) + bump(u, .55, .95); q = q_(HITQ, (0, .05 * k, -.10 * k), h=(13 - 6 * k, 5 * wave(u, 1), 6 * wave(u, 2) * k), jaw=4 + 8 * k, lid=(20, 40), eq=.6); q['pts'][3:5] += (0, .55 * k, -.2 * k); put7(p, q, t, 720 * u, step=2.); [p.size('plug' + s, 1.18 + .08 * wave(u, 4)) for s in 'LR']; p.rot('earL', 0, -14 - 8 * k, 0); p.rot('earR', 0, 14 + 8 * k, 0)


f.clip('stuck', 1.6, loop=True, fn=stuck, follow=SW[:1])
# ---- swallow: opens like a garage, breathes in, shuts, and you can watch it go down
OPEN = q_(I0, (0, -.2, 1.5), h=(-20, 0, 0), jaw=62, lid=(-14, -14), eq=1.4)
f.clip('tell_swallow', .8, fn=lambda p, t, u: put7(p, seq(t, (0, idle_(0.)), (.16, q_(I0, (0, .3, -.6), h=(12, 0, 0), jaw=0, lid=(30, 30))), (.42, OPEN, 'back'), (.80, q_(OPEN, (.05 * tremble(t, .4, .5, .8), 0, .1), jaw=64))), t, 240 * u), events=dict(open=.40), follow=SW)


def swallow(p, t, u): put7(p, q_(OPEN, (.12 * wave(u, 1), .06 * wave(u, 2), .12 + .10 * wave(u, 2, .2)), jaw=64 + 4 * wave(u, 4), h=(-20 + 2 * wave(u, 2), 3 * wave(u, 1), 3 * wave(u, 1, .3))), t, 1080 * u); p.rot('tongue', 10 * wave(u, 4), 8 * wave(u, 3), 0); p.size('hook', 1.)                               # noqa: E704


f.clip('swallow', 1.0, loop=True, fn=swallow, follow=SW)
FULL = q_(I0, (0, .1, .3), h=(-8, 0, 0), jaw=-2, lid=(56, 56))
f.clip('gulp', 1.2, fn=lambda p, t, u: put7(p, seq(t, (0, q_(OPEN, (0, 0, .1), jaw=64)), (.15, q_(I0, (0, .1, .9), h=(6, 0, 0), jaw=-2, lid=(30, 30)), 'in'), (.32, FULL), (.62, q_(FULL, (0, -.35, 0), h=(10, 0, 0))), (1.0, q_(I0, (0, 0, 0), jaw=14, lid=(30, 20))), (1.2, idle_(0.))), t, 200 * u, lump=ramp(t, .15, 1.12) if .12 < t < 1.12 else None), events=dict(shut=.15), follow=SW)
BACK = q_(REAR, (0, -.2, .3), h=(-16, 0, 0), jaw=-2, lid=(40, 40)); OUT_ = q_(I0, (0, -.7, 2.6), h=(8, 0, 0), jaw=66, lid=(-14, -14), eq=1.5)
f.clip('tell_spit', .9, fn=lambda p, t, u: put7(p, seq(t, (0, idle_(0.)), (.26, q_(I0, (0, -.7, 0), h=(14, 0, 0), jaw=0, lid=(30, 30))), (.66, BACK, 'back'), (.90, q_(BACK, (.06 * tremble(t, .5, .6, .9), .1, -.1)))), t, 200 * u, lump=1 - ramp(t, .10, .80) * .98 if t > .10 else None), follow=SW)
f.clip('do_spit', 1.0, fn=lambda p, t, u: put7(p, seq(t, (0, q_(BACK, (0, .1, -.1))), (.10, q_(BACK, (0, .2, -.2), jaw=20)), (.20, OUT_, 'in'), (.36, q_(OUT_, (0, .2, -.3), jaw=58)), (.62, q_(I0, (0, .1, .4), jaw=24, lid=(20, 20))), (1.0, idle_(0.))), t, 200 * u, lump=.02 if t < .12 else None), events=dict(fire=.20), follow=SW)


def inmouth(p, k, sw):
    """The hook hangs in the throat instead of on the ear: k = 0 (ear) or 1, sw = swing in degrees."""
    if k < .5: return
    j = p.sk.i('hook'); A, T = p.world(); i = p.sk.i('head'); at = T[i] + A[i] @ (h(0, 7.12, .55) - p.sk.head[i]); e = p.sk.parent[j]; M = A[i] @ rot((sw, 90, 0)); p.D[j] = A[e].T @ M; p.c[j, 3:6] = A[e].T @ (at - T[e]) - (p.sk.head[j] - p.sk.head[e]); p.size('hook', 1.15); p._w = None


def cough(p, t, u):                                                                                                               # three big coughs, mouth open in between, THE HOOK swinging where it can be reached
    c = sum(bump(t, a, a + .34) for a in (.34, .94, 1.54)); O = q_(I0, (0, -1.5, 2.5), h=(2, 0, 0), jaw=52, lid=(10, 20)); q = seq(t, (0, idle_(0.)), (.28, O), (2.05, O), (2.4, idle_(0.))); q = q_(q, (0, -.55 * c, .60 * c)); q['jaw'] += 12 * c; q['h'] = q['h'] + V3(16 * c, 0, 5 * np.sin(t * 9) * bump(t, .2, 2.1)); q['lid'] = q['lid'] + 50 * c; put7(p, q, t, 300 * u, step=1.5); inmouth(p, float(.24 < t < 2.12), 26 * np.sin(t * 8.) * (1 + .5 * c))


f.clip('cough', 2.4, fn=cough, events=[(.42, 'cough'), (1.02, 'cough'), (1.62, 'cough')], follow=SW[:3])


def roar(p, t, u): k = bump(t, .34, 1.5); q = seq(t, (0, idle_(0.)), (.28, q_(I0, (0, -.9, .2), h=(22, 0, 0), jaw=0, lid=(50, 50))), (.44, q_(HIGH, (0, 0, .5), h=(-30, 0, 0), jaw=66), 'back'), (1.30, q_(HIGH, (0, .1, .5), h=(-26, 0, 0), jaw=60)), (1.8, idle_(0.))); q['h'] = q['h'] + V3(0, 0, 11 * np.sin(t * 15) * k); q['eq'] = q['eq'] * (1 + .5 * k); put7(p, q, t, 720 * u, beat=t * 6, step=2.)      # noqa: E704


f.clip('roar', 1.8, fn=roar, events=dict(shock=.40), follow=SW)
OW = q_(I0, (.3, .2, -.9), h=(-24, 14, 12), jaw=34, lid=(-16, 50))
f.clip('hurt', .3, fn=lambda p, t, u: put7(p, mix7(idle_(0.), OW, .75 * hit(u)), t, 0), follow=SW)
f.clip('hurtbig', .8, fn=lambda p, t, u: put7(p, seq(t, (0, idle_(0.)), (.12, q_(OW, (.5, .3, -.9), jaw=56), 'out'), (.30, q_(OW, (-.6, 0, -.4), h=(-10, -16, -14), lid=(50, -16))), (.48, q_(OW, (.2, 0, 0), h=(6, 8, 8), jaw=20))) if t < .48 else mix7(q_(OW, (.2, 0, 0), h=(6, 8, 8), jaw=20), idle_(0.), ramp(t, .48, .8)), t, 1080 * u), follow=SW)
f.clip('stun', 2.0, loop=True, fn=lambda p, t, u: put7(p, q_(I0, (1.0 * wave(u, 1), -.7 + .15 * wave(u, 2), .8 * wave(u, 1, .25)), h=(16 + 8 * wave(u, 1, .1), 0, 16 * wave(u, 1, .2)), jaw=26 + 6 * wave(u, 2), lid=(28, 44), eq=.45), t, 1080 * u, step=.4), follow=SW)


def taunt(p, t, u):                                                                                                               # conducts his own two bars and winks
    a = bump(t, .1, 1.5); put7(p, q_(idle_(0.), (.9 * np.sin(t * TAU / .5 * .5) * a, .4 * a - .3 * abs(np.sin(t * TAU)) * a, .5 * a), h=(-6 * a, 10 * np.sin(t * TAU) * a, 14 * np.sin(t * TAU + .6) * a), jaw=10 + 20 * abs(np.sin(t * TAU)) * a, lid=(6, 6 + 76 * bump(t, .5, 1.2)), eq=1 + .6 * a), t, 360 * u, beat=t * 4, step=1.6)


f.clip('taunt', 1.6, fn=taunt, follow=SW)


def die(p, t, u):                                                                                                                 # both plugs shoot out, he hears himself for the first time, turns pale, sways, and goes down like a chimney
    A_ = q_(HIGH, (0, -.3, .3), h=(-10, 0, 0), jaw=40, lid=(-16, -16), eq=1.6); W1 = q_(I0, (1.6, .4, -.3), h=(-6, 0, -20), jaw=24, lid=(20, 40)); W2 = q_(I0, (-1.4, .5, .2), h=(-4, 0, 18), jaw=24, lid=(40, 20)); W3 = q_(REAR, (0, .3, .4), h=(-20, 0, 0), jaw=40, lid=(-14, -14)); L_ = q_(HITQ, (.5, .45, .3), h=(12, 16, 26), jaw=30, lid=(78, 78), eq=.12)
    q = seq(t, (0, idle_(0.)), (.22, A_, 'back'), (.70, A_), (1.05, W1), (1.42, W2), (1.80, W3), (2.10, L_, 'in'), (2.24, q_(L_, (0, .35, 0)), 'out'), (2.40, L_, 'in'), (3.0, L_)); put7(p, q, t, 1400 * u * (1 - .5 * u), beat=t * 6 if t < 2.1 else 0, step=2. * (t < 2.1))
    k = ramp(t, .18, .75)
    if t > .18:
        for s, n in (('L', NE), ('R', NE * (-1, 1, 1))): v = n * 7 * k + V3(0, 2.2 * np.sin(np.pi * k), 0); p.move('plug' + s, *v); p.rot('plug' + s, 500 * k, 0, 300 * k); p.size('plug' + s, max(.01, 1 - ramp(t, .6, .78)))


f.clip('die', 3.0, fn=die, events=dict(pop=.18, land=2.10), follow=SW)
for s, m in (('L', 1), ('R', -1)): f.hit('plug' + s, 'sphere', .62, NE * (m, 1, 1) * .22, 'weak')
f.hit('head', 'sphere', 1.58, (0, 1.15, .42)); f.hit('jaw', 'box', (2.5, .85, 2.3), (0, -.42, 1.05)); f.hit('head', 'box', (2.9, 1.5, 1.7), (0, 1.25, 1.35)); f.hit('hook', 'box', (.75, 1.2, .5), (.12, -.5, .1), 'armor'); f.hit('cord', 'capsule', (.16, 2.6), (0, -1.4, 0), 'armor'); f.hit('head', 'box', (3.6, .5, .5), (0, 2.75, -.25), 'armor')
for i in range(0, 10): f.hit('n%d' % i, 'capsule', (1.28, 2.5), (0, .5, .05))
f.point('plugL', 'plugL', PC + NE * .7, model=True); f.point('plugR', 'plugR', (PC + NE * .7) * (-1, 1, 1), model=True); f.point('mouth', 'jaw', h(0, 6.75, 1.75), model=True); f.point('hook', 'hook', HK + (.2, -.75, .1), model=True); f.point('crown', 'head', h(0, 9.45, -.45), model=True); f.point('throat', 'head', h(0, 6.75, .35), model=True)

if __name__ == '__main__': f.main()
