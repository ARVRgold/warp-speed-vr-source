"""Dead Air Club. Original ENCORE score and wind-through-metal boosts.
Run with numpy, scipy and ffmpeg. Use --demo to hear eight bars before printing the loops.
All takes are synthesized, including the kit and amp. No soundfonts or external samples.
"""
from pathlib import Path
import sys, subprocess, wave, uuid, functools
import numpy as np
from scipy import signal as sig
from numpy import exp, sin, pi, tanh, sqrt

ROOT = Path(__file__).resolve().parents[2]
SA = ROOT/'Assets/StreamingAssets/PlayableR23'
SR = 48000
BEAT = 60/128
Q = 22500
TAU = 2*pi
R = np.random.default_rng(420128)

def time(s):
    return np.arange(round(s*SR))/SR

def norm(x, amp=1):
    return x*(amp/max(1e-9,np.max(abs(x))))

def filt(x, f, typ='lowpass', n=2):
    return sig.sosfilt(sig.butter(n,f,typ,fs=SR,output='sos'),x,axis=0)

def bp(x,lo,hi,n=2):
    return filt(x,[lo,hi],'bandpass',n)

def noise(t,lo,hi):
    a=bp(R.normal(size=len(t)),lo,hi)
    return a/a.std()

def edge(t,a=.001,r=.02):
    return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/r)

def hz(m):
    return 440*2**((m-69)/12)

def osc(t, f, fall=0, k=50):
    return sin(TAU*(f*t+fall*(1-exp(-k*t))/k))

def wav(path,x):
    with wave.open(str(path),'wb') as h:
        h.setparams((1 if x.ndim==1 else x.shape[1],2,SR,0,'NONE','NONE'))
        h.writeframes(np.rint(np.clip(x,-1,1)*32767).astype('<i2').tobytes())

def kit(name, take):
    # Two skins, wires, beater and air. The velocities select different hits.
    d=[1,.989,1.013,.98,1.024][take]
    if name=='kick':
        t=time(.46)
        x=osc(t,55*d,110,62)*exp(-10*t)+.34*osc(t,101*d,144,67)*exp(-30*t)
        x+=.19*noise(t,1300,5600)*exp(-155*t)+.21*noise(t,160,490)*exp(-42*t)
        x=tanh(x*1.65)
    elif name in ('snare','ghost'):
        t=time(.49)
        x=(osc(t,196*d,72,56)*exp(-16*t)+.47*osc(t,341*d,90,70)*exp(-29*t)
            +.26*osc(t,546*d,50)*exp(-35*t)+.27*noise(t,480,1450)*exp(-26*t))
        x+=noise(t,1300,11000)*(.46*exp(-14*t)+.35*exp(-54*t))*(1-.65*exp(-480*t))
        x+=.3*noise(t,4200,9200)*exp(-75*t)
        x=tanh(x*1.4)
    elif name.startswith('tom'):
        t=time(.62)
        f=[103,138,166][int(name[-1])]*d
        x=osc(t,f,43,25)*exp(-8*t)+.5*osc(t,f*1.52,34,41)*exp(-17*t)
        x+=noise(t,1050,5400)*(.27*exp(-98*t)+.06*exp(-12*t))
    else:
        close,openhat,ride = name=='hat',name=='open',name=='ride'
        t=time(.14 if close else .48 if openhat else 1.2 if ride else 2.4)
        # Inharmonic cymbal partials and stick, with slow beating in the wash.
        f=R.uniform(3300,13800,32)
        bell=sum(sin(TAU*(z*t+R.random())) for z in f)/4
        top=noise(t,6850,15400)
        dark=noise(t,3100 if close or openhat else 1700,7400)
        dec=41 if close else 10 if openhat else 4.6 if ride else 2.65
        x=(.45*bell+.62*top+.38*dark)*exp(-dec*t)*(.90+.10*sin(TAU*7.4*t))
        x+=.35*dark*exp(-75*t)
        if ride: x+=.66*osc(t,3640*d)*exp(-13*t)+.25*osc(t,2310*d)*exp(-9*t)
        if name=='crash': x+=.50*dark*exp(-3.2*t)*(1-exp(-42*t))
        x=tanh(x*.68)
    return norm(x*edge(t,.00045,.025))

@functools.lru_cache(maxsize=200)
def table(n, pick, pickup):
    # Pluck at pick/L and take the string velocity at pickup/L.
    h=np.arange(1,n+1)
    out=np.zeros(2049,dtype=complex)
    out[1:n+1]=1j*sin(pi*h*pick)*sin(pi*h*pickup)/h**1.12
    w=norm(np.fft.irfft(out))
    return np.r_[w,w[0]]

