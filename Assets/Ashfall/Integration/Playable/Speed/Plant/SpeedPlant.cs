#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.World;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The record plant that never stopped (0.3.0, HOT WAX). A map with a `plantMotion` block has a belt of records that travels round its
    /// rail and presses whose heads come down, each on its own beat of the bar. Everything follows from the match clock, so everybody in a
    /// room sees the same blow at the same moment; in the warmup the plant keeps its own time. Looks only: nothing here collides.
    /// Three meshes that never change and three draw calls. The ride of the records and the steam are computed in the vertex shaders; the
    /// script sends the clock and eight heads. If a shader is missing, a still picture of the plant is drawn with the map's own paint.
    /// </summary>
    public sealed class SpeedPlant : MonoBehaviour
    {
        const int Rail = 1024, Heads = 8, Shots = 6, Wedges = 16;
        const float Hear = 18f, Quiet = .34f, Back = 7.9f;
        public static SpeedPlant Active { get; private set; }
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Active = null; }

        static readonly int RideId = Shader.PropertyToID("_Ride"), ShotId = Shader.PropertyToID("_Shot"), HeadId = Shader.PropertyToID("_Head");
        R23PlayableLoop loop; R27ForgeGameplay owner; R27ForgePlant data; Transform root; HandsWeapons.R23HandsWeapons guns;
        readonly List<UnityEngine.Object> owned = new List<UnityEngine.Object>(); Material records, heads, glow;
        Vector3[] rail; float length, step; double clock; int presses; bool frozen;
        readonly Vector4[] head = new Vector4[Heads], shot = new Vector4[Shots]; readonly long[] blow = new long[Heads]; readonly bool[] vented = new bool[Heads]; float hush;

        internal int Records { get { return data.records; } } internal int Triangles { get; private set; } internal int Thuds { get; private set; } internal int Broken { get; private set; }
        /// <summary>One line for the tests.</summary>
        public static string State { get { return Active == null ? "no plant" : "records " + Active.Records + " presses " + Active.presses + " triangles " + Active.Triangles + " thuds " + Active.Thuds + " broken " + Active.Broken + (Active.frozen ? " FROZEN" : ""); } }

        /// <summary>Once a frame, in a match or not. `heard`: the player is in the world and may hear it.</summary>
        internal static void Step(R23PlayableLoop loop, float dt, bool match, bool heard)
        {
            var map = loop.Map; var play = map != null && map.IsLoaded && map.IsForge ? map.ForgeGameplay : null; if (Active != null && Active.owner != play) Clear();
            if (Active == null) { if (play == null || play.plantMotion == null || !play.plantMotion.On) return; Create(loop, play); } Active.Run(dt, match, heard);
        }
        internal static void Clear() { if (Active != null) { Destroy(Active.gameObject); Active = null; } }

        static void Create(R23PlayableLoop loop, R27ForgeGameplay play)
        {
            var body = new GameObject("Record plant"); var at = loop.Map.TrackGeometry; body.transform.SetParent(at != null ? at : loop.Map.transform, false); if (at != null) body.layer = at.gameObject.layer;
            var p = body.AddComponent<SpeedPlant>(); Active = p; p.loop = loop; p.owner = play; p.data = play.plantMotion; p.root = body.transform; p.Build(); p.guns = loop.Gameplay; if (p.guns != null) p.guns.SurfaceImpact += p.Hit;
        }
        void OnDestroy() { if (guns != null) guns.SurfaceImpact -= Hit; foreach (var o in owned) if (o != null) Destroy(o); owned.Clear(); if (Active == this) Active = null; }

        // ---- the clock

        void Run(float dt, bool match, bool heard)
        {
            clock = match ? loop.MatchClock : clock + dt; if (frozen) return; double beats = clock / data.beat; float beat = (float)(beats - Math.Floor(beats)); hush -= dt;
            // The belt moves half a spacing a beat and all but stops at every blow.
            double way = (beats - .72 * Math.Sin(beat * 2 * Math.PI) / (2 * Math.PI)) * step * .5 / length; var ride = new Vector4((float)(way - Math.Floor(way)), beat, (float)(clock % 3600), data.radius);
            Vector3 ear = loop.Rig != null && loop.Rig.Head != null ? loop.Rig.Head.transform.position : Vector3.zero;
            for (int i = 0; i < presses; i++)
            {
                var p = data.presses[i]; double bar = (beats - p.beat) / data.bar; long n = (long)Math.Floor(bar); float t = (float)(bar - n) * data.bar * data.beat; bool sleeps = p.act == "sleep"; head[i] = sleeps ? Snore(p, t) : Blow(p, t);
                if (n != blow[i]) { bool first = blow[i] == long.MinValue; blow[i] = n; vented[i] = false; if (!first && !sleeps && t < .3f && heard) Sound("tally_kick", i, ear, .34f, true); }
                if (!vented[i] && t > (sleeps ? 2.2f : 1.05f)) { vented[i] = true; if (heard && t < 2.6f) Sound("jet_burst", i, ear, sleeps ? .05f : .10f, false); }
            }
            bool any = false; for (int k = 0; k < Shots; k++) if (shot[k].x >= 0f) { any = true; shot[k].y += dt; if (shot[k].y > Back) shot[k] = new Vector4(-9f, -1f, 0f, 0f); }
            records.SetVector(RideId, ride); glow.SetVector(RideId, ride); heads.SetVectorArray(HeadId, head); glow.SetVectorArray(HeadId, head); if (any || shotsSent) { records.SetVectorArray(ShotId, shot); glow.SetVectorArray(ShotId, shot); shotsSent = any; }
        }
        bool shotsSent = true;

        void Sound(string name, int press, Vector3 ear, float volume, bool thud)
        {
            var p = data.presses[press]; Vector3 at = root.TransformPoint(new Vector3(p.x, p.floor + .3f, p.z)); float far = Vector3.Distance(at, ear); if (far > Hear || hush > 0f && !thud) return;
            hush = Quiet; if (thud) Thuds++; SpeedModifierBus.RaiseSfx(name, at, volume * (1f - .6f * far / Hear));
        }

        /// <summary>One bar of a press, `t` seconds after the blow: squeeze, slow rise, wait, a short breath in, down. Height, fire, flash, t.</summary>
        static Vector4 Blow(R27ForgePress p, float t)
        {
            float open; if (t < .12f) open = .05f * Mathf.Sin(t / .12f * Mathf.PI); else if (t < 1.0f) open = 0f; else if (t < 2.1f) open = Mathf.SmoothStep(0f, 1f, (t - 1.0f) / 1.1f);
            else if (t < 4.05f) open = 1f + .012f * Mathf.Sin(t * 23f); else if (t < 4.45f) open = 1f + .07f * Mathf.SmoothStep(0f, 1f, (t - 4.05f) / .4f); else { float f = (t - 4.45f) / .35f; open = 1.07f * (1f - f * f); }
            float flash = Mathf.Exp(-t * 4.2f), fire = Mathf.Lerp(.52f, .92f, Mathf.Clamp01(open)) + .05f * Mathf.Sin(t * 9f + p.x + p.z) * Mathf.Clamp01(open); return new Vector4(p.floor + Mathf.LerpUnclamped(p.shut, p.open, Mathf.Max(0f, open)), fire, flash, t);
        }
        /// <summary>The one that fell asleep only breathes.</summary>
        static Vector4 Snore(R27ForgePress p, float t) { float open = .5f - .5f * Mathf.Cos(t * 2f * Mathf.PI / 4.8f); return new Vector4(p.floor + Mathf.Lerp(p.shut, p.open, open), .40f + .22f * open, 0f, t - 2.4f); }

        // ---- shooting a record off its hook (only on this headset)

        void Hit(Vector3 at, Collider surface)
        {
            if (frozen || loop == null || loop.Rig == null) return; var hand = loop.Rig.PrimaryHand == 0 ? loop.Rig.Left : loop.Rig.Right; if (hand == null) return; Vector3 from = root.InverseTransformPoint(hand.position), way = root.InverseTransformPoint(at) - from; float far = way.magnitude; if (far < .5f) return; way /= far;
            int best = -1; float near = far; double lap = Lap(); for (int i = 0; i < data.records; i++) { Vector3 d = Middle(i, lap) - from; float along = Vector3.Dot(d, way); if (along < .3f || along > near || (d - way * along).sqrMagnitude > .36f * .36f) continue; near = along; best = i; }
            if (best < 0) return; int slot = 0; for (int k = 0; k < Shots; k++) { if (shot[k].x == best) return; if (shot[k].x < 0f) { slot = k; break; } if (shot[k].y > shot[slot].y) slot = k; }
            shot[slot] = new Vector4(best, 0f, way.x, way.z); Broken++;
        }
        double Lap() { double beats = clock / data.beat, beat = beats - Math.Floor(beats), way = (beats - .72 * Math.Sin(beat * 2 * Math.PI) / (2 * Math.PI)) * step * .5 / length; return way - Math.Floor(way); }
        Vector3 Middle(int record, double lap) { double at = (double)record / data.records + lap; at -= Math.Floor(at); return Along((float)at, out _) - Vector3.up * data.drop; }
        Vector3 Along(float lap, out Vector3 way) { float x = lap * Rail; int i = (int)x; Vector3 a = rail[i % Rail], b = rail[(i + 1) % Rail]; way = (b - a).normalized; return Vector3.Lerp(a, b, x - i); }

        // ---- building it, once per map

        void Build()
        {
            Walk(); step = length / data.records; presses = Mathf.Min(Heads, data.presses.Length); for (int i = 0; i < Heads; i++) blow[i] = long.MinValue; for (int k = 0; k < Shots; k++) shot[k] = new Vector4(-9f, -1f, 0f, 0f);
            records = Paint("SpeedPlantRecords"); heads = Paint("SpeedPlantHeads"); glow = Paint("SpeedPlantGlow"); if (records == null || heads == null || glow == null) { Freeze(); return; }
            var points = new Texture2D(Rail, 1, TextureFormat.RGBAFloat, false, true) { name = "Plant rail", filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat }; owned.Add(points); var raw = new Color[Rail]; for (int i = 0; i < Rail; i++) raw[i] = new Color(rail[i].x, rail[i].y, rail[i].z, 1f); points.SetPixels(raw); points.Apply(false, true);
            int n = data.light.Length / 24; var lit = new Texture2D(n, 4, TextureFormat.RGBA32, false, true) { name = "Plant light", filterMode = FilterMode.Bilinear, wrapModeU = TextureWrapMode.Repeat, wrapModeV = TextureWrapMode.Clamp }; owned.Add(lit); var px = new Color32[n * 4]; for (int i = 0; i < n; i++) for (int d = 0; d < 4; d++) px[d * n + i] = Hex(data.light, (i * 4 + d) * 6); lit.SetPixels32(px); lit.Apply(false, true);
            foreach (var m in new[] { records, glow })
            {
                m.SetTexture("_Rail", points); m.SetTexture("_RailLight", lit); m.SetVector("_RailSize", new Vector4(Rail, length, data.records, data.drop)); m.SetVector("_Heat", new Vector4(data.hot, data.cool[0], data.cool[1], data.label));
                m.SetVector("_Wear", new Vector4(data.metal[0], data.metal[1], data.sleeve[0], data.sleeve[1])); m.SetVectorArray(ShotId, shot);
            }
            var covers = new Vector4[8]; for (int i = 0; i < 8; i++) covers[i] = data.covers != null && data.covers.Length >= 32 ? new Vector4(data.covers[i * 4], data.covers[i * 4 + 1], data.covers[i * 4 + 2], data.covers[i * 4 + 3]) : new Vector4(0f, 0f, 1f, 1f); records.SetVectorArray("_Covers", covers);
            Borrow(records, "_Sleeves", "props"); Borrow(heads, "_Trim", "trim");
            var place = new Vector4[Heads]; var puff = new Vector4[Heads]; for (int i = 0; i < presses; i++) { var p = data.presses[i]; float a = p.yaw * Mathf.Deg2Rad; place[i] = new Vector4(p.x, p.z, Mathf.Sin(a), Mathf.Cos(a)); puff[i] = new Vector4(p.act == "steam" ? 1f : p.act == "sleep" ? .40f : .70f, p.floor, 0f, 0f); }
            glow.SetVectorArray("_Place", place); glow.SetVectorArray("_Puff", puff);
            Draw("Records", RecordMesh(), records); Draw("Press heads", HeadMesh(null), heads); Draw("Glow and steam", GlowMesh(), glow);
        }
        Material Paint(string name) { var s = Resources.Load<Shader>("SpeedPlant/" + name); if (s == null || !s.isSupported) { Debug.LogWarning("SPEED plant: shader " + name + " is not available; the plant stands still"); return null; } var m = new Material(s) { name = name }; owned.Add(m); return m; }
        void Borrow(Material to, string slot, string from) { Material source; if (loop.Map.TryReadSourceMaterial(from, out source) && source.HasProperty("_BaseMap")) to.SetTexture(slot, source.GetTexture("_BaseMap")); }
        void Draw(string name, Mesh mesh, Material material)
        {
            owned.Add(mesh); mesh.UploadMeshData(true); var go = new GameObject(name); go.layer = gameObject.layer; go.transform.SetParent(root, false); go.AddComponent<MeshFilter>().sharedMesh = mesh; var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = material;
            r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; r.motionVectorGenerationMode = MotionVectorGenerationMode.ForceNoMotion;
        }
        static int Nibble(char c) { return c <= '9' ? c - '0' : (c | 32) - 'a' + 10; }
        static Color32 Hex(string s, int at) { return new Color32((byte)(Nibble(s[at]) * 16 + Nibble(s[at + 1])), (byte)(Nibble(s[at + 2]) * 16 + Nibble(s[at + 3])), (byte)(Nibble(s[at + 4]) * 16 + Nibble(s[at + 5])), 255); }

        /// <summary>The corner points of the map become evenly spaced ones.</summary>
        void Walk()
        {
            int n = data.rail.Length / 3; var p = new Vector3[n + 1]; var at = new float[n + 1]; for (int i = 0; i <= n; i++) { int k = i % n * 3; p[i] = new Vector3(data.rail[k], data.rail[k + 1], data.rail[k + 2]); if (i > 0) at[i] = at[i - 1] + Vector3.Distance(p[i], p[i - 1]); }
            length = at[n]; rail = new Vector3[Rail]; for (int i = 0, k = 0; i < Rail; i++) { float s = length * i / Rail; while (k < n - 1 && at[k + 1] <= s) k++; rail[i] = Vector3.Lerp(p[k], p[k + 1], (s - at[k]) / Mathf.Max(at[k + 1] - at[k], 1e-4f)); }
        }
        Bounds Reach() { var b = new Bounds(rail[0], Vector3.zero); foreach (var p in rail) b.Encapsulate(p); foreach (var p in data.presses) b.Encapsulate(new Vector3(p.x, p.floor, p.z)); b.Expand(3.5f); return b; }

        Mesh RecordMesh()
        {
            int per = Wedges * 3 + 8 + 6, n = data.records; var v = new List<Vector3>(n * per); var uv = new List<Vector4>(n * per); var t = new List<int>(n * 78); for (int i = 0; i < n; i++)
            {
                int cover = i * 5 % 8; for (int w = 0; w < Wedges; w++) { float a = w * 2f * Mathf.PI / Wedges, b = (w + 1) * 2f * Mathf.PI / Wedges, m = (a + b) * .5f; int k = v.Count; v.Add(new Vector3(0f, 0f, 0f)); v.Add(new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f)); v.Add(new Vector3(Mathf.Cos(b), Mathf.Sin(b), 0f)); for (int q = 0; q < 3; q++) { uv.Add(new Vector4(i, m, 1f, cover)); t.Add(k + q); } }
                for (int s = -1; s <= 1; s += 2) { int k = v.Count; for (int q = 0; q < 4; q++) { v.Add(new Vector3(q == 1 || q == 2 ? 1f : -1f, q > 1 ? 1f : -1f, 1f)); uv.Add(new Vector4(i, 0f, s, cover)); } Quad(t, k); }
                int h = v.Count; for (int q = 0; q < 6; q++) { float a = q % 3 * 2.0944f; v.Add(new Vector3(Mathf.Cos(a), q < 3 ? 0f : -1f, 2f)); uv.Add(new Vector4(i, Mathf.Sin(a), 1f, cover)); } for (int q = 0; q < 3; q++) { int a = h + q, b = h + (q + 1) % 3; t.Add(a); t.Add(b); t.Add(b + 3); t.Add(a); t.Add(b + 3); t.Add(a + 3); }
            }
            return Make("Records", v, uv, null, null, t);
        }
        static void Quad(List<int> t, int k) { t.Add(k); t.Add(k + 1); t.Add(k + 2); t.Add(k); t.Add(k + 2); t.Add(k + 3); }

        Mesh GlowMesh()
        {
            var v = new List<Vector3>(); var uv = new List<Vector4>(); var t = new List<int>(); for (int i = 0; i < data.records; i++) Card(v, uv, t, 0f, new Vector4(i, 0f, 0f, 0f));
            for (int i = 0; i < presses; i++) { bool sleeps = data.presses[i].act == "sleep"; int puffs = data.presses[i].act == "steam" ? 6 : 4; if (!sleeps) for (int s = 0; s < 4; s++) Card(v, uv, t, 1f, new Vector4(i, 0f, s, 0f)); for (int s = -1; s <= 1; s += 2) for (int k = 0; k < puffs; k++) Card(v, uv, t, 2f, new Vector4(i, k * 2 + (s > 0 ? 1 : 0), s, k * .13f)); }
            return Make("Glow and steam", v, uv, null, null, t);
        }
        static void Card(List<Vector3> v, List<Vector4> uv, List<int> t, float kind, Vector4 what) { int k = v.Count; for (int q = 0; q < 4; q++) { v.Add(new Vector3(q == 1 || q == 2 ? 1f : -1f, q > 1 ? 1f : -1f, kind)); uv.Add(what); } Quad(t, k); }

        Mesh Make(string name, List<Vector3> v, List<Vector4> uv, List<Vector4> uv1, List<Vector4> uv2, List<int> t)
        {
            var m = new Mesh { name = "Plant " + name, indexFormat = v.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 }; m.SetVertices(v); m.SetUVs(0, uv); if (uv1 != null) m.SetUVs(1, uv1); if (uv2 != null) m.SetUVs(2, uv2); m.SetTriangles(t, 0, false); m.bounds = Reach(); Triangles += t.Count / 3; return m;
        }

        // ---- the heads: the same platen, teeth and ram the map used to have, lit by the light the map baked there

        sealed class Forge { public readonly List<Vector3> V = new List<Vector3>(); public readonly List<Vector4> Uv = new List<Vector4>(), Part = new List<Vector4>(), Paint = new List<Vector4>(); public readonly List<int> T = new List<int>(); public Vector3 At, Right, Ahead; public int Press; public Vector3[] Light = new Vector3[6]; }
        static Vector3 Shade(Forge f, Vector3 n) { Vector3 k = Vector3.Scale(n, n); return f.Light[n.x > 0f ? 0 : 1] * k.x + f.Light[n.y > 0f ? 2 : 3] * k.y + f.Light[n.z > 0f ? 4 : 5] * k.z; }
        /// <summary>One flat piece, corners in press coordinates; `rides` per corner: 1 moves with the head. Wound so that its front looks along `n`.</summary>
        static void Face(Forge f, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Vector3 na, Vector3 nb, Vector4 rides, Vector3 tint, float fire, float catches, Vector2 ua, Vector2 ub, Vector2 uc, Vector2 ud)
        {
            int k = f.V.Count; Vector3 P(Vector3 q) { return f.At + f.Right * q.x + Vector3.up * q.y + f.Ahead * q.z; } Vector3 D(Vector3 q) { return f.Right * q.x + Vector3.up * q.y + f.Ahead * q.z; }
            f.V.Add(P(a)); f.V.Add(P(b)); f.V.Add(P(c)); f.V.Add(P(d)); f.Uv.Add(ua); f.Uv.Add(ub); f.Uv.Add(uc); f.Uv.Add(ud); Vector3 la = Vector3.Scale(Shade(f, D(na)), tint), lb = Vector3.Scale(Shade(f, D(nb)), tint); f.Paint.Add(la); f.Paint.Add(lb); f.Paint.Add(lb); f.Paint.Add(la);
            for (int i = 0; i < 4; i++) f.Part.Add(new Vector4(f.Press, rides[i], fire, catches)); Vector3 x = D(b - a), y = D(d - a); bool front = Vector3.Dot(Vector3.Cross(x, y), D(na + nb)) > 0f; f.T.Add(k); f.T.Add(front ? k + 1 : k + 2); f.T.Add(front ? k + 2 : k + 1); f.T.Add(k); f.T.Add(front ? k + 2 : k + 3); f.T.Add(front ? k + 3 : k + 2);
        }
        static void Box(Forge f, Vector3 lo, Vector3 hi, Vector3 tint, float[] band, float catches, bool back)
        {
            Vector3 m = (lo + hi) * .5f, e = (hi - lo) * .5f; for (int axis = 0; axis < 3; axis++) for (int s = -1; s <= 1; s += 2)
            {
                if (!back && axis == 2 && s < 0) continue; Vector3 n = Vector3.zero; n[axis] = s; int i = axis == 0 ? 2 : 0, j = axis == 1 ? 2 : 1; Vector3 u = Vector3.zero, v = Vector3.zero; u[i] = e[i]; v[j] = e[j]; Vector3 c = m + n * e[axis]; float wide = 2f * e[i], high = 2f * e[j]; bool turn = high > wide;
                float run = (turn ? high : wide) / band[2], part = Mathf.Max(Mathf.Min((turn ? wide : high) / ((band[1] - band[0]) * band[2]), 1f), .22f) * .48f * (band[1] - band[0]), mid = (band[0] + band[1]) * .5f, from = Mathf.Repeat((f.At.x + f.At.z + c.x * 3f + c.y) * .37f, 1f);
                Vector2 U(float a, float b) { return turn ? new Vector2(from + run * b, mid + (a * 2f - 1f) * part) : new Vector2(from + run * a, mid + (b * 2f - 1f) * part); }
                Face(f, c - u - v, c + u - v, c + u + v, c - u + v, n, n, Vector4.one, tint, 0f, n.y < 0f ? catches : n.y > 0f ? 0f : catches * .35f, U(0f, 0f), U(1f, 0f), U(1f, 1f), U(0f, 1f));
            }
        }
        static void Drum(Forge f, float r, float z, float low, float high, bool lowRides, bool highRides, int sides, Vector3 tint, float[] band, float fire, float catches)
        {
            for (int i = 0; i < sides; i++)
            {
                float a = i * 2f * Mathf.PI / sides, b = (i + 1) * 2f * Mathf.PI / sides; Vector3 na = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)), nb = new Vector3(Mathf.Sin(b), 0f, Mathf.Cos(b)), c = new Vector3(0f, 0f, z); float ua = a * r / 4f, ub = b * r / 4f, v0 = fire > 0f ? 0f : band[0] + (band[1] - band[0]) * .03f, v1 = fire > 0f ? 1f : band[0] + (band[1] - band[0]) * .97f;
                Face(f, c + na * r + Vector3.up * low, c + nb * r + Vector3.up * low, c + nb * r + Vector3.up * high, c + na * r + Vector3.up * high, na, nb, new Vector4(lowRides ? 1f : 0f, lowRides ? 1f : 0f, highRides ? 1f : 0f, highRides ? 1f : 0f), tint, fire, catches, new Vector2(ua, v0), new Vector2(ub, v0), new Vector2(ub, v1), new Vector2(ua, v1));
            }
        }
        Forge HeadParts()
        {
            var f = new Forge(); for (int i = 0; i < presses; i++)
            {
                var p = data.presses[i]; float a = p.yaw * Mathf.Deg2Rad; f.Press = i; f.At = new Vector3(p.x, 0f, p.z); f.Ahead = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)); f.Right = new Vector3(Mathf.Cos(a), 0f, -Mathf.Sin(a)); for (int d = 0; d < 6; d++) { var c = Hex(p.light, d * 6); f.Light[d] = new Vector3(c.r, c.g, c.b) / 200f; }
                Vector3 paint = new Vector3(p.tint[0], p.tint[1], p.tint[2]) * .85f, tooth = new Vector3(1.25f, 1.2f, 1.05f);
                Drum(f, .84f, .06f, 0f, .16f, true, true, 16, Vector3.one, data.steel, 0f, .30f);
                for (int s = 0; s < 16; s += 2) { Vector3 Rim(int k) { float b = k * Mathf.PI / 8f; return new Vector3(Mathf.Sin(b) * .84f, 0f, .06f + Mathf.Cos(b) * .84f); } Vector2 W(Vector3 q) { return new Vector2(q.x / 4f, Mathf.Lerp(data.steel[0], data.steel[1], .5f + q.z * .5f)); } Vector3 o = new Vector3(0f, 0f, .06f), r0 = Rim(s), r1 = Rim(s + 1), r2 = Rim(s + 2); Face(f, o, r0, r1, r2, Vector3.down, Vector3.down, Vector4.one, Vector3.one, 0f, 1f, W(o), W(r0), W(r1), W(r2)); }
                Box(f, new Vector3(-1.06f, .16f, -.86f), new Vector3(1.06f, .40f, .86f), paint, data.paint, .5f, true);
                Drum(f, .30f, 0f, .38f, 2.74f, true, false, 10, new Vector3(1.4f, 1.35f, 1.3f), data.steel, 0f, 0f);
                for (int k = 0; k < 7; k++) { float x = -.78f + k * .26f, z = .06f + .86f * Mathf.Sqrt(Mathf.Max(0f, 1f - x * x / 1.1025f)); Box(f, new Vector3(x - .075f, -.16f, z - .035f), new Vector3(x + .075f, .01f, z + .035f), tooth, data.paint, .45f, false); }
                Drum(f, .66f, .06f, p.floor - .01f, 0f, false, true, 12, Vector3.one, data.steel, 1f, 0f);
            }
            return f;
        }
        Mesh HeadMesh(Forge f) { f = f ?? HeadParts(); return Make("Press heads", f.V, f.Uv, f.Part, f.Paint, f.T); }

        /// <summary>No shader: the plant as a still, in the map's own unlit paint, so the color line along the rail still shows the way.</summary>
        void Freeze()
        {
            frozen = true; Material paint; if (!loop.Map.TryReadSourceMaterial("glow", out paint)) return; var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>(); int n = data.light.Length / 24;
            for (int i = 0; i < data.records; i++)
            {
                float lap = i / (float)data.records, s = lap * length; Vector3 way, at = Along(lap, out way) - Vector3.up * data.drop; way.y = 0f; Vector3 side = Quaternion.Euler(0f, i % 2 == 0 ? 40f : -40f, 0f) * way.normalized; side = new Vector3(side.z, 0f, -side.x);
                float heat = s > data.hot ? 1f : Mathf.Clamp01(1f - (s - data.cool[0]) / (data.cool[1] - data.cool[0])); Color light = Hex(data.light, Mathf.Min(n - 1, (int)(lap * n)) * 24); bool sleeve = s > data.sleeve[0] && s < data.sleeve[1], metal = s > data.metal[0] && s < data.metal[1]; Color cold = (sleeve ? Color.HSVToRGB(i * .13f % 1f, .6f, .8f) : metal ? new Color(.7f, .78f, .82f) : new Color(.12f, .115f, .14f)) * light * 1.275f;
                Color rim = Color.Lerp(cold, new Color(1f, .29f, .071f), heat), mid = Color.Lerp(cold, new Color(1f, .824f, .341f), heat); rim.a = mid.a = 1f; int k = v.Count, sides = sleeve ? 4 : 12; v.Add(at); c.Add(mid); for (int q = 0; q < sides; q++) { float a = (q + .5f) * 2f * Mathf.PI / sides, r = data.radius * (sleeve ? 1.35f : 1f); v.Add(at + side * (Mathf.Cos(a) * r) + Vector3.up * (Mathf.Sin(a) * r)); c.Add(rim); t.Add(k); t.Add(k + 1 + q); t.Add(k + 1 + (q + 1) % sides); }
            }
            var f = HeadParts(); int from = v.Count; for (int i = 0; i < f.V.Count; i++) { var p = data.presses[(int)f.Part[i].x]; float y = p.floor + Mathf.Lerp(p.shut, p.open, .7f); v.Add(f.V[i] + Vector3.up * (f.Part[i].y * y)); Color q = f.Part[i].z > .5f ? Color.Lerp(new Color(1f, .70f, .28f), new Color(1f, .35f, .09f), f.Uv[i].y) : (Color)(f.Paint[i] * .55f); q.a = 1f; c.Add(q); } foreach (int i in f.T) t.Add(from + i);
            var m = new Mesh { name = "Plant, standing still", indexFormat = IndexFormat.UInt32 }; m.SetVertices(v); m.SetColors(c); m.SetTriangles(t, 0); m.RecalculateNormals(); Triangles = t.Count / 3; Draw("Plant, standing still", m, paint);
        }
    }
}
#endif
