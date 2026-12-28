#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE: a race circuit through giant instruments over a sunset sea. Baked vertex colours, one material.
    // Only the launch strip is solid; instrument geometry is carved out of the flight corridor at build time.
    internal sealed partial class SkyjackWorld
    {
        internal const int Ink = 0x142138, Hull = 0x344863, White = 0xfff6db, Orange = 0xff632e, Blue = 0x0ffbff,
            Gold = 0xffc229, Red = 0xff2244, Teal = 0x137b8f, Ivory = 0xfff3dc, Ebony = 0x16161c, Chrome = 0xd8dde6,
            Brass = 0xe2b343, BrassDark = 0xb8862a, Ferrule = 0xf6dc8a, Rosewood = 0x4a2a22, Maple = 0xe8b878;
        static readonly Vector3 X = Vector3.right, Y = Vector3.up, Z = Vector3.forward, O = Vector3.zero;
        static Vector3 V(float x, float y, float z) => new Vector3(x, y, z);
        internal const float Sea = -66f;

        readonly Transform root; Transform sky, pad, burst;
        readonly Material mat;
        readonly List<Mesh> meshes = new List<Mesh>();
        readonly SkyjackMesh B;
        readonly SkyjackMusic music;
        readonly Transform[] gates;
        float flash = 1, clock;

        internal struct GoldRing { public Vector3 Centre, Normal; public float Radius, S; public bool HiHat; public Transform Shape; }
        internal readonly List<GoldRing> Golds = new List<GoldRing>();

        internal readonly SkyjackCourse Course;
        readonly SkyjackTrackData data;                       // null = SOUNDHOLE, built below in code
        readonly World.R23PlayableMap scene;                  // the loaded course folder: scenery, light, sky, moving meshes
        internal float Floor => data != null ? data.floorY : Sea;
        Vector3 kickForward = Vector3.forward;

        public SkyjackWorld(Transform parent, SkyjackMusic music) : this(parent, music, SkyjackCourses.Soundhole, null) { }

        internal SkyjackWorld(Transform parent, SkyjackMusic music, SkyjackCourse course, World.R23PlayableMap scene)
        {
            root = parent;
            this.music = music;
            Course = course; data = course.Data; this.scene = scene;
            T.Load(course);
            gates = new Transform[T.GateS.Length];
            StepSeconds = 60f / course.Bpm / 2;
            mat = new Material(Resources.Load<Shader>("Skyjack"));
            B = new SkyjackMesh(root, mat, meshes);
            if (data != null) { DataBuild(); return; }
            B.Box(O, Vector3.one * 1220, White, 0, 0);
            sky = B.Bake("Apricot sky", O);
            B.Quad(V(-1400, Sea, -1200), V(1600, Sea, -1200), V(1600, Sea, 2200), V(-1400, Sea, 2200), 0x098fa8, 1, 90);
            B.Bake("Tidal flats", O);
            foreach (int wood in new[] { 0x45251c, 0x522d22, 0x3d2018, 0x4e2a20, 0x42231a, 0x7c4322, 0xa86434, 0x9c5a2d, 0x8d4f26, 0x422218, 0x7e4220, 0x8f4e25, 0x7d401e, 0x8e4b25, 0xd49b5c, 0xd6a462, 0xe4bb7c, Maple, Rosewood }) B.Printed[wood] = SkyjackMesh.GrainZ;
            Arena();
            Guitar();
            Drums();
            Horn();
            Keyboard();
            Piano();
            Organ();
            Harp();
            kickForward = T.Forward(KickS);
            if (course.Reversed) TurnRound();
            HazardsBuild(); Stuck("Hazard faces", O);
            for (int i = 0; i < gates.Length; i++) Gate(i);
            GuideBuild();
            pad = Runway();
            Glints();
            burst = Sparks();
            Carved = B.Carved;
        }

        // SOUNDHOLE REVERSED: the instruments stand where they stood; the line, rings and gold are flown the other way.
        void TurnRound()
        {
            T.Reverse();
            for (int i = 0; i < Golds.Count; i++)
            {
                var g = Golds[i];
                g.S = T.Length - g.S; g.Normal = -g.Normal; g.Shape.localRotation = Quaternion.LookRotation(g.Normal, Y);
                Golds[i] = g;
            }
        }

        Transform Sparks()
        {
            for (int i = 0; i < 32; i++)
            {
                // Paper: slivers that point away from the middle and a few stars between them. The whole ring of them grows up to 26 times.
                float a = i * 137.5f; Vector3 at = Quaternion.AngleAxis(a, Z) * Y * (.6f + .13f * (i % 4)) + Z * (i % 5 - 2) * .18f;
                Quaternion q = Quaternion.AngleAxis(a, Z) * Quaternion.Euler(i % 7 * 11 - 33, i % 5 * 14 - 28, 0); int color = i % 3 == 0 ? White : i % 4 == 1 ? Hot : Gold;
                if (i % 4 == 0) { var star = new Vector2[8]; for (int k = 0; k < 8; k++) { float b = k * Mathf.PI / 4, r = k % 2 == 0 ? .046f : .015f; star[k] = new Vector2(Mathf.Sin(-b) * r, Mathf.Cos(b) * r); } B.Paper(at, q, star, color, true, .0035f, .0035f); }
                else B.Paper(at, q, new[] { new Vector2(0, -.075f), new Vector2(.0085f, .02f), new Vector2(0, .085f), new Vector2(-.0085f, .02f) }, color, false, .002f, .002f);
            }
            var t = B.Bake("Wake sparks", O);
            t.gameObject.SetActive(false);
            return t;
        }

        internal int Carved { get; private set; }

        // ---------------------------------------------------------------- launch strip
        // Every race starts on the tongue of the thing that prints the posters: a black deck between two rows of teeth, and its open mouth
        // to fly out of. Its paper says which button opens your wings.
        const int Toner = 0x171416, Paper = 0xe9e2cf, Hot = 0xff2e93, Moon = 0xffcc2e, Violet = 0x6a2ad6;
        Transform Runway()
        {
            B.Carve = 0;
            B.Box(V(0, -1, 1), V(14, 2, 20), Violet);
            B.Box(V(0, -.115f, 1), V(12, .24f, 20), Toner);
            for (int i = 0; i < 12; i++) for (int j = 0; j < 2; j++) if ((i + j) % 2 == 0) B.Quad(V(-6 + i, .012f, -7.6f + j), V(-5 + i, .012f, -7.6f + j), V(-5 + i, .012f, -6.6f + j), V(-6 + i, .012f, -6.6f + j), Paper);
            // The tongue: a pink strip that gets wider toward the mouth, with gold arrows running down it.
            B.Quad(V(-1.7f, .012f, -4.6f), V(1.7f, .012f, -4.6f), V(3.6f, .012f, 11), V(-3.6f, .012f, 11), Hot);
            for (int s = -1; s <= 1; s += 2)
            {
                for (int j = 0; j < 5; j++)
                {
                    float z = -2.2f + j * 2.7f, w = 1.35f + j * .32f;
                    B.Quad(V(0, .026f, z), V(s * w, .026f, z - 1.2f), V(s * w, .026f, z - .1f), V(0, .026f, z + 1.1f), j % 2 == 0 ? Moon : Toner);
                }
                B.Box(V(6.5f * s, .2f, 1), V(1f, .42f, 20), Hot);
                for (int j = 0; j < 12; j++) Tooth(V(6.45f * s, .4f, -8 + j * 1.62f), .72f, .95f + .3f * ((j * 5) % 3), 1);
                // Amp stacks either side of the strip.
                for (int k = 0; k < 2; k++)
                {
                    Vector3 c = V(s * 9.5f, .9f + k * 1.85f, -4);
                    B.Box(c, V(3.1f, 1.8f, 1.6f), k == 0 ? Toner : 0x2a2030);
                    for (int w = -1; w <= 1; w += 2)
                    {
                        Vector3 cone = c + V(w * .74f, 0, -.81f);
                        B.Disc(cone, Quaternion.identity, 0, .68f, Paper, 20); B.Disc(cone + Z * -.012f, Quaternion.identity, 0, .6f, Toner, 20); B.Disc(cone + Z * -.024f, Quaternion.identity, .3f, .4f, k == 0 ? Hot : Moon, 18); B.Disc(cone + Z * -.024f, Quaternion.identity, 0, .17f, Paper, 12);
                    }
                }
                Tooth(V(9.0f * s, 3.7f, -4), .5f, 1.1f, 1, Hot); Tooth(V(9.6f * s, 3.7f, -4), .5f, 1.5f, 1, Moon); Tooth(V(10.2f * s, 3.7f, -4), .5f, 1.1f, 1, Hot);
            }
            Mouth();
            var t = B.Bake("Catapult", O);
            var box = t.gameObject.AddComponent<BoxCollider>();
            box.center = V(0, -1, 1); box.size = V(14, 2, 20);
            Sign(t, "WINGS", "THEY OPEN BY THEMSELVES", 6.72f, .42f, 0); Sign(t, "JET", SpeedControlsConfig.JetpackTriggerLabel(), 5.72f, .34f, 1);
            return t;
        }

        // The head around the way out: outline, face, eyes, lip, teeth above and below, spikes on top.
        void Mouth()
        {
            for (int k = 0; k < 9; k++) { float a = (k - 4) * 14f; Vector3 foot = V(Mathf.Sin(a * Mathf.Deg2Rad) * 6.2f, 6.4f + Mathf.Cos(a * Mathf.Deg2Rad) * 4.2f, 9.1f); B.Tri(foot + Quaternion.AngleAxis(-a, Z) * V(-.75f, -.5f, 0), foot + Quaternion.AngleAxis(-a, Z) * V(0, 2.3f + .7f * Mathf.Cos(a * 2 * Mathf.Deg2Rad), 0), foot + Quaternion.AngleAxis(-a, Z) * V(.75f, -.5f, 0), k % 2 == 0 ? Hot : Moon); }
            Head(.2f, Paper, 9.06f); Head(0, Toner, 9f); Head(.2f, Violet, 9.12f);
            for (int s = -1; s <= 1; s += 2)
            {
                Vector3 e = V(3.05f * s, 8.75f, 8.96f);
                B.Disc(e, Quaternion.identity, 0, 1.28f, Paper, 28); B.Disc(e + Z * -.02f, Quaternion.identity, 0, 1.12f, Moon, 28); B.Disc(e + V(-.16f * s, -.18f, -.04f), Quaternion.identity, 0, .62f, Hot, 22); B.Disc(e + V(-.2f * s, -.22f, -.06f), Quaternion.identity, 0, .36f, Toner, 18); B.Disc(e + V(-.36f, .02f, -.08f), Quaternion.identity, 0, .12f, Paper, 10);
                B.Box(e + V(0, 1.02f, -.12f), V(3f, .46f, .1f), Hot, -13f * s);
                B.Box(V(s * 5.75f, 2.4f, 9), V(1.5f, 4.9f, .5f), Toner); B.Box(V(s * 4.98f, 2.4f, 8.98f), V(.16f, 4.9f, .5f), Hot);
                Tooth(V(s * 4.3f, 0, 9), 1f, 1.35f, 1); Tooth(V(s * 3.35f, 0, 9), .8f, .85f, 1);
            }
            B.Tri(V(-.32f, 7.55f, 8.95f), V(0, 8.5f, 8.95f), V(.32f, 7.55f, 8.95f), Paper);
            B.Box(V(0, 4.86f, 8.94f), V(10.4f, .42f, .5f), Hot);
            for (int k = 0; k < 9; k++) Tooth(V((k - 4) * 1.12f, 4.68f, 8.96f), .98f, k % 2 == 0 ? 1.15f : .8f, -1);
        }
        void Head(float grow, int color, float z)
        {
            const int n = 16;
            for (int i = 0; i < n; i++)
            {
                float a = -1 + 2f * i / n, b = -1 + 2f * (i + 1) / n, w = 6.5f + grow; float ta = Crown(a) + grow, tb = Crown(b) + grow;
                B.Quad(V(a * w, 4.65f - grow, z), V(b * w, 4.65f - grow, z), V(b * w, tb, z), V(a * w, ta, z), color);
            }
        }
        static float Crown(float x) { return 7.1f + 3.6f * Mathf.Sqrt(Mathf.Max(0, 1 - Mathf.Pow(Mathf.Abs(x), 2.6f))); }

        // A tooth standing on (or, up = -1, hanging from) a point: four flat sides, the ones away from the light a little darker.
        void Tooth(Vector3 at, float width, float height, int up, int color = Paper)
        {
            Vector3 tip = at + Y * height * up; float h = width * .5f; Vector3 a = at + V(-h, 0, -h), b = at + V(h, 0, -h), c = at + V(h, 0, h), d = at + V(-h, 0, h);
            B.Tri(a, tip, b, color, .96f); B.Tri(b, tip, c, color, .8f); B.Tri(c, tip, d, color, .66f); B.Tri(d, tip, a, color, .88f);
        }

        // Which button does it, on a strip of paper taped across the forehead: the word, and the button in a black patch.
        static void Sign(Transform parent, string word, string button, float y, float cap, int row)
        {
            float wide = row == 0 ? 8.2f : 7.0f; var g = new GameObject("Flight controls").transform; g.SetParent(parent, false); g.localPosition = V(0, y, 8.62f); g.localRotation = Quaternion.Euler(0, 0, row == 0 ? -1.2f : 1f);
            TornMesh.Sheet(g, "Paper", new Vector2(wide, cap * 2.05f), 311 + row, ZineEdge.Torn, row == 0 ? ZineTheme.Gold : ZineTheme.PaperShown, ZineMaterials.World, .05f);
            float left = wide * .34f; var patch = TornMesh.Sheet(g, "Patch", new Vector2(wide - left - .35f, cap * 1.62f), 321 + row, ZineEdge.Tape, ZineTheme.Toner, ZineMaterials.World, 0f); patch.transform.localPosition = V(left * .5f + .02f, 0, -.03f);
            Label(g, word, cap, -wide * .5f + left * .5f + .1f, left - .1f, ZineTheme.Toner, -.05f); Label(g, button, cap * .84f, left * .5f + .02f, wide - left - .7f, ZineTheme.PaperShown, -.07f);
        }
        static void Label(Transform parent, string text, float cap, float x, float width, Color colour, float z)
        {
            var t = ZineText.Create(parent, "Text", text, ZineFont.Anton, 1f, 9f, colour, width, TMPro.TextAlignmentOptions.Center, false, cap * 2.6f); t.overflowMode = TMPro.TextOverflowModes.Overflow;
            t.fontSize = cap / (.1f * ZineFonts.CapRatio(t.font)); float w = t.GetPreferredValues(text).x; if (w > width) t.fontSize *= width / w; t.transform.localPosition = V(x, 0, z);
        }

        internal void PlacePad(Vector3 at, Vector3 goal)
        {
            pad.gameObject.SetActive(true);
            pad.localPosition = at;
            pad.localRotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(goal - at, Y));
        }
        internal void HidePad() { if (pad.gameObject.activeSelf) pad.gameObject.SetActive(false); }
        internal bool PastArrows(Vector3 eye) => pad.InverseTransformPoint(root.position + eye).z >= 3;
        internal bool OffPad(Vector3 eye)
        {
            Vector3 local = pad.InverseTransformPoint(root.position + eye);
            return local.y < -2 || local.z < -11 || Mathf.Abs(local.x) > 9;
        }

        // ---------------------------------------------------------------- gates
        void Gate(int i)
        {
            float s = T.GateS[i], r = T.GateRadius(s);
            B.Carve = 0;
            if (DataGate(i, s, r)) return;
            GateShape(i, r);
            var t = B.Bake("Gate " + (i + 1), T.At(s));
            t.localRotation = T.Frame(s);
            gates[i] = t;
        }

        internal void ShowGates(int next)
        {
            int n = gates.Length;
            for (int i = 0; i < n; i++)
            {
                int ahead = (i - next + n) % n;
                bool show = ahead <= 1 || ahead <= 3 && RunsOn(next, i);
                if (gates[i].gameObject.activeSelf != show) gates[i].gameObject.SetActive(show);
            }
            Guide(next);
        }

        void GoldAt(float s, Vector3 centre, bool hiHat)
        {
            B.Carve = 0;
            var t = DataGold(centre);
            if (t == null) { GoldShape(hiHat); t = B.Bake("Gold ring", centre); }
            Vector3 n = T.Forward(s);
            t.localRotation = Quaternion.LookRotation(n, Y);
            Golds.Add(new GoldRing { Centre = centre, Normal = n, Radius = 7.2f, S = s, HiHat = hiHat, Shape = t });
        }

        // Editor photo tool: the ring's paper, frozen at one size.
        internal void PreviewSparks(Vector3 at, float size) { burst.localPosition = at; burst.localScale = Vector3.one * size; burst.gameObject.SetActive(true); }
        internal void Pass(int gate)
        {
            Flash(T.At(T.GateS[gate]));
        }
        internal void Flash(Vector3 at)
        {
            flash = 0; burst.localPosition = at; burst.gameObject.SetActive(true);
        }

        public void Dispose()
        {
            foreach (var m in meshes) Object.Destroy(m);
            PrintsDispose();
            Object.Destroy(mat);
        }
    }
}
#endif
