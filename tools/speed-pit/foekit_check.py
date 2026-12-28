"""foekit_check: reads foe.bytes, foe.json, skin.png back from disk and tells what is wrong.   python foekit_check.py <folder> [fly]"""
import json
import os
import struct
import sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from foekit_anim import globals_, skin
from foekit_need import need


class FoeFile:
    """A foe read from its folder, independent of the kit that wrote it."""
    def __init__(self, where):
        self.where = where; b = open(os.path.join(where, 'foe.bytes'), 'rb').read(); mg, ver, V, I, B, C, z = struct.unpack_from('<7I', b, 0); assert mg == 0x46544950 and ver == 1 and z == 0, 'header'; o = 28; dt = np.dtype([('p', '<f4', 3), ('n', '<f4', 3), ('t', '<f4', 2), ('c', 'u1', 4), ('b', 'u1', 4), ('w', 'u1', 4)]); v = np.frombuffer(b, dt, V, o); o += 44 * V; self.P, self.N, self.UV, self.C, self.B, self.W = v['p'].astype(float), v['n'].astype(float), v['t'].astype(float), v['c'], v['b'].astype(int), v['w'].astype(int)
        self.F = np.frombuffer(b, '<u4', I, o).reshape(-1, 3).astype(np.int64); o += 4 * I; self.bones, self.parent, lp, lr = [], [], [], []
        for _ in range(B): self.bones.append(b[o:o + 24].rstrip(b'\0').decode()); q = struct.unpack_from('<i7f', b, o + 24); self.parent.append(q[0]); lp.append(q[1:4]); lr.append(q[4:]); o += 56
        self.bind = globals_(np.array(lr)[None], np.array(lp)[None], np.ones((1, B, 3)), self.parent)[0]; self.inv = np.linalg.inv(self.bind); self.clips = {}
        for _ in range(C):
            n = b[o:o + 24].rstrip(b'\0').decode(); T, fl, F, E = struct.unpack_from('<fIII', b, o + 24); o += 40; a = np.frombuffer(b, '<f4', F * B * 10, o).reshape(F, B, 10).astype(float); o += 40 * F * B; ev = []
            for _ in range(E): ev.append((struct.unpack_from('<f', b, o)[0], b[o + 4:o + 24].rstrip(b'\0').decode())); o += 24
            self.clips[n] = dict(T=T, loop=bool(fl & 1), a=a, ev=ev, M=globals_(a[..., :4], a[..., 4:7], a[..., 7:], self.parent))
        assert o == len(b), 'size: %d left over' % (len(b) - o); self.j = json.load(open(os.path.join(where, 'foe.json')))

    def pose(self, clip, f): c = self.clips[clip]; return skin(self.P, self.B, self.W / 255., c['M'][min(f, len(c['M']) - 1)], self.inv)

    def at(self, clip, t):
        """Frame index of a time."""
        c = self.clips[clip]; return int(round(t / c['T'] * (len(c['a']) - 1)))


def inside(j, M, P, grow):
    """Which points lie in the hit shapes (posed by M), made `grow` meters larger."""
    ok = np.zeros(len(P), bool)
    for bones, h in [(M, h) for h in j['hit']]:
        q = np.c_[P, np.ones(len(P))] @ np.linalg.inv(bones[h['_i']]).T; q = q[:, :3] - h['at']; s = h['size']
        if h['shape'] == 'sphere': ok |= np.linalg.norm(q, axis=1) < s[0] + grow
        elif h['shape'] == 'capsule': y = np.clip(q[:, 1], -max(s[1] / 2 - s[0], 0), max(s[1] / 2 - s[0], 0)); q = q.copy(); q[:, 1] -= y; ok |= np.linalg.norm(q, axis=1) < s[0] + grow
        else: ok |= (np.abs(q) < np.array(s) / 2 + grow).all(1)
    return ok


