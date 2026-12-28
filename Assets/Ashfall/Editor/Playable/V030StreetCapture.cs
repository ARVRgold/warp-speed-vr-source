#if UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using Ashfall.Integration.Playable.Lobby;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Ashfall.Editor.Playable
{
    /// <summary>Pictures of the home street without starting the game: -executeMethod Ashfall.Editor.Playable.V030StreetCapture.Run -streetOutput DIR [-streetPosters all].</summary>
    public static class V030StreetCapture
    {
        public static void Run()
        {
            string output = Arg("-streetOutput"); bool all = Arg("-streetPosters") == "all"; Directory.CreateDirectory(output); int exit = 0;
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var eye = new GameObject("Eye").AddComponent<Camera>(); eye.transform.position = new Vector3(0, 1.66f, -3.8f); eye.nearClipPlane = .05f; eye.farClipPlane = 300f; eye.clearFlags = CameraClearFlags.Skybox;
                eye.GetUniversalAdditionalCameraData().antialiasing = AntialiasingMode.None; eye.allowMSAA = true;
                var street = new GameObject("Street").AddComponent<SpeedStreet>(); var steps = street.Build(eye.transform); while (steps.MoveNext()) { var ask = steps.Current as ResourceRequest; if (ask != null && ask.asset == null) break; }
                if (!street.Built) throw new Exception("street not built: " + street.Failure);
                if (all) street.PasteAll();
                RenderSettings.skybox = street.Sky; RenderSettings.fog = false;
                Shot(eye, output, "01-ahead", 0, 0); Shot(eye, output, "02-ahead-up", 0, 22); Shot(eye, output, "03-left", -72, 8); Shot(eye, output, "04-right", 72, 8); Shot(eye, output, "05-behind", 180, 6); Shot(eye, output, "06-left-front", -42, 14); Shot(eye, output, "07-ground", 0, -42);
            }
            catch (Exception e) { Debug.LogException(e); File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); exit = 1; }
            EditorApplication.Exit(exit);
        }
        static void Shot(Camera eye, string output, string name, float yaw, float up)
        {
            eye.transform.rotation = Quaternion.Euler(-up, yaw, 0); eye.fieldOfView = 80f; var target = new RenderTexture(1500, 1200, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4 }; var ask = new UniversalRenderPipeline.SingleCameraRequest { destination = target };
            RenderPipeline.SubmitRenderRequest(eye, ask); RenderPipeline.SubmitRenderRequest(eye, ask);
            var resolved = RenderTexture.GetTemporary(1500, 1200, 0, RenderTextureFormat.ARGB32); Graphics.Blit(target, resolved); RenderTexture.active = resolved; var picture = new Texture2D(1500, 1200, TextureFormat.RGB24, false); picture.ReadPixels(new Rect(0, 0, 1500, 1200), 0, 0); picture.Apply();
            RenderTexture.active = null; RenderTexture.ReleaseTemporary(resolved); target.Release(); File.WriteAllBytes(Path.Combine(output, name + ".jpg"), picture.EncodeToJPG(88));
        }
        static string Arg(string key) { var a = Environment.GetCommandLineArgs(); for (int i = 0; i + 1 < a.Length; i++) if (a[i] == key) return a[i + 1]; return ""; }
    }
}
#endif
