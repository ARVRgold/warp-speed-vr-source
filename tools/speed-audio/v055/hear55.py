"""Is the new tune of level 9 heard in the finished cue?   ../v041/run.sh ../v055/hear55.py [cue ...]"""
from home55 import *
from hum55 import hum, secs_
nx = lambda t: re.sub(' +', ' ', re.sub('[n%^~/!>]', '', t))
PE = tr(P, -5)
W = dict(r03=[('tune', score(nx(P), 12), 0)], r04=[('whale and guitar', score(nx(S), 8), 0)], r05=[('last two bars', score(nx(bars(lk(PE, 0), 'F#4n - G#4n - B4n~ - D#5n -')), 18), 0)], r08=[('giants', score(nx(N), 0), 0), ('again', score('E4 - - - D4 E4 G4 - | A4 - - - B4 - - -', 20), 0)], r09=[('all', score(nx(N8), 18), 0)], boss1=[('riff song', score(nx(S), 8), 0)], boss2=[(f'time {k+1}', score(nx(tr(lk(N, 0, 1), u)), 4*k), 0) for k, u in ((0, 0), (2, 5))], band1=[('tune', score(nx(lk(PE, 0, 1, 2, 3)), 0), 0)], band2=[('tune', score(nx(N8), 16), 0)], band3=[('riff song', score(nx(bars(lk(S, 0, 1), rest(), rest(), lk(S, 0, 1))), 0), 0)])
for k in sys.argv[1:] or W:
    s = NEW[k](); z = np.load(LANE55/'cache'/f'ten_{k}.npz'); base = z[z.files[0]].astype(F)/32767; al = sum(z[q].astype(F)/32767 for q in z.files)
    for n, r, _ in W[k]:
        for w, x in (('first layer', base), ('all layers', al)) if len(z.files) > 1 else (('all', base),): a, b, c = hum(x, secs_(s, r)); print(f'{k:6s} {n:18s} {w:12s} {c:3d} notes, top three {100*a:4.0f} %, {b:+.1f} dB over the middle', flush=True)
