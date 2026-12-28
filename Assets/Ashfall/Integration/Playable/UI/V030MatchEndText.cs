#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.3.0: the words on the results poster are set in the zine faces, and a gig or an ALL-NIGHTER prints its own middle: three
    /// stars with what they were for, or the riffs you played, slapped on one by one.
    /// Layers: a renderer's sorting order beats its render queue, so everything on the poster has one here (paper below words
    /// below buttons below confetti). Before this the words lay under the paper.
    /// </summary>
    public sealed partial class R26MatchEndCelebration
    {
        const int PaperOrder = 41, WordOrder = 46, ButtonLift = 50, ConfettiOrder = 70;
        const float WordRoom = PosterWidth - .09f;

        /// <summary>One line of words, centered at y. height is the old em height; the capitals are .74 of it.</summary>
        TextMeshPro Label(string value, float y, float height, Color color)
        {
            bool big = height >= .07f; return Words(panel.transform, value, new Vector2(0f, y), height * (big ? .82f : .74f), big ? ZineFont.Anton : ZineFont.BarlowSemiBold, PosterInk(color), WordRoom, TextAlignmentOptions.Center);
        }

        /// <summary>at: the middle, left or right edge of the line (by the alignment). cap: height of the capitals in meters. Too long: the whole line gets smaller.</summary>
        static TextMeshPro Words(Transform parent, string value, Vector2 at, float cap, ZineFont font, Color ink, float room, TextAlignmentOptions align, int order = WordOrder)
        {
            const float D = PosterDistance; var t = ZineText.Create(parent, "Result text", value, font, cap / ZineTheme.Deg(1f, D), D, ink, 4f, align, false, 0f, true); t.gameObject.layer = 5; t.overflowMode = TextOverflowModes.Overflow;
            float side = align == TextAlignmentOptions.Left ? 0f : align == TextAlignmentOptions.Right ? 1f : .5f; t.rectTransform.pivot = new Vector2(side, .5f); t.transform.localPosition = new Vector3(at.x, at.y, -.008f); t.renderer.sortingOrder = order; Fit(t, room); return t;
        }
        static void Fit(TextMeshPro t, float room) { t.transform.localScale = Vector3.one; float w = string.IsNullOrEmpty(t.text) ? 0f : t.GetPreferredValues(t.text).x; if (w > room) t.transform.localScale = Vector3.one * (room / w); }

        /// <summary>A block of rows that hangs from the point it is placed at.</summary>
        TextMeshPro Rows(float x, float y, float pitch, bool right)
        {
            var t = Words(panel.transform, "", new Vector2(x, y), pitch * .70f, ZineFont.BarlowSemiBold, PosterInk(Hex(R25Theme.Text)), 9f, right ? TextAlignmentOptions.TopRight : TextAlignmentOptions.TopLeft);
            t.rectTransform.pivot = new Vector2(right ? 1f : 0f, 1f); t.rectTransform.sizeDelta = new Vector2(2f, 1f); t.richText = true; Pitch(t, pitch); return t;
        }
        /// <summary>Sets the distance from line to line in meters.</summary>
        static void Pitch(TextMeshPro t, float pitch) { var face = t.font.faceInfo; float em = t.fontSize * .1f; t.lineSpacing = (pitch / em - face.lineHeight / Mathf.Max(1f, face.pointSize) * Mathf.Max(.0001f, face.scale)) * 100f; }

        /// <summary>The middle of the poster for a gig or a night; false: it has nothing of its own to show.</summary>
        bool BuildShow(SpeedShow show)
        {
            if (show == null) return false; var stars = show.ResultStars;
            if (stars != null)
            {
                for (int i = 0; i < stars.Length; i++)
                {
                    float y = .185f - i * .098f; var s = stars[i]; var star = TornMesh.Attach(panel.transform, "Result star", ZineStars.Shape(.088f, s.Won, i), actionPaperOr(), -.006f, WordOrder); star.gameObject.layer = 5; star.transform.localPosition = new Vector3(-.50f, y, -.006f); star.transform.localRotation = Quaternion.Euler(0f, 0f, i * 53 % 17 - 8);
                    Words(panel.transform, s.For, new Vector2(-.43f, y), .036f, ZineFont.BarlowBold, s.Won ? ZineTheme.Toner : Color.Lerp(ZineTheme.Toner, ZineTheme.Shadow, .55f), s.New ? .70f : .94f, TextAlignmentOptions.Left);
                    if (s.New) { var tag = Tag("NEW", new Vector2(.46f, y), ZineTheme.Pink, ZineTheme.PaperShown, 320 + i); ZineSlap.On(tag, .55f + i * .28f, null); }
                    if (s.Won) ZineSlap.On(star.transform, .45f + i * .28f, "tally_rim");
                }
                return true;
            }
            var prints = show.ResultPrints; if (prints == null || prints.Count == 0) return false; int n = Mathf.Min(prints.Count, 12); float size = n <= 6 ? .165f : .135f, step = size * 1.10f; int rows = n <= 6 ? 1 : 2, perRow = rows == 1 ? n : (n + 1) / 2;
            for (int i = 0; i < n; i++)
            {
                if (prints[i] == null) continue; int row = i / perRow, inRow = row == 0 ? perRow : n - perRow; float x = (i % perRow - (inRow - 1) * .5f) * step, y = rows == 1 ? .085f : .125f - row * step;
                var card = new GameObject("Result print").transform; card.gameObject.layer = 5; card.SetParent(panel.transform, false); card.localPosition = new Vector3(x, y, -.006f); card.localRotation = Quaternion.Euler(0f, 0f, i * 37 % 9 - 4);
                var edge = TornMesh.Attach(card, "Edge", TornMesh.Get(new Vector2(size, size), 330 + i, ZineEdge.Torn, ZineTheme.Toner), posterPaper, 0f, WordOrder); edge.gameObject.layer = 5;
                var m = new Material(ZineMaterials.Photo(prints[i], 0f)) { renderQueue = 4111 }; if (m.HasProperty("_ZTest")) m.SetFloat("_ZTest", 8f); pictures.Add(m); var art = TornMesh.Attach(card, "Art", TornMesh.Get(new Vector2(size * .90f, size * .90f), 0, ZineEdge.Clean, Color.white), m, -.001f, WordOrder + 1); art.gameObject.layer = 5; ZineSlap.On(card, .35f + i * .11f, i < 6 ? "tape_slap" : null);
            }
            return true;
        }
        readonly System.Collections.Generic.List<Material> pictures = new System.Collections.Generic.List<Material>();
        Material actionPaperOr() { return posterPaper; }
        Transform Tag(string word, Vector2 at, Color paper, Color ink, int seed)
        {
            var t = new GameObject("Result tag").transform; t.gameObject.layer = 5; t.SetParent(panel.transform, false); t.localPosition = new Vector3(at.x, at.y, -.009f); t.localRotation = Quaternion.Euler(0f, 0f, 4f);
            var tape = TornMesh.Attach(t, "Tag paper", TornMesh.Get(new Vector2(.13f, .056f), seed, ZineEdge.Tape, paper), posterPaper, 0f, WordOrder); tape.gameObject.layer = 5; Words(t, word, Vector2.zero, .030f, ZineFont.Anton, ink, .11f, TextAlignmentOptions.Center, WordOrder + 1); return t;
        }

        /// <summary>What the match was worth, stamped on the ticket one after the other: XP, the new level, then whatever fits of a waiting pick,
        /// a gun's new coat, a patch or something new in the shop.</summary>
        void StubWorth(Transform root, float y)
        {
            string worth = WorthLine(); if (worth == null) return; var a = ProgressionRuntime.LastAward; var service = ProgressionRuntime.Service;
            float room = StubWidth - .07f, floor = -StubHeight * .5f + .03f, at = .5f; const float Beat = .24f;
            ZineSlap.On(Words(root, worth, new Vector2(0f, y), .056f, ZineFont.Anton, ZineTheme.Toner, room, TextAlignmentOptions.Center).transform, at, "tally_kick"); y -= .068f;
            if (a.LeveledUp && y > floor) { at += Beat; ZineSlap.On(Words(root, "TOUR LEVEL " + a.LevelAfter, new Vector2(0f, y), .046f, ZineFont.Anton, Color.Lerp(ZineTheme.Pink, ZineTheme.Toner, .25f), room, TextAlignmentOptions.Center).transform, at, "level_riff"); y -= .052f; }
            foreach (string line in R23VrUI.TallyExtras(a, service, true))
            {
                if (y < floor) return; at += Beat;
                ZineSlap.On(Words(root, line, new Vector2(0f, y), .027f, ZineFont.BarlowBold, ZineTheme.Toner, room, TextAlignmentOptions.Center).transform, at, "unlock_stab"); y -= .042f;
            }
        }

        /// <summary>What it was worth, on the ticket stub.</summary>
        static string WorthLine() { var a = ProgressionRuntime.LastAward; return a == null || Time.realtimeSinceStartup - ProgressionRuntime.LastAwardAt > 8f || a.Total <= 0 ? null : "+" + a.Total + " XP"; }
        void ClearPictures() { foreach (var m in pictures) if (m != null) Destroy(m); pictures.Clear(); }
    }
}
#endif
