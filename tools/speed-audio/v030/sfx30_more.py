"""0.3.0 sound, second batch: BOOTLEG, rewards and menus, bosses, cold open, comfort, track hazards. Run through sfx30.py."""
from sfx30 import *
from band30 import _read
import songlib as SL
VR = VM+'Ratchet/'; VG = VM+'Gong 1/'; VF = VM+'Flexatone/'; VC = VM+'Cowbells/'; VT = 'vcsl_drums/Membranophones/Struck Membranophones/Timpani 1/Roll/'; VB = 'vcsl_drums/Membranophones/Struck Membranophones/Bass Drum 1/'


def tail(x, sec): d = len(x)/SR; return x*np.minimum(1, (d-tv(d)[:len(x)])/sec).astype(F)
def choke(x, at, ms=18): k = ns(at); y = x.copy(); y[k:] *= np.exp(-np.arange(len(x)-k)/(ms/1000*SR)).astype(F); return y
def ramp(d, pts): return np.interp(tv(d), [a for a, _ in pts], [b for _, b in pts]).astype(F)
def whoosh(r, d, lo=200, hi=5200, peak=.45, sharp=2.6):
    """Air parted by something with an edge: the band climbs and falls with the speed."""
    t = tv(d); u = np.clip(1-np.abs(t/d-peak)/np.where(t/d < peak, peak, 1-peak), 0, 1)**sharp; n = noise(r, len(t), lo, hi); lp_ = eq(noise(r, len(t), 60, 900), ('pk', 300, 5, .8)); return ((n*u*.55+lp_*u*.75)*.5).astype(F)
def shell(r, semi=0, g=1.0):
    """Hard plastic: a cassette case against a knuckle."""
    d = .11; t = tv(d); y = sum(a*np.sin(TAU*f*2**(semi/12)*t+r.uniform(0, 6))*np.exp(-t*k) for f, a, k in ((410, .8, 70), (930, .7, 95), (1740, .6, 130), (2950, .35, 190))); return ((y*.5+noise(r, len(t), 900, 7000)*np.exp(-t*260)*.5)*g).astype(F)
def rattle(r, d, rate=17, g=1.0):
    x = buf(d); t = 0.0
    while t < d-.05: add(x, t, shell(r, r.uniform(-4, 5)), g*r.uniform(.15, .7)); t += r.exponential(1/rate)
    return x
def spool(r, d, a, b):
    """Tape racing past the head: a motor whine with cogs, sliding from a to b hertz."""
    t = tv(d); f = a*(b/a)**(t/d); ph = TAU*np.cumsum(f)/SR; y = (np.sin(ph)+.6*np.sin(2.01*ph)+.4*np.sin(3.02*ph))*(.6+.4*np.sign(np.sin(ph/14)))*.25+noise(r, len(t), 700, 5200)*(.3+.3*np.sin(ph/14)); return amp((y*.35).astype(F), 'crunch', .9, 3)
def engine(r, d, rpm, gear=1.0):
    """A V-twin through a guitar amp. rpm: [(sec, revs per minute)]."""
    t = tv(d); f = np.interp(t, [a for a, _ in rpm], [b/60 for _, b in rpm]); ph = np.cumsum(f)/SR; y = np.zeros(len(t))
    for off, g in ((0, 1), (.42, .86)): u = (ph+off) % 1; y += g*np.exp(-u*9)*np.sin(TAU*u*(3.1+.02*f))+.35*g*np.exp(-u*26)*r.normal(size=len(t))
    y = eq(y.astype(F), ('hp', 45), ('pk', 180, 6, .8), ('pk', 950, 4, .8)); return amp((y*.55*gear).astype(F), 'fuzz', 1.1, 12)+.5*norm(eq(y, ('lp', 260)))
def screech(r, d, f0, f1, rough=.5):
    """Metal dragged on metal: stick and slip."""
    t = tv(d); f = np.interp(t/d, np.linspace(0, 1, 9), f0+(f1-f0)*np.linspace(0, 1, 9)+r.normal(0, abs(f0)*.09, 9)); ph = TAU*np.cumsum(f)/SR; am = np.clip(.5+rough*np.interp(t, np.linspace(0, d, int(d*45)+2), r.normal(0, 1, int(d*45)+2)), 0, 1.4)
    y = (np.sin(ph+1.6*np.sin(ph*.503))+.6*np.sin(ph*1.51+1)+.35*np.sin(ph*2.76))*am*.3+noise(r, len(t), 800, 5000)*am*.14; return np.tanh(eq(y.astype(F), ('hp', 160), ('lp', 6500))*1.6)
def hiss(r, d, a=.004, rel=.05, lo=2200, hi=11000): n = ns(d); return noise(r, n, lo, hi)*env(n, a, rel)*.35
def rail(r, d, rate): x = buf(d); [add(x, k/rate+o, noise(r, 1400, 90, 1700)*env(1400, .0006, .025)*.5+sweep(1400/SR, 190, 85, 30, .0006, 45)[:1400]*1.1, r.uniform(.7, 1)) for k in range(int(d*rate)) for o in (0, .11)]; return x


# ------------------------------------------------------------------ BOOTLEG
@cue('tape_grab', 2, -17, 'bootleg')
def tape_grab(i, r):
    d = .7; x = buf(d); add(x, 0, shell(r, -2+3*i), 1.6); add(x, .05, shell(r, 1), .9); add(x, .06, spool(r, .16, 420, 1500), .7); m = [40, 43][i]; add(x, .20, axe([(0, [m, m+7, m+12], .26, 1, 'open')], .45, 'crunch', 300+i), 2.0); add(x, .20, drums([(0, 'kick', 1), (0, 'rimshot', .8)], .5, 200+i, room=0), 1.1); return hit_bus(choke(x, .50))
@cue('tape_drop', 1, -16.5, 'bootleg')
def tape_drop(i, r):
    d = 1.2; x = buf(d); g = axe([(0, P('E2'), 1.0, 1, 'open')], 1.0, 'crunch', 304); add(x, 0, stopdown(g, .05, .42), 1.9); [add(x, a, shell(r, -5+k), 1.5*.72**k) for k, a in enumerate((.42, .56, .65, .71, .75))]; add(x, .42, drums([(0, 'floor', .8), (0, 'stick', .8)], .6, 203), .9); add(x, .44, rattle(r, .4, 26), .5); return hit_bus(x)
@cue('tape_throw', 2, -17, 'bootleg')
def tape_throw(i, r):
    d = .62; x = buf(d); add(x, 0, whoosh(r, .42, 250, 4800, .3), 1.6); add(x, 0, axe([(0, [40+3*i, 47+3*i], .06, 1, 'x')], .12, 'crunch', 306+i), 1.6); fl = noise(r, ns(.5), 700, 5200)*(.5+.5*np.sign(np.sin(TAU*np.cumsum(np.linspace(34, 20, ns(.5)))/SR)))*np.exp(-tv(.5)*5); add(x, .05, fl.astype(F), .30); add(x, 0, drums([(0, 'kick', .7), (0, 'snare', .5)], .4, 206+i, room=-2), .8); return hit_bus(x)
@cue('tape_catch', 1, -16.5, 'bootleg')
def tape_catch(i, r):
    d = .6; x = buf(d); add(x, 0, SL.clap_('catch', 1).mean(1), 1.0); add(x, 0, shell(r, -4), 1.6); add(x, .015, axe([(0, [40, 47], .2, 1, 'mute'), (.12, [43, 50, 55], .24, 1, 'open')], .5, 'hardcore', 310), 2.0); add(x, 0, drums([(0, 'kick', 1), (.12, 'rimshot', .9), (.12, 'kick', .9)], .55, 210, room=0), 1.1); return hit_bus(choke(x, .38))
