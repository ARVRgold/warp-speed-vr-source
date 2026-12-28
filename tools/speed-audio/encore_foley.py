"""Warp Speed motion and scoring cues. Run after older Wave 7 tools. Numpy, scipy, no samples."""
from encore_band import SA, SR, R, TAU, axe, bp, filt, kit, noise, norm, osc, time, edge, wav, hz
import numpy as np
from numpy import exp, sin, pi, tanh
from measure import momentary_max

folder=SA/'SpeedAudio'
def add(x, at, y, gain):
    start=round(at*SR)
    n=min(len(y),len(x)-start)
    if n>0: x[start:start+n]+=gain*y[:n]

def printcue(name,x,level,cut=7200):
    x=bp(x,51,cut,4)*edge(time(len(x)/SR),.00036,.03)
    # Keep different takes near the same momentary loudness even on small speakers.
    target=level-momentary_max(x,SR)
    y=x*10**(target/20)
    y=.707*tanh(y/.707)
    print(name,round(momentary_max(y,SR),1),round(20*np.log10(np.max(abs(y))),1))
    wav(folder/(name+'.wav'),y)

def clack(t,body,fall=74):
    out=osc(t,body,body*.6,150)*exp(-fall*t)
    out+=.48*osc(t,body*2.39)*exp(-fall*t*.84)
    out+=.55*noise(t,1800,7600)*exp(-163*t)
    return out*edge(t,.00044)

def air(t,peak,fall,weight):
    # Broadband turbulence through a narrow inlet, with a travelling band of resonances.
    env=np.where(t<peak,(t/peak)**1.9,exp(-fall*(t-peak)))
    breath=noise(t,97,500)*.42+noise(t,470,2250)*.18+noise(t,2600,8500)*.046
    for i,f in enumerate([240,420,740,1260,2100]):
        at=peak-.047+.031*i
        breath+=weight*noise(t,.71*f,1.31*f)*exp(-((t-at)/.065)**2)
    return breath*env

def name(k,i):
    return k+('_'+str(i) if i else '')

def movement():
    for i in range(3):
        t=time(.86)
        x=air(t,.105+.017*i,6+i,.25)*.74
        add(x,.012,clack(t,245+i*24),.63)
        add(x,.054,kit('kick',i),.76)
        add(x,.09,noise(t,1000,4400)*exp(-6*t)*edge(t,.053),.22)
        add(x,.128,osc(t,198+i*18,-92,9)*exp(-6*t)*edge(t,.031),.36)
        # A pressure release, a compressed spring, then a brief metallic harmonic.
        add(x,.075,osc(t,310+i*11,-120,16)*exp(-10*t)*edge(t,.03),.20)
        printcue(name('boost_pad',i),x,-17.7)
        t=time(.69)
        x=air(t,.068+.009*i,10.2,.14)*.41
        add(x,0,clack(t,371+31*i),.58)
        add(x,.025,kit('tom0',i),.79)
        add(x,.052,osc(t,614+i*24,-475,9)*exp(-9*t)*edge(t,.006),.56)
        add(x,.035,clack(t,873+26*i,48),.25)
        printcue('jump_pad_'+str(i),x,-17.8)
        t=time(.46)
        x=clack(t,625+25*i)*.53+air(t,.062,17,.11)*.34
        for j,m in enumerate(((69,76),(72,79),(64,71))[i]):
            z=TAU*hz(m)*t
            y=(sin(z)+.31*sin(2.006*z)+.24*sin(3.99*z)*exp(-21*t))*exp(-14*t)*edge(t,.0016)
            add(x,.012+j*.075,y,.46+j*.06)
        printcue(name('boost_pickup',i),x,-20.3)
        t=time(.65)
        x=air(t,.104+i*.017,8.6,.09)*.61
        x+=.42*osc(t,93,85,16)*exp(-12*t)*edge(t,.023)
        printcue(name('kill_rush',i),x,-23.5)
        t=time(.84)
        x=air(t,.11,10,.14)*.24
        # One recognizable three-note call with small changes of attack and spacing.
        for j,m in enumerate((57,64,69)):
            add(x,.055+j*(.088+i*.006),axe(m,'lead',.32 if j!=2 else .92,1,i),.29 if j<2 else .38)
        add(x,.246,kit('snare',i),.51)
        printcue(name('killstreak_ready',i),x,-19.4,4400)
    for i,k in enumerate(('glider_open','glider_open_1','glider_fold')):
        t=time(.56)
        shut=i==2
        x=air(t,.068 if shut else .134+.013*i,14,.10)*.24
        for j,start in enumerate((.01,.071,.108,.184,.205)):
            add(x,start*(1+.04*i),clack(t,280+98*j+12*i),.76 if j in (0,3) else .27)
        # Fabric snaps taut, followed by a smaller secondary flutter.
        for j,start in enumerate((.11,.175,.224,.268,.307)):
            add(x,start,noise(t,190,2770)*exp(-64*t)*edge(t,.0015),.71/(1+.48*j))
        if shut: add(x,.32,clack(t,719),.93)
        printcue(k,x,-19.3 if not shut else -21)
    for i in range(2):
        t=time(.71)
        x=air(t,.097+i*.029,8,.29)
        for j,at in enumerate((.006,.068,.119,.16,.193)):
            add(x,at,clack(t,262+63*j+19*i),.38/(1+.14*j))
        printcue(name('track_surge',i),x,-18.6)

def confirms():
    # Each starts with a physical crack at zero. The punctuation after it carries the tier.
    groups={'':[(45,),(43,),(48,),(40,)],'close':[(38,),(40,)],'head':[(47,),(50,)],
            'streak':[(45,52),(43,50)],'rampage':[(45,48,52),(40,43,47)]}
    for group,takes in groups.items():
        for i,roots in enumerate(takes):
            t=time(.49+.100*(len(roots)-1))
            x=.28*clack(t,388+i*24,79)
            add(x,0,kit('kick',i),.78)
            add(x,.006,kit('snare',i),.56)
            for j,m in enumerate(roots):
                end=j==len(roots)-1
                at=j*.105
                dur=.61 if end else .211
                for side in [-1,1]:
                    add(x,at+.006+.004*side,axe(m,'power' if end else 'mute',dur,side,i),.48 if end else .41)
                if j>0: add(x,at,kit('tom1',i),.28)
            if group=='head':
                f=hz(roots[0]+24)
                add(x,.037,osc(t,f,1.53*f,16)*edge(t,.003)*exp(-14*t),.42)
            if group=='close':
                add(x,.012,noise(t,160,620)*exp(-20*t),.52)
                add(x,.048,kit('tom0',i),.54)
            if group=='rampage':
                add(x,.21,kit('crash',i),.21)
                add(x,.21,axe(roots[-1]+12,'lead',.77,-1,i),.28)
            # A small room and a fast choke, no lingering drone between kills.
            dry=x.copy()
            for d,a in [(.021,.143),(.033,-.09),(.054,.062),(.11,.045)]:
                add(x,d,dry,a)
            printcue('kill_confirm_'+(group+'_' if group else '')+str(i),x,-16.3 if group else -17.2,3760)

if __name__=='__main__':
    movement()
    confirms()
