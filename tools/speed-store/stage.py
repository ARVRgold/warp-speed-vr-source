"""stage: one camera, one light and any number of the game's own figures, drawn large for the store pictures.

Reads the files the game reads: foes and props of THE PIT (foe.bytes, any moment of any clip, any bone turned further),
mascots (Appearance/*.meshbin, arms, legs and head posed freely, hands closed with the game's own finger skeleton) and
gliders. The light follows PitFoe.shader (two tones, violet shadow, hard shine) and adds two colored edge lights.
Everything is left handed like Unity: x right, y up, z forward."""
import json, os, struct, sys
import numpy as np, moderngl
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SPEED = os.path.abspath(os.path.join(HERE, '..', '..'))
for q in ('speed-pit', 'speed-models', 'speed-outfits'): sys.path.insert(0, os.path.join(SPEED, 'tools', q))
from foekit_check import FoeFile
from foekit_anim import globals_
from scipy.spatial.transform import Rotation as Ro
from scipy.spatial import cKDTree
import avatar_render as AR
import glider_kit as GK
R23 = os.path.join(SPEED, 'Assets/StreamingAssets/PlayableR23'); PIT = os.path.join(R23, 'Pit'); LOOK = os.path.join(R23, 'Appearance'); HW = os.path.join(R23, 'HandsWeapons')
WINGS = '/home/you/ashfall/campaign/speed/v030/gliders/work/stage'

VS = """#version 330
in vec3 p; in vec3 n; in vec2 t; in vec4 c; uniform mat4 vp; uniform vec3 eye; uniform float hull, px; out vec3 N; out vec3 W; out vec2 T; out vec4 C;
void main() { float d = length(p - eye); vec3 q = p + normalize(n) * hull * px * d * c.b; gl_Position = vp * vec4(q, 1.0); N = n; W = p; T = t; C = c; }"""
FS = """#version 330
uniform sampler2D skin; uniform vec3 eye, L, sun, shade, rimA, rimB, A, B; uniform float hull, flatc, dots, gain; uniform vec3 ink, haze; uniform float fog; in vec3 N; in vec3 W; in vec2 T; in vec4 C; out vec4 o;
void main() {
  vec4 s = texture(skin, T); vec3 k = pow(s.rgb, vec3(2.2));
  if (hull > 0.0) { if (C.b < 0.01) discard; o = vec4(mix(ink, haze, fog), 1); return; }
  vec3 n = normalize(N), v = normalize(eye - W); if (!gl_FrontFacing) n = -n; float w = (dot(n, L) * 0.5 + 0.5) * C.r;
  vec2 g = mat2(.7071, -.7071, .7071, .7071) * gl_FragCoord.xy / dots; vec2 h = fract(g) - .5; float dot_ = .5 - length(h);
  float edge = smoothstep(0.40, 0.60, w); float b = dots > 0.5 ? smoothstep(-.04, .04, edge - (.5 - dot_ * .9)) : smoothstep(.46, .54, w); b = mix(b, edge, .25);
  float f = 1.0 - max(dot(n, v), 0.0); float ra = smoothstep(.30, .42, f * max(dot(n, A), 0.0)), rb = smoothstep(.30, .42, f * max(dot(n, B), 0.0));
  float sh = s.a * smoothstep(0.92, 0.95, dot(n, normalize(L + v))) * 0.8;
  vec3 col = k * gain * mix(shade, sun, b) + sh; col = mix(col, k * 1.25 * gain, C.g); col += (rimA * ra + rimB * rb) * (.35 + .65 * k) * C.a;
  col = mix(col, haze, fog); o = vec4(pow(clamp(col, 0., 1.), vec3(1.0 / 2.2)), 1); }"""


def ypr(yaw=0., pitch=0., roll=0.):
    """Unity's Euler order: roll, then pitch, then yaw. Degrees."""
    return Ro.from_euler('YXZ', [yaw, pitch, roll], degrees=True).as_matrix()


class Mesh:
    """Triangles in world space with one texture. C = ambient, glow, line width, edge light."""
    def __init__(s, P, N, UV, C, F, tex): s.P, s.N, s.UV, s.C, s.F, s.tex = np.asarray(P, float), np.asarray(N, float), np.asarray(UV, float), np.asarray(C, float), np.asarray(F), tex
    def moved(s, at=(0, 0, 0), R=np.eye(3), k=1.): return Mesh(s.P @ R.T * k + np.asarray(at, float), s.N @ R.T, s.UV, s.C, s.F, s.tex)


