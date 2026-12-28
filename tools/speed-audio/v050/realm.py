"""The court band of floor 8, HEAVY MEDIEVAL: plucked strings computed string by string (lute, quill, theorbo, the great harp), a hurdy gurdy whose loose bridge
barks, shawms, war drums on three sides, coins, a dragon that snores, and a record player that has the whole band on it. On top of sea.py and rig41, both unchanged."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sea
from sea import *
from sea import _line, _wrap, _read
from floor4 import st, bars, band
LANE8 = Path('/home/you/ashfall/campaign/speed/v050/floor8/music'); R41.MIX = MIX8 = LANE8/'cache'; R41.LANE = ML.LANE = LANE8
_amps0 = R41._amps
R41._amps = lambda di, p: comp(di, -24, 3, 1.5, 110, 5, 9)*.3 if p.amp == 'none' else _amps0(di, p)
VM, VB = 'vcsl_metal/Idiophones/Struck Idiophones/', 'vcsl_drums/Membranophones/Struck Membranophones/Bass Drum 1/'


def thin(f=185, low=105):
    """The spell of this floor: everything with a string loses its low half. Skins and iron keep theirs. `low`: the plucked bass."""
    def go(s, p, y):
        if p.inst == 'kit' or p.name.startswith(('hands', 'gang')): return y
        q = low if p.name == 'bass' else f; return eq(y, ('hp', q), ('hp', q))
    return go


def hush(s, *evs):
    """Everybody stops dead, tails and all: (bar, beat, beats). Only the plink may speak."""
    old = s.post
    def go(s_, p, y):
        y = old(s_, p, y) if old else y
        if p.name == 'plink': return y
        t = np.arange(len(y))/SR-PRE; g = np.ones(len(y), F)
        for b, q, l in evs:
            for off in (0, -s.L): a, z = s.at(b, q)+off, s.at(b, q+l)+off; g *= 1-(np.clip((t-a+.004)/.05, 0, 1)*np.clip((z-.006-t)/.004, 0, 1)).astype(F)
        return y*g[:, None]
    s.post = go


def pump(s, notes, depth=9, names=('gtr', 'wall', 'lute', 'quill', 'gurdy', 'howl', 'hands organ'), free=(), shallow=(), then=None):
    """breathe() for a whole court: all of them open and close with the wub. free: [(beat, beats)] where nobody holds his breath; shallow: names that move half as far."""
    N = s.N; w = opening(N, s.beat, notes)
    for b, l in free: w[int(b*s.beat*SR):int((b+l)*s.beat*SR)] = 1
    w = follow(np.r_[w, w].astype(F), 6, 12)[N:]; g, h = db(-depth*(1-w)).astype(F), db(-depth*.5*(1-w)).astype(F); old = s.post
    def go(s_, p, y):
        y = old(s_, p, y) if old else y; q = h if p.name.startswith(tuple(shallow) or '-') else g if p.name.startswith(names) else None; return y if q is None else y*_wrap(s, len(y), q)[:, None]
    s.post = go; return notes


def push(s, x, bars_, up_, after, ceil=-1.6):
    """The first bars of a cue louder than the desk allows: driven into the tape, then a limiter; the rest steps back a little. Goes round the seam."""
    t = np.arange(len(x))/SR; e = s.at(bars_); g = db(np.interp(t, [0, e-1.2*s.beat, e, s.L], [up_, up_, after, after])).astype(F)[:, None]; y = x*g; y = np.tanh(y*.9)/.9; w = np.concatenate([y[-9600:], y, y[:2400]]); return limit(w.astype(F), db(ceil), 144, 90)[9600:9600+len(x)]


# ------------------------------------------------------------------ plucked strings
@njit(cache=True, fastmath=True)
def _pluck(exc, n, per, b, g):
    """One string: a delay line as long as the period; every lap costs a little treble (b) and a little strength (g)."""
    D = per-b; N = int(D-.1); fr = D-N; C = (1-fr)/(1+fr); buf = np.zeros(N); k = 0; x1 = ax = ay = 0.0; y = np.empty(n, np.float32)
    for i in range(n):
        v = buf[k]; w = ((1-b)*v+b*x1)*g; x1 = v; a = C*w+ax-C*ay; ax = w; ay = a; buf[k] = a+(exc[i] if i < len(exc) else 0.0); y[i] = buf[k]; k = k+1 if k+1 < N else 0
    return y


# b treble lost per lap, t seconds to ring out at A3, pos where it is plucked, lp how hard the plectrum is, nz scratch, oct share of the octave string, det cents between the two
WOOD = {'lute': dict(b=.24, t=1.6, pos=.16, lp=5600, nz=.30, oct=.30, det=6, off=.030, body=(('pk', 230, 4, 1.6), ('pk', 440, 4, 1.8), ('pk', 1050, 3, 1.2), ('pk', 2500, 4, .9))),
        'quill': dict(b=.07, t=2.3, pos=.075, lp=13000, nz=.55, oct=.60, det=5, off=.045, body=(('pk', 520, 3, 1.4), ('pk', 1300, 4, 1.1), ('pk', 3300, 4, .9))),
        'theorbo': dict(b=.33, t=2.2, pos=.20, lp=3000, nz=.25, oct=.45, det=7, off=.05, body=(('pk', 170, 4, 1.4), ('pk', 380, 5, 1.4), ('pk', 950, 4, 1.0))),
        'harp': dict(b=.20, t=3.6, pos=.30, lp=4200, nz=.10, oct=0, det=3, off=.25, body=(('pk', 260, 4, 1.0), ('pk', 700, 3, 1.0)))}
@functools.lru_cache(maxsize=1500)
def string(kind, m, hard, take):
    w = WOOD[kind]; r = rng(f'{kind}{m}{take}'); d = min(3.0, 1.35*w['t']*2**((57-m)/24)); n = len(tv(d)); y = np.zeros(n)
    for q, g in ((m-w['det']/200, 1), (m+w['det']/200+r.normal(0, .015), .85), (m+12+r.normal(0, .02), w['oct'])):
        if not g: continue
        per = SR/hz(q); e = np.zeros(int(per*1.2)+300); e[2] = 6; k = 220; e[:k] += w['nz']*r.normal(size=k)*np.exp(-np.arange(k)/60); e = eq(e.astype(F), ('lp', w['lp']*(.45+.65*hard)), ('hp', 60)); c = max(2, int(per*w['pos'])); e = e-np.r_[np.zeros(c, F), e[:-c]]
        y += g*_pluck(e.astype(np.float64), n, per, w['b'], 10**(-3*per/(SR*w['t']*2**((57-m)/24))))
    return norm(y.astype(F)*np.clip((d-tv(d))/.05, 0, 1).astype(F))


class Court(Axe):
    """The same hands as the guitarist (bends, slides, mutes), other strings."""
    def __init__(self, kind, n, seed, det=0.0, feel=.004): super().__init__('black', n, seed, det, feel); self.kind = kind
    def pick(self, m, vel, art): return '', m
    def render(self, pre=0.0, loop=None):
        ev = [dict(e, t=e['t']+pre) for e in self.notes]; w = WOOD[self.kind]
        if loop: ev += [dict(e, t=e['t']-loop) for e in ev if e['t']-loop > -.5]+[dict(e, t=e['t']+loop) for e in ev if e['t'] < pre+.05]
        last = {}
        for e in sorted(ev, key=lambda e: e['t']):
            q = last.get(e['m'])                                                     # only the same key stops its own string: chords and runs ring into each other
            if q is not None and q['t']+q['dur'] > e['t']-.002: q['dur'] = e['t']-q['t']
            last[e['m']] = e
        for e in ev:
            t, dur, m, vel, art = e['t'], e['dur'], e['m'], e['vel'], e['art']; ex = e.get('ex', ''); x = string(self.kind, m, round(min(1.1, vel), 1), int(e['p']*10) % 3); i0 = int(round(t*SR)); c0 = max(0, -i0); i0 = max(0, i0); L = min(int((dur+w['off']*3)*SR), self.n-i0+c0, len(x)-4)
            if L <= c0 or dur <= .004: continue
            u = np.arange(L)/SR; semi = np.full(L, self.det/100+e['c'])
            if e['bend']: semi += np.interp(u, [b[0] for b in e['bend']], [b[1] for b in e['bend']])
            if e['vib']: semi += .7*e['vib']*(.5-.5*np.cos(TAU*(5.0+.12*e['p'])*np.maximum(0, u-.10)))*np.clip((u-.10)/.2, 0, 1)
            if e['slide']: semi += e['slide']*(1-np.clip((u-.012)/.075, 0, 1))
            if '>' in ex: semi -= 9*np.clip((u-dur*.55)/(dur*.45), 0, 1)**1.5
            semi += .10*np.exp(-u/.015)*vel; pos = np.cumsum(2**(semi/12)); pos -= pos[0]; y = np.zeros(L, F); _read(x, pos, y); y *= (.35+.65*vel)*np.minimum(1, np.exp(-(u-dur)/w['off'])).astype(F)
            if art == 'mute': lo_ = eq(y, ('lp', 1100, .8)); a = np.exp(-u/.02).astype(F); y = (y*a+lo_*(1-a)*1.2)*np.exp(-u/.07).astype(F)
            elif art == 'x': y = eq(y, ('hp', 300))*np.exp(-u/.016).astype(F)
            self.buf[i0:i0+L-c0] += y[c0:]
        self.buf = eq(self.buf, *w['body']); return self.buf


def court(s, kind, name=None, level=-19, stem='base', pan_=.0, amp='none', curve=None, gain=.8, seed=1, wet=.25, t60=1.1, hall='room', dly=0, fb=.4, dw=.3, det=0.0, feel=.004, trem=0, **k):
    """A chair in the court band. amp none: a microphone in front of the wood; crunch, fuzz, saw ...: somebody has nailed a pickup to it."""
    def fx(s_, y, t):
        if trem: y = y*(1-.6*(.5+.5*np.tanh(2*np.sin(TAU*trem*t/s.beat+1.2))/np.tanh(2)))[:, None].astype(F)
        o = y+verb(y, hall, t60, wet, 2+seed % 3, 240, 7000); return o+echo(y, s.beat*dly, fb, dw) if dly else o
    p = s.track(name or kind, stem, 'black', level, pan_, amp, curve, gain=gain, seed=seed, det=det, feel=feel, fx=fx, **{'room': .06, **k}); p.pl = Court(kind, p.n, f'{s.id}/{p.name}/{seed}', det, feel); return p
def courts(s, kind, name=None, level=-19, stem='base', amps=('crunch', 'crunch'), w=.8, **k):
    name = name or kind; a = court(s, kind, name+'L', level, stem, -w, amps[0], seed=1, det=-3, **k); b = court(s, kind, name+'R', level, stem, w, amps[1], seed=2, det=4, **{**k, 'lag': k.get('lag', 0)+.004}); return Both(s, [a, b])
def strings1(s, name='gtr', stem='hot', level=-19.5, amps=('saw+crunch', 'hardcore'), curve='high', **k): return s.two(name, stem, level, amps, curve=curve, **k)      # guitars, but only the thin strings


# ------------------------------------------------------------------ wheel and reeds
def _saws(m, seeds=(.2, .7), det=(0, .07)):
    """Phases that have run for a whole lap already, so the seam is only ever a note's end."""
    N = len(m); return sum(ML._saw(np.r_[hz(m+d), hz(m+d)], SR, 0.0, q)[N:] for q, d in zip(seeds, det))