@cue('tape_tick', 3, -22, 'bootleg')
def tape_tick(i, r): d = .14; x = buf(d); add(x, 0, drums([(0, 'stick', [.8, .9, 1][i], .12)], d, 212+i, room=-9), 1.2); add(x, 0, shell(r, [-3, 0, -6][i]), .7); add(x, .052, shell(r, 4), .22); return x
@cue('tape_win', 1, -13.5, 'bootleg')
def tape_win(i, r):
    q = 60/160; d = 3.0; x = buf(d); g = [(0, P('E2'), .45*q, 1, 'open'), (.5*q, P('E2'), .4*q, .9, 'mute'), (q, P('G2'), .45*q, 1, 'open'), (1.5*q, P('A2'), .9*q, 1, 'open'), (2.5*q, P('Bb2'), .4*q, 1, 'open'), (3*q, P('A2'), .4*q, 1, 'open'), (3.5*q, P('G2'), .4*q, 1, 'open'), (4*q, P('E2')+[midi('B3')], 5*q, 1, 'open')]
    h = [(0, 'crash', 1, 1.4), (0, 'kick', 1), (q, 'rimshot', 1), (1.5*q, 'kick', 1), (2*q, 'kick', .9), (3*q, 'rimshot', 1), (3.25*q, 'rack', .9), (3.5*q, 'floor', 1), (3.75*q, 'low', 1), (4*q, 'kick', 1.1), (4*q, 'crash', 1.1, 2), (4*q, 'crash2', 1, 2), (4*q, 'rimshot', 1)]
    add(x, 0, axe(g, d, 'hardcore', 312, takes=3), 1.6); add(x, 0, drums(h, d, 215, room=4), 1.4); add(x, 4*q, gang('hey', r, 14, .03), .5); add(x, 4*q+.05, crowd(2.0, r, 110, 1), .35); add(x, 4*q, axe([(0, [76], 1.6, 1, 'open', {'bend': [(0, -2), (.1, -2), (.25, 0)], 'vib': .4})], 1.8, 'lead', 314, takes=1), .9); return tail(hit_bus(x, 1.4), 1.1)


# ------------------------------------------------------------------ rewards and menus: the drummer counts your score
@cue('tally_rim', 3, -20.5, 'rewards')
def tally_rim(i, r): d = .22; return hit_bus(drums([(0, 'stick', [.75, .85, 1][i]), (0, 'rimshot', [.35, .5, .65][i], .18)], d, 220+i, room=-4, t60=.3)*1.4)
@cue('tally_kick', 1, -17.5, 'rewards')
def tally_kick(i, r): d = .5; x = drums([(0, 'kick', 1.1), (0, 'floor', .7), (0, 'rimshot', .6, .2)], d, 224, room=1, kick=2)*1.5; add(x, 0, np.tanh(sweep(.35, 160, 55, 18, .001, 11)*2), .35); return hit_bus(x, 1.4, grit=.5)
@cue('unlock_stab', 3, -14, 'rewards')
def unlock_stab(i, r):
    d = 1.0; x = buf(d); m = [40, 43, 38][i]; add(x, 0, axe([(0, [m, m+7], .09, 1, 'mute'), (.11, [m, m+7, m+12, m+[16, 15, 19][i]], .55, 1, 'open')], .8, 'hardcore', 320+i, takes=4), 1.9); add(x, 0, drums([(0, 'snare', .8), (.055, 'snare', .7), (.11, 'kick', 1.1), (.11, 'rimshot', 1), (.11, 'crash', 1, .7), (.11, 'floor', .9)], d, 226+i, room=4), 1.4); return hit_bus(choke(x, .68), 1.45)
LV = [([(0, 40, .22), (.25, 40, .12, 'mute'), (.375, 43, .24), (.625, 45, .24), (.875, 46, .12), (1.0, 45, .24), (1.25, 43, .24), (1.5, 40, .22)], [(0, 'kick'), (0, 'crash'), (.25, 'rimshot'), (.625, 'kick'), (.75, 'rimshot'), (1, 'kick'), (1.25, 'rack'), (1.375, 'floor'), (1.5, 'kick'), (1.5, 'rimshot'), (1.5, 'crash2')]),
      ([(0, 38, .12, 'mute'), (.125, 38, .12, 'mute'), (.25, 41, .24), (.5, 38, .12, 'mute'), (.625, 44, .24), (.875, 43, .24), (1.125, 41, .24), (1.5, 38, .22)], [(0, 'kick'), (.25, 'rimshot'), (.5, 'kick'), (.625, 'kick'), (.75, 'rimshot'), (1.125, 'rimshot'), (1.25, 'rack'), (1.375, 'floor'), (1.5, 'kick'), (1.5, 'rimshot'), (1.5, 'china')]),
      ([(0, 45, .36), (.375, 45, .12, 'mute'), (.5, 48, .24), (.75, 50, .36), (1.125, 48, .24), (1.375, 43, .12), (1.5, 45, .22)], [(0, 'kick'), (0, 'crash2'), (.25, 'rimshot'), (.5, 'kick'), (.75, 'rimshot'), (.875, 'kick'), (1.125, 'floor'), (1.25, 'floor'), (1.375, 'low'), (1.5, 'kick'), (1.5, 'rimshot'), (1.5, 'crash')])]
@cue('level_riff', 3, -13.5, 'rewards')
def level_riff(i, r):
    s = [1.0, .98, 1.02][i]; g, h = LV[i]; d = 1.85*s; x = buf(d); add(x, 0, axe([(a*s, [m, m+7, m+12], L*s, 1, k[0] if k else 'open') for a, m, L, *k in g], d, ['crunch', 'hardcore', 'fuzz'][i], 325+i, takes=3), 1.8)
    add(x, 0, drums([(a*s, n, 1 if n not in ('crash', 'crash2', 'china') else .9, *([.55 if a else 1.1] if n in ('crash', 'crash2', 'china') else [])) for a, n in h], d, 230+i, room=3), 1.4); return hit_bus(choke(x, 1.5*s+.2, 9), 1.45)      # ends on the hit, hands on the strings
@cue('sticker_slap', 3, -18.5, 'rewards')
def sticker_slap(i, r): d = .34; x = buf(d); add(x, 0, paper(r, .14), 1.7); add(x, 0, SL.clap_(f'st{i}', 1).mean(1)[:ns(.2)], .35); add(x, 0, drums([(0, ['floor', 'mid', 'rack'][i], .8, .25), (0, 'kick', .6)], d, 234+i, room=-3), .9); return hit_bus(x)
@cue('patch_stitch', 1, -18, 'rewards')
def patch_stitch(i, r):
    d = .95; x = buf(d); t = 0; k = 0
    while t < .66: add(x, t, drums([(0, 'stick', .5+.2*(k % 2), .06)], .1, 238+k % 3, room=-9), .7); add(x, t+.012, noise(r, 420, 1500, 7500)*env(420, .0003, .006), .16); add(x, t, sweep(.05, 210, 120, 50, .0005, 70), .5); t += .062-.018*min(1, t/.3); k += 1
    add(x, .70, axe([(0, [40, 47, 52], .13, 1, 'open')], .24, 'crunch', 330), 1.9); add(x, .70, drums([(0, 'kick', 1), (0, 'rimshot', .8)], .25, 241, room=-1), 1.1); return hit_bus(x)
@cue('locked_thunk', 2, -19, 'rewards')
def locked_thunk(i, r): d = .32; x = buf(d); add(x, 0, axe([(0, [40-i, 46-i], .09, 1, 'x'), (.012, [40-i, 41-i], .12, 1, 'mute')], .25, 'crunch', 332+i), 1.8); add(x, 0, drums([(0, 'kick', .8, .2), (0, 'stick', .7, .1)], d, 243+i, room=-8), 1.0); add(x, 0, brake(2, 2, -14-2*i, .16), .22); return eq(hit_bus(x), ('lp', 3600))
@cue('pick_slap', 3, -16.5, 'rewards')
def pick_slap(i, r): d = .55; x = buf(d); add(x, 0, paper(r, .16), 1.3); add(x, 0, drums([(0, ['rack', 'mid', 'floor'][i], 1), (0, 'kick', 1), (0, 'snare', .5, .2)], d, 246+i, room=1, toms=2), 1.3); m = [47, 45, 40][i]; add(x, 0, axe([(0, [m, m+7], .14, 1, 'mute')], .3, 'crunch', 335+i), 1.8); return hit_bus(x, 1.35)
@cue('pick_take', 1, -14.5, 'rewards')
def pick_take(i, r):
    d = 1.3; x = buf(d); add(x, 0, paper(r, .30, True), 1.4); add(x, 0, amp(scrape(.22, 41, 800, 4000), 'crunch', 1.4, 2), 1.3); add(x, .20, axe([(0, [38, 45, 50], .1, 1, 'open'), (.12, [38, 45, 50, 57], .75, 1, 'open')], 1.0, 'hardcore', 339, takes=3), 1.9); add(x, .20, drums([(0, 'kick', 1), (0, 'rimshot', 1), (.12, 'kick', 1.1), (.12, 'crash', 1, .9), (.12, 'low', 1)], 1.0, 250, room=4), 1.4); return hit_bus(choke(x, 1.02, 25), 1.4)
