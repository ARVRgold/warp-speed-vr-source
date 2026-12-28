#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 7, DESIGN §6 "Pause"): the pause page is one clipboard sheet in the zine style. RESUME is the big
    /// tear, SETTINGS and CALIBRATE HEIGHT sit under it, then the match actions (the same ones the R23 pause had: MAP SELECT,
    /// MATCH RULES, RESTART / END MATCH while a round runs, OUTFITS / START before it; a guest sees who runs the match), and
    /// the bottom row is PLAY (closes the menu, the playtesters' habit) and HOME as a hazard tear. HOME still asks first when
    /// it would end a match or leave a room (the R26 confirmation page). Until the STAND zone exists it hangs on the wall.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float PauseWidth = 1.10f, PausePad = .05f, PauseGap = .02f;

        /// <summary>Builds the pause sheet on the wall (the R23 pause cards are gone; HOME confirmation is unchanged).</summary>
        void BuildPauseSheet()
        {
            if (BuildPitPause()) return; // 0.4.0: THE PIT has its own (V040VrUI.PitDone.cs)
            title.text = "";
            HangSetlist("V020 pause");
            zineWall.localPosition += new Vector3(0, .06f * zineWall.localScale.y, 0); // bottom row (PLAY, HOME) stays above -22 degrees
            float inner = PauseWidth - PausePad * 2f, half = (inner - PauseGap) * .5f;
            float chipH = W(TargetDeg), lowH = W(BottomDeg), tearH = W(TearDeg);
            bool notice = InRoomUi && roomNotice.Length > 0;
            var racing = RaceNow; bool rack = RackInPause; // 0.3.1: a race has its own page, and the gun rack is one tap away
            float gunH = W(5.6f);
            float height = (rack ? gunH + W(.7f) : 0f) + PausePad + Adv(2.6f) + Adv(1.3f) + W(.6f) + tearH + W(.9f) + chipH + W(1.2f) + Adv(1.3f) + W(.3f)
                + (chipH + W(.6f)) * 2f + (notice ? Adv(1.2f) : 0f) + W(.6f) + tearH + PausePad;
            var size = new Vector2(PauseWidth, height);
            var sheet = Poster("Pause sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 191);
            float x = PausePad, y = PausePad;

            PosterText(sheet, size, "PAUSED", ZineFont.Anton, 2.6f, ZineTheme.Toner, x, y, inner); y += Adv(2.6f);
            string line = racing != null ? racing.PauseLine : InRoomUi ? RoomLine() : pauseRoundActive ? "A MATCH IS RUNNING" : "NO MATCH RUNNING · WARM-UP";
            PosterFit(sheet, size, InRoomUi && racing == null ? new[] { line, RoomName() } : new[] { line }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, x, y, inner);
            y += Adv(1.3f) + W(.6f);

            var resume = Track(ZineTearTab.Create(sheet, "RESUME", new Vector2(inner, tearH), ZineZone.Wall, false, 192));
            resume.Activated += SetPlaying;
            Place(resume, size, x, y, resume.Size); y += tearH + W(.9f);

            if (rack)
            {
                var gun = Track(ZineChip.Create(sheet, "SWAP GUN", new Vector2(inner, gunH), ZineZone.Wall, 190)); gun.name = "Chip RACK";
                FitCaption(gun, ZineTheme.RowTitle, 1.3f); gun.Activated += OpenRackNow;
                GunBeside(gun, SpeedStartingLoadout.Primary, inner, gunH);
                Place(gun, size, x, y, gun.Size); y += gunH + W(.7f);
            }

            var settings = Track(ZineChip.Create(sheet, "SETTINGS", new Vector2(half, chipH), ZineZone.Wall, 193));
            settings.Activated += OpenSettings;
            Place(settings, size, x, y, settings.Size);
            var calibrate = Track(ZineChip.Create(sheet, "CALIBRATE HEIGHT", new Vector2(half, chipH), ZineZone.Wall, 194));
            FitCaption(calibrate, ZineTheme.MenuText, 1.15f);
            calibrate.Activated += delegate { if (RecalibrationRequested != null) RecalibrationRequested(); };
            Place(calibrate, size, x + half + PauseGap, y, calibrate.Size);
            y += chipH + W(1.2f);

            if (racing != null && !InRoomUi)
            {
                PosterText(sheet, size, "THIS RACE", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y, inner); y += Adv(1.3f) + W(.3f);
                var over = PauseChip(sheet, size, "START OVER", x, y, half, chipH, delegate { if (RestartRequested != null) RestartRequested(); }, 196);
                if (racing.NoSecondTake) over.SetInteractable(false, "This one counts");
                PauseChip(sheet, size, "OTHER TRACKS", x + half + PauseGap, y, half, chipH, delegate { int record = racing.Plan.Course.Record; SendHome(); recordShown = record; ShowWall(WallView.Records); }, 197);
                y += chipH + W(.6f);
                PauseChip(sheet, size, "OUTFITS", x, y, half, chipH, OpenAppearance, 198);
                y += chipH + W(.6f);
            }
            else if (RoomGuest)
            {
                // Guests see the room, not the host's controls.
                PosterText(sheet, size, "THE HOST RUNS THE MATCH", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y, inner); y += Adv(1.3f) + W(.3f);
                PosterText(sheet, size, pauseRoundActive ? "The host can restart or end it." : "The host picks the map and starts the match.",
                    ZineFont.Barlow, 1.3f, ZineTheme.Toner, x, y + W(.6f), inner);
                if (!pauseRoundActive)
                {
                    var outfits = Track(ZineChip.Create(sheet, "OUTFITS", new Vector2(half, chipH), ZineZone.Wall, 195));
                    outfits.Activated += OpenAppearance;
                    Place(outfits, size, x, y + chipH + W(.6f), outfits.Size);
                }
                y += (chipH + W(.6f)) * 2f;
            }
            else
            {
                bool act = MayControlMatch;
                PosterText(sheet, size, "THIS MATCH", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y, inner); y += Adv(1.3f) + W(.3f);
                var maps = PauseChip(sheet, size, "MAP SELECT", x, y, half, chipH, OpenMaps, 196);
                if (!act) maps.SetInteractable(false, "The host controls the match");
                PauseChip(sheet, size, "MATCH RULES", x + half + PauseGap, y, half, chipH, OpenMatchRules, 197);
                y += chipH + W(.6f);
                if (pauseRoundActive)
                {
                    var restart = PauseChip(sheet, size, RestartMatchLabel, x, y, half, chipH, RequestRestartMatch, 198);
                    var end = PauseChip(sheet, size, EndMatchLabel, x + half + PauseGap, y, half, chipH, RequestEndMatch, 199);
                    if (!act) { restart.SetInteractable(false, "The host controls the match"); end.SetInteractable(false, "The host controls the match"); }
                }
                else
                {
                    PauseChip(sheet, size, "OUTFITS", x, y, half, chipH, OpenAppearance, 198);
                    var start = PauseChip(sheet, size, StartActionLabel, x + half + PauseGap, y, half, chipH, delegate { RequestMatchStart(); }, 199);
                    if (!act || !CanStartSelectedMatch) start.SetInteractable(false, !act ? "The host controls the match" : SelectedMapId == null ? "Pick a map first" : "Wait for the room");
                }
                y += chipH + W(.6f);
            }
            if (notice) { PosterFit(sheet, size, new[] { roomNotice.ToUpperInvariant(), roomNotice }, ZineFont.BarlowBold, 1.2f, ZineTheme.Enemy, x, y, inner); y += Adv(1.2f); }

            // Bottom row: PLAY closes the menu (it said BACK until 0.5.2); HOME is a hazard tear (and still asks first when it would end a match or leave a room).
            float bottom = size.y - PausePad, backW = .30f;
            var back = Track(ZineChip.Create(sheet, "PLAY", new Vector2(backW, lowH), ZineZone.Wall, 200));
            back.Activated += SetPlaying;
            Place(back, size, x, bottom - lowH, back.Size);
            var home = Track(ZineTearTab.Create(sheet, HomeCaption(), new Vector2(inner - backW - PauseGap, tearH), ZineZone.Wall, true, 201));
            FitCaption(home, ZineTheme.RowTitle, 1.15f);
            home.Activated += RequestHome;
            Place(home, size, x + backW + PauseGap, bottom - tearH, home.Size);
            LayerHomeWall();
        }

        ZineChip PauseChip(Transform sheet, Vector2 size, string label, float x, float y, float w, float h, System.Action action, int seed)
        {
            var chip = Track(ZineChip.Create(sheet, label, new Vector2(w, h), ZineZone.Wall, seed));
            FitCaption(chip, ZineTheme.MenuText, 1.15f);
            chip.Activated += action;
            Place(chip, size, x, y, chip.Size);
            return chip;
        }
    }
}
#endif
