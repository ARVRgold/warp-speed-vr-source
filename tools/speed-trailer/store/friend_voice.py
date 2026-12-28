"""The one line a friend says in the film (VOICE CHAT BUILT IN): "Get up! One more!", as it sounds over voice chat: a plain human voice, close to its microphone.
Speech: Kokoro-82M v1.0 (Apache-2.0), run on this computer; a blend of two stock voices, nobody real is imitated.
tools/speed-audio/v030/sfx_run.sh tools/speed-trailer/store/friend_voice.py [name]   writes every candidate to deliverables/trailer-055/voice/, and with a name that one as friend_up.wav"""
import math, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MODELS = "/home/you/Documents/lens_design/competition_pitch_xtech_20261030/opus_motion_revision/voice_models/"
OUT = ROOT + "/deliverables/trailer-055/voice/"
SR = 48000
CAST = {  # blend, pace, semitones up
    "puck": ((("am_puck", .7), ("am_fenrir", .3)), 1.12, 1.0),
    "shout": ((("am_puck", .85), ("am_fenrir", .15)), 1.2, 2.5),   # in the film: puck, higher and quicker
    "fenrir": ((("am_fenrir", .7), ("am_michael", .3)), 1.1, 1.5),
    "bella": ((("af_bella", .7), ("af_sky", .3)), 1.1, .5),
    "eric": ((("am_eric", .6), ("am_puck", .4)), 1.15, 2.0),
}


def trimmed(x):
    e = np.convolve(x ** 2, np.ones(480) / 480, "same") ** .5
    k = np.nonzero(e > .03 * e.max())[0]
    return x[max(0, k[0] - 240):k[-1] + 1200]


def said(kokoro, text, mix, pace, up):
    style = sum(kokoro.get_voice_style(v) * w for v, w in mix)
    r = 2 ** (up / 12)
    x, sr = kokoro.create(text, voice=style, speed=pace / r, lang="en-us")
    g = math.gcd(SR, sr)
    x = resample_poly(x, SR // g, sr // g)
    return trimmed(resample_poly(x, 1000, round(1000 * r)).astype(np.float32))


def chat(x):
    """A headset's microphone: no bass, no air, pressed together, a little hot."""
    x = sosfilt(butter(2, [190, 6800], "band", fs=SR, output="sos"), x)
    x = x + .5 * sosfilt(butter(2, [1800, 4200], "band", fs=SR, output="sos"), x)
    e = np.sqrt(np.convolve(x ** 2, np.ones(960) / 960, "same")) + 1e-5
    x = x * (np.maximum(e, .05 * e.max()) / e.max()) ** -.6
    return np.tanh(2.2 * x / np.abs(x).max()).astype(np.float32)


if __name__ == "__main__":
    from kokoro_onnx import Kokoro
    k = Kokoro(MODELS + "kokoro-v1.0.onnx", MODELS + "voices-v1.0.bin")
    os.makedirs(OUT, exist_ok=True)
    for name, (mix, pace, up) in CAST.items():
        a, b = said(k, "Get up!", mix, pace, up), said(k, "One more!", mix, pace, up)
        x = chat(np.concatenate([a, np.zeros(int(.05 * SR), np.float32), b]))
        if name == "shout":  # the room around the friend, so that the voice does not lie dry on the song
            x = np.concatenate([x, np.zeros(int(.12 * SR), np.float32)])
            for ms, g in ((23, .22), (41, .15), (67, .09)):
                d = int(ms * SR / 1000)
                x[d:] += g * x[:-d].copy()
        x *= .9 / np.abs(x).max()
        sf.write(f"{OUT}{name}.wav", x, SR)
        print(f"{name:8} {len(x) / SR:.2f} s ({len(a) / SR:.2f} + {len(b) / SR:.2f})")
        if name in sys.argv[1:]:
            sf.write(OUT + "friend_up.wav", x, SR)
