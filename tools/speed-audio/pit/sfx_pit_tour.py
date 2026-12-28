"""Floor 7, DEAD ON TOUR (0.5.0): what nobody on the other floors makes (group "tour"). The dead are felt, foam and buttons, so nothing here is wet or cruel: cloth, wood, tin, one big rubber worm and forty sleepy throats. Everything else is borrowed (PitSound.Like)."""
from sfx_kit import *
world('tour', 34)
def soft(y, a=.001, rel=.04): return ev(np.asarray(y, F), a, rel)
def hollow(y, wet=.25, t=.5): return room(y, wet, t, 'room', 7)
# ------------------------------------------------------------------ the crowd
def stomp(r, i):       # thirty soft shoes at the same moment, never quite the same moment
    return hit_bus(mx((0, TH([120, 108, 132][i], 46, .22, 16, 2.4, 12), .9), *[(abs(r.normal(0, .016)), B(r, .07, 140, r.uniform(900, 2200), 50), r.uniform(.12, .4)) for _ in range(14)], *[(r.uniform(0, .05), CLO(r, .14, 260, 2400, 1), .18) for _ in range(4)]), 1.5, grit=.3)
G('fan_stomp', stomp, 3, -21, rg=60)
G('fan_limb', lambda r, i: hit_bus(mx((0, RIP(r, .16, 90, 300), .7), (0, PO(r, 260+70*i, .10, 2.0, .5)), (.07, K(r, 'plastic', [900, 1150, 760][i], .06), .5), (.13, K(r, 'plastic', [1200, 980, 1400][i], .05), .35), (.17, K(r, 'plastic', [1050, 1300, 880][i], .05), .22))), 3, -19, rg=26)
G('fan_plug', lambda r, i: soft(mx((0, PO(r, [620, 720, 560][i], .13, 2.8, .3)), (.05, whi(r, [[1500, 2400], [1700, 2700], [1350, 2200]][i], .10, .2, 0, .005, .06), .3), (.02, SQ(r, .10, 900, 420, .6), .35)), .0005), 3, -16.5, rg=34)
G('fan_moan', lambda r, i: soft(V(r, [[105, 128, 96], [92, 104, 124, 90], [128, 110, 98]][i], ['oau', 'uoa', 'aou'][i], [.95, 1.2, .85][i], .85, rough=.18, breath=.35, vib=.02, vr=3.5, drive=.8), .05, .2), 3, -25, rg=22)
G('fan_grab', lambda r, i: mx((0, CLO(r, .34, 200, 3000, 3), .9), (0, V(r, [[150, 210, 170], [135, 190, 160]][i], 'uao', .42, .9, rough=.2, breath=.3), .7), (.04, TH(150, 70, .14), .5)), 2, -18, rg=20)
def cheer(r, i): L = 1.9; return soft(mx(*[(r.uniform(0, .3), V(r, [r.uniform(130, 330), r.uniform(200, 420), r.uniform(140, 300)], r.choice(['eae', 'uae', 'oeo', 'aea']), r.uniform(1.0, 1.5), r.uniform(.8, 1.2), rough=.12, breath=.3), .22) for _ in range(12)], (0, noise(r, ns(L), 500, 4200)*cv([0, .5, .3, 0], ns(L)).astype(F), .25), *[(r.uniform(.1, 1.6), B(r, .02, 900, 5200, 160), .2) for _ in range(40)]), .05, .5)
G('fan_cheer', cheer, 2, -17, rg=70)
# ------------------------------------------------------------------ boards
G('board_take', lambda r, i: hit_bus(mx((0, K(r, 'wood', 420, .12), .8), (.05, K(r, 'wood', 560, .10), .5), (0, CLO(r, .16, 300, 2800, 1), .4))), 1, -21, rg=12)
G('board_nail', lambda r, i: hit_bus(mx((0, K(r, 'wood', [230, 260, 205][i], .20)), (0, K(r, 'iron', [1300, 1450, 1180][i], .09), .5), (0, B(r, .03, 800, 6000, 110), .6), (.15, K(r, 'wood', [250, 285, 225][i], .18), .9), (.15, K(r, 'iron', [1550, 1650, 1380][i], .08), .45)), 1.5), 3, -15.5, rg=22)
G('board_rip', lambda r, i: hit_bus(mx((0, CK(r, .30, [60, 220], (260, 700, 1500), .01, .5), .8), (.12, RIP(r, .20, 100, 380), .5), (.26, K(r, 'wood', [310, 270][i], .22)), (.26, B(r, .05, 400, 4800, 70), .6), (.48, K(r, 'wood', [390, 340][i], .14), .5), (.60, K(r, 'wood', [450, 380][i], .10), .3))), 2, -16, rg=36)
G('board_knock', lambda r, i: hollow(mx((0, K(r, 'wood', [150, 170, 138][i], .22)), (0, TH(140, 62, .16), .7), (.02, B(r, .05, 200, 1800, 60), .4)), .3, .5), 3, -19, rg=28)
# ------------------------------------------------------------------ the road
G('van_bump', lambda r, i: hit_bus(mx((0, TH(150, 44, .40, 14, 2.6, 8)), (0, K(r, 'iron', [190, 165][i], .35), .7), (0, B(r, .08, 250, 5000, 50), .8), (.06, TIN(r, .6, 22, (300, 2600), 'tin'), .45), (.22, K(r, 'wood', 280, .15), .5)), 1.7, grit=.4), 2, -13.5, rg=40)
G('van_wiper', lambda r, i: soft(mx((0, QU(r, [520, 760, 640], .26, 70, .5, .02, .05), .5), (0, noise(r, ns(.3), 700, 4200)*cv([0, 1, .5, 0], ns(.3)).astype(F), .5), (.30, K(r, 'plastic', 300, .08), .7), (.36, QU(r, [700, 480, 560], .24, 70, .5, .02, .06), .4), (.62, K(r, 'plastic', 260, .08), .6))), 1, -17, rg=16)
G('van_fan', lambda r, i: hit_bus(mx((0, TH(130, 60, .22), .9), (0, K(r, 'tin', [240, 270][i], .30), .8), (.02, CLO(r, .25, 220, 2600, 2), .5), (.10, V(r, [220, 300, 180], 'uae', .35, .9, rough=.15, breath=.3), .45))), 2, -17, rg=26)
def horn(r): t = tv(1.15); y = sum(np.sign(np.sin(TAU*f*t))*g for f, g in ((311, 1), (392, .9), (466, .7))); y = eq(norm(y.astype(F)), ('hp', 220), ('pk', 900, 6, .9), ('lp', 3000)); return room(ev(dirt(y, 1.6), .012, .08), .3, .9, 'hall', 5)
G('hearse_horn', lambda r, i: horn(r), 1, -16, rg=80)
# ------------------------------------------------------------------ things
G('bell_ring', lambda r, i: soft(mx((0, K(r, 'bell', 392, 2.4, 1.0)), (0, K(r, 'bell', 784, 1.6, .7), .5), (0, K(r, 'iron', 196, .5), .5), (0, B(r, .03, 900, 6000, 120), .4)), .0005, .6), 1, -15, rg=80)
G('coffin_land', lambda r, i: hit_bus(mx((0, K(r, 'wood', [120, 138][i], .34)), (0, TH(150, 50, .30), .9), (0, B(r, .07, 200, 4200, 50), .7), (.12, CK(r, .35, [34, 90], (240, 620, 1400), .012, .5), .5), (.40, K(r, 'wood', 210, .18), .6)), 1.6, grit=.3), 2, -15, rg=44)
def smash(r):           # all eighty-eight at once, then the wood, then the strings go on without it
    return hit_bus(mx((0, TH(170, 40, .6, 10, 2.8, 6)), (0, BANG(r, .7, 80, 7000, 7), .8), *[(r.uniform(0, .05), K(r, 'bell', hz(m), r.uniform(1.0, 2.4), .8), .16) for m in (33, 40, 45, 50, 52, 57, 59, 64, 66, 71, 76, 77)], (.10, SHA(r, .9, 40, 900, 5000), .3), (.18, CK(r, .5, [90, 30], (260, 640, 1500), .012), .5), (.55, K(r, 'wood', 180, .3), .4)), 1.5, grit=.3)
