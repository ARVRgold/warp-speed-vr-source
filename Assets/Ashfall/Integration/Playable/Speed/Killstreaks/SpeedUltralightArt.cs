#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Loads the ULTRALIGHT's baked art (tools/speed-vehicles/ultralight.py): one skinbin with eight slot meshes plus a
    /// 2048 albedo/surface atlas, drawn with the shipped mobile-safe R26WeaponSkinFine shader (no new shaders). Meshes
    /// and materials are loaded once and shared by every spawn. Slot frames: gondola/glow/turret in gondola space
    /// (turret about its pivot), frame/frameglow about the gimbal hub, duct/ductglow about one duct centre, rotor about
    /// its hub.
    /// </summary>
    internal static class SpeedUltralightArt
    {
        const string ResourcePath = "SpeedVehicles/ultralight";
        internal static readonly string[] Slots = { "duct", "ductglow", "frame", "frameglow", "glow", "gondola", "rotor", "turret" };
        static Dictionary<string, Mesh> meshes;
        static Material finish, volt, pink;
        static bool triedLoad;

        internal static bool Ready => Load();

        internal static MeshRenderer Add(Transform parent, string name, string slot)
        {
            if (!Load()) return null;
            var part = new GameObject(name);
            part.layer = parent.gameObject.layer;
            part.transform.SetParent(parent, false);
            part.AddComponent<MeshFilter>().sharedMesh = meshes[slot];
            var renderer = part.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = slot == "frameglow" ? pink : slot == "glow" || slot == "ductglow" ? volt : finish;
            renderer.shadowCastingMode = ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = LightProbeUsage.Off;
            renderer.reflectionProbeUsage = ReflectionProbeUsage.Off;
            return renderer;
        }

        static bool Load()
        {
            if (triedLoad) return meshes != null;
            triedLoad = true;
            var data = Resources.Load<TextAsset>(ResourcePath);
            var albedo = Resources.Load<Texture2D>(ResourcePath + "-albedo");
            var surface = Resources.Load<Texture2D>(ResourcePath + "-surface");
            var fine = Resources.Load<Shader>("R26WeaponSkinFine");
            var lit = Shader.Find("Universal Render Pipeline/Lit");
            if (data == null || albedo == null || surface == null || fine == null || !fine.isSupported || lit == null)
            {
                Debug.LogWarning("WARP ULTRALIGHT art unavailable (resources or shader missing); the killstreak stays unused.");
                return false;
            }

            var loaded = new Dictionary<string, Mesh>();
            try
            {
                using (var reader = new BinaryReader(new MemoryStream(data.bytes, false)))
                {
                    if (reader.ReadInt32() != 0x53363252 || reader.ReadInt32() != 2 || reader.ReadInt32() != Slots.Length)
                        throw new InvalidDataException("ultralight skinbin header");
                    for (int s = 0; s < Slots.Length; s++)
                    {
                        int length = reader.ReadInt32();
                        if (length < 1 || length > 16) throw new InvalidDataException("ultralight slot name");
                        string name = Encoding.ASCII.GetString(reader.ReadBytes(length));
                        if (Array.IndexOf(Slots, name) < 0 || loaded.ContainsKey(name) || reader.ReadInt32() != 0)
                            throw new InvalidDataException("ultralight slot " + name);
                        loaded.Add(name, ReadMesh(reader, name));
                    }
                    if (reader.BaseStream.Position != reader.BaseStream.Length)
                        throw new InvalidDataException("ultralight skinbin trailing bytes");
                }
            }
            catch (Exception error) when (error is IOException || error is InvalidDataException)
            {
                foreach (var mesh in loaded.Values) Object.Destroy(mesh);
                Debug.LogWarning("WARP ULTRALIGHT art unavailable: " + error.Message);
                return false;
            }

            finish = new Material(fine) { name = "Ultralight baked finishes", hideFlags = HideFlags.DontSave };
            finish.SetTexture("_AlbedoTex", albedo);
            finish.SetTexture("_SurfaceTex", surface);
            volt = Lamp(lit, "Ultralight volt lamps", new Color(.55f, .78f, .10f), new Color(.80f, 1.05f, .20f));
            pink = Lamp(lit, "Ultralight pink lamps", new Color(.80f, .12f, .40f), new Color(1.1f, .20f, .55f));
            meshes = loaded;
            Debug.Log("WARP ULTRALIGHT art loaded: " + loaded.Count + " slots");
            return true;
        }

        static Material Lamp(Shader lit, string name, Color baseColor, Color emission)
        {
            var material = new Material(lit) { name = name, hideFlags = HideFlags.DontSave };
            material.color = baseColor;
            material.EnableKeyword("_EMISSION");
            material.SetColor("_EmissionColor", emission);
            return material;
        }

        static Mesh ReadMesh(BinaryReader reader, string name)
        {
            int vertices = reader.ReadInt32(), indices = reader.ReadInt32();
            if (vertices < 1 || vertices > 65535 || indices < 3 || indices > 196605 || indices % 3 != 0 ||
                reader.BaseStream.Length - reader.BaseStream.Position < vertices * 52L + indices * 4L)
                throw new InvalidDataException("ultralight mesh size " + name);
            var positions = new Vector3[vertices];
            var normals = new Vector3[vertices];
            var tangents = new Vector4[vertices];
            var uv = new Vector2[vertices];
            var metals = new Color32[vertices];
            for (int i = 0; i < vertices; i++)
            {
                positions[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                normals[i] = new Vector3(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                tangents[i] = new Vector4(reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle(), reader.ReadSingle());
                uv[i] = new Vector2(reader.ReadSingle(), reader.ReadSingle());
                uint packed = reader.ReadUInt32();
                metals[i] = new Color32((byte)packed, 0, 0, 255);
                if (!Finite(positions[i].sqrMagnitude) || !Finite(normals[i].sqrMagnitude) ||
                    !Finite(tangents[i].sqrMagnitude) || !Finite(uv[i].sqrMagnitude))
                    throw new InvalidDataException("ultralight mesh vertex " + name);
            }
            var triangles = new int[indices];
            for (int i = 0; i < indices; i++)
            {
                triangles[i] = reader.ReadInt32();
                if ((uint)triangles[i] >= (uint)vertices) throw new InvalidDataException("ultralight mesh index " + name);
            }
            var mesh = new Mesh { name = "Ultralight " + name, hideFlags = HideFlags.DontSave };
            mesh.vertices = positions;
            mesh.normals = normals;
            mesh.tangents = tangents;
            mesh.uv = uv;
            mesh.colors32 = metals;
            mesh.triangles = triangles;
            mesh.UploadMeshData(true);
            return mesh;
        }

        static bool Finite(float value) => !float.IsNaN(value) && !float.IsInfinity(value);
    }
}
#endif
