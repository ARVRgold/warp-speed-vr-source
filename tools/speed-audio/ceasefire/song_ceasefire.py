"""CEASEFIRE, the song of the track of the same name. Uses the 0.3.0 arranger (../v030) as it is; writes only to campaign/speed/record4/ceasefire/song.
../v030/run.sh $PWD/song_ceasefire.py [--draft] [--check] [--sheet]
A street punk band and a marching band share one song: B flat, 136 BPM. The brass is synthesized here (a lip-driven harmonic stack, every section through a guitar amp); the drum line is recorded CC0 snares, bass drums and clash cymbals."""
import functools, sys, json, time, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'v030'))
from songlib import *
from band30 import _read
OUT = Path('/home/you/ashfall/campaign/speed/record4/ceasefire/song')

# ------------------------------------------------------------------ the marching band
#           attack s, dull Hz, bright Hz, breath, cents apart, players
HORN = dict(trumpet=(.016, 900, 5200, .030, 8, 3), bone=(.028, 420, 2700, .022, 9, 3), tuba=(.036, 190, 950, .020, 6, 2))


def lip(m, d, vel, kind, r, fall=False, vib=False):
    """One player, one note: lips open, the tone gets brighter as it gets louder, the pitch is found from below."""
    at, dull, bright, breath, det, _ = HORN[kind]; n = int((d+.07)*SR); t = np.arange(n)/SR
    e = np.minimum(1, t/at)**1.3*(.80+.34*np.exp(-t/.075))*np.clip((d+.05-t)/.05, 0, 1)
    c = r.normal(0, det)-90*np.exp(-t/.016)+6*np.sin(TAU*r.uniform(.6, 1.4)*t+r.uniform(0, 6)); c = c+(15 if vib else 5)*np.sin(TAU*5.3*t+r.uniform(0, 6))*np.clip((t-.20)/.25, 0, 1)
    if fall: c = c-620*np.clip((t-d*.45)/(d*.55), 0, 1)**1.6; e = e*(1-.6*np.clip((t-d*.45)/(d*.55), 0, 1))
    f = hz(m)*2**(c/1200); ph = np.exp(1j*TAU*np.cumsum(f)/SR); w = np.exp(-f/(dull+(bright-dull)*(e*vel)**1.4)); step = ph*w; z = step.copy(); y = z.imag.copy()
    for k in range(2, min(34, int(9500/hz(m)))+1): z *= step; y += z.imag*k**-.12
    air = r.normal(size=n); air = sig.lfilter([1, -1], [1, -.6], air)*breath*(1+6*np.exp(-t/.02)); return ((y*(.35+.65*vel)+air)*e).astype(F)


def horns(s, n, kind, lines, seed=0, dirt=.8, mix=.6, drive='crunch', wide=.35):
    """lines: [(bar, text, step, transpose)] in the riff notation, one voice. A section of players, each a little late and a little out, into one amplifier; some of the clean bell on top."""
    r = rng(f'horns {kind} {seed}'); ev = [[] for _ in range(HORN[kind][5])]
    for bar, text, step, tr in lines:
        for q in text.split('|'): assert '|' not in text or not q.split() or len(q.split())*step == 4, (kind, bar, len(q.split()), q)
        toks = [q for q in text.split() if q != '|']; i = 0
        while i < len(toks):
            j = i+1
            while j < len(toks) and toks[j] == '-': j += 1
            if toks[i] not in '.-':
                m = TOK.match(toks[i]); ex = m[4]; d = (j-i)*step*s.beat*(.90 if j-i > 1 else .80); v = 1.0 if '!' in ex else .55 if ',' in ex else .82
                for p in ev: p.append((s.at(bar)+i*step*s.beat+abs(float(r.normal(0, .006))), lip(midi(m[1]+m[2])+tr, d, v, kind, r, 'v' in ex, '~' in ex)))
            i = j
    out = np.zeros((n, 2), F); sec = [place(n, p, s)[:, 0] for p in ev]; tot = sum(sec); g = .32/max(1e-6, float(np.sqrt(np.mean(tot[np.abs(tot) > .02]**2)))); dirty = amp((tot*g).astype(F), drive, dirt, seed)
    for k, x in enumerate(sec): out += pan((x*g).astype(F), wide*(k-(len(sec)-1)/2)*2/max(1, len(sec)-1))*.5
    y = out*(1-mix)*.55+two(dirty)*mix; bell = {'trumpet': (('hp', 210), ('pk', 1250, 3, .9), ('pk', 2600, 2.5, 1)), 'bone': (('hp', 85), ('pk', 560, 3, .9), ('pk', 1500, 2.5, 1)), 'tuba': (('hp', 38), ('pk', 180, 2, .8), ('pk', 800, 3, 1))}[kind]
    y = eq(y.astype(F), *bell); return y+verb(y, 'room', .7, .22, 11+seed)


