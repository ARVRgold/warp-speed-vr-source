"""WINDFALL, the song of the track of the same name. Uses the 0.3.0 arranger (../v030) as it is; writes only to campaign/speed/record4/windfall/song.
../v030/run.sh $PWD/song_windfall.py [--draft] [--check] [--sheet] [--noclap]"""
import os, sys, json, time, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'v030'))
from songlib import *
import scipy.signal as sig
OUT = Path('/home/you/ashfall/campaign/speed/record4/windfall/song'); T3 = 1/3                # three steps to the beat: everything gallops


# ------------------------------------------------------------------ three instruments nobody ordered
def panpipe(m, d, v=1.0, seed=0, flutter=0.0, fall=0.0):
    """One stopped pipe: odd harmonics, breath round the note, a spit of air at the front."""
    r = rng(f'pan{seed}{m}'); t = tv(d+.05); c = -.7*np.exp(-t/.016)+.16*np.sin(TAU*5.1*t+r.uniform(0, 6))*np.clip((t-.14)/.2, 0, 1)-fall*np.clip((t-d*.55)/(d*.45), 0, 1)**2; ph = TAU*np.cumsum(hz(m+c))/SR; f = hz(m)
    y = np.sin(ph+.25*np.sin(ph))+.06*np.sin(2*ph)+.30*np.sin(3*ph+.4)*(.6+.6*np.exp(-t/.05))+.10*np.sin(5*ph+1)*(.5+np.exp(-t/.03)); w = r.normal(size=len(t))
    b = sum(g*sig.sosfilt(sig.butter(1, [f*k*.80, min(f*k*1.22, 20000)], 'bandpass', fs=SR, output='sos'), w) for k, g in ((1, 1.6), (3, 1.0), (5, .6))); ch = sig.sosfilt(sig.butter(2, [1200, 7500], 'bandpass', fs=SR, output='sos'), w)*np.exp(-t/.017)
    e = np.minimum(1, t/.010)*(.80+.35*np.exp(-t/.07))*np.clip((d+.05-t)/.045, 0, 1); q = 1-flutter*(.5+.5*np.sin(TAU*27*t)); return ((y*.55+b*.30)*e*q*v+ch*.42*v).astype(F)


def blow(s, n, lines, seed=0, step=T3, fuzz=.72, gain=.8, legato=.94, flutter=0.0):
    """lines: [(bar, text)], tokens as in the riffs, one note each. The whole breath goes through one pedal, so notes smear into each other."""
    ev = []
    for bar, text in lines:
        k = [q for q in text.split() if q != '|']; assert all(len(b.split())*step == 4 for b in text.split('|')), (bar, text); i = 0
        while i < len(k):
            j = i+1
            while j < len(k) and k[j] == '-': j += 1
            if k[i] not in '.-':
                x = re.match(r'([A-G][#b]?\d)(.*)', k[i]); d = (j-i)*step*s.beat*legato; ev.append((s.at(bar, i*step), panpipe(midi(x[1]), d, 1.1 if '!' in x[2] else .9, 1000*seed+bar*48+i, .8 if '%' in x[2] else flutter, 5 if 'v' in x[2] else 0)))
            i = j
    x = place(n, ev, s).mean(1).astype(F); g = eq(amp(x*gain, 'fuzz', 1.0, 30+seed), ('hp', 230), ('hp', 180), ('lp', 7000)); c = eq(x, ('hp', 250), ('pk', 2600, 4, .7)); return (fuzz*g/(np.sqrt((g**2).mean())+1e-9)+(1-fuzz)*c/(np.sqrt((c**2).mean())+1e-9)).astype(F)*.1


