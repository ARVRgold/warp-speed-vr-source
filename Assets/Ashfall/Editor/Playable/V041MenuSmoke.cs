#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Gallery;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Modules.Player;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.4.1: the real game with XR off. A gun you have won hangs in the street, is grabbed, shoots the targets and goes into the kit;
    /// the rack changes the gun in the hand in the middle of a match. Pictures on the way.
    ///   tools/unity.sh -force-glcore -buildTarget Android -executeMethod Ashfall.Editor.Playable.V041MenuSmoke.Run -v041Out DIR [-v041Gun akm]
    /// </summary>
    [InitializeOnLoad]
    public static class V041MenuSmoke
    {
        const string Key = "Speed.V041MenuSmoke"; const BindingFlags Hidden = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static readonly Stack<IEnumerator> running = new Stack<IEnumerator>(); static readonly StringBuilder log = new StringBuilder(); static int failed, passed, frame = -1; static R23PlayableLoop loop;
        static V041MenuSmoke() { EditorApplication.playModeStateChanged += Changed; }
        static string Arg(string name, string fallback) { string v = R23PlayableBuild.Argument(name); return string.IsNullOrEmpty(v) ? fallback : v; }
        public static void Run()
        {
            string output = Arg("-v041Out", ""); if (output == "") throw new Exception("-v041Out DIR"); Directory.CreateDirectory(output);
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false; SessionState.SetString(Key, output); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { running.Clear(); running.Push(Exercise()); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode) { EditorApplication.update -= Pump; SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
        static void Pump()
        {
            if (running.Count == 0 || Time.frameCount == frame) return; frame = Time.frameCount;
            try { var top = running.Peek(); if (!top.MoveNext()) { if (running.Count > 0) running.Pop(); return; } if (top.Current is IEnumerator inner) running.Push(inner); }
            catch (Exception e) { Debug.LogException(e); Finish("exception: " + e.Message); }
        }
        static void Note(string line) { log.AppendLine(line); Debug.Log("V041 MENU " + line); }
        static void Check(string what, bool ok, string detail = "") { if (ok) passed++; else failed++; Note((ok ? "ok   " : "FAIL ") + what + (detail == "" ? "" : "  " + detail)); }
        static void Finish(string why)
        {
            bool pass = failed == 0 && why == null; Note((pass ? "PASS " : "FAIL ") + passed + " checks, " + failed + " failed" + (why == null ? "" : ", " + why));
            File.WriteAllText(Path.Combine(SessionState.GetString(Key, "."), "result.txt"), log.ToString()); SessionState.SetBool(Key + ".pass", pass); running.Clear(); EditorApplication.isPlaying = false;
        }
        static IEnumerator Real(float seconds) { float t = Time.realtimeSinceStartup + seconds; while (Time.realtimeSinceStartup < t) yield return null; }
        static void Picture(string name, Vector3 eye, Quaternion look, float fov = 84f)
        {
            var camera = new GameObject("Menu photo").AddComponent<Camera>(); camera.CopyFrom(loop.Rig.Head); camera.stereoTargetEye = StereoTargetEyeMask.None; camera.transform.SetPositionAndRotation(eye, look); camera.fieldOfView = fov; camera.nearClipPlane = .05f;
            var rt = RenderTexture.GetTemporary(1500, 1000, 24, RenderTextureFormat.ARGB32); var prev = RenderTexture.active; Texture2D pixels = null;
            foreach (var skin in UnityEngine.Object.FindObjectsByType<Ashfall.Integration.Playable.Appearance.R23PlayerAppearance>()) skin.SendMessage("RefreshTrackedArmsBeforeRender", SendMessageOptions.DontRequireReceiver);
            try { camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt; pixels = new Texture2D(1500, 1000, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, 1500, 1000), 0, 0); pixels.Apply(); File.WriteAllBytes(Path.Combine(SessionState.GetString(Key, "."), name + ".jpg"), pixels.EncodeToJPG(88)); }
            finally { RenderTexture.active = prev; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt); if (pixels != null) UnityEngine.Object.Destroy(pixels); UnityEngine.Object.Destroy(camera.gameObject); }
        }
        static void Front(string name, float turn = 0f) { var h = loop.Rig.Head.transform; Picture(name, h.position, Quaternion.Euler(0f, turn, 0f) * h.rotation); }
        static object Read(object from, string field) { for (var t = from.GetType(); t != null; t = t.BaseType) { var f = t.GetField(field, Hidden); if (f != null) return f.GetValue(from); } throw new MissingFieldException(field); }
        static ZineControl Control(string caption) { foreach (var c in loop.UI.ZineControls) if (c != null && c.State != ZineState.Disabled && (c.name == caption || c.name.EndsWith(" " + caption, StringComparison.Ordinal))) return c; return null; }
        static bool Says(string text) { foreach (var t in loop.UI.GetComponentsInChildren<TMPro.TextMeshPro>(false)) if (t.text == text) return true; return false; }
        static IEnumerator Press(string caption)
        {
            var c = Control(caption); Check("there is " + caption, c != null); if (c == null) { var all = new StringBuilder(); foreach (var x in loop.UI.ZineControls) if (x != null) all.Append(x.name).Append(" | "); Note("     controls: " + all); yield break; }
            var e = c.GetType(); MethodInfo m = null; for (var t = e; t != null && m == null; t = t.BaseType) m = t.GetMethod("Activate", Hidden | BindingFlags.DeclaredOnly, null, Type.EmptyTypes, null);
            if (m != null) m.Invoke(c, null); else { FieldInfo f = null; for (var t = e; t != null && f == null; t = t.BaseType) f = t.GetField("Activated", Hidden | BindingFlags.DeclaredOnly); ((Action)f.GetValue(c))(); }
            yield return Real(.5f);
        }
        static void Hands(float grip, float trigger) { var l = new HandSample { Tracked = true }; var r = new HandSample { Tracked = true, Grip = grip, Trigger = trigger }; loop.Rig.SmokeTrackedHands(l, r); loop.StepItemInput(.02f, l, r, true, true, false, true); }
        static void Aim(Vector3 at, Vector3 to) { var hand = loop.Rig.Right; hand.SetPositionAndRotation(at, Quaternion.LookRotation(to - at) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation)); Physics.SyncTransforms(); }

        static IEnumerator Exercise()
        {
            log.Length = 0; failed = passed = 0; loop = null; string root = Path.Combine(SessionState.GetString(Key, "."), "progress-root"), gun = Arg("-v041Gun", "akm");
            if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset(); ProgressionRuntime.Service.UnlockAll = true;
            float until = Time.realtimeSinceStartup + 180f; while (Time.realtimeSinceStartup < until) { loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop != null && (loop.Ready || loop.Failure != null)) break; yield return null; }
            if (loop == null || !loop.Ready) { Finish("boot: " + (loop == null ? "no loop" : loop.Failure)); yield break; }
            string primary = SpeedStartingLoadout.Primary; bool enabled = SpeedStartingLoadout.Enabled; SpeedStartingLoadout.Enabled = true; SpeedStartingLoadout.SetPrimary("mk18"); var ui = loop.UI;
            yield return Real(2f); Front("home"); yield return NewGun(gun); yield return Swap(); SpeedStartingLoadout.SetPrimary(primary); SpeedStartingLoadout.Enabled = enabled; Finish(null);
        }

        static IEnumerator NewGun(string gun)
        {
            var ui = loop.UI; ui.ShowNewGunPage(gun); float until = Time.realtimeSinceStartup + 40f; while (Time.realtimeSinceStartup < until && !loop.Gallery.IsWeaponReady(gun)) yield return null;
            Check("the gun is loaded", loop.Gallery.IsWeaponReady(gun), loop.Gallery.WeaponFailure(gun) ?? ""); yield return Real(1.2f);
            Check("it floats", loop.Gallery.Floating && loop.Gallery.Active && loop.Gallery.ViewedWeaponId == gun, loop.Gallery.ViewedWeaponId ?? "none"); Check("three targets", NewGunTargets.Shown != null && NewGunTargets.Shown.Count == 3);
            Front("newgun-front"); var h = loop.Rig.Head.transform; Front("newgun-left", -48f); Vector3 dock = (Vector3)Read(loop.Gallery, "dockPosition"); Picture("newgun-close", Vector3.Lerp(h.position, dock, .25f), Quaternion.LookRotation(dock - h.position), 50f);
            Note("     gun at " + dock.ToString("F2") + ", head " + h.position.ToString("F2") + ", " + Vector3.Distance(dock, h.position).ToString("0.00") + " m away");
            if (NewGunTargets.Shown == null) yield break;
            // Reach out, take it, and shoot every target. The game does not read the (absent) controllers meanwhile.
            loop.ManualSmoke = true;
            dock = (Vector3)Read(loop.Gallery, "dockPosition"); Aim(dock, dock + h.forward); for (int i = 0; i < 4; i++) { Hands(0f, 0f); yield return null; } dock = (Vector3)Read(loop.Gallery, "dockPosition"); Aim(dock, dock + h.forward); Hands(0f, 0f); for (int i = 0; i < 9; i++) Hands(1f, 0f);
            Check("a grip takes it", loop.Gallery.HoldingHand == 1, "hand " + loop.Gallery.HoldingHand); Vector3 stand = h.position + h.right * .18f - Vector3.up * .28f + h.forward * .35f;
            loop.Gallery.Fired += (from, to) => Note("     shot " + from.ToString("F2") + " to " + to.ToString("F2"));
            for (int t = 0; t < 3; t++)
            {
                int before = NewGunTargets.Shown.Hits; for (int i = 0; i < 200 && NewGunTargets.Shown.Hits == before; i++) { Aim(stand, NewGunTargets.Shown.Middle(t)); Hands(1f, i % 50 == 40 ? 1f : 0f); /* one pull, then wait until the kick is gone */ if (NewGunTargets.Shown.Hits > before && t == 0) { yield return null; yield return null; Vector3 m = NewGunTargets.Shown.Middle(t); Picture("newgun-hit", h.position, Quaternion.LookRotation(m - h.position), 60f); } yield return null; }
                Check("target " + (t + 1) + " is hit", NewGunTargets.Shown.Hits > before, "shots " + loop.Gallery.ViewState.PreviewShots + ", hits " + NewGunTargets.Shown.Hits);
                Aim(stand, NewGunTargets.Shown.Middle(t)); Hands(1f, 0f); if (t == 1) Picture("newgun-held", h.position, Quaternion.LookRotation(NewGunTargets.Shown.Middle(1) - h.position), 84f);
            }
            for (int i = 0; i < 4; i++) { Hands(0f, 0f); yield return null; } loop.ManualSmoke = false; yield return Real(.6f); Check("let go, and it floats again", loop.Gallery.HoldingHand < 0 && loop.Gallery.Floating);
            yield return Press("PUT IT IN MY KIT"); Check("it is in the kit", SpeedStartingLoadout.Primary == gun, SpeedStartingLoadout.Primary); Check("the button is gone, a stamp is there", Control("PUT IT IN MY KIT") == null && Says("IN YOUR KIT")); Front("newgun-kit");
            yield return Press("DONE"); Check("the wall is back, nothing left in the street", !loop.Gallery.Floating && NewGunTargets.Shown == null); Front("home-after");
            yield return Press("RACK"); Check("SWAP GUN on the wall opens the rack", loop.UI.RackOpen); Front("rack-home"); loop.UI.RackTake("ump", 0); yield return Real(.5f); Front("rack-home-taken"); Check("one tap changes the kit", SpeedStartingLoadout.Primary == "ump");
            yield return Press("BACK");
        }

        static IEnumerator Swap()
        {
            var rules = R24PlayableMatchRules.ForPreset("team_respawn", "forge:backstage"); typeof(R23PlayableLoop).GetMethod("RequestLocalMatch", Hidden).Invoke(loop, new object[] { rules }); float until = Time.realtimeSinceStartup + 150f;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && loop.Ready)) { if (loop.Failure != null) break; yield return null; } Check("a match starts", loop.MatchActive, loop.Failure ?? ""); if (!loop.MatchActive) yield break;
            loop.StartPlaying(); yield return Real(3f); Check("it starts with the gun of the rack", loop.Gameplay.ActiveWeaponId == "ump", loop.Gameplay.ActiveWeaponId ?? "none"); Front("match-start");
            loop.UI.ToggleMenu(); yield return Real(.6f); Front("pause"); yield return Press("RACK"); Check("the rack is open", loop.UI.RackOpen); Front("pause-rack"); loop.UI.RackTake("akm", 0); yield return Real(.5f); Front("pause-rack-taken");
            Check("the new gun is in the hand at once", loop.Gameplay.ActiveWeaponId == "akm", loop.Gameplay.ActiveWeaponId ?? "none"); Check("a stamp says so", Says("IN YOUR HANDS")); yield return Press("RESUME"); yield return Real(.6f); Front("match-swapped");
            Check("still in the hand after RESUME", loop.Gameplay.ActiveWeaponId == "akm" && !loop.UI.RackOpen, loop.Gameplay.ActiveWeaponId ?? "none"); loop.ReturnToLobby(); yield return Real(2f);
        }
    }
}
#endif
