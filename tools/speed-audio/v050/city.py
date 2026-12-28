"""The city: what the band of floor 9 needs on top of rig41 and sea. A brass section, a slap bass through a quacking filter, car horns, a siren that can sing,
rails, washing machines, congas in two sizes (a man's and a gorilla's), windows, feet that are not in step. No recordings beyond the CC0 ones of 0.3.0."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sea import *
from sea import _line, _wrap
LANE9 = Path('/home/you/ashfall/campaign/speed/v050/floor9/music'); R41.MIX = LANE9/'cache'; R41.LANE = ML.LANE = LANE9


class City(Tune):
    """sw16: how far the second 16th of every eighth leans back (0 straight, .33 shuffle). Everything that asks at() leans with it."""
    sw16 = 0.0
    def at(self, bar, beat=0):
        x = beat*2; i = math.floor(x+1e-9); u = max(0.0, x-i); g = self.sw16; u = u*(1+g) if u <= .5 else (1+g)/2+(u-.5)*(1-g); return (bar*4+(i+u)/2)*self.beat


def street(y, wet=.3, lp=2600, taps=((.083, -.7, .8), (.171, .6, .6), (.262, -.3, .42), (.395, .5, .3))):
    """The front of the house opposite, the one behind it, the crossing."""
    m = eq(two(y).mean(1), ('hp', 250), ('lp', lp)); out = np.zeros((len(m), 2), F)
    for d, p, g in taps: k = int(d*SR); q = np.zeros(len(m), F); q[k:] = m[:-k]; out += pan(q, p)*g
    return out*wet


# ------------------------------------------------------------------ hands, sticks, things: takes of a sound, then grids
def _mem(f, amps, dec, d, r, bend=.06, tb=.03):
    """A skin over a barrel: the partials of a round membrane, a pitch that falls as the skin comes back."""
    t = tv(d); ph = np.cumsum(1+bend*np.exp(-t/tb))/SR; return sum(a*np.sin(TAU*f*q*ph+r.uniform(0, 1.2))*np.exp(-t/k) for q, a, k in zip((1, 1.58, 2.14, 2.31, 2.66, 2.93, 3.17, 3.6), amps, dec))
def _snd(name, r):
    U = r.uniform; f = U(.985, 1.015)
    if name in ('hi', 'lo', 'tumba'): q = {'hi': 262, 'lo': 196, 'tumba': 139}[name]*f; return norm(_mem(q, (1, .42, .2, .22, .12, .1, .07, .05), (.17, .09, .07, .06, .05, .04, .03, .03), .7, r, .05)+1.0*nz(r, .7, 450, 3800, .008)+.35*nz(r, .7, 2500, 7000, .004)+.25*np.sin(TAU*q*.5*tv(.7))*np.exp(-tv(.7)/.05))
    if name == 'slap': return norm(_mem(268*f, (.5, .4, .5, .4, .5, .4, .4, .4), (.03, .035, .04, .035, .035, .03, .03, .025), .3, r, .1, .01)+1.5*nz(r, .3, 900, 5200, .014)+.6*nz(r, .3, 2200, 9000, .005))
    if name == 'palm': return norm(_mem(92*f, (1, .3, .15, .1), (.09, .05, .03, .03), .4, r, .15)+.7*nz(r, .4, 180, 1600, .014))
    if name == 'tip': return norm(.6*_mem(300*f, (.5, .4, .3, .2), (.02, .02, .02, .02), .12, r)+nz(r, .12, 700, 3600, .007))
    if name in ('KB', 'KO', 'KH'):                              # KING CONGA: a skin as wide as a street; the block under it answers
        q = {'KB': 41, 'KO': 58, 'KH': 82}[name]*f; d = 1.7; y = _mem(q, (1.25, .55, .4, .35, .28, .2, .16, .12), (.42, .26, .2, .17, .14, .11, .09, .07), d, r, .38, .035); y = np.tanh(y*1.5)
        z = nz(r, d, 130, 1000, .07)*.75+nz(r, d, 700, 4800, .022)*.7+raw_('tom_22/mallet/cl', '_vl5', r, .62, d)*.55*(1 if name != 'KB' else .7); return norm(np.tanh((y+z)*1.15)*np.clip((d-tv(d))/.3, 0, 1))
    if name == 'KS': d = .9; y = _mem(150*f, (.7, .6, .7, .5, .5, .4, .4, .3), (.07, .08, .08, .07, .06, .05, .05, .04), d, r, .3, .015)+1.3*nz(r, d, 500, 3600, .03)+.6*nz(r, d, 120, 500, .06)+.5*raw_('snare_14/rimshot/top', '_vl6', r, .55, d); return norm(np.tanh(y*1.2))
    if name == 'glass':                                         # forty floors of windows shake in their frames
        d = .75; y = np.zeros(int(d*SR)); n = 26
        for k in range(n): i = int((.03+abs(r.normal(0, .13)))*SR); q = ML.modal(U(1500, 6200, 3), U(.3, 1, 3), U(.012, .05, 3), .16, r)*U(.2, 1)*math.exp(-i/SR/.22); m = min(len(q), len(y)-i); y[i:i+max(0, m)] += q[:max(0, m)]
        return norm(y+.25*nz(r, d, 1800, 7000, .16)*np.abs(y).max())
    if name == 'drum':                                          # the steel barrel of a washing machine, wet inside
        d = .6; y = ML.modal(f*np.array([74, 109, 163, 238, 305, 421, 588, 870]), [1, .8, .65, .5, .4, .3, .2, .12], [.11, .13, .1, .09, .07, .05, .04, .03], d, r, 1.6)+.35*nz(r, d, 250, 1500, .022); return norm(np.tanh(y*1.1))
    if name == 'drumhi': d = .5; y = ML.modal(f*np.array([152, 221, 317, 466, 640, 905, 1330]), [1, .8, .7, .5, .4, .3, .2], [.08, .09, .08, .06, .05, .04, .03], d, r, 1.2)+.45*nz(r, d, 500, 4000, .016); return norm(np.tanh(y*1.1))
    if name == 'slosh': d = .3; t = tv(d); u = t/d; y = nz(r, d, 380, 1500, 9)*np.sin(np.pi*u)**1.4+.6*nz(r, d, 1500, 5200, 9)*np.sin(np.pi*np.clip(u*1.5-.4, 0, 1))**2; k = 1+.5*np.sin(TAU*np.cumsum(14+26*u)/SR); return norm(y*k)
    if name == 'door': return norm(mixdown_(np.tanh(ML.modal(f*np.array([96, 151, 233, 342, 510, 760, 1180, 1710]), [1, .9, .8, .7, .5, .4, .3, .25], [.07, .08, .08, .07, .06, .05, .04, .03], .5, r, 1)), .6*thing('lid', r), .5*nz(r, .3, 900, 6500, .018)))
    if name == 'rail':                                          # one wheel over one joint
        d = .32; y = thump(63*f, .045, 120, d, .5, int(U(0, 99)))+.8*nz(r, d, 130, 900, .02)+.5*eq(np.pad(ML.raw(ML.vc('Brake Drum', r, 'Hammer'), .52, .25), (0, int(d*SR)))[:len(tv(d))], ('lp', 2600)); return norm(y)
    if name == 'shoe': y = thump(U(80, 120), .018, 200, .16, .5, int(U(0, 99)))*.6+nz(r, .16, 500, 3400, .010)+np.roll(nz(r, .16, 900, 4600, .008), int(U(.03, .05)*SR))*.5; return norm(y)
    if name == 'blink': y = ML.modal(f*np.array([1150, 1870, 3100, 4700]), [1, .8, .6, .4], [.007, .006, .005, .003], .06, r)+.5*nz(r, .06, 900, 7000, .003); return norm(y)
    if name == 'type': y = ML.modal(f*np.array([820, 1540, 2630, 3900]), [.8, 1, .6, .4], [.012, .01, .008, .006], .1, r)+.8*nz(r, .1, 1200, 8000, .005); return norm(y)
    if name == 'tamb': return norm(ML.raw(pick_('snares/Samples/xtra_tamb', f'_vl{int(r.integers(3, 6))}_', r), 1.0, .25))
    if name == 'clap': return norm(ML.raw(pick_('snares/Samples/xtra_claps', 'clap_', r), U(.94, 1.06), .3))
    if name == 'cow': return ML.raw(ML.vc('Cowbells', r, 'Cowbell1_Muted'), .82, .3)
    if name == 'cowlo': return ML.raw(ML.vc('Cowbells', r, 'Cowbell2_Normal'), .62, .5)
    return ML.thing(name, r)
thing = ML.thing; mixdown_ = ML.mixdown
def pick_(folder, stem, r): fs = [f for f in listing(folder) if stem in f]; assert fs, (folder, stem); return fs[int(r.integers(len(fs)))]
def raw_(folder, stem, r, rate, d): x = ML.raw(pick_('rusty/Samples/'+folder, stem, r), rate, d); n = int(d*SR); return np.pad(x, (0, max(0, n-len(x))))[:n]
_K = {}
def snd(name, k):
    n = {'KB': 4, 'KO': 4, 'KH': 4, 'KS': 4}.get(name, 7)
    if (name, k % n) not in _K: _K[name, k % n] = soft(np.asarray(_snd(name, rng(f'city {name} {k % n}')), F))
    return _K[name, k % n]
def soft(y): a = min(24, len(y)); y = y.copy(); y[:a] *= np.linspace(0, 1, a, dtype=F); return y      # half a millisecond: a hit on sample 0 is no click in the loop
#            pan, gain
PLACE = dict(hi=(-.25, .8), lo=(.2, .9), tumba=(.4, 1), slap=(-.2, .85), palm=(0, .8), tip=(-.1, .35), KB=(0, 1.15), KO=(.15, 1.1), KH=(-.25, 1), KS=(-.1, .75), glass=(.4, .5), drum=(-.2, 1), drumhi=(.3, .8), slosh=(.5, .4), door=(.1, .85), rail=(0, 1), shoe=(0, .5), blink=(.5, .3), type=(-.5, .4), tamb=(.35, .35), clap=(0, .7), cow=(-.35, .45), cowlo=(.4, .5),
             lid=(.3, .6), lidhard=(-.3, .7), chop=(-.5, .5), pan=(.5, .4), pot=(.3, .5), barrel=(-.1, .9), barrelhi=(.3, .7), broom=(-.4, .4), spoon=(.5, .4), anvil=(.5, .4), stomp=(0, 1), plates=(.3, .4), steam=(.5, .3), chain=(-.5, .3), brake=(-.4, .5), taiko=(0, 1), knife=(.5, .3))
GRADE = {'x': .85, 'X': 1.1, 'o': .6, 'g': .3, 'h': .72}


def perc(s, name, stem, level, grid, wet=.2, t60=.5, kind='room', loose=0, lp=9000, ring=None, fx=None):
    """grid: [(bar, bars, {sound: 'x...o...'})], 16 or 12 steps a bar, a line may be several bars long. loose: how badly they keep time (s). ring: a hand on the skin (s)."""
    s.percs = getattr(s, 'percs', [])+[(name, grid)]
    def go(s_, n, t):
        r = rng(s.id+'/'+name); evs = []; cnt = {}
        for bar, nb, lines in grid:
            for w, line in lines.items():
                line = line.replace(' ', '').replace('|', ''); per = 16 if len(line) % 16 == 0 else 12; span = len(line)//per; assert len(line) == per*span, (s.id, name, w, len(line)); p, g = PLACE[w]
                for b in range(nb):
                    for i, c in enumerate(line[(b % span)*per:(b % span+1)*per]):
                        if c == '.': continue
                        v = GRADE[c]*r.uniform(.92, 1.05); k = cnt.get(w, 0); cnt[w] = k+1; y = snd(w, k)*(v**1.25*g); y = y*np.exp(-tv(len(y)/SR)[:len(y)]/ring).astype(F) if ring else y; y = eq(y, ('hs', 2200, -8*(1-min(1, v)))) if v < .8 else y; q = np.clip(p+(r.uniform(-.7, .7) if loose else 0), -.95, .95)
                        evs.append((s.at(bar+b, 4*i/per)+r.normal(0, loose or .003), y[:, None]*np.array([math.sqrt((1-q)/2), math.sqrt((1+q)/2)], F)*1.41))
        y = lay(n, evs, s_); y = y+verb(y, kind, t60, wet, 6, 140, lp); return fx(s_, y, t) if fx else y
    return s.make(name if name.startswith('hands') else 'hands '+name, stem, level, go)
def marks(s, grid, *names):
    """the seconds of every hit of these sounds: what music.json tells the game"""
    out = []
    for bar, nb, lines in grid:
        for w, line in lines.items():
            line = line.replace(' ', '').replace('|', ''); per = 16 if len(line) % 16 == 0 else 12; span = len(line)//per
            if w in names: out += [(round(s.at(bar+b, 4*i/per), 4), w, GRADE[c]) for b in range(nb) for i, c in enumerate(line[(b % span)*per:(b % span+1)*per]) if c != '.']
    return sorted(out)
def drift(s, name, stem, level, voices, wet=.1):
    """Things that keep their own time: [(sound, times per loop, pan, strength)]; a whole number of times, so even chaos has no seam."""
    return s.make('hands '+name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'room', .5, wet, 4))(lay(n, [((k+.37*j)*s.L/c, pan(snd(w, k+j)*v, p)) for j, (w, c, p, v) in enumerate(voices) for k in range(c)], s_)))


# ------------------------------------------------------------------ slap bass
def slap(s, level, stem='base', wah=1.0, lo=150, hi=2600, res=1.7, click=.5, name='bass', **k):
    """Thumb and pop, then a filter that opens as hard as he hits: the string itself says wub."""
    def fx(s_, y, t):
        m = y.mean(1); m = m/(np.quantile(np.abs(m), .995)+1e-9); e = follow(np.abs(m).astype(F), 2.5, 75); e = np.clip(e/(np.quantile(e, .97)+1e-9), 0, 1); w = ML._ladder((m*1.5).astype(F), (lo*(hi/lo)**(e**1.5)).astype(F), res, SR); w = np.tanh(w*2.2); g = eq(amp((w*.4).astype(F), 'crunch', .8, 13), ('hp', 180)); base = np.tanh(eq(m.astype(F), ('lp', 170), ('lp', 260))*1.6)
        r = rng(s.id+'/thumb'); evs = []
        for b, l, q, sh in p.lead:
            up_ = q >= 45; d = .09; z = ML.modal(hz(q)*np.array([7, 9, 12, 15, 19, 24])*r.uniform(.99, 1.01), [1, .9, .8, .6, .5, .3], [.03, .028, .022, .018, .014, .01], d, r)*.35+nz(r, d, 1400, 6500, .006 if up_ else .004)*(1 if up_ else .6); evs.append((s.at(int(b//4), b % 4)+p.lag, soft(z.astype(F))*r.uniform(.8, 1.1)))
        c = lay(len(m), evs, s_).mean(1); o = base*.95+w*.62*wah+g*.55+c*.10*click; return pan(np.tanh(o*1.05).astype(F), 0)+chorus(eq(g, ('hp', 400)), whole(.7, s) if s.loop else .7, 1.8, 7, .5)*.25
    p = s.track(name, stem, 'growl', level, 0, 'clean', None, gain=1.2, cab='bass', seed=6, feel=.002, room=0, **k); p.fx = fx; return p


# ------------------------------------------------------------------ brass
@functools.lru_cache(maxsize=None)
def _blat(ms, d, ex, seed, bright, men):
    """The section plays one chord: reeds and lips as saws whose filter opens with the breath."""
    r = rng(f'blat{ms}{ex}{seed}{d:.3f}'); n = int((d+.07)*SR); out = np.zeros((n, 2), F); hard = '!' in ex
    for j, m in enumerate(ms):
        for k in range(men):
            i = int(abs(r.normal(0, .005))*SR)*(j+k > 0); L = n-i; u = np.arange(L)/SR; q = m+r.normal(0, .06)-1.3*np.exp(-u/.022)*r.uniform(.6, 1.2)+.16*np.sin(TAU*r.uniform(5, 5.8)*u+r.uniform(0, 6))*np.clip((u-.22)/.25, 0, 1)
            if '/' in ex: q -= 5*np.clip(1-u/.13, 0, 1)
            if '>' in ex: q -= 11*np.clip((u-d*.45)/(d*.55), 0, 1)**1.4
            if '^' in ex: q += 7*np.clip((u-d*.45)/(d*.55), 0, 1)**1.3
            if '~' in ex: q += 1.4*np.sign(np.sin(TAU*6.8*u))*np.clip((u-.16)/.06, 0, 1)
            e = (1-np.exp(-u/(.007 if hard else .015)))*(.58+.5*np.exp(-u/.075)+.22*np.clip(u/max(.3, d), 0, 1)*(d > .5))*np.clip((d+.03-u)/.045, 0, 1)*(1-.5*np.clip((u-d*.5)/(d*.5), 0, 1)*('>' in ex)); breath = nz(r, L/SR, 900, 5000, 9)[:L]*.05*np.exp(-u/.05); x = _sawf(hz(q), float(r.uniform()))*(.9+.1*(j % 2))+breath
            fc = 260+bright*(5200 if hard else 3600)*e**1.8*(.75+.5*(m > 60)); y = ML._ladder((x*.8).astype(F), fc.astype(F), .55, SR)*e; p = np.clip((j-(len(ms)-1)/2)*.38+r.normal(0, .12), -.8, .8); out[i:] += (y[:, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)])).astype(F)
    out = out/(len(ms)*men)**.6; return np.tanh(eq(out, ('hp', 95), ('pk', 620, -3, .9), ('pk', 1350, 2, .9), ('pk', 2900, 5, 1), ('hs', 5000, 4))*1.5).astype(F)*.75
def _sawf(f, ph): return ML._saw(np.asarray(f, float), SR, 0.0, ph)
BR = {'': (0, 7, 12), 'n': (0,), 'o': (0, 12), 'M': (0, 4, 7, 12), 'w': (0, 3, 7, 12), 'z': (0, 4, 10, 14), 'j': (0, 3, 7, 10), 's': (0, 5, 7, 12), 'h': (0, 4, 10, 15), 'u': (-12, 0, 12)}      # h = dominant with a sharp nine: the funk chord
def brass(s, level, parts, name='brass', stem='base', pan_=.0, wet=.22, t60=.8, bright=1.0, men=2, lp=9000, gate=.9, wall=.25, lag=.004):
    """parts: [(bar, riff text, step[, semitones])]; signs as for the guitar: ! hard  / scoop  > fall  ^ doit  ~ shake"""
    ev = []
    for bar, text, step, *tr in parts:
        toks = [t for q in bars_of(text) for t in q]; assert abs(len(toks)*step % 4) < 1e-6 or abs(len(toks)*step % 4-4) < 1e-6, (s.id, name, bar, len(toks)); i = 0
        while i < len(toks):
            j = i+1
            while j < len(toks) and toks[j] == '-': j += 1
            if toks[i] not in '.-': m = re.match(r'^([A-G]#?\d)([a-zA-Z]?)(.*)$', toks[i]); q = midi(m[1])+(tr[0] if tr else 0); ev.append((bar*4+i*step, (j-i)*step, tuple(q+x for x in BR[m[2]]), m[3]))
            i = j
    def fn(s_, n, t): y = lay(n, [(s.at(int(b//4), b % 4)+lag, _blat(ms, round(max(.07, l*s.beat*gate), 3), ex, k % 3, bright, men)*(1.1 if '!' in ex else .72 if ',' in ex else .92)) for k, (b, l, ms, ex) in enumerate(ev)], s_); return y+verb(y, 'room', t60, wet, 8, 200, lp)+street(y, wall)
    p = s.make(name, stem, level, fn, pan_); p.lead = [(b, l, ms[0], '') for b, l, ms, _ in ev]; return p


# ------------------------------------------------------------------ the street
@functools.lru_cache(maxsize=None)
def _honk(ms, d, seed, big):
    """Two steel plates that shout through a spiral. Never quite together, never quite in tune."""
    r = rng(f'honk{ms}{seed}'); n = int((d+.09)*SR); u = np.arange(n)/SR; y = np.zeros(n)
    for m in ms:
        f = hz(m+r.normal(0, .07)-(.9 if not big else 1.6)*np.exp(-u/.018)-.7*np.clip((u-d)/.05, 0, 1)); x = ML._saw(f, SR, .28, float(r.uniform())); y += np.tanh(sig.sosfilt(biquad('hp', 260 if not big else 120, 0, .8), x)*2.4)
    y = y/len(ms)**.7*(1-np.exp(-u/.006))*np.clip((d+.03-u)/.04, 0, 1); y = conv(y.astype(F), cab('horn' if not big else 'woody', seed % 4)); return norm(np.tanh(eq(y, ('pk', 1050, 5, 1.4), ('pk', 2300, 4, 1.6), ('hp', 180 if not big else 90))/np.abs(y).max()*2)).astype(F)*.6
CARS = {'mini': (69, 73), 'cab': (65, 69), 'van': (60, 64), 'old': (62, 65), 'limo': (57, 60, 64), 'truck': (45, 49, 52), 'bus': (50, 53)}
def cars(s, name, stem, level, evs, far=0.0, wet=.3):
    """evs: [(bar, beat, beats, notes or car name, strength, pan)]"""
    def fn(s_, n, t): y = lay(n, [(s.at(b, q), pan(_honk(tuple(CARS.get(ms, ms)), round(l*s.beat, 3), k % 5, min(CARS.get(ms, ms)) < 53)*v, p)) for k, (b, q, l, ms, v, p) in enumerate(evs)], s_); y = eq(y, ('lp', 6500-5000*far)) if far else y; return y*(1-.5*far)+street(y, wet+.5*far, 2600-900*far)+verb(y, 'plate', 1.6, .1+.35*far, 3, 250, 3500)
    return s.make(name, stem, level, fn)


def siren(s, name, stem, level, notes, pan_=.1, glide=.13, wet=.35, drive=1.0, yelp=0.0):
    """The siren on the roof of a patrol car learns the tune: a horn speaker, long slides, the houses throw it back."""
    def fn(s_, n, t_):
        f, a, v = _line(s, notes, glide, .03, .10); N = s.N; t = np.arange(N)/SR; m = f+.55*v*np.sin(TAU*whole(5.6, s)*t)+yelp*v*sig.sawtooth(TAU*whole(3.0/s.beat/2, s)*t, .7); ff = np.r_[hz(m), hz(m)]; x = ML._saw(ff, SR, .35, .1)*.7+ML._saw(ff*1.004, SR, 0.0, .5)*.5+.5*np.sin(TAU*np.cumsum(ff)/SR); x = x[N:]*a
        y = amp((np.tanh(x*1.2)*.32).astype(F), 'lead', drive, 17, 'horn'); y = eq(y, ('pk', 950, 3, .9), ('pk', 2400, 3, 1)); y = _wrap(s, n, y); return pan2(chorus(y, whole(.35, s), 2.6, 9, .35), pan_)+street(y, wet)+verb(y, 'plate', 2.0, wet*.6, 4, 300, 5200)
    return s.make(name, stem, level, fn)


def engines(s, level, stem='base', revs=(27.5, 31, 36.5), amount=1.0):
    """A jam: everybody idles, nobody drives."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; o = np.zeros((N, 2)); r = rng(s.id+'eng')
        for k, f in enumerate(revs): j = 1+.03*np.sin(TAU*whole(.7+k*.4, s)*t+k)+.02*np.sin(TAU*whole(3.1+k, s)*t); ph = np.cumsum(f*j)/SR; ph += (round(ph[-1])-ph[-1])*t/s.L; p = ph % 1; y = np.exp(-p*7)*np.sin(TAU*p*3.2)+.5*np.exp(-((p*2) % 1)*9)*np.sin(TAU*p*6.1); y = y+.18*ring_noise(s, 40+k, 90, 700)*(.5+.5*np.cos(TAU*p)); q = (-.6, .1, .65)[k % 3]; o += y[:, None]*np.array([math.sqrt((1-q)/2), math.sqrt((1+q)/2)])*(1, .8, .7)[k % 3]
        return eq(np.tanh(_wrap(s, n, o.astype(F))*amount), ('hp', 34), ('lp', 1500))
    return s.make('hands engines', stem, level, fn)


