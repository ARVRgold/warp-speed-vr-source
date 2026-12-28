#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// Where the game of a map happens. Its bounds often take in open sea or bare desert behind the fence; whoever rides a hoverbike
    /// stays where players start, find loot and jump, and never leads a chase out into nothing.
    /// </summary>
    internal static class MapYard
    {
        const float Near = 36f; static R23PlayableMap known; static readonly List<Vector3> points = new List<Vector3>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { known = null; points.Clear(); }

        static void Learn(R23PlayableMap map)
        {
            if (ReferenceEquals(known, map) && points.Count > 0) return; known = map; points.Clear(); var data = map == null ? null : map.ForgeGameplay; if (data == null) return;
            foreach (var p in data.Ffa) Add(map, p == null ? null : p.position); foreach (var t in data.Teams) if (t != null && t.points != null) foreach (var p in t.points) Add(map, p == null ? null : p.position);
            foreach (var p in data.Caches) Add(map, p == null ? null : p.position); foreach (var p in data.Pads) Add(map, p == null ? null : p.position);
        }
        static void Add(R23PlayableMap map, float[] at) { if (at != null && at.Length == 3) points.Add(map.transform.TransformPoint(new Vector3(at[0], at[1], at[2]))); }

        internal static bool Holds(R23PlayableMap map, Vector3 at)
        {
            Learn(map); if (points.Count == 0) return true; foreach (var p in points) { float x = p.x - at.x, z = p.z - at.z; if (x * x + z * z < Near * Near) return true; } return false;
        }
        /// <summary>The same place, or the nearest one inside.</summary>
        internal static Vector3 Keep(R23PlayableMap map, Vector3 at)
        {
            if (Holds(map, at)) return at; Vector3 best = at; float least = float.MaxValue; foreach (var p in points) { float x = p.x - at.x, z = p.z - at.z, y = (p.y - at.y) * .5f, d = x * x + z * z + y * y; if (d < least) { least = d; best = p; } } return best;
        }
    }
}
#endif
