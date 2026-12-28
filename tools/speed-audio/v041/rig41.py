"""The 0.4.1 band: same CC0 strings and skins as 0.3.0 (../v030, unchanged), a new guitarist, new amplifier balance, new desk.

Riff text, one token per step (8ths unless told otherwise), bars split by |, '-' holds, '.' rests:
  E2 power chord  d fifth  m palm mute  n one note  N muted note  o octaves  M major  w minor  s sus4  a add9  r open strings ring on top
  i fourth  c major third  e minor third  b boogie sixth  z dominant seventh  j minor seventh  x dead strings  t tritone  k semitone rub
  after it: ! hard  , soft  ^ bend a tone  ' bend a semitone  _ bend released  ~ vibrato  / slide in  \\ slide in from above  > slide off  v dive  h hammer-on  * pinch squeal  % tremolo picked
"""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'v030'))
import band30 as B30, songlib as SL
from songlib import *
from band30 import _read
import ear
LANE = Path('/home/you/ashfall/campaign/speed/v041/music'); MIX = LANE/'cache'; JOBS = 4
REFB = np.array([-9.5, -4.5, -4.5, -11, -16.5, -18, -16, -21, -28]); TGT = REFB+np.array([0, 0, 0, 1, 2.5, 3, 4, 3, 2.5])      # the CC0 punk record, with a little more guitar
CEN = np.array([35, 85, 173, 354, 707, 1414, 2828, 5657, 11314])

KW = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]])
def lufs(x):
    """As in band30 (gated loudness, loudest 0.4 s), ten times faster."""
    p = (sig.sosfilt(KW, two(x), axis=0)**2).sum(1, dtype=np.float64); h = 4800; p = np.pad(p, (0, max(0, 4*h-len(p)))); k = len(p)//h; q = p[:k*h].reshape(k, h).mean(1); ms = (q[:-3]+q[1:-2]+q[2:-1]+q[3:])/4; g = ms[ms > 1e-7]
    if not len(g): return -70., -70.
    g2 = g[g > g.mean()*.1]; return float(-.691+10*np.log10(g2.mean())), float(-.691+10*np.log10(ms.max()))
SL.lufs = lufs


# ------------------------------------------------------------------ tone: every guitar track is pulled to the curve of a well recorded one
CURVE = {
 'rhythm': [(40, -45), (63, -26), (80, -14), (100, -6), (125, -1.5), (160, 0), (200, -.5), (250, -2.5), (315, -5), (400, -7), (500, -8.5), (630, -9), (800, -8.5), (1000, -7.5), (1250, -6.5), (1600, -5.5), (2000, -4.5), (2500, -4), (3150, -4.5), (4000, -6.5), (5000, -10.5), (6300, -17), (8000, -26), (10000, -36), (20000, -60)],
 'high': [(60, -50), (125, -26), (200, -10), (250, -5), (315, -3), (400, -3.5), (500, -4.5), (630, -5), (800, -5), (1000, -4.5), (1250, -4), (1600, -3), (2000, -2), (2500, -1.5), (3150, -2), (4000, -4.5), (5000, -8.5), (6300, -15), (8000, -24), (10000, -34), (20000, -60)],
 'lead': [(80, -50), (160, -24), (250, -9), (315, -5), (400, -3), (500, -2), (630, -1.5), (800, -1), (1000, -.5), (1250, 0), (1600, 0), (2000, -.5), (2500, -1), (3150, -2.5), (4000, -5.5), (5000, -9.5), (6300, -16), (8000, -25), (10000, -35), (20000, -60)],
 'bass': [(30, -14), (40, -5), (50, -1), (63, 0), (80, 0), (100, -.5), (125, -2), (160, -4), (200, -6), (250, -8.5), (315, -11), (400, -12.5), (500, -13), (630, -12.5), (800, -12), (1000, -12.5), (1250, -13), (1600, -13.5), (2000, -14.5), (2500, -16), (3150, -19), (4000, -25), (5000, -32), (8000, -46), (20000, -70)]}


def third(x):
    f, P = sig.welch(x if x.ndim == 1 else x.mean(1), SR, nperseg=8192); c = 1000*2**(np.arange(-14, 14)/3); return c, np.array([10*np.log10(P[(f >= q*.89) & (f < q*1.125)].sum()+1e-14) for q in c])


def fir(x, fs, gains):
    f = np.fft.rfftfreq(4096, 1/SR); h = minphase(10**(np.interp(np.log(np.maximum(f, 15)), np.log(fs), gains)/20)).astype(F); return conv(x, h if x.ndim == 1 else np.stack([h, h], 1))


def match(x, curve, amount=.8, lim=10):
    """Moves the long-term spectrum of a track towards a curve; smooth, so it changes the microphone, not the notes."""
    c, l = third(x); t = np.interp(np.log(c), np.log([a for a, _ in curve]), [b for _, b in curve]); d = t-l; mid = (c > 150) & (c < 4500); d = d-np.median(d[mid]); d = np.convolve(np.pad(d, 1, 'edge'), [.25, .5, .25], 'valid')*amount
    d[l < l.max()-70] = 0; return fir(x, c, np.clip(d, -lim*1.6, lim))


