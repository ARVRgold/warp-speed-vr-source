"""Level 9 with themes of its own, so that TAKE IT BACK is an event again (it stays in r01, plug, quiet, r02, r07, boss3, chord, home and win). Three new hooks:
  NO BRAKES     major, fast guitar punk, falling thirds in 3+3+2                          r03 r05 band1
  GIANT'S HOUSE minor, Norse metal: a long note, a turn under it, a jump, over a gallop   r08 r09 boss2 band2
  BAD WIRING    a riff that slides down in half steps: B A# A G                           r04 boss1 band3
Every cue starts as the old one (v050/floor10.py): form, tempo, drums, marks, silences and layers are the same objects. Then the players that had the theme leave and new ones sit down.
../v041/run.sh ../v055/home55.py <cue>... [--dry] | --parse        writes to the lane folder, never into Assets (that is install55.py)"""
import sys; from pathlib import Path
from kit55 import *
import floor10 as T
from floor10 import *
from kit55 import LANE55, put55, crew, bawl, harpa, shut, threes, ride, tubas
R41.MIX = LANE55/'cache'
NEW = {}
def new(f): NEW[f.__name__] = f; return f
def take(k, *drop):
    """the old cue without some of its players"""
    s = T.CUES[k](); out = [p for p in s.parts if p.name in drop or p.name[:-1] in drop and p.name[-1] in 'LR']; miss = [d for d in drop if not any(p.name in (d, d+'L', d+'R') for p in out)]; assert not miss, (k, miss, [p.name for p in s.parts])
    s.parts = [p for p in s.parts if p not in out]
    if 'wub' in drop: s.wubs = []
    return s
def acc(*cs): return bars(*[f'{c}! {c} {c} {c}! {c} {c} {c}! {c}' for c in cs])          # 3+3+2
def low8(*cs): return bars(*[f'{c}n! {c}n {c}n {c}n! {c}n {c}n {c}n! {c}n' for c in cs])
def gal(c): return f'{c}! . {c}m {c}m {c}m . {c}m {c}m {c}! . {c}m {c}m {c}m . {c}m {c}m'      # sixteenths
def lk(t, *i): b = t.split(' | '); return bars(*[b[j] for j in i])

#   NO BRAKES, in A
P = nn(bars('E5! - - C#5 - - A4 -', 'B4 - C#5 - - - - -', 'F#5! - - D5 - - A4 -', 'G#4 - B4 - E5~ - - -', 'A5! - - F#5 - - C#5 -', 'D5 - E5 - F#5~ - - -', 'D5 - C#5 - B4 - A4 -', 'B4~ - - - G#4 - B4 -'))
PL = nn(bars('C#5! - - A4 - - E4 -', 'G#4 - A4 - - - - -', 'D5! - - A4 - - F#4 -', 'E4 - G#4 - B4~ - - -', 'F#5! - - C#5 - - A4 -', 'A4 - C#5 - D5~ - - -', 'B4 - A4 - F#4 - F#4 -', 'G#4~ - - - E4 - G#4 -')); PR = ['A2', 'A2', 'D3', 'E2', 'F#2', 'D3', 'B2', 'E2']
#   GIANT'S HOUSE, in E
N = nn(bars('E4! - - - D4 E4 G4 -', 'F#4 - - - D4 - - -', 'E4! - - - D4 E4 G4 -', 'A4 - - - B4 - - -', 'C5! - - - B4 A4 G4 -', 'A4 - - - F#4 - D4 -', 'G4 - F#4 - E4 - D4 -', 'E4~ - - - - - - -')); NC = ['E2', 'D3', 'E2', ('A2', 'B2'), 'C3', 'D3', ('C3', 'D3'), 'E2']
N8 = nn(bars('B4! - - - A4 B4 D5 -', 'A4 - - - F#4 - D4 -', 'E4! - - - F#4 G4 B4 -', 'B4~ - - - - - - -', 'B4! - - - A4 B4 D5 -', 'F#5 - - - E5 - D5 -', 'E5! - - - C#5 - A4 -', 'F#4 - - - B4 - D#5 -'))      # the same over G D E E G D A B
#   BAD WIRING, in E
S = nn(bars('B4! - - - A#4 - A4 -', 'G4 - - E4 - - - .', 'B4! - - - A#4 - A4 -', 'G4 - A4 - B4~ - - -', 'D5! - - - C#5 - C5 -', 'B4 - - G4 - - - .', 'A4! - A4 - A#4! - A#4 -', 'B4~ - - - - - D#5 -')); SC_ = ['E', 'C', 'E', 'G', 'G', 'E', 'A', 'B']
SR1, SR2 = 'E2! - E2m E2m G2! - F#2 F2', 'E2! - - A#2 - - A2 G2'


