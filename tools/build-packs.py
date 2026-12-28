#!/usr/bin/env python3
"""Makes the content packs that ship beside the Quest app (0.3.2).

  tools/build-packs.py --out DIR            write DIR/<name>.pack and DIR/packs.json
  tools/build-packs.py --check DIR          read every file back out of the packs and compare it with the project

A pack is a plain zip (open it with any zip program). The same content always gives the same file, byte for byte on the
same machine, so a store update only downloads the packs that changed. The zip comment is the content id; the build
puts the ids into the app, and the app refuses a pack with another id (Content/ContentPacks.cs).

Since 0.5.2 the pictures of maps, floors, foes and outfits go in as the headset's graphics chip reads them, under the
same names (tools/pack-pictures.py makes them, Content/PackedPicture.cs loads them). --png builds packs with the
project's own PNG and JPG files instead, to compare the two on a computer (-contentPacks DIR).

New content: put it in one of the folders below and build. When a pack nears the size limit, give one of its folders,
or a new folder, a pack of its own here. Nothing in the game code needs to change.
"""
import argparse, hashlib, importlib.util, json, os, struct, sys, zipfile, zlib
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'StreamingAssets', 'PlayableR23')
PACKS = {                       # pack name (shown to the player when it is missing): folders below PlayableR23
    'maps': ['Maps', 'Tracks', 'Styles'],
    'guns': ['WeaponSkins'],
    'outfits': ['Appearance'],
    'pit': ['Pit'],
}
DEFLATE = {'.bytes', '.meshbin', '.json', '.skinbin', '.r26t', '.rgb9e5', '.bin', '.txt'}   # the rest is compressed already
PNG = os.environ.get('SPEED_PACKS_PNG') == '1'
LIMIT = 1900 * 1000 * 1000      # Meta recommends at most 2 GB for one asset file; the reader has no zip64


def headset_pictures(names):
    """name -> file made by tools/pack-pictures.py, for those of the names that are loaded that way."""
    spec = importlib.util.spec_from_file_location('pack_pictures', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pack-pictures.py'))
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    return tool.all_pictures([n for n in names if tool.wanted(n)])[0]


def desktop_pictures():
    """Painted guns carry their maps twice: PNG for computers, one compressed file (.r26t) for the headset, which never opens
    the PNGs. They stay out when the compressed file was made from exactly these PNGs (as in V030LeaveOutDesktopPaint.cs)."""
    base = os.path.join(ROOT, 'WeaponSkins')
    out = set()
    for profile in json.load(open(os.path.join(base, 'index.json')))['profiles']:
        for skin in profile.get('skins') or []:
            names = [skin.get(k) for k in ('albedo', 'surface', 'astc', 'proxy')]
            if not all(names) or not all(os.path.exists(os.path.join(base, n)) for n in names):
                continue
            albedo, surface, astc, _ = names
            data = open(os.path.join(base, astc), 'rb').read()
            at, good = 0, True
            for kind, png in enumerate((albedo, surface)):
                head = data[at:at + 48]
                good = good and len(head) == 48 and head[:4] == b'R26T' and struct.unpack_from('<i', head, 40)[0] == kind and \
                    struct.unpack_from('<I', head, 36)[0] == zlib.crc32(open(os.path.join(base, png), 'rb').read())
                at += 48 + struct.unpack_from('<i', head, 44)[0] if len(head) == 48 else 0
            if good and at == len(data):
                out |= {os.path.join(base, albedo), os.path.join(base, surface)}
            else:
                print('build-packs: %s/%s keeps its PNGs, the compressed file does not match' % (profile['id'], skin['id']))
    return out


def content(folders):
    """(name below PlayableR23, path) of every file the headset needs, sorted."""
    rows, left_out = [], []
    unused = desktop_pictures() if 'WeaponSkins' in folders else set()
    for folder in folders:
        base = os.path.join(ROOT, folder)
        if not os.path.isdir(base):
            sys.exit('build-packs: no folder ' + base)
        for at, dirs, files in os.walk(base):
            dirs.sort()
            for f in files:
                if f.endswith('.meta') or f.startswith('.'):
                    continue
                path = os.path.join(at, f)
                name = os.path.relpath(path, ROOT).replace(os.sep, '/')
                (left_out if path in unused else rows).append((name, path))
    if not PNG:
        made = headset_pictures([n for n, _ in rows])
        rows = [(n, made.get(n, path)) for n, path in rows]
    return sorted(rows), sorted(left_out)


def make(job):
    name, folders, out = job
    rows, left_out = content(folders)
    digest = hashlib.sha256()
    for n, path in rows:
        data = open(path, 'rb').read()
        digest.update(('%s %d %08x\n' % (n, len(data), zlib.crc32(data))).encode())
    ident = digest.hexdigest()
    target = os.path.join(out, name + '.pack')
    if not same(target, ident):
        with zipfile.ZipFile(target + '.part', 'w', allowZip64=False) as z:
            z.comment = ident.encode()
            for n, path in rows:
                info = zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0))
                info.external_attr = 0o644 << 16
                deflate = os.path.splitext(path)[1].lower() in DEFLATE     # by what it holds, not by its name
                info.compress_type = zipfile.ZIP_DEFLATED if deflate else zipfile.ZIP_STORED
                z.writestr(info, open(path, 'rb').read(), compresslevel=9 if deflate else None)
        os.replace(target + '.part', target)
    size = os.path.getsize(target)
    if size > LIMIT:
        sys.exit('build-packs: %s is %d bytes, over the %d limit; give one of its folders a pack of its own' % (name, size, LIMIT))
    return {'name': name, 'file': name + '.pack', 'id': ident, 'bytes': size, 'files': len(rows), 'folders': folders}, len(left_out)


