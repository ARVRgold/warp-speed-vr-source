#if UNITY_6000_0_OR_NEWER && (UNITY_EDITOR || UNITY_STANDALONE)
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Reflection;
using UnityEngine;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// How smoothly do the others move on this machine's screen (0.5.2)? At the end of every frame it looks where each friend, each rival's ribbon and each foe of THE PIT is drawn.
    /// A hop is how far a thing lands beside the place where it would be had it kept its speed since the frame before. Desktop tests only; tools/smooth-check.py reads the lines.
    /// </summary>
    [DefaultExecutionOrder(32000)]
    sealed class R52NetBotSmooth : MonoBehaviour
    {
        sealed class Track { internal string Kind; internal Vector3 At, Step; internal int Seen, Frames, Moving, Jumps; internal readonly List<float> Hops = new List<float>(); internal double Way; }
        internal Action<string, string> Tell; internal R23PlayableLoop Root; readonly Dictionary<object, Track> tracks = new Dictionary<object, Track>(); R24LanRemoteAvatar[] friends = new R24LanRemoteAvatar[0]; float look, tell = 20f; int frame; float before; readonly List<float> apart = new List<float>();
        static readonly FieldInfo Remotes = typeof(SkyjackRun).GetField("remotes", BindingFlags.Instance | BindingFlags.NonPublic); FieldInfo place, seen;
        void LateUpdate()
        {
            frame++; float dt = Time.unscaledDeltaTime; if (Time.realtimeSinceStartup > look) { look = Time.realtimeSinceStartup + 1f; friends = FindObjectsByType<R24LanRemoteAvatar>(); }
            foreach (var f in friends) if (f != null && f.Visible) { var h = f.Head; if (h != null && h.gameObject.activeInHierarchy) Step(f, "friend", h.position, dt); }
            var race = Root == null ? null : Root.Heist; if (race != null && Remotes != null) { var all = Remotes.GetValue(race) as Array; if (all != null) foreach (object m in all) { if (m == null) continue; if (place == null) { place = m.GetType().GetField("Pos", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic); seen = m.GetType().GetField("Seen", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic); } if (place != null && seen != null && (bool)seen.GetValue(m)) { var at = (Vector3)place.GetValue(m); Step(m, "ribbon", at, dt); if (((Component)race).transform is Transform home) { float near = 1e9f; foreach (var f in friends) if (f != null && f.Visible && f.Head != null) near = Mathf.Min(near, Vector3.Distance(f.Head.position, home.position + at)); if (near < 60f) apart.Add(near); } } } if (race.Racers != null) foreach (var r in race.Racers.All) Step(r, "rival", r.Position, dt); }
            var pit = Root == null || Root.Pit == null ? null : Root.Pit.Stage; if (pit != null && pit.Run != null && !pit.Run.Host) foreach (var f in pit.Run.Foes) if (!f.Dead) Step(f, "foe", f.Pos, dt);
            before = dt; if (Time.realtimeSinceStartup > tell) { tell = Time.realtimeSinceStartup + 20f; Say(); }
        }
        void Step(object who, string kind, Vector3 at, float dt)
        {
            Track t; if (!tracks.TryGetValue(who, out t)) tracks[who] = t = new Track { Kind = kind }; var step = at - t.At; bool next = t.Seen == frame - 1; if (next) t.Frames++; float speed = step.magnitude / Mathf.Max(.001f, dt);
            if (next && t.Step.x < 9e8f && dt < .034f && before < .034f) { if (speed > 170f) t.Jumps++; else if (speed > .4f || t.Step.magnitude > .4f * before) { t.Moving++; t.Way += step.magnitude; t.Hops.Add((step - t.Step * (dt / Mathf.Max(.001f, before))).magnitude); } }
            t.Step = next ? step : new Vector3(1e9f, 0f, 0f); t.At = at; t.Seen = frame;
        }
        internal void Say()
        {
            if (apart.Count > 60) { var a = new List<float>(apart); a.Sort(); Tell?.Invoke("smooth-apart", "body from ribbon, meters: usual " + a[a.Count / 2].ToString("0.00", CultureInfo.InvariantCulture) + ", 95 of 100 under " + a[(int)(a.Count * .95f)].ToString("0.00", CultureInfo.InvariantCulture)); }
            foreach (string kind in new[] { "friend", "ribbon", "rival", "foe" })
            {
                var hops = new List<float>(); int frames = 0, jumps = 0; double way = 0; foreach (var t in tracks.Values) if (t.Kind == kind) { hops.AddRange(t.Hops); frames += t.Frames; jumps += t.Jumps; way += t.Way; } if (hops.Count < 30) continue; hops.Sort(); int over = 0; foreach (float h in hops) if (h > .06f) over++;
                Func<float, string> n = v => v.ToString("0.0000", CultureInfo.InvariantCulture); Tell?.Invoke("smooth", kind + " frames=" + frames + " moving=" + hops.Count + " way=" + way.ToString("0", CultureInfo.InvariantCulture) + " p50=" + n(hops[hops.Count / 2]) + " p95=" + n(hops[(int)(hops.Count * .95f)]) + " p99=" + n(hops[(int)(hops.Count * .99f)]) + " worst=" + n(hops[hops.Count - 1]) + " over6cm=" + n(over / (float)hops.Count) + " jumps=" + jumps);
            }
        }
    }

    public sealed partial class R25NetBot
    {
        R52NetBotSmooth smooth;
        partial void SmoothOn() { smooth = gameObject.AddComponent<R52NetBotSmooth>(); smooth.Root = root; smooth.Tell = (kind, what) => Write(kind, what); }
        partial void SmoothEnd() { if (smooth != null) smooth.Say(); }
    }
}
#endif