def gurdy(s, name, level, notes, drone=(52, 59), buzz='x...x...x...x...', stem='base', pan_=.0, on=None, amp_='crunch', gain=.8, dr=.5, dog=.6, wet=.3, t60=1.3, bars_=None):
    """Wheel, chanter, drones, and the dog: a loose bridge that barks whenever the crank is jerked. buzz: any grid per bar; on: [(beat, beats)] when the wheel turns."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; kick = np.zeros(N); g = np.zeros(N); g[:] = 0 if on else 1
        for b, l in on or (): i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); g[i:j] = 1
        g = follow(np.r_[g, g].astype(F), 12, 25)[N:]; p = buzz.replace(' ', '').replace('|', ''); per = 16 if len(p) % 16 == 0 else 12
        for k in range(s.bars*per):
            c = p[k % len(p)]
            if c == '.': continue
            i = int((k*4/per)*s.beat*SR); L = min(int(.4*SR), N-i); u = np.arange(L)/SR; kick[i:i+L] = np.maximum(kick[i:i+L], (1 if c in 'xX' else .55)*np.minimum(1, u/.006)*np.exp(-u/.085))
        wh = 1+.10*np.sin(TAU*whole(1/s.beat, s)*t); D = sum(ML._saw(np.full(N, whole(hz(d+q), s)), SR, 0.0, .13*i) for i, (d, q) in enumerate((d, q) for d in drone for q in (-.04, .05)))/(2*len(drone))
        bark = np.tanh(7*ML._saw(np.full(N, whole(hz(drone[-1]), s)), SR, .23, .1))*(1+.18*ring_noise(s, 61, 900, 7000)); bark = eq(np.r_[bark, bark].astype(F), ('hp', 1300), ('hp', 1300), ('pk', 2400, 6, 1.2))[N:]; y = dr*D*wh*(.7+.5*kick)
        if notes: f, a, v = _line(s, notes, .010, .010, .030); y = y+_saws(f+.10*v*np.sin(TAU*whole(5.6, s)*t))*.55*a*wh*(1+.35*kick)
        y = (y+dog*bark*kick+.05*ring_noise(s, 62, 1200, 8000)*wh)*g; y = _wrap(s, n, y.astype(F)); y = eq(y, ('hp', 170), ('pk', 470, 5, 1.2), ('pk', 1150, 6, 1.1), ('pk', 2700, 4, 1), ('lp', 7500))
        y = amp(y*.30, amp_, gain, 9) if amp_ else y; return pan(y.astype(F), pan_)+verb(y, 'room', t60, wet, 4, 220, 6500)
    return s.make(name, stem, level, fn)


REED = ((640, .6), (1220, 1), (2750, .7), (3900, .35))
def shawm(s, name, level, notes, stem='base', pan_=.0, par=(0,), wet=.35, t60=1.5, drive=2.0, vib=.30, bite=.5, glide=.03, w=.35):
    """An oboe before anybody told it to be polite. par: voices in parallel, in semitones (0, -5 is how monks did it)."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; o = np.zeros((N, 2), F); f, a, v = _line(s, notes, glide, .014, .035); push = follow(np.maximum(0, np.gradient(a)*SR).astype(F), 1, 70); push = push/(push.max()+1e-9)
        for k, q in enumerate(par):
            m = f+q+vib*v*np.sin(TAU*whole(5.4+.3*k, s)*t+k)-.5*push+.05*np.sin(TAU*whole(.6, s)*t+k); src = np.r_[hz(m), hz(m)]; src = ML._saw(src, SR, .16+.03*k, .3+.2*k)+.4*ML._saw(src*1.004, SR, 0.0, .8); x = sum(g*sig.sosfilt(biquad('bp', fr, 0, 4.0), src) for fr, g in REED)[N:]+bite*.25*eq(src, ('hp', 1500))[N:]
            y = np.tanh(x*a*drive*(1+.5*push)); o += pan(y.astype(F), float(np.clip(pan_+w*(k-(len(par)-1)/2), -1, 1)))/len(par)**.6
        y = _wrap(s, n, o); y = eq(y, ('hp', 240), ('pk', 1300, 2, 1), ('hs', 5500, -4)); return y+verb(y, 'plate', t60, wet, 6, 260, 6500, .015)
    return s.make(name, stem, level, fn)
