#if UNITY_6000_0_OR_NEWER
using System;
using System.Globalization;
using System.IO;
using Ashfall.Integration.Playable.UI;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    // BOTMOVE: records how the local player moves, so in-game bots can be tuned from (and later driven by)
    // real play. One fixed-size binary sample per rendered frame: head and both hands, sticks, grips and
    // triggers, the body's resulting velocity and what moved it (climb, fling, glide, jetpack, grapple).
    //
    // OFF unless one of these is present:
    //   the file  <persistentDataPath>/movement-record.on            (Quest: adb shell touch .../files/movement-record.on)
    //   the Android launch extra  ashfall_movement_record=true
    //   the command line  -ashfallMoveRecord true                     (desktop and the Linux rig)
    // The marker file is checked every few seconds, so recording can be switched without restarting.
    // Output: <persistentDataPath>/movement/move-<utc>.afmv  (format: R26MoveLog). About 15 KB/s at 72 Hz.
    // No per-frame allocation; disk writes are batched to one every two seconds.
    [DefaultExecutionOrder(3000)]
    public sealed class R26MoveRecorder : MonoBehaviour
    {
        public const string MarkerFile = "movement-record.on", Folder = "movement";
        const long MaxFileBytes = 512L << 20, MaxFolderBytes = 3L << 30;
        const float FlushSeconds = 2, MarkerSeconds = 3;
        static readonly CultureInfo C = CultureInfo.InvariantCulture;
        static bool launchRequested;
        public static bool Recording { get; private set; }
        public static string CurrentPath { get; private set; }
        public static long SamplesWritten { get; private set; }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            try
            {
#if UNITY_ANDROID && !UNITY_EDITOR
                using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer")) using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity")) using (var intent = activity.Call<AndroidJavaObject>("getIntent"))
                    launchRequested = intent.Call<string>("getStringExtra", "ashfall_movement_record") == "true";
#else
                string[] args = Environment.GetCommandLineArgs();
                for (int i = 0; i + 1 < args.Length; i++) if (args[i] == "-ashfallMoveRecord" && args[i + 1] == "true") launchRequested = true;