def check(where, ground=True, quiet=False):
    f = FoeFile(where); j = f.j; bad, note = [], []; id = j['id']; size = j['size']; T = len(f.F); hp = j['stats'].get('hp', 100); lo, hi, tx = (1500, 2500, 512) if hp <= 30 else (4000, 7000, 1024) if hp <= 260 and size < 2.6 else (9000, 14000, 2048) if hp <= 3000 else (9000, 24000, 2048)
    if T > hi: bad.append('%d triangles, budget %d' % (T, hi))
    if T < lo: note.append('%d triangles, could use %d to %d' % (T, lo, hi))
    im = Image.open(os.path.join(where, 'skin.png')); im.load()
    if im.mode != 'RGBA' or im.size[0] != im.size[1] or im.size[0] > tx: bad.append('skin %s %s, allowed %d' % (im.mode, im.size, tx))
    if not (np.isfinite(f.P).all() and np.isfinite(f.N).all() and all(np.isfinite(c['a']).all() for c in f.clips.values())): bad.append('numbers that are not finite')
    if f.F.max() >= len(f.P) or f.B.max() >= len(f.bones): bad.append('index out of range')
    if len(f.bones) > 48: bad.append('%d bones' % len(f.bones))
    if any(p >= i for i, p in enumerate(f.parent)): bad.append('a parent after its child')
    if (f.W.sum(1) != 255).any(): bad.append('weights do not add up to 255')
    if f.UV.min() < 0 or f.UV.max() > 1: bad.append('uv outside 0..1')
    # winding, closed surface, hull
    P, F = f.P, f.F; n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); a = np.linalg.norm(n, axis=1); vn = f.N[F].sum(1); wrong = ((n * vn).sum(1) < 0) & (a > 1e-9); w = a[wrong].sum() / a.sum()
    if w > .01: bad.append('%.1f %% of the surface is wound the wrong way' % (w * 100))
    u, inv = np.unique(np.round(P / 1e-5), axis=0, return_inverse=True); inv = inv.ravel(); G = inv[F]; e = np.concatenate([G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; k1, k2 = e[:, 0] * len(u) + e[:, 1], e[:, 1] * len(u) + e[:, 0]; op = ~np.isin(k1, k2)
    if op.mean() > .02: bad.append('%.1f %% open edges: holes in the ink hull' % (op.mean() * 100))
    elif op.any(): note.append('%d open edges' % op.sum())
    m = np.zeros((len(u), 3)); np.add.at(m, inv, f.N); m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); tear = ((m[inv] * f.N).sum(1) < .97).mean()
    if tear > .01: bad.append('%.1f %% of the points have split normals: the hull tears' % (tear * 100))
    # clips
    clips, points, bones = need(id)
    for c in clips:
        if c not in f.clips: bad.append('clip missing: ' + c)
    for p in points:
        if p not in j['points']: bad.append('point missing: ' + p)
    for b in bones:
        if b not in f.bones: bad.append('bone missing: ' + b)
    for h in j['hit']: h['_i'] = f.bones.index(h['bone']) if h['bone'] in f.bones else bad.append('hit on unknown bone ' + h['bone']) or 0
    for p in j['points'].values():
        if p['bone'] not in f.bones: bad.append('point on unknown bone ' + p['bone'])
    if j['aim'] and j['aim'] not in f.bones: bad.append('aim bone')
    if not 2 <= len(j['hit']) <= 8: bad.append('%d hit shapes, 2 to 8 are allowed' % len(j['hit']))
    if 'idle' in f.clips:
        I0 = f.pose('idle', 0); jump = lambda A, B: np.percentile(np.linalg.norm(A - B, axis=1), 98) / size                       # noqa: E731
        free = ('hang', 'sleep', 'die', 'spawn', 'flail', 'up', 'run', 'open', 'shut', 'hidden', 'opened', 'carry', 'squeeze', 'split', 'crash', 'guard', 'play', 'whirl', 'down')
        for c, d in f.clips.items():
            A, B = f.pose(c, 0), f.pose(c, 999)
            lim = dict(spawn=(0, 1.2), hurt=(.2, .3), stun=(1, 2), taunt=(.8, 1.5), die=(.6, 1.4)).get(c)
            if lim and not lim[0] - .01 <= d['T'] <= lim[1] + .01: (note if size >= 4 else bad).append('%s lasts %.2f s, FORMATS allows %.1f to %.1f' % (c, d['T'], *lim))
            if len(d['a']) < 2: bad.append(c + ': one frame')
            if d['loop'] and jump(A, B) > .004: bad.append(c + ': the loop does not close')
            if c.startswith('do_'):
                t = 'tell_' + c[3:]
                if t in f.clips and jump(A, f.pose(t, 999)) > .12: bad.append('%s does not start where %s ends (%.2f)' % (c, t, jump(A, f.pose(t, 999))))
                if jump(B, I0) > .12: note.append('%s does not end near idle (%.2f)' % (c, jump(B, I0)))
                if not any(x[1] in ('strike', 'fire', 'land') for x in d['ev']): bad.append(c + ': no strike, fire or land event')
            elif c.split('_')[0] not in free and jump(A, I0) > .12: note.append('%s starts away from idle (%.2f)' % (c, jump(A, I0)))
            if c.startswith('tell_'):
                q = max(jump(f.pose(c, k), I0) for k in range(len(d['a'])))
                if q < .16: note.append('%s is small: moves %.2f of the size, be bigger' % (c, q))
                if d['T'] < .5: note.append('%s lasts %.2f s, 0.5 is the least' % (c, d['T']))
            for t, x in d['ev']:
                if t > d['T'] + 1e-3: bad.append('%s: event %s after the end' % (c, x))
        # hit shapes
        ok = inside(j, f.clips['idle']['M'][0], I0, .05 + .02 * size); main = f.B[np.arange(len(P)), f.W.argmax(1)]
        if ok.mean() < .97:
            c = sorted(((np.sum(~ok & (main == b)), f.bones[b]) for b in set(main[~ok])), reverse=True)[:6]; (bad if ok.mean() < .85 else note).append('hit shapes miss %.0f %% of the points: %s' % (100 - ok.mean() * 100, ', '.join('%s %d' % (b, k) for k, b in c)))
        # floor and stride
        if ground:
            for c in ('idle', 'move'):
                if c not in f.clips: continue
                y = np.array([f.pose(c, k)[:, 1].min() for k in range(len(f.clips[c]['a']))])
                if y.min() < -.02 * size - .005: bad.append('%s sinks %.3f m into the floor' % (c, -y.min()))
                if y.min() > .02 * size + .005: bad.append('%s floats %.3f m above the floor' % (c, y.min()))
            if 'move' in f.clips and j['stride']:
                d = f.clips['move']; X = np.array([f.pose('move', k) for k in range(len(d['a']))]); v = np.diff(X, axis=0) * (len(X) - 1) / d['T']; y = np.maximum(X[1:, :, 1], X[:-1, :, 1]); on = y < y.min() + .012 * size + .004; vz = -np.median(v[..., 2][on]); want = j['stride'] / d['T']; note.append('move: %.2f m/s from stride, feet slide back at %.2f' % (want, vz))
                if abs(vz - want) > .25 * want: bad.append('stride does not match the feet')
    if not quiet:
        lo_, hi_ = P.min(0), P.max(0); print('CHECK %s: %d vertices, %d triangles, %d bones, %d clips, skin %d, box x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % ((id, len(P), T, len(f.bones), len(f.clips), im.size[0]) + sum([(lo_[i], hi_[i]) for i in range(3)], ())))
        for x in note: print('   note  ' + x)
        for x in bad: print('   BAD   ' + x)
        if not bad: print('   all good')
    return not bad


if __name__ == '__main__': sys.exit(0 if check(sys.argv[1], 'fly' not in sys.argv) else 1)
