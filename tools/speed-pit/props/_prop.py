"""_prop: foekit for things (tools, doors, pick-ups, shots, scenery) of THE PIT. Same three files, installed to Pit/Props/<id>/.

    from _prop import *
    f = Prop('pan', 'FRYING PAN', kind='hand', floor=2, size=.7, need='clang', light=(-.3, .6, -.7))      ... bones, parts, coats, clips as in FOEKIT.md ...
    f.main()          python props/pan.py [--draft] [--anim] [--look] [--install]      pictures: campaign/speed/pit/props/<id>/look-*.png
kind   'hand' (origin = middle of the grip, +Y thumb, +Z knuckles; judged from the player's eyes), 'shot' (origin in the middle, flies +Z), 'thing' (stands or floats), 'door', 'scene'
two    0, 1, 2: both faces of a flat thing are lit alike along that axis (pan, blade, record, door)
light  where the drawn light comes from in model space (a tool is not lit from above but from the side its owner sees)
The viewer below is the shader of the game (PitFoe.shader), line by line."""
import json
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import numpy as np
from PIL import Image
import foekit
import foekit_paint
import foe_look
from foekit import *                                                                                                              # noqa: F401,F403
from foekit import Foe, Mesh, Soft, Chain, merge, meta, pipe, rounded, globe                                                                   # noqa: F401
from foekit_check import FoeFile

PROPS = foekit.SPEED + '/Assets/StreamingAssets/PlayableR23/Pit/Props'
SHOW = '/home/you/ashfall/campaign/speed/pit/props'
foekit.CACHE = '/tmp/foekit/props'
A = lambda *v: np.array(v, float)                                                                                                  # noqa: E731
BUDGET = dict(hand=(3000, 7000, 1024), shot=(150, 600, 256), thing=(300, 4000, 1024), door=(1500, 7000, 1024), scene=(500, 14000, 2048))

_shade = foekit_paint.Texels.shade


def shade(self):
    """The kit's drawn shadow, with the light from where this thing is really looked at."""
    d = getattr(self.foe, 'light', None)
    if d is None: return _shade(self)
    d = np.asarray(d, float) / np.linalg.norm(d); b = foekit_paint.DRAWN; v = np.cross(d, b); s, c = np.linalg.norm(v), d @ b; K = foekit.about(v, np.degrees(np.arctan2(s, c))) if s > 1e-6 else np.eye(3); N, lam = self.N, self.lam; Q = N.copy()
    if self.foe.two is not None: Q[:, self.foe.two] = np.abs(Q[:, self.foe.two]) * np.sign(d[self.foe.two] or 1)
    self.N = Q @ K.T; self.lam = Q @ d; _shade(self); self.N, self.lam = N, lam


foekit_paint.Texels.shade = shade
_width = foekit_paint.Texels.width


def width(self, P, N=None, k=1.):
    """Pen pressure that may differ by place: Prop(penf=f(P) -> factor), thin on a face, fat on a canopy."""
    w = _width(self, P, N, k); g = getattr(self.foe, 'penf', None); return w if g is None or not len(P) else w * g(P)


foekit_paint.Texels.width = width


