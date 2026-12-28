"""0.3.0 one-shots and loops. Usage: run.sh sfx30.py <group|name> [...] [--sheet out.png] [--dry]
Each cue is a function; the registry holds name, takes, loudness (400 ms momentary LUFS) and whether it loops."""
import json, sys, time
from concurrent.futures import ProcessPoolExecutor
from band30 import *
from band30 import _read
OUT = SA/'SpeedAudio'
CUES = {}      # name -> (func, takes, lufs, loop, group)


def cue(name, takes=1, level=-18, group='', loop=False):
    def deco(f): CUES[name] = (f, takes, level, loop, group); return f
    return deco


# ------------------------------------------------------------------ building blocks
def ns(s): return int(round(s*SR))
def buf(s): return np.zeros(ns(s), F)
def add(x, at, y, g=1.0):
    y = y if y.ndim == 1 else y.mean(1); i = int(round(at*SR)); j = max(0, -i); i = max(0, i); n = min(len(y)-j, len(x)-i)
    if n > 0: x[i:i+n] += g*y[j:j+n]
    return x
def env(n, a=.002, r=.03): t = np.arange(n)/SR; return (np.minimum(1, t/a)*np.minimum(1, (n/SR-t)/r)).astype(F)
def noise(r, n, lo, hi): y = sig.sosfilt(sig.butter(2, [lo, min(hi, 22000)], 'bandpass', fs=SR, output='sos'), r.normal(size=n)); return (y/y.std()).astype(F)
def cn(r, n, lo, hi):
    """Noise whose end runs into its start."""
    X = np.fft.rfft(r.normal(size=n)); f = np.maximum(np.fft.rfftfreq(n, 1/SR), .5); y = np.fft.irfft(X/np.sqrt(1+(lo/f)**4)/np.sqrt(1+(f/hi)**4), n); return (y/y.std()).astype(F)
def seamless(y, N, k=1440):
    """y holds the loop at least twice. Keep the last pass, and lead its last 30 ms into what really came before it."""
    x = y[-N:].copy(); w = (.5-.5*np.cos(np.pi*np.arange(k)/k)).astype(F); x[-k:] = x[-k:]*(1-w)+y[-N-k:-N]*w; return x
def sweep(dur, f0, f1, k=8, a=.002, d=6): t = tv(dur); f = f1+(f0-f1)*np.exp(-k*t); return (np.sin(TAU*np.cumsum(f)/SR)*np.exp(-d*t)*np.minimum(1, t/a)).astype(F)


def axe(notes, dur, kind='crunch', seed=0, tail=.06, gain=1.0, takes=2, cabinet=None):
    """notes: [(t, [midi...], len, vel, art, {kwargs})]. Two guitars, two amps, summed to mono."""
    out = 0; n = ns(dur+tail)
    for k in range(takes):
        s = Strings('green' if (k+seed) % 2 == 0 else 'black', n, f'{seed}-{k}', detune=(-1)**k*3, feel=.0015)
        for t, ms, L, v, art, *kw in notes:
            kw = kw[0] if kw else {}
            if len(ms) > 1: s.chord(t+.002, ms, L, v, art, spread=.0028, **kw)
            else: s.note(t+.002, ms[0], L, v, art, **kw)
        out = out+amp(s.render(), kind, gain, seed*7+k, cabinet)
    return out*(.6 if takes > 1 else .8)


def P(root): m = midi(root); return [m, m+7, m+12]
def drums(hits, dur, seed=0, **mix):
    k = Kit(ns(dur), seed)
    for h in hits: k.hit(h[0], h[1], h[2], tight=True, ring=(h[3] if len(h) > 3 else None))
    k.render(); return k.mix(**{'room': 2, 't60': .6, **mix}).mean(1)*1.25


def shards(r, dur, n=40, lo=900, hi=6500, d=(.006, .05), spread=.35, body=None):
    """Broken bits: short inharmonic pings thinning out in time. No two pitches line up, so it never chimes."""
    x = buf(dur)
    for _ in range(n):
        at = min(dur-.02, r.exponential(spread*.45)); f = math.exp(r.uniform(math.log(lo), math.log(hi))); L = int(r.uniform(*d)*6*SR); t = np.arange(L)/SR; tau = L/SR/6
        y = sum(np.sin(TAU*f*q*t+r.uniform(0, 6))*np.exp(-t/(tau/q**.5)) for q in (1, 1.47+r.uniform(-.1, .1), 2.09+r.uniform(-.2, .2)))
        add(x, at, (y*r.uniform(.2, 1)*math.exp(-at*3)).astype(F), .12); add(x, at, noise(r, ns(.006), 1500, 9000)*env(ns(.006), .0003, .004), .08*r.uniform(.2, 1))
    return x


def metal(path, semi=0, dur=1.0):
    x = smp(path); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(abs(x) > .05*abs(x).max())); n = ns(dur); y = np.zeros(n, F); _read(np.ascontiguousarray(x[max(0, on-20):]).astype(F), np.arange(n)*2**(semi/12), y)
    return norm(y*env(n, .0005, min(.1, dur/3)))
VM = 'vcsl_metal/Idiophones/Struck Idiophones/'
def anvil(k=1, v=3, semi=0, dur=.8): return metal(VM+f'Anvil/Anvil_Hit{k}_v{v}_rr1_Mid.wav', semi, dur)
def brake(k=1, v=3, semi=0, dur=.8): return metal(VM+f'Brake Drum/'+('BrakeDrum1_Hammer_v%d_rr1_Mid.wav' % v if k == 1 else 'BrakeDrum2_Hammer3_v%d_rr1_Mid.wav' % v), semi, dur)
def ork(name, semi=0, dur=None):
    x = smp(f'orks/samples/misc/{name}.wav'); x = x if x.ndim == 1 else x.mean(1); on = int(np.argmax(abs(x) > .05*abs(x).max())); L = int(min((len(x)-on)/2**(semi/12), (dur or 9)*SR)); y = np.zeros(L, F); _read(np.ascontiguousarray(x[on:]).astype(F), np.arange(L)*2**(semi/12), y); return norm(y*env(L, .002, .03))


def gang(name, r, n=7, spread=.02, semi=(-4, 3), dur=.5):
    x = buf(dur+.4)
    for k in range(n): add(x, abs(r.normal(0, spread)) if k else 0, ork(f'{name}_rr{1+k%3}', r.uniform(*semi), dur), r.uniform(.5, 1))
    x = np.tanh(norm(eq(x, ('hp', 160), ('pk', 1600, 5, .8), ('lp', 7000)), 2.2)); return norm(x+.35*verb(x, 'room', .5, .8, 3).mean(1))


def howl(dur, m, r, vib=.12, bloom=.25, start=None):
    """Amp feedback: one harmonic wins and grows, with a slow drift, then goes through the lead amp."""
    n = ns(dur); t = np.arange(n)/SR; semi = m+vib*np.sin(TAU*5.1*t+r.uniform(0, 6))*np.minimum(1, t/.5)+(0 if start is None else (start-m)*np.exp(-t/.09)); ph = TAU*np.cumsum(hz(semi))/SR
    y = np.sin(ph)+.35*np.sin(2*ph+.4)*(.6+.4*np.sin(TAU*.7*t))+.12*np.sin(3*ph)+.06*noise(r, n, 500, 4000); y *= 1-np.exp(-t/bloom) if bloom else 1
    return amp((y*.35).astype(F), 'lead', 1, 5)


def jet(dur, r, rate=.6, lo=.25, hi=6, fb=.72, phase=0., shape=None):
    n = ns(dur); x = noise(r, n, 120, 9000)*.6+noise(r, n, 60, 400)*.6; y = flange(x*(1 if shape is None else shape), rate, lo, hi, fb, phase); return norm(eq(y, ('hp', 70), ('pk', 900, 4, .6), ('lp', 9000)))