# ================================================================== 03: guitars, fast
@new
def r03():
    """No brakes, no driver, and a punk band in the gondola. The string still falls from top to bottom where it did (at.fall, at.climb); the tune is new, loud and in a major key."""
    s = take('r03', 'twang', 'bass', 'drums', 'rhythm', 'gtr', 'other hand'); s.duck = 2.2
    p = twang(s, 'twang', -17.4, pan_=-.25, wet=.7, t60=2.4, gain=1.8, inst='green'); gliss(p, 0, 0, 4, 40, 76, curve=.7); gliss(p, 1, 0, 4, 76, 40, curve=1.4); gliss(p, 2, 0, 4, 40, 64, curve=.8); gliss(p, 29, 0, 4, 45, 69, curve=.8); gliss(p, 31, 0, 4, 71, 47, curve=1.3); gliss(p, 34, 0, 8, 80, 40, curve=1.6)
    V = bars('. . A3n C#4n E4n/ - C#4n -', 'B3n - A3n - F#4n/! - - -', '. . A3n C#4n E4n/ - C#4n -', 'B3n - C#4n - G#4n/! - - -', '. . A3n C#4n E4n/ - C#4n -', 'B3n - A3n - F#4n/! - - -', 'D4n - C#4n - B3n - A3n -', 'G#3n - B3n - E4n/! - - -'); [p.riff(k, onestring(V), S4, gate=1.0) for k in (4, 20)]
    g = s.two('gtr', 'base', -17.6, ('hardcore', 'crunch'), lag=.003, strum=True); VR = lambda x: bars(*[f'{c}! {c}{x} {c}{x} {c} {c}{x} {c}{x} {c} {c}{x}' if len(c) < 4 else c for c in ('A2', 'F#2X F#2X F#2X F#2X D3! - - .'.replace('X', x), 'A2', 'F#2X F#2X F#2X F#2X E3! - - .'.replace('X', x), 'A2', 'F#2X F#2X F#2X F#2X D3! - - .'.replace('X', x), 'B2', 'E2X E2X E2X E2X E3! - - .'.replace('X', x))])
    g.riff(0, bars('E2! - - - - - - -', '- - - - . . . .', 'E2! E2m E2m E2! E2m E2m E2! E2m', 'E2! . E2! . G#2! . B2! .')); g.riff(4, VR('m')); g.riff(12, bars(acc(*PR[:7]), 'E2! . E2! . E2! E2 G#2 B2')); g.riff(20, VR('')); g.riff(28, bars(acc('A2'), 'E2m! E2m E2m E2m E2 E2 E2 E2', acc('D3'), 'E2! - - - - - - -', acc('F#2'), acc('D3'), 'E2! - - - - - - -', '- - - - E2! E2 E2 E2'))
    b = s.bass(-18.2, gain=1.2); B1 = {'A2': 'A1', 'D3': 'D2', 'E2': 'E1', 'F#2': 'F#1', 'B2': 'B1'}; bv = bars(low8('A1'), 'F#1n F#1n F#1n F#1n D2n! - D2n C#2n', low8('A1'), 'F#1n F#1n F#1n F#1n E1n! - E1n G#1n', low8('A1'), 'F#1n F#1n F#1n F#1n D2n! - D2n C#2n', low8('B1'), 'E1n E1n E1n E1n E1n! - F#1n G#1n'); b.riff(0, bars('E1n! - - - - - - -', '- - - - . . . .', low8('E1'), 'E1n! . E1n! . G#1n! . B1n! .')); b.riff(4, bv); b.riff(12, low8(*[B1[c] for c in PR])); b.riff(20, bv); b.riff(28, bars(low8('A1'), low8('E1'), low8('D2'), 'E1n! - - - - - - -', low8('F#1'), low8('D2'), 'E1n! - - - - - - -', '- - - - E1n! E1n F#1n G#1n'))
    l = s.solo('tune', 'base', -16.6, .1, 'green', wet=.2, dly=.25); l.riff(12, P); l.riff(28, bars(lk(P, 0), rest(), lk(P, 2), rest(), lk(P, 4, 5)))
    K = s.kit(level=-15.4, room=4, kick=2, snare=2.4, toms=3, t60=.75); s.drums(K, 0, 2, {'snare': 'g.g.g.g.o.o.o.o.', 'kick': 'x.......x.......'}, 'crash', None, vary=False); s.drums(K, 2, 2, {'floor': 'x.x.x.x.x.xxx.xx', 'kick': 'x...x...x...x...'}, None, 'SSTTFFLL', vary=False)
    for k in (4, 20): s.drums(K, k, 8, {'kick': 'x.....x.x.......' if k == 4 else 'x..x..x.x.....x.', 'rimshot': '....X.......X...', 'hat' if k == 4 else 'open': 'x.x.x.x.x.x.x.x.' if k == 4 else 'x...x...x...x...'}, 'crash', 'S.SSTTFF', vary=False); [K.kit.hit(s.at(k+j, 2), 'crash2', 1.0) for j in (1, 3, 5, 7)]
    s.drums(K, 12, 8, {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}, 'crash2', 'SSSSTTFF', vary=False); s.drums(K, 28, 6, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}, 'crash', None, vary=False); s.drums(K, 34, 2, {'floor': 'x.xxx.xxx.xxx.xx', 'low': 'x...x...x...x...', 'kick': 'x...x...x...x...'}, 'crash2', 'SSTTFFLL', vary=False)
    # hot: a second band
    w = s.two('wall', 'hot', -18.4, ('saw+crunch', 'hardcore'), w=.6, insts=('black', 'green'), curve='high', strum=True); Q_ = {'A2': 'A3M', 'D3': 'D4M', 'E2': 'E3M', 'F#2': 'F#3w', 'B2': 'B3w'}; WV = bars('A3M! - - - . . . .', '. . . . D4M! - - .', 'A3M! - - - . . . .', '. . . . E4M! - - .', 'A3M! - - - . . . .', '. . . . D4M! - - .', acc('B3w'), '. . . . E4M! - - .'); w.riff(4, WV); w.riff(20, WV); w.riff(12, acc(*[Q_[c] for c in PR])); w.riff(28, bars(acc('A3M'), 'E3M! - - - E3M! - - -', acc('D4M'), 'E3M! - - - - - - -', acc('F#3w'), acc('D4M'), 'E3M! - - - - - - -', '- - - - E3M! E3M E3M E3M'))
    u = s.two('low', 'hot', -19.5, ('fuzz', 'hardcore'), w=.8); u.riff(4, bars(*[st(c) for c in ('A2', 'F#2', 'A2', 'F#2', 'A2', 'F#2', 'B2', 'E2')])); u.riff(12, bars(*[st(c) for c in PR])); u.riff(20, bars(*[st(c) for c in ('A2', 'F#2', 'A2', 'F#2', 'A2', 'F#2', 'B2', 'E2')])); u.riff(28, bars(st('A2'), st('E2'), st('D3'), 'E2! - - - - - - -', st('F#2'), st('D3'), 'E2! - - - - - - -', '- - - - E2! E2 E2 E2')); D_ = s.kit('drums hot', 'hot', -19.5, 3, room=3, kick=2, t60=.6)
    for k in (4, 20): s.drums(D_, k, 8, {'floor': 'x..x..x.x..x..x.', 'low': 'X.......X.......', 'china': '....x.......x...'}, None, None, vary=False)
    s.drums(D_, 12, 8, {'kick': 'x.x.x.x.x.x.x.x.', 'china': 'x...x...x...x...'}, None, None, vary=False); s.drums(D_, 28, 6, {'floor': 'x.x.x.x.x.x.x.x.', 'low': 'X...X...X...X...'}, None, None, vary=False)
    h = s.solo('harm', 'hot', -20, -.35, 'black', seed=7, wet=.2); h.riff(12, PL); h.riff(28, bars(lk(PL, 0), rest(), lk(PL, 2), rest(), lk(PL, 4, 5))); h.riff(20, bars('. . . . A4n/ - - -', '. . . . A4n^! - F#5n -', '. . . . A4n/ - - -', '. . . . B4n^! - G#5n -', '. . . . A4n/ - - -', '. . . . A4n^! - F#5n -', 'F#5n% - - - D5n% - - -', 'E5n% - - - G#5n% - - -')); sung(s, 'hot', -20, [(12, P.replace('!', '').replace('~', ''), -12)]); return s


