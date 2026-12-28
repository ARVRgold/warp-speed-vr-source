"""Floor 7 of THE PIT, DEAD ON TOUR: horror punk and surf in a graveyard town, and one hook that nobody can finish.
THE HOOK is two bars long and hides in every cue in another disguise; the third bar is only heard when the player plays it on three bones.
../v041/run.sh ../v050/floor7.py <cue>... [--dry] | --parse | --json | --check files|low|marks|variety|wub|hook [cue ...] | --sheet out.png cue[:hot|:base][@start,len] ..."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sea import *
import sea
from sea import _line, _wrap
from band30 import _read
SLUG, TITLE, BPM, D7 = 'dead-on-tour', 'DEAD ON TOUR', 125, SA/'Pit/Music/dead-on-tour'
LANE7 = Path('/home/you/ashfall/campaign/speed/v050/floor7/music'); R41.MIX = LANE7/'cache'; R41.LANE = ML.LANE = sea.LANE5 = LANE7
CUES = {}; META = {}; AT = {}
def cue(f): CUES[f.__name__] = f; return f
def loop(n, name, bpm, low, base=-14.7, hot=None, **k): s = Tune('dead_'+name, name, bpm, n, stems={'base': base, **({'hot': hot} if hot else {})}, **k); s.tgt = aim(*low); return s
def shot(name, n, tail, level, ring, low=(3, 1), **k): s = Tune('dead_'+name, name, BPM, n, loop=False, tail=tail, stems={'base': level}, **{'ghosts': 0, **k}); s.ring = ring; s.tgt = aim(*low); return s, band(s, one=True, wlevel=-22.5)
def wall_(*c): return bars(*[st(x) for x in c])
def hold(*c): return bars(*[f'{x}! - - - - - - -' for x in c])
def half(a, b): return f'{a}! {a} {a} {a} {b}! {b} {b} {b}'
def pats(rs, *ps): return bars(*[ch(r, ps[k % len(ps)]) for k, r in enumerate(rs.split())])
HOT = -18.4; Q = dict(base=2.0, hot=1.2); QX = dict(quiet=1.5, bones=1.5, boss3=2.0, hookfound=2.5, ride=2.5, hotel=1.6, hotel_hot=0, chain=1.6, chain_hot=.8, hearse=1.7, outofgas_hot=.4)


# ================================================================== THE HOOK
#            bar one: up a fifth, a half step too far, and back         bar two: down the stairs, and it stops on the last step but one
HOOK = [(0, 1, 64), (1, .5, 71), (1.5, 1, 72), (2.5, .5, 71), (3, 1, 67), (4, 1, 69), (5, .5, 69), (5.5, 1, 67), (6.5, .5, 66), (7, 1, 63)]
THIRD = [(8, 1, 64), (9, 1, 71), (10, 2, 76)]      # E, B, E: a power chord, one bone each
NN = 'C C# D D# E F F# G G# A A# B'.split()
def nm(m): return NN[m % 12]+str(m//12-1)
def joy(m, on): return m+(m in (72, 67)) if on else m      # at sunrise it turns out to be a happy song: C and G become sharp
def hook(bar, tr=0, maj=False, third=False, stretch=1.0, gate=1.0): return [(bar, q*stretch, l*stretch*gate, joy(m, maj)+tr) for q, l, m in HOOK+(THIRD if third else [])]
def htext(which='12', kind='n', tr=0, maj=False, ex='', end='~'):
    """The hook as riff text, any bars of it: '12', '123', '3'."""
    out = []; E = HOOK+THIRD
    for w in which:
        t = ['-']*8; b = 4*(int(w)-1); es = [e for e in E if b <= e[0] < b+4]
        for q, l, m in es: t[int((q-b)*2)] = nm(joy(m, maj)+tr)+kind+ex+(end if (q, l, m) == es[-1] else '')
        out.append(' '.join(t))
    return ' | '.join(out)
def hline(bar, vowels='o', tr=0, maj=False, third=False, ex=''): return [[bar*4+q, l*.94, joy(m, maj)+tr, vowels[k % len(vowels)]+('/' if k in (0, 5) else '')+('~' if l >= 1 else '')+ex] for k, (q, l, m) in enumerate(HOOK+(THIRD if third else []))]


# ================================================================== the instruments of the dead
def dead(ms, d, seed=0, size=10, heavy=5, groan=.35, fall=2.2, drive=1.8, vow='o'):
    """A row of throats that have not been used for a while: too large, late, they climb up to the note and slide off it again."""
    r = rng(f'dead{seed}{ms}'); n = int((d+.3)*SR); y = np.zeros((n, 2), F); tab = SL._aah()
    for m in ms:
        for k in range(size):
            t_ = m-12*(k % 3 == 0); src = t_+heavy+r.choice([-2, 0, 1, 3]); base = min(tab, key=lambda q: abs(tab[q]-src)); x = smp(base); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(np.abs(x) > .25*np.abs(x).max())); i = int(abs(r.normal(0, .022))*SR); L = n-i; u = np.arange(L)/SR
            semi = t_-tab[base]+r.normal(0, .17)-3.0*np.exp(-u/.06)*r.uniform(.3, 1.3)-fall*r.uniform(.2, 1.3)*np.clip((u-d*.72)/(d*.28+.15), 0, 1)**1.5+.22*np.sin(TAU*r.uniform(3.4, 4.8)*u+r.uniform(0, 6))*np.clip((u-.3)/.3, 0, 1)
            q = np.zeros(L, F); _read(np.ascontiguousarray(x).astype(F), on+np.cumsum(2**(semi/12)), q); q = norm(q)*np.minimum(1, u/.035)*np.clip((d+.12-u)/.14, 0, 1)*(1-groan*(.5+.5*np.sin(TAU*r.uniform(19, 31)*u+r.uniform(0, 6)))); p = r.uniform(-.95, .95); y[i:] += q[:, None].astype(F)*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)*r.uniform(.55, 1)
    a, b = {'o': (520, 880), 'u': (360, 760), 'a': (740, 1180)}[vow]; return np.tanh(eq(y/(size*len(ms))**.5, ('hp', 110), ('pk', a, 6, 1.2), ('pk', b, 5, 1.2), ('pk', 2600, 3, 1), ('lp', 4200))*drive).astype(F)*.6
def zombies(s, name, level, evs, stem='base', size=10, wet=.35, t60=1.6, vow='o', octave=False, **k): return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'hall', t60, wet, 5, 180, 5000))(lay(n, [(s.at(b, q)-.02, dead((m, m-12) if octave else (m,), l*s.beat, i, size, vow=vow, **k)) for i, (b, q, l, m) in enumerate(evs)], s_)))


def horn(ms, d, seed=0, sag=0.0):
    """A car horn: two reeds that hate each other. sag: the battery dies."""
    n = int((d+.05)*SR); t = np.arange(n)/SR; x = np.zeros(n); r = rng(f'horn{seed}')
    for m in ms:
        for q, g, pw in ((0, 1, .16), (.11, .8, .23)): x += g*ML._saw(hz(m+q-sag*(t/d)**2.2), SR, pw, float(r.uniform()))
    x = np.tanh(x/len(ms)**.6*1.7); x = eq(x.astype(F), ('hp', 330), ('pk', 760, 6, 1.4), ('pk', 1900, 8, 1.6), ('pk', 3100, 4, 2), ('lp', 5200)); return (np.tanh(x*1.4)*np.minimum(1, t/.010)*np.clip((d+.03-t)/.03, 0, 1)*(1-.35*sag/12*t/d)).astype(F)*.5
def horns(s, name, level, evs, stem='base', p=.4, wet=.35): return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(horn(ms if isinstance(ms, tuple) else (ms,), l*s.beat, i, *z), p*(1 if i % 2 else -1))) for i, (b, q, l, ms, *z) in enumerate(evs)], wet, 1.5, 'plate', 5200)


def mbox(s, level, evs, stem='base', broken=.45, name='music box', wet=.4):
    """evs: (seconds, midi, strength)"""
    def go(): r = rng(s.id+name); return [(t, pan(np.tanh(ML.musicbox(m, r, broken)*1.3)*v, .15)) for t, m, v in evs]
    return bag(s, name, stem, level, go, wet, 1.4, 'room', 6500)
def tooth(q): return (np.asarray(q)).astype(F)


def struck(f, a, dec, d, r, bend=0.0): return ML.modal(f, a, dec, d, r, bend)*np.minimum(1, tv(d)/.0005)
def bone(m, r, d=.7):
    """A thigh bone on a table: dry, thick, a note only just."""
    f = hz(m); y = struck([f, f*2.71, f*5.15, f*8.6], [1, .45, .22, .1], [.17, .055, .025, .012], d, r, .6)+.55*nz(r, d, 500, 3800, .006)+.4*nz(r, d, 120, 420, .018); return np.tanh(y*1.25).astype(F)*.7
def bones_(s, level, evs, stem='base', name='hands bones', wet=.22, pan_=None): return bag(s, name, stem, level, lambda: (lambda r: [(s.at(b, q), pan(bone(m, r)*v, ((m-66)/14 if pan_ is None else pan_))) for b, q, m, v in evs])(rng(s.id+name)), wet, .8, 'room', 7000)


def toll(m, d=4.0, seed=0):
    """A bell the size of a car."""
    r = rng(f'toll{seed}{m}'); f = hz(m); y = struck([f*.5, f, f*1.19, f*1.5, f*2.0, f*2.52, f*3.01, f*4.1, f*5.4], [.8, 1, .75, .4, .9, .4, .3, .22, .12], [d*.55, d*.4, d*.3, d*.22, d*.2, d*.12, d*.1, d*.06, d*.04], d, r)+.5*nz(r, d, 300, 3500, .012); return (np.tanh(y*.55)*np.clip((d-tv(d))/.4, 0, 1)).astype(F)
def tolls(s, level, evs, stem='base', name='hands bell', wet=.3): return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(toll(m, d, i % 3)*v, .2)) for i, (b, q, m, d, v) in enumerate(evs)], wet, 2.4, 'hall', 5000)


def steps(s, level, beats_, stem='base', feet=11, name='hands feet'):
    """The horde: every beat one step. Left foot falls, right foot is dragged."""
    def go():
        r = rng(s.id+'/feet'); out = []
        for bar, q, v in beats_:
            i = int(round(bar*4+q)); drag = i % 2
            for k in range(feet):
                t = s.at(bar, q)+r.normal(.004, .013); p = r.uniform(-.95, .95); y = thump(r.uniform(50, 68), .055, 120, .28, .5, int(r.integers(99)))*(.6 if drag else 1)+.55*nz(r, .28, 500, 3200, .018)
                out.append((t, pan((y*v*r.uniform(.4, 1)).astype(F), p)))
                if drag: d = r.uniform(.16, .26); u = tv(d)/d; out.append((t-d*.85, pan((nz(r, d, 700, 3600, 99)*np.sin(np.pi*u**1.5)*.5*v*r.uniform(.5, 1)).astype(F), p)))
        return out
    return bag(s, name, stem, level, go, .3, .9)


def shovel(s, level, evs, stem='base', name='hands shovel'):
    """d digs, e the earth lands, c flat on somebody's head"""
    def go():
        r = rng(s.id+'/shovel'); out = []
        for bar, q, k, v in evs:
            if k == 'd': d = .24; u = tv(d)/d; y = nz(r, d, 1100, 6000, 99)*np.sin(np.pi*u**.6)*.8+struck(r.uniform(.97, 1.03)*np.array([870, 1540, 2630, 3900]), [.3, .3, .2, .1], [.05, .04, .03, .02], d, r)
            elif k == 'e': y = nz(r, .3, 140, 900, .05)*.9+.3*nz(r, .3, 900, 4000, .07)
            else: y = np.tanh(1.5*struck(r.uniform(.98, 1.02)*np.array([410, 655, 1130, 1730, 2480, 3350]), [.8, 1, .8, .6, .4, .3], [.16, .19, .14, .1, .07, .05], .7, r)+.8*nz(r, .7, 300, 5000, .012))
            out.append((s.at(bar, q)-(.03 if k == 'd' else 0), pan((y*v).astype(F), {'d': -.35, 'e': .3, 'c': .1}[k])))
        return out
    return bag(s, name, stem, level, go, .22, .7)


def nail(r): return np.tanh(1.4*(struck(r.uniform(.96, 1.04)*np.array([205, 330, 610, 1080]), [1, .8, .5, .3], [.035, .03, .02, .012], .3, r)+.5*struck(r.uniform(.97, 1.03)*np.array([2150, 3370, 4900]), [.8, .6, .4], [.05, .035, .02], .3, r)+.5*nz(r, .3, 800, 6000, .006))).astype(F)
def nails(s, level, evs, stem='base', name='hands hammer'): return bag(s, name, stem, level, lambda: (lambda r: [(s.at(b, q), pan(nail(r)*v, .4*math.sin(b*1.3+q))) for b, q, v in evs])(rng(s.id+name)), .3, .8)
def ding(r, m=88): f = hz(m); return (struck([f, f*2.01, f*2.93, f*5.2], [1, .5, .4, .2], [.35, .2, .12, .04], 1.0, r)+.3*nz(r, 1.0, 2000, 8000, .003)).astype(F)*.6
def dings(s, level, evs, stem='base', name='desk bell'): return bag(s, name, stem, level, lambda: (lambda r: [(s.at(b, q), pan(ding(r, m)*v, -.3)) for b, q, m, v in evs])(rng(s.id+name)), .25, 1.0)


def glass(seed=0, d=1.5):
    """One pane: the crack, then it rains."""
    r = rng(f'glass{seed}'); n = int(d*SR); y = np.zeros((n, 2)); c = 1.1*nz(r, .25, 900, 12000, .03); y[:len(c)] += c[:, None]
    for k in range(120): i = int(min(d*.8, r.exponential(.24))*SR); f = r.uniform(1700, 7800); q = struck(f*np.array([1, 1.58, 2.31]), [1, .6, .4], [r.uniform(.01, .07), .02, .01], .2, r)*r.uniform(.1, .7)*math.exp(-i/SR*1.4); m = min(len(q), n-i); y[i:i+m] += q[:m, None]*np.array([r.uniform(.1, 1), r.uniform(.1, 1)])
    return np.tanh(y*.9).astype(F)


def motor(s, name, level, notes, stem='base', pan_=.0, idle=31, bite=1.0, wet=.12):
    """THE CHAIN GUITAR from the engine's side: a two stroke that fires at the pitch of the note. notes: (beat, beats, midi); between them it idles."""
    def fn(s_, n, t_):
        N = s.N; f = np.full(N, float(idle)); a = np.full(N, .22 if idle else 0.0)
        for b, l, m in notes: i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); f[i:j] = hz(m); a[i:j] = 1
        f = sig.lfilter([k1(26)], [1, k1(26)-1], np.r_[f, f]-f[-1])+f[-1]; a = sig.lfilter([k1(9)], [1, k1(9)-1], np.r_[a, a]); r = rng(s.id+name); ph = np.cumsum(f)/SR; c = ph.astype(int); jit = r.uniform(.45, 1.0, c[-1]+2); two_ = np.where(c % 2, 1.0, .78)      # every firing is a little different
        x = ML._saw(f, SR, .0, .2)*jit[c]*two_; pop = np.exp(-(ph % 1)*7)*jit[c]; w = r.normal(size=2*N); w = eq(w.astype(F), ('hp', 900), ('lp', 6500)); y = np.tanh(x*1.6+pop*.9)+.28*w*pop*bite; chain = eq(ML._saw(f*13.0, SR, .3, .5).astype(F), ('hp', 2200), ('lp', 6500))*.16*bite
        y = (np.tanh((y+chain)*1.7)*a)[N:].astype(F); y = eq(amp(y*.4, 'fuzz', .8, 14), ('hp', 85), ('pk', 1400, 4, .8), ('lp', 6800)); y = _wrap(s, n, y); return pan(y, pan_)+verb(y, 'room', .6, wet, 4)
    return s.make(name, stem, level, fn)


