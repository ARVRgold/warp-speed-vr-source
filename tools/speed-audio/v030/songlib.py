"""Arranger for the 0.3.0 race songs: riff notation, drum grids, parts, three stems, loop-safe mixdown.

Riff tokens (one per step, 8th notes unless told otherwise):  E2 power chord   E2d root+fifth   E2m palm mute   E2n one note
E2N one muted note   E2o octaves   E2M / E2w major / minor chord   E2x dead strings   - hold   . rest
extras after the letter: ! hard   , soft   ^ bend up a tone   ~ vibrato   / slide in   v dive
"""
import json, multiprocessing, re, subprocess, time
from concurrent.futures import ProcessPoolExecutor
from band30 import *
from band30 import _read
PRE = 6.0
SHAPE = {'': (0, 7, 12), 'd': (0, 7), 'm': (0, 7), 'n': (0,), 'N': (0,), 'o': (0, 12), 'M': (0, 7, 12, 16, 19), 'w': (0, 7, 12, 15, 19), 'x': (0, 7), 'u': (0, 6), 't': (0, 6, 12), 'k': (0, 1)}
TOK = re.compile(r'^([A-G][#b]?)(\d)([dmnNoMwxutk]?)([!,^~/v]*)$')


SONGS = {}
def song(f): SONGS[f.__name__] = f; return f


class Part:
    """One instrument on one track of the desk."""
    def __init__(self, song, name, stem, inst, level, pan=0.0, amp='crunch', gain=1.0, seed=0, cab=None, fx=None, det=0.0, feel=.004, hp=None):
        self.__dict__.update(song=song, name=name, stem=stem, inst=inst, level=level, pan=pan, amp=amp, gain=gain, seed=seed, cab=cab, fx=fx, hp=hp); self.n = song.N+int(PRE*SR); self.beat = song.beat; self.lead = []
        self.pl = Strings(inst, self.n, f'{song.id}/{name}/{seed}', det, feel) if inst in REF else None; self.fn = None

    def riff(self, bar, text, step=.5, vel=1.0, tr=0, rep=1, gate=.97, down=True):
        toks = [t for t in text.split() if t != '|']
        for q in text.split('|'):
            assert '|' not in text or not q.split() or len(q.split())*step == 4, (self.name, bar, len(q.split()), q)
        for k in range(rep):
            t0 = (bar*4+k*len(toks)*step)*self.beat; i = 0
            while i < len(toks):
                j = i+1
                while j < len(toks) and toks[j] == '-': j += 1
                if toks[i] not in '.-':
                    m = TOK.match(toks[i]); assert m, (self.name, toks[i]); root = midi(m[1]+m[2])+tr; sh, ex = m[3], m[4]; v = vel*(1.12 if '!' in ex else .68 if ',' in ex else 1)*(1 if (i*step) % 1 == 0 else .92)
                    d = (j-i)*step*self.beat*(gate if sh not in ('m', 'N') else .92); kw = {}
                    if '^' in ex: kw['bend'] = [(0, 0), (.05, 0), (.17, 2)]
                    if 'v' in ex: kw['bend'] = [(0, 0), (d*.35, 0), (d, -7)]
                    if '/' in ex: kw['slide'] = -3
                    if '~' in ex: kw['vib'] = .28
                    art = 'mute' if sh in ('m', 'N') else 'x' if sh == 'x' else 'open'; ms = [root+q for q in SHAPE[sh]]; t = t0+i*step*self.beat
                    if len(ms) == 1: self.pl.note(t, ms[0], d, min(v, 1.1), art, string=None if self.inst != 'growl' else 0, **kw)
                    else: self.pl.chord(t, ms, d, min(v, 1.1), art, up=(not down and int(i) % 2 == 1), **kw)
                    self.lead.append((bar*4+k*len(toks)*step+i*step, (j-i)*step, root, sh))
                i = j
        return self