def stopdown(x, at, dur, hold=0.0):
    """Tape stop: speed falls to zero over dur seconds starting at 'at'."""
    n = len(x); t = np.arange(n)/SR; v = np.where(t < at, 1, np.clip(1-(t-at)/dur, 0, 1)**.8); pos = np.cumsum(v); y = np.zeros(n, F); _read(x.astype(F), pos, y); return y*np.where(t < at, 1, np.clip(v*3, 0, 1)).astype(F)


def scratch(src, moves, dur):
    """Hand on the record: moves = [(sec, position in source sec)...] with straight strokes between."""
    t = tv(dur); p = np.interp(t, [a for a, _ in moves], [b for _, b in moves]); p = sig.sosfiltfilt(sig.butter(1, 90, fs=SR, output='sos'), p); y = np.zeros(len(t), F); _read(src.astype(F), np.maximum(p, 0)*SR, y)
    v = np.abs(np.gradient(p)*SR); return y*np.clip(v*1.5, 0, 1).astype(F)


def hit_bus(x, drive=1.3, thr=-14, grit=0.0):
    """Glue and dirt. grit: the low end pushed through a small overdriven speaker, so weight survives on a headset strap."""
    if grit: x = x+grit*eq(np.tanh(eq(x, ('lp', 420), ('hp', 45))*5).astype(F), ('hp', 190), ('lp', 2600), ('pk', 380, 4, .8))
    return np.tanh(comp(x, thr, 3, 22, 90, 4, 3)*drive).astype(F)


def punch(x, hold=.05, fall=.22, floor=.5):
    """Everything lands, then the sustain steps back so the hit is what you remember."""
    t = np.arange(len(x))/SR; return x*(floor+(1-floor)*np.exp(-np.maximum(0, t-hold)/fall)).astype(F)


# ------------------------------------------------------------------ HEAT and WARP
@cue('heat_step', 3, -18.5, 'heat')
def heat_step(i, r):
    x = buf(.62); up_ = .13+.012*i; root = ['E2', 'G2', 'F#2'][i]
    add(x, 0, amp(scrape(up_+.03, 3+i, 700, 3600+300*i), 'crunch', 1.4, i), 1.5); m = midi(root)
    add(x, up_, axe([(0, [m, m+7], .30, 1, 'mute')], .42, 'hardcore', 10+i), 2.2); add(x, up_, drums([(0, 'kick', .9), (0, 'floor', .5, .35)], .45, i), .8)
    return hit_bus(x)


@cue('heat_full', 2, -16, 'heat')
def heat_full(i, r):
    x = buf(1.35); q = .088; a = .10; m = midi(['E2', 'D2'][i])
    add(x, 0, amp(scrape(a+.03, 8+i, 900, 4200), 'crunch', 1.4, i), 1.3)
    add(x, a, axe([(0, [m, m+7], .08, 1, 'mute'), (q, [m, m+7], .08, .9, 'mute'), (2*q, [m, m+7], .08, .95, 'mute'), (3*q, [m, m+7, m+12, m+19], .82, 1, 'open', {'bend': [(0, 0), (.45, 0), (.8, .25)]})], 1.2, 'hardcore', 20+i, takes=3), 1.5)
    add(x, a, drums([(0, 'kick', 1), (q, 'snare', .7), (2*q, 'snare', .85), (3*q, 'kick', 1.1), (3*q, 'floor', .9), (3*q, 'rimshot', 1), (3*q, 'crash', .9, 1.0)], 1.2, i, kick=2), 2.0)
    add(x, a+3*q, howl(.85, m+31, r, bloom=.22), .55); k = ns((a+3*q+.80)); x[k:] *= np.exp(-np.arange(len(x)-k)/(.018*SR)).astype(F)      # hands on the strings: it stops, ready
    return hit_bus(x, 1.3, grit=.25)


@cue('warp_go', 2, -10.8, 'warp')
def warp_go(i, r):
    d = 2.2; x = buf(d); m = midi(['D2', 'E2'][i]); t = tv(d)
    big = axe([(0, [m, m+7, m+12, m+19], d, 1, 'open', {'bend': [(0, -.4), (.05, 0), (d, 0)]})], d, 'hardcore', 30+i, takes=4)+.7*axe([(0, [m, m+7, m+12], d, 1, 'open')], d, 'saw', 40+i)
    add(x, 0, punch(big, .07, .55, .34), 1.25)
    k = drums([(0, 'kick', 1.15), (0, 'kickring', 1.1), (0, 'low', 1.1), (0, 'floor', 1.1), (0, 'rimshot', 1.1), (0, 'crash', 1.1, 2.5), (0, 'crash2', 1.1, 2.5), (.002, 'china', 1, 2.2)], d, 7+i, room=7, t60=1.1, kick=3, cym=2); add(x, 0, k, 3.2)
    add(x, 0, np.tanh(sweep(d, 165, 36, 10, .001, 2.2)*2.4), .85)                                                # the floor drops out
    burn = jet(d, r, .52, .2, 7.5, .78, .15)*(np.exp(-t*1.25)*(1-np.exp(-t/.05))).astype(F); add(x, 0, burn, .8)     # the engine lights
    n = ns(.09); add(x, 0, noise(r, n, 500, 13000)*np.exp(-np.arange(n)/(.018*SR)).astype(F), .5); add(x, .12, howl(d-.15, m+36, r, .2, .5), .16)
    return hit_bus(x, 1.25, -8, .35)*np.minimum(1, (d-t)/1.25).astype(F)**1.4


@cue('warp_loop', 1, -18.5, 'warp', loop=True)
def warp_loop(i, r):
    """Four seconds held wide open: an engine roar, one string picked as fast as a hand can go, and the amp howling over it."""
    L, pre = 4.0, 4.0; n = ns(L+pre); N = ns(L); t = np.arange(n)/SR
    roar = np.tile(cn(r, N, 90, 1900), 2)*(1+.35*np.sin(TAU*np.round(31*L)/L*t))+.5*np.tile(cn(r, N, 300, 5200), 2); roar = np.tanh(roar*1.3); x = eq(flange(roar, .5, .3, 5.5, .62, 0, tri=False), ('pk', 520, 5, .8), ('lp', 5200))
    s = Strings('green', n, 'warploop', feel=0); s2 = Strings('black', n, 'warploop2', detune=5, feel=0); hits = [(k, .72+.28*(k % 4 == 0)) for k in range(48)]
    for k, v in hits+[(k+48, v) for k, v in hits]:
        for q in (s, s2): q.note(k/12, 40, 1/12, v, 'open', string=0); q.note(k/12+.002, 47, 1/12, v, 'open', string=1)
    g = amp(s.render(), 'saw', 1, 3)+amp(s2.render(), 'hardcore', 1, 4); ph = lambda m: TAU*np.round(hz(m)*L)/L*t; w = .5+.5*np.sin(TAU*t/4)
    f = np.sin(ph(76)+.9*np.sin(TAU*5*t))*w+.8*np.sin(ph(81)+.7*np.sin(TAU*5.25*t))*(1-w); fb = amp((f*.3).astype(F), 'lead', 1, 4)
    rum = np.tile(cn(r, N, 38, 120), 2)*(.7+.3*np.sin(TAU*12*t))*.12; x = norm(x)*.30+g*.95+fb*.42+rum; return seamless(np.tanh(comp(x.astype(F), -20, 3, 20, 200, 4, 3)*1.15), N)


@cue('warp_end', 1, -16.5, 'warp')
def warp_end(i, r):
    d = 1.25; x = buf(d); g = axe([(0, P('D2')+[midi('A3')], 1.2, 1, 'open')], d, 'hardcore', 50); g = stopdown(g, .06, .62); add(x, 0, g, 2.1)
    j = jet(d, r, .7, .3, 7, .7, .5)*np.exp(-tv(d)*4.2).astype(F); add(x, 0, stopdown(j, .05, .8), .75); add(x, 0, drums([(0, 'kick', 1), (0, 'crash', .7, .5), (.44, 'floor', .7), (.45, 'kick', .75)], d, 3), 1.0)
    return hit_bus(x)


