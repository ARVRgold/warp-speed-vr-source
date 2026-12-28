"""SCHOOL OF ROCK, floor 5: forty small fish that are one big bully. One bone per fish; the clips are the shapes (ball, fist, shark, thumbs down).
Every fish has two upper sides: roll it over and the silver coward becomes a pink rocker with sunglasses. Fish 0 is the golden one: scared, never rolls over, always in the open."""
from _f5 import *                                                                                                                 # noqa: F401,F403
from foekit import Mesh, solid, same
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro

f = Foe('school', 'SCHOOL OF ROCK', 'Forty fish, one opinion: yours is wrong.', floor=FLOOR, size=3., radius=1.1, height=2.2, tex=1024, pen=.0062, accent='#ff4a9a', stats=dict(hp=420, speed=2.8, dps=22), pitch=5.2, outline=1., ground=False)
def EU(seq, a): a = np.asarray(a, float); return Ro.from_euler(seq, a[:, None] if len(seq) == 1 and a.ndim == 1 else a, degrees=True)       # noqa: E302,E704


N = 39; rnd = np.random.default_rng(11); f.bone('root', None, (0, 0, 0)); f.bone('all', 'root', (0, 0, 0)); Z3 = V3(0, 0, 1)

# ---- the ball they swim in: everyone on his own circle round the vertical axis
S_ = sphere_points(N, .4); LAT = np.arcsin(S_[:, 1]) * .93; AZ = np.arctan2(S_[:, 0], S_[:, 2]); RAD = rnd.uniform(.86, 1.12, N); SC = rnd.uniform(.92, 1.22, N)


def ball_(u, R=1., tilt=.16, dive=0.):
    a = AZ + TAU * u; r = RAD * R * np.cos(LAT); P = np.stack([r * np.sin(a), RAD * R * .90 * np.sin(LAT), r * np.cos(a)], 1); F = np.stack([np.cos(a), tilt * np.sin(a * 2) + dive, -np.sin(a)], 1); return P, F


def frames(F, up=None, side=1.):
    """Rotations with the nose along F. up: wished back direction; side -1 turns the sunglasses to the top."""
    F = F / np.linalg.norm(F, axis=1, keepdims=True); U = np.broadcast_to(V3(0, 1, 0) if up is None else up, F.shape) * side; X = np.cross(U, F); X /= np.maximum(np.linalg.norm(X, axis=1, keepdims=True), 1e-6); return Ro.from_matrix(np.stack([X, np.cross(F, X), F], 2))


P0, F0 = ball_(0.); BIND = np.vstack([[(0, .02, .10)], P0])
for k in range(N + 1): f.bone('f%d' % k, 'all', BIND[k])


def fish(c, s):
    prof = [(.170, .058, .040), (.045, .100, .056), (-.095, .060, .034), (-.170, .022, .013)]; A = np.radians((90, 30, -30, -90, -150, 150)); V = [(0, 0, .235)]; Fc = []
    for z, hy, hx in prof: V += [(hx * np.cos(a), hy * np.sin(a), z) for a in A]
    V.append((0, 0, -.185)); n = 6
    for i in range(n): Fc.append((0, 1 + i, 1 + (i + 1) % n)); Fc.append((25, 19 + (i + 1) % n, 19 + i))
    for r in range(3):
        for i in range(n): a, b, d, e = 1 + r * n + i, 1 + r * n + (i + 1) % n, 1 + (r + 1) * n + (i + 1) % n, 1 + (r + 1) * n + i; Fc += [(a, d, b), (a, e, d)]
    body = Mesh(np.array(V, float), np.array(Fc)); body = body if np.einsum('ij,ij->i', np.cross(body.V[body.F[:, 0]], body.V[body.F[:, 1]]), body.V[body.F[:, 2]]).sum() > 0 else Mesh(body.V, body.F[:, ::-1])

    def fin(a, b, tip, w):                                                                                                        # a thin pyramid on the line a-b
        q = np.array([a, b, tip, np.add(np.mean([a, a, b, tip], 0), (w, 0, 0)), np.add(np.mean([a, a, b, tip], 0), (-w, 0, 0))], float); T_ = np.array([(0, 3, 2), (3, 1, 2), (1, 4, 2), (4, 0, 2), (0, 1, 3), (1, 0, 4)]); v = np.einsum('ij,ij->i', np.cross(q[T_[:, 0]], q[T_[:, 1]]), q[T_[:, 2]]).sum(); return Mesh(q, T_ if v > 0 else T_[:, ::-1])
    fins = [fin((0, s_ * .014, -.145), (0, -s_ * .003, -.200), (0, s_ * .130, -.300), .012).zoned('fin') for s_ in (1, -1)] + [fin((0, s_ * .085, .080), (0, s_ * .060, -.080), (0, s_ * .175, -.075), .010).zoned('fin') for s_ in (1, -1)]
    sh = pipe([(-.062, -.036, .062), (-.055, -.040, .150), (0, -.036, .222), (.055, -.040, .150), (.062, -.036, .062)], [.010, .030, .018, .030, .010], 4, 5, flat=.62, up=(0, 1, 0)).zoned('lens')
    return merge(body.zoned('fish'), *fins, sh).at(c, scale=s)


