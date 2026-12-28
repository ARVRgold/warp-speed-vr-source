#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// Every painted gun ships twice: PNGs for a PC and one compressed file (.r26t) for the Quest, which never opens the PNGs. A Quest build
    /// leaves those PNGs out, about 370 MB. A skin whose compressed file is missing, or was made from other pictures, keeps its PNGs.
    /// </summary>
    public sealed class V030LeaveOutDesktopPaint : UnityEditor.Android.IPostGenerateGradleAndroidProject
    {
        [Serializable] sealed class Skin { public string id, albedo, surface, astc, proxy; public long[] crc; }
        [Serializable] sealed class Profile { public string id; public Skin[] skins; }
        [Serializable] sealed class Index { public Profile[] profiles; }

        public int callbackOrder { get { return 1010; } }

        public void OnPostGenerateGradleAndroidProject(string path)
        {
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallQuestBuild") < 0) return;
            string folder = Path.Combine(path, "src", "main", "assets", "PlayableR23", "WeaponSkins");
            if (Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallContentPacks") >= 0 && !Directory.Exists(folder)) return; // tools/build-packs.py leaves them out of the guns pack by the same rule
            if (!Directory.Exists(folder)) throw new DirectoryNotFoundException(folder);
            long bytes = 0; int gone = 0, kept = 0;
            foreach (string manifest in Directory.GetFiles(folder, "*.json"))
            {
                var index = JsonUtility.FromJson<Index>(File.ReadAllText(manifest)); if (index == null || index.profiles == null) continue;
                foreach (var profile in index.profiles) if (profile.skins != null) foreach (var skin in profile.skins)
                {
                    if (string.IsNullOrEmpty(skin.albedo) || string.IsNullOrEmpty(skin.surface)) continue;
                    if (!Complete(folder, skin)) { kept++; Debug.LogWarning("Quest build: " + profile.id + "/" + skin.id + " keeps its PNGs, the compressed file does not match"); continue; }
                    foreach (string name in new[] { skin.albedo, skin.surface }) { string file = Path.Combine(folder, name); if (!File.Exists(file)) continue; bytes += new FileInfo(file).Length; File.Delete(file); gone++; }
                }
            }
            Debug.Log("Quest build: left out " + gone + " PNGs of painted guns that only a PC opens (" + (bytes >> 20) + " MB), kept those of " + kept + " skins");
        }

        /// <summary>The compressed file and its small stand-in are there, and the file holds both pictures, made from exactly these PNGs.</summary>
        static bool Complete(string folder, Skin skin)
        {
            if (string.IsNullOrEmpty(skin.astc) || string.IsNullOrEmpty(skin.proxy) || skin.crc == null || skin.crc.Length != 2 || !File.Exists(Path.Combine(folder, skin.proxy))) return false;
            string file = Path.Combine(folder, skin.astc); if (!File.Exists(file)) return false;
            using (var reader = new BinaryReader(File.OpenRead(file)))
            {
                for (int kind = 0; kind < 2; kind++)
                {
                    if (reader.BaseStream.Length - reader.BaseStream.Position < 48) return false;
                    var head = reader.ReadBytes(48); if (head[0] != 'R' || head[1] != '2' || head[2] != '6' || head[3] != 'T') return false;
                    if (BitConverter.ToInt32(head, 4) != 1 || BitConverter.ToInt32(head, 8) != 0 || BitConverter.ToInt32(head, 40) != kind || BitConverter.ToUInt32(head, 36) != (uint)skin.crc[kind]) return false;
                    int size = BitConverter.ToInt32(head, 44); if (size <= 0 || reader.BaseStream.Position + size > reader.BaseStream.Length) return false; reader.BaseStream.Position += size;
                }
                return reader.BaseStream.Position == reader.BaseStream.Length;
            }
        }
    }
}
#endif