class Song:
    def __init__(self, id, title, bpm, bars, key=0):
        self.id, self.title, self.bpm, self.bars, self.key = id, title, bpm, bars, key; self.beat = 60/bpm; self.N = int(round(bars*4*self.beat*SR)); self.L = self.N/SR; self.parts = []; self.chords = {}; self.post = None; self.sections = []; self.mixset = {}

    def part(self, *a, **k): p = Part(self, *a, **k); self.parts.append(p); return p
    def pair(self, name, stem, level, amp='crunch', w=.85, gain=1.0, insts=('green', 'black'), **k):
        """The same riff played twice by two people, hard left and hard right."""
        return Both([self.part(name+'L', stem, insts[0], level, -w, amp, gain, seed=1, det=-2, **k), self.part(name+'R', stem, insts[1], level, w, amp, gain, seed=2, det=3, **k)])

    def kit(self, name='drums', stem='base', level=-16.5, seed=0, feel=.0028, **mix):
        p = Part(self, name, stem, 'kit', level); p.kit = Kit(p.n, f'{self.id}/{name}/{seed}', feel); p.mix = mix; self.parts.append(p); return p

    def make(self, name, stem, level, fn, pan=0.0):
        """fn(song, n, t) -> array of n = PRE+loop samples; t is loop time (negative in the pre-roll)."""
        p = Part(self, name, stem, 'fn', level, pan); p.fn = fn; self.parts.append(p); return p

    def at(self, bar, beat=0): return (bar*4+beat)*self.beat


class Both:
    def __init__(self, ps): self.ps = ps
    def riff(self, *a, **k): [p.riff(*a, **k) for p in self.ps]; return self


VEL = {'x': .85, 'X': 1.05, 'o': .6, 'g': .28, 'h': .72}
def beat(p, bar, grid, bars=1, only=None):
    """grid: {'kick': 'x...x...', ...}; any length divides the bar evenly. Repeats for 'bars' bars."""
    for b in range(bars):
        for name, line in grid.items():
            line = line.replace('|', '').replace(' ', ''); n = len(line)
            for i, c in enumerate(line):
                if c != '.': p.kit.hit(p.song.at(bar+b, 4*i/n), name, VEL[c])


def fill(p, bar, text, start=2.0, step=.25):
    """'S s T t F f L K C .' from beat 'start' of the bar, 16ths."""
    M_ = {'S': ('rimshot', 1), 's': ('snare', .62), 'T': ('rack', 1), 't': ('rack', .75), 'M': ('mid', 1), 'F': ('floor', 1), 'f': ('floor', .75), 'L': ('low', 1), 'l': ('low', .75), 'K': ('kick', 1), 'C': ('crash', 1), 'H': ('china', .9), 'g': ('snare', .3)}
    for i, c in enumerate(text.replace(' ', '')):
        if c != '.': p.kit.hit(p.song.at(bar, start+i*step), *M_[c])


# ------------------------------------------------------------------ other voices
def place(n, evs, song):
    """Sum [(t, array(n,2) or (n,))] into a pre-roll + loop buffer, copying what rings over the seam."""
    out = np.zeros((n, 2), F); pre = int(PRE*SR)
    for t, y in evs:
        y = two(y)
        for off in (0, -song.N, song.N):
            i = int(round(t*SR))+pre+off; j = max(0, -i); i = max(0, i); a = min(len(y)-j, n-i)
            if a > 0: out[i:i+a] += y[j:j+a]
    return out


def tile(song, n, x):
    """A loop-length texture under the pre-roll and the loop."""
    pre = int(PRE*SR); return np.concatenate([x[-pre:], x])[:n]


def theremin(song, n, line, seed=0, vib=.32):
    """line: [(bar, beat, len beats, midi)]; one hand, one gliding voice."""
    t = np.arange(song.N)/SR; pts = sorted((song.at(b, q), song.at(b, q+l), m) for b, q, l, m in line); f = np.zeros(song.N); a = np.zeros(song.N); cur = pts[0][2]
    for s, e, m in pts: i, j = int(s*SR), int(e*SR); f[i:] = m; a[i:j] = 1
    f[:int(pts[0][0]*SR)] = pts[-1][2]; ff = np.r_[f, f]; ff = sig.lfilter([1-math.exp(-1/(.045*SR))], [1, -math.exp(-1/(.045*SR))], ff-ff[0])[song.N:]+f[0]
    aa = np.r_[a, a]; aa = sig.lfilter([k1(60)], [1, -(1-k1(60))], aa)[song.N:]; r = rng(f'th{seed}'); cyc = max(1, round(5.7*song.L)); v = vib*np.sin(TAU*cyc/song.L*t)*(.6+.4*np.sin(TAU*3/song.L*t+1))
    ph = TAU*np.cumsum(hz(ff+v))/SR; ph += (TAU*round(ph[-1]/TAU)-ph[-1])*t/song.L; y = np.sin(ph+.45*np.sin(ph))+.22*np.sin(2*ph+.6)+.08*np.sin(3*ph); return tile(song, n, (y*aa*(.8+.2*np.sin(TAU*5/song.L*t))).astype(F))


