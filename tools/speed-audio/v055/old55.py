"""Levels 0 to 3 get a hook of their own. Every bar that has the shape of TAKE IT BACK (call E . E E' . D B . , answers G . A . E and G . A . B - D), in any key and on any
instrument, is written again with the hook of the level; drums, form, tempo, lengths and all other bars stay as they were. boss3 and win keep the theme.
./v041/run.sh ../v055/old55.py <slug>[/cue ...] [--dry] | --parse        writes to the lane folder, never into Assets (that is install55.py)"""
import sys, importlib; from pathlib import Path
PIT = not any(q in ' '.join(sys.argv) for q in ('on-air', '--parse', 'build55'))
if PIT:      # levels 0 to 2 were made before the later kits, which change the drum room for everybody: here they stay out
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'pit')); import music_lib as ML; from music_lib import *
    LANE55 = Path('/home/you/ashfall/campaign/speed/v055/music'); FL = {'floor1': ('pit', 'lost-and-found'), 'floor2': ('pit', 'death-by-catering'), 'floor3': ('pit', 'dead-air')}; MIX55 = LANE55/'cache'
else:
    from kit55 import *
    from stock55 import scan, ears, FL
    MIX55 = R41.MIX
from put55 import put55
NEW = {'lost-and-found': ('E2! E2 . G2 . E2 A2 .', 'A#2! . A2 . G2! - E2 .', 'A#2! . A2 . B2! - D3 -'),              # a limping blue-note riff for the junk yard
       'death-by-catering': ('E2! F#2 G2 . B2 - A#2 .', 'A2! . G2 . F#2! - E2 .', 'A2! . G2 . F#2! - D#2 -'),        # a spy who surfs
       'dead-air': ('E2! E2 E2 . A#2! - F2 -', 'E2! E2 E2 . D3! - B2 .', 'E2! E2 E2 . B2! - D#3 -'),                  # dot dot dot, dash, dash
       'on-air': ('E2! - - E2 B2! - C#3 B2', 'A2! - - A2 E3! - D#3 B2', 'A2! - - A2 C#3! - B2 -')}                   # arms wide open
OWN = {'lost-and-found/mosh': ('E2! E2 . B2 . C#3 B2 .', 'A2! A2 . A2 B2 . E2 .', 'A2! A2 . A2 B2 . C#3 B2')}      # the summer hit is in major
CUES55 = {'lost-and-found': 'crawl crawl2 fight1 fight2 arena mini boss2 mosh', 'death-by-catering': 'crawl crawl2 fight1 fight2 arena mini boss1 boss2 sushi', 'dead-air': 'crawl crawl2 fight1 fight2 arena mini boss1 boss2', 'on-air': 'crawl fight1 arena'}
TK = re.compile(r'^([A-G][#b]?)(\d)([A-Za-z]?)(.*)$'); PC = 'C C# D D# E F F# G G# A A# B'.split(); QUAL = {4: 'w', 9: 'w', 11: 'w', 1: 'w', 6: 'M', 8: 'M', 3: 'M'}; ROOTFOR = {3: 11, 6: 2, 8: 4}
HITS = []
VAR = {'E2! E2 E2 E3 E2 D3 B2 E2': 'E2! E2 E2 G2 E2 E2 A2 E2', 'G2! G2 A2 A2 E2! E2 F2 F2': 'A#2! A#2 A2 A2 G2! E2 F2 F2',      # the same riff with its holes filled in (the van spins)
       'E1n! E1n E1n E2n E1n D2n B1n E1n': 'E1n! E1n E1n G1n E1n E1n A1n E1n', 'G1n! G1n A1n A1n E1n! E1n F1n F1n': 'A#1n! A#1n A1n A1n G1n! E1n F1n F1n'}
def shape(b):
    """-> (which bar of the hook, midi of the root, letter) or None"""
    P = [TK.match(t) for t in b]; M = [midi(p[1]+p[2]) if p else None for p in P]
    if M[0] is None or M[2] is None or M[1] is not None or b[1] not in '.-': return None
    d = [None if m is None else m-M[0] for m in M]; k = P[0][3]
    if d[2] == 0 and d[3] in (12, 0) and d[4] is None and d[5] in (10, 9, -2, -3) and d[6] in (7, -5) and d[7] is None: return 0, M[0], k, 8
    if d[2] == 0 and d[3] == 12 and all(v is None for v in d[4:]): return 0, M[0], k, 4
    if d[2] == 0 and d[3] == 0 and k == 'k' and all(v is None for v in d[4:]): return 0, M[0], k, 4
    if d[2] == 2 and d[3] is None and d[5] is None and d[7] is None:
        if d[4] in (-3, 9) and (d[6] is None or d[6] == d[4]): return 1, M[0]-3, k, 8
        if d[4] in (-5, 7) and d[6] is None: return 1, M[0]-5, k, 8
        if d[4] == 4 and d[6] in (7, None): return 2, M[0]-3, k, 8
        if d[4] == 4 and d[6] == 2: return 2, M[0]-5, k, 8
        if all(v is None for v in d[3:]): return 1, M[0]-3, k, 4
    return None
def lead_(b):
    """the tune that rode on the major riff of level 3 gets the new rhythm, its notes stay"""
    P = [TK.match(t) for t in b]; M = [midi(p[1]+p[2]) if p else None for p in P]
    if M[0] is None: return None
    return [b[0], '-', '-', b[2], b[3]+'!', '-', b[5], b[6]] if [None if m is None else m-M[0] for m in M] == [0, None, 0, 4, None, 2, 0, None] else None