def moved(ms, at=(0, 0, 0), R=np.eye(3), k=1.): return [m.moved(at, R, k) for m in ms]


# ---------------------------------------------------------------- foes and props
_foes = {}


class Foe:
    def __init__(s, id):
        w = os.path.join(PIT, 'Foes', id); w = w if os.path.isdir(w) else os.path.join(PIT, 'Props', id)
        if id not in _foes: _foes[id] = FoeFile(w)
        s.f, s.w = _foes[id], w

    def pose(s, clip='idle', t=0., turn=None, size=None, hide=(), skin=None, line=1.):
        """turn: bone -> (x, y, z) degrees on top of the clip; size: bone -> factor. Returns meshes in the foe's own space and the bones."""
        f = s.f; c = f.clips[clip]; x = np.clip(t / max(c['T'], 1e-6), 0, 1) * (len(c['a']) - 1); i = int(x); j = min(i + 1, len(c['a']) - 1); a = (c['a'][i] if x - i < .5 else c['a'][j]).copy()
        for b, d in (turn or {}).items(): k = f.bones.index(b); a[k, :4] = (Ro.from_quat(a[k, :4]) * Ro.from_euler('YXZ', [d[1], d[0], d[2]], degrees=True)).as_quat()
        for b, d in (size or {}).items(): a[f.bones.index(b), 7:] *= d
        M = globals_(a[None, :, :4], a[None, :, 4:7], a[None, :, 7:], f.parent)[0]; X = M @ f.inv; w = f.W / 255.; P1 = np.c_[f.P, np.ones(len(f.P))]; P = np.zeros((len(f.P), 3)); N = P.copy(); Bi = np.linalg.inv(X[:, :3, :3] + 1e-9 * np.eye(3)).transpose(0, 2, 1)
        for k in range(4): P += np.einsum('nij,nj->ni', X[f.B[:, k]][:, :3], P1) * w[:, k:k + 1]; N += np.einsum('nij,nj->ni', Bi[f.B[:, k]], f.N) * w[:, k:k + 1]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); C = f.C / 255.; C = np.c_[C[:, 0], C[:, 1], C[:, 2] * 2 * line, np.ones(len(C))]; F = f.F
        if hide: bad = np.isin(f.B[:, 0], [f.bones.index(b) for b in hide]); F = F[~bad[F].any(1)]
        s.M = {b: M[k] for k, b in enumerate(f.bones)}; return [Mesh(P, N, f.UV, C, F, os.path.join(s.w, skin or 'skin.png'))]


# ---------------------------------------------------------------- the hand of the game, closed
class Hand:
    def __init__(s, side):
        s.side = side; s.d = json.load(open(os.path.join(HW, side + '-articulation.json'))); s.bake = np.array(s.d['bake']).reshape(4, 4); s.bind = np.array([np.array(j['inverseBind']).reshape(4, 4) for j in s.d['joints']]); s.node = [j['node'] for j in s.d['joints']]
        b = open(os.path.join(HW, side + '.meshbin'), 'rb').read(); nv, ni, _ = struct.unpack_from('<iii', b, 8); v = np.frombuffer(b, '<f4', nv * 8, 20).reshape(nv, 8).astype(float); s.UV = v[:, 6:]; s.F = np.frombuffer(b, '<i4', ni, 20 + nv * 32).reshape(-1, 3).astype(int); q = s.d['parts'][0]
        s.P = np.array(q['positions']).reshape(-1, 3); s.N = np.array(q['normals']).reshape(-1, 3); s.W = np.array(q['weights']).reshape(-1, 4); s.J = np.array(q['jointIndices']).reshape(-1, 4); assert len(s.P) == nv, (len(s.P), nv)

    def pose(s, name='grip', close=1.):
        out = []
        for n in s.d['nodes']:
            q = np.array(n['rotation'], float)
            if n['animated']: a, b = np.array(n['opened'], float), np.array(n[name], float); b = b if a @ b > 0 else -b; q = a + (b - a) * close
            m = np.eye(4); m[:3, :3] = Ro.from_quat(q).as_matrix() * np.array(n['scale']); m[:3, 3] = n['position']; out.append(m if n['parent'] < 0 else out[n['parent']] @ m)
        M = np.array([out[i] for i in s.node]) @ s.bind; B = np.einsum('vk,vkab->vab', s.W, M[s.J]); P = (np.einsum('vab,vb->va', B, np.c_[s.P, np.ones(len(s.P))]) @ s.bake.T)[:, :3]; N = np.einsum('vab,vb->va', B[:, :3, :3], s.N) @ s.bake[:3, :3].T; return P, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