G('piano_smash', lambda r, i: soft(smash(r), .0005, .5), 1, -11.5, rg=90)
G('braid_cut', lambda r, i: soft(mx((0, K(r, 'iron', 2400, .10), .7), (.03, K(r, 'iron', 2900, .10), .8), (.04, RIP(r, .22, 140, 520), .7), (.22, TW(r, 90, 60, .5), .5)), .0005, .1), 1, -16, rg=30)
G('deadhead_laugh', lambda r, i: hollow(giggle(r, [190, 235][i], 'ae', [5, 6][i], 7.5, .8, .75, rough=.25), .22, .4), 2, -18, rg=32)
G('tap_step', lambda r, i: soft(mx((0, K(r, 'iron', [1900, 2200, 1700][i], .035), .7), (0, K(r, 'wood', [620, 700, 560][i], .05)), (.055, K(r, 'iron', [2300, 1900, 2050][i], .03), .45)), .0003, .02), 3, -23, rg=24)
G('bone_rattle', lambda r, i: soft(mx(*[(.045*k+r.uniform(0, .02), K(r, 'wood', r.uniform(700, 1500), .06), r.uniform(.4, 1)) for k in range(9)]), .0005), 2, -20, rg=26)
G('blister_squeak', lambda r, i: soft(mx((0, QU(r, [[700, 1100, 820], [900, 620, 980], [600, 940, 700]][i], .34, 46, .5, .01, .06)), (0, eq(noise(r, ns(.4), 1500, 7000)*cv([.1, 1, .2], ns(.4)).astype(F), ('pk', 3200, 6, 2)), .35)), .005, .05), 3, -19, rg=40)
def ear(r, m):          # a big marimba: exactly E4, B4, E5, because the band plays along
    t = tv(1.5); f = hz(m); y = sum(np.sin(TAU*f*q*t)*np.exp(-t*k)*g for q, k, g in ((1, 3.4, 1), (2, 6, .22), (4, 11, .38), (10, 30, .12))); return mx((0, norm(y.astype(F))), (0, K(r, 'wood', 420, .06), .28), (0, B(r, .012, 700, 5000, 220), .3))
