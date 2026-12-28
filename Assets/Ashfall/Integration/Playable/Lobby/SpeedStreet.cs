#if UNITY_6000_0_OR_NEWER
using System.Collections;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using UnityEngine;
using UnityEngine.Rendering;

namespace Ashfall.Integration.Playable.Lobby
{
    /// <summary>
    /// The home street (0.3.0): an alley behind the venue, all of it printed (tools/speed-ui/v030/street.py). The print shop at the end is a
    /// face with the menu wall in its mouth; it blinks, it looks where you look, and the paper it prints comes out over the cobbles. The gigs you
    /// have cleared are pasted up on the left wall and the tracks you have finished on the right. Unlit quads: about 40 draw calls, no shadows.
    /// Local space of the lobby: you stand at (0, 0, -3.8) and look along +z.
    /// </summary>
    public sealed class SpeedStreet : MonoBehaviour
    {
        public const float Side = 8f, Front = 6.5f, Back = -6.75f;
        const float WallPx = 154.6f, FaceScale = 1.3f, FacePx = 126.4f / FaceScale, SheetSeconds = 5f, SheetLength = 6f;
        static readonly string[] Prints = { "left", "right", "back", "face", "eye", "lid", "floor", "tongue", "near", "far", "moon", "stack", "bales" };
        static readonly Color Black = new Color(.075f, .068f, .075f), Pink = new Color(1f, .18f, .576f), Gold = new Color(1f, .76f, .12f), Paper = new Color(.82f, .78f, .70f);

        readonly Dictionary<string, Texture2D> prints = new Dictionary<string, Texture2D>();
        readonly Dictionary<string, GameObject> pasted = new Dictionary<string, GameObject>();
        readonly List<Object> owned = new List<Object>();
        readonly Transform[] pupils = new Transform[2];
        readonly Vector3[] eyes = new Vector3[2];
        Material lids, web, skyPrint; Transform head; Shader printing; Coroutine pasting;
        float nextStep, nextBlink, blinkAt = -9f, nextGlance; Vector2 glance;

        public string Failure { get; private set; }
        public bool Built { get; private set; }
        public Material Sky { get { return skyPrint; } }

