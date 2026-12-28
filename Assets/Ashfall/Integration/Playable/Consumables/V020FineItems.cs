#if UNITY_6000_0_OR_NEWER
using System;
using System.IO;
using UnityEngine;
namespace Ashfall.Integration.Playable.Consumables
{
    // 0.2.0 ASSETS: painted item meshes (tools/speed-items). Same file names and ids as the old flat-colour items; the
    // meshbin starts with FineMagic and carries, per part: name, vertex count, index count, preparation (0 body,
    // 1 Cap, 2 PeeledFruit), then per vertex position, normal, tangent (w = bitangent sign), uv, metal (13 floats),
    // then int32 indices; after the parts, the albedo (RGB + AO) and surface (normal + smoothness) PNGs, each
    // prefixed by its byte length. Drawn with the guns' painted-skin shader so items and guns share one light.
    public sealed partial class R23VRConsumables
    {
        public const int FineMagic = 0x52323346;
        internal sealed partial class Asset
        {
            Material fine;
            internal Ashfall.Integration.Playable.HandsWeapons.V052GunDetail Detail; // 0.5.2: simpler versions for when it is small on screen
            internal void ReadFine(string kind, BinaryReader reader, int count, Transform cap, ref GameObject peeledFruit)
            {
                if (count < 1 || count > 64) throw new IOException("fine item part count");
                var shader = Resources.Load<Shader>("R26WeaponSkinFine");
                bool painted = shader != null && shader.isSupported;
                if (!painted) shader = Shader.Find("Universal Render Pipeline/Lit");
                if (shader == null) throw new IOException("item shader missing");
                fine = new Material(shader) { name = "V020 item " + kind }; resources.Add(fine);
                if (painted) { fine.SetFloat("_Studio", 0); }
                fine.SetFloat("_Cull", 0);
                if (kind == "banana" && PeelMaterial != null) { PeelMaterial.SetColor("_BaseColor", new Color(.10f, .094f, .10f)); PeelMaterial.SetFloat("_Smoothness", .42f); }   // = baked tape median albedo/smoothness, so the swap from sealed tape to rip strips is seamless
                bool first = true;
                for (int part = 0; part < count; part++)
                {
                    int length = reader.ReadInt32(); if (length < 1 || length > 256) throw new IOException("fine item part name");
                    string name = System.Text.Encoding.UTF8.GetString(reader.ReadBytes(length));
                    int nv = reader.ReadInt32(), nt = reader.ReadInt32(), preparation = reader.ReadInt32();
                    if (nv < 3 || nv > 65000 || nt < 3 || nt > 300000 || nt % 3 != 0 || preparation < 0 || preparation > 2) throw new IOException("fine item mesh limits");
                    var positions = new Vector3[nv]; var normals = new Vector3[nv]; var tangents = new Vector4[nv]; var uvs = new Vector2[nv]; var metal = new Color32[nv]; var indices = new int[nt];
                    for (int i = 0; i < nv; i++)
                    {
                        positions[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        normals[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        tangents[i] = new Vector4(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                        uvs[i] = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                        byte m = (byte)Mathf.Clamp(Mathf.RoundToInt(reader.ReadSingle() * 255f), 0, 255); metal[i] = new Color32(m, 0, 0, 255);
                    }
                    for (int i = 0; i < nt; i++) { indices[i] = reader.ReadInt32(); if (indices[i] < 0 || indices[i] >= nv) throw new IOException("fine item index"); }
                    var mesh = new Mesh(); resources.Add(mesh); mesh.name = kind + "/" + name;
                    mesh.vertices = positions; mesh.normals = normals; mesh.tangents = tangents; mesh.uv = uvs; mesh.colors32 = metal; mesh.triangles = indices; mesh.RecalculateBounds(); if (Detail != null) Detail.Apply(mesh, kind + "#" + part, nv, indices);
                    if (first) { Bounds = mesh.bounds; first = false; } else Bounds.Encapsulate(mesh.bounds);
                    Transform parentPart = Template.transform;
                    if (preparation == 1) parentPart = cap;
                    if (preparation == 2)
                    {
                        if (peeledFruit == null) { peeledFruit = new GameObject("PeeledFruit"); peeledFruit.transform.SetParent(Template.transform, false); peeledFruit.SetActive(false); }
                        parentPart = peeledFruit.transform;
                    }
                    var go = new GameObject(name); go.transform.SetParent(parentPart, false);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh; go.AddComponent<MeshRenderer>().sharedMaterial = fine;
                }
                var albedo = ReadPng(reader, kind + " albedo", false); var surface = ReadPng(reader, kind + " surface", true);
                if (painted) { fine.SetTexture("_AlbedoTex", albedo); fine.SetTexture("_SurfaceTex", surface); }
                else { fine.SetTexture("_BaseMap", albedo); fine.SetColor("_BaseColor", Color.white); fine.SetFloat("_Smoothness", .35f); }
            }
            Texture2D ReadPng(BinaryReader reader, string name, bool linear)
            {
                int length = reader.ReadInt32(); if (length < 8 || length > 16 * 1024 * 1024) throw new IOException(name + " length");
                var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true, linear) { name = "V020 item " + name, wrapMode = TextureWrapMode.Clamp, anisoLevel = 4, filterMode = FilterMode.Trilinear };
                resources.Add(texture);
                if (!texture.LoadImage(reader.ReadBytes(length), true)) throw new IOException(name + " is not a PNG");
                return texture;
            }
        }
    }
}
#endif