SHOAL = same([fish(c, s) for c, s in zip(BIND[1:], SC)]); TREE = cKDTree(SHOAL.V); EACH = len(SHOAL.V) // N; own = lambda V: (lambda w: {'f%d' % (k + 1): (w == k) * 1. for k in range(N)})(TREE.query(V)[1] // EACH)       # noqa: E731   the nearest corner knows its fish
f.add('fish', SHOAL, 'fish', own, contact=0, dens=1.5, line=.75)
f.add('gold', fish(BIND[0], 1.55), 'gold', 'f0', contact=0, dens=1.3, line=.8); g_ = f.get('gold').mesh; g_.zone = ['gold' if z == 'fish' else ('gfin' if z == 'fin' else 'lens') for z in g_.zone]
f.add('crown', turned([(0, 0), (.044, 0), (.050, .030), (.062, .072), (.040, .050), (0, .040)], 8, at=(0, .02 + .130, .20), deg=(14, 0, 0), shape=lambda a, y: 1 + (.0 if y < .06 else .12) * np.cos(a * 4)), 'crown', 'f0', contact=.3)
K = dict(ao=0, grime=0, scuff=0, crease=.4)
f.coat('fish', '#a8ecff', shade='#3a6ae8', hi='#ffffff', glow=.42, shine=.5, dots=.6, solid=.3, **K); f.coat('fin', '#ff9a2a', shade='#e0402a', hi='#fff0a0', glow=.5, shine=0, **K); f.coat('lens', '#120c22', shade='#06040c', hi='#5a7aff', glow=.2, shine=.5, light=.8, **K); f.coat('gold', '#ffd21a', shade='#ff8a1a', hi='#ffffd0', glow=.95, shine=.6, dots=.6, solid=.1, **K); f.coat('gfin', '#fff2a0', shade='#ffb02a', glow=1, **K); f.coat('crown', '#ff3f6a', shade='#a01050', hi='#ffc8d8', glow=.6, shine=.5, **K)


@f.under
def two(t):
    CC = BIND; s = np.r_[1.55, SC]; k = np.argmin(np.stack([np.linalg.norm(t.P - c, axis=1) / q for c, q in zip(CC, s)]), 0); q = (t.P - CC[k]) / s[k][:, None]; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; m = t.at('fish'); e = .004
    t.fill(m * t.edge((np.abs(np.mod(z * 22 + np.abs(y) * 9, 1) - .5) - .16) * .03) * (y > .02) * (z < .06), '#5aa8ff'); t.fill(m * t.edge(y + .004 + .012 * np.sin(z * 40)), '#ff3f8f'); t.fill(m * t.edge(y + .030 + .012 * np.sin(z * 40)) * (z < .05), '#ff8a2a'); t.fill(m * t.line(y + .002 + .012 * np.sin(z * 40), .0035), '#fff6d0')
    for zone, c1 in (('fish', '#ffffff'), ('gold', '#ffffff')):
        w = t.at(zone); d = np.hypot(z - .128, y - .040); t.fill(w * t.edge(d - .030), INK); t.fill(w * t.edge(d - .025), c1); t.fill(w * t.edge(np.hypot(z - .134, y - .040) - .0125), INK)
    g = t.at('gold'); t.fill(g * t.edge((np.abs(np.mod(z * 20 + np.abs(y) * 9, 1) - .5) - .14) * .03) * (z < .06), '#ff9a1a')
    n = t.at('lens'); t.fill(n * t.edge(np.abs(z * .9 + y - .085) - .008), '#ffffff'); t.fill(n * t.edge(np.abs(y + .012) - .0035), '#ffe45a')


