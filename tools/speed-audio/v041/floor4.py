"""Floor 4 of THE PIT, ON AIR: wide open major punk on the riff of TAKE IT BACK, 140 bpm, from a wet night roof to sunrise.   ./run.sh floor4.py <cue>... [--dry]    ./run.sh floor4.py --json"""
from rig41 import *
import hashlib
SLUG, BPM, D4 = 'on-air', 140, SA/'Pit/Music/on-air'
JOY1, JOY2, JOY4 = 'E2! . E2 E3 . C#3 B2 .', 'A2! . B2 . E2! - - .', 'A2! . B2 . C#3! - B2 -'; JOY = f'{JOY1} | {JOY2} | {JOY1} | {JOY4}'
def st(c, n=8): return f'{c}! '+' '.join([c]*(n-1))
def ch(r, pat): return ' '.join({'X': r+'!', 'x': r, '.': r+'m', '_': '.', '-': '-', 'k': r+'x'}[c] for c in pat)
def bars(*b): return ' | '.join(b)
def up8(t): return re.sub(r'([A-G]#?)(\d)', lambda m: f'{m[1]}{int(m[2])+1}', t)
CUES = {}
def cue(f): CUES[f.__name__] = f; return f
LOUD = {'base': -14.7, 'hot': -18.4}
def loop(n, name, stems=None, bpm=BPM, **k): return Tune('onair_'+name, name, bpm, n, stems=stems or dict(LOUD), **k)
def shot(name, n, tail, level, ring, **k): s = Tune('onair_'+name, name, BPM, n, loop=False, tail=tail, stems={'base': level}, **k); s.ring = ring; return s
def band(s, amps=('hardcore', 'crunch'), wall=('crunch', 'crunch'), one=False, **k): return Band(s, amps, wall, stems=('base',)*3 if one else ('base', 'hot', 'hot'), **{**dict(wlevel=-22.5, llevel=-19.5, kit=dict(room=4, kick=2, snare=2, t60=.75), lead=dict(inst='green', wet=.24)), **k})
def clean(s, level=-20, stem='base', pan_=.0, name='clean', inst='green', wet=.3, dly=.3, **k): return s.track(name, stem, inst, level, pan_, 'clean', None, gain=1.8, strum=True, fx=lambda s_, y, t: chorus(y, whole(.6, s) if s.loop else .6, 1.6, 9, .3)+verb(y, 'plate', 1.8, wet, 3)+echo(y, s.beat*.75, .4, dly), **{'seed': 6, **k})
def boom(B, s, bar, q=0, what='kick low rimshot crash crash2'): [B.K.kit.hit(s.at(bar, q), d, 1.08, tight=True) for d in what.split()]


# ------------------------------------------------------------------ the climb
@cue
def quiet():
    s = loop(8, 'quiet', {'base': -24.5}, ghosts=0); s.tgt = TGT+np.array([-8, -6, 0, 3, 2, 0, -2, -4, -6]); c = clean(s, -20, pan_=-.25, wet=.45, dly=.45); d = clean(s, -24, pan_=.4, name='clean2', inst='black', wet=.5, dly=.5, seed=8)
    c.riff(0, 'E2a - - - - - B3n - | G#3n~ - - - F#3n - E3n - | C#3w - - - - - . . | . . E3n - F#3n - G#3n - | A2M - - - - - C#4n - | B3n~ - - - G#3n - E3n - | B2s - - - - - . . | . . . . C#3n - B2n -'); d.riff(0, '. . . . . . . . | . . . . B4n~ - - - | . . . . . . . . | G#4n~ - - - - - . . | . . . . . . . . | . . . . E5n~ - - - | . . . . C#5n~ - - - | F#4n~ - - - - - . .')
    b = s.bass(-24); b.riff(0, 'E1n - - - - - - - | - - - - . . . . | C#2n - - - - - - - | - - - - . . B1n - | A1n - - - - - - - | - - - - . . . . | B1n - - - - - - - | - - - - . . . .'); K = s.kit(level=-29, room=6, t60=1.2); [K.kit.hit(s.at(b_, q), n, v) for b_, q, n, v in ((0, 0, 'floor', .35), (1, 2, 'wash', .22), (2, 0, 'floor', .3), (3, 3, 'ride', .3), (4, 0, 'floor', .35), (5, 2, 'wash', .24), (6, 0, 'floor', .3), (7, 2, 'stick', .4), (7, 3.5, 'stick', .3))]; return s


@cue
def crawl():
    """Rain on tar paper: the riff with a hand on the strings."""
    s = loop(16, 'crawl', {'base': -17}, ghosts=.5); s.tgt = TGT+np.array([0, 0, 0, 0, -1, -1, -2, -2, -2]); B = band(s, ('crunch', 'crunch'), one=True, glevel=-21.5, blevel=-18, klevel=-17.5, wlevel=-25); c = clean(s, -21, pan_=.35)
    M = lambda t: re.sub(r'([A-G]#?\d)!?(?= |$)', r'\1m', t); G1 = {'kick': 'x.....x...x.....', 'stick': '....x.......x...', 'hat': 'x.h.x.hgx.h.x.hg'}; G2 = {'kick': 'x..x..x...x..x..', 'stick': '....x..x....x...', 'ride': 'x...x...x...x...', 'floor': '..............o.'}
    B.sec(0, 8, M(JOY), 'E1n . E1n E2n . C#2n B1n . | A1n . B1n . E1n - - . | E1n . E1n E2n . C#2n B1n . | A1n . B1n . C#2n - B1n -', G1, None, None, f='......tf', name='rain'); B.sec(8, 4, None, 'C#2n - C#2n C#2n - C#2n G#1n B1n | A1n - A1n A1n - A1n C#2n E2n | E1n - E1n E1n - E1n G#1n B1n | B1n - B1n B1n - A1n G#1n F#1n', G2, None, None, crash='wash', name='between two billboards'); B.sec(12, 4, M(JOY), 'E1n . E1n E2n . C#2n B1n . | A1n . B1n . E1n - - . | E1n . E1n E2n . C#2n B1n . | A1n . B1n . C#2n - B1n -', {**G1, 'floor': 'x..x..x.........'}, bars('. '*8, 'A3o! . B3o . E3o! - - .', '. '*8, 'A3o! . B3o . C#4o! - B3o -'), None, crash=None, f='S..S..TF', name='rain')
    c.riff(4, '. . . . . . . . | . . . . G#4n~ - F#4n E4n | . . . . . . . . | . . E4n F#4n G#4n - B4n - | C#4w - - - - - E4n G#4n | A3M - - - - - C#4n E4n | E3M - - - B4n - G#4n - | B3M - - - F#4n - D#4n - | . . . . . . . . | . . . . B4n~ - G#4n F#4n | . . . . . . . . | . . . . . . . .'); return s


