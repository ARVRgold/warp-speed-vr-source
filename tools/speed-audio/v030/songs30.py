"""The race songs. run.sh songs30.py <track id>... [--draft] [--sheet=x.png]"""
import json, sys, time
from songlib import *
from band30 import _read


def dress(s, ch):
    """ch: {bar: 'E' or ('E','G')} chord map, for the harmony check."""
    s.chords = ch


# ------------------------------------------------------------------ TAPE DECK
@song
def tape_deck():
    """Garage punk at midnight. The riff is a drunk staircase: E, G, A, B flat and back down."""
    s = Song('tape_deck', 'TAPE DECK', 140, 64); K = s.kit(level=-16.3, room=1, snare=1); b = s.part('bass', 'base', 'growl', -18.8, 0, 'bass', feel=.003); g = s.pair('fuzz', 'base', -21.5, 'fuzz', gain=1.0)
    A = 'E2! - E2m G2 - A2 Bb2 A2 | G2 - E2m E2m D2 - E2 - |'; A2 = 'E2! - E2m G2 - A2 Bb2 A2 | G2 - A2 - B2 - B2 B2 |'
    Ab = 'E1n - E1n G1n - A1n Bb1n A1n | G1n - E1n E1n D2n - E1n E1n |'; Ab2 = 'E1n - E1n G1n - A1n Bb1n A1n | G1n G1n A1n A1n B1n B1n B1n B1n |'
    CH = ['E', 'G', 'D', 'A', 'E', 'G', 'C', 'B']; hit = '{0} - - {0} - {0} {0} -'; run = '{0}n {0}n {0}n {0}n {0}n {0}n {0}n {0}n'
    def riffs(bar, n):
        for k in range(n): g.riff(bar+2*k, A2 if k == n-1 else A); b.riff(bar+2*k, Ab2 if k == n-1 else Ab)
    lo = {'E': 'E2', 'G': 'G2', 'D': 'D2', 'A': 'A2', 'C': 'C3', 'B': 'B2'}; bl = {'E': 'E1', 'G': 'G1', 'D': 'D2', 'A': 'A1', 'C': 'C2', 'B': 'B1'}
    def verse(bar):
        for k, r in enumerate(['E', 'E', 'E', 'E', 'A', 'A', 'E', 'E']):
            g.riff(bar+k, f'{lo[r]}x {lo[r]}x {lo[r]}! {lo[r]}x {lo[r]}x {lo[r]}x {lo[r]}! .' if k % 4 != 3 else f'{lo[r]}x {lo[r]}x {lo[r]}! . G2 - A2 -')
            b.riff(bar+k, {'E': 'E1n E1n G1n E1n A1n E1n Bb1n A1n' if k % 2 == 0 else 'G1n E1n G1n A1n E1n E1n D2n E1n', 'A': 'A1n A1n C2n A1n D2n A1n Eb2n D2n' if k % 2 == 0 else 'C2n A1n C2n D2n A1n A1n G1n G#1n'}[r])
        beat(K, bar, {'kick': 'x.....x.x.......', 'snare': '....X.......X...', 'hat': 'x.h.x.h.x.h.x.h.'}, 8)
        beat(K, bar+3, {'snare': '..........g..g.g'}); beat(K, bar+1, {'snare': '.......g..g.....'}); beat(K, bar+5, {'snare': '.......g..g.....'}); K.kit.hit(s.at(bar), 'crash', .9); fill(K, bar+7, 'S.SsTTFF')
    def pre(bar):
        g.riff(bar, 'A2m A2m A2m A2m A2 A2m A2m A2m | A2m A2m A2m A2m C3 - B2 - | B2m B2m B2m B2m B2 B2m B2m B2m | B2! . B2! . B2 B2 B2 B2'); b.riff(bar, run.format('A1')+' | A1n A1n A1n A1n C2n C2n B1n B1n | '+run.format('B1')+' | B1n . B1n . B1n B1n B1n B1n')
        beat(K, bar, {'rimshot': 'X...X...X...X...', 'kick': 'x.x.x.x.x.x.x.x.', 'floor': 'o.o.o.o.o.o.o.o.'}, 3); fill(K, bar+3, 'S...S...SSSSTTFF', 0)
    def chorus(bar):
        for k, r in enumerate(CH): g.riff(bar+k, hit.format(lo[r]) if k != 7 else 'B2! - B2 - B2 A2 G2 F#2'); b.riff(bar+k, run.format(bl[r]) if k % 2 == 0 else f'{bl[r]}n {bl[r]}n {bl[r]}n {bl[r]}n {bl[r]}n {bl[r]}n '+{1: 'F#1n E1n', 3: 'G1n F#1n', 5: 'A1n B1n', 7: 'A1n F#1n'}[k])
        beat(K, bar, {'kick': 'x..x..x.x..x....', 'snare': '....X.......X...', 'wash': 'x...x...x...x...', 'ride': '..h...h...h...h.'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+7, 'SsSsTtFf')
    # riff 8, verse 8, pre 4, chorus 8, riff 4, verse 8, pre 4, chorus 8, breakdown 8, riff 4
    riffs(0, 4); beat(K, 0, {'kick': 'x.....x.x.x.....', 'snare': '....X.......X...', 'sizzle': 'x.h.x.h.x.h.x.h.'}, 8); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4)]; fill(K, 3, 'S.sS'  , 3); fill(K, 7, 'SSTTMMFF')
    verse(8); pre(16); chorus(20); riffs(28, 2); beat(K, 28, {'kick': 'x.....x.x.x.....', 'snare': '....X.......X..g', 'open': 'x...x...x...x...'}, 4); K.kit.hit(s.at(28), 'crash2', 1); fill(K, 31, 'S.S.TTFF'); verse(32); pre(40); chorus(44)
    g.riff(52, 'E2n! - - - G2n - - - | A2n - Bb2n - A2n - G2n - | E2n! - - - G2n - - - | D2n - - - Eb2n - - - | E2! - - - G2 - - - | A2 - Bb2 - A2 - G2 - | E2! - - - B2 - Bb2 - | A2! - - - - - - -')
    b.riff(52, 'E1n - - E1n G1n - - G1n | A1n - Bb1n - A1n - G1n - | E1n - - E1n G1n - - G1n | D2n - - D2n Eb2n - - Eb2n |'+' E1n E1n E1n E1n G1n G1n G1n G1n | A1n A1n Bb1n Bb1n A1n A1n G1n G1n | E1n E1n E1n E1n B1n B1n Bb1n Bb1n | A1n - - - - - - -')
    beat(K, 52, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'wash': 'x...x...x...x...'}, 7); beat(K, 53, {'floor': '............x.x.'}); beat(K, 55, {'floor': '..........x.xxxx'}); K.kit.hit(s.at(52), 'crash', 1); K.kit.hit(s.at(56), 'crash2', 1); K.kit.hit(s.at(59), 'crash', 1); K.kit.hit(s.at(59), 'kick', 1); fill(K, 59, 'SSSSTTFF')
    riffs(60, 2); beat(K, 60, {'kick': 'x.x...x.x.x...x.', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}, 4); K.kit.hit(s.at(60), 'crash', 1); K.kit.hit(s.at(62), 'crash2', 1); fill(K, 63, 'SsSsSSSS')
    s.make('needle', 'base', -37, lambda s, n, t: tile(s, n, two(crackle(s.N, 'tape', 16, .9))+.05*two(eq(rng('hiss').normal(size=s.N).astype(F), ('hp', 900), ('lp', 6500)))*.6))
    # ---- lap 2: second guitars an octave up, hands and tambourine-tight hats
    d = s.pair('chop', 'drive', -23, 'crunch', w=.55, hp=170)
    for bar in (0, 2, 4, 6, 28, 30, 60, 62): d.riff(bar, 'E3! - E3m G3 - A3 Bb3 A3 | G3 - E3m E3m D3 - E3 -')
    for bar in (8, 32):
        for k in range(8): d.riff(bar+k, '. . . . . . . .' if k % 2 == 0 and k not in (4,) else ('G4o - E4o - D4o - E4o -' if k % 4 == 1 else 'B3o - A3o - G3o - E3o -' if k == 3 else 'E4o - D4o - C4o - A3o -' if k == 4 else 'B3o - D4o - E4o - . .'))
    for bar in (16, 40): d.riff(bar, 'A3M . . A3M . . A3M . | A3M . . A3M C4M - B3M - | B3M . . B3M . . B3M . | B3M! . B3M! . B3M B3M B3M B3M')
    for bar in (20, 44):
        for k, r in enumerate(CH): d.riff(bar+k, ' '.join([{'E': 'E3M', 'G': 'G3M', 'D': 'D3M', 'A': 'A3M', 'C': 'C4M', 'B': 'B3M'}[r]]*8), vel=.9, down=False)
    d.riff(52, '. . . . . . . . | . . . . . . . . | . . E3u - - - Eb3u - | . . D3u - - - - - | E3! E3 E3 E3 G3 G3 G3 G3 | A3 A3 Bb3 Bb3 A3 A3 G3 G3 | E3 E3 E3 E3 B3 B3 Bb3 Bb3 | A3! - - - - - - -')
    def hands(s, n, t):
        ev = [(s.at(bar, q), clap_(bar*4+q)) for bar in [*range(0, 8), *range(20, 32), *range(44, 52), *range(60, 64)] for q in (1, 3)]+[(s.at(bar, 3.5), shout('hey', bar, 9)*1.3) for bar in (7, 27, 31, 51, 63)]; y = place(n, ev, s); return y+verb(y, 'room', .5, .35, 3)
    s.make('hands', 'drive', -26, hands)
    # ---- last lap: a cheap organ and a lead that sings
    ld = s.part('lead', 'lead', 'green', -21, .12, 'lead', seed=5, gain=1.1, fx=lambda s, y, t: y+echo(y, s.beat*.75, .35, .22)+verb(y, 'plate', 1.1, .16, 2)); ld.melodic = True
    for bar in (0, 4, 28, 60): ld.riff(bar, 'E4n/ - G4n - A4n^ - G4n E4n | D4n - E4n - . . B3n D4n | E4n/ - G4n - A4n - Bb4n A4n | G4n - E4n - D4n E4n~ - -')
    for bar in (8, 32): ld.riff(bar, '. . . . . . . . | . . . . B4n^ - A4n G4n | E4n~ - - - - - . . | . . . . . . . . | E4n - G4n - A4n~ - - - | C5n - A4n - G4n - E4n - | . . . . B4n^ - - - | D5n - B4n - A4n G4n E4n -')
    for bar in (16, 40): ld.riff(bar, 'E4n - - - E4n - - - | E4n - - - G4n - F#4n - | F#4n - - - F#4n - A4n - | B4n - - - B4n^ - - -')
    for bar in (20, 44): ld.riff(bar, 'B4n~ - - A4n - B4n D5n - | B4n~ - - - A4n - G4n - | A4n~ - - G4n - A4n B4n - | A4n - E4n~ - - - - - | B4n~ - - A4n - B4n E5n - | D5n~ - - - B4n - D5n - | E5n - D5n - C5n - G4n - | F#5n~ - - - D#5n - B4n -')
    ld.riff(52, 'B4n^ - - - - - B4n A4n | G4n - A4n - E4n~ - - - | . . E5n^ - - - D5n B4n | A4n - G4n - A4n - Bb4n - | B4n/ - - - D5n - B4n - | E5n - D5n - E5n - G5n - | E5n^ - - - F#5n - - - | A5n~! - - - - - - -')
    OR = {'E': [64, 68, 71], 'G': [62, 67, 71], 'D': [62, 66, 69], 'A': [64, 69, 73], 'C': [64, 67, 72], 'B': [63, 66, 71]}
    def organ(s, n, t):
        ev = []
        for bar in (20, 44): ev += [(s.at(bar+k, q), combo(OR[r], .16, k)) for k, r in enumerate(CH) for q in (.5, 1.5, 2.5, 3.5)]
        for bar in (0, 4, 28, 60): ev += [(s.at(bar+k, q), combo([52, 59, 64] if k % 2 == 0 else [55, 62, 67], .13, k)) for k in range(4) for q in (1, 1.5, 3)]
        for bar in (8, 32): ev += [(s.at(bar+k), combo([64, 67, 71] if k not in (4, 5) else [64, 69, 72], s.beat*3.8, k)*.6) for k in range(8)]
        return place(n, ev, s)
    s.make('organ', 'lead', -24.5, organ, pan=-.3)
    dress(s, {**{b: ('E', None) for b in (*range(0, 8), *range(28, 32), *range(60, 64))}, **{b+k: r for b in (8, 32) for k, r in enumerate('EEEEAAEE')}, **{b+k: r for b in (16, 40) for k, r in enumerate('AABB')}, **{b+k: r for b in (20, 44) for k, r in enumerate(CH)}, 59: 'A'})
    stop0 = s.at(59, 0)
    def tapey(s, p, y):
        if p.name not in ('drums', 'needle', 'hands'): y = wobble(y, 2.2, 47, s.N, extra=((.35, 611),))          # a tired capstan: slow wow, quick flutter, whole cycles per loop
        i0 = int((PRE+stop0)*SR); L = int(2*s.beat*SR); u = np.arange(L)/L; pos = i0+np.cumsum(np.clip(1-u, 0, 1)**.75); seg = np.zeros((L, 2), F)                            # the batteries die for two beats
        if p.name != 'needle':
            for c in (0, 1): q = np.zeros(L, F); _read(np.ascontiguousarray(y[:, c]), pos, q); seg[:, c] = q*np.minimum(1, (1-u)*5)
            y = y.copy(); y[i0:i0+L] = seg
            if p.name not in ('drums', 'hands'): y[i0+L:i0+2*L] = 0                                                                                                             # and only the drummer brings it back
        return y.astype(F)
    s.post = tapey; return s


