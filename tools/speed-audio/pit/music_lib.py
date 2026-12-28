"""THE PIT soundtrack: what the 0.3.0 arranger (../v030, used as it is) does not have.
Cues with a `hot` layer, one-shots that ring out, percussion made of junk, kitchen and machines, synthesis for floor 3, linked mastering.

A cue is written like a v030 song. Stems are 'base' and 'hot' (or the four stems of the stolen song). Loops are rendered with 6 s of their own end
in front, so the seam cannot be heard. One-shots (loop=False) start from silence; `bars` is their musical length, the file goes on until the tail is gone."""
import sys, os, time, json, re, subprocess, hashlib, math, multiprocessing, functools
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'v030'))
import band30 as B30, songlib as SL
from songlib import *
from songlib import _aah
from band30 import _read
from numba import njit
LANE = Path('/home/you/ashfall/campaign/speed/pit/audio/music'); OUT = SA/'Pit/Music'; MIX = LANE/'cache/mix'
_old = B30.smp.__wrapped__; _oldcache = B30.CACHE


@functools.lru_cache(maxsize=3000)
def smp(rel):
    """As in band30, but new decoded files go to this lane's cache."""
    n = hashlib.sha1(rel.encode()).hexdigest()[:20]+'.npy'
    if (_oldcache/'pcm'/n).exists(): return np.load(_oldcache/'pcm'/n)
    B30.CACHE = LANE/'cache'
    try: return _old(rel)
    finally: B30.CACHE = _oldcache
B30.smp = SL.smp = smp

CUES = {}
def cue(floor, **meta):
    def d(f): CUES[f'{floor}/{meta.get("name", f.__name__)}'] = (f, meta); return f
    return d


class Cue(Song):
    def __init__(self, bpm, bars, lufs=-13.0, hot=False, loop=True, tail=0.0, title='', stems=None, id='cue'):
        super().__init__(id, title, bpm, bars); self.loop, self.lufs, self.hot, self.tail = loop, lufs, hot, tail
        self.stemset = stems or (['base', 'hot'] if hot else ['base'])
        if not loop: self.N = int(round((bars*4*self.beat+tail)*SR)); self.L = self.N/SR

    def perc(self, name, stem='base', level=-17, drive=1.3, room=-12, t60=.5, rk='room', feel=.003, lp=13000, hp=None, pk=()):
        """A percussion player: beat() and fill() work on it as on the drum kit."""
        hp, pk = (hp or 150, pk or (('pk', 290, -5, .7), ('hs', 3000, 2))) if stem == 'hot' else (hp or 38, pk)      # the hot layer brings urgency, not more mud
        p = Part(self, name, stem, 'fn', level); p.kit = Junk(f'{self.id}/{name}', feel); p.fn = lambda s, n, t: p.kit.render(s, n, drive, room, t60, rk, lp, hp, pk); self.parts.append(p); return p


def lay(n, evs, song):
    """Sum [(seconds, sound)] into pre-roll + cue; loops also get what rings over the seam."""
    out = np.zeros((n, 2), F); pre = int(PRE*SR)
    for t, y in evs:
        y = two(y)
        for off in ((0, -song.N, song.N) if song.loop else (0,)):
            i = int(round(t*SR))+pre+off; j = max(0, -i); i = max(0, i); a = min(len(y)-j, n-i)
            if a > 0: out[i:i+a] += y[j:j+a]
    return out


def sheet_tile(song, n, x):
    pre = int(PRE*SR); return np.concatenate([x[-pre:] if song.loop else np.zeros_like(x[:1]).repeat(pre, 0), x])[:n]


# ------------------------------------------------------------------ things to hit
def modal(freqs, amps, dec, d, r, bend=0.0):
    t = tv(d); y = np.zeros(len(t)); b = t+bend*(1-np.exp(-t/.02))*.02
    for f, a, q in zip(freqs, amps, dec):
        if f < 19000: y += a*np.sin(TAU*f*b+r.uniform(0, 6.28))*np.exp(-t/q)
    return y


def nz(r, d, lo, hi, tau, o=2):
    y = sig.sosfilt(sig.butter(o, [lo, min(hi, 22000)], 'bandpass', fs=SR, output='sos'), r.normal(size=int(d*SR))); return y/y.std()*np.exp(-tv(d)[:len(y)]/tau)


def raw(rel, rate=1.0, d=1.0, hp=None):
    x = smp(rel); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(np.abs(x) > .1*np.abs(x).max())); x = np.ascontiguousarray(x[max(0, on-20):]).astype(F); L = int(min(d*SR, (len(x)-8)/rate)); q = np.zeros(L, F); _read(x, np.arange(L)*rate, q)
    q *= np.minimum(1, (L-np.arange(L))/(.3*L)); q = eq(q, ('hp', hp)) if hp else q; return norm(q)


