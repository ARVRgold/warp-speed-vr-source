#!/usr/bin/env python3
"""Poster portraits (1024 x 1536, no words) and menu stickers (256 x 256) of every character. warp_art env, GPU.

  boss_portraits.py portrait --kits riot,... --out DIR [--k .5] [--spp 160]
  boss_portraits.py thumb    --kits riot,... --out DIR            writes 031.png .. 034.png (mascots: name@folder, 000.png to 030.png)
The figure is a Cycles render with its own light rig; the backdrop, haze and glow are painted here in linear light."""
import argparse, os, sys, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import numpy as np
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import boss_render as R
import boss_kit as B

TMP = '/home/you/ashfall/campaign/speed/v030/characters/work'
v3 = lambda *a: np.array(a, float)


def fbm(h, w, cell, seed, oct=5, sx=1., sy=1.):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.; tot = 0
    for o in range(oct):
        c = max(2., cell / 2 ** o); g = r.random((int(h / c / sy) + 4, int(w / c / sx) + 4))
        yy, xx = np.meshgrid(np.arange(h) / c / sy + 1, np.arange(w) / c / sx + 1, indexing='ij'); out += amp * map_coordinates(g, (yy, xx), order=3, mode='wrap'); tot += amp; amp *= .5
    return out / tot


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Canvas:
    """uv-like coordinates: x -1..1 across the width, y up in the same units, origin at the picture center."""
    def __init__(s, w, h):
        s.w, s.h = w, h; X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, -((np.arange(h) + .5) / h * 2 - 1) * h / w); s.X, s.Y = X, Y
    def col(s, m, c): return m[..., None] * np.array(c)
    def r(s, x, y): return np.hypot(s.X - x, s.Y - y)


# ---------------------------------------------------------------- the four posters: pose, camera, lights, backdrop
def back_riot(c, eye):
    x, y = eye; r = c.r(x, y); th = np.arctan2(c.Y - y, c.X - x); n = fbm(c.h, c.w, c.w * .42, 3); st = fbm(c.h, c.w, c.w * .05, 4, 4)
    g = c.col(.016 + .36 * np.exp(-(r / .62) ** 2) + .07 * np.exp(-(r / 1.3) ** 2), (1., .022, .022)) * (.10 + 1.6 * n[..., None] ** 1.6)
    ring = np.exp(-((r - .80) / .035) ** 2) + .5 * np.exp(-((r - .93) / .012) ** 2); g += c.col(ring * ss(.30, .55, st + .12), (1.5, .10, .05))
    stripe = ss(-.05, .05, np.sin((c.X * .8 + c.Y) * 13.)) * ss(-.62, -.80, c.Y) * ss(.34, .52, st); g += c.col(stripe, (.46, .30, .17)) * .30
    rays = np.clip(np.cos(th * 9 + 1.3) * .5 + np.cos(th * 23) * .3 + .1, 0, 1) * np.exp(-r / .8); return g + c.col(rays, (.7, .10, .05)) * .6


def back_splitlip(c, eye):
    n = fbm(c.h, c.w, c.w * .5, 11); st = fbm(c.h, c.w, c.w * .045, 12, 4); g = c.col(.020 + .05 * n, (.75, .78, .9))
    r1 = c.r(.10, .52); r2 = c.r(.22, .86); edge = .035 * (st - .5); moon = ss(.012, -.012, r1 - .98 + edge) * ss(-.012, .012, r2 - .96 + edge)      # a torn grin as big as the picture
    g += c.col(moon * (.55 + .8 * n), (.80, .008, .018)); a = np.arctan2(c.Y - .52, c.X - .10)
    teeth = (abs(((a * 9.) % 1) - .5) < .055) & (r1 < 1.03) & (r2 > .90); g = np.where(teeth[..., None], g * .06, g)
    drip = np.zeros((c.h, c.w)); rng = np.random.default_rng(5)
    for k in range(17):
        x = rng.uniform(-.85, .95); L = rng.uniform(.10, .60); w = rng.uniform(.006, .016); y0 = .52 - np.sqrt(max(.0, .96 ** 2 - (x - .10) ** 2)); drip = np.maximum(drip, ss(w, w * .5, abs(c.X - x)) * (c.Y < y0 + .1) * ss(y0 - L - .02, y0 - L, c.Y))
    return g + c.col(drip * (1 - moon), (.62, .012, .024))


