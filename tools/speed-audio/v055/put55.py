"""A level cue goes to the lane folder first: Vorbis, not more than 5 % larger than the file it will replace (quality steps down until it fits)."""
import subprocess, os
from pathlib import Path
def ogg_(path, x, q, sr=48000):
    t = Path(str(path)+'.new.ogg'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-i', '-', '-c:a', 'libvorbis', '-q:a', str(q), '-flags:a', '+bitexact', '-fflags', '+bitexact', '-f', 'ogg', str(t)], input=x.astype('<f4').tobytes(), check=True); os.replace(t, path)
def put55(path, x, old, q):
    lim = old.stat().st_size*1.05
    while True:
        ogg_(path, x, round(q, 2)); n = path.stat().st_size
        if n <= lim or q < .1: break
        q -= .15 if n < lim*1.08 else .35
    print(f'   {path.name}: {n//1000} kB, before {old.stat().st_size//1000} kB, q {q:.2f}')
