"""THE PIT sound kit: throats, rubber, zips, tin, cloth, springs, water, motors. Everything is synthesized here, or is a CC0 recording
listed in CREDITS-ASSETS.md (drums, guitars, metal, shouts) bent out of shape. Every maker returns mono at 48 kHz, peak 1."""
import os, sys, math
from pathlib import Path
LANE_S = Path('/home/you/ashfall/campaign/speed/pit/audio/sound')
os.environ.setdefault('NUMBA_CACHE_DIR', str(LANE_S/'cache/numba'))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'v030'))
import band30
band30.CACHE = LANE_S/'cache'
from sfx30 import *          # noqa: F401,F403  building blocks of 0.3.0 (nothing is written by importing it)
from sfx30_more import whoosh, screech, spool, engine, shell, rattle, hiss, choke, tail, VR, VG, VF, VC, VT, VB  # noqa: F401
from band30 import _read, njit

CUES.clear()
OUTP = SA/'Pit/Sound'
rint = lambda x: int(round(x))


# ------------------------------------------------------------------ putting things together
def mx(*parts, d=None, wrap=None):
    """mx((at, y[, gain]), ...) -> sum. wrap=L: a ring of L seconds, whatever runs over the end comes in again at the start."""
    ps = [(p[0], p[1], p[2] if len(p) > 2 else 1.0) for p in parts if p is not None]
    if wrap:
        N = ns(wrap); x = np.zeros(N, F)
        for a, y, g in ps:
            i = rint(a*SR) % N; y = np.asarray(y, F); k = 0
            while k < len(y): m = min(N-i, len(y)-k); x[i:i+m] += g*y[k:k+m]; k += m; i = 0
        return x
    n = ns(d) if d else max(rint(a*SR)+len(y) for a, y, _ in ps); x = np.zeros(n, F)
    for a, y, g in ps: add(x, a, y, g)
    return x
def rep(ts, f): return [(t, *f(k)) for k, t in enumerate(ts)]
def cv(pts, n):
    """A curve: a number, a list of evenly spaced values, or [(second, value), ...]; n samples."""
    if np.isscalar(pts): return np.full(n, float(pts))
    if isinstance(pts[0], tuple): return np.interp(np.arange(n)/SR, [p[0] for p in pts], [p[1] for p in pts])
    return np.interp(np.linspace(0, len(pts)-1, n), np.arange(len(pts)), pts)
def ev(y, a=.004, rel=.05, pts=None):
    n = len(y); t = np.arange(n)/SR; e = np.minimum(1, t/max(a, 1e-4))*np.minimum(1, (n/SR-t)/max(rel, 1e-4)); return (y*e*(cv(pts, n) if pts is not None else 1)).astype(F)
def dec(n, k): return np.exp(-np.arange(n)/SR*k).astype(F)
def loopeq(y, *b): return eq(np.tile(y, 3), *b)[2*len(y):]
def ph(L, f, n=None): return TAU*max(1, round(f*L))/L*np.arange(n or ns(L))/SR          # whole cycles in a loop
def lfo(L, k, depth, p=0): return (1+depth*np.sin(TAU*k*np.arange(ns(L))/ns(L)+p)).astype(F)
def pitch(y, semi):
    r = 2**(semi/12); y = np.ascontiguousarray(y.astype(F)); n = int((len(y)-4)/r); o = np.zeros(n, F); _read(y, np.arange(n)*r, o); return o
def bend(y, pts):
    """Play y at a changing speed. pts: speed curve over the output, output as long as the source lasts."""
    y = np.ascontiguousarray(np.r_[np.zeros(4, F), y.astype(F)]); n = int(len(y)*3); p = np.cumsum(cv(pts, n)); n = int(np.searchsorted(p, len(y)-4)); o = np.zeros(n, F); _read(y, p[:n], o); return o
def rev(y): return y[::-1].copy()
def room(y, wet=.3, t60=.6, kind='room', seed=3): y = np.r_[y, np.zeros(ns(t60*.8), F)]; return norm(y+norm(verb(y, kind, t60, 1, seed).mean(1))*wet)
def dirt(y, g=2.0): return np.tanh(norm(y)*g).astype(F)/math.tanh(g)


