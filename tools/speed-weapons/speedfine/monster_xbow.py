"""VULTURE (xbow): dinner is served. The old bird's bald red head looks over the front, the wings are red with black fingers, and the stock is his checkered
napkin with plate, fork and knife. What is left of yesterday's guest runs along the body. Red, black, bone, a yellow beak."""
import numpy as np
from .monster_kit import path, ellipse, horn, ribbon, resample, normals, shaggy
from .monster_paint import rule
from .monster_shared_C import ramp, glow, dot, panel, both, line, outline, eye, along, feather

ID, LABEL = 'vulture', 'VULTURE'
INK, GROUND = '#0d0a10', '#17131d'
RED, RED_D, RED_L, SKN, SKN_D, BLK, BLK_L, BONE, BONE_D, YEL, YEL_D = '#f0222e', '#8c0a22', '#ff8f80', '#ff5a4e', '#b01a2c', '#17131d', '#5a4a6a', '#fff2dc', '#d9a05c', '#ffc81e', '#e8790c'
PPM, TOP_X, PHOTO_HIDE = 6, 400.0, ('xbow#5',)

QUIET = [rule('black', slot=1), rule('black', slot=0, z=(-345, -46), y=(-135, -60), face='top'), rule(RED, slot=1, z=(28, 85), y=(-56, 3)), rule('dark', slot=1, z=(150, 290), y=(8, 32)), rule('dark', slot=1, z=(480, 690)), rule(RED, slot=1, z=(685, 720)), rule('dark', slot=1, z=(40, 430), y=(34, 47)), rule('grip', slot=0, z=(-45, 30), y=(-130, -1)),
         rule('black', slot=2, z=(-90, 185), y=(78, 135)), rule(RED, slot=2, z=(-90, -70), y=(78, 135)), rule(RED, slot=2, z=(62, 134), y=(78, 135)), rule('black', slot=2, x=(74, 400), y=(-30, 66), z=(330, 590), face='bottom'), rule(RED, slot=2, x=(74, 400), y=(20, 66), z=(396, 590), face='front'), rule(RED, slot=2, x=(30, 74), y=(50, 66), z=(470, 590), face='front'), rule(RED, slot=2, x=(74, 160), y=(20, 66), z=(470, 590), face='side'), rule(RED, slot=2, x=(160, 260), y=(20, 66), z=(436, 590), face='side'), rule(RED, slot=2, x=(260, 400), y=(20, 66), z=(398, 590), face='side'),
         rule(BONE, slot=3), rule(RED, slot=3, z=(50, 122), y=(48, 58)), rule(RED, slot=4), rule('dark', slot=(5, 6))]
WEAR = [((0, 70, -200), 45, .6), ((0, -90, -300), 50, .8), ((0, 0, 380), 50, .6), ((0, 40, -300), 40, .8)]
Z_LEAD = ([0, 35, 100, 160, 220, 280, 330, 360], [516, 514, 502, 484, 464, 440, 414, 396])
Z_TAIL = ([0, 22, 70, 100, 140, 180, 220, 260, 290, 320, 345, 360], [436, 434, 404, 396, 384, 370, 355, 343, 336, 344, 356, 364])


def cloth(cv, u0, u1, v0, v1, step=17.0, o=0.0):
    """Checkered tablecloth: red and bone, the way it is woven (a halftone where one thread is red)."""
    M = panel(cv, u0, u1, v0, v1, BONE)
    with cv.inside(M):
        for i, u in enumerate(np.arange(u0, u1, step)):
            for j, v in enumerate(np.arange(v0 + o, v1, step)):
                if (i + j) % 2 == 0: cv.put(cv.rect(u, u + step, v, v + step), RED)
    return M


MAT = (-266, -130)


def mat(cv, v0, v1):
    """A black runner over the napkin: bone on black reads from across the room."""
    cv.put(cv.rect(*MAT, v0, v1), BLK)
    for u in MAT: line(cv, [(u, v0), (u, v1)], 8.5); line(cv, [(u, v0), (u, v1)], 5.0, BONE)


