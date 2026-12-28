"""Floor 1, LOST AND FOUND, 150 bpm, E minor: junkyard stomp punk without a drum kit.   ./music_run.sh music_floor1.py [cue ...] [--dry]"""
from music_lib import *
S = 'lost-and-found'; BPM = 150
ORDER = 'quiet crawl crawl2 fight1 fight2 arena mini boss1 boss2 boss3 mosh toys clear sting pickup down win start'.split()
def C(bars, lufs, **k): return Cue(BPM, bars, lufs, **k)
def bassg(s, level=-18.7, amp='bass', stem='base', **k): return s.part('bass', stem, 'growl', level, 0, amp, feel=.004, **k)
def hits(p, bar, grid, vel=1.0):                            # grid {'lid': [beats]}
    for n, bs in grid.items():
        for b in bs: p.kit.hit(p.song.at(bar, b), n, vel)


@cue(S)
def crawl():
    """The bass walks the riff; boots, bin lid on two and four; a dirty guitar talks back in the holes."""
    s = C(16, -17); j = s.perc('junk', level=-17.5, room=-9); b = bassg(s, -17.2)
    A = 'A1n! . A1n A2n . G2n E2n . | C2n! . D2n . A1n! - - .'; b.riff(0, low(RIFF)); b.riff(4, low(RIFF)); b.riff(8, A+' | '+A); b.riff(12, low(R1)+' | '+low(R2)+' | B1n! - B1n B1n - A1n F#1n - | G1n! . A1n . E1n! . . .')
    beat(j, 0, {'stomp': 'x.......x..o....', 'lid': '....h.......h...', 'chain': '..o...o...o...o.', 'caps': 'g.g.g.g.g.g.g.g.'}, 16); beat(j, 4, {'clap': '....x.......x...', 'barrel': '..........h.....'}, 11)
    beat(j, 8, {'brake': 'o.....o...o.....', 'broom': '........o.......'}, 4); [hits(j, k, {'spring': [2.5]}, .7) for k in (3, 11)]; hits(j, 7, {'barrelhi': [2.5, 2.75, 3, 3.5], 'barrel': [3.75]}, .8); hits(j, 15, {'lidhard': [0, 1, 2], 'dumpster': [2], 'chain': [3, 3.5]}, .9)
    g = s.part('talk', 'base', 'green', -21.5, -.5, 'crunch', gain=.9, hp=120, fx=springy(.22, 1.4)); h = s.part('scratch', 'base', 'black', -24, .6, 'crunch', gain=.8, hp=160)
    for k in (4, 12): h.riff(k, '. . E3x E3x . . E3x . | . . . . E3x . E3 . ', vel=.8)
    h.riff(6, '. . E3x E3x . . E3x . | . . . . E3x E3x E3 . '); h.riff(8, '. . A3w . . A3x A3w . | . . . . A3w . A3x A3x | . . A3w . . A3x A3w . | . . . . A3w - - - ', vel=.85)
    g.riff(1, '. . . . . B3n D4n E4n~ | - - . . . . . . '); g.riff(3, '. . . . . . D4n^ - | B3n - . . . . . .'); g.riff(5, '. . . . . E4n G4n^ - | E4n - D4n B3n . . . . | . . . . . B3n A3n G3n '); g.riff(9, '. . . . . C4n E4n~ - | - - D4n - C4n A3n . . | . . . . E4n^ - C4n A3n'); g.riff(14, 'F#3n - A3n - B3n - D#4n - | G3o! . A3o . E3o! . . .')
    s.make('ghost', 'base', -27, lambda s, n, t: (lambda y: pan(y, .3)+verb(y, 'spring', 2.4, .6, 3, 250, 5000))(theremin(s, n, [(8, 0, 6, 76), (9, 2, 2, 72), (10, 0, 4, 76), (11, 0, 4, 81), (12, 0, 2, 79), (14, 0, 4, 78), (15, 0, 1, 79)])))
    s.chords = {k: 'E' for k in range(8)}; return s


@cue(S)
def fight1():
    """Full stomp: riff, chug, a chorus in C D A B, then guitars and junk throw one bar each at each other."""
    s = C(16, -13, hot=True); j = s.perc('junk', level=-15.4, drive=1.6, room=-9); b = bassg(s, -18.2); g = s.pair('gtr', 'base', -19.9, 'hardcore')
    V = 'E2m E2m E2m G2 E2m E2m A2 E2m | E2m E2m E2m Bb2! - A2 G2 -'; CH = 'C3! - C3 C3 - C3 C3 - | D3! - D3 D3 - D3 E3 - | A2! - A2 A2 - A2 C3 - | B2! - B2 B2 B2! D3 C3 B2'
    g.riff(0, RIFF); b.riff(0, low(RIFF)); g.riff(4, V, rep=2); b.riff(4, 'E1n E1n E1n G1n E1n E1n A1n E1n | E1n E1n E1n Bb1n - A1n G1n -', rep=2); g.riff(8, CH); b.riff(8, 'C2n C2n C2n C2n G1n G1n C2n C2n | D2n D2n D2n D2n A1n A1n D2n E2n | A1n A1n A1n A1n E1n E1n A1n C2n | B1n B1n B1n B1n B1n D2n C2n B1n')
    for x, w in ((g, str), (b, low)): x.riff(12, w(R1)); x.riff(14, w(R1)+' | '+w(R4))
    T1 = {'stomp': 'x..x..x.x..x..x.', 'lidhard': '....X.......X...', 'clap': '....x.......x...', 'chain': 'x.o.x.o.x.o.x.o.', 'barrel': 'x.........x.....'}; T2 = {'stomp': 'x...x...x...x...', 'barrel': '..x...x...x...xx', 'lid': '....X.......X...', 'caps': 'xoxoxoxoxoxoxoxo'}
    beat(j, 0, T1, 4); beat(j, 4, T2, 4); beat(j, 8, {'stomp': 'x..x..x.x..x..x.', 'lidhard': '....X.......X..h', 'lid': 'x.......x.......', 'barrelhi': '..h..h....h..h..', 'chain': 'x.x.x.x.x.x.x.x.'}, 4); beat(j, 12, T1); beat(j, 14, T1); beat(j, 15, {'stomp': 'x...x...x...x...', 'lidhard': 'X...X...X.......', 'barrel': '..........xxxxxx', 'barrelhi': '............XXXX'})
    beat(j, 13, {'barrel': 'X..x..X.....x.x.', 'barrelhi': '..x..x..xxx..x.x', 'stomp': 'x.......x.......', 'anvil': '......x...x.....', 'lidhard': '............X...'}); hits(j, 0, {'dumpster': [0], 'crashbin': [0]}, .8); hits(j, 8, {'dumpster': [0]}, .8); hits(j, 7, {'barrelhi': [3, 3.25], 'barrel': [3.5, 3.75]}); hits(j, 3, {'spring': [2.5]})
    p = s.perc('more', 'hot', -19, drive=1.5); beat(p, 0, {'barrelhi': 'x.xxx.xxx.xxx.xx', 'clap': 'x...x...x...x...', 'brake': '..x...x...x...x.'}, 12); beat(p, 12, {'clap': 'x...x...x...x...', 'barrelhi': 'x.xxx.xxx.xxx.xx'}, 4); beat(p, 8, {'anvil': 'x..x..x.x..x..x.'}, 4)
    l = s.part('lead', 'hot', 'black', -19.5, .2, 'lead', seed=4, fx=chain_fx(dub(.75, .3, .2), springy(.2, 1.6))); l.melodic = True
    l.riff(0, 'B4n! - . B4n D5n - B4n A4n | G4n! - A4n - B4n~ - - - | B4n! - . B4n D5n - E5n D5n | G5n! - A5n - B5n^ - - - '); l.riff(4, '. . . . . . E5n^ - | . . . Bb4n! - A4n G4n E4n | . . . . . . G5n^ - | E5n - D5n Bb4n! - A4n G4n - ')
    l.riff(8, 'E5n~ - - G5n - E5n C5n - | F#5n~ - - A5n - F#5n D5n - | E5n - C5n - A4n - E5n - | F#5n^ - - - D#5n - B4n - | B4n! - . B4n D5n - B4n A4n | . . . . . . . . | E5n! - . E5n G5n - E5n D5n | G5n! - A5n - B5n~! - - - ')
    s.chords = {**{k: 'E' for k in (0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14)}, 8: 'C', 9: 'D', 10: 'A', 11: 'B'}; return s