def mixdown(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y


IDI, KITS = 'vcsl_metal/Idiophones/Struck Idiophones/', 'rusty/Samples/'
def vc(sub, r, pat=''): fs = [f for f in listing(IDI+sub) if pat in f]; return fs[int(r.integers(len(fs)))]
def ks(folder, stem, r): fs = [f for f in listing(KITS+folder) if stem in f]; return fs[int(r.integers(len(fs)))]


def thing(name, r):
    """One hit, mono, peak near 1. Mostly a recorded piece of metal or wood bent far from what it was, over resonances of the thing itself."""
    U = r.uniform
    # ---- floor 1: the junkyard
    if name == 'stomp':                                     # five boots on a wooden loading dock
        y = np.zeros(int(.5*SR))
        for k in range(5):
            i = int(abs(r.normal(0, .009))*SR)*(k > 0); f = U(50, 62); t = tv(.4); s = np.sin(TAU*(f*t+U(60, 90)*.022*(1-np.exp(-t/.022))))*np.exp(-t/.042)*1.3+modal([U(150, 210), U(300, 380), U(560, 700)], [.5, .35, .2], [.05, .03, .02], .4, r)+.16*nz(r, .4, 300, 3200, .012); y[i:i+len(s)] += s*U(.6, 1)
        return norm(np.tanh(y*.8))
    if name == 'barrel':                                    # an oil drum, hit in the middle of the lid
        f = U(.95, 1.05)*np.array([71, 96, 143, 201, 262, 344, 431, 566, 742, 961, 1310, 1720]); y = modal(f, [.6, .8, .9, .8, .7, .6, .5, .4, .3, .22, .15, .1], [.05, .16, .17, .15, .13, .12, .1, .08, .07, .06, .05, .04], .7, r, 1.2)
        return norm(mixdown(np.tanh(y*.7), .55*raw(ks('tom_22/mallet/cl', '_vl5', r), 1.25, .5), .25*nz(r, .3, 900, 6000, .012)))
    if name == 'barrelhi':
        f = U(.93, 1.07)*np.array([128, 187, 243, 331, 455, 602, 790, 1040, 1420, 1980]); y = modal(f, [1, .9, .8, .6, .5, .4, .3, .25, .2, .15], [.05, .07, .08, .07, .06, .06, .05, .04, .03, .03], .4, r, 1)
        return norm(mixdown(np.tanh(y*.8), 1.0*raw(ks('tom_14/center/cl', '_vl5', r), 1.1, .3), .45*nz(r, .25, 900, 7000, .016)))
    if name == 'dumpster':                                  # the big one: falls shut
        f = U(.99, 1.01)*np.array([41, 58, 83, 117, 158, 214, 289, 377, 512, 690, 930]); y = modal(f, [1, 1, .9, .7, .6, .5, .4, .3, .22, .15, .1], [.7, .8, .65, .5, .42, .35, .28, .22, .16, .12, .08], 1.8, r, 1.4)
        return norm(mixdown(np.tanh(y*.9), .5*raw(ks('china_18/cn/cl', '_vl5', r), .42, 1.2, 150), .5*nz(r, .5, 200, 4000, .035)))
    if name in ('lid', 'lidhard'):                          # bin lid: a short, ugly crash
        h = name == 'lidhard'; f = U(.97, 1.03)*np.array([233, 391, 548, 702, 861, 1130, 1475, 1890, 2430, 3120, 4050]); y = modal(f, [.5, .8, .9, .8, .8, .7, .6, .5, .4, .35, .3], [.10, .13, .13, .12, .11, .1, .09, .08, .06, .05, .04], .8, r)
        return norm(mixdown(.55*np.tanh(y*.6), (1.0 if h else .75)*raw(ks('stack_3_layer/ed/cl', '_vl6' if h else '_vl4', r), U(.60, .66), .7, 180), .45*raw(ks('china_18/cn/cl', '_vl4', r), U(.7, .76), .9 if h else .35, 250), .35*nz(r, .3, 700, 7000, .02)))
    if name == 'pan1' : return norm(modal(U(.99, 1.01)*np.array([416, 655, 1010, 1240, 1690, 2380, 3300]), [1, .8, .7, .4, .4, .3, .2], [.07, .07, .06, .05, .04, .03, .02], .5, r)+.5*nz(r, .5, 1000, 8000, .012))
    if name == 'anvil': return norm(mixdown(raw(vc('Anvil', r), U(.66, .98), .22), .7*nz(r, .1, 700, 6000, .014)))
    if name == 'brake': return norm(mixdown(raw(vc('Brake Drum', r, 'Hammer'), U(.6, .86), .3), .3*nz(r, .1, 500, 5000, .012)))
    if name == 'brakehi': return raw(vc('Brake Drum', r, 'Susp'), U(.75, 1.1), .22)
    if name == 'cow': return raw(vc('Cowbells', r, 'Cowbell2_Muted'), .78, .25)
    if name == 'ratchet': return raw(vc('Ratchet', r, 'Fast'), .8, .55)
    if name == 'clap': return norm(clap_(int(r.integers(1e6)), 5).mean(1))
    if name in ('chain', 'chains'):                         # a handful of links dropped on concrete
        n, L = (26, .16) if name == 'chain' else (110, .8); y = np.zeros(int((L+.1)*SR))
        for k in range(n):
            i = int(min(L, r.exponential(L*.3))*SR) if name == 'chain' else int(U(0, L)*SR); q = modal(U(1900, 7600, 4), U(.3, 1, 4), U(.004, .016, 4), .05, r)*U(.2, 1); m = min(len(q), len(y)-i); y[i:i+m] += q[:m]
        return norm(y+.06*nz(r, len(y)/SR, 2500, 9000, L*.4)*np.abs(y).max())
    if name == 'caps':                                      # bottle caps in a tin
        y = np.zeros(int(.12*SR))
        for k in range(16): i = int(min(.07, r.exponential(.014))*SR); q = nz(r, .02, 3500, 11000, .004)*U(.2, 1); m = min(len(q), len(y)-i); y[i:i+m] += q[:m]
        return norm(y)
    if name == 'broom': d = .24; y = nz(r, d, 1600, 7000, 9); return norm(y*np.sin(np.pi*tv(d)/d)**2)*.8
    if name == 'spring': k = np.zeros(int(1.1*SR)); k[:240] = r.normal(size=240)*np.hanning(240); y = sig.oaconvolve(k, spring_ir(int(r.integers(4)), 1.3)[:, 0])[:len(k)]; return norm(y*np.exp(-tv(1.1)/.35)+.3*np.max(np.abs(y))*modal(U(300, 900, 5), [.5]*5, U(.05, .2, 5), 1.1, r))
    if name == 'gong': return norm(raw(IDI+'Gong 1/gong_ff.wav' if IDI+'Gong 1/gong_ff.wav' in listing(IDI+'Gong 1') else vc('Gong 1', r, '_f'), .62, 3.6))
    if name == 'crashbin':                                  # everything off the shelf
        y = np.zeros(int(1.6*SR))
        for k in range(14): i = int(min(1.0, r.exponential(.22))*SR)*(k > 0); q = thing(['lid', 'pan1', 'barrelhi', 'brakehi', 'chain', 'anvil'][int(r.integers(6))], r)*U(.25, .8)*(1.6 if k == 0 else 1); m = min(len(q), len(y)-i); y[i:i+m] += q[:m]
        return norm(np.tanh(y))
    # ---- floor 2: the kitchen
    if name in ('pan', 'panhi', 'pot'):
        f0, s = {'pan': (388, 1), 'panhi': (640, .8), 'pot': (196, 1.7)}[name]; y = modal(U(.87, 1.15)*f0*U(.94, 1.06, 8)*np.array([1, 1.53, 2.24, 2.71, 3.62, 4.85, 6.3, 8.1]), [1, .9, .7, .6, .5, .35, .25, .2], s*np.array([.045, .055, .05, .045, .04, .03, .025, .02]), .9, r)
        return norm(mixdown(np.tanh(y*.7), .5*raw(vc('Brake Drum', r, 'Hammer'), f0/420*U(.85, 1.15), .2), .7*nz(r, .15, 1200, 9000, .014)))
    if name == 'spoon':
        y = np.zeros(int(.12*SR))
        for i, g in ((0, .7), (int(U(.016, .024)*SR), 1)): q = modal(U(.96, 1.04)*np.array([1850, 2900, 4300, 6700]), [.8, 1, .6, .4], [.012, .016, .01, .006], .09, r)*g; y[i:i+len(q)] += q
        return norm(y)
    if name == 'chop': return norm(modal(U(.96, 1.04)*np.array([310, 540, 1080, 1650]), [1, .8, .5, .3], [.03, .024, .014, .01], .15, r)+.4*nz(r, .15, 1500, 9000, .006))
    if name == 'knife': y = nz(r, .4, 3000, 9000, .09)*.25+modal(U(.97, 1.03)*np.array([2620, 3710, 4890, 6240, 7900]), [.4, .6, .6, .5, .4], [.12, .1, .09, .07, .05], .4, r)*np.minimum(1, tv(.4)/.02); return norm(y)
    if name == 'plates':
        y = np.zeros(int(1.3*SR))
        for k in range(46): i = int(min(1.0, r.exponential(.17))*SR)*(k > 2); f = U(900, 3400); q = modal(f*np.array([1, 2.32, 4.25]), [1, .6, .4], [U(.01, .05), .02, .01], .14, r)*U(.2, 1)+nz(r, .14, 2000, 10000, .008)*.12; m = min(len(q), len(y)-i); y[i:i+m] += q[:m]
        return norm(np.tanh(y*.7))
    if name == 'taiko':                                     # big stick drum for the blade corridor
        t = tv(.8); f = U(.99, 1.01); y = .8*np.sin(TAU*f*(74*t+1.9*(1-np.exp(-t/.03))))*np.exp(-t/.10)+modal(f*np.array([118, 163, 209, 262, 351, 480]), [.7, .6, .5, .4, .3, .2], [.08, .07, .06, .05, .035, .025], .8, r); return norm(mixdown(np.tanh(y*1.3), .6*raw(ks('tom_18/center/cl', '_vl8', r), 1.1, .4, 90), .75*nz(r, .1, 700, 6000, .014)))
    if name == 'taikorim': return norm(mixdown(modal(U(.8, 1.2)*np.array([420, 690, 1240, 2100]), [1, .8, .5, .3], [.04, .03, .02, .01], .2, r), .4*raw(ks('snare_14/sidestick/top', '_vl4', r), .8, .2)))
    # ---- floor 3: the machines
    if name == 'ikick': t = tv(.42); y = np.sin(TAU*(50*t+3.1*(1-np.exp(-t/.018))))*np.exp(-t/.10); y = np.tanh(y*2.6)*np.exp(-t/.16); return norm(mixdown(y, .35*nz(r, .03, 1200, 9000, .004), .45*raw(ks('kick_24/kick/kick', '_vl14', r), 1.0, .3)))
    if name == 'isnare': return norm(np.tanh(1.5*mixdown(raw(ks('snare_14/rimshot/top', '_vl6', r), .82, .28), .5*nz(r, .24, 500, 9000, .07), .35*raw(vc('Brake Drum', r, 'Hammer'), .6, .3))))
    if name == 'press':                                     # a hydraulic press: thud, metal, gate slams
        y = mixdown(thing('dumpster', r)[:int(.34*SR)], .5*thing('anvil', r), .4*nz(r, .34, 200, 5000, .2)); e = np.minimum(1, (len(y)-np.arange(len(y)))/900); return norm(np.tanh(y*1.6)*e)
    if name == 'steam': d = .5; t = tv(d); return norm(nz(r, d, 2500, 14000, 9)*np.minimum(1, t/.01)*np.exp(-t/.16))*.7
    if name == 'relay': return norm(modal(U(.98, 1.02)*np.array([1400, 2600, 5200]), [1, .8, .6], [.004, .005, .003], .05, r)+.5*nz(r, .05, 2000, 12000, .003))
    if name in ('tick', 'tock'): f = 1.0 if name == 'tick' else .74; return norm(modal(f*np.array([1180, 2330, 3510, 5200]), [1, .8, .5, .3], [.016, .012, .008, .005], .14, r)+.35*nz(r, .14, 1500, 9000, .003))
    if name == 'ihat': return norm(nz(r, .09, 6500, 16000, .018))
    if name == 'iopen': return norm(nz(r, .3, 5200, 15000, .09))
    if name == 'zap': d = .13; t = tv(d); y = np.sin(TAU*(U(300, 500)*t+U(18, 30)*(1-np.exp(-t/.012))))*np.exp(-t/.035)+.4*nz(r, d, 800, 8000, .02); return norm(np.tanh(y*2))
    raise ValueError(name)


@functools.lru_cache(maxsize=None)
def takes(name): return [thing(name, rng(f'pit {name} {k}')).astype(F) for k in range(8 if name not in ('dumpster', 'gong', 'crashbin', 'plates') else 3)]


#          pan, gain
WHERE = dict(stomp=(0, 1.15), barrel=(-.15, .85), barrelhi=(.3, .7), dumpster=(0, 1.1), lid=(.12, .8), lidhard=(-.1, .95), anvil=(.45, .45), brake=(-.45, .5), brakehi=(.5, .35), cow=(-.4, .35), ratchet=(.6, .4), clap=(0, .55), chain=(-.55, .26), chains=(.5, .3), caps=(.5, .2), broom=(-.5, .35), spring=(.35, .5), gong=(0, .8), crashbin=(0, 1), pan1=(.4, .4),
             pan=(-.45, .42), panhi=(.45, .36), pot=(.2, .5), spoon=(.6, .34), chop=(-.6, .45), knife=(.65, .3), plates=(0, .7), taiko=(0, 1.1), taikorim=(.35, .5), ikick=(0, 1.15), isnare=(0, .8), press=(0, .95), steam=(.5, .28), relay=(-.6, .3), tick=(0, .7), tock=(0, .7), ihat=(.25, .18), iopen=(.3, .3), zap=(-.4, .4))
class Junk:
    def __init__(self, seed, feel): self.r, self.feel, self.ev, self.rr = rng(f'junk {seed}'), feel, [], {}
    def hit(self, t, name, vel=1.0, pan=None, tight=False, ring=None):
        k = self.rr.get(name, 0); self.rr[name] = k+1; self.ev.append((t+(0 if tight else float(self.r.normal(0, self.feel))), name, float(min(vel, 1.1)*(1 if tight else self.r.uniform(.92, 1.05))), pan, k))
    def render(self, song, n, drive, room, t60, rk, lp, hp, pk):
        evs = []
        for t, name, v, p, k in self.ev:
            y = takes(name)[k % len(takes(name))]; q, g = WHERE[name]; q = q if p is None else p; y = y*g*v**1.3; y = eq(y, ('hs', 2500, -9*(1-min(1, v)))) if v < .8 else y; evs.append((t, y[:, None]*np.array([math.sqrt((1-q)/2), math.sqrt((1+q)/2)], F)*1.41))
        y = lay(n, evs, song); y = eq(y, ('hp', hp), ('pk', 75, 2.5, .8), ('pk', 380, -3, .8), ('pk', 3200, 3, .7), ('lp', lp), *pk); y = comp(y, -15, 2.5, 12, 70, 5, 3); w = verb(y, rk, t60, 1, 11, 210, 7500)
        y = y+np.tanh(comp(w, -30, 6, 3, 110, 4, 12)*1.2)*db(room); y = np.tanh(y*drive)/drive; par = comp(eq(y, ('hp', 170)), -30, 10, 1.5, 85, 4, 12); return (y*.85+np.tanh(par)*.25).astype(F)


# ------------------------------------------------------------------ pitched machines
@njit(cache=True, fastmath=True)
def _saw(f, sr, pw, seed, rst=np.zeros(1, np.uint8)):
    """Band-limited (polyblep) saw, or pulse if pw > 0. f in Hz per sample; f <= 0 is silence; rst marks note starts, where the phase starts again."""
    y = np.empty(len(f), np.float32); p = seed % 1.0
    for i in range(len(f)):
        d = f[i]/sr
        if i < len(rst) and rst[i]: p = seed % 1.0
        if d <= 0: y[i] = 0; continue
        def_ = 0.0; p += d
        if p >= 1: p -= 1
        v = 2*p-1
        if p < d: q = p/d; v -= q+q-q*q-1
        elif p > 1-d: q = (p-1)/d; v -= q*q+q+q+1
        if pw > 0:
            p2 = p+pw
            if p2 >= 1: p2 -= 1
            w = 2*p2-1
            if p2 < d: q = p2/d; w -= q+q-q*q-1
            elif p2 > 1-d: q = (p2-1)/d; w -= q*q+q+q+1
            v = v-w
        y[i] = v
    return y


@njit(cache=True, fastmath=True)
def _ladder(x, fc, res, sr):
    """Four one-pole stages with a clipping feedback path: growls when pushed."""
    y = np.empty_like(x); a = b = c = d = 0.0
    for i in range(len(x)):
        g = 1-math.exp(-6.28318*min(fc[i], sr*.22)/sr); u = math.tanh(x[i]-res*d); a += g*(u-a); b += g*(a-b); c += g*(b-c); d += g*(c-d); y[i] = d
    return y


def seqbass(song, n, notes, cut=(300, 2600), dec=.12, res=2.2, sub=.5, drive=3.0, pw=0.0, kind='bass', gain=1.0, glide=0.0):
    """notes: [(beat from bar 0, beats, midi, accent 0..1)]. Saw through a growling filter, then a real amplifier."""
    pre = int(PRE*SR); f = np.zeros(n); e = np.zeros(n); a = np.zeros(n); rs = np.zeros(n, np.uint8); ph = np.zeros(n)
    for b, l, m, ac in sorted(notes):
        for off in ((-song.L, 0, song.L) if song.loop else (0,)):
            i = int((b*song.beat+off)*SR)+pre; j = i+int(l*song.beat*SR); i0, j = max(0, i), min(n, j)
            if j <= i0: continue
            u = np.arange(i0-i, j-i)/SR; rs[i0:j] = 0; rs[i0] = 1; ph[i0:j] = TAU*hz(m)*u; f[i0:j] = hz(m); e[i0:j] = (.35+.65*ac)*np.exp(-u/dec); a[i0:j] = np.minimum(1, u/.002)*np.minimum(1, (j-i-u*SR)/(.006*SR))*(.7+.3*ac)
    x = _saw(f, SR, pw, .1, rs)+.7*_saw(f*1.006, SR, pw, .6, rs); fc = cut[0]+(cut[1]-cut[0])*e; y = _ladder((x*.9).astype(F), fc.astype(F), res, SR)*(a+.0); y = np.tanh(y*drive); s = np.sin(ph)*a*sub
    y = amp((y*.45+s*.35).astype(F), kind, gain, 5) if kind else y; return y.astype(F)


def supersaw(ms, d, det=.09, lp=7000, seed=0, a=.004, rel=.03):
    r = rng(f'ss{ms}{seed}'); n = int((d+rel)*SR); t = np.arange(n)/SR; y = np.zeros((n, 2), F)
    for m in ms:
        for k in range(5): q = _saw(np.full(n, hz(m+det*(k-2)/2+r.normal(0, .01))), SR, 0.0, float(r.uniform())); p = (k-2)/2*.8; y += q[:, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)
    e = np.minimum(1, t/a)*np.clip((d+rel-t)/rel, 0, 1); return (eq(y/len(ms)**.7*.25, ('hp', 140), ('lp', lp))*e[:, None]).astype(F)


VOW = {'a': [(730, 1), (1090, .6), (2440, .3)], 'o': [(500, 1), (820, .6), (2500, .12)], 'u': [(320, 1), (760, .3), (2300, .06)], 'e': [(480, 1), (1850, .55), (2550, .4)], 'i': [(290, .9), (2280, .5), (3000, .4)]}
S16 = {'r': 0, 'o': 12, 'f': 7, 'b': 1, 's': 10, 't': 3, 'u': 5, 'l': -2, 'd': 6}
def seq16(bar, root, pat, bars=1):
    """16 letters per bar -> notes for seqbass: r root, o octave, f fifth, b flat second, s seventh, t third, u fourth, l tone below, d tritone; capital = accent, - = hold, . = rest."""
    out = []; p = pat.replace(' ', ''); root = midi(root)
    for k in range(bars):
        for i, c in enumerate(p):
            if c in '.-': continue
            L = 1
            while i+L < len(p) and p[i+L] == '-': L += 1
            out.append(((bar+k)*4+i*4/len(p)*(len(p)/16), L*.25*.9, root+S16[c.lower()], 1.0 if c.isupper() else .55))
    return out


def robot(ms, vowels, d, seed=0, breath=.10):
    """A choir that is a machine: buzzing pulse chords through moving mouth shapes, then a horn speaker. vowels: string spread over the note."""
    r = rng(f'robot{seed}'); n = int((d+.08)*SR); t = np.arange(n)/SR; x = np.zeros(n, F)
    for m in ms: x += _saw(np.full(n, hz(m)), SR, .22, float(r.uniform()))+_saw(np.full(n, hz(m-.07)), SR, 0.0, float(r.uniform()))
    x = x/len(ms)+breath*r.normal(size=n).astype(F); out = np.zeros(n); u = np.clip(t/d, 0, 1)*(len(vowels)-1) if len(vowels) > 1 else np.zeros(n)
    for k, v in enumerate(vowels):
        w = np.clip(1-np.abs(u-k), 0, 1); z = sum(g*sig.sosfilt(biquad('bp', f, 0, 6.0), x) for f, g in VOW[v]); out += z*w
    e = np.minimum(1, t/.015)*np.clip((d+.08-t)/.08, 0, 1); y = np.tanh(out*e*2.4); return eq(y.astype(F), ('hp', 180), ('pk', 1700, 4, .8), ('lp', 5200))*.5


def noiseseq(song, n, steps, seed=0, lo=700, hi=6000, q=3.0, tau=.05, bars=None):
    """Sequenced noise: 16th steps of hiss through a filter whose pitch is drawn per step. steps: string per bar(s), digits 1-9 = pitch, . = rest."""
    s = steps.replace(' ', '').replace('|', ''); d = song.beat/4; ev = []; tot = int(song.bars*16); r = rng(f'ns{seed}')
    for i in range(tot):
        c = s[i % len(s)]
        if c == '.' or (bars is not None and i//16 not in bars): continue
        f = lo*(hi/lo)**((int(c)-1)/8); L = int(min(.3, tau*5)*SR); y = sig.sosfilt(biquad('bp', f, 0, q), r.normal(size=L)); y = np.tanh(y/y.std()*.7)*np.exp(-np.arange(L)/SR/tau); ev.append((i*d, pan(y.astype(F), .5*math.sin(i*2.4))))
    return lay(n, ev, song)


def organ(song, name, stem, level, score, pan=0.0, gain=1.0, amp_='crunch', hp=130, fx=None, vib=.005, tone=(1, .75, .4, .5, 0, .28, 0, .22), slap=.5, gate=.92):
    """A cheap transistor organ on one amplifier. score: [(bar, riff text, step, semitones)]; chord letters as for the guitar."""
    def fn(s, n, t_):
        ev = []; cache = {}
        for bar, text, step, tr in score:
            toks = [t for t in text.split() if t != '|']; i = 0
            while i < len(toks):
                j = i+1
                while j < len(toks) and toks[j] == '-': j += 1
                if toks[i] not in '.-':
                    m = TOK.match(toks[i]); assert m, toks[i]; root = midi(m[1]+m[2])+tr; ms = tuple(root+q for q in SHAPE[m[3]]); d = (j-i)*step*s.beat*gate; k = (ms, round(d, 4))
                    if k not in cache:
                        t = tv(d+.02); y = np.zeros(len(t)); v = 1+vib*np.sin(TAU*6.6*t)*np.minimum(1, t/.12)
                        for q in ms:
                            f = hz(q); ph = TAU*np.cumsum(f*v)/SR
                            for h, a in enumerate(tone, 1): y += a*np.sin(h*ph)/(1+(f*h/5200)**4) if a else 0
                        y *= (1+slap*np.exp(-t/.05))/len(ms)**.75; y[:140] += .25*rng('click').normal(size=140)*np.hanning(140); cache[k] = (y*np.minimum(1, t/.003)*np.clip((d+.015-t)/.015, 0, 1)*.20).astype(F)
                    ev.append((s.at(bar, i*step), cache[k]*(1.25 if '!' in m[4] else .7 if ',' in m[4] else 1)))
                i = j
        y = amp(lay(n, ev, s)[:, 0].copy(), amp_, gain, 20); return two(eq(y, ('hp', hp)))
    p = song.make(name, stem, level, fn, pan); p.fx = fx; return p


def pick2(text):
    """8th note text -> 16ths, every note picked twice (the surf hand)."""
    out = []; last = '.'
    for t in text.split():
        if t == '|': out.append(t); continue
        last = t if t != '-' else last; out += [last, last.replace('!', '')]
    return ' '.join(out)


def musicbox(m, r, broken=0.0):
    """A bent steel tooth: thin, dull, out of tune, with the click of the pin and the rattle of the case."""
    d = 1.4; f = hz(m+r.normal(0, .10+.35*broken)); t = tv(d); w = 1+.004*np.sin(TAU*r.uniform(4, 7)*t+r.uniform(0, 6)); y = np.sin(TAU*np.cumsum(f*w)/SR)*np.exp(-t/.33)+.35*np.sin(TAU*f*6.1*t)*np.exp(-t/.03)+.3*np.sin(TAU*f*2.01*t)*np.exp(-t/.12)+.5*np.sin(TAU*f*1.043*t)*np.exp(-t/.2)*broken
    return (y+.25*nz(r, d, 900, 4000, .005)+.12*nz(r, d, 200, 900, .03)).astype(F)*.5


def sing(ms, d, seed=0, size=6, att=.035, drive=1.6, scoop=1.2):
    """A gang holding a note: recorded aahs, some sung from the chest an octave down, a little late, a little out, pushed into the desk."""
    r = rng(f'sing{seed}{ms}'); n = int((d+.12)*SR); y = np.zeros((n, 2), F); tab = _aah()
    for m in ms:
        for k in range(size):
            t_ = m-12*(k % 3 != 0); base = min(tab, key=lambda q: abs(tab[q]-t_-r.choice([1, 3, 5]))); x = smp(base); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(np.abs(x) > .25*np.abs(x).max())); i = int(abs(r.normal(0, .012))*SR); L = n-i; u = np.arange(L)/SR
            semi = t_-tab[base]+r.normal(0, .09)-scoop*np.exp(-u/.03)*r.uniform(.5, 1.2)+.16*np.sin(TAU*r.uniform(4.8, 5.8)*u+r.uniform(0, 6))*np.clip((u-.25)/.2, 0, 1); pos = on+np.cumsum(2**(semi/12)); q = np.zeros(L, F); _read(np.ascontiguousarray(x).astype(F), pos, q); q = norm(q)*np.minimum(1, u/att)*np.clip((d+.06-u)/.06, 0, 1); p = r.uniform(-.85, .85); y[i:] += q[:, None].astype(F)*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)*r.uniform(.6, 1)
    y = y/(size*len(ms))**.5; return np.tanh(eq(y, ('hp', 160), ('pk', 1300, 5, .8), ('pk', 2800, 4, 1))*drive).astype(F)*.6


