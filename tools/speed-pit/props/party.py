"""THE AFTERPARTY (floor 4): the twelve stickers, tonight's poster and the arm of the jukebox with its needle.
    python props/party.py sticker_spikes | party_bill_0 .. party_bill_5 | party_arm | party_tone   [--draft] [--look] [--install]"""
from _scene import *                                                                                                              # noqa: F401,F403
from PIL import Image
import numpy as np
import build_after_party_paint as art
STICKERS = ('spikes', 'louder', 'encore', 'doubletime', 'deeppockets', 'hothands', 'thickskin', 'secondsoda', 'sharp', 'tight', 'lucky', 'crowdpleaser')
BILLS = ('KITCHEN PUNKS', 'BAD LUGGAGE', 'COLD CUTS', 'OFFICE PARTY', 'LOST TOYS', 'HEAVY ROTATION')


def about_(n, deg):
    """The matrix that turns about an axis."""
    n = np.asarray(n, float) / np.linalg.norm(n); a = np.radians(deg); K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]]); return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


def pasted(a, al=None):
    """A finished picture for t.decal()."""
    def draw(cv):
        u = (np.clip(a, 0, 1) * 255).astype(np.uint8); u = np.asarray(Image.fromarray(u).resize((cv.W, cv.H), Image.LANCZOS)).copy(); u[(u == (1, 2, 3)).all(-1)] = (2, 2, 3)
        if al is not None: u[np.asarray(Image.fromarray((al * 255).astype(np.uint8)).resize((cv.W, cv.H), Image.LANCZOS)) < 128] = (1, 2, 3)
        cv.rgb[:] = u; cv.ink[:] = 0
    return draw


def sticker(i):
    """A sticker the size of a hand, cut round its own drawing. One corner has come loose."""
    W = .27; o, al = picture('sticker:%d' % i, 1, 1, 512); H = al.shape[0]; yy, xx = np.mgrid[0:H, 0:H]; u, v = (xx + .5) / H - .5, .5 - (yy + .5) / H; ang, rad = np.arctan2(v, u), np.hypot(u, v); P = []
    for k in range(44): b = -np.pi + TAU * (k + .5) / 44; m = (np.abs(np.mod(ang - b + np.pi, TAU) - np.pi) < TAU / 88) & (al > .5); r = rad[m].max() * .985 * W; P.append((np.cos(b) * r, np.sin(b) * r))
    P = np.array(P); f = Prop('sticker_' + STICKERS[i], STICKERS[i].upper(), '', kind='thing', floor=4, size=W, height=W, radius=.12, tris=(80, 1500), tex=512, pen=.0012, outline=.8, light=(-.4, .7, .6), show=dict(views=((0, 4), (38, 10), (90, 4), (180, 6)), far=3, lift=1.1, close=dict(yaw=10, pitch=4, zoom=1.2), close2=dict(yaw=-40, pitch=20, zoom=1.2)))
    f.bone('root', None, (0, 0, 0)); f.bone('mid', 'root', (0, 0, 0)); c = W * .30; f.bone('peel', 'mid', (c, c, 0))
    curl = lambda V: np.stack([V[:, 0], V[:, 1], V[:, 2] + .62 * np.maximum(V[:, 0] + V[:, 1] - W * .56, 0) - .9 * V[:, 0] ** 2], 1)                                             # noqa: E731
    f.add('card', plate(P, .008, .002, rings=4).warp(curl), 'paper', lambda V: (lambda w: {'peel': w, 'mid': 1 - w})(np.clip((V[:, 0] + V[:, 1] - W * .54) / (W * .22), 0, 1)), line=.5, contact=0); f.coat('paper', '#fff8ee', shade='#d8c0d8', hi='#ffffff', shine=.35, scuff=0, grime=0, dots=.0, solid=0, light=0)

    @f.over
    def _(t): d = pasted(o, al); t.decal((0, 0, 0), (0, 0, 1), W, d, depth=.2, ppm=6); t.decal((0, 0, 0), (0, 0, -1), W, d, depth=.2, ppm=6)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: p.rot('mid', 0, 0, 5 * wave(u)).squash('mid', 1 + .025 * wave(u, 2)).rot('peel', 14 * wave(u, 2, .2), -14 * wave(u, 2, .2), 0)); return f


