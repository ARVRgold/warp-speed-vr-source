#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Unity.Collections;
using Unity.Jobs;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>
    /// 0.5.2: a gun on the floor is 5 to 20 parts and each part is drawn twice (gun and rarity rim); a map full of loot came to 1,400 draw calls.
    /// Farther than 4 m such a gun is drawn as one piece: its parts in their simpler versions (V052GunDetail), put together once for each kind of
    /// gun and shared, and once more for the rim. The parts stay where they are and are only not drawn meanwhile (forceRenderingOff), so whoever
    /// picks up, dims, repaints or measures the gun finds what it always found. The merged piece hangs under a root of its own.
    /// </summary>
    internal sealed class V052FarGun : MonoBehaviour
    {
        const float Out = 4f, In = 3.6f, First = 3.2f, Ratio = 1.6f; const int Levels = 6; // versions for 3.2, 5.1, 8.2, 13, 21 and 34 m; a gun turns into one piece a little after the first
        const float Pixel = 2f * 1.1106125f / 1760f; // the size of a headset pixel one meter away (tools/gun-detail.py measured with it: 1760 pixels over 96 degrees)

        sealed class Piece { public Mesh Mesh; public int Users; public Work Work; }
        struct Part { public MeshRenderer Renderer, Rim; public MeshFilter Filter; public Mesh Mesh; }
        static readonly List<V052FarGun> guns = new List<V052FarGun>(); static readonly Dictionary<ulong, Piece> pieces = new Dictionary<ulong, Piece>(); static Transform home; static Shader skinShader; static int turn;
        /// <summary>For comparing: draws every part again.</summary>
        internal static bool Off;
        internal static int Count { get { int n = 0; foreach (var g in guns) if (g.far) n++; return n; } }
        internal static int Kinds { get { return pieces.Count; } }

        Camera head; readonly List<Part> parts = new List<Part>(); Piece piece; GameObject view; MeshRenderer surface, rim; MeshFilter surfaceMesh, rimMesh; bool far, hopeless; Vector3 at; Quaternion facing; int stagger;

        internal static void Attach(Transform drop, Camera head) { var g = drop.gameObject.AddComponent<V052FarGun>(); g.head = head; }
        void OnEnable() { stagger = turn++ & 7; guns.Add(this); }
        void OnDisable() { Near(); guns.Remove(this); }
        void OnDestroy() { Near(); Release(); if (view != null) UnityEngine.Object.Destroy(view); }

        static readonly List<Piece> underWay = new List<Piece>();
        static void Finish(Piece p) { long began = System.Diagnostics.Stopwatch.GetTimestamp(); p.Mesh = p.Work.Finish(); p.Work = null; p.Mesh.UploadMeshData(true); if (Debug.isDebugBuild) Debug.Log("FARGUN " + p.Mesh.name + " " + p.Mesh.vertexCount + " vertices " + ((System.Diagnostics.Stopwatch.GetTimestamp() - began) * 1000.0 / System.Diagnostics.Stopwatch.Frequency).ToString("0.00") + " ms at frame " + Time.frameCount); }

        /// <summary>Once a frame. New kinds of guns are put together on a worker thread, three at a time; until then a gun is drawn in its parts.</summary>
        internal static void Tick(bool all = false)
        {
            if (all) { Turn(true); foreach (var p in underWay) Finish(p); underWay.Clear(); }
            else for (int i = 0; i < underWay.Count; i++) if (underWay[i].Work.Done) { Finish(underWay[i]); underWay.RemoveAt(i); break; }
            Turn(all);
        }
        static void Turn(bool all)
        {
            int builds = all ? 10000 : 3 - underWay.Count; int frame = Time.frameCount & 7;
            for (int i = guns.Count - 1; i >= 0; i--)
            {
                var g = guns[i]; if (g == null || g.head == null) continue; var from = g.transform.position; float d = (from - g.head.transform.position).sqrMagnitude; bool want = !Off && d > (g.far ? In * In : Out * Out);
                if (g.far && want && (all || g.stagger == frame) && g.Changed()) { g.Near(); g.Release(); g.hopeless = false; }
                else if (!g.far && g.hopeless && g.stagger == frame && Time.frameCount % 256 < 8) g.hopeless = false; // its paint may have come meanwhile
                if (want && !g.far && !g.hopeless && (all || g.stagger == frame)) { if (g.piece != null && !g.Changed() ? !g.parts[0].Renderer.forceRenderingOff : g.Collect(ref builds)) g.Far(); }
                else if (!want && g.far) g.Near();
                if (g.far && (from != g.at || g.transform.rotation != g.facing)) g.Follow();
            }
        }
        /// <summary>Draws this gun's own parts at once (somebody is about to borrow or hide them).</summary>
        internal static void Show(Transform drop) { V052FarGun g; if (drop != null && drop.TryGetComponent(out g)) g.Near(); }

        // A new skin, another finish, a gun that is dimmed or not any more: another mesh or material on the parts.
        bool Changed()
        {
            foreach (var p in parts) if (p.Renderer == null || p.Filter == null || !p.Renderer.enabled || !ReferenceEquals(p.Filter.sharedMesh, p.Mesh)) return true;
            var m = parts[0].Renderer.sharedMaterial; if (!ReferenceEquals(m, surface.sharedMaterial)) { for (int i = 1; i < parts.Count; i++) if (!ReferenceEquals(parts[i].Renderer.sharedMaterial, m)) return true; surface.sharedMaterial = m; }
            if (rim != null && parts[0].Rim != null) { m = parts[0].Rim.sharedMaterial; if (!ReferenceEquals(m, rim.sharedMaterial)) rim.sharedMaterial = m; }
            return false;
        }
        void Far()
        {
            far = true; foreach (var p in parts) { p.Renderer.forceRenderingOff = true; if (p.Rim != null) p.Rim.forceRenderingOff = true; }
            view.SetActive(true); Follow();
        }
        void Near()
        {
            if (!far) return; far = false; if (view != null) view.SetActive(false);
            foreach (var p in parts) { if (p.Renderer != null) p.Renderer.forceRenderingOff = false; if (p.Rim != null) p.Rim.forceRenderingOff = false; }
        }
        void Follow() { at = transform.position; facing = transform.rotation; var v = view.transform; v.SetPositionAndRotation(at, facing); v.localScale = transform.lossyScale; }
        void Release() { if (piece != null) { piece.Users--; piece = null; } }

        static readonly List<MeshRenderer> found = new List<MeshRenderer>(); static readonly List<Material> slots = new List<Material>();
        bool Collect(ref int builds)
        {
            // The parts that wear the gun's painted skin; anything else on it (a lens, a belt in another material) stays as it is.
            parts.Clear(); Release(); Material worn = null, glow = null; if (skinShader == null) skinShader = Resources.Load<Shader>("R26WeaponSkinFine"); GetComponentsInChildren(false, found); bool mixed = false;
            foreach (var r in found)
            {
                if (r.name == "Source rarity rim" || !r.enabled || r.forceRenderingOff) continue; r.GetSharedMaterials(slots); if (slots.Count != 1 || slots[0] == null || slots[0].shader != skinShader) continue; if (worn == null) worn = slots[0]; else if (!ReferenceEquals(worn, slots[0])) { mixed = true; break; }
                var f = r.GetComponent<MeshFilter>(); var m = f == null ? null : f.sharedMesh; if (m == null || m.subMeshCount != 1 || !m.isReadable || !m.HasVertexAttribute(VertexAttribute.Tangent) || !m.HasVertexAttribute(VertexAttribute.Color) || !m.HasVertexAttribute(VertexAttribute.TexCoord0)) continue;
                MeshRenderer over = null; foreach (Transform child in r.transform) if (child.name == "Source rarity rim" && child.TryGetComponent(out over)) break;
                if (over != null) { if (over.forceRenderingOff || !over.enabled || glow != null && !ReferenceEquals(glow, over.sharedMaterial)) { mixed = true; break; } glow = over.sharedMaterial; }
                parts.Add(new Part { Renderer = r, Rim = over, Filter = f, Mesh = m });
            }
            found.Clear(); slots.Clear(); bool rims = glow != null; foreach (var p in parts) if (rims != (p.Rim != null)) mixed = true;
            if (mixed || parts.Count < 2) { parts.Clear(); hopeless = true; return false; }
            ulong key = 1469598103934665603UL; float scale = transform.lossyScale.x; Mix(ref key, (ulong)(long)Mathf.RoundToInt(scale * 2000f)); var root = transform.worldToLocalMatrix; foreach (var p in parts) { Mix(ref key, (ulong)p.Mesh.GetHashCode()); var m = root * p.Renderer.transform.localToWorldMatrix; for (int i = 0; i < 12; i++) Mix(ref key, (ulong)(long)Mathf.RoundToInt(m[i % 3, i / 3] * 2000f)); }
            Piece known; if (!pieces.TryGetValue(key, out known) || known.Mesh == null && known.Work == null)
            {
                if (builds <= 0) { parts.Clear(); return false; } builds--;
                if (pieces.Count > 120) Tidy(); var meshes = new List<Mesh>(); var poses = new List<Matrix4x4>(); foreach (var p in parts) { meshes.Add(p.Mesh); poses.Add(root * p.Renderer.transform.localToWorldMatrix); }
                known = new Piece { Work = new Work(meshes, poses, scale, name) }; pieces[key] = known; underWay.Add(known);
            }
            if (known.Mesh == null) { parts.Clear(); return false; }
            piece = known; piece.Users++; View(worn, glow); return true;
        }
        static void Mix(ref ulong key, ulong v) { key = (key ^ v) * 1099511628211UL; key ^= key >> 29; }
        static readonly List<ulong> unused = new List<ulong>();
        static void Tidy() { unused.Clear(); foreach (var p in pieces) if (p.Value.Users <= 0 && p.Value.Work == null) unused.Add(p.Key); foreach (ulong k in unused) { UnityEngine.Object.Destroy(pieces[k].Mesh); pieces.Remove(k); } }
        void View(Material worn, Material glow)
        {
            if (view == null)
            {
                if (home == null) home = new GameObject("Far guns").transform; var like = parts[0].Renderer;
                view = new GameObject("Far gun") { layer = like.gameObject.layer }; view.SetActive(false); view.transform.SetParent(home, false); surfaceMesh = view.AddComponent<MeshFilter>(); surface = view.AddComponent<MeshRenderer>(); Same(surface, like);
                if (glow != null) { var over = new GameObject("Far gun rim") { layer = view.layer }; over.transform.SetParent(view.transform, false); rimMesh = over.AddComponent<MeshFilter>(); rim = over.AddComponent<MeshRenderer>(); Same(rim, parts[0].Rim); }
            }
            surfaceMesh.sharedMesh = piece.Mesh; surface.sharedMaterial = worn; if (rim != null) { rimMesh.sharedMesh = piece.Mesh; rim.sharedMaterial = glow; rim.enabled = glow != null; }
        }
        static void Same(MeshRenderer r, MeshRenderer like) { r.shadowCastingMode = like.shadowCastingMode; r.receiveShadows = like.receiveShadows; r.lightProbeUsage = like.lightProbeUsage; r.reflectionProbeUsage = like.reflectionProbeUsage; r.renderingLayerMask = like.renderingLayerMask; r.sortingOrder = like.sortingOrder; r.motionVectorGenerationMode = like.motionVectorGenerationMode; }

        // ---- putting one together: on a worker thread, as it takes several milliseconds
        struct Source { public Matrix4x4 Pose, Turn; public int Mirrored; }
        struct Vertex { public Vector3 Position, Normal; public Vector4 Tangent; public Color32 Color; public Vector2 Uv; }
        struct Merging : IJob
        {
            [ReadOnly] public Mesh.MeshDataArray Meshes; [ReadOnly] public NativeArray<Source> Sources; [ReadOnly] public NativeArray<int> Ranges; // start and length of each version of each part
            public NativeArray<Vertex> Vertices; public NativeArray<int> Indices, Ends; // Ends: where each version stops, and the number of vertices
            public void Execute()
            {
                int vertices = 0, total = 0; int most = 0; var first = new NativeArray<int>(Meshes.Length + 1, Allocator.Temp); for (int p = 0; p < Meshes.Length; p++) { first[p] = most; most += Meshes[p].vertexCount; }
                var position = new NativeArray<Vector3>(most, Allocator.Temp); var normal = new NativeArray<Vector3>(most, Allocator.Temp); var tangent = new NativeArray<Vector4>(most, Allocator.Temp); var color = new NativeArray<Color32>(most, Allocator.Temp); var uv = new NativeArray<Vector2>(most, Allocator.Temp); var map = new NativeArray<int>(most, Allocator.Temp);
                for (int p = 0; p < Meshes.Length; p++) { var d = Meshes[p]; int n = d.vertexCount; if (n == 0) continue; d.GetVertices(position.GetSubArray(first[p], n)); d.GetNormals(normal.GetSubArray(first[p], n)); d.GetTangents(tangent.GetSubArray(first[p], n)); d.GetColors(color.GetSubArray(first[p], n)); d.GetUVs(0, uv.GetSubArray(first[p], n)); }
                for (int k = 0; k < Levels; k++)
                {
                    for (int p = 0; p < Meshes.Length; p++)
                    {
                        var d = Meshes[p]; if (d.vertexCount == 0) continue; int start = Ranges[(p * Levels + k) * 2], length = Ranges[(p * Levels + k) * 2 + 1]; var part = Sources[p]; bool wide = d.indexFormat == IndexFormat.UInt32, turned = part.Mirrored != 0; var small = wide ? default : d.GetIndexData<ushort>(); var big = wide ? d.GetIndexData<int>() : default;
                        for (int i = 0; i < length; i++)
                        {
                            int j = start + (turned ? i - i % 3 + (2 - i % 3) : i), v = first[p] + (wide ? big[j] : small[j]), to = map[v];
                            if (to == 0)
                            {
                                var t = tangent[v]; var way = part.Pose.MultiplyVector(new Vector3(t.x, t.y, t.z)).normalized;
                                Vertices[vertices] = new Vertex { Position = part.Pose.MultiplyPoint3x4(position[v]), Normal = part.Turn.MultiplyVector(normal[v]).normalized, Tangent = new Vector4(way.x, way.y, way.z, turned ? -t.w : t.w), Color = color[v], Uv = uv[v] }; to = map[v] = ++vertices;
                            }
                            Indices[total++] = to - 1;
                        }
                    }
                    Ends[k] = total;
                }
                Ends[Levels] = vertices;
            }
        }
        static readonly VertexAttributeDescriptor[] layout = { new VertexAttributeDescriptor(VertexAttribute.Position), new VertexAttributeDescriptor(VertexAttribute.Normal), new VertexAttributeDescriptor(VertexAttribute.Tangent, VertexAttributeFormat.Float32, 4), new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2) };
        sealed class Work
        {
            Merging job; JobHandle handle; readonly float scale; readonly string name; public bool Done { get { return handle.IsCompleted; } }
            public Work(List<Mesh> meshes, List<Matrix4x4> poses, float scale, string name)
            {
                this.scale = scale; this.name = name; int count = meshes.Count, vertices = 0, indices = 0; job.Sources = new NativeArray<Source>(count, Allocator.Persistent); job.Ranges = new NativeArray<int>(count * Levels * 2, Allocator.Persistent);
                for (int p = 0; p < count; p++)
                {
                    var mesh = meshes[p]; var m = poses[p]; float size = Vector3.Scale(mesh.bounds.size, m.lossyScale).magnitude * scale; job.Sources[p] = new Source { Pose = m, Turn = m.inverse.transpose, Mirrored = m.determinant < 0 ? 1 : 0 }; if (size <= 0f || mesh.vertexCount == 0) continue;
                    var curve = mesh.lodSelectionCurve; int versions = mesh.lodCount, most = 0, first = (int)mesh.GetSubMesh(0).indexStart;
                    for (int k = 0; k < Levels; k++)
                    {
                        int version = versions < 2 ? 0 : Mathf.Clamp(Mathf.FloorToInt(Mathf.Max(0f, Mathf.Log(First * Mathf.Pow(Ratio, k) * Pixel / size, 2f) * curve.lodSlope + curve.lodBias)), 0, versions - 1);
                        int start = first, length = (int)mesh.GetIndexCount(0); if (versions > 1) { var range = mesh.GetLod(0, version); start += (int)range.indexStart; length = (int)range.indexCount; }
                        job.Ranges[(p * Levels + k) * 2] = start; job.Ranges[(p * Levels + k) * 2 + 1] = length; indices += length; most += length;
                    }
                    vertices += Mathf.Min(most, mesh.vertexCount);
                }
                job.Meshes = Mesh.AcquireReadOnlyMeshData(meshes); job.Vertices = new NativeArray<Vertex>(vertices, Allocator.Persistent, NativeArrayOptions.UninitializedMemory); job.Indices = new NativeArray<int>(indices, Allocator.Persistent, NativeArrayOptions.UninitializedMemory); job.Ends = new NativeArray<int>(Levels + 1, Allocator.Persistent);
                handle = job.Schedule(); JobHandle.ScheduleBatchedJobs();
            }
            public Mesh Finish()
            {
                handle.Complete(); int total = job.Ends[Levels - 1], vertices = job.Ends[Levels], from = 0; var ranges = new MeshLodRange[Levels]; for (int k = 0; k < Levels; k++) { ranges[k] = new MeshLodRange((uint)from, (uint)(job.Ends[k] - from)); from = job.Ends[k]; }
                var whole = new Mesh { name = "Far gun " + name, hideFlags = HideFlags.DontSave }; whole.SetVertexBufferParams(vertices, layout); whole.SetVertexBufferData(job.Vertices, 0, 0, vertices); whole.SetIndexBufferParams(total, IndexFormat.UInt32); whole.SetIndexBufferData(job.Indices, 0, 0, total);
                whole.subMeshCount = 1; whole.SetSubMesh(0, new SubMeshDescriptor(0, total)); whole.lodCount = Levels; whole.SetLods(ranges, 0); whole.RecalculateBounds();
                float slope = 1f / Mathf.Log(Ratio, 2f); whole.lodSelectionCurve = new Mesh.LodSelectionCurve(slope, -slope * Mathf.Log(First * Pixel / (whole.bounds.size.magnitude * scale), 2f) - .001f);
                job.Meshes.Dispose(); job.Sources.Dispose(); job.Ranges.Dispose(); job.Vertices.Dispose(); job.Indices.Dispose(); job.Ends.Dispose(); return whole;
            }
        }
        /// <summary>The same in one go, for the check of all guns in the editor (V052GunLods).</summary>
        static Mesh Merge(List<Mesh> meshes, List<Matrix4x4> poses, float scale, string name) { return new Work(meshes, poses, scale, name).Finish(); }
    }
}
#endif
