"""Before and after, one under the other:  ../v041/run.sh ../v055/pairs55.py out.png <slug>/<file>[@start,len] ...      (backup against installed, all layers of the cue together)"""
from kit55 import *
D = SA/'Pit/Music'
def get(a):
    n, _, at = a.partition('@'); slug, k = n.split('/'); e = json.loads((D/slug/'music.json').read_text())['cues'][k]; fs = [e['file']]+([e['hot']] if e.get('hot') else [])+[s['file'] for s in e.get('stems', []) or []]; t, d = (float(q) for q in at.split(',')) if at else (0, 1e4); out = []
    for w, f in (('before', lambda f: sorted((LANE55/'backup'/slug).glob(f+'.2*.ogg'))[0]), ('now', lambda f: D/slug/(f+'.ogg'))): x = sum(sf.read(f(q), dtype='float32')[0] for q in fs); out.append((f'{n} {w}', x[int(t*SR):int((t+d)*SR)]))
    return out
ear.sheet([p for a in sys.argv[2:] for p in get(a)], str(LANE55/'evidence'/sys.argv[1]), cols=1, width=1500)