@cue('star', 2, -14.5, 'rewards')
def star(i, r):
    d = 1.15; x = buf(d); m = [45, 40][i]; add(x, 0, drums([(0, 'snare', .7), (.045, 'rimshot', 1), (.045, 'kick', 1.1), (.045, 'crash', 1, 1.0), (.045, 'floor', .9)], d, 253+i, room=4), 1.5); add(x, .045, axe([(0, [m, m+7, m+12], .85, 1, 'open')], 1.0, 'crunch', 341+i, takes=3), 1.7)
    add(x, .045, axe([(0, [m+31], .8, 1, 'open', {'bend': [(0, -3), (.03, -3), (.14, 0)], 'vib': .5})], .95, 'lead', 343+i, takes=1), .95); return tail(hit_bus(x, 1.45), .4)


# ------------------------------------------------------------------ bosses
@cue('boss_rev', 1, -13.5, 'boss')
def boss_rev(i, r): d = 1.7; return tail(hit_bus(engine(r, d, [(0, 1500), (.10, 4600), (.24, 5200), (.5, 1900), (.66, 1800), (.9, 6200), (1.15, 6800), (1.7, 2000)])*1.5+.25*engine(r, d, [(0, 1480), (.12, 5100), (.3, 5500), (.55, 2150), (.68, 2050), (.9, 6700), (1.25, 7050), (1.7, 2350)]), 1.5), .35)
@cue('boss_charge', 1, -14.5, 'boss')
def boss_charge(i, r):
    d = 1.35; x = buf(d); t = tv(d); up_ = ramp(d, [(0, .15), (1.15, 1), (1.2, .2), (1.35, 0)]); add(x, 0, axe([(0, [40, 46], 1.3, 1, 'open', {'bend': [(0, -5), (1.15, 4)]})], d, 'saw', 350)[:len(t)]*up_, 2.0); add(x, 0, drums([(k*.0625, 'floor' if k % 2 else 'low', .35+.035*k) for k in range(18)], d, 256, room=2), 1.3); add(x, 0, jet(d, r, .4, .3, 7, .7, .5)*up_, .5); return hit_bus(x, 1.5)
@cue('boss_lunge', 1, -14, 'boss')
def boss_lunge(i, r): d = .8; x = buf(d); add(x, 0, whoosh(r, .5, 200, 5600, .35), 2.0); add(x, 0, axe([(0, [52, 58], .5, 1, 'open', {'bend': [(0, 0), (.08, 4), (.5, -12)]})], .7, 'fuzz', 353), 1.8); add(x, .02, ork('argh_rr1', -6, .6), .5); add(x, 0, drums([(0, 'kick', 1.1), (0, 'low', 1), (0, 'china', .8, .4)], d, 258, room=3), 1.3); return hit_bus(x, 1.6)
@cue('boss_spray', 1, -19, 'boss', loop=True)
def boss_spray(i, r):
    L = 1.6; N = ns(L); t = np.arange(2*N)/SR; h = np.tile(cn(r, N, 1800, 9500), 2)*(1+.22*np.sin(TAU*np.round(13*L)/L*t)+.18*np.sin(TAU*np.round(29*L)/L*t)); g = np.tile(cn(r, N, 140, 900), 2)*(.7+.3*np.sin(TAU*np.round(23*L)/L*t)); w = np.interp((t % L)/L, np.linspace(0, 1, 17), np.r_[(q := r.uniform(.75, 1.1, 16)), q[:1]])
    return np.tanh((eq(h.astype(F), ('pk', 3200, 6, .9), ('hs', 7000, -4))*.42+g*.30)*w*1.5).astype(F)[N:]
@cue('boss_snipe', 1, -13, 'boss')
def boss_snipe(i, r):
    d = 1.5; x = buf(d); add(x, 0, drums([(0, 'rimshot', 1.1), (0, 'kick', 1.1), (0, 'tshot', 1)], d, 260, room=6, t60=1.0), 1.6); n = ns(.2); add(x, 0, noise(r, n, 700, 12000)*np.exp(-np.arange(n)/(.012*SR)).astype(F), .75); add(x, 0, axe([(0, [64], .8, 1, 'open', {'bend': [(0, 12), (.03, 0), (.6, -2)]})], 1.0, 'lead', 356, takes=1), 1.1); add(x, 0, np.tanh(sweep(.5, 240, 48, 20, .0006, 8)*2), .5); return tail(hit_bus(x+.35*conv(x, reverb_ir('hall', 1.4, 9)).mean(1), 1.6), .6)
@cue('boss_spotlight', 1, -16.5, 'boss')
def boss_spotlight(i, r): d = 1.3; x = buf(d); add(x, 0, brake(2, 3, -13, .5), .8); add(x, 0, sweep(.3, 170, 50, 18, .0008, 11), 1.1); add(x, .035, shell(r, -7), 1.0); add(x, .05, buzz(r, .16, 1.4), 1.0); t = tv(1.2); hum = sum(np.sin(TAU*60*k*t)/k**.7 for k in (2, 3, 4, 6, 8, 12)); add(x, .1, amp((hum*.1*np.exp(-t*1.9)).astype(F), 'crunch', 1, 4), 1.1); add(x, 0, drums([(0, 'kick', 1), (0, 'low', .9)], d, 262, room=6, t60=1), 1.0); return tail(hit_bus(x), .5)
@cue('boss_open', 1, -13.2, 'boss')
def boss_open(i, r):
    """Their amp cuts out. Two cracks, a dead hum, a wide open string: now."""
    d = 1.25; x = buf(d); g = axe([(0, [45, 52, 57], .3, 1, 'open')], .4, 'hardcore', 358); add(x, 0, stopdown(g, .03, .2), 1.6); add(x, 0, drums([(0, 'kick', .9), (.20, 'rimshot', 1.1), (.20, 'kick', 1), (.36, 'rimshot', 1.1), (.36, 'kick', 1.1), (.36, 'crash', .9, .6)], d, 264, room=3), 1.5)
    add(x, .36, axe([(0, [57, 64, 69], .8, 1, 'open', {'bend': [(0, -2), (.05, -2), (.14, 0)], 'vib': .35})], .88, 'lead', 360, takes=2), 1.5); add(x, .36, gang('hey', r, 8), .40); return tail(hit_bus(x, 1.5), .3)
@cue('boss_hurt', 3, -14.5, 'boss')
def boss_hurt(i, r): d = .7; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, ['floor', 'low', 'mid'][i], 1.1), (0, 'rimshot', .9), (0, 'stack', .7)], d, 266+i, room=2), 1.5); m = [40, 43, 38][i]; add(x, 0, axe([(0, [m, m+6, m+11], .34, 1, 'open', {'bend': [(0, 3), (.05, 0), (.34, -4)]})], .5, 'saw', 362+i), 1.8); add(x, .03, ork(['ugh_rr1', 'argh_rr2', 'ugh_rr3'][i], [-5, -3, -7][i], .5), .55); return hit_bus(x, 1.6)
@cue('boss_down', 1, -12.8, 'boss')
def boss_down(i, r):
    d = 3.6; x = buf(d); g = axe([(0, [38, 45, 50, 57], 1.5, 1, 'open')], 1.6, 'hardcore', 366, takes=4); add(x, 0, stopdown(g, .25, 1.1), 1.8); h = [(0, 'kick', 1.1), (0, 'crash', 1.1, 1.2), (0, 'rimshot', 1)]
    for k, a in enumerate(np.cumsum(np.r_[.55, r.uniform(.05, .15, 12)])): h.append((float(a), ['rack', 'stack', 'mid', 'china', 'floor', 'snare', 'low'][k % 7], .6+.4*r.random(), .5))      # the kit goes down the stairs
    h += [(2.05, 'kick', 1.1), (2.05, 'low', 1.1), (2.05, 'floor', 1.1), (2.05, 'crash', 1.1, 2), (2.05, 'crash2', 1.1, 2), (2.05, 'rimshot', 1)]; add(x, 0, drums(h, d, 270, room=5, t60=.9), 1.5); add(x, 2.05, axe([(0, P('E2')+[59], 2.0, 1, 'open')], 2.1, 'saw', 368, takes=3), 1.7); add(x, 2.05, np.tanh(sweep(1.4, 150, 34, 6, .001, 3)*2), .55); [add(x, a, brake(1+k % 2, 3, r.uniform(-9, 2), .4), .22) for k, a in enumerate(r.uniform(.6, 2, 6))]; add(x, 2.2, crowd(2.0, r, 130, 1), .32); return tail(hit_bus(x, 1.55), 1.2)


