#!/usr/bin/env python3
"""Can a player see the sky through a joint of a closed building? check_slits.py <installed map folder>
Looks round from every open spot of a grid on the floors -5, 0 and 5 (cell maps built with roomkit) and lists where rays get out."""
import os,sys,time,numpy as np
sys.path.insert(0, os.path.expanduser("~/ashfall/tools/mapforge"))
from mapforge.mapdata import MapData
t0=time.time(); B=MapData(sys.argv[1]).render_bvh(); n=1080; a=np.arange(n)*2*np.pi/n; out={}
for y in (-5.0,0.0,5.0):
    X,Z=np.meshgrid(np.arange(-28.4,31,1.25),np.arange(-28.4,31,1.25)); E=np.stack([X.ravel(),np.full(X.size,y+1.3),Z.ravel()],1)
    d=np.repeat([[0,-1.0,0]],len(E),0); h=B.intersect(E.astype(np.float32),d.astype(np.float32),3.0); up=B.intersect(E.astype(np.float32),(-d).astype(np.float32),14.0); ok=(np.abs(np.asarray(h[0])-1.3)<.1)&(np.asarray(h[1])>=0)&(np.asarray(up[1])>=0); E=E[ok]; bad=0
    for tilt in (0.0,0.25,-0.2):
        D=np.stack([np.cos(a),np.full(n,tilt),np.sin(a)],1); D/=np.linalg.norm(D,axis=1,keepdims=True); O=np.repeat(E,n,0); DD=np.tile(D,(len(E),1)); h=B.intersect(O.astype(np.float32),DD.astype(np.float32),300.0); m=np.flatnonzero(np.asarray(h[1])<0)
        # an eye that sees much sky stands inside a wall or outside: not a player's eye
        cnt=np.bincount(m//n,minlength=len(E)); m=m[cnt[m//n]<25]; bad+=len(m)
        for i in m:                                                  # where: between the last surfaces beside the ray
            s=DD[i]; side=np.cross(s,[0,1.0,0]); side/=np.linalg.norm(side); q=B.intersect(np.repeat(O[i:i+1],2,0).astype(np.float32),np.array([s+side*.012,s-side*.012],np.float32),300.0); tt=[float(v) for v,j in zip(q[0],q[1]) if j>=0]
            if tt: p=O[i]+s*min(tt); out.setdefault((round(p[0]*2)/2,round(p[1]/5)*5,round(p[2]*2)/2),[]).append(np.round(np.r_[O[i],p],2).tolist())
    print("floor",y,"eyes",len(E),"rays to the sky",bad,"%.0f s"%(time.time()-t0),flush=True)
for k,v in sorted(out.items(),key=lambda q:-len(q[1]))[:22]: print(k,len(v),"eye",v[0][:3],"at",v[0][3:])
