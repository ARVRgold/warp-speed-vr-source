"""Puts the new cues in the game.   python3 v055/install55.py [--go]     without --go it only says what it would do
1. a real copy of every file that is replaced goes to the lane folder (backup/<slug>/<cue>.yyyymmdd_hhmm.ogg, and music.json)  2. new file beside the old one, then rename: the installed files are hard links shared with the test copies, writing into them would change those too  3. music.json and every .meta stay untouched"""
import sys, os, json, shutil, hashlib, time; from pathlib import Path
SA = Path('/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Pit/Music'); LANE = Path('/home/you/ashfall/campaign/speed/v055/music'); GO = '--go' in sys.argv; T = time.strftime('%Y%m%d_%H%M')
CUES = {'lost-and-found': 'crawl crawl2 fight1 fight2 arena mini boss2 mosh', 'death-by-catering': 'crawl crawl2 fight1 fight2 arena mini boss1 boss2 sushi', 'dead-air': 'crawl crawl2 fight1 fight2 arena mini boss1 boss2', 'on-air': 'crawl fight1 arena', 'home-sweet-home': 'r03 r04 r05 r08 r09 boss1 boss2 band1 band2 band3'}
md = lambda p: hashlib.sha256(p.read_bytes()).hexdigest(); n = a = b = 0
for slug, cs in CUES.items():
    J = json.loads((SA/slug/'music.json').read_text())['cues']; B = LANE/'backup'/slug; js = md(SA/slug/'music.json')
    if GO:
        B.mkdir(parents=True, exist_ok=True)
        if not list(B.glob('music.2*.json')): shutil.copy2(SA/slug/'music.json', B/f'music.{T}.json')
    for c in cs.split():
        e = J[c]; fs = [e['file']]+([e['hot']] if e.get('hot') else [])+[s['file'] for s in e.get('stems', []) or []]
        for f in dict.fromkeys(fs):
            new, old = LANE/'new'/slug/(f+'.ogg'), SA/slug/(f+'.ogg'); assert new.exists() and old.exists() and (SA/slug/(f+'.ogg.meta')).exists(), (new, old); k, k0 = new.stat().st_size, old.stat().st_size
            if md(new) == md(old): continue
            n += 1; a += k0; b += k
            if not list(B.glob(f'{f}.2*.ogg')): assert k <= 1.05*k0, (slug, f, k, k0)
            if GO:
                if not list(B.glob(f'{f}.2*.ogg')): q = B/f'{f}.{T}.ogg'; shutil.copy2(old, q); assert md(q) == md(old)
                t = old.with_name(f'.{f}.new'); shutil.copyfile(new, t); os.chmod(t, old.stat().st_mode & 0o777); os.replace(t, old); assert md(old) == md(new)
    assert md(SA/slug/'music.json') == js
print(f'{n} files {"installed" if GO else "to install"}, {a/1e6:.2f} MB before, {b/1e6:.2f} MB now')
