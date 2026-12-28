#!/usr/bin/env python3
# Run with /home/you/miniconda3/envs/house_design/bin/python (numpy + scipy + matplotlib).
"""Warp Speed 0.2.0 (FEEDBACK-b3 item 15, AUDIT A10): original cues for the new consumables.

The ten consumable cue files in Assets/StreamingAssets/PlayableR23/Consumables/Audio were still the Population: One
samples recorded in R23 (duration, peak and RMS match the old provenance exactly; only the WAV container bytes differ).
This script synthesizes new cues from scratch (filtered noise, impulse trains, damped modes; numpy/scipy only, fixed
seeds) under the SAME file names, so audio.json and the playback code are unchanged:

  weapon_swap_ui0992.wav               equip/stow any item   -> cloth-and-tape grab
  isolated_banana_consume_open_00.wav  STITCH ROLL rip       -> gaffer tape ripped off
  consume_drink_00/01.wav              STITCH ROLL bite      -> gauze bite + wet squelch (2 takes)
  isolated_soda_consume_open_00.wav    NERVE JAR twist       -> lid grinding on glass thread, seal pop, glass tink
  isolated_soda_consume_drink_00.wav   NERVE JAR sip         -> three gulps of brine with jar slosh
  shaker_open_00.wav                   WAR PAINT open        -> plastic cap snapped off
  shaker_full0992.wav                  WAR PAINT shake       -> mixing ball rattling in a steel can (3.26 s, paused/resumed)
  isolated_shaker_consume_ready_00.wav WAR PAINT ready       -> last two clacks + struck can ring
  isolated_shaker_consume_drink_00.wav WAR PAINT spray       -> aerosol hiss with valve click and sputter

Each cue is scaled to the old file's RMS (the game's mix was balanced on those), peak capped at -1 dBFS.
48 kHz mono PCM16 like the old files.

  python build_sounds.py            -> work/sounds/*.wav + evidence/sounds_sheet.png + report
  python build_sounds.py --install  -> also back up the old files and copy the new ones into StreamingAssets
"""
import hashlib, json, os, shutil, sys, wave
from datetime import datetime
import numpy as np
from scipy import signal

SR = 48000
GAME = '/home/you/ashfall/speed/Assets/StreamingAssets/PlayableR23/Consumables/Audio'
CAMP = '/home/you/ashfall/campaign/speed/v020/assets'
WORK = os.path.join(CAMP, 'work', 'sounds')
EVID = os.path.join(CAMP, 'evidence')
BACK = os.path.join(CAMP, 'backup', 'audio')


def rng(name):
    return np.random.default_rng(int(hashlib.sha256(name.encode()).hexdigest()[:12], 16))


def t_of(dur):
    return np.arange(int(round(dur * SR))) / SR


def band(x, lo, hi, order=4):
    hi = min(hi, SR / 2 * .95)
    return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, fc, order=4):
    return signal.sosfilt(signal.butter(order, fc, 'lowpass', fs=SR, output='sos'), x)


def hp(x, fc, order=4):
    return signal.sosfilt(signal.butter(order, fc, 'highpass', fs=SR, output='sos'), x)


def reson(x, f, q):
    """Two-pole resonator (peaking band) at f with quality q."""
    b, a = signal.iirpeak(f, q, fs=SR)
    return signal.lfilter(b, a, x)


def env_adsr(n, a, d, s_level, r, hold=None):
    e = np.zeros(n); ia = max(1, int(a * SR)); idd = max(1, int(d * SR)); ir = max(1, int(r * SR))
    ih = n - ia - idd - ir if hold is None else int(hold * SR)
    ih = max(0, ih)
    seg = np.concatenate([np.linspace(0, 1, ia), np.linspace(1, s_level, idd), np.full(ih, s_level), np.linspace(s_level, 0, ir)])
    e[:min(n, len(seg))] = seg[:n]
    return e


def sweep_reson(x, f_curve, q, lo, hi, steps=10):
    """Time-varying resonance without block resets: blend fixed resonators on a log grid by the curve."""
    grid = np.geomspace(lo, hi, steps); lg = np.log(grid); lf = np.log(np.clip(f_curve, lo, hi))
    out = np.zeros(len(x))
    for k, g in enumerate(grid):
        w = np.clip(1 - np.abs(lf - lg[k]) / (lg[1] - lg[0]), 0, 1)
        if w.max() > 0: out += w * reson(x, g, q)
    return out


