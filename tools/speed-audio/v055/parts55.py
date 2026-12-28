"""Which part of a race song does not meet itself at the seam, and how loud is each part really?   ../v041/run.sh ../v055/parts55.py <id>"""
import races; from kit55 import *
s = races.RACES[sys.argv[1]](); s.parts = [p for p in s.parts if not (p.pl and not p.pl.notes)]; R41._S = s; pre = int(PRE*SR)
def one(i):
    j, y, l = R41._do(i); a, z = y[pre-4800:pre], y[-4800:]; return s.parts[j].name, s.parts[j].stem, l, 100*float(np.abs(a-z).max()/(np.abs(y).max()+1e-9)), np.abs(y).max()
with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context('fork')) as ex:
    for n, st_, l, m, p in ex.map(one, range(len(s.parts))): print(f'{n:14s} {st_:6s} raw {l:6.1f}  seam {m:5.2f}% of its peak {p:.2f}'+('   <<<' if m > 1.5 else ''))
