"""Under water: what the band of floor 5 needs on top of rig41. Trem amps and spring tanks, brushes, an upright bass that only knocks, dub echoes,
steam and pistons, a heart, a current that sucks, a throat in the dark, a whale. No recordings beyond the CC0 ones of 0.3.0; the voices are synthesized here."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'v041')); sys.path.insert(1, str(Path(__file__).resolve().parent.parent/'pit'))
import rig41 as R41
from rig41 import *
import music_lib as ML
from band30 import _read
from floor4 import st, ch, bars, up8, band, clean, boom, together
def nz(r, d, lo, hi, tau): return np.resize(ML.nz(r, d+.001, lo, hi, tau), len(tv(d)))      # exactly as long as tv(d)
LANE5 = Path('/home/you/ashfall/campaign/speed/v050/floor5/music'); R41.MIX = MIX5 = LANE5/'cache'; R41.LANE = ML.LANE = LANE5


def aim(*d):
    """Target balance: the punk record plus d (dB per octave from 20-60 Hz up), as a share of the whole."""
    q = TGT+np.array(d+(0,)*(9-len(d))); return q-10*np.log10((10**(q/10)).sum())
def cut(f): return lambda s, p, y: eq(y, ('hp', f), ('hp', f))
def score(text, bar=0, step=.5):
    """'D4a/ - - .' -> [(beat, beats, midi, letters after the note)]"""
    out = []; b = bar*4.0
    for q in text.split('|'):
        assert len(q.split()) == round(4/step), (bar, q)
        for t in q.split():
            if t == '-': out[-1][1] += step
            elif t != '.': m = re.match(r'([A-G]#?\d)(.*)$', t); out.append([b, step, midi(m[1]), m[2]])
            b += step
    return out


# ------------------------------------------------------------------ guitars
def twang(s, name='twang', level=-19, stem='base', pan_=.0, inst='green', trem=0, depth=.6, wet=.6, t60=2.2, dly=0, fb=.4, dw=.3, seed=3, amp='clean', curve=None, gain=1.8, **k):
    """A guitar into a tremolo (trem = pulses per beat), into a spring tank."""
    def fx(s_, y, t):
        if trem: y = y*(1-depth*(.5+.5*np.tanh(2*np.sin(TAU*trem*t/s.beat+1.2))/np.tanh(2)))[:, None].astype(F)
        o = y+verb(y, 'spring', t60, wet, 1+seed % 3, 230, 5200); return o+echo(y, s.beat*dly, fb, dw) if dly else o
    return s.track(name, stem, inst, level, pan_, amp, curve, gain=gain, seed=seed, strum=True, fx=fx, **k)


def chop(s, name='skank', level=-21, stem='base', pan_=-.3, inst='black', fb=.5, wet=.45, dly=.75, seed=5, amp='crunch', lp=2600, spring=.3):
    """The offbeat, thrown into a tape echo that will not let go."""
    return s.track(name, stem, inst, level, pan_, amp, 'high', seed=seed, strum=True, fx=lambda s_, y, t: y+echo(y, s.beat*dly, fb, wet, lp, 7)+verb(y, 'spring', 1.8, spring, 2, 260, 4800))


def knocks(s, level=-19, stem='base', hp=85, room=.35):
    """An upright bass from the next room: fingers, wood, no floor under it."""
    return s.track('bass', stem, 'growl', level, .05, 'clean', None, gain=1.3, cab='woody', seed=4, feel=.006, room=0, fx=lambda s_, y, t: (lambda q: q+verb(q, 'room', .5, room, 5, 150, 5000))(eq(y, ('hp', hp), ('hp', hp), ('pk', 210, 4, 1), ('pk', 850, 6, .9), ('lp', 3800))))


# ------------------------------------------------------------------ small percussion, all through lay(), so it rings over the seam
def bag(s, name, stem, level, evs, wet=.2, t60=.6, kind='room', lp=7000): return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, kind, t60, wet, 6, 180, lp))(lay(n, evs(), s_)))
def brushes(s, level, pats, stem='base'):
    """x tap, o soft tap, s swish of an 8th, S of a quarter; 16ths."""
    def evs():
        r = rng(s.id+'/brush'); out = []
        for bar, n, p in pats:
            for b in range(n):
                for i, c in enumerate(p.replace(' ', '')):
                    if c == '.': continue
                    if c in 'xo': y = (nz(r, .2, 1300, 9500, .032)+.55*nz(r, .2, 190, 650, .035))*(.9 if c == 'x' else .45)
                    else: d = s.beat*(.5 if c == 's' else 1); y = nz(r, d, 1900, 7800, 9)*np.sin(np.pi*np.clip(tv(d)/d, 0, 1)**1.6)**1.4*.38
                    out.append((s.at(bar+b, i/4)+r.normal(0, .004)+s.swing*s.beat*(i % 4 == 2)-(0 if c in 'xo' else .02), pan((y*r.uniform(.85, 1.1)).astype(F), .25*math.sin(i*1.7+b))))
        return out
    return bag(s, 'hands brushes', stem, level, evs, .3, .5)


def steam(s, level, evs, stem='base', name='hands steam'):
    """p = a valve opens for a moment, h = it blows off for so many beats."""
    def go():
        r = rng(s.id+'/steam'); out = []
        for bar, q, l, k in evs:
            if k == 'p': y = nz(r, .3, 700, 8000, .045)+.8*nz(r, .3, 110, 420, .035)
            else: d = l*s.beat; t = tv(d); u = t/d; y = (nz(r, d, 2600, 11000, 99)*(1-u)**.7+nz(r, d, 700, 2600, 99)*u**.5*(1-u)**.5)*np.minimum(1, t/.012)*np.clip((d-t)/.05, 0, 1)*.6
            out.append((s.at(bar, q), pan(y.astype(F), r.uniform(-.7, .7))))
        return out
    return bag(s, name, stem, level, go, .25, .9)


def metal(s, level, evs, stem='base', name='hands metal', wet=.3, t60=.9):
    """(bar, beat, folder, speed, strength[, seconds]) struck iron from the CC0 sample library"""
    def go():
        r = rng(s.id+'/'+name); return [(s.at(b, q), pan((ML.raw(ML.vc(w, r), sp*r.uniform(.98, 1.02), (*d, 1.2)[0])*v).astype(F), r.uniform(-.5, .5))) for b, q, w, sp, v, *d in evs]
    return bag(s, name, stem, level, go, wet, t60)


def thump(f1=44, tau=.13, f0=105, d=.6, click=.25, seed=1): t = tv(d); y = np.sin(TAU*np.cumsum(f1+(f0-f1)*np.exp(-t/.024))/SR)*np.exp(-t/tau)*np.minimum(1, t/.0015); y = y+click*nz(rng(seed), d, 60, 900, .012); return np.tanh(y*1.7*np.clip((d-t)/.05, 0, 1)).astype(F)
def heart(s, level, beats_, stem='base', gap=.36, f=44, wet=.12):
    """lub on the beat, dub `gap` beats later; the only drum that may be louder than the kick"""
    a, b = thump(f, .15), thump(f*1.22, .10, 95, .5, .15, 2)*.62; return bag(s, 'hands heart', stem, level, lambda: [e for bar, q, v in beats_ for e in ((s.at(bar, q), a*v), (s.at(bar, q+gap), b*v))], wet, 1.1, lp=900)


def suck(d, seed=0, low=1.0):
    """Everything is pulled towards the mouth; it ends in nothing."""
    r = rng(f'suck{seed}'); t = tv(d); u = t/d; n = len(t); w = [np.clip(1-np.abs(u*3-k)/1.3, 0, 1) for k in range(4)]
    y = sum(nz(r, d, a, b, 99)*q for (a, b), q in zip(((160, 520), (450, 1300), (1100, 3200), (2800, 8500)), w))*u**2.1; f = 38*(150/38)**(u**1.6); y = y+low*1.6*np.sin(TAU*np.cumsum(f)/SR)*u**1.2; y = y*(1+.35*u*np.sin(TAU*np.cumsum(5+16*u)/SR)); return (np.tanh(y*.9)*np.clip((d-t)/.010, 0, 1)).astype(F)
def sucks(s, level, evs, stem='base', name='hands current'): return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(suck(l*s.beat, i), .0)) for i, (b, q, l) in enumerate(evs)], .15, .5)


def pumped(p, depth=.85, open_=.55, beats_=1):
    """The kick pushes the whole sound down and it comes back up: one breath per beat."""
    old = p.fx
    def fx(s, y, t): u = (t/s.beat/beats_) % 1; y = old(s, y, t) if old else y; return y*(1-depth*np.clip(1-u/open_, 0, 1)**1.4)[:, None].astype(F)
    p.fx = fx; return p


def opening(N, beat, notes, rest=.6):
    """how far the filter of the wub is open, sample by sample"""
    T = np.arange(N)/SR/beat; w = np.full(N, rest)
    for b, l, m, r, fr, v in sorted(notes, key=lambda q: q[0]): i, j = int(b*beat*SR), min(N, int((b+l)*beat*SR)); x = (T[i:j]-b)/l; w[i:j] = .5-.5*np.cos(TAU*r*(T[i:j]-b)) if r else np.sin(np.pi*np.clip(x, 0, 1))**.8
    return w
_wub41 = wub
def wub(s, stem, level, notes, **k): s.wubs = getattr(s, 'wubs', [])+list(notes); return _wub41(s, stem, level, notes, **k)


def breathe(s, notes, depth=6, names=('gtr', 'wall'), then=None):
    """The wall of guitars opens and closes with the wub instead of standing in front of it. Goes into s.post."""
    N = s.N; w = opening(N, s.beat, notes)
    g = db(-depth*(1-follow(np.r_[w, w].astype(F), 6, 12)[N:])).astype(F); s.post = lambda s_, p, y: (lambda z: z*_wrap(s, len(z), g)[:, None] if p.name.startswith(names) else z)(then(s_, p, y) if then else y); return notes


def wubs(bar, phrase, n=1, tr=0, every=None):
    """phrase [(beat, beats, midi, wobbles per beat, from, strength)] n times, `every` bars apart"""
    every = every or math.ceil(max(b+l for b, l, *_ in phrase)/4); return [((bar+k*every)*4+b, l, m+tr, r, None if fr is None else fr+tr, v) for k in range(n) for b, l, m, r, fr, v in phrase]


# ------------------------------------------------------------------ voices
def _line(s, notes, glide, att, rel):
    """One throat, one line: pitch (midi) and breath for every sample, settled over the seam. / from below  > falls away  ^ climbs away  ~ shakes"""
    N = s.N; f = np.zeros(N); add = np.zeros(N); a = np.zeros(N); v = np.zeros(N); cur = notes[-1][2] if s.loop else notes[0][2]; last = 0
    for b, l, m, ex in notes:
        i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); f[last:i] = cur; f[i:j] = m; last = j; cur = m; u = np.arange(j-i)/SR; d = max(.05, u[-1]); a[i:j] = np.clip((d-u)/.02, 0, 1)
        if '/' in ex: add[i:j] -= 4*np.exp(-u/.13)
        if '>' in ex: add[i:j] -= 7*np.clip((u/d-.55)/.45, 0, 1)**1.6
        if '^' in ex: add[i:j] += 5*np.clip((u/d-.6)/.4, 0, 1)**1.6
        if '~' in ex: v[i:j] = np.clip((u-.25)/.4, 0, 1)
    f[last:] = cur; lp = lambda x, ms, z: sig.lfilter([k1(ms)], [1, k1(ms)-1], np.r_[x, x]-z)[N:]+z if s.loop else sig.lfilter([k1(ms)], [1, k1(ms)-1], x-z)+z
    up_ = np.r_[a, a] if s.loop else a; e = _breath(up_, k1(att*1000), k1(rel*1000)); return lp(f, glide*1000, f[0])+add, (e[N:] if s.loop else e), lp(v, 80, 0)


@njit(cache=True)
def _breath(a, up_, dn):
    y = np.empty_like(a); e = 0.0
    for i in range(len(a)): e += (a[i]-e)*(up_ if a[i] > e else dn); y[i] = e
    return y


def _wrap(s, n, y): pre = int(PRE*SR); return np.concatenate([y[-pre:] if s.loop else np.zeros((pre,)+y.shape[1:], F), y]).astype(F)[:n]


def whale(s, name, level, notes, stem='base', pan_=.0, glide=.16, wet=.6, t60=3.2, bright=1.0, far=0, sub=.35, growl=.5):
    """BIG WALTER. Low reed-like partials, a creak when he starts, long slides, a sea around him."""
    def fn(s_, n, t_):
        f, a, v = _line(s, notes, glide, .10, .22); N = s.N; t = np.arange(N)/SR; r = rng(s.id+name); q = whole(4.6, s); o = np.zeros((N, 2)); da = np.maximum(0, np.gradient(a)*SR); push = follow(da.astype(F), 1, 240); push = push/(push.max()+1e-9)
        for c, det in ((0, -.045), (1, .05)):
            m = f+det+.32*v*np.sin(TAU*q*t+c*.5)+.10*np.sin(TAU*whole(.31, s)*t+c*2); ph = np.cumsum(hz(m))/SR; ph = ph+(2*round(ph[-1]/2)-ph[-1])*t/s.L; k = a*(.65+.35*np.sin(TAU*whole(.23, s)*t))*bright
            y = np.sin(TAU*ph+.7*k*np.sin(TAU*ph))+sum(g*k**(.4+.25*h)*np.sin(TAU*h*ph+h) for h, g in ((2, .55), (3, .42), (4, .2), (5, .16), (6, .08), (8, .05)))+sub*np.sin(np.pi*ph)
            creak = .5+.5*sig.sawtooth(TAU*np.cumsum(17+20*push)/SR); y = y*(1-growl*push*creak); o[:, c] = y*a**1.2
        y = _wrap(s, n, o.astype(F)); y = np.tanh(y*.9); y = eq(y, ('hp', 70), ('pk', 700, 4, .8), ('pk', 1700, 3, 1)); y = eq(y, ('lp', 1600-900*far)) if far else y; return pan2(y*(1-.55*far), pan_)+verb(y, 'plate', t60, wet, 4, 120, 4800-2500*far, .03)+echo(y, s.beat*1.5, .45, .28, 1800, 5)
    return s.make(name, stem, level, fn)
def pan2(y, p): return y*np.array([min(1, 1-p), min(1, 1+p)], F)


def throat(s, name, level, notes, stem='base', pan_=.0, glide=.11, breath=.10, vib=.38, wet=.5, t60=2.6, drive=1.4):
    """A crooner nobody can see: a reed, five mouth shapes (first letter after the note: a e i o u), breath, vibrato that comes late."""
    def fn(s_, n, t_):
        N = s.N; f, a, v = _line(s, notes, glide, .09, .16); t = np.arange(N)/SR; r = rng(s.id+name); V = {k: np.zeros(N) for k in 'aeiou'}; cur = notes[-1][3][:1] or 'a'; last = 0
        for b, l, m, ex in notes: i = int(b*s.beat*SR); V[cur][last:i] = 1; cur = ex[:1] if ex[:1] in 'aeiou' and ex else 'a'; last = i
        V[cur][last:] = 1; m = f+vib*v*np.sin(TAU*whole(5.1, s)*t)+.05*np.sin(TAU*whole(.7, s)*t); src = ML._saw(np.r_[hz(m), hz(m)], SR, 0.0, .3)+.6*ML._saw(np.r_[hz(m+.06), hz(m+.06)], SR, .3, .7); src = sig.lfilter([.35], [1, -.65], src)
        w = ring_noise(s, 77, 700, 8000); src = src+breath*np.r_[w, w]; out = np.zeros(2*N)
        for k, g in V.items():
            if g.any(): g = sig.lfilter([k1(70)], [1, k1(70)-1], np.r_[g, g]); out += g*sum(z*sig.sosfilt(biquad('bp', fr, 0, 7.0), src) for fr, z in FORM[k])
        y = np.tanh(out[N:]*a*drive*2).astype(F); y = _wrap(s, n, y); y = eq(y, ('hp', 110), ('hs', 5000, -3)); return pan(y, pan_)+verb(y, 'plate', t60, wet, 5, 200, 6000, .02)+echo(y, s.beat*.75, .4, .22, 2600, 5)
    return s.make(name, stem, level, fn)
FORM = {'a': ((730, 1), (1090, .55), (2440, .25), (3300, .12)), 'e': ((530, 1), (1840, .4), (2480, .25), (3400, .1)), 'i': ((300, 1), (2290, .3), (3010, .2), (3600, .1)), 'o': ((480, 1), (840, .6), (2410, .12), (3200, .06)), 'u': ((320, 1), (870, .4), (2240, .07), (3100, .03))}


def glow(ms, d, seed=0, hi=2600, lo=170, dark=.35):
    """A chord that lights up and goes out: saws through a closing filter and a small dirty amplifier."""
    t = tv(d); x = np.zeros(len(t), F); r = rng(f'glow{seed}{ms}')
    for m in ms:
        for q in (-.07, .06): x += ML._saw(np.full(len(t), hz(m+q)), SR, 0.0, float(r.uniform()))
    y = ML._ladder((x/len(ms)*.8).astype(F), (lo+(hi-lo)*np.exp(-t/dark)*np.minimum(1, t/.012)).astype(F), 1.1, SR)*np.exp(-t/(dark*1.7))*np.minimum(1, t/.004)*np.clip((d-t)/.04, 0, 1); return amp((y*.6).astype(F), 'crunch', .7, 12)
def wow(p, ms=5.0, cycles=5, extra=((1.6, 13),)):
    """The record is not quite round: everything on this track leans and staggers, a whole number of times per lap."""
    old = p.fx
    def fx(s, y, t):
        y = old(s, y, t) if old else y; w = ms*(1+np.sin(TAU*cycles*t/s.L))/2+sum(d*(1+np.sin(TAU*c*t/s.L+1))/2 for d, c in extra); pos = np.maximum(0, np.arange(len(y))-w*SR/1000); o = np.zeros_like(two(y))
        for c in (0, 1): q = np.zeros(len(y), F); _read(np.ascontiguousarray(two(y)[:, c]), pos, q); o[:, c] = q
        return o
    p.fx = fx; return p
