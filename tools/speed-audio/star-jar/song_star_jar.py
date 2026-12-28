"""STAR JAR, the song of the track of the same name. Uses the 0.3.0 arranger (../v030) as it is; writes only to campaign/speed/star-jar/song.
../v030/run.sh $PWD/song_star_jar.py [--draft] [--check] [--sheet]"""
import os, sys, json, time, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'v030'))
from songlib import *
from band30 import _read
OUT = Path('/home/you/ashfall/campaign/speed/star-jar/song')


@song
def star_jar():
    """Space punk. A motorik drummer, a guitar that twinkles, a chorus that climbs C, D, E, and a theremin for the star's own voice."""
    s = Song('star_jar', 'STAR JAR', 155, 64); K = s.kit(level=-16.3, room=1.5, snare=.8, t60=.62); b = s.part('bass', 'base', 'growl', -18.7, 0, 'bass', feel=.003); g = s.pair('fuzz', 'base', -22.0, 'fuzz', gain=.95)
    space = lambda s, y, t: y+echo(y, s.beat*.75, .42, .34)+verb(y, 'spring', 2.4, .45, 1, 240, 5200); tw = s.part('twinkle', 'base', 'green', -19.6, .10, 'clean', gain=1.5, seed=3, fx=space, feel=.003)
    A = 'E2! E2m E2m B2 - A2 E2m E2m | D3! - C#3n B2n D3 - B2 -'; A2 = 'E2! E2m E2m B2 - A2 E2m E2m | D3! - C#3n B2n F#2 G#2 A2 B2'
    Ab = 'E1n E1n E1n B1n - A1n E1n E1n | D2n D2n C#2n B1n D2n D2n B1n B1n'; Ab2 = 'E1n E1n E1n B1n - A1n E1n E1n | D2n D2n C#2n B1n F#1n G#1n A1n B1n'
    LO = {'E': 'E2', 'D': 'D2', 'A': 'A2', 'C': 'C3', 'B': 'B2', 'F#': 'F#2', 'C#': 'C#3', 'F': 'F2'}; BA = {'E': 'E1', 'D': 'D2', 'A': 'A1', 'C': 'C2', 'B': 'B1', 'F#': 'F#1', 'C#': 'C#2', 'F': 'F1'}; UP = {'E': 'E2', 'D': 'D3', 'A': 'A2', 'C': 'C3', 'B': 'B2'}
    TW = {'E': 'E4n B4n G#4n E5n B4n G#4n F#4n B4n', 'D': 'D4n A4n F#4n D5n A4n F#4n E4n A4n', 'A': 'A4n E5n C#5n A5n E5n C#5n B4n E5n'}
    VERSE, CH = ['E', 'E', 'D', 'D', 'A', 'A', 'E', 'E'], ['C', 'D', 'E', 'E', 'C', 'D', 'A', 'B']; MOT = {'kick': 'x.x...x.x.x...x.', 'snare': '....X.......X...', 'hat': 'x.h.x.h.x.h.x.h.'}
    def riff(bar, n, last=True):
        for k in range(n): e = last and k == n-1; g.riff(bar+2*k, A2 if e else A); b.riff(bar+2*k, Ab2 if e else Ab)
    def verse(bar, more=False):
        for k, r in enumerate(VERSE):
            q, o = BA[r], UP[r]; b.riff(bar+k, f'{q}n {q}n {q}n {o}n {q}n {q}n {o}n {q}n' if k != 7 else 'E1n E1n E1n E1n F#1n G#1n A1n B1n'); l = LO[r]
            g.riff(bar+k, f'{l}m {l}m {l} {l}m {l}m {l}m {l} .' if k % 4 != 3 else f'{l}m {l}m {l} {l}m {l}! - {l} .', vel=.88); tw.riff(bar+k, TW[r])
        beat(K, bar, MOT if not more else {**MOT, 'hat': 'x...x...x...x...', 'open': '..x...x...x...x.'}, 8); beat(K, bar+1, {'snare': '.......g..g.....'}); beat(K, bar+3, {'snare': '..........g..g.g'}); beat(K, bar+5, {'snare': '.......g..g.....'}); K.kit.hit(s.at(bar), 'crash', .9); K.kit.hit(s.at(bar+4), 'crash2', .7); fill(K, bar+7, 'S.SsTTFF')
    def pre(bar):
        for k, r in enumerate(['C#', 'A', 'F#', 'B']): l, q = LO[r], BA[r]; g.riff(bar+k, f'{l}m {l}m {l}m {l}m {l} {l}m {l}m {l}m' if k < 3 else f'{l}! . {l}! . {l} {l} {l} {l}'); b.riff(bar+k, ' '.join([q+'n']*8) if k < 3 else f'{q}n . {q}n . {q}n {q}n {q}n {q}n')
        tw.riff(bar, 'G#4n - C#5n - E5n - C#5n - | A4n - C#5n - E5n - A5n - | F#4n - A4n - C#5n - F#5n - | D#5n . F#5n . B5n~ - - -')
        beat(K, bar, {'rimshot': 'X...X...X...X...', 'kick': 'x.x.x.x.x.x.x.x.', 'floor': 'o.o.o.o.o.o.o.o.'}, 3); fill(K, bar+3, 'S...S...SSSSTTFF', 0)
    def chorus(bar):
        for k, r in enumerate(CH):
            l, q = LO[r], BA[r]; l = 'D3' if r == 'D' else l; g.riff(bar+k, f'{l}! - {l} {l} - {l} {l} -' if k not in (3, 7) else f'{l}! - {l} {l} - E2 G#2 B2' if k == 3 else f'{l}! - {l} {l} {l}! A2 G#2 F#2'); b.riff(bar+k, f'{q}n {q}n {q}n {q}n {q}n {q}n {q}n '+{0: 'C#2n', 1: 'D#2n', 2: 'E1n', 3: 'B1n', 4: 'C#2n', 5: 'B1n', 6: 'A#1n', 7: 'F#1n'}[k])
            tw.riff(bar+k, {'C': 'G4n - C5n - E5n - C5n -', 'D': 'A4n - D5n - F#5n - D5n -', 'E': 'B4n - E5n - G#5n - E5n -' if k == 2 else 'B5n - G#5n - E5n - B4n -', 'A': 'C#5n - E5n - A5n - E5n -', 'B': 'D#5n - F#5n - B5n~ - - -'}[r])
        beat(K, bar, {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'wash': 'x...x...x...x...', 'ride': '..h...h...h...h.'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+3, 'S.TF', 3); fill(K, bar+7, 'SsSsTtFf')
    # riff 8, verse 8, pre 4, chorus 8, riff 4, verse 8, pre 4, chorus 8, the cold 8, the way up 4
    riff(0, 4); beat(K, 0, {'kick': 'x..x..x.x..x..x.', 'snare': '....X.......X...', 'sizzle': 'x.h.x.h.x.h.x.h.'}, 8); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4)]; fill(K, 3, 'S.sS', 3); fill(K, 7, 'SSTTMMFF')
    verse(8); pre(16); chorus(20); riff(28, 2); beat(K, 28, {'kick': 'x..x..x.x..x..x.', 'snare': '....X.......X..g', 'open': 'x...x...x...x...'}, 4); K.kit.hit(s.at(28), 'crash2', 1); fill(K, 31, 'S.S.TTFF'); verse(32, True); pre(40); chorus(44)
    COLD = ['A', 'A', 'F', 'F', 'C', 'C', 'B', 'B']                              # half time, minor, ice on the strings
    for k, r in enumerate(COLD):
        l, q = {'A': 'A2w', 'F': 'F2M', 'C': 'C3M', 'B': 'B2'}[r], BA[r]; g.riff(52+k, f'{l}! - - - - - - -' if k % 2 == 0 else f'- - - - {l} - - -' if k < 6 else 'B2! - B2 - A2 - F#2 -', vel=.92) if k % 2 == 0 or k == 7 else None; b.riff(52+k, f'{q}n - - {q}n - - {q}n -' if k % 2 == 0 else f'{q}n - - {q}n {q}n - {q}n {q}n')
    tw.riff(52, 'A4n~ - - - C5n - E5n - | D5n - C5n - A4n~ - - - | F4n~ - - - A4n - C5n - | E5n - C5n - A4n~ - - - | G4n~ - - - C5n - E5n - | G5n~ - - - E5n - D5n - | D#5n~ - - - F#5n - - - | B5n~ - - - A5n - F#5n -')
    beat(K, 52, {'kick': 'x.....x...x.....', 'rimshot': '........X.......', 'bell': 'x...x...x...x...'}, 7); beat(K, 53, {'floor': '............x.x.'}); beat(K, 55, {'low': '..........x.x.xx'}); beat(K, 57, {'floor': '............x.x.'}); beat(K, 59, {'kick': 'x...x...x...x...', 'floor': 'x.x.x.x.x.x.x.x.', 'snare': '........o.o.xxXX'}); K.kit.hit(s.at(52), 'china', .9); K.kit.hit(s.at(56), 'crash2', .95)
    for k, r in enumerate(['E', 'F#', 'A', 'B']): l, q = LO[r], BA[r]; g.riff(60+k, ' '.join([l+'m']*8) if k < 3 else f'{l}! . {l}! . {l} {l} {l} {l}'); b.riff(60+k, ' '.join([q+'n']*8) if k < 3 else f'{q}n . {q}n . {q}n {q}n {q}n {q}n')
    tw.riff(60, 'E4n G#4n B4n E5n G#4n B4n E5n G#5n | F#4n A4n C#5n F#5n A4n C#5n F#5n A5n | A4n C#5n E5n A5n C#5n E5n A5n E5n | B4n . D#5n . F#5n - B5n -'); beat(K, 60, {'snare': 'o.o.o.o.o.o.o.o.', 'kick': 'x...x...x...x...'}); beat(K, 61, {'snare': 'x.x.x.x.x.x.x.x.', 'kick': 'x...x...x...x...'}); beat(K, 62, {'snare': 'xoxoxoxoxoxoxoxo', 'kick': 'x.x.x.x.x.x.x.x.', 'floor': 'x...x...x...x...'}); fill(K, 63, 'S...S...SSTTMMFF', 0); K.kit.hit(s.at(60), 'crash', .9)
    s.make('counter', 'base', -39, lambda s, n, t: tile(s, n, two(crackle(s.N, 'geiger', 22, .8))))                             # a counter ticking beside the jar
    # ---- lap 2: a second pair of guitars, hands, a gang
    d = s.pair('wall', 'drive', -23, 'crunch', w=.55, hp=160)
    for bar in (0, 2, 4, 6, 28, 30): d.riff(bar, 'E3! E3m E3m B3 - A3 E3m E3m | D4! - C#4n B3n D4 - B3 -')
    for bar in (8, 32):
        for k, r in enumerate(VERSE): d.riff(bar+k, '. . . . . . . .' if k % 2 == 0 else {'E': 'B4o - A4o - G#4o - E4o -', 'D': 'A4o - F#4o - E4o - D4o -', 'A': 'E4o - C#4o - E4o - A4o -'}[r] if k != 7 else 'E4o - F#4o - G#4o - B4o -')
    for bar in (16, 40): d.riff(bar, 'C#3w . . C#3w . . C#3w . | A3M . . A3M . . A3M . | F#3w . . F#3w . . F#3w . | B3M! . B3M! . B3M B3M B3M B3M')
    for bar in (20, 44):
        for k, r in enumerate(CH): d.riff(bar+k, ' '.join([{'E': 'E3M', 'D': 'D3M', 'A': 'A3M', 'C': 'C4M', 'B': 'B3M'}[r]]*8), vel=.9, down=False)
    d.riff(52, 'A3w! - - - - - - - | . . . . E4n - C4n - | F3M! - - - - - - - | . . . . C4n - A3n - | C4M! - - - - - - - | . . . . G4n - E4n - | B3! - - - - - - - | B3! B3 B3 B3 B3! B3 B3 B3'); d.riff(60, 'E3 E3 E3 E3 E3 E3 E3 E3 | F#3 F#3 F#3 F#3 F#3 F#3 F#3 F#3 | A3 A3 A3 A3 A3 A3 A3 A3 | B3! . B3! . B3! B3 B3 B3')
    def hands(s, n, t):
        ev = [(s.at(bar, q), clap_(900+bar*4+q)) for bar in [*range(0, 8), *range(20, 32), *range(44, 52)] for q in (1, 3)]+[(s.at(bar, q), shout('hey', bar*3+int(q), 10)*1.25) for bar, q in ((7, 3.5), (19, 0), (19, 1), (27, 3.5), (31, 3.5), (43, 0), (43, 1), (51, 3.5), (63, 0), (63, 1))]; y = place(n, ev, s); return y+verb(y, 'room', .55, .35, 3)
    s.make('hands', 'drive', -26, hands)
    # ---- last lap: the star sings. Theremin, a choir in the jar, a lead guitar underneath
    ld = s.part('lead', 'lead', 'black', -21.5, -.15, 'lead', seed=6, gain=1.1, fx=lambda s, y, t: y+echo(y, s.beat*.75, .35, .24)+verb(y, 'plate', 1.2, .18, 2)); ld.melodic = True
    for bar in (0, 4, 28): ld.riff(bar, 'E4n - . B4n^ - - A4n G#4n | A4n - F#4n - D4n~ - - - | E4n - . B4n^ - - D5n B4n | A4n - F#4n - B4n~ - - -')
    for bar in (8, 32): ld.riff(bar, '. . . . . . . . | . . . . B4n^ - G#4n E4n | F#4n~ - - - - - . . | . . . . A4n^ - F#4n D4n | E4n~ - - - - - . . | C#5n - E5n - A5n~ - - - | G#5n - E5n - B4n~ - - - | B4n - C#5n - E5n - F#5n -')
    for bar in (16, 40): ld.riff(bar, 'G#5n - - - E5n - - - | A5n - - - E5n - - - | F#5n - - - A5n - - - | B5n^ - - - - - - -')
    for bar in (20, 44): ld.riff(bar, 'E5n~ - - D5n - C5n E5n - | F#5n~ - - E5n - D5n F#5n - | G#5n~ - - - B5n - G#5n - | E5n~ - - - - - B4n D5n | E5n~ - - D5n - C5n G5n - | A5n~ - - G5n - F#5n D5n - | C#5n - E5n - A5n~ - - - | B5n~ - - A5n - F#5n D#5n -')
    ld.riff(60, 'E5n E5n E5n E5n G#5n G#5n B5n B5n | F#5n F#5n F#5n F#5n A5n A5n C#6n C#6n | E5n E5n A5n A5n C#6n - A5n - | B5n~! - - - - - - -')
    star = [(0, 0, 3, 79), (0, 3, 1, 76), (1, 0, 3, 81), (1, 3, 1, 78), (2, 0, 4, 83), (3, 0, 2, 80), (3, 2, 2, 83), (4, 0, 3, 84), (4, 3, 1, 79), (5, 0, 3, 86), (5, 3, 1, 81), (6, 0, 4, 85), (7, 0, 2, 87), (7, 2, 1.75, 83)]
    cold = [(52, 0, 3, 76), (52, 3, 1, 77), (53, 0, 4, 76), (54, 0, 3, 81), (54, 3, 1, 79), (55, 0, 4, 77), (56, 0, 3, 79), (56, 3, 1, 81), (57, 0, 4, 84), (58, 0, 4, 83), (59, 0, 2, 81), (59, 2, 2, 78), (60, 0, 8, 80), (62, 0, 4, 81), (63, 0, 3.75, 83)]
    s.make('star', 'lead', -21.8, lambda s, n, t: (lambda y: pan(y, .18)+verb(y, 'spring', 2.4, .5, 3, 250, 5000))(theremin(s, n, [(b0+a_, q, l, m) for b0 in (20, 44) for a_, q, l, m in star]+cold)))
    V = {'C': [55, 60, 64], 'D': [57, 62, 66], 'E': [56, 59, 64], 'A': [57, 61, 64], 'B': [54, 59, 63], 'Am': [57, 60, 64], 'F': [57, 60, 65]}
    def jar(s, n, t):
        ev = [(s.at(bar+k), choir(V[r], s.beat*4, 40+k)) for bar in (20, 44) for k, r in enumerate(CH)]+[(s.at(52+2*k), choir(V[r], s.beat*8, 60+k)*1.15) for k, r in enumerate(['Am', 'F', 'C', 'B'])]; y = place(n, ev, s); return y+verb(y, 'hall', 2.6, .65, 5)
    s.make('choir', 'lead', -25.5, jar)
    def organ(s, n, t):
        ev = [(s.at(52+2*k), pipes([m+12 for m in V[r]], s.beat*8, p)) for k, (r, p) in enumerate((('Am', 45), ('F', 41), ('C', 48), ('B', 47)))]+[(s.at(bar+k, q), combo([m+12 for m in V[r]], .14, k)) for bar in (20, 44) for k, r in enumerate(CH) for q in (.5, 1.5, 2.5, 3.5)]; y = place(n, ev, s); return y+verb(y, 'hall', 2.0, .3, 9)
    s.make('organ', 'lead', -25, organ, pan=-.25)
    s.chords = {**{b_: ('E', None) for b_ in (*range(0, 8), *range(28, 32))}, **{b_+k: r for b_ in (8, 32) for k, r in enumerate(VERSE)}, **{b_+k: r for b_ in (16, 40) for k, r in enumerate(['C#', 'A', 'F#', 'B'])}, **{b_+k: r for b_ in (20, 44) for k, r in enumerate(CH)}, **{52+k: r for k, r in enumerate(COLD)}, **{60+k: r for k, r in enumerate(['E', 'F#', 'A', 'B'])}}
    return s


