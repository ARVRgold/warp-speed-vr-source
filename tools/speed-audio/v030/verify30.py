"""Checks every shipped 0.3.0 sound file against the brief: names, counts, formats, peaks, sample counts, metas, subtitles, size. Reads only. run.sh verify30.py"""
import json, re, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np, soundfile as sf
import ear
from songlib import LANE, SA, lufs
bad = []; ok = lambda c, m: c or bad.append(m)
want = {}
b = (LANE/'BRIEF.md').read_text(); b = b[b.index('## A2'):b.index('## A3')]
for m in re.finditer(r'`([a-z][a-z_0-9]*)`\s*(?:\(loop\)\s*)?,?\s*(?:x(\d))?', b.replace('\n', ' ')): want[m[1]] = int(m[2] or 1)
want = {k: v for k, v in want.items() if k not in ('_1', '_2') and k[0] != '_'}
S = SA/'SpeedAudio'; rep = json.loads((LANE.parents[3]/'speed/tools/speed-audio/v030/sfx30_report.json').read_text()) if (LANE.parents[3]/'speed/tools/speed-audio/v030/sfx30_report.json').exists() else json.load(open('sfx30_report.json'))
for k, n in want.items():
    f = [S/f'{k}.wav'] if n == 1 else [S/f'{k}_{i}.wav' for i in range(1, n+1)]; [ok(x.exists(), f'missing cue {x.name}') for x in f]
print(f'brief asks for {len(want)} cue names; {len(rep)} cues shipped')
def cue(k):
    f = S/f'{k}.wav'; w = wave.open(str(f)); x = np.frombuffer(w.readframes(w.getnframes()), '<i2')/32768
    return k, f.stat().st_size, w.getframerate(), w.getnchannels(), w.getsampwidth(), 20*np.log10(np.abs(x).max()), (f.parent/(f.name+'.meta')).exists()
with ThreadPoolExecutor(4) as ex: C = list(ex.map(cue, rep))
for k, _, sr, ch, w, pk, mt in C: ok((sr, ch, w) == (48000, 1, 2), f'{k} format'); ok(pk <= -1.5, f'{k} peak {pk:.2f}'); ok(mt, f'{k} no meta')
print('highest cue peak %.2f dBFS' % max(c[5] for c in C)); T = 'tape_deck ghost_train underpass scrapheap static soundhole_reversed ghost_train_midnight static_full_storm'.split(); songs = 0
E_ = SA/'Soundscape/Encore'
def track(t):
    d = E_/t; j = json.loads((d/'song.json').read_text()); X = {k: sf.read(d/(k+'.ogg'), dtype='float32') for k in ('base', 'drive', 'lead')}
    n = {k: len(x[0]) for k, x in X.items()}; ok(set(n.values()) == {j['samples']}, f'{t} samples {n} json {j["samples"]}'); ok(all(x[1] == 48000 and x[0].shape[1] == 2 for x in X.values()), f'{t} format'); ok(80 <= j['samples']/48000 <= 130, f'{t} length')
    ok(abs(j['bars']*4*60/j['bpm']*48000-j['samples']) < 1, f'{t} not whole bars'); ok(j['id'] == t, f'{t} id'); [ok((d/(f+'.meta')).exists(), f'{t}/{f} meta') for f in ('base.ogg', 'drive.ogg', 'lead.ogg', 'song.json')]; ok((E_/(t+'.meta')).exists(), f'{t} folder meta')
    s = sum(x[0] for x in X.values()); return f'{t:21s} {j["bpm"]} bpm {j["bars"]} bars {j["samples"]/48000:6.1f} s  LUFS '+' '.join(f'{lufs(x[0])[0]:.1f}' for x in X.values())+f'  sum {lufs(s)[0]:.1f}  peak at game volume {20*np.log10(.51*np.abs(s).max()):.1f} dBFS', sum(f.stat().st_size for f in d.iterdir())
with ThreadPoolExecutor(3) as ex:
    for l, m in ex.map(track, T): print(l); songs += m
V = SA/'Voice030'; L = json.loads((V/'lines.json').read_text())['lines']; ids = {l['id'] for l in L}; have = {f.stem for f in V.glob('*.ogg')}; ok(ids == have, f'voice mismatch {ids^have}'); ok(len(ids) == len(L), 'duplicate voice ids')
for l in L:
    i = sf.info(V/(l['id']+'.ogg')); ok(i.channels == 1 and i.samplerate in (24000, 48000), l['id']+' format'); ok(abs(i.duration-l['seconds']) < .02, l['id']+' seconds'); ok('\u2014' not in l['text'] and '\u2013' not in l['text'], l['id']+' dash'); ok((V/(l['id']+'.ogg.meta')).exists(), l['id']+' meta')
g = {}; 
for f in list(S.glob('*.meta'))+list(E_.rglob('*.meta'))+list(V.glob('*.meta')): u = re.search(r'guid: (\w{32})', f.read_text()); ok(u, f'{f.name} no guid'); u and (ok(u[1] not in g, f'guid twice: {f.name} {g.get(u[1])}'), g.__setitem__(u[1], f.name))
v = sum(f.stat().st_size for f in V.iterdir()); s = sum(c[1] for c in C); print(f'{len(L)} voice lines; MB: songs {songs/1e6:.2f} cues {s/1e6:.2f} voices {v/1e6:.2f} total {(songs+s+v)/1e6:.2f}')
r = [sf.read(E_/(k+'.ogg'), dtype='float32')[0] for k in ('club', 'drive', 'rafters')]; print("today's score, balance lap 1:", ear.balance(r[0]).round(1), 'lap 3:', ear.balance(sum(r)).round(1)); print('Tape Deck, balance lap 1:    ', ear.balance(sf.read(E_/'tape_deck/base.ogg', dtype='float32')[0]).round(1))
print('PROBLEMS:' if bad else 'no problems'); [print('  ', m) for m in bad]
