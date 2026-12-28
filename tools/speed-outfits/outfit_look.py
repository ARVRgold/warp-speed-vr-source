"""outfit_look: draws finished kits (the files the game reads) off screen: podium, face, the pose of a friend in a match, black silhouettes,
5, 20 and 60 m at the headset's pixels, and the wearer's own arms.

    python outfit_look.py <kit or kit@SHIPPED> [...]      look-sheet.png, look-game.png next to the kit
    python outfit_look.py --line a b c@SHIPPED ...        one row of them, in color and black: line.png"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE)
for q in ('speed-models', 'speed-pit'): sys.path.insert(0, os.path.join(TOOLS, q))
import numpy as np
import moderngl
from PIL import Image, ImageDraw
import avatar_render as AR
import boss_kit as BK
from foe_look import label

STAGE = '/home/you/ashfall/campaign/speed/v040/characters/kits'
SHIPPED = os.path.join(os.path.dirname(TOOLS), 'Assets/StreamingAssets/PlayableR23/Appearance')
VS = "#version 330\nin vec3 p; in vec3 n; in vec2 t; uniform mat4 vp; out vec3 N; out vec3 W; out vec2 T; void main(){ gl_Position = vp * vec4(p, 1); N = n; W = p; T = t; }"
FS = """#version 330
in vec3 N; in vec3 W; in vec2 T; uniform sampler2D base, emi, occ; uniform vec3 eye, L, sun, sky, ground; uniform float energy, black, menu; out vec4 o;
void main(){ if (black > .5) { o = vec4(.03, .03, .05, 1); return; }
  vec3 n = normalize(N), v = normalize(eye - W), k = pow(texture(base, T).rgb, vec3(2.2)); float a = texture(occ, T).g, d = max(dot(n, L), 0.), s = pow(max(dot(n, normalize(L + v)), 0.), 22.) * .05;
  vec3 c = k * (mix(ground, sky, n.y * .5 + .5) * a + sun * d) + s * sun + pow(texture(emi, T).rgb, vec3(2.2)) * energy; if (menu > 0.) o = vec4(pow(min(c * menu, 1.), vec3(1. / 2.2)), 1); else o = vec4(pow(c / (1. + max(c - .8, 0.) * .5), vec3(1. / 2.2)), 1); }"""


class Kit:
    def __init__(self, spec):
        self.id, _, w = spec.partition('@'); self.root = SHIPPED if w == 'SHIPPED' else w or os.path.join(STAGE, self.id); self.prof = json.load(open(os.path.join(self.root, self.id + '.json'))); self.parts = AR.read_meshbin(os.path.join(self.root, self.id + '.meshbin')); self.pts = {}
        for p in self.parts: self.pts.setdefault(p['name'], []).append(p['pos'])
        self.pts = {k: np.concatenate(v) for k, v in self.pts.items()}

    def posed(self, pose='hang', gloves=True, hide=False, xf=None):
        xf = xf or BK.poses(self.pts, pose); out = []
        for p in self.parts:
            at, R, s = xf[p['name']]; I = np.asarray(p['idx']).reshape(-1, 3)
            if hide:                                                                                                              # what the wearer does not see of himself
                if p['name'] == 'AvatarHead': continue
                if p['name'] in ('Jacket', 'ChestPlate'): y = p['pos'][:, 1] * (.55 if p['name'] == 'Jacket' else 1) + (1.2 if p['name'] == 'Jacket' else 1.24); I = I[~(y > 1.435)[I].any(1)]
            n = (p['nrm'] / s) @ R.T; out.append(((p['pos'] * s) @ R.T + at, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), p['uv'], I, p['mi'], p['name']))
        if gloves and os.path.exists(os.path.join(self.root, self.id + '-glove-baseColor.png')):
            import struct
            for side, pre, f, key in ((-1, 'L', 'preview-menu-left.meshbin', 'leftWrist'), (1, 'R', 'preview-menu-right.meshbin', 'rightWrist')):
                b = open(os.path.join(SHIPPED, f), 'rb').read(); nv, ni, _ = struct.unpack_from('<iii', b, 8); v = np.frombuffer(b, '<f4', nv * 8, 20).reshape(nv, 8).astype(float); T = np.frombuffer(b, '<i4', ni, 20 + nv * 32).reshape(-1, 3); lf, lt = AR.span(self.pts[pre + 'Forearm']); el, wr = [BK.apply_xf(xf[pre + 'Forearm'], q[None])[0] for q in (lf, lt)]
                fwd = BK.nrm3(wr - el); fwd = BK.nrm3(fwd + np.array([0, -.25, .1])) if pose == 'hang' else fwd; up = np.array([side * 1., 0, .55]) if pose == 'hang' else np.array([0, 1., -.2]); up = BK.nrm3(up - fwd * (up @ fwd)); R = np.stack([np.cross(up, fwd), up, fwd], 1); out.append(((v[:, :3] - np.array(self.prof[key])) @ R.T + wr, v[:, 3:6] @ R.T, v[:, 6:8], T, 1, 'glove'))
        return out


class Cam:
    def __init__(self, w, h, samples=8):
        c = self.c = moderngl.create_context(standalone=True, backend='egl'); self.w, self.h = w, h; self.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=samples)], c.depth_renderbuffer((w, h), samples=samples)); self.fb = c.framebuffer([c.renderbuffer((w, h), 4)]); self.pr = c.program(VS, FS); self.tex = {}
        for i, q in enumerate(('base', 'emi', 'occ')): self.pr[q] = i

    def map(self, path, col=(255, 255, 255)):
        if path not in self.tex:
            im = Image.open(path).convert('RGB').transpose(Image.FLIP_TOP_BOTTOM) if path and os.path.isfile(path) else Image.new('RGB', (1, 1), col); t = self.c.texture(im.size, 3, im.tobytes(), alignment=1); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 4.; self.tex[path] = t
        return self.tex[path]

    def start(self, eye, target, fov=30, box=None, ortho=None, back=(.40, .43, .50), light=None, sun=(.92, .88, .80), sky=(.46, .50, .60), ground=(.26, .22, .28), clear=True):
        c = self.c; self.ms.use(); x, y, w, h = box or (0, 0, self.w, self.h); c.viewport = (x, self.h - y - h, w, h); c.scissor = c.viewport
        if clear: c.clear(*back, 1.)
        c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = 'cw'; c.cull_face = 'back'; e, t = np.asarray(eye, float), np.asarray(target, float); f = t - e; f /= np.linalg.norm(f); r = np.cross([0, 1., 0], f); r /= np.linalg.norm(r); u = np.cross(f, r); V = np.eye(4); V[:3, :3] = r, u, f; V[:3, 3] = -V[:3, :3] @ e; n, fa = .04, 120.; k = 1 / np.tan(np.radians(fov) / 2)
        P = np.zeros((4, 4)); P[0, 0] = k * h / w; P[1, 1] = k; P[2, 2] = (fa + n) / (fa - n); P[2, 3] = -2 * fa * n / (fa - n); P[3, 2] = 1
        if ortho: P = np.diag([2 / (ortho * w / h), 2 / ortho, .02, 1.])
        L = np.asarray(light, float) if light is not None else -.45 * r + .75 * u - .50 * f; p = self.pr; p['vp'].write((P @ V).T.astype('f4').tobytes()); p['eye'] = tuple(e); p['L'] = tuple(L / np.linalg.norm(L)); p['sun'] = tuple(sun); p['sky'] = tuple(sky); p['ground'] = tuple(ground)

    def kit(self, k, posed, pos=(0, 0, 0), yaw=0., black=0.):
        y = np.radians(yaw); R = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); f = lambda q: os.path.join(k.root, q) if q else ''                                                          # noqa: E731
        for P, N, UV, T, mi, name in posed:
            m = k.prof['materials'][mi]; self.map(f(m['baseColor'])).use(0); self.map(f(m['emission']) or 'none', (0, 0, 0)).use(1); self.map(f(m['occlusion']) or 'white').use(2); self.pr['energy'] = float(m['emissionEnergy']); self.pr['black'] = black
            vb = self.c.buffer(np.c_[P @ R.T + pos, N @ R.T, UV].astype('f4').tobytes()); ib = self.c.buffer(np.asarray(T).astype('u4').tobytes()); va = self.c.vertex_array(self.pr, [(vb, '3f 3f 2f', 'p', 'n', 't')], ib); va.render(); [q.release() for q in (va, vb, ib)]

    def read(self): self.c.scissor = None; self.c.copy_framebuffer(self.fb, self.ms); return Image.frombytes('RGB', (self.w, self.h), self.fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)


def around(c, d, yaw, pitch): y, p = np.radians(yaw), np.radians(pitch); return np.asarray(c, float) + d * np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)])


def sheet(k):
    """Podium: front, three quarters, side, back; face; silhouettes."""
    A = Cam(2000, 1500); P = k.posed(); c = (0, 1.0, 0)
    for i, y in enumerate((0, 35, 90, 180)): A.start(around(c, 5.2, y, 4), c, 25, (i * 500, 0, 500, 900)); A.kit(k, P)
    h = np.concatenate([q[0] for q in P if q[5] == 'AvatarHead']); hc = (h.min(0) + h.max(0)) / 2; r = min(max(np.ptp(h[:, 1]), np.ptp(h[:, 0])), .72)
    for i, y in enumerate((12, -50)): A.start(around(hc, 2.2, y, 3), hc, 2 * np.degrees(np.arctan(r * .60 / 2.2)), (i * 600, 900, 600, 600)); A.kit(k, P)
    for i, y in enumerate((0, 90)): A.start(around(c, 5.2, y, 0), c, 25, (1200 + i * 200, 900, 200, 600), back=(.86, .84, .80)); A.kit(k, P, black=1.)
    A.start(around((0, 1.12, -.05), 3.0, 205, 18), (0, 1.12, -.05), 30, (1600, 900, 400, 600)); A.kit(k, P); im = A.read(); im.save(os.path.join(out(k), 'look-sheet.png')); return im


def game(k):
    """The pose of a friend in a match (longer chest), distances, the wearer's arms."""
    A = Cam(2000, 1400); P = k.posed('game'); c = (0, 1.0, 0)
    for i, y in enumerate((0, 50, 180)): A.start(around(c, 5.2, y, 4), c, 25, (i * 460, 0, 460, 800)); A.kit(k, P)
    H = k.posed(FP, hide=True); eye = V(0, 1.68, .0); A.start(eye, eye + V(0, -.72, 1.), 66, (1380, 0, 620, 800)); A.kit(k, H); im = A.read(); x = 0
    for d in (5, 20, 60):                                                                                                        # 25 pixels per degree, enlarged to the same height
        B = Cam(200, 260); px = max(12, int(np.degrees(2 * np.arctan(1.3 / d)) * 25)); w = int(px * .9); B = Cam(w, px, 4)
        for j, (y, b) in enumerate(((20, 0.), (20, 1.), (160, 0.))): B.start(around((0, 1.0, 0), d, y, 2), (0, 1.0, 0), 2 * np.degrees(np.arctan(1.3 / d)), back=(.52, .50, .50) if b else (.30, .33, .42)); B.kit(k, P, black=b); im.paste(B.read().resize((222, 247 * 1), Image.NEAREST if d > 5 else Image.LANCZOS), (x, 800 + 0)); x += 222
    label(im, (8, 804), '5 m, 20 m, 60 m at 25 pixels per degree')
    C = Cam(2000, 350); Q = k.posed('hang')
    for i, y in enumerate((-90, -45, 0, 45, 135)): C.start(around((0, 1.35, 0), 3, y, 6), (0, 1.35, 0), 18, (i * 400, 0, 400, 350)); C.kit(k, Q)
    im.paste(C.read(), (0, 1050)); im.save(os.path.join(out(k), 'look-game.png')); return im


