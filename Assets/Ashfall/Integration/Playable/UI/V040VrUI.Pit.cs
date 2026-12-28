#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>THE PIT on the wall: its poster, first on the wall, and behind it all ten levels at once. What is known
    /// about a player's trips comes from Speed/Pit/PitCareer.cs; this file only draws it.</summary>
    public sealed partial class R23VrUI
    {
        int pitFloor = -1, pitLevel = -1; bool pitSure;
        /// <summary>For captures and tests.</summary>
        public void OpenPit(int floor) { PitShow(floor); if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Pit); }
        void PitShow(int floor) { pitFloor = floor; pitLevel = -1; pitSure = false; }

        /// <summary>Down we go: alone at once, in a room with everybody (StartPit asks the room by itself).</summary>
        void GoDown(int floor, int level, bool fromTheTop)
        {
            var loop = UnityEngine.Object.FindAnyObjectByType<R23PlayableLoop>(); if (loop == null) return; wallView = WallView.Wall; pitSure = false; loop.StartPit(floor == PitCareer.PartyRow ? PitCareer.PartyTrip(level) : PitCareer.Trip(floor, level, fromTheTop));
        }
        static readonly string[] pitLevels = { "EASY", "MEDIUM", "HARD", "NIGHTMARE" };

        // ---------------------------------------------------------------- the poster

        void BuildPitPoster(Vector3 top, Vector2 size)
        {
            if (PitCareer.Newcomer) { BuildFirstPoster(top, size); return; }
            var p = Poster("Pit poster", top, size, ZineTheme.PaperShown, 611); int now = PitCareer.Current; var floor = PitCareer.Floor(now); var point = PitCareer.Point(now); var profile = ProgressionRuntime.Service.Profile; bool beaten = profile.PitBeaten(floor.Slug);
            float pad = W(1.0f), inner = size.x - pad * 2f, y = pad, tabH = W(4.2f), big = W(1.5f); string total = profile.AllPitStars + " / " + PitFloors.All.Length * 3; PosterText(p, size, "THE PIT", ZineFont.Anton, 2.9f, ZineTheme.Toner, pad, y, inner * .6f); PosterFit(p, size, new[] { total }, ZineFont.Anton, 1.55f, ZineTheme.Pink, size.x - pad - big - W(6.3f), y + W(.6f), W(6f), TextAlignmentOptions.TopRight); ZineStars.Row(p, size, size.x - pad - big, y + W(.7f), big, 1, 1); y += Adv(2.9f) - W(.2f);
            float gap = W(.45f), cellW = (inner - gap * 4f) / 5f, cellH = W(3.35f), low = size.y - pad - tabH - W(.7f), rows = cellH * 2f + gap, line = Adv(1.3f), art = low - rows - line - W(1.1f) - y;
            ArtStrip(p, size, PitArt.Floor(now), pad, y, new Vector2(inner, art), floor.Title, 612); NameScrap(p, size, new[] { "LEVEL " + now + " · " + floor.Title, floor.Title }, size.x * .5f, y + art - W(1.2f), inner * .94f, 613, -1.8f, ZineFont.Anton, 1.7f); y += art + W(.6f);
            string room = point != null ? point.Room.ToUpperInvariant() : ""; PosterFit(p, size, point != null ? new[] { "YOU ARE AT " + room + " · ROOM " + (point.Beat + 1), "AT " + room + " · ROOM " + (point.Beat + 1), "AT " + room, "ROOM " + (point.Beat + 1) } : beaten ? new[] { floor.Back } : new[] { floor.Lost + ". " + floor.Want, floor.Want }, ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, y, inner); y = low - rows;
            for (int i = 0; i < PitFloors.All.Length; i++) PitNumber(p, size, i, i == now, pad + i % 5 * (cellW + gap), y + i / 5 * (cellH + gap), new Vector2(cellW, cellH)); // all ten, always
            PosterTarget(p, size, "Pit", 0, 0, new Vector2(size.x, size.y - pad - tabH - W(.4f)), 614, delegate { PitShow(-1); ShowWall(WallView.Pit); });
            var go = Track(ZineTearTab.Create(p, Way(now), new Vector2(inner, tabH), ZineZone.Wall, false, 615)); go.name = "Tear tab GO DOWN"; go.Activated += delegate { GoDown(now, point != null ? point.Level : profile.PitLevel, false); }; if (InRoomUi) go.SetInteractable(false, "Go down from the room's flyer"); Place(go, size, pad, size.y - pad - tabH, go.Size);
        }

        /// <summary>One of the ten numbers on the poster: gold where you are, dark and with its stars where you may go, a gray copy where not yet.</summary>
        void PitNumber(Transform p, Vector2 size, int i, bool now, float x, float y, Vector2 box)
        {
            bool open = PitCareer.IsOpen(i); int bits = ProgressionRuntime.Service.Profile.PitStarBits(PitFloors.All[i]); var paper = now ? ZineTheme.Lit(ZineTheme.Gold) : open ? ZineTheme.Lit(ZineTheme.Gaffer) : ZineTheme.OffShown;
            TornMesh.Attach(p, "Level " + i, TornMesh.Get(box, 780 + i, ZineEdge.Torn, paper), ZineMaterials.World, -.0015f, 1).transform.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.0015f);
            float star = W(.72f), row = ZineStars.Step(star) * 3f; string number = PitCareer.Secret(i) ? "?" : i.ToString(); PosterText(p, size, number, ZineFont.Anton, 1.45f, now ? ZineTheme.Toner : open ? ZineTheme.PaperShown : ZineTheme.OffInk, x, y + (open ? W(.4f) : (box.y - W(1.45f)) * .5f), box.x, TextAlignmentOptions.Top);
            if (open) ZineStars.Row(p, size, x + (box.x - row) * .5f, y + box.y - star - W(.35f), star, bits, 3, !now);
        }

        static string Way(int floor) { return PitCareer.Secret(floor) ? "GO ON" : PitFloors.Way(PitFloors.All[floor]); }
        // ---------------------------------------------------------------- the ten levels

        const float PitWidth = 2.42f, PitGrid = 1.62f; // a locked level has no stars yet: its note hangs in their place
        void BuildPitSheet()
        {
            title.text = ""; if (pitFloor < 0 || pitFloor > PitCareer.PartyRow) PitShow(PitCareer.Current); HangSetlist("V040 pit", SheetDrop); var size = new Vector2(PitWidth, SheetHeight); var profile = ProgressionRuntime.Service.Profile; var sheet = Poster("Pit sheet", new Vector3(0, SheetHeight * .5f, 0), size, ZineTheme.PaperShown, 621);
            float pad = SetlistPad, y = pad, chipH = W(BottomDeg), gridW = PitGrid, gap = W(.5f); int all = PitFloors.All.Length, open = 0; for (int i = 0; i < all; i++) if (PitCareer.IsOpen(i)) open++;
            PosterFit(sheet, size, new[] { "THE PIT" }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, gridW * .22f); PosterFit(sheet, size, new[] { open == all ? "TEN LEVELS, ALL OPEN" : "TEN LEVELS · " + open + " OPEN" }, ZineFont.Anton, 1.7f, ZineTheme.Toner, pad + gridW * .23f, y + W(.6f), gridW * .42f, TextAlignmentOptions.Top);
            PosterFit(sheet, size, new[] { profile.AllPitStars + " / " + all * 3 }, ZineFont.Anton, 1.9f, ZineTheme.Pink, pad + gridW * .65f, y + W(.4f), gridW * .35f - W(2.6f), TextAlignmentOptions.TopRight); ZineStars.Row(sheet, size, pad + gridW - W(2.1f), y + W(.6f), W(2.0f), 1, 1); y += Adv(2.6f) + W(.2f);
            float bottom = size.y - pad - chipH - W(.8f), lateH = W(PartyDeg), shaft = W(3.0f), cw = (gridW - gap * 4f) / 5f, ch = (bottom - lateH - y - gap * 2f) / 2f; for (int i = 0; i < all; i++) PitCell(sheet, size, i, pad + i % 5 * (cw + gap), y + i / 5 * (ch + gap), new Vector2(cw, ch));
            var strip = TornMesh.Attach(sheet, "Shaft", TornMesh.Get(new Vector2(shaft, lateH), 622, ZineEdge.Tape, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1); strip.transform.localPosition = new Vector3(-size.x * .5f + pad + shaft * .5f, size.y * .5f - bottom + lateH * .5f, -.0015f); PartyRow(sheet, size, pad, bottom - lateH, shaft, gridW, lateH);
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.37f, chipH), ZineZone.Wall, 623)); back.Activated += WallHome; Place(back, size, pad, size.y - pad - chipH, back.Size);
            const float wide = .74f; var wanted = Track(ZineChip.Create(sheet, "WANTED · " + PitCard.Met + " OF " + PitCard.Count, new Vector2(wide, chipH), ZineZone.Wall, 624)); wanted.name = "Chip WANTED"; FitCaption(wanted, 1.7f, 1.2f); wanted.Activated += delegate { wantedFromDone = false; wantedFloor = pitFloor >= PitFloors.All.Length ? 0 : pitFloor; wantedFoe = null; ShowWall(WallView.Wanted); }; Place(wanted, size, pad + gridW - wide, size.y - pad - chipH, wanted.Size);
            if (pitFloor == PitCareer.PartyRow) PartyPanel(sheet, size, pad + gridW + W(1.1f), pad); else PitPanel(sheet, size, pitFloor, pad + gridW + W(1.1f), pad); LayerHomeWall();
        }

        /// <summary>One level: its picture, its number, its name, its stars. One that is still locked is a gray copy that says what opens it.</summary>
        void PitCell(Transform sheet, Vector2 size, int i, float x, float y, Vector2 box)
        {
            var profile = ProgressionRuntime.Service.Profile; var f = PitCareer.Seen(i); var point = PitCareer.Point(i); bool open = PitCareer.IsOpen(i), secret = PitCareer.Secret(i), chosen = i == pitFloor; float m = W(.3f), wide = box.x - m * 2f, star = W(1.35f), names = Adv(1.25f) * 2f - W(.2f), art = box.y - m * 2f - names - star - W(.5f); int seed = 625 + i;
            var root = Child(sheet, "Level card " + i); root.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.003f); var ink = chosen ? ZineTheme.Gold : open ? ZineTheme.Toner : ZineTheme.OffInk;
            TornMesh.Sheet(root, "Card paper", box, seed, ZineEdge.Torn, chosen ? ZineTheme.Lit(ZineTheme.Gaffer) : open ? ZineTheme.PaperShown : ZineTheme.OffShown, ZineMaterials.World, .0015f); ArtStrip(root, box, PitArt.Floor(i), m, m, new Vector2(wide, art), f.Title, seed + 20, false, open || secret ? 1f : .50f);
            float tag = W(2.9f); TornMesh.Attach(root, "Number tag", TornMesh.Get(new Vector2(tag, tag), seed + 30, ZineEdge.Torn, open ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.OffShown), ZineMaterials.World, -.0045f, 2).transform.localPosition = new Vector3(-box.x * .5f + tag * .42f, box.y * .5f - tag * .42f, -.0045f);
            PosterText(root, box, i.ToString(), ZineFont.Anton, 2.0f, open ? ZineTheme.Toner : ZineTheme.OffInk, -tag * .08f, W(.22f), tag, TextAlignmentOptions.Top).transform.localPosition += new Vector3(0, 0, -.003f);
            if (!open) LockScrap(root, box, "BEAT LEVEL " + (i - 1), "FIRST", box.x * .5f, m + art - W(.15f), seed + 40, i % 2 == 0 ? -1.8f : 1.6f);
            else if (point != null) NameScrap(root, box, new[] { "AT " + point.Room.ToUpperInvariant(), point.Room.ToUpperInvariant(), "ROOM " + (point.Beat + 1) }, box.x * .5f, m + art - W(1.1f), wide, seed + 40, i % 2 == 0 ? -2f : 1.8f, ZineFont.Anton, 1.2f); else if (i == 0) NameScrap(root, box, new[] { "LEARN TO PLAY" }, box.x * .5f, m + art - W(1.1f), box.x + W(.8f), seed + 40, -2f, ZineFont.Anton, 1.2f);
            string[] name = PitTwoLines(f.Title); float ty = m + art + (open ? W(.35f) : star + W(.65f)); if (name.Length == 1) PosterFit(root, box, name, ZineFont.Anton, 1.45f, ink, m, ty + Adv(.55f), wide, TextAlignmentOptions.Top); else for (int k = 0; k < 2; k++) PosterFit(root, box, new[] { name[k] }, ZineFont.Anton, 1.25f, ink, m, ty + k * Adv(1.15f), wide, TextAlignmentOptions.Top);
            float row = ZineStars.Step(star) * 3f; if (open) ZineStars.Row(root, box, (box.x - row) * .5f, box.y - m - star, star, profile.PitStarBits(f.Slug), 3, chosen); PosterTarget(root, box, "Level " + i, 0, 0, box, seed + 50, delegate { PitShow(i); Build(); });
        }
        /// <summary>One gold note with two lines, taped over the lower edge of a locked picture. x, y: its centre.</summary>
        void LockScrap(Transform root, Vector2 size, string first, string second, float x, float y, int seed, float tilt)
        {
            const float cap = 1.2f; var note = Child(root, "Scrap " + first); var box = new Vector2(size.x - W(.8f), W(cap * 2f + 1.35f)); var a = PosterFit(note, box, new[] { first }, ZineFont.Anton, cap, ZineTheme.Toner, W(.3f), W(.42f), box.x - W(.6f), TextAlignmentOptions.Top); PosterFit(note, box, new[] { second }, ZineFont.Anton, cap, ZineTheme.Toner, W(.3f), W(cap + .92f), box.x - W(.6f), TextAlignmentOptions.Top);
            TornMesh.Sheet(note, "Scrap paper", new Vector2(Mathf.Min(box.x, a.GetPreferredValues(a.text).x + W(1.3f)), box.y), seed, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gold), ZineMaterials.World, .0012f); note.localPosition = new Vector3(-size.x * .5f + x, size.y * .5f - y, -.0055f); note.localRotation = Quaternion.Euler(0, 0, tilt);
        }
        /// <summary>A name on two lines, broken where it is shortest: "DEATH BY / CATERING".</summary>
        static string[] PitTwoLines(string name)
        {
            if (name.Length < 9 || name.IndexOf(' ') < 0) return new[] { name }; int best = -1, most = 99; for (int i = 0; i < name.Length; i++) if (name[i] == ' ') { int longer = Mathf.Max(i, name.Length - i - 1); if (longer < most) { most = longer; best = i; } } return new[] { name.Substring(0, best), name.Substring(best + 1) };
        }

        /// <summary>The story of a level, as large as it may be; little room: its first sentence only.</summary>
        void PitStory(Transform sheet, Vector2 size, string story, Color ink, float x, float y, float width, float height)
        {
            var t = PosterWrap(sheet, size, story, ZineFont.Marker, 1.4f, ink, x, y, width, height); if (t.GetPreferredValues(story, width, 0f).y <= height && !t.isTextTruncated) { float cap = t.fontSize; ZineText.SetCap(t, 1.15f, ZineTheme.WallDistance); if (cap >= t.fontSize) { t.fontSize = cap; return; } }
            int end = story.IndexOf(". ", StringComparison.Ordinal); t.gameObject.SetActive(false); Destroy(t.gameObject); PosterWrap(sheet, size, end > 0 ? story.Substring(0, end + 1) : story, ZineFont.Marker, 1.4f, ink, x, y, width, height);
        }

        void PitPanel(Transform sheet, Vector2 size, int i, float x, float y)
        {
            var profile = ProgressionRuntime.Service.Profile; var f = PitCareer.Seen(i); var point = PitCareer.Point(i); bool open = PitCareer.IsOpen(i); if (pitLevel < 0) pitLevel = point != null ? point.Level : profile.PitLevel; int level = pitLevel; string shut = !open ? "Beat level " + (i - 1) + " first" : RoomGuest ? "The host picks the level" : null;
            float w = size.x - x - SetlistPad, h = size.y - y - SetlistPad, m = W(.7f), inner = w - m * 2f, tx = x + m, ty = y + m, tear = W(TearDeg), chip = W(3.45f), gap = W(.45f), half = (inner - gap) * .5f; var ink = ZineTheme.PaperShown;
            var paper = TornMesh.Attach(sheet, "Pit panel", TornMesh.Get(new Vector2(w, h), 637, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1); paper.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            int hard = profile.PitHardest(f.Slug); double best = hard < 0 ? 0 : profile.PitBest(f.Slug, hard); string number = "LEVEL " + i;
            PosterFit(sheet, size, hard < 0 ? new[] { number + " · " + f.Want, f.Want, number } : best > 0 ? new[] { number + " · " + PitCareer.Clock(best) + " ON " + pitLevels[hard], PitCareer.Clock(best) + " ON " + pitLevels[hard] } : new[] { number + " · BEATEN ON " + pitLevels[hard], "BEATEN ON " + pitLevels[hard] }, ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.25f); PosterFit(sheet, size, new[] { f.Title }, ZineFont.Anton, 2.2f, ZineTheme.Gold, tx, ty, inner); ty += Adv(2.2f) + W(.2f);
            float low = y + h - m, foot = point != null ? tear + gap + chip + W(.4f) + Adv(1.2f) : tear + W(.5f), stars = Adv(1.2f) * (f.HasPicks ? 4f : 3f) + W(.6f), levels = Adv(1.2f) + chip * 2f + gap + W(1.4f), story = low - foot - stars - levels - ty; if (story > W(4.4f)) PitStory(sheet, size, f.Story, ink, tx, ty, inner, Mathf.Min(story - W(.3f), W(8.2f))); else if (story > W(2.2f)) { int stop = f.Story.IndexOf(". ", StringComparison.Ordinal); PosterFit(sheet, size, new[] { stop > 0 ? f.Story.Substring(0, stop + 1) : f.Story, i == 0 ? "Your very first show." : "They took your " + f.Took.ToLowerInvariant() + "." }, ZineFont.Marker, 1.4f, ink, tx, ty + (story - W(.4f) - Adv(1.4f)) * .5f, inner); }
            ty = low - foot - stars - levels; PosterFit(sheet, size, new[] { point != null && level > point.Lowest ? "THIS TRIP COUNTS AS " + pitLevels[point.Lowest] : "HOW HARD" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.2f) + W(.6f);
            for (int l = 0; l < 4; l++) { int pick = l; var c = Track(ZineChip.Create(sheet, pitLevels[l], new Vector2(half, chip), ZineZone.Wall, 671 + l)); c.name = "Level " + pitLevels[l]; FitCaption(c, ZineTheme.MenuText, 1.1f); c.SetChosen(l == level); c.Activated += delegate { pitLevel = pick; pitSure = false; Build(); }; if (RoomGuest) c.SetInteractable(false, "The host picks how hard"); Place(c, size, tx + l % 2 * (half + gap), ty + l / 2 * (chip + gap), c.Size); }
            ty = low - foot - stars; int bits = profile.PitStarBits(f.Slug); string[] goals = { "Beat the level", ProgressionProfile.PitFallsAllowed + " falls or fewer", "Under " + Mathf.RoundToInt(f.Par) + " min on MEDIUM" }; float star = W(1.35f);
            for (int s = 0; s < 3; s++) { ZineStars.Row(sheet, size, tx, ty, star, bits >> s & 1, 1, true); PosterFit(sheet, size, new[] { goals[s] }, ZineFont.BarlowSemiBold, 1.2f, ink, tx + star + W(.5f), ty + W(.1f), inner - star - W(.5f)); ty += Adv(1.2f); }
            if (f.HasPicks) PosterFit(sheet, size, new[] { "Golden picks: " + profile.PitPickCount(f.Slug) + " of " + ProgressionProfile.PitPicksPerFloor }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Gold, tx + star + W(.5f), ty + W(.1f), inner - star - W(.5f));
            string together = InRoomUi ? Way(i) + " TOGETHER" : Way(i);
            if (point == null) { var go = Track(ZineTearTab.Create(sheet, together, new Vector2(inner, tear), ZineZone.Wall, false, 676)); go.name = "Tear tab GO DOWN"; FitCaption(go, 2.2f, 1.3f); go.Activated += delegate { GoDown(i, level, true); }; if (shut != null) go.SetInteractable(false, shut); Place(go, size, tx, low - tear, go.Size); return; }
            ty = low - foot + W(.1f); PosterFit(sheet, size, new[] { "ROOM " + (point.Beat + 1) + " OF " + Mathf.Max(point.Beats, point.Beat + 1) + " · " + point.Room.ToUpperInvariant(), point.Room.ToUpperInvariant() }, ZineFont.BarlowBold, 1.2f, ZineTheme.Gold, tx, ty, inner); ty += Adv(1.2f) + W(.2f);
            var on = Track(ZineTearTab.Create(sheet, InRoomUi ? "CONTINUE TOGETHER" : "CONTINUE", new Vector2(inner, tear), ZineZone.Wall, false, 677)); on.name = "Tear tab CONTINUE"; FitCaption(on, 2.2f, 1.3f); on.Activated += delegate { GoDown(i, level, false); }; if (shut != null) on.SetInteractable(false, shut); Place(on, size, tx, ty, on.Size); if (RoomGuest) return; // the host starts over, a guest has nothing to press here
            var over = Track(ZineChip.Create(sheet, pitSure ? "SURE? FROM ROOM 1" : "START OVER", new Vector2(inner, chip), ZineZone.Wall, 678)); over.name = "Chip START OVER"; over.SetChosen(pitSure); over.Activated += delegate { if (pitSure) GoDown(i, level, true); else { pitSure = true; Build(); } }; if (shut != null) over.SetInteractable(false, shut); Place(over, size, tx, low - chip, over.Size);
        }
    }
}
#endif
