#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.AudioTraversal;

namespace Ashfall.Integration.Playable.Speed
{
    internal enum SkyjackVoice { Pluck, Harp, Piano, Organ, Bell, Horn, Kick, Snare, Hat, Crash, Sour, Zap, Beep, Charge, Warning, Resolve }

    // Small procedural synth: every instrument on the ENCORE course plays real notes, generated once at load.
    internal sealed class SkyjackMusic
    {
        const int Rate = 22050, Voices = 14;
        readonly GameObject host;
        readonly AudioSource[] flat, spatial;
        int nextFlat, nextSpatial;
        readonly float[] flatGain = new float[Voices], spatialGain = new float[Voices / 2];
        float effects = 1;
        static readonly int[] Turn = { 69, 76, 72, 79, 76, 74, 72, 64, 69, 72, 76, 81, 79, 76, 74, 72 };
        readonly Dictionary<int, AudioClip> clips = new Dictionary<int, AudioClip>();
        System.Random noise = new System.Random(77);

        // A minor pentatonic, for gate chimes and pipes.
        internal static readonly int[] GateMelody = { 69, 72, 74, 76, 79, 76, 74, 72, 69, 72, 74, 79, 81, 79, 76, 74 };

        internal SkyjackMusic(Transform parent)
        {
            host = new GameObject("ENCORE synth");
            host.transform.SetParent(parent, false);
            flat = new AudioSource[Voices]; spatial = new AudioSource[Voices / 2];
            for (int i = 0; i < flat.Length; i++)
            {
                var s = host.AddComponent<AudioSource>();
                s.playOnAwake = false; s.spatialBlend = 0; s.dopplerLevel = 0; s.priority = 64;
                flat[i] = s;
            }
            for (int i = 0; i < spatial.Length; i++)
            {
                var go = new GameObject("ENCORE synth 3D " + i);
                go.transform.SetParent(host.transform, false);
                var s = go.AddComponent<AudioSource>();
                s.playOnAwake = false; R28SpatialMix.Apply(s, R28SpatialMix.Boost); s.dopplerLevel = 0; s.priority = 80;
                spatial[i] = s;
            }
        }

        internal void Dispose()
        {
            foreach (var c in clips.Values) if (c != null) Object.Destroy(c);
            clips.Clear();
            if (host != null) Object.Destroy(host);
        }

        // Pre-generate what the course uses so the first lap has no synthesis hitches.
        static readonly int[] Major = { 0, 2, 4, 5, 7, 9, 11 }, Minor5 = { 0, 3, 5, 7, 10 };
        internal static int WhiteKey(int k) => 36 + 12 * (k / 7) + Major[k % 7];
        internal static int Penta(int i) => 45 + 12 * (i / 5) + Minor5[i % 5];

        // Spread the work across the intro instead of holding a VR frame for the whole bank.
        // The cache also supports a late join: a requested note always gets built immediately.
        IEnumerable<(SkyjackVoice voice, int midi)> Notes()
        {
            yield return (SkyjackVoice.Beep, 76);
            yield return (SkyjackVoice.Beep, 88);
            yield return (SkyjackVoice.Warning, 83);
            yield return (SkyjackVoice.Resolve, 57);
            yield return (SkyjackVoice.Resolve, 64);
            yield return (SkyjackVoice.Resolve, 73);
            foreach (var v in new[] { SkyjackVoice.Kick, SkyjackVoice.Snare, SkyjackVoice.Hat, SkyjackVoice.Crash, SkyjackVoice.Sour, SkyjackVoice.Zap, SkyjackVoice.Charge })
                yield return (v, 60);
            foreach (int m in GateMelody) yield return (SkyjackVoice.Bell, m);
            foreach (int m in new[] { 57, 64, 73, 84 }) yield return (SkyjackVoice.Bell, m);
            yield return (SkyjackVoice.Sour, 48);
            yield return (SkyjackVoice.Zap, 74);
            foreach (var note in SkyjackRacers.RiffNotes()) yield return note;
            foreach (int m in new[] { 40, 47 }) yield return (SkyjackVoice.Pluck, m);
            for (int m = 52; m <= 96; m++) yield return (SkyjackVoice.Pluck, m);
            for (int i = 0; i < 12; i++)
            {
                yield return (SkyjackVoice.Harp, Penta(i + 3));
                yield return (SkyjackVoice.Organ, Penta(i));
            }
            foreach (int m in new[] { 34, 40, 41 }) yield return (SkyjackVoice.Horn, m);
            foreach (int m in new[] { 36, 37 }) yield return (SkyjackVoice.Organ, m);
            for (int i = 5; i < 16; i++) yield return (SkyjackVoice.Horn, Penta(i));
            foreach (int m in new[] { 33, 34 }) yield return (SkyjackVoice.Piano, m);
            for (int k = 0; k < 36; k++) yield return (SkyjackVoice.Piano, WhiteKey(k));
        }

