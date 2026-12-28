"""Can a stranger make out every line? Whisper transcribes the finished files (same check as v030/hearcheck.py). voice_check.sh [key prefix ...]"""
import sys, json, re, time, difflib
from pathlib import Path
from faster_whisper import WhisperModel
D = Path('/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Pit/Voice'); L = json.loads((D/'lines.json').read_text()); a = sys.argv[1:]; L = {k: v for k, v in L.items() if not a or any(k.startswith(p) for p in a)}
NUM = {'1': 'one', '2': 'two', '3': 'three', '4': 'four', '8': 'eight', '40': 'forty', "mama's": 'mamas', "tonight's": 'tonights', 'colonel': 'kernel', 'colonels': 'kernels', 'tshirt': 't shirt', 'whoa': 'oh', 'sh': 'shh', 'shhh': 'shh', 'favourite': 'favorite', 'alright': 'all right'}
def norm(s): s = re.sub(r'(\d)[,.](?=\d)', r'\1 ', s.replace('-', ' ')); return ' '.join(NUM.get(w, w) for w in re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('’', "'")).split()).replace("'", '')
def model(dev): return WhisperModel('medium.en', device=dev, compute_type='int8_float16' if dev == 'cuda' else 'int8', cpu_threads=4, local_files_only=True)
def hear(f): return ' '.join(x.text for x in m.transcribe(str(f), language='en', beam_size=5, condition_on_previous_text=False, without_timestamps=True)[0]).strip()
dev = 'cuda'
try: m = model(dev); hear(D/(next(iter(L))+'.ogg'))
except Exception as e: print('gpu failed:', e); dev = 'cpu'; m = model(dev)
t = time.time(); bad = []; tot = 0
for k, v in L.items(): h = hear(D/(k+'.ogg')); r = difflib.SequenceMatcher(None, norm(v['text']).split(), norm(h).split()).ratio(); tot += r; bad += [(r, k, v['text'], h)] if r < .999 else []
print(dev, round(time.time()-t), 's;', len(L), 'lines, mean word match', round(tot/len(L), 3), '; perfect', len(L)-len(bad)); [print(f'{r:.2f} {k:26s} {x!r}  heard {h!r}') for r, k, x, h in sorted(bad)]