# ------------------------------------------------------------------ the guitarist
class Axe(Strings):
    def pick(self, m, vel, art):
        if art == 'ham' and self.name != 'growl':
            k = int(np.clip(round(m), 40, 86)); fs = []; j = 0
            while not fs: q = k+(0, 1, -1, 2, -2, 3, -3)[j]; nm = ['c', 'db', 'd', 'eb', 'e', 'f', 'gb', 'g', 'ab', 'a', 'bb', 'b'][q % 12]+str(q//12); fs = [f for f in listing('guitars/Samples/green/hammer') if f'/hammer_{nm}_rr' in f]; j += 1
            i = self.rr.get(nm, int(self.r.integers(9))); self.rr[nm] = i+1; return fs[i % len(fs)], q
        return super().pick(m, vel, 'open' if art in ('ham', 'sq') else art)

    def render(self, pre=0.0, loop=None):
        ev = [dict(e, t=e['t']+pre) for e in self.notes]
        if loop: ev += [dict(e, t=e['t']-loop) for e in ev if e['t']-loop > -.5]+[dict(e, t=e['t']+loop) for e in ev if e['t'] < pre+.05]
        last = {}
        for e in sorted(ev, key=lambda e: e['t']):
            q = last.get(e['st'])
            if q is not None and q['t']+q['dur'] > e['t']-.002: q['dur'] = e['t']-q['t']; q['cut'] = 1
            last[e['st']] = e
        for e in ev:
            t, dur, m, vel, art, k = e['t'], e['dur'], e['m'], e['vel'], e['art'], e['k']; i0 = int(round(t*SR)); c0 = 0; ex = e.get('ex', '')
            if i0 >= self.n or dur <= .004: continue
            if i0 < 0: c0, i0 = -i0, 0
            x = smp(e['f']); x = x if x.ndim == 1 else x[:, 0]; on = int(np.argmax(np.abs(x) > .06*np.max(np.abs(x)))); x = x[max(0, on-24):]; L = min(int((dur+.05)*SR), self.n-i0+c0)
            if L <= c0: continue
            u = np.arange(L)/SR; semi = np.full(L, m-k-cents_off(e['f'], k)/100+self.det/100+e['c'])
            if e['bend']: semi += np.interp(u, [b[0] for b in e['bend']], [b[1] for b in e['bend']])
            if e['vib']: semi += e['vib']*(.5-.5*np.cos(TAU*(5.0+.12*e['p'])*np.maximum(0, u-.13)))*np.clip((u-.13)/.22, 0, 1)      # a finger can only pull a string sharp
            if e['slide']: semi += e['slide']*(1-np.clip((u-.012)/.075, 0, 1))
            if '>' in ex: semi -= 9*np.clip((u-dur*.55)/(dur*.45), 0, 1)**1.5
            semi += (.13 if art != 'ham' else .02)*np.exp(-u/.02)*vel
            pos = np.cumsum(2**(semi/12)); pos -= pos[0]; y = np.zeros(L, F); _read(x.astype(F), pos, y)
            if art == 'sq':                                   # thumb on the string: the note chokes and a high partial jumps out
                z = np.zeros(L, F); _read(x.astype(F), pos*2**((19+5*(int(e['p']*10) % 2))/12), z); y = y*(.25+.75*np.exp(-u/.03)).astype(F)+1.5*eq(z, ('hp', 700))*np.minimum(1, u/.02).astype(F)
            y *= (.5+.5*vel)/REF['green' if '/green/' in e['f'] else self.name]*(.85 if art == 'ham' else 1); g = np.ones(L, F); r0 = int(max(1, (dur-.004)*SR)); r1 = int(.014*SR)
            if r0 < L: g[r0:r0+r1] = np.cos(np.linspace(0, np.pi/2, r1))[:max(0, min(r1, L-r0))]; g[r0+r1:] = 0
            if '>' in ex: g *= (1-.75*np.clip((u-dur*.55)/(dur*.45), 0, 1)).astype(F)
            if art == 'mute':
                tau = (.075+.05*(64-m)/24)*(1.25-.35*vel); lo_ = eq(y, ('lp', 850, .8)); a = np.exp(-u/.03).astype(F); y = (y*a+lo_*(1-a)*1.2)*np.exp(-u/tau).astype(F)
            elif art == 'x': y = eq(y, ('hp', 200))*np.exp(-u/.018).astype(F)*.9
            self.buf[i0:i0+L-c0] += (y*g).astype(F)[c0:]
            if not e.get('cut') and self.name != 'growl' and art == 'open' and dur > .2 and i0+r0 < self.n:      # the finger lets go
                fs = [f for f in listing(f'guitars/Samples/{self.name}/rel') if Path(f).name.startswith('release_'+Path(e['f']).name.split('_')[1]+'_')]
                if fs: z = smp(fs[int(e['p']*7) % len(fs)]); z = z if z.ndim == 1 else z[:, 0]; z = z[:9000]*np.linspace(1, 0, min(9000, len(z)), dtype=F); j = max(0, i0+r0-c0); a = min(len(z), self.n-j); self.buf[j:j+a] += z[:a]*.45/REF[self.name]
        return self.buf


SH = {**SHAPE, 's': (0, 7, 12, 17), 'a': (0, 7, 14), 'i': (0, 5), 'c': (0, 4), 'e': (0, 3), 'b': (0, 9), 'z': (0, 7, 10, 16), 'j': (0, 7, 10, 15), 'r': (0, 7, 12)}
def voice(sh, root, alt, ring):
    """The second guitarist never plays the same shape as the first."""
    if sh == 'r': return [root+q for q in ((0, 7) if alt else (0, 7, 12))]+[q for q in ring if q > root+(8 if alt else 13)]
    if not alt: return [root+q for q in SH[sh]]
    if sh == '': return [root-5, root, root+7] if root >= 45 else [root, root+7, root+12, root+19]
    if sh == 'M': return [root, root+7, root+12, root+16]
    if sh == 'w': return [root, root+7, root+12, root+15]
    return [root+q for q in SH[sh]]


TOK2 = re.compile(r"^([A-G][#b]?)(\d)([a-zA-Z]?)([!,^'_~/\\>vh*%]*)$")
def bars_of(text): return [q.split() for q in text.split('|') if q.split()]


class Track(Part):
    """One instrument on one track of the desk. curve/amount: how its microphone is balanced; lag: how far behind the drummer it sits (s)."""
    def __init__(self, song, name, stem, inst, level, pan=0.0, amp='crunch', curve='rhythm', amount=.8, alt=False, lag=.0, strum=False, room=.10, **k):
        super().__init__(song, name, stem, inst, level, pan, amp, **k); self.curve, self.amount, self.alt, self.lag, self.strum, self.room = curve, amount, alt, lag, strum, room; self.ring = (59, 64)
        if self.pl: self.pl = Axe(inst, self.n, f'{song.id}/{name}/{k.get("seed", 0)}', k.get('det', 0.0), k.get('feel', .004))
        self.r = rng(f'{song.id}/{name}/hand')

    def riff(self, bar, text, step=.5, vel=1.0, tr=0, rep=1, gate=.97, n=None):
        """n: fill n bars by repeating the text."""
        bs = bars_of(text); bs = [bs[i % len(bs)] for i in range(n)] if n else bs*rep; per = round(4/step); toks = [t for q in bs for t in q]
        for q in bs: assert len(q) == per, (self.song.id, self.name, bar, len(q), ' '.join(q))
        i = 0; S = self.song; prev = None
        while i < len(toks):
            j = i+1
            while j < len(toks) and toks[j] == '-': j += 1
            if toks[i] not in '.-':
                m = TOK2.match(toks[i]); assert m, (self.name, toks[i]); root = midi(m[1]+m[2])+tr; sh, ex = m[3], m[4]; on = (i*step) % 1 == 0; t = S.at(bar, i*step)+self.lag+S.swing*S.beat*(abs((i*step) % 1-.5) < 1e-6)
                v = vel*(1.1 if '!' in ex else .62 if ',' in ex else .95)*(1 if on else .88)*self.r.uniform(.93, 1.05); d = (j-i)*step*S.beat*(gate if sh not in ('m', 'N') else .92); kw = {}
                if '^' in ex: kw['bend'] = [(0, 0), (.06, 0), (.19, 2)]
                if "'" in ex: kw['bend'] = [(0, 0), (.05, 0), (.15, 1)]
                if '_' in ex: kw['bend'] = [(0, 2), (d*.45, 2), (d*.45+.14, 0)]
                if 'v' in ex: kw['bend'] = [(0, 0), (d*.3, 0), (d, -9)]
                if '/' in ex: kw['slide'] = -self.r.choice([2, 3, 4])
                if '\\' in ex: kw['slide'] = 3
                if '~' in ex: kw['vib'] = .55
                art = 'mute' if sh in ('m', 'N') else 'x' if sh == 'x' else 'ham' if 'h' in ex else 'sq' if '*' in ex else 'open'; ms = [root] if sh in ('n', 'N') else [root, root+7] if sh in ('m', 'x') else voice(sh, root, self.alt, self.ring)
                if art == 'sq': kw['vib'] = .8
                k0 = len(self.pl.notes)
                if '%' in ex:
                    q = S.beat/4; c = max(1, round(d/q)); [self.pl.note(t+a*q, b, q*.97, v*(1 if a % 2 == 0 else .78)*self.r.uniform(.9, 1.06), 'open', string=z if len(ms) > 1 else None) for a in range(c) for z, b in enumerate(ms)]
                elif len(ms) == 1: self.pl.note(t, ms[0], d, min(v, 1.12), art, string=0 if self.inst == 'growl' else None, **kw)
                else:
                    up = self.strum and (i % 2 == 1) and art == 'open'; q = ms[1:] if up and len(ms) > 3 and self.r.random() < .7 else ms; self.pl.chord(t, q, d, min(v*(.85 if up else 1), 1.12), art, up=up, spread=.0055 if art == 'open' else .0025, **kw)
                for e in self.pl.notes[k0:]: e['ex'] = ex
                self.lead.append((bar*4+i*step, (j-i)*step, root+(2 if '^' in ex else 1 if "'" in ex else 0), sh)); prev = root
            i = j
        return self


def low(text, pump=False):
    """The bass player follows the riff an octave down; pump: he keeps the eighths going under held chords."""
    out = []; last = '.'
    for t in text.split():
        if t in '|.': out.append(t); last = t if t == '.' else last; continue
        if t == '-': out.append(last if pump and last != '.' else '-'); continue
        m = TOK2.match(t); q = f'{m[1]}{int(m[2])-1}'+('x' if m[3] == 'x' else 'n'); out.append(q+('!' if '!' in m[4] else '')+('/' if '/' in m[4] else '')); last = q
    return ' '.join(out)


# ------------------------------------------------------------------ the drummer
GR = {
 'oi': {'kick': 'x.....x.x.......', 'snare': '....X.......X...', 'hatl': 'x.h.x.h.x.h.x.h.'}, 'punk': {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.'.replace('.X.', '.X.'), 'open': 'x...x...x...x...'},
 'drive': {'kick': 'x..x..x.x..x..x.', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}, 'skank': {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'hatl': 'x...x...x...x...'},
 'dbeat': {'kick': 'x.....x...x.....', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}, 'half': {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'china': 'x...x...x...x...'},
 'big': {'kick': 'x..x..x.x.x.....', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}, 'surf': {'kick': 'x.......x.x.....', 'snare': '....X.X.....X...', 'ride': 'x.h.x.h.x.h.x.h.'},
 'ska': {'kick': 'x...x...x...x...', 'stick': '....x.......x...', 'hat': '..x...x...x...x.'}, 'disco': {'kick': 'x...x...x...x...', 'snare': '....X.......X...', 'open': '..x...x...x...x.', 'hat': 'x...x...x...x...'},
 'motor': {'kick': 'x...x...x...x...', 'snare': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'}, 'toms': {'floor': 'x..x..x.x..x..x.', 'low': 'x.......x.......', 'rack': '....o.......o..o', 'kick': 'x.......x.......'},
 'tribal': {'floor': 'x.oxx.oxx.oxx.ox', 'kick': 'x...x...x...x...', 'snare': '....x.......x..x'}, 'stomp': {'kick': 'x...x...x...x...', 'floor': 'x...x...x...x...', 'rimshot': '....X.......X...'},
 'blast': {'kick': 'x.x.x.x.x.x.x.x.', 'snare': '.x.x.x.x.x.x.x.x', 'crash2': 'x...x...x...x...'}, 'double': {'kick': 'xxxxxxxxxxxxxxxx', 'rimshot': '....X.......X...', 'china': 'x...x...x...x...'},
 'glam': {'kick': 'x.....x.x.x.....', 'rimshot': '....X.......X...', 'floor': '..o...o...o...o.', 'clapd': '................'}, 'march': {'snare': 'xgghxgghxgghxggh', 'kick': 'x...x...x...x...'},
 'shuf': {'kick': 'x....x.x....', 'snare': '...X.....X..', 'hatl': 'x.hx.hx.hx.h'}, 'shufbig': {'kick': 'x.x..xx.x..x', 'rimshot': '...X.....X..', 'open': 'x..x..x..x..'}, 'gallop': {'kick': 'x.xxx.xxx.xx', 'snare': '...X.....X..', 'open': 'x..x..x..x..'},
 'cow': {'kick': 'x...x...x...x...', 'snare': '..x...x...x..xx.', 'hat': 'x...x...x...x...'}, 'slow': {'kick': 'x.........x.....', 'rimshot': '........X.......', 'wash': 'x...x...x...x...'}, 'hats': {'hat': 'x.h.x.h.x.h.x.h.'}, 'kick4': {'kick': 'x...x...x...x...'},
}
FILLS = ['SSTTFFLL', 'S.SSTTFF', 'SsSsFFFF', 'S.S.SSSS', 'TTMMFFLL', 'SSFFSSFF', 'S.TT.FFF', 'KKSSKKSS', 'S..S..SS', 'STFSTFSS', 'SSSSTTFF', 'F.F.SSSS']


class Tune(Song):
    """A song with a desk. stems: {name: LUFS}; loop or a one-shot whose tail rings for `tail` seconds."""
    def __init__(self, id, title, bpm, bars, loop=True, tail=0.0, stems=None, swing=0.0, ghosts=.35):
        super().__init__(id, title, bpm, bars); self.loop, self.swing, self.ghosts = loop, swing, ghosts; self.stemset = stems or {'base': -14.7, 'drive': -20.0, 'lead': -20.0}; self.duck = 2.5; self.fills = rng(id+'/fills'); self.lastfill = None; self.sections = []; self.tgt = TGT; self.wild = rng(id+'/drums')
        if not loop: self.N = int(round((bars*4*self.beat+tail)*SR)); self.L = self.N/SR

    def track(self, *a, **k): p = Track(self, *a, **k); self.parts.append(p); return p
    def two(self, name, stem, level, amps=('hardcore', 'crunch'), w=.92, insts=('green', 'black'), curve='rhythm', **k):
        a = self.track(name+'L', stem, insts[0], level, -w, amps[0], curve, seed=1, det=-3, **k); b = self.track(name+'R', stem, insts[1], level, w, amps[1], curve, seed=2, det=4, alt=True, **{**k, 'lag': k.get('lag', 0)+.003}); return Both(self, [a, b])
    def bass(self, level=-18.6, stem='base', amp='bass', **k): return self.track('bass', stem, 'growl', level, 0, amp, 'bass', feel=.003, room=0, **k)
    def solo(self, name='lead', stem='lead', level=-20.5, pan=.08, inst='black', amp='lead', wet=.15, dly=.75, **k):
        p = self.track(name, stem, inst, level, pan, amp, 'lead', amount=.6, fx=lambda s, y, t: y+echo(y, s.beat*dly, .32, wet)+verb(y, 'plate', 1.1, wet, 2), **k); p.melodic = True; return p

    def drums(self, K, bar, n, groove, crash='crash', fill_=None, vary=True):
        """A groove for n bars. Every bar is played a little differently: ghost notes, an extra or a missing kick, accents on the hats."""
        g = GR[groove] if isinstance(groove, str) else groove; r = self.wild
        for b in range(n):
            last = b == n-1 and fill_
            for name, line in g.items():
                if name not in Kit.P: continue
                line = line.replace(' ', ''); L = len(line); line = list(line)
                if vary and b % 2 == 1 and name == 'kick' and L == 16 and line.count('x') < 7: q = int(r.choice([6, 7, 10, 14])); line[q] = 'x' if line[q] == '.' else line[q]
                if vary and b % 4 == 3 and name == 'kick' and L == 12: line[int(r.choice([2, 8]))] = 'x'
                for i, c in enumerate(line):
                    if c == '.' or (last and len(last)*.25 >= 4-4*i/L and name not in ('kick',)): continue
                    v = VEL[c]*(1 if name not in ('hat', 'hatl', 'open', 'ride', 'wash') else r.uniform(.86, 1.06))+(.04 if i == 0 else 0); K.kit.hit(self.at(bar+b, 4*i/L)+self.swing*self.beat*(L == 16 and i % 4 == 2), name, v)
            if vary and 'snare' in g and len(g['snare']) == 16:
                for i in range(16):
                    if g['snare'][i] == '.' and i % 2 == 1 and r.random() < self.ghosts*.5 and not (last and i > 7): K.kit.hit(self.at(bar+b, i/4), 'snare', r.uniform(.16, .3))
            if last: fill(K, bar+b, last, 4-.25*len(last))
        if crash: K.kit.hit(self.at(bar), crash, 1)

    def newfill(self, n=8):
        q = [f for f in FILLS if f != self.lastfill]; self.lastfill = q[int(self.fills.integers(len(q)))]; return self.lastfill[-n:]


class Both:
    def __init__(self, song, ps): self.song, self.ps = song, ps
    def riff(self, *a, **k): [p.riff(*a, **k) for p in self.ps]; return self
    def ring(self, *ms):
        for p in self.ps: p.ring = ms


class Band:
    """Five people. sec() writes one section of the song for all of them."""
    def __init__(self, s, amps=('hardcore', 'crunch'), wall=('crunch', 'saw'), glevel=-19.4, blevel=-18.6, klevel=-15.5, kit=None, lag=.004, strum=False, wlevel=-22.5, stems=('base', 'drive', 'lead'), llevel=-20.5, lead=None, bass=None, w=.92):
        self.s = s; a, b, c = stems; self.K = s.kit(stem=a, level=klevel, **(lambda k: {**k, 'kick': k['kick']+1.5})({**dict(room=1, kick=0, snare=1.4, t60=.55), **(kit or {})})); self.b = s.bass(blevel-.6, a, **(bass or {})); self.g = s.two('gtr', a, glevel, amps, w=w, lag=lag, strum=strum); self.w = s.two('wall', b, wlevel, wall, w=.6, insts=('black', 'green'), curve='high', lag=.002, strum=True); self.l = s.solo(stem=c, level=llevel, **(lead or {})); self.h = None; self.c = c

    def sec(self, bar, n, g=None, b='low', d=None, w=None, l=None, h=None, f='?', crash='crash', step=.5, vel=1.0, bstep=None, lstep=None, wstep=None, name=None, gv=1.0):
        s = self.s; s.sections.append((name or '', bar, n))
        if g: self.g.riff(bar, g, step, vel*gv, n=n)
        if b in ('low', 'pump') and g: self.b.riff(bar, low(g, b == 'pump'), step, vel, n=n)
        elif b and b not in ('low', 'pump'): self.b.riff(bar, b, bstep or step, vel, n=n)
        if d: s.drums(self.K, bar, n, d, crash, s.newfill() if f == '?' else f)
        elif f and f != '?': fill(self.K, bar+n-1, f, 4-.25*len(f))
        if w: self.w.riff(bar, w, wstep or step, vel, n=n)
        if l: self.l.riff(bar, l, lstep or step, vel, n=n)
        if h:
            if self.h is None: self.h = s.solo('harm', self.c, -23.5, -.35, 'green', seed=7)
            self.h.riff(bar, h, lstep or step, vel, n=n)
        return self

    def hits(self, bar, pat, what='kick crash', step=.25):
        """Everybody stops, the drummer nails the accents."""
        for i, c in enumerate(pat.replace(' ', '')):
            if c != '.': [self.K.kit.hit(self.s.at(bar, i*step), q, 1.05) for q in what.split()]


# ------------------------------------------------------------------ noises guitar players make
def lay(n, evs, song):
    out = np.zeros((n, 2), F); pre = int(PRE*SR)
    for t, y in evs:
        y = two(y)
        for off in ((0, -song.N, song.N) if song.loop else (0,)):
            i = int(round(t*SR))+pre+off; j = max(0, -i); i = max(0, i); a = min(len(y)-j, n-i)
            if a > 0: out[i:i+a] += y[j:j+a]
    return out


def feedback(m, d, seed=0, swell=.8, to=19):
    """A held note tips over into howl."""
    t = tv(d); r = rng(f'fb{seed}{m}'); v = 1+.004*np.sin(TAU*5.0*t+r.uniform(0, 6))*np.clip(t/.7, 0, 1); ph = TAU*np.cumsum(hz(m)*v)/SR; k = np.clip((t-swell*.3)/swell, 0, 1); y = (1-.85*k)*(np.sin(ph)+.5*np.sin(2*ph)+.35*np.sin(3*ph))+k*(.5*np.sin(2*ph)+np.sin(ph*2**(to/12)+.4)); e = np.minimum(1, t/(.4*swell+.02))*np.clip((d-t)/.12, 0, 1); return amp((y*e*.12).astype(F), 'lead', 1.0, 30+seed)


def scr(d, seed=0, up_=False): return amp(scrape(d, seed, up_=up_)*.8, 'hardcore', 1.0, 21+seed)*.8
def fx_track(s, stem, level, evs, name='noises', wet=.12): return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'plate', 1.2, wet, 3))(lay(n, evs, s_)))
def gangs(s, stem, level, evs, name='gang', n=12, t60=1.0, wet=.3): return s.make(name, stem, level, lambda s_, n_, t: (lambda y: y+verb(y, 'room', t60, wet, 7, 200, 6000))(lay(n_, [(s.at(b, q), shout(w, 31*b+int(q*4), n, .5)) for b, q, w in evs], s_)))
def claps(s, stem, level, evs, name='hands'): return s.make(name, stem, level, lambda s_, n_, t: (lambda y: y+verb(y, 'room', .5, .3, 3))(lay(n_, [(s.at(b, q), clap_(b*4+q)) for b, q in evs], s_)))
def reps(bar, n, pat): return [(bar+k, *p) for k in range(n) for p in pat]


