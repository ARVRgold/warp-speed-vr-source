"""What the band of 0.5.5 needs on top of everything older (kit10 brings all of it): a throat that sings two notes, a lyre with horsehair strings, a crew that bellows,
timbales, a kicked spring tank, water that closes over a few bars, and the way out for race songs. No new recordings."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'v050'))
from kit10 import *
from kit10 import _svf
from sea import _line, _wrap
import uuid
LANE55 = Path('/home/you/ashfall/campaign/speed/v055/music'); R41.MIX = LANE55/'cache'; R41.LANE = LANE55      # ML.LANE stays: the gang's words live there


# ------------------------------------------------------------------ timbales and friends, as more sounds for city.perc
_old = CITY._snd
def _new(name, r):
    f = r.uniform(.99, 1.01)
    if name in ('timb', 'timblo'): q = {'timb': 432, 'timblo': 318}[name]*f; d = .55; return norm(CITY._mem(q, (1, .5, .45, .35, .3, .22, .16, .12), (.12, .09, .08, .07, .06, .05, .04, .04), d, r, .07, .018)+.8*nz(r, d, 1400, 7500, .010)+.30*ML.modal(f*np.array([1240, 2110, 3380, 4900]), [1, .8, .6, .4], [.07, .05, .04, .03], d, r))
    if name == 'rimt': d = .4; return norm(.6*CITY._mem(455*f, (.6, .7, .7, .6, .5, .4, .3, .2), (.07, .07, .07, .06, .05, .05, .04, .04), d, r, .1, .01)+1.1*nz(r, d, 1800, 9000, .008)+.55*ML.modal(f*np.array([1640, 2590, 3920, 5600]), [1, .8, .6, .4], [.09, .07, .05, .04], d, r))
    if name == 'casc': d = .16; return norm(ML.modal(f*np.array([1180, 1960, 3150, 4620, 6400]), [.7, 1, .8, .6, .35], [.020, .024, .018, .013, .009], d, r)+.7*nz(r, d, 2200, 9000, .004))
    return _old(name, r)
CITY._snd = _new; CITY.PLACE.update(timb=(.35, .75), timblo=(.15, .8), rimt=(.35, .7), casc=(.45, .38))


# ------------------------------------------------------------------ the north
def harpa(s, name, level, notes, drones=(50, 57), stem='base', pan_=.0, dr=.38, rosin=.30, wet=.28, t60=1.4, gain=.75, amp_='crunch', oct_=.30, vib=.20):
    """A bowed lyre with horsehair strings: the drones sound whenever the bow moves, every new stroke digs in, rosin tears at the top of each turn of the string."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; f, a, v = _line(s, notes, .012, .012, .035); da = np.maximum(0, np.gradient(a)*SR); dig = follow(da.astype(F), 1, 85); dig = dig/(np.quantile(dig, .999)+1e-9); f = f+vib*v*np.sin(TAU*whole(5.3, s)*t)-.45*np.clip(dig, 0, 1)
        o = np.zeros((N, 2), F); w = ring_noise(s, 131, 1400, 8000)
        for c, det in ((0, -.05), (1, .06)):
            x = ML._saw(np.r_[hz(f+det), hz(f+det)], SR, 0.0, .1+.3*c)[N:]+oct_*ML._saw(np.r_[hz(f+12+det), hz(f+12+det)], SR, 0.0, .6)[N:]; d = sum(ML._saw(np.full(N, whole(hz(q+det*.7), s)), SR, 0.0, .17*i+.3*c) for i, q in enumerate(drones))/max(1, len(drones))
            ph = np.cumsum(hz(f+det))/SR % 1; y = (x*(.8+.6*np.clip(dig, 0, 1))+dr*2*d*(.75+.5*np.clip(dig, 0, 1))+rosin*w*(1-ph)**5*3)*a; o[:, c] = y
        y = _wrap(s, n, o); y = eq(y, ('hp', 190), ('pk', 430, 5, 1.3), ('pk', 900, 4, 1.2), ('pk', 2100, 5, 1.1), ('pk', 3400, 3, 1.5), ('lp', 7500))
        if amp_: y = np.stack([amp(np.ascontiguousarray(y[:, c])*.26, amp_, gain, 31+c) for c in (0, 1)], 1)*.8+y*.12
        return pan2(y.astype(F), pan_)+verb(y, 'plate', t60, wet, 5, 220, 6500)
    p = s.make(name, stem, level, fn); p.lead = [(b, l, m, 'n') for b, l, m, _ in notes]; return p


