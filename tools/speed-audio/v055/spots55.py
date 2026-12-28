"""Second pass: the spots a listener named, before against after.   ../v041/run.sh ../v055/spots55.py r04 r08 band2 sunken_cost knight_shift
before = what is installed or delivered (or its newest backup, with --backup), after = the cache"""
from kit55 import *
D = SA/'Pit/Music/home-sweet-home'
SPOTS = dict(r04=[('toy 0:00-0:22', 0, 22.8, 2000, 5000), ('whale half', 22.9, 42.8, 2000, 5000), ('stab 0:27', 27.0, 28.6, 2000, 5000), ('stab 0:33', 33.5, 34.3, 2000, 5000), ('stab 0:43', 42.8, 44.4, 2000, 5000), ('low voice 0:00-0:22', 0, 22.8, 300, 1500)], r08=[('finale 0:34-0:39', 34, 39.5, 30, 20000), ('the rest', 0, 33, 30, 20000)], band2=[('intro 1-4 kHz', 0, 11, 1000, 4000), ('rest 1-4 kHz', 12.5, 36, 1000, 4000)],
    sunken_cost=[('0:40-0:47', 40, 47, 3000, 6000), ('1:16-1:29', 76.2, 89, 3000, 6000), ('elsewhere', 48.8, 75, 3000, 6000), ('last bars 0:91-1:43', 91, 103, 3000, 6000)], knight_shift=[('0:32-0:37 mud', 32.1, 38.2, 150, 300), ('verse 0:19-0:31', 19, 31, 150, 300), ('chorus 0:39-0:50', 38.6, 51, 4000, 12000), ('chorus 1:17-1:42', 77, 102, 4000, 12000), ('verse sizzle', 19, 31, 4000, 12000)])
def band_(x, t, z, lo, hi): y = x[int(t*SR):int(z*SR)].mean(1); n = 8192; m = len(y)//n; P = (np.abs(np.fft.rfft(y[:m*n].reshape(m, n)*np.hanning(n)))**2).mean(0); f = np.fft.rfftfreq(n, 1/SR); return 10*np.log10(P[(f >= lo) & (f < hi)].sum()+1e-9)
def old(k, fs, d):
    return [sf.read((sorted((LANE55/'backup'/d.name).glob(f+'.2*.ogg'))[-1] if '--backup' in sys.argv else d/(f+'.ogg')), dtype='float32')[0] for f in fs]
for k in [a for a in sys.argv[1:] if a[0] != '-']:
    race = k in ('sunken_cost', 'knight_shift'); z = np.load(LANE55/'cache'/((k if race else 'ten_'+k)+'.npz')); B = [z[q].astype(F)/32767 for q in z.files]; A = old(k, ['base', 'drive', 'lead'] if race else [k]+([k+'_hot'] if len(B) > 1 else []), LANE55/k if race else D)
    for n, a, b in (('all layers', sum(A), sum(B)), ('first layer', A[0], B[0])) if len(B) > 1 else (('all', A[0], B[0]),):
        print(f'{k} {n}: LUFS {lufs(a)[0]:.2f} -> {lufs(b)[0]:.2f}, peak {peakdb(a):.1f} -> {peakdb(b):.1f}, last 1.7 s against first 3.4 s {lufs(a[-int(1.7*SR):])[0]-lufs(a[:int(3.4*SR)])[0]:+.1f} -> {lufs(b[-int(1.7*SR):])[0]-lufs(b[:int(3.4*SR)])[0]:+.1f} dB')
        for w, t, e, lo, hi in SPOTS[k]: print(f'     {w:22s} {lo:5d} to {hi:5d} Hz {band_(b, t, e, lo, hi)-band_(a, t, e, lo, hi):+5.1f} dB   loudness there {lufs(a[int(t*SR):int(e*SR)])[0]:.1f} -> {lufs(b[int(t*SR):int(e*SR)])[0]:.1f}')