def roar(s, level, spans, stem='base', lo=70, hi=900, name='hands roar', whine=None, edge=.25):
    """Wind, tunnel, traffic: spans [(beat, beats, strength)], optional motor whine (midi)."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; e = np.zeros(N)
        for b, l, v in spans: i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); u = np.arange(j-i)/SR; e[i:j] = np.maximum(e[i:j], v*np.clip(u/edge, 0, 1)*np.clip((u[-1]-u)/edge, 0, 1) if not (b == 0 and l*s.beat >= s.L-.01) else v)
        o = np.stack([ring_noise(s, 61, lo, hi), ring_noise(s, 62, lo, hi)], 1)+.12*np.stack([ring_noise(s, 63, 1800, 6000), ring_noise(s, 64, 1800, 6000)], 1); o = o*(1+.35*np.sin(TAU*whole(1/s.beat, s)*t))[:, None]
        if whine: f = whole(hz(whine), s); o += (.5*np.sin(TAU*f*t+2.2*np.sin(TAU*whole(.21, s)*t))+.3*np.sin(TAU*2*f*t+3*np.sin(TAU*whole(.21, s)*t))+.2*np.sin(TAU*whole(f*3.01, s)*t))[:, None]*.9
        return np.tanh(_wrap(s, n, (o*e[:, None]).astype(F))*.5)
    return s.make(name, stem, level, fn)


def passing(d, seed, up_=1.0):
    """One car goes by, close."""
    r = rng(f'pass{seed}'); t = tv(d); x = (t-d*.5)*9; g = 1/(1+x**2)**.8; dop = 1-.13*np.tanh(x); f = r.uniform(52, 90)*up_*dop; y = (np.tanh(2*ML._saw(f, SR, .3, .2))*.5+nz(r, d, 90, 700, 99)*.8+nz(r, d, 700, 5000, 99)*.5*g)*g; p = np.tanh(x*.8)*(1 if seed % 2 else -1)*.9; return (np.stack([y*np.sqrt((1-p)/2), y*np.sqrt((1+p)/2)], 1)*np.minimum(1, np.minimum(t, d-t)/.05)[:, None]).astype(F)
def traffic(s, level, evs, stem='base'): return s.make('hands traffic', stem, level, lambda s_, n, t: lay(n, [(s.at(b, q)-d/2, passing(d, i)*v) for i, (b, q, d, v) in enumerate(evs)], s_))


def chopper(s, level, spans, per=8, stem='base'):
    """Rotor blades: `per` beats of air in one beat of music, so even the police is in time."""
    def fn(s_, n, t_):
        evs = []; r = rng('rotor'); b1 = [(thump(58+3*k, .028, 120, .16, .7, k)+.6*nz(r, .16, 200, 1400, .02)).astype(F) for k in range(4)]
        for b, l, v0, v1 in spans: evs += [((b+k/per)*s.beat, pan(b1[k % 4]*(v0+(v1-v0)*k/(l*per))*(1.15 if k % 2 == 0 else .85), .35*math.sin(k*.05))) for k in range(int(l*per))]
        y = lay(n, evs, s_); return y+verb(y, 'room', .8, .25, 5, 120, 2500)+street(y, .25, 1500)
    return s.make('hands chopper', stem, level, fn)


def mob(s, level, evs, stem='hot', name='gang mob', size=7):
    """The street sings without words: [(bar, beat, beats, notes)]"""
    return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'plate', 1.8, .35, 5)+street(y, .25))(lay(n, [(s.at(b, q)-.04, ML.sing(tuple(ms), l*s.beat, 7*b+int(q*4), size)) for b, q, l, ms in evs], s_)))
def scratch(c, pat): return ' '.join({'x': c[:-1]+'x' if c[-1].isalpha() else c+'x', 'J': c+'!', 'j': c, '.': '.', '-': '-'}[q] for q in pat.replace(' ', ''))


# ------------------------------------------------------------------ who steps aside for whom
_wub50 = wub
def wub(s, stem, level, notes, breath=.6, lows=0, **k):
    """The floor under the wub breathes with its mouth, so that the low notes have a rhythm and not only a pitch."""
    p = _wub50(s, stem, level, notes, **k); old = p.fx
    def fx(s_, y, t): w = opening(s.N, s.beat, notes, .35); g = _wrap(s, len(y), follow(np.r_[w, w].astype(F), 8, 40)[s.N:]); y = old(s_, y, t) if old else y; y = eq(y, ('ls', 120, lows)) if lows else y; y = y-eq(y, ('lp', 130))*(breath*(1-g))[:, None]; u = ((t+.5*s.L) % s.L)-.5*s.L; return y*np.clip(np.abs(u)/.004, 0, 1).astype(F)[:, None] if s.loop else y      # its last tail does not know the first note of the next lap
    p.fx = fx; return p
def make_room(s, names, depth=9, all_=2.5, tau=.13):
    """When one of these is hit, everybody else gets out of the way: below 130 Hz by `depth` dB, over all by `all_`."""
    old = s.post; pre = int(PRE*SR)
    def post(s_, p, y):
        y = old(s_, p, y) if old else y
        if p.inst == 'kit' or p.name.startswith(('hands', 'gang')): return y
        e = np.zeros(len(y)); u = np.exp(-np.arange(int(5*tau*SR))/SR/tau)
        for _, g in getattr(s, 'percs', []):
            for t, w, v in marks(s, g, *names):
                for off in ((0, -s.N, s.N) if s.loop else (0,)):
                    i = int(t*SR)+pre+off-96
                    if 0 <= i < len(e): a = min(len(u), len(e)-i); e[i:i+a] = np.maximum(e[i:i+a], min(1, v)*u[:a])
        e = follow(e.astype(F), 1.5, 5); return ((y-eq(y, ('lp', 130))*(1-db(-depth*e))[:, None])*db(-all_*e)[:, None]).astype(F)
    s.post = post; return s
