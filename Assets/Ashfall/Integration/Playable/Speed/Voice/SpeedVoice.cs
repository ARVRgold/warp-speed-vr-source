#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Networking;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Everybody who talks in 0.3.0: the MC, the three headliners, the four bosses and the band. One voice at a time, in your ear.
    /// Lines live in StreamingAssets/PlayableR23/Voice030 (lines.json names them); Say("treble_grudge") picks one of
    /// treble_grudge_1, _2 and _3 that was not the last one heard and returns its words, so the card on screen always says what you hear.
    /// It returns null when nobody will speak (switched off, still loading, or somebody more important is talking): show plain text then.
    /// </summary>
    public sealed class SpeedVoice : MonoBehaviour
    {
        public const string Folder = "PlayableR23/Voice030";
        const string Pref = "speed.voices";
        /// <summary>Banter steps aside for anything; Line is a rival's moment; Call is the MC or a boss telling you something you need.</summary>
        public const int Banter = 0, Line = 1, Call = 2;

        [Serializable] sealed class Row { public string id = "", who = "", text = ""; }
        [Serializable] sealed class Table { public Row[] lines = null; }

        static SpeedVoice active;
        public static bool Enabled { get { return PlayerPrefs.GetInt(Pref, 1) != 0; } set { PlayerPrefs.SetInt(Pref, value ? 1 : 0); PlayerPrefs.Save(); if (!value && active != null) active.source.Stop(); } }
        public static bool Talking { get { return active != null && (active.source.isPlaying || active.waiting != null); } }
        /// <summary>The music steps back while somebody talks.</summary>
        public static float MusicGain { get { return active != null ? active.duck : 1f; } }
        /// <summary>Lines spoken since the start (smoke tests).</summary>
        public static int Spoken { get; private set; }
        /// <summary>The last line that was asked for and accepted: "treble_grudge_2".</summary>
        public static string LastId { get; private set; }

        readonly Dictionary<string, List<Row>> pools = new Dictionary<string, List<Row>>();
        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        readonly HashSet<string> loading = new HashSet<string>(), missing = new HashSet<string>();
        readonly Dictionary<string, string> last = new Dictionary<string, string>();
        AudioSource source; Transform follow;
        int speaking; float duck = 1f, waitUntil, gain = 1f; Row waiting;
        /// <summary>The SFX slider.</summary>
        public float MasterVolume = 1f;

        void Awake()
        {
            active = this; source = gameObject.AddComponent<AudioSource>();
            source.playOnAwake = false; source.spatialBlend = 0f; source.dopplerLevel = 0f; source.priority = 8; source.minDistance = 6f; source.maxDistance = 120f;
            StartCoroutine(LoadTable());
        }
        void OnDestroy() { if (active == this) active = null; foreach (var c in clips.Values) if (c != null) Destroy(c); }

        static string Url(string file)
        {
            string path = Application.streamingAssetsPath + "/" + Folder + "/" + file;
            return path.Contains("://") ? path : new Uri(path).AbsoluteUri;
        }

        IEnumerator LoadTable()
        {
            using (var request = ContentRequest.Get(Url("lines.json")))
            {
                request.timeout = 15; yield return request.SendWebRequest();
                if (request.result != UnityWebRequest.Result.Success) { Debug.LogWarning("VOICES: no lines.json: " + request.error); yield break; }
                Table table = null; try { table = JsonUtility.FromJson<Table>(request.downloadHandler.text); } catch (Exception e) { Debug.LogException(e); }
                if (table == null || table.lines == null) yield break;
                foreach (var row in table.lines)
                {
                    Pool(row.id).Add(row); int cut = row.id.LastIndexOf('_'), n;
                    if (cut > 0 && int.TryParse(row.id.Substring(cut + 1), out n)) Pool(row.id.Substring(0, cut)).Add(row);
                }
            }
        }
        List<Row> Pool(string key) { List<Row> l; if (!pools.TryGetValue(key, out l)) pools[key] = l = new List<Row>(); return l; }

        /// <summary>Loads every take of these lines ahead of the moment they are needed.</summary>
        public static void Preload(params string[] keys)
        {
            if (active == null || !Enabled) return;
            foreach (var key in keys) { List<Row> rows; if (key != null && active.pools.TryGetValue(key, out rows)) foreach (var r in rows) active.Fetch(r); }
        }

        /// <summary>Speaks one of the takes of <paramref name="key"/> and returns its words, or null when nobody speaks.
        /// from: a boss in the room, heard from where they are; null is the radio in your ear.</summary>
        public static string Say(string key, int importance = Line, float volume = 1f, Transform from = null)
        {
            if (SpeedRoomStage.Rolling) SpeedRoomStage.Voice(key, importance, volume, from != null);
            var v = active; List<Row> rows;
            if (v == null || !Enabled || string.IsNullOrEmpty(key) || !v.pools.TryGetValue(key, out rows) || rows.Count == 0) return null;
            if (Talking && importance <= v.speaking) return null;
            string before; v.last.TryGetValue(key, out before);
            int pick = UnityEngine.Random.Range(0, rows.Count); if (rows.Count > 1 && rows[pick].id == before) pick = (pick + 1) % rows.Count;
            var row = rows[pick]; if (v.missing.Contains(row.id)) return null;
            v.last[key] = row.id; v.speaking = importance; v.follow = from; v.gain = volume; LastId = row.id; Spoken++;
            v.source.Stop(); AudioClip clip;
            if (v.clips.TryGetValue(row.id, out clip) && clip != null) { v.waiting = null; v.Speak(clip); }
            else { v.waiting = row; v.waitUntil = Time.unscaledTime + 1.2f; v.Fetch(row); }
            return row.text;
        }

        /// <summary>What the first take of a line says, for paper that quotes it.</summary>
        public static string Words(string key) { List<Row> rows; return active != null && key != null && active.pools.TryGetValue(key, out rows) && rows.Count > 0 ? rows[0].text : null; }

        public static void Hush() { if (active == null) return; active.waiting = null; active.source.Stop(); }

        void Speak(AudioClip clip)
        {
            source.clip = clip; source.volume = Mathf.Clamp01(gain * MasterVolume); source.spatialBlend = follow != null ? .75f : 0f;
            if (follow != null) transform.position = follow.position;
            source.Play();
        }

        void Fetch(Row row) { if (!clips.ContainsKey(row.id) && !missing.Contains(row.id) && loading.Add(row.id)) StartCoroutine(Load(row)); }

        IEnumerator Load(Row row)
        {
            AudioClip clip = null;
            using (var request = UnityWebRequestMultimedia.GetAudioClip(Url(row.id + ".ogg"), AudioType.OGGVORBIS))
            {
                ((DownloadHandlerAudioClip)request.downloadHandler).compressed = true; request.timeout = 12;
                yield return request.SendWebRequest();
                if (request.result == UnityWebRequest.Result.Success) try { clip = DownloadHandlerAudioClip.GetContent(request); } catch (Exception e) { Debug.LogWarning("VOICES " + row.id + ": " + e.Message); }
            }
            loading.Remove(row.id);
            if (clip != null) { clip.name = "Voice " + row.id; clips[row.id] = clip; } else { missing.Add(row.id); Debug.LogWarning("VOICES: missing " + row.id); }
            if (waiting == row) { waiting = null; if (clip != null && Time.unscaledTime < waitUntil) Speak(clip); }
        }

        void Update()
        {
            if (follow != null && source.isPlaying) transform.position = follow.position;
            bool talk = source.isPlaying; if (!talk && waiting == null) speaking = -1;
            source.volume = Mathf.Clamp01(gain * MasterVolume);
            duck = Mathf.MoveTowards(duck, talk ? .55f : 1f, Time.unscaledDeltaTime * (talk ? 6f : 1.6f));
        }
    }
}
#endif
