"""Floor 8, HEAVY MEDIEVAL (0.5.0): what nobody on the other floors makes (group "realm"). Bow, shield, three potions, the rope to slide on, a shy dragon and THE AXE OF AXES. The floor's idea can be heard here, too: everything with strings
is thin (no low half) until the axe plays the chord that was missing. The shield sings E, G, A, B, the notes of the band's riffs. Everything else is borrowed (PitSound.Like)."""
from sfx_kit import *
world('realm', 34)
def soft(y, a=.001, rel=.04): return ev(np.asarray(y, F), a, rel)
def pluck(m, d=.6, k=5.0, bright=.5):          # a string with nothing below it: a lute that was robbed
    t = tv(d); f = hz(m); return norm(sum(np.sin(TAU*f*q*t*(1+.0004*q*q))*np.exp(-t*(k+2.2*q))/q**(1.25-bright) for q in range(1, 10)).astype(F))
def ring(m, d=1.0, k=3.2):                     # a big shield, struck: iron with a note in it
    t = tv(d); f = hz(m); return norm(sum(np.sin(TAU*f*q*t+q)*np.exp(-t*(k*(1+.55*j)))*g for j, (q, g) in enumerate(((1, 1), (2.01, .7), (2.76, .5), (4.07, .4), (5.43, .28), (6.8, .16)))).astype(F))
