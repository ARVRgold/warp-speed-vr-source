"""The single sounds of city.py on one sheet.   ../v041/run.sh ../v050/things9.py <out.png>"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from city import *
T = [(k, snd(k, 0)) for k in PLACE if k in 'hi lo tumba slap palm KB KO KH KS glass drum drumhi slosh door rail shoe blink type tamb clap cowlo'.split()]
T += [('brass E9 stab', _blat_ := R41.two(__import__('city')._blat((64, 68, 74, 79), .16, '!', 1, 1.0, 2))), ('brass fall', __import__('city')._blat((64, 68, 74, 79), .7, '!>', 1, 1.0, 2)), ('brass shake', __import__('city')._blat((64, 68, 74, 79), 1.0, '~', 1, 1.0, 2)), ('tuba', __import__('city')._blat((33,), .3, '!', 1, .5, 2)), ('cab', __import__('city')._honk((65, 69), .4, 1, False)), ('truck', __import__('city')._honk((45, 49, 52), .7, 1, True)), ('car goes by', passing(1.6, 1))]
if __name__ == '__main__':
    ear.sheet([(n, x if len(x) > 9600 else np.concatenate([two(x), np.zeros((9600-len(x), 2), F)])) for n, x in T], str(LANE9/'evidence'/sys.argv[1]), cols=5, width=300, fmin=30)
    for n, x in T: b = ear.balance(two(x)); print(f'{n:14s} {len(x)/SR:.2f} s  peak {np.abs(x).max():.2f}  '+' '.join(f'{v:4.0f}' for v in b))