def back_vandal(c, eye):
    n = fbm(c.h, c.w, c.w * .45, 21); f = fbm(c.h, c.w, c.w * .02, 22, 3); g = c.col(.05 + .26 * np.exp(-(c.r(0, .35) / 1.0) ** 2), (.23, .035, 1.)) * (.45 + 1.1 * n[..., None])
    bx = c.X * 5.5; by = c.Y * 13.; row = np.floor(by); mort = np.minimum(abs(((bx + .5 * (row % 2)) % 1) - .5) * 2, abs((by % 1) - .5) * 2); g *= (.62 + .38 * ss(.98, .90, np.maximum(abs(((bx + .5 * (row % 2)) % 1) - .5) * 2, abs((by % 1) - .5) * 2)))[..., None]
    rng = np.random.default_rng(8)
    def spray(pts, w, colr, k=1., drips=6):
        nonlocal g; d = np.full((c.h, c.w), 9.)
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            dx, dy = x1 - x0, y1 - y0; t = np.clip(((c.X - x0) * dx + (c.Y - y0) * dy) / (dx * dx + dy * dy), 0, 1); d = np.minimum(d, np.hypot(c.X - x0 - t * dx, c.Y - y0 - t * dy))
        m = ss(w * 1.12, w * .72, d) + .6 * np.exp(-(d / (w * 1.7)) ** 2) * ss(.45, .62, f + .10 * rng.random((c.h, c.w)))
        for j in range(drips):
            x, y = pts[rng.integers(len(pts))]; x += rng.uniform(-w, w) * .6; L = rng.uniform(.15, .7); q = w * rng.uniform(.10, .2); m = np.maximum(m, ss(q, q * .6, abs(c.X - x)) * (c.Y < y) * ss(y - L - q, y - L, c.Y))
        m = np.clip(m, 0, 1)[..., None]; g = g * (1 - m) + m * np.array(colr) * k * (.55 + .9 * n[..., None])
    arc = lambda cx, cy, r, a0, a1, n=26: [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(a0, a1, n)]
    spray(arc(.02, .42, .80, -.5, 3.75), .085, (.36, .82, .01), .8, 9); spray([(-.95, -.55), (-.35, -.2), (-.62, -.75), (.1, -.42)], .06, (1., .17, .01), .75, 5); spray([(.45, -.62), (.95, -.18), (.80, -.8)], .05, (1., .17, .01), .75, 4); return g


def back_headliner(c, eye):
    n = fbm(c.h, c.w, c.w * .5, 31); g = c.col(.012 + .05 * np.exp(-(c.r(0, .5) / 1.) ** 2), (1., .55, .16)) * (.5 + n[..., None]); th = np.arctan2(c.X - 0, c.Y - .52); r = c.r(0, .52)
    ray = np.clip(np.cos(th * 14) * 3 + .4, 0, 1); g += c.col(ray * np.exp(-r / .62) * ss(.25, .60, r) * .42, (1., .40, .06)); st = fbm(c.h, c.w, c.w * .06, 34, 4)
    for x0, a, colr, k in ((-.75, .42, (1., .62, .22), .55), (.75, -.42, (1., .62, .22), .55), (-.28, .13, (1., .10, .50), .34), (.28, -.13, (1., .10, .50), .34)):
        d = c.Y - 1.62; px = x0 - d * a; wd = .025 - d * .085; b = np.exp(-((c.X - px) / np.maximum(wd, .01)) ** 2) * ss(-2.8, -.3, d); g += c.col(b * (.45 + .9 * n) * k, colr)
    ring = np.exp(-((r - .73) / .012) ** 2); return g + c.col(ring * ss(.3, .5, st + .1), (1.2, .62, .16)) * .7


