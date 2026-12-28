"""0.4.1: how far below the middle of its sight the top of every painted gun lies (meters): the last column of the table in R41SightHousing.cs."""
import sys,json,struct,numpy as np
D='/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/WeaponSkins/'
idx={r['id']:r for r in json.load(open(D+'index.json'))['profiles']}
def meshes(path):
    b=open(path,'rb').read();ver,n=struct.unpack_from('<ii',b,4);o=12
    for _ in range(n):
        l,=struct.unpack_from('<i',b,o);o+=4;art=b[o:o+l].decode();o+=l;part,v,i=struct.unpack_from('<iii',b,o);o+=12
        step=52 if ver==2 else 44;raw=np.frombuffer(b,np.uint8,v*step,o).reshape(v,step);o+=v*step;t=np.frombuffer(b,'<i4',i,o).reshape(-1,3);o+=4*i
        yield art,part,raw[:,:12].copy().view('<f4').reshape(-1,3),t
# gun: center y, center z, z half range (model units), clearance below the center
S={'mk18':(.13,.10,.03,.92),'m1014':(.139,.10,.03,1),'mp5':(.1562,.10,.03,.684),'mp9':(.118,.10,.03,1),'rfb':(.165-.006/.8,.10,.03,.8),'akm':(.161,.0125,.02,.945),'cx4':(.16,.0125,.02,.855),'fal':(.146,.0125,.02,1.038),'s85':(.135-.0089-.0113,.0125,.02,1.12),'magnum':(.118,.11,.02,.84)}
for g,(y,z,h,sc) in S.items():
    for s in idx[g]['skins']:
        off={(a['name'],p['index']):p['offset'] for a in idx[g]['arts'] for p in (a.get('parts') or [])}
        best=-9;over=-9
        for art,part,v,t in meshes(D+(s.get('file') or idx[g]['file'])):
            if not len(v):continue
            v=v+np.array(off.get((art,part),[0,0,0]));c=v[t].reshape(-1,3) if len(t) else v
            # sample triangles densely
            tr=v[t];k=np.array([[i/6,j/6,1-i/6-j/6] for i in range(7) for j in range(7-i)]);p=np.einsum('kb,tbc->tkc',k,tr).reshape(-1,3)
            m=(abs(p[:,0])<.012)&(abs(p[:,2]-z)<h);q=p[m]
            if len(q):
                lo=q[q[:,1]<y-.016/sc];best=max(best,lo[:,1].max() if len(lo) else -9);over=max(over,q[:,1].max())
        print('%s|%s %.4f'%(g,s['id'],(y-best)*sc))
