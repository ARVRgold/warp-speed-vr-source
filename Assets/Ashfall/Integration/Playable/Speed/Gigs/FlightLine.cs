#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>A smooth way through the air (Catmull-Rom through its points), measured in meters from its start.</summary>
    internal sealed class FlightLine
    {
        const float Step = 2f; readonly List<Vector3> points = new List<Vector3>(); internal float Length { get { return (points.Count - 1) * Step; } }

        internal FlightLine(IList<Vector3> through)
        {
            // Fine steps along the curve first, then points the same distance apart.
            var fine = new List<Vector3>(); int n = through.Count;
            for (int i = 0; i < n - 1; i++)
            {
                Vector3 a = i > 0 ? through[i - 1] : through[i] * 2f - through[i + 1], b = through[i], c = through[i + 1], d = i + 2 < n ? through[i + 2] : c * 2f - b; float ab = Mathf.Sqrt(Mathf.Max(.01f, Vector3.Distance(a, b))), bc = Mathf.Sqrt(Mathf.Max(.01f, Vector3.Distance(b, c))), cd = Mathf.Sqrt(Mathf.Max(.01f, Vector3.Distance(c, d)));
                // Centripetal: long and short pieces next to each other make no loops.
                Vector3 m1 = ((b - a) / ab - (c - a) / (ab + bc) + (c - b) / bc) * bc, m2 = ((c - b) / bc - (d - b) / (bc + cd) + (d - c) / cd) * bc; int steps = Mathf.Max(4, Mathf.CeilToInt(Vector3.Distance(b, c)));
                for (int k = 0; k < steps; k++) { float t = k / (float)steps, t2 = t * t, t3 = t2 * t; fine.Add(b * (2f * t3 - 3f * t2 + 1f) + m1 * (t3 - 2f * t2 + t) + c * (-2f * t3 + 3f * t2) + m2 * (t3 - t2)); }
            }
            fine.Add(through[n - 1]); points.Add(fine[0]); float left = Step;
            for (int i = 1; i < fine.Count; i++) { Vector3 a = fine[i - 1], d = fine[i] - a; float l = d.magnitude, at = 0f; while (l - at >= left) { at += left; points.Add(a + d * (at / l)); left = Step; } left -= l - at; }
            if (points.Count < 2) points.Add(points[0] + Vector3.forward * Step);
        }

        /// <summary>The point at a distance; before the start and after the end it goes straight on.</summary>
        internal Vector3 At(float s) { float k = s / Step; int last = points.Count - 1; if (k <= 0f) return points[0] + (points[0] - points[1]) * -k; if (k >= last) return points[last] + (points[last] - points[last - 1]) * (k - last); int i = (int)k; return Vector3.Lerp(points[i], points[i + 1], k - i); }
        internal Vector3 Way(float s) { Vector3 d = At(s + 1.5f) - At(s - 1.5f); return d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.forward; }
        /// <summary>The distance whose point is nearest, looked for between two distances.</summary>
        internal float Nearest(Vector3 p, float from, float to) { int a = Mathf.Clamp(Mathf.FloorToInt(from / Step), 0, points.Count - 1), b = Mathf.Clamp(Mathf.CeilToInt(to / Step), 0, points.Count - 1), best = a; float least = float.MaxValue; for (int i = a; i <= b; i++) { float d = (points[i] - p).sqrMagnitude; if (d < least) { least = d; best = i; } }
            // Between the points too: whoever measures speed by this must not see it in steps.
            float s = best * Step; for (int i = Mathf.Max(0, best - 1); i <= best && i + 1 < points.Count; i++) { Vector3 e = points[i + 1] - points[i]; float t = Mathf.Clamp01(Vector3.Dot(p - points[i], e) / Mathf.Max(1e-6f, e.sqrMagnitude)), d = (points[i] + e * t - p).sqrMagnitude; if (d <= least) { least = d; s = (i + t) * Step; } }
            return Mathf.Clamp(s, from, Mathf.Max(from, to));
        }
    }
}
#endif