GANG = [('am_michael', -2.5), ('am_fenrir', -1), ('am_puck', 1), ('bm_george', -3), ('af_sky', 0), ('am_adam', -4), ('af_jessica', 1.5), ('am_echo', 2)]
WORDS = {'take': 'Take!', 'it': 'It!', 'back': 'Back!'}
def speech():
    """Speaks the three words once with eight stock voices (Kokoro-82M, Apache-2.0, local), kept in the lane cache."""
    d = LANE/'cache/gang'; d.mkdir(parents=True, exist_ok=True)
    if len(list(d.glob('*.npy'))) == len(GANG)*len(WORDS): return
    from kokoro_onnx import Kokoro
    m = Path('/home/you/Documents/lens_design/competition_pitch_xtech_20261030/opus_motion_revision/voice_models'); k = Kokoro(str(m/'kokoro-v1.0.onnx'), str(m/'voices-v1.0.bin'))
    for v, _ in GANG:
        for w, t in WORDS.items(): x, sr = k.create(t, voice=v, speed=.9, lang='en-us'); g = math.gcd(SR, sr); np.save(d/f'{v}_{w}.npy', sig.resample_poly(x, SR//g, sr//g).astype(F))


@functools.lru_cache(maxsize=None)
def gang(word, seed=0, d=.5, up=2.0):
    """TAKE! IT! BACK! Eight people and a room, the vowel on the beat."""
    r = rng(f'gang{word}{seed}'); L = int((d+.2)*SR); y = np.zeros((L, 2), F); pre = int(.05*SR)
    for j in range(2):
        for v, semi in GANG:
            x = np.load(LANE/f'cache/gang/{v}_{word}.npy'); e = np.convolve(np.abs(x), np.ones(240)/240, 'same'); on = int(np.argmax(e > .30*e.max())); x = x[max(0, on-pre):]; f = 2**((semi+up+r.normal(0, .6))/12); n = int(min(len(x)/f-8, L)); u = np.arange(n)/SR; q = np.zeros(n, F); _read(np.ascontiguousarray(x), np.cumsum(f*(1+.05*np.exp(-u/.08)-.05*u)), q)
            q = norm(q)*np.clip((d+.1-u)/.08, 0, 1); i = int(abs(r.normal(0, .010))*SR); a = min(n, L-i); p = r.uniform(-.9, .9); y[i:i+a] += q[:a, None].astype(F)*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)*r.uniform(.6, 1)
    return np.tanh(eq(norm(y), ('hp', 190), ('pk', 1600, 5, .8), ('hs', 4500, 3), ('lp', 9000))*2.6).astype(F)*.6
GANGPRE = .045


def feedback(song, m, d, seed=0, swell=.6):
    """A held note tipping over into howl: string, then the octave and the fifth above it take over."""
    t = tv(d); r = rng(f'fb{seed}'); v = 1+.0035*np.sin(TAU*5.1*t+r.uniform(0, 6))*np.clip(t/.6, 0, 1); ph = TAU*np.cumsum(hz(m)*v)/SR; k = np.clip((t-swell*.4)/swell, 0, 1); y = (1-.8*k)*(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))+k*(np.sin(2*ph)*.7+.9*np.sin(3*ph+.4)); e = np.minimum(1, t/(.35*swell+.02))*np.clip((d-t)/.25, 0, 1); return amp((y*e*.12).astype(F), 'lead', 1.0, 30+seed)


