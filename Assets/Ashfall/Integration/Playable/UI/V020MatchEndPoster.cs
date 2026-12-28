#if UNITY_6000_0_OR_NEWER
using TMPro;
using UnityEngine;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 PLAN step 8 (DESIGN §12 "End of match", mockup 09), first pass: the results panel is a torn paper gig poster in toner ink
    /// instead of a navy quad, with a gold ticket stub beside it (YOUR NIGHT: kills, deaths, score, place) and confetti in the seven
    /// tracer colours. Its timing, series pages and kill list are unchanged. PLAY AGAIN / CHANGE MAP / HOME, the fuse pause and
    /// the lazy heading follow are in V020MatchEndActions.cs.
    /// Paper and stub draw over the world like the old panel (no depth test), just under its text (queues 4108-4109 &lt; 4111).
    /// </summary>
    public sealed partial class R26MatchEndCelebration
    {
        public const float PosterWidth = 1.25f, PosterHeight = .88f, StubWidth = .44f, StubHeight = .62f, StubGap = .06f;
        static readonly string OwnRowHex = ColorUtility.ToHtmlStringRGB(ZineTheme.Pink);
        Material posterPaper;
        /// <summary>The ticket stub's root (null when no panel is shown): evidence and tests read it.</summary>
        public Transform Stub { get; private set; }

        /// <summary>Old R25 inks on the navy panel become toner on paper; the hot accent becomes the zine pink.</summary>
        static Color PosterInk(Color r25)
        {
            Color hot; ColorUtility.TryParseHtmlString("#" + R25Theme.EmberHot, out hot);
            if (Mathf.Abs(r25.r - hot.r) + Mathf.Abs(r25.g - hot.g) + Mathf.Abs(r25.b - hot.b) < .02f) return ZineTheme.Pink;
            Color dim; ColorUtility.TryParseHtmlString("#" + R25Theme.TextDim, out dim);
            bool isDim = Mathf.Abs(r25.r - dim.r) + Mathf.Abs(r25.g - dim.g) + Mathf.Abs(r25.b - dim.b) < .02f;
            var toner = ZineTheme.Toner;
            return isDim ? Color.Lerp(toner, ZineTheme.Shadow, .55f) : toner;
        }

        /// <summary>The poster (in place of the old navy backing quad); the panel shifts left so poster + stub stay centred.</summary>
        void PosterBacking()
        {
            if (posterPaper == null) { posterPaper = new Material(ZineMaterials.HudTape) { name = "Results poster paper", renderQueue = 4109 }; }
            panel.transform.position -= panel.transform.TransformVector(new Vector3((StubWidth + StubGap) * .5f, 0, 0));
            var sheet = TornMesh.Sheet(panel.transform, "Results poster", new Vector2(PosterWidth, PosterHeight), 901, ZineEdge.Torn, ZineTheme.PaperShown, posterPaper, .012f, PaperOrder);
            sheet.gameObject.layer = 5;
            foreach (Transform t in panel.transform) t.gameObject.layer = 5;
            var tape = TornMesh.Attach(panel.transform, "Results poster tape", TornMesh.Get(new Vector2(.22f, .05f), 902, ZineEdge.Tape, ZineTheme.MaskTapeShown), posterPaper, -.002f, PaperOrder + 1);
            tape.gameObject.layer = 5; tape.transform.localPosition = new Vector3(0, PosterHeight * .5f, -.002f); tape.transform.localRotation = Quaternion.Euler(0, 0, -3f);
        }

        /// <summary>The ticket stub right of the poster: your numbers for this match, in toner on gold.</summary>
        void BuildStub(Networking.R26MatchEndRow row, bool levels, bool teams)
        {
            if (panel == null || row == null) return;
            var root = new GameObject("Results ticket stub").transform; root.gameObject.layer = 5;
            root.SetParent(panel.transform, false);
            root.localPosition = new Vector3(PosterWidth * .5f + StubGap + StubWidth * .5f, .06f, -.004f);
            root.localRotation = Quaternion.Euler(0, 0, -2.5f);
            Stub = root;
            var paper = TornMesh.Sheet(root, "Ticket stub", new Vector2(StubWidth, StubHeight), 903, ZineEdge.Torn, ZineTheme.Gold, posterPaper, .01f, PaperOrder + 2);
            paper.gameObject.layer = 5;
            foreach (Transform t in root) t.gameObject.layer = 5;
            float left = -StubWidth * .5f + .035f, right = StubWidth * .5f - .035f, y = StubHeight * .5f - .07f;
            StubText(root, "YOUR NIGHT", left, y, .052f, TextAlignmentOptions.Left); y -= .05f;
            StubText(root, "ADMIT ONE", left, y, .027f, TextAlignmentOptions.Left); y -= .04f;
            // Perforation: a dashed toner line across the stub (opaque ink, no alpha-0 parts).
            for (float x = left; x < right - .01f; x += .03f)
            {
                var dash = TornMesh.Attach(root, "Stub perforation", TornMesh.Get(new Vector2(.016f, .004f), 904, ZineEdge.Clean, ZineTheme.Toner), posterPaper, -.003f, PaperOrder + 3);
                dash.gameObject.layer = 5; dash.transform.localPosition = new Vector3(x + .008f, y, -.003f);
            }
            y -= .065f;
            if (this.root.ActualMatchRules != null && this.root.ActualMatchRules.Bootleg && Speed.SpeedBootleg.LastCarried >= 0) StubRow(root, "TAPE", Speed.SpeedBootleg.LastCarried.ToString(), left, right, ref y);
            StubRow(root, "KILLS", row.Kills.ToString(), left, right, ref y);
            StubRow(root, "DEATHS", row.Deaths.ToString(), left, right, ref y);
            if (levels) StubRow(root, teams ? "TEAM SCORE" : "SCORE", (teams ? row.TeamScore : row.Score).ToString(), left, right, ref y);
            if (!teams && row.Rank > 0) StubRow(root, "PLACE", Networking.R26MatchEndResults.Placement(row.Rank).ToUpperInvariant(), left, right, ref y);
            StubWorth(root, y - .012f);
        }

        void StubRow(Transform root, string label, string value, float left, float right, ref float y)
        {
            StubText(root, label, left, y, .038f, TextAlignmentOptions.Left);
            StubText(root, value, right, y, .058f, TextAlignmentOptions.Right);
            y -= .085f;
        }

        void StubText(Transform root, string value, float x, float y, float height, TextAlignmentOptions align)
        {
            Words(root, value, new Vector2(x, y), height * .74f, height > .04f ? ZineFont.Anton : ZineFont.BarlowBold, ZineTheme.Toner, StubWidth - .07f, align);
        }

        void ClearPoster()
        {
            Stub = null;
            if (posterPaper != null) Destroy(posterPaper);
            posterPaper = null;
        }
    }
}
#endif
