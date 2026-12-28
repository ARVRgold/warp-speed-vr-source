"""Can one hear the wub?  Loudness of 150 to 1200 Hz while its filter is open against while it is closed (the score knows when), drum hits left out;
beside Tower Block, the bass line Al liked.   ../v041/run.sh ../v050/wubcheck.py [cue ...]"""
import sys; a_ = sys.argv[1:]; sys.argv = ['x', 'none']
from check5 import *
def heard(x, w, hits, beat, t0, d):
    m = x.mean(1); b = eq(m, ('hp', 150), ('hp', 150), ('lp', 1200), ('lp', 1200)); n = 480; k = len(b)//n; L = 10*np.log10((b[:k*n].reshape(-1, n)**2).mean(1)+1e-12); W = w[:k*n].reshape(-1, n).mean(1); ok = np.zeros(k, bool); ok[int(t0*100):int((t0+d)*100)] = True
    for t in hits: ok[max(0, int(t*100)-1):int(t*100)+9] = False
    L, W = L[ok], W[ok]; return L[W > .8].mean()-L[W < .2].mean(), np.corrcoef(L, W)[0, 1]
def hits(s): return [h[0] for p in s.parts if p.inst == 'kit' for h in p.kit.hits if h[1] in ('kick', 'snare', 'rimshot', 'floor', 'low', 'rack', 'mid') and h[2] > .3]
if __name__ == '__main__':
    import songs_c; s = songs_c.tower_block(); T = [((k*.5), .5, 0, 0, None, 1) for k in range(512)]; x = rd(next((SA/'Soundscape/Playlist').glob('*ower*lock*.ogg'))); out = [('tower block, the riff', heard(x, opening(len(x), .6, T), hits(s), .6, 9.6, 19.2))]
    for k, name, b0, b1 in (('arena', 'chains', 0, 8), ('arena', 'he sings', 8, 16), ('arena', 'pull', 16, 20), ('fight1', 'second half', 8, 16), ('fight2', 'the hole', 12, 16), ('boss2', 'stomp', 0, 8), ('boss2', 'current', 8, 12), ('belly', 'club', 0, 8), ('belly', 'riff', 8, 16), ('belly', 'break', 16, 20)):
        if a_ and k not in a_: continue
        s = CUES[k](); w = opening(s.N, s.beat, s.wubs); w = w*(1-.7*np.clip(1-(np.arange(s.N)/SR/s.beat % 1)/.4, 0, 1)**1.4) if k == 'belly' else w; X = [rd(f) for f in fs(k)]
        for q, x in (('cold', X[0]), ('hot', sum(X))): out.append((f'{k}, {name}, {q}', heard(x, w, hits(s), s.beat, s.at(b0), s.at(b1)-s.at(b0))))
    for n, (g, c) in out: print(f'{n:28s} open is {g:+5.1f} dB over closed, follows the score {c:.2f}')