def hum(song, n, seed=0, f=50, rate=1):
    t = np.arange(song.N)/SR; k = round(f*song.L)/song.L; y = sum(a*np.sin(TAU*k*h*t+h) for h, a in ((1, .5), (2, 1), (3, .5), (4, .35), (6, .25), (8, .1))); return sheet_tile(song, n, two((y*.2*(.8+.2*np.sin(TAU*rate/song.L*t))+.05*ring_noise(song, seed, 200, 3000)).astype(F)))


def surf(song, n_, rate=6): return whole(rate, song)
def tremolo(rate, depth=.7):
    def fx(s, y, t): k = whole(rate, s) if s.loop else rate; return y*(1-depth*(.5+.5*np.tanh(2.2*np.sin(TAU*k*t))/np.tanh(2.2)))[:, None].astype(F)
    return fx
def springy(wet=.4, t60=2.2, seed=1, hp=240, lp=5200): return lambda s, y, t: y+verb(y, 'spring', t60, wet, seed, hp, lp)
def dub(beats=.75, fb=.4, wet=.35, plate=0.0): return lambda s, y, t: y+echo(y, s.beat*beats, fb, wet)+(verb(y, 'plate', 1.3, plate, 2) if plate else 0)
def chain_fx(*f):
    def g(s, y, t):
        for q in f: y = q(s, y.astype(F), t)
        return y
    return g


