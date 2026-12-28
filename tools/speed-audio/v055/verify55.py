"""pit/music_verify.py for levels 0 to 2 only (it trips over after-party, whose cues are files of other folders)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'pit'))
from music_verify import *
J = []
for slug in ('lost-and-found', 'death-by-catering', 'dead-air'):
    j = json.loads((OUT/slug/'music.json').read_text()); st = j.get('stems', []); J += [(slug, k, c, c.get('bpm', j['bpm'])) for k, c in j['cues'].items() if k not in st]
if __name__ == '__main__':
    B = []
    with ProcessPoolExecutor(4) as ex:
        for l, b in ex.map(job, J): print(l, b or ''); B += b
    print(len(J), 'cues, problems:', B or 'none')
