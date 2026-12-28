"""JACKALOPE (hyper2): too much coffee. The face with the buck teeth sits in the middle of the gun and the ears run away in both directions: one along the
barrel, one along the stock. Antlers go up into the top box. The magazine is his carrot. Lavender, yellow, carrot orange, pink."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals, shaggy
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, both, line, outline, eye, along

ID, LABEL = 'jackalope', 'JACKALOPE'
INK, GROUND = '#120a24', '#ffcf1f'
LAV, LAV_D, LAV_L, YEL, YEL_D, YEL_L, ORA, ORA_D, ORA_L, PNK, PNK_D, BONE, BONE_D, GRN, GRN_D = '#b592ff', '#5b35c4', '#efe6ff', '#ffcf1f', '#f28a0c', '#fff3a0', '#ff7414', '#c23407', '#ffc07a', '#ff74ab', '#c2246e', '#fff4e0', '#d9a57a', '#2fbf5a', '#0b6b3c'

QUIET = [rule('black', slot=1, z=(-50, 170), y=(-60, -14.5)), rule('black', slot=1, z=(-50, 22.5), y=(-15, 20)), rule('black', slot=1, y=(97.2, 104.5)), rule('dark', slot=1, z=(-76, -62)), rule('dark', slot=1, z=(224, 249), y=(10, 105)), rule('dark', slot=1, z=(430, 482)), rule('dark', slot=1, z=(482, 560)), rule(YEL, slot=1, z=(486, 492.5), x=(10, 40)), rule(YEL, slot=1, z=(521, 527), x=(8, 40)),
         rule('dark', slot=1, z=(60, 68.5), y=(104, 160)), rule('dark', slot=1, z=(119.5, 128), y=(104, 160)), rule('dark', slot=1, z=(68, 120), y=(104, 160)), rule('bright', slot=1, z=(249, 430)), rule('bright', slot=1, z=(-62, 0), y=(46, 84)), rule('bright', slot=1, z=(190, 224), y=(40, 80)), rule('black', slot=1, z=(-240, -76)), rule('bright', slot=1, z=(-275, -205), y=(-25, 36)),
         rule('grip', slot=2, z=(-50, 25), y=(-125, -12)), rule(PNK, slot=2, z=(245, 430)), rule('bright', slot=4), rule(YEL, slot=4, x=('s', -70, -29))]
WEAR = [((0, 100, -250), 45, .7), ((0, -45, -255), 45, .8), ((0, -138, 120), 50, .9), ((0, 95, 225), 40, .6), ((0, 20, -60), 35, .5)]


def ear(cv, pts, w, seed, inner=True):
    """A very long ear along a path, wide in the middle, with a pink inside and hair at the root."""
    p = path(pts); n = len(p); t = np.linspace(0, 1, n); ww = np.interp(t, np.linspace(0, 1, len(w)), w); k = max(1, n - 1); e = p[-1]; E = cv.shape(ribbon(p, ww), LAV, 3.4, tone=LAV_D, R=float(max(w)) * .8, depth=.6, smooth=False, drop=(INK, 2, -5))
    with cv.inside(E):
        if inner: q = p[int(.10 * n):int(.95 * n)]; I = cv.shape(ribbon(q, ww[int(.10 * n):int(.95 * n)] * .56), PNK, 2.2, tone=PNK_D, R=float(max(w)) * .4, smooth=False)
        cv.brush(p + normals(p) * (ww * .80)[:, None], [.8, 2.6, 1.0], LAV_L, taper=(.2, .3), smooth=False)
    return p


def ground(cv, seed):
    M = panel(cv, -110, 460, 16, 190, YEL, YEL_D, ramp(30, .55, 80, .05, 'v')); cv.rays((52, 60), 110, 420, 40, 1.3, YEL_D, seed=seed, jitter=.6)
    T = cv.rect(-110, 245, 104, 190); B = cv.rect(-300, -100, 20, 120); cv.put(B, YEL); cv.screen(B, ramp(38, .7, 74, .05, 'v'), YEL_D, 2.8)
    cv.put(cv.rect(-300, -236, -80, 120), YEL); cv.screen(cv.rect(-300, -236, -80, 120), ramp(-40, .7, 60, .05, 'v'), YEL_D, 2.8); line(cv, [(-236, 30), (-236, 130)], 2.4)
    # for the shooter: the ear of the stock carries its pink stripe over the top
    S = cv.put(cv.rect(-234, -100, 88, 130), LAV); cv.brush([(-234, 88), (-100, 88)], 1.5, taper=(0, 0), smooth=False); cv.fur(S, 184, 20, 1.5, 12, LAV_D, seed=seed, density=.8, curl=.12); cv.fur(S, 184, 16, 1.2, 14, LAV_L, seed=seed + 1, density=.6, curl=.12)


def antler(cv, pts, tines, w, seed=0):
    for a, b, wd, k in tines: cv.shape(horn(a, b, wd, k), BONE, 2.6, tone=BONE_D, R=wd * .4, smooth=False)
    p = path(pts); A = cv.shape(ribbon(p, np.interp(np.linspace(0, 1, len(p)), [0, .7, 1], [w, w * .75, w * .15])), BONE, 2.8, tone=BONE_D, R=w * .8, smooth=False)
    with cv.inside(A): [cv.brush([p[int(f * len(p))] + (-w * .5, 0), p[min(len(p) - 1, int((f + .12) * len(p)))] + (w * .1, 0)], 1.2, BONE_D, taper=(.2, .6)) for f in (.15, .35, .55)]


def face(cv, right_side):
    c = (52, 56)
    out = [(-24, 66), (-14, 86), (16, 97), (52, 100), (88, 97), (118, 86), (128, 66), (120, 40), (98, 22), (74, 10), (52, 6), (30, 10), (6, 22), (-16, 40)]
    H = cv.shape(shaggy(out, 8, 14, .35, 5, where=lambda u, v, nu, nv: 0. if nv > .55 else 1.), LAV, 3.4, tone=LAV_D, R=30, depth=.52, smooth=False, feather=7, drop=(INK, 0, -5))
    with cv.inside(H): [cv.stripe(a, b, 2.4, k) for a, b, k in (((-20, 52), (-4, 50), 2), ((-17, 40), (0, 42), 2), ((124, 52), (108, 50), -2), ((120, 40), (104, 42), -2))]
    # wild eyes, one bigger than the other
    big, small = ((22, 66), (83, 67)); r0, r1 = (24, 18.5) if right_side else (19, 24)
    for q, r, d in ((big, r0, (4, -2)), (small, r1, (-5, 3))): cv.shape(ellipse(q, r + 5.5, r + 4.5), LAV_D, 2.2, smooth=False); eye(cv, q, r, r * .98, 0, ball='#ffffff', shade='#d9c8ff', iris=YEL, iris_d=YEL_D, r=.52, look=d, pupil='pin', line=3.0, veins=11, vein=PNK_D, seed=int(q[0])); cv.brush([(q[0] - r * .9, q[1] - r * 1.05), (q[0], q[1] - r * 1.38), (q[0] + r * .9, q[1] - r * 1.05)], 2.0, taper=(.3, .4))
    cv.stripe((47, 98), (50, 80), 2.4, 0); cv.stripe((58, 98), (55, 82), 2.4, 0)
    # mouth and the teeth that made him famous: over the edge, down to the trigger guard
    m = path([(18, 30, 1), (52, 33), (86, 30, 1), (80, 6), (52, -4), (24, 6)], True); outline(cv, m, 3.0); cv.put(cv.mask(m), '#4a0a2c')
    cv.put(cv.rect(18, 80, -14.4, 21), INK)
    for x0, x1, y in ((30, 51, -11.5), (53, 74, -9)): T = cv.shape([(x0, 34, 1), (x1, 34, 1), (x1 + .5, y + 4), (x1 - 3, y), (x0 + 3, y), (x0 - .5, y + 4)], BONE, 2.6, tone=BONE_D, R=8, depth=.45, hi='#ffffff')
    cv.shape([(62, -16, 1), (66, -3, 1), (71, -8, 1), (75, 1, 1), (82, -16, 1)], INK, .8, smooth=False)
    # muzzle and nose
    for g in (-1, 1):
        cv.shape(ellipse((52 + g * 16.5, 35), 20.5, 13.5, g * 8), LAV_L, 2.8, tone=LAV, R=10, smooth=False)
        for x, y in ((14, 38), (20, 32), (25, 38)): dot(cv, (52 + g * x, y), 1.5)
        for a, b, d in (((34, 40), (92, 52), 4), ((35, 35), (96, 34), 3), ((33, 30), (88, 17), 2)): cv.brush([(52 + g * a[0], a[1]), (52 + g * (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + d), (52 + g * b[0], b[1])], 1.7, taper=(.05, .8))
    cv.shape([(40, 50), (46, 55), (52, 54), (58, 55), (64, 50), (58, 43), (52, 39), (46, 43)], PNK, 2.6, tone=PNK_D, R=7, hi='#ffffff'); cv.brush([(52, 39), (52, 28)], 2.4, taper=(0, .1))


def carrot(cv, seed):
    """The magazine: his. The paw on the magazine well says so."""
    M = panel(cv, 80, 162, -160, -33, YEL, YEL_D, ramp(-60, .05, -135, .7, 'v')); C = cv.shape([(88, -20, 1), (152, -20, 1), (151, -50), (144, -84), (134, -112), (122, -131), (112, -128), (103, -108), (95, -78), (89, -48)], ORA, 3.2, tone=ORA_D, R=22, depth=.6, hi=ORA_L, drop=(INK, 3, -4))
    with cv.inside(C):
        for a, b, w in (((86, -48), (110, -51), 2.4), ((154, -62), (128, -66), 2.4), ((90, -78), (108, -81), 2.2), ((148, -92), (128, -95), 2.2), ((98, -106), (113, -108), 1.8)): cv.brush([a, ((a[0] + b[0]) / 2, a[1] - 4), b], w, taper=(.05, .6))
        # a bite, with the marks of two teeth
        B = cv.union(cv.mask(ellipse((152, -44), 11)), cv.mask(ellipse((156, -58), 10))) if seed % 2 else cv.union(cv.mask(ellipse((88, -62), 10)), cv.mask(ellipse((85, -76), 10)))
    cv.put(cv.mask(ellipse((151, -112) if seed % 2 else (94, -122), 4)), ORA); W = cv.rect(76, 165, -36, 21); cv.put(W, LAV); cv.screen(W, ramp(-10, .6, 22, .1, 'v'), LAV_D, 2.8)
    with cv.inside(W):
        for x, w in ((96, 21), (119, 23), (143, 21)): F = cv.shape([(x - w * .5, 6), (x - w * .52, -20), (x - w * .3, -31), (x + w * .3, -31), (x + w * .52, -20), (x + w * .5, 6), (x, 14)], LAV, 2.6, tone=LAV_D, R=9, hi=LAV_L); cv.shape(horn((x, -24), (x + 1, -40), 9, 0), INK, 1.0, smooth=False)


def scene(cv, seed, right_side):
    ground(cv, seed)
    # the antler in the box
    for q, e, w in (((78, 108), (71, 136), 11), ((92, 118), (88, 156), 12), ((106, 128), (104, 158), 10)): cv.shape(horn(q, e, w, 2), BONE, 2.8, tone=BONE_D, R=w * .4, smooth=False)
    p = path([(66, 96), (82, 113), (102, 123), (114, 138), (122, 164)]); cv.shape(ribbon(p, [8.5, 7.5, 6.5, 5, 3]), BONE, 2.8, tone=BONE_D, R=7, smooth=False); [cv.put(cv.mask(ellipse(q, 5, 4)), BONE) for q in ((79, 110), (92, 118.5), (105, 126))]
    ear(cv, [(98, 58), (138, 42), (184, 36), (226, 42), (262, 45), (340, 48), (400, 52), (450, 56)], [9, 13, 16, 18, 21, 22, 15, 1], seed); ear(cv, [(6, 56), (-34, 48), (-66, 50), (-160, 60), (-262, 60)], [9, 14, 17, 19, 10], seed + 1)
    # and the pair on his head, swept out over the ears
    for beam, tines in (([(84, 86), (120, 85), (160, 83), (200, 85), (240, 92)], (((118, 85), (132, 108), 11), ((150, 83), (168, 112), 12), ((184, 84), (204, 110), 11))), ([(20, 86), (-10, 85), (-40, 85), (-72, 92)], (((-4, 85), (-14, 110), 11), ((-32, 85), (-46, 110), 11)))):
        for q, e, w in tines: cv.shape(horn(q, e, w, 1.5 if e[0] > q[0] else -1.5), BONE, 2.6, tone=BONE_D, R=w * .4, smooth=False)
        cv.shape(ribbon(path(beam), [7, 6.2, 5.5, 3.5]), BONE, 2.8, tone=BONE_D, R=6, smooth=False); [cv.put(cv.mask(ellipse((q[0] + (1 if e[0] > q[0] else -1) * 1.2, q[1] + 1.6), 4.4, 3.8)), BONE) for q, e, w in tines]
    face(cv, right_side); carrot(cv, seed)


def right(cv): scene(cv, 3, True)


def left(cv): scene(cv, 8, False)