@cue
def crawl2():
    """Up the steel: a tom pattern like climbing, a twang that looks over the edge."""
    s = loop(16, 'crawl2', {'base': -17}, ghosts=.2); s.tgt = TGT+np.array([0, 0, 0, 0, -1, -1, -2, -2, -2]); B = band(s, ('crunch', 'crunch'), one=True, glevel=-21.5, blevel=-18, klevel=-17, wlevel=-25, kit=dict(room=4, kick=1, toms=3, t60=.8)); c = clean(s, -20.5, pan_=-.2, inst='black', dly=.45); T1 = {'floor': 'x..x..x.x..x..x.', 'rack': '......o.......oo', 'kick': 'x.......x.......', 'chik': '....x.......x...'}; T2 = {**T1, 'snare': '....x.......x...', 'hat': 'x.h.x.h.x.h.x.h.'}
    V = bars('E2m . . E2m . . E2m .', '. . E2m . B2m . C#3m .', 'E2m . . E2m . . E2m .', 'A2! - - - . . B2m B2m'); b = bars('E1n . E1n E1n . E1n E1n .', 'E1n . E1n E1n B1n . C#2n .', 'E1n . E1n E1n . E1n E1n .', 'A1n - - A1n - - B1n -'); TW = 'E3n/~ - - - B2n - E3n - | F#3n - G#3n - B3n~ - - - | E3n/~ - - - B2n - E3n - | C#4n - B3n - G#3n - F#3n -'
    B.sec(0, 4, V, b, T1, None, None, name='ladder', f=None); B.sec(4, 4, V, b, T1, None, None, name='ladder, a tune', crash=None); c.riff(4, TW); B.sec(8, 4, 'C#3! - - - - - . . | A2! - - - - - . . | E3! - - - - - . . | B2! - - - A2! - B2! -', 'pump', T2, None, 'G#4n~ - - - E4n - C#4n - | E4n~ - - - C#4n - - - | B4n~ - - - G#4n - E4n - | F#4n~ - - - C#4n - D#4n -', name='wind'); B.sec(12, 4, V, b, T2, bars('. '*8, '. '*8, 'E4M! - - - . . . .', 'A3M! - - - . . B3M! -'), None, crash='crash2', f='F.F.FFLL', name='ladder'); c.riff(12, TW); return s


# ------------------------------------------------------------------ the fights
P1 = {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}; P2 = {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}; BIG = {'kick': 'x..x..x.x.x.....', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}; HALF = {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'china': 'x...x...x...x...'}
@cue
def fight1():
    s = loop(24, 'fight1', ghosts=.2); B = band(s); L = '. . . . . . . . | . . . . B4n^ - G#4n E4n | . . . . . . . . | E5n - C#5n - F#5n^! - E5n - '
    B.sec(0, 8, JOY, 'low', P1, up8(JOY).replace('E3!', 'E3o!').replace('E3 ', 'E3o ').replace('E4', 'E4o'), L, name='riff'); C = bars(st('E3'), 'B2! B2 B2 B2 B2 B2 B2 D#3', st('C#3'), 'A2! A2 A2 A2 B2! - B2 B2'); W = bars(st('E3M'), st('B3M'), st('C#4w'), 'A3M! A3M A3M A3M B3M! B3M B3M B3M')
    B.sec(8, 8, C, 'pump', BIG, W, 'G#4n - B4n - E5n~ - - - | F#5n - E5n D#5n B4n - - - | E5n - G#5n - F#5n - E5n - | C#5n - E5n - F#5n~ - - - | G#5n~ - - - F#5n - E5n - | D#5n - F#5n - B5n~ - - - | G#5n - E5n - C#5n - E5n - | A5n - E5n - F#5n - D#5n -', name='open sky'); B.sec(16, 4, 'A2! - - - - - A2 B2 | C#3! - - - - - C#3 D#3 | E3! - - - D#3! - - - | B2! - - - - - . .', 'pump', HALF, 'A3M! - - - - - - - | C#4w! - - - - - - - | E4M! - - - B3M! - - - | F#3s! - - - B3M! - - -', 'C#5n/~ - - - E5n - - - | G#5n~ - - - F#5n - E5n - | B5n^~ - - - G#5n - - - | F#5n% - - - - - - -', f='SSSSTTFF', name='half time'); B.sec(20, 4, JOY, 'low', P2, W.replace('E3M', 'E4M'), 'E5n! . E5n G#5n . F#5n E5n . | C#5n - E5n - B4n - - . | E5n! . E5n G#5n . F#5n E5n . | A5n - G#5n - F#5n^! - E5n -', crash='crash2', name='riff, both feet')
    gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (8, 10, 12, 14)]+[(3, 3, 'hey'), (7, 3, 'hey'), (23, 2, 'oi'), (23, 3, 'oi')]); return s