# ================================================================== 04: under water
def bicycle(s, out):
    """Bars 9 to 16 of r04, laid over the finished first layer: somebody pedals for his life while the big one sings. Block, a card in the spokes, a small snare on every off beat, a plucked string that mocks the tune four times as fast, now and then the bell. Everything round and below 2 kHz. The drone steps back by just as much as this adds, so loudness stays and bars 1 to 8 are not touched at all."""
    r = rng('bicycle'); had = list(s.parts); pre = int(PRE*SR); soft = lambda y, f=2000: eq(np.asarray(y).astype(F), ('lp', f), ('lp', f*1.15))
    def block(f, k): return soft(ML.modal([f, f*1.52, f*2.31], [1, .5, .16], [.034, .018, .009], .16, r, .4)*np.minimum(1, tv(.16)/.0012)+.25*nz(r, .16, 400, 1700, .004), 2100)
    def card(k): return soft(nz(r, .05, 650, 2100, .007)+.8*ML.modal([930*r.uniform(.94, 1.06)], [1], [.008], .05, r), 2300)
    def snare(k): return soft(.8*nz(r, .14, 500, 2200, .032)+.9*ML.modal([235, 372], [1, .5], [.035, .022], .14, r, 1.2)*np.minimum(1, tv(.14)/.001), 2200)
    def bell(m):
        n = int(.95*SR); y = np.zeros(n)
        for i in range(12): q = int(i*.034*SR)+(int(.09*SR) if i > 5 else 0); f = hz(m)*(1 if i % 2 else 1.004); z = ML.modal([f, f*2.0, f*2.76], [1, .16, .05], [.22, .09, .04], .5, r)*np.minimum(1, tv(.5)/.0015); y[q:q+len(z)] += z[:n-q]*(.75+.25*(i % 6 == 0))
        return soft(y, 2300)*.35
    G = {'X': 1.0, 'x': .78, 'o': .55, 'g': .30}; grid = lambda bar, line, f, p: [(s.at(bar, i/4)+r.normal(0, .003), pan((f(i)*G[c]*r.uniform(.93, 1.05)).astype(F), p)) for i, c in enumerate(line) if c != '.']
    LO = ('X...x...X...x...', 'X...x...X..xx...'); HI = ('..x..x..x.x..x.x', '..x..x.x..x..x..'); SN = ('..xg..Xg..xg..Xg', '..xg..X.g.xg.gXx'); CA = ('x.ogx.ogx.ogx.og', 'x.ogx.ogx.ogxxxx'); wood, cards, sn = [], [], []
    for b in range(8, 16):
        k = b % 2; end = 12 if b == 15 else 16; c_ = lambda q: q[k][:end]; wood += grid(b, c_(LO), lambda i: block(520, i), -.22)+grid(b, c_(HI), lambda i: block(780, i), .28); sn += grid(b, c_(SN), snare, .08); cards += grid(b, c_(CA), card, .5 if k else -.5)
        if b in (9, 11, 13): cards += [(s.at(b, 3+i/8), pan((card(i)*(.35+.05*i)).astype(F), -.5+i/8)) for i in range(8)]
    for name, lv, evs, wet in (('toy block', -27.5, wood, .12), ('toy cards', -31.0, cards, .10), ('toy snare', -29.0, sn, .14), ('toy bell', -32.0, [(s.at(b, q), pan(bell(m), p_)) for b, q, m, p_ in ((10, 1, 83, -.3), (12, .5, 86, .35), (14, 3, 81, -.2))], .25)): bag(s, name, 'base', lv, lambda evs=evs: evs, wet, .5, 'room', 2600)
    pl = court(s, 'lute', 'toy pluck', -24.5, pan_=.32, wet=.22, t60=.7, seed=9); pl.riff(8, bars('. . . . . . . . . . B5n! B5n A#5n A5n G5n .', 'E5n . G5n . E5n . . . . . . . . . G5n E5n', '. . . . . . . . . . B5n! B5n A#5n A5n G5n .', 'D5n . G5n . D5n . B4n . . . . . . . . .', '. . . . . . D6n! . D6n C#6n C6n B5n . G5n . .', 'B5n . G5n . E5n . . . . . E5n G5n F#5n . E5n .', 'A5n! A5n . A5n . E5n . . A#5n! A#5n . A#5n . F#5n . .', 'B5n . F#5n . D#5n . B4n . . . F#5n . . . . .'), S4, gate=.55)
    new_ = [p for p in s.parts if p not in had]; ov = np.zeros((s.N, 2), F); post, s.post = s.post, None; R41._S = s
    for p in new_: _, y, l = R41._do(s.parts.index(p)); ov += (eq(y, ('hp', 180), ('lp', 2300), ('lp', 3000)) if p.name == 'toy pluck' else y)[pre:]
    s.post = post; s.parts = had; b = out['base']; t = np.arange(s.N)/SR; w = (np.clip((t-s.at(8))/.04, 0, 1)*np.clip((s.at(15, 3)-t)/.12, 0, 1)).astype(F)[:, None]; want = lufs(b)[0]; lo, hi = -4.0, 0.0
    for _ in range(12): d = (lo+hi)/2; x = limit((b*db(w*d)+ov).astype(F), db(-1.7), 144, 120); lo, hi = (d, hi) if lufs(x)[0] < want else (lo, d)
    print(f'   bicycle: the drone steps back {d:.2f} dB, loudness {want:.2f} -> {lufs(x)[0]:.2f}'); s.ov = ov; return together({**out, 'base': x.astype(F)}, -2.0)
@new
def r04():
    """The toy speaks on the same beats as before (at.toy), but nobody has to hold their ears any more: it is an offended tuba with a plunger, an octave lower, and a fuzz bass under it. What it has learned slides down in half steps, and the real one sings it back, bars 9 to 16. The last beat leads back to the first."""
    s = take('r04', 'toy', 'walter', 'chords', 'gtr', 'lead', 'choir', 'wub'); T_ = bars('B5! . B5 A#5 . A5 G5 .', 'E5! . G5 . E5! - - .', 'B5! . B5 A#5 . A5 G5 .', 'A5! . A#5 . B5! - D#6 -'); tubas(s, 'toy', -18.0, [(b, l, m-12, e) for b, l, m, e in score(T_, 0)+score(T_, 4)+score('. . . . . . . . | . . . . E6! . E6 . | . . . . . . . . | . . . . . . B5 B5 | . . . . . . . . | . . . . . . . . | . . . . . . . . | F#6! . F#6 . B5! . G5 A#5', 8)]); K = next(p for p in s.parts if p.name == 'drums'); [K.kit.hit(s.at(15, 3+q), n, v) for q, n, v in ((0, 'snare', .55), (0, 'kick', .9), (.25, 'snare', .62), (.5, 'rack', .85), (.5, 'kick', .9), (.75, 'snare', .9), (.75, 'floor', .9))]; s.tgt = aim(3, 1.5, 1, 1, 0, -2, -10, -28, -40); assert [round(b*s.beat, 4) for b, *_ in score(T_, 0)+score(T_, 4)] == s.ats['toy']      # no treble is put back where the squeak was
    RT = [28, 36, 28, 31, 31, 28, 33, 35]; W = wubs(0, [(0, 2, 28, 1, 40, 1), (2, 1, 28, 2, None, 1), (3, 1, 30, 1, None, 1), (4, 2, 28, 1, None, 1), (6, 2, 34, 1, 33, 1), (8, 2, 28, 1, None, 1), (10, 1, 28, 3, None, 1), (11, 1, 30, 1, None, 1), (12, 2, 33, 1, None, 1), (14, 1, 35, 2, None, 1), (15, 1, 39, 3, None, 1)], 2)+wubs(8, [(4*k, 2, m, 1, None, 1) for k, m in enumerate(RT)]+[(4*k+2, 1, m, 2, None, 1) for k, m in enumerate(RT)]+[(4*k+3, 1, m, r, None, 1) for k, (m, r) in enumerate(((30, 1), (35, 1), (30, 3), (31, 1), (30, 1), (28, 1), (34, 3), (35, 4)))]); wub(s, 'base', -14.6, W, hi=1100, lo=75, res=2.1, sub=.9, growl=.5, glide=.06)
    whale(s, 'walter', -16.6, score('E2/~ - - - - - - . | . . . . . . . .', 5)+score('. . . . B2/ - E3~> - ', 7)+[[b, l, m-12, ('/' if l >= 1.5 else '')+('~' if l >= 1 else '')] for b, l, m, ex in score(S.replace('n', ''), 8)], pan_=-.15, glide=.14, wet=.5, t60=3.0, bright=1.15, growl=.5)
    c = twang(s, 'chords', -19.5, pan_=.4, inst='black', trem=2, depth=.6, wet=.9, t60=2.6, seed=7); c.riff(0, bars(*['E3w! - - - - - - -', 'E3w! - - - - A#3M A3M -', 'E3w! - - - - - - -', 'A3w! - - - B3M! - - -']*2, *[hold(x) for x in ('E3w', 'C4M', 'E3w', 'G3M', 'G3M', 'E3w', 'A3w', 'B3M')])); wow(c, 4, 7)
    g = s.two('gtr', 'hot', -18.4, ('hardcore', 'fuzz')); g.riff(0, bars(SR1, SR2, SR1, 'A2! - A2 A2 B2! - B2 D#3'), n=8); g.riff(8, bars('E2! - E2 E2 - E2 G2 F#2', 'C3! - C3 C3 - C3 C3 B2', 'E2! - E2 E2 - E2 G2 F#2', 'G2! - G2 G2 - G2 G2 F#2', 'G2! - G2 G2 - G2 G2 F2', 'E2! - E2 E2 - E2 G2 G#2', 'A2! - A2 A2 A#2! - A#2 A#2', 'B2! . B2! . B2! B2 D#3! D#3')); l = s.solo('lead', 'hot', -20.5, .25, 'green', wet=.35); l.riff(8, S, vel=.85); l.riff(0, bars(rest(), '. . . . . A#4n^ A4n G4n', rest(), '. . . . B4n~ - D#5n -', rest(), '. . . . . A#5n^ A5n G5n', rest(), 'A4n% - - - B4n% - - -'))
    choir_(s, 'choir', -23, [(8+k, 0, 4, ms) for k, ms in enumerate(((55, 59, 64), (55, 60, 64), (55, 59, 64), (55, 59, 62), (55, 59, 62), (55, 59, 64), (57, 60, 64), (59, 63, 66)))], 'hot', size=5); s.over = bicycle; return s


