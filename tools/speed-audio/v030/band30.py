"""The 0.3.0 band: real CC0 strings, skins and cymbals through original amps, cabinets, rooms and tape.

Sources: see fetch_sources.py (all CC0 1.0). Everything after the raw recording is done here: tuning, bends, palm mutes,
tube stages, speaker cabinets, spring and plate reverbs, drum bus, tape, mastering.
Loops: every part is rendered with PRE seconds of the end of the loop played before bar 1, so amps, compressors and
reverbs are already ringing when the loop starts and the seam cannot be heard.
"""
import os
os.environ.setdefault('NUMBA_CACHE_DIR', '/home/you/ashfall/campaign/speed/v030/audio/cache/numba')
for _v in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMBA_NUM_THREADS'): os.environ.setdefault(_v, '1')
import functools, hashlib, json, math, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal as sig

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import measure as M  # noqa: E402

ROOT = HERE.parents[2]
SA = ROOT/'Assets/StreamingAssets/PlayableR23'
LANE = Path('/home/you/ashfall/campaign/speed/v030/audio')
SRC, CACHE = LANE/'sources', LANE/'cache'
SR = 48000
F = np.float32
TAU = 2*np.pi


def rng(name): return np.random.default_rng(int.from_bytes(hashlib.sha256(('ws030:'+str(name)).encode()).digest()[:8], 'little'))
def db(x): return 10**(x/20)
def tv(s): return np.arange(int(round(s*SR)))/SR
def hz(m): return 440*2**((m-69)/12)
def norm(x, p=1.0): return x*(p/max(1e-9, float(np.max(np.abs(x)))))


NOTE = {'c': 0, 'db': 1, 'c#': 1, 'd': 2, 'eb': 3, 'd#': 3, 'e': 4, 'f': 5, 'gb': 6, 'f#': 6, 'g': 7, 'ab': 8, 'g#': 8, 'a': 9, 'bb': 10, 'a#': 10, 'b': 11}
def midi(name):
    """Standard names: E2 is the open low string of a guitar (82.4 Hz)."""
    if isinstance(name, (int, float, np.integer)): return name
    k = 2 if len(name) > 2 and name[1] in '#b' else 1
    return NOTE[name[:k].lower()]+12*(int(name[k:])+1)


# ------------------------------------------------------------------ samples
@functools.lru_cache(maxsize=4000)
def smp(rel):
    """One source file at 48 kHz float32, (n,) or (n,2). Cached on disk after the first read."""
    c = CACHE/'pcm'/(hashlib.sha1(rel.encode()).hexdigest()[:20]+'.npy')
    if c.exists(): return np.load(c)
    x, r = sf.read(SRC/rel, dtype='float32', always_2d=True)
    if r != SR:
        g = math.gcd(r, SR); x = sig.resample_poly(x, SR//g, r//g, axis=0).astype(F)
    if x.shape[1] == 1: x = x[:, 0]
    c.parent.mkdir(parents=True, exist_ok=True)
    t = c.with_suffix('.%d.tmp.npy' % os.getpid()); np.save(t, x); os.replace(t, c)
    return x


@functools.lru_cache(maxsize=None)
def listing(folder): return tuple(sorted(str(p.relative_to(SRC)) for p in (SRC/folder).glob('*') if p.suffix in ('.wav', '.flac')))


@functools.lru_cache(maxsize=None)
def cents_off(rel, nominal):
    """How sharp (cents) a string sample is against its nominal MIDI note, from its first six partials."""
    x = smp(rel); x = x if x.ndim == 1 else x.mean(1)
    a = int(.12*SR); s = x[a:a+int(.7*SR)]
    if len(s) < 9000: return 0.0
    n = 1 << 18; P = np.abs(np.fft.rfft(s*np.hanning(len(s)), n)); f0 = hz(nominal); est, w = [], []
    for k in range(1, 7):
        lo, hi = int(f0*k*.945*n/SR), int(f0*k*1.056*n/SR)+1
        i = lo+int(np.argmax(P[lo:hi])); est.append(1200*np.log2(i*SR/n/(f0*k))); w.append(P[i]/k**.5)
    est, w = np.array(est), np.array(w); o = np.argsort(est); c = np.cumsum(w[o])
    v = float(est[o][np.searchsorted(c, c[-1]/2)])
    return v if abs(v) < 95 else 0.0


# ------------------------------------------------------------------ fast loops
@njit(cache=True, fastmath=True)
def _read(src, pos, out):
    n = len(src)
    for i in range(len(pos)):
        p = pos[i]; k = int(p)
        if k >= n-3 or k < 0: continue
        f = p-k; a = src[k-1] if k > 0 else 0.0; b = src[k]; c = src[k+1]; d = src[k+2]
        out[i] = b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))


@njit(cache=True, fastmath=True)
def _tube(x, g, hp, lp, bias, soft):
    """Coupling cap, gain, grid conduction (bias shift), asymmetric clip, plate capacitance."""
    y = np.empty_like(x); h = 0.0; xp = 0.0; b = 0.0; l = 0.0
    for i in range(len(x)):
        h = hp*(h+x[i]-xp); xp = x[i]
        v = g*h-b
        if v > 0: s = v/(1+v**soft)**(1/soft)
        else: s = 1.12*math.tanh(v*.89)
        e = (v-.6)*bias if v > .6 else 0.0
        b += (e-b)*(4e-4 if e > b else 1.6e-5)
        l += lp*(s-l); y[i] = l
    return y