A = lambda *a, **k: (a, k)
POSTERS = {
    'riot': dict(back=back_riot, yaw=-16, head=(10, -4, 3), arms={-1: (v3(-.43, 1.24, -.05), v3(-.40, 1.03, .16)), 1: (v3(.43, 1.24, -.05), v3(.40, 1.03, .16))}, cam=(.0, -3.1, .98), aim=(0, 0, 1.36), frame=1.56, emit=1.7,
                 lights=[A((1.5, -1.9, 2.7), (0, 0, 1.45), .55, 190, (1, .86, .68)), A((-1.9, 1.3, 1.9), (0, 0, 1.4), 1.0, 520, (1, .07, .05)), A((1.9, 1.4, 1.6), (0, 0, 1.3), .9, 420, (1, .10, .05)), A((0, -2.2, .1), (0, 0, 1.2), 1.4, 16, (.5, .55, .9))],
                 fog=((1., .05, .04), .05), glow=((1., .86, .66), .62), flare=.62),
    'splitlip': dict(back=back_splitlip, yaw=22, head=(-26, 0, -9), arms={-1: (v3(-.44, 1.30, .04), v3(-.33, 1.50, .24)), 1: (v3(.40, 1.23, -.08), v3(.46, 1.00, .04))}, cam=(.05, -3.3, 1.02), aim=(-.02, 0, 1.38), frame=1.60, emit=1.4,
                     lights=[A((-1.7, -1.5, 2.6), (0, 0, 1.55), .35, 165, (1, .97, .93)), A((1.8, 1.2, 1.8), (0, 0, 1.4), .8, 300, (1, .05, .06)), A((-1.8, 1.4, 1.5), (0, 0, 1.3), .7, 260, (.80, .88, 1)), A((.8, -2.4, .4), (0, 0, 1.2), 1.4, 14, (.6, .65, .9))],
                     fog=((.9, .03, .05), .07), glow=((1., .10, .09), .7)),
    'vandal': dict(back=back_vandal, yaw=14, head=(-20, 3, 5), arms={-1: (v3(-.38, 1.24, .02), v3(-.24, 1.12, .27)), 1: (v3(.42, 1.28, .02), v3(.36, 1.42, .26))}, cam=(-.05, -3.3, 1.02), aim=(.02, 0, 1.36), frame=1.56, emit=1.5,
                   lights=[A((1.7, -1.7, 2.5), (0, 0, 1.45), .5, 210, (1, .90, .80)), A((-1.8, 1.0, 1.7), (0, 0, 1.4), .8, 420, (.42, 1, .06)), A((1.8, 1.3, 1.8), (0, 0, 1.4), .8, 420, (.36, .12, 1)), A((-1.2, -2.2, .5), (0, 0, 1.2), 1.2, 34, (.45, .25, 1))],
                   fog=((.25, .06, 1.), .09), glow=((.66, .30, 1.), .8)),
    'headliner': dict(back=back_headliner, yaw=0, head=(0, -5, 0), arms={-1: (v3(-.40, 1.30, .05), v3(-.42, 1.53, .20)), 1: (v3(.40, 1.30, .05), v3(.42, 1.53, .20))}, cam=(0, -3.7, .92), aim=(0, 0, 1.42), frame=1.76, emit=1.8,
                      lights=[A((-.9, -1.9, 2.7), (0, 0, 1.4), .45, 300, (1, .90, .74)), A((-1.9, 1.1, 2.3), (0, 0, 1.4), .8, 430, (1, .56, .18)), A((1.9, 1.1, 2.3), (0, 0, 1.4), .8, 430, (1, .56, .18)), A((0, -2.0, .25), (0, 0, 1.45), .7, 42, (1, .10, .50))],
                      fog=((1., .22, .16), .05), glow=((1., .10, .55), .9)),
}


def head_turn(parts, ypr):
    y, p, r = np.radians(ypr); cy, sy, cp, sp, cr, sr = np.cos(y), np.sin(y), np.cos(p), np.sin(p), np.cos(r), np.sin(r)
    M = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]); o = v3(0, 1.50, -.02)
    return [((P - o) @ M.T + o, N @ M.T, U, T, m, n) if n == 'AvatarHead' else (P, N, U, T, m, n) for P, N, U, T, m, n in parts]


def shoot(path):
    s = bpy.context.scene; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, 'f4'); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(path); return a.reshape(h, w, 4)[::-1].astype(float)


