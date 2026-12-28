"""0.3.0 voices. run.sh voices30.py [who|id ...] : writes Voice030/<id>.ogg, lines.json and metas.
Speech: Kokoro-82M v1.0 (Apache-2.0), run locally. Every character is invented: a stock Kokoro voice, its own pitch and pace,
then an original radio, amplifier or helmet built from this band's gear. When each line is meant to play:
  overtake = they pass you, passed = you pass them, hit_you = they hit you, hit_by_you = you hit them."""
import sys, json, hashlib, subprocess
from concurrent.futures import ProcessPoolExecutor
from band30 import *
from band30 import _read
MODELS = Path('/home/you/Documents/lens_design/competition_pitch_xtech_20261030/opus_motion_revision/voice_models'); OUT = SA/'Voice030'; RAW = LANE/'cache/tts'
#            kokoro voice   language  semitones  pace   treatment
CAST = dict(mc=('am_michael', 'en-us', -3.4, .93, 'pa'), conductor=('bf_isabella', 'en-gb', -1.2, .95, 'glass'), feedback=('am_puck', 'en-us', 1.6, 1.14, 'blown'), encore=('bm_george', 'en-gb', -2.4, .92, 'mask'),
            riot=('am_fenrir', 'en-us', -3.0, 1.08, 'bike'), splitlip=('af_nicole', 'en-us', -2.2, 1.0, 'close'), vandal=('af_sky', 'en-us', 1.6, 1.02, 'can'), headliner=('bm_fable', 'en-gb', -1.0, .94, 'many'),
            treble=('bf_alice', 'en-gb', 1.0, 1.04, 'radio'), bass=('am_adam', 'en-us', -5.0, .98, 'radio'), alto=('af_jessica', 'en-us', 2.0, 1.12, 'radio'), tenor=('am_liam', 'en-us', -1.4, .98, 'radio'), reed=('am_echo', 'en-us', 3.8, 1.10, 'radio'))
T = {}
def who(name, **kw):
    for k, v in kw.items():
        for i, t in enumerate(v if isinstance(v, list) else [v]): T[f'{name}_{k}'+(f'_{i+1}' if isinstance(v, list) else '')] = (name, t)
who('mc', arms_out='Arms out.', now='Now.', race='Race?', wave_swarm='Here they come. All of them.', wave_flyers='Look up. They learned to fly.', wave_snipers='Snipers on the roof. Keep moving.', wave_riders='Bikes. Lots of bikes.', wave_mixed='A bit of everything. Good luck.', wave_guest='Special guest tonight. Nobody invited them.',
    set2='Set two. They brought friends.', set3='Set three. Nobody sleeps.', night_won=["The sun is up. You're still here.", 'That was the whole night. Well played.'], night_lost=["Show's over. Sweep up the pieces.", 'Lights out. Same time tomorrow?'], last_minute='One minute left. Make it loud.', volume_up="Turning it up. Don't blame me.",
    tape_loose='The tape is loose!', tape_taken='Somebody has the tape. Get them.', final_lap="Final lap. Everything you've got.", mixtape=['First track. Press play.', 'Next track. Shake it off.', 'Last track. This one counts double.'], champion='We have a champion. Try to look surprised.', tonight="Tonight's show is up. One night only.")
