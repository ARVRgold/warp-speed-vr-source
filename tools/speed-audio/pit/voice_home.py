"""ROADIE at home (0.5.1): the two takes of "start with level 0" on the poster wall. sfx_run.sh voice_home.py -> Voice030/roadie_level0_<n>.ogg and their rows in Voice030/lines.json.
The voice is the one of THE PIT (voice_pit.py, imported, its own table is not touched)."""
import json, soundfile as sf
import voice_pit as P
from sfx_pit import meta
OUT = P.SA/'Voice030'
LINES = {'roadie_level0_1': 'Hey, kid. You are new here. Start with level zero, the poster with the arrows. I will teach you everything.', 'roadie_level0_2': 'Level zero first, kid. Hit the pink button. You learn everything on the way up.'}
P.T.clear(); P.T.update({k: ('roadie', t) for k, t in LINES.items()}); P.VO = OUT
if any(not P._path(k).exists() for k in LINES):
    from kokoro_onnx import Kokoro
    k_ = Kokoro(str(P.MODELS/'kokoro-v1.0.onnx'), str(P.MODELS/'voices-v1.0.bin')); [P.speak(k_, k) for k in LINES]; del k_
f = OUT/'lines.json'; rows = [r for r in json.loads(f.read_text())['lines'] if r['id'] not in LINES]
for k, t in LINES.items():
    assert not set('\u2014\u2013') & set(t); _, s, l, p = P.job(k); rows.append(dict(id=k, who='roadie', text=t, seconds=round(sf.info(OUT/(k+'.ogg')).duration, 2))); print(f'{k} {s:.2f} s {l:.1f} LUFS peak {p:.1f}')
f.write_text(json.dumps({'lines': rows}, indent=1, ensure_ascii=False)+('\n' if f.read_text().endswith('\n') else ''))
