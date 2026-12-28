"""No two songs may share a riff shape, a drum pattern and a tempo. Compares every pair of songs from the scores (nothing is rendered)."""
import songs_a, songs_b, songs_c, songs_d, floor4; from rig41 import *
from collections import Counter
def look(s):
    g = next((p for p in s.parts if p.name in ('gtrL', 'twang') and p.lead), None); R = Counter(); D = Counter(); d = {}
    for b, l, m, sh in (g.lead if g else []): d.setdefault(int(b//4), []).append((round(b % 4, 2), m))
    for v in d.values(): R[tuple((t, m-v[0][1]) for t, m in v)] += 1
    k = next(p for p in s.parts if p.inst == 'kit').kit; e = {}
    for h in k.hits:
        q = h[0]/s.beat; q = round(q*4)/4
        if h[1] in ('kick', 'snare', 'rimshot', 'floor') and h[2] > .4: e.setdefault(int(q//4), set()).add((h[1].replace('rimshot', 'snare'), q % 4))
    for v in e.values(): D[tuple(sorted(v))] += 1
    return s.bpm, {k for k, _ in R.most_common(6) if len(k) > 2}, {k for k, _ in D.most_common(3)}
S = {**{k: f for k, f in TUNES.items()}, **{'on air '+k: f for k, f in floor4.CUES.items() if k not in ('clear', 'sting', 'pickup', 'down', 'start', 'win', 'quiet')}}
L = {k: look(f()) for k, f in S.items()}; n = list(L); r3 = r2 = 0
for i, a in enumerate(n):
    for b in n[i+1:]:
        A, B = L[a], L[b]; t, r, d = A[0] == B[0], A[1] & B[1], A[2] & B[2]; r3 += bool(t and r and d)
        if r or (t and d): r2 += 1; print(f'{a} / {b}: tempo {"same" if t else "differs"}, shared riff bars {len(r)}, shared drum bars {len(d)}')
print(len(n), 'pieces;', r3, 'pairs share all three')
