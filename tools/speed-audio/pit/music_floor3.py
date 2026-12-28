"""Floor 3, DEAD AIR, 128 bpm, D minor: machines playing punk. No guitar and no voice until boss3, where it climbs to E, the key of the stolen song.
./music_run.sh music_floor3.py [cue ...] [--dry]"""
from music_lib import *
S = 'dead-air'; BPM = 128; TR = -2
ORDER = 'quiet crawl crawl2 fight1 fight2 arena mini boss1 boss2 boss3 dance clock showroom clear sting pickup down win start'.split()
def C(bars, lufs, **k): s = Cue(BPM, bars, lufs, **k); s.duck = 8; s.tilt = -1.5; return s
def hits(p, bar, grid, vel=1.0):
    for n, bs in grid.items():
        for b in bs: p.kit.hit(p.song.at(bar, b), n, vel)
def mach(s, stem='base', level=-15.8, **k): return s.perc('machine' if stem == 'base' else 'more', stem, level, **{**dict(drive=1.7, room=-14, t60=.35, feel=.0002), **k})
def drummer(s, level=-19.5, **k): return s.kit(level=level, feel=.0008, **{**dict(room=-2, t60=.4), **k})
def bass(s, nts, level=-17.8, name='bass', stem='base', **k):
    """It carries the riff here, so it has to be heard on a headset: growl at 700 Hz to 2 kHz, the bottom comes from its own quiet track."""
    mid = lambda y: y if name == 'sub' else eq(y, ('ls', 140, -3), ('pk', 850, 7, .7), ('pk', 1900, 5, .8), ('hs', 6000, -4))
    return s.make(name, stem, level if name != 'sub' else level-2, lambda s, n, t: mid(seqbass(s, n, nts, **k)))
def rb(bar, text, tr=TR, vel=1.0): return notes(low(text), bar, .5, tr, vel)
def noise(s, steps, level=-26, stem='base', name='hiss', **k): return s.make(name, stem, level, lambda s, n, t: noiseseq(s, n, steps, name, **k))
def choirbox(s, score, level, stem='base', name='robots', wet=.35, pan=0.0):
    """score: [(bar, beat, beats, notes, vowels)]"""
    return s.make(name, stem, level, lambda s, n, t: (lambda y: y+verb(y, 'hall', 1.8, wet, 5))(lay(n, [(s.at(b, q), robot(ms, v, l*s.beat, i)) for i, (b, q, l, ms, v) in enumerate(score)], s)), pan)
def orgn(s, score, level, stem='base', name='organ', pan=.25, gain=1.6, **k): return organ(s, name, stem, level, [(b, t, .5, tr) for b, t, tr in score], pan, gain, vib=0.0, slap=.9, **k)
Dm, Bb, Gm, A_, F_, C_, Em, G_ = [50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 58, 62], [45, 52, 57, 61], [41, 53, 57, 60], [48, 55, 60, 64], [52, 59, 64, 67], [43, 55, 59, 62]
FOUR = {'ikick': 'X...X...X...X...', 'ihat': '..x...x...x...x.'}


@cue(S)
def quiet():
    """A server room at night. A relay clicks the rhythm of the riff; nobody told it to."""
    s = C(8, -25); s.tilt = -1; j = mach(s, level=-24, room=-6, t60=1.6, rk='hall', drive=1)
    for k in (0, 4): beat(j, k, {'relay': 'x...o.o...o.o...'}); beat(j, k+1, {'relay': 'o...o...x.......'})
    hits(j, 2, {'steam': [2]}, .5); hits(j, 5, {'steam': [0]}, .35); hits(j, 6, {'press': [0]}, .3); s.make('fans', 'base', -39, lambda s, n, t: hum(s, n, 'fans', 58, 1)); choirbox(s, [(2, 0, 8, [38, 45], 'uou'), (6, 0, 7, [39, 45], 'uu')], -29, wet=1.2)
    bass(s, [(0, 1.5, 38, .1), (16, 1.5, 38, .1), (26, 3, 41, .1), (30, 1.5, 38, .1)], -27, cut=(90, 500), dec=.5, drive=1.5); return s


@cue(S)
def crawl():
    """The riff as a work instruction: distorted bass, a hammer on two and four, sequenced hiss, an organ that answers with one finger."""
    s = C(16, -17); j = mach(s, level=-18); K = drummer(s, -24); N_ = rb(0, RIFF)+rb(4, RIFF)+rb(12, RIFF); [N_.extend(seq16(8+k, r, 'R..r..r.R.r...l.' if k != 3 else 'R..r..r.B.b...l.')) for k, r in enumerate(['Bb1', 'C2', 'D2', 'D2'])]; bass(s, N_, -17.6, cut=(220, 2200), dec=.16)
    beat(j, 0, {'ikick': 'x.......x.......', 'relay': '..x...x...x...x.', 'isnare': '....h.......h...'}, 16); beat(j, 4, {'ikick': '......o.........', 'zap': '..............o.'}, 12); beat(K, 4, {'hat': 'x.o.x.o.x.o.x.o.'}, 12); hits(j, 7, {'press': [2]}, .7); hits(j, 15, {'press': [0, 1, 2]}, .7); [hits(j, k, {'steam': [3]}, .6) for k in (3, 11)]
    noise(s, '3..5..3.7..5..3. 3..5..3.2..8....', -28); orgn(s, [(5, '. . . . . . D4n D4n', 0), (7, '. . . . . . F4n D4n', 0), (8, 'D4M . . . . . . . | E4M . . . . . . . | F4M . . . . . F4M . | F4k! - . . . . . . '.replace('D4M', 'Bb3M').replace('E4M', 'C4M').replace('F4M', 'D4w').replace('F4k', 'D4k'), 0), (13, '. . . . . . D5n . | . . . . . . . . | F4n! . G4n . A4n! - . .', 0)], -23); return s