def proof(k):
    """What went wrong in the game once: the light of the menu's podium, 2.4 times a match, and what the wearer sees looking down."""
    A = Cam(2500, 1000); P = k.posed('game'); c = (0, 1.0, 0); A.pr['menu'] = 1.9
    for i, y in enumerate((0, -40, 180)): A.start(around(c, 5.2, y, 4), c, 25, (i * 500, 0, 500, 1000), back=(.35, .08, .24)); A.kit(k, P)
    A.pr['menu'] = 0.; H = k.posed('hang', hide=True); eye = V(0, 1.68, .12)
    for i, p in enumerate((-45, -65)): A.start(eye, eye + V(0, np.sin(np.radians(p)), np.cos(np.radians(p))), 80, (1500, 500 - i * 500, 1000, 500)); A.kit(k, H)
    im = A.read(); im.save(os.path.join(out(k), 'look-proof.png')); return im


def face(k, size=512, yaw=0., zoom=1.12):
    """The head alone as a sticker: 0..1 RGBA."""
    P = [q for q in k.posed(gloves=False) if q[5] == 'AvatarHead']; h = np.concatenate([q[0] for q in P]); c = (h.min(0) + h.max(0)) / 2; r = max(np.ptp(h[:, 1]), np.ptp(h[:, 0])) * zoom; A = Cam(size * 2, size * 2); im = []
    for back in ((0, 0, 0), (1, 1, 1)): A.start(around(c, 4, yaw, 2), c, ortho=r, back=back); A.kit(k, P); im.append(np.asarray(A.read().resize((size, size), Image.LANCZOS), float) / 255)
    a = 1 - np.clip((im[1] - im[0]).mean(-1), 0, 1); return np.concatenate([np.clip(im[0] / np.maximum(a, .02)[..., None], 0, 1), a[..., None]], -1)


