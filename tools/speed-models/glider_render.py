#!/usr/bin/env python3
"""Preview for the 0.3.0 gliders: the maths of SpeedGlider.shader in GLSL, and the fold table of SpeedGliderModels.cs.
  glider_render.py sheet  --out x.png            six rows: silhouette from behind at 40 m + painted views
  glider_render.py views  --ids baton --out x.png   above, below, pilot's view, behind
  glider_render.py states --ids baton --out x.png   folding frames, HEAT 0/.5/1, WARP
Change shader, C# table and this file together."""
import argparse, os, sys
import numpy as np, moderngl
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
STAGE = '/home/you/ashfall/campaign/speed/v030/gliders/work/stage'
IDS = ['delta', 'switchblade', 'sledgehammer', 'baton', 'amp_stack', 'mic_stand']
hx = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
VOLT, CRIMSON, VIOLET, CYAN, GOLD, ORANGE, INK = map(hx, ('C8FF00', 'FF1E56', '8A3FFC', '00F5D4', 'FFC41A', 'FF6A1A', '121018'))
# id: right wing pivot, fold axis, folded angle, fin (pivot, axis, angle), default primary, accent
RIG = {'switchblade': ((.105, .045, .27), (0, 1, 0), -119, None, hx('C4122F'), hx('F2ECDD')), 'sledgehammer': ((.16, .075, 0), (0, 0, 1), 96, None, hx('F2A900'), hx('E8E4DA')),
       'baton': ((.05, .02, 0), (0, 1, 0), 47, None, hx('9C1C3C'), hx('F5F0E4')), 'amp_stack': ((.24, -.02, -.02), (0, 1, 0), 72, None, hx('6A2FD0'), hx('F4EFE2')),
       'mic_stand': ((.05, .045, -.53), (-.21, .978, 0), 73, ((0, .115, -.53), (-1, 0, 0), 57), hx('FF1E56'), hx('C8FF00'))}

VS = '''#version 330
in vec3 p; in vec3 n; in vec2 uv; in vec4 col; uniform mat4 vp; uniform mat4 model; uniform vec4 state; uniform float whip; out vec3 wn; out vec3 wp; out vec2 q; out vec4 vc;
void main(){ vec3 o=p; float w=col.r*col.r*whip, a=.45+.55*state.z;
 o.x+=sin(state.y-col.g*7.5)*w*.20*a; o.y+=cos(state.y*.83-col.g*6.1)*w*.14*a; o.z+=col.b*.018*state.w*whip;
 wp=(model*vec4(o,1)).xyz; wn=mat3(model)*n; q=uv; vc=col; gl_Position=vp*vec4(wp,1); }'''
FS = '''#version 330
in vec3 wn; in vec3 wp; in vec2 q; in vec4 vc; uniform sampler2D albedo; uniform sampler2D mask; uniform vec3 eye; uniform vec4 primary; uniform vec4 accent; uniform vec4 state; uniform int mode; out vec4 o;
void main(){ if(mode==1){o=vec4(0,0,0,1);return;} if(mode==2){o=vec4(vc.rgb,1);return;}
 vec4 t=texture(albedo,q), m=texture(mask,q); vec3 c=t.rgb; c=mix(c,c*primary.rgb*1.15,m.r); c=mix(c,c*accent.rgb*1.15,m.g);
 vec3 n=normalize(wn), v=normalize(eye-wp); float up=n.y*.5+.5; vec3 light=mix(vec3(.66,.62,.64),vec3(.92,.94,.98),up)+.34*clamp(dot(n,normalize(vec3(.35,.85,.4))),0,1);
 vec3 r=reflect(-v,n); float hz=smoothstep(-.10,.10,r.y); vec3 env=mix(mix(vec3(.36,.30,.28),vec3(.10,.09,.11),clamp(-r.y*1.6,0,1)),mix(vec3(1.12,1.06,.98),vec3(.40,.52,.74),pow(clamp(r.y,0,1),.55)),hz);
 float f=pow(1-clamp(dot(n,v),0,1),4); vec3 lit=mix(c*light,c*env*1.30,t.a)+f*.16*env*(.35+t.a);
 lit=mix(lit,c*1.15,m.a);
 float h=m.b*(primary.a*.95+accent.a*1.35); vec3 ramp=clamp(vec3(h*2.4,h*1.25-.18,h*1.4-.75),0,1);
 lit=lit*(1-clamp(h*1.6,0,1))+ramp; lit+=accent.a*f*vec3(.9,.82,.70); o=vec4(clamp(lit,0,1),1); }'''