class Prop(Foe):
    def __init__(self, id, title, card='', kind='hand', floor=0, size=.5, height=None, radius=None, tex=None, need='', light=None, wide=None, open_=1., extra=None, tris=None, show=None, fps=20, penf=None, weld=(), two=None, **kw):
        kw.setdefault('stride', 0.); kw.setdefault('outline', .55 if kind == 'hand' else 1.); super().__init__(id, title, card, floor=floor, size=size, radius=radius or size * .3, height=height or size, tex=tex or BUDGET[kind][2], stats=dict(hp=1, speed=0), kind=kind, ground=False, **kw)
        self.fps, self.penf, self.weld, self.two = fps, penf, weld, two; self.need, self.light, self.wide, self.open_, self.extra, self.budget, self.where, self.show = ['idle'] + need.split(), light, wide, open_, dict(extra or {}), tris or BUDGET[kind][:2], os.path.join(SHOW, id), show; self.default = {} if kind not in ('hand', 'shot') else dict(grime=0.)

    def eye(self, name, *a, **kw):
        super().eye(name, *a, **kw)
        for b in [name] + [c + (name[3:] if name.startswith('eye') else name) for c in ('lid', 'low')]:                           # eyes this small drown in contact shade: keep them clean
            for q in {b, b[:-1] + 'R' if b.endswith('L') else b}:
                for r in self.parts:
                    if r.name == q: r.dens = kw.get('dens', 1.3)                                                                  # the kit gives lids only density 1
                if q in self.coats_: self.coats_[q].ao = .25; self.coats_[q].grime = 0

    def coat(self, zone, color, **kw): return super().coat(zone, color, **{**self.default, **kw})

    def ao(self, P, N, rays=64, reach=.32): return 1 - (1 - super().ao(P, N, rays, reach)) * self.open_                             # open_ < 1: less dark inside (a canopy its owner looks into)

    def contact_points(self):
        for q, own in super().contact_points(): yield (q if own > 0 else q[:0]), own                                                   # contact=0 means none, also for coarse texels

    def still(self, *names):
        """One-frame clips (two equal frames) for things that do not move by themselves."""
        for n in names or ['idle']: self.clip(n, .1, loop=True)

    def _geometry(self):
        super()._geometry()
        for p in self.parts:
            if p.name.split('#')[0] in getattr(self, 'turned', ()): p.flip = True                                                 # mirrored and turned: winding as a mirror image, bones already right
        for g in self.weld:                                                                                                       # parts that share a rim get one normal there, so the hull stays shut
            q = [p for p in self.parts if p.name in g]; V = np.concatenate([p.V for p in q]); N = np.concatenate([p.N for p in q]); _, i = np.unique(np.round(V / 1e-5), axis=0, return_inverse=True); i = i.ravel(); m = np.zeros((i.max() + 1, 3)); np.add.at(m, i, N); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); o = 0
            for p in q: p.N = m[i[o:o + len(p.V)]]; o += len(p.V)

    def _clips(self): import foekit_anim; a = foekit_anim.FPS; foekit_anim.FPS = self.fps; super()._clips(); foekit_anim.FPS = a

    def deepen(self, k, *names):
        """Lids of a flat eye stand further out, so that a coarse ball does not poke through them."""
        for n in names: p = self.get(n); c = np.asarray(self.sk.head[self.sk.i(n)]); m = p.mesh; p.mesh = Mesh(c + (m.V - c) * (1, 1, k), m.F, m.st, [c + (q - c) * (1, 1, k) for q in m.lines], m.zone)

    def both(self, bones=None):
        """A door has two sides: everything made so far once more, turned round (same paint). bones: front bone -> bone that carries its twin (made here when missing: 'b_' + name)."""
        bones = self.twin = dict(bones or {}); self.turned = set(); T = lambda m: m.at(deg=(0, 180, 0)); back = lambda V: V * (-1, 1, -1); have = list(self.sk.names)   # noqa: E731

        def to(b):
            if b not in bones: h = self.sk.head[self.sk.i(b)]; bones[b] = b if abs(h[0]) < 1e-6 and abs(h[2]) < 1e-6 else 'b_' + b
            n = bones[b]
            if n not in self.sk.names: i = self.sk.i(b); q = self.sk.parent[i]; q = self.sk.names[q] if isinstance(q, (int, np.integer)) else q; self.bone(n, to(q) if q else None, back(np.asarray(self.sk.head[i])))
            return n
        [to(b) for b in have]

        class Turn(Soft):
            """Weights of a turned part: the original's rule asked at the place it came from."""
            def __init__(self, w, flip): self.w, self.flip = w, flip

            def __call__(self, sk, V, part):
                q = back(V) * ((-1, 1, 1) if self.flip else 1); w = self.w; W = w(sk, q, part) if isinstance(w, (Soft, Chain)) else np.zeros((len(V), len(sk.names)))
                if not isinstance(w, (Soft, Chain)):
                    for b, k in w(q).items(): W[:, sk.i(b)] += k
                O = np.zeros_like(W)
                for i, n in enumerate(sk.names):
                    if W[:, i].any(): O[:, sk.i(bones[own(n) if self.flip else n])] += W[:, i]
                return O
        own = self._other                                                                                                         # a mirrored part hangs on the other side's bone before it is turned
        for p in list(self.parts):
            r, x = (p.share, p.xf) if p.share is not None else (p, None); w, fl = p.weights, p.flip; q = self._copy(r, 'z' + p.name, (lambda m, x=x: T(x(m))) if x else T, False); q.weights = to(own(w) if fl else w) if isinstance(w, str) else Turn(w, fl)
            if fl: self.turned.add(q.name)

    def painted_lid(self, t, eye, low=None, high=None, color='#888888', r=None, sag=.10):
        """A lid that is only paint on the ball (flat eyes): below `low` and above `high`, as shares of the ball's radius; ink along its edge."""
        for n, at, R, r0, *_ in self.eyes:
            if n != eye: continue
            q = (t.P - at) @ R; x, y = q[:, 0] / r0, q[:, 1] / r0; m = t.at(eye)
            for lim, s in ((low, 1), (high, -1)):
                if lim is None: continue
                d = s * (y - lim - s * sag * (x * x - .5) * 1.4) * r0; t.fill(m * t.edge(d), color); s > 0 and t.fill(m * t.line(d, .0065 * self.pen / .0085), '#0e0a14')

    def ways(self, p, b, rot=(0, 0, 0), move=(0, 0, 0), size=None, lag=None):
        """The same move on both sides of a door."""
        for n, s in ((b, 1), (self.twin.get(b, b), -1)):
            if s < 0 and n == b: break
            p.rot(n, rot[0] * s, rot[1], rot[2] * s); p.move(n, move[0] * s, move[1], move[2] * s)
            if size is not None: p.size(n, *np.broadcast_to(size, 3))

    def write(self, where):
        super().write(where); p = os.path.join(where, 'foe.json'); j = json.load(open(p)); j.update(kind=self.kind, triangles=int(len(self.data['F'])))
        if self.wide: j['wide'] = self.wide
        j.update(self.extra); json.dump(j, open(p, 'w'), indent=1)

    def install(self):
        import shutil
        dst = os.path.join(PROPS, self.id); os.makedirs(dst, exist_ok=True)
        for f in sorted(os.listdir(self.where)):
            if f in ('foe.bytes', 'foe.json') or (f.startswith('skin') and f.endswith('.png')): shutil.copyfile(os.path.join(self.where, f), os.path.join(dst, f)); meta(os.path.join(dst, f))
        q = dst
        while os.path.basename(q) != 'PlayableR23': meta(q); q = os.path.dirname(q)
        r = os.path.join(SHOW, 'READY.txt'); have = open(r).read().split() if os.path.exists(r) else []
        if self.id not in have: open(r, 'a').write(self.id + '\n')
        self.say('installed', dst)

    def main(self):
        while len(self.sk.names) < 4: self.bone('pad%d' % len(self.sk.names), None if not self.sk.names else self.sk.names[0], (0, 0, 0))     # the file has four weights per vertex
        a = sys.argv[1:]; self.build('--draft' in a, '--anim' in a); ok = check(self)
        if '--look' in a: look_at(FoeFile(self.where), self); self.say('looked')
        if '--install' in a:
            if ok and '--draft' not in a: self.install()
            else: print('NOT INSTALLED:', 'checks failed' if not ok else 'a draft')
        return ok