def bloom(g, w, sizes=((.006, .5), (.02, .3), (.06, .16), (.16, .08))): return sum(k * np.stack([gaussian_filter(g[..., i], s * w) for i in range(3)], -1) for s, k in sizes)


def tone(x): x = np.maximum(x, 0); return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)      # filmic curve, then display gamma


def portrait(kit, out, k=1., spp=160):
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    d = POSTERS[kit]; W, H = int(1024 * k), int(1536 * k); sc = R.reset(W, H, spp, True); R.world((.05, .055, .08), .5)
    ps = head_turn(R.kit_parts(kit, d['arms'], 'full', emit=d['emit']), d['head']); R.place(ps, yaw=d['yaw'])
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.location = d['cam']; q = Vector(d['aim']) - Vector(d['cam']); cam.rotation_euler = q.to_track_quat('-Z', 'Y').to_euler()
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 36 * q.length / d['frame']; sc.camera = cam
    ls = [R.area(*a, **kw) for a, kw in d['lights']]; f = shoot(f'{TMP}/_p_{kit}.exr')
    for l in ls: l.hide_render = True
    R.world((0, 0, 0), 0.); sc.cycles.samples = 24; e = shoot(f'{TMP}/_g_{kit}.exr')
    c = Canvas(W, H); lum = e[..., :3].max(-1); m = lum > lum.max() * .5; ys, xs = np.nonzero(m); eye = (c.X[0, int(xs.mean())], c.Y[int(ys.mean()), 0])
    g = d['back'](c, eye); a = f[..., 3:4]; sh = gaussian_filter(a[..., 0], W * .03)[..., None]; g = g * (1 - .45 * sh); x = g * (1 - a) + f[..., :3]      # film is premultiplied
    (fc, fk) = d['fog']; n = fbm(H, W, W * .5, 77, 5, 1.6, 1.); low = ss(-.55, -1.45, c.Y); x = x * (1 - .72 * low[..., None]) + c.col(low * (.25 + 1.1 * n), fc) * fk * 1.6 + c.col(np.full_like(n, .012) * n, fc)
    gc, gk = d['glow']; x += bloom(e[..., :3], W) * gk * 1.6 + .25 * bloom(np.clip(x - .9, 0, 4), W)
    if d.get('flare'):
        r = c.r(*eye); th = np.arctan2(c.Y - eye[1], c.X - eye[0]); st = np.exp(-(abs(c.Y - eye[1]) / .006)) * np.exp(-abs(c.X - eye[0]) / .55) + .35 * np.exp(-(abs(c.X - eye[0]) / .005)) * np.exp(-abs(c.Y - eye[1]) / .22)
        x += c.col(.55 * np.exp(-(r / .10) ** 2) + .16 * np.exp(-r / .22) + .55 * st, gc) * d['flare']
    x *= (1 - .55 * ss(.75, 1.75, np.hypot(c.X, c.Y * .85)))[..., None]; rng = np.random.default_rng(1); y = tone(x * .92); g1 = y.mean(-1, keepdims=True); y = np.clip(g1 + (y - g1) * 1.16, 0, 1); y = y * .55 + .45 * y * y * (3 - 2 * y); y = y + rng.normal(0, .010, (H, W, 1))
    os.makedirs(out, exist_ok=True); Image.fromarray((np.clip(y, 0, 1) * 255 + .5).astype('u1')).save(f'{out}/{kit}.png', optimize=True); print('portrait', kit, (W, H), 'eye', np.round(eye, 2), flush=True)


THUMB = {'riot': 31, 'splitlip': 32, 'vandal': 33, 'headliner': 34}
def number(kit):
    from mascot_palettes import PALETTES
    k = kit.split('@')[0]; return THUMB[k] if k in THUMB else PALETTES[k]['index']


