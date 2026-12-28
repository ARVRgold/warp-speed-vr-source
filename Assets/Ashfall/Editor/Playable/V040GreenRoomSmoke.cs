#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Unity.Profiling;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// THE GREEN ROOM (0.4.0) in the game, in one run: a waves match in which the player rides the moon up, a whole free-for-all against the bots
    /// (who falls where goes to kills.csv, where everybody is to places.csv), pictures of every room with the moon at its three stops, the cost of
    /// the moon and of every view, and a short look at the two team modes.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V040GreenRoomSmoke.Run -greenOutput &lt;dir&gt;
    ///     [-greenShots &lt;shots.json&gt;] [-greenMatch 150] [-greenParts ride,match,views,cost,teams]
    ///     [-greenControl &lt;map id&gt;=&lt;its shots.json&gt;,...: the same cost of views on arenas that are in the game already] -logFile &lt;dir&gt;/unity.log
    /// </summary>
    [InitializeOnLoad]
    public static class V040GreenRoomSmoke
    {
        const string Key = "Speed.V040GreenRoomSmoke"; static string MapId { get { return SessionState.GetString(Key + ".map", "forge:green-room"); } } const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        [Serializable] sealed class Shot { public string name = ""; public float[] position = null, lookAt = null; public float fov = 90f; }
        [Serializable] sealed class Shots { public Shot[] shots = null; }
        static IEnumerator running; static readonly StringBuilder report = new StringBuilder(); static string Out { get { return SessionState.GetString(Key, "."); } }
        static readonly Stack<IEnumerator> nested = new Stack<IEnumerator>();
        static V040GreenRoomSmoke() { EditorApplication.playModeStateChanged += Changed; }
        static string Arg(string name, string fallback) { string v = R23PlayableBuild.Argument(name); return string.IsNullOrEmpty(v) ? fallback : v; }

        public static void Run()
        {
            string output = Arg("-greenOutput", ""); if (output == "") throw new Exception("-greenOutput <dir> required"); EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false;
            Directory.CreateDirectory(output); SessionState.SetString(Key, output); SessionState.SetString(Key + ".shots", Arg("-greenShots", "")); SessionState.SetInt(Key + ".match", int.Parse(Arg("-greenMatch", "150"), CultureInfo.InvariantCulture)); SessionState.SetString(Key + ".parts", Arg("-greenParts", "ride,match,views,cost,teams")); SessionState.SetString(Key + ".map", Arg("-greenMap", "forge:green-room")); SessionState.SetString(Key + ".control", Arg("-greenControl", ""));
            SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return; if (state == PlayModeStateChange.EnteredPlayMode) { running = Exercise(); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode) { EditorApplication.update -= Pump; running = null; SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
        static int pumped = -1;
        static void Pump()
        {
            if (running == null || Time.frameCount == pumped) return; pumped = Time.frameCount;
            try
            {
                while (nested.Count > 0) { if (nested.Peek().MoveNext()) { var inner = nested.Peek().Current as IEnumerator; if (inner != null) { nested.Push(inner); continue; } return; } nested.Pop(); }
                if (!running.MoveNext()) { running = null; return; } var first = running.Current as IEnumerator; if (first != null) nested.Push(first);
            }
            catch (Exception e) { Debug.LogException(e); Finish(false, "exception: " + e.Message); }
        }
        static void Note(string line) { report.AppendLine(line); Debug.Log("GREEN ROOM " + line); try { File.WriteAllText(Path.Combine(Out, "result.txt"), report.ToString()); } catch (IOException) { } }
        static void Finish(bool pass, string why) { Note((pass ? "PASS " : "FAIL ") + why); SessionState.SetBool(Key + ".pass", pass); running = null; nested.Clear(); EditorApplication.isPlaying = false; }

        // ---- pictures

        /// <summary>The game draws a floor's furniture by the distance to the player's head: for a camera of our own it has to be told where that one stands (null: the player's head again).</summary>
        static void Present(R23PlayableLoop loop, Vector3? eye)
        {
            var map = loop.Map; map.GetType().GetProperty("ForgeFreezePresentation", Any).SetValue(map, eye.HasValue); if (eye.HasValue) map.GetType().GetMethod("ForgePresentFor", Any).Invoke(map, new object[] { eye.Value });
        }
        static Camera Eye(R23PlayableLoop loop, Vector3 at, Quaternion turn, float fov) { var c = new GameObject("Green room camera").AddComponent<Camera>(); c.CopyFrom(loop.Rig.Head); c.enabled = false; c.stereoTargetEye = StereoTargetEyeMask.None; c.fieldOfView = fov; c.aspect = 16f / 9f; c.nearClipPlane = .04f; c.transform.SetPositionAndRotation(at, turn); return c; }
        static void Picture(R23PlayableLoop loop, string name, Vector3 at, Quaternion turn, float fov = 59f)
        {
            Present(loop, at); var camera = Eye(loop, at, turn, fov); const int W = 1600, H = 900; var rt = RenderTexture.GetTemporary(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB, 4); var flat = RenderTexture.GetTemporary(W, H, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var was = RenderTexture.active;
            try { camera.targetTexture = rt; camera.Render(); Graphics.Blit(rt, flat); RenderTexture.active = flat; var pixels = new Texture2D(W, H, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, W, H), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(Out, name + ".jpg"), pixels.EncodeToJPG(90)); UnityEngine.Object.Destroy(pixels); }
            finally { RenderTexture.active = was; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); RenderTexture.ReleaseTemporary(flat); UnityEngine.Object.Destroy(camera.gameObject); Present(loop, null); }
        }
        static void Look(R23PlayableLoop loop, string name, Vector3 from, Vector3 to, float fov = 59f) { var map = loop.Map.transform; Vector3 a = map.TransformPoint(from), b = map.TransformPoint(to); Picture(loop, name, a, Quaternion.LookRotation(b - a), fov); }
        static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }
        static Vector3 V(float[] p) { return new Vector3(p[0], p[1], p[2]); }

        // ---- matches

        static bool started;
        /// <summary>Sends the bots away (nobody shoves the passenger, no roads across the pictures) or lets them come back.</summary>
        static void Quiet(bool on) { var bots = R26BotRuntime.Active; if (bots == null) return; if (on) typeof(R26BotRuntime).GetMethod("Clear", Any).Invoke(bots, new object[] { false }); bots.enabled = !on; }
        static IEnumerator Start(R23PlayableLoop loop, R24PlayableMatchRules rules, string what)
        {
            started = false; Quiet(false); float asked = Time.realtimeSinceStartup, until = asked + 150f; var before = loop.ActualMatchRules; typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", Any).Invoke(loop, new object[] { rules });
            for (int i = 0; i < 3; i++) yield return null;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == MapId && !ReferenceEquals(loop.ActualMatchRules, before))) { if (loop.Failure != null) break; yield return null; }
            if (!loop.MatchActive || loop.Map.MapId != MapId) { Finish(false, what + " did not start: " + loop.Failure); yield break; }
            loop.StartPlaying(); until = Time.realtimeSinceStartup + 20f; while ((R26BotRuntime.Active == null || R26BotRuntime.Active.Count == 0) && Time.realtimeSinceStartup < until) yield return null;
            started = true; Note(what + ": " + loop.ActualMatchRules.Mode + ", teams " + loop.ActualMatchRules.Teams + ", bots " + (R26BotRuntime.Active == null ? 0 : R26BotRuntime.Active.Count) + ", ready after " + (Time.realtimeSinceStartup - asked).ToString("0.0") + " s, match clock " + loop.MatchClock.ToString("0.0") + ", " + SpeedMoon.State);
        }

        static IEnumerator Exercise()
        {
            report.Length = 0; string root = Path.Combine(Out, "progress-root"), parts = SessionState.GetString(Key + ".parts", ""), wrong = ""; if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset();
            R23PlayableLoop loop = null; float until = Time.realtimeSinceStartup + 180f; while (Time.realtimeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Finish(false, "boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            var clock = typeof(SpeedMoon).GetField("clock", Any); var onMoon = typeof(R23VRRig).GetProperty("OnMoon", Any); var riding = typeof(SpeedMoon).GetProperty("Riding", Any);

            if (parts.Contains("ride"))
            {
                // The player steps onto the moon while it rests as the trapdoor's lid and does nothing at all; it has to take the player to the top floor.
                yield return Start(loop, R24PlayableMatchRules.ForPreset("waves", MapId).With("npc_damage", 0f), "waves"); if (!started) yield break;
                Quiet(true); string lost = "never";   // nobody shoves the passenger
                var moon = SpeedMoon.Active; if (moon == null) { Finish(false, "no moon"); yield break; }
                loop.Rig.SetSpawn(moon.transform.TransformPoint(V(.4f, .03f, .2f)), moon.transform.TransformPoint(V(3f, 1f, -2f))); var hurt = Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath; Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath = amount => true; var stand = (Action<float>)Delegate.CreateDelegate(typeof(Action<float>), loop.Rig, typeof(R23VRRig).GetMethod("StandForTest", Any)); for (int i = 0; i < 20; i++) { yield return null; stand(Mathf.Min(Time.deltaTime, .05f)); }
                Vector3 stood = moon.transform.InverseTransformPoint(loop.Rig.transform.position); float low = 9f, high = -9f, drift = 0f, moved = 0f; int frames = 0, carried = 0, shot = 0; Vector3 last = stood; double from = loop.MatchClock; float real = Time.realtimeSinceStartup;
                while (loop.MatchActive && loop.MatchClock < 84 && Time.realtimeSinceStartup - real < 125f)
                {
                    yield return null; stand(Mathf.Min(Time.deltaTime, .05f)); Vector3 p = moon.transform.InverseTransformPoint(loop.Rig.transform.position); frames++; bool on = (bool)onMoon.GetValue(loop.Rig); if (on) carried++; else if (lost == "never" && carried > 0) lost = "at " + loop.MatchClock.ToString("0.00") + " s, on the deck " + p.ToString("F2") + ", moving " + loop.Rig.MotionVelocity.ToString("F2"); low = Mathf.Min(low, p.y); high = Mathf.Max(high, p.y); drift = Mathf.Max(drift, new Vector2(p.x - stood.x, p.z - stood.z).magnitude); moved = Mathf.Max(moved, moon.transform.localPosition.y);
                    last = moon.transform.localPosition; if (shot < 6 && loop.MatchClock > new[] { 20.0, 33.5, 36.0, 42.0, 74.0, 82.0 }[shot]) { var h = loop.Rig.Head.transform; Picture(loop, "ride-" + shot, h.position, Quaternion.Euler(shot == 1 ? 12f : 4f, new[] { 90f, 60f, 20f, 200f, 300f, 10f }[shot], 0f), 80f); shot++; }
                }
                Vector3 end = moon.transform.InverseTransformPoint(loop.Rig.transform.position); loop.Rig.enabled = true; Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath = hurt; bool rode = moved > 14.9f && last.y < 5.3f && last.x > 7f && drift < .5f && low > -.12f && high < .35f;
                Note("ride: match clock " + from.ToString("0.0") + " to " + loop.MatchClock.ToString("0.0") + ", " + frames + " frames, moon up to " + moved.ToString("0.00") + " m and then down to " + last.ToString("F1") + ", feet over the deck " + low.ToString("0.000") + " to " + high.ToString("0.000") + " m, slid " + drift.ToString("0.000") + " m, ends at " + end.ToString("F2") + ", held in " + carried + " frames, deck lost " + lost + (rode ? "" : "  NOT CARRIED"));
                if (!rode) wrong += " the moon lost the player;";
            }

            if (parts.Contains("match"))
            {
                int limit = SessionState.GetInt(Key + ".match", 150); yield return Start(loop, R24PlayableMatchRules.ForPreset("free_for_all", MapId).With("time_limit", limit).With("score_limit", 0), "free for all"); if (!started) yield break;
                var bots = R26BotRuntime.Active; var kills = new StringBuilder("t,victim,x,y,z\n"); var places = new StringBuilder("t,who,x,y,z,onmoon\n"); int most = 0, riders = 0, samples = 0; double contact = -1, firstShot = -1, last = -1; var map = loop.Map.transform; int shots0 = bots.ShotsFired; int[] times = { 8, 24, 34, 50, 62, 74, 88, 102, 114, 128, 140 }; int shot = 0; double worst = 0, sum = 0; int n = 0;
                int deaths0 = bots.BotDeaths, hits0 = bots.HitsOnPlayer; var where = new Dictionary<int, Vector3>(); float real = Time.realtimeSinceStartup; int frames = 0;
                while (loop.MatchActive && Time.realtimeSinceStartup - real < limit + 45f)
                {
                    yield return null; frames++; double t = loop.MatchClock; most = Mathf.Max(most, bots.Count); if (firstShot < 0 && bots.ShotsFired > shots0) firstShot = t; sum += bots.LastAverageMs; worst = Math.Max(worst, bots.LastAverageMs); n++; if (contact < 0 && bots.BotDeaths > deaths0) contact = t;
                    for (int i = 0; i < bots.Count; i++) { var a = bots.ReadBotAvatar(i); if (a != null && a.Visible && a.Head != null) { where[i] = map.InverseTransformPoint(a.Head.position); continue; } Vector3 p; if (where.TryGetValue(i, out p)) { where.Remove(i); kills.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0:0.0},bot{1},{2:0.00},{3:0.00},{4:0.00}", t, i, p.x, p.y, p.z)); } }
                    if (t - last >= .5)
                    {
                        last = t; var m = SpeedMoon.Active;
                        for (int i = 0; i < bots.Count; i++) { var a = bots.ReadBotAvatar(i); if (a == null || !a.Visible || a.Head == null) continue; Vector3 p = map.InverseTransformPoint(a.Head.position), q = m == null ? Vector3.one * 99f : m.transform.InverseTransformPoint(a.Head.position); bool on = Mathf.Abs(q.x) < 3.5f && Mathf.Abs(q.z) < 2.2f && q.y > .6f && q.y < 2.2f; samples++; if (on) riders++; places.AppendLine(string.Format(CultureInfo.InvariantCulture, "{0:0.0},bot{1},{2:0.00},{3:0.00},{4:0.00},{5}", t, i, p.x, p.y, p.z, on ? 1 : 0)); }
                    }
                    if (shot < times.Length && t > times[shot]) { Fight(loop, bots, "fight-" + times[shot].ToString("000")); shot++; }
                }
                int fell = bots.BotDeaths - deaths0; File.WriteAllText(Path.Combine(Out, "kills.csv"), kills.ToString()); File.WriteAllText(Path.Combine(Out, "places.csv"), places.ToString());
                Note("match: " + (Time.realtimeSinceStartup - real).ToString("0") + " s, " + frames + " frames, most bots " + most + ", first shot at " + firstShot.ToString("0.0") + " s, first death at " + contact.ToString("0.0") + " s, deaths " + fell + ", shots " + (bots.ShotsFired - shots0) + ", hits on the player " + (bots.HitsOnPlayer - hits0) + ", on the moon " + riders + " of " + samples + " places, bot time " + (sum / Math.Max(1, n)).ToString("0.00") + " ms a frame, at most " + worst.ToString("0.00") + ", results reached " + !loop.MatchActive);
                if (loop.MatchActive) wrong += " no results;"; if (fell < 8) wrong += " hardly anybody fell;"; for (int i = 0; i < 30; i++) yield return null;
            }

            if (parts.Contains("views"))
            {
                if (loop.Map.MapId != MapId || SpeedMoon.Active == null) { yield return Start(loop, R24PlayableMatchRules.ForPreset("free_for_all", MapId).With("time_limit", 30).With("score_limit", 0), "for the pictures"); if (!started) yield break; until = Time.realtimeSinceStartup + 60f; while (loop.MatchActive && Time.realtimeSinceStartup < until) yield return null; }
                string file = SessionState.GetString(Key + ".shots", ""); var list = file == "" ? new Shots { shots = new Shot[0] } : JsonUtility.FromJson<Shots>(File.ReadAllText(file)); var moon = SpeedMoon.Active; double[] stops = { 10, 50, 90 }; string[] stop = { "west", "top", "east" }; int at = 0; Quiet(true); for (int i = 0; i < 90; i++) yield return null;
                var step = (Action<R23PlayableLoop, float, bool, bool>)Delegate.CreateDelegate(typeof(Action<R23PlayableLoop, float, bool, bool>), typeof(SpeedMoon).GetMethod("Step", Any)); Action<double> moonAt = t => { clock.SetValue(moon, t); step(loop, 0f, false, false); };
                foreach (var s in list.shots) { bool well = s.name.StartsWith("0"); int k = at++ % 3; yield return null; moonAt(stops[k]); Look(loop, s.name + (well ? "-" + stop[k] : ""), V(s.position), V(s.lookAt)); }
                foreach (double t in new[] { 32.5, 34.5, 36.5, 73.5, 75.5 }) { yield return null; moonAt(t); Look(loop, "05-moon-riding-" + t.ToString("0.0", CultureInfo.InvariantCulture), V(11.6f, 6.65f, 3.6f), V(0f, 7.5f, 0f), 66f); }
                yield return null; moonAt(50.0); Look(loop, "06-on-the-moon-top", V(-2.2f, 16.65f, 1.2f), V(8f, 12f, -2f), 70f); yield return null; moonAt(90.0); Look(loop, "07-moon-east-from-dock", V(7.5f, 6.65f, 4.6f), V(7f, 5.6f, -3f), 74f); yield return null; moonAt(10.0); Look(loop, "08-moon-west-from-stage", V(.4f, 1.65f, 3.4f), V(-7.5f, .4f, -.6f), 66f);
                // The card in the map picker shows the moon's face: a choice of pictures of it.
                float[][] cards = { new[] { 10f, 2.5f, 3.2f, -4.6f, -6.5f, 1f, 0f, 75f }, new[] { 10f, -1f, 2.2f, 4.7f, -7.5f, 1f, 0f, 80f }, new[] { 34.5f, 3.5f, 6.65f, -8.5f, -4f, 7f, 0f, 70f }, new[] { 36f, 1f, 6.65f, -6.6f, -3f, 9f, 0f, 80f }, new[] { 50f, 9f, 16.4f, -4.5f, 0f, 14.4f, 0f, 70f }, new[] { 50f, 0f, 11.65f, -7.5f, 0f, 14.2f, 0f, 80f },
                    new[] { 50f, 0f, 11.65f, 7.5f, 0f, 14.2f, 0f, 80f }, new[] { 90f, 1.5f, 1.65f, -5.6f, 7f, 4.3f, 0f, 75f }, new[] { 90f, 1.4f, 1.65f, 4.6f, 7.5f, 4f, -.5f, 75f }, new[] { 90f, .5f, 6.9f, -6f, 7.5f, 5f, 0f, 75f }, new[] { 90f, -1f, 11.6f, -5.8f, 6.5f, 5f, 0f, 70f }, new[] { 35.5f, 6f, 1.65f, 4.6f, -3f, 7.5f, 0f, 80f },
                    new[] { 34f, 4f, 1.65f, -4.6f, -5f, 5.4f, 0f, 80f }, new[] { 33f, 2f, 1.65f, 4.4f, -6f, 3.6f, 0f, 80f }, new[] { 75f, -1f, 4.2f, 4.7f, 5f, 8f, 0f, 80f }, new[] { 34.5f, 3.6f, 6.65f, 6.2f, -4.4f, 6.4f, 0f, 80f } };
                for (int i = 0; i < cards.Length; i++) { var q = cards[i]; yield return null; moonAt(q[0]); Look(loop, "card-" + i.ToString("00"), V(q[1], q[2], q[3]), V(q[4], q[5], q[6]), q[7] * .74f); }

                // Cost of the moon: time, garbage; and what a frame draws from the places that see most.
                clock.SetValue(moon, 29.5); for (int i = 0; i < 100; i++) step(loop, .0139f, false, false);
                var recorder = UnityEngine.Profiling.Recorder.Get("GC.Alloc"); recorder.FilterToCurrentThread(); recorder.enabled = false; recorder.enabled = true; for (int i = 0; i < 500; i++) step(loop, .0139f, false, false); recorder.enabled = false; int garbage = recorder.sampleBlockCount; recorder.CollectFromAllThreads();
                clock.SetValue(moon, 29.5); var watch = Stopwatch.StartNew(); for (int i = 0; i < 700; i++) step(loop, .0139f, false, false); watch.Stop(); Note("moon: one step while it rides " + (watch.Elapsed.TotalMilliseconds / 700).ToString("0.0000") + " ms on this computer, garbage allocations in 500 steps " + garbage + ", " + SpeedMoon.State); if (garbage > 0) wrong += " the moon makes garbage;";
                yield return null;
            }

            if (parts.Contains("cost")) { yield return Live(loop, "cost"); if (!started) yield break; yield return Cost(loop, JsonUtility.FromJson<Shots>(File.ReadAllText(SessionState.GetString(Key + ".shots", ""))).shots, "view ", "green-room"); }

            foreach (string control in SessionState.GetString(Key + ".control", "").Split(','))
            {
                if (control.IndexOf('=') < 0) continue; string mine = MapId, other = control.Substring(0, control.IndexOf('=')), places = control.Substring(control.IndexOf('=') + 1); SessionState.SetString(Key + ".map", other);
                yield return Live(loop, "control " + other); if (!started) yield break;
                yield return Cost(loop, JsonUtility.FromJson<Shots>(File.ReadAllText(places)).shots, other + " ", other.Replace("forge:", "")); SessionState.SetString(Key + ".map", mine);
            }

            if (parts.Contains("teams")) foreach (string preset in new[] { "team_respawn", "team_revive" })
            {
                yield return Start(loop, R24PlayableMatchRules.ForPreset(preset, MapId), preset); if (!started) yield break; var bots = R26BotRuntime.Active; int shots = bots.ShotsFired; float real = Time.realtimeSinceStartup; while (loop.MatchActive && Time.realtimeSinceStartup - real < 28f) yield return null;
                Note(preset + ": bots " + bots.Count + ", shots in 28 s " + (bots.ShotsFired - shots) + ", fell " + bots.BotDeaths + ", still on " + loop.MatchActive); if (bots.ShotsFired == shots) wrong += " no shots in " + preset + ";"; Fight(loop, bots, preset);
            }
            Finish(wrong == "", wrong == "" ? "rides, fights and stays in its budget" : wrong);
        }

        /// <summary>The state in which every map's views are measured: a free-for-all that has been going for 25 s.</summary>
        static IEnumerator Live(R23PlayableLoop loop, string what)
        {
            yield return Start(loop, R24PlayableMatchRules.ForPreset("free_for_all", MapId).With("time_limit", 600).With("score_limit", 0), what); if (!started) yield break;
            float until = Time.realtimeSinceStartup + 60f; while (loop.MatchClock < 25 && Time.realtimeSinceStartup < until) yield return null; if (!loop.MatchActive || loop.MatchClock < 25) { started = false; Finish(false, what + ": the match stopped"); }
        }

        /// <summary>What a frame costs from every picture's place while the bots fight, the same way for every map: the player's head stands there (what is far from it is simplified or hidden),
        /// its own camera draws nothing, so the picture's camera is all there is. What is drawn goes to cost-(map).csv by the thing it belongs to.</summary>
        static IEnumerator Cost(R23PlayableLoop loop, Shot[] shots, string head, string file)
        {
            var hurt = Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath; Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath = amount => true; var own = loop.Rig.Head; int mask = own.cullingMask; own.cullingMask = 0;
            var calls = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count"); var tris = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count"); var pass = ProfilerRecorder.StartNew(ProfilerCategory.Render, "SetPass Calls Count"); var target = new RenderTexture(1680, 1760, 24);
            long c0 = 0, t0 = 0, p0 = 0, cs = 0, ts = 0, cm = 0, tm = 0; int n = 0; var table = new StringBuilder("view,thing,renderers,parts,triangles\n");
            for (int i = 0; i < 6; i++) yield return null; for (int i = 0; i < 6; i++) { c0 += calls.LastValue; t0 += tris.LastValue; p0 += pass.LastValue; yield return null; }
            Note(head + "nothing at all: draw calls " + c0 / 6 + ", triangles " + t0 / 6 + ", match clock " + loop.MatchClock.ToString("0"));
            foreach (var s in shots)
            {
                Vector3 a = loop.Map.transform.TransformPoint(V(s.position)), b = loop.Map.transform.TransformPoint(V(s.lookAt)); loop.Rig.SetSpawn(a + Vector3.down * 1.6f, b + Vector3.down * 1.6f);
                var c = Eye(loop, a, Quaternion.LookRotation(b - a), 96f); c.cullingMask = mask; c.aspect = 1680f / 1760f; c.targetTexture = target; c.enabled = true;
                for (int i = 0; i < 6; i++) { loop.Rig.transform.position += a - own.transform.position; Present(loop, a); yield return null; }
                long c1 = 0, t1 = 0, p1 = 0; for (int i = 0; i < 6; i++) { loop.Rig.transform.position += a - own.transform.position; c1 += calls.LastValue; t1 += tris.LastValue; p1 += pass.LastValue; yield return null; }
                Things(s.name, c, table); UnityEngine.Object.Destroy(c.gameObject);
                c1 = (c1 - c0) / 6; t1 = (t1 - t0) / 6; cs += c1; ts += t1; cm = Math.Max(cm, c1); tm = Math.Max(tm, t1); n++; Note(head + s.name + ": draw calls " + c1 + ", set-pass " + ((p1 - p0) / 6) + ", triangles " + t1);
            }
            Present(loop, null); own.cullingMask = mask; Ashfall.Integration.Playable.Speed.AllNighter.RiffMods.CheatDeath = hurt; File.WriteAllText(Path.Combine(Out, "cost-" + file + ".csv"), table.ToString());
            Note(head + "all " + n + ": draw calls mean " + cs / Math.Max(1, n) + " most " + cm + ", triangles mean " + ts / Math.Max(1, n) + " most " + tm + ", bots " + (R26BotRuntime.Active == null ? 0 : R26BotRuntime.Active.Count) + ", match clock " + loop.MatchClock.ToString("0")); calls.Dispose(); tris.Dispose(); pass.Dispose(); target.Release();
        }
        static void Things(string view, Camera c, StringBuilder table)
        {
            var planes = GeometryUtility.CalculateFrustumPlanes(c); var sum = new Dictionary<string, long[]>();
            foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>())
            {
                if (!r.enabled || !r.isVisible || r.forceRenderingOff || (c.cullingMask & (1 << r.gameObject.layer)) == 0 || !GeometryUtility.TestPlanesAABB(planes, r.bounds)) continue;
                var filter = r.GetComponent<MeshFilter>(); var skin = r as SkinnedMeshRenderer; var mesh = skin != null ? skin.sharedMesh : filter != null ? filter.sharedMesh : null; long t = 0; int parts = mesh == null ? 1 : mesh.subMeshCount; if (mesh != null) for (int i = 0; i < parts; i++) t += mesh.GetIndexCount(i) / 3;
                string name = r.name; for (var up = r.transform.parent; up != null; up = up.parent) name = up.name + "/" + name; var steps = name.Split('/'); name = string.Join("/", steps, 0, Math.Min(4, steps.Length)).Replace(',', ' ');
                name = System.Text.RegularExpressions.Regex.Replace(name, "[0-9]+", "#"); long[] v; if (!sum.TryGetValue(name, out v)) sum[name] = v = new long[3]; v[0]++; v[1] += parts; v[2] += t;
            }
            foreach (var v in sum) table.AppendLine(view + "," + v.Key + "," + v.Value[0] + "," + v.Value[1] + "," + v.Value[2]);
        }

        /// <summary>A bot that moves, from behind its shoulder: the arena the way it is played.</summary>
        static void Fight(R23PlayableLoop loop, R26BotRuntime bots, string name)
        {
            for (int k = 0; k < bots.Count; k++)
            {
                var a = bots.ReadBotAvatar((k + name.Length + name[name.Length - 1]) % bots.Count); if (a == null || !a.Visible || a.Head == null) continue; Vector3 front = Vector3.ProjectOnPlane(a.Head.forward, Vector3.up).normalized, look = a.Head.position + front * 3f, eye = a.Head.position - front * 2.6f + Vector3.Cross(Vector3.up, front) * .8f + Vector3.up * .45f;
                RaycastHit wall; Vector3 d = eye - a.Head.position; if (Physics.Raycast(a.Head.position, d.normalized, out wall, d.magnitude + .2f, 1 | (1 << 8), QueryTriggerInteraction.Ignore)) { if (wall.distance < 1.1f) continue; eye = a.Head.position + d.normalized * (wall.distance - .25f); }
                Picture(loop, name, eye, Quaternion.LookRotation(look - eye), 66f); return;
            }
        }
    }
}
#endif