def picture(key, w, h, px):
    """(rgb, coverage) of one drawing of the print shop, w x h units at px per unit."""
    a, z = art.pics._draw(key, w, h, px, '#000000'), art.pics._draw(key, w, h, px, '#ffffff'); m = np.clip(1 - (z - a).mean(2), 0, 1); return a / np.maximum(m, 1e-3)[..., None], m


def bill(q):
    """Tonight's poster, 1.0 x 1.5 m, four strips of tape."""
    f = S('party_bill_%d' % q, 1.5, None, tex=1024, pen=.004, tris=(20, 1200), show=dict(far=5, views=((0, 2), (36, 8), (90, 4), (180, 6)), close=dict(yaw=6, pitch=2, zoom=1.1), close2=dict(yaw=-30, pitch=6, zoom=1.2))); f.title = BILLS[q]; f.bone('mid', 'root', (0, 0, 0)); o = art.pics._draw('bill6:%d' % q, 4, 6, 170, '#ffffff')
    lap = lambda V: np.stack([V[:, 0], V[:, 1], V[:, 2] + .012 * np.cos(V[:, 0] * 5 + 1) * np.cos(V[:, 1] * 3.2) + .05 * np.maximum(-V[:, 1] - .60 + V[:, 0] * .5 - .1, 0)], 1)                    # noqa: E731
    f.add('sheet', plate([(-.5, -.75), (.5, -.75), (.5, .75), (-.5, .75)], .012, .002, rings=3).warp(lap), 'paper', 'mid', line=.6, contact=0); f.add('tape', [rounded((.20, .070, .010), .002, deg=(0, 0, a), at=(x, y, .018)) for x, y, a in ((-.45, .70, 42), (.45, .70, -38), (-.45, -.70, -45), (.45, -.70, 40))], 'tape', 'mid', line=.6, contact=.3)
    f.coat('paper', '#fff4e0', shade='#c8a8b8', shine=.12, scuff=0, grime=0, dots=0, solid=0, light=0); f.coat('tape', '#d8e0f0', shade='#8f98c8', shine=.4, grime=0)

    @f.over
    def _(t): t.decal((0, 0, 0), (0, 0, 1), (1.0, 1.5), pasted(o), on='sheet', depth=.2, ppm=7)
    f.clip('idle', 3.0, loop=True, fn=lambda p, t, u: p.rot('mid', .5 * wave(u), 0, 0)); return f


# ------------------------------------------------------------------------------------------------ the arm
# Hangs from its origin, the hub in the ceiling. Two booms, a glove at the end of each, a record of five meters in each glove: one plays, one waits.
A45 = np.radians(45); C = np.array([0, -2.56, 5.6]); E = np.array([0, -np.sin(A45), np.cos(A45)]); N_ = np.array([0, -np.cos(A45), -np.sin(A45)]); RR = 2.5; FLIP = np.diag([-1., 1., -1.])