@cue
def fight2():
    s = loop(24, 'fight2', ghosts=.2); B = band(s, ('hardcore', 'saw+crunch'), ('crunch', 'hardcore'), kit=dict(room=2, kick=2.5, snare=2, t60=.5), lead=dict(inst='black', wet=.16)); R = bars('B2! B2 . B2 D3! - E3 .', '. E3 . D3 B2! - A2 G#2', 'B2! B2 . B2 D3! - E3 .', 'F#3! - E3 - D#3! - C#3 -')
    B.sec(0, 8, R, 'low', P2, up8(R).replace('B3 ', 'B3o ').replace('B3!', 'B3o!'), '. . . . . . . . | . . F#5n^ - F#5n E5n D5n B4n | . . . . . . . . | A#4n - C#5n - F#5n - A#5n -', name='cable riff'); C = bars('G2! G2 G2 . G2 G2 G2 A2!', '- A2 A2 . A2 A2 A2 B2!', '- B2 B2 . B2 B2 B2 E3!', '- E3 E3 . D#3! - C#3 -')
    B.sec(8, 8, C, 'low', P1, bars('G3M! G3M G3M . G3M G3M G3M A3M!', '- A3M A3M . A3M A3M A3M B3M!', '- B3M B3M . B3M B3M B3M E4M!', '- E4M E4M . D#4M! - C#4M -'), 'D5n~ - - - B4n - D5n - | E5n~ - - - C#5n - E5n - | F#5n~ - - - D#5n - B4n - | E5n - G#5n - F#5n - E5n -', name='pushing'); wub(s, 'base', -19, [(16*4+k*2+q, l, m, r_, None, 1) for k, m in enumerate((35, 35, 38, 40, 35, 35, 30, 34)) for q, l, r_ in ((0, 1, (2, 3)[k % 2]), (1, 1, (1, 4)[k % 2]))])
    B.sec(16, 4, 'B2! - - - - - . . | D3! - - - E3! - - - | B2! - - - - - . . | F#2! - - - A#2! - - -', None, {**HALF, 'floor': '..............xx'}, 'B3! - - - - - . . | D4! - - - E4! - - - | B3! - - - - - . . | F#3! - - - A#3! - - -', 'F#5n^! - - - - - - - | . . . . . . . . | B5n^! - - - - - A5n F#5n | C#5n% - - - E5n% - F#5n% -', f='SSSSSSSS', crash='china', name='on the wub'); B.sec(20, 4, R, 'low', {**P2, 'kick': 'x.x.x.x.x.x.x.x.'}, up8(R).replace('B3 ', 'B3o ').replace('B3!', 'B3o!'), 'B5n^! - - - - - - - | F#5n E5n D5n B4n F#5n E5n D5n B4n | B5n^! - - - - - - - | A#5n - F#5n - C#5n - A#4n -', name='cable riff'); gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (8, 10, 12, 14)]+[(1, 0, 'oi'), (5, 0, 'oi'), (21, 0, 'oi')]); return s


@cue
def arena():
    s = loop(32, 'arena', ghosts=.25); B = band(s, ('hardcore', 'crunch'), ('crunch', 'saw')); V = bars(ch('E2', 'X..X..X.'), ch('E2', 'X.......'), ch('C#3', 'X..X..X.'), 'A2! - - A2m B2! - B2m B2m'); C = bars('A2! - A2 A2 - A2 A2 A2', 'E3! - E3 E3 - E3 E3 E3', 'B2! - B2 B2 - B2 B2 B2', 'C#3! - C#3 C#3 B2! - A2 -'); W = bars(st('A3M'), st('E3M'), st('B3M'), 'C#4w! C#4w C#4w C#4w B3M! B3M A3M A3M')
    B.sec(0, 8, V, bars('E1n E1n G#1n B1n E1n E1n B1n G#1n', 'E1n E1n G#1n B1n C#2n B1n G#1n B1n', 'C#2n C#2n E2n G#2n C#2n C#2n B1n G#1n', 'A1n A1n C#2n A1n B1n B1n D#2n B1n'), {'kick': 'x...x...x...x...', 'rimshot': '....X.......X...', 'hatl': 'x.h.x.h.x.h.x.h.'}, bars('. '*8, 'E4o! - - - D#4o! - - -', '. '*8, 'C#4o! - - - D#4o! - - -'), None, name='verse'); B.sec(8, 8, C, 'pump', BIG, W, 'C#5n~ - - - E5n - A5n - | G#5n~ - - - F#5n E5n - - | F#5n~ - - - D#5n - B4n - | E5n - G#5n - F#5n - E5n - | A5n~ - - - F#5n - E5n - | B5n^~ - - - G#5n - E5n - | F#5n - D#5n - F#5n - B5n - | G#5n - E5n - C#5n - - -', name='chorus')
    B.sec(16, 4, JOY, 'low', P2, None, 'E5n! . E5n G#5n . F#5n E5n . | C#5n - E5n - B4n - - . | E5n! . E5n G#5n . F#5n E5n . | A5n - G#5n - F#5n^! - E5n -', crash='crash2', name='riff'); B.sec(20, 2, None, None, {'kick': 'x..x..x.x..x..x.', 'floor': '..x...x...x...x.', 'rimshot': '....X.......X...'}, None, None, f=None, crash=None, name='drums'); B.sec(22, 2, None, 'E1n . E1n E2n . C#2n B1n . | A1n . B1n . C#2n - B1n -', {'kick': 'x..x..x.x..x..x.', 'floor': '..x...x...x...x.', 'rimshot': '....X.......X...'}, None, None, f='S.S.SSTTFFLL', crash=None, name='drums and bass')
    B.sec(24, 8, 'C#3! - - - - - C#3 B2 | A2! - - - - - A2 B2 | E3! - - - - - E3 D#3 | B2! - - - - - B2 - | C#3! - - - - - C#3 B2 | A2! - - - - - A2 B2 | F#2! F#2 F#2 F#2 G#2! G#2 G#2 G#2 | A2! A2 A2 A2 B2! B2 B2 B2', 'pump', {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}, bars(st('C#4w'), st('A3M'), st('E4M'), st('B3M'), st('C#4w'), st('A3M'), 'F#3w! F#3w F#3w F#3w G#3w! G#3w G#3w G#3w', 'A3M! A3M A3M A3M B3M! B3M B3M B3M'), 'G#5n~ - - - E5n - C#5n - | E5n~ - - - C#5n - A4n - | B4n - E5n - G#5n~ - - - | F#5n - E5n - D#5n - B4n - | C#6n~ - - - G#5n - E5n - | C#5n - E5n - A5n~ - - - | A5n% - - - B5n% - - - | C#6n% - - - D#6n% - - -', f='SSTTFFLL', name='the whole city'); gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (8, 10, 12, 14, 24, 26, 28)]+[(19, 3, 'go')]); claps(s, 'hot', -27, reps(20, 4, ((1,), (3,)))); return s


