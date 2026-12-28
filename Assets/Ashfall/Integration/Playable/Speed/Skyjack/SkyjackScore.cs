#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using UnityEngine;
using UnityEngine.Networking;
using Ashfall.Integration.Playable.Soundscape;

namespace Ashfall.Integration.Playable.Speed
{
    // The race song: three parts that share the course's beat and start in the same DSP block. Part two joins on lap 2 and
    // part three on the final lap. The driver lives on the stage, so AGAIN keeps the decoded song; Race says whose laps count.
    internal sealed class SkyjackScore
    {
        const int Rate = 48000;
        const double Lead = .12;
        // SkyjackWorld plays step zero one eighth note after clock zero, so songs start on a bar boundary plus an eighth.
        // SOUNDHOLE starts on bar 3, just after GO; other courses set their countdown so that GO is the bar (SkyjackRun).
        readonly double bar, first;
        readonly string folder; readonly string[] parts;
        int frames;
        readonly MonoBehaviour host;
        internal SkyjackRun Race;
        readonly AudioSource[] layers = new AudioSource[3];
        readonly AudioClip[] clips = new AudioClip[3];
        bool loading, ready, failed, running, disposed;
        float level, drive, rafters, duck, warningGain = 1;
        double warnUntil;
        internal void Warn() { warnUntil = AudioSettings.dspTime + .31; }
        double zero;
        UnityWebRequest pending;

        [Serializable] sealed class SongRow { public float bpm = 0; public int beatsPerBar = 4, bars = 0, samples = 0; }

        internal static int LeadBars(float bpm) => bpm == 128 ? 3 : Mathf.RoundToInt(5.4f / (240f / bpm));

        internal SkyjackScore(MonoBehaviour stage, SkyjackCourse course)
        {
            host = stage;
            bar = 4 * 60.0 / course.Bpm;
            first = LeadBars(course.Bpm) * bar + bar / 8;
            if (string.IsNullOrEmpty(course.Song)) { folder = "Soundscape/Encore/"; parts = new[] { "club", "drive", "rafters" }; frames = 120 * Rate; }
            else { folder = "Soundscape/Encore/" + course.Song + "/"; parts = new[] { "base", "drive", "lead" }; }
        }

        IEnumerator Load()
        {
            loading = true;
            if (frames == 0)
            {
                using (var req = ContentRequest.Get(SkyjackCourses.Url(folder + "song.json")))
                {
                    req.timeout = 12;
                    yield return req.SendWebRequest();
                    if (disposed) yield break;
                    if (req.result == UnityWebRequest.Result.Success)
                        try { var row = JsonUtility.FromJson<SongRow>(req.downloadHandler.text); if (row != null) frames = row.samples; } catch (Exception e) { Debug.LogWarning("RACE SONG " + e.Message); }
                    if (frames <= 0) { Debug.LogWarning("RACE SONG " + folder + " missing: using match music"); failed = true; yield break; }
                }
            }
            for (int i = 0; i < parts.Length; ++i)
            {
                using (var req = UnityWebRequestMultimedia.GetAudioClip(SkyjackCourses.Url(folder + parts[i] + ".ogg"), AudioType.OGGVORBIS))
                {
                    pending = req;
                    var handler = (DownloadHandlerAudioClip)req.downloadHandler;
                    handler.streamAudio = true;
                    req.timeout = 12;
                    yield return req.SendWebRequest();
                    pending = null;
                    if (disposed) yield break;
                    if (req.result == UnityWebRequest.Result.Success)
                    {
                        try { clips[i] = DownloadHandlerAudioClip.GetContent(req); }
                        catch (Exception e) { Debug.LogWarning("ENCORE decoder: " + e.Message); }
                    }
                    var clip = clips[i];
                    if (clip == null || clip.channels != 2 || clip.frequency != Rate || clip.samples != frames)
                    {
                        Debug.LogWarning("ENCORE using match music. Check " + folder + parts[i] + " length/format: " + req.error);
                        failed = true;
                        Release();
                        yield break;
                    }
                }
            }
            for (int i = 0; i < layers.Length; i++)
            {
                var s = host.gameObject.AddComponent<AudioSource>();
                s.playOnAwake = false;
                s.loop = true;
                s.spatialBlend = 0;
                s.dopplerLevel = 0;
                s.priority = 8;
                s.volume = 0;
                s.clip = clips[i];
                layers[i] = s;
            }
            ready = true;
        }

        void Schedule(double now, double clock)
        {
            // On resume, rejoin at the current sample. A paused offline race freezes its own clock,
            // whereas online racers can still be advancing. Never restart the song at a lap line.
            zero = now + first - clock;
            double at = Math.Max(now + Lead, zero);
            int offset = (int)(Math.Round((at - zero) * Rate) % frames);
            foreach (var s in layers)
            {
                s.timeSamples = offset;
                s.PlayScheduled(at);
            }
            running = true;
        }

        // True reserves the music bus, including while loading and during the count-in.
        internal bool Step(float dt, double clock, bool active, float gain)
        {
            if (disposed || failed) return false;
            if (!loading && gain > 0) host.StartCoroutine(Load());
            if (!ready) return !failed;
            double now = AudioSettings.dspTime;
            var owner = Race;
            bool audible = active && owner != null && owner.Racing && gain > 0;
            bool sync = running && Math.Abs(now - zero - (clock - first)) > .12;
            if (!running && audible) Schedule(now, clock);
            if (!running) return true;
            // Soften brief transitions without changing the pitch of either the music or the course.
            float target = !audible || sync ? 0 : 1;
            level = Mathf.MoveTowards(level, target, dt / (sync ? .06f : owner != null && owner.Complete ? .38f : .115f));
            if (target == 0 && level == 0)
            {
                foreach (var s in layers) s.Stop();
                running = false;
                return true;
            }
            float lapRise = dt / (float)(bar * .5);
            int lap = owner == null ? 1 : owner.SongLap;
            drive = Mathf.MoveTowards(drive, lap >= 2 ? 1 : 0, lapRise);
            rafters = Mathf.MoveTowards(rafters, lap >= 3 ? 1 : 0, lapRise);
            duck = Mathf.MoveTowards(duck, R24SourceSoundscape.GunfireDuckGain() * SpeedVoice.MusicGain, dt * 14);
            // Briefly clear room for the warning. Simultaneous gunfire uses the deeper dip only.
            bool warning = now < warnUntil;
            warningGain = Mathf.MoveTowards(warningGain, warning ? .64f : 1, dt * (warning ? 16 : 1.4f));
            float bus = .51f * gain * level * Mathf.Min(duck, warningGain) * SpeedHeat.MusicGain;
            layers[0].volume = bus;
            layers[1].volume = bus * drive;
            layers[2].volume = bus * rafters;
            return true;
        }

        // A new race on the same song: silence now, scheduled again at its GO.
        internal void Rewind()
        {
            foreach (var s in layers) if (s != null) s.Stop();
            running = false; level = drive = rafters = 0;
        }

        void Release()
        {
            foreach (var s in layers) if (s != null) { s.Stop(); s.clip = null; }
            foreach (var clip in clips) if (clip != null) UnityEngine.Object.Destroy(clip);
            Array.Clear(clips, 0, clips.Length);
            ready = false;
        }

        internal void Dispose()
        {
            if (disposed) return;
            disposed = true;
            if (pending != null) { pending.Abort(); pending.Dispose(); pending = null; }
            Release();
        }
    }
}
#endif