def string(t,midi,side,style):
    f=hz(midi+R.normal(0,.029)+side*.028)
    lead=style=='lead'
    bass=style=='bass'
    mute=style=='mute'
    detune=.021*exp(-32*t)+.0026*sin(TAU*4.6*t)+.0007*sin(TAU*32.7*t)
    if lead: detune+=.006*sin(TAU*5.8*t)*np.minimum(t*3,1)-.083*exp(-48*t)
    phase=np.cumsum(f*(1+detune)/SR)%1*4096
    u=phase.astype(int)
    bright=table(min(58,int(9500/f)),.19+side*.04,.12 if not bass else .24)
    warm=table(min(12,int(3600/f)),.29,.21)
    def read(a): return a[u]+(phase-u)*(a[u+1]-a[u])
    decay=exp(-t*(19 if mute else 5.2 if not lead else 2.8))
    x=read(warm)*(1-.72*decay)+read(bright)*decay
    # Inharmonic metallic fret buzz disperses more at the top of the string.
    if not bass:
        for partial in (2,3,5,8,11):
            x+=.36/partial**.72*sin(TAU*(f*partial*(1+.00012*partial**2)*t+.14*sin(TAU*(2+side*.7)*t)+R.random()))*exp(-partial*.48*t)
        x+=.014*noise(t,650,4200)*exp(-13*t)
    x+=.106*noise(t,900,5800)*exp(-91*t)
    return x*exp(-t*(12 if mute else 1.6 if bass else 1.25))*edge(t,.0009,.014)

@functools.lru_cache(maxsize=560)
def axe(m,style,duration,side,take):
    t=time(duration*BEAT)
    x=string(t,m,side,style)
    if style in ('power','mute'):
        for j,step in enumerate((7,12)):
            shift=int((.003+.002*R.random())*SR*(j+1))
            x[shift:]+=(.78-.19*j)*string(t,m+step,side,style)[:-shift]
    if style=='bass':
        bottom=filt(x,360)
        y=bottom*.92+bp(tanh(3.5*x),250,3100)*.41
        y+=.58*osc(t,hz(m),3)*exp(-1.8*t)
        return norm(tanh(1.65*y)*edge(t,.002,.027))
    # Two different cabinets with a soft cone rolloff and a little off-axis bite.
    y=bp(x,105,5200)
    y=tanh((y+.14*y*y)*4.3)
    y=tanh(3.6*bp(y,85,5000)+.14)
    y=bp(y,92,4900+side*400,3)
    y+=.76*bp(y,1050+180*side,2850+160*side)
    y+=.5*bp(y,2950+130*side,3800+180*side)
    y-=.23*np.roll(y,13+side*2)
    y+=.17*np.roll(y,37-side*4)
    y-=.14*np.roll(y,68+side*5)
    y-=.38*bp(y,370,670)
    if style=='lead':
        y=filt(y,3700)*(.76+.24*exp(-7*t))
    else: y*=.87+.13*exp(-11*t)
    if style=='mute': y*=exp(-5*t)
    return norm(y*edge(t,.0015,.019))

def boost():
    # A short intake, slipstream and the jingle of loose metal. Pitch comes from the gate.
    for i,name in enumerate(('boost_ring','boost_ring_1','boost_ring_2')):
        t=time(.43+.036*i)
        p=.050+i*.006
        u=np.maximum(t-p,0)
        env=np.where(t<p, (t/p)**2, exp(-u*(12-i)))
        x=noise(t,230,1700)*env*.20+noise(t,2200,9900)*env*.053
        x+=noise(t,92,350)*env*.25
        x+=osc(u,78+6*i,116,44)*exp(-24*u)*.56
        for j in range(4):
            z=np.maximum(u-j*.012,0)
            x+=.026*osc(z,2890+R.random()*4200)*exp(-52*z)
        x=bp(tanh(1.16*x),68,11500)*edge(t,.002,.05)
        wav(SA/'SpeedAudio'/(name+'.wav'),norm(x,.36))

# Roots on guitar, written in eight-bar phrases. A Dorian colour over the
# suspended D5, but the big refrain resolves in A natural minor.
A,C,D,E,F,G=45,48,50,40,41,43
form=[
 ('hook',[A,A,F,G,A,C,D,E]),
 ('verse',[A,A,C,G,A,A,F,E]),
 ('lift',[D,F,A,G,D,F,E,E]),
 ('chorus',[A,F,C,G,A,F,D,E]),
 ('verse',[A,G,A,G,C,C,D,E]),
 ('bridge',[F,F,D,D,A,G,F,E]),
 ('chorus',[A,F,C,G,A,F,D,E]),
 ('hook',[A,A,F,G,A,C,G,E])]