def thumb(k, ground, path, S=768, yaw=-20.):
    """The menu card: head and chest as a sticker (ink line, paper rim) on rays and dots of one loud ink, like the other 35."""
    from scipy.ndimage import distance_transform_edt as edt
    P = k.posed(); h = np.concatenate([q[0] for q in P if q[5] == 'AvatarHead']); top, bot = h[:, 1].max(), 1.03; w = (top - bot) * 1.10; c = np.array([0, top + .055 * w - w / 2, 0]); A = Cam(S * 2, S * 2); im = []
    for back in ((0, 0, 0), (1, 1, 1)): A.start(around(c, 6, yaw, 0), c, ortho=w, back=back, sun=(1.02, .98, .90), sky=(.56, .60, .70)); A.kit(k, P); im.append(np.asarray(A.read().resize((S, S), Image.LANCZOS), float) / 255)
    a = 1 - np.clip((im[1] - im[0]).mean(-1), 0, 1); rgb = np.clip(im[0] / np.maximum(a, .02)[..., None], 0, 1); hx = lambda q: np.array([int(q[i:i + 2], 16) for i in (1, 3, 5)]) / 255.; ss = lambda u, v, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - u) / (v - u), 0, 1))      # noqa: E731
    g, ink, paper = hx(ground), hx('#17111C'), hx('#F1E7D0'); X, Y = np.meshgrid((np.arange(S) + .5) / S * 2 - 1, 1 - (np.arange(S) + .5) / S * 2); y0 = .10; r = np.hypot(X, Y - y0); ray = ss(-.03, .03, np.sin(np.arctan2(Y - y0, X) * 13 + .4))[..., None]; y = g * (1 - ray) + g * np.array([.70, .62, .78]) * ray
    e = .058; u, v = (X + Y) * .7071 / e, (X - Y) * .7071 / e; d = np.hypot(u - np.floor(u) - .5, v - np.floor(v) - .5); q = np.sqrt(np.clip(ss(.72, 1.45, r), 0, 1)) * .72; dots = (ss(q + .05, q - .05, d) * (q > .05) * .85)[..., None]; y = y * (1 - dots) + ink * dots
    n = edt(a < .5); line, rim = ss(8.5, 6.5, n), ss(19, 17, n); sh = .75 * np.roll(np.roll(rim, 13, 0), 9, 1)[..., None]; y = y * (1 - sh) + ink * sh
    for m, col in ((rim, paper), (line, ink)): y = y * (1 - m[..., None]) + col * m[..., None]
    y = (y * (1 - a[..., None]) + rgb * a[..., None]) * 255; Image.fromarray(np.clip(y + .5, 0, 255).astype('u1')).resize((256, 256), Image.LANCZOS).save(path, optimize=True)


FP = {s: (np.array([s * .27, 1.24, .12]), np.array([s * .13, 1.42, .36])) for s in (-1, 1)}


def V(*a): return np.array(a, float)
def out(k): return k.root if k.root != SHIPPED else os.path.dirname(STAGE)


def line(specs, name='line.png'):
    ks = [Kit(s) for s in specs]; n = len(ks); w = min(300, 3000 // n); A = Cam(w * n, 1000)
    for i, k in enumerate(ks):
        P = k.posed('hang')
        for j, b in enumerate((0., 1.)): A.start(around((0, 1.0, 0), 5.2, 18, 3), (0, 1.0, 0), 25, (i * w, j * 500, w, 500), back=(.86, .84, .80) if b else (.40, .43, .50)); A.kit(k, P, black=b)
    im = A.read(); [label(im, (i * w + 4, 4), k.id, 13) for i, k in enumerate(ks)]; f = os.path.join(os.path.dirname(STAGE), name); im.save(f); print(f)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--line': line(a[1:])
    else: [(sheet(k), game(k)) for k in map(Kit, a)]
