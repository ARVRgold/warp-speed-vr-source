"""Record 2 (LOUD) and record 3 (B-SIDES): UNDERPASS, SCRAPHEAP, STATIC and the three remixes. Run through songs30.py."""
from songlib import *
from songs30 import dress, drip, tremolo, ghost_parts, BL, LO
from sfx30 import anvil, brake, howl


def shouts(s, name, stem, level, evs, room_='hall', t60=2.2, wet=.5, n=10):
    """evs: [(bar, beat, word)]"""
    def f(s, n_, t):
        y = place(n_, [(s.at(b, q), shout(w, 31*b+int(q*4), n, .6)) for b, q, w in evs], s); return y+verb(y, room_, t60, wet, 7, 200, 5000)
    return s.make(name, stem, level, f)


# ------------------------------------------------------------------ UNDERPASS
@song
def underpass():
    """Hardcore in a storm drain. One chug riff, one skank verse, one shout, two places to fall over."""
    s = Song('underpass', 'UNDERPASS', 170, 72); K = s.kit(level=-16.0, kick=2, snare=1.5, room=-1, t60=.4); b = s.part('bass', 'base', 'growl', -18.6, 0, 'bass', gain=1.2, feel=.0025); g = s.pair('chug', 'base', -21.0, 'hardcore', w=.9, feel=.0025)
    R1 = 'E2m E2m E2! E2m E2m G2 E2m F2 | E2m E2m E2! E2m Bb2 A2 G2 F2'; R2 = 'E2m E2m E2! E2m E2m G2 E2m F2 | E2m E2m Bb2! - A2 - G2 -'
    low = lambda q: ' '.join(t if t in '.-|' else re.sub(r'(\d)[mM]?([!~^]?)$', lambda m: str(int(m[1])-1)+'n', t) for t in q.split())
    def both(bar, q): g.riff(bar, q); b.riff(bar, low(q))
    def main(bar, n, drums):
        for k in range(n): both(bar+2*k, R2 if k % 2 else R1)
        if drums == 'stomp': beat(K, bar, {'kick': 'x.x.x...x.x.x...', 'floor': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 2*n)
        else: beat(K, bar, {'kick': 'x.x...x.x.x...x.', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}, 2*n)
        K.kit.hit(s.at(bar), 'crash', 1)
    V = ['E2 E2 E2 E2 E2 E2 E2 E2 | E2 E2 E2 E2 G2 G2 F2 F2 | E2 E2 E2 E2 E2 E2 E2 E2 | A2 A2 Bb2 Bb2 A2 A2 G2 G2', 'C3 C3 C3 C3 C3 C3 B2 B2 | A2 A2 A2 A2 A2 A2 A2 A2 | F2 F2 F2 F2 F2 F2 F#2 F#2 | G2 G2 G2 G2 B2! . B2! .']
    def verse(bar):
        for k in (0, 1): both(bar+4*k, V[k])
        beat(K, bar, {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'hat': 'x...x...x...x...'}, 8); beat(K, bar+4, {'crash2': 'x...............'}); K.kit.hit(s.at(bar), 'crash', 1); fill(K, bar+3, 'sSsS', 3); fill(K, bar+7, 'SSTTFFLL')
    C = 'E2! - - E2 G2! - - G2 | A2! - - A2 Bb2! - A2 G2 | E2! - - E2 G2! - - G2 | {}'
    def chorus(bar):
        for k in (0, 1): both(bar+4*k, C.format('C3! - B2 - A2 - G2 F2' if k == 0 else 'C3! . C3! . B2! B2 B2 B2'))
        beat(K, bar, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}, 7); [K.kit.hit(s.at(bar+k), 'crash', 1) for k in (0, 4)]; fill(K, bar+3, 'SSFF', 3); fill(K, bar+7, 'K...K...S.S.SSSS', 0); K.kit.hit(s.at(bar+7), 'crash', 1); K.kit.hit(s.at(bar+7, 1), 'crash2', 1)
    def fall(bar, second=False):           # half time: the floor drops out
        q = ['E2m . . E2m E2! - . . | E2m . E2m E2m F2! - E2! -', 'E2m . . E2m E2! - . . | E2m E2m . E2m Bb2! - A2v -'] if not second else ['E2! - - - . E2m E2m E2m | F2! - - - Bb2! - - -', 'E2! - - . E2m E2m . E2m | E2m E2m . E2m F2! - G2! -']
        for k in range(4): both(bar+2*k, q[k % 2])
        for k in range(0, 8, 2): beat(K, bar+k, {'kick': 'x.....x.x.......' if not second else 'x.........x.x.x.', 'rimshot': '........X.......', 'china': 'x...x...x...x...'}); beat(K, bar+k+1, {'kick': 'x...x.x.x...x...' if k % 4 == 0 else 'x.x...x.x...x...', 'rimshot': '........X.......', 'china': 'x...x...x...x...'})
        K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar), 'low', 1); K.kit.hit(s.at(bar+4), 'crash2', 1); fill(K, bar+7, 'S.SSFFLL')
    main(0, 2, 'stomp'); fill(K, 3, 'SSTTFFFF'); main(4, 2, 'go'); fill(K, 7, 'SSSS', 3); verse(8); verse(16); chorus(24); fall(32); verse(40); chorus(48)
    for k in range(4): b.riff(56+2*k, low(R2 if k % 2 else R1), vel=1.1)
    beat(K, 56, {'floor': 'x..x..x.x..x..x.', 'low': 'x.......x.......', 'chik': '....x.......x...'}, 4); beat(K, 60, {'floor': 'x..x..x.x..x..x.', 'kick': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 3); g.riff(60, 'E2x E2x . E2x E2x . E2x . | E2x E2x . E2x E2x . E2x . | E2x E2x E2x E2x E2x E2x E2x E2x | Bb2! - - - - - - -'); fill(K, 63, 'S.S.S.S.SSSSSSSS', 0)
    fall(64, True)
    shouts(s, 'gang', 'base', -26, [(b0+k, q, w) for b0 in (24, 48) for k, q, w in [(0, 1, 'hey'), (2, 1, 'hey'), (4, 1, 'hey'), (6, 1, 'hey'), (7, 0, 'oi'), (7, 1, 'oi')]]+[(31, 3, 'argh'), (71, 2, 'hey')], wet=.6)
    d = s.pair('wall', 'drive', -23, 'crunch', w=.5, hp=170)
    for bar in (0, 4): d.riff(bar, 'E3! - - - - G3 - F3 | E3! - - - Bb3 A3 G3 F3 | E3! - - - - G3 - F3 | E3! - Bb3! - A3 - G3 -')
    for bar in (8, 16, 40): d.riff(bar, 'E3! . . . . . . . | E3! . . . G3 G3 F3 F3 | E3! . . . . . . . | A3 A3 Bb3 Bb3 A3 A3 G3 G3 | C4! - - - - - B3 B3 | A3! - - - - - - - | F3! - - - - - F#3 F#3 | G3! - - - B3! . B3! .')
    for bar in (24, 48): d.riff(bar, 'E3 E3 E3 E3 G3 G3 G3 G3 | A3 A3 A3 A3 Bb3 Bb3 A3 G3 | E3 E3 E3 E3 G3 G3 G3 G3 | C4 C4 B3 B3 A3 A3 G3 F3 | E3 E3 E3 E3 G3 G3 G3 G3 | A3 A3 A3 A3 Bb3 Bb3 A3 G3 | E3 E3 E3 E3 G3 G3 G3 G3 | C4! . C4! . B3! B3 B3 B3')
    d.riff(32, ' '.join(['. . . . Bb3t! - . . | . . . . F3! - E3! - |']*4)); d.riff(60, 'E3m E3m E3m E3m E3m E3m E3m E3m | E3m E3m E3m E3m E3m E3m E3m E3m | F3 F3 F3 F3 F3 F3 F3 F3 | Bb3! - - - - - - -'); d.riff(64, ' '.join(['E3! - - - . . . . | F3! - - - Bb3! - - - | E3! - - . . . . . | . . . . F3! - G3! - |']*2))
    shouts(s, 'mob', 'drive', -23.5, [(k, 3.5, 'hey') for k in (1, 3, 5, 7)]+[(b0+k, q, w) for b0 in (8, 16, 40) for k, q, w in [(1, 2, 'oi'), (3, 2, 'hey'), (7, 2, 'go'), (7, 3, 'go')]]+[(b0+k, q, w) for b0 in (24, 48) for k in range(7) for q, w in ((2, 'oi'), (3, 'oi'))]+[(b0+k, 2, 'hey') for b0 in (32, 64) for k in range(8)]+[(56+k, q, 'hey') for k in range(7) for q in (1, 3)], n=14)
    ld = s.part('lead', 'lead', 'black', -21, 0, 'lead', gain=1.25, seed=9, fx=lambda s, y, t: y+echo(y, s.beat*.5, .3, .18)+verb(y, 'hall', 1.8, .14, 2)); ld.melodic = True
    def pick16(q): return ' '.join(f'{t} {t}' if t not in '.-' else f'{t} {t}' for t in q.split())
    for bar in (0, 4): ld.riff(bar, 'E5n^! - - - - - . . | . . . . E5n D5n Bb4n G4n | E5n^! - - - - - . . | B4n D5n E5n D5n Bb4n A4n G4n E4n')
    for bar in (8, 16, 40): ld.riff(bar, '. . . . . . . . | . . . . G5n^! - - - | . . . . . . . . | A5n^! - - - - - G5n E5n'); ld.riff(bar+4, pick16('C5n C5n E5n E5n G5n G5n E5n D5n C5n C5n E5n E5n A5n A5n G5n E5n F5n F5n E5n E5n C5n C5n C#5n C#5n D5n D5n E5n D5n B4n B4n B4n B4n'), .25)
    for bar in (24, 48): ld.riff(bar, 'B4n~! - - - D5n - B4n - | E5n~ - - - F5n - E5n D5n | B4n~! - - - D5n - B4n - | G5n - F5n - E5n - D5n - | B4n~! - - - D5n - B4n - | E5n~ - - - F5n - E5n D5n | B4n~! - - - D5n - G5n - | G5n! - G5n! - F#5n~! - - -')
    ld.riff(32, ' '.join(['. . . . Bb5n^! - - - | . . . . . . . . |']*4)); ld.riff(64, ' '.join(['E5n^! - - - - - - - | F5n~ - - - E5n~ - - - | E5n^! - - - - - - - | Bb4n~ - - - B4n~ - - -']*1)); ld.riff(68, 'E5n^! - - - - - - - | F5n~ - - - E5n~ - - - | E5n^! - - - - - - - | F5n^! - - - G5n^! - - -')
    s.make('feedback', 'lead', -25, lambda s, n, t: (lambda y: y+verb(y, 'hall', 2.6, .5, 4))(place(n, [(s.at(56), howl(s.beat*30, 76, rng('up1'), .25, 3.5)*np.linspace(.3, 1, int(round(s.beat*30*SR)), dtype=F)), (s.at(35, 2), howl(s.beat*6, 82, rng('up2'), .2, .4)), (s.at(7), howl(s.beat*4, 83, rng('up3'), .2, .6, 76))], s)))
    dress(s, {**{k: 'E' for k in (0, 1, 2, 4, 5, 6, 8, 10, 16, 18, 40, 42, 32, 34, 36, 38, 64, 66)}, **{b0+k: r for b0 in (8, 16, 40) for k, r in ((4, 'C'), (5, 'A'), (6, 'F'), (7, ('G', 'B')))}, **{b0+k: r for b0 in (24, 48) for k, r in enumerate([('E', 'G'), 'A', ('E', 'G'), ('C', None), ('E', 'G'), 'A', ('E', 'G'), ('C', 'B')])}}); return s


# ------------------------------------------------------------------ SCRAPHEAP
@song
def scrapheap():
    """Crust in C sharp. Everything is out of tune with the world, the drummer found an anvil."""
    s = Song('scrapheap', 'SCRAPHEAP', 160, 72); K = s.kit(level=-16.2, kick=1, snare=1, cym=1, room=3, t60=.7); b = s.part('bass', 'base', 'growl', -18.8, 0, 'bass', gain=1.5, feel=.0035); g = s.pair('saw', 'base', -21.2, 'saw', w=.92, feel=.0035)
    root = {'C#': ('C#2', 'C#1'), 'D': ('D2', 'D1'), 'E': ('E2', 'E1'), 'F#': ('F#2', 'F#1'), 'G#': ('G#2', 'G#1'), 'A': ('A2', 'A1'), 'B': ('B2', 'B1')}
    def eighths(bar, q):                   # 'C#6 D2' = six eighths of C#, two of D
        for k, grp in enumerate(q.split('|')):
            gs, bs = [], []
            for tok in grp.split(): r, n = tok[:-1], int(tok[-1]); gs += [root[r][0]+('!' if not gs else '')]+[root[r][0]]*(n-1); bs += [root[r][1]+'n']*n
            assert len(gs) == 8, grp; g.riff(bar+k, ' '.join(gs)); b.riff(bar+k, ' '.join(bs))
    dbeat = {'kick': 'x.....x...x.....', 'snare': '....X.......X...', 'open': 'x...x...x...x...'}; metal_ev = []
    def tink(bar, pat, bars=1, g_=1.0):    # the percussionist from the scrapyard
        for k in range(bars):
            for i, c in enumerate(pat):
                if c != '.': metal_ev.append((s.at(bar+k, i*.25), {'A': lambda q: anvil(1+q % 2, 3, -5, .9), 'a': lambda q: anvil(1+q % 2, 2, 0, .5)*.5, 'B': lambda q: brake(1, 3, -7, 1.1), 'b': lambda q: brake(2, 2, -3, .6)*.6}[c](k+i), (-.55 if c in 'Aa' else .55), g_))
    A = 'C#6 D2 | C#4 E2 D2 | C#6 D2 | F#2 E2 D2 C#2'; A2 = 'C#6 D2 | C#4 E2 D2 | C#4 G#4 | F#2 E2 D4'
    def riff(bar, n=2):
        for k in range(n): eighths(bar+4*k, A2 if k % 2 else A)
        beat(K, bar, dbeat, 4*n); [K.kit.hit(s.at(bar+4*k), 'crash' if k % 2 == 0 else 'china', 1) for k in range(n)]; fill(K, bar+4*n-1, 'S.SSFFFF'); tink(bar, 'A.......A.......', 4*n, .8)
    def verse(bar):
        eighths(bar, 'C#8 | C#8 | A8 | B8 | C#8 | C#8 | F#8 | G#8'); beat(K, bar, {**{k: v for k, v in dbeat.items() if k != 'open'}, 'wash': 'x...x...x...x...'}, 8); beat(K, bar+3, {'snare': '..............xx'}); beat(K, bar+5, {'kick': '..x.....x.....x.'}); K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar+4), 'crash2', 1); fill(K, bar+7, 'SsSsTTFF'); tink(bar, '..b...b...b...b.', 8, .7)
    def chorus(bar):
        eighths(bar, 'C#8 | A8 | E8 | B8 | C#8 | A8 | F#8 | G#4 B4'); beat(K, bar, {'kick': 'x.....x...x...x.', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}, 8); [K.kit.hit(s.at(bar+k), 'crash', 1) for k in (0, 2, 4, 6)]; fill(K, bar+3, 'SSFF', 3); fill(K, bar+7, 'SSSSTTTTFFFF', 1); tink(bar, 'B...A...B...A...', 8)
    def doom(bar, n, end=False):
        q = ['C#2! - - - - - - - | D2! - - - - - C#2 - | C#2! - - - E2! - - - | D2! - - - G#2t! - - -', 'C#2! - - - - - - - | D2! - - - - - C#2 - | F#2! - - - E2! - - - | D2! - D2! - D2 D2 D2 D2']
        for k in range(n): g.riff(bar+4*k, q[(k+1) % 2 if end and n == 1 else k % 2]); b.riff(bar+4*k, re.sub(r'([A-G]#?)(\d)[t]?(!?)', lambda m: m[1]+str(int(m[2])-1)+'n', q[(k+1) % 2 if end and n == 1 else k % 2]))
        beat(K, bar, {'kick': 'x.........x.....', 'rimshot': '........X.......', 'china': 'x.......x.......', 'floor': '......x.......xx'}, 4*n); K.kit.hit(s.at(bar), 'low', 1); K.kit.hit(s.at(bar), 'crash', 1); tink(bar, '....A.......A.a.', 4*n, 1.1); tink(bar, 'B...............', 4*n, 1.2)
    doom(0, 1); fill(K, 3, 'SSSSFFFF'); riff(4, 3); verse(16); chorus(24); riff(32, 1)
    eighths(36, 'C#8 | D8 | C#8 | E4 D4'); beat(K, 36, {'kick': 'x.x.x.x.x.x.x.x.', 'snare': '.x.x.x.x.x.x.x.x', 'crash2': 'x...x...x...x...'}, 4); K.kit.hit(s.at(36), 'crash', 1); tink(36, 'A...A...A...A...', 4)     # the blast
    verse(40); chorus(48); doom(56, 2)
    eighths(64, 'C#8 | C#8 | D8 | D4 E2 D2'); beat(K, 64, {'floor': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...', 'low': 'x...............'}, 2); beat(K, 66, {'snare': 'x.x.x.x.xxxxxxxx', 'kick': 'x...x...x...x...'}); fill(K, 67, 'S.S.S.S.SSSSSSSS', 0); tink(64, 'A.a.A.a.A.a.A.a.', 4, .8); riff(68, 1)
    def scrap(s, n, t):
        y = place(n, [(q, pan(x*g_, p)) for q, x, p, g_ in metal_ev], s); y = np.tanh(eq(y, ('hp', 200), ('pk', 700, 4, .8), ('hs', 3500, -9), ('pk', 5236, -9, 12))*1.6).astype(F); return y+verb(y, 'room', .8, .45, 3)
    s.make('scrap', 'base', -26.5, scrap)
    # ---- lap 2: a third and fourth guitar, one octave up, tremolo picked chords
    d = s.pair('grind', 'drive', -22.5, 'hardcore', w=.55, hp=150); up_ = {'C#': 'C#3', 'D': 'D3', 'E': 'E3', 'F#': 'F#3', 'G#': 'G#3', 'A': 'A3', 'B': 'B3'}
    for bar in (4, 8, 12, 32, 68): d.riff(bar, 'C#3! - - - - - D3 D3 | C#3! - - - E3 E3 D3 D3 | C#3! - - - - - D3 D3 | F#3 F#3 E3 E3 D3 D3 C#3 C#3')
    for bar in (16, 40): d.riff(bar, '. . G#3 G#3 . . G#3 G#3 | . . G#3 G#3 . . B3 B3 | . . A3 A3 . . A3 A3 | . . B3 B3 . . F#3 F#3 | . . G#3 G#3 . . G#3 G#3 | . . G#3 G#3 . . B3 B3 | F#3! F#3 F#3 F#3 F#3 F#3 F#3 F#3 | G#3! G#3 G#3 G#3 G#3 G#3 G#3 G#3')
    for bar in (24, 48):
        for k, r in enumerate(['C#3w', 'A3M', 'E3M', 'B3M', 'C#3w', 'A3M', 'F#3w']): d.riff(bar+k, f'{r}! '+' '.join([r]*7), down=False)
        d.riff(bar+7, 'G#3! G#3 G#3 G#3 B3! B3 B3 B3')
    d.riff(0, '. . . . . . . . | A3! - - - - - G#3 - | . . . . . . . . | A3! - - - D3t! - - -'); d.riff(36, 'C#3! C#3 C#3 C#3 C#3 C#3 C#3 C#3 | D3 D3 D3 D3 D3 D3 D3 D3 | C#3! C#3 C#3 C#3 C#3 C#3 C#3 C#3 | E3 E3 E3 E3 D3 D3 D3 D3')
    d.riff(56, 'C#3! - - - - - - - | A3! - - - - - G#3 - | C#3! - - - E3! - - - | D3! - - - G#3t! - - - | C#3! - - - - - - - | A3! - - - - - G#3 - | F#3! - - - E3! - - - | D3! - D3! - D3 D3 D3 D3'); d.riff(64, 'C#3m C#3m C#3m C#3m C#3m C#3m C#3m C#3m | C#3m C#3m C#3m C#3m C#3m C#3m C#3m C#3m | D3 D3 D3 D3 D3 D3 D3 D3 | D3 D3 D3 D3 E3 E3 D3 D3')
    shouts(s, 'crew', 'drive', -25.5, [(b0+k, q, w) for b0 in (24, 48) for k, q, w in [(0, 0, 'hey'), (2, 0, 'hey'), (4, 0, 'hey'), (6, 0, 'hey'), (7, 2, 'argh')]]+[(56+k, 1, 'hey') for k in range(0, 8, 2)]+[(15, 2, 'argh'), (39, 2, 'argh'), (67, 2, 'hey'), (67, 3, 'hey')], 'room', 1.0, .5, 14)
    # ---- last lap: the melody nobody expected, tremolo picked in 16ths
    ld = s.part('lead', 'lead', 'green', -20.8, -.12, 'lead', gain=1.3, seed=11, fx=lambda s, y, t: y+verb(y, 'hall', 2.4, .22, 2)+echo(y, s.beat*.75, .3, .12)); ld.melodic = True
    trem = lambda q: ' '.join(' '.join([t if j == 0 else t.replace('!', '')+',' for j in range(int(k)*2)]) for t, k in (z.split(':') for z in q.split()))
    CHM = ['G#4n:4 E4n:2 G#4n:2', 'A4n:4 C#5n:2 B4n:2', 'B4n:4 G#4n:2 E4n:2', 'F#4n:4 D#5n:2 C#5n:2', 'E5n:4 D#5n:2 C#5n:2', 'C#5n:3 B4n:3 A4n:2', 'A4n:2 C#5n:2 F#5n:4', 'G#5n:4 F#5n:2 D#5n:2']
    for bar in (24, 48): [ld.riff(bar+k, trem(q), .25) for k, q in enumerate(CHM)]
    for bar in (4, 12, 32, 68): ld.riff(bar, '. . . . . . F5n^! - | - - . . G#5n E5n C#5n - | . . . . . . F5n^! - | A4n - G#4n - F#4n - E4n -')
    ld.riff(8, 'C#5n! - - - - - D5n - | C#5n~ - - - E5n - D5n - | C#5n - G#4n - B4n~ - - - | A4n - G#4n - F#4n~ - - -')
    for bar in (16, 40): ld.riff(bar, '. . . . . . . . | . . . . G#4n B4n C#5n - | E5n~ - - - C#5n - - - | D#5n~ - - - B4n - - - | . . . . . . . . | . . . . G#4n B4n C#5n E5n | F#5n~ - - - C#5n - - - | D#5n~ - - - B4n - D#5n -')
    [ld.riff(36+k, trem(q), .25) for k, q in enumerate(['C#5n:4 E5n:4', 'D5n:4 F#5n:4', 'G#5n:4 E5n:4', 'G#5n:2 E5n:2 F#5n:2 D5n:2'])]
    ld.riff(56, 'G#4n~! - - - - - - - | A4n~ - - - F#4n - G#4n - | C#5n~! - - - B4n~ - - - | A4n~ - - - D5n^ - - - | G#5n~! - - - - - - - | F#5n~ - - - D5n - C#5n - | C#5n~! - - - B4n~ - - - | A4n! - A4n! - A4n^! - - -'); ld.riff(64, 'C#5n^! - - - - - - - | - - - - - - - - | D5n^! - - - - - - - | F#5n - D5n - E5n - F#5n -'); ld.riff(0, '. . . . . . . . | A4n~ - - - F#4n - G#4n - | C#5n~! - - - B4n~ - - - | A4n~ - - - D5n^ - - -')
    h = s.part('harm', 'lead', 'black', -25, .5, 'lead', gain=1.2, seed=12, fx=lambda s, y, t: y+verb(y, 'hall', 2.4, .25, 3))
    for bar in (24, 48): [h.riff(bar+k, trem(q), .25) for k, q in enumerate(['E4n:4 C#4n:2 E4n:2', 'E4n:4 A4n:2 E4n:2', 'G#4n:4 E4n:2 B3n:2', 'D#4n:4 B4n:2 F#4n:2', 'C#5n:4 B4n:2 G#4n:2', 'A4n:3 E4n:3 E4n:2', 'F#4n:2 A4n:2 C#5n:4', 'D#5n:4 B4n:4'])]
    dress(s, {**{b0+k: r for b0 in (16, 40) for k, r in enumerate(['C#', 'C#', 'A', 'B', 'C#', 'C#', 'F#', 'G#'])}, **{b0+k: r for b0 in (24, 48) for k, r in enumerate(['C#', 'A', 'E', 'B', 'C#', 'A', 'F#', ('G#', 'B')])}, 56: 'C#', 57: 'D', 58: ('C#', 'E'), 59: ('D', None), 60: 'C#', 61: 'D', 62: ('F#', 'E'), 63: 'D', 36: 'C#', 37: 'D', 38: 'C#', 39: ('E', 'D'), 64: 'C#', 65: 'C#', 66: 'D'}); return s


# ------------------------------------------------------------------ STATIC
def radio(seed=0, density=.35, whistles=9):
    """Between stations: hiss that breathes, bursts, and carriers sliding past each other. Loops."""
    def f(s, n, t):
        r = rng(f'radio{seed}{s.id}'); T = np.arange(s.N)/SR; y = ring_noise(s, f'{seed}a', 500, 3800); slow = np.interp(T, np.linspace(0, s.L, 65), np.r_[(q := r.uniform(0, 1, 64)**2), q[:1]]); out = y*(.12+.5*slow)
        for _ in range(int(density*s.L)): i = int(r.uniform(0, s.N-SR)); L = int(r.uniform(.03, .3)*SR); out[i:i+L] += y[i:i+L]*r.uniform(.4, 1.3)*np.hanning(L)**.3*(np.sin(TAU*r.uniform(20, 90)*np.arange(L)/SR) > r.uniform(-.8, .3))
        for _ in range(whistles): L = int(r.uniform(1.2, 3.5)*SR); i = int(r.uniform(0, s.N-L)); a, b_ = r.uniform(300, 2600, 2); u = np.arange(L)/L; out[i:i+L] += .28*np.hanning(L)*np.sin(TAU*np.cumsum(np.abs(a+(b_-a)*u**1.5))/SR)
        y = eq(np.tile(np.tanh(out*.8), 2), ('hp', 350), ('lp', 4200), ('pk', 1600, 5, .9))[s.N:]; return tile(s, n, np.stack([y, np.roll(y, 700)], 1).astype(F))
    return f


def static_parts():
    AM = 'E3n E3n A3n - G3n - E3n - | D3n E3n - C3n - A2n C3n D3n'; AM2 = 'E3n E3n A3n - G3n - E3n - | D3n E3n - C3n - - A2n -'; FF = 'C3n C3n F3n - E3n - C3n - | D3n C3n - A2n - F3n E3n C3n'; GG = 'D3n D3n G3n - F3n - D3n - | E3n D3n - B2n - D3n B2n G2n'
    return dict(hook=[AM, AM2, FF, GG], hookch=['A', 'A', 'A', 'A', 'F', 'F', 'G', 'G'], verse=['A', 'A', 'E', 'E', 'F', 'F', 'D', 'E'], chorus=['F', 'G', 'A', 'A', 'F', 'G', 'C', 'E'],
     vb=['A2n - A2n A2n C3n - B2n - | A2n - A2n A2n E3n - D3n C3n', 'B2n - B2n B2n E3n - B2n - | G2n - G2n A2n B2n - G2n -', 'A2n - A2n A2n C3n - F3n - | E3n - C3n A2n F2n - A2n -', 'D3n - D3n F3n - A3n F3n D3n | E3n - G#3n - B3n - G#3n E3n'],
     cold=['C5n - - B4n - - E4n - | . . . . . . . .', 'C5n - - B4n - - G4n - | . . . . E4n - - -', 'A4n - - G4n - - F4n - | . . . . . . C4n -', 'B4n - - A4n - - D4n - | . . . . G4n - - -'],
     coldv=['E5n - . C5n - . B4n - | A4n - . E4n - . . .', 'E5n - . B4n - . G4n - | E4n - . B3n - . . .', 'C5n - . A4n - . F4n - | C4n - . A4n - . . .', 'F5n - . D5n - . A4n - | G#4n - . B4n - . E5n -'],
     tune=['A4n~ - - - C5n - F4n - | B4n~ - - - D5n - G4n - | E5n~ - - - - - D5n C5n | B4n - C5n - A4n~ - - -', 'A4n~ - - - C5n - F5n - | D5n~ - - - B4n - D5n - | G5n~ - - - E5n - C5n - | B4n~ - - - G#4n - E4n -'])


CHOR = lambda s, y, t: chorus(y, whole(.7, s), 3.4, 11, .5)+.0
@song
def static():
    """Post-punk on a pirate radio mast. The bass has the tune, the guitar is cold, the weather is in the desk."""
    s = Song('static', 'STATIC', 150, 64); K = s.kit(level=-16.2, room=1, snare=.5, t60=.6); P = static_parts()
    low = s.part('low', 'base', 'growl', -21.0, 0, 'bass', feel=.003, seed=2); hb = s.part('bass', 'base', 'growl', -18.6, -.05, 'bass', gain=1.1, feel=.0035, hp=75, fx=lambda s, y, t: (lambda m: chorus(m, whole(.75, s), 3.2, 10, .5)+verb(m, 'plate', 1.2, .10, 3))(eq(y, ('pk', 900, 5, .7), ('pk', 2400, 3, .8)))); g = s.pair('wires', 'base', -23.0, 'crunch', w=.9, hp=110)
    cold = s.part('cold', 'base', 'green', -23.5, .3, 'clean', gain=1.5, seed=3, feel=.003, fx=lambda s, y, t: (lambda c: c+echo(c, s.beat*.75, .5, .42, 4200, 6)+verb(c, 'plate', 1.8, .22, 4))(chorus(y, whole(.5, s), 3, 10, .5)))
    moto = {'kick': 'x.......x.x.....', 'snare': '....X.......X...', 'hat': 'x.h.x.h.x.h.x.h.'}
    def roots(bar, ch, vel=.9): [low.riff(bar+k, ' '.join([BL[r][0] + 'n']*8) if r in BL else ' '.join(['D1n']*8), vel=vel) for k, r in enumerate(ch)]
    def hook(bar, guitars, dr=moto):
        for k in range(4): hb.riff(bar+2*k, P['hook'][k]); cold.riff(bar+2*k, P['cold'][k])
        roots(bar, P['hookch'])
        if guitars: [g.riff(bar+k, f'{LO[r]}! - - {LO[r]} - - {LO[r]} -') for k, r in enumerate(P['hookch'])]
        else: [g.riff(bar+k, f'{LO[r]}! - - - - - - -') for k, r in ((0, 'A'), (4, 'F'), (6, 'G'))]
        beat(K, bar, dr, 8); K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar+4), 'crash2', .9); fill(K, bar+3, 'sSTF', 3); fill(K, bar+7, 'S.SSTTFF')
    def verse(bar):
        for k in range(4): hb.riff(bar+2*k, P['vb'][k]); cold.riff(bar+2*k, P['coldv'][k])
        for k, r in enumerate(P['verse']): g.riff(bar+k, f'. . {LO[r]}x {LO[r]}x . . {LO[r]}x .')
        roots(bar, P['verse'], .7); beat(K, bar, {'kick': 'x.....x.x.......', 'snare': '....X..g.g..X...', 'hat': 'xhxhxhxhxhxhxhxh'}, 8); beat(K, bar+1, {'floor': '..............xx'}); beat(K, bar+5, {'floor': '..............xx'}); fill(K, bar+7, 'SsSsFFFF')
    def chor(bar):
        for k, r in enumerate(P['chorus']): g.riff(bar+k, f'{LO[r]}! {LO[r]} {LO[r]} {LO[r]} {LO[r]} {LO[r]} {LO[r]} {LO[r]}'); hb.riff(bar+k, {'F': 'F2n F2n C3n F2n A2n F2n C3n F3n', 'G': 'G2n G2n D3n G2n B2n G2n D3n G3n', 'A': 'A2n A2n E3n A2n C3n A2n E3n G3n', 'C': 'C3n C3n G3n C3n E3n C3n G3n E3n', 'E': 'E3n E3n B3n E3n G#3n - B3n -'}[r])
        cold.riff(bar, 'C5n - - - - - - - | B4n - - - - - - - | C5n - - - - - - - | A4n - - - E4n - - - | C5n - - - - - - - | B4n - - - - - - - | E5n - - - C5n - - - | B4n - - - G#4n - - -')
        roots(bar, P['chorus'], 1); beat(K, bar, {'kick': 'x...x.x.x...x.x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'open': '..h...h...h...h.'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+7, 'S.S.S.S.SSSSFFFF', 0)
    hook(0, False); verse(8); hook(16, True); chor(24); verse(32); chor(40)
    # the mast sways: toms, one bass note, the dial turning
    for k in range(8): low.riff(48+k, 'A1n - - A1n A1n - - A1n' if k < 4 else ('F1n F1n F1n F1n F1n F1n F1n F1n' if k < 6 else 'E1n E1n E1n E1n E1n E1n E1n E1n'))
    hb.riff(48, 'A3n~ - - - G3n - E3n - | - - - - . . . . | A3n~ - - - G3n - C4n - | B3n - G3n - E3n - - - | F3n F3n F3n F3n A3n A3n A3n A3n | C4n C4n C4n C4n A3n A3n F3n F3n | E3n E3n E3n E3n G#3n G#3n G#3n G#3n | B3n B3n B3n B3n B3n! . B3n! .')
    cold.riff(48, '. . . . . . . . | E5n - - C5n - - A4n - | . . . . . . . . | G4n - - E4n - - . . '); g.riff(52, 'F2m F2m F2m F2m F2m F2m F2m F2m | F2 F2 F2 F2 F2 F2 F2 F2 | E2! E2 E2 E2 E2 E2 E2 E2 | E2! E2 E2 E2 E2! . E2! .')
    beat(K, 48, {'floor': 'x..x..x.x..x..x.', 'rack': '....x.......x..x', 'kick': 'x.......x.......'}, 4); beat(K, 52, {'floor': 'x.x.x.x.x.x.x.x.', 'snare': '....x.......x...', 'kick': 'x...x...x...x...'}, 2); beat(K, 54, {'snare': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...', 'floor': 'x...x...x...x...'}); fill(K, 55, 'SSSSSSSSS...S...', 0)
    hook(56, True, {**moto, 'kick': 'x...x.x.x.x...x.', 'open': 'x...x...x...x...', 'hat': '................'})
    s.make('radio', 'base', -33, radio(1))
    d = s.pair('mast', 'drive', -22.8, 'hardcore', w=.6, hp=150)
    for bar in (0, 16, 56): d.riff(bar, 'A2w! - - A2w - - A2w - | - - A2w - G2M - A2w - | A2w! - - A2w - - A2w - | - - A2w - C3M - B2 - | F2M! - - F2M - - F2M - | - - F2M - A2 - F2M - | G2M! - - G2M - - G2M - | - - G2M - B2 - G2M -')
    for bar in (8, 32): d.riff(bar, 'A2m A2m A2m A2m A2m A2m A2m A2m | A2m A2m A2m A2m C3 - B2 - | E2m E2m E2m E2m E2m E2m E2m E2m | E2m E2m E2m E2m G2 - E2 - | F2m F2m F2m F2m F2m F2m F2m F2m | F2m F2m F2m F2m A2 - F2 - | D3 D3 D3 D3 D3 D3 D3 D3 | E3! - - - E3 E3 E3 E3')
    for bar in (24, 40): [d.riff(bar+k, f'{r}! '+' '.join([r]*7), down=False) for k, r in enumerate(['F3M', 'G3M', 'A3w', 'A3w', 'F3M', 'G3M', 'C4M', 'E3M'])]
    d.riff(48, 'A2! - - - - - - - | - - - - - - - - | A2! - - - - - - - | G2! - - - E2! - - - | F3 F3 F3 F3 F3 F3 F3 F3 | F3 F3 F3 F3 A3 A3 A3 A3 | E3! E3 E3 E3 E3 E3 E3 E3 | E3! E3 E3 E3 E3! . E3! .')
    a2 = s.part('arrow', 'drive', 'black', -24.5, -.45, 'clean', gain=1.7, seed=8, fx=lambda s, y, t: y+echo(y, s.beat*.75, .5, .4, 4200, 6)+verb(y, 'plate', 1.8, .2, 6))
    for bar in (0, 16, 56): a2.riff(bar, '. . . . . . . . | E5n E5n D5n - C5n - A4n - | . . . . . . . . | E5n E5n D5n - C5n - E4n - | . . . . . . . . | F5n F5n E5n - C5n - A4n - | . . . . . . . . | G5n G5n F5n - D5n - B4n -')
    ld = s.part('lead', 'lead', 'green', -21.2, .1, 'lead', gain=1.15, seed=13, fx=lambda s, y, t: y+echo(y, s.beat*.75, .45, .28, 3600)+verb(y, 'plate', 1.8, .2, 2)); ld.melodic = True
    for bar in (24, 40): ld.riff(bar, P['tune'][0]); ld.riff(bar+4, P['tune'][1])
    for bar in (0, 16, 56): ld.riff(bar, 'E5n~! - - - - - D5n - | C5n~ - - - - - A4n - | E5n~ - - - G5n - E5n - | D5n - C5n - A4n~ - - - | F5n~ - - - E5n - C5n - | A4n~ - - - C5n - F5n - | D5n~! - - - - - B4n - | G4n - B4n - D5n~ - - -')
    ld.riff(8, '. . . . . . . . | . . . . C5n^ - B4n A4n | . . . . . . . . | . . . . B4n^ - G4n E4n | . . . . . . . . | . . . . C5n^ - A4n F4n | F5n~ - - - D5n - A4n - | B4n~ - - - G#4n - - -', rep=1); ld.riff(32, '. . . . . . . . | . . . . C5n^ - B4n A4n | . . . . . . . . | . . . . B4n^ - G4n E4n | . . . . . . . . | . . . . C5n^ - A4n F4n | F5n~ - - - D5n - A4n - | B4n~ - - - G#4n - - -')
    ld.riff(48, 'A4n~! - - - - - - - | C5n~ - - - B4n - G4n - | A4n~! - - - - - E5n - | D5n~ - - - B4n~ - - - | C5n - C5n - A4n - A4n - | F5n - F5n - C5n - C5n - | E5n - E5n - B4n - B4n - | G#5n^! - - - - - - -')
    s.make('howl', 'lead', -26, lambda s, n, t: (lambda y: pan(y.mean(1), -.3)+verb(y, 'hall', 2.8, .6, 4))(place(n, [(s.at(b0), howl(s.beat*l, m, rng(f'st{b0}'), .22, .9, m-5)) for b0, l, m in ((7, 4, 76), (15, 5, 81), (30.5, 6, 83), (48, 14, 76), (52, 15, 77), (63, 4, 79))], s)))
    dress(s, {**{b0+k: r for b0 in (0, 16, 56) for k, r in enumerate(P['hookch'])}, **{b0+k: r for b0 in (8, 32) for k, r in enumerate(P['verse'])}, **{b0+k: r for b0 in (24, 40) for k, r in enumerate(P['chorus'])}, **{48+k: r for k, r in enumerate('AAAAFFEE')}}); return s


# ------------------------------------------------------------------ STATIC, FULL STORM
@song
def static_full_storm():
    """The mast is coming down. Half-time wreckage with thunder on the one, then the hook at full tilt."""
    s = Song('static_full_storm', 'STATIC FULL STORM', 150, 64); K = s.kit(level=-15.8, kick=2, toms=2, room=4, t60=.85); P = static_parts()
    low = s.part('low', 'base', 'growl', -19.4, 0, 'bass', gain=1.4, feel=.003, seed=2); hb = s.part('bass', 'base', 'growl', -20.0, -.05, 'bass', gain=1.4, feel=.0035, hp=75, fx=lambda s, y, t: chorus(eq(y, ('pk', 900, 5, .7), ('pk', 2400, 3, .8)), whole(.75, s), 3.2, 10, .5)); g = s.pair('steel', 'base', -20.8, 'hardcore', w=.92, gain=1.2)
    bolts = []
    def wreck(bar, ch=('A', 'A', 'F', 'G', 'A', 'A', 'F', 'E')):        # half time
        for k, r in enumerate(ch): g.riff(bar+k, f'{LO[r]}! - - - - - {LO[r]}m {LO[r]}m' if k % 2 == 0 else f'{LO[r]}! - {LO[r]}m {LO[r]}m {LO[r]}! - - -'); low.riff(bar+k, f'{BL[r][0]}n - - - - - {BL[r][0]}n {BL[r][0]}n' if k % 2 == 0 else f'{BL[r][0]}n - {BL[r][0]}n {BL[r][0]}n {BL[r][0]}n - - -')
        for k in range(4): hb.riff(bar+2*k, [P['hook'][0], P['hook'][1], 'C3n C3n F3n - E3n - C3n - | D3n D3n G3n - F3n - D3n -', 'E3n E3n A3n - G3n - E3n - '+'| C3n C3n F3n - G#3n - B3n -'][0 if k == 0 else 2 if k == 1 else 0 if k == 2 else 3])
        for k in range(8): beat(K, bar+k, {'kick': 'x...........x.x.' if k % 2 == 0 else 'x...x.x.x.......', 'rimshot': '........X.......', 'china': 'x...x...x...x...', 'floor': '......x.........'})
        for k in (0, 2, 4, 6): bolts.append((bar+k, 0, 1 if k in (0, 4) else .7)); K.kit.hit(s.at(bar+k), 'low', 1.05); K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1)
        fill(K, bar+3, 'FFLL', 3); fill(K, bar+7, 'SSTTMMFFLLLL', 1)
    def gale(bar):                         # the hook, twice as angry
        for k in range(4): hb.riff(bar+2*k, P['hook'][k])
        for k, r in enumerate(P['hookch']): g.riff(bar+k, f'{LO[r]}! {LO[r]}m {LO[r]}m {LO[r]} {LO[r]}m {LO[r]}m {LO[r]} {LO[r]}m'); low.riff(bar+k, ' '.join([BL[r][0]+'n']*8))
        beat(K, bar, {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'wash': 'x...x...x...x...'}, 8); K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar+4), 'china', 1); bolts.append((bar, 0, .9)); bolts.append((bar+4, 0, .6)); fill(K, bar+3, 'SSFF', 3); fill(K, bar+7, 'SSTTFFLL')
    def chor(bar):
        for k, r in enumerate(P['chorus']): g.riff(bar+k, f'{LO[r]}! {LO[r]} {LO[r]} {LO[r]} {LO[r]}! {LO[r]} {LO[r]} {LO[r]}'); low.riff(bar+k, ' '.join([BL[r][0]+'n']*8)); hb.riff(bar+k, {'F': 'C4n - A3n - F3n - A3n -', 'G': 'B3n - G3n - D3n - G3n -', 'A': 'C4n - A3n - E3n - A3n -', 'C': 'C4n - G3n - E3n - G3n -', 'E': 'B3n - G#3n - E3n - G#3n -'}[r])
        beat(K, bar, {'kick': 'x.x...x.x.x...x.', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...', 'floor': '..............x.'}, 8); [K.kit.hit(s.at(bar+k), 'crash', 1) for k in (0, 2, 4, 6)]; bolts.extend([(bar, 0, 1), (bar+4, 0, .8)]); fill(K, bar+7, 'S.S.S.S.SSFFLLLL', 0)
    wreck(0); gale(8); gale(16); chor(24); wreck(32)
    for k, r in enumerate(['A', 'A', 'A', 'A', 'F', 'F', 'E', 'E']): low.riff(40+k, f'{BL[r][0]}n - - {BL[r][0]}n {BL[r][0]}n - - {BL[r][0]}n' if k < 4 else ' '.join([BL[r][0]+'n']*8)); g.riff(40+k, '. . . . . . . .' if k < 2 else 'A2x A2x . A2x A2x . A2x .' if k < 4 else ' '.join([LO[r]+('m' if k < 6 else '')]*8))
    hb.riff(40, 'A3n~ - - - G3n - E3n - | - - - - . . . . | A3n~ - - - G3n - C4n - | B3n - G3n - E3n - - - | F3n F3n F3n F3n A3n A3n A3n A3n | C4n C4n C4n C4n A3n A3n F3n F3n | E3n E3n E3n E3n G#3n G#3n G#3n G#3n | B3n B3n B3n B3n B3n! . B3n! .')
    beat(K, 40, {'low': 'x..x..x.x..x..x.', 'floor': 'x..x..x.x..x..x.', 'rack': '....x.......x..x'}, 4); beat(K, 44, {'floor': 'x.x.x.x.x.x.x.x.', 'snare': '....X.......X...', 'kick': 'x...x...x...x...'}, 2); beat(K, 46, {'snare': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...', 'floor': 'x...x...x...x...'}); fill(K, 47, 'SSSSSSSSS...S...', 0); bolts.extend([(40, 0, 1), (42, 0, .7), (44, 0, .8)])
    chor(48); gale(56)
    s.make('thunder', 'base', -25.5, lambda s, n, t: place(n, [(s.at(b_, q), thunder(int(b_*7), 4.4, .8)*g_) for b_, q, g_ in bolts], s)); s.make('radio', 'base', -33, radio(4, .6, 12))
    d = s.pair('wind', 'drive', -22.5, 'saw', w=.55, hp=150)
    for bar in (0, 32): d.riff(bar, 'A3w! - - - - - - - | - - - - G3! - A3 - | F3M! - - - - - - - | G3M! - - - - - - - | A3w! - - - - - - - | - - - - C4! - B3 - | F3M! - - - - - - - | E3M! - - - - - - -')
    for bar in (8, 16, 56): [d.riff(bar+k, f'{r}! - - {r} - - {r} -') for k, r in enumerate(['A3', 'A3', 'A3', 'A3', 'F3', 'F3', 'G3', 'G3'])]
    for bar in (24, 48): [d.riff(bar+k, f'{r}! '+' '.join([r]*7), down=False) for k, r in enumerate(['F3M', 'G3M', 'A3w', 'A3w', 'F3M', 'G3M', 'C4M', 'E3M'])]
    d.riff(40, 'A2! - - - - - - - | - - - - - - - - | A2! - - - - - - - | G2! - - - E2! - - - | F3 F3 F3 F3 F3 F3 F3 F3 | F3 F3 F3 F3 A3 A3 A3 A3 | E3! E3 E3 E3 E3 E3 E3 E3 | E3! E3 E3 E3 E3! . E3! .')
    cold = s.part('cold', 'drive', 'green', -24.5, .3, 'clean', gain=1.7, seed=3, feel=.003, fx=lambda s, y, t: (lambda c: c+echo(c, s.beat*.75, .5, .45, 4200, 6)+verb(c, 'hall', 2.6, .3, 4))(chorus(y, whole(.5, s), 3, 10, .5)))
    for bar in (0, 8, 16, 32, 56): [cold.riff(bar+2*k, P['cold'][k] if bar not in (0, 32) else [P['cold'][0], 'A4n - - G4n - - F4n - | B4n - - A4n - - D4n -', P['cold'][1], 'A4n - - G4n - - F4n - | B4n - - G#4n - - E4n -'][k]) for k in range(4)]
    ld = s.part('lead', 'lead', 'black', -21.2, .1, 'lead', gain=1.3, seed=13, fx=lambda s, y, t: y+echo(y, s.beat*.75, .45, .25, 3600)+verb(y, 'hall', 2.6, .2, 2)); ld.melodic = True
    for bar in (24, 48): ld.riff(bar, P['tune'][0].replace('4n', '5n').replace('E5n', 'E5n')); ld.riff(bar+4, P['tune'][1])
    for bar in (8, 16, 56): ld.riff(bar, 'E5n~! - - - - - D5n - | C5n~ - - - - - A4n - | E5n~ - - - G5n - E5n - | D5n - C5n - A4n~ - - - | F5n~ - - - E5n - C5n - | A4n~ - - - C5n - F5n - | D5n~! - - - - - B4n - | G4n - B4n - D5n~ - - -')
    s.make('howl', 'lead', -21.5, lambda s, n, t: (lambda y: y*.8+verb(y, 'hall', 3.0, .6, 4))(place(n, [(s.at(b_), pan(howl(s.beat*l, m, rng(f'fs{b_}'), .3, .7, m-e), p)) for b_, l, m, e, p in [(b0+k, l, m, e, p) for b0 in (0, 32) for k, l, m, e, p in ((0, 7.5, 76, 7, -.4), (2, 3.8, 77, 1, .4), (3, 3.8, 74, 3, .4), (4, 7.5, 81, 5, -.4), (6, 3.8, 77, 4, .4), (7, 3.8, 80, -3, .4))]+[(40, 15, 76, 7, -.3), (44, 7.5, 77, 1, .3), (46, 7.5, 83, 6, 0)]], s)))
    dress(s, {**{b0+k: r for b0 in (8, 16, 56) for k, r in enumerate(P['hookch'])}, **{b0+k: r for b0 in (24, 48) for k, r in enumerate(P['chorus'])}, **{b0+k: r for b0 in (0, 32) for k, r in enumerate('AAFGAAFE')}}); return s


# ------------------------------------------------------------------ SOUNDHOLE, REVERSED
FORM = {'hook': 'AAFGACDE', 'verse': 'AACGAAFE', 'chorus': 'AFCGAFDE', 'bridge': 'FFDDAGFE'}
MOTIF = [[(0, 76, .7), (.75, 79, .21), (1, 81, 1.34), (2.5, 79, .44), (3, 76, .95)], [(0, 72, 1.43), (1.5, 74, .45), (2, 76, .65), (3.5, 72, .42)], [(0, 69, .72), (.75, 72, .21), (1, 76, 1.4), (2.5, 72, .48), (3, 69, .96)], [(0, 71, 1.25), (1.5, 74, .4), (2, 79, 1.4), (3.5, 77, .44)]]
REFRAIN = [[(0, 69, 1.4), (1.5, 76, .45), (2, 76, .46), (2.5, 79, 1.36)], [(0, 77, 1.48), (1.5, 76, .45), (2, 72, 1.44), (3.5, 69, .48)], [(0, 67, .9), (1, 72, .48), (1.5, 74, .47), (2, 76, 1.9)], [(0, 74, 1.44), (1.5, 71, .44), (2, 67, .9), (3, 71, .44), (3.5, 72, .48)]]
@song
def soundhole_reversed():
    """Today's ENCORE score with the tape threaded the wrong way: the old recording breathes in, the new band hits on the one."""
    s = Song('soundhole_reversed', 'SOUNDHOLE REVERSED', 128, 64); K = s.kit(level=-16.0, kick=1.5, room=2, t60=.7); b = s.part('bass', 'base', 'growl', -18.8, 0, 'bass', gain=1.2, feel=.003); g = s.pair('drop', 'base', -21.2, 'hardcore', w=.9, gain=.9); R2 = {**LO, 'D': 'D3'}; B2 = {'A': 'A1', 'F': 'F1', 'C': 'C2', 'G': 'G1', 'D': 'D2', 'E': 'E1'}; breaths = []
    def half(bar, ch, dark=False):
        for k, r in enumerate(ch):
            q = R2[r]; g.riff(bar+k, f'{q}! - - - - - {q}m {q}m' if k % 2 == 0 else f'{q}! - {q}m {q}m {q}! - . .'); b.riff(bar+k, f'{B2[r]}n - - - - - {B2[r]}n {B2[r]}n' if k % 2 == 0 else f'{B2[r]}n - {B2[r]}n {B2[r]}n {B2[r]}n - - -')
            beat(K, bar+k, {'kick': 'x.........x.x...' if k % 2 == 0 else 'x...x.x.......x.', 'rimshot': '........X.......', 'china' if dark else 'wash': 'x...x...x...x...'}); breaths.append((bar+k, r)) if k % 2 == 0 else None
        for k in (0, 4): K.kit.hit(s.at(bar+k), 'crash', 1); K.kit.hit(s.at(bar+k), 'low', 1)
        fill(K, bar+3, 'FFLL', 3); fill(K, bar+7, 'S.SSTTFFLL', 1.5)
    def full(bar, ch, big):
        for k, r in enumerate(ch):
            q = R2[r]; n = B2[r]; g.riff(bar+k, f'{q}! - - {q} {q} {q}! - -' if big else f'{q}! . {q}m {q}! - {q}m {q} {q}m'); b.riff(bar+k, ' '.join([n+'n']*8) if big else f'{n}n {n}n {n}n {n}n {n}n {n}n {n}n {n}n')
        beat(K, bar, {'kick': 'x..x..x.x.x..x..' if big else 'x..x..x...x..x..', 'rimshot' if big else 'snare': '....X.......X...', 'wash' if big else 'hat': 'x...x...x...x...' if big else 'xhxhxhxhxhxhxhxh', 'open': '..h...h...h...h.' if big else '..............x.'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in ((0, 2, 4, 6) if big else (0, 4))]; fill(K, bar+3, 'sSSF', 3); fill(K, bar+7, 'SSTTFFFF'); breaths.append((bar, ch[0])); breaths.append((bar+4, ch[4]))
    half(0, FORM['hook']); half(8, FORM['verse'], True); full(16, FORM['chorus'], True); full(24, FORM['verse'], False); full(32, FORM['chorus'], True)
    for k, r in enumerate(FORM['bridge']): b.riff(40+k, f'{B2[r]}n - - - - - - -' if k < 4 else ' '.join([B2[r]+'n']*8)); breaths.append((40+k, r)); g.riff(40+k, '. . . . . . . .' if k < 4 else ' '.join([R2[r]+('m' if k < 6 else '')]*8))
    beat(K, 40, {'low': 'x.......x.......', 'rack': '......x.......x.', 'chik': '....x.......x...'}, 4); beat(K, 44, {'floor': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...'}, 2); beat(K, 46, {'snare': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...'}); fill(K, 47, 'SSSSSSSSSSSS....', 0)
    half(48, FORM['hook'], True); full(56, FORM['chorus'], True)
    old = [sf.read(SA/f'Soundscape/Encore/{k}.ogg', dtype='float32')[0] for k in ('club', 'drive', 'rafters')]; src = {'A': 0, 'F': 2, 'G': 3, 'C': 5, 'D': 6, 'E': 7}
    def tape(s, n, t):                     # the old record, one bar at a time, backwards, breathing into each downbeat
        ev = []; L = int(round(4*s.beat*SR))
        for bar, r in breaths: i = src[r]*L; x = (old[0]*.45+old[1]*1.3+old[2]*1.3)[i:i+L][::-1]; u = np.arange(L)/L; x = x*(u**1.6)[:, None]*np.minimum(1, (L-np.arange(L))/200)[:, None]; ev.append((s.at(bar)-L/SR, x))
        for bar, _ in breaths: y = (smp('rusty/Samples/crash_17/cr/oh/'+[f for f in listing('rusty/Samples/crash_17/cr/oh') if '_vl5_' in f][0].split('/')[-1])[:int(1.9*SR)])[::-1]; y = two(y)*(np.linspace(0, 1, len(y))**1.5*np.minimum(1, (len(y)-np.arange(len(y)))/240))[:, None]; ev.append((s.at(bar)-len(y)/SR, y*1.1))
        y = place(n, ev, s); return eq(y.astype(F), ('hp', 160), ('pk', 1200, 2, .7))
    s.make('tape', 'base', -23.5, tape)
    d = s.pair('wall', 'drive', -22.8, 'crunch', w=.55, hp=160)
    for bar, ch, big in ((0, 'hook', 0), (8, 'verse', 0), (16, 'chorus', 1), (24, 'verse', 2), (32, 'chorus', 1), (48, 'hook', 0), (56, 'chorus', 1)):
        for k, r in enumerate(FORM[ch]): c = {'A': 'A3w', 'F': 'F3M', 'C': 'C4M', 'G': 'G3M', 'D': 'D4', 'E': 'E3M'}[r]; d.riff(bar+k, f'{c}! - - - - - - -' if big == 0 else f'{c}! {c} {c} {c} {c} {c}! {c} {c}' if big == 1 else f'. {c} . {c} . {c} {c} .', down=False)
    d.riff(44, 'A3 A3 A3 A3 A3 A3 A3 A3 | G3 G3 G3 G3 G3 G3 G3 G3 | F3 F3 F3 F3 F3 F3 F3 F3 | E3! E3 E3 E3 E3! . . .')
    def back(p):                           # the old hook, played to a reversed tape
        for bar in (0, 48):
            for k in range(8): [p.note(s.at(bar+k, q), m, l*s.beat, 1.0, vib=.2 if l > 1 else 0) for q, m, l in (MOTIF[k % 4] if k < 5 else [(0, 72, 1.9), (2, 79, 1.9)] if k == 5 else [(0, 74, 1.9), (2, 69, 1.9)] if k == 6 else [(0, 71, 3.8)])]
        for bar in (8, 24): [p.note(s.at(bar+k, q), m, l*s.beat, .95) for k, m, q, l in ((1, 76, 0, 3.5), (3, 74, 0, 1.9), (3, 71, 2, 1.9), (5, 76, 0, 3.5), (7, 71, 0, 1.9), (7, 68, 2, 1.9))]
        for k, m in enumerate((81, 77, 74, 77, 76, 74, 72, 71)): p.note(s.at(40+k), m, 3.9*s.beat, 1.0, vib=.2)
    s.make('backwards', 'drive', -23.5, lambda s, n, t: backwards(s, n, 'lead', 'green', back, 1.1, 21, lambda y: y+verb(y, 'hall', 2.4, .5, 6)))
    ld = s.part('lead', 'lead', 'black', -20.8, 0, 'lead', gain=1.2, seed=17, fx=lambda s, y, t: y+echo(y, s.beat*.75, .4, .25)+verb(y, 'plate', 1.8, .18, 2)); ld.melodic = True
    def line(bar, phr, ks=range(8)):
        for k in ks:
            for q, m, l in phr[k % 4]: ld.pl.note(s.at(bar+k, q), m, l*s.beat, 1.0, vib=.28 if l > 1.2 else 0, bend=[(0, -2), (.06, -2), (.16, 0)] if l > 1.3 and k % 2 == 0 else None); ld.lead.append(((bar+k)*4+q, l, m, 'n'))
    for bar in (16, 32, 56): line(bar, REFRAIN, range(6)); ld.riff(bar+6, 'D5n~ - - - F5n - D5n - | E5n~ - - - G#5n - B5n -')
    line(0, MOTIF, range(5)); line(48, MOTIF, range(5)); [ld.riff(bar+5, 'C5n - E5n - G5n~ - - - | F5n~ - - - D5n - A4n - | B4n~ - - - - - - -') for bar in (0, 48)]
    for bar in (8, 24): ld.riff(bar, '. . . . E5n^! - - D5n | C5n - A4n - . . . . | . . . . G5n^ - - E5n | D5n - B4n - . . . . | . . . . E5n^! - - D5n | C5n - A4n - . . . . | . . . . C5n - F5n - | E5n~ - - - G#4n - B4n -')
    ld.riff(44, 'A5n^! - - - - - G5n E5n | D5n - B4n - G4n - B4n - | C5n C5n C5n C5n F5n F5n F5n F5n | G#5n^! - - - - - - -')
    s.make('choir', 'lead', -27, lambda s, n, t: (lambda y: y+verb(y, 'hall', 2.6, .6, 5))(place(n, [(s.at(bar+k), choir({'A': [57, 60, 64], 'F': [57, 60, 65], 'C': [55, 60, 64], 'G': [55, 59, 62], 'D': [57, 62, 65], 'E': [56, 59, 64]}[r], s.beat*4, k)) for bar, f in ((0, 'hook'), (16, 'chorus'), (32, 'chorus'), (40, 'bridge'), (48, 'hook'), (56, 'chorus')) for k, r in enumerate(FORM[f])], s)))
    dress(s, {bar+k: r for bar, f in ((0, 'hook'), (8, 'verse'), (16, 'chorus'), (24, 'verse'), (32, 'chorus'), (40, 'bridge'), (48, 'hook'), (56, 'chorus')) for k, r in enumerate(FORM[f])}); return s


# ------------------------------------------------------------------ GHOST TRAIN, MIDNIGHT
@song
def ghost_train_midnight():
    """The hook at half speed under a church organ, then the train leaves the rails."""
    s = Song('ghost_train_midnight', 'GHOST TRAIN MIDNIGHT', 150, 64); K = s.kit(level=-16.0, kick=1.5, toms=2.5, room=4, t60=.9); G = ghost_parts(s, K); b = s.part('bass', 'base', 'growl', -19, 0, 'bass', gain=1.3, feel=.003); tw = s.part('twang', 'base', 'green', -19.8, -.2, 'clean', gain=2.0, seed=3, fx=drip(.75), feel=.003); g = s.pair('coffin', 'base', -21.6, 'hardcore', w=.92, hp=90)
    slow = lambda q: ' '.join(f'{t} -' if t not in '.-' else f'{t} {t}' for t in q.split()); org, chs, bells = [], [], []; HK = ['E', 'E', 'F', 'E', 'E', 'E', 'G', 'E']
    V = {'E': ([52, 56, 59, 64], 28), 'F': ([53, 57, 60, 65], 29), 'G': ([50, 55, 59, 62], 31), 'A': ([52, 57, 60, 64], 33), 'C': ([52, 55, 60, 64], 36), 'Bb': ([53, 58, 62, 65], 34)}
    def dread(bar, n=16, drums=True):
        for k in range(n//2):
            r = HK[k]; q = slow(G['hook'][k]).split(); tw.riff(bar+2*k, ' '.join(q[:8])); tw.riff(bar+2*k+1, ' '.join(q[8:])); a = BL[r][0]; b.riff(bar+2*k, f'{a}n~ - - - - - - - | - - - - {a}n - {"F1" if r == "E" else "E1"}n -'); g.riff(bar+2*k, f'{LO[r]}! - - - - - - - | - - - - . . . .' if k % 4 != 3 else f'{LO[r]}! - - - - - - - | {LO[r]}m {LO[r]}m {LO[r]}m {LO[r]}m {LO[r]}! - - -')
            org.append((bar+2*k, r, 7.8)); chs.append((bar+2*k, r, 7.8)); bells.append(bar+2*k)
            beat(K, bar+2*k, {'kick': 'x.............x.', 'rimshot': '........X.......', 'low': 'x...............', 'floor': '..........x...x.', 'china': 'x.......x.......'}); beat(K, bar+2*k+1, {'kick': 'x.....x.........', 'rimshot': '........X.......', 'floor': '....x.....x.x.xx' if k % 2 else '............x.x.', 'china': 'x.......x.......'})
        fill(K, bar+n-1, 'SSSSTTTTFFFFLLLL', 0)
    def hook(bar):                         # double time
        for k in range(8):
            q = G['hook'][k].split(); tw.riff(bar+k, ' '.join(f'{t} {t},' if t != '-' else '- -' for t in q), .25); b.riff(bar+k, G['hookb'][k]); r = LO[HK[k]]; g.riff(bar+k, f'{r}! {r}m {r}m {r} {r}m {r}m {r} {r}m' if k % 4 != 3 else f'{r}! {r} {r}! {r} {r}! - - -')
        beat(K, bar, {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'wash': 'x...x...x...x...', 'floor': '......x.......x.'}, 8); K.kit.hit(s.at(bar), 'crash', 1); K.kit.hit(s.at(bar+4), 'china', 1); fill(K, bar+3, 'SSFF', 3); fill(K, bar+7, 'SSSSTTMMFFLL', 1)
        for k in (0, 4): org.append((bar+k, 'E', 7.6)) if k == 0 else [org.append((bar+4, 'E', 7.6)), org.append((bar+6, 'G', 1.9)), org.append((bar+6.5, 'F', 1.9)), org.append((bar+7, 'E', 3.6))]
        org.append((bar+2, 'F', 3.8)); org.append((bar+3, 'E', 3.8))
    def chorus_(bar):
        for k, r in enumerate(G['chorus']):
            a, f, t3, o = BL[r]; b.riff(bar+k, f'{a}n {a}n {a}n {a}n {a}n {a}n {f}n {t3}n'); g.riff(bar+k, f'{LO[r]}! {LO[r]} {LO[r]} {LO[r]} {LO[r]}! {LO[r]} {LO[r]} {LO[r]}'); tw.riff(bar+k, {'A': 'A3w! - - A3w - - A3w -', 'F': 'F3M! - - F3M - - F3M -', 'C': 'C4M! - - C4M - - C4M -', 'G': 'G3M! - - G3M - - G3M -', 'E': 'E3M! - - E3M - - E3M -'}[r]); org.append((bar+k, r, 3.8)); chs.append((bar+k, r, 3.9))
        beat(K, bar, {'kick': 'x.x...x.x.x...x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'crash2': 'x...............'}, 8); [K.kit.hit(s.at(bar+k), 'crash', 1) for k in (0, 4)]; fill(K, bar+3, 'FFLL', 3); fill(K, bar+7, 'S.S.S.S.SSSSFFLL', 0)
    dread(0); hook(16); chorus_(24)
    for k, r in enumerate(G['verse']):
        a, f, t3, o = BL[r]; b.riff(32+k, f'{a}n {a}n {f}n {a}n {t3}n {a}n {f}n {t3}n'); tw.riff(32+k, G['tune'][k]); g.riff(32+k, f'{LO[r]}m {LO[r]}m {LO[r]}! {LO[r]}m {LO[r]}m {LO[r]}m {LO[r]}! {LO[r]}')
        for q in (1, 3): org.append((32+k+q/4, r, .45))
    beat(K, 32, {'kick': 'x...x...x...x...', 'snare': '..X...X...X...X.', 'hat': 'x...x...x...x...'}, 8); K.kit.hit(s.at(32), 'crash', 1); fill(K, 39, 'S.SSFFLL')
    dread(40, 8); hook(48); chorus_(56)
    s.make('organ', 'base', -23.0, lambda s, n, t: (lambda y: y+verb(y, 'hall', 3.2, .45, 8))(eq(place(n, [(s.at(b_), pipes(V[r][0], s.beat*l, V[r][1] if l > 3 else None)*(1 if l > 1 else 1.3)) for b_, r, l in org], s), ('hs', 2600, -6), ('lp', 6000))))
    s.make('choir', 'base', -25.5, lambda s, n, t: (lambda y: y+verb(y, 'hall', 3.2, .7, 5))(place(n, [(s.at(b_), choir(V[r][0][1:], s.beat*l, int(b_))) for b_, r, l in chs], s)))
    d = s.pair('wall', 'drive', -22.6, 'saw', w=.55, hp=150)
    for bar, n in ((0, 8), (40, 4)): [d.riff(bar+2*k, f'{r}! - - - - - - - | - - - - - - . .') for k, r in enumerate(['E3M', 'E3M', 'F3M', 'E3M', 'E3M', 'E3M', 'G3M', 'E3M'][:n])]
    for bar in (16, 48): [d.riff(bar+k, f'{r}! - - {r} - - {r} -' if k % 4 != 3 else f'{r}! . {r}! . {r}! - - -') for k, r in enumerate(['E3', 'E3', 'F3', 'E3', 'E3', 'E3', 'G3', 'E3'])]
    for bar in (24, 56): [d.riff(bar+k, f'{r}! '+' '.join([r]*7), down=False) for k, r in enumerate(['A3w', 'F3M', 'C4M', 'G3M', 'A3w', 'F3M', 'E3M', 'E3M'])]
    for k, r in enumerate(G['verse']): d.riff(32+k, f'. . {r}3! {r}3 . . {r}3! {r}3')
    t2 = s.part('twang2', 'drive', 'black', -24, .5, 'clean', gain=2.0, seed=4, fx=drip(.7)); t2.riff(32, ' '.join(['C5n - - E5n D5n - C5n -', 'B4n - - D5n C5n - B4n -', 'A4n - - C5n B4n - A4n -', 'G#4n - A4n - B4n - E5n -', 'C5n - - E5n A5n~ - E5n -', 'G5n - - D5n B4n - D5n -', 'A5n - F5n - C5n - F5n -', 'E5n~ - - - G#4n - - -']))
    for bar in (4, 12, 44): t2.riff(bar, 'F4n~ - - - G#4n~ - - - | E4n~ - - - - - - - ')
    wail = [(0, 0, 6, 76), (1, 2, 2, 77), (2, 0, 8, 76), (4, 0, 6, 77), (5, 2, 2, 81), (6, 0, 7, 80)]; ch = [(0, 0, 4, 81), (1, 0, 4, 84), (2, 0, 4, 79), (3, 0, 2, 83), (3, 2, 2, 86), (4, 0, 4, 88), (5, 0, 2, 84), (5, 2, 2, 81), (6, 0, 4, 80), (7, 0, 3.5, 83)]; fast = [(0, 0, 3, 76), (0, 3, 1, 77), (1, 0, 4, 76), (2, 0, 3, 77), (2, 3, 1, 81), (3, 0, 4, 80), (4, 0, 3, 76), (4, 3, 1, 77), (5, 0, 2, 76), (5, 2, 2, 81), (6, 0, 2, 83), (6, 2, 2, 81), (7, 0, 3.5, 80)]
    ln = [(b0+a, q, l, m) for b0 in (0, 8, 40) for a, q, l, m in wail]+[(b0+a, q, l, m) for b0 in (16, 48) for a, q, l, m in fast]+[(b0+a, q, l, m) for b0 in (24, 56) for a, q, l, m in ch]
    s.make('wail', 'lead', -22, lambda s, n, t: (lambda y: pan(y, .12)+verb(y, 'spring', 2.4, .5, 3, 250, 5000)+verb(y, 'hall', 3, .25, 3))(theremin(s, n, ln)))
    ld = s.part('lead', 'lead', 'black', -21.5, -.2, 'lead', gain=1.2, seed=6, fx=lambda s, y, t: y+verb(y, 'spring', 2.4, .3, 5, 250, 5000)); ld.melodic = True
    for bar in (24, 56): [ld.riff(bar+k, ' '.join(f'{t} {t},' if t != '-' else '- -' for t in G['big'][k].replace('~', '').split()) if k in (1, 5) else G['big'][k], .25 if k in (1, 5) else .5) for k in range(8)]
    ld.riff(32, ' '.join(['. . . . E5n^ - C5n A4n', '. . . . D5n^ - B4n G4n', '. . . . C5n - A4n F4n', 'B4n B4n G#4n B4n E5n~ - - -', '. . . . A5n^ - E5n C5n', '. . . . G5n - D5n B4n', 'F5n F5n E5n C5n A4n - C5n -', 'B4n~ - - - E5n - - -']))
    s.make('high', 'lead', -26, lambda s, n, t: (lambda y: y+verb(y, 'hall', 3.2, .7, 9))(place(n, [(s.at(b_), choir([m+12 for m in V[r][0][2:]], s.beat*l, 50+int(b_), 6, 3)) for b_, r, l in chs], s)))
    dress(s, {**{b0+k: (HK[k] if k != 6 else ('G', 'F')) for b0 in (16, 48) for k in range(8)}, **{b0+k: r for b0 in (24, 56) for k, r in enumerate(G['chorus'])}, **{32+k: r for k, r in enumerate(G['verse'])}}); return s
