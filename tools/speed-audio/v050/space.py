"""A bar in orbit without an echo: what the band of floor 6 needs on top of sea.py and rig41.
DRY switches every reverb and every delay of the older instruments off; the drummer damps his drums with towels and grabs his cymbals (Dead);
hush() stops the whole band within 30 ms. Theremin, bottleneck, breath, solar wind, whispering plants, rocket, and a diva in three sizes.
No recordings beyond the CC0 ones of 0.3.0; all voices are synthesized here."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sea as SEA, band30 as B30, songlib as SL, rig41 as R41, music_lib as ML, floor4 as F4
from sea import *
from band30 import _read
LANE6 = Path('/home/you/ashfall/campaign/speed/v050/floor6/music'); R41.MIX = LANE6/'cache'; R41.LANE = ML.LANE = LANE6
DRY = [True]
def _dry(f): return lambda x, *a, **k: np.zeros_like(two(x)) if DRY[0] else f(x, *a, **k)
for _m in (B30, SL, R41, ML, SEA, F4):
    for _n in ('verb', 'echo'):
        if _n in vars(_m): setattr(_m, _n, _dry(vars(_m)[_n]))
verb, echo = SEA.verb, SEA.echo


# ------------------------------------------------------------------ the drummer, 1974: towels on everything, hands on the cymbals
LEN = dict(kick=(.24, .10), kickring=(.24, .10), snare=(.20, .08), rimshot=(.22, .09), tshot=(.22, .09), stick=(.12, .05), rack=(.25, .095), mid=(.26, .10), floor=(.28, .11), low=(.30, .13), hat=(.10, .05), hatl=(.16, .07), sizzle=(.22, .10), open=(.22, .12), chik=(.12, .05), ride=(.28, .14), bell=(.25, .12), wash=(.34, .18), crash=(.42, .22), crash2=(.42, .22), china=(.34, .17), stack=(.22, .10))
class Dead(B30.Kit):
    """(seconds, damping) per drum; speed > 1: a drum kit for somebody sixty centimeters tall."""
    speed = 1.0
    def __init__(self, *a, **k): super().__init__(*a, **k); self.dead = DRY[0]
    def render(self, pre=0.0, loop=None):
        if not self.dead: return super().render(pre, loop)
        ev = [(h[0]+pre, *h[1:]) for h in self.hits]
        if loop: ev += [(h[0]-loop, *h[1:]) for h in ev if h[0]-loop > -1]+[(h[0]+loop, *h[1:]) for h in ev if h[0] < pre+.05]
        for t, name, vel, p, ring, fn in ev:
            close, oh, _, _, bus, _ = self.P[name]; d, tau = LEN[name]; d = (ring or d)/self.speed**.5; tau = tau/self.speed**.5; L = int(d*SR); u = np.arange(L)/SR; e = (np.exp(-u/tau)*np.clip((d-u)/(.35*d), 0, 1)).astype(F); i0 = int(round(t*SR)); g = .82+.18*vel
            def get(folder, k):
                x = smp(self.R+folder+'/'+fn); q = np.zeros((L, 2), F)
                for c in (0, 1): z = np.zeros(L, F); _read(np.ascontiguousarray(two(x)[:, c]).astype(F), np.arange(L)*self.speed, z); q[:, c] = z
                return q*e[:, None]*k*g
            def put(b, x):
                c = max(0, -i0); i = max(0, i0); a = min(len(x)-c, len(b)-i)
                if a > 0: b[i:i+a] += x[c:c+a] if b.ndim == 2 else x[c:c+a].mean(1)
            q = self.PAN.get(name, 0) if p is None else p; w = np.array([math.sqrt((1-q)/2), math.sqrt((1+q)/2)], F)
            for folder, cg in close: put(self.bus[bus], get(folder, cg)*(w if self.bus[bus].ndim == 2 else 1))
            put(self.bus['oh'], get(oh, 1.0))
        return self.bus
    def mix(self, style='', kick=0, snare=0, toms=0, cym=0, oh=0, room=0, t60=0):
        if not self.dead: return super().mix(kick=kick, snare=snare, toms=toms, cym=cym, oh=oh, room=room, t60=t60)
        b = self.bus; k = eq(b['kick'], ('hp', 32), ('pk', 74, 5, 1.0), ('pk', 340, -7, .9), ('pk', 2700, 6, .8), ('lp', 9000)); k = np.tanh(comp(k, -16, 4, 9, 60, 4, 4)*1.5)*.72
        s = eq(b['snare'], ('hp', 95), ('pk', 185, 5, 1.0), ('pk', 480, -3, 1.4), ('pk', 1900, 3, .8), ('hs', 6500, 2)); s = np.tanh(comp(s, -20, 4, 6, 60, 4, 5)*1.6)*.72
        t = eq(b['toms'], ('hp', 50), ('pk', 100, 5, .9), ('pk', 420, -7, .9), ('pk', 2600, 4, .8)); t = np.tanh(comp(t, -18, 3.5, 10, 70, 4, 5)*1.5)*.75
        c = eq(b['cym'], ('hp', 380), ('pk', 700, -3, 1), ('hs', 8000, 1)); o = eq(b['oh'], ('hp', 140), ('pk', 380, -5, .9), ('hs', 7500, 2))
        y = (k*db(kick-1))[:, None]+(s*db(snare-1.5))[:, None]+t*db(toms-.5)+c*db(cym-6.5)+o*db(oh-10); par = comp(y, -30, 8, 1.5, 45, 4, 12); return np.tanh((y*.86+np.tanh(par)*.18)*1.05).astype(F)
SL.Kit = Dead


def hush(s, stops, keep=()):
    """Everybody stops: (bar, beat, beats). 30 ms and there is nothing, because there is no room here that would answer."""
    def gate_(early):
        """Drums may be a little early after the silence (their hands are human); whatever holds a note opens on the beat, or its held note would peep out before it."""
        g = np.ones(s.N, F); r = int(.030*SR); lead, rise = (int(.010*SR), 96) if early else (0, 144)
        for b, q, l in stops:
            i, j = int(s.at(b, q)*SR), min(s.N, int(s.at(b, q+l)*SR)); o = np.ones(s.N, F); o[i:i+r] = (.5+.5*np.cos(np.linspace(0, np.pi, r)))[:s.N-i]; e = j if j >= s.N and not s.loop else j-lead; o[i+r:e] = 0; k = np.linspace(0, 1, rise); a = min(rise, s.N-e); o[e:e+a] = k[:a]
            if s.loop and a < rise: o[:rise-a] = k[a:]
            g *= o
        return np.concatenate([g[-pre:] if s.loop else np.ones(pre, F), g])[:, None]
    old = s.post; pre = int(PRE*SR); G = {q: gate_(q) for q in (True, False)}
    def post(s_, p, y): y = old(s_, p, y) if old else y; return y if p.name.startswith(tuple(keep) or ('\0',)) else (y*G[p.inst == 'kit' or p.name.startswith(('hands', 'gang'))][:len(y)]).astype(F)
    s.post = post; s.stops = list(stops); s.kept = tuple(keep); return s


# ------------------------------------------------------------------ things that sing
def cut_at_stops(s, notes, name=''):
    """A voice does not hold a note through a silence."""
    out = []
    for b, l, m, ex in notes:
        for sb, sq, sl in getattr(s, 'stops', []):
            z = sb*4+sq
            if b < z < b+l and not name.startswith(tuple(getattr(s, 'kept', ())) or ('\0',)): l = z-b
        out.append([b, l, m, ex])
    return out


def ether(s, name, level, notes, stem='hot', pan_=.0, glide=.07, vib=.32, gain=1.0, kind='crunch', att=.03, rel=.05, buzz=.5, dirt=.6, wet=0, t60=2.5, dly=0):
    """The theremin: a hand in the air and an amplifier that is too small for it."""
    def fn(s_, n, t_):
        f, a, v = SEA._line(s, cut_at_stops(s, notes, name), glide, att, rel); t = np.arange(s.N)/SR; m = f+vib*(.25+v)*np.sin(TAU*whole(6.1, s)*t); ph = np.cumsum(hz(m))/SR; ph += (round(ph[-1])-ph[-1])*t/s.L if s.loop else 0; x = TAU*ph; y = (np.sin(x+buzz*np.sin(x))+.3*np.sin(2*x+.6)+.13*np.sin(3*x))*a**1.3
        y = SEA._wrap(s, n, y.astype(F)); y = y*.35*(1-dirt)+amp(y*.22, kind, gain, 31)*dirt*2; y = pan(eq(y, ('hp', 120)), pan_); return y+verb(y, 'plate', t60, wet, 4)+(echo(y, s.beat*dly, .5, .4) if dly else 0)
    return s.make(name, stem, level, fn)


def bottle(p, bar, text, step=.5, vel=1.0, dyad=(), from_=-5):
    """Bottleneck: a finger made of glass. Every note is reached from the last one, never plucked in place."""
    S = p.song; prev = None; end = -9
    for b, l, m, ex in score(text, bar, step):
        d = l*S.beat*.985; a = prev-m if abs(b-end) < 1e-6 else from_; g = .05+.012*abs(a); bend = [(0, a), (.012, a), (.012+g, 0)]+([(d*.6, 0), (d, -8)] if '>' in ex else [(d*.5, 0), (d*.8, 2)] if '^' in ex else [])
        for z, q in enumerate((0, *dyad)): p.pl.note(b*S.beat, m+q, d, vel*(1.08 if '!' in ex else .92), 'open', string=z, bend=bend, vib=.75 if '~' in ex else .2)
        p.lead.append((b, l, m, '')); prev, end = m, b+l
    return p


def nova(s, name, level, notes, stem='base', size=1.16, wide=.55, vib=.45, glide=.055, drive=1.7, breath=.06, att=.018, rel=.05, wet=0, late=.022):
    """SUPER NOVA, the biggest star there is, sung twice so that she can hear herself. size: 1.16 the diva, .72 the red giant, 1.9 the white dwarf."""
    def take(c):
        def fn(s_, n, t_):
            N2 = [[b+(late if c else 0), l-(late if c else 0), m, ex] for b, l, m, ex in cut_at_stops(s, notes, name)]; N = s.N; f, a, v = SEA._line(s, N2, glide*(1+.5*c), att, rel); t = np.arange(N)/SR; V = {k: np.zeros(N) for k in 'aeiou'}; cur = N2[-1][3][:1] if s.loop else N2[0][3][:1]; cur = cur if cur and cur in 'aeiou' else 'a'; last = 0
            for b, l, m, ex in N2: i = int(b*s.beat*SR); V[cur][last:i] = 1; cur = ex[:1] if ex[:1] and ex[:1] in 'aeiou' else 'a'; last = i
            V[cur][last:] = 1; m = f+(-.05, .07)[c]+vib*(.15+v)*np.sin(TAU*whole((5.4, 5.9)[c], s)*t+c); fr = np.r_[hz(m), hz(m)]; src = ML._saw(fr, SR, 0.0, .3+.2*c)+.5*ML._saw(fr*1.003, SR, .3, .7); src = sig.lfilter([.45], [1, -.55], src)
            w = ring_noise(s, 91+c, 900, 9000); src = src+breath*np.r_[w, w]; out = np.zeros(2*N)
            for k, g in V.items():
                if g.any(): g = sig.lfilter([k1(45)], [1, k1(45)-1], np.r_[g, g]); out += g*sum(z*sig.sosfilt(biquad('bp', min(fz*size, 15000), 0, 7.0), src) for fz, z in SEA.FORM[k])
            y = np.tanh(out[N:]*a*drive*2).astype(F); y = SEA._wrap(s, n, y); y = eq(y, ('hp', 110*min(1, size)), ('pk', 2600*size**.5, 3, .9)); y = pan(y, (-wide, wide)[c]); return y+verb(y, 'plate', 2.8, wet, 5+c)
        return fn
    return [s.make(f'{name}{c}', stem, level, take(c)) for c in ((0, 1) if wide else (0,))]


# ------------------------------------------------------------------ things that breathe, blow, whisper and burn
def bent(x, *pts):
    """noise with a moving throat: [(lo, hi, weight curve)]"""
    return sum(eq(x, ('hp', lo), ('hp', lo), ('lp', hi), ('lp', hi))*w for lo, hi, w in pts)
def breaths(s, level, evs, stem='base', name='hands breath'):
    """Your own, inside the helmet. (bar, beat, beats, 'i' in or 'o' out)"""
    def go():
        out = []
        for j, (b, q, l, k) in enumerate(evs):
            d = l*s.beat; t = tv(d); u = t/d; x = rng(f'breath{j}').normal(size=len(t)).astype(F)
            y = bent(x, (900, 2600, (1-u)*.8), (1900, 5200, .25+.75*u))*np.sin(np.pi*u**.8)**1.3 if k == 'i' else bent(x, (260, 900, .4+.5*u), (700, 2300, (1-u)**.6))*np.minimum(1, u/.08)*(1-u)**1.4*1.2; out.append((s.at(b, q), pan(y.astype(F), (-.12, .12)[k == 'o'])))
        return out
    return bag(s, name, stem, level, go)


def wind(s, level, gusts, stem='base', name='hands wind', floor_=.16):
    """The sun blows: particles against a visor. (bar, beat, beats) per gust, strongest at two thirds."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; e = np.zeros(N)
        for b, q, l in gusts: u = np.clip((t-s.at(b, q))/(l*s.beat), 0, 1); e += (np.clip(u/.66, 0, 1)**1.8)*np.clip((1-u)/.18, 0, 1)**.8
        e = np.clip(e, 0, 1.2); out = np.zeros((N, 2), F); shim = .75+.25*np.sin(TAU*whole(2.3, s)*t+2*np.sin(TAU*whole(.7, s)*t))
        for c in (0, 1): x = lambda lo, hi, k: ring_noise(s, k+c, lo, hi).astype(F); out[:, c] = ((x(180, 700, 11)*(floor_+.5*e)+x(600, 2200, 21)*(.35*floor_+e**1.3*.9)+x(2200, 9000, 31)*e**2.2*1.1)*shim).astype(F)
        return SEA._wrap(s, n, out)
    return s.make(name, stem, level, fn)


