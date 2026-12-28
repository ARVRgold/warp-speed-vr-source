#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.UI.Zine.Editor;
using Ashfall.Integration.Playable.WorldScores;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.0 PLAN step 2 verification: drives the production R23VrUI + SpeedHudOverlay + HUD band through the step's
    /// states (in flight, boosting, streak ready, low, downed under the death grey, warm-up, wave break, radio,
    /// damage arc) and renders each at Quest 3 per-eye resolution (2064 x 2208, 96° vertical). Checks: ZineSizeCheck on
    /// the band, band pieces centred at −18°, nothing within 4° of the crosshair, the streak hint matches the real input.
    /// Run: -executeMethod Ashfall.Editor.Playable.V020HudBandCapture.Run -hudBandOutput &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V020HudBandCapture
    {
        const string Key = "WarpSpeed.V020HudBandCapture";
        const BindingFlags Any = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        static V020HudBandCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            var output = R23PlayableBuild.Argument("-hudBandOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-hudBandOutput <dir> required");
            Directory.CreateDirectory(output);
            foreach (var f in new[] { "success.txt", "error.txt" }) if (File.Exists(Path.Combine(output, f))) File.Delete(Path.Combine(output, f));
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            V020ZineGalleryCapture.DetachTrailSmoke();
            SessionState.SetString(Key, output);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
                EditorApplication.delayCall += () =>
                {
                    try { Capture(output); }
                    catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); }
                    EditorApplication.isPlaying = false;
                };
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseString(Key);
                EditorApplication.Exit(File.Exists(Path.Combine(output, "success.txt")) ? 0 : 2);
            }
        }

        static R23VrUI ui;
        static SpeedHudOverlay overlay;
        static Camera eye;
        static readonly StringBuilder report = new StringBuilder();
        static int failures;

        static void Capture(string output)
        {
            SpeedModifierBus.ResetMatch();
            var root = new GameObject("Editor HUD band rig");
            var rig = root.AddComponent<R23VRRig>();
            rig.enabled = false;
            eye = V020ZineGalleryCapture.Eye("HUD band eye", new Color(.30f, .33f, .38f));
            eye.transform.SetParent(root.transform, false);
            typeof(R23VRRig).GetProperty("Head").SetValue(rig, eye);
            typeof(R23VRRig).GetProperty("Tracking").SetValue(rig, true);
            // A plain sky-ish backdrop with a horizon so contrast reads like flight, not a void.
            var ground = GameObject.CreatePrimitive(PrimitiveType.Quad);
            ground.transform.position = new Vector3(0, -6f, 30f); ground.transform.localScale = new Vector3(200, 60, 1); ground.transform.rotation = Quaternion.Euler(80, 0, 0);
            ground.GetComponent<Renderer>().sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { color = new Color(.22f, .2f, .21f) };

            ui = root.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.SetPlaying();
            ui.UpdateHud(new R23HudSnapshot(83, 100, 43, 128, true, false, "MK18", shield: 32, stamina: 4, maxStamina: 6, buildCharges: -1));
            overlay = root.AddComponent<SpeedHudOverlay>();
            overlay.Initialize(rig, ui);
            var band = ui.HudBand;
            if (band == null) throw new InvalidOperationException("HUD band not built on the gameplay page");
            if (eye.transform.Find("R23 readable combat HUD").childCount != 0) throw new InvalidOperationException("Old R23 combat HUD still builds geometry");

            // Ammo tag on a fixture gun (hand zone).
            var gun = new GameObject("Fixture gun mount").transform;
            gun.SetParent(eye.transform, false);
            gun.localPosition = new Vector3(.30f, -.12f, .42f);
            var type = typeof(R23VRRig).Assembly.GetType("Ashfall.Integration.Playable.HandsWeapons.R23GunFeedback");
            using var feedback = (IDisposable)Activator.CreateInstance(type, gun, gun);
            type.GetMethod("PresentFlash").Invoke(feedback, new object[] { false, null, .07f, .018f, "mk18" });
            type.GetMethod("PresentAmmo").Invoke(feedback, new object[] { gun, 1f, 43, 128, false, true, .06f, .14f, .05f });

            // 1. In flight: TDM score and clock, shield, 1 kill toward UAV, two kill stamps.
            var match = new R24WorldScoreState { Active = true, Stage = "match", Teams = 2, Cap = 25, Seconds = 412,
                Rows = new[] { new R24WorldScoreRow { Id = "t0", Team = 0, Score = 19 }, new R24WorldScoreRow { Id = "t1", Team = 1, Score = 14 } },
                Players = new[] { new R24WorldScoreRow { Id = "self", Kills = 7, Deaths = 3 } } };
            ui.SetCompactMatchState(match, "self", 0);
            SpeedModifierBus.AirSpeedMps = 58f;
            SpeedModifierBus.CurrentKillstreak = 1;
            band.AddKill("bot_4", true);
            band.AddKill("bot_7", false);
            Shot(output, "hud-in-flight");
            Need(ui.CompactMatchHudVisible && ui.CompactMatchClock == "TIME 06:52" && band.StatusMain == "19 – 14", "Match score and clock in STATUS");
            Need(band.SpeedCaption == "58", "SPEED shows m/s");
            Need(band.KillFeedCount == 2, "Kill feed shows two stamps");

            // 2. Boosting: Nitro 70 % left, momentum damage, two Triple charges.
            SpeedModifierBus.AirSpeedMps = 86f;
            SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.NitroCanister; SpeedModifierBus.ActiveBoostDuration = 3f; SpeedModifierBus.ActiveBoostRemaining = 2.1f;
            SpeedModifierBus.MomentumDamageMultiplier = 1.4f; SpeedModifierBus.BoostCharges = 2;
            Shot(output, "hud-boosting");
            Need(band.MeterCaption == "BOOST" && Mathf.Abs(band.MeterFill - .7f) < .01f, "Boost meter shows the live boost (" + band.MeterCaption + " " + band.MeterFill + ")");

            // 3. Streak ready: UAV ready with the real input, slam at +9°.
            SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.None; SpeedModifierBus.ActiveBoostRemaining = 0; SpeedModifierBus.MomentumDamageMultiplier = 1f; SpeedModifierBus.BoostCharges = 0;
            SpeedModifierBus.CurrentKillstreak = 3; // UAV unlocks at 3 since FEEDBACK-b3 item 8
            SpeedModifierBus.ReadyKillstreak = SpeedKillstreakKind.Uav;
            SpeedModifierBus.ReadyKillstreakLabel = SpeedKillstreakManager.DeployPrompt + "UAV";
            Shot(output, "hud-streak-ready");
            Need(band.StreakReady && band.StreakHint == ZineHudBand.StreakInputHint(), "STREAK ready shows the deploy input");
            Need(SpeedControlsConfig.KillstreakTrigger != SpeedKillstreakTrigger.HandToEarGrip || band.StreakHint == "hand to ear + grip", "Default deploy input reads hand to ear + grip");
            Need(band.SlamCaption == "UAV READY", "Ready slam at +9°");
            Need(ui.KillstreakHudVisible && ui.KillstreakHudCaption.Contains("UAV"), "KillstreakHud API reads the band");

            // 4. Low: health 22 (torn tape, red number), LOW BOOST (10 % left, "!" tick), a damage arc from the right.
            SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.NitroCanister; SpeedModifierBus.ActiveBoostDuration = 3f; SpeedModifierBus.ActiveBoostRemaining = .3f;
            SpeedModifierBus.ReadyKillstreak = SpeedKillstreakKind.None; SpeedModifierBus.ReadyKillstreakLabel = ""; SpeedModifierBus.CurrentKillstreak = 3;
            HideSlam(band);
            ui.UpdateHud(new R23HudSnapshot(22, 100, 43, 128, true, false, "MK18", shield: 0, stamina: .7f, maxStamina: 6, buildCharges: -1));
            var arc = DamageArc(60f);
            Shot(output, "hud-low-and-hit");
            Need(band.MeterLow, "Low meter shows the ! tick");
            UnityEngine.Object.DestroyImmediate(arc);
            SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.None; SpeedModifierBus.ActiveBoostRemaining = 0;

            // 5. Downed under the death grey (whole band dimmed: band queues 4010-4012 < grey 4050).
            ui.UpdateHud(new R23HudSnapshot(0, 100, 43, 128, true, false, "MK18", shield: 0, stamina: 0, maxStamina: 6, buildCharges: -1));
            ui.SetLocalMatchLifeState("respawning", 5.4f);
            var grey = typeof(R26DeathGrayScreen).GetMethod("Create", Any).Invoke(null, new object[] { eye.transform }) as R26DeathGrayScreen;
            grey.Begin(); typeof(R26DeathGrayScreen).GetMethod("Apply", Any).Invoke(grey, new object[] { R26DeathGrayScreen.Peak });
            Shot(output, "hud-downed-grey");
            Need(ui.GhostHudVisible && band.Downed && band.HealthCaption == "DOWN · 6 s", "DOWNED notice in the band (" + band.HealthCaption + ")");
            Need(MaxQueue(band.Root) < 4050, "Every band renderer draws before the death grey (max queue " + MaxQueue(band.Root) + ")");
            grey.Clear();
            ui.SetLocalMatchLifeState("downed", 0f);
            Shot(output, "hud-downed");
            ui.SetLocalMatchLifeState("alive", 0f);
            ui.UpdateHud(new R23HudSnapshot(100, 100, 43, 128, true, false, "MK18", shield: 50, stamina: 6, maxStamina: 6, buildCharges: -1));
            Need(!band.Downed && band.HealthCaption == "100", "Band recovers from DOWNED");

            // 6. Warm-up (LAN): STATUS on paper with the host line.
            ui.SetCompactMatchState(null, "self", 0);
            ui.SetWarmupExploration(true);
            SpeedModifierBus.AirSpeedMps = 31f;
            Shot(output, "hud-warmup");
            Need(ui.WarmupHudVisible && band.StatusLabel == "WARM-UP", "Warm-up in STATUS");
            ui.SetWarmupExploration(false);

            // 7. Waves: wave 2 cleared, breather 8 s, lives 2 of 3 (not red), cleared slam.
            ui.SetWavesHud(true, 2, 5, 6, 2, 3, false, 0, true, false);
            HideSlam(band);
            ui.SetWavesHud(true, 2, 0, 6, 2, 3, true, 7.4f, false, false);
            Shot(output, "hud-wave-break");
            Need(ui.WavesHudVisible && band.StatusLabel == "CLEARED" && band.StatusMain == "NEXT 8 s", "Wave break in STATUS (" + ui.WavesBadgeCaption + ")");
            Need(band.SlamCaption == "WAVE 2 CLEARED", "Wave cleared slam");
            ui.SetWavesHud(false, 0, 0, 0, 0, 0, false, 0, false, false);
            HideSlam(band);

            // 8. Radio: objective with distance, previous struck through, radio line under the band (v0.2.1).
            band.SetObjective("hold the dam gate"); band.CompleteObjective();
            band.SetObjective("cut pylon 3", 420f);
            typeof(ZineHudBand).GetField("promptUntil", Any).SetValue(band, 0f);
            Tick(band);
            band.Say("Promoter", new Color(.72f, .55f, 1f), "“Third pylon’s still lit. Cut the cable, kid.”");
            Shot(output, "hud-campaign-radio");
            Need(band.RadioCaption.Length > 0 && band.ObjectiveCaption == "CUT PYLON 3", "Radio line and objective shown");
            Need(((TMPro.TextMeshPro)typeof(ZineHudBand).GetField("objectivePrevious", Any).GetValue(band)).text == "hold the dam gate", "Done objective struck through below the new one");

            // 9. Objective prompt (the slot under the band) on its own.
            band.SetObjective("reach the spillway", 610f);
            typeof(ZineHudBand).GetField("radioUntil", Any).SetValue(band, 0f); Tick(band);
            band.SetObjective("reach the spillway", 610f);
            typeof(ZineHudBand).GetField("promptUntil", Any).SetValue(band, Time.unscaledTime + 1f);
            ((Transform)typeof(ZineHudBand).GetField("promptRoot", Any).GetValue(band)).gameObject.SetActive(true);
            Shot(output, "hud-objective-prompt");

            // 10. v0.2.1 stress: every indicator at once with the longest real card and a paged habit card, live metres from
            // the shared objective interface, three kill stamps, streak ready + slam, TDM status, low boost.
            Stress(output, band);

            File.WriteAllText(Path.Combine(output, "checks.txt"), report.ToString());
            if (failures > 0) throw new InvalidOperationException(failures + " HUD band checks failed; see checks.txt");
            File.WriteAllText(Path.Combine(output, "success.txt"), "PASS " + DateTime.Now.ToString("s"));
        }

        const string LongestCard = "Ring nine. Gold line through the horn. Forty-one seconds. Keep it clean, kid.";
        // Longer than any script card (a filled habit line can grow): must page, never overflow or shrink.
        const string PagedCard = "Fourteen-oh-two goes through low under the gasometer bell, boosts out of the turn by St. Wick's and never once looks back at the lamps. Every time.";

        static void Stress(string output, ZineHudBand band)
        {
            ZineHudBand.ObjectiveOverride = null;
            band.SetObjective("", -1f);
            typeof(ZineHudBand).GetField("previousObjective", Any).SetValue(band, "");
            Vector3 target = eye.transform.position + new Vector3(0f, 0f, 432f);
            float metres = 432f;
            ZineHudBand.ObjectiveOverride = delegate (out Vector3 w, out string a, out float m) { w = target; a = "TAKE HER TO THE GASOMETER"; m = metres; return true; };
            typeof(ZineHudBand).GetField("nextObjectivePoll", Any).SetValue(band, 0f);
            Tick(band);
            typeof(ZineHudBand).GetField("promptUntil", Any).SetValue(band, 0f); Tick(band);
            Need(band.ObjectiveCaption == "TAKE HER TO THE GASOMETER" && Mathf.RoundToInt(band.ObjectiveMetres) == 432, "live objective from the shared interface (" + band.ObjectiveCaption + ", " + band.ObjectiveMetres + " m)");
            // Moving away, then toward: the label follows within one poll.
            metres = 517f; typeof(ZineHudBand).GetField("nextObjectivePoll", Any).SetValue(band, 0f); Tick(band);
            Need(Mathf.RoundToInt(band.ObjectiveMetres) == 517, "metres follow moving away (" + band.ObjectiveMetres + ")");
            metres = 88f; typeof(ZineHudBand).GetField("nextObjectivePoll", Any).SetValue(band, 0f); Tick(band);
            Need(Mathf.RoundToInt(band.ObjectiveMetres) == 88, "metres follow moving toward (" + band.ObjectiveMetres + ")");
            metres = 1288f; typeof(ZineHudBand).GetField("nextObjectivePoll", Any).SetValue(band, 0f); Tick(band);

            var match = new R24WorldScoreState { Active = true, Stage = "match", Teams = 2, Cap = 25, Seconds = 412,
                Rows = new[] { new R24WorldScoreRow { Id = "t0", Team = 0, Score = 19 }, new R24WorldScoreRow { Id = "t1", Team = 1, Score = 14 } },
                Players = new[] { new R24WorldScoreRow { Id = "self", Kills = 17, Deaths = 13 } } };
            ui.SetCompactMatchState(match, "self", 0);
            ui.UpdateHud(new R23HudSnapshot(100, 100, 43, 128, true, false, "MK18", shield: 50, stamina: 1, maxStamina: 6, buildCharges: -1));
            SpeedModifierBus.AirSpeedMps = 104f;
            SpeedModifierBus.ActiveBoostKind = SpeedBoostKind.NitroCanister; SpeedModifierBus.ActiveBoostDuration = 3f; SpeedModifierBus.ActiveBoostRemaining = .4f;
            SpeedModifierBus.BoostCharges = 3; SpeedModifierBus.MomentumDamageMultiplier = 1.4f;
            SpeedModifierBus.CurrentKillstreak = 6;
            SpeedModifierBus.ReadyKillstreak = SpeedKillstreakKind.Uav;
            SpeedModifierBus.ReadyKillstreakLabel = SpeedKillstreakManager.DeployPrompt + "UAV";
            band.AddKill("bot_4", true); band.AddKill("bot_7", false); band.AddKill("bot_2", false);
            typeof(ZineHudBand).GetField("radioUntil", Any).SetValue(band, 0f); Tick(band);
            band.Say("Promoter", new Color(.95f, .86f, .55f), LongestCard);
            Tick(band);
            Shot(output, "hud-stress-longest");
            Need(band.RadioCaption == LongestCard && band.RadioPageCount == 1, "longest script card fits one page (" + band.RadioPageCount + " pages)");
            Regions(band, "longest");
            Eyes(output, "hud-stress-longest");

            typeof(ZineHudBand).GetField("radioUntil", Any).SetValue(band, 0f); Tick(band);
            band.Say("Kearsley", new Color(.72f, .55f, 1f), PagedCard);
            Tick(band);
            Shot(output, "hud-stress-paged-1");
            int pages = band.RadioPageCount; string first = band.RadioCaption;
            var line = (TMPro.TextMeshPro)typeof(ZineHudBand).GetField("radioLine", Any).GetValue(band);
            line.ForceMeshUpdate();
            Need(pages >= 2 && line.textInfo.lineCount <= ZineHudBand.RadioLines && !line.isTextTruncated, "long card pages (" + pages + " pages, page 1 " + line.textInfo.lineCount + " lines)");
            // Jump to the last page by advancing the card's clock.
            float until = (float)typeof(ZineHudBand).GetField("radioUntil", Any).GetValue(band);
            typeof(ZineHudBand).GetField("radioStarted", Any).SetValue(band, Time.unscaledTime - (until - Time.unscaledTime) * 50f);
            typeof(ZineHudBand).GetField("radioUntil", Any).SetValue(band, Time.unscaledTime + 1f);
            Shot(output, "hud-stress-paged-last");
            line.ForceMeshUpdate();
            Need(band.RadioCaption != first && line.textInfo.lineCount <= ZineHudBand.RadioLines && !line.isTextTruncated && PagedCard.TrimEnd().EndsWith(band.RadioCaption), "last page shows the end of the card (\"" + band.RadioCaption + "\")");
            Regions(band, "paged");

            // Objective done: the band clears the metres when the interface goes false.
            ZineHudBand.ObjectiveOverride = delegate (out Vector3 w, out string a, out float m) { w = Vector3.zero; a = ""; m = -1f; return false; };
            typeof(ZineHudBand).GetField("nextObjectivePoll", Any).SetValue(band, 0f); Tick(band);
            Need(band.ObjectiveMetres < 0f, "metres clear when the interface is false");
            ZineHudBand.ObjectiveOverride = null;
        }

        static bool Fits(TMPro.TextMeshPro t) { t.ForceMeshUpdate(); return !t.isTextTruncated && t.textInfo.lineCount <= 2; }

        /// <summary>Angular boxes (yaw/pitch from the eye) of each HUD region; distinct regions must not overlap and
        /// nothing may enter the central 15° (except the slam, which is brief and above the view centre).</summary>
        static void Regions(ZineHudBand band, string label)
        {
            var boxes = new System.Collections.Generic.List<KeyValuePair<string, Rect>>();
            void Add(string name, Transform root)
            {
                if (root == null || !root.gameObject.activeInHierarchy) return;
                bool any = false; Rect r = default;
                // Real vertices of the tape/ink meshes (text sits inside them); AABB corners overstated r1's overlaps.
                foreach (var mf in root.GetComponentsInChildren<MeshFilter>(false))
                {
                    var mr = mf.GetComponent<MeshRenderer>();
                    if (mr == null || !mr.enabled || mf.sharedMesh == null || mf.GetComponent<TMPro.TMP_Text>() != null) continue;
                    if (!mf.sharedMesh.isReadable) continue;
                    foreach (var v in mf.sharedMesh.vertices)
                    {
                        var c = mf.transform.TransformPoint(v);
                        var d = eye.transform.InverseTransformDirection(c - eye.transform.position);
                        var p = new Vector2(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg);
                        if (!any) { r = new Rect(p, Vector2.zero); any = true; } else r = Rect.MinMaxRect(Mathf.Min(r.xMin, p.x), Mathf.Min(r.yMin, p.y), Mathf.Max(r.xMax, p.x), Mathf.Max(r.yMax, p.y));
                    }
                }
                if (any) boxes.Add(new KeyValuePair<string, Rect>(name, r));
            }
            for (int i = 0; i < ZineHudBand.SegmentNames.Length; i++) if (band.SegmentVisible(i)) Add(ZineHudBand.SegmentNames[i], band.SegmentRoot(i));
            for (int i = 0; i < ZineHudBand.KillRows; i++) Add("KILL" + i, band.Root.Find("Kill feed " + i));
            Add("RADIO", band.Root.Find("Radio"));
            Add("PROMPT", band.Root.Find("Objective prompt"));
            Add("SLAM", band.Root.Find("Event slam"));
            foreach (var kv in boxes)
            {
                var r = kv.Value;
                report.AppendLine("     region " + label + " " + kv.Key + " yaw " + r.xMin.ToString("F1") + ".." + r.xMax.ToString("F1") + " pitch " + r.yMin.ToString("F1") + ".." + r.yMax.ToString("F1"));
                if (kv.Key != "SLAM") Need(r.yMax < -15f, kv.Key + " stays out of the central view (top " + r.yMax.ToString("F1") + "°)");
            }
            for (int a = 0; a < boxes.Count; a++)
                for (int b = a + 1; b < boxes.Count; b++)
                {
                    var ra = boxes[a].Value; var rb = boxes[b].Value;
                    float ox = Mathf.Min(ra.xMax, rb.xMax) - Mathf.Max(ra.xMin, rb.xMin), oy = Mathf.Min(ra.yMax, rb.yMax) - Mathf.Max(ra.yMin, rb.yMin);
                    bool kills = boxes[a].Key.StartsWith("KILL") && boxes[b].Key.StartsWith("KILL");
                    if (kills) continue; // stamps stack by design
                    Need(ox <= .05f || oy <= .05f, label + " " + boxes[a].Key + " and " + boxes[b].Key + " do not overlap (" + ox.ToString("F2") + "° x " + oy.ToString("F2") + "°)");
                }
            var radio = boxes.Find(k => k.Key == "RADIO");
            if (radio.Key != null) Need(radio.Value.yMax < ZineTheme.HudBandBottom - .3f, "subtitles sit below the band (top " + radio.Value.yMax.ToString("F1") + "°)");
        }

        /// <summary>Left and right eye renders: a second camera 32 mm either side of the head (the HUD stays head-locked).</summary>
        static void Eyes(string output, string name)
        {
            foreach (var side in new[] { -1, 1 })
            {
                var cam = V020ZineGalleryCapture.Eye("HUD stereo eye", eye.backgroundColor);
                cam.cullingMask = eye.cullingMask;
                cam.transform.SetPositionAndRotation(eye.transform.TransformPoint(new Vector3(side * .032f, 0f, 0f)), eye.transform.rotation);
                V020ZineGalleryCapture.Save(cam, Path.Combine(output, name + (side < 0 ? "-left" : "-right") + ".png"));
                UnityEngine.Object.DestroyImmediate(cam.gameObject);
            }
        }


        static void Tick(ZineHudBand band)
        {
            typeof(SpeedHudOverlay).GetMethod("LateUpdate", Any).Invoke(overlay, null);
            typeof(ZineHudBand).GetMethod("LateUpdate", Any).Invoke(band, null);
        }

        static void HideSlam(ZineHudBand band)
        {
            typeof(ZineHudBand).GetField("slamStarted", Any).SetValue(band, -1f);
            ((Transform)typeof(ZineHudBand).GetField("slamRoot", Any).GetValue(band)).gameObject.SetActive(false);
        }

        static GameObject DamageArc(float bearingDegrees)
        {
            var mesh = (Mesh)typeof(R26DamageDirection).GetMethod("ArcMesh", Any).Invoke(null, null);
            var go = new GameObject("Damage arc fixture");
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var material = new Material(Resources.Load<Shader>("R23GunFeedback"));
            material.SetColor("_Color", new Color(.98f, .045f, .035f, .9f)); material.SetFloat("_Depth", 8); material.SetFloat("_Cull", 0); material.renderQueue = 4011;
            go.AddComponent<MeshRenderer>().sharedMaterial = material;
            go.transform.SetPositionAndRotation(eye.transform.position + eye.transform.rotation * new Vector3(0, 0, R26DamageDirection.ArcDistance), eye.transform.rotation * Quaternion.Euler(0, 0, -bearingDegrees));
            return go;
        }

        static int MaxQueue(Transform root)
        {
            int max = 0;
            foreach (var r in root.GetComponentsInChildren<Renderer>(false)) if (r.sharedMaterial != null) max = Mathf.Max(max, r.sharedMaterial.renderQueue);
            return max;
        }

        static void Need(bool ok, string what)
        {
            report.AppendLine((ok ? "ok   " : "FAIL ") + what);
            if (!ok) failures++;
        }

        static void Shot(string output, string name)
        {
            var band = ui.HudBand;
            Tick(band);
            Tick(band);
            typeof(R23VrUI).GetMethod("LateUpdate", Any).Invoke(ui, null);
            V020ZineGalleryCapture.Save(eye, Path.Combine(output, name + ".png"));
            report.AppendLine("== " + name);
            // Placement: every visible band renderer stays outside 4° of the crosshair; band pieces centred at −18°.
            Vector3 origin = eye.transform.position, forward = eye.transform.forward;
            float closest = 180f; string closestName = "";
            int drawn = 0;
            foreach (var r in band.Root.GetComponentsInChildren<Renderer>(false))
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                var tmp = r.GetComponent<TMPro.TMP_Text>();
                if (tmp != null && string.IsNullOrEmpty(tmp.text)) continue;
                drawn++;
                var b = r.bounds;
                for (int i = 0; i < 8; i++)
                {
                    var corner = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1));
                    float a = Vector3.Angle(forward, corner - origin);
                    if (a < closest) { closest = a; closestName = r.name + " (" + r.transform.parent.name + ")"; }
                }
            }
            Need(closest >= ZineTheme.HudCrosshairClear, "nothing within 4° of the crosshair: closest " + closest.ToString("F1") + "° " + closestName);
            for (int i = 0; i < ZineHudBand.SegmentNames.Length; i++)
            {
                if (!band.SegmentVisible(i)) continue;
                var dir = band.SegmentRoot(i).position - origin;
                float pitch = Mathf.Asin(Vector3.Dot(dir.normalized, eye.transform.up)) * Mathf.Rad2Deg;
                Need(Mathf.Abs(pitch - ZineTheme.HudBandCentre) < .05f, ZineHudBand.SegmentNames[i] + " centred at " + pitch.ToString("F2") + "° (yaw " + band.SegmentYaw(i).ToString("F2") + ", " + band.SegmentSpan(i).ToString("F1") + "° wide)");
            }
            report.AppendLine("band span " + band.BandSpan.x.ToString("F2") + "° .. " + band.BandSpan.y.ToString("F2") + "°; visible band renderers (draw-call upper bound) " + drawn);
            var sizes = new StringBuilder();
            int bad = ZineSizeCheck.Check(band.Root, origin, sizes, false);
            report.Append(sizes);
            Need(bad == 0, "ZineSizeCheck on the band: " + bad + " failures");
            foreach (var t in band.Texts)
                if (t.isActiveAndEnabled && t.text.Length > 0)
                {
                    t.ForceMeshUpdate();
                    float cap = ZineText.CapMetres(t), d = Vector3.Distance(origin, t.transform.position);
                    report.AppendLine("     text " + ZineTheme.Angle(cap, d).ToString("F2") + "° " + (t.isTextTruncated ? "TRUNCATED " : "") + "\"" + t.text.Replace("\n", " / ") + "\" " + t.name);
                    if (t.isTextTruncated) Need(false, "text fits its box: \"" + t.text + "\" " + t.name);
                }
        }
    }
}
#endif
