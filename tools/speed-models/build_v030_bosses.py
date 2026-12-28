#!/usr/bin/env python3
"""Warp Speed 0.3.0: the four boss outfits RIOT, SPLITLIP, VANDAL and THE HEADLINER (sourceIndex 31-34).

  RUN=campaign/speed/v030/characters/work/run.sh      (memory cap + bake lock, warp_art env)
  $RUN build_v030_bosses.py --only riot [--stub]      stage into campaign/speed/v030/characters/work/kit
  $RUN build_v030_bosses.py --install                 copy staged kits into StreamingAssets and add response rows
--stub skips the paint (flat colours), for silhouette work.
"""
import argparse, hashlib, importlib, json, os, shutil, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import boss_kit as B
import build_punk_characters as PB

STAGE = '/home/you/ashfall/campaign/speed/v030/characters/work/kit'
BOSSES = {'riot': ('RIOT', 31, 'boss_riot'), 'splitlip': ('SPLITLIP', 32, 'boss_splitlip'), 'vandal': ('VANDAL', 33, 'boss_vandal'),
          'headliner': ('THE HEADLINER', 34, 'boss_headliner')}


def build(kit, out, stub):
    t0 = time.time(); label, index, mod = BOSSES[kit]; M = importlib.import_module(mod); S = M.build()
    rho = B.pack(S); parts = B.assemble(S, not stub)
    xf = B.poses({p[0]: p[1] for p in parts}, 'spread')
    if stub:            # geometry only: grey maps, no bake
        g = np.full((B.TEX, B.TEX, 3), .5, 'f4'); z = np.zeros((B.TEX, B.TEX, 3), 'f4'); z[..., 2] = 1
        maps = (g, z, g[..., :2] * .5, g[..., 0] * 2, z * 0)
    else: maps = B.bake(S, M.paint, xf, getattr(M, 'LIGHT', None))
    os.makedirs(out, exist_ok=True); B.K.write_meshbin(os.path.join(out, kit + '.meshbin'), parts); B.write_maps(out, kit, *maps)
    g = getattr(M, 'GLOVE', ((.05, .05, .05), (.2, .2, .2), (.5, .1, .1))); PB.glove_maps(*g, out, kit)
    if hasattr(M, 'paint_glove'): M.paint_glove(out, kit)
    json.dump(manifest(kit), open(os.path.join(out, kit + '.json'), 'w'), indent=1)
    nt = {p[0]: len(p[4]) // 3 for p in parts}
    print(f'{kit}: {len(S)} surfaces, {sum(len(p[1]) for p in parts)} verts, {sum(nt.values())} tris, {rho / 1000:.2f} px/mm, {time.time() - t0:.1f}s', nt, flush=True)


def manifest(kit):
    label, index, mod = BOSSES[kit]; M = importlib.import_module(mod)
    m = PB.manifest(kit, dict(label=label.title(), sourceIndex=index, energy=getattr(M, 'ENERGY', 2.6))); return m


LANE = '/home/you/ashfall/campaign/speed/v030/characters'
RESPONSES = os.path.abspath(os.path.join(HERE, '..', '..', 'Assets', 'Ashfall', 'Integration', 'Playable', 'Appearance', 'Resources', 'R23AppearanceMaterialResponses.json'))
THUMBS = os.path.abspath(os.path.join(HERE, '..', '..', 'Assets', 'Ashfall', 'Integration', 'Playable', 'UI', 'Resources', 'R24OutfitThumbnails'))


def register_responses(kits):
    """two rows per kit (body .8/.42, glove .84/.35, like the punk kits), inserted before the closing bracket; the other rows
    and the CRLF line ends stay byte for byte. The old file goes to the lane folder first."""
    raw = open(RESPONSES, 'rb').read(); kits = [k for k in kits if f'"styleId": "{k}"'.encode() not in raw]
    if not kits: return print('response rows already there')
    shutil.copyfile(RESPONSES, os.path.join(LANE, 'R23AppearanceMaterialResponses.' + time.strftime('%Y%m%d_%H%M') + '.json')); nl = '\r\n' if b'\r\n' in raw else '\n'; rows = []
    for k in kits:
        for mi, (floor, scale) in enumerate(((.8, .42), (.84, .35))):
            row = {'styleId': k, 'sourceIndex': BOSSES[k][1], 'materialIndex': mi, 'materialCount': 2, 'rawMapFactors': False, 'publishedNonmetal': False, 'roughnessFloor': floor,
                   'dielectricScale': scale, 'expected': dict(manifest(k)['materials'][mi], specularFactor=1)}
            rows.append('\n'.join('    ' + ln for ln in json.dumps(row, indent=2).split('\n')).replace('\n', nl))
    end = raw.rstrip(b'\r\n'); tail = f'{nl}  ]{nl}}}'.encode(); assert end.endswith(tail), 'unexpected end of the responses table'; cut = len(end) - len(tail)
    out = raw[:cut] + (',' + nl + (',' + nl).join(rows)).encode() + raw[cut:]; json.loads(out.decode()); open(RESPONSES, 'wb').write(out); print('response rows added:', kits)


def install(kits, thumbs):
    for f in sorted(os.listdir(STAGE)):
        if f.split('.')[0].split('-')[0] in kits: shutil.copyfile(os.path.join(STAGE, f), os.path.join(PB.APPEAR, f)); PB.write_meta(os.path.join(PB.APPEAR, f))
    register_responses(kits); pattern = open(os.path.join(THUMBS, '030.png.meta')).read(); old = pattern.split('guid: ')[1][:32]
    for k in kits:
        f = f'{BOSSES[k][1]:03d}.png'; src = os.path.join(thumbs, f)
        if not os.path.exists(src): print('no thumbnail', src); continue
        shutil.copyfile(src, os.path.join(THUMBS, f)); m = os.path.join(THUMBS, f + '.meta')
        if not os.path.exists(m): open(m, 'w').write(pattern.replace(old, hashlib.md5(('warp-v030-thumb:' + f).encode()).hexdigest()))
    print('installed', kits)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--out', default=STAGE); ap.add_argument('--stub', action='store_true')
    ap.add_argument('--install', action='store_true'); ap.add_argument('--thumbs', default=os.path.join(LANE, 'work', 'thumbs')); a = ap.parse_args()
    if a.install: install([k for k in BOSSES if not a.only or k in a.only.split(',')], a.thumbs); sys.exit()
    for k in BOSSES:
        if not a.only or k in a.only.split(','): build(k, a.out, a.stub)
