"""Floor 2, DEATH BY CATERING, 172 bpm, A minor: a surf and ska band in a kitchen, and nobody on bass until boss3.   ./music_run.sh music_floor2.py [cue ...] [--dry]"""
from music_lib import *
S = 'death-by-catering'; BPM = 172
ORDER = 'quiet crawl crawl2 fight1 fight2 arena mini boss1 boss2 boss3 sushi lift clear sting pickup down win start'.split()
def C(bars, lufs, low=-5.0, **k): s = Cue(BPM, bars, lufs, **k); s.low = low; return s      # the hole where the bass was; boss3 and win fill it
def hits(p, bar, grid, vel=1.0):
    for n, bs in grid.items():
        for b in bs: p.kit.hit(p.song.at(bar, b), n, vel)
def cr(K, *bars, v=1.0): [K.kit.hit(K.song.at(b), 'crash' if i % 2 == 0 else 'crash2', v) for i, b in enumerate(bars)]
def twang(s, name='twang', stem='base', level=-19.5, pan=-.1, gain=1.7, seed=3, wet=.45, inst='green'): p = s.part(name, stem, inst, level, pan, 'clean', gain=gain, seed=seed, feel=.003, fx=springy(wet, 2.4)); p.melodic = True; return p
def skank(s, stem='base', level=-22, pan=.55): return s.part('skank', stem, 'black', level, pan, 'clean', gain=1.6, seed=5, hp=220, fx=springy(.18, 1.2))
UPS = {'A': 'A3w', 'D': 'D4w', 'E': 'E3M', 'F': 'F3M', 'G': 'G3M', 'C': 'C4M', 'B': 'B3w', 'F#': 'F#3w', 'Bb': 'Bb3M'}
def ska(p, bar, seq, gate=.35, tr=0): [p.riff(bar+k, f'. {UPS[r]} . {UPS[r]} . {UPS[r]} . {UPS[r]}', gate=gate, down=False, tr=tr) for k, r in enumerate(seq) if r]
def bub(seq, step=.5): return ' | '.join(f'{UPS[r]}, {UPS[r]} . {UPS[r]} {UPS[r]}, {UPS[r]} . {UPS[r]}' for r in seq)
SURF = {'kick': 'x.......x.x.....', 'snare': '....X.X.....X...', 'ride': 'x.x.x.x.x.x.x.x.'}; PUNK = {'kick': 'x.....x.x.....x.', 'rimshot': '....X.......X...', 'hat': 'x.x.x.x.x.x.x.x.'}; TWO = {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'hat': 'x.x.x.x.x.x.x.x.'}
A1, A2_, A4 = shift(R1, 0, 'n'), shift(R2, 0, 'n'), shift(R4, 0, 'n'); ARIFF = shift(RIFF, 0, 'n')      # single notes, play with tr=5


@cue(S)
def quiet():
    """A tap, a fridge, a spoon that taps the riff on a counter by itself."""
    s = C(8, -24); s.tilt = -1; j = s.perc('kitchen', level=-21, room=-4, t60=1.3, rk='hall', drive=1)
    for k in (0, 4): beat(j, k, {'spoon': 'o...g.g...g.g...'}); beat(j, k+1, {'spoon': 'g...g...o.......'})
    hits(j, 2, {'pot': [0]}, .4); hits(j, 3, {'knife': [1, 2.5]}, .45); hits(j, 5, {'panhi': [3]}, .35); hits(j, 6, {'chop': [0, 1, 2]}, .5); hits(j, 7, {'plates': [1]}, .22); s.make('fridge', 'base', -39, lambda s, n, t: hum(s, n, 'fridge', 60, 1))
    organ(s, 'drone', 'base', -27, [(0, 'A3k, - - - - - - - | - - - - - - . .', .5, 0), (4, 'A3k, - - - - - - - | - - - - . . . .', .5, 0), (6, 'C4n, - D4n, - A3n, - - - | - - - - . . . .', .5, 0)], -.3, .6, fx=lambda s, y, t: y*.3+verb(y, 'hall', 3, .9, 4, 200, 3500), vib=.012)
    g = twang(s, level=-25, wet=.9); g.riff(2, 'E3n~, - - - - - - - | F3n, - - - E3n~, - - -'); g.riff(7, '. . . . A2n~, - - - '); return s


@cue(S)
def crawl():
    """Ska on tiptoe: rim clicks, skank, organ bubbling, and a twangy guitar doing the missing bass player's job."""
    s = C(16, -17); K = s.kit(level=-17.5, kick=-1, room=-2, t60=.4); j = s.perc('kitchen', level=-22, room=-12); g = twang(s, level=-18.6); sk = skank(s, level=-22.5)
    g.riff(0, ARIFF, tr=5); g.riff(4, ARIFF, tr=5); g.riff(8, 'F2n - A2n C3n . A2n F2n . | G2n - B2n D3n . B2n G2n . | A2n - C3n E3n . C3n A2n . | A2n . G2n . E2n - - - | F2n - A2n C3n . A2n F2n . | G2n - B2n D3n . B2n G2n . | E3n! - D3n - B2n - G#2n - | C3n! . D3n . A2n! . . .')
    P = ['A']*8+['F', 'G', 'A', 'A', 'F', 'G', 'E', None]; ska(sk, 4, P[4:]); organ(s, 'bubble', 'base', -24, [(8, bub(P[8:15]), .5, 0)], -.5, .9)
    beat(K, 0, {'kick': '....x.......x...', 'stick': '....x.......x..o', 'hat': 'x.h.x.h.x.h.x.h.'}, 15); beat(K, 8, {'open': '..............h.'}, 6); fill(K, 7, 'S.sTTF', 2.5); hits(K, 15, {'rimshot': [0, 1, 2], 'kick': [0, 1, 2], 'crash': [2]}, .9); fill(K, 15, 'tMFf', 3)
    beat(j, 0, {'spoon': '..x..x....x..x..', 'pan': '..............o.'}, 15); beat(j, 4, {'chop': 'x.....x...x.....'}, 11); hits(j, 3, {'knife': [2]}, .8); hits(j, 11, {'plates': [2]}, .35); s.chords = {k: r for k, r in enumerate(P) if r}; return s