# ------------------------------------------------------------------ GHOST TRAIN
def tremolo(rate_per_beat, depth=.6): return lambda s, y, t: y*(1-depth*(.5-.5*np.sin(TAU*rate_per_beat*t/s.beat)))[:, None].astype(F)
def drip(wet=.5, trem=0): return lambda s, y, t: (tremolo(trem, .55)(s, y, t) if trem else y)+verb(y, 'spring', 2.4, wet, 1, 220, 4800)


def ghost_parts(s, K, base=0):
    """Building blocks shared with the midnight remix. Hook in E with a flat second; verses walk A minor, G, F, E."""
    return dict(
     hook=['E2n E2n F2n E2n G#2n E2n F2n E2n', 'E2n E2n F2n G#2n A2n G#2n F2n E2n', 'F2n F2n G#2n F2n A2n F2n C3n A2n', 'G#2n G#2n F2n G#2n E2n - - -', 'E2n E2n F2n E2n G#2n E2n F2n E2n', 'E2n E2n B2n E2n A2n E2n G#2n F2n', 'G2n G2n A2n G2n F2n F2n G2n F2n', 'E2n F2n G#2n B2n E3n - - -'],
     hookb=['E1n E1n B1n E1n E1n E1n B1n E1n', 'E1n E1n B1n E1n A1n A1n F1n E1n', 'F1n F1n C2n F1n F1n F1n C2n F1n', 'G#1n G#1n F1n G#1n E1n E1n B1n E1n', 'E1n E1n B1n E1n E1n E1n B1n E1n', 'E1n E1n B1n E1n A1n A1n G#1n F1n', 'G1n G1n D2n G1n F1n F1n C2n F1n', 'E1n F1n G#1n B1n E2n - E1n -'],
     verse=['A', 'G', 'F', 'E', 'A', 'G', 'F', 'E'], chorus=['A', 'F', 'C', 'G', 'A', 'F', 'E', 'E'],
     tune=['A4n - - C5n B4n - A4n -', 'G4n - - B4n A4n - G4n -', 'F4n - - A4n G4n - F4n -', 'E4n - F4n - G#4n - B4n -', 'A4n - - C5n E5n~ - C5n -', 'D5n - - B4n G4n - B4n -', 'C5n - A4n - F4n - A4n -', 'G#4n~ - - - E4n - - -'],
     big=['E5n~ - - - C5n - A4n -', 'A4n~ - - C5n - F5n E5n -', 'E5n~ - - - G5n - E5n -', 'D5n~ - - - B4n - D5n -', 'E5n~ - - A5n - G5n E5n -', 'F5n - E5n - C5n - A4n -', 'B4n~ - - - G#4n - B4n -', 'E5n~ - - - - - - -'])
