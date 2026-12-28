#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The flood of GRAVITY RUN: a wave comes down the chute, falls into the town and then the whole valley fills. One clock drives all
    /// of it, so "how far ahead are you" is a number of seconds anywhere on the way.
    /// </summary>
    public sealed class SpeedFlood : MonoBehaviour
    {
        internal const float WaveSpeed = 19f, WaveAt = 3f; const float Width = 21f, Cell = 8f, X0 = -232f, X1 = 232f, Z0 = -380f, Z1 = -4f, Dry = -60f, Reach = 14f;
        // When the valley stands how high (seconds, metres above the map's zero).
        static readonly Vector2[] Rise = { new Vector2(0f, -9f), new Vector2(16f, -2f), new Vector2(24f, 5f), new Vector2(36f, 50f), new Vector2(47f, 98f), new Vector2(58f, 140f), new Vector2(67f, 164f), new Vector2(75f, 173f), new Vector2(84f, 178f) };

        Transform map; Vector3[] way, side; float[] at; int lip; float floor;
        Mesh lake, chute; Material skin; Texture2D noise; Vector3[] chuteAt; Vector2[] chuteGround; float[] ground; Vector2[] lakeGround; int cols, rows, sampled; Transform lakeBody;
        /// <summary>The clock of the water. Set it back and the water goes back.</summary>
        internal float T;

        internal static SpeedFlood Create(Transform parent, Transform map, Vector3[] chutePath) { var f = new GameObject("Flood").AddComponent<SpeedFlood>(); f.transform.SetParent(parent, false); f.map = map; f.Build(chutePath); return f; }

        void Build(Vector3[] path)
        {
            // The chute, every 2.5 m, and then the fall into the town.
            var line = new List<Vector3>(); for (int i = 0; i + 1 < path.Length; i++) { float d = Vector3.Distance(path[i], path[i + 1]); int n = Mathf.Max(1, Mathf.RoundToInt(d / 2.5f)); for (int k = 0; k < n; k++) line.Add(Vector3.Lerp(path[i], path[i + 1], k / (float)n)); } line.Add(path[path.Length - 1]); lip = line.Count - 1;
            Vector3 v = (line[lip] - line[lip - 3]).normalized * WaveSpeed, p = line[lip]; for (int i = 0; i < 60 && p.y > -4f; i++) { v += Vector3.down * 13f * .11f; p += v * .11f; line.Add(p); }
            way = new Vector3[line.Count]; at = new float[line.Count]; side = new Vector3[line.Count]; for (int i = 0; i < line.Count; i++) { way[i] = map.TransformPoint(line[i]); at[i] = i == 0 ? 0f : at[i - 1] + Vector3.Distance(way[i], way[i - 1]); }
            for (int i = 0; i < way.Length; i++) { Vector3 d = way[Mathf.Min(i + 1, way.Length - 1)] - way[Mathf.Max(0, i - 1)]; d.y = 0f; side[i] = Vector3.Cross(Vector3.up, d.normalized); } floor = map.position.y;

            noise = Lace(); var shader = Resources.Load<Shader>("SpeedFlood"); skin = new Material(shader) { name = "Flood water" }; skin.SetTexture("_Noise", noise); var sun = RenderSettings.sun; if (sun != null) { skin.SetVector("_SunWay", -sun.transform.forward); skin.SetColor("_Sun", sun.color); } if (RenderSettings.fog) skin.SetColor("_SkyLow", Color.Lerp(RenderSettings.fogColor, new Color(.72f, .52f, .46f), .4f));
            BuildLake(); BuildChute();
        }

        void BuildLake()
        {
            cols = Mathf.RoundToInt((X1 - X0) / Cell) + 1; rows = Mathf.RoundToInt((Z1 - Z0) / Cell) + 1; int n = cols * rows; ground = new float[n]; lakeGround = new Vector2[n]; var v = new Vector3[n]; var uv = new Vector2[n]; var flow = new Vector2[n]; var tri = new List<int>((cols - 1) * (rows - 1) * 6);
            for (int r = 0; r < rows; r++) for (int c = 0; c < cols; c++)
            {
                int i = r * cols + c; v[i] = new Vector3(X0 + c * Cell, 0f, Z0 + r * Cell); uv[i] = new Vector2(v[i].x, v[i].z); ground[i] = Dry; lakeGround[i] = new Vector2(Dry, 0f); flow[i] = new Vector2(Mathf.Sin(v[i].z * .021f) * 1.6f - .8f, Mathf.Cos(v[i].x * .017f) * 1.6f);
                if (r + 1 < rows && c + 1 < cols) { tri.Add(i); tri.Add(i + cols); tri.Add(i + 1); tri.Add(i + 1); tri.Add(i + cols); tri.Add(i + cols + 1); }
            }
            lake = new Mesh { name = "Flood lake" }; lake.vertices = v; lake.uv = uv; lake.uv2 = lakeGround; lake.uv3 = flow; lake.triangles = tri.ToArray(); lake.bounds = new Bounds(new Vector3((X0 + X1) * .5f, 0f, (Z0 + Z1) * .5f), new Vector3(X1 - X0, 12f, Z1 - Z0)); lakeBody = Hang("Lake", lake); lakeBody.SetPositionAndRotation(map.position, map.rotation);
        }
        const int Across = 8;
        void BuildChute()
        {
            int n = way.Length * (Across + 1); chuteAt = new Vector3[n]; chuteGround = new Vector2[n]; var uv = new Vector2[n]; var flow = new Vector2[n]; var tri = new List<int>();
            for (int i = 0; i < way.Length; i++) for (int k = 0; k <= Across; k++) { int q = i * (Across + 1) + k; uv[q] = new Vector2((k / (float)Across - .5f) * Width, at[i]); flow[q] = new Vector2(0f, WaveSpeed * .8f); if (i + 1 < way.Length && k < Across) { int u = q + Across + 1; tri.Add(q); tri.Add(u); tri.Add(q + 1); tri.Add(q + 1); tri.Add(u); tri.Add(u + 1); } }
            chute = new Mesh { name = "Flood chute" }; chute.MarkDynamic(); Pour(); chute.vertices = chuteAt; chute.uv = uv; chute.uv2 = chuteGround; chute.uv3 = flow; chute.triangles = tri.ToArray(); var b = new Bounds(way[0], Vector3.zero); foreach (var p in way) b.Encapsulate(p); b.Expand(30f); chute.bounds = b; Hang("Chute", chute);
        }
        Transform Hang(string name, Mesh mesh) { var go = new GameObject(name); go.transform.SetParent(transform, false); var r = SpeedGlowMaterials.Attach(go, mesh, skin); r.shadowCastingMode = ShadowCastingMode.Off; go.transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity); return go.transform; }

        // How high the water stands over the chute, this far behind the front.
        static float Sheet(float behind) { if (behind <= 0f) return -1.6f + Mathf.Max(-4f, behind * .5f); float crest = behind < 3.2f ? Mathf.Sin(behind / 3.2f * Mathf.PI * .5f) * 4.6f : Mathf.Lerp(4.6f, 2.1f, Mathf.SmoothStep(0f, 1f, (behind - 3.2f) / 15f)); return crest; }
        float Front { get { return (T - WaveAt) * WaveSpeed; } }

        void Pour()
        {
            float front = Front, t = Time.time;
            for (int i = 0; i < way.Length; i++)
            {
                float behind = front - at[i], fall = i <= lip ? 0f : (i - lip) / (float)(way.Length - lip);
                for (int k = 0; k <= Across; k++)
                {
                    float x = k / (float)Across * 2f - 1f, late = Mathf.Abs(x) * 2.6f + Mathf.Sin(x * 5f + front * .11f) * 1.3f, b = behind - late, h = Sheet(b); if (b > 0f) h += (Mathf.Sin(at[i] * .55f - t * 7f + x * 2f) + Mathf.Sin(at[i] * 1.3f - t * 11f - x * 4f) * .6f) * .28f * Mathf.Min(1f, b * .4f); int q = i * (Across + 1) + k;
                    if (i > lip) h = b > 0f ? 1.4f + (1f - x * x) * 5.5f * Mathf.Min(1f, fall * 3f) + Mathf.Sin(at[i] * .9f - t * 9f + x * 6f) * .7f * fall : -Mathf.Min(8f, -b); Vector3 p = way[i] + side[i] * (x * Width * .5f * (1f + fall * .6f)); chuteAt[q] = p + Vector3.up * h; float foam = b <= 0f ? 0f : Mathf.Max(Mathf.Clamp01(1.25f - b * .11f), i > lip ? .55f + fall * .45f : .12f + Mathf.Abs(x) * .32f); chuteGround[q] = new Vector2(i <= lip ? p.y - (b > 0f ? .6f : 0f) : p.y - 30f, foam);
                }
                // Not there yet: folded onto the front so no triangle hangs in the air past the lip.
                if (i > lip && behind <= 0f) { int from = Mathf.Max(lip, Last(front)); for (int k = 0; k <= Across; k++) chuteAt[i * (Across + 1) + k] = chuteAt[from * (Across + 1) + k]; }
            }
        }
        int Last(float front) { int i = 0; while (i + 1 < at.Length && at[i + 1] < front) i++; return i; }

        internal static float LevelAt(float t) { if (t <= Rise[0].x) return Rise[0].y; for (int i = 0; i + 1 < Rise.Length; i++) if (t < Rise[i + 1].x) { float k = (t - Rise[i].x) / (Rise[i + 1].x - Rise[i].x); return Mathf.Lerp(Rise[i].y, Rise[i + 1].y, k); } return Rise[Rise.Length - 1].y; }
        static float TimeOf(float y) { if (y <= Rise[0].y) return Rise[0].x; for (int i = 0; i + 1 < Rise.Length; i++) if (y < Rise[i + 1].y) return Mathf.Lerp(Rise[i].x, Rise[i + 1].x, (y - Rise[i].y) / (Rise[i + 1].y - Rise[i].y)); return Rise[Rise.Length - 1].x + (y - Rise[Rise.Length - 1].y) * 1.4f; }
        internal float Level { get { return floor + LevelAt(T); } }

        /// <summary>On the chute: how far down it, and how high over its bed.</summary>
        bool OnChute(Vector3 feet, out float down, out float over, out Vector3 along)
        {
            down = over = 0f; along = Vector3.forward; float best = float.MaxValue; int near = 0; for (int i = 0; i <= lip; i++) { Vector3 d = feet - way[i]; d.y *= .6f; float s = d.sqrMagnitude; if (s < best) { best = s; near = i; } }
            Vector3 o = feet - way[near]; along = (way[Mathf.Min(near + 1, way.Length - 1)] - way[Mathf.Max(0, near - 1)]).normalized; float lateral = Mathf.Abs(Vector3.Dot(o, side[near])); down = at[near] + Vector3.Dot(o, along); over = o.y - along.y * Vector3.Dot(new Vector3(o.x, 0f, o.z), along); return lateral < Reach && over > -4f && over < 26f && down < at[lip] + 3f && down > -30f;
        }
        /// <summary>The second at which the water gets here.</summary>
        internal float Due(Vector3 feet) { float down, over; Vector3 along; float lake = TimeOf(feet.y - floor); return OnChute(feet, out down, out over, out along) ? Mathf.Min(lake, WaveAt + down / WaveSpeed) : lake; }
        internal float Ahead(Vector3 feet) { return Due(feet) - T; }
        /// <summary>How deep these feet stand in it (0: dry), and which way it pulls.</summary>
        internal float Depth(Vector3 feet, out Vector3 pull)
        {
            pull = Vector3.zero; float deep = Level - feet.y, down, over; Vector3 along; if (OnChute(feet, out down, out over, out along)) { float h = Sheet(Front - down) - over; if (h > .1f && h > deep) { pull = along * WaveSpeed; return h; } } return Mathf.Max(0f, deep);
        }

        void LateUpdate()
        {
            if (map == null) return;
            // The ground under the lake, a few hundred points a frame: that is where it foams.
            if (sampled < ground.Length)
            {
                int stop = Mathf.Min(ground.Length, sampled + 220); var hits = map.lossyScale.y > 0f; for (; sampled < stop; sampled++) { int c = sampled % cols, r = sampled / cols; RaycastHit hit; Vector3 from = map.TransformPoint(new Vector3(X0 + c * Cell, 250f, Z0 + r * Cell)); ground[sampled] = hits && Physics.Raycast(from, Vector3.down, out hit, 320f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) ? hit.point.y : Dry; lakeGround[sampled] = new Vector2(ground[sampled], 0f); } lake.uv2 = lakeGround;
            }
            Vector3 p = lakeBody.position; p.y = Level; lakeBody.position = p; Pour(); int into = way.Length - 1; while (into > lip && way[into].y < p.y) into--; float grow = Mathf.Clamp01((Front - at[into]) / 40f); skin.SetVector("_Fall", new Vector4(way[into].x, p.y, way[into].z, grow <= 0f || into <= lip ? 0f : 12f + 26f * grow)); chute.vertices = chuteAt; chute.uv2 = chuteGround;
        }
        /// <summary>The closest of the water, for its sound.</summary>
        internal Vector3 Voice(Vector3 ear) { float down, over; Vector3 along; if (OnChute(ear, out down, out over, out along)) return way[Last(Mathf.Max(0f, Front))]; return new Vector3(ear.x, Mathf.Min(ear.y, Level), ear.z); }

        // Torn lace (R: the lines between cells), swell (G) and grain (B), tiling.
        static Texture2D Lace()
        {
            const int N = 256; var px = new Color32[N * N]; var rnd = new System.Random(41); var big = Cells(rnd, 9); var small = Cells(rnd, 21); var soft = Dice(rnd, 64); var hard = Dice(rnd, 64);
            for (int y = 0; y < N; y++) for (int x = 0; x < N; x++)
            {
                float u = x / (float)N, v = y / (float)N, wx = u + Wave(u, v, 3, 1) * .02f, wy = v + Wave(v, u, 2, 5) * .02f, a = Edge(big, 9, wx, wy), b = Edge(small, 21, wx, wy); float lace = Mathf.Clamp01(Mathf.Max(1f - a * 2.6f, (1f - b * 2.2f) * .72f)); float swell = Cloud(soft, 64, u, v, 4), grain = Cloud(hard, 64, v + .37f, u, 4);
                px[y * N + x] = new Color32((byte)(lace * 255f), (byte)(Mathf.Clamp01(swell) * 255f), (byte)(Mathf.Clamp01(grain) * 255f), 255);
            }
            var t = new Texture2D(N, N, TextureFormat.RGBA32, true, true) { name = "Flood lace", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 }; t.SetPixels32(px); t.Apply(true, true); return t;
        }
        static float Wave(float u, float v, int a, int b) { return Mathf.Sin((u * a + v * b) * Mathf.PI * 2f + Mathf.Sin((u * b - v * a) * Mathf.PI * 2f) * 1.3f); }
        static Vector2[] Cells(System.Random r, int n) { var c = new Vector2[n * n]; for (int i = 0; i < c.Length; i++) c[i] = new Vector2((float)r.NextDouble(), (float)r.NextDouble()); return c; }
        static float[] Dice(System.Random r, int n) { var d = new float[n * n]; for (int i = 0; i < d.Length; i++) d[i] = (float)r.NextDouble(); return d; }
        // Tiling value noise, a few octaves from 4 cells up, stretched to use the whole range.
        static float Cloud(float[] dice, int n, float u, float v, int octaves)
        {
            float sum = 0f, weight = .5f, all = 0f; int size = 5; for (int o = 0; o < octaves; o++, size *= 2, weight *= .55f) { float x = Mathf.Repeat(u, 1f) * size, y = Mathf.Repeat(v, 1f) * size; int cx = (int)x, cy = (int)y; float fx = x - cx, fy = y - cy; fx = fx * fx * (3f - 2f * fx); fy = fy * fy * (3f - 2f * fy); int x1 = (cx + 1) % size, y1 = (cy + 1) % size, k = o * 17; float a = dice[((cy + k) % n) * n + cx % n], b = dice[((cy + k) % n) * n + x1 % n], c = dice[((y1 + k) % n) * n + cx % n], d = dice[((y1 + k) % n) * n + x1 % n]; sum += Mathf.Lerp(Mathf.Lerp(a, b, fx), Mathf.Lerp(c, d, fx), fy) * weight; all += weight; } return Mathf.Clamp01((sum / all - .5f) * 1.7f + .5f);
        }
        static float Edge(Vector2[] cells, int n, float u, float v)
        {
            float x = Mathf.Repeat(u, 1f) * n, y = Mathf.Repeat(v, 1f) * n, one = 9f, two = 9f; int cx = (int)x, cy = (int)y;
            for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { var c = cells[((cy + j + n) % n) * n + (cx + i + n) % n]; float dx = cx + i + c.x - x, dy = cy + j + c.y - y, d = Mathf.Sqrt(dx * dx + dy * dy); if (d < one) { two = one; one = d; } else if (d < two) two = d; } return two - one;
        }
        void OnDestroy() { Destroy(lake); Destroy(chute); Destroy(skin); Destroy(noise); }
    }
}
#endif