@cue(S)
def crawl2():
    """The freezer: a western standoff in D minor. Toms, a trembling guitar, one long organ note, knives being honed."""
    s = C(16, -17.2); K = s.kit(level=-18.2, room=3, t60=1.0); j = s.perc('kitchen', level=-23, room=-6, t60=1.1); g = twang(s, level=-18.8, wet=.6); w = s.part('shiver', 'base', 'black', -21.5, .45, 'clean', gain=1.7, seed=8, hp=150, fx=chain_fx(tremolo(172/60*2, .8), springy(.4, 2.4)))
    g.riff(0, '. . . . D3n - F3n - | A3n~ - - - - - - - | G3n - F3n - E3n - C#3n - | D3n~ - - - - - - - | . . . . D3n - F3n - | Bb3n~ - - - - - A3n - | G3n - E3n - C#3n - E3n - | D3n~ - - - - - - - '); g.riff(8, shift(RIFF, 0, 'n'), tr=10); g.riff(12, 'Bb3n - A3n - G3n - F3n - | E3n - F3n - G3n - Bb3n - | A3n~ - - - C#4n - E4n - | F3n! . G3n . D3n! . . .')
    for k, r in enumerate(['D4w', 'D4w', 'A3M', 'D4w', 'D4w', 'Bb3M', 'A3M', 'D4w', 'D4w', 'F3M', 'D4w', 'F3M', 'Bb3M', 'G3w', 'A3M']): w.riff(k, f'{r} - - - - - - -', vel=.8)
    beat(K, 0, {'floor': 'x.....o.x...o.o.', 'rack': '....h.......h..o', 'chik': '....x.......x...'}, 15); beat(K, 8, {'low': 'x.......x.......', 'snare': '....h..g....h.gg'}, 6); fill(K, 14, 'ttMMffFF'); hits(K, 15, {'floor': [0, 1, 2], 'low': [0, 1, 2], 'rimshot': [0, 1, 2]}, .9); K.kit.hit(s.at(8), 'wash', .6)
    for k in (1, 5, 9, 13): hits(j, k, {'knife': [2, 3]}, .8)
    beat(j, 0, {'spoon': '......x.......x.'}, 15); hits(j, 7, {'pot': [2, 3]}, .6); organ(s, 'line', 'base', -25, [(4, 'A4n, - - - - - - - | Bb4n, - - - - - - - | A4n, - - - - - G4n, - | F4n, - - - . . . . | A4n, - - - - - - - | C5n, - - - - - - - | D5n, - - - - - - - | C5n, - - - . . . .', .5, 0)], -.5, .8, fx=springy(.4), vib=.01); s.chords = {0: 'D', 1: 'D', 3: 'D', 7: 'D', 8: 'D', 10: 'D'}; return s


@cue(S)
def fight1():
    """Surf punk at full tilt: the riff picked twice per note, a ska chorus in F G A C, a bar of pans against a bar of band."""
    s = C(16, -13, hot=True); K = s.kit(level=-15.6, room=1); j = s.perc('kitchen', level=-21, room=-12, drive=1.5); g = twang(s, level=-18.4, wet=.35); r2 = s.pair('thin', 'base', -21.8, 'crunch', w=.8, hp=170); sk = skank(s, level=-22)
    g.riff(0, pick2(ARIFF), step=.25, tr=5); g.riff(4, pick2('A2n - C3n B2n A2n - G#2n - | A2n - E3n - F3n E3n D3n C3n | B2n - D3n C3n B2n - G#2n - | E3n - F3n E3n D3n C3n B2n G#2n'), step=.25); r2.riff(0, shift(RIFF, 1), tr=-7, vel=.9); r2.riff(4, 'A3w! . . . . . A3w . | A3w . . . . . . . | E3M! . . . . . E3M . | E3M! . E3M . E3M E3M E3M E3M')
    P = ['F', 'G', 'A', 'C']; ska(sk, 8, P, .4); r2.riff(8, 'F3! - F3 F3 - F3 F3 - | G3! - G3 G3 - G3 G3 - | A3! - A3 A3 - A3 A3 - | C4! - C4 C4 C4! B3 A3 G3'); g.riff(8, 'A3n! - C4n A3n - F3n A3n - | B3n! - D4n B3n - G3n B3n - | C4n! - E4n C4n - A3n C4n - | G4n! - E4n - D4n C4n B3n G3n')
    for q in (12, 14): g.riff(q, A1, tr=5); r2.riff(q, shift(R1, 1), tr=-7)
    g.riff(15, A4, tr=5); r2.riff(15, shift(R4, 1), tr=-7); beat(K, 0, SURF, 8); beat(K, 8, {**TWO, 'open': '....x.......x...'}, 4); cr(K, 0, 4, 8, 12); fill(K, 3, 'S.TTFF', 2.5); fill(K, 7, 'SSTTMMFF'); fill(K, 11, 'S.S.SSSS'); beat(K, 12, PUNK); beat(K, 14, PUNK); beat(K, 13, {'kick': 'x.......x.......'}); beat(K, 15, {'kick': 'x...x...x.......', 'rimshot': 'X...X...X.......'}); fill(K, 15, 'TTFF', 3)
    beat(j, 0, {'pan': '..x...x...x...x.', 'spoon': 'x.xxx.xxx.xxx.xx'}, 12); beat(j, 13, {'pan': 'X..X..X.....X.X.', 'panhi': '..x..x..xxX..x.x', 'pot': 'x.....x.....x...', 'chop': 'x.x.x.x.x.x.x.x.'}); hits(j, 7, {'plates': [3]}, .6)
    organ(s, 'stab', 'hot', -19.5, [(0, '. . . . . . A4w! . | . . . . A4w! . A4w . | . . . . . . A4w! . | . . . . E4M! - - -', .5, 0), (4, 'A4n C5n E5n C5n A4n C5n E5n A5n | G#5n E5n C5n A4n E5n - - - | B4n D5n E5n D5n B4n D5n G#5n B5n | E5n! - D5n - B4n - G#4n -', .5, 0), (8, ' | '.join(f'{UPS[r]}! . {UPS[r]} {UPS[r]} . {UPS[r]} . {UPS[r]}' for r in P), .5, 12), (12, 'A4n . A4n A5n . G5n E5n . | . . . . . . . . | A4n . A4n A5n . G5n E5n . | C5n! . D5n . E5n! - G5n -', .5, 0)], -.3, 1.1)
    p = s.perc('more', 'hot', -20.5, drive=1.5); beat(p, 0, {'panhi': 'x..x..x...x.x...', 'clap': '....x.......x...'}, 12); beat(p, 8, {'clap': 'x...x...x...x...'}, 4); beat(p, 12, {'panhi': 'x.xxx.xxx.xxx.xx', 'clap': '....x.......x...'}, 4); l = twang(s, 'lead', 'hot', -20.5, .3, 1.9, 9, .4, 'black'); l.riff(8, pick2('C5n - F5n - E5n - C5n - | D5n - G5n - F5n - D5n - | E5n - A5n - G5n - E5n - | G5n - E5n - C5n - B4n G#4n'), step=.25)
    s.chords = {**{k: 'A' for k in (0, 1, 2, 4, 5, 12, 14)}, 6: 'E', 7: 'E', 8: 'F', 9: 'G', 10: 'A', 11: 'C'}; return s


