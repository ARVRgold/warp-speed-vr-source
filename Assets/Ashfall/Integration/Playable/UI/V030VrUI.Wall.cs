#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Warp Speed 0.3.0: the home wall (spec Figure 4). A gaffer banner across the top (your TOUR level and the next thing to
    /// earn, TONIGHT, a rival with something to say), four posters under it (THE PIT, RECORDS, THE CIRCUIT with QUICK MATCH, PLAY WITH FRIENDS)
    /// and a row of stickers. Whoever is new finds level 0 in the middle, lit, and the rest one step back (V051VrUI.FirstStart.cs). The pages behind the posters are views of the same wall, so BACK is always one tap.
    /// </summary>
    public sealed partial class R23VrUI
    {
        enum WallView { Wall, Comfort, Picks, Records, Circuit, Jacket, Toybox, Mixtape, Race, Rack, Pit, Wanted, PitDone, RoomShut }
        WallView wallView;

        const float WallWidth = 2.58f, WallTop = .66f, BannerHeight = .30f, WallGap = .03f, PosterHeight = .90f; // about 66 x 41 degrees
        const float SheetHeight = 1.42f, SheetDrop = 2.5f; // the pages behind the posters

        void ShowWall(WallView view) { wallView = view; if (Page == R23UiPage.Ready) Build(); }
        void WallHome() { ShowWall(WallView.Wall); }

        /// <summary>The page behind a poster, or false for the wall itself.</summary>
        bool BuildWallView()
        {
            if (!SpeedComfort.Asked && !ProgressionRuntime.Service.UnlockAll) wallView = WallView.Comfort;
            else if (wallView == WallView.Comfort) wallView = WallView.Wall;
            if (wallView != WallView.Comfort && Speed.Pit.PitCareer.Waiting) { Speed.Pit.PitCareer.Shown(); wallView = WallView.PitDone; }
            if (wallView == WallView.Wall && pickTaken == null && newGuns.Count > 0) { pickTaken = newGuns.Dequeue(); wallView = WallView.Picks; } // 0.4.1: a gun a level brought: try it
            if (wallView == WallView.Wall && !picksLater && ProgressionRuntime.PicksOwed > 0) wallView = WallView.Picks;
            if (wallView == WallView.Picks && ProgressionRuntime.PicksOwed <= 0 && pickTaken == null) wallView = WallView.Wall;
            switch (wallView)
            {
                case WallView.Comfort: BuildComfortSheet(); return true;
                case WallView.Picks: BuildPickSheet(); return true;
                case WallView.Records: BuildRecordsSheet(); return true;
                case WallView.Circuit: BuildCircuitSheet(); return true;
                case WallView.Jacket: BuildJacketSheet(); return true;
                case WallView.Toybox: BuildToyboxSheet(); return true;
                case WallView.Mixtape: BuildMixtapeSheet(); return true;
                case WallView.Race: BuildRaceQuestion(); return true;
                case WallView.Rack: BuildRackSheet(); return true;
                case WallView.Pit: BuildPitSheet(); return true;
                case WallView.Wanted: BuildWantedSheet(); return true;
                case WallView.PitDone: BuildPitDone(); return true;
                case WallView.RoomShut: BuildRoomClosed(); return true;
            }
            return false;
        }

        void BuildHomeWall()
        {
            title.text = "";
            homeWall = zineWall = Child(panel, "V030 home wall");
            homeScale = HomeScale(); homeLift = HomeLift();
            homeWall.localPosition = new Vector3(0, homeLift, -.01f);
            homeWall.localScale = Vector3.one * homeScale;
            float y = WallTop, left = -WallWidth * .5f;
            BuildTourBanner(new Vector3(0, y, 0), new Vector2(WallWidth, BannerHeight));
            y -= BannerHeight + WallGap;
            bool first = Speed.Pit.PitCareer.Newcomer; float pit = first ? FirstPit : .74f, records = .46f, friends = .50f, circuit = WallWidth - pit - records - friends - WallGap * 3f, x = left;
            if (!first) { BuildPitPoster(new Vector3(x + pit * .5f, y, 0), new Vector2(pit, PosterHeight)); x += pit + WallGap; }
            BuildRecordsPoster(new Vector3(x + records * .5f, y, 0), new Vector2(records, PosterHeight)); x += records + WallGap;
            if (first) { BuildFriendsPoster(new Vector3(x + friends * .5f, y, 0), new Vector2(friends, PosterHeight)); x += friends + WallGap; BuildPitPoster(new Vector3(x + pit * .5f, y, 0), new Vector2(pit, PosterHeight)); x += pit + WallGap; }
            BuildCircuitPoster(new Vector3(x + circuit * .5f, y, 0), new Vector2(circuit, PosterHeight)); x += circuit + WallGap;
            if (!first) BuildFriendsPoster(new Vector3(x + friends * .5f, y, 0), new Vector2(friends, PosterHeight));
            y -= PosterHeight + WallGap + W(.1f);
            BuildHomeStickers(left, y); if (first) StepBack();
            LayerHomeWall();
        }

        // ---------------------------------------------------------------- shared drawing

        /// <summary>A print filling a strip at paper brightness (cropped, never stretched); a toner block with a marker word until the art exists.</summary>
        void ArtStrip(Transform poster, Vector2 size, Texture picture, float x, float y, Vector2 strip, string word, int seed, bool gray = false, float dim = 1f)
        {
            var at = new Vector3(-size.x * .5f + x + strip.x * .5f, size.y * .5f - y - strip.y * .5f, -.002f);
            if (picture != null)
            {
                var m = ZineMaterials.Photo(picture, gray ? 1f : 0f);
                float shown = ZineTheme.PaperBrightness * dim; m.color = new Color(shown, shown, shown, 1f);
                float pa = picture.width / (float)picture.height, ca = strip.x / strip.y;
                if (pa > ca) { m.mainTextureScale = new Vector2(ca / pa, 1); m.mainTextureOffset = new Vector2((1 - ca / pa) * .5f, 0); }
                else { m.mainTextureScale = new Vector2(1, pa / ca); m.mainTextureOffset = new Vector2(0, (1 - pa / ca) * .5f); }
                var print = TornMesh.Attach(poster, "Print " + word, TornMesh.Get(strip, 0, ZineEdge.Clean, Color.white), m, -.002f, 1); print.transform.localPosition = at; TornMesh.Owns(print, m);
                return;
            }
            var block = TornMesh.Attach(poster, "Print block " + word, TornMesh.Get(strip, seed, ZineEdge.Clean, ZineTheme.Toner), ZineMaterials.World, -.002f, 1);
            block.transform.localPosition = at;
            var text = ZineText.Create(block.transform, "Block word", word, ZineFont.Marker, 1.4f, ZineTheme.WallDistance, ZineTheme.Pink, strip.x * .92f);
            text.transform.localPosition = new Vector3(0, 0, -.002f);
        }

        /// <summary>A scrap of paper with a name on it, taped over the lower edge of a print. x, y: its centre, from the poster's top left.</summary>
        void NameScrap(Transform poster, Vector2 size, string[] wordings, float x, float y, float most, int seed, float tilt, ZineFont font = ZineFont.Anton, float cap = 1.4f, bool faded = false)
        {
            var root = Child(poster, "Scrap " + wordings[0]); float h = W(cap + 1.1f);
            var box = new Vector2(most, h);
            var text = PosterFit(root, box, wordings, font, cap, font == ZineFont.Marker ? ZineTheme.Pink : ZineTheme.Toner, W(.4f), W(.5f), most - W(.8f), TextAlignmentOptions.Top);
            box.x = Mathf.Min(most, text.GetPreferredValues(text.text).x + W(1.4f));
            text.transform.localPosition = new Vector3(0, text.transform.localPosition.y, -.002f);
            TornMesh.Sheet(root, "Scrap paper", box, seed, ZineEdge.Torn, faded ? ZineTheme.Lit(ZineTheme.Faded) : font == ZineFont.Marker ? ZineTheme.PaperDarkShown : ZineTheme.Lit(ZineTheme.Gold), ZineMaterials.World, .0012f);
            root.localPosition = new Vector3(-size.x * .5f + x, size.y * .5f - y, -.0055f); root.localRotation = Quaternion.Euler(0, 0, tilt);
        }

        /// <summary>The whole poster (or a part of it) answers the laser with a marker ring; buttons on it sit in front and win.</summary>
        ZineWallPoster PosterTarget(Transform poster, Vector2 size, string name, float x, float y, Vector2 area, int seed, Action tap)
        {
            var t = Track(ZineWallPoster.Create(poster, name, area, seed));
            t.transform.localPosition = new Vector3(-size.x * .5f + x + area.x * .5f, size.y * .5f - y - area.y * .5f, -.001f);
            t.Activated += tap;
            return t;
        }

        static string Clock(double seconds)
        {
            if (!(seconds > 0)) return "--";
            int minutes = (int)(seconds / 60); double rest = seconds - minutes * 60;
            return minutes + ":" + rest.ToString("00.0", CultureInfo.InvariantCulture);
        }
        static string LapClock(double seconds) { return seconds > 0 ? Clock(seconds) : "--"; }

        // ---------------------------------------------------------------- RECORDS poster

        void BuildRecordsPoster(Vector3 top, Vector2 size)
        {
            var p = Poster("Records poster", top, size, ZineTheme.PaperShown, 31);
            var profile = ProgressionRuntime.Service.Profile;
            var next = NextRace();
            float pad = W(1.0f), inner = size.x - pad * 2f, y = pad, tabH = W(4.2f);
            float star = W(1.5f); string total = RaceCareer.Stars.ToString(CultureInfo.InvariantCulture);
            PosterFit(p, size, new[] { "RECORDS" }, ZineFont.Anton, 2.4f, ZineTheme.Toner, pad, y, inner - star - W(1.2f + .75f * total.Length));
            PosterText(p, size, total, ZineFont.Anton, 1.55f, ZineTheme.Pink, size.x - pad - .16f - star - W(.3f), y + W(.4f), .16f, TextAlignmentOptions.TopRight);
            ZineStars.Row(p, size, size.x - pad - star, y + W(.5f), star, 1, 1);
            y += Adv(2.5f);
            float rows = Adv(1.35f) * 3f + Adv(1.25f), art = size.y - pad * 2f - tabH - W(.8f) - (y - pad) - rows - W(.7f);
            ArtStrip(p, size, WarpArt.Art("tracks", next.Id), pad, y, new Vector2(inner, art), next.Title, 32); y += art + W(.7f);
            int record = next.Record;
            var tracks = SkyjackCourses.Of(record);
            for (int i = 0; i < SkyjackCourses.PerRecord; i++)
            {
                if (i >= tracks.Length) { PosterFit(p, size, new[] { "BEING PRESSED" }, ZineFont.BarlowBold, 1.35f, ZineTheme.Hex(0x5A544B), pad, y, inner); y += Adv(1.35f); continue; }
                var c = tracks[i]; bool open = RaceCareer.Open(c); float s = W(1.05f), sw = ZineStars.Step(s) * 3f;
                PosterFit(p, size, new[] { ShortTrack(c) }, ZineFont.BarlowBold, 1.35f, c == next ? ZineTheme.Pink : open ? ZineTheme.Toner : ZineTheme.Hex(0x5A544B), pad, y, inner - sw - W(.2f));
                if (c.Installed) ZineStars.Row(p, size, size.x - pad - sw, y - W(.05f), s, profile.RaceStarBits(c.Id));
                y += Adv(1.35f);
            }
            string later = record < SkyjackCourses.Records.Length ? (record + 1) + " · " + SkyjackCourses.Records[record] + (RaceCareer.RecordOpen(record + 1) ? "" : ": " + RaceCareer.RecordStars[record] + " STARS OR LEVEL " + RaceCareer.RecordLevels[record]) : "ALL FOUR RECORDS";
            PosterFit(p, size, new[] { later, record < SkyjackCourses.Records.Length ? "NEXT: " + SkyjackCourses.Records[record] : later }, ZineFont.BarlowSemiBold, 1.1f, ZineTheme.Toner, pad, y + W(.1f), inner);
            PosterTarget(p, size, "Records", 0, 0, new Vector2(size.x, size.y - pad - tabH - W(.4f)), 33, delegate { recordShown = record; ShowWall(WallView.Records); });
            float edge = pad - W(.6f), go = size.x - edge * 2f; // 0.4.1: no gun on the cards any more, it is on SWAP GUN below the posters
            var race = Track(ZineTearTab.Create(p, "RACE", new Vector2(go, tabH), ZineZone.Wall, false, 34));
            race.Activated += delegate { StartRacePlan(RacePlan.Race(next)); };
            if (InRoomUi) race.SetInteractable(false, "Race from the room's flyer");
            Place(race, size, edge, size.y - pad - tabH, race.Size);
        }

        static string ShortTrack(SkyjackCourse c) { return c.Title; }

        /// <summary>What RACE starts: the track you raced last, or the newest open one you have not finished.</summary>
        static SkyjackCourse NextRace()
        {
            var last = SkyjackCourses.Selected; var p = ProgressionRuntime.Service.Profile;
            if (!RaceCareer.Open(last)) last = SkyjackCourses.All[0];
            if (!p.RaceFinished(last.Id)) return last;
            var next = RaceCareer.NextOpen(last);
            return next != null && !p.RaceFinished(next.Id) ? next : last;
        }

        void StartRacePlan(RacePlan plan)
        {
            var loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>();
            if (loop == null || plan == null) return;
            wallView = WallView.Wall;
            if (plan.Cup == null && plan.Duel < 0) SkyjackCourses.Selected = plan.Course;
            loop.StartRace(plan);
        }

        // ---------------------------------------------------------------- THE CIRCUIT poster: the shows, and QUICK MATCH

        /// <summary>0.5.1: one poster, two halves. Left the shows: stars (and XP), which open the next stage. Right, on dark paper, QUICK MATCH: your own rules; it pays XP like any match, but no stars.</summary>
        void BuildCircuitPoster(Vector3 top, Vector2 size)
        {
            var p = Poster("Circuit poster", top, size, ZineTheme.PaperShown, 35);
            var next = SpeedGigs.Next(); var shown = next ?? SpeedGigs.All[0];
            float pad = W(1.0f), inner = size.x - pad * 2f, y = pad, tabH = W(4.2f), middle = W(1.9f), half = (inner - middle) * .5f, rx = pad + half + middle, big = W(1.5f);
            PosterFit(p, size, new[] { "THE CIRCUIT" }, ZineFont.Anton, 2.9f, ZineTheme.Toner, pad, y, inner * .6f);
            PosterFit(p, size, new[] { SpeedGigs.Stars + " / 36" }, ZineFont.Anton, 1.55f, ZineTheme.Pink, size.x - pad - big - W(6.3f), y + W(.6f), W(6f), TextAlignmentOptions.TopRight); ZineStars.Row(p, size, size.x - pad - big, y + W(.7f), big, 1, 1); y += Adv(2.9f);
            var dark = new Vector2(half + W(1.5f), size.y - y - W(.35f)); TornMesh.Attach(p, "Quick half", TornMesh.Get(dark, 40, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0013f, 1).transform.localPosition = new Vector3(-size.x * .5f + rx - W(.75f) + dark.x * .5f, size.y * .5f - y - dark.y * .5f, -.0013f); y += W(.55f);

            // The shows.
            float ly = y; PosterFit(p, size, new[] { "THE SHOWS" }, ZineFont.Anton, 1.8f, ZineTheme.Toner, pad, ly, half); ly += Adv(1.8f);
            PosterFit(p, size, new[] { "STARS AND XP" }, ZineFont.BarlowBold, 1.35f, ZineTheme.Pink, pad, ly, half); ly += Adv(1.35f) + W(.1f);
            int top1 = 1; for (int tier = 2; tier <= 4; tier++) if (SpeedGigs.TierOpen(tier)) top1 = tier; int from = Mathf.Min(top1, 3); float rows = Adv(1.35f) * 2f, art = size.y - pad - tabH - W(.6f) - rows - W(1.1f) - ly; // the stage you play on, and the one that opens next
            ArtStrip(p, size, GigPicture(shown), pad, ly, new Vector2(half, art), shown.Title, 36); NameScrap(p, size, new[] { shown.Title }, pad + half * .5f, ly + art - W(.5f), half * .98f, 37, 2.4f); ly += art + W(1.1f);
            for (int tier = from; tier <= from + 1; tier++)
            {
                bool open = SpeedGigs.TierOpen(tier); string stage = SpeedGigs.Tiers[tier - 1], stamp = ProgressionRuntime.LockStamp("circuit:" + tier) ?? "LOCKED"; float s = W(1.15f);
                PosterFit(p, size, open ? new[] { stage + " " + SpeedGigs.TierStars(tier) + "/9" } : new[] { stage + ": " + stamp, stage + ": " + stamp.Replace("LEVEL ", "LV ") }, ZineFont.BarlowBold, 1.35f, open ? ZineTheme.Toner : ZineTheme.StampRed, pad, ly, half - (open && size.x > .75f ? s * 1.2f : 0f));
                if (open && size.x > .75f) ZineStars.Row(p, size, pad + half - s, ly, s, SpeedGigs.TierStars(tier) > 0 ? 1 : 0, 1);
                ly += Adv(1.35f);
            }
            PosterTarget(p, size, "Circuit", 0, 0, new Vector2(rx - W(1.0f), size.y - pad - tabH - W(.4f)), 38, delegate { gigShown = null; quickShown = false; ShowWall(WallView.Circuit); });
            var play = Track(ZineTearTab.Create(p, "PLAY SHOW", new Vector2(half + W(.6f), tabH), ZineZone.Wall, false, 39)); FitCaption(play, 2.0f, 1.3f);
            if (next != null) play.Activated += delegate { StartGig(next); };
            if (next == null || InRoomUi) play.SetInteractable(false, InRoomUi ? "Shows are for one: leave the room first" : "Not in this build yet");
            Place(play, size, pad - W(.4f), size.y - pad - tabH, play.Size);

            QuickPoster(p, size, rx, y, half, size.y - pad);
        }

        /// <summary>The loop answers this (SpeedGigRun).</summary>
        public event Action<SpeedGig> GigRequested;
        void StartGig(SpeedGig gig) { wallView = WallView.Wall; if (GigRequested != null) GigRequested(gig); }

        /// <summary>QUICK MATCH on the poster: what it is, the map and mode that wait, YOUR RULES (the page's right half, where all of it is changed) and PLAY NOW.</summary>
        void QuickPoster(Transform p, Vector2 size, float x, float y, float w, float low)
        {
            OwnMapBack(); float tabH = W(4.2f), chipH = W(3.3f); var option = mapSelection.Selected; string mode = PresetLabel(DisplayMatchRules.PresetId), place = (option == null ? map : Clean(option.Label, 28)).ToUpperInvariant(); Texture photo = option == null ? null : string.IsNullOrEmpty(option.ThumbnailResource) ? WarpArt.Map(option.Id) : Resources.Load<Texture2D>(option.ThumbnailResource);
            float top = y; PosterFit(p, size, new[] { "QUICK MATCH" }, ZineFont.Anton, 1.8f, ZineTheme.Gold, x, y, w); y += Adv(1.8f); PosterFit(p, size, new[] { "JUST FOR FUN" }, ZineFont.BarlowBold, 1.35f, ZineTheme.Pink, x, y, w); y += Adv(1.35f) + W(.1f);
            float rules = low - tabH - W(.6f) - chipH, art = rules - W(.5f) - Adv(1.2f) - W(1.1f) - y; ArtStrip(p, size, photo, x, y, new Vector2(w, art), place, 42); NameScrap(p, size, mode == "TEAM DEATHMATCH" ? new[] { mode, "TEAM MATCH" } : new[] { mode }, x + w * .5f, y + art - W(.5f), w, 43, -2f, ZineFont.Anton, 1.35f); y += art + W(1.1f);
            PosterFit(p, size, new[] { place }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.PaperShown, x, y, w); Action page = delegate { quickShown = true; ShowWall(WallView.Circuit); }; PosterTarget(p, size, "Quick match", x - W(.5f), top - W(.3f), new Vector2(w + W(1.0f), rules - W(.3f) - top + W(.3f)), 44, page);
            var own = Track(ZineChip.Create(p, Speed.Pit.PitCareer.Newcomer ? "RULES" : "YOUR RULES", new Vector2(w, chipH), ZineZone.Wall, 48)); own.name = "Chip OWN RULES"; FitCaption(own, ZineTheme.MenuText, 1.1f); own.Activated += page; Place(own, size, x, rules, own.Size); QuickPlay(p, size, x, low - tabH, w, tabH);
        }

        void QuickPlay(Transform p, Vector2 size, float x, float y, float w, float tabH)
        {
            string says = LanMapHostOnly ? "WAIT FOR HOST" : InRoomUi ? StartActionLabel + "" : "PLAY NOW"; var play = Track(ZineTearTab.Create(p, says, new Vector2(w, tabH), ZineZone.Wall, false, 49)); FitCaption(play, 2.0f, 1.2f);
            play.Activated += PlayQuickMatch;
            if (!CanStartSelectedMatch) play.SetInteractable(false, LanMapHostOnly ? "The host starts the match" : SelectedMapId == null ? "Pick a map first" : "Not ready yet");
            Place(play, size, x, y, play.Size);
        }

        /// <summary>QUICK MATCH on THE CIRCUIT's page (x, y: its top left; low: its bottom edge): the map, the mode, the rules, PLAY NOW, each its own button.</summary>
        void QuickHalf(Transform p, Vector2 size, float x, float y, float w, float low, Color ink)
        {
            OwnMapBack();
            var rules = DisplayMatchRules; float tabH = W(TearDeg), chipH = W(3.5f);
            PosterFit(p, size, new[] { "QUICK MATCH" }, ZineFont.Anton, 2.3f, ZineTheme.Gold, x, y, w); y += Adv(2.3f);
            PosterFit(p, size, new[] { "JUST FOR FUN" }, ZineFont.BarlowBold, 1.35f, ZineTheme.Pink, x, y, w); y += Adv(1.35f) + W(.3f); float talk = Adv(1.35f) * 3f; PosterWrap(p, size, "Your own rules. Pays XP. Stars come from the shows.", ZineFont.Marker, 1.35f, ink, x, y, w, talk); y += talk + W(.4f); float stickerH = W(3.5f);

            // The map postcard (tap: pick a map), under it the MODE (tap: next mode).
            var option = mapSelection.Selected;
            string mapLabel = (option == null ? map : Clean(option.Label, 28)).ToUpperInvariant();
            Texture photo = option == null ? null : string.IsNullOrEmpty(option.ThumbnailResource) ? WarpArt.Map(option.Id) : Resources.Load<Texture2D>(option.ThumbnailResource);
            var photoSize = new Vector2(w, low - y - tabH - chipH - stickerH - W(2.4f) - Adv(1.2f));
            var card = Track(ZinePhotoCard.Create(p, mapLabel, photo, null, photoSize, ZineZone.Wall, null, 42));
            card.name = "Quick match map";
            if (photo != null) { card.FitPhoto(new Rect(0, 0, 1, 1), false); card.SetRestHalftone(0f); card.SetScreen(.22f); }
            card.Activated += OpenMaps;
            if (LanMapHostOnly) card.SetInteractable(false, "The host picks the map");
            Place(card, size, x, y, photoSize);
            string modeName = PresetLabel(rules.PresetId); var stickerSize = new Vector2(w * (modeName.Length > 12 ? 1f : .84f), stickerH);
            var mode = Track(ZineSticker.Create(p, modeName, stickerSize, ZineZone.Wall, ZineTheme.Gold, "NEXT", 43));
            mode.name = "Sticker MODE";
            FitCaption(mode, 1.6f, 1.0f);
            mode.Activated += delegate { CycleMatchRule("mode"); Build(); };
            if (LanMapHostOnly || MatchRulesLocked) mode.SetInteractable(false, LanMapHostOnly ? "The host picks the mode" : "A match is running");
            Place(mode, size, x + (w - stickerSize.x) * .5f, y + photoSize.y + W(.3f), stickerSize, -.009f);
            mode.transform.localRotation = Quaternion.Euler(0, 0, -1.6f);
            y += photoSize.y + stickerH + W(1.2f);
            string where = InRoomUi ? "IN YOUR ROOM" : LanMapHostOnly ? "HOST PICKS" : null;
            var words = new List<string>(); foreach (var line in QuickMatchRulesLines(rules)) { if (where != null) words.Add(where + " · " + line.ToUpperInvariant()); words.Add(line.ToUpperInvariant()); }
            if (words.Count == 0) words.Add(where ?? "NO LIMITS");
            PosterFit(p, size, words.ToArray(), ZineFont.BarlowSemiBold, 1.2f, ink, x, y, w); y += Adv(1.2f) + W(.1f);

            var rulesChip = Track(ZineChip.Create(p, "YOUR RULES", new Vector2(w, chipH), ZineZone.Wall, 48)); rulesChip.name = "Chip RULES"; FitCaption(rulesChip, ZineTheme.MenuText, 1.05f); // 0.4.1: one place for the gun: SWAP GUN below the posters
            rulesChip.Activated += OpenMatchRules;
            if (LanMapHostOnly) rulesChip.SetInteractable(false, "The host sets the rules");
            Place(rulesChip, size, x, y, rulesChip.Size);

            QuickPlay(p, size, x, low - tabH, w, tabH);
        }

        /// <summary>PLAY NOW: the poster's map, mode, rules and kit, no further page.</summary>
        void PlayQuickMatch()
        {
            if (ShouldShowPreMatchKit()) LaunchWithSelectedLoadout(SpeedStartingLoadout.Enabled);
            else RequestMatchStart();
        }

        // ---------------------------------------------------------------- PLAY WITH FRIENDS poster

        void BuildFriendsPoster(Vector3 top, Vector2 size)
        {
            var p = Poster("Friends poster", top, size, ZineTheme.PaperShown, 51);
            float pad = W(1.0f), inner = size.x - pad * 2f, y = pad, tabH = W(4.2f), chipH = W(3.5f), gap = W(.5f), edge = pad - W(.7f), chipW = (size.x - edge * 2f - gap) * .5f;
            PosterText(p, size, "PLAY WITH", ZineFont.Anton, 1.5f, ZineTheme.Toner, pad, y, inner); y += Adv(1.5f);
            PosterText(p, size, "FRIENDS", ZineFont.Anton, 2.5f, ZineTheme.Toner, pad, y, inner); y += Adv(2.5f) + W(.2f);
            var news = FriendNews();
            float art = size.y - pad * 2f - (y - pad) - Adv(1.2f) - tabH - chipH - W(2.6f);
            ArtStrip(p, size, WarpArt.Art("modes", "mixtape"), pad, y, new Vector2(inner, art), "MIXTAPE", 52);
            NameScrap(p, size, new[] { news.Key }, size.x * .5f, y + art - W(.3f), size.x + W(.5f), 56, -1.8f, ZineFont.Marker); y += art + W(1.2f);
            PosterFit(p, size, new[] { news.Value }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad, y, inner, TextAlignmentOptions.Top);
            float row = size.y - pad - tabH - W(.7f) - chipH;
            var make = Track(ZineChip.Create(p, "HOST", new Vector2(chipW, chipH), ZineZone.Wall, 53));
            make.Activated += delegate { friendsOpen = true; if (titleRoot != null) titleRoot.gameObject.SetActive(false); MakeFriendRoom(); };
            Place(make, size, edge, row, make.Size);
            var join = Track(ZineChip.Create(p, "JOIN", new Vector2(chipW, chipH), ZineZone.Wall, 54));
            join.Activated += OpenFriends;
            Place(join, size, edge + chipW + gap, row, join.Size);
            var mix = Track(ZineTearTab.Create(p, "MIXTAPE", new Vector2(inner, tabH), ZineZone.Wall, false, 55));
            mix.Activated += delegate { ShowWall(WallView.Mixtape); };
            Place(mix, size, pad, size.y - pad - tabH, mix.Size);
        }

        /// <summary>The reigning MIXTAPE champion, a friend's ghost to beat, or how rooms work.</summary>
        KeyValuePair<string, string> FriendNews()
        {
            var p = ProgressionRuntime.Service.Profile;
            string ghost = p.Note("ghost_news"), champion = p.Note("champion");
            if (!string.IsNullOrEmpty(ghost)) { int cut = ghost.IndexOf('|'); if (cut > 0) return new KeyValuePair<string, string>(ghost.Substring(0, cut), ghost.Substring(cut + 1)); }
            if (!string.IsNullOrEmpty(champion)) return new KeyValuePair<string, string>("Champion: " + champion, "UNTIL THE NEXT TAPE");
            return new KeyValuePair<string, string>("Louder together", "ROOM CODES OR WI-FI");
        }

        // ---------------------------------------------------------------- the sticker row

        void BuildHomeStickers(float left, float top)
        {
            var row = Child(homeWall, "Home stickers"); row.localPosition = Vector3.zero;
            // 0.4.1 ("you can have one place to swap your gun"): SWAP GUN, with the gun you carry on it. The pause page and the results open the same rack.
            var names = new List<string> { "SWAP GUN", "GEAR", "JACKET", "STATS", "TOYBOX", "SETTINGS" };
            var taps = new List<Action> { delegate { OpenRack(RackFrom.Home); }, OpenWeapons, delegate { ShowWall(WallView.Jacket); }, OpenStats, delegate { ShowWall(WallView.Toybox); }, OpenSettings };
            float gap = W(.6f), chipH = W(3.5f), wide = 1.8f, unit = (WallWidth - gap * (names.Count - 1)) / (names.Count - 1 + wide), at = left;
            for (int i = 0; i < names.Count; i++)
            {
                bool gun = i == 0; float w = gun ? unit * wide : unit;
                var chip = Track(ZineChip.Create(row, names[i], new Vector2(w, chipH), ZineZone.Wall, 71 + i));
                chip.Activated += taps[i];
                chip.transform.localPosition = new Vector3(at + w * .5f, top - chipH * .5f, -.004f); at += w + gap;
                if (gun) { chip.name = "Chip RACK"; GunBeside(chip, SpeedStartingLoadout.Primary, w, chipH); } else FitCaption(chip, ZineTheme.MenuText, 1.05f);
                chip.transform.localRotation = Quaternion.Euler(0, 0, (i % 2 == 0 ? 1f : -1.2f));
                if (names[i] == "GEAR" && AnythingNew()) NewDot(chip, w, chipH);
            }
        }

        /// <summary>Something in GEAR has not been looked at yet.</summary>
        static bool AnythingNew()
        {
            var s = ProgressionRuntime.Service;
            foreach (var id in s.Profile.UnlockedIds)
            {
                if (!s.IsNew(id)) continue;
                if (id.StartsWith("gun:", StringComparison.Ordinal) || id.StartsWith("melee:", StringComparison.Ordinal) || id.StartsWith("grenade:", StringComparison.Ordinal)
                    || id.StartsWith("glider:", StringComparison.Ordinal) || id.StartsWith("outfit:", StringComparison.Ordinal)) return true;
            }
            return false;
        }
        static void NewDot(ZineChip chip, float w, float h)
        {
            var s = ZineStamp.Create(chip.transform, "NEW", ZineZone.Wall, 1.1f, 81, ZineTheme.Pink);
            s.transform.localPosition = new Vector3(w * .33f, h * .22f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, 8f);
        }
    }

    /// <summary>A whole poster as one pointable target: lifts and gets the pink marker ring on hover.</summary>
    public sealed class ZineWallPoster : ZineControl
    {
        ZineMarkerRing ring; ZineControl[] own; float ringT, seenAt = -9f; const float Hold = .25f; /* .16 was hardly longer than one tremble of a hand on the gap */

        public static ZineWallPoster Create(Transform parent, string name, Vector2 size, int seed)
        {
            var go = new GameObject("Poster target " + name);
            go.layer = parent.gameObject.layer;
            go.transform.SetParent(parent, false);
            var p = go.AddComponent<ZineWallPoster>();
            p.Size = size; p.Zone = ZineZone.Wall; p.Seed = seed;
            p.BuildFace();
            p.ring = new ZineMarkerRing(p.face, new Vector2(size.x * .5f + ZineTheme.Deg(.9f, ZineZone.Wall), size.y * .5f + ZineTheme.Deg(.9f, ZineZone.Wall)),
                ZineTheme.Deg(.35f, ZineZone.Wall), -.003f, seed, ZineTheme.Pink);
            return p;
        }

        protected override void Apply() { }
        /// <summary>0.5.1: the ring stays while the laser is anywhere on the poster, its buttons included, and a moment longer: a gap between two posters or an unsteady hand no longer wipes it and draws it again from the start.</summary>
        protected override void Animate()
        {
            if (ring == null) return; if (own == null) own = Array.FindAll(transform.parent != null ? transform.parent.GetComponentsInChildren<ZineControl>(true) : new ZineControl[0], c => Mathf.Abs(transform.InverseTransformPoint(c.transform.position).x) <= Size.x * .5f); // a poster of two halves has two rings
            foreach (var c in own) if (c != null && (c.State == ZineState.Hover || c.State == ZineState.Pressed)) { seenAt = Time.unscaledTime; break; }
            bool on = Time.unscaledTime - seenAt < Hold; ringT = ZineFeedback.ReduceMotion ? on ? 1f : 0f : Mathf.MoveTowards(ringT, on ? 1f : 0f, Time.unscaledDeltaTime / ZineTheme.HoverDraw); ring.Draw(State == ZineState.Chosen ? 1f : Mathf.Max(ringT, hoverT > .999f ? 1f : 0f));
        }
        void OnDestroy() { if (ring != null) ring.Destroy(); }
    }
}
#endif
