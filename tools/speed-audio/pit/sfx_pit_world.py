"""Tools, doors, rooms, pick-ups."""
from sfx_kit import *
ROCK = [('E2', (0, 7, 12)), ('G2', (0, 7, 12, 16)), ('D2', (0, 7, 12, 19)), ('A2', (0, 7, 12, 15))]
def ch(i): m = midi(ROCK[i % 4][0]); return [m+k for k in ROCK[i % 4][1]]

# ------------------------------------------------------------------ fists, brolly, axe
world('tools', 30)
G('fists_hit', lambda r, i: hit_bus(mx((0, TH(230-15*i, 75, .2, 22, 2.6, 17), .62), (0, B(r, .06, 300, 3400, 75), .75), (0, DR([(0, ['rack', 'mid', 'floor', 'rack'][i], 1), (0, 'snare', .5, .12)], .28, i, room=-4), .6), (.004, K(r, 'box', 300+40*i, .12), .35)), 1.5, grit=.5), 4, -16)
G('fists_swing', lambda r, i: mx((0, W(r, .2+.02*i, 350, 4200+500*i, .5, 2.2)), (0, CLO(r, .12, 300, 2600, 1), .25)), 3, -24, rg=12)
G('brolly_open', lambda r, i: mx((0, K(r, 'plastic', 900, .06), .6), (.012, B(r, .22, 90, 2600, 17, .012)), (.012, TH(190, 70, .2, 18, 2, 14), .7), (.05, FL(r, .24, [40, 22], 300, 3600, 2)*dec(ns(.24), 13), .5), (.03, BO(r, 210, .3, .2, 22, 'ie', 10), .25), (.055, K(r, 'tin', 1900, .14), .25)), 1, -16.5)
G('brolly_shut', lambda r, i: mx((0, CLO(r, .2, 300, 4500, 4), .9), (0, FL(r, .17, [24, 46], 400, 4200, 2), .5), (.155, K(r, 'plastic', 700, .08)), (.16, K(r, 'tin', 2300, .1), .35)), 1, -19)
G('brolly_block', lambda r, i: mx((0, DR([(0, ['snare', 'rack', 'floor'][i], .9, .2)], .25, 9+i, room=-3), .7), (0, B(r, .1, 180, 2200, 42), .8), (.002, BO(r, 150+30*i, .3, .3, 26, 'oU', 9), .5), (.004, K(r, 'tin', 1500+350*i, .18), .4)), 3, -16.5)
G('brolly_whack', lambda r, i: hit_bus(mx((0, K(r, 'wood', 330+60*i, .16)), (0, B(r, .05, 400, 4200, 90), .8), (0, TH(170, 70, .16, 24, 2, 18), .7), (.03, CLO(r, .16, 300, 3600, 2), .35), (.01, K(r, 'tin', 1700+200*i, .12), .22)), 1.3), 3, -16.5)
# 0.4.1 swings: air, not steel. A body between 200 Hz and 2.5 kHz, a soft top, cloth in it; the big stroke is lower and longer. No two takes alike.
def blade(r, f, d=.4, g=1.0): return norm(sum(np.sin(TAU*f*k*tv(d)*(1+.0015*np.sin(TAU*6*tv(d))))*np.exp(-tv(d)*(7+2*j))*a for j, (k, a) in enumerate(((1, .7), (2.76, 1), (4.1, .5), (5.4, .5)))).astype(F))
def air(r, i, d, lo, hi, peak=.5, sharp=1.9, flut=0, top=2900): return norm(eq(mx((0, W(r, d, lo, hi*(1+.13*((i*2) % 5-2)), peak+.035*((i*3) % 5-2), sharp)), (d*.12, W(r, d*.7, lo*.8, hi*.5, .5, 1.5), .4), (0, FL(r, d, [20+3*i, 30-2*i], 220, 1500, 2)*np.hanning(ns(d)).astype(F), flut)), ('lp', top), ('hp', 150)))
def hum6(r, i, d, m): return norm(eq(GT([(0, [m, m+7], d, .5, 'open', {'bend': [(0, -2-i % 3), (d*.8, 3-i % 2)]})], d, 'crunch', 700+i), ('lp', 2400))[:ns(d)]*np.hanning(ns(d)).astype(F))
G('axe_swing', lambda r, i: mx((0, air(r, i, .30+.025*i, 170, 1900, .52, 1.9, .35)), (.03, hum6(r, i, .26, 40+[0, 3, 5, 7, 2][i]), .16)), 5, -23.5)
G('axe_swing_hard', lambda r, i: mx((0, air(r, i, .40+.03*i, 130, 2300, .56, 2.2, .4)), (.02, hum6(r, i, .36, 40+[0, 5, 3, 7][i]), .30), (.05, TH(120, 60, .3, 9, 1.4, 8)*np.hanning(ns(.3)).astype(F), .3)), 4, -20.5)
G('brolly_swing', lambda r, i: mx((0, air(r, i, .25+.02*i, 330, 2700, .5, 1.8, .5, 3200)), (0, CLO(r, .2, 280, 2000, 2), .28)), 4, -24)
G('brolly_swing_hard', lambda r, i: mx((0, air(r, i, .33+.02*i, 280, 3100, .55, 2.0, .6, 3400)), (.02, CLO(r, .28, 260, 2200, 3), .32)), 4, -21.5)
G('cleaver_swing', lambda r, i: air(r, i, .22+.018*i, 480, 3700, .52, 2.1, .06, 3700), 5, -24)
G('cleaver_swing_hard', lambda r, i: mx((0, air(r, i, .29+.02*i, 380, 4200, .56, 2.4, .08, 3900)), (.06, blade(r, 610+35*i, .3)*np.hanning(ns(.3)).astype(F), .05)), 4, -21.5)
# Eight blows of the guitar: other strings, other amps, another drum, and in half of them something else goes wrong with it.
AXE = [('hardcore', ['kick', 'rimshot', 'crash', 'floor']), ('crunch', ['kick', 'snare', 'floor', 'rack']), ('saw', ['kick', 'rimshot', 'china', 'low']), ('hardcore', ['kickring', 'snare', 'crash', 'low']),
       ('fuzz', ['kick', 'floor', 'low', 'rimshot']), ('crunch', ['kickring', 'rimshot', 'crash', 'mid']), ('saw', ['kick', 'snare', 'floor', 'mid']), ('fuzz', ['kick', 'rimshot', 'china', 'floor'])]