MAR = 'vcsl_drums/Membranophones/Struck Membranophones/Bass Drum 1/'; CLA = 'vcsl_metal/Idiophones/Struck Idiophones/Clash Cymbals 1/'
@functools.lru_cache(maxsize=None)
def _shot(rel, rate, d, r0=.4):
    x = two(smp(rel)); on = int(np.argmax(np.abs(x).max(1) > .05*np.abs(x).max())); x = x[max(0, on-12):]; L = int(min(d*SR, (len(x)-8)/rate)); o = np.zeros((L, 2), F)
    for c in (0, 1): q = np.zeros(L, F); _read(np.ascontiguousarray(x[:, c]).astype(F), np.arange(L)*rate, q); o[:, c] = q
    return o*np.minimum(1, (L-np.arange(L))/(r0*L)).astype(F)[:, None]


@functools.lru_cache(maxsize=None)
def _taps():
    """The marching snare's takes, by loudness."""
    by = {}
    for f in listing('snares/Samples/14a_basic/top'):
        m = re.search(r'/sn_vl(\d+)_rr', f)
        if m: by.setdefault(int(m[1]), []).append(f)
    return [by[k] for k in sorted(by)]


class Corps:
    """A drum line on the street: five snares tuned like tabletops, five bass drums from left to right, two pairs of clash cymbals.
    grid letters: X accent, x tap, o soft, g ghost, F flam, R a buzz roll that fills the step; bass drums 1 (high) to 5 (low), 0 = all of them."""
    def __init__(self, s, seed=0): self.s, self.r, self.ev = s, rng(f'corps {seed}'), []
    def _snare(self, t, v):
        for k in range(5):
            fs = _taps()[int(np.clip(round(10*v**.8), 0, 10)*(len(_taps())-1)/10)]; f = fs[int(self.r.integers(len(fs)))]; x, w = (_shot(q, 1.42+.03*k, .15) for q in (f, f.replace('/top/', '/btm/'))); a = min(len(x), len(w)); x = x[:a]+.8*w[:a]; x = x/max(1e-4, float(np.abs(x).max()))*(.22+.78*v); p = (k-2)*.36
            self.ev.append((t+abs(float(self.r.normal(0, .0045))), pan(x.mean(1), p)*.42))
    def snares(self, bar, line, bars=1, vel=1.0):
        for b in range(bars):
            g = line.replace(' ', '').replace('|', ''); n = len(g); st = 4*self.s.beat/n
            for i, c in enumerate(g):
                t = self.s.at(bar+b)+i*st
                if c == 'R': [self._snare(t+k*st/3, vel*(.42 if k else .6)) for k in range(3)]
                elif c != '.':
                    if c == 'F': self._snare(t-.024, .3*vel)
                    self._snare(t, vel*{'X': 1, 'F': 1.05, 'x': .62, 'o': .42, 'g': .24}[c])
        return self
    def bass(self, bar, line, bars=1, vel=1.0):
        rate, pn = (2.05, 1.7, 1.42, 1.18, .95), (-.75, -.4, 0, .4, .75)
        for b in range(bars):
            g = line.replace(' ', '').replace('|', ''); n = len(g)
            for i, c in enumerate(g):
                if c == '.': continue
                for q in (range(5) if c == '0' else [int(c)-1]):
                    x = _shot(MAR+f'BDrumNew_hit_v{7 if vel > .8 else 5}_rr{1+int(self.r.integers(2))}_Sum.wav', rate[q], .55, .6); x = x/float(np.abs(x).max())*vel*(.5 if c == '0' else .9); self.ev.append((self.s.at(bar+b, 4*i/n)+abs(float(self.r.normal(0, .003))), pan(x.mean(1), pn[q])))
        return self
    def clash(self, bar, q=0, short=False, vel=1.0):
        f = CLA+(f'cymbal_crash1_short{1+int(self.r.integers(2))}.wav' if short else f'cymbal_crash1_ff{2+int(self.r.integers(2))}.wav'); x = _shot(f, 1.06, .5 if short else 2.6); self.ev.append((self.s.at(bar, q), x/float(np.abs(x).max())*.5*vel)); return self
    def play(self, s, n, t):
        y = place(n, self.ev, s); y = eq(y, ('hp', 45), ('pk', 330, -3, .8), ('pk', 2400, 3, .9), ('hs', 7000, 2)); y = np.stack([comp(y[:, c], -20, 3.5, 7, 90, 5, 4) for c in (0, 1)], 1); y = np.tanh(y*1.5)*.7; return (y+verb(y, 'room', .8, .34, 21, 140, 7500)).astype(F)


