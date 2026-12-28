#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Photo-tool support (Editor/Playable/SkyjackPhotos.cs): builds the ENCORE course and the rival craft
    // without the game loop, and names preset camera shots per course section. All positions are race-root local.
    public static class SkyjackPreview
    {
        public static readonly Vector3 RootPosition = new Vector3(0, 600, 0);
        public static readonly string[] Presets = { "guitar", "drums", "horn", "keys", "piano", "organ", "harp", "arena", "gates", "rivals", "threat", "chicane", "loop", "tricks", "all" };

        public static GameObject Build(out string report)
        {
            var go = new GameObject("ENCORE preview");
            go.transform.position = RootPosition;
            var watch = Stopwatch.StartNew();
            var world = new SkyjackWorld(go.transform, null);
            double worldMs = watch.Elapsed.TotalMilliseconds;
            watch.Restart();
            var racers = new SkyjackRacers(go.transform, world.Builder, world.Material, null);
            golds.Clear();
            foreach (var g in world.Golds) golds.Add((g.Centre, g.Normal));
            double racerMs = watch.Elapsed.TotalMilliseconds;
            foreach (Transform t in go.transform) if (t.name.StartsWith("Gate ") || t.name == "Gold ring") t.gameObject.SetActive(true);

            // Rival line-up in open sky south of the start, for the "rivals" preset. A sour note hangs beside them.
            for (int i = 0; i < racers.All.Count; i++)
            {
                var r = racers.All[i];
                r.Body.localPosition = LineupAt + new Vector3((i - 2) * 9, 0, 0);
                r.Body.localRotation = Quaternion.identity;
                if (r.Tag != null) r.Tag.gameObject.SetActive(false);
            }
            foreach (Transform t in go.transform)
                if (t.name == "Sour note") { t.gameObject.SetActive(true); t.localPosition = LineupAt + new Vector3(0, 6, 6); t.localScale = Vector3.one * 1.3f; break; }

            racers.PreviewTricks(TricksAt);
            // Hit bursts frozen 0.2 s in, east of the line-up, for the "bursts" preset.
            racers.PreviewBurst(1, LineupAt + new Vector3(0, 0, 60), .2f);
            racers.PreviewBurst(racers.All.Count, LineupAt + new Vector3(14, 0, 60), .2f);
            world.PreviewSparks(LineupAt + new Vector3(-14, 0, 60), 6);
            // A sour note lobbed back at the eye, its tracer, and the threat compass, for the "threat" preset.
            racers.PreviewThreat(ThreatEye, Quaternion.identity, ThreatEye + new Vector3(7, 2.5f, 30), new Vector3(-7, -2.5f, -30).normalized * SkyjackRacers.ShotSpeed);

            var totals = new SortedDictionary<string, int>();
            int all = 0, renderers = 0;
            foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
            {
                if (mf.sharedMesh == null) continue;
                string key = mf.name;
                int space = key.IndexOfAny("0123456789".ToCharArray());
                if (space > 0) key = key.Substring(0, space).Trim();
                totals.TryGetValue(key, out int n);
                totals[key] = n + mf.sharedMesh.vertexCount;
                all += mf.sharedMesh.vertexCount; renderers++;
            }
            var sb = new StringBuilder();
            sb.AppendLine("ENCORE preview: world built in " + worldMs.ToString("0") + " ms, racers in " + racerMs.ToString("0") + " ms");
            sb.AppendLine("total vertices " + all + " in " + renderers + " meshes; carved boxes " + world.Carved);
            foreach (var kv in totals) sb.AppendLine("  " + kv.Key.PadRight(28) + kv.Value);
            report = sb.ToString();
            report += world.HazardsReport();
            return go;
        }

        static readonly List<(Vector3 centre, Vector3 normal)> golds = new List<(Vector3, Vector3)>();

        public static readonly Vector3 LineupAt = new Vector3(300, 260, 450); // open sky above the arena centre
        static readonly Vector3 TricksAt = LineupAt + new Vector3(0, 40, 0);
        static readonly Vector3 ThreatEye = LineupAt + new Vector3(-80, 0, 0);

        // Keep the sky dome around the camera, as the race does every frame.
        public static void FollowSky(GameObject preview, Vector3 eyeLocal)
        {
            var sky = preview.transform.Find("Apricot sky");
            if (sky != null) sky.localPosition = eyeLocal;
        }

        public struct Shot { public string Name; public Vector3 Eye, Target; }

        public static List<Shot> Shots(string preset)
        {
            var list = new List<Shot>();
            switch (preset)
            {
                case "guitar": Section(list, "guitar", -20, T.ControlS[T.BodyExit] + 40); break;
                case "drums": Section(list, "drums", T.ControlS[T.Kick] - 160, T.ControlS[T.HornIn] - 20); break;
                case "horn": Section(list, "horn", T.ControlS[T.HornIn] - 40, T.ControlS[T.HornOut] + 60); break;
                case "keys": Section(list, "keys", T.ControlS[T.Keys] - 30, T.ControlS[T.Piano]); break;
                case "piano": Section(list, "piano", T.ControlS[T.Piano] - 40, T.ControlS[T.Organ]); break;
                case "organ": Section(list, "organ", T.ControlS[T.Organ] - 20, T.ControlS[T.OrganEnd] + 80); break;
                case "harp": Section(list, "harp", T.ControlS[T.Harp] - 160, T.ControlS[T.Harp] + 90); break;
                case "arena":
                    Add(list, "arena-stacks-west", new Vector3(-150, -30, 420), new Vector3(-300, 10, 520));
                    Add(list, "arena-stacks-south", new Vector3(320, -25, -330), new Vector3(300, 10, -490));
                    Add(list, "arena-stacks-east", new Vector3(760, -20, 900), new Vector3(920, 10, 800));
                    Add(list, "arena-start-grid", new Vector3(0, 4, -22), new Vector3(0, 0, 60));
                    Add(list, "arena-sea-level", new Vector3(200, -60, -200), new Vector3(300, -45, 300));
                    Add(list, "arena-notes", new Vector3(150, 90, 300), new Vector3(300, 80, 600));
                    Add(list, "arena-high", new Vector3(300, 230, 250), new Vector3(300, -60, 600));
                    break;
                case "gates":
                {
                    Add(list, "gate-start-approach", T.At(-40) + T.Up(-40) * 2, T.At(0));
                    Add(list, "gate-start-side", T.At(0) + T.Right(0) * 26 + T.Up(0) * 4, T.At(0));
                    float g5 = T.GateS[5];
                    Add(list, "gate-approach-60m", T.At(g5 - 60) + T.Up(g5 - 60) * 1.5f, T.At(g5));
                    Add(list, "gate-close", T.At(g5 - 16) + T.Right(g5) * 5 + T.Up(g5) * 3, T.At(g5));
                    Add(list, "gate-side", T.At(g5) + T.Right(g5) * 30 + T.Up(g5) * 6, T.At(g5));
                    Add(list, "gate-through", T.At(g5 - 4) + T.Up(g5) * 4, T.At(g5 + 60));
                    for (int i = 0; i < T.GateS.Length; i++)
                        if (T.GateRadius(T.GateS[i]) < 11)
                        {
                            float gs = T.GateS[i];
                            Add(list, "gate-tube-approach", T.At(gs - 30), T.At(gs));
                            Add(list, "gate-tube-close", T.At(gs - 10) + T.Right(gs) * 3 + T.Up(gs) * 2, T.At(gs));
                            break;
                        }
                    for (int k = 0; k < golds.Count; k++)
                    {
                        var (c, nrm) = golds[k];
                        Add(list, "gold-" + (k + 1) + "-approach", c - nrm * 35 + Vector3.up * 2, c);
                        Add(list, "gold-" + (k + 1) + "-close", c - nrm * 12 + Vector3.Cross(Vector3.up, nrm) * 4 + Vector3.up * 2, c);
                    }
                    break;
                }
                case "tricks":
                    for (int i = 0; i < 3; i++)
                    {
                        Vector3 at = TricksAt + new Vector3((i - 1) * 10, 0, 0);
                        Add(list, "headliner-" + (i + 1) + "-front", at + new Vector3(2.8f, 1.6f, 4.4f), at);
                        Add(list, "headliner-" + (i + 1) + "-chase", at + new Vector3(-1.4f, 1.9f, -5.6f), at + Vector3.forward * 2);
                    }
                    Add(list, "headliners", TricksAt + new Vector3(5, 4, 17), TricksAt);
                    Add(list, "pedals", TricksAt + new Vector3(0, 11.4f, 9.5f), TricksAt + new Vector3(0, 10, 0));
                    Add(list, "pedal-hanging", TricksAt + new Vector3(-20, 11, -7), TricksAt + new Vector3(-20, 10, 0));
                    Add(list, "ghost", TricksAt + new Vector3(18, 11.4f, -6), TricksAt + new Vector3(20, 10, 0));
                    break;
                case "rivals":
                    for (int i = 0; i < 5; i++)
                    {
                        Vector3 at = LineupAt + new Vector3((i - 2) * 9, 0, 0);
                        Add(list, "rival-" + (i + 1) + "-front", at + new Vector3(2.6f, 1.6f, 4.2f), at);
                        Add(list, "rival-" + (i + 1) + "-chase", at + new Vector3(-1.2f, 1.8f, -5.5f), at + Vector3.forward * 2);
                    }
                    Add(list, "rivals-front", LineupAt + new Vector3(0, 2, 16), LineupAt);
                    Add(list, "rivals-three-quarter", LineupAt + new Vector3(14, 5, 12), LineupAt);
                    Add(list, "rivals-behind", LineupAt + new Vector3(0, 3, -14), LineupAt);
                    Add(list, "rivals-behind-40m", LineupAt + new Vector3(0, 6, -40), LineupAt);
                    Add(list, "rivals-side", LineupAt + new Vector3(30, 1, 0), LineupAt);
                    Add(list, "rivals-above", LineupAt + new Vector3(0, 22, -4), LineupAt);
                    break;
                case "hazards":
                    // Each hazard site: flight-line views from 120 m and 40 m out, and a close view from the side.
                    for (int k = 0; k < SkyjackWorld.HazardShots.Count; k++)
                    {
                        var h = SkyjackWorld.HazardShots[k];
                        string n = "hz-" + (k + 1).ToString("00") + "-" + h.Name.ToLowerInvariant().Replace(' ', '-');
                        Add(list, n + "-120m", T.At(h.S - 120) + T.Up(h.S - 120) * 1.5f, T.At(h.S));
                        Add(list, n + "-40m", T.At(h.S - 40) + T.Up(h.S - 40) * 1.2f, T.At(h.S));
                        Add(list, n + "-side", T.At(h.S - 22) + T.Right(h.S) * 46 + T.Up(h.S) * 12, T.At(h.S) - T.Up(h.S) * 4);
                    }
                    break;
                case "bursts":
                    Add(list, "burst-near", LineupAt + new Vector3(7, 1, 47), LineupAt + new Vector3(7, 0, 60));
                    Add(list, "burst-rival", LineupAt + new Vector3(0, 1, 50), LineupAt + new Vector3(0, 0, 60));
                    Add(list, "burst-sour", LineupAt + new Vector3(14, 1, 51), LineupAt + new Vector3(14, 0, 60));
                    Add(list, "burst-ring", LineupAt + new Vector3(-14, 1, 46), LineupAt + new Vector3(-14, 0, 60));
                    break;
                case "chicane": Section(list, "chicane", T.ControlS[T.BodyExit] - 20, T.ControlS[T.ChicaneEnd] + 60); break;
                case "loop": Section(list, "loop", T.ControlS[T.OrganEnd] - 30, T.ControlS[T.CorkscrewEnd] + 60); break;
                case "threat":
                    Add(list, "threat-pov", ThreatEye, ThreatEye + new Vector3(0, -.6f, 10));
                    Add(list, "threat-pov-wide", ThreatEye + new Vector3(0, 0, -.3f), ThreatEye + new Vector3(3, 0, 10));
                    Add(list, "threat-side", ThreatEye + new Vector3(30, 4, 12), ThreatEye + new Vector3(4, 1.5f, 18));
                    break;
                case "all":
                    Add(list, "all-overview", new Vector3(-700, 420, -800), new Vector3(300, -60, 450));
                    foreach (string p in new[] { "guitar", "drums", "horn", "keys", "piano", "organ", "harp" })
                    {
                        var part = Shots(p);
                        list.Add(part[1]); list.Add(part[part.Count - 3]);
                    }
                    list.AddRange(Shots("rivals").GetRange(0, 2));
                    list.AddRange(Shots("arena").GetRange(0, 2));
                    break;
            }
            return list;
        }

        static void Add(List<Shot> list, string name, Vector3 eye, Vector3 target) => list.Add(new Shot { Name = name, Eye = eye, Target = target });

        // Four flight-line views (what the player sees) and four orbit views plus one high view of the section.
        static void Section(List<Shot> list, string name, float from, float to)
        {
            for (int i = 0; i < 4; i++)
            {
                float s = Mathf.Lerp(from, to, (i + .5f) / 4);
                Vector3 eye = T.At(s) + T.Up(s) * 1.2f;
                Add(list, name + "-pov-" + (i + 1), eye, T.At(s + 45) - T.Up(s + 45) * 3);
            }
            Vector3 lo = Vector3.one * 1e9f, hi = -lo;
            for (float s = from; s <= to; s += 4) { Vector3 p = T.At(s); lo = Vector3.Min(lo, p); hi = Vector3.Max(hi, p); }
            Vector3 c = (lo + hi) * .5f;
            float r = Mathf.Max(60, (hi - lo).magnitude * .5f);
            for (int k = 0; k < 4; k++)
            {
                float a = (45 + 90 * k) * Mathf.Deg2Rad;
                // Fog is total by 510 m and half by ~250 m: stay close enough to read detail.
                float dist = Mathf.Clamp(r * .7f + 50, 110, 240);
                Vector3 eye = c + new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * dist + Vector3.up * (dist * .3f + 20);
                eye.y = Mathf.Max(eye.y, SkyjackWorld.Sea + 6);
                Add(list, name + "-orbit-" + (k + 1), eye, c);
            }
            Add(list, name + "-high", c + new Vector3(-30, 190, -90), c);
        }
    }
}
#endif
