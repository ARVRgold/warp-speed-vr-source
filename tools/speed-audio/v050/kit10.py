"""What the band of floor 10 needs on top of the nine other floors: a desk for cues with many layers, four pedals, a polite box on the wall (its elevator band,
its click, its lamp), a fuse box that hums in tune, a rubber toy, a vacuum cleaner that sings, one string, rain on glass, and a room that grows around a chord.
Everything of the older floors is used as it is (city, realm, space, floor7, music_lib). No new recordings."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import city as CITY, realm, space, floor7 as F7
space.DRY[0] = False
from city import *
from city import _honk, _blat, _mem
from sea import _line, _wrap, _read
from space import hush, cut_at_stops, ether, bottle, nova, wind as gusts
from realm import court, courts, gurdy, shawm, war, side, pull, gong, quake, dust, pump, push, VM
from floor7 import HOOK as SEVEN, THIRD, hline, htext, hook as hook7, dead, zombies, horns, bones_, pipe, choir_, olas, cheer, trip, whistle, mbox, dings, tapestop
from song_take_it_back import HOOK, HOOK2, V1, CH, CH2, G as ROOT, Bs as DEEP, NEXT
R1, R2, R4 = ML.R1, ML.R2, ML.R4; JOY1, JOY2, JOY4 = ML.JOY1, ML.JOY2, ML.JOY4
LANE10 = Path('/home/you/ashfall/campaign/speed/v050/floor10/music'); R41.MIX = LANE10/'cache'; R41.LANE = ML.LANE = LANE10
CITY.PLACE.update(relay=(-.5, .4), ikick=(0, 1.1), isnare=(0, .8), ihat=(.3, .25), iopen=(-.3, .3), press=(0, .9), tick=(.2, .5), tock=(-.2, .5), taikorim=(.3, .5), caps=(.5, .25), rocker=(0, .9))
S4, T3 = .25, 1/3


# ------------------------------------------------------------------ the desk: as rig41.desk, but the part that plays alone may count for less, and long songs fit into the memory
def desk10(s, jobs=None):
    """s.alone: how much the balance of the first layer alone counts (.5 as before; 0 for cues whose layers come and go)."""
    s.parts = [p for p in s.parts if not (p.pl and not p.pl.notes)]; R41._S = s; pre = int(PRE*SR); st_ = {k: np.zeros((s.N+pre, 2), F) for k in s.stemset}; got = []; t0 = time.time(); bt = np.zeros(s.N+pre, F); order = sorted(range(len(s.parts)), key=lambda i: s.parts[i].inst != 'kit'); g = kg = None; alone = getattr(s, 'alone', .5)
    with ProcessPoolExecutor(jobs or getattr(s, 'jobs', R41.JOBS), mp_context=multiprocessing.get_context('fork')) as ex:
        kits = [i for i in order if s.parts[i].inst == 'kit']; rest = order[len(kits):]
        for i, y, l in ex.map(R41._do, kits): p = s.parts[i]; got.append((p.name, p.stem, l)); bt += y.mean(1); st_[p.stem] += y
        if bt.any():
            lo_, hi_ = np.abs(eq(bt, ('lp', 140))), np.abs(eq(bt, ('hp', 1200))); e = follow((lo_/(np.quantile(lo_, .98)+1e-6)+.6*hi_/(np.quantile(hi_, .98)+1e-6)).astype(F), 1.5, 70); g = db(-s.duck*np.clip(e*1.1, 0, 1))[:, None].astype(F)
            kd = follow((np.clip(lo_/(np.quantile(lo_, .985)+1e-6)*1.3-.12, 0, 1)).astype(F), 1.0, 60); kg = (1-db(-getattr(s, 'lowcut', 3.5)-getattr(s, 'lowduck', 9.0)*np.clip(kd*1.15, 0, 1)))[:, None].astype(F)
        for i, y, l in ex.map(R41._do, rest):
            p = s.parts[i]; got.append((p.name, p.stem, l))
            if g is not None and not p.name.startswith(('hands', 'gang')): y = (y-eq(y, ('lp', 130))*kg)*g
            st_[p.stem] += y; del y
    top = max(s.stemset.values())
    for k in st_: x = st_[k]; st_[k] = x*db(-16-lufs(x[pre:])[0]+(s.stemset[k]-top)) if np.abs(x).max() > 1e-6 else x
    cor = np.zeros(9); full = sum(st_.values())[pre:].mean(1); first = next(iter(st_.values()))[pre:].mean(1)
    for _ in range(3): cor = np.clip(cor+.85*(s.tgt-(1-alone)*ear.balance(fir(full, CEN, cor))-(alone*ear.balance(fir(first, CEN, cor)) if alone else 0)), -8, 8)
    cor -= cor[1:4].mean(); out = {}; seam = {}
    for k in list(st_):
        x = st_.pop(k)
        if np.abs(x).max() < 1e-6: out[k] = x[pre:]; continue
        n = len(x); x = fir(np.concatenate([x, x[pre:pre+9600] if s.loop else np.zeros((9600, 2), F)]), CEN, cor); x = eq(x, ('hp', 30)); x = x*db(-16-lufs(x[pre:])[0]); x = comp(x, -17, 2.0, 25, 160, 6, 1.5); x = np.tanh(x*1.2)/1.2; c = db(-1.7)
        for _ in range(4): x = limit((x*db(s.stemset[k]-lufs(x[pre:])[0])).astype(F), c, 144, 120)
        x = x[:n]; a, z = x[pre-4800:pre], x[-4800:]; seam[k] = 100*float(np.abs(a-z).max()/(np.abs(z).max()+1e-6)) if s.loop else 0; out[k] = x[pre:].copy()
    if not s.loop:
        t = np.arange(s.N)/SR; tr = min(getattr(s, 'ring', s.bars*4*s.beat), s.L-.1); u = np.clip((t-tr)/(s.L-tr), 0, 1); w = (10**(-1.6*u)*np.cos(u*np.pi/2)**.7).astype(F)[:, None]
        for k in out: out[k] = out[k]*w
    return out, dict(sec=time.time()-t0, eq=cor.round(1).tolist(), seam=seam, silent=[f'{n}@{q}' for n, q, l in got if l < -65])


# ------------------------------------------------------------------ four pedals
@njit(cache=True, fastmath=True)
def _svf(x, fc, k, sr):
    """A swept band-pass, the heart of a wah pedal. k = 1/Q."""
    n = len(x); y = np.empty(n, np.float32); a = b = 0.0
    for i in range(n): g = math.tan(3.14159265*min(fc[i], sr*.2)/sr); d = 1/(1+g*(g+k)); v = x[i]-b; p = d*(a+g*v); q = b+g*p; a = 2*p-a; b = 2*q-b; y[i] = p*k
    return y


def wah(rate=None, env=0.0, lo=360, hi=2300, q=3.4, mix=.9, shape=1.3, phase=0.0):
    """rate: how often the foot goes down per beat (a number, or a function of the beat); env: how much the hand moves the foot."""
    def fx(s, y, t):
        T = t/s.beat; m = np.abs(y.mean(1)); w = (.5-.5*np.cos(TAU*(rate(T) if callable(rate) else rate*T)+phase))**shape if rate else np.zeros(len(t))
        if env: e = follow(m.astype(F), 3, 110); w = np.clip((1-env)*w+env*np.clip(e/(np.quantile(e, .96)+1e-9), 0, 1)**1.2, 0, 1)
        fc = lo*(hi/lo)**w; o = np.stack([_svf(np.ascontiguousarray(y[:, c]).astype(F), fc, 1/q, SR) for c in (0, 1)], 1)*q; o = np.tanh(o*1.6/(np.quantile(np.abs(o), .995)+1e-9))*np.quantile(np.abs(y), .995); return (o*mix+y*(1-mix)).astype(F)
    return fx
def slices(pat, per=4, soft_=.0045, floor_=.03):
    """The tremolo pedal: time comes in slices. pat: 'x.xx' in `per` steps a beat; o = half open."""
    pat = pat.replace(' ', '').replace('|', '')
    def fx(s, y, t):
        d = s.beat/per*SR; k = int(soft_*SR)//2; pos = (t[0]*SR+np.arange(-k, len(y)+k))/d; i = np.floor(pos+1e-6).astype(np.int64); v = np.array([{'x': 1.0, 'o': .5, '.': floor_}[c] for c in pat])[i % len(pat)]; g = v*np.clip(1.06-(pos-i)*.55, 0, 1)**(v > .1); h = np.hanning(2*k+3)[1:-1]; return (y*np.convolve(g, h/h.sum(), 'valid')[:, None]).astype(F)
    return fx
def tapes(beats=.75, fb=.55, wet=.6, lp=2600, taps=8, spring=0.0): return lambda s, y, t: y+echo(y, s.beat*beats, fb, wet, lp, taps)+(verb(y, 'spring', 2.2, spring, 1) if spring else 0)
def make_way(s, notes, depth=6, names=('gtr', 'wall')):
    """As sea.breathe, but only while the wub speaks: everywhere else the wall stands at full height. Adds to s.post."""
    old = s.post; w = opening(s.N, s.beat, notes, 1.0); g = db(-depth*(1-follow(np.r_[w, w].astype(F), 6, 12)[s.N:])).astype(F); pre = int(PRE*SR); G = np.concatenate([g[-pre:] if s.loop else np.ones(pre, F), g])[:, None]
    def post(s_, p, y): y = old(s_, p, y) if old else y; return (y*G[:len(y)]).astype(F) if p.name.startswith(names) else y
    s.post = post; return notes
def after(p, *f):
    """more boxes behind what a track already has"""
    old = p.fx
    def fx(s, y, t):
        y = old(s, y, t) if old else y
        for q in f: y = q(s, y.astype(F), t)
        return y
    p.fx = fx; return p


# ------------------------------------------------------------------ guitars
def gliss(p, bar, beat, beats, m0, m1, step=S4, vel=.95, curve=1.0):
    """The surf hand picks on while the other one slides down the whole neck."""
    S = p.song; n = int(round(beats/step))
    for k in range(n): a, b = (m0+(m1-m0)*((k+j)/n)**curve for j in (0, 1)); c = round(a); d = step*S.beat; p.pl.note(S.at(bar, beat+k*step), c, d*.98, vel*(1 if k % 2 == 0 else .82), 'open', string=0, bend=[(0, a-c), (d, b-c)])
    p.lead.append((bar*4+beat, beats, round(m0), 'n')); return p
def onestring(text):
    """8th note text -> 16ths, all on one string: a jump is a slide, and the hand never stops."""
    out = []; last = '.'
    for t in text.split():
        if t == '|': out.append(t); continue
        if t == '-': out += [last.translate(str.maketrans('', '', '!/\\')) if last != '.' else '.']*2
        elif t == '.': last = '.'; out += ['.', '.']
        else: last = t; out += [t, t.translate(str.maketrans('', '', '!/\\'))]
    return ' '.join(out)
def tune(p, bar, beat, beats, m, wrong, vel=.7):
    """One string is tuned while it rings: it starts `wrong` semitones off, overshoots a little, and arrives."""
    d = beats*p.song.beat; p.pl.note(p.song.at(bar, beat), m, d*.97, vel, 'open', string=0, bend=[(0, wrong), (d*.22, wrong*.95), (d*.40, wrong*.4), (d*.52, -wrong*.16), (d*.66, 0)]); p.lead.append((bar*4+beat, beats, m, 'n')); return p
def oct_(text, k=1):
    """riff text k octaves up"""
    return re.sub(r'([A-G]#?)(\d)', lambda m: f'{m[1]}{int(m[2])+k}', text)
def tr(text, k):
    """riff text k semitones up"""
    return re.sub(r'([A-G]#?\d)', lambda m: F7.nm(midi(m[1])+k), text)
def deep(text): return R41.low(text)
def six(t):
    """8ths -> 16ths with palm mutes in the holes: the same riff on faster feet"""
    out = []; last = 'E2'
    for q in t.split():
        if q == '|': out.append(q); continue
        if q == '.': out += ['.', f'{last}m']
        elif q == '-': out += ['-', '-']
        else: last = re.match(r'[A-G]#?\d', q)[0]; out += [q, '.' if '!' in q else f'{last}m']
    return ' '.join(out)


# ------------------------------------------------------------------ the box on the wall
def rocker(seed=0, on=False):
    """A light switch, very near: a spring gives way, plastic lands on plastic, the wall behind it answers."""
    r = rng(f'rocker{seed}'); d = .32; y = np.zeros(int(d*SR)); u = 1.12 if on else 1.0
    for t0, g in ((0, .45), (.0075, 1.0)): q = (ML.modal(u*np.array([640, 1180, 1930, 3100, 4700]), [.8, 1, .8, .5, .3], [.014, .011, .008, .005, .004], .2, r)+1.1*nz(r, .2, 900, 7000, .0035)+.9*ML.modal(u*np.array([96, 163, 240]), [1, .8, .5], [.045, .035, .025], .2, r))*g; i = int(t0*SR); y[i:i+len(q)] += q[:len(y)-i]
    return norm(np.tanh(y*1.3)).astype(F)
def clicks(s, level, evs, stem='base', name='hands click', wet=.12): return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(rocker(k % 3)*v, .0)) for k, (b, q, v) in enumerate(evs)], wet, .35)
def lampbuzz(d, m=43, seed=0):
    """The green lamp goes on: a little transformer that takes a breath before it does something."""
    r = rng(f'lamp{seed}'); t = tv(d); u = t/d; f = hz(m); ph = f*t; y = sum(a*np.sin(TAU*f*h*t+h) for h, a in ((2, .8), (3, .3), (4, .7), (6, .5), (8, .4), (12, .25), (18, .15))); y = np.tanh(y*1.8)*(.75+.25*np.sin(TAU*f*t))+.25*nz(r, d, 1500, 6000, 99)*np.maximum(0, np.sin(TAU*ph))**8; return (y*np.minimum(1, t/.012)*(.35+.65*u)*np.clip((d-t)/.006, 0, 1)).astype(F)*.6
def lamps(s, level, evs, stem='base', name='hands lamp'): return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(lampbuzz(l*s.beat, seed=k), .2)) for k, (b, q, l) in enumerate(evs)], .2, .4)


def muzak(s, level, chords, tune_=None, stem='base', wet=.4, name='muzak'):
    """The elevator band that lives in the box. chords: riff text of soft chords for the organ (8ths); tune_: a line for somebody who whistles because he is paid to."""
    ps = [ML.organ(s, name+' organ', stem, level-2.5, [(0, chords, .5, 0)], -.25, gain=.55, amp_='clean', hp=190, vib=.008, tone=(1, .45, .12, .16, 0, .05), slap=.12, gate=.8, fx=lambda s_, y, t: chorus(y, whole(6.2, s_), .7, 4, .5)+verb(y, 'plate', 1.3, wet, 4, 250, 5200))]
    if tune_: ps.append(whistle(s, name+' whistle', level-1.0, tune_, stem, pan_=.25, wet=.5, far=.25))
    return ps
def nylon(s, level, stem='base', pan_=.3, name='nylon'): return court(s, 'lute', name, level, stem, pan_, wet=.3, t60=1.0, hall='plate')


def fuse(s, level, notes, stem='base', name='hum', steady=.22, base_=31, drive=1.7):
    """A fuse box that hums, and it hums the tune: iron plates that shake twice per turn of the current. notes: score() lists; between them it idles on G."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; f, a, v = _line(s, notes, .010, .006, .045); ph = np.cumsum(hz(f))/SR; ph += (round(ph[-1])-ph[-1])*t/s.L; w = lambda p: .55*np.sin(TAU*p)+1.0*np.sin(TAU*2*p+.4)+.42*np.sin(TAU*3*p)+.6*np.sin(TAU*4*p+1)+.28*np.sin(TAU*6*p)+.22*np.sin(TAU*8*p+2)+.1*np.sin(TAU*12*p)
        idle = whole(hz(base_), s)*t; y = np.tanh(w(ph)*drive)*a+steady*w(idle)*(.8+.2*np.sin(TAU*whole(.4, s)*t)); y = y+.10*ring_noise(s, 71, 900, 5000)*np.maximum(0, np.sin(TAU*2*ph))**6*a
        y = _wrap(s, n, y.astype(F)); y = eq(y, ('pk', 196, 4, 1.4), ('pk', 392, 3, 2), ('lp', 4200)); return two(y)+verb(y, 'room', .45, .22, 5, 120, 2500)
    return s.make(name, stem, level, fn)


