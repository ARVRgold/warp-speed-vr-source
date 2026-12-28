"""Can the tune be heard?  For every note of a hook: how loud are its partials against every other half step of the same register, in the finished mix.
hum(x, notes) -> share of notes that are among the three strongest pitches, median lead over the median pitch (dB).   ../v041/run.sh ../v055/hum55.py <id>...   (ceasefire = the yardstick)"""
from kit55 import *
def sal(x, t, d, ms):
    i = int((t+.03)*SR); n = int(min(max(.12, d*.85), .55)*SR); y = x[i:i+n]
    if len(y) < 3000: return None
    N = 1 << 17; P = np.abs(np.fft.rfft(y*np.hanning(len(y)), N))**2; f = np.fft.rfftfreq(N, 1/SR); W = np.convolve(P, np.ones(9)/9, 'same'); fl = np.exp(np.interp(np.log(np.maximum(f, 30)), np.log(np.geomspace(40, 12000, 60)), [np.log(np.median(P[(f > a*.84) & (f < a*1.19)])+1e-12) for a in np.geomspace(40, 12000, 60)]))
    out = []
    for m in ms:
        v = 0
        for h, w in ((1, 1), (2, .9), (3, .8), (4, .6), (5, .4)): a, b = hz(m-.35)*h, hz(m+.35)*h; v += w*np.log10(P[(f >= a) & (f <= b)].max()/fl[int(h*hz(m)/SR*N)]+1)
        out.append(v)
    return np.array(out)
def hum(x, notes):
    """notes: [(seconds, seconds long, midi)]"""
    x = x if x.ndim == 1 else x.mean(1); lo, hi = min(m for *_, m in notes)-4, max(m for *_, m in notes)+4; ms = list(range(int(lo), int(hi)+1)); top = lead = 0; L = []; T = []
    for t, d, m in notes:
        s = sal(x, t, d, ms)
        if s is None: continue
        k = ms.index(m); T.append((s > s[k]).sum() < 3); L.append(10*(s[k]-np.median(s))/3.7)
    return float(np.mean(T)), float(np.median(L)), len(T)
def secs_(s, rows, tr=0): return [(b*s.beat, l*s.beat, m+tr) for b, l, m, *_ in rows]
def cached(id, *stems): z = np.load(LANE55/'cache'/(id+'.npz')); return sum(z[k].astype(F)/32767 for k in (stems or z.files))
if __name__ == '__main__':
    import races as R
    def show(name, x, sets):
        for n, notes in sets.items(): a, b, c = hum(x, notes); print(f'{name:28s} {n:14s} {c:3d} notes, in the top three {100*a:4.0f} %, {b:+.1f} dB over the middle')
    def nx(t): return t.replace('n', '')
    for id in sys.argv[1:]:
        if id == 'ceasefire':
            S_ = type('S', (), dict(beat=60/136))(); T = 'F4 - Bb4 - D5 - - C5 | D5 - A4 - F#4 - A4 - | G4 - Bb4 - D5 - - Eb5 | F5 - - Eb5 C5 - A4 - | G5 - - F5 Eb5 - Bb4 - | F5 - - D5 Bb4 - D5 - | E5 - - D5 C5 - E5 - | F5 - - - - - . .'.replace('Bb', 'A#').replace('Eb', 'D#'); f = SA/'Soundscape/Encore/ceasefire'; b = sf.read(f/'base.ogg', dtype='float32')[0]; a = b+sum(sf.read(f/(k+'.ogg'), dtype='float32')[0] for k in ('drive', 'lead')); n = {'chorus': secs_(S_, score(T, 20), -12)}; show('ceasefire base', b, n); show('ceasefire all', a, {'chorus': secs_(S_, score(T, 20))})
            continue
        s = R.RACES[id](); H = dict(sunken_cost={'theme 4': score(nx(R.TA), 4), 'theme 44': score(nx(R.TA2), 44), 'chorus 20': score(nx(R.HC), 20), 'chorus 52': score(nx(R.HC), 52), 'waltz 32': score(threes(*R.WZ), 32)}, conga_line={f'hook {k}': score(re.sub(' +', ' ', nx(R.HB)), k) for k in (4, 24, 44)}, knight_shift={'reel 4': score(R.REEL, 4), 'reel 32': score(bars(*R.REEL.split(' | ')[4:]), 32), 'oath 24': score(R.OATH, 24), 'oath 48': score(R.OATH, 48), 'oath 56': score(R.OATH, 56), 'over 56': score(R.OVER, 56)})[id]
        H = {k: secs_(s, v) for k, v in H.items()}; show(id+' base', cached(id, 'base'), H); show(id+' all', cached(id), H)
