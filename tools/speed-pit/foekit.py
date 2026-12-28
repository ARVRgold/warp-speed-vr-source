"""foekit: builds a foe (or prop) of THE PIT from code: shape, paint, bones, clips, checks, files. Guide: campaign/speed/pit/FOEKIT.md

    from foekit import *
    f = Foe('oddsock', 'ODD SOCK', 'It lost its twin. ...', floor=1, size=.5, tex=512, pen=.003, accent='#ff4f9a', stats=dict(hp=12, speed=2.4))
    f.bone('root', None, (0, 0, 0)); ...
    f.sculpt('body', S, tris=1500, weights=Chain(['b0', 'b1', 'b2']))      f.add('button', turned(...), 'button', 'head')
    f.coat('wool', '#ff4f9a', dots=.9)                                      @f.under / @f.over  def _(t): ...
    f.clip('idle', 1.6, loop=True, keys={...}, fn=...)                      f.hit(...)  f.point(...)
    f.main()          python foes/oddsock.py [--draft] [--anim] [--look] [--install]"""
import hashlib
import json
import os
import pickle
import shutil
import struct
import sys
import time
os.environ.setdefault('NUMBA_NUM_THREADS', '4'); os.environ.setdefault('OMP_NUM_THREADS', '4')
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

from foekit_sdf import *                                                                                                          # noqa: F401,F403
from foekit_sdf import Sculpt, rot, look, about, spline, ADD
from foekit_mesh import *                                                                                                         # noqa: F401,F403
from foekit_mesh import Mesh, merge, globe, cupola, vnormals, fnormals, solid
from foekit_anim import *                                                                                                         # noqa: F401,F403
from foekit_anim import Skeleton, sample, globals_, skin, quat, FPS, key, wave, bump, ramp, stride, hopz, TAU, Frame, parse             # noqa: F401
from foekit_comic import Comic, path, shaggy, ellipse, star, ribbon                                                              # noqa: F401
from foekit_paint import Coat, Texels, INK, rgb, hexc, darker, lighter, mix, ss, noise, DRAWN                                     # noqa: F401

SPEED = '/home/you/ashfall/speed'
OUT = SPEED + '/Assets/StreamingAssets/PlayableR23/Pit/Foes'
WORK = '/home/you/ashfall/campaign/speed/pit/foes'
CACHE = '/tmp/foekit'
STANDARD = ['idle', 'move', 'spawn', 'hurt', 'stun', 'taunt', 'die']


class Soft:
    """Weights of a sculpt: every shape pulls its surroundings to its own bone; blend = width of the change-over in meters."""
    def __init__(self, blend=.05): self.blend = blend

    def __call__(self, sk, V, part):
        S = part.sculpt; D = S.each(V); names = [o[4] for o in S.ops]; W = np.zeros((len(V), len(sk.names))); use = [j for j, o in enumerate(S.ops) if o[0] == ADD]
        for b in sorted({names[j] for j in use}): W[:, sk.i(b)] = D[:, [j for j in use if names[j] == b]].min(1)
        c = [sk.i(b) for b in sorted({names[j] for j in use})]; d = W[:, c]; w = np.clip(1 - (d - d.min(1, keepdims=True)) / self.blend, 0, 1) ** 2; W[:] = 0; W[:, c] = w; return W


class Chain:
    """Weights along a row of bones (spine, hose, tail). end = point after the last bone; soft 0..1 = how much neighbors share."""
    def __init__(self, bones, end=None, soft=.9): self.bones, self.end, self.soft = bones, end, soft

    def __call__(self, sk, V, part):
        i = [sk.i(b) for b in self.bones]; H = sk.H[i]; e = np.asarray(self.end, float) if self.end is not None else 2 * H[-1] - H[-2]; q = np.r_[H, [e]]; best = np.full(len(V), 1e9); u = np.zeros(len(V))
        for k in range(len(q) - 1):
            d = q[k + 1] - q[k]; h = np.clip(((V - q[k]) @ d) / (d @ d), 0, 1); r = np.linalg.norm(V - q[k] - h[:, None] * d, axis=1); m = r < best; best[m] = r[m]; u[m] = k + h[m]
        W = np.zeros((len(V), len(sk.names))); n = len(i)
        for k in range(n):                                                                                                       # bone k owns [k, k + 1]; neighbors meet at its joints
            s = max(self.soft, 1e-3) / 2; a = np.clip((u - (k - s)) / (2 * s), 0, 1) if k else np.ones(len(V)); b = np.clip((u - (k + 1 - s)) / (2 * s), 0, 1) if k < n - 1 else np.zeros(len(V)); W[:, i[k]] = np.minimum(a * a * (3 - 2 * a), 1 - b * b * (3 - 2 * b))
        return W


class Part: pass


