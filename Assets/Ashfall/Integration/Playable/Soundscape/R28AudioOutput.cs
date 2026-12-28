#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Soundscape
{
    // One final mix gain preserves the established shot/reverb/glide/pod balance.
    // A stereo-linked peak limiter ramps gain smoothly across each DSP block so
    // transitions never introduce block-rate zipper buzzing, while clamping every
    // frame strictly at Ceiling. Release is 80 ms.
    [DisallowMultipleComponent]
    public sealed class R28AudioOutput : MonoBehaviour
    {
        public const float MixGain = 1.4125375f; // +3 dB
        public const float Ceiling = .84139514f; // -1.5 dBFS, true-peak headroom
        float envelope = 1;
        volatile int rate = 48000;
        void OnEnable()
        {
            RefreshRate(false);
            envelope = 1;
            UnityEngine.AudioSettings.OnAudioConfigurationChanged += RefreshRate;
        }
        void OnDisable()
        {
            UnityEngine.AudioSettings.OnAudioConfigurationChanged -= RefreshRate;
        }
        void RefreshRate(bool deviceChanged)
        {
            int current = UnityEngine.AudioSettings.outputSampleRate;
            if (current > 0) rate = current;
        }
        void OnAudioFilterRead(float[] data, int channels)
        {
            if (channels < 1 || data.Length == 0) return;
            int frames = data.Length / channels;
            if (frames < 1) return;
            float peak = 0;
            for (int i = 0; i < data.Length; i++)
            {
                float sample = data[i];
                if (float.IsNaN(sample) || float.IsInfinity(sample)) sample = 0;
                float boosted = sample * MixGain;
                data[i] = boosted;
                peak = Math.Max(peak, Math.Abs(boosted));
            }
            float target = peak > Ceiling ? Ceiling / peak : 1;
            float release = (float)Math.Exp(-(double)frames / Math.Max(1, rate) / .08);
            float start = envelope;
            float end = Math.Min(target, 1 - (1 - start) * release);
            envelope = end;
            float inv = frames > 1 ? 1f / (frames - 1) : 0f;
            for (int f = 0; f < frames; f++)
            {
                int baseIndex = f * channels;
                float framePeak = 0;
                for (int c = 0; c < channels; c++)
                    framePeak = Math.Max(framePeak, Math.Abs(data[baseIndex + c]));
                float gain = frames > 1 ? start + (end - start) * (f * inv) : end;
                if (framePeak * gain > Ceiling) gain = Ceiling / framePeak;
                for (int c = 0; c < channels; c++) data[baseIndex + c] *= gain;
            }
        }
    }
}
#endif