# ================================================================== 05: nine doors, all of them opened by guitars and horns
@new
def r05():
    """Nine levels, two bars each, one beat under all of them. No organ, no machine, no hand in the air any more: every old tune is played by guitars and brass, and the last two bars belong to the new song of this house."""
    s = take('r05', 'twang', 'machine bass', 'organ', 'gtr', 'bass', 'whale', 'slide', 'hand', 'organ hook', 'quill', 'gurdy', 'gang', 'gang tib', 'hot'); s.duck = 2.2
    b = s.track('bass', 'base', 'growl', -17.6, 0, 'bass', 'bass', room=0); g = s.two('gtr', 'base', -17.6, ('hardcore', 'crunch'), strum=True, lag=.003); br = []
    # 2 surf, with its new spy; 3 the machines, in the hands of a punk band; 4 arms wide open
    p = twang(s, 'twang', -17.4, pan_=-.15, wet=.7, t60=2.0, gain=1.8); p.riff(2, onestring('A3n! B3n C4n - E4n/ - D#4n - | D4n - C4n - B3n - A3n -'), S4, gate=1.0); b.riff(2, 'A1n! . A1n . E2n! . D#2n . | D2n! . C2n . B1n! . A1n .'); g.riff(2, '. A3w . A3w . A3w . A3w | . D4w . C4M . E3M A3w! .', gate=.45)
    M3 = 'D3! D3 D3 . G#3! - D#3 - | D3! D3 D3 . C3! - A2 -'; g.riff(4, M3); b.riff(4, deep(M3)); br += [(4, 'D4o! D4o D4o . G#4M! - D#4M> - | D4o! D4o D4o . C4M! - A3w -', .5)]
    g.riff(6, 'E2! - - E2 B2! - C#3 B2 | A2! - - A2 C#3! - B2 -'); b.riff(6, 'E1n! - - E1n B1n! - C#2n B1n | A1n! - - A1n C#2n! - B1n -'); br += [(6, '. . . . G#4o - B4o - | C#5o! - - - B4o - . .', .5)]
    # 5 the deep: the horn section is the whale; 6 orbit: bottleneck, and a guitar that floats
    brass(s, -17.8, [(8, 'B2o!/ - - - - - E3o~ - | D3o - - - B2o> - - .', .5)], 'whale horn', bright=.45, men=3, wall=.6, t60=2.0, wet=.45); g.riff(8, 'E2! - - - - - - - | - - - - A2! - B2 -')
    q = s.track('slide', 'base', 'green', -17.8, -.3, 'crunch', 'lead', gain=1.1); bottle(q, 10, 'A3 A3 C4 A3 D4 A3 E4^ - | D4 C4 A3 - G3 - . .'); b.riff(10, 'A1n! A1n E2n A1n F#2n A1n E2n A1n | G1n! G1n D2n G1n E2n - . .'); g.riff(10, 'A2! A2m A3 A2m A2! A2m A3 A2m | G2! G2m G3 G2m E2! - . .'); l = s.solo('air', 'base', -18.8, .35, 'black', wet=.35, dly=.5); l.riff(10, '. . . . A4n/~ - G4n - | E5n~ - - - D5n^ - . .')
    # 7 the hook nobody could finish: two guitars; 8 lutes with a pickup; 10 the house itself
    H7 = 'E4n! - B4n C5n - B4n G4n - | A4n - A4n G4n - F#4n D#4n -'; l.riff(12, H7); g.riff(12, 'E2! - - E2 C3! - B2 G2 | A2! - - A2 B2! - B2 D#3'); b.riff(12, 'E1n! . . E1n G1n - F#1n E1n | A1n! . . A1n B1n - B1n D#2n'); br += [(12, '. . E4o . . E4o . . | . . E4o . . D#4o - .', .5)]
    g.riff(14, 'E2! - E2m E2m G2! - F#2 D3 | E2! - E2m E2m B2! - D3 D#3'); b.riff(14, 'E1n! - E1n E1n G1n - F#1n D2n | E1n! - E1n E1n B1n! - D2n D#2n'); br += [(14, 'E3u! - - - G3u - F#3u D3u | E3u! - - - B3u - D4u -', .5)]; l2 = court(s, 'lute', 'plugged', -19.6, amp='crunch', curve='high', pan_=.3, gain=.9, seed=5); l2.riff(14, 'E4n! B4n E5n B4n G4n . F#4n D4n | E4n! . . E4n B3n . D4n .')
    g.riff(18, 'E2! E2 E2 E2! E2 E2 E2! E2 | B2! B2 B2 B2! B2 B2 D#3! D#3'); b.riff(18, 'E1n! E1n E1n E1n! E1n E1n E1n! E1n | B1n! B1n B1n B1n! B1n B1n D#2n! D#2n'); PE = tr(P, -5); l.riff(18, bars(lk(PE, 0), 'F#4n - G#4n - B4n~ - D#5n -')); br += [(18, 'E4M! . . E4M! . . E4M! . | B3M! . . B3M! . . D#4o! .', .5)]
    brass(s, -18.6, br, 'horns', wall=.35, men=3); gangs(s, 'base', -22, [(6, 3, 'hey'), (7, 3, 'hey'), (5, 1.5, 'oi'), (4, 1.5, 'oi'), (18, 0, 'hey'), (18, 1.5, 'hey'), (18, 3, 'hey'), (19, 0, 'hey'), (19, 1.5, 'hey')])
    # hot: the big guitars go through all nine doors
    h = s.two('hot', 'hot', -18.4, ('hardcore', 'saw')); h.riff(0, bars('E2! . E2m E2m E2! . B2! .', 'E2! . E2m E2m E2! - D#3 -', 'A2! B2 C3 - E3! - D#3 -', 'D3! - C3! - B2! - A2! A2', 'D3! D3 D3 D3m G#3! G#3 D#3! D#3', 'D3! D3 D3 D3m C3! C3 A2! A2', 'E3M! - - E3M B3M! - C#4w B3M', 'A3M! - - A3M C#4w! - B3M -', 'E2! - - - - - - -', '. . . . A2! - B2! -', 'A2! A2 A2b A2 A2! A2 A2b A2', 'G2! G2 G2b G2 G2! - . .', 'E2! - - E2 G2! - F#2 E2', 'A2! - - A2 B2! - B2 D#3', 'E2! E2 E2 E2 G2! G2 F#2 D3', 'E2! E2 E2 E2 B2! B2 D3 D#3'))
    h.riff(16, 'E2! . . E2 . E2m G2! . A2! . A#2 A2 . G2 . E2 | E2! . . E2 . . D3! . E3! . G2 G#2 . B2 D3 .', S4); h.riff(18, bars('E3M! E3M E3M E3M! E3M E3M E3M! E3M', 'B3M! B3M B3M B3M! B3M B3M D#4o! D#4o')); gangs(s, 'hot', -23, [(b_, 0, 'hey') for b_ in range(0, 18, 2)], name='gang hot'); return s


