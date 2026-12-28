"""UMBRELLA RIOT: LOST PROPERTY took the whole stand. Six umbrellas nobody came back for open one after the other; one of them went inside out long ago.
The stand itself flies along with its mouth open. From the seat you look into the umbrella at the nose, and a duck looks back."""
from gliderkit import *                                                                                                            # noqa: F401,F403


def axes(d, up=(0, 0, 1)):
    """Own axes of an umbrella: y along its stick."""
    y = np.asarray(d, float); y = y / np.linalg.norm(y); z = np.asarray(up, float); z = z - y * (z @ y); z /= np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1)


def canopy(r, h, n=8, inside=False, scallop=.155, thick=.012):
    """Cloth of n gores as one closed shell round +Y, its top at y = 0; inside = blown the wrong way round. Zones: 'out', 'in'."""
    m = n * 2; a = np.arange(m) / m * TAU; prof = [(.30, .055), (.66, .32), (1., 1.)]; V = []
    def layer(o):
        q = [np.array([[0, o, 0]])]
        for k, (rr, yy) in enumerate(prof):
            dip = np.where(np.arange(m) % 2, scallop * (k + 1) / 3, 0.); rad = r * rr * (1 - dip * .75); y = -h * yy * (1 - dip * 1.1) + o * (1 if k < 2 else .55); q.append(np.stack([np.sin(a) * rad, y, np.cos(a) * rad], 1))
        return np.concatenate(q)
    V = np.concatenate([layer(thick / 2), layer(-thick / 2)]); L = 1 + 3 * m; j = np.arange(m); jn = (j + 1) % m; F, Z = [], []
    for s, name in ((0, 'out'), (L, 'in')):
        T = [np.stack([np.full(m, s), s + 1 + j, s + 1 + jn], 1)]
        for k in range(2): a0, b0 = s + 1 + k * m, s + 1 + (k + 1) * m; T += [np.stack([a0 + j, b0 + j, b0 + jn], 1), np.stack([a0 + j, b0 + jn, a0 + jn], 1)]
        T = np.concatenate(T); T = T if s == 0 else T[:, ::-1]; F.append(T); Z += [name] * len(T)
    a0, b0 = 1 + 2 * m, L + 1 + 2 * m; T = np.concatenate([np.stack([a0 + j, b0 + j, b0 + jn], 1), np.stack([a0 + j, b0 + jn, a0 + jn], 1)]); F.append(T); Z += ['out'] * len(T); F = np.concatenate(F)
    if inside: V = V * (1, -1, 1); F = F[:, ::-1]; Z = ['in' if z == 'out' else 'out' for z in Z]
    rim = V[1 + 2 * m:1 + 3 * m]; ms = Mesh(V, F, np.stack([np.r_[np.linspace(0, 1, L), np.linspace(0, 1, L)], np.zeros(2 * L)], 1), [np.r_[rim, rim[:1]]], Z)
    n_ = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = V[F].mean(1); out = np.array([z == 'out' for z in Z]); s = np.sign((n_[:m] * (0, 1, 0)).sum()); ms.F = F if s > 0 or inside else F[:, ::-1]; return ms