# ---------------------------------------------------------------- mascots
def soft_normals(P, F):
    """Normals shared by all points at one place, for a closed ink line."""
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P); [np.add.at(N, F[:, k], n) for k in range(3)]; key = np.round(P * 2000).astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, N); N = S[inv]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


REST = dict(hipL=(-.105, .91, 0), hipR=(.105, .91, 0), kneeL=(-.12, .51, .02), kneeR=(.12, .51, .02), footL=(-.13, .12, -.015), footR=(.13, .12, -.015), shL=(-.205, 1.47, 0), shR=(.205, 1.47, 0), elL=(-.25, 1.17, -.03), elR=(.25, 1.17, -.03), wrL=(-.27, .93, .07), wrR=(.27, .93, .07))
nrm = lambda v: np.asarray(v, float) / np.linalg.norm(v)


def bend(a, c, l1, l2, pole):
    """Elbow or knee between a and c for two bones of the given lengths, bent toward pole."""
    a, c = np.asarray(a, float), np.asarray(c, float); d = c - a; D = np.linalg.norm(d); D2 = min(D, (l1 + l2) * .999); d = d / D; c = a + d * D2; x = (l1 * l1 - l2 * l2 + D2 * D2) / (2 * D2); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = np.asarray(pole, float) - a; p = p - d * (p @ d); return a + d * x + nrm(p) * h, c


