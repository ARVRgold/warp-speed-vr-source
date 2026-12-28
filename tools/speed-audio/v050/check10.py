"""The gate of floor 10, on what is INSTALLED (ogg read back).   ../v041/run.sh ../v050/check10.py files+names+step+holes+marks+low+wub+chord+dim+punch+variety
sheet <out.png> cue[:layer][@start,len] ...   from the installed files;   mix <out.png> cue[:layer][@start,len] ...   from the cached mix of the last render"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor10 import *
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
rd = lambda f: sf.read(f, dtype='float32')[0]; J = json.loads((D10/'music.json').read_text()) if (D10/'music.json').exists() else dict(bpm=BPM, cues={}); JC = J['cues']
SHOTS = ('clear', 'sting', 'pickup', 'down', 'start', 'win'); CALM = {'quiet': (-26, -23), 'r01': (-22.5, -18), 'r07': (-24, -14)}
def lays(k): c = JC[k]; return {'base': c['file'], **({'hot': c['hot']} if 'hot' in c else {}), **{q['name']: q['file'] for q in c.get('stems', [])}}
def load(k): return {q: rd(D10/(f+'.ogg')) for q, f in lays(k).items()}
def seam(x): d = np.abs(np.diff(np.r_[x[-2400:], x[:2400]], axis=0)).max(1); return float(d[2399]/max(np.quantile(d, .99), 2e-5))
def flat(q): return [v for x in q for v in flat(x)] if isinstance(q, list) else [q] if isinstance(q, (int, float)) else []
def files(k):
    X = load(k); m = sum(X.values()); p = []; l = lufs(m)[0]; c = JC[k]; lo_, hi_ = CALM.get(k, (-20, -9.5 if 'stems' in c or k == 'chord' else -11.8)); n = round(c['bars']*c.get('beatsPerBar', 4)*60/c.get('bpm', J['bpm'])*SR) if c['loop'] else round(c['seconds']*SR); s = max(map(seam, X.values())) if c['loop'] else 0
    if any(abs(len(x)-n) > (0 if c['loop'] else 2) for x in X.values()): p.append(f'length {[len(x) for x in X.values()]} not {n}')
    if s > 2: p.append('seam')
    pk = {q: round(peakdb(x), 1) for q, x in {**X, 'sum': m}.items()}
    if any(v > -.9 for v in pk.values()): p.append(f'peak {pk}')
    if not lo_ <= l <= hi_: p.append('loudness')
    if not all((D10/(f+'.ogg.meta')).exists() for f in lays(k).values()): p.append('meta')
    if any(v < 0 or v > n/SR+.01 for q in [[x[0] for x in v] if a == 'roots' else v for a, v in c.get('at', {}).items()] for v in flat(q)): p.append('a mark outside the cue')
    kb = sum((D10/(f+'.ogg')).stat().st_size for f in lays(k).values())/1e3; return f'{k:8s} {n/SR:8.3f} s {l:6.1f} LUFS  first layer {lufs(X["base"])[0]:6.1f}  peak {peakdb(m):5.1f}  seam {s:.2f}  {len(X)} layers {kb:5.0f} KB {kb*8/(n/SR*len(X)):4.0f} kbps  {", ".join(p) or "ok"}'
def names():
    need = 'r01 plug quiet r02 r03 r04 r05 r06 r07 r08 r09 boss1 boss2 boss3 chord home band1 band2 band3'.split()+list(SHOTS); have = {f.stem for f in D10.glob('*.ogg')}; used = {f for k in JC for f in lays(k).values()}; p = [f'missing {k}' for k in need if k not in JC]+[f'file without a cue {f}' for f in have-used]+[f'cue without a file {f}' for f in used-have]+[f'no meta {f.name}' for f in D10.iterdir() if f.suffix != '.meta' and not Path(str(f)+'.meta').exists()]+[f'hot and stems {k}' for k in JC if 'hot' in JC[k] and 'stems' in JC[k]]+[f'layers key in {k}' for k in JC if 'layers' in JC[k]]
    g = [l for f in D10.glob('*.meta') for l in f.read_text().splitlines() if l.startswith('guid')]; p += ['a guid twice'] if len(set(g)) != len(g) else []; return f'{len(JC)} cues, {len(have)} files: '+(', '.join(p) or 'names ok')
def step(k):
    """the layers against the mix they were cut from (0 samples off), and against the beat: where in a sixteenth their hits fall"""
    X = load(k); o = []; bad = 0; f = R41.MIX/f'ten_{k}.npz'; Z = np.load(f) if f.exists() else {}
    for q, x in X.items():
        lag = None
        if q in Z: a = x[:SR*12].mean(1); b = Z[q][:SR*12].astype(F).mean(1)/32767; c = sig.fftconvolve(a, b[::-1]); lag = int(np.argmax(np.abs(c)))-(len(b)-1); bad += lag != 0
        y = x.mean(1); e = follow(np.abs(eq(y, ('hp', 60))).astype(F), .5, 25); d = np.maximum(0, e[480:]-e[:-480]); g = JC[k]['beatSeconds']/4*SR; th = np.quantile(d, .97); i = np.flatnonzero((d[1:-1] > th) & (d[1:-1] >= d[:-2]) & (d[1:-1] > d[2:]))+241; ph = np.exp(2j*np.pi*i/g) if len(i) else np.array([1]); m = np.angle(np.average(ph, weights=d[np.clip(i-241, 0, len(d)-1)]))/(2*np.pi)*g/SR*1000; o.append(f'{q} {"-" if lag is None else lag} smp {m:+.0f} ms')
    return f'{k:8s} '+'  '.join(o)+('  PROBLEM' if bad else '')
def holes():
    """how much is left inside the four silent beats, after Vorbis; the click itself may ring for .35 s"""
    out = []
    for k, c in JC.items():
        for a, z in c.get('at', {}).get('mute', []):
            X = load(k); m = sum(X.values()); i, j = int((a+.35)*SR), int((z-.02)*SR); e = m[int((z)*SR)%len(m):][:int(.12*SR)] if z*SR < len(m)-10 else m[:int(.12*SR)]; out.append(f'{k} {a:.3f} to {z:.3f} s: inside {peakdb(m[i:j]):6.1f} dBFS peak, the beat before {lufs(m[max(0, int((a-.6)*SR)):int(a*SR)])[1]:.1f}, first .12 s after it {peakdb(e):.1f}'+('' if peakdb(m[i:j]) < -50 else '  PROBLEM'))
    return '\n'.join(out)
def onsets(k, name, lo=None, hi=None, lay_=None):
    X = load(k); x = (X[lay_] if lay_ else sum(X.values())).mean(1); y = eq(x, ('hp', lo or 25), *([('lp', hi)] if hi else [])); e = follow(np.abs(y).astype(F), .5, 25); r = []; n = len(x); T = JC[k]['at'][name]; T = T if isinstance(T, list) else [T]
    for t in T: i = int((t[0] if isinstance(t, list) else t)*SR); w = e[np.arange(i-2880, i+3840) % n]; d = np.maximum(0, w[384:]-w[:-384]); r.append((int(np.argmax(d))+192-2880)/SR*1000)
    r = np.array(r); return f'{k:7s} {name:9s} {len(r):3d} marks, steepest rise {np.median(r):+.0f} ms, {100*np.mean(np.abs(r) < 25):.0f} % within 25 ms'
def low_(k): x = sum(load(k).values()).mean(1); l = lufs(two(x))[0]; a, b = (10*np.log10((eq(x, *q)**2).mean()+1e-12)-l for q in ((('lp', 60), ('lp', 60), ('hp', 22)), (('hp', 60), ('hp', 60), ('lp', 120), ('lp', 120)))); return f'{k:8s} below 60 Hz {a:6.1f}   60 to 120 {b:6.1f} dB over loudness'
WUBS = [('r02', 0, 16, 'wah'), ('r04', 0, 16, None), ('r05', 8, 10, None), ('r07', 0, 14, 'hot'), ('r09', 4, 6, None), ('boss1', 0, 16, 'low'), ('boss2', 0, 15, None), ('boss3', 0, 16, 'low'), ('home', 61, 69, None)]
def wubs_(a):
    """150 to 1200 Hz with the filter open against closed, drum hits left out (Tower Block +3.7)"""
    k, b0, b1, q_ = a
    if k not in JC: return f'{k} -'
    s = CUES[k](); w = opening(s.N, s.beat, s.wubs); X = load(k); x = X[q_] if q_ else sum(X.values()); hits = [h[0] for p in s.parts if p.inst == 'kit' for h in p.kit.hits if h[1] in ('kick', 'snare', 'rimshot', 'floor', 'low', 'rack', 'mid') and h[2] > .3]; m = eq(x.mean(1), ('hp', 150), ('hp', 150), ('lp', 1200), ('lp', 1200)); n = 480; q = len(m)//n; L = 10*np.log10((m[:q*n].reshape(-1, n)**2).mean(1)+1e-12); W = w[:q*n].reshape(-1, n).mean(1); ok = np.zeros(q, bool); ok[int(s.at(b0)*100):int(s.at(b1)*100)] = True; ok &= L > L.max()-45
    for t in ([] if q_ and q_ != 'hot' else hits): ok[max(0, int(t*100)-1):int(t*100)+9] = False
    L, W = L[ok], W[ok]; return f'{k} {q_ or "all"} bars {b0} to {b1}: open is {L[W > .8].mean()-L[W < .2].mean():+.1f} dB over closed'
def chord():
    """the biggest sounds of the game, as the player hears them (volume .55 x gain): loudest 3 s, and what is below 60 Hz in them"""
    P = [('heavy-medieval', 'onechord'), ('block-party', 'win'), ('on-air', 'win'), ('dead-air', 'fight1')]+[(SLUG, k) for k in ('chord', 'plug', 'home', 'win', 'boss2', 'boss3', 'r09') if k in JC]; o = []
    for sl, k in P:
        c = json.loads((SA/'Pit/Music'/sl/'music.json').read_text())['cues'][k]; X = [rd(SA/'Pit/Music'/sl/(f+'.ogg')) for f in [c['file']]+([c['hot']] if 'hot' in c else [])+[q['file'] for q in c.get('stems', [])]]; m = sum(X)*min(1, .55*c.get('gain', 1)); q = max((lufs(m[i:i+3*SR])[0], i) for i in range(0, max(1, len(m)-3*SR), SR//2)); y = m[q[1]:q[1]+3*SR].mean(1); d = eq(y, ('lp', 60), ('lp', 60)); o.append((q[0], f'{sl}/{k}: loudest 3 s {q[0]:.1f} LUFS at {q[1]/SR:.1f} s, below 60 Hz {10*np.log10((d**2).mean()+1e-12):.1f} dB, peak {peakdb(m):.1f}'))
    return '\n'.join(t for _, t in sorted(o, reverse=True))
def dim():
    """what is left when the layers go or come"""
    o = []
    for k, order in (('boss1', ('echo', 'hook', 'chord', 'beat', 'low')), ('boss3', ('low', 'echo', 'hook', 'chord', 'beat')), ('r02', ())):
        if k not in JC: continue
        X = load(k)
        if k == 'r02': o.append(f'{k}: dry {lufs(X["base"])[0]:.1f}, with '+', '.join(f'{q} {lufs(X["base"]+x)[0]:.1f} (balance off {np.abs(ear.balance(X["base"]+x)[1:8]-aim(2, 1)[1:8]).max():.1f} dB)' for q, x in X.items() if q != 'base')+f', all {lufs(sum(X.values()))[0]:.1f}'); continue
        m = sum(X.values()) if k == 'boss1' else X['base'].copy(); r = [f'{lufs(m)[0]:.1f}']
        for q in order: m = m-X[q] if k == 'boss1' else m+X[q]; r.append(f'{"-" if k == "boss1" else "+"}{q} {lufs(m)[0]:.1f}')
        o.append(f'{k}: '+'  '.join(r))
    return '\n'.join(o)
def get(a, mix=False):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,400').split(',')); k, _, h = a.partition(':')
    if '/' in k: X = {q: rd(SA/'Pit/Music'/(k+x+'.ogg')) for q, x in (('base', ''), ('hot', '_hot')) if (SA/'Pit/Music'/(k+x+'.ogg')).exists()}
    elif mix: Z = np.load(R41.MIX/f'ten_{k}.npz'); X = {q: Z[q].astype(F)/32767 for q in Z.files}
    else: X = load(k)
    x = sum(X[q] for q in h.split('+')) if h else sum(X.values()); return f'{a} {t:g}s', x[int(t*SR):int((t+d)*SR)]
def punch(a):
    n_, x = get(a); y = x.mean(1); o = []
    for k in ((('lp', 150),), (('hp', 1000), ('lp', 6000)), (('hp', 6000),)): z = eq(y, *k, *k); n = len(z)//480; e = (z[:n*480].reshape(n, 480)**2).mean(1); o.append(10*np.log10(np.quantile(e, .95)/(np.median(e)+1e-12)))
    return f'{a:20s} '+' '.join(f'{v:6.1f}' for v in o)
def look(s):
    g = next((p for n in ('gtrL', 'bass', 'twang', 'clean') for p in s.parts if p.name == n and p.lead), None); R = Counter(); D = Counter(); d = {}; e = {}
    for b, l, m, sh in (g.lead if g else []): d.setdefault(int(b//4), []).append((round(b % 4, 2), m))
    for v in d.values(): R[tuple((t, m-v[0][1]) for t, m in v)] += 1
    for p in s.parts:
        if p.inst == 'kit':
            for h in p.kit.hits:
                q = round(h[0]/s.beat*4)/4
                if h[1] in ('kick', 'snare', 'rimshot', 'floor') and h[2] > .4: e.setdefault(int(q//4), set()).add((h[1].replace('rimshot', 'snare'), q % 4))
    for v in e.values(): D[tuple(sorted(v))] += 1
    return s.bpm, {k for k, _ in R.most_common(6) if len(k) > 2}, {k for k, _ in D.most_common(3)}
def variety():
    import songs_a, songs_b, songs_c, songs_d, floor4, floor5, floor6, floor8, floor9; S = {k: f for k, f in CUES.items() if k not in SHOTS}
    for nm_, m in (('on air', floor4), ('deep cuts', floor5), ('space bar', floor6), ('dead on tour', F7), ('medieval', floor8), ('block party', floor9)): S.update({f'{nm_} {k}': f for k, f in m.CUES.items() if k not in SHOTS+('quiet',)})
    S.update({'race/match '+k: f for k, f in TUNES.items()}); L = {}
    for k, f in S.items():
        try: L[k] = look(f())
        except Exception as e: print('  not read:', k, type(e).__name__)
    n = list(L); mine = [k for k in n if k in CUES]; three = []; T = Counter(L[k][0] for k in mine); print('tempos inside the floor used twice:', [t for t, c in T.items() if c > 1] or 'none')
    for i, a in enumerate(n):
        for b in n[i+1:]:
            if a not in mine: continue
            t, r, d = L[a][0] == L[b][0], L[a][1] & L[b][1], L[a][2] & L[b][2]
            if t and r and d: three.append((a, b))
            if (r and d) or (t and d): print(f'  {a} / {b}: tempo {"same" if t else "differs"}, shared riff bars {len(r)}, shared drum bars {len(d)}')
    print(len(mine), 'cues of this floor against', len(n), 'pieces; pairs that share riff, drums and tempo:', three or 'none')
MARKS = [('plug', 'low', None, 200, None), ('plug', 'hook', 400, None, None), ('plug', 'chord', 200, None, None), ('plug', 'beat', None, 150, None), ('plug', 'big', None, None, None), ('r02', 'up', None, None, None), ('r03', 'fall', None, None, 'base'), ('r03', 'climb', None, None, None), ('r04', 'toy', 700, 5000, 'base'), ('r05', 'floors', None, None, None), ('r05', 'riff', None, None, None), ('r06', 'burp', None, 400, 'base'), ('r07', 'click', 1500, None, 'base'), ('r08', 'cymbals', 3000, None, None), ('r09', 'joins', None, None, None), ('r09', 'everybody', None, None, None), ('boss2', 'click', 2500, None, 'base'), ('boss2', 'back', None, None, None), ('boss3', 'sure', 300, 3000, 'base'),
         ('chord', 'on', 1000, None, None), ('home', 'enter', None, None, None), ('home', 'chorus', None, None, None), ('home', 'drop', None, None, None), ('home', 'home', None, None, None), ('home', 'last', None, None, None), ('home', 'click', 2500, None, None), ('clear', 'toy', 1200, 6000, None), ('sting', 'click', 1500, None, None), ('win', 'click', 1500, None, None), ('win', 'toy', 1200, 6000, None)]


if __name__ == '__main__':
    ex = ThreadPoolExecutor(4)
    for m in sys.argv[1].split('+'):
        if m == 'files': print('\n'.join(ex.map(files, JC))); print(f'{len(JC)} cues, {sum(f.stat().st_size for f in D10.iterdir())/1e6:.2f} MB in the folder')
        elif m == 'names': print(names())
        elif m == 'step': print('\n'.join(ex.map(step, [k for k in JC if len(lays(k)) > 1])))
        elif m == 'holes': print(holes())
        elif m == 'marks': print('\n'.join(ex.map(lambda a: onsets(*a), [a for a in MARKS if a[0] in JC])))
        elif m == 'low': print('\n'.join(ex.map(low_, JC)))
        elif m == 'wub': print('\n'.join(map(wubs_, WUBS)))
        elif m == 'chord': print(chord())
        elif m == 'dim': print(dim())
        elif m == 'punch': print('hits over the bed: low, 1 to 6 kHz, above'); print('\n'.join(ex.map(punch, ['on-air/fight1', 'deep-cuts/arena']+[k for k in JC if JC[k]['loop']])))
        elif m == 'variety': variety()
        elif m in ('sheet', 'mix'): ear.sheet([get(a, m == 'mix') for a in sys.argv[3:]], str(LANE10/'evidence'/sys.argv[2]), cols=1, width=1500, fmin=25)
