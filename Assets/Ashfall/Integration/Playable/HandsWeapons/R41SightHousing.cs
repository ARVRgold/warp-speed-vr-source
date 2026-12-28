#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>
    /// 0.4.1: the housing of a red dot or ring sight. A thin hoop round a clear window, painted with a piece of the gun's own skin (three square
    /// patches of its atlas, found by tools/speed-weapons/sight_patches.py) and with a silhouette of its own per family of skins: ears, horns, a
    /// mohawk, tentacles, antennae. One mesh and the gun's own material, so a sight costs one draw call where the old box cost twenty-seven.
    /// </summary>
    internal static class R41SightHousing
    {
        internal enum Form { Sober, Bone, Punk, Beast, Sea, Plague, Gator, Bat, Spider, Insect, Sun, Ram }
        internal static Form FormOf(string skin)
        {
            switch (skin)
            {
                case "boneyard": case "banshee": case "gallows": case "headstone": return Form.Bone;
                case "riot": case "static": case "volt": case "phantom": return Form.Punk;
                case "roadkill": case "howl": case "alleycat": return Form.Beast;
                case "undertow": case "pelagic": case "lamprey": return Form.Sea;
                case "plague": case "vigil": return Form.Plague;
                case "gator": case "snakeoil": return Form.Gator;
                case "bloodmoon": return Form.Bat;
                case "widow": return Form.Spider;
                case "hornet": case "mantis": case "marshlight": case "mothership": return Form.Insect;
                case "sunstroke": return Form.Sun;
                case "blackram": case "wicker": case "jackalope": return Form.Ram;
                case "doubletap": return Form.Punk;
                default: return Form.Sober;
            }
        }
        static readonly Color Red = new Color(1f, .10f, .04f), Lime = new Color(.45f, 1f, .03f), Cyan = new Color(.04f, .92f, 1f), Pink = new Color(1f, .08f, .62f), Yellow = new Color(1f, .78f, .02f);
        /// <summary>The color of the mark: always loud, and never the color of the gun round it.</summary>
        internal static Color MarkColor(Form f)
        {
            switch (f) { case Form.Punk: return Lime; case Form.Beast: case Form.Sun: case Form.Plague: return Cyan; case Form.Insect: return Pink; case Form.Bat: case Form.Ram: return Yellow; default: return Red; }
        }
        /// <summary>The strokes round the dot (R41Reticle.hlsl): 0 arcs, 1 darts, 2 slashes, 3 a closed ring with ticks.</summary>
        internal static float MarkForm(Form f)
        {
            switch (f) { case Form.Punk: case Form.Gator: case Form.Bat: case Form.Sun: return 1; case Form.Bone: case Form.Plague: case Form.Insect: return 2; case Form.Sober: case Form.Sea: return 3; default: return 0; }
        }
        /// <summary>0.5.1: every gun has a mark of its own (R41Reticle.hlsl), so you know with one eye what you hold. The FAL keeps its plain dot.</summary>
        internal static float Own(string gun)
        {
            switch (gun)
            {
                case "fal": return 4; /* the dot */ case "mp5": return 5; /* bold cross */ case "mp9": return 6; /* four lines, the middle open */ case "rfb": return 7; /* chevron */ case "akm": return 8; /* three posts */ case "cx4": return 9; /* triangle */
                case "magnum": return 10; /* a sheriff's star */ case "hyper2": return 11; /* ((.)) */ case "m1014": return 12; /* wide ring */ case "s85": return 13; /* diamond */ case "mk18": return 3; /* ring, dot and ticks */ default: return -1;
            }
        }
        /// <summary>The color comes from the skin (never the color of the gun round it); on a plain gun each mark has its own.</summary>
        internal static Color MarkColor(string gun, string skin)
        {
            var f = FormOf(skin); if (gun == "mp5") return Red; /* the red cross */ if (f != Form.Sober) return MarkColor(f); switch (gun) { case "cx4": case "rfb": return Lime; case "mp9": case "hyper2": case "m1014": return Cyan; case "magnum": return Yellow; case "s85": return Pink; default: return Red; }
        }
        internal static void Ink(Material m, string gun, string skin) { if (m == null) return; float own = Own(gun); m.SetColor("_Mark", MarkColor(gun, skin)); m.SetFloat("_Form", own < 0 ? MarkForm(FormOf(skin)) : own); }

        // ---------- the outline of the window: a ray from the middle to the first wall ----------
        const int Steps = 72;
        static float Reach(Form f, float x, float y, float a, float b)
        {
            float n = 0; float[] walls = null; // walls: nx, ny, distance (in units of a and b)
            switch (f)
            {
                case Form.Sea: case Form.Spider: case Form.Sun: n = 2.05f; break;
                case Form.Insect: n = 2.3f; break;
                case Form.Beast: case Form.Ram: n = 2.7f; break;
                case Form.Gator: case Form.Bat: n = 3.2f; break;
                case Form.Punk: walls = new[] { 0f, 1f, 1f, 0f, -1f, 1f, .90f, .44f, .95f, .90f, -.44f, .95f }; break;                      // a hexagon on its flat
                case Form.Bone: walls = new[] { 0f, 1f, 1f, 0f, -1f, 1f, .96f, -.28f, .84f, .87f, .50f, .97f }; break;                    // a coffin
                case Form.Plague: walls = new[] { 0f, -1f, 1f, 1f, 0f, .94f, .80f, .60f, .97f, .52f, .85f, 1.0f }; break;                  // a pointed arch
                default: walls = new[] { 0f, 1f, 1f, 0f, -1f, 1f, 1f, 0f, 1f, .7071f, .7071f, 1.13f, .7071f, -.7071f, 1.13f }; break;      // a square with its corners cut
            }
            float ux = x / a, uy = y / b;
            if (n > 0) return 1f / Mathf.Pow(Mathf.Pow(Mathf.Abs(ux), n) + Mathf.Pow(Mathf.Abs(uy), n), 1f / n);
            float r = 9f; ux = Mathf.Abs(ux); for (int i = 0; i < walls.Length; i += 3) { float along = walls[i] * ux + walls[i + 1] * uy; if (along > .0001f) r = Mathf.Min(r, walls[i + 2] / along); }
            return r;
        }
        static Vector2 Rim(Form f, float turn, float a, float b) { float x = Mathf.Cos(turn), y = Mathf.Sin(turn), r = Reach(f, x, y, a, b); return new Vector2(x * r, y * r); }
        static Vector2 Out(Form f, float turn, float a, float b) { var d = Rim(f, turn + .03f, a, b) - Rim(f, turn - .03f, a, b); return new Vector2(d.y, -d.x).normalized; }

        static readonly Dictionary<string, Mesh> cache = new Dictionary<string, Mesh>(StringComparer.Ordinal);
        /// <summary>The clear pane in the shape of the hoop, in the frame of a quad (one wide, one high).</summary>
        internal static Mesh Pane(string skin)
        {
            var f = FormOf(skin); string key = "pane " + f; Mesh mesh; if (cache.TryGetValue(key, out mesh) && mesh != null) return mesh;
            var v = new Vector3[Steps + 1]; var uv = new Vector2[Steps + 1]; var n = new Vector3[Steps + 1]; var t = new int[Steps * 3]; uv[Steps] = new Vector2(.5f, .5f); n[Steps] = Vector3.back;
            for (int i = 0; i < Steps; i++) { var p = Rim(f, i * Mathf.PI * 2 / Steps, .503f, .503f); v[i] = p; uv[i] = p + new Vector2(.5f, .5f); n[i] = Vector3.back; t[i * 3] = Steps; t[i * 3 + 1] = (i + 1) % Steps; t[i * 3 + 2] = i; }
            mesh = new Mesh { name = "R41 sight pane " + f, hideFlags = HideFlags.DontSave, vertices = v, normals = n, uv = uv, triangles = t }; mesh.RecalculateBounds(); cache[key] = mesh; return mesh;
        }
        /// <summary>The housing, the middle of its window at the origin and the eye on the side of -z. a, b: half the window; foot: how far below the middle its rail sits when the skin is not known; grow: the size of what stands on it; unit: meters per unit of the mount.</summary>
        internal static Mesh Housing(string profile, string skin, float a, float b, float foot, float grow, float unit = 1)
        {
            string key = profile + "|" + skin; Mesh mesh; if (cache.TryGetValue(key, out mesh) && mesh != null) return mesh;
            var w = new Work { F = FormOf(skin), A = a, B = b, K = grow }; float[] row; w.P = Patches.TryGetValue(key, out row) ? row : null; if (row != null) foot = Mathf.Max(b + .004f, row[9] / unit + .0025f);
            w.Hoop(); w.Foot(foot); w.Dress(); mesh = w.Mesh("R41 sight " + key); cache[key] = mesh; return mesh;
        }

        const int Paint = 0, Bright = 1, Dark = 2;
        sealed class Work
        {
            internal Form F; internal float A, B, K; internal float[] P;
            readonly List<Vector3> v = new List<Vector3>(), n = new List<Vector3>(); readonly List<Vector2> uv = new List<Vector2>(); readonly List<Color32> c = new List<Color32>(); readonly List<int> t = new List<int>();
            int Add(Vector3 p, Vector3 normal, int patch)
            {
                v.Add(p); n.Add(normal.normalized); c.Add(new Color32((byte)(patch == Dark ? 120 : 0), 0, 0, 255));
                if (P == null) uv.Add(new Vector2(.5f, .5f));
                else { float s = P[patch * 3 + 2]; uv.Add(new Vector2(P[patch * 3] + s * Mathf.Clamp((Mathf.Abs(p.x) * 2 + p.z * .6f) / .048f - 1, -1, 1), P[patch * 3 + 1] + s * Mathf.Clamp((p.y + p.z * .25f) / .048f, -1, 1))); }
                return v.Count - 1;
            }
            void Tri(int i, int j, int k) { if (Vector3.Dot(Vector3.Cross(v[j] - v[i], v[k] - v[i]), n[i] + n[j] + n[k]) < 0) { int s = j; j = k; k = s; } t.Add(i); t.Add(j); t.Add(k); }
            void Quad(int i, int j, int k, int l) { Tri(i, j, k); Tri(i, k, l); }
            Vector3 At(float degrees, float away, float z) { float r = degrees * Mathf.Deg2Rad; var p = Rim(F, r, A, B) + Out(F, r, A, B) * away; return new Vector3(p.x, p.y, z); }
            Vector3 Way(float degrees) { return Out(F, degrees * Mathf.Deg2Rad, A, B); }

            internal void Hoop()
            {
                // The section of the hoop: how far out, how far along. The eye sees a bright line 1.5 mm wide, the outside wears the paint, the inside is dark.
                float k = Mathf.Lerp(.75f, 1f, K); var o = new[] { 0f, .0006f, .0021f, .0030f, .0030f, .0021f, .0006f, 0f }; var z = new[] { -.0050f, -.0062f, -.0062f, -.0050f, .0082f, .0094f, .0094f, .0082f }; var wear = new[] { Bright, Bright, Paint, Paint, Paint, Dark, Dark, Dark };
                for (int s = 0; s < 8; s++)
                {
                    int e = (s + 1) % 8; float dz = z[e] - z[s], dn = o[e] - o[s]; int at = v.Count;
                    for (int i = 0; i <= Steps; i++)
                    {
                        float turn = i * Mathf.PI * 2 / Steps; var p = Rim(F, turn, A, B); var q = Out(F, turn, A, B); var normal = new Vector3(q.x * dz, q.y * dz, -dn);
                        Add(new Vector3(p.x + q.x * o[s] * k, p.y + q.y * o[s] * k, z[s] * k), normal, wear[s]); Add(new Vector3(p.x + q.x * o[e] * k, p.y + q.y * o[e] * k, z[e] * k), normal, wear[s]);
                    }
                    for (int i = 0; i < Steps; i++) { int j = at + i * 2; Quad(j, j + 1, j + 3, j + 2); }
                }
            }
            internal void Foot(float foot)
            {
                float top = -B - .0008f, low = -foot, k = Mathf.Lerp(.5f, 1f, K), tall = top - low, mid = tall < .022f ? Mathf.Lerp(top, low, .45f) : top - .006f, neck = tall < .022f ? .0185f : .0075f;
                if (tall < .022f) Plate(new[] { new Vector2(-.0125f * k, top), new Vector2(-neck * k, mid), new Vector2(-.0165f * k, low), new Vector2(.0165f * k, low), new Vector2(neck * k, mid), new Vector2(.0125f * k, top) }, -.012f * k, .034f * k, Dark, Paint);
                else
                {
                    // A tall one: a slim neck, so what lies under the window stays in sight, and a shoe on the gun.
                    Plate(new[] { new Vector2(-.0110f * k, top), new Vector2(-neck * k, mid), new Vector2(-neck * k, low + .008f), new Vector2(neck * k, low + .008f), new Vector2(neck * k, mid), new Vector2(.0110f * k, top) }, -.003f * k, .012f * k, Paint, Dark);
                    Plate(new[] { new Vector2(-.0105f * k, low + .0085f), new Vector2(-.0150f * k, low + .004f), new Vector2(-.0150f * k, low), new Vector2(.0150f * k, low), new Vector2(.0150f * k, low + .004f), new Vector2(.0105f * k, low + .0085f) }, -.012f * k, .026f * k, Dark, Paint); mid = low + .004f;
                }
                foreach (int side in new[] { -1, 1 }) { Horn(new[] { new Vector3(side * .015f * k, mid, .010f * k), new Vector3(side * .0225f * k, mid, .010f * k) }, .0046f * k, .0040f * k, Bright, 10); }
            }
            /// <summary>A flat piece cut from a sheet: the outline (seen by the eye), from z0 to z1.</summary>
            void Plate(Vector2[] shape, float z0, float z1, int face, int edge)
            {
                var mid = Vector2.zero; foreach (var p in shape) mid += p; mid /= shape.Length;
                foreach (bool back in new[] { true, false })
                {
                    float z = back ? z0 : z1; var normal = back ? Vector3.back : Vector3.forward; int m = Add(new Vector3(mid.x, mid.y, z), normal, face), first = v.Count;
                    foreach (var p in shape) Add(new Vector3(p.x, p.y, z), normal, face); for (int i = 0; i < shape.Length; i++) Tri(m, first + i, first + (i + 1) % shape.Length);
                }
                for (int i = 0; i < shape.Length; i++)
                {
                    var p = shape[i]; var q = shape[(i + 1) % shape.Length]; var d = q - p; var normal = new Vector3(d.y, -d.x, 0); if (Vector2.Dot(new Vector2(normal.x, normal.y), (p + q) * .5f - mid) < 0) normal = -normal;
                    int j = v.Count; Add(new Vector3(p.x, p.y, z0), normal, edge); Add(new Vector3(q.x, q.y, z0), normal, edge); Add(new Vector3(q.x, q.y, z1), normal, edge); Add(new Vector3(p.x, p.y, z1), normal, edge); Quad(j, j + 1, j + 2, j + 3);
                }
            }
            /// <summary>A round piece along a line, from one thickness to another: horns, legs, bones, vials.</summary>
            void Horn(Vector3[] line, float r0, float r1, int patch, int sides = 7, float knobs = 0)
            {
                int first = v.Count; var side = Vector3.forward;
                for (int i = 0; i < line.Length; i++)
                {
                    var along = (line[Mathf.Min(i + 1, line.Length - 1)] - line[Mathf.Max(i - 1, 0)]).normalized; var x = Vector3.Cross(along, Mathf.Abs(Vector3.Dot(along, side)) > .9f ? Vector3.up : side).normalized; var y = Vector3.Cross(x, along); float f = i / (float)(line.Length - 1), r = Mathf.Lerp(r0, r1, f) * (1 + (i % 2 == 0 ? knobs : -knobs));
                    for (int j = 0; j <= sides; j++) { float a = j * Mathf.PI * 2 / sides; var q = x * Mathf.Cos(a) + y * Mathf.Sin(a); Add(line[i] + q * r, q, patch); }
                    if (i > 0) for (int j = 0; j < sides; j++) { int k = first + (i - 1) * (sides + 1) + j; Quad(k, k + 1, k + sides + 2, k + sides + 1); }
                }
                foreach (int end in new[] { 0, line.Length - 1 })
                {
                    var o = (line[end] - line[end == 0 ? 1 : end - 1]).normalized; int m = Add(line[end] + o * (end == 0 ? r0 : r1) * .7f, o, patch), ring = v.Count;
                    for (int j = 0; j <= sides; j++) { int k = first + end * (sides + 1) + j; Add(v[k], (n[k] + o).normalized, patch); } for (int j = 0; j < sides; j++) Tri(m, ring + j, ring + j + 1);
                }
            }
            void Ball(Vector3 at, float r, int patch, float flat = 1)
            {
                const int cols = 10, rows = 6; int first = v.Count;
                for (int y = 0; y <= rows; y++) for (int x = 0; x <= cols; x++) { float a = x * Mathf.PI * 2 / cols, b = y * Mathf.PI / rows; var q = new Vector3(Mathf.Sin(b) * Mathf.Cos(a), Mathf.Cos(b), Mathf.Sin(b) * Mathf.Sin(a)); Add(at + new Vector3(q.x * r, q.y * r, q.z * r * flat), q, patch); }
                for (int y = 0; y < rows; y++) for (int x = 0; x < cols; x++) { int k = first + y * (cols + 1) + x; Quad(k, k + 1, k + cols + 2, k + cols + 1); }
            }
            static Vector3[] Curve(int steps, Func<float, Vector3> f) { var p = new Vector3[steps]; for (int i = 0; i < steps; i++) p[i] = f(i / (float)(steps - 1)); return p; }
            static Vector2 M(Vector2 p, int side) { return new Vector2(p.x * side, p.y); }
            /// <summary>A leaf standing on the rim: a foot of the given width, a tip that leans.</summary>
            void Leaf(float degrees, float width, float height, float lean, float z0, float z1, int face, int edge, float sink = .001f)
            {
                Vector2 w = Way(degrees), s = new Vector2(-w.y, w.x), o = At(degrees, -sink + .002f, 0); width *= K; height *= K; lean *= K;
                Plate(new[] { o - s * width * .5f, o - s * width * .40f + w * height * .5f + s * lean * .30f, o + w * height + s * lean, o + s * width * .40f + w * height * .5f + s * lean * .42f, o + s * width * .5f }, z0, z1, face, edge);
            }
            internal void Dress()
            {
                float k = K;
                switch (F)
                {
                    case Form.Bone: // the fingers of a dead hand hold the window
                        for (int side = -1; side <= 1; side += 2) for (int i = 0; i < 3; i++)
                            {
                                float from = -52 + i * 30, to = from + 34; int s = side; var line = new Vector3[4]; for (int j = 0; j < 4; j++) { float d = Mathf.Lerp(from, to, j / 3f), away = .0042f + .0042f * k * Mathf.Sin(j / 3f * Mathf.PI); line[j] = At(s > 0 ? d : 180 - d, away, (.008f - j * .0052f) * k); }
                                Horn(line, .0026f * k, .0019f * k, Paint, 7); for (int j = 0; j < 3; j++) Ball(line[j], .0036f * k, Paint); Horn(new[] { line[3], line[3] + (line[3] - line[2]).normalized * .007f * k }, .0021f * k, .0003f, Bright);
                            }
                        break;
                    case Form.Punk: // a mohawk and studs
                        for (int i = 0; i < 5; i++) { float d = 90 + (i - 2) * 15; bool tall = i % 2 == 0; Leaf(d, tall ? .0074f : .0092f, tall ? .0185f : .0130f, (2 - i) * -.0014f, tall ? -.0034f : -.0012f, tall ? .0040f : .0062f, tall ? Bright : Paint, Dark); }
                        for (int side = -1; side <= 1; side += 2) for (int i = 0; i < 3; i++) { float d = -22 + i * 22; d = side > 0 ? d : 180 - d; Vector3 at = At(d, .002f, .002f); Horn(new[] { at, at + Way(d) * .0068f * k }, .0032f * k, .0002f, Bright, 8); }
                        break;
                    case Form.Beast: // ears, and tufts on the cheeks
                        for (int side = -1; side <= 1; side += 2)
                        {
                            float d = side > 0 ? 52 : 128; Leaf(d, .0225f, .0215f, side * .0042f, -.0006f, .0046f, Paint, Dark); Leaf(d, .0120f, .0140f, side * .0028f, -.0016f, .0006f, Bright, Bright);
                            for (int i = 0; i < 3; i++) { float e = 12 - i * 19; Leaf(side > 0 ? e : 180 - e, .0085f, .0088f - i * .0012f, side * -.0035f, .0004f, .0044f, i == 1 ? Bright : Paint, Dark); }
                        }
                        break;
                    case Form.Sea: // tentacles curl up from the foot, a fin on top
                        for (int side = -1; side <= 1; side += 2)
                        {
                            int s = side; var line = Curve(24, f =>
                            {
                                float d = Mathf.Lerp(-64, 38, Mathf.Min(1, f / .62f)); var p = At(s > 0 ? d : 180 - d, (.0052f + .003f * f) * k, .003f * k); if (f <= .62f) return p; float g = (f - .62f) / .38f, turn = g * 4.4f, r = .0068f * (1 - g * .72f) * k;
                                Vector2 w = Way(s > 0 ? 38 : 142), u = new Vector2(-w.y, w.x) * s; var c2 = p + (Vector3)(w * .0068f * k); return c2 + (Vector3)(-w * Mathf.Cos(turn) + u * Mathf.Sin(turn)) * r;
                            });
                            Horn(line, .0046f * k, .0010f * k, Paint, 8); for (int i = 1; i < 14; i += 3) Ball(line[i] + new Vector3(0, 0, -.0038f * k * (1 - i * .038f)), .0016f * k, Bright, .6f);
                        }
                        Leaf(90, .017f, .0135f, -.0075f, .0004f, .0036f, Bright, Paint);
                        break;
                    case Form.Plague: // a lantern: a finial on the arch, a vial on either side
                        { var top = At(90, .002f, .002f); Horn(new[] { top, top + Vector3.up * .006f * k, top + Vector3.up * .018f * k }, .0034f * k, .0002f, Bright, 6); Ball(top + Vector3.up * .0058f * k, .0044f * k, Bright, .8f); }
                        for (int side = -1; side <= 1; side += 2)
                        {
                            float d = side > 0 ? 6 : 174; var at = At(d, .0058f * k + .001f, .002f); Horn(new[] { at + Vector3.down * .0085f * k, at + Vector3.up * .0065f * k }, .0036f * k, .0036f * k, Paint, 9); Horn(new[] { at + Vector3.up * .0072f * k, at + Vector3.up * .0110f * k }, .0024f * k, .0021f * k, Dark, 8); Horn(new[] { at + Vector3.down * .0118f * k, at + Vector3.down * .0092f * k }, .0040f * k, .0040f * k, Dark, 9);
                            Leaf(side > 0 ? 58 : 122, .0105f, .0125f, side * .005f, .0004f, .0044f, Bright, Dark);
                        }
                        break;
                    case Form.Gator: // eyes on top, a jaw full of teeth down the sides
                        for (int side = -1; side <= 1; side += 2)
                        {
                            var at = At(side > 0 ? 56 : 124, .0048f * k, .002f); Ball(at, .0082f * k, Paint); Ball(at + new Vector3(0, .0012f, -.0046f) * k, .0056f * k, Bright, .75f); Ball(at + new Vector3(0, .0012f, -.0082f) * k, .0021f * k, Dark, .6f);
                            for (int i = 0; i < 5; i++) { float d = 24 - i * 15; d = side > 0 ? d : 180 - d; Vector3 o = At(d, .002f, .0015f); Horn(new[] { o, o + (Vector3)(Vector2)Way(d) * (i % 2 == 0 ? .0086f : .0060f) * k }, .0030f * k, .0002f, i % 2 == 0 ? Bright : Paint, 6); }
                        }
                        for (int i = 0; i < 3; i++) Leaf(90 + (i - 1) * 11, .0062f, .0062f, 0, -.001f, .006f, Paint, Dark);
                        break;
                    case Form.Bat: // wings, and two small ears
                        for (int side = -1; side <= 1; side += 2)
                        {
                            Vector2 o = At(side > 0 ? 18 : 162, .001f, 0); var wing = new[] { new Vector2(0, .010f), new Vector2(.009f, .0205f), new Vector2(.0225f, .0215f), new Vector2(.0205f, .0095f), new Vector2(.0165f, .0110f), new Vector2(.0140f, .0010f), new Vector2(.0095f, .0035f), new Vector2(.0055f, -.0075f), new Vector2(0, -.006f) };
                            for (int i = 0; i < wing.Length; i++) wing[i] = o + M(wing[i] * k, side); Plate(wing, .0006f, .0036f, Paint, Bright); Leaf(side > 0 ? 66 : 114, .0100f, .0120f, side * .0020f, -.0008f, .0046f, Bright, Dark);
                        }
                        break;
                    case Form.Spider: // eight legs and the body on top
                        for (int side = -1; side <= 1; side += 2) for (int i = 0; i < 4; i++)
                            {
                                float d = 52 - i * 31; d = side > 0 ? d : 180 - d; Vector3 w = Way(d), o = At(d, .0012f, .002f), knee = o + w * .0115f * k + Vector3.up * .0062f * k; Horn(new[] { o, o + (knee - o) * .55f + Vector3.up * .0012f * k, knee }, .0021f * k, .0016f * k, Paint, 6); Horn(new[] { knee, knee + (w * .0052f + Vector3.down * .0085f) * k }, .0016f * k, .0004f * k, Dark, 6); Ball(knee, .0022f * k, Bright);
                            }
                        { var top = At(90, .0062f * k, .003f); Ball(top, .0076f * k, Dark, .85f); Ball(top + new Vector3(0, .0004f, -.0052f) * k, .0034f * k, Bright, .5f); }
                        break;
                    case Form.Insect: // feelers and compound eyes
                        for (int side = -1; side <= 1; side += 2)
                        {
                            int s = side; var o = At(side > 0 ? 70 : 110, .0015f, .002f); var line = Curve(8, f => o + new Vector3(s * (.0035f * f + .0125f * f * f), .0215f * f - .0055f * f * f, -.002f * f) * k); Horn(line, .0017f * k, .0011f * k, Dark, 6); Ball(line[7], .0034f * k, Bright);
                            var at = At(side > 0 ? 38 : 142, .0040f * k, .002f); Ball(at, .0084f * k, Paint, .85f); Ball(at + new Vector3(side * .0014f, .001f, -.0044f) * k, .0048f * k, Bright, .7f); Leaf(side > 0 ? -18 : 198, .0125f, .0100f, side * -.0052f, .0006f, .0032f, Paint, Dark);
                        }
                        break;
                    case Form.Sun: // flames
                        for (int i = 0; i < 11; i++) { float d = -20 + i * 22; Leaf(d, .0112f, i % 2 == 0 ? .0150f : .0095f, i % 2 == 0 ? .0030f : -.0020f, i % 2 == 0 ? -.0006f : .0010f, .0042f, i % 2 == 0 ? Paint : Bright, Dark); }
                        break;
                    case Form.Ram: // curled horns
                        for (int side = -1; side <= 1; side += 2)
                        {
                            int s = side; Vector2 o = At(side > 0 ? 58 : 122, .0010f, 0); var line = Curve(17, f => { float turn = 2.2f - f * 6.0f, r = (.0118f - .0072f * f) * k; return new Vector3(o.x + s * (Mathf.Cos(turn) * r + .0098f * k), o.y + Mathf.Sin(turn) * r - .0030f * k, (.004f - .0095f * f) * k); });
                            Horn(line, .0052f * k, .0009f * k, Paint, 8, .075f);
                        }
                        Leaf(90, .0085f, .0070f, 0, -.0010f, .0050f, Bright, Dark);
                        break;
                    default: // two plain wings protect the glass
                        for (int side = -1; side <= 1; side += 2) { Leaf(side > 0 ? 47 : 133, .0120f, .0058f, side * -.0012f, -.0020f, .0070f, Paint, Dark); Vector3 at = At(side > 0 ? 0 : 180, .0020f, .002f); Horn(new[] { at, at + new Vector3(side * .0034f, 0, 0) * k }, .0036f * k, .0032f * k, Bright, 10); }
                        break;
                }
            }
            internal Mesh Mesh(string name)
            {
                var tangents = new Vector4[v.Count]; for (int i = 0; i < tangents.Length; i++) { var x = Vector3.Cross(Mathf.Abs(n[i].y) > .9f ? Vector3.forward : Vector3.up, n[i]).normalized; tangents[i] = new Vector4(x.x, x.y, x.z, 1); }
                var mesh = new Mesh { name = name, hideFlags = HideFlags.DontSave }; mesh.SetVertices(v); mesh.SetNormals(n); mesh.SetUVs(0, uv); mesh.SetColors(c); mesh.tangents = tangents; mesh.SetTriangles(t, 0); mesh.RecalculateBounds(); return mesh;
            }
        }

        // gun|skin: middle u, middle v and half the side of the paint, the bright and the dark patch (tools/speed-weapons/sight_patches.py), then how far
        // below the middle of the sight the gun begins, in meters (sight_feet.py).
        static readonly Dictionary<string, float[]> Patches = new Dictionary<string, float[]>(StringComparer.Ordinal)
        {
            {"mk18|boneyard",new[]{0.5225f,0.8213f,0.0527f,0.7803f,0.6670f,0.0137f,0.0361f,0.6377f,0.0137f,0.0392f}},
            {"mk18|riot",new[]{0.3076f,0.6807f,0.0449f,0.7959f,0.6025f,0.0068f,0.2939f,0.8408f,0.0176f,0.0359f}},
            {"mk18|roadkill",new[]{0.2256f,0.4854f,0.0527f,0.0518f,0.9736f,0.0098f,0.6670f,0.6572f,0.0176f,0.0392f}},
            {"m1014|undertow",new[]{0.0869f,0.8467f,0.0527f,0.0635f,0.8643f,0.0176f,0.5615f,0.1514f,0.0176f,0.0398f}},
            {"m1014|cinder",new[]{0.3232f,0.2080f,0.0527f,0.1885f,0.0459f,0.0176f,0.7998f,0.0674f,0.0176f,0.0280f}},
            {"m1014|plague",new[]{0.5889f,0.4092f,0.0371f,0.6729f,0.9111f,0.0176f,0.9229f,0.9092f,0.0176f,0.0280f}},
            {"m1014|gator",new[]{0.2432f,0.6689f,0.0527f,0.4717f,0.4678f,0.0176f,0.7568f,0.3096f,0.0176f,0.0398f}},
            {"mp5|banshee",new[]{0.5205f,0.1650f,0.0527f,0.1299f,0.0205f,0.0137f,0.4619f,0.5752f,0.0176f,0.0358f}},
            {"mp5|static",new[]{0.2529f,0.9170f,0.0293f,0.2627f,0.9502f,0.0137f,0.1514f,0.2432f,0.0176f,0.0343f}},
            {"mp5|caldera",new[]{0.5674f,0.0693f,0.0527f,0.9189f,0.9502f,0.0176f,0.3818f,0.8389f,0.0176f,0.0289f}},
            {"mp5|bloodmoon",new[]{0.1045f,0.2744f,0.0527f,0.0361f,0.2139f,0.0176f,0.6592f,0.8682f,0.0176f,0.0358f}},
            {"mp9|widow",new[]{0.5186f,0.0596f,0.0215f,0.8682f,0.5186f,0.0068f,0.4756f,0.7178f,0.0176f,0.0358f}},
            {"mp9|volt",new[]{0.4092f,0.3779f,0.0527f,0.6143f,0.9775f,0.0068f,0.9365f,0.8721f,0.0176f,0.0342f}},
            {"mp9|breakwater",new[]{0.0928f,0.2295f,0.0527f,0.3447f,0.7607f,0.0068f,0.8701f,0.7236f,0.0176f,0.0342f}},
            {"mp9|hornet",new[]{0.8545f,0.2666f,0.0527f,0.8525f,0.7744f,0.0176f,0.0615f,0.9619f,0.0176f,0.0358f}},
            {"rfb|lamprey",new[]{0.5068f,0.1338f,0.0527f,0.5771f,0.3975f,0.0176f,0.0771f,0.4561f,0.0176f,0.0476f}},
            {"rfb|phantom",new[]{0.8740f,0.4600f,0.0371f,0.1084f,0.9248f,0.0176f,0.3799f,0.7705f,0.0176f,0.0445f}},
            {"rfb|mantis",new[]{0.4150f,0.1260f,0.0527f,0.7939f,0.6279f,0.0176f,0.3311f,0.5596f,0.0176f,0.0476f}},
            {"akm|vigil",new[]{0.1182f,0.1084f,0.0527f,0.1104f,0.1162f,0.0137f,0.3760f,0.8232f,0.0176f,0.0619f}},
            {"akm|emberline",new[]{0.2178f,0.4014f,0.0527f,0.9072f,0.8271f,0.0137f,0.8018f,0.6611f,0.0176f,0.0709f}},
            {"akm|plague",new[]{0.3115f,0.1104f,0.0293f,0.7881f,0.4014f,0.0068f,0.3057f,0.4307f,0.0176f,0.0704f}},
            {"akm|sunstroke",new[]{0.4346f,0.8115f,0.0527f,0.3896f,0.0264f,0.0176f,0.3330f,0.1221f,0.0176f,0.0619f}},
            {"cx4|howl",new[]{0.5928f,0.0596f,0.0449f,0.5342f,0.7002f,0.0098f,0.2725f,0.8037f,0.0176f,0.0162f}},
            {"cx4|pelagic",new[]{0.6982f,0.3467f,0.0527f,0.5068f,0.8779f,0.0176f,0.9600f,0.0811f,0.0176f,0.0496f}},
            {"cx4|alleycat",new[]{0.7666f,0.9307f,0.0527f,0.0361f,0.7354f,0.0176f,0.5010f,0.7119f,0.0176f,0.0162f}},
            {"fal|wicker",new[]{0.0615f,0.3076f,0.0527f,0.9033f,0.5459f,0.0137f,0.9033f,0.7354f,0.0176f,0.0727f}},
            {"fal|meridian",new[]{0.1123f,0.4463f,0.0371f,0.2920f,0.4639f,0.0176f,0.1514f,0.7393f,0.0176f,0.0628f}},
            {"fal|blackram",new[]{0.2412f,0.3721f,0.0527f,0.8311f,0.9268f,0.0176f,0.5752f,0.7139f,0.0176f,0.0727f}},
            {"s85|marshlight",new[]{0.6826f,0.3760f,0.0527f,0.4424f,0.5049f,0.0068f,0.5850f,0.0986f,0.0176f,0.0619f}},
            {"s85|luthier",new[]{0.3564f,0.7217f,0.0449f,0.7393f,0.0518f,0.0176f,0.7881f,0.9541f,0.0176f,0.0480f}},
            {"s85|mothership",new[]{0.7686f,0.9248f,0.0527f,0.4092f,0.5889f,0.0176f,0.6357f,0.6748f,0.0176f,0.0619f}},
            {"magnum|gallows",new[]{0.6904f,0.1572f,0.0527f,0.6865f,0.4580f,0.0176f,0.1592f,0.3271f,0.0176f,0.0252f}},
            {"magnum|vesper",new[]{0.6826f,0.3232f,0.0527f,0.1357f,0.5322f,0.0098f,0.4678f,0.3896f,0.0137f,0.0253f}},
            {"magnum|plague",new[]{0.7568f,0.1455f,0.0371f,0.3369f,0.8877f,0.0176f,0.6201f,0.5439f,0.0176f,0.0252f}},
            {"magnum|snakeoil",new[]{0.4150f,0.8701f,0.0527f,0.1963f,0.5479f,0.0137f,0.0928f,0.0303f,0.0176f,0.0252f}},
        };
    }

    public static partial class R26WeaponSkins
    {
        // A sight is a part of its gun like any other: the registry gives it the skin, the builder tint, the lacquer and the dimming on the ground,
        // and finds the copies other players and dropped guns carry.
        sealed class SightArt { public string Art, Profile; public Func<string, Mesh> Build; public Matrix4x4 Pose; }
        static readonly Dictionary<string, SightArt> sights = new Dictionary<string, SightArt>(StringComparer.Ordinal);
        internal static void RegisterSight(string profile, Matrix4x4 pose, MeshFilter filter, MeshRenderer renderer, Func<string, Mesh> build)
        {
            string art = "sight-" + profile; if (sights.Count == 0) Changed += DressSights;
            sights[art] = new SightArt { Art = art, Profile = profile, Build = build, Pose = pose }; ArtProfile[art] = profile; DressSight(sights[art]); Register(art, 0, filter, renderer);
        }
        static bool DressSight(SightArt sight)
        {
            bool made = false;
            foreach (var preset in Presets)
            {
                if (preset.Mode != 3 || preset.Profile != sight.Profile || skinMeshes.ContainsKey(preset.Id + "|" + sight.Art + "#0")) continue;
                var mesh = sight.Build(preset.Id); if (mesh == null) continue; skinMeshes[preset.Id + "|" + sight.Art + "#0"] = mesh; skinKeys[mesh] = sight.Art + "#0"; made = true;
            }
            return made;
        }
        static void DressSights()
        {
            foreach (var sight in sights.Values)
                if (DressSight(sight)) { List<Entry> parts; if (byProfile.TryGetValue(sight.Profile, out parts)) foreach (var entry in parts.ToArray()) if (entry.Key == sight.Art + "#0") Apply(entry); }
        }
        /// <summary>For the menu pictures: where this gun's sight sits in the gun's own frame.</summary>
        internal static bool SightOf(string profile, out string art, out Matrix4x4 pose) { SightArt s; bool has = sights.TryGetValue("sight-" + profile, out s); art = has ? s.Art : null; pose = has ? s.Pose : Matrix4x4.identity; return has; }
    }
}
#endif
