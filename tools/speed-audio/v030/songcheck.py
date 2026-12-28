"""Silent review of the songs. run.sh songcheck.py <id>... [--sheet=x.png]   reads cache/mix/<id>.npz (or the shipped oggs with --ogg)
Per song: band balance against a real CC0 punk band, loudness every 8 bars for the three laps, the seam, crest factor, and what an
audio-text model thinks it hears (punk prompts against the things we do not want)."""
import sys, json
from band30 import *
import ear
GOOD = ['punk rock band with distorted guitars and loud drums', 'garage punk song', 'surf rock guitar with spring reverb', 'hardcore punk', 'crust punk d-beat', 'post-punk band with chorus bass', 'heavy metal guitar riff']
BAD = ['8-bit video game music', 'cheap midi music with synthesizer', 'electronic dance music', 'elevator music', 'static noise', 'music box chimes']
REFB = np.array([-9.5, -4.5, -4.5, -11, -16.5, -18, -16, -21, -28])
def load(id):
    if '--ogg' in sys.argv: d = SA/'Soundscape/Encore'/id; return {k: sf.read(d/(k+'.ogg'), dtype='float32')[0] for k in ('base', 'drive', 'lead')}
    z = np.load(LANE/f'cache/mix/{id}.npz'); return {k: z[k] for k in ('base', 'drive', 'lead')}
def main():
    ids = [a for a in sys.argv[1:] if a[0] != '-']; sh = [a[8:] for a in sys.argv if a.startswith('--sheet=')]; items = []
    if '--noclap' not in sys.argv: P = GOOD+BAD
    for id in ids:
        s = load(id); b = s['base']; two_ = b+s['drive']; all_ = two_+s['lead']; j = LANE/f'cache/mix/{id}.json'; J = json.loads(j.read_text()) if j.exists() else dict(bpm=0, bars=64); bar = len(b)/J['bars']; print(f'== {id} {len(b)/SR:.1f}s')
        for n, x in (('lap1', b), ('lap3', all_)): B = ear.balance(x); print(f'   {n} bands '+' '.join(f'{v:6.1f}' for v in B)+f'   crest {peakdb(x)-20*math.log10(np.sqrt((x**2).mean())+1e-9):.1f}'); print('        vs ref '+' '.join(f'{v:+6.1f}' for v in B-REFB))
        for n, x in (('lap1', b), ('lap2', two_), ('lap3', all_)): print(f'   {n} LUFS per 4 bars: '+' '.join(f'{lufs(x[int(i*bar):int((i+4)*bar)])[0]:5.1f}' for i in range(0, J['bars'], 4)))
        w = 256
        for k, x in s.items():
            m = np.r_[x[-4800:], x[:4800]].mean(1); st = np.abs(np.diff(m)); seam = st[4798:4801].max(); print(f'   seam {k}: step {seam:.4f} vs p99.9 near it {np.quantile(st, .999):.4f}', end=';')
        print()
        if '--noclap' not in sys.argv:
            seg = [all_[int(i*bar):int(i*bar)+10*SR] for i in range(0, J['bars'], max(8, J['bars']//6))]+[b[int(4*bar):int(4*bar)+10*SR]]; C = ear.clap(seg, P); g = C[:, :len(GOOD)]; h = C[:, len(GOOD):]
            for q, c in enumerate(C): o = np.argsort(-c)[:3]; print(f'   {"lap3 seg"+str(q) if q < len(C)-1 else "lap1 bar4"}: '+', '.join(f'{P[k][:34]} {c[k]:.2f}' for k in o)+f'   | worst bad {BAD[int(np.argmax(c[len(GOOD):]))][:22]} {c[len(GOOD):].max():.2f}')
        items += [(f'{id} base', b), (f'{id} drive', s['drive']), (f'{id} lead', s['lead']), (f'{id} all: bars 1-4', all_[:int(4*bar)])]
    if sh: ear.sheet(items, sh[0], cols=2, width=780); print(sh[0])
if __name__ == "__main__": main()
