#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal enum PitHitKind { Body, Weak, Armor, Soft }
    internal struct PitEvent { public float At; public string Name; }
    internal struct PitPoint { public int Bone; public Vector3 At; }
    internal struct PitHit { public int Bone, Shape; public Vector3 At, Size; public PitHitKind Kind; public bool WhenOpen; }

    internal sealed class PitClip
    {
        internal string Name; internal float Seconds; internal bool Loop; internal int Frames;
        internal Quaternion[] Turn; internal Vector3[] Place, Scale; internal PitEvent[] Events;
        internal float EventAt(string name, float otherwise) { foreach (var e in Events) if (e.Name == name) return e.At; return otherwise; }
    }

    /// <summary>
    /// One kind of foe or prop as it comes from its files: a mesh, a painted skin, bones, clips, and where it can be hit.
    /// The bones are applied in the vertex shader (PitFoe.shader), so a foe costs one renderer, no bone objects and no skinning buffer.
    /// </summary>
    internal sealed class PitModel
    {
        internal const uint Magic = 0x46544950; internal const int MaxBones = 48, Stride = 44;
        internal string Id, Title, Card; internal PitNode Data; internal Mesh Mesh; internal Texture2D Skin; internal Material Material; internal readonly List<Material> Looks = new List<Material>(); /// <summary>Its other paint jobs (skin_b.png ...): the same foe, somebody else.</summary>
        /// <summary>Pictures of the same foe when it is badly hurt (skin_crack1.png, skin_crack2.png): it changes into them at two thirds and one third of its health.</summary>
        internal readonly List<Material> Cracks = new List<Material>(); internal Material Look(int variant) { return Looks.Count == 0 ? Material : Looks[(variant % Looks.Count + Looks.Count) % Looks.Count]; }
        internal string[] Bones; internal int[] Parent; internal Vector3[] RestPlace; internal Quaternion[] RestTurn; internal Matrix4x4[] Unbind, Bind;
        internal PitClip[] Clips; internal readonly Dictionary<string, int> ClipAt = new Dictionary<string, int>(StringComparer.Ordinal);
        internal PitHit[] Hits; internal readonly Dictionary<string, PitPoint> Points = new Dictionary<string, PitPoint>(StringComparer.Ordinal);
        internal float Size, Radius, Height, StrideLength, MostYaw, MostPitch, Hp, Speed; internal Color Accent; internal int AimBone = -1, Triangles;
        internal Bounds Reach; internal string Problem;

        internal int Bone(string name) { return Array.IndexOf(Bones, name); }
        internal int Clip(string name) { int i; return ClipAt.TryGetValue(name, out i) ? i : -1; }
        internal bool Has(string clip) { return ClipAt.ContainsKey(clip); }
        internal PitNode Stats { get { return Data["stats"]; } }

        internal static IEnumerator Load(string kind, string id, Action<PitModel> done, int skins = 1)
        {
            byte[] body = null, picture = null; string text = null, problem = null;
            foreach (string file in new[] { "foe.bytes", "skin.png", "foe.json" })
                using (var request = ContentRequest.Get(PitFiles.Url(kind + "/" + id + "/" + file)))
                {
                    request.timeout = 20; yield return request.SendWebRequest();
                    if (request.result != UnityWebRequest.Result.Success) { problem = kind + "/" + id + "/" + file + ": " + request.error; break; }
                    if (file == "foe.bytes") body = request.downloadHandler.data; else if (file == "skin.png") picture = request.downloadHandler.data; else text = request.downloadHandler.text;
                }
            PitModel model = null;
            if (problem == null)
                try { model = Read(id, body, picture, text); }
                catch (Exception e) { problem = kind + "/" + id + ": " + e.Message; }
            if (problem != null) Debug.LogWarning("PIT MODEL " + problem);
            for (int i = 1; i < skins && model != null; i++) using (var request = ContentRequest.Get(PitFiles.Url(kind + "/" + id + "/skin_" + (char)('a' + i) + ".png"))) { request.timeout = 20; yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) model.Repaint(request.downloadHandler.data); else Debug.LogWarning("PIT MODEL " + id + " has no skin " + (char)('a' + i)); }
            int cracks = model == null ? 0 : model.Data["cracks"].I(id == "smoothie" ? 2 : 0); for (int i = 1; i <= cracks && model != null; i++) using (var request = ContentRequest.Get(PitFiles.Url(kind + "/" + id + "/skin_crack" + i + ".png"))) { request.timeout = 20; yield return request.SendWebRequest(); if (request.result == UnityWebRequest.Result.Success) model.Repaint(request.downloadHandler.data, model.Cracks); else Debug.LogWarning("PIT MODEL " + id + " has no crack " + i); }
            done(model);
        }

        internal static PitModel Read(string id, byte[] body, byte[] picture, string text)
        {
            var m = new PitModel { Id = id, Data = PitNode.Parse(text) };
            using (var r = new BinaryReader(new MemoryStream(body)))
            {
                if (r.ReadUInt32() != Magic || r.ReadUInt32() != 1) throw new InvalidDataException("not a foe file of version 1");
                int V = r.ReadInt32(), I = r.ReadInt32(), B = r.ReadInt32(), C = r.ReadInt32(); r.ReadInt32();
                if (V < 3 || V > 65535 || I < 3 || I % 3 != 0 || B < 1 || B > MaxBones || C < 0 || C > 200) throw new InvalidDataException("sizes V " + V + " I " + I + " B " + B + " C " + C);
                m.BuildMesh(r.ReadBytes(V * Stride), r.ReadBytes(I * 4), V, I);
                m.Bones = new string[B]; m.Parent = new int[B]; m.RestPlace = new Vector3[B]; m.RestTurn = new Quaternion[B]; m.Unbind = new Matrix4x4[B]; m.Bind = new Matrix4x4[B];
                for (int b = 0; b < B; b++)
                {
                    m.Bones[b] = Name(r, 24); m.Parent[b] = r.ReadInt32(); if (m.Parent[b] >= b) throw new InvalidDataException("bone " + b + " comes before its parent");
                    m.RestPlace[b] = V3(r); m.RestTurn[b] = Q(r);
                    var local = Matrix4x4.TRS(m.RestPlace[b], m.RestTurn[b], Vector3.one);
                    m.Bind[b] = m.Parent[b] < 0 ? local : m.Bind[m.Parent[b]] * local; m.Unbind[b] = m.Bind[b].inverse;
                }
                m.Clips = new PitClip[C];
                for (int c = 0; c < C; c++)
                {
                    var clip = new PitClip { Name = Name(r, 24), Seconds = r.ReadSingle(), Loop = (r.ReadUInt32() & 1) != 0, Frames = r.ReadInt32() }; int E = r.ReadInt32(), n = clip.Frames * B;
                    if (clip.Frames < 2 || clip.Frames > 2000 || E < 0 || E > 100 || !(clip.Seconds > 0f)) throw new InvalidDataException("clip " + clip.Name);
                    clip.Turn = new Quaternion[n]; clip.Place = new Vector3[n]; clip.Scale = new Vector3[n];
                    for (int i = 0; i < n; i++) { clip.Turn[i] = Q(r); clip.Place[i] = V3(r); clip.Scale[i] = V3(r); }
                    clip.Events = new PitEvent[E]; for (int e = 0; e < E; e++) clip.Events[e] = new PitEvent { At = r.ReadSingle(), Name = Name(r, 20) };
                    Array.Sort(clip.Events, (a, b) => a.At.CompareTo(b.At));
                    m.Clips[c] = clip; m.ClipAt[clip.Name] = c;
                }
            }
            if (!m.Repaint(picture)) throw new InvalidDataException("skin.png"); m.Material = m.Looks[0]; m.Skin = (Texture2D)m.Material.GetTexture("_Skin");
            m.Describe(); return m;
        }
        bool Repaint(byte[] picture, List<Material> into = null)
        {
            var skin = new Texture2D(2, 2, TextureFormat.RGBA32, true, false) { name = "pit " + Id, wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, anisoLevel = 2 }; bool ready = PackedPicture.Is(picture); if (!PackedPicture.Load(skin, picture, ready)) { UnityEngine.Object.Destroy(skin); return false; }
            if (!ready) { if (skin.width % 4 == 0 && skin.height % 4 == 0) skin.Compress(true); skin.Apply(false, true); } var material = new Material(Shader) { name = "pit " + Id + " " + Looks.Count }; material.SetTexture("_Skin", skin); (into ?? Looks).Add(material); return true;
        }

        static Shader shader; internal static Shader Shader { get { return shader != null ? shader : shader = Resources.Load<Shader>("PitFoe"); } }

        void Describe()
        {
            Title = Data["title"].S(Id.ToUpperInvariant()); Card = Data["card"].S(); Size = Data["size"].F(1f); Radius = Data["radius"].F(.4f); Height = Data["height"].F(Size); StrideLength = Mathf.Max(.05f, Data["stride"].F(1f));
            Accent = Data["accent"].C(Color.white); Hp = Stats["hp"].F(50f); Speed = Stats["speed"].F(2f);
            string aim = Data["aim"].S(); AimBone = aim.Length == 0 ? -1 : Bone(aim); MostYaw = Data["aimLimit"][0].F(50f); MostPitch = Data["aimLimit"][1].F(30f);
            var hits = new List<PitHit>();
            foreach (var h in Data["hit"].Rows)
            {
                int bone = Bone(h["bone"].S()); if (bone < 0) throw new InvalidDataException("hit shape on unknown bone " + h["bone"].S());
                string shape = h["shape"].S("sphere"), kind = h["kind"].S("body"); var size = h["size"];
                hits.Add(new PitHit { Bone = bone, Shape = shape == "box" ? 2 : shape == "capsule" ? 1 : 0, At = h["at"].V3(), Size = new Vector3(size[0].F(.2f), size[1].F(), size[2].F()), WhenOpen = h["when"].S() != "",
                    Kind = kind == "weak" ? PitHitKind.Weak : kind == "armor" ? PitHitKind.Armor : kind == "soft" ? PitHitKind.Soft : PitHitKind.Body });
            }
            Hits = hits.ToArray();
            foreach (var p in Data["points"].Pairs) { int bone = Bone(p.Value["bone"].S()); if (bone < 0) throw new InvalidDataException("point " + p.Key + " on unknown bone"); Points[p.Key] = new PitPoint { Bone = bone, At = p.Value["at"].V3() }; }
            float span = Mathf.Max(Mesh.bounds.size.x, Mesh.bounds.size.y, Mesh.bounds.size.z, Height); Reach = new Bounds(new Vector3(0, Height * .5f, 0), Vector3.one * span * 2.2f);
        }

        internal void BuildMesh(byte[] vertices, byte[] indices, int V, int I)
        {
            var packed = new byte[V * Stride]; Vector3 low = Vector3.positiveInfinity, high = Vector3.negativeInfinity;
            for (int v = 0; v < V; v++)
            {
                int at = v * Stride; Buffer.BlockCopy(vertices, at, packed, at, 24); // position, normal
                Buffer.BlockCopy(vertices, at + 32, packed, at + 24, 4); // color
                Buffer.BlockCopy(vertices, at + 24, packed, at + 28, 8); // uv
                Buffer.BlockCopy(vertices, at + 36, packed, at + 36, 8); // bones, weights
                var p = new Vector3(BitConverter.ToSingle(vertices, at), BitConverter.ToSingle(vertices, at + 4), BitConverter.ToSingle(vertices, at + 8)); low = Vector3.Min(low, p); high = Vector3.Max(high, p);
            }
            var index = new ushort[I]; for (int i = 0; i < I; i++) { uint k = BitConverter.ToUInt32(indices, i * 4); if (k >= V) throw new InvalidDataException("index " + k + " of " + V); index[i] = (ushort)k; }
            Mesh = new Mesh { name = "pit " + Id }; var none = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices;
            Mesh.SetVertexBufferParams(V, new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3), new VertexAttributeDescriptor(VertexAttribute.Normal, VertexAttributeFormat.Float32, 3),
                new VertexAttributeDescriptor(VertexAttribute.Color, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord1, VertexAttributeFormat.UNorm8, 4), new VertexAttributeDescriptor(VertexAttribute.TexCoord2, VertexAttributeFormat.UNorm8, 4));
            Mesh.SetVertexBufferData(packed, 0, 0, packed.Length, 0, none);
            Mesh.SetIndexBufferParams(I, IndexFormat.UInt16); Mesh.SetIndexBufferData(index, 0, 0, I, none);
            var bounds = new Bounds(); bounds.SetMinMax(low, high); Mesh.subMeshCount = 1; Mesh.SetSubMesh(0, new SubMeshDescriptor(0, I) { bounds = bounds, vertexCount = V }, none); Mesh.bounds = bounds; Triangles = I / 3;
            Mesh.UploadMeshData(true);
        }

        static string Name(BinaryReader r, int length) { var b = r.ReadBytes(length); int n = Array.IndexOf(b, (byte)0); return Encoding.ASCII.GetString(b, 0, n < 0 ? length : n); }
        static Vector3 V3(BinaryReader r) { return new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); }
        static Quaternion Q(BinaryReader r) { return new Quaternion(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle()).normalized; }

        internal void Dispose()
        {
            if (Mesh != null) UnityEngine.Object.Destroy(Mesh); foreach (var look in Looks) { if (look == null) continue; UnityEngine.Object.Destroy(look.GetTexture("_Skin")); UnityEngine.Object.Destroy(look); } Looks.Clear(); foreach (var look in Cracks) { UnityEngine.Object.Destroy(look.GetTexture("_Skin")); UnityEngine.Object.Destroy(look); } Cracks.Clear();
            Mesh = null; Skin = null; Material = null;
        }
    }
}
#endif