def whispers(s, level, evs, stem='base', name='hands whisper'):
    """Leaves with something to say, far too close to the ear. (bar, beat, 'syllables', pan, strength): a e i o u vowels, s t h consonants, one 16th each"""
    def go():
        out = []; d = s.beat/4
        for j, (b, q, w, p, v) in enumerate(evs):
            for i, c in enumerate(w):
                if c == '.': continue
                r = rng(f'w{j}{i}{c}'); L = d*(1.25 if c in 'aeiou' else .9); t = tv(L); u = t/L; x = r.normal(size=len(t)).astype(F)
                if c in 'aeiou': y = sum(z*sig.sosfilt(biquad('bp', fr*1.25, 0, 5.0), x) for fr, z in SEA.FORM[c])*np.sin(np.pi*u)**.7*3.2
                elif c == 's': y = eq(x, ('hp', 4200), ('hp', 4200), ('lp', 10500))*np.sin(np.pi*u)*.9
                elif c == 't': y = eq(x, ('hp', 2600), ('lp', 9000))*np.exp(-t/.010)*1.2
                else: y = eq(x, ('hp', 700), ('lp', 3000))*np.sin(np.pi*u)*.5
                out.append((s.at(b, q)+i*d+r.normal(0, .004), pan((y*v*r.uniform(.8, 1.1)).astype(F), p)))
        return out
    return bag(s, name, stem, level, go)