@scene
def party_arm():
    """The arm of the jukebox: two white gloves, each with a record as big as a car."""
    f = S('party_arm', 9.0, 4, 'swap', height=5.0, tex=2048, pen=.016, outline=1.25, open_=.3, tris=(3000, 12000), show=dict(far=11, lift=6, views=((0, -14), (40, -24), (90, 0), (150, -30)), close=dict(yaw=30, pitch=-30, zoom=1.4), close2=dict(yaw=10, pitch=-50, zoom=1.1)))
    f.bone('hub', 'root', (0, 0, 0)); f.bone('boomA', 'hub', (0, -.55, .55)); f.bone('boomB', 'hub', (0, -.55, -.55)); f.bone('handA', 'boomA', (0, -.72, 3.45)); f.bone('handB', 'boomB', (0, -.72, -3.45)); f.bone('recA', 'handA', tuple(C)); f.bone('recB', 'handB', tuple(FLIP @ C))
    f.add('dome', turned([(0, -1.02), (.16, -1.00), (.42, -.93), (.62, -.78), (.70, -.58), (.70, -.44), (.92, -.40), (.98, -.30), (.98, -.12), (.86, -.05), (.80, 0), (0, 0)], 26, zones=['skin'] * 5 + ['gold'] * 4 + ['dark'] * 2), 'skin', 'hub', contact=.5)
    for s, b in ((1, 'A'), (-1, 'B')):                                                                                            # it looks both ways, to see where it puts things
        f.eye('eye' + b, (0, -.80, s * .50), .27, 'hub', deg=(34 if s > 0 else -34, 0 if s > 0 else 180, 0), flat=.6, iris='#2fd0ff', pupil=.34, irisr=.6, white='#fffbe8', lid='#ff4f9a', lidopen=26, lidtilt=0, glow=.6, veins=6, n=16) if s > 0 else None
    M = lambda m, s: m if s > 0 else m.at(deg=(0, 180, 0))                                                                        # noqa: E731
    G = np.array([0, -.79, 3.83]); up = -N_
    for s, b in ((1, 'A'), (-1, 'B')):
        f.add('boom' + b, M(pipe([(0, -.50, .55), (0, -.36, 1.4), (0, -.34, 2.4), (0, -.62, 3.30)], [.19, .16, .14, .13], 10, 13), s), 'chrome', 'boom' + b, contact=.4); f.add('stay' + b, M(pipe([(0, -.86, .50), (0, -.92, 1.5), (0, -.52, 2.55)], [.07, .06, .06], 7, 9), s), 'gold', 'boom' + b, contact=.3)
        f.add('joint' + b, M(turned([(0, -.16), (.20, -.16), (.24, -.08), (.24, .08), (.20, .16), (0, .16)], 16, at=(0, -.40, 1.95), axis=(1, 0, 0)), s), 'gold', 'boom' + b, contact=.4); f.add('cuff' + b, M(merge(ring((0, -.60, 3.22), .185, .07, 18, 7, deg=(65, 0, 0))), s), 'gold', 'hand' + b, contact=.4)
        palm = globe((0, -.70, 3.46), (.30, .20, .28), 16, 10); f.add('palm' + b, M(palm, s), 'glove', 'hand' + b, contact=.4)
        fingers = [pipe([(x * .7, -.60, 3.55), (x, -.50, 3.90), (x * 1.1, -.72, 4.26), (x * 1.1, -.93, 4.34)], [.105, .105, .10, .085], 8, 11) for x in (-.27, 0, .27)] + [pipe([(.06, -.86, 3.50), (.05, -1.04, 3.72), (0, -1.14, 3.98), (0, -1.12, 4.10)], [.115, .12, .115, .09], 8, 10)]; f.add('fingers' + b, [M(q, s) for q in fingers], 'glove', 'hand' + b, contact=.4)
        disc = turned([(0, -.05), (.84, -.05), (.86, -.035), (2.36, -.035), (2.44, -.05), (RR, 0), (2.44, .05), (2.36, .035), (.86, .035), (.84, .05), (0, .05)], 46, at=tuple(C), axis=tuple(N_), zones=['label', 'vinyl', 'vinyl', 'rim', 'rim', 'rim', 'rim', 'vinyl', 'vinyl', 'label']); f.add('disc' + b, M(disc, s), 'vinyl', 'rec' + b, contact=.25, line=.8)
        f.add('pin' + b, M(turned([(0, -.02), (.10, -.02), (.10, .10), (.06, .14), (0, .15)], 12, at=tuple(C + N_ * .05), axis=tuple(N_)), s), 'gold', 'rec' + b, contact=.3); f.point('label' + b, 'rec' + b, tuple((C if s > 0 else FLIP @ C) + (N_ if s > 0 else FLIP @ N_) * .075), model=True)
    f.coat('skin', '#7a4dff', shade='#34189a', hi='#d0c0ff', shine=.25, dots=.7); f.coat('gold', '#ffc02a', shade='#b8481c', hi='#fff4b0', shine=.4); f.coat('dark', '#2c2136', shade='#120a1c', shine=.1); f.coat('chrome', '#d2cbe6', shade='#6a5fa8', hi='#ffffff', shine=.6, dots=.6); f.coat('glove', '#fffaf0', shade='#b9a4e0', hi='#ffffff', shine=.05, dots=.7, scuff=0)
    f.coat('vinyl', '#2a1c40', shade='#140a24', hi='#8a6ad8', shine=.55, dots=.2, scuff=0, light=0); f.coat('rim', '#ff2f92', shade='#8a0a4a', hi='#ffc0e0', shine=.3, glow=.6); f.coat('label', '#fff4e0', shade='#c8a0c0', shine=.1, scuff=0, dots=0, glow=.3)

    @f.under
    def _(t):
        for s in (1, -1):
            c, n = (C, N_) if s > 0 else (FLIP @ C, FLIP @ N_); d = t.P - c; r = np.linalg.norm(d - (d @ n)[:, None] * n, axis=1); near = np.linalg.norm(d, axis=1) < RR + .1; m = t.at('vinyl') * near; a = np.arctan2(d @ np.array([1., 0, 0]), d @ np.cross(n, [1., 0, 0])); t.fill(m * t.bands(r, .115, .30), '#170d28')
            for q in (.35, .35 + np.pi): w = np.abs(np.mod(a - q + np.pi, TAU) - np.pi); t.fill(m * t.edge((w - .20) * r) * (np.mod(r / .115, 1) > .34), '#6f55b8'); t.fill(m * t.edge((np.abs(np.mod(a - q - .42 + np.pi, TAU) - np.pi) - .05) * r) * (np.mod(r / .115, 1) > .34), '#4a368a')
            t.fill(t.at('vinyl') * near * t.edge(np.abs(r - 1.62) - .035), '#0f0818')

    def spin(p, turnA): p.turn('recA', about_(N_, turnA)); p.turn('recB', about_(FLIP @ N_, 0)); return p
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: spin(p, 360 * u).rot('handA', .5 * wave(u, 2), 0, 0).rot('eyeA', 0, 14 * wave(u), 0))
    T = 7.2; pull = lambda t: key(t, (0, 0), (.35, -.10, 'ease'), (1.35, 1, 'ease'), (5.3, 1), (6.55, -.06, 'ease'), (6.85, .03), (T, 0))                                                        # noqa: E731

    def swap(p, t, u):                                                                                                            # up from the needle, half a turn (the game turns the hub), down again
        k = pull(t); w = 360 * (1 - np.exp(-t * 1.1)) * .5; e = key(t, (0, 0), (5.9, 0), (T, 1)); spin(p, 360 * np.clip(w / 360, 0, 1) * (1 - e) + 0 * e if t < 5.9 else 0); p.rot('boomA', -7 * k).rot('boomB', 7 * k).rot('handA', 9 * k + 2.5 * np.sin(t * 9) * bump(t, 1.2, 2.2)).rot('handB', -9 * k - 2.5 * np.sin(t * 9) * bump(t, 1.2, 2.2)).rot('lidA', 30 * bump(t, .1, .5)).rot('eyeA', 10 * bump(t, .5, 6.4), 22 * np.sin(t * 1.7) * bump(t, .5, 6.4), 0); p.move('hub', y=-.10 * bump(t, .0, .6) - .12 * bump(t, 6.2, 7.1))
    f.clip('swap', T, fn=swap, events=[(.3, 'open'), (6.6, 'land')]); return f