def whistle(s, name, level, notes, stem='base', pan_=.0, wet=.6, far=.4):
    """DOUG, who knows only the first two bars."""
    def fn(s_, n, t_):
        N = s.N; f, a, v = _line(s, notes, .045, .03, .07); t = np.arange(N)/SR; m = f+.22*v*np.sin(TAU*whole(5.4, s)*t); ph = np.cumsum(hz(m))/SR; w = ring_noise(s, 5, 900, 3200); y = (np.sin(TAU*ph)+.10*np.sin(2*TAU*ph)+.10*w*(.4+.6*np.abs(np.sin(np.pi*ph))))*a*(.85+.15*np.sin(TAU*whole(3.1, s)*t)); y = _wrap(s, n, y.astype(F)); return pan(y*(1-.5*far), pan_)+verb(y, 'hall', 2.8, wet, 3, 400, 6000)
    return s.make(name, stem, level, fn)


def wind(s, level, seed=1, lo=180, hi=900, n_=3, stem='base', name='wind'):
    def fn(s_, n, t_):
        t = np.arange(s.N)/SR; o = np.stack([ring_noise(s, seed+c, lo, hi)*(.45+.55*np.sin(TAU*whole(n_/s.L, s)*t+c*.9+1)**2)+.35*ring_noise(s, seed+7+c, hi*1.1, hi*1.9)*np.clip(np.sin(TAU*whole((n_+1)/s.L, s)*t+c), 0, 1)**2 for c in (0, 1)], 1); return _wrap(s, n, o.astype(F))
    return s.make(name, stem, level, fn)
def air(s, level, notes, stem='base', name='hands breath', seed=3):
    """What the wub is: somebody breathing under the floor. The same opening, as breath."""
    def fn(s_, n, t_): w = opening(s.N, s.beat, notes, 0.0); o = ring_noise(s, seed, 260, 1500)*w**1.6+.7*ring_noise(s, seed+1, 150, 520)*np.roll(w, int(.45*s.beat*SR))**2; return two(_wrap(s, n, o.astype(F)))
    return s.make(name, stem, level, fn)


def ola(d, seed=0, m0=45, m1=64):
    """The wave: ten thousand people stand up one after another, from the left to the right, and sit down on somebody's head."""
    r = rng(f'ola{seed}'); t = tv(d); u = t/d; n = len(t); x = np.zeros(n)
    for k in range(14): x += ML._saw(hz(m0+(m1-m0)*u**1.6+r.normal(0, .8)+.3*np.sin(TAU*r.uniform(4, 6)*t+k)), SR, 0.0, float(r.uniform()))*r.uniform(.5, 1)
    x = x/5+.9*r.normal(size=n)*(.3+.7*u); o = sum(g*sig.sosfilt(biquad('bp', fr, 0, 4.0), x)*(1-u) for fr, g in FORM['u'])+sum(g*sig.sosfilt(biquad('bp', fr, 0, 4.0), x)*u for fr, g in FORM['a'])+.12*eq(r.normal(size=n).astype(F), ('hp', 900), ('lp', 6000))*u
    y = np.tanh(o*1.8)*u**1.35*np.clip((d-t)/.03, 0, 1); p = -1+2*u; return (y[:, None]*np.stack([np.sqrt((1-p*.9)/2), np.sqrt((1+p*.9)/2)], 1)*1.3).astype(F)
def olas(s, level, evs, stem='base', name='hands wave'): return bag(s, name, stem, level, lambda: [(s.at(b, q), ola(l*s.beat, i)) for i, (b, q, l) in enumerate(evs)], .35, 1.8, 'hall', 6000)
def cheer(s, level, spans, stem='base', name='hands crowd'):
    """spans: (beat, beats, from, to)"""
    def fn(s_, n, t_):
        T = np.arange(s.N)/SR/s.beat; e = np.zeros(s.N)
        for b, l, a, z in spans: k = (T >= b) & (T < b+l); e[k] = a+(z-a)*(T[k]-b)/l
        e = sig.lfilter([k1(60)], [1, k1(60)-1], np.r_[e, e])[s.N:]; r = rng(s.id+name); o = np.stack([ring_noise(s, 40+c, 420, 2600)*(.8+.2*np.sin(TAU*whole(1.7, s)*T*s.beat+c*2)) for c in (0, 1)], 1); y = _wrap(s, n, (o*e[:, None]).astype(F)); ev = [(b*s.beat+r.uniform(0, l)*s.beat, pan(horn_voice(r)*r.uniform(.1, .5)*z, r.uniform(-1, 1))) for b, l, a, z in spans for _ in range(int(l*2.2))]; return y+lay(n, ev, s_)
    return s.make(name, stem, level, fn)
def horn_voice(r): d = r.uniform(.3, .8); return dead((int(r.integers(60, 74)),), d, int(r.integers(1e6)), 1, 0, .1, 1, 1.6, 'a').mean(1)*2.2


def tapestop(s, spans, spare=('hands glass', 'gang')):
    """Somebody leans on the record: between the two beats everything slows down to nothing, and on the next beat the band is back as if nothing had happened."""
    old = s.post
    def post(s_, p, y):
        y = old(s_, p, y) if old else y
        if p.name.startswith(spare): return y
        n = len(y); pre = int(PRE*SR); t = np.arange(n)/SR-PRE; w = np.zeros(n); g = np.ones(n)
        for a, z in spans:
            for off in (-s.L, 0): u = (t-a-off)/(z-a); k = (u >= 0) & (u < 1); w[k] = (z-a)*u[k]**2/2*.97; g[k] = np.clip((1-u[k])*(z-a)/.012, 0, 1)*np.clip(1.25-u[k]*.75, 0, 1)
        o = np.zeros((n, 2), F); y = two(y); y = np.concatenate([y, y[pre:pre+16]])      # the reader looks a few samples ahead, and behind the end comes the beginning
        for c in (0, 1): q = np.zeros(n, F); _read(np.ascontiguousarray(y[:, c]), np.maximum(0, np.arange(n)-w*SR), q); o[:, c] = q*g
        return o
    s.post = post; return spans


def pipe(s, name, level, evs, stem='base', wet=.5, t60=2.8, lp=6500, pan_=.0):
    """The organ of the stadium. evs: (bar, beat, beats, notes, pedal or None)"""
    return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'hall', t60, wet, 6, 120, lp))(np.tanh(lay(n, [(s.at(b, q)-.012, SL.pipes(ms, l*s.beat, pd)) for b, q, l, ms, pd in evs], s_)*.9)), pan_)
def choir_(s, name, level, evs, stem='base', size=7, wet=.4, t60=2.0, **k): return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'hall', t60, wet, 5, 180, 7000))(lay(n, [(s.at(b, q)-.03, ML.sing(ms if isinstance(ms, tuple) else (ms,), l*s.beat, i, size, **k)) for i, (b, q, l, ms) in enumerate(evs)], s_)))
def trip(K, s, bar, beat, text):
    """a fill in triplets"""
    M_ = {'S': 'rimshot', 's': 'snare', 'T': 'rack', 'M': 'mid', 'F': 'floor', 'L': 'low', 'K': 'kick'}; [K.kit.hit(s.at(bar, beat+i/3), M_[c], .85+.02*i) for i, c in enumerate(text) if c != '.']
def notes_(rows): return [(b*4+q, l, m, r_, fr, v) for b, q, l, m, r_, fr, v in rows]


# ================================================================== 01 OUT OF GAS
@cue
def outofgas():
    """Dusk, a dead van, a man with a shovel. He whistles two bars of something. Then the horn of the van tries it, and the battery dies."""
    s = loop(12, 'outofgas', 92, (0, 0, 0, 1, 1, 1, 1, 0, -1), -16.6, -20.6, swing=.09, ghosts=0); s.post = cut(34); A, D = 'E2n! . E2n G2n - F#2n E2n .', 'C3n~ - - B2n~ - - D#2n -'
    t = twang(s, 'twang', -17.6, pan_=-.12, wet=.8, t60=2.6, gain=1.5); t.riff(0, bars(A, '. . B2n - A#2n\\ - A2n G2n', A, D, A, 'A2n! - - A2n B2n - - .', A, D, 'A2n! . A2n C3n - B2n A2n .', 'D3n! - - D3n E3n - - .', 'A2n! . A2n C3n - B2n A2n .', 'B2n - A2n - G2n - F#2n D#2n'), gate=1.0)
    c = twang(s, 'chords', -21.5, inst='black', pan_=.4, trem=4, depth=.72, wet=.6, seed=7); c.riff(2, hold('E3w', 'B2z', 'E3w', 'A2w', 'E3w', 'B2z', 'A2w', 'E3z', 'A2w', 'B2z').replace('B2z! - - - - - - -', 'C3M! - - B2z - - - -', 2), vel=.8); whistle(s, 'doug', -16.8, hline(4, ' ', 12), pan_=.3)
    horns(s, 'van horn', -16.6, [(b, q, l*.9, m, *((9,) if k == 9 else ())) for k, (b, q, l, m) in enumerate(hook(8, 5))]); shovel(s, -22, [(b, q, k, .9) for b in range(12) if b not in (3, 7) for q, k in ((1, 'd'), (2.5, 'e'))]+[(3, 2, 'c', .8), (7, 2, 'c', .9), (11, 3, 'c', .8)])
    N_ = [(b*4, 4, m, .25, None, .9) for b, m in zip(range(4, 12), (28, 33, 28, 24, 33, 26, 33, 23))]; wub(s, 'base', -19, N_, name='under', lo=70, hi=620, res=1.5, sub=1.3, growl=.25, glide=.08, shape=1.0); air(s, -29, N_); wind(s, -31, 2)
    K = s.kit(level=-18.5, room=5, toms=2, kick=1, t60=1.0); s.drums(K, 0, 8, {'floor': 'x.....o.x..o....', 'stick': '....x.......x...', 'kick': 'x.......x.......'}, None, None, vary=False); s.drums(K, 8, 4, {'floor': 'x..o..o.x..o..o.', 'rack': '..........o...oo', 'stick': '....x.......x...', 'kick': 'x.......x.......', 'wash': 'h.......h.......'}, 'wash', None, vary=False)
    H = s.kit('drums2', 'hot', -19.5, 3, room=4, snare=2, t60=.8); s.drums(H, 0, 12, {'snare': '....X.......X..o', 'hat': 'x...x...x...x...', 'kick': '......x...x.....'}, None, None, vary=False); g = s.two('gtr', 'hot', -20.5, ('crunch', 'saw')); g.riff(0, bars('E2! . E2 G2! - F#2 E2 .', '. . B2! - A#2 - A2 G2', 'E2! . E2 G2! - F#2 E2 .', 'C3! - - B2! - - D#3 -', 'E2! . E2 G2! - F#2 E2 .', 'A2! - - A2 B2! - - .', 'E2! . E2 G2! - F#2 E2 .', 'C3! - - B2! - - D#3 -', 'A2! . A2 C3! - B2 A2 .', 'D3! - - D3 E3! - - .', 'A2! . A2 C3! - B2 A2 .', 'B2! - A2 - G2! - F#2 D#3'))
    ML.organ(s, 'organ', 'hot', -21.5, [(0, '. . E4w . . . E4w . | . . E4w . . . D4d . | . . E4w . . . E4w . | . . C4M . . . B3M .', .5, 0), (4, '. . E4w . . . E4w . | . . A3w . . . B3M . | . . E4w . . . E4w . | . . C4M . . . B3M .', .5, 0), (8, '. . A3w . . . A3w . | . . D4w . . . E4M . | . . A3w . . . A3w . | . . B3M . . . B3M .', .5, 0)], .3); AT['outofgas'] = dict(whistle=[s.at(4), s.at(6)], horn=[s.at(8), s.at(10)], dig=[s.at(b, 1) for b in range(12) if b not in (3, 7)]); return s


@cue
def quiet():
    """Nothing to fight. A music box runs down, one note before the end; somebody winds it up again. It does not help."""
    s = loop(8, 'quiet', 72, (-4, -4, 0, 2, 2, 1, 0, -3, -6), -24.5, ghosts=0); s.post = cut(38); ev = []; t = s.at(0, 1)
    for k, (q, l, m) in enumerate(HOOK[:9]): ev.append((t, m+12, .9-.04*k)); t += l*s.beat*(.80+.055*k**1.35)
    t = s.at(5, 0)
    for k, (q, l, m) in enumerate(HOOK[:8]): ev.append((t, m+12-(k == 6), .9-.03*k)); t += l*s.beat*(.55+.05*k**1.3)
    mbox(s, -20.5, ev, broken=.35); metal(s, -31, [(4, q, 'Ratchet', .8, .6, .28) for q in (0, .75, 1.5, 2.25)], name='hands crank'); c = twang(s, 'clean', -21.5, pan_=-.35, trem=2, depth=.55, wet=.8, dly=.75, dw=.3); c.riff(0, bars('E2w - - - - - - -', '. . . . . . . .', 'C3M - - - - - - -', '. . . . B2n~ - A#2n -', 'A2w - - - - - - -', '. . . . . . . .', 'B2z - - - - - - -', '. . . . . . D#3n -'), vel=.75)
    N_ = [(b*4, 8, m, .125, None, .8) for b, m in ((0, 28), (2, 24), (4, 33), (6, 23))]; wub(s, 'base', -30, N_, name='under', lo=60, hi=380, res=1.2, sub=1.3, growl=.1, glide=.1, shape=1.0); air(s, -30, N_); wind(s, -28, 5); zombies(s, 'far', -30, [(3, 1, 2.5, 59), (7, 1, 2.5, 58)], size=6, wet=1.0, t60=3.5, vow='u'); AT['quiet'] = dict(box=[round(e[0], 3) for e in ev], crank=[s.at(4), s.at(4, 3)]); return s


# ================================================================== 02 GRAVE SHIFT RADIO
@cue
def graveshift():
    """Seven by nine meters and one door. It slams every two bars and somebody new stands in it."""
    s = loop(16, 'graveshift', 138, (1, .5, .5), -14.5, HOT, ghosts=.25); B = band(s, ('hardcore', 'saw+crunch'), ('crunch', 'hardcore'), kit=dict(room=1, kick=2.5, snare=2.5, toms=2, t60=.4), lead=dict(inst='black', wet=.14)); R = bars('A2! A2 A2 C3! - B2 A2 .', 'A2! A2 A2 D#3! - D3 C3 .', 'A2! A2 A2 C3! - B2 A2 .', 'F3! - E3 . D3! - C3 G#2'); M = bars('A2m! A2m A2m C3! . B2m A2m .', 'A2m! A2m A2m D#3! . D3m C3m .', 'A2m! A2m A2m C3! . B2m A2m .', 'F3! . E3! . D3! . C3 G#2')
    B.sec(0, 4, M, bars('A1n! . A1n C2n . B1n A1n .', 'A1n . A1n D#2n . D2n C2n .', 'A1n! . A1n C2n . B1n A1n .', 'F2n - E2n - D2n - C2n G#1n'), {'kick': 'x.....x.x.......', 'floor': 'x...x...x...x...', 'stack': '....x.......x...'}, None, None, name='the door', f='S..S..SS'); B.sec(4, 4, R, 'low', {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'hatl': 'x.x.x.x.x.x.x.x.'}, bars('A3w! - - C4! - B3 A3 .', 'A3w! - - D#4! - D4 C4 .', 'A3w! - - C4! - B3 A3 .', 'F4! - E4 - D4! - C4 G#3'), 'A4n^! - - - - - G4n E4n | . . . . D#5n~ - D5n C5n | A4n^! - - - C5n - E5n - | F5n - E5n - D5n - B4n G#4n', crash='crash2', f='SSTTFFLL', name='one at a time')
    B.sec(8, 4, bars(st('A2'), half('D3', 'E3'), st('A2'), half('F2', 'E2')), 'low', {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}, bars(st('A3w'), 'D4w! D4w D4w D4w E4M! E4M E4M E4M', st('A3w'), 'F3M! F3M F3M F3M E3M! E3M E3M E3M'), 'E5n~ - - - C5n - A4n - | F5n - D5n - E5n~ - G#4n - | A4n/~ - - - E5n - A5n - | G#5n% - - - E5n% - B4n -', f='S.S.SSTF', name='they sing'); zombies(s, 'choir', -18.5, hook(8, -7)+hook(10, -7), size=9, wet=.25, t60=.9, octave=True)
    B.sec(12, 4, 'A2! - - . . . . . | D#3! - - D3 - - . . | A2! - - . . . . . | F3! - E3! - D3! - G#2! -', None, {'kick': 'x.........x.....', 'rimshot': '........X.......', 'china': 'x...x...x...x...'}, 'A3! - - . . . . . | D#4! - - D4 - - . . | A3! - - . . . . . | F4! - E4! - D4! - G#3! -', 'E5n^! - - - - - - - | . . . . D#5n - C5n A4n | E5n^! - - - - - - - | F5n% - E5n% - D5n% - B4n% -', f='SSSSSSSS', crash='china', name='against the wall')
    wub(s, 'base', -15.2, breathe(s, wubs(12, [(0, 1, 33, 2, None, 1), (1, 1, 33, 4, None, 1), (2, 1, 45, 1, 33, 1), (3, 1, 33, 3, None, 1), (4, 1.5, 39, 2, None, 1), (5.5, 1.5, 38, 2, None, 1), (7, 1, 36, 4, None, 1), (8, 1, 33, 2, None, 1), (9, 1, 33, 6, None, 1), (10, 1, 45, 1, 33, 1), (11, 1, 33, 3, None, 1), (12, 1, 29, 2, None, 1), (13, 1, 28, 3, None, 1), (14, 1, 38, 4, None, 1), (15, 1, 32, 6, None, 1)]), 8), hi=1700, growl=.65)
    shovel(s, -21.5, [(b, q, 'c', .9 if q == 3 else .7) for b in range(8) for q in ((1, 3) if b < 4 else (3,))]+[(b, 2, 'c', 1) for b in (12, 13, 14, 15)]); bag(s, 'hands door', 'base', -21, lambda: [(s.at(b), (raw_door(b)).astype(F)) for b in range(0, 16, 2)], .25, .5); gangs(s, 'hot', -23, [(b, 3, 'oi') for b in (1, 3, 5, 7)]+[(12, 0, 'hey'), (14, 0, 'hey')]); AT['graveshift'] = dict(door=[s.at(b) for b in range(0, 16, 2)], half=[s.at(12), s.L]); return s
