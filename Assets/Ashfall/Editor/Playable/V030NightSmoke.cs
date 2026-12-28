#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0 b3: plays an ALL-NIGHTER in the editor with XR off. Picks a riff after every wave, lets each wave come in for a few
    /// seconds, then shoots it down, tries every riff on a live enemy in wave 2, and takes pictures on the way.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V030NightSmoke.Run
    ///     -nightOutput &lt;dir&gt; [-nightMap forge:amp-sky] [-nightSeed 7] [-nightVolume 1] [-nightWaves 12] [-nightEnd home|fall]
    ///     [-nightRiffs yes|no] [-nightLoud lights_out] [-nightLook 6] -logFile &lt;dir&gt;/unity.log
    /// </summary>
    [InitializeOnLoad]
    public static class V030NightSmoke
    {
        const string Key = "Speed.V030NightSmoke";
        static readonly Stack<IEnumerator> running = new Stack<IEnumerator>();
        static V030NightSmoke() { EditorApplication.playModeStateChanged += Changed; }

        static string Arg(string name, string fallback) { string v = R23PlayableBuild.Argument(name); return string.IsNullOrEmpty(v) ? fallback : v; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            string output = Arg("-nightOutput", ""); if (output == "") throw new Exception("-nightOutput <dir> required");
            Directory.CreateDirectory(output); SessionState.SetString(Key, output); SessionState.SetBool(Key + ".pass", false);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { running.Clear(); running.Push(Exercise()); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; running.Clear(); SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true;
                EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2);
            }
        }

        static int frame = -1;
        static void Pump()
        {
            if (running.Count == 0 || Time.frameCount == frame) return; frame = Time.frameCount; Body();
            try
            {
                var top = running.Peek();
                if (!top.MoveNext()) { if (running.Count > 0) running.Pop(); return; }
                if (top.Current is IEnumerator inner) running.Push(inner);
            }
            catch (Exception e) { Debug.LogException(e); Finish("exception: " + e.Message); }
        }

        // While a boss is on, the player has a body that can be thrown, carried and dropped.
        static void Body()
        {
            if (loop == null || !loop.Ready || !loop.MatchActive || !SpeedGigTest.HasBoss) return;
            try { loop.Rig.SmokeBody(loop.Rig.transform.eulerAngles.y, 0f, false, false, false, 0f, Mathf.Min(Time.deltaTime, .05f)); } catch (Exception e) { Debug.LogException(e); }
        }
        static readonly StringBuilder log = new StringBuilder(); static int failed, passed, shots;
        static void Note(string line) { log.AppendLine(line); Debug.Log("NIGHT SMOKE " + line); }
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
            var head = loop.Rig.Head; var camera = new GameObject("Night photo").AddComponent<Camera>();
            camera.CopyFrom(head); camera.stereoTargetEye = StereoTargetEyeMask.None; camera.transform.SetPositionAndRotation(eye, look); camera.fieldOfView = fov;
            var rt = RenderTexture.GetTemporary(1500, 1000, 24, RenderTextureFormat.ARGB32); var prev = RenderTexture.active; Texture2D pixels = null;
            try { camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt; pixels = new Texture2D(1500, 1000, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, 1500, 1000), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(SessionState.GetString(Key, "."), (++shots).ToString("00") + "-" + name + ".png"), pixels.EncodeToPNG()); }
            finally { RenderTexture.active = prev; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); if (pixels != null) UnityEngine.Object.Destroy(pixels); UnityEngine.Object.Destroy(camera.gameObject); }
        }
        static void Mine(string name) { var h = loop.Rig.Head.transform; Picture(name, h.position, h.rotation, 84f); }
        /// <summary>From behind and above you, toward the nearest of them.</summary>
        static void Scene(string name)
        {
            Vector3 feet, chest; Vector3 me = loop.Rig.FeetWorld + Vector3.up * 1.6f; if (!SpeedNightTest.Enemy(0, out feet, out chest)) { Mine(name); return; }
            Vector3 to = chest - me; to.y = 0f; Vector3 way = to.sqrMagnitude > .1f ? to.normalized : Vector3.forward, side = Vector3.Cross(Vector3.up, way); float d = Mathf.Clamp(to.magnitude * .35f, 4f, 9f);
            Vector3 eye = chest - way * d + side * d * .35f + Vector3.up * 1.4f; RaycastHit hit; if (Physics.Linecast(chest + Vector3.up * .3f, eye, out hit, 1 | 1 << 8, QueryTriggerInteraction.Ignore)) eye = hit.point + (chest - eye).normalized * .4f;
            Picture(name, eye, Quaternion.LookRotation(chest - eye), 62f);
        }

        static IEnumerator Exercise()
        {
            log.Length = 0; failed = passed = shots = 0; loop = null;
            string map = Arg("-nightMap", "forge:amp-sky"), root = Path.Combine(SessionState.GetString(Key, "."), "progress-root");
            int seed = int.Parse(Arg("-nightSeed", "7"), CultureInfo.InvariantCulture), volume = int.Parse(Arg("-nightVolume", "1"), CultureInfo.InvariantCulture), waves = int.Parse(Arg("-nightWaves", "12"), CultureInfo.InvariantCulture);
            float look = float.Parse(Arg("-nightLook", "6"), CultureInfo.InvariantCulture); bool home = Arg("-nightEnd", "home") == "home", riffs = Arg("-nightRiffs", "yes") == "yes";
            if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset();
            float until = Time.realtimeSinceStartup + 180f;
            while (Time.realtimeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Finish("boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            SpeedNightTest.Prepare(seed, volume);
            typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", BindingFlags.Instance | BindingFlags.NonPublic).Invoke(loop, new object[] { R24PlayableMatchRules.ForPreset("waves", map).With("loud", Arg("-nightLoud", "none")) });
            until = Time.realtimeSinceStartup + 150f;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == map)) { if (loop.Failure != null) break; yield return null; }
            if (!loop.MatchActive) { Finish("match did not start: " + loop.Failure); yield break; }
            loop.StartPlaying(); Note("night on " + map + " seed " + seed + " volume " + volume + ": " + SpeedNightTest.State);

            until = Time.realtimeSinceStartup + 20f; while (!SpeedNightTest.Posters && Time.realtimeSinceStartup < until) yield return null;
            Check("posters before the first wave", SpeedNightTest.Posters && SpeedNightTest.Wave == 0 && SpeedNightTest.Breather, SpeedNightTest.State); Check("three posters", SpeedNightTest.PosterCount == (volume >= 7 ? 2 : 3), SpeedNightTest.PosterCount.ToString());
            yield return new WaitForSecondsRealtime(.6f); SpeedNightTest.Settle(); yield return null; Mine("deal-first"); SpeedNightTest.Pick(0);

            // Only the sunrise: -nightSunrise yes. Pictures along the way, from your eyes and from above the roofs.
            if (Arg("-nightSunrise", "no") == "yes")
            {
                until = Time.realtimeSinceStartup + 6f; while (SpeedNightTest.Posters && Time.realtimeSinceStartup < until) yield return null; SpeedNightTest.Sunrise(loop); float next = .02f;
                until = Time.realtimeSinceStartup + 60f; while (next < 2f && Time.realtimeSinceStartup < until)
                {
                    Heal(); if (SpeedNightTest.Rise >= next) { var h = loop.Rig.Head.transform; Vector3 f = h.forward; f.y = 0f; f.Normalize(); Mine("sunrise-" + (int)(next * 100)); Picture("above-" + (int)(next * 100), h.position + Vector3.up * 9f, Quaternion.LookRotation(f + Vector3.up * .05f), 84f); if (next >= .98f) Picture("behind", h.position + Vector3.up * 9f, Quaternion.LookRotation(-f), 84f); next = next < .2f ? .25f : next < .4f ? .5f : next < .7f ? .98f : 3f; }
                    yield return null;
                }
                Check("the sun came up", SpeedNightTest.Rise >= .98f, SpeedNightTest.Rise.ToString("0.00")); loop.ReturnToLobby(); yield return null; yield return null; Check("and went with the map", SpeedNightTest.Rise == 0f, ""); Finish(null); yield break;
            }

            for (int wave = 1; wave <= waves; wave++)
            {
                until = Time.realtimeSinceStartup + 40f;
                while (Time.realtimeSinceStartup < until && !(SpeedNightTest.Wave == wave && !SpeedNightTest.Breather)) { if (SpeedNightTest.Posters && wave > 1) { SpeedNightTest.Pick(wave % 3); } Heal(); yield return null; }
                if (SpeedNightTest.Wave != wave || SpeedNightTest.Breather) { Finish("wave " + wave + " did not start: " + SpeedNightTest.State); yield break; }
                for (int i = 0; i < 25; i++) yield return null; if (wave <= 4) Mine("wave" + wave + "-slam");
                float t0 = Time.time; bool shot = false; while (Time.time - t0 < look) { Heal(); if (!shot && Time.time - t0 > look * .75f) { shot = true; Scene("wave" + wave + "-" + SpeedNightTest.Theme.ToLowerInvariant()); } yield return null; }
                Note("wave " + wave + " " + SpeedNightTest.Theme + " left=" + SpeedNightTest.Left + "  " + SpeedNightTest.Roster());
                if (wave == 2 && riffs) { yield return SpeedNightTest.Riffs(loop, Check, n => { if (n == "riff-roadie" || n == "riff-hard-landing") Mine(n); else Mine(n); }); }
                int kills = 0; float told = 0f; var hands = new V030BossHands(); until = Time.realtimeSinceStartup + 150f;
                while (!SpeedNightTest.Breather && Time.realtimeSinceStartup < until) { Heal(); if (SpeedNightTest.KillOne(loop, kills % 3 == 0)) kills++; for (int i = 0; i < 6; i++) { hands.Step(loop); yield return null; } if (SpeedGigTest.HasBoss && Time.realtimeSinceStartup > told) { told = Time.realtimeSinceStartup + 5f; Note("   boss " + SpeedGigTest.BossId + " " + SpeedGigTest.Doing + (SpeedGigTest.Open ? " OPEN" : "") + " at " + SpeedGigTest.BossAt.ToString("0") + " you " + loop.Rig.FeetWorld.ToString("0") + " far " + Vector3.Distance(SpeedGigTest.BossAt, loop.Rig.FeetWorld).ToString("0") + " health " + loop.Gameplay.Health.ToString("0")); } }
                if (!SpeedNightTest.Breather) { Finish("wave " + wave + " could not be cleared: " + SpeedNightTest.State + " " + SpeedNightTest.Roster()); yield break; }
                Note("wave " + wave + " cleared, " + kills + (hands.Seen != "" ? " shots at " + hands.Seen + " and its band" : " kills"));
                until = Time.realtimeSinceStartup + 15f; while (!SpeedNightTest.Posters && Time.realtimeSinceStartup < until) { Heal(); yield return null; }
                Check("posters after wave " + wave, SpeedNightTest.Posters, SpeedNightTest.State);
                if (wave == 1 || wave == 4 || wave == 7 || wave == 12) { yield return new WaitForSecondsRealtime(.6f); SpeedNightTest.Settle(); yield return null; Mine("deal-after-" + wave); }
            }
            Check("survived flag", SpeedNightTest.Survived == waves >= 12, SpeedNightTest.State);
            if (home && waves >= 12) SpeedNightTest.Pick(0); else { if (SpeedNightTest.Posters) SpeedNightTest.Pick(1); }
            until = Time.realtimeSinceStartup + (home && waves >= 12 ? 10f : 120f);
            while (loop.MatchActive && Time.realtimeSinceStartup < until) { if (SpeedNightTest.Posters && !(home && waves >= 12)) SpeedNightTest.Pick(0); if (!home) loop.Gameplay.ApplyDirectPlayerDamage(500f); yield return null; }
            if (!home) { Note("lives " + loop.WaveLivesRemaining + " " + SpeedNightTest.State); Mine("fallen"); }
            Check("the night ends", !loop.MatchActive, SpeedNightTest.State);
            float shown = Time.realtimeSinceStartup + (waves >= 12 ? 12f : 6f); while (Time.realtimeSinceStartup < shown) yield return null; Mine("results");
            var award = ProgressionRuntime.LastAward; if (award == null) Check("award", false, "none"); else { foreach (var line in award.Lines) Note("award " + line); Check("award", award.Total > 0, award.Total + " XP"); if (waves >= 12) Check("VOLUME booked", ProgressionRuntime.Service.Profile.NightVolume == volume, "best volume " + ProgressionRuntime.Service.Profile.NightVolume); }
            Finish(null);
        }
        static void Heal() { if (loop.Gameplay.Health < 60f || loop.Gameplay.Shield < 60f) loop.TryApplyGain(100f, 100f, false); }
    }
}
#endif
