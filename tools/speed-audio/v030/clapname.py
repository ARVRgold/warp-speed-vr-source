"""Does each cue sound like the thing it is named after? run.sh clapname.py sheet.npz [sheet2.npz ...]: rank of the right prompt among all prompts."""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, ear
WANT = dict(hz_reel='a cassette tape player mechanism turning', hz_tonearm='a record player needle dropping onto a vinyl record', hz_roller='heavy rubber roller squeaking and thudding', hz_animatronic='a haunted house monster laughing or roaring', hz_coaster='a roller coaster passing with people screaming', hz_wheel='creaking rusty metal', hz_sluice='a flood of rushing water', hz_waterfall='a waterfall', hz_train_horn='a train horn', hz_train='a train passing by', hz_magnet='electric hum and metal clang', hz_crusher='a car crusher crushing metal', hz_shredder='an industrial machine grinding metal', hz_lightning='thunder and lightning strike', hz_dish='creaking rusty metal', hz_gust='wind blowing', cold_wind='wind blowing', boss_rev='a motorcycle engine revving', boss_spray='spray paint can spraying', boss_snipe='a gunshot', sting_vandal='spray paint can spraying')
P = sorted(set(WANT.values()))+['white noise static', '8-bit video game sound', 'wind chimes', 'crowd cheering', 'distorted electric guitar power chord with drums']
Z = {}
for f in sys.argv[1:]: z = np.load(f); Z.update({k: z[k] for k in z.files})
N = [n for n in Z if n.rstrip('_123') in WANT or n in WANT]; S = ear.clap([np.r_[Z[n], np.zeros(max(0, 48000-len(Z[n])), np.float32)] for n in N], P)
for n, s in zip(N, S): w = WANT[n if n in WANT else n.rstrip('_123')]; o = np.argsort(-s); print(f'{n:18s} want "{w}" {s[P.index(w)]:.2f} rank {1+list(o).index(P.index(w))}   top: '+', '.join(f'{P[k]} {s[k]:.2f}' for k in o[:3]))
