#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using Ashfall.Integration.Playable.HandsWeapons;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>0.4.1: pictures of sights and of the held-A wheel. -executeMethod Ashfall.Editor.Playable.V041WeaponLookRun.Run -look sights,wheel -lookOutput &lt;dir&gt; [-lookOnly mk18+akm]</summary>
    [InitializeOnLoad]
    public static class V041WeaponLookRun
    {
        const string Key = "WarpSpeed.V041WeaponLook"; static readonly Stack<IEnumerator> stack = new Stack<IEnumerator>();
        static V041WeaponLookRun() { EditorApplication.playModeStateChanged += Changed; }
        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-lookOutput"); if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-lookOutput <dir> required"); Directory.CreateDirectory(output);
            foreach (var f in new[] { "report.txt", "error.txt" }) File.Delete(Path.Combine(output, f)); EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); SessionState.SetString(Key, output); SessionState.SetString(Key + "Jobs", R23PlayableBuild.Argument("-look") ?? "sights"); SessionState.SetString(Key + "Only", R23PlayableBuild.Argument("-lookOnly") ?? ""); EditorApplication.isPlaying = true;
        }
        static void Changed(PlayModeStateChange state)
        {
            string output = SessionState.GetString(Key, ""); if (output.Length == 0) return;
            if (state == PlayModeStateChange.EnteredPlayMode) { stack.Clear(); stack.Push(V041WeaponLook.Run(SessionState.GetString(Key + "Jobs", ""), output, SessionState.GetString(Key + "Only", ""))); EditorApplication.update += Step; }
            if (state == PlayModeStateChange.EnteredEditMode) { SessionState.EraseString(Key); EditorApplication.Exit(File.Exists(Path.Combine(output, "error.txt")) || V041WeaponLook.Failures > 0 ? 2 : 0); }
        }
        static AsyncOperation loading;
        static void Step()
        {
            string output = SessionState.GetString(Key, ""); bool more = false; if (loading != null && !loading.isDone) return; loading = null;
            try { while (stack.Count > 0) { var top = stack.Peek(); if (!top.MoveNext()) { stack.Pop(); continue; } if (top.Current is IEnumerator inner) { stack.Push(inner); continue; } loading = top.Current as AsyncOperation; more = true; break; } }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e + "\n" + V041WeaponLook.Report); more = false; }
            if (more) return; EditorApplication.update -= Step; stack.Clear(); File.WriteAllText(Path.Combine(output, "report.txt"), V041WeaponLook.Report.ToString()); EditorApplication.isPlaying = false;
        }
    }
}
#endif
