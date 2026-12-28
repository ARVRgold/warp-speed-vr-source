import sys; sys.path.insert(0,'../v030')
from band30 import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
x,_=sf.read(SA/'Soundscape/Playlist/tower_of_the_vampire.ogg',dtype='float32'); m=x.mean(1)
fig,ax=plt.subplots(3,1,figsize=(17,15))
for a,(t0,d) in zip(ax,((0,154),(56,7.2),(24,7.2))):
    s=m[int(t0*SR):int((t0+d)*SR)]; y=sig.resample_poly(s,1,16); R=3000; n=2048 if d<20 else 1024; f,t,S=sig.stft(y,R,nperseg=n if d>20 else 512,noverlap=(n if d>20 else 512)-(32 if d<20 else 256),nfft=4096); a.pcolormesh(t+t0,f,20*np.log10(abs(S)+1e-5),vmin=-75,vmax=-15,cmap='magma',shading='nearest'); a.set_ylim(25,900); a.set_yscale('log'); a.set_yticks([41.2,55,82.4,110,164.8,247,330,440,660]); a.set_yticklabels(['E1','A1','E2','A2','E3','B3','E4','A4','E5'])
plt.tight_layout(); plt.savefig('/home/you/ashfall/campaign/speed/v041/music/evidence/wub.png',dpi=70)