class Mascot:
    def __init__(s, id):
        s.id = id; s.prof = json.load(open(os.path.join(LOOK, id + '.json'))); s.parts = AR.read_meshbin(os.path.join(LOOK, id + '.meshbin')); s.pts = {}
        for p in s.parts: s.pts.setdefault(p['name'], []).append(p['pos'])
        s.pts = {k: np.concatenate(v) for k, v in s.pts.items()}

    def pose(s, j=None, head=(0, 0, 0), lean=(0, 0, 0), hands=None, headk=1., line=1.):
        """j: joints that differ from REST, in the body's space; knees and elbows left out are found by themselves (elL=pole with key 'elL?').
        head, lean: (pitch, yaw, roll) of the head on the neck and of everything above the belt. hands: side -> (finger pose, forward, up) or None for the way of the forearm."""
        J = {k: np.array(v, float) for k, v in REST.items()}; j = dict(j or {}); L = ypr(lean[1], lean[0], lean[2]); belt = np.array([0, .95, 0]); up = lambda q: (np.asarray(q, float) - belt) @ L.T + belt
        for k in ('shL', 'shR'): J[k] = up(J[k])
        for k, v in j.items():
            if k in J: J[k] = np.array(v, float)
        for S in 'LR':
            for a, b, c, l1, l2, pole in (('sh' + S, 'el' + S, 'wr' + S, .31, .28, (0, -1, -.6)), ('hip' + S, 'knee' + S, 'foot' + S, .40, .39, (0, 0, 1.5))):
                if b not in j: p = np.array(j.get(b + '?', J[a] + np.array(pole, float) + (.5 if S == 'R' else -.5) * np.array([1, 0, 0.]))); J[b], J[c] = bend(J[a], J[c], l1, l2, p)
        s.J = J; I = np.eye(3); T = {'Jacket': ((0, 1.20, 0), I, (1, .55, 1)), 'ChestPlate': ((0, 1.24, .17), I, (1, 1, 1)), 'Belt': ((0, .91, 0), I, (1, 1, 1))}; xf = {}
        for k, (at, R, sc) in T.items(): xf[k] = (up(at) if k != 'Belt' else np.array(at, float), (L if k != 'Belt' else I), np.array(sc, float))
        neck = np.array([0, 1.50, -.02]); H = L @ ypr(head[1], head[0], head[2]); at = up(neck); xf['AvatarHead'] = (at - H @ (neck * headk) + H @ np.array([0, 0, -.025]), H, np.ones(3) * headk)
        for S, sd in (('L', -1), ('R', 1)):
            for lab, a, b, d in (('Thigh', 'hip', 'knee', .14), ('Shin', 'knee', 'foot', .115)):
                a, b = J[a + S], J[b + S]; al = nrm(b - a); x = np.array([1., 0, 0]) - al * al[0]; x = nrm(x) if np.linalg.norm(x) > 1e-3 else np.array([0, 0, 1.]); xf[S + lab] = ((a + b) / 2, AR.look_rotation(np.cross(x, al), al), np.array([d, np.linalg.norm(b - a), d]))
            al = nrm(J['foot' + S] - J['knee' + S]); fwd = j.get('toe' + S); fwd = nrm(fwd) if fwd is not None else nrm(np.array([0, 0, 1.]) - al * al[2] * .8 + np.array([0, .0, .05])); R = AR.look_rotation(fwd, -al); xf[S + 'Boot'] = (J['foot' + S] + R @ np.array([0, -.04, .045]), R, np.ones(3))
            for lab, a, b, d in (('UpperArm', 'sh', 'el', .105), ('Forearm', 'el', 'wr', .085)): lf, lt = AR.span(s.pts[S + lab]); xf[S + lab] = AR.fit_segment(lf, lt, J[a + S], J[b + S], d)
        out = []
        for p in s.parts:
            at, R, sc = xf.get(p['name'], (np.zeros(3), I, np.ones(3))); F = np.asarray(p['idx']).reshape(-1, 3); P = (p['pos'] * sc) @ R.T + at; n = (p['nrm'] / sc) @ R.T; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); m = s.prof['materials'][p['mi']]; out += s._mesh(P, n, p['uv'], F, m, line)
        for S, side in (('L', 'left'), ('R', 'right')):
            h = (hands or {}).get(S, ('grip', None, None)); 
            if h is None: continue
            P, N = HANDS[side].pose(h[0], h[3] if len(h) > 3 else 1.); w = np.array(s.prof[side + 'Wrist']); fwd = nrm(h[1]) if h[1] is not None else nrm(J['wr' + S] - J['el' + S]); u = np.array(h[2], float) if h[2] is not None else np.array([0, 1., 0]); u = nrm(u - fwd * (u @ fwd)); R = np.stack([np.cross(u, fwd), u, fwd], 1); s.J['palm' + S] = J['wr' + S] + R @ (np.array([0, -.035, .075]) - w * 0); out += s._mesh((P - w) @ R.T + J['wr' + S], N @ R.T, HANDS[side].UV, HANDS[side].F, s.prof['materials'][1], line * .9)
        return out

    def _mesh(s, P, N, UV, F, m, line):
        """The body with its occlusion in the points; what glows gets its own light."""
        ao = LOADED(m['occlusion'], 'g', LOOK); em = LOADED(m['emission'], 'max', LOOK) if m['emission'] else None; pick = lambda a: a[np.clip(((1 - UV[:, 1]) * a.shape[0]).astype(int), 0, a.shape[0] - 1), np.clip((UV[:, 0] * a.shape[1]).astype(int), 0, a.shape[1] - 1)]
        g = pick(em) if em is not None else np.zeros(len(P)); return [Mesh(P, N, UV, np.c_[np.clip(.35 + .75 * pick(ao), 0, 1), np.clip(g * 1.5, 0, 1), np.full(len(P), line), np.ones(len(P))], F, os.path.join(LOOK, m['baseColor'])), Mesh(P, soft_normals(P, F), UV, np.c_[np.ones(len(P)), np.zeros(len(P)), np.full(len(P), line), np.zeros(len(P))], F, None)]


_maps = {}
def LOADED(name, how, root):
    if (name, how) not in _maps: a = np.asarray(Image.open(os.path.join(root, name)).convert('RGB'), float) / 255; _maps[name, how] = a[..., 1] if how == 'g' else a.max(-1)
    return _maps[name, how]
HANDS = {q: Hand(q) for q in ('left', 'right')}


