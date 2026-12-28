"""Things of level 0 (ON AIR as the first evening): python props/scene_l0.py <id> [--draft] [--look] [--install]     `all` builds every one, `pictures <folder>` only draws the three posters.
bottle, smashbox: made to be hit. racegate: the gate of the lap. roadie_drone: ROADIE as the rival. buttonstand + redbutton: how the evening ends. poster_pit, poster_circuit, poster_records: what comes next, told without a word.
Origin at the foot, everything looks along +Z; racegate, roadie_drone have it in the middle."""
from _scene import *                                                                                                              # noqa: F401,F403
from foekit import horn, turned, ring, sheet, same, tube, teeth, solid, star, Sculpt, ell                                                                              # noqa: F401
import numpy as np
import pitkit_paint as pp
from pitkit_paint import BLACK, BONE, PAPER, R as box_, glove, hand, oval, pic, pics, quad, smooth                                         # noqa: F401
from party import pasted
F4 = 5; V3 = lambda *q: np.array(q, float); PICW, PICH, PX = 4, 6, 171                                                               # noqa: E731
HOT = dict(shade='#c4001c', hi='#ffe0a8', glow=.85, ao=.15, crease=.2, line=.5, grime=0, scuff=0, shine=.25, dots=.6, solid=.2)
GLOW = dict(glow=1, ao=0, crease=0, line=.4, shine=0, grime=0, scuff=0)


def T(id, size, need='', tex=1024, pen=None, tris=(300, 7000), **kw): return S(id, size, F4, need, tex=tex, pen=pen or max(.0022, size * .0058), tris=tris, outline=kw.pop('outline', .9 if size > .8 else .6), **kw)


# ================================================================================================ the three pictures, 4 x 6 units, no words
def flat_frame(b, w, h, c=BLACK, e=.07): pp.frame(b, w, h, e, c)


@pic('l0_pit')
def _pit(b, w, h):
    """A hatch in the floor of the stage. Somebody left the light on, and it is not empty."""
    b.fill(box_(-1, -1, w + 1, h + 1), '#3a1f8c', 0); r = np.random.default_rng(4)
    for k in range(9):                                                                                                            # the planks run to a point high above
        x0, x1 = -4 + k * 1.35, -4 + (k + 1) * 1.35; p = lambda x, y: (2 + (x - 2) * (1 - .62 * y / h), y)                             # noqa: E731
        b.fill([p(x0, -.2), p(x1, -.2), p(x1, h + .3), p(x0, h + .3)], ('#5a34c0', '#4c2aac', '#6640cc')[k % 3], .05); [b.stroke([p(x0 + q, y), p(x0 + q + .05, y + r.uniform(.5, 1.1))], [.03, .012], '#2c1674', .3) for q, y in zip(r.uniform(.2, 1.1, 3), r.uniform(0, h - 1, 3))]
    b.dots(lambda x, y: np.clip(1.25 - np.hypot((x - 2) / 1.9, (y - 2.3) / 1.9) * .62, 0, .0) + np.clip((np.hypot((x - 2) / 2.0, (y - 2.5) / 2.6) - .95) * .9, 0, .8), '#1c0c58', .10)
    lid = lambda s: oval(2, 4.72, 1.42 * s, 1.02 * s, 0, 60)                                                                                # noqa: E731
    b.fill([(.62, 3.55), (1.02, 3.35), (1.02, 4.1), (.62, 4.2)], '#8a94c8', .06); b.fill([(3.38, 3.55), (2.98, 3.35), (2.98, 4.1), (3.38, 4.2)], '#8a94c8', .06)
    b.fill(oval(2, 4.80, 1.50, 1.08, 0, 60), '#4a5090', .08); b.fill(lid(1), '#ff9a2a', .08, shade=('#d8482a', 90, .55, .11)); b.stroke(np.concatenate([lid(.80), lid(.80)[:1]]), .05, '#7a1c3a', .1); [b.disc(2 + 1.27 * np.cos(a), 4.72 + .91 * np.sin(a), .075, '#ffe08a', .035) for a in np.arange(10) / 10 * TAU]
    b.stroke(np.concatenate([oval(2, 4.78, .50, .36), oval(2, 4.78, .50, .36)[:1]]), .23, BLACK, .05); [b.stroke([(2 - .46 * np.cos(a), 4.78 - .33 * np.sin(a)), (2 + .46 * np.cos(a), 4.78 + .33 * np.sin(a))], .19, BLACK, .05) for a in (.5, 2.1)]
    [b.stroke([(2 - .46 * np.cos(a), 4.78 - .33 * np.sin(a)), (2 + .46 * np.cos(a), 4.78 + .33 * np.sin(a))], .10, '#ffd21e', .05) for a in (.5, 2.1)]; b.stroke(np.concatenate([oval(2, 4.78, .50, .36), oval(2, 4.78, .50, .36)[:1]]), .13, '#ffd21e', .05)
    C = lambda s: (2, 2.35 - .50 * (1 - s)); out = oval(*C(1), 1.86, 1.52, 0, 80)                                                         # noqa: E731
    b.fill(oval(2, 2.20, 1.95, 1.60, 0, 80), '#1c0c58', 0); b.fill(out, '#ffd21e', .09); keep = b.clip; b.clip = b.mask(out)
    for k in range(18): a, d = k / 18 * TAU, TAU / 72; b.fill([(2 + 2.2 * np.cos(q) * s, 2.35 + 1.85 * np.sin(q) * s) for q, s in ((a - d, .5), (a + d, .5), (a + d + .16, 1), (a - d + .16, 1))], '#2a1450', 0)
    b.clip = keep; b.stroke(np.concatenate([out, out[:1]]), .09, BLACK, .1); tone = ('#7a1430', '#a8243a', '#d8432e', '#ff7a2a', '#ffab35', '#ffd95a', '#fff6c0'); S_ = (.84, .70, .565, .44, .32, .21, .115)
    for s, c in zip(S_, tone): b.fill(oval(*C(s), 1.86 * s, 1.52 * s, 0, 70), c, .06 if s > .2 else .03)
    b.fill(oval(*C(.055), 1.86 * .055, 1.52 * .055), '#ffffff', 0)
    for i in range(6):                                                                                                            # the ladder nobody trusts
        s0, s1 = .84 * .80 ** i, .84 * .80 ** (i + 1); q = lambda s, x: (C(s)[0] + x * s, C(s)[1] + 1.38 * s)                             # noqa: E731
        [b.stroke([q(s0, x), q(s1, x)], [.13 * s0, .13 * s1], BLACK, 0) for x in (-.34, .34)]; b.stroke([q((s0 + s1) / 2, -.34), q((s0 + s1) / 2, .34)], .13 * s0, BLACK, 0); [b.stroke([q(s0, x), q(s1, x)], [.06 * s0, .06 * s1], '#cfe0ff', 0) for x in (-.34, .34)]; b.stroke([q((s0 + s1) / 2, -.34), q((s0 + s1) / 2, .34)], .06 * s0, '#cfe0ff', 0)
    for x, y, q, c, lk, sl, tilt in ((.72, 2.30, .215, '#7aff5a', (.8, -.1), True, -14), (3.28, 2.42, .235, '#ff5ab8', (-.8, -.2), False, 12), (1.20, 1.52, .185, '#3ae8ff', (.5, .5), False, -8), (2.56, 1.30, .165, '#ffd21e', (.7, .3), True, 10), (1.12, 3.05, .13, '#ff5ab8', (.6, -.6), False, 6), (2.96, 3.08, .12, '#7aff5a', (-.6, -.6), True, 0)):
        blob = [(x + q * 2.35 * np.cos(a) * (1 + .10 * np.cos(5 * a + x)), y + q * 1.62 * np.sin(a) * (1 + .12 * np.sin(4 * a + y))) for a in np.linspace(0, TAU, 40)]; b.fill(blob, '#1a0626', 0)
        [b.eye(x + s * q * 1.04, y + s * q * .02 * tilt, q, iris=c, look=lk, lid=.24, slit=sl, turn=-s * 16 + tilt, lidc='#1a0626', line=q * .15) for s in (-1, 1)]
    b.limb([(3.75, -.35), (3.52, .20), (3.36, .55)], [.62, .50, .40], '#38c8f8', .055); glove(b, 3.28, .92, .46, '#fffaf0', turn=22, line=.055, cuff='#ff3f7c', fingers=(1, 1, .9, .8))
    flat_frame(b, w, h)


