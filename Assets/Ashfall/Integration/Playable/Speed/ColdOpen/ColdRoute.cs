#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The way of the cold open over SCREAMLINE: in from the open sea along the pier, under the gate and over the coaster's crest on
    /// a groove, up through the wheel, and out towards the speakers that stand in front of the sun. Always west, so nobody has to turn.
    /// </summary>
    sealed class ColdRoute
    {
        internal struct Stop { public Vector3 At; public float Speed, Slack; public bool Ring; public Stop(float x, float y, float z, float speed, float slack, bool ring) { At = new Vector3(x, y, z); Speed = speed; Slack = slack; Ring = ring; } }
        internal static readonly Vector3 Drop = new Vector3(905f, 372f, 12f);
        // Everything here is in the map's own metres.
        internal static readonly Stop[] Stops =
        {
            new Stop(870f, 262f, 12f, 30f, 3f, false), new Stop(800f, 226f, 4f, 33f, 3f, true), new Stop(715f, 178f, -26f, 38f, 3f, true), new Stop(625f, 128f, -18f, 43f, 3f, true), new Stop(545f, 82f, 24f, 46f, 3f, true), new Stop(470f, 42f, 22f, 47f, 2f, true),
            new Stop(405f, 15f, 9f, 48f, 1f, false), new Stop(345f, 6.2f, 7.5f, 50f, 0f, false), new Stop(290f, 5.4f, 7.5f, 52f, 0f, false), new Stop(248f, 14f, 8f, 52f, 0f, false), new Stop(222f, 35f, 9f, 50f, 0f, false), new Stop(198f, 53f, 10f, 46f, 0f, false), new Stop(170f, 46f, 10f, 48f, 0f, false), new Stop(135f, 26f, 9f, 50f, 0f, false), new Stop(95f, 17f, 8f, 50f, .5f, false),
            new Stop(45f, 24f, 6f, 47f, 2f, true), new Stop(-15f, 42f, 4f, 44f, 2f, true), new Stop(-75f, 64f, 9f, 42f, 1.5f, true), new Stop(-122f, 80f, 15f, 41f, 0f, false), new Stop(-158f, 86f, 15.8f, 41f, 0f, true), new Stop(-196f, 91f, 16f, 40f, 0f, false), new Stop(-240f, 95f, 16f, 34f, 1f, true), new Stop(-300f, 97f, 16f, 24f, 1f, false), new Stop(-400f, 97f, 16f, 22f, .5f, false), new Stop(-520f, 97f, 16f, 22f, 0f, false)
        };
        /// <summary>The glowing rail: from the pier's deck to the far side of the crest.</summary>
        internal const int RailFrom = 6, RailTo = 14, Gate = 21;
        internal static readonly Vector3 Speaker = new Vector3(-470f, 97f, 16f);

        const int Fine = 24; readonly Vector3[] at; readonly float[] along; readonly Matrix4x4 world; internal readonly float Length;
        internal ColdRoute(Transform map)
        {
            world = map != null ? map.localToWorldMatrix : Matrix4x4.identity; int n = (Stops.Length - 1) * Fine + 1; at = new Vector3[n]; along = new float[n];
            for (int i = 0; i < n; i++)
            {
                int k = Mathf.Min(i / Fine, Stops.Length - 2); float t = i / (float)Fine - k; Vector3 a = P(k - 1), b = P(k), c = P(k + 1), d = P(k + 2);
                at[i] = .5f * (2f * b + (c - a) * t + (2f * a - 5f * b + 4f * c - d) * t * t + (3f * b - a - 3f * c + d) * t * t * t); if (i > 0) along[i] = along[i - 1] + Vector3.Distance(at[i], at[i - 1]);
            }
            Length = along[n - 1];
        }
        Vector3 P(int i) { return World(Stops[Mathf.Clamp(i, 0, Stops.Length - 1)].At); }
        internal Vector3 World(Vector3 p) { return world.MultiplyPoint3x4(p); }
        internal float Of(int stop) { return along[Mathf.Clamp(stop, 0, Stops.Length - 1) * Fine]; }
        int Cell(float s) { int lo = 0, hi = along.Length - 2; while (lo < hi) { int mid = (lo + hi + 1) >> 1; if (along[mid] <= s) lo = mid; else hi = mid - 1; } return lo; }
        internal Vector3 At(float s) { s = Mathf.Clamp(s, 0f, Length); int i = Cell(s); return Vector3.Lerp(at[i], at[i + 1], Mathf.InverseLerp(along[i], along[i + 1], s)); }
        internal Vector3 Way(float s) { Vector3 d = At(s + 1.5f) - At(s - 1.5f); return d.sqrMagnitude > 1e-6f ? d.normalized : Vector3.left; }
        internal float Speed(float s) { float t; int k = Between(s, out t); return Mathf.Lerp(Stops[k].Speed, Stops[k + 1].Speed, t); }
        internal float Slack(float s) { float t; int k = Between(s, out t); return Mathf.Lerp(Stops[k].Slack, Stops[k + 1].Slack, t); }
        int Between(float s, out float t) { int i = Cell(Mathf.Clamp(s, 0f, Length)), k = Mathf.Min(i / Fine, Stops.Length - 2); t = Mathf.InverseLerp(Of(k), Of(k + 1), s); return k; }
        /// <summary>Where on the way you are, never going back.</summary>
        internal float Nearest(Vector3 p, float from, float reach) { float best = float.MaxValue, found = from; for (float s = from; s <= Mathf.Min(Length, from + reach); s += .5f) { float d = (At(s) - p).sqrMagnitude; if (d < best) { best = d; found = s; } } return found; }
    }
}
#endif