def modes(n, freqs, decays, amps, r, jitter=.01):
    """Sum of exponentially decaying sines (struck object)."""
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, d, a in zip(freqs, decays, amps):
        f = f * (1 + jitter * r.standard_normal())
        out += a * np.sin(2 * np.pi * f * t + r.uniform(0, 2 * np.pi)) * np.exp(-t / d)
    return out


def place(dst, src, at):
    i = int(at * SR)
    if i >= len(dst):
        return
    m = min(len(src), len(dst) - i)
    dst[i:i + m] += src[:m]


def click(r, dur=.012, lo=1500, hi=9000, decay=.0025):
    n = int(dur * SR); t = np.arange(n) / SR
    return band(r.standard_normal(n), lo, hi, 2) * np.exp(-t / decay)


def fade(x, fin=.002, fout=.02):
    n = len(x); a = min(n // 2, int(fin * SR)); b = min(n // 2, int(fout * SR))
    x = x.copy()
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x


# ---------------------------------------------------------------- cues

def equip(dur=.245):
    r = rng('equip'); n = len(t_of(dur)); x = np.zeros(n)
    # two quick cloth/tape swishes (hand closing on the item) + a soft pat
    for at, ln, lo, hi, g in ((0, .11, 700, 5200, 1.0), (.075, .13, 1100, 7000, .7)):
        m = int(ln * SR); s = band(r.standard_normal(m), lo, hi, 2)
        e = np.sin(np.pi * np.linspace(0, 1, m)) ** 1.6
        place(x, g * s * e * (1 + .6 * band(r.standard_normal(m), 20, 90, 1)), at)
    m = int(.05 * SR); tt = np.arange(m) / SR
    place(x, 1.6 * np.sin(2 * np.pi * 150 * tt) * np.exp(-tt / .012), .012)
    place(x, .8 * click(r, .01, 2500, 8000, .0015), .016)
    return x


def tape_rip(dur=.50):
    """Stick-slip impulse train: the adhesive lets go in micro-ruptures whose rate follows the pull speed."""
    r = rng('tape_rip'); n = len(t_of(dur)); x = np.zeros(n); t = np.arange(n) / SR
    u = np.clip((t - .03) / .37, 0, 1)
    rate = (500 + 1500 * np.sin(np.pi * u ** .7)) * (u > 0) * (u < 1) * (1 + .18 * np.sin(2 * np.pi * 11 * t))
    tim = []; s = .03
    while s < .40:
        rr = max(np.interp(s, t, rate), 200)
        s += (1 / rr) * r.uniform(.8, 1.2); tim.append(s)
        if r.random() < .04: s += r.uniform(.004, .012)          # the tape snags for a moment
    for at in tim:
        rr = np.interp(at, t, rate) / 2000
        place(x, (.45 + .8 * rr) * r.uniform(.6, 1.0) * click(r, .003, 1500, 12000, .0004), at)
    # the backing tearing: a little rip noise under the crackle
    rip = band(r.standard_normal(n), 900, 9000, 2) * (rate / 2000) ** 1.5
    x += .05 * rip
    # body resonance of the gauze roll (hollow-ish thump on release) + first peel crack
    m = int(.06 * SR); tt = np.arange(m) / SR
    place(x, .6 * np.sin(2 * np.pi * 210 * tt) * np.exp(-tt / .015), .028)
    place(x, 1.4 * click(r, .008, 1200, 9000, .0012), .03)
    return reson(x, 3100, 1.2) * .5 + x


def bite(take, dur=.52):
    """Teeth through gauze: muffled crunch grains, a jaw thock and a wet squelch."""
    r = rng('bite%d' % take); n = len(t_of(dur)); x = np.zeros(n)
    m = int(.07 * SR); tt = np.arange(m) / SR
    jaw = np.sin(2 * np.pi * (95 + 15 * take) * tt) * np.exp(-tt / .03)
    place(x, 1.0 * jaw, .015)
    # crunch: dense short grains of low-passed noise for ~120 ms (fibres tearing between teeth)
    s = .02
    while s < .16:
        s += r.exponential(1 / 380)
        g = int(r.uniform(.003, .012) * SR); e = np.exp(-np.arange(g) / SR / r.uniform(.001, .004))
        place(x, r.uniform(.2, .8) * band(r.standard_normal(g), 300, 3200, 2) * e, s)
    # wet squelch: blood soaked gauze pressed (low noise through a moving formant)
    m = int(.28 * SR); tt = np.arange(m) / SR
    sq = band(r.standard_normal(m), 150, 1800, 2)
    f = 420 + 380 * np.sin(np.pi * tt / tt[-1]) * (1 if take == 0 else .8)
    out = sweep_reson(sq, f, 3.0, 300, 900)
    place(x, .9 * out * np.sin(np.pi * tt / tt[-1]) ** 1.5, .17 + .03 * take)
    # chew release: second smaller crunch
    s = .36 + .02 * take
    while s < .44:
        s += r.exponential(1 / 260)
        g = int(r.uniform(.003, .01) * SR); e = np.exp(-np.arange(g) / SR / .002)
        place(x, r.uniform(.15, .5) * band(r.standard_normal(g), 400, 2600, 2) * e, s)
    return lp(x, 5200, 2)


def jar_twist(dur=.59):
    """Steel lid grinding on the glass thread (stick-slip through lid modes), the seal popping, a glass tink."""
    r = rng('jar_twist'); n = len(t_of(dur)); x = np.zeros(n); t = np.arange(n) / SR
    g_end = .34
    rate = 520 * np.clip(t / .04, 0, 1) * np.clip((g_end - t) / .05, 0, 1)
    exc = np.zeros(n); s = 0.0
    while s < g_end:
        rr = np.interp(s, t, rate)
        s += 1 / max(rr, 40) * r.uniform(.6, 1.4)
        i = int(s * SR)
        if i < n: exc[i] += r.uniform(.5, 1.0)
    grit = band(r.standard_normal(n), 1500, 9000, 2) * (rate / 520) * (.5 + .5 * np.abs(band(r.standard_normal(n), 20, 120, 1)) * 6)
    exc += .08 * r.standard_normal(n) * (rate / 520)
    lid = sum(a * reson(exc, f, q) for f, q, a in ((1180, 12, 1.0), (2730, 14, .8), (4310, 16, .55), (6900, 18, .3)))
    x += 1.6 * lid + .5 * grit
    # seal pop at the end of the turn
    m = int(.09 * SR); tt = np.arange(m) / SR
    pop = np.sin(2 * np.pi * (330 - 900 * tt) * tt) * np.exp(-tt / .012) + .5 * band(r.standard_normal(m), 600, 5000, 2) * np.exp(-tt / .02)
    place(x, 1.6 * pop, g_end + .01)
    # air rushing in
    m = int(.12 * SR); tt = np.arange(m) / SR
    place(x, .25 * band(r.standard_normal(m), 2000, 9000, 2) * np.exp(-tt / .04), g_end + .015)
    # glass tink as the lid lifts off the rim
    m = int(.2 * SR)
    place(x, .35 * modes(m, (3210, 5120, 7480), (.06, .04, .025), (1, .6, .35), r), g_end + .1)
    return x


def gulp(r, at, x, size=1.0):
    m = int(.22 * SR); tt = np.arange(m) / SR
    # throat 'glk': noisy excitation through a downward sweeping resonance
    exc = band(r.standard_normal(m), 120, 2500, 2) * np.exp(-tt / .05)
    f = 520 - 300 * tt / tt[-1]
    out = sweep_reson(exc, f, 4.0, 200, 560)
    place(x, 1.2 * size * out, at)
    # swallow thump
    m2 = int(.09 * SR); t2 = np.arange(m2) / SR
    place(x, .9 * size * np.sin(2 * np.pi * 85 * t2) * np.exp(-t2 / .03), at + .1)


def bubble(r, at, x, f0, a):
    m = int(.05 * SR); tt = np.arange(m) / SR
    f = f0 * (1 + 2.2 * tt / .05)       # bubble pitch rises as it reaches the surface
    ph = 2 * np.pi * np.cumsum(f) / SR
    place(x, a * np.sin(ph) * np.exp(-tt / .012), at)


def sip(dur=1.82):
    r = rng('sip'); n = len(t_of(dur)); x = np.zeros(n)
    # jar tipped: brine slosh (low noise swells) + air bubbles glugging back into the jar
    m = n; tt = np.arange(m) / SR
    slosh = lp(r.standard_normal(m), 700, 2) * (.35 + .65 * np.clip(np.sin(2 * np.pi * 1.4 * tt), 0, 1))
    x += .35 * slosh * np.clip(tt / .1, 0, 1) * np.clip((dur - tt) / .25, 0, 1)
    for at in (.12, .68, 1.22):
        gulp(r, at, x, r.uniform(.85, 1.1))
        for k in range(r.integers(4, 8)):
            bubble(r, at + .03 + r.uniform(0, .3), x, r.uniform(280, 700), r.uniform(.15, .4))
    # small lip/glass contact click at the start
    place(x, .3 * click(r, .01, 2000, 8000, .002), .02)
    return x


def cap_pop(dur=.335):
    r = rng('cap_pop'); n = len(t_of(dur)); x = np.zeros(n)
    # thumb pushing the cap: a creak, then the snap off and the cap rattling in the hand
    m = int(.07 * SR); tt = np.arange(m) / SR
    place(x, .2 * band(r.standard_normal(m), 600, 3000, 2) * (tt / tt[-1]) ** 2, .0)
    snap = click(r, .03, 900, 12000, .003)
    snap = snap + .6 * modes(len(snap), (1830, 3120, 5640), (.012, .009, .006), (1, .7, .4), r)
    place(x, 1.8 * snap, .07)
    for at, a in ((.15, .5), (.205, .3), (.24, .18)):
        c = click(r, .02, 1500, 9000, .002) + .4 * modes(int(.02 * SR), (2400, 4100), (.006, .004), (1, .5), r)
        place(x, a * c, at)
    return x


def shake(dur=3.26):
    """Steel ball rattling inside the paint can: each stroke the ball hits the can ends (clack clusters through
    the can's body modes) while the paint sloshes. Paused/resumed by the game, so it is one continuous take."""
    r = rng('shake'); n = len(t_of(dur)); x = np.zeros(n)
    can = ((1920, 40, 1.0), (3380, 45, .85), (5210, 50, .6), (7790, 55, .35))
    exc = np.zeros(n)
    period = 1 / 4.6; s = .02; k = 0
    while s < dur - .05:
        # each half-stroke: main clack + 1-3 bounces
        a = r.uniform(.75, 1.0)
        i = int(s * SR)
        if i < n: exc[i] += a
        b = s
        for j in range(r.integers(1, 4)):
            b += r.uniform(.008, .025)
            ib = int(b * SR)
            if ib < n: exc[ib] += a * r.uniform(.2, .5) / (j + 1)
        k += 1
        s += period / 2 * r.uniform(.9, 1.1)
    body = sum(g * reson(exc, f, q) for f, q, g in can)
    x += .6 * body + .25 * band(exc, 3000, 12000, 2)
    # paint slosh synced to the strokes
    tt = np.arange(n) / SR
    sl = band(r.standard_normal(n), 120, 900, 2) * (.4 + .6 * np.abs(np.sin(np.pi * 4.6 * tt)))
    x += .12 * sl
    return fade(x, .004, .04)


def ready(dur=.67):
    r = rng('ready'); n = len(t_of(dur)); x = np.zeros(n)
    can = ((1920, 40, 1.0), (3380, 45, .85), (5210, 50, .6))
    for at, a in ((.0, .8), (.085, 1.0)):
        e = np.zeros(int(.06 * SR)); e[0] = a
        place(x, .6 * sum(g * reson(e, f, q) for f, q, g in can), at)
    # the can rim rings: charged, ready to spray
    m = n - int(.12 * SR)
    ring = modes(m, (2420, 3960, 6130, 8700), (.28, .2, .14, .08), (1, .65, .4, .2), r, .002)
    place(x, .55 * ring, .12)
    return x


def spray(dur=1.23):
    r = rng('spray'); n = len(t_of(dur)); x = np.zeros(n); tt = np.arange(n) / SR
    hiss = hp(r.standard_normal(n), 2400, 4)
    hiss = hiss + .7 * reson(hiss, 6800, 2.0) + .3 * reson(hiss, 10500, 3.0)
    sput = 1 - .35 * np.clip(band(r.standard_normal(n), 3, 25, 1) * 8, 0, 1)
    e = np.clip(tt / .025, 0, 1) * np.clip((dur - .03 - tt) / .2, 0, 1)
    x += .45 * hiss * sput * e
    # valve click on press and on release
    place(x, 1.0 * click(r, .012, 1500, 9000, .002), .0)
    place(x, .5 * click(r, .012, 1500, 9000, .002), dur - .2)
    # a little low 'pff' of the propellant
    m = int(.1 * SR); t2 = np.arange(m) / SR
    place(x, .3 * band(r.standard_normal(m), 200, 1500, 2) * np.exp(-t2 / .03), .005)
    return x


CUES = [('weapon_swap_ui0992.wav', equip), ('isolated_banana_consume_open_00.wav', tape_rip),
        ('consume_drink_00.wav', lambda: bite(0)), ('consume_drink_01.wav', lambda: bite(1)),
        ('isolated_soda_consume_open_00.wav', jar_twist), ('isolated_soda_consume_drink_00.wav', sip),
        ('shaker_open_00.wav', cap_pop), ('shaker_full0992.wav', shake),
        ('isolated_shaker_consume_ready_00.wav', ready), ('isolated_shaker_consume_drink_00.wav', spray)]


def read_wav(p):
    with wave.open(p) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
        return a, w.getframerate()


def write_wav(p, x):
    q = np.clip(np.round(x * 32767), -32768, 32767).astype('<i2')
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes())