@cue(S)
def clear():
    """TAKE. IT. BACK. The yard falls over."""
    s = C(2, -14, loop=False, tail=2.4); s.ring = 1.6; g = s.pair('gtr', 'base', -18.6, 'hardcore'); b = bassg(s, -18); j = s.perc('junk', level=-16.5, drive=1.5, room=-7, t60=.8)
    g.riff(0, 'G2! . A2 . E2! - - -'+' | - - - - - - - -'*3); b.riff(0, 'G1n! . A1n . E1n! - - -'+' | - - - - - - - -'*3); hits(j, 0, {'lidhard': [0, 1, 2], 'stomp': [0, 1, 2], 'dumpster': [2], 'clap': [0, 1, 2], 'crashbin': [2]}); hits(j, 1, {'chains': [1], 'spring': [2], 'pan1': [2.5], 'caps': [3, 3.25]}, .6)
    f = s.part('howl', 'base', 'green', -25, .4, 'lead', fx=springy(.4)); f.riff(0, '. . . . B4n^ - - - | - - - - E4nv - - -'); return s


@cue(S)
def quiet():
    """Almost nothing: a tin ticks the rhythm of the riff, a string breathes, something far away falls over."""
    s = C(8, -24); s.tilt = -1; j = s.perc('junk', level=-20, room=-3, t60=1.6, rk='hall', drive=1.0); RH = 'x.x.x.........x.'
    for k in (0, 2, 4, 6): beat(j, k, {'caps': 'o...g.g...g.g...'}); beat(j, k+1, {'caps': 'g...g...o.......'})
    hits(j, 0, {'barrel': [0]}, .45); hits(j, 1, {'spring': [2.5]}, .4); hits(j, 2, {'pan1': [1, 1.75]}, .3); hits(j, 3, {'chain': [2, 2.5]}, .45); hits(j, 4, {'dumpster': [0]}, .4); hits(j, 5, {'brakehi': [3]}, .3); hits(j, 6, {'stomp': [0, 1, 2]}, .5); hits(j, 7, {'chains': [0]}, .3)
    b = s.part('bass', 'base', 'growl', -21, 0, 'fuzz', gain=.6, fx=dub(1.5, .4, .3)); b.riff(0, 'E1n~, - - - - - - - | - - - - - - - . | . . . . . . . . | . . . . D1n, - F1n, - | E1n~, - - - - - - - | - - - - - - - . | G1n, - A1n, - E1n~, - - - | - - - - - . . .')
    s.make('howl', 'base', -25, lambda s, n, t: (lambda y: verb(y, 'hall', 3, .9, 4, 200, 4000)+y*.4)(lay(n, [(s.at(1), pan(feedback(s, 59, s.beat*9, 1, 1.6), -.5)), (s.at(5), pan(feedback(s, 58, s.beat*8, 2, 1.8), .5))], s)))
    s.make('ghost', 'base', -29, lambda s, n, t: verb(theremin(s, n, [(2, 0, 7, 76), (3, 3, 1, 77), (4, 0, 3, 76), (6, 0, 2, 67), (6, 2, 2, 69), (7, 0, 3, 64)]), 'spring', 2.4, 1, 3, 250, 4000)); return s


@cue(S)
def crawl2():
    """Slinky and crooked: fuzz bass in threes over a half-time lid, brake drums, a trembling guitar in A minor."""
    s = C(16, -17); j = s.perc('junk', level=-17.8, room=-8, t60=.7); b = bassg(s, -17.4, 'fuzz')
    X = 'A1n! - - C2n - - B1n - | A1n - - E1n - G1n A1n -'; Y = 'F1n! - - A1n - - G1n - | E1n - - B1n - D2n G#1n -'; b.riff(0, X, rep=2); b.riff(4, X); b.riff(6, Y); b.riff(8, X, rep=2); b.riff(12, Y); b.riff(14, low(shift(R1)), tr=5); b.riff(15, 'C2n! . D2n . A1n! . . .')
    beat(j, 0, {'stomp': 'x..........o....', 'lid': '........h.......', 'broom': '....x.......x...', 'cow': 'x.....x.....x...', 'caps': 'g.o.g.o.g.o.g.o.'}, 14); beat(j, 4, {'brake': '...o..o...o..o..', 'barrel': '......h.......h.'}, 10); beat(j, 14, {'stomp': 'x..x..x.x.......', 'lid': '....h.......h...'}); hits(j, 15, {'lidhard': [0, 1, 2], 'dumpster': [2]}, .85); hits(j, 7, {'ratchet': [2]}, .8); hits(j, 3, {'chain': [2.5, 3]}, .8); hits(j, 11, {'spring': [2.5]}, .8); hits(j, 13, {'barrelhi': [2, 2.5, 3, 3.25, 3.5, 3.75]}, .8)
    g = s.part('shiver', 'base', 'green', -21.5, -.35, 'crunch', gain=.8, hp=130, fx=chain_fx(tremolo(BPM/60*3, .75), springy(.35, 2))); g.riff(4, 'A3w - - - - - - - | - - - - - - - . | F3M - - - - - - - | E3M - - - G#3n - B3n -'); g.riff(8, 'A3w - - - - - - - | C4M - - - - - - - | A3w - - - - - - - | G3M - - - E3M - - -'); g.riff(12, 'F3M - - - - - - - | E3M - - - - - - - ')
    l = s.part('snake', 'base', 'black', -22, .45, 'fuzz', gain=.7, seed=2, fx=dub(.75, .35, .25)); l.melodic = True; l.riff(2, '. . . . . . E4n F4n | E4n - D#4n E4n - C4n A3n -'); l.riff(8, 'E4n - - F4n - - E4n - | C4n - - B3n - - A3n - | E4n - - A4n - - G4n^ - | E4n~ - - - - - . . | F4n - - A4n - - C5n - | B4n - - G#4n - - E4n -'); l.riff(14, 'A3o! . A3o A4o . G4o E4o . | C4o! . D4o . A3o! . . .')
    s.chords = {**{k: 'A' for k in range(16)}, 6: 'F', 7: 'E', 12: 'F', 13: 'E'}; return s


