"""Writes every .ogg again from the cached mixes at the quality in music_lib.Q (no new render).  ./music_run.sh music_encode.py"""
from music_lib import *
from concurrent.futures import ProcessPoolExecutor
def job(f):
    slug, name = f.stem.split('__'); z = np.load(f); X = {k: z[k].astype(F)/32767 for k in z.files}; d = OUT/slug
    if slug == 'take-it-back' and name == 'end': X = {'end': sum(X.values())}
    for k, x in X.items(): p = d/((name if k == 'base' else name+'_hot' if k == 'hot' else k)+'.ogg'); assert p.exists(), p; ogg(p, x, Q)
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: list(ex.map(job, sorted(MIX.glob('*__*.npz'))))
    print(f'{sum(p.stat().st_size for p in OUT.rglob("*.ogg"))/1e6:.2f} MB')
