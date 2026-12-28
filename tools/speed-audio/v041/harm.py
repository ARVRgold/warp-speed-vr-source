import songs_a, songs_b; from rig41 import *
for k,f in TUNES.items():
    if len(sys.argv)>1 and k not in sys.argv: continue
    r=rubs(f()); print(k,len(r),', '.join(r[:40]))