# ------------------------------------------------------------------ the wub
@njit(cache=True, fastmath=True)
def _wub(f, fc, res, sr):
    """Two detuned saws and a square through a growling four pole filter. Phases run on, so slides are slides."""
    n = len(f); y = np.empty(n, np.float32); p = q = 0.0; a = b = c = d = 0.0
    for i in range(n):
        dt = f[i]/sr; p = (p+dt) % 1.0; q = (q+dt*1.0065) % 1.0; v = 0.0
        for z in (p, q):
            w = 2*z-1
            if z < dt: k = z/dt; w -= k+k-k*k-1
            elif z > 1-dt: k = (z-1)/dt; w -= k*k+k+k+1
            v += w
        v = v*.55+(.35 if p < .5 else -.35); g = 1-math.exp(-6.28318*min(fc[i], sr*.2)/sr); u = math.tanh(v*1.6-res*d); a += g*(u-a); b += g*(a-b); c += g*(b-c); d += g*(c-d); y[i] = d
    return y


def wub(s, stem, level, notes, name='wub', lo=110, hi=1500, res=1.9, sub=.9, growl=.5, glide=.03, shape=1.4):
    """notes: [(beat, beats, midi, wobbles per beat, from midi or None, strength)]; wobble 0 = one opening per note."""
    def fn(s_, n, t):
        N = s.N; f = np.full(N, 0.0); w = np.zeros(N); a = np.zeros(N); T = np.arange(N)/SR/s.beat; cur = notes[-1][2]
        for bt, l, m, rate, fr, st in sorted(notes):
            i, j = int(bt*s.beat*SR), min(N, int((bt+l)*s.beat*SR)); u = np.arange(j-i)/SR; x = u/(l*s.beat); m0 = fr if fr is not None else cur; f[i:j] = m+(m0-m)*np.exp(-u/(glide if fr is None else .055)); cur = m
            w[i:j] = st*((.5-.5*np.cos(TAU*rate*(T[i:j]-bt)))**shape if rate else np.sin(np.pi*np.clip(x, 0, 1))**.8*(1-.25*x)); a[i:j] = np.minimum(1, u/.006)*np.minimum(1, (u[-1]-u)/.012)*(.55+.45*st)
        ff = np.where(f > 0, hz(f), 40.0); ff, w2, a2 = (np.r_[q, q] for q in (ff, w, a)); fc = lo*(hi/lo)**w2; y = _wub(ff, fc, res, SR)*a2; ph = np.cumsum(ff)/SR; y = np.tanh(y*2.4); sb = np.sin(TAU*ph)*a2*(.75+.25*w2)
        g_ = eq(amp((y*.5).astype(F), 'fuzz', .55, 9), ('hp', 170)); mid_ = eq(y.astype(F), ('hp', 95), ('pk', 420, 3, .8)); top = chorus(mid_*.7+g_*growl, whole(.6, s), 2.2, 8, .5); o = eq(two(sb.astype(F)*sub), ('lp', 140))+top; o = np.tanh(o*1.1)[N:]
        pre = int(PRE*SR); return np.concatenate([o[-pre:] if s.loop else np.zeros((pre, 2), F), o]).astype(F)[:n]
    return s.make(name, stem, level, fn)


