#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE circuit: one closed centripetal Catmull-Rom loop through giant instruments, resampled every metre.
    // Everything (gates, instruments, racers, respawns) is placed by arc length s along this line, in the race root's space.
    internal static class SkyjackTrack
    {
        // Control points (metres, root space). The loop runs: lap line, guitar neck, soundhole dive, inside the body,
        // S-S chicane, kick-drum port, hi-hat, French horn coil, keyboard glissando, grand piano lid, organ-pipe weave,
        // helter-skelter loop, harp, lap line.
        // Bends drawn by the pen (feature tag, centre, apex on the line, radius, signed angle), for decoration placement.
        internal struct TrackBend { public string Feature; public Vector3 Centre, Apex; public float Radius, Angle; }
        internal static readonly List<TrackBend> TrackBends = new List<TrackBend>();
        static readonly Vector3[] Control = Build();
        internal const int Guitar = 1, Soundhole = 4, BodyExit = 6, Chicane = 7, ChicaneEnd = 20, Kick = 22, Cymbals = 23,
            HornIn = 25, HornOut = 33, Keys = 34, Piano = 36, PianoTail = 38, Organ = 39, OrganEnd = 61,
            Corkscrew = 62, CorkscrewEnd = 75, Harp = 83;

        // v0.2.6 track pass: the new features are drawn with a plan-view pen (arcs and straights, heading in degrees,
        // 0 = +z, 90 = +x, positive angles turn right) so their bend radii are exact. tools/ mirror: campaign/speed/encore-v026/track.
        internal const float TrackChicaneR = 50, TrackChicaneMidR = 45, TrackWeaveR = 55, TrackWeaveSwing = 50, TrackWeaveHeading = 258,
            TrackLoopR = 45, TrackLoopRise = 38, TrackHarpTurnR = 55;
        static int trackMarkChicane, trackMarkChicaneEnd, trackMarkOrgan, trackMarkOrganEnd, trackMarkCorkscrew, trackMarkCorkscrewEnd, trackMarkHarp;

        sealed class TrackPen
        {
            Vector2 at; float y, heading; readonly List<Vector3> o; readonly string tag;
            internal TrackPen(List<Vector3> output, float x, float y0, float z, float h, string feature = null) { o = output; at = new Vector2(x, z); y = y0; heading = h; tag = feature; }
            internal Vector2 At => at; internal float Y => y;
            internal TrackPen Straight(float length, float dy)
            {
                float r = heading * Mathf.Deg2Rad;
                at += new Vector2(Mathf.Sin(r), Mathf.Cos(r)) * length; y += dy;
                o?.Add(new Vector3(at.x, y, at.y));
                return this;
            }
            internal TrackPen Arc(float radius, float angle, float dy, float step = 24)
            {
                float len = Mathf.Abs(angle) * Mathf.Deg2Rad * radius, sign = angle > 0 ? 1 : -1;
                int n = Mathf.Max(2, Mathf.CeilToInt(len / step));
                float r = heading * Mathf.Deg2Rad;
                Vector2 c = at + new Vector2(Mathf.Cos(r), -Mathf.Sin(r)) * radius * sign;
                float a0 = Mathf.Atan2(at.y - c.y, at.x - c.x), sweep = Mathf.Abs(angle) * Mathf.Deg2Rad, y0 = y;
                for (int k = 1; k <= n; k++)
                {
                    float a = a0 - sign * sweep * k / n;
                    o?.Add(new Vector3(c.x + radius * Mathf.Cos(a), y0 + dy * k / n, c.y + radius * Mathf.Sin(a)));
                }
                if (o != null && tag != null)
                {
                    float m = a0 - sign * sweep * .5f;
                    TrackBends.Add(new TrackBend { Feature = tag, Centre = new Vector3(c.x, y0 + dy * .5f, c.y), Radius = radius, Angle = angle,
                        Apex = new Vector3(c.x + radius * Mathf.Cos(m), y0 + dy * .5f, c.y + radius * Mathf.Sin(m)) });
                }
                float e = a0 - sign * sweep;
                at = c + new Vector2(Mathf.Cos(e), Mathf.Sin(e)) * radius;
                heading += angle; y = y0 + dy;
                return this;
            }
        }

        static Vector3[] Build()
        {
            var p = new List<Vector3>
            {
                new Vector3(0, 6, 64), new Vector3(0, 9, 250), new Vector3(-9, 8, 410), new Vector3(9, 5, 560),
                new Vector3(0, -8, 700), new Vector3(0, -40, 820), new Vector3(25, -48, 940),
            };
            // North S-S chicane out of the guitar body: right 60, left 95, right 88 (radii 50/45/50), climbing 10 m.
            var pen = new TrackPen(p, 25, -48, 940, 27, "chicane").Straight(20, 1);
            trackMarkChicane = p.Count - 1;
            pen.Arc(TrackChicaneR, 60, 2).Straight(20, 1).Arc(TrackChicaneMidR, -95, 3).Straight(20, 1).Arc(TrackChicaneR, 88, 2);
            trackMarkChicaneEnd = p.Count - 1;
            p.AddRange(new[] { new Vector3(270, -28, 1130), new Vector3(420, -20, 1110), new Vector3(535, -12, 1010), new Vector3(590, -2, 880) });
            // French horn coil: one full clockwise turn of radius 100 m, descending 46 m.
            for (int k = 0; k <= 8; k++)
            {
                float th = -k * Mathf.PI / 4;
                p.Add(new Vector3(490 + 100 * Mathf.Cos(th), -4 - 46 * k / 8f, 700 + 100 * Mathf.Sin(th)));
            }
            p.AddRange(new[]
            {
                new Vector3(590, -52, 560), new Vector3(590, -50, 400), new Vector3(595, -46, 250), new Vector3(600, -44, 100),
                new Vector3(580, -40, -70),
            });
            trackMarkOrgan = p.Count;
            p.Add(new Vector3(500, -34, -190));
            // Organ-pipe weave: alternating 100-degree bends of radius 55 about a heading of 258 (just south of west).
            const float from = 229;
            pen = new TrackPen(p, 500, -34, -190, from, "weave").Arc(TrackWeaveR, TrackWeaveHeading + TrackWeaveSwing - from, 1);
            for (int i = 0; i < 4; i++) pen.Arc(TrackWeaveR, (i % 2 == 0 ? -2 : 2) * TrackWeaveSwing, 1);
            pen.Arc(TrackWeaveR, -TrackWeaveSwing, 1);
            trackMarkOrganEnd = p.Count - 1;
            // Helter-skelter: one full left-hand turn climbing 38 m, then right into the northbound harp straight at x = -75.
            Vector2 w = pen.At; float wy = pen.Y;
            TrackPen Tail(List<Vector3> o, float lead, out int loopStart, out int loopEnd)
            {
                var t = new TrackPen(o, w.x, wy, w.y, TrackWeaveHeading, "loop").Straight(lead, 0);
                loopStart = o == null ? 0 : o.Count - 1;
                t.Arc(TrackLoopR, -360, TrackLoopRise, 22);
                loopEnd = o == null ? 0 : o.Count - 1;
                return t.Straight(20, 0).Arc(TrackHarpTurnR, 360 - TrackWeaveHeading, -1);
            }
            float s1 = (Tail(null, 0, out _, out _).At.x + 75) / -Mathf.Sin(TrackWeaveHeading * Mathf.Deg2Rad);
            Tail(p, s1, out trackMarkCorkscrew, out trackMarkCorkscrewEnd);
            p.AddRange(new[] { new Vector3(-75, 0, -90), new Vector3(-20, 4, -10) });
            trackMarkHarp = p.Count - 1;
            return p.ToArray();
        }

        // The course in use. SOUNDHOLE is built in code (Control above) and loads by default; other courses bring their own
        // control points and ring radii (SkyjackTrackData). One race at a time, so the line is a swappable static.
        sealed class Line
        {
            internal Vector3[] Pos, Tan; internal float Length; internal float[] ControlS, GateS;
            internal readonly Dictionary<long, List<int>> Grid = new Dictionary<long, List<int>>();
        }
        static readonly Line soundhole;
        static Line line;
        internal static Vector3[] Pos => line.Pos;
        internal static Vector3[] Tan => line.Tan;
        internal static float Length => line.Length;
        internal static float[] ControlS => line.ControlS;
        internal static float[] GateS => line.GateS;
        internal static SkyjackCourse Course { get; private set; } = SkyjackCourses.Soundhole;
        // SOUNDHOLE REVERSED flies the same line the other way. The world is built on the forward line first (Forwards), then
        // the race runs on the mirrored one; ToForward turns an arc length of the mirrored line into the instruments' own.
        internal static bool Reversed { get; private set; }
        internal static float ToForward(float s) => Reversed ? Wrap(Length - s) : Wrap(s);
        const float Step = 1f;

        internal static void Load(SkyjackCourse course)
        {
            Course = course; Reversed = false;
            line = course.Data == null ? soundhole : course.Line as Line;
            if (line != null) return;
            var points = new Vector3[course.Data.line.Length / 3];
            for (int i = 0; i < points.Length; i++) points[i] = new Vector3(course.Data.line[i * 3], course.Data.line[i * 3 + 1], course.Data.line[i * 3 + 2]);
            line = Resample(points, course.Data);
            course.Line = line;
        }

        // Call after the world is built on the forward line.
        internal static void Reverse()
        {
            if (Reversed) return;
            var from = line; int count = from.Pos.Length;
            var back = new Line { Pos = new Vector3[count], Tan = new Vector3[count], Length = from.Length, ControlS = new float[from.ControlS.Length], GateS = new float[from.GateS.Length] };
            for (int i = 0; i < count; i++) { int j = (count - i) % count; back.Pos[i] = from.Pos[j]; back.Tan[i] = -from.Tan[j]; }
            for (int i = 0; i < back.ControlS.Length; i++) back.ControlS[i] = Mathf.Repeat(from.Length - from.ControlS[i], from.Length);
            int n = from.GateS.Length;
            for (int i = 0; i < n; i++) back.GateS[i] = i == 0 ? 0 : from.Length - from.GateS[n - i];
            line = back; Reversed = true;
            BuildGrid();
        }

        static SkyjackTrack()
        {
            soundhole = Resample(Control, null);
            line = soundhole;
            if (trackMarkChicane != Chicane || trackMarkChicaneEnd != ChicaneEnd || trackMarkOrgan != Organ || trackMarkOrganEnd != OrganEnd ||
                trackMarkCorkscrew != Corkscrew || trackMarkCorkscrewEnd != CorkscrewEnd || trackMarkHarp != Harp || Control.Length != Harp + 1)
                Debug.LogError("ENCORE track: section constants do not match the control points (" + trackMarkChicane + "," + trackMarkChicaneEnd + "," +
                    trackMarkOrgan + "," + trackMarkOrganEnd + "," + trackMarkCorkscrew + "," + trackMarkCorkscrewEnd + "," + trackMarkHarp + ")");
        }

        static Line Resample(Vector3[] Control, SkyjackTrackData data)
        {
            var made = new Line();
            var previous = line; line = made;
            Vector3[] Pos, Tan; float Length; float[] ControlS, GateS;
            // Dense centripetal Catmull-Rom, then uniform resampling.
            var dense = new List<Vector3>();
            var denseControl = new int[Control.Length];
            int n = Control.Length;
            for (int i = 0; i < n; i++)
            {
                denseControl[i] = dense.Count;
                Vector3 p0 = Control[(i + n - 1) % n], p1 = Control[i], p2 = Control[(i + 1) % n], p3 = Control[(i + 2) % n];
                float t0 = 0, t1 = t0 + Mathf.Sqrt((p1 - p0).magnitude), t2 = t1 + Mathf.Sqrt((p2 - p1).magnitude), t3 = t2 + Mathf.Sqrt((p3 - p2).magnitude);
                for (int k = 0; k < 96; k++)
                {
                    float t = Mathf.Lerp(t1, t2, k / 96f);
                    Vector3 a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1;
                    Vector3 a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2;
                    Vector3 a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3;
                    Vector3 b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2;
                    Vector3 b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3;
                    dense.Add((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2);
                }
            }
            var cum = new float[dense.Count + 1];
            for (int i = 0; i < dense.Count; i++) cum[i + 1] = cum[i] + (dense[(i + 1) % dense.Count] - dense[i]).magnitude;
            Length = cum[dense.Count];
            ControlS = new float[n];
            for (int i = 0; i < n; i++) ControlS[i] = cum[denseControl[i]];
            int count = Mathf.FloorToInt(Length / Step);
            Pos = new Vector3[count]; Tan = new Vector3[count];
            int j = 0;
            for (int i = 0; i < count; i++)
            {
                float s = i * Step;
                while (j < dense.Count - 1 && cum[j + 1] < s) j++;
                float u = Mathf.InverseLerp(cum[j], cum[j + 1], s);
                Pos[i] = Vector3.Lerp(dense[j], dense[(j + 1) % dense.Count], u);
            }
            for (int i = 0; i < count; i++) Tan[i] = (Pos[(i + 2) % count] - Pos[(i + count - 2) % count]).normalized;
            if (data != null && data.gates != null && data.gates.Length > 1)
            {
                // A course may place its rings itself (a shortcut needs a long gap). The first is always the lap line.
                GateS = (float[])data.gates.Clone(); GateS[0] = 0;
            }
            else
            {
                int gates = Mathf.RoundToInt(Length / (data == null ? 100f : Mathf.Clamp(data.gateSpacing, 60, 160)));
                GateS = new float[gates];
                for (int i = 0; i < gates; i++) GateS[i] = i * Length / gates;
            }
            made.Pos = Pos; made.Tan = Tan; made.Length = Length; made.ControlS = ControlS; made.GateS = GateS;
            BuildGrid();
            line = previous;
            return made;
        }

        // Rings may be unevenly spaced: the arc length of ring n counted over laps, and the gap before it.
        internal static float GateAbs(int passed) => passed >= 0 ? (passed / GateS.Length) * Length + GateS[passed % GateS.Length] : passed * Length / GateS.Length;
        internal static float GapBefore(int passed) => Mathf.Max(20, GateAbs(passed) - GateAbs(passed - 1));

        internal static float Wrap(float s) { s %= Length; return s < 0 ? s + Length : s; }
        internal static Vector3 At(float s)
        {
            s = Wrap(s) / Step; int i = (int)s; float u = s - i;
            return Vector3.Lerp(Pos[i % Pos.Length], Pos[(i + 1) % Pos.Length], u);
        }
        internal static Vector3 Forward(float s)
        {
            s = Wrap(s) / Step; int i = (int)s; float u = s - i;
            return Vector3.Slerp(Tan[i % Tan.Length], Tan[(i + 1) % Tan.Length], u).normalized;
        }
        internal static Vector3 Up(float s) { Vector3 t = Forward(s); return (Vector3.up - t * Vector3.Dot(Vector3.up, t)).normalized; }
        internal static Vector3 Right(float s) { Vector3 t = Forward(s); return Vector3.Cross(Up(s), t).normalized; }
        internal static Quaternion Frame(float s) => Quaternion.LookRotation(Forward(s), Up(s));
        internal static Vector3 Offset(float s, float right, float up) => At(s) + Right(s) * right + Up(s) * up;
        // Signed horizontal turn rate (rad per metre), for banking.
        internal static float Turn(float s)
        {
            Vector3 a = Forward(s - 6), b = Forward(s + 6);
            a.y = 0; b.y = 0;
            return Vector3.SignedAngle(a, b, Vector3.up) * Mathf.Deg2Rad / 12f;
        }

        // Nearest arc length to point within [from, to] (unwrapped ok).
        internal static float Nearest(Vector3 point, float from, float to)
        {
            float best = from, bestD = float.MaxValue;
            for (float s = from; s <= to; s += 2f)
            {
                float d = (At(s) - point).sqrMagnitude;
                if (d < bestD) { bestD = d; best = s; }
            }
            float lo = best - 2, hi = best + 2;
            for (float s = lo; s <= hi; s += .25f)
            {
                float d = (At(s) - point).sqrMagnitude;
                if (d < bestD) { bestD = d; best = s; }
            }
            return best;
        }

        // Gate ring radius: narrower inside tubes and through instrument openings.
        internal static float GateRadius(float s)
        {
            if (Course.Data != null) return Course.Data.RadiusAt(Wrap(s));
            return ForwardRadius(ToForward(s));
        }
        static float ForwardRadius(float s)
        {
            var ControlS = soundhole.ControlS;
            if (Between(s, ControlS[HornIn] - 25, ControlS[HornOut] + 40)) return 10.5f;
            if (Between(s, ControlS[Kick] - 40, ControlS[Kick] + 40)) return 12f;
            if (Between(s, ControlS[Guitar] - 30, ControlS[Soundhole])) return 11.5f; // keeps the ring frames off the fretboard
            if (Between(s, ControlS[Harp] - 60, ControlS[Harp] + 25)) return 12.5f;
            return 15f;
        }
        // Halfway between two rings: gold rings live here so they never share a plane with a main ring.
        internal static float MidGate(float s)
        {
            if (Course.Data != null)
            {
                s = Wrap(s);
                for (int i = 0; i < GateS.Length; i++)
                {
                    float next = i + 1 < GateS.Length ? GateS[i + 1] : Length;
                    if (s < next) return (GateS[i] + next) * .5f;
                }
            }
            float spacing = Length / GateS.Length;
            return (Mathf.Floor(s / spacing) + .5f) * spacing;
        }
        internal static bool Between(float s, float a, float b)
        {
            s = Wrap(s); a = Wrap(a); b = Wrap(b);
            return a <= b ? s >= a && s <= b : s >= a || s <= b;
        }

        // Coarse spatial grid over the samples, for carving instrument geometry out of the flight corridor.
        const float Cell = 32f;
        static Dictionary<long, List<int>> grid => line.Grid;
        static long Key(int x, int y, int z) => ((long)(x + 4096) << 32) | ((long)(y + 512) << 16) | (long)(z + 4096) & 0xffff;
        static void BuildGrid()
        {
            for (int i = 0; i < Pos.Length; i += 2)
            {
                Vector3 p = Pos[i];
                long k = Key(Mathf.FloorToInt(p.x / Cell), Mathf.FloorToInt(p.y / Cell), Mathf.FloorToInt(p.z / Cell));
                if (!grid.TryGetValue(k, out var list)) grid[k] = list = new List<int>();
                list.Add(i);
            }
        }
        // True when any corridor sample lies within the oriented box grown by clearance.
        internal static bool Intrudes(Vector3 centre, Quaternion q, Vector3 half, float clearance)
        {
            float reach = half.magnitude + clearance;
            int x0 = Mathf.FloorToInt((centre.x - reach) / Cell), x1 = Mathf.FloorToInt((centre.x + reach) / Cell);
            int y0 = Mathf.FloorToInt((centre.y - reach) / Cell), y1 = Mathf.FloorToInt((centre.y + reach) / Cell);
            int z0 = Mathf.FloorToInt((centre.z - reach) / Cell), z1 = Mathf.FloorToInt((centre.z + reach) / Cell);
            Quaternion inv = Quaternion.Inverse(q);
            for (int x = x0; x <= x1; x++) for (int y = y0; y <= y1; y++) for (int z = z0; z <= z1; z++)
            {
                if (!grid.TryGetValue(Key(x, y, z), out var list)) continue;
                foreach (int i in list)
                {
                    Vector3 l = inv * (Pos[i] - centre);
                    if (Mathf.Abs(l.x) <= half.x + clearance && Mathf.Abs(l.y) <= half.y + clearance && Mathf.Abs(l.z) <= half.z + clearance) return true;
                }
            }
            return false;
        }
    }
}
#endif