        public IEnumerator Build(Transform eye)
        {
            head = eye;
            foreach (string id in Prints)
            {
                var ask = Resources.LoadAsync<Texture2D>("SpeedStreet/" + id); yield return ask;
                var t = ask.asset as Texture2D; if (t == null) { Failure = "street print missing: " + id; yield break; }
                t.wrapMode = id == "floor" || id == "tongue" || id == "near" || id == "far" ? TextureWrapMode.Repeat : TextureWrapMode.Clamp; prints[id] = t;
            }
            printing = Resources.Load<Shader>("SpeedStreetPrint"); Shader ground = Resources.Load<Shader>("SpeedStreetGround"), night = Resources.Load<Shader>("SpeedStreetSky"), scraps = Resources.Load<Shader>("SpeedStreetScraps");
            if (printing == null || ground == null || night == null || scraps == null) { Failure = "street shader missing"; yield break; }
            skyPrint = Own(new Material(night) { name = "Street sky" });

            // ground
            float length = Front - Back, middle = (Front + Back) / 2f; var cobbles = Own(new Material(ground) { name = "Street cobbles" }); cobbles.mainTexture = prints["floor"];
            Quad("Cobbles", new Vector3(0, 0, middle), Vector3.right, Vector3.forward, Side * 2f, length, cobbles);
            web = Print("tongue", false); float from = -1.6f, reach = Front - from; Quad("Printed web", new Vector3(0, .014f, (Front + from) / 2f), Vector3.right, Vector3.forward, 3f, reach, web, new Rect(0, 0, 1, reach / SheetLength));

            // walls; the art stands on the ground, so half its height up
            float wall = 1024 / WallPx; Material left = Print("left", true), right = Print("right", true);
            Quad("Left wall", new Vector3(-Side, wall / 2f, middle), Vector3.forward, Vector3.up, length, wall, left);
            Quad("Right wall", new Vector3(Side, wall / 2f, middle), Vector3.back, Vector3.up, length, wall, right);
            float behind = Side * 2f * 845f / 2048f; Quad("Venue loading door", new Vector3(0, behind / 2f, Back), Vector3.left, Vector3.up, Side * 2f, behind, Print("back", true));
            float wide = 2048 / FacePx, tall = 1390 / FacePx; Quad("Print shop", new Vector3(0, tall / 2f, Front), Vector3.right, Vector3.up, wide, tall, Print("face", true));

            // its eyes: a pupil that looks around under a blind that drops
            lids = Print("lid", true); lids.SetFloat("_Drop", 0f); var pupil = Print("eye", true); float round = 312 / FacePx;
            for (int i = 0; i < 2; i++)
            {
                eyes[i] = new Vector3((i * 2 - 1) * 292 / FacePx, (1390 - 640) / FacePx, Front - .04f);
                pupils[i] = Quad("Pupil", eyes[i], Vector3.right, Vector3.up, round * .56f, round * .56f, pupil).transform;
                Quad("Blind", eyes[i] + Vector3.back * .04f, Vector3.right, Vector3.up, round * 1.02f, round * 1.02f, lids);
            }

            // beyond the walls
            Ring("Near towers", 40f, Print("near", true), 7f); Ring("Far towers", 54f, Print("far", true), 96f);
            var moonAt = Quaternion.Euler(-35f, -44f, 0) * Vector3.forward * 56f; var toMoon = moonAt.normalized; var across = Vector3.Cross(Vector3.up, toMoon).normalized;
            Quad("Moon", moonAt + Vector3.up * 1.7f, across, Vector3.Cross(toMoon, across), 15.5f, 15.5f, Print("moon", true));

            // cutouts that stand in the yard, a little turned toward you
            var turn = Quaternion.Euler(0, -38f, 0); Quad("Amp stack", new Vector3(-6.2f, 1.62f, 4.7f), turn * Vector3.right, Vector3.up, 2.7f, 3.24f, Print("stack", true));
            turn = Quaternion.Euler(0, 38f, 0); Quad("Paper bales", new Vector3(6.2f, 1.68f, 4.7f), turn * Vector3.right, Vector3.up, 2.8f, 3.36f, Print("bales", true));

            Solids(); Scraps(scraps); Built = true;
        }

        // ---------- building ----------
        T Own<T>(T item) where T : Object { owned.Add(item); return item; }
        Material Print(string id, bool cut) { return Print(prints[id], cut, "Street " + id); }
        Material Print(Texture art, bool cut, string label)
        {
            var m = Own(new Material(printing) { name = label }); m.mainTexture = art; m.SetFloat("_Cut", cut ? 1 : 0);
            m.renderQueue = cut ? (int)RenderQueue.AlphaTest : (int)RenderQueue.Geometry; return m;
        }

        GameObject Quad(string label, Vector3 at, Vector3 right, Vector3 up, float width, float height, Material material, Rect? uv = null)
        {
            Rect r = uv ?? new Rect(0, 0, 1, 1); var mesh = Own(new Mesh { name = label }); right *= width / 2f; up *= height / 2f;
            mesh.vertices = new[] { -right - up, -right + up, right + up, right - up }; mesh.uv = new[] { new Vector2(r.xMin, r.yMin), new Vector2(r.xMin, r.yMax), new Vector2(r.xMax, r.yMax), new Vector2(r.xMax, r.yMin) };
            mesh.colors32 = new[] { Full, Full, Full, Full }; mesh.triangles = new[] { 0, 1, 2, 0, 2, 3 }; mesh.RecalculateBounds(); return Node(label, at, mesh, material);
        }
        static readonly Color32 Full = new Color32(255, 255, 255, 255);