def called(word, seed, n=9):
    """One counted word from the whole street."""
    r = rng(f'called{word}{seed}'); x = smp(f'orks/samples/misc/numbers_{word}.wav'); x = x if x.ndim == 1 else x.mean(1); x = x[int(np.argmax(abs(x) > .08*abs(x).max())):]; y = np.zeros((int(.62*SR), 2), F)
    for _ in range(n):
        f = 2**(r.uniform(-3, 4)/12); q = np.zeros(int(min(.5*SR, len(x)/f-8)), F); _read(np.ascontiguousarray(x).astype(F), np.arange(len(q))*f, q); q = norm(q)*np.minimum(1, (len(q)-np.arange(len(q)))/(.06*SR)).astype(F); i = int(abs(r.normal(0, .016))*SR); a = min(len(q), len(y)-i); y[i:i+a] += pan(q[:a], r.uniform(-.8, .8))*r.uniform(.5, 1)
    return np.tanh(eq(norm(y), ('hp', 180), ('pk', 1500, 5, .8), ('lp', 7500))*2.4).astype(F)*.6


def dud(d, seed=0):
    """The bomb whistle that never ends in a bang."""
    n = int(d*SR); t = np.arange(n)/SR; r = rng(f'dud{seed}'); f = 2300*(.24**(t/d))*(1+.006*np.sin(TAU*6*t)); p = TAU*np.cumsum(f)/SR; y = np.sin(p)+.16*np.sin(2*p)+.05*np.sin(3*p); a = r.normal(size=n); b = sig.sosfilt(sig.butter(2, [700, 3800], 'bandpass', fs=SR, output='sos'), a)*.10; e = np.minimum(1, t/.08)*np.clip((d-t)/.05, 0, 1)*(.35+.65*t/d); return ((y*.3+b)*e).astype(F)


