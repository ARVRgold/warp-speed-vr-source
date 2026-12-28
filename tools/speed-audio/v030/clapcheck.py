"""Second opinion on every cue: does it sound like the band, or like the things the author dislikes?"""
import sys, warnings; warnings.filterwarnings('ignore')
import numpy as np, ear
GOOD = ['distorted electric guitar power chord with drums', 'heavy drum hit', 'explosion or impact with debris', 'crowd cheering', 'crowd booing', 'people talking in a crowded bar', 'jet engine whoosh', 'vinyl record scratching', 'electric guitar feedback', 'metal impact']
BAD = ['wind chimes', 'soft synthesizer beep', 'rising harp arpeggio', '8-bit video game sound', 'white noise static']
z = np.load(sys.argv[1]); names = z.files; S = ear.clap([np.r_[z[n], np.zeros(max(0, 48000-len(z[n])), np.float32)] for n in names], GOOD+BAD)
for n, s in zip(names, S):
    g, b = int(s[:len(GOOD)].argmax()), int(s[len(GOOD):].argmax()); f = s[len(GOOD)+b] > s[g]
    print(f'{n:22s} {s[g]:.2f} {GOOD[g]:50s} worst {s[len(GOOD)+b]:.2f} {BAD[b]}', '  <-- CHECK' if f else '')