        GameObject Node(string label, Vector3 at, Mesh mesh, Material material)
        {
            var go = new GameObject(label); go.transform.SetParent(transform, false); go.transform.localPosition = at; go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>(); r.sharedMaterial = material; r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; r.lightProbeUsage = LightProbeUsage.Off; r.reflectionProbeUsage = ReflectionProbeUsage.Off; return go;
        }

        /// <summary>A strip of skyline all the way round: the print covers half a turn and is used twice.</summary>
        void Ring(string label, float radius, Material material, float turn)
        {
            const int n = 48; var v = new List<Vector3>(); var uv = new List<Vector2>(); var c = new List<Color32>(); var t = new List<int>(); float high = Mathf.PI * radius / 4f;
            for (int i = 0; i <= n; i++)
            {
                float a = (i * 360f / n + turn) * Mathf.Deg2Rad; var p = new Vector3(Mathf.Sin(a) * radius, -high * .02f, Mathf.Cos(a) * radius);
                v.Add(p); v.Add(p + Vector3.up * high); uv.Add(new Vector2(i * 2f / n, 0)); uv.Add(new Vector2(i * 2f / n, 1)); c.Add(Full); c.Add(Full);
                if (i < n) { int k = i * 2; t.AddRange(new[] { k, k + 1, k + 3, k, k + 3, k + 2 }); }
            }
            var mesh = Own(new Mesh { name = label }); mesh.SetVertices(v); mesh.SetUVs(0, uv); mesh.SetColors(c); mesh.SetTriangles(t, 0); mesh.RecalculateBounds(); Node(label, new Vector3(0, 0, -3.8f), mesh, material);
        }