@cue
def mini():
    """HOT AIR: a brass band's idea of itself, played by punks. Oom, pah, and a very important melody."""
    s = loop(24, 'mini', ghosts=0); B = band(s, ('crunch', 'crunch'), ('crunch', 'fuzz'), lead=dict(inst='black', amp='fuzz', wet=.14), glevel=-19.8, blevel=-17); O = lambda c: f'. {c}M . {c}M . {c}M . {c}M'; OB = lambda a, b: f'{a}n . {b}n . {a}n . {b}n .'; hn = s.track('horn', 'base', 'green', -19.4, .12, 'fuzz', 'lead', amount=.6, seed=9, fx=lambda s_, y, t: y+verb(y, 'room', .7, .25, 4))
    G = bars(O('B2'), O('B2'), O('F#2'), O('F#2'), O('F#2'), O('F#2'), O('B2'), 'B2M! . F#2M! . B2M! . . .'); b = bars(OB('B1', 'F#1'), OB('B1', 'F#1'), OB('F#1', 'C#2'), OB('F#1', 'C#2'), OB('F#1', 'C#2'), 'F#1n . G#1n . A#1n . C#2n .', OB('B1', 'F#1'), 'B1n! . F#1n! . B1n! . . .'); M = "B3n/ - - B3n D#4n - F#4n - | B4n/~ - - - G#4n - F#4n - | E4n/ - - E4n C#4n - A#3n - | F#3n~ - - - - - . . | C#4n/ - - C#4n E4n - G#4n - | A#4n/~ - - - F#4n - E4n - | D#4n - E4n F4n F#4n - D#4n - | B3n! . F#3n! . B3n! . . ."; OP = {'kick': 'x...x...x...x...', 'snare': '..x...x...x..xgx', 'chik': '..x...x...x...x.'}
    B.sec(0, 8, G, b, OP, None, '. . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . F#5n^ - E5n C#5n | . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . F#5n! B5n!', f=None, name='inspection'); hn.riff(0, M); B.sec(8, 4, bars('G2! - - - . . . .', '. . . . G2x G2x . .', 'F#2! - - - . . . .', 'F#2! . F#2! . F#2! F#2 G#2 A#2'), 'low', {'kick': 'x...............', 'snare': '....o..o..o.oooo', 'low': 'x...............'}, None, "G4n - B4n - D5n - G5n - | F5n - E5n - D5n - C#5n - | A#4n - C#5n - F#5n - A#5n - | C#6n! . A#5n! . F#5n! . . .", f=None, crash='china', name='a speech')
    B.sec(12, 12, bars(*[ch(c, 'XxxxXxxx') for c in ('B2', 'B2', 'F#2', 'F#2', 'F#2', 'F#2')], 'B2! B2 B2 B2 D#3! - E3 F3', 'F#3! . C#3! . B2! B2 A#2 A2', ch('G#2', 'XxxxXxxx'), ch('E2', 'XxxxXxxx'), 'C#3! C#3 C#3 C#3 F#2! F#2 F#2 F#2', 'B2! . F#2! . B2! . . .'), 'low', P2, bars(*[st(c) for c in ('B3M', 'B3M', 'F#3M', 'F#3M', 'F#3M', 'F#3M')], 'B3M! B3M B3M B3M B3M B3M B3M B3M', 'F#3M! . F#3M! . B3M! B3M B3M B3M', st('G#3w'), st('E3M'), 'C#4w! C#4w C#4w C#4w F#3M! F#3M F#3M F#3M', 'B3M! . F#3M! . B3M! . . .'), up8(M)+' | B4n~ - - - G#4n - D#5n - | E5n~ - - - B4n - G#4n - | E5n - G#5n - F#5n - C#5n - | B4n! . F#4n! . B4n! . . .', f='S.S.F.F.', name='somebody let the air out'); hn.riff(12, M+' | G#4n~ - - - D#4n - B3n - | G#4n~ - - - E4n - B3n - | C#4n - E4n - A#3n - C#4n - | B3n! . F#3n! . B3n! . . .'); gangs(s, 'hot', -24, [(3, 2, 'hey'), (7, 2, 'hey'), (11, 3, 'oi'), (15, 2, 'hey'), (19, 2, 'hey'), (23, 2, 'hey')]); return s


# ------------------------------------------------------------------ the headliner (the song itself plays there; these are for before, between and in case)
@cue
def boss1():
    s = loop(16, 'boss1', ghosts=.1); B = band(s, ('saw+hardcore', 'hardcore'), ('hardcore', 'crunch')); R = bars('E2! - - - E2! . G2! -', '- - A2 - B2! - A2 G2', 'E2! - - - E2! . G2! -', '- - A2 - C3! - B2 -'); ST = {'kick': 'x.x.....x.x.....', 'floor': 'x.x.....x.x.....', 'rimshot': '....X.......X...'}
    B.sec(0, 8, R, 'low', ST, up8(R).replace('E3!', 'E3o!').replace('G3!', 'G3o!'), '. . . . . . . . | . . E5n^ - D5n B4n A4n G4n | . . . . . . . . | . . . . G5n^ - F#5n -', name='it walks'); B.sec(8, 4, 'C3! - - - - - C3 D3 | E3! - - - - - E3 D3 | C3! - - - - - C3 D3 | G3! - F#3! - D3! - B2! -', 'pump', P1, bars(st('C4M'), st('E4w'), st('C4M'), 'G3M! G3M F#3M! F#3M D4M! D4M B3M! B3M'), 'G5n~ - - - E5n - G5n - | B5n~ - - - A5n - G5n - | E5n - G5n - C6n~ - - - | B5n - A5n - F#5n - D#5n -', name='light beams'); B.sec(12, 4, R, 'low', P2, up8(R), 'E5n! . E5n! . G5n^! - - - | - - E5n D5n B4n - - - | E5n! . E5n! . G5n^! - - - | A5n - G5n - F#5n - D#5n -', name='it runs'); claps(s, 'hot', -26, reps(0, 8, ((1,), (3,)))); gangs(s, 'hot', -23, [(b, 1, 'hey') for b in (0, 2, 4, 6)]+[(11, 2, 'go')]); return s


