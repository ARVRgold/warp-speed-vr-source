#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Profiling;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.World;

namespace Ashfall.Integration.Playable.Diagnostics
{
    /// <summary>
    /// The frame rate of the whole game in one launch: a fight on every map, a race on every track, one night of waves. Dormant
    /// unless the game was started for it: adb "am start ... --es ashfall_perf_tour all" on a Quest (tools/quest-perf.sh; also --es ashfall_perf_foveation off|auto|on|0..1) or
    /// "-ashfallPerfTour all" on a desktop. "all", "maps", "tracks", "pit", or a comma list of map ids, "track:scrapheap", "pit:dead-air:13" and
    /// "night:forge:amp-sky". It plays silently, on a throwaway profile with everything open, and never touches the player's own.
    /// Answers go to perftour-*.txt in the game's files folder and to the log as lines that start with PERFTOUR.
    /// </summary>
    public sealed class R30PerfTour : MonoBehaviour
    {
        const float Hop = 2.5f, RaceSpeed = 32f;
        static string wanted; static float seconds = 22f;
        R23PlayableLoop root; string output; readonly List<Frames> rows = new List<Frames>(); readonly FrameTiming[] timing = new FrameTiming[1];
        Frames now; float hopped = -9f, turn; bool racing; float along; bool touring;
        /// <summary>The tour is running on a desktop without a headset: a race need not wait for somebody to put one on.</summary>
        internal static bool WithoutHeadset { get; private set; }
        /// <summary>This launch is a tour: nothing of it belongs into the player's own numbers.</summary>
        internal static bool Touring { get { return wanted != null; } }

        /// <summary>The frames of one stop.</summary>
        sealed class Frames
        {
            public string Name; public float LoadSeconds, StartWorst, Worst, WorstAt; public readonly List<float> Ms = new List<float>(4096);
            public double Cpu, Gpu; public int Timed, Drawn, Bots, Guard; public long Memory; public string Error; public float Began; public readonly long[] Cost = new long[3], Dearest = new long[3];   // draw calls, material changes, triangles: sum and most
            public float Average { get { double sum = 0; foreach (float m in Ms) sum += m; return Ms.Count == 0 ? 0f : (float)(1000.0 * Ms.Count / sum); } }
            /// <summary>Frames per second over the slowest hundredth.</summary>
            public float Low
            {
                get { if (Ms.Count == 0) return 0f; var sorted = new List<float>(Ms); sorted.Sort(); int n = Mathf.Max(1, sorted.Count / 100); double sum = 0; for (int i = sorted.Count - n; i < sorted.Count; i++) sum += sorted[i]; return (float)(1000.0 * n / sum); }
            }
            public float Late(float budget) { int late = 0; foreach (float m in Ms) if (m > budget * 1.5f) late++; return Ms.Count == 0 ? 0f : 100f * late / Ms.Count; }
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Ask()
        {
            string list = null, time = null, edge = null;
            try
            {
#if UNITY_ANDROID && !UNITY_EDITOR
                using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer")) using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity")) using (var intent = activity.Call<AndroidJavaObject>("getIntent"))
                { list = intent.Call<string>("getStringExtra", "ashfall_perf_tour"); time = intent.Call<string>("getStringExtra", "ashfall_perf_seconds"); edge = intent.Call<string>("getStringExtra", "ashfall_perf_foveation"); }
#else
                var args = Environment.GetCommandLineArgs();
                for (int i = 0; i + 1 < args.Length; i++) { if (args[i] == "-ashfallPerfTour") list = args[i + 1]; if (args[i] == "-ashfallPerfSeconds") time = args[i + 1]; if (args[i] == "-ashfallPerfFoveation") edge = args[i + 1]; }
#endif
            }
            catch (Exception) { return; }
            if (string.IsNullOrEmpty(list)) return; if (!string.IsNullOrEmpty(edge) && !Foveation.Hold(edge)) { Say("FAILED ashfall_perf_foveation must be off, auto, on or 0..1, not " + edge); return; }
            float s; if (float.TryParse(time, NumberStyles.Float, CultureInfo.InvariantCulture, out s)) seconds = Mathf.Clamp(s, 6f, 120f);
            string profile = Path.Combine(Application.temporaryCachePath, "perftour-profile"); Directory.CreateDirectory(profile);
            File.WriteAllText(Path.Combine(profile, ProgressionRuntime.UnlockAllMarker), "");
            ProgressionRuntime.RootOverride = profile; ProgressionRuntime.Reset(); wanted = list;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Begin() { if (wanted == null) return; var go = new GameObject("Warp Speed performance tour"); DontDestroyOnLoad(go); var tour = go.AddComponent<R30PerfTour>(); tour.StartCoroutine(tour.Tour()); }

