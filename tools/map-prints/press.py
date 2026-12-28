"""Warp Speed 0.3.1 map prints: from two raw pictures of a place (its colors, its shape) to a screen print in three or four spot inks.

Raw pictures come from Unity (Editor/Playable/V020MapPrintBake, V031RaceMapBake via V031RaceMapShots), 2048 px on the long side:
  NAME.color.png  the lit place, magenta where there is nothing
  NAME.shape.bin  float32 x 4 per pixel, bottom row first: normal x, normal z, height (world y), depth from the camera (0 = nothing)
  NAME.json       the rectangle and what else the print needs
How a print is made
  1. The colors are smoothed until only patches are left, and stretched to the map's own range.
  2. Every pixel gets the ink nearest to its hue (or none), as solid, screen (dots) or bare paper by how light it is.
  3. The black plate: outlines where the height or the surface breaks, a printed shadow cast by the heights, dots in the dark parts.
  4. The plates are laid on paper a little off register, with worn solids, at 2x, then halved.
"""
import hashlib, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../speed-ui/v030')
from zine import noise, smooth, screen, paper
def seed_of(name): return int(hashlib.md5(name.encode()).hexdigest()[:6], 16)

def rgb(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], np.float32) / 255
TONER = rgb(0x151313)

class Raw:
    def __init__(s, path):
        s.meta = json.load(open(path + '.json')); w, h = s.meta['width'], s.meta['height']; s.w, s.h = w, h
        s.rgb = np.asarray(Image.open(path + '.color.png').convert('RGB'), np.float32) / 255
        q = np.fromfile(path + '.shape.bin', np.float32).reshape(h, w, 4)[::-1]
        s.nx, s.nz, s.y, s.depth = (np.nan_to_num(q[..., i].copy()) for i in range(4)); s.hit = s.depth > 0
        s.ny = np.sqrt(np.clip(1 - s.nx ** 2 - s.nz ** 2, 0, 1))
        void = (s.rgb[..., 0] > .94) & (s.rgb[..., 1] < .06) & (s.rgb[..., 2] > .94)
        s.void = void | ~s.hit

def box(a, r): return ndi.uniform_filter(a, r * 2 + 1, mode='nearest')
def flat(img, mask, r, eps):
    """Edge-keeping smoothing (guided by the picture's own brightness): texture goes, patches stay."""
    m = mask.astype(np.float32); g = img.mean(-1); n = box(m, r) + 1e-4
    mg = box(g * m, r) / n; vg = box(g * g * m, r) / n - mg * mg; out = []
    for i in range(3):
        p = img[..., i]; mp = box(p * m, r) / n; cv = box(g * p * m, r) / n - mg * mp; a = cv / (vg + eps); b = mp - a * mg
        out.append(box(a * m, r) / n * g + box(b * m, r) / n)
    return np.clip(np.stack(out, -1), 0, 1)

def hsv(img):
    mx, mn = img.max(-1), img.min(-1); d = mx - mn + 1e-6; r, g, b = img[..., 0], img[..., 1], img[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h % 360, d / (mx + 1e-4), mx

def lines(raw, step, px, crease=.55, slope=2.2):
    """Black where the depth jumps by more than `step` meters (beyond what the slope of the surface explains), thinner where the surface folds."""
    d = np.where(raw.hit, raw.depth, raw.depth.max() + 60 if raw.hit.any() else 0); o = np.zeros(d.shape, np.float32); fold = np.zeros_like(o)
    for ax in (0, 1):
        a, b, c = np.roll(d, 1, ax), d, np.roll(d, -1, ax); jump = np.abs(a + c - 2 * b); o = np.maximum(o, (jump > step).astype(np.float32))
        dot = raw.nx * np.roll(raw.nx, -1, ax) + raw.ny * np.roll(raw.ny, -1, ax) + raw.nz * np.roll(raw.nz, -1, ax); fold = np.maximum(fold, ((dot < crease) & raw.hit).astype(np.float32))
    o[0] = o[-1] = 0; o[:, 0] = o[:, -1] = 0
    keep = ndi.binary_dilation(o > 0, iterations=1); lab, n = ndi.label(keep, np.ones((3, 3)))
    if n: size = ndi.sum_labels(keep, lab, np.arange(n + 1)); keep = keep & (size[lab] > 90)                       # single leaves and gravel are not outlines
    thick = ndi.gaussian_filter(keep.astype(np.float32), px * .5); out = smooth(.28, .42, thick)
    fk = ndi.binary_opening(fold > 0, iterations=0); return out, smooth(.35, .6, ndi.gaussian_filter(fk.astype(np.float32), .9))

def cast(raw, metres_px, sun=(-.62, .62), rise=.55, reach=60):
    """Printed shadow: which pixels lie behind something taller, seen from straight above. sun = direction to the light in pixels (x right, y down)."""
    y = np.where(raw.hit, raw.y, raw.y[raw.hit].min() if raw.hit.any() else 0).astype(np.float32); sh = np.zeros(y.shape, bool); L = math.hypot(*sun)
    for k in np.unique(np.round(np.geomspace(2, reach, 22))):
        ox, oy = int(round(sun[0] / L * k)), int(round(sun[1] / L * k)); up = np.roll(y, (-oy, -ox), (0, 1))
        sh |= up - y > k * metres_px * rise + .4
    return ndi.binary_opening(sh, iterations=1)

def dots(p, scr, soft=.10): return smooth(-soft, soft, p - scr) * (p > .02)

def lay(base, cov, ink): c = cov[..., None]; return base * (1 - c) + ink[None, None] * c
def shift(a, dx, dy): return ndi.shift(a, (dy, dx), order=1, mode='nearest')
def to8(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
