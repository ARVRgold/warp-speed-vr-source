"""Pictures: ./v041/run.sh ../v055/look55.py out.png name[:stem][@start,len] ...   from the cache (races and cues of 0.5.5)"""
from kit55 import *
def get(a):
    n, _, at = a.partition('@'); n, _, k = n.partition(':'); z = np.load(LANE55/'cache'/(n+'.npz')); x = sum(z[q].astype(F)/32767 for q in z.files if not k or q == k); t, d = (float(q) for q in at.split(',')) if at else (0, len(x)/SR); return a, x[int(t*SR):int((t+d)*SR)]
ear.sheet([get(a) for a in sys.argv[2:]], str(LANE55/'evidence'/sys.argv[1]), cols=1, width=1500)