@njit(cache=True, fastmath=True)
def _fuzz(x, g, gate, hp, lp):
    """Two starved transistors: dead zone (spits as the note dies), hard shoulder, unequal halves."""
    y = np.empty_like(x); h = 0.0; xp = 0.0; l = 0.0; env = 0.0
    for i in range(len(x)):
        h = hp*(h+x[i]-xp); xp = x[i]; a = abs(h)
        env += (a-env)*(2e-3 if a > env else 2.5e-5)
        v = h*g; z = gate*(1+.6/(1+env*g))
        v = v-z if v > z else (v+z if v < -z else 0.0)
        s = min(v, .92) if v > 0 else max(v*1.25, -1.0)
        s = s-.15*s*s*s; l += lp*(s-l); y[i] = l
    return y


@njit(cache=True, fastmath=True)
def _sag(x, amt, atk, rel):
    y = np.empty_like(x); e = 0.0
    for i in range(len(x)):
        a = abs(x[i]); e += (a-e)*(atk if a > e else rel)
        v = x[i]/(1+amt*e); y[i] = v/(1+abs(v)**2.2)**(1/2.2)
    return y


@njit(cache=True, fastmath=True)
def _comp(x, thr, ratio, atk, rel, knee, mk):
    """Stereo linked, feed forward, on dB. x is (n, ch)."""
    y = np.empty_like(x); g = 0.0
    for i in range(len(x)):
        p = 0.0
        for c in range(x.shape[1]): p = max(p, abs(x[i, c]))
        o = 20*math.log10(p+1e-7)-thr
        if o <= -knee: r = 0.0
        elif o >= knee: r = o*(1-1/ratio)
        else: r = (o+knee)**2/(4*knee)*(1-1/ratio)
        g += (r-g)*(atk if r > g else rel); m = 10**((mk-g)/20)
        for c in range(x.shape[1]): y[i, c] = x[i, c]*m
    return y


@njit(cache=True, fastmath=True)
def _limit(x, ceil, look, rel):
    n = len(x); y = np.empty_like(x); need = np.ones(n+look, x.dtype)
    for i in range(n):
        p = 0.0
        for c in range(x.shape[1]): p = max(p, abs(x[i, c]))
        if p > ceil: need[i] = ceil/p
    # minimum over the look-ahead window, then a box average: gain is always low enough when the peak lands
    q = np.empty(n, np.int64); a = b = 0; mn = np.ones(n, x.dtype); j = 0
    for i in range(n):
        while j < i+look:
            while b > a and need[q[b-1]] >= need[j]: b -= 1
            if j < n: q[b] = j; b += 1
            j += 1
        while a < b and q[a] < i: a += 1
        mn[i] = need[q[a]] if b > a else 1.0
    g = 1.0; s = float(look); 
    buf = np.ones(look, x.dtype); k = 0
    for i in range(n):
        g = mn[i] if mn[i] < g else g+(mn[i]-g)*rel
        s += g-buf[k]; buf[k] = g; k = (k+1) % look; m = s/look
        for c in range(x.shape[1]): y[i, c] = x[i, c]*m
    return y


@njit(cache=True, fastmath=True)
def _follow(x, atk, rel):
    y = np.empty_like(x); e = 0.0
    for i in range(len(x)):
        a = abs(x[i]); e += (a-e)*(atk if a > e else rel); y[i] = e
    return y


def two(x): return x if x.ndim == 2 else np.stack([x, x], 1)
def k1(ms, sr=SR): return 1-math.exp(-1/(ms*.001*sr))
def comp(x, thr=-18, ratio=4, atk=8, rel=120, knee=4, mk=0):
    m = x.ndim == 1; y = _comp(np.ascontiguousarray(x[:, None] if m else x), thr, ratio, k1(atk), k1(rel), knee, mk); return y[:, 0] if m else y
def limit(x, ceil=.8, look=96, rel=90):
    m = x.ndim == 1; y = _limit(np.ascontiguousarray(x[:, None] if m else x), ceil, look, k1(rel)); return y[:, 0] if m else y
def follow(x, atk=3, rel=80): return _follow(np.ascontiguousarray(x), k1(atk), k1(rel))


# ------------------------------------------------------------------ filters
def biquad(kind, f, g=0.0, q=.707, sr=SR):
    A = 10**(g/40); w = TAU*f/sr; c, s = math.cos(w), math.sin(w); al = s/(2*q)
    if kind == 'pk': b, a = [1+al*A, -2*c, 1-al*A], [1+al/A, -2*c, 1-al/A]
    elif kind == 'lp': b, a = [(1-c)/2, 1-c, (1-c)/2], [1+al, -2*c, 1-al]
    elif kind == 'hp': b, a = [(1+c)/2, -1-c, (1+c)/2], [1+al, -2*c, 1-al]
    elif kind == 'bp': b, a = [al, 0, -al], [1+al, -2*c, 1-al]
    else:
        r = 2*math.sqrt(A)*al; k = 1 if kind == 'ls' else -1
        b = [A*((A+1)-k*(A-1)*c+r), k*2*A*((A-1)-k*(A+1)*c), A*((A+1)-k*(A-1)*c-r)]
        a = [(A+1)+k*(A-1)*c+r, -k*2*((A-1)+k*(A+1)*c), (A+1)+k*(A-1)*c-r]
    return np.array([[b[0]/a[0], b[1]/a[0], b[2]/a[0], 1, a[1]/a[0], a[2]/a[0]]])


def eq(x, *bands):
    """bands: (kind, Hz, dB, Q). Repeated lp/hp entries make steeper slopes."""
    s = np.concatenate([biquad(k, *(list(r))) if k in ('pk', 'ls', 'hs') else biquad(k, r[0], 0, r[1] if len(r) > 1 else .707) for k, *r in bands])
    return sig.sosfilt(s, x, axis=0).astype(F)


