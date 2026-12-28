#!/usr/bin/env python3
"""Headset versions of the pictures in the content packs (0.5.2).

  tools/pack-pictures.py                make what is missing, print what was made
  tools/pack-pictures.py --app DIR      the pictures that stay inside the app (hands, weapons, grenades), under their own names
                                        in DIR, for Editor/Playable/V052AppPictures.cs
  tools/pack-pictures.py --report FILE  also write one line per picture: block size, quality, bytes

A PNG or JPG is unpacked to four bytes a pixel when the game loads it, on the main thread. The headset's graphics chip
reads ASTC directly, at 1 to 1/9 of that, so the packs carry ASTC under the same file names (Content/PackedPicture.cs
tells them apart by their first bytes). The project keeps the PNG and JPG files; computers go on using those.

The block size is chosen per picture, by the worst of color and alpha in the full-size picture: 6x6 when it comes out at
GOOD decibels or more, else 5x5, else 4x4. Results are cached outside the project, named after the picture's own bytes.
"""
import argparse, hashlib, os, shutil, struct, subprocess, sys, tempfile, zlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'StreamingAssets', 'PlayableR23')
TOOL = os.environ.get('SPEED_ASTCENC', '/home/you/ashfall/tools/gunskins/bin/astcenc')
CACHE = os.environ.get('SPEED_PICTURES', '/home/you/ashfall/campaign/speed/pictures-astc')
GOOD, BLOCKS, SETTINGS = 42.0, (6, 5, 4), 'v1 thorough'
FOLDERS = ['Maps', 'Tracks', 'Styles', 'Appearance', 'Pit']
APP = ['HandsWeapons', 'Explosives']
Image.MAX_IMAGE_PIXELS = None


def wanted(name):
    """Pictures that go through PackedPicture. The rest (skies, previews) are read back by the game and stay as they are."""
    f = os.path.basename(name); folder = name.split('/')[0]
    if not f.lower().endswith(('.png', '.jpg')): return False
    if folder in ('Maps', 'Tracks') or name.startswith('Pit/Floors/'): return f.startswith('tx_') or f.startswith('night-')
    return folder in ('Styles', 'Appearance') or name.startswith(('Pit/Foes/', 'Pit/Props/', 'Pit/Fx/'))


def linear(name):
    stem = os.path.splitext(os.path.basename(name))[0]; folder = name.split('/')[0]
    if folder in ('Maps', 'Tracks') or name.startswith('Pit/Floors/'): return stem.endswith(('_n', '_m', '_r', '_o'))
    if folder in APP: return stem.endswith(('-normal', '-metallic', '-occlusion'))
    if folder == 'Appearance': return not stem.endswith(('baseColor', 'emission'))
    return name.startswith('Styles/detail/')


def levels(img):
    """The picture and its smaller versions, averaged like the engine does it (plain numbers: the project is in gamma space)."""
    level = np.asarray(img, np.float32); out = [level]
    while level.shape[0] > 1 or level.shape[1] > 1:
        h, w = level.shape[:2]
        if h > 1: level = .5 * (level[0:h - h % 2:2] + level[1:h:2])
        if w > 1: level = .5 * (level[:, 0:w - w % 2:2] + level[:, 1:w:2])
        out.append(level)
    return [np.clip(np.floor(l + .5), 0, 255).astype(np.uint8) for l in out]


def encode(tmp, level, block, lin, back=False):
    src, dst, again = (os.path.join(tmp, n) for n in ('l.png', 'l.astc', 'back.png'))
    Image.fromarray(np.ascontiguousarray(level[::-1]), 'RGBA').save(src, compress_level=1)
    subprocess.run([TOOL, '-cl' if lin else '-cs', src, dst, '%dx%d' % (block, block), '-thorough', '-silent', '-j', '2'], check=True)
    data = open(dst, 'rb').read()[16:]; h, w = level.shape[:2]
    assert len(data) == ((w + block - 1) // block) * ((h + block - 1) // block) * 16
    if not back: return data, None
    subprocess.run([TOOL, '-dl' if lin else '-ds', dst, again, '-silent', '-j', '2'], check=True)
    return data, np.asarray(Image.open(again).convert('RGBA'))[::-1]


def db(a, b):
    m = np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2); return 99.0 if m < 1e-9 else float(10 * np.log10(65025 / m))


