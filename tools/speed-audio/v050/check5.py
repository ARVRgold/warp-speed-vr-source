"""The gate of floor 5, on what is INSTALLED.   ../v041/run.sh ../v050/check5.py files|beats|low|variety|sheet <out.png> cue[:hot][@start,len] ..."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor5 import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
rd = lambda f: sf.read(f, dtype='float32')[0]; J = json.loads((D5/'music.json').read_text()); JC = J['cues']
def fs(k): return [D5/(JC[k][q]+'.ogg') for q in ('file', 'hot') if q in JC[k]]
def n_of(k): c = JC[k]; return round(c['bars']*c.get('beatsPerBar', 4)*60/c.get('bpm', J['bpm'])*SR) if c['loop'] else round(c['seconds']*SR)
def seam(x): d = np.abs(np.diff(np.r_[x[-2400:], x[:2400]], axis=0)).max(1); return float(d[2399]/np.quantile(d, .99))
def files(k):
    X = [rd(f) for f in fs(k)]; m = sum(X); p = []; l = lufs(m)[0]; c = JC[k]; lo_, hi_ = (-26, -23) if k == 'quiet' else (-20, -12); n = n_of(k)
    if any(abs(len(x)-n) > (0 if c['loop'] else 2) for x in X): p.append(f'length {[len(x) for x in X]} not {n}')
    if c['loop'] and max(map(seam, X)) > 2: p.append('seam')
    if any(peakdb(x) > -.9 for x in [*X, m]): p.append(f'peak {[round(peakdb(x), 1) for x in [*X, m]]}')
    if not lo_ <= l <= hi_: p.append('loudness')
    if not all(Path(str(f)+'.meta').exists() for f in fs(k)): p.append('meta')
    return f'{k:8s} {n/SR:7.3f} s {l:6.1f} LUFS  first layer {lufs(X[0])[0]:6.1f}  peak {peakdb(m):5.1f}  seam {max(map(seam, X)) if c["loop"] else 0:.2f}  {sum(f.stat().st_size for f in fs(k))/1e3:5.0f} KB  {", ".join(p) or "ok"}'


def low_(k):
    """how much floor there is: RMS below 60 Hz and 60 to 120 Hz against the loudness, and the lowest strong note"""
    x = sum(rd(f) for f in fs(k)).mean(1); l = lufs(two(x))[0]; a, b = (10*np.log10((eq(x, *q)**2).mean()+1e-12)-l for q in ((('lp', 60), ('lp', 60), ('hp', 22)), (('hp', 60), ('hp', 60), ('lp', 120), ('lp', 120)))); f, P = sig.welch(x, SR, nperseg=32768); q = (f > 25) & (f < 130); i = np.where(q)[0]; top = P[i].max(); g = next(f[j] for j in i if P[j] > top*.1 and P[j] >= P[j-1] and P[j] >= P[j+1]); return f'{k:8s} below 60 Hz {a:6.1f}   60 to 120 {b:6.1f} dB over loudness   lowest strong note {g:5.1f} Hz   '+'#'*int(max(0, a+32))
def onsets(k, name):
    """does the sound really happen where music.json says?  rise of the energy around every mark, in ms"""
    x = sum(rd(f) for f in fs(k)).mean(1); y = np.abs(eq(x, ('lp', 160), ('lp', 160))) if name != 'strike' else np.abs(x); e = follow(y.astype(F), .5, 25); r = []; n = len(x)
    for t in JC[k]['at'][name]: i = int(t*SR); w = e[np.arange(i-3600, i+4800) % n]; d = np.maximum(0, w[480:]-w[:-480]); j = int(np.argmax(d)); r.append((j+240-3600)/SR*1000)
    r = np.array(r); return f'{k} {name}: {len(r)} marks, steepest rise {np.median(r):+.0f} ms (from {r.min():+.0f} to {r.max():+.0f})'


def look(s):
    g = next((p for p in s.parts if p.name in ('gtrL', 'twang', 'bass') and p.lead), None); R = Counter(); D = Counter(); d = {}
    for b, l, m, sh in (g.lead if g else []): d.setdefault(int(b//4), []).append((round(b % 4, 2), m))
    for v in d.values(): R[tuple((t, m-v[0][1]) for t, m in v)] += 1
    k = next((p for p in s.parts if p.inst == 'kit'), None); e = {}
    for h in (k.kit.hits if k else []):
        q = round(h[0]/s.beat*4)/4
        if h[1] in ('kick', 'snare', 'rimshot', 'floor') and h[2] > .4: e.setdefault(int(q//4), set()).add((h[1].replace('rimshot', 'snare'), q % 4))
    for v in e.values(): D[tuple(sorted(v))] += 1
    return s.bpm, {k for k, _ in R.most_common(6) if len(k) > 2}, {k for k, _ in D.most_common(3)}
def variety():
    import songs_a, songs_b, songs_c, songs_d, floor4; S = {**{k: f for k, f in CUES.items() if JC[k]['loop']}, **{'race/match '+k: f for k, f in TUNES.items()}, **{'on air '+k: f for k, f in floor4.CUES.items() if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win', 'quiet')}}; L = {k: look(f()) for k, f in S.items()}; n = list(L); mine = [k for k in n if k in CUES]; two_ = three = 0; T = Counter(L[k][0] for k in mine); print('tempos inside the floor used twice:', [t for t, c in T.items() if c > 1] or 'none')
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if a not in mine: continue
            t, r, d = L[a][0] == L[b][0], L[a][1] & L[b][1], L[a][2] & L[b][2]; three += bool(t and r and d)
            if r or (t and d) or (d and b in mine): two_ += 1; print(f'  {a} / {b}: tempo {"same" if t else "differs"}, shared riff bars {len(r)}, shared drum bars {len(d)}')
    print(len(mine), 'loops of this floor against', len(n), 'pieces:', three, 'pairs share all three')


def get(a):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,12').split(',')); k, _, h = a.partition(':'); X = [rd(f) for f in fs(k)]; x = X[1] if h == 'hot' else X[0] if h == 'base' else sum(X); return f'{a} {t:g}s', x[int(t*SR):int((t+d)*SR)]
if __name__ == '__main__':
    m = sys.argv[1]; ex = ThreadPoolExecutor(4)
    if m == 'files': print('\n'.join(ex.map(files, JC))); print(f'{sum(f.stat().st_size for f in D5.iterdir())/1e6:.2f} MB in the folder')
    elif m == 'low': print('\n'.join(ex.map(low_, [k for k in JC if JC[k]['loop']])))
    elif m == 'beats': print('\n'.join(ex.map(lambda a: onsets(*a), (('disco', 'shocks'), ('belly', 'heart'), ('boss1', 'heart'), ('boss2', 'stomp'), ('crawl2', 'strike'), ('boiler', 'levels')))))
    elif m == 'variety': variety()
    elif m == 'sheet': ear.sheet([get(a) for a in sys.argv[3:]], str(LANE5/'evidence'/sys.argv[2]), cols=1, width=1500, fmin=25)
