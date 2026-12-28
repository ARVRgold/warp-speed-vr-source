"""TAKE IT BACK, the stolen song, 160 bpm, E, 96 bars (2:24), four stems that loop together, and an ending.
./music_run.sh song_take_it_back.py [song|end] [--dry]"""
from music_lib import *
S = 'take-it-back'; BPM = 160; STEMS = ['drums', 'bass', 'guitar', 'voice']
SECTIONS = [('intro', 0, 8), ('verse', 8, 16), ('chorus', 24, 16), ('riff', 40, 4), ('verse2', 44, 8), ('chorus2', 52, 8), ('bridge', 60, 8), ('build', 68, 8), ('last chorus', 76, 16), ('outro', 92, 4)]
G = {'E': 'E2', 'G': 'G2', 'A': 'A2', 'C': 'C3', 'D': 'D3', 'B': 'B2', 'C#': 'C#3'}; Bs = {'E': 'E1', 'G': 'G1', 'A': 'A1', 'C': 'C2', 'D': 'D2', 'B': 'B1', 'C#': 'C#2'}
V1 = ['E', 'E', 'G', 'A', 'E', 'E', 'C', 'D']; CH = ['G', 'D', 'E', 'T', 'G', 'D', 'A', 'B']; CH2 = ['G', 'D', 'E', 'T', 'C', 'D', 'B', 'B']; NEXT = dict(G='D2n', D='D#2n', E='E1n', A='A#1n', B='F#1n', C='C#2n')
HOOK = 'D5n - D5n E5n - D5n B4n - | A4n - - F#4n A4n - D5n - | E5n - - - - - D5n B4n | . . . . . . . . | D5n - D5n E5n - D5n B4n - | A4n - - D5n F#5n - E5n D5n | E5n - - - C#5n - A4n - | B4n - - - D#5n - F#5n -'
HOOK2 = 'D5n - D5n E5n - D5n B4n - | A4n - - F#4n A4n - D5n - | E5n - - - - - D5n B4n | . . . . . . . . | G5n - G5n E5n - D5n C5n - | F#5n - - D5n A4n - D5n - | F#5n - - - - - D#5n - | B5n - - - - . . .'


def mics(s, stem_vocal='voice'):
    K = s.kit(stem='drums', level=-16, room=2, snare=.8, t60=.62); b = s.part('bass', 'bass', 'growl', -18, 0, 'bass', feel=.003); g = s.pair('gtr', 'guitar', -20, 'hardcore'); w = s.pair('wide', 'guitar', -24, 'crunch', w=.5, hp=170, insts=('black', 'green')); l = s.part('lead', 'guitar', 'black', -21, .1, 'lead', seed=4, fx=chain_fx(dub(.75, .3, .2), springy(.15, 1.6))); l.melodic = True; return K, b, g, w, l


def voices(s, tib, heys, sung, holds):
    """tib: bars where the gang shouts TAKE IT BACK on 1, 2, 3 (with transposition); heys: (bar, beat, word); sung: (bar, riff text, semitones); holds: (bar, beats, chord)"""
    def v(s, n, t):
        ev = [(s.at(bar, q)-GANGPRE, gang(w, (k+q) % 4, .34 if w != 'back' else .62, 2+tr)*(1.6 if w == 'it' else 1.3)) for k, (bar, tr) in enumerate(tib) for q, w in enumerate(('take', 'it', 'back'))]
        ev += [(s.at(bar, q)-.012, shout(w, bar*7+int(q*2), 9, .42)*1.0) for bar, q, w in heys]; y = lay(n, ev, s); return y+verb(y, 'room', .6, .4, 3)
    s.make('gang', 'voice', -18, v)
    def c(s, n, t): y = lay(n, [(s.at(0, q), sing([m+tr], l_*s.beat, int(q*2)+tr)) for bar, tx, tr in sung for q, l_, m, a in notes(tx, bar)], s); return y+verb(y, 'plate', 1.3, .3, 2)+echo(y, s.beat*.75, .25, .15)
    if sung: s.make('hook', 'voice', -20.5, c)
    if holds: s.make('choir', 'voice', -25, lambda s, n, t: (lambda y: y+verb(y, 'hall', 2.6, .6, 5))(lay(n, [(s.at(bar), choir(ms, q*s.beat, bar)) for bar, q, ms in holds], s)))


