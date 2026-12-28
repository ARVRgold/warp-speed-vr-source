#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Where a sheet can hang in front of your eyes without a wall, a wardrobe or a thin pillar cutting through it. Indoor maps
    /// rarely leave 1.6 m free straight ahead: first other directions are tried, then the sheet comes closer at the same size to the eye.
    /// </summary>
    public static class ClearSpot
    {
        public static readonly float[] Turns = { 25f, -25f, 45f, -45f, 70f, -70f, 100f, -100f, 135f, -135f, 180f };
        const int Solid = (1 << 0) | (1 << 8); const float Skin = .1f;

        /// <summary>How far a sheet this large at "distance" can hang that way; never less than "least".</summary>
        public static float Free(Vector3 eye, Vector3 way, float halfWidth, float halfHeight, float distance, float least)
        {
            float free = distance; Vector3 side = Vector3.Cross(Vector3.up, way); RaycastHit hit;
            for (int row = -1; row <= 1; row++) for (int col = -3; col <= 3; col++)
            {
                Vector3 ray = way + side * (halfWidth / distance * col / 3f) + Vector3.up * (halfHeight / distance * row); float length = ray.magnitude;
                if (Physics.Raycast(eye, ray / length, out hit, (distance + Skin) * length, Solid, QueryTriggerInteraction.Ignore)) free = Mathf.Min(free, hit.distance / length - Skin);
            }
            return Mathf.Max(least, free);
        }

        /// <summary>The nearest direction to "way" with real room ("enough"), or the roomiest one. "way" is level and turned in place.</summary>
        public static float Find(Vector3 eye, ref Vector3 way, float halfWidth, float halfHeight, float distance, float least, float enough)
        {
            float best = Free(eye, way, halfWidth, halfHeight, distance, least); if (best >= enough) return best;
            Vector3 ahead = way;
            for (int i = 0; i < Turns.Length; i++)
            {
                Vector3 turned = Quaternion.Euler(0f, Turns[i], 0f) * ahead; float free = Free(eye, turned, halfWidth, halfHeight, distance, least);
                if (free > best + .15f) { best = free; way = turned; if (best >= enough) break; }
            }
            return best;
        }
    }
}
#endif
