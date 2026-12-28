"""Puts pressed prints into the project:  pack.py PRINTDIR [FACES.png]
Copies PRINTDIR/*.png to Resources/V020MapPrints, writes the .meta of new files (same import settings as the others) and prints.json."""
import glob, hashlib, json, os, re, shutil, sys
from PIL import Image
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/Ashfall/Integration/Playable/Input/Resources/V020MapPrints/'); P = os.path.normpath(P) + '/'
META = open(P + 'hull.png.meta').read()

def meta(name, alpha=False):
    path = P + name + '.meta'
    if os.path.exists(path): return
    m = re.sub(r'guid: [0-9a-f]{32}', 'guid: ' + hashlib.md5(('v031-map-print-' + name).encode()).hexdigest(), META)
    if alpha: m = m.replace('alphaUsage: 0', 'alphaUsage: 1').replace('alphaIsTransparency: 0', 'alphaIsTransparency: 1')
    open(path, 'w').write(m)

def main():
    src = sys.argv[1]; book = json.load(open(P + 'prints.json')); rows = {r['id']: r for r in book['prints']}
    for f in sorted(glob.glob(src + '/*.png')):
        name = os.path.basename(f); r = json.load(open(src + '/rows/' + name[:-4] + '.json')); track = name.startswith('track-'); key = 'track:' + r['id'] if track else r['id']
        Image.open(f).convert('RGB').quantize(160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(P + name, optimize=True); meta(name);          # a few inks need no more colors, and the project stays small
        o = dict(id=key, minX=r['left'], minZ=r['bottom'], maxX=r['right'], maxZ=r['top'], width=r['pw'], height=r['ph'])
        if track: o.update(yaw=r['yaw'], pitch=r['pitch'])
        else: o['manifestSha256'] = r['manifestSha256']
        rows[key] = o
    book['prints'] = sorted(rows.values(), key=lambda r: (r['id'].startswith('track:'), r['id'])); open(P + 'prints.json', 'w').write(json.dumps(book, indent=4) + '\n')
    if len(sys.argv) > 2: shutil.copyfile(sys.argv[2], P + 'race-faces.png'); meta('race-faces.png', True)
    print(len(book['prints']), 'prints')
if __name__ == '__main__': main()