        static void Say(string line) { Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, null, "{0}", "PERFTOUR " + line); }

        List<string> Stops()
        {
            var stops = new List<string>(); bool all = wanted == "all";
            if (!all && wanted != "maps" && wanted != "tracks" && wanted != "pit") { foreach (string s in wanted.Split(',')) if (s.Trim().Length > 0) stops.Add(s.Trim()); return stops; }
            if (all || wanted == "maps") foreach (var map in R23MapCatalog.AvailableMaps) stops.Add(map.Id);
            if (all || wanted == "tracks") foreach (var course in SkyjackCourses.All) if (course.Installed) stops.Add("track:" + course.Id);
            if (all) { stops.Add("night:forge:amp-sky"); stops.Add("night:forge:no-vacancy"); }
            // THE PIT: an early room, a late one and the boss of each floor (the number is the beat it starts at).
            if (all || wanted == "pit") foreach (string slug in PitFloors.All) { var floor = PitFloors.Make(slug); if (floor == null) continue; int n = floor.Beats.Length; foreach (int beat in new[] { n * 4 / 10, n * 7 / 10, n - 1 }) stops.Add("pit:" + slug + ":" + beat); }
            return stops;
        }

        // A room of THE PIT with everybody in it alive: nobody shoots, nothing can hurt the tour, and it stands beside one enemy after the other.
        IEnumerator Crawl(Frames row, string what)
        {
            int cut = what.IndexOf(':'), beat = 0; string slug = cut < 0 ? what : what.Substring(0, cut); if (cut >= 0) int.TryParse(what.Substring(cut + 1), out beat);
            if (PitFloors.Make(slug) == null) { row.Error = "no such floor"; yield break; }
            float start = Time.realtimeSinceStartup, give = start + 90f; Watch(row); root.StartPit(new PitTrip { Slug = slug, Beat = beat });
            while (root.Pit == null && Time.realtimeSinceStartup < give) yield return null; if (root.Pit == null) { row.Error = "did not load"; yield break; }
            row.LoadSeconds = Time.realtimeSinceStartup - start; Watch(row); var run = root.Pit.Stage.Run; give = Time.realtimeSinceStartup + 40f;
            while (root.Pit != null && run.Foes.Count == 0 && Time.realtimeSinceStartup < give) { root.Pit.Stage.You.SafeFor = 1f; yield return null; }
            yield return Settle(row); float end = Time.realtimeSinceStartup + seconds; int k = 0;
            while (Time.realtimeSinceStartup < end && root.Pit != null)
            {
                root.Pit.Stage.You.SafeFor = 1f; row.Bots = Mathf.Max(row.Bots, run.Foes.Count);
                if (Time.realtimeSinceStartup - hopped > Hop && run.Foes.Count > 0) { hopped = Time.realtimeSinceStartup; Beside(run.Foes[k++ % run.Foes.Count].Pos); }
                root.Rig.transform.RotateAround(root.Rig.Head.transform.position, Vector3.up, 40f * Time.unscaledDeltaTime); yield return null;
            }
            if (row.Bots == 0) row.Error = "nobody came to the fight";
        }

