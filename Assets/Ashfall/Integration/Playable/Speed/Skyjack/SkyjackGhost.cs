#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// One lap, small enough to hand to a friend (0.3.0 spec 4.5, 6.2): every 8 m along the line, when you were there and how
    /// far off the line you flew. About 3 KB. Your own best per track, and the ones friends left you (TAPES).
    /// </summary>
    [Serializable]
    public sealed class SkyjackGhost
    {
        public const float Every = 8f; const int Version = 1;
        public int version = Version; public string track = "", name = "", pilot = ""; // pilot: an id that never changes, never shown
        public float seconds = 0, length = 0; public string data = ""; public long day = 0;

        [NonSerialized] ushort[] at; [NonSerialized] short[] lat, vert;
        public bool Good { get { return version == Version && seconds > 5 && seconds < 600 && Unpack(); } }

        bool Unpack()
        {
            if (at != null) return true;
            try
            {
                var raw = Convert.FromBase64String(data);
                int n = raw.Length / 6;
                if (n < 40 || n > 4096) return false;
                var a = new ushort[n]; lat = new short[n]; vert = new short[n];
                Buffer.BlockCopy(raw, 0, a, 0, n * 2); Buffer.BlockCopy(raw, n * 2, lat, 0, n * 2); Buffer.BlockCopy(raw, n * 4, vert, 0, n * 2);
                at = a; return true;
            }
            catch (Exception) { return false; }
        }

        internal static SkyjackGhost Pack(string track, string name, string pilot, float seconds, float length, List<Vector3> samples)
        {
            int n = samples.Count;
            var g = new SkyjackGhost { track = track, name = name, pilot = pilot, seconds = seconds, length = length, day = DateTime.UtcNow.Ticks / TimeSpan.TicksPerDay, at = new ushort[n], lat = new short[n], vert = new short[n] };
            for (int i = 0; i < n; i++)
            {
                g.at[i] = (ushort)Mathf.Clamp(Mathf.RoundToInt(samples[i].x * 100), 0, 65535);
                g.lat[i] = (short)Mathf.Clamp(Mathf.RoundToInt(samples[i].y * 100), -32000, 32000);
                g.vert[i] = (short)Mathf.Clamp(Mathf.RoundToInt(samples[i].z * 100), -32000, 32000);
            }
            var raw = new byte[n * 6];
            Buffer.BlockCopy(g.at, 0, raw, 0, n * 2); Buffer.BlockCopy(g.lat, 0, raw, n * 2, n * 2); Buffer.BlockCopy(g.vert, 0, raw, n * 4, n * 2);
            g.data = Convert.ToBase64String(raw);
            return g;
        }

        /// <summary>Where it was at this many seconds into its lap: metres along the line, and off it.</summary>
        internal float Read(float time, out float la, out float ve)
        {
            la = ve = 0;
            if (!Unpack()) return 0;
            int lo = 0, hi = at.Length - 1; float t = time * 100;
            if (t >= at[hi]) { la = lat[hi] * .01f; ve = vert[hi] * .01f; return hi * Every + (t - at[hi]) * .01f * 45; }
            while (hi - lo > 1) { int mid = (lo + hi) / 2; if (at[mid] <= t) lo = mid; else hi = mid; }
            float f = Mathf.Clamp01((t - at[lo]) / Mathf.Max(1, at[hi] - at[lo]));
            la = Mathf.Lerp(lat[lo], lat[hi], f) * .01f; ve = Mathf.Lerp(vert[lo], vert[hi], f) * .01f;
            return (lo + f) * Every;
        }
        /// <summary>When it passed this point of the lap.</summary>
        internal float TimeAt(float s)
        {
            if (!Unpack()) return 0;
            float x = Mathf.Clamp(s / Every, 0, at.Length - 1.001f); int i = (int)x;
            return Mathf.Lerp(at[i], at[i + 1], x - i) * .01f;
        }

        // ---------------------------------------------------------------- shelf
        static string Shelf { get { return Path.Combine(Application.persistentDataPath, Application.isEditor ? "tapes-editor" : "tapes"); } }
        static string FileOf(string track, string pilot) { return Path.Combine(Shelf, Clean(track) + "@" + Clean(pilot) + ".json"); }
        static string Clean(string s) { var o = new System.Text.StringBuilder(); foreach (char c in s ?? "") if (char.IsLetterOrDigit(c) || c == '-' || c == '_') o.Append(c); return o.Length == 0 ? "x" : o.ToString(0, Mathf.Min(48, o.Length)); }

        public const string Mine = "you";
        const string PilotKey = "speed.tapes.pilot";
        /// <summary>A random id made on this headset, so a friend's tapes replace their older ones. It says nothing about you.</summary>
        public static string PilotId
        {
            get
            {
                string id = PlayerPrefs.GetString(PilotKey, "");
                if (id.Length < 8) { id = Guid.NewGuid().ToString("N").Substring(0, 16); PlayerPrefs.SetString(PilotKey, id); PlayerPrefs.Save(); }
                return id;
            }
        }

        public static SkyjackGhost Load(string track, string pilot)
        {
            try
            {
                string file = FileOf(track, pilot);
                if (!File.Exists(file)) return null;
                var g = JsonUtility.FromJson<SkyjackGhost>(File.ReadAllText(file));
                return g != null && g.Good && g.track == track ? g : null;
            }
            catch (Exception e) { Debug.LogWarning("TAPES " + e.Message); return null; }
        }
        public static List<SkyjackGhost> Friends(string track)
        {
            var list = new List<SkyjackGhost>();
            try
            {
                if (!Directory.Exists(Shelf)) return list;
                foreach (var file in Directory.GetFiles(Shelf, Clean(track) + "@*.json"))
                {
                    if (Path.GetFileNameWithoutExtension(file).EndsWith("@" + Mine, StringComparison.Ordinal)) continue;
                    var g = JsonUtility.FromJson<SkyjackGhost>(File.ReadAllText(file));
                    if (g != null && g.Good && g.track == track) list.Add(g);
                }
            }
            catch (Exception e) { Debug.LogWarning("TAPES " + e.Message); }
            list.Sort((a, b) => a.seconds.CompareTo(b.seconds));
            return list;
        }
        /// <summary>Keeps a lap if it is faster than the one on the shelf. True when it was kept.</summary>
        public static bool Keep(SkyjackGhost g, string pilot)
        {
            if (g == null || !g.Good) return false;
            var old = Load(g.track, pilot);
            if (old != null && old.seconds <= g.seconds) return false;
            try
            {
                Directory.CreateDirectory(Shelf);
                string file = FileOf(g.track, pilot), temp = file + ".new";
                File.WriteAllText(temp, JsonUtility.ToJson(g));
                if (File.Exists(file)) File.Delete(file);
                File.Move(temp, file);
                return true;
            }
            catch (Exception e) { Debug.LogWarning("TAPES " + e.Message); return false; }
        }

        // ---------------------------------------------------------------- look
        /// <summary>A flyer drawn in light: swept delta, body and legs, bright at the edges. White, tinted by its material block.</summary>
        internal static Mesh Shape()
        {
            var b = new SpeedMeshBuilder { Shade = false };
            Color edge = new Color(1, 1, 1, .85f), skin = new Color(1, 1, 1, .16f), body = new Color(1, 1, 1, .34f);
            Vector3 nose = new Vector3(0, .35f, 1.5f), tail = new Vector3(0, .30f, -.7f);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 tip = new Vector3(s * 2.3f, .18f, -1.0f), notch = new Vector3(s * .9f, .26f, -.55f);
                b.QuadColors(nose, tip, notch, tail, skin, skin, skin, skin);
                Bar(b, nose, tip, .045f, edge); Bar(b, tip, notch, .035f, edge); Bar(b, notch, tail, .035f, edge);
                Bar(b, new Vector3(s * .12f, -.18f, .1f), new Vector3(s * .16f, -.35f, -1.35f), .11f, body); // legs, trailing
                Bar(b, new Vector3(s * .22f, 0, .55f), new Vector3(s * .55f, .25f, .75f), .06f, body);         // arms to the bar
            }
            Bar(b, new Vector3(0, -.05f, .75f), new Vector3(0, -.2f, 0), .20f, body);
            Bar(b, new Vector3(0, .06f, .80f), new Vector3(0, .10f, 1.05f), .14f, edge);
            Bar(b, nose, tail, .03f, edge);
            var mesh = b.Build("Flyer of light"); mesh.name = "Flyer of light";
            return mesh;
        }
        static void Bar(SpeedMeshBuilder b, Vector3 a, Vector3 c, float r, Color ink)
        {
            Vector3 way = (c - a).normalized, u = Vector3.Cross(way, Mathf.Abs(way.y) > .9f ? Vector3.right : Vector3.up).normalized * r, v = Vector3.Cross(way, u).normalized * r;
            b.QuadColors(a - u, a + u, c + u, c - u, ink, ink, ink, ink);
            b.QuadColors(a - v, a + v, c + v, c - v, ink, ink, ink, ink);
        }
    }
}
#endif
