#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI.Zine
{
    /// <summary>UI events with a sound and a buzz (DESIGN §7).</summary>
    public enum ZineCue { Hover, Press, TearHold, TearCommit, StickerWear, Detent, PageTurn, OpenStand, OpenMap, Slam, Stamp, Error }

    /// <summary>
    /// The DESIGN §7 sound and haptics table. Sounds are synthesised once at start-up (paper tick, stapler click, rip,
    /// slap, stamp thud, tape tick, page flip, mic-stand clank, paper unfold, dull thunk): original, no asset files,
    /// played on a small pool of 2D voices at the menu SFX volume. Haptics go to the pointing hand through the XR
    /// input devices, like the rest of the game. <see cref="ReduceMotion"/> turns animation off (sounds stay).
    /// </summary>
    public sealed class ZineFeedback : MonoBehaviour
    {
        public struct Row { public float Amplitude, Seconds; public int Pulses; }

        /// <summary>Haptics per cue: amplitude 0-1, seconds, pulse count (DESIGN §7 table).</summary>
        public static Row Haptic(ZineCue cue)
        {
            switch (cue)
            {
                case ZineCue.Hover: return new Row { Amplitude = .05f, Seconds = .010f, Pulses = 1 };
                case ZineCue.Press: return new Row { Amplitude = .30f, Seconds = .020f, Pulses = 1 };
                case ZineCue.TearHold: return new Row { Amplitude = .20f, Seconds = .030f, Pulses = 1 }; // rises to .6 with hold progress
                case ZineCue.TearCommit: return new Row { Amplitude = .80f, Seconds = .040f, Pulses = 1 };
                case ZineCue.StickerWear: return new Row { Amplitude = .50f, Seconds = .025f, Pulses = 1 };
                case ZineCue.Detent: return new Row { Amplitude = .15f, Seconds = .008f, Pulses = 1 };
                case ZineCue.PageTurn: return new Row { Amplitude = .20f, Seconds = .015f, Pulses = 1 };
                case ZineCue.OpenStand: return new Row { Amplitude = .30f, Seconds = .030f, Pulses = 1 };
                case ZineCue.OpenMap: return new Row { Amplitude = .20f, Seconds = .020f, Pulses = 1 };
                case ZineCue.Slam: return new Row { Amplitude = .40f, Seconds = .050f, Pulses = 1 }; // both hands
                case ZineCue.Error: return new Row { Amplitude = .40f, Seconds = .015f, Pulses = 2 };
                default: return new Row(); // Stamp: none, combat haptics are already busy
            }
        }

        const string ReduceMotionKey = "warpspeed.zine.reduceMotion";
        static bool? reduceMotion;
        /// <summary>Instant changes instead of animation; sounds kept. Persisted per device (the LOOK tab exposes it in step 7).</summary>
        public static bool ReduceMotion
        {
            get { if (!reduceMotion.HasValue) { try { reduceMotion = PlayerPrefs.GetInt(ReduceMotionKey, 0) == 1; } catch (PlayerPrefsException) { reduceMotion = false; } } return reduceMotion.Value; }
            set { reduceMotion = value; try { PlayerPrefs.SetInt(ReduceMotionKey, value ? 1 : 0); } catch (PlayerPrefsException) { } }
        }

        static ZineFeedback instance;
        readonly AudioSource[] voices = new AudioSource[4];
        int nextVoice;
        float gain = .7f;
        static readonly Dictionary<ZineCue, AudioClip> clips = new Dictionary<ZineCue, AudioClip>();
        readonly List<(int hand, float at, float amplitude, float seconds)> pending = new List<(int, float, float, float)>();

        /// <summary>Haptic hook for tests and rigs without XR devices: (hand, amplitude, seconds).</summary>
        public static System.Action<int, float, float> HapticSent;
        public static int Played { get; private set; }

        public static ZineFeedback Instance
        {
            get
            {
                if (instance != null) return instance;
                var go = new GameObject("Zine feedback");
                DontDestroyOnLoad(go);
                instance = go.AddComponent<ZineFeedback>();
                return instance;
            }
        }

        public void SetVolume(float value) { gain = Mathf.Clamp01(value); foreach (var v in voices) if (v != null) v.volume = gain; }

        void Awake()
        {
            for (int i = 0; i < voices.Length; i++)
            {
                var v = new GameObject("Zine voice " + i).AddComponent<AudioSource>();
                v.transform.SetParent(transform, false);
                v.playOnAwake = false; v.loop = false; v.spatialBlend = 0f; v.dopplerLevel = 0f; v.volume = gain; v.ignoreListenerPause = true; v.priority = 96;
                voices[i] = v;
            }
        }

        /// <summary>Plays the cue's sound and sends its haptic to <paramref name="hand"/> (0 left, 1 right, -1 none, 2 both).</summary>
        public static void Play(ZineCue cue, int hand, float hapticScale = 1f)
        {
            var self = Instance;
            var clip = Clip(cue);
            if (clip != null && self.gain > 0f)
            {
                var v = self.voices[self.nextVoice++ % self.voices.Length];
                v.Stop(); v.clip = clip; v.pitch = cue == ZineCue.Hover || cue == ZineCue.Detent ? Random.Range(.94f, 1.06f) : 1f; v.Play();
            }
            Played++;
            var row = Haptic(cue);
            if (row.Amplitude <= 0f || hand < 0) return;
            for (int h = 0; h < 2; h++)
            {
                if (hand != 2 && hand != h) continue;
                for (int p = 0; p < Mathf.Max(1, row.Pulses); p++)
                    self.pending.Add((h, Time.unscaledTime + p * (row.Seconds + .03f), Mathf.Clamp01(row.Amplitude * hapticScale), row.Seconds));
            }
            self.Flush();
        }

        void Update() { if (pending.Count > 0) Flush(); }

        void Flush()
        {
            float now = Time.unscaledTime;
            for (int i = pending.Count - 1; i >= 0; i--)
            {
                if (pending[i].at > now) continue;
                Buzz(pending[i].hand, pending[i].amplitude, pending[i].seconds);
                pending.RemoveAt(i);
            }
        }

        static void Buzz(int hand, float amplitude, float seconds)
        {
            if (HapticSent != null) HapticSent(hand, amplitude, seconds);
            var device = UnityEngine.XR.InputDevices.GetDeviceAtXRNode(hand == 0 ? UnityEngine.XR.XRNode.LeftHand : UnityEngine.XR.XRNode.RightHand);
            UnityEngine.XR.HapticCapabilities cap;
            if (device.isValid && device.TryGetHapticCapabilities(out cap) && cap.supportsImpulse && cap.numChannels > 0) device.SendHapticImpulse(0, amplitude, seconds);
        }

        // ------------------------------------------------------------------ synthesis

        const int Rate = 44100;

        static AudioClip Clip(ZineCue cue)
        {
            AudioClip clip;
            if (clips.TryGetValue(cue, out clip) && clip != null) return clip;
            clip = Synth(cue);
            clips[cue] = clip;
            return clip;
        }

        static AudioClip Synth(ZineCue cue)
        {
            var rng = new System.Random(1000 + (int)cue);
            float seconds;
            switch (cue)
            {
                case ZineCue.TearHold: seconds = .35f; break;
                case ZineCue.TearCommit: seconds = .30f; break;
                case ZineCue.Slam: seconds = .35f; break;
                case ZineCue.OpenStand: seconds = .40f; break;
                case ZineCue.PageTurn: seconds = .18f; break;
                case ZineCue.OpenMap: seconds = .22f; break;
                case ZineCue.Error: seconds = .20f; break;
                case ZineCue.Stamp: case ZineCue.StickerWear: seconds = .16f; break;
                default: seconds = .05f; break;
            }
            int n = Mathf.CeilToInt(seconds * Rate);
            var data = new float[n];
            float lp = 0f, hp;
            for (int i = 0; i < n; i++)
            {
                float t = i / (float)Rate, u = t / seconds;
                float noise = (float)rng.NextDouble() * 2f - 1f;
                // One-pole filters: lp follows slowly (body), hp = noise - lp (crispness).
                lp += (noise - lp) * .08f; hp = noise - lp;
                float s = 0f;
                switch (cue)
                {
                    case ZineCue.Hover: s = hp * Mathf.Exp(-t * 900f) * .35f; break;                                // soft paper tick
                    case ZineCue.Detent: s = hp * Mathf.Exp(-t * 1400f) * .3f; break;                               // tape tick
                    case ZineCue.Press:                                                                               // stapler: two dry clicks + body
                        s = (hp * (Mathf.Exp(-t * 700f) + .7f * Mathf.Exp(-Mathf.Max(0f, t - .018f) * 900f) * (t > .018f ? 1f : 0f)) * .6f)
                            + Mathf.Sin(t * 2f * Mathf.PI * 180f) * Mathf.Exp(-t * 120f) * .25f; break;
                    case ZineCue.TearHold: s = hp * u * u * (.4f + .6f * Mathf.Abs(Mathf.Sin(t * 260f))) * .45f; break; // rising rip
                    case ZineCue.TearCommit: s = hp * Mathf.Exp(-t * 9f) * (.5f + .5f * (rng.NextDouble() > .82 ? 1f : 0f)) * .9f; break; // full rip, crackle
                    case ZineCue.StickerWear: s = (lp * 2.5f * Mathf.Exp(-t * 60f) + Mathf.Sin(t * 2f * Mathf.PI * 95f) * Mathf.Exp(-Mathf.Max(0f, t - .08f) * 40f) * (t > .08f ? .6f : 0f)); break; // slap + stamp
                    case ZineCue.Stamp: s = Mathf.Sin(t * 2f * Mathf.PI * 85f) * Mathf.Exp(-t * 35f) * .55f + hp * Mathf.Exp(-t * 300f) * .2f; break; // muted thud
                    case ZineCue.PageTurn: s = lp * 3f * Mathf.Sin(u * Mathf.PI) * .5f; break;                       // swoosh
                    case ZineCue.OpenMap: s = (lp * 2.5f + hp * .3f) * Mathf.Sin(u * Mathf.PI) * (.6f + .4f * Mathf.Sin(t * 90f)) * .45f; break; // rustle
                    case ZineCue.OpenStand:                                                                          // mic-stand clank: inharmonic partials
                        s = (Mathf.Sin(t * 2f * Mathf.PI * 523f) + .6f * Mathf.Sin(t * 2f * Mathf.PI * 1187f) + .4f * Mathf.Sin(t * 2f * Mathf.PI * 1973f)) * Mathf.Exp(-t * 14f) * .22f
                            + hp * Mathf.Exp(-t * 400f) * .3f; break;
                    case ZineCue.Slam: s = (lp * 3f * Mathf.Exp(-t * 25f) + Mathf.Sin(t * 2f * Mathf.PI * 60f) * Mathf.Exp(-t * 12f) * .6f) * .8f; break; // poster slap + hit
                    case ZineCue.Error: s = Mathf.Sin(t * 2f * Mathf.PI * 120f) * (Mathf.Exp(-t * 60f) + (t > .09f ? Mathf.Exp(-(t - .09f) * 60f) : 0f)) * .5f; break; // dull double thunk
                }
                // Gentle de-click at both ends.
                float edge = Mathf.Clamp01(i / 40f) * Mathf.Clamp01((n - i) / 120f);
                data[i] = Mathf.Clamp(s * edge, -1f, 1f);
            }
            var clip = AudioClip.Create("zine " + cue, n, 1, Rate, false);
            clip.SetData(data, 0);
            return clip;
        }

        void OnDestroy() { if (instance == this) instance = null; }
    }
}
#endif
