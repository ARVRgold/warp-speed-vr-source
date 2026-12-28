"""foe_look: draws foe.bytes + skin.png the way the game does (FORMATS.md section 9), off screen.

    python foe_look.py <id or folder> [sheet] [clips] [read] [clip=idle,do_leap] [skin=b] [pose=open or pose=tell_leap:.6]
Writes look-sheet.png, look-clips.png, look-read.png next to foe.bytes. No picture named = all three.
clip=a,b draws only those clips, larger, into look-clip.png; pose=clip:seconds draws the sheet in that pose into look-pose.png."""
import os
import sys
import numpy as np
import moderngl
from PIL import Image, ImageDraw, ImageFont
from foekit_check import FoeFile

WORK = '/home/you/ashfall/campaign/speed/pit/foes'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
VS = """#version 330
in vec3 p; in vec3 n; in vec2 t; in vec4 c; uniform mat4 vp; uniform vec3 eye; uniform float hull; out vec3 N; out vec3 W; out vec2 T; out vec4 C;
void main() { float d = length(p - eye); vec3 q = p + normalize(n) * hull * 0.012 * (c.b * 255.0 / 128.0) * max(1.0, d / 6.0); gl_Position = vp * vec4(q, 1.0); N = n; W = p; T = t; C = c; }"""
FS = """#version 330
uniform sampler2D skin; uniform vec3 eye, L, R; uniform float hull, black; in vec3 N; in vec3 W; in vec2 T; in vec4 C; out vec4 o;
void main() {
  vec4 s = texture(skin, T); if (black > 0.5) { o = vec4(0.03, 0.03, 0.05, 1); return; } vec3 k = pow(s.rgb, vec3(2.2));
  if (hull > 0.0) { if (C.b < 0.01) discard; o = vec4(pow(k * 0.10, vec3(1.0 / 2.2)), 1); return; }
  vec3 n = normalize(N), v = normalize(eye - W); float a = C.r, w = dot(n, L) * 0.5 + 0.5, b = smoothstep(0.46, 0.54, w * a);
  vec3 base = k * R * mix(0.42 * vec3(0.85, 0.80, 1.10), vec3(1.0), b); float rim = smoothstep(0.62, 0.80, 1.0 - dot(n, v)) * b * 0.35, sh = s.a * smoothstep(0.92, 0.95, dot(n, normalize(L + v))) * 0.8;
  o = vec4(pow(mix(base + rim * R + sh, k * 1.15, C.g), vec3(1.0 / 2.2)), 1); }"""