def racer(b, x, y, k, turn, c, d, helm, visor='#38e0f0', scarf='#ffd21e'):
    """Head on: wings wide, chin down."""
    a = np.radians(turn); P = lambda q: [(x + k * (u * np.cos(a) - v * np.sin(a)), y + k * (u * np.sin(a) + v * np.cos(a))) for u, v in q]; L = .055 * k ** .6          # noqa: E731
    b.fill(smooth(P([(.10, .30), (.55, .72), (1.05, .66), (1.55, 1.02), (1.42, .72), (1.02, .42), (.55, .46), (.22, .06)]), 6), scarf, L)
    for s in (-1, 1):
        rib = [(s * .14, .16), (s * .80, .54), (s * 1.62, .62), (s * 2.06, .26)]; low = [(s * 1.78, .02), (s * 1.50, .06), (s * 1.22, -.22), (s * .92, -.10), (s * .62, -.34), (s * .16, -.22)]; wing = P(rib + low); b.fill(wing, c, L); keep = b.clip; b.clip = b.mask(wing)
        [b.fill(P([(s * .12, .10), (s * q0, -.9), (s * q1, -.9)]), d, 0) for q0, q1 in ((.35, .95), (1.75, 2.9))]; b.clip = keep; b.stroke(wing + wing[:1], L * 1.1, BLACK, .15); [b.stroke(P([(s * .16, .10), e]), [L * 1.5, L * .8], BLACK, .1) for e in (low[1], low[3])]; b.stroke(P(rib), L * 3.0, BLACK, .05); b.stroke(P(rib), L * 1.5, '#ffd21e', .05); b.disc(*P([rib[3]])[0], .085 * k, '#fff6c0', L * .8)
    b.fill(smooth(P([(-.30, .02), (.30, .02), (.24, -.46), (0, -.62), (-.24, -.46)]), 6), d, L); [b.fill(smooth(P([(s * .26, -.10), (s * .56, -.36), (s * .50, -.60), (s * .30, -.50), (s * .14, -.30)]), 6), '#fffaf0', L) for s in (-1, 1)]
    b.disc(*P([(0, .20)])[0], .40 * k, helm, L, shade=('#2a1450', 300, .4, .06 * k + .02)); v = smooth(P([(-.31, .24), (0, .32), (.31, .24), (.29, .02), (.10, -.03), (0, .03), (-.10, -.03), (-.29, .02)]), 6); b.fill(v, visor, L); b.stroke(P([(-.20, .20), (-.05, .24)]), L * 1.4, '#ffffff', .1); b.stroke(P([(0, .60), (0, .36)]), L * 2.4, '#ffd21e', .1)
    [b.stroke(P([(s * .22, .12), (s * .07, .05)]), L * 1.3, BLACK, .1) for s in (-1, 1)]


@pic('l0_circuit')
def _circuit(b, w, h):
    """Three with wings on a loop of light over a city that sleeps."""
    b.fill(box_(-1, -1, w + 1, h + 1), '#1b1466', 0); b.dots(lambda x, y: np.clip((3.3 - y) / 3.2, 0, 1) * .95, '#5a1f9a', .12); r = np.random.default_rng(9)
    for x, y, q in zip(r.uniform(.2, 3.8, 26), r.uniform(3.0, 5.85, 26), r.uniform(.02, .055, 26)): b.fill([(x, y + q * 2), (x + q * .5, y + q * .5), (x + q * 2, y), (x + q * .5, y - q * .5), (x, y - q * 2), (x - q * .5, y - q * .5), (x - q * 2, y), (x - q * .5, y + q * .5)], '#fff6c0', 0)
    x = -.2
    while x < 4.2:                                                                                                                # roofs far below
        u, v = r.uniform(.28, .55), r.uniform(.35, 1.15); b.fill(box_(x, -.3, x + u, v), '#120a40', .03); [b.fill(box_(x + .07 + .13 * i, v - .16 - .17 * j, x + .13 + .13 * i, v - .08 - .17 * j), ('#ffb52a', '#ff6a9a')[int(r.integers(2))], 0) for i in range(int((u - .1) / .13)) for j in range(int(v / .17)) if r.random() < .42]; x += u
    cx, cy, A_, B_, tl = 2.0, 3.30, 1.62, 2.05, -16.; n = 90; t = np.linspace(0, TAU, n + 1); ca, sa = np.cos(np.radians(tl)), np.sin(np.radians(tl))

    def way(t, s): u, v = A_ * np.cos(t) * s, B_ * np.sin(t) * s; return np.stack([cx + u * ca - v * sa, cy + u * sa + v * ca], -1)
    wide = lambda t: .10 + .115 * (1 - np.sin(t))                                                                                    # noqa: E731  near = low = broad
    def band(k0, k1, c, line=0): o, i = way(t, 1) + 0, None; dirs = way(t, 1) - np.array([cx, cy]); dirs = dirs / np.linalg.norm(dirs, axis=1, keepdims=True); W = wide(t)[:, None]; o, i = o + dirs * W * k1, o + dirs * W * k0; b.fill(np.concatenate([o, i[::-1]]), c, line)   # noqa: E306,E702
    band(-1.75, 1.75, '#3a1f9a'); band(-1.25, 1.25, BLACK); band(-1.05, 1.05, '#ff2f92'); band(-.62, .62, '#ff8ac8'); band(-.30, .30, '#fff4ff')
    for q in np.arange(13) / 13 * TAU + .1:                                                                                          # arrows: this way round
        e = wide(q) * .95; f0, f1 = way(q, 1), way(q + .13 + .10 * wide(q), 1); d = f1 - f0; d = d / np.linalg.norm(d); nn = np.array([-d[1], d[0]]); b.fill([tuple(p) for p in (f0 + nn * e, f0 + d * e * 1.0, f0 - nn * e, f0 - nn * e + d * e * .8, f0 + d * e * 1.9, f0 + nn * e + d * e * .8)], '#38e0f0', .028)
    racer(b, .82, 5.02, .40, 24, '#7aff5a', '#1a9a6a', '#fff4ff', scarf='#ff5ab8'); racer(b, 3.02, 4.02, .60, -22, '#ff9a2a', '#d8381e', '#3a4ae0', '#fff27a', scarf='#38e0f0')
    for p, q, z in (((.05, 2.75), (1.0, 2.25), .06), ((-.05, 2.35), (.75, 1.98), .09), ((.1, .62), (.75, .92), .08), ((3.2, .72), (3.95, .40), .09), ((3.45, 1.12), (4.05, .86), .06)): b.stroke([p, q], [z * .3, z], '#c8f8ff', .1)
    racer(b, 2.02, 1.62, 1.02, -15, '#38c8f8', '#4a3ae0', '#ff3f7c', '#fff27a'); flat_frame(b, w, h)


def disc_(b, x, y, q, c='#ffcc2a', lab='#ff3f7c', turn=30, shine=True):
    """A gold record."""
    b.disc(x, y, q, c, .035 + .03 * q, shade=('#c8641c', 300, .42, .05 + .05 * q)); [b.stroke(np.concatenate([oval(x, y, q * s), oval(x, y, q * s)[:1]]), .018 + .012 * q, '#b8581c', .1) for s in (.90, .80, .70, .60, .50)]
    if shine:
        keep = b.clip; b.clip = b.mask(oval(x, y, q * .95))
        for a, d, col in ((turn, 11, '#fff6b0'), (turn + 22, 4, '#fff6b0'), (turn + 180, 11, '#fff6b0'), (turn + 202, 4, '#fff6b0')): b.fill([(x, y)] + [(x + q * 1.1 * np.cos(np.radians(z)), y + q * 1.1 * np.sin(np.radians(z))) for z in np.linspace(a - d, a + d, 8)], col, 0)
        b.clip = keep
    b.disc(x, y, q * .36, lab, .03 + .012 * q); a = np.arange(10) / 10 * TAU + np.pi / 2; b.fill([(x + q * (.27 if k % 2 == 0 else .12) * np.cos(v), y + q * (.27 if k % 2 == 0 else .12) * np.sin(v)) for k, v in enumerate(a)], '#fffbe8', .02 + .008 * q); b.disc(x, y, q * .045, BLACK, 0)