@cue(S)
def fight2():
    """Ska-core in D minor; every second bar limps in seven plus nine sixteenths. Half time in the middle, organ on top like a siren."""
    s = C(16, -13, hot=True); K = s.kit(level=-15.6, room=1); j = s.perc('kitchen', level=-21, room=-12, drive=1.5); r2 = s.pair('thin', 'base', -20.8, 'crunch', w=.85, hp=165, gain=1.1); sk = skank(s, level=-21.5, pan=0); g = twang(s, level=-20.5, wet=.3)
    X = 'D3! D3 . D3 F3 . D3 . | C3! C3 . C3 E3! - C3 A2'; Y = 'D3! D3 . D3 F3 . G3 . | Ab3! - G3 F3 D3! - . .'; r2.riff(0, X+' | '+Y, rep=2); ska(sk, 4, ['D', 'C', 'D', 'D'], .4); g.riff(4, 'D4n . F4n A4n . G4n F4n D4n | E4n . G4n . E4n - C4n - | D4n . F4n A4n . G4n F4n D4n | Ab4n! - G4n F4n D4n! - . .')
    r2.riff(8, 'Bb2M! - - - - - - - | - - - - C3M - - - | D3w! - - - - - - - | - - - - A2M - - - '); g.riff(8, 'D4n - F4n - Bb4n - A4n - | G4n - F4n - E4n - C4n - | D4n - F4n - A4n - D5n - | C#5n~ - - - A4n - E4n -'); r2.riff(12, shift(R1+' | '+R2, 0), tr=10); r2.riff(14, shift(R1, 0), tr=10); r2.riff(15, 'F3! . G3 . D3! . . .'); g.riff(12, shift(R1+' | '+R2, 0, 'n'), tr=22)
    beat(K, 0, {**TWO, 'kick': 'x.x...x.x...x...'}, 8); beat(K, 8, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'bell': 'x...x...x...x...'}, 4); beat(K, 12, TWO, 3); cr(K, 0, 4, 8, 12); beat(K, 15, {'kick': 'x...x...x.......', 'rimshot': 'X...X...X.......'}); fill(K, 15, 'SSTTFF', 2.5); fill(K, 7, 'S.STTF', 2.5); fill(K, 11, 'SSSSTTTTFFFFSSSS', 0); [beat(K, k, {'stack': '......X.......X.'}) for k in (1, 3, 5, 7)]
    beat(j, 0, {'pan': '....x.......x...', 'spoon': 'x.x.x.x.x.x.x.x.', 'chop': '..x...x...x...x.'}, 8); beat(j, 8, {'pot': 'x.....x.........', 'pan': '........X.......', 'spoon': 'x.xxx.xxx.xxx.xx'}, 4); beat(j, 12, {'panhi': 'x..x..x.x..x..x.', 'pan': '....X.......X...'}, 3)
    organ(s, 'siren', 'hot', -19, [(0, 'D5n D5n F5n D5n A5n - G5n F5n | E5n E5n G5n E5n C5n - E5n - | D5n D5n F5n D5n A5n - C6n A5n | Ab5n! - G5n F5n D5n - - -', .5, 0), (4, 'D5w . . D5w . . D5w . | C5M . . C5M . . C5M . | D5w . . D5w . . D5w . | Ab4M! - - - D5w! - . .', .5, 0), (8, 'D5n - - - F5n - - - | E5n - - - G5n - - - | F5n - - - A5n - - - | C#5n - E5n - A5n - G5n -', .5, 0), (12, 'D5n . D5n D6n . C6n A5n . | F5n! . G5n . D5n! - - - | D5n . D5n D6n . C6n A5n . | F5n! . G5n . D5n! . . .', .5, 0)], .2, 1.2)
    p = s.perc('more', 'hot', -20.5, drive=1.5); beat(p, 0, {'clap': 'x...x...x...x...', 'panhi': '..xx..xx..xx..xx'}, 8); beat(p, 8, {'taiko': 'x..x..x...x..x..', 'clap': '....x.......x...'}, 4); beat(p, 12, {'clap': 'x...x...x...x...', 'panhi': 'xx.xxx.xxx.xxx.x'}, 3); s.chords = {0: 'D', 1: 'C', 2: 'D', 4: 'D', 5: 'C', 6: 'D', 8: 'Bb', 10: 'D', 11: 'A', 12: 'D', 14: 'D'}; return s