def quality(was, now):
    """Color counts where it can be seen; alpha on its own."""
    seen = was[..., 3] > 0
    return min(db(was[..., :3][seen], now[..., :3][seen]) if seen.any() else 99.0, db(was[..., 3], now[..., 3]))


def cached(name):
    data = open(os.path.join(ROOT, name), 'rb').read()
    key = hashlib.sha256(('%s %s %s %s ' % (SETTINGS, GOOD, BLOCKS, linear(name))).encode() + data).hexdigest()[:40]
    return os.path.join(CACHE, key[:2], key + '.r26t'), data


def make(name):
    target, data = cached(name)
    if os.path.exists(target): return target, False
    lin = linear(name); chain = levels(Image.open(os.path.join(ROOT, name)).convert('RGBA')); h, w = chain[0].shape[:2]
    with tempfile.TemporaryDirectory() as tmp:
        for block in BLOCKS:
            first, back = encode(tmp, chain[0], block, lin, True); good = quality(chain[0], back)
            if good >= GOOD: break
        body = first + b''.join(encode(tmp, l, block, lin)[0] for l in chain[1:])
    head = b'R26T' + struct.pack('<iiiiiiiiIii', 1, 0, block, block, w, h, len(chain), 1 if lin else 0, zlib.crc32(data), int(round(good * 100)), len(body))
    os.makedirs(os.path.dirname(target), exist_ok=True); part = target + '.part%d' % os.getpid()
    with open(part, 'wb') as f: f.write(head + body)
    os.replace(part, target); return target, True


def names():
    for folder in FOLDERS:
        for at, dirs, files in os.walk(os.path.join(ROOT, folder)):
            dirs.sort()
            for f in sorted(files):
                n = os.path.relpath(os.path.join(at, f), ROOT).replace(os.sep, '/')
                if wanted(n): yield n


def app_pictures(out):
    rows = [f + '/' + n for f in APP for n in sorted(os.listdir(os.path.join(ROOT, f))) if n.endswith('.png')]
    made, new = all_pictures(rows)
    for n, t in made.items():
        os.makedirs(os.path.dirname(os.path.join(out, n)), exist_ok=True); shutil.copyfile(t, os.path.join(out, n))
    return made, new


def all_pictures(rows=None):
    """name -> headset file, made when missing."""
    rows = list(rows if rows is not None else names())
    with ThreadPoolExecutor(10) as pool: done = list(pool.map(make, rows))
    return {n: t for n, (t, _) in zip(rows, done)}, sum(new for _, new in done)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--report'); p.add_argument('--only', default=''); p.add_argument('--app')
    a = p.parse_args(); made, new = app_pictures(a.app) if a.app else all_pictures([n for n in names() if n.startswith(a.only)]); lines, total, was, blocks = [], 0, 0, {}
    for n, t in made.items():
        with open(t, 'rb') as f: head = f.read(48)
        _, _, bx, _, w, h, mips, _, _, good, size = struct.unpack('<iiiiiiiiIii', head[4:])
        total += size; was += w * h * 16 // 3; b = blocks.setdefault(bx, [0, 0]); b[0] += 1; b[1] += size
        lines.append('%-90s %5dx%-5d %dx%d %6.2f dB %9d bytes' % (n, w, h, bx, bx, good / 100, size))
    if a.report: open(a.report, 'w').write('\n'.join(lines) + '\n')
    print('%d pictures, %d new; %.0f MB in memory instead of %.0f MB; %s' % (len(made), new, total / 1e6, was / 1e6, ', '.join('%dx%d: %d (%.0f MB)' % (k, k, v[0], v[1] / 1e6) for k, v in sorted(blocks.items()))))