def same(target, ident):
    try:
        with zipfile.ZipFile(target) as z:
            return z.comment.decode() == ident
    except (OSError, zipfile.BadZipFile):
        return False


def check(folder):
    listed = json.load(open(os.path.join(folder, 'packs.json')))
    bad = 0
    for row in listed['packs']:
        rows, left_out = content(row['folders'])
        target = os.path.join(folder, row['file'])
        with zipfile.ZipFile(target) as z:
            names = {i.filename for i in z.infolist()}
            wrong = [n for n, path in rows if n not in names or z.read(n) != open(path, 'rb').read()]
            ok = not wrong and len(names) == len(rows) == row['files'] and z.comment.decode() == row['id'] and os.path.getsize(target) == row['bytes']
        bad += not ok
        print('%-4s %-8s %4d files %7.1f MB%s' % ('ok' if ok else 'BAD', row['name'], len(names), row['bytes'] / 1e6, '' if ok else '  ' + ', '.join(wrong[:3])))
    return bad


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out'); p.add_argument('--check'); p.add_argument('--png', action='store_true')
    a = p.parse_args()
    if a.png:
        os.environ['SPEED_PACKS_PNG'] = '1'
        PNG = True
    if a.check:
        sys.exit(1 if check(a.check) else 0)
    if not a.out:
        p.error('--out or --check')
    os.makedirs(a.out, exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        done = list(pool.map(make, [(n, f, a.out) for n, f in PACKS.items()]))
    with open(os.path.join(a.out, 'packs.json'), 'w') as f:
        json.dump({'version': 1, 'packs': [row for row, _ in done]}, f, indent=1)
        f.write('\n')
    # For the store: ovr-platform-util upload-quest-build ... --assets_dir DIR --asset_files_config DIR/store-asset-files.json
    with open(os.path.join(a.out, 'store-asset-files.json'), 'w') as f:
        json.dump({row['file']: {'required': True} for row, _ in done}, f, indent=1)
        f.write('\n')
    for row, skipped in done:
        print('%-8s %4d files %7.1f MB%s' % (row['name'], row['files'], row['bytes'] / 1e6, '  (%d desktop pictures left out)' % skipped if skipped else ''))
