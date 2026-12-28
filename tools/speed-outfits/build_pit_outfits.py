#!/usr/bin/env python3
"""The four characters of THE PIT: ROADIE 35, SOUS SHARK 36, LOST PROPERTY 37, ENCORE WIDOW 38.

    tools/speed-pit/foe.sh ../speed-outfits/build_pit_outfits.py [--only roadie,sous_shark] [--draft] [--look] [--gloves] [--thumbs] [--check] [--install]

Builds the kits into campaign/speed/v040/characters/kits/<id>/ (full: --gloves --look; quick: --draft --look). --thumbs, --check and --install work
on what is built there: --install checks, then copies the files into the game with their .meta, the two response rows each and the picture for the
menu card. One character = one file next to this one."""
import argparse, importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from outfitkit import STAGE                                                                                                        # noqa: E402

KITS = dict(roadie=35, sous_shark=36, lost_property=37, encore_widow=38)
CARD = dict(roadie='#16a9b4', sous_shark='#ff3d7a', lost_property='#6a35d8', encore_widow='#a4dc1c')                               # the ink behind the menu card
GAME = os.path.abspath(os.path.join(HERE, '..', '..', 'Assets')); APPEAR = os.path.join(GAME, 'StreamingAssets', 'PlayableR23', 'Appearance'); PLAY = os.path.join(GAME, 'Ashfall', 'Integration', 'Playable')
RESPONSES = os.path.join(PLAY, 'Appearance', 'Resources', 'R23AppearanceMaterialResponses.json'); THUMBS = os.path.join(PLAY, 'UI', 'Resources', 'R24OutfitThumbnails')
MAPS = [f'body-{m}.png' for m in ('baseColor', 'normal', 'metallic', 'occlusion', 'emission')] + [f'glove-{m}.png' for m in ('baseColor', 'normal', 'metallic', 'occlusion')]


def files(k): return [k + '.json', k + '.meshbin'] + [f'{k}-{m}' for m in MAPS]


def check(k):
    """The rules the game has for a kit; prints the numbers next to two shipped ones, stops at what would break."""
    import json
    import numpy as np
    sys.path.insert(0, os.path.join(HERE, '..', 'speed-models')); import avatar_render as AR, boss_check as BC
    root = os.path.join(STAGE, k); BC.STAGE = root; BC.check(k); parts = AR.read_meshbin(os.path.join(root, k + '.meshbin')); prof = json.load(open(os.path.join(root, k + '.json'))); by = {}
    for p in parts: by.setdefault(p['name'], []).append(p['pos'])
    by = {n: np.concatenate(v) for n, v in by.items()}; tris = sum(len(np.asarray(p['idx']).reshape(-1, 3)) for p in parts); neck = by['AvatarHead'][np.hypot(by['AvatarHead'][:, 0], by['AvatarHead'][:, 2]) < .10]
    want = [(len(by) == 14, f'14 parts, not {len(by)}'), (tris <= 46000, f'{tris} triangles are more than any kit has'), (prof['sourceIndex'] == KITS[k], 'number'), (all(np.isfinite(p['pos']).all() and np.isfinite(p['nrm']).all() for p in parts), 'broken points'),
            (all(p['uv'].min() >= -.001 and p['uv'].max() <= 1.001 for p in parts), 'uv outside the sheet'), (len(neck) > 0, 'no neck'), (all(os.path.exists(os.path.join(root, f)) for f in files(k)), 'files missing')]
    for n, (a, b) in dict(UpperArm=(-.60, .57), Forearm=(-.55, .50), Thigh=(-.62, .61), Shin=(-.60, .57)).items():
        for s in 'LR': y = by[s + n][:, 1]; want.append((abs(y.min() - a) < .04 and abs(y.max() - b) < .04, f'{s}{n} spans {y.min():.3f} to {y.max():.3f}'))
    bad = [m for ok, m in want if not ok]; print('CHECK', k, 'ok' if not bad else 'WRONG: ' + '; '.join(bad), flush=True); return not bad


