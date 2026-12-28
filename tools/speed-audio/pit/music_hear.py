"""Does a speech model hear the gang say TAKE IT BACK?  cut first with music_run.sh music_hear.py --cut, then run with the meeting-transcribe env."""
import sys, glob
D = '/home/you/ashfall/campaign/speed/pit/audio/music/cache/hear'
if '--cut' in sys.argv:
    from music_lib import *
    Path(D).mkdir(exist_ok=True); z = np.load(MIX/'take-it-back__song.npz'); bar = 72000; V = z['voice'].astype(F)/32767; A = sum(z[k].astype(F)/32767 for k in z.files)
    for n, b, c in (('drop', 74, 2), ('chorus', 27, 1), ('last', 79, 1)):
        for t, x in (('voice', V), ('mix', A)): sf.write(f'{D}/{n}_{t}.wav', x[b*bar-4800:(b+c)*bar], SR)
else:
    from faster_whisper import WhisperModel
    m = WhisperModel('medium.en', device='cpu', compute_type='int8', cpu_threads=3, local_files_only=True)
    for f in sorted(glob.glob(D+'/*.wav')): s, _ = m.transcribe(f, language='en', beam_size=5, condition_on_previous_text=False, without_timestamps=True); print(f.split('/')[-1], '->', ' '.join(x.text for x in s).strip())