AXN = [[40, 47, 52], [43, 50, 55, 59], [38, 45, 50, 57], [45, 52, 57, 60], [41, 47, 53], [36, 43, 48, 52], [46, 52, 58], [39, 46, 51, 55]]
def axe_hit(r, i):
    d = [1.25, 1.0, 1.1, 1.3, .8, 1.15, .7, 1.2][i]; k, dr = AXE[i]; how = 'open' if i not in (4, 6) else 'mute'
    g = GT([(0, AXN[i], d, 1, how, {'bend': [(0, [.5, 1, -.5, .5, 0, 1.5, 0, -1][i]), (.05, 0), (d, [0, 0, 0, -.6, 0, 0, 0, -2][i])]})], d, k, 710+i, 3)
    more = [(.02, K(r, 'iron', 520, .4), .14), (.0, SCR(r, [(0, .1), (.05, .35), (.12, .1)], .13, 2), .4), (.03, HOWL(r, 79, .7, bloom=.05, start=74)*dec(ns(.7), 4), .28), (.012, K(r, 'bell', 660, .5), .16),
            (.01, QU(r, [300, 180], .12, 50, .3), .3), (.02, GT([(0, [76], .5, 1, 'open', {'vib': .5})], .5, 'lead', 760, 1)[:ns(.5)]*dec(ns(.5), 4), .28), (.0, K(r, 'box', 240, .2), .8), (.02, SHA(r, .5, 14, 900, 5000), .3)][i]
    return tail(hit_bus(mx((0, punch(g, .07, .3, .3), 1), (0, K(r, 'wood', 170+22*i, .2), .6), (0, B(r, .05, 420+40*i, 7000, 90), .65), (0, DR([(0, dr[0], 1.1), (0, dr[1], 1), (0, dr[2], .8, .6), (0, dr[3], .8)], .9, 30+i, room=2), .75), (0, TH(165+8*(i % 3), 44+3*(i % 4), .4), .5), more), 1.4, grit=.4), .5)
