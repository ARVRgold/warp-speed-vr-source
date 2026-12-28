"""New against installed, file by file.   ../v041/run.sh ../v055/check55.py <slug>...     (the backup in the lane folder against what is installed)
samples, channels, rate, size, loudness, peak, seam (jump over the loop in % of the largest step inside), balance in nine octaves against the old file, correlation"""
import sys, json; from pathlib import Path
import numpy as np, soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'v041')); from rig41 import lufs
from concurrent.futures import ThreadPoolExecutor
SA = Path('/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Pit/Music'); LANE = Path('/home/you/ashfall/campaign/speed/v055/music')
def oct9(x, sr): m = x.mean(1); n = len(m)//8192*8192; P = (np.abs(np.fft.rfft(m[:n].reshape(-1, 8192)*np.hanning(8192)))**2).mean(0); f = np.fft.rfftfreq(8192, 1/sr); return np.array([10*np.log10(P[(f >= a) & (f < 2*a)].sum()+1e-9) for a in (31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000)])
def seam(x): d = np.abs(np.diff(x, axis=0)); return 100*np.abs(x[0]-x[-1]).max()/max(d.max(), 1e-9)
def one(a):
    new, old = a; x, sr = sf.read(new, dtype='float32', always_2d=True); y, sq = sf.read(old, dtype='float32', always_2d=True); bad = []
    if (len(x), x.shape[1], sr) != (len(y), y.shape[1], sq): return f'{new.parent.name}/{new.name:18s} SHAPE {len(x)} {len(y)}'
    k, k0 = new.stat().st_size, old.stat().st_size; l, l0 = lufs(x)[0], lufs(y)[0]; p = 20*np.log10(np.abs(x).max()); o = oct9(x, sr)-oct9(y, sr)-(l-l0); c = float((x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())); s, s0 = seam(x), seam(y)
    if k > 1.05*k0: bad.append('SIZE')
    if abs(l-l0) > 1: bad.append('LOUD')
    if p > -.3: bad.append('PEAK')
    if s > max(35, s0+12): bad.append('SEAM')
    if np.abs(o[1:8]).max() > 6: bad.append('balance')
    if c > .97: bad.append('SAME AS BEFORE')
    return f'{new.parent.name}/{new.name:18s} {k/1024:4.0f} kB {100*(k/k0-1):+5.1f} %  {l:6.1f} LUFS ({l-l0:+.1f})  pk {p:5.1f}  seam {s:4.1f}  (was {s0:4.1f})  corr {c:.4f}  oct '+' '.join(f'{q:+.0f}' for q in o)+'  '+' '.join(bad)
if __name__ == '__main__':
    J = [(SA/slug/(b.name.split('.')[0]+'.ogg'), b) for slug in sys.argv[1:] for b in sorted((LANE/'backup'/slug).glob('*.ogg'))]
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, J): print(r, flush=True)
