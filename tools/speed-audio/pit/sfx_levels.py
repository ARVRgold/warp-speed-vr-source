"""Level table (levels.txt) of every sound and line, read back from the shipped files. sfx_run.sh sfx_levels.py"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from sfx_kit import *
P = Path(__file__).resolve().parents[3]/'Assets/StreamingAssets/PlayableR23/Pit'; L = Path('/home/you/ashfall/campaign/speed/pit/audio/sound')
def rd(p): x, sr = sf.read(str(p), dtype='float32'); assert sr == 48000 and x.ndim == 1, p; pk = 20*np.log10(abs(x).max()+1e-9); return x, pk, int(np.argmax(abs(x) > .01*abs(x).max()))/48
R = json.loads((L/'report.json').read_text()); have = {p.stem for p in (P/'Sound').glob('*.ogg')}; out = ['file                              s   LUFS  speaker   peak  loop']; G = {}; bad = []
for k, v in sorted(R.items(), key=lambda q: (q[1]['group'], q[0])):
    if k not in have: continue
    out.append(f"{k:30s} {v['seconds']:5.2f} {v['lufs']:6.1f} {v['speaker']:7.1f} {v['peak']:7.1f}  {'loop' if v['loop'] else ''}"); G.setdefault(next((q for q in ('tell', 'do', 'hurt', 'die', 'idle', 'move', 'spawn') if f'_{q}' in k and v['group'] not in ('tools', 'world', 'extra')), v['group'] if v['group'] in ('tools', 'world', 'extra') else 'state'), []).append(v['speaker'])
print('no report:', sorted(have-set(R))); out.append('\nVOICES'); J = json.loads((P/'Voice/lines.json').read_text())
for k, v in J.items():
    x, pk, on = rd(P/'Voice'/(k+'.ogg')); q = 10*np.log10(np.mean(x[abs(x) > .01]**2)); out.append(f"{k:30s} {len(x)/48000:5.2f} rms {q:6.1f}         {pk:7.1f}  {v['who']}"); G.setdefault('voice '+v['who']+' (rms)', []).append(q)
    if pk > -1.5 or on > 5 or any(c in v['text'] for c in '\u2013\u2014'): bad.append((k, round(pk, 2), round(on, 1)))
print('voice faults (peak, late start, dash):', bad); t = [f'{k:26s} n={len(a):4d}  median {np.median(a):6.1f}  range {min(a):6.1f} .. {max(a):6.1f}' for k, a in G.items()]; print('\n'.join(t))
(L/'levels.txt').write_text('Loudness in LUFS (momentary), "speaker" = same after the roll-off of the headset speakers.\n\n'+'\n'.join(t)+'\n\n'+'\n'.join(out)+'\n')
