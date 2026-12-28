#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Modules.Sessions;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    // GUESTSYNC (r20, playtest 2026-11-19 GUEST-TELEPORT): a dev-only trace of every move of the
    // local body that its own motor did not make. It is off unless the command line has
    // -ashfallGuestTrace true or -ashfallNetBotTrace true, so a Quest player never runs it.
    //
    // Every line starts "R26 GUESTSYNC" in the player log:
    //   set      a known code path placed the body (cause= says which; lan-spawn kind= says why the host moved it)
    //   jump     the root moved more than JumpMetres in one frame faster than JumpSpeed
    //            ("UNEXPLAINED" when no cause was noted and no motion mode was active)
    //   origin   the tracking origin moved inside the rig (height calibration, recenter)
    //   host     the host's view: raw-tracking rejections (bursts), pose relocations, re-bases
    //   summary  counters every 15 s and at exit
    [DefaultExecutionOrder(2000)]
    public sealed class R26GuestMotionTrace : MonoBehaviour
    {
        public const float JumpMetres = 1.5f, JumpSpeed = 60f, OriginMetres = .25f;
        static int enabledState;
        public static bool Enabled { get { if (enabledState == 0) enabledState = ReadEnabled() ? 1 : -1; return enabledState > 0; } }
        static bool ReadEnabled()
        {
            string[] a = Environment.GetCommandLineArgs();
            for (int i = 0; i + 1 < a.Length; i++) if ((a[i] == "-ashfallGuestTrace" || a[i] == "-ashfallNetBotTrace") && a[i + 1] == "true") return true;
            return false;
        }
        static readonly CultureInfo C = CultureInfo.InvariantCulture;
        static string pendingCause; static int pendingFrame = -10;
        static int sets, unexplained, explainedJumps, hostRelocations, hostRebases;
        static readonly Dictionary<string, float> burstNext = new Dictionary<string, float>(StringComparer.Ordinal);
        static readonly Dictionary<string, int> burstSuppressed = new Dictionary<string, int>(StringComparer.Ordinal);
        static R24LanSpawn lastApplied; static long lastPodSequence = -1;

        public static void Log(string line)
        { Debug.LogFormat(LogType.Log, LogOption.NoStacktrace, null, "R26 GUESTSYNC t={0} f={1} {2}", Time.realtimeSinceStartup.ToString("F2", C), Time.frameCount, line); }
        // A known code path is about to place the body; the next jump is explained by it.
        public static void Cause(string cause) { if (!Enabled) return; pendingCause = cause; pendingFrame = Time.frameCount; sets++; Log("set cause=" + cause); }
        // At most one line per key per second; the count of folded lines rides on the next one.
        public static void Burst(string key, string line)
        {
            if (!Enabled) return;
            if (key.StartsWith("relocate", StringComparison.Ordinal)) hostRelocations++; else if (key.StartsWith("rebase", StringComparison.Ordinal)) hostRebases++;
            float now = Time.realtimeSinceStartup, next; int folded;
            if (burstNext.TryGetValue(key, out next) && now < next) { burstSuppressed[key] = (burstSuppressed.TryGetValue(key, out folded) ? folded : 0) + 1; return; }
            burstNext[key] = now + 1; folded = burstSuppressed.TryGetValue(key, out folded) ? folded : 0; burstSuppressed[key] = 0;
            Log("host " + line + (folded > 0 ? " (+" + folded + " folded)" : ""));
        }
        // Dev A/B only (-ashfallGuestSweepFault true, host): every 12 s, for 0.6 s, the host's raw-tracking
        // head ray reports a hit for every player but the host itself, as an obstacle that exists only in
        // the host's world would (a build piece not replicated yet, a host-only prop). It reproduces the
        // GUEST-TELEPORT condition on demand; -ashfallGuestSyncLegacy true shows the old relocation.
        static int sweepFaultState; static int sweepFaults;
        public static bool InjectedSweepFault(Vector3 from, Vector3 hostHead)
        {
            if (sweepFaultState == 0) sweepFaultState = Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallGuestSweepFault") >= 0 ? 1 : -1;
            if (sweepFaultState < 0 || Vector3.Distance(from, hostHead) < 1.5f) return false;
            float t = Time.realtimeSinceStartup % 12f; if (t < 6f || t > 6.6f) return false;
            sweepFaults++; Burst("inject", "injected host-only sweep fault from=" + V(from) + " total=" + sweepFaults); return true;
        }
        static string V(Vector3 v) { return "(" + v.x.ToString("F2", C) + "," + v.y.ToString("F2", C) + "," + v.z.ToString("F2", C) + ")"; }
        static string V(Ashfall.Core.Float3 v) { return V(new Vector3(v.X, v.Y, v.Z)); }

        // R23PlayableLoop.ApplyLanSpawn: the host published a new placement for this player.
        public static void LanSpawn(R24LanSpawn state, Vector3 from, string ownActor, R24LanLobby lobby)
        {
            if (!Enabled || state == null) return;
            string kind;
            if (lastApplied == null || lastApplied.Epoch != state.Epoch) kind = "round-entry";
            else if (state.Deaths > lastApplied.Deaths || lastApplied.Life != SessionLife.Alive) kind = "respawn";
            else
            {
                R24LanPodState pod; long sequence = lobby != null && lobby.TryReadPod(ownActor, out pod) ? pod.Sequence : -1;
                kind = sequence != lastPodSequence ? "pod" : "host-correction";
            }
            R24LanPodState own; if (lobby != null && lobby.TryReadPod(ownActor, out own)) lastPodSequence = own.Sequence;
            Cause("lan-spawn kind=" + kind + " rev=" + (lastApplied == null ? "-" : lastApplied.Revision.ToString(C)) + "->" + state.Revision + " epoch=" + state.Epoch + " life=" + state.Life + " deaths=" + state.Deaths
                + " from=" + V(from) + " to=" + V(state.Feet) + " d=" + Vector3.Distance(from, new Vector3(state.Feet.X, state.Feet.Y, state.Feet.Z)).ToString("F2", C));
            lastApplied = state;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Install()
        {
            if (!Enabled) return;
            var go = new GameObject("R26 guest motion trace"); DontDestroyOnLoad(go); go.AddComponent<R26GuestMotionTrace>();
            R24LanLobby.MotionTrace = Burst;
            R24LanLobby.LegacyWorldSweepRelocation = Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallGuestSyncLegacy") >= 0;
            if (R24LanLobby.LegacyWorldSweepRelocation) Log("LEGACY world-sweep relocation (pre-r20 behaviour, A/B only)");
            Log("enabled jump>" + JumpMetres.ToString("F2", C) + "m@" + JumpSpeed.ToString("F0", C) + "m/s origin>" + OriginMetres.ToString("F2", C) + "m");
        }

        R23PlayableLoop loop; float nextFind, nextSummary = 15, maxStep; bool have; Vector3 lastRoot, lastOrigin; int frames, lastRevision = -1; string lastMode;
        void LateUpdate()
        {
            if (loop == null) { if (Time.realtimeSinceStartup < nextFind) return; nextFind = Time.realtimeSinceStartup + 1; loop = FindAnyObjectByType<R23PlayableLoop>(); if (loop == null) return; }
            var rig = loop.Rig; if (!loop.Ready || rig == null || rig.Head == null || rig.TrackingOrigin == null) { have = false; return; }
            TickRealism(rig);
            Vector3 root = rig.transform.position, origin = rig.TrackingOrigin.localPosition; float dt = Mathf.Max(Time.unscaledDeltaTime, 1f / 90);
            var lobby = loop.LanSession == null ? null : loop.LanSession.Lobby; string role = lobby == null ? "offline" : lobby.State == R24LanLobbyState.Hosting ? "host" : "guest";
            R24LanSpawn spawn; int revision = lobby != null && lobby.OwnActor != null && lobby.TryReadSpawn(lobby.OwnActor, out spawn) ? spawn.Revision : -1;
            if (have)
            {
                frames++; float step = Vector3.Distance(root, lastRoot); if (step > maxStep) maxStep = step;
                // Leaving the menu world (the loading screen hides it a few frames before the map placement).
                string mode = Mode(rig); if (mode == null && (lastMode == "menu" || loop.Lobby != null && Vector3.Distance(lastRoot, loop.Lobby.Spawn) < 10)) mode = "map-entry";
                bool caused = pendingFrame >= Time.frameCount - 1;
                if (step > JumpMetres && step / dt > JumpSpeed)
                {
                    string why = caused ? "cause=" + pendingCause : mode != null ? "mode=" + mode : revision != lastRevision ? "spawn-revision " + lastRevision + "->" + revision : null;
                    if (why == null) unexplained++; else explainedJumps++;
                    Log("jump " + (why == null ? "UNEXPLAINED" : why) + " role=" + role + " d=" + step.ToString("F2", C) + " dt=" + dt.ToString("F3", C) + " from=" + V(lastRoot) + " to=" + V(root) + " rev=" + revision);
                }
                float shift = Vector3.Distance(origin, lastOrigin);
                if (shift > OriginMetres) Log("origin role=" + role + " d=" + shift.ToString("F2", C) + " from=" + V(lastOrigin) + " to=" + V(origin) + (caused ? " cause=" + pendingCause : ""));
            }
            have = true; lastRoot = root; lastOrigin = origin; lastRevision = revision; lastMode = Mode(rig);
            if (Time.realtimeSinceStartup >= nextSummary) { nextSummary = Time.realtimeSinceStartup + 15; Summary(role, revision); }
        }
        // NetBot headset realism for the default/soak routines, whose bot does not read the WIN2
        // route options: -ashfallGuestSeated <tracked head m> (Set Height then lifts the origin, as
        // for the seated author), -ashfallGuestHeadSway <m>, -ashfallGuestStereo quest3.
        float realismSeated = -1, realismSway, realismStart = -1; bool realismCalibrated; float realismBaseY, realismSwayY; Vector3 realismEye; int realismEyeFrame = -9;
        static float FloatArg(string name, float min, float max)
        {
            string[] a = Environment.GetCommandLineArgs(); float v;
            for (int i = 0; i + 1 < a.Length; i++) if (a[i] == name) { if (!float.TryParse(a[i + 1], NumberStyles.Float, C, out v) || v < min || v > max) throw new ArgumentException(name); return v; }
            return -1;
        }
        void TickRealism(R23VRRig rig)
        {
            if (realismStart < 0)
            {
                realismStart = Time.realtimeSinceStartup; realismSeated = FloatArg("-ashfallGuestSeated", .5f, 1.6f); realismSway = Mathf.Max(0, FloatArg("-ashfallGuestHeadSway", 0, .1f));
                bool stereo = Array.IndexOf(Environment.GetCommandLineArgs(), "quest3") > 0 && Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallGuestStereo") >= 0;
                if (!R25NetBot.Requested || R23VRRig.NetBotHeadset != null || realismSeated < 0 && realismSway <= 0 && !stereo) { realismSeated = -2; return; }
                R23VRRig.NetBotHeadset = new R23VRRig.NetBotHeadsetProfile();
                if (stereo) Ashfall.Integration.Playable.Climbing.R23HeadCollision.NetBotStereo = delegate
                {
                    // As on the device, the eyes describe the frame rendered last.
                    Vector3 eye = Time.frameCount - realismEyeFrame > 1 && loop != null && loop.Rig != null ? loop.Rig.Head.transform.position : realismEye; Vector3 r = loop != null && loop.Rig != null ? loop.Rig.transform.right : Vector3.right;
                    return new Ashfall.Integration.Playable.Climbing.R23HeadCollision.NetBotStereoEyes { Left = eye - r * .032f, Right = eye + r * .032f, TangentX = 1.376f, TangentY = 1.376f };
                };
                Log("realism seated=" + realismSeated.ToString("F2", C) + " sway=" + realismSway.ToString("F3", C) + " stereo=" + stereo);
            }
            var headset = R23VRRig.NetBotHeadset; if (realismSeated == -2 || headset == null) return;
            float t = Time.realtimeSinceStartup - realismStart;
            // The default/soak bot eases its head from the CURRENT local height toward 1.70 m (or holds it while
            // dead) and then adds Offset, so a constant offset would sink the head every frame. Integrate the error
            // instead: the tracked head holds at realismSeated (a seated player) and Set Height lifts the origin.
            float current = rig.Head.transform.localPosition.y, swayY = realismSway * .5f * Mathf.Sin(t * 22.6f);
            if (realismSeated > 0) realismBaseY = Mathf.Clamp(realismBaseY + realismSeated + realismSwayY - current, -1.2f, .2f);
            realismSwayY = swayY; headset.Offset = new Vector3(realismSway * Mathf.Sin(t * 11.3f), realismBaseY + swayY, 0);
            headset.LateOffset = new Vector3(Mathf.Sin(t * 37.1f), Mathf.Sin(t * 41.3f), Mathf.Sin(t * 29.7f)) * .0015f;
            realismEye = rig.Head.transform.position; realismEyeFrame = Time.frameCount;
            if (realismSeated > 0 && !realismCalibrated && loop.Map != null && loop.Map.IsLoaded && (loop.Lobby == null || !loop.Lobby.Visible) && rig.Calibration != null && Mathf.Abs(current - realismSeated) < .05f && Time.realtimeSinceStartup - realismStart > 3)
            { realismCalibrated = true; rig.Calibration.RequestRecalibration(); Log("realism seated recalibration requested tracked=" + current.ToString("F2", C) + " eye=" + (rig.Head.transform.position.y - rig.transform.position.y).ToString("F2", C)); }
        }
        // Motion the local player started (or a menu), which may legitimately move the body fast.
        string Mode(R23VRRig rig)
        {
            if (loop.Lobby != null && loop.Lobby.Visible) return "menu";
            if (rig.Riding) return "vehicle"; if (rig.CarrierActive) return "carrier"; if (rig.BeingGrappled) return "grappled";
            if (rig.Jetting) return "jetpack"; if (rig.SourceGhostMotion) return "ghost";
            if (loop.Activities != null && loop.Activities.PadLaunchActive) return "jump-pad";
            return null;
        }
        void Summary(string role, int revision)
        {
            Log("summary role=" + role + " frames=" + frames + " sets=" + sets + " jumps=" + explainedJumps + " unexplained=" + unexplained + " maxStep=" + maxStep.ToString("F2", C)
                + " rev=" + revision + " hostRelocations=" + hostRelocations + " hostRebases=" + hostRebases + Pose());
            maxStep = 0;
        }
        string Pose()
        {
            var rig = loop == null ? null : loop.Rig; if (rig == null || rig.Head == null || rig.TrackingOrigin == null) return "";
            var lobby = loop.LanSession == null ? null : loop.LanSession.Lobby;
            return " eye=" + (rig.Head.transform.position.y - rig.transform.position.y).ToString("F2", C) + " tracked=" + rig.Head.transform.localPosition.y.ToString("F2", C) + " originY=" + rig.TrackingOrigin.localPosition.y.ToString("F2", C)
                + (lobby != null && lobby.State == R24LanLobbyState.Hosting ? " rawRejected=" + lobby.RejectedRawTracking + ":" + lobby.LastRawTrackingRejection + " corrected=" + lobby.CorrectedRawTracking + " rebased=" + lobby.RebasedRawTracking : "");
        }
        void OnApplicationQuit() { Summary(loop == null || loop.LanSession == null || loop.LanSession.Lobby == null ? "offline" : loop.LanSession.Lobby.State == R24LanLobbyState.Hosting ? "host" : "guest", lastRevision); }
    }
}
#endif
