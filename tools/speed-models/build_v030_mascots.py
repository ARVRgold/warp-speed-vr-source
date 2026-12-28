#!/usr/bin/env python3
"""Warp Speed 0.3.0: the 31 mascots that replace the character models of 0.1 and 0.2 (same ids and sourceIndex 0 to 30, so saves and online play keep working).

  RUN=campaign/speed/v030/characters/work/run.sh           (memory cap + bake lock, warp_art env)
  $RUN build_v030_mascots.py --only cinder_scout [--stub]  stage into campaign/speed/v030/characters/work/mascots
  $RUN build_v030_mascots.py --install [--only ..]         copy staged kits over the old ones and bring the surface tables up to date
Textures: base color 1024, the other maps 512 or 256, a third of the memory of the kits they replace."""
import argparse, json, os, shutil, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'speed-outfits'))
import boss_kit as B
import build_punk_characters as PB
import build_v030_bosses as BB
import mascot_kit as M
from mascot_palettes import PALETTES
_fl = B.figure_light
def _even(surfs, xf, ndir=80):       # the back is lit like the front: prints are meant to be read by whoever chases you
    un, out = _fl(surfs, xf, ndir); return un, [(a, np.maximum(k, .80 * a)) for a, k in out]
B.figure_light = _even
STAGE = '/home/you/ashfall/campaign/speed/v030/characters/work/mascots'

def sculptor(kit):
    for m in ('mascots_a', 'mascots_b', 'mascots_c'):
        mod = __import__(m)
        if hasattr(mod, kit): return getattr(mod, kit)
    raise SystemExit('no such mascot: ' + kit)

def build(kit, out, stub):
    t0 = time.time(); p = PALETTES[kit]; S = [s for s in sculptor(kit)() if s is not None]; rho = B.pack(S); parts = B.assemble(S, True); xf = B.poses({q[0]: q[1] for q in parts}, 'spread')
    if stub: g = np.full((B.TEX, B.TEX, 3), .5, 'f4'); z = np.zeros((B.TEX, B.TEX, 3), 'f4'); z[..., 2] = 1; maps = (g, z, g[..., :2] * .5, g[..., 0] * 2, z * 0)
    else:
        import mascot_details
        maps = B.bake(S, M.paint_with(p['pal'], p['face_name'], p['inks'], getattr(mascot_details, kit, None)), xf, dict(k=.42, normal=1.3, hl=.7))
    os.makedirs(out, exist_ok=True); B.K.write_meshbin(os.path.join(out, kit + '.meshbin'), parts); base, nrm, mr, occ, emi = maps; q = lambda c: os.path.join(out, f'{kit}-body-{c}.png')
    B.png(B.half(base), q('baseColor')); B.png(B.nrm3(B.half(nrm, 4)) * .5 + .5, q('normal')); m = B.half(mr, 4); B.png(np.stack([m[..., 0], 0 * m[..., 0], 0 * m[..., 0], m[..., 1]], -1), q('metallic')); o = B.half(occ[..., None], 8); B.png(np.concatenate([0 * o, .35 + .65 * o, 0 * o], -1), q('occlusion')); B.png(B.half(emi, 4), q('emission'))
    g = p['glove']; PB.glove_maps(*g, out, kit); json.dump(manifest(kit), open(os.path.join(out, kit + '.json'), 'w'), indent=1); nt = {a[0]: len(a[4]) // 3 for a in parts}
    print(f'{kit}: {len(S)} surfaces, {sum(nt.values())} tris, {rho / 1000:.2f} px/mm, {time.time() - t0:.1f}s, head {nt["AvatarHead"]}, jacket {nt["Jacket"]}', flush=True)

def manifest(kit): p = PALETTES[kit]; return PB.manifest(kit, dict(label=kit.replace('_', ' ').title(), sourceIndex=p['index'], energy=2.4))

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--out', default=STAGE); ap.add_argument('--stub', action='store_true'); ap.add_argument('--install', action='store_true'); ap.add_argument('--thumbs'); ap.add_argument('--jobs', type=int, default=3); a = ap.parse_args(); kits = [k for k in PALETTES if not a.only or k in a.only.split(',')]
    if a.install: import mascot_install; mascot_install.install(kits, STAGE, manifest, a.thumbs); sys.exit()
    if a.jobs > 1 and len(kits) > 1:       # each kit in its own process, a few at a time
        import subprocess; from concurrent.futures import ThreadPoolExecutor
        run = lambda k: subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--only', k, '--out', a.out, '--jobs', '1'] + ['--stub'] * a.stub, capture_output=True, text=True)
        with ThreadPoolExecutor(a.jobs) as ex: [print((r.stdout + r.stderr).strip(), flush=True) for r in ex.map(run, kits)]
        sys.exit()
    for k in kits:
        try: build(k, a.out, a.stub)
        except Exception as e: import traceback; traceback.print_exc(); print('FAILED', k, e, flush=True)
