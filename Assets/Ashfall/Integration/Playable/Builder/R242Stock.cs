#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace Ashfall.Integration.Playable.Builder
{
    [Serializable]
    public sealed class R242StockEntry
    {
        public string key, name, category;
        public int team; // Source uses A=1, B=2; -1 is prematch.
        public bool model, trigger, alternate, cutout;
        public float x, y, z;
        public Vector3 Size { get { return new Vector3(x, y, z); } }
        public bool Marker { get { return team != 0 || trigger; } }
    }

    [Serializable]
    public sealed class R242Stock
    {
        public const int PieceCount = 449, SurfaceCount = 280;
        public R242StockEntry[] pieces, surfaces;
        const string Path = "R242Stock/";
        static R242Stock instance;
        static readonly Dictionary<int, R26BuilderTemplate> models = new Dictionary<int, R26BuilderTemplate>();
        static readonly Dictionary<int, Material> pages = new Dictionary<int, Material>();
        public static R242Stock Catalog
        {
            get
            {
                if (instance == null)
                {
                    var asset = Resources.Load<TextAsset>(Path + "catalog");
                    if (asset != null)
                    {
                        try { instance = JsonUtility.FromJson<R242Stock>(asset.text); }
                        catch (ArgumentException error) { Debug.LogWarning("Builder stock catalog: " + error.Message); }
                        finally { Resources.UnloadAsset(asset); }
                    }
                    if (instance?.pieces?.Length != PieceCount || instance?.surfaces?.Length != SurfaceCount)
                        instance = new R242Stock { pieces = Array.Empty<R242StockEntry>(), surfaces = Array.Empty<R242StockEntry>() };
                }
                return instance;
            }
        }
        public static R242StockEntry Piece(int id) { return id > 0 && id <= Catalog.pieces.Length ? Catalog.pieces[id - 1] : null; }
        public static R242StockEntry Surface(int id) { return id > 0 && id <= Catalog.surfaces.Length ? Catalog.surfaces[id - 1] : null; }
        public static R26BuilderTemplate Template(R26BuilderPiece p)
        {
            var entry = Piece(p.stock);
            if (entry == null || !entry.model) return R26BuilderMeshes.Get(p.Shape);
            if (models.TryGetValue(p.stock, out var result)) return result;
            var data = Resources.Load<TextAsset>(Path + "m" + p.stock.ToString("D3"));
            if (data == null) return R26BuilderMeshes.Get(p.Shape);
            try
            {
                using (var stream = new MemoryStream(data.bytes, false))
                using (var r = new BinaryReader(stream))
                {
                    if (r.ReadUInt32() != 0x31304253) throw new InvalidDataException(entry.key);
                    int n = r.ReadInt32(), k = r.ReadInt32();
                    if (n <= 0 || n > 65535 || k < 3 || k % 3 != 0 || 12L + n * 19L + k * 2L != stream.Length) throw new InvalidDataException(entry.key);
                    result = new R26BuilderTemplate { Vertices = new Vector3[n], Normals = new Vector3[n], Triangles = new int[k],
                        SourceUV = new Vector2[n], SourceColor = new Color32[n], Tile = new ushort[n] };
                    for (int i = 0; i < n; i++)
                    {
                        result.Vertices[i] = new Vector3(r.ReadInt16(), r.ReadInt16(), r.ReadInt16()) / 65534f;
                        result.Normals[i] = new Vector3(r.ReadSByte(), r.ReadSByte(), r.ReadSByte()).normalized;
                        result.SourceColor[i] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), r.ReadByte());
                        result.SourceUV[i] = new Vector2(Mathf.HalfToFloat(r.ReadUInt16()), Mathf.HalfToFloat(r.ReadUInt16()));
                        result.Tile[i] = r.ReadUInt16();
                    }
                    for (int i = 0; i < k; i++) result.Triangles[i] = r.ReadUInt16();
                    var mesh = new Mesh { name = entry.name, hideFlags = HideFlags.DontSave, vertices = result.Vertices, normals = result.Normals,
                        triangles = result.Triangles, uv = result.SourceUV, colors32 = result.SourceColor };
                    result.Mesh = result.Collision = mesh;
                }
            }
            finally { Resources.UnloadAsset(data); }
            models.Add(p.stock, result);
            return result;
        }

        internal static Material Page(int page, bool transparent, bool preview)
        {
            int key = page + (transparent ? 32 : 0) + (preview ? 64 : 0);
            if (pages.TryGetValue(key, out var material)) return material;
            material = new Material(Resources.Load<Shader>("R242StockSurface")) { name = "Builder materials " + page, hideFlags = HideFlags.DontSave, enableInstancing = true };
            string path = Path + page.ToString("D2");
            material.SetTexture("_PageColor", Resources.Load<Texture2D>(path + "c"));
            material.SetTexture("_PageSurface", Resources.Load<Texture2D>(path + "s"));
            if (transparent)
            {
                material.SetInt("_Src", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
                material.SetInt("_Dst", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
                material.SetInt("_Cull", 0); material.SetInt("_ZWrite", 0); material.renderQueue = 3000;
            }
            if (preview) { material.renderQueue = 4110; material.SetFloat("_Preview",1); }
            pages.Add(key, material);
            return material;
        }
    }
}
#endif