# ------------------------------------------------------------------ the stolen riff: two bars that hop, then three hits: TAKE . IT . BACK
R1, R2, R4 = 'E2! . E2 E3 . D3 B2 .', 'G2! . A2 . E2! - - .', 'G2! . A2 . B2! - D3 -'
RIFF = ' | '.join([R1, R2, R1, R4]); JOY1, JOY2, JOY4 = 'E2! . E2 E3 . C#3 B2 .', 'A2! . B2 . E2! - - .', 'A2! . B2 . C#3! - B2 -'; JOY = ' | '.join([JOY1, JOY2, JOY1, JOY4])


# ------------------------------------------------------------------ riff text tools
_T = re.compile(r'\b([A-G][#b]?)(\d)([dmnNoMwxutk]?)')
def shift(text, octv=0, kind=None):
    """Moves a riff by octaves and, if asked, changes how it is played ('n' single notes, 'o' octaves...). Muted stays muted unless kind is given in upper case logic."""
    return _T.sub(lambda m: m[1]+str(int(m[2])+octv)+((('N' if m[3] in ('m', 'N') and kind == 'n' else kind) if kind is not None else m[3])), text)
def low(text): return shift(text, -1, 'n')
def notes(text, bar=0, step=.5, tr=0, vel=1.0):
    """Riff text -> [(beat, beats, midi, accent)] for synths."""
    toks = [t for t in text.split() if t != '|']; out = []; i = 0
    while i < len(toks):
        j = i+1
        while j < len(toks) and toks[j] == '-': j += 1
        if toks[i] not in '.-': m = TOK.match(toks[i]); out.append((bar*4+i*step, (j-i)*step*.94, midi(m[1]+m[2])+tr, vel*(1 if '!' in m[4] else .7)))
        i = j
    return out