who('conductor', intro='You are late. Try to keep time.', overtake=['Behind me. Where you belong.', 'That corner was a quarter beat slow.', 'Watch closely. This is how it goes.'], passed=['That was not in the score.', 'Enjoy it. It will not last.'], hit_you=['Silence in the back row.', 'A small correction.'], hit_by_you=['How unprofessional.', 'You will pay for this suit.'], warp='Faster. All of you.', win='Perfect. Exactly as written.', lose='Again. From the top.', unlock='Take my baton. Do not drop it.')
who('feedback', intro='Is this thing on? It is now!', overtake=['Coming through, way too fast!', 'Wait, was that a wall?', 'Louder! Louder! Oh, hello!'], passed=['Hey! I was using that road!', 'Good one! Do it again!'], hit_you=['Sorry! Not sorry! Boom!', 'That was my good amp!'], hit_by_you=['Ouch! That was amazing!', 'My ears are ringing! I love it!'], warp='Everything up to eleven!', win='I broke everything and I won!', lose='Best crash of my life!', unlock='Here, take the big amp. Careful!')
who('encore', intro='Good evening. I saved you the last song.', overtake=['Do not wait up for me.', 'The crowd is looking this way now.', 'Close your eyes. It ends sooner.'], passed=['Oh, I like you.', 'Run along. I know the ending.'], hit_you=['Smile. They are watching.', 'Nothing personal. It is only a show.'], hit_by_you=['Careful. The mask is an heirloom.', 'There you are. I was getting bored.'], warp='And now, the real show.', win='They always ask for one more.', lose='Well. Nobody has seen me lose before.', unlock='Keep the jacket. It remembers me.')
who('riot', intro='Ha ha! Fresh paint for my front wheel!', taunt=["Ha ha! Stand still, it's quicker!", 'You run like my old bike!', 'Ha ha! I brake for nobody!', 'Louder engine, bigger grin!'], attack=['Lights on. Here I come!', 'Straight line, baby! Ha ha!'], open=['Whoa, who put that there?', 'Hold on, hold on, she stalled!'], hurt='Ha ha! That tickles! Ouch!', beaten='Ha ha! Keep the bike. Worth it.', win='Ha ha! Sweep that up for me!')
who('splitlip', intro='Quiet. I am counting.', taunt=['I can hear your boots.', 'Too loud. Too slow.', 'You blinked first.', 'Look up. Too late.'], attack=['Hold very still.', 'Right on the beat.'], open=['Good timing.', 'My hands are empty.'], hurt='That one counted.', beaten='Finally. Somebody listened.', win='Hush now. It is over.')
who('vandal', intro='La la la, what a nice clean wall.', taunt=['Red, red, run away from red.', "I'll spell your name wrong.", 'La la la, mind the wet paint.', "You're standing on my sky."], attack=["Don't smudge it!", "Hold still, I'm doing your eyes."], open=["It's still drying. Don't touch it!", 'Not the gold one!'], hurt='Hey! That was my good side!', beaten='Fine. You can sign it too.', win='La la la, all finished. So pretty.')
who('headliner', intro='You came alone. We never do.', taunt=['Every seat is taken tonight.', 'We know all of your songs.', 'Look at us when you fall.', 'One stage. Four shadows. No exit.'], attack=['Lights! Find them!', 'Fall with us!'], open=['Who cut the lights?', 'The stage is moving!'], hurt='You missed a verse!', beaten='Take a bow. Take ours.', win='Thank you. You were a lovely audience.')
who('treble', grudge=['I remember that turn. And your face.', 'You scratched my finish, darling.', 'Front row, darling. Watch and learn.'], challenge='You and me. No backing band.', revenge=["There. Now we're in tune.", 'Flat. Just like your landing.'], respect=['That was almost elegant.', 'Fine. You may carry my case.'])
who('bass', grudge=['You bumped me. I bump back.', 'I felt that. Everybody felt that.', 'Big guy. Long memory.'], challenge='You. Me. Something breaks.', revenge=["Boom! That's how it's done!", 'Low end wins again!'], respect=['You hit hard. I like you.', "There's room for two in here."])
who('alto', grudge=["Ooh, you're on my list now!", "Guess who's right behind you!", 'I put gum on your glider!'], challenge='Race you! I already started!', revenge=['Got you! Did you see your face?', 'Tag! No tag backs!'], respect=['Okay, that was sneaky. Teach me!', "You're no fun. You're great!"])
who('tenor', grudge=['Three races ago. I wrote it down.', 'You again. Good.', 'I kept the dent. To remember.'], challenge='We settle it right here.', revenge=["That's one. I have a list.", "Now we're even. Almost."], respect=["All right. I'm crossing your name out.", "I don't hate you today."])
who('reed', grudge=['Hey! I was drafting there!', 'You broke my best reed!', "I'm right behind you. Always behind you."], challenge='Give me a tow, then lose!', revenge=['Thanks for the wind! Goodbye!', 'Squeak squeak! Coming through!'], respect=['Nice slipstream. Very roomy.', 'Can I follow you home?'])
SAY = {i: x for i, x in dict(riot_intro=['~4', 'Fresh paint for my front wheel!'], riot_taunt_1=['~3', 'Stand still.', "It's quicker."], riot_taunt_3=['~3', 'I brake for nobody!'], riot_attack_2=['Straight line, baby!', '~4'], riot_hurt=['~3', 'That tickles. Ouch.'], riot_beaten=['~4', 'Keep the bike! Worth it.'], riot_win=['~5', 'Sweep that up for me!'], mc_race='Race?', bass_challenge=['You!', 'Me!', 'Something breaks.'], headliner_attack_2='Fall, with us!', feedback_passed_2='Good one. Do it again!').items()}                 # id -> text for the speech model only, where it misreads the written line (found with the Whisper check)
PACE = dict(feedback_passed_2=.9, mc_last_minute=.95, headliner_attack_2=.88, mc_set2=.92, feedback_unlock=.9, mc_wave_flyers=.92, mc_race=.9, bass_challenge=.95, riot_win=.94, riot_taunt_1=.92, riot_hurt=.95, riot_intro=.95, reed_grudge_2=.94)                # id -> pace factor


