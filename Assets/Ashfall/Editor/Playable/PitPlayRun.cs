#if UNITY_EDITOR
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>THE PIT in the real game scene with a headset made of code: tools/speed-pit/play.sh &lt;name&gt; "tour; floor slug=lost-and-found".</summary>
    [InitializeOnLoad]
    public static class PitPlayRun
    {
        const string Key = "Speed.PitPlay";
        static PitPlayRun() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            EditorSceneManager.OpenScene(R23PlayableBuild.ScenePath); R23PlayableBuild.Xr().InitManagerOnStart = false; SessionState.SetString(Key, R23PlayableBuild.Argument("-pitPlay")); SessionState.SetString(Key + ".out", R23PlayableBuild.Argument("-pitOut")); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            string jobs = SessionState.GetString(Key, ""), folder = SessionState.GetString(Key + ".out", "/tmp"); if (jobs == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode)
            {
                string root = Path.Combine(folder, "progress-root"); if (Directory.Exists(root)) Directory.Delete(root, true); Directory.CreateDirectory(root); ProgressionRuntime.RootOverride = root; ProgressionRuntime.Reset();
                PitTest.Smoke(jobs, folder, pass => { SessionState.SetBool(Key + ".pass", pass); Debug.Log(pass ? "PIT SMOKE PASS" : "PIT SMOKE FAIL"); EditorApplication.isPlaying = false; });
            }
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
    }
}
#endif
