#if UNITY_6000_0_OR_NEWER && DEVELOPMENT_BUILD && !UNITY_EDITOR
using System;
using System.Collections;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEngine.Profiling;

namespace Ashfall.Integration.Playable.Diagnostics
{
    /// <summary>
    /// Development builds only: records what the frames of a running game are spent on, for V052ProfileDump.
    /// -ashfallFilm folder -ashfallFilmAt 20,40 -ashfallFilmFor 3: seconds of play (in THE PIT or in a round) at which a recording starts, and how long each lasts.
    /// </summary>
    public sealed class V052Film : MonoBehaviour
    {
        string folder; float[] at; float length = 3f;
        static string Value(string name) { var all = Environment.GetCommandLineArgs(); int i = Array.IndexOf(all, name); return i >= 0 && i + 1 < all.Length ? all[i + 1] : null; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Ask()
        {
            string to = Value("-ashfallFilm"); if (to == null) return; var go = new GameObject("V052 film"); DontDestroyOnLoad(go); var film = go.AddComponent<V052Film>(); film.folder = to;
            film.at = Array.ConvertAll((Value("-ashfallFilmAt") ?? "20").Split(','), s => float.Parse(s, CultureInfo.InvariantCulture)); string span = Value("-ashfallFilmFor"); if (span != null) film.length = float.Parse(span, CultureInfo.InvariantCulture);
        }
        IEnumerator Start()
        {
            Directory.CreateDirectory(folder); R23PlayableLoop loop = null; while (loop == null) { yield return null; loop = FindAnyObjectByType<R23PlayableLoop>(); }
            float played = 0f; int next = 0;
            while (next < at.Length)
            {
                yield return null; if (loop.Pit != null || loop.MatchActive) played += Time.unscaledDeltaTime; if (played < at[next]) continue;
                Profiler.logFile = Path.Combine(folder, "film_" + at[next].ToString("0", CultureInfo.InvariantCulture) + ".raw"); Profiler.enableBinaryLog = true; Profiler.maxUsedMemory = 1 << 29; Profiler.enabled = true;
                float until = Time.realtimeSinceStartup + length; int frames = Time.frameCount; while (Time.realtimeSinceStartup < until) { played += Time.unscaledDeltaTime; yield return null; }
                Profiler.enabled = false; Profiler.enableBinaryLog = false; Profiler.logFile = ""; Debug.Log("V052 film at " + at[next] + " s: " + (Time.frameCount - frames) + " frames"); next++;
            }
        }
    }
}
#endif
