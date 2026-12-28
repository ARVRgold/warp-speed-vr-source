"""BOY BANNED: four enamel robots who were taken off the air. One body, four paints: the cute one, the dark one, the sporty one, the old one.
The eyes are a drum like the reel of a slot machine: normal, angry, out of order. Dance clips: 3.75 s = 8 beats at 128 bpm, the same start pose in all, so the four are always in step.
Proud of: the quiff. Hit: the reel spins. Knocked out he sits down like a dropped puppet, until the others sing him up again."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

f = Foe('boybanned', 'BOY BANNED', 'Off the air. Not off the beat.', floor=3, size=1.8, radius=.42, height=1.9, tex=1024, pen=.0072, accent='#ff3f8e', stats=stats('boybanned'), stride=1.22, stance='head y.045 s1.16', aim='head', aimLimit=(45, 22), outline=1.1, pitch=6)
BT = 60 / 128.
f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', (0, .88, 0)); f.bone('body', 'hips', (0, .98, 0)); f.bone('head', 'body', (0, 1.385, .0)); f.bone('drum', 'head', (0, 1.605, .035)); f.bone('jaw', 'head', (0, 1.43, -.02)); f.bone('quiff', 'head', (0, 1.79, -.02)); f.bone('heart', 'body', (0, 1.18, .15))
SL, EL, HL = V3(-.285, 1.285, 0), V3(-.40, 1.045, -.02), V3(-.42, .82, .06); KL, AL = V3(-.135, .49, .02), V3(-.14, .115, 0)
for s, S_ in ((-1, 'L'), (1, 'R')):
    m = V3(-s, 1, 1); f.bone('arm' + S_, 'body', SL * m); f.bone('fore' + S_, 'arm' + S_, EL * m); f.bone('hand' + S_, 'fore' + S_, HL * m); f.bone('idx' + S_, 'hand' + S_, (HL + (.0, -.115, .035)) * m); f.bone('leg' + S_, 'hips', (s * .115, .86, 0)); f.bone('shin' + S_, 'leg' + S_, KL * m); f.bone('foot' + S_, 'shin' + S_, AL * m); f.bone('coat' + S_, 'body', (s * .20, .98, 0))

# ---- head: a jukebox with a jaw
DC = V3(0, 1.605, .035); DR = .166
GX = np.linspace(-1, 1, 9); GRIN = lambda w, a, b: [(x * w, a + 1.7 * (x * w) ** 2) for x in GX] + [(x * w, b + 1.7 * (x * w) ** 2) for x in GX[::-1]]                                # noqa: E731  # a band that smiles
H = Sculpt(res=.0098, zone='enamel', bone='head')
H.add(box((0, 1.605, -.006), (.222, .188, .188), .130)).add(ell((0, 1.475, .030), (.190, .110, .165)), .05).cut(box((0, 1.606, .19), (.168, .078, .13), .045), .008, 'frame').cut(extrude((0, 0, .15), GRIN(.150, 1.386, 1.492), .12, .010), .008, 'maw').add(ell((0, 1.352, .040), (.150, .056, .140)), .0, 'enamel', 'jaw').add(ell((0, 1.345, .150), (.080, .046, .050)), .03, 'enamel', 'jaw')
f.sculpt('head', H, tris=1300, weights=Soft(.010), dens=1.25, wobble=0)
f.add('drum', turned([(0, -.158), (.150, -.158), (.158, -.10), (.166, 0), (.158, .10), (.150, .158), (0, .158)], 30, edge=70).at(DC, (0, 0, 90)), 'reel', 'drum', line=.6, contact=0, dens=1.7)
f.add('teethU', plate(GRIN(.142, 1.437, 1.488), .030, .008, dome=.010, rings=1).at((0, 0, .168)), 'teeth', 'head', line=.7, contact=.3, dens=1.4); f.add('teethD', plate(GRIN(.136, 1.388, 1.434), .030, .008, dome=.010, rings=1).at((0, 0, .166)), 'teeth', 'jaw', line=.7, contact=.3, dens=1.4)
Q = Sculpt(res=.0105, zone='hair', bone='head'); Q.add(ell((0, 1.735, -.035), (.222, .080, .178))).pair(ell((-.212, 1.660, -.070), (.028, .120, .085)), .03).add(ell((0, 1.68, -.175), (.17, .13, .04)), .04)
Q.add(tube([(-.180, 1.775, .085), (-.090, 1.850, .165), (.050, 1.915, .180), (.175, 1.930, .110), (.225, 1.900, .030)], [.045, .078, .090, .066, .022], 18), .03).add(tube([(-.17, 1.800, -.03), (-.02, 1.880, .040), (.14, 1.890, .010), (.20, 1.83, -.06)], [.05, .080, .072, .04], 14), .02)
f.sculpt('hair', Q, tris=950, weights=lambda V: (lambda k: dict(head=1 - k, quiff=k))(ss(1.775, 1.86, V[:, 1])), wobble=lambda V: .25 * ss(1.80, 1.9, V[:, 1]), dens=1.05)
f.add('cupL', turned([(0, -.02), (.070, -.02), (.076, 0), (.070, .022), (.045, .034), (0, .036)], 14).at((-.215, 1.585, -.005), R=look((-1, 0, 0))), 'trim', 'head', line=.8); f.mirror('cupL')
f.add('boom', merge(wire([(-.235, 1.565, .03), (-.245, 1.47, .12), (-.190, 1.405, .205), (-.120, 1.395, .235)], .010, 5, 8), globe((-.105, 1.396, .238), (.030, .026, .026), 9, 6)), 'metal', 'head', line=.7, contact=.3)
f.add('neck', turned([(.062, 1.32), (.070, 1.335), (.058, 1.350), (.070, 1.365), (.058, 1.380), (.066, 1.40)], 12, edge=80), 'metal', 'body', line=.7)

# ---- jacket with shoulders like a car, heart in the grille
S = Sculpt(res=.0125, zone='jacket', bone='body'); S.add(extrude((0, 0, 0), [(-.300, 1.290), (-.240, 1.372), (-.09, 1.395), (.09, 1.395), (.240, 1.372), (.300, 1.290), (.170, .930), (-.170, .930)], .140, .085)).add(ell((0, 1.20, .055), (.20, .15, .115)), .05)
f.sculpt('jacket', S, tris=760, weights=lambda V: (lambda k: dict(hips=1 - k, body=k))(ss(.92, 1.02, V[:, 1])), maxedge=.16)
f.add('padL', rounded((.185, .075, .230), .028, (0, 0, 20), (-.300, 1.350, 0)), 'trim', lambda V: dict(body=np.full(len(V), .55), armL=np.full(len(V), .45)), line=.9, contact=.5); f.mirror('padL')
f.add('lapelL', plate([(-.030, .0), (-.055, -.02), (-.160, .185), (-.175, .275), (-.085, .300), (-.075, .225)], .024, .007).at((0, 1.080, .172), (-2, -10, 0)), 'trim', 'body', line=.9, contact=.4); f.mirror('lapelL')
def coll(u, v): a = np.radians(-118 + 236 * u) + np.pi; w = np.abs(u * 2 - 1); r = .115 + .085 * v; return np.stack([np.sin(a) * r * 1.35, 1.355 + v * (.095 + .035 * w ** 3), np.cos(a) * r - .01], -1)                     # noqa: E302,E704
f.add('collar', sheet(coll, 12, 2, .020), 'jacket', 'body', line=.9, contact=.4)
HE = [(0, -.082), (-.074, -.006), (-.082, .036), (-.052, .066), (-.018, .056), (0, .030), (.018, .056), (.052, .066), (.082, .036), (.074, -.006)]
f.add('heartbox', plate([(x * 1.32, y * 1.32) for x, y in HE], .030, .010).at((0, 1.180, .168)), 'metal', 'body', line=.8, contact=.5); f.add('heart', plate(HE, .034, .012, dome=.014, rings=1).at((0, 1.180, .185)), 'love', 'heart', line=.7, contact=0, dens=1.4)
sk = lambda a: (np.abs(np.cos(a)) ** 3.4 + np.abs(np.sin(a)) ** 3.4) ** (-1 / 3.4)                                                  # noqa: E731
f.add('hem', turned([(.160, 1.02), (.186, 1.02), (.196, .985), (.236, .860), (.222, .846), (.200, .865)], 22, shape=lambda a, y: sk(a), edge=60).at(scale=(1, 1, .74)), 'jacket', lambda V: (lambda k, l: {'body': 1 - k, 'coatL': k * l, 'coatR': k * (1 - l)})(ss(.99, .88, V[:, 1]), ss(.06, -.06, V[:, 0])), wobble=.2, line=.9, contact=.3); f.add('pelvis', rounded((.300, .170, .215), .06, at=(0, .865, 0)), 'pants', 'hips', line=.8, contact=.5)
f.add('buckle', rounded((.105, .066, .030), .012, at=(0, 1.002, .150)), 'metal', 'body', line=.8, contact=.5)

# ---- arms with ball joints, hands that only know how to point
f.add('armL', pipe([SL + (.03, .0, 0), SL + (-.03, -.02, 0), (SL + EL) / 2, EL, (EL + HL) / 2, HL + (0, .045, -.012)], [.082, .086, .074, .070, .074, .088], 9, 8), 'jacket', Chain(['armL', 'foreL'], tuple(HL), .35), contact=.4); f.mirror('armL')
f.add('cuffL', turned([(.050, -.026), (.090, -.026), (.097, 0), (.090, .026), (.050, .026)], 12, edge=75).at(HL + (0, .035, -.010), R=look(EL - HL)), 'trim', 'foreL', line=.8); f.mirror('cuffL')
S = Sculpt(res=.0090, zone='enamel', bone='handL'); S.add(box(HL + (.004, -.070, .010), (.044, .054, .058), .026)).add(cone(HL + (.035, -.045, .060), HL + (.045, -.100, .070), .023, .020), .012)
for z in (-.034, -.008, .018): S.groove(plane((0, 0, 1), HL[2] + z), .007, .007) if False else None
f.sculpt('fistL', S, tris=260, weights='handL', dens=1.05); f.mirror('fistL')
f.add('idxL', pipe([HL + (0, -.100, .035), HL + (-.002, -.150, .036), HL + (-.002, -.215, .036)], [.024, .023, .018], 7, 5), 'enamel', 'idxL', line=.8, contact=.3, dens=1.1); f.mirror('idxL')

# ---- flares and sneakers
f.add('legL', pipe([(-.105, .90, 0), (-.120, .82, .0), (-.130, .64, .012), KL, (-.139, .34, .012), (-.142, .20, .010), (-.143, .115, .014)], [.090, .112, .098, .084, .098, .140, .176], 12, 12, flat=1.0), 'pants', Chain(['hips', 'legL', 'shinL'], tuple(AL), .6), contact=.4, wobble=lambda V: .3 * ss(.30, .12, V[:, 1])); f.mirror('legL')
S = Sculpt(res=.0105, zone='shoe', bone='footL'); S.add(ell((-.142, .085, .030), (.082, .080, .130))).add(ell((-.146, .080, .150), (.082, .066, .095)), .04).add(box((-.144, .026, .070), (.088, .026, .190), .024), .004, 'sole').keep(plane((0, -1, 0), 0), .003)
f.sculpt('shoeL', S, tris=400, weights='footL', maxedge=.12); f.mirror('shoeL')

LOOK = {'': dict(enamel=('#fff0f4', '#d88ab8'), jacket=('#ff5aa6', '#a81668'), trim=('#ffffff', '#c48ad8'), pants=('#fff6fa', '#c48ad8'), hair=('#ffc93a', '#d8662a'), shoe=('#ff7ab8', '#a81668'), sole='#7dfcff', love='#ff2f7e', led='#ff4f9c'),
        'b': dict(enamel=('#cfc6f2', '#6a52b4'), jacket=('#4a2f96', '#1e0f52'), trim=('#20123f', '#0e0722'), pants=('#33206e', '#150a3a'), hair=('#2c1858', '#12082e'), shoe=('#4a2f96', '#1e0f52'), sole='#35e0ff', love='#35e0ff', led='#4fe8ff'),
        'c': dict(enamel=('#ffd2a0', '#c8643a'), jacket=('#ffcf1f', '#d0701a'), trim=('#1f7cf2', '#123a94'), pants=('#1f7cf2', '#123a94'), hair=('#ff6a2a', '#a8281e'), shoe=('#ffffff', '#8a9ad8'), sole='#ffcf1f', love='#ff7a1f', led='#ffe03a'),
        'd': dict(enamel=('#efe2bc', '#a8784a'), jacket=('#3fa65a', '#14594e'), trim=('#e8b84a', '#9a5a1e'), pants=('#8a5a3a', '#4a2430'), hair=('#d8dcea', '#7a7ea8'), shoe=('#8a5a3a', '#4a2430'), sole='#b8ff2e', love='#b8ff2e', led='#c8ff5a')}


def dress(f, v):
    L = LOOK[v]; old = v == 'd'; f.coat('enamel', L['enamel'][0], shade=L['enamel'][1], hi='#ffffff', shine=.45, scuff=.5 if old else .05, grime=.25 if old else .05, dots=.8); f.coat('jacket', L['jacket'][0], shade=L['jacket'][1], hi='#ffe0f0' if v == '' else None, shine=.35, scuff=.1, grime=.05); f.coat('trim', L['trim'][0], shade=L['trim'][1], shine=.4, scuff=.1, grime=.05); f.coat('pants', L['pants'][0], shade=L['pants'][1], shine=.15, scuff=0, grime=.1); f.coat('hair', L['hair'][0], shade=L['hair'][1], hi='#ffffff' if v != 'b' else '#8a6cf0', shine=.55, scuff=0, grime=0); f.coat('shoe', L['shoe'][0], shade=L['shoe'][1], shine=.35, scuff=.1, grime=.1)
    f.coat('sole', L['sole'], shade=L['sole'], hi='#ffffff', glow=.7, ao=.1, crease=0, scuff=0, grime=0); f.coat('love', L['love'], shade=L['love'], hi='#ffffff', glow=1., ao=0, crease=0, line=.5, solid=0, shine=.4, scuff=0, grime=0); f.coat('metal', '#dfe4f6', shade='#6268a6', hi='#ffffff', shine=.7, scuff=.05, grime=.05); f.coat('teeth', '#ffffff' if not old else '#fff0c0', shade='#b8a8dc', hi='#ffffff', shine=.35, scuff=0, grime=0, ao=.5)
    f.coat('reel', '#1c0c3a', shade='#10061f', hi='#6a4cc0', shine=.30, scuff=0, grime=0, ao=.0, light=.3, crease=0); f.coat('frame', '#2a1650', shade='#120828', shine=.2, scuff=0, grime=0); f.coat('maw', '#3a0c34', shade='#1c0418', light=0, scuff=0, grime=0)


dress(f, '')
for v_ in 'bcd': f.skins[v_] = (lambda v: lambda g: dress(g, v))(v_)


# ---- faces: three per reel, u to its right, w up, in meters on the drum
def seg(u, w, a, b, r): a, b = np.array(a, float), np.array(b, float); q = np.stack([u, w], 1) - a; d = b - a; k = np.clip(q @ d / (d @ d), 0, 1); return np.hypot(*(q - k[:, None] * d).T) - r
def disc(u, w, x, y, r, ry=None): ry = ry or r; return (np.hypot((u - x) / r, (w - y) / ry) - 1) * min(r, ry)                       # noqa: E302
def heart_(u, w, x, y, s): a, b = np.abs(u - x) / s, (w - y) / s; return np.minimum(np.hypot(a - .48, b - .28) - .56, np.maximum(a * .74 + (-b - .02) * .67 - .62, b - .30)) * s                                              # noqa: E302


def face(v, mood, u, w):
    """Distance to the light (minus = lit), and to what is cut out of it (minus = dark)."""
    a = np.abs(u); L, D = np.full(len(u), 9.), np.full(len(u), 9.)
    if mood == 2:                                                                                                                 # out of order: two crosses, a flat line
        for s in (-1, 1):
            for q in (-1, 1): L = np.minimum(L, seg(u, w, (s * .072 - .028, -.028 * q), (s * .072 + .028, .028 * q), .0085))
        return L, D
    if v == '':
        L = np.minimum(heart_(a, w, .078, .006, .058 if mood == 0 else .050), 9)
        if mood == 0: D = disc(a, w, .062, .022, .011)
        else: L = np.maximum(L, w - .030 + (.115 - a) * .42); L = np.minimum(L, seg(a, w, (.030, .012), (.120, .052), .0075))
    if v == 'b':
        L = np.maximum(disc(u, w, -.078, -.002, .060, .052), w - .014); L = np.minimum(L, np.maximum(disc(u, w, .078, -.002, .060, .052), w - .014)); D = disc(a, w, .076, -.012, .019); L = np.minimum(L, seg(a, w, (.084, -.040), (.084, -.066), .005))                                   # half shut, one tear of paint
        if mood == 1: L = np.maximum(L, w - .004 + (.074 - a) * .55); L = np.minimum(L, seg(a, w, (.026, -.004), (.122, .050), .008))
    if v == 'c':
        L = disc(a, w, .078, .0, .054, .062); D = np.minimum(disc(a, w, .068, .0, .026, .034), 9); L = np.minimum(L, disc(a, w, .060, .014, .010))
        if mood == 0: L = np.where(u > 0, seg(u, w, (.034, -.006), (.074, .020), .0085), L); L = np.minimum(L, np.where(u > 0, seg(u, w, (.074, .020), (.114, -.006), .0085), 9)); D = np.where(u > 0, 9, D)                        # he winks
        else: L = np.maximum(L, w - .026 + (.120 - a) * .45); L = np.minimum(L, seg(a, w, (.026, .012), (.124, .058), .0085))
    if v == 'd':
        L = np.maximum(disc(a, w, .078, -.004, .046, .040), w - .010 - (a - .074) * -.25); D = disc(a, w, .070, -.010, .012); L = np.minimum(L, np.abs(disc(a, w, .078, -.002, .062)) - .0050); L = np.minimum(L, np.maximum(np.abs(w - .010) - .005, a - .020))                                  # reading glasses
        if mood == 1: L = np.minimum(L, seg(a, w, (.030, .046), (.118, .066), .0075)); L = np.maximum(L, -np.maximum(disc(a, w, .074, -.004, .042), -(w - .002 - (a - .074) * .35)))
        else: L = np.minimum(L, seg(a, w, (.040, .064), (.110, .058), .0075))
    return L, D


@f.under
def pattern(t):
    x, y, z = t.P.T; v = f.variant; L = LOOK[v]; j = t.at('jacket'); arm = t.at('armL'); body = t.at('jacket') * (1 - arm)
    ch = j * (z > .05) * t.edge(np.abs(x) - (y - 1.055) * .52) * (y < 1.40) * (1 - t.at('armL')) * (1 - t.at('collar', 'hem')); t.fill(ch, {'': '#ffffff', 'b': '#1c0f3c', 'c': '#ffffff', 'd': '#fff2d0'}[v]); s, d, a = t.along([SL, EL, HL])
    if v == '': t.dots(j * (1 - ch), .20, '#ff9ac8', pitch=9); t.fill(j * arm * t.edge(np.abs(np.mod(s / .12, 1) - .5) * .12 - .022), '#ffffff'); t.fill(ch * t.bands(y, .046, .4), '#ffb4d6')
    if v == 'b': t.fill(j * arm * t.edge(np.abs(np.mod(s / .060, 1) - .5) * .060 - .0045), '#35e0ff'); t.fill(ch * t.bands(x + .5 * y, .040, .22), '#6a3fe0')
    if v == 'c': t.fill(j * arm * t.edge(np.abs(np.sin(a)) * .08 - .020), '#1f7cf2'); t.fill(body * (1 - ch) * t.edge(np.abs(y - 1.075 - np.abs(x) * .25) - .024) * (y > .95), '#1f7cf2'); t.fill(ch * t.edge(np.abs(y - 1.12) - .016), '#ff6a2a')
    if v == 'd': t.fill(j * ss(.60, .62, t.noise(9, 2, 4)), '#4fb868'); t.fill(ch * t.edge(np.abs(np.mod(x / .034, 1) - .5) * .034 - .0035), '#d8a84a')
    p = t.at('pants') * t.at('legL'); sd = np.arctan2(-(x + .135), z - .01); r = np.hypot(x + .138, z - .01)
    if v == '': t.fill(p * t.edge(np.abs(sd - np.pi / 2) * r - .020), '#ff5aa6')
    if v == 'b': t.fill(p * t.edge(np.abs(np.mod((y + .05 * np.sin(sd * 3)) / .10, 1) - .5) * .10 - .005) * (y < .45), '#35e0ff')
    if v == 'c': t.fill(p * t.edge(np.abs(sd - np.pi / 2) * r - .030 - .016 * np.sign(np.sin(y * 48))), '#ffcf1f')
    if v == 'd': t.fill(p * t.edge(np.abs(np.mod(y / .070, 1) - .5) * .070 - .004), '#b8845a'); t.fill(p * t.edge(np.abs(np.mod(sd * r / .070, 1) - .5) * .070 - .004), '#b8845a')
    h = t.at('hair')
    if v == 'b': t.fill(h * t.edge(np.abs(x - .055 - .35 * (y - 1.8)) - .030) * (y > 1.70), '#35e0ff')
    if v == 'c': t.fill(h * t.edge(np.abs(y - 1.772 - .02 * np.cos(x * 9)) - .030), '#ffffff'); t.fill(h * t.edge(np.abs(y - 1.772 - .02 * np.cos(x * 9)) - .010), '#1f7cf2')
    if v == 'd': t.fill(h * t.bands(x * .8 + y * .5 - z * .35, .068, .2), '#a8acc8')
    if v == '': t.fill(h * ss(1.86, 1.90, y + .02 * np.sin(x * 40)), '#ff9ac8')


@f.over
def ink(t):
    x, y, z = t.P.T; v = f.variant; L = LOOK[v]; m = t.at('reel'); q = t.P - DC; ph = np.arctan2(q[:, 1], q[:, 2]); u = x
    for mood, c in enumerate((0., TAU / 3, -TAU / 3)):
        w = (np.mod(ph - c + np.pi, TAU) - np.pi) * DR; on = m * (np.abs(w) < .150); a, b = face(v, mood, u, w); led = {0: L['led'], 1: '#ff4a3a' if v != 'c' else '#ff7a1f', 2: '#e8e0ff'}[mood]; t.fill(on * t.edge(np.abs(np.mod(w / .016, 1) - .5) * .016 - .0012) * .8, '#2c1658'); t.fill(on * t.edge(a), led); t.fill(on * t.edge(b), '#1c0c3a')
        if v == 'd' and mood < 2: t.fill(on * t.edge(np.minimum(seg(np.abs(u), w, (.045, -.062), (.095, -.060), .003), 9)), L['led'])
        if v == '' and mood < 2: t.fill(on * t.edge(seg(np.abs(u), w, (.112, -.048), (.130, -.048), .010)), '#ff9ac8')
    k = t.at('teeth'); t.fill(k * t.edge(np.abs(np.mod(x / .040 + .5, 1) - .5) * .040 - .0024), INK)
    if v == 'd': t.fill(k * t.edge(np.maximum(np.abs(x + .040) - .0185, y - 9)) * t.at('teethU'), '#ffc41f')
    if v == 'b': t.fill(k * t.edge(np.maximum(np.abs(x - .080) - .0185, y - 9)) * t.at('teethU'), '#35e0ff')
    e = t.at('enamel') * t.at('head')
    if v == '': [t.dots(e * t.edge(np.hypot(x - s * .178, y - 1.505) - .034) * (z > .02), .7, '#ff6aa8', pitch=6) for s in (-1, 1)]
    if v == 'b': t.stroke([(.150, 1.505, .16), (.165, 1.47, .15), (.150, 1.445, .16), (.168, 1.415, .14)], .006, '#35e0ff', on='enamel')
    if v == 'c': t.stroke([(-.185, 1.500, .125), (-.150, 1.492, .16)], .010, '#1f7cf2', on='enamel', taper=(0, 0)); t.stroke([(.185, 1.500, .125), (.150, 1.492, .16)], .010, '#1f7cf2', on='enamel', taper=(0, 0))
    if v == 'd':                                                                                                                  # mustache, creases, chips down to the tin
        [t.stroke([(s * .010, 1.500, .18), (s * .070, 1.508, .18), (s * .125, 1.492, .17), (s * .160, 1.510, .14)], .017, '#b8bcd4', on='enamel', taper=(.6, 0)) for s in (-1, 1)]; [t.stroke([(s * .185, 1.545, .14), (s * .20, 1.52, .11), (s * .196, 1.49, .11)], .0045, '#a8784a', on='enamel') for s in (-1, 1)]
    fz = t.at('fistL'); [t.stroke([(HL[0] - .046, HL[1] - .060, HL[2] + d), (HL[0] - .044, HL[1] - .105, HL[2] + d), (HL[0] - .010, HL[1] - .126, HL[2] + d)], .0036, INK, on='fistL', depth=.03) for d in (-.020, .004, .028)]; del fz
    hr = t.at('hair'); c_ = {'': '#c8662a', 'b': '#8a6cf0', 'c': '#a8281e', 'd': '#6a6e98'}[v]
    for o in np.linspace(-.8, .8, 6): t.stroke([(-.185, 1.79 + .02 * o, .115 + .03 * o), (-.085, 1.855 + .055 * o, .24 - .03 * abs(o)), (.055, 1.920 + .065 * o, .265 - .03 * abs(o)), (.175, 1.932 + .045 * o, .170), (.225, 1.90, .05)], .0042, c_, on='hair', taper=(.2, .2), depth=.08)
    del hr; s_ = t.at('shoe'); t.stroke([(-.142, .165, .075), (-.144, .140, .140), (-.146, .120, .175)], .010, '#ffffff', on='shoe', taper=(0, 0)); [t.stroke([(-.142 - .030, yy, zz), (-.142 + .030, yy, zz)], .0040, INK, on='shoe', taper=(0, 0)) for yy, zz in ((.158, .10), (.142, .135), (.125, .168))]; del s_
    t.fill(t.at('jacket') * (1 - t.at('armL', 'collar', 'hem')) * (z > .05) * t.line(np.abs(x) - (y - 1.055) * .52, .004) * (y < 1.38) * (y > 1.055), INK); t.fill(t.at('jacket') * (z > .10) * t.edge(np.abs(x) - .004) * (y < 1.058), INK)


# ---- moves: a pose is a list of numbers, a dance is a table of poses on the beat; all places are in the space of the root, so he can spin and fall as a whole
P0 = dict(ry=[0.], hip=[0, 0, 0], hr=[0, 0, 0], br=[0, 0, 0], hd=[0, 0, 0], LH=[-.44, .90, .16], RH=[.44, .90, .16], lw=[0, 0, 0], rw=[0, 0, 0], LF=[-.15, .115, 0], RF=[.15, .115, 0], lf=[0, -10, 0], rf=[0, 10, 0], jaw=[0.], reel=[0.], il=[1.], ir=[1.], le=[-1, -.2, -.6], re=[1, -.2, -.6], qf=[0.])
KEYS = list(P0); LEN = [len(P0[k]) for k in KEYS]; CUT = np.cumsum([0] + LEN)


def mk(base=None, **k): d = dict(P0 if base is None else base); d.update({a: (b if np.ndim(b) else [b]) for a, b in k.items()}); return d                   # noqa: E302
def vec(d): return np.concatenate([np.asarray(d[k], float) for k in KEYS])                                                          # noqa: E302
def flip(d):                                                                                                                      # left becomes right
    q = dict(d); sw = dict(LH='RH', RH='LH', LF='RF', RF='LF', le='re', re='le')
    for a, b in sw.items(): q[a] = [-d[b][0], d[b][1], d[b][2]]
    for a, b in (('lw', 'rw'), ('rw', 'lw'), ('lf', 'rf'), ('rf', 'lf')): q[a] = [d[b][0], -d[b][1], -d[b][2]]
    q['il'], q['ir'] = d['ir'], d['il']; q['hip'] = [-d['hip'][0], d['hip'][1], d['hip'][2]]
    for a in ('hr', 'br', 'hd'): q[a] = [d[a][0], -d[a][1], -d[a][2]]
    return q


def put_on(p, v):
    g = {k: v[CUT[i]:CUT[i + 1]] for i, k in enumerate(KEYS)}; p.rot('root', 0, g['ry'][0]); p.move('hips', *g['hip']); p.rot('hips', *g['hr']); p.rot('body', *g['br']); p.rot('head', *g['hd']); p.rot('jaw', g['jaw'][0]); p.rot('drum', g['reel'][0]); p.rot('quiff', g['qf'][0]); A, T = p.world(); R, O = A[0], T[0]; Ro = R / np.cbrt(np.linalg.det(R)); to = lambda q: O + R @ np.asarray(q, float)               # noqa: E731
    for n, s in (('L', -1), ('R', 1)):
        l = n.lower(); p.ik('leg' + n, 'shin' + n, 'foot' + n, to(g[n + 'F']), Ro @ V3(s * .25, .1, 1), flat=False); p.face('foot' + n, Ro @ rot(g[l + 'f'])); p.ik('arm' + n, 'fore' + n, 'hand' + n, to(g[n + 'H']), Ro @ V3(*g[l + 'e']), flat=False); p.turn('hand' + n, rot(g[l + 'w'])); p.turn('idx' + n, rot((0, 0, -s * 105 * g['i' + l][0])))
    return p


def track(steps, unit=1.):
    """steps: (time, pose dict, ease)"""
    K = [(a * unit, vec(d)) + ((e,) if e else ()) for a, d, e in steps]; return lambda t: key(t, *K)


SW = [('quiff', 3.6, .2, .8), (['coatL', 'coatR'], 2.6, .25, .9)]
D0 = mk(hip=[0, -.05, 0], LF=[-.19, .115, 0], RF=[.19, .115, 0], LH=[-.36, 1.02, .30], RH=[.36, 1.02, .30], hd=[4, 0, 0])                                                   # every dance starts and ends here
up = lambda d, y=.045: mk(d, hip=[d['hip'][0], d['hip'][1] + y, d['hip'][2]])                                                      # noqa: E731  # between two beats the body is up


def beat(p, u, n): b = np.exp(-5.5 * ((u * n) % 1.)); p.size('heart', 1 + .32 * b, 1 + .32 * b, 1 + .5 * b); return b                  # the heart beats on the beat   # noqa: E302,E704


# 1: side step, clap, side step, clap, whole turn, hand to the sky, hand to the hip
A1 = mk(D0, hip=[.20, -.10, 0], hr=[0, 14, 7], br=[0, 14, -10], hd=[0, 16, 8], LF=[-.16, .115, 0], RF=[.50, .115, .02], rf=[0, 24, 0], lf=[18, -6, 0], LH=[.10, 1.26, .42], RH=[.84, 1.42, .16], jaw=12)
A2 = mk(D0, hip=[.30, -.03, 0], LF=[.16, .115, .04], RF=[.46, .115, 0], lf=[26, 0, 0], br=[-6, -8, 4], LH=[.20, 1.52, .36], RH=[.36, 1.52, .36], hd=[-8, -10, -6], jaw=20)
M0 = mk(D0, hip=[0, .09, 0], LF=[-.16, .20, 0], RF=[.16, .20, 0], lf=[24, 0, 0], rf=[24, 0, 0], LH=[-.12, 1.16, .26], RH=[.12, 1.16, .26], hd=[-4, 0, 0])
A3 = mk(D0, hip=[-.10, -.06, 0], hr=[0, -6, -13], br=[0, 10, 12], hd=[-14, 24, -8], LF=[-.24, .115, 0], RF=[.24, .115, .10], rf=[14, 26, 0], RH=[.52, 1.98, .22], LH=[-.27, .97, .08], ir=0, jaw=22, le=[-1, 0, -.4])
A4 = mk(A3, hip=[.10, -.09, 0], hr=[0, 8, 13], br=[8, -20, -12], hd=[12, -24, 8], RH=[-.20, .92, .36], rf=[0, 14, 0], lf=[14, -20, 0], jaw=8)
sp = lambda d, a: mk(d, ry=a)                                                                                                      # noqa: E731
DANCE1 = [(0, D0, None), (.5, up(D0), 'out'), (1, A1, 'back'), (1.5, up(A1), 'ease'), (2, A2, 'back'), (2.5, up(D0, .06), 'ease'), (3, flip(A1), 'back'), (3.5, up(flip(A1)), 'ease'), (4, flip(A2), 'back'), (4.4, sp(mk(D0, hip=[0, -.14, 0], br=[0, 30, 0]), 26), 'ease'), (4.9, sp(M0, -150), 'in'), (5.4, sp(M0, -330), 'lin'), (5.7, sp(D0, -360), 'out'), (6, sp(A3, -360), 'back'), (6.5, sp(up(A3), -360), 'ease'), (7, sp(A4, -360), 'back'), (7.5, sp(up(A4), -360), 'ease'), (8, sp(D0, -360), 'back')]
# 2: the machine: right angles, everything snaps
B1 = mk(D0, hr=[0, 0, 0], br=[0, 24, 0], hd=[0, -38, 0], RH=[.60, 1.56, .12], LH=[-.62, .98, .12], re=[1, 0, -.1], le=[-1, .4, -.1], rw=[0, 0, 0], jaw=0)
B2 = mk(D0, hip=[0, -.20, 0], LF=[-.26, .115, 0], RF=[.26, .115, 0], br=[14, 0, 0], hd=[-8, 0, 0], LH=[-.26, 1.02, .50], RH=[.26, 1.02, .50], le=[-1, .1, -.3], re=[1, .1, -.3], jaw=0)
B3 = mk(D0, hip=[0, .03, 0], LH=[-.84, 1.30, .04], RH=[.84, 1.30, .04], lf=[16, -10, 0], rf=[16, 10, 0], hd=[-10, 0, 0], jaw=16)
B4 = mk(D0, hip=[0, -.05, .06], hr=[-8, 0, 0], br=[-22, 0, 0], hd=[-14, 0, 0], LH=[-.26, 1.56, -.10], RH=[.26, 1.56, -.10], le=[-1, .3, .2], re=[1, .3, .2], jaw=18)
B5 = mk(B4, hip=[0, -.12, -.08], hr=[8, 0, 0], br=[26, 0, 0], hd=[14, 0, 0], jaw=2)
B6 = mk(D0, hip=[-.06, -.04, -.08], hr=[-12, 0, 0], br=[4, 18, 0], RF=[.16, .66, .62], rf=[-52, 0, 0], LH=[-.20, 1.20, .48], RH=[.62, 1.02, -.26], hd=[6, 0, 0], jaw=14)
DANCE2 = [(0, D0, None), (.75, D0, None), (1, B1, 'snap'), (1.75, B1, None), (2, flip(B1), 'snap'), (2.75, flip(B1), None), (3, B2, 'snap'), (3.6, B2, None), (4, B3, 'back'), (4.6, B3, None), (5, B4, 'ease'), (5.5, B5, 'ease'), (6, B4, 'ease'), (6.5, mk(D0, hip=[0, -.12, 0]), 'ease'), (7, B6, 'back'), (7.4, B6, None), (8, D0, 'ease')]
# 3: the ballad: hand on heart, heart over the head, hips, down on a knee, and up like a star
C0 = mk(D0, hip=[0, .14, 0], LF=[-.26, .28, 0], RF=[.26, .28, 0], lf=[26, 0, 0], rf=[26, 0, 0], LH=[-.50, 1.30, .20], RH=[.50, 1.30, .20])
C1 = mk(D0, hip=[0, -.12, 0], LF=[-.30, .115, 0], RF=[.30, .115, 0], lf=[0, -24, 0], rf=[0, 24, 0], br=[8, 0, 0], hd=[14, 0, 8], LH=[-.06, 1.20, .30], RH=[.08, 1.16, .33], le=[-1, .3, 0], re=[1, .3, 0], jaw=2)
C2 = mk(C1, hip=[0, .01, 0], br=[-8, 0, 0], hd=[-16, 0, 0], LH=[-.13, 1.96, .14], RH=[.13, 1.96, .14], lw=[0, 0, 40], rw=[0, 0, -40], le=[-1, .2, 0], re=[1, .2, 0], jaw=22)
C3 = mk(D0, hip=[.13, -.09, 0], hr=[0, 10, 15], br=[0, -8, -17], hd=[0, 14, 10], LH=[-.27, 1.58, -.08], RH=[.32, 1.02, .10], le=[-1, .3, .1], lf=[18, -10, 0], jaw=10)
C4 = mk(D0, hip=[0, -.40, -.04], hr=[4, -10, 0], br=[2, -10, 0], hd=[-10, 14, 6], LF=[-.17, .115, .30], RF=[.19, .16, -.42], rf=[62, 6, 0], RH=[.34, 1.12, .62], LH=[-.10, .82, .28], ir=.0, rw=[0, 0, 0], jaw=24)
C5 = mk(C4, hip=[0, -.43, -.06], br=[16, 0, 0], hd=[22, 0, 0], RH=[.02, .82, .34], ir=1, jaw=2)
C6 = mk(D0, hip=[0, .20, 0], LF=[-.42, .30, 0], RF=[.42, .30, 0], lf=[20, -20, -22], rf=[20, 20, 22], LH=[-.62, 1.84, .06], RH=[.62, 1.84, .06], hd=[-16, 0, 0], il=0, ir=0, jaw=26)
DANCE3 = [(0, D0, None), (.5, C0, 'out'), (1, C1, 'in'), (1.6, C1, None), (2, C2, 'back'), (2.6, up(C2, -.05), 'ease'), (3, C3, 'back'), (3.5, up(D0), 'ease'), (4, flip(C3), 'back'), (4.5, up(D0), 'ease'), (5, C4, 'out'), (5.6, C4, None), (6, C5, 'back'), (6.5, C5, None), (7, C6, 'out'), (7.5, mk(C1, hip=[0, -.13, 0]), 'in'), (8, D0, 'ease')]
for i_, D_ in enumerate((DANCE1, DANCE2, DANCE3)):
    def fn(p, t, u, g=track(D_, BT)): b = beat(p, u, 8); put_on(p, g(t)); p.squash('body', 1 - .03 * b)                                  # noqa: E302,E704
    f.clip('dance%d' % (i_ + 1), 8 * BT, loop=True, fn=fn, events=[(k * BT + .01, 'step') for k in range(8)], follow=SW)


def idle(p, t, u):                                                                                                             # cannot stand still: two beats left, two beats right, a hand through the quiff
    x = u * 4; b = beat(p, u, 4); s = np.sin(TAU * x / 4); k = bump(u, .52, .95); d = mk(D0, hip=[.045 * s, -.05 - .025 * b, 0], hr=[0, 0, 4 * s], br=[0, 6 * s, -5 * s], hd=[4 - 5 * k, 9 * s, 5 * s + 8 * k], LH=[-.38, .98 + .02 * b, .24], RH=lerp([.38, .98 + .02 * b, .24], [.20, 1.80, .16], k), re=lerp([1, -.2, -.6], [1, .3, 0], k), LF=[-.17, .115, 0], RF=[.17, .115, 0], lf=[10 * max(-s, 0) * (1 - b), -12, 0], rf=[10 * max(s, 0) * (1 - b), 12, 0], jaw=-1 + 5 * b); put_on(p, vec(d)); p.rot('quiff', 14 * k)


f.clip('idle', 4 * BT, loop=True, fn=idle, follow=SW)


def move(p, t, u):                                                                                                             # struts: one beat, two steps
    q = {}
    for s, n, ph in ((-1, 'L', 0.), (1, 'R', .5)): z, y, on = stride(u, 1.22, .15, .52, ph); q[n] = ([s * .10, .115 + y, z], [0 if on else 26 * np.sin(np.pi * min(y / .15, 1)), s * 6, 0])
    c = np.cos(TAU * (u - .26)); w = wave(u); put_on(p, vec(mk(hip=[-.035 * c, -.075 + .035 * abs(np.sin(TAU * (u - .26))), 0], hr=[7, -12 * w, 6 * c], br=[4, 20 * w, -9 * c], hd=[-8, -9 * w, 4 * c], LF=q['L'][0], RF=q['R'][0], lf=q['L'][1], rf=q['R'][1], LH=[-.40, 1.02 + .06 * w, .08 + .32 * w], RH=[.40, 1.02 - .06 * w, .08 - .32 * w], jaw=6))); beat(p, u, 1)


f.clip('move', BT, loop=True, fn=move, events=[(.0, 'step'), (BT / 2, 'step')], follow=SW)
JP = mk(D0, hip=[0, .02, 0], LF=[-.30, .32, -.06], RF=[.20, .40, .10], lf=[40, 0, 0], rf=[10, 0, 0], LH=[-.70, 1.60, .10], RH=[.70, 1.60, .10], jaw=20, hd=[14, 0, 0]); LD = mk(C4, RH=[.30, .26, .42], LH=[-.62, 1.30, -.30], hd=[26, 0, 0], br=[24, 0, 0], jaw=4)
g_sp = track([(0, JP, None), (.28, JP, None), (.36, LD, 'out'), (.56, LD, None), (.82, mk(A3, LF=[-.19, .115, 0], RF=[.19, .115, 0]), 'back'), (.95, up(A3, 0), None), (1.15, D0, 'ease')])


def spawn(p, t, u): y = key(t, (0, 2.0), (.30, 0, 'in')); put_on(p, g_sp(t)); p.move('root', y=y); p.squash('body', key(t, (.28, 1), (.36, .86, 'out'), (.55, 1.04), (.7, 1)))        # noqa: E302,E704


f.clip('spawn', 1.15, fn=spawn, events=[(.30, 'land'), (.82, 'pose')], follow=SW)


def hurt(p, t, u): k = hit(u); put_on(p, vec(mk(D0, hip=[0, -.05, -.07 * k], br=[-16 * k, 12 * k, 5 * k], hd=[4 - 20 * k, -14 * k, 12 * k], LH=lerp(D0['LH'], [-.62, 1.24, .30], k), RH=lerp(D0['RH'], [.58, 1.16, .34], k), jaw=22 * k, reel=-120 * k)))     # noqa: E302,E704


f.clip('hurt', .25, fn=hurt)


def stun(p, t, u):                                                                                                             # the reel runs, the knees too
    a = TAU * u; put_on(p, vec(mk(D0, hip=[.07 * np.sin(a), -.13 + .02 * np.sin(2 * a), .03 * np.cos(a)], hr=[8, 0, 5 * np.sin(a)], br=[14 + 5 * np.sin(2 * a), 10 * np.sin(a), 8 * np.sin(a + .7)], hd=[14, 16 * np.sin(a + 1.2), 18 * np.sin(a + 1.6)], LF=[-.20, .115, .05], RF=[.20, .115, -.03], lf=[0, 22, 0], rf=[0, -22, 0], LH=[-.40 + .04 * np.sin(a), .72, .22], RH=[.40 + .04 * np.sin(a), .72 + .03 * np.sin(2 * a), .22], il=.4, ir=.4, jaw=20 + 6 * np.sin(4 * a)))); p.rot('drum', -360 * 2 * u)


f.clip('stun', 1.5, loop=True, fn=stun, follow=SW)
T1 = mk(A3, RH=[.22, 1.84, .14], re=[1, .2, -.2], ir=1, hip=[-.08, -.05, 0], hd=[-6, 14, -10]); T2 = mk(T1, RH=[.30, 1.72, -.20], hd=[-16, 14, -10]); T3 = mk(D0, hip=[.06, -.06, .04], hr=[0, -10, 9], br=[4, -10, -6], hd=[2, 8, 8], RH=[.30, 1.40, .62], ir=0, LH=[-.27, .97, .08], jaw=20)
g_ta = track([(0, D0, None), (.24, T1, 'back'), (.46, T2, 'ease'), (.62, T2, None), (.80, T3, 'back'), (1.12, T3, None), (1.35, D0, 'ease')])


def taunt(p, t, u): put_on(p, g_ta(t)); p.rot('quiff', -16 * bump(t, .22, .60)); p.size('heart', 1 + .6 * bump(t, .74, 1.1))                                       # combs himself, points at you: this one is for you   # noqa: E302,E704


f.clip('taunt', 1.35, fn=taunt, events=[(.80, 'pose')], follow=SW)

# the spin kick
K1 = mk(D0, ry=56, hip=[0, .0, -.04], hr=[0, 0, -10], br=[4, 14, 8], hd=[0, -58, 4], LF=[-.12, .115, .0], RF=[.40, .86, .20], rf=[-10, 30, 40], LH=[-.78, 1.52, .10], RH=[.76, 1.46, -.10], jaw=16, reel=120); KX = mk(K1, hip=[-.08, .02, 0], hr=[0, 0, 26], br=[0, 0, 6], RF=[.90, .98, .0], rf=[0, 0, 78], LH=[-.62, 1.10, .20], RH=[.40, 1.10, .30], jaw=26)
kk = lambda d, a, **k: mk(d, ry=a, **k)                                                                                            # noqa: E731
g_tk = track([(0, D0, None), (.10, mk(D0, hip=[0, -.13, 0], ry=8, reel=60), 'out'), (.36, K1, 'back'), (.55, K1, None)])
g_dk = track([(0, K1, None), (.05, kk(KX, 40, hd=[0, -40, 0]), 'in'), (.15, kk(KX, -90, hd=[0, 60, 0]), 'lin'), (.30, kk(KX, -235, hd=[0, 10, 0]), 'lin'), (.42, kk(mk(D0, hip=[0, -.16, 0], RF=[.28, .115, .1], reel=120), -345), 'out'), (.52, kk(mk(D0, hip=[0, -.12, 0], reel=120), -360), 'out'), (.80, kk(D0, -360), 'ease')])


def tell_kick(p, t, u): put_on(p, g_tk(t)); p.move('hips', y=.012 * tremble(t, .34, .42, .55, 10))                                    # noqa: E302,E704
def do_kick(p, t, u): put_on(p, g_dk(t)); p.move('root', z=.30 * key(t, (0, 0), (.15, 1), (.40, .9), (.75, 0)), y=.16 * bump(t, .03, .38))       # noqa: E302


f.clip('tell_kick', .55, fn=tell_kick, follow=SW); f.clip('do_kick', .80, fn=do_kick, events=[(.03, 'step'), (.15, 'strike'), (.40, 'land')], follow=SW)
# the finger
Q1 = mk(A3, hip=[-.12, -.03, -.05], hr=[-4, 14, -14], br=[-8, 26, 12], hd=[-6, -34, -4], RH=[.42, 2.02, -.02], LH=[-.27, .97, .08], ir=0, reel=120, jaw=8); Q2 = mk(D0, hip=[.04, -.12, .12], hr=[4, -16, 6], br=[8, -26, -4], hd=[-2, 38, 4], RF=[.24, .115, -.26], LF=[-.20, .115, .24], rf=[24, 14, 0], RH=[.10, 1.36, .74], LH=[-.44, 1.00, -.28], ir=0, reel=120, jaw=26)
g_tp = track([(0, D0, None), (.12, mk(D0, RH=[-.10, .92, .40], hip=[.08, -.12, 0], ir=0, reel=50), 'out'), (.36, Q1, 'back'), (.55, Q1, None)]); g_dp = track([(0, Q1, None), (.09, Q2, 'in'), (.15, mk(Q2, RH=[.14, 1.46, .64]), 'out'), (.34, Q2, 'ease'), (.70, D0, 'ease')])


def tell_point(p, t, u): put_on(p, g_tp(t)); p.move('hips', y=.012 * tremble(t, .34, .42, .55, 10)); p.size('heart', 1 + .7 * ramp(t, .1, .5))                       # noqa: E302,E704
def do_point(p, t, u): put_on(p, g_dp(t)); p.size('heart', 1 + .7 * (1 - ramp(t, .0, .5)))                                           # noqa: E302


f.clip('tell_point', .55, fn=tell_point, follow=SW); f.clip('do_point', .70, fn=do_point, events=[(.10, 'fire')], follow=SW)

# out of order: sits down like a dropped puppet; gets up in jerks, the reel looks for the right face
SIT = mk(hip=[0, -.68, -.06], hr=[-10, 0, 0], br=[46, 0, 8], hd=[38, 0, 14], LF=[-.40, .105, .62], RF=[.36, .105, .66], lf=[-52, -34, 0], rf=[-56, 30, 0], LH=[-.40, .14, .34], RH=[.42, .13, .30], le=[-1, .3, -.4], re=[1, .3, -.4], il=.35, ir=.35, jaw=30, reel=-120); BUC = mk(D0, hip=[0, -.30, -.04], hr=[-6, 0, 0], br=[26, 0, -8], hd=[34, 0, -14], LF=[-.24, .115, .10], RF=[.26, .115, .06], lf=[0, 24, 0], rf=[0, -24, 0], LH=[-.44, .70, .16], RH=[.44, .74, .10], il=.35, ir=.35, jaw=26, reel=-120)
g_co = track([(0, D0, None), (.10, mk(D0, hip=[0, .0, 0], hd=[-22, 0, 0], jaw=24, reel=-60), 'out'), (.30, BUC, 'in'), (.42, BUC, None), (.62, SIT, 'in'), (.72, mk(SIT, br=[36, 0, 8], hd=[26, 0, 14]), 'out'), (.90, SIT, 'in'), (1.0, SIT, None)])
g_re = track([(0, SIT, None), (.18, mk(SIT, br=[20, 0, 0], hd=[-6, 0, 0], reel=0), 'snap'), (.30, mk(SIT, br=[24, 0, 0], hd=[10, 0, 0], reel=120), 'snap'), (.60, mk(BUC, hip=[0, -.26, 0], br=[4, 0, 0], hd=[0, 0, 0], LH=[-.52, .96, .30], RH=[.52, .96, .30], reel=-120), 'back'), (.72, mk(BUC, br=[4, 0, 0], hd=[0, 24, 0], reel=0), 'snap'), (.98, A3, 'back'), (1.12, A3, None), (1.35, D0, 'ease')])


def collapse(p, t, u): put_on(p, g_co(t)); p.size('heart', 1 - .45 * ramp(t, 0, .4))                                                  # noqa: E302,E704
def reboot(p, t, u): put_on(p, g_re(t)); p.size('heart', key(t, (0, .55), (.6, .7), (.98, 1.7, 'back'), (1.2, 1)))                       # noqa: E302


f.clip('collapse', 1.0, fn=collapse, events=[(.30, 'step'), (.62, 'land')], follow=SW); f.clip('reboot', 1.35, fn=reboot, events=[(.18, 'tick'), (.30, 'tick'), (.98, 'pose')], follow=SW)


def die(p, t, u):                                                                                                              # one last pose, then he falls over stiff as the figure he is, and the head bounces
    g = key(t, (0, vec(D0)), (.22, vec(mk(A3, reel=-120, jaw=26)), 'back'), (.50, vec(mk(A3, reel=-120, jaw=26)))); put_on_die(p, g, t)


def put_on_die(p, g, t):
    a = key(t, (0, 0), (.34, -8, 'out'), (.42, -6), (.80, -90, 'in'), (.90, -82, 'out'), (1.0, -90, 'in')); p.rot('root', a); p.move('root', y=.17 * ramp(t, .6, .8), z=.10 * ramp(t, .4, .8)); put_on(p, g); h = key(t, (.78, 0), (.94, .34, 'out'), (1.14, 0, 'in'), (1.2, .04), (1.27, 0)); p.move('head', z=h * 1.1, y=.10 * ramp(t, .8, 1.1)); p.rot('head', -70 * bump(t, .8, 1.14), 0, 34 * ramp(t, .8, 1.14)); p.rot('drum', -360 * ramp(t, .8, 1.25)); p.size('heart', 1 - .6 * ramp(t, .9, 1.2))


f.clip('die', 1.3, fn=die, events=[(.22, 'pose'), (.80, 'land'), (1.14, 'land')], follow=SW)

f.hit('head', 'sphere', .29, (0, .21, .02)); f.hit('body', 'box', (.70, .54, .40), (0, .18, .02)); f.hit('hips', 'box', (.46, .28, .36), (0, -.04, 0)); f.hit('legL', 'capsule', (.13, .44), (-.01, -.20, .01)); f.hit('legR', 'capsule', (.13, .44), (.01, -.20, .01)); f.hit('footL', 'sphere', .20, (0, .03, .04)); f.hit('footR', 'sphere', .20, (0, .03, .04)); f.hit('heart', 'sphere', .12, (0, 0, .03), 'weak')
f.point('hand', 'idxR', tuple((HL + (-.002, -.225, .036)) * V3(-1, 1, 1)), model=True); f.point('mouth', 'head', (0, 1.44, .20), model=True); f.point('heart', 'heart', (0, 1.18, .21), model=True)

if __name__ == '__main__': f.main()