@cue('warp_smash', 3, -13.5, 'warp')
def warp_smash(i, r):
    d = 1.15; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, ['low', 'floor', 'low'][i], 1), (0, 'rimshot', 1), (0, 'stack', 1), (0, 'china', 1, .55), (.07, 'stack', .6), (.13+.02*i, 'floor', .55)], d, 11+i, room=5), 1.7)
    add(x, 0, brake(1+i % 2, 3, [-5, -3, -8][i], .5), .34); add(x, .012, anvil(1+i, 3, [-9, -4, -12][i], .35), .2)
    add(x, .004, shards(r, 1.05, 110, 600, 7500, (.004, .03), .62), 3.2); [add(x, a, brake(1+k % 2, 1+k % 3, r.uniform(-9, 5), .25)*np.exp(-tv(.25)*14).astype(F), .22*math.exp(-a*1.5)) for k, a in enumerate(r.uniform(.08, .75, 7))]; wood = noise(r, ns(.3), 250, 2600)*np.exp(-np.arange(ns(.3))/(.045*SR)).astype(F)
    add(x, 0, wood, .24); [add(x, a, wood[:4000]*env(4000, .0004, .04), .3*math.exp(-a)) for a in r.uniform(.05, .6, 9)]
    add(x, 0, axe([(0, [38+i, 45+i, 51+i], .16, 1, 'open')], .3, 'saw', 60+i), 1.5); add(x, 0, np.tanh(sweep(.5, 170, 45, 14, .001, 9)*2), .5)
    return hit_bus(x, 1.5, grit=.4)


@cue('warp_ram', 3, -13.5, 'warp')
def warp_ram(i, r):
    d = .8; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, 'kickring', 1, .5), (0, ['floor', 'low', 'mid'][i], 1), (.0, 'snare', .7), (.055, 'floor', .5)], d, 21+i, room=3), 1.7)
    slap = noise(r, ns(.09), 300, 3200)*np.exp(-np.arange(ns(.09))/(.014*SR)).astype(F); add(x, 0, slap, .42); add(x, .003, np.tanh(sweep(.34, 230, 58, 22, .001, 11)*2.4), .55)
    add(x, .018, ork(['ugh_rr1', 'ugh_rr2', 'ugh_rr3'][i], -3+i, .4), .30); add(x, 0, axe([(0, [40, 47], .1, 1, 'x'), (.05, [38, 45], .16, 1, 'mute')], .35, 'hardcore', 70+i), 1.6)
    return hit_bus(x, 1.5, grit=.7)


@cue('warp_deflect', 2, -16.5, 'warp')
def warp_deflect(i, r):
    d = .5; x = buf(d); add(x, 0, anvil(1+i, 3, 2-5*i, .22)*np.exp(-tv(.22)*13).astype(F), .5); add(x, 0, brake(2, 3, 4, .16), .3); add(x, .006, amp(scrape(.24, 14+i, 5200, 1100), 'crunch', 1.5, i), 1.7)
    add(x, 0, drums([(0, 'rimshot', .9), (0, 'bell', .8, .22), (0, 'kick', .7)], d, 31+i, room=0), 1.0); return hit_bus(x, 1.4)


# ------------------------------------------------------------------ kills: one drummer, eight hits, each heavier than the last
@cue('kill_drum', 8, -18, 'kills')
def kill_drum(i, r):
    H = [([(0, 'stick', 1), (0, 'rimshot', .55, .25)], .38, dict(room=-2, t60=.35)),
         ([(0, 'rimshot', 1), (0, 'snare', .9)], .55, dict(room=0, t60=.45)),
         ([(0, 'rack', 1), (0, 'snare', .45)], .75, dict(room=1, t60=.5, toms=2)),
         ([(0, 'floor', 1.1), (0, 'kick', .5), (0, 'snare', .4, .3)], .95, dict(room=2, t60=.55, toms=2)),
         ([(0, 'rack', 1), (0, 'rimshot', .5), (.095, 'low', 1.1), (.095, 'floor', .9)], 1.15, dict(room=3, t60=.6, toms=2)),
         ([(0, 'kick', 1.1), (0, 'kickring', 1, .8), (0, 'floor', 1.1), (0, 'low', 1), (0, 'rimshot', .55, .3)], 1.2, dict(room=5, t60=.65, kick=2, toms=1)),
         ([(0, 'kick', 1.1), (0, 'kickring', 1, 1), (0, 'low', .9), (0, 'crash', 1.05, 1.6), (0, 'china', .7, .9)], 1.7, dict(room=4, t60=.8, kick=3)),
         ([(0, 'kick', 1.1), (0, 'kickring', 1, 1), (0, 'rimshot', 1.05), (0, 'floor', 1.1), (0, 'low', 1.1), (0, 'crash', 1.1, 2), (0, 'crash2', 1.1, 2), (0, 'china', 1, 1.4)], 2.1, dict(room=6, t60=1.0, kick=3, snare=1))][i]
    hits, d, mx = H; x = drums(hits, d, 41, **mx)*1.6
    if i >= 2: add(x, 0 if i != 4 else .095, np.tanh(sweep(.5, [0, 0, 190, 150, 140, 135, 130, 120][i], [0, 0, 92, 74, 58, 50, 44, 38][i], 18, .001, 9-.6*i)*2), [0, 0, .12, .2, .28, .36, .42, .5][i])
    if i >= 5: add(x, 0, axe([(0, [40-(i-5), 47-(i-5)], .10+.05*(i-5), 1, 'mute' if i < 7 else 'open')], .5, 'hardcore', 80+i), [1.1, 1.4, 2.0][i-5])
    x = hit_bus(x, 1.15+.05*i, -12, [.15, .2, .45, .7, .75, .8, .6, .5][i]); return x*np.minimum(1, (d-tv(d))/(.3*d)).astype(F)
KILL_LEVEL = [-20.8, -19.6, -18.2, -17.5, -16.6, -15.6, -14.4, -12.8]


# ------------------------------------------------------------------ grooves
@cue('groove_ride', 1, -23, 'groove', loop=True)
def groove_ride(i, r):
    L = 3.6; N = int(L*SR); t = np.arange(2*N)/SR; rev = TAU*t/1.8                                             # 33 1/3 rpm: two turns a loop
    air = np.tile(cn(r, N, 180, 5200), 2); x = eq(flange(air, 1/3.6, .4, 3.4, .45, 0, tri=False), ('pk', 700, 4, .7), ('lp', 6000))*(.16+.05*np.sin(rev)+.03*np.sin(2*rev+1)).astype(F)
    tick = crackle(N, 'ride', 26, 1.4); w = np.zeros(N, F); [add(w, a, noise(r, 900, 500, 3500)*env(900, .0005, .016), .5) for a in (.21, 2.01, .27, 2.07)]; x += np.tile(tick*.8+w*.35, 2)
    lines = np.tile(cn(r, N, 1400, 4200), 2)*(.5+.5*np.sin(TAU*np.round(38*L)/L*t))**3*.07                      # the wall of the groove going past the needle
    hum = (np.sin(TAU*60*t)+.5*np.sin(TAU*120*t+.4)+.3*np.sin(TAU*180*t))*.035; rum = np.tile(cn(r, N, 35, 160), 2)*(.1+.04*np.sin(rev))
    return np.tanh((x+lines+hum+rum)*1.4).astype(F)[N:]


def riffbed(seed, root=40, r=None):
    """Something on the disc for a hand to scratch: a shout, a chord and a snare from some lost record."""
    y = buf(.96); add(y, 0, axe([(0, [root, root+7, root+12], .9, 1, 'open')], .9, 'crunch', 90+seed), 1.2); add(y, 0, gang('ay', rng(f'bed{seed}'), 6, .012, (-3, 5), .8), .55); add(y, 0, drums([(0, 'snare', .9), (.25, 'open', .8, .5)], .9, 90+seed), .9); n = len(y)
    return eq(np.tanh(y*1.6), ('hp', 160), ('lp', 6500))+.10*noise(rng(f'dust{seed}'), n, 900, 7000)


