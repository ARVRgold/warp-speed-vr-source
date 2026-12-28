#!/usr/bin/env python3
"""Warp Speed 0.2.0 NIGHTJAR (xbow): the crossbow's string-release sound, replacing the s85 bolt-cycle placeholder.

A short, deep, dry twang with a wooden knock and no crack:
  * the string: a damped low pluck (fundamental ~92 Hz falling a few hertz as the limbs settle, slightly stretched
    harmonics, upper partials dying first), soft 2 ms attack so it never clicks;
  * the limbs slapping home: a low thump (~58 Hz) under the first 80 ms;
  * the wooden knock of the stock and the bronze latch: a few damped wood modes struck once, 4 ms after release;
  * the bolt leaving: a very quiet low band of air, 40 ms.
Low-passed at 4.5 kHz and kept dry (no room tail): a silent sniper weapon. Original deterministic numpy synthesis,
dedicated CC0; no samples.

Run:  python3 tools/speed-audio/build_v020_xbow_shot.py
Writes Assets/StreamingAssets/PlayableR23/HandsWeapons/xbow-audio-shot-0.wav (48 kHz mono PCM16, about -20 LUFS) and its
.meta; audio.json's xbow shot row is pointed at it separately (by the NIGHTJAR agent, byte-exact).
"""
from __future__ import annotations

import sys
import uuid
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure as M  # noqa: E402
from dsp import write_pcm16_wav  # noqa: E402

SR = 48000
DUR = 0.62
TARGET_LUFS = -20.0
OUT = HERE.parents[1] / 'Assets/StreamingAssets/PlayableR23/HandsWeapons/xbow-audio-shot-0.wav'


def lowpass(x, hz):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / hz) ** 8)
    return np.fft.irfft(X, len(x))


def bandpass(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= np.exp(-.5 * (np.log(np.maximum(f, 1) / np.sqrt(lo * hi)) / (np.log(hi / lo) / 2)) ** 2)
    return np.fft.irfft(X, len(x))


def build(seed=7):
    rng = np.random.default_rng(seed)
    n = int(DUR * SR); t = np.arange(n) / SR
    attack = np.clip(t / .002, 0, 1)
    # the string: a damped pluck with a small pitch fall
    f0 = 92.0 - 6.0 * (1 - np.exp(-t / .05))
    phase = 2 * np.pi * np.cumsum(f0) / SR
    string = np.zeros(n)
    for k in range(1, 14):
        stretch = k * (1 + .0016 * k * k)
        amp = (1.0 / k ** 1.15) * (1.4 if k == 2 else 1.0)
        tau = .20 / (1 + .55 * (k - 1))
        string += amp * np.sin(stretch * phase + rng.uniform(0, 2 * np.pi)) * np.exp(-t / tau)
    string *= attack
    # the limbs slapping home
    thump = np.sin(2 * np.pi * (58.0 * t - 40.0 * t * t)) * np.exp(-t / .045) * np.clip(t / .004, 0, 1)
    # the wooden knock: damped wood modes struck once at 4 ms
    knock = np.zeros(n); t4 = np.clip(t - .004, 0, None); on = (t >= .004)
    for hz, tau, a in ((212.0, .032, 1.0), (447.0, .022, .7), (731.0, .016, .45), (1180.0, .010, .25), (1630.0, .007, .15)):
        knock += a * np.sin(2 * np.pi * hz * t4) * np.exp(-t4 / tau)
    knock *= on * np.clip(t4 / .0015, 0, 1)
    # the bolt leaving: a little low air
    air = bandpass(rng.standard_normal(n), 250.0, 1400.0) * np.exp(-((t - .03) / .02) ** 2)
    air /= np.abs(air).max() + 1e-9
    y = .55 * string / np.abs(string).max() + .45 * thump + .38 * knock / np.abs(knock).max() + .06 * air
    y = lowpass(y, 4500.0)
    y *= np.clip((DUR - t) / .08, 0, 1)  # fade the last 80 ms (the pluck has died by then)
    y = np.tanh(1.3 * y) / np.tanh(1.3)
    gain = 10 ** ((TARGET_LUFS - M.integrated_lufs(y, SR)) / 20)
    y *= gain
    peak = np.abs(y).max()
    if peak > .95: y *= .95 / peak
    return y


def main():
    y = build()
    write_pcm16_wav(OUT, y, SR)
    meta = Path(str(OUT) + '.meta')
    if not meta.exists():
        meta.write_bytes(('fileFormatVersion: 2\r\nguid: %s\r\n' % uuid.uuid5(uuid.NAMESPACE_URL, 'ashfall-speed/handsweapons/' + OUT.name).hex).encode())
    print('%s: %.2f s, %.1f LUFS, peak %.3f' % (OUT, len(y) / SR, M.integrated_lufs(y, SR), np.abs(y).max()))


if __name__ == '__main__':
    main()
