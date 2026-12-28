"""Match start stings (UI/Resources) and the three fallback stems of the shooter.   ./run.sh starts.py [--stings] [--stems] [--dry]
The count-in clicks (our own, 0.0 to 0.85 s) stay; the band comes in at exactly 0.96 s."""
from rig41 import *
import hashlib
from songs_a import st, ch, bars
from songs_c import band, bang, T3
UI = ROOT/'Assets/Ashfall/Integration/Playable/UI/Resources'; ON = 46080


def make(name, bpm, n, g, b, d, end, w=None, l=None, amps=('hardcore', 'crunch'), wall=('crunch', 'hardcore'), step=.5, lstep=.5, tail=1.15, extra=None, f=None, **k):
    s = Tune('sting_'+name, name, bpm, n, loop=False, tail=tail, stems={'base': -9.8}, ghosts=0); s.ring = n*4*s.beat+.3; s.duck = 2; B = band(s, amps, wall, lag=.0, wlevel=-23, llevel=-20, kit=dict(room=3, kick=2, snare=2, t60=.5), **k); B.g.riff(0, g, step)
    if b: B.b.riff(0, low(g) if b == 'low' else b, step)
    if w: B.w.riff(0, w, step)
    if l: B.l.riff(0, l, lstep)
    s.drums(B.K, 0, n, d, None, f, vary=False); [B.K.kit.hit(0, q, 1.1, tight=True) for q in ('kick', 'low', 'crash')]; e, eb, ew = end; [p.riff(n, f'{q}! - - - - - - -') for p, q in ((B.g, e), (B.b, eb), (B.w, ew))]; bang(B, s, [(n, 0)], 'kick low rimshot crash crash2'); return extra(s, B) if extra else s