class Look:
    def __init__(self, w, h, samples=8):
        self.c = moderngl.create_context(standalone=True, backend='egl'); c = self.c; self.w, self.h = w, h; self.ms = c.framebuffer([c.renderbuffer((w, h), 4, samples=samples)], c.depth_renderbuffer((w, h), samples=samples)); self.fb = c.framebuffer([c.renderbuffer((w, h), 4)]); self.pr = c.program(VS, FS); self.tex = {}; self.white = c.texture((1, 1), 4, b'\xff\xff\xff\x00')

    def skin(self, path):
        if path not in self.tex: im = Image.open(path).convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); t = self.c.texture(im.size, 4, im.tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 4.; self.tex[path] = t
        return self.tex[path]

    def start(self, eye, target, fov, back=(.36, .40, .46), light=(1, 1, 1), box=None, ortho=None):
        """Camera; box = (x, y, w, h) pixels of the picture, y from the top."""
        c = self.c; self.ms.use(); x, y, w, h = box or (0, 0, self.w, self.h); c.viewport = (x, self.h - y - h, w, h); c.scissor = c.viewport; c.clear(*back, 1.); c.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.front_face = 'cw'
        e, t = np.asarray(eye, float), np.asarray(target, float); f = t - e; f /= np.linalg.norm(f); r = np.cross([0, 1., 0], f); r /= np.linalg.norm(r); u = np.cross(f, r); V = np.eye(4); V[:3, :3] = r, u, f; V[:3, 3] = -V[:3, :3] @ e; fa = max(80., 3 * np.linalg.norm(t - e)); n = fa / 1600; k = 1 / np.tan(np.radians(fov) / 2)
        Pm = np.zeros((4, 4)); Pm[0, 0] = k * h / w; Pm[1, 1] = k; Pm[2, 2] = (fa + n) / (fa - n); Pm[2, 3] = -2 * fa * n / (fa - n); Pm[3, 2] = 1
        if ortho: Pm = np.diag([2 / (ortho * w / h), 2 / ortho, .02, 1.])
        L = -.30 * r + .86 * u - .40 * f; self.eye = e; self.vp = Pm @ V; p = self.pr; p['vp'].write(self.vp.T.astype('f4').tobytes()); p['eye'] = tuple(e); p['L'] = tuple(L / np.linalg.norm(L)); p['R'] = tuple(light)

    def mesh(self, P, N, UV, C, F, tex, outline=True, black=0.):
        a = np.zeros(len(P), [('p', 'f4', 3), ('n', 'f4', 3), ('t', 'f4', 2), ('c', 'u1', 4)]); a['p'], a['n'], a['t'], a['c'] = P, N, UV, C; vb = self.c.buffer(a.tobytes()); ib = self.c.buffer(F.astype('u4').tobytes()); va = self.c.vertex_array(self.pr, [(vb, '3f 3f 2f 4f1', 'p', 'n', 't', 'c')], ib); tex.use(0); self.pr['black'] = black; self.pr['hull'] = 0.; self.c.cull_face = 'back'; va.render()
        if outline and not black: self.pr['hull'] = 1.; self.c.cull_face = 'front'; va.render()
        va.release(); vb.release(); ib.release()

    def foe(self, f, clip='idle', frame=0, pos=(0, 0, 0), yaw=0., letter='', black=0., scale=1.):
        c = f.clips[clip]; M = c['M'][min(frame, len(c['M']) - 1)]; X = M @ f.inv; w = f.W / 255.; P1 = np.c_[f.P, np.ones(len(f.P))]; P = np.zeros((len(f.P), 3)); N = P.copy()
        for k in range(4): A = X[f.B[:, k]]; P += np.einsum('nij,nj->ni', A[:, :3], P1) * w[:, k:k + 1]; B = np.linalg.inv(X[:, :3, :3] + 1e-9 * np.eye(3)).transpose(0, 2, 1) if k == 0 else B; N += np.einsum('nij,nj->ni', B[f.B[:, k]], f.N) * w[:, k:k + 1]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); y = np.radians(yaw); R = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]]); self.mesh(P @ R.T * scale + pos, N @ R.T, f.UV, f.C, f.F, self.skin(os.path.join(f.where, 'skin%s.png' % ('_' + letter if letter else ''))), True, black); return P

    def flat(self, quads):
        """Plain colored quads: [(4 corners, color)]."""
        for q, col in quads: q = np.asarray(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); n /= np.linalg.norm(n); t = self.c.texture((1, 1), 4, bytes(int(v * 255) for v in col) + b'\x00'); self.mesh(q, np.repeat(n[None], 4, 0), np.zeros((4, 2)), np.full((4, 4), (255, 0, 0, 0)), np.array([[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]]), t, False); t.release()

    def read(self): self.c.scissor = None; self.c.copy_framebuffer(self.fb, self.ms); return Image.frombytes('RGB', (self.w, self.h), self.fb.read(components=3)).transpose(Image.FLIP_TOP_BOTTOM)


def label(im, xy, text, size=18, fill='#fff', back='#15121c'):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size); b = d.textbbox(xy, text, font=f); d.rectangle([b[0] - 4, b[1] - 3, b[2] + 4, b[3] + 3], fill=back); d.text(xy, text, font=f, fill=fill)


def bounds(f, clips=None):
    q = np.concatenate([f.pose(c, k)[::5] for c in (clips or ['idle']) for k in range(0, len(f.clips[c]['a']), 4)]); return q.min(0), q.max(0)


def eyeat(c, dist, yaw, pitch): y, p = np.radians(yaw), np.radians(pitch); return c + dist * np.array([np.sin(y) * np.cos(p), np.sin(p), np.cos(y) * np.cos(p)])