def up1(text, k=12):
    """notes for a voice: score() with every pitch moved k semitones"""
    return lambda *a, **q: [[b, l, m+k, e] for b, l, m, e in score(text, *a, **q)]


# ------------------------------------------------------------------ skins
@functools.lru_cache(maxsize=400)
def skin(size, hard, take):
    """A barrel with a cow on it: the recorded drum held short, a falling sine under it, a club on top. Short, so that three armies stay three armies."""
    r = rng(f'skin{size}{take}'); f = listing(VB[:-1])[(4 if hard > .5 else 2)+take % 2]; y = ML.raw(f, 1.05*size, .9); t = np.arange(len(y))/SR; y = y*np.exp(-np.maximum(0, t-.015)/(.15/size))+.9*np.sin(TAU*np.cumsum(76*size+95*size*np.exp(-t/.016))/SR)*np.exp(-t/(.125/size)); c = (nz(r, .2, 700*size, 4200, .009+.006*hard)+.8*nz(r, .2, 260, 700, .03))*(.22+.75*hard); y[:len(c)] += c.astype(F); return np.tanh(eq(y.astype(F), ('ls', 50, -5), ('pk', 110, 3, .9), ('pk', 330, -4, .8), ('pk', 2400, 5, .8))*1.25)
SIDE = {'l': -.95, 'r': .95, 'c': .0, 'f': .0}
def war(s, level, evs, stem='base', name='hands war', wet=.35, t60=1.6):
    """(bar, beat, side, strength[, size]); sides l r c, and f: the third army, far behind you, all echo."""
    def fn(s_, n, t):
        near, far = [], []
        for k, (b, q, sd, v, *z) in enumerate(evs): y = skin((z or (1.0,))[0], round(v, 1), k % 4)*v; (far if sd == 'f' else near).append((s.at(b, q)+rng(f'{s.id}{name}{k}').normal(0, .004), pan(y, SIDE[sd])*(.8 if sd == 'f' else 1)))
        a, b = lay(n, near, s), lay(n, far, s); o = a+verb(a, 'room', t60, wet, 8, 130, 5000)
        if far: b = eq(b, ('lp', 900)); w = verb(b, 'plate', 2.2, 1.7, 5, 95, 2400, .05); o = o+.35*b+np.stack([w[:, 0], -w[:, 1]], 1)*.7+w*.5
        return o
    return s.make(name, stem, level, fn)