GROUNDS = dict(zip('volt violet pink cyan yellow orange blue red cream night'.split(), ('#B9EE24', '#6B2FD6', '#FF3D8B', '#1FBFC7', '#FFC91C', '#F2601C', '#2E6FE0', '#D91C38', '#EFE4CB', '#2A1D4C')))
ON = dict(cinder_scout='cyan', slag_warden='cyan', ember_courier='blue', kiln_duelist='cyan', glasswalker='yellow', tephra_diver='pink', caldera_knight='pink', soot_sparrow='yellow', pumice_monk='volt', verdant_reclaimer='pink', neon_smelter='volt', frostline_surveyor='red', dune_signal='violet', tidewrecker='red', circuit_jester='cyan', lantern_keeper='yellow', rivet_bruiser='violet', aurora_medic='blue', thunderhead='red', mirage_thief='orange', koi_lancer='cyan', static_owl='violet', magma_golem='cyan', paper_crane='red',
          volt_mohawk='violet', crimson_reaper='cyan', turbo_ghost='violet', riot_spark='volt', nitro_fang='yellow', ash_drifter='blue', oxblood_ace='volt', riot='yellow', splitlip='volt', vandal='pink', headliner='orange')


def thumb(kit, out, spp=48):
    """a sticker: head and chest, an ink line and a paper rim, on rays and dots of one loud ink"""
    from scipy.ndimage import distance_transform_edt as edt
    name = kit.split('@')[0]; S = 768; sc = R.reset(S, S, spp, True); R.world((.55, .55, .62), 1.); ps = R.kit_parts(kit, 'hang', 'game', emit=1.); R.place(ps, yaw=-24)
    H = np.concatenate([p[0] for p in ps if p[5] == 'AvatarHead']); top = H[:, 1].max(); bot = 1.02; w = (top - bot) * 1.10; cx = -(H[:, 0].min() + H[:, 0].max()) * .20; R.ortho(cx, top + .055 * w - w / 2, w)
    R.sun((.45, .75, -.75), 3.0, (1, .97, .92)); R.sun((-.9, .2, -.3), 1.3, (.8, .85, 1)); f = shoot(f'{TMP}/_t_{name}.exr'); a = np.clip(f[..., 3], 0, 1)
    rgb = np.clip(np.where(f[..., 3:4] > 1e-4, f[..., :3] / np.maximum(f[..., 3:4], 1e-4), 0), 0, 1); rgb = np.where(rgb < .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
    hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255.; g = hx(GROUNDS[ON[name]]); ink, paper = hx('#17111C'), hx('#F1E7D0'); c = Canvas(S, S); y0 = .10
    dark = g * np.array([.70, .62, .78]); th = np.arctan2(c.Y - y0, c.X); r = np.hypot(c.X, c.Y - y0); bg = np.ones((S, S, 3)) * g; ray = ss(-.03, .03, np.sin(th * 13 + .4)); bg = bg * (1 - ray[..., None]) + dark * ray[..., None]
    cell = .058; u, v = (c.X + c.Y) * .7071 / cell, (c.X - c.Y) * .7071 / cell; d = np.hypot(u - np.floor(u) - .5, v - np.floor(v) - .5); q = np.sqrt(np.clip(ss(.72, 1.45, r), 0, 1)) * .72; dots = ss(q + .05, q - .05, d) * (q > .05); bg = bg * (1 - dots[..., None] * .85) + ink * dots[..., None] * .85
    k = edt(a < .5); line, rim = ss(8.5, 6.5, k), ss(19, 17, k); sh = np.roll(np.roll(rim, 13, 0), 9, 1); y = bg * (1 - .75 * sh[..., None]) + ink * .75 * sh[..., None]
    for m, col in ((rim, paper), (line, ink)): y = y * (1 - m[..., None]) + col * m[..., None]
    y = (y * (1 - a[..., None]) + rgb * a[..., None]) * 255; os.makedirs(out, exist_ok=True); Image.fromarray(np.clip(y + .5, 0, 255).astype('u1')).resize((256, 256), Image.LANCZOS).save(f'{out}/{number(kit):03d}.png', optimize=True); print('thumb', kit, flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('mode'); ap.add_argument('--kits', default=','.join(THUMB)); ap.add_argument('--out', required=True); ap.add_argument('--k', type=float, default=1.); ap.add_argument('--spp', type=int, default=160); a = ap.parse_args()
    for kit in a.kits.split(','): portrait(kit, a.out, a.k, a.spp) if a.mode == 'portrait' else thumb(kit, a.out)