@cue
def boss2():
    s = loop(16, 'boss2', ghosts=.1); B = band(s, ('hardcore', 'saw+crunch'), ('saw', 'crunch')); R = bars('A2% - - - C3% - - -', 'D3! - C3 - A2 . G2 G#2', 'A2% - - - C3% - - -', 'E3! - D#3! - D3! - B2! -')
    B.sec(0, 8, R, 'pump', P1, up8(R), 'A4n C5n E5n C5n A4n C5n E5n C5n | D5n^! - - - C5n A4n G4n - | E5n C5n A4n C5n E5n C5n A4n C5n | B4n - D#5n - F#5n - B5n -', name='fuses'); B.sec(8, 4, 'F2! - - - - - . . | G2! - - - - - . . | A2! - - - - - . . | B2! - - - G#2! - - -', None, HALF, bars(st('F3M'), st('G3M'), st('A3w'), 'B3M! B3M B3M B3M G#3M! G#3M G#3M G#3M'), 'A5n~ - - - F5n - - - | B5n~ - - - G5n - - - | C6n~ - - - A5n - - - | D#6n~ - - - B5n - - -', crash='china', name='behind it'); wub(s, 'base', -18.6, [(32+k*2+q, 1, m, r_, None, 1) for k, m in enumerate((29, 29, 31, 31, 33, 33, 35, 32)) for q, r_ in ((0, (1, 3)[k % 2]), (1, (2, 4)[k % 2]))]); B.sec(12, 4, R, 'pump', P2, up8(R), 'A5n! . A5n! . C6n^! - - - | A5n G5n E5n D5n C5n - A4n - | A5n! . A5n! . C6n^! - - - | E5n% - D#5n% - D5n% - B4n% -', name='fuses, sparking'); gangs(s, 'hot', -23, [(b, 0, 'hey') for b in (8, 9, 10, 11)]); return s


@cue
def boss3():
    s = loop(16, 'boss3', ghosts=.1); B = band(s, ('hardcore', 'saw+hardcore'), ('crunch', 'hardcore')); C = bars('E3! E3 E3 E3 . E3 E3 B2!', '- B2 B2 B2 . B2 B2 C#3!', '- C#3 C#3 C#3 . C#3 C#3 A2!', '- A2 A2 A2 B2! . B2! .')
    B.sec(0, 8, JOY, 'low', {**P2, 'kick': 'x.x.x.x.x.x.x.x.'}, bars(st('E4M'), 'A3M! A3M B3M B3M E3M! E3M E3M E3M', st('E4M'), 'A3M! A3M B3M B3M C#4w! C#4w B3M B3M'), 'E5n! . E5n G#5n . F#5n E5n . | C#5n - E5n - B4n - - . | E5n! . E5n G#5n . F#5n E5n . | A5n - G#5n - F#5n^! - E5n - | B5n! . B5n G#5n . F#5n E5n . | C#5n - D#5n - E5n - - . | B5n! . B5n G#5n . F#5n E5n . | E5n - F#5n - G#5n - B5n -', name='on its knees'); B.sec(8, 8, C, 'low', BIG, bars('E4M! E4M E4M E4M E4M E4M E4M B3M!', '- B3M B3M B3M B3M B3M B3M C#4w!', '- C#4w C#4w C#4w C#4w C#4w C#4w A3M!', '- A3M A3M A3M B3M! . B3M! .'), 'G#5n~ - - - F#5n - E5n - | F#5n~ - - - D#5n - B4n - | E5n - G#5n - C#6n~ - - - | A5n - E5n - F#5n! . D#5n! .', f='SSSSTTTTFFFF', name='the master fader'); gangs(s, 'hot', -22, [(b, 0, 'hey') for b in range(8, 16)]); return s