@cue(S)
def crawl2():
    """Glass corridor: broken beat, a bass that breathes sixteenths, a choir with no lungs moving through D, B flat, G and A."""
    s = C(16, -17.2); j = mach(s, level=-18.2); K = drummer(s, -21.5); P = ['D2', 'D2', 'Bb1', 'Bb1', 'G1', 'G1', 'A1', 'A1']; N_ = []
    for q in (0, 8): [N_.extend(seq16(q+k, r, 'r.rr.rR.r.rr.rO.' if k % 2 == 0 else 'r.rr.rR.r.sr.fO.')) for k, r in enumerate(P)]
    bass(s, N_, -18, cut=(160, 1700), dec=.09, res=2.8); beat(j, 0, {'ikick': 'x.........x.....', 'relay': 'x.xx.xx.x.xx.xx.', 'steam': '..............o.'}, 16); beat(K, 0, {'rimshot': '............h...', 'snare': '....h..g.g......', 'hat': 'x.x.xxx.x.x.x.xx'}, 16); beat(j, 8, {'isnare': '....h.......h...', 'zap': '.......o......o.'}, 8)
    ch = [Dm, Dm, Bb, Bb, Gm, Gm, A_, A_]; choirbox(s, [(2*k, 0, 7.5, ch[(2*k) % 8], 'ao' if k % 2 else 'oa') for k in range(8)], -22); orgn(s, [(8, 'D4n . D4n D5n . C5n A4n . | F4n . G4n . D4n - - . | . . . . . . . . | . . . . F4n G4n A4n -', 0), (12, 'D4n . D4n D5n . C5n A4n . | F4n . G4n . D4n - - . | A4n - - C#5n - - E5n - | G5n - E5n - C#5n - A4n -', 0)], -24.5, pan=-.35); noise(s, '....6......4....', -29, tau=.12); return s


@cue(S)
def fight1():
    """Four on the floor and an iron snare. The bass has the riff, then sixteenths; the press comes down in the middle eight."""
    s = C(16, -13, hot=True); j = mach(s); K = drummer(s); N_ = rb(0, RIFF)+rb(12, RIFF); [N_.extend(seq16(4+k, r, p)) for k, (r, p) in enumerate([('D2', 'RrorRrrsRrorTtuu'), ('D2', 'RrorRrrsRrorBbll'), ('D2', 'RrorRrrsRrorTtuu'), ('Bb1', 'RrrrRrrrO.O.S.F.')])]; [N_.extend(seq16(8+k, r, 'R-----r.R-..r.r.')) for k, r in enumerate(['Bb1', 'C2', 'G1', 'A1'])]
    bass(s, N_, -16.8, cut=(300, 3400), dec=.13, drive=4, kind='fuzz', gain=1.0); bass(s, N_, -20.5, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5)
    beat(j, 0, {**FOUR, 'isnare': '....X.......X...'}, 8); beat(j, 8, {'press': 'X...............', 'ikick': 'X.....x.........', 'isnare': '........X.......', 'relay': 'x.x.x.x.x.x.x.x.'}, 4); beat(j, 12, {**FOUR, 'isnare': '....X.......X...', 'zap': '...x......x.....'}, 4); beat(j, 3, {'isnare': '............X.xx'}); beat(j, 7, {'isnare': '........X.X.XXXX'}); beat(j, 11, {'isnare': 'x...x...x.x.xxxx'}); beat(j, 15, {'press': 'X...X...X.......', 'isnare': '............xXXX'}); beat(K, 0, {'open': '..x...x...x...x.', 'rimshot': '....x.......x...'}, 8); beat(K, 12, {'open': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 4); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4, 8, 12)]; fill(K, 11, 'SSTTFF', 2.5)
    noise(s, '5.3.7.3.5.3.8.33', -25.5); orgn(s, [(1, '. . . . D4w! . D4w . ', 0), (3, 'F4M! . G4M . A4M! - C5M -', 0), (4, 'D4w! . . D4w . . D4w . | . . . . . . . . | D4w! . . D4w . . D4w . | Bb4M! . Bb4M . A4M! - - -', 0), (13, 'F4M! . G4M . D4w! - - .', 0), (15, 'F4M! . G4M . A4M! - C5M -', 0)], -20.5)
    p = mach(s, 'hot', -19); beat(p, 0, {'ihat': 'xxxxxxxxxxxxxxxx', 'anvil': 'x..x..x...x..x..', 'clap': '....x.......x...'}, 8); beat(p, 8, {'taiko': 'x..x..x...x..x..', 'clap': 'x...x...x...x...'}, 4); beat(p, 12, {'ihat': 'xxxxxxxxxxxxxxxx', 'anvil': 'x.x.x.x.x.x.x.x.', 'clap': 'x...x...x...x...'}, 4)
    orgn(s, [(0, 'D5n . D5n D6n . C6n A5n . | F5n! . G5n . D5n! - - - | D5n . D5n D6n . C6n A5n . | F5n! . G5n . A5n! - C6n -', 0), (4, 'D5n F5n D5n C5n D5n - A5n G5n | F5n D5n C5n D5n Eb5n - C5n - | D5n F5n D5n C5n D5n - A5n G5n | F5n - D5n - Bb4n - D5n -', 0), (12, 'D5w! . D5w D5w . C5M A4w . | F4M! . G4M . D5w! - - - | D5w! . D5w D5w . C5M A4w . | F4M! . G4M . A4M! - C5M -', 0)], -19, 'hot', 'lead', -.2, 2.2, amp_='fuzz'); choirbox(s, [(8, 0, 4, Bb, 'oa'), (9, 0, 4, C_, 'ao'), (10, 0, 4, Gm, 'oa'), (11, 0, 4, A_, 'ae')], -20, 'hot'); return s