# ------------------------------------------------------------------ the desk
_S = None
def _amps(di, p):
    ks = p.amp.split('+'); return sum(amp(di, k, p.gain, p.seed+hash_(p.name)+i, p.cab) for i, k in enumerate(ks))/len(ks)**.8


def _do(i):
    s = _S; p = s.parts[i]; pre = int(PRE*SR); lp = s.L if s.loop else None
    if p.inst == 'kit': p.kit.render(PRE, lp); y = p.kit.mix(**p.mix)
    elif p.fn: y = two(p.fn(s, p.n, np.arange(p.n)/SR-PRE)); y = y if p.pan == 0 else pan(y.mean(1), p.pan)
    else:
        y = _amps(p.pl.render(PRE, lp), p); y = match(y, CURVE[p.curve], p.amount) if getattr(p, 'curve', None) else y
        if p.hp: y = eq(y, ('hp', p.hp))
        y = pan(y, p.pan)
        if getattr(p, 'room', 0): y = y+verb(y, 'room', .32, p.room, 12, 220, 6500)
    if p.fx: y = p.fx(s, y.astype(F), np.arange(p.n)/SR-PRE)
    if s.post: y = s.post(s, p, y)
    l = lufs(y[pre:])[0]; return i, (y*db(p.level-l)).astype(F), l


