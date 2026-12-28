#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Speed.Pit;

namespace Ashfall.Editor.Playable
{
    /// <summary>THE PIT's laboratory in an empty scene: -executeMethod Ashfall.Editor.Playable.PitLabRun.Run -pitLab "job; job" -pitOut folder (tools/speed-pit/lab.sh).</summary>
    [InitializeOnLoad]
    public static class PitLabRun
    {
        const string Key = "Speed.PitLab";
        static PitLabRun() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene); R23PlayableBuild.Xr().InitManagerOnStart = false; SessionState.SetString(Key, R23PlayableBuild.Argument("-pitLab")); SessionState.SetString(Key + ".out", R23PlayableBuild.Argument("-pitOut")); SessionState.SetBool(Key + ".pass", false); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            string jobs = SessionState.GetString(Key, ""); if (jobs == "") return;
            if (state == PlayModeStateChange.EnteredPlayMode) PitTest.Lab(jobs, SessionState.GetString(Key + ".out", "/tmp"), pass => { SessionState.SetBool(Key + ".pass", pass); Debug.Log(pass ? "PIT LAB PASS" : "PIT LAB FAIL"); EditorApplication.isPlaying = false; });
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); R23PlayableBuild.Xr().InitManagerOnStart = true; EditorApplication.Exit(SessionState.GetBool(Key + ".pass", false) ? 0 : 2); }
        }
    }
}
#endif
