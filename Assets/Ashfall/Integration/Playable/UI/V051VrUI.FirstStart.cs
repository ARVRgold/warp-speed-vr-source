#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>0.5.1, the first start: level 0 hangs in the middle of the wall, big and lit, with an arrow and one tab that starts it. Everything else
    /// is there and works, but stands in the shade until somebody points at it. Over as soon as level 0 is beaten or waved away once.</summary>
    public sealed partial class R23VrUI
    {
        /// <summary>After the first flight: the wall, and ROADIE says where to begin. Whoever has played before simply comes home.</summary>
        public void FirstWall()
        {
            WallHome(); if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); if (PitCareer.Newcomer) SpeedVoice.Say("roadie_level0", SpeedVoice.Call);
        }

        void BuildFirstPoster(Vector3 top, Vector2 size)
        {
            var p = Poster("Pit poster", top, size, ZineTheme.PaperShown, 611); var f = PitCareer.Floor(0); var point = PitCareer.Point(0); var profile = ProgressionRuntime.Service.Profile;
            var glow = TornMesh.Attach(p, "Level 0 glow", TornMesh.Get(size + new Vector2(.13f, .13f), 617, ZineEdge.Torn, Color.white), V051Shade.Material(ZineTheme.Gold), .0165f, -5); glow.gameObject.AddComponent<V051Pulse>().Glow(glow);
            float pad = W(1.2f), inner = size.x - pad * 2f, y = pad, tabH = W(5.0f), chipH = W(3.3f), low = size.y - pad;
            PosterFit(p, size, new[] { "LEVEL 0" }, ZineFont.Anton, 2.2f, ZineTheme.Pink, pad, y, inner * .36f); PosterFit(p, size, new[] { "ABOUT 20 MINUTES" }, ZineFont.BarlowBold, 1.4f, ZineTheme.Toner, pad + inner * .4f, y + W(.7f), inner * .6f, TextAlignmentOptions.TopRight); y += Adv(2.2f) - W(.2f);
            PosterFit(p, size, new[] { "LEARN TO PLAY" }, ZineFont.Anton, 3.9f, ZineTheme.Toner, pad, y, inner); y += W(4.7f);
            float art = low - chipH - W(.7f) - tabH - W(1.5f) - y; ArtStrip(p, size, PitArt.Floor(0), pad, y, new Vector2(inner, art), f.Title, 612); NameScrap(p, size, point != null ? new[] { "YOU ARE AT " + point.Room.ToUpperInvariant(), "AT " + point.Room.ToUpperInvariant() } : new[] { "LEARN EVERYTHING, STEP BY STEP", "LEARN EVERYTHING" }, size.x * .5f, y + art - W(.6f), inner * .96f, 613, -1.4f, ZineFont.Anton, 1.7f);
            PosterTarget(p, size, "Pit", 0, 0, new Vector2(size.x, low - chipH - tabH - W(1.1f)), 614, delegate { PitShow(0); ShowWall(WallView.Pit); });
            var go = Track(ZineTearTab.Create(p, point != null ? "CONTINUE LEVEL 0" : "START LEVEL 0", new Vector2(inner, tabH), ZineZone.Wall, false, 615)); go.name = "Tear tab GO DOWN"; go.First = true; go.SetInteractable(true); go.Activated += delegate { GoDown(0, point != null ? point.Level : profile.PitLevel, false); }; if (InRoomUi) go.SetInteractable(false, "Start it from the room's flyer"); Place(go, size, pad, low - chipH - W(.7f) - tabH, go.Size);
            var later = Track(ZineChip.Create(p, "I KNOW HOW TO PLAY", new Vector2(inner * .72f, chipH), ZineZone.Wall, 616)); later.name = "Chip LEARN LATER"; FitCaption(later, 1.5f, 1.1f); later.Activated += delegate { PitCareer.LearnLater(); Build(); }; Place(later, size, pad + inner * .14f, low - chipH, later.Size);
        }

        const float FirstPit = .79f; // the wall of a first start
        /// <summary>The rest of the wall in the shade, and over level 0 a big START HERE with an arrow that nods at it.</summary>
        void StepBack()
        {
            Transform pit = null; foreach (Transform child in homeWall)
            {
                if (child.name == "Pit poster") { pit = child; continue; } if (!child.name.EndsWith("poster", System.StringComparison.Ordinal) && child.name != "Tour banner") continue;
                bool banner = child.name == "Tour banner"; float wide = banner ? WallWidth : child.name == "Records poster" ? .46f : child.name == "Friends poster" ? .50f : WallWidth - FirstPit - .46f - .50f - WallGap * 3f; const float touch = WallGap * .5f, rim = .024f; // sheets that touch, and cover the backing at the ends of the wall
                float l = child.name == "Records poster" ? rim : banner ? .006f : touch, r = child.name == "Circuit poster" ? rim : banner ? .006f : touch, t = banner ? .004f : touch, b = banner ? touch : rim; V051Shade.Over(child, new Vector2(wide + l + r, (banner ? BannerHeight : PosterHeight) + t + b), new Vector2((r - l) * .5f, (t - b) * .5f), 618);
            }
            if (pit == null) return; var sign = Child(homeWall, "Start here"); sign.localPosition = pit.localPosition + new Vector3(0, PosterHeight * .5f + BannerHeight * .62f, -.03f); var box = new Vector2(.72f, W(5.6f));
            TornMesh.Sheet(sign, "Start paper", box, 619, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gold), ZineMaterials.World, .002f); PosterText(sign, box, "START HERE", ZineFont.Anton, 3.6f, ZineTheme.Toner, 0, (box.y - W(3.6f)) * .5f - W(.2f), box.x, TextAlignmentOptions.Top); sign.localRotation = Quaternion.Euler(0, 0, 1.6f);
            for (int side = -1; side <= 1; side += 2) { var arrow = TornMesh.Attach(homeWall, "Start arrow", V051Shade.Arrow(W(3.6f), W(5.4f)), ZineMaterials.World, -.034f, 3); var at = pit.localPosition + new Vector3(side * .418f, PosterHeight * .5f + BannerHeight * .42f, -.034f); arrow.transform.localPosition = at; arrow.gameObject.AddComponent<V051Pulse>().Nod(at, W(.9f)); }
        }
    }

    /// <summary>A dark sheet of glass over a poster; it clears while a laser is on something there. Never in the way of a tap.</summary>
    sealed class V051Shade : MonoBehaviour
    {
        static Material blend; static readonly Dictionary<int, Mesh> arrows = new Dictionary<int, Mesh>(); static readonly int Tint = Shader.PropertyToID("_Color");
        Renderer glass; ZineControl[] on; float shade = Full; MaterialPropertyBlock block; const float Full = .55f;

        /// <summary>See-through paper of one color.</summary>
        internal static Material Material(Color color)
        {
            if (blend == null) { blend = new Material(ZineMaterials.World) { name = "Zine glass", renderQueue = 3000 }; blend.SetFloat("_ZWrite", 0f); blend.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha); blend.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha); }
            return blend;
        }
        internal static void Over(Transform poster, Vector2 size, Vector2 shift, int seed)
        {
            var s = poster.gameObject.AddComponent<V051Shade>(); s.on = poster.GetComponentsInChildren<ZineControl>(true); s.glass = TornMesh.Attach(poster, "Shade", TornMesh.Get(size, seed, ZineEdge.Clean, Color.white), Material(Color.black), -.022f, 4); s.glass.transform.localPosition = new Vector3(shift.x, shift.y, -.022f); s.Show();
        }
        void Show() { if (block == null) block = new MaterialPropertyBlock(); block.SetColor(Tint, new Color(.03f, .025f, .035f, shade)); glass.SetPropertyBlock(block); glass.enabled = shade > .01f; }
        void LateUpdate()
        {
            bool looked = false; foreach (var c in on) if (c != null && (c.State == ZineState.Hover || c.State == ZineState.Pressed)) { looked = true; break; } float want = looked ? 0f : Full; if (Mathf.Approximately(want, shade)) return; shade = Mathf.MoveTowards(shade, want, Time.unscaledDeltaTime * (looked ? 5f : 1.6f)); Show();
        }

        /// <summary>An arrow cut from pink paper with a dark rim, pointing down; its tip is the origin.</summary>
        internal static Mesh Arrow(float wide, float tall)
        {
            int key = Mathf.RoundToInt(wide * 1000f) * 4096 + Mathf.RoundToInt(tall * 1000f); Mesh m; if (arrows.TryGetValue(key, out m) && m != null) return m; var v = new List<Vector3>(); var c = new List<Color>(); var t = new List<int>(); float h = wide * .5f, s = wide * .21f, neck = tall * .44f;
            for (int k = 0; k < 2; k++)
            {
                float g = k == 0 ? wide * .07f : 0f; int b = v.Count; var ink = k == 0 ? ZineTheme.Toner : ZineTheme.Pink; float z = k * -.0003f; // tip, right wing, right neck, right top, left top, left neck, left wing
                v.AddRange(new[] { new Vector3(0, -g * 1.7f, z), new Vector3(h + g * 1.5f, neck + g, z), new Vector3(s + g, neck * .93f + g * 2f, z), new Vector3(s * .86f + g, tall + g, z), new Vector3(-s * 1.1f - g, tall * .97f + g, z), new Vector3(-s - g, neck * .95f + g * 2f, z), new Vector3(-h - g * 1.5f, neck * 1.04f + g, z) }); for (int i = 0; i < 7; i++) c.Add(ink);
                t.AddRange(new[] { b, b + 6, b + 5, b, b + 5, b + 2, b, b + 2, b + 1, b + 5, b + 4, b + 3, b + 5, b + 3, b + 2 });
            }
            m = new Mesh { name = "Zine arrow" }; m.SetVertices(v); m.SetColors(c); m.SetUVs(0, new List<Vector2>(new Vector2[v.Count])); m.SetTriangles(t, 0); m.RecalculateBounds(); arrows[key] = m; return m;
        }
    }

    /// <summary>The slow beat of the first start: a glow that breathes, an arrow that nods. Still when motion is reduced.</summary>
    sealed class V051Pulse : MonoBehaviour
    {
        static readonly int Tint = Shader.PropertyToID("_Color"); Renderer glow; MaterialPropertyBlock block; Vector3 rest; float reach; const float Beat = 1.15f;
        internal void Glow(Renderer r) { glow = r; block = new MaterialPropertyBlock(); LateUpdate(); }
        internal void Nod(Vector3 at, float how) { rest = at; reach = how; LateUpdate(); }
        void LateUpdate()
        {
            float beat = ZineFeedback.ReduceMotion ? .7f : .5f - .5f * Mathf.Cos(Time.unscaledTime * Mathf.PI * 2f / Beat);
            if (glow != null) { var c = ZineTheme.Gold; c.a = Mathf.Lerp(.45f, 1f, beat); block.SetColor(Tint, c); glow.SetPropertyBlock(block); transform.localScale = Vector3.one * Mathf.Lerp(.985f, 1.02f, beat); }
            else transform.localPosition = rest + Vector3.up * reach * beat;
        }
    }
}
#endif