@cue(S)
def fight2():
    """A gallop in A with a flat second, threes laid over fours; it falls into half time in the middle and gets up angrier."""
    s = C(16, -13, hot=True); j = s.perc('junk', level=-15.3, drive=1.6, room=-9); b = bassg(s, -18.2); g = s.pair('gtr', 'base', -19.8, 'saw')
    G1 = 'A2m A2m C3 A2m A2m D3 A2m A2m | Eb3! - D3 C3 A2 - G2 -'; G2_ = 'A2m A2m C3 A2m A2m D3 A2m A2m | Bb2! - Bb2 . A2! A2 . .'; g.riff(0, ' | '.join([G1, G2_]), rep=2); b.riff(0, low(' | '.join([G1, G2_])), rep=2)
    H = 'A2! - - - - - Bb2 - | A2 - - - G2 - E2 - | F2! - - - - - G2 - | Bb2! - - - A2^ - - -'; g.riff(8, H); b.riff(8, low(H)); T = shift(R1); g.riff(12, T+' | '+R2, tr=5); b.riff(12, low(T+' | '+R2), tr=5); g.riff(14, G2_); b.riff(14, low(G2_))
    gal = {'stomp': 'x..x..x..x..x.x.', 'barrel': '..xx.xx.xx.xx..x', 'lidhard': '....X.......X...', 'anvil': 'x.....x.....x...'}; beat(j, 0, gal, 8); beat(j, 8, {'stomp': 'x.....x...x.....', 'dumpster': 'x...............', 'lidhard': '........X.......', 'chain': '....x...x...x...', 'brake': 'x...x...x...x...'}, 4); beat(j, 12, {**gal, 'clap': '....X.......X...'}, 4); beat(j, 15, {'barrelhi': '........xxxxXXXX'}); beat(j, 7, {'barrelhi': '..........x.xxXX'}); beat(j, 11, {'barrel': '....x...x.x.xxxx', 'stomp': '..........x.x.x.'}); hits(j, 0, {'crashbin': [0]}, .8); hits(j, 12, {'crashbin': [0]}, .8)
    p = s.perc('more', 'hot', -19, drive=1.5); beat(p, 0, {'chain': 'xxxxxxxxxxxxxxxx', 'lid': '..x...x...x...x.', 'clap': '....x.......x..x'}, 8); beat(p, 8, {'clap': 'x...x...x...x...', 'barrelhi': 'x..x..x..x..x.x.'}, 4); beat(p, 12, {'chain': 'xxxxxxxxxxxxxxxx', 'lid': '..x...x...x...x.', 'clap': 'x...x...x...x...'}, 4)
    l = s.part('lead', 'hot', 'green', -20, -.2, 'fuzz', seed=7, fx=dub(.5, .3, .2)); l.melodic = True; l.riff(0, 'A4o! - - G4o - - E4o - | Eb4o! - D4o C4o A3o - - - | A4o! - - C5o - - A4o - | Bb4o! - - . A4o - - - ', rep=2); l.riff(8, 'E5n~! - - - - - F5n - | E5n - C5n - A4n~ - - - | F5n~! - - - - - E5n - | D5n~ - - - C#5n^ - - - '); l.riff(12, 'A4o! . A4o A5n . G5n E5n . | C5n! . D5n . A5n~! - - - | A4o! - - C5o - - A4o - | Bb4o! - - . A4o . . .')
    s.make('ghost', 'hot', -23, lambda s, n, t: (lambda y: pan(y, .4)+verb(y, 'spring', 2.4, .5, 3, 250, 5000))(theremin(s, n, [(8, 0, 4, 81), (9, 0, 2, 79), (9, 2, 2, 76), (10, 0, 4, 84), (11, 0, 4, 85)])))
    s.chords = {k: 'A' for k in (0, 2, 4, 6, 8, 9, 12, 13, 14)}; return s