G('axe_hit', axe_hit, 8, -13.2, rg=40)
# The plucked chord that shakes the floor, in six keys and six ways.
SLAM = [([40, 47, 52, 59, 64], 'hardcore', 1), ([43, 50, 55, 59, 67], 'crunch', 0), ([38, 45, 50, 57, 62], 'saw', 2), ([45, 52, 57, 61, 64], 'hardcore', -2), ([41, 48, 53, 57, 65], 'fuzz', 1), ([36, 43, 48, 55, 60, 64], 'crunch', 3)]
def axe_slam(r, i):
    c, k, b = SLAM[i]; late = [None, .22, None, .18, .3, None][i]; notes = [(0, c, 2, 1, 'open', {'bend': [(0, b), (.05+.03*abs(b), 0), (1.9, 0 if i % 2 == 0 else -1)]})] if late is None else [(0, c[:3], late*.8, 1, 'mute'), (late, c, 2-late, 1, 'open', {'bend': [(0, b), (.08, 0)]})]
    hit = [(0, 'kick', 1.15), (0, 'kickring', 1), (0, 'low', 1.1), (0, 'floor', 1), (0, 'crash', 1, 1.8), (0, ['china', 'crash', 'china', 'rimshot', 'china', 'crash'][i], .9, 1.4), (0, 'rimshot', 1)]+([] if late is None else [(late, 'kick', 1), (late, ['rimshot', 'snare', 'rimshot', 'rack', 'floor', 'rimshot'][i], 1)])
    return tail(hit_bus(mx((0, GT(notes, 2, k, 720+i, 4)), (0, DR(hit, 1.9, 35+i, room=6, t60=1), .9), (0, TH(150, 34+2*i, 1, 7, 2.4, 4), .75), (.02, B(r, .8, 70, 1500, 6), .4), (.05, SHA(r, .8, 30, 500, 4000), .12), (.35, HOWL(r, [88, 83, 86, 81, 89, 84][i], 1.4, bloom=.4), .12)), 1.6, grit=.4), .9)