def combo(ms, d, seed=0):
    """A cheap transistor organ through a guitar amp."""
    t = tv(d); y = 0; v = 1+.004*np.sin(TAU*6.4*t)
    for m in ms:
        f = hz(m); ph = TAU*np.cumsum(f*v)/SR
        for h, a in ((1, 1), (2, .7), (3, .35), (4, .5), (6, .25), (8, .2)): y = y+a*np.sin(h*ph)/(1+(f*h/5000)**4)
    e = np.minimum(1, t/.004)*np.minimum(1, (d-t)/.012); y = y*e/len(ms)*.28; return amp(np.r_[y, np.zeros(2400)].astype(F), 'crunch', .9, 20+seed)


VO = 'vcsl_organ/Aerophones/Edge-blown Aerophones/Pipe Organ/'
def _pitched(folder, prefix, m, names, d, speed_max=9):
    """Nearest sample, resampled, looped by crossfade if the note is longer than the file."""
    k = min(names, key=lambda q: abs(names[q]-m)); x = two(smp(k)); r = 2**((m-names[k])/12); on = int(np.argmax(np.abs(x).max(1) > .02*np.abs(x).max())); x = x[on:]; L = int(min(d*SR, (len(x)-8)/r)); o = np.zeros((L, 2), F)
    for c in (0, 1): q = np.zeros(L, F); _read(np.ascontiguousarray(x[:, c]), np.arange(L)*r, q); o[:, c] = q
    return o


@functools.lru_cache(maxsize=None)
def _organ(pedal):
    pat = re.compile(r'_([A-G]#?)(\d)\.wav'); fs = listing(VO+('Loud Pedal' if pedal else 'Loud')); return {f: midi(pat.search(f)[1]+pat.search(f)[2]) for f in fs}


def pipes(ms, d, pedal=None):
    n = int((d+.35)*SR); y = np.zeros((n, 2), F)
    for m in ms: q = _pitched('', '', m, _organ(False), d+.3); y[:len(q)] += q*3.2
    if pedal is not None: q = _pitched('', '', pedal, _organ(True), d+.3); y[:len(q)] += q*1.5
    e = np.minimum(1, np.arange(n)/(.02*SR))*np.clip((n-np.arange(n))/(.3*SR), 0, 1); return y*e[:, None].astype(F)


@functools.lru_cache(maxsize=None)
def _aah(): return {f: {'c': 0, 'db': 1, 'd': 2, 'eb': 3, 'e': 4, 'f': 5, 'gb': 6, 'g': 7, 'ab': 8, 'a': 9, 'bb': 10, 'b': 11}[re.search(r'_a_([a-z]+)(\d)\.', f)[1]]+12*int(re.search(r'(\d)\.wav', f)[1]) for f in listing('choir/Samples/vowel_sustain/a')}


def choir(ms, d, seed=0, size=5, bright=0):
    """One recorded singer, many times: detuned, late, some an octave of formant smaller."""
    r = rng(f'choir{seed}{ms}'); n = int((d+.6)*SR); y = np.zeros((n, 2), F); tab = _aah()
    for m in ms:
        for k in range(size):
            src = m+r.choice([-4, -2, 0, 2, 3]); base = min(tab, key=lambda q: abs(tab[q]-src)); q = _pitched('', '', m+r.normal(0, .10), {base: tab[base]}, d+.4)*r.uniform(.6, 1); p = r.uniform(-.9, .9); L = len(q); i = int(r.uniform(0, .07)*SR)
            q = q.mean(1); L = min(L, n-i); y[i:i+L] += (q[:L]*np.minimum(1, np.minimum(np.arange(L)/(.16*SR), (L-np.arange(L))/(.35*SR))))[:, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)
    return eq(y, ('hp', 120), ('hs', 3000, bright))


def shout(word, seed, n=8, d=.55, spread=.018, semi=(-5, 3)):
    """The gang vocal: the same throat many times, wide, overdriven, in a room."""
    r = rng(f'shout{word}{seed}'); L = int((d+.25)*SR); y = np.zeros((L, 2), F)
    for k in range(n):
        x = smp(f'orks/samples/misc/{word}_rr{1+k%3}.wav'); x = x if x.ndim == 1 else x.mean(1); x = x[int(np.argmax(abs(x) > .08*abs(x).max())):]; f = 2**(r.uniform(*semi)/12); q = np.zeros(int(min(d*SR, len(x)/f-8)), F); _read(np.ascontiguousarray(x).astype(F), np.arange(len(q))*f, q)
        q = norm(q)*np.minimum(1, (len(q)-np.arange(len(q)))/(.06*SR)).astype(F); i = int(abs(r.normal(0, spread))*SR) if k else 0; p = r.uniform(-.8, .8); a = min(len(q), L-i); y[i:i+a] += q[:a, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)*r.uniform(.5, 1)
    return np.tanh(eq(norm(y), ('hp', 180), ('pk', 1500, 5, .8), ('lp', 7500))*2.4).astype(F)*.6