@cue(S)
def arena():
    """The sorting hall. Riff, a verse in A where guitars only stab, a half-time flood with gong and theremin, and the riff again with everybody."""
    s = C(32, -12.7, hot=True); j = s.perc('junk', level=-15.2, drive=1.7, room=-7, t60=.8); b = bassg(s, -18.2); g = s.pair('gtr', 'base', -19.6, 'hardcore')
    for x, w in ((g, str), (b, low)): x.riff(0, w(RIFF)); x.riff(4, w(R1+' | '+R2), tr=5); x.riff(6, w(R1+' | '+R4)); x.riff(24, w(RIFF)); x.riff(28, w(R1+' | '+R2), tr=3); x.riff(30, w(R1)); x.riff(31, w('G2! . A2 . E2! . . .'))
    b.riff(8, 'A1n A1n A1n A1n C2n - B1n G1n | A1n A1n A1n A1n E1n - G1n G#1n', rep=2); b.riff(12, 'G1n G1n G1n G1n B1n - A1n G1n | D2n D2n D2n D2n C2n - B1n A1n | A1n A1n A1n A1n C2n - B1n G1n | B1n! . B1n . B1n B1n D#2n F#2n')
    g.riff(8, 'A2! . . . . . C3 B2 | A2! . . . . . . . | A2! . . . . . C3 B2 | A2! . A2 . E3! - - . | G2! . . . . . B2 A2 | D3! . . . . . C3 B2 | A2! . . A2 . . A2 . | B2! . B2! . B2 B2 B2 B2')
    H = 'E2! - - - - - - - | - - - - E2 - G2 - | C3! - - - - - - - | - - - - C3 - B2 - | A2! - - - - - - - | - - - - A2 - G2 - | B2! - - - - - - - | B2! - A2 - F#2 - B2 B2'; g.riff(16, H); b.riff(16, low(H))
    T1 = {'stomp': 'x..x..x.x..x..x.', 'lidhard': '....X.......X...', 'clap': '....x.......x...', 'chain': 'x.o.x.o.x.o.x.o.', 'barrel': 'x.....x...x....x'}; beat(j, 0, T1, 8); beat(j, 8, {'stomp': 'x...x...x...x...', 'barrel': '..xx..xx..xx..x.', 'lid': '....X.......X...', 'brake': '..o...o...o...o.', 'caps': 'x.x.x.x.x.x.x.x.'}, 7); beat(j, 15, {'stomp': 'x...x...x.x.x.x.', 'lidhard': 'X...X...........', 'barrel': '........xxxxxxxx', 'barrelhi': '............XXXX'})
    beat(j, 16, {'dumpster': 'x...............', 'stomp': 'x.....x.........', 'lidhard': '........X.......', 'chain': '..o...o...o...o.', 'anvil': '....o.......o...'}, 7); beat(j, 17, {'barrel': '..........x.x.xx'}); beat(j, 19, {'barrel': '........x.x.xxxx'}); beat(j, 21, {'barrelhi': '..........x.xxxx', 'barrel': 'x.....x.........'}); beat(j, 23, {'stomp': 'x...x...x.x.x.x.', 'barrel': 'x.x.x.x.xxxxxxxx', 'lidhard': 'X...X...X...X.X.', 'barrelhi': '........XXXXXXXX'}); hits(j, 16, {'gong': [0]}); hits(j, 20, {'gong': [0]}, .8)
    beat(j, 24, {**T1, 'stomp': 'x.xx..x.x.xx..x.', 'clap': 'x...x...x...x...'}, 7); hits(j, 31, {'lidhard': [0, 1, 2], 'stomp': [0, 1, 2], 'dumpster': [2], 'crashbin': [2]}); [hits(j, k, {'crashbin': [0]}, .8) for k in (0, 8, 24, 28)]; beat(j, 7, {'barrel': '..........xxxxxx'}); beat(j, 27, {'barrelhi': '........XX.XX.XX'})
    s.make('ghost', 'base', -24, lambda s, n, t: (lambda y: pan(y, .2)+verb(y, 'spring', 2.6, .6, 3, 250, 5000))(theremin(s, n, [(16, 0, 6, 83), (17, 2, 2, 81), (18, 0, 6, 79), (19, 2, 2, 76), (20, 0, 4, 81), (21, 0, 4, 84), (22, 0, 4, 83), (23, 0, 3.5, 87)])))
    p = s.perc('more', 'hot', -18.5, drive=1.6); beat(p, 0, {'barrelhi': 'x.xxx.xxx.xxx.xx', 'brake': '..x...x...x...x.', 'clap': 'x...x...x...x...'}, 8); beat(p, 8, {'cow': 'x..x..x...x.x...', 'clap': '..x...x...x...x.', 'barrelhi': '..x..x....x..x..'}, 8); beat(p, 16, {'barrelhi': 'x..x..x..x..x.x.', 'clap': 'x...x...x...x...'}, 8); beat(p, 24, {'barrelhi': 'xxxxx.xxxxxxx.xx', 'anvil': 'x...x...x...x...', 'lid': '..x...x...x...x.'}, 7)
    l = s.part('lead', 'hot', 'black', -19.3, -.2, 'lead', seed=4, fx=chain_fx(dub(.75, .3, .2), springy(.2, 1.6))); l.melodic = True
    l.riff(0, 'E4o! . E4o E5n . D5n B4n . | G4o! . A4o . E5n~! - - - | . . B4n D5n E5n - G5n E5n | G5n! - A5n - B5n^ - - - | A4o! . A4o A5n . G5n E5n . | C5n! . D5n . A5n~! - - - | E5n - D5n - B4n - G4n - | G4n! - A4n - B4n^ - - - '); l.riff(9, '. . E5n^ - C5n B4n A4n - | . . . . . . . . | . . . . B4n C5n D5n E5n | G5n~ - - - D5n - B4n - | F#5n~ - - - D5n - A4n - | E5n - C5n - A4n - C5n - | D#5n! . D#5n . F#5n - B5n -')
    l.riff(16, 'E4o! - - - - - - - | - - - - - - - - | E4o! - - - - - - - | - - - - G4o - - - | A4o! - - - - - - - | - - - - C5o - - - | B4o! - - - - - - - | F#5n! - - - B5n~! - - - '); l.riff(24, 'B4n! - E5n B5n - A5n G5n E5n | G5n! - A5n - E5n~! - - - | B4n - E5n B5n - D6n B5n A5n | G5n - A5n - B5n~! - - - | D5n! - G5n D6n - C6n Bb5n G5n | Bb5n! - C6n - G5n~! - - - | E5n^ - G5n E5n D5n B4n G4n E4n | G4o! . A4o . E5n! . . .')
    s.chords = {**{k: 'E' for k in (*range(0, 4), 6, 7, 16, 17, 24, 25, 26, 27, 30)}, **{k: 'A' for k in (4, 5, 8, 9, 10, 11, 14, 20, 21)}, 12: 'G', 13: 'D', 15: 'B', 18: 'C', 19: 'C', 22: 'B', 23: 'B', 28: 'G', 29: 'G'}; return s


@cue(S)
def mini():
    """The luggage carousel: a drunk circus polka in E harmonic minor that keeps turning round, with the riff stuck in its spokes."""
    s = C(16, -13.2, hot=True); j = s.perc('junk', level=-15.6, drive=1.5, room=-9); b = bassg(s, -17.8); g = s.pair('pah', 'base', -21.5, 'crunch', gain=1.1, hp=110)
    P = ['E', 'E', 'B', 'B', 'A', 'E', 'B', 'E', 'C', 'C', 'G', 'B', None, None, 'B', None]; BA = {'E': 'E1n . B1n . E1n . B1n .', 'B': 'B1n . F#1n . B1n . D#2n .', 'A': 'A1n . E1n . A1n . C2n .', 'C': 'C2n . G1n . C2n . E1n .', 'G': 'G1n . D2n . G1n . B1n .'}; CH = {'E': 'E3w', 'B': 'B2M', 'A': 'A2w', 'C': 'C3M', 'G': 'G2M'}
    for k, r in enumerate(P):
        if r: b.riff(k, BA[r]); g.riff(k, f'. {CH[r]} . {CH[r]} . {CH[r]} . {CH[r]}', gate=.45)
    for x, w in ((g, str), (b, low)): x.riff(12, w(R1+' | '+R2)); x.riff(15, w('G2! . A2 . E2! . . .') if x is b else 'G2! . A2 . E2! . . .')
    beat(j, 0, {'stomp': 'x...x...x...x...', 'clap': '..x...x...x...x.', 'lid': '..h...h...h...h.', 'cow': 'x.....x.x...x...'}, 12); beat(j, 4, {'barrel': '......x.......x.'}, 8); beat(j, 12, {'stomp': 'x..x..x.x..x..x.', 'lidhard': '....X.......X...', 'barrel': 'x..x..x.........'}, 2); beat(j, 14, {'stomp': 'x...x...x...x...', 'barrel': 'x.xx..xx..xx.xxx', 'clap': '..x...x...x...x.'}); hits(j, 15, {'lidhard': [0, 1, 2], 'dumpster': [2], 'ratchet': [3]}); hits(j, 7, {'ratchet': [3], 'barrelhi': [2, 2.5]}); hits(j, 3, {'chains': [3]}); hits(j, 0, {'crashbin': [0]}, .7)
    TUNE = 'B3n! C4n B3n A#3n B3n - E4n - | G4n F#4n E4n D#4n E4n - B3n - | D#4n! E4n D#4n C4n B3n - F#4n - | A4n G4n F#4n E4n D#4n - B3n - | C4n! E4n A4n G4n E4n - C4n - | B3n E4n G4n F#4n E4n - B3n - | D#4n F#4n A4n G4n F#4n E4n D#4n C4n | E4n! - B3n - E4n - . . | G4n! - E4n G4n C5n - G4n - | A4n G4n E4n G4n C4n - - - | B4n! - G4n B4n D5n - B4n - | D#5n C5n B4n A4n F#4n - D#4n -'
    l = s.part('tune', 'base', 'black', -20.6, .1, 'fuzz', gain=.75, seed=3); l.melodic = True; l.riff(0, TUNE); l.riff(14, 'B4n! A4n F#4n D#4n F#4n - A4n -')
    p = s.perc('more', 'hot', -19.5, drive=1.4); beat(p, 0, {'chain': 'x.xxx.xxx.xxx.xx', 'barrelhi': '..x...x...x..xx.', 'brake': 'x...x...x...x...'}, 15)
    s.make('ghost', 'hot', -20.5, lambda s, n, t: (lambda y: pan(y, -.25)+verb(y, 'spring', 2.0, .45, 3, 250, 5000))(theremin(s, n, [(k, q, l_, m) for k, q, l_, m in [(0, 0, 3, 83), (0, 3, 1, 84), (1, 0, 4, 79), (2, 0, 3, 78), (2, 3, 1, 79), (3, 0, 4, 75), (4, 0, 2, 76), (4, 2, 2, 81), (5, 0, 4, 79), (6, 0, 2, 81), (6, 2, 2, 78), (7, 0, 3, 76), (8, 0, 4, 79), (9, 0, 2, 84), (9, 2, 2, 83), (10, 0, 4, 86), (11, 0, 4, 87), (12, 0, 4, 88), (13, 0, 2, 86), (13, 2, 2, 88), (14, 0, 4, 87), (15, 0, 2, 83)]])))
    h = s.part('oct', 'hot', 'green', -21, .35, 'crunch', seed=5, hp=200); h.riff(0, shift(TUNE.replace('n', 'n'), 1)); h.riff(12, shift(R1+' | '+R2, 1, 'o'))
    s.chords = {k: r for k, r in enumerate(P) if r}; return s


