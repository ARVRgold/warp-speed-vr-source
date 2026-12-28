#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    /// <summary>
    /// 0.5.3: the sign that floats where the bullet lands. Every gun has a small one of its own, made of things one finds in a band room (picks, sticks, plugs, grooves, sound waves).
    /// Thin, open in the middle with one dot, and never as wide as the old red cross; the pieces still move apart when the gun jumps, so one sees when to wait.
    /// Units are the old ones: 1147 to a radian of view.
    /// </summary>
    internal sealed class V053Marks
    {
        // Lines of a piece, "x,y" with y away from the middle; "~" first: "degrees,y", bent round the middle. '|' lifts the pen.
        static readonly Dictionary<string, string> Pieces = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            { "pick", "0,0 4.6,6.4 4.6,9 2.6,11 -2.6,11 -4.6,9 -4.6,6.4 0,0" },
            { "stick", "0,3.6 0,15|0,0 1.7,1.8 0,3.6 -1.7,1.8 0,0" },
            { "wave", "~-30,0 -20,0 -10,0 0,0 10,0 20,0 30,0|~-20,5 -10,5 0,5 10,5 20,5" },
            { "groove", "~-27,0 -18,0 -9,0 0,0 9,0 18,0 27,0" },
            { "bolt", "-1.5,0 2.2,6.5 -2.2,7.5 1.5,14" },
            { "bars", "-4.6,0 -4.6,5|0,0 0,11|4.6,0 4.6,7.5" },
            { "jack", "0,0 0,5|-3.4,5 3.4,5|-2.2,8 2.2,8|0,5 0,13" },
            { "diamond", "0,0 3.4,4.6 0,9.2 -3.4,4.6 0,0" },
            { "dart", "-4.6,5.6 0,0 4.6,5.6" },
            { "darts", "-4.6,5.6 0,0 4.6,5.6|-4.6,10.6 0,5 4.6,10.6" },
            { "horn", "~-46,7 -39,2.4 -28,0 -14,0 0,0 14,0 28,0 39,2.4 46,7" },
            { "fret", "~-15,0 0,0 15,0|~-11,4.4 0,4.4 11,4.4|~-7,8.8 0,8.8 7,8.8" },
            { "reel", "0,0 2.9,1.2 4.1,4.1 2.9,7 0,8.2 -2.9,7 -4.1,4.1 -2.9,1.2 0,0" },
            { "staple", "-5.4,5 -5.4,0 5.4,0 5.4,5" },
            { "stitch", "-3,0 3,6|3,0 -3,6" },
            { "tooth", "-3.4,6 0,0 3.4,6 -3.4,6" },
            { "flame", "0,0 3.4,4.4 1.2,7.4 1.4,12.6 -3.2,6.4 -3,3.4 0,0" },
            { "tick", "0,0 0,10" },
        };
        // gun: piece, how many, where the first one is (degrees, 90 is up), color.
        static readonly string[] Guns =
        {
            "px4 diamond 2 0 cyan", "1911 pick 2 0 cream", "tec9 bolt 2 90 lime", "magnum horn 2 0 cream", "hand50 darts 2 0 orange", "uzis bars 2 0 lime", "matadors groove 2 0 orange",
            "mp5 stitch 4 45 cream", "mp9 jack 4 0 cyan", "ump wave 2 0 orange", "p90 fret 2 0 mint", "drum45 reel 2 0 pink", "vec bolt 3 90 cyan",
            "cx4 pick 3 -90 lime", "mk18 jack 3 -90 cream", "akm stick 3 -90 cream", "rfb darts 2 90 lime", "fal diamond 4 0 mint", "hyper2 wave 3 90 cyan", "lever dart 4 45 cream", "scorch flame 3 90 orange",
            "mg338 fret 4 45 orange", "m60 staple 4 45 lime", "dt11 groove 2 90 mint", "m1014 groove 4 45 cyan", "pump12 tooth 6 90 cream", "drum12 groove 3 90 pink",
            "awp tick 4 0 mint", "spr tick 3 -90 cyan", "s85 diamond 3 -90 pink", "amr50 tick 4 45 orange", "xbow dart 3 90 lime", "gl40 reel 3 90 orange", "smaw flame 4 45 orange",
        };
        static readonly Dictionary<string, Color> Inks = new Dictionary<string, Color>(StringComparer.Ordinal)
        {
            { "cream", new Color(1f, .95f, .80f) }, { "cyan", new Color(.36f, .95f, 1f) }, { "lime", new Color(.74f, 1f, .22f) }, { "pink", new Color(1f, .50f, .78f) }, { "orange", new Color(1f, .62f, .16f) }, { "mint", new Color(.56f, 1f, .76f) },
        };
        struct Line { public bool Bent; public Vector2[] At; }
        sealed class Look { public Line[] Lines; public int Many; public float First; public Color Ink; }
        static readonly Dictionary<string, Look> looks = new Dictionary<string, Look>(StringComparer.Ordinal);
        const float Unit = 1f / (1147.17f * .04f), Stroke = 2.3f, Edge = 4.8f, Dot = 1.7f, Tight = .62f; internal const float Least = 13f;

        readonly Mesh[] meshes = new Mesh[2]; readonly List<Vector3> v = new List<Vector3>(256); readonly List<int> t = new List<int>(512); Look shown; float wide = -1f;
        internal Mesh Dark { get { return meshes[0]; } } internal Mesh Bright { get { return meshes[1]; } }
        internal V053Marks() { for (int i = 0; i < 2; i++) { meshes[i] = new Mesh { name = "Own mark " + (i == 0 ? "edge" : "ink") }; meshes[i].MarkDynamic(); } }

        /// <summary>Draws the sign of this gun for a spread this wide; the color it wants.</summary>
        internal Color Show(string gun, float width)
        {
            var look = Of(gun); width = Mathf.Round(width * 2f) * .5f; if (look != shown || width != wide) { shown = look; wide = width; float r = Mathf.Max(Least, width * .5f * Tight); Build(meshes[0], look, r, Edge, Dot + 1.3f); Build(meshes[1], look, r, Stroke, Dot); } return look.Ink;
        }
        internal static bool Has(string gun) { foreach (var g in Guns) if (g.StartsWith(gun + " ", StringComparison.Ordinal)) return true; return false; }
        internal static IEnumerable<string> All { get { foreach (var g in Guns) yield return g.Substring(0, g.IndexOf(' ')); } }

        static Look Of(string gun)
        {
            Look look; if (gun == null) gun = ""; if (looks.TryGetValue(gun, out look)) return look; string line = "? dart 4 0 cream"; foreach (var g in Guns) if (gun.Length > 0 && g.StartsWith(gun + " ", StringComparison.Ordinal)) line = g;
            var word = line.Split(' '); var parts = Pieces[word[1]].Split('|'); look = new Look { Lines = new Line[parts.Length], Many = int.Parse(word[2], CultureInfo.InvariantCulture), First = Number(word[3]), Ink = Inks[word[4]] };
            for (int i = 0; i < parts.Length; i++) { bool bent = parts[i][0] == '~'; var dots = (bent ? parts[i].Substring(1) : parts[i]).Split(' '); var at = new Vector2[dots.Length]; for (int k = 0; k < dots.Length; k++) { int cut = dots[k].IndexOf(','); at[k] = new Vector2(Number(dots[k].Substring(0, cut)), Number(dots[k].Substring(cut + 1))); } look.Lines[i] = new Line { Bent = bent, At = at }; }
            looks[gun] = look; return look;
        }
        static float Number(string s) { return float.Parse(s, NumberStyles.Float, CultureInfo.InvariantCulture); }

        void Build(Mesh mesh, Look look, float r, float stroke, float dot)
        {
            v.Clear(); t.Clear(); for (int n = 0; n < look.Many; n++)
            {
                float turn = (look.First + n * 360f / look.Many) * Mathf.Deg2Rad; Vector2 way = new Vector2(Mathf.Cos(turn), Mathf.Sin(turn)), side = new Vector2(way.y, -way.x);
                foreach (var line in look.Lines) for (int i = 0; i + 1 < line.At.Length; i++) Piece(Put(line.At[i], line.Bent, r, turn, way, side), Put(line.At[i + 1], line.Bent, r, turn, way, side), stroke * .5f);
            }
            int c = v.Count; v.Add(Vector3.zero); for (int i = 0; i < 8; i++) { float a = i * Mathf.PI * .25f; v.Add(new Vector3(Mathf.Cos(a), Mathf.Sin(a), 0f) * (dot * Unit)); t.Add(c); t.Add(c + 1 + (i + 1) % 8); t.Add(c + 1 + i); }
            mesh.Clear(true); mesh.SetVertices(v); mesh.SetTriangles(t, 0, false); mesh.bounds = new Bounds(Vector3.zero, Vector3.one * 12f);
        }
        static Vector2 Put(Vector2 p, bool bent, float r, float turn, Vector2 way, Vector2 side) { if (!bent) return way * (r + p.y) + side * p.x; float a = turn + p.x * Mathf.Deg2Rad; return new Vector2(Mathf.Cos(a), Mathf.Sin(a)) * (r + p.y); }
        void Piece(Vector2 a, Vector2 b, float half)
        {
            var along = (b - a).normalized * half; var over = new Vector2(-along.y, along.x); a -= along * .7f; b += along * .7f; int n = v.Count; v.Add((a - over) * Unit); v.Add((a + over) * Unit); v.Add((b + over) * Unit); v.Add((b - over) * Unit); t.Add(n); t.Add(n + 1); t.Add(n + 2); t.Add(n); t.Add(n + 2); t.Add(n + 3);
        }
    }
}
#endif