        internal System.Collections.IEnumerator Warm()
        {
            var timer = System.Diagnostics.Stopwatch.StartNew();
            foreach (var (voice, midi) in Notes())
            {
                Clip(voice, midi);
                if (timer.Elapsed.TotalMilliseconds >= 2.5)
                {
                    yield return null;
                    timer.Restart();
                }
            }
        }

        internal void SetEffects(float gain)
        {
            if (effects == gain) return;
            effects = Mathf.Clamp01(gain);
            for (int i = 0; i < flat.Length; ++i) flat[i].volume = effects * flatGain[i];
            for (int i = 0; i < spatial.Length; ++i) spatial[i].volume = effects * spatialGain[i];
        }

        internal void Count(bool go)
        {
            // A dry rim stroke marks each light. A low hit distinguishes launch from a threat.
            Play(SkyjackVoice.Beep, go ? 88 : 76, go ? .60f : .46f);
            if (go) Play(SkyjackVoice.Kick, 60, .48f);
        }

        double nextWarning;
        internal bool Warning()
        {
            double now = AudioSettings.dspTime;
            if (now < nextWarning) return false;
            nextWarning = now + .38;
            Play(SkyjackVoice.Warning, 83, .55f);
            return true;
        }

        internal void Gate(int index, int lap)
        {
            var tune = lap == 2 ? Turn : GateMelody;
            int note = tune[index % tune.Length];
            Play(SkyjackVoice.Bell, note, index % 4 == 0 ? .213f : .171f);
            if (lap == 3 && index % 4 == 3) Play(SkyjackVoice.Harp, 69, .145f, .075f);
        }

        internal void Gold()
        {
            Play(SkyjackVoice.Kick, 60, .35f);
            Play(SkyjackVoice.Bell, 69, .32f);
            Play(SkyjackVoice.Bell, 76, .32f, .056f);
            Play(SkyjackVoice.Bell, 81, .35f, .112f);
        }

        internal void LapCall(bool final)
        {
            Play(SkyjackVoice.Crash, 60, .36f);
            Play(SkyjackVoice.Piano, 45, .29f);
            Play(SkyjackVoice.Bell, 64, .32f);
            Play(SkyjackVoice.Bell, 69, .32f, .1171875f);
            Play(SkyjackVoice.Bell, 72, .30f, .234375f);
            if (final)
            {
                Play(SkyjackVoice.Bell, 76, .35f, .3515625f);
                Play(SkyjackVoice.Bell, 81, .36f, .46875f);
            }
        }

        internal void Finish(bool won, bool timeout)
        {
            if (timeout) { Play(SkyjackVoice.Piano, 45, .3f); return; }
            Play(SkyjackVoice.Crash, 60, .42f);
            Play(SkyjackVoice.Kick, 60, .43f);
            Play(SkyjackVoice.Piano, 45, .35f);
            Play(SkyjackVoice.Pluck, 57, .34f);
            Play(SkyjackVoice.Pluck, 64, .27f, .034f);
            Play(SkyjackVoice.Bell, 69, .32f, .06f);
            Play(SkyjackVoice.Bell, won ? 73 : 72, .36f, .177f);
            Play(SkyjackVoice.Bell, 76, .34f, .294f);
            if (won)
            {
                Play(SkyjackVoice.Bell, 81, .38f, .529f);
                Play(SkyjackVoice.Resolve, 57, .33f, .529f);
                Play(SkyjackVoice.Resolve, 64, .24f, .555f);
                Play(SkyjackVoice.Resolve, 73, .16f, .59f);
            }
        }

        // Preserve warnings above the instrument bed. Matched peaks don't mean matched loudness.
        static float Trim(SkyjackVoice v)
        {
            switch (v)
            {
                case SkyjackVoice.Bell: return .65f;
                case SkyjackVoice.Horn: return .39f;
                case SkyjackVoice.Organ: return .37f;
                case SkyjackVoice.Piano: return .48f;
                case SkyjackVoice.Pluck: return .62f;
                case SkyjackVoice.Harp: return .65f;
                case SkyjackVoice.Beep: return .42f;
                case SkyjackVoice.Warning: return .40f;
                case SkyjackVoice.Resolve: return .50f;
                case SkyjackVoice.Sour: return .42f;
                case SkyjackVoice.Kick: return .55f;
                case SkyjackVoice.Zap: return .40f;
                case SkyjackVoice.Charge: return .53f;
                default: return .73f;
            }
        }