def floor(L, y=0., r=3., col=(.27, .30, .36)): L.flat([([(-r, y, -r), (-r, y, r), (r, y, r), (r, y, -r)], col)])


def sheet(f, letter='', clip='idle', frame=0, name='look-sheet.png'):
    """Front, three-quarter, side, back, the face large, and the black silhouette."""
    S = 640; L = Look(S * 4, S * 2 + 120); lo, hi = bounds(f, [clip]); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) * .5; fov = 26; d = r / np.sin(np.radians(fov / 2)) * .86; low = lo[1] > -.05
    for i, (yaw, p) in enumerate(((0, 6), (38, 12), (90, 6), (180, 10))): L.start(eyeat(c, d, yaw, p), c, fov, box=(i * S, 0, S, S)); (floor(L, 0, r * 3) if low else None); L.foe(f, clip, frame, letter=letter)
    a = f.j['aim'] or 'head'; h = f.clips[clip]['M'][frame][f.bones.index(a), :3, 3] if a in f.bones else c; m = [f.bones.index(b) for b in f.bones if b.startswith('eye')]; h = np.mean([f.clips[clip]['M'][frame][k, :3, 3] for k in m], 0) if m else h; V0 = f.pose(clip, frame); b = f.bones.index(a) if a in f.bones else -1; own = V0[(f.B[:, 0] == b)] if b >= 0 else V0[:0]; h = h if m or not len(own) else (own.min(0) + own.max(0)) / 2; T = h * .85 + c * .15
    for i, yaw in enumerate((14, -40)): L.start(eyeat(T, d * .55, yaw, 5), T, fov, box=(i * (S + 60), S, S + 60, S + 120)); L.foe(f, clip, frame, letter=letter)
    x = 2 * (S + 60); w = (S * 4 - x) // 2
    for i, yaw in enumerate((20, 90)): L.start(eyeat(c, d * 1.1, yaw, 4), c, fov, (.80, .76, .66), box=(x + i * w, S, w, S + 120)); L.foe(f, clip, frame, black=1.)
    im = L.read(); label(im, (10, 8), '%s  %s  %.2f m  %d triangles%s' % (f.j['id'], f.j['title'], f.j['size'], len(f.F), '  skin_' + letter if letter else ''), 22); im.save(os.path.join(f.where, name)); L.c.release(); return im


