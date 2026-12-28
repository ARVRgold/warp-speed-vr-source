#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.XR.Management;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    // Rules agent (0.2.0, B5 checks): runs the player's own R27MapCapture inside the Editor's play mode, so in-engine map
    // captures need no desktop build. Args are R27MapCapture's (-ashfallMapCapture/-ashfallMapCaptureMap/-ashfallMapCaptureOut);
    // R27MapCapture starts itself from them. Batch entry: -executeMethod Ashfall.Editor.Playable.RulesMapCapture.Run.
    // Exit 0 when captures.json reports "complete": true, else 2. XR start-up is off only while it runs.
    [InitializeOnLoad]
    public static class RulesMapCapture
    {
        const string Key = "Ashfall.RulesMapCapture";
        const double Seconds = 900;
        static double deadline;
        static RulesMapCapture() { EditorApplication.playModeStateChanged += Changed; }
        static void Xr(bool enabled)
        {
            var xr = AssetDatabase.LoadAssetAtPath<XRGeneralSettingsPerBuildTarget>("Assets/XR/XRGeneralSettingsPerBuildTarget.asset");
            foreach (var group in new[] { BuildTargetGroup.Standalone, BuildTargetGroup.Android })
                if (xr != null && xr.HasSettingsForBuildTarget(group)) xr.SettingsForBuildTarget(group).InitManagerOnStart = enabled;
        }
        static string Output() { return R23PlayableBuild.Argument("-ashfallMapCaptureOut"); }
        public static void Run()
        {
            try
            {
                string output = Output();
                if (String.IsNullOrEmpty(output)) throw new ArgumentException("-ashfallMapCaptureOut required");
                Directory.CreateDirectory(output); File.Delete(Path.Combine(output, "captures.json"));
                Xr(false);
                EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath, OpenSceneMode.Single);
                SessionState.SetBool(Key, true);
                EditorApplication.isPlaying = true;
            }
            catch (Exception e) { Debug.LogException(e); Xr(true); EditorApplication.Exit(2); }
        }
        static void Changed(PlayModeStateChange state)
        {
            if (!SessionState.GetBool(Key, false)) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { deadline = EditorApplication.timeSinceStartup + Seconds; EditorApplication.update += Pump; }
            else if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Pump; SessionState.EraseBool(Key); Xr(true);
                string json = Path.Combine(Output(), "captures.json");
                bool ok = File.Exists(json) && File.ReadAllText(json).Contains("\"complete\": true");
                EditorApplication.Exit(ok ? 0 : 2);
            }
        }
        static void Pump()
        {
            bool done = File.Exists(Path.Combine(Output(), "captures.json"));
            if (done || EditorApplication.timeSinceStartup > deadline) { EditorApplication.update -= Pump; EditorApplication.isPlaying = false; }
        }
    }
}
#endif
