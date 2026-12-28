#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.3.0: every baked glider with all five rival stickers on, from the three places people see it: hanging under it,
    /// chasing it, and beside it. Run: -executeMethod Ashfall.Editor.Playable.V030GliderBench.Run -gliderOutput &lt;dir&gt; [-gliderStickers 31]
    /// </summary>
    public static class V030GliderBench
    {
        static readonly string[] Kinds = { "switchblade", "sledgehammer", "baton", "amp_stack", "mic_stand", "flight_case", "silver_service", "loud_web", "umbrella_riot" };

        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-gliderOutput"); if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-gliderOutput <dir> required"); Directory.CreateDirectory(output);
            int mask; if (!int.TryParse(R23PlayableBuild.Argument("-gliderStickers") ?? "31", out mask)) mask = 31; int bad = 0;
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(.42f, .40f, .48f);
            var sun = new GameObject("Sun").AddComponent<Light>(); sun.type = LightType.Directional; sun.intensity = 1.15f; sun.color = new Color(1f, .93f, .84f); sun.transform.rotation = Quaternion.Euler(48f, -32f, 0f);
            var camera = new GameObject("Bench camera").AddComponent<Camera>(); camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = new Color(.10f, .09f, .15f); camera.nearClipPlane = .02f; camera.fieldOfView = 62f; camera.aspect = 1.5f; camera.enabled = false;
            foreach (string id in Kinds)
            {
                var stand = new GameObject("Stand " + id).transform; SpeedGliderRig rig;
                if (!SpeedGliderModels.TryCreate(id, stand, null, out rig)) { Debug.LogError("GLIDER BENCH " + id + " did not load"); bad++; UnityEngine.Object.DestroyImmediate(stand.gameObject); continue; }
                rig.SetActive(true); rig.Pose(1f, 0f, .4f, 1f); rig.Fade(1f);
                var stuck = SpeedGliderStickers.Dress(id, mask, rig.Wing(1), rig.Wing(-1)); int want = 0; for (int i = 0; i < 5; i++) if ((mask >> i & 1) != 0) want += 2;
                if (stuck.Count != want) { Debug.LogError("GLIDER BENCH " + id + " has " + stuck.Count + " stickers, not " + want); bad++; }
                Shot(camera, new Vector3(0f, -.95f, -.75f), new Vector3(0f, 0f, .15f), output, id + "-under");
                Shot(camera, new Vector3(0f, 1.05f, -1.9f), new Vector3(0f, 0f, .1f), output, id + "-chase");
                Shot(camera, new Vector3(1.7f, .7f, -1.1f), new Vector3(.2f, 0f, .05f), output, id + "-side");
                UnityEngine.Object.DestroyImmediate(stand.gameObject);
            }
            Debug.Log("GLIDER BENCH " + (bad == 0 ? "PASS" : "FAIL " + bad)); EditorApplication.Exit(bad == 0 ? 0 : 2);
        }

        static void Shot(Camera camera, Vector3 from, Vector3 at, string output, string name)
        {
            camera.transform.SetPositionAndRotation(from, Quaternion.LookRotation(at - from)); var rt = new RenderTexture(1200, 800, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 }; var was = RenderTexture.active;
            camera.targetTexture = rt; camera.Render(); RenderTexture.active = rt; var pixels = new Texture2D(1200, 800, TextureFormat.RGB24, false); pixels.ReadPixels(new Rect(0, 0, 1200, 800), 0, 0); pixels.Apply();
            File.WriteAllBytes(Path.Combine(output, name + ".png"), pixels.EncodeToPNG()); RenderTexture.active = was; camera.targetTexture = null; UnityEngine.Object.DestroyImmediate(rt); UnityEngine.Object.DestroyImmediate(pixels);
        }
    }
}
#endif
