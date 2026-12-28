"""Builds the four gliders of the characters of THE PIT.
    ../speed-pit/foe.sh ../speed-gliders/build_pit_gliders.py --only flight_case [--draft] [--look]     one glider into campaign/speed/v040/gliders/kits
    /home/you/miniconda3/envs/pit/bin/python build_pit_gliders.py --install                              finished files into the game, and Speed/SpeedGliderMovers.cs"""
import argparse, hashlib, importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
IDS = ['flight_case', 'silver_service', 'umbrella_riot', 'loud_web']; SPEED = os.path.abspath(HERE + '/../../Assets/Ashfall/Integration/Playable/Speed'); STAGE = '/home/you/ashfall/campaign/speed/v040/gliders/kits'


def put(path, data):
    """A new file in its place: test copies hold hard links to the old one."""
    if os.path.exists(path) and open(path, 'rb').read() == data: return
    open(path + '.new~', 'wb').write(data); os.replace(path + '.new~', path); print('wrote', os.path.relpath(path, SPEED), len(data))


def meta(path, like):
    if os.path.exists(path + '.meta'): return
    text = open(like + '.meta').read().split('\n'); text[1] = 'guid: ' + hashlib.md5(('warp-v040-glider:' + os.path.basename(path)).encode()).hexdigest(); put(path + '.meta', '\n'.join(text).encode())


def quat(M):
    """x, y, z, w of a rotation matrix."""
    t = [1 + M[0][0] - M[1][1] - M[2][2], 1 - M[0][0] + M[1][1] - M[2][2], 1 - M[0][0] - M[1][1] + M[2][2], 1 + M[0][0] + M[1][1] + M[2][2]]; i = t.index(max(t)); a = [[t[0], M[0][1] + M[1][0], M[0][2] + M[2][0], M[2][1] - M[1][2]], [M[0][1] + M[1][0], t[1], M[1][2] + M[2][1], M[0][2] - M[2][0]],
        [M[0][2] + M[2][0], M[1][2] + M[2][1], t[2], M[1][0] - M[0][1]], [M[2][1] - M[1][2], M[0][2] - M[2][0], M[1][0] - M[0][1], t[3]]][i]; n = sum(v * v for v in a) ** .5; return [v / n for v in a]


def table():
    F = lambda v: (('%.5f' % v).rstrip('0').rstrip('.').replace('-0.', '-.') or '0') + 'f' if abs(v) > 5e-6 else '0f'                          # noqa: E731
    F_ = lambda v: F(v)[1:] if F(v).startswith('0.') else F(v)                                                                              # noqa: E731
    V = lambda v: 'new Vector3(%s)' % ', '.join(map(F_, v))                                                                                  # noqa: E731
    C = lambda h: 'new Color(%d / 255f, %d / 255f, %d / 255f, 1f)' % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))                            # noqa: E731
    o = ['#if UNITY_6000_0_OR_NEWER', '// Written by tools/speed-gliders/build_pit_gliders.py --install from the gliders\' own files: change them there, not here.', 'using UnityEngine;', '', 'namespace Ashfall.Integration.Playable.Speed', '{',
         '    /// <summary>The gliders of the characters of THE PIT (0.4.0): which part hangs on which, how it unfolds and what it does in flight.</summary>', '    static class SpeedGliderMovers', '    {', '        internal static readonly SpeedGliderModels.Kind[] Kinds =', '        {']
    for i in IDS:
        r = json.load(open('%s/%s/%s.json' % (STAGE, i, i))); names = ['Hub'] + [m['name'] for m in r['movers']]; assert names[1:3] == ['RWing', 'LWing']
        o += ['            new SpeedGliderModels.Kind', '            {', '                Id = "%s", Parts = new[] { %s },' % (i, ', '.join('"%s"' % n for n in names)), '                Primary = %s, Accent = %s, Pump = %s,' % (C(r['primary']), C(r['accent']), V(r['pump'])), '                Movers = new[]', '                {']
        for k, m in enumerate(r['movers']):
            up = names.index(m['parent']); assert up <= k; e = ['Parent = %d' % up, 'At = ' + V(m['at']), 'From = %s, To = %s' % (F_(m['window'][0]), F_(m['window'][1]))]
            if m['slow']: e.append('Slow = true')
            e.append('Ease = SpeedGliderModels.Ease.' + m['style'].capitalize())
            if m['fold']: e.append('FoldAxis = %s, Fold = %s' % (V(m['foldAxis']), F_(m['fold'])))
            if any(m['slide']): e.append('Slide = ' + V(m['slide']))
            if m['frame'] is not None: e.append('Framed = true, Frame = new Quaternion(%s), Squash = %s' % (', '.join(map(F_, quat(m['frame']))), V(m['squash'])))
            e.append('Axis = ' + V(m['axis']))
            for n, v in (('Bank', m['bank'] * m['side']), ('Gauge', m['gauge']), ('Rush', m['rush']), ('Warp', m['warp']), ('Wag', m['wag'])):
                if v: e.append('%s = %s' % (n, F_(v)))
            if m['wag']: e.append('Rate = %s, Phase = %s' % (F_(m['rate']), F_(m['phase'] * 6.283185307)))
            if m['spin']: assert m['spin'][1] == int(m['spin'][1]); e.append('SpinAxis = %s, Spin = %s' % (V(m['spin'][0]), F_(m['spin'][1])))
            if m['breathe']: e.append('Breathe = ' + F_(m['breathe']))
            o.append('                    new SpeedGliderModels.Mover { %s },' % ', '.join(e))
        o += ['                }', '            },']
    return '\n'.join(o + ['        };', '    }', '}', '#endif', ''])


def install():
    from PIL import Image
    R = SPEED + '/Resources/SpeedGliders/'
    for i in IDS:
        im = Image.open('%s/%s/%s-albedo.png' % (STAGE, i, i)); assert im.size == (2048, 2048), i + ' is a draft: build it without --draft'
        for ext in ('.bytes', '-albedo.png', '-mask.png'): put(R + i + ext, open('%s/%s/%s%s' % (STAGE, i, i, ext), 'rb').read()); meta(R + i + ext, R + 'baton' + ext)
    put(SPEED + '/SpeedGliderMovers.cs', table().encode()); meta(SPEED + '/SpeedGliderMovers.cs', SPEED + '/SpeedGliders.cs')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--only', default=''); ap.add_argument('--draft', action='store_true'); ap.add_argument('--look', action='store_true'); ap.add_argument('--install', action='store_true'); a = ap.parse_args()
    if a.install: install(); sys.exit()
    for i in (a.only.split(',') if a.only else IDS):
        importlib.import_module(i).make().build(a.draft)
        if a.look: import glider_look as GL; GL.look(GL.GL(), i)
