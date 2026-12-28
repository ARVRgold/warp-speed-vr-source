"""Bakes shooter songs into the cache.   ./run.sh shooter.py <id>...      ./run.sh shooter.py --install   puts all of them into Soundscape/Playlist and writes playlist.json"""
from rig41 import *
import songs_c
try: import songs_d
except ImportError: pass
import hashlib
ORDER = 'tower_block knuckle_dust pawn_shop_hero teeth dirty_laundry grease_trap no_refunds last_bus night_shift bottle_rocket tin_soldiers'.split(); Q = 3.0


def install():
    d = SA/'Soundscape/Playlist'; new = []; have = [t for t in ORDER if (MIX/(t+'.npz')).exists()]; assert have == ORDER, set(ORDER)-set(have)
    for f in sorted(d.iterdir()):
        if f.name.split('.')[0] not in ORDER: backup(f)
    for id in ORDER:
        s = TUNES[id](); x = np.load(MIX/(id+'.npz'))['base'].astype(F)/32767; f = d/(id+'.ogg'); ogg(f, x, Q); meta_(f); b = f.read_bytes(); l, _ = lufs(x)
        new.append(dict(id=id, file=f.name, title=s.title, artist=s.artist, licence='Original', source='tools/speed-audio/v041/songs_c.py, songs_d.py; played on CC0 instrument samples, see CREDITS-ASSETS.md', sha256=hashlib.sha256(b).hexdigest(), bytes=len(b), seconds=round(len(x)/SR, 3), bpm=s.bpm, lufs=round(l, 2), peak_dbfs=round(peakdb(x), 2), button_at_s=round(s.bars*4*s.beat, 3)))
    old = json.loads((d/'playlist.json').read_text()); t = d/'playlist.json.new'; t.write_text(json.dumps(dict(version=1, note='Warp Speed in-match playlist, 0.4.1. All songs are our own (tools/speed-audio/v041). Shuffled per match, no immediate repeats. Every track ends on a button (real downbeat, 1 s ring, choke), never a fade-out.', tracks=new), indent=1)+'\n'); os.replace(t, d/'playlist.json')
    for r in old['tracks']:
        if r['id'] in ORDER: continue
        for f in (d/r['file'], d/(r['file']+'.meta')):
            if f.exists(): assert (OLD/f.relative_to(SA)).read_bytes() == f.read_bytes(); f.unlink()
    print(len(new), 'songs', sum(r['seconds'] for r in new), 's', sum(r['bytes'] for r in new)/1e6, 'MB')


def meta_(f):
    """The guid scheme of the old playlist files."""
    m = Path(str(f)+'.meta')
    if not m.exists(): B30.meta(f)


if __name__ == '__main__':
    if '--install' in sys.argv: install()
    elif '--parse' in sys.argv:
        for id in [a for a in sys.argv[1:] if a[0] != '-'] or [t for t in ORDER if t in TUNES]: s = TUNES[id](); print(f'{id:16s} {s.bpm} {s.bars} {s.L:6.1f} s', riffbars(s), rubs(s), [n for n, *_ in s.sections])
    else:
        for id in [a for a in sys.argv[1:] if a[0] != '-']: s = TUNES[id](); out, info = desk(s); gate(s, out, info); save(s, out)