def rub(d, seed, up_=False):
    """Thimbles across a washboard: a dozen ridges, each a tick of thin tin."""
    r = rng(f'rub{seed}'); n = int((d+.06)*SR); y = np.zeros(n); k = int(r.integers(10, 14)); u = np.arange(k)/k; at_ = (u**(1.25 if up_ else .85))*d
    for i, a in enumerate(at_):
        for f, q, g in ((1950, .0035, 1), (3150, .0028, .9), (4700, .002, .8), (7100, .0014, .5)):
            m = int(.02*SR); t = np.arange(m)/SR; j = int((a+r.uniform(0, .0012))*SR); z = np.sin(TAU*f*r.uniform(.96, 1.04)*t)*np.exp(-t/q)*g*r.uniform(.6, 1)*(.5+.5*math.sin(math.pi*(i+.7)/k)); y[j:j+m] += z[:max(0, min(m, n-j))]
    return eq(y.astype(F), ('hp', 900), ('pk', 2400, 3, 1))


def washboard(s, n, bars, line='X.xx.xX.xx.x'):
    ev = []
    for b in bars:
        for i, c in enumerate(line):
            if c != '.': ev.append((s.at(b, i*T3)+float(rng(f'wb{b}{i}').normal(0, .004)), rub(s.beat*(.27 if i % 3 == 0 else .20), b*12+i, i % 3 != 0)*(1 if c == 'X' else .55)))
    y = place(n, ev, s); return y+verb(y, 'room', .35, .25, 9)


def wind(s, n, points, seed=0):
    """The canvas drum from the theater cellar, cranked by hand. points: [(bar, loudness 0..1, pitch of the howl in Hz)], and it joins up at the loop."""
    t = np.arange(s.N)/SR; b = np.array([p[0] for p in points]+[s.bars])*4*s.beat; lo = np.interp(t, b, [p[1] for p in points]+[points[0][1]]); fc = np.exp(np.interp(t, b, np.log([p[2] for p in points]+[points[0][2]]))); crank = TAU*whole(.43, s)*t; fc = fc*2**(.22*np.sin(crank)+.08*np.sin(TAU*whole(1.31, s)*t+1))
    fs = 170*2**(np.arange(16)/3.2); out = np.zeros((s.N, 2))
    for i, f in enumerate(fs):
        g = np.exp(-.5*((np.log2(fc)-math.log2(f))/.20)**2)+.10*np.exp(-.5*((np.log2(fc)-math.log2(f))/.9)**2)
        for c in (0, 1): out[:, c] += ring_noise(s, f'wind{seed}{i}{c}', f*.93, f*1.07)*g
    slats = .86+.14*np.sin(TAU*whole(8.6, s)*t+.6*np.sin(crank)); y = out*(lo*slats*(.8+.2*np.sin(crank+.7)))[:, None]; return tile(s, n, y.astype(F))


