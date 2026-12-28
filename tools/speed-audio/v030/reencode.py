"""Writes the shipped song files again from the cached stems (no new rendering). run.sh reencode.py [track id ...]; the quality is QUALITY in songlib.py."""
import sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, songs30, songs30_loud
from songlib import SONGS, LANE, SA, write_song


def one(id):
    s = SONGS[id](); z = np.load(LANE/f'cache/mix/{id}.npz'); stems = {k: z[k] for k in ('base', 'drive', 'lead')}; write_song(s, stems)
    return id, sum(f.stat().st_size for f in (SA/'Soundscape/Encore'/id).glob('*.ogg'))/1e6


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex: r = list(ex.map(one, sys.argv[1:] or list(SONGS)))
    [print(f'{i:22s} {m:.2f} MB') for i, m in r]; print(f'total {sum(m for _, m in r):.2f} MB')