@scene
def party_tone():
    """The needle: a chrome swan's neck from the ceiling whose head sits in the groove of whatever plays. Same origin as the arm, does not turn with it."""
    f = S('party_tone', 5.0, 4, 'swap', height=4.0, tex=1024, pen=.012, outline=1.2, open_=.4, tris=(600, 5000), show=dict(far=8, lift=5, views=((180, -14), (140, -24), (90, 0), (200, -30)), close=dict(yaw=160, pitch=-20, zoom=1.4), close2=dict(yaw=120, pitch=-30, zoom=1.2)))
    tip = C + E * 1.35 + N_ * .08 + np.array([.95, 0, 0]); base = np.array([2.6, .55, 8.15]); f.bone('neck', 'root', tuple(base)); f.bone('head', 'neck', tuple(tip + N_ * .42 + np.array([.10, 0, .10]))); h = tip + N_ * .42
    f.add('foot', turned([(0, -.34), (.12, -.34), (.17, -.26), (.30, -.20), (.36, -.06), (.36, .10), (0, .10)], 18, at=tuple(base), zones=['gold'] * 4 + ['skin'] * 2), 'gold', 'neck', contact=.4)
    f.add('neck', pipe([tuple(base + (0, -.25, 0)), tuple(base + (.05, -1.2, -.25)), tuple(base + (-.10, -2.6, -.75)), tuple(h + np.array([.35, -.20, .25])), tuple(h + np.array([.06, -.02, .04]))], [.10, .09, .085, .08, .08], 9, 22), 'chrome', lambda V: (lambda w: {'head': w, 'neck': 1 - w})(np.clip((np.linalg.norm(V - base, axis=1) - 3.3) / .6, 0, 1)), contact=.4)
    f.add('shell', globe(tuple(h), (.26, .20, .34), 16, 10, deg=(-45, 0, 0)), 'skin', 'head', contact=.4); f.add('beak', horn(tuple(h - N_ * .10), tuple(tip - N_ * .03), .10, (0, 0, 0), 9, 6), 'gold', 'head', contact=.3)
    f.eye('eyeN', tuple(h + np.array([-.15, -.06, -.13])), .12, 'head', deg=(20, 205, 0), flat=.6, iris='#ff8a1e', pupil=.36, irisr=.6, white='#fffbe8', lid='#3fd8ff', lidopen=24, lidtilt=0, glow=.6, veins=4, n=14)
    f.coat('skin', '#ff4f9a', shade='#9a1260', hi='#ffd0e4', shine=.3, dots=.6); f.coat('gold', '#ffc02a', shade='#b8481c', hi='#fff4b0', shine=.4); f.coat('chrome', '#d2cbe6', shade='#6a5fa8', hi='#ffffff', shine=.6, dots=.6)
    f.clip('idle', 2.0, loop=True, fn=lambda p, t, u: p.rot('head', 2.2 * wave(u, 8), 0, 2 * wave(u, 4)).rot('neck', .25 * wave(u, 4), 0, 0)); T = 7.2
    f.clip('swap', T, fn=lambda p, t, u: (lambda k: p.rot('neck', 0, 0, 17 * k).rot('neck', -12 * k, 0, 0).rot('head', -22 * k + 6 * np.sin(t * 5) * bump(t, 1.2, 5.6), 18 * np.sin(t * 1.6) * bump(t, 1.2, 5.6), 0))(key(t, (0, 0), (.10, -.05), (.75, 1, 'ease'), (5.9, 1), (6.65, -.04, 'ease'), (6.9, .02), (T, 0)))); return f


for i_, s_ in enumerate(STICKERS): IT['sticker_' + s_] = lambda i=i_: sticker(i)
for q_ in range(6): IT['party_bill_%d' % q_] = lambda q=q_: bill(q)
if __name__ == '__main__': main()