def desk(s, jobs=None):
    """-> {stem: loop or one-shot}, info. One equalizer for the sum, so every combination of stems keeps its colour."""
    global _S; s.parts = [p for p in s.parts if not (p.pl and not p.pl.notes)]; _S = s; pre = int(PRE*SR); st = {k: np.zeros((s.N+pre, 2), F) for k in s.stemset}; got = []; t0 = time.time(); bt = np.zeros(s.N+pre, F)
    with ProcessPoolExecutor(jobs or JOBS, mp_context=multiprocessing.get_context('fork')) as ex:
        for i, y, l in ex.map(_do, range(len(s.parts))):
            got.append((s.parts[i], y, l))
            if s.parts[i].inst == 'kit': bt += y.mean(1)
    lo_, hi_ = np.abs(eq(bt, ('lp', 140))), np.abs(eq(bt, ('hp', 1200))); e = follow((lo_/(np.quantile(lo_, .98)+1e-6)+.6*hi_/(np.quantile(hi_, .98)+1e-6)).astype(F), 1.5, 70); g = db(-s.duck*np.clip(e*1.1, 0, 1))[:, None].astype(F) if bt.any() else 1
    kd = follow((np.clip(lo_/(np.quantile(lo_, .985)+1e-6)*1.3-.12, 0, 1)).astype(F), 1.0, 60); kg = (1-db(-getattr(s, 'lowcut', 3.5)-getattr(s, 'lowduck', 9.0)*np.clip(kd*1.15, 0, 1)))[:, None].astype(F) if bt.any() else 0
    def under(y): z = eq(y, ('lp', 130)); return (y-z*kg)*g      # below 130 Hz the bass player steps aside while the kick drum speaks
    for p, y, l in got: st[p.stem] += y if p.inst == 'kit' or p.name.startswith(('hands', 'gang')) else under(y)
    for k in st: x = st[k]; st[k] = x*db(-16-lufs(x[pre:])[0]+(s.stemset[k]-max(s.stemset.values()))) if np.abs(x).max() > 1e-6 else x
    cor = np.zeros(9); full = sum(st.values())[pre:].mean(1); solo_ = next(iter(st.values()))[pre:].mean(1)      # the first stem plays alone for a whole lap: meet in the middle
    for _ in range(3): cor = np.clip(cor+.85*(s.tgt-.5*ear.balance(fir(full, CEN, cor))-.5*ear.balance(fir(solo_, CEN, cor))), -8, 8)
    cor -= cor[1:4].mean(); out = {}; seam = {}
    for k, x in st.items():
        if np.abs(x).max() < 1e-6: out[k] = x[pre:]; continue
        n = len(x); x = fir(np.concatenate([x, x[pre:pre+9600] if s.loop else np.zeros((9600, 2), F)]), CEN, cor); x = eq(x, ('hp', 30)); x = x*db(-16-lufs(x[pre:])[0]); x = comp(x, -17, 2.0, 25, 160, 6, 1.5); x = np.tanh(x*1.2)/1.2; c = db(-1.7)
        for _ in range(4): x = limit((x*db(s.stemset[k]-lufs(x[pre:])[0])).astype(F), c, 144, 120)
        x = x[:n]; a, z = x[pre-4800:pre], x[-4800:]; seam[k] = 100*float(np.abs(a-z).max()/(np.abs(z).max()+1e-6)) if s.loop else 0; out[k] = x[pre:].copy()
    if not s.loop:
        t = np.arange(s.N)/SR; tr = min(getattr(s, 'ring', s.bars*4*s.beat), s.L-.1); u = np.clip((t-tr)/(s.L-tr), 0, 1); w = (10**(-1.6*u)*np.cos(u*np.pi/2)**.7).astype(F)[:, None]
        for k in out: out[k] = out[k]*w
    return out, dict(sec=time.time()-t0, eq=cor.round(1).tolist(), seam=seam, silent=[p.name for p, _, l in got if l < -65])