def side(bar, sd, grid, v=.9, size=1.0, n=1):
    """a line of 'x o .' (any length) for one army"""
    g = grid.replace(' ', ''); return [(bar+k, 4*i/len(g), sd, {'x': v, 'X': min(1.1, v*1.2), 'o': v*.6, 'g': v*.35}[c], size) for k in range(n) for i, c in enumerate(g) if c != '.']


# ------------------------------------------------------------------ gold, and what sleeps on it
@functools.lru_cache(maxsize=200)
def coin(k):
    """Dull old gold: short, thick, a little sour. No bells."""
    r = rng(f'coin{k}'); f = r.uniform(2300, 4300); y = ML.modal(f*np.array([1, 1.52, 2.07, 2.9]), [1, .8, .55, .3], [.045, .03, .022, .015], .22, r)+.7*nz(r, .22, 1500, 9000, .0035); return norm(y.astype(F))
def coins(s, level, evs, stem='base', name='hands gold', wet=.5, t60=2.4):
    """(bar, beat, what, strength, pan): c one foot in the coins, s a slope of it slides, d a single one falls, spins and lies down"""
    def go():
        out = []
        for i, (b, q, w, v, p) in enumerate(evs):
            r = rng(f'{s.id}gold{i}'); t0 = s.at(b, q)
            if w == 'c': T = [(abs(r.normal(0, .045)), r.uniform(.3, 1)) for _ in range(14)]
            elif w == 's': T = [(1.9*r.beta(1.3, 2.4), r.uniform(.08, .8)*(1 if r.random() < .3 else .5)) for _ in range(120)]
            else: d, T, t = .27, [], 0.0; T = [(sum(.27*.80**j for j in range(k)), .9*.86**k) for k in range(17)]
            out += [(t0+a, pan(coin(int(r.integers(60)) if w != 'd' else 7+i)*g*v, float(np.clip(p+(r.normal(0, .3) if w == 's' else 0), -1, 1)))) for a, g in T]
        return out
    return bag(s, name, stem, level, go, wet, t60, 'plate', 6500)