# ------------------------------------------------------------------ toys and household
def squeak(m, d, seed=0, hard=1.0):
    """A rubber animal from the bath tub: a reed the size of a lentil, a foot on it, and the air that comes back in."""
    r = rng(f'squeak{seed}'); back = .11; n = int((d+back+.03)*SR); t = np.arange(n)/SR; q = m-7*np.exp(-t/.013)+1.1*np.exp(-((t-.05)/.03)**2)-6*np.clip((t-d*.86)/(d*.14), 0, 1)**2+.35*np.sin(TAU*6.3*t+r.uniform(0, 6))*np.clip((t-.12)/.1, 0, 1); x = ML._saw(hz(q), SR, .13, .2)+.4*ML._saw(hz(q+.13), SR, .31, .7); e = np.minimum(1, t/.007)*np.clip((d-t)/.02, 0, 1)*(1-.25*t/d)
    b = np.clip((t-d-.02)/.008, 0, 1)*np.clip((d+back-t)/.03, 0, 1); z = ML._saw(hz(m+8.5+3*np.clip((t-d)/back, 0, 1)), SR, .2, .5)*b*.22; w = nz(r, n/SR+.001, 1500, 9000, 99)[:n]*(.10*e+.10*b); y = np.tanh((x*e+z)*2.6*hard)*.6+w; return eq(y.astype(F), ('hp', 520), ('pk', 1350, 7, 2.2), ('pk', 2900, 7, 2.4), ('pk', 4600, 3, 2), ('lp', 9500))*.5