@cue(S)
def arena():
    """The dining hall: surf riff, a ska verse with an organ tune, tables going over in half time, then the riff a minor third up."""
    s = C(32, -12.7, hot=True); K = s.kit(level=-15.4, room=2, t60=.6); j = s.perc('kitchen', level=-21, room=-11, drive=1.5); g = twang(s, level=-18.6, wet=.35); r2 = s.pair('thin', 'base', -21, 'crunch', w=.85, hp=165, gain=1.1); sk = skank(s, level=-21.8, pan=.1)
    for q, tr in ((0, 5), (4, 5), (24, 8), (28, 8)): g.riff(q, pick2(ARIFF), step=.25, tr=tr); r2.riff(q, shift(RIFF, 1), tr=tr-12, vel=.95)
    V = ['A', 'A', 'G', 'G', 'F', 'F', 'E', 'E']; ska(sk, 8, V, .38); g.riff(8, 'A2n - C3n E3n - C3n A2n - | A2n - C3n E3n - G3n E3n - | G2n - B2n D3n - B2n G2n - | G2n - B2n D3n - F3n D3n - | F2n - A2n C3n - A2n F2n - | F2n - A2n C3n - E3n C3n - | E2n - G#2n B2n - G#2n E2n - | E2n! . E3n! . D3n B2n G#2n E2n')
    TUNE = 'E5n - - C5n A4n - C5n E5n | D5n - C5n - A4n - - - | D5n - - B4n G4n - B4n D5n | C5n - B4n - G4n - - - | C5n - - A4n F4n - A4n C5n | B4n - A4n - F4n - A4n - | B4n - - G#4n E4n - G#4n B4n | E5n! . D5n . B4n - G#4n -'; organ(s, 'tune', 'base', -21.5, [(8, TUNE, .5, 0), (16, 'A3w - - - - - - - | - - - - - - - - | F3M - - - - - - - | - - - - - - - - | D3w - - - - - - - | - - - - - - - - | E3M - - - - - - - | - - - - E3M E3M E3M E3M', .5, 12)], -.35, 1.1)
    r2.riff(16, 'A2w! - - - - - - - | . . . . A2 - C3 - | F2M! - - - - - - - | . . . . F2 - A2 - | D3w! - - - - - - - | . . . . D3 - F3 - | E3M! - - - - - - - | E3! . E3 . E3 E3 E3 E3'); g.riff(16, 'E4n~ - - - - - D4n C4n | B3n - C4n - A3n~ - - - | C4n~ - - - - - B3n A3n | G#3n - A3n - F3n~ - - - | F4n~ - - - - - E4n D4n | C4n - D4n - F4n - A4n - | G#4n~ - - - B4n - - - | E5n^ - - - D5n - B4n -')
    beat(K, 0, SURF, 8); beat(K, 8, {**TWO}, 8); beat(K, 16, {'kickring': 'x.....x.........', 'floor': '..........x.x...', 'rimshot': '........X.......', 'wash': 'x.......x.......'}, 7); beat(K, 17, {'low': '..........x.x.xx'}); beat(K, 19, {'rack': '........x.xx....', 'floor': '............x.xx'}); beat(K, 21, {'low': 'x.x.....x.x.xxxx'}); beat(K, 24, {**PUNK, 'kick': 'x..x..x.x..x..x.', 'open': 'x...x...x...x...', 'hat': '................'}, 8); cr(K, 0, 4, 8, 12, 16, 18, 20, 22, 24, 26, 28, 30); [fill(K, k, 'S.TTFF', 2.5) for k in (3, 11, 27)]; [fill(K, k, 'SSTTMMFF') for k in (7, 15)]; fill(K, 23, 'SSSSTTTTMMFFSSSS', 0); fill(K, 31, 'SSTTMMFF')
    beat(j, 0, {'pan': '..x...x...x...x.', 'spoon': 'x.xxx.xxx.xxx.xx'}, 8); beat(j, 8, {'chop': 'x..x..x...x.x...', 'spoon': '..x...x...x...x.'}, 8); hits(j, 16, {'plates': [0]}, .9); hits(j, 20, {'plates': [0]}, .9); beat(j, 16, {'pot': 'x...x...x...x...', 'pan': '....x.......x...'}, 7); beat(j, 24, {'pan': 'x...x...x...x...', 'panhi': '..x...x...x...xx', 'spoon': 'xxxxxxxxxxxxxxxx'}, 8)
    organ(s, 'high', 'hot', -19.5, [(0, 'A4n . A4n A5n . G5n E5n . | C5n! . D5n . A5n! - - - | A4n . A4n A5n . G5n E5n . | C5n! . D5n . E5n! - G5n -', .5, 0), (4, 'A5n E5n C5n E5n A5n E5n C5n E5n | D5n B4n G4n B4n A5n - - - | A5n E5n C5n E5n A5n E5n C5n E5n | C6n! . B5n . G#5n - E5n -', .5, 0), (24, 'C5n Eb5n G5n Eb5n C6n G5n Eb5n G5n | Eb5n! . F5n . C6n! - - - | C5n Eb5n G5n Eb5n C6n G5n Eb5n G5n | Eb5n! . F5n . G5n! - Bb5n -', .5, 0), (28, 'C5w! . . C5w . . C5w . | Eb5M! . F5M . C5w! - - - | C5w! . . C5w . . C5w . | Eb5M! . F5M . G5M! - Bb4M -', .5, 0)], .3, 1.2); l = twang(s, 'lead', 'hot', -20, .3, 1.9, 9, .4, 'black'); l.riff(8, '. . . . . . . . | . . . . E5n D5n C5n A4n | . . . . . . . . | . . . . D5n C5n B4n G4n | . . . . . . . . | . . . . C5n B4n A4n F4n | G#4n - B4n - E5n - G#5n - | B5n^ - - - A5n G#5n E5n B4n'); l.riff(16, pick2('A4n - - - - - - - | C5n - - - E5n - - - | F5n - - - - - - - | E5n - - - C5n - - - | D5n - - - - - - - | F5n - - - A5n - - - | G#5n - - - - - - - | B5n - - - G#5n - E5n -'), step=.25)
    p = s.perc('more', 'hot', -20.5, drive=1.5); beat(p, 0, {'clap': '....x.......x...', 'panhi': 'x..x..x...x.x...'}, 16); beat(p, 16, {'taiko': 'x..x..x...x.x.x.', 'clap': 'x...x...x...x...'}, 8); beat(p, 24, {'clap': 'x...x...x...x...', 'panhi': 'x..x..x...x.x...'}, 8); s.chords = {**{k: 'A' for k in (0, 1, 2, 4, 6, 16, 17)}, **{8+k: r for k, r in enumerate(V)}, 18: 'F', 19: 'F', 20: 'D', 21: 'D', 22: 'E', 23: 'E', 24: 'C', 26: 'C', 28: 'C', 30: 'C'}; return s


@cue(S)
def mini():
    """The duel. Every bar: parry, parry, parry, cut. E with a flat second, big drums, and a guitar that holds its breath."""
    s = C(16, -13.4, hot=True); s.duck = 5.5; K = s.kit(level=-17, room=3, t60=.8); j = s.perc('kitchen', level=-17.5, room=-8, t60=.8, drive=1.6); g = twang(s, level=-19, wet=.4); r2 = s.pair('thin', 'base', -21.5, 'crunch', w=.85, hp=120, gain=1.15)
    beat(j, 0, {'taiko': 'X...X...X.......', 'panhi': 'x...x...x.......', 'knife': '............X...', 'taikorim': '..x..x..xx.x..x.'}, 16); beat(K, 0, {'kick': 'x...x...x.....x.', 'floor': 'x...........x.xx'}, 16); beat(K, 8, {'snare': '............X...', 'hat': 'x.x.x.x.x.x.x.x.'}, 8); [K.kit.hit(s.at(k, 3), 'china', .9) for k in range(16)]; fill(K, 7, 'SSFFLL', 2.5); fill(K, 15, 'SSFFLL', 2.5)
    M = 'E3n! E3n F3n E3n G3n F3n E3n - | E3n! E3n F3n E3n D3n F3n E3n - | E3n! E3n F3n E3n Bb3n A3n F3n - | G3n! F3n E3n D3n E3n! - . .'; g.riff(0, pick2(M), step=.25); g.riff(4, pick2(M), step=.25); g.riff(8, pick2(shift(RIFF, 0, 'n')), step=.25, tr=12); g.riff(12, pick2(M), step=.25, tr=5); r2.riff(0, 'E3! . E3! . F3! . E3 . ', rep=8, gate=.6); r2.riff(8, shift(RIFF, 1), tr=0); r2.riff(12, 'A3! . A3! . Bb3! . A3 . ', rep=3, gate=.6); r2.riff(15, 'G3! . A3 . E3! . . .')
    l = twang(s, 'lead', 'hot', -19.5, .25, 1.9, 9, .5, 'black'); l.riff(0, 'B4n~ - - - C5n - B4n - | A4n~ - - - F4n - E4n - | B4n~ - - - D5n - C5n - | Bb4n~ - - - B4n^ - - - '); l.riff(4, 'E5n~ - - - F5n - E5n - | D5n~ - - - C5n - B4n - | E5n~ - - - G5n - F5n - | F5n~ - - - E5n^ - - -'); l.riff(8, 'E5n . E5n E6n . D6n B5n . | G5n! . A5n . E5n! - - - | E5n . E5n E6n . D6n B5n . | G5n! . A5n . B5n! - - - | A5n~ - - - Bb5n - A5n - | G5n~ - - - F5n - E5n - | A5n~ - - - C6n - Bb5n - | G5n! . A5n . E5n~! - - -')
    p = s.perc('more', 'hot', -19, drive=1.6); beat(p, 0, {'taikorim': 'x.xxx.xxx.xxx.xx', 'clap': 'x...x...x...x...', 'spoon': '..x...x...x...x.'}, 16); organ(s, 'hold', 'hot', -23, [(0, 'E4d - - - - - - - | - - - - - - - - | F4d - - - - - - - | E4d - - - - - - - ', .5, 12), (8, 'E4w! . . E4w . . E4w . | G4M! . A4M . E4w! - - - | E4w! . . E4w . . E4w . | G4M! . A4M . B4M! - - -', .5, 0)], -.4, 1.0); s.chords = {8: 'E', 10: 'E', 12: 'A', 14: 'A'}; return s


