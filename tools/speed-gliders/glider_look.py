"""glider_look: draws finished glider files off screen with the maths of SpeedGlider.shader and the movers of SpeedGliderRig.Pose.

    python glider_look.py <id> [...]      look.png (rider's view, behind, above, below), silhouette.png, states.png in the kit's folder
    python glider_look.py --line          all gliders in one sheet: line.png
pose() is the twin of SpeedGliderRig.Pose for gliders with movers: change both together."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(TOOLS, 'speed-models')]
import numpy as np, moderngl
from PIL import Image, ImageDraw
import glider_render as GR
STAGE = '/home/you/ashfall/campaign/speed/v040/gliders/kits'; EYE = (0, -.48 / .85, .15 / .85); SHIPPED = ['switchblade', 'sledgehammer', 'baton', 'amp_stack', 'mic_stand']; NEW = ['flight_case', 'silver_service', 'umbrella_riot', 'loud_web']


def ease(style, x):
    x = min(max(x, 0.), 1.); u = x - 1
    if style == 'snap': return 1 + 2.4 * u ** 3 + 1.4 * u ** 2
    if style == 'slam': return (x / .72) ** 2.2 if x < .72 else 1 - .07 * np.sin(np.pi * (x - .72) / .28)
    return x * x * (3 - 2 * x)


def pose(rig, open_=1., slow=None, bank=0., speed=.6, rush=0., warp=0., phase=0., thump=0., wheel=0.):
    out = {'Hub': np.eye(4)}; slow = open_ if slow is None else slow
    for m in rig['movers']:
        a, b = m['window']; k = ease(m['style'], ((slow if m['slow'] else open_) - a) / (b - a)); f = 1 - k; live = (m['bank'] * bank * m['side'] + m['gauge'] * speed + m['rush'] * rush + m['warp'] * warp + m['wag'] * np.sin(phase * m['rate'] + m['phase'] * 6.2832) * (.3 + .7 * speed)) * min(k, 1.)
        Q = GR.aa(m['axis'], live) @ GR.aa(m['foldAxis'], m['fold'] * f)
        if m['spin']: Q = Q @ GR.aa(m['spin'][0], wheel * m['spin'][1])
        at = np.array(m['at']); M = np.eye(4); s = 1 + (np.array(m['squash']) - 1) * f
        if m['frame'] is not None: s = s * (1 + m['breathe'] * thump); M[:3, :3] = Q @ np.array(m['frame']) @ np.diag(s); M[:3, 3] = at + np.array(m['slide']) * f
        else: M[:3, :3] = Q; M[:3, 3] = at + np.array(m['slide']) * f - Q @ at
        out[m['name']] = out[m['parent']] @ M
    return out


class GL(GR.GL):
    def __init__(self):
        super().__init__(); vs = GR.VS.replace('uniform float whip;', 'uniform float whip; uniform vec3 pump;').replace('o.z+=col.b*.018*state.w*whip;', 'o+=pump*(col.b*.018*state.w*whip);').replace('wn=mat3(model)*n;', 'wn=transpose(inverse(mat3(model)))*n;'); assert vs != GR.VS; self.prog = self.c.program(vertex_shader=vs, fragment_shader=GR.FS); self.rigs = {}

    def rig(self, gid):
        if gid not in self.rigs: self.rigs[gid] = json.load(open('%s/%s/%s.json' % (STAGE, gid, gid)))
        return self.rigs[gid]

    def show(self, gid, size, eye, at, fov=30., mode=0, bg=(.36, .39, .47), up=(0, 1, 0), tint=None, tilt=0., speed=.6, heat=0., warp=0., thump=0., phase=0., **kw):
        if gid in SHIPPED or gid == 'delta':
            self.prog['pump'].value = (0, 0, 1); keep = self.rigs; im = self.draw(gid, size, eye, at, fov, mode=mode, bg=bg, up=up, heat=heat, warp=warp); return im
        r = self.rig(gid); GR.STAGE_ = None; root = '%s/%s' % (STAGE, gid); self.load(gid, root); v, tx = self.cache[gid]; P = pose(r, speed=speed, warp=warp, thump=thump, phase=phase, **kw); T = np.eye(4); T[:3, :3] = GR.aa((1, 0, 0), tilt)
        c = self.c; W, H = size; eye, at = np.array(eye, float), np.array(at, float); f = at - eye; f /= np.linalg.norm(f); x = np.cross(up, f); x /= np.linalg.norm(x); u = np.cross(f, x); V = np.eye(4); V[:3, :3] = np.stack([x, u, f]); V[:3, 3] = -V[:3, :3] @ eye; n, fa = .03, 200.; k = 1 / np.tan(np.radians(fov) / 2); Q = np.zeros((4, 4)); Q[0, 0] = k * H / W; Q[1, 1] = k; Q[2, 2] = (fa + n) / (fa - n); Q[2, 3] = -2 * fa * n / (fa - n); Q[3, 2] = 1
        ms = c.framebuffer([c.renderbuffer(size, 4, samples=8)], c.depth_renderbuffer(size, samples=8)); out = c.framebuffer([c.texture(size, 4)]); ms.use(); ms.clear(*bg, 1.); c.enable(moderngl.DEPTH_TEST); c.enable(moderngl.CULL_FACE); c.front_face = 'cw'; p = self.prog; p['vp'].write((Q @ V).T.astype('f4').tobytes())
        def st(k, val):
            if k in p: p[k].value = val
        hx = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)); a, b = tint or (hx(r['primary']), hx(r['accent'])); tx[0].use(0); tx[1].use(1); st('albedo', 0); st('mask', 1); st('eye', tuple(eye)); st('whip', 1.); st('pump', tuple(r['pump'])); st('primary', (*a, heat)); st('accent', (*b, warp)); st('state', (1., phase, speed, thump)); st('mode', mode)
        for name, va in v.items(): p['model'].write((T @ P[name]).T.astype('f4').tobytes()); va.render()
        c.copy_framebuffer(out, ms); im = Image.frombytes('RGBA', size, out.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM).convert('RGB'); ms.release(); out.release(); return im


def far(g, gid, w=440, h=330, dist=60., **kw):
    """From behind at a distance: black, large, and at the true size of the headset (20 pixels per degree) blown up 4 times."""
    fov = 2 * np.degrees(np.arctan(1.62 * h / w / dist)); im = g.show(gid, (w, h), (0, .25, -dist), (0, .25, 0), fov, mode=1, bg=(.80, .78, .73), **kw); px = int(round(2 * np.degrees(np.arctan(1.62 / dist)) * 20)); s = g.show(gid, (px, int(px * h / w)), (0, .25, -dist), (0, .25, 0), fov, bg=(.52, .60, .74), **kw); return im, s.resize((w, h), Image.NEAREST)


def look(g, gid):
    L = GR.label; w, h = 900, 620; ahead = lambda deg: (0, EYE[1] + np.sin(np.radians(deg)), EYE[2] + np.cos(np.radians(deg)))   # noqa: E731
    A = [L(g.show(gid, (w, h), (0, .55, -5.2), (0, .22, 0), 30, phase=1.), gid + ': behind'), L(g.show(gid, (w, h), (-2.6, 1.7, 3.6), (0, .16, .15), 36, phase=2.), 'front, above'), L(g.show(gid, (w, h), (2.2, -1.5, -3.0), (0, .12, .15), 40, phase=3.), 'behind, below'), L(g.show(gid, (w, h), (1.9, -.5, 3.6), (0, .15, .2), 36, phase=4., heat=.7, thump=.6), 'front, below, heat .7')]
    o = Image.new('RGB', (2 * w, 2 * h + 760)); [o.paste(a, ((i % 2) * w, (i // 2) * h)) for i, a in enumerate(A)]; o.paste(L(g.show(gid, (1800, 1200), EYE, ahead(6), 84, bg=(.55, .63, .76), phase=1.5), "the rider's eyes, looking ahead (6 degrees up), headset field of view").crop((0, 0, 1800, 760)), (0, 2 * h)); o.save('%s/%s/look.png' % (STAGE, gid))
    a, b = far(g, gid); s = Image.new('RGB', (1800, 330), (30, 30, 36)); s.paste(L(a, gid + ' 60 m', (30, 28, 34)), (0, 0)); s.paste(L(b, '60 m, headset pixels'), (450, 0)); s.paste(L(g.show(gid, (880, 330), (.9, .9, -14), (0, .2, 0), 14), 'a friend 14 m ahead'), (900, 0)); s.save('%s/%s/silhouette.png' % (STAGE, gid))
    e, at, sz = (-2.4, 1.3, -3.9), (0, .15, .1), (600, 400); S = [L(g.show(gid, sz, e, at, 38, open_=q, slow=r), 'open %.2f, slow %.2f' % (q, r)) for q, r in ((0, 0), (.4, .1), (.75, .2), (1, .35), (1, .7), (1, 1))] + [L(g.show(gid, sz, e, at, 38, **k), n) for n, k in (('bank 40, wheel 30', dict(bank=40, wheel=30)), ('speeding up', dict(rush=1, phase=2)), ('braking', dict(rush=-1, phase=3)), ('heat 1', dict(heat=1., thump=1)), ('warp', dict(heat=1., warp=1., thump=.5)), ('team colors', dict(tint=((.12, .45, 1.), (1., .85, .1)))))]
    o = Image.new('RGB', (1800, 1600)); [o.paste(x, ((i % 3) * 600, (i // 3) * 400)) for i, x in enumerate(S)]; o.save('%s/%s/states.png' % (STAGE, gid)); print('looked at', gid, flush=True)


def line(g, ids, path):
    w, h = 450, 330; o = Image.new('RGB', (4 * w, len(ids) * h), (20, 20, 24))
    for i, gid in enumerate(ids):
        a, b = far(g, gid, w, h); e = g.show(gid, (w, h), (0, .5, -5.2), (0, .2, 0), 34, phase=1.); d = g.show(gid, (w, h), (-2.6, 1.7, 3.6), (0, .14, .1), 36, phase=2.); [o.paste(x, (j * w, i * h)) for j, x in enumerate((GR.label(a, gid.replace('_', ' ').upper(), (30, 28, 34)), b, e, d))]
    o.save(path); print('saved', path)


if __name__ == '__main__':
    g = GL()
    if '--line' in sys.argv: ids = [i for i in NEW if os.path.exists('%s/%s/%s.bytes' % (STAGE, i, i))]; line(g, ids + SHIPPED, STAGE + '/../line.png')
    for i in [a for a in sys.argv[1:] if a[0] != '-']: look(g, i)
