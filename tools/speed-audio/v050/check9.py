"""The gate of floor 9, on what is INSTALLED.   ../v041/run.sh ../v050/check9.py files|low|beats|wub|variety|holes ... or sheet <out.png> cue[:hot|:base][@start,len] ...
Several at once: check9.py files+low+beats"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor9 import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
rd = lambda f: sf.read(f, dtype='float32')[0]; J = json.loads((D9/'music.json').read_text()) if (D9/'music.json').exists() else dict(bpm=BPM, cues={}); JC = J['cues']
def fs(k): return [f for f in (D9/(k+'.ogg'), D9/(k+'_hot.ogg')) if f.exists()]
def seam(x): d = np.abs(np.diff(np.r_[x[-2400:], x[:2400]], axis=0)).max(1); return float(d[2399]/np.quantile(d, .99))
def files(k):
    X = [rd(f) for f in fs(k)]; m = sum(X); p = []; l = lufs(m)[0]; c = JC[k]; lo_, hi_ = (-26, -23) if k == 'quiet' else (-20, -12); n = round(c['bars']*240/c.get('bpm', J['bpm'])*SR) if c['loop'] else round(c['seconds']*SR)
    if ('hot' in c) != (len(X) > 1): p.append('hot layer')
    if any(abs(len(x)-n) > (0 if c['loop'] else 2) for x in X): p.append(f'length {[len(x) for x in X]} not {n}')
    if c['loop'] and max(map(seam, X)) > 2: p.append('seam')
    if any(peakdb(x) > -.9 for x in [*X, m]): p.append(f'peak {[round(peakdb(x), 1) for x in [*X, m]]}')
    if not lo_ <= l <= hi_: p.append('loudness')
    if not all(Path(str(f)+'.meta').exists() for f in fs(k)): p.append('meta')
    flat = [v for q in c.get('at', {}).values() for v in (np.ravel([x[:1] if isinstance(x, list) and len(x) > 2 else x for x in q]) if isinstance(q, list) and q and not (isinstance(q[0], list) and len(q[0]) != 2) else [x[0] for x in q] if isinstance(q, list) else [q])]
    if any(v < 0 or v > n/SR+.01 for v in flat): p.append('a mark outside the cue')
    return f'{k:10s} {n/SR:7.3f} s {l:6.1f} LUFS  first layer {lufs(X[0])[0]:6.1f}  peak {peakdb(m):5.1f}  seam {max(map(seam, X)) if c["loop"] else 0:.2f}  {sum(f.stat().st_size for f in fs(k))/1e3:5.0f} KB  {", ".join(p) or "ok"}'
def low_(k):
    x = sum(rd(f) for f in fs(k)).mean(1); l = lufs(two(x))[0]; a, b = (10*np.log10((eq(x, *q)**2).mean()+1e-12)-l for q in ((('lp', 60), ('lp', 60), ('hp', 22)), (('hp', 60), ('hp', 60), ('lp', 120), ('lp', 120)))); return f'{k:10s} below 60 Hz {a:6.1f}   60 to 120 {b:6.1f} dB over loudness   '+'#'*int(max(0, a+32))
def onsets(k, name, lo=None, hi=None):
    """does the sound really happen where music.json says?  the steepest rise of the energy around every mark, in ms"""
    x = sum(rd(f) for f in fs(k)).mean(1); y = eq(x, ('hp', lo or 25), *([('lp', hi)] if hi else [])); e = follow(np.abs(y).astype(F), .5, 25); r = []; n = len(x)
    for t in JC[k]['at'][name]: i = int((t[0] if isinstance(t, list) else t)*SR); w = e[np.arange(i-2880, i+3840) % n]; d = np.maximum(0, w[384:]-w[:-384]); r.append((int(np.argmax(d))+192-2880)/SR*1000)
    r = np.array(r); return f'{k} {name}: {len(r)} marks, steepest rise {np.median(r):+.0f} ms, {100*np.mean(np.abs(r) < 25):.0f} % within 25 ms'
def holes():
    """is the hole of soundcheck a hole?  loudness of the beat before against the band inside it (above 300 Hz, the far drum is lower)"""
    x = sum(rd(f) for f in fs('soundcheck')).mean(1); y = eq(x, ('hp', 300)); b = 60/108; v = [10*np.log10((y[int((t-b)*SR):int(t*SR)]**2).mean()/(y[int((t+.12)*SR):int((t+b*.8)*SR)]**2).mean()) for t, _ in JC['soundcheck']['at']['hole']]; return 'soundcheck: the hole is '+' '.join(f'{q:.0f}' for q in v)+' dB quieter than the beat before it'
def wubs_():
    """as wubcheck.py: 150 to 1200 Hz with the filter open against closed, drum hits left out"""
    out = []
    for k, name, b0, b1 in (('express', 'tunnel', 12, 16), ('laundromat', 'wash', 0, 8), ('laundromat', 'spin', 12, 16), ('mini', 'red', 4, 6), ('mini', 'green', 6, 8), ('goingup', 'rave', 32, 40), ('window', 'helicopter', 16, 24), ('boss1', 'king', 0, 8), ('boss2', 'climb', 0, 16)):
        if not fs(k): continue
        s = CUES[k](); w = opening(s.N, s.beat, s.wubs); x = sum(rd(f) for f in fs(k)); hits = [h[0] for p in s.parts if p.inst == 'kit' for h in p.kit.hits if h[1] in ('kick', 'snare', 'rimshot', 'floor', 'low', 'rack', 'mid') and h[2] > .3]+[t for _, g in getattr(s, 'percs', []) for t, _, v in marks(s, g, 'KB', 'KO', 'KH', 'KS', 'drum', 'drumhi', 'door', 'rail', 'lidhard', 'anvil') if v > .5]
        m = eq(x.mean(1), ('hp', 150), ('hp', 150), ('lp', 1200), ('lp', 1200)); n = 480; q = len(m)//n; L = 10*np.log10((m[:q*n].reshape(-1, n)**2).mean(1)+1e-12); W = w[:q*n].reshape(-1, n).mean(1); ok = np.zeros(q, bool); ok[int(s.at(b0)*100):int(s.at(b1)*100)] = True
        for t in hits: ok[max(0, int(t*100)-1):int(t*100)+9] = False
        L, W = L[ok], W[ok]; out.append(f'{k}, {name}: open is {L[W > .8].mean()-L[W < .2].mean():+.1f} dB over closed (Tower Block +3.7)')
    return '\n'.join(out)


def punch(a):
    """as punch.py: how far the hits stand out (dB, 95th percentile over the median of 10 ms energy) below 150 Hz, 1 to 6 kHz, above 6 kHz; and how much of the time is dense"""
    n_, x = get(a+'@0,200'); y = x.mean(1); o = []
    for k in ((('lp', 150),), (('hp', 1000), ('lp', 6000)), (('hp', 6000),)): z = eq(y, *k, *k); n = len(z)//480; e = (z[:n*480].reshape(n, 480)**2).mean(1); o.append(10*np.log10(np.quantile(e, .95)/(np.median(e)+1e-12)))
    return f'{a:20s} '+' '.join(f'{v:6.1f}' for v in o)


def look(s):
    g = next((p for n in ('gtrL', 'bass', 'twang', 'clean') for p in s.parts if p.name == n and p.lead), None); R = Counter(); D = Counter(); d = {}
    for b, l, m, sh in (g.lead if g else []): d.setdefault(int(b//4), []).append((round(b % 4, 2), m))
    for v in d.values(): R[tuple((t, m-v[0][1]) for t, m in v)] += 1
    e = {}
    for p in s.parts:
        if p.inst == 'kit':
            for h in p.kit.hits:
                q = round(h[0]/s.beat*4)/4
                if h[1] in ('kick', 'snare', 'rimshot', 'floor') and h[2] > .4: e.setdefault(int(q//4), set()).add((h[1].replace('rimshot', 'snare'), q % 4))
    for _, g in getattr(s, 'percs', []):
        for t, w, v in marks(s, g, 'KB', 'KO', 'KS', 'drum', 'door', 'rail', 'lid', 'barrelhi', 'chop', 'anvil', 'cowlo'): q = round(t/s.beat*4)/4; e.setdefault(int(q//4), set()).add((w, q % 4))
    for v in e.values(): D[tuple(sorted(v))] += 1
    return s.bpm, {k for k, _ in R.most_common(6) if len(k) > 2}, {k for k, _ in D.most_common(3)}
def variety():
    import songs_a, songs_b, songs_c, songs_d, floor4, floor5; S = {**{k: f for k, f in CUES.items() if k in JC and JC[k]['loop']}, **{'race/match '+k: f for k, f in TUNES.items()}, **{'on air '+k: f for k, f in floor4.CUES.items() if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win', 'quiet')}, **{'deep cuts '+k: f for k, f in floor5.CUES.items() if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win', 'quiet')}}; L = {k: look(f()) for k, f in S.items()}; n = list(L); mine = [k for k in n if k in CUES]; three = 0; T = Counter(L[k][0] for k in mine); print('tempos inside the floor used twice:', [t for t, c in T.items() if c > 1] or 'none')
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if a not in mine: continue
            t, r, d = L[a][0] == L[b][0], L[a][1] & L[b][1], L[a][2] & L[b][2]; three += bool(t and r and d)
            if r or (t and d) or (d and b in mine): print(f'  {a} / {b}: tempo {"same" if t else "differs"}, shared riff bars {len(r)}, shared drum bars {len(d)}')
    print(len(mine), 'loops of this floor against', len(n), 'pieces:', three, 'pairs share all three')


def get(a):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,12').split(',')); k, _, h = a.partition(':')
    if '/' in k: X = [rd(f) for f in (SA/'Pit/Music'/(k+'.ogg'), SA/'Pit/Music'/(k+'_hot.ogg')) if f.exists()]
    else: X = [rd(f) for f in fs(k)]
    x = X[1] if h == 'hot' else X[0] if h == 'base' else sum(X); return f'{a} {t:g}s', x[int(t*SR):int((t+d)*SR)]
if __name__ == '__main__':
    ex = ThreadPoolExecutor(4)
    for m in sys.argv[1].split('+'):
        if m == 'files': print('\n'.join(ex.map(files, JC))); print(f'{len(JC)} cues, {sum(f.stat().st_size for f in D9.iterdir())/1e6:.2f} MB in the folder')
        elif m == 'low': print('\n'.join(ex.map(low_, [k for k in JC if JC[k]['loop']])))
        elif m == 'beats': print('\n'.join(ex.map(lambda a: onsets(*a), (('rushhour', 'honk', 500, 3000), ('alley', 'hey', 300, 4000), ('express', 'joints', None, 200), ('laundromat', 'machines', None, 600), ('mini', 'horns', 250, 4000), ('goingup', 'doors', None, None), ('boss1', 'shock', None, 200), ('boss2', 'beats', None, 300), ('sitin', 'hits', None, 500), ('party', 'jump', None, 200)))))
        elif m == 'holes': print(holes())
        elif m == 'wub': print(wubs_())
        elif m == 'punch': print('hits over the bed: low, 1 to 6 kHz, above'); print('\n'.join(ex.map(punch, ['on-air/fight1', 'on-air/fight2', 'deep-cuts/fight1', 'deep-cuts/arena']+[k for k in CUES if CUES[k]().loop])))
        elif m == 'variety': variety()
        elif m == 'sheet': ear.sheet([get(a) for a in sys.argv[3:]], str(LANE9/'evidence'/sys.argv[2]), cols=1, width=1500, fmin=25)