# ------------------------------------------------------------------ throats
VOW = {'i': (280, 2290, 3010), 'I': (400, 1950, 2550), 'e': (530, 1840, 2480), 'E': (680, 1720, 2410), 'a': (760, 1180, 2550), 'o': (560, 850, 2410), 'U': (440, 1020, 2240), 'u': (310, 860, 2240), 'A': (640, 1200, 2390),
       'r': (480, 1320, 1680), 'm': (250, 950, 2150), 'n': (270, 1500, 2300), 'w': (300, 620, 2150), 'l': (360, 1300, 2700), 'y': (260, 2200, 2900), '.': (300, 1000, 2300), 'g': (260, 1900, 2100)}
VG_ = {'m': .42, 'n': .42, 'w': .6, 'l': .7, '.': 0.0, 'g': .18, 'r': .85, 'y': .8}


@njit(cache=True, fastmath=True)
def _glot(f0, oq, rough, jit, breath, nz, r1, sr):
    n = len(f0); o = np.empty(n, np.float32); p = 0.0; k = 0; per = 1.0; am = 1.0
    for i in range(n):
        p += f0[i]*per/sr
        if p >= 1:
            p -= 1; k += 1; q = rough[i]; per = 1+(jit+.10*q)*r1[k % 4096]; am = 1-.25*q*abs(r1[(k*7) % 4096])
            if k % 2: am *= 1-.72*q
            if k % 5 == 3: am *= 1-.4*q
        if p < oq: u = p/oq; d = 2*u-3*u*u; fl = u*u*(1-u)*6.75
        else: d = 0.0; fl = 0.0
        o[i] = am*d+breath[i]*nz[i]*(.22+fl)
    return o


@njit(cache=True, fastmath=True)
def _tract(x, Fq, Bw, hop, sr):
    y = x.copy(); K = Fq.shape[0]
    for k in range(K):
        a = b = c = 0.0; y1 = y2 = 0.0
        for i in range(len(y)):
            if i % hop == 0:
                j = min(i//hop, Fq.shape[1]-1); f = min(Fq[k, j], sr*.42); w = Bw[k, j]; c = -math.exp(-2*math.pi*w/sr); b = 2*math.exp(-math.pi*w/sr)*math.cos(2*math.pi*f/sr); a = 1-b-c
            v = a*y[i]+b*y1+c*y2; y2 = y1; y1 = v; y[i] = v
    return y


def V(r, f, v, d, head=1.0, rough=0.0, breath=.08, vib=0.0, vr=5.5, jit=.012, a=.012, rel=.06, oq=.62, drive=1.0, tilt=5200, bw=1.0, amp_=None, glide=.55):
    """A throat. f: pitch curve in Hz; v: vowels in order ('m.uai', '.' = mouth shut); head: 1 = a man, 2 = a mouse, .6 = a bear; rough: growl 0..1; breath: whisper."""
    S2 = 2*SR; n = int(d*S2); t = np.arange(n)/S2; sc = lambda q: np.interp(np.linspace(0, 1, n), np.linspace(0, 1, ns(d)), cv(q, ns(d)))
    f0 = np.exp(np.interp(t, np.arange(ns(d))/SR, np.log(cv(f, ns(d))))) if not isinstance(f, np.ndarray) else np.interp(t, np.arange(len(f))/SR, f)
    if vib: f0 = f0*(1+vib*np.sin(TAU*vr*t+r.uniform(0, 6))*np.minimum(1, t/.12))
    g = _glot(f0, oq, sc(rough).astype(float), jit, sc(breath).astype(float)*.9, r.normal(size=n), r.normal(size=4096), S2)
    hop = 64; m = n//hop+2; u = np.linspace(0, len(v), m); k = np.clip(u.astype(int), 0, len(v)-1); fr = u-k; T = np.array([VOW[c] for c in v], float); G = np.array([VG_.get(c, 1.0) for c in v])
    nx = np.clip(k+1, 0, len(v)-1); w = np.clip((fr-(1-glide))/glide, 0, 1); w = w*w*(3-2*w); Fq = (T[k]*(1-w[:, None])+T[nx]*w[:, None]).T; wg = np.clip((fr-.86)/.14, 0, 1); gn = G[k]*(1-wg)+G[nx]*wg
    Fq = np.vstack([Fq, np.full((1, m), 3500.), np.full((1, m), 4600.)])*head; Bw = np.array([75, 95, 140, 230, 300])[:, None]*np.ones((1, m))*bw*max(.7, head**.8)
    y = _tract(sig.lfilter([1-math.exp(-TAU*tilt/S2)], [1, -math.exp(-TAU*tilt/S2)], g).astype(float), Fq, Bw, hop, S2); y = y*np.interp(np.arange(n)/hop, np.arange(m), gn)
    y = sig.resample_poly(y, 1, 2)[:ns(d)].astype(F); y = eq(y, ('hp', 60), ('hs', 2500, 5)); y = norm(y)
    if drive != 1: y = np.tanh(y*drive*1.5)/math.tanh(drive*1.5)
    return norm(ev(y, a, rel, amp_))


def O(r, name, semi=0, d=.5, k=None, drive=0.0):
    """A real shout (272 Merry Orks), moved in pitch: big minus = monster, big plus = imp."""
    y = ork(f'{name}_rr{k or 1+int(r.integers(3))}', semi+r.uniform(-.6, .6), d); return norm(np.tanh(y*(1+drive))) if drive else y
def Oc(r, c, semi=0, d=.3): x = smp(f'orks/samples/consonants/{c}_rr{1+int(r.integers(4))}.wav'); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(abs(x) > .05*abs(x).max())); return norm(ev(pitch(x[on:on+ns(d*2**(semi/12))], semi), .002, .03))
def Ov(r, w, semi=0, d=.5, sub='vowels'):
    x = smp(f'orks/samples/{sub}/{w}_rr{1+int(r.integers(3))}.wav'); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(abs(x) > .05*abs(x).max())); return norm(ev(pitch(x[on:on+ns(d*2**(semi/12))], semi), .004, .06))
