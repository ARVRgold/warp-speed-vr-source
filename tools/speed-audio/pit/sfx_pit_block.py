"""Floor 9, BLOCK PARTY (0.5.0): what nobody on the other floors makes (group "block"). A city made of toys: spring steel and brass for the grapple, big goat skins for the drums, tin and rubber for everything that has wheels. Everything else is borrowed (PitSound.Like)."""
from sfx_kit import *
world('block', 34)
def soft(y, a=.001, rel=.05): return ev(np.asarray(y, F), a, rel)
# ------------------------------------------------------------------ THE GRAPPLE: a spring lets go, a claw bites, a reel sings, two feet
G('hook_fire', lambda r, i: hit_bus(mx((0, PO(r, [300, 340, 270][i], .09, 2.4, .4), .9), (0, K(r, 'iron', [980, 1120, 860][i], .10), .6), (.01, W(r, .26, 700, 7600, .22, 2), .7), (.02, ZI(r, .22, 240, 420, 1800, 5200, .2), .35), (0, TH(190, 80, .12), .5)), 1.3), 3, -17, rg=26)
G('hook_clack', lambda r, i: hit_bus(mx((0, K(r, 'iron', [1450, 1620, 1300][i], .16)), (.018, K(r, 'iron', [2150, 2380, 1980][i], .12), .7), (0, K(r, 'bell', hz([79, 81, 76][i]), .5, .8), .35), (0, B(r, .02, 1200, 9000, 180), .5)), 1.3), 3, -16, rg=40)
G('hook_pull', lambda r, i: soft(mx((0, ZI(r, .55, [120, 140][i], [330, 380][i], 1200, 5200, .35)*cv([.4, 1, .9, 0], ns(.55)).astype(F)), (0, whi(r, [[420, 1180], [470, 1320]][i], .5, .3, .01, .02, .12), .28), (0, TW(r, 90, 150, .3), .4)), .004, .1), 2, -19.5, rg=22)
G('hook_land', lambda r, i: hit_bus(mx((0, TH([150, 136, 164][i], 58, .20), .9), (0, CLO(r, .18, 220, 2600, 2), .7), (.035, TH(130, 60, .14), .5), (.01, B(r, .09, 300, 3600, 40), .35)), 1.2), 3, -19, rg=20)
G('hook_miss', lambda r, i: soft(mx((0, W(r, .30, 500, 5200, .35, 2), .7), (.16, K(r, 'iron', [1250, 1100][i], .10), .5), (.20, K(r, 'plastic', [820, 900][i], .06), .5)), .002, .05), 2, -22, rg=18)
# ------------------------------------------------------------------ on the beat: a hand clap of the whole street, with a bell in it
G('beat_hit', lambda r, i: hit_bus(mx(*[(abs(r.normal(0, .007)), B(r, .05, 700, 5200, 70), .30) for _ in range(6)], (0, K(r, 'bell', hz([84, 86, 88][i]), .55, .8), .42), (0, TH(150, 62, .16), .75), (0, PO(r, 760, .05), .25)), 1.3), 3, -16.5, rg=34)
G('jackhammer_hit', lambda r, i: hit_bus(mx((0, K(r, 'iron', [210, 236, 190][i], .10)), (0, TH(180, 72, .11), .9), (0, B(r, .05, 300, 7000, 60), .8), (.02, CK(r, .08, [120, 70], (300, 900, 2200), .006, .6), .5)), 1.6, grit=.35), 3, -17.5, rg=36)
# ------------------------------------------------------------------ congas on water tanks: tuned to the song (E), low and open and slap
def skin(r, f, d, k, slap): return hit_bus(mx((0, TH(f*1.35, f, d, 22, 1.7, k), 1), (0, K(r, 'box', f*2.02, .16), .28), (0, K(r, 'ding', f*3.1, .22, .7), .10), (0, B(r, .018, 500, 5200, 170), .30+slap), (.0, B(r, .06, 1600, 7200, 70), slap)), 1.2)
G('conga_low', lambda r, i: skin(r, hz([40, 40, 40][i])*[1, 1.01, .99][i], .55, 6.5, .02), 3, -14.5, rg=60)
G('conga_open', lambda r, i: skin(r, hz(52)*[1, 1.008, .993][i], .42, 8, .10), 3, -15, rg=60)
G('conga_slap', lambda r, i: skin(r, hz(59)*[1, 1.012, .99][i], .16, 20, .75), 3, -15.5, rg=60)
# ------------------------------------------------------------------ the street
def hornb(r, f, d): t = tv(d); y = sum(np.sign(np.sin(TAU*f*k*t))*g for k, g in ((1, 1), (1.26, .8))); return ev(eq(norm(y.astype(F)), ('hp', 260), ('pk', 1100, 6, .9), ('lp', 3600)), .008, .05)
G('car_horns', lambda r, i: room(mx((0, hornb(r, 370, .20), .7), (.24, hornb(r, 370, .34), .7), (.12, hornb(r, 311, .40), .5), (.40, hornb(r, 466, .22), .45), (.30, whi(r, [900, 700], .3, .2), .1)), .3, .9, 'hall', 5), 1, -16.5, rg=90)
G('car_crash', lambda r, i: hit_bus(mx((0, BANG(r, .5, 70, 7000, 10)), (0, TH(150, 42, .5, 12, 2.6, 6), .9), (.01, TIN(r, .9, 34, (280, 2600), 'tin'), .6), (.03, K(r, 'iron', [170, 195][i], .4), .7), (.10, SHA(r, .5, 22, 2200, 8000), .3), (.42, K(r, 'tin', [620, 560][i], .3), .3), (.70, K(r, 'tin', [780, 700][i], .25), .18)), 1.6, grit=.35), 2, -13, rg=90)
def squeal(r): L = 2.2; n = ns(L); return mx((0, QU(r, [1450, 1700, 1620, 1380, 900], L, 90, .25, .03, .2, .4), .7), (0, QU(r, [2160, 2540, 2430, 2070, 1350], L, 110, .3, .05, .2, .3), .35), (0, noise(r, n, 300, 5200)*cv([.2, 1, .8, .5, 0], n).astype(F), .35), (0, CRI(r, L, 90, 1500, 9000)*cv([1, 1, .6, 0], n).astype(F), .3), (1.9, TH(120, 40, .5), .9), (1.95, TIN(r, .6, 18, (300, 1800), 'tin'), .4))
G('brake_squeal', lambda r, i: soft(squeal(r), .01, .2), 1, -14.5, rg=60)
G('copter_loop', lambda r, i: soft(mx(*[(k*.0917, mx((0, TH(105, 58, .085, 18, 1.8, 20), .9), (.004, W(r, .08, 260, 2400, .3, 2), .6))) for k in range(6)], (0, MOT(r, .62, 92, 5, .3, .3), .28)), .01, .06), 1, -21, rg=44)
G('piano_whistle', lambda r, i: soft(mx((0, whi(r, [1900, 1750, 1300, 780, 420], 1.9, .16, .012, .1, .08), .8), (.9, *[mx(*[(k*.13+r.uniform(0, .03), K(r, 'bell', hz(m), .5, .7), .2) for k, m in enumerate((76, 71, 67, 64, 59))])], .5)), .03, .05), 1, -19, rg=60)
G('paper_hit', lambda r, i: soft(mx((0, PAP(r, .12, 34)), (0, B(r, .03, 900, 7000, 110), .6), (.01, FL(r, .14, 38, 600, 5200, 4), .4)), .0005, .04), 3, -20, rg=22)
G('pipe_knock', lambda r, i: room(hit_bus(mx(*[(t, K(r, 'iron', f, .5), g) for t, f, g in ((0, 150, .9), (.30, 158, .7), (.55, 146, 1), (1.05, 140, 1))], (.0, BUB(r, 1.5, 9, 120, 420, 1.4), .25)), 1.3), .3, .7, 'room', 5), 1, -16, rg=40)
G('tap_turn', lambda r, i: soft(mx((0, QU(r, [430, 520, 470], .5, 26, .6, .02, .05, .4), .6), (.48, K(r, 'iron', 520, .14), .7), (.5, W(r, .5, 220, 3200, .1, 1.5)*cv([1, .3, 0], ns(.5)).astype(F), .5)), .004, .08), 1, -18, rg=26)
# ------------------------------------------------------------------ KING CONGA: a chest like a hall. Never angry; he sings to himself, and his hands are thunder
world('kingconga', 110)
G('kingconga_do', lambda r, i: room(hit_bus(mx((0, TH([92, 86, 99][i], 31, 1.1, 9, 2.6, 3.2)), (0, BANG(r, .5, 50, 3400, 9), .6), (0, K(r, 'box', [74, 70, 79][i], .7), .6), (.03, B(r, .35, 90, 1400, 9), .5), (.05, TIN(r, .7, 16, (200, 1200), 'tin'), .2)), 1.6, grit=.3), .28, 1.6, 'hall', 6), 3, -11.5, rg=140)
def chest(r, f, v, d): return room(mx((0, V(r, f, v, d, .55, rough=.35, breath=.35, vib=.02, vr=4, drive=1.7)), (.0, V(r, [x*.5 for x in f], v, d, .5, rough=.4, breath=.2, drive=1.6), .7), (0, noise(r, ns(d), 60, 420)*cv([0, 1, .8, 0], ns(d)).astype(F), .25)), .3, 1.5, 'hall', 6)
G('kingconga_tell', lambda r, i: soft(chest(r, [[68, 92, 124], [62, 84, 110, 132]][i], ['uoa', 'uuoa'][i], [1.0, 1.2][i]), .05, .2), 2, -14.5, rg=140)
G('kingconga_hurt', lambda r, i: soft(chest(r, [[190, 240, 130], [170, 225, 150, 100]][i], ['oau', 'aouu'][i], [.8, 1.0][i]), .01, .2), 2, -14, rg=140)
# ------------------------------------------------------------------ TRAFFIC JAM: thirty horns in one jar, under a finger of jam
world('trafficjam', 80)
G('trafficjam_do', lambda r, i: hit_bus(mx(*[(r.uniform(0, .06), hornb(r, f, [.8, 1.0][i]), .3) for f in (233, 277, 311, 370, 415)], (0, SQ(r, .6, 260, 90, .7), .5), (0, TH(120, 44, .5), .8)), 1.5, grit=.3), 2, -13.5, rg=90)
G('trafficjam_tell', lambda r, i: soft(mx((0, BUB(r, 1.0, 16, 90, 380, 1.7), .8), (0, SQ(r, .9, [120, 105][i], [320, 380][i], .8), .8), (.2, MOT(r, .8, 60, 5, .3, .5)*cv([0, .5, 1], ns(.8)).astype(F), .5), (.7, hornb(r, 311, .18), .15)), .04, .06), 2, -16, rg=70)
# ------------------------------------------------------------------ the small ones
world('taxidermy', 40)
G('taxidermy_tell', lambda r, i: soft(mx((0, MOT(r, .75, [70, 78][i], 6, .3, .5)*cv([.3, .5, 1], ns(.75)).astype(F), .8), (.05, V(r, [[130, 190, 160], [120, 175, 210]][i], 'uoa', .6, .7, rough=.6, breath=.35, drive=1.8), .7), (.02, CLO(r, .2, 200, 2200, 2), .4)), .02, .06), 2, -17, rg=40)
G('taxidermy_do', lambda r, i: hit_bus(mx((0, hornb(r, [392, 349][i], .42), .6), (0, V(r, [[210, 260, 180], [190, 250, 160]][i], 'aoo', .5, .75, rough=.5, breath=.3, drive=1.9), .6), (0, QU(r, [900, 1200], .3, 80, .4), .3), (0, TH(130, 60, .2), .5)), 1.4), 2, -15.5, rg=46)
world('small9', 30)
G('jaywalker_tell', lambda r, i: soft(mx((0, whi(r, [[1500, 1900, 1600], [1700, 2100, 1500]][i], .22, .15, .03, .01, .06), .6), (.16, QU(r, [[1300, 2100], [1200, 1900]][i], .13, 50, .3), .5), (0, B(r, .03, 500, 3000, 90), .3)), .003, .04), 2, -19, rg=22)
G('alleygator_tell', lambda r, i: hit_bus(mx((0, K(r, 'tin', [340, 390][i], .3), .6), (.03, V(r, [[88, 120, 96], [78, 110, 90]][i], 'aoa', .6, .55, rough=.9, breath=.5, drive=2), .9), (.1, CK(r, .4, [40, 90], (300, 800, 1900), .01, .5), .4)), 1.3), 2, -17, rg=28)
G('watch_tell', lambda r, i: soft(mx(*[(k*.15, K(r, 'plastic', [1900, 1500][k % 2], .03), .7) for k in range(4)], (0, whi(r, [2300, 2360, 2300], .55, .3, .03, .01, .05), .5)), .001, .04), 2, -19, rg=26)
G('firehydra_do', lambda r, i: hit_bus(mx((0, noise(r, ns(.75), 260, 6500)*cv([0, 1, .9, .6, 0], ns(.75)).astype(F), .9), (0, BUB(r, .7, 30, 240, 1100, 1.4), .5), (0, TH(150, 60, .2), .6)), 1.2), 2, -17, rg=34)