def raw_door(k): r = rng(f'door{k}'); return np.tanh(1.6*(struck(r.uniform(.96, 1.04)*np.array([72, 118, 176, 243, 390]), [1, .9, .7, .5, .3], [.10, .09, .07, .05, .03], .6, r)+.7*nz(r, .6, 150, 2500, .03)+.25*nz(r, .6, 1500, 6000, .09)))


# ================================================================== 03 HOTEL INFERIOR
RH = 'D D D D D D D GA D C A# A D D D GA'.split(); G2_ = {'D': 'D3', 'C': 'C3', 'A#': 'A#2', 'A': 'A2', 'G': 'G2'}; B1_ = {'D': 'D2', 'C': 'C2', 'A#': 'A#1', 'A': 'A1', 'G': 'G1'}; W1_ = {'D': 38, 'C': 36, 'A#': 34, 'A': 33, 'G': 31}
def lodge(R, one, two__, last='G2! . G2 G2 A2! . A2 C#3'):
    """sixteen bars over the hotel's chords; one and two__ are the shapes of odd and even bars"""
    return bars(*[last if c == 'GA' else ch(R[c], one if k % 2 == 0 else two__) for k, c in enumerate(RH)])
@cue
def hotel():
    """BOARD UP. Ninety seconds in three waves of thirty: hammers, then they come. Every wave is another band on the same staircase."""
    s = loop(48, 'hotel', 128, (2, .5, .5), -14.9, HOT, ghosts=.2); B = band(s, ('hardcore', 'crunch'), ('crunch', 'crunch'), kit=dict(room=4, kick=2, snare=2, toms=2, t60=.8), glevel=-19.6, wlevel=-23, llevel=-21.5, lead=dict(inst='black', wet=.18)); rest = lambda t: '. . . . . . . . | . . . . . . . . | '+' | '.join(t.split(' | ')[2:])
    for w in (0, 16, 32):
        nails(s, -20, [(w+b, q, v) for b in (0, 1) for q, v in ((0, 1), (.5, .7), (1, 1), (2, 1), (2.5, .7), (3, 1))], name=f'hands hammer {w}'); s.sections.append((f'wave {w//16+1}', w, 16))
    # wave one: tiptoe. bass and a desk bell
    B.g.riff(0, rest(lodge(G2_, 'X__x__x_', 'X__x_x__')).replace('m', ''), gate=.45); B.b.riff(0, rest(lodge(B1_, 'X__x__xx', 'X__x_xx_', 'G1n! . G1n . A1n! . A1n C#2n')).replace('m', '').replace('nn', 'n'), gate=.8)
    M1 = {'kick': 'x.....x...x.....', 'stick': '....x.......x...', 'hat': 'x.h.x.h.x.h.x.h.'}; s.drums(B.K, 0, 2, {'kick': 'x...x...x...x...'}, None, None, vary=False); s.drums(B.K, 2, 6, M1, 'wash', '....S.TF'); s.drums(B.K, 8, 8, {**M1, 'snare': '....X.......X...', 'stick': '................', 'hatl': 'x.h.x.h.x.h.x.h.', 'hat': '................'}, 'crash', 'S.S.TTFF'); dings(s, -24, [(b, q, m+12, .9) for b, q, l, m in hook(6, -2)+hook(14, -2)]+[(0, 0, 86, .8), (0, 2, 86, .8), (2, 0, 86, .6)])
    # wave two: the organ in the lobby, four on the floor
    B.g.riff(16, rest(lodge(G2_, 'X_xxX_x_', 'X_xxX-x_', 'G2! . G2 G2 A2! - A2 C#3')).replace('m', '')); B.b.riff(16, rest(lodge(B1_, 'XxxxXxxx', 'XxxxXxxx', 'G1 G1 G1 G1 A1 A1 A1 C#2')).replace('! ', 'n! ').replace('m', '') if 0 else rest(bars(*['G1n! G1n G1n G1n A1n! A1n A1n C#2n' if c == 'GA' else f'{B1_[c]}n! {B1_[c]}n {B1_[c]}n {B1_[c]}n {B1_[c]}n {B1_[c]}n {B1_[c]}n {B1_[c]}n' for c in RH])))
    M2 = {'kick': 'x...x...x...x...', 'snare': '....X.......X...', 'open': '..x...x...x...x.', 'floor': '..............o.'}; s.drums(B.K, 16, 2, {'kick': 'x...x...x...x...', 'floor': 'x...x...x...x.xx'}, 'crash2', None, vary=False); s.drums(B.K, 18, 6, M2, 'crash', 'SSTTFFLL'); s.drums(B.K, 24, 8, {**M2, 'rimshot': '....X.......X...', 'snare': '................', 'ride': 'x.x.x.x.x.x.x.x.'}, 'crash2', 'S..S..SSTTFF')
    V = lambda c: {'D': 'D4w', 'C': 'C4M', 'A#': 'A#3M', 'A': 'A3M'}[c]; ML.organ(s, 'organ', 'base', -20, [(18, bars(*['G3w! . G3w . A3M! . A3M .' if c == 'GA' else f'. {V(c)} . {V(c)} . {V(c)} . {V(c)}' for c in RH[2:]]), .5, 0)], -.3, gain=.9, fx=lambda s_, y, t: y+verb(y, 'room', 1.0, .3, 3)); ML.organ(s, 'organ hook', 'base', -19.5, [(b, htext('12', tr=10, end=''), .5, 0) for b in (22, 30)], .3, amp_='fuzz', gain=.8, fx=lambda s_, y, t: y+verb(y, 'plate', 1.4, .35, 3))
    # wave three: eight bars of cellar, then everybody
    B.g.riff(34, 'D3! - - - . . . . | G#3! - G3 - F3 - D3 . | D3! - - - . . . . | F3! - - - G3! - F3 - | D3! - - - . . . . | G2! - G2 G2 A2! - A2 C#3'); T = lodge(G2_, 'XxxxXxxx', 'XxxxXxxx', 'G2! G2 G2 G2 A2! A2 A2 A2').split(' | ')[8:]; B.g.riff(40, bars(*T)); B.b.riff(40, bars(*['G1n! G1n G1n G1n A1n! A1n A1n C#2n' if c == 'GA' else ' '.join([B1_[c]+'n!']+[B1_[c]+'n']*7) for c in RH[8:]])); B.w.riff(40, bars(*['G3w! G3w G3w G3w A3M! A3M A3M A3M' if c == 'GA' else st({'D': 'D4w', 'C': 'C4M', 'A#': 'A#3M', 'A': 'A3M'}[c]) for c in RH[8:]]))
    s.drums(B.K, 32, 2, {'kick': 'x...x...x...x...', 'low': 'x...x...x...x...'}, 'china', None, vary=False); s.drums(B.K, 34, 6, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'china': 'x...x...x...x...', 'floor': '..............xx'}, 'crash', 'SSSSSSSS'); s.drums(B.K, 40, 8, {'kick': 'x.x.x.x.x.x.x.x.', 'snare': '..X...X...X...X.', 'crash2': 'x...x...x...x...'}, 'crash', 'SSSSTTTTFFFFLLLL')
    wub(s, 'base', -15.6, breathe(s, wubs(34, [(0, 1, 26, 2, None, 1), (1, 1, 26, 3, None, 1), (2, 1, 38, 1, 26, 1), (3, 1, 26, 4, None, 1), (4, 2, 32, 2, None, 1), (6, 1, 29, 4, None, 1), (7, 1, 26, 0, None, 1), (8, 1, 26, 2, None, 1), (9, 1, 26, 6, None, 1), (10, 1, 38, 1, 26, 1), (11, 1, 26, 3, None, 1), (12, 2, 29, 2, None, 1), (14, 1, 31, 4, None, 1), (15, 1, 29, 6, None, 1), (16, 1, 26, 2, None, 1), (17, 1, 26, 4, None, 1), (18, 1, 38, 1, 26, 1), (19, 1, 26, 3, None, 1), (20, 2, 31, 4, None, 1), (22, 2, 33, 6, None, 1)]), 8), hi=1700, growl=.65, lo=85)
    zombies(s, 'choir', -19.5, hook(38, -2)+hook(46, -2)+[(b, 0, 3.6, m) for b, m in ((40, 62), (41, 64), (42, 62), (43, 61))], size=9, wet=.35, octave=True); B.l.riff(8, '. . . . . . . . | . . . . G4n - E4n - | F4n~ - - - D4n - - - | E4n~ - - - C#4n - - - | . . . . . . . . | . . . . . . . .'); B.l.riff(24, 'A4n/~ - - - F4n - D4n - | G4n/~ - - - E4n - C4n - | F4n/~ - - - D4n - A#3n - | E4n~ - - - C#4n - A4n -'); B.l.riff(40, 'D5n^! - - - - - A4n - | C5n - E5n - G5n~ - - - | F5n - D5n - A#4n~ - - - | A4n - C#5n - E5n^ - - - | D5n - F5n - A5n~ - - - | F5n - D5n - A4n - - -')
    H = s.kit('drums2', 'hot', -22, 3, room=3, toms=2, t60=.7); [s.drums(H, b, 4, {'floor': 'x..x..x.x..x..x.', 'rack': '......o.......oo'}, None, None, vary=False) for b in (4, 20, 36)]; B.w.riff(26, bars(*['G3w! - G3w G3w A3M! - A3M A3M' if c == 'GA' else f'{V(c)}! - {V(c)} {V(c)} - {V(c)} {V(c)} -' for c in RH[10:]]))
    gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (40, 41, 42, 43, 44, 46)]+[(31, 3, 'oi'), (15, 3, 'oi')]); AT['hotel'] = dict(waves=[0.0, 30.0, 60.0], hammers=[[w, w+3.75] for w in (0.0, 30.0, 60.0)], nails=[round(s.at(w+b, q), 4) for w in (0, 16, 32) for b in (0, 1) for q in (0, 1, 2, 3)], wub=[s.at(34), s.at(40)]); return s


# ================================================================== 04 DEAD END STREET
@cue
def street():
    """Thirty six pairs of feet, one step per beat, and they know the tune. Horns answer from the parked cars."""
    s = loop(16, 'street', 100, (6.5, 1.5, .5, -.5), -14.9, HOT, ghosts=0); s.lowcut = 0; s.lowduck = 6; B = band(s, ('saw+hardcore', 'hardcore'), ('hardcore', 'crunch'), kit=dict(room=5, kick=2.5, snare=3, toms=3, t60=1.0), glevel=-20.2, lead=dict(inst='black', wet=.2)); steps(s, -18.5, [(b, q, 1 if b < 4 or b > 11 else .7) for b in range(16) for q in range(4)]); s.sections += [('they come', 0, 4), ('in step', 4, 4), ('they sing', 8, 4), ('look behind you', 12, 4)]
    N_ = [(0, 4, 24, .5, None, .9), (4, 2, 29, .5, None, .9), (6, 2, 31, .5, None, .9), (8, 4, 24, .5, None, 1), (12, 2, 29, 1, None, 1), (14, 2, 31, 2, None, 1)]; P = [(0, 1, 24, 1, 36, 1), (1, 1, 24, 2, None, 1), (2, 1, 24, 1, None, 1), (3, 1, 27, 3, None, 1), (4, 1, 30, 1, None, 1), (5, 1, 29, 2, None, 1), (6, 1, 27, 2, None, 1), (7, 1, 24, 4, None, 1), (8, 1, 24, 1, 36, 1), (9, 1, 24, 3, None, 1), (10, 1, 24, 1, None, 1), (11, 1, 27, 4, None, 1), (12, 1, 32, 2, None, 1), (13, 1, 31, 2, None, 1), (14, 1, 29, 3, None, 1), (15, 1, 26, 6, None, 1)]; C = [(0, 2, 24, 1, None, 1), (2, 2, 24, 2, None, 1), (4, 2, 29, 2, None, 1), (6, 2, 31, 3, None, 1)]
    X = notes_([(12, 0, 4, 24, .5, 36, 1), (13, 0, 2, 24, 1, None, 1), (13, 2, 2, 24, 2, None, 1), (14, 0, 1, 27, 3, None, 1), (14, 1, 1, 27, 4, None, 1), (14, 2, 2, 29, 4, None, 1), (15, 0, 2, 30, 6, None, 1), (15, 2, 2, 31, 8, None, 1)]); wub(s, 'base', -14.6, breathe(s, N_+wubs(4, P)+wubs(8, C, 2)+X, 12), lo=75, hi=1700, res=2.1, sub=1.05, growl=.6, shape=1.3); air(s, -27, N_)
    B.g.riff(4, 'C3! - - - C3 - D#3 - | F#3! - F3 - D#3! - C3 - | C3! - - - C3 - D#3 - | G#3! - G3 - F3! - D3 -'); B.g.riff(8, bars('C3! . C3! . C3! . C3! .', 'F2! . F2! . G2! . G2! .', 'C3! . C3! . C3! . D#3! .', 'F3! . F3! . G3! . G2! B2'), gate=1.0); B.g.riff(12, 'C3! - - - - - - - | . . . . . . . . | D#3! - - - F3! - - - | F#3! F#3 F#3 F#3 G3! G3 G3 B2'); B.w.riff(8, bars(hold('C4w'), 'F3w! - - - G3M! - - -', hold('C4w'), 'F4w! - - - G4! - G3M -'))
    ST = {'kick': 'x...x...x...x...', 'low': 'x...............', 'floor': '....o.......o..o'}; s.drums(B.K, 2, 2, {'low': 'x.......x.......', 'rack': '..............oo'}, None, '....TTFF', vary=False); s.drums(B.K, 4, 4, {**ST, 'rimshot': '........X.......', 'wash': 'x...x...x...x...'}, 'crash', 'SSSSTTFF', vary=False); s.drums(B.K, 8, 4, {**ST, 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'kick': 'x.x.x...x.x.x...'}, 'china', 'S.SSTTFFLLLL', vary=False); s.drums(B.K, 12, 2, {'low': 'x...............', 'stick': '........x.......'}, 'crash2', None, vary=False); s.drums(B.K, 14, 2, {'kick': 'x...x...x...x...', 'floor': 'x.x.x.x.xxxxxxxx', 'snare': '........x.x.xxxx'}, None, None, vary=False)
    zombies(s, 'forty throats', -17.6, hook(0, -4)+hook(2, -4)+hook(8, -4)+hook(10, -4), size=16, wet=.55, t60=2.6, octave=True); horns(s, 'horns', -20.5, [(b, q, l, ms) for b in (12, 13) for q, l, ms in ((0, .4, (67, 71)), (.75, .9, (67, 71)))]+[(9, 3, .8, (59, 62)), (11, 3, .8, (59, 62)), (3, 3, .7, (59, 62))])
    B.l.riff(4, 'G4n^! - - - - - D#4n - | F#4n - F4n - D#4n~ - C4n - | G4n^! - - - C5n - - - | G#4n - G4n - F4n - D4n -'); B.l.riff(8, 'D#5n~ - - - C5n - G4n - | F4n - G#4n - B4n~ - D5n - | D#5n~ - - - G5n - D#5n - | F5n - D#5n - D5n~ - B4n -'); gangs(s, 'hot', -23, [(b, q, 'hey') for b in (8, 9, 10, 11) for q in (0, 2)]+[(b, 0, 'oi') for b in (4, 5, 6, 7)]); AT['street'] = dict(step=round(s.beat, 5), horns=[s.at(12), s.at(13)], hush=[s.at(12), s.at(14)]); return s


