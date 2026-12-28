#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.LowLevel;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.5: still pictures for the store, 2560 x 1440, from the film camera of the trailer (V030Trailer.cs, V040TrailerPit.cs; both stay as they are).
    /// While a shot of the shot list rolls, every n-th picture is drawn once more, large (twice the size with 4x MSAA, halved), and saved as PNG. Nothing is added to it.
    ///   -executeMethod Ashfall.Editor.Playable.V030Trailer.RunStore -trailerShots shots.json -trailerOut dir [-storeFilm Run] [-storeEvery 15] [-storeWide 2560]
    /// tools/speed-store/shots.sh runs this. Never in a build.
    /// </summary>
    public static partial class V030Trailer
    {
        const string StoreKey = "Speed.V055StoreShots";
        struct StoreLate { }
        static RenderTexture storeBig, storeSmall; static Texture2D storeCopy; static int storeEvery, storeWide, storeLast; static string storeId = "";

        public static void RunStore()
        {
            int n; string every = R23PlayableBuild.Argument("-storeEvery"), wide = R23PlayableBuild.Argument("-storeWide");
            SessionState.SetInt(StoreKey + ".every", int.TryParse(every, out n) ? n : 15); SessionState.SetInt(StoreKey + ".wide", int.TryParse(wide, out n) ? n : 2560); SessionState.SetBool(StoreKey, true);
            if (R23PlayableBuild.Argument("-storeFilm") == "Run") Run(); else RunPit();
        }

        [InitializeOnLoadMethod]
        static void StoreWatch()
        {
            EditorApplication.playModeStateChanged += state =>
            {
                if (!SessionState.GetBool(StoreKey, false)) return;
                if (state == PlayModeStateChange.EnteredPlayMode) { storeEvery = Mathf.Max(1, SessionState.GetInt(StoreKey + ".every", 15)); storeWide = SessionState.GetInt(StoreKey + ".wide", 2560); storeLast = -1; EditorApplication.update += StoreHook; }
                if (state == PlayModeStateChange.ExitingPlayMode) { EditorApplication.update -= StoreHook; SessionState.SetBool(StoreKey, false); }
            };
        }

        /// <summary>Always the last step of a frame: after the film's own picture, whichever film runs.</summary>
        static void StoreHook()
        {
            var root = PlayerLoop.GetCurrentPlayerLoop(); var phases = root.subSystemList; if (phases == null) return;
            for (int i = 0; i < phases.Length; i++)
            {
                if (phases[i].type != typeof(UnityEngine.PlayerLoop.PostLateUpdate)) continue; var list = new List<PlayerLoopSystem>(phases[i].subSystemList ?? new PlayerLoopSystem[0]); if (list.Count > 0 && list[list.Count - 1].type == typeof(StoreLate)) return;
                list.RemoveAll(x => x.type == typeof(StoreLate)); list.Add(new PlayerLoopSystem { type = typeof(StoreLate), updateDelegate = StoreStill }); phases[i].subSystemList = list.ToArray();
            }
            root.subSystemList = phases; PlayerLoop.SetPlayerLoop(root);
        }

        static void StoreStill()
        {
            if (!rolling || !live || film == null || shot == null || eye == null) return; int at = frame - 1; if (at < 0 || at % storeEvery != 0 || at == storeLast && storeId == shot.id) return; storeLast = at; storeId = shot.id;
            int w = storeWide, h = w * 9 / 16; if (storeBig == null)
            {
                storeBig = new RenderTexture(w * 2, h * 2, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4, name = "Store large" }; storeBig.Create();
                storeSmall = new RenderTexture(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { name = "Store" }; storeSmall.Create(); storeCopy = new Texture2D(w, h, TextureFormat.RGB24, false);
            }
            Darken(); var was = RenderTexture.active;
            try
            {
                if (pit == null) Present(eye.transform.position); eye.targetTexture = storeBig; eye.Render(); Graphics.Blit(storeBig, storeSmall); RenderTexture.active = storeSmall; storeCopy.ReadPixels(new Rect(0, 0, w, h), 0, 0, false);
                File.WriteAllBytes(Path.Combine(folder, shot.id + "." + at.ToString("0000") + ".png"), storeCopy.EncodeToPNG());
            }
            finally { RenderTexture.active = was; eye.targetTexture = null; foreach (var r in dark) if (r != null) r.forceRenderingOff = false; dark.Clear(); }
        }
    }
}
#endif
