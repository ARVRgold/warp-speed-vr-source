#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.2.1 (assignment 7): renders the two red-dot windows (R23ReflexReticle, R27ReflexGlass) the way the eye sees them through
    /// the sight: window 0.28 m from the eye, bore target 100 m ahead. Headset scale is 25 px per degree (Quest 3 centre), plus a
    /// 4x zoom, a dark and a bright background, and an eye moved 2 cm sideways (the dot must stay on the bore target).
    /// Usage: -executeMethod Ashfall.Editor.Playable.V021ReticleCapture.Run -reticleOutput &lt;dir&gt;
    /// </summary>
    public static class V021ReticleCapture
    {
        public static void Run()
        {
            string output = R23PlayableBuild.Argument("-reticleOutput");
            if (string.IsNullOrEmpty(output)) throw new InvalidOperationException("-reticleOutput <dir> required");
            Directory.CreateDirectory(output);
            int code = 0;
            try
            {
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var camGo = new GameObject("Eye");
                var eye = camGo.AddComponent<Camera>();
                eye.nearClipPlane = .01f; eye.farClipPlane = 500f; eye.clearFlags = CameraClearFlags.SolidColor;
                var backdrop = GameObject.CreatePrimitive(PrimitiveType.Quad);
                backdrop.transform.position = new Vector3(0, 0, 30); backdrop.transform.localScale = new Vector3(80, 80, 1);
                var backMat = new Material(Shader.Find("Universal Render Pipeline/Unlit"));
                backdrop.GetComponent<Renderer>().sharedMaterial = backMat;
                var target = GameObject.CreatePrimitive(PrimitiveType.Quad); // a 0.5 m dark plate at 30 m marks the bore line
                target.transform.position = new Vector3(0, 0, 29.9f); target.transform.localScale = new Vector3(.5f, .5f, 1);
                var targetMat = new Material(Shader.Find("Universal Render Pipeline/Unlit")); targetMat.SetColor("_BaseColor", new Color(.08f, .08f, .09f));
                target.GetComponent<Renderer>().sharedMaterial = targetMat;
                var report = new System.Text.StringBuilder();
                foreach (var shaderName in new[] { "R23ReflexReticle", "R27ReflexGlass" })
                {
                    var shader = Resources.Load<Shader>(shaderName);
                    if (shader == null || !shader.isSupported) { report.AppendLine("FAIL shader " + shaderName + " missing/unsupported"); code = 2; continue; }
                    var mat = new Material(shader);
                    if (mat.HasProperty("_GlassOpacity")) mat.SetFloat("_GlassOpacity", .045f);
                    var window = GameObject.CreatePrimitive(PrimitiveType.Quad);
                    window.name = shaderName + " window";
                    window.transform.position = new Vector3(0, 0, .28f); window.transform.localScale = new Vector3(.055f, .05f, 1);
                    window.GetComponent<Renderer>().sharedMaterial = mat;
                    // Aim from the bore: muzzle under the window, target straight ahead (as R23ReflexOptic.SetAimTarget).
                    mat.SetVector("_AimTarget", new Vector3(0, 0, 100f));
                    foreach (var bg in new[] { ("dark", new Color(.13f, .12f, .14f)), ("bright", new Color(.86f, .86f, .82f)) })
                    {
                        backMat.SetColor("_BaseColor", bg.Item2); eye.backgroundColor = bg.Item2;
                        foreach (var view in new[] { ("headset", 32f, 0f), ("zoom4x", 8f, 0f), ("eye-2cm", 32f, .02f) })
                        {
                            eye.fieldOfView = view.Item2;
                            eye.transform.SetPositionAndRotation(new Vector3(view.Item3, 0, 0), Quaternion.identity);
                            string file = Path.Combine(output, shaderName + "-" + bg.Item1 + "-" + view.Item1 + ".png");
                            V020ZineGalleryCapture.Save(eye, file, 800, 800);
                            report.AppendLine("ok   " + Path.GetFileName(file));
                        }
                    }
                    UnityEngine.Object.DestroyImmediate(window);
                }
                File.WriteAllText(Path.Combine(output, "report.txt"), report.ToString());
            }
            catch (Exception e) { File.WriteAllText(Path.Combine(output, "error.txt"), e.ToString()); code = 3; }
            EditorApplication.Exit(code);
        }
    }
}
#endif
