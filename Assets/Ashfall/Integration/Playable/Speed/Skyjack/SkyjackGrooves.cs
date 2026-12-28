#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Grooves (0.3.0 spec 4.1): the line each racer flew on their latest pass stays on the course as a thin glowing road,
    // and whoever holds that line goes faster. One groove per racer, a sample every 4 m along the track; every headset
    // works them out from positions it already has. A sample breaks where the racer was knocked off or put back.
    // 0.3.1: a rival's line lasts seconds, not a lap ("make the trails decay a bit faster"): what you see is the road of
    // somebody just ahead of you. Your own line still waits for you a lap later, but paler.
    internal sealed class SkyjackGrooves
    {
        internal const float Spacing = 4, Hold = 1.6f, OwnBoost = 5, RivalBoost = 8, Below = 1.15f;
        const int Ahead = 62, Behind = 5;           // drawn samples: 248 m ahead, 20 m behind
        const float HalfWidth = .62f, FreshSeconds = .7f;
        internal const float LifeSeconds = 11, FadeSeconds = 5, LiveSeconds = 3; // a rival's line: gone after, paler for the last, and sparking for the first so many seconds

        struct Sample { internal float Lat, Vert, At; internal int Abs; } // Abs: sample number counted over laps, 0 = none
        sealed class Groove
        {
            internal Sample[] S; internal int Last = -1; internal float LastLat, LastVert;
            internal Color Ink; internal Mesh Mesh; internal MeshRenderer Shown; internal bool Drawn;
        }

        readonly List<Groove> all = new List<Groove>();
        readonly int count, me;
        readonly Material mat, matRide;
        readonly List<Vector3> v = new List<Vector3>(); readonly List<Vector3> uv = new List<Vector3>(); readonly List<Color> c = new List<Color>(); readonly List<int> tri = new List<int>();
        readonly float Step; // about 4 m: a whole number of samples to the lap, so sample n of every lap is the same place
        float clock, drawClock; int drawNext;
        internal int Riding { get; private set; } = -1;
        /// <summary>LIVE WIRES are on: fresh lines spark.</summary>
        internal bool Wires;

        internal SkyjackGrooves(Transform root, IList<Color> inks, int me)
        {
            this.me = me;
            count = Mathf.Max(8, Mathf.FloorToInt(T.Length / Spacing)); Step = T.Length / count;
            var shader = Resources.Load<Shader>("SpeedGroove");
            mat = new Material(shader) { name = "Groove" };
            matRide = new Material(shader) { name = "Groove under you" }; matRide.SetFloat("_Ride", 1);
            for (int i = 0; i < inks.Count; i++)
            {
                var g = new Groove { S = new Sample[count], Ink = inks[i], Mesh = new Mesh { name = "Groove " + i } };
                g.Mesh.MarkDynamic();
                var go = new GameObject("Groove " + i); go.transform.SetParent(root, false);
                go.AddComponent<MeshFilter>().sharedMesh = g.Mesh;
                g.Shown = go.AddComponent<MeshRenderer>(); g.Shown.sharedMaterial = mat; g.Shown.enabled = false;
                g.Shown.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; g.Shown.receiveShadows = false;
                all.Add(g);
            }
        }

        internal void Dispose()
        {
            foreach (var g in all) Object.Destroy(g.Mesh);
            Object.Destroy(mat); Object.Destroy(matRide);
        }

        internal void Clear() { foreach (var g in all) { System.Array.Clear(g.S, 0, count); g.Last = -1; g.Drawn = false; g.Shown.enabled = false; g.Mesh.Clear(); } Riding = -1; }

        /// <summary>The racer was knocked off its line or put back on the track: the next sample starts a new stroke.</summary>
        internal void Lift(int who) { if (who >= 0 && who < all.Count) all[who].Last = -1; }

        internal void Write(int who, float progress, float lat, float vert)
        {
            if (who < 0 || who >= all.Count || progress < 0) return;
            var g = all[who];
            int n = Mathf.FloorToInt(progress / Step) + 1;
            if (g.Last < 0 || n < g.Last || n - g.Last > 12) { g.Last = n; g.LastLat = lat; g.LastVert = vert; Put(g, n, lat, vert, true); return; }
            for (int k = g.Last + 1; k <= n; k++)
            {
                float f = (k - g.Last) / (float)(n - g.Last);
                Put(g, k, Mathf.Lerp(g.LastLat, lat, f), Mathf.Lerp(g.LastVert, vert, f), false);
            }
            if (n > g.Last) { g.Last = n; g.LastLat = lat; g.LastVert = vert; }
        }

        void Put(Groove g, int n, float lat, float vert, bool start)
        {
            // Far off the course (a gold dive, a fall) the line ends: nobody should be pulled there.
            if (lat * lat + vert * vert > 27 * 27) { g.S[n % count].Abs = 0; return; }
            g.S[n % count] = new Sample { Lat = lat, Vert = vert, At = clock, Abs = start ? -n : n };
        }

        // Two neighbouring samples make a piece of line when they were laid in one stroke.
        bool Piece(Groove g, int i, out Sample a, out Sample b)
        {
            a = g.S[i % count]; b = g.S[(i + 1) % count];
            return a.Abs != 0 && b.Abs > 1 && b.Abs == Mathf.Abs(a.Abs) + 1;
        }

        // Can `who` ride this piece? Your own line only from an earlier lap; anyone else's as soon as it has settled, until it fades.
        bool Open(int owner, int who, in Sample a, float progress)
        {
            float age = clock - a.At;
            return age > FreshSeconds && (owner == who ? Mathf.Abs(a.Abs) * Step < progress - T.Length * .5f : age < LifeSeconds);
        }

        /// <summary>Where `owner`'s line runs at this progress, if it is young enough to bite.</summary>
        internal bool Live(int owner, float progress, out float lat, out float vert)
        {
            lat = vert = 0;
            float w = T.Wrap(progress) / Step; int i = Mathf.FloorToInt(w) + 1; float f = w - Mathf.Floor(w);
            if (owner < 0 || owner >= all.Count || !Piece(all[owner], i, out Sample a, out Sample b) || clock - a.At > LiveSeconds || clock - a.At < .12f) return false;
            lat = Mathf.Lerp(a.Lat, b.Lat, f); vert = Mathf.Lerp(a.Vert, b.Vert, f);
            return true;
        }

        /// <summary>A WARP went through it: a hole in the line, `metres` to each side.</summary>
        internal void Cut(int owner, float progress, float metres)
        {
            if (owner < 0 || owner >= all.Count) return;
            int at = Mathf.FloorToInt(T.Wrap(progress) / Step) + 1, n = Mathf.CeilToInt(metres / Step);
            for (int k = -n; k <= n; k++) all[owner].S[((at + k) % count + count) % count].Abs = 0;
        }

        /// <summary>The best line within reach of (lat, vert) at this progress: a rival's beats your own.</summary>
        internal bool Find(int who, float progress, float lat, float vert, float reach, out int owner, out float onLat, out float onVert, int only = -1)
        {
            owner = -1; onLat = lat; onVert = vert;
            float w = T.Wrap(progress) / Step, best = reach; int i = Mathf.FloorToInt(w) + 1; float f = w - Mathf.Floor(w);
            for (int k = 0; k < all.Count; k++)
            {
                if (only >= 0 && k != only || !Piece(all[k], i, out Sample a, out Sample b) || !Open(k, who, a, progress)) continue;
                float la = Mathf.Lerp(a.Lat, b.Lat, f), ve = Mathf.Lerp(a.Vert, b.Vert, f), d = Mathf.Sqrt((la - lat) * (la - lat) + (ve - vert) * (ve - vert));
                if (d > reach) continue;
                float score = d + (k == who ? reach * .5f : 0);
                if (owner >= 0 && score >= best) continue;
                best = score; owner = k; onLat = la; onVert = ve;
            }
            return owner >= 0;
        }

        internal void Tick(float dt, float progress, int riding)
        {
            clock += dt;
            if (riding != Riding)
            {
                if (Riding >= 0) all[Riding].Shown.sharedMaterial = mat;
                if (riding >= 0) all[riding].Shown.sharedMaterial = matRide;
                Riding = riding;
            }
            // One or two meshes a frame, so nine grooves cost the same every frame.
            drawClock += dt * all.Count * 9;
            for (int n = 0; n < 2 && drawClock >= 1; n++) { drawClock -= 1; Draw(drawNext, progress); drawNext = (drawNext + 1) % all.Count; }
            if (drawClock > 2) drawClock = 2;
        }

        void Draw(int k, float progress)
        {
            var g = all[k];
            v.Clear(); uv.Clear(); c.Clear(); tri.Clear();
            int from = Mathf.FloorToInt(T.Wrap(progress) / Step) + 1 - Behind + count;
            bool open = false;
            for (int j = 0; j < Ahead + Behind; j++)
            {
                int i = (from + j) % count;
                if (!Piece(g, i, out Sample a, out Sample b) || !Open(k, me, a, progress)) { open = false; continue; }
                if (!open) Edge(g, i, a, j);
                Edge(g, (i + 1) % count, b, j + 1);
                int n = v.Count;
                tri.Add(n - 4); tri.Add(n - 3); tri.Add(n - 1); tri.Add(n - 4); tri.Add(n - 1); tri.Add(n - 2);
                open = true;
            }
            g.Drawn = tri.Count > 0; g.Shown.enabled = g.Drawn;
            if (!g.Drawn) return;
            g.Mesh.Clear(); g.Mesh.SetVertices(v); g.Mesh.SetUVs(0, uv); g.Mesh.SetColors(c); g.Mesh.SetTriangles(tri, 0); g.Mesh.RecalculateBounds();
        }

        void Edge(Groove g, int i, in Sample a, int j)
        {
            float s = (i == 0 ? count : i) * Step - Step;
            Vector3 p = T.Offset(s, a.Lat, a.Vert) - T.Up(s) * Below, r = T.Right(s) * HalfWidth;
            float fade = Mathf.Clamp01(j / 5f) * Mathf.Clamp01((Ahead + Behind - j) / 22f), age = clock - a.At, live = 0;
            if (g == all[me]) fade *= .6f;
            else { fade *= Mathf.Clamp01((LifeSeconds - age) / FadeSeconds); if (Wires) live = Mathf.Clamp01((LiveSeconds - age) * 1.5f); }
            Color ink = g.Ink;
            // 0.4.1 ("I don't get it"): a line that bites does not look like a road. It is thin, white hot and jumps about like a loose
            // cable; three seconds later it calms down into the smooth colored line you can ride. Yours never does this.
            if (live > 0)
            {
                float hop = Mathf.Repeat(Mathf.Sin((i * 12.9898f + Mathf.Floor(clock * 14) * 78.233f) % 6283) * 43758.55f, 1) - .5f, rise = Mathf.Repeat(hop * 91.7f, 1) - .5f;
                p += (r * (hop * 3.4f) + T.Up(s) * (rise * 1.7f)) * live; r *= Mathf.Lerp(1, .42f, live); ink = Color.Lerp(ink, new Color(1, 1, .82f), live * .72f); fade = Mathf.Max(fade, fade * (1 + live * .3f));
            }
            ink.a = Mathf.Min(1, fade * .9f);
            v.Add(p - r); v.Add(p + r); c.Add(ink); c.Add(ink);
            float run = Mathf.Abs(a.Abs) * Step;
            run -= Mathf.Floor(run / 4096) * 4096;
            uv.Add(new Vector3(0, run, live)); uv.Add(new Vector3(1, run, live));
        }
    }
}
#endif
