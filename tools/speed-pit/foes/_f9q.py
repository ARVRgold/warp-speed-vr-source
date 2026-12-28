"""Numbers of KING CONGA (lane F9): are his hands on the roofs, his finger at the player, his eye in the window, his hooks at most 6 m apart?
python foes/_f9q.py"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))                               # noqa: E401,E702
import numpy as np
import foekit_check as fc
import foe_look as fl
f = fl.FoeFile(os.path.join(fl.WORK, 'kingconga')); j = f.j


def at(clip, t, n): p = j['points'][n]; B = f.clips[clip]['M'][f.at(clip, t), f.bones.index(p['bone'])]; return B[:3, :3] @ np.array(p['at']) + B[:3, 3]


r1 = lambda v: ' '.join('%6.1f' % x for x in v)                                                                                   # noqa: E731
print('clip a', f.clips['sit']['a'].shape)
for c, t, s in (('druml', .30, -1), ('restl', .4, -1), ('drumr', .30, 1), ('restr', .4, 1), ('drumb', .35, -1), ('restb', .4, 1), ('tapl', .16, -1), ('tapr', .16, 1), ('dance', 0., -1), ('dance', .5, 1), ('dance', 1., -1), ('dance', 1.5, 1)):
    C = np.array([17 * s, 24, 12.]); k = (1, 2, 3) if s < 0 else (4, 5, 6); q = [at(c, t, 'nail%d' % i) for i in k]; print('%-6s %.2f  from the middle of the roof: %s   above it: %s' % (c, t, ' '.join('%4.1f' % np.hypot(*(v - C)[[0, 2]]) for v in q), ' '.join('%4.1f' % (v - C)[1] for v in q)))
print('finger tip (0, 12, 20):', r1(at('finger', 0, 'finger')), '|', r1(at('finger', 1, 'finger')), '| offer end', r1(at('offer', 2.4, 'finger')))
print('palm (0, 11, 20):', r1(at('palm', 0, 'palm')), ' drop:', r1(at('reach', 1.9, 'palm'))); print('peek eyeR (0, 0, 0):', r1(at('peek', 1, 'eyeR')), '|', r1(at('peek', 3, 'eyeR'))); print('sit eyes, mouth:', r1(at('sit', 0, 'eyeL')), '|', r1(at('sit', 0, 'mouth')))
N = sum(k.startswith('hook') for k in j['points'])
for c, t in (('cling', 0.), ('cling', 1.5), ('climb', .6), ('climb', 1.8)):                                                       # the widest step one has to take between rings from the heel to all others
    q = np.array([at(c, t, 'hook%d' % i) for i in range(1, N + 1)]); D = np.linalg.norm(q[:, None] - q[None], axis=2); got = [0]; w = []
    while len(got) < N: rest = [i for i in range(N) if i not in got]; a, b = min(((a, b) for a in got for b in rest), key=lambda e: D[e]); got.append(b); w.append((D[a, b], a + 1, b + 1))
    print('%-6s %.1f %d hooks, widest steps: %s   bow to hook14 %.1f' % (c, t, N, ' '.join('%d-%d %.1f' % (a, b, d) for d, a, b in sorted(w)[::-1][:4]), np.linalg.norm(at(c, t, 'bow') - q[13])))
q = [at('cling', 0, 'hook%d' % i) for i in range(1, 15)]; print('hooks in cling:', ' | '.join(r1(v) for v in q)); print('perches in cling:', ' | '.join(r1(at('cling', 0, 'perch%d' % i)) for i in range(1, 6)), '| bow', r1(at('cling', 0, 'bow')))
print('hands on the wall (9.5):', ' | '.join(r1(at('cling', 0, 'nail%d' % i)) for i in range(1, 7)))
u = [at('climb', t, 'handL')[1] for t in (0., .3, .6, .9, 1.2)]; print('climb: planted hand sinks', ' '.join('%.2f' % (b - a) for a, b in zip(u[:-1], u[1:])), 'per .3 s (1.13 = grips the wall)')
v = [at('climb', t, 'nail2')[1] for t in np.linspace(0, 2.4, 9)]; print('bow in bind to weak finger hits: more than 5 m?', min(np.linalg.norm(at(c, .4, 'nail%d' % i) - at(c, .4, 'bow')) for c in ('restl', 'restr', 'restb') for i in ((1, 2, 3) if c != 'restr' else (4, 5, 6))))
