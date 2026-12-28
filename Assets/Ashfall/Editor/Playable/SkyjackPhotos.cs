#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEngine;
using UnityEditor;
using UnityEditor.SceneManagement;
using Ashfall.Integration.Playable.Speed;

namespace Ashfall.Editor.Playable
{
    // ENCORE photo tool: builds the race course in an empty scene (no game loop) and renders preset shots.
    // tools/skyjack-photos.sh <preset> <output dir> [name:ex,ey,ez:tx,ty,tz ...]
    // Presets: guitar drums horn keys piano organ harp arena gates rivals all. Positions are race-root local.
    public static class SkyjackPhotos
    {
        public static void Run()
        {
            int code = 2;
            try
            {
                string output = R23PlayableBuild.Argument("-skyjackOutput");
                string preset = R23PlayableBuild.Argument("-skyjackPreset", "all");
                if (string.IsNullOrEmpty(output)) throw new Exception("Missing -skyjackOutput");
                Directory.CreateDirectory(output);
                EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
                var preview = SkyjackPreview.Build(out string report);
                Debug.Log(report);
                File.WriteAllText(Path.Combine(output, "stats.txt"), report);
                var shots = SkyjackPreview.Shots(preset);
                var args = Environment.GetCommandLineArgs();
                for (int i = 0; i < args.Length - 1; i++)
                    if (args[i] == "-skyjackShot") shots.Add(Parse(args[i + 1]));
                if (shots.Count == 0) throw new Exception("No shots for preset " + preset);
                foreach (var shot in shots) Capture(preview, output, shot);
                Debug.Log("SKYJACK PHOTOS PASS " + shots.Count + " shots in " + output);
                code = 0;
            }
            catch (Exception e) { Debug.LogException(e); }
            EditorApplication.Exit(code);
        }

        static SkyjackPreview.Shot Parse(string text)
        {
            var part = text.Split(':');
            if (part.Length != 3) throw new Exception("Shot must be name:ex,ey,ez:tx,ty,tz, got " + text);
            return new SkyjackPreview.Shot { Name = part[0], Eye = Vec(part[1]), Target = Vec(part[2]) };
        }

        static Vector3 Vec(string text)
        {
            var c = text.Split(',');
            float F(int i) => float.Parse(c[i], CultureInfo.InvariantCulture);
            return new Vector3(F(0), F(1), F(2));
        }

        static void Capture(GameObject preview, string output, SkyjackPreview.Shot shot)
        {
            SkyjackPreview.FollowSky(preview, shot.Eye);
            Vector3 root = preview.transform.position;
            var camera = new GameObject("Skyjack photo").AddComponent<Camera>();
            Vector3 dir = shot.Target - shot.Eye;
            camera.transform.SetPositionAndRotation(root + shot.Eye, Quaternion.LookRotation(dir.sqrMagnitude > 1e-4f ? dir : Vector3.forward));
            camera.fieldOfView = 76; camera.nearClipPlane = .04f; camera.farClipPlane = 1150;
            camera.clearFlags = CameraClearFlags.SolidColor; camera.backgroundColor = Color.magenta;
            var rt = RenderTexture.GetTemporary(1280, 800, 24);
            var prev = RenderTexture.active;
            camera.targetTexture = rt;
            camera.Render();
            RenderTexture.active = rt;
            var pixels = new Texture2D(rt.width, rt.height, TextureFormat.RGB24, false);
            pixels.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0); pixels.Apply();
            File.WriteAllBytes(Path.Combine(output, shot.Name + ".png"), pixels.EncodeToPNG());
            RenderTexture.active = prev; camera.targetTexture = null; RenderTexture.ReleaseTemporary(rt);
            UnityEngine.Object.DestroyImmediate(pixels); UnityEngine.Object.DestroyImmediate(camera.gameObject);
        }
    }
}
#endif
