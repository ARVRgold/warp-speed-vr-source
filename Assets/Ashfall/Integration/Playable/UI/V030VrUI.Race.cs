#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>One word after the cold open: RACE? Yes puts you on the strip, no shows you the wall.</summary>
    public sealed partial class R23VrUI
    {
        /// <summary>FIRST FLIGHT in the settings: the cold open once more.</summary>
        public event System.Action OpenerRequested;
        public void AskRace() { wallView = WallView.Race; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); else Build(); SpeedVoice.Say("mc_race", SpeedVoice.Call); }

        void BuildRaceQuestion()
        {
            title.text = ""; HangSetlist("V030 race question"); var c = SkyjackCourses.All[0]; var size = new Vector2(1.30f, 1.22f); var sheet = Poster("Race question", new Vector3(0, size.y * .5f, 0), size, ZineTheme.PaperShown, 591); float pad = W(1.6f), y = pad, inner = size.x - pad * 2f, tab = W(6f), gap = W(1f), chip = W(3.6f);
            float art = size.y - pad * 2f - Adv(4.4f) - tab - gap * 3f - chip; ArtStrip(sheet, size, WarpArt.Art("tracks", c.Id), pad, y, new Vector2(inner, art), c.Title, 592); NameScrap(sheet, size, new[] { c.Title }, size.x * .5f, y + art - W(.4f), inner, 593, -1.6f); y += art + W(1.4f);
            PosterText(sheet, size, "RACE?", ZineFont.Anton, 4.4f, ZineTheme.Toner, pad, y, inner, TextAlignmentOptions.Top); float low = size.y - pad;
            var go = Track(ZineTearTab.Create(sheet, "YES", new Vector2(inner, tab), ZineZone.Wall, false, 594)); go.name = "Tear tab RACE YES"; go.Activated += delegate { wallView = WallView.Wall; StartRacePlan(RacePlan.Race(c)); }; Place(go, size, pad, low - chip - gap - tab, go.Size);
            var no = Track(ZineChip.Create(sheet, "SHOW ME THE WALL", new Vector2(inner * .62f, chip), ZineZone.Wall, 595)); FitCaption(no); no.Activated += WallHome; Place(no, size, pad + inner * .19f, low - chip, no.Size); LayerHomeWall();
        }
    }
}
#endif
