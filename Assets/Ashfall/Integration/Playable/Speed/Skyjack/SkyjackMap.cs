#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the left-hand sheet asks a race for (0.3.1). Reading only; nothing here steers the race.</summary>
    public sealed partial class SkyjackRun
    {
        public struct MapRacer
        {
            public string Name; public Color Ink; public Vector3 At; public float Progress, Finish; public int Place;
            /// <summary>Cell of the face sheet (SkyjackRacers.Roster order), or -1: a person, shown by their initial.</summary>
            public int Face; public bool Ghost;
        }
        public string MapCourse => plan.Course.Id;
        public string MapTitle => plan.Course.Title;
        public bool MapTrial => plan.Trial;
        public int MapLaps => plan.Laps;

        public void MapRacers(List<MapRacer> into)
        {
            into.Clear();
            if (racers != null) foreach (var r in racers.All)
                into.Add(new MapRacer { Name = r.Name, Ink = r.Ink, At = r.Position, Progress = r.Progress, Finish = r.Finish, Place = r.Place, Face = r.Look >= 0 && r.Look < SkyjackMap.Faces ? r.Look : -1 });
            for (int k = 0; k < remoteCount; k++)
                if (remotes[k].Seen && !remotes[k].Gone) into.Add(new MapRacer { Name = remotes[k].Name, Ink = remotes[k].Ink, At = remotes[k].Pos, Progress = remotes[k].Progress, Finish = remotes[k].Finish, Place = remotes[k].Place, Face = -1 });
            foreach (var p in phantoms)
                if (p.Body != null && p.Body.gameObject.activeSelf) into.Add(new MapRacer { Name = p.Mine ? "BEST" : p.Name, Ink = p.Mine ? phantomInks[0] : phantomInks[1], At = p.Body.position - transform.position, Finish = -1, Face = -1, Ghost = true });
        }
        public Vector3 MapPoint(Vector3 world) => world - transform.position;
        public Vector3 MapGold(int i) => world.Golds[i].Centre;
        public bool MapGoldTaken(int i) => i < goldLap.Length && goldLap[i] == Lap;
        internal IEnumerable<float> MapHazards() { foreach (var h in world.Hazards) yield return h.S; }
        internal IEnumerable<Vector3> MapGolds() { foreach (var g in world.Golds) yield return g.Centre; }
    }

    /// <summary>The colors a course's track is printed in on the map, from its low stretches to its high ones.</summary>
    internal static class SkyjackMap
    {
        internal const int Faces = 8;
        // The backdrop's inks are chosen in tools/map-prints/looks.py; these are picked to stand off from them.
        static readonly Dictionary<string, (int low, int high)> inks = new Dictionary<string, (int, int)>
        {
            { "soundhole", (0xD2451E, 0xFFD23C) }, { "tape-deck", (0xD81E78, 0xFFE14A) }, { "ghost-train", (0x2E9E3C, 0xD8FF4A) },
            { "underpass", (0xE0601E, 0xFFE24A) }, { "scrapheap", (0x2C8F9C, 0xFFF04A) }, { "static", (0xE8502A, 0xFFF25A) },
            { "sunken-cost", (0xFF3F8E, 0xF4FF5A) }, { "conga-line", (0x12A89C, 0xFFF25A) }, { "knight-shift", (0xE8402A, 0xFFD84A) },
            { "star-jar", (0xE23A8C, 0xFFE24A) }, { "windfall", (0xE0402A, 0xFFF04A) }, { "ceasefire", (0x8A35C8, 0xFFE04A) },
        };
        internal static void Inks(string course, out Color low, out Color high)
        {
            (int low, int high) i; if (!inks.TryGetValue(course ?? "", out i)) i = (0xE8502A, 0xFFE24A);
            low = Hex(i.low); high = Hex(i.high);
        }
        static Color Hex(int v) => new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1);
    }

    /// <summary>
    /// The course as one inked band: built once per track, seen from the print's own angle. Parts are ordered from far to near, so
    /// where the course crosses itself the upper stretch covers the lower one with its paper rim as the gap. The bright stretch
    /// (where you are and what comes next) is a change of vertex colors, a few times a lap.
    /// </summary>
    internal sealed class SkyjackMapRibbon
    {
        // Band widths, sheet meters at the 0.40 m design distance: fill 0.75, ink 1.0, paper rim 1.3 degrees.
        const float Fill = .0052f, Ink = .0070f, Rim = .0091f, Step = .0014f, ArrowGap = .030f;
        internal Mesh Mesh; internal int Count; internal Vector2[] At, Side; internal float[] Free;   // Free: which side of the band has room for a face, +1 or -1
        internal float SheetLength;
        Color[] tone; List<Color> colors; int fillStart; int lit = -1;
        static readonly Color Paper = new Color(.93f, .89f, .80f, 1), Toner = new Color(.082f, .075f, .075f, 1), Lit = new Color(1f, .985f, .91f, 1), Warn = new Color(1f, .80f, .05f, 1);

        struct Part { public float Key; public int Kind, I; }

        /// <summary>project: course space to sheet meters (x, y) and distance from the viewer (z).</summary>
        internal static SkyjackMapRibbon Build(Func<Vector3, Vector3> project, string course, IEnumerable<float> hazards, Vector2 sheet)
        {
            Color low, high; SkyjackMap.Inks(course, out low, out high);
            float length = T.Length, onSheet = 0; Vector3 was = project(T.At(0)); for (float s = 4; s <= length; s += 4) { var p = project(T.At(s)); onSheet += ((Vector2)(p - was)).magnitude; was = p; }
            int n = Mathf.Clamp(Mathf.CeilToInt(onSheet / Step), 200, 1100); var o = new SkyjackMapRibbon { Count = n, SheetLength = onSheet };
            var at = new Vector2[n]; var side = new Vector2[n]; var depth = new float[n]; var height = new float[n]; float y0 = float.MaxValue, y1 = float.MinValue;
            for (int i = 0; i < n; i++) { var w = T.At(i * length / n); var p = project(w); at[i] = p; depth[i] = p.z; height[i] = w.y; y0 = Mathf.Min(y0, w.y); y1 = Mathf.Max(y1, w.y); }
            for (int i = 0; i < n; i++) { var d = at[(i + 2) % n] - at[(i + n - 2) % n]; d = d.sqrMagnitude < 1e-12f ? Vector2.right : d.normalized; side[i] = new Vector2(-d.y, d.x); }
            o.At = at; o.Side = side; o.tone = new Color[n];
            for (int i = 0; i < n; i++) { float h = Mathf.InverseLerp(y0, y1, height[i]); o.tone[i] = Color.Lerp(low, high, h); }

            var v = new List<Vector3>(n * 6 + 900); var c = new List<Color>(n * 6 + 900); var tri = new List<int>(n * 18 + 1500);
            void Band(float half, Color color, bool toned) { for (int i = 0; i < n; i++) { v.Add(at[i] + side[i] * half); v.Add(at[i] - side[i] * half); var q = toned ? o.tone[i] : color; c.Add(q); c.Add(q); } }
            Band(Rim * .5f, Paper, false); Band(Ink * .5f, Toner, false); o.fillStart = v.Count; Band(Fill * .5f, Color.white, true);

            // Everything printed on the band is one step nearer than the band under it, and farther than a stretch that crosses above.
            const float Over = 7; var parts = new List<Part>(n + 80); for (int i = 0; i < n; i++) parts.Add(new Part { Key = Mathf.Max(depth[i], depth[(i + 1) % n]), Kind = 0, I = i });
            var taken = new List<float> { 0, onSheet }; float per = onSheet / n;
            parts.Add(new Part { Key = depth[0] - Over, Kind = 3, I = 0 });
            foreach (float s in hazards) { int i = Mathf.RoundToInt(Mathf.Repeat(s, length) / length * n) % n; bool near = false; foreach (float t in taken) if (Mathf.Abs(t - i * per) < .0085f) near = true; if (near) continue; taken.Add(i * per); parts.Add(new Part { Key = depth[i] - Over, Kind = 2, I = i }); }
            for (float a = ArrowGap * .6f; a < onSheet - .006f; a += ArrowGap)
            {
                float b = a; bool clash = true;
                for (int k = 0; k < 5 && clash; k++) { clash = false; foreach (float t in taken) if (Mathf.Abs(t - b) < .0095f) clash = true; if (clash) b = a + (k % 2 == 0 ? 1 : -1) * (k / 2 + 1) * .0045f; }
                if (!clash) { int i = Mathf.Clamp(Mathf.RoundToInt(b / per), 0, n - 1); parts.Add(new Part { Key = depth[i] - Over, Kind = 1, I = i }); }
            }
            parts.Sort((x, y) => x.Key != y.Key ? y.Key.CompareTo(x.Key) : x.I.CompareTo(y.I));

            void Quad(Vector2 a, Vector2 b, Vector2 d, Vector2 e, Color color) { int k = v.Count; v.Add(a); v.Add(b); v.Add(d); v.Add(e); for (int j = 0; j < 4; j++) c.Add(color); tri.Add(k); tri.Add(k + 1); tri.Add(k + 2); tri.Add(k); tri.Add(k + 2); tri.Add(k + 3); }
            void Tri(Vector2 a, Vector2 b, Vector2 d, Color color) { int k = v.Count; v.Add(a); v.Add(b); v.Add(d); for (int j = 0; j < 3; j++) c.Add(color); tri.Add(k); tri.Add(k + 1); tri.Add(k + 2); }
            foreach (var p in parts)
            {
                int i = p.I, j = (i + 1) % n; var m = at[i]; var x = side[i]; var f = new Vector2(x.y, -x.x);
                if (p.Kind == 0) for (int b = 0; b < 3; b++) { int q = b * n * 2; tri.Add(q + i * 2); tri.Add(q + j * 2); tri.Add(q + j * 2 + 1); tri.Add(q + i * 2); tri.Add(q + j * 2 + 1); tri.Add(q + i * 2 + 1); }
                else if (p.Kind == 1)
                {
                    // An arrowhead along the way you fly.
                    float h = Fill * .43f, l = Fill * .40f, w = Fill * .50f;
                    Quad(m - f * l + x * h, m + f * l * .9f, m + f * (l * .9f - w), m - f * (l + w) + x * h, Toner); Quad(m + f * l * .9f, m - f * l - x * h, m - f * (l + w) - x * h, m + f * (l * .9f - w), Toner);
                }
                else if (p.Kind == 2)
                {
                    // A hazard: the warning sign, upright whatever way the track runs.
                    float r = .0056f; Vector2 u = Vector2.up; Vector2 g = m - u * .0006f;
                    Tri(g + u * r * 1.05f, g + new Vector2(.90f, -.62f) * r, g + new Vector2(-.90f, -.62f) * r, Toner); float k = r * .66f; Tri(g + u * k * 1.05f, g + new Vector2(.90f, -.62f) * k, g + new Vector2(-.90f, -.62f) * k, Warn);
                    Quad(g + new Vector2(-.0004f, -.0004f), g + new Vector2(-.0005f, .0018f), g + new Vector2(.0005f, .0018f), g + new Vector2(.0004f, -.0004f), Toner); Quad(g + new Vector2(-.0004f, -.0017f), g + new Vector2(-.0004f, -.0009f), g + new Vector2(.0004f, -.0009f), g + new Vector2(.0004f, -.0017f), Toner);
                }
                else
                {
                    // The line: three rows of checkers, a little wider than the band.
                    float cell = Ink * 1.3f / 6; var o0 = m - x * cell * 3 - f * cell * 1.5f; Quad(o0 - (x + f) * .0006f, o0 + f * (cell * 3 + .0006f) - x * .0006f, o0 + f * (cell * 3 + .0006f) + x * (cell * 6 + .0006f), o0 + x * (cell * 6 + .0006f) - f * .0006f, Toner);
                    for (int a = 0; a < 6; a++) for (int b = 0; b < 3; b++) if ((a + b) % 2 == 0) { var g = o0 + x * cell * a + f * cell * b; Quad(g, g + f * cell, g + f * cell + x * cell, g + x * cell, Lit); }
                }
            }
            o.colors = c; o.Mesh = new Mesh { name = "Race map ribbon " + course, indexFormat = v.Count > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 };
            o.Mesh.SetVertices(v); o.Mesh.SetColors(c); o.Mesh.SetTriangles(tri, 0); o.Mesh.RecalculateBounds();

            o.Free = new float[n];
            for (int i = 0; i < n; i += 4)
            {
                float a = float.MaxValue, b = float.MaxValue; Vector2 pa = at[i] + side[i] * .017f, pb = at[i] - side[i] * .017f;
                for (int j = 0; j < n; j += 4) { a = Mathf.Min(a, (at[j] - pa).sqrMagnitude); b = Mathf.Min(b, (at[j] - pb).sqrMagnitude); }
                if (Mathf.Abs(pa.x) > sheet.x * .5f - .012f || Mathf.Abs(pa.y) > sheet.y * .5f - .012f) a = 0; if (Mathf.Abs(pb.x) > sheet.x * .5f - .012f || Mathf.Abs(pb.y) > sheet.y * .5f - .012f) b = 0;
                float r = a * 1.3f + (side[i].y > 0 ? 2e-5f : 0) >= b ? 1 : -1; for (int j = i; j < i + 4 && j < n; j++) o.Free[j] = r;
            }
            return o;
        }

        /// <summary>Lights the stretch from a little behind you to a tenth of a lap ahead. share: 0..1 of the lap, or below 0 for none.</summary>
        internal void Light(float share)
        {
            int step = share < 0 ? -2 : Mathf.FloorToInt(Mathf.Repeat(share, 1) * 60); if (step == lit) return; lit = step;
            for (int i = 0; i < Count; i++)
            {
                float ahead = Mathf.Repeat((float)i / Count - step / 60f + .015f, 1); var q = step >= 0 && ahead < .135f ? Lit : tone[i];
                colors[fillStart + i * 2] = q; colors[fillStart + i * 2 + 1] = q;
            }
            Mesh.SetColors(colors);
        }
        internal int Index(float progress) { return Mathf.FloorToInt(Mathf.Repeat(progress / T.Length, 1) * Count) % Count; }
    }
}
#endif
