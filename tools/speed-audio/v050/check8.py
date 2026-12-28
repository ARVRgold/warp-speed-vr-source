"""The gate of floor 8 on what is INSTALLED: the tests of floor 5 (check5.py) pointed at this folder, plus three of its own.
../v041/run.sh ../v050/check8.py files|low|variety|chord|thin|marks|sheet <out.png> cue[:hot][@start,len] ..."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check5 as C5
from floor8 import *
from concurrent.futures import ThreadPoolExecutor
C5.D5, C5.LANE5, C5.CUES = D8, LANE8, CUES; C5.J = json.loads((D8/'music.json').read_text()); C5.JC = JC = C5.J['cues']; rd = C5.rd
_look = C5.look
def look(s):
    """riff shapes of the instrument that carries the riff here (floor 5 only knew guitars), the drums of kit and war drums together"""
    if not s.id.startswith('medieval_'): return _look(s)
    ps = [p for p in s.parts if p.name in ('luteL', 'quill', 'gtrL', 'lute') and p.lead]; k = [p for p in s.parts if p.inst == 'kit']; old = s.parts; s.parts = [type('P', (), dict(name='gtrL', lead=p.lead, inst='x'))() for p in ps[:1]]+k[:1]; r = _look(s); s.parts = old; return (dict(META).get(s.id[9:], {}).get('bpm', s.bpm), *r[1:])
C5.look = look


def mom(x):
    """momentary loudness, 0.4 s windows every 0.1 s"""
    p = (sig.sosfilt(R41.KW, two(x), axis=0)**2).sum(1); h = 4800; k = len(p)//h; q = p[:k*h].reshape(k, h).mean(1); return -.691+10*np.log10((q[:-3]+q[1:-2]+q[2:-1]+q[3:])/4+1e-12)
def chord():
    """Is it the biggest sound of the game?  Peak loudness as the game plays it (gain times .55 for cues), against every music file of THE PIT."""
    out = []
    for d in sorted((SA/'Pit/Music').iterdir()):
        if not (d/'music.json').exists(): continue
        for k, c in json.loads((d/'music.json').read_text())['cues'].items():
            if '/' in c['file'] or not c.get('loop', True): continue
            fs = [d/(c[q]+'.ogg') for q in ('file', 'hot') if q in c]
            if all(f.exists() for f in fs): out.append((d.name, k, fs, c.get('gain', 1.0)))
    def one(a): d, k, fs, g = a; x = sum(rd(f) for f in fs)*.55*g; low = eq(x.mean(1), ('hp', 25), ('lp', 160), ('lp', 160)); n = 9600; q = low[:len(low)//n*n].reshape(-1, n); return float(mom(x).max()), 20*math.log10(float(np.sqrt((q**2).mean(1)).max())+1e-9), 20*math.log10(float(np.abs(x).max())+1e-9), d, k
    with ThreadPoolExecutor(4) as ex: R = sorted(ex.map(one, out), reverse=True)
    print('peak loudness (LUFS), strongest fifth of a second below 160 Hz (dB), sample peak (dBFS), as the game plays it'); [print(f'{i+1:3d}. {a:6.1f} {b:6.1f} {p:6.1f}  {d}/{k}') for i, (a, b, p, d, k) in enumerate(R[:8])]; L = sorted(R, key=lambda q: -q[1]); print('deepest:', ', '.join(f'{d}/{k} {b:.1f}' for a, b, p, d, k in L[:5])); x = rd(D8/'onechord.ogg'); m = mom(x); print('onechord: loudest moment at', round(float(np.argmax(m))*.1, 1), 's; first second', round(float(m[:8].max()), 1), 'the rest', round(float(m[70:].max()), 1), '| attack: 90 % of its peak after', round(float(np.argmax(np.abs(x[:48000]).max(1) > .9*np.abs(x[:48000]).max()))/48, 1), 'ms')
_files = C5.files
def files(k):
    """snore and breath are meant to be nearly silent, like quiet"""
    r = _files(k); l = float(re.search(r'([-.\d]+) LUFS', r)[1]); return re.sub(r'(, )?loudness', '', r)+(' ok' if r.endswith('  loudness') else '') if k in ('snore', 'breath') and -26 < l < -20 else r
def wubs_():
    """Can one hear the wub? As wubcheck.py: 150 to 1200 Hz with the filter open against closed, drum hits left out. Tower Block, the one Al liked: +3.7 dB."""
    import wubcheck as W
    for k, n, b0, b1 in (('onechord', 'riff', 4, 8), ('onechord', 'everybody', 8, 12), ('onechord', 'end', 12, 15), ('ride', 'chorus', 8, 16)): s = CUES[k](); g, c = W.heard(rd(D8/(k+'.ogg')), opening(s.N, s.beat, s.wubs), W.hits(s), s.beat, s.at(b0), s.at(b1)-s.at(b0)); print(f'{k} {n}: open is {g:+.1f} dB over closed, follows the score {c:.2f}')
def hard(k, name):
    """as onsets(), for things that have no bass"""
    x = sum(rd(f) for f in C5.fs(k)).mean(1); e = follow(np.abs(eq(x, ('hp', 1500))).astype(F), .3, 12); r = []; n = len(x)
    for t in JC[k]['at'][name]: i = int(t*SR); w = e[np.arange(i-2400, i+2880) % n]; d = np.maximum(0, w[240:]-w[:-240]); r.append((int(np.argmax(d))+120-2400)/SR*1000)
    r = np.array(r); return f'{k} {name}: {len(r)} marks, steepest rise {np.median(r):+.0f} ms (from {r.min():+.0f} to {r.max():+.0f})'
def thin_():
    """What the spell takes away: strings alone (every part with a string), share of their energy at 80 to 330 Hz, before and after the chord."""
    for k in ('siege', 'boss2', 'boss3', 'onechord', 'ride'):
        s = CUES[k](); R41._S = s; y = 0
        for i, p in enumerate(s.parts):
            if p.pl and p.pl.notes and p.stem in ('base', 'hot'): y = y+R41._do(i)[1][int(PRE*SR):].mean(1)
        a = eq(y, ('hp', 80), ('hp', 80), ('lp', 330), ('lp', 330)); print(f'{k:9s} strings at 80 to 330 Hz: {10*np.log10((a**2).mean()/(y**2).mean()):6.1f} dB of all their sound')


if __name__ == '__main__':
    m = sys.argv[1]; ex = ThreadPoolExecutor(4)
    if m == 'files': print('\n'.join(ex.map(files, JC))); print(f'{sum(f.stat().st_size for f in D8.iterdir())/1e6:.2f} MB in the folder')
    elif m == 'low': print('\n'.join(ex.map(C5.low_, [k for k in JC if JC[k]['loop']])))
    elif m == 'variety': C5.variety()
    elif m == 'chord': chord()
    elif m == 'thin': thin_()
    elif m == 'wub': wubs_()
    elif m == 'marks':
        for k, n in (('gate', 'clang'), ('siege', 'left'), ('siege', 'right'), ('mine', 'hammer'), ('onechord', 'chord'), ('breath', 'count'), ('bridge', 'plink')): print(C5.onsets(k, n) if n not in ('hammer', 'clang', 'count', 'plink') else hard(k, n))
    elif m == 'sheet': ear.sheet([C5.get(a) for a in sys.argv[3:]], str(LANE8/'evidence'/sys.argv[2]), cols=1, width=1500, fmin=25)