# ------------------------------------------------------------------ moving
@cue
def chase():
    """220: the fastest thing in the game. Every eight bars the floor is a step higher."""
    s = loop(32, 'chase', {'base': -13.6}, bpm=220, ghosts=0); B = band(s, ('hardcore', 'hardcore'), ('crunch', 'hardcore'), one=True, kit=dict(room=1, kick=2, snare=2, t60=.35), lead=dict(inst='black', wet=.12), blevel=-18.4); F1 = {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}; F2 = {'kick': 'x.x.x.x.x.x.x.x.', 'snare': '..X...X...X...X.', 'crash2': 'x...x...x...x...'}
    R = bars('E3! E3 E3 E3 D3! - B2 -', 'E3! E3 E3 E3 G#3! - F#3 -', 'E3! E3 E3 E3 D3! - B2 -', 'A2! - B2 - D3! - D#3 -'); L = 'E5n E5n G#5n E5n F#5n E5n D5n B4n | E5n - - - B4n - D5n - | E5n E5n G#5n E5n F#5n E5n D5n B4n | C#5n - D5n - F#5n - B5n -'
    B.sec(0, 8, R, 'low', F1, None, L, name='run'); [p.riff(8, q, tr=2, n=8) for p, q in ((B.g, R), (B.b, low(R)), (B.l, 'B4n B4n E5n B4n G#5n E5n B4n E5n | G#5n - - - F#5n - E5n - | B4n B4n E5n B4n G#5n E5n B4n E5n | A5n - G#5n - F#5n - D#5n -'))]; s.drums(B.K, 8, 8, F1, 'crash2', 'SSSSSSSS')
    B.sec(16, 8, bars('A2! A2 A2 A2 A2 A2 A2 A2', 'A2 A2 A2 A2 B2! B2 B2 B2', 'C#3! C#3 C#3 C#3 C#3 C#3 C#3 C#3', 'C#3 C#3 C#3 C#3 D#3! D#3 D#3 D#3', 'E3! E3 E3 E3 E3 E3 E3 E3', 'E3 E3 E3 E3 F#3! F#3 F#3 F#3', 'G#3! G#3 G#3 G#3 G#3 G#3 G#3 G#3', 'A3! . A3! . B3! . B3! .'), 'low', F2, bars('A3M! - - - - - - -', '- - - - B3M! - - -', 'C#4w! - - - - - - -', '- - - - B3M! - - -', 'E4M! - - - - - - -', '- - - - F#4w! - - -', 'G#4w! - - - - - - -', 'A4! . A4! . B4! . B4! .'), 'C#5n~ - - - - - - - | - - - - D#5n - F#5n - | E5n~ - - - - - - - | - - - - F#5n - B5n - | G#5n~ - - - - - - - | - - - - A5n - F#5n - | B5n~ - - - - - G#5n - | A5n! . A5n! . B5n! . B5n! .', f='S.S.S.S.', name='up the steps'); B.sec(24, 2, None, None, {'kick': 'x.x.x.x.x.x.x.x.', 'floor': 'x..x..x.x..x..x.', 'snare': '..X...X...X...X.'}, None, None, f=None, crash='china', name='drums, do not look down'); B.sec(26, 6, bars(*[ch(c, 'xxxxxxxx') for c in ('E2', 'E2', 'G2', 'G2')], 'A2! A2 A2 A2 A2 A2 A2 A2', 'B2! . B2! . B2! B2 C#3 D#3'), 'low', F1, bars('. '*8, '. '*8, 'G3M! - - - - - - -', '- - - - - - - -', 'A3M! - - - - - - -', 'B3M! . B3M! . B3M! - - -'), 'E5n% - - - - - - - | - - - - D5n% - B4n% - | G5n% - - - - - - - | - - - - D5n% - B4n% - | A5n% - - - - - - - | B5n! . B5n! . B5n^! - - -', f='SSSSSSSS', name='it is right behind you')
    gangs(s, 'base', -26, [(b, 0, 'hey') for b in (16, 18, 20, 22)]+[(25, 2, 'go')]); return s


