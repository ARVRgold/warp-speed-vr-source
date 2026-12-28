"""Fetch the CC0 1.0 recordings used by the 0.3.0 band. Files go outside the game repo.
Run: python3 fetch_sources.py <name> [<name> ...]   (names below; each is one GitHub repo, licence CC0-1.0)
Only the folders listed are downloaded. The licence text of every repo is saved beside the samples.
"""
import concurrent.futures as cf, json, sys, urllib.parse, urllib.request
from pathlib import Path
DEST = Path('/home/you/ashfall/campaign/speed/v030/audio/sources')
UA = {'User-Agent': 'sample-fetch/1.0'}
R = 'sfzinstruments/'
SETS = {
 'rusty': (R+'karoryfer.big-rusty-drums', [
   'Samples/kick_24/kick/', 'Samples/kick_24_nodamp/kick/', 'Samples/snare_14/center/', 'Samples/snare_14/rimshot/',
   'Samples/snare_14/trimshot/', 'Samples/snare_14/edge/', 'Samples/snare_14/sidestick/', 'Samples/snare_14/primshot/',
   'Samples/snare_14/rc/', 'Samples/snare_14/sc/', 'Samples/hihat_14/cl/', 'Samples/hihat_14/tc/', 'Samples/hihat_14/lc/',
   'Samples/hihat_14/qo/', 'Samples/hihat_14/ho/', 'Samples/hihat_14/open/', 'Samples/hihat_14/chik/',
   'Samples/ride_22/rd/', 'Samples/ride_22/bl/', 'Samples/ride_22/ed/', 'Samples/crash_17/', 'Samples/crash_sizzle_17/cr/',
   'Samples/crash_sizzle_17/choke/', 'Samples/china_18/cn/', 'Samples/china_18/choke/', 'Samples/china_18/mallet/',
   'Samples/stack_3_layer/', 'Samples/tom_14/center/', 'Samples/tom_15/center/', 'Samples/tom_18/center/',
   'Samples/tom_22/center/', 'Samples/tom_18/mallet/', 'Samples/tom_22/mallet/']),
 'snares': (R+'karoryfer.frankensnare', ['Samples/14a_basic/', 'Samples/14a_rimshot/', 'Samples/13b_rimshot/',
   'Samples/14t_basic/', 'Samples/22_basic/', 'Samples/xtra_']),
 'guitars': (R+'karoryfer.black-and-green-guitars', ['Samples/']),
 'bass': (R+'karoryfer.growlybass', ['staccato/', 'sustain/', 'scrape/', 'release/']),
 'orks': (R+'karoryfer.272-merry-orks', ['']),
 'vcsl_organ': ('sgossner/VCSL', ['Aerophones/Edge-blown Aerophones/Pipe Organ/Loud/', 'Aerophones/Edge-blown Aerophones/Pipe Organ/Loud Pedal/']),
 'vcsl_metal': ('sgossner/VCSL', ['Idiophones/Struck Idiophones/'+k+'/' for k in ('Anvil', 'Brake Drum', 'Ratchet', 'Gong 1',
   'Clash Cymbals 1', 'Flexatone', 'Cowbells', 'Claps', 'Vibraslap/Legacy')] + ['Aerophones/Free Aerophones/Siren/']),
 'vcsl_drums': ('sgossner/VCSL', ['Membranophones/Struck Membranophones/Bass Drum 1/', 'Membranophones/Struck Membranophones/Timpani 1/Roll/',
   'Idiophones/Struck Idiophones/Suspended Cymbal 1/']),
 'choir': (R+'legato_vocal_tutorial', ['Samples/vowel_sustain/']),
}

def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return r.read()
        except Exception:
            if k == tries-1: raise

def main(names):
    for name in names:
        repo, keep = SETS[name]
        info = json.loads(get('https://api.github.com/repos/'+repo))
        lic = (info.get('license') or {}).get('spdx_id')
        assert lic == 'CC0-1.0', (repo, lic)
        br = info['default_branch']
        tree = json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{br}?recursive=1'))
        base = DEST/name
        todo = [t for t in tree['tree'] if t['type'] == 'blob' and (
            (any(t['path'].startswith(k) for k in keep) and t['path'].lower().endswith(('.wav', '.flac', '.ogg')))
            or t['path'].lower().startswith(('license', 'readme')))]
        def one(t):
            p = (base/t['path']).resolve()
            assert str(p).startswith(str(base.resolve())+'/')
            if p.exists() and p.stat().st_size == t['size']: return 0
            p.parent.mkdir(parents=True, exist_ok=True)
            data = get(f'https://raw.githubusercontent.com/{repo}/{br}/'+urllib.parse.quote(t['path']))
            assert len(data) == t['size'], (t['path'], len(data), t['size'])
            p.write_bytes(data); return len(data)
        with cf.ThreadPoolExecutor(12) as ex: got = sum(ex.map(one, todo))
        (base/'SOURCE.txt').write_text(f'https://github.com/{repo}\nbranch {br}\nlicence {lic} (CC0 1.0 Universal)\nfiles {len(todo)}\n')
        print(name, len(todo), 'files', got//1048576, 'MB', flush=True)

if __name__ == '__main__': main(sys.argv[1:])
