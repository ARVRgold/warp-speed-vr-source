#!/usr/bin/env python3
"""Warp Speed: OXBLOOD ACE, the Nano Banana 3 pilot (campaign/speed/characters/nb3) as a PlayableR23 appearance kit.

Route (campaign/speed/characters/LOG.md): every part is a closed sweep fitted to the turnaround's front / side / back
part masks in N-space (nb3_geometry), then the turnaround's colour, detail normals and metal/rough are projected
onto the atlas from all views with a depth test (nb3_bake), then exported in the exact 14-part rigid kit format
(nb3_export) so arm IK, joint bands, first-person hiding, ragdoll, LAN sync and bots work unchanged.

Usage (gunskins env, memory-capped):
  python build_nb3_pilot.py --out DIR            # stage a kit in DIR (default: campaign work/kit)
  python build_nb3_pilot.py --install            # write into StreamingAssets/PlayableR23/Appearance
"""
import argparse, json, os, shutil, sys, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import punk_kitlib as K
K.to_metric = lambda part, P: np.asarray(P, float)   # N-space is metric for every part
K.PAD = 6
import nb3_source as N
import nb3_geometry as GEO
import nb3_export as X
import nb3_bake as B
import build_punk_characters as PB
import nb3_glove as GL

KIT = 'oxblood_ace'
LABEL = 'Oxblood Ace'
SOURCE_INDEX = 30
TEX = 2048          # base colour atlas; normal + metal/smooth ship at TEX // 2
STAGE = '/home/you/ashfall/campaign/speed/characters/work/kit'
GLOVE = ((.065, .052, .045), (.17, .14, .12), (.45, .07, .08))


def manifest():
    m = lambda f: f'{KIT}-{f}.png'
    return {
        "version": 1, "id": KIT, "label": LABEL, "sourceIndex": SOURCE_INDEX,
        "eyeToShoulder": round(float(X.EYE_TO_SHOULDER), 4), "bodyRear": round(float(X.BODY_REAR), 4),
        "gloveMaterialIndex": 1,
        "leftWrist": [0.001026332217453563, 0.022985152075430573, -0.05350169563455417],
        "rightWrist": [-0.001026332217453563, 0.022985152075430573, -0.05350169563455417],
        "stabilizePreviewLegs": True, "chestplateFollowsJacket": True,
        "materials": [
            {"color": [1, 1, 1, 1], "metallic": 1, "roughness": 1, "doubleSided": False,
             "baseColor": m('body-baseColor'), "normal": m('body-normal'), "metallicMap": m('body-metallic'),
             "occlusion": "", "emission": "", "emissionColor": [0, 0, 0],
             "emissionEnergy": 1.0, "normalScale": 1.0, "occlusionStrength": 1},
            {"color": [1, 1, 1, 1], "metallic": 1, "roughness": 1, "doubleSided": False,
             "baseColor": m('glove-baseColor'), "normal": m('glove-normal'), "metallicMap": m('glove-metallic'),
             "occlusion": m('glove-occlusion'), "emission": "", "emissionColor": [0, 0, 0],
             "emissionEnergy": 1.0, "normalScale": 1.0, "occlusionStrength": 1}]}


def write_maps(outdir, base, nrm, mr):
    def save(arr, path):
        a = (np.clip(arr, 0, 1) * 255 + .5).astype(np.uint8)
        a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], -1) if a.shape[-1] == 3 else a
        Image.fromarray(a, 'RGBA').save(path, optimize=True)
    save(base, os.path.join(outdir, f'{KIT}-body-baseColor.png'))
    half = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3))
    n = half(nrm * 2 - 1); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    save(n * .5 + .5, os.path.join(outdir, f'{KIT}-body-normal.png'))
    m = half(mr)
    met = np.zeros(m.shape[:2] + (4,)); met[..., 0] = m[..., 0]; met[..., 3] = 1 - m[..., 1]
    save(met, os.path.join(outdir, f'{KIT}-body-metallic.png'))


def build(outdir, glove=True):
    t0 = time.time()
    os.makedirs(outdir, exist_ok=True)
    surfs = GEO.build_all()
    for s in surfs: X.surface_sign(s)
    rho = K.pack(surfs, TEX)
    print(f'packed {len(surfs)} surfaces at {rho:.0f} texels/m ({rho / 1000:.2f} px/mm) in {time.time() - t0:.1f}s')
    base, nrm, mr, stats = B.bake(surfs, TEX)
    print(f'baked in {time.time() - t0:.1f}s')
    for part, tag, miss in stats:
        if miss > .02: print(f'  {part}/{tag}: {miss * 100:.1f}% texels from fallback')
    parts = X.assemble(surfs, TEX)
    K.write_meshbin(os.path.join(outdir, KIT + '.meshbin'), parts)
    write_maps(outdir, base, nrm, mr)
    if glove:
        PB.glove_maps(GLOVE[0], GLOVE[1], GLOVE[2], outdir, KIT)
        GL.paint(outdir, KIT); print('gloves: fingerless repaint done')
    json.dump(manifest(), open(os.path.join(outdir, KIT + '.json'), 'w'), indent=1)
    nv = sum(len(p[1]) for p in parts); nt = sum(len(p[4]) // 3 for p in parts)
    for p in parts: print(f'  {p[0]:11s} {len(p[1]):6d} v {len(p[4]) // 3:6d} t')
    print(f'{KIT}: {len(surfs)} surfaces, {nv} verts, {nt} tris; {time.time() - t0:.1f}s')
    return surfs, parts


def register_responses():
    """append the kit's two material-response rows (body .8/.42, glove .84/.35, like the punk kits) by exact-byte
    insertion before the table's closing bracket; other rows and the file's newline style stay untouched."""
    raw = open(PB.RESPONSES, 'rb').read()
    if f'"styleId": "{KIT}"'.encode() in raw: return False
    nl = '\r\n' if b'\r\n' in raw else '\n'
    man = manifest(); rows = []
    for mi, (floor, scale) in enumerate(((.8, .42), (.84, .35))):
        exp = dict(man['materials'][mi]); exp['specularFactor'] = 1
        row = {"styleId": KIT, "sourceIndex": SOURCE_INDEX, "materialIndex": mi, "materialCount": 2,
               "rawMapFactors": False, "publishedNonmetal": False, "roughnessFloor": floor,
               "dielectricScale": scale, "expected": exp}
        rows.append('\n'.join('    ' + ln for ln in json.dumps(row, indent=2).split('\n')))
    tail = f'{nl}  ]{nl}}}'.encode()
    end = raw.rstrip(b'\r\n')
    assert end.endswith(tail.rstrip(b'\r\n')), 'unexpected responses table tail'
    cut = len(end) - len(tail)
    ins = (',' + nl + (',' + nl).join(r.replace('\n', nl) for r in rows)).encode()
    out = raw[:cut] + ins + raw[cut:]
    json.loads(out.decode())
    open(PB.RESPONSES, 'wb').write(out)
    return True


def install(stage):
    dst = PB.APPEAR
    for f in sorted(os.listdir(stage)):
        if not f.startswith(KIT + '.') and not f.startswith(KIT + '-'): continue
        shutil.copyfile(os.path.join(stage, f), os.path.join(dst, f))
        PB.write_meta(os.path.join(dst, f))
        print('installed', os.path.join(dst, f))
    print('responses rows added' if register_responses() else 'responses rows already present')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=STAGE)
    ap.add_argument('--install', action='store_true', help='after staging, copy into StreamingAssets and register')
    a = ap.parse_args()
    build(a.out)
    if a.install: install(a.out)