# "Long-short, fall and answer" line. Quarter-note positions.
motif=[
 [(0,76,.7),(.75,79,.21),(1,81,1.34),(2.5,79,.44),(3,76,.95)],
 [(0,72,1.43),(1.5,74,.45),(2,76,.65),(3.5,72,.42)],
 [(0,69,.72),(.75,72,.21),(1,76,1.4),(2.5,72,.48),(3,69,.96)],
 [(0,71,1.25),(1.5,74,.4),(2,79,1.4),(3.5,77,.44)]]
refrain=[
 [(0,69,1.4),(1.5,76,.45),(2,76,.46),(2.5,79,1.36)],
 [(0,77,1.48),(1.5,76,.45),(2,72,1.44),(3.5,69,.48)],
 [(0,67,.9),(1,72,.48),(1.5,74,.47),(2,76,1.9)],
 [(0,74,1.44),(1.5,71,.44),(2,67,.9),(3,71,.44),(3.5,72,.48)]]

def room(x,seconds,amount):
    w=time(seconds)
    for side in range(2):
        kernel=noise(w,170,6900)*exp(-7*w/seconds)*(w>.011)
        for k in [.014,.023,.032,.045,.064]:
            kernel[round((k+R.uniform(0,.004))*SR)]+=10
        kernel*=amount/sqrt(np.sum(kernel**2))
        tail=sig.oaconvolve(x[:,side],kernel)
        tail[:len(kernel)-1]+=tail[len(x):]
        x[:,side]+=tail[:len(x)]