@song
def windfall():
    """Gallop punk in twelve eight, D minor. The riff leans on the flat five and falls over it; the chorus is a jig in F that got into a fight."""
    s = Song('windfall', 'WINDFALL', 144, 60); K = s.kit(level=-16.2, room=1.5, snare=1.0, t60=.6); b = s.part('bass', 'base', 'growl', -18.6, 0, 'bass', feel=.003); g = s.pair('saw', 'base', -21.4, 'hardcore', gain=1.05)
    R1, R2, R3 = 'D2! - D2m D2m - F2 G2! - D2m D2m - F2', 'Ab2! - G2 F2 - D2m F2! - D2m D2m D2m D2m', 'Ab2! - G2 F2 - G2 A2! - A2 C3 - C#3'
    B1, B2, B3 = 'D1n - D1n D1n - F1n G1n - D1n D1n - F1n', 'Ab1n - G1n F1n - D1n F1n - D1n D1n D1n D1n', 'Ab1n - G1n F1n - G1n A1n - A1n C2n - C#2n'
    LO = {'D': 'D2', 'Bb': 'Bb2', 'C': 'C3', 'F': 'F2', 'A': 'A2', 'G': 'G2'}; BA = {'D': 'D1', 'Bb': 'Bb1', 'C': 'C2', 'F': 'F1', 'A': 'A1', 'G': 'G1'}
    VERSE, PRE_, CH = ['D', 'D', 'Bb', 'C', 'D', 'D', 'F', 'A'], ['G', 'Bb', 'C', 'A'], ['F', 'C', 'D', 'Bb', 'F', 'C', 'Bb', 'A']; SH = 'x.xx.xx.xx.x'
    def riff(bar, n, last=True):
        for k in range(n): e = last and k == n-1; g.riff(bar+2*k, R1+' | '+(R3 if e else R2), T3); b.riff(bar+2*k, B1+' | '+(B3 if e else B2), T3)
    def verse(bar, more=False):
        for k, r in enumerate(VERSE):
            l, q = LO[r], BA[r]; g.riff(bar+k, ' '.join([f'{l}! {l}m {l}m {l}m {l}m {l}m {l} {l}m {l}m {l}m {l}m {l}m'] if k not in (3, 7) else [f'{l}! {l}m {l}m {l}m {l}m {l}m {l}! - {l} {l}! - .']), T3, vel=.9)
            b.riff(bar+k, f'{q}n - {q}n {q}n - {q}n {q}n - {q}n {q}n - {q}n' if k != 7 else 'A1n - A1n A1n - A1n G1n - F1n E1n - C#1n', T3)
        beat(K, bar, {'kick': 'x.x...x.x..x', 'snare': '...X.....X..', 'hat' if not more else 'open': SH if not more else 'x..x..x..x..'}, 8); beat(K, bar+1, {'snare': '.......g..g.'}); beat(K, bar+4, {'snare': '.....g.g..g.'}); K.kit.hit(s.at(bar), 'crash', 1); fill(K, bar+3, 'S.sSSs', 2, T3); fill(K, bar+7, 'SSSTTTMMMFFF' if more else 'S.STTTFFF', 0 if more else 1, T3)
    def pre(bar):
        for k, r in enumerate(PRE_):
            l, q = LO[r], BA[r]; g.riff(bar+k, f'{l}! - - . {l} {l} {l}! - - . {l} {l}' if k < 3 else f'{l}! . . {l}! . . {l} {l} {l} {l} {l} {l}', T3); b.riff(bar+k, f'{q}n - - . {q}n {q}n {q}n - - . {q}n {q}n' if k < 3 else f'{q}n . . {q}n . . {q}n {q}n {q}n {q}n {q}n {q}n', T3)
        beat(K, bar, {'rimshot': 'X.....X.....', 'floor': '...oooo..ooo', 'kick': 'x...xxx...xx', 'low': 'x.....x.....'}, 3); beat(K, bar+3, {'rimshot': 'X..X..xxxXXX', 'kick': 'x..x..x..x..', 'floor': '......oooooo'}); K.kit.hit(s.at(bar), 'china', .9)
    def chorus(bar):
        for k, r in enumerate(CH):
            l, q = LO[r], BA[r]; g.riff(bar+k, f'{l}! - {l} {l} - {l} {l}! - {l} {l} - {l}' if k not in (3, 7) else f'{l}! - {l} {l} - {l} A2! - G2 F2 - E2' if k == 3 else f'{l}! - {l} {l} - {l} {l}! - {l} C3 - C#3', T3)
            b.riff(bar+k, {'F': 'F1n - F1n A1n - F1n C2n - A1n F1n - F1n', 'C': 'C2n - C2n E2n - C2n G1n - C2n E2n - C2n', 'D': 'D2n - D2n F2n - D2n A1n - D2n F2n - E2n', 'Bb': 'Bb1n - Bb1n D2n - Bb1n F1n - Bb1n D2n - Bb1n', 'A': 'A1n - A1n A1n - A1n A1n - A1n C2n - C#2n'}[r], T3)
        beat(K, bar, {'kick': 'x.x..xx.x..x', 'rimshot': '...X.....X..', 'wash': 'x..x..x..x..', 'ride': '..h..h..h..h'}, 8); [K.kit.hit(s.at(bar+k), 'crash' if k % 4 == 0 else 'crash2', 1) for k in (0, 2, 4, 6)]; fill(K, bar+3, 'SSSTTT', 2, T3); fill(K, bar+7, 'S.STTTFFF', 1, T3)
    # riff 8, verse 8, pre 4, chorus 8, riff 4, verse 8, chorus 8, the eye of the storm 8, the wall of it 4
    riff(0, 4); beat(K, 0, {'kick': 'x.x..xx.x..x', 'snare': '...X.....X..', 'sizzle': SH}, 8); [K.kit.hit(s.at(k), 'crash', 1) for k in (0, 4)]; fill(K, 3, 'SSSFFF', 2, T3); fill(K, 7, 'SsSTTTMMMFFF', 0, T3)
    verse(8); pre(16); chorus(20); riff(28, 2); beat(K, 28, {'kick': 'x.x..xx.x..x', 'snare': '...X.....X..', 'open': 'x..x..x..x..'}, 4); K.kit.hit(s.at(28), 'crash2', 1); fill(K, 31, 'S.STTTFFF', 1, T3); verse(32, True); chorus(40)
    EYE = ['D', 'D', 'Bb', 'Bb', 'G', 'G', 'A', 'A']                             # half time; the band looks up
    for k, r in enumerate(EYE):
        l, q = {'D': 'D2w', 'Bb': 'Bb2M', 'G': 'G2w', 'A': 'A2'}[r], BA[r]
        if k % 2 == 0: g.riff(48+k, f'{l}! - - - - - - - - - - -', T3)
        elif k < 7: g.riff(48+k, f'. . . . . . {l}! - - {l} {l} {l}', T3)
        else: g.riff(55, 'A2! - - G2! - - F2! - - E2! - -', T3)
        b.riff(48+k, f'{q}n - - - - {q}n {q}n - - - - -' if k < 7 else 'A1n - - G1n - - F1n - - E1n - -', T3)
    beat(K, 48, {'kick': 'x....x......', 'rimshot': '......X.....', 'bell': 'x..x..x..x..'}, 7); beat(K, 49, {'floor': '.........xxx'}); beat(K, 51, {'low': '........xxxx'}); beat(K, 53, {'floor': '.........xxx'}); beat(K, 55, {'kick': 'x..x..x..x..', 'floor': 'X..X..X..X..', 'low': 'x..x..x..x..', 'crash2': 'x...........'})
    for k, r in enumerate(['D', 'F', 'G', 'A']): l, q = LO[r], BA[r]; g.riff(56+k, ' '.join([f'{l}!', l+'m', l+'m']*4) if k < 3 else 'A2! A2 A2 A2! A2 A2 A2! A2 A2 C3! C3 C#3', T3); b.riff(56+k, ' '.join([q+'n']*12) if k < 3 else 'A1n A1n A1n A1n A1n A1n A1n A1n A1n C2n C2n C#2n', T3)
    beat(K, 56, {'snare': 'gggggggggggg', 'kick': 'x..x..x..x..'}); beat(K, 57, {'snare': 'oooooooooooo', 'kick': 'x..x..x..x..'}); beat(K, 58, {'snare': 'xxxxxxxxxxxx', 'kick': 'x.xx.xx.xx.x', 'floor': 'x..x..x..x..'}); beat(K, 59, {'rimshot': 'XxxXxxXxx...', 'kick': 'x.xx.xx.xx.x', 'low': 'x..x..x..xxx', 'floor': '.........xxx'})
    s.make('wind', 'base', -31.5, lambda s, n, t: wind(s, n, [(0, .55, 520), (1, .22, 420), (8, .16, 380), (16, .3, 480), (19.7, .8, 1000), (20.3, .2, 520), (28, .25, 480), (32, .16, 400), (39.7, .6, 900), (40.3, .2, 520), (47.5, .5, 500), (49, .9, 760), (50.5, .55, 420), (52.5, 1.0, 900), (54, .6, 460), (56, .55, 480), (59.6, 1.35, 1500)]))
    s.make('sky', 'base', -29, lambda s, n, t: place(n, [(s.at(48), thunder(3, 5.5)), (s.at(52), thunder(8, 5.0, .7)*.8), (s.at(0), thunder(5, 3.2, 1.2)*.8)], s))
    HOOK = 'Ab5 - G5 F5 - D5 F5 - - D5 - -'; TURN = 'Ab5 - G5 F5 - G5 A5! - - - - .'; REST = '. . . . . . . . . . . .'
    s.make('pipes', 'base', -22.6, lambda s, n, t: (lambda y: pan(y, -.12)+verb(two(y), 'spring', 1.8, .22, 4, 300, 5200))(blow(s, n, [(1, HOOK), (3, HOOK), (5, HOOK), (7, TURN), (29, HOOK), (31, TURN),
        (48, 'D5! - - - - - F5 - - E5 - - | D5 - - A4 - - - - - . . . | F5! - - - - - G5 - - F5 - - | D5 - - Bb4 - - - - - . . . | G5! - - - - - A5 - - Bb5 - - | A5 - - G5 - - D5 - - - - . | E5!% - - - - - - - - - - - | A5!% - - - - - - - - - - -')], 1)))
    s.make('board', 'base', -28.5, lambda s, n, t: washboard(s, n, [*range(8, 16), *range(32, 40)]), pan=0)
    # ---- lap 2: a second pair of guitars an octave up, hands, a gang, the board under everything
    d = s.pair('wall', 'drive', -23, 'crunch', w=.55, hp=160)
    for bar in (0, 2, 4, 6, 28, 30): d.riff(bar, 'D3! - D3m D3m - F3 G3! - D3m D3m - F3 | '+('Ab3! - G3 F3 - D3m F3! - D3m D3m D3m D3m' if bar not in (6, 30) else 'Ab3! - G3 F3 - G3 A3! - A3 C4 - C#4'), T3)
    for bar in (8, 32): d.riff(bar, '. . . . . . . . . D4o - C4o | A3o - - F3o - - D3o - - . . . | . . . . . . . . . Bb3o - D4o | C4o - - E4o - - G4o - - . . . | . . . . . . . . . D4o - F4o | G4o - F4o D4o - C4o A3o - - . . . | A3o - - C4o - - F4o - - A4o - - | E4o - - C#4o - - A3o - - E4o - -', T3)
    d.riff(16, 'G3w! - - . G3w G3w G3w! - - . G3w G3w | Bb3M! - - . Bb3M Bb3M Bb3M! - - . Bb3M Bb3M | C4M! - - . C4M C4M C4M! - - . C4M C4M | A3M! . . A3M! . . A3M A3M A3M A3M A3M A3M', T3)
    for bar in (20, 40):
        for k, r in enumerate(CH): v = {'F': 'F3M', 'C': 'C4M', 'D': 'D3w', 'Bb': 'Bb3M', 'A': 'A3M'}[r]; d.riff(bar+k, f'{v}! - {v} {v} - {v} {v} - {v} {v} - {v}', T3, vel=.9, down=False)
    d.riff(48, 'D3w! - - - - - - - - - - - | . . . . . . A4n - - F4n - - | Bb3M! - - - - - - - - - - - | . . . . . . D5n - - Bb4n - - | G3w! - - - - - - - - - - - | . . . . . . Bb4n - - G4n - - | A3! - - - - - - - - - - - | A3! - - G3! - - F3! - - E3! - -', T3); d.riff(56, ' | '.join([' '.join([q]*12) for q in ('D3', 'F3', 'G3')])+' | A3! A3 A3 A3! A3 A3 A3! A3 A3 C4! C4 C#4', T3)
    def hands(s, n, t):
        ev = [(s.at(bar, q), clap_(1700+bar*4+q)) for bar in [*range(0, 8), *range(20, 32), *range(40, 48)] for q in (1, 3)]+[(s.at(bar, q), shout('hey', bar*3+int(q*3), 10)*g_) for bar, q, g_ in [(7, 10*T3, 1.2), (31, 10*T3, 1.2), (19, 0, 1.2), (19, 1, 1.2), (27, 10*T3, 1), (47, 10*T3, 1), (55, 0, 1.1), (55, 1, 1.1), (55, 2, 1.1), (55, 3, 1.3)]+[(bar, q, .9) for bar in (56, 57, 58, 59) for q in (0, 2)]]; y = place(n, ev, s); return y+verb(y, 'room', .5, .22, 7)
    s.make('hands', 'drive', -26, hands); s.make('board2', 'drive', -27.5, lambda s, n, t: washboard(s, n, [*range(0, 8), *range(20, 32), *range(40, 48), *range(56, 60)], 'XxxXxxXxxXxx'))
    # ---- last lap: the jig. Pipes in two voices, a lead guitar that shoves, a choir of bystanders
    JIG = 'C5! - A4 F4 - A4 C5 - D5 C5 - A4 | G4 - A4 Bb4 - G4 E4 - - G4 - - | F4! - A4 D5 - F5 E5 - D5 A4 - - | Bb4 - D5 F5 - D5 C5 - - Bb4 - - | C5! - A4 F4 - A4 C5 - F5 A5 - F5 | G5 - E5 C5 - E5 G5 - - E5 - - | F5! - D5 Bb4 - D5 F5 - G5 F5 - D5 | E5 - C#5 A4 - C#5 E5 - - A5v - -'
    LOW = 'A4! - F4 C4 - F4 A4 - Bb4 A4 - F4 | E4 - F4 G4 - E4 C4 - - E4 - - | D4! - F4 A4 - D5 C5 - A4 F4 - - | D4 - F4 Bb4 - F4 F4 - - D4 - - | A4! - F4 C4 - F4 A4 - C5 F5 - C5 | E5 - C5 G4 - C5 E5 - - C5 - - | D5! - Bb4 F4 - Bb4 D5 - D5 D5 - Bb4 | C#5 - A4 E4 - A4 C#5 - - E5v - -'
    wet = lambda y, p: pan(y, p)+verb(two(y), 'spring', 1.6, .20, 6, 300, 5400)
    s.make('jig', 'lead', -20.6, lambda s, n, t: wet(blow(s, n, [(20, JIG), (40, JIG), (56, 'D5! D5 D5 F5 F5 F5 D5 D5 D5 F5 F5 F5 | F5! F5 F5 A5 A5 A5 F5 F5 F5 A5 A5 A5 | G5! G5 G5 Bb5 Bb5 Bb5 G5 G5 G5 Bb5 Bb5 Bb5 | A5!% - - - - - - - - - - -')], 2, fuzz=.62), .16))
    s.make('jig2', 'lead', -24.0, lambda s, n, t: wet(blow(s, n, [(20, LOW), (40, LOW), (0, 'D4! - - . . F4 G4 - - . . F4 | '+REST), (4, 'D4! - - . . F4 G4 - - . . F4 | '+REST)], 3, fuzz=.8), -.35))
    ld = s.part('lead', 'lead', 'black', -21.8, .22, 'lead', seed=6, gain=1.1, fx=lambda s, y, t: y+echo(y, s.beat*T3*2, .32, .22)+verb(y, 'plate', 1.2, .16, 2)); ld.melodic = True
    for bar in (0, 4, 28): ld.riff(bar, 'D4n - . . . F4n G4n^ - - - - F4n | D4n~ - - - - - . . . . . . | D4n - . . . F4n G4n^ - - A4n - C5n | D5n~ - - - - - C5n - A4n G4n - F4n', T3)
    for bar in (8, 32): ld.riff(bar, '. . . . . . A4n^ - - G4n - F4n | D4n~ - - - - - . . . . . . | D5n - - C5n - Bb4n F4n - - - - - | E4n~ - - G4n - - C5n~ - - - - - | . . . . . . D5n^ - - C5n - A4n | F4n~ - - - - - G4n - F4n D4n - - | A4n - C5n F5n~ - - - - - C5n - - | E5n~ - - - - - C#5n - - A4n - -', T3)
    ld.riff(16, 'G4n - - Bb4n - - D5n - - G5n - - | F5n - - D5n - - Bb4n~ - - - - - | G4n - - C5n - - E5n - - G5n - - | A5n~! - - - - - - - - - - -', T3)
    for bar in (20, 40): ld.riff(bar, 'F4n~ - - - - - - - - A4n - C5n | E4n~ - - - - - G4n - - C5n - - | D5n~ - - - - - A4n - - F4n - - | F4n~ - - - - - D4n - - F4n - - | A4n~ - - - - - F5n - - C5n - - | G4n~ - - - - - C5n - - E5n - - | D5n~ - - - - - Bb4n - - F4n - - | E4n~ - - - - - A4n - - C#5n - -', T3)
    V = {'F': [57, 60, 65], 'C': [55, 60, 64], 'D': [57, 62, 65], 'Bb': [58, 62, 65], 'A': [57, 61, 64], 'G': [55, 58, 62]}
    def crowd(s, n, t):
        ev = [(s.at(bar+k), choir(V[r], s.beat*4, 70+k)) for bar in (20, 40) for k, r in enumerate(CH)]+[(s.at(48+2*k), choir(V[r], s.beat*8, 90+k)*1.2) for k, r in enumerate(['D', 'Bb', 'G', 'A'])]; y = place(n, ev, s); return y+verb(y, 'hall', 2.4, .5, 5)
    s.make('crowd', 'lead', -25.5, crowd)
    s.chords = {**{q: ('D', None) for q in (*range(0, 8), *range(28, 32))}, **{q+k: r for q in (8, 32) for k, r in enumerate(VERSE)}, **{16+k: r for k, r in enumerate(PRE_)}, **{q+k: r for q in (20, 40) for k, r in enumerate(CH)}, **{48+k: r for k, r in enumerate(EYE)}, **{56+k: r for k, r in enumerate(['D', 'F', 'G', 'A'])}}
    return s