class Foe:
    def __init__(self, id, title, card, floor=1, size=1., radius=None, height=None, tex=1024, pen=None, accent='#ff4fa0', stats=None, stride=0., stance='', aim='', aimLimit=(60, 35), outline=1., pitch=6.5, kind='foe', ground=True):
        """size meters; pen = half width of the ink line in meters; outline = hull width (1 = 1.2 cm); pitch = halftone cell in texels; stance = pose under all clips."""
        self.id, self.title, self.card, self.floor, self.size = id, title, card, floor, size; self.radius, self.height = radius or size * .4, height or size; self.tex, self.pen, self.accent = tex, pen or size * .006, rgb(accent); self.stats = dict(stats or {}); self.stride, self.stance, self.aim, self.aimLimit = stride, stance, aim, aimLimit; self.outline, self.pitch, self.kind, self.ground = outline, pitch, kind, ground
        self.sk = Skeleton(); self.parts, self.coats_, self.hits, self.points, self.clips, self.eyes, self._under, self._over, self.skins = [], {}, [], {}, [], [], [], [], {}; self.zonelist = []; self.variant = ''; self.t0 = time.time(); self.where = os.path.join(WORK, id)

    # ---- describing it
    def bone(self, name, parent, pos, axis=None): return self.sk.add(name, parent, pos, axis)                                      # axis: direction of the bone's own +Y (only capsules need it)

    def _part(self, name, zone, weights, line, wobble, dens, contact, glow):
        p = Part(); p.name, p.zone, p.weights, p.line, p.wobble, p.dens, p.contact, p.glow, p.share, p.sculpt, p.mesh, p.flip = name, zone, weights, line, wobble, dens, contact, glow, None, None, None, False; assert name not in [q.name for q in self.parts], 'part twice: ' + name; self.parts.append(p); return p

    def sculpt(self, name, S, tris=1500, weights=None, line=1., wobble=0., dens=1., contact=1., maxedge=None, res=None):
        """Adds a Sculpt. weights: bone name, Soft(..), Chain(..) or f(V) -> {bone: weight}. maxedge = longest triangle side in meters (bending parts)."""
        p = self._part(name, None, weights or Soft(self.size * .06), line, wobble, dens, contact, None); p.sculpt, p.tris, p.maxedge, p.res = S, tris, maxedge, res; return p

    def add(self, name, mesh, zone, weights, line=1., wobble=0., dens=1., contact=1., glow=None):
        """Adds a hard piece (Mesh or list of them). line = outline width, wobble 0..1 or f(V), dens = texel density, contact = ink where it touches others."""
        p = self._part(name, zone, weights, line, wobble, dens, contact, glow); p.mesh = merge(mesh) if isinstance(mesh, (list, tuple)) else mesh; return p

    def get(self, name): return next(p for p in self.parts if p.name == name)

    def mirror(self, *names):
        """The right side from the left: part 'armL' -> 'armR' (bones too), same texels."""
        for n in names: p = self.get(n); self._copy(p, n[:-1] + 'R' if n.endswith('L') else n + '_r', lambda m: m.flip(), True)

    def again(self, name, new, weights, **where):
        """Another copy of a part (same texels): again('wheel', 'wheel2', 'w2', pos=(..), deg=(..))."""
        p = self._copy(self.get(name), new, lambda m: m.at(**where), False); p.weights = weights; return p

    def _copy(self, p, new, f, flip): q = self._part(new, p.zone, p.weights, p.line, p.wobble, p.dens, p.contact, p.glow); q.share, q.xf, q.flip, q.zone = p, f, flip, p.zone; return q

    def coat(self, zone, color, **kw): self.coats_[zone] = Coat(color, **kw); return self.coats_[zone]
    def coat_of(self, z): return self.coats_.get(z) or self.coats_.get('*') or Coat('#c8c0b0')
    def under(self, fn): self._under.append(fn); return fn                                                                           # decorator: patterns below the shade
    def over(self, fn): self._over.append(fn); return fn                                                                             # decorator: drawings above the shade
    def skin(self, letter): return lambda fn: self.skins.__setitem__(letter, fn)                                                     # decorator: @f.skin('b') def _(coats): change coats; -> skin_b.png

    def eye(self, name, at, r, parent, deg=(0, 0, 0), flat=.8, white='#fff6df', iris='#ffd21f', pupil=.42, irisr=.72, slit=1., lid=None, lidopen=25, low=None, lowopen=20, glow=.0, veins=0, both=True, n=14, lidtilt=0., ring='#0e0a14', dens=1.3):
        """A cartoon eye: ball + painted iris and pupil on bone `name`, lids on bones 'lid..' and 'low..'. Name ends in L; both adds the mirror.
        deg = where it looks at rest; pupil, irisr = sizes as shares of the ball; slit < 1 = narrow pupil; lid, low = lid colors (None = no lid);
        lidopen = degrees the upper lid is up at rest: pose 'lid* rx25' shuts it that far; lidtilt + = angry."""
        at = np.asarray(at, float); R = rot(deg); sfx = name[-1] if name[-1] in 'LR' else ''; tag = name[3:] if name.startswith('eye') else name; self.bone(name, parent, at); m = globe((0, 0, 0), (r, r, r * flat), n, max(6, n // 2)).at(at, R=R); self.add(name, m, name, name, line=.8, dens=dens); self.coat(name, white, shine=.9, glow=glow, dots=.5, solid=.2, scuff=0, grime=0, light=0, shade=mix(white, '#8d7fc0', .55), crease=0)
        self.eyes.append((name, at, R, r, flat, rgb(iris), irisr, pupil, slit, veins, rgb(ring))); made = [name]
        for nm, col, op, up in (('lid', lid, lidopen, 1), ('low', low, lowopen, -1)):
            if col is None: continue
            b = nm + tag; self.bone(b, parent, at); c = cupola(r * 1.10, 0, 90, n, 5, r * .12).at(deg=(-90 * up, 0, 0)).at(deg=(-op * up, 0, 0), scale=(1, 1, flat * 1.04)).at(deg=(0, 0, lidtilt * up)).at(at, R=R); self.add(b, c, b, b, line=.8, contact=0); self.coat(b, col, shine=.3, scuff=0, grime=0); made.append(b)
        if both and sfx == 'L':
            for b in made:
                i = self.sk.i(b); q = self.sk.head[i] * (-1, 1, 1); self.bone(b[:-1] + 'R', self._other(parent), q)
            self.mirror(*made)

    def _other(self, b): return b[:-1] + 'R' if b.endswith('L') and b[:-1] + 'R' in self.sk.names else b

    def clip(self, name, seconds, **kw):
        """Adds a clip. Keywords: loop, keys, fn, events, lag, follow (see foekit_anim.sample) and floor = 'above' (default: what would sink is lifted),
        'plant' (the lowest point always touches the floor), None (left alone: diving into the ground, climbing out of it)."""
        self.clips.append((name, seconds, kw))

    def hit(self, bone, shape, size, at=(0, 0, 0), kind='body', when=None):
        """Hit shape in bone space: sphere [r], capsule [r, length] along the bone's Y, box [x, y, z]."""
        d = dict(bone=bone, shape=shape, at=[round(float(v), 4) for v in at], size=[round(float(v), 4) for v in np.atleast_1d(size)], kind=kind)
        if when: d['when'] = when
        self.hits.append(d)

    def point(self, name, bone, at=(0, 0, 0), model=False):
        """Named place in bone space (model=True: give it in bind-pose coordinates)."""
        i = self.sk.i(bone); a = np.asarray(at, float); a = self.sk.R[i].T @ (a - self.sk.head[i]) if model else a; self.points[name] = dict(bone=bone, at=[round(float(v), 4) for v in a])

    def say(self, *a): print('%6.1fs ' % (time.time() - self.t0) + self.id, *a, flush=True)

    # ---- geometry
    def _finish_sculpt(self, p):
        import fast_simplification
        S = p.sculpt; V, F = S.mesh(p.res); p.dense = V, F; v, f = fast_simplification.simplify(V.astype(np.float32), F.astype(np.int32), target_count=int(p.tris), agg=4); v = v.astype(float); f = np.asarray(f, np.int64)
        if p.maxedge: v, f = _split(v, f, p.maxedge)
        v = S.snap(v, 3, S.res * 2.5); v, f = _clean(v, f, S.res * .15); g = S.grad(v, S.res * .8); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); fn = vnormals(v, f); bad = (g * fn).sum(1) < .3; g[bad] = fn[bad]; g = g * .7 + fn * .3; g /= np.linalg.norm(g, axis=1, keepdims=True)
        zt = [self._z(o[3]) if o[3] != '-' else 0 for o in S.ops]; c = S.snap(v[f].mean(1), 1); z = np.array(zt)[S(c, True)[1]]; p.border = _borders(S, np.array(zt), V, F, self.coats_, self.zonelist, self.coat_of); return v, f, g, np.zeros((len(v), 2)), z

    def _z(self, n):
        if n not in self.zonelist: self.zonelist.append(n)
        return self.zonelist.index(n)

    def _expand(self):
        """Meshes of equal pieces: the middle one is painted, the others borrow its texels."""
        out, base = [], {}
        for p in self.parts:
            src = p.share or p; m = src.mesh; n = m.rep if m is not None else 1
            if n < 2: out.append(p); continue
            w = p.xf(m) if p.share else m; nv, nf = len(m.V) // n, len(m.F) // n; mid = n // 2
            for k in [mid] + [i for i in range(n) if i != mid]:
                q = Part(); q.__dict__.update(p.__dict__); q.name = p.name if k == mid else '%s#%d' % (p.name, k); q.mesh = Mesh(w.V[k * nv:(k + 1) * nv], w.F[k * nf:(k + 1) * nf] - k * nv, w.st[k * nv:(k + 1) * nv], [], list(w.zone[k * nf:(k + 1) * nf]) if w.zone is not None else None); q.given = True
                if p.share is None and k == mid: base[id(p)] = q; q.share = None
                else: q.share = base[id(src)]; q.flip = bool(p.share is not None and p.flip); q.once = p
                out.append(q)
        self.parts = out

    def _geometry(self):
        self._expand()
        for p in self.parts:
            if p.share is None:
                if p.sculpt is not None: p.V, p.F, p.N, p.st, p.fz = self._finish_sculpt(p)
                else:
                    m = solid(p.mesh) if False else p.mesh; p.V, p.F, p.st = m.V, m.F, m.st; p.N = vnormals(m.V, m.F); z0 = self._z(p.zone) if p.zone else 0; p.fz = np.array([self._z(z) if z else z0 for z in m.zone]) if m.zone is not None else np.full(len(m.F), z0)
        for p in self.parts:
            if p.share is None: continue
            s = p.share; p.fz = s.fz
            if getattr(p, 'given', False): m = p.mesh; p.V, p.F, p.st = m.V, m.F, m.st; p.N = vnormals(m.V, m.F); continue
            m = p.xf(Mesh(s.V, s.F, s.st)); p.V, p.F, p.st = m.V, m.F, m.st; q = p.xf(Mesh(s.V + s.N * 1e-4, s.F)); p.N = q.V - m.V; p.N /= np.linalg.norm(p.N, axis=1, keepdims=True)
        for p in self.parts:
            w = p.weights; W = np.zeros((len(p.V), len(self.sk.names))); fl = p.share is not None and p.flip
            sv = p.V * (-1, 1, 1) if fl else p.V; src = p.share if p.share is not None else p
            if isinstance(w, str): W[:, self.sk.i(w)] = 1
            elif isinstance(w, (Soft, Chain)): W = w(self.sk, sv, src)
            else:
                for b, a in w(sv).items(): W[:, self.sk.i(b)] += a
            if fl:                                                                                                               # left bones -> right bones
                M = W.copy(); W[:] = 0
                for i, n in enumerate(self.sk.names): W[:, self.sk.i(self._other(n))] += M[:, i]
            o = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o, 1); w4 /= np.maximum(w4.sum(1, keepdims=True), 1e-9); k = np.floor(w4 * 255 + .5).astype(int); k[:, 0] += 255 - k.sum(1); p.B, p.W = o, k
            vz = np.zeros(len(p.V), int); vz[p.F.ravel()] = np.repeat(p.fz, 3); gl = np.array([self.coat_of(z).glow for z in self.zonelist])[vz] if p.glow is None else np.full(len(p.V), p.glow); wb = p.wobble(p.V) if callable(p.wobble) else np.full(len(p.V), float(p.wobble)); p.C = np.stack([np.ones(len(p.V)), gl, np.full(len(p.V), p.line * self.outline * 128 / 255), wb], 1)

    def _atlas(self):
        import xatlas
        self.uniq = [p for p in self.parts if p.share is None]; W = self.tex; area = sum((np.linalg.norm(fnormals(p.V, p.F), axis=1).sum() / 2) * p.dens ** 2 for p in self.uniq); ppm = np.sqrt(.70 * W * W / area)

        def go(ppm):
            a = xatlas.Atlas()
            for p in self.uniq: a.add_mesh((p.V * p.dens).astype(np.float32), p.F.astype(np.uint32), p.N.astype(np.float32))
            co = xatlas.ChartOptions(); co.max_iterations = 2; co.max_cost = 3.; co.normal_deviation_weight = 1.6; co.normal_seam_weight = 1.; co.roundness_weight = .02; po = xatlas.PackOptions(); po.resolution = 4 * W; po.padding = 3; po.texels_per_unit = float(ppm); po.bruteForce = False; po.create_image = False; po.max_chart_size = W - 12; a.generate(co, po); return a
        a = go(ppm); best = a, ppm                                                                                                # only the cutting is used, foekit_pack does the packing
        a, ppm = best; V, N, st, F, uv, fp, fz, o = [], [], [], [], [], [], [], 0
        for k, p in enumerate(self.uniq): vm, ix, u = a[k]; vm = vm.astype(np.int64); p.vm = vm; p.ix = ix.astype(np.int64); p.uvp = u * [a.width, a.height] + 2.; V.append(p.V[vm]); N.append(p.N[vm]); st.append(p.st[vm]); F.append(p.ix + o); uv.append(p.uvp); fp.append(np.full(len(ix), k)); fz.append(p.fz); o += len(vm)
        F0 = np.concatenate(F); U0 = np.concatenate(uv)
        import foekit_pack; U1, k1 = foekit_pack.pack(U0, F0, W, 3, 256 if W <= 1024 else 320); uv, ppm, o = [U1], ppm * k1, 0
        for p in self.uniq: p.uvp = U1[o:o + len(p.vm)]; o += len(p.vm)
        g = dict(V=np.concatenate(V), N=np.concatenate(N), st=np.concatenate(st), F=F0, uvp=np.concatenate(uv), fpart=np.concatenate(fp), fzone=np.concatenate(fz), ppm=ppm, dens=np.array([p.dens for p in self.uniq])); g['border'] = np.concatenate([getattr(p, 'border', None) if getattr(p, 'border', None) is not None else np.zeros((0, 3)) for p in self.uniq] or [np.zeros((0, 3))]); e = []
        for p in self.uniq:
            if p.mesh is None: continue
            k = max(self.coat_of(p.zone).line, 0) if p.zone else 1.
            for q in p.mesh.lines: q = _dense(q, self.pen * .35); e.append(np.c_[q, np.full(len(q), k)])
            b = _facezones(p)
            if len(b): b = np.concatenate([_dense(q, self.pen * .35) for q in b]); e.append(np.c_[b, np.full(len(b), 1.5)])
        g['edges'] = np.concatenate(e) if e else np.zeros((0, 4)); self.geo = g

    def _scene(self):
        from embreex import rtcore_scene as rtcs
        from embreex.mesh_construction import TriangleMesh
        self.scene = rtcs.EmbreeScene(); TriangleMesh(self.scene, np.concatenate([p.V[p.F] for p in self.parts]).astype(np.float32))

    def ao(self, P, N, rays=64, reach=.32):
        """Openness 0..1 of points."""
        n = len(P); u = (np.arange(rays) + .5) / rays; a = np.pi * (1 + 5 ** .5) * np.arange(rays); r = np.sqrt(u); L = np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(1 - u)], 1); s = np.where(N[:, 2] >= 0, 1., -1.); k = -1. / (s + N[:, 2]); b = N[:, 0] * N[:, 1] * k; T = np.stack([1 + s * N[:, 0] ** 2 * k, s * b, -s * N[:, 0]], 1); B = np.stack([b, s + N[:, 1] ** 2 * k, -N[:, 1]], 1); out = np.zeros(n); mx = reach * self.size; e = self.size * .003
        for i in range(0, n, 40000):
            q = slice(i, i + 40000); D = (L[None, :, :1] * T[q, None] + L[None, :, 1:2] * B[q, None] + L[None, :, 2:] * N[q, None]).reshape(-1, 3).astype(np.float32); O = np.repeat(P[q] + N[q] * e, rays, 0).astype(np.float32); h = self.scene.run(O, D, dists=np.full(len(O), mx, np.float32), query='DISTANCE'); out[q] = np.clip(h / mx, 0, 1).reshape(-1, rays).mean(1)
        return out

    def texel_ao(self, t):
        st = 4 * t.SS // 2 * 2; S = t.S; m = (t.x % st == st // 2) & (t.y % st == st // 2); k = np.flatnonzero(m)
        if len(k) < 50: return np.ones(t.n)
        a = self.ao(t.P[k], t.N[k], 48); G = np.zeros((S // st + 1, S // st + 1)); w = G.copy(); iy, ix = (t.y[k] // st).astype(int), (t.x[k] // st).astype(int); G[iy, ix] = a; w[iy, ix] = 1; G, w = gaussian_filter(G, .75), gaussian_filter(w, .75); c = [(t.y - st // 2) / st, (t.x - st // 2) / st]; num, den = map_coordinates(G, c, order=1, mode='nearest'), map_coordinates(w, c, order=1, mode='nearest'); o = np.where(den > .02, num / np.maximum(den, 1e-6), -1); b = np.flatnonzero(o < 0)
        if len(b): _, j = cKDTree(t.P[k]).query(t.P[b], workers=4); o[b] = a[j]
        return np.clip(o * 1.12, 0, 1)

    def contact_points(self):
        """For every painted part: dense points of all other parts' surfaces."""
        rng = np.random.default_rng(0); P = []
        for p in self.parts:
            if p.contact <= 0: P.append(np.zeros((0, 3))); continue
            n = np.linalg.norm(fnormals(p.V, p.F), axis=1) / 2; s = (self.pen * .9) ** 2; c = np.floor(n / s + rng.random(len(n))).astype(int); f = np.repeat(np.arange(len(n)), c); r = rng.random((len(f), 2)); q = np.sqrt(r[:, 0]); T = p.V[p.F[f]]; pts = T[:, 0] * (1 - q)[:, None] + T[:, 1] * (q * (1 - r[:, 1]))[:, None] + T[:, 2] * (q * r[:, 1])[:, None]; P.append(pts)
        for p in self.uniq:
            lo, hi = p.V.min(0) - self.pen * 4, p.V.max(0) + self.pen * 4; o = [q[((q > lo) & (q < hi)).all(1)] for q, s in zip(P, self.parts) if s is not p and len(q)]; yield (np.concatenate(o) if o else np.zeros((0, 3))), p.contact

    # ---- paint
    def _paint(self, ss_):
        if getattr(self, '_t', None) is None: self._t = Texels(self, self.tex, ss_); self.say('texels', self._t.n, 'zones', self.zonelist)
        t = self._t.fresh(); t.coats()
        for fn in self._under: fn(t); t.flush()
        t.shade()
        for fn in self._over: fn(t); t.flush()
        for e in self.eyes: _paint_eye(t, *e)
        t.inkwork(); t.wear(); im = t.image(); self.used = t.used; return im

    # ---- all of it
    def build(self, draft=False, anim=False):
        os.makedirs(CACHE, exist_ok=True); os.makedirs(self.where, exist_ok=True); cf = os.path.join(CACHE, self.id + '.pkl')
        if anim and os.path.exists(cf):
            with open(cf, 'rb') as h: self.data = pickle.load(h)
            assert self.data['bones'] == self.sk.names, 'bones changed: build without --anim'
        else:
            if draft: self.tex = self.tex // 2; self.pen *= 1.3
            self._geometry(); self.say('geometry', sum(len(p.F) for p in self.parts), 'triangles, most in:', ' '.join('%s %d' % (p.name, len(p.F)) for p in sorted(self.parts, key=lambda p: -len(p.F))[:14])); self._atlas(); self._scene(); self.say('atlas %.0f texels per meter, %d vertices' % (self.geo['ppm'], len(self.geo['V'])))
            S2 = 1 if draft or self.tex >= 2048 else 2; im = self._paint(S2); Image.fromarray(im, 'RGBA').save(os.path.join(self.where, 'skin.png'), optimize=not draft); self.say('paint, texel use %.0f %%' % (self.used * 100)); base = {k: v for k, v in self.coats_.items()}
            for k, fn in self.skins.items(): self.coats_ = dict(base); self.variant = k; fn(self); Image.fromarray(self._paint(S2), 'RGBA').save(os.path.join(self.where, 'skin_%s.png' % k), optimize=not draft); self.coats_ = base; self.say('skin', k)
            V, N, UV, C, B, W, F, own, o = [], [], [], [], [], [], [], [], 0
            for i, p in enumerate(self.parts):
                a = self.ao(p.V, p.N, 96); a = _heal(a, p.F); p.C[:, 0] = np.clip((90 + 165 * np.clip(a * 1.15, 0, 1) ** .8) / 255, 0, 1); s = p.share or p; vm = s.vm; V.append(p.V[vm]); N.append(p.N[vm]); C.append(p.C[vm]); B.append(p.B[vm]); W.append(p.W[vm]); UV.append(np.c_[s.uvp[:, 0] / self.tex, 1 - s.uvp[:, 1] / self.tex] if False else np.c_[s.uvp[:, 0] / self.tex, s.uvp[:, 1] / self.tex]); ix = s.ix
                if p.share is not None and p.flip: ix = ix[:, ::-1]
                F.append(ix + o); own.append(np.full(len(vm), i)); o += len(vm)
            self.data = dict(V=np.concatenate(V).astype('f4'), N=np.concatenate(N).astype('f4'), UV=np.concatenate(UV).astype('f4'), C=np.clip(np.round(np.concatenate(C) * 255), 0, 255).astype('u1'), B=np.concatenate(B).astype('u1'), W=np.concatenate(W).astype('u1'), F=np.concatenate(F).astype('u4'), own=np.concatenate(own), names=[p.name for p in self.parts], bones=self.sk.names, used=self.used)
            with open(cf, 'wb') as h: pickle.dump(self.data, h)
        self._clips(); self.write(self.where); self.say('clips', len(self.baked)); return self

    def _clips(self):
        self.baked = []; d = self.data; k = slice(None, None, 2); bind = np.tile(np.eye(4), (len(self.sk.names), 1, 1)); bind[:, :3, :3] = self.sk.R; bind[:, :3, 3] = self.sk.H; inv = np.linalg.inv(bind)
        for n, T, kw in self.clips:
            kw = dict(kw); fl = kw.pop('floor', 'above' if self.ground else None); c = sample(self.sk, self.stance, n, T, **kw)
            if fl:                                                                                                              # 'above': lift what sinks; 'plant': something always touches; None: as drawn
                M = globals_(c.rot, c.pos, c.scl, self.sk.parent); y = np.array([skin(d['V'][k].astype(float), d['B'][k].astype(int), d['W'][k] / 255., m, inv)[:, 1].min() for m in M]); c.pos[:, 0, 1] -= np.minimum(y, 0) if fl == 'above' else y
            self.baked.append(c)

    def write(self, where):
        d = self.data; os.makedirs(where, exist_ok=True); n = len(d['V']); v = np.zeros(n, dtype=[('p', '<f4', 3), ('n', '<f4', 3), ('t', '<f4', 2), ('c', 'u1', 4), ('b', 'u1', 4), ('w', 'u1', 4)]); assert v.dtype.itemsize == 44; v['p'], v['n'], v['t'], v['c'], v['b'], v['w'] = d['V'], d['N'], d['UV'], d['C'], d['B'], d['W']; sk = self.sk; nm = lambda s, k: s.encode('ascii').ljust(k, b'\0')                      # noqa: E731
        o = [struct.pack('<7I', 0x46544950, 1, n, d['F'].size, len(sk.names), len(self.baked), 0), v.tobytes(), d['F'].astype('<u4').tobytes()]
        for i, b in enumerate(sk.names): a = sk.parent[i]; Rp = sk.R[a] if a >= 0 else np.eye(3); o.append(nm(b, 24) + struct.pack('<i3f4f', a, *(Rp.T @ (sk.head[i] - (sk.head[a] if a >= 0 else 0))), *quat(Rp.T @ sk.R[i])))
        for c in self.baked:
            assert len(c.name) < 24; o.append(nm(c.name, 24) + struct.pack('<fIII', c.T, int(c.loop), len(c.rot), len(c.events))); o.append(np.concatenate([c.rot, c.pos, c.scl], -1).astype('<f4').tobytes())
            for t, e in c.events: o.append(struct.pack('<f', t) + nm(e, 20))
        with open(os.path.join(where, 'foe.bytes'), 'wb') as h: h.write(b''.join(o))
        j = dict(id=self.id, title=self.title, card=self.card, floor=self.floor, size=self.size, radius=self.radius, height=self.height, accent=[round(float(x), 3) for x in self.accent], stride=self.stride, stats=self.stats, aim=self.aim, aimLimit=list(self.aimLimit), hit=self.hits, points=self.points)
        with open(os.path.join(where, 'foe.json'), 'w') as h: json.dump(j, h, indent=1)

    def install(self):
        """Copies the files into the game's folder with .meta files."""
        dst = os.path.join(OUT, self.id); os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(self.where)):
            if f in ('foe.bytes', 'foe.json') or (f.startswith('skin') and f.endswith('.png')): shutil.copyfile(os.path.join(self.where, f), os.path.join(dst, f)); meta(os.path.join(dst, f))
        q = dst
        while os.path.basename(q) != 'PlayableR23': meta(q); q = os.path.dirname(q)
        self.say('installed', dst)

    def main(self):
        a = sys.argv[1:]; import foekit_check
        self.build('--draft' in a, '--anim' in a); ok = foekit_check.check(self.where, self.ground)
        if '--look' in a: import foe_look; foe_look.everything(self.where); self.say('looked')
        if '--install' in a:
            if ok and '--draft' not in a: self.install()
            else: print('NOT INSTALLED: checks failed' if not ok else 'NOT INSTALLED: a draft')


# ------------------------------------------------------------------------------------------------ helpers
def meta(path):
    """Unity .meta next to a file or folder; keeps an existing one."""
    if os.path.exists(path + '.meta'): return
    g = hashlib.md5(('speed-pit:' + os.path.relpath(path, SPEED)).encode()).hexdigest()
    with open(path + '.meta', 'w') as h: h.write('fileFormatVersion: 2\nguid: %s\n%sDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n' % (g, 'folderAsset: yes\n' if os.path.isdir(path) else ''))


def _dense(q, step):
    q = np.asarray(q, float); L = np.linalg.norm(np.diff(q, axis=0), axis=1); s = np.r_[0, np.cumsum(L)]; n = max(2, int(s[-1] / step) + 1); w = np.linspace(0, s[-1], n); return np.stack([np.interp(w, s, q[:, i]) for i in range(3)], 1)


def _facezones(p):
    """Mesh edges between faces of different zones."""
    F, z = p.F, p.fz
    if (z == z[0]).all(): return []
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); k = np.tile(np.arange(len(F)), 3); o = np.lexsort((e[:, 1], e[:, 0])); e, k = e[o], k[o]; m = (e[1:] == e[:-1]).all(1) & (z[k[1:]] != z[k[:-1]]); return [p.V[a] for a in e[1:][m]]