G('axe_slam', axe_slam, 6, -11.8, rg=60)
# ------------------------------------------------------------------ shirt cannon, pan, cleaver
G('shirtgun_fire', lambda r, i: hit_bus(mx((0, PO(r, 190, .16, 2.6, .5)), (0, B(r, .3, 120, 4200, 13)), (0, TH(230, 50, .3, 20, 2.6, 11), .9), (.01, CLO(r, .3, 350, 3600, 5), .4), (.05, whi(r, [900, 1500, 700], .3, .8, 0, .01, .2), .10)), 1.4, grit=.5), 1, -14, rg=45)
G('shirtgun_pump', lambda r, i: mx((0, B(r, .16, 300, 5200, 14, .01), .7), (0, QU(r, [320, 520], .13, 60, .3), .35), (.13, K(r, 'plastic', 420, .1)), (.21, B(r, .13, 400, 6000, 18, .008), .5), (.32, K(r, 'plastic', 560, .1), .9), (.325, K(r, 'tin', 1300, .1), .4)), 1, -19)
# 0.4.1: the two ends of the pump: back (air sucked in, a latch, the shirt jumps out), and shut (a short push of air and a fat plastic lock).
G('shirtgun_back', lambda r, i: mx((0, B(r, .13, 320, 4200, 20, .012), .6), (.0, QU(r, [360+40*i, 560+30*i], .08, 60, .3), .22), (.045, K(r, 'plastic', 400+35*i, .11)), (.05, K(r, 'box', 230+20*i, .1), .6), (.06, PO(r, 330+45*i, .07, 1.9, .5), .55), (.07, CLO(r, .2, 300, 3600, 3), .55)), 4, -18, rg=20)
G('shirtgun_shut', lambda r, i: mx((0, B(r, .05, 400, 4800, 40, .004), .45), (.018, K(r, 'plastic', 540+45*i, .1)), (.02, TH(210, 95, .1, 26, 2.2, 24), .7), (.024, K(r, 'tin', 1150+130*i, .1), .3), (.03, K(r, 'box', 300+25*i, .08), .5)), 4, -17, rg=20)
G('shirtgun_burst', lambda r, i: hit_bus(mx((0, B(r, .4, 150, 3800, 10)), (0, PO(r, 260+30*i, .1, 1.8, .6), .8), (0, TH(160, 48, .35), .8), (.03, CLO(r, .45, 300, 4200, 7), .65), (.02, RIP(r, .16), .3)), 1.3, grit=.4), 3, -14.5, rg=40)
G('pan_hit', lambda r, i: hit_bus(mx((0, K(r, 'iron', [430, 505, 385, 470][i], 1.0, 1, 0, 1.3)), (0, K(r, 'bell', [880, 1010, 770, 940][i], .9), .5), (0, B(r, .03, 900, 9000, 140), .6), (0, TH(260, 110, .12, 30, 2, 24), .5)), 1.2), 4, -15.5, rg=40)
G('pan_return', lambda r, i: mx((0, K(r, 'iron', 620+60*i, .6, 1, 0, .9)), (0, B(r, .03, 1200, 9000, 140), .5), (.01, W(r, .32, 700, 8000, .2, 1.6), .7), (.01, whi(r, [700, 2600+300*i], .3, .4, 0, .004, .2), .22)), 3, -14.8, rg=40)
G('cleaver_throw', lambda r, i: mx((0, blade(r, 1150, .4), .28), (0, FL(r, .5, [16, 21], 400, 6500, 3)*cv([1, .9, .3], ns(.5)).astype(F)), (0, W(r, .2, 500, 7000, .3), .6)), 1, -18.5)
G('cleaver_stick', lambda r, i: mx((0, K(r, 'wood', 210+35*i, .2)), (0, B(r, .04, 700, 9000, 110), .8), (.002, TW(r, 34+4*i, 60, .45, (520+40*i, 1350, 2900)), .55), (.002, blade(r, 980+90*i, .4), .22), (0, TH(150, 60, .16, 22, 2, 18), .6)), 3, -16.5)
G('cleaver_return', lambda r, i: norm(mx(*[(k*.1, norm(noise(r, ns(.1), 500, 7000)*np.hanning(ns(.1)).astype(F)**2)) for k in range(8)], wrap=.8)*.7+hum(.8, 1180, (1, 2.75), .4)*lfo(.8, 8, .7)*.18+hum(.8, 294, (1, 2, 3))*lfo(.8, 8, .5)*.14), 1, -20, True)
G('cleaver_catch', lambda r, i: mx((0, norm(SLclap(r)), .8), (0, K(r, 'wood', 420, .12), .9), (.004, blade(r, 1500, .35), .4)), 1, -17)
def SLclap(r): x = smp(VM+f'Claps/SoloClap_vl{int(r.integers(2, 5))}.wav'); return ev((x if x.ndim == 1 else x.mean(1))[:ns(.2)], .0005, .05)
# ------------------------------------------------------------------ hot sauce, records, theremin, mic
G('hotsauce_fire', lambda r, i: norm(np.tanh(norm(FIRE(r, 1.6, flut=14, hi=3400)*.8+norm(cn(r, ns(1.6), 1400, 8000)*lfo(1.6, 21, .4))*.4+mx(*[(r.uniform(0, 1.6), SQ(r, .07, 700, 300), r.uniform(.2, .6)) for _ in range(16)], wrap=1.6)*.4)*1.3)), 1, -18.5, True)
G('hotsauce_splash', lambda r, i: mx((0, SQ(r, .22, 1300, 260)), (0, B(r, .5, 200, 5000, 7, .02), .7), (.05, FIRE(r, .9)*dec(ns(.9), 5), .8), (0, TH(140, 60, .2), .4)), 1, -17)
G('record_throw', lambda r, i: mx((0, FL(r, .42, [30+3*i, 24], 500, 7000, 2)*cv([.7, 1, .3], ns(.42)).astype(F)), (0, PAP(r, .06), .5), (.02, whi(r, [1100+120*i, 1500, 900], .34, .5, .02, .01, .2), .16)), 3, -19.5)
G('record_hit', lambda r, i: hit_bus(mx((0, K(r, 'plastic', 620+70*i, .12)), (0, K(r, 'dish', 1500+180*i, .25), .55), (0, SHA(r, .5, 18, 1500, 8000), .4), (0, TH(210, 75, .15, 24, 2, 18), .7), (0, B(r, .05, 500, 7000, 90), .6), (.03, SCR(r, [(0, .1), (.06, .3), (.16, .12)], .16, i), .4)), 1.3), 4, -16)
G('record_bounce', lambda r, i: mx((0, K(r, 'dish', [1250, 1480, 1700][i], .2)), (0, K(r, 'plastic', 800+90*i, .08), .8), (.004, FL(r, .2, 34, 700, 8000, 2)*dec(ns(.2), 12), .45)), 3, -18)
def therem(L, f, w=.02, vr=5): p = ph(L, f)+w*f/vr*np.sin(TAU*round(vr*L)/L*np.arange(ns(L))/SR); return (np.sin(p)+.35*np.sin(2*p)+.12*np.sin(3*p)).astype(F)
G('theremin_idle', lambda r, i: norm(therem(2.4, 220, .012, 4)*.5+therem(2.4, 330, .015, 5)*.25*lfo(2.4, 1, .8)+loopeq(cn(r, ns(2.4), 1500, 8000), ('hp', 1500))*.05), 1, -28, True, 10)
G('theremin_zap', lambda r, i: norm(np.tanh((therem(1.2, 440, .06, 9)*.5+therem(1.2, 660, .08, 11)*.35+norm(mx(*[(k*.05, ELE(r, .05, 120, .7), r.uniform(.4, 1)) for k in range(24)], wrap=1.2))*.7)*1.5)), 1, -18, True)
G('theremin_hit', lambda r, i: mx((0, ELE(r, .28, 90+20*i, .7, 9)), (0, B(r, .03, 1500, 14000, 150), .8), (0, V(r, [900+100*i, 300], 'iu', .25, 1.4, breath=.02), .3), (0, TH(200, 70, .14), .5)), 3, -16.5)
G('micdrop_swing', lambda r, i: norm(mx(*[(k*.5, norm(noise(r, ns(.36), 160, 2600)*np.hanning(ns(.36)).astype(F)**2)) for k in range(4)], wrap=2.0)+hum(2.0, 110, (1, 2, 3))*lfo(2, 4, .8)*.10), 1, -21.5, True)
G('micdrop_hit', lambda r, i: hit_bus(mx((0, dirt(TH(180+20*i, 58, .3), 3)), (0, B(r, .05, 300, 5000, 80), .7), (0, K(r, 'tin', 760+80*i, .2), .5), (.008, HOWL(r, 82+4*i, .5, bloom=.03, start=78)*dec(ns(.5), 6), .35)), 1.5, grit=.5), 3, -15)
G('micdrop_slam', lambda r, i: tail(hit_bus(mx((0, dirt(TH(170, 36, .9, 8, 2.6, 4.5), 3)), (0, DR([(0, 'kick', 1.1), (0, 'low', 1), (0, 'floor', 1), (0, 'china', .7, .8)], 1.2, 44, room=5, t60=.9), .8), (0, K(r, 'tin', 640, .3), .5), (.03, HOWL(r, 79, 1.3, bloom=.08, start=70)*dec(ns(1.3), 2.2), .5), (.02, B(r, .5, 70, 1600, 7), .5)), 1.6, grit=.5), .6), 1, -12.5, rg=55)
# ------------------------------------------------------------------ doors, rooms, things you find
world('world', 34)
G('door_open', lambda r, i: hit_bus(mx((0, K(r, 'iron', 180, .3), .9), (0, K(r, 'plastic', 500, .07), .7), (.08, CK(r, .55, [26, 60, 34], (260, 720, 1500), .014), .55), (.08, B(r, .6, 90, 900, 3, .1), .5), (.62, K(r, 'iron', 140, .5), .8), (.62, TH(130, 50, .25), .7)), 1.2), 1, -18)
G('door_shut', lambda r, i: hit_bus(mx((0, B(r, .25, 90, 1500, 6, .08), .6), (.0, CK(r, .2, [50, 80], (300, 900), .01), .4), (.2, TH(150, 42, .4), 1), (.2, K(r, 'iron', 155, .7)), (.2, brake(2, 3, -10, .5), .5), (.31, K(r, 'plastic', 380, .1), .7)), 1.4, grit=.4), 1, -15.5)
G('door_locked', lambda r, i: mx((0, K(r, 'tin', 420, .16)), (.10, K(r, 'tin', 390, .2), .9), (0, K(r, 'plastic', 260, .1), .7), (.1, K(r, 'plastic', 240, .1), .7), (.24, V(r, [150, 118], 'ma', .16, .9, oq=.4), .28)), 1, -19)
G('dryer_bang', lambda r, i: hit_bus(mx((0, K(r, 'tin', 120+16*i, .6, .8, 0, 1.4)), (0, TH(150, 58, .3), .9), (0, brake(1, 2, -14+2*i, .4), .4), (.05, K(r, 'tin', 310+30*i, .25), .4), (.09, TIN(r, .25, 26, (900, 3000)), .25)), 1.4, grit=.4), 3, -16)
G('checkpoint', lambda r, i: tail(hit_bus(mx((0, GT([(0, [40, 47, 52], .10, 1, 'mute'), (.16, [43, 50, 55], .10, 1, 'mute'), (.32, [45, 52, 57, 61], .8, 1, 'open')], 1.15, 'crunch', 730, 3)), (0, DR([(0, 'stick', 1), (.16, 'stick', 1), (.32, 'kick', 1), (.32, 'rimshot', .8), (.32, 'crash', .5, .7)], 1.1, 50, room=1), .8), (.32, K(r, 'bar', 880, .8), .16)), 1.2), .4), 1, -17)
G('room_clear', lambda r, i: tail(hit_bus(mx((0, GT([(0, [45, 52, 57], .11, 1, 'open'), (.17, [45, 52, 57], .11, 1, 'open'), (.34, [48, 55, 60], .2, 1, 'open'), (.6, [50, 57, 62, 66], 1.4, 1, 'open')], 1.9, 'hardcore', 731, 3)), (0, DR([(0, 'kick', 1), (.17, 'kick', 1), (.34, 'rimshot', 1), (.45, 'rack', .9), (.52, 'floor', 1), (.6, 'kick', 1.1), (.6, 'crash', 1, 1.3), (.6, 'rimshot', 1)], 1.9, 51, room=3), .9), (.6, gang('hey', r, 6), .25)), 1.4), .7), 1, -14.5)
G('pickup_item', lambda r, i: mx((0, CLO(r, .1, 400, 4000, 1), .5), (.03, GT([(0, [52, 59], .09, 1, 'mute'), (.09, [57, 64], .22, 1, 'open')], .4, 'crunch', 732), .8), (.12, K(r, 'bar', 1320, .5), .3)), 1, -18.5)
G('pickup_ammo', lambda r, i: mx((0, TIN(r, .16, 40, (1800, 5200), 'spoon'), .5), (.07, K(r, 'plastic', 480, .1)), (.15, K(r, 'plastic', 640, .08), .9), (.15, K(r, 'tin', 1600, .12), .5)), 1, -18.5)
G('pickup_soda', lambda r, i: mx((0, K(r, 'tin', 1500, .1), .8), (.02, B(r, .55, 2200, 14000, 7, .002), .8), (.22, BUB(r, .3, 40, 500, 1500), .4), (.34, SQ(r, .1, 500, 250), .4), (.46, SQ(r, .1, 450, 230), .4), (.62, V(r, [260, 330, 300], 'aa', .32, 1.1, breath=.6), .45)), 1, -18.5)
G('pickup_armor', lambda r, i: mx((0, RIP(r, .34, 90, 260), .9), (.36, B(r, .07, 300, 3500, 60), .9), (.36, TH(180, 80, .12, 24, 2, 20), .6)), 1, -18)
G('pick_found', lambda r, i: tail(mx((0, K(r, 'plastic', 1900, .06), .5), (.03, GT([(k*.075, [m], .9, 1, 'open') for k, m in enumerate((64, 67, 71, 76, 79))], 1.1, 'clean', 733, 1)), (.03, GT([(.3, [76], .8, 1, 'open', {'vib': .4})], 1.1, 'lead', 734, 1), .35), (.33, SHA(r, .6, 16, 3000, 9000), .15)), .5), 1, -17)
G('hurt_you', lambda r, i: hit_bus(mx((0, TH(210-12*i, 70, .26), .7), (0, B(r, .09, 200, 2600, 45), .7), (.006, GT([(0, [40, 41+i], .12, 1, 'x')], .2, 'fuzz', 735+i), .5), (.015, V(r, [190-10*i, 140], ['A', 'E', 'o', 'a'][i], .17, 1, .5, .3), .35)), 1.5, grit=.6), 4, -16, rg=8)
G('heart', lambda r, i: norm(mx((0, TH(95, 48, .2, 18, 2.4, 14)), (.0, B(r, .06, 90, 500, 50), .3), (.26, TH(80, 42, .24, 18, 2.2, 13), .75), wrap=.95)+eq(mx((0, TH(190, 96, .12, 18, 3, 20)), (.26, TH(160, 84, .12, 18, 3, 20), .7), wrap=.95), ('lp', 700))*.35), 1, -21, True, 8)
G('down_you', lambda r, i: tail(hit_bus(mx((0, stopdown(np.r_[GT([(0, [40, 47, 52], 1.2, 1, 'open')], 1.2, 'hardcore', 740), np.zeros(ns(.2), F)], .05, .9)), (0, DR([(0, 'kick', 1), (0, 'floor', 1), (.75, 'low', 1), (.75, 'kick', .9)], 1.3, 55, room=2), .8), (.76, TH(90, 36, .5), .6)), 1.3), .3), 1, -15.5, rg=8)
G('revive', lambda r, i: tail(hit_bus(mx((0, rev(DR([(0, 'crash', .9, .5)], .5, 56)), .5), (0, STR(r, [90, 330], .46), .25), (.48, GT([(0, [45, 52, 57, 61, 64], .9, 1, 'open')], .95, 'crunch', 741, 3)), (.48, DR([(0, 'kick', 1.1), (0, 'rimshot', 1), (0, 'crash2', .8, .9)], 1, 57, room=2), .8)), 1.3), .4), 1, -15.5)
G('shot_wall', lambda r, i: mx((0, SQ(r, .11, 1100+150*i, 260), .8), (0, B(r, .08, 250, 3800, 50), .7), (0, TH(170, 80, .1, 24, 2, 26), .4), (.03, CRI(r, .1, 90), .15)), 4, -20.5, rg=22)
G('shot_blocked', lambda r, i: mx((0, K(r, 'tin', 640+90*i, .2)), (0, B(r, .05, 400, 6000, 80), .8), (.002, QU(r, [900+100*i, 1700], .12, 70, .3, .002, .06), .3), (0, TH(190, 90, .1), .5)), 3, -17)
G('weak_ping', lambda r, i: mx((0, K(r, 'ding', [1180, 1400][i], .5)), (0, K(r, 'bell', [590, 700][i], .4), .5), (0, B(r, .02, 1500, 12000, 180), .5), (0, TH(230, 100, .1, 26, 2, 24), .5)), 2, -16, rg=60)
G('armor_tink', lambda r, i: mx((0, K(r, 'dish', [2350, 2700, 2050][i], .16)), (0, B(r, .015, 2500, 12000, 220), .7), (.01, whi(r, [3000+300*i, 2100], .12, .4, 0, .002, .08), .14)), 3, -19, rg=40)
G('dissolve', lambda r, i: mx((0, CRI(r, .75, 130, 1800, 11000)*cv([1, .8, .1], ns(.75)).astype(F)), (0, B(r, .7, 500, 5000, 5, .03), .4), (.04, K(r, 'bar', [660, 780, 590][i], .6), .10)), 3, -23)
G('burner', lambda r, i: norm(FIRE(r, 2.0, lo=110, hi=2200, crk=6, flut=17)+hum(2.0, 86, (1, 2, 3, 4))*.12), 1, -21.5, True, 16)
G('laser_hum', lambda r, i: norm(np.tanh((hum(2.0, 100, (1, 2, 3, 4, 6, 8, 12), .5)*lfo(2, 26, .3)+.35*hum(2.0, 1240, (1, 1.5), .5)*lfo(2, 5, .5)+.12*cn(r, ns(2), 2500, 9000)*lfo(2, 26, .8)*.5)*1.6)), 1, -21.5, True, 18)
G('water_step', lambda r, i: mx((0, SQ(r, .2, 900+120*i, 350), .7), (0, B(r, .22, 500, 7000, 16, .004), .7), (.05, BUB(r, .25, 40, 400, 1700), .5), (0, TH(130, 70, .12), .35)), 4, -22.5, rg=14)
G('pendulum', lambda r, i: mx((0, W(r, .75, 110, [2600, 3000][i], .5, 2)), (.12, blade(r, [420, 370][i], .7), .22), (.3, CK(r, .2, 40, (380, 900), .012), .16)), 2, -18, rg=20)
G('carousel', lambda r, i: norm(mx(*[(k*.4+.02*r.random(), K(r, 'plastic', r.uniform(170, 260), .14), r.uniform(.4, .8)) for k in range(8)], *[(k*.8+.2, CK(r, .3, [22, 30], (300, 800), .012), .35) for k in range(4)], wrap=3.2)*.6+norm(hum(3.2, 50, (1, 2, 3, 5))*.5+cn(r, ns(3.2), 100, 900)*lfo(3.2, 8, .3)*.5)*.5), 1, -24, True, 22)
G('lift', lambda r, i: norm(MOTl(r, 3.0, 24, 9)*.6+mx(*[(k*.5, K(r, 'iron', 240+20*(k % 2), .2), .5) for k in range(6)], wrap=3.0)*.35+cn(r, ns(3), 60, 400)*.12), 1, -23.5, True, 18)
G('belt', lambda r, i: norm(mx(*[(k*.2, K(r, 'plastic', 330+r.uniform(-20, 20), .08), .5+.4*(k % 4 == 0)) for k in range(12)], (1.1, QU(r, [820, 980, 760], .22, 50, .4, .06, .08), .18), wrap=2.4)*.6+cn(r, ns(2.4), 140, 1600)*lfo(2.4, 12, .35)*.16+hum(2.4, 58, (1, 2, 3))*.25), 1, -25, True, 16)
def MOTl(r, L, f, blades=7, brush=.35):
    n = round(f*L); N = ns(L); p = TAU*n*np.arange(N)/N; y = .8*np.sin(p)+.5*np.sin(2*p+.3)+.55*np.sin(blades*p)+.35*np.sin(2*blades*p+1)+.2*np.sin((3*blades+1)*p); return norm(np.tanh(y*.45+cn(r, N, 300, 9000)*brush*(.5+.5*np.abs(np.sin(p/2 if n % 2 == 0 else p)))).astype(F))