@cue('groove_lock', 2, -18.5, 'groove')
def groove_lock(i, r):
    d = .62; x = buf(d); add(x, 0, drums([(0, 'stick', .9), (0, 'kick', .75)], d, 51+i, room=-3), .9); s = scratch(riffbed(i), [(0, .02), (.075, .30), (.135, .16+.03*i), (.21, .5), (.6, .74)], d)
    add(x, .012, eq(s, ('hp', 160)), 1.0); add(x, 0, crackle(ns(.5), 'lock%d' % i, 60, 2)*np.exp(-tv(.5)*5).astype(F), .5-.3*i); add(x, .21, axe([(0, [40+3*i, 47+3*i], .24, 1, 'mute' if i == 0 else 'open')], .36, 'crunch', 95+i), 1.4+.5*i)
    add(x, .21, drums([(0, 'kick', .9)], .38, 52), .7); return hit_bus(x)


@cue('groove_rival', 2, -17, 'groove')
def groove_rival(i, r):
    d = .85; x = buf(d); s = scratch(riffbed(5+i, 38), [(0, .30), (.05, .02), (.11, .34), (.16, .08), (.25, .55), (.8, .8)], d); add(x, 0, eq(s, ('hp', 160)), 1.1)
    add(x, 0, drums([(0, 'snare', .8), (.25, 'kick', 1), (.25, 'rimshot', .9), (.25, 'open', .8, .4)], d, 55+i), 1.1)
    m = 38+2*i; add(x, .25, axe([(0, [m, m+7, m+12], .42, 1, 'open', {'slide': -5})], .6, 'saw', 98+i), 2.0); return hit_bus(x, 1.4)


# ------------------------------------------------------------------ pedals
def stomp(r, i=0):
    """A footswitch: latch, chassis, and the click coming back."""
    x = buf(.16); add(x, 0, anvil(1+i % 3, 2, -14+2*i, .08)*np.exp(-tv(.08)*60).astype(F), .5); n = ns(.012); add(x, 0, noise(r, n, 900, 7000)*env(n, .0002, .010), .22); add(x, .046, noise(r, n//2, 1800, 8000)*env(n//2, .0002, .005), .12)
    add(x, 0, sweep(.12, 260, 120, 40, .0008, 38), .7); return x


def buzz(r, d, drive=1.0):
    """A cable finding the jack: mains hum, contact crackle."""
    t = tv(d); h = sum(np.sin(TAU*60*k*t+r.uniform(0, 6))/k**.6 for k in (1, 2, 3, 5, 7, 9, 13)); g = (r.random(len(t)//480+1) > .35).astype(float); g = np.repeat(g, 480)[:len(t)]
    return amp((h*.12*g*drive).astype(F), 'crunch', 1, 9)


@cue('pedal_grab', 3, -17.5, 'pedals')
def pedal_grab(i, r):
    d = .62; x = buf(d); add(x, 0, stomp(r, i), 1.4); add(x, .03, buzz(r, .10), 1.0); m = [40, 38, 43][i]; add(x, .105, axe([(0, [m, m+7, m+12], .26, 1, 'open' if i == 1 else 'mute')], .42, 'crunch', 100+i), 2.0)
    add(x, .105, drums([(0, 'kick', .9), (0, 'snare', .55)], .5, 61+i, room=-1), 1.0); return hit_bus(x)


@cue('pedal_fuzz', 1, -16, 'pedals')
def pedal_fuzz(i, r):
    d = 1.15; x = buf(d); add(x, 0, stomp(r), 1.2); g = axe([(0, [40], .14, 1, 'open'), (.15, [43], .11, 1, 'open', {'bend': [(0, 0), (.1, .5)]}), (.27, [40, 47], .72, 1, 'open', {'bend': [(0, 0), (.25, 0), (.7, -3)]})], 1.1, 'fuzz', 110, takes=2)
    add(x, .02, g, 2.3); add(x, .02, drums([(0, 'kick', .9), (.27, 'kick', 1), (.27, 'floor', .8)], 1, 64), .9); return hit_bus(x, 1.5)*np.minimum(1, (d-tv(d))/.12).astype(F)


@cue('pedal_fuzz_shot', 3, -15.5, 'pedals')
def pedal_fuzz_shot(i, r):
    d = .55; x = buf(d); m = [52, 50, 55][i]; add(x, 0, axe([(0, [m, m+7], .34, 1, 'open', {'bend': [(0, 5), (.04, 0), (.34, -14-i)]})], .48, 'fuzz', 115+i), 2.4)
    add(x, 0, drums([(0, 'kick', 1), (0, 'rimshot', .75)], d, 66+i, room=0), 1.1); add(x, 0, sweep(.3, 1500, 120, 13, .001, 10), .22); return hit_bus(x, 1.6)


@cue('pedal_flanger', 1, -14.5, 'pedals')
def pedal_flanger(i, r):
    d = 1.6; x = buf(d); add(x, 0, stomp(r), .9); t = tv(d); sh = (np.minimum(1, t/.03)*np.exp(-np.maximum(0, t-.35)*2.0)).astype(F); g = axe([(0, [40, 47, 52, 59], 1.8, 1, 'open')], d, 'hardcore', 120)
    add(x, .01, norm(flange(g[:len(t)]+noise(r, len(t), 200, 7000)*.05, .3, .3, 7, .5, .02)*sh), .85); add(x, .01, jet(d, r, .3, .3, 7, .5, .02)*sh, .4)
    add(x, .01, drums([(0, 'kick', 1), (0, 'crash', .95, 1.3)], d, 70), .9); return hit_bus(x, 1.4)*np.minimum(1, (d-t)/.5).astype(F)


@cue('pedal_reverb', 1, -13.5, 'pedals')
def pedal_reverb(i, r):
    d = 1.75; x = buf(d); dry = buf(d); add(dry, 0, axe([(0, [40, 47, 52, 56, 59], .2, 1, 'open')], .3, 'crunch', 125), 1.6); add(dry, 0, drums([(0, 'rimshot', 1), (0, 'kick', 1), (0, 'floor', .9)], .7, 72, room=3), 1.2)
    sp = conv(eq(dry, ('hp', 180), ('lp', 5000)), spring_ir(2)).mean(1); hall = conv(dry, reverb_ir('hall', 1.6, 4)).mean(1); t = tv(d); x += dry+norm(sp, .7)+norm(hall, .55)
    add(x, 0, np.tanh(sweep(1.0, 120, 34, 5, .002, 3.5)*2), .55); push = noise(r, len(t), 90, 1400)*(np.exp(-((t-.09)/.10)**2)).astype(F); x += push*.16; return hit_bus(x, 1.5)*np.minimum(1, (d-t)/.8).astype(F)


@cue('pedal_delay', 1, -16.5, 'pedals')
def pedal_delay(i, r):
    d = 1.5; x = buf(d); s = buf(.3); add(s, 0, axe([(0, [45, 52, 57], .13, 1, 'open'), ], .22, 'crunch', 130), 2.0); add(s, 0, drums([(0, 'rimshot', .9), (0, 'kick', .8)], .3, 74, room=-3), 1.0)
    for k, (lp_, g) in enumerate(((16000, 1), (4200, .74), (2300, .56), (1300, .42))): add(x, k*.235, eq(s, ('lp', lp_), ('hp', 60+90*k)) if k else s, g)      # you, and three of you
    return hit_bus(x)


@cue('pedal_mute', 1, -15.5, 'pedals')
def pedal_mute(i, r):
    d = .85; x = buf(d); g = axe([(0, [40, 47, 52], .8, 1, 'open')], .8, 'hardcore', 135); t = np.arange(len(g))/SR; g = g*np.where(t < .13, 1, np.exp(-(t-.13)/.006)).astype(F); add(x, 0, g, 2.0); add(x, .13, stomp(r, 1), 1.6)
    lo = eq(axe([(0, [40, 47], .5, 1, 'open')], .6, 'crunch', 136), ('lp', 240), ('lp', 240)); add(x, .14, lo*np.exp(-np.arange(len(lo))/(.13*SR)).astype(F), 3.2); add(x, 0, drums([(0, 'kick', 1), (.13, 'kick', 1), (.13, 'floor', .9, .35)], d, 76, room=-6), 1.1)
    add(x, .13, sweep(.45, 420, 40, 9, .002, 7), .5); return hit_bus(x, 1.5)


def scream(d, r, f0=69, f1=88, shape=None):
    t = tv(d); s = f0+(f1-f0)*(t/d)**.7 if shape is None else shape; s = s+.35*np.sin(TAU*7.3*t); ph = TAU*np.cumsum(hz(s))/SR; y = np.sin(ph+.8*np.sin(ph*.5))+.6*np.sin(ph*1.0595+.5)+.25*noise(r, len(t), 900, 5000)
    return amp((y*.3).astype(F), 'fuzz', 1.4, 6)


@cue('pedal_screamer', 1, -13.5, 'pedals')
def pedal_screamer(i, r):
    d = 1.7; x = buf(d); add(x, 0, stomp(r), 1); add(x, .02, scream(1.45, r, 57, 86), 1.6); add(x, .02, axe([(0, [40, 46, 52], 1.4, 1, 'open', {'bend': [(0, 0), (1.4, 5)]})], 1.6, 'saw', 140), 1.9)
    add(x, .02, drums([(0, 'kick', 1), (0, 'china', 1, 1.3), (1.42, 'kick', 1), (1.42, 'rimshot', 1), (1.42, 'floor', 1)], 1.66, 78), 1.2); k = int(1.45*SR); g = np.ones(len(x), F); g[k:] = np.exp(-np.arange(len(x)-k)/(.06*SR)); return hit_bus(x*g, 1.7)


@cue('pedal_screamer_loop', 1, -17, 'pedals', loop=True)
def pedal_screamer_loop(i, r):
    """Something nasty behind you: two strings a semitone apart picked flat out, the whammy bar rocking like a siren."""
    L = 2.0; N = ns(L); n = 2*N; t = np.arange(n)/SR; out = 0; w = .5-.5*np.cos(TAU*2*t)
    for k, g in enumerate(('green', 'black')):
        s = Strings(g, n, f'scr{k}', detune=(-1)**k*4, feel=0)
        for j in range(56): u = (j % 28)/14; b = 2.6*(.5-.5*math.cos(TAU*2*u)); s.note(j/14, 57+b, 1/14, 1 if j % 7 == 0 else .8, 'open', string=2); s.note(j/14+.002, 58+b, 1/14, .9, 'open', string=3)
        out = out+amp(s.render(), 'lead' if k else 'hardcore', 1.2, 6+k)*(.55+.45*w)
        lo = Strings(g, n, f'scrlo{k}', feel=0); [lo.chord(j/7, [40, 46], 1/7*.7, 1 if j % 7 == 0 else .75, 'mute') for j in range(28)]; out = out+amp(lo.render(), 'saw', 1, 8+k)*.9
    return seamless(np.tanh(comp(out.astype(F), -18, 3, 10, 120, 4, 3)*1.2), N)


@cue('pedal_hit', 3, -14.5, 'pedals')
def pedal_hit(i, r):
    d = .85; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, 'rimshot', 1), (0, ['mid', 'floor', 'low'][i], 1), (0, 'stack', .9)], d, 81+i, room=3), 1.5); m = [41, 40, 42][i]
    add(x, 0, axe([(0, [m, m+6, m+13], .5, 1, 'open', {'bend': [(0, 0), (.06, 0), (.5, -7)]})], .7, 'fuzz', 145+i), 2.0); add(x, 0, shards(r, .5, 18, 500, 3500, (.004, .02), .2), .5); return hit_bus(x, 1.6)


