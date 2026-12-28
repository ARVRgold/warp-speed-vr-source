#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 FEEDBACK-b3 items 5-7 (HUD agent): the production playable loop, captured from the real head camera at Quest 3
    /// per-eye size (2064 x 2208, 96° vertical). Menu-city lobby with the START MATCH tab; warm-up with the slim band and
    /// the tab; the laser on the tab; a guest's WAITING FOR HOST; a full trigger hold on the tab starting a real local
    /// match; the in-match band; then the RIVET HIVE build box on the back of the right hand (infinite, after a real build
    /// with its zap, and at 7 charges), close up and from the eye.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020HudAgentCapture.Run -hudAgentOutput &lt;new dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V020HudAgentCapture
    {
        const string Key = "WarpSpeed.V020HudAgentCapture";
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        static IEnumerator work;
        static float deadline;
        static object waiting;
        static int lastFrame = -1;
        static readonly StringBuilder report = new StringBuilder();
        static int failures;
        static string output;
        static V020HudAgentCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            string dir = R23PlayableBuild.Argument("-hudAgentOutput");
            if (String.IsNullOrEmpty(dir) || Directory.Exists(dir)) { EditorApplication.Exit(2); return; }
            Directory.CreateDirectory(dir);
            R23PlayableBuild.Prepare();
            R23PlayableBuild.Xr().InitManagerOnStart = false;
            SessionState.SetString(Key, dir);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            if (SessionState.GetString(Key, "").Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
            { output = SessionState.GetString(Key, ""); deadline = Time.realtimeSinceStartup + 300; work = Capture(); EditorApplication.update += Pump; }
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; work = null;
                string dir = SessionState.GetString(Key, ""); SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true; AssetDatabase.SaveAssets();
                EditorApplication.Exit(File.Exists(Path.Combine(dir, "success.txt")) ? 0 : 2);
            }
        }

        static void Pump()
        {
            try
            {
                if (Time.realtimeSinceStartup > deadline) throw new Exception("300 second capture deadline");
                if (Time.frameCount == lastFrame) return;
                lastFrame = Time.frameCount;
                var delay = waiting as CustomYieldInstruction;
                if (delay != null && delay.keepWaiting) return;
                if (work != null)
                {
                    if (!work.MoveNext()) { work = null; Finish(); EditorApplication.isPlaying = false; }
                    else waiting = work.Current;
                }
            }
            catch (Exception e)
            {
                report.AppendLine("EXCEPTION " + e);
                Finish();
                File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString());
                Debug.LogException(e); work = null; EditorApplication.isPlaying = false;
            }
        }

        static void Finish()
        {
            File.WriteAllText(Path.Combine(output, "checks.txt"), report.ToString());
            if (failures == 0 && !File.Exists(Path.Combine(output, "error.txt")))
                File.WriteAllText(Path.Combine(output, "success.txt"), "PASS " + DateTime.Now.ToString("s"));
        }

        static void Need(bool ok, string what) { report.AppendLine((ok ? "ok   " : "FAIL ") + what); if (!ok) failures++; }
        static void Note(string what) { report.AppendLine("     " + what); }

        static R23PlayableLoop loop;

        static IEnumerator Capture()
        {
            while (loop == null || !loop.Ready)
            {
                loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
                if (loop != null && loop.Failure != null) throw new Exception(loop.Failure);
                yield return null;
            }
            var head = loop.Rig.Head;
            head.fieldOfView = 96f;
            loop.ManualSmoke = true; loop.ExternalProbePump = true;
            loop.Rig.enabled = false; loop.Gameplay.ExternalInputPump = true;
            loop.Calibration.SuppressPersistence = true;
            yield return new WaitForSecondsRealtime(2);
            var ui = loop.UI;
            Note("selected map " + ui.SelectedMapId + "; page " + ui.Page + "; lobby visible " + loop.Lobby.Visible);

            // 1. Menu-city lobby = main menu (v0.2.1 assignment 3): no HUD START MATCH tab and no hit target for it, for the
            // host and for a room guest (WAITING FOR HOST is a warm-up-only tab now).
            Frames(3); yield return null; yield return null;
            Shot("lobby-city");
            Need(ui.HudStartTab == null && ui.HudStartCaption == "", "main menu has no HUD START MATCH tab (caption '" + ui.HudStartCaption + "', page " + ui.Page + ")");
            Need(!HudStartTargeted(ui), "main menu has no HUD start hit target in the zine control list");
            ui.SetLanLobby(R24LanLobbyState.Connected, "Capture fixture", "UI CHECK", new[] { "HOST", "GUEST" }, "192.168.1.10");
            for (int i = 0; i < 4; i++) yield return null;
            Need(ui.HudStartTab == null && !HudStartTargeted(ui), "main menu guest has no WAITING FOR HOST tab (caption '" + ui.HudStartCaption + "')");
            ui.SetLanLobby(R24LanLobbyState.Offline, "", "", new string[0], "");
            for (int i = 0; i < 4; i++) yield return null;

            // 2. Warm-up on the map (production order: hide the lobby, then the gameplay page).
            loop.Lobby.Hide(); ui.SetPlaying(); ui.SetWarmupExploration(true);
            ui.UpdateHud(new R23HudSnapshot(100, 100, 30, 90, true, false, "UMP", shield: 60, stamina: 5, maxStamina: 6, buildCharges: 999));
            for (int i = 0; i < 6; i++) yield return null;
            Shot("warmup-host");
            Need(ui.HudBand != null && ui.HudBand.gameObject.activeInHierarchy && ui.HudBand.StatusLabel == "WARM-UP", "warm-up band shown (" + (ui.HudBand == null ? "none" : ui.HudBand.StatusLabel) + ")");
            Need(ui.HudStartCaption == "START MATCH", "warm-up shows START MATCH above the band (caption '" + ui.HudStartCaption + "')");
            var tab = ui.HudStartTab;
            Pitch("warm-up tab", tab != null ? tab.transform : null, R23VrUI.HudStartPitch);
            BandReport(ui);

            // 3. The right-hand laser on the tab (hover), then a guest's waiting state.
            Vector3 origin = head.transform.TransformPoint(new Vector3(.22f, -.32f, .22f));
            Vector3 aim = tab != null ? (tab.transform.position - origin).normalized : head.transform.forward;
            bool consumed = ui.UpdateLoadoutPointer(1, origin, aim, false, false, true);
            ui.RefreshPointerPresentation(1, origin, aim, true);
            Shot("warmup-laser");
            var beams = (LineRenderer[])typeof(R23VrUI).GetField("beams", Any).GetValue(ui);
            Need(consumed && beams[1].enabled, "laser reaches the tab on the gameplay page (consumed " + consumed + ", beam " + beams[1].enabled + ")");
            Need(tab != null && tab.State == ZineState.Hover, "tab hovered (" + (tab == null ? "none" : tab.State.ToString()) + ")");

            ui.SetLanLobby(R24LanLobbyState.Connected, "Capture fixture", "UI CHECK", new[] { "HOST", "GUEST" }, "192.168.1.10");
            for (int i = 0; i < 4; i++) yield return null;
            Shot("warmup-guest");
            Need(ui.HudStartCaption == R23VrUI.HudWaitingLabel && ui.HudStartTab != null && !ui.HudStartTab.Interactable, "guest sees a greyed WAITING FOR HOST (caption '" + ui.HudStartCaption + "')");
            ui.SetLanLobby(R24LanLobbyState.Offline, "", "", new string[0], "");
            for (int i = 0; i < 4; i++) yield return null;
            Need(ui.HudStartCaption == "START MATCH", "offline host gets START MATCH back");

            // 3b. v021 map LOG gap: the tactical map open in warm-up hides the tab and its hit target (it drew over the sheet's
            // legend), cancels a partial tear hold, and the tab comes back on close.
            {
                bool mapStarted = false; Action<Ashfall.Integration.Playable.Match.R24PlayableMatchRules> onStart = delegate { mapStarted = true; };
                ui.MatchStartRequested += onStart;
                var map = loop.TacticalMap; var savedEye = head.transform.rotation;
                tab = ui.HudStartTab;
                aim = tab != null ? (tab.transform.position - origin).normalized : aim;
                ui.UpdateLoadoutPointer(1, origin, aim, false, false, true); yield return null;
                float partialUntil = Time.realtimeSinceStartup + .25f;
                do { ui.UpdateLoadoutPointer(1, origin, aim, true, false, true); yield return null; }
                while (tab != null && tab.HoldProgress < .15f && Time.realtimeSinceStartup < partialUntil);
                float partial = tab != null ? tab.HoldProgress : -1f;
                Need(partial >= .1f && partial < 1f && tab.State == ZineState.Pressed && !mapStarted, "partial hold on the tab before the map opens (" + partial.ToString("0.000") + ", " + (tab == null ? "none" : tab.State.ToString()) + ")");
                map.Sample(true, true); ui.SyncHudStart();
                Need(map.Opened, "warm-up: support trigger opens the map (" + map.BoundMap + ")");
                Need(ui.HudStartTab == null && ui.HudStartCaption == "" && !HudStartTargeted(ui), "map open: no START MATCH tab and no hit target");
                Need(tab != null && tab.HoldProgress == 0f && tab.State != ZineState.Pressed, "map open: the partial hold is cancelled (" + (tab == null ? "none" : tab.HoldProgress.ToString("0.00") + " " + tab.State) + ")");
                float holdUntil = Time.realtimeSinceStartup + .6f; bool consumedOpen = false;
                while (Time.realtimeSinceStartup < holdUntil) { map.Sample(true, true); consumedOpen |= ui.UpdateLoadoutPointer(1, origin, aim, true, false, true) && ui.HudStartTab != null; yield return null; }
                map.Sample(true, true);
                Need(!mapStarted && !consumedOpen, "map open: holding the trigger where the tab was starts nothing (started " + mapStarted + ")");
                for (int i = 0; i < 3; i++) { map.Sample(true, true); yield return null; }
                map.Sample(true, true); map.Refresh();
                Shot("warmup-map-open");
                Need(ui.HudStartTab == null, "map open: tab still hidden after the capture frame");
                head.transform.rotation = Quaternion.LookRotation(map.Board.position - head.transform.position, Vector3.up);
                map.Sample(true, true); map.Refresh();
                Shot("warmup-map-open-look");
                ui.UpdateLoadoutPointer(1, origin, aim, false, false, true);
                head.transform.rotation = savedEye;
                map.Sample(false, true); ui.SyncHudStart();
                Need(!map.Opened, "warm-up: release closes the map");
                Need(ui.HudStartCaption == "START MATCH" && ui.HudStartTab != null && ui.HudStartTab.Interactable && HudStartTargeted(ui), "map closed: START MATCH and its hit target return in warm-up");
                Need(ui.HudStartTab != null && ui.HudStartTab.HoldProgress == 0f && !mapStarted, "map closed: no leftover hold or start");
                for (int i = 0; i < 4; i++) yield return null;
                Shot("warmup-map-closed");
                ui.MatchStartRequested -= onStart;
            }

            // 4. A full hold (0.35 s tear) on the tab starts a real local match.
            bool requested = false;
            ui.MatchStartRequested += delegate { requested = true; };
            tab = ui.HudStartTab;
            aim = tab != null ? (tab.transform.position - origin).normalized : aim;
            ui.UpdateLoadoutPointer(1, origin, aim, false, false, true); yield return null;
            float until = Time.realtimeSinceStartup + .8f;
            while (Time.realtimeSinceStartup < until && !requested) { ui.UpdateLoadoutPointer(1, origin, aim, true, false, true); yield return null; }
            ui.UpdateLoadoutPointer(1, origin, aim, false, false, true);
            Need(requested, "holding the trigger on the tab requests the match");
            ui.SetWarmupExploration(false);
            // Let the loop run the start (map, countdown, spawn) and drive the HUD for real.
            loop.ExternalProbePump = false; loop.ManualSmoke = false;
            until = Time.realtimeSinceStartup + 90f;
            while (Time.realtimeSinceStartup < until && !(loop.MatchActive && ui.Page == R23UiPage.Playing)) yield return null;
            Need(loop.MatchActive && ui.Page == R23UiPage.Playing, "local match running after the press (match " + loop.MatchActive + ", page " + ui.Page + ")");
            yield return new WaitForSecondsRealtime(3);
            Shot("match-hud");
            Need(ui.HudStartTab == null, "no START tab during the match");
            // v021: the map's close returns the tab in warm-up only.
            loop.TacticalMap.Sample(true, true); ui.SyncHudStart(); loop.TacticalMap.Sample(false, true); ui.SyncHudStart();
            Need(ui.HudStartTab == null && !HudStartTargeted(ui), "match: map open/close does not bring the START tab back");
            BandReport(ui);

            // 5. The RIVET HIVE on the back of the right hand.
            loop.ExternalProbePump = true; loop.ManualSmoke = true;
            var emitter = loop.Activities.GetComponent<V020BuildEmitter>();
            Need(emitter != null, "build emitter on the activities object");
            var eye = head.transform;
            Vector3 flat = Vector3.ProjectOnPlane(eye.forward, Vector3.up).normalized;
            if (flat.sqrMagnitude < .5f) flat = Vector3.forward;
            eye.rotation = Quaternion.LookRotation(flat, Vector3.up);
            Vector3 right = Vector3.Cross(Vector3.up, flat);
            // Back of the hand toward the eye, fingers up, 34 cm out.
            Quaternion look = Quaternion.LookRotation(Vector3.up, Vector3.Cross(Vector3.up, -flat));
            PoseHand(eye.position + flat * .34f + right * .06f - Vector3.up * .04f, look);
            yield return null; PoseHand(eye.position + flat * .34f + right * .06f - Vector3.up * .04f, look); yield return null;
            Need(emitter.Visible, "emitter visible on the build hand (hand " + emitter.Hand + ")");
            Need(emitter.Infinite && emitter.LitCells == V020BuildEmitter.Cells, "999 charges: infinite loop, all cells lit (" + emitter.LitCells + ")");
            Close(emitter, "hand-infinite");
            Shot("hand-infinite-eye");
            HandReport(emitter, eye);

            // A real build from the right hand: aim ahead and down, trigger down, release.
            int before = loop.Activities.Balance, panels = loop.Activities.PanelCount;
            PoseHand(eye.position + flat * .35f + right * .2f - Vector3.up * .3f, Quaternion.LookRotation((flat - Vector3.up * .25f).normalized, Vector3.up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
            yield return null;
            long tick = loop.Rig.LastFrame.Tick + 10;
            foreach (bool press in new[] { false, true, false })
                loop.Activities.TickConstruction(new InputFrame { Tick = ++tick, Tracked = true, TriggerRight = press }, true, true, false, false, 1);
            Note("build status: " + loop.Activities.BuildStatus);
            bool built = loop.Activities.PanelCount > panels;
            Need(built, "a real build placed (" + panels + " -> " + loop.Activities.PanelCount + " pieces, charges " + before + " -> " + loop.Activities.Balance + ")");
            Need(emitter.Pulsing, "the build event reached the emitter (pulse)");
            yield return new WaitForSecondsRealtime(.1f);
            Need(emitter.ZapVisible, "zap from the nozzle to the piece");
            Shot("build-burst-eye");
            yield return new WaitForSecondsRealtime(.5f);
            PoseHand(eye.position + flat * .34f + right * .06f - Vector3.up * .04f, look); yield return null;
            Close(emitter, "hand-after-build");
            Need(emitter.CountCaption == loop.Activities.Balance.ToString() || emitter.Infinite, "count label matches charges (" + emitter.CountCaption + " / " + loop.Activities.Balance + ")");

            // Seven charges left: seven cells and a 7.
            for (int guard = 0; guard < 400 && loop.Activities.Balance > 7; guard++) loop.Activities.WithdrawSupply(Mathf.Min(6, loop.Activities.Balance - 7));
            yield return null; yield return null;
            Need(emitter.LitCells == 7 && emitter.CountCaption == "7", "7 charges: 7 cells, label 7 (" + emitter.LitCells + ", '" + emitter.CountCaption + "')");
            Close(emitter, "hand-7");
            Shot("hand-7-eye");

            // v021 map: a second map's print on the sheet (River until the campaign cut in 0.3.0). Evidence only (notes, not gating checks).
            deadline += 150f;
            {
                const string river = "forge:spillway";
                var map = loop.TacticalMap; map.Close();
                loop.ExternalProbePump = false; loop.ManualSmoke = false;
                loop.ReturnToLobby(); loop.UI.OpenMaps();
                bool chosen = loop.UI.ChooseMap(river);
                float riverUntil = Time.realtimeSinceStartup + 120f;
                while (chosen && (!loop.Ready || loop.Map.MapId != river) && loop.Failure == null && Time.realtimeSinceStartup < riverUntil) yield return null;
                if (!chosen || !loop.Ready || loop.Map.MapId != river) Note("RIVER GAP: not loaded (chosen " + chosen + ", map " + loop.Map.MapId + ", failure " + loop.Failure + ")");
                else
                {
                    loop.StartPlaying(); loop.ExternalProbePump = true; loop.ManualSmoke = true;
                    for (int i = 0; i < 4; i++) yield return null;
                    for (int i = 0; i < 12 && !(map.Opened && map.HasPrint); i++) { map.Sample(true, true); yield return null; }
                    map.Sample(true, true);
                    Note("RIVER map open " + map.Opened + " bound " + map.BoundMap + " print " + map.HasPrint + " baked " + map.BakedPrint + " overview " + map.OverviewCaptureInfo);
                    if (map.Opened)
                    {
                        head.transform.rotation = Quaternion.LookRotation(map.Board.position - head.transform.position, Vector3.up);
                        map.Sample(true, true); map.Refresh();
                        Shot("river-map-open-look");
                    }
                    map.Sample(false, true);
                }
            }
        }

        static void Frames(int n) { }

        static void PoseHand(Vector3 position, Quaternion gripRotation)
        {
            // gripRotation is the corrected grip frame (z = bore/knuckles, y = thumb); the tracked pose is that times the inverse correction.
            loop.Rig.Right.SetPositionAndRotation(position, gripRotation * Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
            loop.Gameplay.TickInput(.016f, new R23HandsInputFrame { LeftTracked = true, RightTracked = true });
            var emitter = loop.Activities.GetComponent<V020BuildEmitter>();
            typeof(V020BuildEmitter).GetMethod("LateUpdate", Any).Invoke(emitter, null);
            Physics.SyncTransforms();
        }

        static void Shot(string name)
        {
            loop.UI.RefreshTextLayout();
            typeof(R23VrUI).GetMethod("LateUpdate", Any).Invoke(loop.UI, null);
            V020ZineGalleryCapture.Save(loop.Rig.Head, Path.Combine(output, name + ".png"));
            report.AppendLine("== " + name);
        }

        /// <summary>A narrow camera at the eye, aimed at the build box: what a turned hand shows, magnified for inspection.</summary>
        static void Close(V020BuildEmitter emitter, string name)
        {
            typeof(V020BuildEmitter).GetMethod("LateUpdate", Any).Invoke(emitter, null);
            var go = new GameObject("Hand close-up camera");
            var cam = go.AddComponent<Camera>();
            cam.CopyFrom(loop.Rig.Head);
            cam.fieldOfView = 16f; cam.nearClipPlane = .02f;
            var eye = loop.Rig.Head.transform.position;
            go.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(emitter.Device.position - eye, Vector3.up));
            V020ZineGalleryCapture.Save(cam, Path.Combine(output, name + ".png"), 1400, 1400);
            UnityEngine.Object.DestroyImmediate(go);
            report.AppendLine("== " + name + " (16° camera at the eye)");
        }

        /// <summary>Why a tab may not show: each renderer's state, material/queue and where it lands in the eye.</summary>
        static bool HudStartTargeted(R23VrUI ui)
        {
            foreach (var c in ui.ZineControls) if (c != null && c.transform.parent != null && c.transform.parent.name == "V020 HUD start match") return true;
            return false;
        }

        static void TabDiag(Component tab)
        {
            var cam = loop.Rig.Head;
            report.AppendLine("     camera mask " + cam.cullingMask + " near " + cam.nearClipPlane + " tab layer " + (tab != null ? tab.gameObject.layer : -1) + " lossyScale " + (tab != null ? tab.transform.lossyScale.ToString("F3") : "-"));
            if (tab == null) return;
            foreach (var r in tab.GetComponentsInChildren<Renderer>(true))
            {
                var m = r.sharedMaterial; var vp = cam.WorldToViewportPoint(r.bounds.center);
                report.AppendLine("     r " + r.name + " en " + r.enabled + " act " + r.gameObject.activeInHierarchy + " layer " + r.gameObject.layer + " mat " + (m != null ? m.name + "/" + m.renderQueue + "/" + m.shader.name : "null")
                    + " vp " + vp.ToString("F3") + " size " + r.bounds.size.ToString("F3"));
            }
        }

        static void Pitch(string what, Transform t, float want)
        {
            if (t == null) { Need(false, what + " missing"); return; }
            var head = loop.Rig.Head.transform;
            var dir = (t.position - head.position).normalized;
            float pitch = Mathf.Asin(Vector3.Dot(dir, head.up)) * Mathf.Rad2Deg;
            Need(Mathf.Abs(pitch - want) < 1.5f, what + " centre at " + pitch.ToString("F1") + "° (want " + want.ToString("F1") + "°, band top " + ZineTheme.HudBandTop + "°)");
        }

        /// <summary>Angular box of every drawn band renderer (slam, radio and prompt excluded): the numbers for the brief.</summary>
        static void BandReport(R23VrUI ui)
        {
            var band = ui.HudBand; if (band == null) return;
            var head = loop.Rig.Head.transform;
            float yMin = 999, yMax = -999, pMin = 999, pMax = -999;
            foreach (var r in band.Root.GetComponentsInChildren<Renderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                string path = r.transform.parent == null ? "" : r.transform.parent.name;
                if (r.GetComponentInParent<ZineTearTab>() != null) continue;
                bool skip = false; for (var p = r.transform; p != null && p != band.Root; p = p.parent) if (p.name == "Event slam" || p.name == "Radio" || p.name == "Objective prompt") skip = true;
                if (skip) continue;
                var tmp = r.GetComponent<TMPro.TMP_Text>(); if (tmp != null && string.IsNullOrEmpty(tmp.text)) continue;
                var b = r.bounds;
                for (int i = 0; i < 8; i++)
                {
                    var c = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                    var l = head.InverseTransformPoint(c);
                    float yaw = Mathf.Atan2(l.x, l.z) * Mathf.Rad2Deg, pitch = Mathf.Atan2(l.y, new Vector2(l.x, l.z).magnitude) * Mathf.Rad2Deg;
                    yMin = Mathf.Min(yMin, yaw); yMax = Mathf.Max(yMax, yaw); pMin = Mathf.Min(pMin, pitch); pMax = Mathf.Max(pMax, pitch);
                }
            }
            Note("band box: yaw " + yMin.ToString("F1") + "..." + yMax.ToString("F1") + "° (" + (yMax - yMin).ToString("F1") + "°), pitch " + pMin.ToString("F1") + "..." + pMax.ToString("F1") + "° (" + (pMax - pMin).ToString("F1") + "°), top edge " + pMax.ToString("F1") + "°");
        }

        static void HandReport(V020BuildEmitter emitter, Transform eye)
        {
            var d = emitter.Device;
            Note("emitter at " + (d.position - eye.position).magnitude.ToString("F3") + " m from the eye; face normal vs eye " + Vector3.Angle(d.up, eye.position - d.position).ToString("F0") + "°");
            var count = d.Find("Count") as Transform;
            if (count != null)
            {
                var t = count.GetComponent<TMPro.TextMeshPro>();
                if (t != null && t.text.Length > 0) { t.ForceMeshUpdate(); Note("count label cap " + ZineTheme.Angle(ZineText.CapMetres(t) * d.lossyScale.y, Vector3.Distance(eye.position, count.position)).ToString("F2") + "° at the eye"); }
            }
        }
    }
}
#endif
