"""Contact sheet and audio-text check of the percussion.  ./music_run.sh music_things.py [out.png]"""
from music_lib import *
import ear
N = [k for k in WHERE]; it = [(k, np.concatenate([takes(k)[0], takes(k)[1]])[:int(1.6*SR)]) for k in N]
ear.sheet(it, str(LANE/'evidence/things.png'), cols=6, width=300)
P = ['hitting an oil barrel', 'trash can lid crash', 'boots stomping on wood', 'metal pipe hit', 'chains rattling', 'frying pan hit', 'kitchen utensils clinking', 'dishes breaking', 'taiko drum', 'industrial machine press', 'metronome tick', 'wind chimes', 'synthesizer beep', 'hand claps', 'hissing steam', 'electronic kick drum', 'heavy metal door slam', 'coins or bottle caps shaking']
C = ear.clap([np.tile(np.r_[takes(k)[0], np.zeros(int(.1*SR))], 4)[:4*SR] for k in N], P)
for k, c in zip(N, C): o = np.argsort(-c)[:3]; print(f'{k:9s}', ', '.join(f'{P[i]} {c[i]:.2f}' for i in o))