# ---------------------------------------------------------------- gliders
def glider(id, primary=None, accent=None, line=1.):
    """Open wings in the glider's space: pilot below, nose toward +z."""
    import glider_render as GR
    out = []; hx = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if id == 'delta': P, K = GR.delta(); F = np.arange(len(P)).reshape(-1, 3); return [Mesh(P, soft_normals(P, F), np.zeros((len(P), 2)), np.c_[np.ones(len(P)), np.zeros(len(P)), np.full(len(P), line), np.ones(len(P))], F, ('points', K))]
    rg = GR.RIG[id]; a = hx(primary) if primary else rg[4]; b = hx(accent) if accent else rg[5]; al = np.asarray(Image.open(f'{WINGS}/{id}-albedo.png').convert('RGBA'), float) / 255; m = Image.open(f'{WINGS}/{id}-mask.png').convert('RGBA').resize(al.shape[1::-1], Image.LANCZOS); m = np.asarray(m, float) / 255
    c = al[..., :3]; c = c * (1 - m[..., :1]) + c * np.array(a) * 1.15 * m[..., :1]; c = c * (1 - m[..., 1:2]) + c * np.array(b) * 1.15 * m[..., 1:2]; tex = Image.fromarray((np.clip(np.c_[c.reshape(-1, 3) ** (1 / 1.0), (al[..., 3] * .8).reshape(-1)], 0, 1).reshape(al.shape) * 255).astype('u1'), 'RGBA')
    for n, (P, N, Q, col, F) in GK.read_bytes(f'{WINGS}/{id}.bytes').items(): P, N = P.astype(float), N.astype(float); one = np.ones(len(P)); out += [Mesh(P, N, Q, np.c_[one, 0 * one, line * one, one], F, tex), Mesh(P, soft_normals(P, F), Q, np.c_[one, 0 * one, line * one, 0 * one], F, None)]
    return out


