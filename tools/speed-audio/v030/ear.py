"""Silent listening: contact sheets (waveform + spectrogram), band balance, and an audio-text model as a second opinion.
Nothing here opens a sound device."""
import os, sys
from pathlib import Path
os.environ['HF_HOME'] = '/home/you/ashfall/campaign/speed/v030/audio/cache/hf'; os.environ['HF_HUB_OFFLINE'] = '1'
import numpy as np, soundfile as sf
from scipy import signal as sig
BANDS = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]


def balance(x, sr=48000):
    m = x if x.ndim == 1 else x.mean(1); f, P = sig.welch(m, sr, nperseg=min(8192, len(m)))
    e = np.array([P[(f >= a) & (f < b)].sum() for a, b in BANDS]); return 10*np.log10(e/e.sum()+1e-9)


def sheet(items, out, cols=3, tmax=None, width=520, fmin=40):
    """items: [(title, x)] -> PNG. Log-frequency spectrogram under the waveform."""
    from PIL import Image, ImageDraw
    import matplotlib; cm = matplotlib.colormaps['magma']; H, W = 250, width; rows = (len(items)+cols-1)//cols
    im = Image.new('RGB', (cols*(W+10), rows*(H+26)), (12, 12, 14)); d = ImageDraw.Draw(im)
    for i, (title, x) in enumerate(items):
        m = x if x.ndim == 1 else x.mean(1); m = m[:int(tmax*48000)] if tmax else m; pk = abs(m).max()+1e-9; m = m/max(1, pk); X, Y = (i % cols)*(W+10), (i//cols)*(H+26)
        n = 2048; hop = max(48, len(m)//W); f, t, S = sig.stft(np.r_[m, np.zeros(n)], 48000, nperseg=n, noverlap=max(0, n-hop), boundary='zeros'); S = 20*np.log10(abs(S)+1e-7)
        fy = np.geomspace(fmin, 18000, 180)[::-1]; k = np.clip(np.round(fy/48000*n).astype(int), 0, len(f)-1); tx = np.linspace(0, S.shape[1]-1-n//hop, W).clip(0).astype(int); A = S[k][:, tx]
        A = np.clip((A-A.max()+72)/72, 0, 1); im.paste(Image.fromarray((cm(A)[..., :3]*255).astype(np.uint8)), (X, Y+76))
        d.text((X+4, Y+2), f'{title}  {len(m)/48000:.2f}s pk{20*np.log10(pk):.1f}', fill=(255, 255, 255)); b = np.linspace(0, len(m), W+1).astype(int)
        for w in range(W):
            s = m[b[w]:max(b[w]+1, b[w+1])]; d.line([(X+w, Y+45-28*float(s.max())), (X+w, Y+45-28*float(s.min()))], fill=(190, 255, 60))
        for fr in (100, 1000, 10000): y = Y+76+int(np.argmin(abs(fy-fr))); d.line([(X, y), (X+5, y)], fill=(255, 255, 255)); d.text((X+7, y-6), {100: '100', 1000: '1k', 10000: '10k'}[fr], fill=(210, 210, 210))
    im.save(out); return out


_M = None
def clap(sounds, prompts):
    """Cosine similarity of each sound (list of arrays at 48 kHz) with each prompt."""
    global _M
    import torch, glob
    from transformers import ClapModel, ClapProcessor
    if _M is None:
        p = glob.glob(os.environ['HF_HOME']+'/hub/models--laion--larger_clap_music_and_speech/snapshots/*')[0]; _M = ClapModel.from_pretrained(p).eval(), ClapProcessor.from_pretrained(p)
    m, pr = _M; torch.set_num_threads(4)
    with torch.no_grad():
        t = pr(text=prompts, return_tensors='pt', padding=True); T = m.get_text_features(**t); T = getattr(T, 'pooler_output', T); T = T/T.norm(dim=-1, keepdim=True); out = []
        for x in sounds:
            x = x if x.ndim == 1 else x.mean(1); a = pr(audio=np.asarray(x, np.float32), sampling_rate=48000, return_tensors='pt'); A = m.get_audio_features(**a); A = getattr(A, 'pooler_output', A); A = A/A.norm(dim=-1, keepdim=True); out.append((A@T.T)[0].numpy())
    return np.array(out)
