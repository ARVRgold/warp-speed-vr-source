"""Is the stolen riff really in there? Pitch-class content of every 8th note where the score says riff, against the riff in all twelve keys and at all 16 shifts. ./music_run.sh music_riff.py"""
from music_lib import *
from concurrent.futures import ProcessPoolExecutor
SPOTS = [('lost-and-found', 'crawl', 0, 0), ('lost-and-found', 'fight1', 0, 0), ('lost-and-found', 'arena', 0, 0), ('lost-and-found', 'boss3', 14, 5), ('lost-and-found', 'win', 2, 0), ('death-by-catering', 'crawl', 0, 5), ('death-by-catering', 'fight1', 0, 5), ('death-by-catering', 'arena', 0, 5), ('death-by-catering', 'boss3', 2, 0), ('dead-air', 'crawl', 0, -2), ('dead-air', 'fight1', 0, -2), ('dead-air', 'arena', 0, -2), ('dead-air', 'boss3', 0, 0), ('take-it-back', 'song', 4, 0)]
def templ(tr):
    T = np.zeros((16, 12))
    for b, l, m, a in notes(R1+' | '+R2, 0):
        for k in range(int(round(b*2)), int(round((b+l/.94)*2))): T[k, (m+tr) % 12] = 1; T[k, (m+tr+7) % 12] = .5
    return T
def job(a):
    slug, name, bar, tr = a; z = np.load(MIX/f'{slug}__{name}.npz'); bpm = {'lost-and-found': 150, 'death-by-catering': 172, 'dead-air': 128, 'take-it-back': 160}[slug]; x = sum(z[k].astype(F)/32767 for k in z.files).mean(1); e = 30/bpm*SR; C_ = np.zeros((16, 12)); fs = np.fft.rfftfreq(32768, 1/SR); ok = (fs > 75) & (fs < 900); pc = np.round(69+12*np.log2(fs[ok]/440)).astype(int) % 12
    for k in range(16): i = int(bar*8*e+k*e); s = x[i:i+int(e)]; P = np.abs(np.fft.rfft(s*np.hanning(len(s)), 32768))[ok]; w = P/np.sqrt(fs[ok]); C_[k] = np.bincount(pc, w, 12)
    C_ -= C_.mean(0)*.6; C_ /= np.linalg.norm(C_)+1e-9; sc = {}
    for q in range(12):
        for sh in range(16): T = np.roll(templ(q), sh, 0); T = T-T.mean(0)*.6; sc[(q, sh)] = float((C_*T).sum()/np.linalg.norm(T))
    v = sc[(tr % 12, 0)]; r = 1+sum(s > v for s in sc.values()); return f'{slug}/{name} bar {bar}: match {v:.2f}, rank {r} of 192 (median {np.median(list(sc.values())):.2f})'
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: print(*ex.map(job, SPOTS), sep='\n')