def conv(x, ir):
    n = len(x)
    if x.ndim == 1 and ir.ndim == 1: return sig.oaconvolve(x, ir)[:n].astype(F)
    x, ir = two(x), two(ir)
    return np.stack([sig.oaconvolve(x[:, c], ir[:, c])[:n] for c in (0, 1)], 1).astype(F)


def minphase(mag):
    """Minimum phase impulse from a one-sided magnitude (len n/2+1)."""
    n = 2*(len(mag)-1); c = np.fft.irfft(np.log(np.maximum(mag, 1e-6)), n); c[1:n//2] *= 2; c[n//2+1:] = 0
    return np.fft.irfft(np.exp(np.fft.rfft(c)), n)


# ------------------------------------------------------------------ cabinets, rooms, springs
CABS = {
 # Hz, dB as heard by a close dynamic microphone. Drawn from how such speakers behave, not measured from a product.
 'tight': [(30, -34), (60, -15), (85, -4), (115, 3), (150, 2.5), (220, -.5), (330, -3), (480, -4), (720, -2), (1000, 0), (1500, 1.5), (2100, 3.5), (2800, 5.5), (3500, 5.5), (4300, 3), (5200, -4), (6400, -13), (8500, -27), (12000, -45), (24000, -70)],
 'woody': [(30, -30), (60, -12), (90, -2), (130, 3), (190, 2), (300, .5), (450, -1), (700, 1.5), (1000, 2), (1500, 2), (2200, 4), (2700, 5), (3500, 4.5), (4300, 1), (5200, -6), (7000, -17), (10000, -32), (24000, -70)],
 'open': [(30, -34), (70, -14), (110, -3), (170, 1), (300, 1), (500, -1), (900, 0), (1400, 1), (2000, 2), (3000, 4), (4200, 4), (5500, 0), (7000, -7), (9000, -17), (13000, -32), (24000, -70)],
 'bass': [(25, -16), (40, -4), (60, 1), (100, 2), (180, 1), (300, -1), (500, -2), (800, 0), (1300, 2), (2000, 2), (2800, 0), (3800, -6), (5000, -15), (8000, -30), (24000, -70)],
 'horn': [(100, -40), (250, -22), (420, -5), (700, 3), (1100, 4), (1700, 5), (2400, 4), (3100, -2), (4200, -14), (6000, -30), (24000, -70)],
}


@functools.lru_cache(maxsize=64)
def cab(kind='tight', seed=0, room=.10):
    n = 4096; f = np.fft.rfftfreq(n, 1/SR); p = CABS[kind]; r = rng(f'cab {kind} {seed}')
    m = np.interp(np.log(np.maximum(f, 20)), np.log([a for a, _ in p]), [b for _, b in p])
    for _ in range(26):                                      # cone modes and edge diffraction
        fc = math.exp(r.uniform(math.log(180), math.log(6500))); m += r.normal(0, 1.9)/(1+((f/fc-fc/np.maximum(f, 1))*r.uniform(5, 13))**2)
    ir = minphase(10**(m/20)); ir *= np.exp(-np.arange(n)/900)
    for d in (1.7, 3.1, 4.6, 7.3, 11.2):                      # the floor and the wall behind the mic
        k = int((d+r.uniform(-.4, .4))*48); ir[k:] += room*r.choice([-1, 1])*r.uniform(.5, 1)*np.convolve(ir, [.25, .5, .25], 'same')[:-k]/(1+d*.12)
    return (ir/np.sqrt(np.sum(ir**2))).astype(F)


@functools.lru_cache(maxsize=64)
def reverb_ir(kind='room', t60=.5, seed=0, pre=.004):
    r = rng(f'rev {kind} {t60} {seed}'); n = int(t60*1.25*SR); t = np.arange(n)/SR; out = np.zeros((n, 2))
    bands = [(40, 180, 1.0, .8), (180, 600, 1.05, 1), (600, 2000, 1, 1), (2000, 5000, .72, .9), (5000, 11000, .42, .7 if kind != 'plate' else 1.2)]
    for c in (0, 1):
        for lo, hi, k, g in bands:
            z = sig.sosfilt(sig.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), r.normal(size=n)); out[:, c] += g*z/z.std()*np.exp(-6.9*t/(t60*k))*math.sqrt(hi-lo)/50
        if kind == 'room': out[:, c] *= np.minimum(1, t/.012+.25)
        if kind == 'room':
            for d in r.uniform(.003, .045, 14): out[int(d*SR), c] += r.choice([-1, 1])*2.4*math.exp(-d*28)*out[:, c].std()*8
    k = int(pre*SR); out = np.concatenate([np.zeros((k, 2)), out])
    return (out/np.sqrt(np.sum(out**2, 0))).astype(F)


@functools.lru_cache(maxsize=8)
def spring_ir(seed=0, t60=2.4):
    """Two springs: every echo is a falling chirp smeared a little more than the one before (dispersive all-pass line)."""
    n = 1 << 17; f = np.fft.rfftfreq(n, 1/SR); out = []
    for c in (0, 1):
        H = np.zeros(len(f), complex); r = rng(f'spring {seed} {c}')
        for T, fc, g in ((.0332, 4300, 1), (.0411, 3900, .8), (.0287, 4700, .55)):
            T *= 1+.03*r.uniform(-1, 1); u = np.minimum(f/fc, .9995); tau = T/np.sqrt(1-u**2)            # low notes return first
            ph = -TAU*np.cumsum(tau)*(f[1]-f[0]); mag = np.where(f < fc, 1, 0)*np.exp(-(f/fc)**6)*np.minimum(1, f/140)
            fb = 10**(-3*T*2/t60)*(1-.25*(f/fc)**2).clip(0, 1); one = mag*np.exp(1j*ph)
            H += g*one/(1+fb*np.exp(2j*ph))
        ir = np.fft.irfft(H, n)[:int(2.2*SR)]; ir *= np.exp(-np.arange(len(ir))/(t60*.3*SR)); out.append(ir)
    o = np.stack(out, 1); return (o/np.sqrt(np.sum(o**2, 0))).astype(F)


