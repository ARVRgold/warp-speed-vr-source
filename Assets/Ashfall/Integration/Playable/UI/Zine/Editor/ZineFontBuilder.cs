#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using System.Text;
using TMPro;
using UnityEditor;
using UnityEngine;
using UnityEngine.TextCore.LowLevel;

namespace Ashfall.Integration.Playable.UI.Zine.Editor
{
    /// <summary>
    /// 0.2.0 UI step 1: imports the TextMeshPro essentials (TMP Settings + SDF shaders) and bakes the CUT &amp; PASTE
    /// font assets into UI/Zine/Resources/Zine, non-interactively. Run in batch mode:
    ///   tools/unity.sh -executeMethod Ashfall.Integration.Playable.UI.Zine.Editor.ZineFontBuilder.Run -zineFontReport &lt;file&gt;
    /// Static atlases (no runtime font file in the build), SDF AA, one material per font for world text (depth tested)
    /// and one HUD material per font (TextMeshPro/Mobile/Distance Field Overlay, ZTest always) for the head-locked band.
    /// </summary>
    public static class ZineFontBuilder
    {
        const string Root = "Assets/Ashfall/Integration/Playable/UI/Zine";
        const string Output = Root + "/Resources/Zine";
        const string Essentials = "Packages/com.unity.ugui/Package Resources/TMP Essential Resources.unitypackage";

        struct Spec { public string File, Asset; public int Sampling, Padding, Atlas; public bool Latin1; }

        static readonly Spec[] Specs =
        {
            new Spec { File = "Anton-Regular.ttf", Asset = ZineFonts.Anton, Sampling = 96, Padding = 10, Atlas = 2048, Latin1 = true },
            new Spec { File = "BarlowCondensed-Medium.ttf", Asset = ZineFonts.BarlowMedium, Sampling = 90, Padding = 9, Atlas = 2048, Latin1 = true },
            new Spec { File = "BarlowCondensed-SemiBold.ttf", Asset = ZineFonts.BarlowSemiBold, Sampling = 90, Padding = 9, Atlas = 2048, Latin1 = true },
            new Spec { File = "BarlowCondensed-Bold.ttf", Asset = ZineFonts.BarlowBold, Sampling = 90, Padding = 9, Atlas = 2048, Latin1 = true },
            // Scrawls only (objectives, map notes): ASCII and a few marks are enough.
            new Spec { File = "PermanentMarker-Regular.ttf", Asset = ZineFonts.Marker, Sampling = 80, Padding = 8, Atlas = 1024, Latin1 = false },
        };

        const string Extras = "·×—–…‘’“”•▲▼✓";

        public static void Run()
        {
            var report = new StringBuilder();
            try
            {
                Build(report);
                Write(report.ToString());
                EditorApplication.Exit(0);
            }
            catch (Exception e)
            {
                report.AppendLine("FAILED: " + e);
                Write(report.ToString());
                Debug.LogException(e);
                EditorApplication.Exit(2);
            }
        }

        static void Write(string text)
        {
            string path = R23Argument("-zineFontReport");
            if (!string.IsNullOrEmpty(path)) File.WriteAllText(path, text);
            Debug.Log("ZineFontBuilder\n" + text);
        }

        static string R23Argument(string name)
        {
            var args = Environment.GetCommandLineArgs();
            for (int i = 0; i < args.Length - 1; i++) if (args[i] == name) return args[i + 1];
            return null;
        }