BL = {'A': ('A1', 'E2', 'C2', 'A2'), 'G': ('G1', 'D2', 'B1', 'G2'), 'F': ('F1', 'C2', 'A1', 'F2'), 'E': ('E1', 'B1', 'G#1', 'E2'), 'C': ('C2', 'G1', 'E1', 'C2')}
LO = {'A': 'A2', 'G': 'G2', 'F': 'F2', 'E': 'E2', 'C': 'C3', 'B': 'B2', 'D': 'D2'}


@song
def ghost_train():
    """Surf punk on a dead pier. The low string gallops, the springs drip, the thing in the tunnel sings."""
    s = Song('ghost_train', 'GHOST TRAIN', 150, 64); K = s.kit(level=-16.3, toms=1.5, room=2, t60=.7); G = ghost_parts(s, K)
    b = s.part('bass', 'base', 'growl', -19, 0, 'bass', feel=.003); tw = s.part('twang', 'base', 'green', -17.2, -.12, 'clean', gain=1.7, seed=3, fx=drip(.8), feel=.003); g = s.pair('grit', 'base', -24.8, 'crunch', w=.9, gain=.8, hp=110)
    surf = {'kick': 'x.......x.x.....', 'snare': '....X.X.....X...', 'ride': 'x.h.x.h.x.h.x.h.'}
    def double(line, step=.25):            # tremolo picking: every eighth is two sixteenths
        out = []
        for k in line.split(): out += [k, k+',' if k not in '.-' else k] if k != '-' else ['-', '-']
        return ' '.join(out)
    def hook(bar, wild=False):
        for k in range(8): tw.riff(bar+k, double(G['hook'][k]), .25); b.riff(bar+k, G['hookb'][k])
        for k, r in enumerate(['E2', 'E2', 'F2', 'E2', 'E2', 'E2', 'G2', 'E2']): g.riff(bar+k, f'{r}! . . . . . {r} .' if k % 4 != 3 else f'{r}! . {r} . {r}! - - -')
        beat(K, bar, {'kick': 'x...x...x...x...', 'floor': 'x.oxx.oxx.oxx.ox', 'snare': '....x.......x...', 'sizzle': 'h...h...h...h...'} if not wild else {'kick': 'x...x...x...x...', 'snare': '..x.X.x...x.X.xx', 'floor': 'x..x..x.x..x..x.', 'wash': 'x...x...x...x...'}, 8); K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar+4), 'crash2', .9); fill(K, bar+3, 'S.S.F.F.'); fill(K, bar+7, 'SSSSTTMMFFLL', 1)
    def verse(bar, tune=True):
        for k, r in enumerate(G['verse']):
            a, f, t3, o = BL[r]; b.riff(bar+k, f'{a}n {a}n {f}n {a}n {t3}n {a}n {f}n {t3}n'); c = LO[r]+('w' if r == 'A' else 'M'); g.riff(bar+k, f'. . {c} . . . {c} {c}', vel=.9)
            if tune: tw.riff(bar+k, G['tune'][k])
        beat(K, bar, surf, 8); K.kit.hit(s.at(bar), 'crash', .95); fill(K, bar+7, 'S.SSFFFF')
    def chorus(bar):
        for k, r in enumerate(G['chorus']):
            a, f, t3, o = BL[r]; b.riff(bar+k, f'{a}n {a}n {a}n {a}n {a}n {a}n {f}n {t3}n'); g.riff(bar+k, f'{LO[r]}! {LO[r]} {LO[r]} {LO[r]} {LO[r]}! {LO[r]} {LO[r]} {LO[r]}'); tw.riff(bar+k, {'A': 'A3w! - - A3w - - A3w -', 'F': 'F3M! - - F3M - - F3M -', 'C': 'C4M! - - C4M - - C4M -', 'G': 'G3M! - - G3M - - G3M -', 'E': 'E3M! - - E3M - - E3M -'}[r])
        beat(K, bar, {'kick': 'x...x.x.x...x.x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'bell': '..h...h...h...h.'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+6, 'SSFF', 3); fill(K, bar+7, 'S.S.S.S.SSSSFFFF', 0)
    def tunnel(bar):                       # wheels on rails, a horn with a tritone in it
        for k in range(8): b.riff(bar+k, 'E1n - E1n E1n - E1n E1n -' if k % 4 != 3 else 'E1n - E1n E1n Bb1n - A1n G#1n')
        for k in (0, 2, 4, 6): g.riff(bar+k, 'E2t! - - - - - - - | - - . . E2m E2m E2m E2m' if k < 6 else 'E2t! - - - Bb2t! - - - | A2t! - G#2t - F2t - E2m E2m')
        for k in range(8): tw.riff(bar+k, '. . . . E4n - F4n - ' if k % 4 == 1 else 'G#4n - F4n - E4n~ - - -' if k % 4 == 2 else '. . . . . . . .')
        beat(K, bar, {'snare': 'xgghxgghxgghxggh', 'kick': 'x...x...x...x...', 'chik': '..x...x...x...x.'}, 8); K.kit.hit(s.at(bar), 'china', .9); K.kit.hit(s.at(bar+4), 'china', .9); fill(K, bar+7, 'TTTTMMMMFFFFLLLL', 0)
    hook(0); verse(8); hook(16, True); chorus(24); tunnel(32); verse(40); chorus(48)
    for k in range(4): g.riff(56+k, ['E2! - - - - - . .', 'F2! - - - - - . .', 'E2! - - - - - . .', 'Bb2! - - - A2! - G#2! -'][k]); b.riff(56+k, ['E1n - - - - - E1n F1n', 'F1n - - - - - F1n E1n', 'E1n - - - - - E1n G#1n', 'Bb1n - - - A1n - G#1n -'][k]); tw.riff(56+k, ['E4n~ - - - G#4n - B4n -', 'C5n~ - - - A4n - F4n -', 'E4n~ - - - G#4n - B4n -', 'D5n~ - - - C5n - B4n -'][k])
    beat(K, 56, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'floor': '..x..x..x..x..x.', 'low': 'x...............'}, 4); K.kit.hit(s.at(56), 'crash', 1)
    for k in range(4): g.riff(60+k, 'E2m E2m E2m E2m E2m E2m E2m E2m' if k < 2 else 'F2m F2m F2m F2m F2m F2m F2m F2m' if k == 2 else 'G#2! . G#2! . B2! B2 B2 B2'); b.riff(60+k, 'E1n E1n E1n E1n E1n E1n E1n E1n' if k < 2 else 'F1n F1n F1n F1n F1n F1n F1n F1n' if k == 2 else 'G#1n . G#1n . B1n B1n B1n B1n'); tw.riff(60+k, double('E2n E2n E2n E2n E2n E2n E2n E2n' if k < 2 else 'F2n F2n F2n F2n F2n F2n F2n F2n' if k == 2 else 'G#2n . G#2n . B2n B2n B2n B2n'), .25)
    beat(K, 60, {'snare': 'o.o.o.o.o.o.o.o.', 'kick': 'x...x...x...x...'}, 1); beat(K, 61, {'snare': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...'}); beat(K, 62, {'snare': 'xoxoxoxoxoxoxoxo', 'kick': 'x...x...x...x...', 'floor': 'x...x...x...x...'}); fill(K, 63, 'S...S...SSSSSSSS', 0)
    # ---- lap 2: punk guitars, tambourine-time crash, second twang in thirds
    d = s.pair('wall', 'drive', -23.5, 'crunch', w=.6, hp=150)
    for bar in (0, 16):
        for k, r in enumerate(['E', 'E', 'F', 'E', 'E', 'E', 'G', 'E']): d.riff(bar+k, f'{r}3! - - {r}3 - - {r}3 -' if k % 4 != 3 else f'{r}3! . {r}3! . {r}3! - - -')
    for bar in (8, 40):
        for k, r in enumerate(G['verse']): d.riff(bar+k, f'{r}3m {r}3m {r}3 {r}3m {r}3m {r}3m {r}3 {r}3' if r != 'A' else 'A2m A2m A2 A2m A2m A2m A2 A2')
    for bar in (24, 48):
        for k, r in enumerate(G['chorus']): c = {'A': 'A3w', 'F': 'F3M', 'C': 'C3M', 'G': 'G3M', 'E': 'E3M'}[r]; d.riff(bar+k, f'{c}! {c} {c} {c} {c}! {c} {c} {c}', down=False)
    for k in (0, 4): d.riff(32+k, 'Bb3t! - - - - - - - | - - - - . . . . | A3t! - - - - - - - | Ab3t! - - - F3 - E3 -')
    d.riff(56, 'E3! - - - - - - - | F3! - - - - - - - | E3! - - - - - - - | Bb3! - - - A3! - G#3! - | E3m E3m E3m E3m E3m E3m E3m E3m | E3 E3 E3 E3 E3 E3 E3 E3 | F3 F3 F3 F3 F3 F3 F3 F3 | G#3! . G#3! . B3! B3 B3 B3')
    t2 = s.part('twang2', 'drive', 'black', -20.5, .5, 'clean', gain=1.9, seed=4, fx=drip(.6)); [t2.riff(b_+k, double(G['hook'][k].translate(str.maketrans('23', '34'))), .25) for b_ in (0, 16) for k in range(8)]; t2.riff(40, ' '.join(['C5n - - E5n D5n - C5n -', 'B4n - - D5n C5n - B4n -', 'A4n - - C5n B4n - A4n -', 'G#4n - A4n - B4n - E5n -', 'C5n - - E5n A5n~ - E5n -', 'G5n - - D5n B4n - D5n -', 'A5n - F5n - C5n - F5n -', 'E5n~ - - - G#4n - - -']))
    # ---- last lap: the wail, a wild lead, skeleton choir
    wail = [(0, 0, 3, 76), (0, 3, 1, 77), (1, 0, 4, 76), (2, 0, 3, 77), (2, 3, 1, 81), (3, 0, 4, 80), (4, 0, 3, 76), (4, 3, 1, 77), (5, 0, 2, 76), (5, 2, 2, 81), (6, 0, 2, 83), (6, 2, 2, 81), (7, 0, 3.5, 80)]
    ch = [(0, 0, 4, 81), (1, 0, 4, 84), (2, 0, 4, 79), (3, 0, 2, 83), (3, 2, 2, 86), (4, 0, 4, 88), (5, 0, 2, 84), (5, 2, 2, 81), (6, 0, 4, 80), (7, 0, 3.5, 83)]
    line = [(b0+a, q, l, m) for b0 in (0, 16) for a, q, l, m in wail]+[(b0+a, q, l, m) for b0 in (24, 48) for a, q, l, m in ch]+[(32, 0, 8, 70), (34, 0, 4, 69), (35, 0, 4, 68), (36, 0, 8, 82), (38, 0, 4, 81), (39, 0, 4, 80), (56, 0, 4, 80), (57, 0, 4, 81), (58, 0, 4, 83), (59, 0, 2, 82), (59, 2, 2, 81), (60, 0, 8, 76), (62, 0, 4, 77), (63, 0, 4, 80)]
    s.make('wail', 'lead', -22.5, lambda s, n, t: (lambda y: pan(y, .15)+verb(y, 'spring', 2.4, .55, 3, 250, 5000))(theremin(s, n, line)))
    ld = s.part('lead', 'lead', 'black', -22, -.2, 'lead', gain=1.1, seed=6, fx=lambda s, y, t: y+verb(y, 'spring', 2.4, .35, 5, 250, 5000)); ld.melodic = True
    for bar in (8, 40): ld.riff(bar, ' '.join(['. . . . E5n^ - C5n A4n', '. . . . D5n^ - B4n G4n', '. . . . C5n - A4n F4n', 'B4n B4n G#4n B4n E5n~ - - -', '. . . . A5n^ - E5n C5n', '. . . . G5n - D5n B4n', 'F5n F5n E5n C5n A4n - C5n -', 'B4n~ - - - E5n - - -']))
    for bar in (24, 48):
        for k in range(8): ld.riff(bar+k, double(G['big'][k].replace('~', '')) if k in (1, 5) else G['big'][k], .25 if k in (1, 5) else .5)
    def choirs(s, n, t):
        ev = []; V = {'A': [57, 60, 64], 'F': [57, 60, 65], 'C': [55, 60, 64], 'G': [55, 59, 62], 'E': [56, 59, 64]}
        for bar in (24, 48): ev += [(s.at(bar+k), choir(V[r], s.beat*4, k)) for k, r in enumerate(G['chorus'])]
        for bar in (32, 36): ev += [(s.at(bar), choir([52, 58, 64], s.beat*7.5, 1)), (s.at(bar+2), choir([51, 57, 63], s.beat*4, 2)), (s.at(bar+3), choir([50, 56, 62], s.beat*4, 3))]
        y = place(n, ev, s); return y+verb(y, 'hall', 2.4, .6, 5)
    s.make('choir', 'lead', -26, choirs)
    dress(s, {**{b0+k: r for b0 in (0, 16) for k, r in enumerate('EEFEEE')}, 6: ('G', 'F'), 7: 'E', 22: ('G', 'F'), 23: 'E', **{b0+k: r for b0 in (8, 40) for k, r in enumerate(G['verse'])}, **{b0+k: r for b0 in (24, 48) for k, r in enumerate(G['chorus'])}, 56: 'E', 57: 'F', 58: 'E'}); return s


# ------------------------------------------------------------------ driver
def report(s, stems, path=None):
    import ear; mix = 0; out = []
    for k in ('base', 'drive', 'lead'):
        mix = mix+stems[k]; l, m = lufs(stems[k]); lm, mm = lufs(mix); out.append(f'{k:6s} {l:6.1f} LUFS pk {peakdb(stems[k]):5.1f} | sum {lm:6.1f} mom {mm:5.1f} pk {peakdb(mix):5.1f} | '+' '.join(f'{v:6.1f}' for v in ear.balance(mix)))
    return out


def main():
    import songs30_loud
    ids = [a for a in sys.argv[1:] if not a.startswith('--')] or list(SONGS); draft = '--draft' in sys.argv; tmp = LANE/'cache/mix'; tmp.mkdir(exist_ok=True)
    print(' '*62+'20-60 60-120  -250   -500    -1k    -2k    -4k    -8k   -16k')
    for id in ids:
        t = time.time(); s = SONGS[id](); bad = clashes(s); stems, info = render(s); print(f'== {id}: {s.bars} bars, {s.L:.1f} s, {len(s.parts)} parts, {time.time()-t:.0f} s'); [print('  ', l) for l in report(s, stems)]
        print('   parts:', ', '.join(f'{k} {v[3]}s'+(f' SEAM {v[2]}%' if v[2] > 1 else '') for k, v in info.items())); print('   seam mismatch, last 100 ms:', ' '.join(f'{100*v:.2f}%' for v in SEAM[-3:])); print('   harmony:', '; '.join(bad[:8]) or 'no clashes'); np.savez(tmp/(id+'.npz'), **stems); (tmp/(id+'.json')).write_text(json.dumps(dict(bpm=s.bpm, bars=s.bars)))
        if not draft: write_song(s, stems)
if __name__ == '__main__': main()
