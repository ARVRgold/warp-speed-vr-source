"""Octave balance of installed music against the CC0 punk reference. run.sh bands.py"""
import sys; sys.path.insert(0,'../v030')
from band30 import *; import ear
from concurrent.futures import ThreadPoolExecutor
REF=np.array([-9.5,-4.5,-4.5,-11,-16.5,-18,-16,-21,-28]); E=SA/'Soundscape/Encore'; P=SA/'Soundscape/Playlist'
def one(a):
    n,fs=a; x=sum(sf.read(f,dtype='float32')[0] for f in fs); return n,ear.balance(x),lufs(x)[0],peakdb(x),len(x)/SR
J=[(d.name,[d/(k+'.ogg') for k in ('base','drive','lead')]) for d in sorted(E.iterdir()) if d.is_dir()]+[('soundhole',[E/(k+'.ogg') for k in ('club','drive','rafters')])]+[(f.stem,[f]) for f in sorted(P.glob('*.ogg'))]+[('sting',[SA/'Branding/startup-sting.wav'])]+[('m'+f.stem[-1],[f]) for f in sorted((ROOT/'Assets/Ashfall/Integration/Playable/UI/Resources').glob('R2*MatchStart*.wav'))]
print(' '*24+'  20-60  -120  -250  -500   -1k   -2k   -4k   -8k  -16k'); print('REF'.ljust(24)+' '.join(f'{v:6.1f}' for v in REF))
with ThreadPoolExecutor(3) as ex:
    for n,b,l,p,d in ex.map(one,J): print(n.ljust(24)+' '.join(f'{v:6.1f}' for v in b-REF)+f'  {l:6.1f} LUFS pk {p:5.1f} {d:6.2f}s')