def snore(s, level, evs, stem='base', name='hands snore', wet=.45):
    """(bar, beat, beats, i or o): in, a barn door dragged over gravel; out, warm air through a very long nose."""
    def go():
        out = []
        for k, (b, q, l, w) in enumerate(evs):
            d = l*s.beat; t = tv(d); u = t/d; r = rng(f'{s.id}snore{k}')
            if w == 'i':
                f = 21+15*np.sin(np.pi*u**.8)+r.normal(0, .5); flap = np.maximum(0, np.sin(TAU*np.cumsum(f)/SR+.6*np.sin(TAU*3.1*t)))**2.2; y = (nz(r, d, 160, 620, 99)*.9+nz(r, d, 620, 1900, 99)*.45*u+.8*np.tanh(3*ML._saw(np.full(len(t), 49.0)*(1+.12*u), SR, 0.0, .2)))*(.15+flap)*np.sin(np.pi*np.clip(u, 0, 1)**.75)**.7; y = y+.7*np.sin(TAU*np.cumsum(41+10*u)/SR)*np.sin(np.pi*u)
            else: y = (nz(r, d, 110, 520, 99)*.8+nz(r, d, 900, 2600, 99)*.16*np.exp(-u*2))*np.minimum(1, t/.18)*(1-u)**1.4*(1+.35*np.sin(TAU*np.cumsum(11-5*u)/SR))+.5*np.sin(TAU*np.cumsum(52-14*u)/SR)*np.minimum(1, t/.2)*(1-u)**1.2
            out.append((s.at(b, q), pan((np.tanh(y*.9)*np.clip((d-t)/.03, 0, 1)*np.minimum(1, t/.02)).astype(F), .12)))
        return out
    return bag(s, name, stem, level, go, wet, 2.6, 'plate', 3000)