def spell(m): return f'{PC[m % 12]}{m//12-1}'
def translate(text, N, joy=False):
    out = []
    for q in text.split('|'):
        b = q.split()
        if len(b) != 8: out.append(q.strip()); continue
        if ' '.join(b) in VAR: HITS.append(0); out.append(VAR[' '.join(b)]); continue
        r = shape(b)
        if r is None: l = lead_(b) if joy else None; out.append(' '.join(l or b)); continue
        w, root, k, n = r; new = []; HITS.append(w)
        for i, t in enumerate(N[w].split()):
            p = TK.match(t)
            if i >= n and n == 4: new.append('.'); continue
            if not p: new.append(t); continue
            iv = midi(p[1]+p[2])-40; m = root+iv; kk = k
            if k in ('w', 'M', 's', 'z', 'j') and k: pc = (4+iv) % 12; m = m if pc not in ROOTFOR else m-((pc-ROOTFOR[pc]) % 12); kk = 'M' if pc in ROOTFOR or pc in (0, 2, 5, 7, 10) else QUAL.get(pc, 'M')
            new.append(spell(m)+kk+('!' if '!' in p[4] else ''))
        if n == 4: new = new[:4]+['.']*4
        out.append(' '.join(new))
    return ' | '.join(out)


# ------------------------------------------------------------------ every door through which a line of music comes in
ON = [None, False]
def tr_(t): return translate(t, ON[0], ON[1]) if ON[0] and isinstance(t, str) else t
def doors(mods):
    import songlib; Cs = [songlib.Part]+([] if PIT else [R41.Track])
    for C in Cs:
        if getattr(C.riff, 'door', False): continue
        def riff(self, bar, text, *a, _f=C.riff, **k): return _f(self, bar, tr_(text) if (k.get('step', a[0] if a else .5)) == .5 else text, *a, **k)
        riff.door = True; C.riff = riff
    for m in mods:
        for n in ('pick2', 'notes'):
            f = getattr(m, n, None)
            if f and not getattr(f, 'door', False): g = (lambda f: lambda text, *a, **k: f(tr_(text), *a, **k))(f); g.door = True; setattr(m, n, g)
        f = getattr(m, 'organ', None)
        if f and not getattr(f, 'door', False):
            def organ(s, name, stem, level, score, *a, _f=f, **k): return _f(s, name, stem, level, [(e[0], tr_(e[1]), *e[2:]) if e[2] == .5 else e for e in score], *a, **k)
            organ.door = True; m.organ = organ
def module(slug): f, d = next((f, d) for f, (d, s) in FL.items() if s == slug); return importlib.import_module('music_'+f if d == 'pit' else f), d
FIRST = {}      # the cue functions as they were written
def build(slug, k, new=True):
    m, d = module(slug); doors([ML, m]); ON[:] = [OWN.get(f'{slug}/{k}', NEW[slug]) if new else None, slug == 'on-air']; HITS.clear()
    s = FIRST.setdefault((slug, k), ML.CUES[f'{slug}/{k}'][0] if d == 'pit' else m.CUES[k])(); s.n_ = len(HITS); return s


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x[0] != '-']
    if '--parse' in sys.argv:
        for slug, ks in CUES55.items():
            m, d = module(slug); ears(m); ears(ML)
            for k in ks.split(): old = scan(build(slug, k, False)); s = build(slug, k); n = scan(s); print(f'{slug}/{k:8s} theme in {len(old[1]):2d} bars before, {len(n[1])} {n[1]} now; {s.n_} lines written again; clashes {(ML.clashes(s) if d == "pit" else rubs(s))[:5] or "none"}')
        sys.exit()
    import traceback
    for x in a:
        slug, _, k = x.partition('/')
        for k in ([k] if k else CUES55[slug].split()):
            try:
                m, d = module(slug); out_ = LANE55/'new'/slug; out_.mkdir(parents=True, exist_ok=True)
                if d == 'pit':
                    key = f'{slug}/{k}'; f, meta_ = ML.CUES[key]; FIRST[(slug, k)] = f; ML.CUES[key] = ((lambda: build(slug, k)) if '--old' not in sys.argv else f, meta_); X, rep, s = ML.render_cue(key); ML.CUES[key] = (f, meta_); print('\n'.join(rep))
                    np.savez(MIX55/f'{slug}__{k}.npz', **{q: (np.clip(x_, -1, 1)*32767).astype(np.int16) for q, x_ in X.items()}); X = {(k if q == 'base' else k+'_'+q): x_ for q, x_ in X.items()}; Qs = {f_: 4.0 for f_ in X}
                else:
                    s = build(slug, k, '--old' not in sys.argv); X, info = R41.desk(s); X = importlib.import_module('floor4').together(X) if len(X) > 1 else X; gate(s, X, info); save(s, X); X = {(k if q == 'base' else k+'_'+q): x_ for q, x_ in X.items()}; Qs = {f_: 4.0 for f_ in X}
                if '--dry' not in sys.argv:
                    for f_, x_ in X.items(): assert len(x_) == s.N; put55(out_/(f_+'.ogg'), x_, SA/'Pit/Music'/slug/(f_+'.ogg'), Qs[f_])
            except Exception: print(slug, k, 'FAILED', traceback.format_exc()[-6000:])
            sys.stdout.flush()