# ================================================================== 05 THE EMBALMING BAR
@cue
def salon():
    """Psychobilly under a hair dryer. Everything the left side plays, the mirror plays back from the right: the same lick, the other way round."""
    s = loop(16, 'salon', 156, (-3, 1, 1, 1), -14.9, HOT, swing=1/6, ghosts=0); K = s.kit(level=-16.4, room=2, kick=2, snare=1.5, t60=.45); b = s.track('bass', 'base', 'growl', -16.8, .05, 'crunch', None, gain=.8, cab='bass', seed=4, feel=.003, room=0); W = {'B': 'B1n! D2n F#2n D2n B1n! D2n F#2n A#1n', 'E': 'E2n! G2n B1n G1n E1n! G1n B1n F1n', 'F': 'F#1n! A#1n C#2n A#1n F#1n! A#1n C2n C#2n', 'G': 'G1n! B1n D2n B1n G1n! B1n D2n F#1n', 'X': 'E1n! G1n B1n E1n F#1n! A#1n C#2n F#1n'}
    CH_ = 'B B B F B X B X E E B B G G F F'.split(); b.riff(0, bars(*[W[c] for c in CH_[:8]])); b.riff(8, 'E1n! . . . . . . . | . . . . F1n F1n F#1n A1n | B1n! . . . . . . . | . . . . A1n A1n G#1n G1n'); b.riff(12, bars(*[W[c] for c in CH_[12:]]))
    bag(s, 'hands slap', 'base', -21, lambda: (lambda r: [(s.at(k, q)+(1/6*s.beat if q % 1 else 0), pan((nz(r, .1, 900, 5200, .008)+.7*struck([410*r.uniform(.95, 1.05), 980], [1, .5], [.02, .01], .1, r)).astype(F)*(.9 if q % 1 else .5), .1)) for k in range(16) if k not in (8, 9, 10, 11) or (k % 2) for q in (.5, 1, 1.5, 2.5, 3, 3.5)])(rng('slap')), .2, .4)
    c = s.track('skank', 'base', 'black', -20.5, -.45, 'crunch', 'high', seed=5, strum=True, gain=.8, fx=lambda s_, y, t: y+verb(y, 'spring', 1.4, .35, 2)); O = lambda x: f'. {x}! . {x} . {x}! . {x}'; VV = {'B': 'B3w', 'E': 'E3w', 'F': 'F#3z', 'G': 'G3M'}; c.riff(0, bars(*['. E3w! . E3w . F#3z! . F#3z' if q == 'X' else O(VV[q]) for q in CH_[:8]]), gate=.4); c.riff(12, bars(*[O(VV[q]) for q in CH_[12:]]), gate=.4)
    L1, L2 = 'B3n! D4n F4n\\ E4n D4n B3n A3n B3n', 'B3n A3n B3n D4n E4n F4n/ D4n B3n!'; l = twang(s, 'left', -17.8, pan_=-.7, wet=.45, t60=1.6, amp='crunch', curve='lead', gain=1.0, seed=2); r_ = twang(s, 'right', -17.8, pan_=.7, wet=.45, t60=1.6, amp='crunch', curve='lead', gain=1.0, seed=4)
    l.riff(0, L1+' | . . . . . . . . | F#4n! A4n C5n\\ B4n A4n F#4n E4n F#4n'); r_.riff(1, L2+' | . . . . . . . . | F#4n E4n F#4n A4n B4n C5n/ A4n F#4n!'); l.riff(8, '. . . . E4n G4n A#4n\\ A4n | G4n - - - . . . . | . . . . B4n D5n F5n\\ E5n | D5n - - - . . . .'); r_.riff(8, '. . . . . . . . | . . A4n A#4n/ G4n E4n . . | . . . . . . . . | . . E5n F5n/ D5n B4n . .'); l.riff(12, 'G4n! B4n D5n B4n G4n - . . | . . . . . . . . | F#4n! A#4n C#5n A#4n E5n - . . | . . . . . . . .'); r_.riff(13, '. . G4n B4n D5n B4n G4n! - | . . . . . . . . | E5n A#4n C#5n A#4n F#4n - . .')
    for v, p, tr, sd in (('bar tenor', -.35, -5, 1), ('bar bass', .35, -17, 2), ('bar top', .0, -2, 3)): throat(s, v, -21.5 if tr != -5 else -19.5, [[q[0], q[1]*.9, (q[2] if tr != -2 else {59: 62, 66: 71, 67: 71, 62: 66, 64: 67, 61: 64, 58: 61}.get(q[2], q[2]+3)), q[3]] for q in hline(4, 'uo', tr if tr != -2 else -5)+hline(6, 'uo', tr if tr != -2 else -5)], pan_=p, glide=.05, breath=.12, vib=.3, wet=.3, t60=1.2)
    D1 = {'kick': 'x.....x.....', 'snare': 'g.gX.gg.gX.g', 'hatl': 'x.hx.hx.hx.h'}; s.drums(K, 0, 4, D1, 'crash2', None, vary=False); s.drums(K, 4, 4, {**D1, 'kick': 'x..x..x..x.x', 'ride': 'x..x.hx..x.h'}, 'wash', None, vary=False); trip(K, s, 3, 2, 'SSSTTF'); trip(K, s, 7, 2, 'S.SSTF'); [K.kit.hit(s.at(k), q, 1.05) for k in (8, 10) for q in ('kick', 'rimshot', 'stack')]; [trip(K, s, k, 2, 'K.SK.S') for k in (9, 11)]; [K.kit.hit(s.at(k, q), 'chik', .8) for k in (8, 9, 10, 11) for q in (1, 2, 3)]; s.drums(K, 12, 4, {'kick': 'x..x.xx..x.x', 'rimshot': '...X.....X..', 'open': 'x..x..x..x..'}, 'crash', None, vary=False); trip(K, s, 15, 1, 'SSSTTTFFF')
    steam(s, -27, [(b, 0, 3.6, 'h') for b in (3, 7, 15)], name='hands dryer'); bag(s, 'hands braid', 'base', -23, lambda: [(s.at(b, 0)-.05, sweep(i)) for i, b in enumerate((9, 11, 13, 15))], .2, .6); g = s.two('gtr', 'hot', -19, ('hardcore', 'crunch')); g.riff(0, bars(*['E2! . E2 . F#2! . F#2 .' if q == 'X' else {'B': 'B2! . B2b . B2! . B2b B2', 'F': 'F#2! . F#2b . F#2! . F#2b F#2'}[q] for q in CH_[:8]])); g.riff(8, 'E3! . . . . . . . | . . . . F3 F3 F#3 A3 | B2! . . . . . . . | . . . . A2 A2 G#2 G2'); g.riff(12, bars('G2! G2 G2 G2 G2! G2 G2 G2', 'G2! G2 G2 G2 G2! G2 G2 F#2', st('F#2'), 'F#2! . F#2! . F#2! F#2 A#2 C#3'))
    H = s.kit('drums2', 'hot', -21, 3, room=3, snare=2, t60=.6); s.drums(H, 0, 8, {'rimshot': '...X.....X..', 'crash2': 'x.....x.....'}, None, None, vary=False); s.drums(H, 12, 4, {'low': 'x..x..x..x..', 'china': 'x..x..x..x..'}, None, None, vary=False); ld = s.solo(stem='hot', level=-20, wet=.18); ld.riff(4, 'D5n^! - - - - - B4n - | G4n - B4n - A#4n~ - - - | F#5n^! - - - D5n - B4n - | E5n - D5n - C#5n~ - A#4n -'); ld.riff(12, 'D5n B4n G4n B4n D5n G5n~ - - | F#5n E5n D5n B4n D5n~ - - - | C#5n A#4n F#4n A#4n C#5n F#5n~ - - | A#5n% - - - F#5n% - C#5n% -'); gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (8, 10)]+[(3, 3, 'oi'), (7, 3, 'oi'), (15, 3, 'oi')]); AT['salon'] = dict(left=[s.at(k) for k in (0, 2, 12, 14)], right=[s.at(k) for k in (1, 3, 13, 15)], braid=[s.at(b) for b in (9, 11, 13, 15)], stops=[s.at(8), s.at(10)]); return s
def sweep(k): d = .55; r = rng(f'braid{k}'); u = tv(d)/d; y = nz(r, d, 500, 5200, 99)*np.sin(np.pi*u**.8)**2; p = (-1 if k % 2 else 1)*(1-2*u)*.9; return (y[:, None]*np.stack([np.sqrt((1-p)/2), np.sqrt((1+p)/2)], 1)).astype(F)


# ================================================================== 06 MALL AFTER LIFE
@cue
def mall():
    """MISTER BLISTER on ice: roller rink disco, and somebody leans on the record. When it stops he slides (bars 8 and 16), and a window goes on the next beat."""
    s = loop(16, 'mall', 122, (4, 1.5, .5, 0), -14.8, HOT, ghosts=0); s.duck = 3; B = band(s, ('crunch', 'crunch'), ('hardcore', 'crunch'), kit=dict(room=2, kick=3, snare=2, t60=.5), glevel=-21, blevel=-17.2, lead=dict(inst='black', amp='fuzz', wet=.2)); RT = [('G', 'G'), ('C', 'D'), ('G', 'G'), ('D#', 'D'), ('G', 'G'), ('C', 'D'), ('D#', 'F'), ('D', 'D')]*2
    b8 = {'G': ('G1', 'G2'), 'C': ('C2', 'C3'), 'D': ('D2', 'D3'), 'D#': ('D#2', 'D#3'), 'F': ('F2', 'F3')}; B.b.riff(0, bars(*[' '.join(f'{b8[c][0]}n! {b8[c][1]}n' for c in (x, x, y, y)) for x, y in RT]), gate=.7); cg = {'G': 'G3w', 'C': 'C4w', 'D': 'D4z', 'D#': 'D#4M', 'F': 'F4M'}; F16 = lambda c: f'{c}! . . {c} . {c}x {c}, .'.replace(f'{c}x', re.sub(r'\D$', 'x', c)); B.g.riff(0, bars(*[F16(cg[x])+' '+F16(cg[y]) for x, y in RT]), step=.25, gate=.5)
    lesl = lambda s_, y, t: chorus(y, whole(6.2, s), 1.1, 5, .5)*(1-.22*np.sin(TAU*whole(6.2, s)*t))[:, None].astype(F)+verb(y, 'hall', 1.8, .4, 3); ML.organ(s, 'rink organ', 'base', -14.2, [(0, htext('12', tr=3, end=''), .5, 0), (2, 'G4n - A#4n D5n - A#4n G4n - | D#5n - D5n A#4n - A4n F#4n -', .5, 0), (4, htext('12', tr=3, end=''), .5, 0), (6, 'A#4n - G4n A#4n - C5n A4n C5n | D5n - - - - - - -', .5, 0), (8, htext('12', tr=3, end=''), .5, 0), (12, htext('12', tr=3, end=''), .5, 0), (14, 'D#5n - A#4n G4n F5n - C5n A4n | D5n - C5n A4n F#4n - D4n -', .5, 0)], .1, gain=.9, fx=lesl); ML.organ(s, 'rink chords', 'base', -24.5, [(0, bars(*[f'. {c1} . {c1} . {c2} . {c2}' for x, y in RT for c1, c2 in (({'G': 'G4w', 'C': 'C4w', 'D': 'D4M', 'D#': 'D#4M', 'F': 'F4M'}[x], {'G': 'G4w', 'C': 'C4w', 'D': 'D4M', 'D#': 'D#4M', 'F': 'F4M'}[y]),)]), .5, 0)], -.4, fx=lesl)
    D1 = {'kick': 'x...x...x...x...', 'open': '..x...x...x...x.', 'hat': 'x..xx..xx..xx..x', 'snare': '....X.......X...'}; s.drums(B.K, 0, 8, D1, 'crash', None, vary=False); s.drums(B.K, 8, 8, {**D1, 'rimshot': '....X.......X...', 'rack': '..............oo', 'crash2': 'x.......x.......'}, 'crash2', None, vary=False); claps(s, 'base', -25, [(b, q) for b in range(16) for q in (1, 3)])
    w8 = {'G': 31, 'C': 24, 'D': 26, 'D#': 27, 'F': 29}; wub(s, 'base', -16.4, breathe(s, [(b*4+q, 1, w8[c], r_, None, 1) for b, (x, y) in enumerate(RT) if b >= 8 for q, c, r_ in ((0, x, 1), (1, x, 2), (2, y, 1), (3, y, 4))], 7), lo=85, hi=1700, res=2.0, sub=.8, growl=.6)
    B.w.riff(0, bars(*[f'{x}! - - {x} - {x} {y} -' for x, y in [(a if len(a) > 2 else a, z) for a, z in [({'G': 'G2', 'C': 'C3', 'D': 'D3', 'D#': 'D#3', 'F': 'F3'}[p], {'G': 'G2', 'C': 'C3', 'D': 'D3', 'D#': 'D#3', 'F': 'F3'}[q]) for p, q in RT]]])); B.l.riff(8, 'D5n^! - - - - - A#4n - | C5n - D#5n - D5n~ - A4n - | G5n^! - - - F5n - D5n - | D#5n - G5n - F#5n~ - - - | D5n^! - - - G5n - A#5n - | G5n - D#5n - D5n~ - C5n - | A#4n - D#5n - C5n - F5n - | F#5n% - A5n% - C6n% - - -')
    sp = tapestop(s, [(s.at(b, 1), s.at(b+1)) for b in (7, 15)]); s.make('hands glass', 'base', -19, lambda s_, n, t: lay(n, [(s.at(b), glass(b)*v) for b, v in ((0, 1), (8, 1), (4, .35), (12, .35))], s_)); gangs(s, 'hot', -23, [(b, q, 'hey') for b in (8, 9, 10, 11, 12, 13) for q in (0,)]+[(3, 3, 'oi'), (11, 3, 'oi')]); AT['mall'] = dict(slide=[list(q) for q in sp], glass=[0.0, s.at(8)], crack=[s.at(4), s.at(12)]); return s


