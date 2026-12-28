#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>
    /// 0.5.2: simpler versions of every gun for when it is small on screen. A gun has 13,000 to 84,000 triangles, and a match has dozens of them
    /// on the floor, each drawn twice (gun and rarity rim): up to 4 million triangles in one view. The engine picks the version by size on
    /// screen (Mesh LOD), by distances measured so that the two look the same in the headset. A gun in the hand or closer than 2.5 m is the full model
    /// as before. WeaponSkins/detail.bin is made by tools/gun-detail.py; a part without an entry, or whose size changed since, stays full.
    /// Blades, grenades, snacks and ammo boxes have their own beside their models (Fetch, Of); those get simpler from 1 m on, as they are small.
    /// </summary>
    public sealed class V052GunDetail
    {
        public const string File = "detail.bin";
        public const int Magic = 0x44323552; // "R52D"
        public struct Entry { public int Vertices, Indices, At; public float Slope, Bias; public int[] Counts; }

        static readonly Dictionary<string, V052GunDetail> beside = new Dictionary<string, V052GunDetail>(StringComparer.Ordinal);
        /// <summary>The detail.bin of the other models: "HandsWeapons" (the blades), "Explosives", "Consumables", "Consumables/Supplies"; null until Fetch has run, or without one (then they are drawn in full).</summary>
        public static V052GunDetail Of(string folder) { V052GunDetail d; return beside.TryGetValue(folder, out d) ? d : null; }
        public static System.Collections.IEnumerator Fetch(string folder)
        {
            if (beside.ContainsKey(folder)) yield break; string url = Application.streamingAssetsPath + "/PlayableR23/" + folder + "/" + File; if (!url.Contains("://")) url = new Uri(url).AbsoluteUri;
            using (var request = ContentRequest.Get(url))
            {
                yield return request.SendWebRequest(); if (beside.ContainsKey(folder)) yield break; string wrong = request.error;
                if (request.result == UnityEngine.Networking.UnityWebRequest.Result.Success) try { beside[folder] = new V052GunDetail(request.downloadHandler.data); } catch (Exception e) { wrong = e.Message; }
                if (!beside.ContainsKey(folder)) Debug.LogWarning(folder + " is drawn in full at every distance: " + wrong);
            }
        }

        readonly byte[] data; readonly Dictionary<string, Entry> entries = new Dictionary<string, Entry>(StringComparer.Ordinal);
        readonly Dictionary<string, uint> files = new Dictionary<string, uint>(StringComparer.Ordinal);
        public int Count { get { return entries.Count; } }
#if UNITY_EDITOR
        /// <summary>The gun files that are not the ones this was made from (their CRC-32), for the check.</summary>
        public List<string> Stale(Func<string, byte[]> read)
        {
            var changed = new List<string>(); var table = new uint[256]; for (uint i = 0; i < 256; i++) { uint c = i; for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320u ^ (c >> 1) : c >> 1; table[i] = c; }
            foreach (var f in files) { byte[] b = read(f.Key); uint crc = 0xFFFFFFFFu; if (b != null) foreach (byte x in b) crc = table[(crc ^ x) & 255] ^ (crc >> 8); if (b == null || ~crc != f.Value) changed.Add(f.Key); } return changed;
        }
#endif

        /// <summary>Head: magic, version, files (name, crc32), entries (name, sizes, curve, counts of the levels from 1 up). Then the indices, 16 bits each, or 32 for a mesh over 65,000 vertices.</summary>
        public V052GunDetail(byte[] bytes)
        {
            data = bytes;
            using (var r = new BinaryReader(new MemoryStream(bytes, false)))
            {
                if (r.ReadInt32() != Magic || r.ReadInt32() != 1) throw new InvalidDataException("Gun detail header");
                for (int i = r.ReadInt32(); i > 0; i--) { string file = r.ReadString(); files[file] = r.ReadUInt32(); }
                int count = r.ReadInt32(); if (count < 0 || count > 20000) throw new InvalidDataException("Gun detail entries"); var names = new string[count]; var rows = new Entry[count];
                for (int i = 0; i < count; i++)
                {
                    names[i] = r.ReadString(); var e = new Entry { Vertices = r.ReadInt32(), Indices = r.ReadInt32(), Slope = r.ReadSingle(), Bias = r.ReadSingle(), Counts = new int[r.ReadByte()] };
                    for (int k = 0; k < e.Counts.Length; k++) { e.Counts[k] = r.ReadInt32(); if (e.Counts[k] < 3 || e.Counts[k] % 3 != 0 || e.Counts[k] > e.Indices) throw new InvalidDataException("Gun detail level " + names[i]); }
                    rows[i] = e;
                }
                int at = (int)r.BaseStream.Position; at = (at + 3) & ~3;
                for (int i = 0; i < count; i++) { rows[i].At = at; at += Total(rows[i]) * Width(rows[i]); at = (at + 3) & ~3; entries.Add(names[i], rows[i]); }
                if (at != bytes.Length) throw new InvalidDataException("Gun detail length " + at + " of " + bytes.Length);
            }
        }
        static int Total(Entry e) { int n = 0; foreach (int c in e.Counts) n += c; return n; }
        static int Width(Entry e) { return Format(e.Vertices) == IndexFormat.UInt16 ? 2 : 4; }
        public static IndexFormat Format(int vertices) { return vertices > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16; }

        /// <summary>Gives the mesh its triangles together with the simpler versions. False (and nothing done) when there are none for it.</summary>
        public bool Apply(Mesh mesh, string key, int vertices, int[] triangles)
        {
            Entry e; if (!entries.TryGetValue(key, out e) || e.Vertices != vertices || e.Indices != triangles.Length || e.Counts.Length == 0) return false;
            int more = Total(e); var format = Format(vertices); var all = format == IndexFormat.UInt16 ? null : new int[triangles.Length + more]; var small = all == null ? new ushort[triangles.Length + more] : null;
            if (all != null) { Array.Copy(triangles, all, triangles.Length); Buffer.BlockCopy(data, e.At, all, triangles.Length * 4, more * 4); foreach (int i in all) if ((uint)i >= (uint)vertices) return false; }
            else { for (int i = 0; i < triangles.Length; i++) small[i] = (ushort)triangles[i]; Buffer.BlockCopy(data, e.At, small, triangles.Length * 2, more * 2); foreach (ushort i in small) if (i >= vertices) return false; }
            mesh.SetIndexBufferParams(triangles.Length + more, format); if (all != null) mesh.SetIndexBufferData(all, 0, 0, all.Length); else mesh.SetIndexBufferData(small, 0, 0, small.Length);
            mesh.subMeshCount = 1; mesh.SetSubMesh(0, new SubMeshDescriptor(0, triangles.Length + more)); mesh.lodCount = e.Counts.Length + 1;
            var ranges = new MeshLodRange[e.Counts.Length + 1]; uint at = 0; for (int i = 0; i < ranges.Length; i++) { uint n = (uint)(i == 0 ? triangles.Length : e.Counts[i - 1]); ranges[i] = new MeshLodRange(at, n); at += n; }
            mesh.SetLods(ranges, 0); mesh.lodSelectionCurve = new Mesh.LodSelectionCurve(e.Slope, e.Bias); return true;
        }
    }
}
#endif