@cue('pedal_blocked', 2, -16, 'pedals')
def pedal_blocked(i, r):
    d = .55; x = buf(d); add(x, 0, anvil(2+i, 3, -2-3*i, .3)*np.exp(-tv(.3)*10).astype(F), .55); add(x, 0, drums([(0, 'rimshot', 1), (0, 'kick', .8), (0, 'crash2', .9, .22)], d, 85+i, room=0), 1.1)
    g = axe([(0, [52+i, 59+i], .3, 1, 'open')], .4, 'crunch', 150+i); add(x, 0, g*np.exp(-np.arange(len(g))/(.05*SR)).astype(F), 1.7); return hit_bus(x, 1.4)


# ------------------------------------------------------------------ riffs and the ALL-NIGHTER
def paper(r, d=.16, rip=False):
    n = int(d*SR); t = np.arange(n)/SR; e = np.exp(-t*(16 if rip else 55)); g = np.interp(t, np.linspace(0, d, 40), r.uniform(.2, 1, 40)) if rip else 1
    y = noise(r, n, 700, 9000)*e*g*.3; y = y+(0 if rip else sweep(d, 230, 110, 40, .0006, 45)*.8); return y.astype(F)


@cue('riff_deal', 1, -16.5, 'riffs')
def riff_deal(i, r):
    d = 1.0; x = buf(d)
    for k, (at, tom, m) in enumerate(((0, 'rack', 47), (.16, 'mid', 45), (.32, 'floor', 40))):                         # three posters slap the wall, falling, not rising
        add(x, at, paper(r), 1.0); add(x, at, drums([(0, tom, .95), (0, 'kick', .8), (0, 'snare', .4)], .6, 91+k), 1.1); add(x, at, axe([(0, [m, m+7], .13 if k < 2 else .3, 1, 'mute' if k < 2 else 'open')], .45, 'crunch', 155+k), 1.7)
    return hit_bus(x)


@cue('riff_take', 3, -15, 'riffs')
def riff_take(i, r):
    d = 1.05; x = buf(d); add(x, 0, paper(r, .32, True), 1.4); m = [40, 45, 38][i]; add(x, 0, axe([(0, [m, m+7, m+12], .1, 1, 'open'), (.13, [m+[3, -2, 5][i], m+[10, 5, 12][i], m+[15, 10, 17][i]], .62, 1, 'open')], .9, 'crunch', 160+i, takes=3), 2.0)
    add(x, 0, drums([(0, 'kick', 1), (0, 'rimshot', .9), (.13, 'kick', 1), (.13, 'crash', .9, .7), (.13, 'floor', .7)], d, 95+i), 1.2); k = ns(.76); x[k:] *= np.exp(-np.arange(len(x)-k)/(.02*SR)).astype(F); return hit_bus(x, 1.4)


@cue('riff_duet', 1, -13.8, 'riffs')
def riff_duet(i, r):
    d = 1.7; x = buf(d); low = [(0, P('E2'), .11, 1, 'open'), (.14, P('E2'), .11, 1, 'mute'), (.28, P('G2'), .13, 1, 'open'), (.42, P('A2'), 1.5, 1, 'open')]
    add(x, 0, axe(low, 1.9, 'hardcore', 170, takes=3), 1.6)
    for k, ns in enumerate(([64, 67, 69], [71, 74, 76])): add(x, 0, axe([(0, [ns[0]], .13, 1, 'open'), (.28, [ns[1]], .13, 1, 'open'), (.42, [ns[2]], 1.5, 1, 'open', {'vib': .3})], 1.9, 'lead', 172+k, takes=1), 1.1)      # two leads, a fifth apart
    add(x, 0, drums([(0, 'kick', 1), (0, 'crash', .8, .5), (.14, 'snare', .7), (.28, 'kick', 1), (.28, 'rimshot', .9), (.42, 'kick', 1.1), (.42, 'crash2', 1, 1.4), (.42, 'floor', 1), (.42, 'low', .9)], d, 98, room=4), 1.4)
    add(x, .42, gang('hey', r, 9), .42); return hit_bus(x, 1.5)*np.minimum(1, (d-tv(d))/.5).astype(F)