def toys(s, name, level, notes, stem='base', pan_=.2, wet=.4, t60=1.6): return bag(s, name, stem, level, lambda: [(b*s.beat, pan(squeak(m, max(.09, l*s.beat*.82), k, 1.15 if '!' in ex else 1), pan_)) for k, (b, l, m, ex) in enumerate(notes)], wet, t60, 'plate', 6000)


def vacuum(s, name, level, notes, stem='base', pan_=.0, glide=.07, idle=.30, air_=.5, wet=.2, drive=1.0, rest=40):
    """A vacuum cleaner that sings: twenty two copper plates pass a carbon brush, the fan whistles above it, and all of it slides from note to note because iron is heavy."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; f, a, v = _line(s, notes, glide, .05, .09); f = f-(1-np.clip(a*1.6, 0, 1))*3.0; m = f+.30*v*np.sin(TAU*whole(5.2, s)*t); ph = np.cumsum(hz(m))/SR; ph += (round(ph[-1])-ph[-1])*t/s.L; fr = np.r_[hz(m), hz(m)]; x = (ML._saw(fr, SR, .0, .1)+.7*ML._saw(fr*1.004, SR, .22, .6)+.35*ML._saw(fr*.5, SR, 0.0, .3))[N:]; fan = np.sin(TAU*7*ph+1.3*np.sin(TAU*ph))*.30+np.sin(TAU*11*ph)*.12
        ripple = 1+.22*np.sin(TAU*whole(23, s)*t)*(.4+.6*(1-a)); g = idle+(1-idle)*a; y = (x*.55+fan*(.4+.6*a))*g*ripple+air_*(.35*ring_noise(s, 81, 260, 1400)+.22*ring_noise(s, 82, 1800, 7500))*(.55+.45*a); y = _wrap(s, n, np.tanh(y*1.3).astype(F)); y = amp(y*.34, 'crunch', drive, 15, 'horn')*.8+y*.25; y = eq(y, ('hp', 150), ('pk', 820, 4, 1.2), ('pk', 2200, 4, 1.1), ('lp', 9000)); return pan(y.astype(F), pan_)+verb(y, 'room', .8, wet, 5)
    return s.make(name, stem, level, fn)
def rain(s, level, drops=5.0, stem='base', name='hands rain', heavy=.3):
    """On the window, not on you. Drops per second near enough to be heard one by one; each of them is as big as a head."""
    def fn(s_, n, t):
        r = rng(s.id+name); N = s.N; T = np.arange(N)/SR; bed = np.stack([ring_noise(s, 91+c, 1200, 7500)*(.8+.2*np.sin(TAU*whole(.13, s)*T+c))+.4*ring_noise(s, 95+c, 300, 1200) for c in (0, 1)], 1)*.10; evs = []
        for k in range(int(drops*s.L)):
            f = r.uniform(420, 2600); d = .09; u = tv(d); y = np.sin(TAU*np.cumsum(f*(1+.5*np.minimum(1, u/.03)**2))/SR)*np.exp(-u/r.uniform(.006, .02))+.6*nz(r, d, 1500, 8000, .003); evs.append((r.uniform(0, s.L), pan((y*r.uniform(.05, 1)**2.2).astype(F), r.uniform(-.95, .95))))
            if r.random() < heavy/drops: evs.append((r.uniform(0, s.L), pan(thump(r.uniform(58, 95), .07, 150, .3, .7, k)*r.uniform(.3, .8), r.uniform(-.6, .6))))
        y = lay(n, evs, s); return _wrap(s, n, bed.astype(F))+y+verb(y, 'hall', 2.6, .35, 4, 250, 6000)
    return s.make(name, stem, level, fn)
def bubbles(s, level, evs, stem='base', name='hands bubbles', wet=.35):
    """(bar, beat, how many, how big): the filter of the tank, and everybody who breathes out"""
    def go():
        r = rng(s.id+name); out = []
        for b, q, c, z in evs:
            t0 = s.at(b, q)
            for k in range(c): f = r.uniform(260, 1100)/z; d = .12; u = tv(d); y = np.sin(TAU*np.cumsum(f*(1+1.6*(u/d)**1.5))/SR)*np.exp(-u/.03)*np.minimum(1, u/.002); out.append((t0+k*r.uniform(.03, .11)+r.uniform(0, .02), pan((y*r.uniform(.3, 1)).astype(F), r.uniform(-.8, .8))))
        return out
    return bag(s, name, stem, level, go, wet, 1.4, 'plate', 4500)
def water(depth=1500, sway=.35, amount=1.0, free=()):
    """Everything is under the surface: treble is lost, and how much of it is lost moves with the waves. free: names that swim above it."""
    def post(s, p, y):
        if p.name.startswith(tuple(free) or ('\0',)): return y
        n = len(y); t = np.arange(n)/SR-PRE; w = .5+.5*np.sin(TAU*whole(1/(4*s.beat), s)*t) if s.loop else .5; f = (depth*2**(sway*3*(w-.5))).astype(F) if s.loop else np.full(n, depth, F); x = two(y); o = np.stack([_lp(np.ascontiguousarray(x[:, c]).astype(F), f, SR) for c in (0, 1)], 1); return (o*amount+x*(1-amount)).astype(F)
    return post
@njit(cache=True, fastmath=True)
def _lp(x, f, sr):
    y = np.empty_like(x); a = b = c = 0.0
    for i in range(len(x)): g = 1-math.exp(-6.28318*f[i]/sr); a += g*(x[i]-a); b += g*(a-b); c += g*(b-c); y[i] = c
    return y
def speaker(lo=480, hi=2700, dirt=2.4):
    """Out of a walkie-talkie that lies on the floor."""
    return lambda s, y, t: two(eq(np.tanh(eq(y.mean(1), ('hp', lo), ('hp', lo), ('lp', hi))*dirt/(np.quantile(np.abs(y), .995)+1e-9)).astype(F), ('hp', lo), ('lp', hi), ('lp', hi), ('pk', 1500, 6, 2)))
def pss(s, level, evs, stem='base', name='hands can'):
    """a can is opened"""
    def one(k): r = rng(f'can{k}'); d = .5; t = tv(d); return (nz(r, d, 2500, 12000, .13)*np.minimum(1, t/.004)*.7+ML.modal(np.array([1900, 2900, 4400]), [1, .7, .5], [.01, .008, .005], d, r)+np.roll(ML.modal(np.array([1300, 2300]), [.6, .4], [.012, .008], d, r), int(.07*SR))*(t > .069)).astype(F)
    return bag(s, name, stem, level, lambda: [(s.at(b, q), pan(one(k), p)) for k, (b, q, p) in enumerate(evs)], .25, .5)


# ------------------------------------------------------------------ people
def tib(s, stem, level, evs, name='gang tib', up_=0, long=.62, wet=.4):
    """TAKE! IT! BACK! on 1, 2, 3. evs: [(bar, semitones)] or [(bar, semitones, beat)]"""
    return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'room', .7, wet, 3))(lay(n, [(s.at(b, (z or (0,))[0]+q)-ML.GANGPRE, ML.gang(w, (k+q) % 4, .34 if w != 'back' else long, 2+tr_+up_)*(1.6 if w == 'it' else 1.3)) for k, (b, tr_, *z) in enumerate(evs) for q, w in enumerate(('take', 'it', 'back'))], s_)))
def sung(s, stem, level, evs, name='gang hook', size=7, wet=.3, low_=False):
    """The whole band sings. evs: [(bar, riff text, semitones)]"""
    N = [(bar*4+q, l, m+k+(-12 if low_ else 0)) for bar, tx, k in evs for q, l, m, a in ML.notes(tx, 0)]; return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'plate', 1.4, wet, 2)+echo(y, s.beat*.75, .25, .12))(lay(n, [(s.at(int(q//4), q % 4)-.02, ML.sing((m,), max(.12, l*s.beat*.96), int(q*2)+m, size)) for q, l, m in N], s_)))
def polite(s, name, level, notes, stem='base', pan_=.15, wet=.5, vib=.25):
    """It cannot sing, so it hums, exactly in tune. One voice, no breath, a small round loudspeaker."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; f, a, v = _line(s, notes, .018, .05, .14); m = f+vib*v*np.sin(TAU*whole(5.0, s)*t); ph = np.cumsum(hz(m))/SR; ph += (round(ph[-1])-ph[-1])*t/s.L if s.loop else 0; src = ML._saw(np.r_[hz(m), hz(m)], SR, 0.0, .3)[N:]; src = sig.lfilter([.12], [1, -.88], src)*2.2; o = np.sin(TAU*ph)*.5+sum(g*sig.sosfilt(biquad('bp', fr, 0, 6.0), src) for fr, g in ((300, 1.0), (750, .5), (2250, .22))); y = _wrap(s, n, (o*a).astype(F)); y = eq(y, ('hp', 200), ('lp', 4200)); return pan(y, pan_)+verb(y, 'plate', 1.8, wet, 5, 250, 4500)
    return s.make(name, stem, level, fn)