        // plain painted solids in one mesh: the drum your outfit stands on, and two strings of bulbs from the walls to the horns
        readonly List<Vector3> sv = new List<Vector3>(); readonly List<Color32> sc = new List<Color32>(); readonly List<int> st = new List<int>();
        void Face(Vector3 a, Vector3 b, Vector3 c, Vector3 d, Color color)
        { int k = sv.Count; sv.Add(a); sv.Add(b); sv.Add(c); sv.Add(d); for (int i = 0; i < 4; i++) sc.Add(color); st.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 }); }
        /// <summary>Left of the menu wall, as far round as the mirror on the right (0.5.1): seen from the start place, also sitting down, and nothing hangs in front of it. It stood behind the wall before.</summary>
        internal static readonly Vector3 Drum = new Vector3(-2.2f, 0, -1.35f);
        void Solids()
        {
            const int n = 32; var at = Drum; const float r = .85f, top = .31f;
            for (int i = 0; i < n; i++)
            {
                float a = i * Mathf.PI * 2f / n, b = (i + 1) * Mathf.PI * 2f / n; Vector3 p = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)), q = new Vector3(Mathf.Sin(b), 0, Mathf.Cos(b));
                void Band(float y0, float y1, float w, Color color) { Face(at + p * w + Vector3.up * y0, at + p * w + Vector3.up * y1, at + q * w + Vector3.up * y1, at + q * w + Vector3.up * y0, color); }
                void Flat(float w0, float w1, float y, Color color) { Face(at + p * w0 + Vector3.up * y, at + p * w1 + Vector3.up * y, at + q * w1 + Vector3.up * y, at + q * w0 + Vector3.up * y, color); }
                Band(0, .045f, r + .02f, Black); Band(.045f, .265f, r, i % 4 == 0 ? Paper : Pink); Band(.265f, top, r + .02f, Black); Flat(r - .05f, r + .02f, top, Black); Flat(r - .09f, r - .05f, top - .002f, Gold); Flat(0, r - .09f, top - .002f, i % 2 == 0 ? Paper : Paper * .93f);
            }
            for (int m = -1; m <= 1; m += 2)
            {
                Vector3 a = new Vector3(m * (Side - .05f), 4.95f, -2.4f), b = new Vector3(m * 4.45f, 13.2f, Front - .1f); const int bits = 26; Vector3 last = a;
                for (int i = 1; i <= bits; i++)
                {
                    float t = i / (float)bits; var p = Vector3.Lerp(a, b, t) + Vector3.down * (4f * 1.7f * t * (1 - t)); Vector3 along = (p - last).normalized, side = Vector3.Cross(along, Vector3.up).normalized * .014f, up = Vector3.Cross(side, along).normalized * .014f;
                    Face(last - side, p - side, p + side, last + side, Black); Face(last - up, p - up, p + up, last + up, Black);
                    if (i % 2 == 1) { Bulb(p + Vector3.down * .15f, .095f, i % 6 == 1 ? Pink : i % 6 == 3 ? Gold : Paper); Bulb(p + Vector3.down * .05f, .045f, Black); }
                    last = p;
                }
            }
            var mesh = Own(new Mesh { name = "Street solids" }); mesh.SetVertices(sv); mesh.SetColors(sc); mesh.SetTriangles(st, 0); mesh.RecalculateBounds(); Node("Drum and bulbs", Vector3.zero, mesh, Print(Texture2D.whiteTexture, false, "Street solid"));
        }
        void Bulb(Vector3 p, float r, Color color)
        {
            for (int i = 0; i < 6; i++)
            {
                float a = i * Mathf.PI / 3f, b = (i + 1) * Mathf.PI / 3f; Vector3 q0 = p + new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)) * r, q1 = p + new Vector3(Mathf.Sin(b), 0, Mathf.Cos(b)) * r, d = p + Vector3.down * r * 1.25f, u = p + Vector3.up * r;
                Face(q0, q1, d, d, i % 2 == 0 ? color : color * .86f); Face(q0, u, u, q1, color);
            }
        }

        void Scraps(Shader shader)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); var dice = new System.Random(30);
            for (int i = 0; i < 90; i++)
            {
                Vector3 p; do p = new Vector3((float)(dice.NextDouble() * 15 - 7.5), (float)dice.NextDouble() * 8f, (float)(dice.NextDouble() * 12.4 - 6.3)); while (new Vector2(p.x, p.z + 3.8f).magnitude < 1.1f); // never in your face
                int k = v.Count; for (int c = 0; c < 4; c++) { v.Add(p); uv.Add(new Vector2(c == 0 || c == 3 ? -1 : 1, c < 2 ? -1 : 1)); } t.AddRange(new[] { k, k + 1, k + 2, k, k + 2, k + 3 });
            }
            var mesh = Own(new Mesh { name = "Paper scraps" }); mesh.SetVertices(v); mesh.SetUVs(0, uv); mesh.SetTriangles(t, 0); mesh.bounds = new Bounds(new Vector3(0, 4, 0), new Vector3(17, 9, 14)); Node("Paper scraps", Vector3.zero, mesh, Own(new Material(shader) { name = "Paper scraps" }));
        }

        // ---------- what you have done so far ----------
        /// <summary>Pastes up a poster for every gig cleared and every track finished since the last look, one per frame.</summary>
        public void PostUp() { if (!Built || !isActiveAndEnabled) return; if (pasting != null) StopCoroutine(pasting); pasting = StartCoroutine(Paste()); }
        /// <summary>Every poster there is, for pictures of the finished street.</summary>
        public void PasteAll() { everything = true; var steps = Paste(); while (steps.MoveNext()) { } everything = false; }
        bool everything;
        IEnumerator Paste()
        {
            var profile = ProgressionRuntime.Service == null ? null : ProgressionRuntime.Service.Profile; if (profile == null && !everything) yield break;
            for (int i = 0; i < SpeedGigs.All.Length; i++)
            {
                var gig = SpeedGigs.All[i]; if (pasted.ContainsKey(gig.Id) || !everything && !profile.GigDone(gig.Id)) continue;
                int column = i % 6, row = i / 6; Poster(gig.Id, gig.Boss != null ? WarpArt.Art("bosses", gig.Boss) : WarpArt.Art("gigs", gig.Id), true, 590 + column * 278 + row * 34, 636 + row * 206 + (column % 2) * 14, i); yield return null;
            }
            for (int i = 0; i < SkyjackCourses.All.Length; i++)
            {
                var course = SkyjackCourses.All[i]; if (pasted.ContainsKey("track:" + course.Id) || !everything && !profile.RaceFinished(course.Id)) continue;
                int side = i < 4 ? 0 : 1, k = side == 0 ? i : i - 4; float x = side == 0 ? 176 + (k % 2) * 270 : k >= 5 ? 1281 : k == 4 ? 1690 : 1500 + (k % 2) * 282; // RECORD 4: small ones, one under the other, between the skull and the rest
                Poster("track:" + course.Id, WarpArt.Art("tracks", course.Id), false, x, k >= 5 ? 604 + (k - 5) * 134 : 610 + k / 2 * (side == 0 ? 200 : 168), i + 20, k >= 5 ? 1.2f : 1.72f); yield return null;
            }
            pasting = null;
        }
        void Poster(string key, Texture2D art, bool leftWall, float px, float py, int seed, float width = 1.72f)
        {
            if (art == null) return; var dice = new System.Random(seed * 7919 + 13); float tilt = (float)(dice.NextDouble() * 8 - 4) * Mathf.Deg2Rad;
            Vector3 along = leftWall ? Vector3.forward : Vector3.back, inward = leftWall ? Vector3.right : Vector3.left; var at = new Vector3(leftWall ? -Side : Side, (1024 - py) / WallPx, leftWall ? Back + px / WallPx : Front - px / WallPx);
            pasted[key] = Quad("Poster " + key, at + inward * (.02f + .004f * (seed % 5)), along * Mathf.Cos(tilt) + Vector3.up * Mathf.Sin(tilt), Vector3.up * Mathf.Cos(tilt) - along * Mathf.Sin(tilt), width, width * art.height / art.width, Print(art, false, "Poster " + key));
        }

        // ---------- life, in stop motion ----------
        void Update()
        {
            if (!Built) return; float now = Time.unscaledTime;
            float t = Mathf.Repeat(now, SheetSeconds), slide = Mathf.SmoothStep(0, 1, Mathf.Clamp01(t / .9f)); web.SetFloat("_Scroll", Mathf.Repeat((Mathf.Floor(now / SheetSeconds) + slide) * .5f, 1f)); // one sheet at a time comes off the press
            if (now < nextStep) return; nextStep = now + 1f / 12f;
            if (now > nextBlink) { blinkAt = now; nextBlink = now + Random.Range(2.6f, 7.5f); }
            float b = now - blinkAt; lids.SetFloat("_Drop", b < .09f ? .5f : b < .2f ? 1.01f : b < .3f ? .45f : 0f);
            // it looks where you look; now and then it glances at the moon
            if (now > nextGlance) { nextGlance = now + Random.Range(5f, 12f); glance = Random.value < .3f ? new Vector2(-.8f, .6f) : Vector2.zero; }
            Vector2 look = glance; if (look == Vector2.zero && head != null) { var f = transform.InverseTransformDirection(head.forward); look = Vector2.ClampMagnitude(new Vector2(f.x * 1.5f, f.y * 1.5f), 1f); }
            float travel = 312 / FacePx * .19f; for (int i = 0; i < 2; i++) pupils[i].localPosition = Vector3.Lerp(pupils[i].localPosition, eyes[i] + new Vector3(look.x, look.y, 0) * travel, .55f);
        }

        void OnDestroy() { foreach (var item in owned) if (item != null) Destroy(item); owned.Clear(); }
    }
}
#endif