def giggle(r, f, v, n=5, rate=8.5, head=1.5, fall=.8, **k):
    """ha ha ha: n short breaths, each a little lower."""
    g = 1/rate; return mx(*[(i*g*(1+.02*i), V(r, [f*fall**(i/n)*1.12, f*fall**(i/n)*.93], v, g*.72, head, breath=.35, a=.012, rel=.04, **k), 1-.35*i/n) for i in range(n)])
def snore(r, d, f=55, head=.8, whistle_=0):
    y = V(r, [f, f*1.25, f*.9], 'oUA', d, head, rough=.7, breath=.5, a=d*.3, rel=d*.3, jit=.05)
    return y if not whistle_ else mx((0, y, .6), (d*.95, whi(r, [whistle_, whistle_*1.25, whistle_*.7], d*.75, .5), .5))
def whi(r, f, d, air=.15, vib=0, a=.02, rel=.05): n = ns(d); q = cv(f, n)*(1+vib*np.sin(TAU*6*np.arange(n)/SR)); p = TAU*np.cumsum(q)/SR; y = np.sin(p)+.12*np.sin(2*p); z = noise(r, n, max(200, .7*np.min(q)), min(16000, 1.5*np.max(q))); return norm(ev((y+air*z).astype(F), a, rel))
def rawr(r, f, d, head=.6, v='uao', **k): return V(r, f, v, d, head, rough=.95, breath=.5, jit=.05, drive=2.2, **k)


# ------------------------------------------------------------------ materials
MAT = {  # partial ratios, decay per second at the lowest partial, how much faster high partials die, strike noise
 'tin':   ((1, 1.58, 2.24, 2.92, 3.55, 4.34, 5.2, 6.4, 7.9), 16, .55, .5),
 'iron':  ((1, 1.51, 1.97, 2.76, 3.42, 4.18, 5.41, 6.9), 7, .4, .35),
 'bell':  ((.5, 1, 1.19, 1.51, 2.0, 2.52, 3.01, 4.1, 5.4), 3.2, .5, .15),
 'ding':  ((1, 2.71, 5.15, 8.3), 5, .5, .12),
 'glass': ((1, 2.32, 4.25, 6.63, 9.38), 11, .35, .25),
 'dish':  ((1, 1.74, 2.83, 4.1, 5.77, 7.4), 17, .5, .4),
 'wood':  ((1, 2.57, 4.05, 5.2, 6.9), 48, .5, .5),
 'box':   ((1, 1.42, 1.93, 2.6, 3.3), 42, .3, .9),
 'plastic': ((1, 1.86, 2.71, 4.02, 5.6), 60, .4, .6),
 'spoon': ((1, 2.76, 5.40, 8.93), 14, .3, .2),
 'bar':   ((1, 2.756, 5.404, 8.933), 4, .6, .1),
 'bone':  ((1, 2.2, 3.7, 5.1), 75, .3, .4)}
