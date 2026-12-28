"""Reads what is on disk. sfx_run.sh sfx_check.py [--sheet=prefix]: warnings too alike, too long, too slow; levels; loops; size; missing names."""
import sys, json, itertools
from sfx_kit import *
import soundfile as sf
import sfx_pit_world, sfx_pit_f1, sfx_pit_f2, sfx_pit_f3, sfx_pit_extra  # noqa
def load(n): return sf.read(str(OUTP/(n+'.ogg')), dtype='float32')[0]
FB = np.geomspace(90, 12000, 27)
def feat(x, T=.9, k=18):
    x = np.r_[x[:ns(T)], np.zeros(max(0, ns(T)-len(x)))]; f, t, S = sig.stft(x, SR, nperseg=2048, noverlap=1536); P = abs(S)**2; E = np.array([P[(f >= a) & (f < b)].sum(0) for a, b in zip(FB, FB[1:])]); j = np.array_split(np.arange(E.shape[1]), k); E = np.array([E[:, q].mean(1) for q in j]).T; L = 10*np.log10(E/E.max()+1e-5); return (L+50).clip(0)/50
def main():
    J = json.loads((OUTP/'sounds.json').read_text()); miss = [n for n in CUES if n not in J]; print(len(J), 'names; registered but not on disk:', miss[:20]); files = {n+(f'_{i+1}' if v['takes'] > 1 else ''): v for n, v in J.items() for i in range(v['takes'])}
    orphans = sorted({p.stem for p in OUTP.glob('*.ogg')}-set(files)); print('files not in the list:', orphans[:20]); tells = [n for n in J if '_tell' in n]; X = {n: load(n) for n in tells}; Fe = {n: feat(x) for n, x in X.items()}
    print(len(tells), 'warnings; outside 0.35 to 0.92 s:', [(n, round(len(x)/SR, 2)) for n, x in X.items() if not .35 <= len(x)/SR <= .92]); A = np.array([Fe[n].ravel() for n in tells]); A = A-A.mean(0); A = A/np.linalg.norm(A, axis=1, keepdims=True); S = A@A.T; ps = sorted(((float(S[i, j]), tells[i], tells[j]) for i, j in itertools.combinations(range(len(tells)), 2)), reverse=True)
    print('closest warnings (1 = same):'); [print(f'  {s:.3f} {a:30s} {b}') for s, a, b in ps[:26]]; print('median pair', round(float(np.median([p[0] for p in ps])), 3))
    slow = []; 
    for n, x in X.items(): e = np.convolve(x**2, np.ones(480)/480, 'same'); k = int(np.argmax(e > .06*e.max()))/SR; slow += [(n, round(k, 2))] if k > .05 else []
    print('warnings that need more than 50 ms to be heard:', slow); bad = []
    for n, v in files.items():
        x = load(n); p = peakdb(x)
        if p > -1.5: bad.append((n, 'peak', round(p, 2)))
        if v.get('loop'):
            q = np.r_[x, x]; k = len(x); d = np.abs(np.diff(q)); j = d[k-3:k+3].max(); w = np.percentile(d, 99.5); e = lambda a: math.sqrt(float((a**2).mean())+1e-12); r = 20*math.log10(e(x[:960])/e(x[-960:]))
            if j > 2.0*w: bad.append((n, 'step at the seam', round(float(j/w), 1)))
        elif int(np.argmax(np.abs(x) > .01*np.abs(x).max()))/SR > .005: bad.append((n, 'late', 0))
    print('faults:', bad); print(round(sum(p.stat().st_size for p in OUTP.glob('*'))/1e6, 2), 'MB')
    sh = next((a.split('=')[1] for a in sys.argv if a.startswith('--sheet=')), None)
    if sh:
        import ear
        for k in range(0, len(tells), 48): ear.sheet([(n.replace('_tell_', ' > '), X[n]) for n in tells[k:k+48]], f'{sh}{k//48+1}.png', cols=8, width=230, tmax=.95)
def rest(out):
    """every sound that is not a warning, first take, read back from the shipped files"""
    import ear; J = json.loads((OUTP/'sounds.json').read_text()); a = [(n, load(n+('_1' if v['takes'] > 1 else ''))) for n, v in J.items() if '_tell' not in n]
    for k in range(0, len(a), 70): ear.sheet(a[k:k+70], f'{out}{k//70+1}.png', cols=10, width=185)
if __name__ == '__main__': main(); [rest(a.split('=')[1]) for a in sys.argv if a.startswith('--rest=')]
