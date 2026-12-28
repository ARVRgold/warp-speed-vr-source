"""The head of MISTER HUSH, in both sizes: a ball of studio foam that opens like a flower with wedge foam for teeth, and what sits inside. Not a foe.
Inside: a chrome microphone with stage fright, and a party horn. Unit: 1 = half the width of the ball; C = its middle, k = meters per unit."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f3b import *                                                                                                                # noqa: F401,F403

YS = 1.13; RIM = 88.; DENT = [.17]                                                                                                             # the ball is a little high; the petals reach this far round from the front


def ball(th, ph, r=1.):
    """A point of the ball: th = degrees from the front, ph = degrees round the front (0 his right, 90 up). The level seam smiles, two dents where eyes would be."""
    a, b = np.radians(th), np.radians(ph); x, y, z = r * np.sin(a) * np.cos(b), r * np.sin(a) * np.sin(b), r * np.cos(a); fr = ss(.0, .7, z)
    d = sum(np.exp(-((x - s * .36) ** 2 + (y - .25) ** 2 * 1.5) / .040) for s in (-1, 1)); bump_ = sum(np.exp(-((x - s * .34) ** 2 * .5 + (y - .52) ** 2) / .012) for s in (-1, 1)); q = 1 - DENT[0] * d * fr + .055 * bump_ * fr
    return np.stack([x * q, y * q + fr * (.26 * x * x - .13) * np.exp(-3.0 * y * y), z * q], -1)


def hinge(i): return ball(np.array(RIM), np.array(45. + 90 * i), .97)                                                              # petals: 0 right up, 1 left up, 2 left down, 3 right down


def open_(p, a, mic=None, flap=0.):
    """Opens the petals by a degrees (0 shut, 95 wide). flap: the upper ones more, the lower ones less."""
    for i in range(4): b = np.radians(45. + 90 * i); p.turn('pet%d' % i, spin((-np.sin(b), np.cos(b), 0), max(a + (flap if i < 2 else -flap), 0)))
    return p


def horn_out(p, x):
    """The party horn: 0 not there, .2 rolled up, 1 all the way out."""
    k = max(x, .001); p.size('horn', min(k * 4, 1) if k > .002 else .001, min(k * 4, 1) if k > .002 else .001, k); r = max(1.15 - x, .12) if x > .02 else .001; p.size('coil', r, r, r / k if x > .02 else 1.); return p


def rimmed(m): m.lines = m.lines[1:]; return m                                                                                    # a disc made with sheet(close_u): ink at the edge, none in the middle


def head(f, C, k, big=False):
    DENT[0] = .05 if big else .17
    """Adds bones and parts under the bone 'head'."""
    U = lambda m: m.at(scale=(k, k * YS, k)).at(C); P = lambda *q: C + V3(q[0], q[1] * YS, q[2]) * k                                 # noqa: E731
    n, m = (9, 10) if big else (6, 7); G_ = (4.4, 1.0) if big else (1.3, 1.3)                                                    # half gaps of the seams in degrees: the smile, the nose line
    for i in range(4):
        f.bone('pet%d' % i, 'head', P(*hinge(i)))
        a0, a1 = G_ if i % 2 == 0 else G_[::-1]
        f.add('pet%d' % i, U(sheet(lambda u, v, i=i, a0=a0, a1=a1: ball(3. + (RIM - 3.) * v, 90. * i + a0 + (90. - a0 - a1) * u), n, m, .075, zones=('gum', 'foam'))), 'foam', 'pet%d' % i, line=.9, wobble=.25, contact=.25, dens=1.1)
        T = [(15, 45, .10), (33, 18, .115), (33, 72, .115), (54, 13, .125), (54, 45, .13), (54, 77, .125), (74, 27, .115), (74, 63, .115)]
        f.add('teeth%d' % i, U(same([horn(ball(a, 90. * i + b, .95), ball(a * .92, 90. * i + b, .95 - .33), r * (1.0 if big else 1.05), (0, 0, 0), 4, 2, 1., 1.) for a, b, r in T])), 'wedge', 'pet%d' % i, line=.9, contact=.2, wobble=.1)
    f.add('skull', U(sheet(lambda u, v: ball(RIM - 4 + (180 - RIM + 4) * v, 360. * u), 22 if big else 18, 6 if big else 5, .07, close_u=True, zones=('gum', 'foam'))), 'foam', 'head', line=.9, contact=.3, wobble=.15)
    if big:                                                                                                                        # grown up, the light inside shows through two holes and along the smile
        for i in range(4): th = np.linspace(5, 85, 10); f.add('lip%d' % i, U(pipe(ball(th, 0 * th + (90. * i + G_[0] * .8 if i % 2 == 0 else 90. * (i + 1) - G_[0] * .8), .985), np.linspace(.014, .050, 10), 5, 10)), 'ember', 'pet%d' % i, line=.8, contact=0)
        def ember(u, v): a = TAU * u; j = 1 + .15 * (np.mod(np.round(u * 14), 2) * 2 - 1); x, y = np.cos(a) * .235 * j * v, np.sin(a) * np.where(np.sin(a) < 0, .205, .125) * j * v - np.cos(a) * .070 * v; x, y = x - .385, y + .345; return ball(np.degrees(np.arcsin(np.hypot(x, y))), np.degrees(np.arctan2(y, x)), 1.075)                    # noqa: E306,E704
        f.add('emberL', U(rimmed(sheet(lambda u, v: ember(u, .02 + .98 * v), 14, 2, .03, close_u=True))), 'ember', 'pet1', line=0, contact=0); f.mirror('emberL'); f.get('ember' + 'R').weights = 'pet0'
    # the small one inside
    f.bone('mic', 'head', P(0, -.30, -.10)); f.bone('horn', 'mic', P(0, .010, .42)); f.bone('coil', 'horn', P(0, .010, 1.04))
    f.add('mic', U(merge(turned([(0, -.80), (.17, -.80), (.20, -.45), (.27, -.30), (.34, -.24)], 14, zones=['shaft'] * 4), turned([(.32, -.25), (.45, -.21), (.47, -.14), (.45, -.07), (.32, -.05)], 16, zones=['band'] * 4, edge=60), globe((0, .19, 0), (.47, .45, .47), 16, 10).zoned('grille'))), 'grille', 'mic', line=.9, contact=0)
    f.eye('eyeL', P(-.205, .290, .335), .250 * k, 'mic', deg=(0, -6, 0), iris='#3fd0ff', pupil=.45, irisr=.42, lid='#c9c2f2', lidopen=60, low='#c9c2f2', lowopen=56, lidtilt=20, glow=.4, dens=1.6, n=14, veins=4)
    f.add('horn', U(merge(pipe([(0, .010, .40), (0, .010, .56), (0, .010, 1.04)], [.055, .068, .098], 9, 9, cap='flat').zoned('stripe'), turned([(0, 0), (.095, 0), (.105, .05), (.06, .07)], 9).at((0, .010, .40), R=look((0, 0, 1))).zoned('band'))), 'stripe', 'horn', line=.8, contact=.2)
    f.add('coil', U(merge(pipe([(0, .010 + .15 - np.cos(a) * (.15 - .016 * a), 1.04 + np.sin(a) * (.15 - .016 * a)) for a in np.linspace(0, 7.4, 16)], .052, 6, 16, flat=1.3, up=(1, 0, 0)))), 'stripe', 'coil', line=.8, contact=.2)
    # ear defenders: he never takes them off
    f.add('cupL', U(turned([(0, -.05), (.36, -.05), (.44, -.02), (.44, .05), (.40, .09), (.30, .19), (.12, .23), (0, .23)], 18, zones=['cup', 'cup', 'acid', 'acid', 'cup', 'cup', 'cup'], edge=55).at((-1.03, .02, -.40), R=look((-1, .03, -.10)))), 'cup', 'head', line=1., contact=.5); f.mirror('cupL')
    f.add('band', U(pipe([(np.cos(a) * (1.17 if big else 1.13), .16 + np.sin(a) * (1.16 if big else 1.05), -.40) for a in np.linspace(-.05, np.pi + .05, 15)], .066 if big else .050, 6, 17, flat=2.8, up=(0, 0, 1))), 'acid', 'head', line=.9, contact=.4)
    f.add('pinsL', U(merge(rounded((.09, .30, .14), .03, at=(-1.13, .24, -.40)))), 'band', 'head', line=.8); f.mirror('pinsL')


def coats(f, big=False):
    f.coat('ember', '#ff7a2a', shade='#ff3f8e', hi='#ffd23a', glow=1., ao=0, crease=0, solid=0, dots=0, scuff=0, grime=0)
    f.coat('foam', '#c4baf8', shade='#5a48b8', hi='#ffffff', rim='#8f7ee6', shine=0, scuff=0, grime=0, dots=1.); f.coat('gum', HOT, shade='#c01468', hi='#ffc0dc', glow=.75, ao=.25, crease=0, solid=.3, shine=.2, scuff=0, grime=0); f.coat('wedge', '#ffffff', shade='#d89af0', hi='#ffffff', glow=.35, ao=.05, crease=.2, shine=.05, scuff=0, grime=0)
    f.coat('grille', '#f2f4ff', shade='#8a8ed0', hi='#ffffff', shine=.5, ao=.15, glow=.12, dots=.5, scuff=0, grime=0); f.coat('band', '#ffd23a', shade='#f08a2a', hi='#fffbd0', ao=.1, glow=.2, shine=.5, scuff=0, grime=0); f.coat('shaft', '#3c2a86', shade='#1c1048', hi='#a894ff', shine=.4, scuff=0, grime=0); f.coat('stripe', '#ffffff', shade='#b0a0e0', hi='#ffffff', shine=.2, ao=.2, scuff=0, grime=0)
    if big: f.coat('wedge', '#ffffff', shade='#f0d2ff', hi='#ffffff', glow=.6, ao=0, crease=.2, solid=0, shine=.05, scuff=0, grime=0); f.coat('grille', '#ffffff', shade='#a4a8ee', hi='#ffffff', shine=.4, ao=.05, glow=.35, dots=.4, scuff=0, grime=0)
    f.coat('cup', '#3a2688', shade='#170a42', hi='#a894ff', shine=.55, scuff=0, grime=0); f.coat('acid', ACID, shade='#6fc41c', hi='#f8ffd8', glow=1., ao=.05, crease=0, solid=0, shine=.3, scuff=0, grime=0, line=.8); [f.coat(q, '#c9c2f2', shade='#6a5cb8', ao=.15, dots=.4) for q in ('lidL', 'lidR', 'lowL', 'lowR')]


def under(t, C, k, big=False):
    q = (t.P - C) / k * V3(1, 1 / YS, 1); x, y, z = q.T; m = t.at('foam'); a = np.arctan2(x, z) * 1.02; w = t.noise(3.0 / k, 2, 5); u, v = a * .85 + y * .75 + .05 * w, a * .85 - y * .75 + .05 * w                                    # the woven lattice of the portrait
    for c in (u, v): t.fill(m * t.edge((np.abs(np.mod(c / .21, 1) - .5) * .21 - .016) * k), '#5b49bc')
    t.dots(m, .10 + .10 * w, '#8f7ee6', pitch=5); gm = t.at('gum'); r = np.hypot(x, y); t.fill(gm * (z < .25) * t.edge((np.abs(np.mod(r / .17, 1) - .5) * .17 - .030) * k), '#ff8a3c')
    for i in range(4): e = t.at('pet%d' % i) * gm; b = np.radians(45 + 90 * i); s = -x * np.sin(b) + y * np.cos(b); t.fill(e * t.edge((np.abs(np.mod(s / .20 + .5, 1) - .5) * .20 - .018) * k), '#c01468')
    g = t.at('grille'); lon, lat = np.arctan2(x, z) * .47, np.arcsin(np.clip((y - .19) / .47, -1, 1)) * .47
    for c in (lon + lat, lon - lat): t.fill(g * t.edge((np.abs(np.mod(c / .098, 1) - .5) * .098 - .0075) * k), '#7a80c4')
    s = t.at('stripe') * t.at('horn'); t.fill(s * t.edge((np.abs(np.mod((z + np.arctan2(x, y - .015) * .03) / .16, 1) - .5) * .16 - .040) * k), HOT); c = t.at('coil'); aa = np.arctan2(z - 1.04, y - .160); t.fill(c * t.edge((np.abs(np.mod(aa / .9, 1) - .5) * .12 - .030) * k), HOT)
    w = t.at('wedge'); rr = np.sqrt((q ** 2).sum(1)); t.fill(w * ss(.80, .92, rr), '#ff7ab8')


def over(t, C, k, big=False):
    q = (t.P - C) / k * V3(1, 1 / YS, 1); x, y, z = q.T; m = t.at('foam') * (z > .3)
    if big: d = np.hypot((np.abs(x) - .395) / .315, (y - .335 - (np.abs(x) - .395) * .30) / .235) - 1; t.dots(m, np.clip(.55 - d * 2.6, 0, .9) * (d < .22), '#33238a', pitch=6); t.fill(m * t.edge(d * .23 * k), '#1c1048')                 # sockets
    for s in (-1, 1) if not big else ():
        yy = y - .235 + s * (x - s * .37) * .22; d = np.hypot((x - s * .37) / .265, yy / .165) - 1; t.dots(m, np.clip(-d * 2.4, 0, .9), '#4634a4', pitch=6); t.fill(m * t.edge((d + .22) * .16 * k), '#2c1c80')                                                                                               # where eyes would be there is only shade
    if big:
        e = t.at('emberL'); d = np.hypot(x + .385, y - .335); t.fill(e * ss(.24, .04, d), '#ffe870'); t.fill(e * t.edge((np.hypot(x + .335, y - .300) - .062) * k), '#4a0838'); t.fill(e * t.edge((np.hypot(x + .355, y - .325) - .020) * k), '#ffffff')                                       # two holes torn into the foam, a spark in each
    mo = t.at('grille') * (z > .2); e = (np.hypot(x / .115, (y - .005) / .085) - 1) * .08 * k; t.fill(mo * t.edge(e), '#3a0c34'); t.fill(mo * t.line(e, .012 * k), INK)