# ================================================================== 08: the mountains
@new
def r08():
    """One drummer in a mountain range, and now the mountains sing: low men over the toms, the giants' tune, a gallop of guitars when it gets hot. The cymbals are where they were (at.cymbals), the hill too (at.fall)."""
    s = take('r08', 'gtr', 'brass', 'lead', 'gang', 'wub'); K = next(p for p in s.parts if p.name == 'drums'); lim = s.at(8)-.06; K.kit.hits[:] = [h for h in K.kit.hits if not (h[0] < lim and h[1] in ('floor', 'low', 'rack', 'mid'))]
    C_, A_ = {'low': 'X.....X...X.....', 'floor': '...x....x....x..', 'rack': '............X...', 'mid': '..............X.'}, {'mid': 'X..x............', 'rack': '......X..x......', 'floor': '..........x.x...', 'low': 'X.......X.....x.'}
    for b in range(8): s.drums(K, b, 1, C_ if b % 2 == 0 else A_, None, None, vary=False)
    W = [(16+4*k+q, l, m, r_, None, 1) for k, m in enumerate((36, 38, None, 28)) for q, l, r_ in ((0, 1, 2), (1, .5, 0), (1.5, 1, 2), (2.5, .5, 0), (3, 1, 4)) if m]+[(24, 1, 36, 2, None, 1), (25, 1, 36, 4, None, 1), (26, 1, 38, 2, None, 1), (27, 1, 38, 4, None, 1)]+[(48, 2, 28, 4, None, 1), (54, 2, 31, 4, None, 1), (56, 2, 33, 4, None, 1), (62, 2, 35, 6, None, 1)]+[(64+4*k, 4, m, 6, None, 1) for k, m in enumerate((28, 31, 33, 35))]+wubs(20, [(0, 1, 28, 2, None, 1), (1, 1, 28, 4, None, 1), (2, 1, 31, 2, None, 1), (3, 1, 33, 4, None, 1), (4, 1, 28, 2, None, 1), (5, 1, 28, 4, None, 1), (6, 1, 36, 2, None, 1), (7, 1, 35, 4, None, 1), (8, 1, 28, 2, None, 1), (9, 1, 28, 4, None, 1), (10, 1, 31, 2, None, 1), (11, 1, 33, 4, None, 1), (12, 1, 35, 4, None, 1), (13, 1, 35, 4, None, 1), (14, 2, 23, 2, 35, 1)]); wub(s, 'base', -18.6, sorted(W), lows=-6, hi=1700, growl=.7)
    crew(s, 'giants', -18.0, score(N.replace('n', ''), 0)+score('E4! - - - D4 E4 G4 - | A4 - - - B4 - - - | E4! - - - C5 - B4 - | B4! - - - - - . .', 20), wet=.45, t60=2.6); brass(s, -19.6, [(8, 'E3u! - - D3u! - - E3u! - | - - - - B2u! - D3u - | C3u! - - D3u! - - E3u! - | A2u! - C3u! - D3u! - - -', .5)], 'lur', bright=.55, men=3, wall=.5, t60=2.0, wet=.4)
    g = s.two('gtr', 'hot', -18.0, ('hardcore', 'saw+crunch'), lag=.002); half = lambda a, b: f'{a}! . {a}m {a}m {a}! . {a}m {a}m {b}! . {b}m {b}m {b}! . {b}m {b}m'; g.riff(0, bars(*[gal(c) if isinstance(c, str) else half(*c) for c in NC]), S4); g.riff(8, 'E2! - - D3! - - E2! - | E2! . . . B2! - D3! - | C3! - - D3! - - E3! - | A2! - C3! - D3! - - -'); g.riff(12, bars(st('E2'), 'E2! E2 E2 G2! G2 G2 G2 G2', st('A2'), 'A2! A2 A2 A2 B2! B2 D#3! D#3')); g.riff(16, bars(*[f'{r}! {r} {r} {r}! {r} {r} {r}! {r} {r} {r}! {r} {r}' for r in ('E2', 'G2', 'A2', 'B2')]), T3); g.riff(20, 'E2! E2 E2 E2 G2! G2 A2! A2 | E2! E2 E2 E2 C3! C3 B2! B2 | E2! E2 E2 E2 G2! G2 A2! A2 | B2! B2 B2 B2 B2! - - -')
    l = s.solo('lead', 'hot', -19.6, .2, 'black', wet=.25); l.riff(0, oct_(N)); l.riff(12, 'E5n% - - - - - - - | E5n% - - - G5n% - - - | A5n% - - - - - - - | C6n% - - - B5n% - - -'); l.riff(20, 'E5n! - - - D5n E5n G5n - | A5n - - - B5n - - - | E5n! - - - D5n E5n G5n - | F#5n% - - - B5n% - - -'); gurdy(s, 'gurdy', -22.5, score(N.replace('n', ''), 0), (52, 59), 'x..xx..xx..xx.x.', 'hot', -.4, on=[(0, 32)])
    brass(s, -20.5, [(8, 'E4M! . . D4M! . . E4M! . | . . . . B3M! - D4M! - | C4M! . . D4M! . . E4M! . | A3M! - C4M! - D4M!^ - - -', .5), (20, 'E4M! . . . G4M! . A4M! . | E4M! . . . C5M! . B4M! . | E4M! . . . G4M! . A4M! . | B4M!~ - - - - - - -', .5)], stem='hot', wall=.5); gangs(s, 'hot', -22, [(b, q, 'hey') for b in (1, 3, 5, 7) for q in (2, 3)]+[(b, 0, 'hey') for b in (16, 17, 18, 19)]+[(b, q, 'oi') for b in (20, 21, 22) for q in (1, 3)]); ride(s, ((), 20.25, 3.75, -5.5)); return s