#endif
            }
            catch (Exception e) { Debug.LogWarning("R26 MOVEREC launch option unreadable: " + e.Message); }
            var go = new GameObject("R26 movement recorder"); DontDestroyOnLoad(go); go.AddComponent<R26MoveRecorder>();
        }

        readonly float[] values = new float[R26MoveLog.Floats];
        readonly byte[] buffer = new byte[96 * 1024];
        int used; FileStream file; long fileBytes; string root, markerPath;
        R23PlayableLoop loop; float nextFind, nextMarker, nextFlush; bool wanted, failed; double startClock;
        string lastMap, lastWeapon; R23UiSettings lastSettings; int lastPrimaryHand = -1;

        void Awake() { root = Application.persistentDataPath; markerPath = Path.Combine(root, MarkerFile); }
        void Update()
        {
            if (failed) return;
            try { Tick(); }
            catch (Exception e)
            {
                // A recorder fault must never touch gameplay: stop for this run.
                failed = true; Debug.LogWarning("R26 MOVEREC stopped: " + e);
                try { Close(); } catch (Exception) { file = null; Recording = false; }
            }
        }
        void Tick()
        {
            float now = Time.realtimeSinceStartup;
            if (now >= nextMarker) { nextMarker = now + MarkerSeconds; wanted = launchRequested || File.Exists(markerPath); }
            if (!wanted) { if (file != null) Close(); return; }
            if (loop == null) { if (now < nextFind) return; nextFind = now + 1; loop = FindAnyObjectByType<R23PlayableLoop>(); if (loop == null) return; }
            var rig = loop.Rig;
            if (!loop.Ready || rig == null || rig.Head == null || rig.Left == null || rig.Right == null || rig.TrackingOrigin == null) return;
            var frame = rig.LastFrame;
            if (!rig.Tracking && !frame.Tracked) return;
            if (file == null && !Open()) return;
            Events(rig);
            Sample(rig, frame);
            if (now >= nextFlush || used > buffer.Length - 2 * R26MoveLog.SampleBytes - 2048) Flush();
            if (fileBytes > MaxFileBytes) Close();
        }
        bool Open()
        {
            string folder = Path.Combine(root, Folder); Directory.CreateDirectory(folder);
            long total = 0; foreach (string old in Directory.GetFiles(folder)) total += new FileInfo(old).Length;
            if (total > MaxFolderBytes) { failed = true; Debug.LogWarning("R26 MOVEREC folder is full (" + total + " bytes); pull and delete " + folder); return false; }
            CurrentPath = Path.Combine(folder, "move-" + DateTime.UtcNow.ToString("yyyyMMdd-HHmmss", C) + ".afmv");
            file = new FileStream(CurrentPath, FileMode.Create, FileAccess.Write, FileShare.Read, 4096);
            startClock = Time.realtimeSinceStartupAsDouble; fileBytes = 0; lastMap = lastWeapon = null; lastSettings = null; lastPrimaryHand = -1;
            used = R26MoveLog.WriteHeader(buffer, 0, "app=" + Application.version + "\nunity=" + Application.unityVersion + "\nplatform=" + Application.platform + "\ndevice=" + SystemInfo.deviceModel
                + "\nutc=" + DateTime.UtcNow.ToString("o", C) + "\ntarget_eye=" + Ashfall.Integration.Playable.Calibration.R23CalibrationState.TargetEye.ToString("F4", C));
            Recording = true; nextFlush = Time.realtimeSinceStartup + FlushSeconds;
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 MOVEREC recording to {0}", CurrentPath);
            return true;
        }
        float Clock { get { return (float)(Time.realtimeSinceStartupAsDouble - startClock); } }
        void Event(string text)
        {
            if (used + R26MoveLog.EventBytes(text) > buffer.Length) Flush();
            used = R26MoveLog.WriteEvent(buffer, used, Clock, text);
        }
        // Context a sample cannot carry: which map, which weapon, and the settings that scale movement.
        void Events(R23VRRig rig)
        {
            string map = loop.Map == null ? null : loop.Map.MapId;
            if (!ReferenceEquals(map, lastMap) && map != lastMap) { lastMap = map; Event("map=" + (map ?? "")); }
            var hands = loop.Gameplay; string weapon = hands == null || !hands.Ready || !hands.HasWeapon ? "" : hands.ActiveWeaponId;
            if (!ReferenceEquals(weapon, lastWeapon) && weapon != lastWeapon) { lastWeapon = weapon; Event("weapon=" + (weapon ?? "")); }
            var settings = loop.UI == null ? null : loop.UI.Settings;
            if (!ReferenceEquals(settings, lastSettings) || rig.PrimaryHand != lastPrimaryHand)
            {
                lastSettings = settings; lastPrimaryHand = rig.PrimaryHand;
                if (settings != null) Event("settings walk=" + settings.WalkMultiplier.ToString("F3", C) + " fling=" + settings.FlingPower.ToString("F3", C) + " turning=" + settings.Turning + " snap=" + settings.SnapDegrees.ToString("F1", C)
                    + " smooth=" + settings.SmoothDegreesPerSecond.ToString("F1", C) + " forward=" + settings.Forward + " damping=" + settings.MotionDamping.ToString("F3", C) + " grip_sprint=" + settings.GripSprint + " grip_toggle=" + settings.GripToggle + " primary_hand=" + rig.PrimaryHand
                    + " applied_fling=" + (rig.Climbing == null ? 0 : rig.Climbing.FlingPower).ToString("F3", C));
                var rules = rig.ReadTraversalRules == null ? null : rig.ReadTraversalRules();
                Event("rules jetpack=" + (rules == null || rules.Jetpack) + " grapple=" + (rules == null || rules.GrappleGun));
            }
        }
        void Sample(R23VRRig rig, Ashfall.Core.InputFrame frame)
        {
            Transform body = rig.transform; Quaternion inverse = Quaternion.Inverse(body.rotation);
            float[] v = values;
            v[R26MoveLog.Time] = Clock; v[R26MoveLog.Delta] = Time.unscaledDeltaTime;
            Put(v, R26MoveLog.Root, body.position); v[R26MoveLog.RootYaw] = body.eulerAngles.y;
            Put(v, R26MoveLog.Origin, rig.TrackingOrigin.localPosition);
            Pose(v, R26MoveLog.HeadPosition, R26MoveLog.HeadRotation, body, inverse, rig.Head.transform);
            Pose(v, R26MoveLog.LeftPosition, R26MoveLog.LeftRotation, body, inverse, rig.Left);
            Pose(v, R26MoveLog.RightPosition, R26MoveLog.RightRotation, body, inverse, rig.Right);
            var left = rig.LeftInput; var right = rig.RightInput;
            v[R26MoveLog.LeftStick] = left.StickX; v[R26MoveLog.LeftStick + 1] = left.StickY; v[R26MoveLog.RightStick] = right.StickX; v[R26MoveLog.RightStick + 1] = right.StickY;
            v[R26MoveLog.LeftGrip] = left.Grip; v[R26MoveLog.RightGrip] = right.Grip; v[R26MoveLog.LeftTrigger] = left.Trigger; v[R26MoveLog.RightTrigger] = right.Trigger;
            Put(v, R26MoveLog.Velocity, rig.MotionVelocity); v[R26MoveLog.JetFuel] = rig.JetpackFuel; v[R26MoveLog.Stamina] = rig.Stamina;
            Vector3 anchor; bool leftRope = rig.TryReadGrappleAnchor(0, out anchor); Put(v, R26MoveLog.LeftGrapple, anchor);
            bool rightRope = rig.TryReadGrappleAnchor(1, out anchor); Put(v, R26MoveLog.RightGrapple, anchor);
            var climbing = rig.Climbing;
            uint flags = 0;
            if (rig.Tracking) flags |= R26MoveLog.Tracking; if (rig.SessionFocused) flags |= R26MoveLog.Focused; if (rig.Supported) flags |= R26MoveLog.Grounded;
            if (climbing != null && climbing.LeftAnchored) flags |= R26MoveLog.LeftAnchored; if (climbing != null && climbing.RightAnchored) flags |= R26MoveLog.RightAnchored;
            if (climbing != null && climbing.Mantling) flags |= R26MoveLog.Mantling; if (rig.Jetting) flags |= R26MoveLog.Jetting;
            if (leftRope) flags |= R26MoveLog.LeftGrappleAttached; if (rightRope) flags |= R26MoveLog.RightGrappleAttached;
            if (rig.Riding) flags |= R26MoveLog.Riding; if (rig.BeingGrappled) flags |= R26MoveLog.BeingGrappled; if (rig.CarrierActive) flags |= R26MoveLog.Carrier;
            if (rig.SourceGhostMotion) flags |= R26MoveLog.Ghost; if (rig.Paused) flags |= R26MoveLog.Paused; if (rig.GameplayBlocked) flags |= R26MoveLog.GameplayBlocked;
            if (rig.MenuLocomotion) flags |= R26MoveLog.MenuLocomotion; if (left.Tracked) flags |= R26MoveLog.LeftTracked; if (right.Tracked) flags |= R26MoveLog.RightTracked;
            if (left.Primary) flags |= R26MoveLog.LeftPrimary; if (left.Secondary) flags |= R26MoveLog.LeftSecondary; if (left.Click) flags |= R26MoveLog.LeftClick;
            if (right.Primary) flags |= R26MoveLog.RightPrimary; if (right.Secondary) flags |= R26MoveLog.RightSecondary; if (right.Click) flags |= R26MoveLog.RightClick;
            if (frame.Jump) flags |= R26MoveLog.Jump; if (frame.Sprint) flags |= R26MoveLog.Sprint; if (frame.Tracked) flags |= R26MoveLog.InputTracked;
            if (loop.MatchActive) flags |= R26MoveLog.MatchActive; if (loop.MatchLocalAlive) flags |= R26MoveLog.Alive;
            if (rig.LeftHandOccupied) flags |= R26MoveLog.LeftOccupied; if (rig.RightHandOccupied) flags |= R26MoveLog.RightOccupied;
            byte mode = rig.Activities == null ? (byte)0 : (byte)rig.Activities.Mode;
            if (used + R26MoveLog.SampleBytes > buffer.Length) Flush();
            used = R26MoveLog.WriteSample(buffer, used, v, flags, mode, (byte)Mathf.Clamp(rig.SprintTier, 0, 255));
            SamplesWritten++;
        }
        static void Put(float[] v, int at, Vector3 p) { v[at] = p.x; v[at + 1] = p.y; v[at + 2] = p.z; }
        static void Pose(float[] v, int position, int rotation, Transform body, Quaternion inverse, Transform node)
        {
            Put(v, position, body.InverseTransformPoint(node.position));
            Quaternion q = inverse * node.rotation; v[rotation] = q.x; v[rotation + 1] = q.y; v[rotation + 2] = q.z; v[rotation + 3] = q.w;
        }
        void Flush()
        {
            nextFlush = Time.realtimeSinceStartup + FlushSeconds;
            if (file == null || used == 0) return;
            file.Write(buffer, 0, used); file.Flush(); fileBytes += used; used = 0;
        }
        void Close()
        {
            if (file == null) return;
            try { Flush(); } finally { var closing = file; file = null; Recording = false; used = 0; closing.Dispose(); }
            Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, this, "R26 MOVEREC closed {0} samples={1}", CurrentPath, SamplesWritten);
        }
        // Headset off or app switch: make what was recorded durable; recording resumes in the same file.
        void OnApplicationPause(bool paused) { if (paused && file != null && !failed) { try { Flush(); } catch (Exception e) { failed = true; Debug.LogWarning("R26 MOVEREC flush failed: " + e.Message); } } }
        void OnApplicationQuit() { try { Close(); } catch (Exception) { } }
        void OnDestroy() { try { Close(); } catch (Exception) { } }
    }
}
#endif
