"""DSP building blocks for the FALLKEEPER cue bank, second pass (SOUND2).

Everything is numpy, deterministic (every random source is seeded from a name) and built from four families
so the bank sounds like one world:

* struck():      modal bodies (stone and glass) with split "doublet" modes that beat slowly, as real bars do.
* living():      sustained partials as narrow noise bands around an exact centre line: a held, bowed or sung
                 tone that is never a static oscillator. Periodic over the buffer, so loops are seamless.
* paint_noise(): noise whose spectrum is painted over time (breath, wind, crumble, the reverb tail).
* hall_ir():     one synthesized stone hall (early reflections off far walls, a long dark tail) that every cue
                 is sent into, in the tool, so the run time pays nothing for the space.
"""

from __future__ import annotations

import hashlib
import math
from typing import Callable, Iterable, List, Sequence, Tuple

import numpy as np

SR = 32000
TWO_PI = 2.0 * math.pi

# ---------------------------------------------------------------- scale ---------------------------------------
D3_HZ = 440.0 * 2.0 ** (-19.0 / 12.0)          # 146.832 Hz, ladder degree 0
DORIAN_SEMIS = [0, 2, 3, 5, 7, 9, 10]          # D E F G A B C
NOTE_NAMES = ["D", "E", "F", "G", "A", "B", "C"]
PENTA_STEPS = [0, 1, 3, 4, 6]                  # D E G A C as Dorian steps


def dorian_semis(degree: int) -> int:
    o, s = divmod(degree, 7)
    return 12 * o + DORIAN_SEMIS[s]


def dorian_hz(degree: int) -> float:
    """Degree 0 = D3. Negative and large degrees continue the mode."""
    return D3_HZ * 2.0 ** (dorian_semis(degree) / 12.0)


def dorian_name(degree: int) -> str:
    o, s = divmod(degree, 7)
    octave = 3 + o + (1 if s == 6 else 0)      # C belongs to the next octave number
    return f"{NOTE_NAMES[s]}{octave}"


def penta_degrees(first_octave_degree: int, count: int) -> List[int]:
    """Dorian degrees of the pentatonic subset D E G A C starting at a D."""
    out: List[int] = []
    o = 0
    while len(out) < count:
        for s in PENTA_STEPS:
            if len(out) < count:
                out.append(first_octave_degree + 7 * o + s)
        o += 1
    return out


# ---------------------------------------------------------------- basics --------------------------------------
def rng_for(name: str) -> np.random.Generator:
    seed = int.from_bytes(hashlib.sha256(("sound2:" + name).encode()).digest()[:8], "little")
    return np.random.default_rng(seed)


def tvec(dur_s: float) -> np.ndarray:
    return np.arange(int(round(dur_s * SR)), dtype=np.float64) / SR


def good_size(n: int) -> int:
    best = 1 << (max(1, n) - 1).bit_length()
    p5 = 1
    while p5 < 2 * n:
        p35 = p5
        while p35 < 2 * n:
            p = p35
            while p < n:
                p *= 2
            best = min(best, p)
            p35 *= 3
        p5 *= 5
    return best


def fftconv(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    n = len(x) + len(h) - 1
    m = good_size(n)
    return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]