G('lamp_out', lambda r, i: mx((0, K(r, 'glass', 2600, .2), .8), (0, B(r, .05, 1500, 12000, 90), .8), (.02, SHA(r, .5, 22), .5), (0, ELE(r, .2, 100, .5, 12), .6), (.2, whi(r, [420, 160], .35, .1), .12)), 1, -18)
def roar_(r, i): d = 4.5; x = crowd(d, r, 170, 1, 'cheer', False, 1.2, 20, 1.6); t = tv(d); return np.tanh(x*1.8)*(np.minimum(1, .3+t/.7)*np.minimum(1, (d-t)/1.8)).astype(F)
G('crowd_roar', roar_, 1, -14, rg=200)
G('amp_wake', lambda r, i: tail(hit_bus(mx((0, K(r, 'plastic', 330, .1)), (.03, buzz(r, .4, 1.2), .5), (.05, ELE(r, .15, 100, .5, 14), .4), (.32, GT([(0, [40, 47, 52, 56], 1.9, 1, 'open')], 2.0, 'hardcore', 745, 4)), (.32, DR([(0, 'kick', 1.1), (0, 'crash', .8, 1.2)], 1.4, 58, room=4), .7), (.6, HOWL(r, 76, 1.5, bloom=.5), .22)), 1.4), .8), 1, -14, rg=60)
def suckout(r, d, f0=9000, f1=120):
    m = ns(d); t = np.arange(m)/SR/d; y = rev(DR([(0, 'crash', 1, d), (0, 'china', .6, d)], d, 60, room=3))[:m]; nz = noise(r, m, 80, 12000).astype(float); C = f0*(f1/f0)**t; j = np.arange(0, m, 32); q = _tr(nz, C[j], 3); return norm((norm(q)*.7+y*.5)*(t**2.2).astype(F))
def _tr(x, C, q): from sfx_kit import _tract; return _tract(x, np.vstack([C, C*.55]), np.vstack([C, C*.55])/q, 32, SR).astype(F)
G('silence_in', lambda r, i: mx((0, whi(r, [2600, 300], .6, .3, 0, .01, .2)[::1], .10), (0, B(r, .08, 300, 5000, 40), .3), (0, suckout(r, 1.15)), (1.13, TH(70, 38, .10), .25)), 1, -15, rg=200)
G('silence_out', lambda r, i: tail(hit_bus(mx((0, TH(120, 40, .7, 7, 2.4, 5)), (0, DR([(0, 'crash', 1, 1.6), (0, 'kick', 1.1), (0, 'crash2', .8, 1.6)], 1.6, 61, room=6, t60=1.1), .9), (0, W(r, .7, 200, 9000, .15, 1.4), .6), (.03, HOWL(r, 81, 1.2, bloom=.2)*dec(ns(1.2), 2), .15)), 1.4), .7), 1, -14, rg=200)
