#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.WorldScores;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.1 (release gaps after assignment 7): the last R25 popups are zine sheets like the death screen (V021VrUI.Confirm.cs).
    /// Match results (R24MatchRulesUi BuildMatchLifePage with results): ROUND COMPLETE, the live caption, Team Revive survival rows,
    /// PLAY AGAIN for the host or offline player (guests read that the host starts the next match) and HOME as a hazard tear.
    /// The no-match YOU DIED modal (warm-up or lobby death): RESTART and HOME. COULD NOT LOAD: the failure text and BACK.
    /// Wording, callbacks and room rules are unchanged; only the drawing moved to the shared zine helpers.
    /// </summary>
    public sealed partial class R23VrUI
    {
        readonly List<TextMeshPro> zineSurvivalRows = new List<TextMeshPro>();

        void BuildMatchResultsSheet()
        {
            title.text = "";
            matchLifeNotice = null; zineLifeNotice = null; zineSurvivalRows.Clear();
            HangSetlist("V021 results");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0);
            float pad = PausePad, inner = ConfirmWidth - pad * 2f, tearH = W(TearDeg);
            var s = survivalResultsState; int rows = s != null && s.TeamRevive ? Mathf.Min(s.Rows.Length, survivalResultsLabels.Length) : 0;
            string heading = R24MatchLifeText.Title(localMatchLife, localMatchResults);
            bool caption = LocalMatchLifeCaption != heading; // gear4 results.png: the caption repeated ROUND COMPLETE under the heading
            float height = pad + Adv(2.6f) + W(.6f) + (caption ? Adv(1.6f) + W(1.0f) : 0f) + rows * Adv(1.3f) + W(1.2f)
                + (RoomGuest ? Adv(1.3f) : tearH) + W(1.2f) + tearH + pad + TallyHeight();
            var size = new Vector2(ConfirmWidth, height);
            var sheet = Poster("Results sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 231);
            float y = pad;
            PosterFit(sheet, size, new[] { heading, heading }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, inner); y += Adv(2.6f) + W(.6f);
            if (caption) { zineLifeNotice = PosterFit(sheet, size, new[] { LocalMatchLifeCaption }, ZineFont.BarlowBold, 1.6f, ZineTheme.Toner, pad, y, inner); y += Adv(1.6f) + W(1.0f); }
            for (int i = 0; i < rows; i++)
            {
                zineSurvivalRows.Add(PosterFit(sheet, size, new[] { SurvivalRowText(i) }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, y, inner));
                y += Adv(1.3f);
            }
            y = BuildTally(sheet, size, pad, y, inner); // 0.3.0: XP lines, level, what opened (V030VrUI.Tour.cs)
            y += W(1.2f);
            if (!RoomGuest)
            {
                var again = Track(ZineTearTab.Create(sheet, RestartMatchLabel, new Vector2(inner, tearH), ZineZone.Wall, false, 232));
                again.Activated += delegate { if (RestartRequested != null) RestartRequested(); };
                Place(again, size, pad, y, again.Size);
            }
            else PosterFit(sheet, size, new[] { "THE HOST STARTS THE NEXT MATCH", "HOST STARTS NEXT MATCH" }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, y, inner);
            var home = Track(ZineTearTab.Create(sheet, HomeCaption(), new Vector2(inner, tearH), ZineZone.Wall, true, 233));
            FitCaption(home, ZineTheme.RowTitle, 1.15f);
            home.Activated += RequestHome;
            Place(home, size, pad, size.y - pad - tearH, home.Size);
            LayerHomeWall();
        }

        string SurvivalRowText(int i)
        {
            var s = survivalResultsState; var row = s != null && s.TeamRevive && i < s.Rows.Length ? s.Rows[i] : null;
            return row == null ? "" : row.Name + "  " + R24WorldScoreState.Number(row.Alive) + " ALIVE / " + R24WorldScoreState.Number(row.Downed) + " DOWNED";
        }

        void RefreshZineSurvivalRows()
        {
            for (int i = 0; i < zineSurvivalRows.Count; i++) if (zineSurvivalRows[i] != null) ZineText.Set(zineSurvivalRows[i], SurvivalRowText(i));
        }

        /// <summary>The no-match YOU DIED modal (warm-up or lobby): RESTART, HOME.</summary>
        void BuildLegacyDeathSheet()
        {
            title.text = "";
            zineLifeNotice = null;
            HangSetlist("V021 legacy death");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0);
            float pad = PausePad, inner = ConfirmWidth - pad * 2f, tearH = W(TearDeg);
            float height = pad + Adv(2.6f) + W(1.4f) + tearH + W(1.2f) + tearH + pad;
            var size = new Vector2(ConfirmWidth, height);
            var sheet = Poster("Death sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 241);
            float y = pad;
            PosterFit(sheet, size, new[] { "YOU DIED", "YOU DIED" }, ZineFont.Anton, 2.6f, ZineTheme.Enemy, pad, y, inner); y += Adv(2.6f) + W(1.4f);
            var restart = Track(ZineTearTab.Create(sheet, "RESTART", new Vector2(inner, tearH), ZineZone.Wall, false, 242));
            restart.Activated += delegate { if (RestartRequested != null) RestartRequested(); };
            Place(restart, size, pad, y, restart.Size);
            var home = Track(ZineTearTab.Create(sheet, HomeCaption(), new Vector2(inner, tearH), ZineZone.Wall, true, 243));
            FitCaption(home, ZineTheme.RowTitle, 1.15f);
            home.Activated += RequestHome;
            Place(home, size, pad, size.y - pad - tearH, home.Size);
            LayerHomeWall();
        }

        /// <summary>COULD NOT LOAD: the failure (wrapped to the sheet) and BACK to the home wall.</summary>
        void BuildErrorSheet()
        {
            title.text = "";
            HangSetlist("V021 error");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0);
            float pad = PausePad, inner = ConfirmWidth - pad * 2f, lowH = W(BottomDeg);
            var lines = WrapWords(string.IsNullOrEmpty(failure) ? "UNKNOWN FAILURE" : failure, 34);
            float height = pad + Adv(2.6f) + W(.6f) + lines.Count * Adv(1.4f) + W(1.6f) + lowH + pad;
            var size = new Vector2(ConfirmWidth, height);
            var sheet = Poster("Error sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 251);
            float y = pad;
            PosterFit(sheet, size, new[] { "COULD NOT LOAD", "COULD NOT LOAD" }, ZineFont.Anton, 2.6f, ZineTheme.Enemy, pad, y, inner); y += Adv(2.6f) + W(.6f);
            foreach (var line in lines) { PosterFit(sheet, size, new[] { line, line }, ZineFont.Barlow, 1.4f, ZineTheme.Toner, pad, y, inner); y += Adv(1.4f); }
            // Without its content packs there is no game to go back to.
            bool noContent = ContentPacks.Problem != null;
            var back = Track(ZineChip.Create(sheet, noContent ? "QUIT" : "BACK", new Vector2(inner, lowH), ZineZone.Wall, 252));
            back.Activated += delegate { if (noContent) Application.Quit(); else SetPage(R23UiPage.Ready); };
            Place(back, size, pad, size.y - pad - lowH, back.Size);
            LayerHomeWall();
        }

        static List<string> WrapWords(string text, int width)
        {
            var result = new List<string>(); string line = "";
            foreach (var word in text.Split(' '))
            {
                if (word.Length == 0) continue;
                if (line.Length > 0 && line.Length + 1 + word.Length > width) { result.Add(line); line = ""; }
                line = line.Length == 0 ? word : line + " " + word;
            }
            if (line.Length > 0) result.Add(line);
            if (result.Count == 0) result.Add("");
            return result;
        }
    }
}
#endif
