"""TAPEWORM: a cassette that ate itself and grew legs of its own tape. Two reels for eyes, a jaw where the tape head used to go. Lives in the archive, on the ceiling. Proud of: side B. Hit: both reels turn different ways."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3a import *                                                                                                                # noqa: F401,F403

f = Foe('tapeworm', 'TAPEWORM', 'It has heard everything. It hums it back, wrong.', floor=3, size=1.3, radius=.55, height=1.02, tex=1024, pen=.0058, accent='#b8f52a', stats=dict(hp=390, speed=3.9), stride=1.0, aim='shell', aimLimit=(50, 35), outline=1., pitch=6)
TALL, CB_ = 1.02, V3(0, .58, .06)                                                                                                 # CB_: middle of the cassette
f.bone('root', None, (0, 0, 0)); f.bone('body', 'root', (0, .58, -.06)); f.bone('shell', 'body', (0, .58, .02)); f.bone('jaw', 'shell', (0, .455, .03)); f.bone('abd', 'body', (0, .62, -.16)); f.bone('wrap', 'body', (0, .58, -.02))
f.bone('tong0', 'shell', (0, .445, .10)); f.bone('tong1', 'tong0', (.01, .420, .245)); f.bone('tong2', 'tong1', (.02, .300, .285)); f.bone('tail0', 'abd', (.06, .66, -.52)); f.bone('tail1', 'tail0', (.12, .46, -.66)); f.bone('tail2', 'tail1', (.10, .26, -.66))
HIP = [V3(-.17, .55, .02), V3(-.20, .56, -.05), V3(-.20, .57, -.13), V3(-.16, .58, -.20)]; KNEE = [V3(-.47, .83, .30), V3(-.60, .88, .08), V3(-.60, .88, -.20), V3(-.44, .84, -.44)]; FOOT = [V3(-.52, .055, .56), V3(-.74, .055, .17), V3(-.72, .055, -.27), V3(-.50, .055, -.62)]
for i in range(4):
    for s, S_ in ((1, 'L'), (-1, 'R')): m = V3(s, 1, 1); f.bone('leg%d%s' % (i, S_), 'body', HIP[i] * m); f.bone('shin%d%s' % (i, S_), 'leg%d%s' % (i, S_), KNEE[i] * m, axis=(FOOT[i] - KNEE[i]) * m); f.bone('toe%d%s' % (i, S_), 'shin%d%s' % (i, S_), FOOT[i] * m)

# ---- the cassette
W, H = .330, .205                                                                                                                 # half sizes
S = Sculpt(res=.0090, zone='shell', bone='shell'); O = [(-W, -.115), (-W, H - .03), (-W + .03, H), (W - .03, H), (W, H - .03), (W, -.115)]
S.add(extrude(tuple(CB_), O, .082, .020)).cut(extrude(tuple(CB_ + V3(0, .022, .098)), [(-.255, -.105), (-.255, .072), (-.235, .092), (.235, .092), (.255, .072), (.255, -.105)], .030, .012), .004, 'window')
for s in (-1, 1): S.add(torus(CB_ + V3(s * .132, .012, .070), .098, .020, (90, 0, 0)), .006, 'hub')
f.sculpt('shell', S, tris=1500, weights='shell')
S = Sculpt(res=.0085, zone='jawshell', bone='jaw'); JO = [(-.300, .0), (.300, .0), (.262, -.118), (-.262, -.118)]
S.add(extrude((0, .455, .085), JO, .118, .018)).cut(extrude((0, .478, .100), [(-.225, .0), (.225, .0), (.200, -.095), (-.200, -.095)], .072, .012), .004, 'maw')
f.sculpt('jaw', S, tris=700, weights='jaw')
f.add('gum', rounded((.52, .030, .120), .010, (0, 0, 0), (0, .464, .085)), 'maw', 'shell', line=.4, contact=.6)
f.add('screws', same([turned([(.0, -.004), (.021, -.004), (.021, .006), (.015, .012), (0, .012)], 9).at((x, y, CB_[2] + .084), (90, 0, 0)) for x in (-.292, .292) for y in (.500, .748)]), 'chrome', 'shell', line=.5, contact=.4)
TU = np.linspace(-.205, .205, 7); f.add('teethU', same([horn((x, .458, .125 - .10 * x * x), (x * 1.02, .392 - .012 * (i % 2), .150 - .10 * x * x), .028, (0, 0, .004), 5, 3, .75) for i, x in enumerate(TU)]), 'tooth', 'shell', line=.5, contact=0, dens=1.1); f.add('fangs', same([horn((s * .258, .460, .135), (s * .262, .340, .170), .036, (0, 0, .012), 6, 4, .8) for s in (-1, 1)]), 'tooth', 'shell', line=.6, contact=0, dens=1.1)
TL = np.linspace(-.170, .170, 6); f.add('teethL', same([horn((x, .440, .182), (x, .502, .190), .026, (0, 0, .004), 5, 3, .75) for x in TL]), 'tooth', 'jaw', line=.5, contact=0, dens=1.1)
for s, n in ((-1, 'L'), (1, 'R')):
    f.eye('eye' + n, tuple(CB_ + V3(s * .132, .010, .052)), .096, 'shell', deg=(4, s * 4, 0), flat=.80, white='#f4ffd2', iris=ACID, pupil=.50, irisr=.86, both=False, glow=.75, dens=1.5, n=16, lid='#ff8a1f', lidopen=26, lidtilt=s * 15); f.get('eye' + n).contact = 0; f.coats_['eye' + n].ao = 0; f.coats_['eye' + n].solid = 0; f.coats_['eye' + n].glow = 1.
# ---- tangle, tail, tongue: tape
AC = V3(.0, .655, -.385); f.add('abdball', globe(AC, (.205, .190, .215), 12, 8), 'tapeball', 'abd', line=.8, contact=.7, wobble=.5)
f.add('loops', merge(*[pipe([(np.cos(a) * R, 0, np.sin(a) * R * .96) for a in np.arange(14) / 14 * TAU], .036, 4, 14, flat=.42, up=(0, 1, 0), closed=True).at(AC, d) for R, d in ((.228, (8, 0, 14)), (.222, (70, 20, 0)), (.232, (95, 60, 30)), (.226, (38, 0, -58)), (.220, (120, -35, 10)))]), 'tape', 'abd', line=.7, contact=.6, wobble=.5)
f.add('waist', pipe([(0, .575, -.02), (0, .585, -.10), (0, .62, -.22)], [.120, .100, .110], 9, 4), 'hubdark', 'body', line=.8, contact=.7)
f.add('tail', pipe([(.03, .70, -.44), (.06, .66, -.55), (.12, .50, -.66), (.12, .36, -.68), (.09, .22, -.64), (.13, .12, -.70)], [.034, .038, .038, .038, .036, .026], 4, 10, flat=.28, up=(1, 0, 0), cap='flat', twist=150), 'tape', Chain(['tail0', 'tail1', 'tail2'], (.13, .12, -.70), .8), line=.7, contact=.3)
f.add('tongue', pipe([(0, .445, .06), (0, .442, .16), (.010, .420, .245), (.018, .360, .280), (.020, .290, .285), (.015, .215, .275), (.030, .150, .300)], [.050, .054, .054, .052, .050, .048, .034], 4, 11, flat=.24, up=(1, 0, 0), cap='flat', twist=30), 'tongue', Chain(['tong0', 'tong1', 'tong2'], (.03, .15, .30), .8), line=.7, contact=.3)
f.add('wrap', merge(*[pipe([(np.cos(a) * rx, np.sin(a) * ry, 0) for a in np.arange(12) / 12 * TAU], .040, 4, 12, flat=.35, up=(0, 0, 1), closed=True).at((x, .58, -.02), d) for rx, ry, x, d in ((.27, .31, .12, (0, 76, 14)), (.44, .30, 0, (0, 8, -24)), (.27, .31, -.14, (0, 104, -16)))]), 'tape', 'wrap', line=.7, contact=0)
# ---- legs: doubled tape, a pink pinch roller for a foot
for i in range(4):
    a, k, b = HIP[i], KNEE[i], FOOT[i]; mid = (a + k) / 2 + V3(0, .02, 0); q = [a * (.6, 1, 1), a, mid, k, k + (b - k) * .30 + V3(-.035, .02, 0), k + (b - k) * .68 + V3(-.02, 0, 0), b + V3(0, .04, 0)]
    f.add('leg%dL' % i, pipe(q, [.046, .058, .052, .060, .050, .042, .032], 8, 13, flat=.36, up=(0, 0, 1)), 'tape', Chain(['leg%dL' % i, 'shin%dL' % i], tuple(b), .55), line=.8, contact=.5)
    d = (b - a) * V3(1, 0, 1); yaw = np.degrees(np.arctan2(d[0], d[2])); f.add('toe%dL' % i, merge(turned([(0, -.036), (.044, -.036), (.055, -.026), (.055, .026), (.044, .036), (0, .036)], 14).zoned('roller'), turned([(0, -.050), (.018, -.050), (.018, .050), (0, .050)], 6).zoned('chrome')).at(tuple(b), R=rot((0, yaw, 0)) @ rot((0, 0, 90))), 'roller', 'toe%dL' % i, line=.7, contact=.3); f.mirror('leg%dL' % i, 'toe%dL' % i)

f.coat('shell', '#ffc21f', shade='#d0563a', hi='#fff2a8', shine=.45, dots=.7, scuff=0, grime=0, ao=.7); f.coat('jawshell', '#ffc21f', shade='#d0563a', hi='#fff2a8', shine=.45, dots=.7, scuff=0, grime=0, ao=.6); f.coat('hub', '#ffffff', shade='#a99be8', shine=.4, scuff=0, grime=0, ao=.4, light=0); f.coat('window', '#2a1458', shade='#160834', hi='#6a4bd0', shine=.5, light=0, scuff=0, grime=0, ao=.4)
f.coat('maw', '#7a0f52', shade='#3a0630', light=0, scuff=0, grime=0, ao=.4, glow=.25); f.coat('tooth', '#ffffff', shade='#cdbcf6', shine=.3, scuff=0, grime=0, ao=.1, dots=.5, light=0, glow=.12); f.coat('chrome', '#cfd8ee', shine=.6, dots=0, solid=0, light=0, scuff=0, grime=0)
f.coat('tape', '#7d3150', shade='#3a1548', hi='#d8683a', shine=1., dots=.5, light=.2, scuff=0, grime=0, ao=.7); f.coat('tapeball', '#7c2f3a', shade='#381038', hi='#d8683a', shine=.4, scuff=0, grime=0); f.coat('tongue', '#ff4f9a', shade='#a01a78', hi='#ffc0dc', shine=.8, scuff=0, grime=0, ao=.3, glow=.15); f.coat('hubdark', '#3a1c6e', shade='#1c0a40', scuff=0, grime=0); f.coat('roller', '#ff4f9a', shade='#a01a78', hi='#ffc0dc', shine=.3, scuff=0, grime=0, ao=.4)
for w in 'LR': f.coat('lid' + w, '#ff8a1f', shade='#b03a2a', hi='#ffd08a', shine=.3, scuff=0, grime=0)


@f.under
def pattern(t):
    x, y, z = t.P.T; q = t.at('shell') * (z > CB_[2] + .05) * t.edge(np.maximum(np.abs(x) - .285, np.abs(y - .690) - .078)); t.fill(q, '#ffffff')                                   # the label
    for k, (yy, c) in enumerate(((.632, '#ff4f9a'), (.650, '#ff8a1f'), (.668, '#35c9c0'))): t.fill(q * t.edge(np.abs(y - yy) - .0095), c)
    s = t.at('shell') * (np.abs(t.N[:, 2]) < .5); t.fill(s * t.edge(np.abs(z - CB_[2]) - .005), '#a5402c'); j = t.at('jawshell'); t.fill(j * t.bands(x, .046, .36) * (y < .395) * (z > .18), '#e8862a')
    b = t.at('tapeball'); t.fill(b * t.bands(y + .10 * np.sin(x * 14) + .06 * np.sin(z * 17), .030, .30, .004), '#c8602f')
    p = t.at('tape'); a = np.mod(t.st[:, 1] * 2, 1); w = lambda c, h: np.clip(.5 + (h - np.abs(np.mod(a - c + .5, 1) - .5)) * 60, 0, 1); t.fill(p * w(.50, .20), '#5a2044'); t.fill(p * w(.20, .060), '#ffe9d0'); t.fill(p * w(.31, .018), '#ff9a5a'); t.fill(p * w(.82, .022), '#ff7a4a'); g = t.at('tongue'); t.fill(g * w(.22, .05), '#ffd0e4')


@f.over
def drawings(t):
    chrome(t, t.at('chrome'), sky='#ffffff', mid='#b7a9f2', horizon='#2a1660', ground='#8f7ae6', deep='#3a2478'); x, y, z = t.P.T
    rng = np.random.default_rng(4); xs = np.linspace(-.215, .12, 26); t.stroke(np.c_[xs, .722 + .016 * np.sin(np.arange(26) * 1.9 + rng.uniform(0, 1, 26)) + rng.uniform(-.006, .006, 26), np.full(26, CB_[2] + .085)], .0040, '#3a1f8a', on='shell', depth=6); t.stroke([(-.24, .698, .145), (.24, .698, .145)], .0018, '#9f8fe0', on='shell', depth=6, taper=(0, 0))
    t.decal((.200, .728, CB_[2] + .085), (0, 0, 1), .070, lambda cv: (cv.put(cv.mask(ellipse((0, 0), 40))), cv.put(cv.mask(ellipse((0, 0), 31)), '#ff4f9a')), on='shell', depth=.04)
    for s, n in ((-1, 'L'), (1, 'R')):                                                                                            # the hole of a reel, six teeth pointing in
        c = CB_ + V3(s * .132, .012, .070); e = t.at('eye' + n) * (z > c[2] + .012); r = np.hypot(x - c[0], y - c[1]); a = np.arctan2(y - c[1], x - c[0]); t.fill(e * t.edge(r - .082), ACID); t.fill(e * t.edge(np.abs(r - .074) - .0045), '#5fc030'); t.fill(e * t.edge(r - .058), '#12062a'); w = np.abs((a / (TAU / 6) + .25) % 1 - .5) * (TAU / 6) * r; t.fill(e * t.edge(np.maximum(w - .0085, np.maximum(.030 - r, r - .061))), '#f8ffe0'); t.fill(e * t.edge(np.hypot(x - c[0] + .030, y - c[1] - .034) - .0125), '#ffffff')
    t.stroke([(-.055, .655, .15), (-.03, .640, .15), (0, .634, .15), (.03, .640, .15), (.055, .655, .15)], .005, '#8f72ff', on='window', depth=6)
    for s in (-1, 1): t.stroke([(s * .305, .53, .145), (s * .312, .62, .145)], .0045, '#fff6c0', on='shell', depth=5)


# ---- moves
SW = [(['tail0', 'tail1', 'tail2'], 2.2, .22), (['tong1', 'tong2'], 2.6, .25), ('abd', 2.6, .25, .7)]
TOPF = [V3(-.42, TALL - .055, .50), V3(-.66, TALL - .055, .16), V3(-.64, TALL - .055, -.26), V3(-.42, TALL - .055, -.58)]                 # where the feet hold the ceiling


def legs(p, feet=None, up=0., off=None, pole=None, turn_=None):
    """feet(i, side) -> place for the left side (mirrored for the right); up 0 floor, 1 ceiling."""
    for i in range(4):
        for s, n in ((1, 'L'), (-1, 'R')):
            q = lerp(FOOT[i], TOPF[i], up) if feet is None else V3(*feet(i, n)); q = q + (V3(*off(i, n)) if off else 0); w = V3(-1, 1.5 - 3. * up, (.5, .1, -.2, -.6)[i]) if pole is None else V3(*pole(i, n)); p.ik('leg%d%s' % (i, n), 'shin%d%s' % (i, n), 'toe%d%s' % (i, n), q * (s, 1, 1), w * (s, 1, 1), flat=False)
    return p


def reels(p, a, b=None): p.rot('eyeL', 0, 0, a); p.rot('eyeR', 0, 0, a if b is None else b); return p                            # noqa: E302,E704
def lids(p, a, b=None): p.rot('lidL', a); p.rot('lidR', a if b is None else b); return p                                         # noqa: E302,E704


def clip(name, sec, fn, **kw):
    def g(p, t, u):
        if name != 'stun': gone(p, 'wrap')
        fn(p, t, u)
    f.clip(name, sec, fn=g, **kw)


def idle(p, t, u): p.move('body', y=.014 * wave(u), x=.012 * wave(u, 1, .2)); p.rot('body', 2 * wave(u, 1, .1), 0, 2 * wave(u, 1, .3)); p.rot('shell', 3 * wave(u, 1, .3), 9 * wave(u, 1, .1), 0); p.rot('jaw', 10 + 5 * wave(u, 2)); reels(p, 120 * u); lids(p, 70 * bump(u, .60, .70)); legs(p, off=lambda i, n: (0, .05 * bump((u * 2 + .25 * i + (.5 if n == 'R' else 0)) % 2, 0, .16), 0))                   # noqa: E302,E704


clip('idle', 2.0, idle, loop=True, follow=SW)


def gait(u, i, n, L, lift, duty=.5): z, y, on = stride(u, L, lift, duty, (.5 * ((i + (n == 'R')) % 2) + .05 * i) % 1); return z, y                                          # noqa: E302,E704


def move(p, t, u): p.move('body', y=.018 * wave(u, 2)); p.rot('body', 6, 0, 3 * wave(u)); p.rot('shell', 0, 4 * wave(u)); p.rot('jaw', 16); reels(p, 120 * u); legs(p, lambda i, n: FOOT[i] * (1, 1, .8) + (lambda g: V3(0, g[1], g[0]))(gait(u, i, n, 1.0, .16)))                       # noqa: E302,E704


clip('move', 1.0 / 3.9, move, loop=True, follow=SW)


def ceil(p, y=0., a=24, k=1.): p.move('body', y=(-.18 + y) * k); p.rot('body', a * k); p.rot('tail0', -40 * k); return p         # noqa: E302,E704


def ceil_idle(p, t, u):                                                                                                        # hangs, looks down, the reels turn slowly, the tape hangs out of the mouth
    ceil(p, .02 * wave(u), 24 + 3 * wave(u, 1, .2)); p.move('body', x=.03 * wave(u, 1, .3)); p.rot('body', 0, 0, 5 * wave(u, 1, .3)); p.rot('shell', 0, 14 * wave(u, 1, .1), 0); p.rot('jaw', 14 + 6 * wave(u, 2)); reels(p, 120 * u); lids(p, 70 * bump(u, .30, .40)); legs(p, up=1, off=lambda i, n: (0, -.06 * bump((u * 2 + .25 * i + (.5 if n == 'R' else 0)) % 2, 0, .16), 0))


clip('ceil_idle', 2.0, ceil_idle, loop=True, follow=SW, floor=None)


def ceil_move(p, t, u): ceil(p, .015 * wave(u, 2), 20); p.rot('body', 0, 0, 5 * wave(u)); p.rot('shell', 0, 5 * wave(u)); p.rot('jaw', 18); reels(p, 120 * u); legs(p, lambda i, n: TOPF[i] * (1, 1, .85) + (lambda g: V3(0, -g[1], g[0]))(gait(u, i, n, 1.0, .15)), up=1)                      # noqa: E302,E704


clip('ceil_move', 1.0 / 3.9, ceil_move, loop=True, follow=SW, floor=None)


def spawn(p, t, u):                                                                                                            # a cassette drops, lies there, eight legs shoot out
    y = key(t, (0, 1), (.18, 0, 'in'), (.24, .16, 'out'), (.30, 0, 'in')); k = key(t, (.42, 0), (.60, 1, 'back')); p.move('body', y=-.30 * (1 - k) + .5 * y); p.rot('body', 0, 0, 8 * y * (1 - k)); g = key(t, (.40, .02), (.58, 1.1, 'out'), (.70, 1)); [p.size('leg%d%s' % (i, n), min(g, 1)) for i in range(4) for n in 'LR']; grow(p, 'abd', min(key(t, (.36, .02), (.52, 1)), 1)); grow(p, 'tong0', key(t, (.55, .02), (.75, 1))); lids(p, key(t, (0, 62), (.40, 62), (.55, 0))); reels(p, -720 * key(t, (.35, 0), (1., 1, 'out'))); p.rot('jaw', 40 * bump(t, .50, .95)); legs(p, lambda i, n: lerp(FOOT[i] * (.5, 1, .5), FOOT[i], k))


clip('spawn', 1.0, spawn, events=[(.18, 'land'), (.42, 'open')], follow=SW)


def hurt(p, t, u): k = hit(u); p.move('body', z=-.09 * k, y=-.05 * k); p.rot('body', -16 * k, 0, 12 * k); p.rot('shell', -14 * k); p.rot('jaw', 34 * k); reels(p, 100 * k, -100 * k); lids(p, -10 * k); p.rot('abd', 14 * k); legs(p)                                               # noqa: E302,E704


clip('hurt', .25, hurt)


def stun(p, t, u):                                                                                                             # on its back in its own tape; the reels run against each other
    p.move('body', y=-.34 + .015 * wave(u, 3), z=.14); p.rot('body', -62 + 4 * wave(u, 2), 7 * wave(u), 7 * wave(u, 1, .25)); p.rot('abd', -70); p.move('abd', y=.04, z=.03); p.rot('jaw', 26 + 6 * wave(u, 2)); reels(p, 360 * u, -360 * u); lids(p, -12, 8); p.rot('tail0', 30); p.rot('tong0', -30, 0, 0); p.rot('tong1', -30, 40, 0); p.size('wrap', 1.04 + .03 * wave(u, 2)); C = V3(0, .30, .02)
    def at(i, n): ph = .13 * i + (.37 if n == 'R' else 0); return (-.36 - .10 * (i in (1, 2)) + .07 * wave(u, 2, ph), .80 + .10 * wave(u, 2, ph + .25), (.32, .12, -.12, -.36)[i] + .08 * wave(u, 1, ph))                    # noqa: E306,E704
    legs(p, at, pole=lambda i, n: (-1, -.2, (.6, .2, -.2, -.6)[i]))


clip('stun', 1.3, stun, loop=True, follow=[SW[0]])


def taunt(p, t, u):                                                                                                            # winds itself back and hums it again: up on four legs, four in the air
    k = key(t, (0, 0), (.24, 1, 'back'), (.98, 1), (1.2, 0)); w = np.sin(t * TAU * 3.3) * bump(t, .1, 1.15); p.rot('body', -24 * k, 0, 9 * w); p.move('body', y=.10 * k, x=.05 * w); p.rot('shell', 6 * k, 0, 8 * w); p.rot('jaw', 14 * k + 16 * k * abs(w)); reels(p, -720 * key(t, (.1, 0), (1.1, 1))); lids(p, 30 * k)
    legs(p, lambda i, n: lerp(FOOT[i], (-.50 + .06 * i, 1.02 - .18 * i + .10 * w * (1 if n == 'L' else -1), .34), k) if i < 2 else FOOT[i])


clip('taunt', 1.2, taunt, follow=SW)


# web: sucks its tape in, swells, both reels scream; then spits it
def tell_web(p, t, u): k = pose3(t, .42, .72); s = tremble(t, .42, .50, .72); ceil(p, .12 * k + .006 * s, 24 - 34 * k); p.rot('shell', -8 * k, 0, 2 * s); p.size('shell', 1 + .10 * k); p.rot('jaw', 14 + 44 * k); reels(p, -900 * t * t, 900 * t * t); lids(p, -14 * k); p.size('tong0', 1 - .75 * max(k, 0)); p.size('abd', 1 + .16 * k); legs(p, up=1, off=lambda i, n: (-.06 * k, 0, 0))              # noqa: E302,E704


def do_web(p, t, u): k, c, o = blow(t, .12, .42, .80); ceil(p, .12 * k - .07 * c, 24 - 34 * k + 14 * c); p.rot('shell', -8 * k + 14 * c); p.size('shell', 1 + .10 * k - .05 * c); p.move('shell', z=.10 * c); p.rot('jaw', 14 + 44 * k + 42 * c); reels(p, -466.56 - 613.44 * u, 466.56 + 613.44 * u); lids(p, -14 * k + 26 * c); p.size('tong0', 1 - .75 * k + .7 * c); p.rot('tong0', -20 * c); p.rot('tong1', -52 * c); p.rot('tong2', -20 * c); p.size('abd', 1 + .16 * k - .12 * c); legs(p, up=1, off=lambda i, n: (-.06 * k, 0, 0))               # noqa: E302,E704


clip('tell_web', .72, tell_web, follow=[SW[0]], floor=None); clip('do_web', .80, do_web, events=[(.12, 'fire')], follow=[SW[0]], floor=None)


# drop: lets go with six feet, hangs by two, face straight down
def dropping(p, k, s=0.):
    ceil(p, -.02 * k + .006 * s, 24 + 44 * k); p.rot('abd', -20 * k); p.rot('jaw', 14 + 50 * k); lids(p, 16 * k); p.rot('tail0', 20 * k)
    legs(p, lambda i, n: lerp(TOPF[i], [(-.62, .28, .56), (-.90, .50, .24), (-.86, .62, -.16), TOPF[3] * (.8, 1, .7)][i], max(k, 0)) + V3(0, .02 * s * (1 if n == 'L' else -1), 0) * (i < 3), up=1, pole=lambda i, n: (-1, lerp(-1.5, 1.2, max(k, 0)) if i < 3 else -1.5, (.5, .1, -.2, -.6)[i]))


def tell_drop(p, t, u): k = pose3(t, .40, .70); dropping(p, k, tremble(t, .40, .48, .70)); reels(p, 1200 * t * t)               # noqa: E302,E704


def do_drop(p, t, u):                                                                                                          # the game lets it fall for about .4 s
    a = key(t, (0, 0), (.10, 1, 'out')); b = key(t, (.34, 0), (.42, 1, 'in')); c = bump(t, .40, .62); o = key(t, (.50, 0), (.80, 1)); q = 1 - b
    p.move('body', y=-.20 * q - .20 * c - .02 * b * (1 - o)); p.rot('body', 68 * q + 6 * c); p.rot('abd', -20 * q); p.rot('jaw', 14 + 50 * (1 - o)); p.rot('tail0', 60 * a * q - 20 * q); reels(p, 588 + 132 * u); lids(p, 16 * (1 - o)); p.size('shell', 1 + .10 * c, 1 - .14 * c, 1)
    legs(p, lambda i, n: lerp(lerp([V3(-.62, .28, .56), V3(-.90, .50, .24), V3(-.86, .62, -.16), TOPF[3] * (.8, 1, .7)][i], [V3(-.60, .60, .62), V3(-.96, .78, .24), V3(-.94, .82, -.26), V3(-.60, .80, -.70)][i], a), FOOT[i] * (1.12 - .12 * o, 1, 1.12 - .12 * o), b), pole=lambda i, n: (-1, lerp(1.2 if i < 3 else -1.5, 1.5, a), (.5, .1, -.2, -.6)[i]))


clip('tell_drop', .70, tell_drop, follow=[SW[0]], floor=None); clip('do_drop', .80, do_drop, events=[(.42, 'land')], follow=SW, floor=None)


# bite: sits back, four front legs and both jaws open; then the cassette shoots forward
def tell_bite(p, t, u): k = pose3(t, .34, .56); s = tremble(t, .34, .42, .56); p.move('body', z=-.20 * k, y=.06 * k); p.rot('body', -30 * k, 0, 1.5 * s); p.rot('shell', 6 * k); p.rot('jaw', 10 + 56 * k); reels(p, 1000 * t * t); lids(p, 18 * k); legs(p, lambda i, n: lerp(FOOT[i], [(-.46, .98, .46), (-.74, .92, .22)][i], k) if i < 2 else FOOT[i])                       # noqa: E302,E704


def do_bite(p, t, u): k, c, o = blow(t, .12, .26, .70); j = key(t, (0, 66), (.09, 78), (.14, -4, 'in'), (.30, -4), (.70, 10)); p.move('body', z=-.20 * k + .42 * c, y=.06 * k - .12 * c); p.rot('body', -30 * k + 16 * c); p.rot('shell', 6 * k + 8 * c); p.rot('jaw', j); reels(p, 313.6 + 406.4 * u); lids(p, 18 * k + 40 * c); legs(p, lambda i, n: FOOT[i] * o + V3(*[(-.46, .98, .46), (-.74, .92, .22)][i]) * k + V3(*[(-.34, .10, .86), (-.70, .055, .52)][i]) * c if i < 2 else FOOT[i])          # noqa: E302,E704


clip('tell_bite', .56, tell_bite, follow=SW); clip('do_bite', .70, do_bite, events=[(.12, 'strike')], follow=SW)


def die(p, t, u):                                                                                                              # over on its back, the legs curl in, the tape runs out
    a = key(t, (0, 0), (.14, .06, 'out'), (.46, 1, 'in'), (.54, .94, 'out'), (.62, 1)); c = key(t, (.50, 0), (.95, 1)); p.move('body', y=.10 * bump(t, 0, .40) - .33 * a, z=.06 * a); p.rot('body', -80 * a, 0, 10 * a); p.rot('abd', -40 * a); p.rot('jaw', 10 + 50 * bump(t, 0, .6) + 26 * c); reels(p, 420 * key(t, (0, 0), (1.2, 1, 'out')), -300 * key(t, (0, 0), (1.2, 1, 'out'))); lids(p, 30 * c, 62 * c); p.rot('tong1', -50 * a, 30 * a); p.rot('tail0', 40 * a)
    legs(p, lambda i, n: lerp(lerp(FOOT[i], (-.62, .72, (.42, .16, -.16, -.46)[i]), a), (-.02 - .05 * (i in (1, 2)), .66 + .04 * (i % 2), (.16, .06, -.06, -.18)[i]), c), pole=lambda i, n: (-1, lerp(1.5, -.1, a), (.5, .1, -.2, -.6)[i]))


clip('die', 1.2, die, events=[(.46, 'land')], follow=[SW[0]])

f.hit('shell', 'box', (.68, .46, .24), (0, -.01, .06)); f.hit('eyeL', 'sphere', .115, (0, 0, .02), 'weak'); f.hit('eyeR', 'sphere', .115, (0, 0, .02), 'weak'); f.hit('abd', 'sphere', .27, (0, .035, -.225)); [f.hit('shin%d%s' % (i, n), 'capsule', (.25, 1.05), inbone(f, 'shin%d%s' % (i, n), (KNEE[i] + KNEE[j] + FOOT[i] + FOOT[j]) / 4 * ((1, 1, 1) if n == 'L' else (-1, 1, 1)))) for i, j in ((1, 0), (2, 3)) for n in 'LR']
f.point('mouth', 'shell', (0, .43, .24), model=True); f.point('eyes', 'shell', tuple(CB_ + V3(0, .01, .11)), model=True)

if __name__ == '__main__': f.main()
