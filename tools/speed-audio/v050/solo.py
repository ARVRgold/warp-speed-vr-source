"""One instrument alone, to look at.   ../v041/run.sh ../v050/solo.py out.png cue:part@start,len ..."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor5 import *
def one(a):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,12').split(',')); k, n = a.split(':'); s = CUES[k](); i = next(i for i, p in enumerate(s.parts) if p.name == n); R41._S = s; y = R41._do(i)[1][int(PRE*SR):]; return f'{a} {t:g}s', y[int(t*SR):int((t+d)*SR)]
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: ear.sheet(list(ex.map(one, sys.argv[2:])), str(LANE5/'evidence'/sys.argv[1]), cols=1, width=1500, fmin=25)