# ================================================================== 09: everybody
@new
def r09():
    """One band, nine guests, and the band now gallops: the guests come on where they did (at.joins), and at the end all of them sing the giants' tune."""
    s = take('r09', 'gtr', 'bass', 'wall', 'gang hook', 'tuba', 'nova0', 'nova1', 'squeal'); NA = 'E2! . E2m E2m E2! . E2m E2m D3! . D3m D3m E2! . E2m E2m'; NB = 'E2! . E2m E2m E2! . E2m E2m G2! . G2m G2m F#2! . D3! .'; NG = 'G2! . G2m G2m A2! . A2m A2m E2! . E2m E2m E2! - - .'; up5 = lambda t: tr(t, 5)
    g = s.two('gtr', 'base', -18.6, ('hardcore', 'crunch'), lag=.003, strum=True); b = s.bass(-18.4); G = bars(NA, NB, NA, NB, NA, NG, NA, NB, up5(NA), up5(NG).replace('C#3', 'C3'), NA, NB, up5(NA), up5(NG), gal('C3'), gal('D3'), 'E2! - - - . . . . . . . . . . . .', 'E2! - - - . . . . B2! . B2 . D3! . D#3 .'); g.riff(0, G, S4); b.riff(0, deep(G).replace('m', ''), S4)
    CC = ('G2', 'D3', 'E2', 'C3', 'A2', 'B2'); g.riff(18, bars(*[gal(c).replace('m', '') for c in CC[:-1]], 'B2! . B2 . B2! . B2 . B2! . B2 . D3! . D#3 .'), S4); b.riff(18, low8(*[DEEP[c[:-1]] for c in CC])); brass(s, -19.5, [(0, 'E2n! . B1n . E2n! . F#2n G2n | D2n! . A1n . E2n!> - - .', .5)], 'tuba', bright=.6, men=2, wall=.2)
    TU = bars(lk(N8, 0, 1, 2), 'C5n! - - - B4n C5n E5n -', lk(N8, 6, 7)); sung(s, 'base', -17.0, [(18, TU.replace('!', ''), 0)]); crew(s, 'giants', -18.2, score(TU.replace('n', ''), 18), low_=-12, wet=.3)
    nova(s, 'nova', -18.5, score('B5a/~ - - - - - G5e - | E5a - G5a - B5a~ - - -', 10)+score(oct_(TU).replace('n!', 'a').replace('n', 'a'), 18), wet=.35); t_ = s.solo('tune', 'base', -17.2, .12, 'green', wet=.2); t_.riff(18, TU)
    s2 = s.solo('squeal', 'hot', -20, -.3, 'black', wet=.12); s2.riff(2, '. . . . . . . . | . . . . B5n*! - - -'); s2.riff(14, 'C5n% - - - E5n% - - - | D5n% - - - F#5n% - - -'); s2.riff(18, oct_(TU))
    w = s.two('wall', 'hot', -19.0, ('crunch', 'hardcore'), w=.6, insts=('black', 'green'), curve='high', strum=True); e2 = 'E3o! - - - . . D3o E3o | G3o! - - - F#3o - D3o -'; w.riff(0, e2, n=4); w.riff(4, bars(st('E3w'), 'G3M! . A3M . E3w! - - .')); w.riff(6, e2); w.riff(8, bars(st('A3w'), 'C4M! . D4M . A3w! - - .', st('E3w'), 'G3M! - - - F#3o - D3M -', st('A3w'), 'C4M! . D4M . A3w! - - .', st('C4M'), st('D4M'), 'E4w! - - . . . . .', 'E4w! - - . B3M! B3M D4M! D#4o')); w.riff(18, wall('G3M', 'D4M', 'E4w', 'C4M', 'A3M', 'B3M')); return s