        IEnumerator Tour()
        {
            touring = true; output = Path.Combine(Application.persistentDataPath, "perftour-" + DateTime.UtcNow.ToString("yyyyMMdd-HHmmss", CultureInfo.InvariantCulture) + ".txt");
            float give = Time.realtimeSinceStartup + 180f;
            while (Time.realtimeSinceStartup < give) { root = FindAnyObjectByType<R23PlayableLoop>(); if (root != null && (root.Ready || root.Failure != null)) break; yield return null; }
            if (root == null || !root.Ready) { Say("FAILED the game never became ready: " + (root == null ? "missing" : root.Failure)); yield break; }
            yield return new WaitForSecondsRealtime(3f); // tracks announce themselves a moment after the lobby
            WithoutHeadset = !root.Rig.DisplayRunning; int pace; if (WithoutHeadset && int.TryParse(Extra("-ashfallPerfRate"), out pace)) { QualitySettings.vSyncCount = 0; Application.targetFrameRate = pace; } string pick = R23UiPreferences.LoadMap(); var stops = Stops(); Say("START " + stops.Count + " stops, " + seconds.ToString("0") + " s each, display " + Rate().ToString("0") + " Hz, eye " + UnityEngine.XR.XRSettings.eyeTextureWidth + "x" + UnityEngine.XR.XRSettings.eyeTextureHeight + ", foveation " + Foveation.Word);
            for (int i = 0; i < stops.Count; i++)
            {
                var row = new Frames { Name = stops[i] }; Say("STOP " + (i + 1) + "/" + stops.Count + " " + row.Name);
                if (row.Name.StartsWith("track:", StringComparison.Ordinal)) yield return Race(row, row.Name.Substring(6));
                else if (row.Name.StartsWith("pit:", StringComparison.Ordinal)) yield return Crawl(row, row.Name.Substring(4));
                else if (row.Name.StartsWith("night:", StringComparison.Ordinal)) yield return Fight(row, row.Name.Substring(6), "waves");
                else yield return Fight(row, row.Name, "team_respawn");
                Cut(); now = null; racing = false; row.Memory = Profiler.GetTotalAllocatedMemoryLong() >> 20; rows.Add(row); Say(Line(row)); Save(i + 1 == stops.Count);
                root.ReturnToLobby(); float rest = Time.realtimeSinceStartup + 1.5f; while (Time.realtimeSinceStartup < rest || !root.Ready && root.Failure == null && Time.realtimeSinceStartup < rest + 60f) yield return null;
                Census(row.Name);
            }
            R23UiPreferences.SaveMap(pick); touring = WithoutHeadset = false; Say("COMPLETE " + output);
        }

        IEnumerator Fight(Frames row, string map, string preset)
        {
            if (R23MapCatalog.Find(map) == null) { row.Error = "no such map"; yield break; }
            float start = Time.realtimeSinceStartup, give = start + 90f; root.SelectMap(map, true); yield return null;
            while ((!root.Ready || root.Map.MapId != map) && root.Failure == null && Time.realtimeSinceStartup < give) yield return null;
            if (!root.Ready || root.Map.MapId != map) { row.Error = "did not load: " + root.Failure; yield break; }
            row.LoadSeconds = Time.realtimeSinceStartup - start; yield return new WaitForSecondsRealtime(1f);
            // The wall starts your own pick (OwnMapBack), so make the map that pick: without this every fight ran on the first map.
            R23UiPreferences.SaveMap(map); root.UI.SetSelectedMap(map); root.UI.SelectMatchPreset(preset); Watch(row);
            if (!root.UI.RequestMatchStart()) { row.Error = "the match would not start"; yield break; }
            give = Time.realtimeSinceStartup + 60f; while (!root.MatchActive && Time.realtimeSinceStartup < give) yield return null;
            if (!root.MatchActive) { row.Error = "the match never began"; yield break; }
            if (root.Map == null || root.Map.MapId != map) { row.Error = "fought on " + (root.Map == null ? "no map" : root.Map.MapId); yield break; }
            // A night opens with a pause: measure its first crowd, not the empty map.
            if (preset == "waves") { give = Time.realtimeSinceStartup + 60f; while (root.WaveBotsAlive == 0 && Time.realtimeSinceStartup < give) yield return null; }
            yield return Settle(row); float end = Time.realtimeSinceStartup + seconds; int k = 0;
            while (Time.realtimeSinceStartup < end && root.MatchActive)
            {
                var bots = R26BotRuntime.Active; if (bots != null) row.Bots = Mathf.Max(row.Bots, bots.Count);
                if (Time.realtimeSinceStartup - hopped > Hop && bots != null && bots.Count > 0) { hopped = Time.realtimeSinceStartup; Beside(bots.BotFeet(k++ % bots.Count)); }
                yield return null;
            }
            if (row.Bots == 0) row.Error = "nobody came to the fight";
        }

        // Next to somebody who is fighting, looking at them: that is where players look.
        void Beside(Vector3 feet)
        {
            for (int i = 0; i < 8; i++)
            {
                float a = turn + i * 45f; Vector3 way = Quaternion.Euler(0f, a, 0f) * Vector3.forward, eye = feet + Vector3.up * 1.5f; RaycastHit wall, floor;
                if (Physics.Raycast(eye, way, out wall, 6.5f, ~0, QueryTriggerInteraction.Ignore)) continue;
                if (!Physics.Raycast(eye + way * 6f, Vector3.down, out floor, 5f, ~0, QueryTriggerInteraction.Ignore)) continue;
                turn += 77f; root.Rig.SetSpawn(floor.point + Vector3.up * .05f, feet); return;
            }
        }