def strips(f, names=None, name='look-clips.png', S=200, n=8, yaw=52):
    """Eight moments of every clip in a row; red = the frame an event falls on."""
    names = names or list(f.clips); W = 150; lo, hi = bounds(f); H = len(names) * S; base = np.linalg.norm(hi - lo); L = None; pages = []; rows = max(1, min(len(names), 8000 // S))
    for s in range(0, len(names), rows):
        part = names[s:s + rows]; L = Look(W + n * S, len(part) * S, 4)
        for i, c in enumerate(part):
            F = len(f.clips[c]['a']); a, b = bounds(f, [c]); mid = (a + b) / 2; r = max(np.linalg.norm(b - a), base * .9) * .5; d = r / np.sin(np.radians(12)) * .95
            for k in range(n): fr = int(round(k * (F - 1) / (n - 1))) if not f.clips[c]['loop'] else int(k * (F - 1) / n); L.start(eyeat(mid, d, yaw, 8), mid, 24, box=(W + k * S, i * S, S, S), back=(.34, .38, .44) if (k + i) % 2 else (.36, .40, .47)); (floor(L, 0, r * 2.2) if a[1] > -.12 * base else None); L.foe(f, c, fr)
        im = L.read(); D = ImageDraw.Draw(im)
        for i, c in enumerate(part):
            q = f.clips[c]; F = len(q['a']); label(im, (6, i * S + 8), c, 15); label(im, (6, i * S + 32), '%.2f s%s' % (q['T'], ' loop' if q['loop'] else ''), 12); [label(im, (6, i * S + 52 + 18 * e), '%s %.2f' % (x, t), 12, '#ffb0c0') for e, (t, x) in enumerate(q['ev'][:7])]
            D.line([(0, i * S), (im.width, i * S)], fill='#15121c', width=2)
        L.c.release(); pages.append(im)
    im = pages[0]
    if len(pages) > 1: im = Image.new('RGB', (pages[0].width, sum(p.height for p in pages))); y = 0; [(im.paste(p, (0, sum(q.height for q in pages[:i])))) for i, p in enumerate(pages)]
    im.save(os.path.join(f.where, name)); return im


def human(L, x, z):
    """A 1.8 m person as plain blocks."""
    T = lambda x0, x1, y0, y1: [((x + x0, y0, z), (x + x0, y1, z), (x + x1, y1, z), (x + x1, y0, z)), (.62, .60, .66)]                # noqa: E731
    L.flat([T(-.17, -.02, 0, .85), T(.02, .17, 0, .85), T(-.21, .21, .85, 1.45), T(-.31, -.23, .75, 1.43), T(.23, .31, .75, 1.43), T(-.05, .05, 1.45, 1.52), T(-.10, .10, 1.52, 1.80)])


def readable(f, clips=None, name='look-read.png'):
    """At 3, 8 and 15 m in a dim colored room, pixels as on the headset (25 per degree), in idle and at the end of its first tell; right: enlarged."""
    S = 700; tl = [c for c in f.clips if c.startswith('tell_')][:1]; ps = [('idle', 0)] + [(c, 999) for c in tl]; L = Look(S * 3, S * len(ps)); 
    lo, hi = bounds(f); up = 1.2 if lo[1] < -.2 else 0.
    for r, (c, fr) in enumerate(ps):
        for i, d in enumerate((3, 8, 15)):
            Rm = np.array([1., .74, .42]) * .62; y0 = min(1.0, (lo[1] + hi[1]) / 2 + .25 + up); L.start((0, 1.65, d), (0, y0, 0), 44 if d < 5 else 28, back=(.05, .04, .05), light=tuple(Rm), box=(i * S, r * S, S, S)); w, h, b = 3.2, 4.2, -6.
            L.flat([([(-w, 0, b), (-w, 0, 16), (w, 0, 16), (w, 0, b)], (.42, .36, .28)), ([(-w, 0, b), (-w, h, b), (-w, h, 16), (-w, 0, 16)], (.50, .44, .22)), ([(w, 0, b), (w, h, b), (w, h, 16), (w, 0, 16)], (.40, .42, .26)), ([(-w, 0, b), (-w, h, b), (w, h, b), (w, 0, b)], (.52, .34, .24)), ([(-w, h, b), (-w, h, 16), (w, h, 16), (w, h, b)], (.2, .18, .2))]); human(L, -1.0 - (hi[0] - lo[0]) / 2 if d > 5 else -.8, 0); L.foe(f, c, fr, pos=(.35, up, 0))
    im = L.read()
    for r, (c, fr) in enumerate(ps): [label(im, (i * S + 8, r * S + 8), '%s at %d m' % (c, d)) for i, d in enumerate((3, 8, 15))]
    im.save(os.path.join(f.where, name)); L.c.release(); return im


def everything(where): f = FoeFile(where); sheet(f); strips(f); readable(f); [sheet(f, x[5:-4], name='look-sheet_%s.png' % x[5:-4]) for x in sorted(os.listdir(where)) if x.startswith('skin_')]


if __name__ == '__main__':
    a = sys.argv[1:]; w = a[0] if os.path.isdir(a[0]) else os.path.join(WORK, a[0]); f = FoeFile(w); o = dict(x.split('=') for x in a[1:] if '=' in x); k = [x for x in a[1:] if '=' not in x]
    if 'clip' in o: strips(f, o['clip'].split(','), 'look-clip.png', 300)
    if 'pose' in o: c, _, t = o['pose'].partition(':'); sheet(f, o.get('skin', ''), c, f.at(c, float(t or 0)), 'look-pose.png')
    if not k and not ({'clip', 'pose'} & set(o)): everything(w)
    if 'sheet' in k: sheet(f, o.get('skin', ''))
    if 'clips' in k: strips(f)
    if 'read' in k: readable(f)
