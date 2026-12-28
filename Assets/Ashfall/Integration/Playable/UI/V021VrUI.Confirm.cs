#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.1 (assignment 7, UI style audit): the last R25 pages reached from the pause sheet and a match death are zine sheets
    /// like the pause sheet (V020VrUI.Pause.cs). The HOME confirmation (END MATCH AND GO HOME, RETURN ROOM TO LOBBY, LEAVE
    /// ROOM: R26VrUI.Rooms.cs BuildHomeConfirm) keeps its wording and behaviour: the confirm is a hazard tear (a hold, so not a
    /// stray click), CANCEL is the wide bottom chip where HOME sat, so a hurried second press cancels. The match death screen
    /// (respawning or downed, R24MatchRulesUi BuildMatchLifePage) shows the live countdown, CHANGE KIT when the loop allows it
    /// (V020VrUI.DeathKit.cs), and HOME as a hazard tear. Results pages and the legacy no-match YOU DIED modal are unchanged.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float ConfirmWidth = 1.10f;
        TextMeshPro zineLifeNotice;

        void BuildHomeConfirmSheet(string heading, string body, string confirm)
        {
            title.text = "";
            HangSetlist("V021 home confirm");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0); // bottom row stays above -22 degrees (as the pause sheet)
            float pad = PausePad, inner = ConfirmWidth - pad * 2f, lowH = W(BottomDeg), tearH = W(TearDeg);
            string[] lines = body.Split('\n');
            float height = pad + Adv(2.6f) + W(.6f) + lines.Length * Adv(1.4f) + W(1.2f) + tearH + W(1.6f) + lowH + pad;
            var size = new Vector2(ConfirmWidth, height);
            var sheet = Poster("Confirm sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 211);
            float y = pad;
            PosterFit(sheet, size, new[] { heading, heading.Replace("?", "") }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, inner); y += Adv(2.6f) + W(.6f);
            foreach (var line in lines) { PosterFit(sheet, size, new[] { line, line }, ZineFont.Barlow, 1.4f, ZineTheme.Toner, pad, y, inner); y += Adv(1.4f); }
            y += W(1.2f);
            var yes = Track(ZineTearTab.Create(sheet, confirm, new Vector2(inner, tearH), ZineZone.Wall, true, 212));
            FitCaption(yes, ZineTheme.RowTitle, 1.15f);
            yes.Activated += SendHome;
            Place(yes, size, pad, y, yes.Size);
            var cancel = Track(ZineChip.Create(sheet, "CANCEL", new Vector2(inner, lowH), ZineZone.Wall, 213));
            cancel.Activated += delegate { homeConfirm = false; Build(); };
            Place(cancel, size, pad, size.y - pad - lowH, cancel.Size);
            LayerHomeWall();
        }

        /// <summary>The match death screen (not results): title, live notice, CHANGE KIT when offered, HOME.</summary>
        void BuildMatchLifeSheet()
        {
            title.text = "";
            matchLifeNotice = null;
            HangSetlist("V021 death screen");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0);
            float pad = PausePad, inner = ConfirmWidth - pad * 2f, tearH = W(TearDeg);
            bool kit = DeathKitOffered;
            float height = pad + Adv(2.6f) + W(.6f) + Adv(1.6f) + W(1.4f) + (kit ? tearH + W(.6f) + Adv(1.2f) + W(1.0f) : 0f) + tearH + pad;
            var size = new Vector2(ConfirmWidth, height);
            var sheet = Poster("Death sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 221);
            float y = pad;
            string heading = R24MatchLifeText.Title(localMatchLife, localMatchResults);
            PosterFit(sheet, size, new[] { heading, heading }, ZineFont.Anton, 2.6f, ZineTheme.Enemy, pad, y, inner); y += Adv(2.6f) + W(.6f);
            zineLifeNotice = PosterFit(sheet, size, new[] { LocalMatchLifeCaption }, ZineFont.BarlowBold, 1.6f, ZineTheme.Toner, pad, y, inner); y += Adv(1.6f) + W(1.4f);
            if (kit)
            {
                var change = Track(ZineTearTab.Create(sheet, "CHANGE KIT", new Vector2(inner, tearH), ZineZone.Wall, false, 222));
                change.Activated += OpenDeathKit; // 0.2.0 b3: applies on respawn (V020VrUI.DeathKit.cs)
                Place(change, size, pad, y, change.Size); y += tearH + W(.6f);
                PosterFit(sheet, size, new[] { "YOUR NEXT LIFE USES IT · RESPAWN WAITS WHILE IT IS OPEN", "YOUR NEXT LIFE USES IT" }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad, y, inner);
            }
            var home = Track(ZineTearTab.Create(sheet, HomeCaption(), new Vector2(inner, tearH), ZineZone.Wall, true, 223));
            FitCaption(home, ZineTheme.RowTitle, 1.15f);
            home.Activated += RequestHome;
            Place(home, size, pad, size.y - pad - tearH, home.Size);
            LayerHomeWall();
        }

        /// <summary>Raises the zine wall until its lowest pointable control is at <paramref name="limitDegrees"/> or above, seen from the eye.</summary>
        void LiftWallAbove(float limitDegrees)
        {
            if (zineWall == null || view == null) return;
            var eye = view.transform.position;
            float lowest = 90f, reach = 1f;
            foreach (var c in zineControls)
            {
                if (c == null || !c.isActiveAndEnabled || (c.HitFilter != null && !c.HitFilter(c.transform.position))) continue;
                var d = c.transform.TransformPoint(new Vector3(0, -c.Size.y * .5f, 0)) - eye;
                float h = new Vector2(d.x, d.z).magnitude, a = Mathf.Atan2(d.y, h) * Mathf.Rad2Deg;
                if (a < lowest) { lowest = a; reach = h; }
            }
            if (lowest >= limitDegrees) return;
            zineWall.position += Vector3.up * reach * (Mathf.Tan(limitDegrees * Mathf.Deg2Rad) - Mathf.Tan(lowest * Mathf.Deg2Rad));
            if (zineScroll != null) zineScroll.Reclip(); // its clip planes are world space: re-clip after the move (gear2 death-kit rows bled over SKINS)
        }

        void SyncZineLifeNotice()
        {
            if (zineLifeNotice != null && Page == R23UiPage.Dead) ZineText.Set(zineLifeNotice, LocalMatchLifeCaption);
        }
    }
}
#endif
