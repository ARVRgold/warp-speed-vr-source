"""Reads the bass line the author likes out of tower_of_the_vampire (CC0): tempo, notes, wobble."""
import sys; sys.path.insert(0,'../v030')
from band30 import *
x,_=sf.read(SA/'Soundscape/Playlist/tower_of_the_vampire.ogg',dtype='float32'); m=x.mean(1); n=len(m)
# tempo from the onset envelope of the whole track
h=480; e=np.log(1e-4+np.array([np.sqrt((eq(m,('hp',2000))[i*h:i*h+h]**2).mean()) for i in range(1)])) if 0 else None
hp=eq(m,('hp',1500)); k=n//h; E=np.sqrt((hp[:k*h].reshape(k,h)**2).mean(1)); o=np.maximum(0,np.diff(np.log(E+1e-3),prepend=0)); o-=o.mean(); A=sig.fftconvolve(o,o[::-1])[k-1:]; 
best=sorted(((A[int(round(60/b*100))]+A[int(round(120/b*100))]+A[int(round(240/b*100))]+.5*A[int(round(480/b*100))],b) for b in np.arange(70,200,.25)),reverse=True)[:6]; print('tempo',best)
for f in ('fb_bkg','fb_micro'):
    for g in ('green','black'): i=sf.info(SRC/f'guitars/Samples/{g}/fb/{f}.wav'); print(g,f,round(i.duration,1),'s')
lo=eq(m,('lp',500),('lp',500),('hp',28)); y=sig.resample_poly(lo,1,12); R=4000
def f0(t):
    s=y[int(t*R):int((t+.16)*R)]; s=s*np.hanning(len(s)); P=np.abs(np.fft.rfft(s,1<<15)); fr=np.fft.rfftfreq(1<<15,1/R); c=np.arange(24,60,.25); v=[sum(P[int(hz(q)*j/R*(1<<15))] *(.8**j) for j in (1,2,3)) for q in c]; j=int(np.argmax(v)); return c[j],np.sqrt((s**2).mean())
nm=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']; t0=float(sys.argv[1]); t1=float(sys.argv[2]); st=float(sys.argv[3])
row=[]
for t in np.arange(t0,t1,st):
    q,l=f0(t); row.append(f'{nm[int(round(q))%12]}{int(round(q))//12-1}' if l>.01 else '.')
for i in range(0,len(row),16): print(f'{t0+i*st:6.2f}',' '.join(f'{r:4s}' for r in row[i:i+16]))
# wobble: the envelope of the upper bass, its strongest rates per 2 s
b=eq(m,('hp',150),('lp',900)); ev=follow(b,4,18)[::480]
for t in np.arange(t0,t1,2.0):
    s=ev[int(t*100):int((t+2)*100)]; s=(s-s.mean())*np.hanning(len(s)); P=np.abs(np.fft.rfft(s,4096)); fr=np.fft.rfftfreq(4096,.01); q=[ (round(float(fr[i]),2),round(float(P[i]/(ev[int(t*100):int((t+2)*100)].mean()*100)),2)) for i in np.argsort(-P) if 1<fr[i]<16][:1]; print(f'{t:.0f}s {q}',end=' ')
print()