def pull(s, name, level, evs, stem='base', pan_=.0, wet=.35, drive=2.2):
    """The string of the great harp in the teeth of a dragon: (beat, beats, from, to). It climbs, it shakes, it creaks, it slips back."""
    def fn(s_, n, t_):
        N = s.N; o = np.zeros(N); t = np.arange(N)/SR
        for k, (b, l, m0, m1) in enumerate(evs):
            i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); u = np.arange(j-i)/(j-i); tt = u*(j-i)/SR; m = m0+(m1-m0)*(u**.7+.06*np.sin(TAU*2.6*tt)*u)+.22*u*np.sin(TAU*np.cumsum(5+9*u)/SR); x = ML._saw(hz(m), SR, 0.0, .1)+.8*ML._saw(hz(m+.09), SR, .2, .5)
            cr = np.maximum(0, np.sin(TAU*np.cumsum(9+26*u)/SR))**6; r = rng(f'{s.id}pull{k}'); y = _pull(x.astype(F), (350+2600*u**1.3).astype(F))*(.45+.55*u)*(1-.35*cr*u)+.35*u*cr*nz(r, (j-i)/SR+.001, 500, 3000, 99)[:j-i]; o[i:j] += y*np.minimum(1, tt/.015)*np.clip((tt[-1]-tt)/.012, 0, 1)
        y = _wrap(s, n, o.astype(F)); y = amp((np.tanh(y*drive)*.22).astype(F), 'crunch', 1.0, 14); return pan(y, pan_)+verb(y, 'plate', 1.6, wet, 5, 200, 6000)
    return s.make(name, stem, level, fn)
def _pull(x, fc): return ML._ladder(x*.9, fc, 1.5, SR)


def breaths(s, level, evs, stem='base', name='hands breath'):
    """A bus-sized girl with stage fright: (bar, beat, beats, i or o, how shaky)"""
    def go():
        out = []
        for k, (b, q, l, w, z) in enumerate(evs):
            d = l*s.beat; t = tv(d); u = t/d; r = rng(f'{s.id}br{k}'); a, c = ((300, 1300), (1300, 5200)) if w == 'i' else ((170, 800), (800, 2600)); e = np.sin(np.pi*u**(1.4 if w == 'i' else .55))**1.2*(1-z*.5*(.5+.5*np.sin(TAU*np.cumsum(7+3*u)/SR))); y = (nz(r, d, *a, 99)*.8+nz(r, d, *c, 99)*(.5*u if w == 'i' else .4*(1-u)))*e; out.append((s.at(b, q), pan(y.astype(F), -.15)))
        return out
    return bag(s, name, stem, level, go, .4, 1.8, 'plate', 6000)


