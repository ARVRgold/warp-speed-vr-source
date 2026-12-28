#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Editor.Playable
{
    [InitializeOnLoad]
    public static class V010HudEvidence
    {
        const string Key = "WarpSpeed.V010HudEvidence";
        const BindingFlags Instance = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        static V010HudEvidence() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            var name = R23PlayableBuild.Argument("-v010HudEvidence");
            if (name != "before" && name != "after") throw new InvalidOperationException("Capture name required");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            // V010TrailBuildSmoke's play-mode hook reads SessionState.GetString(key, null), which returns "" rather
            // than null, so it takes over every play session; detach it for this run only.
            var trail = typeof(V010HudEvidence).Assembly.GetType("Ashfall.Editor.Playable.V010TrailBuildSmoke");
            var hook = trail == null ? null : trail.GetMethod("Changed", BindingFlags.Static | BindingFlags.NonPublic);
            if (hook != null) EditorApplication.playModeStateChanged -= (Action<PlayModeStateChange>)Delegate.CreateDelegate(typeof(Action<PlayModeStateChange>), hook);
            SessionState.SetString(Key, name);
            EditorApplication.isPlaying = true;
        }

        static void Changed(PlayModeStateChange state)
        {
            string name = SessionState.GetString(Key, "");
            if (name.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode)
                EditorApplication.delayCall += () =>
                {
                    try { Capture(name); SessionState.SetBool(Key + "Success", true); }
                    catch (Exception e) { Debug.LogException(e); }
                    EditorApplication.isPlaying = false;
                };
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                SessionState.EraseString(Key);
                EditorApplication.Exit(SessionState.GetBool(Key + "Success", false) ? 0 : 2);
            }
        }

        static void Capture(string name)
        {
            var root = new GameObject("Editor HUD capture rig");
            var rig = root.AddComponent<R23VRRig>();
            rig.enabled = false;
            var eye = new GameObject("HUD capture eye").AddComponent<Camera>();
            eye.transform.SetParent(root.transform, false);
            eye.enabled = false;
            eye.clearFlags = CameraClearFlags.SolidColor;
            eye.backgroundColor = new Color(.15f, .17f, .20f);
            eye.fieldOfView = 84;
            eye.aspect = 16f / 10f;
            eye.nearClipPlane = .02f;
            eye.stereoTargetEye = StereoTargetEyeMask.None;
            typeof(R23VRRig).GetProperty("Head").SetValue(rig, eye);
            typeof(R23VRRig).GetProperty("Tracking").SetValue(rig, true);

            var ui = root.AddComponent<R23VrUI>();
            ui.Initialize(eye);
            ui.SetPlaying();
            if (Resources.Load<Texture2D>("R24OutfitThumbnails/030") == null) throw new InvalidOperationException("Oxblood Ace card missing");
            ui.UpdateHud(new R23HudSnapshot(83, 100, 43, 128, true, false, "MK18", shield: 32, stamina: 4, buildCharges: 7));
            ui.SetWavesHud(true, 1, 1, 3, 1, 3, false, 0, false, false);

            var gun = new GameObject("Fixture gun mount").transform;
            gun.SetParent(eye.transform, false);
            gun.localPosition = new Vector3(.52f, -.37f, .52f);
            var type = typeof(R23VRRig).Assembly.GetType("Ashfall.Integration.Playable.HandsWeapons.R23GunFeedback");
            using var feedback = (IDisposable)Activator.CreateInstance(type, gun, gun);
            type.GetMethod("PresentAmmo").Invoke(feedback, new object[] {gun, 1f, 43, 128, false, true, .06f, .14f, .05f});

            var overlay = root.AddComponent<SpeedHudOverlay>();
            var init = typeof(SpeedHudOverlay).GetMethod("Initialize", new[] {typeof(R23VRRig), typeof(R23VrUI)});
            if (init != null) init.Invoke(overlay, new object[] {rig, ui});
            else overlay.Initialize(rig);
            SpeedModifierBus.CurrentKillstreak = 1;
            typeof(SpeedHudOverlay).GetMethod("LateUpdate", Instance).Invoke(overlay, null);
            var path = Path.Combine("deliverables", "v010-c-hands-hud");
            Save(path, "hud-" + name, eye, ui);
            if (name == "after")
            {
                SpeedModifierBus.CurrentKillstreak = 4;
                SpeedModifierBus.ReadyKillstreak = SpeedKillstreakKind.Uav;
                SpeedModifierBus.ReadyKillstreakLabel = "[GRIP AT EAR] UAV";
                SpeedModifierBus.UavActive = true;
                SpeedModifierBus.UavRemaining = 12;
                typeof(SpeedHudOverlay).GetMethod("LateUpdate", Instance).Invoke(overlay, null);
                Save(path, "hud-ready-and-active", eye, ui);
                ui.SetPlaying(); // The production UI rebuilds when returning from another page.
                ui.OpenSettings();
                typeof(SpeedHudOverlay).GetMethod("LateUpdate", Instance).Invoke(overlay, null);
                ui.SetPlaying();
                typeof(SpeedHudOverlay).GetMethod("LateUpdate", Instance).Invoke(overlay, null);
                // 0.2.0 (PLAN step 2): the streak lives in the HUD band's STREAK piece (was the "Killstreak" row of the
                // R23 combat HUD); same behaviour asserted: it returns after a page change, with the real deploy input.
                if (ui.HudBand == null || !ui.KillstreakHudVisible || !ui.KillstreakHudCaption.Contains("UAV")
                    || ui.HudBand.StreakHint != Ashfall.Integration.Playable.UI.Zine.ZineHudBand.StreakInputHint())
                    throw new InvalidOperationException("Streak piece did not return after changing pages");
            }
        }

        static void Save(string path, string name, Camera eye, R23VrUI ui)
        {
            typeof(R23VrUI).GetMethod("LateUpdate", Instance).Invoke(ui, null);
            ui.RefreshTextLayout();
            var target = RenderTexture.GetTemporary(1440, 900, 24, RenderTextureFormat.Default, RenderTextureReadWrite.Default, 4);
            eye.targetTexture = target;
            eye.Render();
            RenderTexture.active = target;
            var pixels = new Texture2D(1440, 900, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, 1440, 900), 0, 0);
            pixels.Apply();
            File.WriteAllBytes(Path.Combine(path, name + ".png"), pixels.EncodeToPNG());
            var layout = new System.Text.StringBuilder();
            foreach (var text in eye.GetComponentsInChildren<TextMesh>())
                if (!string.IsNullOrEmpty(text.text))
                    layout.AppendLine(text.text + " | " + text.transform.parent.name + " | " + eye.WorldToViewportPoint(text.GetComponent<Renderer>().bounds.center).ToString("F5"));
            foreach (var text in eye.GetComponentsInChildren<TMPro.TMP_Text>())
                if (!string.IsNullOrEmpty(text.text))
                    layout.AppendLine(text.text + " | " + text.transform.parent.name + " | " + eye.WorldToViewportPoint(text.GetComponent<Renderer>().bounds.center).ToString("F5"));
            File.WriteAllText(Path.Combine(path, name + ".txt"), layout.ToString());
            eye.targetTexture = null;
            RenderTexture.active = null;
            RenderTexture.ReleaseTemporary(target);
            UnityEngine.Object.Destroy(pixels);
        }
    }
}
#endif