@cue(S)
def fight2():
    """The assembly line slips: broken beat, bass and organ throw the riff at each other one bar at a time, G minor pushing up to A."""
    s = C(16, -13, hot=True); j = mach(s); K = drummer(s, -18.2, room=1); N_ = []
    for q in (0, 4): N_ += rb(q, R1)+rb(q+2, R1)+seq16(q+1, 'D2', 'R..R..R...r.r.r.')+seq16(q+3, 'D2', 'R..R..B...b.t.l.')
    for k, r in enumerate(['G1', 'G1', 'A1', 'Bb1']): N_ += seq16(8+k, r, 'RrRr.rRrRr.rOrSr')
    N_ += rb(12, R1, 3)+rb(13, R2, 3)+rb(14, R1, 5)+rb(15, 'E2! . E2 . E2! E2 F2 G2', 5)
    bass(s, N_, -16.8, cut=(300, 3000), dec=.12, drive=4, kind='bass', gain=1.6, pw=.3); bass(s, N_, -21, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5)
    BR = {'ikick': 'X.....x...X..x..', 'isnare': '....X.......X...', 'relay': 'x.x.x.x.x.x.x.x.'}; beat(j, 0, BR, 8); beat(j, 8, {**FOUR, 'isnare': '..x...x...x...x.', 'zap': 'x...x...x...x...'}, 4); beat(j, 12, BR, 4); beat(K, 0, {'snare': '.......h.h.....h', 'hat': 'xxoxxxoxxxoxxxox'}, 8); beat(K, 8, {'kick': 'x...x...x...x...', 'snare': 'o.o.o.o.x.x.xxxx'}, 4); beat(K, 12, {'open': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 4); [K.kit.hit(s.at(k), 'stack' if k % 2 else 'crash2', 1) for k in (0, 1, 3, 4, 5, 7, 8, 12, 14)]; fill(K, 7, 'SSTTMMFF'); fill(K, 11, 'SSSSSSSS'); hits(j, 15, {'press': [0, 1, 2]}); beat(j, 7, {'isnare': '........x.x.xxXX'})
    orgn(s, [(q+k, t, 0) for q in (0, 4) for k, t in ((1, 'D4w! . D4w D5w . C5w A4w .'), (3, 'F4M! . G4M . Ab4M! - - -'))]+[(8, 'G4w! . . G4w . . G4w . | G4w! . . G4w . . G4w . | A4M! . . A4M . . A4M . | Bb4M! . . Bb4M . Bb4M B4M C5M', 0)], -19.8); noise(s, '8..3..8..3..8.3.', -26, tau=.07)
    p = mach(s, 'hot', -19); beat(p, 0, {'clap': '....x.......x..x', 'anvil': 'x..x..x..x..x.x.', 'ihat': 'x.xxx.xxx.xxx.xx'}, 16); beat(p, 8, {'taiko': 'x...x...x...x.x.'}, 4); orgn(s, [(0, 'D5n A5n D6n A5n F5n A5n D6n A5n | D5w! . . D5w . . D5w . | D5n A5n D6n A5n F5n A5n D6n A5n | Ab5n! - G5n F5n D5n - C5n -', 0), (4, 'D5n A5n D6n A5n F5n A5n D6n A5n | D5w! . . D5w . . D5w . | D5n A5n D6n A5n F5n A5n D6n A5n | Ab5n! - G5n F5n D5n - C5n -', 0), (8, 'D5n G5n Bb5n G5n D6n Bb5n G5n D5n | D5n G5n Bb5n G5n D6n Bb5n G5n D5n | E5n A5n C#6n A5n E6n C#6n A5n E5n | F5n Bb5n D6n Bb5n F6n - E6n -', 0), (12, 'G5n . G5n G6n . F6n D6n . | Bb5n! . C6n . G5n! - - - | A5n . A5n A6n . G6n E6n . | A5n! . A5n . A5n! A5n Bb5n C6n', 0)], -19, 'hot', 'lead', -.2, 2.0, amp_='lead'); return s


@cue(S)
def arena():
    """The mixing desk: faders up, faders down. Riff, a strip-down that climbs by filter, a half-time flood of robots, and all channels in F."""
    s = C(32, -12.7, hot=True); j = mach(s, level=-15.6); K = drummer(s, -18.8, room=2); N_ = rb(0, RIFF)+rb(4, RIFF); [N_.extend([(b, l, m, .15+.1*k) for b, l, m, a in seq16(8+k, r, 'rrorrrsrrrorttuu' if k % 2 == 0 else 'rrorrrsrrrorbbll')]) for k, r in enumerate(['D2']*4+['F1', 'F1', 'G1', 'A1'])]; [N_.extend(seq16(16+k, r, 'R-------..R-r-..' if k % 2 == 0 else 'R-----r-R---f---')) for k, r in enumerate(['D2', 'D2', 'Bb1', 'Bb1', 'F1', 'F1', 'C2', 'A1'])]; N_ += rb(24, RIFF, 1)+rb(28, RIFF, 1)
    bass(s, N_, -16.6, cut=(260, 3800), dec=.14, drive=4, kind='fuzz'); bass(s, N_, -20.5, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5); BIG = {**FOUR, 'isnare': '....X.......X...', 'zap': '......x.......x.'}
    beat(j, 0, BIG, 8); beat(j, 8, {'ikick': 'X...X...X...X...'}, 7); beat(j, 10, {'relay': 'x.x.x.x.x.x.x.x.'}, 6); beat(j, 12, {'isnare': '....x.......x...', 'ihat': '..x...x...x...x.'}, 3); beat(j, 15, {'isnare': 'x.x.x.x.xxxxXXXX', 'ikick': 'X...X...........'}); beat(j, 16, {'press': 'X...............', 'ikick': 'X.....x...x.....', 'isnare': '........X.......', 'steam': '............x...', 'anvil': 'x...x...x...x...'}, 7); beat(j, 23, {'isnare': 'x...x...x.x.XXXX', 'ikick': 'X...X...X...X...', 'press': 'X.......X.......'}); beat(j, 24, BIG, 8); beat(j, 31, {'press': 'X...X...X.......', 'isnare': '............XXXX'})
    beat(K, 0, {'open': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 8); beat(K, 12, {'hat': 'xoxoxoxoxoxoxoxo'}, 3); beat(K, 16, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'wash': 'x.......x.......'}, 7); beat(K, 24, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 8); [K.kit.hit(s.at(k), 'crash' if k % 4 else 'crash2', 1) for k in (0, 4, 16, 18, 20, 22, 24, 26, 28, 30)]; fill(K, 7, 'SSTTMMFF'); fill(K, 15, 'SSSSTTTTMMFFSSSS', 0); fill(K, 23, 'SSSSTTTTMMFFSSSS', 0); fill(K, 27, 'SSTTFF', 2.5)
    noise(s, '5.3.7.3.5.3.8.33', -26, bars=set(range(0, 8)) | set(range(24, 32))); noise(s, '1.1.2.2.3.3.4.4.5.5.6.6.7.7.8.8.', -26.5, name='rise', bars=set(range(8, 16))); FL = [Dm, Bb, F_, A_]; choirbox(s, [(16, 0, 7.6, Dm, 'oao'), (18, 0, 7.6, Bb, 'aoa'), (20, 0, 7.6, F_, 'oae'), (22, 0, 4, C_, 'ea'), (23, 0, 3.6, A_, 'ai')], -20.5)
    orgn(s, [(1, 'F4M! . G4M . D4w! . D4w .', 0), (3, 'F4M! . G4M . A4M! - C5M -', 0), (5, 'F4M! . G4M . D4w! . D4w .', 0), (7, 'F4M! . G4M . A4M! . A4M A4M', 0), (24, 'F4w! . . F4w . . F4w . | Ab4M! . Bb4M . F4w! - - . | F4w! . . F4w . . F4w . | Ab4M! . Bb4M . C5M! - Eb5M -', 0), (28, 'F4w! . . F4w . . F4w . | Ab4M! . Bb4M . F4w! - - . | F4w! . . F4w . . F4w . | Ab4M! . Bb4M . C5M! - . .', 0)], -20.5)
    p = mach(s, 'hot', -18.8); beat(p, 0, {'ihat': 'xxxxxxxxxxxxxxxx', 'anvil': 'x..x..x...x..x..', 'clap': '....x.......x...'}, 8); beat(p, 8, {'taiko': 'x..x..x...x..x..', 'clap': '....x.......x...'}, 8); beat(p, 16, {'taiko': 'x..x..x...x.x.x.', 'clap': 'x...x...x...x...'}, 8); beat(p, 24, {'ihat': 'xxxxxxxxxxxxxxxx', 'anvil': 'x..x..x...x..x..', 'clap': 'x...x...x...x...'}, 8)
    orgn(s, [(0, 'D5n . D5n D6n . C6n A5n . | F5n! . G5n . D5n! - - - | A5n D6n A5n F5n A5n D6n A5n F5n | F5n! . G5n . A5n! - C6n -', 0), (4, 'D6n A5n F5n A5n D6n A5n F5n A5n | C6n A5n F5n A5n D6n - - - | D6n A5n F5n A5n D6n A5n F5n A5n | F5n! . G5n . A5n! - C6n -', 0), (8, 'D5n - - - - - - - | F5n - - - - - - - | A5n - - - - - - - | C6n - - - Bb5n - A5n - | F5n - - - - - - - | Ab5n - - - - - - - | Bb5n - - - - - - - | C#6n - - - E6n - - -', 0), (16, 'D5n - - - A5n - - - | F5n - E5n - D5n - - - | F5n - - - Bb5n - - - | A5n - F5n - D5n - - - | C5n - - - F5n - - - | A5n - G5n - F5n - - - | E5n - - - G5n - - - | A5n - C#6n - E6n - - -', 0), (24, 'F5n . F5n F6n . Eb6n C6n . | Ab5n! . Bb5n . F5n! - - - | F5n . F5n F6n . Eb6n C6n . | Ab5n! . Bb5n . C6n! - Eb6n -', 0), (28, 'F6n C6n Ab5n C6n F6n C6n Ab5n C6n | Eb6n C6n Ab5n C6n F6n - - - | F6n C6n Ab5n C6n F6n C6n Ab5n C6n | Ab5n! . Bb5n . C6n! - . .', 0)], -19, 'hot', 'lead', -.2, 2.2, amp_='fuzz'); return s


@cue(S)
def mini():
    """Cease and Desist: two lawyers, left and right. One argues low, one argues high, a bar each; from bar nine they shout the same clause together."""
    s = C(16, -13.2, hot=True); j = mach(s); K = drummer(s); LOW = []; HI = []
    for q in (0, 4): LOW += seq16(q, 'D2', 'R.R.r.R.B...r...')+seq16(q+2, 'D2', 'R.R.r.R.T.B.r...'); HI += [(q+1, 'D4k! . D4k . D4n D4k! - . ', 0), (q+3, 'D4k! . D4k . Eb4k F4n D4k! .', 0)]
    LOW += rb(8, RIFF)+rb(12, RIFF, 1); HI += [(8, shift(RIFF, 2, 'd'), TR), (12, shift(RIFF, 2, 'd'), 1)]; bass(s, LOW, -16.4, cut=(300, 2600), dec=.18, drive=4, kind='fuzz').pan = -.35; bass(s, LOW, -20.5, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5); orgn(s, HI, -18.4, pan=.45, gain=2.0)
    beat(j, 0, {'ikick': 'X...X...X...X...', 'press': 'X...............', 'isnare': '....X.......X...'}, 8); [beat(j, k, {'anvil': 'x.x.x.x.x...x...'}) for k in (1, 3, 5, 7)]; [beat(j, k, {'steam': '............x...', 'relay': 'x.x.x.x.x.x.x.x.'}) for k in (0, 2, 4, 6)]; beat(j, 8, {**FOUR, 'isnare': '....X.......X...', 'anvil': '..x...x...x...x.'}, 8); beat(K, 8, {'open': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 8); beat(K, 0, {'hat': 'x.x.x.x.x.x.x.x.'}, 8); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 8, 12)]; fill(K, 7, 'SSTTMMFF'); beat(j, 11, {'isnare': '........x.x.xxXX'}); fill(K, 15, 'SSTTFF', 2.5)
    p = mach(s, 'hot', -19); beat(p, 0, {'ihat': 'x.xxx.xxx.xxx.xx', 'clap': 'x...x...x...x...', 'taiko': 'x..x..x...x..x..'}, 16); choirbox(s, [(k, 2, 2, [m+12 for m in (Dm if k % 4 else A_)][:3], 'ae') for k in range(0, 8, 2)]+[(8, 0, 7.5, Dm, 'oa'), (10, 0, 7.5, Dm, 'ae'), (12, 0, 7.5, F_, 'oa'), (14, 0, 7.5, F_, 'ae')], -20.5, 'hot'); noise(s, '3.5.7.5.3.5.7.9.', -23, 'hot', 'shred'); return s


