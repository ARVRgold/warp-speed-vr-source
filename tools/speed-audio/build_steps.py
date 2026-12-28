#!/usr/bin/env python3
"""0.5.4: footsteps in rubber soles, original (nothing recorded). A soft heel, a lighter toe, and what the ground adds: grit, planks, a tin roof.
Until 0.5.3 gravel was one dry burst of noise ("I think we've got to change the sound of the footsteps", playtest of Dec 27, 2026).
  build_steps.py <folder> [--measure <other folder>]   48 kHz, mono, 16 bit; the file names stay, two takes more for every ground.
Run with /home/you/miniconda3/envs/speedaudio/bin/python."""
import sys, wave, hashlib, json
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000
def rng(name): return np.random.default_rng(int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], 'little'))
def band(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)
def low(x, hz, order=2): return sosfilt(butter(order, hz, 'low', fs=SR, output='sos'), x)
def high(x, hz, order=2): return sosfilt(butter(order, hz, 'high', fs=SR, output='sos'), x)
def env(n, attack, decay):
    t = np.arange(n) / SR; return np.minimum(1, t / attack) ** 1.5 * np.exp(-np.maximum(0, t - attack) / decay)
def put(out, x, at, gain=1.0):
    i = int(at * SR); n = min(len(x), len(out) - i); out[i:i + n] += gain * x[:n]
def thud(f0, f1, decay, n, r):
    """The weight of the body: a low tone that falls, no click in front."""
    t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / .018); return np.sin(2 * np.pi * np.cumsum(f) / SR + r.uniform(0, .6)) * env(n, .004, decay)
def pat(lo, hi, decay, n, r, attack=.0035): return band(r.standard_normal(n), lo, hi) * env(n, attack, decay)
def ring(modes, decay, n, r):
    t = np.arange(n) / SR; x = np.zeros(n)
    for f, g in modes: x += g * np.sin(2 * np.pi * f * (1 + r.uniform(-.015, .015)) * t + r.uniform(0, 6)) * np.exp(-t / (decay * (600 / f) ** .5))
    return x * np.minimum(1, t / .003)
def grit(n, r, count, spread, lo, hi, size):
    """Small stones that roll under the sole: many tiny soft grains instead of one burst."""
    x = np.zeros(n); at = np.sort(np.abs(r.normal(0, spread, count)))
    for a in at:
        m = int(SR * r.uniform(.4, 1.3) * size); g = r.standard_normal(m) * np.hanning(m) * r.uniform(.25, 1) * np.exp(-a / (spread * 1.6)); f = r.uniform(lo, hi); put(x, band(g, f * .75, min(f * 1.35, 20000)), a + .002)
    return x
def step(kind, take, run):
    r = rng(f'{kind}/{take}/{run}'); n = int(SR * (.20 if run else .24)); x = np.zeros(n); v = r.uniform(.94, 1.06); toe = r.uniform(.052, .066) if run else r.uniform(.078, .098); hard = 1.25 if run else 1.0
    put(x, thud(215 * v, 118 * v, .022 * hard, n, r), 0, .34 * hard); put(x, pat(330 * v, 1350 * v, .017, n, r), .001, 2.3 * hard)      # heel
    put(x, thud(190 * v, 130 * v, .014, n, r), toe, .10); put(x, pat(520 * v, 2100 * v, .014, n, r, .006), toe, 1.0 if run else 1.2)          # toe
    put(x, pat(900, 2600, .030, n, r, .020), toe * .45, .16)                                                                                    # rubber rolls over
    if kind == 'gravel': put(x, grit(n, r, 26 if run else 22, .030, 900, 3400, .006), .002, 2.6); put(x, grit(n, r, 16, .026, 800, 2900, .006), toe, 1.9)
    if kind == 'wood': put(x, ring([(168 * v, 1), (292 * v, .55), (455 * v, .22)], .045, n, r), .001,   .30 * hard); put(x, ring([(205 * v, 1), (350 * v, .4)], .030, n, r), toe, .13)
    if kind == 'metal': put(x, ring([(236 * v, 1), (391 * v, .60), (648 * v, .34), (1010 * v, .12)], .060, n, r), .001, .17 * hard); put(x, ring([(262 * v, 1), (434 * v, .4)], .050, n, r), toe, .08)
    x = low(high(x, 45), 5200 if kind == 'gravel' else 3800); k = int(SR * .03); x[-k:] *= .5 + .5 * np.cos(np.linspace(0, np.pi, k)); return x
def loud(x):
    """Loudness of a short sound as the ear takes it: the strongest 60 ms, A-weighted (small speakers and ears hardly take the lowest tones)."""
    X = np.fft.rfft(x, 1 << 16); f = np.maximum(np.fft.rfftfreq(1 << 16, 1 / SR), 1); a = 12194 ** 2 * f ** 4 / ((f * f + 20.6 ** 2) * np.sqrt((f * f + 107.7 ** 2) * (f * f + 737.9 ** 2)) * (f * f + 12194 ** 2)) * 1.2589
    y = np.fft.irfft(X * a)[:len(x)]; m = int(.06 * SR); c = np.cumsum(np.r_[0, y * y]); return 10 * np.log10(max((c[m:] - c[:-m]).max() / m, 1e-12))
def look(x, sr):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)), 1 << 16)) ** 2; f = np.fft.rfftfreq(1 << 16, 1 / sr); c = np.cumsum(X) / X.sum(); e = np.cumsum(x * x) / (x * x).sum()
    return dict(ms=round(len(x) / sr * 1000), peak=round(float(20 * np.log10(np.abs(x).max())), 1), loud=round(float(loud(x)), 1), centroid=round(float((f * X).sum() / X.sum())), p85=round(float(f[np.searchsorted(c, .85)])), above4k=round(float(X[f > 4000].sum() / X.sum()), 4), crest=round(float(20 * np.log10(np.abs(x).max() / np.sqrt((x * x).mean()))), 1), t90=round(float(np.searchsorted(e, .9) / sr * 1000)))
def read(p):
    with wave.open(str(p)) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; return x.reshape(-1, w.getnchannels()).mean(1), w.getframerate()
NAMES = {'concrete': ('isolated_concrete_step', False, 5), 'concrete_run': ('isolated_concrete_run_step', True, 5), 'gravel': ('gravel_step', False, 5), 'wood': ('wood_step', False, 5), 'metal': ('metal_step', False, 6)}
def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    for key, (name, run, takes) in NAMES.items():
        target = {'metal': -24.0, 'gravel': -23.0}.get(key, -22.0)
        for i in range(takes):
            x = step(key.split('_')[0], i, run); x *= 10 ** ((target + (1.5 if run else 0) - loud(x)) / 20); top = np.abs(x).max()
            if top > .69: x = np.tanh(x / .69 * 1.0) * .69 / np.tanh(top / .69) * min(1, top / .69) if top < 1.2 else x * .69 / top
            with wave.open(str(out / f'{name}_{i:02d}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    if '--measure' in sys.argv: sheet(Path(sys.argv[sys.argv.index('--measure') + 1]), 'before')
    sheet(out, 'now')
def sheet(folder, title):
    print(title); 
    for p in sorted(folder.glob('*step*.wav')): x, sr = read(p); print('  ' + p.stem.ljust(34), look(x, sr))
if __name__ == '__main__': main()