# ================================================================================================ shapes: strokes of fish. Seen from the front (+Z) every fish shows its flat side
def stroke(pts, n, closed=False):
    q = np.asarray(pts, float); q = np.vstack([q, q[:1]]) if closed else q; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at = (np.arange(n) + .5) / n * s[-1]; h = min(.18, s[-1] / n * .4); get = lambda a: np.stack([np.interp(a % s[-1] if closed else np.clip(a, 0, s[-1]), s, q[:, i]) for i in range(3)], 1)      # noqa: E731
    return get(at), get(at + h) - get(at - h)


def shape(*parts):
    P = np.vstack([p for p, _ in parts]); F = np.vstack([d for _, d in parts]); assert len(P) == N, len(P); F = F / np.linalg.norm(F, axis=1, keepdims=True); X = Z3 - F * (F @ Z3)[:, None]; X /= np.linalg.norm(X, axis=1, keepdims=True); U = np.cross(F, X); X = np.where((U[:, 1:2] + .3 * U[:, 0:1]) > 0, -X, X); U = np.cross(F, X)       # backs (the silver side) down, sunglasses up
    return P, Ro.from_matrix(np.stack([X, U, F], 2))


kz = lambda y: .62 - 1.3 * (y - .36) ** 2                                                                                         # noqa: E731   knuckles bulge
FING = [stroke([(x + s_ * .125, h + y, kz(y)) for s_, y in ((-1, -.06), (-1, .36), (-1, .74), (0, .86), (1, .74), (1, .36), (1, -.06), (0, -.16))], 6, True) for x, h in ((-1.02, -.04), (-.34, .10), (.34, .08), (1.02, -.10))]
FIST = shape(*FING, stroke([(-1.22, -.52, .5), (-.6, -.36, .74), (.2, -.36, .80), (.62, -.52, .74), (.50, -.76, .66), (-.2, -.80, .70), (-.9, -.80, .56)], 9, True), stroke([(.95, -.42, .1), (.90, -1.0, -.3), (.80, -1.35, -.5)], 2), stroke([(-.95, -1.0, .1), (-.92, -1.35, -.4)], 1), stroke([(-.72, -1.18, -.1), (0, -1.24, .0), (.66, -1.18, -.1)], 3))
half = [(.0, 1.02, .30), (.58, .80, .22), (.98, .25, .0), (1.0, -.35, -.05), (.62, -.92, .1), (0, -1.14, .25)]; HEAD = half + [(-x, y, z) for x, y, z in half[-2:0:-1]]
one = lambda a, b: stroke([a, b], 1)                                                                                              # noqa: E731
UPT = [one((x, .36, .50), (x * .94, -.10, .52)) for x in (-.56, -.28, 0, .28, .56)]; LOT = [one((x, -.84, .45), (x * .94, -.42, .50)) for x in (-.42, -.14, .14, .42)]
SHARK = shape(stroke(HEAD, 14, True), stroke([(-.34, 1.10, -.1), (.04, 1.45, -.4), (.20, 1.78, -.6)], 2), stroke([(.20, 1.72, -.6), (.24, 1.40, -.4), (.40, 1.08, -.1)], 2), one((-.72, .74, .42), (-.24, .50, .55)), one((.72, .74, .42), (.24, .50, .55)), *UPT, *LOT, stroke([(-.80, .30, .36), (-.40, .47, .46), (.40, .47, .46), (.80, .30, .36)], 3), stroke([(1.05, -.40, -.1), (1.75, -.85, -.4)], 2), stroke([(-1.05, -.40, -.1), (-1.75, -.85, -.4)], 2), stroke([(-.62, -.88, .36), (.62, -.88, .36)], 2), one((-.45, .92, .3), (.0, .98, .4)))
JAW = np.r_[np.zeros(14), np.ones(4), np.ones(2), np.ones(5), -np.ones(4), np.ones(3), np.zeros(4), -np.ones(2), np.ones(1)]; JAW[:14] = np.clip(SHARK[0][:14, 1] / .9, -1, 1)
ROW4 = [stroke([(-.55, y, .35), (.45, y, .50), (.90, y - .02, .35)], 4) for y in (.60, .34, .08, -.18)]
DOWN = shape(*ROW4, stroke([(-.60, .86, .2), (.85, .84, .25)], 3), stroke([(-.86, .80, .2), (-.98, .30, .25), (-.86, -.24, .2)], 3), stroke([(-1.32, -.20, .1), (-1.34, .36, .1), (-1.32, .86, .1)], 3), stroke([(-1.62, .90, .0), (-1.64, .30, .0), (-1.62, -.24, .0)], 3), stroke([(-.62, -.42, .45), (-.62, -1.0, .5), (-.52, -1.52, .5)], 4), stroke([(-.06, -.44, .45), (-.08, -1.0, .5), (-.20, -1.52, .5)], 4), stroke([(-.34, -.50, .5), (-.34, -1.68, .5)], 3))


