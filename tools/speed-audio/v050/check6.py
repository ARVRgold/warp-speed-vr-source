"""The gate of floor 6, on what is INSTALLED.   ../v041/run.sh ../v050/check6.py files|dry|low|beats|wub|variety|sheet <out.png> cue[:layer][@start,len] ..."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor6 import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
rd = lambda f: sf.read(f, dtype='float32')[0]; J = json.loads((D6/'music.json').read_text()); JC = J['cues']
def fs(k): return [D6/(JC[k][q]+'.ogg') for q in ('file', 'hot') if q in JC[k]]
def n_of(k): c = JC[k]; return round(c['bars']*c.get('beatsPerBar', 4)*60/c.get('bpm', J['bpm'])*SR) if c['loop'] else round(c['seconds']*SR)
def seam(x): d = np.abs(np.diff(np.r_[x[-2400:], x[:2400]], axis=0)).max(1); return float(d[2399]/max(1e-4, np.quantile(d, .99)))
def files(k):
    X = [rd(f) for f in fs(k)]; m = sum(X); p = []; l = lufs(m)[0]; c = JC[k]; lo_, hi_ = (-26, -23) if k == 'quiet' else (-20, -12); n = n_of(k)
    if any(abs(len(x)-n) > (0 if c['loop'] else 50) for x in X): p.append(f'length {[len(x) for x in X]} not {n}')
    if c['loop'] and max(map(seam, X)) > 2: p.append('seam')
    if any(peakdb(x) > -.9 for x in [*X, m]): p.append(f'peak {[round(peakdb(x), 1) for x in [*X, m]]}')
    if not lo_ <= l <= hi_: p.append('loudness')
    if not all(Path(str(f)+'.meta').exists() for f in fs(k)): p.append('meta')
    return f'{k:8s} {n/SR:7.3f} s {l:6.1f} LUFS  layers {" ".join(f"{lufs(x)[0]:6.1f}" for x in X):14s} peak {peakdb(m):5.1f}  seam {max(map(seam, X)) if c["loop"] else 0:.2f}  {sum(f.stat().st_size for f in fs(k))/1e3:5.0f} KB  {", ".join(p) or "ok"}'


def env(x, ms=5): n = int(SR*ms/1000); e = (x**2).mean(1); e = e[:len(e)//n*n].reshape(-1, n).mean(1); return 10*np.log10(e+1e-12)
def fall(e, i, z, ref, down=30):
    """ms after 5 ms step i until the level stays `down` dB under ref, up to step z"""
    w = np.where(e[i:z] > ref-down)[0]; return (w[-1]+1)*5 if len(w) else 0
def dry_(k):
    """Where the score says stop (or the figure is over): how long until 30 dB less, and how much is left after a quarter of a second."""
    s = CUES[k](); X = [rd(f) for f in fs(k)]; r = []; stops = getattr(s, 'quiet', getattr(s, 'stops', []))
    if k == 'updown': X = X[:1]      # only gravity stops
    x = sum(X); e = env(x); T_ = [(s.at(b, q), min(s.L, s.at(b, q+min(l, 90)))) for b, q, l in stops]
    for a, z in T_:
        if z-a < .1: continue
        if k == 'bar' and z-a > 1: z = s.at(19, 2)-.02
        i, j = int(a*200), int(z*200)-3; ref = e[max(0, i-60):i].max(); u = e[i+50:j] if j-i > 52 else e[max(i, j-3):j]; r.append((fall(e, i, j, ref), float(u.max()-ref), z-a))
    if not r: return f'{k:8s} no stop in the score'
    t = max(q[0] for q in r); bad = t > 250; return f'{k:8s} {len(r)} stops: silent after {t:3.0f} ms at most, then {max(q[1] for q in r):6.1f} dB   {"TAIL" if bad else "ok"}'
def low_(k):
    x = sum(rd(f) for f in fs(k)).mean(1); l = lufs(two(x))[0]; a, b = (10*np.log10((eq(x, *q)**2).mean()+1e-12)-l for q in ((('lp', 60), ('lp', 60), ('hp', 22)), (('hp', 60), ('hp', 60), ('lp', 120), ('lp', 120)))); f, P = sig.welch(x, SR, nperseg=32768); i = np.where((f > 25) & (f < 130))[0]; top = P[i].max(); g = next(f[j] for j in i if P[j] > top*.1 and P[j] >= P[j-1] and P[j] >= P[j+1]); return f'{k:8s} below 60 Hz {a:6.1f}   60 to 120 {b:6.1f} dB over loudness   lowest strong note {g:5.1f} Hz   '+'#'*int(max(0, a+32))
def onsets(k, name):
    x = rd(fs(k)[0]).mean(1); e = follow(np.abs(x).astype(F), .5, 25); r = []; n = len(x); M_ = JC[k]['at'][name]; M_ = M_ if isinstance(M_, list) else [M_]
    for t in M_: t = t[0] if isinstance(t, list) else t; i = int(t*SR); w = e[np.arange(i-3600, i+4800) % n]; d = np.maximum(0, w[480:]-w[:-480]); r.append((int(np.argmax(d))+240-3600)/SR*1000)
    r = np.array(r); return f'{k} {name}: {len(r)} marks, steepest rise {np.median(r):+.0f} ms (from {r.min():+.0f} to {r.max():+.0f})'


def heard(x, w, hits, beat, t0, d):
    m = x.mean(1); b = eq(m, ('hp', 150), ('hp', 150), ('lp', 1200), ('lp', 1200)); n = 480; k = len(b)//n; L = 10*np.log10((b[:k*n].reshape(-1, n)**2).mean(1)+1e-12); W = w[:k*n].reshape(-1, n).mean(1); ok = np.zeros(k, bool); ok[int(t0*100):int((t0+d)*100)] = True
    for t in hits: ok[max(0, int(t*100)-1):int(t*100)+9] = False
    L, W = L[ok], W[ok]; return L[W > .8].mean()-L[W < .2].mean(), np.corrcoef(L, W)[0, 1]
def wubs_heard(a):
    k, name, b0, b1 = a; s = CUES[k](); w = opening(s.N, s.beat, s.wubs); X = [rd(f) for f in fs(k)]; h = [q[0] for p in s.parts if p.inst == 'kit' for q in p.kit.hits if q[1] in ('kick', 'snare', 'rimshot', 'floor', 'low', 'rack', 'mid') and q[2] > .3]; o = []
    for q, x in (('cold', X[0]), ('hot', sum(X))): g, c = heard(x, w, h, s.beat, s.at(b0), s.at(b1)-s.at(b0)); o.append(f'{q} {g:+5.1f} dB ({c:.2f})')
    return f'{k+", "+name:24s} '+'   '.join(o)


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
    import songs_a, songs_b, songs_c, songs_d, floor4, floor5; short = ('clear', 'sting', 'pickup', 'down', 'start', 'win'); S = {k: f for k, f in CUES.items() if k not in short}; DRY[0] = True
    S.update({**{'race/match '+k: f for k, f in TUNES.items()}, **{'on air '+k: f for k, f in floor4.CUES.items() if k not in short}, **{'deep cuts '+k: f for k, f in floor5.CUES.items() if k not in short}}); L = {k: look(f()) for k, f in S.items()}; n = list(L); mine = [k for k in n if k in CUES]; three = 0; T_ = Counter(L[k][0] for k in mine); print('tempos inside the floor used twice:', [t for t, c in T_.items() if c > 1] or 'none')
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if a not in mine: continue
            t, r, d = L[a][0] == L[b][0], L[a][1] & L[b][1], L[a][2] & L[b][2]; three += bool(t and r and d)
            if r or (t and d) or (d and b in mine): print(f'  {a} / {b}: tempo {"same" if t else "differs"}, shared riff bars {len(r)}, shared drum bars {len(d)}')
    print(len(mine), 'cues of this floor against', len(n), 'pieces:', three, 'pairs share all three')


def get(a):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,12').split(',')); k, _, h = a.partition(':'); X = [rd(f) for f in fs(k)]; x = X[1] if h in ('hot', 'up') else X[0] if h in ('base', 'down') else sum(X); return f'{a} {t:g}s', x[int(t*SR):int((t+d)*SR)]
if __name__ == '__main__':
    m = sys.argv[1]; ex = ThreadPoolExecutor(4)
    if m == 'files': print('\n'.join(ex.map(files, JC))); print(f'{sum(f.stat().st_size for f in D6.iterdir())/1e6:.2f} MB in the folder')
    elif m == 'dry': print('\n'.join(ex.map(dry_, JC)))
    elif m == 'low': print('\n'.join(ex.map(low_, [k for k in JC if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win')])))
    elif m == 'beats': print('\n'.join(ex.map(lambda a: onsets(*a), (('launch', 'count'), ('launch', 'liftoff'), ('bar', 'stopHits'), ('bar', 'cowbell'), ('updown', 'slam'), ('mini', 'rings'), ('dressing', 'doorOpen'), ('boss1', 'adoreHer'), ('boss2', 'slam'), ('echo', 'call'), ('echo', 'answer'), ('ride', 'theSong')))))
    elif m == 'wub': print('\n'.join(map(wubs_heard, (('launch', 'lift off', 10, 14), ('hull', 'pulses', 0, 8), ('fight1', 'half speed', 8, 12), ('fight2', 'groove', 0, 8), ('fight2', 'heavy', 8, 12), ('updown', 'falling', 0, 16), ('chase', 'drums and wub', 0, 8), ('chase', 'riff', 8, 16), ('chase', 'full', 20, 32), ('boss2', 'weight', 0, 12)))))
    elif m == 'variety': variety()
    elif m == 'sheet': ear.sheet([get(a) for a in sys.argv[3:]], str(LANE6/'evidence'/sys.argv[2]), cols=1, width=1500, fmin=25)