def burn(s, level, on, full, off, stem='base', name='hands rocket'):
    """Forty loudspeakers on fire. on, full, off in beats."""
    def fn(s_, n, t_):
        N = s.N; b = np.arange(N)/SR/s.beat; e = np.clip((b-on)/.05, 0, 1)*np.clip((off-b)/.08, 0, 1)*(.35+.65*np.exp(-np.maximum(0, b-full)/14)); out = np.zeros((N, 2), F); crack = follow((np.abs(rng('crack').normal(size=N)) > 3.4).astype(F), .3, 9); crack = crack/crack.max()
        for c in (0, 1): out[:, c] = ((ring_noise(s, 51+c, 34, 160)*1.2+ring_noise(s, 61+c, 120, 900)*(.6+.8*crack)+ring_noise(s, 71+c, 900, 5000)*.28*(.4+crack))*e).astype(F)
        return SEA._wrap(s, n, np.tanh(out*.8).astype(F))
    return s.make(name, stem, level, fn)


def struck(s, level, evs, stem='base', name='hands bell'):
    """(bar, beat, sample file under the struck idiophones, speed, seconds, strength): dead dry"""
    return bag(s, name, stem, level, lambda: [(s.at(b, q), pan((ML.raw(ML.IDI+w, sp, d)*v).astype(F), .0)) for b, q, w, sp, d, v in evs])


def next_door(x, s, bar0, bar1, lp=230, level=-4.5):
    """Bars bar0 to bar1 of a finished mix are heard through a wall; then somebody opens the door."""
    i, j = int(s.at(bar0)*SR), int(s.at(bar1)*SR); y = np.concatenate([x[-SR:], x]); y = eq(y, ('lp', lp), ('lp', lp*1.3), ('pk', 95, 4, 1.2), ('pk', 210, 5, 3))[SR:]*db(level); w = np.zeros(len(x), F); f = int(.012*SR); w[i:j] = 1; w[i:i+f] = np.linspace(0, 1, f); g = int(.09*SR); w[j-g:j] = np.linspace(1, 0, g)**.7; return (x*(1-w[:, None])+y*w[:, None]).astype(F)
