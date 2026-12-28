"""How far the drums stand out (dB, 95th percentile over median of 10 ms energy): below 150 Hz, 1 to 6 kHz, above 6 kHz; and the width of the guitars (side over mid, 300 Hz to 5 kHz)."""
from rig41 import *
from concurrent.futures import ThreadPoolExecutor
E_=SA/'Soundscape/Encore'; P_=SA/'Soundscape/Playlist'
def m(x):
    y=x.mean(1); o=[]
    for k in ((('lp',150),),(('hp',1000),('lp',6000)),(('hp',6000),)): z=eq(y,*k,*k); n=len(z)//480; e=(z[:n*480].reshape(n,480)**2).mean(1); o.append(10*np.log10(np.quantile(e,.95)/(np.median(e)+1e-12)))
    b=eq(x,('hp',300),('lp',5000)); o.append(20*np.log10((b[:,0]-b[:,1]).std()/(b.sum(1)).std())); return o
def r(f): return sf.read(f,dtype='float32')[0]
J={**{t+' lap1':[E_/t/'base.ogg'] for t in ('star_jar','tape_deck','underpass','static','windfall','scrapheap','ceasefire')},**{t+' lap3':[E_/t/(k+'.ogg') for k in ('base','drive','lead')] for t in ('star_jar','tape_deck','windfall')},'OLD tape_deck lap1':[OLD/'Soundscape/Encore/tape_deck/base.ogg']}
def one(i): k,f=i; return k,m(sum(r(q) for q in f))
with ThreadPoolExecutor(3) as ex:
    for k,o in ex.map(one,J.items()): print(k.ljust(22),' '.join(f'{v:6.1f}' for v in o))