def sting(d, seed, gtr, hits, r, kind='hardcore', takes=3, room=4, gg=1.7, dg=1.4): x = buf(d); add(x, 0, axe(gtr, d, kind, seed, takes=takes), gg) if gtr else None; add(x, 0, drums(hits, d, seed, room=room), dg); return x
@cue('sting_riot', 1, -13.2, 'sting')
def sting_riot(i, r):
    """The biker: throttle, then a boogie in A that never learned manners."""
    q = 60/176; o = 1.05; d = 4.1; b = [(0, 45, 52), (1, 45, 54), (2, 45, 55), (3, 45, 54), (4, 45, 52), (5, 45, 54), (6, 48, 55), (7, 50, 57)]; x = sting(d, 400, [(o+k*q/1, [a, c], q*.8, 1 if k % 2 == 0 else .85, 'open') for k, a, c in b]+[(o+8*q, [40, 47, 52, 59], d-o-8*q, 1, 'open')], [(o, 'crash', 1, 1.2), *[(o+k*q, 'kick', 1) for k in range(0, 8, 2)], *[(o+k*q, 'rimshot', 1) for k in range(1, 8, 2)], (o+6.5*q, 'rack', 1), (o+7.5*q, 'floor', 1), (o+8*q, 'kick', 1.1), (o+8*q, 'crash', 1.1, 1.8), (o+8*q, 'crash2', 1.1, 1.8), (o+8*q, 'low', 1)], r)
    add(x, 0, engine(r, 1.25, [(0, 1600), (.15, 5200), (.35, 5400), (.55, 2400), (.7, 6600), (1.05, 7200), (1.25, 3000)]), 1.1); [add(x, o+8*q+.14+.17*k, ork('blah_rr%d' % (1+k % 3), -4-k*.6, .16), .4) for k in range(5)]; add(x, o+8*q, engine(r, 1.4, [(0, 6200), (.5, 6800), (1.4, 1800)])*np.exp(-tv(1.4)*1.3).astype(F), .5); return tail(hit_bus(x, 1.5), .8)
@cue('sting_splitlip', 1, -14, 'sting')
def sting_splitlip(i, r):
    """The quiet one: a blade, three cold notes, one cut."""
    d = 4.0; x = buf(d); add(x, 0, screech(r, .75, 1500, 3100, .25)*np.sin(np.pi*tv(.75)/.75).astype(F)**.7, .28); g = Strings('green', ns(d), 'lip'); [g.note(a, m, 1.4, .9, 'open', string=k % 3, **kw) for k, (a, m, kw) in enumerate(((.75, 57, {}), (1.35, 58, {}), (1.95, 51, {'vib': .3})))]; c = amp(g.render(), 'clean', 1.9, 3); add(x, 0, (c+verb(c, 'spring', 2.4, .8, 1).mean(1)*1.0), 2.0); add(x, .75, drums([(0, 'stick', .8), (.6, 'stick', .8), (1.2, 'stick', .9)], 1.6, 403, room=6, t60=1), .8)
    h = 2.85; add(x, h-.32, whoosh(r, .36, 600, 8000, .85, 3), 1.5); add(x, h, axe([(0, [39, 45, 51], 1.5, 1, 'open')], 1.5, 'saw', 404, takes=4), 1.9); add(x, h, drums([(0, 'kick', 1.1), (0, 'rimshot', 1.1), (0, 'low', 1.1), (0, 'china', 1.1, 1.4), (0, 'crash', 1, 1.4)], d-h, 405, room=7, t60=1.2), 1.6); add(x, h, anvil(2, 3, -7, .5), .25); return tail(hit_bus(x, 1.55, -11), .8)
@cue('sting_vandal', 1, -13.5, 'sting')
def sting_vandal(i, r):
    """The tagger: rattle, hiss, a scratched riff and a tune under the breath."""
    q = 60/132; d = 3.9; o = .62; x = buf(d); [(add(x, a, metal(VC+'Cowbell1_Muted_v2_rr1_Mid.wav', 9+r.uniform(-1, 1), .07), .4), add(x, a, shell(r, 6), .4)) for a in (0, .09, .17, .29, .37, .46)]; pat = [(0, 'o'), (.5, 'x'), (.75, 'x'), (1, 'o'), (1.5, 'x'), (1.75, 'o'), (2.25, 'x'), (2.5, 'o'), (3, 'x'), (3.25, 'x'), (3.5, 'o'), (4, 'o'), (4.5, 'x'), (4.75, 'o'), (5.25, 'x'), (5.5, 'o')]; ro = [40, 40, 43, 40, 46, 45, 43]; k = 0; g = []
    for a, c in pat: g.append((o+a*q, [ro[k % 7], ro[k % 7]+7], .22 if c == 'o' else .05, 1, 'open' if c == 'o' else 'x')); k += c == 'o'
    e = o+6*q; g.append((e, [40, 46, 52], .9, 1, 'open', {'bend': [(0, 0), (.3, 0), (.9, -7)]})); add(x, 0, axe(g, d, 'fuzz', 407, takes=2), 1.9); add(x, 0, drums([*[(o+a*q, 'kick', 1) for a in (0, .75, 1.75, 2.5, 4, 4.75)], *[(o+a*q, 'rimshot', 1) for a in (1, 3, 5)], *[(o+a*q/2, 'hat', .7) for a in range(12)], (o+5.5*q, 'floor', 1), (e, 'kick', 1.1), (e, 'crash', 1, 1.2), (e, 'rimshot', 1)], d, 408, room=1), 1.4)
    [add(x, o+a*q, hiss(r, L*q, .01, .06), 1.0) for a, L in ((1, .6), (3, .9), (5, .5))]; add(x, e, hiss(r, .9, .01, .5), .9); return tail(hit_bus(x, 1.5), .5)