def make():
    f = Glider('umbrella_riot', 'UMBRELLA RIOT', '#ff4f9a', '#2f7dff')
    # name: hinge, direction of the stick, radius, height, how far the canopy sits up the stick, window on the slow clock
    U = dict(RWing=((.74, .09, .16), (.44, .90, .02), .50, .24, .62, None), LWing=((-.76, .09, .16), (-.40, .92, -.03), .50, .24, .56, None),
             RMid=((.34, .09, .16), (.06, .97, .20), .39, .20, .90, (.10, .38)), LMid=((-.36, .09, .16), (-.03, .98, .16), .37, .19, .83, (.28, .56)),
             Nose=((0, -.030, .87), (0, .70, .714), .29, .135, .42, (.46, .74)), Top=((0, .24, -.06), (.03, 1, -.18), .25, .15, .84, (.66, 1.)))
    A = {}
    for k, (at, d, r, h, L, w) in U.items():
        R = axes(d); A[k] = (V3(*at), R, r, h, L); side = 1 if at[0] >= 0 else -1; tilt = np.cross(R[:, 1], (0, 0, 1.)); tilt = tilt / np.linalg.norm(tilt) if np.linalg.norm(tilt) > .2 else V3(1, 0, 0)
        f.part(k, at, frame=R, fold=(tilt, -38 if k != 'Nose' else 0), window=w or (0, .9), slow=w is not None, style='snap', squash=(.13, 1.12, .13), axis=tuple(tilt if k != 'Nose' else (1, 0, 0)), bank=.10 * side if 'Wing' in k else .06 * side, rush=-7. if k != 'Nose' else 5., warp=-9. if k != 'Nose' else 6., wag=1.5 if 'Wing' in k else 2.4, rate=(1.3, 1.45, 1.9, 1.7, 1.1, 2.6)[len(A) - 1], phase=len(A) * .17, breathe=.035)
    P = lambda k, x, y, z: A[k][0] + A[k][1] @ V3(x, y, z)                                                                        # noqa: E731
    stick = {}
    for k, (at, R, r, h, L) in A.items():
        inv = k == 'Top'; c = canopy(r, h, 8, inv); c = c.at(at + R @ V3(0, L - (0 if not inv else 0), 0), R=R); c.zone = [k + z for z in c.zone]; f.add('cloth' + k, c, None, k, dens=1. if 'Wing' in k else 1.1, contact=0)
        low = {'Nose': .0, 'Top': .0}.get(k, -.0); f.add('stick' + k, pipe([P(k, 0, low, 0), P(k, 0, L + .02, 0)], .0125, 6, 2, smooth=False), 'stick' + k, k, line=.5, dens=.8)
        f.add('tip' + k, turned([(0, L - .012), (.028, L - .008), (.022, L + .022), (.009, L + .030), (.007, L + .085), (0, L + .10)], 7).at(at, R=R), 'brass', k, line=0, dens=.8)
        # stretchers: from the slider on the stick to the ribs
        s = L - h * (1.02 if not inv else -.15); a = (np.arange(8)) / 8 * TAU; f.add('ribs' + k, same([pipe([P(k, 0, s, 0), P(k, np.sin(b) * r * .60, L - (h * .30 if not inv else -h * .26), np.cos(b) * r * .60)], .0048, 3, 2, smooth=False, cap='flat') for b in a]), 'steel', k, line=0, contact=0, dens=.7)
        f.add('slider' + k, turned([(0, s - .022), (.021, s - .022), (.021, s + .012), (0, s + .012)], 7).at(at, R=R), 'brass', k, line=0, dens=.8)
    # handles: a hook, a hook, a dog's bone, a skull knob, the duck at the nose
    hook = lambda k, s: pipe([P(k, 0, .0, 0), P(k, 0, -.10, 0), P(k, 0, -.165, .025), P(k, 0, -.180, .075), P(k, 0, -.145, .105), P(k, 0, -.115, .100)], .0185, 6, 8)                        # noqa: E731
    f.add('hookR', hook('RWing', 1), 'wood', 'RWing', line=.6); f.add('hookL', hook('LWing', 1), 'candy', 'LWing', line=.6)
    # the stand: a pot with a mouth at its tail, bars for teeth, fire inside
    ax = rot((90, 0, 0)); f.add('stand', turned([(0, -.40), (.118, -.40), (.128, -.42), (.158, -.45), (.186, -.445), (.190, -.415), (.168, -.36), (.182, -.16), (.186, .06), (.166, .26), (.172, .30), (.176, .335), (.150, .345), (.140, .30), (0, .28)], 16, edge=50, zones=['fire', 'lip', 'lip', 'lip', 'lip', 'lip', 'pot', 'pot', 'pot', 'pot', 'lip', 'lip', 'dark', 'dark']).at((0, .135, .10), R=ax), 'pot', 'Hub', dens=1.1)
    # which way did the lathe turn: its low end must be the tail
    lo = f.get('stand').mesh; zt = lo.V[np.argmin(np.abs(np.hypot(lo.V[:, 0], lo.V[:, 1] - .135) - .190)), 2]; tail = -1 if zt < 0 else 1; assert tail == -1, 'the stand flies backward'
    c0 = V3(0, .135, -.342); f.add('teeth', same([horn(c0 + V3(np.sin(a) * .136, np.cos(a) * .136, 0), c0 + V3(np.sin(a) * .058, np.cos(a) * .058, -.018), .026, n=5, rows=3, flat=.6) for a in (np.arange(9) + .5) / 9 * TAU]), 'tooth', 'Hub', line=.5)
    f.add('eyeballs', same([globe((s * .105, .330, -.215), (.052, .052, .046), 10, 6) for s in (1, -1)]), 'eye', 'Hub', line=.8, dens=1.4); f.add('browR', pipe([(.035, .372, -.262), (.105, .392, -.262), (.165, .372, -.235)], [.010, .019, .009], 5, 4), 'dark', 'Hub', line=.5); f.twin('browR')
    f.add('rail', pipe([(-1.02, .09, .16), (0, .09, .16), (1.02, .09, .16)], .022, 7, 3, smooth=False), 'rail', 'Hub', line=.8, dens=.9); f.add('knobs', same([globe((s * 1.03, .09, .16), .042, 8, 4) for s in (1, -1)]), 'brass', 'Hub', line=.7)
    f.add('neck', pipe([(0, .20, .40), (0, .185, .62), (0, .120, .83), (0, .050, .955)], [.024, .021, .018, .015], 6, 6), 'rail', 'Hub', line=.7, dens=.9)
    f.add('band', ring((0, .135, .12), 0.188, .013, 14, 4, (90, 0, 0)), 'brass', 'Hub', line=0)
    # the duck: handle of the umbrella at the nose, it looks back at you
    k = 'Nose'; D = P(k, 0, .0, 0); fw = EYE - D; fw /= np.linalg.norm(fw); du = V3(0, 1, 0) - fw * fw[1]; du /= np.linalg.norm(du); K = np.stack([np.cross(du, fw), du, fw], 1); g = lambda x, y, z: D + K @ V3(x, y, z)    # noqa: E731
    f.add('duck', merge(globe((0, 0, 0), (.066, .064, .066), 12, 7), turned([(0, -.02), (.040, -.02), (.034, .03), (.018, .07), (0, .07)], 9).at((0, .02, -.045), R=look((0, .2, -1)))).at(D, R=K), 'duck', k, dens=1.6)
    f.add('bill', merge(plate(ellipse((0, 0), .046, .032, n=10), .020, .007, dome=.006).at((0, -.012, .066), (62, 0, 0)), plate(ellipse((0, 0), .036, .024, n=8), .013, .005).at((0, -.036, .060), (96, 0, 0))).at(D, R=K), 'bill', k, line=.6, dens=1.6)
    f.add('duckeyes', same([globe(g(s * .031, .026, .048), (.023, .025, .018), 9, 5, R=K) for s in (1, -1)]), 'deye', k, line=.45, dens=2., contact=0); f.add('tuft', same([horn(g(x, .058, .0), g(x * 2.6, .110 - abs(x), -.018), .012, n=4, rows=3) for x in (-.018, .0, .018)]), 'duck', k, line=.4)
    # lost things that came along: a tag, a key, a mitten
    def hang(name, k, x, y, z, L, mesh, zone):
        p0 = P(k, x, y, z); w = lambda V: (np.clip((p0[1] - V[:, 1]) / .30, 0, 1) * .85, V[:, 0] * 0 + hash(name) % 7 * .1 * 0 + .15 * len(name)); f.add(name + 'cord', pipe([p0, p0 - V3(0, L, 0)], .0042, 4, 3), 'stickNose', k, line=0, whip=w, contact=0); f.add(name, mesh.at(p0 - V3(0, L, 0)), zone, k, line=.6, whip=w, dens=1.5, contact=0)
    r, h, L = A['Nose'][2:]; e = lambda i: (np.sin(i / 8 * TAU) * r, L - h, np.cos(i / 8 * TAU) * r)                                                                                                                                # noqa: E731
    hang('tag', 'Nose', *e(6), .045, merge(plate([(-.026, -.085), (.026, -.085), (.026, -.014), (.012, 0), (-.012, 0), (-.026, -.014)], .007, .002)), 'tag')
    mit = [(-.030, -.110), (.026, -.110), (.034, -.075), (.030, -.030), (.024, 0), (-.024, 0), (-.028, -.040), (-.052, -.058), (-.050, -.082), (-.030, -.078)]; hang('mitten', 'Nose', *e(2), .050, plate(mit, .022, .008, dome=.004), 'mitten')
    bar(f, 'rail', 'grip')

    f.coat('RWingout', '#ff4f9a', tint=0, scuff=.05); f.coat('RWingin', '#ff4f9a', tint=0, scuff=0); f.coat('LWingout', '#2f7dff', tint=1, scuff=.05); f.coat('LWingin', '#fff0d0', shade='#c99ab0', scuff=0)
    f.coat('RMidout', '#ffd12e', shade='#c0641a', scuff=.05); f.coat('RMidin', '#1f9fa8', shade='#0f5a72', scuff=0); f.coat('LMidout', '#36c26a', shade='#13705a', scuff=.05); f.coat('LMidin', '#ff8a3c', shade='#b04024', scuff=0)
    f.coat('Noseout', '#ff4a3c', shade='#8f1636', scuff=.05); f.coat('Nosein', '#fff0d0', shade='#c99ab0', scuff=0); f.coat('Topout', '#6a43c8', shade='#331d78', hi='#c0a8ff', scuff=.05); f.coat('Topin', '#a58af0', shade='#5a3ab8', scuff=0)
    for k in U: f.coat('stick' + k, {'RWing': '#a8623a', 'LWing': '#e8dcc8', 'RMid': '#3b2f5e', 'LMid': '#a8623a', 'Nose': '#ffb21e', 'Top': '#3b2f5e'}[k], hi='#ffe6c0', scuff=.1)
    f.coat('brass', '#ffc23a', shade='#a0581c', hi='#fffbd0', shine=.5, scuff=.15); f.coat('steel', '#c4cce0', shade='#6b7498', shine=.4, dots=0, scuff=0); f.coat('rail', '#6a43c8', shade='#331d78', hi='#c0a8ff', scuff=.25); f.coat('wood', '#a8623a', shade='#5a2a24', hi='#ffc890', shine=.2, scuff=.1); f.coat('candy', '#fff4e2', shade='#c99ab0', shine=.3, scuff=0); f.coat('pot', '#19b3ac', shade='#0c5f7c', hi='#a8fff0', shine=.25, scuff=.15); f.coat('lip', '#ffe6b0', shade='#c08a5a', shine=.2, scuff=.2); f.coat('fire', '#ff7a1a', shade='#c0301a', glow=1., dots=.3); f.coat('dark', '#2b2140', shade='#120d1e', hi='#8a7ac8')
    f.coat('tooth', '#fff8e0', shade='#c9a878', shine=.2, scuff=0); f.coat('eye', '#fff6df', shade='#b8a0c8', shine=.5, scuff=0, dots=.4); f.coat('duck', '#ffd92e', shade='#d07a1a', hi='#fffbd0', shine=.3, scuff=0, ao=.5); f.coat('bill', '#ff7a1a', shade='#a83414', hi='#ffd0a0', shine=.3, scuff=0, ao=.5); f.coat('deye', '#ffffff', shade='#b8a0c8', shine=.6, scuff=0, dots=0); f.coat('tag', '#ffe6b0', shade='#c08a5a', scuff=0); f.coat('mitten', '#ff4a3c', shade='#8f1636', scuff=0); f.coat('grip', '#ff4f9a', tint=0, scuff=.05)

    def own(t, k): at, R, r, h, L = A[k]; q = (t.P - at) @ R; return q[:, 0], q[:, 1], q[:, 2], np.hypot(q[:, 0], q[:, 2]), np.arctan2(q[:, 0], q[:, 2]) / TAU * 8

    @f.under
    def cloths(t):
        for k, (at, R, r, h, L) in A.items():
            x, y, z, d, g = own(t, k); o, i = t.at(k + 'out'), t.at(k + 'in'); odd = (np.mod(np.floor(g), 2) < 1) * 1.; u = d / r; s = np.mod(g, 1) - .5; hem = t.edge((.90 - u) * r)
            if k == 'RWing':                                                                                                         # big dots, cream on the team color, like the one she wears
                for m in (o, i):
                    for uu, n_, off in ((.86, 16, .0), (.58, 12, .3), (.30, 6, .1)): c = (np.mod(g / 8 * n_ + off, 1) - .5) / n_ * TAU * uu * r; t.fill(m * t.edge(np.hypot(c, (u - uu) * r) - .034 * (1.15 if uu > .5 else .9)), '#fff4e2')
            if k == 'LWing': t.fill(o * odd, '#fff4e2'); t.fill(o * hem * (1 - odd), '#ffd12e'); t.fill(i * odd, ACCENT); t.fill(i * hem, '#ffd12e')
            if k == 'RMid':                                                                                                          # bumble bee outside, night sky inside
                t.fill(o * t.bands(d, .15, .42), '#2b2140'); rs = np.random.default_rng(5)
                for _ in range(26): a, b = rs.uniform(0, TAU), rs.uniform(.22, .95) * r; t.fill(i * t.edge(np.hypot(x - np.sin(a) * b, z - np.cos(a) * b) - rs.uniform(.006, .016)), '#fff4c0')
            if k == 'LMid': t.fill(o * (np.abs(s) < .20) * (u > .15), '#ffe6b0'); t.fill(o * t.edge(np.abs(np.mod(d, .13) - .065) - .010), '#0f5a4a'); t.fill(i * odd, '#ffd12e')
            if k == 'Nose': t.fill(o * odd, '#fff4e2'); t.fill(i * odd, '#ff9ac4'); t.fill(i * hem, '#22b8c8'); t.fill(i * t.edge((u - .30) * r), '#22b8c8')
            if k == 'Top': t.fill(o * t.bands(g * .1 + d, .14, .5), '#2b2140')
        x, y, z = t.P.T; a = np.arctan2(x, y - .135); m = t.at('pot'); t.fill(m * t.edge(np.abs(z - .02 - .035 * np.sign(np.sin(a * 8)) * np.abs(np.sin(a * 8)) ** .6) - .030), '#ffd12e'); t.fill(m * t.edge(np.abs(z + .17) - .012), '#ff4f9a'); t.fill(t.at('rail') * t.bands(t.P @ V3(1, 0, 1), .16, .16), '#ffd12e'); t.fill(t.at('candy') * t.bands((t.P @ V3(1, 1, 1)), .055, .5), '#ff4a3c')

    @f.over
    def art(t):
        for k, (at, R, r, h, L) in A.items():
            x, y, z, d, g = own(t, k); m = t.at(k + 'out', k + 'in'); i = t.at(k + 'in'); s = np.abs(np.mod(g + .5, 1) - .5) / 8 * TAU * d; t.fill(t.at(k + 'out') * t.edge(s - .0032), INK); t.fill(i * t.edge(s - .0085), INK); t.fill(i * t.edge(s - .0052), '#d8dcf0')           # seams outside, ribs inside
            t.fill(m * t.line(d - r * .915 * (1 - .06 * (np.abs(np.mod(g, 1) - .5) < .25)), .0016) * .8, INK)
        n = t.noise(9, 3, 4)
        x, y, z, d, g = own(t, 'LWing'); hole = t.edge(np.hypot(d * np.sin(g / 8 * TAU) - .20, d * np.cos(g / 8 * TAU) + .28) - .075 - .03 * (n - .5)); m = t.at('LWingout', 'LWingin'); t.fill(m * hole, '#ff8a3c'); u = d * np.sin(g / 8 * TAU) - .20; v = d * np.cos(g / 8 * TAU) + .28; t.fill(m * hole * (np.mod(u + v, .030) < .013), '#ffd12e')               # a patch
        q = lambda c: np.stack([.20 + np.sin(c) * .082, 0 * c, -.28 + np.cos(c) * .082], 1)                                         # noqa: E731
        at, R, r, h, L = A['LWing']; c = np.linspace(0, TAU, 25); w = q(c); w[:, 1] = L - h * np.interp(np.hypot(w[:, 0], w[:, 2]) / r, [0, .3, .66, 1], [0, .055, .32, 1]); t.stitch(w @ R.T + at, gap=.030, length=.028, w=.0030, color='#fff4e2', on=('LWingout', 'LWingin'))
        # faces: the duck, the pot
        K_ = K; rel = (t.P - D) @ K_; e = t.at('deye'); px = np.abs(rel[:, 0]) - .029; t.fill(e * t.edge(np.hypot(px + .004, rel[:, 1] - .021) - .0115), INK); t.fill(e * t.edge(np.hypot(px - .000, rel[:, 1] - .026) - .0035), '#ffffff'); t.fill(t.at('duck') * t.edge(np.hypot(np.abs(rel[:, 0]) - .049, rel[:, 1] + .010) - .012) * (rel[:, 2] > 0), '#ff8a5a'); b = t.at('bill'); t.fill(b * t.edge(np.hypot(np.abs(rel[:, 0]) - .010, rel[:, 1] + .004) - .0035) * (rel[:, 2] > .06), INK)
        x, y, z = t.P.T; e = t.at('eye'); X = np.abs(x) - .105; r = np.hypot(X + .008, y - .330); bk = z < -.215; t.fill(e * bk * t.edge(r - .031), '#ffd12e'); t.fill(e * bk * t.line(r - .031, .003), INK); t.fill(e * bk * t.edge(r - .017), INK); t.fill(e * bk * t.edge(np.hypot(X - .004, y - .345) - .007), '#ffffff')
        fi = t.at('fire'); t.hot(fi); t.hot(t.at('teeth') * .5); t.hot(t.at('lip') * (z < -.30) * .55); r = np.hypot(x, y - .135); t.fill(fi * t.edge(r - .06 - .02 * (n - .5)), '#ffe27a')

        def star_(cv): cv.shape(star((0, 0), 18, 44, 5, seed=2, jitter=0), '#ff4a3c', 3, smooth=False)

        def key(cv): cv.shape(ellipse((0, 22), 20), '#2b2140', 2); cv.shape(ellipse((0, 22), 9), '#ffe6b0', 2); cv.shape([(-4, 4), (4, 4), (4, -38), (16, -38), (16, -30), (4, -30), (4, -22), (13, -22), (13, -14), (4, -14)], '#2b2140', 2, smooth=False)
        T = P('Nose', *(np.sin(6 / 8 * TAU) * A['Nose'][2], A['Nose'][4] - A['Nose'][3], np.cos(6 / 8 * TAU) * A['Nose'][2])) - V3(0, .045, 0); t.decal(T - V3(0, .052, 0), (0, 0, -1), .046, key, on='tag', depth=.03); t.fill(t.at('tag') * t.edge(np.hypot(x - T[0], y - T[1] + .013) - .005), INK)
        M = P('Nose', *(np.sin(2 / 8 * TAU) * A['Nose'][2], A['Nose'][4] - A['Nose'][3], np.cos(2 / 8 * TAU) * A['Nose'][2])) - V3(0, .050, 0); t.decal(M - V3(0, .070, 0), (0, 0, -1), .050, star_, on='mitten', depth=.03); t.fill(t.at('mitten') * t.edge(np.abs(y - M[1] + .012) - .012), '#fff4e2')
    return f
