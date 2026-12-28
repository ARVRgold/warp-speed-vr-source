#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0 M0: an offline Quick Match against the in-game bots, run in the editor with XR off. The player stands still.
    /// Checks that bots spawn, move, shoot and score, so changes to the bot code (the HYMN NOUGHT cut) and to match end
    /// (progression awards) can be checked without a headset. Logs "BOT MATCH ..." lines and writes result.txt.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V030BotMatchSmoke.Run
    ///     -botMatchOutput &lt;dir&gt; [-botMatchPreset team_respawn|free_for_all|team_revive|waves] [-botMatchMap forge:amp-sky]
    ///     [-botMatchCast yes] [-botMatchSeconds 75] [-botMatchTimeLimit 100] [-botMatchLoud tank_night] -logFile &lt;dir&gt;/unity.log
    /// With -botMatchTimeLimit the match runs to its results and the smoke also checks the progression award: XP paid,
    /// a finished match, and the profile saved (to &lt;output&gt;/progress-root, never the editor's own profile).
    /// </summary>
    [InitializeOnLoad]
    public static class V030BotMatchSmoke
    {
        const string Key = "Speed.V030BotMatchSmoke";
        static IEnumerator running;
        static V030BotMatchSmoke() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            string output = R23PlayableBuild.Argument("-botMatchOutput");
            if (string.IsNullOrEmpty(output)) throw new Exception("-botMatchOutput <dir> required");
            Directory.CreateDirectory(output);
            SessionState.SetString(Key, output);
            SessionState.SetString(Key + ".preset", Arg("-botMatchPreset", "team_respawn"));
            SessionState.SetString(Key + ".map", Arg("-botMatchMap", "forge:amp-sky"));
            SessionState.SetString(Key + ".loud", Arg("-botMatchLoud", ""));
            SessionState.SetString(Key + ".cast", Arg("-botMatchCast", ""));
            SessionState.SetFloat(Key + ".seconds", float.Parse(Arg("-botMatchSeconds", "75"), System.Globalization.CultureInfo.InvariantCulture));
            SessionState.SetInt(Key + ".limit", int.Parse(Arg("-botMatchTimeLimit", "0"), System.Globalization.CultureInfo.InvariantCulture));
            SessionState.SetString(Key + ".kit", Arg("-botMatchKit", "")); // a gun to start with, taken as if you owned it
            SessionState.SetBool(Key + ".pass", false);
            EditorApplication.isPlaying = true;
        }

        static string Arg(string name, string fallback) { string v = R23PlayableBuild.Argument(name); return string.IsNullOrEmpty(v) ? fallback : v; }

        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { running = Exercise(); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; running = null;
                SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true;
                EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2);
            }
        }

        static void Pump()
        {
            if (running == null) return;
            bool more;
            try { more = running.MoveNext(); }
            catch (Exception e) { Debug.LogException(e); Finish(false, "exception: " + e.Message); return; }
            if (!more) running = null;
        }

        static readonly StringBuilder report = new StringBuilder();
        static void Note(string line) { report.AppendLine(line); Debug.Log("BOT MATCH " + line); }

        static void Finish(bool pass, string why)
        {
            Note((pass ? "PASS" : "FAIL") + (string.IsNullOrEmpty(why) ? "" : " " + why));
            try { File.WriteAllText(Path.Combine(SessionState.GetString(Key, "."), "result.txt"), report.ToString()); } catch (Exception) { }
            SessionState.SetBool(Key + ".pass", pass);
            running = null;
            EditorApplication.isPlaying = false;
        }

        /// <summary>What the player sees, turned toward the nearest tank or bot now and then would hide what is ahead: straight out of the head.</summary>
        static void Picture(R23PlayableLoop loop, string name)
        {
            var go = new GameObject("Bot match camera"); var camera = go.AddComponent<Camera>(); camera.CopyFrom(loop.Rig.Head); camera.enabled = false; camera.stereoTargetEye = StereoTargetEyeMask.None; camera.fieldOfView = 84f; camera.aspect = 1.5f;
            // Every other picture turns to the nearest tank, the rest look round.
            int number = int.Parse(name.Substring(name.Length - 2)); var eye = loop.Rig.Head.transform.position; var turn = Quaternion.Euler(4f, loop.Rig.Head.transform.eulerAngles.y + number * 60f, 0f); float least = 80f;
            if ((number & 1) == 0 && loop.Rig.ReadVehicles != null) foreach (var v in loop.Rig.ReadVehicles()) if (v.Kind == "tank") { var at = new Vector3(v.Rest.X, v.Rest.Y, v.Rest.Z); float d = Vector3.Distance(at, eye); if (d < least && d > 1f) { least = d; turn = Quaternion.LookRotation(at - eye); } }
            if (least < 80f) Note(name + " nearest tank " + least.ToString("0") + " m");
            camera.transform.SetPositionAndRotation(eye, turn);
            Save(camera, name);
        }

        /// <summary>-botMatchCast yes: the characters as they are in the match. A bot's face from 1.3 m, the same bot whole from 3.4 m, and the player looking down at itself.</summary>
        static void CastPicture(R23PlayableLoop loop, int number)
        {
            var bots = R26BotRuntime.Active; if (bots == null || bots.Count == 0) return;
            var go = new GameObject("Bot match camera"); var camera = go.AddComponent<Camera>(); camera.CopyFrom(loop.Rig.Head); camera.enabled = false; camera.stereoTargetEye = StereoTargetEyeMask.None; camera.aspect = 1.5f; camera.nearClipPlane = .05f;
            int kind = number % 5;
            if (kind == 4) { camera.fieldOfView = 95f; var head = loop.Rig.Head.transform; camera.transform.SetPositionAndRotation(head.position, Quaternion.Euler(58f, head.eulerAngles.y, 0f)); Save(camera, "cast-" + number.ToString("00") + "-own-body"); return; }
            for (int k = 0; k < bots.Count; k++)
            {
                int i = (number / 5 * 2 + kind / 2 + k) % bots.Count; var a = bots.ReadBotAvatar(i); if (a == null || !a.Visible || a.Head == null) continue;
                Vector3 at = a.Head.position, front = Vector3.ProjectOnPlane(a.Head.forward, Vector3.up).normalized; bool near = kind % 2 == 0;
                front = Quaternion.Euler(0f, near ? 18f : -28f, 0f) * front; Vector3 look = at + Vector3.down * (near ? .12f : .75f), eye = look + front * (near ? 1.3f : 3.4f) + Vector3.up * (near ? .12f : .5f);
                RaycastHit wall; if (Physics.Raycast(look, (eye - look).normalized, out wall, (eye - look).magnitude, ~0, QueryTriggerInteraction.Ignore) && wall.distance < (near ? .8f : 2.2f)) continue;
                camera.fieldOfView = near ? 42f : 46f; camera.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(look - eye)); Save(camera, "cast-" + number.ToString("00") + (near ? "-face" : "-body") + "-bot" + i); Note("cast " + number + " bot " + i + " " + (a.Appearance != null ? a.Appearance.name : "")); return;
            }
            UnityEngine.Object.Destroy(go);
        }

        static void Save(Camera camera, string name)
        {
            var go = camera.gameObject;
            var rt = RenderTexture.GetTemporary(1500, 1000, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var was = RenderTexture.active;
            try { camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt; var pixels = new Texture2D(1500, 1000, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, 1500, 1000), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(SessionState.GetString(Key, "."), name + ".png"), pixels.EncodeToPNG()); UnityEngine.Object.Destroy(pixels); }
            finally { RenderTexture.active = was; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); UnityEngine.Object.Destroy(go); }
        }

        static IEnumerator Exercise()
        {
            report.Length = 0;
            string preset = SessionState.GetString(Key + ".preset", "team_respawn"), mapId = SessionState.GetString(Key + ".map", "forge:amp-sky");
            float seconds = SessionState.GetFloat(Key + ".seconds", 75f);
            int limit = SessionState.GetInt(Key + ".limit", 0);
            string progressRoot = Path.Combine(SessionState.GetString(Key, "."), "progress-root");
            if (Directory.Exists(progressRoot)) Directory.Delete(progressRoot, true);
            Directory.CreateDirectory(progressRoot);
            ProgressionRuntime.RootOverride = progressRoot; ProgressionRuntime.Reset();
            R23PlayableLoop loop = null;
            float until = Time.realtimeSinceStartup + 180f;
            while (Time.realtimeSinceStartup < until)
            {
                loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
                if (loop != null && (loop.Ready || loop.Failure != null)) break;
                yield return null;
            }
            if (loop != null && loop.Failure != null) { until = Time.realtimeSinceStartup + 3f; while (Time.realtimeSinceStartup < until) yield return null; Picture(loop, "failed-00"); } // what the player is told
            if (loop == null || !loop.Ready) { Finish(false, "boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            Note("booted map=" + loop.Map.MapId);

            string kit = SessionState.GetString(Key + ".kit", ""), kitBefore = SpeedStartingLoadout.Primary;
            if (kit != "") { ProgressionRuntime.Service.UnlockAll = true; SpeedStartingLoadout.Enabled = true; SpeedStartingLoadout.SetPrimary(kit); }
            var rules = R24PlayableMatchRules.ForPreset(preset, mapId);
            if (limit > 0) rules = rules.With("time_limit", limit);
            string loud = SessionState.GetString(Key + ".loud", ""); if (loud != "") rules = rules.With("loud", loud);
            var request = typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", BindingFlags.Instance | BindingFlags.NonPublic);
            if (request == null) { Finish(false, "RequestLocalMatch not found"); yield break; }
            request.Invoke(loop, new object[] { rules });
            until = Time.realtimeSinceStartup + 150f;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready && loop.Map != null && loop.Map.MapId == mapId)) { if (loop.Failure != null) break; yield return null; }
            if (!loop.MatchActive) { Finish(false, "match did not start (map " + loop.Map?.MapId + ", failure " + loop.Failure + ")"); yield break; }
            loop.StartPlaying();
            if (loop.Map.HasWater)
            {
                // Hoverbikes ride on water: how much of the ground plan has some, from the middle outward (relay's coast used to be dry).
                var ring = new int[4]; var wet = new int[4]; Bounds b = loop.Map.Bounds; float low = 9999f, high = -9999f;
                for (float x = b.min.x + 4f; x < b.max.x; x += 8f) for (float z = b.min.z + 4f; z < b.max.z; z += 8f)
                {
                    if (Mathf.Abs(x - b.center.x) > 430f || Mathf.Abs(z - b.center.z) > 430f) continue; float y;
                    int k = Mathf.Min(3, (int)(4f * Mathf.Max(Mathf.Abs(x - b.center.x) / Mathf.Min(430f, b.extents.x), Mathf.Abs(z - b.center.z) / Mathf.Min(430f, b.extents.z)))); ring[k]++;
                    if (loop.Map.WaterAt(new Vector3(x, b.max.y, z), 1f, out y)) { wet[k]++; low = Mathf.Min(low, y); high = Mathf.Max(high, y); }
                }
                Note("water by ring, middle to edge: " + wet[0] + "/" + ring[0] + " " + wet[1] + "/" + ring[1] + " " + wet[2] + "/" + ring[2] + " " + wet[3] + "/" + ring[3] + " height " + low.ToString("0.0") + " to " + high.ToString("0.0"));
            }
            Note("match preset=" + preset + " map=" + loop.Map.MapId + " mode=" + loop.ActualMatchRules.Mode + " teams=" + loop.ActualMatchRules.Teams);

            if (kit != "")
            {
                float settle = Time.realtimeSinceStartup + 4f; while (Time.realtimeSinceStartup < settle) yield return null;
                string owned = string.Join(",", loop.Gameplay.OwnedWeaponActionIds), held = loop.Gameplay.ActiveWeaponName; Picture(loop, "kit-" + kit + "-01");
                Note("kit " + SpeedStartingLoadout.StartItems + " owned=" + owned + " held=" + held + " ammo=" + loop.Gameplay.Ammo + "/" + loop.Gameplay.Reserve + " race=" + SpeedStartingLoadout.RaceBlade);
                bool there = SpeedStartingLoadout.Primary == kit && System.Array.IndexOf(loop.Gameplay.OwnedWeaponActionIds, kit) >= 0 && loop.Gameplay.HasWeapon && loop.Gameplay.Ammo > 0;
                SpeedStartingLoadout.SetPrimary(kitBefore); if (!there) { Finish(false, "the kit did not bring the " + kit); yield break; }
            }
            float start = Time.realtimeSinceStartup, nextLog = start + 15f;
            int maxBots = 0, shot = 0; float nextPicture = start + 4f; bool cast = SessionState.GetString(Key + ".cast", "") != ""; int portraits = 0; float nextPortrait = start + 6f;
            while (Time.realtimeSinceStartup - start < seconds && loop.MatchActive)
            {
                var bots = R26BotRuntime.Active;
                if (bots != null) maxBots = Mathf.Max(maxBots, bots.Count);
                if (loud != "" && Time.realtimeSinceStartup > nextPicture && shot < 12) { nextPicture += Mathf.Max(3f, seconds / 12f); Picture(loop, "loud-" + shot++.ToString("00")); }
                if (cast && Time.realtimeSinceStartup > nextPortrait && portraits < 20) { nextPortrait = Time.realtimeSinceStartup + Mathf.Max(1f, (seconds - 8f) / 20f); CastPicture(loop, portraits++); }
                if (Time.realtimeSinceStartup >= nextLog && bots != null)
                {
                    nextLog += 15f;
                    Note("t=" + (Time.realtimeSinceStartup - start).ToString("F0") + " bots=" + bots.Count + " shots=" + bots.ShotsFired + " hitsOnPlayer=" + bots.HitsOnPlayer + " botDeaths=" + bots.BotDeaths + " avgMs=" + bots.LastAverageMs.ToString("F2"));
                }
                yield return null;
            }
            var r = R26BotRuntime.Active;
            if (r == null) { Finish(false, "no bot runtime"); yield break; }
            Note("end bots=" + maxBots + " shots=" + r.ShotsFired + " hitsOnPlayer=" + r.HitsOnPlayer + " hitsTaken=" + r.HitsTaken + " botDeaths=" + r.BotDeaths + " playerDamage=" + r.DamageToPlayer.ToString("F0") + " matchActive=" + loop.MatchActive);
            if (loud != "") Note("loud=" + loud + " running=" + Ashfall.Integration.Playable.Speed.LoudRules.Running + " " + r.LoudReport);
            bool blades = loud == "katanas"; int hits = 0; if (blades) { var m = System.Text.RegularExpressions.Regex.Match(r.LoudReport, "hits=(\\d+)"); if (m.Success) hits = int.Parse(m.Groups[1].Value); }
            bool pass = maxBots > 0 && (blades ? hits > 0 : r.ShotsFired > 0) && (r.HitsOnPlayer > 0 || r.BotDeaths > 0 || hits > 1);
            if (!pass) { Finish(false, "bots did not fight (bots " + maxBots + ", shots " + r.ShotsFired + ")"); yield break; }
            // 0.3.1: AUTO listens during the match. Kills push it up to a ceiling, deaths bring it back, and it never leaves its range.
            Ashfall.Integration.Playable.Speed.SpeedModifierBus.ResetMatch(); float skill0 = SpeedBotSkill.Now(.5f), level = SpeedBotSkill.Level; var here = loop.Rig.Head.transform.position;
            for (int k = 0; k < 6; k++) Ashfall.Integration.Playable.Speed.SpeedModifierBus.RaiseKillConfirmed("player", "bot1", here, false); float skill6 = SpeedBotSkill.Now(.5f);
            for (int k = 0; k < 20; k++) Ashfall.Integration.Playable.Speed.SpeedModifierBus.RaiseKillConfirmed("player", "bot1", here, false); float skill26 = SpeedBotSkill.Now(.5f);
            for (int k = 0; k < 9; k++) Ashfall.Integration.Playable.Speed.SpeedModifierBus.RaisePlayerDeath("player"); float skillDown = SpeedBotSkill.Now(.5f);
            Note("auto=" + SpeedBotSkill.Auto + " level " + level.ToString("0.000") + ": match start " + skill0.ToString("0.000") + ", after 6 kills " + skill6.ToString("0.000") + ", after 26 " + skill26.ToString("0.000") + ", then 9 deaths " + skillDown.ToString("0.000"));
            if (SpeedBotSkill.Auto && !(skill6 > skill0 + .1f && skill26 <= level + SpeedBotSkill.LeanIn + .001f && skill26 > skill6 && skillDown < skill0)) { Finish(false, "AUTO does not follow the match"); yield break; }
            Ashfall.Integration.Playable.Speed.SpeedModifierBus.ResetMatch();
            if (limit <= 0) { Finish(true, ""); yield break; }

            // Progression: the match runs to its results, which must pay XP and save the profile.
            until = Time.realtimeSinceStartup + limit + 60f;
            // THE LAST MINUTE on the way there: it must come on for a match of two minutes or more, and be over with the match.
            float rushAt = -1f; int rushShot = 0; float rushLook = 0f;
            while (Time.realtimeSinceStartup < until && loop.MatchActive)
            {
                if (SpeedRush.On && rushAt < 0f) { rushAt = Time.realtimeSinceStartup; rushLook = rushAt + .8f; Note("last minute at " + loop.MatchClock.ToString("0.0") + " s of " + limit); }
                if (rushAt >= 0f && rushShot < 3 && Time.realtimeSinceStartup >= rushLook) { Picture(loop, "rush-" + (rushShot * 6).ToString("00")); rushShot++; rushLook = Time.realtimeSinceStartup + (rushShot == 2 ? 50f : 6f); }
                yield return null;
            }
            if (limit >= 120 && loop.ActualMatchRules != null && rushAt < 0f) { Finish(false, "no last minute"); yield break; }
            if (loop.MatchActive) { Finish(false, "match did not reach its results"); yield break; }
            for (int i = 0; i < 10; i++) yield return null;
            var award = ProgressionRuntime.LastAward;
            if (award == null) { Finish(false, "no progression award at the results"); yield break; }
            foreach (var line in award.Lines) Note("award " + line);
            Note("award total=" + award.Total + " xp=" + award.XpBefore + "->" + award.XpAfter + " level=" + award.LevelBefore + "->" + award.LevelAfter + " opened=" + award.Opened.Count);
            string saved = Path.Combine(progressRoot, "progress", "profile.json");
            long savedXp = File.Exists(saved) ? ProgressionProfile.FromJson(File.ReadAllText(saved)).Xp : -1;
            Note("saved profile xp=" + savedXp + " at " + saved);
            bool finished = award.Lines.Exists(l => l.Label == "MATCH FINISHED" || l.Label == "WAVES FINISHED");
            bool ok = award.Total > 0 && finished && savedXp == award.XpAfter;
            Finish(ok, ok ? "" : "award wrong (total " + award.Total + ", finished " + finished + ", saved " + savedXp + ")");
        }
    }
}
#endif