def main():
    from songs30 import report
    mix = OUT/'cache/mix'; mix.mkdir(parents=True, exist_ok=True)
    if '--check' not in sys.argv:
        t = time.time(); s = SONGS['star_jar'](); bad = clashes(s); stems, info = render(s); print(f'== star_jar: {s.bars} bars, {s.L:.1f} s, {len(s.parts)} parts, {time.time()-t:.0f} s'); [print('  ', l) for l in report(s, stems)]
        print('   parts:', ', '.join(f'{k} {v[3]}s'+(f' SEAM {v[2]}%' if v[2] > 1 else '') for k, v in info.items())); print('   seam mismatch, last 100 ms:', ' '.join(f'{100*v:.2f}%' for v in SEAM[-3:])); print('   harmony:', '; '.join(bad[:12]) or 'no clashes'); np.savez(mix/'star_jar.npz', **stems); (mix/'star_jar.json').write_text(json.dumps(dict(bpm=s.bpm, bars=s.bars)))
        if '--draft' not in sys.argv:
            d = OUT/'star_jar'; d.mkdir(exist_ok=True)
            for k, x in stems.items(): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(QUALITY[k]), '-flags:a', '+bitexact', '-fflags', '+bitexact', str(d/(k+'.ogg'))], input=x.astype('<f4').tobytes(), check=True)
            (d/'song.json').write_text(json.dumps(dict(id=s.id, title=s.title, bpm=s.bpm, beatsPerBar=4, bars=s.bars, samples=s.N))+'\n'); print('   wrote', d)
    else:
        import songcheck; songcheck.LANE = OUT; sys.argv = [sys.argv[0], 'star_jar']+[a for a in sys.argv if a.startswith('--sheet') or a == '--noclap']; songcheck.main()
if __name__ == '__main__': main()
