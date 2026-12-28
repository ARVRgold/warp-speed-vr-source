#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// v022 world: in-engine map captures from the editor (XR off), through the game's own R27MapCapture (loads the map on
    /// the normal solo path, i.e. the Quick Match look with no campaign lighting, and renders each pose with the head
    /// camera). Leaves play mode when captures.json appears.
    ///   -executeMethod Ashfall.Editor.Playable.V022WorldCapture.Run -ashfallMapCapture &lt;shots.json&gt;
    ///   -ashfallMapCaptureMap forge:spillway -ashfallMapCaptureOut &lt;dir&gt;
    /// </summary>
    [InitializeOnLoad]
    public static class V022WorldCapture
    {
        const string Key = "WarpSpeed.V022WorldCapture";
        static V022WorldCapture() { EditorApplication.playModeStateChanged += Changed; }

        public static void Run()
        {
            try
            {
                var output = R23PlayableBuild.Argument("-ashfallMapCaptureOut");
                if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-ashfallMapCaptureOut <dir> required");
                Directory.CreateDirectory(output);
                var done = Path.Combine(output, "captures.json");
                if (File.Exists(done)) File.Delete(done);
                EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath);
                R23PlayableBuild.Xr().InitManagerOnStart = false;   // restored on exit; never saved
                SessionState.SetString(Key, output);
                SessionState.SetFloat(Key + ".t", (float)EditorApplication.timeSinceStartup);
                EditorApplication.isPlaying = true;
            }
            catch (Exception e) { Debug.LogException(e); EditorApplication.Exit(2); }
        }

        static void Poll()
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) { EditorApplication.update -= Poll; return; }
            bool done = File.Exists(Path.Combine(output, "captures.json"));
            bool late = EditorApplication.timeSinceStartup - SessionState.GetFloat(Key + ".t", 0f) > 600;
            if ((done || late) && EditorApplication.isPlaying) { EditorApplication.update -= Poll; EditorApplication.isPlaying = false; }
        }

        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, "");
            if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) EditorApplication.update += Poll;
            if (state == PlayModeStateChange.EnteredEditMode)
            {
                EditorApplication.update -= Poll;
                SessionState.EraseString(Key);
                R23PlayableBuild.Xr().InitManagerOnStart = true;
                var path = Path.Combine(output, "captures.json");
                bool ok = File.Exists(path) && File.ReadAllText(path).Contains("\"complete\": true");
                EditorApplication.Exit(ok ? 0 : 2);
            }
        }
    }
}
#endif