        static void Build(StringBuilder report)
        {
            if (AssetDatabase.FindAssets("t:TMP_Settings").Length == 0)
            {
                // Package.Import defers to the next editor tick in batch mode, so unpack the bundled .unitypackage
                // (a gzip tar of guid/asset, guid/asset.meta, guid/pathname) directly, keeping TMP's own GUIDs.
                int files = ExtractUnityPackage(Path.GetFullPath(Essentials));
                AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
                report.AppendLine("Imported TMP Essential Resources (" + files + " entries).");
            }
            else report.AppendLine("TMP Essential Resources already present.");
            if (AssetDatabase.FindAssets("t:TMP_Settings").Length == 0) throw new InvalidOperationException("TMP Settings missing after import");

            Shader world = Shader.Find("TextMeshPro/Mobile/Distance Field");
            Shader overlay = Shader.Find("TextMeshPro/Mobile/Distance Field Overlay");
            if (world == null || overlay == null) throw new InvalidOperationException("TMP mobile SDF shaders missing");

            if (!AssetDatabase.IsValidFolder(Output)) throw new InvalidOperationException("Missing " + Output);
            var chars = new StringBuilder();
            TMP_FontAsset anton = null;
            foreach (var spec in Specs)
            {
                chars.Length = 0;
                for (int c = 0x20; c < 0x7f; c++) chars.Append((char)c);
                if (spec.Latin1) for (int c = 0xa0; c <= 0xff; c++) chars.Append((char)c);
                chars.Append(Extras);
                string assetPath = Output + "/" + spec.Asset + ".asset";
                if (AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(assetPath) != null) AssetDatabase.DeleteAsset(assetPath);
                var font = AssetDatabase.LoadAssetAtPath<Font>(Root + "/Fonts/" + spec.File);
                if (font == null) throw new InvalidOperationException("Font file not imported: " + spec.File);
                var asset = TMP_FontAsset.CreateFontAsset(font, spec.Sampling, spec.Padding, GlyphRenderMode.SDFAA, spec.Atlas, spec.Atlas, AtlasPopulationMode.Dynamic, false);
                if (asset == null) throw new InvalidOperationException("CreateFontAsset failed: " + spec.File);
                asset.name = spec.Asset;
                string missing;
                asset.TryAddCharacters(chars.ToString(), out missing);
                asset.atlasPopulationMode = AtlasPopulationMode.Static;
                AssetDatabase.CreateAsset(asset, assetPath);
                var atlas = asset.atlasTexture;
                atlas.name = spec.Asset + " Atlas";
                AssetDatabase.AddObjectToAsset(atlas, asset);
                var material = asset.material;
                material.shader = world;
                material.name = spec.Asset + " Material";
                material.SetTexture(ShaderUtilities.ID_MainTex, atlas);
                AssetDatabase.AddObjectToAsset(material, asset);
                EditorUtility.SetDirty(asset);

                string hudPath = Output + "/" + spec.Asset + ZineFonts.HudSuffix + ".mat";
                if (AssetDatabase.LoadAssetAtPath<Material>(hudPath) != null) AssetDatabase.DeleteAsset(hudPath);
                var hud = new Material(material) { name = spec.Asset + ZineFonts.HudSuffix, shader = overlay };
                hud.SetTexture(ShaderUtilities.ID_MainTex, atlas);
                AssetDatabase.CreateAsset(hud, hudPath);

                int glyphs = asset.characterTable.Count;
                report.AppendLine(spec.Asset + ": " + glyphs + " characters, atlas " + atlas.width + "x" + atlas.height + " " + atlas.format +
                    ", sampling " + spec.Sampling + " pt, padding " + spec.Padding + (string.IsNullOrEmpty(missing) ? "" : ", not in font: " + Codes(missing)));
                if (spec.Asset == ZineFonts.Anton) anton = asset;
            }
            AssetDatabase.SaveAssets();
            // Barlow Condensed has no triangles; Anton supplies them.
            foreach (var name in new[] { ZineFonts.BarlowMedium, ZineFonts.BarlowSemiBold, ZineFonts.BarlowBold, ZineFonts.Marker })
            {
                var asset = AssetDatabase.LoadAssetAtPath<TMP_FontAsset>(Output + "/" + name + ".asset");
                asset.fallbackFontAssetTable = new System.Collections.Generic.List<TMP_FontAsset> { anton };
                EditorUtility.SetDirty(asset);
            }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            foreach (var spec in Specs)
            {
                var check = Resources.Load<TMP_FontAsset>("Zine/" + spec.Asset);
                if (check == null || check.atlasTexture == null || check.material == null) throw new InvalidOperationException("Reload failed: " + spec.Asset);
                if (check.sourceFontFile != null) throw new InvalidOperationException("Static asset still references its font file: " + spec.Asset);
            }
            report.AppendLine("Reload check PASS (static, no runtime font file reference).");
        }

        static int ExtractUnityPackage(string package)
        {
            var entries = new System.Collections.Generic.Dictionary<string, System.Collections.Generic.Dictionary<string, byte[]>>();
            using (var gz = new System.IO.Compression.GZipStream(File.OpenRead(package), System.IO.Compression.CompressionMode.Decompress))
            {
                var header = new byte[512];
                while (ReadFull(gz, header) == 512)
                {
                    string name = Encoding.ASCII.GetString(header, 0, 100).TrimEnd('\0');
                    if (name.Length == 0) break;
                    string prefix = Encoding.ASCII.GetString(header, 345, 155).TrimEnd('\0');
                    if (prefix.Length > 0 && Encoding.ASCII.GetString(header, 257, 5) == "ustar") name = prefix + "/" + name;
                    long size = Convert.ToInt64(Encoding.ASCII.GetString(header, 124, 12).Trim('\0', ' '), 8);
                    var data = new byte[size];
                    if (ReadFull(gz, data) != size) throw new IOException("Truncated " + package);
                    long pad = (512 - size % 512) % 512;
                    if (pad > 0) ReadFull(gz, new byte[pad]);
                    if (name.StartsWith("./")) name = name.Substring(2);
                    int slash = name.IndexOf('/');
                    if (header[156] == (byte)'5' || slash < 0) continue;
                    string guid = name.Substring(0, slash), part = name.Substring(slash + 1);
                    if (!entries.ContainsKey(guid)) entries[guid] = new System.Collections.Generic.Dictionary<string, byte[]>();
                    entries[guid][part] = data;
                }
            }
            int count = 0;
            string project = Path.GetFullPath(".");
            foreach (var e in entries.Values)
            {
                byte[] pathBytes;
                if (!e.TryGetValue("pathname", out pathBytes)) continue;
                string path = Encoding.UTF8.GetString(pathBytes).Split('\n')[0].Trim();
                if (!path.StartsWith("Assets/")) continue;
                string dest = Path.Combine(project, path);
                byte[] asset, meta;
                if (e.TryGetValue("asset", out asset)) { Directory.CreateDirectory(Path.GetDirectoryName(dest)); File.WriteAllBytes(dest, asset); }
                else Directory.CreateDirectory(dest);
                if (e.TryGetValue("asset.meta", out meta)) File.WriteAllBytes(dest + ".meta", meta);
                count++;
            }
            return count;
        }

        static int ReadFull(Stream s, byte[] buffer)
        {
            int total = 0, n;
            while (total < buffer.Length && (n = s.Read(buffer, total, buffer.Length - total)) > 0) total += n;
            return total;
        }

        static string Codes(string s)
        {
            var b = new StringBuilder();
            foreach (char c in s) b.Append("U+").Append(((int)c).ToString("X4")).Append(' ');
            return b.ToString().Trim();
        }
    }
}
#endif
