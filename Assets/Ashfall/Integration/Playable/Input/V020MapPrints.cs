#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Input
{
    /// <summary>
    /// The baked left-trigger map prints (since 0.3.1 in color: raw pictures from <c>V020MapPrintBake</c> and <c>V031RaceMapBake</c>,
    /// inked by tools/map-prints/print.py): one north-up PNG per forge map in <c>Resources/V020MapPrints</c>, cropped to the map's
    /// content bounds plus 8 %, one backdrop per race track, and <c>prints.json</c> with each print's rectangle in map-local
    /// metres (Unity X/Z). Never rendered at runtime.
    /// </summary>
    public static class V020MapPrints
    {
        public const string IndexName = "prints";
        const string Folder = "V020MapPrints/";

        [Serializable]
        public sealed class Row
        {
            public string id;
            /// <summary>Print rectangle, map-local metres: X east, Z north.</summary>
            public float minX, minZ, maxX, maxZ;
            /// <summary>A race track's backdrop (id "track:..."): seen at a slant, and the rectangle lies in the picture's own plane. Pitch 0: a map from above.</summary>
            public float yaw, pitch;
            public int width, height;
            public string manifestSha256;
            public Rect Rect { get { return Rect.MinMaxRect(minX, minZ, maxX, maxZ); } }
        }

        [Serializable]
        public sealed class Index { public int version = 1; public Row[] prints = new Row[0]; }

        static Dictionary<string, Row> rows;

        public static string Slug(string id)
        {
            if (string.IsNullOrEmpty(id)) return "";
            return id.StartsWith("forge:", StringComparison.Ordinal) ? id.Substring(6) : id.Replace(':', '-');
        }

        public static Index Parse(string json)
        {
            var index = string.IsNullOrEmpty(json) ? null : JsonUtility.FromJson<Index>(json);
            if (index == null) index = new Index();
            if (index.prints == null) index.prints = new Row[0];
            return index;
        }

        public static Index LoadIndex()
        {
            var asset = Resources.Load<TextAsset>(Folder + IndexName);
            return Parse(asset == null ? null : asset.text);
        }

        public static bool TryRead(string id, out Row row)
        {
            if (rows == null)
            {
                rows = new Dictionary<string, Row>(StringComparer.Ordinal);
                foreach (var r in LoadIndex().prints) if (r != null && !string.IsNullOrEmpty(r.id) && r.maxX > r.minX && r.maxZ > r.minZ) rows[r.id] = r;
            }
            return rows.TryGetValue(id ?? "", out row);
        }

        /// <summary>The print texture, or null when this map has none yet (the tactical map then prints a one-shot overview).</summary>
        public static Texture2D Load(string id)
        {
            Row row;
            return TryRead(id, out row) ? Resources.Load<Texture2D>(Folder + Slug(id)) : null;
        }

        /// <summary>Editor/test hook: forget the cached index after a bake.</summary>
        public static void Reset() { rows = null; }
    }
}
#endif
