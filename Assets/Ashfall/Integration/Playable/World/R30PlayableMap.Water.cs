#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.World
{
    /// <summary>
    /// 0.3.0: water is only painted on (you wade through it), but hoverbikes ride on it and the flood of GRAVITY RUN rises out of it.
    /// Every surface whose material is called "..._water" goes into a coarse grid of triangles while the map loads.
    /// </summary>
    public sealed partial class R23PlayableMap
    {
        const float WaterCell = 8f, WaterMargin = 24f, WaterReach = 440f; const int WaterCellCap = 24000;
        readonly Dictionary<long, List<Vector3>> water = new Dictionary<long, List<Vector3>>(); int waterCells;
        static long WaterKey(int x, int z) { return ((long)x << 32) ^ (uint)z; }

        void NoteWater(int material, Vector3[] at, int[] tris)
        {
            if (manifest == null || manifest.materials == null || material < 0 || material >= manifest.materials.Length) return;
            string name = manifest.materials[material].name; if (string.IsNullOrEmpty(name) || !name.EndsWith("_water", StringComparison.Ordinal)) return;
            // Only water somebody can get to: a sea that runs to the horizon filled the grid with its far end and left the beach dry (RELAY).
            int cx0 = Mathf.FloorToInt(Mathf.Max(localBounds.min.x - WaterMargin, -WaterReach) / WaterCell), cx1 = Mathf.FloorToInt(Mathf.Min(localBounds.max.x + WaterMargin, WaterReach) / WaterCell);
            int cz0 = Mathf.FloorToInt(Mathf.Max(localBounds.min.z - WaterMargin, -WaterReach) / WaterCell), cz1 = Mathf.FloorToInt(Mathf.Min(localBounds.max.z + WaterMargin, WaterReach) / WaterCell);
            for (int i = 0; i + 2 < tris.Length; i += 3)
            {
                Vector3 a = at[tris[i]], b = at[tris[i + 1]], c = at[tris[i + 2]]; if (Mathf.Abs(Vector3.Cross(b - a, c - a).normalized.y) < .5f) continue;
                int x0 = Mathf.FloorToInt(Mathf.Min(a.x, Mathf.Min(b.x, c.x)) / WaterCell), x1 = Mathf.FloorToInt(Mathf.Max(a.x, Mathf.Max(b.x, c.x)) / WaterCell), z0 = Mathf.FloorToInt(Mathf.Min(a.z, Mathf.Min(b.z, c.z)) / WaterCell), z1 = Mathf.FloorToInt(Mathf.Max(a.z, Mathf.Max(b.z, c.z)) / WaterCell);
                x0 = Mathf.Max(x0, cx0); x1 = Mathf.Min(x1, cx1); z0 = Mathf.Max(z0, cz0); z1 = Mathf.Min(z1, cz1); if (x0 > x1 || z0 > z1) continue;
                if (((long)x1 - x0 + 1) * ((long)z1 - z0 + 1) > WaterCellCap || waterCells > WaterCellCap * 4) continue;
                for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) { List<Vector3> list; long key = WaterKey(x, z); if (!water.TryGetValue(key, out list)) water[key] = list = new List<Vector3>(6); list.Add(a); list.Add(b); list.Add(c); waterCells++; }
            }
        }

        public bool HasWater { get { return water.Count > 0; } }
        /// <summary>The highest water surface over or under a point, no higher than above over it.</summary>
        public bool WaterAt(Vector3 world, float above, out float y)
        {
            y = 0f; if (water.Count == 0) return false; Vector3 p = transform.InverseTransformPoint(world); List<Vector3> list;
            if (!water.TryGetValue(WaterKey(Mathf.FloorToInt(p.x / WaterCell), Mathf.FloorToInt(p.z / WaterCell)), out list)) return false;
            bool found = false; float best = float.NegativeInfinity;
            for (int i = 0; i < list.Count; i += 3)
            {
                Vector3 a = list[i], b = list[i + 1], c = list[i + 2]; float d = (b.z - c.z) * (a.x - c.x) + (c.x - b.x) * (a.z - c.z); if (Mathf.Abs(d) < 1e-6f) continue;
                float u = ((b.z - c.z) * (p.x - c.x) + (c.x - b.x) * (p.z - c.z)) / d, v = ((c.z - a.z) * (p.x - c.x) + (a.x - c.x) * (p.z - c.z)) / d, w = 1f - u - v; if (u < -.001f || v < -.001f || w < -.001f) continue;
                float h = u * a.y + v * b.y + w * c.y; if (h > p.y + above || h <= best) continue; best = h; found = true;
            }
            if (found) y = transform.TransformPoint(new Vector3(p.x, best, p.z)).y; return found;
        }
    }
}
#endif