def main():
    from songs30 import report
    mix = OUT/'cache/mix'; mix.mkdir(parents=True, exist_ok=True)
    if '--check' not in sys.argv:
        t = time.time(); s = SONGS['windfall'](); bad = clashes(s); stems, info = render(s); print(f'== windfall: {s.bars} bars, {s.L:.1f} s, {len(s.parts)} parts, {time.time()-t:.0f} s'); [print('  ', l) for l in report(s, stems)]
        print('   parts:', ', '.join(f'{k} {v[3]}s'+(f' SEAM {v[2]}%' if v[2] > 1 else '') for k, v in info.items())); print('   seam mismatch, last 100 ms:', ' '.join(f'{100*v:.2f}%' for v in SEAM[-3:])); print('   harmony:', '; '.join(bad[:12]) or 'no clashes'); np.savez(mix/'windfall.npz', **stems); (mix/'windfall.json').write_text(json.dumps(dict(bpm=s.bpm, bars=s.bars)))
        if '--draft' not in sys.argv:
            d = OUT/'windfall'; d.mkdir(exist_ok=True)
            for k, x in stems.items(): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(QUALITY[k]), '-flags:a', '+bitexact', '-fflags', '+bitexact', str(d/(k+'.ogg'))], input=x.astype('<f4').tobytes(), check=True)
            (d/'song.json').write_text(json.dumps(dict(id=s.id, title=s.title, bpm=s.bpm, beatsPerBar=4, bars=s.bars, samples=s.N))+'\n'); print('   wrote', d)
    else:
        import songcheck; songcheck.LANE = OUT; sys.argv = [sys.argv[0], 'windfall']+[a for a in sys.argv if a.startswith('--sheet') or a == '--noclap']; songcheck.main()
if __name__ == '__main__': main()
