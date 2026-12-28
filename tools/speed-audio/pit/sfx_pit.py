"""Builds P/Sound. sfx_run.sh sfx_pit.py <foe | group | name> ... [--dry] [--sheet=out.png] [--all]
--dry writes nothing into the game. sounds.json always lists what is really on disk."""
import json, subprocess, time, hashlib, io
from concurrent.futures import ProcessPoolExecutor
from sfx_kit import *
import sfx_kit as KIT
import soundfile as sf
import sfx_pit_world, sfx_pit_f1, sfx_pit_f2, sfx_pit_f3, sfx_pit_extra, sfx_pit_onair, sfx_pit_deep, sfx_pit_space, sfx_pit_tour, sfx_pit_realm, sfx_pit_block, sfx_pit_kit, sfx_pit_home  # noqa: F401  they fill the registry
REP = LANE_S/'report.json'; CEIL = 10**(-2.3/20)


def meta(p, folder=False):
    m = Path(str(p)+'.meta')
    if not m.exists(): m.write_text('fileFormatVersion: 2\nguid: '+hashlib.md5(str(Path(p).relative_to(ROOT)).encode()).hexdigest()+'\n'+('folderAsset: yes\n' if folder else '')+'DefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n')


def finish(x, level, loop):
    """Trim, no rumble, then loud enough but never crushed: at most 5 dB into the ceiling."""
    x = np.asarray(x, np.float64); x = x-(x.mean() if loop else 0); assert np.all(np.isfinite(x)) and np.abs(x).max() > 0
    if loop: X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); x = np.fft.irfft(X/np.sqrt(1+(45/np.maximum(f, .1))**6), len(x))
    else:
        x = sig.sosfilt(sig.butter(2, 42, 'highpass', fs=SR, output='sos'), x); on = int(np.argmax(np.abs(x) > .03*np.max(np.abs(x)))); x = x[max(0, on-20):]; x[:20] *= np.linspace(0, 1, 20)
        e = np.abs(x); last = len(e)-int(np.argmax(e[::-1] > 10**(-54/20)*e.max())); x = x[:min(len(x), last+480)]; k = min(len(x), ns(.012)); x[-k:] *= np.linspace(1, 0, k)**1.5
    x = x/np.abs(x).max(); x0 = x
    for cut in (0, -4, -8, -12, -16):      # a headset cannot play 60 Hz: weight that eats the headroom without being heard is turned into something that is
        if cut: x = eq(x0.astype(F), ('ls', 135, cut)); x = np.asarray(x+.05*abs(cut)/4*eq(np.tanh(eq(x0.astype(F), ('lp', 300))*4).astype(F), ('hp', 200), ('lp', 1800)), np.float64) if not loop else np.asarray(loopeq(x0.astype(F), ('ls', 135, cut)), np.float64); x = x/np.abs(x).max()
        if M.momentary_max(x, SR)-M.momentary_max(M.speaker_weighted(x, SR), SR) < 3: break
    y = x
    for _ in range(9):
        g = 10**((level-loud(y, loop))/20); x = x*g; x = x*min(1, CEIL*1.78/np.abs(x).max()); pk = np.abs(x).max(); y = x if pk <= CEIL else CEIL*np.where(np.abs(x) < .6*CEIL, x/CEIL, np.sign(x)*(.6+.4*np.tanh((np.abs(x)/CEIL-.6)/.4)))
        if abs(level-loud(y, loop)) < .15: break
    return y.astype(F)


def encode(y, f):
    for q in range(4):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libvorbis', '-q:a', '4', '-flags:a', '+bitexact', '-fflags', '+bitexact', str(f)], input=y.astype('<f4').tobytes(), check=True)
        z = sf.read(str(f), dtype='float32')[0]; pk = float(np.abs(z).max())
        if pk <= 10**(-1.55/20): break
        y = y*(10**(-1.75/20)/pk)
    return z