def speak(k, say, v, lang, sp):
    """One piece from the model, cached. '/...' is phonemes."""
    key = hashlib.sha1(f'{v}{lang}{sp:.4f}{say}'.encode()).hexdigest()[:16]; f = RAW/(key+'.npy')
    if not f.exists(): x, sr = k.create(say.lstrip('/'), voice=v, speed=float(np.clip(sp, .5, 2)), lang=lang, is_phonemes=say[0] == '/'); g = math.gcd(SR, sr); np.save(f, sig.resample_poly(x, SR//g, sr//g).astype(F))
    return np.load(f)


def laugh(k, n, v, lang, sp):
    """Breath, vowel, breath, vowel: one open vowel from the same voice, cut into bursts that fall in pitch and run out of air."""
    a = snip(speak(k, '/ɑːɑːɑː', v, lang, max(.5, sp*.7))); mid = a[len(a)//4:len(a)*3//4]; r = rng(f'laugh{v}{n}'); out = np.zeros(int((.165*n+.12)*SR), F)
    for i in range(n):
        p = 2**((5.5-6.5*i/max(1, n-1)+r.normal(0, .4))/12); L = int((.105 if i < n-1 else .15)*SR); u = np.arange(L)/L; q = np.zeros(L, F); st = int(r.uniform(0, max(1, len(mid)-L*p*1.1-8))); _read(np.ascontiguousarray(mid[st:]), np.cumsum(p*(1.05-.12*u)), q); q = norm(q)*np.minimum(1, u/.12)*np.minimum(1, (1-u)/.45)
        at = int((.03+.165*i*(1+.04*i))*SR); h = eq(r.normal(size=int(.055*SR)).astype(F), ('hp', 600), ('lp', 5000), ('pk', 1300, 6, 1)); h = h/h.std()*.10*np.hanning(len(h)); g = 1-.45*i/n; m = min(len(h), len(out)-at); out[at:at+m] += h[:m]*g; b = at+int(.040*SR); m = min(L, len(out)-b); out[b:b+m] += (q[:m]*g*.8).astype(F)
    return out


def snip(y, head=2000, tail_=2400):
    e = np.convolve(np.abs(y), np.ones(480)/480, 'same'); on = np.nonzero(e > .008*e.max())[0]; return y[max(0, on[0]-head):min(len(y), on[-1]+tail_)]


def raw(k, id):
    """SAY[id] may be a list of pieces joined with short breaths; a laugh is its own piece, so it is not read as a word."""
    name, text = T[id]; v, lang, semi, pace, _ = CAST[name]; r = 2**(semi/12); say = SAY.get(id, text); sp = pace*PACE.get(id, 1)/r; parts = say if isinstance(say, list) else [say]
    x = np.concatenate([np.r_[snip(q := (laugh(k, int(p[1]), v, lang, sp) if p[0] == '~' else speak(k, p, v, lang, sp)))/np.abs(q).max(), np.zeros(int((.07 if i < len(parts)-1 else 0)*SR), F)] for i, p in enumerate(parts)]); n = int((len(x)-8)/r); y = np.zeros(n, F); _read(np.ascontiguousarray(x.astype(F)), np.arange(n)*r, y)      # speed and pitch together: the size of the head changes too
    y = snip(y); y[:240] *= np.linspace(0, 1, 240); y[-1200:] *= np.linspace(1, 0, 1200); return y/np.abs(y).max()*.7


def shifted(y, semi, late=0.0):
    r = 2**(semi/12); g = 2048; h = 512; n = len(y); out = np.zeros(n+g, F); w = np.hanning(g).astype(F)       # overlap-add grains aligned by correlation: pitch moves, length does not
    src = np.r_[y, np.zeros(2*g, F)]; L = int(g*r)+2
    for i in range(0, n, h):
        best, bs = 0, -1e9
        for o in range(-220, 221, 20):
            a = i+o
            if a < 0 or a+L+8 >= len(src): continue
            q = np.interp(np.arange(0, g, 8)*r+a, np.arange(len(src))[a:a+L+8], src[a:a+L+8]); s = float((q*out[i:i+g:8]).sum())
            if s > bs: bs, best = s, o
        a = max(0, i+best); q = np.zeros(g, F)
        if a+L+8 < len(src): _read(src[a:a+L+8].copy(), np.arange(g)*r, q)
        out[i:i+g] += q*w*.5
    y = out[:n]; return np.r_[np.zeros(int(late*SR), F), y][:n]


def sq(r, d, lo, hi, g):
    n = int(d*SR); y = eq(r.normal(size=n).astype(F), ('hp', lo), ('lp', hi)); t = np.arange(n)/SR; return (y/y.std()*np.minimum(1, t/.002)*np.exp(-t/(d/3))*g).astype(F)


def treat(y, kind, name, r):
    """Each stage keeps the 1 to 4 kHz band in front, because that is where words live."""
    pad = lambda a, b=0.0: np.r_[np.zeros(int(a*SR), F), y, np.zeros(int(b*SR), F)]
    mono = lambda z: z.mean(1) if z.ndim == 2 else z
    y = comp(eq(y, ('hp', 90)), -24, 3.5, 4, 90, 6, 6)
    if kind == 'pa':                                               # the announcer: a big old voice on the club PA, close and dry
        y = pad(0, .45); g = eq(eq(r.normal(size=len(y)).astype(F), ('lp', 70)), ('hp', 24)); y = y*(1+.30*g/g.std()).clip(.25, 1.9).astype(F); d = amp(eq(y, ('hp', 120)), 'crunch', .5, 3); z = eq(y, ('pk', 160, 3, .8), ('pk', 380, -3, .9), ('pk', 3000, 6, .7), ('hs', 5500, 4))*1.0+d*.40; z = z+mono(verb(z, 'room', .6, .16, 3)); return np.tanh(z*1.15)
    if kind == 'glass':                                            # the conductor: spotless, narrow, cold
        y = pad(0, .4); z = eq(y, ('hp', 260), ('hp', 200), ('pk', 2600, 5, .8), ('hs', 5000, 2), ('lp', 8500)); z = np.tanh(z*1.1); return z+mono(verb(z, 'plate', 1.1, .16, 4, 400, 8000))
    if kind == 'blown':                                            # FEEDBACK: the mic is inside the amp
        y = pad(.02, .45); d = amp(eq(y, ('hp', 200)), 'hardcore', .5, 5); z = eq(y, ('hp', 250), ('pk', 2600, 6, .8), ('hs', 5000, 3))*1.0+d*.55; n = len(z); t = np.arange(n)/SR; e = follow(np.abs(y), 20, 180); ph = TAU*np.cumsum(2350*(1+.015*np.sin(TAU*4.6*t)))/SR
        tail_ = np.clip((t-(n/SR-.62))/.12, 0, 1)*np.clip((n/SR-t)/.35, 0, 1); return np.tanh((z+np.sin(ph).astype(F)*(.02*e+.055*tail_).astype(F))*1.4)
    if kind == 'mask':                                             # ENCORE: a voice in a small hard mask in a large dark room
        y = pad(0, .8); z = y.copy()
        for ms, g in ((.62, .42), (1.13, .30), (1.71, -.18)): k = int(ms*SR/1000); z[k:] += g*y[:-k]
        z = eq(z, ('hp', 110), ('pk', 210, 3, .9), ('pk', 1250, 3, 1), ('pk', 3200, 4, .8), ('lp', 7500)); z = np.tanh(z*.9)+.16*shifted(z, -12); return z+mono(verb(z, 'hall', 1.7, .22, 6, 250, 6000))
    if kind == 'bike':                                             # RIOT: shouting through a throat mic over the engine
        y = pad(.03, .3); d = amp(eq(y, ('hp', 180)), 'fuzz', .35, 7); z = eq(y, ('hp', 220), ('pk', 2300, 6, .7), ('lp', 6500))*1.0+d*.32; n = len(z); t = np.arange(n)/SR; u = (np.cumsum(46+10*np.sin(TAU*.9*t))/SR) % 1; en = eq((np.exp(-u*8)*np.sin(TAU*3*u)).astype(F), ('hp', 60), ('lp', 700)); return np.r_[sq(r, .05, 400, 3500, .07), np.tanh((z+en*.10*np.minimum(1, (n/SR-t)/.25).astype(F))*1.3), sq(r, .09, 400, 3500, .06)]
    if kind == 'close':                                            # SPLITLIP: lips on the microphone
        y = pad(0, .4); z = eq(y, ('hp', 100), ('pk', 180, 4, .8), ('pk', 3400, 5, .8), ('hs', 7000, 2)); z = comp(z, -28, 5, 2, 70, 6, 9); z = np.tanh(z*1.05); return z+mono(verb(z, 'spring', 2.4, .10, 2, 500, 5000))
    if kind == 'can':                                              # VANDAL: humming inside a respirator
        y = pad(.02, .35); z = y.copy()
        for ms, g in ((.38, .5), (.77, .3)): k = int(ms*SR/1000); z[k:] += g*y[:-k]
        z = np.tanh(eq(z, ('hp', 320), ('pk', 1500, 5, 1.1), ('pk', 3000, 4, .9), ('lp', 6000))*1.5); e = follow(np.abs(y), 30, 120); hs = eq(r.normal(size=len(z)).astype(F), ('hp', 2500), ('lp', 8000)); return z+hs*.012+hs*e*.03
    if kind == 'many':                                             # THE HEADLINER: all of them, not quite together
        y = pad(0, .9); z = y*.95+shifted(y, -7, .012)*.62+shifted(y, 4, .021)*.50+shifted(y, -12, .006)*.40; d = amp(eq(z*.6, ('hp', 160)), 'crunch', .5, 9); z = eq(z, ('hp', 100), ('pk', 2700, 5, .8))*.8+d*.4; return np.tanh(z*1.0)+mono(verb(z, 'hall', 2.0, .28, 8, 220, 6000))
    lo, hi, f0 = dict(treble=(320, 5200, 2700), bass=(180, 3400, 1500), alto=(340, 5000, 2300), tenor=(280, 4000, 1900), reed=(420, 4600, 2100))[name]      # the band: helmet radios, each tuned differently
    y = pad(.02, .10); z = eq(y, ('hp', lo), ('hp', lo), ('lp', hi), ('pk', f0, 5, .9)); z = np.tanh(z*(2.2 if name in ('bass', 'tenor') else 1.7)); z = eq(z, ('hp', lo), ('lp', hi)); z = z+eq(r.normal(size=len(z)).astype(F), ('hp', lo), ('lp', hi))*.010
    return np.r_[sq(r, .045, lo, hi, .10), z, sq(r, .09, lo, hi, .06)]


def finish(z, target):
    z = eq(np.asarray(z, F), ('hp', 70)); pk = db(-1.6)
    for _ in range(6): l = lufs(np.r_[z, np.zeros(SR//4, F)])[0]; z = limit((z*db(target-l)).astype(F), pk, 144, 80)
    z[-480:] *= np.linspace(1, 0, 480); return z


def job(id):
    name = T[id][0]; z = finish(treat(raw(None, id), CAST[name][4], name, rng('voice'+id)), -15.5 if name in ('mc', 'headliner') else -16.0); f = OUT/(id+'.ogg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', '0.3', '-flags:a', '+bitexact', '-fflags', '+bitexact', str(f)], input=z.astype('<f4').tobytes(), check=True); meta(f)
    return id, len(z)/SR, lufs(z)[0], peakdb(z)


def main():
    a = [x for x in sys.argv[1:] if x[0] != '-']; ids = [i for i in T if not a or i in a or T[i][0] in a]; RAW.mkdir(exist_ok=True, parents=True); OUT.mkdir(exist_ok=True); meta(OUT, True)
    for i, (n, t) in T.items(): assert '\u2014' not in t and (2 <= len(t.split()) <= 9 or i in ('mc_now', 'mc_race')), (i, t)
    from kokoro_onnx import Kokoro
    k = Kokoro(str(MODELS/'kokoro-v1.0.onnx'), str(MODELS/'voices-v1.0.bin')); [raw(k, i) for i in ids]; del k
    lj = OUT/'lines.json'; old = {l['id']: l for l in json.loads(lj.read_text())['lines']} if lj.exists() else {}
    with ProcessPoolExecutor(6) as ex:
        for id, s, l, p in ex.map(job, ids): old[id] = dict(id=id, who=T[id][0], text=T[id][1], seconds=round(s, 2)); print(f'{id:26s} {s:5.2f}s {l:6.1f} LUFS pk {p:5.1f}  {T[id][1]}')
    lj.write_text(json.dumps({'lines': [old[i] for i in T if i in old]}, indent=1)+'\n'); meta(lj); print(len(old), 'lines', round(sum(f.stat().st_size for f in OUT.glob('*.ogg'))/1e6, 2), 'MB')
if __name__ == '__main__': main()
