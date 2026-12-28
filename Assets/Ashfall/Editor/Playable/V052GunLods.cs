#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Ashfall.Integration.Playable.HandsWeapons;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.5.2: checks WeaponSkins/detail.bin, the simpler versions of every gun for when it is small on screen (made by tools/gun-detail.py, read by
    /// V052GunDetail). Every gun mesh is built the way the game does it, with and without them: the full model, what code reads back from it and
    /// its box must be the same, and the engine must have taken every version. -gunLods detail.bin -gunLodsReport text
    /// </summary>
    public static class V052GunLods
    {
        public static void Run()
        {
            int code = 1; try
            {
                string folder = Application.streamingAssetsPath + "/PlayableR23/WeaponSkins/"; var detail = new V052GunDetail(File.ReadAllBytes(R23PlayableBuild.Argument("-gunLods", folder + V052GunDetail.File))); var text = new StringBuilder(); int wrong = 0, taken = 0, levels = 0, parts = 0; var stale = detail.Stale(name => File.Exists(folder + name) ? File.ReadAllBytes(folder + name) : null);
                if (stale.Count > 0) { wrong += stale.Count; text.AppendLine("CHANGED SINCE: " + string.Join(", ", stale)); }
                foreach (string path in Directory.GetFiles(folder, "*.skinbin").OrderBy(x => x, StringComparer.Ordinal))
                {
                    string name = Path.GetFileName(path), skin = Skin(folder, name); int full = 0; var at = new List<int>();
                    foreach (var part in Parts(File.ReadAllBytes(path)))
                    {
                        parts++; full += part.Triangles.Length / 3; string key = string.IsNullOrEmpty(skin) ? part.Key : skin + "|" + part.Key; var mesh = Build(part); var plain = Build(part); plain.triangles = part.Triangles; plain.RecalculateBounds();
                        if (!detail.Apply(mesh, key, part.Position.Length, part.Triangles)) { mesh.triangles = part.Triangles; } else { taken++; levels += mesh.lodCount - 1; } mesh.RecalculateBounds(); var copy = UnityEngine.Object.Instantiate(mesh);
                        foreach (var m in new[] { mesh, copy })
                        {
                            bool ok = m.bounds == plain.bounds && m.triangles.SequenceEqual(part.Triangles) && m.GetIndices(0).SequenceEqual(part.Triangles) && m.GetIndexCount(0) == part.Triangles.Length && m.vertices.SequenceEqual(part.Position) && m.lodCount == mesh.lodCount && (m.lodCount == 1 || m.lodSelectionCurve.IsValid());
                            uint before = (uint)part.Triangles.Length; for (int k = 1; ok && k < m.lodCount; k++) { uint n = m.GetLod(0, k).indexCount; ok = n >= 3 && n < before; before = n; if (m == mesh) at.Add((int)n / 3); }
                            if (!ok) { wrong++; text.AppendLine("DIFFERENT " + key + (m == copy ? " (copy)" : "") + " versions " + m.lodCount + " triangles " + m.triangles.Length + "/" + part.Triangles.Length + " bounds " + (m.bounds == plain.bounds)); }
                        }
                        UnityEngine.Object.DestroyImmediate(mesh); UnityEngine.Object.DestroyImmediate(copy); UnityEngine.Object.DestroyImmediate(plain);
                    }
                    text.AppendLine(name + "\t" + full + "\t" + string.Join(" ", at));
                }
                // Every gun as one piece (V052FarGun), also mirrored and turned: every version complete, every triangle in place.
                var merge = typeof(V052GunDetail).Assembly.GetType("Ashfall.Integration.Playable.HandsWeapons.V052FarGun").GetMethod("Merge", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static); int whole = 0; var counts = new long[6];
                foreach (string path in Directory.GetFiles(folder, "*.skinbin").OrderBy(x => x, StringComparer.Ordinal)) for (int way = 0; way < 2; way++)
                {
                    string name = Path.GetFileName(path), skin = Skin(folder, name); var meshes = new List<Mesh>(); var poses = new List<Matrix4x4>(); int n = 0;
                    foreach (var part in Parts(File.ReadAllBytes(path))) { if (part.Triangles.Length == 0) continue; var mesh = Build(part); if (!detail.Apply(mesh, string.IsNullOrEmpty(skin) ? part.Key : skin + "|" + part.Key, part.Position.Length, part.Triangles)) mesh.triangles = part.Triangles; mesh.RecalculateBounds(); meshes.Add(mesh); poses.Add(way == 0 ? Matrix4x4.identity : Matrix4x4.TRS(new Vector3(.1f * n, .2f, 0), Quaternion.Euler(30, 40 * n, 10), new Vector3(n % 2 == 0 ? -1 : 1, 1, 1))); n++; }
                    var one = (Mesh)merge.Invoke(null, new object[] { meshes, poses, 1f, name }); whole++; bool ok = one.lodCount == 6 && one.lodSelectionCurve.IsValid(); var place = one.vertices; long before = long.MaxValue;
                    for (int k = 0; k < 6; k++) { var range = one.GetLod(0, k); int[] all; using (var read = Mesh.AcquireReadOnlyMeshData(one)) all = one.indexFormat == IndexFormat.UInt16 ? read[0].GetIndexData<ushort>().Select(x => (int)x).ToArray() : read[0].GetIndexData<int>().ToArray(); long c = range.indexCount; ok &= c <= before && c > 0 && range.indexStart + c <= all.Length; before = c; if (way == 0) counts[k] += c / 3;
                        // the surface it covers, against the sum of the parts' versions of the same size
                        double area = 0, want = 0; for (int i = (int)range.indexStart; i < range.indexStart + c; i += 3) { if (all[i] >= place.Length || all[i + 1] >= place.Length || all[i + 2] >= place.Length) { ok = false; break; } area += Vector3.Cross(place[all[i + 1]] - place[all[i]], place[all[i + 2]] - place[all[i]]).magnitude; }
                        foreach (var mesh in meshes) { double nearest = double.MaxValue; var v = mesh.vertices; using (var read = Mesh.AcquireReadOnlyMeshData(mesh)) { var idx = read[0].GetIndexData<ushort>(); for (int j = 0; j < mesh.lodCount; j++) { var r = mesh.GetLod(0, j); double a = 0; for (int i = (int)r.indexStart; i < r.indexStart + r.indexCount; i += 3) a += Vector3.Cross(v[idx[i + 1]] - v[idx[i]], v[idx[i + 2]] - v[idx[i]]).magnitude; if (nearest == double.MaxValue || a < nearest) nearest = a; if (j == 0) want += a; } } }
                        ok &= area > .55 * want && area < 1.02 * want; }
                    if (!ok) { wrong++; text.AppendLine("MERGED WRONG " + name + " way " + way); } foreach (var mesh in meshes) UnityEngine.Object.DestroyImmediate(mesh); UnityEngine.Object.DestroyImmediate(one);
                }
                text.AppendLine("merged guns " + whole + ", triangles of all of them by version " + string.Join(" ", counts));
                // The blades, grenades, snacks and ammo boxes, read as R23Visuals, R23GrenadeAssets and V020FineItems do.
                foreach (string place in new[] { "HandsWeapons", "Explosives", "Consumables", "Consumables/Supplies" })
                {
                    string where = Application.streamingAssetsPath + "/PlayableR23/" + place + "/"; var d = new V052GunDetail(File.ReadAllBytes(where + V052GunDetail.File)); int used = 0, bad = wrong; long[] sum = new long[2];
                    foreach (string f in d.Stale(f => File.Exists(where + f) ? File.ReadAllBytes(where + f) : null)) { wrong++; text.AppendLine("CHANGED SINCE: " + place + "/" + f); }
                    foreach (string path in Directory.GetFiles(where, "*.meshbin").OrderBy(x => x, StringComparer.Ordinal)) using (var r = new BinaryReader(new MemoryStream(File.ReadAllBytes(path))))
                    {
                        bool fine = r.ReadInt32() == 0x52323346; int count = r.ReadInt32();
                        for (int p = 0; p < count; p++)
                        {
                            if (fine) r.ReadBytes(r.ReadInt32()); int nv = r.ReadInt32(), ni = r.ReadInt32(); r.ReadInt32(); var v = new Vector3[nv]; for (int i = 0; i < nv; i++) { v[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); r.ReadBytes(fine ? 40 : 20); } var t = new int[ni]; for (int i = 0; i < ni; i++) t[i] = r.ReadInt32();
                            var mesh = new Mesh { indexFormat = IndexFormat.UInt32, vertices = v, triangles = t }; var box = mesh.bounds; if (!d.Apply(mesh, Path.GetFileNameWithoutExtension(path) + "#" + p, nv, t)) { UnityEngine.Object.DestroyImmediate(mesh); continue; }
                            used++; sum[0] += ni / 3; sum[1] += mesh.GetLod(0, mesh.lodCount - 1).indexCount / 3; if (mesh.bounds != box || !mesh.triangles.SequenceEqual(t) || mesh.GetIndexCount(0) != ni || mesh.lodCount < 2 || !mesh.lodSelectionCurve.IsValid()) { wrong++; text.AppendLine("DIFFERENT " + place + "/" + Path.GetFileName(path) + "#" + p); } UnityEngine.Object.DestroyImmediate(mesh);
                        }
                    }
                    if (used != d.Count) { wrong++; text.AppendLine("ONLY " + used + " OF " + d.Count + " ENTRIES ARE USED in " + place); } text.AppendLine("also " + place + ": " + used + " parts, " + sum[0] + " triangles, the simplest " + sum[1] + ", " + (wrong - bad) + " wrong");
                }
                if (taken != detail.Count) { wrong++; text.AppendLine("ONLY " + taken + " OF " + detail.Count + " ENTRIES ARE USED"); }
                string said = parts + " gun parts, " + taken + " with simpler versions, " + levels + " versions, " + wrong + " wrong"; Debug.Log("GUNLODS " + said); File.WriteAllText(R23PlayableBuild.Argument("-gunLodsReport"), said + "\n" + text); code = wrong == 0 && taken > 0 ? 0 : 2;
            }
            catch (Exception e) { Debug.LogException(e); }
            EditorApplication.Exit(code);
        }

        internal sealed class Part { public string Key; public Vector3[] Position, Normal; public Vector4[] Tangent; public Vector2[] Uv; public Color32[] Color; public int[] Triangles; }
        /// <summary>The same mesh as R26WeaponSkins.ReadSkin makes, still without its triangles.</summary>
        internal static Mesh Build(Part p) { var m = new Mesh { hideFlags = HideFlags.DontSave }; if (p.Position.Length > 65000) m.indexFormat = IndexFormat.UInt32; m.vertices = p.Position; m.normals = p.Normal; m.colors32 = p.Color; m.SetUVs(0, p.Uv); m.tangents = p.Tangent; return m; }
        internal static IEnumerable<Part> Parts(byte[] data)
        {
            using (var r = new BinaryReader(new MemoryStream(data, false)))
            {
                if (new string(r.ReadChars(4)) != "R26S" || r.ReadInt32() != 2) throw new InvalidDataException("Only painted skins (version 2) are supported");
                for (int e = r.ReadInt32(); e > 0; e--)
                {
                    string art = Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32())); int part = r.ReadInt32(), nv = r.ReadInt32(), ni = r.ReadInt32(); var p = new Part { Key = art + "#" + part, Position = new Vector3[nv], Normal = new Vector3[nv], Tangent = new Vector4[nv], Uv = new Vector2[nv], Color = new Color32[nv], Triangles = new int[ni] };
                    for (int v = 0; v < nv; v++)
                    {
                        p.Position[v] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); p.Normal[v] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); p.Tangent[v] = new Vector4(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                        p.Uv[v] = new Vector2(r.ReadSingle(), r.ReadSingle()); p.Color[v] = new Color32(r.ReadByte(), 0, 0, 255); r.ReadByte(); r.ReadByte(); r.ReadByte();
                    }
                    for (int i = 0; i < ni; i++) p.Triangles[i] = r.ReadInt32(); yield return p;
                }
            }
        }
        [Serializable] sealed class Index { public Gun[] profiles; }
        [Serializable] sealed class Gun { public string id, file; public Look[] skins; }
        [Serializable] sealed class Look { public string id, file; }
        static Dictionary<string, string> skinOf;
        /// <summary>The name of the look this file belongs to in index.json, as the game keys it; empty for a gun's own file.</summary>
        internal static string Skin(string folder, string file)
        {
            if (skinOf == null) { skinOf = new Dictionary<string, string>(StringComparer.Ordinal); foreach (var g in JsonUtility.FromJson<Index>(File.ReadAllText(folder + "index.json")).profiles) { if (!string.IsNullOrEmpty(g.file)) skinOf[g.file] = ""; if (g.skins != null) foreach (var s in g.skins) if (!string.IsNullOrEmpty(s.file) && s.file != g.file) skinOf.Add(s.file, s.id); } }
            string id; if (!skinOf.TryGetValue(file, out id)) throw new InvalidDataException(file + " is in no gun's row"); return id;
        }
    }
}
#endif