def boss(s, kit=-15.3): return s.kit(level=kit, room=2.5, t60=.7), s.perc('kitchen', level=-18.5, room=-9, drive=1.7), twang(s, level=-19, wet=.35), s.pair('thin', 'base', -20.6, 'crunch', w=.85, hp=150, gain=1.2)
@cue(S)
def boss1():
    """Eight arms, one beat: something heavy lands on every quarter while the riff crawls out of the pot."""
    s = C(16, -12.9, hot=True); K, j, g, r2 = boss(s); X = 'A3! . A3! . A3! . A3 G3 | A3! . C4! . Bb3! . A3 . '; r2.riff(0, X, rep=2, gate=.7); g.riff(0, 'A2n - - - C3n - Bb2n - | A2n - - - G2n - E2n - | A2n - - - C3n - D3n - | Eb3n - D3n - C3n - Bb2n - '); r2.riff(4, shift(RIFF, 1), tr=-7); g.riff(4, pick2(ARIFF), step=.25, tr=5)
    r2.riff(8, 'F3M! - F3M . F3M - E3M - | F3M! - F3M . G3M! - - - | A3w! - A3w . A3w - G3M - | A3w! - C4M . B3! - - - | F3M! - F3M . F3M - E3M - | F3M! - F3M . G3M! - - - | E3M! - E3M . E3M - E3M - | C4! . D4 . A3! . . .'); g.riff(8, 'A3n - - C4n - - A3n - | G3n - - A3n B3n - - - | C4n - - E4n - - C4n - | B3n - - C4n D4n - - - | A3n - - C4n - - F4n - | E4n - - D4n B3n - - - | E4n - - G#4n - - B4n - | C4n! . D4n . A3n! . . .')
    beat(K, 0, {'kick': 'x...x...x...x...', 'floor': 'x...x...x...x...', 'rimshot': '....X.......X...', 'stack': '..x...x...x...x.'}, 4); beat(K, 4, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 4); beat(K, 8, {'kick': 'x...x...x...x...', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'floor': '..x...x...x...x.'}, 7); cr(K, 0, 2, 4, 6, 8, 10, 12, 14); fill(K, 3, 'S.TTFF', 2.5); fill(K, 7, 'SSTTMMFF'); fill(K, 11, 'S.TTFF', 2.5); hits(K, 15, {'kick': [0, 1, 2], 'rimshot': [0, 1, 2], 'crash': [2]}); fill(K, 15, 'TTFFLL', 2.5)
    beat(j, 0, {'pot': 'X...X...X...X...', 'pan': '..x...x...x...x.'}, 4); beat(j, 4, {'pan': 'x...x...x...x...', 'spoon': 'x.xxx.xxx.xxx.xx'}, 4); beat(j, 8, {'pot': 'X...X...X...X...', 'panhi': '..x..x....x..x..'}, 7); hits(j, 0, {'plates': [0]}); hits(j, 8, {'plates': [0]}); hits(j, 15, {'plates': [2], 'pot': [0, 1, 2]})
    organ(s, 'high', 'hot', -19, [(0, 'A4w! - - - - - - - | - - - - Bb4M - - - | A4w! - - - - - - - | Eb4M! - - - E4M - - -', .5, 0), (4, 'A4n . A4n A5n . G5n E5n . | C5n! . D5n . A5n! - - - | A4n . A4n A5n . G5n E5n . | C5n! . D5n . E5n! - G5n -', .5, 0), (8, 'C5n - A4n - F4n - A4n C5n | D5n - B4n - G4n - B4n D5n | E5n - C5n - A4n - C5n E5n | G5n - E5n - D5n - B4n - | C5n - A4n - F4n - A4n C5n | D5n - B4n - G4n - B4n D5n | E5n - G#5n - B5n - G#5n E5n | C5n! . D5n . A5n! . . .', .5, 0)], .3, 1.25); p = s.perc('more', 'hot', -20, drive=1.6); beat(p, 0, {'clap': 'x...x...x...x...', 'taiko': 'x..x..x...x..x..', 'panhi': '..x...x...x...x.'}, 15); s.chords = {**{k: 'A' for k in (4, 6, 10)}, 8: 'F', 9: 'G', 12: 'F', 13: 'G', 14: 'E'}; return s


@cue(S)
def boss2():
    """The pot tips: B minor, ska at a sprint, the ground sliding up a semitone every bar, then the riff thrown like plates."""
    s = C(16, -12.8, hot=True); K, j, g, r2 = boss(s); sk = skank(s, level=-22, pan=.1); X = 'B3! B3 D4 B3 - A3 F#3 A3 | B3! B3 D4 B3 E4! - D4 A3'; r2.riff(0, X, rep=2); g.riff(0, pick2('B2n - D3n - F#3n - D3n - | B2n - D3n - E3n - D3n A2n'), step=.25, rep=2); ska(sk, 4, ['G', 'A', 'B', 'B'], .38); r2.riff(4, 'G3! . . G3 . . G3 . | A3! . . A3 . . A3 . | B3! . . B3 . . B3 . | F#3! . . F#3 . F#3 G3 A3'); g.riff(4, 'B3n! - D4n - G4n - F#4n D4n | C#4n! - E4n - A4n - G4n E4n | D4n! - F#4n - B4n - A4n F#4n | A#3n! - C#4n - F#4n - E4n C#4n')
    for k, r in enumerate(('E3', 'F3', 'F#3', 'G3')): r2.riff(8+k, f'{r}! {r} {r}m {r}m {r} {r}m {r}m {r}m'); g.riff(8+k, pick2(f'E{3}n - G3n - B3n - G3n -'), step=.25, tr=k)
    r2.riff(12, shift(RIFF, 1), tr=-5); g.riff(12, pick2(ARIFF), step=.25, tr=7); beat(K, 0, {**TWO, 'kick': 'x.x.x...x.x.x...'}, 8); beat(K, 8, {'kick': 'x.x.x.x.x.x.x.x.', 'rimshot': 'X...X...X...X...', 'floor': '..x...x...x...x.'}, 4); beat(K, 12, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 4); cr(K, 0, 2, 4, 6, 12, 14); fill(K, 3, 'SSTTFF', 2.5); fill(K, 7, 'SSTTMMFF'); fill(K, 11, 'SSSSSSSS'); fill(K, 15, 'SSTTMMFF')
    beat(j, 0, {'panhi': 'x..x..x.x..x..x.', 'spoon': 'xxxxxxxxxxxxxxxx'}, 8); beat(j, 8, {'pot': 'x...x...x...x...', 'chop': 'x.x.x.x.x.x.x.x.'}, 4); beat(j, 12, {'pan': 'x...x...x...x...', 'panhi': '..xx..xx..xx..xx'}, 4); [hits(j, k, {'plates': [0]}, .9) for k in (0, 8, 12)]
    organ(s, 'high', 'hot', -19, [(0, 'F#5n B5n F#5n D5n F#5n B5n F#5n D5n | F#5n B5n F#5n D5n E5n G5n E5n C#5n', .5, 0), (2, 'F#5n B5n F#5n D5n F#5n B5n F#5n D5n | F#5n B5n F#5n D5n E5n G5n A5n A#5n', .5, 0), (4, 'G4M! . . G4M . . G4M . | A4M! . . A4M . . A4M . | B4w! . . B4w . . B4w . | F#4M! . . F#4M . F#4M G4M A4M', .5, 0), (8, 'E5n G5n B5n G5n E5n G5n B5n G5n | F5n G#5n C6n G#5n F5n G#5n C6n G#5n | F#5n A5n C#6n A5n F#5n A5n C#6n A5n | G5n Bb5n D6n Bb5n G5n Bb5n D6n Bb5n', .5, 0), (12, 'B4n . B4n B5n . A5n F#5n . | D5n! . E5n . B5n! - - - | B4n . B4n B5n . A5n F#5n . | D5n! . E5n . F#5n! - A5n -', .5, 0)], .3, 1.25); p = s.perc('more', 'hot', -20, drive=1.6); beat(p, 0, {'clap': '..x...x...x...x.', 'taiko': 'x...x...x...x...'}, 8); beat(p, 8, {'taiko': 'x.xxx.xxx.xxx.xx', 'clap': 'x...x...x...x...'}, 8); s.chords = {0: 'B', 1: 'B', 2: 'B', 4: 'G', 5: 'A', 6: 'B', 7: 'F#', 12: 'B', 14: 'B'}; return s