def job(a):
    name, i, dry = a; t = time.time(); f, takes, level, loop, group = CUES[name]; fn = name+(f'_{i+1}' if takes > 1 else '')
    try:
        y = finish(f(i, rng(f'pit {name} {i}')), level, loop); p = OUTP/(fn+'.ogg') if not dry else Path(f'/dev/shm/pit_{os.getpid()}.ogg'); z = encode(y, p); meta(p) if not dry else p.unlink()
        on = np.abs(z) > .1*np.abs(z).max(); mm = M.momentary_max(z.astype(float), SR); r = dict(group=group, seconds=round(len(z)/SR, 3), lufs=round(mm, 1), speaker=round(M.momentary_max(M.speaker_weighted(z.astype(float), SR), SR), 1), peak=round(peakdb(z), 2), onset_ms=round(1000*int(np.argmax(on))/SR, 1), centroid=round(M.spectral_profile(z.astype(float), SR)['centroid_hz']), loop=loop)
        if loop: r['seam'] = round(float(abs(z[0]-z[-1])/np.percentile(abs(np.diff(z)), 95)), 2); r['samples_ok'] = len(z) == len(y)
        return fn, z, r, round(time.time()-t, 2)
    except Exception:
        import traceback; return fn, None, traceback.format_exc()[-600:], 0


def index():
    J = {}
    for n, (f, takes, lv, loop, g) in CUES.items():
        fs = [OUTP/(n+(f'_{i+1}' if takes > 1 else '')+'.ogg') for i in range(takes)]
        if all(p.exists() for p in fs): J[n] = dict(takes=takes, gain=1.0, range=INFO[n]['range'], **({'loop': True} if loop else {}))
    p = OUTP/'sounds.json'; p.write_text('{\n'+',\n'.join(f'{json.dumps(k)}:{json.dumps(v)}' for k, v in J.items())+'\n}\n'); meta(p); return J


def main():
    a = [x for x in sys.argv[1:] if x[:2] != '--']; dry = '--dry' in sys.argv; sheet = next((x.split('=')[1] for x in sys.argv if x.startswith('--sheet=')), None); assert a or '--all' in sys.argv or '--index' in sys.argv
    todo = [(n, i, dry) for n, c in CUES.items() if (not a and '--all' in sys.argv) or n in a or c[4] in a or any(n.startswith(q[:-1]) for q in a if q[-1] == '*') for i in range(c[1])]; OUTP.mkdir(parents=True, exist_ok=True); meta(OUTP.parent, True); meta(OUTP, True)
    rep = json.loads(REP.read_text()) if REP.exists() else {}; got = []; t = time.time()
    with ProcessPoolExecutor(4) as ex:
        for fn, z, r, s in ex.map(job, todo, chunksize=2):
            if z is None: print('FAILED', fn, r, flush=True); continue
            got.append((fn, z)); rep[fn] = r
            if '--v' in sys.argv: print(f'{fn:28s}', ' '.join(f'{k}={v}' for k, v in r.items() if k not in ('group', 'loop')), f'[{s}s]', flush=True)
    if not dry: REP.write_text(json.dumps(rep, indent=0, sort_keys=True)); J = index(); print(len(J), 'names,', len(list(OUTP.glob('*.ogg'))), 'files,', round(sum(f.stat().st_size for f in OUTP.glob('*.ogg'))/1e6, 2), 'MB')
    print(len(got), 'made in', round(time.time()-t), 's; onset > 5 ms:', [k for k, _ in got if rep[k]['onset_ms'] > 5 and not rep[k]['loop']][:60], '; seam > 2:', [k for k, _ in got if rep[k].get('seam', 0) > 2])
    if sheet and got:
        import ear
        for j in range(0, len(got), 40): ear.sheet(got[j:j+40], sheet.replace('.png', f'_{j//40+1}.png') if len(got) > 40 else sheet, cols=8, width=230)
if __name__ == '__main__': main()