@cue
def glide():
    """Wings: open strings, a slide guitar with the whole sky to itself, drums at half the speed."""
    s = loop(32, 'glide', {'base': -14.6}, ghosts=.3); s.tgt = TGT+np.array([0, 0, 0, 0, -.5, -.5, -.5, 0, 0]); B = band(s, ('crunch', 'crunch'), ('crunch', 'crunch'), one=True, kit=dict(room=6, kick=1.5, snare=2, t60=1.1), lead=dict(inst='green', wet=.38, dly=.75), strum=True, lag=.006); B.g.ring(59, 64)
    A = 'E2r! - - E2r - - E2r - | - - E2r - E2r - E2r - | A2r! - - A2r - - A2r - | - - A2r - A2r - B2r - | C#3r! - - C#3r - - C#3r - | - - C#3r - B2r - G#2r - | A2r! - - A2r - - A2r - | B2r! - - - B2r - - -'; b = 'E1n - - E1n - - E1n - | - - B1n - E2n - B1n - | A1n - - A1n - - A1n - | - - E2n - C#2n - B1n - | C#2n - - C#2n - - C#2n - | - - G#1n - B1n - G#1n - | A1n - - A1n - - A1n - | B1n - - B1n - - F#1n -'; H1 = {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'ride': 'x...x...x...x...'}; H2 = {'kick': 'x.....x...x...x.', 'rimshot': '........X.......', 'wash': 'x...x...x...x...', 'crash2': 'x...............'}
    B.sec(0, 8, A, b, H1, None, 'B4n/~ - - - - - - - | - - G#4n - F#4n - E4n - | C#5n/~ - - - - - - - | - - E5n - C#5n - B4n - | E5n/~ - - - - - - - | - - G#5n - F#5n - E5n - | C#5n~ - - - E5n~ - - - | D#5n~ - - - F#5n~ - - -', name='step off the edge'); B.sec(8, 8, A, b, H2, bars(*[f'{c}! - - - - - - -' for c in ('E4M', 'E4M', 'A3M', 'A3M', 'C#4w', 'C#4w', 'A3M', 'B3M')]), 'G#5n/~ - - - - - - - | - - F#5n - E5n - B4n - | E5n/~ - - - - - - - | - - F#5n - A5n - G#5n - | G#5n/~ - - - - - - - | - - B5n - G#5n - E5n - | A5n~ - - - F#5n - E5n - | F#5n~ - - - B5n~ - - -', name='higher')
    B.sec(16, 8, 'F#2r! - - - - - - - | - - - - . . . . | C#3r! - - - - - - - | - - - - . . . . | A2r! - - - - - - - | - - - - . . . . | B2r! - - - - - - - | - - - - B2 B2 B2 B2', 'F#1n - - - - - - - | - - - - C#2n - F#1n - | C#2n - - - - - - - | - - - - G#1n - C#2n - | A1n - - - - - - - | - - - - E1n - A1n - | B1n - - - - - - - | B1n B1n B1n B1n B1n B1n B1n B1n', {'floor': 'x.....x...x.....', 'low': 'x...............', 'bell': '....x.......x...'}, None, 'A4n~ - - - C#5n - - - | F#5n~ - - - - - - - | E5n~ - - - G#4n - - - | C#5n~ - - - - - - - | C#5n~ - - - E5n - - - | A5n~ - - - - - - - | F#5n~ - - - D#5n - - - | F#5n% - - - B5n% - - -', f='SSSSTTTTFFFF', crash='wash', name='through the cloud'); B.sec(24, 8, A, b, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'}, bars(*[st(c) for c in ('E4M', 'E4M', 'A3M', 'A3M', 'C#4w', 'C#4w', 'A3M', 'B3M')]), 'B5n/~ - - - - - G#5n - | - - F#5n - E5n - G#5n - | A5n/~ - - - - - E5n - | - - C#5n - E5n - F#5n - | G#5n/~ - - - - - E5n - | - - C#5n - G#5n - B5n - | C#6n~ - - - B5n - A5n - | F#5n~ - - - D#5n - B4n -', f='SSTTFFLL', name='above it, full speed'); return s


@cue
def plug():
    """One clean guitar at sunrise that plays the chorus of TAKE IT BACK; then the others hear it and join."""
    s = loop(24, 'plug', {'base': -17.5}, ghosts=.2); s.tgt = TGT+np.array([-2, -2, 0, 2, 0, -1, -1, -1, -2]); B = band(s, ('crunch', 'crunch'), one=True, glevel=-20.5, wlevel=-24, llevel=-21, blevel=-19, klevel=-17, strum=True); c = clean(s, -18.4, wet=.3, dly=.2); H = 'D5n - D5n E5n - D5n B4n - | A4n - - F#4n A4n - D5n - | E5n - - - - - D5n B4n | B4n~ - - - - - . . | E5n - E5n G5n - E5n C5n - | F#5n - - D5n A4n - D5n - | B4n~ - - - G4n - A4n - | B4n - A4n - F#4n - A4n -'
    c.riff(0, 'G2M - - G2M - G2M G2M - | D3M - - D3M - D3M D3M - | E2w - - E2w - E2w E2w - | E2w - - - . . D3n B2n | C3M - - C3M - C3M C3M - | D3M - - D3M - D3M D3M - | G2M - - G2M - G2M G2M - | D3M - - - D3s - D3M -'); c.riff(8, 'G2M - G2M G2M - G2M G2M G2M | D3M - D3M D3M - D3M D3M D3M | E2w - E2w E2w - E2w E2w E2w | E2w - E2w E2w - E2w D3M D3M | C3M - C3M C3M - C3M C3M C3M | D3M - D3M D3M - D3M D3M D3M | G2M - G2M G2M - G2M G2M G2M | D3M - D3M D3s - D3s D3M D3M')
    m = clean(s, -20, pan_=.15, name='tune', inst='black', wet=.35, dly=.3, seed=11); m.riff(2, '. . . . . . . . | . . B4n - D5n - B4n - | . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . A4n B4n'); m.riff(8, H); bl = r = 'G1n - - G1n - - B1n - | D2n - - D2n - - A1n - | E1n - - E1n - - G1n - | E1n - - E1n - G1n A1n B1n | C2n - - C2n - - E2n - | D2n - - D2n - - A1n - | G1n - - G1n - - B1n - | D2n - - D2n - C2n B1n A1n'
    B.sec(8, 8, None, bl, {'kick': 'x.....x...x.....', 'stick': '....x.......x...', 'hat': 'x.h.x.h.x.h.x.h.'}, None, None, f='..S.SSFF', crash='wash', name='they hear it'); B.sec(16, 8, 'G2! - G2 G2 - G2 G2 G2 | D3! - D3 D3 - D3 D3 D3 | E3! - E3 E3 - E3 E3 E3 | E3 - E3 E3 - E3 D3 B2 | C3! - C3 C3 - C3 C3 C3 | D3! - D3 D3 - D3 D3 D3 | G2! - G2 G2 - G2 G2 G2 | D3! - - - D3! - - -', 'pump', {'kick': 'x..x..x.x.x.....', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}, bars(*[f'{q}! - - - {q} - - -' for q in ('G3M', 'D4M', 'E3w', 'E3w', 'C4M', 'D4M', 'G3M', 'D4M')]), H, f='S...S...', name='all of them'); return s


# ------------------------------------------------------------------ short figures
def one(name, n, tail, level, ring, **k): s = shot(name, n, tail, level, ring, ghosts=0); return s, band(s, one=True, **{**dict(wlevel=-22.5), **k})
def last(B, s, bar, q, g, b, w, l): pre = '. '*int(q*2); post = ' -'*(7-int(q*2)); B.g.riff(bar, pre+g+post, gate=3); B.b.riff(bar, pre+b+post, gate=3); B.w.riff(bar, pre+w+post, gate=3); B.l.riff(bar, pre+l+post, gate=3); boom(B, s, bar, q)
@cue
def clear():
    s, B = one('clear', 2, 2.3, -14.1, 4.2); B.g.riff(0, JOY1); B.b.riff(0, low(JOY1)); B.w.riff(0, st('E3M')); B.l.riff(0, 'E5n! . E5n G#5n . F#5n E5n .'); s.drums(B.K, 0, 1, P1, 'crash', 'SSTF', vary=False); B.g.riff(1, 'A2! . B2 . E2! - - -', gate=2.5); B.b.riff(1, 'A1n! . B1n . E1n! - - -', gate=2.5); B.w.riff(1, 'A3M! . B3M . E4M! - - -', gate=2.5); B.l.riff(1, 'C#5n - D#5n - B5n^! - - -', gate=2.5); [B.K.kit.hit(s.at(1, q), d, 1.05) for q in (0, 1) for d in ('kick', 'rimshot')]; boom(B, s, 1, 2); gangs(s, 'base', -23, [(1, 2, 'hey')]); return s
@cue
def sting():
    s, B = one('sting', 1, 1.7, -14.8, 2.3); B.g.riff(0, 'E2! E2 . G2! - A#2! - -', gate=1.0); B.b.riff(0, 'E1n! E1n . G1n! - A#1n! - -'); B.w.riff(0, '. . . G3! - A#3! - -'); B.l.riff(0, '. . . . . E5n^! - -', gate=2); [B.K.kit.hit(s.at(0, q), d, 1.05, tight=q == 0) for q in (0, .5, 1.5, 2.5) for d in ('kick', 'rimshot', 'stack')]; boom(B, s, 0, 2.5); return s
@cue
def pickup():
    s, B = one('pickup', 1, 1.86, -15.5, 2.6); B.g.riff(0, 'A2M! . B2M! E3M! - - - -', gate=2); B.b.riff(0, 'A1n! . B1n! E2n! - - - -', gate=2); B.l.riff(0, 'E5n . F#5n B5n^! - - - -', gate=2); [B.K.kit.hit(s.at(0, q), d, 1, tight=q == 0) for q in (0, 1) for d in ('kick', 'snare')]; boom(B, s, 0, 1.5, 'kick rimshot crash'); return s
@cue
def down():
    s, B = one('down', 1, 1.96, -16.2, 2.6); B.g.riff(0, 'E3! D#3 D3 C#3 C3!v - - -', gate=1.4); B.b.riff(0, 'E2n! D#2n D2n C#2n C2n! - - -', gate=1.4); B.l.riff(0, 'B4n A#4n A4n G#4n E4nv! - - -', gate=1.4); fill(B.K, 0, 'SSTTMMFF', 0); boom(B, s, 0, 2, 'kick low china'); return s
@cue
def start():
    s, B = one('start', 2, .85, -14.6, 3.75); [B.K.kit.hit(s.at(0, q), 'stick', 1) for q in (0, 1, 2, 3)]; fx_track(s, 'base', -26, [(s.at(0, 1), scr(s.beat*3, 3, True))]); B.g.riff(1, JOY1.replace('B2 .', 'B2! -')); B.b.riff(1, low(JOY1)); B.w.riff(1, 'E3M! . E3M E3M . C#4w B3M! -'); B.l.riff(1, '. . . . . F#5n B5n^! -', gate=1.5); s.drums(B.K, 1, 1, P1, 'crash', None, vary=False); boom(B, s, 1, 3); gangs(s, 'base', -23, [(1, 3, 'go')]); return s
@cue
def win():
    s, B = one('win', 8, 4.0, -12.6, 14.4); C = 'E3! - E3 E3 - E3 E3 E3 | B2! - B2 B2 - B2 B2 B2 | C#3! - C#3 C#3 - C#3 C#3 C#3 | A2! - A2 A2 - B2! - B2 | '+JOY1+' | '+JOY2+' | '+JOY1; B.g.riff(0, C); B.b.riff(0, low(C, True)); B.w.riff(0, bars(st('E4M'), st('B3M'), st('C#4w'), 'A3M! A3M A3M A3M A3M B3M! B3M B3M', st('E4M'), 'A3M! A3M B3M B3M E3M! E3M E3M E3M', st('E4M'))); B.l.riff(0, 'G#5n - G#5n B5n - G#5n E5n - | F#5n - - D#5n B4n - D#5n - | E5n - E5n G#5n - F#5n E5n - | C#5n - E5n - A5n F#5n - - | E5n! . E5n G#5n . F#5n E5n . | C#5n - E5n - B4n - - . | E5n! . E5n G#5n . F#5n E5n .'); s.drums(B.K, 0, 4, BIG, 'crash', 'SSTTFF'); s.drums(B.K, 4, 3, P2, 'crash2', 'S.S.SSTTFFLL')
    B.g.riff(7, 'A2! . B2! . E2! - - -', gate=4); B.b.riff(7, 'A1n! . B1n! . E1n! - - -', gate=4); B.w.riff(7, 'A3M! . B3M! . E4M! - - -', gate=4); B.l.riff(7, 'A5n! . F#5n! . B5n~! - - -', gate=4); [boom(B, s, 7, q) for q in (0, 1, 2)]; gangs(s, 'base', -21, [(b, 0, 'hey') for b in (0, 1, 2, 3)]+[(7, q, 'hey') for q in (0, 1, 2)], n=16); return s


def together(out, ceil=-1.25):
    """Both layers share one gain, so that their sum stays below -1 dBFS; it wraps round the seam."""
    from scipy.ndimage import minimum_filter1d, convolve1d
    p = np.abs(sum(out.values())).max(1); g = minimum_filter1d(np.minimum(1, db(ceil)/np.maximum(p, 1e-6)), 289, mode='wrap'); w = np.hanning(291)[1:-1]; g = convolve1d(g, w/w.sum(), mode='wrap').astype(F)[:, None]; return {k: x*g for k, x in out.items()}


def write_json():
    sys.path.insert(0, str(HERE.parent/'pit')); import music_lib as ML; J = {}
    for k, f in CUES.items():
        s = f(); assert (D4/(k+'.ogg')).exists(), k; c = dict(file=k, bars=s.bars, loop=s.loop)
        if 'hot' in s.stemset: c['hot'] = k+'_hot'
        c['gain'] = 1.0
        if not s.loop: c['seconds'] = round(s.L, 3)
        if s.bpm != BPM: c['bpm'] = s.bpm
        J[k] = c
    t = D4/'music.json.new'; t.write_text(json.dumps(dict(bpm=BPM, beatsPerBar=4, title='ON AIR', cues=J), indent=1)+'\n'); os.replace(t, D4/'music.json'); ML.meta(D4, True); [ML.meta(f) for f in sorted(D4.iterdir()) if f.suffix in ('.ogg', '.json')]; print(len(J), 'cues', sum(f.stat().st_size for f in D4.iterdir())/1e6, 'MB')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x[0] != '-']
    if '--json' in sys.argv: write_json()
    elif '--parse' in sys.argv: [print(k, s.bars, round(s.L, 2), riffbars(s), rubs(s)) for k in a or CUES for s in [CUES[k]()]]
    else:
        D4.mkdir(exist_ok=True)
        for k in a:
            s = CUES[k](); out, info = desk(s); out = together(out) if len(out) > 1 else out; gate(s, out, info); save(s, out)
            if '--dry' not in sys.argv:
                for q, x in out.items(): assert len(x) == s.N; ogg(D4/(k+('' if q == 'base' else '_hot')+'.ogg'), x, 4)
