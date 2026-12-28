"""Inventory / wheel icons for the 0.2.0 items, rendered from the installed fine meshbins (what the game draws).

Usage: python icons.py banana soda shaker [supply-pistol ...] [--install]
Writes work/icons/<name>.png (+ a review sheet evidence/icons_sheet.png); --install copies them over the game icons
(R242Inventory/<name>.bytes; backpack -> UI/Resources/R23SourceUI/backpack_r23_backpack.png), old files backed up.
Alpha comes from rendering twice (black and white background): a = 1 - (white - black), colour = black / a.
"""
import os, shutil, sys
import numpy as np
from PIL import Image
import itemkit as K

SPEED = '/home/you/ashfall/speed/Assets/Ashfall/Integration/Playable/'
INV = SPEED + 'HandsWeapons/Resources/R242Inventory/'
BACKPACK_ICON = SPEED + 'UI/Resources/R23SourceUI/backpack_r23_backpack.png'
OUT = os.path.join(K.WORK, 'icons')

# name -> (meshbin path without extension, canvas size, fit box (x0, x1, y0, y1) taken from the old icon, view direction)
CONS = K.itemio.CONS; SUP = K.itemio.SUP
ICONS = {
    'banana': (CONS + 'banana', (288, 288), (60, 228, 14, 273), (.55, .30, -.78)),
    'soda': (CONS + 'soda', (288, 288), (60, 228, 14, 273), (.55, .45, -.70)),
    'shaker': (CONS + 'shaker', (288, 288), (60, 228, 14, 273), (.55, .30, -.78)),
}
for fam in ('pistol', 'rifle', 'shells', 'smg', 'sniper'):   # tins face the camera so the family mark is front and centre
    ICONS['supply-' + fam] = (SUP + fam, (288, 192), (47, 240, 9, 182), (.14, .42, -.90))
ICONS['supply-builds'] = (SUP + 'builds', (288, 192), (47, 240, 9, 182), (.62, .55, -.56))
ICONS['backpack'] = (SUP + 'backpack', (288, 192), (60, 228, 9, 182), (.45, .25, -.86))


def target(name):
    return BACKPACK_ICON if name == 'backpack' else INV + name + '.bytes'


def render_alpha(ch, sh, direction, px=1100):
    P = np.concatenate([c.P for c in ch if K.prep_of(c) != 2])
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2
    d = np.asarray(direction, float); d /= np.linalg.norm(d)
    eye = c + d * r * 6; fov = 2 * np.degrees(np.arctan(1.08 / 6))
    k = K.render_pbr(ch, sh, eye, c, size=(px, px), fov=fov, bg=(0, 0, 0))
    w = K.render_pbr(ch, sh, eye, c, size=(px, px), fov=fov, bg=(1, 1, 1))
    k = np.asarray(k, np.float32) / 255; w = np.asarray(w, np.float32) / 255
    a = np.clip(1 - (w - k).mean(-1), 0, 1)
    col = np.clip(k / np.maximum(a[..., None], 1e-3), 0, 1)
    return Image.fromarray((np.dstack([col, a]) * 255 + .5).astype(np.uint8), 'RGBA')


def fit(img, size, box):
    a = np.asarray(img)[..., 3]; ys, xs = np.nonzero(a > 6)
    img = img.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    bw, bh = box[1] - box[0], box[3] - box[2]; s = min(bw / img.width, bh / img.height)
    img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    out = Image.new('RGBA', size, (0, 0, 0, 0))
    out.paste(img, (box[0] + (bw - img.width) // 2, box[2] + (bh - img.height) // 2))
    return out


def make(name):
    path, size, box, d = ICONS[name]
    ch, a, s = K.read_fine(path)
    sh = K.shader_for(a, s)
    im = fit(render_alpha(ch, sh, d), size, box)
    os.makedirs(OUT, exist_ok=True); im.save(os.path.join(OUT, name + '.png'))
    return im


def sheet(names, path):
    ims = [Image.open(os.path.join(OUT, n + '.png')) for n in names]
    W = sum(i.width for i in ims) + 8 * (len(ims) + 1); H = max(i.height for i in ims) * 2 + 24
    out = Image.new('RGB', (W, H), (59, 61, 69)); x = 8
    for i in ims:
        out.paste(i, (x, 8), i)
        dark = Image.new('RGB', i.size, (21, 19, 19)); dark.paste(i, (0, 0), i); out.paste(dark, (x, 16 + max(j.height for j in ims)))
        x += i.width + 8
    out.save(path)


def install(name):
    dst = target(name); os.makedirs(K.BACKUP, exist_ok=True)
    bak = os.path.join(K.BACKUP, '%s-icon.%s.png.bak' % (name, K.STAMP))
    if not os.path.exists(bak): shutil.copy2(dst, bak)
    shutil.copy2(os.path.join(OUT, name + '.png'), dst)
    chk = Image.open(dst); assert chk.size == ICONS[name][1] and chk.mode == 'RGBA', (dst, chk.size, chk.mode)
    print('installed', dst, chk.size)


if __name__ == '__main__':
    names = [n for n in sys.argv[1:] if not n.startswith('--')] or ['banana', 'soda', 'shaker']
    for n in names: make(n); print('icon', n)
    sheet(names, os.path.join(K.EVID, 'icons_sheet_%s.png' % ('consumables' if names == ['banana', 'soda', 'shaker'] else '_'.join(names)[:40])))
    if '--install' in sys.argv:
        for n in names: install(n)