# ================================================================== the thing on the wall, act 1
@new
def boss1():
    """The band has all five things and plays BAD WIRING; under it the box plays the same song as elevator music, and smiles. Layers as before: file, low, echo, hook, chord, beat."""
    s = take('boss1', 'muzak organ', 'muzak whistle', 'nylon', 'upright', 'wub', 'bass', 'dub', 'answer', 'lead', 'gang hook', 'gtr', 'wall'); SEQ = ['E', 'E', 'C', 'B', 'E', 'E', 'A', 'B']+SC_
    SOFT = {'E': 'E4w', 'G': 'G4M', 'A': 'A4w', 'C': 'C4M', 'B': 'B3M'}; NY = {'E': 'E3j', 'G': 'G3M', 'A': 'A3z', 'C': 'C4M', 'B': 'B3z'}; TU = score('G5 - - F#5 - - F5 - | E5~ - - - - - B4 - | E5 - - G5 - - E5 - | D#5~ - - - F#5 - - - | G5 - - F#5 - - F5 - | E5~ - - - - - G5 - | A5 - - G5 - - E5 - | F#5~ - - - D#5 - B4 - | '+oct_(S).replace('n', '').replace('!', ''))
    muzak(s, -20, bars(*[f'. . {SOFT[c]}, . . {SOFT[c]}, . .' if k % 2 else f'{SOFT[c]}, - . {SOFT[c]}, . . {SOFT[c]}, .' for k, c in enumerate(SEQ)]), TU); ny = nylon(s, -21); ny.riff(0, bars(*[f'{NY[c]} . . {NY[c]} . . {NY[c]} .' if k % 2 == 0 else f'. . {NY[c]} . {NY[c]} . . {NY[c]}' for k, c in enumerate(SEQ)]), gate=.7, vel=.7); u = knocks(s, -21, hp=70); u.name = 'upright'; u.riff(0, bars(*[f'{DEEP[c]}n - . {DEEP[c]}n {DEEP[c]}n - . {DEEP[c]}n' for c in SEQ]), vel=.7)
    wub(s, 'low', -14, mouth(0, SEQ), lows=-3, hi=2100, growl=.7, sub=.9, res=2.1); b = s.bass(-20.5, 'low'); b.riff(0, bars(*[f'{DEEP[c]}n! - - {DEEP[c]}n! - - {DEEP[c]}n! {DEEP[c]}n' for c in SEQ]))
    d = chop(s, 'dub', -19, 'echo', .4, fb=.66, wet=.85, dly=.75, spring=.4); d.riff(0, bars(*[f'. . {SOFT[c]}! . . . {SOFT[c]} .' if k % 2 else f'. . {SOFT[c]}! . . . . .' for k, c in enumerate(SEQ)]).replace('A4w', 'A3w'), gate=.4); e = twang(s, 'answer', -18.5, 'echo', -.35, wet=.5, amp='crunch', curve='lead', gain=1.0, seed=4); after(e, tapes(1.5, .55, .75, 3200)); e.riff(0, bars('. . . . . . . .', '. . . . G4n - F#4n F4n', '. . . . . . . .', 'D#4n~ - - - B3n - - -', '. . . . . . . .', '. . . . G4n - F#4n F4n', 'E5n~ - - - C5n - - -', 'D#5n~ - - - B4n - - -', '. . . . . . . .', '. . . . G5n/ - E5n -', '. . . . . . . .', '. . . . D5n - B4n -', '. . . . . . . .', '. . . . B4n/ - E5n -', 'E5n - - - F#5n - - -', 'F#5n~ - - - D#5n - B4n -'), gate=.6)
    l = s.solo('lead', 'hook', -18, .12, 'green', wet=.2); VL = bars('E5n^! - - - G5n - F#5n F5n', '. . . . . . . .', 'E5n! - - G5n - - C5n -', 'D#5n~ - - - . . . .', 'E5n^! - - - G5n - F#5n F5n', '. . . . . . . .', 'A5n! - - G5n - - E5n -', 'F#5n~ - - - D#5n - F#5n -'); l.riff(0, VL); l.riff(8, oct_(S)); VS_ = '. . . . . . . . | . . . . G4n - F#4n F4n | E4n~ - - - . . . . | . . . . F#4n - A4n - | . . . . . . . . | . . . . G4n - F#4n F4n | E4n - - - C5n - - - | B4n~ - - - D#5n - - -'; sung(s, 'hook', -18.0, [(0, VS_, 0), (8, S.replace('!', '').replace('~', ''), 0)])
    g = s.two('gtr', 'chord', -17.6, ('hardcore', 'saw+crunch'), lag=.003); g.riff(0, bars(SR1, SR2, 'C3! - C3m C3m C3! - C3 C3', 'B2! - B2m B2m D#3! - B2 -', SR1, SR2, 'A2! - A2m A2m A2! - A2 A#2', 'B2! . B2! . B2! B2 D#3 D#3')); PC_ = lambda c: f'{c}! - {c} {c} - {c} {c} {c}'; g.riff(8, bars(*[PC_(ROOT[c]) for c in SC_[:6]], 'A2! - A2 A2 A#2! - A#2 A#2', 'B2! . B2! . B2! B2 D3 D#3')); w = s.two('wall', 'chord', -20.5, ('crunch', 'hardcore'), w=.6, insts=('black', 'green'), curve='high'); w.riff(8, bars(*[st(x) for x in ('E3w', 'C4M', 'E3w', 'G3M', 'G3M', 'E3w')], 'A3o! A3o A3o A3o A#3o! A#3o A#3o A#3o', st('B3M'))); return s


# ================================================================== act 2: it clicks
@new
def boss2():
    """Three bars of gallop, the lamp, a click, a bar of nothing. Four times, higher every time, exactly where it was; what gallops is the giants' tune."""
    s = take('boss2', 'gtr', 'bass', 'wall', 'lead', 'wub', 'brass', 'gang tib', 'choir'); UP = (0, 3, 5, 7); X1 = 'E2! . E2m E2m E2! . E2m E2m D3! . E2m E2m G2! . E2m E2m'; X2 = 'F#2! . F#2m F#2m F#2! . F#2m F#2m A2! . A2m A2m B2! . D3! .'
    X3 = ('B2! . B2m B2m D3! . D3m D3m E3! . E3m E3m D3! . D#3! .', 'B2! . B2m B2m B2! . B2m B2m D3! . D3m D3m D#3! D#3 D#3 D#3', 'E3! . E3 . D3! . D3 . B2! . B2 . D3! . D#3! .', 'E2! . . . E2! . . . E2! - - - . . . .'); g = s.two('gtr', 'base', -18.4, ('hardcore', 'saw+crunch'), lag=.003); b = s.bass(-18.4); s.w_ = []
    for k, u in enumerate(UP):
        rf = bars(*[tr(x, u) for x in (X1, X2, X3[k])]); g.riff(4*k, rf, S4); b.riff(4*k, deep(rf).replace('m', '').replace('E0', 'E1').replace('F#0', 'F#1').replace('G0', 'G1'), S4)
        s.w_ += [(16*k+a, l, m+u, r_, None if f is None else f+u, v) for a, l, m, r_, f, v in [(0, 1, 28, 2, 40, 1), (1, .5, 28, 0, None, 1), (1.5, 1, 40, 3, None, 1), (2.5, .5, 38, 0, None, 1), (3, 1, 31, 4, None, 1), (4, 1, 30, 3, None, 1), (5, 1, 30, 3, None, 1), (6, 2, 33, (3, 4, 6, 8)[k], 35, 1), (8, 1, 35, 2, None, 1), (9, 1, 35, 3, None, 1), (10, 1, 38, 4, None, 1), (11, 1, 39, 6, None, 1)]]
    wub(s, 'base', -14.2, s.w_, lows=-4, hi=2100, growl=.7, res=2.2, sub=.8); T3_ = 'B4n - - - D5n - D#5n -'; end = 'E5n! - E5n! - E5n~! - - .'
    brass(s, -19.0, [(4*k, tr(bars(lk(N, 0, 1) if k % 2 == 0 else 'G4n! - - - F#4n G4n B4n - | A4n - - - B4n - D5n -', 'B3o! - - - D4o! - - .' if k < 3 else 'E4M! - E4M! - E4M! - - .'), u), .5) for k, u in enumerate(UP)], 'horns', wall=.4, men=3, bright=.8); crew(s, 'giants', -19.5, [e for k, u in enumerate(UP) for e in score(tr(lk(N, 0, 1), u).replace('n', ''), 4*k)], wet=.3)
    gangs(s, 'base', -20, [(14, q, 'hey') for q in (0, 1, 2)], name='gang three'); w = s.two('wall', 'hot', -19.0, ('crunch', 'hardcore'), w=.6, insts=('black', 'green'), curve='high', strum=True); l = s.solo('lead', 'hot', -19, .2, 'black', wet=.12)
    for k, u in enumerate(UP): d = 0 if k < 2 else -12; fix = lambda t: tr(t, u); w.riff(4*k, bars(fix('E3w! E3w E3w E3w D3M! D3M G3M! G3M'), fix('D3M! D3M D3M D3M A3o! A3o B3w! B3w'), fix('B3M! B3M D4M! D4M E4w! E4w D4M! D#4o' if k < 2 else 'E3o! - D3o! - B3o! - D4o! D#4o') if k < 3 else fix('E3M! - E3M! - E3M! - . .'), rest())); l.riff(4*k, bars(tr(oct_(lk(N, 0, 1)) if k % 2 == 0 else oct_(lk(N, 2))+' | A5n - - - B5n - - -', u if k < 2 else u-12), tr(T3_ if k < 3 else end, u), rest()))
    choir_(s, 'choir', -21, [(12, 0, 4, (59, 62, 66, 71)), (13, 0, 4, (61, 64, 69)), (14, 0, 3, (59, 63, 66, 71))], 'hot', size=5); return s