def khoomei(s, name, level, notes, whistle=(), stem='base', pan_=.0, sub=.85, rasp=.35, mouth=.25, wet=.35, t60=2.4, drive=2.2, hi=1.0, vow=(330, 760)):
    """A man on a mountain: the false cords beat at half the speed (an octave below his voice), and one overtone is squeezed out until it whistles a tune of its own.
    whistle: [(beat, beats, midi)], moved to the nearest overtone; mouth: how often per beat it opens."""
    def fn(s_, n, t_):
        N = s.N; t = np.arange(N)/SR; f, a, v = _line(s, notes, .05, .045, .10); T = t/s.beat; f = f+.10*v*np.sin(TAU*whole(4.4, s)*t)+.05*np.sin(TAU*whole(.7, s)*t); h = hz(f); src = (ML._saw(np.r_[h, h], SR, 0.0, .2)+sub*ML._saw(np.r_[h/2, h/2], SR, .22, .6))[N:]; src = src*(1+rasp*ring_noise(s, 141, 60, 420)); src = src+.12*ring_noise(s, 142, 900, 6000)*a
        m = .5-.5*np.cos(TAU*mouth*T); f1 = vow[0]*(vow[1]/vow[0])**m; w = np.full(N, 9.5*float(np.median(h)))
        for b, l, q in whistle: i, j = int(b*s.beat*SR), min(N, int((b+l)*s.beat*SR)); hh = float(np.median(h[i:j])) if j > i else 100; w[i:j] = hh*max(5, round(hz(q)/hh))
        w = follow(np.r_[w, w].astype(F), 26, 26)[N:]; z = src.astype(F); y = 2.6*_svf(z, f1.astype(F), 1/4.0, SR)+1.6*_svf(z, (f1*1.9+250).astype(F), 1/5.0, SR)+.55*_svf(z, np.full(N, 2650, F), 1/5.0, SR)+hi*4.2*_svf(_svf(z, w, 1/9.0, SR), w, 1/12.0, SR)*(1.0 if whistle else .5)
        y = np.tanh(y*a*drive*.8); y = _wrap(s, n, y.astype(F)); y = eq(y, ('hp', 62), ('pk', 180, 3, 1), ('lp', 8000)); return pan(y, pan_)+verb(y, 'hall', t60, wet, 6, 150, 5000)+echo(y, s.beat*1.5, .35, .10, 2600, 3)
    p = s.make(name, stem, level, fn); return p


def crew(s, name, level, notes, stem='base', size=9, wet=.35, t60=1.9, vow='a', low_=-12, drive=1.9, heavy=6):
    """Thirty rowers and one lung: chest voices, no words. notes: score() lists; each is sung at pitch and `low_` semitones below."""
    return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'hall', t60, wet, 5, 170, 5500))(lay(n, [(b*s.beat-.03, F7.dead((m, m+low_) if low_ else (m,), l*s.beat*.95, int(b*4), size, heavy, .04, .25 if '>' not in ex else 4, drive, vow)*(1.15 if '!' in ex else 1)) for b, l, m, ex in notes], s_)))
def bawl(s, name, level, notes, stem='lead', size=8, wet=.3): return s.make(name, stem, level, lambda s_, n, t: (lambda y: y+verb(y, 'hall', 1.8, wet, 5, 200, 7000)+echo(y, s.beat*.75, .25, .10))(lay(n, [(b*s.beat-.03, ML.sing((m,), max(.12, l*s.beat*.96), int(b*2)+m, size)) for b, l, m, ex in notes], s_)))