def K(r, mat, f, d=.4, hard=1.0, soft=0.0, long=1.0):
    """Something struck. hard: brightness of the hit; long: stretches the ring."""
    q, k0, hk, nz = MAT[mat]; n = ns(d); t = np.arange(n)/SR; y = np.zeros(n)
    for j, a in enumerate(q):
        for s in ((1, 1.004) if mat in ('tin', 'iron', 'bell', 'dish') else (1,)):
            ff = f*a*s*(1+r.normal(0, .012));
            if ff < 19000: y += np.sin(TAU*ff*t+r.uniform(0, 6))*np.exp(-t*k0/long*(1+hk*(a-1)))*hard**j/(1+.35*j)*r.uniform(.6, 1.1)
    m = min(n, ns(.03)); y = y/np.abs(y).max(); y[:m] += nz*noise(r, m, max(150, f*.8), min(15000, f*9*hard+1500))*np.exp(-np.arange(m)/SR*260)*.5
    return norm(ev(y.astype(F), .0006+soft, min(.05, d/3)))
def TH(f0=150, f1=48, d=.35, k=14, g=2.2, dk=9): y = np.tanh(sweep(d, f0, f1, k, .001, dk)*g); y = y+.45*np.tanh(3*sweep(d, f0*2.3, f1*3.2, k, .001, dk*1.5)); return norm(ev(eq(y, ('hp', 62), ('ls', 110, -3)), .0005, d*.55))          # the floor feels it, and a knock an octave and a half up for small speakers
def PO(r, f=500, d=.09, up_=2.2, air=.35): """A cork: short, round.""" ; n = ns(d); t = np.arange(n)/SR; q = f*(1+(up_-1)*t/d); return norm(ev((np.sin(TAU*np.cumsum(q)/SR)*np.exp(-t*30)+air*noise(r, n, 700, 7000)*np.exp(-t*300)).astype(F), .0006, .02))
def BANG(r, d=.5, lo=80, hi=9000, k=16): n = ns(d); t = np.arange(n)/SR; return dirt((noise(r, n, lo, hi)*np.exp(-t*k*2.2)+.7*noise(r, n, lo, 900)*np.exp(-t*k*.7)+1.4*np.sin(TAU*np.cumsum(60+230*np.exp(-t*30))/SR)*np.exp(-t*k*.6)).astype(F), 2.4)
def B(r, d, lo, hi, k=20, a=.001): """A burst of air or dust.""" ; n = ns(d); return norm(noise(r, n, lo, hi)*dec(n, k)*np.minimum(1, np.arange(n)/SR/a).astype(F))
def W(r, d, lo=250, hi=5200, peak=.5, sharp=2.4): return norm(ev(whoosh(r, d, lo, hi, peak, sharp), .002, .02))
def CLO(r, d=.2, lo=250, hi=3800, n=3):
    """Cloth: a few soft flaps inside one move."""
    m = ns(d); t = np.arange(m)/SR; e = sum(np.exp(-((t-d*(k+.4+r.uniform(-.2, .2))/n)/(d*.16/n**.5))**2)*r.uniform(.5, 1) for k in range(n)); return norm(noise(r, m, lo, hi)*e.astype(F)+.5*noise(r, m, 70, 400)*(e**2).astype(F))
def FL(r, d, rate, lo=200, hi=3000, sharp=5):
    """Wings, flags, rotors: air chopped at a rate (number or curve)."""
    m = ns(d); p = np.cumsum(cv(rate, m))/SR; e = (.5+.5*np.cos(TAU*p))**sharp; return norm(noise(r, m, lo, hi)*(e+.05).astype(F)+.7*noise(r, m, 60, 350)*(e**1.5).astype(F))