        internal void Play(SkyjackVoice voice, int midi, float volume, float delay = 0)
        {
            // Reserve the last voice for warning doublets. A harp gliss cannot steal the second hit.
            int slot;
            if (voice == SkyjackVoice.Warning) slot = flat.Length - 1;
            else { slot = nextFlat; nextFlat = (nextFlat + 1) % (flat.Length - 1); }
            flat[slot].priority = voice == SkyjackVoice.Warning ? 6 : 64;
            var s = flat[slot];
            flatGain[slot] = volume * Trim(voice);
            if (voice == SkyjackVoice.Piano || voice == SkyjackVoice.Horn)
                flatGain[slot] *= Mathf.Lerp(1, .415f, Mathf.InverseLerp(70, 96, midi));
            s.Stop(); s.clip = Clip(voice, midi); s.volume = effects * flatGain[slot]; s.pitch = 1;
            if (delay > 0) s.PlayDelayed(delay); else s.Play();
        }

        internal void PlayAt(SkyjackVoice voice, int midi, float volume, Vector3 world, float delay = 0)
        {
            int slot = nextSpatial; nextSpatial = (nextSpatial + 1) % spatial.Length;
            var s = spatial[slot];
            spatialGain[slot] = volume * Trim(voice);
            s.Stop(); s.transform.position = world; s.clip = Clip(voice, midi);
            s.volume = effects * spatialGain[slot];
            if (delay > 0) s.PlayDelayed(delay); else s.Play();
        }

        static float Hz(int midi) => 440f * Mathf.Pow(2f, (midi - 69) / 12f);

        AudioClip Clip(SkyjackVoice voice, int midi)
        {
            int key = (int)voice * 256 + midi;
            if (clips.TryGetValue(key, out var clip)) return clip;
            float[] data = Synth(voice, Hz(midi));
            // Gate each generated waveform at both ends, including interrupted drum and horn tails.
            int tail = Rate / 45;
            for (int i = 0; i < tail; ++i) data[data.Length - 1 - i] *= (float)i / tail;
            for (int i = 0; i < 20; ++i) data[i] *= i / 20f;
            float peak = .0001f;
            foreach (float x in data) peak = Mathf.Max(peak, Mathf.Abs(x));
            float gain = .9f / peak;
            for (int i = 0; i < data.Length; i++) data[i] *= gain;
            clip = AudioClip.Create("encore-" + voice + "-" + midi, data.Length, 1, Rate, false);
            clip.SetData(data, 0);
            clips[key] = clip;
            return clip;
        }

        float Noise() => (float)(noise.NextDouble() * 2 - 1);