def match(sh):
    """Who goes where: the shortest ways for all together."""
    P, R = sh; _, j = linear_sum_assignment(np.linalg.norm(P0[:, None] - P[None], axis=2)); return P[j], R[j], j


FP, FR, _ = match(FIST); SP, SR, sj = match(SHARK); SJ = JAW[sj]; DP, DR, _ = match(DOWN); OUT = P0 / np.linalg.norm(P0, axis=1, keepdims=True); LATE = rnd.random(N); BIG = 1.42; G0 = V3(0, .02, .10)


def put(p, P, R, gold=G0, gyaw=0., groll=0., wig=9., u=0., beats=4, gs=1., big=1., z=0.):
    """Sets all forty. wig: how far they wag while swimming on the spot."""
    M = (R * EU('y', [wig * np.sin(TAU * (u * beats + LATE[k])) for k in range(N)])).as_matrix()
    big = np.broadcast_to(big, N); p.move('all', 0, 0, z)
    for k in range(N): p.move('f%d' % (k + 1), *(P[k] - BIND[k + 1])); p.turn('f%d' % (k + 1), M[k]); p.size('f%d' % (k + 1), 1 + (big[k] - 1) / SC[k] ** 2)
    p.move('f0', *(np.asarray(gold) - BIND[0])); p.turn('f0', EU('yxz', (gyaw + wig * .8 * np.sin(TAU * u * beats), 0, groll)).as_matrix()); p.size('f0', gs)


def mixed(Pa, Ra, Pb, Rb, k, arc=.0):
    k = np.broadcast_to(np.asarray(k, float), N); P = Pa + (Pb - Pa) * k[:, None] + OUT * (arc * np.sin(np.pi * np.clip(k, 0, 1)))[:, None]; return P, Ra * Ro.from_rotvec((Ra.inv() * Rb).as_rotvec() * k[:, None])


def go(t, a, b, late=.25): return np.array([ramp(t, a + late * q * (b - a), b - late * (1 - q) * (b - a)) for q in LATE])
def ballR(u, R=1., side=1., **kw): P, F = ball_(u, R, **kw); return P, frames(F, side=side)                                         # noqa: E302


def idle(p, t, u): P, R = ballR(u); put(p, P * (1 + .05 * wave(u, 2)), R, (.10 * wave(u, 1), .05 + .06 * wave(u, 2), .10 + .10 * wave(u, 1, .25)), 40 * wave(u, 1), 0, 10, u, 8)


f.clip('idle', 4.0, loop=True, fn=idle)


def swim(p, t, u):                                                                                                                # on their way: a corkscrew, longer than wide
    a = np.arctan2(P0[:, 0], P0[:, 1]) + TAU * u; r = np.hypot(P0[:, 0], P0[:, 1]) * .80 + .12; P = np.stack([r * np.sin(a), r * np.cos(a), P0[:, 2] * 1.45 + .10 * np.sin(TAU * (u * 2 + LATE))], 1); F = np.stack([np.cos(a) * .85, -np.sin(a) * .85, np.ones(N)], 1); put(p, P, frames(F), (.06 * wave(u, 1), .05, 1.15 + .10 * wave(u, 2)), 0, 0, 12, u, 8)


f.clip('swim', 3.2, loop=True, fn=swim)