def stats(x):
    return dict(seconds=round(len(x) / SR, 3), peak=round(float(np.abs(x).max()), 4), rms=round(float(np.sqrt((x * x).mean())), 4))


def main():
    install = '--install' in sys.argv
    os.makedirs(WORK, exist_ok=True)
    rows = []
    for name, fn in CUES:
        old, sr = read_wav(os.path.join(GAME, name)) if not os.path.exists(os.path.join(WORK, 'orig', name)) else read_wav(os.path.join(WORK, 'orig', name))
        x = fn()
        x = x - x.mean()
        x = fade(x, .001, .015)
        target = float(np.sqrt((old * old).mean()))
        x *= target / max(1e-9, float(np.sqrt((x * x).mean())))
        for _ in range(6):                             # -1 dBFS cap: soft-clip only the hottest peaks, re-level, repeat
            if np.abs(x).max() <= .89: break
            x = .89 * np.tanh(x / .89)
            x *= target / max(1e-9, float(np.sqrt((x * x).mean())))
        x = np.clip(x, -.89, .89)
        write_wav(os.path.join(WORK, name), x)
        rows.append(dict(file=name, old=stats(old), new=stats(x)))
        print('%-40s old %s  new %s' % (name, stats(old), stats(x)))
    sheet(rows)
    if install:
        stamp = datetime.now().strftime('%Y%m%d_%H%M')
        os.makedirs(BACK, exist_ok=True); os.makedirs(os.path.join(WORK, 'orig'), exist_ok=True)
        for name, _ in CUES:
            src = os.path.join(GAME, name)
            if not os.path.exists(os.path.join(WORK, 'orig', name)):
                shutil.copy2(src, os.path.join(WORK, 'orig', name))
            shutil.copy2(src, os.path.join(BACK, '%s.%s.bak' % (name, stamp)))
            shutil.copy2(os.path.join(WORK, name), src)
            assert open(src, 'rb').read() == open(os.path.join(WORK, name), 'rb').read()
            print('installed', name)
    json.dump(rows, open(os.path.join(WORK, 'report.json'), 'w'), indent=1)