_plate = foekit.plate


def plate(outline, *a, **kw):
    """The kit's plate; an outline with doubled points (corners of path()) is cleaned first, or the triangles run out."""
    q = np.asarray(outline, float)[:, :2]; keep = [0]
    for i in range(1, len(q)):
        if np.linalg.norm(q[i] - q[keep[-1]]) > 2e-4: keep.append(i)
    if np.linalg.norm(q[keep[-1]] - q[0]) < 2e-4: keep.pop()
    return _plate(q[keep], *a, **kw)


def shells(m, a, b):
    """A sheet(.., zones=(a, b)) cut into its two sides, so that each can have its own texel density (weld them in Prop)."""
    z = np.array(m.zone); out = []
    for n in (a, b): F = m.F[z == n]; u, i = np.unique(F, return_inverse=True); out.append(Mesh(m.V[u], i.reshape(-1, 3), m.st[u], m.lines if n == b else []))
    return out


def check(self):
    """Reads the files back: budget, closed hull, winding, normals, clips."""
    f = FoeFile(self.where); bad, note = [], []; P, F = f.P, f.F; lo, hi = self.budget; T = len(F)
    if T > hi: bad.append('%d triangles, budget %d' % (T, hi))
    if T < lo: note.append('%d triangles, could use %d' % (T, lo))
    im = Image.open(os.path.join(self.where, 'skin.png'))
    if im.mode != 'RGBA' or im.size[0] != im.size[1] or im.size[0] % 4: bad.append('skin %s %s' % (im.mode, im.size))
    if not (np.isfinite(P).all() and np.isfinite(f.N).all() and all(np.isfinite(c['a']).all() for c in f.clips.values())): bad.append('numbers that are not finite')
    if len(P) > 65535 or len(f.bones) > 48 or any(p >= i for i, p in enumerate(f.parent)) or (f.W.sum(1) != 255).any() or f.UV.min() < 0 or f.UV.max() > 1: bad.append('format')
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); a = np.linalg.norm(n, axis=1); wrong = ((n * f.N[F].sum(1)).sum(1) < 0) & (a > 1e-9); w = a[wrong].sum() / a.sum()
    if w > .01: bad.append('%.1f %% wound the wrong way' % (w * 100))
    u, inv = np.unique(np.round(P / 1e-5), axis=0, return_inverse=True); G = inv.ravel()[F]; vol = np.einsum('ij,ij->i', np.cross(P[F[:, 0]], P[F[:, 1]]), P[F[:, 2]]).sum() / 6
    if vol < 0: bad.append('inside out')
    e = np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; op = ~np.isin(e[:, 0] * len(u) + e[:, 1], e[:, 1] * len(u) + e[:, 0])
    if op.mean() > .02: bad.append('%.1f %% open edges' % (op.mean() * 100))
    m = np.zeros((len(u), 3)); np.add.at(m, inv.ravel(), f.N); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); tear = ((m[inv.ravel()] * f.N).sum(1) < .97).mean()
    if tear > (.02 if self.kind == 'shot' else .01): bad.append('%.1f %% split normals' % (tear * 100))
    for c in self.need:
        if c not in f.clips: bad.append('clip missing: ' + c)
    for c, d in f.clips.items():
        if d['loop'] and np.linalg.norm(f.pose(c, 0) - f.pose(c, 999), axis=1).max() > .004 * f.j['size']: bad.append(c + ': the loop does not close')
    if self.kind == 'door':                                                                                                       # open means: nothing left in the opening
        q = f.pose('open', 999); w = self.wide / 2; stay = (np.abs(q[:, 0]) < w - .002) & (q[:, 1] > .002) & (q[:, 1] < self.height - .002)
        if stay.any(): bad.append('open leaves %d vertices in the opening' % stay.sum())
        if np.percentile(np.linalg.norm(f.pose('shut', 999) - f.pose('idle', 0), axis=1), 90) > .01: bad.append('shut does not end shut')   # lids and hands may differ, leaves not
    lo_, hi_ = P.min(0), P.max(0); print('CHECK %s: %d vertices, %d triangles, %d bones, clips %s, skin %d (%d kB), box x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f' % ((f.j['id'], len(P), T, len(f.bones), ' '.join('%s %.2f' % (c, d['T']) for c, d in f.clips.items()), im.size[0], os.path.getsize(os.path.join(self.where, 'skin.png')) // 1024) + sum([(lo_[i], hi_[i]) for i in range(3)], ())))
    for x in note: print('   note  ' + x)
    for x in bad: print('   BAD   ' + x)
    if not bad: print('   all good')
    return not bad


# ------------------------------------------------------------------------------------------------ pictures
VS = """#version 330
in vec3 p; in vec3 n; in vec2 t; in vec4 c; uniform mat4 vp; uniform vec3 eye; uniform float hull; out vec3 N; out vec3 V; out vec2 T; out vec4 C;
void main() { vec3 q = p; if (hull > 0.0) q += normalize(n) * 0.012 * c.b * 1.992 * clamp(length(p - eye) * 0.22, 0.35, 3.2); gl_Position = vp * vec4(q, 1.0); N = n; V = eye - p; T = t; C = c; }"""
FS = """#version 330
uniform sampler2D skin; uniform vec3 R; uniform float hull, black; in vec3 N; in vec3 V; in vec2 T; in vec4 C; out vec4 o;
void main() {
  vec4 s = texture(skin, T); if (black > 0.5) { o = vec4(0.03, 0.03, 0.05, 1); return; } vec3 k = pow(s.rgb, vec3(2.2));
  if (hull > 0.0) { o = vec4(pow(k * 0.10, vec3(1.0 / 2.2)), 1); return; }
  vec3 n = normalize(N), v = normalize(V), fl = normalize(vec3(v.x, 0, v.z) + 1e-4), sd = vec3(fl.z, 0, -fl.x), l = normalize(vec3(0, 0.86, 0) + fl * 0.40 + sd * 0.30);
  float b = smoothstep(0.46, 0.54, (dot(n, l) * 0.5 + 0.5) * C.r); vec3 base = k * R * mix(0.42 * vec3(0.85, 0.80, 1.10), vec3(1.0), b);
  float rim = smoothstep(0.62, 0.80, 1.0 - clamp(dot(n, v), 0.0, 1.0)) * b * 0.35 * (0.25 + 0.75 * clamp(dot(k, vec3(0.33)) * 2.4, 0.0, 1.0)), sh = s.a * smoothstep(0.92, 0.95, dot(n, normalize(l + v))) * 0.8;
  o = vec4(pow(mix(base + rim * R + sh * R, k * 1.15, C.g), vec3(1.0 / 2.2)), 1); }"""


class Look(foe_look.Look):
    def __init__(self, w, h, samples=8): a, b = foe_look.VS, foe_look.FS; foe_look.VS, foe_look.FS = VS, FS; super().__init__(w, h, samples); foe_look.VS, foe_look.FS = a, b

    def start(self, eye, target, fov, back=(.36, .40, .46), light=(.88, .85, .82), box=None, up=(0, 1., 0)):
        import moderngl
        c = self.c; self.ms.use(); x, y, w, h = box or (0, 0, self.w, self.h); c.viewport = (x, self.h - y - h, w, h); c.scissor = c.viewport; c.clear(*back, 1.); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = 'cw'
        e, t = np.asarray(eye, float), np.asarray(target, float); f = t - e; f /= np.linalg.norm(f); r = np.cross(up, f); r /= np.linalg.norm(r); u = np.cross(f, r); V = np.eye(4); V[:3, :3] = r, u, f; V[:3, 3] = -V[:3, :3] @ e; n, fa = .03, 120.; k = 1 / np.tan(np.radians(fov) / 2)
        Pm = np.zeros((4, 4)); Pm[0, 0] = k * h / w; Pm[1, 1] = k; Pm[2, 2] = (fa + n) / (fa - n); Pm[2, 3] = -2 * fa * n / (fa - n); Pm[3, 2] = 1; self.eye = e; p = self.pr; p['vp'].write((Pm @ V).T.astype('f4').tobytes()); p['eye'] = tuple(e); p['R'] = tuple(light)

    def put(self, f, clip='idle', frame=0, pos=(0, 0, 0), R=None, scale=1., black=0., letter=''):
        """The thing, turned by a matrix."""
        c = f.clips[clip]; M = c['M'][min(frame, len(c['M']) - 1)]; X = M @ f.inv; w = f.W / 255.; P1 = np.c_[f.P, np.ones(len(f.P))]; P = np.zeros((len(f.P), 3)); N = P.copy(); B = X[:, :3, :3]
        for k in range(4): P += np.einsum('nij,nj->ni', X[f.B[:, k], :3], P1) * w[:, k:k + 1]; N += np.einsum('nij,nj->ni', B[f.B[:, k]], f.N) * w[:, k:k + 1]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); R = np.eye(3) if R is None else R; self.mesh(P @ R.T * scale + pos, N @ R.T, f.UV, f.C, f.F, self.skin(os.path.join(f.where, 'skin%s.png' % ('_' + letter if letter else ''))), True, black)

    def plain(self, m, color, pos=(0, 0, 0), R=None, outline=.5):
        """A mesh in one color (hands, floors)."""
        R = np.eye(3) if R is None else R; t = self.c.texture((1, 1), 4, bytes(int(v * 255) for v in color) + b'\x00'); N = foekit.vnormals(m.V, m.F); self.mesh(m.V @ R.T + pos, N @ R.T, np.zeros((len(m.V), 2)), np.full((len(m.V), 4), (255, 0, int(outline * 128), 0)), m.F, t, outline > 0); t.release()


def fist(side=1):
    """A gloved hand round the Y axis: thumb up, knuckles forward."""
    ms = []
    for i, y in enumerate((-.032, -.011, .011, .032)): a = np.radians(np.linspace(0, 240, 9)); r = .032 - .002 * abs(i - 1.5); ms.append(pipe(np.stack([np.cos(a) * r * 1.05, np.full(9, y), np.sin(a) * r], 1), .0105, 7, 12))
    ms.append(rounded((.028, .084, .085), .012, at=(.037, 0, -.028))); ms.append(pipe([(.036, .02, -.05), (.026, .046, -.028), (.006, .062, -.012)], [.014, .013, .011], 7, 7)); ms.append(pipe([(.036, 0, -.06), (.040, -.004, -.16)], [.031, .036], 9, 3)); m = merge(*ms); return m if side > 0 else m.flip()


HAND = dict(at=(.17, -.20, .40), deg=(28, -6, 0))


def eyes(L, f, box, clip='idle', frame=0, side=1, fov=62, target=None, hand=True, at=None, deg=None, light=(.88, .85, .82), back=(.33, .30, .27)):
    """What the player sees: the thing in his right (1) or left (-1) hand."""
    a = np.asarray(at or HAND['at'], float) * (side, 1, 1); d = np.asarray(deg or HAND['deg'], float) * (1, side, side); R = foekit.rot(d); V = f.pose(clip, frame); mid = a + R @ ((V.min(0) + V.max(0)) / 2); t = mid if target is None else np.asarray(target, float); L.start((0, 0, 0), t, fov, back=back, light=light, box=box); L.put(f, clip, frame, a, R)
    if hand: L.plain(fist(side), (.23, .22, .28), a, R)


def orbit(L, f, box, yaw, pitch=8, clip='idle', frame=0, zoom=1., fov=24, at=None, black=0., back=(.36, .40, .46), light=(.88, .85, .82), r=None, floor=None):
    V = f.pose(clip, frame); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2 if at is None else np.asarray(at, float); r = r or np.linalg.norm(hi - lo) * .5; d = r / np.sin(np.radians(fov / 2)) / zoom * .84; L.start(foe_look.eyeat(c, d, yaw, pitch), c, fov, back=back, box=box, light=light)
    if floor is not None: q = r * 4; L.flat([([(-q, floor, -q), (-q, floor, q), (q, floor, q), (q, floor, -q)], (.27, .30, .36))])
    L.put(f, clip, frame, black=black)


def flat_(self, quads):
    for q, col in quads: q = np.asarray(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); t = self.c.texture((1, 1), 4, bytes(int(v * 255) for v in col) + b'\x00'); self.mesh(q, np.repeat(n[None], 4, 0), np.zeros((4, 2)), np.full((4, 4), (255, 0, 0, 0)), np.array([[0, 1, 2], [0, 2, 3]]), t, False); t.release()


Look.flat = flat_


def look_at(f, p):
    """The sheets by kind."""
    show = p.show or {}; id = f.j['id']; tag = '%s  %d triangles  %.2f m' % (id, len(f.F), f.j['size'])
    if p.kind == 'hand':
        S, B = 600, 900; L = Look(S * 4, B + S); st = show.get('eyes', [('idle', 0, 1), ('idle', 0, -1)])
        for i, (c, t, side) in enumerate(st[:2]):
            k = dict(show.get('eye', {}))
            if side < 0 and k.get('target') is not None: k['target'] = np.asarray(k['target'], float) * (-1, 1, 1)
            eyes(L, f, (i * B, 0, B, B), c, f.at(c, t), side, **k)
        w = S * 4 - 2 * B; z = show.get('close', dict(yaw=200, pitch=18, zoom=1.6)); orbit(L, f, (2 * B, 0, w, B), **{**dict(fov=20), **z})
        for i, yaw in enumerate((270, 180, 90, 0)): orbit(L, f, (i * S, B, S, S), yaw, 6)
        im = L.read(); foe_look.label(im, (8, 8), tag, 20); [foe_look.label(im, (i * S + 8, B + 8), n, 14) for i, n in enumerate(('from -X (left)', 'from -Z (owner)', 'from +X', 'from +Z (foes)'))]; im.save(os.path.join(f.where, 'look-sheet.png')); L.c.release()
    elif p.kind == 'shot':
        S = 480; L = Look(S * 4, S * 2); fl = show.get('yaws', (0, 40, 90, 180))
        for i, yaw in enumerate(fl): orbit(L, f, (i * S, 0, S, S), yaw, 14)
        for i, d in enumerate((4, 10)): L.start((0, 1.6, d), (0, 1.4, 0), 19.2 if d > 5 else 19.2, box=(i * S, S, S, S), back=(.20, .17, .14)); [L.put(f, 'idle', 0, (x, 1.4 + .12 * k, 0), rot((40 * k, 60 * k - 60, 0))) for k, x in enumerate((-.7, 0, .7))]
        orbit(L, f, (2 * S, S, S, S), 215, -14); orbit(L, f, (3 * S, S, S, S), 20, 60); im = L.read(); foe_look.label(im, (8, 8), tag, 18); foe_look.label(im, (8, S + 8), '4 m, 25 px per degree', 14); foe_look.label(im, (S + 8, S + 8), '10 m', 14); im.save(os.path.join(f.where, 'look-sheet.png')); L.c.release()
    else:
        S = 640; L = Look(S * 4, S * 2); fl = 0. if f.pose('idle', 0)[:, 1].min() > -.02 else None; cl, fr = show.get('pose', ('idle', 0)); fr = f.at(cl, fr)
        for i, v in enumerate(show.get('views', ((0, 6), (35, 14), (90, 6), (180, 8)))): orbit(L, f, (i * S, 0, S, S), v[0], v[1], cl, fr, floor=fl, zoom=v[2] if len(v) > 2 else show.get('zoom', 1.))
        z = show.get('close', dict(yaw=20, pitch=10, zoom=1.9)); orbit(L, f, (0, S, S * 2, S), floor=fl, **{**dict(clip=cl, frame=fr), **z}); z = show.get('close2', dict(yaw=-50, pitch=25, zoom=1.7)); orbit(L, f, (S * 2, S, S, S), floor=fl, **{**dict(clip=cl, frame=fr), **z}); d = show.get('far', 8); y = f.j['height'] / 2; L.start((0, 1.65, d), (0, min(1.2, y), 0), 38, box=(S * 3, S, S, S), back=(.16, .13, .12), light=(.62, .46, .26)); L.flat([([(-4, 0, -6), (-4, 0, 12), (4, 0, 12), (4, 0, -6)], (.42, .36, .28))]); foe_look.human(L, -1.0 - f.j['radius'], 0) if False else None; L.put(f, cl, fr, (0, show.get('lift', 0. if fl == 0. else 1.), 0)); im = L.read(); foe_look.label(im, (8, 8), tag, 20); foe_look.label(im, (S * 3 + 8, S + 8), '%d m, dim room' % d, 14); im.save(os.path.join(f.where, 'look-sheet.png')); L.c.release()
    more = show.get('more')
    if more:                                                                                                                      # any other views: dict(clip, t, yaw, pitch, zoom, at) or dict(eyes=1, clip, t, side, deg, at, fov, target)
        S = 700; L = Look(S * len(more), S)
        for i, m in enumerate(more): m = dict(m); c, t = m.pop('clip', 'idle'), m.pop('t', 0); (eyes(L, f, (i * S, 0, S, S), c, f.at(c, t), **m) if m.pop('eyes', 0) else orbit(L, f, (i * S, 0, S, S), clip=c, frame=f.at(c, t), **m))
        L.read().save(os.path.join(f.where, 'look-more.png')); L.c.release()
    cl = [c for c in f.clips if len(f.clips[c]['a']) > 3]
    if cl:
        S, n = 260, 8; L = Look(n * S, len(cl) * S, 4); yaw, pt, zz = (tuple(show.get('strip', (205, 14) if p.kind == 'hand' else (28, 10))) + (1.,))[:3]; box = [f.pose(c, k) for c in cl for k in range(0, len(f.clips[c]['a']), 3)]; lo, hi = np.min([b.min(0) for b in box], 0), np.max([b.max(0) for b in box], 0); lo, hi = (np.asarray(v, float) for v in show.get('stripbox', (lo, hi)))
        for i, c in enumerate(cl):
            for k in range(n): F = len(f.clips[c]['a']); fr = int(round(k * (F - 1) / (n - 1))); m = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2; L.start(foe_look.eyeat(m, r / np.sin(np.radians(12)) * .8 / zz, yaw, pt), m, 24, box=(k * S, i * S, S, S), back=(.34, .38, .44) if (k + i) % 2 else (.36, .40, .47)); L.put(f, c, fr)
        im = L.read(); [foe_look.label(im, (6, i * S + 6), '%s %.2f s %s' % (c, f.clips[c]['T'], ' '.join('%s %.2f' % (x, t) for t, x in f.clips[c]['ev'])), 13) for i, c in enumerate(cl)]; im.save(os.path.join(f.where, 'look-clips.png')); L.c.release()