def dinner(cv):
    """Plate with what is left of a small bull, fork and knife."""
    mat(cv, 0, 116); c = np.array([-198.0, 45.0]); cv.shape(ellipse(c, 24.5, 18.5), '#ffffff', 2.6, tone='#c8b8c8', R=10, smooth=False); outline(cv, ellipse(c, 18.5, 13), 1.4)
    with cv.at(c + (0, .5), .92, 0):
        for g in both(cv): cv.shape(horn((7, 6), (20, 13), 7, -4), BONE, 1.7, tone=BONE_D, R=3, smooth=False)
        cv.shape([(-9, 3), (-8, 9), (0, 11), (8, 9), (9, 3), (5, -3), (4.5, -11), (0, -13), (-4.5, -11), (-5, -3)], BONE, 2.0, tone=BONE_D, R=6)
        for g in both(cv): dot(cv, (4.4, 3.4), 2.9, 3.4, -15); dot(cv, (1.6, -9), 1.0, 1.7)
    f = -241; cv.shape([(f - 4, 25, 1), (f + 4, 25, 1), (f + 2.6, 42), (f + 9, 48), (f + 9, 64, 1), (f + 5, 64, 1), (f + 4.4, 52, 1), (f + 2.2, 52, 1), (f + 2.0, 64, 1), (f - 2.0, 64, 1), (f - 2.2, 52, 1), (f - 4.4, 52, 1), (f - 5, 64, 1), (f - 9, 64, 1), (f - 9, 48), (f - 2.6, 42)], BONE, 1.4, tone=BONE_D, R=4)
    k = -155; cv.shape([(k - 4, 25, 1), (k + 4, 25, 1), (k + 4, 41, 1), (k + 10, 43, 1), (k + 9.5, 56), (k + 3, 66, 1), (k - 4, 66, 1), (k - 4, 41, 1)], BONE, 1.4, tone=BONE_D, R=4); cv.brush([(k - 5, 41.5), (k + 11, 42.5)], 2.0, taper=(0, 0))


def guest(cv, seed):
    """Yesterday: a clean spine along the body, ribs hanging from the back half."""
    M = panel(cv, -112, 322, -20, 80, BLK); cv.screen(M, ramp(4, .55, 26, .0, 'v'), RED_D, 2.8)
    for i, z in enumerate(np.arange(12, 140, 17.0)): L = 20 - abs(i - 3) * 2.0; cv.shape(horn((z, 24), (z - 9, 24 - L), 8, -3), BONE, 1.8, tone=BONE_D, R=3, smooth=False)
    cv.vertebrae([(-70, 24), (0, 25), (90, 25), (200, 18), (318, 17)], [8.5, 9, 9, 8, 7], 20, BONE, BONE_D, 1.7)


def head(cv, seed):
    M = panel(cv, 318, 640, -40, 140, RED, RED_D, ramp(4, .8, 34, .0, 'v'))
    # forend: small feathers, black with red tips
    with cv.inside(M):
        cv.put(cv.rect(318, 452, -40, 140), BLK)
        for r, y in enumerate((44, 30, 16, 2)):
            for z in np.arange(452 - (r % 2) * 13, 316, -26.0): feather(cv, (z + 16, y + 7), (z - 20, y - 8), 19, BLK, None, 1, 1.7, tip=RED, tip_at=.62, shaft=False)
        # bald skin
        S = cv.put(cv.rect(474, 640, -40, 140), SKN); cv.screen(S, ramp(0, .85, 30, .05, 'v'), SKN_D, 2.6)
        for p in ([(500, 50), (508, 40), (506, 28)], [(512, 14), (524, 8), (540, 8)], [(506, 8), (520, 0), (538, 0)], [(556, 40), (566, 36), (574, 30)]): cv.brush(p, 1.6, taper=(.2, .5))
        # beak
        B = cv.put(cv.mask(path([(552, 30, 1), (572, 34), (600, 34), (620, 10), (600, -10, 1), (584, 8), (560, 12), (540, 4, 1)], True)), YEL); cv.screen(B, ramp(6, .8, 28, .0, 'v'), YEL_D, 2.6); cv.brush([(552, 30), (549, 20), (540, 4)], 2.6, taper=(0, 0)); cv.brush([(540, 10), (562, 13), (580, 10), (592, 0)], 1.8, taper=(0, .4)); dot(cv, (570, 25), 3.6, 2.0, -15)
        # eye: sits on the sculpted one
        cv.shape(ellipse((533, 28), 16.5, 15), RED_D, 2.0, tone=INK, R=6, smooth=False); eye(cv, (533, 28), 11.5, 11, 0, ball=YEL, shade=YEL_D, iris='#ffffff', iris_d=YEL, r=.62, look=(1.5, 0), pupil='dot', line=2.4, lid=SKN_D, lid_y=(.72, .10), seed=seed)
        # ruff: a fat collar of white down
        R = cv.shape(shaggy([(452, 70), (464, 84), (484, 70), (494, 44), (494, 14), (482, -14), (462, -22), (446, -8), (440, 24), (444, 52)], 10, 11, .3, seed), BONE, 2.8, tone=BONE_D, R=14, smooth=False, feather=5); cv.fur(R, 200, 14, 1.3, 11, seed=seed, density=.8, curl=.3)


