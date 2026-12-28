"""Checks the files as shipped (decoded again): lengths to the sample, seams, peaks of every layer sum, loudness, metas, size.  ./music_run.sh music_verify.py"""
from music_lib import *
from concurrent.futures import ProcessPoolExecutor
def rd(p): return sf.read(p, dtype='float32', always_2d=True)[0]
def job(a):
    slug, name, c, bpm = a; d = OUT/slug; bad = []; fs = [c['file']]+([c['hot']] if 'hot' in c else [])+c.get('_stems', []); X = [rd(d/(f+'.ogg')) for f in fs]; n = round(c['bars']*4*60/bpm*SR) if c['loop'] else None
    for f, x in zip(fs, X):
        if sf.info(d/(f+'.ogg')).samplerate != SR or x.shape[1] != 2: bad.append(f'{f} format')
        if n and len(x) != n: bad.append(f'{f} {len(x)} samples, want {n}')
        if not np.isfinite(x).all(): bad.append(f'{f} not finite')
        if not n and np.abs(x[-480:]).max() > .003: bad.append(f'{f} tail cut')
        if n:
            m = np.r_[x[-4800:], x[:4800]].mean(1); st = np.abs(np.diff(m)); q = st[4797:4803].max()
            if q > max(.02, 1.5*np.quantile(st, .999)): bad.append(f'{f} seam click {q:.3f}')
    s = 0; pk = -99
    for x in X: s = s+x; pk = max(pk, peakdb(s), peakdb(x))
    if pk > -1: bad.append(f'peak {pk:.2f}')
    if n is None and np.argmax(np.abs(s).max(1) > .02) > .01*SR: bad.append('late start')
    l, m = lufs(s); return f'{slug}/{name:9s} {l:6.1f} LUFS mom {m:6.1f} pk {pk:5.2f}', bad
if __name__ == '__main__':
    J = []; allb = []
    for d in sorted(OUT.iterdir()):
        if not d.is_dir(): continue
        j = json.loads((d/'music.json').read_text()); cs = dict(j['cues']); used = {f for c in cs.values() for f in (c['file'], c.get('hot')) if f}
        extra = {p.stem for p in d.glob('*.ogg')}-used; allb += [f'{d.name}: unused {extra}'] if extra else []
        if 'stems' in j: st = j['stems']; cs = {k: v for k, v in cs.items() if k not in st}; cs['song'] = dict(file=st[0], bars=j['cues'][st[0]]['bars'], loop=True, _stems=st[1:])
        J += [(d.name, k, c, c.get('bpm', j['bpm'])) for k, c in cs.items()]
    with ProcessPoolExecutor(4) as ex:
        for l, b in ex.map(job, J): print(l, b or ''); allb += b
    fs = [p for p in OUT.rglob('*') if p.suffix != '.meta']; g = [re.search('guid: (.*)', Path(str(p)+'.meta').read_text())[1] for p in fs if Path(str(p)+'.meta').exists()]
    print(f'{len(J)} cues, {sum(p.suffix == ".ogg" for p in fs)} files, {sum(p.stat().st_size for p in fs if p.is_file())/1e6:.2f} MB; metas {len(g)}/{len(fs)}, unique {len(set(g)) == len(g)}; problems: {allb or "none"}')