# ================================================================== 07 UNDERTAKING
@cue
def chain():
    """Sixty seconds of THE CHAIN GUITAR. The band is the cold layer; the hot layer is the solo, so it can roar when he pulls the trigger."""
    s = loop(42, 'chain', 168, (1.5, 1, .5), -14.5, -18.3, ghosts=.25); B = Band(s, ('hardcore', 'saw+crunch'), ('crunch', 'hardcore'), stems=('base', 'base', 'hot'), wlevel=-23.5, llevel=-18, kit=dict(room=2, kick=2.5, snare=2.5, toms=2, t60=.5), lead=dict(inst='green', amp='saw', wet=.16, dly=.75), glevel=-19.8); A = 'E2! E2 E2 E2 G2! - A2 . | A#2! - A2 G2 . E2 D2 . | E2! E2 E2 E2 G2! - A2 . | B2! - A#2 A2 G2! - D2 D#2'; A2 = 'A2! A2 A2 A2 C3! - D3 . | D#3! - D3 C3 . A2 G2 . | A2! A2 A2 A2 C3! - D3 . | B2! B2 B2 B2 D#3! - F#3 -'; C = bars(st('E3'), half('A2', 'B2'), st('E3'), half('C3', 'B2'))
    P1 = {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}; P2_ = {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}; B.hits(0, 'x.......x.......', 'kick floor'); B.hits(1, 'x...........xxxx', 'kick rimshot crash')
    B.sec(2, 8, A, 'low', P1, None, None, name='riff'); B.sec(10, 8, A2, 'low', {**P1, 'kick': 'x.x...x.x.x...x.', 'floor': '..............x.'}, None, None, name='up the pipe', f='SSSSTTFF', crash='crash2'); B.sec(18, 8, C, 'low', P2_, bars(st('E4w'), 'A3w! A3w A3w A3w B3M! B3M B3M B3M', st('E4w'), 'C4M! C4M C4M C4M B3M! B3M B3M B3M'), None, name='they know it', f='S.S.SSTTFFLL')
    B.sec(26, 8, 'E2! - - - . . . . | A#2! - A2 - G2! - E2 - | E2! - - - . . . . | D3! - C3 - B2! - D#2 -', None, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'china': 'x...x...x...x...'}, None, None, name='the bend', f='SSSSSSSSSSSS', crash='china'); B.sec(34, 7, bars(A, A.split(' | ')[0], A.split(' | ')[1], A.split(' | ')[2]), 'low', {**P1, 'kick': 'x.x.x.x.x.x.x.x.'}, None, None, f=None, name='daylight'); B.g.riff(41, 'B2! . B2! . B2! . . .'); B.b.riff(41, 'B1n! . B1n! . B1n! . . .'); B.hits(41, 'x...x...x.......', 'kick rimshot crash crash2'); fill(B.K, 41, 'SSFF', 3)
    wub(s, 'base', -15.4, breathe(s, wubs(26, [(0, 1, 28, 2, None, 1), (1, 1, 28, 4, None, 1), (2, 1, 40, 1, 28, 1), (3, 1, 28, 3, None, 1), (4, 2, 34, 3, None, 1), (6, 1, 31, 4, None, 1), (7, 1, 28, 6, None, 1), (8, 1, 28, 2, None, 1), (9, 1, 28, 6, None, 1), (10, 1, 40, 1, 28, 1), (11, 1, 28, 3, None, 1), (12, 2, 38, 3, None, 1), (14, 1, 35, 4, None, 1), (15, 1, 27, 6, None, 1)], 2), 8), hi=1800, growl=.7, res=2.1)
    choir_(s, 'gang hook', -15.2, [(b, q, l, (m,)) for b, q, l, m in hook(18)+hook(22)], size=9, wet=.25, t60=1.0); mot = [(0, .5, 33), (2, .6, 35), (4, 3.2, 40)]+[(8+k*16+q, l, m) for k in (0, 1) for q, l, m in ((0, 1.9, 40), (2, 1, 43), (3, .5, 45), (4, 1, 46), (8, 1.9, 40), (10, 1, 43), (12, 1.5, 47))]+[(104+k*16+q, l, m) for k in (0, 1) for q, l, m in ((0, 1.9, 28), (2, 1, 40), (4, 1.9, 34), (6, 1.9, 31), (8, 1.9, 28), (10, 1, 40), (12, 1.9, 38), (14, 1.9, 35))]+[(136+q, l, m) for q, l, m in ((0, 2, 40), (4, 2, 46), (8, 2, 40), (12, 2, 47), (16, 2, 40), (20, 2, 46), (24, 3.5, 40))]; motor(s, 'motor', -22, mot)
    l = B.l; l.riff(1, '. . . . . . B4n/ -'); l.riff(2, 'E5n^! - - - - - D5n B4n | A#4n - A4n - G4n - E4n - | G4n/ B4n E5n - G5n^! - - - | F#5n - E5n - D#5n~ - - - | B5n^! - - - - - G5n E5n | A#5n\\ - A5n - G5n - E5n - | D5n E5n G5n E5n D5n B4n A4n G4n | F#4n - A4n - B4n^! - - -')
    s16 = lambda t: bars(*[' '.join(q.split()) for q in t.split('|')]); l.riff(10, s16('A4n C5n E5n C5n A4n C5n E5n C5n A5n E5n C5n E5n A5n E5n C5n A4n | D#5n - D5n - C5n - A4n - G4n - A4n - C5n - D5n - | A4n C5n E5n C5n A5n C5n E5n C5n C6n A5n E5n C5n A5n E5n C5n A4n | B5n^ - - - - - - - F#5n - D#5n - B4n - - - | E5n E5n E5n E5n G5n G5n E5n E5n A5n A5n E5n E5n C6n C6n A5n A5n | D#6n\\ - D6n - C6n - A5n - G5n - E5n - D5n - C5n - | A5n^ - - - - - A5n^ - - - - - E5n - G5n - | F#5n% - - - - - - - B5n% - - - - - - -'), step=.25)
    l.riff(18, bars(htext('12', tr=12).replace('E5n', 'E5n!'), 'G5n E5n B4n E5n G5n B5n~ - -', 'C6n - B5n G5n F#5n - D#5n -', htext('12', tr=12), 'B5n^! - - - G5n - E5n -', 'E5n% - G5n% - F#5n% - B5n% -')); l.riff(26, 'E4n^! - - - - - - - | . . A#4n - A4n - G4n - | E5n* - - - G5n* - - - | D5n - C5n - B4n~ - - - | E5n^! - - - - - - - | A#5n - A5n - G5n - E5n - | B5n* - - - D6n* - - - | D6n% - C6n% - B5n% - D#6n% -')
    l.riff(34, s16('E5n G5n B5n G5n E5n G5n B5n G5n E6n B5n G5n B5n E6n B5n G5n E5n | A#5n - A5n - G5n - E5n - D5n - E5n - G5n - A5n - | B5n G5n E5n G5n B5n G5n E5n G5n D6n B5n G5n B5n D6n B5n G5n E5n | D#6n - B5n - F#5n - D#5n - B4n - D#5n - F#5n - A5n - | E6n^! - - - - - - - - - D6n - B5n - G5n - | A#5n A#5n A5n A5n G5n G5n E5n E5n D5n D5n E5n E5n G5n G5n A5n A5n | B5n^! - - - - - - - - - - - - - - -'), step=.25); l.riff(41, 'D#6n! . B5n! . F#6n^! - - -')
    motor(s, 'motor lead', -25, [(b*4+q, l_, m) for b, q, l_, m in [(2, 0, 3, 52), (6, 0, 3, 59), (13, 0, 3, 59), (16, 0, 2.5, 57), (25, 0, 4, 59), (30, 0, 3.8, 52), (38, 0, 2.5, 64), (40, 0, 3.8, 59)]], stem='hot', idle=0, pan_=-.2); gangs(s, 'base', -24, [(b, 0, 'hey') for b in (18, 20, 22, 24)]+[(41, q, 'oi') for q in (0, 1, 2)]); AT['chain'] = dict(cord=[0.0, s.at(0, 2)], roars=[s.at(1)], hook=[s.at(18), s.at(26)], bend=[s.at(26), s.at(34)], stop=[s.at(41, q) for q in (0, 1, 2)]); return s


# ================================================================== 08 HEARSE, HEARSE
@cue
def hearse():
    """178, a hill, and a windshield full of fans. Two laps are the hundred seconds of the drive. The wipers get four bars of their own."""
    s = loop(37, 'hearse', 178, (.5, 1, .5), -14.3, HOT, ghosts=0); B = band(s, ('crunch', 'hardcore'), ('crunch', 'hardcore'), kit=dict(room=3, kick=2, snare=2.5, toms=3, t60=.6), lead=dict(inst='black', wet=.16), glevel=-20.6, blevel=-17.4); tw = twang(s, 'twang', -15.6, pan_=.12, wet=.62, t60=2.0, amp='crunch', curve='lead', gain=1.1, feel=.002); V = bars('G2n! . G2n A#2n . G2n C3n .', 'C#3n! . C3n . A#2n . G2n F2n', 'G2n! . G2n A#2n . G2n D3n .', 'D#3n! - D3n . C3n . A2n F#2n'); T = lambda n, l=8: f'{n}n%'+' -'*(l-1)
    tw.riff(0, 'G2n! G2n G2n G2n G2n G2n G2n G2n | A#2n! A#2n A#2n A#2n A#2n A#2n A#2n A#2n | C3n! C3n C3n C3n C#3n C#3n C#3n C#3n | D3n! D3n D3n D3n F#3n F#3n A3n C4n'); tw.riff(4, V+' | '+V); S1 = {'kick': 'x...x...x...x...', 'snare': '....X..X....X...', 'ride': 'x.h.x.h.x.h.x.h.'}; S2 = {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}; TM = {'floor': 'x.xxx.xxx.xxx.xx', 'kick': 'x...x...x...x...', 'rack': '......x.......x.'}
    s.drums(B.K, 0, 4, TM, 'crash', 'SSTTFFLL', vary=False); GV = bars('G2! . . G2 . . G2 .', '. . A#2! - . . A2 .', 'G2! . . G2 . . G2 .', 'D#3! - D3 . C3 . A2 F#2'); B.sec(4, 8, GV, bars('G1n! G1n G1n A#1n A#1n G1n C2n C2n', 'C#2n! C#2n C2n C2n A#1n A#1n G1n F1n', 'G1n! G1n G1n A#1n A#1n G1n D2n D2n', 'D#2n! D#2n D2n D2n C2n C2n A1n F#1n'), S1, bars('G3w! . . G3w . . G3w .', '. . A#3M! - . . A3! .', 'G3w! . . G3w . . G3w .', 'D#4M! - D4M . C4w . D4M .'), None, f='S..S..SS', name='down the hill')
    TU = lambda tr: bars(*[T(nm(m+tr), 8) if isinstance(m, int) else ' '.join(f'{nm(a+tr)}n%'+' -'*(l-1) for a, l in m) for m in (74, ((72, 4), (69, 4)), 70, ((75, 4), (74, 4)), 79, ((75, 4), (74, 4)), ((72, 4), (75, 4)), ((74, 8),))]); C0 = lambda tr: bars(*[st(nm(a+tr)) if isinstance(a, int) else half(nm(a[0]+tr), nm(a[1]+tr)) for a in (43, (48, 50), 43, (51, 50), 43, (48, 50), (48, 51), 50)]); CW = lambda tr: bars(*[st(nm(a+tr)+k) if isinstance(a, int) else half(nm(a[0]+tr)+k[0], nm(a[1]+tr)+k[1]) for a, k in ((55, 'w'), ((60, 62), 'wM'), (55, 'w'), ((63, 62), 'MM'), (55, 'w'), ((60, 62), 'wM'), ((60, 63), 'wM'), (62, 'M'))])
    def TH(tr): x, h = TU(tr).split(' | '), htext('12', tr=3+tr, ex='%', end='').split(' | '); return bars(*h, *x[2:4], *h, *x[6:8])      # the twang has the hook, the lead sits an octave above it
    B.sec(12, 8, C0(0), 'low', S2, CW(0), bars(htext('12', tr=15), 'D5n^! - - - - - A#4n G4n', 'D#5n - G5n - F#5n~ - D5n -', htext('12', tr=15), 'C5n - D#5n - G5n - D#5n -', 'D5n% - - - F#5n% - A5n% -'), crash='crash2', name='side by side', f='SSTTFFLL'); tw.riff(12, TH(0))
    # wipers: everybody holds his breath
    bag(s, 'hands wipers', 'base', -20, lambda: [(s.at(b, q), wiper(i)) for i, (b, q) in enumerate((b, q) for b in range(20, 24) for q in (0, 1, 2, 3))], .2, .5); B.b.riff(20, 'G1n! . . . G1n . A#1n . | C2n! . . . D2n . . . | G1n! . . . G1n . A#1n . | C2n! . D2n . D#2n . E2n F2n'); [B.K.kit.hit(s.at(b, q), n, v) for b in range(20, 24) for q, n, v in ((0, 'kick', 1), (1, 'stick', .9), (3, 'stick', .9), (2, 'kick', .7))]; horns(s, 'horns', -17.8, [(b, q, l*.85, (m, m-12)) for b, q, l, m in hook(20, 3)+hook(22, 3)], p=.5)
    B.sec(24, 4, bars('G2! G2 G2 G2 G2 G2 G2 G2', 'A#2! A#2 A#2 A#2 A#2 A#2 A#2 A#2', 'C3! C3 C3 C3 C#3! C#3 C#3 C#3', 'D3! . D3! . E3! . E3! .'), 'low', TM, None, None, f='SSSSSSSS', crash='china', name='coffin on the roof'); tw.riff(24, 'G3n! G3n D4n G3n A#3n G3n D4n G3n | A#3n! A#3n F4n A#3n D4n A#3n F4n A#3n | C4n! C4n G4n C4n C#4n C#4n G4n C#4n | D4n! . D4n! . E4n! . E4n! .')
    B.sec(28, 8, C0(2), 'low', {**S2, 'kick': 'x.x.x.x.x.x.x.x.', 'snare': '..x...x...x...x.', 'rimshot': '................'}, CW(2), bars(htext('12', tr=17), 'E5n^! - - - - - C5n A4n', 'F5n - A5n - G#5n~ - E5n -', htext('12', tr=17), 'D5n - F5n - A5n - F5n -', 'E5n% - - - G#5n% - B5n% -'), crash='crash', f='S.S.S.S.', name='the stadium lights'); tw.riff(28, TH(2)); B.l.riff(36, '. . . . . . F#5n/ -'); B.l.riff(0, 'G5n~ - - - - - - -'); B.g.riff(36, 'D3! . . D3! . . D3! .'); B.b.riff(36, 'D2n! . . D2n! . . D2n! .'); tw.riff(36, 'F#4n! . . F#4n! . . F#4n! .'); B.hits(36, 'x.....x.....x...', 'kick rimshot crash'); horns(s, 'horn stop', -23, [(36, 3, .9, (62, 66))]); ML.organ(s, 'organ', 'base', -22.5, [(4, bars(*(['. G4w . G4w . G4w . G4w', '. A#3M . A#3M . A3d . A3d', '. G4w . G4w . G4w . G4w', '. D#4M . D4M . C4w . D4M']*2)), .5, 0), (12, bars(*['. G4w . G4w . G4w . G4w', '. C4w . C4w . D4M . D4M']*3), .5, 0), (28, bars(*['. A4w . A4w . A4w . A4w', '. D4w . D4w . E4M . E4M']*3), .5, 0)], -.4); gangs(s, 'hot', -24, [(b, 0, 'hey') for b in (12, 14, 16, 18, 28, 30, 32, 34)]); AT['hearse'] = dict(wipers=[s.at(20), s.at(24)], wipe=round(s.beat, 5), roof=[s.at(24), s.at(28)], lights=s.at(28), stop=[s.at(36, q) for q in (0, 1.5, 3)], laps=2, twoLaps=round(2*s.L, 3)); return s
def wiper(i):
    """Rubber over wet glass, there and back, and the little knock at the end."""
    d = .30; r = rng(f'wiper{i}'); t = tv(d); u = t/d; f = (620+260*u if i % 2 == 0 else 900-300*u)*(1+.03*np.sin(TAU*38*t)); y = np.tanh(3*np.sin(TAU*np.cumsum(f)/SR))*.35*np.sin(np.pi*u)**.6*(.6+.4*np.sin(TAU*61*t))+nz(r, d, 1500, 6000, 99)*np.sin(np.pi*u)*.25; y = np.r_[y, np.zeros(int(.06*SR))]; k = nz(r, .06, 200, 1400, .012)*.9; y[-len(k):] += k; p = (-1+2*np.linspace(0, 1, len(y)))*(1 if i % 2 == 0 else -1)*.8; return (y[:, None]*np.stack([np.sqrt((1-p)/2), np.sqrt((1+p)/2)], 1)).astype(F)