def circconv(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Circular convolution: a periodic x through h; h longer than x is folded, so loops stay seamless."""
    n = len(x)
    hf = np.zeros(n)
    for i in range(0, len(h), n):
        seg = h[i:i + n]
        hf[:len(seg)] += seg
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(hf), n)


def smoothstep(u: np.ndarray) -> np.ndarray:
    u = np.clip(u, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def ramp(t: np.ndarray, t0: float, t1: float) -> np.ndarray:
    """0 before t0, smooth rise to 1 at t1."""
    if t1 <= t0:
        return (t >= t0).astype(np.float64)
    return smoothstep((t - t0) / (t1 - t0))


def db(x: float) -> float:
    return 10.0 ** (x / 20.0)


def smooth_random(n: int, cutoff_hz: float, rng: np.random.Generator) -> np.ndarray:
    """Band-limited random curve (periodic over n), mean 0, std 1."""
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    k = freqs <= cutoff_hz * 2.5
    k[0] = False
    spec = np.zeros(len(freqs), dtype=np.complex128)
    w = np.exp(-0.5 * (freqs[k] / max(1e-6, cutoff_hz)) ** 2)
    spec[k] = w * (rng.standard_normal(k.sum()) + 1j * rng.standard_normal(k.sum()))
    if not np.any(k):
        return np.zeros(n)
    y = np.fft.irfft(spec, n)
    s = float(np.std(y))
    return y / s if s > 1e-12 else y


def loop_lfo(n: int, cycles: Sequence[int], rng: np.random.Generator, weights: Sequence[float] | None = None) -> np.ndarray:
    """Sum of sines with whole cycles per buffer (periodic), normalized to peak 1."""
    t = np.arange(n) / n
    y = np.zeros(n)
    weights = weights or [1.0] * len(cycles)
    for c, w in zip(cycles, weights):
        y += w * np.sin(TWO_PI * c * t + rng.uniform(0, TWO_PI))
    return y / max(1e-9, float(np.max(np.abs(y))))


def snap(hz: float, n: int) -> float:
    """Nearest frequency with a whole number of cycles in n samples."""
    df = SR / n
    return max(1, round(hz / df)) * df


# ---------------------------------------------------------------- living partials ----------------------------
def living(n: int, f: float, bw_hz: float, rng: np.random.Generator, coherent: float = 0.7,
           periodic: bool = True) -> np.ndarray:
    """A partial that lives: an exact line at f plus a narrow random band around it (bandwidth ~bw_hz).

    The band gives slow, natural wander of amplitude and phase (bow, breath, voice). Output RMS is that of
    a unit sine. With periodic=True, f must already be snapped to the buffer (snap())."""
    t = np.arange(n) / SR
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    df = SR / n
    sigma = max(bw_hz / df, 0.75)
    k0 = f / df
    lo = max(1, int(math.floor(k0 - 4 * sigma)))
    hi = min(len(freqs) - 1, int(math.ceil(k0 + 4 * sigma)))
    spec = np.zeros(len(freqs), dtype=np.complex128)
    ks = np.arange(lo, hi + 1)
    g = np.exp(-0.5 * ((ks - k0) / sigma) ** 2)
    spec[ks] = g * (rng.standard_normal(len(ks)) + 1j * rng.standard_normal(len(ks)))
    band = np.fft.irfft(spec, n)
    bs = float(np.std(band))
    band = band / bs if bs > 1e-12 else band
    line = math.sqrt(2.0) * np.sin(TWO_PI * f * t + rng.uniform(0, TWO_PI))
    c = float(np.clip(coherent, 0.0, 1.0))
    y = c * line + math.sqrt(max(0.0, 1.0 - c * c)) * band
    return y / math.sqrt(2.0)


# ---------------------------------------------------------------- painted noise -------------------------------
def paint_noise(n: int, mag_fn: Callable[[np.ndarray, np.ndarray], np.ndarray], rng: np.random.Generator,
                nfft: int = 1024, hop: int = 256, circular: bool = False) -> np.ndarray:
    """Noise with a time-varying magnitude spectrum: mag_fn(frame_times[F,1], freqs[1,K]) -> [F, K]."""
    win = np.hanning(nfft + 1)[:-1]
    freqs = np.fft.rfftfreq(nfft, 1.0 / SR)
    if circular:
        frames = int(math.ceil(n / hop))
        starts = np.arange(frames) * hop
    else:
        frames = int(math.ceil((n + nfft) / hop)) + 1
        starts = np.arange(frames) * hop - nfft
    centres = (starts + nfft / 2) / SR
    if circular:
        centres = np.mod(centres, n / SR)
    mag = np.asarray(mag_fn(centres[:, None], freqs[None, :]), dtype=np.float64)
    if mag.ndim == 1:
        mag = np.broadcast_to(mag[None, :], (frames, len(freqs)))
    phase = rng.uniform(0, TWO_PI, size=(frames, len(freqs)))
    blocks = np.fft.irfft(mag * np.exp(1j * phase), nfft, axis=1) * win[None, :]
    if circular:
        out = np.zeros(n)
        idx = (starts[:, None] + np.arange(nfft)[None, :]) % n
        np.add.at(out, idx.ravel(), blocks.ravel())
    else:
        out = np.zeros(frames * hop + 3 * nfft)
        idx = starts[:, None] + nfft + np.arange(nfft)[None, :]
        np.add.at(out, idx.ravel(), blocks.ravel())
        out = out[nfft:nfft + n]
    norm = math.sqrt(float(np.sum(win ** 2)) / hop / nfft)
    return out / norm


def band_shape(freqs: np.ndarray, lo: float, hi: float, slope_lo: float = 12.0, slope_hi: float = 12.0) -> np.ndarray:
    """Smooth band-pass magnitude with dB/octave skirts (no brick walls)."""
    f = np.maximum(freqs, 1.0)
    g_lo = 1.0 / np.sqrt(1.0 + (lo / f) ** (2.0 * slope_lo / 6.02))
    g_hi = 1.0 / np.sqrt(1.0 + (f / hi) ** (2.0 * slope_hi / 6.02))
    return g_lo * g_hi


def resonance(freqs: np.ndarray, fc, bw) -> np.ndarray:
    """Magnitude of a two-pole resonance (peak 1 at fc). fc and bw may be arrays that broadcast."""
    f = np.maximum(freqs, 1.0)
    return 1.0 / np.sqrt(1.0 + ((f * f - fc * fc) / (f * bw)) ** 2)


# ---------------------------------------------------------------- vowels / voice ------------------------------
VOWELS = {
    # (formant Hz, bandwidth Hz, weight)
    "u": [(310, 70, 1.0), (870, 100, 0.45), (2250, 160, 0.10), (3000, 220, 0.04)],
    "o": [(440, 80, 1.0), (820, 90, 0.70), (2600, 160, 0.12), (3100, 220, 0.05)],
    "a": [(700, 110, 1.0), (1150, 120, 0.75), (2550, 170, 0.22), (3300, 250, 0.08)],
    "m": [(260, 60, 1.0), (1050, 200, 0.10), (2200, 260, 0.03)],
    "h": [(600, 400, 0.6), (1500, 600, 0.6), (2800, 900, 0.5), (4200, 1400, 0.35)],
}


def vowel_gain(freqs: np.ndarray, vowel: str) -> np.ndarray:
    g = np.zeros_like(np.asarray(freqs, dtype=np.float64))
    for fc, bw, w in VOWELS[vowel]:
        g = g + w * resonance(freqs, fc, bw)
    return g + 0.004


def voice(t: np.ndarray, f_inst: np.ndarray, rng: np.random.Generator, vowel_a: str = "u", vowel_b: str | None = None,
          mix_b: np.ndarray | float = 0.0, vib_rate: float = 5.1, vib_cents: float = 14.0, vib_delay: float = 0.25,
          jitter_cents: float = 4.0, tilt_db_oct: float = -7.0, breath: float = 0.05, fmax: float = 5200.0) -> np.ndarray:
    """A sung voice by additive synthesis: every harmonic is weighted by the vowel envelope at its own
    instantaneous frequency, so glides and vowel changes need no filters. Peak-normalized to ~1."""
    n = len(t)
    rate = vib_rate * (1.0 + 0.04 * smooth_random(n, 0.4, rng))
    vib = vib_cents * np.sin(TWO_PI * np.cumsum(rate) / SR + rng.uniform(0, TWO_PI))
    vib *= ramp(t, vib_delay * 0.3, vib_delay + 0.35)
    jit = jitter_cents * smooth_random(n, 5.0, rng)
    f = f_inst * 2.0 ** ((vib + jit) / 1200.0)
    phase = TWO_PI * np.cumsum(f) / SR + rng.uniform(0, TWO_PI)
    mb = np.broadcast_to(np.asarray(mix_b, dtype=np.float64), (n,))
    out = np.zeros(n)
    kmax = int(fmax / max(30.0, float(np.min(f_inst))))
    shimmer = 1.0 + 0.06 * smooth_random(n, 3.0, rng)
    for k in range(1, max(2, kmax) + 1):
        fk = k * f
        if float(np.min(fk)) > fmax:
            break
        ga = vowel_gain(fk, vowel_a)
        g = ga if vowel_b is None else (1.0 - mb) * ga + mb * vowel_gain(fk, vowel_b)
        g = g * (k ** (tilt_db_oct / 6.02)) * (fk < fmax)
        out += g * np.sin(k * phase)
    out *= shimmer
    if breath > 0.0:
        def mag(tt, ff):
            v = vowel_gain(ff, vowel_a) * band_shape(ff, 400, 6000, 6, 12)
            return np.broadcast_to(v, (tt.shape[0], ff.shape[1]))
        nz = paint_noise(n, mag, rng)
        nz *= 0.55 + 0.45 * np.cos(phase)
        out += breath * nz / max(1e-9, float(np.std(nz))) * float(np.std(out))
    return out / max(1e-9, float(np.max(np.abs(out))))


# ---------------------------------------------------------------- struck bodies -------------------------------
# (ratio, amplitude, decay seconds at the fundamental's scale)
GLASS_MODES = [(1.0, 1.0, 1.00), (2.0, 0.30, 0.55), (2.756, 0.08, 0.12), (4.0, 0.05, 0.20),
               (5.404, 0.04, 0.06), (8.933, 0.025, 0.03), (13.34, 0.015, 0.015)]
STONE_MODES = [(1.0, 1.0, 1.00), (2.0, 0.20, 0.42), (2.756, 0.20, 0.14), (3.0, 0.10, 0.20),
               (5.404, 0.13, 0.05), (6.0, 0.04, 0.08), (8.933, 0.09, 0.022), (13.34, 0.05, 0.012)]


def struck(t: np.ndarray, f0: float, rng: np.random.Generator, modes=GLASS_MODES, tau: float = 1.0,
           mallet_hz: float = 4000.0, split_hz: Tuple[float, float] = (0.25, 1.1), contact_s: float = 0.0008,
           tick: float = 0.0, tick_band: Tuple[float, float] = (2000.0, 9000.0)) -> np.ndarray:
    """A struck modal body. Each mode is a doublet (two lines a fraction of a hertz apart) so the ring beats
    slowly instead of sitting still. mallet_hz rolls off the modes a soft mallet cannot excite."""
    y = np.zeros_like(t)
    for ratio, amp, dec in modes:
        f = f0 * ratio * (1.0 + rng.normal(0.0, 0.0015) * (ratio > 1.01))
        if f >= SR * 0.45:
            continue
        a = amp / (1.0 + (f / mallet_hz) ** 2)
        split = rng.uniform(*split_hz) * (1.0 + 0.4 * math.log2(max(1.0, ratio)))
        env = np.exp(-t / max(1e-4, tau * dec))
        w = rng.uniform(0.68, 0.85)
        # Weighted so the doublet's centre of gravity is exactly f: the beat moves, the pitch does not.
        y += a * env * (w * np.sin(TWO_PI * (f - split * (1 - w)) * t) + (1 - w) * np.sin(TWO_PI * (f + split * w) * t))
    y *= 1.0 - np.exp(-t / max(1e-5, contact_s))
    if tick > 0.0:
        n_t = min(len(t), int(0.012 * SR))
        nz = rng.standard_normal(n_t)

        def mag(tt, ff):
            return np.broadcast_to(band_shape(ff, tick_band[0], tick_band[1], 12, 18), (tt.shape[0], ff.shape[1]))
        burst = paint_noise(n_t, mag, rng, nfft=128, hop=32)
        burst *= np.exp(-np.arange(n_t) / (0.0018 * SR))
        y[:n_t] += tick * burst / max(1e-9, float(np.max(np.abs(burst)))) * float(np.max(np.abs(y)) + 1e-9)
    return y


# ---------------------------------------------------------------- space ---------------------------------------
_HALL_CACHE: dict = {}
# SOUND4: one-shots are rendered twice, with the hall at full and at zero; the tail file is the difference, so the
# run time can play more or less of the hall by place and enclosure. The dry parts are identical in both renders.
HALL_WET = [1.0]

# Reverberation time by frequency: long at the bottom, dark at the top. A big chalk-stone shaft.
HALL_RT = [(40, 4.0), (125, 4.6), (250, 4.8), (500, 4.3), (1000, 3.3), (2000, 2.2), (4000, 1.25), (8000, 0.6), (16000, 0.3)]
# Early reflections off distant walls: (seconds, gain, darkness cutoff Hz). The last two are the far wall.
HALL_ER = [(0.029, 0.42, 9000), (0.043, 0.36, 7500), (0.061, 0.33, 6500), (0.083, 0.28, 5200), (0.109, 0.24, 4300),
           (0.141, 0.20, 3600), (0.178, 0.16, 3000), (0.226, 0.12, 2500), (0.371, 0.085, 1700), (0.583, 0.05, 1300)]


def hall_ir(length_s: float = 4.6) -> np.ndarray:
    """The one stone hall every cue lives in. Unit energy; wet only (no direct sound)."""
    key = round(length_s, 3)
    if key in _HALL_CACHE:
        return _HALL_CACHE[key]
    rng = rng_for("hall")
    n = int(length_s * SR)
    lf = np.log([p[0] for p in HALL_RT])
    rts = np.array([p[1] for p in HALL_RT])
    predelay = 0.024

    def mag(tt, ff):
        rt = np.interp(np.log(np.maximum(ff, 20.0)), lf, rts)
        tail_t = np.maximum(0.0, tt - predelay)
        build = 1.0 - np.exp(-tail_t / 0.055)
        return build * np.exp(-6.9078 * tail_t / rt) * (tt > predelay)
    tail = paint_noise(n, mag, rng, nfft=1024, hop=128)
    tail /= math.sqrt(float(np.sum(tail ** 2)))

    er = np.zeros(n)
    for (ts, g, fc) in HALL_ER:
        for sub in range(3):
            i0 = int((ts + rng.uniform(-0.0015, 0.0015)) * SR)
            if i0 >= n - 400:
                continue
            klen = 256
            k = np.exp(-np.arange(klen) * (TWO_PI * fc / SR))
            k /= np.sum(k)
            er[i0:i0 + klen] += g * rng.uniform(0.45, 1.0) * (1 if rng.uniform() > 0.3 else -1) * k * (fc / 3000.0) ** 0.5
    er_e = float(np.sum(er ** 2))
    if er_e > 0:
        er *= math.sqrt(0.30 / er_e)
    ir = tail + er
    ir /= math.sqrt(float(np.sum(ir ** 2)))
    fade = int(0.3 * SR)
    ir[-fade:] *= np.cos(np.linspace(0, math.pi / 2, fade)) ** 2
    _HALL_CACHE[key] = ir
    return ir


def in_hall(dry: np.ndarray, send_db: float, tail_s: float = 2.6, loop: bool = False,
            dark_hz: float | None = None, wet_hp_hz: float | None = None) -> np.ndarray:
    """Dry plus its reflection in the hall. send_db is the wet/dry ENERGY ratio of this sound (a dark IR has
    far more than unit gain at low-mid partials, so a plain send would drown tonal cues). One-shots grow by
    tail_s; loops wrap around."""
    ir = hall_ir()
    if dark_hz is not None:
        n = good_size(len(ir))
        fr = np.fft.rfftfreq(n, 1.0 / SR)
        ir = np.fft.irfft(np.fft.rfft(ir, n) * band_shape(fr, 20, dark_hz, 6, 12), n)[:len(ir)]
    if wet_hp_hz is not None:   # SOUND3: keep a heavy low thud out of the hall's 5 s low tail
        n = good_size(len(ir))
        fr = np.fft.rfftfreq(n, 1.0 / SR)
        ir = np.fft.irfft(np.fft.rfft(ir, n) * band_shape(fr, wet_hp_hz, SR, 18, 0.0001), n)[:len(ir)]
    if loop:
        wet = circconv(dry, ir)
        out_dry = dry
    else:
        out_dry = dry.copy()
        nf = min(len(dry) // 4, int(0.08 * SR))
        out_dry[-nf:] *= np.cos(np.linspace(0, math.pi / 2, nf)) ** 2
        wet = fftconv(out_dry, ir)[: len(dry) + int(tail_s * SR)]
        out_dry = np.concatenate([out_dry, np.zeros(len(wet) - len(dry))])
    e_dry = float(np.sum(dry * dry))
    e_wet = float(np.sum(wet * wet))
    g = math.sqrt(e_dry * 10.0 ** (send_db / 10.0) / max(e_wet, 1e-20))
    if not loop:
        g *= HALL_WET[0]
    return out_dry + g * wet


# ---------------------------------------------------------------- finishing -----------------------------------
def finish_one_shot(x: np.ndarray, end_floor_db: float = -62.0, min_len_s: float = 0.2, max_len_s: float | None = None,
                    fade_s: float = 0.25) -> np.ndarray:
    """Trim a one-shot where its tail has fallen to end_floor_db below the peak, then fade (never a cut)."""
    peak = float(np.max(np.abs(x))) + 1e-12
    w = int(0.02 * SR)
    env = np.sqrt(np.convolve(x * x, np.ones(w) / w, "same"))
    above = np.where(env > peak * db(end_floor_db))[0]
    end = int(above[-1]) if len(above) else len(x)
    end = max(end, int(min_len_s * SR))
    if max_len_s is not None:
        end = min(end, int(max_len_s * SR))
    end = min(len(x), end + int(0.05 * SR))
    y = x[:end].copy()
    nf = min(int(fade_s * SR), end // 3)
    y[-nf:] *= np.cos(np.linspace(0, math.pi / 2, nf)) ** 2
    n_in = int(0.0015 * SR)
    y[:n_in] *= np.sin(np.linspace(0, math.pi / 2, n_in)) ** 2
    return y


def highpass_fft(x: np.ndarray, fc: float, order_db_oct: float = 12.0) -> np.ndarray:
    n = good_size(len(x))
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(x, n) * band_shape(fr, fc, SR, order_db_oct, 0.0001), n)[: len(x)]


def lowpass_fft(x: np.ndarray, fc: float, order_db_oct: float = 12.0, circular: bool = False) -> np.ndarray:
    n = len(x) if circular else good_size(len(x) + 2048)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    return np.fft.irfft(np.fft.rfft(x, n) * band_shape(fr, 1.0, fc, 0.0001, order_db_oct), n)[: len(x)]


def grains(n: int, times: Iterable[float], rng: np.random.Generator, band: Tuple[float, float], dur_s: Tuple[float, float],
           amp_fn: Callable[[float], float], q: float = 4.0, modal: bool = True) -> np.ndarray:
    """Granular debris: every grain is a tiny body (a few damped resonances) or a dusty noise puff."""
    y = np.zeros(n)
    for tm in times:
        i0 = int(tm * SR)
        if i0 >= n:
            continue
        d = rng.uniform(*dur_s)
        m = min(n - i0, int(d * SR * 5))
        if m <= 8:
            continue
        tt = np.arange(m) / SR
        a = amp_fn(tm) * rng.uniform(0.4, 1.0)
        if modal:
            g = np.zeros(m)
            for _ in range(3):
                f = math.exp(rng.uniform(math.log(band[0]), math.log(band[1])))
                g += rng.uniform(0.3, 1.0) * np.exp(-tt / (d * rng.uniform(0.5, 1.0))) * np.sin(TWO_PI * f * tt + rng.uniform(0, TWO_PI))
            g *= 1.0 - np.exp(-tt / 0.0002)
        else:
            nz = rng.standard_normal(m)
            fc = math.exp(rng.uniform(math.log(band[0]), math.log(band[1])))
            nn = good_size(m)
            fr = np.fft.rfftfreq(nn, 1.0 / SR)
            nz = np.fft.irfft(np.fft.rfft(nz, nn) * resonance(fr, fc, fc / q), nn)[:m]
            g = nz * np.exp(-tt / d) * (1.0 - np.exp(-tt / 0.0006))
        g /= max(1e-9, float(np.max(np.abs(g))))
        y[i0:i0 + m] += a * g
    return y


def poisson_times(rng: np.random.Generator, t0: float, t1: float, rate_fn: Callable[[float], float], max_rate: float) -> List[float]:
    out: List[float] = []
    t = t0
    while True:
        t += rng.exponential(1.0 / max_rate)
        if t >= t1:
            return out
        if rng.uniform() < rate_fn(t) / max_rate:
            out.append(t)


def limit_gain(x: np.ndarray, ceiling_db: float, look_s: float = 0.0025) -> np.ndarray:
    """The gain curve limit() applies, so a dry/tail pair can share it."""
    y = limit(x, ceiling_db, look_s)
    g = np.ones_like(x)
    nz = np.abs(x) > 1e-12
    g[nz] = y[nz] / x[nz]
    return np.clip(g, 0.0, 1.0)


def limit(x: np.ndarray, ceiling_db: float, look_s: float = 0.0025) -> np.ndarray:
    """Look-ahead peak limiter for short transients (a crack, a slap): gain dips symmetrically around each peak
    over +-look_s, never above what the peak needs. No recursion, no overshoot."""
    from numpy.lib.stride_tricks import sliding_window_view
    ceiling = db(ceiling_db)
    L = max(1, int(look_s * SR))
    y = x.copy()
    for _ in range(3):
        need = np.minimum(1.0, ceiling / np.maximum(np.abs(y), 1e-12))
        if float(np.min(need)) >= 0.9999:
            break
        pad = np.concatenate([np.ones(L), need, np.ones(L)])
        g = sliding_window_view(pad, 2 * L + 1).min(axis=1)
        w = np.hanning(2 * L + 3)[1:-1]
        w /= np.sum(w)
        g = np.convolve(np.concatenate([np.ones(L), g, np.ones(L)]), w, "valid")
        y = y * np.minimum(g, 1.0)
    return y


# ---------------------------------------------------------------- iron (SOUND3) -------------------------------
def _et(semis: float) -> float:
    return 2.0 ** (semis / 12.0)


# Tuned iron: the strong modes sit on equal-tempered in-key intervals above the root (octave, octave + fourth,
# octave + fifth, octave + minor seventh, two octaves, + minor third, + fourth, + fifth, + minor seventh, three
# octaves, + second). Struck on D or A every partial is in D Dorian, so iron sounds like a dark suspended chord.
# (ratio, amplitude, decay at the root's scale)
IRON_MODES = [(1.0, 1.0, 1.0), (2.0, 0.55, 0.80), (2 * _et(5), 0.30, 0.50), (2 * _et(7), 0.42, 0.60),
              (2 * _et(10), 0.20, 0.38), (4.0, 0.30, 0.42), (4 * _et(3), 0.16, 0.28), (4 * _et(5), 0.14, 0.24),
              (4 * _et(7), 0.12, 0.20), (4 * _et(10), 0.07, 0.14), (8.0, 0.06, 0.10), (8 * _et(2), 0.04, 0.07)]
# For a loop pitched onto every pentatonic root: only octaves, fourths and fifths, which stay in mode on D E G A C.
IRON_SLIDE_MODES = [(1.0, 1.0), (2.0, 0.6), (2 * _et(5), 0.28), (2 * _et(7), 0.45), (4.0, 0.25), (4 * _et(5), 0.12),
                    (4 * _et(7), 0.16), (8.0, 0.05)]


def iron(t: np.ndarray, f0: float, rng: np.random.Generator, tau: float = 1.6, mallet_hz: float = 2500.0,
         clank: float = 0.5, mass: float = 0.6, split_hz: Tuple[float, float] = (0.8, 3.2), modes=None) -> np.ndarray:
    """Struck iron: tuned modes that beat a little faster than glass, a burst of short untuned attack modes (the
    metal of it, gone in tens of milliseconds) and a low thump of mass. Peak about 1."""
    y = struck(t, f0, rng, modes or IRON_MODES, tau=tau, mallet_hz=mallet_hz, split_hz=split_hz, contact_s=0.0004,
               tick=0.25 * clank, tick_band=(1500.0, 8000.0))
    y /= max(1e-9, float(np.max(np.abs(y))))
    if clank > 0.0:
        n = min(len(t), int(0.12 * SR))
        tc = t[:n]
        c = np.zeros(n)
        for _ in range(14):
            r = math.exp(rng.uniform(math.log(3.2), math.log(19.0)))
            f = f0 * r
            if f > SR * 0.45:
                continue
            c += rng.uniform(0.3, 1.0) * np.exp(-tc / rng.uniform(0.006, 0.035)) * np.sin(TWO_PI * f * tc + rng.uniform(0, TWO_PI))
        c /= max(1e-9, float(np.max(np.abs(c))))
        y[:n] += 0.35 * clank * c * (1.0 - np.exp(-tc / 0.0003))
    if mass > 0.0:
        fm = 60.0 + 40.0 * np.exp(-t / 0.02)
        ph = TWO_PI * np.cumsum(fm) / SR
        y += 0.45 * mass * (np.sin(ph) + 0.4 * np.sin(2 * ph)) * (1.0 - np.exp(-t / 0.001)) * np.exp(-t / 0.07)
    return y


def iron_slide(n: int, f0: float, rng: np.random.Generator, roughness: float = 0.5, periodic: bool = True) -> np.ndarray:
    """Iron sliding under load: friction noise exciting the tuned slide modes, so the scrape sings on its note.
    Each mode is a wide living band (noise-excited resonance) with a little coherent line under it."""
    if periodic:
        f0 = snap(f0, n)
    y = np.zeros(n)
    for ratio, a in IRON_SLIDE_MODES:
        fk = f0 * ratio
        if fk > 7500:
            break
        bw = 3.0 + 6.0 * roughness + 0.004 * fk
        y += a * living(n, snap(fk, n) if periodic else fk, bw, rng, coherent=0.45 - 0.2 * roughness, periodic=periodic)
    return y
