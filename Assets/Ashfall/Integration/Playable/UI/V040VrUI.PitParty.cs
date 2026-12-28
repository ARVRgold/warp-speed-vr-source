#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.Speed.Pit.Floors;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>THE AFTERPARTY on the wall: a poster below the floors of THE PIT, its panel, and the sheet after an evening.</summary>
    public sealed partial class R23VrUI
    {
        const float PartyDeg = 5.3f; const string PartyTitle = "THE AFTERPARTY", PartyShut = "BEAT LEVEL 1 FIRST";

        void PartyRow(Transform sheet, Vector2 size, float x, float y, float shaft, float w, float h)
        {
            var profile = ProgressionRuntime.Service.Profile; bool open = PitCareer.PartyOpen, chosen = pitFloor == PitCareer.PartyRow; int level, best = profile.PartyBest(out level); Color ink = chosen ? ZineTheme.PaperShown : open ? ZineTheme.Toner : ZineTheme.OffInk;
            if (chosen) { var band = new Vector2(w - shaft + W(2.2f), h + W(.4f)); TornMesh.Attach(sheet, "Row on show", TornMesh.Get(band, 639, ZineEdge.Clean, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0012f, 1).transform.localPosition = new Vector3(-size.x * .5f + x + shaft - W(.4f) + band.x * .5f, size.y * .5f - y - h * .5f, -.0012f); TornMesh.Attach(sheet, "Lift", TornMesh.Get(new Vector2(shaft - W(.3f), W(2.6f)), 645, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gold)), ZineMaterials.World, -.002f, 1).transform.localPosition = new Vector3(-size.x * .5f + x + shaft * .5f, size.y * .5f - y - h * .5f, -.002f); }
            PosterFit(sheet, size, new[] { "LATE" }, ZineFont.Anton, 1.3f, chosen ? ZineTheme.Toner : open ? ZineTheme.PaperShown : ZineTheme.Faded, x + W(.2f), y + h * .5f - W(.8f), shaft - W(.4f), TextAlignmentOptions.Top);
            float px = x + shaft + W(.6f), art = (w - shaft) * .565f; ArtStrip(sheet, size, PitArt.Floor(PitCareer.PartyRow), px, y, new Vector2(art, h), PartyTitle, 646, false, open ? 1f : .5f); if (!open) NameScrap(sheet, size, new[] { PartyShut }, px + art * .5f, y + h * .5f, art * .8f, 647, 2f, ZineFont.Anton, 1.3f);
            float tx = px + art + W(.9f), tw = x + w - tx, ty = y + W(.1f); PosterFit(sheet, size, new[] { PartyTitle }, ZineFont.Anton, 1.7f, chosen ? ZineTheme.Gold : ink, tx, ty, tw); ty += Adv(1.7f);
            PosterFit(sheet, size, best > 0 ? new[] { "BEST: WAVE " + best + " ON " + pitLevels[level], "WAVE " + best + " ON " + pitLevels[level], "WAVE " + best } : new[] { "IT NEVER ENDS. YOU DO.", "IT NEVER ENDS" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, tx, ty, tw);
            PosterTarget(sheet, size, "Party", x + shaft + W(.3f), y - W(.2f), new Vector2(w - shaft - W(.3f), h + W(.4f)), 648, delegate { PitShow(PitCareer.PartyRow); Build(); });
        }

        void PartyPanel(Transform sheet, Vector2 size, float x, float y)
        {
            var profile = ProgressionRuntime.Service.Profile; if (pitLevel < 0) pitLevel = profile.PitLevel; int level = pitLevel; string shut = !PitCareer.PartyOpen ? "Beat level 1 first" : RoomGuest ? "The host picks the level" : null;
            float w = size.x - x - SetlistPad, h = size.y - y - SetlistPad, m = W(.7f), inner = w - m * 2f, tx = x + m, ty = y + m, tear = W(TearDeg), chip = W(3.45f), gap = W(.45f), half = (inner - gap) * .5f, low = y + h - m; var ink = ZineTheme.PaperShown;
            var paper = TornMesh.Attach(sheet, "Pit panel", TornMesh.Get(new Vector2(w, h), 637, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1); paper.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            PosterFit(sheet, size, new[] { "WAVE AFTER WAVE" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.25f); PosterFit(sheet, size, new[] { PartyTitle }, ZineFont.Anton, 2.2f, ZineTheme.Gold, tx, ty, inner); ty += Adv(2.2f) + W(.2f);
            float foot = tear + W(.5f), records = Adv(1.25f) + Adv(1.9f) + W(.7f), levels = Adv(1.2f) + chip * 2f + gap + W(1.4f), story = low - foot - records - levels - ty; PosterWrap(sheet, size, "One room, a bar, and everybody you ever hit. Take a gift. Stay.", ZineFont.Marker, 1.4f, ink, tx, ty, inner, Mathf.Min(story - W(.3f), W(9.5f)));
            ty = low - foot - records - levels; PosterFit(sheet, size, new[] { "HOW HARD" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.2f) + W(.6f);
            for (int l = 0; l < 4; l++) { int pick = l; var c = Track(ZineChip.Create(sheet, pitLevels[l], new Vector2(half, chip), ZineZone.Wall, 671 + l)); c.name = "Level " + pitLevels[l]; FitCaption(c, ZineTheme.MenuText, 1.1f); c.SetChosen(l == level); c.Activated += delegate { pitLevel = pick; Build(); }; if (RoomGuest) c.SetInteractable(false, "The host picks how hard"); Place(c, size, tx + l % 2 * (half + gap), ty + l / 2 * (chip + gap), c.Size); }
            ty = low - foot - records; for (int t = 0; t < 2; t++) { int wave = profile.PartyWave(level, t == 1); float cx = tx + t * (half + gap); PosterFit(sheet, size, new[] { t == 0 ? "BEST ALONE" : "BEST TOGETHER", t == 0 ? "ALONE" : "TOGETHER" }, ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, cx, ty, half); PosterFit(sheet, size, new[] { wave > 0 ? "WAVE " + wave : "NONE YET" }, ZineFont.Anton, wave > 0 ? 1.9f : 1.5f, wave > 0 ? ZineTheme.Gold : ink, cx, ty + Adv(1.25f), half); }
            var go = Track(ZineTearTab.Create(sheet, InRoomUi ? "GO IN TOGETHER" : "GO IN", new Vector2(inner, tear), ZineZone.Wall, false, 676)); go.name = "Tear tab GO DOWN"; FitCaption(go, 2.2f, 1.3f); go.Activated += delegate { GoDown(PitCareer.PartyRow, level, true); }; if (shut != null) go.SetInteractable(false, shut); Place(go, size, tx, low - tear, go.Size);
        }

        // ---------------------------------------------------------------- after the evening

        void BuildPartyDone()
        {
            var night = PitCareer.Night; var report = PitCareer.Report; var band = AfterParty.LineUps[Mathf.Clamp(night.Band, 0, AfterParty.LineUps.Length - 1)]; title.text = ""; HangSetlist("V040 party results", SheetDrop); float width = 1.94f; var size = new Vector2(width, SheetHeight); var sheet = Poster("Pit results", new Vector3(0, SheetHeight * .5f, 0), size, ZineTheme.PaperShown, 681); var profile = ProgressionRuntime.Service.Profile;
            float pad = SetlistPad, y = pad, chipH = W(BottomDeg), tear = W(TearDeg), leftW = 1.10f, rx = pad + leftW + W(1.7f), rw = width - rx - pad, low = size.y - pad; int best = Mathf.Max(night.Had, profile.PartyWave(night.Level, night.Together));
            PosterFit(sheet, size, new[] { night.Sold ? "SOLD OUT" : night.Record ? "BEST NIGHT YET" : "PARTY IS OVER" }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, leftW); y += Adv(2.6f) + W(.3f);
            float rowH = W(11.6f); ArtStrip(sheet, size, PitArt.Floor(PitCareer.PartyRow), pad, y, new Vector2(leftW, rowH), PartyTitle, 682); NameScrap(sheet, size, new[] { "TONIGHT: " + band.Name, band.Name }, pad + leftW * .5f, y + rowH - W(1.0f), leftW * .7f, 689, -1.6f, ZineFont.Anton, 2.0f); y += rowH + W(1.0f);
            float half = leftW * .42f; PosterFit(sheet, size, new[] { "WAVE " + night.Wave }, ZineFont.Anton, 2.6f, night.Record ? ZineTheme.Pink : ZineTheme.Toner, pad, y, half); string who = night.Together ? "TOGETHER" : "ALONE";
            PosterFit(sheet, size, new[] { night.Record ? night.Had > 0 ? "NEW RECORD. IT WAS WAVE " + night.Had : "YOUR FIRST RECORD" : "YOUR BEST IS WAVE " + best }, ZineFont.BarlowBold, 1.4f, ZineTheme.Pink, pad + half, y + W(.1f), leftW - half, TextAlignmentOptions.TopRight); PosterFit(sheet, size, new[] { PitCareer.Clock(night.Seconds) + " · " + pitLevels[Mathf.Clamp(night.Level, 0, 3)] + " · " + who, pitLevels[Mathf.Clamp(night.Level, 0, 3)] + " · " + who }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad + half, y + W(.1f) + Adv(1.4f), leftW - half, TextAlignmentOptions.TopRight); y += Adv(2.6f) + W(.5f);

            // Whom you met: the new faces first, then those who came in the greatest numbers.
            var show = new List<string>(report.Foes.Keys); show.RemoveAll(PitCareer.IsPart); show.Sort((m, n) => report.NewFoes.Contains(m) != report.NewFoes.Contains(n) ? report.NewFoes.Contains(m) ? -1 : 1 : report.Foes[n].CompareTo(report.Foes[m])); show.RemoveAll(id => PitCard.Find(id) == null); float line = Adv(1.35f), faces = low - tear - W(1.1f) - y - line; int fit = Mathf.Min(show.Count, 12), across = Mathf.Max(5, fit > 6 ? (fit + 1) / 2 : fit), decks = fit > 6 ? 2 : 1; float cell = Mathf.Min(faces / decks, leftW / across * 1.25f);
            PosterFit(sheet, size, new[] { (report.NewFoes.Count > 0 ? report.NewFoes.Count + (report.NewFoes.Count == 1 ? " NEW FACE" : " NEW FACES") + " ON THE WALL · " : "") + report.FoeCount + " BEATEN" }, ZineFont.BarlowBold, 1.35f, ZineTheme.Pink, pad, y, leftW);
            for (int i = 0; i < fit; i++) FoePicture(sheet, show[i], profile.PitFoeCount(show[i]) > 0, new Vector3(-size.x * .5f + pad + leftW * (i % across + .5f) / across, size.y * .5f - y - line - cell * (i / across + .5f), -.002f), new Vector2(leftW / across - W(.3f), cell - W(.2f)), i % 2 == 0 ? 3f : -4f);

            // What it pays, on the right, and the next thing to want.
            float ry = pad; var kept = resultsTally; resultsTally = report.Award; if (resultsTally != null) ry = BuildTally(sheet, size, rx, ry - W(.6f), rw); else { PosterText(sheet, size, "+0 XP", ZineFont.Anton, 2.0f, ZineTheme.Pink, rx, ry, rw); ry += Adv(2.0f); } resultsTally = kept;
            string goal = night.Wave < 5 ? "Wave 5. The headliner is waiting." : night.Wave < 10 ? "Wave 10. The headliner comes back angry." : night.Wave <= 15 && !night.Sold ? "Wave 15. Two of them at once." : night.Level < 3 ? "The same again on " + pitLevels[night.Level + 1] + "." : night.Together ? "Wave " + (best + 1) + "." : "Bring friends.";
            float goalH = low - tear - W(1.3f) - ry - W(.4f); if (goalH > W(3.5f)) { float gh = Mathf.Min(goalH, W(8.4f)), gy = low - tear - W(1.3f) - gh; PosterText(sheet, size, "NEXT", ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, rx, gy, rw); PosterWrap(sheet, size, goal, ZineFont.Marker, 1.4f, ZineTheme.Toner, rx, gy + Adv(1.25f), rw, gh - Adv(1.25f)); }

            float backW = .25f, wantW = .34f, sx = pad; string shut = RoomGuest ? "The host picks the level" : null; var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(backW, chipH), ZineZone.Wall, 691)); back.Activated += WallHome; Place(back, size, sx, low - chipH, back.Size); sx += backW + W(.6f);
            var wanted = Track(ZineChip.Create(sheet, "WANTED", new Vector2(wantW, chipH), ZineZone.Wall, 692)); wanted.name = "Chip WANTED"; FitCaption(wanted, ZineTheme.MenuText, 1.15f); wanted.Activated += delegate { wantedFromDone = true; wantedFloor = 0; wantedFoe = null; ShowWall(WallView.Wanted); }; Place(wanted, size, sx, low - chipH, wanted.Size);
            float tabW = width - pad * 2f - backW - wantW - W(1.8f); var go = Track(ZineTearTab.Create(sheet, "AGAIN", new Vector2(tabW, tear), ZineZone.Wall, false, 694)); go.name = "Tear tab PIT ON"; go.Activated += delegate { GoDown(PitCareer.PartyRow, night.Level, true); }; if (shut != null) go.SetInteractable(false, shut); Place(go, size, width - pad - tabW, low - tear, go.Size); LayerHomeWall();
        }

        /// <summary>The pause page at the party: which wave, how many are beaten.</summary>
        static void PartyPause(PitScript script, PitPause info) { var party = script as AfterParty; if (party == null) return; info.Floor = PartyTitle; info.Party = "WAVE " + party.Reached + " · " + party.Kills + " BEATEN"; }
    }
}
#endif
