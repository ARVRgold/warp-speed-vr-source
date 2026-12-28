#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Ashfall.Integration.Playable;
using UnityEditor;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Draws every converted picture (tools/pack-pictures.py) and its original through the graphics card, large and small, and compares.
    /// -pictures list.txt (name TAB converted file) -picturesOut folder [-picturesEvery 1]
    /// </summary>
    public static class V052PictureCheck
    {
        public static void Run()
        {
            int code = 1; try
            {
                string root = Application.streamingAssetsPath + "/PlayableR23/", outDir = R23PlayableBuild.Argument("-picturesOut"); int every = int.Parse(R23PlayableBuild.Argument("-picturesEvery", "1")); Directory.CreateDirectory(outDir);
                var rows = File.ReadAllLines(R23PlayableBuild.Argument("-pictures")).Where((x, i) => i % every == 0).Select(x => x.Split('\t')).ToList(); var text = new StringBuilder(); var worst = new List<KeyValuePair<double, string>>(); int bad = 0;
                foreach (var row in rows)
                {
                    var was = new Texture2D(2, 2, TextureFormat.RGBA32, true, false); var now = new Texture2D(2, 2, TextureFormat.RGBA32, true, false); byte[] bytes = File.ReadAllBytes(row[1]);
                    if (!PackedPicture.Is(bytes) || !PackedPicture.Load(was, File.ReadAllBytes(root + row[0]), false) || !PackedPicture.Load(now, bytes, true)) { bad++; text.AppendLine("CANNOT LOAD " + row[0]); continue; }
                    if (was.width != now.width || was.height != now.height || was.mipmapCount != now.mipmapCount) { bad++; text.AppendLine("SIZE " + row[0] + " " + was.width + "x" + was.height + "/" + was.mipmapCount + " and " + now.width + "x" + now.height + "/" + now.mipmapCount); }
                    double full = Compare(was, now, was.width, was.height), small = Compare(was, now, Mathf.Max(1, was.width / 8), Mathf.Max(1, was.height / 8)); double least = Math.Min(full, small); worst.Add(new KeyValuePair<double, string>(least, row[0])); if (least < 34) bad++;
                    text.AppendLine(row[0] + "\t" + now.graphicsFormat + "\t" + full.ToString("0.0") + "\t" + small.ToString("0.0")); UnityEngine.Object.DestroyImmediate(was); UnityEngine.Object.DestroyImmediate(now);
                }
                worst.Sort((a, b) => a.Key.CompareTo(b.Key)); string said = rows.Count + " pictures drawn, " + bad + " bad; worst: " + string.Join(", ", worst.Take(12).Select(x => x.Value + " " + x.Key.ToString("0.0") + " dB")) + "; middle " + worst[worst.Count / 2].Key.ToString("0.0") + " dB";
                File.WriteAllText(outDir + "/report.txt", said + "\n" + text); Debug.Log("PICTURES " + said); code = bad == 0 ? 0 : 2;
            }
            catch (Exception e) { Debug.LogException(e); }
            EditorApplication.Exit(code);
        }
        // Both drawn at this size by the graphics card, which picks the level itself; colors count where the picture is not see-through.
        static double Compare(Texture was, Texture now, int w, int h)
        {
            var a = Drawn(was, w, h); var b = Drawn(now, w, h); double color = 0, alpha = 0; long seen = 0;
            for (int i = 0; i < a.Length; i++) { double d = a[i].a - b[i].a; alpha += d * d; if (a[i].a == 0) continue; seen++; double x = a[i].r - b[i].r, y = a[i].g - b[i].g, z = a[i].b - b[i].b; color += (x * x + y * y + z * z) / 3; }
            double worse = Math.Max(alpha / a.Length, seen == 0 ? 0 : color / seen); return worse < 1e-9 ? 99 : 10 * Math.Log10(65025 / worse);
        }
        static Color32[] Drawn(Texture t, int w, int h)
        {
            var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32); Graphics.Blit(t, rt); var keep = RenderTexture.active; RenderTexture.active = rt; var read = new Texture2D(w, h, TextureFormat.RGBA32, false); read.ReadPixels(new Rect(0, 0, w, h), 0, 0); RenderTexture.active = keep; RenderTexture.ReleaseTemporary(rt); var p = read.GetPixels32(); UnityEngine.Object.DestroyImmediate(read); return p;
        }
    }
}
#endif