# ------------------------------------------------------------------ mixdown
_C = None
def _part(song, p):
    pre = int(PRE*SR); lp = song.L if song.loop else None
    if p.inst == 'kit': p.kit.render(PRE, lp); y = p.kit.mix(**p.mix)
    elif p.fn: y = two(p.fn(song, p.n, np.arange(p.n)/SR-PRE)); y = y if p.pan == 0 else pan(y.mean(1), p.pan)
    else:
        y = amp(p.pl.render(PRE, lp), p.amp, p.gain, p.seed+hash_(p.name), p.cab)
        if p.hp: y = eq(y, ('hp', p.hp))
        y = pan(y, p.pan)
    if p.fx: y = p.fx(song, y.astype(F), np.arange(p.n)/SR-PRE)
    if song.post: y = song.post(song, p, y)
    l = lufs(y[pre:])[0]; return (y*db(p.level-l)).astype(F), l


@njit(cache=True, fastmath=True)
def _apply(x, g):
    for i in range(len(x)):
        for c in range(x.shape[1]): x[i, c] *= g[i]
    return x


def linked_master(stems, order, total, share, pre, loop, tilt=0.0, low_=0.0):
    """Every stem gets the same colour, the limiter hears every sum the game can play (base, base+hot, ...) and turns all stems down together,
    so no combination goes over the ceiling. total: LUFS of everything together; share: LUFS of each stem below the first."""
    X = []
    for k in order:
        x = stems[k]; x = np.concatenate([x, x[pre:pre+9600] if loop else np.zeros((9600, 2), F)])
        x = eq(x, ('hp', 32), ('ls', 170, 1.6), ('pk', 330, -1.2, .8), ('pk', 1350, -3.0, .7), ('pk', 2900, -2.6, .9), ('hs', 7500, 3+tilt), ('ls', 85, low_)); l = lufs(x[pre:])[0]; x = x*db(-16-l+share.get(k, 0)); X.append(x)
    g0 = db(-16-lufs(sum(X)[pre:])[0]); X0 = [np.tanh(comp(x*g0, -17, 2.2, 25, 160, 6, 1.5)*1.25)/1.25 for x in X]; ceil = db(-2.7); G = db(total-lufs(sum(X0)[pre:])[0])
    for _ in range(6):
        W = [x*G for x in X0]; S = [sum(W[1:i+1], W[0]) for i in range(1, len(W))]
        Y = limit(np.concatenate(W+S, 1).astype(F), ceil, 144, 120); X = [Y[:, 2*i:2*i+2] for i in range(len(X0))]; e = total-lufs(sum(X)[pre:])[0]
        if abs(e) < .08: break
        G *= db(e)
    n = len(stems[order[0]]); out = {}; seam = []
    for k, x in zip(order, X):
        x = x[:n]; a, z = x[pre-4800:pre], x[-4800:]; seam.append(float(np.abs(a-z).max()/(np.abs(z).max()+1e-6)) if loop else 0.0); out[k] = x[pre:].copy()
    return out, seam