for k, m in enumerate((64, 71, 76)): G('bone_note%d' % (k+1), lambda r, i, m=m: soft(ear(r, m), .0004, .3), 1, -14, rg=60)
# ------------------------------------------------------------------ THE EARWORM
def humm(r, i):         # two bars that never end, through a closed mouth the size of a garage
    a = [[(0, 52, .34), (.36, 55, .34), (.72, 57, .7)], [(0, 57, .34), (.36, 55, .34), (.72, 52, .8)]][i]; return room(mx(*[(t, V(r, [hz(m)*.985, hz(m), hz(m)*.99], 'uu', d+.05, .62, rough=.12, breath=.12, vib=.025, vr=5, drive=1.3)) for t, m, d in a], *[(t+.01, V(r, [hz(m-12)], 'uu', d+.05, .5, rough=.2), .5) for t, m, d in a]), .35, 1.1, 'hall', 5)
G('worm_hum', humm, 2, -18, rg=90)
G('worm_rise', lambda r, i: hit_bus(mx((0, TH(90, 40, .9, 6, 2.6, 4)), (0, CK(r, 1.0, [18, 60, 30], (110, 300, 800), .02, .6), .8), (.05, noise(r, ns(1.1), 120, 1400)*cv([.2, 1, .5, 0], ns(1.1)).astype(F), .7), (.35, BO(r, 70, .8, .4, 7, 'uoa', 3, .5), .8), (.5, SQ(r, .4, 300, 120, .8), .5)), 1.5, grit=.3), 1, -13.5, rg=90)
G('worm_strike', lambda r, i: hit_bus(mx((0, TH(150, 36, .7, 9, 3.0, 5)), (0, BANG(r, .6, 70, 4200, 8), .8), (.01, SQ(r, .35, 420, 110, .9), .7), (.12, BO(r, [85, 72][i], .7, .5, 8, 'aou', 3, .5), .7), (.2, CK(r, .5, [50, 20], (160, 420, 900), .016), .4)), 1.7, grit=.5), 2, -12, rg=90)
G('worm_pull', lambda r, i: soft(mx((0, STR(r, [[150, 230, 190], [180, 260, 210], [210, 300, 250]][i], .30), .6), (0, SQ(r, .32, [260, 300, 350][i], [420, 480, 560][i], .8), .9), (.24, PO(r, [300, 340, 390][i], .10), .7)), .004, .05), 3, -17, rg=20)
# ------------------------------------------------------------------ the two tools
G('shovel_hit', lambda r, i: hit_bus(mx((0, K(r, 'iron', [620, 690, 560][i], .55, 1.0)), (0, K(r, 'tin', [1240, 1380, 1120][i], .35), .45), (0, TH(200, 80, .13), .7), (0, B(r, .04, 500, 5200, 90), .7)), 1.5), 3, -14.5, rg=26)
def riff(r): L = 1.02; q = L/6; return dirt(mx((0, GT([(q*k, [40+o, 47+o], q*.86, 1, 'open') for k, o in enumerate((0, 0, 7, 0, 3, 5))], L, 'crunch', 3)[:ns(L)]), (0, ZI(r, L, 95, 110, 900, 3800, .5), .4), wrap=L), 1.5)
G('chain_riff', lambda r, i: riff(r), 1, -17, True, 34)
G('chain_riff_end', lambda r, i: soft(mx((0, ZI(r, .5, 110, 40, 900, 3600, .5)*dec(ns(.5), 4), .7), (0, whi(r, [1320, 1290, 1180], .7, .05, .01, .01, .4), .25), (0, K(r, 'iron', 330, .3), .3)), .002, .3), 1, -20, rg=30)
G('chain_bite', lambda r, i: hit_bus(mx((0, ZI(r, .22, [150, 180][i], 240, 1200, 5200, .4)), (0, RIP(r, .2, 160, 420), .7), (0, TH(180, 80, .12), .5), (.03, SHA(r, .25, 14, 1800, 6000), .25))), 2, -16, rg=30)