def clap_(seed, n=4):
    r = rng(f'clap{seed}'); y = np.zeros((int(.3*SR), 2), F)
    for k in range(n):
        x = smp(f'vcsl_metal/Idiophones/Struck Idiophones/Claps/Clap_rr{1+int(r.integers(6))}.wav'); x = two(x); on = int(np.argmax(np.abs(x).max(1) > .1*np.abs(x).max())); x = x[on:on+int(.25*SR)]; i = int(abs(r.normal(0, .007))*SR); a = min(len(x), len(y)-i); y[i:i+a] += x[:a]/np.abs(x).max()*r.uniform(.5, 1)
    return eq(y, ('hp', 500), ('pk', 1500, 4, .8))


def whole(rate, song): return max(1, round(rate*song.L))/song.L      # an effect speed that meets itself at the seam


def ring_noise(song, seed, lo, hi, tilt=0):
    """Loop-length noise shaped in the frequency domain, so its end runs into its start."""
    X = np.fft.rfft(rng(f'rn{seed}').normal(size=song.N)); f = np.fft.rfftfreq(song.N, 1/SR); X *= 1/np.sqrt(1+(lo/np.maximum(f, 1))**6)/np.sqrt(1+(f/hi)**6)*(np.maximum(f, 20)/1000)**(tilt/6.02); y = np.fft.irfft(X, song.N); return (y/y.std()).astype(F)


def thunder(seed, d=4.2, near=1.0):
    """The crack, the tearing after it, and the low end rolling away between buildings."""
    r = rng(f'thunder{seed}'); n = int(d*SR); t = np.arange(n)/SR; y = np.zeros((n, 2))
    for c in (0, 1):
        w = r.normal(size=n); tear = np.zeros(n)
        for k in range(int(26*near)): a = float(r.exponential(.16)); i = int(a*SR); L = min(n-i, int(r.uniform(.01, .07)*SR)); tear[i:i+L] += r.uniform(.3, 1)*math.exp(-a*3)*np.exp(-np.arange(L)/(L*.3))
        hi = sig.sosfilt(sig.butter(2, [350, 7000], 'bandpass', fs=SR, output='sos'), w)*(np.exp(-t*46)*1.4+tear*.9)*near
        g = sum(q*np.exp(-np.maximum(0, t-a)*s)*(t > a)*np.minimum(1, np.maximum(0, t-a)/.03) for a, q, s in [(0, 1.2, 2.2)]+[(float(r.uniform(.25, d*.6)), float(r.uniform(.4, .9)), float(r.uniform(1.5, 3.5))) for _ in range(4)])
        lo = sig.sosfilt(sig.butter(2, [28, 150], 'bandpass', fs=SR, output='sos'), r.normal(size=n)); lo = lo/lo.std()*g*.5; md = sig.sosfilt(sig.butter(1, [120, 700], 'bandpass', fs=SR, output='sos'), r.normal(size=n)); md = md/md.std()*g*np.exp(-t*1.6)*.28; y[:, c] = hi*.7+lo+md
    mono = y.mean(1); y = .55*mono[:, None]+.45*y; y *= np.minimum(1, (d-t)/(d*.4))[:, None]; return np.tanh(y*1.5).astype(F)


def backwards(song, n, amp_kind, inst, write, gain=1.0, seed=0, fx=None):
    """A guitar played to a tape running the wrong way: write(player) puts notes in forward song time, the tape is flipped twice."""
    m = song.N+int(PRE*SR); pl = Strings(inst, m, f'{song.id}/backwards/{seed}', 0, .003)
    class Flip:
        def note(self, t, q, d, v=1.0, **k): pl.note((song.L-t-d) % song.L, q, d, v, **k)
        def chord(self, t, ms, d, v=1.0, **k): pl.chord((song.L-t-d) % song.L, ms, d, v, **k)
    write(Flip()); y = two(amp(pl.render(PRE, song.L), amp_kind, gain, seed)); y = fx(y) if fx else y; return tile(song, n, y[int(PRE*SR):][::-1].copy())


