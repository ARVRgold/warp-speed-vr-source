"""Builds every score without rendering: bar lines, note names, and harmony."""
import sys, traceback
from songlib import *; import songs30, songs30_loud
for id in [a for a in sys.argv[1:]] or SONGS:
    try: s = SONGS[id](); c = clashes(s); print(f'{id}: {s.bars} bars {s.L:.1f}s, {len(s.parts)} parts, {len(c)} clashes'); [print('    ', x) for x in c]
    except Exception: print(id, 'FAILED'); traceback.print_exc(limit=-3)