def thumb(k): import outfit_look as OL; OL.thumb(OL.Kit(k), CARD[k], os.path.join(STAGE, k, f'{KITS[k]:03d}.png'))


def put(a, b):
    """New file, then swap: the test copies share these files by hard link, writing into them would change a running test."""
    import shutil
    shutil.copyfile(a, b + '.new~'); os.replace(b + '.new~', b)


def install(kits):
    """The files with their .meta, two response rows each, the picture for the card. Keeps a dated copy of the response table."""
    import hashlib, json, re, shutil, time
    sys.path.insert(0, os.path.join(HERE, '..', 'speed-models')); import build_punk_characters as PB
    raw = open(RESPONSES, 'rb').read(); nl = '\r\n' if b'\r\n' in raw else '\n'; table = json.loads(raw); dump = lambda q: ((json.dumps(q, indent=2) + '\n').replace('\n', nl)).encode(); assert dump(table) == raw, 'the response table is written another way now'                       # noqa: E731
    for k in kits:
        for f in files(k): put(os.path.join(STAGE, k, f), os.path.join(APPEAR, f)); PB.write_meta(os.path.join(APPEAR, f))
        man = json.load(open(os.path.join(STAGE, k, k + '.json'))); assert man['sourceIndex'] == KITS[k]; table['entries'] = [e for e in table['entries'] if e['styleId'] != k]
        for i, (floor, scale) in enumerate(((.8, .42), (.84, .35))): table['entries'].append(dict(styleId=k, sourceIndex=KITS[k], materialIndex=i, materialCount=2, rawMapFactors=False, publishedNonmetal=False, roughnessFloor=floor, dielectricScale=scale, expected=dict(man['materials'][i], specularFactor=1)))
        n = f'{KITS[k]:03d}.png'; put(os.path.join(STAGE, k, n), os.path.join(THUMBS, n)); meta = os.path.join(THUMBS, n + '.meta')
        if not os.path.exists(meta): open(meta, 'w', newline='').write(re.sub(r'guid: \w+', 'guid: ' + hashlib.md5(('speed-pit-outfit-card:' + n).encode()).hexdigest(), open(os.path.join(THUMBS, '034.png.meta'), newline='').read(), count=1))
        print('installed', k, flush=True)
    if dump(table) != raw: keep = os.path.join(os.path.dirname(os.path.dirname(STAGE)), 'backup', 'R23AppearanceMaterialResponses' + time.strftime('.%Y%m%d_%H%M%S') + '.json'); os.makedirs(os.path.dirname(keep), exist_ok=True); open(keep, 'wb').write(raw); open(RESPONSES + '.new~', 'wb').write(dump(table)); os.replace(RESPONSES + '.new~', RESPONSES)


def look(q): import outfit_look as OL; getattr(OL, q[1])(OL.Kit(q[0]))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); [ap.add_argument('--' + n, action='store_true') for n in ('draft', 'look', 'gloves', 'thumbs', 'check', 'install', 'noshape')]; a = ap.parse_args(); kits = [k for k in KITS if not a.only or k in a.only.split(',')]
    for k in kits:
        m = importlib.import_module(k)
        only_after = a.noshape or ((a.thumbs or a.check or a.install) and not (a.draft or a.gloves or a.look))                         # those three work on what is built
        if not only_after: f = m.make(); assert f.index == KITS[k]; f.build(a.draft)
        if a.gloves: import outfit_look as OL; from outfitkit import gloves; q = OL.Kit(k); gloves(k, m.GLOVE, OL.face(q, **getattr(m, 'FACE', {})), getattr(m, 'PATTERNS', None), tweak=getattr(m, 'tweak', None))
        if a.look:                                                                                                                # light drawings side by side
            from multiprocessing import get_context
            with get_context('spawn').Pool(2) as pool: pool.map(look, [(k, 'sheet'), (k, 'game'), (k, 'proof')])
            print('looked', k, flush=True)
        if a.thumbs or a.install: thumb(k)
        if (a.check or a.install) and not check(k): sys.exit('not installed: ' + k)
    if a.install: install(kits)