# ------------------------------------------------------------------ the gate
def gate(s, out, info):
    """Prints one block per song and returns its problems: balance, loudness, clipping, seams, bars that repeat, riff shapes."""
    mix = sum(out.values()); bad = []; b = ear.balance(mix)-s.tgt; first = next(iter(out.values())); l, m = lufs(mix); bar = s.N/s.bars if s.loop else 4*s.beat*SR
    print(f'== {s.id}: {s.bpm:g} bpm {s.bars} bars {s.L:.2f} s, {len(s.parts)} parts, {info["sec"]:.0f} s | '+' '.join(f'{k} {lufs(x)[0]:.1f}' for k, x in out.items())+f' | sum {l:.1f} mom {m:.1f} pk {peakdb(mix):.1f}')
    b1 = ear.balance(first)-s.tgt; print('   vs target  '+' '.join(f'{v:+5.1f}' for v in b)+'   first stem '+' '.join(f'{v:+5.1f}' for v in b1)+f'   desk {info["eq"]}')
    if np.abs(b[1:8]).max() > 4: bad.append(f'balance {np.abs(b[1:8]).max():.1f} dB')
    if np.abs(b1[1:8]).max() > 4: bad.append(f'first stem balance {np.abs(b1[1:8]).max():.1f} dB')
    for k, x in out.items():
        if peakdb(x) > -1.2: bad.append(f'{k} peak {peakdb(x):.1f}')
        if info['seam'].get(k, 0) > 3: bad.append(f'{k} seam {info["seam"][k]:.1f}%')
    if info['silent']: bad.append('silent '+str(info['silent']))
    S = []; P = []
    for k in range(s.bars): x = mix[int(k*bar):int((k+1)*bar)].mean(1); n = int(bar)//32*32; e = np.array([(eq(x[:n], *q).reshape(32, -1)**2).mean(1) for q in ((('lp', 200),), (('hp', 250), ('lp', 1200)), (('hp', 2500),))]); S.append(np.log(e+1e-9).ravel()); P.append(x[:n])
    exact = sum(1 for i in range(1, len(P)) if any(len(P[i]) == len(P[j]) and np.abs(P[i]-P[j]).max() < .02 for j in range(max(0, i-8), i))); S = np.array(S); S = S-S.mean(1, keepdims=True); S /= np.linalg.norm(S, axis=1, keepdims=True)+1e-9; C = S @ S.T
    run = mx = 0
    for i in range(1, len(C)): run = run+1 if C[i, i-1] > .985 else 0; mx = max(mx, run)
    var = len({tuple(q) for q in s.riffbars()}) if hasattr(s, 'riffbars') else riffbars(s); print(f'   bars: {exact} exact copies, longest run of near-equal bars {mx+1}, {var} different riff bars; loudness per 4 bars '+' '.join(f'{lufs(mix[int(i*bar):int(min(s.bars, i+4)*bar)])[0]:.0f}' for i in range(0, s.bars, 4))+'; rubs '+(', '.join(rubs(s)[:6]) or 'none'))
    if exact: bad.append(f'{exact} bars repeat exactly')
    if mx > 6: bad.append(f'{mx+1} bars sound the same')
    print('   '+('PROBLEMS '+', '.join(bad) if bad else 'ok')); return bad


