"""The second pass of 0.5.5 goes out: backup first, then new file and rename.   ../v041/run.sh ../v055/second55.py [--go]
level cues r04 r08 band2: from new/ into the game. sunken_cost and knight_shift: from the cache into the lane folder (not into the game). Then listening copies listen/fix-*.mp3, as loud as the copy the listener had."""
from kit55 import *
import hashlib, shutil
GO = '--go' in sys.argv; T_ = time.strftime('%Y%m%d_%H%M'); D = SA/'Pit/Music/home-sweet-home'; md = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); js = md(D/'music.json')
def bak(f, slug): b = LANE55/'backup'/slug; b.mkdir(parents=True, exist_ok=True); q = b/f'{f.stem}.{T_}{f.suffix}'; shutil.copy2(f, q); assert md(q) == md(f)
for f in ('r04', 'r04_hot', 'r08', 'r08_hot', 'band2'):
    n, o = LANE55/'new/home-sweet-home'/(f+'.ogg'), D/(f+'.ogg'); a, b = sf.info(n), sf.info(o); assert (a.frames, a.channels, a.samplerate) == (b.frames, b.channels, b.samplerate) and n.stat().st_size <= 1.05*o.stat().st_size; print(f, a.frames, o.stat().st_size, '->', n.stat().st_size)
    if GO: bak(o, 'home-sweet-home'); t = D/f'.{f}.new'; shutil.copyfile(n, t); os.chmod(t, o.stat().st_mode & 0o777); os.replace(t, o); assert md(o) == md(n)
assert md(D/'music.json') == js
for id in ('sunken_cost', 'knight_shift'):
    z = np.load(LANE55/'cache'/(id+'.npz')); d = LANE55/id; m = json.loads((d/'song.json').read_text())
    for k in ('base', 'drive', 'lead'):
        x = z[k].astype(F)/32767; assert len(x) == m['samples']; o = d/(k+'.ogg'); was = o.stat().st_size
        if GO: bak(o, id); ogg(o, x, QR[k]); assert sf.info(o).frames == m['samples']; print(id, k, was, '->', o.stat().st_size)
def mp3(x, name, like):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(LANE55/'listen'/like), '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True, check=True).stdout; ref = lufs(np.frombuffer(r, '<f4').reshape(-1, 2))[0]
    for _ in range(3): x = limit((x*db(ref-lufs(x)[0])).astype(F), db(-.3), 144, 120)
    t = LANE55/'listen'/('.'+name); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '160k', '-f', 'mp3', str(t)], input=x.astype('<f4').tobytes(), check=True); os.replace(t, LANE55/'listen'/name); print(name, f'{lufs(x)[0]:.1f} LUFS, {len(x)/SR:.1f} s')
rd = lambda f: sf.read(f, dtype='float32')[0]
if GO:
    for f in ('r04', 'r08', 'band2'): mp3(sum(rd(D/(q+'.ogg')) for q in ((f, f+'_hot') if f != 'band2' else (f,))), f'fix-home-sweet-home-{f}.mp3', f'new-home-sweet-home-{f}.mp3')
    for id in ('sunken_cost', 'knight_shift'): mp3(sum(rd(LANE55/id/(k+'.ogg')) for k in ('base', 'drive', 'lead')), f'fix-race-{id}.mp3', f'race-{id}.mp3')