def boss_kit(s): return s.perc('junk', level=-15, drive=1.8, room=-7, t60=.9)
@cue(S)
def boss1():
    """The van moves. Half time in E, one claw per bar; then the riff at half speed, as heavy as it gets."""
    s = C(16, -12.9, hot=True); j = boss_kit(s); b = bassg(s, -17.8); g = s.pair('gtr', 'base', -19.4, 'saw')
    A = 'E2! - - - . . E2m E2m | F2! - - . Bb2 - A2 - | E2! - - - . . E2m E2m | D3! - C3 - Bb2 - F2 -'; g.riff(0, A, rep=2); b.riff(0, low(A), rep=2)
    BIG = 'E2! - . - | E2 - E3 - | - - D3 - | B2 - . . | G2! - - - | A2 - - - | E2! - - - | - - - .'.replace('. - |', '- - |'); g.riff(8, BIG, step=1); b.riff(8, low(BIG), step=1)
    beat(j, 0, {'dumpster': 'x...............', 'stomp': 'x......x..x.....', 'lidhard': '........X.......', 'chain': '....o...o...o...', 'barrel': '..............xx'}, 8); beat(j, 3, {'barrel': '........x.x.xxxx'}); beat(j, 7, {'barrel': 'x.x.x.x.xxxxxxxx', 'barrelhi': '............XXXX'}); beat(j, 8, {'dumpster': 'x...............', 'stomp': 'x..x..x.x..x..x.', 'lidhard': '....X.......X...', 'clap': '....x.......x...', 'barrel': '..x...x...x...x.'}, 7); beat(j, 15, {'stomp': 'x...x...x...x...', 'barrel': 'x.xxx.xxxxxxxxxx', 'barrelhi': '........XXXXXXXX'}); [hits(j, k, {'crashbin': [0]}, .85) for k in (0, 4, 8, 12)]; [hits(j, k, {'gong': [0]}, .7) for k in (0, 8)]
    p = s.perc('more', 'hot', -19, drive=1.6); beat(p, 0, {'barrelhi': 'x..x..x...x..x..', 'clap': '....x.......x...', 'brake': 'x...x...x...x...'}, 8); beat(p, 8, {'barrelhi': 'x.xxx.xxx.xxx.xx', 'anvil': 'x...x...x...x...', 'clap': 'x...x...x...x...'}, 7)
    l = s.part('lead', 'hot', 'black', -19.5, .2, 'lead', seed=4, fx=dub(.75, .35, .25)); l.melodic = True; l.riff(0, '. . . . B4n^ - - - | C5n - Bb4n - A4n - F4n - | . . . . E5n^ - - - | D5n - C5n - Bb4n - F5n - '); l.riff(4, 'E5n~! - - - - - B4n - | C5n~ - - - Bb4n - A4n - | G5n~! - - - - - E5n - | F5n - E5n - D5n - Bb4n -'); l.riff(8, 'B5n~! - - - - - - - | G5n - E5n - B4n - D5n - | E5n~ - - - - - - - | D5n - B4n - A4n - G4n - | B4n~ - - - D5n - G5n - | A5n~ - - - E5n - C#5n - | B5n~! - - - - - - - | - - - - G5n - E5n -')
    s.chords = {**{k: 'E' for k in (0, 2, 4, 6, 8, 9, 14, 15)}, 12: 'G', 13: 'A'}; return s