# ------------------------------------------------------------------ the sea
def springs(s, level, evs, stem='base', name='hands springs'):
    """Somebody kicks the amplifier: the whole tank of springs falls over. (bar, beat, strength)"""
    def one(k, v): r = rng(f'springs{k}'); x = np.zeros((int(3.2*SR), 2), F); q = nz(r, .05, 120, 4200, .012); x[:len(q)] += two(q.astype(F)); y = conv(x, spring_ir(1+k % 3, 3.0)); y = y/np.abs(y).max(); return (np.tanh(eq(y, ('pk', 700, 4, .8), ('hp', 110))*2.2)*v*np.linspace(1, 0, len(y), dtype=F)[:, None]**.5).astype(F)
    return bag(s, name, stem, level, lambda: [(s.at(b, q), one(k, v)) for k, (b, q, v) in enumerate(evs)], .15, 1.6, 'hall')
from band30 import spring_ir
def murk(s, spans, f=620, keep=('\0',), down=2.0):
    """For a few bars the water closes over everybody's head. spans: [(bar, bars)]; the edges take a quarter of a beat."""
    old = s.post
    def post(s_, p, y):
        y = two(old(s_, p, y) if old else y)
        if p.name.startswith(tuple(keep)): return y
        t = np.arange(len(y))/SR-PRE; w = np.zeros(len(y))
        for b, n in spans:
            for off in (0, -s.L): a, z = s.at(b)+off, s.at(b+n)+off; w = np.maximum(w, np.clip((t-a+.01)/(.25*s.beat), 0, 1)*np.clip((z-t)/.02, 0, 1))
        d = eq(y, ('lp', f), ('lp', f), ('pk', 210, 3, .9))*db(-down); return (y*(1-w)[:, None]+d*w[:, None]).astype(F)
    s.post = post
def shut(s, n, y):
    """An oscillator whose phase does not come round again: close the seam by hand, 4 ms on each side."""
    y = np.asarray(y, F)[int(PRE*SR):][:s.N]; u = np.arange(s.N)/SR; g = np.clip(np.minimum(u, s.L-u)/.004, 0, 1).astype(F); return _wrap(s, n, y*g)
def dip(*spans_):
    """[(bar, bars, dB)]: this part steps back in front of the desk, so that the next one can be bigger"""
    def post(s, p, y):
        t = np.arange(len(y))/SR-PRE; g = np.zeros(len(y))
        for b, n, d in spans_: g[(t >= s.at(b)-.004) & (t < s.at(b+n)-.004)] = d
        return (y*db(np.convolve(g, np.ones(192)/192, 'same')).reshape(-1, *([1]*(y.ndim-1)))).astype(F)
    return post
def ride(s, *rows, ramp=.03):
    """[(names, bar, bars, dB or [equalizer bands])]: a hand on the fader or on the tone of some players, only in these bars. names: tuple of beginnings, () for all. Goes behind whatever s.post does already; bars that touch the end of the loop also hold in the pre-roll."""
    old = s.post
    def post(s_, p, y):
        y = old(s_, p, y) if old else y; t = np.arange(len(y))/SR-PRE; t = np.where(t < 0, t+s_.L, t) if s_.loop else t
        for names, b, n, what in rows:
            if names and not p.name.startswith(tuple(names)): continue
            a, z = b*4*s_.beat, (b+n)*4*s_.beat; w = np.clip((t-a)/ramp+.5, 0, 1)*np.clip((z-t)/ramp+.5, 0, 1); w = (w*w*(3-2*w)).astype(F).reshape(-1, *([1]*(y.ndim-1)))
            y = (y*(1-w)+w*(y*db(what) if isinstance(what, (int, float)) else eq(y, *what))).astype(F)
        return y
    s.post = post; return s