def sheet(rows):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, axs = plt.subplots(len(rows), 2, figsize=(16, 2.1 * len(rows)), facecolor='#121316')
    for i, row in enumerate(rows):
        x, _ = read_wav(os.path.join(WORK, row['file']))
        for j, kind in enumerate(('wave', 'spec')):
            ax = axs[i, j]; ax.set_facecolor('#121316')
            if kind == 'wave':
                ax.plot(np.arange(len(x)) / SR, x, color='#e8e8e8', lw=.5); ax.set_ylim(-1, 1)
                ax.set_title('%s  (old rms %.4f pk %.2f | new rms %.4f pk %.2f)' % (row['file'], row['old']['rms'], row['old']['peak'], row['new']['rms'], row['new']['peak']), color='w', fontsize=10, loc='left')
            else:
                f, tt, S = signal.spectrogram(x, SR, nperseg=1024, noverlap=768)
                ax.pcolormesh(tt, f / 1000, 10 * np.log10(S + 1e-12), cmap='magma', vmin=-110, vmax=-40, shading='auto'); ax.set_ylim(0, 16)
                ax.set_ylabel('kHz', color='w')
            ax.tick_params(colors='#bbbbbb', labelsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(EVID, 'sounds_sheet.png'), dpi=80, facecolor='#121316'); plt.close(fig)


if __name__ == '__main__':
    main()