@cue(S)
def boss2():
    """The van spins: double time in F sharp, a jet flanger turning once every two bars, a chromatic climb that never arrives."""
    s = C(16, -12.8, hot=True); j = boss_kit(s); b = bassg(s, -18); fl = lambda s, y, t: y*.55+(lambda z: np.stack([z, np.roll(z, 40)], 1)*.8)(flange(y, 1/(2*4*s.beat), .25, 7, .62))*np.array([1, .9], F)
    g = s.pair('gtr', 'base', -19.6, 'hardcore', fx=fl); D = 'E2! E2 E2 E3 E2 D3 B2 E2 | G2! G2 A2 A2 E2! E2 F2 F2'; D2 = 'E2! E2 E2 E3 E2 D3 B2 E2 | G2! G2 Bb2 Bb2 A2! G2 F2 D2'; g.riff(0, D+' | '+D2, tr=2, rep=2); b.riff(0, low(D+' | '+D2), tr=2, rep=2)
    UP = ' | '.join(f'{r}! {r} {r}m {r}m {r} {r}m {r}m {r}m' for r in ('F#2', 'G2', 'A2', 'Bb2')); g.riff(8, UP); b.riff(8, low(UP)); g.riff(12, R1+' | '+R2, tr=2); b.riff(12, low(R1+' | '+R2), tr=2); g.riff(14, 'C#3! . . C#3 . . C#3 . | C#3! . B2 . A2 G#2 G2 .'); b.riff(14, 'C#2n C#2n C#2n C#2n C#2n C#2n C#2n C#2n | C#2n . B1n . A1n G#1n G1n .')
    Q_ = {'stomp': 'x.x.x.x.x.x.x.x.', 'lidhard': '..X...X...X...X.', 'chain': 'xoxoxoxoxoxoxoxo', 'barrel': 'x.....x.x.....x.'}; beat(j, 0, Q_, 8); beat(j, 3, {'barrelhi': '........x.xxx.xx'}); beat(j, 7, {'barrel': 'x...x...x.x.xxxx', 'barrelhi': '........XXXXXXXX'}); beat(j, 8, {'stomp': 'x...x...x...x...', 'barrel': 'x.xxx.xxx.xxx.xx', 'lid': 'X...X...X...X...', 'ratchet': '........x.......'}, 4); beat(j, 12, Q_, 2); beat(j, 14, {'lidhard': 'X.....X.....X...', 'stomp': 'x.....x.....x...', 'barrel': '..xx....xx....xx'}); beat(j, 15, {'lidhard': 'X...X...........', 'stomp': 'x...x...x.x.x...', 'barrelhi': '........XXXXXX..'}); [hits(j, k, {'crashbin': [0]}, .8) for k in (0, 4, 8, 12)]
    p = s.perc('more', 'hot', -19, drive=1.6); beat(p, 0, {'clap': 'x...x...x...x...', 'barrelhi': 'x..x..x...x..x..', 'anvil': '..x...x...x...x.'}, 14)
    s.make('spin', 'hot', -21.5, lambda s, n, t: (lambda y: pan(y, 0)*1+verb(y, 'spring', 2.4, .5, 3, 250, 5000))(theremin(s, n, [(2*k, 0, 2, 78), (2*k, 2, 2, 85), (2*k+1, 0, 2, 90), (2*k+1, 2, 2, 85)] if 0 else [q for k in range(4) for q in ((2*k, 0, 4, 78), (2*k+1, 0, 4, 90 if k % 2 else 85))]+[(8, 0, 4, 78), (9, 0, 4, 79), (10, 0, 4, 81), (11, 0, 4, 82), (12, 0, 4, 90), (14, 0, 4, 89), (15, 0, 2, 85)], vib=.6)))
    l = s.part('lead', 'hot', 'green', -19.7, -.2, 'lead', seed=6, fx=dub(.5, .3, .2)); l.melodic = True; l.riff(0, 'F#4o! . F#4o F#5n . E5n C#5n . | A4o! . B4o . F#5n~! - - - | F#5n E5n C#5n B4n A4n B4n C#5n E5n | A5n - C6n - B5n A5n G5n E5n', rep=2); l.riff(8, 'C#5n! F#5n C#5n F#5n A5n F#5n C#5n F#5n | D5n! G5n D5n G5n B5n G5n D5n G5n | E5n! A5n E5n A5n C#6n A5n E5n A5n | F5n! Bb5n F5n Bb5n D6n Bb5n F5n Bb5n | F#5n^ - - - C#5n - E5n - | A5n! . B5n . F#5n~! - - - | G#5n! . . G#5n . . F5n . | C#5n! . B4n . A4n G#4n G4n .')
    s.chords = {k: 'F#' for k in range(9)}; return s


@cue(S)
def boss3():
    """Out of the shell, soft and fast: the riff in G, then in A, hands clapping on every beat, everything that can be hit is hit."""
    s = C(16, -12.6, hot=True); j = boss_kit(s); b = bassg(s, -18); g = s.pair('gtr', 'base', -19.4, 'hardcore'); E8 = 'E2! E2 E2 E3 - D3 B2 E2 | G2! - A2 - E2! E2 E2 E2'; F8 = 'E2! E2 E2 E3 - D3 B2 E2 | G2! - A2 - B2! - D3 -'
    for q, tr in ((0, 3), (8, 5)):
        for x, w in ((g, str), (b, low)): x.riff(q, w(E8+' | '+F8), tr=tr)
    M = 'C3! C3 C3 C3 - C3 C3 C3 | D3! D3 D3 D3 - D3 E3 F3'; g.riff(4, M); b.riff(4, low(M)); g.riff(6, R1+' | '+'G2! . A2 . B2! B2 C3 D3', tr=3); b.riff(6, low(R1+' | '+'G2! . A2 . B2! B2 C3 D3'), tr=3); g.riff(12, M, tr=2); b.riff(12, low(M), tr=2); g.riff(14, R1, tr=5); b.riff(14, low(R1), tr=5); g.riff(15, 'C3! . D3 . A2! . . .'); b.riff(15, 'C2n! . D2n . A1n! . D1n D#1n')
    T = {'stomp': 'x..x..x.x..x..x.', 'clap': 'X...X...X...X...', 'lidhard': '....X.......X...', 'barrel': 'x.xx..x.x.xx..x.', 'chain': 'x.x.x.x.x.x.x.x.'}; beat(j, 0, T, 15); beat(j, 4, {'barrelhi': '..x..x..x..x..xx'}, 2); beat(j, 12, {'barrelhi': '..x..x..x..x..xx'}, 2); beat(j, 7, {'barrelhi': '........XXXXXXXX', 'stomp': '..........x.x.x.'}); hits(j, 15, {'lidhard': [0, 1, 2], 'dumpster': [0, 2], 'stomp': [0, 1, 2], 'barrelhi': [3, 3.25], 'barrel': [3.5, 3.75]}); [hits(j, k, {'crashbin': [0]}, .9) for k in (0, 4, 8, 12)]
    p = s.perc('more', 'hot', -19, drive=1.6); beat(p, 0, {'barrelhi': 'xxxxx.xxxxxxx.xx', 'anvil': 'x...x...x...x...', 'lid': '..x...x...x...x.', 'brakehi': 'x..x..x...x..x..'}, 15); L = 'B4n! - E5n G5n - E5n D5n B4n | G5n! - A5n - E5n~! - - - | B4n - E5n G5n - B5n A5n G5n | A5n! - G5n - F#5n^ - D5n -'
    l = s.part('lead', 'hot', 'black', -19.2, .15, 'lead', seed=4, fx=dub(.75, .3, .2)); l.melodic = True; l.riff(0, L, tr=3); l.riff(8, L, tr=5); K4 = 'E5n! - G5n E5n C5n - E5n - | F#5n! - A5n F#5n D5n - A5n -'; l.riff(4, K4); l.riff(12, K4, tr=2); l.riff(6, 'G5n! . G5n Bb5n . G5n F5n . | Bb5n! . C6n . D6n^ - - -'); l.riff(14, 'A5n! . A5n C6n . A5n G5n . | C6n! . D6n . A5n! . . .')
    s.make('ghost', 'hot', -23, lambda s, n, t: (lambda y: pan(y, -.4)+verb(y, 'spring', 2.4, .5, 3, 250, 5000))(theremin(s, n, [(0, 0, 8, 86), (2, 0, 4, 91), (3, 0, 4, 90), (4, 0, 4, 88), (5, 0, 4, 90), (6, 0, 4, 91), (7, 0, 4, 93), (8, 0, 8, 88), (10, 0, 4, 93), (11, 0, 4, 92), (12, 0, 4, 90), (13, 0, 4, 92), (14, 0, 4, 93), (15, 0, 2, 88)])))
    s.chords = {**{k: 'G' for k in (0, 1, 2, 6)}, 4: 'C', 5: 'D', **{k: 'A' for k in (8, 9, 10, 14)}, 12: 'D', 13: 'E'}; return s