# ================================================================== 09 GATE CRASH
@cue
def gate():
    """A queue of a thousand shuffles forward, a turnstile that counts, a church organ in a football ground. Glam in twelve, bell on every fourth bar."""
    s = loop(16, 'gate', 112, (4, 1, .5, 0), -14.8, HOT, ghosts=0); B = band(s, ('saw+crunch', 'hardcore'), ('crunch', 'crunch'), kit=dict(room=5, kick=2.5, snare=3, toms=2, t60=1.0), glevel=-20.2, blevel=-17.6, lead=dict(inst='black', wet=.2)); T3 = 1/3; X = lambda r, q: f'{r}! - {r} {r}! - {r} {r}! - {r} {q}! - {q}'; R = bars(X('F#2', 'A2'), X('F#2', 'E2'), 'F#2! - F#2 F#2! - F#2 C3! - B2 A2! - F#2', 'B2! - - A2! - - G#2! - - F2! - -'); C = bars('F#2! - - F#2 - F#2 F#2! - - F#2 - F#2', 'B2! - - B2 - B2 C#3! - - C#3 - C#3', 'F#2! - - F#2 - F#2 F#2! - - A2 - A2', 'D3! - - D3 - D3 C#3! - - C#3 - F2')
    B.sec(0, 4, R, 'low', None, None, None, f=None, step=T3, name='queue'); B.sec(4, 4, C, 'low', None, None, None, f=None, step=T3, name='the organ'); B.sec(8, 4, R, None, None, None, None, f=None, step=T3, name='under the gate'); B.sec(12, 4, C, 'low', None, None, None, f=None, step=T3, name='open')
    DG = {'kick': 'x..x.xx..x.x', 'rimshot': '...X.....X..', 'floor': 'x..x..x..x..'}; s.drums(B.K, 0, 4, {'kick': 'x..x..x..x..', 'floor': 'x..o..x..o..', 'rimshot': '...X.....X..'}, 'crash', None, vary=False); s.drums(B.K, 4, 4, {**DG, 'open': 'x..x..x..x..'}, 'crash2', None, vary=False); s.drums(B.K, 8, 4, {'kick': 'x.....x....x', 'rimshot': '......X.....', 'wash': 'x..x..x..x..'}, 'china', None, vary=False); s.drums(B.K, 12, 4, {**DG, 'kick': 'x.xx.xx.xx.x', 'crash2': 'x.....x.....'}, 'crash', None, vary=False); [trip(B.K, s, b, 2, f) for b, f in ((3, 'SSSTTF'), (7, 'S.STTF'), (11, 'SSSSSS'), (15, 'SSTTFF'))]
    HK = lambda b, tr=2: [(b2, q, l*.92, (m, m-12, *((m-5 if (m-tr) % 12 in (4, 11) else m-4),)), None) for b2, q, l, m in hook(b, tr)]; PD = lambda b: [(b, 0, 3.8, (54, 61, 66), 42), (b+1, 0, 1.9, (54, 59, 62), 47), (b+1, 2, 1.9, (53, 56, 61), 49)]; pipe(s, 'pipe hook', -14, HK(4)+HK(6)+HK(12)+HK(14)); pipe(s, 'pipe chords', -23, PD(4)+PD(6)+PD(12)+PD(14)+[(8, 0, 7.6, (54, 57, 61, 66), 30), (10, 0, 7.6, (53, 56, 60, 66), 29)], wet=.7); tolls(s, -20, [(b, 0, 54, 4.2, 1) for b in (0, 4, 8, 12)]); metal(s, -23.5, [(b, q, 'Ratchet', 1.0, .8, .22) for b in range(16) for q in (1, 3)]+[(b, q+2/3, 'Brake Drum', .7, .5, .25) for b in range(16) for q in (1, 3)], name='hands turnstile')
    steps(s, -23.5, [(b, q, .8) for b in range(16) for q in range(4)], feet=8); wub(s, 'base', -15.6, breathe(s, wubs(8, [(0, 1, 30, 1, None, 1), (1, 1, 30, 3, None, 1), (2, 1, 30, 1, None, 1), (3, 1, 33, 3, None, 1), (4, 1, 30, 1, None, 1), (5, 1, 30, 3, None, 1), (6, 1, 30, 1, None, 1), (7, 1, 28, 6, None, 1), (8, 1, 30, 1, 42, 1), (9, 1, 30, 3, None, 1), (10, 1, 36, 3, None, 1), (11, 1, 33, 3, None, 1), (12, 1, 35, 3, None, 1), (13, 1, 33, 3, None, 1), (14, 1, 32, 6, None, 1), (15, 1, 29, 6, None, 1)]), 13, ('gtr', 'pipe chords')), hi=1900, growl=.8, lo=70, sub=.9, shape=1.6)
    ha = lambda b: [[b*4+2+k/3, .24, 73-k-(k > 2), 'a>'] for k in range(6)]; throat(s, 'laugh', -21, ha(3)+ha(7)+ha(11)+[[62+k/3, .24, 66+k, 'a^'] for k in range(6)], breath=.25, glide=.02, wet=.5, t60=1.6, vib=0, drive=2.2, pan_=.3); B.w.riff(4, bars(hold('F#3w'), 'B3w! - - - C#4M! - - -', hold('F#3w'), 'D4M! - - - C#4M! - - -')); B.w.riff(12, bars(hold('F#3w'), 'B3w! - - - C#4M! - - -', hold('F#3w'), 'D4M! - - - C#4M! - - -'))
    B.l.riff(0, 'C#5n^! - - - - - A4n F#4n | . . . . . . . . | C#5n^! - - - F#5n - - - | D5n - C#5n - B4n - G#4n -'); B.l.riff(8, 'F#4n^! - - - - - - - | . . . . C5n - B4n A4n | F#5n^! - - - - - C#5n - | D5n% - C#5n% - B4n% - F5n% -'); B.l.riff(12, 'A5n~ - - - F#5n - C#5n - | D5n - F#5n - F5n~ - C#5n - | A5n~ - - - C#6n - A5n - | F#5n - D5n - C#5n% - F5n% -'); gangs(s, 'hot', -22.5, [(b, q, 'hey') for b in (0, 1, 2, 4, 5, 6, 12, 13, 14) for q in (1, 3)]); AT['gate'] = dict(bell=[s.at(b) for b in (0, 4, 8, 12)], turnstile=[s.at(b, q) for b in range(16) for q in (1, 3)], organ=[[s.at(4), s.at(8)], [s.at(12), s.L]], laugh=[s.at(b, 2) for b in (3, 7, 11)]); return s


# ================================================================== 10 ENCORE OF THE DEAD
@cue
def boss1():
    """THE EARWORM comes out of the ground in loops and hums. In every fourth bar the wave runs round the stadium; where it ends, on the next beat, he strikes."""
    s = loop(12, 'boss1', 84, (7.5, 1.5, .5, -.5), -15, -18.6, ghosts=.1); s.lowcut = 0; s.lowduck = 5; B = band(s, ('saw+hardcore', 'saw+crunch'), ('hardcore', 'crunch'), kit=dict(room=6, kick=3, snare=3, toms=3, t60=1.2), glevel=-19.8, lead=dict(inst='black', wet=.26)); R = 'E2! - - - - - F2 E2 | A#2! - - A2 - - G2 F2 | E2! - - - - - F2 E2 | . . . . . . . .'; R2 = 'E2! . E2 . F2! - E2 . | A#2! . A#2 . A2! - F2 . | E2! . E2 . G2! - A#2 . | . . . . . . . .'
    B.g.riff(0, R); B.g.riff(4, R); B.g.riff(8, R2); W = lambda a, b, c: [(0, 2, 28, .5, 40, 1), (2, 1, 28, 2, None, 1), (3, .5, 29, 0, None, 1), (3.5, .5, 28, 0, None, 1), (4, 1.5, 34, 1, None, 1), (5.5, 1.5, 33, a, None, 1), (7, .5, 31, 0, None, 1), (7.5, .5, 29, 0, None, 1), (8, 2, 28, .5, 40, 1), (10, 1, 28, b, None, 1), (11, .5, 29, 0, None, 1), (11.5, .5, 28, 0, None, 1), (12, 1, 28, 2, None, .55), (13, 1, 29, 3, None, .7), (14, 1, 31, 4, None, .85), (15, .9, 34, c, None, 1)]
    N_ = wubs(0, W(2, 3, 6))+wubs(4, W(4, 4, 6))+wubs(8, W(3, 6, 8)); wub(s, 'base', -13.2, breathe(s, N_, 13, ('gtr', 'wall', 'he hums low')), lo=65, hi=2000, res=2.25, sub=1.0, growl=.85, shape=1.6); air(s, -26, N_); ST = {'kick': 'x.....x...x.....', 'low': 'x...............', 'rimshot': '........X.......', 'china': 'x...x...x...x...'}
    for b0, d_ in ((0, ST), (4, {**ST, 'floor': '..............xx'}), (8, {**ST, 'kick': 'x..x..x.x.xx....', 'crash2': 'x.......x.......'})): s.drums(B.K, b0, 3, d_, 'crash', None, vary=False); [B.K.kit.hit(s.at(b0+3, k/4), 'floor' if k % 2 else 'low', .2+.05*k) for k in range(4, 16)]
    throat(s, 'he hums', -18.6, hline(0, 'u', -12)+hline(4, 'u', -12)+hline(8, 'uo', -12), breath=.12, vib=.7, glide=.13, wet=.7, t60=3.4, drive=2.0); whale(s, 'he hums low', -21, [[b, l, m-12, '~'] for b, l, m, e in hline(0, 'u', -12)+hline(4, 'u', -12)], wet=.3, sub=.5, growl=.7); olas(s, -17.4, [(b, 0, 4) for b in (3, 7, 11)]); zombies(s, 'stands', -16.8, hook(4)+hook(8), stem='hot', size=12, wet=.7, t60=3.0, octave=True)
    B.w.riff(0, 'E3! - - - - - - - | A#3! - - A3 - - - - | E3! - - - - - - - | E3w% - - - F3% - - -', n=8); B.w.riff(8, 'E3w! . E3w . F3M! - E3w . | A#3! . A#3 . A3! - F3 . | E3w! . E3w . G3M! - A#3 . | E3w% - - - F3% - A#3% -'); B.l.riff(4, 'B4n^! - - - - - - - | A#4n - A4n - G4n~ - F4n - | E5n^! - - - - - D5n B4n | A#4n% - - - F5n% - - -'); B.l.riff(8, 'E5n^! - - - F5n - E5n - | A#5n\\ - A5n - G5n - F5n - | E5n~ - - - G5n - B5n - | A#5n% - - - - - - -'); tolls(s, -23, [(b, 0, 52, 4.5, 1) for b in (0, 4, 8)]); gangs(s, 'hot', -22.5, [(b, 0, 'hey') for b in (0, 1, 2, 4, 5, 6, 8, 9, 10)]); AT['boss1'] = dict(wave=[[s.at(b), s.at(b+1)] for b in (3, 7, 11)], strike=[0.0, s.at(4), s.at(8)], hums=[[s.at(b), s.at(b+2)] for b in (0, 4, 8)]); return s


@cue
def boss2():
    """He eats the stage. Eight bars of horror punk, four bars where everything is swallowed, eight bars where he spits it out again, one tower per hit."""
    s = loop(20, 'boss2', 150, (4, 1.5, .5), -14.5, HOT, ghosts=.15); B = band(s, ('hardcore', 'saw+hardcore'), ('hardcore', 'crunch'), kit=dict(room=4, kick=3, snare=2.5, toms=3, t60=.8), lead=dict(inst='black', wet=.18)); R = bars('B2! B2 . B2 D3! - C#3 B2', 'F3! - E3 . D3! - C#3 A#2', 'B2! B2 . B2 D3! - C#3 B2', 'G3! - F#3 . E3! - D3 A#2')
    B.sec(0, 8, R, 'low', {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'crash2': 'x.......x.......', 'hatl': '..x...x...x...x.'}, up8(R), 'F#5n^! - - - - - D5n B4n | F5n - E5n - D5n - C#5n - | B5n^! - - - F#5n - D5n - | G5n - F#5n - E5n - C#5n - | F#5n^! - - - - - D5n F#5n | B5n - A#5n - F#5n - E5n - | D6n^! - - - B5n - F#5n - | A#5n% - - - C#6n% - - -', name='encore', f='SSTTFFLL')
    B.g.riff(8, 'B2! - - - - - - - | A#2! - - - - - - - | A2! - - - - - - - | G2! - - - F#2! - . .'); sucks(s, -17, [(8, 0, 14.5)]); [B.K.kit.hit(s.at(8, k/2), 'low' if k % 4 == 0 else 'floor', .95-.022*k) for k in range(26)]; wub(s, 'base', -14.8, breathe(s, wubs(8, [(0, 2, 35, 1, 47, 1), (2, 2, 35, 1.5, None, 1), (4, 2, 34, 2, None, 1), (6, 2, 34, 2.5, None, 1), (8, 2, 33, 3, None, 1), (10, 2, 33, 4, None, 1), (12, 1, 31, 6, None, 1), (13, 1, 30, 8, None, 1), (14, .5, 30, 0, 42, .8)])+wubs(12, [(0, 1.5, 23, 0, 35, 1), (1.5, 1.5, 23, 2, None, 1), (3, 1, 26, 4, None, 1), (4, 1.5, 29, 0, 41, 1), (5.5, 1.5, 28, 2, None, 1), (7, 1, 25, 4, None, 1), (8, 1.5, 23, 0, 35, 1), (9.5, 1.5, 23, 3, None, 1), (11, 1, 26, 6, None, 1), (12, 1.5, 31, 0, 43, 1), (13.5, 1.5, 30, 3, None, 1), (15, 1, 22, 8, None, 1)], 2), 8), lo=80, hi=1800, res=2.1, sub=1.0, growl=.7)
    zombies(s, 'swallowed', -20, hook(8, -5, stretch=1.0)+[(10, 0, 3.5, 57), (11, 0, 2.2, 54)], size=12, wet=.6, t60=2.4, octave=True, fall=5); SP = 'B2! - . B2! - . D3! - | F3! - . E3! - . C#3! - | B2! - . B2! - . D3! - | G3! - . F#3! - . A#2! -'; HT = {'kick': 'x.....x.....x...', 'low': 'x.....x.........', 'rimshot': '......X.....X...', 'china': 'x.....x.....x...', 'hatl': 'x.x.x.x.x.x.x.x.'}
    B.sec(12, 4, SP, None, HT, up8(SP), 'F#5n~ - - - - - - - | . . F5n - E5n - C#5n - | F#5n^ - - - B5n - - - | A#5n% - - - F#5n% - C#5n% -', f='SSSSTTTT', crash='crash', name='he spits', vel=1.0); B.sec(16, 4, SP, None, {**HT, 'kick': 'x.x.x.x.x.x.x.x.', 'crash2': '....x.......x...'}, up8(SP), 'B5n^! - - - F#5n - D5n - | F5n - E5n - C#5n - A#4n - | D5n - F#5n - B5n - D6n - | C#6n% - - - A#5n% - F#5n% -', f='S.S.SSSS', crash='crash2', name='faster')
    sp = tapestop(s, [(s.at(11, 2.5), s.at(12))], spare=('hands current', 'gang')); horns(s, 'towers', -22, [(b, q, .7, (59, 65)) for b in (12, 14, 16, 18) for q in (0, 1.5)]); metal(s, -21, [(b, q, 'Brake Drum', .5, 1, .5) for b in range(12, 20) for q in (0, 1.5)], name='hands towers'); gangs(s, 'hot', -22.5, [(b, 3, 'oi') for b in (1, 3, 5, 7)]+[(b, 0, 'hey') for b in range(12, 20)]); AT['boss2'] = dict(swallow=[s.at(8), s.at(12)], gulp=s.at(11, 2.5), spit=[s.at(b, q) for b in range(12, 20) for q in (0, 1.5, 3)]); return s