@cue(S)
def boss1():
    """MISTER HUSH takes pieces out. Every phrase loses its end; ticks and breath are left in the holes."""
    s = C(16, -14, hot=True); j = mach(s, level=-16.4, room=-10, t60=.8); K = drummer(s, -21); N_ = []
    for q, tr in ((0, TR), (8, TR+1)): N_ += rb(q, 'E2! . E2 E3 . . . .', tr)+rb(q+2, 'G2! . A2 . . . . .', tr)+rb(q+4, 'E2! . E2 E3 . D3 B2 .', tr)+rb(q+5, 'G2! . A2 . . . . .', tr)+rb(q+6, 'E2! E2 E2 E2 E2 E2 E2 E2', tr)+rb(q+7, 'E2! . . . . . . .', tr)
    bass(s, N_, -16.6, cut=(260, 2800), dec=.18, drive=4, kind='fuzz'); bass(s, N_, -20.5, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5)
    for q in (0, 8):
        beat(j, q, {'ikick': 'X...X...........', 'isnare': '....X...........', 'press': 'X...............'}); beat(j, q+1, {'tick': 'x...x...x...x...'}); beat(j, q+2, {'ikick': 'X...X...........', 'isnare': '....X...........', 'press': 'X...............'}); beat(j, q+3, {'tick': 'x...x...x...x...', 'steam': '........o.......'}); beat(j, q+4, {'ikick': 'X...X...X...X...', 'isnare': '....X.......X...', 'relay': 'x.x.x.x.x.x.x.x.'}); beat(j, q+5, {'ikick': 'X...X...........', 'isnare': '....X...........', 'tick': '........x...x...'}); beat(j, q+6, {'ikick': 'X.X.X.X.X.X.X.X.', 'isnare': 'x.x.x.x.xxxxXXXX'}); beat(j, q+7, {'press': 'X...............', 'tick': '....x...x...x...'})
    [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4, 7, 8, 12, 15)]; beat(K, 4, {'open': 'x...x...x...x...'}); beat(K, 12, {'open': 'x...x...x...x...'}); choirbox(s, [(k, 0, 3.8, ms, 'uu') for k, ms in ((1, [50, 51]), (3, [50, 56]), (9, [51, 52]), (11, [51, 57]), (15, [51, 57]))]+[(7, 1, 3, [50, 56], 'uo')], -23, wet=1.0)
    p = mach(s, 'hot', -19); [beat(p, q+k, {'clap': 'x...x...........', 'anvil': 'x..x..x.........', 'ihat': 'xxxxxxxx........'}) for q in (0, 8) for k in (0, 2)]; [beat(p, q+k, {'clap': 'x...x...x...x...', 'anvil': 'x..x..x...x..x..', 'ihat': 'xxxxxxxxxxxxxxxx'}) for q in (0, 8) for k in (4, 6)]; orgn(s, [(q+k, t, d) for q, d in ((0, 0), (8, 1)) for k, t in ((0, 'D5k! . D5k D5k . . . .'), (2, 'F4M! . G4M . . . . .'), (4, 'D5n . D5n D6n . C6n A5n . | F5n! . G5n . . . . . | D5k D5k D5k D5k Eb5k Eb5k E5k E5k | F5k! . . . . . . .'))], -19, 'hot', 'lead', .2, 2.2, amp_='fuzz'); return s


