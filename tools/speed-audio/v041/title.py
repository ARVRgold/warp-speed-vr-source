"""The title hook. ./run.sh title.py [--dry]     E G A, up to B and D, back to E G A, bang. The logo lands on the last hit (4.0 s)."""
from rig41 import *


def hook():
    s = Tune('title', 'TITLE', 180, 3, loop=False, tail=2.1, stems={'base': -10.0}); s.ring = 4.75; s.duck = 2
    B = Band(s, ('hardcore+crunch', 'saw+crunch'), wall=('crunch', 'hardcore'), stems=('base',)*3, glevel=-18.5, blevel=-19, klevel=-15.0, wlevel=-22.5, llevel=-20.5, kit=dict(room=4, snare=1.5, kick=1.5, toms=2, t60=.8))
    call, ans, call2 = 'E2! . E2m G2! . A2 - E2m', 'B2! . A2m D3! - B2 A2 G2', 'E2! . E2m G2! . A2 Bb2 B2'
    B.g.riff(0, call+' | '+ans+' | '+call2); B.b.riff(1, low(ans)+' | '+low(call2))
    for p in B.g.ps: p.riff(3, 'E2! - - - - - - -', gate=1.6)
    B.b.riff(3, 'E1n! - - - - - - -', gate=1.6)
    B.w.riff(1, 'B3o! . . D4o! - B3o A3o G3o | E3M! . . G3M! . A3M Bb3M B3M | E4M! - - - - - - -')
    B.l.riff(1, '. . . . . . D5n/ E5n | G5n^! - - E5n D5n E5n - B4n | E5n^! - - - - - - -'); B.l.riff(3, '. . . . . . . .')
    h = s.solo('harm', 'base', -24, -.4, 'green', seed=7); h.riff(2, 'B4n! - - B4n G4n B4n - G4n | B4n~! - - - - - - -')
    K = B.K.kit                                                 # the door
    for q, v in (('kick', 1.1), ('low', 1.1), ('rimshot', 1.1), ('china', 1), ('crash', 1.1), ('crash2', 1)): K.hit(s.at(1), q, v, tight=True)
    for q in ('snare', 'floor'): K.hit(s.at(0, 3.5), q, .9); K.hit(s.at(0, 3.75), q, 1.0)
    s.drums(B.K, 1, 2, {'kick': 'x.x...x.x.x...x.', 'snare': '....X.......X...', 'open': 'x...x...x...x...', 'crash2': '........x.......'}, None, 'SSTTFF', vary=False)
    for q, v in (('kick', 1.1), ('low', 1.1), ('rimshot', 1.1), ('crash', 1.1), ('crash2', 1.1)): K.hit(s.at(3), q, v, tight=True)
    gangs(s, 'base', -20, [(3, 0, 'hey'), (1, 0, 'hey')], n=14)
    fx_track(s, 'base', -27, [(s.at(0, 3), scr(.3, 2, True))]); return s


if __name__ == '__main__':
    s = hook(); out, info = desk(s); gate(s, out, info); x = out['base']; ear.sheet([('new hook', x), ('old hook', sf.read(SA/'Branding/startup-sting.wav', dtype='float32')[0])], str(LANE/'evidence/title.png'), cols=1, width=1100)
    print(f'{len(x)/SR:.2f} s peak {peakdb(x):.1f}')
    if '--dry' not in sys.argv: f = SA/'Branding/startup-sting.wav'; backup(f); t = f.with_suffix('.new'); sf.write(t, np.round(np.clip(x, -1, 1)*32767).astype(np.int16), SR, subtype='PCM_16', format='WAV'); os.replace(t, f)