@cue(S)
def boss3():
    """And there it is. The bass comes through the floor, two of them, in E where the riff was born; guitars finally get dirty."""
    s = C(16, -12.4, 1.0, hot=True); K, j, g, r2 = boss(s, -15.8); b = s.part('bass', 'base', 'growl', -15.6, 0, 'bass', gain=1.4, feel=.003); f = s.part('quake', 'base', 'growl', -20.5, 0, 'fuzz', gain=.9, seed=3, feel=.004); w = s.pair('dirt', 'base', -21, 'hardcore', w=.95)
    def low2(bar, t, tr=0, rep=1): b.riff(bar, low(t), tr=tr, rep=rep); f.riff(bar, low(t), tr=tr, rep=rep)
    low2(0, RIFF); r2.riff(2, shift(R1+' | '+R4, 1)); w.riff(0, 'E2! - - - - - - - | . . . . . . . . | '+R1+' | '+R4); E8 = 'E2! E2 E2 E3 - D3 B2 E2 | G2! - A2 - E2! E2 G2 A2'; low2(4, E8, rep=2); w.riff(4, E8, rep=2); g.riff(4, 'E4n! - G4n B4n - A4n G4n E4n | G4n! - A4n - E4n~ - - - | E4n! - G4n B4n - D5n B4n A4n | G4n! - A4n - B4n^ - - -')
    CH = 'C3! C3 C3 C3 - C3 C3 C3 | D3! D3 D3 D3 - D3 D3 D3 | G2! G2 G2 G2 - G2 G2 G2 | B2! B2 B2 B2 B2! . A2 F#2'; low2(8, CH); w.riff(8, CH); r2.riff(8, 'C4M . C4M C4M . C4M . C4M | D4M . D4M D4M . D4M . D4M | G3M . G3M G3M . G3M . G3M | B3M . B3M B3M B3M! . B3M .'); g.riff(8, 'E4n - G4n - C5n - B4n G4n | F#4n - A4n - D5n - C5n A4n | G4n - B4n - D5n - G5n - | F#5n~ - - - D#5n - B4n -'); low2(12, RIFF, 3); w.riff(12, RIFF, tr=3); r2.riff(12, shift(RIFF, 1), tr=3)
    beat(K, 0, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 8); beat(K, 8, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'floor': '..............xx'}, 4); beat(K, 12, {'kick': 'x.xx..x.x.xx..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 4); cr(K, 0, 2, 4, 6, 8, 10, 12, 14, v=1.1); [K.kit.hit(s.at(k), 'low', 1) for k in range(0, 16, 2)]; fill(K, 3, 'SSTTFF', 2.5); fill(K, 7, 'SSTTMMFF'); fill(K, 11, 'SSTTMMFF'); fill(K, 15, 'SSSSTTTTMMFFSSFF', 0)
    beat(j, 0, {'pan': 'x...x...x...x...', 'panhi': '..x...x...x...xx', 'spoon': 'x.xxx.xxx.xxx.xx'}, 16); [hits(j, k, {'plates': [0]}) for k in (0, 4, 8, 12)]
    organ(s, 'high', 'hot', -19, [(0, 'E4w! - - - - - - - | - - - - - - - - | E4n . E4n E5n . D5n B4n . | G4n! . A4n . B4n! - D5n -', .5, 12), (4, 'E5n B4n G4n B4n E5n B4n G4n B4n | D5n B4n G4n B4n E5n - - - | E5n B4n G4n B4n E5n B4n G4n B4n | G5n! . A5n . B5n! - - -', .5, 0), (8, 'C4M! . C4M C4M . C4M . C4M | D4M! . D4M D4M . D4M . D4M | G4M! . G4M G4M . G4M . G4M | B4M! . B4M B4M B4M! - - -', .5, 12), (12, 'G4n . G4n G5n . F5n D5n . | Bb4n! . C5n . G5n! - - - | G4n . G4n G5n . F5n D5n . | Bb4n! . C5n . D5n! - F5n -', .5, 0)], .35, 1.3); p = s.perc('more', 'hot', -19.5, drive=1.6); beat(p, 0, {'clap': 'x...x...x...x...', 'taiko': 'x..x..x...x..x..', 'panhi': 'x.xxx.xxx.xxx.xx'}, 16)
    l = s.part('lead', 'hot', 'black', -19.5, -.2, 'lead', seed=4, fx=dub(.75, .3, .2)); l.melodic = True; l.riff(4, 'B4n! - E5n G5n - E5n D5n B4n | G5n! - A5n - E5n~! - - - | B4n - E5n G5n - B5n A5n G5n | A5n! - G5n - B5n^ - - - | E5n! - G5n E5n C5n - E5n - | F#5n! - A5n F#5n D5n - A5n - | B5n - G5n - D5n - G5n B5n | F#5n^ - - - D#5n - B4n - | D5n! - G5n Bb5n - G5n F5n D5n | Bb5n! - C6n - G5n~! - - - | D5n - G5n Bb5n - D6n C6n Bb5n | Bb5n! . C6n . D6n! - F5n -'); s.chords = {**{k: 'E' for k in (0, 1, 2, 4, 5, 6)}, 8: 'C', 9: 'D', 10: 'G', 11: 'B', 12: 'G', 13: 'G', 14: 'G'}; return s


@cue(S)
def sushi():
    """The blade corridor: big sticks and hands on every single beat, so a cut on the beat is always right. D minor, no mercy."""
    s = C(32, -12.8); s.duck = 5.5; K = s.kit(level=-17.5, room=3, t60=.8); j = s.perc('sticks', level=-17, room=-8, t60=.8, drive=1.7); m = s.perc('kitchen', level=-21.5, room=-12, hp=150); g = twang(s, level=-19, wet=.35); r2 = s.pair('thin', 'base', -21.2, 'crunch', w=.85, hp=140, gain=1.2)
    beat(j, 0, {'taiko': 'X...X...X...X...', 'clap': 'x...x...x...x...', 'taikorim': '..xx..x...xx..x.'}, 32); beat(j, 8, {'taiko': '..........x...x.'}, 8); beat(j, 16, {'taiko': '..x..x....x..xx.'}, 7); beat(j, 24, {'taiko': '..x...x...x...x.', 'taikorim': 'xxxxxxxxxxxxxxxx'}, 8); beat(j, 23, {'taiko': '..x...x.xxxxxxxx'}); beat(j, 7, {'taiko': '..x...x...x.xxxx'}); beat(j, 15, {'taiko': '..x...x...x.xxxx'})
    beat(m, 0, {'knife': '............x...'}, 32); beat(m, 8, {'panhi': '....x.......x...', 'spoon': 'x.xxx.xxx.xxx.xx'}, 8); beat(m, 16, {'chop': 'x.x.x.x.x.x.x.x.', 'knife': '....x...........'}, 8); beat(m, 24, {'pan': 'x...x...x...x...', 'spoon': 'xxxxxxxxxxxxxxxx'}, 8); beat(K, 0, {'kick': 'x...x...x...x...', 'chik': '..x...x...x...x.'}, 24); beat(K, 8, {'floor': 'x..x..x...x..x..'}, 8); beat(K, 24, {'kick': 'x...x...x...x...', 'rimshot': '....X.......X...', 'open': '..x...x...x...x.'}, 8); cr(K, 0, 8, 16, 24, 28); fill(K, 23, 'SSSSTTTTMMFFSSSS', 0); fill(K, 31, 'SSTTMMFF')
    D = 'D3n! D3n F3n D3n A3n D3n F3n D3n | D3n! D3n F3n D3n C3n E3n G3n E3n | D3n! D3n F3n D3n A3n D3n C4n D3n | Bb3n! A3n G3n E3n D3n! - . .'; g.riff(0, pick2(D), step=.25, rep=2); r2.riff(4, 'D3! . D3! . D3! . C3 . | D3! . D3! . C3! . A2 . | D3! . D3! . F3! . D3 . | Bb3! . A3! . D3! . . .', gate=.6); r2.riff(8, shift(RIFF, 0), tr=10); r2.riff(12, shift(RIFF, 0), tr=10); g.riff(8, 'D4n~ - F4n - A4n - G4n F4n | G4n - E4n - D4n~ - - - | D4n~ - F4n - A4n - C5n A4n | Bb4n - A4n - E4n - C#4n - | D4n~ - F4n - D5n - C5n A4n | G4n - A4n - F4n~ - - - | Bb4n - A4n - G4n - F4n - | E4n - A4n - C#5n - E5n -')
    for k in range(4): g.riff(16+2*k, '. . . . . . . . | '+['A3n A3n C4n A3n D4n! - - -', 'A3n A3n C4n A3n F4n! - - -', 'C4n C4n D4n C4n G4n! - - -', 'E4n E4n F4n E4n A4n! - - -'][k]); r2.riff(16+2*k, f'{["D3", "D3", "Bb2", "A2"][k]}! . . . . . . . | . . . . . . . .')
    r2.riff(24, shift(RIFF, 0), tr=12, rep=1); r2.riff(28, shift(RIFF, 0), tr=12); g.riff(24, pick2('E4n - G4n - B4n - A4n G4n | A4n - F#4n - E4n - - - | E4n - G4n - B4n - D5n B4n | C5n - B4n - F#4n - D#4n - | E4n - G4n - E5n - D5n B4n | A4n - B4n - G4n - - - | C5n - B4n - A4n - G4n - | F#4n - B4n - D#5n - F#5n -'), step=.25)
    organ(s, 'stab', 'base', -22.5, [(8, 'D5w! . . . . . D5w . | . . . . D5w . . . | D5w! . . . . . D5w . | Bb4M! . . . A4M! . . .', .5, 0), (12, 'D5w! . . . . . D5w . | . . . . D5w . . . | Bb4M! . . . . . G4w . | A4M! . A4M . A4M A4M A4M A4M', .5, 0), (24, 'E5w! . . E5w . . E5w . | G4M! . A4M . E5w! . . . | E5w! . . E5w . . E5w . | G4M! . A4M . B4M! . . .', .5, 0), (28, 'E5w! . . E5w . . E5w . | G4M! . A4M . E5w! . . . | C5M! . . C5M . . A4w . | B4M! . B4M . B4M B4M B4M B4M', .5, 0)], -.35, 1.2); s.chords = {8: 'D', 10: 'D', 12: 'D', 24: 'E', 26: 'E', 28: 'E'}; return s


@cue(S)
def lift():
    """The stolen riff as elevator music. It smiles. It should not."""
    s = C(8, -20.5); s.tilt = -3; K = s.kit(level=-22, room=-20, kick=-6, t60=.3); sp = lambda s, y, t: two(eq(eq(y.mean(1), ('hp', 330), ('hp', 330), ('lp', 3600), ('lp', 4200), ('pk', 1300, 5, 1)), ('pk', 700, 2, 1))); K.fx = sp; beat(K, 0, {'stick': 'x.....x.....x...', 'ride': 'o...h.o.o...h.o.', 'kick': 'o.....o.o.....o.'}, 8)
    T = 'E4n - - E4n E5n - - - | C#5n - - B4n - - - - | A4n - - - B4n - - - | E4n~ - - - - - - . | E4n - - E4n E5n - - - | C#5n - - B4n - - - - | A4n - - - B4n - - - | C#5n~ - - - B4n - D#5n -'; organ(s, 'smile', 'base', -18.5, [(0, T, .5, 5)], 0, .35, 'clean', 200, fx=chain_fx(lambda s, y, t: wobble(y, 1.6, 4, s.N), sp), vib=.013, tone=(1, .5, .12, .3), slap=.1)
    h = s.part('chords', 'base', 'green', -23, 0, 'clean', gain=.8, seed=4, fx=sp); c7 = {'I': 'A3n C#4n G#4n', 'vi': 'F#3n C#4n E4n', 'ii': 'B3n D4n A4n', 'V': 'E3n B3n D4n'}
    for k, r in enumerate(['I', 'vi', 'ii', 'V', 'I', 'vi', 'ii', 'V']): a, b_, c_ = c7[r].split(); h.riff(k, f'{a} - {b_} {c_} - {b_} {c_} -', vel=.6)
    j = s.perc('bell', level=-30, room=-20); j.fx = sp; hits(j, 3, {'spoon': [3]}, .8); hits(j, 7, {'spoon': [2, 3]}, .8); s.make('motor', 'base', -40, lambda s, n, t: hum(s, n, 'lift', 55, 2)); return s


def oneshot(bars, lufs, tail, ring, low=-2.0): s = C(bars, lufs, low, loop=False, tail=tail); s.ring = ring; return s
HOLD = ' | - - - - - - - -'
@cue(S)
def clear():
    """Three hits on the riff's last words, then one plate that keeps spinning."""
    s = oneshot(2, -14, 2.4, 1.6); K = s.kit(level=-16, room=2, t60=.7); j = s.perc('kitchen', level=-19, room=-8, t60=.9); g = twang(s, level=-19.5, wet=.5); r2 = s.pair('thin', 'base', -20.5, 'crunch', hp=120, gain=1.1); r2.riff(0, 'C3! . D3 . A2! - - -'+HOLD*3); g.riff(0, 'C4n! . D4n . A4n~! - - -'+HOLD*3); organ(s, 'stab', 'base', -22, [(0, 'C5M! . D5M . A4M! - - -'+HOLD*3, .5, 0)], .3, 1.1)
    for q in (0, 1, 2): [K.kit.hit(s.at(0, q), d, 1.05) for d in ('kick', 'rimshot', 'crash' if q % 2 else 'crash2')]
    K.kit.hit(s.at(0, 2), 'floor', 1); hits(j, 0, {'plates': [2], 'pan': [0, 1, 2]}); [j.kit.hit(s.at(1, 1+q), 'panhi', .7*.88**k) for k, q in enumerate(np.cumsum([0, .5, .42, .35, .29, .24, .2, .17, .14, .12, .1]))]; return s


@cue(S)
def sting():
    s = oneshot(1, -13.5, 1.6, .6); K = s.kit(level=-16, room=3, t60=.8); j = s.perc('kitchen', level=-18, room=-7, t60=.9); r2 = s.pair('thin', 'base', -20, 'crunch', hp=110, gain=1.2); r2.riff(0, 'A2t! - Bb2! - - - - -'+HOLD*2); organ(s, 'shriek', 'base', -20, [(0, 'A5k! - Bb5k! - - - - -'+HOLD*2, .5, 0)], 0, 1.4, vib=.012); hits(j, 0, {'plates': [1], 'pot': [0, 1], 'knife': [0]}); hits(K, 0, {'kick': [0, 1], 'rimshot': [0, 1], 'china': [1]}); return s


@cue(S)
def pickup():
    s = oneshot(1, -14, 1.8, .8); K = s.kit(level=-16, room=1); j = s.perc('kitchen', level=-20, room=-10); r2 = s.pair('thin', 'base', -20, 'crunch', hp=120, gain=1.1); g = twang(s, level=-19, wet=.45); r2.riff(0, 'D3! E3 . A3M! - - - -'+HOLD*2); g.riff(0, 'F#4n! G#4n . A4n~! - - - -'+HOLD*2); organ(s, 'stab', 'base', -21, [(0, 'D5M! E5M . A4M! - - - -'+HOLD*2, .5, 0)], .3, 1.1); hits(K, 0, {'kick': [0, .5, 1.5], 'rimshot': [0, .5, 1.5], 'crash': [1.5]}); hits(j, 0, {'knife': [2.5], 'panhi': [1.5], 'pan': [0, .5]}); return s


@cue(S)
def down():
    s = oneshot(1, -16, 1.8, .8); s.duck = 0; K = s.kit(level=-17, room=2); j = s.perc('kitchen', level=-18.5, room=-6, t60=.9); g = twang(s, level=-18.5, wet=.6); organ(s, 'die', 'base', -20, [(0, 'Eb5w! D5w C5w A4w! - - - -'+HOLD+' | - . . . . . . .', .5, 0)], .2, 1.1, fx=lambda s, y, t: y*1.0); g.riff(0, 'Eb4n! D4n C4n A3nv! - - - -'+HOLD+' | . . . . . . . .'); hits(K, 0, {'rimshot': [0, .5, 1], 'floor': [1.5], 'kick': [1.5]}); hits(j, 0, {'pot': [1.5], 'plates': [1.5]}); [j.kit.hit(s.at(0, 2.2+q), 'pan', .8*.86**k) for k, q in enumerate(np.cumsum([0, .6, .5, .42, .34, .28, .22, .17]))]; return s


@cue(S)
def start():
    s = oneshot(2, -14, .5, 2.8); K = s.kit(level=-15.5, room=1); j = s.perc('kitchen', level=-20, room=-10); g = twang(s, level=-19, wet=.4); beat(j, 0, {'spoon': 'x...x...x...x...', 'pan': '....x.......x...'}, 1); fill(K, 1, 'S.SSTTTTMMFFFFSS', 0); hits(K, 0, {'chik': [0, 1, 2, 3]}); g.riff(0, pick2('A4n - - - G4n - - - | F4n - E4n - D4n C4n B3n G#3n'), step=.25); organ(s, 'swell', 'base', -23, [(1, 'E4M - - - - - - -', .5, 12)], .2, 1.1); return s


@cue(S)
def win():
    """The bass is back. The band plays the riff without it once, looks round, and then the floor moves."""
    s = oneshot(8, -12.6, 3.4, 10.3, 1.0); K = s.kit(level=-15.6, room=2.5, t60=.7); j = s.perc('kitchen', level=-21, room=-10); b = s.part('bass', 'base', 'growl', -16.2, 0, 'bass', gain=1.3, feel=.003); f = s.part('quake', 'base', 'growl', -21, 0, 'fuzz', gain=.9, seed=3); g = twang(s, level=-20, wet=.35); w = s.pair('dirt', 'base', -21, 'crunch', gain=1.2)
    g.riff(0, pick2(A1+' | C3n! . D3n . A2n! . . .'.replace('C3', 'G2').replace('D3', 'A2').replace(' A2n! .', ' E2n! .')), step=.25, tr=0); organ(s, 'high', 'base', -22.5, [(0, 'E5w . . E5w . . E5w . | G4M! . A4M . E5w! . . .', .5, 0), (4, 'E4n . E4n E5n . D5n B4n . | G4n! . A4n . E5n! - - - | E4n . E4n E5n . D5n B4n . | G4M! . A4M . E4M! - - -'+HOLD*3, .5, 12)], .3, 1.1)
    for x in (b, f): x.riff(1, '. . . . . . B1n! D2n'); x.riff(2, low(RIFF)); x.riff(6, low(R1)+' | G1n! . A1n . E1n! - - -'+HOLD*3)
    w.riff(2, RIFF); w.riff(6, R1+' | G2! . A2 . E2! - - -'+HOLD*3); beat(K, 0, SURF); hits(K, 1, {'kick': [0, 1, 2], 'rimshot': [0, 1, 2]}); beat(K, 2, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 5); cr(K, 2, 4, 6, v=1.1); fill(K, 5, 'SSTTMMFF'); fill(K, 6, 'SSTTFF', 2.5); hits(j, 2, {'plates': [0]}); beat(j, 2, {'pan': 'x...x...x...x...', 'spoon': 'x.xxx.xxx.xxx.xx'}, 5)
    for q in (0, 1, 2): [K.kit.hit(s.at(7, q), d, 1.1) for d in ('kick', 'rimshot', 'crash' if q % 2 else 'crash2')]
    K.kit.hit(s.at(7, 2), 'low', 1); K.kit.hit(s.at(7, 2), 'floor', 1); return s


if __name__ == '__main__': main(S, BPM, 'DEATH BY CATERING', ORDER)
