"""Warp Speed 0.2.0 (author playtest b3, item 14): more bass and drums, less guitar, for mixed band recordings.

The author: "I like the bass line from your music, maybe we could go more bass, less guitars. You can go more bass and
drums, less guitars, that would be less obnoxious."

The playlist tracks are finished stereo recordings (no stems), so the rebalance is done by analysis:
  1. Mid/side split. In these mixes the bass, kick and snare sit in the centre; the double-tracked rhythm guitars are
     spread wide, so the side channel is mostly guitar.
  2. Harmonic/percussive separation (median filtering of the STFT magnitude, Fitzgerald 2010, soft Wiener masks):
     drums (transients) go to the percussive part; sustained notes (bass line, guitars) to the harmonic part.
  3. Frequency-dependent gains per part:
       percussive (drums)            +2..+4.5 dB from 45 Hz to 6 kHz  -> kick and snare forward
       harmonic, mid, below 300 Hz   +3.5 dB                            -> the bass line forward
       harmonic, mid, 600 Hz - 6 kHz -3..-6.5 dB                        -> guitar body and fizz back
       harmonic, side, above 200 Hz  a further -2..-4 dB                -> fewer / narrower guitar layers
  4. Resynthesis (overlap-add). The caller re-normalises loudness, so only the balance changes.

Seamless loops: process_loop() wraps the loop end-to-start before the STFT and keeps the middle, so the output is the
same circular signal at its seam (a loop of the result is still seamless).

numpy only (no scipy), deterministic.
"""
from __future__ import annotations

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

SR = 48000
N_FFT = 4096
HOP = 1024
KT = 17   # harmonic median length, frames (~0.36 s)
KF = 17   # percussive median length, bins (~200 Hz)

# (Hz, dB) breakpoints, interpolated in log-frequency
PERC = [(20, 0.0), (45, 2.0), (70, 4.5), (150, 4.0), (300, 2.5), (1000, 2.5), (3000, 3.0), (6000, 2.0), (12000, 0.0), (24000, -1.0)]
HARM_MID = [(20, 0.0), (50, 1.5), (80, 3.5), (300, 3.5), (450, 0.5), (700, -3.0), (1500, -4.5), (3000, -6.5), (6000, -6.0), (24000, -5.0)]
HARM_SIDE_EXTRA = [(20, 0.0), (200, 0.0), (400, -2.0), (800, -4.0), (6000, -4.0), (24000, -3.0)]


def curve(points, f: np.ndarray) -> np.ndarray:
    fx = np.log10(np.array([p[0] for p in points], float))
    gy = np.array([p[1] for p in points], float)
    return 10 ** (np.interp(np.log10(np.maximum(f, 20.0)), fx, gy) / 20)


def stft(x: np.ndarray) -> np.ndarray:
    w = np.hanning(N_FFT + 1)[:-1]
    xp = np.concatenate([np.zeros(N_FFT), x, np.zeros(N_FFT)])
    frames = sliding_window_view(xp, N_FFT)[::HOP]
    return np.fft.rfft(frames * w, axis=1)


def istft(S: np.ndarray, n: int) -> np.ndarray:
    w = np.hanning(N_FFT + 1)[:-1]
    frames = np.fft.irfft(S, N_FFT, axis=1) * w
    out = np.zeros(HOP * (len(frames) - 1) + N_FFT)
    norm = np.zeros_like(out)
    for i, fr in enumerate(frames):
        out[i * HOP:i * HOP + N_FFT] += fr
        norm[i * HOP:i * HOP + N_FFT] += w * w
    out /= np.maximum(norm, 1e-8)
    return out[N_FFT:N_FFT + n]


def median_time(mag: np.ndarray, k: int, chunk: int = 256) -> np.ndarray:
    pad = np.pad(mag, ((k // 2, k // 2), (0, 0)), mode="edge")
    out = np.empty_like(mag)
    for b in range(0, mag.shape[1], chunk):
        out[:, b:b + chunk] = np.median(sliding_window_view(pad[:, b:b + chunk], k, axis=0), axis=-1)
    return out


def median_freq(mag: np.ndarray, k: int, chunk: int = 512) -> np.ndarray:
    pad = np.pad(mag, ((0, 0), (k // 2, k // 2)), mode="edge")
    out = np.empty_like(mag)
    for t in range(0, mag.shape[0], chunk):
        out[t:t + chunk] = np.median(sliding_window_view(pad[t:t + chunk], k, axis=1), axis=-1)
    return out


def split_gains(S: np.ndarray, harm_gain: np.ndarray, perc_gain: np.ndarray) -> np.ndarray:
    mag = np.abs(S)
    H = median_time(mag, KT) ** 2
    P = median_freq(mag, KF) ** 2
    tot = H + P + 1e-20
    return S * (harm_gain[None, :] * H / tot + perc_gain[None, :] * P / tot)


def rebalance(x: np.ndarray) -> np.ndarray:
    """x: (n, 2) float stereo at 48 kHz. Returns the rebalanced stereo signal (same length, not loudness-matched)."""
    f = np.fft.rfftfreq(N_FFT, 1 / SR)
    pg = curve(PERC, f)
    hm = curve(HARM_MID, f)
    hs = hm * curve(HARM_SIDE_EXTRA, f)
    mid = 0.5 * (x[:, 0] + x[:, 1])
    side = 0.5 * (x[:, 0] - x[:, 1])
    m = istft(split_gains(stft(mid), hm, pg), len(mid))
    s = istft(split_gains(stft(side), hs, pg), len(side))
    return np.stack([m + s, m - s], axis=1)


def process_loop(src: np.ndarray, wrap_s: float = 3.0) -> np.ndarray:
    """Rebalance a seamless loop circularly: wrap wrap_s of context on both sides, keep the middle."""
    w = min(int(wrap_s * SR), len(src) // 2)
    padded = np.concatenate([src[-w:], src, src[:w]])
    return rebalance(padded)[w:w + len(src)]


def band_energy_db(x: np.ndarray, bands=((20, 250), (250, 2000), (2000, 16000))) -> list[float]:
    """Energy share per band in dB relative to the total (mono sum, whole signal)."""
    m = x.mean(1) if x.ndim == 2 else x
    s = np.abs(np.fft.rfft(m)) ** 2
    f = np.fft.rfftfreq(len(m), 1 / SR)
    tot = s[(f >= 20) & (f < 16000)].sum()
    return [float(10 * np.log10(s[(f >= lo) & (f < hi)].sum() / tot)) for lo, hi in bands]