@cue('riff_shock', 3, -17, 'riffs')
def riff_shock(i, r):
    d = .5; x = buf(d); n = ns(.42); t = np.arange(n)/SR; g = np.repeat(r.random(n//160+1)**1.4, 160)[:n]*np.exp(-t*(7+i)); arc = sum(np.sin(TAU*60*k*t+r.uniform(0, 6)) for k in (2, 3, 4, 6, 9, 11, 14, 19))/4
    add(x, 0, amp((arc*g*.8+noise(r, n, 1500, 9000)*g*.14).astype(F), 'fuzz', 1.5, 11+i), 1.7); add(x, 0, noise(r, n, 2500, 11000)*(g**2).astype(F), .16); add(x, 0, drums([(0, 'rimshot', .8), (0, 'kick', .6)], d, 101+i, room=-4), .8); return hit_bus(x, 1.5)


@cue('riff_fuse', 1, -13.5, 'riffs')
def riff_fuse(i, r):
    d = 1.75; x = buf(d); n = ns(.5); fz = noise(r, n, 2200, 10000)*(np.repeat(r.random(n//120+1), 120)[:n]*np.linspace(.3, 1, n)).astype(F); add(x, 0, fz, .16)
    for k, at in enumerate((.0, .22, .36, .47, .56, .64)):                                                               # the road goes up in a chain, each blast closer
        g = .5+.1*k; add(x, at, drums([(0, 'kick', 1), (0, ['rack', 'mid', 'floor', 'floor', 'low', 'low'][k], 1), (0, 'china' if k == 5 else 'stack', .8, 1.0 if k == 5 else .3)], .9 if k == 5 else .5, 104+k, room=5), g*1.5)
        nb = ns((.2+.06*k)); add(x, at, noise(r, nb, 60, 1800)*np.exp(-np.arange(nb)/(.05*SR+.012*k*SR)).astype(F), .2*g); add(x, at, np.tanh(sweep(.4, 150, 42, 12, .001, 8)*2), .4*g)
    add(x, .64, axe([(0, P('E2'), 1.2, 1, 'open')], 1.1, 'saw', 180), 1.8); return hit_bus(x, 1.7)*np.minimum(1, (d-tv(d))/.5).astype(F)


@cue('riff_chord', 2, -12.8, 'riffs')
def riff_chord(i, r):
    d = 1.35; x = buf(d); m = [40, 38][i]; add(x, 0, axe([(0, [m, m+7, m+12, m+19], d, 1, 'open')], d, 'hardcore', 185+i, takes=4), 1.7); add(x, 0, drums([(0, 'kick', 1.1), (0, 'rimshot', 1), (0, 'crash', 1, 1.4), (0, 'floor', 1)], d, 112+i, room=5), 1.5)
    n = ns(.7); add(x, 0, noise(r, n, 60, 2400)*np.exp(-np.arange(n)/(.09*SR)).astype(F), .32); add(x, 0, np.tanh(sweep(.8, 160, 40, 9, .001, 5)*2), .5); return hit_bus(x, 1.7)*np.minimum(1, (d-tv(d))/.8).astype(F)


@cue('riff_landing', 2, -13.5, 'riffs')
def riff_landing(i, r):
    d = 1.05; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, 'kickring', 1, 1), (0, 'low', 1.1), (0, 'floor', .9)], d, 116+i, room=6, t60=.9), 1.8); add(x, 0, np.tanh(sweep(.9, 130, 32, 8, .001, 4.5)*2.2), .6)
    for a in r.exponential(.16, 26): n = int(r.uniform(.006, .03)*SR); add(x, .02+min(a, .9), noise(r, n, r.uniform(200, 900), r.uniform(1500, 5000))*env(n, .0004, .005), .22*r.uniform(.2, 1)*math.exp(-a*3))
    ring_ = noise(r, ns(.6), 80, 1600); t = tv(.6); add(x, .02, ring_*(np.exp(-((t-.12)/.11)**2)).astype(F), .22); add(x, 0, axe([(0, [38-i, 45-i], .22, 1, 'mute')], .4, 'saw', 190+i), 1.6); return hit_bus(x, 1.6)


@cue('riff_freeze', 1, -16.5, 'riffs')
def riff_freeze(i, r):
    d = 1.5; x = buf(d); g = axe([(0, [45, 52, 57, 60, 64], .5, 1, 'open')], .6, 'crunch', 195); k = ns(.10); fr = g[k:k+4800]; S = abs(np.fft.rfft(fr*np.hanning(4800))); hold = 0; n = int(1.3*SR)           # one instant of the chord, held still
    P0 = [np.fft.irfft(S*np.exp(1j*r.uniform(0, TAU, len(S)))) for _ in range(n//1200+5)]; h = np.zeros(n+6000)
    for j in range(n//1200): h[j*1200:j*1200+4800] += P0[j]*np.hanning(4800)
    h = norm(h[1200:1200+n]).astype(F); add(x, 0, g[:k+400], 1.8); add(x, .09, eq(h, ('hp', 300), ('hs', 2500, 5))*(np.exp(-tv(1.3)*2.2)).astype(F), .5); add(x, .09, stomp(r, 2), 1.2)
    add(x, 0, drums([(0, 'rimshot', .9), (0, 'kick', .9)], .5, 120, room=-2), 1); add(x, .10, noise(r, ns(.5), 3000, 9000)*np.exp(-tv(.5)*9).astype(F), .07); return hit_bus(x)*np.minimum(1, (d-tv(d))/.3).astype(F)


FILLS = [[(0, 'snare', .8), (.5, 'snare', .7), (1, 'rack', 1), (1.5, 'rack', .8), (2, 'floor', 1), (2.5, 'low', 1)],
         [(0, 'floor', 1), (0, 'rimshot', .7), (1, 'floor', .9), (1.5, 'floor', .9), (2, 'rimshot', 1), (2.5, 'rimshot', 1)],
         [(0, 'rimshot', 1), (.75, 'rimshot', .7), (1, 'mid', 1), (1.5, 'floor', .9), (2, 'low', 1), (2.25, 'low', .8), (2.5, 'low', 1)]]
RIFF = [[(3, 40, .45), (3.5, 40, .2, 'mute'), (4, 43, .45), (4.5, 45, 1.3)], [(3, 38, .45), (3.5, 41, .45), (4, 38, .2, 'mute'), (4.5, 44, .5), (5, 43, 1.0)], [(3, 45, .45), (3.5, 45, .2, 'mute'), (4, 40, .9), (5, 41, .3), (5.5, 40, .8)]]


@cue('wave_start', 3, -14, 'riffs')
def wave_start(i, r):
    q = 60/165; d = 6.6*q; x = buf(d); h = [(a*q, n, v) for a, n, v in FILLS[i]]; h += [(3*q, 'crash', 1, 1.6), (3*q, 'kick', 1), (3.5*q, 'kick', .8), (4*q, 'rimshot', 1), (4*q, 'kick', .9), (4.5*q, 'kick', 1), (5*q, 'rimshot', 1), (5.5*q, 'kick', 1), (5.5*q, 'china', .9, .5)]
    add(x, 0, drums(h, d, 124+i, room=3), 1.4); add(x, 0, axe([(a*q, [m, m+7, m+12], L*q, 1, (s[0] if s else 'open')) for a, m, L, *s in RIFF[i]], d, 'hardcore', 200+i, takes=3), 1.5)
    k = int(6.05*q*SR); x[k:] *= np.exp(-np.arange(len(x)-k)/(.03*SR)).astype(F); return hit_bus(x, 1.4)


@cue('wave_clear', 3, -14, 'riffs')
def wave_clear(i, r):
    d = 1.8; x = buf(d); a = [[0, .17, .34], [0, .13, .26, .52], [0, .22, .33]][i]; ro = [[45, 43, 40], [40, 40, 43, 40], [41, 43, 38]][i]; n = len(a)
    add(x, 0, axe([(a[k], [m, m+7, m+12], .11 if k < n-1 else 2, 1, 'open') for k, m in enumerate(ro)], d, 'crunch', 210+i, takes=3), 1.8); h = []
    for k, t in enumerate(a): h += [(t, 'kick', 1), (t, 'rimshot', .9)]+([(t, 'crash', 1, 1.7), (t, 'floor', 1), (t, 'low', .8)] if k == n-1 else [])
    add(x, 0, drums(h, d, 130+i, room=4), 1.4); add(x, a[-1], gang('oi', r, 8), .3); t = tv(d); return hit_bus(x, 1.4)*np.minimum(1, (d-t)/.9).astype(F)


@cue('set_change', 1, -13.8, 'riffs')
def set_change(i, r):
    q = 60/140; d = 3.4; x = buf(d); clunk = buf(.5); add(clunk, 0, brake(2, 3, -12, .4), .6); add(clunk, 0, sweep(.3, 180, 60, 20, .001, 12), .9)
    for k in range(3): add(x, k*q, clunk, .8+.1*k); add(x, k*q, buzz(r, .22), .7)                                       # three banks of lights
    roll = [(3*q+k*q/6, ['floor', 'low'][k % 2], .45+.045*k) for k in range(12)]; hit = 5*q; add(x, 0, drums(roll+[(hit, 'kick', 1.1), (hit, 'crash', 1, 1.7), (hit, 'crash2', 1, 1.7), (hit, 'rimshot', 1), (hit, 'low', 1)], d, 136, room=5), 1.5)
    add(x, 3*q, axe([(0, [38], 2*q-.03, 1, 'open', {'bend': [(0, -2), (2*q, 2)]})], 2*q, 'fuzz', 218), 1.0); add(x, hit, axe([(0, [38, 45, 50, 57], 2, 1, 'open')], d-hit, 'hardcore', 219, takes=4), 1.6); return hit_bus(x, 1.5)*np.minimum(1, (d-tv(d))/.9).astype(F)


@cue('volume_up', 1, -14, 'riffs')
def volume_up(i, r):
    d = 1.8; x = buf(d); n = ns(.72); t = np.arange(n)/SR; g = axe([(0, P('E2'), .74, 1, 'open')], .74, 'hardcore', 222, takes=2)[:n]; g = eq(g, ('lp', 900))*(1-(t/.72)).astype(F)+g*(t/.72).astype(F)      # the knob goes round: louder and brighter
    add(x, 0, g*(.18+.82*(t/.72)**1.6).astype(F), 1.9); [add(x, k*.09, stomp(r, k % 3), .5+.04*k) for k in range(8)]; add(x, .74, axe([(0, [40, 47, 52, 59], 1.3, 1, 'open')], 1.26, 'saw', 223, takes=3), 1.9)
    add(x, .74, drums([(0, 'kick', 1.1), (0, 'crash', 1, 1.1), (0, 'rimshot', 1), (0, 'floor', 1)], 1.25, 140, room=4), 1.5); return hit_bus(x, 1.5)*np.minimum(1, (d-tv(d))/.5).astype(F)


@cue('night_won', 1, -12.8, 'riffs')
def night_won(i, r):
    q = 60/150; d = 6.3; x = buf(d); g = []
    for b, m in ((0, 45), (1, 43), (2, 41), (3, 43)): g += [(b*2*q, [m, m+7, m+12], 1.4*q, 1, 'open'), (b*2*q+1.5*q, [m, m+7], .45*q, .9, 'mute')]
    e = 8*q; g += [(e, [45, 52, 57, 64], 3.0, 1, 'open')]; h = []
    for b in range(4): h += [(b*2*q, 'crash', .9, 1.5), (b*2*q, 'kick', 1), (b*2*q+q, 'rimshot', 1), (b*2*q+1.5*q, 'kick', .9)]
    h += [(7*q+k*q/4, n, v) for k, (n, v) in enumerate((('rimshot', .8), ('rack', .9), ('floor', 1), ('low', 1)))]; tr = e
    h += [(tr, 'kick', 1.1), (tr, 'crash', 1, 3), (tr, 'crash2', 1, 3)]+[(tr+.1+k*.082, ['rimshot', 'rack', 'floor', 'low', 'kick'][int(r.integers(5))], .55+.4*r.random()) for k in range(17)]+[(tr+.3+k*.31, ['crash', 'crash2', 'china'][k % 3], .8, 1.6) for k in range(5)]; last = e+1.75
    h += [(last, 'kick', 1.1), (last, 'rimshot', 1), (last, 'crash', 1.1, 1.6), (last, 'china', 1, 1.6), (last, 'low', 1.1)]; g += [(last, [45, 52, 57, 64], 2, 1, 'open')]                                                     # trash-can ending, then one last hit
    add(x, 0, axe(g, d, 'crunch', 230, takes=4), 1.35); add(x, 0, drums(h, d, 145, room=3), 1.35); lead = [(0, [69], 2*q, 1, 'open', {'vib': .3}), (2*q, [71], 1.5*q, 1, 'open'), (3.5*q, [72], .5*q, 1, 'open'), (4*q, [72], 2*q, 1, 'open', {'vib': .3}), (6*q, [71], 1.8*q, 1, 'open', {'scoop': 1}), (e, [76], 2.5, 1, 'open', {'vib': .4, 'scoop': 2})]
    add(x, 0, axe(lead, d, 'lead', 235, takes=1), 1.0); cr = crowd(d, r, 90, 1.0); add(x, 0, cr*np.interp(tv(d), [0, 3, 4.5, d-1, d], [.1, .35, 1, .9, .3]).astype(F), .20); return hit_bus(x, 1.35)*np.minimum(1, (d-tv(d))/1.0).astype(F)


# ------------------------------------------------------------------ crowds: hundreds of throats from one, each at its own size, pitch and time
@functools.lru_cache(maxsize=None)
def throats(kind):
    """(file, from, to) of every usable open-mouthed sound."""
    m = {'cheer': ['misc/oh', 'misc/ey', 'misc/hey', 'misc/argh', 'misc/ay', 'vowels/a_', 'vowels/e_', 'dipthongs/ay', 'dipthongs/ow'], 'boo': ['misc/oh', 'vowels/u', 'vowels/o'], 'mumble': ['misc/blah', 'misc/oh', 'misc/ey', 'dipthongs/', 'vowels/']}[kind]
    return [f for d in ('misc', 'vowels', 'dipthongs') for f in listing('orks/samples/'+d) if any(('/'+k) in f for k in m)]


def whistle(r):
    d = r.uniform(.25, .8); t = tv(d); f0 = r.uniform(1900, 2900); f = f0*(1+.35*np.sin(np.pi*np.minimum(1, t/d*r.uniform(1, 1.8)))); f = f*(1+.012*np.sin(TAU*r.uniform(18, 30)*t)); y = np.sin(TAU*np.cumsum(f)/SR)+.05*r.normal(size=len(t)); return (y*np.sin(np.pi*t/d)**.4).astype(F)


def crowd(d, r, n=150, heat=.5, kind='cheer', wrap=False, claps=.5, near=10, whistles=.8):
    """A far crowd washed by the room, a near crowd you can pick faces out of, hands, and somebody whistling."""
    N = ns(d); far, close = np.zeros((N, 2), F), np.zeros((N, 2), F); fs = throats(kind)

    def put(b, y, i, g):
        p = r.uniform(-1, 1); z = y[:, None]*np.array([math.sqrt((1-p)/2), math.sqrt((1+p)/2)], F)*g; a = min(len(z), N-i); b[i:i+a] += z[:a]
        if wrap and a < len(z): b[:len(z)-a] += z[a:a+N]

    def voice(long):
        y = smp(fs[int(r.integers(len(fs)))]); y = y if y.ndim == 1 else y.mean(1); y = y[int(np.argmax(abs(y) > .05*abs(y).max())):]
        L = ns(r.uniform(.6, 1.9) if long else r.uniform(.3, .9)); f = r.uniform(.8, 2.0) if kind != 'boo' else r.uniform(.6, 1.1); t = np.arange(L)/SR; arc = r.uniform(-.05, .22)*np.sin(np.pi*np.linspace(0, 1, L)) if kind == 'cheer' else r.uniform(-.14, 0)*np.linspace(0, 1, L)
        pos = np.cumsum(f*(1+.012*np.sin(TAU*r.uniform(4, 7)*t)+arc)); c0, c1 = .25*len(y), .65*len(y); k = (pos-c1) % (2*(c1-c0)); pos = np.where(pos <= c1, pos, np.where(k < c1-c0, c1-k, c0+k-(c1-c0)))
        z = np.zeros(L, F); _read(np.ascontiguousarray(y).astype(F), pos, z); z = z/(abs(z).max()+1e-6); return (np.tanh(z*(1+2*heat))*np.minimum(1, np.minimum(t/.05, (t[-1]-t)/.25))).astype(F)
    for _ in range(int(n*d/3)): put(far, voice(True), int(r.integers(N)), r.uniform(.2, 1))
    for _ in range(int(near*d)): put(close, voice(kind == 'boo'), int(r.integers(N)), r.uniform(.15, .8)**1.3)
    for _ in range(int(n*d*claps*.5)): put(close if r.random() < .2 else far, metal(VM+f'Claps/SoloClap_vl{int(r.integers(1, 5))}.wav', r.uniform(-5, 5), .12), int(r.integers(N)), r.uniform(.1, .9))
    for _ in range(int(whistles*d)): put(close, whistle(r), int(r.integers(N)), r.uniform(.03, .14))
    m, c = far.mean(1), close.mean(1); m, c = (np.r_[m, m], np.r_[c, c]) if wrap else (m, c); w = conv(eq(m, ('hp', 170), ('lp', 6500)), reverb_ir('hall', 1.1, 9)).mean(1)
    y = m/m.std()*.6+w/w.std()*.5+c/c.std()*(.75 if kind != 'mumble' else .45)+.3*conv(c, reverb_ir('hall', 1.1, 9)).mean(1)/c.std(); return norm(eq(y.astype(F), ('hp', 150), ('pk', 1300, 3, .7), ('hs', 4500, -4+5*heat), *([('lp', 2400)] if kind == 'mumble' else []))[-N:])


@cue('crowd_low', 1, -26, 'crowd', loop=True)
def crowd_low(i, r): return np.tanh(crowd(5.0, r, 70, .1, 'mumble', True, .02, 7, 0)*1.1)
@cue('crowd_high', 1, -19.5, 'crowd', loop=True)
def crowd_high(i, r): return np.tanh(crowd(5.0, r, 130, 1, 'cheer', True, .9, 14, .8)*1.6)
@cue('crowd_cheer', 3, -16.5, 'crowd')
def crowd_cheer(i, r):
    d = 2.0+.2*i; x = crowd(d, r, 150, 1, 'cheer', False, 1.2, 18, 1.4); t = tv(d); x = x*(np.minimum(1, .35+t/.35)*np.exp(-np.maximum(0, t-.7)*1.15)).astype(F); add(x, 0, gang(['hey', 'oi', 'hey'][i], r, 14, .05, (-3, 6), .6), .55); return np.tanh(x*2)*np.minimum(1, (d-t)/.7).astype(F)
@cue('crowd_boo', 1, -18, 'crowd')
def crowd_boo(i, r): d = 2.4; t = tv(d); x = crowd(d, r, 110, .2, 'boo', False, .0, 16, 0); return np.tanh(eq(x, ('lp', 2600), ('pk', 330, 3, .8))*1.8)*(np.minimum(1, .3+t/.3)*np.minimum(1, (d-t)/1.1)).astype(F)


# ------------------------------------------------------------------ shipping
def loud(y, loop):
    y = np.asarray(y, float); s = M.speaker_weighted(y, SR); f = (lambda q: M.integrated_lufs(np.tile(q, 2), SR)) if loop else (lambda q: M.momentary_max(q, SR)); return .5*f(y)+.5*(f(s)+2)


def finish(name, x, level, loop):
    x = np.asarray(x, np.float64); x = x-(0 if not loop else x.mean())
    if loop: X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); x = np.fft.irfft(X/np.sqrt(1+(34/np.maximum(f, .1))**6), len(x))
    else:
        x = sig.sosfilt(sig.butter(2, 34, 'highpass', fs=SR, output='sos'), x); on = int(np.argmax(np.abs(x) > .03*np.max(np.abs(x)))); x = x[max(0, on-24):]; k = min(24, len(x)); x[:k] *= np.linspace(0, 1, k)
        e = np.abs(x); last = len(e)-int(np.argmax(e[::-1] > 10**(-58/20)*e.max())); x = x[:min(len(x), last+480)]; k = min(len(x), ns(.012)); x[-k:] *= np.linspace(1, 0, k)**1.5
    ceil = 10**(-1.6/20); y = x
    for _ in range(12):
        l = loud(y, loop); x = x*10**((level-l)/20); y = x
        if np.max(np.abs(x)) > ceil: y = ceil*np.tanh(x/ceil*1.0) if np.max(np.abs(x)) > ceil*1.02 else np.clip(x, -ceil, ceil); 
        if abs(level-loud(y, loop)) < .1: break
        if np.max(np.abs(x)) > ceil*4: break
    return y.astype(F)


def job(a):
    try: return _job(a)
    except Exception:
        import traceback; return a[0]+f'_{a[1]+1}', None, traceback.format_exc()[-700:], 0


def _job(a):
    name, i = a; f, takes, level, loop, group = CUES[name]; t = time.time()
    if name == 'kill_drum': level = KILL_LEVEL[i]
    x = finish(name, f(i, rng(f'{name}{i}')), level, loop); return name+(f'_{i+1}' if takes > 1 else ''), x, group, round(time.time()-t, 1)


def main():
    import sfx30_more as more; CUES.update(more.CUES)
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; dry = '--dry' in sys.argv; sheet = next((a.split('=')[1] for a in sys.argv if a.startswith('--sheet=')), None)
    todo = [(n, i) for n, (f, k, *_r) in CUES.items() if not args or n in args or _r[2] in args for i in range(k)]; got = []; rp = HERE/'sfx30_report.json'; rep = json.loads(rp.read_text()) if rp.exists() else {}
    with ProcessPoolExecutor(6) as ex:
        for name, x, group, sec in ex.map(job, todo):
            if x is None: print('FAILED', name, group, flush=True); continue
            sp = M.speaker_weighted(x.astype(float), SR); q = dict(group=group, seconds=round(len(x)/SR, 3), momentary=round(M.momentary_max(x.astype(float), SR), 1), speaker=round(M.momentary_max(sp, SR), 1), peak=round(peakdb(x), 2), onset_ms=round(1000*int(np.argmax(abs(x) > .1*abs(x).max()))/SR, 1), centroid=round(M.spectral_profile(x.astype(float), SR)['centroid_hz']), seam=round(float(abs(x[0]-x[-1])/np.mean(abs(np.diff(x)))), 1))
            rep[name] = q; got.append((name, x)); print(f'{name:22s}', ' '.join(f'{k}={v}' for k, v in q.items() if k != 'group'), f'[{sec}s]', flush=True)
            if not dry: write_wav(OUT/(name+'.wav'), x); meta(OUT/(name+'.wav'))
    if not dry: rp.write_text(json.dumps(rep, indent=1, sort_keys=True))
    if sheet: import ear; ear.sheet(got, sheet, cols=5, width=300); np.savez(sheet+'.npz', **dict(got))


if __name__ == '__main__': main()