# ------------------------------------------------------------------ a chord that is too big
def grow(s, x, t0, sec=9.0, drop=.80, size=9.0, wet=1.0):
    """From t0 on the world gets bigger: the chord sinks because everything takes longer now, and the garage around it becomes a hall, a cathedral, a sky."""
    n = len(x); i = int(t0*SR); u = np.clip((np.arange(n)-i-.5*SR)/(sec*SR), 0, 1); r = 1-(1-drop)*(3*u**2-2*u**3); pos = np.cumsum(r)-1; pos = np.maximum(0, pos-pos[max(0, i-1)]+i-1) if i else pos; pos[:i] = np.arange(i); y = np.zeros_like(x)
    for c in (0, 1): q = np.zeros(n, F); _read(np.ascontiguousarray(x[:, c]), np.minimum(pos, n-8), q); y[:, c] = q
    w = lambda a, b: np.clip((np.arange(n)-i)/SR/sec-a, 0, b)/b; own = y.copy(); own[:max(0, i-240)] = 0
    for t60, a, g, lp in ((2.2, .00, .5, 7000), (5.0, .15, .8, 5500), (size, .35, 1.1, 4200)): y = y+verb(own, 'hall', t60, g*wet, int(t60), 90, lp, .02+.01*t60)*w(a, .35)[:, None].astype(F)
    return y.astype(F)
def big(B, s, bar, q=0): boom(B, s, bar, q); [B.K.kit.hit(s.at(bar, q), d, 1.0, tight=True) for d in ('china', 'floor', 'wash')]
def once(s, name, level, evs, stem='base', wet=.2, t60=2.0): return bag(s, name, stem, level, lambda: [(s.at(b, q), y() if callable(y) else y) for b, q, y in evs], wet, t60, 'hall', 6500)