def fist(p, t, u): P, R = ballR(t / 4.); k = go(t, .02, .58); P, R = mixed(P, R, FP, FR, k, .35); put(p, P, R, G0 + (V3(0, .36, .10) - G0) * ramp(t, .1, .5), 0, 0, 10, u, 4, big=1 + (BIG - 1) * k)


f.clip('fist', .7, fn=fist)


def punch(p, t, u):
    z = lambda s: key(s, (0, 0), (.28, -.62, 'out'), (.45, 1.75, 'in'), (.55, 1.80, 'out'), (.9, 0))                              # noqa: E731
    dep = np.clip((.6 - FP[:, 2]) * .045, 0, .06); g = bump(t, .42, .62); P = FP * V3(1 + .14 * g, 1 + .14 * g, 1 - .45 * g) + np.stack([0 * dep, .06 * np.sin(t * 60) * bump(t, .05, .4) + 0 * dep, np.array([z(max(0., t - d)) - z(t) for d in dep])], 1); P[:, :2] *= 1 - .08 * bump(t, .05, .42); put(p, P, FR, V3(0, .36, .10) + (0, 0, z(max(0, t - .06)) - z(t)), 0, 0, 6, u, 5, big=BIG, z=z(t))


f.clip('punch', .9, fn=punch, events=dict(strike=.45))
def jaws(p, t, u): P, R = ballR(t / 4.); k = go(t, .02, .56); o = ramp(t, .4, .7); P, R = mixed(P, R, SP + np.stack([0 * SJ, .10 * SJ * o, 0 * SJ], 1), SR, k, .35); put(p, P, R, G0 + (V3(0, -.20, -.10) - G0) * ramp(t, .1, .5), 0, 0, 10, u, 4, big=1 + (BIG - 1) * k)      # noqa: E302,E704


f.clip('jaws', .7, fn=jaws)


def bite(p, t, u):
    o = key(t, (0, .10), (.30, .46, 'out'), (.45, -.24, 'in'), (.56, -.17, 'out'), (.9, .10)); z = key(t, (0, 0), (.26, -.45, 'out'), (.45, 1.45, 'in'), (.58, 1.45), (.9, 0)); P = SP + np.stack([0 * SJ, o * SJ, .20 * np.abs(SJ) * bump(t, .1, .45)], 1); P[:, 0] *= 1 + .06 * bump(t, .4, .6); put(p, P, SR, (0, -.20, -.15 - z * .1), 0, 0, 6, u, 5, big=BIG, z=z)


f.clip('bite', .9, fn=bite, events=dict(strike=.45))
f.clip('carry', 1.6, loop=True, fn=lambda p, t, u: (lambda PR: put(p, PR[0] * (1.18, .95, 1.18), PR[1], (.55 * np.sin(TAU * u), .3, .55 * np.cos(TAU * u) + .5), 90 * wave(u, 1), 0, 12, u, 6))(ballR(u, 1.15, -1.)))


def scatter(p, t, u):
    P, R = ballR(0.); k = np.array([key(t, (.03 * q, 0), (.34 + .1 * q, 1, 'out'), (.9, 1.12)) for q in LATE]); w = go(t, 0, .16, .3); Q = P + OUT * (1.5 + .9 * LATE)[:, None] * k[:, None]; put(p, Q, mixed(P, R, P, frames(OUT + V3(0, .001, .002)), w)[1], G0 + V3(.1, .2, -.5) * ramp(t, .0, .5), 200 * ramp(t, 0, .25), 0, 16, u, 9)


f.clip('scatter', .9, fn=scatter)
def gather(p, t, u): P, R = ballR(0.); k = go(t, .05, .86); s = P + OUT * (1.5 + .9 * LATE)[:, None] * 1.12; Q, S = mixed(s, frames(-OUT + V3(0, .001, .002)), P, R, np.clip(k * 1.0, 0, 1)); w = go(t, .5, .9); put(p, Q, mixed(P, frames(-OUT + V3(0, .001, .002)), P, R, w)[1], G0 + V3(.1, .2, -.5) * (1 - ramp(t, .3, .9)), 200 * (1 - ramp(t, .5, .8)), 0, 14, u, 7)      # noqa: E302,E704


f.clip('gather', .9, fn=gather)