def _borders(S, zt, V, F, coats, names, of):
    """Points on the lines where two zones of a sculpt meet."""
    z = zt[S(V, True)[1]]; T = z[F]; m = (T != T[:, :1]).any(1)
    if not m.any(): return np.zeros((0, 3))
    T, F = T[m], F[m]; X, on = [], []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        d = T[:, a] != T[:, b]; A, B = V[F[:, a]].copy(), V[F[:, b]].copy(); za = T[:, a]
        for _ in range(7): M = (A + B) / 2; s = zt[S(M, True)[1]] == za; A = np.where(s[:, None], M, A); B = np.where(s[:, None], B, M)
        X.append((A + B) / 2); on.append(d)
    X, on = np.array(X), np.array(on); out = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        k = on[i] & on[j]; n = 8
        for w in np.linspace(0, 1, n): out.append(X[i][k] * (1 - w) + X[j][k] * w)
    lw = np.array([of(names[c]).line for c in range(len(names))]); q = np.concatenate(out)
    if (lw == 0).any(): c = zt[S(q, True)[1]]; q = q[lw[c] > 0]
    return S.snap(q, 1)


def _split(v, f, L):
    """Splits edges longer than L (keeps the mesh closed)."""
    for _ in range(4):
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); u, inv = np.unique(np.sort(e, 1), axis=0, return_inverse=True); inv = inv.ravel(); long = np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1) > L
        if not long.any(): break
        mid = np.full(len(u), -1); mid[long] = len(v) + np.arange(long.sum()); v = np.r_[v, (v[u[long, 0]] + v[u[long, 1]]) / 2]; m = mid[inv].reshape(3, -1).T; out = []
        for t, q in zip(f, m):
            k = (q >= 0).sum(); a, b, c = t
            if k == 0: out.append((a, b, c)); continue
            x, y, z = q
            if k == 3: out += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]; continue
            while (x < 0) if k == 1 else (z >= 0): a, b, c, x, y, z = b, c, a, y, z, x
            out += [(a, x, c), (x, b, c)] if k == 1 else [(a, x, c), (x, y, c), (x, b, y)]
        f = np.array(out, np.int64)
    return v, f