@cue(S)
def mosh():
    """The axe corridor. The riff turns major, everybody jumps: a two-minute summer hit squeezed into fifty seconds, up a tone at the end."""
    s = C(32, -12.0); j = s.perc('junk', level=-15.4, drive=1.7, room=-8); b = bassg(s, -18); g = s.pair('gtr', 'base', -19.9, 'hardcore'); g2 = s.pair('wide', 'base', -25.5, 'crunch', w=.45, hp=170, insts=('black', 'green'))
    for q, tr in ((0, 0), (24, 2)): g.riff(q, JOY, tr=tr); b.riff(q, low(JOY), tr=tr); g2.riff(q, shift(JOY, 1), tr=tr)
    g.riff(4, JOY1+' | '+JOY2); b.riff(4, low(JOY1+' | '+JOY2)); g2.riff(4, shift(JOY1+' | '+JOY2, 1)); PR = 'A2! A2 A2 A2 A2 A2 A2 A2 | B2! B2 B2 B2 B2! . B2! .'; g.riff(6, PR); b.riff(6, low(PR)); g2.riff(6, shift(PR, 1))
    ch = {'E': ('E2', 'E1'), 'A': ('A2', 'A1'), 'B': ('B2', 'B1'), 'C#': ('C#3', 'C#2'), 'F#': ('F#2', 'F#1')}
    def bar(k, r, last='same', tr=0):
        c, q = ch[r]
        if 8 <= k < 12: g.riff(k, f'{c}m {c}m {c}m {c} {c}m {c}m {c} {c}m'); b.riff(k, ' '.join([q+'n']*8)); return
        g.riff(k, ' '.join([c+'!']+[c]*7), tr=tr, vel=.95); b.riff(k, ' '.join([q+'n']*7+[{'same': q+'n'}.get(last, last)]), tr=tr); g2.riff(k, ' '.join([shift(c, 1, 'M')]*8), tr=tr, vel=.8, down=False)
    V = ['E', 'E', 'A', 'A', 'E', 'E', 'B', 'B']; CO = ['A', 'B', 'E', 'C#', 'A', 'B', 'E', 'E']
    for k, r in enumerate(V): bar(8+k, r) if k % 4 != 3 else (g.riff(8+k, f'{ch[r][0]}! . {ch[r][0]}! . {ch[r][0]} {ch[r][0]} . .'), b.riff(8+k, f'{ch[r][1]}n . {ch[r][1]}n . {ch[r][1]}n {ch[r][1]}n G#1n F#1n'))
    for k, r in enumerate(CO[:7]): bar(16+k, r)
    g.riff(23, 'A2! . B2 . E2! . . .'); b.riff(23, 'A1n! . B1n . E1n! . . .'); g2.riff(23, 'A3! . B3 . E3! . . .'); [bar(28+k, r, tr=2) for k, r in enumerate(['A', 'B'])]; g.riff(30, JOY1, tr=2); b.riff(30, low(JOY1), tr=2); g.riff(31, 'B2! . C#3 . B2! . B2 B2'); b.riff(31, 'B1n! . C#2n . B1n! . B1n B1n')
    T = {'stomp': 'x..xx...x.xxx...', 'lidhard': '....X.......X...', 'clap': 'x...X...x...X...', 'chain': 'x.x.x.x.x.x.x.x.', 'barrel': '..x.....x.....x.'}; beat(j, 0, T, 8); beat(j, 8, {**T, 'lidhard': '................', 'lid': '....X.......X...'}, 4); beat(j, 12, T, 11); beat(j, 24, T, 7); hits(j, 23, {'lidhard': [0, 1, 2], 'stomp': [0, 1, 2], 'clap': [0, 1, 2, 3, 3.5], 'dumpster': [2]}); beat(j, 16, {'lid': 'x.......x.......', 'cow': 'x.x.x.x.x.x.x.x.'}, 7); beat(j, 24, {'barrelhi': '..xx..xx..xx..xx'}, 7); beat(j, 31, {'stomp': 'x...x...x...x...', 'lidhard': 'X...X...X.......', 'barrel': '........xxxxxxxx', 'barrelhi': '............XXXX'}); [hits(j, k, {'crashbin': [0]}, .8) for k in (0, 8, 16, 24)]
    for k in (7, 15): beat(j, k, {'barrelhi': '..........x.xxXX', 'barrel': '........x...x.x.'})
    l = s.part('tune', 'base', 'black', -19.8, 0, 'lead', seed=4, fx=chain_fx(dub(.75, .25, .15), springy(.15, 1.4))); l.melodic = True
    HOOK = 'E4n! . E4n E5n . C#5n B4n . | A4n! . B4n . G#4n~! - - - | E4n! . E4n E5n . C#5n B4n . | A4n! . B4n . E5n~! - - -'; l.riff(4, HOOK); l.riff(9, '. . . . B4n C#5n E5n - | C#5n~ - - - . . . . | . . . . A4n B4n C#5n - | B4n~ - - - . . . . | . . . . E5n F#5n G#5n - | F#5n~ - - - D#5n - B4n -')
    l.riff(16, 'C#5n! - E5n - A5n - G#5n E5n | F#5n! - D#5n - B4n - D#5n F#5n | G#5n~! - - E5n B4n - E5n G#5n | G#5n - E5n - C#5n~ - - - | C#5n! - E5n - A5n - B5n A5n | F#5n! - A5n - B5n - A5n F#5n | G#5n~! - - F#5n E5n - C#5n B4n | A4n! . B4n . E5n~! - - -'); l.riff(24, shift(HOOK, 1), tr=2); l.riff(28, 'C#5n! - E5n - A5n - B5n A5n | F#5n! - A5n - B5n - A5n F#5n | E5n! . E5n G#5n . E5n C#5n . ', tr=2); l.riff(31, 'B4n! . C#5n . D#5n! - F#5n -')
    s.chords = {**{k: 'E' for k in (0, 1, 2, 3, 4, 5, 23)}, 6: 'A', 7: 'B', **{8+k: r for k, r in enumerate(V)}, **{16+k: r for k, r in enumerate(CO[:7])}, **{k: 'F#' for k in (24, 25, 26, 30)}, 28: 'B', 29: 'C#', 31: 'B'}; return s


@cue(S)
def toys():
    """A music box with bent teeth plays the riff at half speed and gets it wrong. Something large breathes under it."""
    s = C(8, -20); s.tilt = -4; j = s.perc('junk', level=-24, room=-2, t60=1.4, rk='hall', drive=1)
    N_ = notes('E2 . E2 E3 . D3 B2 . | G2 . A2 . E2 - - . | E2 . E2 E3 . D3 Bb2 . | G2 . Ab2 . F2 - - .'); r = rng('toys'); late = [0, 0, .02, 0, .05, .01, 0, .09, 0, .03, .02, .13, 0]
    s.make('box', 'base', -20, lambda s, n, t: (lambda y: wobble(np.tanh(y*1.6), 2.6, 3, s.N)[:len(y)]*.9+verb(y, 'room', .9, .5, 3))(lay(n, [(s.at(0, b*2)+late[i % 13]*s.beat, pan(musicbox(m+36, r, 1.0 if i in (6, 12, 17) else .25), .2*(-1)**i)) for i, (b, l, m, a) in enumerate(N_) if i not in (4, 15)]+[(s.at(0, b*2+1), pan(musicbox(m+24, r, .5)*.5, .4)) for i, (b, l, m, a) in enumerate(N_) if i % 3 == 0], s)))
    b = s.part('breath', 'base', 'growl', -22, 0, 'fuzz', gain=.6); b.riff(0, 'E1n~, - - - - - . . | . . . . . . . . | F1n~, - - - - - . . | . . . . . . . . | E1n~, - - - - - . . | . . . . . . . . | Bb1n~, - - - - - . . | . . . . . . . .')
    hits(j, 1, {'ratchet': [1]}, .4); hits(j, 3, {'spring': [2]}, .6); hits(j, 5, {'ratchet': [1.5]}, .35); hits(j, 7, {'spring': [1], 'ratchet': [2.5]}, .5); beat(j, 0, {'caps': 'g.......g.......'}, 8); s.make('air', 'base', -37, lambda s, n, t: hum(s, n, 'toys', 62, 2)); return s