# ================================================================== the band room: the three songs of the house, without drums and bass, because those are yours (at.roots stays)
@new
def band1():
    """Morning. NO BRAKES, but nobody is in a hurry: two clean guitars, an organ with the window open, somebody whistles it at the end."""
    s = take('band1', 'twang', 'whistle'); PE = tr(P, -5); M = bars(lk(PE, 0, 1, 2, 3), lk(PE, 0, 1), 'E5n! - - C#5n - - G#4n -', 'F#4n - B4n - D#5n~ - - -', 'C#5n! - - A4n - - E4n -', 'D#5n! - - B4n - - F#4n -', 'E5n! - - C#5n - - G#4n -', 'B4n~ - - - G#4n - E4n -', 'C#5n - B4n - A4n - G#4n -', 'F#4n~ - - - D#4n - F#4n -', 'E4n~ - - - - - - -', '- - . . B3n - D#4n -').replace('!', '')
    d = twang(s, 'twang', -18.0, pan_=.35, trem=2, depth=.35, wet=.6, gain=1.7, inst='black'); d.riff(0, M); whistle(s, 'whistle', -24, score(oct_(lk(M, 8, 9, 10, 11, 12, 13)).replace('n', ''), 8)+score('G#5 - - - F#5 - E5 - | F#5~ - - - B5~ - - -', 14), pan_=-.2, wet=.4); return s


@new
def band2():
    """Loud. The giants' tune as a punk song, and a room that is waiting for a drummer."""
    s = take('band2', 'gtr', 'wall', 'lead', 'gang hook'); g = s.two('gtr', 'base', -17.6, ('hardcore', 'crunch')); A = bars('E2! E2 E2 E2! E2 E2 D3! E2', 'G2! G2 A2! A2 E2! E2 E2 E2', 'E2! E2 E2 E2! E2 E2 D3! E2', 'G2! G2 A2! A2 B2! B2 D3! D3'); g.riff(0, A, n=8); g.riff(8, bars(*[f'{c}! {c}m {c}m {c} {c}m {c}m {c} {c}m' for c in [ROOT[c] for c in V1]])); g.riff(16, bars(acc(*['E2' if c == 'T' else ROOT[c] for c in CH[:-1]]), 'B2! . B2! . B2! B2 D3 D#3'))
    w = s.two('wall', 'base', -20.5, ('crunch', 'crunch'), w=.6, insts=('black', 'green'), curve='high'); w.riff(4, bars('E3w! - - - E3w - D3M -', 'G3M! - A3o! - E3w! - - -', 'E3w! - - - E3w - D3M -', 'G3M! - A3o! - B3o! - D4M! -')); w.riff(16, bars(*[st('E3w' if c in 'TE' else oct_(ROOT[c])+'M') for c in CH])); l = s.solo('lead', 'base', -18.4, .1, 'green', wet=.2); NT = bars('E5n! - - . D5n E5n G5n .', 'D5n - C5n - B4n~ - . .', 'E5n! - - . D5n E5n G5n .', 'D5n - E5n - F#5n - . .'); l.riff(0, NT, n=8); ride(s, (('lead',), 0, 8, [('pk', 1900, -3.5, .8), ('pk', 420, 2, .9)]), (('lead',), 0, 8, -2.2))
    VT = {'E': 'B4n~ - - - . . . .', 'G': 'D5n~ - - - B4n - G4n -', 'A': 'E5n - - - C#5n - A4n -', 'C': 'G5n~ - - - E5n - C5n -', 'D': 'F#5n~ - - - A5n - F#5n -', 'B': 'F#5n~ - - - D#5n - B4n -'}; l.riff(8, bars(*[VT[c] for c in V1])); l.riff(16, N8); sung(s, 'base', -19.5, [(16, N8.replace('!', '').replace('~', ''), 0)]); return s


@new
def band3():
    """Late. BAD WIRING through a tape that forgets nothing, a foot on the wah, room for a bass as wide as a door."""
    s = take('band3', 'answer'); e = twang(s, 'answer', -18.0, 'base', .1, wet=.5, amp='crunch', curve='lead', gain=1.0, seed=4, inst='green'); after(e, tapes(1.5, .5, .55, 3200)); e.riff(0, bars('B4n/ - - - A#4n - A4n -', 'G4n - - E4n~ - - - .', '. . . . . . . .', '. . . . E4n - C#5n -', 'B4n/ - - - A#4n - A4n -', 'G4n - - E4n~ - - - .', 'D5n/ - - - C#5n - C5n -', 'A4n~ - - - . . . .', 'G4n~ - - - E4n - G4n -', 'A4n - A4n - A#4n - A#4n -', 'B4n~ - - - - - - -', '. . . . . . . .', 'E5n~ - - - D5n - C5n -', 'D5n - - - C#5n - A4n -', 'B4n/ - - - A#4n - A4n -', 'F#4n~ - - - D#4n - . .')); return s


def bake55(k, dry=False):
    """the same desk as v050/floor10.bake, then the lane folder"""
    s = NEW[k](); out, info = desk10(s); out = together(out, getattr(s, 'ceil', -2.0)) if len(out) > 1 else out; out = s.over(s, out) if hasattr(s, 'over') else out; gate(s, out, info); print('   seams '+' '.join(f'{q} {v:.1f}' for q, v in info['seam'].items())); save(s, out)
    if dry: return
    d = LANE55/'new'/SLUG; d.mkdir(parents=True, exist_ok=True)
    for q, f in files_of(k, s).items(): assert len(out[q]) == s.N; put55(d/(f+'.ogg'), out[q], D10/(f+'.ogg'), QX.get(f, Q.get(q, .3)))


if __name__ == '__main__':
    import traceback; a = [x for x in sys.argv[1:] if x[0] != '-']
    if '--parse' in sys.argv:
        from stock55 import scan
        for k in a or NEW:
            try: s = NEW[k](); o = T.CUES[k](); n, b, h, who = scan(s); same = (s.bpm, s.bars, s.N, s.ats, s.show if hasattr(s, 'show') else 0, list(s.stemset)) == (o.bpm, o.bars, o.N, o.ats, o.show if hasattr(o, 'show') else 0, list(o.stemset)); print(f'{k:6s} form and marks {"same" if same else "DIFFER"}; theme riff {b} hook {h} {who if b or h else ''}; {len(s.parts)} players; rubs {rubs(s)[:12]}')
            except Exception: print(k, 'BROKEN', traceback.format_exc()[-900:])
        sys.exit()
    for k in a:
        try: bake55(k, '--dry' in sys.argv)
        except Exception: print(k, 'FAILED', traceback.format_exc()[-1800:])
        sys.stdout.flush()
