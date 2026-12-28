"""Helpers of art lane F6 (floor 6, SPACE BAR, an orbital bar). Not a foe. Names every clip, point and bone the brief asks for, so foekit_check refuses art without them.
python foes/_f6.py space <id> [prop] clip:sec[:yaw[:pitch[:zoom[:dx,dy,dz]]]] ...     any moments against the black sky, three to a row (look-space.png)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403
import foekit_need
import numpy as np

FLOOR = 7                                                                                                                         # the number of SPACE BAR in foe.json
N0 = dict(grime=0, scuff=0)
foekit_need.NEED.update(ufo=' | fly beam beamhold spit flip wobble | mouth grab |', cosmonaught=' | walk slide lob laugh crack | mouth handL handR glass |', moonwalker=' | glide spin kick face bow | mouth face |', cometbro=' | fly flex dash bounce puff | mouth head |',
                        masshysteria=' | fly pull pullhold full scream pop | mouth middle | planet1 planet2 planet3 planet4 planet5', rover=' | drive bark aim snatch run fetch sit stagger | mouth eye battery |',
                        ringmaster=' | float whip throw1 throw2 throw3 naked call jump | mouth ring1 ring2 ring3 face handR | ring1 ring2 ring3', supernova=' | float sing flare point vain swell | mouth crown handL handR |',
                        redgiant=' | pull sweep swallow sick burst | mouth eye1 eye2 crown handL handR |', whitedwarf=' | run squeak dodge caught give | mouth echo |')


def quiet(f, *names, ao=.2, glow=None):
    """Eyes, lids and glowing things: no contact ink, little shade."""
    for n in names:
        for q in f.parts:
            if q.name == n: q.contact = 0
        if n in f.coats_:
            f.coats_[n].ao = ao
            if glow is not None: f.coats_[n].glow = glow


def deepen(f, k, *names):                                                                                                           # lids a little larger than the ball, so that a coarse ball does not poke through
    for n in names: p = f.get(n); c = np.asarray(f.sk.head[f.sk.i(n)]); m = p.mesh; p.mesh = Mesh(c + (m.V - c) * k, m.F, m.st, [c + (q - c) * k for q in m.lines], m.zone)


def dirs(P, c): q = P - np.asarray(c, float); r = np.linalg.norm(q, axis=1); return q / np.maximum(r, 1e-9)[:, None], r           # noqa: E731,E302  directions from a middle


def near(P, c, n, seed=1):
    """Distance on a unit ball round c to the nearest of n even places (polka dots, freckles). One dot at a time: small in memory."""
    D = dirs(P, c)[0].astype(np.float32); m = np.full(len(D), -1., np.float32)
    for q in sphere_points(n, seed).astype(np.float32): np.maximum(m, D @ q, out=m)
    return np.sqrt(np.maximum(2 - 2 * m.astype(float), 0))


def craters(t, m, c, R, list_, dark, light=None, ring=.16):
    """Painted craters on a globe: list_ of (direction, radius in m). Dark floor, light lip on the lower right side."""
    for d, r in list_:
        d = np.asarray(d, float) / np.linalg.norm(d); p = np.asarray(c, float) + d * R; q = t.P - p; a = np.linalg.norm(q - d * (q @ d)[:, None], axis=1); on = m * (q @ d > -r * 1.2); w = r * (1 + .10 * np.sin(np.arctan2(q[:, 0], q[:, 1]) * 5 + 9 * d[0]))
        if light is not None: t.fill(on * t.edge(a - w * (1 + ring)), light)
        off = np.linalg.norm(q - d * (q @ d)[:, None] - V3(-.10, .12, 0) * r, axis=1); t.fill(on * t.edge(a - w), dark); t.fill(on * t.edge(a - w) * t.edge(w * .86 - off), dark if light is None else mix(dark, light, .35))


def flame(base, tip, r, bend=(0, 0, 0), n=6, rows=6, flat=.7, up=(0, 0, 1)):
    """One tongue of fire: a horn with a belly."""
    a, b = np.asarray(base, float), np.asarray(tip, float); u = np.linspace(0, 1, rows); q = a + (b - a) * u[:, None] + np.asarray(bend, float) * np.sin(TAU * u * .8)[:, None]; w = r * np.array([.72, 1., .92, .66, .36, .04])[np.clip((u * 5).round().astype(int), 0, 5)]; return pipe(q, w, n, rows, flat=flat, up=up, cap='flat')


def hand5(f, H, k, zone, parent='foreL', n=4, sides=7, rows=7, tris=240, fat=1., nails=None, line=.8, simple=False):
    """A left hand (and its mirror): wrist at H, fingers along +Z, palm down, thumb toward the middle of the body. k = length from wrist to fingertip. n = fingers without thumb (3 or 4). simple: all fingers on finL, ginL.
    Bones handL, idxL, jdxL (pointing finger), finL, ginL (the others), thbL. Everything that is a hand is called hand.., so one can ghost it."""
    H = V3(*H); q = lambda x, y, z: H + V3(x, y, z) * k                                                                           # noqa: E731
    f.bone('handL', parent, H); simple or f.bone('idxL', 'handL', q(.135, 0, .43)); simple or f.bone('jdxL', 'idxL', q(.14, -.012, .66)); f.bone('finL', 'handL', q(-.04, 0, .44)); f.bone('ginL', 'finL', q(-.04, -.012, .68)); f.bone('thbL', 'handL', q(.15, -.02, .14))
    f.bone('handR', parent[:-1] + 'R', H * (-1, 1, 1)); simple or f.bone('idxR', 'handR', q(.135, 0, .43) * (-1, 1, 1)); simple or f.bone('jdxR', 'idxR', q(.14, -.012, .66) * (-1, 1, 1)); f.bone('finR', 'handR', q(-.04, 0, .44) * (-1, 1, 1)); f.bone('ginR', 'finR', q(-.04, -.012, .68) * (-1, 1, 1)); f.bone('thbR', 'handR', q(.15, -.02, .14) * (-1, 1, 1))
    G = Sculpt(res=.024 * k, zone=zone, bone='handL'); G.add(box(q(-.005, 0, .27), (.185 * k, .062 * k * fat, .165 * k), .055 * k)).add(cone(q(0, 0, -.01), q(0, 0, .14), .085 * k * fat, .115 * k * fat), .06 * k).add(ell(q(.10, -.035, .19), (.085 * k, .065 * k, .13 * k)), .05 * k)
    f.sculpt('handpalmL', G, tris=tris, weights='handL', contact=.2, line=line)
    r = .058 * fat * (1.12 if n == 3 else 1.); xs = ((.135, .42, 1.), (.0, .47, 1.04), (-.135, .40, .94)) if n == 3 else ((.140, .41, .98), (.045, .46, 1.02), (-.052, .43, .98), (-.146, .34, .86))
    fl = lambda x, l, w: pipe([q(x * .92, .0, .36), q(x, .008, .43), q(x * 1.04, .004, .43 + l * .5), q(x * 1.08, -.018, .43 + l * .82), q(x * 1.08, -.034, .43 + l)], [r * w * k * z for z in (.95, 1.04, .98, .90, .60)], sides, rows)      # noqa: E731
    f.add('handidxL', fl(*xs[0]), zone, Chain(['handL', 'finL', 'ginL'] if simple else ['handL', 'idxL', 'jdxL'], tuple(q(.15, -.03, .9)), .3), contact=.3, line=line); f.add('handfinL', merge(*[fl(*x) for x in xs[1:]]), zone, Chain(['handL', 'finL', 'ginL'], tuple(q(-.05, -.03, .9)), .3), contact=.3, line=line)
    f.add('handthbL', pipe([q(.09, -.02, .10), q(.20, -.03, .22), q(.285, -.04, .36), q(.31, -.045, .50)], [r * k * z for z in (1., 1.12, 1.02, .66)], sides, rows - 1), zone, 'thbL', contact=.3, line=line); names = ['handpalmL', 'handidxL', 'handfinL', 'handthbL']
    if nails:
        N = [globe(q(x * 1.08, .012, .43 + l * .93), (r * w * k * .74, r * w * k * .44, r * w * k * 1.25), 7, 4, (8, 0, 0)) for x, l, w in xs] if nails == 'round' else [horn(q(x * 1.08, .008, .43 + l * .82), q(x * 1.10, -.030, .43 + l * 1.42), r * w * k * .80, (0, .03 * k, 0), 5, 4, .55) for x, l, w in xs]
        f.add('handnaiL', N[0], 'nail', 'ginL' if simple else 'jdxL', contact=.2, line=.5); f.add('handnalL', same(N[1:]), 'nail', 'ginL', contact=.2, line=.5); names += ['handnaiL', 'handnalL']
        f.add('handnatL', globe(q(.312, -.012, .47), (r * k * .70, r * k * .42, r * k * 1.1), 7, 4) if nails == 'round' else horn(q(.300, -.035, .42), q(.335, -.045, .72), r * k * .85, (0, .03 * k, 0), 5, 4, .55), 'nail', 'thbL', contact=.2, line=.5); names.append('handnatL')
    f.mirror(*names); return [n_ for a in names for n_ in (a, a[:-1] + 'R')]


def curl(p, q, idx=0., fin=None, thumb=0.):
    """0 = straight, 1 = fist. q = 'L' or 'R'."""
    fin = idx if fin is None else fin; s = 1 if q == 'L' else -1; 'idx' + q in p.sk.names and p.rot('idx' + q, 74 * idx) and p.rot('jdx' + q, 92 * idx); p.rot('fin' + q, 78 * fin); p.rot('gin' + q, 96 * fin); p.rot('thb' + q, 26 * thumb, -s * 58 * thumb, 0); return p


def arms(p, L=None, R=None, ml=(0, 0, 0), mr=(0, 0, 0), pl=(-1, -.4, -.5), pr=(1, -.4, -.5)):
    """Hands to places in the room; ml, mr = how the hand is held in the world (degrees or matrix; 0 = fingers ahead, palm down; (-90, 0, 0) = fingers up, palm to the player)."""
    for q, at, m, pole in (('L', L, ml, pl), ('R', R, mr, pr)):
        if at is None: continue
        p.ik('arm' + q, 'fore' + q, 'hand' + q, V3(*at), pole, flat=False); p.face('hand' + q, rot(tuple(m)) if np.ndim(m) == 1 else m)
    return p


def space(id, shots, out='look-space.png', props=False, S=720, far=None):
    import foe_look as fl
    from _f3b import farsight
    farsight(); w = os.path.join(fl.WORK if not props else '/home/you/ashfall/campaign/speed/pit/props', id); f = fl.FoeFile(w); n = len(shots); C = min(3, n); L = fl.Look(C * S, (n + C - 1) // C * S, 4); lo, hi = fl.bounds(f); r = np.linalg.norm(hi - lo) / 2; mid = (lo + hi) / 2
    for i, s in enumerate(shots):
        q = s.split(':'); c, t = q[0], float(q[1]) if len(q) > 1 else 0.; yaw = float(q[2]) if len(q) > 2 else 20; pt = float(q[3]) if len(q) > 3 else 6; z = float(q[4]) if len(q) > 4 else 1.; o = V3(*map(float, q[5].split(','))) if len(q) > 5 else V3(0, 0, 0)
        L.start(fl.eyeat(mid + o, r / np.sin(np.radians(14)) / z, yaw, pt), mid + o, 28, back=(.012, .012, .03), light=(1.05, 1.02, .98), box=(i % C * S, i // C * S, S, S)); L.pr['L'] = tuple(V3(-.75, .55, .35) / np.linalg.norm((-.75, .55, .35))); L.foe(f, c, f.at(c, t))
    im = L.read(); [fl.label(im, (i % C * S + 6, i // C * S + 6), s, 14) for i, s in enumerate(shots)]; im.save(os.path.join(w, out)); L.c.release()


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'space':
    o = sys.argv[3:]; space(sys.argv[2], [x for x in o if x != 'prop'], props='prop' in o)
