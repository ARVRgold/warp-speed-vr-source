#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0 b3: plays one gig of THE CIRCUIT in the editor with XR off, the way a player who knows the trick would, and takes
    /// pictures on the way.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V030GigSmoke.Run
    ///     -gigOutput &lt;dir&gt; -gigId riot [-gigSeconds 240] -logFile &lt;dir&gt;/unity.log
    /// </summary>
    [InitializeOnLoad]
    public static class V030GigSmoke
    {
        const string Key = "Speed.V030GigSmoke";
        static readonly Stack<IEnumerator> running = new Stack<IEnumerator>();
        static V030GigSmoke() { EditorApplication.playModeStateChanged += Changed; }
        static string Arg(string name, string fallback) { string v = R23PlayableBuild.Argument(name); return string.IsNullOrEmpty(v) ? fallback : v; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false;
            string output = Arg("-gigOutput", ""); if (output == "") throw new Exception("-gigOutput <dir> required");
            Directory.CreateDirectory(output); SessionState.SetString(Key, output); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { running.Clear(); running.Push(Exercise()); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode) { EditorApplication.update -= Pump; running.Clear(); SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
        static int frame = -1;
        static void Pump()
        {
            if (running.Count == 0 || Time.frameCount == frame) return; frame = Time.frameCount; Body();
            try { var top = running.Peek(); if (!top.MoveNext()) { if (running.Count > 0) running.Pop(); return; } if (top.Current is IEnumerator inner) running.Push(inner); }
            catch (Exception e) { Debug.LogException(e); Finish("exception: " + e.Message); }
        }
        // The player's body, once a frame: looks at gaze (or straight ahead) and does what the smoke says.
        static bool alive, glide, jump; static float stick; static Vector3? gaze;
        static void Body()
        {
            if (!alive || loop == null || !loop.Ready) return; var rig = loop.Rig; float yaw = rig.transform.eulerAngles.y, pitch = 0f; if (gaze.HasValue) { Vector3 d = gaze.Value - rig.Head.transform.position; yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; pitch = Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg; }
            try { rig.SmokeBody(yaw, Mathf.Clamp(pitch, -80f, 80f), glide, false, jump, stick, Mathf.Min(Time.deltaTime, .05f)); } catch (Exception e) { alive = false; Debug.LogException(e); }
        }
        static readonly StringBuilder log = new StringBuilder(); static int failed, passed, shots;
        static void Note(string line) { log.AppendLine(line); Debug.Log("GIG SMOKE " + line); }
        static void Check(string what, bool ok, string detail) { if (ok) passed++; else failed++; Note((ok ? "ok   " : "FAIL ") + what + (string.IsNullOrEmpty(detail) ? "" : "  " + detail)); }
        static void Finish(string why)
        {
            bool pass = failed == 0 && why == null; Note((pass ? "PASS " : "FAIL ") + passed + " checks, " + failed + " failed" + (why == null ? "" : ", " + why));
            try { File.WriteAllText(Path.Combine(SessionState.GetString(Key, "."), "result.txt"), log.ToString()); } catch (Exception) { }
            SessionState.SetBool(Key + ".pass", pass); running.Clear(); EditorApplication.isPlaying = false;
        }

        static R23PlayableLoop loop;
        static void Picture(string name, Vector3 eye, Quaternion look, float fov = 80f)
        {
            var camera = new GameObject("Gig photo").AddComponent<Camera>(); camera.CopyFrom(loop.Rig.Head); camera.stereoTargetEye = StereoTargetEyeMask.None; camera.transform.SetPositionAndRotation(eye, look); camera.fieldOfView = fov;
            var rt = RenderTexture.GetTemporary(1500, 1000, 24, RenderTextureFormat.ARGB32); var prev = RenderTexture.active; Texture2D pixels = null;
            // A camera rendered by hand skips Application.onBeforeRender, where the game puts the arms back on the hands: do that step here.
            foreach (var skin in UnityEngine.Object.FindObjectsByType<Ashfall.Integration.Playable.Appearance.R23PlayerAppearance>()) skin.SendMessage("RefreshTrackedArmsBeforeRender", SendMessageOptions.DontRequireReceiver);
            try { camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt; pixels = new Texture2D(1500, 1000, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, 1500, 1000), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(SessionState.GetString(Key, "."), (++shots).ToString("00") + "-" + name + ".png"), pixels.EncodeToPNG()); }
            finally { RenderTexture.active = prev; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); if (pixels != null) UnityEngine.Object.Destroy(pixels); UnityEngine.Object.Destroy(camera.gameObject); }
        }
        static void Mine(string name) { var h = loop.Rig.Head.transform; Vector3 to = SpeedGigTest.HasBoss ? SpeedGigTest.BossAt + Vector3.up * 1.4f - h.position : h.forward; Picture(name, h.position, Quaternion.LookRotation(to), 84f); }
        /// <summary>The boss from the front quarter, close.</summary>
        static void Close(string name, float far = 5.5f, float turn = 38f, float up = 1.2f, float fov = 55f)
        {
            Vector3 at = SpeedGigTest.BossAt + Vector3.up * 1.0f, eye = at + Quaternion.Euler(0f, turn, 0f) * SpeedGigTest.BossWay * far + Vector3.up * up; RaycastHit hit; if (Physics.Linecast(at + Vector3.up * .5f, eye, out hit, 1 | 1 << 8, QueryTriggerInteraction.Ignore)) eye = hit.point + (at - eye).normalized * .3f; Picture(name, eye, Quaternion.LookRotation(at - eye), fov);
        }

        static IEnumerator Exercise()
        {
            log.Length = 0; failed = passed = shots = 0; loop = null; alive = glide = jump = false; stick = 0f; gaze = null; string id = Arg("-gigId", "riot"), root = Path.Combine(SessionState.GetString(Key, "."), "progress-root"); float budget = float.Parse(Arg("-gigSeconds", "240"), CultureInfo.InvariantCulture);
            if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset();
            float until = Time.realtimeSinceStartup + 180f;
            while (Time.realtimeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Finish("boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            if (id == "mixtape") { yield return Tape(); Finish(null); yield break; } if (id == "tonight") { yield return Tonight(); Finish(null); yield break; } if (id == "coldopen") { yield return Cold(); Finish(null); yield break; }
            int look; if (int.TryParse(Arg("-gigStickers", ""), out look)) SpeedGliderStickers.TestMask = look; if (int.TryParse(Arg("-gigTrail", ""), out look)) Ashfall.Integration.Playable.Speed.SkyRoads.SpeedTrailStyles.TestColor(look);
            var gig = SpeedGigs.Find(id); if (gig == null || !SpeedGigTest.Start(loop, id, Arg("-gigMap", ""))) { Finish("gig is closed"); yield break; }
            until = Time.realtimeSinceStartup + 150f; while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == gig.Map)) { if (loop.Failure != null) break; yield return null; }
            if (!loop.MatchActive) { Finish("match did not start: " + loop.Failure); yield break; }
            loop.StartPlaying(); alive = true; Note("gig " + id + " on " + gig.Map + " " + SpeedGigTest.Hud); Check("gig is on", SpeedGigTest.Running, "");
            if (gig.Boss != null) yield return Fight(id, budget); else if (id == "noise_complaint") yield return Noise(budget); else if (id == "runaways") yield return Runaways(budget); else if (id == "stage_dive") yield return StageDive(budget); else if (id == "bootleggers") yield return Bootleg(budget); else if (id == "gravity_run") yield return GravityRun(budget); else if (id == "lightning_rod") yield return Rod(budget); else if (id == "the_heist") yield return Heist(budget); else { yield return Watch(Mathf.Min(budget, 45f)); yield return Slaughter(budget, Time.time); }
            gaze = null; glide = jump = false; stick = 0f; Check("won", SpeedGigTest.Won, SpeedGigTest.Hud + " after " + SpeedGigTest.Clock.ToString("0.0") + " s"); Mine("won");
            until = Time.realtimeSinceStartup + 14f; while (loop.MatchActive && Time.realtimeSinceStartup < until) yield return null; Check("the match ends", !loop.MatchActive, "");
            for (int k = 0; k < 3; k++) { float shown = Time.realtimeSinceStartup + 2.2f + k; while (Time.realtimeSinceStartup < shown) yield return null; var h = loop.Rig.Head.transform; Picture("results" + k, h.position, h.rotation, 84f); } Note("result " + SpeedGigTest.Result);
            var award = ProgressionRuntime.LastAward; if (award == null) Check("award", false, "none"); else { foreach (var line in award.Lines) Note("award " + line); Check("award", award.Total > 0, award.Total + " XP"); }
            var p = ProgressionRuntime.Service.Profile; Check("stars booked", p.GigDone(id) && p.GigStars(id) >= 1, p.GigStars(id) + " stars"); if (gig.Boss != null) Check("boss booked as beaten", p.Beaten(gig.Boss), ""); Finish(null);
        }
        static void Heal() { if (loop.Gameplay.Health < 60f || loop.Gameplay.Shield < 60f) loop.TryApplyGain(100f, 100f, false); }

        // ---- a boss: bait, step aside, unload
        static IEnumerator Fight(string id, float budget)
        {
            float until = Time.realtimeSinceStartup + 25f; while (!SpeedGigTest.HasBoss && Time.realtimeSinceStartup < until) yield return null;
            if (!SpeedGigTest.HasBoss) { Check("boss came", false, SpeedGigTest.Hud); yield break; }
            Check("boss came", true, SpeedGigTest.Doing + " openings=" + SpeedGigTest.Left); while (SpeedGigTest.HasBoss && SpeedGigTest.BossClock < 1.5f) yield return null; Mine("intro"); Close("intro-close"); while (SpeedGigTest.HasBoss && SpeedGigTest.BossClock < 2.6f) yield return null;
            int left = SpeedGigTest.Left; bool guarded = !SpeedGigTest.Shoot(150f); Check("shrugs shots off", guarded && SpeedGigTest.Left == left, "");
            string was = ""; float since = 0f; var seen = new HashSet<string>(); float start = Time.time; bool parked = false, stepped = false; Vector3 stand = Vector3.zero, stack = Vector3.zero; int openShots = 0;
            while (SpeedGigTest.HasBoss && !SpeedGigTest.Done && Time.time - start < budget)
            {
                Heal(); string now = SpeedGigTest.Doing; if (now != was) { if (now == "Circle") parked = false; if (now == "Charge") stepped = false; Note(SpeedGigTest.BossClock.ToString("0.0") + "  " + was + " > " + now + "  left=" + SpeedGigTest.Left + " open=" + SpeedGigTest.Open + " stacks=" + SpeedGigTest.Stacks + " at " + SpeedGigTest.BossAt.ToString("F0") + " me " + loop.Rig.FeetWorld.ToString("F0")); was = now; since = 0f; } since += Time.deltaTime;
                if (id == "riot")
                {
                    if (now == "Circle" && !parked && since > .4f) { if (SpeedGigTest.Bait(SpeedGigTest.BossAt, out stand, out stack)) { SpeedGigTest.Move(loop, stand, SpeedGigTest.BossAt); parked = true; } }
                    if (now == "Circle" && since > 1.2f && seen.Add("circle")) { Mine("circle"); Close("circle-close"); }
                    if (now == "Rev" && since > .55f && seen.Add("rev")) { Mine("rev"); Close("rev-close"); }
                    if (now == "Rev" && since > .15f && parked && !stepped) { stepped = true; SpeedGigTest.Bait(SpeedGigTest.BossAt, out stand, out stack); SpeedGigTest.Move(loop, stand, SpeedGigTest.BossAt); }
                    if (now == "Charge" && since < .2f && stack != Vector3.zero) { Vector3 way = stand - SpeedGigTest.BossAt; way.y = 0f; Vector3 side = Vector3.Cross(Vector3.up, way.normalized); if (seen.Add("charge")) Mine("charge"); SpeedGigTest.Move(loop, stand + side * 5f, SpeedGigTest.BossAt); stack = Vector3.zero; }
                }
                if (id == "splitlip")
                {
                    if (now == "Stalk" && since > .3f && seen.Add("stalk")) { Mine("stalk"); Close("stalk-close"); }
                    if (now == "Leap" && since > .16f && seen.Add("leap")) { Mine("leap"); Close("leap-close"); }
                    if (now == "Tell" && since > .45f && seen.Add("tell")) { Mine("tell"); Close("tell-close"); }
                    if (now == "Lunge" && since > .05f && seen.Add("lunge")) { Mine("lunge"); Close("lunge-close"); }
                    // Every other lunge is left alone so its hit and landing are seen too.
                    if (now == "Lunge" && SpeedGigTest.Opened % 2 == 0 || now == "Lunge" && seen.Contains("hit")) { if (Vector3.Distance(SpeedGigTest.BossAt, loop.Rig.FeetWorld) < 9f) SpeedGigTest.Shoot(30f); }
                    if (now == "Land" && seen.Add("hit")) Mine("landed");
                }
                if (id == "the_headliner")
                {
                    if (now == "Lights") { if (since > .8f && seen.Add("lights")) { Mine("lights"); Vector3 s = SpeedGigTest.Stage; Picture("lights-wide", s + new Vector3(34f, 12f, 30f), Quaternion.LookRotation(s + Vector3.up * 9f - (s + new Vector3(34f, 12f, 30f))), 80f); Close("lights-close"); } if (since > 3.2f && seen.Add("caught")) Mine("in-the-light"); if (since > 4f && ++openShots % 70 == 0) { SpeedGigTest.BreakOne(); if (seen.Add("broken")) { for (int k = 0; k < 8; k++) yield return null; Mine("broken"); } } }
                    if (now == "Takeoff" && since > .9f && seen.Add("takeoff")) { Mine("takeoff"); Close("takeoff-close", 9f); }
                    if (now == "Chase") { Vector3 r, w; if (since > 2.2f && seen.Add("chase")) { Mine("chase"); Close("chase-close", 8f); } if (since > 3.4f && Time.frameCount % 45 == 0 && SpeedGigTest.NextRing(out r, out w)) { SpeedGigTest.Move(loop, r - w * 5f - Vector3.up * 1.2f, r + w * 20f); yield return null; if (seen.Add("ring")) Mine("ring"); SpeedGigTest.Push(w, 30f); for (int k = 0; k < 12; k++) yield return null; if (seen.Add("ring2")) Mine("ring-taken"); } if (since > 16f) { SpeedGigTest.Move(loop, SpeedGigTest.BossAt - SpeedGigTest.BossWay * 5f, SpeedGigTest.BossAt); } }
                    if (now == "Rise" && since > .5f && seen.Add("rise")) { SpeedGigTest.Move(loop, SpeedGigTest.Stage + Vector3.up * 6f + Vector3.right * 3f, SpeedGigTest.Stage + Vector3.up * 40f); Mine("rise"); Vector3 s = SpeedGigTest.Stage, e = s + new Vector3(60f, 20f, 40f); Picture("rise-wide", e, Quaternion.LookRotation(s + Vector3.up * 30f - e), 80f); }
                    if (now == "Drop") { if (since > 2f && seen.Add("drop")) { Mine("drop"); Close("drop-close", 7f); } if (since > 3.1f && seen.Add("fan")) Mine("fan"); if (since > 7f) { SpeedGigTest.FullHeat(); Vector3 d = (SpeedGigTest.BossAt - loop.Rig.FeetWorld).normalized; SpeedGigTest.Warp(d); SpeedGigTest.Push(d, 20f); } if (since > 12f && ++openShots % 60 == 0) SpeedGigTest.BreakOne(); }
                    if (now == "Down" && SpeedGigTest.Left == 1 && since > .6f && seen.Add("last")) { Mine("last-open"); }
                }
                if (id == "vandal")
                {
                    if (now == "Perch" && since > .3f && seen.Add("perch")) { Mine("perch"); Close("perch-close"); }
                    if (now == "Draw" && since > .5f && seen.Add("draw")) { Mine("draw"); Close("draw-close"); }
                    if (now == "Burn" && since > .25f && stepped) { stepped = false; Vector3 way = SpeedGigTest.RoadEnd - SpeedGigTest.RoadStart; Vector3 side = Vector3.Cross(Vector3.up, way.normalized), at; if (SpeedGigTest.Floor(loop.Rig.FeetWorld + side * 4.5f, out at)) SpeedGigTest.Move(loop, at, SpeedGigTest.BossAt); }
                    if (now == "Draw") stepped = true;
                    if (now == "Burn" && since > 1.5f && seen.Add("burn")) { Mine("burn"); var h = loop.Rig.Head.transform; Vector3 mid = Vector3.Lerp(SpeedGigTest.RoadStart, SpeedGigTest.RoadEnd, .7f); Picture("burn-side", h.position + Vector3.up * 3f, Quaternion.LookRotation(mid - h.position), 84f); }
                    if (now == "Gold" && since > .5f && !SpeedGigTest.Riding) { Vector3 way = (SpeedGigTest.RoadEnd - SpeedGigTest.RoadStart).normalized; if (seen.Add("gold")) Mine("gold"); SpeedGigTest.Move(loop, SpeedGigTest.RoadEnd - way * 9f + Vector3.up * .3f, SpeedGigTest.BossAt); }
                    if (SpeedGigTest.Riding && seen.Add("ride")) { for (int k = 0; k < 14 && SpeedGigTest.Riding; k++) yield return null; Mine("ride"); }
                    if (now == "Away" && since > .3f && seen.Add("away")) { Mine("away"); Close("away-close", 7f); }
                }
                if (SpeedGigTest.Open)
                {
                    if (since > .12f && seen.Add("crash")) { Mine("crash"); }
                    if (since > 1.2f && seen.Add("open")) { Mine("open"); Close("open-close"); }
                    if (since > 1.4f && ++openShots % 8 == 0) SpeedGigTest.Shoot(22f);
                }
                if (now == "Mount" && since > .55f && seen.Add("mount")) Close("mount", 6f);
                yield return null;
            }
            Note("tricks " + SpeedGigTest.Tricks); Check("saw every part of it", id == "splitlip" ? seen.Contains("tell") && seen.Contains("lunge") && seen.Contains("leap") && seen.Contains("open") : id == "the_headliner" ? seen.Contains("lights") && seen.Contains("ring") && seen.Contains("drop") && seen.Contains("last") : id == "vandal" ? seen.Contains("burn") && seen.Contains("gold") && seen.Contains("ride") && seen.Contains("open") && seen.Contains("away") : id != "riot" || seen.Contains("rev") && seen.Contains("charge") && seen.Contains("open") && seen.Contains("mount"), string.Join(",", new List<string>(seen).ToArray()));
            yield return null; yield return null; if (SpeedGigTest.Done) for (int i = 0; i < 12; i++) yield return null; Mine("beaten");
        }

        // ---- the cold open: the first minute of the game. -coldArms no: a player who never opens the arms and never flicks the stick
        static IEnumerator Cold()
        {
            bool arms = Arg("-coldArms", "yes") == "yes"; yield return Real(1f); Check("it starts", loop.StartColdOpen(), loop.Failure ?? ""); float until = Time.realtimeSinceStartup + 150f; while (Time.realtimeSinceStartup < until && !SpeedColdOpenTest.On) yield return null; if (!SpeedColdOpenTest.On) { Check("it is on", false, loop.Failure ?? ""); yield break; }
            alive = true; int walls; string what = SpeedColdOpenTest.Blocked(loop, out walls); Check("nothing stands in the way", walls == 0, walls + " hits, " + what); string part = ""; float shot = 0f, start = Time.time, off = 0f, say = 0f; Vector3 before = loop.Rig.FeetWorld; float fastest = 0f;
            while (SpeedColdOpenTest.On && Time.time - start < 130f)
            {
                string now = SpeedColdOpenTest.Part; float t = SpeedColdOpenTest.Clock; if (now != part) { Note(part + " -> " + SpeedColdOpenTest.State + " at " + loop.Rig.FeetWorld.ToString("F0") + " v " + loop.Rig.MotionVelocity.magnitude.ToString("0")); part = now; shot = t + (now == "Warp" ? .5f : .7f); }
                glide = arms && now != "Black" && (now != "Fall" || t > 6.2f); if (now == "Fly" && t > say) { say = t + 4f; if (SpeedColdOpenTest.Along > 60f) off = Mathf.Max(off, SpeedColdOpenTest.Off(loop)); Note("     " + SpeedColdOpenTest.State + " off " + SpeedColdOpenTest.Off(loop).ToString("0.0") + " v " + loop.Rig.MotionVelocity.magnitude.ToString("0") + " glide " + loop.Rig.IsGliding); }
                fastest = Mathf.Max(fastest, loop.Rig.MotionVelocity.magnitude); if (t >= shot) { shot = t + (now == "Fly" ? 1.9f : now == "Warp" ? .7f : 1.6f); Front(now.ToLowerInvariant()); } yield return null;
            }
            alive = false; glide = false; Check("it ends", !SpeedColdOpenTest.On, "after " + (Time.time - start).ToString("0") + " s, last part " + part + ", fastest " + fastest.ToString("0")); Check("it stays on the way", off < 12f, off.ToString("0.0") + " m"); yield return Real(.35f); Front("after-a"); yield return Real(2.2f); Front("race"); Check("the wall is back", loop.Lobby.Visible, "");
            var p = ProgressionRuntime.Service.Profile; Check("it pays once", p.Counter("soundcheck") == 1, "xp " + p.Xp); if (ProgressionRuntime.LastAward != null) foreach (var line in ProgressionRuntime.LastAward.Lines) Note("award " + line);
        }

        // ---- a MIXTAPE: its page on the wall, a race, a BOOTLEG, a loud match, the breaks between them, the champion
        static void Front(string name) { var h = loop.Rig.Head.transform; Picture(name, h.position, h.rotation, 84f); }
        static IEnumerator Real(float seconds) { float t = Time.realtimeSinceStartup + seconds; while (Time.realtimeSinceStartup < t) yield return null; }
        static IEnumerator Tape()
        {
            ProgressionRuntime.Service.UnlockAll = true; var ui = loop.UI; string songs = Arg("-tape", "R|soundhole;B|forge:backstage;L|forge:screamline|low_gravity"); int count = songs.Split(';').Length; yield return Real(1.5f);
            ui.OpenMixtape(Mixtape.Read("R|ghost-train;B|forge:no-vacancy;L|forge:amp-sky|katanas;R|tape-deck;F|forge:backstage")); yield return Real(.7f); Front("page-five"); ui.OpenMixtape(Mixtape.Read(songs)); yield return Real(.7f); Front("page"); Check("the tab plays it", SpeedMixtapeTest.PressPlay(loop) && SpeedMixtapeTest.On, SpeedMixtapeTest.Table); if (!SpeedMixtapeTest.On) yield break;
            for (int song = 0; song < count; song++)
            {
                bool race = songs.Split(';')[song][0] == 'R'; float until = Time.realtimeSinceStartup + 150f; while (Time.realtimeSinceStartup < until && SpeedMixtapeTest.On && !(race ? loop.Heist != null : loop.MatchActive && loop.Ready)) yield return null; Check("song " + (song + 1) + " starts", SpeedMixtapeTest.On && (race ? loop.Heist != null : loop.MatchActive), loop.Failure ?? ""); if (!SpeedMixtapeTest.On) yield break;
                if (!race) loop.StartPlaying(); alive = true; float start = Time.time; while (Time.time - start < (race ? 13f : 16f)) { if (!race) Heal(); yield return null; } if (!race) Check("the whole band is in it", SpeedMixtapeTest.Bodies == 5, SpeedMixtapeTest.Bodies + " bots"); Front("song" + (song + 1)); Check("song " + (song + 1) + " ends", SpeedMixtapeTest.EndSong(loop), ""); if (!race) { yield return Real(1.2f); Front("score" + (song + 1)); }
                until = Time.realtimeSinceStartup + 20f; while (Time.realtimeSinceStartup < until && SpeedMixtapeTest.On && !SpeedMixtapeTest.Break) yield return null; Check("the standings come up", SpeedMixtapeTest.Break && SpeedMixtapeTest.Done == song + 1, SpeedMixtapeTest.Table); if (!SpeedMixtapeTest.Break) yield break;
                yield return Real(.9f); Front("break" + (song + 1) + "-a"); yield return Real(1.0f); Front("break" + (song + 1) + "-b"); yield return Real(2.4f); Front("break" + (song + 1) + "-c"); if (song < count - 1) { SpeedMixtapeTest.Pick(0); yield return Real(1f); }
            }
            Check("somebody is the champion", SpeedMixtapeTest.Over, SpeedMixtapeTest.Table); var award = ProgressionRuntime.LastAward; if (award != null) foreach (var line in award.Lines) Note("award " + line); Note("champion " + ProgressionRuntime.Service.Profile.Note("champion"));
            SpeedMixtapeTest.Pick(1); yield return Real(3f); Check("home again", !SpeedMixtapeTest.On && loop.Lobby.Visible, ""); alive = false; yield return Real(1f); Front("home");
        }

        // Seven days of TONIGHT from the home wall, on a fresh level 1 profile: each must start with its twist, and close cleanly.
        static IEnumerator Tonight()
        {
            var ui = loop.UI; var monday = new DateTime(2027, 1, 4);
            for (float t = Time.realtimeSinceStartup + 20f; Time.realtimeSinceStartup < t && SkyjackTest.InstalledCourses().Length < SkyjackTest.CourseCount;) yield return null; // the game loads the track list at start-up
            Check("the home wall knows every track", SkyjackTest.InstalledCourses().Length == SkyjackTest.CourseCount, SkyjackTest.InstalledCourses().Length + " of " + SkyjackTest.CourseCount);
            // Nine weeks on paper: nothing twice in a row, and everything turns up.
            string lastTrack = "", lastGig = "", lastTwist = "", twice = ""; var tracks = new HashSet<string>(); var gigs = new HashSet<string>(); var twists = new HashSet<string>();
            for (int d = 0; d < 63; d++)
            {
                SpeedTonight.Today = monday.AddDays(d); var e = SpeedTonight.Now;
                if (e.What == TonightEvent.Kind.Gig) { if (e.Id == lastGig) twice += " " + e.Day; lastGig = e.Id; gigs.Add(e.Id); }
                else if (e.What == TonightEvent.Kind.Night) { if (e.TwistId == lastTwist) twice += " " + e.Day; lastTwist = e.TwistId; twists.Add(e.TwistId); }
                else { if (e.Id == lastTrack) twice += " " + e.Day; lastTrack = e.Id; tracks.Add(e.Id); }
            }
            Check("nine weeks of TONIGHT", twice == "" && tracks.Count == SkyjackTest.InstalledCourses().Length && gigs.Count == 12 && twists.Count == 5, tracks.Count + " tracks, " + gigs.Count + " gigs, " + twists.Count + " night twists" + (twice == "" ? "" : ", twice in a row:" + twice));
            for (int d = 0; d < 7; d++)
            {
                SpeedTonight.Today = monday.AddDays(d); var e = SpeedTonight.Now; string day = monday.AddDays(d).DayOfWeek.ToString().ToUpperInvariant(); bool race = e.What == TonightEvent.Kind.Race || e.What == TonightEvent.Kind.Trial;
                loop.StartTonight(e); float until = Time.realtimeSinceStartup + 150f; while (Time.realtimeSinceStartup < until && loop.Failure == null && !(race ? loop.Heist != null : loop.MatchActive && loop.Ready)) yield return null;
                bool on = race ? loop.Heist != null : loop.MatchActive; Check(day + " " + e.Verb + " " + e.Title + ", " + e.Twist, on, loop.Failure); if (!on) yield break;
                if (!race) loop.StartPlaying(); alive = true; yield return Real(race ? 6f : 5f); Front("day" + (d + 1));
                if (e.What == TonightEvent.Kind.Race || e.What == TonightEvent.Kind.Trial) Check("  its twist is on", SpeedTonight.Twisted(e.TwistId), e.TwistId);
                else if (e.What == TonightEvent.Kind.Night) Check("  its twist is on", LoudRules.Running.ToString() != "None" && SpeedNightTest.State != "no night", LoudRules.Running + " " + SpeedNightTest.State);
                else Check("  the gig is on", SpeedGigTest.Running, SpeedGigTest.Hud);
                alive = false; loop.ReturnToLobby(); until = Time.realtimeSinceStartup + 60f; yield return Real(1.5f); while (Time.realtimeSinceStartup < until && !(loop.Ready && loop.Heist == null && !loop.MatchActive && loop.Lobby.Visible)) yield return null;
                Check("  home again, nothing left on", loop.Lobby.Visible && SpeedTonight.Playing == null && !SpeedGigTest.Running && SpeedNightTest.State == "no night", LoudRules.Running.ToString());
            }
            SpeedTonight.Today = null; Front("home");
        }

        static IEnumerator Noise(float budget)
        {
            float start = Time.time; bool pictured = false; while (SpeedGigTest.Stacks == 0 && Time.time - start < 20f) yield return null; while (SpeedGigTest.Clock < 6f && Time.time - start < 30f) yield return null; Note("amps standing " + SpeedGigTest.Stacks); Check("five amps", SpeedGigTest.Stacks == 5, ""); { var h = loop.Rig.Head.transform; Picture("start", h.position, h.rotation, 84f); }
            while (!SpeedGigTest.Done && Time.time - start < budget)
            {
                Heal(); Vector3 s = SpeedGigTest.FirstStack; if (s == Vector3.zero) { yield return null; continue; }
                Vector3 me = s + (loop.Rig.FeetWorld - s).normalized * 9f; me.y = s.y; SpeedGigTest.Move(loop, me + Vector3.up * .3f, s); for (int i = 0; i < 20; i++) yield return null; { var h = loop.Rig.Head.transform; Picture("amp", h.position, Quaternion.LookRotation(s + Vector3.up * 2f - h.position), 84f); }
                for (int i = 0; i < 12 && SpeedGigTest.FirstStack == s; i++) { SpeedGigTest.HitStack(120f); for (int k = 0; k < 6; k++) yield return null; } if (!pictured) { pictured = true; for (int k = 0; k < 14; k++) yield return null; var h = loop.Rig.Head.transform; Picture("broken", h.position, Quaternion.LookRotation(s + Vector3.up * 2f - h.position), 84f); for (int k = 0; k < 60; k++) yield return null; Picture("feedback", h.position, Quaternion.LookRotation(s + Vector3.up * 2f - h.position), 84f); }
                yield return null;
            }
        }

        static void Look(string name, Vector3 to, float fov = 84f) { var h = loop.Rig.Head.transform; Picture(name, h.position, Quaternion.LookRotation(to - h.position), fov); }
        static IEnumerator Wait(float seconds) { float t = Time.time + seconds; while (Time.time < t) yield return null; }

        // Steps on the road behind a thief, lets it carry, and rides into them. Three times.
        static IEnumerator Runaways(float budget)
        {
            float start = Time.time; while (SpeedGigTest.Thieves < 3 && Time.time - start < 20f) yield return null; Check("three thieves", SpeedGigTest.Thieves == 3, SpeedGigTest.Hud); Vector3 at, way; yield return Wait(1.2f); if (SpeedGigTest.FirstThief(out at, out way)) { Look("start", at + Vector3.up); Vector3 e = at + Vector3.Cross(Vector3.up, way) * 4.6f + way * 2.2f + Vector3.up * 1.7f; Picture("thief-close", e, Quaternion.LookRotation(at + Vector3.up * .9f - e), 55f); }
            int rides = 0; bool pictured = false; float rode = 0f, tell = -9f;
            while (!SpeedGigTest.Done && Time.time - start < budget)
            {
                Heal(); if (!SpeedGigTest.FirstThief(out at, out way)) { yield return null; continue; } int before = SpeedGigTest.Thieves; float far = rides == 0 ? 34f : 24f;
                Vector3 e = at - way * 9f + Vector3.up * 6f; if (rides == 0) { yield return Wait(2f); SpeedGigTest.FirstThief(out at, out way); e = at - way * 12f + Vector3.up * 5f; Picture("road", e, Quaternion.LookRotation(at + way * 4f - e), 75f); }
                Vector3 floor; Vector3 onto, along; if (SpeedGigTest.ThiefRoad(15f, out onto, out along)) { floor = onto; way = along; } else if (!SpeedGigTest.Floor(at - way * 14f, out floor)) floor = at - way * 14f; SpeedGigTest.Move(loop, floor + Vector3.up * .4f, at); yield return null; SpeedGigTest.Push(way, 16f); float t = Time.time; bool on = false, held = false; stick = 1f;
                while (Time.time - t < 7f && SpeedGigTest.Thieves == before && !SpeedGigTest.Done) { Heal(); if (SpeedGigTest.FirstThief(out at, out along)) gaze = at + Vector3.up; if (Time.time - tell > .5f) { tell = Time.time; Note("    " + (Time.time - t).ToString("0.0") + " far " + Vector3.Distance(at, loop.Rig.FeetWorld).ToString("0.0") + " v " + loop.Rig.MotionVelocity.magnitude.ToString("0") + " road " + SpeedGigTest.OnRoad + " ground " + loop.Rig.SmokeGrounded + " me " + loop.Rig.FeetWorld.ToString("F0") + " them " + at.ToString("F0")); } if (held && !SpeedGigTest.OnRoad) Note("    let go: " + SpeedGigTest.RoadWhy + " at " + (Time.time - t).ToString("0.0")); held = SpeedGigTest.OnRoad; if (held) { on = true; rode += Time.deltaTime; if (!pictured && rode > .5f && SpeedGigTest.FirstThief(out at, out way)) { pictured = true; Look("ride", at + Vector3.up); } } yield return null; }
                rides++; Note("ride " + rides + " on=" + on + " left=" + SpeedGigTest.Thieves + " ridden=" + SpeedGigTest.Ridden.ToString("0") + " v=" + loop.Rig.MotionVelocity.magnitude.ToString("0")); if (SpeedGigTest.Thieves < before) { for (int k = 0; k < 6; k++) yield return null; Look("caught" + before, loop.Rig.Head.transform.position + loop.Rig.Head.transform.forward); yield return Wait(.8f); }
            }
            stick = 0f; gaze = null; Check("rode their road", SpeedGigTest.Ridden > 60f, SpeedGigTest.Ridden.ToString("0") + " m");
        }

        // Takes the tape, flies laps with it, lets them catch up, rides a courier's road, steals it back and throws it to a friend.
        static Vector3 lapAt; static float lapFar, lapTurn;
        static void Fly(float speed)
        {
            Vector3 me = loop.Rig.FeetWorld, off = me - lapAt; off.y = 0f; lapTurn = Mathf.Atan2(off.x, off.z) + .55f; Vector3 goal = lapAt + new Vector3(Mathf.Sin(lapTurn), 0f, Mathf.Cos(lapTurn)) * lapFar; Vector3 d = goal - me; glide = !loop.Rig.SmokeGrounded; jump = loop.Rig.SmokeGrounded && Time.frameCount % 20 < 3; stick = 1f; gaze = loop.Rig.Head.transform.position + d.normalized * 20f; Vector3 have = loop.Rig.MotionVelocity, want = d.normalized * speed; SpeedGigTest.Push(want - have, Mathf.Min((want - have).magnitude, 60f * Time.deltaTime));
        }
        static IEnumerator Bootleg(float budget)
        {
            float start = Time.time; yield return Wait(1.5f); Check("there is a tape", SpeedBootlegTest.On, SpeedBootlegTest.State); if (!SpeedBootlegTest.On) yield break; SpeedBootlegTest.Steals = 0; var bounds = loop.Map.Bounds;
            Vector3 tape = SpeedBootlegTest.At, floor; Vector3 from = tape + new Vector3(4.2f, .5f, 3.4f); Picture("tape-home", from, Quaternion.LookRotation(tape - from), 60f); Note("home " + SpeedBootlegTest.State);
            if (SpeedBootlegTest.Loose) { SpeedGigTest.Floor(tape + new Vector3(3f, 0f, 0f), out floor); SpeedGigTest.Move(loop, floor + Vector3.up * .3f, tape); gaze = tape; stick = 1f; float w = Time.time; while (!SpeedBootlegTest.Yours && Time.time - w < 4f) yield return null; } Check("walking into it takes it", SpeedBootlegTest.Yours, SpeedBootlegTest.State + " | " + loop.Rig.SmokeState);
            if (!SpeedBootlegTest.Yours) SpeedBootlegTest.GiveYou(); stick = 0f; yield return Wait(.6f); { var h = loop.Rig.Head.transform; Look("in-hand", loop.Rig.LeftHandWorld + h.forward * .25f, 70f); }
            lapAt = new Vector3(bounds.center.x, 0f, bounds.center.z); lapFar = Mathf.Min(55f, Mathf.Min(bounds.extents.x, bounds.extents.z) * .5f); float high; { RaycastHit hit; high = Physics.Raycast(new Vector3(lapAt.x + lapFar, bounds.max.y + 40f, lapAt.z), Vector3.down, out hit, 400f, 1 | 1 << 8, QueryTriggerInteraction.Ignore) ? hit.point.y : bounds.center.y; }
            lapAt.y = high + 14f; SpeedGigTest.Move(loop, lapAt + new Vector3(lapFar, 0f, 0f), lapAt + new Vector3(lapFar, 0f, 30f)); int before = SpeedBootlegTest.Points; float t = Time.time; bool pictured = false, road = false; float note = 0f;
            while (Time.time - t < 34f && SpeedBootlegTest.Yours) { Heal(); Fly(29f); Vector3 at; bool on; if (SpeedBootlegTest.Chaser(out at, out on) && on) { road = true; if (!pictured && Vector3.Distance(at, loop.Rig.FeetWorld) < 26f) { pictured = true; Look("chaser-on-my-road", at + Vector3.up, 74f); } } if (Time.time - t > 5f && shots < 4) { Vector3 back = loop.Rig.Head.transform.position + Vector3.up * 5f - loop.Rig.MotionVelocity.normalized * -7f; Picture("my-gold-road", back, Quaternion.LookRotation(loop.Rig.FeetWorld - loop.Rig.MotionVelocity * 1.1f - back), 78f); } if (Time.time - note > 3f) { note = Time.time; Note((Time.time - t).ToString("0.0") + " " + SpeedBootlegTest.State + " riders " + SpeedBootlegTest.Riders + " v=" + loop.Rig.MotionVelocity.magnitude.ToString("0")); } yield return null; }
            Note("first lap " + (SpeedBootlegTest.Points - before) + " points"); Check("a chaser rode my road", road, ""); Check("they knock it loose", SpeedBootlegTest.Knocks > 0, SpeedBootlegTest.State); { Vector3 a = SpeedBootlegTest.At; Look("knocked", a); }
            yield return Wait(1f); glide = jump = false; stick = 0f; Check("a rival takes it", SpeedBootlegTest.GiveBot(false), SpeedBootlegTest.Riders); yield return Wait(2.6f); Vector3 c, way; if (SpeedBootlegTest.Courier(out c, out way)) { Vector3 e = c + Vector3.Cross(Vector3.up, way) * 5f + way * 2.4f + Vector3.up * 1.6f; Picture("courier", e, Quaternion.LookRotation(c + Vector3.up - e), 58f); e = c - way * 13f + Vector3.up * 6f; Picture("courier-road", e, Quaternion.LookRotation(c + way * 3f - e), 76f); }
            bool rode = false; for (int go = 0; go < 6 && SpeedBootlegTest.Steals == 0 && Time.time - start < budget; go++)
            {
                if (!SpeedBootlegTest.Courier(out c, out way)) { SpeedBootlegTest.GiveBot(false); yield return Wait(2.5f); continue; } Vector3 on, along; if (SpeedBootlegTest.RoadBehind(14f, out on, out along)) floor = on; else if (!SpeedGigTest.Floor(c - way * 15f, out floor)) floor = c - way * 15f; SpeedGigTest.Move(loop, floor + Vector3.up * .4f, c); yield return null; SpeedGigTest.Push(way, 18f); t = Time.time; bool shot = rode;
                while (Time.time - t < 9f && SpeedBootlegTest.Steals == 0) { Heal(); if (SpeedBootlegTest.Courier(out c, out way)) gaze = c + Vector3.up; if (Time.time - note > 1f) { note = Time.time; Note("    " + (Time.time - t).ToString("0.0") + " far " + Vector3.Distance(c, loop.Rig.FeetWorld).ToString("0.0") + " v " + loop.Rig.MotionVelocity.magnitude.ToString("0") + " riding " + SpeedBootlegTest.Riding + " me " + loop.Rig.FeetWorld.ToString("F0") + " them " + c.ToString("F0")); } if (SpeedBootlegTest.Riding) { rode = true; if (!shot && Time.time - t > .6f) { shot = true; Look("on-their-road", c + Vector3.up); } } if (Time.time - t > 1.6f) { Vector3 to = c + Vector3.up * .3f - loop.Rig.FeetWorld; if (to.magnitude > 1f) SpeedGigTest.Push((to.normalized * 40f - loop.Rig.MotionVelocity).normalized, 90f * Time.deltaTime); } yield return null; } Note("chase " + (go + 1) + " rode=" + rode + " steals=" + SpeedBootlegTest.Steals + " " + SpeedBootlegTest.State);
            }
            Check("their road carries me", rode, ""); Check("running into them steals it", SpeedBootlegTest.Steals > 0, SpeedBootlegTest.State); yield return null; Look("stolen", loop.Rig.Head.transform.position + loop.Rig.Head.transform.forward);
            // A pass is thrown ahead of a friend who runs, and one that misses is thrown again, as a player would.
            bool caught = false; int passes = 0; Vector3 f, going; while (!caught && passes < 3 && SpeedBootlegTest.On && SpeedBootlegTest.FriendAt(out f))
            {
                passes++; if (!SpeedBootlegTest.Yours) SpeedBootlegTest.GiveYou(); yield return Wait(.5f); if (!SpeedBootlegTest.FriendAt(out f)) break; Vector3 stand; SpeedGigTest.Floor(f + new Vector3(9f, 0f, 0f), out stand); SpeedGigTest.Move(loop, stand + Vector3.up * .3f, f); yield return Wait(.4f); if (!SpeedBootlegTest.FriendAt(out f, out going)) break;
                Vector3 to = f + Vector3.up * 1.2f - SpeedBootlegTest.At; float s = Mathf.Max(.3f, to.magnitude / 20f); to += going * s; s = Mathf.Max(.3f, to.magnitude / 20f); SpeedBootlegTest.Throw(to / s + Vector3.up * (7.5f * s)); for (int k = 0; k < 5; k++) yield return null; if (passes == 1) Look("thrown", SpeedBootlegTest.At); t = Time.time; while (Time.time - t < 3f && SpeedBootlegTest.Loose) yield return null;
                caught = SpeedBootlegTest.Holder != null && SpeedBootlegTest.Holder != "player"; Note("pass " + passes + ": " + (caught ? "caught" : "missed") + " " + to.magnitude.ToString("0") + " m, friend at " + going.magnitude.ToString("0") + " m/s");
            }
            if (passes > 0) Check("a friend catches it", caught, SpeedBootlegTest.State);
            Note("score us " + SpeedBootlegTest.Team(loop, true) + " them " + SpeedBootlegTest.Team(loop, false)); SpeedBootlegTest.GiveYou(); yield return null; SpeedGigTest.Move(loop, lapAt + new Vector3(lapFar, 0f, 0f), lapAt + new Vector3(lapFar, 0f, 30f)); note = 0f; int best = 0;
            while (loop.MatchActive && !SpeedGigTest.Done && Time.time - start < budget) { Heal(); if (!SpeedBootlegTest.On) break; best = Mathf.Max(best, SpeedBootlegTest.Points); if (SpeedBootlegTest.Yours) Fly(31f); else { glide = false; Vector3 g = SpeedBootlegTest.At; gaze = g; Vector3 d = g - loop.Rig.FeetWorld - Vector3.up; if (d.magnitude > 1f) SpeedGigTest.Push((d.normalized * 38f - loop.Rig.MotionVelocity).normalized, 80f * Time.deltaTime); } if (Time.time - note > 5f) { note = Time.time; Note((Time.time - start).ToString("0") + " s us " + SpeedBootlegTest.Team(loop, true) + " them " + SpeedBootlegTest.Team(loop, false) + "  " + SpeedBootlegTest.State + " " + SpeedBootlegTest.Riders); } yield return null; }
            Check("flying with it scores", best > 8, best + " points");
        }

        static IEnumerator StageDive(float budget)
        {
            float start = Time.time; yield return Wait(6f); var h = loop.Rig.Head.transform; Picture("start", h.position, h.rotation, 84f); Vector3 victim; int hits = 0; var seen = new HashSet<string>(); foreach (string id in Match_Bots()) seen.Add(id); Note("bot guns " + string.Join(",", new List<string>(seen).ToArray())); Check("bots bring blades and pistols", seen.Count > 1 && !seen.Contains("ump") && !seen.Contains("mk18"), "");
            while (!SpeedGigTest.Done && loop.MatchActive && Time.time - start < budget) { Heal(); if (SpeedGigTest.Dive(loop, hits % 3 == 2 ? 0f : 5f, out victim)) { hits++; for (int k = 0; k < 4; k++) yield return null; if (hits == 1 || hits == 3) Look("dive" + hits, victim + Vector3.up * .6f); } yield return Wait(.5f); }
            Check("counted from above", SpeedGigTest.Dives >= 5, SpeedGigTest.Dives + " of " + hits); while (loop.MatchActive && Time.time - start < budget) yield return null;
        }
        static IEnumerable<string> Match_Bots() { var b = Ashfall.Integration.Playable.BotMove.R26BotRuntime.Active; for (int i = 0; b != null && i < b.Count; i++) yield return b.ReadBotGun(i); }

        // Flies from ring to ring. -gigWet yes: waits for the wave first and lets it bite.
        static IEnumerator GravityRun(float budget)
        {
            float start = Time.time; var root = loop.Map.transform; yield return Wait(.6f); gaze = SpeedGigTest.Goal; yield return null; yield return null; Look("start", SpeedGigTest.Goal); bool wet = Arg("-gigWet", "no") == "yes"; var seen = new HashSet<string>(); int deaths = 0;
            if (wet) { while (SpeedGigTest.FloodClock < 3.6f) yield return null; Vector3 up = root.TransformPoint(new Vector3(228f, 172f, -66f)), down = root.TransformPoint(new Vector3(199f, 170f, -92f)); Picture("wave-comes", down, Quaternion.LookRotation(up - down), 80f); while (SpeedGigTest.FloodClock < 9f) { yield return null; } Mine("carried"); Check("the wave bites", loop.Gameplay.Health + loop.Gameplay.Shield < 200f, loop.Gameplay.Health + "+" + loop.Gameplay.Shield); while (loop.Gameplay.Health > 0f && Time.time - start < 60f) { loop.Gameplay.ApplyPlayerDamage(3f, loop.Rig.FeetWorld); yield return null; } deaths = 1; yield return Wait(4.5f); Check("back on dry ground", SpeedGigTest.FloodAhead(loop.Rig.FeetWorld) > 2f && loop.Gameplay.Health > 0f, SpeedGigTest.FloodAhead(loop.Rig.FeetWorld).ToString("0.0") + " s ahead at " + loop.Rig.FeetWorld.ToString("F0")); Mine("again"); }
            float stood = 0f, since = Time.time; int ring = -1, pushed = -1, helped = 0;
            while (!SpeedGigTest.Done && Time.time - start < budget)
            {
                Heal(); Vector3 me = loop.Rig.FeetWorld + Vector3.up * 1.1f, goal = SpeedGigTest.Goal, have = loop.Rig.MotionVelocity; bool ground = loop.Rig.SmokeGrounded; if (SpeedGigTest.GoalRing != ring) { ring = SpeedGigTest.GoalRing; since = Time.time; Note(Time.time.ToString("0.0") + " ring " + ring + " ahead=" + SpeedGigTest.FloodAhead(me).ToString("0.0") + " level=" + SpeedGigTest.FloodLevel.ToString("0") + " at " + me.ToString("F0") + " v=" + have.magnitude.ToString("0")); }
                // Flies like a player: runs and jumps off the ground, spreads the arms in the air, looks where it wants to go. After 9 s without a ring it gets a push.
                bool hold = ring == 8 && SpeedGigTest.FloodClock < 62f && Arg("-gigHold", "no") == "yes"; // Up the cableway: onto the pad first, and arms in while it throws you up.
                Vector3 pad = SpeedGigTest.Pad; if (ring >= 5 && have.y < 4f && Vector3.Distance(new Vector3(me.x, 0f, me.z), new Vector3(pad.x, 0f, pad.z)) > 1.6f && me.y < goal.y - 6f) goal = pad + Vector3.up * (Vector3.Distance(me, pad) > 12f ? 5f : 1.1f);
                gaze = goal; stick = hold ? 0f : ground ? 1f : 0f; jump = !hold && ground && ring < 5 && Time.time % 1.2f < .15f; glide = !ground && (ring < 5 || have.y < 1f); if (!hold && Time.time - since > 9f) { if (pushed != ring) { pushed = ring; helped++; Note("  pushed at ring " + ring + " from " + me.ToString("F0")); } Vector3 push = (goal - me).normalized * 26f - have; SpeedGigTest.Push(push.normalized, Mathf.Min(push.magnitude, 90f * Time.deltaTime)); }
                stood += Time.deltaTime; if (stood > 3f) { stood = 0f; Note(Time.time.ToString("0.0") + " at " + me.ToString("F1") + " v=" + have.ToString("F1") + " ahead=" + SpeedGigTest.FloodAhead(me).ToString("0.0") + " blocked=" + loop.Rig.GameplayBlocked + " health=" + loop.Gameplay.Health.ToString("0") + " " + SpeedGigTest.Hud); } float c = SpeedGigTest.FloodClock;
                if (ring == 2 && seen.Add("chute")) { Look("chute", goal); Look("chute-back", root.TransformPoint(new Vector3(210f, 167f, -82f))); }
                if (c > 9.5f && seen.Add("wide1")) { Vector3 e = root.TransformPoint(new Vector3(105f, 100f, -120f)), t = root.TransformPoint(new Vector3(150f, 112f, -138f)); Picture("chute-wide", e, Quaternion.LookRotation(t - e), 80f); }
                if (c > 19f && seen.Add("wide2")) { Vector3 e = root.TransformPoint(new Vector3(20f, 32f, -170f)), t = root.TransformPoint(new Vector3(85f, 40f, -195f)); Picture("waterfall", e, Quaternion.LookRotation(t - e), 80f); }
                if (c > 27f && seen.Add("wide3")) { Vector3 e = root.TransformPoint(new Vector3(-30f, 40f, -140f)), t = root.TransformPoint(new Vector3(60f, 8f, -195f)); Picture("town-under", e, Quaternion.LookRotation(t - e), 80f); e = root.TransformPoint(new Vector3(48f, 21f, -176f)); t = root.TransformPoint(new Vector3(20f, 12f, -205f)); Picture("water-close", e, Quaternion.LookRotation(t - e), 75f); }
                if (c > 44f && seen.Add("wide4")) { Vector3 e = root.TransformPoint(new Vector3(-190f, 180f, -110f)), t = root.TransformPoint(new Vector3(60f, 70f, -200f)); Picture("valley", e, Quaternion.LookRotation(t - e), 80f); }
                if (c > 60f && seen.Add("wide5")) { Vector3 e = root.TransformPoint(new Vector3(-225f, 185f, -140f)), t = root.TransformPoint(new Vector3(0f, 130f, -190f)); Picture("full", e, Quaternion.LookRotation(t - e), 80f); }
                yield return null;
            }
            Note("finished at flood clock " + SpeedGigTest.FloodClock.ToString("0.0") + " deaths=" + deaths + " pushes=" + helped);
        }

        // THE HEIST: three locks, the core, and out along the rings with the jet behind. -gigHold yes: gets caught twice on the way.
        static IEnumerator Heist(float budget)
        {
            float start = Time.time; yield return Wait(1f); bool hold = Arg("-gigHold", "no") == "yes"; Check("three locks", SpeedGigTest.HeistLock(0, out _, out _) && SpeedGigTest.HeistLock(1, out _, out _) && SpeedGigTest.HeistLock(2, out _, out _), SpeedGigTest.Hud); Mine("start");
            for (int i = 0; i < 3; i++)
            {
                Vector3 at, face, floor; if (!SpeedGigTest.HeistLock(i, out at, out face)) continue; if (!SpeedGigTest.Floor(at + face * 7f, out floor)) floor = at + face * 7f; Note("lock " + i + " at " + at.ToString("F1") + " faces " + face.ToString("F1") + " floor under it " + (SpeedGigTest.Floor(at + face * .8f, out Vector3 under) ? (at.y - under.y).ToString("0.00") + " m below" : "none")); SpeedGigTest.Move(loop, floor + Vector3.up * .1f, at); gaze = at + Vector3.up * .8f; for (int k = 0; k < 24; k++) yield return null; Look("lock" + i, at + Vector3.up * .8f); Vector3 e = at + face * 2.2f + Vector3.up * 1.4f + Vector3.Cross(Vector3.up, face) * 1.1f; Picture("lock" + i + "-close", e, Quaternion.LookRotation(at + Vector3.up * .7f - e), 60f);
                for (int k = 0; k < 14 && SpeedGigTest.HeistLock(i, out at, out face); k++) { Heal(); SpeedGigTest.HitLock(i, 80f); for (int q = 0; q < 7; q++) yield return null; } for (int k = 0; k < 10; k++) yield return null; Look("lock" + i + "-breaks", at + Vector3.up * .8f); yield return Wait(.8f); Picture("lock" + i + "-open", e, Quaternion.LookRotation(at + Vector3.up * .7f - e), 60f); Check("lock " + (i + 1), SpeedGigTest.HeistBroken == i + 1, SpeedGigTest.Hud);
            }
            { Vector3 c = SpeedGigTest.HeistCore, away = c - SpeedGigTest.HeistPoint(40f), floor; away.y = 0f; away = away.normalized; if (!SpeedGigTest.Floor(c + away * 6f, out floor)) floor = c + away * 6f; SpeedGigTest.Move(loop, floor + Vector3.up * .1f, c); gaze = c; for (int k = 0; k < 24; k++) yield return null; Look("core", c); Vector3 e = c + away * 2.4f + Vector3.up * .8f; Picture("core-close", e, Quaternion.LookRotation(c - e), 60f); Note("core floor " + (c.y - floor.y).ToString("0.00") + " m below"); if (!SpeedGigTest.Floor(c + away * 1.2f, out floor)) floor = c; SpeedGigTest.Move(loop, floor + Vector3.up * .1f, c); }
            float t0 = Time.time; while (!SpeedGigTest.HeistTaken && Time.time - t0 < 5f) yield return null; Check("has the core", SpeedGigTest.HeistTaken, ""); Check("rings", SpeedGigTest.HeistRings > 12, SpeedGigTest.HeistRings + " on " + SpeedGigTest.HeistLength.ToString("0") + " m");
            var seen = new HashSet<string>(); int ring = -1, falls = 0; float since = Time.time, tell = 0f, near = 999f, far = 0f, side = 1f; bool aimed = false; t0 = Time.time; float healed = loop.Gameplay.Health;
            while (!SpeedGigTest.Done && Time.time - start < budget)
            {
                Vector3 me = loop.Rig.FeetWorld + Vector3.up * 1.1f, goal = SpeedGigTest.HeistGoal, have = loop.Rig.MotionVelocity; bool ground = loop.Rig.SmokeGrounded; float gap = SpeedGigTest.JetGap, s = SpeedGigTest.HeistYou, len = Mathf.Max(1f, SpeedGigTest.HeistLength); if (Time.time - t0 > 5f) { near = Mathf.Min(near, gap); far = Mathf.Max(far, gap); }
                if (SpeedGigTest.HeistNext != ring) { ring = SpeedGigTest.HeistNext; since = Time.time; Note((Time.time - t0).ToString("0.0") + " ring " + ring + " s=" + s.ToString("0") + " v=" + have.magnitude.ToString("0") + " jet " + gap.ToString("0") + " m " + SpeedGigTest.JetDoing + " hits=" + SpeedGigTest.HeistHits); }
                bool stall = hold && falls < 2 && s > len * (falls == 0 ? .25f : .6f); if (!stall) { Heal(); goal += Vector3.zero; Vector3 want = (goal - me).normalized * 36f; if (SpeedGigTest.JetAims) { if (!aimed) { aimed = true; side = -side; } want += Vector3.Cross(Vector3.up, want).normalized * side * (Arg("-gigWet", "no") == "yes" ? 0f : 13f); } else aimed = false; Vector3 push = want - have; SpeedGigTest.Push(push.normalized, Mathf.Min(push.magnitude, 70f * Time.deltaTime)); }
                else if (loop.Gameplay.Health <= 0f) { falls++; Note("caught at s=" + s.ToString("0") + " hits=" + SpeedGigTest.HeistHits); Mine("caught" + falls); float w = Time.time; while (loop.Gameplay.Health <= 0f && Time.time - w < 8f) yield return null; for (int k = 0; k < 5; k++) yield return null; Check("back on the way " + falls, loop.Gameplay.Health > 0f && Vector3.Distance(loop.Rig.FeetWorld, SpeedGigTest.HeistPoint(SpeedGigTest.HeistYou)) < 25f, "s=" + SpeedGigTest.HeistYou.ToString("0") + " v=" + loop.Rig.MotionVelocity.magnitude.ToString("0") + " gap=" + SpeedGigTest.JetGap.ToString("0")); Mine("again" + falls); }
                gaze = goal; glide = !ground; jump = ground && Time.time % .8f < .1f; stick = ground ? 1f : 0f;
                if (Time.time - tell > 2f) { tell = Time.time; Note("   " + (Time.time - t0).ToString("0.0") + " at " + me.ToString("F0") + " v=" + have.magnitude.ToString("0") + " hp=" + loop.Gameplay.Health.ToString("0") + " " + SpeedGigTest.Hud + " shots=" + SpeedGigTest.JetShots); }
                float c = Time.time - t0; Vector3 jet = SpeedGigTest.JetAt; if (c > 1.1f && seen.Add("comes")) Look("jet-comes", jet); if (c > 2.3f && seen.Add("ahead")) Look("ahead", goal);
                foreach (float at in new[] { .1f, .28f, .45f, .62f, .8f, .93f }) if (s > len * at) { string k = at.ToString("0.00", CultureInfo.InvariantCulture); if (seen.Add("f" + k)) Look("fly" + k, goal); if (gap < 80f && seen.Add("b" + k)) Look("back" + k, jet); }
                if (SpeedGigTest.JetAims && s > len * .2f && seen.Add("aims")) { yield return Wait(.5f); Look("aims", SpeedGigTest.JetAt); } if (SpeedGigTest.JetDoing.StartsWith("Shoot") && seen.Add("shoots")) Look("shoots", jet); if (SpeedGigTest.JetDoing.Contains("rocket") && seen.Add("rocket")) { yield return Wait(.35f); Look("rocket", SpeedGigTest.JetAt); }
                if (gap < 70f && s > len * .35f && seen.Add("jet-close")) { Vector3 w = (SpeedGigTest.HeistPoint(s) - SpeedGigTest.HeistPoint(s - 8f)).normalized, e = jet + w * 9f + Vector3.Cross(Vector3.up, w) * 3.6f + Vector3.up * 1.2f; Picture("jet-close", e, Quaternion.LookRotation(jet - e), 60f); }
                yield return null;
            }
            Note("escape took " + (Time.time - t0).ToString("0.0") + " s, gap " + near.ToString("0") + " to " + far.ToString("0") + " m, hits " + SpeedGigTest.HeistHits + ", shots " + SpeedGigTest.JetShots + ", falls " + falls); for (int k = 0; k < 5; k++) { yield return Wait(.55f); if (SpeedGigTest.JetUp) Look("dive" + k, SpeedGigTest.JetAt); }
        }

        // LIGHTNING ROD: be the hottest and lead it onto them, stand still in it once, be cold and let it find one of them.
        static IEnumerator Rod(float budget)
        {
            float start = Time.time; while (!SpeedGigTest.StormOn && Time.time - start < 20f) yield return null; Check("there is a storm", SpeedGigTest.StormOn, SpeedGigTest.Storm); if (!SpeedGigTest.StormOn) yield break; Front("start");
            for (int go = 0; go < 6 && loop.MatchActive && Time.time - start < budget; go++)
            {
                bool still = go == 3, cold = go >= 4; int before = SpeedGigTest.StormStrikes, led = SpeedGigTest.StormLed, hits = SpeedGigTest.StormHits; float t = Time.time, hop = -9f; bool seen = false, away = false; Vector3 foe; string s = go + (still ? "-still" : cold ? "-cold" : "-led");
                while (SpeedGigTest.StormStrikes == before && loop.MatchActive && Time.time - t < 16f)
                {
                    Heal(); SpeedGigTest.SetHeat(cold ? 0f : 97f); float left = SpeedGigTest.StormLeft; if (!seen && left < 2.2f) { seen = true; Front("gather" + s); }
                    if (!still && !cold && !away && left < 1.1f && left > 0f && Time.time - hop > .2f && SpeedGigTest.Enemy(loop.Rig.FeetWorld, out foe)) { hop = Time.time; SpeedGigTest.Move(loop, foe + new Vector3(1.4f, .2f, 0f), foe); }
                    if (left <= 0f && !away) { away = true; if (!still && !cold) SpeedGigTest.Push(new Vector3(1f, .5f, 0f), 26f); Picture("lock" + s, SpeedGigTest.StormSpot + new Vector3(15f, 7f, 9f), Quaternion.LookRotation(new Vector3(-15f, -5.5f, -9f)), 75f); }
                    yield return null;
                }
                yield return null; yield return null; { Vector3 e = SpeedGigTest.StormSpot + new Vector3(26f, 9f, 17f); Picture("bolt" + s, e, Quaternion.LookRotation(SpeedGigTest.StormSpot + Vector3.up * 13f - e), 82f); } if (!cold) Front("after" + s);
                Vector3 close; Note(s + ": " + SpeedGigTest.Storm + (SpeedGigTest.Enemy(SpeedGigTest.StormSpot, out close) ? " next enemy at " + Vector3.Distance(close, SpeedGigTest.StormSpot).ToString("0.0") + " m" : "") + " health " + loop.Gameplay.Health + "+" + loop.Gameplay.Shield); if (still) Check("standing in it hurts", SpeedGigTest.StormHits > hits, ""); yield return Wait(.6f);
            }
            Check("led onto them", SpeedGigTest.StormLed > 0, SpeedGigTest.Storm); yield return Slaughter(budget, start);
        }
        static IEnumerator Slaughter(float budget, float start) { float warped = 0f; while (loop.MatchActive && !SpeedGigTest.Done && Time.time - start < budget) { Heal(); SpeedGigTest.Slay(); if (Time.time - warped > 9f) { warped = Time.time; SpeedGigTest.SetHeat(100f); SpeedGigTest.Warp(loop.Rig.Head.transform.forward); Note(SpeedGigTest.Score(loop)); } yield return Wait(.5f); } }
        static IEnumerator Watch(float budget) { float start = Time.time; int n = 0; while (loop.MatchActive && !SpeedGigTest.Done && Time.time - start < budget) { Heal(); if (n < 4 && Time.time - start > 4f + n * 8f) { n++; var h = loop.Rig.Head.transform; Picture("watch", h.position, h.rotation, 84f); } yield return null; } }
    }
}
#endif
