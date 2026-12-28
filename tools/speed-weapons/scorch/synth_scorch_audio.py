#!/usr/bin/env python3
"""0.2.1 SCORCHLINE audio, synthesized from scratch (original): a seamless 2 s beam hum loop and a short cut-off tail.
Writes 48 kHz mono 16-bit WAVs into StreamingAssets/PlayableR23/HandsWeapons/audio (or --out DIR)."""
import argparse, os, wave, numpy as np
SR = 48000
def band_noise(n, lo, hi, rng):
    spec = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    spec *= np.exp(-0.5 * ((np.log(np.maximum(f, 1)) - np.log(np.sqrt(lo * hi))) / (0.5 * np.log(hi / lo))) ** 2)
    x = np.fft.irfft(spec, n); return x / (np.abs(x).max() + 1e-9)   # circular filter: periodic over n
def saw(freq, t, top=4000):
    x = np.zeros_like(t)
    for k in range(1, int(top / freq) + 1): x += np.sin(2 * np.pi * freq * k * t) / k
    return x
def beam_loop(seconds=2.0, seed=21):
    rng = np.random.default_rng(seed); n = int(SR * seconds); t = np.arange(n) / SR
    vib = 0.004 * np.sin(2 * np.pi * 3 * t)                                   # 3 Hz: integer cycles in 2 s
    hum = sum(a * np.sin(2 * np.pi * 72 * h * t * (1 + vib)) for h, a in ((1, 1), (2, .55), (3, .3), (5, .12)))
    buzz = saw(144, t) * (1 + .35 * np.sin(2 * np.pi * 12 * t))                # 12 Hz throb = the tick rate
    sizzle = band_noise(n, 1800, 7000, rng) * (.65 + .35 * np.abs(np.sin(2 * np.pi * 6 * t)))
    crack = np.zeros(n); idx = rng.integers(0, n, 90); crack[idx] = rng.uniform(.4, 1, idx.size) * rng.choice([-1, 1], idx.size)
    k = np.exp(-np.arange(240) / 30.0); crack = np.real(np.fft.ifft(np.fft.fft(crack) * np.fft.fft(np.pad(k, (0, n - k.size)))))
    crack = np.real(np.fft.irfft(np.fft.rfft(crack) * (np.fft.rfftfreq(n, 1 / SR) > 1500), n))
    x = .55 * hum / 2 + .22 * buzz / np.abs(buzz).max() + .2 * sizzle + .5 * crack / (np.abs(crack).max() + 1e-9)
    return x / np.abs(x).max() * 10 ** (-3 / 20)
def beam_tail(seconds=.42, seed=22):
    rng = np.random.default_rng(seed); n = int(SR * seconds); t = np.arange(n) / SR
    f = 40 + 32 * np.exp(-t / .08); ph = 2 * np.pi * np.cumsum(f) / SR
    hum = (np.sin(ph) + .5 * np.sin(2 * ph) + .25 * np.sin(3 * ph)) * np.exp(-t / .12)
    hiss = band_noise(n, 1500, 6000, rng) * np.exp(-t / .05)
    pop = np.sin(2 * np.pi * 180 * t) * np.exp(-t / .015)
    x = .6 * hum + .35 * hiss + .4 * pop; x *= np.minimum(1, t / .002)
    x[-480:] *= np.linspace(1, 0, 480)
    return x / np.abs(x).max() * 10 ** (-4 / 20)
def write(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=os.path.join(here, '../../../Assets/StreamingAssets/PlayableR23/HandsWeapons/audio'))
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    loop = beam_loop(); seam = abs(loop[0] - loop[-1]); write(os.path.join(a.out, 'scorch-beam-0.wav'), loop)
    write(os.path.join(a.out, 'scorch-beam_end-0.wav'), beam_tail())
    print('loop seam jump %.4f (typical step %.4f)' % (seam, np.abs(np.diff(loop)).mean()))