def verb(x, kind='room', t60=.5, wet=.2, seed=0, hp=160, lp=7000, pre=.004):
    w = conv(eq(two(x), ('hp', hp), ('lp', lp)), spring_ir(seed) if kind == 'spring' else reverb_ir(kind, t60, seed, pre)); return w*wet


# ------------------------------------------------------------------ amps
def up(x, k=4): return sig.resample_poly(x.astype(F), k, 1).astype(F)
def down(x, k=4): return sig.resample_poly(x, 1, k).astype(F)
def hpc(f, sr=SR*4): return 1/(1+TAU*f/sr)
def lpc(f, sr=SR*4): return 1-math.exp(-TAU*f/sr)


def amp(di, kind='crunch', gain=1.0, seed=0, cabinet=None):
    """Mono DI in, mono close-miked cabinet out, about -18 dBFS rms on a sustained chord."""
    x = di*gain
    if kind == 'clean':
        y = up(eq(x, ('hp', 70), ('pk', 2400, 4, .8), ('hs', 4000, 4)))
        y = _tube(y, 2.2, hpc(40), lpc(12000), .15, 2.0); y = _sag(y*1.5, .5, 1e-3, 2e-5); y = down(y); c = cabinet or 'open'
        y = eq(conv(y, cab(c, seed)), ('pk', 300, -4, .7), ('hs', 1500, 6), ('hs', 4000, 3))
    elif kind == 'crunch':
        y = up(eq(x, ('hp', 85), ('pk', 850, 6, .7), ('lp', 7500)))
        y = _tube(y, 4.2, hpc(70), lpc(9500), .35, 1.7); y = _tube(y, 2.6, hpc(120), lpc(8000), .3, 2.2); y = _sag(y*1.6, .7, 1e-3, 1.6e-5); y = down(y); c = cabinet or 'woody'
        y = eq(conv(y, cab(c, seed)), ('ls', 130, 1.5), ('pk', 360, -4, .9), ('hs', 1800, 7))
    elif kind == 'hardcore':
        y = up(eq(x, ('hp', 120), ('hp', 80), ('pk', 760, 9, .65), ('lp', 6500)))
        y = _tube(y, 6.5, hpc(110), lpc(9000), .3, 2.0); y = _tube(y, 3.4, hpc(160), lpc(8000), .3, 2.4); y = _tube(y, 1.6, hpc(60), lpc(9000), .15, 2.4); y = _sag(y*1.4, .4, 2e-3, 3e-5); y = down(y); c = cabinet or 'tight'
        y = eq(conv(y, cab(c, seed)), ('ls', 115, 3), ('pk', 430, -3, 1), ('hs', 3800, 3))
    elif kind == 'saw':                                       # everything on ten: the buzzsaw
        y = up(eq(x, ('hp', 65), ('pk', 1000, 8, .8), ('lp', 6500)))
        y = _tube(y, 11, hpc(70), lpc(9000), .15, 3.0); y = down(np.clip(y*2.6, -.9, .8)); c = cabinet or 'tight'
        y = eq(y, ('pk', 92, 9, .8), ('pk', 1050, 11, .85), ('pk', 330, -4, .9), ('lp', 7000)); y = down(_sag(up(y*.55), .5, 2e-3, 3e-5)); y = eq(conv(y, cab(c, seed)), ('hp', 60), ('pk', 350, 2, .8), ('hs', 2400, 5))
    elif kind == 'fuzz':
        y = up(eq(x, ('hp', 45), ('lp', 6000))); y = _fuzz(y, 26, .05, hpc(55), lpc(5200)); y = down(y); c = cabinet or 'woody'
        y = eq(y, ('pk', 650, -4, .8), ('pk', 140, 3, .8), ('pk', 2300, 3, .9)); y = down(_tube(up(y*.7), 1.8, hpc(40), lpc(9000), .2, 2)); y = eq(conv(y, cab(c, seed)), ('pk', 220, -3, .8), ('hs', 1500, 6))
    elif kind == 'lead':
        z = comp(x, -26, 4, 4, 160, 6, 9); y = up(eq(z, ('hp', 130), ('pk', 1050, 8, .6), ('lp', 5200)))
        y = _tube(y, 6, hpc(120), lpc(7500), .3, 1.8); y = _tube(y, 3, hpc(140), lpc(6500), .3, 2.2); y = _sag(y*1.3, .4, 1e-3, 2e-5); y = down(y); c = cabinet or 'woody'
        y = eq(conv(y, cab(c, seed)), ('pk', 420, -4, .8), ('hp', 140), ('hs', 1700, 7))
    elif kind == 'bass':
        lo = comp(eq(x, ('lp', 210), ('hp', 34)), -22, 5, 12, 140, 5, 8)
        y = up(eq(x, ('hp', 140), ('pk', 900, 6, .7), ('lp', 5000))); y = _tube(y, 5, hpc(120), lpc(6500), .3, 1.8); y = _tube(y, 2, hpc(100), lpc(6000), .2, 2.2); y = eq(conv(down(y), cab(cabinet or 'bass', seed)), ('hs', 1400, 6))
        y = lo*2.4+y*.42
    else: raise ValueError(kind)
    return (y*TRIM[kind]).astype(F)


