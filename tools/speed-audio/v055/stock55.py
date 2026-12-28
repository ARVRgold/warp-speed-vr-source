"""Who quotes TAKE IT BACK?  Reads the scores (nothing is rendered): bars in which any part plays the riff (E . E E' . D B, or its answer G . A . E) or the hook of the chorus.
./v041/run.sh ../v055/stock55.py [floor10 ...]     (reads the scores in v050 and older; the new cues are checked by old55.py --parse and home55.py --parse)"""
import sys; from pathlib import Path
from kit55 import *
import importlib
# as (8th note, half steps over the root); 4 of 5 must be there, in time, in any key, in minor or major, at normal, half or double speed
R_ = [(0, {0}), (2, {0}), (3, {12, 0}), (5, {10, 9}), (6, {7})]; A_ = [(0, {3, 5}), (2, {5, 7}), (4, {0})]; H_ = [(0, 0), (2, 0), (3, 2), (5, 0), (6, -3), (8, -5)]
def has(ns, b, want, root=None):
    """ns {8th: set of midi}; want [(8th, {intervals})]"""
    first = ns.get(b)
    if not first: return None
    for r in ({m-min(want[0][1]) for m in first} if root is None else {root}):
        if all(any((m-r) in w or (m-r) % 12 in {q % 12 for q in w} for m in ns.get(b+q, ())) for q, w in want): return r
    return None
def ears(m):
    """organs and sequencer basses keep no list of notes: from here on they do"""
    for n in ('organ', 'orgn', 'bass'):
        f = getattr(m, n, None)
        if f is None or getattr(f, 'ears', False): continue
        def g(s, *a, _f=f, **k):
            q = len(s.parts); r = _f(s, *a, **k); L = []
            for x in [*a, *k.values()]:
                if isinstance(x, list) and x and isinstance(x[0], tuple):
                    if len(x[0]) in (3, 4) and isinstance(x[0][1], str): L += [(b, l, mm, 'n') for e in x for b, l, mm, _ in ML.notes(e[1], e[0], e[2] if len(e) == 4 else .5, e[-1])]
                    elif len(x[0]) == 4 and all(isinstance(v, (int, float)) for v in x[0][:3]): L += [(b, l, mm, 'n') for b, l, mm, _ in x]
            for p in s.parts[q:]:
                if L and not getattr(p, 'lead', None): p.lead = L
            return r
        g.ears = True; setattr(m, n, g)
def scan(s):
    bars_, hook_ = set(), set(); who = set(); n = s.bars if s.loop else int(s.L/(4*s.beat))
    for p in s.parts:
        lead = getattr(p, 'lead', None)
        if not lead: continue
        for sp in (1, .5, 2):
            ns = {}
            for b, l, m, *_ in lead: ns.setdefault(round(b*2/sp, 2), set()).add(int(m))
            for b in list(ns):
                if b % 1: continue
                r = has(ns, b, R_)
                if r is not None and len({x for q, w in R_ for x in ns.get(b+q, ())}) >= 3 and ns.get(b+1, set()).isdisjoint({r+10, r+7}) and not any(ns.get(b+q, set())-ns.get(b, set())-{r+12} for q in (1,)): bars_.add(int(b*sp//8)); who.add(p.name.rstrip('LR'))
                h = has(ns, b, [(q, {d}) for q, d in H_[:5]])
                if h is not None: hook_ |= {int(b*sp//8), int(b*sp//8)+1}; who.add(p.name.rstrip('LR'))
    return n, sorted(bars_), sorted(hook_), who
FL = dict(floor1=('pit', 'lost-and-found'), floor2=('pit', 'death-by-catering'), floor3=('pit', 'dead-air'), floor4=('v041', 'on-air'), floor5=('v050', 'deep-cuts'), floor6=('v050', 'space-bar'), floor7=('v050', 'dead-on-tour'), floor8=('v050', 'heavy-medieval'), floor9=('v050', 'block-party'), floor10=('v050', 'home-sweet-home'))
if __name__ == '__main__':
    for f in [a for a in sys.argv[1:] if a[0] != '-'] or FL:
        d, slug = FL[f]; J = json.loads((SA/'Pit/Music'/slug/'music.json').read_text()); print(f'== {slug}')
        if d == 'pit': m = importlib.import_module('music_'+f); C = {k.split('/')[-1]: v for k, v in ML.CUES.items() if (k[0] if isinstance(k, tuple) else k).startswith(slug)}
        else: m = importlib.import_module(f); C = m.CUES
        ears(m); ears(ML)
        for k, fn in C.items():
            fn = fn[0] if isinstance(fn, (tuple, list)) else fn
            try: s = fn()
            except Exception as e: print('  ', k, 'ERR', repr(e)[:90]); continue
            s.loop = getattr(s, 'loop', True); n, b, h, who = scan(s)
            if b or h: print(f'   {k:12s} {s.L:6.1f} s {n:3d} bars, riff in {len(b):2d} {b if len(b) < 14 else "nearly all"}, hook in {len(h):2d} {h if len(h) < 14 else ""}  {",".join(sorted(who))}')
            else: print(f'   {k:12s} {s.L:6.1f} s {n:3d} bars, -')
