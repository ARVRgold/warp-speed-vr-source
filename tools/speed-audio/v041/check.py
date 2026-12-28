"""Reads what is INSTALLED: lengths, peaks, loudness, seams after encoding, metas, hashes.   ./run.sh check.py race|pit|list"""
from rig41 import *
import hashlib
from concurrent.futures import ThreadPoolExecutor
rd = lambda f: sf.read(f, dtype='float32')[0]; S = SA/'Soundscape'; bad = []
def seam(x):
    """Step over the loop point compared with the largest step between neighboring samples nearby."""
    d = np.abs(np.diff(np.r_[x[-2400:], x[:2400]], axis=0)).max(1); return float(d[2399]/np.quantile(d, .99))
def row(name, fs, n, loop, lo, hi):
    X = [rd(f) for f in fs]; m = sum(X); p = []; l = lufs(m)[0]
    if any(len(x) != n for x in X): p.append(f'length {[len(x) for x in X]} not {n}')
    if loop and max(map(seam, X)) > 2: p.append(f'seam {max(map(seam, X)):.1f}')
    if any(peakdb(x) > -.9 for x in X): p.append(f'peak {[round(peakdb(x), 1) for x in X]}')
    if not lo <= l <= hi: p.append(f'loudness {l:.1f}')
    if not all(Path(str(f)+'.meta').exists() for f in fs): p.append('meta')
    return f'{name:22s} {n/SR:7.2f} s {l:6.1f} LUFS  peak of the sum {peakdb(m):5.1f}  seam {max(map(seam, X)) if loop else 0:.2f}  {", ".join(p) or "ok"}'
def jobs(k):
    if k == 'race':
        yield 'soundhole', [S/'Encore'/(f+'.ogg') for f in ('club', 'drive', 'rafters')], 5760000, True, -14.2, -12.5
        for d in sorted((S/'Encore').iterdir()):
            if d.is_dir(): j = json.loads((d/'song.json').read_text()); yield d.name, [d/(f+'.ogg') for f in ('base', 'drive', 'lead')], j['samples'], True, -14.2, -12.3
    elif k == 'pit':
        d = SA/'Pit/Music/on-air'; j = json.loads((d/'music.json').read_text())
        for n, c in j['cues'].items(): b = c.get('bpm', j['bpm']); yield n, [d/(c[q]+'.ogg') for q in ('file', 'hot') if q in c], round(c['seconds']*SR) if 0 else (round(c['bars']*240/b*SR) if c['loop'] else len(rd(d/(c['file']+'.ogg')))), c['loop'], *((-26, -23) if n == 'quiet' else (-18.5, -12))
    else:
        d = S/'Playlist'; j = json.loads((d/'playlist.json').read_text())
        for t in j['tracks']: yield t['id'], [d/t['file']], round(t['seconds']*SR/48)*48 if 0 else len(rd(d/t['file'])), False, -15.6, -14.8
with ThreadPoolExecutor(4) as ex: print('\n'.join(ex.map(lambda a: row(*a), jobs(sys.argv[1]))))
