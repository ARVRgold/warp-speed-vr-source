#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Builder
{
    // Reuse the working buffers across cells. One submesh per visible material page and blend mode.
    internal sealed class R242StockBatch
    {
        readonly List<Vector3> positions = new List<Vector3>(), normals = new List<Vector3>();
        readonly List<Vector4> coordinates = new List<Vector4>();
        readonly List<Color32> colors = new List<Color32>();
        readonly Dictionary<int, List<int>> indices = new Dictionary<int, List<int>>();
        readonly List<Material> materials = new List<Material>();
        public int VertexCount { get { return positions.Count; } }
        public void Clear()
        {
            positions.Clear(); normals.Clear(); coordinates.Clear(); colors.Clear(); materials.Clear();
            foreach (var group in indices.Values) group.Clear();
        }
        public void Add(R26BuilderPiece piece, Vector3 origin)
        {
            var template = R242Stock.Template(piece);
            var entry = R242Stock.Piece(piece.stock);
            Vector3 scale = piece.Size, center = piece.Position - origin;
            Quaternion rotation = piece.Rotation;
            var inverse = new Vector3(1 / scale.x, 1 / scale.y, 1 / scale.z);
            int start = positions.Count;
            Color32 tint = R26BuilderRules.PaletteColor(piece.color);
            int stockMaterial = R242Stock.Surface(piece.stockMaterial) != null ? piece.stockMaterial : 0;
            bool marker = entry != null && entry.Marker && !entry.model;
            if (marker) tint = entry.trigger ? (Color32)new Color(.1f,.8f,.72f,.14f) :
                (Color32)Color.HSVToRGB(Mathf.Repeat((entry.team-1)*.137f,.95f),.75f,1);
            for (int i = 0; i < template.Vertices.Length; i++)
            {
                Vector3 v = template.Vertices[i], normal = template.Normals[i];
                int tile = stockMaterial != 0 ? stockMaterial : template.Tile == null ? 0 : template.Tile[i];
                var uv = template.SourceUV != null ? template.SourceUV[i] : Project(v, normal, scale);
                var color = tint;
                if (template.SourceColor != null && stockMaterial == 0)
                {
                    var source = template.SourceColor[i];
                    color = new Color32((byte)((source.r*tint.r+127)/255),(byte)((source.g*tint.g+127)/255),
                        (byte)((source.b*tint.b+127)/255),source.a);
                }
                bool cutout = tile > 0 && R242Stock.Surface(tile)?.cutout == true;
                positions.Add(center + rotation * Vector3.Scale(v, scale));
                normals.Add((rotation * Vector3.Scale(normal, inverse)).normalized);
                coordinates.Add(new Vector4(uv.x, uv.y, tile % 16, piece.finish + (tile > R242Stock.SurfaceCount ? 8 : cutout ? 4 : 0)));
                colors.Add(color);
            }
            for (int j = 0; j < template.Triangles.Length; j += 3)
            {
                int first = template.Triangles[j];
                int tile = stockMaterial != 0 ? stockMaterial : template.Tile == null ? 0 : template.Tile[first];
                int page = tile / 16 + (colors[start + first].a < 255 || tile > R242Stock.SurfaceCount ? 32 : 0);
                if (!indices.TryGetValue(page, out var list)) indices.Add(page, list = new List<int>());
                list.Add(start + first); list.Add(start + template.Triangles[j + 1]); list.Add(start + template.Triangles[j + 2]);
            }
        }
        static Vector2 Project(Vector3 position, Vector3 normal, Vector3 size)
        {
            var p = Vector3.Scale(position, size);
            var n = new Vector3(Mathf.Abs(normal.x), Mathf.Abs(normal.y), Mathf.Abs(normal.z));
            return n.y >= n.x && n.y >= n.z ? new Vector2(p.x,p.z) : n.x >= n.z ? new Vector2(p.z,p.y) : new Vector2(p.x,p.y);
        }
        public void Bake(Mesh mesh, MeshRenderer renderer, bool preview)
        {
            mesh.Clear();
            mesh.indexFormat = positions.Count > 65535 ? IndexFormat.UInt32 : IndexFormat.UInt16;
            mesh.SetVertices(positions); mesh.SetNormals(normals); mesh.SetColors(colors); mesh.SetUVs(0,coordinates);
            int count = 0;
            foreach (var group in indices.Values) if (group.Count > 0) count++;
            mesh.subMeshCount = count;
            int slot = 0;
            foreach (var pair in indices)
            {
                if (pair.Value.Count == 0) continue;
                mesh.SetTriangles(pair.Value, slot++, false);
                materials.Add(R242Stock.Page(pair.Key % 32, pair.Key >= 32, preview));
            }
            mesh.RecalculateBounds();
            renderer.SetSharedMaterials(materials);
        }
    }
}
#endif