def _clean(v, f, tol):
    """Welds points closer than tol, drops dead triangles."""
    t = cKDTree(v); p = t.query_pairs(tol, output_type='ndarray'); m = np.arange(len(v))
    for a, b in p[np.lexsort((p[:, 1], p[:, 0]))] if len(p) else []:
        while m[a] != a: a = m[a]
        while m[b] != b: b = m[b]
        m[max(a, b)] = min(a, b)
    for i in range(len(m)): m[i] = m[m[i]]
    f = m[f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(-1, 3)


def _heal(a, F):
    """Points hidden inside other parts take the light of their visible neighbors."""
    a = a.copy(); hid = a < .12; e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]
    for _ in range(3):
        if not hid.any(): break
        m = hid[e[:, 0]] & ~hid[e[:, 1]]; s = np.bincount(e[m, 0], a[e[m, 1]], len(a)); c = np.bincount(e[m, 0], minlength=len(a)); k = hid & (c > 0); a[k] = s[k] / c[k] * .8; hid &= ~k
    return a


def _paint_eye(t, name, at, R, r, flat, iris, irisr, pupil, slit, veins, ring):
    m = t.at(name); L = (t.P - at) @ R; x, y, z = L[:, 0] / r, L[:, 1] / r, L[:, 2]; f = m * (z > 0); d = np.hypot(x, y); e = t.texel / r; s = lambda q: np.clip(.5 - q / e, 0, 1); d = np.where(z > 0, d, 9)                      # noqa: E731
    if veins:
        rng = np.random.default_rng(5)
        for i in range(veins): a = rng.uniform(0, TAU); q = [R @ (np.array([np.cos(a + k * rng.normal(0, .10)) * h, np.sin(a + k * rng.normal(0, .10)) * h, np.sqrt(max(1 - h * h, .01)) * flat]) * r) + at for k, h in enumerate(np.linspace(.96, irisr + .06, 4))]; t.stroke(q, r * .022, '#e2325a', on=name, taper=(0, .8))
        t.flush()
    t.fill(f * s(d - irisr), ring); t.fill(f * s(d - irisr * .86), iris); a = np.arctan2(y, x); t.fill(f * s(d - irisr * .86) * s(-(d - irisr * (.60 + .10 * np.sin(a * 13)))) * (y > -irisr), np.asarray(iris) * .62); pd = np.hypot(x / slit, y) - pupil; t.fill(f * s(pd * min(1, slit * 1.4)), '#0b0810'); t.fill(f * s(np.hypot(x - .26 * irisr - .06, y - .34 * irisr - .08) - .20 * irisr - .03), '#ffffff'); t.fill(f * s(np.hypot(x + .28 * irisr, y + .30 * irisr) - .09 * irisr), '#ffffff')