def oneshot(bars, lufs, tail, ring): s = C(bars, lufs, loop=False, tail=tail); s.ring = ring; return s
HOLD = ' | - - - - - - - -'
@cue(S)
def sting():
    """Somebody behind you kicks a door."""
    s = oneshot(1, -13.5, 1.6, .7); g = s.pair('gtr', 'base', -18.6, 'saw'); b = bassg(s, -19); j = s.perc('junk', level=-16, drive=1.8, room=-5, t60=.9); g.riff(0, 'E2t! - F2! - - - - -'+HOLD*2); b.riff(0, 'E1n! - F1n! - - - - -'+HOLD*2); hits(j, 0, {'dumpster': [0, 1], 'lidhard': [0, 1], 'crashbin': [1], 'stomp': [0, 1]}); l = s.part('shriek', 'base', 'black', -24, .3, 'lead'); l.riff(0, 'B4n! - C5n^ - - - - -'+HOLD*2); return s


@cue(S)
def pickup():
    """New toy. Three proud chords in E major."""
    s = oneshot(1, -14, 1.8, .9); g = s.pair('gtr', 'base', -18.6, 'hardcore'); b = bassg(s, -18.5); j = s.perc('junk', level=-17, drive=1.6, room=-7); g.riff(0, 'A2! B2 . E3M! - - - -'+HOLD*2); b.riff(0, 'A1n! B1n . E1n! - - - -'+HOLD*2); hits(j, 0, {'stomp': [0, .5, 1.5], 'lidhard': [1.5], 'clap': [0, .5, 1.5], 'barrel': [1.5], 'barrelhi': [1, 1.25], 'chain': [2.5, 3]}); l = s.part('lick', 'base', 'black', -21, .2, 'lead', fx=springy(.25)); l.riff(0, 'E4n! G#4n . B4n^ - - - -'+HOLD*2); return s


@cue(S)
def down():
    """You fell: the strings go slack, a barrel rolls away."""
    s = oneshot(1, -16, 1.8, .8); s.duck = 0; g = s.pair('gtr', 'base', -18.6, 'hardcore'); b = bassg(s, -18); j = s.perc('junk', level=-17, room=-5, t60=1.0); g.riff(0, 'Bb2! A2 G2 E2v! - - - -'+HOLD+' | - . . . . . . .'); b.riff(0, 'Bb1n! A1n G1n E1nv - - - -'+HOLD+' | - . . . . . . .'); hits(j, 0, {'lid': [0], 'stomp': [1.5], 'dumpster': [1.5]}); [j.kit.hit(s.at(0, 2+q), 'barrel' if k % 2 else 'barrelhi', .85*.85**k) for k, q in enumerate(np.cumsum([0, .55, .5, .45, .38, .32, .26, .2, .16, .13]))]; return s


@cue(S)
def start():
    """Boots, hands, a pick dragged up the string: here we go."""
    s = oneshot(2, -14, .5, 3.2); j = s.perc('junk', level=-16, drive=1.7, room=-7); b = bassg(s, -19); g = s.pair('gtr', 'base', -19.6, 'hardcore'); beat(j, 0, {'stomp': 'x...x...x...x...', 'clap': '....X.......X...', 'lid': '....x.......x...'}); beat(j, 1, {'stomp': 'x...x...x.x.x.x.', 'lidhard': '....X...........', 'barrel': '........xxxx....', 'barrelhi': '............XXXX'}); g.riff(0, 'E2x . . E2x E2x . . E2x | E2x E2x . E2x B2m B2m D3m D3m'); b.riff(1, 'E1n . . E1n B1n B1n D2n D#2n')
    s.make('scrape', 'base', -21, lambda s, n, t: lay(n, [(s.at(0, 2), pan(amp(np.r_[scrape(s.beat*5.6, 3), np.zeros(4000, F)].astype(F), 'hardcore', .8, 3), .2))], s)); return s


@cue(S)
def win():
    """The hoard gives the drums back. Junk stomps two bars, stops dead, and the first real drum kit of the game walks in."""
    s = oneshot(8, -12.8, 3.4, 11.9); j = s.perc('junk', level=-19, drive=1.5, room=-8); K = s.kit(level=-15.4, room=2.5, t60=.7); b = bassg(s, -18.4); g = s.pair('gtr', 'base', -19.4, 'hardcore')
    beat(j, 0, {'stomp': 'x...x...x...x...', 'clap': '....X.......X...', 'lid': '....x.......x...', 'chain': '..x...x...x...x.'}, 1); beat(j, 1, {'stomp': 'x...x...x.......', 'lidhard': '....X...X.......'}); fill(K, 1, 'KS.STTMMFF', 1.5); b.riff(0, low(R1)); b.riff(1, 'G1n! . A1n . . . . .')
    beat(K, 2, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...', 'floor': '..............x.'}, 5); [K.kit.hit(s.at(k), c, 1) for k, c in ((2, 'crash'), (4, 'crash2'), (6, 'crash'))]; fill(K, 3, 'S.SsTF', 2.5); fill(K, 5, 'SSTTMMFF'); fill(K, 6, 'SsTTMMFFKK', 1.5)
    for x, w in ((g, str), (b, low)): x.riff(2, w(RIFF)); x.riff(6, w(R1)); x.riff(7, w('G2! . A2 . E2! - - -')+HOLD*3)
    for q in (0, 1, 2): K.kit.hit(s.at(7, q), 'kick', 1.1); K.kit.hit(s.at(7, q), 'rimshot', 1.1); K.kit.hit(s.at(7, q), 'crash' if q % 2 else 'crash2', 1.05)
    K.kit.hit(s.at(7, 2), 'floor', 1); K.kit.hit(s.at(7, 2), 'low', 1); hits(j, 7, {'lidhard': [0, 1, 2], 'crashbin': [2]}); l = s.part('lead', 'base', 'black', -20.5, .1, 'lead', seed=4, fx=dub(.75, .3, .2)); l.melodic = True; l.riff(4, 'E4o! . E4o E5n . D5n B4n . | G5n! - A5n - B5n^ - - - | B4n! E5n G5n B5n - A5n G5n E5n | G5n! . A5n . E5n~! - - -'+HOLD*3); return s


if __name__ == '__main__': main(S, BPM, 'LOST AND FOUND', ORDER)