@cue(S)
def boss2():
    """Two amps are awake: nothing stops any more. F minor, the bass runs, the robots start to sound angry."""
    s = C(16, -12.9, hot=True); j = mach(s, level=-15.6); K = drummer(s, -18.6, room=1); N_ = rb(0, RIFF, 1)+rb(12, RIFF, 1); [N_.extend(seq16(4+k, r, p)) for k, (r, p) in enumerate([('F1', 'RrorRrsrRrorTtuu'), ('F1', 'RrorRrsrRrorBbll'), ('Db2', 'RrorRrsrRrorFfoo'), ('C2', 'RrrrRrrrRrRrRrRr')])]; [N_.extend(seq16(8+k, r, 'RrRr.rRrRr.rOrSr')) for k, r in enumerate(['Bb1', 'B1', 'C2', 'Db2'])]
    bass(s, N_, -16.6, cut=(320, 3800), dec=.13, drive=4, kind='fuzz'); bass(s, N_, -20.5, 'sub', cut=(120, 700), dec=.2, drive=1.5, sub=1.0, res=.5); beat(j, 0, {**FOUR, 'isnare': '....X.......X...', 'zap': '...x..x....x..x.'}, 8); beat(j, 8, {'ikick': 'X.X.X.X.X.X.X.X.', 'isnare': 'X...X...X...X...', 'press': 'X...............'}, 4); beat(j, 12, {**FOUR, 'isnare': '....X.......X...', 'press': 'X.......X.......'}, 4); beat(j, 7, {'isnare': '........X.X.XXXX'}); beat(j, 11, {'isnare': 'xxxxxxxxXXXXXXXX'}); beat(K, 0, {'open': 'x...x...x...x...', 'rimshot': '....x.......x...'}, 8); beat(K, 8, {'floor': 'x.xxx.xxx.xxx.xx'}, 4); beat(K, 12, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 4); [K.kit.hit(s.at(k), 'crash2', 1) for k in (0, 4, 8, 12, 14)]; fill(K, 15, 'SSTTMMFF')
    choirbox(s, [(4, 0, 4, [53, 60, 65, 68], 'ae'), (5, 0, 4, [53, 60, 65, 68], 'ea'), (6, 0, 4, [49, 56, 61, 65], 'ao'), (7, 0, 4, [48, 55, 60, 64], 'oa')]+[(8+k, 0, 4, [m+k for m in [46, 53, 58, 62]], 'ae') for k in range(4)], -21); noise(s, '5.8.5.3.5.8.5.99', -25.5)
    p = mach(s, 'hot', -19); beat(p, 0, {'ihat': 'xxxxxxxxxxxxxxxx', 'clap': 'x...x...x...x...', 'anvil': 'x..x..x...x..x..'}, 16); orgn(s, [(0, 'F5n . F5n F6n . Eb6n C6n . | Ab5n! . Bb5n . F5n! - - - | F5n . F5n F6n . Eb6n C6n . | Ab5n! . Bb5n . C6n! - Eb6n -', 0), (4, 'F5n C6n F6n C6n Ab5n C6n F6n C6n | F5n C6n F6n C6n Gb5n - Eb5n - | F5n Ab5n Db6n Ab5n F5n Ab5n Db6n Ab5n | E5n G5n C6n G5n E6n - C6n -', 0), (8, 'F5n Bb5n D6n Bb5n F5n Bb5n D6n Bb5n | F#5n B5n D#6n B5n F#5n B5n D#6n B5n | G5n C6n E6n C6n G5n C6n E6n C6n | Ab5n Db6n F6n Db6n Ab5n Db6n E6n G6n', 0), (12, 'F5w! . F5w F5w . Eb5M C5w . | Ab4M! . Bb4M . F5w! - - - | F5w! . F5w F5w . Eb5M C5w . | Ab4M! . Bb4M . C5M! - Eb5M -', 0)], -19, 'hot', 'lead', -.2, 2.2, amp_='fuzz'); return s