@cue(S, name='song')
def song():
    s = Cue(BPM, 96, -12.6, stems=STEMS); s.share = dict(bass=-3.5, guitar=-1.0, voice=-3.5); K, b, g, w, l = mics(s)
    def riff(bar, n, tr=0, last=None):
        t = ' | '.join(([R1, R2, R1, R4]*2)[:n]); g.riff(bar, t, tr=tr); b.riff(bar, low(t), tr=tr); w.riff(bar, shift(t, 1), tr=tr)
    def verse(bar, seq):
        for k, r in enumerate(seq):
            c, q = G[r], Bs[r]; m8 = k % 8
            if m8 in (1, 5): g.riff(bar+k, 'E2m E2m G2 E2m A2! - G2 .'); b.riff(bar+k, 'E1n E1n G1n E1n A1n - G1n E1n')
            else: g.riff(bar+k, f'{c}! {c}m {c}m {c}m {c}m {c}m {c} {c}m'); b.riff(bar+k, f'{q}n {q}n {q}n {q}n {q}n {q}n {q}n {q}n')
    def chorus(bar, seq, tr=0):
        for k, r in enumerate(seq):
            if r == 'T': g.riff(bar+k, R2, tr=tr); b.riff(bar+k, low(R2), tr=tr); w.riff(bar+k, shift(R2, 1), tr=tr); continue
            c, q = G[r], Bs[r]; end = k == len(seq)-1; g.riff(bar+k, f'{c}! - {c} {c} - {c} {c} {c}' if not end else f'{c}! . {c}! . {c}! {c} {c} {c}', tr=tr); b.riff(bar+k, ' '.join([q+'n']*7+[NEXT[r]]), tr=tr); w.riff(bar+k, ' '.join([shift(c, 1, 'M')]*8), tr=tr, vel=.85, down=False)
        BT = {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'ride': '..h...h...h...h.'}; beat(K, bar, BT, len(seq)); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in range(0, len(seq), 2)]
        for k, r in enumerate(seq):
            if r == 'T': [K.kit.hit(s.at(bar+k, q), 'crash2' if q == 1 else 'crash', 1) for q in (0, 1, 2)]; K.kit.hit(s.at(bar+k, 1), 'rimshot', 1.05); fill(K, bar+k, 'S.TF', 3)
        fill(K, bar+len(seq)-1, 'SsSsTtFf')
    # ---- the way through
    riff(0, 8); beat(K, 0, {'floor': 'x..x..x.x..x..x.', 'kick': 'x.......x.......', 'snare': '....x.......x...'}, 4); fill(K, 3, 'S.SSTTFF'); beat(K, 4, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 4); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4)]; fill(K, 7, 'SSTTMMFF')
    verse(8, V1+V1); beat(K, 8, {'kick': 'x.....x.x.x.....', 'snare': '....X.......X...', 'hat': 'x.h.x.h.x.h.x.h.'}, 16); beat(K, 9, {'snare': '.......g..g.....'}); beat(K, 13, {'snare': '.......g..g..g..'}); beat(K, 16, {'open': '..x...x...x...x.'}, 8); K.kit.hit(s.at(8), 'crash', .9); K.kit.hit(s.at(16), 'crash2', .9); fill(K, 11, 'S.sS', 3); fill(K, 15, 'SsTTFFSS'); fill(K, 23, 'SSSSTTTTMMFFSSSS', 0)
    chorus(24, CH+CH2); riff(40, 4); beat(K, 40, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'sizzle': 'x...x...x...x...'}, 4); K.kit.hit(s.at(40), 'crash', 1); fill(K, 43, 'S.S.TTFF')
    verse(44, V1); beat(K, 44, {'kick': 'x..x..x...x...x.', 'snare': '..X...X...X...X.', 'hatl': 'x.x.x.x.x.x.x.x.'}, 8); K.kit.hit(s.at(44), 'crash2', 1); fill(K, 51, 'SSSSTTTTMMFFSSSS', 0); chorus(52, CH)
    # ---- bridge: the song remembers being buried
    b.riff(60, low(R1)+' | G1n! - A1n - E1n~! - - - | C2n! - - C2n - - B1n - | A1n! - - A1n - - B1n - | '+low(R1)+' | G1n! - A1n - E1n~! - - - | C2n! - - C2n - - D2n - | B1n! - - B1n - B1n D#2n F#2n'); beat(K, 60, {'kick': 'x.....x.........', 'stick': '........x.......', 'hat': 'h...h...h...h...'}, 4); beat(K, 64, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'bell': 'x...x...x...x...'}, 4); beat(K, 63, {'floor': '..........x.x.xx'}); fill(K, 67, 'TTMMFFLL'); K.kit.hit(s.at(60), 'china', .9); K.kit.hit(s.at(64), 'crash2', .9)
    sh = s.part('shiver', 'guitar', 'green', -22.5, -.35, 'crunch', gain=.8, hp=130, fx=chain_fx(tremolo(BPM/60*3, .75), springy(.35, 2))); sh.riff(62, 'C3M - - - - - - - | A2w - - - B2 - - - | E3w - - - - - - - | - - - - - - - - | C3M - - - - - - - | B2M - - - - - - - '); l.riff(64, 'E4n - B4n - D5n^ - B4n - | G4n - A4n - E4n~ - - - | G4n - C5n - E5n^ - D5n - | D#5n~ - - - F#5n - - -')
    for k, r in enumerate(['E', 'G', 'A', 'B', 'C', 'D']): c, q = G[r], Bs[r]; g.riff(68+k, ' '.join([c+'m']*8) if k < 4 else ' '.join([c]*8), vel=.62+.075*k); b.riff(68+k, ' '.join([q+'n']*8), vel=.7+.05*k); w.riff(68+k, '. . . . . . . .' if k < 4 else ' '.join([shift(c, 1, 'M')]*8), vel=.8)
    beat(K, 68, {'floor': 'g.g.o.g.g.g.o.g.', 'kick': 'x...x...x...x...'}, 2); beat(K, 70, {'floor': 'o.g.h.g.o.g.h.g.', 'snare': '....x.......x...', 'kick': 'x...x...x...x...'}, 2); beat(K, 72, {'snare': 'x.x.x.x.x.x.x.x.', 'floor': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...'}); beat(K, 73, {'snare': 'xxxxxxxxXXXXXXXX', 'kick': 'x.x.x.x.x.x.x.x.'})
    for bar in (74, 75):      # silence and eight throats; the second time the band hits under each word
        for x, tx in () if bar == 74 else ((g, 'B2! . B2! . B2! . . .'), (w, 'B3! . B3! . B3! . . .'), (b, 'B1n! . B1n! . B1n! . . .')): x.riff(bar, tx, gate=.5)
        for q in (0, 1, 2): K.kit.hit(s.at(bar, q), 'kick', 1.1); [K.kit.hit(s.at(bar, q), d, 1.05) for d in ('rimshot', 'stack') if bar == 75]
    fill(K, 75, 'SSTTFF', 2.5)
    chorus(76, CH+CH2, 2); beat(K, 76, {'low': 'x.......x.......'}, 15); l.riff(76, shift(HOOK, 0), tr=2); l.riff(84, 'B5n - B5n A5n - G5n D5n - | F#5n - - A5n D5n - F#5n - | G5n - E5n - B4n - D5n E5n | . . . . . . . . | G5n E5n C5n E5n G5n E5n C5n G4n | F#5n D5n A4n D5n F#5n A5n D5n F#5n | B5n^ - - - A5n - F#5n - | D#5n - F#5n - B5n^ - - -', tr=2)
    riff(92, 4); beat(K, 92, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...', 'floor': '..............x.'}, 4); K.kit.hit(s.at(92), 'crash', 1.1); K.kit.hit(s.at(94), 'crash2', 1); fill(K, 95, 'SSSSTTTTMMFFSSFF', 0)
    l.riff(4, 'B4n! - . B4n D5n - B4n A4n | . . . . E5n^ - - - | B4n! - . B4n D5n - E5n D5n | G5n! - A5n - B5n^ - - -'); l.riff(24, shift(HOOK, 0), vel=.8); l.riff(40, 'E5n! - G5n E5n D5n - B4n - | . . . . B5n^ - - - | E5n! - G5n E5n D5n E5n G5n A5n | B5n! - A5n - G5n - D5n -'); l.riff(52, HOOK, vel=.85); l.riff(92, 'B4n! - . B4n D5n - B4n A4n | . . . . E5n^ - - - | B4n! - . B4n D5n - E5n D5n | G5n! - A5n - B5n^ - - -')
    voices(s, [(k, 0) for k in (5, 27, 35, 55, 74, 75, 93)]+[(k, 2) for k in (79, 87)], [(k, q, 'hey') for k in (3, 7, 43) for q in (3, 3.5)]+[(k, 3, 'oi') for k in (11, 15, 19, 23, 47, 51)]+[(k, q, 'hey') for k in (17, 21, 45, 49) for q in (1, 3)]+[(39, 2, 'hey'), (39, 3, 'hey'), (59, 2, 'go')]+[(k, q, 'hey') for k in (70, 71) for q in (1, 3)]+[(k, q, 'hey') for k in (72, 73) for q in (0, 1, 2, 3)]+[(95, q, 'hey') for q in (0, 1, 2, 3)],
           [(24, HOOK, 0), (32, HOOK2, 0), (52, HOOK, 0), (76, HOOK, 2), (84, HOOK2, 2), (8, '. . . . . . . . | . . . . B4n - A4n G4n | . . . . . . . . | A4n - - - E4n - - - | . . . . . . . . | . . . . B4n - A4n G4n | E5n - - - C5n - - - | D5n - - - F#4n - A4n -', 0), (16, '. . . . . . . . | . . . . B4n - A4n G4n | . . . . . . . . | A4n - - - E4n - - - | . . . . . . . . | . . . . D5n - B4n A4n | E5n - - - C5n - - - | D5n - - - - - . .', 0)],
           [(64, 8, [52, 59, 64, 67]), (66, 4, [55, 60, 64]), (67, 4, [54, 59, 63]), (68, 4, [52, 59, 64]), (69, 4, [55, 59, 62]), (70, 4, [57, 61, 64]), (71, 4, [59, 63, 66]), (72, 4, [60, 64, 67]), (73, 4, [62, 66, 69])]+[(76+k, 4, [m+2 for m in ms]) for k, ms in enumerate([[55, 59, 62], [57, 62, 66], [56, 59, 64], [56, 59, 64], [55, 59, 62], [57, 62, 66], [57, 61, 64], [59, 63, 66]]*2)])
    s.chords = {**{k: 'E' for k in (4, 5, 6, 92, 93, 94)}, **{24+k: r for k, r in enumerate(CH) if r != 'T'}, **{52+k: r for k, r in enumerate(CH) if r != 'T'}}; return s


@cue(S, name='end')
def end():
    """The last four bars there will ever be: the riff, the words, one chord until the amps die."""
    s = Cue(BPM, 4, -12.6, stems=STEMS, loop=False, tail=5.5); s.ring = 5.2; s.share = dict(bass=-3.5, guitar=-1.0, voice=-2.5); K, b, g, w, l = mics(s); H = ' | - - - - - - - -'*5
    T = R1+' | '+R4+' | '+R1+' | G2! . A2 . E2! - - -'; g.riff(0, T+H); b.riff(0, low(T)+H); w.riff(0, shift(T, 1)+H); l.riff(0, 'E5n! . E5n G5n . E5n D5n . | G5n! - A5n - B5n^ - - - | E5n! . E5n G5n . E5n D5n . | G5n! . A5n . E5n^! - - -'+H)
    beat(K, 0, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, 3); fill(K, 2, 'SSTTMMFF'); [K.kit.hit(s.at(k), 'crash', 1.1) for k in (0, 2)]
    for q in (0, 1, 2): [K.kit.hit(s.at(3, q), d, 1.1) for d in ('kick', 'rimshot', 'crash' if q % 2 else 'crash2')]
    [K.kit.hit(s.at(3, 2), d, 1.1) for d in ('floor', 'low', 'china', 'wash')]; voices(s, [(1, 0), (3, 0)], [(0, 1, 'hey'), (0, 3, 'hey'), (2, 1, 'hey'), (2, 3, 'hey')], [], [(3, 14, [64, 68, 71])]); return s


if __name__ == '__main__':
    speech(); from concurrent.futures import ProcessPoolExecutor
    d = OUT/S; dry = '--dry' in sys.argv; a = [x for x in sys.argv[1:] if x[0] != '-'] or ['song', 'end']; MIX.mkdir(parents=True, exist_ok=True); print(' '*61+' '.join(f'{v:>5s}' for v in '20-60 -120 -250 -500 -1k -2k -4k -8k -16k'.split()))
    if not dry: d.mkdir(parents=True, exist_ok=True); meta(d, True)
    n = {}
    for k in a:
        X, rep, s = render_cue(f'{S}/{k}', jobs=4); print('\n'.join(rep), flush=True); np.savez(MIX/f'{S}__{k}.npz', **{q: (np.clip(x, -1, 1)*32767).astype(np.int16) for q, x in X.items()}); n[k] = s
        if not dry:
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor(4) as ex: list(ex.map(lambda i: (ogg(d/(i[0]+'.ogg'), i[1], 3.5), meta(d/(i[0]+'.ogg'))), (X if k == 'song' else {'end': sum(X.values())}).items()))
    if not dry:
        sec = 240/BPM; J = dict(bpm=BPM, beatsPerBar=4, title='TAKE IT BACK', stems=STEMS, cues={**{q: dict(file=q, bars=96, loop=True, gain=1.0) for q in STEMS}, 'end': dict(file='end', bars=4, loop=False, gain=1.0, seconds=round(4*sec+5.5, 3))}, sections=[dict(name=a_, bar=b_, bars=c_, seconds=b_*sec) for a_, b_, c_ in SECTIONS], shouts=[5, 27, 35, 55, 74, 75, 79, 87, 93]); (d/'music.json').write_text(json.dumps(J, indent=1)+'\n'); meta(d/'music.json')
