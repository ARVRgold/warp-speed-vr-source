#!/usr/bin/env python3
"""SPEED audio build: gritty, spooky punk-rock score, stings, gunshots, SPEED gameplay cues and ambience.

Deterministic: every random source is seeded from a name, so a re-run reproduces every file byte for byte.
Run from anywhere:  python3 tools/speed-audio/build_speed_audio.py [--only music,stings,guns,sfx,ambience]

Score: 168 BPM, D Phrygian.  28 bars * 4 beats * 60/168 s = 40.000 s = 1,920,000 frames at 48 kHz, so the three
stems (exploration / combat / extraction) are exact, phase-locked, seamless loops.  Every voice is rendered into a
circular buffer (note tails wrap to the loop start) and every reverb / filter on a stem is circular, so the seam is
indistinguishable from any other bar line.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import wave
from pathlib import Path
from typing import Callable, Dict, List, Sequence, Tuple

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dsp      # noqa: E402
import measure  # noqa: E402
import synth    # noqa: E402
from synth import TWO_PI, band_shape, resonance  # noqa: E402

ROOT = HERE.parents[1]
SA = ROOT / "Assets" / "StreamingAssets" / "PlayableR23"
SOUNDSCAPE = SA / "Soundscape"
WEAPONS = SA / "HandsWeapons"
SPEED_SFX = SA / "SpeedAudio"
BRANDING_SA = SA / "Branding"
MATCH_START = ROOT / "Assets" / "Ashfall" / "Integration" / "Playable" / "UI" / "Resources" / "R26MatchStart.wav"

REPORT: List[Dict] = []
CLIP_LOG: List[Tuple[str, float, float]] = []   # (gun, overshoot dB of the blast, overshoot dB after 4 ms)


# ================================================================ basics =====================================
def set_sr(sr: int) -> None:
    synth.SR = sr
    dsp.SAMPLE_RATE = sr
    synth._HALL_CACHE.clear()


def SR() -> int:
    return synth.SR


def rng(name: str) -> np.random.Generator:
    return np.random.default_rng(int.from_bytes(hashlib.sha256(("speed:" + name).encode()).digest()[:8], "little"))


def tv(dur_s: float) -> np.ndarray:
    return np.arange(int(round(dur_s * SR()))) / SR()


def dbg(x: float) -> float:
    return 10.0 ** (x / 20.0)


def rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(x)))) + 1e-12


def minphase(mag: np.ndarray, n: int) -> np.ndarray:
    """Minimum-phase spectrum with the given rfft-grid magnitude (homomorphic / folded real cepstrum)."""
    c = np.fft.irfft(np.log(np.maximum(mag, 1e-9)), n)
    w = np.zeros(n)
    w[0] = 1.0
    w[1:(n + 1) // 2] = 2.0
    if n % 2 == 0:
        w[n // 2] = 1.0
    return np.exp(np.fft.rfft(c * w, n))


def ffilt(x: np.ndarray, gain: Callable[[np.ndarray], np.ndarray], circular: bool = False) -> np.ndarray:
    """FFT filter. circular=True: zero-phase over one period of a loop. Otherwise minimum-phase (causal): a
    one-shot never rings before its onset and never starts on a non-zero sample."""
    if x.ndim == 2:
        return np.stack([ffilt(x[:, c], gain, circular) for c in range(x.shape[1])], axis=1)
    if circular:
        n = len(x)
        fr = np.fft.rfftfreq(n, 1.0 / SR())
        return np.fft.irfft(np.fft.rfft(x, n) * gain(fr), n)
    n = synth.good_size(len(x) + 16384)
    fr = np.fft.rfftfreq(n, 1.0 / SR())
    return np.fft.irfft(np.fft.rfft(x, n) * minphase(gain(fr), n), n)[: len(x)]


def bp(lo: float, hi: float, slo: float = 12.0, shi: float = 12.0):
    return lambda f: band_shape(f, lo, hi, slo, shi)


def hp(fc: float, s: float = 12.0):
    return lambda f: band_shape(f, fc, 1e9, s, 0.0001)


def lp(fc: float, s: float = 12.0):
    return lambda f: band_shape(f, 1.0, fc, 0.0001, s)


def pan2(x: np.ndarray, pan: float) -> np.ndarray:
    th = (pan + 1.0) * math.pi / 4.0
    return np.stack([x * math.cos(th), x * math.sin(th)], axis=1)


def place(buf: np.ndarray, s: np.ndarray, at: float, gain: float = 1.0, wrap: bool = True) -> None:
    """Add sample s into buf at sample position at. wrap=True: circular (loop) placement."""
    n = len(buf)
    i0 = int(round(at))
    if wrap:
        i0 %= n
    s = s * gain
    m = len(s)
    if not wrap:
        if i0 >= n:
            return
        if i0 < 0:
            s = s[-i0:]
            i0 = 0
            m = len(s)
        e = min(n, i0 + m)
        buf[i0:e] += s[: e - i0]
        return
    pos = 0
    while pos < m:
        k = min(m - pos, n - i0)
        buf[i0:i0 + k] += s[pos:pos + k]
        pos += k
        i0 = 0


def upsample2(x: np.ndarray) -> np.ndarray:
    n = len(x)
    X = np.fft.rfft(x)
    Y = np.zeros(n + 1, dtype=np.complex128)
    Y[: len(X)] = X
    return np.fft.irfft(Y, 2 * n) * 2.0


def downsample2(y: np.ndarray) -> np.ndarray:
    n = len(y) // 2
    Y = np.fft.rfft(y)
    X = Y[: n // 2 + 1].copy()
    fr = np.fft.rfftfreq(n, 1.0 / SR())
    X *= band_shape(fr, 1.0, 0.45 * SR(), 0.0001, 36)
    return np.fft.irfft(X, n) * 0.5


def circ_limit(x: np.ndarray, ceiling_db: float, look_s: float = 0.002, loop: bool = True) -> np.ndarray:
    """Stereo-linked look-ahead limiter; loop=True wraps its look-ahead around the loop seam."""
    st = x if x.ndim == 2 else x[:, None]
    det = np.max(np.abs(st), axis=1)
    P = int(0.05 * SR())
    if loop:
        ext = np.concatenate([det[-P:], det, det[:P]])
    else:
        ext = np.concatenate([np.zeros(P), det, np.zeros(P)])
    g = synth.limit_gain(ext, ceiling_db, look_s)[P:P + len(det)]
    y = st * g[:, None]
    # residual safety (never more than a hair)
    pk = float(np.max(np.abs(y)))
    if pk > dbg(ceiling_db):
        y *= dbg(ceiling_db) / pk
    return y if x.ndim == 2 else y[:, 0]


def soft_clip_os(x: np.ndarray, c: float) -> np.ndarray:
    """2x-oversampled tanh soft clip with its knee at c: shaves a blast spike the way a mic preamp does, leaving
    everything below about c/3 untouched (<1 %)."""
    pad = synth.good_size(len(x) + 2048) - len(x)
    u = upsample2(np.concatenate([x, np.zeros(pad)]))
    u = c * np.tanh(u / c)
    return downsample2(u)[: len(x)]


def compress(x: np.ndarray, thr_db: float, ratio: float, win_s: float = 0.003, hold_s: float = 0.012) -> np.ndarray:
    """Look-ahead RMS compressor for one-shots: 3 ms RMS detector, gain held and smoothed over hold_s, so it
    rides the gas body smoothly instead of chopping waveforms."""
    from numpy.lib.stride_tricks import sliding_window_view
    w = max(1, int(win_s * SR()))
    env = np.sqrt(np.convolve(x * x, np.ones(w) / w, "same") + 1e-20)
    gr = np.maximum(0.0, 20 * np.log10(env) - thr_db) * (1.0 - 1.0 / ratio)
    g = 10 ** (-gr / 20)
    L = max(1, int(hold_s * SR() / 2))
    pad = np.concatenate([np.ones(L), g, np.ones(L)])
    g = sliding_window_view(pad, 2 * L + 1).min(axis=1)
    k = np.hanning(2 * L + 3)[1:-1]
    k /= k.sum()
    g = np.convolve(np.concatenate([np.ones(L), g, np.ones(L)]), k, "valid")
    return x * np.minimum(g, 1.0)


def lufs(x: np.ndarray, sr: int | None = None) -> float:
    sr = sr or SR()
    if x.ndim == 1:
        return measure.integrated_lufs(x, sr)
    # BS.1770 channel sum (L + R weights 1.0), gated per block on the summed power
    ks = [measure.k_weighted(x[:, c], sr) for c in range(x.shape[1])]
    blk = int(round(0.4 * sr))
    hop = blk // 4
    starts = np.arange(0, max(1, len(ks[0]) - blk + 1), hop)
    ms = np.zeros(len(starts))
    for y in ks:
        sq = np.concatenate([[0.0], np.cumsum(y * y)])
        ms += (sq[starts + blk] - sq[starts]) / blk
    lk = -0.691 + 10 * np.log10(np.maximum(ms, 1e-20))
    g = lk[lk > -70]
    rel = -0.691 + 10 * math.log10(float(np.mean(10 ** ((g + 0.691) / 10)))) - 10
    g2 = g[g > rel]
    return float(-0.691 + 10 * math.log10(float(np.mean(10 ** ((g2 + 0.691) / 10)))))


def master(x: np.ndarray, target_lufs: float, ceiling_db: float = -1.5, loop: bool = False) -> np.ndarray:
    """Gain to target loudness, then a transparent stereo-linked limiter to the ceiling (two passes, as the
    limiter itself lowers loudness a touch)."""
    y = x.copy()
    for _ in range(3):
        y = y * dbg(target_lufs - lufs(y))
        y = circ_limit(y, ceiling_db, loop=loop)
    return y


# ---------------------------------------------------------------- WAV io ------------------------------------
def to_pcm16(x: np.ndarray) -> np.ndarray:
    if not np.all(np.isfinite(x)):
        raise ValueError("non-finite samples")
    return np.round(np.clip(x, -1.0, 32767.0 / 32768.0) * 32768.0).astype("<i2")


def write_wav(path: Path, x: np.ndarray, sr: int, frames: int | None = None, meta: bool = False) -> Dict:
    st = x if x.ndim == 2 else x[:, None]
    if frames is not None:
        if len(st) > frames:
            st = st[:frames]
        elif len(st) < frames:
            st = np.concatenate([st, np.zeros((frames - len(st), st.shape[1]))])
    pcm = to_pcm16(st)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(st.shape[1])
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    if meta and not Path(str(path) + ".meta").exists():
        dsp.write_asset_meta(path)
    f = st.astype(np.float64)
    mono = f.mean(axis=1)
    row = {
        "file": str(path.relative_to(ROOT)), "sr": sr, "ch": st.shape[1], "frames": len(st),
        "peak_dbfs": round(20 * math.log10(max(1e-9, float(np.max(np.abs(f))))), 2),
        "rms_dbfs": round(20 * math.log10(max(1e-9, rms(f))), 2),
        "lufs": round(lufs(f, sr) if st.shape[1] == 2 else measure.integrated_lufs(mono, sr), 2),
    }
    REPORT.append(row)
    print(f"  wrote {row['file']}  {sr} Hz x{row['ch']}  {row['frames']} fr  peak {row['peak_dbfs']} dBFS  "
          f"rms {row['rms_dbfs']}  {row['lufs']} LUFS", flush=True)
    return row


def wav_hashes(path: Path) -> Tuple[str, str, int, int, int, int]:
    """(sha256 of file, sha256 of data-chunk bytes, bytes, channels, rate, frames) exactly as
    R24SourceSoundscape / R24Pcm16Wave compute them."""
    b = path.read_bytes()
    assert b[:4] == b"RIFF" and b[8:12] == b"WAVE"
    end = 8 + int.from_bytes(b[4:8], "little")
    at = 12
    ch = rate = 0
    off = length = -1
    while at + 8 <= end:
        name = b[at:at + 4]
        size = int.from_bytes(b[at + 4:at + 8], "little")
        start = at + 8
        if name == b"fmt ":
            assert int.from_bytes(b[start:start + 2], "little") == 1
            ch = int.from_bytes(b[start + 2:start + 4], "little")
            rate = int.from_bytes(b[start + 4:start + 8], "little")
            assert int.from_bytes(b[start + 14:start + 16], "little") == 16
        elif name == b"data":
            off, length = start, size
        at = start + size + (size & 1)
    return (hashlib.sha256(b).hexdigest(), hashlib.sha256(b[off:off + length]).hexdigest(), len(b), ch, rate,
            length // (ch * 2))


# ================================================================ rooms & spaces =============================
def make_ir(name: str, length_s: float, rt: Sequence[Tuple[float, float]], predelay: float,
            er: Sequence[Tuple[float, float, float]], er_share: float = 0.3, build_s: float = 0.04) -> np.ndarray:
    """A synthesized space: discrete early reflections plus a frequency-dependent decaying tail. Unit energy."""
    r = rng("ir:" + name)
    n = int(length_s * SR())
    lf = np.log([p[0] for p in rt])
    rts = np.array([p[1] for p in rt])

    def mag(tt, ff):
        rtf = np.interp(np.log(np.maximum(ff, 20.0)), lf, rts)
        tail_t = np.maximum(0.0, tt - predelay)
        return (1.0 - np.exp(-tail_t / build_s)) * np.exp(-6.9078 * tail_t / rtf) * (tt > predelay)
    tail = synth.paint_noise(n, mag, r, nfft=1024, hop=128)
    tail /= math.sqrt(float(np.sum(tail ** 2)))
    e = np.zeros(n)
    for ts, g, fc in er:
        for _ in range(3):
            i0 = int((ts + r.uniform(-0.0015, 0.0015)) * SR())
            if i0 >= n - 600:
                continue
            k = np.exp(-np.arange(512) * (TWO_PI * fc / SR()))
            k /= np.sum(k)
            e[i0:i0 + 512] += g * r.uniform(0.45, 1.0) * (1 if r.uniform() > 0.3 else -1) * k * (fc / 3000.0) ** 0.5
    ee = float(np.sum(e ** 2))
    if ee > 0:
        e *= math.sqrt(er_share / ee)
    ir = tail + e
    ir /= math.sqrt(float(np.sum(ir ** 2)))
    f = int(min(0.3, length_s / 4) * SR())
    ir[-f:] *= np.cos(np.linspace(0, math.pi / 2, f)) ** 2
    return ir


CATHEDRAL_RT = [(40, 3.6), (125, 4.4), (250, 4.6), (500, 4.0), (1000, 3.2), (2000, 2.3), (4000, 1.4), (8000, 0.7),
                (16000, 0.35)]
CATHEDRAL_ER = [(0.031, 0.40, 8000), (0.047, 0.35, 7000), (0.066, 0.31, 6000), (0.089, 0.27, 5000),
                (0.117, 0.22, 4200), (0.152, 0.18, 3500), (0.199, 0.14, 2800), (0.262, 0.10, 2200),
                (0.41, 0.07, 1600), (0.63, 0.045, 1200)]
ROOM_RT = [(40, 0.45), (125, 0.55), (500, 0.55), (2000, 0.45), (8000, 0.28), (16000, 0.15)]
ROOM_ER = [(0.006, 0.5, 9000), (0.011, 0.42, 8000), (0.017, 0.35, 7000), (0.024, 0.28, 6000), (0.033, 0.2, 5000)]

_IR_CACHE: Dict[str, np.ndarray] = {}


def space(name: str) -> np.ndarray:
    key = f"{name}@{SR()}"
    if key not in _IR_CACHE:
        if name.startswith("cathedral"):
            _IR_CACHE[key] = make_ir(name, 5.0, CATHEDRAL_RT, 0.028, CATHEDRAL_ER)
        elif name.startswith("room"):
            _IR_CACHE[key] = make_ir(name, 1.2, ROOM_RT, 0.004, ROOM_ER, er_share=0.45, build_s=0.01)
        else:
            raise KeyError(name)
    return _IR_CACHE[key]


def reverb_st(dry: np.ndarray, kind: str, send_db: float, loop: bool, tail_s: float = 0.0) -> np.ndarray:
    """Stereo wet signal (only the wet) for mono or stereo dry input; send_db = wet/dry energy ratio."""
    st = dry if dry.ndim == 2 else np.stack([dry, dry], axis=1)
    irs = [space(kind + "L"), space(kind + "R")]
    outs = []
    for c in range(2):
        x = st[:, c]
        if loop:
            w = synth.circconv(x, irs[c])
        else:
            w = synth.fftconv(np.concatenate([x, np.zeros(int(tail_s * SR()))]), irs[c])[: len(x) + int(tail_s * SR())]
        outs.append(w)
    wet = np.stack(outs, axis=1)
    g = math.sqrt(float(np.sum(st ** 2)) * 10 ** (send_db / 10) / max(1e-20, float(np.sum(wet ** 2))))
    return wet * g


# ================================================================ instruments ===============================
PHRY = [0, 1, 3, 5, 7, 8, 10]          # D Eb F G A Bb C


def mhz(m: float) -> float:
    return 440.0 * 2.0 ** ((m - 69.0) / 12.0)


def phry_midi(deg: int, base: int = 38) -> int:
    o, s = divmod(deg, 7)
    return base + 12 * o + PHRY[s]


def ks_note(f: float, dur: float, r: np.random.Generator, t60: float = 2.0, dark: bool = False,
            bright: float = 0.7, pick: float = 0.17) -> np.ndarray:
    """Karplus-Strong plucked string, vectorized one period-block at a time, then resampled to exact pitch."""
    sr = SR()
    n = int(dur * sr)
    P = sr / f
    taps = (0.25, 0.5, 0.25) if dark else (0.5, 0.5, 0.0)
    extra = taps[1] + 2 * taps[2]
    L = max(4, int(math.floor(P - extra)))
    Pr = L + extra
    m = int(n * Pr / P) + 8
    y = np.zeros(m + 2)                       # two leading zeros = history before the pluck
    exc = r.uniform(-1, 1, L)
    # pick brightness: one-pole-ish smoothing via FFT on the tiny burst
    fr = np.fft.rfftfreq(L, 1.0)
    exc = np.fft.irfft(np.fft.rfft(exc) / np.sqrt(1 + (fr / max(0.02, bright * 0.5)) ** 2), L)
    d = max(1, int(pick * L))
    exc = exc - np.roll(exc, d)
    exc -= exc.mean()
    exc /= max(1e-9, float(np.max(np.abs(exc))))
    g = 0.001 ** (1.0 / max(0.02, t60 * f))
    y[2:2 + L] = exc
    k = 1
    while 2 + k * L < m + 2:
        a = 2 + k * L
        b = min(m + 2, a + L)
        idx = np.arange(a, b)
        y[a:b] = g * (taps[0] * y[idx - L] + taps[1] * y[idx - L - 1] + taps[2] * y[idx - L - 2])
        k += 1
    y = y[2:]
    src = np.arange(n) * (Pr / P)
    out = np.interp(src, np.arange(len(y)), y)
    return out


def release(x: np.ndarray, rel_s: float = 0.012) -> np.ndarray:
    k = min(len(x), int(rel_s * SR()))
    x = x.copy()
    x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    return x


def guitar_di(N: int, events: Sequence[Tuple[float, float, Sequence[float], bool, float]], name: str,
              detune_cents: float = 0.0, timing_ms: float = 0.0, strum_ms: float = 4.5, wrap: bool = True) -> np.ndarray:
    """Clean DI track. events: (start_sample, gate_s, freqs, palm_mute, velocity)."""
    r = rng("gtr:" + name)
    buf = np.zeros(N)
    for (st, gate, freqs, mute, vel) in events:
        jit = r.normal(0.0, timing_ms * 1e-3 * SR()) if timing_ms > 0 else 0.0
        for si, f0 in enumerate(freqs):
            f = f0 * 2.0 ** ((detune_cents + r.normal(0, 1.5)) / 1200.0)
            dur = gate + (0.02 if mute else 0.06)
            note = ks_note(f, dur, r, t60=0.32 if mute else 3.2, dark=mute, bright=0.45 if mute else 0.75,
                           pick=r.uniform(0.12, 0.22))
            tt = np.arange(len(note)) / SR()
            if mute:
                note *= np.exp(-tt / 0.075) * 0.85 + 0.15 * np.exp(-tt / 0.02)
            note = release(note, 0.014 if mute else 0.03)
            place(buf, note, st + jit + si * strum_ms * 1e-3 * SR() * r.uniform(0.8, 1.2),
                  vel * (1.0 if si == 0 else 0.85), wrap=wrap)
    return buf


def tube(x: np.ndarray, gain: float, bias: float) -> np.ndarray:
    """Asymmetric triode-ish stage: different clipping knees for the two half waves; DC from bias removed."""
    return np.tanh(gain * x + bias) - math.tanh(bias)


def amp(x: np.ndarray, drive: float = 1.0, circular: bool = True, tight_hz: float = 110.0, fizz_hz: float = 4800.0,
        presence: float = 0.7, thump: float = 0.6) -> np.ndarray:
    """Multi-stage asymmetric tube fuzz (2x oversampled) into a 4x12-style cab response."""
    x = ffilt(x, lambda f: band_shape(f, tight_hz, 7000, 12, 6) * (1.0 + 1.4 * resonance(f, 850.0, 900.0)), circular)
    x = x / (rms(x) * 4.0)
    if not circular:
        pad = synth.good_size(len(x) + 4096) - len(x)
        x = np.concatenate([x, np.zeros(pad)])
    u = upsample2(x)
    sr2 = 2 * SR()
    fr2 = np.fft.rfftfreq(len(u), 1.0 / sr2)
    y = tube(u, 6.0 * drive, 0.35)
    y = np.fft.irfft(np.fft.rfft(y) * band_shape(fr2, 60.0, 9000.0, 6, 12), len(u))
    y = tube(y / (rms(y) * 3.0), 4.5 * drive, -0.25)
    y = np.fft.irfft(np.fft.rfft(y) * band_shape(fr2, 40.0, 11000.0, 6, 12), len(u))
    y = tube(y / (rms(y) * 2.5), 2.2, 0.12)
    d = downsample2(y)
    if not circular:
        d = d[: len(d) - pad]

    def cab(f):
        return (band_shape(f, 75.0, fizz_hz, 18, 30) * (1.0 + thump * resonance(f, 115.0, 70.0))
                * (1.0 + presence * resonance(f, 2300.0, 1300.0)) * (1.0 - 0.3 * resonance(f, 420.0, 260.0)))
    return ffilt(d, cab, circular)


def saw_note(f: np.ndarray | float, n: int, cutoff: np.ndarray | float, nh: int = 48) -> np.ndarray:
    """Band-limited saw by additive synthesis with a (time-varying) 24 dB/oct low-pass on each harmonic."""
    fa = np.broadcast_to(np.asarray(f, dtype=np.float64), (n,))
    ca = np.broadcast_to(np.asarray(cutoff, dtype=np.float64), (n,))
    ph = TWO_PI * np.cumsum(fa) / SR()
    y = np.zeros(n)
    for k in range(1, nh + 1):
        fk = k * fa
        if float(np.min(fk)) > 0.45 * SR():
            break
        g = 1.0 / np.sqrt(1.0 + (fk / ca) ** 4) * (fk < 0.45 * SR())
        y += g * np.sin(k * ph) / k
    return y


def bass_track(N: int, events: Sequence[Tuple[float, float, float, float]], name: str, drive: float,
               lp_hz: float, wrap: bool = True) -> np.ndarray:
    """Fuzz bass: picked saw with a filter envelope, tube fuzz on the full track, clean sub underneath."""
    r = rng("bass:" + name)
    di = np.zeros(N)
    sub = np.zeros(N)
    for (st, gate, f, vel) in events:
        n = int((gate + 0.03) * SR())
        t = np.arange(n) / SR()
        cut = 300.0 + 2600.0 * np.exp(-t / 0.05) * vel
        env = (1 - np.exp(-t / 0.0015)) * (0.55 + 0.45 * np.exp(-t / 0.09))
        note = release(saw_note(f * 2 ** (r.normal(0, 2) / 1200), n, cut) * env, 0.02)
        s = release(np.sin(TWO_PI * f * t) * env, 0.02)
        place(di, note, st, vel, wrap)
        place(sub, s, st, vel, wrap)
    circular = wrap
    x = di / (rms(di) * 3.0)
    if not circular:
        pad = synth.good_size(len(x) + 4096) - len(x)
        x = np.concatenate([x, np.zeros(pad)])
    u = upsample2(x)
    y = tube(u, 3.0 * drive, 0.3)
    y = tube(y / (rms(y) * 2.5), 2.0 * drive, -0.2)
    d = downsample2(y)
    if not circular:
        d = d[:N]
    d = ffilt(d, lambda f: band_shape(f, 90.0, lp_hz, 12, 18) * (1 + 0.8 * resonance(f, 1100.0, 700.0)), circular)
    d /= rms(d)
    sub = ffilt(sub, lp(160.0, 12), circular)
    sub /= rms(sub)
    return d + 0.9 * sub


# ---------------------------------------------------------------- drums ------------------------------------
def noise_band(n: int, r: np.random.Generator, lo: float, hi: float, slo: float = 12, shi: float = 12) -> np.ndarray:
    x = r.standard_normal(n)
    y = ffilt(x, bp(lo, hi, slo, shi))
    return y / rms(y)


def kick(r: np.random.Generator, tone: float = 1.0, dur: float = 0.55) -> np.ndarray:
    t = tv(dur)
    f = 47.0 * tone + 100.0 * np.exp(-t / 0.026) + 40.0 * np.exp(-t / 0.004)
    ph = TWO_PI * np.cumsum(f) / SR()
    body = (np.sin(ph) + 0.12 * np.sin(2 * ph)) * np.exp(-t / 0.2) * (1 - np.exp(-t / 0.0006))
    click = noise_band(len(t), r, 1800, 9000) * np.exp(-t / 0.0022) * 0.35
    thwack = np.sin(TWO_PI * 1500 * t) * np.exp(-t / 0.005) * 0.18
    y = np.tanh(1.8 * (body + click + thwack)) / math.tanh(1.8)
    return y / np.max(np.abs(y))


def snare(r: np.random.Generator, dur: float = 0.65, tight: float = 1.0) -> np.ndarray:
    t = tv(dur)
    shell = (np.sin(TWO_PI * 188 * t * (1 + 0.04 * np.exp(-t / 0.01))) * np.exp(-t / 0.075)
             + 0.6 * np.sin(TWO_PI * 331 * t) * np.exp(-t / 0.05) + 0.3 * np.sin(TWO_PI * 512 * t) * np.exp(-t / 0.03))
    wires = noise_band(len(t), r, 1700, 9500, 12, 12) * (np.exp(-t / (0.1 * tight)) + 0.25 * np.exp(-t / 0.24))
    crack = noise_band(len(t), r, 700, 12000, 6, 12) * np.exp(-t / 0.003)
    y = 0.9 * shell + 0.75 * wires + 0.8 * crack
    y *= 1 - np.exp(-t / 0.0004)
    y = np.tanh(1.5 * y / np.max(np.abs(y))) / math.tanh(1.5)
    return y / np.max(np.abs(y))


def hat(r: np.random.Generator, open_: bool = False) -> np.ndarray:
    dur = 0.45 if open_ else 0.12
    t = tv(dur)
    metal = np.zeros(len(t))
    for fr in (317.0, 465.0, 563.0, 801.0, 1243.0, 1652.0):
        metal += np.sign(np.sin(TWO_PI * fr * r.uniform(0.98, 1.02) * t + r.uniform(0, TWO_PI)))
    metal = ffilt(metal, bp(6500, 14000, 18, 12))
    metal /= rms(metal)
    nz = noise_band(len(t), r, 7000, 15000, 18, 12)
    tau = 0.16 if open_ else 0.032
    y = (0.55 * metal + 0.8 * nz) * np.exp(-t / tau) * (1 - np.exp(-t / 0.0003))
    return y / np.max(np.abs(y))


def crash(r: np.random.Generator, dur: float = 2.6, china: bool = False) -> np.ndarray:
    t = tv(dur)
    y = np.zeros(len(t))
    for _ in range(110):
        f = math.exp(r.uniform(math.log(380), math.log(13000)))
        tau = r.uniform(0.6, 1.6) * (2200.0 / f) ** 0.35
        y += r.uniform(0.3, 1.0) / math.sqrt(f / 400.0) * np.exp(-t / tau) * np.sin(TWO_PI * f * t + r.uniform(0, TWO_PI))
    y /= rms(y)

    def mag(tt, ff):
        bright = 3500 + 9000 * np.exp(-tt / 0.35)
        return band_shape(ff, 1800, bright, 12, 12) * (np.exp(-tt / 0.9) + 1.5 * np.exp(-tt / 0.06))
    nz = synth.paint_noise(len(t), mag, r)
    nz /= rms(nz)
    y = 0.7 * y + (1.0 if china else 0.75) * nz
    if china:
        y = np.tanh(1.8 * y / np.max(np.abs(y)))
    y *= (1 - np.exp(-t / 0.0007))
    return y / np.max(np.abs(y))


def tom(r: np.random.Generator, f0: float, dur: float = 0.7) -> np.ndarray:
    t = tv(dur)
    f = f0 * (1 + 0.3 * np.exp(-t / 0.018))
    ph = TWO_PI * np.cumsum(f) / SR()
    y = np.sin(ph) * np.exp(-t / 0.3) + 0.35 * np.sin(1.52 * ph) * np.exp(-t / 0.12)
    y += 0.4 * noise_band(len(t), r, 1500, 8000) * np.exp(-t / 0.004)
    y *= 1 - np.exp(-t / 0.0005)
    y = np.tanh(1.4 * y) / math.tanh(1.4)
    return y / np.max(np.abs(y))


def rim(r: np.random.Generator) -> np.ndarray:
    t = tv(0.12)
    y = (np.sin(TWO_PI * 1720 * t) * np.exp(-t / 0.018) + 0.7 * np.sin(TWO_PI * 520 * t) * np.exp(-t / 0.03)
         + 0.5 * np.sin(TWO_PI * 3890 * t) * np.exp(-t / 0.008))
    y += 0.6 * noise_band(len(t), r, 1500, 9000) * np.exp(-t / 0.002)
    y *= 1 - np.exp(-t / 0.0002)
    return y / np.max(np.abs(y))


def stick_click(r: np.random.Generator) -> np.ndarray:
    t = tv(0.09)
    y = np.zeros(len(t))
    for f, a, tau in ((2460, 1.0, 0.022), (3310, 0.7, 0.016), (4880, 0.5, 0.010), (6150, 0.35, 0.007),
                      (1390, 0.35, 0.03)):
        y += a * np.sin(TWO_PI * f * r.uniform(0.99, 1.01) * t) * np.exp(-t / tau)
    y += 0.7 * noise_band(len(t), r, 2000, 12000) * np.exp(-t / 0.0012)
    y *= 1 - np.exp(-t / 0.00015)
    return y / np.max(np.abs(y))


class Kit:
    """One deterministic kit, several round-robin variants of each piece."""

    def __init__(self, name: str):
        r = rng("kit:" + name)
        self.kick = [kick(r) for _ in range(3)]
        self.snare = [snare(r) for _ in range(4)]
        self.hat = [hat(r) for _ in range(4)]
        self.ohat = [hat(r, True) for _ in range(2)]
        self.crash = [crash(r) for _ in range(2)]
        self.china = [crash(r, 2.0, True)]
        self.tom_hi = [tom(r, 196.0) for _ in range(2)]
        self.tom_lo = [tom(r, 98.0, 0.9) for _ in range(2)]
        self.rim = [rim(r) for _ in range(2)]
        self.r = r

    def pick(self, k: str) -> np.ndarray:
        v = getattr(self, k)
        return v[int(self.r.integers(len(v)))]


def drum_track(N: int, hits: Sequence[Tuple[str, float, float, float]], kit: Kit, room_db: float = -9.0,
               loop: bool = True) -> np.ndarray:
    """hits: (piece, sample_pos, velocity, pan). Returns stereo bus with a short room."""
    bus = np.zeros((N, 2))
    r = rng("drumhum:%d" % len(hits))
    for piece, pos, vel, pn in hits:
        s = kit.pick(piece)
        v = vel * dbg(r.normal(0, 0.8))
        p = pos + r.normal(0, 0.0012 * SR())
        st = pan2(s, pn)
        for c in range(2):
            place(bus[:, c], st[:, c], p, v, wrap=loop)
    wet = reverb_st(bus, "room", room_db, loop=loop) if loop else reverb_st(bus, "room", room_db, False)[:N]
    y = bus + wet
    return np.tanh(1.2 * y / max(1e-9, float(np.max(np.abs(y))))) / math.tanh(1.2)


# ---------------------------------------------------------------- organ & theremin ---------------------------
DRAWBARS = [(0.5, 0.45), (1.0, 1.0), (2.0, 0.62), (3.0, 0.32), (4.0, 0.22), (6.0, 0.1), (8.0, 0.06)]


def organ_chord(midis: Sequence[int], dur: float, r: np.random.Generator, attack: float, rel: float,
                ghost: bool = True, cents: float = 8.0) -> np.ndarray:
    """Stereo drawbar organ chord with living partials (slow natural wander), detuned L/R pair, leslie wobble."""
    n = int((dur + rel) * SR())
    t = np.arange(n) / SR()
    out = np.zeros((n, 2))
    lfo = 1.0 + 0.12 * np.sin(TWO_PI * 5.75 * t + r.uniform(0, TWO_PI))
    for m in midis:
        f0 = mhz(m)
        for side, sgn in ((0, -1.0), (1, 1.0)):
            f = f0 * 2.0 ** (sgn * cents / 1200.0)
            v = np.zeros(n)
            for ratio, a in DRAWBARS:
                fk = f * ratio
                if fk > 9000:
                    continue
                if ghost:
                    v += a * synth.living(n, fk, 0.6 + 0.002 * fk, r, coherent=0.86, periodic=False)
                else:
                    v += a * np.sin(TWO_PI * fk * t + r.uniform(0, TWO_PI))
            out[:, side] += v
    env = np.minimum(1.0, t / max(1e-3, attack))
    env = synth.smoothstep(env)
    gate = (t < dur).astype(float)
    k = int(rel * SR())
    rel_env = np.ones(n)
    i0 = int(dur * SR())
    rel_env[i0:i0 + k] = np.cos(np.linspace(0, math.pi / 2, len(rel_env[i0:i0 + k]))) ** 2
    rel_env[i0 + k:] = 0
    env = env * np.maximum(gate, rel_env)
    click = noise_band(n, r, 1500, 7000) * np.exp(-t / 0.004) * 0.08 * (0 if ghost else 1)
    return (out * (env * lfo)[:, None] + click[:, None]) / max(1, len(midis))


def theremin_line(N: int, notes: Sequence[Tuple[float, float, int, float]], name: str, glide_s: float = 0.22,
                  vib_hz: float = 5.6, vib_cents: float = 28.0) -> np.ndarray:
    """Continuous loop-periodic theremin: pitch glides through gaps, the volume hand breathes."""
    r = rng("ther:" + name)
    sr = SR()
    target = np.zeros(N)
    amp_t = np.zeros(N)
    order = sorted(notes)
    for i, (sb, db_, m, a) in enumerate(order):
        a0 = int(sb * N / 28)
        a1 = int((sb + db_) * N / 28)
        nxt = int(order[(i + 1) % len(order)][0] * N / 28)
        if nxt <= a0:
            nxt += N
        idx = np.arange(a0, nxt) % N
        target[idx] = math.log2(mhz(m))
        idx2 = np.arange(a0, a1) % N
        amp_t[idx2] = a
    # circular one-pole glide (run twice for steady state)
    alpha = 1.0 - math.exp(-1.0 / (glide_s * sr))
    # vectorized one-pole via block exponential smoothing in decimated domain (pitch curve is smooth)
    dec = 48
    tdec = target[::dec]
    adec = 1.0 - math.exp(-dec / (glide_s * sr))
    s = tdec[-1]
    sm = np.empty(len(tdec))
    for _ in range(2):
        for i in range(len(tdec)):
            s += adec * (tdec[i] - s)
            sm[i] = s
    lg = np.interp(np.arange(N), np.arange(len(sm)) * dec, sm, period=N)
    sa = amp_t[-1]
    adec_a = 1.0 - math.exp(-dec / (0.12 * sr))
    ad = amp_t[::dec]
    sma = np.empty(len(ad))
    for _ in range(2):
        for i in range(len(ad)):
            sa += adec_a * (ad[i] - sa)
            sma[i] = sa
    av = np.interp(np.arange(N), np.arange(len(sma)) * dec, sma, period=N)
    t = np.arange(N) / sr
    vib = vib_cents * (0.7 + 0.3 * synth.loop_lfo(N, [3, 7], r)) * np.sin(TWO_PI * synth.snap(vib_hz, N) * t)
    f = 2.0 ** lg * 2.0 ** (vib / 1200.0)
    cyc = float(np.sum(f)) / sr
    f *= round(cyc) / cyc                       # whole cycles over the loop -> seamless phase
    ph = TWO_PI * np.cumsum(f) / sr
    y = np.sin(ph) + 0.18 * np.sin(2 * ph + 0.3) + 0.07 * np.sin(3 * ph + 1.1)
    return y * av


# ================================================================ score ======================================
N_LOOP = 1_920_000
BARS = 28
BEAT = N_LOOP / (BARS * 4)                      # 17142.857 samples per beat at 168 BPM
# D Phrygian chord roots (scale degrees) per bar: D D Eb D | Bb C Eb A | D D Eb D | Bb C A A | Bb Bb C C | D D Eb Eb | Bb C Eb A
ROOTS = [0, 0, 1, 0, 5, 6, 1, 4, 0, 0, 1, 0, 5, 6, 4, 4, 5, 5, 6, 6, 0, 0, 1, 1, 5, 6, 1, 4]
# Triads inside D Phrygian (spooky: A is diminished, C is minor)
TRIAD = {0: [62, 65, 69], 1: [63, 67, 70], 2: [65, 69, 72], 3: [67, 70, 74], 4: [57, 60, 63], 5: [58, 62, 65],
         6: [60, 63, 67]}


def at(bar: float, beat: float = 0.0) -> float:
    return (bar * 4 + beat) * BEAT


def power_chord(deg: int, octave_up: int = 0) -> List[float]:
    root = phry_midi(deg, 38) + 12 * octave_up
    return [mhz(root), mhz(root + 7), mhz(root + 12)]


def eighths_gate(n: float = 1.0) -> float:
    return n * BEAT / 2 / SR()


def score_exploration() -> np.ndarray:
    N = N_LOOP
    print("  exploration: fuzz bass ostinato, ghost organ, theremin, heartbeat, grit", flush=True)
    # fuzz bass ostinato D-Eb-F-D-A-Bb-A-G as Phrygian degrees, shifted diatonically by each bar's root
    ost = [0, 1, 2, 0, 4, 5, 4, 3]
    ev = []
    for b, rd in enumerate(ROOTS):
        shift = rd - 7 if rd >= 4 else rd
        for i, d in enumerate(ost):
            vel = 1.0 if i in (0, 4) else 0.78
            ev.append((at(b, i * 0.5), eighths_gate(0.72), mhz(phry_midi(d + shift, 38)), vel))
    bass = bass_track(N, ev, "explore", drive=1.0, lp_hz=1400.0)
    bass_st = pan2(bass, 0.0)

    # ghost organ: one chord per bar, slow swell, very wide, deep in the cathedral
    r = rng("organ:explore")
    org = np.zeros((N, 2))
    for b, rd in enumerate(ROOTS):
        ch = TRIAD[rd]
        voicing = [ch[0] - 12, ch[1], ch[2]]
        seg = organ_chord(voicing, 4 * BEAT / SR() * 0.98, r, attack=0.45, rel=0.6, ghost=True, cents=9.0)
        for c in range(2):
            place(org[:, c], seg[:, c], at(b), 1.0)
    org = ffilt(org, bp(110, 5200, 12, 12), True)
    org /= rms(org)

    # theremin: (bar, dur_bars, midi, amp)
    mel = [(0.0, 1.75, 69, 1.0), (2.0, 1.75, 70, 0.9), (4.0, 0.9, 74, 0.95), (5.0, 0.9, 72, 0.85), (6.0, 0.95, 70, 0.85),
           (7.0, 0.9, 69, 0.8), (8.0, 1.75, 69, 0.95), (10.0, 1.75, 75, 1.0), (12.0, 0.95, 74, 0.9),
           (13.0, 0.9, 72, 0.85), (14.0, 1.9, 69, 0.9), (16.0, 1.9, 74, 0.95), (18.0, 1.9, 79, 1.0),
           (20.0, 1.75, 77, 0.95), (22.0, 1.9, 75, 0.95), (24.0, 0.95, 74, 0.9), (25.0, 0.95, 72, 0.85),
           (26.0, 0.95, 70, 0.85), (27.0, 0.95, 69, 0.8)]
    ther = theremin_line(N, mel, "explore")
    ther /= rms(ther)
    ther_st = pan2(ther, 0.12)

    # heartbeat: floor-tom lub-dub on 1 and the 'and' of 1, rimshot on 3 every other bar
    kit = Kit("explore")
    hits = []
    for b in range(BARS):
        hits.append(("tom_lo", at(b, 0), 1.0, -0.1))
        hits.append(("tom_lo", at(b, 0.5), 0.62, -0.1))
        if b % 2 == 1:
            hits.append(("rim", at(b, 2), 0.55, 0.25))
        if b % 4 == 3:
            hits.append(("rim", at(b, 3.5), 0.35, 0.3))
    drums = drum_track(N, hits, kit, room_db=-6.0)

    # grit: vinyl crackle, tape hiss, haunted wind with a whistle
    r = rng("grit:explore")
    grit = np.zeros((N, 2))
    for c in range(2):
        times = synth.poisson_times(r, 0.0, N / SR(), lambda tm: 9.0, 9.0)
        for tm in times:
            m = int(r.integers(8, 60))
            k = r.standard_normal(m) * np.exp(-np.arange(m) / (m / 4)) * r.uniform(0.2, 1.0) * (r.uniform() ** 2)
            place(grit[:, c], k, tm * SR(), 1.0)
        grit[:, c] = ffilt(grit[:, c], bp(900, 9000, 12, 12), True)
    grit /= rms(grit)
    hiss = np.stack([dsp.periodic_filtered_noise(N / SR(), r, 2500, 11000, -3.0) for _ in range(2)], axis=1)
    hiss = hiss[:N] / rms(hiss[:N])

    def wind_mag(tt, ff):
        return band_shape(ff, 140, 1400, 12, 12) * (1 + 3 * resonance(ff, 740, 40) + 2 * resonance(ff, 1110, 60))
    wind = np.stack([synth.paint_noise(N, wind_mag, r, nfft=4096, hop=1024, circular=True) for _ in range(2)], axis=1)
    swell = 0.55 + 0.45 * synth.loop_lfo(N, [1, 3, 5], r)
    wind = wind * swell[:, None]
    wind /= rms(wind)

    mix = (dbg(-1.0) * bass_st + dbg(-7.0) * org + dbg(-4.5) * ther_st + dbg(-6.0) * drums / rms(drums)
           + dbg(-30.0) * grit + dbg(-38.0) * hiss + dbg(-20.0) * wind)
    wet = reverb_st(dbg(-7.0) * org + dbg(-4.5) * ther_st, "cathedral", -1.0, loop=True)
    wet += reverb_st(bass_st * dbg(-1.0), "cathedral", -16.0, loop=True)
    mix = mix + wet
    mix = ffilt(mix, hp(28.0, 18), True)
    return master(mix, -21.0, -1.5, loop=True)


def combat_hits() -> List[Tuple[str, float, float, float]]:
    hits = []
    for b in range(BARS):
        crash_bar = b in (0, 8, 16, 24)
        if crash_bar:
            hits.append(("crash", at(b, 0), 0.95, -0.45))
        for e in range(8):
            if not (crash_bar and e == 0):
                hits.append(("hat", at(b, e * 0.5), 0.62 if e % 2 == 0 else 0.42, 0.35))
        for k in (0, 1.5, 2, 3.5 if b % 2 else 2.75):
            hits.append(("kick", at(b, k), 1.0 if k in (0, 2) else 0.82, 0.0))
        fill = b in (7, 15, 23)
        big_fill = b == 27
        hits.append(("snare", at(b, 1), 1.0, 0.05))
        if not (fill or big_fill):
            hits.append(("snare", at(b, 3), 1.0, 0.05))
        if b % 4 == 1:
            hits.append(("ohat", at(b, 3.5), 0.55, 0.35))
        if fill:
            for i, s in enumerate((3.0, 3.25, 3.5, 3.75)):
                hits.append(("snare" if i < 2 else "tom_hi", at(b, s), 0.75 + 0.07 * i, 0.05 if i < 2 else -0.25))
        if big_fill:
            seq = ["snare", "snare", "tom_hi", "tom_hi", "snare", "snare", "tom_lo", "tom_lo"]
            for i, s in enumerate(np.arange(2.0, 4.0, 0.25)):
                pc = seq[i]
                hits.append((pc, at(b, s), 0.7 + 0.04 * i, {"snare": 0.05, "tom_hi": -0.25, "tom_lo": 0.3}[pc]))
    return hits


def score_combat() -> np.ndarray:
    N = N_LOOP
    print("  combat: double-tracked fuzz guitars, punk kit, 8th-note fuzz bass, octave riff, organ stabs", flush=True)
    # rhythm guitars
    ev = []
    for b, rd in enumerate(ROOTS):
        pc = power_chord(rd)
        if 16 <= b < 24:
            pat = "O..O..O."                       # syncopated ringing chords under the octave riff
        elif b >= 24:
            pat = "oooooooo"
        elif b in (7, 15):
            pat = "ommoomoo"
        else:
            pat = "ommmomom"
        i = 0
        while i < 8:
            ch = pat[i]
            if ch == ".":
                i += 1
                continue
            if ch == "O":
                j = i + 1
                while j < 8 and pat[j] == ".":
                    j += 1
                ev.append((at(b, i * 0.5), eighths_gate(j - i) * 0.97, pc, False, 1.0))
                i = j
                continue
            ev.append((at(b, i * 0.5), eighths_gate(0.9), pc, ch == "m", 0.95 if ch == "o" else 0.8))
            i += 1
    gl = amp(guitar_di(N, ev, "combatL", detune_cents=-4.0, timing_ms=3.0), drive=1.0)
    gr = amp(guitar_di(N, ev, "combatR", detune_cents=+4.0, timing_ms=3.0), drive=1.05, presence=0.85)
    gl /= rms(gl)
    gr /= rms(gr)
    guitars = np.stack([0.95 * gl + 0.18 * gr, 0.18 * gl + 0.95 * gr], axis=1)

    # spooky octave punk riff (bars 17-24)
    riff = [70, 74, 77, 74, 75, 74, 72, 70, 72, 75, 79, 75, 77, 75, 74, 72,
            74, 75, 74, 69, 70, 69, 67, 65, 70, 75, 79, 75, 74, 75, 77, 79]
    lev = []
    for i, m in enumerate(riff):
        b = 16 + i // 4
        lev.append((at(b, i % 4), BEAT / SR() * 0.95, [mhz(m - 12), mhz(m)], False, 0.9))
    lead = amp(guitar_di(N, lev, "lead", timing_ms=1.5, strum_ms=1.0), drive=0.8, tight_hz=220, presence=1.0)
    lead /= rms(lead)
    lead_st = pan2(lead, 0.0)

    # 8th-note fuzz bass: root, octave pop on the 'and' of 4
    bev = []
    for b, rd in enumerate(ROOTS):
        root = phry_midi(rd - 7 if rd >= 4 else rd, 38)
        for e in range(8):
            m = root + (12 if e == 7 else 0)
            bev.append((at(b, e * 0.5), eighths_gate(0.85), mhz(m), 1.0 if e % 2 == 0 else 0.85))
    bass = bass_track(N, bev, "combat", drive=1.3, lp_hz=2400.0)

    # ghostly organ stabs on the offbeats (bars 9-16, 25-28)
    r = rng("organ:stabs")
    org = np.zeros((N, 2))
    for b, rd in enumerate(ROOTS):
        if 8 <= b < 16 or b >= 24:
            for s in (1.5, 3.5):
                seg = organ_chord(TRIAD[rd], 0.13, r, attack=0.006, rel=0.08, ghost=False, cents=11.0)
                for c in range(2):
                    place(org[:, c], seg[:, c], at(b, s), 1.0)
    org = ffilt(org, bp(180, 6000, 12, 12), True)
    org /= rms(org)

    kit = Kit("combat")
    drums = drum_track(N, combat_hits(), kit, room_db=-10.0)
    drums /= rms(drums)

    mix = (dbg(0.0) * guitars + dbg(-0.5) * pan2(bass, 0.0) + dbg(1.0) * drums + dbg(-4.0) * lead_st
           + dbg(-9.0) * org)
    mix += reverb_st(dbg(-4.0) * lead_st + dbg(-9.0) * org, "cathedral", -4.0, loop=True)
    mix += reverb_st(guitars, "room", -14.0, loop=True)
    mix = ffilt(mix, hp(30.0, 18), True)
    return master(mix, -19.0, -1.5, loop=True)


def score_extraction() -> np.ndarray:
    N = N_LOOP
    print("  extraction: double-time snare/crash frenzy, feedback bends, siren organ, bass drops", flush=True)
    hits = []
    for b in range(BARS):
        hits.append(("crash", at(b, 0), 1.0 if b % 8 == 0 else 0.78, -0.5 if b % 2 else 0.5))
        if b >= 24:
            hits.append(("china", at(b, 2), 0.7, 0.45))
        for q in range(4):
            hits.append(("kick", at(b, q), 1.0, 0.0))
        roll = b in (7, 15, 23, 27)
        for q in range(4):
            if roll and q >= (0 if b == 27 else 2):
                for s16 in range(4):
                    pos = q + s16 * 0.25
                    prog = (pos - (0 if b == 27 else 2)) / (4 if b == 27 else 2)
                    hits.append(("snare", at(b, pos), 0.45 + 0.55 * prog, 0.05))
            else:
                hits.append(("snare", at(b, q + 0.5), 0.95, 0.05))
                hits.append(("hat", at(b, q), 0.5, 0.35))
    drums = drum_track(N, hits, Kit("extraction"), room_db=-9.0)
    drums /= rms(drums)

    # screaming feedback guitar: sustained, bent, blooming into the 3rd harmonic
    phrases = [(0, 4, 74, 75), (4, 4, 81, 82), (8, 4, 77, 79), (12, 4, 75, 74), (16, 4, 86, 86), (20, 4, 84, 86),
               (24, 4, 82, 81)]
    fb = np.zeros(N)
    r = rng("feedback")
    for (b0, nb, m0, m1) in phrases:
        n = int(nb * 4 * BEAT)
        t = np.arange(n) / SR()
        dur = n / SR()
        bend = synth.smoothstep((t - dur * 0.45) / 0.35)
        semis = m0 + (m1 - m0) * bend
        vib = (35.0 * synth.smoothstep((t - 0.6) / 1.0)) * np.sin(TWO_PI * 5.9 * t + r.uniform(0, 6.28))
        f = 440.0 * 2 ** ((semis - 69) / 12 + vib / 1200)
        bloom = synth.smoothstep((t - 0.9) / 1.6)
        x = saw_note(f, n, 6000.0, 30) * (1 - 0.6 * bloom) + 0.9 * bloom * np.sin(TWO_PI * np.cumsum(3 * f) / SR())
        env = (1 - np.exp(-t / 0.004)) * (0.7 + 0.3 * np.exp(-t / 0.2))
        k = int(0.05 * SR())
        env[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
        place(fb, x * env, at(b0) + 0.02 * SR(), 1.0)
    fb = amp(fb, drive=1.4, tight_hz=300, presence=1.1)
    fb /= rms(fb)
    fb_st = np.stack([fb, np.roll(fb, int(0.011 * SR()))], axis=1) * np.array([0.95, 0.7])

    # haunted dissonant siren organ: D Eb A cluster swelling through each 8-bar phrase, siren pitch sweep
    t = np.arange(N) / SR()
    siren = np.zeros((N, 2))
    sweep = 70.0 * np.sin(TWO_PI * (14 / 40.0) * t)              # 14 cycles per loop: whole cycles
    for m, a in ((62, 1.0), (63, 0.8), (69, 0.8), (74, 0.6), (75, 0.4)):
        for c, cents in ((0, -7.0), (1, 7.0)):
            f = mhz(m) * 2 ** ((sweep + cents) / 1200)
            ph = TWO_PI * np.cumsum(f) / SR()
            cyc = ph[-1] / TWO_PI
            ph *= round(cyc) / cyc
            v = np.zeros(N)
            for ratio, aa in DRAWBARS[1:5]:
                v += aa * np.sin(ratio * ph)
            siren[:, c] += a * v
    phrase_pos = (t % (8 * 4 * BEAT / SR())) / (8 * 4 * BEAT / SR())
    last = (t >= at(24) / SR())
    phrase_pos = np.where(last, (t - at(24) / SR()) / (4 * 4 * BEAT / SR()), phrase_pos)
    env = 0.12 + 0.88 * synth.smoothstep(phrase_pos) ** 1.6
    # duck the swell sharply into each phrase downbeat (masked by the crash + drop)
    fade = np.ones(N)
    for b in (0, 8, 16, 24):
        i0 = int(at(b))
        k = int(0.03 * SR())
        idx = (np.arange(i0 - k, i0)) % N
        fade[idx] = np.minimum(fade[idx], np.cos(np.linspace(0, math.pi / 2, k)) ** 2 * 0.88 + 0.12)
    siren *= (env * fade)[:, None]
    siren /= rms(siren)

    # pounding octave bass + sub drops
    bev = []
    for b, rd in enumerate(ROOTS):
        root = phry_midi(rd - 7 if rd >= 4 else rd, 38)
        for e in range(8):
            bev.append((at(b, e * 0.5), eighths_gate(0.8), mhz(root + (12 if e % 2 else 0)), 1.0))
    bass = bass_track(N, bev, "extract", drive=1.5, lp_hz=2600.0)
    drop = np.zeros(N)
    tt = tv(2.2)
    fsw = 28.0 + 52.0 * np.exp(-tt / 0.35)
    boom = np.sin(TWO_PI * np.cumsum(fsw) / SR()) * np.exp(-tt / 0.7) * (1 - np.exp(-tt / 0.002))
    boom = np.tanh(2.2 * boom) / math.tanh(2.2)
    boom = release(boom, 0.2)
    for b in (0, 8, 16, 24):
        place(drop, boom, at(b), 1.0)
    drop /= rms(drop)

    mix = (dbg(0.5) * drums + dbg(-3.0) * fb_st + dbg(-8.0) * siren + dbg(-2.0) * pan2(bass, 0.0)
           + dbg(-6.0) * pan2(drop, 0.0))
    mix += reverb_st(dbg(-3.0) * fb_st + dbg(-8.0) * siren, "cathedral", -2.0, loop=True)
    mix = ffilt(mix, hp(26.0, 18), True)
    return master(mix, -20.0, -1.5, loop=True)


def seam_report(x: np.ndarray, name: str) -> Dict:
    d = np.abs(np.diff(x, axis=0))
    seam = float(np.max(np.abs(x[0] - x[-1])))
    p999 = float(np.percentile(d, 99.9))
    print(f"    seam jump {seam:.5f} vs 99.9th-pct sample step {p999:.5f} ({name})")
    return {"seam_jump": seam, "p999_step": p999}


def build_music() -> Dict[str, Dict]:
    set_sr(48000)
    out = {}
    for name, fn in (("exploration", score_exploration), ("combat", score_combat), ("extraction", score_extraction)):
        x = fn()
        assert x.shape == (N_LOOP, 2), x.shape
        out[name] = seam_report(x, name)
        write_wav(SOUNDSCAPE / f"{name}.wav", x, 48000, frames=N_LOOP)
    # simulated full in-game mix (R24MusicState at full intensity + extraction)
    ex, co, xt = (read_wav(SOUNDSCAPE / f"{k}.wav")[1] for k in ("exploration", "combat", "extraction"))
    full = 0.65 * (0.65 * ex + 0.9 * co + 0.85 * xt)
    print(f"    full in-game mix peak {20 * math.log10(np.max(np.abs(full))):.2f} dBFS")
    return out


def read_wav(path: Path) -> Tuple[int, np.ndarray]:
    with wave.open(str(path), "rb") as wf:
        sr, ch, n = wf.getframerate(), wf.getnchannels(), wf.getnframes()
        x = np.frombuffer(wf.readframes(n), "<i2").astype(np.float64) / 32768.0
    return sr, x.reshape(-1, ch)


# ================================================================ stings ====================================
def build_stings() -> None:
    set_sr(48000)
    sr = 48000
    # --- startup sting: punk power-chord slam into a haunted cathedral ---
    n = int(2.6 * sr)
    t0 = int(0.03 * sr)
    pc = power_chord(0) + [mhz(57)]                             # D2 A2 D3 + A3 on top
    ev = [(t0, 2.4, pc, False, 1.0)]
    gl = amp(guitar_di(n, ev, "stingL", -5.0, 0.0, 6.0, wrap=False), 1.1, circular=False)
    gr = amp(guitar_di(n, ev, "stingR", 5.0, 0.0, 5.0, wrap=False), 1.15, circular=False, presence=0.9)
    for g in (gl, gr):
        g /= np.max(np.abs(g))
    gtr = np.stack([gl + 0.2 * gr, 0.2 * gl + gr], axis=1)
    kit = Kit("sting")
    hits = [("kick", t0, 1.0, 0.0), ("crash", t0, 1.0, -0.4), ("china", t0 + 0.004 * sr, 0.6, 0.5),
            ("snare", t0, 0.8, 0.05)]
    drums = drum_track(n, hits, kit, room_db=-8.0, loop=False)
    tt = np.arange(n) / sr
    boom = np.sin(TWO_PI * np.cumsum(30 + 60 * np.exp(-tt / 0.25)) / sr) * np.exp(-tt / 0.9) * (1 - np.exp(-tt / 0.002))
    boom = np.roll(np.tanh(2.0 * boom), t0)
    boom[:t0] = 0
    ghost = np.sin(TWO_PI * np.cumsum(mhz(81) * 2 ** (-(tt - 0.7).clip(0) * 0.9 / 12 * 7)) / sr)
    ghost *= synth.smoothstep((tt - 0.55) / 0.6) * np.exp(-(tt - 0.55).clip(0) / 1.1) * (1 + 0.2 * np.sin(TWO_PI * 5.5 * tt))
    dry = dbg(-1.0) * gtr / rms(gtr) + dbg(0.0) * drums / rms(drums) + dbg(-4.0) * pan2(boom / rms(boom), 0) \
        + dbg(-16.0) * pan2(ghost / rms(ghost), 0.2)
    wet = reverb_st(dry, "cathedral", -3.0, loop=False, tail_s=0.0)[:n]
    x = dry + wet
    k = int(0.5 * sr)
    x[-k:] *= (np.cos(np.linspace(0, math.pi / 2, k)) ** 2)[:, None]
    x[:int(0.001 * sr)] *= np.linspace(0, 1, int(0.001 * sr))[:, None]
    x = master(x, -16.5, -1.5)
    write_wav(BRANDING_SA / "startup-sting.wav", x, sr)

    # --- match start: 4 stick clicks then the downbeat at exactly 0.96 s ---
    n = int(3.2 * sr)
    down = int(round(0.96 * sr))                                 # 46080
    r = rng("matchstart")
    clicks = np.zeros((n, 2))
    for i, tc in enumerate((0.0, 0.24, 0.48, 0.72)):
        s = stick_click(r) * (0.8 if i < 3 else 0.95)
        for c in range(2):
            place(clicks[:, c], pan2(s, -0.15 + 0.1 * i)[:, c], int(round(tc * sr)), 1.0, wrap=False)
    ev = [(down, 2.0, power_chord(0), False, 1.0)]
    gl = amp(guitar_di(n, ev, "msL", -4.0, 0.0, 2.0, wrap=False), 1.1, circular=False)
    gr = amp(guitar_di(n, ev, "msR", 4.0, 0.0, 2.0, wrap=False), 1.1, circular=False, presence=0.9)
    gtr = np.stack([gl + 0.2 * gr, 0.2 * gl + gr], axis=1)
    gtr[:down] = 0.0                                            # nothing (no pre-ring) before the downbeat
    hits = [("kick", down, 1.0, 0.0), ("crash", down, 1.0, -0.45), ("crash", down, 0.8, 0.45), ("snare", down, 0.9, 0.0)]
    drums = drum_track(n, hits, Kit("matchstart"), room_db=-9.0, loop=False)
    drums[:down - int(0.0005 * sr)] = 0.0
    bev = [(down, 1.6, mhz(38), 1.0)]
    bass = bass_track(n, bev, "matchstart", 1.3, 2200.0, wrap=False)
    bass[:down] = 0.0
    tt = np.arange(n) / sr
    hit = dbg(-1.0) * gtr / rms(gtr[down:]) + dbg(0.5) * drums / rms(drums[down:]) + dbg(-3.0) * pan2(bass / rms(bass[down:]), 0)
    hit_wet = reverb_st(hit, "cathedral", -7.0, loop=False)[:n]
    hit = hit + hit_wet
    x = dbg(-2.0) * clicks / np.max(np.abs(clicks)) * np.max(np.abs(hit)) * 0.55 + hit
    k = int(0.6 * sr)
    x[-k:] *= (np.cos(np.linspace(0, math.pi / 2, k)) ** 2)[:, None]
    x = master(x, -16.0, -1.5)
    onset = int(np.argmax(np.max(np.abs(x[int(0.85 * sr):]), axis=1) > 0.05)) + int(0.85 * sr)
    print(f"    match-start downbeat onset at {onset / sr:.5f} s (sample {onset}); target 0.96000 s (sample {down})")
    write_wav(MATCH_START, x, sr)


# ================================================================ guns ======================================
GUNS: Dict[str, Dict] = {
    # caliber/class driven parameters
    # blast_ms: Friedlander positive-phase duration; sub: (f_hi, f_lo, decay_s); body: (lo, hi, decay_s, res list)
    "pistol9": dict(blast_ms=0.45, crack=0.0, sub=(130, 55, 0.05), sub_amp=0.55, body=(500, 7000, 0.022),
                    res=[(1650, 500), (3100, 900)], mech=[(0.019, 3900, 0.9), (0.043, 2800, 0.7)], tail_db=-3.0,
                    lufs=-19.0, er_room=0.6),
    "pistol45": dict(blast_ms=0.6, crack=0.0, sub=(120, 48, 0.065), sub_amp=0.75, body=(380, 6000, 0.03),
                     res=[(1250, 450), (2600, 800)], mech=[(0.021, 3300, 0.9), (0.046, 2400, 0.75)], tail_db=-2.5,
                     lufs=-18.5, er_room=0.6),
    "magnum": dict(blast_ms=1.0, crack=0.25, sub=(110, 45, 0.09), sub_amp=1.0, body=(300, 7500, 0.05),
                   res=[(980, 400), (2200, 900)], mech=[(0.03, 5200, 0.35)], tail_db=-1.0, lufs=-17.0, er_room=0.7),
    "smg9": dict(blast_ms=0.42, crack=0.0, sub=(125, 58, 0.045), sub_amp=0.5, body=(550, 7500, 0.02),
                 res=[(1800, 600), (3400, 900)], mech=[(0.018, 3600, 0.8), (0.036, 2600, 0.6)], tail_db=-4.0,
                 lufs=-19.5, er_room=0.55),
    "smg45": dict(blast_ms=0.55, crack=0.0, sub=(118, 50, 0.06), sub_amp=0.7, body=(420, 6500, 0.026),
                  res=[(1350, 500), (2900, 900)], mech=[(0.02, 3200, 0.85), (0.04, 2300, 0.65)], tail_db=-3.5,
                  lufs=-19.0, er_room=0.55),
    "smg57": dict(blast_ms=0.38, crack=0.55, sub=(128, 62, 0.04), sub_amp=0.45, body=(700, 9000, 0.018),
                  res=[(2400, 700), (4200, 1200)], mech=[(0.017, 4200, 0.7), (0.034, 3000, 0.55)], tail_db=-4.0,
                  lufs=-19.5, er_room=0.5),
    "carbine9": dict(blast_ms=0.5, crack=0.1, sub=(122, 55, 0.05), sub_amp=0.55, body=(480, 7000, 0.024),
                     res=[(1500, 450), (3000, 900)], mech=[(0.022, 3400, 0.75), (0.044, 2500, 0.55)], tail_db=-3.0,
                     lufs=-19.0, er_room=0.55),
    "rifle556sbr": dict(blast_ms=0.7, crack=0.8, sub=(115, 52, 0.06), sub_amp=0.7, body=(420, 9500, 0.034),
                        res=[(1150, 500), (2700, 1000), (5200, 1600)], mech=[(0.024, 3800, 0.8), (0.047, 2700, 0.6)],
                        tail_db=-1.0, lufs=-18.0, er_room=0.75),
    "rifle556": dict(blast_ms=0.65, crack=1.0, sub=(112, 52, 0.055), sub_amp=0.62, body=(450, 9000, 0.03),
                     res=[(1050, 450), (2500, 900), (4800, 1500)], mech=[(0.026, 3700, 0.7), (0.05, 2600, 0.55)],
                     tail_db=-1.0, lufs=-18.0, er_room=0.75),
    "rifle762x39": dict(blast_ms=0.8, crack=0.85, sub=(108, 48, 0.07), sub_amp=0.8, body=(360, 8000, 0.04),
                        res=[(900, 400), (2100, 800), (4300, 1400)], mech=[(0.027, 3000, 0.9), (0.052, 2100, 0.7)],
                        tail_db=-0.5, lufs=-17.5, er_room=0.8),
    "rifle762": dict(blast_ms=0.95, crack=1.0, sub=(102, 45, 0.08), sub_amp=0.9, body=(320, 8500, 0.045),
                     res=[(820, 380), (1900, 800), (4100, 1400)], mech=[(0.029, 3100, 0.8), (0.056, 2200, 0.6)],
                     tail_db=0.0, lufs=-17.0, er_room=0.8),
    "lmg762": dict(blast_ms=0.95, crack=0.95, sub=(100, 44, 0.075), sub_amp=0.9, body=(320, 8000, 0.045),
                   res=[(800, 380), (1850, 800), (3900, 1300)], mech=[(0.03, 2600, 1.0), (0.055, 1900, 0.8)],
                   tail_db=0.0, lufs=-17.5, er_room=0.85),
    "sniper": dict(blast_ms=1.15, crack=1.1, sub=(96, 42, 0.1), sub_amp=1.0, body=(300, 9000, 0.05),
                   res=[(760, 350), (1800, 700), (4000, 1300)], mech=[(0.06, 4200, 0.3)], tail_db=0.5,
                   lufs=-16.5, er_room=0.9),
    "awp338": dict(blast_ms=1.45, crack=1.25, sub=(92, 38, 0.13), sub_amp=1.15, body=(260, 9000, 0.06),
                   res=[(640, 320), (1600, 700), (3700, 1300)], mech=[(0.07, 4500, 0.25)], tail_db=1.0,
                   lufs=-16.0, er_room=1.0),
    "shotgun": dict(blast_ms=1.5, crack=0.0, sub=(98, 40, 0.11), sub_amp=1.15, body=(220, 7000, 0.06),
                    res=[(620, 300), (1350, 600), (2900, 1100)], mech=[(0.034, 2500, 0.8), (0.07, 1800, 0.6)],
                    tail_db=0.5, lufs=-16.0, er_room=0.9),
    "shotgun_break": dict(blast_ms=1.55, crack=0.0, sub=(96, 40, 0.12), sub_amp=1.15, body=(220, 7200, 0.062),
                          res=[(600, 300), (1300, 600), (2800, 1100)], mech=[(0.05, 4800, 0.25)], tail_db=0.5,
                          lufs=-16.0, er_room=0.9),
    "sawnoff": dict(blast_ms=1.8, crack=0.0, sub=(95, 38, 0.11), sub_amp=1.2, body=(200, 6500, 0.07),
                    res=[(560, 300), (1200, 600), (2600, 1000)], mech=[(0.05, 4300, 0.25)], tail_db=0.5,
                    lufs=-16.0, er_room=0.85),
    "openbolt9": dict(blast_ms=0.45, crack=0.0, sub=(126, 55, 0.045), sub_amp=0.52, body=(520, 7200, 0.022),
                      res=[(1700, 600), (3300, 900)], mech=[(0.012, 2300, 1.1), (0.03, 3300, 0.8)], tail_db=-4.0,
                      lufs=-19.5, er_room=0.55),
}

# (file relative to HandsWeapons, class, frames, variation seed)
GUN_FILES = [
    ("audio/mk18-shot-0.wav", "rifle556sbr"), ("audio/akm-shot-0.wav", "rifle762x39"),
    ("audio/cx4-shot-0.wav", "carbine9"), ("audio/mp5-shot-0.wav", "smg9"), ("audio/mp9-shot-0.wav", "smg9"),
    ("audio/p90-shot-0.wav", "smg57"), ("audio/px4-shot-0.wav", "pistol9"), ("audio/ump-shot-0.wav", "smg45"),
    ("audio/spr-shot-0.wav", "rifle556"), ("audio/magnum-shot-0.wav", "magnum"), ("1911-audio-shot-0.wav", "pistol45"),
    ("fal-audio-shot-0.wav", "rifle762"), ("rfb-audio-shot-0.wav", "rifle762"), ("s85-audio-shot-0.wav", "sniper"),
    ("tec9-audio-shot-0.wav", "openbolt9"), ("m1014-audio-shot-0.wav", "shotgun"), ("m60-source-shot-0.wav", "lmg762"),
    ("dual-uzis-shot-0.wav", "openbolt9"), ("dual-matadors-shot-0.wav", "sawnoff"), ("awp-source-shot-0.wav", "awp338"),
    ("dt11-recoil-0631-shot.wav", "shotgun_break"),
]


def friedlander(t: np.ndarray, T: float, b: float = 1.6) -> np.ndarray:
    """Friedlander blast waveform: instantaneous overpressure, linear-exponential decay through a longer suction."""
    y = (1.0 - t / T) * np.exp(-b * t / T)
    y[t < 0] = 0.0
    y[t > 12 * T] *= np.exp(-(t[t > 12 * T] - 12 * T) / (2 * T))
    return y


def outdoor_ir(name: str, length_s: float, room: float) -> np.ndarray:
    """Open-air urban canyon: ground bounce, discrete building/rock slaps (darker with distance), diffuse tail."""
    r = rng("outdoor:" + name)
    sr = SR()
    n = int(length_s * sr)
    ir = np.zeros(n)
    ir[int(0.0042 * sr)] += 0.45                                # ground reflection (shooter ~1.5 m up)
    slaps = [(0.072, 0.34, 5200), (0.118, 0.30, 4200), (0.187, 0.25, 3300), (0.29, 0.2, 2600), (0.43, 0.16, 2000),
             (0.61, 0.12, 1500), (0.86, 0.085, 1150), (1.18, 0.06, 900), (1.6, 0.04, 700)]
    for ts, g, fc in slaps:
        ts *= r.uniform(0.88, 1.12)
        if ts * sr >= n - 4096:
            continue
        smear = int((0.004 + 0.012 * ts) * sr)
        k = r.standard_normal(smear) * np.hanning(smear)
        k = ffilt(k, lp(fc, 18))
        k *= g * room / math.sqrt(float(np.sum(k ** 2)) + 1e-12)
        i0 = int(ts * sr)
        ir[i0:i0 + smear] += k

    # near-field scatter: ground, nearby walls, vehicles -> a dense early cluster (8-60 ms)
    m = int(0.09 * sr)
    tt_e = np.arange(m) / sr
    cl = r.standard_normal(m) * np.exp(-tt_e / 0.022) * (tt_e > 0.008) * synth.smoothstep((tt_e - 0.008) / 0.006)
    cl = ffilt(cl, bp(150, 7000, 6, 12))
    cl *= 0.55 * room * math.sqrt(float(np.sum(ir ** 2))) / math.sqrt(float(np.sum(cl ** 2)) + 1e-12)
    ir[:m] += cl

    def mag(tt, ff):
        rtf = np.interp(np.log(np.maximum(ff, 20)), np.log([60, 250, 1000, 3000, 8000, 16000]),
                        [2.6, 2.4, 1.9, 1.2, 0.6, 0.3])
        tail_t = np.maximum(0, tt - 0.05)
        return (1 - np.exp(-tail_t / 0.12)) * np.exp(-6.9 * tail_t / rtf) * (tt > 0.05)
    tail = synth.paint_noise(n, mag, r, nfft=2048, hop=256)
    tail *= 0.5 * room * math.sqrt(float(np.sum(ir ** 2))) / math.sqrt(float(np.sum(tail ** 2)))
    ir += tail
    return ir


def gunshot(name: str, cls: str, frames: int) -> np.ndarray:
    p = GUNS[cls]
    r = rng("gun:" + name)
    sr = SR()
    n = frames
    t = np.arange(n) / sr
    t0 = 0.0015
    tt = t - t0
    pos = tt >= 0
    # 1 muzzle blast (Friedlander), band-limited
    T = p["blast_ms"] * 1e-3 * r.uniform(0.95, 1.05)
    blast = friedlander(tt, T)
    blast = ffilt(blast, bp(70.0, 17500.0, 12, 24))
    blast /= np.max(np.abs(blast))
    # the expanding gas cloud's slower pressure push (the mid 'thump' of the report)
    wide = friedlander(tt - 0.0002, 5.0 * T, 1.3)
    wide = ffilt(wide, bp(120.0, 6000.0, 12, 12))
    wide /= np.max(np.abs(wide))
    # 2 supersonic bullet N-wave (a few hundred microseconds), arriving with the blast at the shooter
    crack = np.zeros(n)
    if p["crack"] > 0:
        d = 0.00028 * r.uniform(0.9, 1.1)
        tc = tt - 0.0002
        m = (tc >= 0) & (tc < d)
        crack[m] = 1.0 - 2.0 * tc[m] / d
        crack = ffilt(crack, bp(800.0, 18000.0, 12, 24))
        crack *= p["crack"] / max(1e-9, float(np.max(np.abs(crack))))
    # 3 sub punch: chest thump with a pitch drop scaled to caliber
    fhi, flo, dec = p["sub"]
    fs = flo + (fhi - flo) * np.exp(-np.maximum(tt, 0) / 0.018)
    sub = np.sin(TWO_PI * np.cumsum(fs * pos) / sr) * np.exp(-np.maximum(tt, 0) / (0.6 * dec)) * (1 - np.exp(-np.maximum(tt, 0) / 0.0007)) * pos
    sub = np.tanh(1.3 * sub) / math.tanh(1.3)
    sub /= max(1e-9, float(np.max(np.abs(sub))))
    # 4 expanding-gas body with barrel resonances, high bands dying first
    lo, hi, bdec = p["body"]
    bdec *= 2.0
    res = p["res"]

    def bmag(tc, ff):
        tcc = np.maximum(tc - t0, 0)
        g = band_shape(ff, lo, hi, 12, 18)
        for fc, bw in res:
            g = g * (1 + 2.2 * resonance(ff, fc, bw))
        return g * np.exp(-tcc * (1 + ff / 2500.0) / bdec) * (tc > t0 - 0.0005)
    body = synth.paint_noise(n, bmag, r, nfft=512, hop=64)
    body *= 1 - np.exp(-np.maximum(tt, 0) / 0.0003)
    body /= max(1e-9, float(np.max(np.abs(body[: int(0.1 * sr)]))))
    # 5 action cycling: steel-on-steel transients 18-45 ms after the blast (slide/bolt back, then home)
    mech = np.zeros(n)
    for (dt, f0, a) in p["mech"]:
        m0 = int((t0 + dt * r.uniform(0.95, 1.05)) * sr)
        tm = tv(0.06)
        k = synth.struck(tm, f0 * r.uniform(0.95, 1.05), r, synth.STONE_MODES, tau=0.03, mallet_hz=9000,
                         contact_s=0.00008, tick=0.6, tick_band=(2500, 12000))
        k /= max(1e-9, float(np.max(np.abs(k))))
        place(mech, k, m0, a, wrap=False)
    mech = ffilt(mech, hp(900, 12))
    # direct sound
    direct = 1.0 * blast + 0.5 * wide + 0.8 * crack + 0.2 * p["sub_amp"] * sub + 0.62 * body
    # outdoor reflections & slapback tail from the blast energy (mechanics are too quiet to excite the canyon)
    ir = outdoor_ir(name, (n / sr) - 0.01, p["er_room"])
    excite = ffilt(blast + 0.5 * wide + 0.7 * body + 0.2 * p["sub_amp"] * sub, bp(60, 9000, 6, 12))
    wet = synth.fftconv(excite, ir)[:n]
    g = math.sqrt(float(np.sum(direct ** 2)) * 10 ** (p["tail_db"] / 10) / max(1e-20, float(np.sum(wet ** 2))))
    x = direct + g * wet + 0.11 * mech * float(np.max(np.abs(direct)))
    # tail must be gone by the file end: cosine fade over the last 12 %
    k = int(0.12 * n)
    x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    x = ffilt(x, hp(22, 12))
    x *= dbg(p["lufs"] - lufs(x))
    for _ in range(2):
        x = compress(x, -12.0, 4.0)
        x *= dbg(p["lufs"] - lufs(x))
    CLIP_LOG.append((name, 20 * math.log10(float(np.max(np.abs(x))) / dbg(-1.5)),
                     20 * math.log10(float(np.max(np.abs(x[int(0.004 * sr):]))) / dbg(-1.5))))
    x = soft_clip_os(x, dbg(-1.5))
    return master(x, p["lufs"], -1.5)


def smaw_launch() -> np.ndarray:
    set_sr(32000)
    sr = 32000
    n = 32000
    r = rng("smaw:launch")
    t = np.arange(n) / sr
    t0 = 0.002
    tt = np.maximum(t - t0, 0)
    blast = friedlander(t - t0, 0.0032, 1.3)
    blast = ffilt(blast, bp(20, 14000, 6, 24))
    blast /= np.max(np.abs(blast))

    def roar(tc, ff):
        tcc = np.maximum(tc - t0, 0)
        bright = 2500 + 9000 * np.exp(-tcc / 0.08)
        return band_shape(ff, 70, bright, 6, 12) * (1 + 1.5 * resonance(ff, 180, 140)) * \
            (np.exp(-tcc / 0.07) + 0.22 * np.exp(-tcc / 0.3)) * (tc > t0)
    rr = synth.paint_noise(n, roar, r, nfft=1024, hop=128)
    rr *= (t >= t0) * (1 - np.exp(-tt / 0.0008))
    rr /= np.max(np.abs(rr))
    crackle = np.zeros(n)
    for tm in synth.poisson_times(r, 0.01, 0.7, lambda x: 160 * math.exp(-x / 0.25), 160):
        m = int(r.integers(6, 30))
        place(crackle, r.standard_normal(m) * np.hanning(m) * r.uniform(0.2, 1), tm * sr, 1.0, wrap=False)
    crackle = ffilt(crackle, hp(1500, 12))
    fs = 30 + 70 * np.exp(-tt / 0.03)
    sub = np.tanh(2 * np.sin(TWO_PI * np.cumsum(fs * (t >= t0)) / sr) * np.exp(-tt / 0.16) * (1 - np.exp(-tt / 0.001)))

    def wh(tc, ff):
        tcc = np.maximum(tc - t0, 0)
        fc = 900 * np.exp(-tcc / 0.3) + 250
        return resonance(ff, fc, fc * 0.6) * synth.smoothstep(tcc / 0.05) * np.exp(-tcc / 0.35)
    whoosh = synth.paint_noise(n, wh, r)
    whoosh *= (t >= t0) * synth.smoothstep(tt / 0.03)
    whoosh /= np.max(np.abs(whoosh))
    sub /= np.max(np.abs(sub))
    direct = blast + 0.75 * rr + 0.15 * crackle / max(1e-9, float(np.max(np.abs(crackle)))) + 0.2 * sub + 0.3 * whoosh
    ir = outdoor_ir("smaw", 0.99, 1.0)
    wet = synth.fftconv(ffilt(blast + 0.8 * rr + 0.2 * sub, hp(80, 12)), ir)[:n]
    g = math.sqrt(float(np.sum(direct ** 2)) * 10 ** (-9.0 / 10) / float(np.sum(wet ** 2)))
    x = direct + g * wet
    k = int(0.2 * n)
    x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    x = ffilt(x, hp(25, 12))
    x *= dbg(-18.0 - lufs(x))
    x = soft_clip_os(x, dbg(-1.5))
    return master(x, -18.0, -1.5)


def build_guns() -> None:
    set_sr(48000)
    for rel, cls in GUN_FILES:
        path = WEAPONS / rel
        sr0, x0 = read_wav(path)
        assert sr0 == 48000 and x0.shape[1] == 1, (rel, sr0, x0.shape)
        frames = len(x0)
        x = gunshot(Path(rel).stem, cls, frames)
        write_wav(path, x, 48000, frames=frames)
    for nm, a0, a4 in CLIP_LOG:
        print(f"    {nm:28s} blast spike shaved {max(0.0, a0):4.1f} dB; body overshoot after 4 ms {max(0.0, a4):4.1f} dB")
    path = WEAPONS / "smaw-launch.wav"
    sr0, x0 = read_wav(path)
    assert sr0 == 32000 and x0.shape[1] == 1
    x = smaw_launch()
    write_wav(path, x, 32000, frames=len(x0))
    set_sr(48000)


# ================================================================ SPEED gameplay SFX ========================
def one_shot_finish(x: np.ndarray, fade_s: float = 0.08, lufs_t: float = -16.0) -> np.ndarray:
    k = int(fade_s * SR())
    x = x.copy()
    x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    i = int(0.001 * SR())
    x[:i] *= np.sin(np.linspace(0, math.pi / 2, i)) ** 2
    x = ffilt(x, hp(30, 12))
    return master(x, lufs_t, -1.5)


def sweep_noise(n: int, r: np.random.Generator, fc_fn: Callable[[np.ndarray], np.ndarray], q: float,
                env_fn: Callable[[np.ndarray], np.ndarray], circular: bool = False) -> np.ndarray:
    def mag(tt, ff):
        fc = fc_fn(tt)
        return resonance(ff, fc, fc / q) * env_fn(tt)
    y = synth.paint_noise(n, mag, r, circular=circular)
    return y / max(1e-9, float(np.max(np.abs(y))))


def guitar_stab(n: int, at_s: float, chord: Sequence[float], name: str, gate: float = 0.35, drive: float = 1.2,
                mute: bool = False) -> np.ndarray:
    di = guitar_di(n, [(at_s * SR(), gate, chord, mute, 1.0)], name, wrap=False)
    g = amp(di, drive=drive, circular=False)
    return g / max(1e-9, float(np.max(np.abs(g))))


def sfx_boost_pad() -> np.ndarray:
    r = rng("sfx:boost_pad")
    n = int(1.25 * SR())
    t = np.arange(n) / SR()
    whoosh = sweep_noise(n, r, lambda tt: 350 * (9.0 ** np.clip(tt / 0.55, 0, 1)), 2.2,
                         lambda tt: synth.smoothstep(tt / 0.06) * np.exp(-np.maximum(tt - 0.25, 0) / 0.35))
    f = 380 * 4.2 ** synth.smoothstep(t / 0.7)
    ph = TWO_PI * np.cumsum(f * (1 + 0.004 * np.sin(TWO_PI * 31 * t))) / SR()
    chirp = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.15 * np.sin(5.03 * ph)) * \
        synth.smoothstep(t / 0.05) * np.exp(-np.maximum(t - 0.6, 0) / 0.18)
    chirp /= np.max(np.abs(chirp))
    stab = guitar_stab(n, 0.0, power_chord(0, 1), "boostpad", gate=0.25, mute=True)
    thump = np.sin(TWO_PI * np.cumsum(55 + 90 * np.exp(-t / 0.03)) / SR()) * np.exp(-t / 0.12)
    x = 1.0 * whoosh + 0.42 * chirp + 0.45 * stab + 0.55 * thump
    x = x + 0.3 * reverb_st(x, "room", -6, loop=False)[:n, 0]
    return one_shot_finish(x, 0.12, -15.0)


def sfx_boost_pickup() -> np.ndarray:
    r = rng("sfx:boost_pickup")
    n = int(0.9 * SR())
    t = np.arange(n) / SR()
    zap_f = 200 + 4200 * np.exp(-t / 0.045)
    zap = np.sign(np.sin(TWO_PI * np.cumsum(zap_f) / SR())) * np.exp(-t / 0.09)
    zap = ffilt(zap, bp(150, 9000, 6, 12))
    zap /= np.max(np.abs(zap))
    spark = np.zeros(n)
    for tm in synth.poisson_times(r, 0.0, 0.16, lambda x: 500.0, 500.0):
        m = int(r.integers(10, 60))
        place(spark, r.standard_normal(m) * np.exp(-np.arange(m) / (m / 5)), tm * SR(), r.uniform(0.3, 1.0), wrap=False)
    spark = ffilt(spark, hp(3000, 12))
    spark /= max(1e-9, float(np.max(np.abs(spark))))
    stab = guitar_stab(n, 0.035, power_chord(0), "boostpickup", gate=0.8, drive=1.3)
    stab *= np.exp(-np.maximum(t - 0.12, 0) / 0.22)
    x = 0.55 * zap + 0.5 * spark + 1.0 * stab
    x += 0.4 * reverb_st(x, "room", -4, loop=False)[:n, 0]
    return one_shot_finish(x, 0.15, -15.0)


def sfx_kill_rush() -> np.ndarray:
    r = rng("sfx:kill_rush")
    n = int(1.6 * SR())
    t = np.arange(n) / SR()
    fd = 34 + 90 * np.exp(-t / 0.28)
    drop = np.tanh(2.5 * np.sin(TWO_PI * np.cumsum(fd) / SR()) * np.exp(-t / 0.55) * (1 - np.exp(-t / 0.002)))
    # pinch-harmonic screech: fuzzed A6-ish note bending up a whole step with wide vibrato
    semis = 93 + 2 * synth.smoothstep((t - 0.08) / 0.25)
    vib = 45 * synth.smoothstep((t - 0.3) / 0.3) * np.sin(TWO_PI * 6.3 * t)
    f = 440 * 2 ** ((semis - 69) / 12 + vib / 1200)
    s = saw_note(f, n, 7000.0, 12) * synth.smoothstep(t / 0.01) * np.exp(-np.maximum(t - 0.5, 0) / 0.35)
    scream = amp(s, drive=1.5, circular=False, tight_hz=500, presence=1.3, fizz_hz=7000)
    scream /= np.max(np.abs(scream))
    hitk = kick(r)
    kk = np.zeros(n)
    place(kk, hitk, 0, 1.0, wrap=False)
    x = 0.85 * drop + 0.55 * scream + 0.6 * kk
    x += 0.5 * reverb_st(x, "cathedral", -8, loop=False)[:n, 0]
    return one_shot_finish(x, 0.25, -15.0)


def sfx_skyroad_harden() -> np.ndarray:
    r = rng("sfx:skyroad")
    n = int(1.1 * SR())
    t = np.arange(n) / SR()
    crystal = np.zeros(n)
    times = np.cumsum(0.06 * 0.78 ** np.arange(14))
    for i, tm in enumerate(times):
        if tm > 0.55:
            break
        f0 = mhz(74 + [0, 3, 7, 10, 12, 15, 19, 22][i % 8] + 12 * (i // 8))
        ping = synth.struck(tv(0.5), f0, r, synth.GLASS_MODES, tau=0.25, mallet_hz=9000, tick=0.3)
        place(crystal, ping / np.max(np.abs(ping)), tm * SR(), 0.4 + 0.04 * i, wrap=False)
    lock_t = 0.58
    clank = synth.iron(tv(0.5), mhz(50), r, tau=0.4, clank=1.0, mass=0.8)
    lock = np.zeros(n)
    place(lock, clank / np.max(np.abs(clank)), lock_t * SR(), 1.0, wrap=False)
    latch = synth.struck(tv(0.08), 4200, r, synth.STONE_MODES, tau=0.02, mallet_hz=12000, tick=0.8)
    place(lock, latch / np.max(np.abs(latch)), (lock_t - 0.012) * SR(), 0.7, wrap=False)
    whistle = sweep_noise(n, r, lambda tt: 1500 + 900 * synth.smoothstep(tt / 0.6), 25.0,
                          lambda tt: synth.smoothstep(tt / 0.2) * np.exp(-np.maximum(tt - 0.6, 0) / 0.2))
    x = 0.8 * crystal + 1.0 * lock + 0.28 * whistle
    x += 0.5 * reverb_st(x, "cathedral", -10, loop=False)[:n, 0]
    return one_shot_finish(x, 0.15, -16.0)


def rotor(t: np.ndarray, f_bp: np.ndarray, blades: int, r: np.random.Generator, nh: int = 18, buzz: float = 1.0) -> np.ndarray:
    """Propeller/rotor: pulse train at blade-pass frequency with a rich harmonic series."""
    ph = TWO_PI * np.cumsum(f_bp) / SR() + r.uniform(0, TWO_PI)
    y = np.zeros(len(t))
    for k in range(1, nh + 1):
        if float(np.max(f_bp)) * k > 0.45 * SR():
            break
        y += (1.0 / k ** (1.1 - 0.3 * buzz)) * np.sin(k * ph + r.uniform(0, TWO_PI))
    return y


def sfx_uav_launch() -> np.ndarray:
    r = rng("sfx:uav_launch")
    n = int(2.6 * SR())
    t = np.arange(n) / SR()
    spool = synth.smoothstep(t / 1.4)
    fbp = 40 + 150 * spool
    rot = rotor(t, fbp, 2, r) * (0.3 + 0.7 * spool)
    whine_f = 900 + 3200 * spool
    whine = np.sin(TWO_PI * np.cumsum(whine_f) / SR()) * spool * 0.5
    away = np.exp(-np.maximum(t - 1.6, 0) / 0.45)
    wh = sweep_noise(n, r, lambda tt: 300 + 1700 * synth.smoothstep(tt / 1.5), 1.5,
                     lambda tt: synth.smoothstep(tt / 0.8) * np.exp(-np.maximum(tt - 1.6, 0) / 0.4))
    x = (0.8 * rot / np.max(np.abs(rot)) + 0.35 * whine + 0.7 * wh) * away
    x = ffilt(x, lambda f: band_shape(f, 60, 9000, 12, 12))
    x += 0.35 * reverb_st(x, "room", -6, loop=False)[:n, 0]
    return one_shot_finish(x, 0.25, -17.0)


def sfx_uav_ping() -> np.ndarray:
    r = rng("sfx:uav_ping")
    n = int(2.4 * SR())
    t = np.arange(n) / SR()
    t0 = 0.12
    tt = np.maximum(t - t0, 0)
    ping = (np.sin(TWO_PI * 1180 * tt) + 0.35 * np.sin(TWO_PI * 1187.5 * tt) + 0.12 * np.sin(TWO_PI * 2360 * tt)) * \
        np.exp(-tt / 0.55) * (t >= t0) * (1 - np.exp(-tt / 0.003))
    pre = sweep_noise(n, r, lambda x: 600 + 600 * np.clip(x / t0, 0, 1), 6.0,
                      lambda x: synth.smoothstep(x / t0) * (x < t0 + 0.01))
    under = np.sin(TWO_PI * np.cumsum(220 - 120 * synth.smoothstep(t / 1.6)) / SR()) * np.exp(-tt / 0.8) * (t >= t0) * 0.25
    x = ping + 0.25 * pre + under
    x += 0.8 * reverb_st(x, "cathedral", -2, loop=False)[:n, 0]
    return one_shot_finish(x, 0.3, -18.0)


def sfx_fpv_launch() -> np.ndarray:
    r = rng("sfx:fpv_launch")
    n = int(1.7 * SR())
    t = np.arange(n) / SR()
    beeps = np.zeros(n)
    for i, (tb, fb) in enumerate(((0.0, 1318.5), (0.13, 1568.0), (0.26, 1975.5))):
        m = int(0.09 * SR())
        tm = np.arange(m) / SR()
        b = np.tanh(3 * np.sin(TWO_PI * fb * tm)) * np.hanning(m) ** 0.3
        place(beeps, b * 0.5, tb * SR(), 1.0, wrap=False)
    t1 = 0.42
    spool = synth.smoothstep((t - t1) / 0.55)
    on = (t >= t1).astype(float)
    motors = np.zeros(n)
    for j, base in enumerate((1.0, 1.013, 0.991, 1.021)):
        f = base * (60 + 380 * spool) * on
        motors += rotor(t, f, 3, r, nh=14, buzz=1.0)
        motors += 0.3 * np.sin(TWO_PI * np.cumsum(f * 7.0) / SR())       # electric motor whine
    motors *= spool
    lift = sweep_noise(n, r, lambda tt: 500 + 3000 * synth.smoothstep((tt - t1) / 0.8), 1.2,
                       lambda tt: synth.smoothstep((tt - t1) / 0.6))
    x = 0.6 * beeps + 0.5 * motors / max(1e-9, float(np.max(np.abs(motors)))) + 0.4 * lift
    x = ffilt(x, bp(90, 11000, 12, 12))
    return one_shot_finish(x, 0.2, -16.0)


def sfx_fpv_buzz() -> np.ndarray:
    r = rng("sfx:fpv_buzz")
    n = int(2.0 * SR())
    t = np.arange(n) / SR()
    wob = synth.loop_lfo(n, [2, 3, 7], r)                      # throttle wobble, whole cycles per loop
    y = np.zeros(n)
    for base in (238.0, 243.5, 249.0, 254.5):
        f0 = synth.snap(base, n)
        f = f0 * (1 + 0.025 * wob)
        cyc = float(np.sum(f)) / SR()
        f *= round(cyc) / cyc
        ph = TWO_PI * np.cumsum(f) / SR() + r.uniform(0, TWO_PI)
        for k in range(1, 16):
            y += (1 / k ** 0.8) * np.sin(k * ph + r.uniform(0, TWO_PI))
        y += 0.35 * np.sin(7 * ph) + 0.2 * np.sin(14 * ph)
    turb = synth.paint_noise(n, lambda tt, ff: band_shape(ff, 600, 9000, 6, 12), r, circular=True)
    y = y / rms(y) + 0.6 * turb / rms(turb)
    y = ffilt(y, lambda f: band_shape(f, 150, 12000, 12, 12) * (1 + 1.5 * resonance(f, 3400, 2500)), circular=True)
    y = np.tanh(1.6 * y / np.max(np.abs(y))) / math.tanh(1.6)
    return master(y, -18.0, -1.5, loop=True)


def sfx_fpv_explode() -> np.ndarray:
    r = rng("sfx:fpv_explode")
    n = int(3.2 * SR())
    t = np.arange(n) / SR()
    t0 = 0.002
    tt = np.maximum(t - t0, 0)
    blast = friedlander(t - t0, 0.006, 1.2)
    blast = ffilt(blast, bp(15, 14000, 6, 24))
    blast /= np.max(np.abs(blast))
    sub = np.tanh(2.2 * np.sin(TWO_PI * np.cumsum((26 + 70 * np.exp(-tt / 0.05)) * (t >= t0)) / SR())
                  * np.exp(-tt / 0.45) * (1 - np.exp(-tt / 0.002)))

    def body(tc, ff):
        tcc = np.maximum(tc - t0, 0)
        return band_shape(ff, 60, 2000 + 9000 * np.exp(-tcc / 0.06), 12, 12) * \
            (np.exp(-tcc / 0.15) + 0.2 * np.exp(-tcc / 0.7)) * (tc > t0)
    bd = synth.paint_noise(n, body, r, nfft=1024, hop=128)
    bd *= (t >= t0) * (1 - np.exp(-tt / 0.0005))
    bd /= np.max(np.abs(bd))
    debris = synth.grains(n, synth.poisson_times(r, 0.04, 1.6, lambda x: 60 * math.exp(-x / 0.4), 60), r,
                          (1800, 7500), (0.01, 0.05), lambda tm: math.exp(-tm / 0.6), modal=True)
    debris /= max(1e-9, float(np.max(np.abs(debris))))
    rumble = synth.paint_noise(n, lambda tc, ff: band_shape(ff, 25, 220, 6, 18) * synth.smoothstep((tc - 0.05) / 0.2)
                               * np.exp(-np.maximum(tc - 0.2, 0) / 1.1), r, nfft=4096, hop=512)
    rumble *= (t >= t0)
    rumble /= np.max(np.abs(rumble))
    sub /= np.max(np.abs(sub))
    direct = blast + 0.35 * sub + 0.8 * bd + 0.22 * debris + 0.3 * rumble
    ir = outdoor_ir("fpv_explode", n / SR() - 0.01, 1.0)
    wet = synth.fftconv(ffilt(blast + 0.8 * bd + 0.2 * sub, hp(70, 12)), ir)[:n]
    g = math.sqrt(float(np.sum(direct ** 2)) * 10 ** (-4.0 / 10) / float(np.sum(wet ** 2)))
    x = direct + g * wet
    k = int(0.5 * SR())
    x[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    x = ffilt(x, hp(25, 12))
    x *= dbg(-16.0 - lufs(x))
    x = soft_clip_os(x, dbg(-1.5))
    return master(x, -16.0, -1.5)


def sfx_ground_drone_deploy() -> np.ndarray:
    r = rng("sfx:gd_deploy")
    n = int(1.6 * SR())
    t = np.arange(n) / SR()
    servo_on = (t < 0.42)
    sf = 600 + 600 * synth.smoothstep(t / 0.4)
    servo = np.sign(np.sin(TWO_PI * np.cumsum(sf) / SR())) * 0.3 + np.sin(TWO_PI * np.cumsum(sf * 2.01) / SR()) * 0.3
    servo *= servo_on * synth.smoothstep(t / 0.03) * synth.smoothstep((0.42 - t) / 0.03)
    grind = noise_band(n, r, 1500, 6000) * 0.15 * (1 + np.sin(TWO_PI * 37 * t)) * servo_on
    servo = ffilt(servo + grind, bp(300, 8000, 12, 12))
    fall = sweep_noise(n, r, lambda tt: 300 + 600 * np.clip((tt - 0.42) / 0.12, 0, 1), 2.0,
                       lambda tt: ((tt > 0.42) & (tt < 0.56)).astype(float) * synth.smoothstep((tt - 0.42) / 0.05))
    thud = np.zeros(n)
    hit = synth.iron(tv(0.7), mhz(33), r, tau=0.25, clank=0.9, mass=1.0)
    place(thud, hit / np.max(np.abs(hit)), 0.56 * SR(), 1.0, wrap=False)
    kk = kick(r)
    place(thud, kk, 0.56 * SR(), 0.8, wrap=False)
    rev_on = synth.smoothstep((t - 0.8) / 0.1) * np.exp(-np.maximum(t - 1.25, 0) / 0.12)
    rf = 70 + 210 * synth.smoothstep((t - 0.8) / 0.4)
    motor = rotor(t, rf, 1, r, nh=10) * rev_on + 0.25 * np.sin(TWO_PI * np.cumsum(rf * 9) / SR()) * rev_on
    x = 0.45 * servo / max(1e-9, float(np.max(np.abs(servo)))) + 0.25 * fall + 1.0 * thud + 0.45 * motor / max(1e-9, float(np.max(np.abs(motor))))
    x += 0.35 * reverb_st(x, "room", -6, loop=False)[:n, 0]
    return one_shot_finish(x, 0.15, -16.0)


def sfx_ground_drone_fire() -> np.ndarray:
    n = int(1.1 * SR())
    single = gunshot("ground_drone_round", "rifle762", int(0.35 * SR()))
    x = np.zeros(n)
    r = rng("sfx:gd_fire")
    for i in range(5):
        place(x, single, (0.004 + i * 0.102 + r.normal(0, 0.002)) * SR(), r.uniform(0.85, 1.0), wrap=False)
    ir = outdoor_ir("gd_fire", 1.0, 0.9)
    wet = synth.fftconv(x, ir)[:n]
    x = x + 0.25 * wet * math.sqrt(float(np.sum(x ** 2)) / float(np.sum(wet ** 2)))
    return one_shot_finish(x, 0.2, -14.5)


def sfx_killstreak_ready() -> np.ndarray:
    r = rng("sfx:killstreak")
    n = int(2.1 * SR())
    t = np.arange(n) / SR()
    st = noise_band(n, r, 300, 3200) * (np.exp(-t / 0.04) * (t < 0.16))
    st = np.tanh(3 * st)
    sq = np.zeros(n)
    m = int(0.012 * SR())
    sq[int(0.16 * SR()):int(0.16 * SR()) + m] = np.sin(TWO_PI * 2200 * np.arange(m) / SR()) * np.hanning(m)
    radio = ffilt(st + sq, bp(350, 3200, 18, 18))
    # spooky guitar sting: D5 power chord then Eb5 (Phrygian half-step), dive at the end
    di = guitar_di(n, [(0.2 * SR(), 0.32, power_chord(0, 1), False, 1.0),
                       (0.56 * SR(), 1.1, power_chord(1, 1), False, 1.0)], "killstreak", wrap=False)
    dive = 2 ** (-np.clip((t - 1.1) / 0.6, 0, 1) * 5 / 12)
    src = np.cumsum(dive) - 1
    di = np.interp(src, np.arange(n), di)
    g = amp(di, drive=1.25, circular=False)
    g /= np.max(np.abs(g))
    organ = organ_chord([62, 63, 69], 1.0, r, 0.3, 0.4, ghost=True)[:, 0]
    org = np.zeros(n)
    place(org, organ / np.max(np.abs(organ)), 0.56 * SR(), 1.0, wrap=False)
    x = 0.5 * radio / np.max(np.abs(radio)) + 1.0 * g + 0.2 * org
    x += 0.5 * reverb_st(x, "cathedral", -8, loop=False)[:n, 0]
    return one_shot_finish(x, 0.35, -15.5)


SFX = [("boost_pad", sfx_boost_pad), ("boost_pickup", sfx_boost_pickup), ("kill_rush", sfx_kill_rush),
       ("skyroad_harden", sfx_skyroad_harden), ("uav_launch", sfx_uav_launch), ("uav_ping", sfx_uav_ping),
       ("fpv_launch", sfx_fpv_launch), ("fpv_buzz", sfx_fpv_buzz), ("fpv_explode", sfx_fpv_explode),
       ("ground_drone_deploy", sfx_ground_drone_deploy), ("ground_drone_fire", sfx_ground_drone_fire),
       ("killstreak_ready", sfx_killstreak_ready)]


def build_sfx() -> None:
    set_sr(48000)
    SPEED_SFX.mkdir(parents=True, exist_ok=True)
    folder_meta = Path(str(SPEED_SFX) + ".meta")
    if not folder_meta.exists():
        dsp.write_asset_meta(SPEED_SFX, is_folder=True)
    for name, fn in SFX:
        x = fn()
        write_wav(SPEED_SFX / f"{name}.wav", x, 48000, meta=True)
    x = read_wav(SPEED_SFX / "fpv_buzz.wav")[1][:, 0]
    print(f"    fpv_buzz seam jump {abs(x[0] - x[-1]):.5f} vs 99.9th-pct step {np.percentile(np.abs(np.diff(x)), 99.9):.5f}")


# ================================================================ ambience (32 kHz mono) =====================
def amb_wind(n: int) -> np.ndarray:
    r = rng("amb:wind")
    t = np.arange(n) / SR()
    gust = 0.55 + 0.45 * synth.loop_lfo(n, [1, 2, 5], r)

    def mag(tt, ff):
        g = np.interp(tt[:, 0], t, gust)[:, None]
        return band_shape(ff, 90 + 120 * g, 900 + 1800 * g, 12, 12) * (0.4 + g)
    w = synth.paint_noise(n, mag, r, nfft=2048, hop=512, circular=True)
    w /= rms(w)
    # haunted metallic whistle: living partials at a tritone-ish pair through a rusty pipe
    wh = np.zeros(n)
    for f, bw, a in ((622.25, 6.0, 1.0), (880.0, 9.0, 0.6), (1244.5, 14.0, 0.3)):
        wh += a * synth.living(n, synth.snap(f, n), bw, r, coherent=0.3)
    wh *= (0.2 + 0.8 * synth.loop_lfo(n, [2, 3], r) ** 2)
    wh /= rms(wh)
    x = w + 0.22 * wh
    return master(x, -21.0, -6.5, loop=True)


def amb_turbine(n: int) -> np.ndarray:
    r = rng("amb:turbine")
    t = np.arange(n) / SR()
    y = synth.iron_slide(n, 73.4, r, roughness=0.55)
    hum = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.5), (3, 0.35), (5, 0.2), (7, 0.12)):
        hum += a * np.sin(TWO_PI * synth.snap(36.7 * k, n) * t)
    blade = 0.5 + 0.5 * np.sin(TWO_PI * synth.snap(4.0, n) * t) ** 8
    swoosh = synth.paint_noise(n, lambda tt, ff: band_shape(ff, 200, 2500, 12, 12), r, circular=True)
    swoosh = swoosh / rms(swoosh) * blade
    x = y / rms(y) + 0.6 * hum / rms(hum) + 0.35 * swoosh
    return master(x, -21.0, -6.5, loop=True)


def amb_creak(n: int, i: int) -> np.ndarray:
    r = rng(f"amb:creak{i}")
    sr = SR()
    t = np.arange(n) / sr
    # stick-slip: a pulse train whose rate glides (the hinge groans), exciting a rusty modal body
    dur = 1.2 + 0.25 * i
    rate = (38 + 25 * i) * (1 + 0.6 * np.sin(math.pi * np.clip(t / dur, 0, 1)) ** 2) * (1 + 0.15 * synth.smooth_random(n, 3, r))
    ph = np.cumsum(rate) / sr
    pulses = np.zeros(n)
    idx = np.where(np.diff(np.floor(ph)) > 0)[0]
    for k in idx:
        if t[k] > dur:
            break
        pulses[k] += r.uniform(0.5, 1.0) * (1 if r.uniform() > 0.1 else -1)
    body = synth.struck(tv(0.25), [310.0, 420.0, 255.0][i], r, synth.IRON_MODES, tau=0.12, mallet_hz=6000, split_hz=(2, 6))
    y = synth.fftconv(pulses, body)[:n]
    rasp = noise_band(n, r, 1200, 5000) * np.convolve(np.abs(pulses), np.hanning(64), "same")
    y = y / rms(y) + 0.25 * rasp / rms(rasp)
    env = synth.smoothstep(t / 0.05) * synth.smoothstep((dur + 0.15 - t) / 0.3)
    y *= env
    y = synth.in_hall(y, -6.0, tail_s=0.0)[:n]
    k = int(0.2 * sr)
    y[-k:] *= np.cos(np.linspace(0, math.pi / 2, k)) ** 2
    return master(y, -17.0, -4.0)


def build_ambience() -> None:
    set_sr(32000)
    for name, fn in (("wind_00", amb_wind), ("turbine_00", amb_turbine)):
        sr0, x0 = read_wav(SOUNDSCAPE / f"{name}.wav")
        assert sr0 == 32000 and x0.shape[1] == 1
        x = fn(len(x0))
        write_wav(SOUNDSCAPE / f"{name}.wav", x, 32000, frames=len(x0))
    for i in range(3):
        sr0, x0 = read_wav(SOUNDSCAPE / f"creak_0{i}.wav")
        x = amb_creak(len(x0), i)
        write_wav(SOUNDSCAPE / f"creak_0{i}.wav", x, 32000, frames=len(x0))
    set_sr(48000)


# ================================================================ manifest ===================================
def update_manifest() -> None:
    path = SOUNDSCAPE / "audio.json"
    data = json.loads(path.read_text())
    for row in data["clips"]:
        sha, pcm, nbytes, ch, rate, frames = wav_hashes(SOUNDSCAPE / row["file"])
        row.update({"sha256": sha, "bytes": nbytes, "pcmSha256": pcm, "channels": ch, "rate": rate, "frames": frames,
                    "source": "tools/speed-audio/build_speed_audio.py:" + row["file"]})
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"  updated {path.relative_to(ROOT)} ({len(data['clips'])} clips)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="music,stings,guns,sfx,ambience")
    a = ap.parse_args()
    parts = set(a.only.split(","))
    if "ambience" in parts:
        print("[ambience]")
        build_ambience()
    if "music" in parts:
        print("[music]")
        build_music()
    if "ambience" in parts or "music" in parts:
        update_manifest()
    if "stings" in parts:
        print("[stings]")
        build_stings()
    if "guns" in parts:
        print("[guns]")
        build_guns()
    if "sfx" in parts:
        print("[sfx]")
        build_sfx()
    out = HERE / "speed_audio_report.json"
    prev = json.loads(out.read_text()) if out.exists() else []
    keep = {r["file"]: r for r in prev}
    for r in REPORT:
        keep[r["file"]] = r
    out.write_text(json.dumps(sorted(keep.values(), key=lambda r: r["file"]), indent=1) + "\n")


if __name__ == "__main__":
    main()