# ------------------------------------------------------------------ the song
@song
def ceasefire():
    """Street punk with a marching band in it. The guitars play a bugle call, the bass walks, the chorus is a polka that kicks the door in; the last chorus goes up a tone because everybody is on the street by then."""
    s = Song('ceasefire', 'CEASEFIRE', 136, 56); K = s.kit(level=-16.4, room=1.2, snare=.6, t60=.55); b = s.part('bass', 'base', 'growl', -18.4, 0, 'bass', gain=1.1, feel=.003); g = s.pair('street', 'base', -22.6, 'crunch', gain=1.55)
    # riff 8, verse 8, pre 4, chorus 8, the drum line alone 4, verse 8, hymn 4, chorus up a tone 8, the way home 4
    RIFF = 'Bb2! Bb2m Bb2m Bb2m D3n F3n Bb3n - | Eb3! Eb3m Eb3m Eb3m F3 - F3m F3m | Bb2! Bb2m Bb2m Bb2m D3n F3n D4n - | F2! F2m F2m G2 - A2 A2 -'
    RIFF2 = 'Bb2! Bb2m Bb2m Bb2m D3n F3n Bb3n - | Eb3! Eb3m Eb3m Eb3m F3 - F3m F3m | G2! G2m G2m G2m Bb2n D3n G3n - | F2! . F2! . F2 F2 G2 A2'
    RB = 'Bb1n Bb1n D2n F2n G2n F2n D2n Bb1n | Eb2n Eb2n G2n Eb2n F2n F2n C2n A1n | Bb1n Bb1n D2n F2n Bb2n A2n G2n F2n | F1n F1n F1n G1n - A1n A1n C2n'; RB2 = 'Bb1n Bb1n D2n F2n G2n F2n D2n Bb1n | Eb2n Eb2n G2n Eb2n F2n F2n C2n A1n | G1n G1n Bb1n D2n G2n F2n D2n C2n | F1n . F1n . F1n F1n G1n A1n'
    LO = {'Bb': 'Bb2', 'D': 'D3', 'Gm': 'G2', 'F': 'F2', 'Eb': 'Eb3', 'C': 'C3', 'Cm': 'C3', 'G': 'G2'}
    WALK = {'Gm': ('G1n G1n Bb1n C2n D2n C2n Bb1n A1n', 'G1n G1n D2n G2n F2n D2n G2n F2n'), 'Eb': ('Eb2n Eb2n G2n F2n Eb2n D2n C2n A1n',)*2, 'Bb': ('Bb1n Bb1n D2n F2n G2n F2n D2n A1n',)*2, 'C': ('C2n C2n E2n G2n A2n G2n E2n C2n',)*2, 'F': ('F1n F1n A1n C2n D2n C2n A1n F#1n',)*2}
    VERSE, PRE_, CH, HYMN = ['Gm', 'Gm', 'Eb', 'Bb', 'Gm', 'Gm', 'C', 'F'], ['Cm', 'Eb', 'F', 'F'], ['Bb', 'D', 'Gm', 'F', 'Eb', 'Bb', 'C', 'F'], ['Eb', 'Bb', 'F', 'G']; FULL = {'Bb': 'Bb2M', 'D': 'D3M', 'Gm': 'G2w', 'F': 'F2M', 'Eb': 'Eb3M', 'C': 'C3M'}
    line, wall = Corps(s, 1), Corps(s, 2)                                    # base and drive
    # ---- the band
    for bar in (0,): g.riff(bar, RIFF); g.riff(bar+4, RIFF2); b.riff(bar, RB); b.riff(bar+4, RB2)
    beat(K, 0, {'kick': 'x.....x.x.x.....', 'snare': '....X.......X...', 'sizzle': 'x...x...x...x...'}, 8); [K.kit.hit(s.at(k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, 3, 'S.SS', 3); fill(K, 7, 'SSTTMMFF')
    line.snares(0, 'X.ooX.ooX.oXo.Xo').snares(1, 'X.ooX.ooXoXoXRRR').snares(2, 'X.ooX.ooX.oXo.Xo').snares(3, 'F...F...oooXooXo').snares(4, 'X.ooX.ooX.oXo.Xo').snares(5, 'X.ooX.ooXoXoXRRR').snares(6, 'XooXooXooXooXoXo').snares(7, 'F...F...RRRRRRRR').bass(0, '5...3.4.5...1234', 7).bass(7, '0...0...12345432')
    def verse(bar, more=False):
        for k, r in enumerate(VERSE):
            l = LO[r]; b.riff(bar+k, WALK[r][k % 2])
            g.riff(bar+k, f'{l}! {l}m {l}m {l}m {l} {l}m {l}m {l}m' if k % 4 != 3 else f'{l}! - . . {l}! . {l}! .', vel=.92)
        beat(K, bar, {'kick': 'x...x...x...x...', 'snare': '....X.......X...', 'hat' if not more else 'ride': 'x.h.x.h.x.h.x.h.'}, 8); beat(K, bar+1, {'snare': '.......g..g.....', 'kick': '..........x.....'}); beat(K, bar+5, {'snare': '.......g..g...g.'}); K.kit.hit(s.at(bar), 'crash', .95); K.kit.hit(s.at(bar+4), 'crash2', .75); fill(K, bar+7, 'S.SsTTFF')
        for k in (3, 7): line.snares(bar+k, '....XoXoXoo.X...', vel=.95).bass(bar+k, '0.......0...0...')
        for k in ((0, 1, 2, 4, 5, 6) if more else (5, 6)): line.snares(bar+k, 'x.ooX.oox.ooX.oo', vel=.6)
    verse(8); verse(32, True)
    g.riff(16, 'C3! - - C3 - - C3 - | Eb3! - - Eb3 - - Eb3 - | F3! - - F3 - - F3 - | F3! F3m F3 F3m F3! F3 F3 F3'); b.riff(16, 'C2n C2n C2n C2n G1n G1n C2n D2n | Eb2n Eb2n Eb2n Eb2n Bb1n Bb1n Eb2n E2n | F2n F2n F2n F2n C2n C2n F2n Eb2n | F1n F1n F1n F1n F1n G1n A1n A1n')
    beat(K, 16, {'kick': 'x.....x.....x...', 'floor': 'x.x.x.x.x.x.x.x.', 'crash2': 'x...............'}, 3); beat(K, 19, {'kick': 'x...x...x...x...', 'floor': 'x.x.x.x.xxxxxxxx', 'snare': 'o.o.x.x.xxxxXXXX'}); line.snares(16, 'ooooXoooooXoXooo', vel=.7).snares(17, 'XoooXoooooXoXooo', vel=.8).snares(18, 'XooXooXoXooXooXo', vel=.9).snares(19, 'RRRRRRRRXXXXFFFF').bass(16, '5.....4.....3...', 3).bass(19, '5.4.3.2.12341234')
    def chorus(bar, tr=0):
        for k, r in enumerate(CH):
            l = FULL[r]; g.riff(bar+k, f'{l}! {l} {l} {l} {l}! {l} {l} {l}' if k % 4 != 3 else f'{l}! {l} {l} {l} {l}! . {l}! .' if k == 3 else f'{l}! {l} {l} {l} F2 G2 A2 A2', tr=tr, down=False)
            q = {'Bb': ('Bb1', 'F1'), 'D': ('D2', 'A1'), 'Gm': ('G1', 'D2'), 'F': ('F1', 'C2'), 'Eb': ('Eb2', 'Bb1'), 'C': ('C2', 'G1')}[r]; end = {0: 'C2n C#2n', 1: 'A1n F#1n', 2: 'D2n F#1n', 3: 'F2n D2n', 4: 'C2n A1n', 5: 'A1n B1n', 6: 'G1n E1n', 7: 'G1n A1n'}[k]; b.riff(bar+k, f'{q[0]}n {q[0]}n {q[1]}n {q[1]}n {q[0]}n {q[0]}n {end}', tr=tr)
        beat(K, bar, {'kick': 'x...x...x...x...', 'rimshot': '..X...X...X...X.', 'wash': 'x...x...x...x...'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+3, 'SSTF', 3); fill(K, bar+7, 'SSSSTTMMFFFF', 1)
        line.snares(bar, 'x.X.x.X.x.X.x.Xo', 3, .7).snares(bar+3, 'XoXoXoXoF.F.F.F.', vel=.85).snares(bar+4, 'x.X.x.X.x.X.x.Xo', 3, .7).snares(bar+7, 'X...XXXXRRRRRRRR', vel=.9); [line.clash(bar+k, q, vel=.8) for k in (0, 4) for q in (0,)]; [line.clash(bar+k, q, True, .55) for k in range(8) if k not in (3, 7) for q in (1, 3)]
    chorus(20); chorus(44, 2)
    # ---- the drum line alone: everybody makes room, a bomb falls and is a dud
    line.snares(28, 'F.oXooXoF.oXRRR.').bass(28, '0.....0.1234....').snares(29, 'XoXooXoXooXoXXXX').bass(29, '....5432....5.5.').snares(30, 'FooFooFooFooF.F.').bass(30, '1.2.3.4.5.4.3.2.').snares(31, 'X...X...X...XRRR').bass(31, '0...0...0...0.0.'); [line.clash(bar, 0, vel=.9) for bar in (28, 30)]; [line.clash(bar, 3.5, True, .8) for bar in (28, 29, 30)]
    g.riff(28, 'Bb2! . . . . . . . | . . . . . . Eb3! F3! | Bb2! . . . . . . . | . . . . . . . .'); b.riff(28, 'Bb1n - . . . . Bb1n D2n | F2n . . . . . Eb2n F2n | Bb1n - . . . . . . | . . . . . . F1n F#1n'); beat(K, 28, {'kick': 'x...x...x...x...', 'chik': '....x.......x...'}, 4); K.kit.hit(s.at(28), 'china', .9); K.kit.hit(s.at(31, 3.5), 'open', .9)
    # ---- the hymn: half time, hats off
    g.riff(40, 'Eb3! - - - - - - - | Bb2! - - - - - - - | F3! - - - - - - - | G2! - - - G2! G2 G2 G2'); b.riff(40, 'Eb2n - - - Eb2n - D2n C2n | Bb1n - - - Bb1n - A1n G1n | F1n - - - F1n - F#1n F#1n | G1n - - - G1n G1n G1n B1n')
    beat(K, 40, {'kick': 'x.....x.........', 'rimshot': '........X.......', 'bell': 'x...x...x...x...'}, 3); beat(K, 43, {'kick': 'x...x...x...x...', 'snare': '........xxxxXXXX', 'floor': 'x...x...x.x.x.x.'}); [K.kit.hit(s.at(40+k), 'crash2' if k % 2 else 'crash', .95) for k in range(4)]; line.snares(40, 'g...g.ggo...g.gg', 3, .9).snares(43, 'ooooooooxxxxRRRR').bass(40, '5.......4.......', 3).bass(43, '5...4...3.2.1234'); line.clash(40).clash(42)
    # ---- the way home: C gives the key back
    g.riff(52, 'Eb3! Eb3m Eb3m Eb3m Bb2n Eb3n G3n - | F3! F3m F3m F3m C3n F3n A3n - | Eb3! . Eb3! . Eb3 Eb3 D3 C3 | F2! . F2! . F2 F2 G2 A2'); b.riff(52, 'Eb2n Eb2n G2n Bb2n G2n Eb2n G2n Eb2n | F2n F2n A2n C3n A2n F2n Eb2n C2n | Eb2n . Eb2n . Eb2n Eb2n D2n C2n | F1n . F1n . F1n F1n G1n A1n')
    beat(K, 52, {'kick': 'x.....x.x.x.....', 'snare': '....X.......X...', 'sizzle': 'x...x...x...x...'}, 2); beat(K, 54, {'kick': 'x...x...x.x.x.x.', 'snare': 'X...X...o.o.x.x.'}); fill(K, 55, 'S...S...SSTTMMFF', 0); K.kit.hit(s.at(52), 'crash', 1); K.kit.hit(s.at(54), 'crash2', 1); line.snares(52, 'X.ooX.ooX.oXo.Xo').snares(53, 'XooXooXooXooXoXo').snares(54, 'F...F...RRRRRRRR').snares(55, 'F...F...XXXXRRRR').bass(52, '5...3.4.5...1234', 2).bass(54, '0...0...5.4.3.2.').bass(55, '0...0...12341234')
    s.make('line', 'base', -19.6, line.play)
    TUNE = 'F4n - Bb4n - D5n - - C5n | D5n - A4n - F#4n - A4n - | G4n - Bb4n - D5n - - Eb5n | F5n! - - Eb5n C5n - A4n - | G5n! - - F5n Eb5n - Bb4n - | F5n! - - D5n Bb4n - D5n - | E5n - - D5n C5n - E5n - | F5n!~ - - - - - . .'
    LOW = [(0, '. . . . D3n F3n Bb3n! - | . . . . F3n - . . | . . . . D3n F3n D4n! - | C4n - - A3n - C4n F3n - | . . . . D3n F3n Bb3n! - | . . . . F3n - . . | . . . . Bb2n D3n G3n! - | F3n! . F3n! . F3n F3n G3n A3n', .5, 0),
           (16, 'C4n! - - C4n - - C4n - | Bb3n! - - Bb3n - - Bb3n - | A3n! - - C4n - - A3n - | F3n F3n A3n A3n C4n! - A3nv -', .5, 0), (20, TUNE, .5, -12), (44, TUNE, .5, -10),
           (32, '. . . . . . . . | . . . . D4n! . D4n! . | . . . . . . . . | Bb3n! - - - . . . . | . . . . . . . . | . . . . D4n! . D4n! . | . . . . . . . . | A3n! - - - C4nv - - -', .5, 0),
           (40, 'G3n~ - - - Bb3n - G3n - | F3n~ - - - D3n - F3n - | A3n~ - - - C4n - A3n - | B3n~! - - - - - D4n -', .5, 0), (52, '. . . . Bb3n Eb4n G4n! - | . . . . C4n F4n A4n! - | G4n! . G4n! . F4n - Eb4nv - | C4n! . C4n! . A3n A3n C4n C4n', .5, 0)]
    s.make('bones', 'base', -18.2, lambda s, n, t: horns(s, n, 'bone', LOW, 1, 1.0, .62))
    # ---- lap 2: the tuba, a second pair of guitars, hands, the gang, more drums
    ROOT = {'Bb': ('Bb1', 'F1'), 'D': ('D2', 'A1'), 'Gm': ('G1', 'D2'), 'F': ('F1', 'C2'), 'Eb': ('Eb2', 'Bb1'), 'C': ('C2', 'G1'), 'Cm': ('C2', 'G1'), 'G': ('G1', 'D2')}
    oom = lambda bar, seq, tr=0: [(bar+k, '{0}n! - {1}n - {0}n - {1}n -'.format(*ROOT[r]), .5, tr) for k, r in enumerate(seq)]
    TUBA = [*oom(0, ['Bb', 'Eb', 'Bb', 'F', 'Bb', 'Eb', 'Gm', 'F']), *oom(16, PRE_), *oom(20, CH), *oom(44, CH, 2), *oom(52, ['Eb', 'F', 'Eb', 'F']), (28, 'Bb1n! - . . F1n Bb1n D2n - | . . Bb1n D2n F2n - Eb2n F2n | Bb1n! - D2n C2n Bb1n A1n G1n A1n | Bb1n - F1n - Bb1n - F1n F#1n', .5, 0), (40, 'Eb2n - - - - - - - | Bb1n - - - - - - - | F1n - - - - - - - | G1n - - - G1n G1n G1n B1n', .5, 0)]
    s.make('tuba', 'drive', -23.5, lambda s, n, t: horns(s, n, 'tuba', TUBA, 2, 1.0, .5, wide=.15))
    d = s.pair('wall', 'drive', -23.2, 'hardcore', w=.55, hp=170)
    for bar in (0, 4): d.riff(bar, '. . . . D4n F4n Bb4n - | G4o - F4o - Eb4o - C4o - | . . . . D4n F4n D5n - | C4o - - Bb3o - A3o A3o -')
    for bar in (8, 32): d.riff(bar, 'G3w! . . . G3w! . . . | . . . G3w G3w! - . . | Eb3M! . . . Eb3M! . . . | Bb3M! - . . Bb3M! . Bb3M! . | G3w! . . . G3w! . . . | . . . G3w G3w! - . . | C3M! . . . C3M! . . . | F3M! - . . F3M! . F3M! .')
    d.riff(16, 'C4o - Eb4o - G4o - Eb4o - | Eb4o - G4o - Bb4o - G4o - | F4o - A4o - C5o - A4o - | C5o C5o C5o C5o C5o C5o C5o C5o')
    for bar, tr in ((20, 0), (44, 2)): d.riff(bar, 'D4o - - D4o F4o - D4o - | F#4o - - F#4o A4o - F#4o - | G4o - - G4o Bb4o - G4o - | A4o - - A4o C5o - A4o - | Bb4o - - Bb4o G4o - Eb4o - | F4o - - F4o D4o - F4o - | G4o - - G4o E4o - G4o - | A4o - - A4o C5o C5o C5o C5o', tr=tr)
    d.riff(40, 'Eb4M! - - - - - - - | Bb3M! - - - - - - - | F3M! - - - - - - - | G3M! - - - G3M! G3M G3M G3M'); d.riff(52, '. . . . Bb4n Eb5n G5n - | . . . . C5n F5n A5n - | Eb4M! . Eb4M! . Eb4M Eb4M D4M C4M | F3M! . F3M! . F3M F3M G3M A3M')
    def street(s, n, t):
        ev = [(s.at(bar, q), clap_(700+bar*4+q)) for bar in [*range(0, 8), *range(28, 31), *range(52, 54)] for q in (1, 3)]+[(s.at(bar, q), clap_(1200+bar*8+int(2*q))*.8) for bar in [*range(20, 28), *range(44, 52)] for q in (.5, 1.5, 2.5, 3.5)]
        ev += [(s.at(bar, q), shout('oi', bar*7+int(2*q), 11, .42)*1.3) for bar, qs in ((3, (0, 1)), (7, (0, 1)), (11, (1, 1.5, 3)), (15, (1, 1.5, 3)), (35, (1, 1.5, 3)), (39, (1, 1.5, 3)), (23, (2, 3)), (47, (2, 3)), (28, (3.5,)), (29, (3.5,)), (30, (3.5,)), (54, (0, 1)), (55, (0, 1))) for q in qs]
        ev += [(s.at(31, q), called(w, q)*1.5) for q, w in enumerate(('one', 'two', 'three', 'four'))]+[(s.at(bar, 0), shout('hey', bar, 10, .5)*1.2) for bar in (20, 24, 44, 48)]
        y = place(n, ev, s); return y+verb(y, 'room', .6, .34, 3)
    s.make('street', 'drive', -23.6, street)
    wall.snares(8, '..X...X...X...X.', 3, .5).snares(12, '..X...X...X...X.', 3, .5).bass(8, '5.....4.3.....4.', 8, .8).snares(24, 'XoXoXoXoXoXoXoXo', 3, .6).snares(48, 'XoXoXoXoXoXoXoXo', 3, .6).bass(20, '5...4...5...3...', 8).bass(44, '5...4...5...3...', 8).bass(32, '5.....4.3.....4.', 8, .8); [wall.clash(bar, 0, vel=.8) for bar in (22, 26, 46, 50, 52, 54)]
    s.make('corps', 'drive', -25.5, wall.play)
    s.make('dud', 'drive', -33, lambda s, n, t: (lambda y: y+verb(y, 'hall', 1.8, .3, 8))(place(n, [(s.at(30, 0), pan(dud(s.beat*7.4), .3)), (s.at(42, 2), pan(dud(s.beat*5.3, 1), -.35)*.7)], s)))
    # ---- last lap: trumpets, the whole street singing, a lead guitar that answers
    CALL = '. . . . . . . . F4n . F4n F4n Bb4n - D5n - | . . . . . . . . . . . . . . . . | . . . . . . . . F4n . F4n F4n Bb4n - D5n - | F5n! - - - C5n - - C5n F5n - - - A4n C5n F5n -'
    HIGH = [(0, CALL, .25, 0), (4, CALL, .25, 0), (16, 'G4n! - - C5n - - Eb5n - | G4n! - - Bb4n - - Eb5n - | A4n! - - C5n - - F5n - | A4n A4n C5n C5n F5n!~ - - -', .5, 0), (20, TUNE, .5, 0), (44, TUNE, .5, 2),
            (8, '. . . . . . . . | . . . . G5n! . G5n! . | . . . . . . . . | F5n! - - - . . . . | . . . . . . . . | . . . . G5n! . G5n! . | . . . . . . . . | C5n! - - - F5nv - - -', .5, 0), (32, '. . . . . . . . | . . . . G5n! . G5n! . | . . . . . . . . | F5n! - - - . . . . | . . . . . . . . | . . . . G5n! . G5n! . | . . . . . . . . | C5n! - - - F5nv - - -', .5, 0),
            (40, 'Bb4n~ - - - Eb5n - Bb4n - | D5n~ - - - F5n - D5n - | C5n~ - - - A4n - C5n - | D5n~! - - - G5n!~ - - -', .5, 0), (52, '. . . . . . . . Bb4n . Bb4n Bb4n Eb5n - G5n - | . . . . . . . . C5n . C5n C5n F5n - A5n - | G5n! - . . G5n! - . . F5n - - - Eb5nv - - - | F5n! - . . F5n! - . . C5n C5n C5n C5n F5n - F5n -', .25, 0)]
    THIRD = 'D4n - F4n - Bb4n - - A4n | F#4n - F#4n - D4n - F#4n - | D4n - G4n - Bb4n - - C5n | C5n! - - C5n A4n - F4n - | Eb5n! - - D5n Bb4n - G4n - | D5n! - - Bb4n F4n - Bb4n - | C5n - - Bb4n G4n - C5n - | C5n!~ - - - - - . .'
    s.make('trumpets', 'lead', -19.2, lambda s, n, t: horns(s, n, 'trumpet', HIGH, 3, .85, .5))
    s.make('second', 'lead', -24, lambda s, n, t: horns(s, n, 'trumpet', [(20, THIRD, .5, 0), (44, THIRD, .5, 2)], 4, .85, .5, wide=.7))
    def sung(s, n, t):
        ev = []
        for bar, tr in ((20, 0), (44, 2)):
            i, toks = 0, [q for q in TUNE.split() if q != '|']
            while i < len(toks):
                j = i+1
                while j < len(toks) and toks[j] == '-': j += 1
                if toks[i] not in '.-': m = TOK.match(toks[i]); q = midi(m[1]+m[2])+tr; ev.append((s.at(bar)+i*.5*s.beat-.05, choir([q-12, q], (j-i)*.5*s.beat, bar*50+i, 5, 2)))
                i = j
        for k, v in enumerate(([51, 58, 63, 67], [50, 58, 62, 65], [53, 57, 60, 65], [55, 59, 62, 67])): ev.append((s.at(40+k)-.05, choir(v, s.beat*4, 90+k, 5, 1)*1.1))
        y = place(n, ev, s); y = np.tanh(y/max(1e-6, float(np.abs(y).max()))*2.6).astype(F); return y+verb(y, 'hall', 1.6, .30, 5)
    s.make('sung', 'lead', -23.6, sung)
    ld = s.part('lead', 'lead', 'black', -23.4, -.2, 'lead', seed=6, gain=1.1, fx=lambda s, y, t: y+echo(y, s.beat*.75, .3, .2)+verb(y, 'plate', 1.0, .16, 2)); ld.melodic = True
    for bar in (8, 32): ld.riff(bar, '. . . . . . . . | . . D5n^ - Bb4n G4n Bb4n - | G4n - Bb4n - Eb5n~ - - - | . . . . D5n F5n Bb5n - | . . . . . . . . | . . D5n^ - Bb4n G4n Bb4n D5n | E5n - G5n - C5n~ - - - | A4n C5n F5n - A5n - F5n -')
    ld.riff(28, '. . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . . .'); ld.riff(52, 'Eb5n~ - - - . . . . | F5n~ - - - . . . . | G5n - Bb5n - G5n - Eb5n - | F5n F5n A5n A5n C6n~ - - -')
    s.chords = {**{b_+k: r for b_ in (0,) for k, r in enumerate(['Bb', ('Eb', 'F'), 'Bb', 'F', 'Bb', ('Eb', 'F'), 'G', 'F'])}, **{b_+k: r.replace('m', '') for b_ in (8, 32) for k, r in enumerate(VERSE)}, **{16+k: r.replace('m', '') for k, r in enumerate(PRE_)}, **{20+k: r.replace('m', '') for k, r in enumerate(CH)}, **{40+k: r for k, r in enumerate(HYMN)}, **{44+k: r for k, r in enumerate(['C', 'E', 'A', 'G', 'F', 'C', 'D', 'G'])}, **{52+k: r for k, r in enumerate(['Eb', 'F', 'Eb', 'F'])}}
    return s


def main():
    from songs30 import report
    mix = OUT/'cache/mix'; mix.mkdir(parents=True, exist_ok=True)
    if '--check' not in sys.argv:
        t = time.time(); s = SONGS['ceasefire'](); bad = clashes(s); stems, info = render(s); print(f'== ceasefire: {s.bars} bars, {s.L:.1f} s, {len(s.parts)} parts, {time.time()-t:.0f} s'); [print('  ', l) for l in report(s, stems)]
        print('   parts:', ', '.join(f'{k} {v[3]}s'+(f' SEAM {v[2]}%' if v[2] > 1 else '') for k, v in info.items())); print('   seam mismatch, last 100 ms:', ' '.join(f'{100*v:.2f}%' for v in SEAM[-3:])); print('   harmony:', '; '.join(bad[:12]) or 'no clashes'); np.savez(mix/'ceasefire.npz', **stems); (mix/'ceasefire.json').write_text(json.dumps(dict(bpm=s.bpm, bars=s.bars)))
        if '--draft' not in sys.argv:
            d = OUT/'ceasefire'; d.mkdir(exist_ok=True)
            for k, x in stems.items(): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(QUALITY[k]), '-flags:a', '+bitexact', '-fflags', '+bitexact', str(d/(k+'.ogg'))], input=x.astype('<f4').tobytes(), check=True)
            (d/'song.json').write_text(json.dumps(dict(id=s.id, title=s.title, bpm=s.bpm, beatsPerBar=4, bars=s.bars, samples=s.N))+'\n'); print('   wrote', d)
    else:
        import songcheck; songcheck.LANE = OUT; sys.argv = [sys.argv[0], 'ceasefire']+[a for a in sys.argv if a.startswith('--sheet') or a == '--noclap']; songcheck.main()
if __name__ == '__main__': main()