def shades(p, t, u):                                                                                                              # a wave runs through them from top to bottom: silver up, pink and cool down
    P, F = ball_(t / 4.); order = .5 - P0[:, 1] / 2.2; k = np.array([key(t, (.12 + .5 * o, 0), (.42 + .5 * o, 1.12, 'out'), (.56 + .5 * o, 1.)) for o in order]); R = frames(F) * EU('z', 180 * k); put(p, P * (1 + .10 * bump(t, .1, 1.1)) + (0, .06 * np.sin(t * 16) * ramp(t, .8, 1.), 0), R, (0, .05, .10 + .5 * bump(t, .2, 1.1)), 0, 0, 7, u, 4, 1 + .2 * bump(t, .5, 1.1))


f.clip('shades', 1.2, fn=shades)
f.clip('spawn', 1.0, fn=lambda p, t, u: (lambda k, PR: put(p, *mixed(np.stack([.25 * np.sin(LATE * 40), .25 * np.cos(LATE * 40), -3.2 - 1.2 * LATE], 1), frames(np.tile(Z3, (N, 1)) + V3(0, .001, 0)), PR[0], PR[1], k, .5), (0, .05, .10 - 3.5 * (1 - ramp(t, .1, .8))), 0, 0, 14, u, 8))(go(t, .0, .95, .45), ballR(0.)))
f.clip('hurt', .25, fn=lambda p, t, u: (lambda PR: put(p, PR[0] + OUT * (.42 * hit(u) * (.5 + LATE))[:, None], PR[1] * EU('x', 60 * hit(u) * (LATE - .5)), (0, .05, .10 - .3 * hit(u)), 50 * hit(u), 30 * hit(u), 20, u, 2))(ballR(t / 4.)))
f.clip('stun', 1.6, loop=True, fn=lambda p, t, u: (lambda PR: put(p, PR[0] * (1.1, .8, 1.1) + np.stack([.10 * np.sin(TAU * (u + LATE)), .14 * np.cos(TAU * (u + LATE)), 0 * LATE], 1), PR[1] * EU('zx', np.stack([360 * u * np.where(LATE > .5, 1, -1) + 90 * LATE, 40 * np.sin(TAU * (u + LATE))], 1)), (.12 * wave(u, 1), .05, .3), 40 * wave(u, 1), 30 * wave(u, 1, .3), 5, u, 2))((lambda b: (b[0], frames(b[1])))(ball_(0.))))


def taunt(p, t, u):                                                                                                               # thumbs down, twice for emphasis
    P, R = ballR(t / 4.); k = go(t, .02, .46) * (1 - go(t, 1.10, 1.48)); y = -.22 * (bump(t, .56, .84) + bump(t, .92, 1.16)); a, b = mixed(P, R, DP + (.30, .25 + y, 0), DR, k, .3); put(p, a, b, G0 + (V3(.55, 1.45, .4) - G0) * ramp(t, .1, .5) * (1 - ramp(t, 1.12, 1.46)), 30 * wave(u, 4), 0, 8, u, 6, big=1 + (BIG - 1) * k)


f.clip('taunt', 1.5, fn=taunt)


def die(p, t, u):                                                                                                                 # bottoms up, all but one, who bows and leaves
    P, R = ballR(t / 9.); k = go(t, .0, .8, .6); Q = P + OUT * (.55 * ramp(t, 0, .5) + .25 * u) + np.stack([0 * LATE, (.35 + .5 * LATE) * ramp(t, .4, 1.4), 0 * LATE], 1); put(p, Q, R * EU('zx', np.stack([(80 + 40 * LATE) * k, 70 * bump(t, 0, .5) * (LATE - .5)], 1)), (0, .02 + .1 * bump(t, .3, .9) - 0, .1 + .5 * ramp(t, .2, .8)), 540 * ramp(t, .2, 1.3), 180 * ramp(t, .95, 1.3), 5, u, 3)


f.clip('die', 1.4, fn=die); also(f, move='swim')
f.hit('f0', 'sphere', .32, (0, 0, 0), 'weak')                                                                                      # the body is a ring round the golden fish: from the front (and from behind) the way to it is open
for s_ in (1, -1): f.hit('all', 'box', [1.7, .74, 1.75], (0, .86 * s_, 0)); f.hit('all', 'box', [.74, 2.0, 1.75], (.89 * s_, 0, 0))
f.point('gold', 'f0', (0, 0, 0)); f.point('mouth', 'all', (0, -.2, .5))

if __name__ == '__main__': f.main()
