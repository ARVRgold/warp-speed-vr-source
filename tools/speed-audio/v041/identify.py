"""Which installed music plays in a recording?  run.sh identify.py <16 kHz wav> <start s> <length s>"""
import sys, glob, numpy as np, soundfile as sf
from scipy import signal as sig
SA='/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/'
w, t0, d = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); R=16000
def fp(x):
    f,t,S=sig.stft(x,R,nperseg=2048,noverlap=2048-800); S=np.log(abs(S)+1e-4); k=np.geomspace(6,500,60).astype(int); S=S[k]; S=S-sig.convolve2d(S,np.ones((1,15))/15,'same'); S=S-S.mean(0); return S/(S.std()+1e-9)
x,_=sf.read(w,start=int(t0*R),frames=int(d*R)); x=x if x.ndim==1 else x.mean(1); A=fp(x); res=[]
fs=glob.glob(SA+'Soundscape/Playlist/*.ogg')+glob.glob(SA+'Soundscape/Encore/*/*.ogg')+glob.glob(SA+'Soundscape/Encore/*.ogg')+glob.glob(SA+'Soundscape/*.wav')+glob.glob(SA+'Pit/Music/*/*.ogg')+glob.glob(SA+'SpeedAudio/*loop*.wav')
for f in fs:
    y,r=sf.read(f); y=y if y.ndim==1 else y.mean(1); y=sig.resample_poly(y,1,r//R) if r%R==0 else sig.resample(y,int(len(y)*R/r)); y=np.r_[y,y[:int(d*R)]] if len(y)>R*8 else np.tile(y,8); B=fp(y)
    if B.shape[1]<A.shape[1]: B=np.pad(B,((0,0),(0,A.shape[1]-B.shape[1]+1)))
    c=sum(sig.fftconvolve(B[i],A[i][::-1],'valid') for i in range(len(A)))/A.size; j=int(np.argmax(c)); res.append((float(c[j]),float((c[j]-c.mean())/c.std()),j*.05,f.split('PlayableR23/')[1]))
for q in sorted(res,reverse=True)[:6]: print('%.3f z %.1f at %.1fs %s'%q)