@pic('l0_records')
def _records(b, w, h):
    """The wall at home: gold in frames, and one nail that still waits."""
    b.fill(box_(-1, -1, w + 1, h + 1), '#0f7a86', 0); [b.fill(box_(k * .5 - .02, -1, k * .5 + .23, h + 1), '#0c6a7a', 0) for k in range(9)]; b.dots(lambda x, y: np.clip((np.hypot((x - 2) / 2.2, (y - 3.5) / 2.7) - .62) * 1.5, 0, .85), '#07384e', .11)
    for x, c in ((.75, 0), (2.0, 0), (3.25, 0)): b.fill([(x - .10, 5.75), (x + .10, 5.75), (x + 1.02, .55), (x - 1.02, .55)], '#1f94a0', 0)

    def framed(x, y, e, q, wood, back, lab, tilt=0., turn=30):
        a = np.radians(tilt); P = lambda s: [(x + s * (u * np.cos(a) - v * np.sin(a)), y + s * (u * np.sin(a) + v * np.cos(a))) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b.fill([(u + .09, v - .11) for u, v in P(e)], '#052c40', 0); b.fill(P(e), wood, .065); b.fill(P(e * .84), back, .045)       # noqa: E731
        disc_(b, x, y, q, lab=lab, turn=turn); b.fill([(x + u * e * .8, y + v * e * .8) for u, v in ((-.9, .15), (-.35, .9), (-.15, .9), (-.9, -.12))], '#ffffff', 0) if False else None
    framed(.78, 4.98, .62, .47, '#ff8a2a', '#4a1f7a', '#38c8f8', 4, 50); framed(3.24, 5.02, .60, .46, '#ff3f7c', '#2a1a6a', '#7aff5a', -5, 20)
    framed(.66, 1.02, .58, .44, '#7a4dff', '#5a1240', '#ff8a2a', -4, 65); framed(2.0, 3.02, 1.42, 1.13, '#ffd21e', '#3a1f8c', '#ff3f7c', 0, 38)
    x, y, e = 3.18, .98, .56; b.fill(box_(x - e, y - e, x + e, y + e), '#2fc0b8', 0)                                                     # the empty place: lighter wall, a nail, light on it
    for k in range(7):
        for p, q in (((x - e + 2 * e * k / 7, y - e), (x - e + 2 * e * (k + .55) / 7, y - e)), ((x - e + 2 * e * k / 7, y + e), (x - e + 2 * e * (k + .55) / 7, y + e)), ((x - e, y - e + 2 * e * k / 7), (x - e, y - e + 2 * e * (k + .55) / 7)), ((x + e, y - e + 2 * e * k / 7), (x + e, y - e + 2 * e * (k + .55) / 7))): b.stroke([p, q], .055, '#fffbe8', 0)
    b.disc(x, y + .16, .085, '#e8ecff', .04); b.stroke([(x, y + .10), (x + .02, y - .04)], .06, BLACK, 0); [b.stroke([(x + .17 * np.cos(a), y + .16 + .17 * np.sin(a)), (x + .32 * np.cos(a), y + .16 + .32 * np.sin(a))], [.05, .02], '#fff6b0', 0) for a in np.arange(8) / 8 * TAU + .2]
    b.fill(box_(1.36, .42, 2.52, .60), '#ff8a2a', .055); b.fill([(1.50, .42), (1.66, .42), (1.56, .20)], '#a8381c', .04); b.fill([(2.38, .42), (2.22, .42), (2.32, .20)], '#a8381c', .04)                       # a cup on a shelf
    [b.stroke(oval(1.94 + q * .32, 1.22, .20, .20, 0, 24, 90 - q * 10, 90 - q * 190) if q > 0 else oval(1.94 + q * .32, 1.22, .20, .20, 0, 24, 90, 280), z, c_, .1) for z, c_ in ((.17, BLACK), (.075, '#ffcc2a')) for q in (-1, 1)]
    b.fill([(1.70, .60), (2.18, .60), (2.12, .74), (2.00, .78), (2.00, .92), (1.88, .92), (1.88, .78), (1.76, .74)], '#ffcc2a', .05); b.fill(smooth([(1.56, 1.46, ), (2.32, 1.46), (2.28, 1.14), (2.08, .90), (1.80, .90), (1.60, 1.14)], 6), '#ffcc2a', .055, shade=('#c8641c', 300, .45, .06)); b.fill(oval(1.94, 1.45, .38, .085), '#fff0a0', .045); a = np.arange(10) / 10 * TAU + np.pi / 2; b.fill([(1.94 + (.15 if k % 2 == 0 else .066) * np.cos(v), 1.17 + (.15 if k % 2 == 0 else .066) * np.sin(v)) for k, v in enumerate(a)], '#ff3f7c', .025)
    for x, y, q in ((1.02, 3.98, .20), (3.05, 3.72, .15), (2.86, 2.02, .18), (3.60, 5.42, .11), (.42, 5.36, .10)): b.fill([(x, y + q * 1.7), (x + q * .35, y + q * .35), (x + q * 1.7, y), (x + q * .35, y - q * .35), (x, y - q * 1.7), (x - q * .35, y - q * .35), (x - q * 1.7, y), (x - q * .35, y + q * .35)], '#ffffff', .03)
    [(b.fill([(x - .16, h + .1), (x + .16, h + .1), (x + .24, 5.72), (x - .24, 5.72)], '#2a1a6a', .05), b.fill(oval(x, 5.72, .24, .07), '#fff6b0', .03)) for x in (2.0,)]; flat_frame(b, w, h)


# ================================================================================================ the posters: a case on wheels, two posts, a frame of lamps
def poster(id, name, wood, shade_, trim):
    f = T(id, 2.45, 'lit hit', height=2.42, pen=.0060, tris=(300, 3600), weld=[('pic', 'back')], light=(-.25, .55, .80), show=dict(far=3, views=((0, 2), (36, 8), (90, 6), (180, 8)), close=dict(yaw=8, pitch=2, zoom=1.35, at=(0, 1.5, 0)), close2=dict(yaw=-38, pitch=16, zoom=1.0, clip='hit', frame=5)))
    W, H, Y = .5, .75, 1.50; f.bone('body', 'root', (0, .12, 0)); f.bone('frame', 'body', (0, .62, 0)); f.bone('sheet', 'frame', (0, Y, .02)); [f.bone('b%d' % k, 'frame', (0, Y, .06)) for k in range(3)]
    f.add('case', rounded((1.02, .22, .50), .03, at=(0, .22, 0)), 'case', 'body', dens=.35, contact=.4); f.add('rail', merge(*[rounded((1.06, .035, .54), .012, at=(0, y, 0)) for y in (.115, .325)]), 'steel', 'body', dens=.28, line=.7); f.add('wheels', same([turned([(0, -.025), (.045, -.025), (.052, 0), (.045, .025), (0, .025)], 9, at=(x, .052, z), axis=(1, 0, 0)) for x in (-.40, .40) for z in (-.18, .18)]), 'dark', 'root', dens=.3, line=.6)
    f.add('posts', same([pipe([(x, .30, -.055), (x, 1.2, -.055), (x, 2.10, -.055)], .030, 7, 4) for x in (-.36, .36)]), 'steel', 'frame', dens=.3, contact=.3); f.add('knee', same([pipe([(x, .31, -.22), (x, .78, -.075)], .020, 6, 2) for x in (-.36, .36)]), 'steel', 'body', dens=.3)
    lap = lambda u, v: np.stack([(u - .5) * 2 * W, Y + (v - .5) * 2 * H, .030 + .010 * np.sin(np.pi * u) * np.sin(np.pi * v)], 1); m = sheet(lap, 6, 8, .012, zones=('paper', 'plain')); a, bk = shells(m, 'paper', 'plain'); front = a if a.V[:, 2].mean() > bk.V[:, 2].mean() else bk; rear = bk if front is a else a      # noqa: E731
    f.add('pic', front.zoned('paper'), 'paper', 'sheet', dens=4.0, line=0, contact=0, wobble=0); f.add('back', rear.zoned('plain'), 'plain', 'sheet', dens=.12, line=.5, contact=0)
    bar = lambda x, y, sx, sy: rounded((sx, sy, .085), .018, at=(x, y, .010))                                                              # noqa: E731
    f.add('barH', same([bar(0, Y + s * (H + .045), 2 * W + .20, .10) for s in (-1, 1)]), 'wood', 'frame', dens=.42, contact=.4); f.add('barV', same([bar(s * (W + .045), Y, .10, 2 * H + .02) for s in (-1, 1)]), 'wood', 'frame', dens=.42, contact=.4)
    f.add('horns', same([turned([(0, 0), (.060, 0), (.066, .016), (.040, .040), (0, .048)], 10, at=(x * (W + .045), Y + y * (H + .045), .050), **Z) for x in (-1, 1) for y in (-1, 1)]), 'trim', 'frame', dens=.4, line=.7)
    n, m_ = 5, 7; pts = [(-W + 2 * W * (k + .5) / n, s * (H + .045)) for k in range(n) for s in (-1, 1)] + [(s * (W + .045), -H + 2 * H * (k + .5) / m_) for k in range(m_) for s in (-1, 1)]; pts.sort(key=lambda q: np.arctan2(q[0], q[1])); who = np.array(pts)
    f.add('bulbs', same([globe((x, Y + y, .062), (.026, .026, .024), 8, 5) for x, y in pts]), 'lamp', lambda V: (lambda i: {'b%d' % k: (i % 3 == k) * 1. for k in range(3)})(np.argmin(np.hypot(V[:, None, 0] - who[None, :, 0], V[:, None, 1] - Y - who[None, :, 1]), 1)), dens=.5, line=.5, contact=.3)
    for k in range(3): i = f.sk.i('b%d' % k); f.sk.head[i] = (0, Y, .050)
    f.coat('paper', '#fff4e0', shade='#c8a8b8', shine=.04, scuff=0, grime=0, dots=0, solid=0, light=0, ao=0, crease=0, line=0, glow=.55); N0 = dict(dots=0, solid=.25, grime=0, scuff=0); f.coat('plain', '#8a4a6a', shade='#4a2050', shine=0, **N0); f.coat('wood', wood, shade=shade_, hi='#fff0d0', shine=.2, light=.4, ao=.5, **N0); f.coat('trim', trim, shade='#a8481c', hi='#fffac0', shine=.5, **N0); f.coat('case', '#4a38b0', shade='#1e1060', hi='#a890f0', shine=.12, light=.3, ao=.5, **N0); f.coat('steel', '#c8d0f0', shade='#5a5aa8', shine=.5, light=.4, ao=.3, **N0); f.coat('dark', '#2a1450', shade='#0e0428', hi='#7a5ad0'); f.coat('lamp', '#fff2a0', shade='#ffc83a', hi='#ffffff', **{**GLOW, 'shine': .4})
    o = pics._draw(name, PICW, PICH, PX, '#ffffff')

    @f.over
    def _(t): t.decal((0, Y, .035), (0, 0, 1), (2 * W, 2 * H), pasted(o), on='pic', depth=.2, ppm=7); t.stroke([(-.40, .235, .26), (.40, .235, .26)], .010, '#7a5ae0', on='case', depth=.03)

    def bulbs_(p, k):
        for q in range(3): z = k(q); p.size('b%d' % q, 1, 1, z)
    f.clip('idle', 1.8, loop=True, fn=lambda p, t, u: (bulbs_(p, lambda q: .35 + 1.3 * max(0, wave(u, 2, q / 3.)) ** 2), p.rot('frame', .5 * wave(u))))
    f.clip('lit', .9, loop=True, fn=lambda p, t, u: (bulbs_(p, lambda q: 1.5 + .7 * wave(u, 3, q / 3.)), p.squash('frame', 1 + .008 * wave(u, 2)), p.rot('frame', 1.2 * wave(u, 2, .1), 0, .9 * wave(u))))
    f.clip('hit', .7, fn=lambda p, t, u: (bulbs_(p, lambda q: 1 + .8 * bump(t, 0, .6)), p.rot('frame', -7 * np.sin(t * 24) * np.exp(-t * 6) * (1 - ramp(t, .55, .7)), 0, 2.5 * np.sin(t * 17) * np.exp(-t * 6) * (1 - ramp(t, .55, .7))), p.size('sheet', 1, 1, 1 + 1.2 * bump(t, 0, .4))), events=[(.02, 'open')])
    f.point('middle', 'frame', (0, Y, .06), model=True); return f


IT['poster_pit'] = lambda: poster('poster_pit', 'l0_pit', '#ff8a1f', '#b8401c', '#ffd21e')
IT['poster_circuit'] = lambda: poster('poster_circuit', 'l0_circuit', '#22b8e0', '#1a5cb0', '#ff5ab8')
IT['poster_records'] = lambda: poster('poster_records', 'l0_records', '#ff3f7c', '#a00f4a', '#ffd21e')


# ================================================================================================ room 01: what the first gun and THE AXE are for
@scene
def bottle():
    """A soda that has heard what is coming. pop (= die): glass flies, the cap goes up."""
    f = T('bottle', .62, 'hurt pop die', height=.62, pen=.0040, light=(-.45, .60, .66), outline=.9, tris=(300, 3200), show=dict(far=8, close=dict(yaw=12, pitch=6, zoom=1.15), close2=dict(clip='pop', frame=4, yaw=-20, pitch=8, zoom=.8))); f.bone('all', 'root', (0, 0, 0)); f.bone('glass', 'all', (0, .02, 0)); f.bone('neck', 'glass', (0, .40, 0)); f.bone('cap', 'all', (0, .585, 0)); f.bone('rags', 'all', (0, .28, 0))
    RG = [(np.sin(a) * .045, y, np.cos(a) * .045, a) for a, y in [(k * 2.4, .07 + .019 * k) for k in range(12)]]; [f.bone('r%d' % k, 'rags', (x, y, z)) for k, (x, y, z, a) in enumerate(RG)]
    prof = [(0, 0), (.108, 0), (.126, .014), (.130, .050), (.121, .085), (.128, .120), (.130, .290), (.120, .335), (.086, .400), (.056, .455), (.048, .505), (.050, .545), (.058, .552), (.058, .570), (0, .572)]
    f.add('glass', turned(prof, 22, zones=['glass'] * 5 + ['label'] + ['glass'] * 8), 'glass', Chain(['glass', 'neck'], (0, .60, 0)), contact=.3); f.add('cap', turned([(0, .560), (.064, .560), (.070, .572), (.066, .604), (.050, .616), (0, .618)], 20, shape=lambda a, y: 1 + .06 * np.cos(a * 10) * (y < .59)), 'cap', 'cap', contact=.4)
    f.add('shard', same([plate([(-.050, -.05), (-.01, -.075), (.055, -.03), (.040, .045), (-.02, .070)], .012, .003, at=(x, y, z), deg=(0, np.degrees(a), 40 * k)) for k, (x, y, z, a) in enumerate(RG)]), 'glass', lambda V: (lambda c: {'r%d' % k: np.full(len(V), 1. * (np.argmin([np.linalg.norm(c - q[:3]) for q in RG]) == k)) for k in range(12)})(V.mean(0)), contact=0, line=.6)
    f.coat('glass', '#22d86a', shade='#0c7a5a', hi='#e8ffd0', shine=.6, dots=.6, grime=0, scuff=0, glow=.25); f.coat('label', '#ffd21e', shade='#e07a1c', hi='#fffbd0', shine=.1, dots=.5, grime=0, scuff=0, glow=.3); f.coat('cap', '#ff2a24', **HOT)

    @f.over
    def ink(t):
        def face(cv):
            for s in (-1, 1): cv.shape(ellipse((s * 15, 12), 12, 16), '#fffbe8', 3); cv.put(cv.mask(ellipse((s * 12, 9), 4.6, 6)), INK); cv.put(cv.mask(ellipse((s * 12 + 1.6, 12), 1.8, 2.2)), '#ffffff'); cv.brush([(s * 7, 35), (s * 16, 36), (s * 28, 27)], 4.6)
            cv.shape([(-15, -14, 1), (-8, -10), (0, -14), (8, -10), (15, -14, 1), (9, -25), (0, -21), (-9, -25)], '#7a1430', 3)
        t.decal((0, .205, .13), (0, 0, 1), .215, face, on='label', depth=.11, bend=.25); t.stroke([(-.085, .31, .085), (-.060, .385, .060), (-.034, .455, .036)], .016, '#eaffd8', on='glass', depth=.05); t.stroke([(-.098, .035, .080), (-.092, .062, .080)], .012, '#eaffd8', on='glass', depth=.04)

    def idle(p, t, u): p.size('rags', .001); p.squash('all', 1 + .018 * wave(u, 2)).rot('all', 0, 0, 3.5 * wave(u, 1)); p.move('all', x=.004 * np.sin(TAU * u * 16) * bump(u, .5, .9))

    def hurt(p, t, u): h = key(u, (0, 0), (.3, 1, 'out'), (1, 0)); p.size('rags', .001); p.rot('all', -16 * h, 0, 8 * h).squash('all', 1 - .10 * h)

    def pop(p, t, u):
        on = t < .05; p.size('rags', .001 if on else 1.); p.size('glass', *((1.12, .94, 1.12) if on else (.001,) * 3))
        s = max(0, t - .05); p.move('cap', x=.25 * s, y=3.0 * s - 4.4 * s * s); p.rot('cap', 900 * s, 0, 300 * s); p.size('cap', max(.02, 1 - ramp(t, .5, .7)))
        if not on: p.move('glass', y=-.10)
        for k, (x, y, z, a) in enumerate(RG): v = V3(np.sin(a) * (1.4 + .5 * (k % 3)), 1.5 + .22 * k, np.cos(a) * (1.4 + .4 * (k % 2))); q = v * s + V3(0, -4.6 * s * s, 0); p.move('r%d' % k, q[0], max(q[1], -y + .02), q[2]); p.rot('r%d' % k, 620 * s * (1 if k % 2 else -1), 400 * s, 0); p.size('r%d' % k, max(.02, 1.15 * (1 - ramp(t, .42, .70))))
    f.clip('idle', 2.4, loop=True, fn=idle); f.clip('hurt', .22, fn=hurt); f.clip('pop', .7, fn=pop, events=[(.05, 'open')], floor=None); f.clip('die', .7, fn=pop, events=[(.05, 'open')], floor=None); f.hit('all', 'capsule', (.17, .62), (0, .31, 0)); return f


@scene
def smashbox():
    """A box from the last tour, nailed shut in a hurry. It knows THE AXE. hit = hurt; smash = die: planks fly, some brass stays on the ground for a moment."""
    f = T('smashbox', 1.0, 'hit hurt smash die', height=1.0, pen=.0060, light=(-.42, .62, .66), outline=1.1, open_=.45, tris=(300, 4200), show=dict(far=5, close=dict(yaw=24, pitch=14, zoom=1.1), close2=dict(clip='smash', frame=6, yaw=-24, pitch=14, zoom=.7))); f.bone('all', 'root', (0, 0, 0)); f.bone('box', 'all', (0, .5, 0)); f.bone('lid', 'box', (0, .93, -.42)); f.bone('bits', 'all', (0, .5, 0)); H = .44
    f.add('core', rounded((2 * H - .03, .86, 2 * H - .03), .02, at=(0, .49, 0)), 'dark', 'box', dens=.4, line=.6)
    slat = lambda k, zf: rounded((2 * H - .02, .148, .035), .010, at=(0, .155 + .163 * k, zf), deg=(0, 0, (1.2, -1.5, .6, -.8, 1.4)[k]))         # noqa: E731
    for a in range(4): f.add('slats%d' % a, merge(*[slat(k, H - .005) for k in range(5)]).at(deg=(0, 90 * a, 0)), 'wood', 'box', contact=.6) if a == 0 else f.again('slats0', 'slats%d' % a, 'box', deg=(0, 90 * a, 0))
    f.add('post0', merge(rounded((.105, .93, .105), .016, at=(H - .012, .485, H - .012)), rounded((2 * H - .10, .10, .030), .010, at=(0, .075, H + .022)), rounded((2 * H - .10, .10, .030), .010, at=(0, .865, H + .022))), 'wood2', 'box', contact=.6)
    f.add('nails0', same([globe((x, y, H + .040), (.017, .017, .012), 7, 4) for x in (-.33, .33) for y in (.075, .865)]), 'steel', 'box', line=.6, contact=.4)
    for a in (1, 2, 3): [f.again(n + '0', n + str(a), 'box', deg=(0, 90 * a, 0)) for n in ('post', 'nails')]
    f.add('lid', merge(*[rounded((.186, .045, .98), .012, at=(-.392 + .196 * k, .955 + .004 * (k % 2), 0)) for k in range(5)]), 'wood', 'lid', contact=.6); f.add('lidbars', same([rounded((.94, .035, .09), .010, at=(0, .990, z)) for z in (-.33, .33)]), 'wood2', 'lid', contact=.5)
    r = np.random.default_rng(6); BT = [(r.uniform(-.20, .20), .20 + .042 * k, r.uniform(-.20, .20)) for k in range(14)]; [f.bone('p%d' % k, 'bits', q) for k, q in enumerate(BT)]
    f.add('bits', same([rounded((.40, .115, .036), .010, at=q, deg=(20 * k, 47 * k, 0)) for k, q in enumerate(BT)]), 'wood', lambda V: (lambda c: {'p%d' % k: np.full(len(V), 1. * (np.argmin([np.linalg.norm(c - q) for q in np.array(BT)]) == k)) for k in range(14)})(V.mean(0)), contact=0, line=.7)
    f.coat('wood', '#ff9a3a', shade='#a83a2a', hi='#ffe0a0', shine=.06, scuff=.3, ao=.2); f.coat('wood2', '#ffc24a', shade='#c05a24', hi='#fff2b8', shine=.08, scuff=.4); f.coat('dark', '#5a1a3a', shade='#2a0a24', light=0); f.coat('steel', '#dfe8fa', shade='#5a6294', shine=.6)

    @f.under
    def grain(t): P = t.P; a = np.where(np.abs(t.N[:, 2]) > np.abs(t.N[:, 0]), P[:, 0], P[:, 2]); m = t.at('wood') * (np.abs(t.N[:, 1]) < .6); t.fill(m * (np.abs(np.sin(P[:, 1] * 88 + 1.6 * np.sin(a * 7 + np.floor(P[:, 1] / .163) * 2.3))) > .975), '#d8602c')

    @f.over
    def ink(t):
        def mark(cv):                                                                                                             # an axe in a burst: no doubt what to do here
            cv.shape([(q[0], q[1], 1) for q in star((0, 0), 30, 47, 11, 3, jitter=.12)], '#ff2f4c', 3.4); cv.shape([(-6, -34, 1), (3, -36, 1), (7, 26, 1), (-2, 28, 1)], '#fff0d0', 3); cv.shape([(4, 24, 1), (26, 30), (33, 14), (27, -4), (5, 6, 1)], '#eaf0ff', 3); cv.shape([(-2, 22, 1), (-13, 20, 1), (-13, 8, 1), (-3, 9, 1)], '#eaf0ff', 3)
        for d in ((0, 0, 1), (0, 0, -1), (1, 0, 0), (-1, 0, 0)): t.decal(tuple(V3(0, .49, 0) + V3(*d) * .46), d, .60, mark, on=('wood', 'wood2'), depth=.10)

    def still(p, on=False): p.size('bits', 1. if on else .001)

    def hit(p, t, u): h = key(u, (0, 0), (.22, 1, 'out'), (.6, -.25), (1, 0)); still(p); p.squash('all', 1 - .07 * h).rot('all', -5 * h, 0, 3 * h); p.rot('lid', -16 * h)

    def smash(p, t, u):
        on = t < .06; still(p, not on); p.size('box', *((1.08, .92, 1.08) if on else (.001,) * 3)); s = max(0, t - .06)
        for k, (x, y, z) in enumerate(BT): v = V3(x * 10 + .4 * np.sin(k * 5.), 2.0 + .22 * k, z * 10 + .4 * np.cos(k * 5.)); q = v * min(s, .75) + V3(0, -5.4 * s * s, 0); p.move('p%d' % k, q[0], max(q[1], -y + .03), q[2]); g = min(s, .55); p.rot('p%d' % k, 700 * g * (1 if k % 2 else -1), 260 * g, 0); p.size('p%d' % k, max(.02, 1 - ramp(t, .85, 1.1)))
    f.clip('idle', 2.6, loop=True, fn=lambda p, t, u: (still(p), p.squash('all', 1 + .008 * wave(u, 1)), p.rot('lid', -2.5 * max(0, wave(u, 2)) ** 4))); f.clip('hit', .3, fn=hit); f.clip('hurt', .3, fn=hit); f.clip('smash', 1.1, fn=smash, events=[(.06, 'open')], floor=None); f.clip('die', 1.1, fn=smash, events=[(.06, 'open')], floor=None); f.hit('all', 'box', (1.02, 1.02, 1.02), (0, .50, 0)); return f


# ================================================================================================ room 05: the lap
@scene
def racegate():
    """The gate of a lap: opening 6 m, made for 20 m/s. idle = asleep, violet; next = this one, gold, arrows run to its middle; hit = you were through; lit = done, green."""
    N, R = 16, 3.22; f = T('racegate', 6.0, 'next hit lit', height=3.4, tex=1024, pen=.020, outline=2.0, open_=.5, light=(-.4, .6, .69), tris=(300, 5200), show=dict(far=22, views=((0, 4), (35, 10), (90, 4), (180, 6)), pose=('next', .2), close=dict(clip='lit', frame=3, yaw=14, pitch=6, zoom=1.2), close2=dict(clip='idle', frame=0, yaw=-30, pitch=10, zoom=1.)))
    f.bone('all', 'root', (0, 0, 0)); A = [k / N * TAU for k in range(N)]; [f.bone(n, 'all', (0, 0, 0)) for n in ('gold', 'green', 'dim')]; [f.bone('b%d' % k, 'all', (np.sin(a) * R, np.cos(a) * R, 0)) for k, a in enumerate(A)]; AR = [(k + .5) / 4 * TAU for k in range(4)]; [f.bone('c%d%d' % (k, j), 'all', (np.sin(a) * (R - .42 - .30 * j), np.cos(a) * (R - .42 - .30 * j), 0)) for k, a in enumerate(AR) for j in range(2)]
    arc = lambda r, th, k, n, z=0., sq=1.: same([pipe([(np.sin(b) * r, np.cos(b) * r, z) for b in np.linspace(a - .004, a + TAU / 8 + .005, 5)], th, k, n, cap='flat', up=(0, 0, 1), flat=sq) for a in A[::2]])                          # noqa: E731
    f.add('hoop', arc(R, .150, 7, 6), 'hoop', 'all', dens=.8, contact=.5); [f.add(n + '_', arc(R - .175, .062, 4, 5), n, n, dens=.35, contact=0, line=.5) for n in ('gold', 'green', 'dim')]
    WH = lambda pts: (lambda V: {'b%d' % k: (np.argmin(np.stack([np.hypot(V[:, 0] - np.sin(a) * R, V[:, 1] - np.cos(a) * R) for a in A]), 0) == k) * 1. for k in range(N)})      # noqa: E731
    f.add('sock', same([turned([(0, -.20), (.125, -.20), (.140, 0), (.125, .20), (0, .20)], 8, **Z).at((np.sin(a) * R, np.cos(a) * R, 0)) for a in A]), 'steel', 'all', contact=.3, line=.8); f.add('bulb', same([globe((np.sin(a) * R, np.cos(a) * R, 0), (.155, .155, .33), 8, 5) for a in A]), 'bulb', WH(0), contact=0, line=.7)
    chev = [(-.26, -.10), (0, .16), (.26, -.10), (.26, .08), (0, .34), (-.26, .08)]
    f.add('chev', same([plate(chev, .07, .02).at(deg=(0, 0, 180 - np.degrees(a))).at((np.sin(a) * (R - .42 - .30 * j), np.cos(a) * (R - .42 - .30 * j), 0)) for a in AR for j in range(2)]), 'arrow', lambda V: {'c%d%d' % (k, j): (np.argmin(np.stack([np.hypot(V[:, 0] - np.sin(a) * (R - .42 - .30 * i), V[:, 1] - np.cos(a) * (R - .42 - .30 * i)) for a in AR for i in range(2)]), 0) == k * 2 + j) * 1. for k in range(4) for j in range(2)}, contact=0, line=.6)
    fe = lambda k: horn((.42, -.05 + .02 * k, 0), (1.55 - .26 * k, .62 - .34 * k, -.02 * k), .17, (0, .16, 0), 6, 5, .45)                               # noqa: E731
    f.add('wingL', merge(*[fe(k).flip() for k in range(4)]).at((0, R + .22, 0)), 'wing', 'all', contact=.5, line=.8); f.add('wingR', merge(*[fe(k) for k in range(4)]).at((0, R + .22, 0)), 'wing', 'all', contact=.5, line=.8)
    f.add('badge', turned([(0, -.12), (.40, -.12), (.46, -.06), (.46, .06), (.40, .12), (0, .12)], 18, at=(0, R + .20, 0), zones=['face', 'steel', 'steel', 'steel', 'face'], **Z), 'face', 'all', contact=.4)
    f.coat('hoop', '#4a3ae0', shade='#1e1478', hi='#c0b8ff', shine=.15, dots=.6, glow=.2); f.coat('steel', '#e0e6fa', shade='#5a6294', shine=.5); f.coat('bulb', '#fff27a', shade='#ffc83a', hi='#ffffff', **GLOW); f.coat('arrow', '#ffe04a', shade='#ffa82a', hi='#ffffff', **GLOW); f.coat('gold', '#ffd21e', shade='#ffb01e', **GLOW); f.coat('green', '#6aff8a', shade='#30e08a', **GLOW); f.coat('dim', '#9a5af0', shade='#6a3ad0', **{**GLOW, 'glow': .7})
    f.coat('wing', '#fff4ff', shade='#9a7ae0', hi='#ffffff', shine=.1, glow=.3, dots=.6); f.coat('face', '#ff3f7c', shade='#a00f4a', hi='#ffd0dc', shine=.2, glow=.4)

    @f.under
    def pat(t): m = t.at('hoop'); a = np.arctan2(t.P[:, 0], t.P[:, 1]); t.fill(m * (np.mod(a * N / TAU + .5 + np.abs(t.P[:, 2]) * 1.4, 1) < .5), '#ff4fa0')

    @f.over
    def ink(t): [t.decal((0, R + .20, s * .12), (0, 0, s), .74, lambda cv: cv.shape([(q[0], q[1], 1) for q in star((0, 0), 18, 42, 5, 1, jitter=0, deg=90)], '#ffe04a', 5), on='face', depth=.06) for s in (-1, 1)]

    def show_(p, which, b, c):
        for n in ('gold', 'green', 'dim'): z = 1. if n == which else R / (R - .175); p.size(n, z, z, 1)                          # the others hide inside the hoop
        [p.size('b%d' % k, *([b(k)] * 3)) for k in range(N)]
        for k, a in enumerate(AR):
            for j in range(2): z, go = c(j); p.size('c%d%d' % (k, j), max(z, .001)); p.move('c%d%d' % (k, j), -np.sin(a) * go, -np.cos(a) * go, 0)
    f.clip('idle', 2.4, loop=True, fn=lambda p, t, u: (show_(p, 'dim', lambda k: .62, lambda j: (.12, -.42 - .30 * j)), p.rot('all', 0, 0, .8 * wave(u))))
    f.clip('next', 1.0, loop=True, fn=lambda p, t, u: (show_(p, 'gold', lambda k: 1.0 + .45 * max(0, wave(u, 1, -k / N * 4)), lambda j: (.75 + .45 * max(0, wave(u, 2, -.18 * j)), .30 * (.5 + .5 * wave(u, 2, -.18 * j)))), p.size('all', 1 + .012 * wave(u, 2))))
    f.clip('hit', .7, fn=lambda p, t, u: (show_(p, 'green', lambda k: key(t, (0, 1), (.10, 2.1, 'out'), (.5, 1.)), lambda j: (1.15 - 1.03 * ramp(t, 0, .22), -(.42 + .30 * j) * ramp(t, 0, .22))), p.size('all', *(1 + V3(1, 1, 0) * key(t, (0, 0), (.10, .09, 'out'), (.32, -.03), (.55, 0)))), p.rot('all', 0, 0, 9 * np.sin(t * 20) * np.exp(-t * 6) * (1 - ramp(t, .5, .7)))), events=[(.02, 'open')])
    f.clip('lit', 2.0, loop=True, fn=lambda p, t, u: (show_(p, 'green', lambda k: .9 + .12 * wave(u, 1, k / N), lambda j: (.12, -.42 - .30 * j)),)); return f


@scene
def roadie_drone():
    """ROADIE has wings, too, more or less: the crew's delivery drone, the radio on two straps below it, a scarf for the speed. Origin in the middle. fly = nose down; talk; win; lose."""
    f = T('roadie_drone', 1.2, 'fly talk win lose', height=1.1, tex=1024, pen=.0052, outline=1.1, light=(-.42, .62, .66), tris=(300, 7000), open_=.7, show=dict(far=9, views=((0, 6), (35, 14), (90, 4), (180, 10)), pose=('talk', .1), close=dict(yaw=18, pitch=8, zoom=1.3), close2=dict(clip='fly', frame=6, yaw=205, pitch=16, zoom=1.1), strip=(200, 12)))
    f.bone('all', 'root', (0, 0, 0)); f.bone('hull', 'all', (0, .22, 0)); Y = .24; RT = [(s * .44, z * .40) for s in (-1, 1) for z in (-1, 1)]; [f.bone('rot%d' % k, 'hull', (x, Y + .105, z)) for k, (x, z) in enumerate(RT)]; f.bone('swing', 'hull', (0, Y - .06, .02)); f.bone('radio', 'swing', (0, -.12, .02)); f.bone('mouth', 'radio', (0, -.255, .115)); f.bone('jaw', 'mouth', (0, -.255, .115)); f.bone('ant', 'radio', (.10, -.02, .0)); f.bone('scarf', 'hull', (0, Y + .02, -.24)); f.bone('scarf1', 'scarf', (0, Y + .01, -.42)); f.bone('scarf2', 'scarf1', (0, Y, -.60)); f.bone('scarf3', 'scarf2', (0, Y - .01, -.76))
    M = Sculpt(res=.010, zone='hull', bone='hull'); M.add(ell((0, Y, .02), (.205, .098, .285))).add(ell((0, Y + .055, .10), (.120, .080, .130)), .03, 'glass'); f.sculpt('hull', M, tris=640, weights='hull', contact=.4); f.add('fin', plate([(-.13, 0), (.10, 0), (-.06, .15), (-.15, .17)], .026, .008, at=(0, Y + .070, -.15), deg=(0, -90, 0)), 'trim', 'hull', contact=.5)
    f.add('arms', same([pipe([(x * .22, Y, z * .30), (x * .62, Y + .015, z * .66), (x, Y + .02, z)], .030, 6, 4) for x, z in RT]), 'steel', 'hull', contact=.4, dens=.8) if False else [f.add('arm%d' % k, pipe([(x * .24, Y, z * .36), (x * .62, Y + .015, z * .68), (x, Y + .02, z)], .030, 6, 4), 'steel', 'hull', contact=.4, dens=.6) for k, (x, z) in enumerate(RT)]
    f.add('guard', same([ring((x, Y + .085, z), .172, .020, 18, 5) for x, z in RT]), 'trim', 'hull', contact=.3, line=.8); f.add('motor', same([turned([(0, .0), (.040, 0), (.044, .02), (.036, .078), (.014, .086), (0, .092)], 9, at=(x, Y + .008, z)) for x, z in RT]), 'dark', 'hull', contact=.3, line=.7); f.add('spokes', same([pipe([(x - .165, Y + .074, z), (x + .165, Y + .074, z)], .010, 4, 2, cap='flat') for x, z in RT]), 'trim', 'hull', line=.5, dens=.5)
    f.add('blades', same([plate([(-.150, -.012), (-.05, -.026), (0, -.012), (.05, -.026), (.150, -.012), (.150, .014), (.05, .018), (0, .012), (-.05, .018), (-.150, .014)], .010, .002).at(deg=(90, 0, 0)).at((x, Y + .112, z)) for x, z in RT]), 'blade', lambda V: {'rot%d' % k: (np.argmin(np.stack([np.hypot(V[:, 0] - x, V[:, 2] - z) for x, z in RT]), 0) == k) * 1. for k in range(4)}, contact=0, line=.6)
    f.add('tail', same([globe((s * .085, Y + .012, -.252), (.036, .030, .022), 9, 6) for s in (-1, 1)]), 'red', 'hull', contact=.3); f.add('nose', same([globe((s * .100, Y - .012, .275), (.040, .036, .030), 9, 6) for s in (-1, 1)]), 'lamp', 'hull', contact=.3)
    f.add('straps', same([pipe([(s * .115, Y - .055, .02), (s * .135, .06, .02), (s * .128, -.10, .02)], .014, 5, 5, flat=.45, up=(0, 0, 1)) for s in (-1, 1)]), 'strap', Chain(['swing', 'radio'], (0, -.12, .02)), contact=.3, line=.7)
    c = V3(0, -.225, .02); f.add('case', rounded((.330, .300, .180), .036, at=tuple(c), taper=1.04), 'case', 'radio', dens=1.1); f.add('bump', [rounded((.362, .078, .208), .024, at=(0, -.405, .02)), rounded((.366, .070, .208), .024, at=(0, -.070, .02))], 'rubber', 'radio', contact=.5)
    f.add('hole', turned([(0, .0), (.118, .0), (.118, .012), (0, .012)], 20, scale=(1, 1, .56)).at(deg=(90, 0, 0)).at((0, -.298, .102)), 'throat', 'mouth', contact=.2, line=.5); w = lambda a0, a1, n: [(np.cos(a) * .122, -.298 + np.sin(a) * .070, .118) for a in np.linspace(a0, a1, n)]      # noqa: E731
    f.add('lipU', pipe(w(0, np.pi, 9), .0165, 7, 14), 'lip', 'mouth', contact=.4); f.add('lipD', pipe(w(0, -np.pi, 9), .0170, 7, 14), 'lip', 'jaw', contact=.4)
    f.add('teethU', teeth([(-.105, -.275, .118), (-.05, -.245, .122), (0, -.237, .124), (.05, -.245, .122), (.105, -.275, .118)], 7, [.036, .052, .042, .052, .036], (0, -1, .15), .014, jitter=.15, shrink=0), 'bone', 'mouth', contact=.15, line=.7); f.add('teethD', teeth([(-.088, -.336, .118), (0, -.360, .122), (.088, -.336, .118)], 5, [.032, .042, .032], (0, 1, .15), .0135, jitter=.15, shrink=0, skip=(3,)), 'bone', 'jaw', contact=.15, line=.7)
    f.eye('eyeL', (-.066, -.140, .108), .058, 'radio', deg=(-4, -6, 0), flat=.62, iris='#22c4f0', pupil=.38, irisr=.62, white='#fffbe8', lid='#ff8a1f', lidopen=26, lidtilt=-16, glow=.5, veins=4, dens=1.3); clean(f, 'eyeL'); f.deepen(1.12, 'lidL')
    f.add('ant', pipe([(.100, -.045, .0), (.106, .03, -.004), (.118, .115, -.02)], [.020, .013, .010], 7, 6), 'rubber', 'ant', contact=.4); f.add('antball', globe((.120, .130, -.022), .028, 10, 7), 'red', 'ant', contact=.2)
    fl = lambda u, v: np.stack([(v - .5) * (.115 + .07 * u) * (1 - 0 * u), Y + .015 + .020 * np.sin(u * 7) + .012 * (v - .5), -.23 - .66 * u], 1)                       # noqa: E731
    f.add('scarf', solid(sheet(fl, 12, 2, .012, zones=('scarf', 'scarf'))), 'scarf', Chain(['scarf', 'scarf1', 'scarf2', 'scarf3'], (0, Y, -.90)), wobble=.5, contact=0, line=.8, dens=.8)
    f.coat('hull', '#22c8c8', shade='#1a4a9a', hi='#d0fff4', shine=.35); f.coat('glass', '#3a2a90', shade='#160a4a', hi='#c8c0ff', shine=.7); f.coat('trim', '#ffd21e', shade='#c8601a', hi='#fffac0', shine=.3); f.coat('steel', '#c8d0f0', shade='#4a4a90', shine=.4); f.coat('dark', '#3a2070', shade='#180a3a', hi='#8a7ad8', shine=.2); f.coat('blade', '#ff4f8c', shade='#8a1060', hi='#ffd0dc', glow=.4); f.coat('red', '#ff3a2a', shade='#a00f3a', hi='#ffe0c0', shine=.4, glow=.8, ao=.1); f.coat('lamp', '#fff6b0', shade='#ffd04a', **GLOW); f.coat('scarf', '#ff3f7c', shade='#8a1060', hi='#ffd0dc', glow=.15); f.coat('strap', '#8a4a2a', shade='#3e1a2a', hi='#e8a870')
    f.coat('case', '#ffb01f', shade='#c8481c', hi='#fff0a0', shine=.06, scuff=.6); f.coat('rubber', '#4a3090', shade='#1e1050', hi='#a890f0', shine=.10); f.coat('throat', '#6a0a40', shade='#2a0420', light=0); f.coat('lip', '#ff3f7c', shade='#a00f4a', hi='#ffd0dc', shine=.4); f.coat('bone', '#fffbe8', shade='#e6b46a', shine=.4)

    @f.under
    def pat(t): P = t.P; h = t.at('hull'); t.fill(h * t.edge(np.abs(np.abs(P[:, 0]) - .075 - .02 * np.sin(P[:, 2] * 9)) - .024) * (P[:, 1] > Y - .03), '#fff4d8'); t.fill(t.at('throat') * t.bands(np.hypot(P[:, 0], (P[:, 1] + .298) / .56), .028, .4), '#a81a5a'); t.fill(t.at('scarf') * t.bands(P[:, 2], .17, .30), '#ffe04a')

    @f.over
    def ink(t): [t.stroke([(s * .016, -.098, .115), (s * .062, -.060, .120), (s * .128, -.070, .105)], .0095, on=('case', 'rubber'), depth=.05, taper=(.1, .4)) for s in (-1, 1)]

    def spin(p, u, n): [p.rot('rot%d' % k, 0, 360 * u * n * (1 if k in (0, 3) else -1) + 35 * k, 0) for k in range(4)]

    def cloth(p, u, up, amp, n=2): [p.rot(b, up * (1 if k else 1.) + amp * wave(u, n, -.16 * k), 9 * wave(u, n, .1 - .16 * k), 0) for k, b in enumerate(('scarf', 'scarf1', 'scarf2', 'scarf3'))]

    def lids(p, u, x=0): [p.rot('lid' + q, x + 62 * bump(u, .60, .68)) for q in 'LR']

    def idle(p, t, u): spin(p, u, 14); p.move('all', y=.035 * wave(u, 1)); p.rot('hull', 2 * wave(u, 1, .2), 0, 3 * wave(u, 1, .1)); p.rot('swing', 5 * wave(u, 1, -.1), 0, -6 * wave(u, 1, -.05)); p.rot('radio', 4 * wave(u, 1, -.2), 0, -4 * wave(u, 1, -.15)); cloth(p, u, -20, 7, 1); p.move('jaw', y=.012); lids(p, u, 8); p.rot('ant', 6 * wave(u, 2), 0, 6 * wave(u, 1))

    def fly(p, t, u): spin(p, u, 8); p.move('all', y=.02 * wave(u, 2)); p.rot('hull', 20 + 2 * wave(u, 2, .2), 0, 5 * wave(u, 1)); p.rot('swing', 12 + 4 * wave(u, 2, -.1), 0, -5 * wave(u, 1, -.1)); p.rot('radio', -14 + 3 * wave(u, 2, -.2)); cloth(p, u, -6, 13, 2); p.move('jaw', y=-.016 - .01 * wave(u, 4)); lids(p, u, 0); p.rot('ant', -24 + 6 * wave(u, 4))

    def talk(p, t, u): idle(p, t, u); o = max(0., .55 * abs(np.sin(TAU * u * 3)) + .45 * abs(np.sin(TAU * u * 5 + .6))) * (1 - .8 * bump(u, .86, 1.0)); p.move('jaw', y=-.012 - .036 * o, z=.006 * o); p.size('mouth', 1 + .10 * (1 - o), 1 + .10 * o, 1); p.squash('radio', 1 + .03 * wave(u, 6)); p.rot('radio', 0, 8 * wave(u, 1), 5 * wave(u, 2))

    def win(p, t, u): spin(p, u, 14); k = ramp(u, .08, .70); p.rot('all', -360 * k if False else 0, 0, 360 * k); p.move('all', y=.30 * bump(u, .05, .8)); p.rot('hull', 6 * wave(u, 3), 0, 0); p.rot('swing', 14 * wave(u, 3, .2)); cloth(p, u, -16, 16, 3); p.move('jaw', y=-.050); p.size('mouth', 1.12, 1.2, 1); [p.rot('lid' + q, -14) for q in 'LR']; p.rot('ant', 20 * wave(u, 6))

    def lose(p, t, u): spin(p, u, 9); p.move('all', y=-.10 + .02 * wave(u, 1)); p.rot('hull', 10, 0, 6 * wave(u, 1)); p.rot('swing', -4, 0, -8 * wave(u, 1, -.1)); p.rot('radio', 16, 7 * wave(u, 2), 0); cloth(p, u, -52, 4, 1); p.move('jaw', y=.014); [p.rot('lid' + q, 40) for q in 'LR']; p.rot('ant', 46, 0, 8 * wave(u, 1))
    f.clip('idle', 2.4, loop=True, fn=idle); f.clip('fly', 1.2, loop=True, fn=fly); f.clip('talk', 1.6, loop=True, fn=talk); f.clip('win', 1.6, loop=True, fn=win); f.clip('lose', 2.4, loop=True, fn=lose); f.point('mouth', 'mouth', (0, 0, .06)); f.point('tail', 'hull', (0, 0, -.30)); return f


# ================================================================================================ room 10: the button that ends the evening
@scene
def buttonstand():
    """A stand that knows what is going to land on its head. Top 1.02 m, round, 46 cm: the button goes on it. idle: lamps run up; hit: squashed."""
    f = T('buttonstand', 1.02, 'hit', height=1.02, pen=.0050, light=(-.35, .55, .76), outline=1.1, tris=(300, 4200), show=dict(far=4, close=dict(yaw=14, pitch=16, zoom=1.2), close2=dict(clip='hit', frame=2, yaw=-30, pitch=24, zoom=1.2))); f.bone('all', 'root', (0, 0, 0)); f.bone('col', 'all', (0, .12, 0)); f.bone('top', 'col', (0, .84, 0)); AL = (np.pi / 2, -np.pi / 2, np.pi); LP = [(np.sin(a) * .147, .30 + .11 * k, np.cos(a) * .147) for k in range(5) for a in AL]; [f.bone('l%d' % i, 'col', q) for i, q in enumerate(LP)]
    f.add('foot', turned([(0, 0), (.300, 0), (.320, .025), (.315, .070), (.250, .110), (.185, .130), (0, .135)], 24, zones=['dark', 'dark', 'haz', 'steel', 'steel', 'steel']), 'steel', 'all', contact=.4); f.add('col', turned([(0, .11), (.165, .11), (.150, .20), (.138, .45), (.142, .70), (.165, .82), (0, .83)], 20), 'body', 'col', contact=.4)
    f.add('top', turned([(0, .80), (.150, .80), (.200, .845), (.245, .885), (.262, .910), (.262, .985), (.245, 1.005), (.185, 1.020), (0, 1.020)], 28, zones=['steel', 'steel', 'steel', 'steel', 'haz', 'steel', 'steel', 'plate']), 'steel', 'top', contact=.4)
    f.add('lamps', same([globe(q, (.023, .023, .023), 7, 5) for q in LP]), 'lamp', lambda V: (lambda c: {'l%d' % i: np.full(len(V), 1. * (np.argmin([np.linalg.norm(c - q) for q in np.array(LP)]) == i)) for i in range(15)})(V.mean(0)), line=.5, contact=.4)
    f.add('cable', pipe([(0, .06, -.28), (.05, .025, -.42), (-.06, .02, -.56), (.02, .02, -.72)], .020, 6, 9), 'dark', 'all', contact=.4)
    f.coat('body', '#4a38c8', shade='#1a1064', hi='#b8a8ff', shine=.15); f.coat('steel', '#c8d0f0', shade='#4a4a90', shine=.5); f.coat('haz', '#ffd21e', shade='#c8601a', hi='#fffac0', shine=.15); f.coat('plate', '#ffd21e', shade='#c8601a', shine=.1); f.coat('dark', '#2a1450', shade='#0e0428', hi='#7a5ad0'); f.coat('lamp', '#ff6a4a', shade='#ff2a24', hi='#ffe0c0', **{**GLOW, 'shine': .4})

    @f.under
    def pat(t): P = t.P; a = np.arctan2(P[:, 0], P[:, 2]); t.fill(t.at('haz') * (np.mod(a / TAU * 14 + P[:, 1] * 7, 1) < .5), '#2a1450'); r = np.hypot(P[:, 0], P[:, 2]); t.fill(t.at('plate') * (np.mod(a / TAU * 8, 1) < .5) * (r > .12), '#ff8a1f')

    @f.over
    def ink(t):
        def brace_(cv):                                                                                                           # eyes shut, teeth together
            for s in (-1, 1): cv.brush([(s * 10, 13), (s * 24, 20), (s * 38, 24)], 5.4); cv.brush([(s * 10, 13), (s * 24, 11), (s * 37, 5)], 5.4); cv.brush([(s * 8, 28), (s * 26, 36), (s * 40, 38)], 6.5, taper=(.1, .3))
            cv.shape([(-27, -10, 1), (0, -6), (27, -10, 1), (24, -30, 1), (0, -27), (-24, -30, 1)], '#fffbe8', 4); cv.brush([(-25, -20), (0, -16.5), (25, -20)], 3); [cv.brush([(x, -8), (x * .95, -28)], 2.6) for x in (-14, 0, 14)]
        t.decal((0, .52, .14), (0, 0, 1), .285, brace_, on='body', depth=.13, bend=.2); t.stroke([(.112, .60, .09), (.118, .555, .085)], .016, '#8ae0ff', on='body', depth=.05)

    def lamps(p, k): [p.size('l%d' % i, k(i // 3)) for i in range(15)]
    f.clip('idle', 1.2, loop=True, fn=lambda p, t, u: (lamps(p, lambda q: .75 + .75 * max(0, wave(u, 1, -q / 5.)) ** 2), p.squash('col', 1 + .006 * wave(u, 2))))
    f.clip('hit', .5, fn=lambda p, t, u: (lamps(p, lambda q: 1.5), (lambda h: (p.squash('col', 1 - .16 * h), p.rot('col', 3 * h)))(key(t, (0, 0), (.07, 1, 'out'), (.22, -.35), (.36, .12), (.5, 0)))), events=[(.03, 'open')]); f.point('top', 'top', (0, 1.02, 0), model=True); return f


@scene
def redbutton():
    """THE button, 38 cm, looks up. Origin at its foot: put it on the stand (mark buttontop). idle: it wants to; hurt, press (= die): down it goes and stays down."""
    f = T('redbutton', .38, 'hurt press die', tex=512, height=.22, pen=.0036, light=(-.4, .72, .56), outline=.9, tris=(300, 2200), show=dict(far=3, close=dict(yaw=20, pitch=30, zoom=1.1), close2=dict(clip='press', frame=6, yaw=-20, pitch=26, zoom=1.1))); f.bone('all', 'root', (0, 0, 0)); f.bone('dome', 'all', (0, .06, 0)); f.bone('glow', 'dome', (0, .15, 0))
    f.add('base', turned([(0, 0), (.185, 0), (.190, .012), (.186, .046), (.168, .060), (.156, .052), (0, .052)], 26), 'gold', 'all', contact=.4); f.add('dome', turned([(0, .040), (.146, .040), (.150, .060), (.150, .105), (.138, .148), (.100, .185), (.050, .203), (0, .207)], 24, edge=99), 'hot', 'dome', contact=.3); f.add('stud', same([globe((np.sin(a) * .176, .055, np.cos(a) * .176), (.013, .011, .013), 7, 4) for a in np.arange(8) / 8 * TAU]), 'steel', 'all', line=.5, contact=.3)
    f.coat('hot', '#ff2a24', **{**HOT, 'glow': 1., 'shine': .5}); f.coat('gold', '#ffcc2a', shade='#b8501c', hi='#fffac0', shine=.5); f.coat('steel', '#dfe8fa', shade='#5a6294', shine=.6)

    @f.over
    def ink(t): t.stroke([(-.10, .165, .055), (-.055, .180, .085), (.0, .182, .098)], .016, '#ffd8c0', on='hot', depth=.05); t.stroke([(.040, .180, .090), (.052, .177, .087)], .014, '#ffd8c0', on='hot', depth=.05)
    down = lambda t: key(t, (0, 0), (.05, 1.15, 'out'), (.12, .92), (.20, 1))                                                                  # noqa: E731
    f.clip('idle', .9, loop=True, fn=lambda p, t, u: (p.size('dome', 1 + .04 * wave(u), 1 + .10 * wave(u), 1 + .04 * wave(u)),)); f.clip('hurt', .22, fn=lambda p, t, u: p.size('dome', 1 + .10 * bump(u, 0, 1), 1 - .45 * bump(u, 0, 1), 1 + .10 * bump(u, 0, 1)))
    for n in ('press', 'die'): f.clip(n, .6, fn=lambda p, t, u: (p.size('dome', 1 + .05 * down(t), 1 - .55 * down(t), 1 + .05 * down(t)), p.squash('all', 1 - .10 * bump(t, .02, .25))), events=[(.05, 'strike')])
    f.hit('all', 'sphere', .24, (0, .10, 0), 'weak'); return f


if __name__ == '__main__':
    if sys.argv[1] == 'all': [IT[n]().main() for n in (sys.argv[2:] and [a for a in sys.argv[2:] if a in IT] or list(IT))]
    elif sys.argv[1] == 'pictures':
        for n in ('l0_pit', 'l0_circuit', 'l0_records'): Image.fromarray((np.clip(pics._draw(n, PICW, PICH, PX, '#ffffff'), 0, 1) * 255).astype(np.uint8)).save(os.path.join(sys.argv[2], n + '.png'))
    else: main()
