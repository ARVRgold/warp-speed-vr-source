"""Builds the Warp Speed 0.3.0 poster lane. Run with the warp_art env:
    /home/you/miniconda3/envs/warp_art/bin/python build.py [group ...] [--only id,id] [--out DIR] [--jobs N]
Groups: riffs duets tracks modes records gigs toys icons patches jacket peek backs. Without --out the PNGs, their .meta files and index.json go into
Assets/Ashfall/Integration/Playable/UI/Resources/Warp030. Drafts: give --out a scratch folder (no .meta, no index)."""
import argparse, importlib, os, sys, time
from multiprocessing import get_context
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.abspath(HERE + '/../../..')
DEST = ROOT + '/Assets/Ashfall/Integration/Playable/UI/Resources/Warp030'
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(v, '1')
GR, NN = 'riffs_gas_road', 'riffs_noise_nerve'
RIFFS = {**{n: (GR, 'gas') for n in 'pilot_light hard_landing slam_dance redline slow_burn chain_reaction'.split()}, **{n: (GR, 'road') for n in 'rolling_stage toll_booth live_wire lit_fuse long_play ghost_note'.split()},
         **{n: (NN, 'noise') for n in 'power_chord downstroke feedback_loop double_time smashed_guitar wall_of_sound'.split()}, **{n: (NN, 'nerve') for n in 'thick_skin blood_drive roadie merch_table hold_music second_encore'.split()}}
DUETS = {'mains_hum': 'road', 'pinball': 'gas', 'full_chord': 'noise', 'cash_out': 'road'}

def jobs():
    out = [('riffs', n) for n in RIFFS] + [('duets', n) for n in DUETS]
    for m in ('scenes', 'gigs', 'toys', 'icons', 'patches', 'jacket', 'peek'):
        if os.path.exists(HERE + '/' + m + '.py'): out += importlib.import_module(m).JOBS
    return out

def run(q):
    group, name, out = q; t = time.time(); from zine import poster, quantize, INK
    if group == 'riffs': m, fam = RIFFS[name]; im = quantize(poster(name, getattr(importlib.import_module(m), name)(), [INK[fam]]))
    elif group == 'duets': im = quantize(poster(name, getattr(importlib.import_module('duets'), name)(), [INK[DUETS[name]], INK['gold']], band=INK['gold']))
    else: im = importlib.import_module({'tracks': 'scenes', 'modes': 'scenes', 'records': 'scenes', 'backs': 'peek'}.get(group, group)).make(group, name)
    p = '%s/%s/%s.png' % (out, group, name); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p, optimize=True)
    if group == 'jacket': importlib.import_module('jacket').write_json(p[:-4] + '.json', im.places)
    return group, name, time.time() - t

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('groups', nargs='*'); ap.add_argument('--only'); ap.add_argument('--out'); ap.add_argument('--jobs', type=int, default=10); o = ap.parse_args()
    only = set(o.only.split(',')) if o.only else None; t = time.time()
    todo = [(g, n, o.out or DEST) for g, n in jobs() if (not o.groups or g in o.groups) and (not only or n in only)]
    todo.sort(key=lambda j: j[0] != 'jacket')                     # the longest job starts first
    with get_context('fork').Pool(min(o.jobs, len(todo))) as p: done = list(p.imap_unordered(run, todo, 1))
    print('%d pictures in %.1f s; slowest %s' % (len(done), time.time() - t, max(done, key=lambda d: d[2])))
    if not o.out:
        import assets; sys.exit(0 if assets.finish(DEST, list(jobs())) else 1)
