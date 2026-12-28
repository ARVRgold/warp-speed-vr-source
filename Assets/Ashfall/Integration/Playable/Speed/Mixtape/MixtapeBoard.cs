#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The inlay card of a MIXTAPE next to the posters: the songs on the left, the standings on the right. The points of the last song
    /// slap in from the bottom up, then everybody slides to their new place.
    /// </summary>
    public sealed class MixtapeBoard : MonoBehaviour
    {
        public const float Width = 1.12f, Height = .98f; const float D = SpeedPosters.Distance, Songs = .43f, Pad = .035f;
        sealed class Row { public Transform Root; public TapePlayer Who; public TextMeshPro Total, Rank; public Transform Gain; public float From, To; public bool Counted; public int Had; }
        readonly List<Row> rows = new List<Row>(); readonly List<Material> owned = new List<Material>(); Mixtape tape; float age, rowH; string[] quote; bool slid, spoke, quiet; Transform crown;

        static string told;
        /// <summary>once: a wall that is built again (somebody joined) shows the same standings without counting them a second time.</summary>
        internal static MixtapeBoard Create(Transform at, Mixtape tape, string[] quote, bool once = false)
        {
            var b = at.gameObject.AddComponent<MixtapeBoard>(); b.tape = tape; b.quote = quote; string page = tape.Write() + "/" + tape.Done; b.quiet = once && told == page || tape.Done == 0; told = page; if (b.quiet) b.age = 99f; b.Build(); return b;
        }
        void Sfx(string id, float volume) { if (!quiet) SpeedModifierBus.RaiseSfx(id, Vector3.zero, volume); }
        void OnDestroy() { foreach (var m in owned) if (m != null) Destroy(m); }

        Vector3 At(float x, float y, float z = -.004f) { return new Vector3(-Width * .5f + x, Height * .5f - y, z); }
        TextMeshPro Text(Transform parent, string value, ZineFont font, float cap, Color ink, float x, float y, float width, TextAlignmentOptions align, float least = .7f)
        {
            var t = ZineText.Create(parent, "Text", value, font, cap, D, ink, width, align); t.transform.localPosition = parent == transform ? At(x + width * .5f, y) : new Vector3(x + width * .5f, y, -.004f); t.ForceMeshUpdate(); for (float c = cap; c > least && t.preferredWidth > width; c -= .05f) { ZineText.SetCap(t, c, D); t.ForceMeshUpdate(); } return t;
        }
        void Block(Transform parent, Vector2 size, Color ink, Vector3 at, int seed, ZineEdge edge = ZineEdge.Clean, float tilt = 0f, int order = 1) { var r = TornMesh.Attach(parent, "Ink", TornMesh.Get(size, seed, edge, ink), ZineMaterials.World, at.z, order); r.transform.localPosition = at; r.transform.localRotation = Quaternion.Euler(0f, 0f, tilt); }

        void Build()
        {
            TornMesh.Sheet(transform, "Card", new Vector2(Width, Height), 611, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .009f);
            // The spine: a black band with the name, like the edge of a cassette case.
            const float head = .150f; Block(transform, new Vector2(Width - .03f, head), ZineTheme.Toner, At(Width * .5f, .018f + head * .5f, -.0015f), 3); Text(transform, "MIXTAPE", ZineFont.Anton, 2.3f, ZineTheme.PaperShown, Pad + .02f, .018f + head * .5f, .5f, TextAlignmentOptions.Left);
            string side = tape.Over ? "THAT WAS IT" : tape.Done == 0 ? tape.Songs.Count + " SONGS, ONE CHAMPION" : "SONG " + tape.Done + " OF " + tape.Songs.Count + " PLAYED"; Text(transform, side, ZineFont.Marker, 1.15f, ZineTheme.Gold, Width - Pad - .53f, .018f + head * .5f, .5f, TextAlignmentOptions.Right);
            float top = .018f + head + .030f, foot = quote != null ? .105f : .02f; Text(transform, "SIDE A", ZineFont.BarlowBold, .8f, ZineTheme.Pink, Pad, top + .014f, Songs - .04f, TextAlignmentOptions.Left); Text(transform, "STANDINGS", ZineFont.BarlowBold, .8f, ZineTheme.Pink, Songs + .035f, top + .014f, .4f, TextAlignmentOptions.Left);
            float y = top + .045f, room = Height - y - foot - .02f, step = Mathf.Min(.150f, room / Mathf.Max(3, tape.Songs.Count)); for (int k = 0; k * .052f < room; k++) Block(transform, new Vector2(Songs - .05f, .0016f), Faint(.16f), At(Pad + (Songs - .05f) * .5f, y + k * .052f, -.001f), 2);
            TapePlayer me = null; foreach (var p in tape.Players) if (p.You) me = p;
            for (int i = 0; i < tape.Songs.Count; i++)
            {
                var s = tape.Songs[i]; float sy = y + i * step; bool done = i < tape.Done, next = i == tape.Done; Color ink = done ? Faint(.55f) : ZineTheme.Toner; if (next) Block(transform, new Vector2(Songs - .035f, step * .9f), ZineTheme.Lit(ZineTheme.Gold), At(Pad + (Songs - .05f) * .5f, sy + step * .46f, -.0018f), 620 + i, ZineEdge.Tape, -.6f);
                Text(transform, (i + 1).ToString(), ZineFont.Anton, 1.5f, ink, Pad + .006f, sy + step * .44f, .05f, TextAlignmentOptions.Left); Text(transform, SpeedMixtape.Kind(s), ZineFont.Anton, 1.15f, ink, Pad + .065f, sy + step * .30f, Songs - .20f, TextAlignmentOptions.Left); Text(transform, SpeedMixtape.Place(s, true), ZineFont.BarlowBold, .82f, ink, Pad + .065f, sy + step * .66f, Songs - .20f, TextAlignmentOptions.Left);
                int place = done && me != null ? me.Places[i] : 0; string note = done ? place > 0 ? Ordinal(place) : "OUT" : tape.Worth(i) > 1 ? "x2" : ""; if (note.Length > 0) { var n = Text(transform, note, ZineFont.Marker, 1.25f, done ? place == 1 ? ZineTheme.Pink : ZineTheme.Toner : ZineTheme.Pink, Songs - .115f, sy + step * .44f, .085f, TextAlignmentOptions.Center); n.transform.localRotation = Quaternion.Euler(0f, 0f, 6f); }
            }
            Block(transform, new Vector2(.004f, room + .03f), ZineTheme.Toner, At(Songs + .008f, y + room * .5f, -.0015f), 4);
            // Standings start as they were before this song.
            var before = new List<TapePlayer>(tape.Players); before.Sort((a, b) => a.Before != b.Before ? a.Before.CompareTo(b.Before) : a.Rank.CompareTo(b.Rank)); rowH = Mathf.Min(.115f, room / Mathf.Max(4, before.Count)); float x = Songs + .03f, w = Width - x - Pad;
            for (int i = 0; i < before.Count; i++)
            {
                var p = before[i]; var root = new GameObject("Row " + p.Name).transform; root.SetParent(transform, false); var row = new Row { Root = root, Who = p, From = y + rowH * (i + .5f), To = y + rowH * (p.Rank - .5f), Had = p.Total - p.Gain }; root.localPosition = At(x, row.From, p.You ? -.004f : -.002f);
                if (p.You) Block(root, new Vector2(w + .02f, rowH * .92f), ZineTheme.Lit(ZineTheme.Pink), new Vector3(w * .5f, 0f, -.001f), 641, ZineEdge.Tape, .4f, 2); else Block(root, new Vector2(w, .0016f), Faint(.3f), new Vector3(w * .5f, -rowH * .5f, -.001f), 2);
                int order = p.You ? 3 : 2; row.Rank = Text(root, (i + 1).ToString(), ZineFont.Anton, 1.5f, ZineTheme.Toner, .008f, 0f, .06f, TextAlignmentOptions.Left); float cap = Mathf.Min(1.5f, rowH / .044f); var name = Text(root, p.You ? "YOU" : p.Name, ZineFont.Anton, cap, ZineTheme.Toner, .075f, 0f, w - .31f, TextAlignmentOptions.Left); row.Total = Text(root, row.Had.ToString(), ZineFont.Anton, 1.7f, ZineTheme.Toner, w - .105f, 0f, .10f, TextAlignmentOptions.Right); row.Rank.renderer.sortingOrder = name.renderer.sortingOrder = row.Total.renderer.sortingOrder = order;
                var gain = new GameObject("Gain").transform; gain.SetParent(root, false); gain.localPosition = new Vector3(w - .165f, 0f, -.004f); gain.localRotation = Quaternion.Euler(0f, 0f, 5f); Block(gain, new Vector2(.10f, .055f), p.Gain > 0 ? ZineTheme.Toner : Faint(.4f), Vector3.zero, 650 + i, ZineEdge.Tape, 0f, 4); var g = ZineText.Create(gain, "Points", "+" + p.Gain, ZineFont.Marker, 1.15f, D, p.Gain >= 8 ? ZineTheme.Gold : ZineTheme.PaperShown, .10f); g.transform.localPosition = new Vector3(0f, 0f, -.002f); g.renderer.sortingOrder = 5; gain.gameObject.SetActive(false); row.Gain = gain; rows.Add(row);
            }
            if (quote != null)
            {
                Block(transform, new Vector2(Width - .06f, .085f), ZineTheme.PaperDarkShown, At(Width * .5f, Height - .062f, -.0015f), 660, ZineEdge.Torn, -.4f); Text(transform, quote[0], ZineFont.Anton, 1.0f, ZineTheme.Pink, Pad + .02f, Height - .062f, .15f, TextAlignmentOptions.Left); Text(transform, "\"" + quote[1] + "\"", ZineFont.Marker, 1.05f, ZineTheme.Toner, Pad + .18f, Height - .062f, Width - Pad * 2f - .20f, TextAlignmentOptions.Left);
            }
        }
        /// <summary>Printed thin: toner mixed into the paper, so nothing here is see-through.</summary>
        static Color Faint(float ink) { return Color.Lerp(ZineTheme.PaperShown, ZineTheme.Toner, ink); }
        static string Ordinal(int n) { return n + (n == 1 ? "ST" : n == 2 ? "ND" : n == 3 ? "RD" : "TH"); }

        void Update()
        {
            age += Mathf.Min(.05f, Time.unscaledDeltaTime); const float first = 1.1f, each = .20f; int n = rows.Count;
            for (int i = 0; i < n; i++)
            {
                var r = rows[i]; float t = age - first - (n - 1 - i) * each; if (t < 0f) continue; if (!r.Counted) { r.Counted = true; r.Gain.gameObject.SetActive(tape.Done > 0); ZineText.Set(r.Total, r.Who.Total.ToString()); Sfx(r.Who.You ? "star" : "sticker_slap", r.Who.You ? .8f : .45f); }
                float k = Mathf.Clamp01(t / .13f); r.Gain.localScale = Vector3.one * Mathf.Lerp(1.9f, 1f, k * k); r.Total.transform.localScale = Vector3.one * (1f + .35f * Mathf.Exp(-t * 9f));
            }
            float slide = age - first - n * each - .5f; if (slide < 0f) return; float s = Mathf.Clamp01(slide / .55f); s = s * s * (3f - 2f * s); if (!slid) { slid = true; bool moved = false; foreach (var r in rows) if (Mathf.Abs(r.From - r.To) > .01f) moved = true; if (moved) Sfx("riff_deal", .7f); }
            foreach (var r in rows) { var p = r.Root.localPosition; bool up = r.To < r.From - .01f; p.y = Height * .5f - Mathf.Lerp(r.From, r.To, s); p.z = (r.Who.You ? -.004f : -.002f) - (up ? .03f * Mathf.Sin(s * Mathf.PI) : 0f); r.Root.localPosition = p; if (s > .5f) ZineText.Set(r.Rank, r.Who.Rank.ToString()); }
            if (s >= 1f && tape.Over && crown == null) foreach (var r in rows) if (r.Who.Rank == 1) { crown = new GameObject("Crown").transform; crown.SetParent(r.Root, false); crown.localPosition = new Vector3(Width - Songs - .03f - Pad - .105f - .135f, 0f, -.01f); crown.localRotation = Quaternion.Euler(0f, 0f, 3f); r.Gain.gameObject.SetActive(false); Block(crown, new Vector2(.262f, .070f), ZineTheme.Lit(ZineTheme.Gold), Vector3.zero, 671, ZineEdge.Tape, 0f, 6); var c = Text(crown, "CHAMPION", ZineFont.Marker, 1.25f, ZineTheme.Toner, -.12f, 0f, .24f, TextAlignmentOptions.Center); c.renderer.sortingOrder = 7; if (!quiet) ZineSlap.On(crown, 0f, "sticker_slap"); Sfx("crowd_cheer", .9f); }
            if (!spoke && quote != null && slide > 1.6f) { spoke = true; if (!quiet) SpeedVoice.Say(quote[2]); }
        }
    }
}
#endif