def band(bars):
    n=bars*4*Q
    kitbank={k:[kit(k,i) for i in range(5)] for k in ('kick','snare','hat','open','ride','crash','tom0','tom1','tom2')}
    drums,bass,guitars,answer,solo=[np.zeros((n,2),np.float32) for _ in range(5)]
    def put(buf,at,x,level,pan=0,jitter=.003):
        p=round(at*Q+R.normal(0,jitter)*SR)%n
        data=x[:,None]*np.array([sqrt(1-pan),sqrt(1+pan)])*level
        a=min(n-p,len(x))
        buf[p:p+a]+=data[:a]
        if len(x)>a: buf[:len(x)-a]+=data[a:]
    def hit(k,beat,vol,pan=0,buf=drums):
        put(buf,base+beat,kitbank[k][R.integers(5)],vol*R.uniform(.91,1.04),pan,.002 if k=='kick' else .004)
    def notes(buf,line,vol,pan=0,shift=0):
        for beat,m,d in line:
            put(buf,base+beat,axe(m+shift,'lead',d,1 if pan>0 else -1,R.integers(2)),vol,pan)
    def chord(buf,beat,m,d,vol,mute=False):
        for side in (-1,1):
            put(buf,base+beat+.007*side,axe(m,'mute' if mute else 'power',d,side,R.integers(2)),vol*1.56*R.uniform(.92,1.04),.82*side,.004)
    for bar in range(bars):
        section,roots=form[bar//8]
        i=bar%8
        m=roots[i]
        base=bar*4
        fill=i==7
        bridge=section=='bridge'
        chorus=section=='chorus'
        verse=section=='verse'
        half=bridge and i<4
        if i==0 or (i==4 and not verse) or chorus and i in (2,6):
            hit('crash',0,.30,-.42 if i%4 else .41)
        kicks=([0,1.5,3.25] if half else
               [0,.75,1.5,2,2.5,3.5] if chorus else
               [0,1.5,2,2.75] if i%2 else [0,.5,1.75,2.5,3.5])
        for b in kicks:
            if not fill or b<=2: hit('kick',b,.76 if b%1==0 else .65)
        for b in ([2] if half else [1,3]):
            if not fill or b<2: hit('snare',b+.011,.57,-.04)
        if i%2 and not half: hit('snare',1.74,.145,-.05)
        if fill:
            for k,b in enumerate([2,2.25,2.5,2.75,3,3.25,3.5,3.75]):
                if k in (1,5) and bar%16==7: continue
                hit(['snare','snare','tom2','tom2','tom1','tom0','snare','snare'][k],b,
                    [.58,.33,.52,.39,.58,.55,.50,.68][k],(k-3)*.087)
        elif i==3:
            hit('snare',3.49,.39)
            hit('snare',3.74,.29)
        for j in range(8):
            if fill and j>=4: break
            if half:
                if j%2==0 or j in [3,7]: hit('tom0',j/2,.40 if j%2==0 else .30,.35)
            else:
                k='ride' if chorus else 'open' if j==7 or (not verse and j%2==0) else 'hat'
                hit(k,j/2,.195 if j%2==0 else .133,.45 if chorus else -.31)
            if j%2: hit('hat',j/2-.25,.093,.27,solo)
        for b in ([.5,1.5,2.5,3.5] if not half else [1,3]):
            if not fill: hit('snare',b,.25,.09,solo)
        # Bass carries the verse. Leave gaps so every two bars have a breath.
        for j in range(8):
            if half and j%2: continue
            if fill and j>=6: continue
            a=m-12
            if j==5 and i%2==0: a+=7
            if j==6 and i%2: a+=12
            if j==7 and i%2 and not fill:
                dest=roots[(i+1)%8]-12
                a=dest+(1 if a>=dest else -1)
            put(bass,base+j*.5,axe(a,'bass',.92 if half else .485,0,j%2),.34 if j%2==0 else .29)
        if half:
            chord(guitars,0,m,3.78,.116)
        elif verse:
            for b in ([0,.5,1.5,2.75,3.5] if i%2==0 else [0,.75,1.5,2.5]):
                chord(guitars,b,m,.4 if b!=1.5 else .86,.184 if b==1.5 else .15,b!=1.5)
        elif chorus:
            for b,d in [(0,1.43),(1.5,.46),(2,.46),(2.5,1.43)]:
                chord(guitars,b,m,d,.17)
        elif section=='lift' or bridge:
            for j in range(8):
                if not fill or j<6: chord(guitars,j/2,m,.48,.14+.005*i,i<4)
        else:
            for b,d in [(0,.7),(.75,.23),(1,1.38),(2.5,.42),(3,.89)]:
                if not fill or b<3: chord(guitars,b,m,d,.165,d<.45)
        # The second pass opens up the rhythm section and introduces a second melody.
        if not half:
            for b in ([.5,1.5,2.5,3.5] if verse else [0,1.5,2.75]):
                if not fill or b<2.75: chord(answer,b,m+12,.42 if verse else .91,.109)
        if section=='hook' or chorus:
            line=(motif if section=='hook' else refrain)[i%4]
            if fill: line=[(0,71,.72),(.75,74,.21),(1,76,1.42),(2.5,74,.44),(3,71,.86)]
            notes(guitars,line,.168,-.14)
            notes(solo,line,.125,.33,-12)
        elif verse:
            line=[(.5,m+19,.42),(1,m+24,.47),(1.5,m+19,.47),(2.5,m+24,1.4)]
            notes(answer,line,.138,.19)
            if i%2: notes(guitars,[(2,76,.43),(2.5,74,.42),(3,72,.95)],.109,-.14)
        else:
            notes(guitars,[(0,m+19,1.94),(2,m+24,1.92)],.119,.08)
            notes(answer,[(b*.5,m+v,.46) for b,v in enumerate([12,19,24,19,12,24,19,24])],.129,-.35)
        if i in (3,7): hit('crash',3.5,.156,.4,answer)
    room(drums,.53,.295)
    room(guitars,.74,.27)
    room(answer,.92,.245)
    room(solo,.81,.193)
    for buf in (guitars,answer,solo):
        buf+=np.roll(buf[:,::-1],round(Q*.75),axis=0)*.102
    # Same bus curve applied when monitoring the three layers.
    bed=drums+.88*bass+guitars
    out=[]
    for buf,scale in ((bed,.57),(answer,.64),(solo,.76)):
        buf[:]=.78*tanh(buf*scale/.78)
        out.append(buf)
    return out

def meta(path,folder=False):
    key=uuid.uuid5(uuid.NAMESPACE_URL,'speed:dead-air:'+path.name).hex
    Path(str(path)+'.meta').write_text('fileFormatVersion: 2\nguid: '+key+'\n'+('folderAsset: yes\n' if folder else '')+
        'DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')

def render():
    boost()
    demo='--demo' in sys.argv
    layers=band(8 if demo else 64)
    target=SA/'Soundscape/Encore'
    if not demo:
        target.mkdir(exist_ok=True)
        meta(target,True)
    mix=0
    for i,(stem,buf) in enumerate(zip(('club','drive','rafters'),layers)):
        mix=mix+buf
        print(stem,'mix peak',np.max(abs(mix)),'rms',np.mean(mix**2)**.5,flush=True)
        if demo:
            wav(Path('take%d.wav'%i),mix*.82)
        else:
            dest=target/(stem+'.ogg')
            subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-',
                '-c:a','libvorbis','-q:a','5','-flags:a','+bitexact','-fflags','+bitexact',str(dest)],
                input=buf.astype('<f4').tobytes(),check=True)
            meta(dest)

if __name__=='__main__': render()
