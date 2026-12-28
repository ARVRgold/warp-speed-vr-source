"""One or more level 9 cues go out: backup, new file beside the old one, rename, listening copy.   ../v041/run.sh ../v055/out55.py <cue>... [--prefix=fix2] [--like=fix] [--go]
files that did not change are left alone; the copy listen/<prefix>-home-sweet-home-<cue>.mp3 is as loud as listen/<like>-home-sweet-home-<cue>.mp3"""
from kit55 import *
import hashlib, shutil
GO = '--go' in sys.argv; opt = dict(a[2:].split('=') for a in sys.argv[1:] if '=' in a); T_ = time.strftime('%Y%m%d_%H%M'); D = SA/'Pit/Music/home-sweet-home'; md = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); js = md(D/'music.json'); J = json.loads((D/'music.json').read_text())['cues']; LI = LANE55/'listen'
for c in [a for a in sys.argv[1:] if a[0] != '-']:
    fs = [J[c]['file']]+([J[c]['hot']] if J[c].get('hot') else [])+[s['file'] for s in J[c].get('stems') or []]
    for f in fs:
        n, o = LANE55/'new/home-sweet-home'/(f+'.ogg'), D/(f+'.ogg'); a, b = sf.info(n), sf.info(o); assert (a.frames, a.channels, a.samplerate) == (b.frames, b.channels, b.samplerate) and n.stat().st_size <= 1.05*o.stat().st_size, f
        if md(n) == md(o): print(f, 'unchanged, left alone'); continue
        print(f, a.frames, 'samples', o.stat().st_size, '->', n.stat().st_size, 'bytes')
        if GO: q = LANE55/'backup/home-sweet-home'/f'{f}.{T_}.ogg'; assert not q.exists(); shutil.copy2(o, q); assert md(q) == md(o); t = D/f'.{f}.new'; shutil.copyfile(n, t); os.chmod(t, o.stat().st_mode & 0o777); os.replace(t, o); assert md(o) == md(n); print('   installed, backup', q.name)
    if GO:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(LI/f'{opt.get("like", "fix")}-home-sweet-home-{c}.mp3'), '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout; ref = lufs(np.frombuffer(r, '<f4').reshape(-1, 2))[0]; x = sum(sf.read(D/(f+'.ogg'), dtype='float32')[0] for f in fs)
        for _ in range(3): x = limit((x*db(ref-lufs(x)[0])).astype(F), db(-.3), 144, 120)
        m = LI/f'{opt.get("prefix", "fix2")}-home-sweet-home-{c}.mp3'; t = LI/('.'+m.name); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '160k', '-f', 'mp3', str(t)], input=x.astype('<f4').tobytes(), check=True); os.replace(t, m); print('  ', m, f'{lufs(x)[0]:.1f} LUFS {len(x)/SR:.2f} s')
assert md(D/'music.json') == js