@cue(S)
def boss3():
    """The guitar tears through the wall and the gang is behind it. E minor, where the riff belongs, over the machines, which now work for you."""
    s = C(16, -12.4, hot=True); j = mach(s, level=-16.4); K = drummer(s, -16.4, room=2, t60=.6); g = s.pair('gtr', 'base', -19.6, 'hardcore'); CH = 'G2! G2 G2 G2 - G2 G2 G2 | D3! D3 D3 D3 - D3 D3 D3 | E2! E2 E2 E2 - E2 G2 A2 | '+R2; CH2 = 'G2! G2 G2 G2 - G2 G2 G2 | D3! D3 D3 D3 - D3 D3 D3 | C3! C3 C3 C3 - C3 C3 C3 | B2! . B2! . B2! . B2 B2'
    T = RIFF+' | '+RIFF+' | '+CH+' | '+CH2; g.riff(0, T); b = s.part('gbass', 'base', 'growl', -18.4, 0, 'bass', feel=.002); b.riff(0, low(T)); bass(s, rb(0, RIFF, 0)+rb(4, RIFF, 0)+[x for k, r in enumerate(['G1', 'D2', 'E1', 'E1', 'G1', 'D2', 'C2', 'B1']) for x in seq16(8+k, r, 'RrorRrsrRrorRrsr' if k != 7 else 'R...R...R...RrRr')], -20, 'seq', cut=(300, 3600), dec=.12, drive=4, kind='fuzz')
    w = s.pair('wide', 'base', -24, 'crunch', w=.5, hp=170, insts=('black', 'green')); w.riff(4, shift(RIFF, 1)); w.riff(8, 'G3M G3M G3M G3M G3M G3M G3M G3M | D4M D4M D4M D4M D4M D4M D4M D4M | E3w E3w E3w E3w E3w E3w E3w E3w | '+shift(R2, 1)+' | G3M G3M G3M G3M G3M G3M G3M G3M | D4M D4M D4M D4M D4M D4M D4M D4M | C4M C4M C4M C4M C4M C4M C4M C4M | B3M! . B3M! . B3M! . B3M B3M')
    beat(j, 0, {**FOUR, 'isnare': '....X.......X...', 'press': 'X...............'}, 15); beat(K, 0, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 8); beat(K, 8, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...'}, 7); hits(K, 15, {'kick': [0, 1, 2], 'rimshot': [0, 1, 2], 'crash2': [0, 1, 2]}); [K.kit.hit(s.at(k), 'crash' if k % 4 else 'crash2', 1.05) for k in range(0, 15, 2)]; [fill(K, k, 'SSTTMMFF') for k in (3, 7)]; fill(K, 11, 'S.TF', 3); fill(K, 15, 'SSTTFF', 2.5)
    def crowd(s, n, t):
        ev = [(s.at(bar, q)-GANGPRE, gang(w_, (bar+q) % 4, .36 if w_ != 'back' else .62, 2)*(1.6 if w_ == 'it' else 1.3)) for bar in (1, 5, 11) for q, w_ in enumerate(('take', 'it', 'back'))]+[(s.at(bar, q)-.012, shout('hey', bar*7+int(q*2), 9, .42)) for bar in (3, 7) for q in (3, 3.5)]+[(s.at(15, q)-.012, shout('hey', 90+q, 9, .42)) for q in (0, 1, 2)]; y = lay(n, ev, s); return y+verb(y, 'room', .6, .4, 3)
    s.make('gang', 'base', -21, crowd); H = 'D5n - D5n E5n - D5n B4n - | A4n - - F#4n A4n - D5n - | E5n - - - - - D5n B4n | . . . . . . . . | D5n - D5n E5n - D5n B4n - | A4n - - D5n F#5n - E5n D5n | E5n - - - G5n - E5n - | F#5n - - - D#5n - B4n -'
    s.make('hook', 'hot', -19.5, lambda s, n, t: (lambda y: y+verb(y, 'plate', 1.3, .3, 2))(lay(n, [(s.at(0, q), sing([m], l*s.beat, int(q*2))) for q, l, m, a in notes(H, 8)], s))); l = s.part('lead', 'hot', 'black', -19.5, .1, 'lead', seed=4, fx=dub(.75, .3, .2)); l.melodic = True; l.riff(0, 'B4n! - . B4n D5n - B4n A4n | . . . . E5n^ - - - | B4n! - . B4n D5n - E5n D5n | G5n! - A5n - B5n^ - - - | E5n! - G5n E5n D5n - B4n - | . . . . B5n^ - - - | E5n! - G5n E5n D5n E5n G5n A5n | B5n! - A5n - G5n - D5n -'); l.riff(8, H, vel=.85)
    p = mach(s, 'hot', -20); beat(p, 0, {'ihat': 'xxxxxxxxxxxxxxxx', 'clap': 'x...x...x...x...', 'anvil': 'x..x..x...x..x..'}, 15); s.chords = {**{k: 'E' for k in (0, 1, 2, 4, 5, 6, 10)}, 8: 'G', 9: 'D', 12: 'G', 13: 'D', 14: 'C', 15: 'B'}; return s


@cue(S)
def dance():
    """BOY BANNED. The riff after a haircut: major key, perfect timing, four on the floor, and of course the key change."""
    s = C(16, -14); s.tilt = 1; j = s.perc('machine', level=-17.5, drive=1.2, room=-16, t60=.3, feel=0.0); TUNE = 'E4n - E4n E5n - C#5n B4n - | A4n - B4n - E4n - - - | E4n - E4n E5n - C#5n B4n - | A4n - B4n - C#5n - B4n - | E4n - E4n E5n - C#5n B4n - | A4n - B4n - E4n - G#4n - | F#4n - F#4n F#5n - E5n C#5n - | B4n - C#5n - B4n - - -'; CHD = [[52, 59, 64, 68], [57, 61, 64, 69], [49, 56, 61, 64], [47, 54, 59, 63]]; RT = ['E1', 'A1', 'C#2', 'B1']
    beat(j, 0, {'ikick': 'X...X...X...X...', 'clap': '....X.......X...', 'ihat': 'o.x.o.x.o.x.o.x.', 'iopen': '..x...x...x...x.', 'relay': 'x..x..x...x.x...'}, 16); beat(j, 7, {'clap': '........x.x.xxxx'}); beat(j, 15, {'clap': '....x...x.x.xxxx'}); hits(j, 7, {'steam': [3]}); N_ = []; saw = []; vox = []
    for h, tr in ((0, 0), (8, 2)):
        for k in range(8):
            c = [m+tr for m in CHD[k % 4 if k < 6 else (1, 3)[k-6]]]; r = midi(RT[k % 4 if k < 6 else (1, 3)[k-6]])+tr; N_ += [((h+k)*4+i*.5, .4, r+(12 if i % 2 else 0), .9 if i % 2 else .5) for i in range(8)]; saw += [(h+k, q, .4, c) for q in (.5, 1.5, 2.25, 3.5)]
        vox += [(q, l, m+tr) for q, l, m, a in notes(TUNE, h)]
    bass(s, N_, -18.5, cut=(200, 2200), dec=.12, drive=2.5, res=1.2); s.make('stabs', 'base', -20, lambda s, n, t: lay(n, [(s.at(b, q), supersaw([m+12 for m in c], l*s.beat, seed=int(b*4+q))) for b, q, l, c in saw], s)); s.make('boys', 'base', -18, lambda s, n, t: (lambda y: chorus(y, whole(.6, s), 2)*.6+y*.5+verb(y, 'plate', 1.1, .3, 2))(lay(n, [(s.at(0, q), robot([m, m-5 if i % 3 else m-4, m+12], 'oa' if l > .6 else 'a', l*s.beat*.92, i, .03)) for i, (q, l, m) in enumerate(vox)], s)))
    s.make('tune', 'base', -20.5, lambda s, n, t: echo(z := lay(n, [(s.at(0, q), supersaw([m+12], l*s.beat*.9, .05, 6000, i)) for i, (q, l, m) in enumerate(vox)], s), s.beat*.75, .3, .2)+z); return s


@cue(S)
def clock():
    """The metronome hall. Tick, tock, dead on every beat, nothing late; the band only dares to play in between."""
    s = C(16, -16); j = s.perc('clock', level=-17, drive=1.2, room=-6, t60=1.1, rk='hall', feel=0.0); m = mach(s, 'base', -19.5); m.name = 'works'
    for k in range(16): [j.kit.hit(s.at(k, q), 'tick' if q % 2 == 0 else 'tock', 1.1, 0.0 if q == 0 else (-.35 if q % 2 else .35), tight=True) for q in range(4)]; j.kit.hit(s.at(k, 0), 'pot', .8, 0.0, tight=True)
    beat(m, 0, {'relay': '..x...x...x...x.', 'ikick': '..x.......x.....'}, 16); beat(m, 4, {'zap': '......x.......x.', 'steam': '..............o.'}, 12); beat(m, 8, {'anvil': '..x..x....x..x..', 'taiko': '..x...x...x...x.'}, 8); N_ = []
    for k, r in enumerate(['D2', 'D2', 'Bb1', 'A1', 'D2', 'D2', 'F1', 'A1']*2): N_ += seq16(k, r, '..R...R...R.r.R.' if k < 8 else '..Rr..Rr..Rr.rRo')
    bass(s, N_, -17.8, cut=(220, 2400), dec=.12, drive=3.5, kind='fuzz'); orgn(s, [(4, '. D4w . D4w . D4w . D4w | . D4w . D4w . D4w . C4M | . F4M . F4M . F4M . F4M | . A3M . A3M . A3M . C#4M', 0), (8, '. D5n . D6n . C6n . A5n | . F5n . G5n . D5n . . | . D5n . D6n . C6n . Bb5n | . A5n . E5n . C#5n . A4n', 0), (12, '. D5n . D6n . C6n . A5n | . F5n . G5n . D5n . . | . F5n . A5n . C6n . F6n | . E6n . C#6n . A5n . G5n', 0)], -21.5, pan=-.25); choirbox(s, [(8, 0, 8, [38, 50, 57], 'uo'), (10, 0, 4, [46, 53], 'ou'), (11, 0, 4, [45, 52], 'uo'), (12, 0, 8, [38, 50, 57], 'ou'), (14, 0, 4, [41, 53], 'uo'), (15, 0, 4, [45, 52, 61], 'oa')], -24, wet=.7); return s


@cue(S)
def showroom():
    """Two notes and somebody breathing. Do not look away."""
    s = C(8, -25); s.tilt = -2; s.duck = 0; choirbox(s, [(0, 0, 7, [50], 'uou'), (4, 0, 7, [51], 'uou')], -24, wet=1.4)
    def breath(s, n, t):
        r = rng('breath'); ev = []
        for bar, up_ in ((2, 1), (3, 0), (6, 1), (7, 0)): d = 1.7*(1 if up_ else 1.05); q = tv(d); y = sum(g*sig.sosfilt(biquad('bp', f*(1.12 if up_ else 1), 0, 2.2), r.normal(size=len(q))) for f, g in ((620, 1), (1500, .7), (2900, .35))); e = np.sin(np.pi*np.clip(q/d, 0, 1)**(1.6 if up_ else .6))**1.5; ev.append((s.at(bar, .3), pan((y/y.std()*e*.2).astype(F), .25 if up_ else -.1)))
        y = lay(n, ev, s); return y+verb(y, 'room', .8, .3, 3)
    s.make('breath', 'base', -28, breath); j = mach(s, level=-32, room=-4, t60=1.8, rk='hall', drive=1); hits(j, 3, {'relay': [3]}, .8); hits(j, 7, {'relay': [2.5]}, .6); return s


def oneshot(bars, lufs, tail, ring): s = C(bars, lufs, loop=False, tail=tail); s.ring = ring; return s
HOLD = ' | - - - - - - - -'
def longbass(s, nts, level=-18): bass(s, nts, level, cut=(250, 2600), dec=.5, drive=4, kind='fuzz')
@cue(S)
def clear():
    """Three stamps and the machine powers down."""
    s = oneshot(2, -14, 2.0, 2.2); j = mach(s, level=-16, room=-7, t60=.8); K = drummer(s, -19, room=1); longbass(s, [(0, .9, 41, 1), (1, .9, 43, 1), (2, 11, 38, 1)]); orgn(s, [(0, 'F4M! . G4M . D4w! - - -'+HOLD*4, 0)], -19); hits(j, 0, {'press': [0, 1, 2], 'ikick': [0, 1, 2], 'isnare': [0, 1, 2]}); hits(K, 0, {'crash': [0, 2], 'crash2': [1]}); hits(j, 1, {'steam': [0, 2], 'relay': [1, 1.5, 1.75, 2.75]}, .7)
    s.make('off', 'base', -23, lambda s, n, t: lay(n, [(s.at(0, 3), (lambda q: (np.sin(TAU*np.cumsum(620*np.exp(-q/.75)+30)/SR)*np.exp(-q/1.3)*np.minimum(1, q/.05)*.4+.1*np.sin(TAU*np.cumsum(1240*np.exp(-q/.75)+60)/SR)*np.exp(-q/1.0)).astype(F))(tv(2.4)))], s)); return s


@cue(S)
def sting():
    s = oneshot(1, -13.5, 1.5, .75); j = mach(s, level=-16, room=-6, t60=.9); K = drummer(s, -19, room=2); longbass(s, [(0, .9, 38, 1), (1, 9, 39, 1)]); orgn(s, [(0, 'D5t! - Eb5t! - - - - -'+HOLD*4, 0)], -19, amp_='fuzz'); choirbox(s, [(0, 1, 3, [50, 51, 56, 57], 'ai')], -20); hits(j, 0, {'press': [0, 1], 'isnare': [0, 1], 'steam': [1]}); hits(K, 0, {'china': [1], 'stack': [0]}); return s


@cue(S)
def pickup():
    s = oneshot(1, -14, 1.7, .9); j = mach(s, level=-16.5, room=-9); K = drummer(s, -20); longbass(s, [(0, .4, 43, 1), (.5, .4, 45, 1), (1.5, 9, 38, 1)]); orgn(s, [(0, 'G4M! A4M . D5M! - - - -'+HOLD*4, 0)], -18.5); hits(j, 0, {'ikick': [0, .5, 1.5], 'isnare': [0, .5, 1.5], 'press': [1.5], 'zap': [2.5, 2.75, 3]}); hits(K, 0, {'crash': [1.5]}); return s


@cue(S)
def down():
    s = oneshot(1, -16, 1.8, .9); s.duck = 0; j = mach(s, level=-17, room=-6, t60=.9); bass(s, [(0, .4, 44, 1), (.5, .4, 43, 1), (1, .4, 41, 1), (1.5, 9, 38, .8)], -17.5, cut=(200, 2000), dec=.6, drive=4, kind='fuzz'); choirbox(s, [(0, 1.5, 6, [50, 53, 56], 'aou')], -21, wet=.7); hits(j, 0, {'isnare': [0], 'press': [1.5], 'steam': [1.5]}); [j.kit.hit(s.at(0, 2+q), 'tick' if k % 2 else 'tock', .9*.9**k) for k, q in enumerate(np.cumsum([0, .4, .45, .52, .6, .7, .85]))]; return s


@cue(S)
def start():
    s = oneshot(2, -14.5, .5, 3.5); j = mach(s, level=-16); beat(j, 0, {'tick': 'x...x...x...x...', 'ikick': 'x...x...x...x...'}); beat(j, 1, {'ikick': 'x...x...x.x.xxxx', 'isnare': '........x.x.xxXX', 'steam': '........x.......'}); bass(s, rb(0, '. . . . . . E2 E2', TR)+seq16(1, 'D2', 'r.r.r.r.rrrrRRTL'), -18, cut=(200, 3000), dec=.12, drive=4, kind='fuzz'); noise(s, '1.2.3.4.5.6.7.8.', -24, tau=.09); return s


@cue(S)
def win():
    """Everything they cut away, back in one room: eight bars of the real song at the machines' tempo, and the words."""
    s = oneshot(8, -12.6, 4.0, 14.2); j = mach(s, level=-19); K = s.kit(level=-15.6, room=2.5, t60=.7, feel=.002); g = s.pair('gtr', 'base', -20, 'hardcore'); b = s.part('gbass', 'base', 'growl', -17.8, 0, 'bass'); w = s.pair('wide', 'base', -24, 'crunch', w=.5, hp=170, insts=('black', 'green')); l = s.part('lead', 'base', 'black', -21, .1, 'lead', seed=4, fx=dub(.75, .3, .2))
    T = 'G2! - G2 G2 - G2 G2 G2 | D3! - D3 D3 - D3 D3 D3 | E2! - E2 E2 - E2 G2 A2 | '+R2+' | C3! - C3 C3 - C3 C3 C3 | D3! - D3 D3 - D3 D3 D3 | '+R1+' | G2! . A2 . E2! - - -'+HOLD*3; g.riff(0, T); b.riff(0, low(T)); w.riff(0, shift(T, 1)); beat(K, 0, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...'}, 7); [K.kit.hit(s.at(k), 'crash' if k % 4 else 'crash2', 1.05) for k in (0, 2, 4, 6)]; fill(K, 3, 'S.TF', 3); fill(K, 6, 'SSTTMMFF'); beat(j, 0, FOUR, 7); hits(j, 7, {'press': [0, 1, 2]})
    for q in (0, 1, 2): [K.kit.hit(s.at(7, q), d, 1.1) for d in ('kick', 'rimshot', 'crash' if q % 2 else 'crash2')]
    K.kit.hit(s.at(7, 2), 'low', 1); H = 'D5n - D5n E5n - D5n B4n - | A4n - - F#4n A4n - D5n - | E5n - - - - - D5n B4n | . . . . . . . . | E5n - E5n G5n - E5n C5n - | F#5n - - D5n A4n - D5n - | E5n - - - G5n - E5n -'; l.riff(0, H+' | G4o! . A4o . E5n! - - -'+HOLD*3)
    def v(s, n, t):
        ev = [(s.at(0, q), sing([m], l_*s.beat, int(q*2))*.8) for q, l_, m, a in notes(H)]+[(s.at(bar, q)-GANGPRE, gang(w_, (bar+q) % 4, .36 if w_ != 'back' else .62, 2)*(1.8 if w_ == 'it' else 1.5)) for bar in (3, 7) for q, w_ in enumerate(('take', 'it', 'back'))]; y = lay(n, ev, s); return y+verb(y, 'plate', 1.3, .3, 2)
    s.make('voice', 'base', -19.5, v); return s


if __name__ == '__main__': main(S, BPM, 'DEAD AIR', ORDER)