def ZI(r, d, a=70, b=260, lo=1800, hi=5200, body=.4):
    """A zipper: teeth passing, the slider ringing higher as it speeds up."""
    m = ns(d); q = cv([a, b] if np.isscalar(a) else a, m); p = np.cumsum(q)/SR; tk = np.diff(np.floor(p), prepend=0)*r.uniform(.5, 1, m); s = np.linspace(0, 1, m); y = np.zeros(m)
    for f, g in ((lo, 1), (lo*1.7, .8), (hi, .7)): L = 700; h = np.sin(TAU*f*np.arange(L)/SR)*np.exp(-np.arange(L)/(.0016*SR)); y += g*sig.fftconvolve(tk, h)[:m]
    y = y/np.abs(y).max()+.22*noise(r, m, lo, 12000)*(.4+.6*(p % 1)); y = y*(.6+.4*s)+body*norm(np.sin(TAU*np.cumsum(q*2)/SR).astype(F))*.25; return norm(ev(y.astype(F), .003, .015))
def QU(r, f, d, chat=55, dep=.35, a=.004, rel=.02, buzz_=.5):
    """Rubber under a thumb: a squeal that sticks and slips."""
    m = ns(d); t = np.arange(m)/SR; q = cv(f, m)*(1+.02*np.interp(t, np.linspace(0, d, int(d*60)+2), r.normal(size=int(d*60)+2))); p = TAU*np.cumsum(q)/SR; am = 1-dep*(.5+.5*np.sign(np.sin(TAU*chat*t*(1+.2*t/d))))*r.uniform(.8, 1)
    y = (np.sin(p+.9*np.sin(p))+buzz_*np.sin(2*p+.5*np.sin(3*p))+.25*buzz_*np.sin(4.02*p))*am+.05*noise(r, m, 1500, 9000); return norm(ev(eq(y.astype(F), ('hp', 180)), a, rel))
def CK(r, d, rate, body=(420, 980, 2300), q=.010, rough=.35, a=.004, rel=.03):
    """A creak: slow stick and slip through something with a shape. rate: pulses per second (curve)."""
    m = ns(d); p = np.cumsum(cv(rate, m)*(1+rough*np.interp(np.arange(m), np.linspace(0, m, int(d*30)+3), r.normal(0, .5, int(d*30)+3))))/SR; tk = np.diff(np.floor(p), prepend=0)*r.uniform(.4, 1, m); L = ns(.06); u = np.arange(L)/SR
    h = sum(g*np.sin(TAU*f*u+j)*np.exp(-u/q*(1+.3*j)) for j, (f, g) in enumerate(zip(body, (1, .8, .55, .4)))); return norm(ev(sig.fftconvolve(tk, h)[:m].astype(F), a, rel))
def BUB(r, d, rate=18, lo=250, hi=900, up_=1.5, g=1.0):
    """Bubbles: each one a short note that climbs as it closes."""
    x = buf(d+.1); t = r.uniform(0, .02)
    while t < d-.02:
        f = math.exp(r.uniform(math.log(lo), math.log(hi))); L = min(.12, 14/f+.012); m = ns(L); u = np.arange(m)/SR; add(x, t, (np.sin(TAU*np.cumsum(f*(1+(up_-1)*u/L))/SR)*np.exp(-u*4.5/L)*np.minimum(1, u/.001)).astype(F), r.uniform(.3, 1)*g); t += r.exponential(1/rate)
    return norm(x[:ns(d)])