# ------------------------------------------------------------------ the bow
G('bow_grab', lambda r, i: soft(mx((0, K(r, 'wood', 340, .10), .8), (.02, CK(r, .16, [40, 90], (300, 760, 1700), .008, .4), .5), (.03, pluck(64, .3, 9), .35))), 1, -21, rg=10)
G('bow_click', lambda r, i: soft(mx((0, K(r, 'wood', [900, 1010, 1130][i], .035)), (0, B(r, .008, 1800, 8000, 260), .5), (.004, CK(r, .05, [120, 160], (500, 1200, 2600), .005, .3), .35)), .0004, .01), 3, -22, rg=10)
G('bow_full', lambda r, i: soft(mx((0, K(r, 'wood', 420, .12)), (0, K(r, 'bell', hz(76), .5, .5), .45), (.01, CK(r, .22, [70, 26], (280, 700, 1500), .012, .4), .5)), .0005), 1, -18, rg=12)
G('bow_shot', lambda r, i: hit_bus(mx((0, TW(r, [92, 100, 86][i], [210, 230, 196][i], .34), .8), (0, pluck([52, 52, 47][i], .5, 7, .7), .8), (0, W(r, .22, 700, 6500, .12, 3), .75), (0, TH(170, 80, .09), .5)), 1.4), 3, -15.5, rg=26)
G('bow_hit', lambda r, i: hit_bus(mx((0, K(r, 'wood', [260, 300, 230][i], .14)), (0, B(r, .03, 500, 6000, 110), .7), (0, TH(200, 90, .10), .7), (.02, TW(r, [70, 82, 64][i], [120, 140, 110][i], .30), .45)), 1.4), 3, -16, rg=30)
G('bow_lit', lambda r, i: soft(mx((0, W(r, .45, 180, 3600, .25, 1.6)), (.04, B(r, .4, 120, 1600, 7), .8), (.10, CRI(r, .5, 60, 1500, 9000), .35)), .004, .15), 1, -17, rg=18)
# ------------------------------------------------------------------ the shield
for k, m in enumerate((52, 55, 57)): G('shield_%d' % (k+1), lambda r, i, m=m, k=k: hit_bus(mx((0, ring(m, .9+.15*k, 3.4), 1), (0, K(r, 'iron', hz(m+24), .20), .45), (0, TH(180, 60, .16), .9), (0, B(r, .03, 600, 6000, 110), .6), (0, W(r, .2, 300, 3000, .2, 3), .4)), 1.6), 1, -14.5+k*.4, rg=34)
def riffs(r): q = .1172*2; return soft(dirt(mx((0, GT([(0, [40, 47, 52], q*1.4, 1, 'open'), (q*1.5, [43, 50, 55], q*.9, 1, 'open'), (q*2.5, [45, 52, 57], q*.9, 1, 'open'), (q*3.5, [47, 54, 59], 1.0, 1, 'open')], q*3.5+1.15, 'crunch', 8)), (0, ring(52, 1.4, 2.4), .4), (q*3.5, ring(59, 1.2, 2.4), .4), (0, TH(150, 45, .3), .5), (q*3.5, BANG(r, .5, 90, 6000, 9), .4)), 1.3), .001, .35)
G('shield_riff', lambda r, i: riffs(r), 1, -12.5, rg=60)
G('shield_stop', lambda r, i: hit_bus(mx((0, K(r, 'iron', [410, 470, 360][i], .22)), (0, K(r, 'wood', 190, .12), .6), (0, TH(190, 85, .12), .7), (0, B(r, .02, 900, 7000, 160), .6)), 1.4), 3, -16.5, rg=24)
G('shield_send', lambda r, i: hit_bus(mx((0, K(r, 'iron', [620, 700, 560][i], .35)), (0, ring([64, 67, 69][i], .5, 6), .7), (.01, W(r, .30, 500, 7000, .3, 2), .7), (0, TH(210, 80, .12), .6)), 1.4), 3, -15, rg=34)
# ------------------------------------------------------------------ the potions and who has to live with them
G('potion_break', lambda r, i: hit_bus(mx((0, SHA(r, .5, 34, 2200, 9500), .8), (0, K(r, 'bell', [1500, 1750, 1300][i], .25), .5), (0, B(r, .10, 300, 3200, 34), .8), (.05, BUB(r, .6, 22, 300, 1100, 1.6), .7), (.02, W(r, .4, 250, 2600, .2, 2), .5)), 1.2), 3, -15.5, rg=34)
def poofs(r): return mx((0, B(r, .22, 180, 2400, 16)), (0, W(r, .3, 300, 4200, .2, 2), .6))
def cluck(r, k, n): return mx(*[(j*[.17, .13, .20][k]+r.uniform(0, .015), V(r, [[430, 620, 390], [500, 700, 440], [380, 560, 340]][k], 'eau', .075, 1.7, rough=.3, breath=.14, drive=1.4), .55+.1*j) for j in range(n)], (n*[.17, .13, .20][k]+.02, V(r, [[520, 900, 1040, 700], [600, 1050, 900], [450, 820, 960, 520]][k], 'aeea', [.42, .34, .5][k], 1.7, rough=.35, breath=.12, vib=.03, drive=1.6)))
G('chicken_cluck', lambda r, i: soft(mx((0, poofs(r), .5), (.08, cluck(r, i, [2, 3, 1][i])))), 3, -16, rg=34)
G('chicken_die', lambda r, i: soft(mx((0, V(r, [[800, 1250, 620], [700, 1150, 480]][i], 'aea', .34, 1.8, rough=.5, breath=.2, drive=1.8)), (.10, poofs(r), .9), *[(.22+.09*j, FL(r, .10, 26, 500, 4200, 4), .4-.09*j) for j in range(4)])), 2, -15, rg=34)
G('spell_feather', lambda r, i: soft(mx((0, poofs(r), .5), (.02, whi(r, [420, 620, 900, 1320], .8, .5, .04, .05, .3), .5), (.1, FL(r, .7, 17, 500, 5200, 3), .5)), .004, .2), 1, -18, rg=34)
G('spell_tiny', lambda r, i: soft(mx((0, poofs(r), .45), (.02, SQ(r, .55, 520, 1900, .35), .7), (.10, V(r, [240, 420, 760, 980], 'aoei', .55, 1.5, rough=.05, breath=.1, vib=.03), .7), (.62, PO(r, 1300, .06), .6))), 1, -17, rg=34)
G('spell_off', lambda r, i: soft(mx((0, W(r, .34, 400, 7000, .25, 2)), (0, whi(r, [[1500, 700], [1800, 800], [1300, 600]][i], .26, .3, 0, .004, .1), .45), (.01, K(r, 'bell', [2100, 2500, 1850][i], .30), .4)), .002, .08), 3, -20, rg=22)
# ------------------------------------------------------------------ the gold ring and the rope
G('rope_tight', lambda r, i: hit_bus(mx((0, K(r, 'iron', 780, .5), .9), (0, K(r, 'bell', hz(71), .9, .8), .5), (.06, W(r, .3, 400, 3600, .4, 2), .5), (.24, TW(r, 60, 130, .5), .8), (.26, CK(r, .4, [24, 60], (180, 480, 1100), .014, .4), .5)), 1.3), 1, -14.5, rg=60)
G('zip_on', lambda r, i: hit_bus(mx((0, CLO(r, .14, 300, 3400, 2), .7), (0, K(r, 'iron', 1100, .16), .6), (.05, STR(r, [90, 150, 120], .30), .7), (.04, TH(130, 60, .2), .6)), 1.2), 1, -17, rg=20)
G('zip_run', lambda r, i: soft(mx((0, ZI(r, .62, [150, 172, 190][i], [180, 205, 160][i], 1100, 4600, .45)*cv([0, .8, 1, .8, 0], ns(.62)).astype(F)), (0, WIND(r, .62, (700, 1100), (2, 3), 3, .3)*cv([0, 1, 1, 0], ns(.62)).astype(F), .5), (.1, K(r, 'iron', [1500, 1700, 1350][i], .05), .2), (.38, K(r, 'iron', [1350, 1500, 1650][i], .05), .2)), .03, .06), 3, -20, rg=26)
G('zip_off', lambda r, i: hit_bus(mx((0, K(r, 'iron', 900, .14), .6), (.05, TH(150, 55, .26), 1), (.05, CLO(r, .2, 220, 2600, 2), .7), (.14, K(r, 'wood', 260, .12), .4)), 1.2), 1, -17, rg=20)
# ------------------------------------------------------------------ ASHLEY
def hic(r, i): a = [[(0, 210, 520, .13), (.17, 330, 170, .10)], [(0, 240, 610, .11), (.15, 380, 190, .09)], [(0, 180, 460, .15), (.20, 300, 150, .11)]][i]; return mx(*[(t, V(r, [f0, f1], 'ie' if k == 0 else 'uo', d, .8, rough=.14, breath=.25, drive=1.3), 1-.3*k) for k, (t, f0, f1, d) in enumerate(a)], (.02, PO(r, 420, .09), .55), (.05, TH(140, 80, .12), .5), (.24, noise(r, ns(.3), 300, 2400)*cv([0, 1, 0], ns(.3)).astype(F), .16))
G('ashley_hic', lambda r, i: room(soft(hic(r, i)), .2, .6, 'room', 4), 3, -15, rg=60)
G('ashley_fire', lambda r, i: hit_bus(mx((0, V(r, [[190, 520, 260], [220, 580, 300], [170, 470, 230]][i], 'iea', .26, .75, rough=.4, breath=.4, drive=1.6), .7), (.07, W(r, .7, 140, 4200, .22, 1.5)), (.08, B(r, .6, 90, 1500, 6), .9), (.12, CRI(r, .7, 70, 1300, 9000), .4), (.06, TH(140, 46, .35), .7)), 1.4), 3, -13.5, rg=80)
G('rein_grab', lambda r, i: soft(mx((0, CLO(r, .12, 260, 3000, 2), .8), (.02, STR(r, [130, 190, 160], .18), .6), (.05, K(r, 'iron', 2100, .10), .35), (.10, K(r, 'iron', 2700, .08), .22))), 1, -21, rg=10)
def through(r): return soft(mx((0, K(r, 'bell', hz(76), 1.0, .8)), (.06, K(r, 'bell', hz(79), 1.0, .8), .8), (.12, K(r, 'bell', hz(83), 1.2, .8), .8), (0, W(r, .45, 400, 7500, .3, 1.8), .7), (.12, pluck(64, .8, 4), .4)), .001, .3)
G('ring_through', lambda r, i: through(r), 1, -15.5, rg=60)
# ------------------------------------------------------------------ THE AXE OF AXES: before the chord comes back, and after
def thin(r): t = GT([(0, [64, 71, 76], .7, 1, 'open')], 1.0, 'crunch', 5); return soft(mx((0, eq(t, ('hp', 700), ('hp', 700), ('pk', 2400, 5, 1)), 1), (0, pluck(76, .5, 8, .8), .5), (0, K(r, 'tin', 1500, .14), .3)), .001, .15)
G('axeofaxes_thin', lambda r, i: thin(r), 1, -19, rg=30)
G('axeofaxes_loud', lambda r, i: soft(dirt(mx((0, GT([(0, [28, 35, 40, 47, 52], 2.1, 1, 'open')], 2.5, 'crunch', 5)), (0, TH(110, 41, .8, 7, 2.6, 4), .7), (0, BANG(r, .7, 60, 6000, 8), .45), (0, np.sin(TAU*hz(28)*tv(2.0)).astype(F)*dec(ns(2.0), 1.4), .5)), 1.5), .001, .5), 1, -10.5, rg=120)
