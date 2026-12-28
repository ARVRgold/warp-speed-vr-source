"""Silent review.  ./music_run.sh music_look.py <slug> <out.png> [cue ...] : sheets of every cue (all layers together, then the hot layer alone), loudness every 2 bars,
how strongly the hits sit on the beat grid, and how much each part of the spectrum moves."""
from music_lib import *
import ear
def load(slug, name): z = np.load(MIX/f'{slug}__{name}.npz'); return {k: z[k].astype(F)/32767 for k in z.files}
def onset(x): f, t, Z = sig.stft(x.mean(1), SR, nperseg=1024, noverlap=1024-240); m = np.log1p(200*np.abs(Z)); return np.maximum(0, np.diff(m, axis=1)).sum(0), t[1:]
def grid(x, bpm):
    """Share of onset strength that falls within 25 ms of a 16th, against what chance would give."""
    o, t = onset(x); d = 60/bpm/4; ph = np.abs((t/d+.5) % 1-.5)*d; w = ph < .025; return o[w].sum()/o.sum()/max(1e-9, w.mean())
if __name__ == '__main__':
    slug, out, *names = sys.argv[1:]; J = json.loads((OUT/slug/'music.json').read_text()) if (OUT/slug/'music.json').exists() else None; names = names or [k for k in J['cues']]; it = []
    for n in names:
        X = load(slug, n); y = sum(X.values()); f, m = CUES.get(f'{slug}/{n}', (None, {})); bpm = (J or {}).get('cues', {}).get(n, {}).get('bpm') or (J or dict(bpm=150))['bpm']; bar = int(240/bpm*SR); it.append((n, y)); it += [(n+' HOT', X['hot'])] if 'hot' in X else [(n+' '+k, x) for k, x in X.items()] if len(X) > 2 and n == 'song' else []
        print(f'{n:9s} grid x{grid(y, bpm):.2f}  LUFS per 2 bars '+' '.join(f'{lufs(y[i:i+2*bar])[0]:5.1f}' for i in range(0, max(1, len(y)-bar), 2*bar)))
    ear.sheet(it, out, cols=3, width=620); print(out)
