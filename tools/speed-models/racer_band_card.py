import sys; sys.path.insert(0,'/home/you/ashfall/speed/tools/speed-models'); sys.argv=['x']
import numpy as np, racer_band as R, glider_kit as G
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import glob, os
O='/home/you/ashfall/campaign/speed/v030/characters/band/'
names=dict(treble='TREBLE',bass='BASS',alto='ALTO',tenor='TENOR',reed='REED',conductor='CONDUCTOR',feedback='FEEDBACK',encore='ENCORE')
back=dict(treble='#19A7B8',bass='#FF8A1F',alto='#B23CE0',tenor='#2F6BE0',reed='#F2C21B',conductor='#2E9E6B',feedback='#E0367A',encore='#F1D9A8')
font=[f for f in glob.glob('/home/you/ashfall/speed/**/Anton*.ttf',recursive=True)][:1] or glob.glob('/usr/share/fonts/**/Anton*.ttf',recursive=True)
F=ImageFont.truetype(font[0],64) if font else ImageFont.load_default(64)
W,H=720,620; im=Image.new('RGB',(W*4+50,H*2+30),(22,18,28))
for n,k in enumerate(R.BAND):
    me,tex=G.read_bytes(O+k+'.bytes')['band'],Image.open(O+k+'.png').convert('RGB'); tall=k in('treble','bass','conductor','feedback')
    e,a=((-2.3,1.0,3.7),(0,.62,.38)) if tall else ((-2.2,1.05,3.5),(0,.36,.34))
    r=R.draw([(me,tex,(0,0,0))],e,a,(W*2,H*2),36 if tall else 34); A=np.asarray(r).astype(int); m=np.abs(A-A[2,2]).sum(2)>14; m=Image.fromarray((m*255).astype('uint8'))
    c=Image.new('RGB',(W*2,H*2),back[k]); d=ImageDraw.Draw(c); col=tuple(int(int(back[k][i:i+2],16)*.78) for i in(1,3,5))
    for y in range(0,H*2+30,30):
        for x in range(0,W*2+30,30):
            q=max(0,(y/(H*2))-.25)*17; xx=x+(y//30%2)*15; q>1 and d.ellipse((xx-q,y-q,xx+q,y+q),fill=col)
    ol=m.filter(ImageFilter.MaxFilter(13)); c.paste((22,18,28),(0,0),ol); c.paste(r,(0,0),m); c=c.resize((W,H),Image.LANCZOS)
    d=ImageDraw.Draw(c); d.text((26,8),names[k],font=F,fill=(255,250,235),stroke_width=6,stroke_fill=(22,18,28)); im.paste(c,(10+(n%4)*(W+10),10+(n//4)*(H+10)))
__import__('os').makedirs('/home/you/ashfall/speed/deliverables/v030-ui',exist_ok=True); im.resize((im.width*2//3,im.height*2//3),Image.LANCZOS).save('/home/you/ashfall/speed/deliverables/v030-ui/band.jpg',quality=91)