def SQ(r, d, f0=900, f1=220, wet=.6, res=7, a=.004):
    """Squelch: a wet mouthful, one resonance sliding through noise."""
    m = ns(d); q = cv([f0, f1] if np.isscalar(f0) else f0, m*2//2); nz = noise(r, 2*m, 80, 7000).astype(float); k = m//32+2; Fq = np.vstack([np.interp(np.linspace(0, m, k), np.arange(m), q), np.interp(np.linspace(0, m, k), np.arange(m), q)*2.6]); y = _tract(nz[:m], Fq, np.vstack([Fq[0]/res, Fq[1]/res]), 32, SR)
    e = .35+.65*np.abs(np.interp(np.arange(m), np.linspace(0, m, int(d*45)+3), r.normal(0, .8, int(d*45)+3))).clip(0, 1.4); return norm(ev(norm((y*e).astype(F))+wet*BUB(r, d, 30, min(900, max(150, f1)) if np.isscalar(f0) else 250, 1500)[:m], a, .04))
def BO(r, f=95, d=.8, dep=.35, rate=9, v='uiaouia', k=3.5, head=1.0, up_=0.0):
    """Boing: a steel tongue in an open mouth."""
    m = ns(d); t = np.arange(m)/SR; q = f*(1+dep*np.exp(-t*k)*np.sin(TAU*rate*t))*(1+up_*t/d); y = V(r, q, v, d, head, breath=.01, jit=.002, oq=.28, tilt=9000, bw=.55, a=.001, glide=1); return norm(y*np.exp(-t*k).astype(F))
def TW(r, f0=60, f1=190, d=.5, body=(330, 900, 2100)): """A ruler on the edge of a desk.""" ; y = CK(r, d, [f0, f1*.75, f1], body, .006, .02, .001); return norm(y*dec(len(y), 3.2/d))
def STR(r, f, d, a=.01):
    """Elastic pulled tight: the pitch climbs, the rubber complains."""
    return norm(mx((0, V(r, f, 'uUaE', d, 1.1, breath=.02, oq=.35, tilt=3500, bw=.7, a=a), .8), (0, QU(r, [x*5 for x in f], d, 90, .7), .35)))
def ELE(r, d, f=100, dens=.6, k=0, hi=9000):
    """Mains let loose."""
    m = ns(d); t = np.arange(m)/SR; g = np.repeat((r.random(m//240+1) < dens)*r.uniform(.3, 1, m//240+1), 240)[:m]; h = sum(np.sign(np.sin(TAU*f*j*t+r.uniform(0, 6)))/j**.7 for j in (1, 2, 3, 5)); y = (h*.35*g+noise(r, m, 1800, hi)*g**2*.45)*np.exp(-t*k); return norm(np.tanh(eq(y.astype(F), ('hp', 120), ('pk', 2600, 5, .8))*1.6))
def MOT(r, d, f, blades=7, brush=.35, load=.3):
    """An electric motor: whine, its blades and its brushes. f: turns per second (curve)."""
    m = ns(d); q = cv(f, m); p = TAU*np.cumsum(q)/SR; y = .8*np.sin(p)+.5*np.sin(2*p+.3)+.55*np.sin(blades*p)+.35*np.sin(2*blades*p+1)+.22*np.sin((blades*3+1)*p)+load*np.sign(np.sin(p))*.4; nz = noise(r, m, 300, 9000)*(brush*(.5+.5*np.abs(np.sin(p/2)))).astype(F); return norm(np.tanh((y*.45+nz)*1.3).astype(F))
def CRI(r, d, rate=70, lo=1200, hi=9000):
    """Crinkle: a plastic bag, foil, dry leaves."""
    x = buf(d+.05); t = 0.0
    while t < d: m = int(r.uniform(.002, .012)*SR); add(x, t, noise(r, m+50, r.uniform(lo, lo*2), hi)[:m]*dec(m, 500), r.uniform(.1, 1)**2); t += r.exponential(1/rate)
    return norm(x[:ns(d)])
def TIN(r, d, rate=20, f=(500, 2600), mat='tin', g=(.2, 1), ln=.25):
    """Loose junk shaking."""
    x = buf(d+.1); t = 0.0
    while t < d-.02: add(x, t, K(r, mat, math.exp(r.uniform(math.log(f[0]), math.log(f[1]))), ln), r.uniform(*g)); t += r.exponential(1/rate)
    return norm(ev(x[:ns(d)], .001, .04))
def PAP(r, d=.2, k=22): return norm(ev(noise(r, ns(d), 900, 9500)*np.interp(np.arange(ns(d)), np.linspace(0, ns(d), int(d*90)+3), r.uniform(.05, 1, int(d*90)+3)).astype(F)*dec(ns(d), k*.2/d), .001, .02)+.3*B(r, d, 200, 900, k))
def RIP(r, d, a=120, b=420): return norm(mx((0, ZI(r, d, a, b, 1400, 4200, .1), .6), (0, noise(r, ns(d), 900, 9000)*cv(list(r.uniform(.4, 1, 14)), ns(d)).astype(F)*.3, 1)))
def SHA(r, d=.8, n=40, lo=1800, hi=9000, spread=.3): return norm(shards(r, d, n, lo, hi, (.006, .05), spread))
def HOWL(r, m, d, **k): return norm(howl(d, m, r, **k))
def SCR(r, moves, d, bed=0, lo=250): return norm(eq(scratch(_bed(bed), moves, d), ('hp', lo)))
_BD = {}
def _bed(k):
    if k not in _BD: rr = rng(f'pitbed{k}'); y = np.tile(mx((0, V(rr, [180, 240, 160], 'aeo', .5, 1, breath=.2)), (.0, B(rr, .5, 300, 6000, 9), .7), (.25, B(rr, .3, 800, 9000, 14), .8), d=.96), 2); _BD[k] = y
    return _BD[k]
def GT(notes, d, kind='crunch', seed=0, takes=2): return norm(axe(notes, d, kind, seed, takes=takes))
def DR(hits, d, seed=0, **k): return norm(drums(hits, d, seed, **k))
def FIRE(r, L, wrap=True, lo=90, hi=2600, crk=30, flut=9):
    N = ns(L); y = cn(r, N, lo, hi)*lfo(L, round(flut*L), .28, 1)*lfo(L, round(3.3*L), .2)+.5*cn(r, N, 1500, 9000)*lfo(L, round(flut*L), .5, 1)*.5; c = mx(*[(r.uniform(0, L), B(r, .02, 900, 9000, 260), r.uniform(.2, 1)**2*4) for _ in range(int(crk*L))], wrap=L) if crk else 0; return norm(np.tanh(norm(y+c)*1.7))
def WIND(r, L, f=(500, 900), k=(1, 2), q=5, howl_=.6):
    """Wind in a loop: noise with a whistling mouth that wanders."""
    N = ns(L); u = np.arange(N)/N; c = f[0]+(f[1]-f[0])*(.5+.35*np.sin(TAU*k[0]*u)+.15*np.sin(TAU*k[1]*u+2)); nz = np.tile(cn(r, N, 120, 9000), 3).astype(float); C = np.tile(c, 3); h = 32; j = np.arange(0, len(C), h); Fq = np.vstack([C[j], C[j]*1.93]); y = _tract(nz, Fq, Fq/q/2, h, SR)[2*N:]; return norm(norm(y.astype(F))*howl_+norm(cn(r, N, 150, 5000)*lfo(L, k[1], .3))*(1-howl_))
def hum(L, f, parts=(1, 2, 3, 5, 7), tilt=.7): return norm(sum(np.sin(ph(L, f*k)+k)/k**tilt for k in parts).astype(F))


# ------------------------------------------------------------------ registry
LEVEL = dict(idle=-23.5, move=-24.5, tell=-16.3, do=-15.2, hurt=-17.5, die=-15.8, spawn=-17.0, x=-18.5, loop=-21.5)
INFO = {}; _cur = {}
def foe(id, rg=26, lv=0.0): _cur.update(id=id, rg=rg, lv=lv, group=id)
def D(what, f, takes=1, lv=None, loop=False, rg=None):
    """One noise of the current foe. f(r, i) -> samples."""
    p = what.split('_')[0]; l = LEVEL['loop'] if loop and p not in ('idle', 'move') else LEVEL.get(p, LEVEL['x']); n = f"{_cur['id']}_{what}"; assert n not in CUES, n
    vary = lambda i, r: f(r, i) if takes == 1 else pitch(f(r, i), (i-(takes-1)/2)*(1.1 if takes < 4 else .7))          # no two takes at one pitch
    CUES[n] = (vary, takes, (l if lv is None else lv)+_cur['lv'], loop, _cur['group']); INFO[n] = dict(range=rg or {'idle': _cur['rg']*.8, 'move': _cur['rg']*.7}.get(p, _cur['rg']))
def world(group, rg=30): _cur.update(group=group, rg=rg, lv=0)
def G(name, f, takes=1, lv=-18, loop=False, rg=None): assert name not in CUES, name; CUES[name] = ((lambda i, r: f(r, i)), takes, lv, loop, _cur['group']); INFO[name] = dict(range=rg or _cur['rg'])