# ================================================================== 11 OUT OF MY HEAD
def back(bar, tr=0): return [(bar, 8-q-l, l*.92, m+tr) for q, l, m in HOOK][::-1]
@cue
def boss3():
    """Inside somebody's ear. The tune runs backwards here. Pull on one, breathe on three: hand over hand, one more thing holds on to him every four bars."""
    s = loop(12, 'boss3', 76, (7, 1.5, .5, 0, 0, 0, -1, -1, -2), -15.8, ghosts=0); s.lowcut = 0; s.lowduck = 4; heart(s, -19, [(b, q, 1 if q == 0 else .75) for b in range(12) for q in (0, 2)], gap=.4, f=42); bones_(s, -18.5, [(b, q, m, .95) for b, q, l, m in back(0)+back(2)+back(4)+back(6)+back(8)+back(10)]+[(b, q, 52, .7) for b in range(4, 12) for q in (.5, 1.5, 2.5, 3.5)], wet=.35)
    T_ = [(b*4+q, 2, m, 1 if q == 0 else 2, (m-5 if q == 0 else None), 1 if q == 0 else .6) for b, m in enumerate((28, 28, 33, 35, 28, 28, 33, 35, 28, 31, 33, 35)) for q in (0, 2)]; T_ = [x if x[0] < 32 else (x[0], x[1], x[2], 3 if x[3] == 2 else 1.5, x[4], x[5]) for x in T_]; wub(s, 'base', -13.8, breathe(s, T_, 12, ('gtr', 'heave')), lo=60, hi=1700, res=2.1, sub=1.1, growl=.75, glide=.2, shape=1.6); air(s, -24, T_)
    zombies(s, 'heave', -20, [(b, 0, 1.3, m) for b, m in enumerate((52, 52, 57, 59, 52, 52, 57, 59, 52, 55, 57, 59))]+[(b, 2, .9, m) for b, m in enumerate((47, 47, 52, 54, 47, 47, 52, 54, 47, 50, 52, 54))], size=9, wet=.5, t60=2.0, vow='a', octave=True, fall=4); wow(throat(s, 'worm', -22, [[b*4+q, l, m, 'i/~'] for b, q, l, m in ((1, 1, 2.5, 71), (3, 1, 2.5, 75), (5, 1, 2.5, 72), (7, 1, 2.5, 78), (9, 1, 2.5, 76), (11, .5, 3.2, 79))], glide=.25, vib=1.1, breath=.2, wet=.6, t60=2.2), 7, 9)
    s.make('ear canal', 'base', -27, lambda s_, n, t: _wrap(s, n, np.stack([ring_noise(s, 61+c, 90, 260)*.8+ring_noise(s, 63+c, 640, 760)*.5 for c in (0, 1)], 1).astype(F))); K = s.kit(level=-17.8, room=6, kick=2, toms=3, snare=2, t60=1.3); s.drums(K, 0, 4, {'low': 'x.......o.......', 'chik': '....x.......x...'}, None, None, vary=False); s.drums(K, 4, 4, {'low': 'x.......x.......', 'floor': '....o.o.....o.oo', 'stick': '....x.......x...', 'kick': 'x...............'}, None, '....TTFF', vary=False); s.drums(K, 8, 4, {'kick': 'x.....x...x.....', 'low': 'x...............', 'rimshot': '........X.......', 'wash': 'x...x...x...x...', 'floor': '......o.......oo'}, 'crash2', 'SSSSTTTTFFFFLLLL', vary=False)
    g = s.two('gtr', 'base', -20.5, ('saw+crunch', 'hardcore')); g.riff(4, 'E2! - - - . . . . | E2! - - - . . G2 F2 | A2! - - - . . . . | B2! - - - A2 - F2 -'); g.riff(8, 'E2! - - E2 F2! - E2 - | G2! - - G2 G#2! - G2 - | A2! - - A2 A#2! - A2 - | B2! - B2 B2 C3! C3 D#3! D#3'); w = twang(s, 'slide', -24, pan_=.4, wet=1.0, t60=3.0, amp='crunch', curve='lead', gain=1.0); w.riff(0, '. . . . . . . . | . . . . D#4n/~ - - - | . . . . . . . . | . . . . . . F4n/ -', vel=.8); AT['boss3'] = dict(pull=[s.at(b) for b in range(12)], breathe=[s.at(b, 2) for b in range(12)], pullEvery=round(4*s.beat, 5), levels=[0.0, s.at(4), s.at(8)]); return s


BONES = [[8, 9, 10]]      # where the holes are, in beats from the first bar of a round
@cue
def bones():
    """The stadium holds its breath. Two bars of the hook, one bar with three holes for three bones, one bar to look at him. Waits as long as he needs."""
    s = loop(8, 'bones', 108, (2, 0, 0, 1, 1, 0, -1, -2, -3), -19.5, ghosts=0); pipe(s, 'organ', -19, [(b, q, l*.9, (m, m-12), None) for b, q, l, m in hook(0)]+[(0, 0, 3.8, (52, 59), 40), (1, 0, 1.9, (52, 57), 45), (1, 2, 1.9, (54, 59), 47)], wet=.7); zombies(s, 'hum', -19, hook(4), size=14, wet=.7, t60=3.0, vow='u', octave=True); N_ = [(b*4, 4, m, .5, None, .8) for b, m in ((0, 28), (3, 28), (4, 28), (7, 23))]+[(4, 2, 33, .5, None, .8), (6, 2, 35, .5, None, .8), (20, 2, 33, .5, None, .8), (22, 2, 35, .5, None, .8)]; N_ = sorted(N_); wub(s, 'base', -25, N_, name='under', lo=65, hi=520, res=1.4, sub=1.2, growl=.2, glide=.08, shape=1.0); air(s, -27, N_)
    heart(s, -24, [(b, 0, .8) for b in range(8)], gap=.5, f=44); cheer(s, -31, [(0, 8, .5, .5), (8, 4, .15, .15), (12, 4, .2, .8), (16, 8, .5, .5), (24, 4, .15, .15), (28, 4, .2, .8)]); K = s.kit(level=-26, room=6, t60=1.2); [K.kit.hit(s.at(b, q), 'stick', v) for b in (2, 6) for q, v in ((3, .35), (3.5, .5))]; [K.kit.hit(s.at(b), 'wash', .3) for b in (0, 4)]; AT['bones'] = dict(holes=[[s.at(b, q) for q in (0, 1, 2)] for b in (2, 6)], notes=['E4', 'B4', 'E5'], hz=[329.63, 493.88, 659.26], look=[s.at(3), s.at(7)]); return s


@cue
def hookfound():
    """Bars 3, 6, 9: his bones, nobody else. Then the whole stadium has it, all three bars, and it turns out to be a happy song."""
    s = loop(18, 'hookfound', 108, (5, 2, .5, 0), -14.2, ghosts=.1); s.duck = 1.5; B = band(s, ('hardcore', 'crunch'), ('crunch', 'crunch'), one=True, kit=dict(room=6, kick=2.5, snare=3, toms=2, t60=1.2), lead=dict(inst='green', wet=.26), strum=True, glevel=-20.6, wlevel=-23, llevel=-22); GC = lambda e='E2': bars(st(e), half('A2', 'B2'), st(e)); WM = bars(st('E3M'), 'A3M! A3M A3M A3M B3M! B3M B3M B3M', st('E3M')); H = lambda b, z=True: hook(b, 0, True, z)
    mbox(s, -21, [(s.at(b, q), m+12, .9) for b, q, l, m in hook(0)], broken=.12); pipe(s, 'organ', -19.5, [(b, q, l*.9, (m, m-12), None) for b, q, l, m in hook(3)+H(12)+H(15)]+[(3, 0, 3.8, (52, 59), 40), (4, 0, 1.9, (52, 57), 45), (4, 2, 1.9, (54, 59), 47)]+[(b+k, q, l, ms, pd) for b in (9, 12, 15) for k, q, l, ms, pd in ((0, 0, 3.8, (56, 59, 64), 40), (1, 0, 1.9, (57, 61, 64), 45), (1, 2, 1.9, (54, 59, 63), 47), (2, 0, 3.8, (56, 59, 64), 40))], wet=.6)
    choir_(s, 'stadium', -16.4, [(b, q, l, (m,)) for b, q, l, m in hook(6)+H(9)]+[(b, q, l, (m, m-5 if m in (76, 64) else m-4 if m in (68, 73) else m-3)) for b, q, l, m in H(12)+H(15)], size=16, wet=.55, t60=2.6); choir_(s, 'stadium low', -19, [(b, q, l, (m-12,)) for b, q, l, m in H(9)+H(12)+H(15)], size=12, wet=.5, t60=2.6)
    g = twang(s, 'soft', -23, pan_=-.3, trem=2, depth=.5, wet=.6); g.riff(0, 'E2w - - - - - - - | A2w - - - B2M - - - | . . . . . . . . | E2w - - - - - - - | A2w - - - B2M - - - | . . . . . . . . | E3w - - - - - - - | A2w - - - B2M - - - | . . . . . . . .', vel=.8); B.g.riff(9, GC()); B.g.riff(12, GC()+' | '+GC('E3')); B.b.riff(9, bars(*[low(x, True) for x in (GC(),)*3])); B.w.riff(12, WM+' | '+WM.replace('E3M', 'E4M')); B.l.riff(12, htext('123', tr=0, maj=True)); B.l.riff(15, bars(htext('12', tr=12, maj=True), 'E5n - B5n - E6n^! - - -'))
    B.K.kit.hit(s.at(9), 'crash', 1.05); [B.K.kit.hit(s.at(b, q), n, v) for b in (6, 7) for q in range(4) for n, v in (('floor', .6), ('kick', .7))]; [B.K.kit.hit(s.at(7, 2+k/4), 'floor', .4+.07*k) for k in range(8)]; s.drums(B.K, 9, 3, {'kick': 'x.....x.x.......', 'low': 'x.......x.......', 'rimshot': '....X.......X...'}, 'crash2', 'S.TTFFLL', vary=False); s.drums(B.K, 12, 3, {'kick': 'x..x..x.x.x.....', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}, 'crash', 'SSSSTTFF', vary=False); s.drums(B.K, 15, 3, {'kick': 'x.x.x.x.x.x.x.x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...', 'floor': '..x...x...x...x.'}, 'crash', 'S.S.SSTTFFLL', vary=False)
    drop(s, [(b*4+q, 1, m, r_, None, 1) for b0 in (9, 12, 15) for b, q, m, r_ in ((b0, 0, 28, 1), (b0, 1, 28, 2), (b0, 2, 28, 1), (b0, 3, 28, 2), (b0+1, 0, 33, 1), (b0+1, 1, 33, 2), (b0+1, 2, 35, 1), (b0+1, 3, 35, 4), (b0+2, 0, 28, 1), (b0+2, 1, 35, 1), (b0+2, 2, 28, .5), (b0+2, 3, 28, 2))], -17); claps(s, 'base', -22.5, [(b, q) for b in range(9, 18) for q in (1, 3)]); cheer(s, -26, [(0, 24, .1, .25), (24, 8, .2, .5), (32, 4, .1, .1), (36, 36, .7, 1)]); gangs(s, 'base', -23, [(b, 0, 'hey') for b in (12, 13, 14, 15, 16)]+[(17, 2, 'hey')], n=16); AT['hookfound'] = dict(holes=[[s.at(b, q) for q in (0, 1, 2)] for b in (2, 5, 8)], notes=['E4', 'B4', 'E5'], hz=[329.63, 493.88, 659.26], stadium=s.at(9), band=s.at(12), everybody=s.at(15), claps=[s.at(b, q) for b in range(9, 18) for q in (1, 3)]); return s
def drop(s, evs, level=-17, **k): return wub(s, 'base', level, evs, lo=85, hi=1300, sub=1.1, **k)


@cue
def ride():
    """Forty seconds home, sunrise in the windshield. The whole hook, all three bars, with the windows down."""
    s = loop(20, 'ride', 120, (6, 2, 1, 0), -14.4, ghosts=.3); s.duck = 1.5; B = band(s, ('crunch', 'hardcore'), ('crunch', 'crunch'), one=True, kit=dict(room=4, kick=2, snare=2.5, t60=.9), lead=dict(inst='green', wet=.26), strum=True, glevel=-20.2, blevel=-17.8, wlevel=-23.5, llevel=-20.5); tw = twang(s, 'twang', -15.6, pan_=.2, wet=.6, amp='crunch', curve='lead', gain=1.1, t60=2.2); c = clean(s, -20.5, pan_=-.35, wet=.35, dly=.25)
    c.riff(0, bars('A2M! - - A2M - A2M A2M -', 'E3M! - - E3M - E3M E3M -', 'F#2w! - - F#2w - F#2w F#2w -', 'D3M! - - D3M E3M - E3M -')); tw.riff(0, 'E4n/~ - - - C#4n - A3n - | B3n~ - - - G#3n - E3n - | A3n/~ - - - C#4n - F#4n - | D4n - E4n - F#4n - G#4n -'); GT = bars(st('A2'), half('D3', 'E3'), st('A2')); BR = bars(st('F#2'), st('D3'), st('F#2'), half('D3', 'E3'))
    B.sec(4, 6, bars(GT, GT), 'low', {'kick': 'x.....x.x..x..x.', 'snare': '....X.......X...', 'hatl': 'x.h.x.h.x.h.x.h.'}, None, None, name='all three bars', f='S.S.TTFF'); tw.riff(4, bars(*[re.sub(r'n(?=[ ~])', 'n%', htext('123', tr=5, maj=True)+' ')]*2).replace('  ', ' ')); B.sec(10, 4, BR, 'low', {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'crash2': 'x...x...x...x...', 'floor': '..............xx'}, bars(st('F#3w'), st('D4M'), st('F#3w'), 'D4M! D4M D4M D4M E4M! E4M E4M E4M'), 'C#5n/~ - - - A4n - F#4n - | A4n - B4n - D5n~ - - - | C#5n/~ - - - F#5n - A5n - | F#5n - E5n - F#5n^ - - -', name='over the hill', f='SSTTFFLL', crash='crash')
    B.sec(14, 6, bars(GT, bars(st('A2'), half('D3', 'E3'), 'A2! A2 A2 A2 A2! - E3 -')), 'pump', {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}, bars(*[bars(st('A3M'), 'D4M! D4M D4M D4M E4M! E4M E4M E4M', st('A3M'))]*2), bars(htext('123', tr=5, maj=True), htext('12', tr=17, maj=True).replace('A5', 'A5'), 'A4n - E5n - A5n^! - - -'), name='windows down', f='S.S.SSTF', crash='crash2'); choir_(s, 'fans', -17.2, [(b, q, l, (m,)) for b0 in (4, 7, 14, 17) for b, q, l, m in hook(b0, -7, True, True)], size=10, wet=.35, t60=1.8)
    RT = [33, 28, 30, 26]+[33, (26, 28), 33]*2+[30, 26, 30, (26, 28)]+[33, (26, 28), 33]*2; wub(s, 'base', -16.4, [z for k, m in enumerate(RT) for a, b in ((m, m) if isinstance(m, int) else m,) for z in ((k*4, 1.5, a, 0 if k < 4 else .67, None, .85), (k*4+1.5, .5, a, 0, None, .7), (k*4+2, 1, b, 0 if k < 4 else 1, None, .85), (k*4+3, 1, b+(7 if b < 29 else 0), 0, None, .7))], name='low end', lo=75, hi=700, res=1.2, sub=1.4, growl=.25, glide=.05, shape=1.0); B.b.riff(0, 'A1n - - - - - - - | E1n - - - - - - - | F#1n - - - - - - - | D2n - - - E1n - E1n E1n'); [B.K.kit.hit(s.at(b, q), n, v) for b, q, n, v in ((0, 0, 'crash2', .7), (2, 0, 'wash', .5), (3, 2, 'floor', .5), (3, 2.5, 'floor', .65), (3, 3, 'low', .8), (3, 3.5, 'low', .95))]; s.drums(B.K, 0, 3, {'kick': 'x...x...x...x...', 'chik': '..x...x...x...x.'}, None, None, vary=False)
    ML.organ(s, 'organ', 'base', -23, [(4, bars(*['A3M! - - - - - - -', 'D4M! - - - E4M! - - -', 'A3M! - - - - - - -']*2), .5, 0), (14, bars(*['A3M! - - - - - - -', 'D4M! - - - E4M! - - -', 'A3M! - - - - - - -']*2), .5, 0)], -.45); horns(s, 'van horn', -24, [(13, 2, .4, (64, 68)), (13, 3, .9, (64, 68))]); gangs(s, 'base', -24.5, [(b, 0, 'hey') for b in (14, 15, 16, 17, 18, 19)]); claps(s, 'base', -26, [(b, q) for b in range(4, 10) for q in (1, 3)]); AT['ride'] = dict(hook=s.at(4), hill=s.at(10), windowsDown=s.at(14), third=[s.at(b) for b in (6, 9, 16, 19)]); return s


