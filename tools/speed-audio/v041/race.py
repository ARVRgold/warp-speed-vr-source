"""Bakes race songs.   ./run.sh race.py <id>... [--dry]   writes the three stems of Soundscape/Encore/<id>/ and a mix in the cache for the checks"""
import songs_a
try: import songs_b
except ImportError: pass
from rig41 import *
if __name__ == '__main__':
    for id in [a for a in sys.argv[1:] if a[0] != '-'] or [t for t in TUNES if t not in ()]:
        s = TUNES[id](); out, info = desk(s); bad = gate(s, out, info); save(s, out)
        if '--dry' not in sys.argv: install_race(s, out) if id != 'soundhole' else songs_b.install_first(s, out)
