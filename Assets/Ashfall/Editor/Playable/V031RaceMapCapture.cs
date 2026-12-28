#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Modules.Player;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Photographs the left-trigger sheet in the hand from the player's eye (Quest 3 pixels: 2064 x 2208, 96 degrees), in the real game.
    ///   -executeMethod Ashfall.Editor.Playable.V031RaceMapCapture.Run -raceMapOutput DIR [-raceMapOnly id,id] [-raceMapAt seconds]
    ///       every race track, a simulated pilot and the rivals in mid-race; "trial:id" is a lap run, "lounge:id" the waiting sheet
    ///   -executeMethod Ashfall.Editor.Playable.V031RaceMapCapture.Maps -raceMapOutput DIR [-raceMapOnly forge:hull,...]
    ///       every combat map's print with every kind of mark on it
    /// Writes NAME-eye.png (all the eye sees), NAME.png (the sheet cut out of it at full size) and report.txt.
    /// </summary>
    [InitializeOnLoad]
    public static class V031RaceMapCapture
    {
        const string Key = "Speed.V031RaceMapCapture"; const BindingFlags Any = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static R23PlayableLoop loop; static double deadline; static IEnumerator work; static string output; static readonly List<string> report = new List<string>();
        static V031RaceMapCapture() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run() { Begin("race"); }
        public static void Maps() { Begin("maps"); }
        static void Begin(string what)
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false;
            SessionState.SetString(Key, what); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "") == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) { deadline = EditorApplication.timeSinceStartup + 300; EditorApplication.update += Step; }
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
        static void Step()
        {
            if (loop == null) loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
            if (work == null && (loop == null || !loop.Ready && loop.Failure == null) && EditorApplication.timeSinceStartup < deadline) return;
            bool more = false;
            try
            {
                if (work == null)
                {
                    if (loop == null || !loop.Ready) throw new Exception("Boot failed " + loop?.Failure);
                    output = R23PlayableBuild.Argument("-raceMapOutput"); Directory.CreateDirectory(output); work = SessionState.GetString(Key, "") == "maps" ? Combat() : Races();
                }
                more = work.MoveNext(); if (!more) { SessionState.SetBool(Key + ".pass", true); Debug.Log("MAP CAPTURE PASS"); }
            }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output ?? ".", "error.txt"), e.ToString()); }
            if (more) return;
            if (output != null) File.WriteAllLines(Path.Combine(output, "report.txt"), report);
            EditorApplication.update -= Step; EditorApplication.isPlaying = false;
        }

        static IEnumerator Races()
        {
            string only = R23PlayableBuild.Argument("-raceMapOnly", ""); float clock = float.Parse(R23PlayableBuild.Argument("-raceMapAt", "31"), System.Globalization.CultureInfo.InvariantCulture);
            loop.Rig.Head.transform.localPosition = Vector3.up * 1.7f; loop.Gameplay.NotifyFocus(true); SkyjackTest.Toys(true); SkyjackTest.LoadCourses(); var ids = new List<string>();
            if (only != "") ids.AddRange(only.Split(',')); else { ids.AddRange(SkyjackTest.InstalledCourses()); ids.Add("trial:tape-deck"); ids.Add("lounge:static"); }
            foreach (var what in ids)
            {
                bool trial = what.StartsWith("trial:"), lounge = what.StartsWith("lounge:"); string id = what.Substring(what.IndexOf(':') + 1), name = what.Replace(':', '-'); SkyjackTest.FreshForm();
                if (lounge) { R24TacticalMap.LoungeCourse = () => id; try { Shoot(name); } finally { R24TacticalMap.LoungeCourse = null; } continue; }
                SkyjackTest.Start(loop, id, trial); double until = EditorApplication.timeSinceStartup + 90; while (loop.Heist == null && EditorApplication.timeSinceStartup < until) yield return null;
                var run = loop.Heist; if (run == null) throw new Exception(id + " did not load"); for (int k = 0; k < 12; k++) yield return null;
                SkyjackSmoke.MapPilot(loop, run, clock); SkyjackTest.PresentFor(loop.Rig.Head.transform.position);
                Shoot(name); report.Add(name + ": " + SkyjackTest.CourseSummary(run) + "; plate \"" + loop.TacticalMap.RacePlate + "\", faces " + loop.TacticalMap.RaceFaces + ", rivals " + run.RivalCount);
                if (loop.TacticalMap.RaceCourse != id) throw new Exception(id + ": the sheet shows " + loop.TacticalMap.BoundMap);
                if (!trial && loop.TacticalMap.RaceFaces != run.RivalCount) throw new Exception(id + ": " + loop.TacticalMap.RaceFaces + " faces for " + run.RivalCount + " rivals");
                loop.TacticalMap.Close(); loop.ReturnToLobby(); yield return null; yield return null;
            }
        }

        static IEnumerator Combat()
        {
            string only = R23PlayableBuild.Argument("-raceMapOnly", ""); var ids = only != "" ? only.Split(',') : Ashfall.Integration.Playable.World.R27ForgeCatalog.Ids;
            foreach (var id in ids)
            {
                V020MapPrints.Row row; if (!V020MapPrints.TryRead(id, out row)) { report.Add(id + ": no print"); continue; }
                loop.ReturnToLobby(); loop.UI.OpenMaps(); if (!loop.UI.ChooseMap(id)) throw new Exception("No map card " + id);
                double until = EditorApplication.timeSinceStartup + 120; while ((!loop.Ready || loop.Map.MapId != id) && loop.Failure == null && EditorApplication.timeSinceStartup < until) yield return null;
                if (!loop.Ready || loop.Map.MapId != id) throw new Exception(id + " did not load " + loop.Failure); for (int k = 0; k < 6; k++) yield return null;
                var r = row.Rect; Vector3 At(float u, float v) { return new Vector3(r.xMin + r.width * u, 0, r.yMax - r.height * v); }
                R24TacticalMap.TestMarks = new List<R24TacticalMap.TestMark>
                {
                    new R24TacticalMap.TestMark { Kind = R24TacticalMap.TestMark.Zone, At = At(.5f, .52f), Size = Mathf.Min(r.width, r.height) * .74f },
                    Mark(R24TacticalMap.TestMark.Crew, "MARA", At(.30f, .30f)), Mark(R24TacticalMap.TestMark.Crew, "JONES", At(.62f, .66f)), Mark(R24TacticalMap.TestMark.Down, "PIP", At(.42f, .80f)), Mark(R24TacticalMap.TestMark.High, "OZ", At(.72f, .40f)),
                    Mark(R24TacticalMap.TestMark.Foe, "", At(.40f, .46f)), Mark(R24TacticalMap.TestMark.Foe, "", At(.56f, .28f)), Mark(R24TacticalMap.TestMark.Foe, "", At(.24f, .62f)), Mark(R24TacticalMap.TestMark.Foe, "", At(.84f, .74f)), Mark(R24TacticalMap.TestMark.Foe, "", At(.14f, .16f)), Mark(R24TacticalMap.TestMark.Pin, "", At(.52f, .52f)), Mark(R24TacticalMap.TestMark.Me, "", At(.50f, .70f)),
                };
                try { Shoot(V020MapPrints.Slug(id)); if (!loop.TacticalMap.BakedPrint || loop.TacticalMap.BoundMap != id) throw new Exception(id + ": the sheet shows " + loop.TacticalMap.BoundMap); }
                finally { R24TacticalMap.TestMarks = null; }
                report.Add(id + ": crew " + loop.TacticalMap.CrewMarkers + " enemies " + loop.TacticalMap.EnemyMarkers + " labels " + loop.TacticalMap.LabelCount); loop.TacticalMap.Close(); yield return null;
            }
        }
        static R24TacticalMap.TestMark Mark(int kind, string name, Vector3 at) { return new R24TacticalMap.TestMark { Kind = kind, Name = name, At = at }; }

        // Hand 0.30 m ahead and 0.25 m below the eye, aiming a little up; the head turns to the sheet as it opens.
        static void Shoot(string name)
        {
            var map = loop.TacticalMap; var head = loop.Rig.Head.transform; var savedHead = head.rotation; map.Sample(false, true); map.Sample(true, true); if (!map.Opened) throw new Exception(name + ": the sheet did not open");
            var hand = (Transform)typeof(R24TacticalMap).GetMethod("SupportHand", Any).Invoke(map, null); var flat = Vector3.ProjectOnPlane(head.forward, Vector3.up).normalized; var side = Vector3.Cross(Vector3.up, flat); bool left = hand == loop.Rig.Left;
            hand.position = head.position + flat * .30f - Vector3.up * .25f + side * (left ? -.12f : .12f); hand.rotation = Quaternion.LookRotation(flat + Vector3.up * .2f, Vector3.up); typeof(R24TacticalMap).GetMethod("Anchor", Any).Invoke(map, null);
            map.Refresh(); double ms = 0; for (int i = 0; i < 60; i++) { map.Refresh(); if (i >= 10) ms += map.DrawMilliseconds; }
            int vertices = 0, draws = 0; foreach (var f in map.Board.GetComponentsInChildren<MeshFilter>()) { var r = f.GetComponent<Renderer>(); if (r != null && r.enabled && f.sharedMesh != null && f.sharedMesh.vertexCount > 0) { vertices += f.sharedMesh.vertexCount; draws++; } }
            report.Add(name + ": redraw " + (ms / 50).ToString("0.000") + " ms on this machine, ten times a second; " + vertices + " vertices in " + draws + " parts");
            var go = new GameObject("Eye"); var hidden = new List<Renderer>();
            try
            {
                var camera = go.AddComponent<Camera>(); camera.enabled = false; camera.GetUniversalAdditionalCameraData().allowXRRendering = false; camera.cullingMask = loop.Rig.Head.cullingMask | 1 << 5; camera.fieldOfView = 96; camera.nearClipPlane = .05f; camera.farClipPlane = 2000;
                camera.clearFlags = loop.Rig.Head.clearFlags; camera.backgroundColor = loop.Rig.Head.backgroundColor; go.transform.SetPositionAndRotation(head.position, Quaternion.LookRotation(map.Board.position - map.Board.up * .06f - head.position, Vector3.up));
                foreach (var r in UnityEngine.Object.FindObjectsByType<Renderer>()) if (r.enabled && !r.transform.IsChildOf(map.Board) && r.bounds.size.magnitude < 2.5f && (r.bounds.center - head.position).magnitude < 1.3f) { r.enabled = false; hidden.Add(r); }
                const int W = 2064, H = 2208; camera.aspect = W / (float)H; var target = RenderTexture.GetTemporary(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Default, 4); var active = RenderTexture.active; camera.targetTexture = target; camera.Render(); RenderTexture.active = target;
                float x0 = 1, x1 = 0, y0 = 1, y1 = 0; foreach (var r in map.Board.GetComponentsInChildren<Renderer>()) if (r.enabled) { var b = r.localBounds; for (int c = 0; c < 8; c++) { var v = camera.WorldToViewportPoint(r.transform.TransformPoint(b.center + Vector3.Scale(b.extents, new Vector3((c & 1) * 2 - 1, (c & 2) - 1, (c & 4) / 2 - 1)))); x0 = Mathf.Min(x0, v.x); x1 = Mathf.Max(x1, v.x); y0 = Mathf.Min(y0, v.y); y1 = Mathf.Max(y1, v.y); } }
                var all = new Texture2D(W, H, TextureFormat.RGB24, false); all.ReadPixels(new Rect(0, 0, W, H), 0, 0); all.Apply(); File.WriteAllBytes(Path.Combine(output, name + "-eye.png"), all.EncodeToPNG());
                int px = Mathf.Clamp((int)(x0 * W) - 24, 0, W - 2), py = Mathf.Clamp((int)(y0 * H) - 24, 0, H - 2), pw = Mathf.Clamp((int)((x1 - x0) * W) + 48, 2, W - px), ph = Mathf.Clamp((int)((y1 - y0) * H) + 48, 2, H - py);
                var cut = new Texture2D(pw, ph, TextureFormat.RGB24, false); cut.SetPixels(all.GetPixels(px, py, pw, ph)); cut.Apply(); File.WriteAllBytes(Path.Combine(output, name + ".png"), cut.EncodeToPNG());
                RenderTexture.active = active; camera.targetTexture = null; RenderTexture.ReleaseTemporary(target); UnityEngine.Object.Destroy(all); UnityEngine.Object.Destroy(cut);
            }
            finally { foreach (var r in hidden) if (r != null) r.enabled = true; UnityEngine.Object.Destroy(go); head.rotation = savedHead; }
        }
    }

    public static partial class SkyjackSmoke
    {
        /// <summary>Flies the average pilot until this race time and leaves the race where it is.</summary>
        internal static void MapPilot(R23PlayableLoop owner, SkyjackRun run, float seconds) { loop = owner; BindRig(); Fly(run, seconds, 38, false, new List<string>(), null); }
    }
}
#endif