# ---------------------------------------------------------------- drawing
class Stage:
    def __init__(s, w, h, over=2, samples=8):
        """w x h finished pixels, drawn `over` times larger."""
        s.w, s.h, s.k = w, h, over; W, H = w * over, h * over; c = s.c = moderngl.create_context(standalone=True, backend='egl'); samples = min(samples, c.info['GL_MAX_SAMPLES'] if 'GL_MAX_SAMPLES' in c.info else 8)
        s.ms = c.framebuffer([c.renderbuffer((W, H), 4, samples=samples)], c.depth_renderbuffer((W, H), samples=samples)); s.fb = c.framebuffer([c.renderbuffer((W, H), 4)]); s.pr = c.program(VS, FS); s.tex = {}; s.light()

    def light(s, L=(-.45, .80, -.40), sun=(1.05, 1.0, .94), shade=(.40, .33, .56), rimA=(1.0, .10, .35), rimB=(.05, .75, 1.0), A=(-.9, .25, .55), B=(.9, .25, .55), dots=7., gain=1.12, ink=(.004, .002, .008)): s.li = dict(L=L, sun=sun, shade=shade, rimA=rimA, rimB=rimB, A=A, B=B, dots=dots, gain=gain, ink=ink)

    def camera(s, eye, target, fov=50., roll=0., shift=(0, 0)):
        """fov = height of the picture in degrees; shift moves the picture in shares of its size (as a lens shift)."""
        e, t = np.asarray(eye, float), np.asarray(target, float); f = nrm(t - e); r = nrm(np.cross([0, 1., 0], f)); u = np.cross(f, r); a = np.radians(roll); r, u = r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a); V = np.eye(4); V[:3, :3] = r, u, f; V[:3, 3] = -V[:3, :3] @ e; n, fa = .05, 600.; k = 1 / np.tan(np.radians(fov) / 2)
        P = np.zeros((4, 4)); P[0, 0] = k * s.h / s.w; P[1, 1] = k; P[2, 2] = (fa + n) / (fa - n); P[2, 3] = -2 * fa * n / (fa - n); P[3, 2] = 1; P[0, 2] = 2 * shift[0]; P[1, 2] = 2 * shift[1]; s.vp = P @ V; s.eye = e; s.axes = (r, u, f); s.fov = fov

    def at(s, x, y, d):
        """The place that is seen at x, y (0..1 of the picture, y down) in depth d."""
        k = np.tan(np.radians(s.fov) / 2); r, u, f = s.axes; return s.eye + f * d + r * ((2 * x - 1) * k * s.w / s.h * d) + u * ((1 - 2 * y) * k * d)

    def seen(s, p): q = s.vp @ np.r_[p, 1.]; return (q[0] / q[3] + 1) / 2, (1 - q[1] / q[3]) / 2

    def _tex(s, t):
        key = t if isinstance(t, (str, type(None))) else id(t)
        if key not in s.tex:
            im = Image.new('RGBA', (1, 1), (255, 255, 255, 0)) if t is None else (Image.open(t) if isinstance(t, str) else t); has = im.mode == 'RGBA'; im = im.convert('RGBA')
            if not has: im.putalpha(40)
            if isinstance(t, str) and os.sep + 'Appearance' in t: im.putalpha(30)
            im = im.transpose(Image.FLIP_TOP_BOTTOM); g = s.c.texture(im.size, 4, im.tobytes()); g.build_mipmaps(); g.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); g.anisotropy = 16.; s.tex[key] = g; s.keep = getattr(s, 'keep', []) + [t]
        return s.tex[key]

    def draw(s, meshes, line=2.4, fog=0., haze=(0, 0, 0), light=None):
        """One figure (or group) as an RGBA picture of w x h; line = width of the ink in finished pixels at 1440 height."""
        c = s.c; s.ms.use(); c.viewport = (0, 0, s.w * s.k, s.h * s.k); c.clear(0, 0, 0, 0); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = 'cw'; p = s.pr; li = dict(s.li, **(light or {})); r, u, f = s.axes; w = lambda v: tuple(nrm(v[0] * r + v[1] * u + v[2] * f))
        def st(k, v):
            if k in p: p[k].value = v
        p['vp'].write(s.vp.T.astype('f4').tobytes()); st('eye', tuple(s.eye)); st('L', w(li['L'])); st('A', w(li['A'])); st('B', w(li['B'])); [st(k, tuple(li[k])) for k in ('sun', 'shade', 'rimA', 'rimB', 'ink')]; st('dots', li['dots'] * s.k); st('gain', li['gain']); st('fog', fog); st('haze', tuple(haze)); st('px', line * 2 * np.tan(np.radians(s.fov) / 2) / 1440.)
        for m in meshes:
            hull_only = m.tex is None; tex = m.tex; a = np.zeros(len(m.P), [('p', 'f4', 3), ('n', 'f4', 3), ('t', 'f4', 2), ('c', 'f4', 4)]); a['p'], a['n'], a['t'], a['c'] = m.P, m.N, m.UV, m.C; F = m.F
            if isinstance(tex, tuple): K = tex[1]; n = len(K) // 3; im = Image.fromarray((np.clip(np.c_[K[::3], np.full(n, .2)], 0, 1) * 255).astype('u1').reshape(1, n, 4), 'RGBA').resize((n, 2), Image.NEAREST); a['t'] = np.c_[(np.arange(len(K)) // 3 + .5) / n, np.full(len(K), .5)]; tex = im
            vb = c.buffer(a.tobytes()); ib = c.buffer(np.asarray(F).astype('u4').tobytes()); va = c.vertex_array(p, [(vb, '3f 3f 2f 4f', 'p', 'n', 't', 'c')], ib); own = any(q.tex is None and len(q.P) == len(m.P) for q in meshes)
            if not hull_only: s._tex(tex).use(0); st('hull', 0.); 
            if not hull_only:
                if isinstance(m.tex, tuple) or isinstance(m.tex, Image.Image): c.disable(moderngl.CULL_FACE)
                c.cull_face = 'back'; va.render(); c.enable(moderngl.CULL_FACE)
            if line > 0 and (hull_only or not own): st('hull', 1.); c.cull_face = 'front'; va.render()
            va.release(); vb.release(); ib.release()
        c.copy_framebuffer(s.fb, s.ms); im = np.frombuffer(s.fb.read(components=4), np.uint8).reshape(s.h * s.k, s.w * s.k, 4)[::-1].astype(np.float32) / 255
        if s.k > 1: im = im.reshape(s.h, s.k, s.w, s.k, 4).mean((1, 3))
        return im                                                                                                      # premultiplied, 0..1


def over(a, b):
    """b on top of a, both premultiplied."""
    return b + a * (1 - b[..., 3:])


def save(im, path, back=None):
    a = im if back is None else over(np.dstack([np.broadcast_to(np.asarray(back, np.float32), im.shape[:2] + (3,)), np.ones(im.shape[:2], np.float32)]), im); al = a[..., 3:]; rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-4), 0); q = (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + .5).astype('u1'); (Image.fromarray(q[..., :3]) if back is not None else Image.fromarray(q, 'RGBA')).save(path)