# ------------------------------------------------------------------ mixdown
_SONG = None
def _render(i):
    song = _SONG; p = song.parts[i]; pre = int(PRE*SR); t0 = time.time()
    if p.inst == 'kit': p.kit.render(PRE, song.L); y = p.kit.mix(**p.mix)
    elif p.fn: y = two(p.fn(song, p.n, np.arange(p.n)/SR-PRE)); y = y if p.pan == 0 else pan(y.mean(1), p.pan)
    else:
        y = amp(p.pl.render(PRE, song.L), p.amp, p.gain, p.seed+hash_(p.name), p.cab)
        if p.hp: y = eq(y, ('hp', p.hp))
        y = pan(y, p.pan)
    if p.fx: y = p.fx(song, y.astype(F), np.arange(p.n)/SR-PRE)
    if song.post: y = song.post(song, p, y)
    l = lufs(y[pre:])[0]; y = (y*db(p.level-l)).astype(F); a, z = y[pre-4800:pre], y[-4800:]; return i, y, 100*float(np.abs(a-z).max()/(np.abs(z).max()+1e-6)), time.time()-t0


def hash_(s): return int(hashlib.sha1(s.encode()).hexdigest()[:4], 16) % 50
STEM_LUFS = {'base': -14.7, 'drive': -20.0, 'lead': -20.0}


def master(x, level, pre, soft=False):
    """Bus glue, a little clipping, then level. Works on pre-roll + loop, so every state is settled at bar 1; a short post-roll lets the limiter see the next downbeat coming."""
    n = len(x); x = np.concatenate([x, x[pre:pre+9600]])
    x = eq(x, ('hp', 32), ('ls', 170, 1.6), ('pk', 330, -1.2, .8), ('pk', 1350, -3.6, .7), ('pk', 2900, -3.4, .9), ('hs', 7500, 3)); x = eq(x, ('pk', 2700, -2.8, .8), ('pk', 850, -1.2, .8)) if soft else x; l = lufs(x[pre:])[0]; x = x*db(-16-l); x = comp(x, -17, 2.2, 25, 160, 6, 1.5); x = np.tanh(x*1.25)/1.25
    ceil = db(-1.6)
    for _ in range(4): l = lufs(x[pre:])[0]; x = limit((x*db(level-l)).astype(F), ceil, 144, 120)
    x = x[:n]; a, z = x[pre-4800:pre], x[-4800:]; SEAM.append(float(np.abs(a-z).max()/(np.abs(z).max()+1e-6)))       # what plays before bar 1 against how the loop ends: 0 = perfect loop
    return x[pre:]


SEAM = []
def render(song, jobs=8, only=None):
    pre = int(PRE*SR); stems = {k: np.zeros((song.N+pre, 2), F) for k in STEM_LUFS}; info = {}
    global _SONG; _SONG = song                                # workers are forked, so they inherit the score
    with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context('fork')) as ex:
        for i, y, l, sec in ex.map(_render, range(len(song.parts))):
            p = song.parts[i]; stems[p.stem] += y; info[p.name] = (p.stem, round(p.level, 1), round(l, 2), round(sec, 1))
    lv = {**STEM_LUFS, **song.mixset}; return {k: master(v, lv[k], pre, k != 'base') for k, v in stems.items()}, info


QUALITY = dict(base=3.0, drive=2.0, lead=2.0)      # Vorbis quality of the shipped files; the 45 MB budget sets it. Raise it here and run reencode.py


def write_song(song, stems, q=QUALITY):
    d = SA/'Soundscape/Encore'/song.id; d.mkdir(exist_ok=True); meta(d, True)
    for k, x in stems.items():
        assert len(x) == song.N; f = d/(k+'.ogg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q[k]), '-flags:a', '+bitexact', '-fflags', '+bitexact', str(f)], input=x.astype('<f4').tobytes(), check=True); meta(f)
    (d/'song.json').write_text(json.dumps(dict(id=song.id, title=song.title, bpm=song.bpm, beatsPerBar=4, bars=song.bars, samples=song.N))+'\n'); meta(d/'song.json')


def clashes(song):
    """Long or on-beat lead notes that fight the chord under them (semitone, tritone or major seventh from the root)."""
    out = []
    for p in song.parts:
        if not getattr(p, 'melodic', False): continue
        for b, L, m, sh in p.lead:
            c = song.chords.get(int(b//4)); c = c[int(b % 4 >= 2)] if isinstance(c, tuple) else c
            if c is None or (L < 1 and b % 1): continue
            iv = (m-midi(c+'2')) % 12
            if iv in (1, 6, 11) and L >= .75: out.append(f'{p.name} bar {int(b//4)} beat {b%4+1:g}: {[k for k,v in NOTE.items() if v==m%12][0]} over {c}')
    return out
