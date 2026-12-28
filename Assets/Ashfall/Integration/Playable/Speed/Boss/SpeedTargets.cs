#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>Things you can shoot, cut and ram that are not alive: amps, locks, a bike. Bullets and blades find them the way they find a bot.</summary>
    public static class SpeedTargets
    {
        sealed class Entry { public string Id; public Func<float, Vector3, float> Hit; }
        static readonly Dictionary<Collider, Entry> all = new Dictionary<Collider, Entry>();

        /// <summary>hit: damage as the gun would do it to a bot, and where; returns what it took off (0: it shrugged).</summary>
        public static void Add(Collider c, string id, Func<float, Vector3, float> hit) { if (c != null && hit != null) all[c] = new Entry { Id = id, Hit = hit }; }
        public static void Remove(Collider c) { if (!ReferenceEquals(c, null)) all.Remove(c); }
        internal static bool Has(Collider c) { return c != null && all.ContainsKey(c); }
        internal static string Id(Collider c) { Entry e; return c != null && all.TryGetValue(c, out e) ? e.Id : null; }
        internal static bool Hit(Collider c, float damage, Vector3 at, out float loss)
        {
            loss = 0f; Entry e; if (c == null || !all.TryGetValue(c, out e)) return false;
            loss = Mathf.Max(0f, e.Hit(damage, at)); return true;
        }
        /// <summary>A blast touches every target within its radius.</summary>
        internal static void Blast(Vector3 centre, float radius, float damage)
        {
            if (all.Count == 0 || !(radius > 0f)) return;
            foreach (var pair in new List<KeyValuePair<Collider, Entry>>(all))
            {
                if (pair.Key == null) { all.Remove(pair.Key); continue; }
                if (!pair.Key.enabled) continue; Vector3 p = pair.Key.ClosestPoint(centre); float d = Vector3.Distance(p, centre);
                if (d < radius) pair.Value.Hit(damage * Mathf.Lerp(1f, .34f, d / radius), p);
            }
        }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { all.Clear(); }
    }
}
#endif