@cue('sting_headliner', 1, -12.8, 'sting')
def sting_headliner(i, r):
    """All of them at once: organ, choir, three drummers, one curtain."""
    d = 4.3; x = buf(d); og = buf(d); [add(og, a, SL.pipes(ms, L, p), g_) for a, ms, L, p, g_ in ((0, [52, 57, 60, 64], .42, 33, 1), (.5, [53, 58, 62, 65], .42, 34, 1), (1.0, [52, 56, 59, 64], .9, 28, 1), (2.15, [45, 52, 57, 60, 64, 69], 2.4, 33, 1.2))]; add(x, 0, norm(og), .75); [add(x, a, SL.choir(ms, L, k, 6), .9) for k, (a, ms, L) in enumerate(((0, [57, 60, 64], .5), (.5, [58, 62, 65], .5), (1, [56, 59, 64], 1.0), (2.15, [57, 60, 64, 69], 2.2)))]
    add(x, 0, axe([(0, P('A2'), .4, 1, 'open'), (.5, P('Bb2'), .4, 1, 'open'), (1.0, P('E2'), 1.0, 1, 'open'), (2.15, [45, 52, 57, 60], 2.6, 1, 'open')], d, 'hardcore', 411, takes=4), 1.5); h = []
    for a in (0, .5, 1.0, 2.15): h += [(a, 'kick', 1.1), (a, 'low', 1), (a, 'crash', 1, 1.0 if a < 2 else 2.4), (a, 'rimshot', 1)]
    add(x, 0, drums(h+[(1.4+k*.0625, ['rack', 'mid', 'floor', 'low'][k//3], .6+.035*k) for k in range(12)], d, 412, room=6, t60=1.1), 1.4); return tail(hit_bus(x, 1.45, -11), 1.0)
@cue('sting_conductor', 1, -14, 'sting')
def sting_conductor(i, r):
    """Icy precision: three taps of a baton, then nobody is allowed to be late."""
    q = .25; o = .72; d = 4.0; x = buf(d); [add(x, a, drums([(0, 'stick', 1, .15)], .4, 415, room=6, t60=1.1), 1.0) for a in (0, .2, .4)]; seq = [45, 45, 48, 45, 53, 52, 48, 47]; add(x, 0, axe([(o+k*q, [m, m+7], .09, 1, 'open') for k, m in enumerate(seq)]+[(o+8*q, [44, 52, 59], .1, 1, 'open'), (o+9*q, [45, 52, 57, 60], 1.35, 1, 'open')], d, 'hardcore', 416, takes=4), 1.6)
    s = Strings('black', ns(d), 'cond', feel=0); [s.note(o+k*q, m+24, .1, .9, 'stac', string=1) for k, m in enumerate(seq)]; add(x, 0, amp(s.render(), 'clean', 2, 3), 1.6); og = buf(d); [add(og, o+k*q, SL.pipes([m+12, m+24], .1, None), .8) for k, m in enumerate(seq)]; add(og, o+9*q, SL.pipes([57, 60, 64, 69], 1.3, 33), 1.1); add(x, 0, norm(og), .5)
    add(x, 0, drums([*[(o+k*q, 'snare', .75 if k % 2 else .95) for k in range(8)], *[(o+k*q, 'kick', 1) for k in (0, 4)], (o+8*q, 'rimshot', 1.1), (o+8*q, 'kick', 1), (o+9*q, 'kick', 1.1), (o+9*q, 'low', 1.1), (o+9*q, 'crash', 1.1, 1.5), (o+9*q, 'rimshot', 1)], d, 417, room=4, t60=.9), 1.3); return tail(hit_bus(x, 1.4), .7)
@cue('sting_feedback', 1, -13, 'sting')
def sting_feedback(i, r):
    """Loud, thrilled, and standing too close to the amp."""
    d = 4.0; x = buf(d); add(x, 0, stomp(r), 1.2); add(x, .02, howl(1.5, 76, r, .3, .5, 69)*ramp(1.5, [(0, .3), (1.35, 1), (1.5, .6)]), 1.3); add(x, .02, buzz(r, 1.3, .8)*ramp(1.3, [(0, .2), (1.3, 1)]), .7); add(x, .9, drums([(k*.055, 'snare', .4+.06*k) for k in range(11)], .75, 420), 1.2); a = 1.55; q = 60/184
    add(x, a, axe([(0, P('E2'), q*.9, 1, 'open'), (q, P('G2'), q*.45, 1, 'open'), (1.5*q, P('E2'), q*.45, 1, 'mute'), (2*q, P('Bb2'), q*.9, 1, 'open'), (3*q, P('A2'), q*.9, 1, 'open'), (4*q, P('E2')+[59], 1.5, 1, 'open', {'bend': [(0, 0), (.6, 0), (1.5, -9)]})], d-a, 'saw', 421, takes=4), 1.8); add(x, a, drums([(0, 'kick', 1.1), (0, 'crash', 1.1, .8), (q, 'rimshot', 1), (1.5*q, 'kick', 1), (2*q, 'kick', 1), (2*q, 'china', 1, .6), (3*q, 'rimshot', 1), (3.5*q, 'floor', 1), (4*q, 'kick', 1.1), (4*q, 'crash', 1.1, 1.5), (4*q, 'crash2', 1.1, 1.5), (4*q, 'low', 1), (4*q+.35, 'stack', .9), (4*q+.52, 'floor', .9), (4*q+.6, 'rack', .8), (4*q+.86, 'stack', .7)], d-a, 422, room=5), 1.5)
    add(x, a+4*q, howl(1.5, 83, r, .5, .15, 76)*np.exp(-tv(1.5)*1.2).astype(F), .8); add(x, a+4*q+.35, shards(r, .9, 60, 400, 5000, (.004, .03), .5), 1.2); return tail(hit_bus(x, 1.7), .6)
@cue('sting_encore', 1, -13.5, 'sting')
def sting_encore(i, r):
    """The masked frontman: a slow clap, a crooked bass line, the whole room on its feet."""
    d = 4.3; x = buf(d); [add(x, a, SL.clap_(f'en{k}', 2).mean(1), .8+.1*k) for k, a in enumerate((0, .5, 1.0, 1.5))]; b = Strings('growl', ns(d), 'enc', feel=.002); [b.note(a, m, L, 1, 'open', string=0) for a, m, L in ((0, 33, .45), (.5, 32, .22), (.75, 33, .22), (1.0, 39, .45), (1.5, 38, .22), (1.75, 36, .22), (2.0, 33, 2.8))]; add(x, 0, amp(b.render(), 'bass', 1.3, 2), 2.0); add(x, 0, drums([(0, 'kick', 1), (1, 'kick', 1), (1.5, 'floor', .8), (1.625, 'floor', .85), (1.75, 'low', .9), (1.875, 'low', 1), (2.0, 'kick', 1.1), (2.0, 'crash', 1.1, 2), (2.0, 'crash2', 1, 2), (2.0, 'rimshot', 1), (2.0, 'low', 1)], d, 425, room=5, t60=1), 1.4)
    add(x, 2.0, axe([(0, [33+12, 40+12, 45+12, 48+12], 2.6, 1, 'open')], 2.8, 'hardcore', 426, takes=4), 1.6); add(x, 2.0, axe([(0, [69], .45, 1, 'open'), (.5, [68], .45, 1, 'open'), (1.0, [75], 1.5, 1, 'open', {'vib': .5, 'scoop': 1})], 2.7, 'lead', 427, takes=1), 1.0); add(x, 0, crowd(d, r, 150, 1)*ramp(d, [(0, .08), (1.8, .3), (2.1, 1), (4, .8), (5, .2)]), .32); return tail(hit_bus(x, 1.45), 1.1)


# ------------------------------------------------------------------ cold open, comfort
@cue('cold_wind', 1, -21, 'cold', loop=True)
def cold_wind(i, r):
    """High up, no music yet: air over a wing, a wire singing somewhere below."""
    L = 6.0; N = ns(L); t = np.arange(2*N)/SR; c = lambda a, b: np.tile(cn(r, N, a, b), 2); g1 = 1+.35*np.sin(TAU*t/L+.3)+.22*np.sin(TAU*3*t/L+2); g2 = .5+.4*np.sin(TAU*2*t/L+1)+.2*np.sin(TAU*5*t/L); x = c(60, 380)*g1*.8+c(300, 1500)*g2*.33+c(1500, 6000)*np.clip(g2, 0, 2)**2*.10
    f = 415+38*np.sin(TAU*t/L)+14*np.sin(TAU*3*t/L+1); ph = TAU*np.cumsum(f)/SR; ph += t/L*0; wire = np.sin(ph[N:]+(np.round((ph[-1]-ph[N])/TAU)*TAU-(ph[-1]-ph[N]))*(t[N:]-L)/L)*np.clip(g2[N:]-.55, 0, 1)*.10; y = np.tanh(x*.7).astype(F)[N:]; return (y+wire).astype(F)
@cue('cold_bass', 1, -14.5, 'cold')
def cold_bass(i, r):
    d = 3.8; x = buf(d); s = Strings('growl', ns(d), 'cold', feel=0); s.note(0, 28, d, 1, 'open', string=0); a = amp(s.render(), 'bass', 1.6, 2); add(x, 0, a, 2.4); add(x, 0, np.tanh(sweep(d, 62, 41.2, 14, .003, .9)*1.6), .5); add(x, 0, drums([(0, 'kick', 1.1), (0, 'kickring', 1), (0, 'low', 1)], d, 430, room=8, t60=1.6), 1.2); h = conv(x, reverb_ir('hall', 2.6, 12)).mean(1); return tail(hit_bus(x+norm(h, .3), 1.3, grit=.35), 2.0)
@cue('respawn_drop', 2, -16, 'comfort')
def respawn_drop(i, r):
    d = .95; x = buf(d); k = .22; add(x, 0, whoosh(r, .3, 200, 4500, .7), 1.4); add(x, 0, drums([(0, 'stick', .8), (k/2, 'stick', .9), (k, 'kick', 1.1), (k, 'rimshot', 1), (k, 'crash2', .9, .6)], d, 432+i, room=2), 1.3); m = [40, 45][i]; add(x, k, axe([(0, [m, m+7, m+12], .4, 1, 'open')], .6, 'crunch', 434+i, takes=3), 1.8); return hit_bus(choke(x, k+.42, 22), 1.4)
@cue('again', 2, -16.5, 'comfort')
def again(i, r):
    d = .7; x = buf(d); q = .10; m = [40, 43][i]; add(x, 0, drums([(0, 'stick', 1), (q, 'stick', 1), (2*q, 'kick', 1.1), (2*q, 'rimshot', 1), (2*q, 'open', .9, .3)], d, 436+i, room=0), 1.4); add(x, 0, axe([(0, [m, m+7], .05, 1, 'x'), (q, [m, m+7], .05, 1, 'x'), (2*q, [m, m+7, m+12], .26, 1, 'open')], d, 'crunch', 438+i), 1.9); return hit_bus(choke(x, .47, 12), 1.4)


def creak(r, d, a, b, body=0, jit=.25):
    """Rust: a joint that sticks and slips a to b times a second, each slip ringing the real iron it is bolted to."""
    n = ns(d); x = np.zeros(n); t = 0.0
    while t < d-.01: k = a*(b/a)**(t/d)*(1+.35*math.sin(TAU*1.7*t+body)); x[int(t*SR)] += r.uniform(.35, 1)*(1 if r.random() > .06 else 0); t += (1+r.normal(0, jit)*.5)/k
    ir = metal(VM+'Brake Drum/BrakeDrum%d_%s_v2_rr1_Mid.wav' % ((1, 'Hammer') if body % 2 else (2, 'Hammer3')), -9+3*body, .22)*np.exp(-tv(.22)*24).astype(F); wood = sum(np.sin(TAU*f*tv(.05))*np.exp(-tv(.05)*g) for f, g in ((310+40*body, 90), (690, 120), (1530, 190), (2480, 260))).astype(F)
    y = sig.fftconvolve(x, ir)[:n]*.8+sig.fftconvolve(x, wood)[:n]*.5; return np.tanh(norm(y)*2.2).astype(F)*.7


def scream_(r, d, m):
    """Somebody on the front seat, far away."""
    y = SL.choir([m], d, int(r.integers(99)), 1, 4).mean(1); t = np.arange(len(y))/SR; pos = np.cumsum(2**((3.5*np.sin(np.pi*np.minimum(1, t/d))+.35*np.sin(TAU*8*t)-2)/12)); z = np.zeros(len(y), F); _read(np.ascontiguousarray(y).astype(F), pos, z); return norm(np.tanh(eq(z, ('hp', 400), ('pk', 2200, 7, .8))*6))


# ------------------------------------------------------------------ track hazards: machines, heard coming
@cue('hz_reel', 1, -19, 'hazard')
def hz_reel(i, r):
    d = 1.4; x = buf(d); t = tv(d); [add(x, a, whoosh(r, .30, 160, 2600, .5), .8) for a in (.0, .42, .84)]; [add(x, a+.13, drums([(0, 'stick', .9, .1), (0, 'floor', .6, .3)], .35, 460+k, room=-3), .9) for k, a in enumerate((.0, .42, .84))]
    for k in range(int(d*24)): add(x, k/24, shell(r, 5 if k % 2 else 2), .20+.08*(k % 6 == 0)); add(x, k/24+.012, noise(r, 300, 1500, 7000)*env(300, .0003, .004), .05)      # the ratchet in the hub
    add(x, 0, (noise(r, len(t), 60, 420)*(.7+.3*np.sin(TAU*24*t))).astype(F), .10); return tail(hit_bus(x), .15)
@cue('hz_tonearm', 1, -17.5, 'hazard')
def hz_tonearm(i, r): d = 1.4; x = buf(d); add(x, 0, screech(r, .55, 380, 620, .3)*env(ns(.55), .02, .15), .35); add(x, .25, whoosh(r, .8, 90, 2200, .6), 1.8); add(x, .92, drums([(0, 'kick', 1), (0, 'floor', .9)], .48, 440, room=0), 1.2); add(x, .92, crackle(ns(.45), 'arm', 160, 6)*np.exp(-tv(.45)*7).astype(F), .7); add(x, .92, brake(2, 2, -15, .3), .3); return hit_bus(x, 1.3)
@cue('hz_roller', 1, -17, 'hazard')
def hz_roller(i, r): d = 1.25; x = buf(d); s = creak(r, .55, 38, 95, 2, .12); add(x, 0, eq(s, ('lp', 2600))*env(len(s), .01, .06), .55); t = tv(.75); add(x, 0, (noise(r, len(t), 40, 260)*(t/.55).clip(0, 1)**1.5*np.exp(-np.maximum(0, t-.55)*14)).astype(F), .45); add(x, .55, drums([(0, 'kick', 1.1), (0, 'low', 1.1), (0, 'floor', .8)], .7, 442, room=2), 1.4); add(x, .55, sweep(.4, 140, 44, 12, .001, 7), .6); add(x, .55, rattle(r, .3, 24), .5); return hit_bus(x, 1.4, grit=.4)
@cue('hz_animatronic', 2, -15, 'hazard')
def hz_animatronic(i, r):
    d = 1.5; x = buf(d); add(x, 0, hiss(r, .22, .002, .12, 1200, 9000), 1.2); add(x, .0, creak(r, .3, 60, 140, 1+i), .5); add(x, .02, drums([(0, 'stack', .9), (0, 'kick', 1)], .6, 444+i, room=3), 1.0); v = buf(1.3)
    if i == 0: [add(v, k*.155, ork(['hey_rr%d', 'ey_rr%d', 'oh_rr%d'][k % 3] % (1+k % 3), -6-k*.8, .14)*np.exp(-tv(.14)[:len(ork(['hey_rr%d', 'ey_rr%d', 'oh_rr%d'][k % 3] % (1+k % 3), -6-k*.8, .14))]*9).astype(F), 1) for k in range(7)]      # a laugh on a worn-out tape
    else: [add(v, k*.015, ork(f'argh_rr{1+k%3}', [-9, -4, 1][k], 1.2), [1, .8, .45][k]) for k in range(3)]
    t = np.arange(len(v))/SR; v = v*(.8+.2*np.sin(TAU*31*t)).astype(F); v = np.tanh(eq(norm(v), ('hp', 260), ('lp', 4200), ('pk', 1300, 7, .8), ('pk', 2600, 4, 1))*2.4); add(x, .15, v, .62); add(x, .15, axe([(0, [40, 41], .4, 1, 'open')], .5, 'saw', 446+i), .5); return tail(hit_bus(x+.4*conv(x, reverb_ir('hall', 1.1, 13)).mean(1), 1.4), .3)
@cue('hz_coaster', 1, -15, 'hazard')
def hz_coaster(i, r):
    d = 2.45; t = tv(d); p = np.exp(-((t-1.25)/.5)**2).astype(F); y = rail(r, d, 9)*1.5+noise(r, len(t), 60, 420)*.35+noise(r, len(t), 500, 3500)*.10; add(y, 0, creak(r, d, 60, 110, 1), .25); [add(y, a, scream_(r, L, m), g) for a, L, m, g in ((.45, 1.5, 74, .55), (.7, 1.3, 79, .5), (.85, 1.4, 71, .4), (1.0, 1.2, 81, .4))]
    pos = np.cumsum(1.10-.20/(1+np.exp(-(t-1.25)*7))); z = np.zeros(len(t), F); _read(np.r_[y, y[:14400]].astype(F), pos, z); x = z*(.12+p); add(x, 0, metal(VR+'Ratchet1_Fast_rr1_Mid.wav', -5, d)*ramp(d, [(0, .6), (.6, .3), (1.1, 0)]), .35); return tail(hit_bus(x*1.3, 1.25), .5)
@cue('hz_wheel', 1, -18, 'hazard')
def hz_wheel(i, r): d = 2.15; x = buf(d); add(x, 0, creak(r, 1.0, 16, 58, 0)*env(ns(1.0), .02, .2), .8); add(x, .95, creak(r, 1.2, 62, 20, 1)*env(ns(1.2), .05, .5), .7); add(x, .1, noise(r, ns(2), 40, 160)*env(ns(2), .4, .8), .16); [add(x, a, brake(2, 2, -14, .6), .4) for a in (.02, 1.0)]; return tail(hit_bus(x+.45*conv(x, reverb_ir('hall', 1.6, 14)).mean(1), 1.3), .5)
def water(r, n, wrap=False):
    """Broadband rush with thousands of small gulps in it."""
    z = cn if wrap else noise; y = z(r, n, 160, 2600)*.55+z(r, n, 1200, 7500)*.16+z(r, n, 45, 220)*.5
    for _ in range(int(260*n/SR)):
        L = int(r.uniform(.02, .09)*SR); i = int(r.integers(n)); t = np.arange(L)/SR; f = r.uniform(180, 1300); b = np.sin(TAU*(f*t+f*r.uniform(2, 9)*t*t))*np.exp(-t*r.uniform(30, 90))*np.minimum(1, t/.002)*r.uniform(.2, .9); a = min(L, n-i); y[i:i+a] += b[:a]
        if wrap and a < L: y[:L-a] += b[a:]
    return y.astype(F)
@cue('hz_sluice', 1, -15, 'hazard')
def hz_sluice(i, r): d = 2.0; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, 'low', 1.1), (0, 'stack', .7)], .9, 448, room=6, t60=1), 1.2); add(x, 0, brake(2, 3, -13, .9), .6); add(x, .06, screech(r, .4, 200, 320, .5)*env(ns(.4), .01, .1), .5); add(x, .18, water(r, ns(2.2))*ramp(2.2, [(0, 0), (.22, 1), (.9, .8), (2.2, 0)]), .75); add(x, .2, sweep(1.0, 95, 38, 4, .03, 3), .5); return hit_bus(x, 1.45)
@cue('hz_waterfall', 1, -18.5, 'hazard', loop=True)
def hz_waterfall(i, r): L = 4.0; N = ns(L); t = np.arange(N)/SR; return np.tanh(eq(np.tile(water(r, N, True)*(1+.12*np.sin(TAU*2*t/L)+.09*np.sin(TAU*5*t/L+1)).astype(F), 2), ('ls', 120, 3), ('hs', 5000, -3))*.9)[N:]
@cue('hz_train_horn', 1, -13.5, 'hazard')
def hz_train_horn(i, r):
    """Five air horns, one of them wrong, across the water."""
    d = 2.1; t = tv(d); y = np.zeros(len(t)); a = np.minimum(1, t/.035)*np.minimum(1, np.maximum(0, d-.55-t)/.10)*(1-.97*((t > .50) & (t < .64)))
    for k, m in enumerate((62.0, 65.05, 68.0, 71.1, 74.0)):
        f = hz(m)*(1-.035*np.exp(-t/.05))*(1-.02*np.clip((t-d+.75)/.2, 0, 1)); ph = TAU*np.cumsum(f)/SR+k; y += np.tanh(2.6*np.sin(ph+.6*np.sin(ph)))+.5*np.sin(3*ph)+.35*np.sin(5*ph+.3)
    y = np.tanh(y*.28)*a+noise(r, len(t), 900, 6000)*a*.08; y = eq(y.astype(F), ('hp', 220), ('pk', 620, 4, .8), ('pk', 1500, 5, .8), ('lp', 5500)); return tail(norm(y*.8+.55*conv(y, reverb_ir('hall', 2.2, 15)).mean(1)), .5)
@cue('hz_train', 1, -13.5, 'hazard')
def hz_train(i, r):
    d = 2.8; t = tv(d); p = (.10+.90*np.exp(-(np.maximum(0, 1.0-t)/.42)**2)*np.where(t < 2.0, 1, np.exp(-(t-2.0)*2.2))).astype(F); y = noise(r, len(t), 45, 260)*.36+noise(r, len(t), 220, 1500)*.20+noise(r, len(t), 400, 4200)*.14
    for k in range(int(d*2.9)):                                        # each car: two trucks over the rail joint, ka-chunk ka-chunk
        for o, g in ((0, 1), (.085, .8), (.19, 1), (.275, .8)): add(y, k/2.9+o, anvil(1+k % 2, 2, -14, .2)*np.exp(-tv(.2)*22).astype(F), .45*g); add(y, k/2.9+o, sweep(.16, 170, 62, 26, .0008, 22), 1.4*g); add(y, k/2.9+o, noise(r, 1800, 200, 2600)*env(1800, .0006, .03), .4*g)
    add(y, .8, creak(r, 1.6, 180, 240, 1, .08), .16); pos = np.cumsum(1.06-.13/(1+np.exp(-(t-1.45)*6))); z = np.zeros(len(t), F); _read(np.r_[y, y[:9600]].astype(F), pos, z); return tail(hit_bus(z*p*1.3, 1.4, grit=.3), .7)
@cue('hz_magnet', 1, -16, 'hazard')
def hz_magnet(i, r):
    d = 1.85; t = tv(d); a = np.interp(t, [0, .06, 1.35, 1.40, 2], [0, .5, 1, .15, 0]); pulse = .7+.3*np.sin(TAU*np.cumsum(np.interp(t, [0, 1.4], [5, 15]))/SR); h = sum(np.sin(TAU*60*k*t+k)/k**.35 for k in (1, 2, 3, 4, 5, 6, 8, 10, 14, 18, 25)); x = (np.tanh(h*.22)*a*pulse*.5).astype(F)
    add(x, 0, brake(2, 3, -12, .5), .6); add(x, 0, stomp(r, 1), 1); [add(x, q, brake(1+k % 2, 2, r.uniform(-8, 2), .2), .25+.02*k) for k, q in enumerate(np.linspace(.75, 1.3, 7)+r.normal(0, .02, 7))]; add(x, 1.36, brake(1, 3, -11, .6), 1.0); add(x, 1.36, anvil(2, 3, -12, .5), .4); add(x, 1.36, drums([(0, 'kick', 1.1), (0, 'low', 1), (0, 'stack', 1)], .64, 452, room=3), 1.2); return hit_bus(x, 1.4)
@cue('hz_crusher', 1, -13.5, 'hazard')
def hz_crusher(i, r):
    d = 1.7; x = buf(d); k = .75; add(x, 0, hiss(r, .3, .01, .2, 900, 6000), .7); s = screech(r, k, 130, 90, .5); add(x, 0, s*ramp(k, [(0, .3), (k, 1)]), .7); add(x, 0, engine(r, k, [(0, 1500), (k, 2600)]), .5); add(x, k, drums([(0, 'kick', 1.1), (0, 'kickring', 1), (0, 'low', 1.1), (0, 'floor', 1.1), (0, 'china', .9, .6), (0, 'rimshot', .8)], 1.2, 454, room=6, t60=1), 1.7); add(x, k, np.tanh(sweep(.9, 150, 32, 9, .001, 4)*2.2), .6); add(x, k, brake(1, 3, -12, .8), .6); add(x, k+.02, shards(r, 1.0, 120, 300, 4500, (.004, .03), .5), 2.2); add(x, k+.05, screech(r, .45, 700, 240, .8)*env(ns(.45), .005, .3), .45); return tail(hit_bus(x, 1.6, grit=.3), .4)
@cue('hz_shredder', 1, -16.5, 'hazard', loop=True)
def hz_shredder(i, r):
    L = 2.4; N = ns(L); t = np.arange(2*N)/SR; rev = 5; tooth = 38; saw = lambda k: 2*((k*t/L) % 1)-1; motor = np.tanh((saw(int(55*L))+.7*saw(int(83*L)))*1.5)*.35; e = Strings('green', 2*N, 'shr', feel=0); [e.chord(k*L/30, [40, 41], L/30*.85, 1 if k % 6 == 0 else .75, 'open') for k in range(60)]; g = amp(e.render(), 'saw', 1.2, 3); bite = np.tile(cn(r, N, 700, 5200), 2)*np.clip(np.sin(TAU*tooth*t/L), 0, 1)**2*(.6+.4*np.sin(TAU*rev*t/L)); x = amp((motor*.5).astype(F), 'crunch', 1, 4)*.8+g*1.0+bite*.22; ck = buf(L)
    for _ in range(21): a = float(r.uniform(0, L)); y = brake(1+int(r.integers(2)), 1+int(r.integers(3)), r.uniform(-12, 3), .16)*r.uniform(.1, .4); q = ns(a); m = min(len(y), N-q); ck[q:q+m] += y[:m]; ck[:len(y)-m] += y[m:]
    return seamless(np.tanh(comp((x+np.tile(ck, 2)).astype(F), -18, 3, 10, 120, 4, 3)*1.2), N)
@cue('hz_lightning', 3, -11.5, 'hazard')
def hz_lightning(i, r): d = [2.0, 1.8, 2.2][i]; x = SL.thunder(500+i, d, 1.5).mean(1); add(x, 0, drums([(0, 'kick', 1.1), (0, 'low', 1.1), (0, 'rimshot', 1), (0, 'china', .8, .8)], 1.2, 456+i, room=8, t60=1.2), .9); n = ns(.05); add(x, 0, noise(r, n, 1200, 15000)*np.exp(-np.arange(n)/(.007*SR)).astype(F), .8); return hit_bus(x, 1.6, grit=.3)
@cue('hz_dish', 1, -17.5, 'hazard')
def hz_dish(i, r): d = 1.75; x = buf(d); add(x, 0, creak(r, .8, 22, 75, 2)*env(ns(.8), .01, .25), .7); add(x, .35, whoosh(r, 1.2, 70, 1800, .5, 2), 2.0); add(x, .42, noise(r, ns(.9), 90, 500)*(np.sin(np.pi*tv(.9)/.9)**2).astype(F), .3); add(x, 0, brake(2, 3, -16, .7), .5); add(x, 1.4, brake(2, 2, -14, .4), .4); add(x, 1.4, drums([(0, 'floor', .7)], .45, 462, room=4), .7); return tail(hit_bus(x, 1.3), .25)
@cue('hz_gust', 1, -17.5, 'hazard')
def hz_gust(i, r): d = 1.5; t = tv(d); u = (np.interp(t, [0, .25, .5, .8, 1.1, 1.7], [0, 1, .65, .95, .4, 0])).astype(F); f = np.interp(t, [0, .3, 1.7], [260, 640, 210]); n = noise(r, len(t), 70, 700)*.6; w = eq(noise(r, len(t), 350, 3800), ('pk', 800, 6, .8))*u*.35; wh = np.sin(TAU*np.cumsum(f)/SR+.8*np.interp(t, np.linspace(0, d, 60), r.normal(0, 1, 60)))*u**2*.12; return hit_bus((n*u+w+wh).astype(F)*1.3, 1.3)


# ---- THE HEIST: the jet behind you, its warning, its guns, the siren and a lock that gives
@cue('jet_loop', 1, -16.5, 'heist', loop=True)
def jet_loop(i, r):
    """Two bad turbines a few hertz apart through a blown speaker: roar, whine, and the beat between them."""
    L = 3.2; N = ns(L); t = np.arange(2*N)/SR; k = lambda f: np.round(f*L)/L                      # whole cycles, so it loops
    roar = np.tile(cn(r, N, 50, 420), 2)*.9+np.tile(cn(r, N, 300, 2600), 2)*.35; flut = 1+.22*np.sin(TAU*k(7.2)*t)+.12*np.sin(TAU*k(11.9)*t+1)
    whine = sum(g*np.sin(TAU*k(f)*t+1.5*np.sin(TAU*k(2.2)*t+f)) for f, g in ((1180, .10), (1196, .10), (2360, .05), (2392, .05), (3560, .03))); low = .45*np.tanh(2.2*np.sin(TAU*k(74)*t+.8*np.sin(TAU*k(37)*t)))
    return np.tanh((roar*flut+low+whine)*1.3).astype(F)[N:]
@cue('jet_lock', 1, -16, 'heist')
def jet_lock(i, r):
    """It has you: a dirty alarm that climbs and stutters faster. Move before it stops."""
    d = .95; t = tv(d); f = np.interp(t, [0, .9], [620, 1480]); g = np.convolve((np.sin(TAU*np.cumsum(np.interp(t, [0, .9], [7, 30]))/SR) > -.2).astype(float), np.ones(96)/96, 'same')
    y = np.tanh(3*np.sin(TAU*np.cumsum(f)/SR+.5*np.sin(TAU*np.cumsum(f*1.007)/SR)))*g*np.interp(t, [0, .1, .9, .95], [.4, .7, 1, 0]); return tail(hit_bus(eq(amp((y*.2).astype(F), 'crunch', 1, 4)[:len(t)], ('lp', 5200)), 1.2), .06)
@cue('jet_burst', 2, -13.5, 'heist')
def jet_burst(i, r):
    d = 1.0; x = buf(d); [add(x, k*.06, drums([(0, 'tshot', 1), (0, 'kick', .9), (0, 'rimshot', .8, .12)], .3, 470+7*i+k, room=3, t60=.4), 1.1) for k in range(7)]
    [add(x, k*.06, noise(r, ns(.08), 700, 11000)*np.exp(-tv(.08)*60).astype(F), .6) for k in range(7)]; add(x, .42, rattle(r, .35, 30), .4); return tail(hit_bus(x, 1.6, grit=.5), .3)
@cue('bike_loop', 1, -18.5, 'boss', loop=True)
def bike_loop(i, r):
    """A hoverbike at speed: the V-twin held on one note, a hum under it, and the air it pushes. Whole turns, so it loops."""
    L = 2.4; N = ns(L); t = np.arange(2*N)/SR; k = lambda f: np.round(f*L)/L
    y = engine(r, 2*L, [(0, 60*k(41)), (2*L, 60*k(41))])[:2*N]*.8; pulse = 1+.16*np.sin(TAU*k(3.3)*t)+.08*np.sin(TAU*k(5.4)*t+1)
    hum = .30*np.tanh(2*np.sin(TAU*k(82)*t+.7*np.sin(TAU*k(41)*t)))+.05*np.sin(TAU*k(660)*t+1.2*np.sin(TAU*k(5.4)*t)); air = np.tile(cn(r, N, 260, 2400), 2)*.13
    return seamless(np.tanh((y*pulse+hum+air)*1.15).astype(F), N)
@cue('heist_siren', 1, -20, 'heist', loop=True)
def heist_siren(i, r):
    """A hand-cranked siren over a PA with a hole in it, and a second one a fifth up that is late."""
    L = 2.8; N = ns(L); t = np.arange(2*N)/SR; a = TAU*np.cumsum(480+150*np.sin(TAU*t/L-np.pi/2))/SR; b = TAU*np.cumsum(720+210*np.sin(TAU*t/L-np.pi*.9))/SR
    y = np.tanh(2.4*(np.sin(a)+.5*np.sin(2*a)+.3*np.sin(3*a)))*.32+np.tanh(2*(np.sin(b)+.4*np.sin(2*b)))*.15+np.tile(cn(r, N, 900, 4200), 2)*.04; return np.tanh(eq(y.astype(F), ('hp', 260), ('pk', 1100, 5, .8), ('lp', 4200))*1.4)[N:]
@cue('lock_break', 2, -12.5, 'heist')
def lock_break(i, r):
    d = 1.7; x = buf(d); add(x, 0, drums([(0, 'kick', 1.1), (0, 'low', 1.1), (0, 'rimshot', 1), (.16, 'china', .9, .8)], d, 480+i, room=5, t60=.8), 1.5); add(x, 0, brake(2, 3, -12-2*i, .7), .9); add(x, .02, shell(r, -4+3*i), 1.0); add(x, .05, buzz(r, .3, 1.4), .8)
    add(x, .30, creak(r, .8, 60, 22, 1)*env(ns(.8), .01, .25), .55); m = [40, 43][i]; add(x, 0, axe([(0, [m, m+7, m+12], 1.0, 1, 'open', {'bend': [(0, 4), (.05, 0), (1, -1)]})], 1.2, 'hardcore', 372+i, takes=2), 1.6); return tail(hit_bus(x, 1.6, grit=.4), .5)
