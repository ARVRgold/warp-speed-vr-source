"""The gates of v050/check10.py on the new level 9 before it is installed: a stage of links (new files where there are any, installed ones for the rest).
../v041/run.sh ../v055/gate55.py files+names+step ...        the same modes as check10; pictures go to the lane folder of 0.5.5"""
import sys, runpy, json; from pathlib import Path
from kit55 import LANE55
import floor10 as T
ST = LANE55/'cache'/'stage'/'home-sweet-home'
def stage():
    ST.mkdir(parents=True, exist_ok=True); nw = LANE55/'new'/'home-sweet-home'
    for f in T.D10.iterdir():
        l = ST/f.name; src = nw/f.name if (nw/f.name).exists() else f
        if l.is_symlink() and Path(l.readlink()) == src: continue
        t = ST/f'.{f.name}.{__import__("os").getpid()}'; t.symlink_to(src); t.replace(l)
stage(); T.D10 = ST; T.LANE10 = LANE55; sys.argv = ['check10.py']+sys.argv[1:]; runpy.run_path(str(Path(__file__).resolve().parent.parent/'v050'/'check10.py'), run_name='__main__')
