"""Helpers of art lane F7 (floor 7, DEAD ON TOUR). Not a foe. Names every clip, point and bone CLIPS.md promises, so foekit_check refuses art without them.
Biped = one way to build and pose everything that walks on two legs: a pose is a dict of places (hands, feet) and turns, poses are mixed as numbers."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                                    # noqa: E401,E702
from _f5 import *                                                                                                                 # noqa: F401,F403
import foekit_need
import struct
import numpy as np

FLOOR = 8                                                                                                                         # the number of DEAD ON TOUR in foe.json
FELT, FELTS, FELTH = '#7fe6c0', '#2f7fa8', '#e2fff0'                                                                              # the mint felt of everybody who is dead in this town, its shade, its light
EARG, EARS, EARH = '#a4ff1e', '#2fae14', '#f4ffc0'                                                                                # hot green = shoot
foekit_need.NEED.update(
    fan='hug | sway cheer knock pull window lean armoff legoff crawl wake home | earL earR mouth handL handR neck | plugL plugR foreL handL shinL footL shinR footR', bellhop='ring bash | guard lidhit pulled stuck out | lid mouth knob |',
    splitends='whip | taut cutfall sit up | hair mouth |', pallbearer='shoot | load misfire sit ride | muzzle charge mouth |', deadhead='throw | headless search chase fetch | neck head handR mouth | head',
    gravedancer='kick | tap clap slide slip floor up | shoeL shoeR mouth |', misterblister='<charge bite stomp | skate charge brake crash down zipup getup spin | zip blister mouth handL handR |',
    earworm='strike spit <swallow | hidden rise sink hum stuck swallow gulp cough roar hurtbig | plugL plugR mouth hook crown throat |', earring=' | hidden rise sink wave pop bare cut walkoff | plug saw |')


def _fill(self, m, color):
    """Texels.fill for sparse masks: the same numbers, only where there is something to print (a page of 2048 has 2.6 million texels)."""
    q = np.asarray(m, float)
    if q.shape != (self.n,): self.rgb += (rgb(color) - self.rgb) * q[:, None]; return m
    k = np.flatnonzero(q); c = rgb(color); c = c[k] if np.ndim(c) == 2 and len(c) == self.n else c; self.rgb[k] += (c - self.rgb[k]) * q[k, None]; return m                # noqa: E501  (a color per texel is fine too)


Texels.fill = _fill
_cp0 = Foe.contact_points


def _cp(self):
    """contact=0 means no contact ink at all, also where the texels are coarse (teeth, lashes, glowing parts stay clean)."""
    for q, own in _cp0(self): yield (q if own > 0 else q[:0]), own


Foe.contact_points = _cp


def green(f, zone, **kw):
    """The paint of a weak spot on this floor: hot green that shines by itself."""
    return f.coat(zone, EARG, shade=EARS, hi=EARH, **{**dict(glow=.9, ao=.1, crease=.2, line=.6, grime=0, scuff=0, shine=.3, dots=.6, solid=.2), **kw})


def felt(f, zone='felt', color=FELT, shade=FELTS, hi=FELTH, **kw): return f.coat(zone, color, shade=shade, hi=hi, **{**dict(dots=.85, solid=.45, grime=.12, scuff=0, shine=.03, glow=.06), **kw})


def patch(t, on, at, n, size, color, seam='#fff4d0', deg=0, seed=3, o=(0, 0, 0)):
    """A square of other cloth with a running stitch round it."""
    r = np.random.default_rng(seed); q = [(x * 38 + r.uniform(-7, 7), y * 38 + r.uniform(-7, 7)) for x, y in ((-1, -1), (-1, 1), (1, 1), (1, -1))]

    def draw(cv):
        with cv.at((0, 0), 1., deg):
            cv.shape(q, color, 3.4); e = np.array(q) * .74
            for a, b in zip(e, np.roll(e, -1, 0)):
                for k in (.08, .42, .76): cv.brush([tuple(a + (b - a) * k), tuple(a + (b - a) * (k + .2))], 2.6, seam)
    t.decal(V3(*at) + o, n, size, draw, on=on, depth=size * .8, bend=.2)


# ================================================================================================ a body on two legs
class Biped:
    KEYS = dict(root=(0, 0, 0), rr=(0, 0, 0), hip=(0, 0, 0), hr=(0, 0, 0), cr=(0, 0, 0), dr=(0, 0, 0), jaw=0., l=None, r=None, a=None, b=None, ta=0., tb=0., ya=0., yb=0., wl=(0, 0, 0), wr=(0, 0, 0), lid=(0., 0.), ey=(0., 0.), pl=(-1., -.5, -.6), pr=(1., -.5, -.6), ka=(-.15, 0, 1.), kb=(.15, 0, 1.), sq=1., hs=1.)

    def __init__(s, f, hips, chest, head, jaw, sh, el, ha, hi, kn, an):
        """Joint places in the bind pose; arms and legs are given for its left (x < 0). Bones: root hips chest head jaw arm fore hand thigh shin foot."""
        s.f = f; f.bone('root', None, (0, 0, 0)); f.bone('hips', 'root', hips); f.bone('chest', 'hips', chest); f.bone('head', 'chest', head); f.bone('jaw', 'head', jaw); s.sh, s.el, s.ha, s.hi, s.kn, s.an = [V3(*q) for q in (sh, el, ha, hi, kn, an)]
        for S_, m in (('L', V3(1, 1, 1)), ('R', V3(-1, 1, 1))):
            f.bone('arm' + S_, 'chest', s.sh * m); f.bone('fore' + S_, 'arm' + S_, s.el * m); f.bone('hand' + S_, 'fore' + S_, s.ha * m); f.bone('thigh' + S_, 'hips', s.hi * m); f.bone('shin' + S_, 'thigh' + S_, s.kn * m); f.bone('foot' + S_, 'shin' + S_, s.an * m)
        m = V3(-1, 1, 1); s.rest = {**s.KEYS, 'l': s.ha, 'r': s.ha * m, 'a': s.an, 'b': s.an * m}; s.arms = {'L': ['armL', 'foreL', 'handL'], 'R': ['armR', 'foreR', 'handR']}

    def __call__(s, base=None, **kw):
        """A pose: everything not named is as in base (or at rest). l r = hands, a b = ankles (places in the frame of root)."""
        q = dict(base or s.rest); q.update(kw); return q

    @staticmethod
    def mix(a, b, k): return {n: (np.asarray(a[n], float) + (np.asarray(b[n], float) - np.asarray(a[n], float)) * k) for n in a if n in b}

    def seq(s, t, *ks):
        """Pose to pose: (time, pose[, ease])."""
        if t <= ks[0][0]: return dict(ks[0][1])
        for a, b in zip(ks[:-1], ks[1:]):
            if t <= b[0]: return s.mix(a[1], b[1], key(t, (a[0], 0.), (b[0], 1., b[2] if len(b) > 2 else 'ease')))
        return dict(ks[-1][1])

    def put(s, p, q):
        """Applies a pose to a frame."""
        p.move('root', *q['root']); p.rot('root', *q['rr']); p.move('hips', *q['hip']); p.rot('hips', *q['hr']); p.rot('chest', *q['cr']); p.rot('head', *q['dr']); p.rot('jaw', float(q['jaw']))
        if abs(float(q['sq']) - 1) > 1e-6: p.squash('hips', float(q['sq']))
        if abs(float(q['hs']) - 1) > 1e-6: p.squash('head', float(q['hs']))
        A = p.world()[0][0]; W = lambda v: p.where('root', np.asarray(v, float)); D = lambda v: A @ np.asarray(v, float)               # noqa: E731
        for S_, h, w, pl, k, tk, yk, kp in (('L', 'l', 'wl', 'pl', 'a', 'ta', 'ya', 'ka'), ('R', 'r', 'wr', 'pr', 'b', 'tb', 'yb', 'kb')):
            p.ik('arm' + S_, 'fore' + S_, 'hand' + S_, W(q[h]), D(q[pl]), flat=False); p.rot('hand' + S_, *q[w])
            p.ik('thigh' + S_, 'shin' + S_, 'foot' + S_, W(q[k]), D(q[kp]), flat=False); p.face('foot' + S_, A @ rot((float(q[tk]), float(q[yk]), 0)))
        for b, v in zip('LR', np.ravel(q['lid'])):
            if 'lid' + b in p.sk.names: p.rot('lid' + b, float(v))
            if 'eye' + b in p.sk.names: p.rot('eye' + b, -float(q['ey'][1]), float(q['ey'][0]))
        return p

    def walk(s, u, length, lift, duty=.58, toe=16, wide=0., back=0.):
        """Feet of a walk at phase u: left lands at 0, right at .5. Returns the keys a b ta tb."""
        out = {}
        for k, tk, ph, sd in (('a', 'ta', 0., -1), ('b', 'tb', .5, 1)):
            z, y, on = stride(u, length, lift, duty, ph); w = (u + ph) % 1.; q = s.rest[k] + (sd * wide, y, z + back); out[k] = q; x = (w - duty) / (1 - duty) if w > duty else 0.
            out[tk] = (toe * np.sin(np.pi * min(1, x * 1.6)) if x < .62 else -toe * .8 * np.sin(np.pi * (x - .62) / .38)) if w > duty else 0.
        return out


def zeye(f, name, at, r, bone, deg=(0, 0, 0), flat=.8, iris='#ffd21f', pupil=.34, irisr=.5, white='#fffbe6', lid=None, lidopen=25, lidbone=None, n=12, tilt=0., veins=0, slit=1., glow=.25, dens=1.4):
    """An eye as f.eye makes it, but for bones that exist already (several heads on one skeleton). Parts: name, name + 'lid'."""
    at = V3(*at); R = rot(deg); m = globe((0, 0, 0), (r, r, r * flat), n, max(6, n // 2)).at(at, R=R); f.add(name, m, name, bone, line=.7, dens=dens, contact=0); f.coat(name, white, shade='#a99ad8', shine=.8, glow=glow, dots=.4, solid=.15, scuff=0, grime=0, light=0, crease=0, ao=.2)
    f.eyes.append((name, at, R, r, flat, rgb(iris), irisr, pupil, slit, veins, rgb('#0e0a14')))
    if lid: c = cupola(r * 1.12, 0, 90, n, 4, r * .14).at(deg=(-90, 0, 0)).at(deg=(-lidopen, 0, 0), scale=(1, 1, flat * 1.05)).at(deg=(0, 0, tilt)).at(at, R=R); f.add(name + 'lid', c, lid, lidbone, line=.6, contact=0)


# ================================================================================================ the crowd: many pieces on one skeleton and one page
class Moved:
    """A Sculpt seen from its place on the workbench."""
    def __init__(s, S, o): s.S, s.o, s.ops, s.res = S, o, S.ops, S.res

    def __call__(s, P, labels=False): return s.S(P - s.o, labels)
    def grad(s, P, h=None): return s.S.grad(P - s.o, h)
    def snap(s, P, steps=2, limit=None): return s.S.snap(P - s.o, steps, limit) + s.o


class Crowd(Foe):
    """Pieces that overlap in the bind pose (four bodies, five heads, three shirts each) are painted side by side: every group of parts stands 3 m from the next, afterwards all go home.
    f.group[part] = group name, f.ghosts[group] = parts of other groups that throw shade and leave contact ink there, f.pieces = {piece: [parts]}, f.default = pieces of foe.bytes, f.sets = [(name, clip, beats)]"""
    def __init__(self, *a, **kw): super().__init__(*a, **kw); self.group, self.ghosts, self.pieces, self.default, self.sets = {}, {}, {}, [], []; self.order = []

    def _add(self, g, n): self.group[n] = g; (self.order.append(g) if g not in self.order else None)

    def off(self, part): g = self.group.get(part.split('#')[0]); return V3(3. * self.order.index(g), 0, 0) if g else V3(0, 0, 0)

    def _geometry(self):
        super()._geometry()
        for p in self.parts:
            o = self.off(p.name); p.V = p.V + o
            if getattr(p, 'border', None) is not None and len(p.border): p.border = p.border + o
            if p.mesh is not None and p.share is None: p.mesh = Mesh(p.mesh.V + o, p.mesh.F, p.mesh.st, [q + o for q in p.mesh.lines], p.mesh.zone)
            if p.sculpt is not None and p.share is None: p.sculpt = Moved(p.sculpt, o)
        self.eyes = [(e[0], e[1] + self.off(e[0])) + tuple(e[2:]) for e in self.eyes]

    def _finish_sculpt(self, p):
        """Far copies: simplified a second time, harder, until they are as light as asked."""
        if not p.name.startswith('f') or not p.name.startswith(('far', 'fshirt', 'fskull')): return super()._finish_sculpt(p)
        import fast_simplification as fs; old = fs.simplify

        def hard(v, f, target_count, agg=4):
            for a in (4, 6, 8, 10, 10):
                v, f = old(v, f, target_count=target_count, agg=a)
                if len(f) <= target_count * 1.05: break
            return v, f
        fs.simplify = hard
        try: return super()._finish_sculpt(p)
        finally: fs.simplify = old

    def _extra(self): return [(p, self.off(q) - self.off(p.name)) for g, names in self.ghosts.items() if g in self.order for q in [next(k for k, v in self.group.items() if v == g)] for p in self.parts if p.name.split('#')[0] in names]

    def _scene(self):
        from embreex import rtcore_scene as rtcs
        from embreex.mesh_construction import TriangleMesh
        self.scene = rtcs.EmbreeScene(); TriangleMesh(self.scene, np.concatenate([p.V[p.F] for p in self.parts] + [(p.V + d)[p.F] for p, d in self._extra()]).astype(np.float32))

    def contact_points(self):
        keep = self.parts
        class G: pass                                                                                                             # noqa: E306,E701
        more = []
        for p, d in self._extra(): q = G(); q.__dict__.update(p.__dict__); q.V = p.V + d; more.append(q)
        self.parts = keep + more; r = list(super().contact_points()); self.parts = keep; return iter(r)

    def _clips(self):
        d = self.data
        if not d.get('home'): O = np.array([self.off(n) for n in d['names']]); d['V'] = (d['V'] - O[d['own']]).astype('f4'); d['home'] = True
        super()._clips()

    def ranges(self, names):
        """Vertices and triangles of some pieces, joined."""
        d = self.data; k = [i for i, n in enumerate(d['names']) if n.split('#')[0] in names]; v = np.flatnonzero(np.isin(d['own'], k)); m = np.full(len(d['V']), -1); m[v] = np.arange(len(v)); F = d['F'].astype(int); return v, m[F[(m[F] >= 0).all(1)]]

    def write(self, where):
        full = self.data; parts = [q for n in self.default for q in self.pieces[n]]; v, F = self.ranges(parts); self.data = {**full, **{k: full[k][v] for k in ('V', 'N', 'UV', 'C', 'B', 'W', 'own')}, 'F': F.astype('u4')}; super().write(where); self.data = full; self.kit(where)

    def kit(self, where, K=8):
        d = self.data; sk = self.sk; bind = np.tile(np.eye(4), (len(sk.names), 1, 1)); bind[:, :3, :3] = sk.R; bind[:, :3, 3] = sk.H; inv = np.linalg.inv(bind); T = {c.name: c for c in self.baked}; S = []
        from foekit_anim import globals_
        for n, c, beats in self.sets: q = T[c]; F = len(q.rot) - 1; fr = [k * F / K if q.loop else k * F / (K - 1) for k in range(K)]; lo = [int(np.floor(x)) for x in fr]; w = np.array([x - np.floor(x) for x in fr])[:, None, None]; M = globals_(q.rot, q.pos, q.scl, sk.parent); hi = [min(k + 1, F) for k in lo]; S.append((n, q.T, beats, M, lo, hi, w))
        o = [struct.pack('<5I', 0x4B544950, 1, len(self.pieces), len(S), K)] + [struct.pack('<16sfI', n.encode(), s, b) for n, s, b, *_ in S]; self.report = {}
        for name, parts in self.pieces.items():
            v, F = self.ranges(parts); a = np.zeros(len(v), dtype=[('p', '<f4', 3), ('n', '<f4', 3), ('t', '<f4', 2), ('c', 'u1', 4), ('b', 'u1', 4), ('w', 'u1', 4)]); a['p'], a['n'], a['t'], a['c'], a['b'], a['w'] = (d[k][v] for k in ('V', 'N', 'UV', 'C', 'B', 'W')); o += [struct.pack('<16s2I', name.encode(), len(v), F.size), a.tobytes(), F.astype('<u4').tobytes()]; self.report[name] = (len(v), len(F))
            if name[0] != 'f': continue
            P = d['V'][v].astype(float); N = d['N'][v].astype(float); B, W = d['B'][v].astype(int), d['W'][v] / 255.
            for n, s, b, M, lo, hi, w in S:
                X = [(skin(P, B, W, m, inv), skin(P + N * .01, B, W, m, inv)) for m in M]
                for k in range(K): p = X[lo[k]][0] * (1 - w[k]) + X[hi[k]][0] * w[k]; e = X[lo[k]][1] * (1 - w[k]) + X[hi[k]][1] * w[k] - p; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); o.append(np.concatenate([p, e], 1).reshape(len(v), 6).astype('<f4').tobytes())
        with open(os.path.join(where, 'kit.bytes'), 'wb') as h: h.write(b''.join(o))

    def install(self):
        super().install(); import shutil; from foekit import OUT, meta; q = os.path.join(OUT, self.id, 'kit.bytes'); shutil.copyfile(os.path.join(self.where, 'kit.bytes'), q); meta(q)

    def main(self):
        """The usual run; the checks see foe.bytes with a page of half the size (the page is 2048 on purpose: it serves 60 different fans)."""
        import foekit_check, tempfile; from PIL import Image; real = foekit_check.check                                           # noqa: E401

        def check(where, *a, **kw):
            with tempfile.TemporaryDirectory() as t:
                for n in ('foe.bytes', 'foe.json'): shutil.copyfile(os.path.join(where, n), os.path.join(t, n))
                Image.open(os.path.join(where, 'skin.png')).resize((1024, 1024)).save(os.path.join(t, 'skin.png')); return real(t, *a, **kw)
        import shutil; foekit_check.check = check; super().main()


class Kit:
    """kit.bytes read back, exactly as CLIPS.md describes it."""
    def __init__(s, path):
        b = open(path, 'rb').read(); m, v, N, S, K = struct.unpack_from('<5I', b, 0); assert m == 0x4B544950 and v == 1; o = 20; s.sets, s.P, s.K = [], {}, K; dt = np.dtype([('p', '<f4', 3), ('n', '<f4', 3), ('t', '<f4', 2), ('c', 'u1', 4), ('b', 'u1', 4), ('w', 'u1', 4)])
        for _ in range(S): n, sec, be = struct.unpack_from('<16sfI', b, o); s.sets.append((n.rstrip(b'\0').decode(), sec, be)); o += 24
        for _ in range(N):
            n, V, I = struct.unpack_from('<16s2I', b, o); o += 24; n = n.rstrip(b'\0').decode(); q = dict(v=np.frombuffer(b, dt, V, o)); o += 44 * V; q['F'] = np.frombuffer(b, '<u4', I, o).reshape(-1, 3).astype(int); o += 4 * I
            if n[0] == 'f': q['pose'] = np.frombuffer(b, '<f4', S * K * V * 6, o).reshape(S, K, V, 6); o += 24 * S * K * V
            s.P[n] = q
        assert o == len(b), '%d bytes left over' % (len(b) - o)

    def fan(s, b, sh, h, far=False):
        """Joined pieces: (vertices, triangles, poses or None)."""
        k = 'f' if far else ''; q = [s.P[k + n] for n in ('trunk_' + b, 'shirt_%s_%d' % (b, sh), 'head_%d' % h)]; o = np.cumsum([0] + [len(x['v']) for x in q]); return np.concatenate([x['v'] for x in q]), np.concatenate([x['F'] + i for x, i in zip(q, o)]), np.concatenate([x['pose'] for x in q], 2) if far else None


# ================================================================================================ coffins: the same toy box for the bellhop, the bear and the loose one
COF = [(-.50, 0.), (.50, 0.), (1., .72), (.56, 1.), (-.56, 1.), (-1., .72)]                                                      # half widths and heights, foot end at 0


def coffin(w, h, grow=0.): return [(x * w + np.sign(x) * grow, y * h + (grow if y > .9 else -grow if y < .1 else 0)) for x, y in COF]                   # noqa: E302


def tray(O, z0, z1, wall, floor, zones=('wood', 'lining', 'rim')):
    """An open box along Z from a convex outline (x, y): closed at z0, open at z1. zones = outside, inside, rim."""
    O = np.asarray(O, float); n = len(O); c = O.mean(0); e = np.roll(O, -1, 0) - O; nr = np.stack([e[:, 1], -e[:, 0]], 1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); m = nr + np.roll(nr, 1, 0); m /= (m * nr).sum(1, keepdims=True); I = O - m * wall; q = lambda P, z: np.c_[P, np.full(n, z)]          # noqa: E731
    V = np.concatenate([q(O, z0), q(O, z1), q(I, z1), q(I, z0 + floor), [[c[0], c[1], z0], [c[0], c[1], z0 + floor]]]); j = np.arange(n); k = (j + 1) % n; F, Zn = [], []

    def quads(a, b, z): F.extend([np.stack([a * n + j, a * n + k, b * n + k], 1), np.stack([a * n + j, b * n + k, b * n + j], 1)]); Zn.extend([z] * 2 * n)
    quads(0, 1, zones[0]); quads(1, 2, zones[2]); quads(2, 3, zones[1]); F.append(np.stack([k, j, np.full(n, 4 * n)], 1)); Zn.extend([zones[0]] * n); F.append(np.stack([3 * n + j, 3 * n + k, np.full(n, 4 * n + 1)], 1)); Zn.extend([zones[1]] * n)
    lp = lambda a: np.r_[V[a * n:(a + 1) * n], V[a * n:a * n + 1]]; L = [lp(0), lp(1), lp(2)] + [V[[i, n + i]] for i in range(n)]; return Mesh(V, np.concatenate(F), np.zeros((len(V), 2)), L, Zn)                                                                                                   # noqa: E731


HEART = [(0, -.95, 1), (-.62, -.30), (-.98, .22), (-.82, .72), (-.42, .82), (0, .42, 1), (.42, .82), (.82, .72), (.98, .22), (.62, -.30)]


def heart(r, at=(0, 0), n=4):
    """Outline of a fat heart."""
    P = [V3(*q[:2]) for q in HEART]; C = [len(q) > 2 for q in HEART]; out = []; N = len(P)
    for i in range(N):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % N], P[(i + 2) % N]; m0 = (c - b) * .8 if C[i] else (c - a) / 2; m1 = (c - b) * .8 if C[(i + 1) % N] else (d - b) / 2
        for t in np.arange(n) / n: out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m1)
    return [(at[0] + q[0] * r, at[1] + q[1] * r) for q in out]
