#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.AudioTraversal;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Plays SPEED sound effects requested on <see cref="SpeedModifierBus.OnSpeedSfxRequested"/>.
    /// Clips load on demand from StreamingAssets/PlayableR23/SpeedAudio/&lt;name&gt;.wav (UnityWebRequest bytes +
    /// a small WAV parser, so it works from a loose folder on desktop and from inside the Android APK).
    /// Missing or unreadable clips are skipped silently. Eight one-shot voices; loops use their own sources.
    /// Bus conventions: "loop:&lt;name&gt;" starts/refreshes a loop, "stop:&lt;name&gt;" stops it.
    /// </summary>
    public sealed class SpeedAudioPlayer : MonoBehaviour
    {
        public const int VoiceCount = 8;
        public const string Folder = "PlayableR23/SpeedAudio";
        /// <summary>Requests that are still waiting on a load after this long are dropped (late SFX feel wrong).</summary>
        public float MaxLoadLatency = 1.0f;
        // Keep the original gain for every pooled voice so moving the SFX slider through
        // zero also updates a sustained loop or a cue which is already sounding.
        readonly Dictionary<AudioSource, float> rawGain = new Dictionary<AudioSource, float>();
        float masterVolume = 1;
        public float MasterVolume
        {
            get { return masterVolume; }
            set
            {
                masterVolume = Mathf.Clamp01(value);
                foreach (var pair in rawGain)
                    if (pair.Key != null) pair.Key.volume = Mathf.Clamp01(pair.Value * masterVolume);
            }
        }
        void Gain(AudioSource voice, float level)
        {
            rawGain[voice] = level;
            voice.volume = Mathf.Clamp01(level * masterVolume);
        }
        /// <summary>Sounds closer than this to the listener play 2-D (the player's own boosts).</summary>
        public float SelfRadius = 2.5f;

        static readonly Dictionary<string, string> Fallbacks = new Dictionary<string, string>
        {
            { "boost_ring", "boost_pad" },
            { "boost_triple", "boost_pad" },
            { "track_surge", "boost_pad" },
            { "boost_remote", "boost_pad" },
        };

        // Multi-variant non-repeating cue pools so repeated gameplay actions always sound fresh and varied!
        static readonly Dictionary<string, string[]> VariantPools = new Dictionary<string, string[]>
        {
            { "boost_pad", new[] { "boost_pad", "boost_pad_1", "boost_pad_2" } },
            { "boost_ring", new[] { "boost_ring", "boost_ring_1", "boost_ring_2" } },
            { "boost_pickup", new[] { "boost_pickup", "boost_pickup_1", "boost_pickup_2" } },
            { "killstreak_ready", new[] { "killstreak_ready", "killstreak_ready_1", "killstreak_ready_2" } },
            { "glider_open", new[] { "glider_open", "glider_open_1" } },
            { "glider_fold", new[] { "glider_fold" } },
            { "momentum_hit", new[] { "momentum_hit", "momentum_hit_1" } },
            { "track_surge", new[] { "track_surge", "track_surge_1" } },
            { "jump_pad", new[] { "jump_pad_0", "jump_pad_1", "jump_pad_2" } },
            // Wave 7 (stream A): someone else's boost, and the kill confirm ladder (normal / headshot / close / streak 3+ / 5+).
            { "boost_remote", new[] { "boost_remote_0", "boost_remote_1", "boost_remote_2" } },
            { "kill_confirm", new[] { "kill_confirm_0", "kill_confirm_1", "kill_confirm_2", "kill_confirm_3" } },
            { "kill_confirm_head", new[] { "kill_confirm_head_0", "kill_confirm_head_1" } },
            { "kill_confirm_close", new[] { "kill_confirm_close_0", "kill_confirm_close_1" } },
            { "kill_confirm_streak", new[] { "kill_confirm_streak_0", "kill_confirm_streak_1" } },
            { "kill_confirm_rampage", new[] { "kill_confirm_rampage_0", "kill_confirm_rampage_1" } },
        };
        // Wave 7: per-cue trims (linear). WARP and the wind under it leave room for the music slamming back in.
        static readonly Dictionary<string, float> Trims = new Dictionary<string, float> { { "warp_loop", .8f }, { "heat_step", .7f } };

        // 0.3.0 sounds come in numbered takes only (star_1, star_2): the name without a number plays one of them.
        static readonly Dictionary<string, int> Takes = new Dictionary<string, int>
        {
            { "again", 2 }, { "boss_hurt", 3 }, { "jet_burst", 2 }, { "lock_break", 2 }, { "crowd_cheer", 3 }, { "groove_lock", 2 }, { "groove_rival", 2 }, { "heat_full", 2 }, { "heat_step", 3 }, { "hz_animatronic", 2 }, { "hz_lightning", 3 }, { "level_riff", 3 }, { "locked_thunk", 2 }, { "pedal_blocked", 2 }, { "pedal_fuzz_shot", 3 }, { "pedal_grab", 3 }, { "pedal_hit", 3 }, { "pick_slap", 3 }, { "respawn_drop", 2 }, { "riff_chord", 2 }, { "riff_landing", 2 }, { "riff_shock", 3 }, { "riff_take", 3 }, { "star", 2 }, { "sticker_slap", 3 }, { "tally_rim", 3 }, { "tape_grab", 2 }, { "tape_throw", 2 }, { "tape_tick", 3 }, { "unlock_stab", 3 }, { "warp_deflect", 2 }, { "warp_go", 2 }, { "warp_ram", 3 }, { "warp_smash", 3 }, { "wave_clear", 3 }, { "wave_start", 3 }
        };
        static SpeedAudioPlayer()
        {
            foreach (var t in Takes) { var takes = new string[t.Value]; for (int i = 0; i < takes.Length; i++) takes[i] = t.Key + "_" + (i + 1); VariantPools[t.Key] = takes; }
        }

        readonly Dictionary<string, int> lastVariant = new Dictionary<string, int>();

        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        readonly HashSet<string> missing = new HashSet<string>();
        readonly HashSet<string> loading = new HashSet<string>();
        readonly Dictionary<string, AudioSource> loops = new Dictionary<string, AudioSource>();
        readonly Dictionary<string, Transform> loopFollow = new Dictionary<string, Transform>();
        AudioSource[] voices;
        AudioSource uiVoice;   // Wave 7: 2-D, top priority (kill confirm)
        int nextVoice;
        int killStreak; float lastKillSound = -10f;
        Transform listener;
        bool subscribed;

        struct Pending { public string Name; public Vector3 Position; public float Volume; public float Time; public bool Loop; public Transform Follow; public bool Ui; }
        readonly List<Pending> pending = new List<Pending>();

        /// <summary>Optional: the head/listener transform used to decide 2-D vs spatial playback.</summary>
        public void Initialize(Transform listenerTransform)
        {
            listener = listenerTransform;
            EnsureVoices();
            Preload("kill_confirm", "kill_confirm_head", "kill_confirm_close", "kill_confirm_streak", "kill_confirm_rampage", "boost_remote");
        }

        void Awake() { EnsureVoices(); }
        void OnEnable()
        {
            if (!subscribed)
            {
                SpeedModifierBus.OnSpeedSfxRequested += HandleRequest;
                SpeedModifierBus.OnKillConfirmed += HandleKill; SpeedModifierBus.OnPlayerDeath += HandleDeath; SpeedModifierBus.OnMatchReset += HandleMatchReset;
                subscribed = true;
            }
        }
        void OnDisable()
        {
            if (subscribed)
            {
                SpeedModifierBus.OnSpeedSfxRequested -= HandleRequest;
                SpeedModifierBus.OnKillConfirmed -= HandleKill; SpeedModifierBus.OnPlayerDeath -= HandleDeath; SpeedModifierBus.OnMatchReset -= HandleMatchReset;
                subscribed = false;
            }
            pending.Clear();
            loading.Clear();
        }

        void OnDestroy()
        {
            foreach (var clip in clips.Values) if (clip != null) Destroy(clip);
            clips.Clear();
        }

        void EnsureVoices()
        {
            if (voices != null) return;
            voices = new AudioSource[VoiceCount];
            for (int i = 0; i < VoiceCount; i++)
            {
                var go = new GameObject("SPEED sfx voice " + i);
                go.transform.SetParent(transform, false);
                voices[i] = ConfigureSource(go.AddComponent<AudioSource>());
            }
            var ui = new GameObject("SPEED kill confirm voice");
            ui.transform.SetParent(transform, false);
            uiVoice = ui.AddComponent<AudioSource>(); uiVoice.playOnAwake = false; uiVoice.spatialBlend = 0f; uiVoice.dopplerLevel = 0f; uiVoice.priority = 0;
        }

        static AudioSource ConfigureSource(AudioSource s)
        {
            s.playOnAwake = false;
            // Wave 7: shared world-event law (full to 4 m, ~-15 dB at 40 m, silent past 110 m) instead of a log
            // rolloff that never reached zero. Pads/rings/explosions stay locatable by ear.
            R28SpatialMix.Apply(s, R28SpatialMix.Boost);
            s.dopplerLevel = 0f;
            s.priority = 96;
            return s;
        }

        // ------------------------------------------------------------------ public API

        void HandleRequest(string clipName, Vector3 worldPos, float volume)
        {
            if (string.IsNullOrEmpty(clipName)) return;
            if (clipName.StartsWith("stop:")) { StopLoop(clipName.Substring(5)); return; }
            if (clipName.StartsWith("loop:")) { PlayLoop(clipName.Substring(5), null, volume, worldPos); return; }
            Play(clipName, worldPos, volume);
        }

        public void Play(string clipName, Vector3 worldPos, float volume = 1f)
        {
            string baseName = Sanitize(clipName);
            float trim;
            if (Trims.TryGetValue(baseName, out trim)) volume *= trim;
            string chosen = PickVariant(baseName);
            Request(new Pending { Name = chosen, Position = worldPos, Volume = volume, Time = Time.unscaledTime });
        }

        // ------------------------------------------------------------------ Wave 7: kill confirm

        static bool IsLocalId(string id)
        {
            return string.Equals(id, "player", System.StringComparison.OrdinalIgnoreCase) || string.Equals(id, "local", System.StringComparison.OrdinalIgnoreCase);
        }

        /// <summary>A punchy punk stab on every kill you score: headshot, close (melee range) and streak (3+, 5+) variants.
        /// 2-D and top priority so it always cuts through gunfire and music.</summary>
        void HandleKill(string killerId, string victimId, Vector3 victimPos, bool headshot)
        {
            if (!IsLocalId(killerId) || IsLocalId(victimId)) return;
            killStreak++;
            float now = Time.unscaledTime;
            if (now - lastKillSound < .14f) return; // several kills in one burst: one confirm
            lastKillSound = now;
            bool close = victimId != "lan" && listener != null && (victimPos - listener.position).sqrMagnitude < 3.5f * 3.5f;
            string pool = killStreak >= 5 ? "kill_confirm_rampage" : killStreak >= 3 ? "kill_confirm_streak" : headshot ? "kill_confirm_head" : close ? "kill_confirm_close" : "kill_confirm";
            Request(new Pending { Name = PickVariant(pool), Position = Vector3.zero, Volume = .95f, Time = now, Ui = true });
            // 0.3.0: every kill gets a drum, heavier each time while your HEAT holds.
            if (now - lastDrum > 9f && SpeedHeat.Shown01 < .5f) drumStep = 0;
            lastDrum = now; drumStep = Mathf.Min(8, drumStep + 1);
            Request(new Pending { Name = "kill_drum_" + drumStep, Position = Vector3.zero, Volume = .55f + .05f * drumStep, Time = now });
        }
        int drumStep; float lastDrum = -100f;

        void HandleDeath(string victimId) { if (string.IsNullOrEmpty(victimId) || IsLocalId(victimId)) { killStreak = 0; drumStep = 0; } }
        void HandleMatchReset() { killStreak = 0; drumStep = 0; }

        string PickVariant(string baseName)
        {
            string[] pool;
            if (!VariantPools.TryGetValue(baseName, out pool) || pool == null || pool.Length <= 1) return baseName;
            int prev = -1;
            lastVariant.TryGetValue(baseName, out prev);
            int idx = Random.Range(0, pool.Length);
            if (idx == prev) idx = (idx + 1 + Random.Range(0, pool.Length - 1)) % pool.Length;
            lastVariant[baseName] = idx;
            return pool[idx];
        }

        /// <summary>Start (or update) a looping sound, e.g. the FPV drone buzz. follow may be null (fixed at position).</summary>
        public void PlayLoop(string clipName, Transform follow, float volume = 1f, Vector3 position = default(Vector3))
        {
            string name = Sanitize(clipName);
            if (name.Length == 0) return;
            AudioSource source;
            if (loops.TryGetValue(name, out source) && source != null)
            {
                Gain(source, volume);
                if (follow != null) loopFollow[name] = follow;
                else source.transform.position = position;
                if (!source.isPlaying && source.clip != null) source.Play();
                return;
            }
            Request(new Pending { Name = name, Position = position, Volume = volume, Time = Time.unscaledTime, Loop = true, Follow = follow });
        }

        public void SetLoopVolume(string clipName, float volume)
        {
            AudioSource source;
            if (loops.TryGetValue(Sanitize(clipName), out source) && source != null) Gain(source, volume);
        }

        public void StopLoop(string clipName)
        {
            string name = Sanitize(clipName);
            for (int i = pending.Count - 1; i >= 0; i--) if (pending[i].Loop && pending[i].Name == name) pending.RemoveAt(i);
            AudioSource source;
            if (loops.TryGetValue(name, out source) && source != null) source.Stop();
            loopFollow.Remove(name);
        }

        public void StopAllLoops()
        {
            foreach (var s in loops.Values) if (s != null) s.Stop();
            loopFollow.Clear();
            for (int i = pending.Count - 1; i >= 0; i--) if (pending[i].Loop) pending.RemoveAt(i);
        }

        /// <summary>Start loading clips ahead of time so the first play is instant.</summary>
        public void Preload(params string[] names)
        {
            foreach (var n in names)
            {
                string s = Sanitize(n);
                string[] pool;
                if (VariantPools.TryGetValue(s, out pool))
                {
                    foreach (var v in pool)
                        if (!clips.ContainsKey(v) && !missing.Contains(v) && !loading.Contains(v)) StartCoroutine(Load(v));
                }
                else if (s.Length > 0 && !clips.ContainsKey(s) && !missing.Contains(s) && !loading.Contains(s))
                    StartCoroutine(Load(s));
            }
        }

        // ------------------------------------------------------------------ playback

        void Request(Pending request)
        {
            if (request.Name.Length == 0 || !isActiveAndEnabled) return;
            AudioClip clip;
            string resolved = Resolve(request.Name, out clip);
            if (clip != null) { StartPlayback(request, clip); return; }
            if (resolved == null) return; // known missing, no fallback
            pending.Add(request);
            if (!loading.Contains(resolved)) StartCoroutine(Load(resolved));
        }

        /// <summary>Returns the name to load (or null if nothing can play) and the clip if already loaded.</summary>
        string Resolve(string name, out AudioClip clip)
        {
            clip = null;
            if (clips.TryGetValue(name, out clip) && clip != null) return name;
            if (!missing.Contains(name)) return name;
            string fallback;
            if (Fallbacks.TryGetValue(name, out fallback))
            {
                if (clips.TryGetValue(fallback, out clip) && clip != null) return fallback;
                if (!missing.Contains(fallback)) return fallback;
            }
            return null;
        }

        void StartPlayback(Pending request, AudioClip clip)
        {
            if (request.Loop)
            {
                AudioSource source;
                if (!loops.TryGetValue(request.Name, out source) || source == null)
                {
                    var go = new GameObject("SPEED loop " + request.Name);
                    go.transform.SetParent(transform, false);
                    source = ConfigureSource(go.AddComponent<AudioSource>());
                    source.loop = true;
                    loops[request.Name] = source;
                }
                if (request.Follow != null) loopFollow[request.Name] = request.Follow;
                source.transform.position = request.Follow != null ? request.Follow.position : request.Position;
                source.spatialBlend = IsSelf(source.transform.position) && request.Follow == null ? 0f : 1f;
                source.clip = clip;
                Gain(source, request.Volume);
                source.Play();
                return;
            }
            EnsureVoices();
            if (request.Ui)
            {
                uiVoice.Stop(); uiVoice.clip = clip; Gain(uiVoice, request.Volume); uiVoice.pitch = 1f + Random.Range(-.015f, .015f); uiVoice.Play();
                return;
            }
            var voice = PickVoice();
            voice.transform.position = request.Position;
            voice.spatialBlend = IsSelf(request.Position) ? 0f : 1f;
            voice.clip = clip;
            Gain(voice, request.Volume);
            voice.pitch = 1f + Random.Range(-.03f, .03f);
            voice.Play();
        }

        AudioSource PickVoice()
        {
            for (int i = 0; i < voices.Length; i++)
            {
                int k = (nextVoice + i) % voices.Length;
                if (!voices[k].isPlaying) { nextVoice = (k + 1) % voices.Length; return voices[k]; }
            }
            var v = voices[nextVoice]; // steal the oldest-started voice in round-robin order
            nextVoice = (nextVoice + 1) % voices.Length;
            return v;
        }

        bool IsSelf(Vector3 position)
        {
            if (listener == null)
            {
                var l = FindAnyObjectByType<AudioListener>();
                if (l != null) listener = l.transform;
            }
            if (listener == null) return true;
            return (position - listener.position).sqrMagnitude <= SelfRadius * SelfRadius || position == Vector3.zero;
        }

        void LateUpdate()
        {
            Boss.BikeVoice.Step();
            foreach (var pair in loopFollow)
            {
                AudioSource s;
                if (pair.Value != null && loops.TryGetValue(pair.Key, out s) && s != null) s.transform.position = pair.Value.position;
            }
        }

        // ------------------------------------------------------------------ loading

        static string Sanitize(string name)
        {
            if (string.IsNullOrEmpty(name)) return string.Empty;
            var chars = new System.Text.StringBuilder(name.Length);
            foreach (char c in name.Trim().ToLowerInvariant())
                if (c >= 'a' && c <= 'z' || c >= '0' && c <= '9' || c == '_' || c == '-') chars.Append(c);
            string s = chars.ToString();
            if (s.EndsWith("wav") && name.EndsWith(".wav")) s = s.Substring(0, s.Length - 3);
            return s;
        }

        static string Url(string name)
        {
            string path = Application.streamingAssetsPath + "/" + Folder + "/" + name + ".wav";
            return path.Contains("://") ? path : new System.Uri(path).AbsoluteUri;
        }

        IEnumerator Load(string name)
        {
            loading.Add(name);
            AudioClip clip = null;
            using (var request = ContentRequest.Get(Url(name)))
            {
                request.timeout = 15;
                yield return request.SendWebRequest();
                if (request.result == UnityWebRequest.Result.Success) clip = ParseWav(name, request.downloadHandler.data);
            }
            loading.Remove(name);
            if (clip != null) clips[name] = clip;
            else missing.Add(name);
            Flush();
        }

        void Flush()
        {
            float now = Time.unscaledTime;
            for (int i = pending.Count - 1; i >= 0; i--)
            {
                var p = pending[i];
                AudioClip clip;
                string resolved = Resolve(p.Name, out clip);
                if (clip != null)
                {
                    pending.RemoveAt(i);
                    if (p.Loop || now - p.Time <= MaxLoadLatency) StartPlayback(p, clip);
                }
                else if (resolved == null) pending.RemoveAt(i);
                else if (!loading.Contains(resolved)) StartCoroutine(Load(resolved)); // fallback now needed
            }
        }

        /// <summary>Minimal RIFF/WAVE reader: PCM 8/16/24/32-bit and IEEE float 32-bit, any channel count. Null if unreadable.</summary>
        public static AudioClip ParseWav(string name, byte[] data)
        {
            if (data == null || data.Length < 44 || data[0] != 'R' || data[1] != 'I' || data[2] != 'F' || data[3] != 'F' || data[8] != 'W' || data[9] != 'A' || data[10] != 'V' || data[11] != 'E') return null;
            int format = 0, channels = 0, rate = 0, bits = 0, dataOffset = -1, dataLength = 0;
            int pos = 12;
            while (pos + 8 <= data.Length)
            {
                int size = System.BitConverter.ToInt32(data, pos + 4);
                if (size < 0) return null;
                if (data[pos] == 'f' && data[pos + 1] == 'm' && data[pos + 2] == 't' && data[pos + 3] == ' ' && pos + 24 <= data.Length)
                {
                    format = System.BitConverter.ToUInt16(data, pos + 8);
                    channels = System.BitConverter.ToUInt16(data, pos + 10);
                    rate = System.BitConverter.ToInt32(data, pos + 12);
                    bits = System.BitConverter.ToUInt16(data, pos + 22);
                    if (format == 0xFFFE && size >= 26 && pos + 8 + 26 <= data.Length) format = System.BitConverter.ToUInt16(data, pos + 8 + 24);
                }
                else if (data[pos] == 'd' && data[pos + 1] == 'a' && data[pos + 2] == 't' && data[pos + 3] == 'a')
                {
                    dataOffset = pos + 8;
                    dataLength = Mathf.Min(size, data.Length - dataOffset);
                    break;
                }
                pos += 8 + size + (size & 1);
            }
            if (dataOffset < 0 || channels <= 0 || rate <= 0 || (format != 1 && format != 3)) return null;
            int bytesPer = bits / 8;
            if (bytesPer < 1 || bytesPer > 4 || format == 3 && bytesPer != 4) return null;
            int frames = dataLength / (bytesPer * channels);
            if (frames <= 0) return null;
            var samples = new float[frames * channels];
            int o = dataOffset;
            for (int i = 0; i < samples.Length; i++, o += bytesPer)
            {
                switch (bytesPer)
                {
                    case 1: samples[i] = (data[o] - 128) / 128f; break;
                    case 2: samples[i] = (short)(data[o] | data[o + 1] << 8) / 32768f; break;
                    case 3: samples[i] = ((data[o] << 8 | data[o + 1] << 16 | data[o + 2] << 24) >> 8) / 8388608f; break;
                    default: samples[i] = format == 3 ? System.BitConverter.ToSingle(data, o) : System.BitConverter.ToInt32(data, o) / 2147483648f; break;
                }
            }
            var clip = AudioClip.Create("SPEED " + name, frames, channels, rate, false);
            clip.SetData(samples, 0);
            return clip;
        }
    }
}
#endif