        IEnumerator Race(Frames row, string id)
        {
            var course = SkyjackCourses.Find(id); if (course == null || !course.Installed) { row.Error = "no such track"; yield break; }
            float start = Time.realtimeSinceStartup, give = start + 90f; Watch(row); root.StartRace(RacePlan.Race(course));
            while (root.Heist == null && Time.realtimeSinceStartup < give) yield return null;
            if (root.Heist == null) { row.Error = "did not load"; yield break; }
            row.LoadSeconds = Time.realtimeSinceStartup - start; Watch(row);
            while (root.Heist != null && !root.Heist.Racing && Time.realtimeSinceStartup < give) yield return null;
            if (root.Heist == null || !root.Heist.Racing) { row.Error = "never got the green light"; yield break; }
            along = 0f; racing = true; yield return Settle(row); float end = Time.realtimeSinceStartup + Mathf.Max(seconds, SkyjackTrack.Length / RaceSpeed * .5f);
            while (Time.realtimeSinceStartup < end && root.Heist != null && !root.Heist.Complete) { row.Bots = 5; yield return null; }
        }

        readonly Unity.Profiling.ProfilerRecorder[] costs = new Unity.Profiling.ProfilerRecorder[3];
        void Watch(Frames row) { if (!costs[0].Valid) { var names = new[] { "Draw Calls Count", "SetPass Calls Count", "Triangles Count" }; for (int i = 0; i < 3; i++) costs[i] = Unity.Profiling.ProfilerRecorder.StartNew(Unity.Profiling.ProfilerCategory.Render, names[i]); } Array.Clear(row.Cost, 0, 3); Array.Clear(row.Dearest, 0, 3); now = row; row.Ms.Clear(); row.StartWorst = 0f; row.Began = -1f; row.Guard = 0; }
        // Development builds only: "-ashfallPerfProfile <folder>" keeps a profile of the measured seconds of each stop, "-ashfallPerfRate 72" holds the headset's pace on a desktop (V052ProfileDump reads the files).
        static string Extra(string name) { var a = Environment.GetCommandLineArgs(); for (int i = 0; i + 1 < a.Length; i++) if (a[i] == name) return a[i + 1]; return null; }
        // Without a headset: "-ashfallPerfFov 96" looks as wide as one (start the window 1760 high for its sharpness), "-ashfallPerfFull yes" draws all guns in full and in all their parts, as up to 0.5.1.
        void Wide()
        {
            if (!WithoutHeadset) return; float wide; if (float.TryParse(Extra("-ashfallPerfFov"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out wide) && root != null && root.Rig != null) root.Rig.Head.fieldOfView = wide;
            if (Extra("-ashfallPerfFull") != null) { HandsWeapons.V052FarGun.Off = true; QualitySettings.meshLodThreshold = 0f; }
        }
        // The triangles this renderer really draws: the engine's own rule for Mesh LOD (render-pipelines.core, InstanceCuller.ComputeMeshLODLevel).
        static long Shown(Renderer r, Mesh mesh, Camera eye)
        {
            long n = 0; int level = 0; if (mesh.lodCount > 1 && QualitySettings.meshLodThreshold > 0f && r.forceMeshLod < 0) { float metric = 2f * Mathf.Tan(eye.fieldOfView * .5f * Mathf.Deg2Rad) / eye.pixelHeight * QualitySettings.meshLodThreshold; var c = mesh.lodSelectionCurve; level = Mathf.Clamp(Mathf.FloorToInt(Mathf.Max(0f, Mathf.Log(Vector3.Distance(r.bounds.center, eye.transform.position) * metric / r.bounds.size.magnitude, 2f) * c.lodSlope + c.lodBias)), 0, mesh.lodCount - 1); }
            for (int i = 0; i < mesh.subMeshCount; i++) n += mesh.lodCount > 1 ? mesh.GetLod(i, level).indexCount / 3 : mesh.GetIndexCount(i) / 3; return n;
        }
        static void Film(string stop) { string dir = Debug.isDebugBuild ? Extra("-ashfallPerfProfile") : null; if (dir == null) return; Directory.CreateDirectory(dir); Profiler.logFile = Path.Combine(dir, stop.Replace(':', '_') + ".raw"); Profiler.enableBinaryLog = true; Profiler.maxUsedMemory = 1 << 29; Profiler.enabled = true; }
        static void Cut() { if (!Profiler.enabled || Extra("-ashfallPerfProfile") == null) return; Profiler.enabled = false; Profiler.enableBinaryLog = false; Profiler.logFile = ""; }

        // The first three seconds are the start: its worst frame is what a player would feel as a stall.
        IEnumerator Settle(Frames row) { float until = Time.realtimeSinceStartup + 3f; while (Time.realtimeSinceStartup < until) yield return null; row.Began = Time.realtimeSinceStartup; hopped = -9f; Film(row.Name); }

        void Update()
        {
            if (!touring) return; AudioListener.volume = 0f; Wide(); float dt = Time.unscaledDeltaTime, ms = dt * 1000f;
            if (now != null)
            {
                // A hop is the tour's doing, so the frames around one do not count.
                if (now.Began < 0f) now.StartWorst = Mathf.Max(now.StartWorst, ms);
                else if (Time.realtimeSinceStartup - hopped > .25f)
                {
                    now.Ms.Add(ms); for (int i = 0; i < 3; i++) if (costs[i].Valid) { long v = costs[i].LastValue; now.Cost[i] += v; if (v > now.Dearest[i]) { now.Dearest[i] = v; if (i == 2 && listing) What(v); } } if (ms > now.Worst) { now.Worst = ms; now.WorstAt = Time.realtimeSinceStartup - now.Began; }
                    FrameTimingManager.CaptureFrameTimings(); bool clocked = FrameTimingManager.GetLatestTimings(1, timing) > 0; if (clocked) { now.Cpu += timing[0].cpuFrameTime; now.Timed++; } double drawn = Drawn(clocked); if (drawn > 0) { now.Gpu += drawn; now.Drawn++; }
                }
            }
#if UNITY_ANDROID && !UNITY_EDITOR
            if (now != null) now.Guard = Mathf.Max(now.Guard, R23VRRig.Guard.Step);   // how coarse the edge of the view had to get here
#endif
            if (root == null || root.Rig == null || now == null) return;
            if (racing && root.Heist != null) Fly(dt); else if (root.MatchActive) root.Rig.transform.RotateAround(root.Rig.Head.transform.position, Vector3.up, 40f * dt);
        }

        // "-ashfallPerfWhat yes": whose triangles were in view in the most expensive frame so far (0.5.2). It takes a moment itself, so never while measuring.
        static readonly bool listing = Debug.isDebugBuild && Extra("-ashfallPerfWhat") != null; long listed;
        void What(long triangles)
        {
            if (triangles < listed * 1.15f && now.Ms.Count > 200) return; listed = now.Ms.Count < 3 ? triangles : Math.Max(listed, triangles); var sum = new Dictionary<string, long[]>(); var kinds = new Dictionary<string, long[]>();
            foreach (var r in FindObjectsByType<Renderer>())
            {
                if (!r.enabled || !r.isVisible) continue; var skinned = r as SkinnedMeshRenderer; Mesh mesh; if (skinned != null) mesh = skinned.sharedMesh; else { MeshFilter f; mesh = r.TryGetComponent(out f) ? f.sharedMesh : null; } if (mesh == null) continue;
                if (r.forceRenderingOff) continue; long n = Shown(r, mesh, root.Rig.Head); int passes = 0; foreach (var m in r.sharedMaterials) if (m != null) passes = Math.Max(passes, m.passCount);
                var at = r.transform; string where = at.name; for (int i = 0; i < 9 && at.parent != null; i++) { at = at.parent; if (i == 1 || at.parent == null || at.parent.parent == null) where = at.name + "/" + where; } var mat = r.sharedMaterial; string key = where + " {" + (mat == null ? "-" : mat.shader.name) + ", " + r.shadowCastingMode + "}";
                long[] row; if (!sum.TryGetValue(key, out row)) sum[key] = row = new long[2]; row[0] += n; row[1]++; key = "all of " + System.Text.RegularExpressions.Regex.Replace(where, "[0-9]+", "#") + " <" + System.Text.RegularExpressions.Regex.Replace(mesh.name, "[0-9]+", "#") + " " + mesh.GetIndexCount(0) / 3 + (mesh.lodCount > 1 ? " with versions" : "") + ">"; if (!kinds.TryGetValue(key, out row)) kinds[key] = row = new long[2]; row[0] += n; row[1]++;
            }
            var all = new List<KeyValuePair<string, long[]>>(sum); all.Sort((x, y) => y.Value[0].CompareTo(x.Value[0])); long total = 0; foreach (var x in all) total += x.Value[0]; var text = new StringBuilder("WHAT " + now.Name + " " + triangles + " triangles drawn, " + total + " in view:"); for (int i = 0; i < all.Count && i < 30; i++) text.Append("\nWHAT   ").Append(all[i].Value[0]).Append(" in ").Append(all[i].Value[1]).Append("  ").Append(all[i].Key); all = new List<KeyValuePair<string, long[]>>(kinds); all.Sort((x, y) => y.Value[0].CompareTo(x.Value[0])); for (int i = 0; i < all.Count && i < 45; i++) text.Append("\nWHAT   ").Append(all[i].Value[0]).Append(" in ").Append(all[i].Value[1]).Append("  ").Append(all[i].Key); Say(text.ToString());
        }

        /// <summary>What the graphics chip needed for our last frame: the headset's own clock where there is one (Unity's timer stays at 0 in a release build).</summary>
        double Drawn(bool clocked) { displays.Clear(); SubsystemManager.GetSubsystems(displays); foreach (var d in displays) if (d.running) { float ms = FrameLog.Gpu(d); if (ms > 0f) return ms; } return clocked ? timing[0].gpuFrameTime : 0; }

        // Down the middle of the course at a good player's pace, pushed through the ordinary motion so nothing is skipped.
        void Fly(float dt)
        {
            along += RaceSpeed * dt; Vector3 want = SkyjackStage.Home + SkyjackTrack.Offset(along, 0f, 0f), feet = root.Rig.FeetWorld;
            if ((want - feet).sqrMagnitude > 20f * 20f) { hopped = Time.realtimeSinceStartup; root.Rig.SetSpawn(want, want + SkyjackTrack.Forward(along) * 20f); return; }
            Vector3 push = (SkyjackStage.Home + SkyjackTrack.Offset(along + 10f, 0f, 0f) - feet).normalized * RaceSpeed - root.Rig.MotionVelocity;
            if (push.sqrMagnitude > .04f) SpeedModifierBus.RaiseVelocityImpulse(push.normalized, Mathf.Min(push.magnitude, 90f * dt));
            Vector3 face = SkyjackTrack.Forward(along + 12f), look = root.Rig.Head.transform.forward; face.y = look.y = 0f;
            root.Rig.transform.RotateAround(root.Rig.Head.transform.position, Vector3.up, Mathf.Clamp(Vector3.SignedAngle(look, face, Vector3.up), -120f * dt, 120f * dt));
        }

        // What is still in memory back home after a stop. A map or a race that leaves its paint or meshes behind shows as numbers that only
        // climb, and the names say whose they are: Unity's own total leaves the graphics driver's share out.
        readonly Dictionary<string, int> before = new Dictionary<string, int>(), names = new Dictionary<string, int>();
        void Census(string stop)
        {
            names.Clear(); long paint = 0, targets = 0, shape = 0; int textures = 0, renders = 0, meshes = 0;
            foreach (var t in Resources.FindObjectsOfTypeAll<Texture>())
            {
                var r = t as RenderTexture;
                if (r != null) { renders++; if (r.IsCreated()) targets += (long)r.width * r.height * Mathf.Max(1, r.volumeDepth) * Mathf.Max(1, r.antiAliasing) * 8; Named("rt " + r.name); continue; }
                textures++; Named("tx " + t.name);
                try { paint += UnityEngine.Experimental.Rendering.GraphicsFormatUtility.ComputeMipChainSize(t.width, t.height, t.graphicsFormat, t.mipmapCount) * (t is Texture2DArray ? ((Texture2DArray)t).depth : t is Cubemap ? 6 : 1); } catch (Exception) { }
            }
            foreach (var m in Resources.FindObjectsOfTypeAll<Mesh>())
            {
                meshes++; Named("mesh " + m.name); for (int i = 0; i < m.vertexBufferCount; i++) shape += (long)m.vertexCount * m.GetVertexBufferStride(i);
                for (int i = 0; i < m.subMeshCount; i++) shape += (long)m.GetIndexCount(i) * (m.indexFormat == UnityEngine.Rendering.IndexFormat.UInt16 ? 2 : 4);
            }
            foreach (var c in Resources.FindObjectsOfTypeAll<AudioClip>()) Named("clip " + c.name);
            foreach (var g in Resources.FindObjectsOfTypeAll<Material>()) Named("mat " + g.name);
            string process = "?"; try { foreach (string line in File.ReadAllLines("/proc/self/status")) if (line.StartsWith("VmRSS", StringComparison.Ordinal)) process = (long.Parse(line.Substring(6).Replace("kB", "").Trim(), CultureInfo.InvariantCulture) >> 10).ToString(CultureInfo.InvariantCulture); } catch (Exception) { }
            Say("MEMORY after " + stop + " process=" + process + "MB unity=" + (Profiler.GetTotalAllocatedMemoryLong() >> 20) + "MB driver=" + (Profiler.GetAllocatedMemoryForGraphicsDriver() >> 20) + "MB heap=" + (Profiler.GetMonoHeapSizeLong() >> 20) + "MB textures=" + textures + "/" + (paint >> 20) + "MB targets=" + renders + "/" + (targets >> 20) + "MB meshes=" + meshes + "/" + (shape >> 20) + "MB clips=" + Resources.FindObjectsOfTypeAll<AudioClip>().Length);
            var more = new List<KeyValuePair<string, int>>(); foreach (var n in names) { int was; before.TryGetValue(n.Key, out was); if (n.Value > was) more.Add(new KeyValuePair<string, int>(n.Key, n.Value - was)); }
            more.Sort((x, y) => y.Value.CompareTo(x.Value)); var text = new StringBuilder("MORE after " + stop + ":"); for (int i = 0; i < more.Count && i < 24; i++) text.Append(" +").Append(more[i].Value).Append(" [").Append(more[i].Key).Append(']'); Say(text.ToString());
            before.Clear(); foreach (var n in names) before[n.Key] = n.Value;
        }
        void Named(string name) { int n; names.TryGetValue(name, out n); names[name] = n + 1; }

        static readonly List<UnityEngine.XR.XRDisplaySubsystem> displays = new List<UnityEngine.XR.XRDisplaySubsystem>();
        static float Rate() { float hz; SubsystemManager.GetSubsystems(displays); foreach (var d in displays) if (d.running && d.TryGetDisplayRefreshRate(out hz) && hz > 1f) return hz; return 72f; }
        static string N(double v, string f) { return v.ToString(f, CultureInfo.InvariantCulture); }
        string Line(Frames r)
        {
            if (r.Error != null) return "RESULT " + r.Name + " FAILED " + r.Error;
            return "RESULT " + r.Name + " fps=" + N(r.Average, "0.0") + " low1=" + N(r.Low, "0.0") + " late=" + N(r.Late(1000f / Rate()), "0.00") + "% worst=" + N(r.Worst, "0") + "ms@" + N(r.WorstAt, "0") + "s start=" + N(r.StartWorst, "0") + "ms cpu="
                + N(r.Timed == 0 ? 0 : r.Cpu / r.Timed, "0.0") + " gpu=" + N(r.Drawn == 0 ? 0 : r.Gpu / r.Drawn, "0.0") + " load=" + N(r.LoadSeconds, "0.0") + "s bots=" + r.Bots + " mem=" + r.Memory + "MB frames=" + r.Ms.Count + " guard=" + r.Guard + " draws=" + r.Cost[0] / Math.Max(1, r.Ms.Count) + "/" + r.Dearest[0] + " passes=" + r.Cost[1] / Math.Max(1, r.Ms.Count) + "/" + r.Dearest[1] + " tris=" + r.Cost[2] / Math.Max(1, r.Ms.Count) / 1000 + "k/" + r.Dearest[2] / 1000 + "k";
        }
        void Save(bool done)
        {
            var text = new StringBuilder(); text.AppendLine("Warp Speed performance tour " + Application.version + " " + SystemInfo.deviceModel + " " + N(Rate(), "0") + " Hz");
            foreach (var r in rows) text.AppendLine(Line(r)); text.AppendLine(done ? "COMPLETE" : "RUNNING"); File.WriteAllText(output, text.ToString());
        }
    }
}
#endif
