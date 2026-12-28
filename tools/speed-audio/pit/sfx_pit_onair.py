"""Floor 4, ON AIR (0.4.1): ten noises that nobody else on the first three floors makes (group "onair"). Everything else up there is borrowed (PitSound.Like)."""
from sfx_kit import *
world('onair', 34)
# a fat pigeon: two round notes in the throat; before it dives they climb and end in a cork
def coo(r, f, d, up=1.0): return mx((0, V(r, [f, f*1.12*up, f*.96*up], 'uou', d, .8, rough=.18, breath=.16, vib=.05, vr=17, a=.03, rel=.09)), (0, ev(noise(r, ns(d), 300, 1100)*lfo(d, max(1, round(17*d)), .8), .03, .1), .16))
G('pigeon_idle', lambda r, i: mx((0, coo(r, [330, 295][i], .22)), (.27, coo(r, [300, 330][i], .34), .9)), 2, -25, rg=16)
G('pigeon_tell', lambda r, i: mx((0, coo(r, [340, 370][i], .13, 1.15)), (.15, coo(r, [430, 470][i], .15, 1.25)), (.31, coo(r, [560, 600][i], .24, 1.35)), (.36, whi(r, [[1500, 2100, 2900], [1650, 2300, 3100]][i], .24, .2, .01, .03, .02), .35), (.6, PO(r, 640, .07), .5)), 2, -16.5, rg=40)
# the plate: a wet finger round a glass, then a gong that lets go of a fat ring
def charge(r): d = 1.05; n = ns(d); q = cv([210, 330, 620, 1180], n); p = TAU*np.cumsum(q)/SR; y = (np.sin(p)+.5*np.sin(2.76*p)+.25*np.sin(5.4*p))*np.linspace(.15, 1, n)**1.4; return mx((0, ev(y.astype(F)*lfo(d, 14, .35), .05, .03)), (0, eq(noise(r, n, 700, 5200)*np.linspace(0, 1, n).astype(F)**2, ('hp', 700)), .18), (.0, TIN(r, d, 9, (900, 2600), 'spoon', (.1, .5), .3), .2))
G('dish_tell', lambda r, i: charge(r), 1, -18, rg=40)
def ring(r, i): d = .75; t = tv(d); f = [172, 154][i]; b = np.sin(TAU*(f*t+2.2*np.sin(TAU*11*t)*np.exp(-t*5)))*np.exp(-t*5.5); return hit_bus(mx((0, K(r, 'bell', [523, 466][i], .8, .9), .55), (0, dirt(b.astype(F), 2.4)), (0, PO(r, 260, .12, 2.6), .7), (0, B(r, .05, 400, 5200, 70), .5)), 1.4, grit=.3)
G('dish_do', ring, 2, -15, rg=45)
# a cable that runs over the roof: crack, then fifty cycles in a hurry
G('cableguy_do', lambda r, i: hit_bus(mx((0, W(r, .16, 400, 7000, .85), .6), (.13, B(r, .04, 900, 13000, 120)), (.13, K(r, 'plastic', [820, 700][i], .08), .7), (.14, ELE(r, .5, [100, 120][i], .75, 4), .8), (.15, CK(r, .45, [90, 40], (520, 1300, 2900), .008, a=.003, rel=.2), .4)), 1.3, grit=.3), 2, -14.5, rg=40)
# HOT AIR: he breathes in the whole sky; later it comes out again through a hole
def breath(r): d = 1.35; n = ns(d); w = np.linspace(.05, 1, n).astype(F)**1.6; return mx((0, eq(noise(r, n, 260, 4200)*w, ('pk', 900, 6, .8))), (0, V(r, [95, 120, 170], 'uoa', d, .55, rough=.6, breath=.9, a=.25, rel=.05), .5), (.2, QU(r, [170, 260, 390], 1.05, 34, .5, .2, .05), .28), (.0, CLO(r, .5, 200, 2200, 2), .25))
G('hotair_tell', lambda r, i: breath(r), 1, -15.5, rg=60)
def leak(r): d = 1.9; q = [620, 980, 760, 1240, 700, 1050, 540, 300]; return mx((0, QU(r, q, d, 46, .75, .01, .25, .9)), (0, ev(noise(r, ns(d), 1200, 9000)*lfo(d, 13, .5), .01, .4), .35), (0, TH(150, 70, .2), .5), (d-.12, PO(r, 210, .16, .5), .5))
G('hotair_whistle', lambda r, i: leak(r), 1, -14.5, rg=70)
# THE HEADLINER: a guitar pickup too close to its amp, then the lowest note in town (with a middle that a small speaker can carry)
def feedback(r): d = 1.15; n = ns(d); w = np.linspace(.03, 1, n).astype(F)**1.8; q = cv([392, 392, 398, 784], n); p = TAU*np.cumsum(q)/SR; y = dirt(((np.sin(p)+.4*np.sin(2*p)+.2*np.sin(3.01*p)).astype(F)*w), 2.6); return mx((0, ev(y, .02, .03)), (0, ev(hum(d, 98), .02, .1), .45), (0, B(r, .06, 300, 3000, 50), .4))
G('headliner_tell', lambda r, i: feedback(r), 1, -15.5, rg=80)
def bass(r, i): d = 1.0; n = ns(d); t = tv(d); f = cv([[130, 73, 49], [146, 82, 55]][i], n); p = TAU*np.cumsum(f)/SR; y = np.sin(p)+.7*np.sin(2*p)+.55*np.sin(3*p)+.35*np.sin(5*p); y = dirt((y*np.exp(-t*3.2)).astype(F), 3.4); return hit_bus(mx((0, eq(y, ('hp', 90), ('pk', 420, 5, .8))), (0, B(r, .06, 500, 7000, 70), .5), (0, TH(200, 52, .45, 12, 2.8, 7), .8)), 1.6, grit=.4)
G('headliner_do', bass, 2, -13, rg=80)
# warm air that takes you along
G('updraft', lambda r, i: ev(mx((0, W(r, 1.1, 180+40*i, 2600, .4, 1.4)), (0, noise(r, ns(1.1), 250, 1100)*cv([.2, 1, .7, .1], ns(1.1)).astype(F), .6), (.1, CLO(r, .7, 220, 1900, 4), .3)), .05, .35), 2, -20, rg=22)
