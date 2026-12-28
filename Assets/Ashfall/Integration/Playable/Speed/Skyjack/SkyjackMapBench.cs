#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using System;
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the race map's bake (Editor/Playable/V031RaceMapBake) needs from a course: the scenery standing alone, and the line. Never in a build.</summary>
    public sealed class SkyjackMapBench
    {
        SkyjackStage stage;
        public string Id;
        public Transform Root { get { return stage.transform; } }
        public bool Ready { get { return stage != null && stage.Ready; } }
        public string Failure { get { return stage == null ? "no stage" : stage.Failure; } }
        public static string[] Ids() { var ids = new List<string>(); foreach (var c in SkyjackCourses.All) if (c.Installed && !c.Reversed) ids.Add(c.Id); return ids.ToArray(); }

        public static SkyjackMapBench Load(string id, Transform parent, Camera view)
        {
            var bench = new SkyjackMapBench { Id = id, stage = SkyjackStage.Create(parent) };
            bench.stage.StartCoroutine(bench.stage.Prepare(SkyjackCourses.Find(id), view));
            return bench;
        }

        /// <summary>Scenery only: no rings, gold, launch strip, sky or sparks, everything near enough to be drawn, and no haze.</summary>
        public List<string> Undress()
        {
            var gone = new List<string>();
            stage.Show(true);
            stage.World.ShowGates(0);
            stage.World.Material.SetVector("_MistRange", new Vector4(1e6f, 2e6f, 0, 0));
            foreach (Transform t in stage.transform)
                if (t.name.StartsWith("Gate ", StringComparison.Ordinal) || t.name == "Gold ring" || t.name == "Apricot sky" || t.name == "Catapult" || t.name == "Wake sparks" || t.name == "Debris" || t.name.StartsWith("Glint", StringComparison.Ordinal))
                { t.gameObject.SetActive(false); gone.Add(t.name); }
            return gone;
        }

        public float Length { get { return T.Length; } }
        /// <summary>The line every `step` meters: x, y, z in the course's own space.</summary>
        public float[] Line(float step)
        {
            int n = Mathf.FloorToInt(T.Length / step); var o = new float[n * 3];
            for (int i = 0; i < n; i++) { var p = T.At(i * T.Length / n); o[i * 3] = p.x; o[i * 3 + 1] = p.y; o[i * 3 + 2] = p.z; }
            return o;
        }
        public float[] Golds()
        {
            var o = new List<float>(); foreach (var g in stage.World.Golds) { o.Add(g.Centre.x); o.Add(g.Centre.y); o.Add(g.Centre.z); o.Add(g.S); }
            return o.ToArray();
        }
        public float[] Hazards()
        {
            var o = new List<float>(); foreach (var h in stage.World.Hazards) { var p = T.At(h.S); o.Add(p.x); o.Add(p.y); o.Add(p.z); o.Add(h.S); }
            return o.ToArray();
        }
        public void Drop() { if (stage != null) UnityEngine.Object.Destroy(stage.gameObject); stage = null; }
    }
}
#endif