# ================================================================== short figures: pieces of the hook. Before the end of the floor none of them is allowed to come home
@cue
def clear():
    """Bar two of the hook with everybody on it. It stops on the last step but one, as always."""
    s, B = shot('clear', 2, 2.4, -14.4, 5.4); g = 'E2! . B2 C3! - B2 G2 . | A2! . A2 G2! - F#2 B2! -'; B.g.riff(0, g, gate=1.4); B.b.riff(0, low(g), gate=1.4); B.w.riff(0, 'E3w! . B3M C4M! - B3M G3M . | A3w! . A3w G3M! - F#3d B3M! -', gate=1.4); B.l.riff(0, htext('12', tr=0), gate=1.2); s.drums(B.K, 0, 1, {'kick': 'x...x.x...x.x...', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 'crash', None, vary=False); [B.K.kit.hit(s.at(1, q), d, 1.05) for q in (0, 1, 1.5, 2.5) for d in ('kick', 'rimshot')]; boom(B, s, 1, 3); drop(s, [(7, 3, 35, 2, 47, 1)], -17); choir_(s, 'dead', -20, [(1, 3, 2.2, (63, 66, 71))], size=8, wet=.5); gangs(s, 'base', -23, [(1, 3, 'hey')]); return s
@cue
def sting():
    """The lid opens."""
    s, B = shot('sting', 1, 2.0, -14.8, 2.4); pipe(s, 'organ', -17, [(0, 0, 2.6, (51, 57, 60, 66), 33)], wet=.6); B.g.riff(0, 'D#2! - - . A2! - - -', gate=1.8); B.b.riff(0, 'D#2n! - - . A1n! - - -', gate=1.8); boom(B, s, 0, 0, 'kick low china'); boom(B, s, 0, 2); horns(s, 'horn', -21, [(0, 2, 1.6, (63, 69), 2)]); drop(s, [(0, 2, 27, 2, 39, 1), (2, 2.6, 33, 3, 27, 1)], -17); zombies(s, 'ah', -21, [(0, 2, 1.8, 66)], size=10, vow='a', wet=.5); return s
@cue
def pickup():
    """The first four notes."""
    s, B = shot('pickup', 1, 1.8, -15.5, 2.5, low=(1, .5)); B.g.riff(0, 'E2! . B2 C3! - B2! - -', gate=1.6); B.b.riff(0, 'E1n! . B1n C2n! - B1n! - -', gate=1.6); B.l.riff(0, 'E4n! - B4n C5n! - B4n^! - -', gate=1.6); [B.K.kit.hit(s.at(0, q), d, 1, tight=True) for q in (0, 1) for d in ('kick', 'snare')]; boom(B, s, 0, 2.5, 'kick rimshot crash'); drop(s, [(2.5, 2, 35, 3, 24, 1)], -18.5); return s
@cue
def down():
    """He lies down with the others. The music box runs out, the crowd is disappointed."""
    s, B = shot('down', 1, 2.4, -16.4, 2.8); B.g.riff(0, 'E3! D#3 C3 B2 G2!v - - -', gate=1.4); B.b.riff(0, 'E2n! D#2n C2n B1n G1n! - - -', gate=1.4); fill(B.K, 0, 'S.T.M.F.', 0); boom(B, s, 0, 2, 'kick low china'); drop(s, [(2, 1, 31, 4, 36, 1), (3, 1, 28, 3, None, .9), (4, 2, 23, 1, None, .8)], -17, glide=.12); zombies(s, 'aww', -19.5, [(0, 2, 2.8, 63), (0, 2.1, 2.8, 67)], size=9, wet=.6, vow='o', fall=9); mbox(s, -24, [(s.at(0, q), m, .8) for q, m in ((2.5, 76), (3.1, 83), (3.9, 84), (4.9, 83))], broken=.6); return s
@cue
def start():
    """Four clicks on a bone, bar one, go."""
    s, B = shot('start', 2, .95, -14.6, 3.8); bones_(s, -18, [(0, q, 64+7*(q == 3), 1) for q in range(4)]); g = 'E2! . B2 C3! - B2 G2! -'; B.g.riff(1, g); B.b.riff(1, low(g)); B.w.riff(1, 'E3w! . B3M C4M! - B3M G3M! -'); B.l.riff(1, htext('1'), gate=1.3); s.drums(B.K, 1, 1, {'kick': 'x...x...x..xx...', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 'crash', None, vary=False); boom(B, s, 1, 3); [B.K.kit.hit(s.at(0, 3+k/4), 'floor', .5+.12*k) for k in range(4)]; drop(s, [(4, 1, 28, 2, 40, 1), (5, 1, 35, 2, None, 1), (6, 1, 35, 4, None, 1), (7, 1.4, 31, 2, None, 1)], -18); gangs(s, 'base', -23, [(1, 3, 'go')]); return s
@cue
def win():
    """All three bars, twice, and a big stupid ending."""
    s, B = shot('win', 8, 4.0, -13.2, 15.0, low=(4, 1.5)); C3_ = bars(st('E3'), half('A2', 'B2'), st('E3')); g = bars(C3_, C3_, half('A2', 'B2')); B.g.riff(0, g); B.b.riff(0, low(g, True)); WM = bars(st('E3M'), 'A3M! A3M A3M A3M B3M! B3M B3M B3M', st('E3M')); B.w.riff(0, bars(WM, WM.replace('E3M', 'E4M'), 'A3M! A3M A3M A3M B3M! B3M B3M B3M')); B.l.riff(0, bars(htext('123', maj=True), htext('12', tr=12, maj=True), 'E5n - B5n - E6n^! - - -', 'C#6n - A5n - F#5n - D#6n -')); s.drums(B.K, 0, 3, 'big', 'crash', 'S.S.TTFF'); s.drums(B.K, 3, 4, {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'crash2': 'x...x...x...x...'}, 'crash2', 'S.S.SSTTFFLL')
    B.g.riff(7, 'E3! . B2! . E2! - - -', gate=4); B.b.riff(7, 'E2n! . B1n! . E1n! - - -', gate=4); B.w.riff(7, 'E4M! . B3M! . E3M! - - -', gate=4); B.l.riff(7, 'E5n! . B5n! . E6n~! - - -', gate=4); [boom(B, s, 7, q) for q in (0, 1, 2)]; choir_(s, 'stadium', -17.5, [(b, q, l, (m,)) for b0 in (0, 3) for b, q, l, m in hook(b0, 0, True, True)]+[(6, 0, 1.9, (69, 73)), (6, 2, 1.9, (66, 71)), (7, 0, .9, (64,)), (7, 1, .9, (71,)), (7, 2, 5, (68, 71, 76))], size=13, wet=.5, t60=2.4); pipe(s, 'organ', -21, [(7, 2, 5, (52, 59, 64, 68), 28)]); drop(s, [(b*4+q, 1, m, r_, None, 1) for b, (m, m2) in enumerate(((28, 28), (33, 35), (28, 28), (28, 28), (33, 35), (28, 28), (33, 35))) for q, m, r_ in ((0, m, 2), (1, m, 2), (2, m2, 4), (3, m2, 2))]+[(30, 6, 28, 1, 40, 1)], -18); gangs(s, 'base', -21.5, [(b, 0, 'hey') for b in range(7)]+[(7, q, 'hey') for q in (0, 1, 2)], n=16); return s


# ================================================================== music.json, the gate, the pictures
def write_json():
    J = {}; rd = lambda v: [rd(x) for x in v] if isinstance(v, list) else round(v, 4) if isinstance(v, float) else v
    for k, f in CUES.items():
        s = f(); assert (D7/(k+'.ogg')).exists(), k; c = dict(file=k, bars=s.bars, loop=s.loop)
        if 'hot' in s.stemset: assert (D7/(k+'_hot.ogg')).exists(), k; c['hot'] = k+'_hot'
        c['gain'] = 1.0
        if s.bpm != BPM: c['bpm'] = s.bpm
        if s.loop: assert abs(s.bars*4*60/s.bpm-s.L) < 1e-4, k; c['beatSeconds'] = round(60/s.bpm, 5)
        else: c['seconds'] = round(s.L, 3)
        if k in AT: c['at'] = {a: rd(v) for a, v in AT[k].items()}
        J[k] = c
    t = D7/'music.json.new'; t.write_text(json.dumps(dict(bpm=BPM, beatsPerBar=4, title=TITLE, cues=J), indent=1)+'\n'); os.replace(t, D7/'music.json'); ML.meta(D7, True); [ML.meta(f) for f in sorted(D7.iterdir()) if f.suffix in ('.ogg', '.json')]; print(len(J), 'cues', sum(f.stat().st_size for f in D7.iterdir())/1e6, 'MB')


def gate7():
    """The gate of floor 5 on this folder: its functions, our music."""
    import types, floor5 as F5; J = json.loads((D7/'music.json').read_text()); src = (Path(__file__).parent/'check5.py').read_text().split('if __name__')[0]
    m = types.ModuleType('check7'); m.__file__ = str(Path(__file__).parent/'check5.py'); F5C = F5.CUES; keep = (F5.D5, F5.CUES); F5.D5, F5.CUES = D7, CUES; exec(compile(src, 'check5.py', 'exec'), m.__dict__); F5.D5, F5.CUES = keep; m.LANE5 = LANE7; return m, F5C


CARRY = {'outofgas': (('doug', 4, 6), ('van horn', 8, 10)), 'quiet': (('music box', 0, 4),), 'graveshift': (('choir', 8, 12),), 'hotel': (('desk bell', 6, 8), ('organ hook', 22, 24), ('choir', 38, 40), ('choir', 46, 48)), 'street': (('forty throats', 0, 4), ('forty throats', 8, 12)), 'salon': (('bar', 4, 8),), 'mall': (('rink organ', 0, 2), ('rink organ', 8, 10)), 'chain': (('gang hook', 18, 26),), 'hearse': (('twang', 12, 14), ('twang', 28, 30), ('horns', 20, 24)), 'gate': (('pipe hook', 4, 8), ('pipe hook', 12, 16)), 'boss1': (('he hums', 0, 2), ('he hums', 4, 6), ('stands', 8, 10)), 'boss2': (('swallowed', 8, 10),), 'boss3': (('hands bones', 0, 4), ('hands bones', 8, 12)), 'bones': (('organ', 0, 2), ('hum', 4, 6)), 'hookfound': (('stadium', 9, 12), ('stadium', 15, 18)), 'ride': (('twang', 4, 7), ('fans', 14, 17))}
def hookcheck(k):
    """Does the hook stand out of its cue?  How many thirds of an octave between 250 Hz and 4 kHz belong to whoever carries it, while he does, and by how much the best three."""
    s = CUES[k](); s.parts = [p for p in s.parts if not (p.pl and not p.pl.notes)]; R41._S = s; pre = int(PRE*SR); S = {who: [0, 0] for who, *_ in CARRY[k]}; out = []
    for i, p in enumerate(s.parts):
        y = R41._do(i)[1][pre:].mean(1)
        for who, z in S.items(): z[not p.name.startswith(who)] = z[not p.name.startswith(who)]+y
    for who, b0, b1 in CARRY[k]:
        i, j = int(s.at(b0)*SR), int(s.at(b1)*SR); a, z = (q[i:j] for q in S[who]); c, A = R41.third(a); _, Z = R41.third(z); q = (c > 240) & (c < 4200); d = (A-Z)[q]; out.append(f'{k:10s} {who:14s} bars {b0:2d} to {b1:2d}: {int((d > -3).sum()):2d} of {q.sum()} thirds, best three {np.sort(d)[-3:].mean():+5.1f} dB')
    return '\n'.join(out)
WUBS = (('graveshift', 12, 16), ('hotel', 34, 40), ('street', 4, 8), ('street', 8, 12), ('mall', 8, 15), ('chain', 26, 34), ('gate', 8, 12), ('boss1', 0, 3), ('boss1', 8, 11), ('boss2', 12, 20), ('boss3', 4, 8))
def wubcheck7(m):
    a, sys.argv = sys.argv, ['x']; import wubcheck as W; sys.argv = a
    for k, b0, b1 in WUBS:
        s = CUES[k](); w = opening(s.N, s.beat, s.wubs); X = [m.rd(f) for f in m.fs(k)]; r_ = [W.heard(x, w, W.hits(s), s.beat, s.at(b0), s.at(b1)-s.at(b0)) for x in (X[0], sum(X))]; print(f'{k:10s} bars {b0} to {b1}: open is {r_[0][0]:+.1f} dB over closed cold, {r_[1][0]:+.1f} hot, follows the score {r_[0][1]:.2f}')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x[0] != '-']
    if '--json' in sys.argv: write_json()
    elif '--parse' in sys.argv: [print(f'{k:10s} {s.bpm:g} bpm {s.bars} bars {s.L:.3f} s  riff bars {riffbars(s)}  {len(s.parts)} parts  rubs {rubs(s)}') for k in a or CUES for s in [CUES[k]()]]; print('sum', round(sum(CUES[k]().L*len(CUES[k]().stemset) for k in CUES), 1), 's')
    elif '--check' in sys.argv:
        m, F5C = gate7(); ex = m.ThreadPoolExecutor(4)
        if a[0] == 'files': m.quiet_ok = 1; print('\n'.join(ex.map(m.files, m.JC))); print(f'{sum(f.stat().st_size for f in D7.iterdir())/1e6:.2f} MB in the folder')
        elif a[0] == 'wub': wubcheck7(m)
        elif a[0] == 'hook':
            with ProcessPoolExecutor(2) as px: [print(q, flush=True) for q in px.map(hookcheck, a[1:] or CARRY)]
        elif a[0] == 'low': print('\n'.join(ex.map(m.low_, [k for k in m.JC if m.JC[k]['loop']])))
        elif a[0] == 'variety':
            import floor4; floor4.CUES.update({'deep cuts '+k: f for k, f in F5C.items() if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win')}); m.floor4 = floor4; m.variety()
        elif a[0] == 'marks': print('\n'.join(ex.map(lambda q: m.onsets(*q), [(k, n) for k, n in (('graveshift', 'door'), ('hotel', 'waves'), ('hotel', 'nails'), ('mall', 'glass'), ('gate', 'bell'), ('boss1', 'strike'), ('boss2', 'spit'), ('boss3', 'pull'))])))
    elif '--sheet' in sys.argv: m, _ = gate7(); m.ear.sheet([m.get(x) for x in a[1:]], str(LANE7/'evidence'/a[0]), cols=1, width=1500, fmin=25)
    else:
        for k in a:
            s = CUES[k](); out, info = desk(s); out = together(out, -2.5 if k in ('hotel', 'mall', 'boss1') else -1.9) if len(out) > 1 else out; bad = R41.gate(s, out, info); sys.stdout.flush()
            if '--dry' not in sys.argv:
                D7.mkdir(parents=True, exist_ok=True)
                fn = {q: D7/(k+('' if q == 'base' else '_hot')+'.ogg') for q in out}; assert all(len(x) == s.N for x in out.values())
                for _ in range(4):      # the encoder adds peaks of its own: read back what was written, turn all layers down together until it fits
                    [ogg(fn[q], x, QX.get(k if q == 'base' else k+'_hot', Q[q])) for q, x in out.items()]; back_ = [sf.read(f, dtype='float32')[0] for f in fn.values()]; pk = max(peakdb(x) for x in [*back_, sum(back_)])
                    if pk <= -1.0: break
                    out = {q: x*db(-1.15-pk) for q, x in out.items()}