def riffbars(s):
    p = next((p for p in s.parts if p.name.startswith('gtr') and p.lead), None)
    if p is None: return 0
    d = {}; [d.setdefault(int(b//4), []).append((round(b % 4, 2), round(l, 2), m, sh)) for b, l, m, sh in p.lead]; return len({tuple(v) for v in d.values()})


def rubs(s, least=1.0):
    """Held melody notes a semitone, a tritone or a major seventh over the root the rhythm guitar (or the bass) holds at that moment."""
    N = {v: k for k, v in NOTE.items() if 'b' not in k or k == 'b'}; roots = sorted((b, b+l, m, p.name == 'bass') for p in s.parts if p.name in ('gtrL', 'bass', 'skank', 'clean') and p.pl for b, l, m, sh in p.lead); out = []
    for p in s.parts:
        if not p.pl or p.name in ('gtrL', 'gtrR', 'bass', 'skank', 'clean', 'wallR'): continue
        for b, l, m, sh in p.lead:
            if l < least or sh in ('t', 'u'): continue
            c = [r for a, e, r, z in roots if a <= b+.26 and e > b+.01] or [r for a, e, r, z in roots if b-2 < a <= b+.26][-1:]
            if c and all((m-r) % 12 in (1, 6, 11) for r in c): out.append(f'{p.name} {int(b//4)}.{b%4+1:g} {N[m%12].upper()}/{N[c[0]%12].upper()}')
    return out


TUNES = {}
def tune(f): TUNES[f.__name__] = f; return f
def save(s, out): MIX.mkdir(exist_ok=True); np.savez(MIX/(s.id+'.npz'), **{k: (np.clip(x, -1, 1)*32767).astype(np.int16) for k, x in out.items()}); (MIX/(s.id+'.json')).write_text(json.dumps(dict(bpm=s.bpm, bars=s.bars, loop=s.loop, sections=s.sections)))


def ogg(path, x, q):
    """New file, then a rename: the test copies share these files by hard link and must not change under a running game."""
    t = Path(str(path)+'.new.ogg'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), '-flags:a', '+bitexact', '-fflags', '+bitexact', '-f', 'ogg', str(t)], input=x.astype('<f4').tobytes(), check=True); os.replace(t, path)


import os
OLD = LANE/'old'
def backup(path):
    p = Path(path); d = OLD/p.relative_to(SA) if p.is_relative_to(SA) else OLD/p.name
    if p.exists() and not d.exists(): d.parent.mkdir(parents=True, exist_ok=True); import shutil; shutil.copy2(p, d)


QUALITY = dict(base=3.6, drive=2.7, lead=2.7)      # 45 MB for all race songs together
def install_race(s, out, q=QUALITY):
    d = SA/'Soundscape/Encore'/s.id
    for k, x in out.items(): assert len(x) == s.N; f = d/(k+'.ogg'); backup(f); ogg(f, x, q[k])
    j = json.loads((d/'song.json').read_text()); assert (j['bpm'], j['bars'], j['samples']) == (s.bpm, s.bars, s.N), (j, s.N)