def _tuba(m, d, seed=0, hard=1.0):
    """A tuba player with a plunger who is offended: the mouth goes wa on every note, the throat rattles, and a fuzz bass says the same an octave below."""
    r = rng(f'tuba{seed}'); n = int((d+.08)*SR); t = np.arange(n)/SR; e = (1-np.exp(-t/.003))*np.clip((d+.05-t)/.06, 0, 1)*(.75+.65*np.exp(-t/.045)); q = m-4.5*np.exp(-t/.030)-2.2*np.clip((t-d*.72)/(d*.35), 0, 1)**1.5+.30*np.sin(TAU*5.6*t+r.uniform(0, 6))*np.clip((t-.2)/.15, 0, 1)
    rat = 1-.42*(.5+.5*np.sin(TAU*np.cumsum(29+5*np.sin(TAU*2.3*t+r.uniform(0, 6)))/SR))*np.clip(t/.05, 0, 1); x = (ML._saw(hz(q), SR, 0.0, .2)+.7*ML._saw(hz(q+.09), SR, .3, .6))*rat+nz(r, n/SR+.001, 500, 1800, 5)[:n]*.55*np.exp(-t/.012)
    wa = np.sin(np.pi*np.clip(t/max(.16, d*.8), 0, 1))**.8; horn = ML._ladder((x*.9*hard).astype(F), (300+1150*np.maximum(wa, np.exp(-t/.035))*hard).astype(F), 1.1, SR)*e; horn = eq(np.tanh(horn*2.6).astype(F), ('hp', 170), ('pk', 560, 5, 1.1), ('pk', 980, 3, 1.4), ('lp', 1900), ('lp', 2600))
    f = np.tanh((ML._saw(hz(q-12), SR, 0.0, .1)+.5*ML._saw(hz(q-11.93), SR, .3, .8))*4.5*e); f = eq(f.astype(F), ('hp', 70), ('pk', 240, 3, .9), ('lp', 1200), ('lp', 1500))*np.minimum(1, e*1.2)
    return (horn*.62+f*.40).astype(F)
def tubas(s, name, level, notes, stem='base', pan_=.15, wet=.2, t60=1.1): return bag(s, name, stem, level, lambda: [(b*s.beat, pan(_tuba(m, max(.12, l*s.beat*.86), k, 1.15 if '!' in ex else 1.0), pan_)) for k, (b, l, m, ex) in enumerate(notes)], wet, t60, 'room', 2600)
def threes(*measures):
    """Waltz bars (six eighths each) poured into bars of four: 16 of them fill 12."""
    t = [q for m in measures for q in m.split()]; assert all(len(m.split()) == 6 for m in measures) and len(t) % 8 == 0, len(t); return ' | '.join(' '.join(t[i:i+8]) for i in range(0, len(t), 8))


def tame(out, ceil=.7):
    """All stems together may not go higher than the older songs do: where they would, all of them step back for a few milliseconds, by the same amount."""
    m = sum(out.values()); n = len(m); w = np.concatenate([m[-9600:], m, m[:9600]])
    pk = np.abs(w).max(1); need = np.minimum(1, db(ceil)/np.maximum(pk, 1e-9)); k = 240; import scipy.ndimage as nd; q = nd.minimum_filter1d(need, 2*k+1); q = np.convolve(q, np.hanning(2*k+1)/np.hanning(2*k+1).sum(), 'same')[9600:9600+n]; return {a: (x*q[:, None]).astype(F) for a, x in out.items()}


# ------------------------------------------------------------------ a race song leaves the house
QR = dict(base=3.6, drive=2.7, lead=2.7)
def newmeta(path, folder=False):
    p = Path(str(path)+'.meta')
    if not p.exists(): p.write_text('fileFormatVersion: 2\nguid: '+uuid.uuid4().hex+'\n'+('folderAsset: yes\n' if folder else '')+'DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')
def ship(s, out, q=QR):
    d = LANE55/s.id; d.mkdir(exist_ok=True); newmeta(d, True)
    for k, x in out.items(): assert len(x) == s.N; ogg(d/(k+'.ogg'), x, q[k]); newmeta(d/(k+'.ogg'))
    (d/'song.json').write_text(json.dumps(dict(id=s.id, title=s.title, bpm=s.bpm, beatsPerBar=4, bars=s.bars, samples=s.N))+'\n'); newmeta(d/'song.json'); print('   wrote', d, sum(f.stat().st_size for f in d.glob('*.ogg'))//1000, 'kB')

from put55 import put55
