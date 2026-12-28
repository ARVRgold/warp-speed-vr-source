#!/usr/bin/env python3
"""Three-ink prints made from 3D renders: the four boss flyers and the glider cards (768x512; name some after "gliders" to print only those).
  /home/you/miniconda3/envs/warp_art/bin/python tools/speed-ui/v030/prints.py [bosses] [gliders [id ...]]
Black plate = the render's darkness, spot plate = its color; both go through the same press as every other poster."""
import os, sys, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE + '/../../speed-models')
import zine as Z
ROOT = os.path.abspath(HERE + '/../../..'); OUT = ROOT + '/Assets/Ashfall/Integration/Playable/UI/Resources/Warp030'
PORTRAITS = '/home/you/ashfall/campaign/speed/v030/characters/portraits'
W, H, S = 768, 512, 2
ink = lambda h: Z.rgb(int(h, 16))


def rays(cx, cy, n, turn=0., duty=.5):
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32); a = (np.arctan2(yy - cy * S, xx - cx * S) / (2 * math.pi) * n + turn) % 1
    return ndi.gaussian_filter((a < duty).astype(np.float32), 1.2)


def finish(name, plates, inks, group, base=None):
    rng = np.random.default_rng(Z.seed_of(name)); sheet = Z.paper(rng, H * S, W * S) if base is None else base
    pic, _ = Z.press(plates, sheet, inks, rng, pitch=11)
    pic = Z.creases(pic, rng, [('v', W * S * rng.uniform(.3, .7), rng.uniform(-.01, .01))], .6)
    os.makedirs(f'{OUT}/{group}', exist_ok=True); Z.quantize(Z.down(pic, S)).save(f'{OUT}/{group}/{name}.png', optimize=True); print(group, name)


# id: crop (center x, top, width) of the 1024x1536 portrait, first ink (his color), second ink
BOSSES = {'riot': (520, 110, 940, 'FF2F24', 'FFC21F'), 'splitlip': (520, 200, 940, 'FF2F62', None), 'vandal': (500, 90, 940, '9DF01A', '9A5CFF'), 'headliner': (520, 170, 940, 'FFC21F', 'FF2E93')}

def bosses():
    for name, (cx, top, w, one, two) in BOSSES.items():
        im = Image.open(f'{PORTRAITS}/{name}.png').convert('RGB'); h = w * H / W; box = (cx - w / 2, top, cx + w / 2, top + h)
        a = np.asarray(im.resize((W * S, H * S), Image.LANCZOS, box=box), np.float32) / 255
        lum = a @ np.array([.30, .56, .14], np.float32); hi, lo = a.max(-1), a.min(-1); sat = (hi - lo) / np.maximum(hi, .05)
        fine = lum - ndi.gaussian_filter(lum, 14); tone = np.clip(lum * 1.25 + fine * 1.7 + .06, 0, 1) ** .72           # flat light, hard edges: it has to survive a copier
        black = np.clip((1.24 if name == 'headliner' else 1.06) - tone * 1.28, 0, 1); black = Z.smooth(.10, .86, black)
        if name == 'riot': black = np.maximum(black, Z.smooth(.004, .026, ndi.grey_dilation(ndi.gaussian_filter(lum, 9) - ndi.gaussian_filter(lum, 2.), size=(1, 9))) * Z.smooth(.55, .8, ndi.gaussian_filter(lum, 9)))  # the bars across his headlight
        def spot(h): c = ink(h); c = c / np.linalg.norm(c); n = a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), .04); return Z.smooth(.80, .95, (n * c).sum(-1)) * Z.smooth(.16, .5, sat) * Z.smooth(.10, .5, hi)
        p = np.zeros((H * S, W * S, 3), np.float32); p[..., 0] = black; p[..., 1] = spot(one) * .96
        if two: p[..., 2] = spot(two) * .96 * (1 - p[..., 1] * .7)
        finish(name, p, [ink(one), ink(two) if two else None], 'bosses')


GLIDERS = {'delta': ('F2EA00', 11), 'switchblade': ('FF2F24', 17), 'sledgehammer': ('FFC21F', 9), 'baton': ('FF2E93', 13), 'amp_stack': ('9A5CFF', 15), 'mic_stand': ('9DF01A', 19),
           'flight_case': ('FF8A1C', 13), 'silver_service': ('14C4C8', 17), 'loud_web': ('FF2F92', 16), 'umbrella_riot': ('FFC21F', 12)}
VIEW = {'umbrella_riot': ((-2.5, 1.75, 3.2), (.05, .13, -.10), 33.5)}
PIT = ('flight_case', 'silver_service', 'loud_web', 'umbrella_riot')                                  # drawn by tools/speed-gliders/glider_look.py

def gliders(only=()):
    import glider_render as G
    sys.path.insert(0, HERE + '/../../speed-gliders'); import glider_look; g = glider_look.GL()
    for i, (name, (one, n)) in enumerate(GLIDERS.items()):
        if only and name not in only: continue
        size = (W * S, H * S); eye, at, fov = (-2.5, 1.75, 3.2), (.07, .02, -.12), 30.5
        if name in PIT: eye, at, fov = VIEW.get(name, (eye, at, fov))
        lit = np.asarray(g.show(name, size, eye, at, fov, bg=(1, 0, 1)), np.float32) / 255
        mask = 1 - np.asarray(g.show(name, size, eye, at, fov, mode=1, bg=(1, 1, 1)).convert('L'), np.float32) / 255; mask = (mask > .5).astype(np.float32)
        lum = lit @ np.array([.30, .56, .14], np.float32); lum = lum * mask + (1 - mask)
        fine = lum - ndi.gaussian_filter(lum, 9); black = np.clip(1.12 - (lum * 1.35 + fine * 1.5 + .10), 0, 1) * mask; black = Z.smooth(.12, .85, black)
        hi, lo = lit.max(-1), lit.min(-1); color = Z.smooth(.25, .6, (hi - lo) / np.maximum(hi, .05)) * mask
        line = np.clip(ndi.grey_dilation(mask, size=(13, 13)) - mask, 0, 1); halo = np.clip(ndi.grey_dilation(mask, size=(37, 37)) - ndi.grey_dilation(mask, size=(13, 13)), 0, 1)
        yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32); d = np.hypot((xx - W * S / 2) / (W * S / 2), (yy - H * S * .52) / (H * S / 2))
        r = rays(W * .5, H * .52, n, i * .13); p = np.zeros((H * S, W * S, 3), np.float32)
        back = (1 - np.clip(mask + line + halo, 0, 1)); p[..., 1] = np.maximum(r * back * Z.smooth(.10, .55, d), color * .95); p[..., 0] = np.maximum(np.maximum(black, line), (1 - r) * back * Z.smooth(.75, 1.35, d) * .8)
        finish(name, p, [ink(one), None], 'gliders')


if __name__ == '__main__':
    todo = [t for t in sys.argv[1:] if t in ('bosses', 'gliders')] or ['bosses', 'gliders']; only = [t for t in sys.argv[1:] if t in GLIDERS]
    for t in todo: gliders(only) if t == 'gliders' else bosses()
