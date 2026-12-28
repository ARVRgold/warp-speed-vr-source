#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEngine;
using Ashfall.Modules.Player;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Consumables;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 FEEDBACK-b3 item 15 (ASSETS agent): the replaced items in the production playable loop, from the real head
    /// camera (Quest 3 per-eye size, 96°) and from narrow cameras at the eye for 1:1 inspection. World rows of every
    /// consumable and supply at about 1.3 m and 2 m and a second row at 6 m; then STITCH ROLL, NERVE JAR and WAR PAINT
    /// picked up for real (left grip) and held in front of the eye, the roll's first tape strip half ripped and ripped by
    /// the real peel gesture (right grip at the top, pulled down), and a jar twisted open. Writes PNGs + report.txt.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020ItemCapture.Run -itemOutput &lt;new dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V020ItemCapture
    {
        const string Key = "WarpSpeed.V020ItemCapture";
        static IEnumerator work;
        static float deadline;
        static object waiting;
        static int lastFrame = -1;
        static readonly StringBuilder report = new StringBuilder();
        static int failures;
        static string output;
        static R23PlayableLoop loop;
        static Vector3 fwd, right;
        static V020ItemCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            string dir = R23PlayableBuild.Argument("-itemOutput");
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
                failures++; report.AppendLine("EXCEPTION " + e);
                Debug.LogError("V020 ITEM CAPTURE " + e);
                work = null; Finish(); EditorApplication.isPlaying = false;
            }
        }

        static void Finish()
        {
            report.Insert(0, (failures == 0 ? "PASS" : "FAIL " + failures) + "\n");
            File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            if (failures == 0) File.WriteAllText(Path.Combine(output, "success.txt"), "ok");
        }

        static void Note(string s) { report.AppendLine(s); Debug.Log("V020 ITEM CAPTURE " + s); }
        static void Need(bool ok, string what) { if (!ok) failures++; Note((ok ? "ok   " : "FAIL ") + what); }

        static readonly string[] Cons = { "banana", "soda", "shaker" };
        static readonly string[] Ammo = { "pistol", "smg", "rifle", "shells", "sniper" };
        static float Drop(string kind) { return kind == "banana" ? .111f : kind == "soda" ? .063f : kind == "shaker" ? .101f : kind == "backpack" ? .161f : kind == "builds" ? .078f : .076f; }

        static IEnumerator Capture()
        {
            float until = Time.realtimeSinceStartup + 120;
            while (loop == null || !loop.Ready || !loop.Consumables.Ready || loop.Supplies == null || !loop.Supplies.Ready)
            {
                loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
                if (loop != null && loop.Failure != null) throw new Exception(loop.Failure);
                if (loop != null && loop.Consumables != null && loop.Consumables.Failure != null) throw new Exception("consumables: " + loop.Consumables.Failure);
                if (loop != null && loop.Supplies != null && loop.Supplies.Failure != null) throw new Exception("supplies: " + loop.Supplies.Failure);
                if (Time.realtimeSinceStartup > until) throw new Exception("loop/consumables/supplies not ready in 120 s");
                yield return null;
            }
            Need(true, "fine items loaded: consumables + supplies ready (V020FineItems reader accepted every meshbin)");
            loop.ManualSmoke = true; loop.ExternalProbePump = true; loop.Rig.enabled = false; loop.Calibration.SuppressPersistence = true; loop.Gameplay.ExternalInputPump = true;
            loop.StartPlaying(); loop.Rig.GameplayBlocked = false; loop.Gameplay.NotifyFocus(true); loop.Gameplay.SetGameplayPaused(false);
            yield return new WaitForSecondsRealtime(2);
            var head = loop.Rig.Head; head.fieldOfView = 96f;
            var eye = head.transform.position;
            fwd = Vector3.ProjectOnPlane(head.transform.forward, Vector3.up).normalized; if (fwd.sqrMagnitude < .5f) fwd = Vector3.forward;
            right = Vector3.Cross(Vector3.up, fwd);
            head.transform.rotation = Quaternion.LookRotation(fwd, Vector3.up) * Quaternion.Euler(24, 0, 0);
            Note("map " + loop.Map.MapId + "; eye " + eye);

            // ---- world rows: near (1.3 m) consumables + ammo tins, middle (2 m) scrap bundle + stash pack, far (6 m) one of each kind
            float floorNear = Floor(eye + fwd * 1.3f, eye.y - 1.6f), floorMid = Floor(eye + fwd * 2.0f, eye.y - 1.6f), floorFar = Floor(eye + fwd * 6f, eye.y - 1.6f);
            var rot = Quaternion.LookRotation(fwd, Vector3.up);   // the item's -z (stencil / pocket face) toward the viewer
            int k = 0;
            foreach (var kind in Cons) Need(loop.Consumables.Spawn("v020cap/" + kind, kind, Ground(eye, 1.3f, -1.05f + .3f * k++, floorNear, Drop(kind))), "spawn " + kind);
            foreach (var fam in Ammo) Need(loop.Supplies.Spawn("v020cap/" + fam, fam, Ground(eye, 1.3f, -1.05f + .3f * k++, floorNear, Drop(fam)), rot), "spawn " + fam);
            Need(loop.Supplies.Spawn("v020cap/builds", "builds", Ground(eye, 2.0f, -.45f, floorMid, Drop("builds")), rot), "spawn builds");
            Need(loop.Supplies.Spawn("v020cap/backpack", "backpack", Ground(eye, 2.0f, .45f, floorMid, Drop("backpack")), rot), "spawn backpack");
            string[] far = { "banana", "soda", "shaker", "rifle", "smg", "builds", "backpack" };
            k = 0;
            foreach (var kind in far)
            {
                var p = Ground(eye, 6f, -1.2f + .4f * k++, floorFar, Drop(kind));
                bool ok = Array.IndexOf(Cons, kind) >= 0 ? loop.Consumables.Spawn("v020cap/far-" + kind, kind, p) : loop.Supplies.Spawn("v020cap/far-" + kind, kind, p, rot);
                Need(ok, "spawn far " + kind);
            }
            for (int i = 0; i < 6; i++) yield return null;
            loop.Supplies.SetWorldVisible(true);
            yield return null;
            Shot(head, "world-eye", 0, 0);
            Close(Ground(eye, 1.3f, 0, floorNear, .06f), "world-near-close", 44f, 2400, 1400);
            Close(Ground(eye, 2.0f, 0, floorMid, .1f), "world-mid-close", 26f, 2000, 1200);
            Close(Ground(eye, 6f, 0, floorFar, .1f), "world-far-6m-quest", 16f * 1.0f, 400, 400);   // 16° over 400 px = 25 px/deg, Quest 3 centre
            Close(Ground(eye, 6f, 0, floorFar, .1f), "world-far-6m-zoom", 10f, 1600, 1600);

            // ---- held: real pickups through the root input path (only the dominant hand claims world items), held at the eye
            loop.Gameplay.HolsterCurrent();
            loop.Rig.SmokeTrackedHands(new HandSample { Tracked = true }, new HandSample { Tracked = true });
            var carried = loop.Gameplay.OwnedWeaponActionIds;
            if (carried.Length > 0) Note("freed a slot: dropped " + carried[carried.Length - 1] + " " + loop.Gameplay.DropOwned(carried[carried.Length - 1], eye + fwd * 4 - Vector3.up * 1.2f, Quaternion.identity));
            typeof(R23PlayableLoop).GetMethod("RefreshSlotBudget", BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public).Invoke(loop, null);
            int primary = loop.Gameplay.PrimaryHand, support = 1 - primary;
            Vector3 side = primary == 1 ? right : -right;
            Note("dominant hand " + (primary == 1 ? "right" : "left") + ", consumables preferred " + loop.Consumables.PreferredHand);
            foreach (var kind in Cons)
            {
                string id = "v020cap/held-" + kind;
                Pose(primary, eye + fwd * .45f - Vector3.up * .3f + side * .1f, fwd);
                Pose(support, eye - Vector3.up * .6f - side * .3f, fwd);
                var mainHand = primary == 0 ? loop.Rig.Left : loop.Rig.Right;
                Need(loop.Consumables.Spawn(id, kind, mainHand.position), "spawn held " + kind);
                yield return null;
                Grip(primary, 0); Grip(primary, 1);
                Need(loop.Consumables.HeldId == id, "picked up " + kind + " (held " + loop.Consumables.HeldId + ", hand " + loop.Consumables.HeldHand + ", status " + loop.Consumables.Status + ")");
                if (loop.Consumables.HeldId != id) { loop.Consumables.Drop(id); continue; }
                Grip(primary, 0);
                Pose(primary, eye + fwd * .34f - Vector3.up * .14f + side * .05f, (fwd - side * .25f).normalized);
                for (int i = 0; i < 4; i++) { Grip(primary, 0); yield return null; }
                var view = GameObject.Find(id);
                Need(view != null, "held view " + kind);
                if (view == null) continue;
                Shot(head, "held-" + kind + "-eye", 0, 0);
                Close(view.transform.position, "held-" + kind + "-close", 30f, 1400, 1400);
                if (kind == "banana")
                {
                    // the real rip: support grip at the roll's top (cap point = item up x .10), then pulled down along the roll
                    var top = view.transform.TransformPoint(Vector3.up * .10f);
                    Pose(support, top, fwd); Grip(support, 0); Grip(support, 1);
                    Note("after support grip at top: phase " + loop.Consumables.Phase + ", peels " + loop.Consumables.PeelCount + ", status " + loop.Consumables.Status);
                    for (int s = 1; s <= 5; s++) { Pose(support, top - view.transform.up * (.01f * s), fwd); Grip(support, 1); yield return null; }
                    Shot(head, "held-banana-rip-half-eye", 0, 0);
                    Close(view.transform.position, "held-banana-rip-half-close", 30f, 1400, 1400);
                    for (int s = 6; s <= 13; s++) { Pose(support, top - view.transform.up * (.01f * s), fwd); Grip(support, 1); yield return null; }
                    Need(loop.Consumables.PeelCount >= 1, "first tape strip ripped by the real gesture (peels " + loop.Consumables.PeelCount + ")");
                    Grip(support, 0); Pose(support, eye - Vector3.up * .6f - side * .3f, fwd);
                    for (int i = 0; i < 3; i++) { Grip(support, 0); yield return null; }
                    Shot(head, "held-banana-rip-one-eye", 0, 0);
                    Close(view.transform.position, "held-banana-rip-one-close", 30f, 1400, 1400);
                }
                if (kind == "soda")
                {
                    var top = view.transform.TransformPoint(Vector3.up * .10f);
                    Pose(support, top, fwd); Grip(support, 0); Grip(support, 1); yield return null;
                    Note("after twist: phase " + loop.Consumables.Phase + ", status " + loop.Consumables.Status);
                    Grip(support, 0); Pose(support, eye - Vector3.up * .6f - side * .3f, fwd);
                    for (int i = 0; i < 3; i++) { Grip(support, 0); yield return null; }
                    Shot(head, "held-soda-open-eye", 0, 0);
                    Close(view.transform.position, "held-soda-open-close", 30f, 1400, 1400);
                }
                bool dropped = loop.Consumables.Drop(id);
                if (!dropped) dropped = loop.Consumables.Drop(id, Ground(eye, 1.0f, .3f, floorNear, Drop(kind)), Quaternion.identity);
                Need(dropped, "dropped " + kind + " (" + loop.Consumables.Status + ")");
                Grip(primary, 0); yield return null;
            }

            // ---- build pieces: a real wall placed by the right trigger press/release (construction path), with its scrap frame
            var a = loop.Activities;
            loop.Gameplay.HolsterCurrent();
            a.ConfigureMatchConstruction(true, true);
            long tick = 5000;
            int before = a.PanelCount;
            Pose(1, eye - Vector3.up * .5f + fwd * .3f + right * .25f, fwd);
            a.TickConstruction(new Ashfall.Core.InputFrame { Tick = ++tick, Tracked = true }, true, true, false, false);
            a.TickConstruction(new Ashfall.Core.InputFrame { Tick = ++tick, Tracked = true, TriggerRight = true }, true, true, false, false);
            a.TickConstruction(new Ashfall.Core.InputFrame { Tick = ++tick, Tracked = true }, true, true, false, false);
            for (int i = 0; i < 4; i++) yield return null;
            Note("build: panels " + before + " -> " + a.PanelCount + " (" + a.BuildStatus + ")");
            if (a.PanelCount > before)
            {
                int frames = 0;
                foreach (var t in UnityEngine.Object.FindObjectsByType<Transform>(FindObjectsInactive.Exclude)) if (t.name == "V020 scrap frame") frames++;
                Need(frames > 0, "scrap frames under placed panels: " + frames);
                var placed = a.PanelSnapshot[a.PanelCount - 1].Shape.Center;
                var c = new Vector3(placed.X, placed.Y, placed.Z);
                Pose(1, eye - Vector3.up * .6f + right * .3f, fwd);
                head.transform.rotation = Quaternion.LookRotation(c - head.transform.position, Vector3.up);
                yield return null;
                Shot(head, "build-wall-eye", 0, 0);
                Close(c, "build-wall-close", 60f, 1600, 1600);
                var corner = c + Vector3.up * 1.2f + right * 1.2f;
                Close(corner, "build-wall-corner-1to1", 20f, 1400, 1400);
            }
            else Note("build: no panel placed; frame not captured (see BuildStatus)");
        }

        static float Floor(Vector3 at, float fallback)
        {
            RaycastHit hit;
            return Physics.Raycast(at + Vector3.up * 1.0f, Vector3.down, out hit, 4f, (1 << 0) | (1 << 8), QueryTriggerInteraction.Ignore) ? hit.point.y : fallback;
        }

        static Vector3 Ground(Vector3 eye, float ahead, float across, float floor, float lift)
        {
            var p = eye + fwd * ahead + right * across; p.y = floor + lift; return p;
        }

        static void Pose(int hand, Vector3 point, Vector3 direction)
        {
            var t = hand == 0 ? loop.Rig.Left : loop.Rig.Right;
            t.SetPositionAndRotation(point, Quaternion.LookRotation(direction, Vector3.up) * Quaternion.Inverse(R23TrackedGripPose.LocalRotation));
            Physics.SyncTransforms();
        }

        /// <summary>One root item-input frame (tracked hands -> grip objectives -> item input), as R24HandWorldSmoke does.</summary>
        static void Grip(int hand, float grip)
        {
            var l = new HandSample { Tracked = true, Grip = hand == 0 ? grip : 0 }; var r = new HandSample { Tracked = true, Grip = hand == 1 ? grip : 0 };
            loop.Rig.SmokeTrackedHands(l, r); loop.PrepareObjectiveGrips(l, r, true, true, true); loop.StepItemInput(.02f, l, r, true, false);
        }

        static void Supply(float left, float rightGrip)
        {
            loop.Consumables.SetOtherSlotsUsed(loop.Gameplay.OwnedWeaponIds.Length);
            loop.Consumables.Sample(new R23ConsumableSample { DeltaSeconds = .02f, Enabled = true, LeftReady = true, RightReady = true, LeftFree = !loop.Gameplay.LeftHandOccupied, RightFree = !loop.Gameplay.RightHandOccupied, LeftGrip = left, RightGrip = rightGrip });
        }

        static void Shot(Camera head, string name, int w, int h)
        {
            if (w > 0) V020ZineGalleryCapture.Save(head, Path.Combine(output, name + ".png"), w, h);
            else V020ZineGalleryCapture.Save(head, Path.Combine(output, name + ".png"));
            report.AppendLine("== " + name + " (head camera, " + head.fieldOfView.ToString("F0") + "°)");
        }

        /// <summary>A narrow camera at the eye aimed at a point: magnified views for 1:1 inspection (same light and scene).</summary>
        static void Close(Vector3 target, string name, float fov, int w, int h)
        {
            var go = new GameObject("V020 item close camera");
            var cam = go.AddComponent<Camera>();
            cam.CopyFrom(loop.Rig.Head);
            cam.fieldOfView = fov; cam.nearClipPlane = .02f; cam.aspect = w / (float)h;
            var eye = loop.Rig.Head.transform.position;
            go.transform.SetPositionAndRotation(eye, Quaternion.LookRotation(target - eye, Vector3.up));
            V020ZineGalleryCapture.Save(cam, Path.Combine(output, name + ".png"), w, h);
            UnityEngine.Object.DestroyImmediate(go);
            report.AppendLine("== " + name + " (" + fov.ToString("F0") + "° camera at the eye, " + Vector3.Distance(eye, target).ToString("F2") + " m)");
        }
    }
}
#endif