def _one(i): return _part(_C, _C.parts[i])
def render_cue(key, jobs=1):
    """-> stems, report lines, cue. jobs > 1 renders the instruments side by side (one long cue); main() renders the cues side by side."""
    global _C; f, meta_ = CUES[key]; t0 = time.time(); s = f(); s.id = key; _C = s; pre = int(PRE*SR); stems = {k: np.zeros((s.N+pre, 2), F) for k in s.stemset}; raws = {}
    done = []; beat_ = np.zeros(s.N+pre)
    if jobs > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(jobs, mp_context=multiprocessing.get_context('fork')) as ex: got = list(ex.map(_one, range(len(s.parts))))
    else: got = (_part(s, p) for p in s.parts)
    for p, (y, l) in zip(s.parts, got):
        raws[p.name] = l; done.append((p, y))
        if hasattr(p, 'kit'): beat_ += y.mean(1)
    lo, hi = np.abs(eq(beat_.astype(F), ('lp', 140))), np.abs(eq(beat_.astype(F), ('hp', 1200))); e = follow((lo/(np.quantile(lo, .98)+1e-6)+.6*hi/(np.quantile(hi, .98)+1e-6)).astype(F), 1.5, 75); g = db(-getattr(s, 'duck', 4.5)*np.clip(e*1.1, 0, 1))[:, None].astype(F)      # everything steps back while something is hit
    for p, y in done: stems[p.stem] += y if hasattr(p, 'kit') or max(raws[q.name] for q, _ in done if hasattr(q, 'kit')) < -65 else y*g
    share = getattr(s, 'share', {'hot': -5.0}); tot = s.lufs; X, seam = linked_master(stems, s.stemset, tot, share, pre, s.loop, getattr(s, 'tilt', 0.0), getattr(s, 'low', 0.0))
    if not s.loop:
        t = np.arange(s.N)/SR; tr = min(getattr(s, 'ring', s.bars*4*s.beat), s.L-.5); u = np.clip((t-tr)/(s.L-tr), 0, 1); e = (10**(-1.7*u)*np.cos(u*np.pi/2)**.7).astype(F)[:, None]      # rings out, no cut
        for x in X.values(): x *= e
    import ear; mix = 0; rep = [f'== {key}: {s.bpm:g} bpm {s.bars} bars {s.L:.2f} s, {len(s.parts)} parts, {time.time()-t0:.0f} s']
    for k, x in X.items(): mix = mix+x; l, m = lufs(x); lm, mm = lufs(mix); rep.append(f'   {k:7s}{l:6.1f} LUFS | sum {lm:6.1f} mom {mm:5.1f} pk {peakdb(mix):5.1f} | '+' '.join(f'{v:5.0f}' for v in ear.balance(mix))+' | punch '+' '.join(f'{v:.1f}' for v in punch(mix)))
    dead = [k for k, l in raws.items() if l < -65]; rep.append('   seam '+' '.join(f'{100*v:.2f}%' for v in seam)+' | harmony: '+('; '.join(clashes(s)[:6]) or 'ok')+(f' | SILENT PARTS {dead}' if dead else ''))
    return X, rep, s