def scene(cv, seed):
    guest(cv, seed); head(cv, seed); cloth(cv, -345, -108, 14, 116, 17.0, 0.0)
    # hem of the napkin
    E = cv.shape([(-112, 0, 1), (-112, 116, 1), (-92, 116, 1), (-99, 96), (-90, 78), (-99, 60), (-90, 44), (-99, 28), (-92, 12), (-97, 0, 1)], RED, 2.6, tone=RED_D, R=8); dinner(cv)
    # the lower strut and the butt: black, one bone tied to it
    B = panel(cv, -350, -30, -140, 14, BLK); cv.screen(B, .22, RED_D, 3.0); q = path([(-272, -78), (-200, -92), (-120, -102), (-60, -98)]); cv.rib(q, 8, BONE, BONE_D, 2.4)
    for e, d in ((q[0], 1), (q[-1], -1)): [cv.shape(ellipse(e + (-3 * d, o), 8, 7), BONE, 2.2, tone=BONE_D, R=6, smooth=False) for o in (6, -6)]
    cv.put(cv.mask(ellipse(q[0] + (4, 0), 8, 6)), BONE); cv.put(cv.mask(ellipse(q[-1] - (4, 0), 8, 6)), BONE)


def right(cv): scene(cv, 3)


def left(cv): scene(cv, 8)


def wing(cv, s, seed):
    """One wing from above in three clear bands: red arm, a bone row, black fingers with red ends."""
    lead = lambda x: np.interp(x, *Z_LEAD) + 8; tail_ = lambda x: np.interp(x, *Z_TAIL) - 12                                                                 # noqa: E731
    at = lambda x, f: np.stack([lead(x) + (tail_(x) - lead(x)) * f, s * x], 1); X = np.linspace(8, 358, 260); N = 11                                            # noqa: E731
    scal = lambda f, b, n: np.vstack([at(X, -.05 + 0 * X), at(X, f + b * np.abs(np.sin(np.pi * n * (X - 8) / 350)))[::-1]])                                   # noqa: E731
    W = cv.put(cv.mask(np.vstack([at(X, 0 * X), at(X, 1 + 0 * X)[::-1]])), RED)
    with cv.inside(W):
        cv.shape(scal(.72, .10, N), BLK, 2.4, smooth=False)
        for i in range(N + 1): x = 8 + 350 * i / N; cv.brush(at(np.full(5, x), np.linspace(.4, 1.02, 5)), 2.6, taper=(0, 0), smooth=False)
        for i in range(N): x = 8 + 350 * (i + .42) / N; cv.brush(at(np.full(5, x), np.linspace(.54, .70, 5)), 1.6, BLK_L, taper=(.3, .4), smooth=False)
        cv.shape(scal(.40, .08, N), BONE, 2.4, smooth=False); cv.shape(scal(.24, .07, N), RED, 2.4, tone=RED_D, R=6, smooth=False)


def top(cv):
    """The shooter's side: napkin, spine, wings, bald head."""
    cloth(cv, -345, -108, -34, 34, 17.0, 0.0); mat(cv, -40, 40); cv.put(cv.rect(-108, 330, -40, 40), BLK)
    for s in (1, -1): wing(cv, s, 3)
    cv.put(cv.rect(318, 432, -30, 30), BLK); R = cv.shape(shaggy([(438, -44), (430, 0), (438, 44), (478, 52), (510, 36), (516, 0), (510, -36), (478, -52)], 9, 11, .3, 4), BONE, 2.6, tone=BONE_D, R=16, smooth=False); cv.fur(R, 190, 16, 1.4, 11, seed=4, density=.8, curl=.3)
    S = cv.put(cv.mask(path([(506, -40), (500, 0), (506, 40), (540, 66), (640, 60, 1), (640, -60, 1), (540, -66)], True)), SKN); cv.screen(S, lambda u, v: np.clip((np.abs(v) - 14) / 50, 0, .6) + 0 * u, SKN_D, 2.6)
    for z in (520, 532, 544): cv.brush([(z, -20), (z + 5, 0), (z, 20)], 1.7, taper=(.3, .3))
    for a, b in (((530, 5), (506, 14)), ((536, -3), (512, -9)), ((526, 0), (500, 2))): cv.brush([a, ((a[0] + b[0]) / 2, a[1] + 4), b], 1.5, taper=(.05, .8))
    B = cv.put(cv.mask(path([(562, -30, 1), (566, 0), (562, 30, 1), (640, 30, 1), (640, -30, 1)], True)), YEL); cv.brush([(562, -30), (566, 0), (562, 30)], 2.4, taper=(0, 0))