TRIM = {'clean': .336, 'crunch': .202, 'hardcore': .189, 'saw': .210, 'fuzz': .115, 'lead': .179, 'bass': .26}


# ------------------------------------------------------------------ strings
class Strings:
    """A player on one instrument. Notes are laid on real strings: a new note on a string stops the old one."""
    def __init__(self, name, n, seed, detune=0.0, feel=.004):
        self.name, self.n, self.det, self.feel = name, n, detune, feel
        self.r = rng(f'player {name} {seed}'); self.buf = np.zeros(n, F); self.notes = []; self.rr = {}

    def pick(self, m, vel, art):
        if self.name == 'growl':
            keys = [25, 28, 30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60]; k = min(keys, key=lambda q: abs(q-m)+(.1 if q > m else 0))
            nm = {1: 'db', 4: 'e', 6: 'gb', 9: 'a', 0: 'c', 3: 'eb'}[k % 12]+str(k//12)   # library names sit an octave high
            v = 'ff' if vel > .82 else 'f' if vel > .5 else 'p'
            pat = f'bass/staccato/{nm}_staccato_rr' if art in ('mute', 'stac', 'x') else f'bass/sustain/{nm}_{v}_rr'
            fs = [f for f in listing('bass/staccato' if 'staccato' in pat else 'bass/sustain') if f.startswith(pat)]
        else:
            k = int(np.clip(round(m), 40, 86)); fs = []; 
            while not fs:
                nm = ['c', 'db', 'd', 'eb', 'e', 'f', 'gb', 'g', 'ab', 'a', 'bb', 'b'][k % 12]+str(k//12)
                v = 'f' if vel > .55 else 'mf' if vel > .28 else 'p'
                d = 'stac' if art in ('mute', 'stac', 'x') else 'ord'
                pat = f'guitars/Samples/{self.name}/{d}/'+('staccato_%s_rr' % nm if d == 'stac' else 'twang_%s_%s_rr' % (nm, v))
                fs = [f for f in listing(f'guitars/Samples/{self.name}/{d}') if f.startswith(pat)]
                if not fs: k += 1 if k < 60 else -1
        i = self.rr.get(pat, int(self.r.integers(len(fs)))); self.rr[pat] = i+1
        return fs[i % len(fs)], k

    def note(self, t, m, dur, vel=1.0, art='open', string=None, bend=None, vib=0.0, slide=None, scoop=0.0):
        """t, dur in seconds. bend: [(sec, semitones)...]. slide: semitones to start from (reaches pitch in 70 ms).
        Timing, take and tuning are decided here, once, so a copy of the note played before the loop is the same note."""
        st = string if string is not None else int(np.searchsorted([45, 50, 55, 59, 64], m, 'right')); f, k = self.pick(m, vel, art)
        self.notes.append(dict(t=t+float(self.r.normal(0, self.feel)), m=m, dur=dur, vel=vel, art=art, st=st, bend=bend, vib=vib, slide=slide, scoop=scoop, f=f, k=k, c=float(self.r.normal(0, .018)), p=float(self.r.uniform(0, 6))))

    def chord(self, t, ms, dur, vel=1.0, art='open', up=False, spread=.0045, **k):
        ms = list(ms)
        for i, m in enumerate(ms[::-1] if up else ms):
            q = len(ms)-1-i if up else i
            self.note(t+i*spread*self.r.uniform(.6, 1.4), m, dur-i*spread, vel*(1-.05*i), art, string=q, **k)

    def render(self, pre=0.0, loop=None):
        ev = [dict(e, t=e['t']+pre) for e in self.notes]
        if loop: ev += [dict(e, t=e['t']-loop) for e in ev if e['t']-loop > -.5]+[dict(e, t=e['t']+loop) for e in ev if e['t'] < pre+.05]
        last = {}
        for e in sorted(ev, key=lambda e: e['t']):
            q = last.get(e['st'])
            if q is not None and q['t']+q['dur'] > e['t']: q['dur'] = e['t']-q['t']
            last[e['st']] = e
        for e in ev:
            t, dur, m, vel, art, k = e['t'], e['dur'], e['m'], e['vel'], e['art'], e['k']; i0 = int(round(t*SR)); cut0 = 0
            if i0 >= self.n or dur <= .004: continue
            if i0 < 0: cut0, i0 = -i0, 0
            x = smp(e['f']); x = x if x.ndim == 1 else x[:, 0]; on = int(np.argmax(np.abs(x) > .06*np.max(np.abs(x)))); x = x[max(0, on-24):]
            L = min(int((dur+.05)*SR), self.n-i0+cut0)
            if L <= cut0: continue
            u = np.arange(L)/SR; semi = np.full(L, m-k-cents_off(e['f'], k)/100+self.det/100+e['c'])
            if e['bend']: semi += np.interp(u, [b[0] for b in e['bend']], [b[1] for b in e['bend']])
            if e['vib']: semi += e['vib']*np.sin(TAU*5.4*u+e['p'])*np.clip((u-.16)/.25, 0, 1)
            if e['slide']: semi += e['slide']*(1-np.clip(u/.07, 0, 1))
            if e['scoop']: semi -= e['scoop']*np.exp(-u/.045)
            semi += .10*np.exp(-u/.018)*vel                                                    # a hard pick stretches the string
            pos = np.cumsum(2**(semi/12)); pos -= pos[0]; y = np.zeros(L, F); _read(x.astype(F), pos, y)
            y *= (.55+.45*vel)/max(.05, REF[self.name])
            g = np.ones(L, F); r0 = int(max(1, (dur-.004)*SR)); r1 = int(.018*SR)
            if r0 < L: g[r0:r0+r1] = np.cos(np.linspace(0, np.pi/2, r1))[:max(0, min(r1, L-r0))]; g[r0+r1:] = 0
            if art == 'mute':
                tau = .085+.05*(64-m)/24; low = eq(y, ('lp', 900, .8)); a = np.exp(-u/.035).astype(F); y = (y*a+low*(1-a)*1.15)*np.exp(-u/tau).astype(F)
            elif art == 'x': y = eq(y, ('hp', 180))*np.exp(-u/.016).astype(F)*.9
            self.buf[i0:i0+L-cut0] += (y*g).astype(F)[cut0:]
        return self.buf


REF = {'green': .42, 'black': .80, 'growl': 1.0}


def scrape(dur, seed=0, lo=900, hi=3800, up_=True):
    """A pick dragged along a wound string: ridges ticking past, faster and faster, exciting the string."""
    r = rng(f'scrape {seed}'); n = int(dur*SR); u = np.arange(n)/n; f = lo*(hi/lo)**(u if up_ else 1-u)*(1+.05*np.sin(TAU*3*u+r.uniform(0, 6)))
    ph = np.cumsum(f/SR); tick = np.diff(np.floor(ph), prepend=0)*r.uniform(.5, 1, n); y = sig.lfilter([1], [1, -.35], tick)+.25*r.normal(size=n)*np.abs(np.sin(np.pi*ph))**6
    b = smp(f'bass/scrape/scrape_{1+seed%4}_rr{1+seed//4%4}.wav'); b = b if b.ndim == 1 else b[:, 0]; b = b[int(np.argmax(np.abs(b) > .1*np.max(np.abs(b)))):]
    z = np.zeros(n); k = min(n, int(len(b)/1.6)); q = np.zeros(k, F); _read(b.astype(F), np.arange(k)*1.6, q); z[:k] = q/np.max(np.abs(q)+1e-9)
    y = norm(eq(y.astype(F), ('hp', 500), ('lp', 6500)), .55)+.8*z
    return (y*np.minimum(1, u*dur/.006)*np.minimum(1, (1-u)*dur/.012)).astype(F)


# ------------------------------------------------------------------ drums
RING_CHINA = [('pk', 2238, -10, 14)]
RING = [('pk', 1308, -15, 14), ('pk', 499, -6, 8)]      # this hi-hat sings one note; keep the hiss, lose the note
class Kit:
    """One drummer, many microphones. Buses: kick, snare, toms, cym (spots) and oh (stereo overheads)."""
    R = 'rusty/Samples/'
    # name: (close folders with gains, overhead folder, file stem, loudest layer, bus, seconds)
    P = {
     'kick': ([('kick_24/kick/kick', 1.0)], 'kick_24/kick/oh', 'k', 14, 'kick', .9),
     'kickring': ([('kick_24_nodamp/kick/kick', 1.0)], 'kick_24_nodamp/kick/oh', 'k_nodamp', 6, 'kick', 1.6),
     'snare': ([('snare_14/center/top', 1.0), ('snare_14/center/btm', .6)], 'snare_14/center/oh', 'sn_center', 10, 'snare', 1.0),
     'rimshot': ([('snare_14/rimshot/top', 1.0), ('snare_14/rimshot/btm', .6)], 'snare_14/rimshot/oh', 'sn_rims', 6, 'snare', 1.0),
     'tshot': ([('snare_14/trimshot/top', 1.0), ('snare_14/trimshot/btm', .5)], 'snare_14/trimshot/oh', 'sn_tall_rims', 5, 'snare', 1.0),
     'stick': ([('snare_14/sidestick/top', 1.4)], 'snare_14/sidestick/oh', 'sn_ss', 4, 'snare', .5),
     'rack': ([('tom_14/center/cl', 1.0)], 'tom_14/center/oh', 't14', 6, 'toms', 1.5),
     'mid': ([('tom_15/center/cl', 1.0)], 'tom_15/center/oh', 't15', 7, 'toms', 1.6),
     'floor': ([('tom_18/center/cl', 1.0)], 'tom_18/center/oh', 't18', 8, 'toms', 1.8),
     'low': ([('tom_22/center/cl', 1.0)], 'tom_22/center/oh', 't22', 7, 'toms', 2.4),
     'hat': ([('hihat_14/tc/cl', 1.0)], 'hihat_14/tc/oh', 'ht_tc', 8, 'cym', .4),
     'hatl': ([('hihat_14/lc/cl', 1.0)], 'hihat_14/lc/oh', 'ht_lc', 6, 'cym', .7),
     'sizzle': ([('hihat_14/ho/cl', 1.0)], 'hihat_14/ho/oh', 'ht_ho', 4, 'cym', 1.4),
     'open': ([('hihat_14/open/cl', 1.0)], 'hihat_14/open/oh', 'ht_open', 6, 'cym', 1.4),
     'chik': ([('hihat_14/chik/cl', 1.0)], 'hihat_14/chik/oh', 'ht_chik', 5, 'cym', .3),
     'ride': ([('ride_22/rd/cl', 1.0)], 'ride_22/rd/oh', 'rd', 10, 'cym', 2.2),
     'bell': ([('ride_22/bl/cl', 1.0)], 'ride_22/bl/oh', 'rd_bl', 4, 'cym', 1.8),
     'wash': ([('ride_22/ed/cl', 1.0)], 'ride_22/ed/oh', 'rd_ed', 4, 'cym', 3.5),
     'crash': ([('crash_17/cr/cl', .8)], 'crash_17/cr/oh', 'cr', 5, 'cym', 4.0),
     'crash2': ([('crash_sizzle_17/cr/cl', .8)], 'crash_sizzle_17/cr/oh', 'crs', 6, 'cym', 4.0),
     'china': ([('china_18/cn/cl', .8)], 'china_18/cn/oh', 'cn', 5, 'cym', 2.6),
     'stack': ([('stack_3_layer/ed/cl', 1.0)], 'stack_3_layer/ed/oh', 'st_ed', 6, 'cym', .8),
    }
    def __init__(self, n, seed, feel=.0028, bright=0):
        self.n, self.r, self.feel = n, rng(f'drums {seed}'), feel
        self.bus = {k: np.zeros((n, 2) if k in ('oh', 'cym', 'toms') else n, F) for k in ('kick', 'snare', 'toms', 'cym', 'oh')}; self.rr = {}; self.hits = []

    def hit(self, t, name, vel=1.0, pan=None, tight=False, ring=None):
        close, oh, stem, top, bus, sec = self.P[name]; t = t+(0 if tight else float(self.r.normal(0, self.feel))); vel = float(np.clip(vel*(1 if tight else self.r.uniform(.94, 1.04)), .03, 1.15))
        v = int(np.clip(round(1+(top-1)*min(1, vel)**.85), 1, top)); fs = self.layer(close[0][0], stem, v)
        if not fs: v = min(range(1, top+1), key=lambda q: abs(q-v)+(9 if not self.layer(close[0][0], stem, q) else 0)); fs = self.layer(close[0][0], stem, v)
        j = self.rr.get((name, v), int(self.r.integers(len(fs)))) % len(fs); self.rr[(name, v)] = j+1; self.hits.append((t, name, vel, pan, ring, fs[j].split('/')[-1]))

    PAN = {'rack': -.35, 'mid': -.05, 'floor': .4, 'low': .55, 'hat': -.4, 'hatl': -.4, 'sizzle': -.4, 'open': -.4, 'chik': -.4, 'ride': .4, 'bell': .4, 'wash': .45, 'crash': -.5, 'crash2': .55, 'china': .65, 'stack': -.6}

    def layer(self, folder, stem, v):
        fs = [f for f in listing(self.R+folder) if f'/{stem}_vl{v}_rr' in f]; return fs

    def render(self, pre=0.0, loop=None):
        ev = [(h[0]+pre, *h[1:]) for h in self.hits]
        if loop: ev += [(h[0]-loop, *h[1:]) for h in ev if h[0]-loop > -4]+[(h[0]+loop, *h[1:]) for h in ev if h[0] < pre+.05]
        for t, name, vel, pan, ring, fn in ev:
            close, oh, stem, top, bus, sec = self.P[name]; i0 = int(round(t*SR)); c = max(0, -i0); i0 = max(0, i0); Lf = int((ring or sec)*SR); L = min(Lf, self.n-i0+c); Lf = Lf if loop else L; g = .82+.18*vel      # in a loop, a hit cut by the end of the buffer must not fade early
            if L <= c: continue
            fade = lambda y: y*np.minimum(1, (Lf-np.arange(len(y)))/(.35*Lf)).astype(F).reshape(-1, *([1]*(y.ndim-1)))
            hat = name in ('sizzle', 'open', 'hatl', 'china'); RG = RING_CHINA if name == 'china' else RING
            for folder, cg in close:
                x = fade(smp(self.R+folder+'/'+fn)[:L])*(cg*g); x = eq(x, *RG) if hat else x; x = x[c:]; p = self.PAN.get(name, 0) if pan is None else pan; b = self.bus[bus]
                if b.ndim == 2: b[i0:i0+len(x)] += x[:, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)
                else: b[i0:i0+len(x)] += x
            x = fade(smp(self.R+oh+'/'+fn)[:L])*g; x = eq(x, *RG) if hat else x; x = x[c:]; self.bus['oh'][i0:i0+len(x)] += two(x)
        return self.bus

    def mix(self, style='punk', kick=0, snare=0, toms=0, cym=0, oh=0, room=0, t60=.55):
        """Bus processing. Gains in dB on top of the style."""
        b = self.bus
        k = eq(b['kick'], ('hp', 32), ('pk', 66, 3, 1.0), ('ls', 45, -4), ('pk', 340, -7, .9), ('pk', 3300, 8, .8), ('hs', 7000, 2))
        k = comp(k, -16, 4, 9, 70, 4, 4); k = np.tanh(k*1.5)*.72
        s = eq(b['snare'], ('hp', 95), ('pk', 195, 4, 1.1), ('pk', 520, -4, 1.4), ('pk', 2600, 3, .8), ('hs', 6500, 4))
        s = comp(s, -20, 4, 6, 90, 4, 5); s = np.tanh(s*1.6)*.72
        t = eq(b['toms'], ('hp', 50), ('pk', 95, 4, .9), ('pk', 420, -7, .9), ('pk', 3400, 5, .8)); t = np.tanh(comp(t, -18, 3.5, 10, 130, 4, 5)*1.4)*.75
        c = eq(b['cym'], ('hp', 320), ('pk', 700, -3, 1), ('hs', 8000, 2)); o = eq(b['oh'], ('hp', 110), ('pk', 380, -4, .9), ('hs', 7500, 2.5))
        dry = np.zeros((self.n, 2), F)
        dry += (k*db(kick-1.0))[:, None]; dry += (s*db(snare-1.5))[:, None]; dry += t*db(toms-.5); dry += c*db(cym-9); dry += o*db(oh-6)
        rm = conv(eq(o*.8+(k*.15+s*.45)[:, None]+t*.45, ('hp', 90), ('lp', 7800)), reverb_ir('room', t60, 7)); rm = comp(rm, -34, 8, 2.5, 110, 4, 14); rm = np.tanh(rm*1.3)*.7
        y = dry+rm*db(room-11)
        par = comp(y, -30, 10, 1.5, 85, 4, 12); y = y*.82+np.tanh(par)*.26
        return np.tanh(y*1.05).astype(F)


# ------------------------------------------------------------------ colour
def tape(x, drive=1.4, wow=.0, seed=0, hiss=0.0, lp=13000):
    y = np.tanh(eq(x, ('ls', 90, 1.5))*drive)/math.tanh(drive)*.98; y = eq(y, ('lp', lp))
    return y.astype(F)


def wobble(x, depth_ms, rate, L=None, extra=()):
    """Tape wow. rate in whole cycles per loop when L (samples) is given, so the loop still meets itself."""
    n = len(x); t = np.arange(n)/SR; w = np.zeros(n)
    for d, r in ((depth_ms, rate), *extra): w += d*(1+np.sin(TAU*(r/(L/SR) if L else r)*t))/2
    pos = np.arange(n)-w*SR/1000; pos = np.maximum(pos, 0); out = np.zeros_like(two(x))
    for c in range(2): q = np.zeros(n, F); _read(np.ascontiguousarray(two(x)[:, c]), pos, q); out[:, c] = q
    return out if x.ndim == 2 else out[:, 0]


def crackle(n, seed, dens=9, big=.4):
    r = rng(f'crackle {seed}'); y = np.zeros(n)
    for k in r.integers(0, n-400, int(dens*n/SR)): L = int(r.uniform(6, 60)); y[k:k+L] += r.normal(size=L)*np.exp(-np.arange(L)/(L/4))*r.uniform(.05, 1)**2.5
    for k in r.integers(0, n-3000, int(big*n/SR)): L = 1400; y[k:k+L] += np.sin(TAU*r.uniform(90, 260)*np.arange(L)/SR)*np.exp(-np.arange(L)/260)*r.uniform(.2, .7)
    return eq(y.astype(F), ('hp', 120), ('lp', 7000))


def chorus(x, rate=.7, depth=2.6, base=9, mix=.5):
    m = x if x.ndim == 1 else x.mean(1); n = len(m); t = np.arange(n)/SR; out = np.zeros((n, 2), F); m = np.ascontiguousarray(m.astype(F))
    for c, ph in ((0, 0), (1, np.pi/2)):
        q = np.zeros(n, F); _read(m, np.maximum(0, np.arange(n)-(base+depth*np.sin(TAU*rate*t+ph))*SR/1000), q); out[:, c] = m*(1-mix)+q*mix
    return out*1.2


def flange(x, rate, lo=.2, hi=6.5, fb=.6, phase=0.0, tri=True):
    m = np.ascontiguousarray((x if x.ndim == 1 else x.mean(1)).astype(F)); t = np.arange(len(m))/SR; u = (t*rate+phase) % 1
    s = np.abs(2*u-1) if tri else .5+.5*np.cos(TAU*u); return _flange(m, (lo*(hi/lo)**s*SR/1000).astype(F), fb)


@njit(cache=True, fastmath=True)
def _flange(x, d, fb):
    n = len(x); b = np.zeros(4096, x.dtype); y = np.empty_like(x)
    for i in range(n):
        p = i-d[i]; k = int(math.floor(p)); f = p-k
        v = b[k & 4095]*(1-f)+b[(k+1) & 4095]*f if k >= 0 else 0.0
        b[i & 4095] = x[i]+fb*v; y[i] = .7*(x[i]+v)
    return y


def echo(x, sec, fb=.35, wet=.3, lp=3500, taps=5, pingpong=True):
    x = two(x); out = np.zeros_like(x); d = int(sec*SR); y = eq(x, ('hp', 250), ('lp', lp)); g = wet
    for k in range(1, taps+1):
        z = y[:, ::-1] if pingpong and k % 2 else y; out[k*d:] += g*z[:len(x)-k*d]; g *= fb; y = eq(y, ('lp', lp))
    return out


def pan(x, p): return x[:, None]*np.array([math.cos((p+1)*np.pi/4), math.sin((p+1)*np.pi/4)], F)*1.25


# ------------------------------------------------------------------ metering and files
def lufs(x):
    x = two(x); p = sum(M.k_weighted(x[:, c].astype(float), SR)**2 for c in (0, 1)); b, h = 19200, 4800
    if len(p) < b: p = np.r_[p, np.zeros(b-len(p))]
    c = np.r_[0, np.cumsum(p)]; ms = (c[b::h]-c[:-b:h])/b; g = ms[ms > 1e-7]
    if not len(g): return -70., -70.
    g2 = g[g > g.mean()*.1]; return float(-.691+10*np.log10(g2.mean())), float(-.691+10*np.log10(ms.max()))


def peakdb(x): return 20*math.log10(float(np.max(np.abs(x)))+1e-9)


def write_wav(path, x):
    sf.write(str(path), np.round(np.clip(x, -1, 1)*32767).astype(np.int16), SR, subtype='PCM_16')


def meta(path, folder=False):
    import uuid
    p = Path(str(path)+'.meta')
    if p.exists(): return
    g = uuid.uuid5(uuid.NAMESPACE_URL, 'speed:v030:audio:'+str(Path(path).relative_to(ROOT))).hex
    p.write_text('fileFormatVersion: 2\nguid: '+g+'\n'+('folderAsset: yes\n' if folder else '')+'DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')
