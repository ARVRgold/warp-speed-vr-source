"""Contact sheet: ./run.sh look.py out.png name|file[@start,len] ...   (names come from the cache, all stems summed; name:stem for one)"""
from rig41 import *
def get(a):
    a, _, at = a.partition('@'); t, d = (float(q) for q in (at or '0,12').split(','))
    if '/' in a: x = sf.read(a, dtype='float32')[0]
    else: n, _, k = a.partition(':'); z = np.load(MIX/(n+'.npz')); x = sum(z[q].astype(F)/32767 for q in z.files if not k or q == k)
    return f'{a.split("/")[-1]} {t:g}s', x[int(t*SR):int((t+d)*SR)]
ear.sheet([get(a) for a in sys.argv[2:]], str(LANE/'evidence'/sys.argv[1]), cols=1, width=1500)
