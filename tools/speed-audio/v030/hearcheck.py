"""Can a stranger make out every line? Whisper transcribes the finished, treated files; anything that differs is listed.
Run: hearcheck.sh [id-prefix ...]"""
import sys, json, re, time, difflib
from pathlib import Path
from faster_whisper import WhisperModel
D = Path('/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Voice030'); TRY = '--try' in sys.argv; D = Path('/home/you/ashfall/campaign/speed/v030/audio/cache/try') if TRY else D; L = json.loads((D/'lines.json').read_text())['lines']; a = [x for x in sys.argv[1:] if x[0] != '-']; L = [l for l in L if not a or any(l['id'].startswith(p) for p in a)]
NUM = {'brake': 'break', 'tow': 'toe', 'reed': 'read', 'ours': 'hours', 'haha': 'ha ha', 'aha': 'ha ha', 'alright': 'all right', 'ha-ha': 'ha ha', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '11': 'eleven'}
def norm(s): return ' '.join(NUM.get(w, w) for w in re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('’', "'")).split())
try: m = WhisperModel('medium.en', device='cuda', compute_type='int8_float16', local_files_only=True); dev = 'cuda'
except Exception as e: m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=8, local_files_only=True); dev = 'cpu'
t = time.time(); bad = []; tot = 0
def hear(f):
    s, _ = m.transcribe(str(f), language='en', beam_size=5, condition_on_previous_text=False, without_timestamps=True); return ' '.join(x.text for x in s).strip()
try: hear(D/(L[0]['id']+'.ogg'))
except Exception as e: print('gpu failed:', e); m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=8, local_files_only=True); dev = 'cpu'
for l in L:
    h = hear(D/(l['id']+'.ogg')); r = difflib.SequenceMatcher(None, norm(l['text']).split(), norm(h).split()).ratio(); tot += r
    if TRY: print(f'{r:.2f} {l["id"]:44s} {h!r}')
    if r < .999 and not TRY: bad.append((r, l['id'], l['text'], h))
print(dev, round(time.time()-t), 's;', len(L), 'lines, mean word match', round(tot/len(L), 3), '; perfect', len(L)-len(bad)); [print(f'{r:.2f} {i:24s} {a_!r}  heard {h!r}') for r, i, a_, h in sorted(bad)]