def aa(axis, deg):
    a = np.array(axis, float); a /= np.linalg.norm(a); t = np.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def about(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array(p) - R @ np.array(p); return M


def ease(gid, o):
    u = o - 1
    if gid == 'switchblade': return 1 + 2.4 * u ** 3 + 1.4 * u ** 2
    if gid == 'sledgehammer': return (o / .72) ** 2.2 if o < .72 else 1 - .07 * np.sin(np.pi * (o - .72) / .28)
    if gid == 'baton': return 1 + 2.0 * u ** 3 + 1.0 * u ** 2
    return o * o * (3 - 2 * o)


def delta():
    """SpeedGliderVisuals.BuildMeshes, flat triangles with vertex colours."""
    T, C = [], []; L = np.array([.35, .85, .4]); L /= np.linalg.norm(L); nose, tail = np.array([0, .05, 1.]), np.array([0, .02, -.72]); tip = lambda s: np.array([1.45 * s, .15, -.52])
    def tri(a, b, c, col, shade=True): n = np.cross(b - a, c - a); n = n / max(np.linalg.norm(n), 1e-9); k = .62 + .38 * max(0, n @ L) if shade else 1; T.append((a, b, c)); C.append(np.minimum(np.array(col) * k + (.04 if shade else 0), 1))
    def quad(a, b, c, d, col, shade=True): tri(a, b, c, col, shade); tri(a, c, d, col, shade)
    def sail(s, t, q): a = nose + (tip(s) - nose) * t; b = tail + (tip(s) - tail) * t; return a + (b - a) * q + np.array([0, .075 * (1 - t * .85) * 4 * q * (1 - q), 0])
    band = lambda t: CRIMSON if .17 <= t < .25 or .60 <= t < .67 else VOLT if .28 <= t < .32 or .70 <= t < .73 else (.05, .05, .06) if t >= .92 else hx('1B1824')
    for s in (-1, 1):
        for i in range(16):
            for j in range(4): a, c, d, e = sail(s, i / 16, j / 4), sail(s, (i + 1) / 16, j / 4), sail(s, (i + 1) / 16, (j + 1) / 4), sail(s, i / 16, (j + 1) / 4); quad(*((a, c, d, e) if s > 0 else (a, e, d, c)), band((i + .5) / 16))
    def tube(a, b, w, col):
        d = (b - a) / np.linalg.norm(b - a); x = np.cross([0, 1., 0] if abs(d[1]) < .99 else [0, 0, 1.], d); x /= np.linalg.norm(x); y = np.cross(d, x); h = w / 2; P = [a + x * i * h + y * j * h for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q = [p + b - a for p in P]
        for k in range(4): quad(P[k], Q[k], Q[(k + 1) % 4], P[(k + 1) % 4], col)
    A = lambda *v: np.array(v, float); car, st = hx('0F0F14'), hx('3A3A46'); dn = A(0, -.015, 0)
    for a, b, w, col in ((nose, tip(-1), .045, car), (nose, tip(1), .045, car), (nose + dn, tail + dn, .04, car), (nose + (tip(-1) - nose) * .55 - A(0, .03, 0), nose + (tip(1) - nose) * .55 - A(0, .03, 0), .032, st), (A(0, -.02, .18), A(-.36, -.3, .06), .03, st), (A(0, -.02, .18), A(.36, -.3, .06), .03, st), (A(-.36, -.3, .06), A(.36, -.3, .06), .032, car), (A(0, .05, .18), A(0, .26, .18), .025, st)): tube(a, b, w, col)
    for s in (-1, 1):
        for lift in (-.014, .014):
            pts = [(.38, .12), (.50, .42), (.43, .48), (.56, .86)]
            for i in range(3): a, c = (sail(s, *pts[i + k]) + A(0, lift, 0) for k in (0, 1)); w = .07 + (.035 - .07) * i / 2; sd = np.cross([0, 1, 0], c - a); sd = sd / np.linalg.norm(sd) * w / 2; quad(a - sd, a + sd, c + sd, c - sd, VOLT if s < 0 else CRIMSON, False)
        c = CRIMSON if s < 0 else VOLT; e = tip(s)
        for i in range(8):
            for j in range(6):
                f = lambda u, v: e + .075 * np.array([np.sin(np.pi * v / 6) * np.cos(2 * np.pi * u / 8), np.cos(np.pi * v / 6), np.sin(np.pi * v / 6) * np.sin(2 * np.pi * u / 8)]); quad(f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1), c, False)
    P = np.array(T).reshape(-1, 3); K = np.repeat(np.array(C), 3, 0); return P, K


class GL:
    def __init__(self):
        self.c = moderngl.create_standalone_context(backend='egl'); self.prog = self.c.program(vertex_shader=VS, fragment_shader=FS); self.cache = {}

    def load(self, gid, root=STAGE):
        if gid in self.cache: return self.cache[gid]
        c = self.c
        if gid == 'delta':
            P, K = delta(); a = np.concatenate([P, 0 * P, 0 * P[:, :2], K, np.ones((len(P), 1))], 1).astype('f4'); parts = {'Hub': (a, np.arange(len(P)).reshape(-1, 3))}; tx = None
        else:
            import glider_kit as G
            parts = {}
            for n, (P, N, Q, col, T) in G.read_bytes(f'{root}/{gid}.bytes').items():
                rgba = np.stack([(col >> s & 255) / 255 for s in (0, 8, 16, 24)], 1); parts[n] = (np.concatenate([P, N, Q, rgba], 1).astype('f4'), T)
            tx = []
            for f in ('albedo', 'mask'):
                im = Image.open(f'{root}/{gid}-{f}.png').convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); t = c.texture(im.size, 4, im.tobytes()); t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); t.anisotropy = 8; tx.append(t)
        v = {n: c.vertex_array(self.prog, [(c.buffer(a.tobytes()), '3f 3f 2f 4f', 'p', 'n', 'uv', 'col')], c.buffer(np.asarray(T, 'i4').tobytes())) for n, (a, T) in parts.items()}
        self.cache[gid] = (v, tx); return self.cache[gid]

    def draw(self, gid, size, eye, at, fov=30., ortho=None, up=(0, 1, 0), mode=0, bg=(.36, .39, .47), open_=1., heat=0., warp=0., phase=0., speed=.6, thump=0., tint=None, pose=np.eye(3)):
        c = self.c; W, H = size; eye, at = np.array(eye, float), np.array(at, float); f = at - eye; f /= np.linalg.norm(f); r = np.cross(up, f); r /= np.linalg.norm(r); u = np.cross(f, r)      # left-handed: right = up x forward
        V = np.eye(4); V[:3, :3] = np.stack([r, u, f]); V[:3, 3] = -V[:3, :3] @ eye; n, fa = .05, 200.; Pm = np.zeros((4, 4))
        if ortho: Pm[0, 0] = 2 / ortho; Pm[1, 1] = 2 / ortho * W / H; Pm[2, 2] = 2 / (fa - n); Pm[2, 3] = -(fa + n) / (fa - n); Pm[3, 3] = 1
        else: k = 1 / np.tan(np.radians(fov) / 2); Pm[0, 0] = k * H / W; Pm[1, 1] = k; Pm[2, 2] = (fa + n) / (fa - n); Pm[2, 3] = -2 * fa * n / (fa - n); Pm[3, 2] = 1
        ms = c.framebuffer([c.renderbuffer(size, 4, samples=8)], c.depth_renderbuffer(size, samples=8)); out = c.framebuffer([c.texture(size, 4)]); ms.use(); ms.clear(*bg, 1.); c.enable(moderngl.DEPTH_TEST)
        v, tx = self.load(gid); p = self.prog; p['vp'].write((Pm @ V).T.astype('f4').tobytes())
        def st(k, val):
            if k in p: p[k].value = val
        if tx: tx[0].use(0); tx[1].use(1); st('albedo', 0); st('mask', 1); c.enable(moderngl.CULL_FACE); c.front_face = 'cw'
        else: c.disable(moderngl.CULL_FACE)
        st('eye', tuple(eye)); st('whip', 1. if tx else 0.); rg = RIG.get(gid); a, b = tint or (rg[4:] if rg else ((1, 1, 1), (1, 1, 1))); st('primary', (*a, heat)); st('accent', (*b, warp)); st('state', (1., phase, speed, thump)); st('mode', mode if mode == 1 else 0 if tx else 2)
        for nme, va in v.items():
            M = np.eye(4)
            if rg and nme != 'Hub':
                k = 1 - ease(gid, open_)
                if nme == 'Fin': M = about(rg[3][0], aa(rg[3][1], rg[3][2] * k))
                else: s = 1 if nme == 'RWing' else -1; M = about(np.array(rg[0]) * [s, 1, 1], aa(np.array(rg[1]) * [1, s, s], rg[2] * k))
            Q = np.eye(4); Q[:3, :3] = pose; p['model'].write((Q @ M).T.astype('f4').tobytes()); va.render()
        c.copy_framebuffer(out, ms); im = Image.frombytes('RGBA', size, out.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert('RGB'); ms.release(); out.release(); return im


def label(im, t, colr=(255, 255, 255)): ImageDraw.Draw(im).text((8, 6), t, fill=colr); return im


def views(g, gid, w=900, h=560):
    A = [label(g.draw(gid, (w, h), (-2.6, 1.55, 3.4), (0, .06, -.15), 33), gid + ': front, above'), label(g.draw(gid, (w, h), (2.3, -1.7, -3.2), (0, .05, -.25), 36), 'behind, below'),
         label(g.draw(gid, (w, h), (0, -.60, -.15), (0, .10, .75), 88), "pilot looking up"), label(g.draw(gid, (w, h), (0, .15, -6), (0, .15, 0), 24), 'behind')]
    o = Image.new('RGB', (2 * w, 2 * h)); [o.paste(a, ((i % 2) * w, (i // 2) * h)) for i, a in enumerate(A)]; return o


def states(g, gid, w=600, h=380):
    e, a = (-2.5, 1.5, 3.5), (0, .08, -.1); A = [label(g.draw(gid, (w, h), e, a, 36, open_=q), f'open {q:.2f}') for q in (0, .35, .7, 1)] + [label(g.draw(gid, (w, h), (1.8, -.9, -4.0), a, 34, heat=q, thump=q, phase=2 * q), f'heat {q}') for q in (0, .5, 1)] + [label(g.draw(gid, (w, h), (1.8, -.9, -4.0), a, 34, heat=1, warp=1, phase=4, speed=1), 'WARP')]
    o = Image.new('RGB', (4 * w, 2 * h)); [o.paste(x, ((i % 4) * w, (i // 4) * h)) for i, x in enumerate(A)]; return o


def sheet(g, ids, h=300):
    rows = []; W = (440, 470, 560, 560)
    for gid in ids:
        r = Image.new('RGB', (sum(W), h), (205, 200, 188)); fov = 2 * np.degrees(np.arctan(1.62 * h / W[0] / 40)); r.paste(g.draw(gid, (W[0], h), (0, .12, -40), (0, .12, 0), fov, mode=1, bg=(.80, .78, .73)), (0, 0))
        px = int(round(2 * np.degrees(np.arctan(1.62 / 40)) * 25)); s = g.draw(gid, (px, int(px * h / W[0])), (0, .12, -40), (0, .12, 0), fov, mode=1, bg=(.80, .78, .73)); r.paste(s, (6, h - s.height - 4)); label(r, gid.replace('_', ' ').upper(), (30, 28, 34))
        r.paste(g.draw(gid, (W[1], h), (0, .15, -6), (0, .12, 0), 29.5 * h / W[1] * 1.55), (W[0], 0)); r.paste(g.draw(gid, (W[2], h), (-2.6, 1.5, 3.3), (0, .06, -.15), 33), (W[0] + W[1], 0)); r.paste(g.draw(gid, (W[3], h), (2.2, -1.5, -3.2), (0, .06, -.25), 36), (sum(W[:3]), 0)); rows.append(r)
    o = Image.new('RGB', (sum(W), len(rows) * (h + 4)), (20, 20, 24)); [o.paste(r, (0, i * (h + 4))) for i, r in enumerate(rows)]; return o


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('--ids', default=''); ap.add_argument('--out', required=True); a = ap.parse_args(); g = GL(); ids = a.ids.split(',') if a.ids else IDS
    if a.mode == 'sheet': im = sheet(g, ids)
    else:
        P = [(views if a.mode == 'views' else states)(g, i) for i in ids]; im = Image.new('RGB', (P[0].width, sum(p.height for p in P))); y = 0
        for p in P: im.paste(p, (0, y)); y += p.height
    im.save(a.out); print('saved', a.out, im.size)