def all_(): 
    D = {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}; P = {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}
    def wubby(s, B): wub(s, 'base', -13, [(k*.5, .5, 35 if k % 2 else 28, 0, 40 if k % 2 else None, 1) for k in range(8)], lo=100, hi=1500, res=2.0, sub=1.0, shape=1.2); return s
    def oi(s, B): gangs(s, 'base', -17, [(0, 0, 'oi'), (0, 2, 'oi'), (1, 0, 'oi')], n=14); return s
    def spring(s, B):
        for p, q in ((s.track('tw', 'base', 'green', -15, -.1, 'clean', None, gain=1.8, seed=3, fx=lambda s_, y, t: y+verb(y, 'spring', 1.6, .5, 1, 230, 5200)), 'E4n% - D#4n% - D4n% - B3n% -'),): p.riff(0, q); p.riff(1, 'E3n! - - - - - - -')
        return s
    yield 'R26MatchStart', make('title', 200, 1, 'E2! . E2 G2! . A2 B2! D3', 'low', D, ('E2', 'E1n', 'E3M'), 'E3M! . E3M G3M! . A3M B3M! D4M', '. . . . . E5n G5n^! -', tail=1.04)
    yield 'R28MatchStart_1', make('terrace', 182, 1, 'G2! G2 . G2 A#2! - C3 D3', 'low', P, ('G2', 'G1n', 'G3M'), st('G3M'), 'D5n - D5n F5n - D5n C5n A#4n', extra=oi)
    yield 'R28MatchStart_2', make('tower', 100, 1, 'E2! . . . . . G2 . A2! - A#2 - A2 - G2 -', None, {'kick': 'x.....x..xx...xx', 'rimshot': '....X.......X...', 'china': 'x...x...x...x...'}, ('E2', 'E1n', 'E3o'), None, None, step=.25, extra=wubby)
    yield 'R28MatchStart_3', make('teeth', 196, 2, 'E2m E2m F2! E2m E2m G2! E2m E2m | A#2! - A2 - G2 F2 D#2 F2', 'low', {'kick': 'x.x.x.x.x.x.x.x.', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'}, ('E2', 'E1n', 'E3'), None, '. . . . . . . . | A#5n - A5n - G5n F5n D#5n F5n', amps=('saw+hardcore', 'hardcore'), f='SSSSTTFF')
    yield 'R28MatchStart_4', make('pawn', 118, 1, 'E3M! . . E3M D3M! - A2M! -', 'E1n! . . E1n D2n! - A1n! -', {'kick': 'x.....x.x...x...', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, ('E2M', 'E1n', 'E3M'), None, '. . . . . . F#5n^ -', amps=('crunch', 'crunch'))
    yield 'R28MatchStart_5', make('surf', 150, 1, 'E2w! . . E2w . . B2 B2', 'E1n E1n B1n E1n D2n D2n B1n B1n', {'kick': 'x.......x.x.....', 'snare': '....X.X.....X.XX', 'floor': 'x..x..x.x..x..x.'}, ('E2w', 'E1n', 'E3w'), amps=('crunch', 'crunch'), extra=spring)
    yield 'R28MatchStart_6', make('shuffle', 126, 1, 'B2! - B2 B2b - B2 B2z - B2b D3! - D#3', 'low', {'kick': 'x.x..xx.x..x', 'rimshot': '...X.....X..', 'open': 'x..x..x..x..'}, ('B2', 'B1n', 'B3M'), None, 'F#5n^! - - - - F#5n A5n - F#5n E5n - D#5n', amps=('fuzz', 'crunch'), step=T3, lstep=T3)
    yield 'R28MatchStart_7', make('rocket', 208, 2, 'B2! - - - D3! - - - | G2! - - - A2! - A#2 -', 'B1n B1n B1n B1n D2n D2n D2n D2n | G1n G1n G1n G1n A1n A1n A#1n A#1n', {'kick': 'x.....x.x.x...x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}, ('B2', 'B1n', 'B3w'), None, 'B4n B4n D5n B4n F#5n D5n B4n D5n | G5n D5n B4n D5n A5n E5n F#5n E5n', f='SSTTFF')
    yield 'R28MatchStart_8', make('bus', 92, 1, "D2! . . D2m . D2m F2! - D2m . D2x D2x G#2! - G2 F2", 'low', {'kick': 'x..x.xx...x.x...', 'rimshot': '....X.......X...', 'china': 'x...x...x...x...'}, ('D2', 'D2n', 'D4w'), None, 'A5n^! - - - - - F5n G#5n', amps=('saw+crunch', 'hardcore+saw'), step=.25)


def wav(path, x): backup(path); t = Path(str(path)+'.new'); sf.write(t, np.round(np.clip(x, -1, 1)*32767).astype(np.int16), SR, subtype='PCM_16', format='WAV'); os.replace(t, path)


def stings(dry):
    for name, s in all_():
        out, info = desk(s); gate(s, out, info); x = out['base']; x = x*db(-2.0-peakdb(x)) if peakdb(x) > -2 else x; f = UI/(name+'.wav'); src = OLD/f.name if (OLD/f.name).exists() else f; old = sf.read(src, dtype='float32')[0]; on = int(np.argmax(np.abs(x).max(1) > .021)); x = x[on:]
        n = 153600 if name.startswith('R26') else ON+len(x)+2600; y = np.zeros((n, 2), F); a = min(ON-1200, len(old)); y[:a] = old[:a]; y[a-480:a] *= np.linspace(1, 0, 480, dtype=F)[:, None]; m = min(len(x), n-2600-ON); x = x[:m].copy(); x[-2400:] *= np.linspace(1, 0, 2400, dtype=F)[:, None]**2; y[ON:ON+m] = x; print(f'   {name}: {n} frames, {n/SR:.2f} s, band {lufs(y[ON:])[0]:.1f} LUFS peak {peakdb(y):.1f}')
        if not dry: wav(f, y)
        np.savez(MIX/(name+'.npz'), base=(np.clip(y, -1, 1)*32767).astype(np.int16))


# ------------------------------------------------------------------ the fallback score: one song at three temperatures, always in step (168 bpm, 28 bars, 40.000 s)
R = bars('D3! . C3 D3 . F3! - C3', 'D3! . C3 A2 . C3 G#2 A2', 'D3! . C3 D3 . F3! - G3', 'F3! - D3 - C3 A2 G#2 G2'); C = bars(st('A#2'), 'F2! F2 F2 F2 F2 F2 F2 G2', st('C3'), 'D3! D3 D3 D3 A2! A2 C3 C#3'); Cw = bars(st('A#3M'), st('F3M'), st('C4M'), 'D4w! D4w D4w D4w A3M! A3M A3M A3M')
Rb = bars('D2n . C2n D2n . F2n - C2n', 'D2n . C2n A1n . C2n G#1n A1n', 'D2n . C2n D2n . F2n - G2n', 'F2n - D2n - C2n A1n G#1n G1n'); CL = 'D5n~ - - - F5n - D5n - | C5n~ - - - A4n - F4n - | G4n - C5n - E5n~ - - - | F5n - D5n - E5n - C#5n -'
def stem_song(kind):
    s = Tune('stem_'+kind, kind, 168, 28, stems={'base': dict(exploration=-15.0, combat=-12.8, extraction=-12.8)[kind]}, ghosts=.2); B = band(s, *dict(exploration=(('crunch', 'crunch'), ('crunch', 'crunch')), combat=(('hardcore', 'crunch'), ('crunch', 'hardcore')), extraction=(('saw+hardcore', 'hardcore'), ('hardcore', 'saw')))[kind])
    if kind == 'exploration':
        s.tgt = TGT+np.array([0, 0, 0, 0, -1, -1, -2, -2, -2]); M = lambda t: re.sub(r'([A-G]#?\d)!?(?= |$)', r'\1m', t); H = {'kick': 'x.....x...x.....', 'stick': '........x.......', 'hat': 'x...x.h.x...x.h.'}; c = s.track('clean', 'base', 'green', -21, .2, 'clean', None, gain=1.8, seed=6, fx=lambda s_, y, t: y+verb(y, 'spring', 1.8, .4, 1, 230, 5200)+echo(y, s.beat*.75, .4, .3))
        B.sec(0, 8, M(R), Rb, H, None, None, f='......tf', name='riff'); B.sec(8, 8, None, low(C), {**H, 'ride': 'x...x...x...x...'}, None, None, f=None, crash='wash'); c.riff(8, 'A#3n~ - - - D4n - F4n - | C4n~ - - - A3n - - - | C4n~ - - - E4n - G4n - | F4n - E4n - C#4n - A3n -', n=8); B.sec(16, 4, None, None, {'floor': 'x..x..x.x..x..x.', 'stick': '....x.......x...'}, None, None, f=None, crash=None); B.sec(20, 8, M(R), Rb, {**H, 'floor': '..............x.'}, None, None, f='F.F.FFLL', crash='wash'); c.riff(24, '. . . . . . . . | . . . . A4n~ - G4n F4n | . . . . . . . . | A4n - F4n - D4n~ - - -')
    else:
        x = kind == 'extraction'; d1 = {'kick': 'x...x.x...x.x...', 'snare': '..X...X...X...X.', 'open': 'x...x...x...x...'} if x else {'kick': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', 'open': 'x...x...x...x...'}; d2 = {'kick': 'x.x.x.x.x.x.x.x.', 'rimshot': '....X.......X...', 'crash2': 'x...x...x...x...'} if x else {'kick': 'x..x..x.x.x.....', 'rimshot': '....X.......X...', 'crash2': 'x.......x.......', 'wash': '....x.......x...'}
        up_ = R.replace('D3!', 'D4o!').replace('D3 ', 'D4o ').replace('C3', 'C4o').replace('F3!', 'F4o!').replace('G#2', 'G#3o').replace('A2', 'A3o').replace('G2', 'G3o').replace('| G3', '| G4o'); up_ = ' '.join(q if q in '.|-' or 'o' in q else q[:-1]+str(int(q[-1])+1)+'o' for q in up_.split())
        B.sec(0, 8, R, Rb, d1, up_ if x else None, 'D5n! . C5n D5n . F5n^! - D5n | . . . . A4n C5n D5n - | D5n! . C5n D5n . F5n^! - G5n | A5n - F5n - D5n C5n A4n G4n' if x else '. . . . . . . . | . . . . D5n^ - C5n A4n | . . . . . . . . | F5n^ - D5n - C5n A4n - .', name='riff'); B.sec(8, 8, C, 'pump', d2, Cw, CL if not x else CL.replace('D5n~', 'F5n~').replace('C5n~', 'A5n~'), name='chorus'); B.sec(16, 4, 'D3! . . . . . . . | . . . . . . C3 C#3 | D3! . . . . . . . | . . . . A2! . C3! C#3', 'low', {'kick': 'x..x..x.x..x..x.', 'floor': 'x..x..x.x..x..x.', 'rimshot': '....X.......X...', **({'snare': '..x...x...x...x.'} if x else {})}, None, None, f='S.S.SSTT', name='drums'); B.sec(20, 8, R, Rb, d2 if x else d1, up_, 'A5n^~! - - - - - F5n D5n | . . . . A4n C5n D5n - | A5n^~! - - - - - G5n F5n | A5n - F5n - D5n C5n A4n G4n', f='SSTTFFLL', name='riff'); gangs(s, 'base', -26, [(b, 0, 'hey') for b in (8, 10, 12, 14)])
    return s


def stems(dry):
    S = SA/'Soundscape'; j = json.loads((S/'audio.json').read_text()); backup(S/'audio.json')
    for k in ('exploration', 'combat', 'extraction'):
        s = stem_song(k); assert s.N == 1920000; out, info = desk(s); gate(s, out, info); save(s, out)
        if dry: continue
        f = S/(k+'.wav'); wav(f, out['base']); b = f.read_bytes(); row = next(r for r in j['clips'] if r['file'] == f.name); pcm = b[b.index(b'data')+8:]; assert len(b) == 7680044 and len(pcm) == 7680000, len(b); row.update(sha256=hashlib.sha256(b).hexdigest(), pcmSha256=hashlib.sha256(pcm).hexdigest(), bytes=len(b), frames=s.N, channels=2, rate=SR, source=f'tools/speed-audio/v041/starts.py:{f.name}')
    if not dry: t = S/'audio.json.new'; t.write_text(json.dumps(j, indent=2)+'\n'); os.replace(t, S/'audio.json')


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    if '--stings' in sys.argv: stings(dry)
    if '--stems' in sys.argv: stems(dry)
