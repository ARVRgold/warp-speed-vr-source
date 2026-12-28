"""Helpers of art lane F3b (floor 3, second half, and the final boss). Not a foe.
python foes/_f3b.py room <id> <preview, e.g. 10-a> <clip:sec[,clip:sec..]> [yaw=0] [pitch=4] [dist=4] [fov=40] [skin=b] [light=.9,.8,1]   -> look-room.png: the foe in front of a picture of its room"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                   # noqa: E401,E702
from _f1b import lay, now, curve, short                                                                                           # noqa: F401
from _f2b import *                                                                                                                # noqa: F401,F403
from _f2b import V3, hit, put, lerp, tremble, spare, spin                                                                         # noqa: F401
import numpy as np


def stats(id):
    """hp and speed as lane B3 balanced them, so that an install never undoes the balance."""
    import json; d = json.load(open('/home/you/ashfall/campaign/speed/pit/code/B3-stats.json'))[id]; return dict(hp=d['hp'], speed=float(d['speed']))


ACID, UV, HOT = '#b8ff2e', '#7a4dff', '#ff3f8e'


def vanish(p, *bones):
    """Gone: tiny, at its own root."""
    for b in bones: i = p.sk.i(b); p.c[i] = [0] * 6 + [.001] * 3; p.D[i] = None
    p._w = None; return p


def arc(c, r, a0, a1, n, plane='xy'):
    """n points on part of a circle, degrees, 0 = right (+first axis), 90 = second axis."""
    a = np.radians(np.linspace(a0, a1, n)); q = np.zeros((n, 3)); i, j = 'xyz'.index(plane[0]), 'xyz'.index(plane[1]); q[:, i], q[:, j] = np.cos(a) * r, np.sin(a) * r; return q + np.asarray(c, float)


def holes(t, m, a, b, pitch, r, color, deg=0.):
    """A punched grille: round holes on a hexagonal grid of two coordinates in meters."""
    k = np.radians(deg); u, v = a * np.cos(k) + b * np.sin(k), -a * np.sin(k) + b * np.cos(k); d = np.full(t.n, 9.)
    for s in (0., .5): x = np.mod(u / pitch + s, 1) - .5; y = np.mod(v / (pitch * 1.732) + s, 1) - .5; d = np.minimum(d, np.hypot(x * pitch, y * pitch * 1.732))
    t.fill(np.asarray(m) * t.edge(d - r), color); return d


def pinstripe(t, m, coord, gap, w, color): t.fill(np.asarray(m) * t.edge(np.abs(np.mod(coord / gap + .5, 1) - .5) * gap - w), color)


def farsight():
    """foe_look clips everything beyond 80 m: a 25 m foe is not in its own pictures. Same tool, longer sight."""
    import foe_look, inspect, textwrap
    if getattr(foe_look, 'farsight', False): return foe_look
    foe_look.farsight = True; q = textwrap.dedent(inspect.getsource(foe_look.Look.start)); assert '.05, 80.' in q; d = {}; exec(q.replace('.05, 80.', '.4, 500.'), foe_look.__dict__, d); foe_look.Look.start = d['start']; return foe_look


def roof14(L, y=4., r0=12.9, r1=24., n=40):
    """The roof as a pure black ring: what it hides is cut out of the picture later."""
    t = np.arange(n + 1) * 2 * np.pi / n
    for a, b in zip(t[:-1], t[1:]):
        q = np.array([[r0 * np.sin(a), y, r0 * np.cos(a)], [r1 * np.sin(a), y, r1 * np.cos(a)], [r1 * np.sin(b), y, r1 * np.cos(b)], [r0 * np.sin(b), y, r0 * np.cos(b)]]); L.mesh(q, np.repeat([[0, 1., 0]], 4, 0), np.zeros((4, 2)), np.full((4, 4), (255, 0, 0, 0)), np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]]), L.white, False, 2.)


def skyshots(id, moments, out='look-sky.png', views=((0, -10.6, 21.8, (0, 9.65, 0), 100, '14-a'), (0, 13.7, 31.9, (0, 10.85, 0), 90, '14-c'), (0, 26.5, 52.5, (0, 17.6, 0), 86, '14-e'))):
    """The boss of room 14 as a player sees him: from the stage (21 m), from a perch (35 m), from high up (60 m). One row per moment 'clip:sec'."""
    from PIL import Image
    F = farsight(); W = '/home/you/ashfall/campaign/speed/pit/'; f = F.FoeFile(W + 'foes/' + id); im = Image.new('RGB', (900 * len(views), 506 * len(moments))); L = F.Look(1200, 675); bg = [np.asarray(Image.open(W + 'floors/dead-air/previews/%s.png' % v[5]).convert('RGB').resize((1200, 675))).astype(float) for v in views]
    for r, m in enumerate(moments):
        c, _, s = m.partition(':')
        for k, (yaw, pitch, dist, at, fov, _) in enumerate(views):
            at = np.array(at, float); L.start(F.eyeat(at, dist, yaw, pitch), at, fov, back=(0., 1., 0.), light=(1., .92, 1.08)); L.foe(f, c, f.at(c, float(s or 0))); roof14(L); a = np.asarray(L.read()).astype(float); al = 1. - (((a[..., 1] > 250) & (a[..., 0] < 6) & (a[..., 2] < 6)) | (np.abs(a - (8, 8, 13)).max(-1) < 1.5)); g = np.clip(a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - 90, 0, 165) / 165 * (a[..., 0] < 120); al = al * (1 - g); im.paste(Image.fromarray(np.clip(bg[k] * (1 - al[..., None]) + a * al[..., None], 0, 255).astype(np.uint8)).resize((900, 506), Image.LANCZOS), (900 * k, 506 * r))
    L.c.release(); im.save(W + 'foes/%s/%s' % (id, out)); print(W + 'foes/%s/%s' % (id, out))


def room(id, shot, moments, yaw=0., pitch=4., dist=4., fov=40., skin='', light=(1., .95, 1.05), at=None, out='look-room.png'):
    from PIL import Image
    import foe_look
    W = '/home/you/ashfall/campaign/speed/pit/'; f = foe_look.FoeFile(W + 'foes/' + id); bg = Image.open(W + 'floors/dead-air/previews/%s.png' % shot).convert('RGB').resize((1200, 675)); w = max(1, min(2, len(moments))); rows = -(-len(moments) // w); im = Image.new('RGB', (1200 * w, 675 * rows)); key = (.0, 1., .0)
    for k, m in enumerate(moments):
        c, _, s = m.partition(':'); lo, hi = foe_look.bounds(f, ['idle']); mid = np.array(at if at is not None else (0, (lo[1] + hi[1]) / 2, 0), float); L = foe_look.Look(1200, 675); L.start(foe_look.eyeat(mid, dist, yaw, pitch), mid, fov, back=key, light=light); L.foe(f, c, f.at(c, float(s or 0)), letter=skin); a = np.asarray(L.read()).astype(float); L.c.release()
        g = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2])) / 255., 0, 1); solid_ = (a[..., 1] > 250) & (a[..., 0] < 6) & (a[..., 2] < 6); al = np.where(solid_, 0., 1.); from scipy.ndimage import gaussian_filter, binary_erosion; al = np.minimum(al, gaussian_filter(binary_erosion(al > .5).astype(float), .7) * 1.0); b = np.asarray(bg).astype(float); q = b * (1 - al[..., None]) + a * al[..., None]; del g; im.paste(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)), (1200 * (k % w), 675 * (k // w)))
    im.save(W + 'foes/%s/%s' % (id, out)); print(W + 'foes/%s/%s' % (id, out))


def cast(out, shot, items, yaw=0., pitch=4., dist=6., fov=40., light=(1., .95, 1.05), at=(0, 1, 0)):
    """Several foes in one picture of a room. items = (id, letter, clip, seconds, x, z, yaw)."""
    from PIL import Image
    import foe_look
    W = '/home/you/ashfall/campaign/speed/pit/'; bg = np.asarray(Image.open(W + 'floors/dead-air/previews/%s.png' % shot).convert('RGB').resize((1600, 900))).astype(float); mid = np.array(at, float); L = foe_look.Look(1600, 900); L.start(foe_look.eyeat(mid, dist, yaw, pitch), mid, fov, back=(0., 1., 0.), light=light); files = {}
    for id, l, c, s, x, z, y in items: g = files.setdefault(id, foe_look.FoeFile(W + 'foes/' + id)); L.foe(g, c, g.at(c, float(s)), pos=(x, 0, z), yaw=y, letter=l)
    a = np.asarray(L.read()).astype(float); L.c.release(); al = 1. - ((a[..., 1] > 250) & (a[..., 0] < 6) & (a[..., 2] < 6)); Image.fromarray(np.clip(bg * (1 - al[..., None]) + a * al[..., None], 0, 255).astype(np.uint8)).save(W + 'foes/' + out); print(W + 'foes/' + out)


class Puppet:
    """A two-legged body as a list of numbers, so that a clip is a table of poses. All places are in the space of the root: he can turn and fall as a whole.
    base: ry, hip (move), hr br hd (turns), LH RH (wrists), le re (elbows point there), lw rw (hands; with hands='root' their attitude in the space of the root), LF RF (ankles), lf rf (feet), and whatever else before/after need.
    wrist: name of the bone at the wrist when a helper sits between forearm and hand (sleeves that stretch hang on it).
    before(p, g, to, Ro) may change g (a hand on a shield); after(p, g, to, Ro) moves the rest."""
    BASE = dict(ry=[0.], hip=[0, 0, 0], hr=[0, 0, 0], br=[0, 0, 0], hd=[0, 0, 0], le=[-1, -.2, -.6], re=[1, -.2, -.6], lw=[0, 0, 0], rw=[0, 0, 0], lf=[0, -10, 0], rf=[0, 10, 0], jaw=[0.])
    SWAP = dict(LH='RH', RH='LH', LF='RF', RF='LF', le='re', re='le'); TURN = dict(lw='rw', rw='lw', lf='rf', rf='lf')

    def __init__(s, base, before=None, after=None, knee=(.25, .1, 1), hands='arm', pairs=(), legs=True, stretch=False, tip=None, wrist='hand'):
        s.wri = wrist; s.P0 = {k: np.atleast_1d(np.asarray(v, float)) for k, v in {**s.BASE, **base}.items()}; s.K = list(s.P0); s.C = np.cumsum([0] + [len(s.P0[k]) for k in s.K]); s.before, s.after, s.knee, s.hands, s.pairs = before, after, knee, hands, pairs; s.legs, s.stretch, s.tip = legs, stretch, tip

    def mk(s, base=None, **k):
        for a in k: assert a in s.P0, a
        d = dict(s.P0 if base is None else base); d.update({a: np.atleast_1d(np.asarray(b, float)) for a, b in k.items()}); return d

    def vec(s, d): return np.concatenate([d[k] for k in s.K])

    def flip(s, d):
        q = dict(d); m = V3(-1, 1, 1); r = V3(1, -1, -1)
        for a, b in s.SWAP.items(): q[a] = d[b] * m
        for a, b in s.TURN.items(): q[a] = d[b] * r
        for a, b in s.pairs: q[a], q[b] = d[b], d[a]
        for a in ('hr', 'br', 'hd'): q[a] = d[a] * r
        q['hip'] = d['hip'] * m; return q

    def track(s, steps, unit=1.):
        K = [(a * unit, s.vec(d)) + ((e,) if e else ()) for a, d, e in steps]; return lambda t: key(t, *K)

    def on(s, p, v):
        if isinstance(v, dict): v = s.vec(v)
        g = {k: v[s.C[i]:s.C[i + 1]] for i, k in enumerate(s.K)}; p.rot('root', 0, g['ry'][0]); p.move('hips', *g['hip']); p.rot('hips', *g['hr']); p.rot('body', *g['br']); p.rot('head', *g['hd']); p.rot('jaw', g['jaw'][0]) if g['jaw'][0] else None; A, T = p.world(); R, O = A[0], T[0]; Ro = R / np.cbrt(np.linalg.det(R)); to = lambda q: O + R @ np.asarray(q, float)               # noqa: E731
        if s.before: g = s.before(p, g, to, Ro) or g
        for n, x in (('L', -1), ('R', 1)):
            l = n.lower()
            if s.legs: p.ik('leg' + n, 'shin' + n, 'foot' + n, to(g[n + 'F']), Ro @ (V3(*s.knee) * V3(x, 1, 1)), flat=False); p.face('foot' + n, Ro @ rot(g[l + 'f']))
            p.ik('arm' + n, 'fore' + n, s.wri + n, to(g[n + 'H']), Ro @ g[l + 'e'], flat=False)
            if s.stretch:                                                                                                         # an arm that is too short gets longer
                A, T = p.world(); i, h = p.sk.i('arm' + n), p.sk.i(s.wri + n); w = to(g[n + 'H'])
                if np.linalg.norm(T[h] - w) > .02 * np.linalg.norm(w - T[i]): d = w - T[i]; lay(p, ['arm' + n, 'fore' + n, s.wri + n], [T[i], T[i] + d * .5 + Ro @ g[l + 'e'] * np.linalg.norm(d) * .03, w, w + d * .1], p.sk.pos(s.wri + n) * 2 - p.sk.pos('fore' + n))
            if s.hands == 'arm': p.turn('hand' + n, rot(g[l + 'w']))
            else: p.face('hand' + n, Ro @ (g[l + 'M'] if l + 'M' in g else rot(g[l + 'w'])))
        if s.after: s.after(p, g, to, Ro)
        return p


def onto(S, x, y, off=0., z=2.):
    """Points on the front of a sculpt (z = where the ray starts; minus: on the back), lifted by off along the normal."""
    x, y, off = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(off, float)); q = np.zeros(x.shape + (3,))
    for i in np.ndindex(x.shape):
        for k in range(40):                                                                                                       # a ray that misses the body goes a little lower and nearer to the middle
            with np.errstate(all='ignore'): a, n = S.ray((x[i] * (1 - .012 * k), y[i] - .010 * k, z), (0, 0, -np.sign(z)))
            if np.isfinite(n).all() and np.abs(a).max() < 9: break
        q[i] = np.asarray(a) + np.asarray(n) * off[i]
    assert np.isfinite(q).all()
    return q if q.ndim > 1 else q.reshape(3)


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'cast':                                                         # cast <out.png> <preview> id[/skin]:clip:sec:x:z:yaw,... [yaw= pitch= dist= fov= at=]
    o = dict(x.split('=') for x in sys.argv[5:]); it = [(q[0].partition('/')[0], q[0].partition('/')[2], q[1], float(q[2]), float(q[3]), float(q[4]), float(q[5])) for q in (x.split(':') for x in sys.argv[4].split(','))]
    cast(sys.argv[2], sys.argv[3], it, float(o.get('yaw', 0)), float(o.get('pitch', 4)), float(o.get('dist', 6)), float(o.get('fov', 40)), at=[float(v) for v in o.get('at', '0,1,0').split(',')])
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'room':
    o = dict(x.split('=') for x in sys.argv[5:]); room(sys.argv[2], sys.argv[3], sys.argv[4].split(','), float(o.get('yaw', 0)), float(o.get('pitch', 4)), float(o.get('dist', 4)), float(o.get('fov', 40)), o.get('skin', ''), tuple(float(v) for v in o.get('light', '1,.95,1.05').split(',')), None if 'at' not in o else [float(v) for v in o['at'].split(',')], o.get('out', 'look-room.png'))
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'far':                                                          # far <id> [sheet] [clips] [pose=clip:sec:out.png ..] [sky=clip:sec,clip:sec]
    F = farsight(); f = F.FoeFile('/home/you/ashfall/campaign/speed/pit/foes/' + sys.argv[2])
    for a in sys.argv[3:]:
        k, _, v = a.partition('=')
        if k == 'sheet': F.sheet(f)
        if k == 'clips': F.strips(f, v.split(',') if v else None, 'look-clip.png' if v else 'look-clips.png', 300 if v else 200)
        if k == 'pose': c, t, o = v.split(':'); F.sheet(f, '', c, f.at(c, float(t)), o)
        if k == 'sky': skyshots(sys.argv[2], v.split(','))