# ------------------------------------------------------------------ the whole band is on a record
def spin(s, out, moves):
    """A lance is the needle. (bar, beat, beats, what): stop it runs down, start it is pushed on, back thrown backwards, baby a hand on it, stuck the groove jumps, cut the fader."""
    N = s.N; x = {k: np.concatenate([v[-N//2:], v, v[:N//2]]) for k, v in out.items()}; dull = {k: eq(v, ('lp', 3600), ('lp', 3600)) for k, v in x.items()}; o0 = N//2; res = {k: v.copy() for k, v in out.items()}; r = rng(s.id+'/needle')
    for b, q, l, w in moves:
        i, j = int(round(s.at(b, q)*SR)), int(round(s.at(b, q+l)*SR)); L = j-i; u = np.arange(L)/L; bt = s.beat*SR; g = np.ones(L); src = x
        if w == 'stop': pos = i+L*(u-u*u/2); g = (1-u)**.5
        elif w == 'start': pos = j-L*(1-u*u)/2; g = u**.4
        elif w == 'back': pos = i-L*2.6*(1-(1-u)**2.2); src = dull; g = 1.15*(1-u)**.35
        elif w == 'baby': c = u*l*2; pos = i+.15*SR*(.5-.5*np.cos(TAU*c)); g = np.clip(np.abs(np.sin(TAU*c))*3, 0, 1)
        elif w == 'stuck': h = bt/2; z = (u*L) % h; pos = i+z; g = np.clip((h-z)/150, 0, 1)*np.clip(z/40, 0, 1)
        elif w == 'cut': pos = i+u*L; h = bt/4; z = (u*L) % h; g = np.clip((h*.52-z)/120, 0, 1)*np.clip(z/40, 0, 1)
        v = np.abs(np.gradient(pos)); g = g*np.clip(np.arange(L)/96, 0, 1)*np.clip((L-np.arange(L))/96, 0, 1); hiss = eq(r.normal(size=L).astype(F), ('hp', 700), ('lp', 5000))*np.minimum(1.5, v)*(.045 if w in ('baby', 'back') else .012)
        for k in res:
            for c in (0, 1): y = np.zeros(L, F); _read(np.ascontiguousarray(src[k][:, c]), pos+o0, y); res[k][i:j, c] = (y+(hiss if k == 'base' else 0))*g
    return res


# ------------------------------------------------------------------ the one chord
def gong(d=5.0, rate=.8): return ML.raw(VM+'Gong 1/gong_fff.wav', rate, d)
def quake(d=4.5, f=41.2, seed=3):
    """E1 as a building feels it."""
    t = tv(d); r = rng(f'quake{seed}'); y = np.sin(TAU*np.cumsum(f+75*np.exp(-t/.03))/SR)*(np.exp(-t/1.5))+.35*np.sin(TAU*2*f*t)*np.exp(-t/.9)+.10*nz(r, d, 30, 120, 1.0); return (np.tanh(y*1.4)*np.minimum(1, t/.002)*np.clip((d-t)/.6, 0, 1)).astype(F)
def dust(d=5, seed=0):
    """It comes down from the ceiling for seconds: sand, then a few stones."""
    r = rng(f'dust{seed}'); t = tv(d); y = nz(r, d, 2500, 9000, 99)*.18*np.minimum(1, t/.35)*np.exp(-t/1.6)*(1+.5*np.sin(TAU*.9*t)); n = len(t); y = np.r_[y, np.zeros(max(0, n-len(y)))][:n]
    for _ in range(46): a = float(.25+3.6*r.beta(1.4, 2.2)); i = int(a*SR); z = nz(r, .09, 500*r.uniform(.6, 2.5), 5200, .008)*r.uniform(.1, .7)*math.exp(-a*.4); k = min(len(z), n-i); y[i:i+k] += z[:k] if k > 0 else 0
    return (y*np.clip((d-t)/.5, 0, 1)).astype(F)
