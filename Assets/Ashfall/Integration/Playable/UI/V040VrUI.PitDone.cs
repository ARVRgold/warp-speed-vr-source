#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Pit;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>THE PIT: the sheet after a trip (what you beat, whom you met, what it pays, what is next) and the pause page down there.</summary>
    public sealed partial class R23VrUI
    {
        /// <summary>A page of THE PIT hangs on the wall, or wants to (a trip just ended): in a room it opens over the flyer.</summary>
        bool PitViews { get { return wallView == WallView.Pit || wallView == WallView.Wanted || wallView == WallView.PitDone || PitCareer.Waiting; } }

        // ---------------------------------------------------------------- after the trip

        void BuildPitDone()
        {
            if (PitCareer.Night != null) { BuildPartyDone(); return; } var report = PitCareer.Report; var last = report == null ? null : report.Last; if (last == null) { wallView = WallView.Pit; BuildPitSheet(); return; }
            title.text = ""; HangSetlist("V040 pit results", SheetDrop); float width = 1.94f; var size = new Vector2(width, SheetHeight); var sheet = Poster("Pit results", new Vector3(0, SheetHeight * .5f, 0), size, ZineTheme.PaperShown, 681); var profile = ProgressionRuntime.Service.Profile;
            float pad = SetlistPad, y = pad, chipH = W(BottomDeg), tear = W(TearDeg), leftW = 1.20f, rx = pad + leftW + W(1.7f), rw = width - rx - pad, low = size.y - pad; bool end = last.Beaten && last.Floor.Index == PitFloors.Tour - 1; var saved = PitCareer.Point(last.Floor.Index);
            PosterFit(sheet, size, new[] { end ? "YOU GOT IT ALL BACK" : last.Beaten ? "LEVEL CLEAR" : "BACK UPSTAIRS" }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, leftW); y += Adv(2.6f) + W(.3f);

            // The floors of this trip, the newest at the bottom, as they lie. A single one gets the whole width.
            int rows = Mathf.Min(3, report.Floors.Count); float rowH = rows == 1 ? W(12.6f) : rows == 2 ? W(8.2f) : W(6.7f), gap = W(.6f);
            for (int i = report.Floors.Count - rows; i < report.Floors.Count; i++)
            {
                var r = report.Floors[i]; bool wide = rows == 1; float art = wide ? leftW : rowH * 1.75f, tx = wide ? pad : pad + art + W(.9f), tw = wide ? leftW : leftW - art - W(.9f), ty = y; ArtStrip(sheet, size, PitArt.Floor(r.Floor.Index), pad, y, new Vector2(art, rowH), r.Floor.Title, 682 + i); float small = wide ? 1.4f : rows == 3 ? 1.2f : 1.3f, star = W(wide ? 2.0f : rows == 3 ? 1.5f : 1.8f);
                if (wide) { NameScrap(sheet, size, new[] { "LEVEL " + r.Floor.Index + " · " + r.Floor.Title }, pad + leftW * .5f, y + rowH - W(1.0f), leftW * .7f, 689, -1.6f, ZineFont.Anton, 2.0f); ty += rowH + W(1.1f); } else { PosterFit(sheet, size, new[] { r.Floor.Index + " · " + r.Floor.Title, r.Floor.Title }, ZineFont.Anton, 1.75f, ZineTheme.Toner, tx, ty, tw); ty += Adv(1.75f); }
                string time = PitCareer.Clock(r.Seconds), rest = " · " + Falls(r.Falls); string[] facts = { time + (r.Best ? " BEST" : "") + rest + " · " + pitLevels[r.Level], time + rest + " · " + pitLevels[r.Level], time + rest }; float half = wide ? tw * .56f : tw; PosterFit(sheet, size, facts, ZineFont.BarlowBold, small, ZineTheme.Toner, tx, ty, half); if (!wide) ty += Adv(small) + W(.1f);
                if (r.Beaten)
                {
                    float three = ZineStars.Step(star) * 3f; string news = r.NewStars != 0 ? "NEW" : r.Floor.HasPicks ? profile.PitPickCount(r.Floor.Slug) + " / 3 PICKS" : "BEATEN AGAIN"; var ink = r.NewStars != 0 ? ZineTheme.Pink : ZineTheme.Toner; if (wide) { ZineStars.Row(sheet, size, pad + leftW - three, ty - W(.2f), star, r.Stars); PosterFit(sheet, size, new[] { news }, ZineFont.BarlowBold, small, ink, tx + half, ty, tw - half - three - W(.5f), TextAlignmentOptions.TopRight); }
                    else { ZineStars.Row(sheet, size, tx, ty, star, r.Stars); PosterText(sheet, size, news, ZineFont.BarlowBold, small, ink, tx + three + W(.5f), ty + W(.2f), tw - three - W(.5f)); }
                }
                else { string spot = saved != null ? "SAVED AT " + saved.Room.ToUpperInvariant() : "NO CHECKPOINT YET"; PosterFit(sheet, size, new[] { spot, saved != null ? "YOUR PLACE IS SAVED" : spot }, ZineFont.BarlowBold, small, ZineTheme.Pink, wide ? tx + half : tx, ty, wide ? tw - half : tw, wide ? TextAlignmentOptions.TopRight : TextAlignmentOptions.TopLeft); }
                y += rowH + gap + (wide ? W(.5f) + Adv(small) + W(.5f) : 0f);
            }

            // Whom you met: the new faces, or else those who came in the greatest numbers.
            var show = new List<string>(report.NewFoes); if (show.Count == 0) { show.AddRange(report.Foes.Keys); show.RemoveAll(PitCareer.IsPart); show.Sort((m, n) => report.Foes[n].CompareTo(report.Foes[m])); } else show.Reverse(); bool nobody = show.Count == 0; if (nobody) foreach (var c in PitCard.On(last.Floor.Index)) if (show.Count < 5) show.Add(c.Id); float line = Adv(1.35f), faces = low - tear - W(1.1f) - y - line; int fit = Mathf.Min(show.Count, rows == 1 ? 16 : 8), decks = fit > 8 ? 2 : 1; bool few = fit <= 2; float across = few ? Mathf.Max(1, fit) : Mathf.Max(4, (fit + decks - 1) / decks), cell = Mathf.Min(faces / decks, leftW / across * 1.25f);
            PosterFit(sheet, size, new[] { report.NewFoes.Count > 0 ? report.NewFoes.Count + (report.NewFoes.Count == 1 ? " NEW FACE" : " NEW FACES") + " ON THE WALL · " + report.FoeCount + " BEATEN" : report.FoeCount == 0 ? "NOBODY MET. THEY ARE WAITING." : report.FoeCount + (report.FoeCount == 1 ? " FOE BEATEN" : " FOES BEATEN") }, ZineFont.BarlowBold, 1.35f, ZineTheme.Pink, pad, y, leftW);
            if (few) for (int i = 0; i < fit; i++) // one or two: big, with their name and what they say of themselves
            {
                var c = PitCard.Find(show[i]); float room = leftW / fit, fw = Mathf.Min(faces * 1.15f, room * .45f), fx = pad + room * i, nx = fx + fw + W(.7f), nw = room - fw - W(1.2f); FoePicture(sheet, show[i], true, new Vector3(-size.x * .5f + fx + fw * .5f, size.y * .5f - y - line - faces * .5f, -.002f), new Vector2(fw, faces - W(.2f)), i % 2 == 0 ? 3f : -4f);
                if (c != null) { PosterFit(sheet, size, new[] { c.Name }, ZineFont.Anton, 1.7f, ZineTheme.Toner, nx, y + line, nw); PosterWrap(sheet, size, c.Line, ZineFont.Marker, 1.3f, ZineTheme.Toner, nx, y + line + Adv(1.7f), nw, faces - Adv(1.7f)); }
            }
            else for (int i = 0; i < fit; i++) FoePicture(sheet, show[i], !nobody || profile.PitFoeCount(show[i]) > 0, new Vector3(-size.x * .5f + pad + leftW * (i % (int)across + .5f) / across, size.y * .5f - y - line - cell * (i / (int)across + .5f), -.002f), new Vector2(leftW / across - W(.3f), cell - W(.2f)), i % 2 == 0 ? 3f : -4f);

            // What it pays, on the right, and the next thing to want.
            float ry = pad; var kept = resultsTally; resultsTally = report.Award; if (resultsTally != null) ry = BuildTally(sheet, size, rx, ry - W(.6f), rw); else { PosterText(sheet, size, "+0 XP", ZineFont.Anton, 2.0f, ZineTheme.Pink, rx, ry, rw); ry += Adv(2.0f); } resultsTally = kept;
            string goal = PitGoal(last); float goalH = low - tear - W(1.3f) - ry - W(.4f); if (goalH > W(3.5f)) { float gh = Mathf.Min(goalH, W(8.4f)), gy = low - tear - W(1.3f) - gh; PosterText(sheet, size, "NEXT", ZineFont.BarlowBold, 1.25f, ZineTheme.Pink, rx, gy, rw); PosterWrap(sheet, size, goal, ZineFont.Marker, 1.4f, ZineTheme.Toner, rx, gy + Adv(1.25f), rw, gh - Adv(1.25f)); }

            // On, again, or home.
            int next = last.Beaten ? last.Floor.Index + 1 : last.Floor.Index; bool onward = next < PitFloors.All.Length && next != last.Floor.Index; float backW = .25f, wantW = .34f, againW = .25f, sx = pad; string shut = RoomGuest ? "The host picks the level" : null;
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(backW, chipH), ZineZone.Wall, 691)); back.Activated += WallHome; Place(back, size, sx, low - chipH, back.Size); sx += backW + W(.6f);
            var wanted = Track(ZineChip.Create(sheet, "WANTED", new Vector2(wantW, chipH), ZineZone.Wall, 692)); wanted.name = "Chip WANTED"; FitCaption(wanted, ZineTheme.MenuText, 1.15f); wanted.Activated += delegate { wantedFromDone = true; wantedFloor = last.Floor.Index; wantedFoe = report.NewFoes.Count > 0 ? report.NewFoes[report.NewFoes.Count - 1] : null; ShowWall(WallView.Wanted); }; Place(wanted, size, sx, low - chipH, wanted.Size); sx += wantW + W(.6f);
            if (onward) { var again = Track(ZineChip.Create(sheet, "AGAIN", new Vector2(againW, chipH), ZineZone.Wall, 693)); again.name = "Chip AGAIN"; again.Activated += delegate { GoDown(last.Floor.Index, last.Level, true); }; if (shut != null) again.SetInteractable(false, shut); Place(again, size, sx, low - chipH, again.Size); }
            string label = onward ? "NEXT LEVEL" : last.Beaten ? "AGAIN" : saved != null ? "BACK DOWN" : "TRY AGAIN"; float tabW = width - pad * 2f - backW - wantW - againW - W(2.4f); var go = Track(ZineTearTab.Create(sheet, label, new Vector2(tabW, tear), ZineZone.Wall, false, 694)); go.name = "Tear tab PIT ON"; go.Activated += delegate { if (onward) GoDown(next, profile.PitLevel, false); else GoDown(last.Floor.Index, saved != null ? saved.Level : last.Level, last.Beaten); }; if (shut != null) go.SetInteractable(false, shut); Place(go, size, width - pad - tabW, low - tear, go.Size); LayerHomeWall();
        }
        static string Falls(int n) { return n == 0 ? "NO FALLS" : n == 1 ? "1 FALL" : n + " FALLS"; }

        /// <summary>The nearest thing still open: the next room, a star, a pick, a harder night.</summary>
        static string PitGoal(PitReportFloor last)
        {
            var p = ProgressionRuntime.Service.Profile; var f = last.Floor; var point = PitCareer.Point(f.Index); if (!last.Beaten) return point != null ? (point.Beats - point.Beat) + (point.Beats - point.Beat == 1 ? " room" : " rooms") + " to go. Your " + f.Took.ToLowerInvariant() + (f.Took == "DRUMS" ? " are" : " is") + " waiting." : "Get past the first door.";
            if (f.Index < PitFloors.All.Length - 1 && !p.PitBeaten(PitFloors.All[f.Index + 1])) return PitCareer.Floor(f.Index + 1).Title + ". They have your " + PitCareer.Floor(f.Index + 1).Took.ToLowerInvariant() + ".";
            int bits = p.PitStarBits(f.Slug), picks = p.PitPickCount(f.Slug); if ((bits & ProgressionProfile.PitStarFalls) == 0) return "A star for " + ProgressionProfile.PitFallsAllowed + " falls or fewer."; if ((bits & ProgressionProfile.PitStarPar) == 0) return "A star under " + Mathf.RoundToInt(f.Par) + " minutes."; if (f.HasPicks && picks < ProgressionProfile.PitPicksPerFloor) return (ProgressionProfile.PitPicksPerFloor - picks) + " golden " + (picks == 2 ? "pick" : "picks") + " still hidden here.";
            int hard = p.PitHardest(f.Slug); return hard < 3 ? "The same again on " + pitLevels[hard + 1] + "." : "Nothing left to prove. Bring friends.";
        }

        // ---------------------------------------------------------------- pause

        /// <summary>What the pause page says about the trip that is on.</summary>
        internal sealed class PitPause { internal string Floor = "", Room = "", Saved = "", Party; internal int Index = -1, Level, Chosen, Lowest, Falls, Picks; internal double Seconds; internal bool Done; /// <summary>null: a friend picks.</summary>
            internal Action<int> Choose; }
        /// <summary>For captures: as if a trip were on.</summary>
        internal static PitPause PretendPitPause; bool pitHomeAsk;
        PitPause PitNow
        {
            get
            {
                if (PretendPitPause != null) return PretendPitPause; if (hudStartLoop == null) hudStartLoop = GetComponentInParent<R23PlayableLoop>(); var stage = hudStartLoop == null || hudStartLoop.Pit == null ? null : hudStartLoop.Pit.Stage; if (stage == null || stage.Run == null || stage.Run.Script == null || stage.Run.Floor == null) return null;
                var script = stage.Run.Script; var info = PitCareer.Pause(stage); int i = Array.IndexOf(PitFloors.All, stage.Trip.Slug); info.Index = i; info.Floor = i >= 0 ? "LEVEL " + i + " · " + PitFloors.Titles[i] : "THE PIT"; PartyPause(script, info); info.Room = script.RoomNow >= 0 && script.RoomNow < stage.Run.Floor.Rooms.Count ? (stage.Run.Floor.Rooms[script.RoomNow].Name ?? "").ToUpperInvariant() : ""; info.Done = script.Done; return info;
            }
        }

        /// <summary>How hard: four chips, from the next wave on, and one line about the stars (0.5.1).</summary>
        float PitPauseHard(Transform sheet, Vector2 size, PitPause now, float x, float y, float inner, float chipH)
        {
            string on = pitLevels[Mathf.Clamp(now.Level, 0, 3)], next = pitLevels[Mathf.Clamp(now.Chosen, 0, 3)], low = pitLevels[Mathf.Clamp(now.Lowest, 0, 3)]; float w = (inner - PauseGap * 3f) / 4f;
            PosterFit(sheet, size, new[] { now.Choose == null ? "HOW HARD: THE HOST PICKS" : now.Done ? "HOW HARD FROM THE NEXT LEVEL ON" : now.Chosen != now.Level ? next + " FROM THE NEXT WAVE ON" : "HOW HARD FROM THE NEXT WAVE ON" }, ZineFont.BarlowBold, 1.3f, ZineTheme.Pink, x, y, inner); y += Adv(1.3f) + W(.3f);
            for (int l = 0; l < 4; l++) { int pick = l; var c = PauseChip(sheet, size, pitLevels[l], x + l * (w + PauseGap), y, w, chipH, delegate { now.Choose?.Invoke(pick); if (PretendPitPause != null) PretendPitPause.Chosen = pick; Build(); }, 711 + l); c.name = "Level " + pitLevels[l]; c.SetChosen(l == now.Chosen); if (now.Choose == null) c.SetInteractable(false, "The host picks how hard"); }
            y += chipH + W(.5f); int count = Math.Min(now.Lowest, now.Chosen); string stars = now.Party != null ? "Your wave counts for " : "Stars count for ";
            PosterFit(sheet, size, now.Chosen < now.Lowest ? new[] { "From then on " + (now.Party != null ? "your wave counts for " : "the stars count for ") + next + "." + (count == 0 && now.Party == null ? " No time star there." : ""), stars + next + "." } : new[] { stars + "the easiest one you play. Now: " + low + (count == 0 && now.Party == null ? ". No time star on EASY." : "."), stars + "the easiest one: " + low + "." }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Toner, x, y, inner); return y + Adv(1.25f) + W(.7f);
        }

        /// <summary>Whoever is on you when you press the menu button stands between you and the page: then it hangs in front of him, closer and as large to the eye as ever (0.5.1).</summary>
        float BeforeFoes(Vector3 eye, Vector3 way, float away)
        {
            if (hudStartLoop == null) hudStartLoop = GetComponentInParent<R23PlayableLoop>(); var run = hudStartLoop == null || hudStartLoop.Pit == null || hudStartLoop.Pit.Stage == null ? null : hudStartLoop.Pit.Stage.Run; if (run == null) return away; var side = Vector3.Cross(Vector3.up, way);
            foreach (var f in run.Foes) { if (f.Dead && f.DeadFor > 4f) continue; /* what flies off a beaten one hangs in the air too while the game stands still */ var to = f.Middle - eye; float along = Vector3.Dot(to, way), wide = Mathf.Max(f.Radius, .3f) + (f.Dead ? .35f : 0f); if (along < 0f || Mathf.Abs(Vector3.Dot(to, side)) > along * .5f + wide || Mathf.Abs(to.y) > along * .5f + f.Tall * .5f) continue; away = Mathf.Min(away, along - wide - .1f); }
            return Mathf.Max(.5f, away);
        }

        /// <summary>The pause page in THE PIT; false anywhere else. Nothing on it belongs to a match.</summary>
        bool BuildPitPause()
        {
            var now = PitNow; if (now == null) { pitHomeAsk = false; return false; } bool friends = InRoomUi && room.Members > 1; string place = now.Party != null ? "Your best wave is kept." : now.Saved.Length > 0 ? "Your place is saved: " + now.Saved + "." : "Nothing is saved yet: this is the first room.";
            if (pitHomeAsk) { pitHomeAsk = false; BuildHomeConfirmSheet(RoomHost && friends ? "TAKE EVERYBODY HOME?" : "GO HOME?", place + "\n" + (RoomGuest ? "You stay in the room, the others play on." : RoomHost && friends ? "The level closes for all of you." : now.Party != null ? "The next line-up is already waiting." : now.Saved.Length > 0 ? "THE PIT on the wall brings you back there." : "Next time it starts from the top."), "GO HOME"); return true; }
            title.text = ""; HangSetlist("V040 pit pause"); zineWall.localPosition += new Vector3(0, .075f * zineWall.localScale.y, 0); // the bottom row stays above -22 degrees, as on the other pause page
            const float wide = 1.34f; float inner = wide - PausePad * 2f, third = (inner - PauseGap * 2f) / 3f, chipH = W(TargetDeg), lowH = W(BottomDeg), tearH = W(TearDeg), height = PausePad + Adv(2.6f) + Adv(1.4f) + Adv(1.3f) + W(.6f) + tearH + W(.9f) + Adv(1.3f) + W(.3f) + chipH + W(.5f) + Adv(1.25f) + W(.7f) + chipH + W(.9f) + Adv(1.3f) + W(.5f) + tearH + PausePad;
            var size = new Vector2(wide, height); var sheet = Poster("Pit pause sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 701); float x = PausePad, y = PausePad;
            PosterText(sheet, size, "PAUSED", ZineFont.Anton, 2.6f, ZineTheme.Toner, x, y, inner * .55f); var stamp = ZineStamp.Create(sheet, pitLevels[Mathf.Clamp(now.Level, 0, 3)], ZineZone.Wall, 1.5f, 702, ZineTheme.Pink); stamp.transform.localPosition = new Vector3(size.x * .5f - PausePad - W(4.6f), size.y * .5f - y - W(1.6f), -.006f); stamp.transform.localRotation = Quaternion.Euler(0, 0, -5f); y += Adv(2.6f);
            PosterFit(sheet, size, new[] { now.Floor + (now.Room.Length > 0 ? " · " + now.Room : ""), now.Floor }, ZineFont.BarlowBold, 1.4f, ZineTheme.Toner, x, y, inner); y += Adv(1.4f); PosterFit(sheet, size, new[] { PitCareer.Clock(now.Seconds) + " · " + (now.Party ?? Falls(now.Falls) + (now.Picks < 0 ? "" : " · " + now.Picks + " / 3 PICKS")) }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, x, y, inner); y += Adv(1.3f) + W(.6f);
            var resume = Track(ZineTearTab.Create(sheet, "RESUME", new Vector2(inner, tearH), ZineZone.Wall, false, 703)); resume.Activated += SetPlaying; Place(resume, size, x, y, resume.Size); y += tearH + W(.9f);
            y = PitPauseHard(sheet, size, now, x, y, inner, chipH);
            PauseChip(sheet, size, "SETTINGS", x, y, third, chipH, OpenSettings, 704); PauseChip(sheet, size, "SET HEIGHT", x + third + PauseGap, y, third, chipH, delegate { if (RecalibrationRequested != null) RecalibrationRequested(); }, 705);
            var again = PauseChip(sheet, size, now.Party != null ? "START OVER" : "RESTART ROOM", x + (third + PauseGap) * 2f, y, third, chipH, delegate { if (RestartRequested != null) RestartRequested(); }, 706); if (RoomGuest) again.SetInteractable(false, "The host restarts the room"); else if (now.Done) again.SetInteractable(false, "The level is beaten");
            y += chipH + W(.9f); string waits = (now.Party != null ? "THE PARTY" : "THE LEVEL") + (friends ? " WAITS FOR NOBODY" : " WAITS FOR YOU"), kept = now.Party != null ? "START OVER: BACK TO WAVE 1" : now.Saved.Length > 0 ? "SAVED AT " + now.Saved : "NO CHECKPOINT YET"; PosterFit(sheet, size, again.State == ZineState.Disabled ? new[] { waits } : new[] { waits + " · " + kept, kept }, ZineFont.BarlowBold, 1.3f, ZineTheme.Pink, x, y, inner);
            float bottom = size.y - PausePad, backW = .30f; var back = Track(ZineChip.Create(sheet, "PLAY", new Vector2(backW, lowH), ZineZone.Wall, 707)); back.Activated += SetPlaying; Place(back, size, x, bottom - lowH, back.Size);
            var home = Track(ZineTearTab.Create(sheet, RoomHost && friends ? "HOME  (EVERYBODY)" : RoomGuest ? "HOME  (YOUR ROOM STAYS)" : "HOME", new Vector2(inner - backW - PauseGap, tearH), ZineZone.Wall, true, 708)); home.name = "Tear tab PIT HOME"; FitCaption(home, ZineTheme.RowTitle, 1.15f); home.Activated += delegate { pitHomeAsk = true; Build(); }; Place(home, size, x + backW + PauseGap, bottom - tearH, home.Size); LayerHomeWall(); return true;
        }
    }
}
#endif