        float[] Synth(SkyjackVoice voice, float f)
        {
            switch (voice)
            {
                case SkyjackVoice.Pluck: return Strong(f, 1.5f, .9965f, .5f);
                case SkyjackVoice.Harp: return Strong(f, 2.0f, .9982f, .25f);
                case SkyjackVoice.Piano:
                {
                    var d = new float[(int)(Rate * 1.7f)];
                    // Rotate each partial in the complex plane. This avoids evaluating sin and exp
                    // for every sample of all 36 keys during the intro.
                    float[] amp = { 1, .55f, .32f, .22f, .13f, .08f };
                    for (int k = 1; k <= amp.Length && k * f < Rate * .46f; k++)
                    {
                        double angle = 2 * System.Math.PI * k * f * (1 + .0004 * k * k) / Rate;
                        double decay = System.Math.Exp(-(2.15 + .7 * k + f / 900) / Rate);
                        double re = System.Math.Cos(angle) * decay, im = System.Math.Sin(angle) * decay;
                        double x = amp[k-1], y = 0;
                        for (int i = 0; i < d.Length; i++)
                        {
                            d[i] += (float)y;
                            double next = x*re - y*im;
                            y = y*re + x*im;
                            x = next;
                        }
                    }
                    for (int i = 0; i < Rate / 12; i++)
                    {
                        float t = i / (float)Rate;
                        d[i] = (d[i] + .1f*Noise()*Mathf.Exp(-136*t)) * Mathf.Min(1, t*400);
                    }
                    return d;
                }
                case SkyjackVoice.Organ:
                {
                    var d = new float[(int)(Rate * 1.1f)];
                    float[] h = { 1, 2, 3, 4, 8 }, a = { 1, .55f, .35f, .25f, .12f };
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate, x = 0;
                        for (int k = 0; k < h.Length && h[k] * f < Rate * .46f; k++) x += a[k] * Mathf.Sin(2 * Mathf.PI * h[k] * f * t);
                        float env = Mathf.Min(1, t / .04f) * (t > .35f ? Mathf.Max(0, 1 - (t - .35f) / .75f) : 1);
                        d[i] = x * env * (1 + .08f * Mathf.Sin(2 * Mathf.PI * 6 * t));
                    }
                    return d;
                }
                case SkyjackVoice.Bell:
                {
                    // A struck tine and a short pair of tambourine jingles. Keep the fundamental
                    // in front of the inharmonic attack so a clean pass actually plays a melody.
                    var d = new float[(int)(Rate * .72f)];
                    float previous = 0;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate, p = 2 * Mathf.PI * f * t;
                        float n = Noise();
                        float hit = (n - previous) * .23f * Mathf.Exp(-52*t);
                        previous = n;
                        float tone = Mathf.Sin(p) + .32f * Mathf.Sin(2.005f*p) + .22f * Mathf.Sin(1.006f*p);
                        float edge = .54f * Mathf.Sin(3.99f*p) + .22f * Mathf.Sin(5.43f*p);
                        d[i] = (tone * Mathf.Exp(-7.8f*t) + edge * Mathf.Exp(-24*t) + hit) * Mathf.Min(1,t*625);
                    }
                    return d;
                }
                case SkyjackVoice.Horn:
                {
                    // Breath before the pitch centres, then a rounded brass swell. No sawtooth reset.
                    var d = new float[(int)(Rate * .95f)];
                    float phase = 0, air = 0;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate;
                        phase += 2 * Mathf.PI * f * (1 - .029f * Mathf.Exp(-32*t) + .003f * Mathf.Sin(31*t)) / Rate;
                        float env = (1 - Mathf.Exp(-35*t)) * Mathf.Exp(-2.8f*t) * Mathf.Min(1,(.95f-t)*5);
                        air += .22f * (Noise()-air);
                        float lip = Mathf.Sin(phase) + .56f * Mathf.Sin(2*phase) + .37f * Mathf.Sin(3*phase);
                        d[i] = env * (lip + env * (.37f * Mathf.Sin(4*phase) + .21f * Mathf.Sin(5*phase)) + .15f * air * Mathf.Exp(-9*t));
                    }
                    return d;
                }
                case SkyjackVoice.Kick:
                {
                    var d = new float[(int)(Rate * .5f)];
                    float phase = 0;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate;
                        phase += (48 + 120 * Mathf.Exp(-t * 28)) / Rate;
                        d[i] = Mathf.Sin(2 * Mathf.PI * phase) * Mathf.Exp(-t * 6.5f);
                    }
                    return d;
                }
                case SkyjackVoice.Snare:
                {
                    var d = new float[(int)(Rate * .35f)];
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate;
                        d[i] = .75f * Noise() * Mathf.Exp(-t * 13) + .45f * Mathf.Sin(2 * Mathf.PI * 190 * t) * Mathf.Exp(-t * 24);
                    }
                    return d;
                }
                case SkyjackVoice.Hat: return Hiss(.12f, 42);
                case SkyjackVoice.Crash: return Hiss(1.52f, 3.55f);
                case SkyjackVoice.Sour:
                {
                    var d = new float[(int)(Rate * .6f)];
                    float p1 = 0, p2 = 0;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate, bend = 1 - .35f * t;
                        p1 += f * bend / Rate; p2 += f * 1.05946f * bend / Rate;
                        d[i] = (Mathf.Sin(2*Mathf.PI*p1) + Mathf.Sin(2*Mathf.PI*p2) + .4f*Mathf.Sin(4*Mathf.PI*p1) + .6f*Noise()*Mathf.Exp(-18*t)) * Mathf.Exp(-t * 6.9f) * Mathf.Min(1, t * 200);
                    }
                    return d;
                }
                case SkyjackVoice.Zap:
                {
                    var d = new float[(int)(Rate * .35f)];
                    float phase = 0, wind = 0;
                    bool pass = f > 500;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate;
                        // A near miss falls away in space. A confirmed hit punches upward.
                        float hz = pass ? 340 + 920 * Mathf.Exp(-14*t) : 260 + 760 * (1-Mathf.Exp(-13*t));
                        phase += hz / Rate;
                        wind += .52f * (Noise()-wind);
                        float metal = Mathf.Sin(2*Mathf.PI*phase) + .38f*Mathf.Sin(4.02f*Mathf.PI*phase);
                        d[i] = (metal + wind * (pass ? 1.65f : .58f)) * Mathf.Exp(-t*10) * Mathf.Min(1, t * (pass ? 22 : 240));
                    }
                    return d;
                }
                case SkyjackVoice.Charge:
                {
                    var d = new float[(int)(Rate * .55f)];
                    float phase = 0;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i / (float)Rate;
                        phase += (260 + 700 * t) / Rate;
                        float tri = Mathf.Abs(4 * (phase - Mathf.Floor(phase)) - 2) - 1;
                        d[i] = tri * Mathf.Min(1, t * 8) * (1 - t / .6f);
                    }
                    return d;
                }
                case SkyjackVoice.Warning:
                {
                    // An urgent falling pair, printed together to preserve spacing across frames.
                    var d = new float[(int)(Rate * .34f)];
                    for (int k = 0; k < 2; k++)
                    {
                        int offset = k * (int)(.128f*Rate);
                        float phase = 0;
                        for (int i = 0; i < (int)(.18f*Rate); i++)
                        {
                            float t = i/(float)Rate;
                            phase += 2*Mathf.PI*f*(k == 0 ? 1 : .74915f)*(1+.085f*Mathf.Exp(-43*t))/Rate;
                            float env = Mathf.Min(1, t*420)*Mathf.Exp(-16*t)*Mathf.Min(1,(.18f-t)*26);
                            d[offset+i] += env*(Mathf.Sin(phase)+.41f*Mathf.Sin(2*phase)+.21f*Mathf.Sin(3*phase));
                        }
                    }
                    return d;
                }
                case SkyjackVoice.Resolve:
                {
                    // Slightly detuned tines linger when the rhythm section stops.
                    var d = new float[(int)(Rate*2.55f)];
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i/(float)Rate, p = 2*Mathf.PI*f*t;
                        float env = Mathf.Min(1, t*28)*Mathf.Exp(-1.95f*t);
                        d[i] = env*(Mathf.Sin(p)+.38f*Mathf.Sin(p*1.0038f)+.27f*Mathf.Sin(p*2.002f)+.11f*Mathf.Sin(p*3.001f));
                    }
                    return d;
                }
                default:
                {
                    var d = new float[(int)(Rate * .33f)];
                    bool go = f > 900;
                    for (int i = 0; i < d.Length; i++)
                    {
                        float t = i/(float)Rate, p = 2*Mathf.PI*f*t;
                        float tone = Mathf.Sin(p) + .25f*Mathf.Sin(p*2.003f);
                        float rim = .53f*Mathf.Sin(p*.51f) + .26f*Noise();
                        d[i] = Mathf.Min(1,t*800)*(tone*Mathf.Exp(-(go ? 11 : 19)*t) + rim*Mathf.Exp(-62*t));
                    }
                    return d;
                }
            }
        }

        // Fractional-delay string. A loop of N cells with a forward tap a has period N-a.
        // Filtering the excitation alone cannot remove its per-note DC offset.
        float[] Strong(float f, float seconds, float decay, float bright)
        {
            float exact = Rate / f;
            int period = Mathf.Max(2, Mathf.CeilToInt(exact));
            float a = period - exact;
            var ring = new float[period];
            float prev = 0, sum = 0;
            for (int i = 0; i < period; i++)
            {
                prev += (1-bright) * (Noise()-prev);
                ring[i] = .52f*prev + .62f*Mathf.Sin(2*Mathf.PI*i/period);
                sum += ring[i];
            }
            for (int i = 0; i < period; i++) ring[i] -= sum / period;
            var d = new float[(int)(Rate * seconds)];
            int at = 0;
            float damper = Mathf.Exp(-(bright > .4f ? 4.3f : 2.9f) / Rate);
            float env = 1;
            for (int i = 0; i < d.Length; i++)
            {
                int next = (at + 1) % period;
                d[i] = ring[at] * env;
                ring[at] = decay * (ring[at] + a * (ring[next] - ring[at]));
                at = next;
                env *= damper;
            }
            return d;
        }

        float[] Hiss(float seconds, float fall)
        {
            var d = new float[(int)(Rate * seconds)];
            float low = 0;
            for (int i = 0; i < d.Length; i++)
            {
                float t = i / (float)Rate, n = Noise();
                low += .35f * (n - low);
                d[i] = (n - low) * Mathf.Exp(-t * fall) * (1 + .3f * Mathf.Sin(2 * Mathf.PI * 7 * t));
            }
            return d;
        }
    }
}
#endif
