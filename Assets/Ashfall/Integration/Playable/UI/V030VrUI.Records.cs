#if UNITY_6000_0_OR_NEWER
using System.Globalization;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>RECORDS (0.3.0 spec 4.5): a sleeve per record on the left, the three tracks of the open one on the right.</summary>
    public sealed partial class R23VrUI
    {
        int recordShown = 1;
        const float RecordsWidth = 2.08f, RecordsHeight = SheetHeight;
        static readonly string[] RecordArt = { "demo_tape", "loud", "souvenirs", "big_ideas" };

        /// <summary>For captures and tests: record 1 to 4.</summary>
        public void OpenRecords(int record) { recordShown = Mathf.Clamp(record, 1, SkyjackCourses.Records.Length); if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Records); }

        void BuildRecordsSheet()
        {
            title.text = "";
            HangSetlist("V030 records", SheetDrop);
            int records = SkyjackCourses.Records.Length; recordShown = Mathf.Clamp(recordShown, 1, records);
            var size = new Vector2(RecordsWidth, RecordsHeight); var profile = ProgressionRuntime.Service.Profile;
            var sheet = Poster("Records sheet", new Vector3(0, RecordsHeight * .5f, 0), size, ZineTheme.PaperShown, 351);
            float pad = SetlistPad, y = pad, left = .37f, chipH = W(BottomDeg);

            // Sleeves.
            float sleeveTop = pad + W(.2f), sleeveH = (size.y - pad * 2f - chipH - W(1.0f) - W(.7f) * records) / records;
            for (int r = 1; r <= records; r++)
            {
                int record = r; bool open = RaceCareer.RecordOpen(r);
                var card = Track(ZinePhotoCard.Create(sheet, r + " · " + SkyjackCourses.Records[r - 1], WarpArt.Art("records", RecordArt[r - 1]), null, new Vector2(left, sleeveH), ZineZone.Wall, null, 352 + r));
                card.name = "Record sleeve " + r; FitCaption(card, 1.35f, 1.05f); card.SetRestHalftone(0f); card.FitPhoto(new Rect(0, 0, 1, 1), false);
                card.SetChosen(r == recordShown);
                if (!open)
                {
                    card.SetLocked(true);
                    var s = ZineStamp.CreateScrap(card.transform, RaceCareer.RecordStars[r - 1] + " STARS", ZineZone.Wall, 1.3f, 356 + r);
                    s.transform.localPosition = new Vector3(0, sleeveH * .12f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, -8f);
                }
                card.Activated += delegate { recordShown = record; Build(); };
                Place(card, size, pad, sleeveTop + (r - 1) * (sleeveH + W(.7f)), card.Size);
            }

            // Heading.
            float x = pad + left + W(1.6f), w = size.x - x - pad; bool recordOpen = RaceCareer.RecordOpen(recordShown);
            var head = PosterFit(sheet, size, new[] { "RECORD " + recordShown + " · " + SkyjackCourses.Records[recordShown - 1], SkyjackCourses.Records[recordShown - 1] }, ZineFont.Anton, 2.6f, ZineTheme.Toner, x, y, w * .60f);
            const string Friend = "SOMEBODY YOU KNOW CLOSES THE SHOW", Pressing = "THE PRESS IS STILL RUNNING";
            string under = !recordOpen ? RaceCareer.RecordStars[recordShown - 1] + " STARS OR LEVEL " + RaceCareer.RecordLevels[recordShown - 1]
                : recordShown > SkyjackCourses.Headliners.Length ? SkyjackCourses.Complete(recordShown) ? Friend : Pressing
                : profile.Beaten(HeadlinerId(recordShown)) ? SkyjackCourses.Headliners[recordShown - 1] + " IS BEATEN" : SkyjackCourses.Headliners[recordShown - 1] + " CLOSES THE SHOW";
            // It has what the heading leaves, and drops THE SHOW before it is cut.
            float taken = Mathf.Min(w * .60f, head.GetPreferredValues(head.text).x) + W(1.2f);
            PosterFit(sheet, size, under == Pressing ? new[] { under, "THE PRESS IS RUNNING" } : under == Friend ? new[] { under, "AN OLD FRIEND CLOSES" } : new[] { under, under.Replace(" THE SHOW", " IT") }, ZineFont.Marker, 1.4f, recordOpen ? ZineTheme.Pink : ZineTheme.StampRed, x + taken, y + W(1.2f), w - taken, TextAlignmentOptions.TopRight);
            y += Adv(2.6f) + W(.5f);

            float bottom = size.y - pad - chipH - W(1.0f), rowGap = W(.8f), rowH = (bottom - y - rowGap * 2f) / 3f;
            var tracks = SkyjackCourses.Of(recordShown); for (int i = 0; i < SkyjackCourses.PerRecord; i++) if (i < tracks.Length) TrackRow(sheet, size, tracks[i], i, x, y + i * (rowH + rowGap), w, rowH); else PressRow(sheet, size, i, x, y + i * (rowH + rowGap), w, rowH);

            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(left, chipH), ZineZone.Wall, 390));
            back.Activated += WallHome; Place(back, size, pad, size.y - pad - chipH, back.Size);
            int cup = profile.CupPlace("record" + recordShown), number = recordShown; bool tour = RaceCareer.TourOpen(recordShown);
            if (InRoomUi) { TonightTab(sheet, size, x, w, chipH, pad); LayerHomeWall(); return; }
            var tourTab = Track(ZineTearTab.Create(sheet, "TOUR: ALL THREE", new Vector2(.62f, chipH), ZineZone.Wall, false, 391));
            tourTab.name = "Tear tab TOUR"; FitCaption(tourTab, 1.7f, 1.2f);
            tourTab.Activated += delegate { StartRacePlan(SkyjackRun.Heat(new RaceCup { Record = number })); };
            if (!tour) tourTab.SetInteractable(false, "");
            Place(tourTab, size, size.x - pad - .62f, size.y - pad - chipH, tourTab.Size);
            string cupLine = cup > 0 ? "YOUR BEST TOUR: " + Ordinal(cup) : tour ? "THREE RACES, POINTS, A PODIUM" : "OPENS WITH ALL THREE TRACKS";
            PosterFit(sheet, size, new[] { cupLine }, ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, size.y - pad - chipH + W(1.1f), w - .68f, TextAlignmentOptions.TopRight);
            LayerHomeWall();
        }

        /// <summary>In a room the place of the TOUR: the host flies tonight's race with everybody, or reads why it is for one.</summary>
        void TonightTab(Transform sheet, Vector2 size, float x, float w, float chipH, float pad)
        {
            var e = SpeedTonight.Now; string shut = SpeedRoomRaces.WhyNotTonight(e); var c = SkyjackCourses.Find(e.Id); string lack = shut == null ? SpeedRoomRaces.LackLine(c) : null;
            var tab = Track(ZineTearTab.Create(sheet, "TONIGHT, TOGETHER", new Vector2(.62f, chipH), ZineZone.Wall, false, 391)); tab.name = "Tear tab ROOM TONIGHT"; FitCaption(tab, 1.7f, 1.2f);
            tab.Activated += delegate { StartRacePlan(new RacePlan { Course = c, Tonight = e }); };
            if (shut != null) tab.SetInteractable(false, "Another day"); else if (!RoomHost) tab.SetInteractable(false, "The host starts races");
            Place(tab, size, size.x - pad - .62f, size.y - pad - chipH, tab.Size);
            PosterFit(sheet, size, shut != null ? new[] { shut } : new[] { e.Title + " · " + e.Twist + (lack != null ? " · " + lack : ""), e.Title + " · " + (lack ?? e.Twist), lack ?? e.Twist }, ZineFont.BarlowBold, 1.3f, lack != null ? ZineTheme.StampRed : ZineTheme.Toner, x, size.y - pad - chipH + W(1.1f), w - .68f, TextAlignmentOptions.TopRight);
        }

        /// <summary>A place on RECORD 4 whose track is not made yet. It names nothing the game cannot fly.</summary>
        void PressRow(Transform sheet, Vector2 size, int index, float x, float y, float w, float h)
        {
            var strip = TornMesh.Attach(sheet, "Empty track strip", TornMesh.Get(new Vector2(w, h), 361 + index, ZineEdge.Torn, ZineTheme.OffShown), ZineMaterials.World, -.0015f, 1);
            strip.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f); float m = W(1.4f), line = Adv(1.9f) + Adv(1.35f);
            PosterFit(sheet, size, new[] { index == 1 ? "STILL AT THE PRESSING PLANT" : "THE DRUMMER HAS THE TAPE" }, ZineFont.Anton, 1.9f, ZineTheme.OffInk, x + m, y + (h - line) * .5f, w - m * 2f);
            PosterFit(sheet, size, new[] { index == 1 ? "somebody poured in too much glitter" : "nobody has seen the drummer" }, ZineFont.Marker, 1.35f, ZineTheme.OffInk, x + m, y + (h - line) * .5f + Adv(1.9f), w - m * 2f);
        }

        static string HeadlinerId(int record) { return record == 1 ? "conductor" : record == 2 ? "feedback" : "encore"; }
        static string Ordinal(int n) { return n + (n == 1 ? "ST" : n == 2 ? "ND" : n == 3 ? "RD" : "TH"); }

        void TrackRow(Transform sheet, Vector2 size, SkyjackCourse c, int index, float x, float y, float w, float h)
        {
            var profile = ProgressionRuntime.Service.Profile; bool open = RaceCareer.Open(c);
            var strip = TornMesh.Attach(sheet, "Track strip", TornMesh.Get(new Vector2(w, h), 361 + index, ZineEdge.Torn, open ? ZineTheme.PaperDarkShown : ZineTheme.OffShown), ZineMaterials.World, -.0015f, 1);
            strip.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            float m = W(.45f), artH = h - m * 2f, artW = artH * 1.5f; var ink = open ? ZineTheme.Toner : ZineTheme.OffInk;
            ArtStrip(sheet, size, WarpArt.Art("tracks", c.Id), x + m, y + m, new Vector2(artW, artH), c.Title, 364 + index, !open);
            float btnW = .29f, tx = x + m + artW + W(.9f), tw = w - artW - m * 2f - W(1.8f) - btnW, ty = y + m;
            PosterFit(sheet, size, new[] { c.Title, ShortTrack(c) }, ZineFont.Anton, 1.85f, ink, tx, ty, open ? tw : tw + btnW); ty += Adv(1.85f);
            if (!open)
            {
                float whyY = y + h - m - Adv(1.45f); PosterWrap(sheet, size, c.Tagline, ZineFont.Marker, 1.3f, ink, tx, ty, tw + btnW, whyY - ty); ty = whyY;
                string why = RaceCareer.Why(c);
                var stamp = ZineStamp.CreateScrap(sheet, why == "NOT IN THIS BUILD" ? "THIS TRACK IS MISSING" : why, ZineZone.Wall, 1.35f, 366 + index); float half = stamp.Box.x * .5f;
                stamp.transform.localPosition = new Vector3(-size.x * .5f + x + w - half - W(1.4f), size.y * .5f - y - h + W(2.1f), -.006f); stamp.transform.localRotation = Quaternion.Euler(0, 0, index % 2 == 0 ? -2.5f : 2f);
                return;
            }
            var tag = PosterFit(sheet, size, new[] { c.Tagline }, ZineFont.Marker, 1.15f, ink, tx, ty, tw); int comma = c.Tagline.LastIndexOf(',');
            if (comma > 0 && tag.GetPreferredValues(tag.text).x > tw) { ZineText.SetCap(tag, 1.15f, ZineTheme.WallDistance); ZineText.Set(tag, c.Tagline.Substring(0, comma)); tag.ForceMeshUpdate(); } // too long even when small: its first half
            ty += Adv(1.15f) + W(.2f);
            // Three stars, each with what it takes.
            int bits = profile.RaceStarBits(c.Id); float star = W(1.7f), cell = tw / 3f;
            string[] goal = { "TOP 3", "WIN", c.RaceGold > 0 ? Clock(c.RaceGold) : "GOLD" };
            for (int i = 0; i < 3; i++)
            {
                ZineStars.Row(sheet, size, tx + i * cell, ty, star, bits >> i & 1, 1);
                PosterFit(sheet, size, new[] { goal[i] }, ZineFont.BarlowBold, 1.2f, ink, tx + i * cell + star + W(.3f), ty + W(.25f), cell - star - W(.4f));
            }
            ty += star + W(.35f);
            double race = profile.RaceSeconds(c.Id), lap = profile.RaceLap(c.Id), trial = profile.TrialLap(c.Id);
            string best = race > 0 ? "RACE " + Clock(race) + " · LAP " + LapClock(lap) : "NOT RACED YET";
            if (trial > 0) best += " · TRIAL " + Clock(trial) + TrialMedal(c);
            var friend = SpeedTapes.FriendBest(c.Id); // TAPES: the lap a friend left you
            if (friend != null) best = (trial > 0 ? "TRIAL " + LapClock(trial) + TrialMedal(c) : lap > 0 ? "LAP " + LapClock(lap) : "NO LAP YET") + " · " + friend.name.ToUpperInvariant() + " " + LapClock(friend.seconds);
            string lack = InRoomUi ? SpeedRoomRaces.LackLine(c) : null; // before the start, not after it
            if (lack != null) PosterFit(sheet, size, new[] { lack + ", SO THEY WATCH", lack }, ZineFont.BarlowBold, 1.2f, ZineTheme.StampRed, tx, ty, tw);
            else PosterFit(sheet, size, new[] { best, race > 0 ? "RACE " + Clock(race) + " · LAP " + LapClock(trial > 0 && trial < lap ? trial : lap) : best }, ZineFont.BarlowSemiBold, 1.15f, ink, tx, ty, tw);

            float bh = (h - m * 2f - W(.6f)) * .5f, bx = x + w - m - btnW;
            var go = Track(ZineTearTab.Create(sheet, "RACE", new Vector2(btnW, bh), ZineZone.Wall, false, 370 + index)); go.name = "Race " + c.Id;
            go.Activated += delegate { StartRacePlan(RacePlan.Race(c)); };
            Place(go, size, bx, y + m, go.Size);
            var clock = Track(ZineChip.Create(sheet, "TIME TRIAL", new Vector2(btnW, bh), ZineZone.Wall, 380 + index)); clock.name = "Trial " + c.Id;
            FitCaption(clock, ZineTheme.MenuText, 1.1f);
            clock.Activated += delegate { StartRacePlan(RacePlan.TimeTrial(c)); };
            Place(clock, size, bx, y + m + bh + W(.6f), clock.Size);
            if (InRoomUi) { if (!RoomHost) go.SetInteractable(false, "The host starts races"); clock.SetInteractable(false, "Alone only"); }
        }

        static string TrialMedal(SkyjackCourse c) { string m = SkyjackRun.MedalName(SkyjackRun.HeldMedals(c, ProgressionRuntime.Service.Profile)); return m.Length > 0 ? " " + m : ""; }
    }
}
#endif