def ogg(path, x, q):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), '-flags:a', '+bitexact', '-fflags', '+bitexact', str(path)], input=x.astype('<f4').tobytes(), check=True)


def punch(x):
    """How far hits stand out: 95th percentile over median of 10 ms energy, dB, below 150 Hz and from 1 to 6 kHz."""
    m = x.mean(1); o = []
    for k in (('lp', 150),), (('hp', 1000), ('lp', 6000)): y = eq(m, *k, *k); n = len(y)//480; e = (y[:n*480].reshape(n, 480)**2).mean(1); o.append(10*np.log10(np.quantile(e, .95)/(np.median(e)+1e-12)))
    return o


def meta(path, folder=False):
    """guid = md5 of the path below the project, as FORMATS asks."""
    p = Path(str(path)+'.meta')
    if p.exists(): return
    g = hashlib.md5(str(Path(path).relative_to(ROOT)).encode()).hexdigest(); p.write_text('fileFormatVersion: 2\nguid: '+g+'\n'+('folderAsset: yes\n' if folder else '')+'DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')


Q = 4.0       # Vorbis quality; music_encode.py writes all files again from the cached mixes
def bake(key, write=True):
    X, rep, s = render_cue(key); slug, name = key.split('/'); f, m = CUES[key]
    np.savez(MIX/(slug+'__'+name+'.npz'), **{k: (np.clip(x, -1, 1)*32767).astype(np.int16) for k, x in X.items()})
    e = dict(file=name, bars=s.bars, loop=s.loop)
    if s.hot: e['hot'] = name+'_hot'
    e['gain'] = 1.0
    if not s.loop: e['seconds'] = round(s.L, 3)
    if m.get('bpm'): e['bpm'] = s.bpm
    if write:
        d = OUT/slug
        for k, x in X.items(): assert len(x) == s.N; p = d/((name if k == 'base' else name+'_hot' if k == 'hot' else k)+'.ogg'); ogg(p, x, Q); meta(p)
    return key, rep, e


def main(slug, bpm, title, order):
    """script.py [cue ...] [--dry]"""
    from concurrent.futures import ProcessPoolExecutor
    a = [x for x in sys.argv[1:] if x[0] != '-']; keys = [f'{slug}/{x}' for x in a] or [k for k in CUES if k.startswith(slug+'/')]; dry = '--dry' in sys.argv; d = OUT/slug; MIX.mkdir(parents=True, exist_ok=True)
    if not dry:
        d.mkdir(parents=True, exist_ok=True)
        for q in (OUT.parent, OUT, d): meta(q, True)
    print(' '*61+' '.join(f'{v:>5s}' for v in '20-60 -120 -250 -500 -1k -2k -4k -8k -16k'.split())); j = d/'music.json'; t = time.time()
    J = json.loads(j.read_text()) if j.exists() else {}; J = dict(bpm=bpm, beatsPerBar=4, title=title, cues=J.get('cues', {}))
    with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context('fork'), max_tasks_per_child=None) as ex:
        keys.sort(key=lambda k: k.split('/')[1] not in ('arena', 'mosh', 'sushi', 'mini', 'fight1')); got = ex.map(functools.partial(bake, write=not dry), keys)      # the long ones first, four at a time
        for key, rep, e in got: print('\n'.join(rep), flush=True); J['cues'][key.split('/')[1]] = e
    if not dry:
        J['cues'] = {k: J['cues'][k] for k in order if k in J['cues']}; j.write_text(json.dumps(J, indent=1)+'\n'); meta(j); print(f'{sum(p.stat().st_size for p in d.glob("*.ogg"))/1e6:.2f} MB in {d.name}, {time.time()-t:.0f} s')
