#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>The noises of THE PIT: numbered takes, never the same one twice in a row, twenty voices, the nearest and loudest win.</summary>
    internal sealed partial class PitSound
    {
        sealed class Cue { public string Name; public AudioClip[] Takes; public float Gain = 1f, Range = 25f; public int Last = -1; public float Heard = -9f; }
        sealed class Voice { public AudioSource Source; public Transform On; public float Weight, Raw; }
        readonly Dictionary<string, Cue> cues = new Dictionary<string, Cue>(StringComparer.Ordinal); readonly Voice[] voices; readonly GameObject body; readonly System.Random dice = new System.Random(3); internal float Volume = 1f; internal Transform Ear; internal bool Muffled; internal int Loaded, Missing; readonly HashSet<string> asked = new HashSet<string>(); internal Action<string, Vector3> Heard;
        readonly MonoBehaviour host; internal PitSound(MonoBehaviour host, Transform parent, bool silent) { this.host = host; if (silent) return; body = new GameObject("Pit sounds"); body.transform.SetParent(parent, false); voices = new Voice[20]; for (int i = 0; i < voices.Length; i++) { var go = new GameObject("Voice " + i); go.transform.SetParent(body.transform, false); var s = go.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = 1f; s.dopplerLevel = 0f; s.rolloffMode = AudioRolloffMode.Linear; s.minDistance = 1.5f; voices[i] = new Voice { Source = s }; } }

        /// <summary>Loads the cues whose name starts with one of the wanted beginnings (this floor's foes) and everything without an owner.</summary>
        internal IEnumerator Load(ICollection<string> all, ICollection<string> wanted, Action<float> progress)
        {
            PitNode list = null; using (var request = ContentRequest.Get(PitFiles.Url("Sound/sounds.json"))) { yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) try { list = PitNode.Parse(request.downloadHandler.text); } catch (Exception e) { Debug.LogWarning("PIT sounds.json " + e.Message); } }
            var lent = new HashSet<string>(StringComparer.Ordinal); foreach (var l in Like) { int c = l.Key.IndexOf('_'); if (c > 0 && wanted.Contains(l.Key.Substring(0, c))) lent.Add(l.Value); }
            if (list == null) yield break; var todo = new List<KeyValuePair<string, PitNode>>(); foreach (var p in list.Pairs) { int cut = p.Key.IndexOf('_'); string owner = cut < 0 ? p.Key : p.Key.Substring(0, cut); if (all.Contains(owner) && !wanted.Contains(owner) && !lent.Contains(p.Key) || cues.ContainsKey(p.Key)) continue; todo.Add(p); }
            int done = 0, open = 0; foreach (var p in todo)
            {
                int takes = Mathf.Max(1, p.Value["takes"].I(1)); var cue = new Cue { Name = p.Key, Takes = new AudioClip[takes], Gain = p.Value["gain"].F(1f), Range = p.Value["range"].F(25f) }; cues[p.Key] = cue; if (body == null) continue;
                for (int i = 0; i < takes; i++) { while (open >= 6) yield return null; open++; int at = i; Run(Fetch("Sound/" + p.Key + (takes > 1 ? "_" + (i + 1) : "") + ".ogg", clip => { cue.Takes[at] = clip; if (clip == null) Missing++; else Loaded++; open--; done++; })); }
                progress?.Invoke(done / (float)Mathf.Max(1, todo.Count * 2));
            }
            while (open > 0) yield return null;
        }
        void Run(IEnumerator e) { host.StartCoroutine(e); }
        internal static IEnumerator Fetch(string file, Action<AudioClip> done)
        {
            AudioClip clip = null; var local = ContentFile.Open(PitFiles.Url(file)); yield return local.Ready;
            using (var request = UnityWebRequestMultimedia.GetAudioClip(local.Url, AudioType.OGGVORBIS)) { var handler = (DownloadHandlerAudioClip)request.downloadHandler; handler.compressed = true; request.timeout = 20; yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) try { clip = DownloadHandlerAudioClip.GetContent(request); clip.name = file; } catch (Exception e) { Debug.LogWarning("PIT sound " + file + ": " + e.Message); } else Debug.LogWarning("PIT sound " + file + ": " + request.error); }
            local.Dispose(); done(clip);
        }

        /// <summary>A noise that somebody borrows from somebody else until it has its own ("": stays silent). The floor that uses it fills this in.</summary>
        internal static readonly Dictionary<string, string> Like = new Dictionary<string, string>(StringComparer.Ordinal);
        internal bool Has(string name) { return cues.ContainsKey(name); }
        internal bool Play(string name, Vector3 at, float gain = 1f, Transform on = null, bool flat = false, float pitch = 0f /* floor 10: an instrument plays the right note */)
        {
            Heard?.Invoke(name, at); Cue cue; string like; if (!cues.TryGetValue(name, out cue) && Like.TryGetValue(name, out like)) { if (like.Length == 0) return false; cues.TryGetValue(like, out cue); } if (cue == null) { if (asked.Add(name)) Debug.Log("PIT no sound " + name); return false; } if (body == null || Muffled && !flat) return false;
            float now = Time.unscaledTime; if (now - cue.Heard < .045f) return false; var ear = Ear != null ? Ear.position : at; float far = flat ? 0f : Vector3.Distance(ear, at); if (far > cue.Range) return false; int n = cue.Takes.Length, take = n < 2 ? 0 : (cue.Last + 1 + dice.Next(n - 1)) % n; var clip = cue.Takes[take]; if (clip == null) return false;
            float weight = gain * cue.Gain * (1f - far / (cue.Range + 1f)); Voice best = null; foreach (var v in voices) { if (!v.Source.isPlaying) { best = v; break; } if (best == null || v.Weight < best.Weight) best = v; } if (best.Source.isPlaying && best.Weight > weight) return false;
            cue.Last = take; cue.Heard = now; best.Weight = weight; best.Raw = gain * cue.Gain; best.On = on; var s = best.Source; s.Stop(); s.transform.position = at; s.clip = clip; s.spatialBlend = flat ? 0f : 1f; s.maxDistance = cue.Range; s.volume = Mathf.Clamp01(best.Raw * Volume); s.pitch = pitch > 0f ? pitch : 1f + ((float)dice.NextDouble() - .5f) * .07f; s.Play(); if (Echo > 0f) Later(clip, at, best.Raw, cue.Range, flat); /* PitEcho.cs */ return true;
        }
        internal void Flat(string name, float gain = 1f) { Play(name, Vector3.zero, gain, null, true); }
        internal void Step(float dt) { if (body == null) return; Echoes(); foreach (var v in voices) if (v.Source.isPlaying) { if (v.On != null) v.Source.transform.position = v.On.position; v.Weight *= Mathf.Exp(-1.2f * dt); v.Source.volume = Mathf.Clamp01(v.Raw * Volume); } }
        internal void Hush() { if (body != null) foreach (var v in voices) v.Source.Stop(); }
        internal void Dispose() { if (body == null) return; Hush(); foreach (var c in cues.Values) foreach (var t in c.Takes) if (t != null) UnityEngine.Object.Destroy(t); cues.Clear(); UnityEngine.Object.Destroy(body); }
    }

    /// <summary>
    /// The floor's music in named cues. Changes wait for the next bar, the heated layer fades with the fight, short stings lie on top. Everything is scheduled on the
    /// audio clock, so bars never drift; the beat is readable for whoever dances to it.
    /// </summary>
    internal sealed class PitScore
    {
        sealed class Track { public string Name; public float Bpm; public int Bars, Beats; public bool Loop, Swap; public PitNode At = PitNode.None; public float Gain = 1f, Seconds; public AudioClip Cold, Hot; public string[] Stems; public AudioClip[] Layers; public float[] Want, Loud; /* floor 10 */ public double Length { get { return Bars * Beats * 60.0 / Bpm; } } }
        readonly Dictionary<string, Track> tracks = new Dictionary<string, Track>(StringComparer.Ordinal); readonly GameObject body; readonly AudioSource[] decks = new AudioSource[22]; int deck; Track now, next; double startAt, nextAt; AudioSource cold, hot, nextCold, nextHot; readonly List<KeyValuePair<AudioSource, float>> leaving = new List<KeyValuePair<AudioSource, float>>(); float heat, level = 1f, sting = 1f; internal float Volume = 1f, Heat, Duck = 1f, Bpm = 120f; internal bool Quiet; float idle; internal string Playing { get { return next != null ? next.Name : now != null ? now.Name : null; } }
        /// <summary>The cue that plays now, or comes next.</summary>
        internal string Now { get { return next != null ? next.Name : now != null ? now.Name : ""; } }
        internal PitScore(Transform parent, bool silent) { if (silent) return; body = new GameObject("Pit music"); body.transform.SetParent(parent, false); for (int i = 0; i < decks.Length; i++) { var s = body.AddComponent<AudioSource>(); s.playOnAwake = false; s.spatialBlend = 0f; s.dopplerLevel = 0f; s.priority = 6; s.volume = 0f; decks[i] = s; } }
        /// <summary>The stolen song: four parts that always run together. Loaded beside the floor's own cues.</summary>
        internal IEnumerator LoadSong(string slug) { songSlug = slug; yield return Load(slug, "song:"); }
        string songSlug; int[] shouts = new int[0]; readonly Dictionary<string, int> sections = new Dictionary<string, int>(StringComparer.Ordinal); static readonly string[] Parts = { "drums", "bass", "guitar", "voice" }; readonly AudioSource[] parts = new AudioSource[4]; readonly float[] partLoud = new float[4]; internal int SongParts; double songAt; float songLeave; internal bool SongPlays { get { return SongParts != 0; } }
        /// <summary>The bar of the song, with fraction. -1: it does not play.</summary>
        internal double SongBar { get { Track t; if (!SongPlays || !tracks.TryGetValue("song:drums", out t)) return -1; double b = (Clock - songAt) * t.Bpm / 60.0 / t.Beats; return b < 0 ? 0 : b % t.Bars; } }
        internal int Section(string name) { int bar; return sections.TryGetValue(name, out bar) ? bar : 0; }
        /// <summary>1 drums, 2 bass, 4 guitar, 8 voice; 0: it stops. A part that comes in joins where the others are. The floor's cue steps out while the song plays.</summary>
        internal void Song(int what, int fromBar)
        {
            Track t; if (!tracks.TryGetValue("song:drums", out t)) { Debug.Log("PIT no song"); return; } if (what == 0) { SongParts = 0; songLeave = 1.2f; return; } bool runs = SongPlays && fromBar < 0; SongParts = what; if (runs) return; if (fromBar < 0) fromBar = 0; double clock = Clock, at = clock + .15; if (now != null) { double unit = now.Beats * 60.0 / now.Bpm; at = startAt + Math.Ceiling((clock + .1 - startAt) / unit) * unit; } next = null; Stop(nextCold); Stop(nextHot); nextCold = nextHot = null; foreach (var s in nextStems) Stop(s); nextStems.Clear(); songAt = at - fromBar * t.Beats * 60.0 / t.Bpm; floorOut = songFirst = at; shouted = -1;
            for (int i = 0; i < 4; i++) { Stop(parts[i]); parts[i] = null; Track p; if (!tracks.TryGetValue("song:" + Parts[i], out p)) continue; var s = Deck(p.Cold, p, at); if (s != null) { s.timeSamples = Mathf.Clamp((int)(fromBar * t.Beats * 60.0 / t.Bpm * p.Cold.frequency), 0, p.Cold.samples - 1); parts[i] = s; } partLoud[i] = 0f; }
        }
        internal string PartState() { string s = ""; for (int i = 0; i < 4; i++) s += parts[i] != null && parts[i].isPlaying && parts[i].volume > .02f ? "1" : "0"; return s; }
        internal int PartDrift() { int low = int.MaxValue, high = 0; for (int i = 0; i < 4; i++) if (parts[i] != null) { low = Mathf.Min(low, parts[i].timeSamples); high = Mathf.Max(high, parts[i].timeSamples); } return high - low; }
        double floorOut = -1; int shouted = -1; /// <summary>The gang shouts, one word on each of the first three beats: TAKE, IT, BACK (0, 1, 2).</summary>
        internal Action<int> Shouted;
        void StepSong(float dt)
        {
            if (floorOut >= 0 && Clock >= floorOut - .01) { floorOut = -1; Leave(.15f); now = null; } if (!SongPlays) { if (songLeave > 0f) { songLeave -= dt; for (int i = 0; i < 4; i++) if (parts[i] != null) { parts[i].volume = Mathf.MoveTowards(parts[i].volume, 0f, dt * .6f); if (songLeave <= 0f) { Stop(parts[i]); parts[i] = null; } } } return; }
            for (int i = 0; i < 4; i++) { partLoud[i] = Mathf.MoveTowards(partLoud[i], (SongParts & 1 << i) != 0 ? 1f : 0f, dt * 7f); if (parts[i] != null) parts[i].volume = Mathf.Clamp01(.6f * Volume * level * sting * Duck * partLoud[i]); }
            double bar = SongBar; int whole = (int)bar, beat = (int)((bar - whole) * 4.0), key = whole * 4 + beat; if ((SongParts & 8) != 0 && beat < 3 && key != shouted && Array.IndexOf(shouts, whole) >= 0) { shouted = key; Shouted?.Invoke(beat); }
        }
        internal IEnumerator Load(string slug, string front = "")
        {
            PitNode data = null; using (var request = ContentRequest.Get(PitFiles.Url("Music/" + slug + "/music.json"))) { yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) try { data = PitNode.Parse(request.downloadHandler.text); } catch (Exception e) { Debug.LogWarning("PIT music.json " + e.Message); } } if (data == null) { Debug.LogWarning("PIT no music for " + slug); yield break; }
            if (front == "") Bpm = data["bpm"].F(120f); else { var l = new List<int>(); foreach (var s in data["shouts"].Rows) l.Add(s.I()); shouts = l.ToArray(); foreach (var s in data["sections"].Rows) sections[s["name"].S()] = s["bar"].I(); } foreach (var p in data["cues"].Pairs)
            {
                var c = p.Value; var t = new Track { Name = front + p.Key, Seconds = c["seconds"].F(0f), Bpm = c["bpm"].F(data["bpm"].F(120f)), Bars = Mathf.Max(1, c["bars"].I(4)), Beats = c["beatsPerBar"].I(data["beatsPerBar"].I(4)), Loop = c["loop"].B(true), Swap = c.Has("layers"), Gain = c["gain"].F(1f), At = c["at"] }; int stems = c["stems"].Count; if (stems > 0) { t.Stems = new string[stems]; t.Layers = new AudioClip[stems]; t.Want = new float[stems]; t.Loud = new float[stems]; for (int i = 0; i < stems; i++) { t.Stems[i] = c["stems"][i]["name"].S(); t.Want[i] = 1f; } } tracks[front + p.Key] = t; if (body == null) continue;
                string home = "Music/" + slug + "/", cold = c["file"].S(p.Key), warm = c["hot"].S(); /* "dead-air/dance": a cue borrowed from another floor */ yield return PitSound.Fetch((cold.IndexOf('/') >= 0 ? "Music/" : home) + cold + ".ogg", a => t.Cold = a); if (c.Has("hot")) yield return PitSound.Fetch((warm.IndexOf('/') >= 0 ? "Music/" : home) + warm + ".ogg", a => t.Hot = a); /* floor 10 */ for (int i = 0; t.Stems != null && i < t.Stems.Length; i++) { int k = i; yield return PitSound.Fetch(home + c["stems"][i]["file"].S() + ".ogg", a => t.Layers[k] = a); }
            }
        }
        internal bool Has(string cue) { return tracks.ContainsKey(cue); }
        /// <summary>Tests that run faster than real time: the clock counts the steps, nothing is heard.</summary>
        internal static bool Counted;
        double Clock { get { return body == null || Counted ? idle : held ? heldAt : AudioSettings.dspTime; } }
        /// <summary>Beats since the cue began; the fraction says how far into the beat we are.</summary>
        internal double Beat { get { return now == null ? idle * Bpm / 60.0 : Math.Max(0, (Clock - startAt) * now.Bpm / 60.0); } }
        internal double Bar { get { return Beat / (now == null ? 4 : now.Beats); } }
        /// <summary>Floor 9: the marks of the cue that plays (music.json "at", seconds in the loop), and how far into the loop we are.</summary>
        internal PitNode At { get { return now == null ? PitNode.None : now.At; } } internal float InLoop { get { return now == null ? 0f : (float)(Math.Max(0, Clock - startAt) % Math.Max(.1, now.Length)); } } internal float LoopSeconds { get { return now == null ? 1f : (float)now.Length; } }
        internal float BeatSeconds { get { return 60f / (now == null ? Bpm : now.Bpm); } }

        /// <summary>From the next bar on (sharp: from the next beat).</summary>
        internal void Cue(string name, bool sharp = false)
        {
            if (name == null || name == "off") { Leave(1.2f); now = next = null; return; } Track t; if (!tracks.TryGetValue(name, out t)) { Debug.Log("PIT no music cue " + name); return; } if (next == null && now == t && t.Loop || next == t) return; double clock = Clock, at = clock + .12;
            if (now != null) { double unit = (sharp ? 1 : now.Beats) * 60.0 / now.Bpm; at = startAt + Math.Ceiling((clock + .1 - startAt) / unit) * unit; } if (next != null) { Stop(nextCold); Stop(nextHot); } next = t; nextAt = at; if (SongPlays) { SongParts = 0; songLeave = .5f; } nextCold = Deck(t.Cold, t, at); nextHot = Deck(t.Hot, t, at); foreach (var s in nextStems) Stop(s); nextStems.Clear(); if (t.Stems != null) for (int i = 0; i < t.Stems.Length; i++) { t.Want[i] = 1f; nextStems.Add(Deck(t.Layers[i], t, at)); }
        }
        AudioSource Deck(AudioClip clip, Track t, double at) { if (clip == null || body == null || Counted) return null; for (int k = 0; k < decks.Length; k++) { var s = decks[deck = (deck + 1) % decks.Length]; if (s.isPlaying || s == figure || s == cold || s == hot || s == nextCold || s == nextHot || Array.IndexOf(parts, s) >= 0 || stemDecks.Contains(s) || nextStems.Contains(s)) continue; s.clip = clip; s.loop = t.Loop; s.volume = 0f; s.timeSamples = 0; s.PlayScheduled(at); return s; } return null; }
        static void Stop(AudioSource s) { if (s != null) { s.Stop(); s.clip = null; } }
        void Leave(float seconds) { if (cold != null) leaving.Add(new KeyValuePair<AudioSource, float>(cold, 1f / seconds)); if (hot != null) leaving.Add(new KeyValuePair<AudioSource, float>(hot, 1f / seconds)); cold = hot = null; foreach (var s in stemDecks) if (s != null) leaving.Add(new KeyValuePair<AudioSource, float>(s, 1f / seconds)); stemDecks.Clear(); }
        /// <summary>A short figure on top; the music steps aside.</summary>
        internal void Sting(string name, PitSound sound, float seconds = 1.6f)
        {
            sting = 0f; Track t; if (!tracks.TryGetValue(name, out t)) { stingFor = seconds; sound.Flat(name); return; }
            stingFor = t.Seconds > .5f ? t.Seconds * .8f : seconds; Stop(figure); figure = Deck(t.Cold, t, Clock + .02); figureLoud = .6f * t.Gain; if (figure != null) figure.loop = false; Ring(t, sound == null ? 0f : sound.Echo);
        }
        float stingFor, figureLoud; AudioSource figure; readonly List<KeyValuePair<AudioSource, float>> rings = new List<KeyValuePair<AudioSource, float>>();
        /// <summary>Floor 6: once THE ECHO is free the last figure comes back three times, each time one beat later and softer.</summary>
        void Ring(Track t, float echo) { foreach (var r in rings) Stop(r.Key); rings.Clear(); if (echo <= 0f) return; for (int i = 1; i <= 3; i++) { var s = Deck(t.Cold, t, Clock + .02 + .4 * i); if (s == null) break; s.loop = false; rings.Add(new KeyValuePair<AudioSource, float>(s, echo * Mathf.Pow(.5f, i - 1))); } }
        internal void Step(float dt)
        {
            idle += dt; if (stingFor > 0f) { stingFor -= dt; sting = Mathf.MoveTowards(sting, .35f, dt * 8f); } else sting = Mathf.MoveTowards(sting, 1f, dt * 1.6f); heat = Mathf.MoveTowards(heat, Mathf.Clamp01(Heat), dt * .8f); level = Mathf.MoveTowards(level, Quiet ? 0f : 1f, dt * (Quiet ? 2.5f : 1.2f));
            if (next != null && Clock >= nextAt - .01) { Leave(now != null && !now.Loop ? Mathf.Clamp(now.Seconds - (float)(Clock - startAt), .3f, 8f) : .08f); now = next; startAt = nextAt; cold = nextCold; hot = nextHot; next = null; nextCold = nextHot = null; stemDecks.AddRange(nextStems); nextStems.Clear(); if (now.Stems != null) for (int i = 0; i < now.Loud.Length; i++) now.Loud[i] = now.Want[i]; }
            StepSong(dt); if (body == null) return; if (figure != null) { if (figure.clip == null || stingFor <= 0f && !figure.isPlaying) figure = null; else figure.volume = Mathf.Clamp01(figureLoud * Volume * level * Duck); } for (int i = 0; i < rings.Count; i++) rings[i].Key.volume = Mathf.Clamp01(figureLoud * rings[i].Value * Volume * level * Duck); float bus = .55f * Volume * level * sting * Duck * (hole ? holeLoud : 1f); if (now != null) { if (now.Stems != null) for (int i = 0; i < now.Loud.Length; i++) { now.Loud[i] = Mathf.MoveTowards(now.Loud[i], now.Want[i], dt * 1.4f); if (i < stemDecks.Count && stemDecks[i] != null) stemDecks[i].volume = Mathf.Clamp01(bus * now.Gain * now.Loud[i]); } if (cold != null) cold.volume = Mathf.Clamp01(bus * now.Gain * (now.Swap ? 1f - heat : 1f)); /* two layers that take turns: floor 6, gravity on and off */ if (hot != null) hot.volume = Mathf.Clamp01(bus * now.Gain * heat); }
            for (int i = leaving.Count - 1; i >= 0; i--) { var s = leaving[i].Key; s.volume = Mathf.MoveTowards(s.volume, 0f, dt * leaving[i].Value * .6f); if (s.volume <= 0f) { Stop(s); leaving.RemoveAt(i); } }
        }
        /// <summary>The game stands still: the music does too, and its clock with it.</summary>
        internal void Pause(bool on)
        {
            if (body == null || on == held) return; if (on) { Hole(false); heldAt = Clock; held = true; foreach (var s in decks) s.Pause(); return; } held = false; double gone = Clock - heldAt; startAt += gone; nextAt += gone; songAt += gone; if (floorOut >= 0) floorOut += gone; foreach (var s in decks) s.UnPause(); if (nextCold != null) nextCold.SetScheduledStartTime(nextAt); if (nextHot != null) nextHot.SetScheduledStartTime(nextAt); foreach (var s in nextStems) if (s != null) s.SetScheduledStartTime(nextAt); if (SongPlays && songFirst > heldAt) foreach (var s in parts) if (s != null) s.SetScheduledStartTime(songFirst + gone);
        }
        bool held; double heldAt, songFirst;

        // ---- floor 10: layers of a cue by name, and a hole in the sound
        readonly List<AudioSource> stemDecks = new List<AudioSource>(), nextStems = new List<AudioSource>();
        /// <summary>One layer of a cue that has some (music.json "stems"): 0 out, 1 in. Goes to the cue that comes next, or else to the one that plays. Every cue begins with all of them.</summary>
        internal void Stem(string name, float loud) { var t = next ?? now; int i = t == null || t.Stems == null ? -1 : Array.IndexOf(t.Stems, name); if (i >= 0) t.Want[i] = Mathf.Clamp01(loud); }
        internal float StemLoud(string name) { var t = now; int i = t == null || t.Stems == null ? -1 : Array.IndexOf(t.Stems, name); return i < 0 ? -1f : t.Loud[i]; }
        bool hole; float holeLoud = 1f;
        /// <summary>Everything in the game falls silent, only the music's decks go on (what is quiet is written in the music itself). The volume of the game comes back by itself with the end of the hole, a pause, or the end of the floor.</summary>
        internal void Hole(bool on)
        {
            if (hole == on) return; hole = on; foreach (var s in decks) if (s != null) s.ignoreListenerVolume = on; if (on) { holeLoud = AudioListener.volume; AudioListener.volume = 0f; } else if (AudioListener.volume <= .0001f) AudioListener.volume = holeLoud; /* somebody turned it up meanwhile: theirs counts */
        }
        internal bool InHole { get { return hole; } }
        internal void Dispose() { Hole(false); if (body == null) return; foreach (var s in decks) Stop(s); foreach (var t in tracks.Values) { if (t.Layers != null) foreach (var l in t.Layers) if (l != null) UnityEngine.Object.Destroy(l); if (t.Cold != null) UnityEngine.Object.Destroy(t.Cold); if (t.Hot != null) UnityEngine.Object.Destroy(t.Hot); } UnityEngine.Object.Destroy(body); }
    }
}
#endif
