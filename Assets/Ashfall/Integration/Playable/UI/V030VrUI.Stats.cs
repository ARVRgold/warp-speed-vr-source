#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Stats;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// STATS (0.3.0, redrawn): five index tabs on one zine sheet. ME is the poster of you: one huge number, what you did in the air,
    /// your gun and your nemesis. RACES has every track with your best times and the running score against the band. GUNS, MATCHES
    /// (tap one for its score sheet) and SESSION (a tournament night, and the cards it prints) complete it.
    /// Lifetime numbers come from the career profile, shooting numbers from the match log of this headset.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const R23UiPage StatsPage = (R23UiPage)26;
        const float StatsWidth = 2.12f, StatsHeight = SheetHeight;
        static readonly CultureInfo StatsInv = CultureInfo.InvariantCulture;
        static readonly string[] StatsTabNames = { "ME", "RACES", "GUNS", "MATCHES", "SESSION" };
        int statsTab, statsListPage, statsWeaponPage, statsRevision = -1; R26StatsMatch statsDetail;
        R26StatsTotals statsLife; string statsNemesis; int statsNemesisKills; List<R26StatsMatch> statsRecent = new List<R26StatsMatch>();

        public void OpenStats() { statsTab = 0; statsListPage = 0; statsWeaponPage = 0; statsDetail = null; OpenSubpage(StatsPage); }
        /// <summary>Captures and the stats rig: 0 ME, 1 RACES, 2 GUNS, 3 MATCHES (optionally the newest one's score sheet), 4 SESSION.</summary>
        public bool ShowStatsEvidence(int tab, bool detail)
        {
            if (Page != StatsPage) { OpenStats(); if (Page != StatsPage) return false; }
            statsTab = tab; statsDetail = null; var rt = R26StatsRuntime.Instance;
            if (detail && rt != null) { StatsData(rt); if (statsRecent.Count > 0) statsDetail = rt.LoadMatch(statsRecent[0].MatchId); }
            Build(); return true;
        }
#if UNITY_EDITOR
        /// <summary>Captures: a log without the runtime that keeps it.</summary>
        public void StatsFixture(List<R26StatsMatch> matches, int tab, bool detail)
        {
            if (Page != StatsPage) OpenStats();
            statsRevision = R26StatsRuntime.Instance != null ? R26StatsRuntime.Instance.Revision : -1; statsLife = new R26StatsTotals(); statsRecent = matches; statsNemesis = null; statsNemesisKills = 0;
            foreach (var m in matches) { var p = m.Players[0]; statsLife.Add(p); if (p.NemesisKills > 0) { statsNemesis = p.NemesisName; statsNemesisKills += p.NemesisKills; } }
            statsTab = tab; statsDetail = detail ? matches[0] : null; Build();
        }
#endif
        public void CloseStatsEvidence() { if (Page == StatsPage) SetPage(returnPage); }
        public void ShowHomeEvidence() { if (Page != R23UiPage.Loading && Page != R23UiPage.Error) SetPage(R23UiPage.Ready); }
        /// <summary>A match was filed or the outbox moved.</summary>
        public void RefreshStatsPage() { if (Page == StatsPage) Build(); }

        void StatsData(R26StatsRuntime rt)
        {
            if (statsLife == null) statsLife = new R26StatsTotals();
            if (rt == null || rt.Revision == statsRevision) return;
            statsRevision = rt.Revision; statsLife = new R26StatsTotals(); statsRecent = new List<R26StatsMatch>();
            var nemesis = new Dictionary<string, int>(StringComparer.Ordinal);
            foreach (var m in rt.Index)
            {
                if (m.Players.Count == 0) continue;
                var p = m.Players[0]; statsLife.Add(p); statsLife.Name = p.Name; statsRecent.Add(m);
                if (p.NemesisName != null) { int n; nemesis.TryGetValue(p.NemesisName, out n); nemesis[p.NemesisName] = n + p.NemesisKills; }
            }
            statsRecent.Reverse(); statsNemesis = null; statsNemesisKills = 0;
            foreach (var pair in nemesis) if (pair.Value > statsNemesisKills) { statsNemesis = pair.Key; statsNemesisKills = pair.Value; }
        }

        void BuildStats()
        {
            var rt = R26StatsRuntime.Instance; StatsData(rt); title.text = ""; statsTab = Mathf.Clamp(statsTab, 0, StatsTabNames.Length - 1);
            HangSetlist("V030 stats " + StatsTabNames[statsTab], SheetDrop - .7f);
            var size = new Vector2(StatsWidth, StatsHeight);
            var sheet = Poster("Stats sheet", new Vector3(0, StatsHeight * .5f, 0), size, ZineTheme.PaperShown, 501 + statsTab);
            const float gap = .015f; float pad = SetlistPad, chipH = W(BottomDeg), tabH = W(BottomDeg), tabW = (size.x - .10f - gap * (StatsTabNames.Length - 1)) / StatsTabNames.Length;
            for (int i = 0; i < StatsTabNames.Length; i++)
            {
                int tab = i;
                var t = Track(ZineIndexTab.Create(sheet, StatsTabNames[i], new Vector2(tabW, tabH), ZineZone.Wall, 506 + i));
                if (i == statsTab) t.SetChosen(true);
                t.Activated += delegate { statsTab = tab; statsDetail = null; Build(); };
                Place(t, size, .05f + i * (tabW + gap), -tabH + W(.2f), t.Size);
            }
            float bottom = size.y - pad - chipH - W(1.0f);
            if (statsTab == 0) StatsMe(sheet, size, pad, bottom);
            else if (statsTab == 1) StatsRaces(sheet, size, pad, bottom);
            else if (statsTab == 2) StatsGuns(sheet, size, pad, bottom);
            else if (statsTab == 3) { if (statsDetail != null) StatsScoreSheet(sheet, size, pad, bottom); else StatsMatches(sheet, size, pad, bottom, rt); }
            else StatsSession(sheet, size, pad, bottom, rt);
            var back = Track(ZineChip.Create(sheet, statsDetail != null ? "ALL MATCHES" : "BACK", new Vector2(.37f, chipH), ZineZone.Wall, 511));
            back.name = "BACK"; FitCaption(back, ZineTheme.MenuText, 1.15f);
            back.Activated += delegate { if (statsDetail != null) { statsDetail = null; Build(); } else SetPage(returnPage); };
            Place(back, size, pad, size.y - pad - chipH, back.Size);
            LayerHomeWall();
        }

        // ---------------------------------------------------------------- shared drawing

        void StatsStrip(Transform sheet, Vector2 size, float x, float y, float w, float h, int seed, Color colour, ZineEdge edge = ZineEdge.Torn, float z = -.0012f, int order = 1)
        {
            var r = TornMesh.Attach(sheet, "Stats strip", TornMesh.Get(new Vector2(w, h), seed, edge, colour), ZineMaterials.World, z, order);
            r.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, z);
        }

        /// <summary>A number and what it counts, on its own scrap of paper.</summary>
        void StatsFigure(Transform sheet, Vector2 size, float x, float y, float w, float h, string value, string label, int seed, Color paper, Color ink)
        {
            StatsStrip(sheet, size, x, y, w, h, seed, paper);
            float m = W(.7f), labelH = Adv(1.15f), cap = Mathf.Min(3.4f, (h - labelH - m * 1.6f) / W(1.12f));
            PosterFit(sheet, size, new[] { value }, ZineFont.Anton, cap, ink, x + m, y + m * .8f, w - m * 2f, TextAlignmentOptions.Top);
            PosterFit(sheet, size, new[] { label }, ZineFont.BarlowBold, 1.15f, ink, x + m, y + h - labelH - m * .4f, w - m * 2f, TextAlignmentOptions.Top);
        }

        static string StatsPct(double v) { return Math.Round(v * 100).ToString("0", StatsInv) + "%"; }
        static string PlayTime(long seconds) { return seconds >= 3600 ? seconds / 3600 + " H " + seconds % 3600 / 60 + " MIN" : seconds / 60 + " MIN"; }

        void StatsHeading(Transform sheet, Vector2 size, float pad, string[] left, string[] right)
        {
            float inner = size.x - pad * 2f;
            PosterFit(sheet, size, left, ZineFont.Anton, 2.8f, ZineTheme.Toner, pad, pad, inner * .52f);
            if (right != null) PosterFit(sheet, size, right, ZineFont.Marker, 1.4f, ZineTheme.Pink, pad + inner * .54f, pad + W(1.4f), inner * .46f, TextAlignmentOptions.TopRight);
        }
        static float StatsTop(float pad) { return pad + Adv(2.8f) + W(.5f); }

        // ---------------------------------------------------------------- ME

        void StatsMe(Transform sheet, Vector2 size, float pad, float bottom)
        {
            var service = ProgressionRuntime.Service; var p = service.Profile; var t = statsLife; float inner = size.x - pad * 2f, y = StatsTop(pad), gap = W(.7f);
            string played = PlayTime(p.Counter("active_seconds"));
            StatsHeading(sheet, size, pad, new[] { Clean(R26PlayerName.Current, 24) }, new[] { "Level " + service.Level + ". " + played.ToLowerInvariant() + " of noise.", "Level " + service.Level });
            float recordsH = W(5.6f), mid = bottom - y - recordsH - gap, a = inner * .30f, c = inner * .30f, b = inner - a - c - gap * 2f;

            // The huge one.
            StatsStrip(sheet, size, pad, y, a, mid, 512, ZineTheme.Lit(ZineTheme.Gaffer));
            float m = W(1.1f), ax = pad + m, aw = a - m * 2f, ay = y + m * .8f; long kills = p.Counter("kills"), deaths = p.Counter("deaths");
            float big = Mathf.Min(7.5f, (mid - m * 2f - Adv(2.0f) - Adv(1.3f) * 4f) / W(1.35f));
            PosterFit(sheet, size, new[] { Thousands(kills) }, ZineFont.Anton, big, ZineTheme.Gold, ax, ay, aw, TextAlignmentOptions.Top); ay += W(big * 1.35f);
            PosterFit(sheet, size, new[] { kills == 1 ? "KILL" : "KILLS" }, ZineFont.Anton, 2.0f, ZineTheme.PaperShown, ax, ay, aw, TextAlignmentOptions.Top); ay += Adv(2.0f) + W(.2f);
            string[] names = { "AT FULL SPEED", "HEADSHOTS", "PER DEATH", "STREAKS" };
            string[] values = { Thousands(p.Counter("speed_kills")), Thousands(p.Counter("headshot_kills")), deaths > 0 ? (kills / (double)deaths).ToString("0.0", StatsInv) : "-", Thousands(p.Counter("streaks_earned")) };
            for (int i = 0; i < names.Length; i++, ay += Adv(1.3f))
            {
                PosterFit(sheet, size, new[] { names[i] }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.PaperShown, ax, ay, aw * .66f);
                PosterFit(sheet, size, new[] { values[i] }, ZineFont.BarlowBold, 1.35f, ZineTheme.Gold, ax + aw * .66f, ay, aw * .34f, TextAlignmentOptions.TopRight);
            }

            // Eight smaller ones.
            string[] value =
            {
                Thousands(p.Counter("race_wins")), Thousands(p.Counter("podiums")), Thousands(p.Counter("gold_rings")), Thousands(p.Counter("warps")),
                Thousands(p.Counter("wins")), t.Shots > 0 ? StatsPct(t.Accuracy) : "-", p.NightWave > 0 ? p.NightWave.ToString(StatsInv) : p.Counter("best_wave").ToString(StatsInv), Thousands(p.Counter("nights_survived"))
            };
            string[] label = { "RACES WON", "PODIUMS", "GOLD RINGS", "WARPS", "MATCHES WON", "ACCURACY", "BEST WAVE", "NIGHTS SURVIVED" };
            float bx = pad + a + gap, fw = (b - gap) * .5f, fh = (mid - gap * 3f) / 4f;
            for (int i = 0; i < 8; i++)
            {
                bool gold = i == 0 || i == 5;
                StatsFigure(sheet, size, bx + (i / 4) * (fw + gap), y + (i % 4) * (fh + gap), fw, fh, value[i], label[i], 513 + i, gold ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown, ZineTheme.Toner);
            }

            // Your gun and your nemesis.
            float cx = pad + a + b + gap * 2f, nemH = W(7.4f), gunH = mid - nemH - gap;
            R26StatsWeapon best = null; foreach (var x in t.Weapons.Values) if (x.Class != "environment" && (best == null || x.Kills > best.Kills || x.Kills == best.Kills && x.Damage > best.Damage)) best = x;
            StatsStrip(sheet, size, cx, y, c, gunH, 522, ZineTheme.PaperDarkShown);
            PosterFit(sheet, size, new[] { "YOUR GUN" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, cx + W(.8f), y + W(.6f), c - W(1.6f));
            float pictureH = gunH - W(1.2f) - Adv(1.2f) - Adv(1.8f) - Adv(1.2f);
            if (best != null)
            {
                Rect uv; var picture = GearIcon(best.Id, out uv);
                if (picture != null) CutOut(sheet, picture, uv, new Vector3(-size.x * .5f + cx + c * .5f, size.y * .5f - y - W(.6f) - Adv(1.2f) - pictureH * .5f, -.003f), new Vector2(c * .88f, pictureH * .92f));
                PosterFit(sheet, size, new[] { Clean(best.Name, 22) }, ZineFont.Anton, 1.8f, ZineTheme.Toner, cx + W(.8f), y + gunH - W(.5f) - Adv(1.2f) - Adv(1.8f), c - W(1.6f), TextAlignmentOptions.Top);
                PosterFit(sheet, size, new[] { Thousands(best.Kills) + " KILLS · " + (best.Shots > 0 ? StatsPct(best.Accuracy) + " ON TARGET" : "EVERY ONE COUNTS"), Thousands(best.Kills) + " KILLS" }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, cx + W(.8f), y + gunH - W(.5f) - Adv(1.2f), c - W(1.6f), TextAlignmentOptions.Top);
            }
            else PosterWrap(sheet, size, "Shoot something. Then we talk.", ZineFont.Marker, 1.6f, ZineTheme.Pink, cx + W(1.4f), y + gunH * .3f, c - W(2.8f), gunH * .5f, TextAlignmentOptions.Center);
            float ny = y + gunH + gap;
            StatsStrip(sheet, size, cx, ny, c, nemH, 523, statsNemesis != null ? ZineTheme.Lit(ZineTheme.Enemy) : ZineTheme.PaperDarkShown);
            PosterFit(sheet, size, new[] { "NEMESIS" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, cx + W(.8f), ny + W(.6f), c - W(1.6f));
            PosterFit(sheet, size, new[] { statsNemesis != null ? Clean(statsNemesis, 18) : "NOBODY YET" }, ZineFont.Anton, 2.1f, ZineTheme.Toner, cx + W(.8f), ny + W(.6f) + Adv(1.2f), c - W(1.6f), TextAlignmentOptions.Top);
            PosterFit(sheet, size, new[] { statsNemesis != null ? "TOOK YOU OUT " + statsNemesisKills + (statsNemesisKills == 1 ? " TIME" : " TIMES") : "KEEP MOVING" }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, cx + W(.8f), ny + nemH - W(.5f) - Adv(1.2f), c - W(1.6f), TextAlignmentOptions.Top);

            // Flight records.
            float ry = bottom - recordsH, rw = (inner - gap * 3f) / 4f;
            string[] record = { Metres(p.Counter("top_speed")) + "/S", Metres(p.Counter("longest_glide")), Metres(p.Counter("low_pass")), Metres(p.Counter("biggest_climb")) };
            string[] recordName = { "TOP SPEED", "LONGEST GLIDE", "LONGEST LOW PASS", "BIGGEST CLIMB" };
            for (int i = 0; i < 4; i++) StatsFigure(sheet, size, pad + i * (rw + gap), ry, rw, recordsH, record[i], recordName[i], 524 + i, ZineTheme.Lit(ZineTheme.MaskTape), ZineTheme.Toner);
        }
        static string Metres(long m) { return Thousands(m) + " M"; }

        // ---------------------------------------------------------------- RACES

        void StatsRaces(Transform sheet, Vector2 size, float pad, float bottom)
        {
            var p = ProgressionRuntime.Service.Profile; float inner = size.x - pad * 2f, y = StatsTop(pad), bandW = .47f, w = inner - bandW - W(1.0f);
            int stars = 0; foreach (var c in SkyjackCourses.All) stars += p.RaceStars(c.Id);
            long raced = p.Counter("races_finished");
            StatsHeading(sheet, size, pad, new[] { "THE RACES" }, new[] { Thousands(raced) + (raced == 1 ? " race, " : " races, ") + stars + " of " + SkyjackCourses.All.Length * 3 + " stars" });
            float artW = W(4.0f), tx = pad + artW + W(.8f), starsX = pad + w * .43f, raceX = pad + w * .60f, lapX = pad + w * .73f, trialX = pad + w * .86f, colW = w * .125f;
            string[] heads = { "RACE", "LAP", "TRIAL" }; float[] at = { raceX, lapX, trialX };
            for (int i = 0; i < 3; i++) PosterText(sheet, size, heads[i], ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, at[i], y, colW, TextAlignmentOptions.TopRight);
            float headH = Adv(1.1f), rowH = (bottom - y - headH) / SkyjackCourses.All.Length; y += headH;
            for (int i = 0; i < SkyjackCourses.All.Length; i++, y += rowH)
            {
                var c = SkyjackCourses.All[i]; bool open = RaceCareer.Open(c); var ink = open ? ZineTheme.Toner : ZineTheme.OffInk; float h = rowH - W(.25f), line = y + (h - W(1.35f)) * .5f;
                StatsStrip(sheet, size, pad, y, w, h, 530 + i, open ? ZineTheme.PaperDarkShown : ZineTheme.OffShown);
                ArtStrip(sheet, size, WarpArt.Art("tracks", c.Id), pad + W(.3f), y + W(.2f), new Vector2(artW, h - W(.4f)), c.Title, 540 + i, !open);
                PosterFit(sheet, size, new[] { c.Title, ShortTrack(c) }, ZineFont.Anton, 1.45f, ink, tx, line, starsX - tx - W(.5f));
                float star = W(1.55f); ZineStars.Row(sheet, size, starsX, y + (h - star) * .5f, star, p.RaceStarBits(c.Id));
                double race = p.RaceSeconds(c.Id), lap = p.RaceLap(c.Id), trial = p.TrialLap(c.Id);
                if (!open && race <= 0) { PosterFit(sheet, size, new[] { "CLOSED" }, ZineFont.BarlowBold, 1.2f, ink, raceX, line, pad + w - raceX - W(.6f), TextAlignmentOptions.TopRight); continue; }
                PosterFit(sheet, size, new[] { LapClock(race) }, ZineFont.BarlowBold, 1.3f, ink, raceX, line, colW, TextAlignmentOptions.TopRight);
                PosterFit(sheet, size, new[] { LapClock(lap) }, ZineFont.BarlowSemiBold, 1.3f, ink, lapX, line, colW, TextAlignmentOptions.TopRight);
                PosterFit(sheet, size, new[] { LapClock(trial) }, ZineFont.BarlowSemiBold, 1.3f, trial > 0 && SkyjackRun.HeldMedals(c, p) >= 4 ? ZineTheme.Pink : ink, trialX, line, colW - W(.3f), TextAlignmentOptions.TopRight);
            }

            // The running score.
            float bx = pad + w + W(1.0f), by = StatsTop(pad), bh = bottom - by, m = W(1.0f), lineH;
            StatsStrip(sheet, size, bx, by, bandW, bh, 552, ZineTheme.Lit(ZineTheme.Gaffer)); by += m * .7f; float iw = bandW - m * 2f;
            PosterFit(sheet, size, new[] { "YOU : THE BAND" }, ZineFont.Anton, 1.7f, ZineTheme.Gold, bx + m, by, iw); by += Adv(1.7f) + W(.3f);
            lineH = (bh - m * 1.4f - Adv(1.7f) - W(.3f) - Adv(1.5f) - W(.9f)) / (BandNames.Length + 3);
            foreach (string name in BandNames)
            {
                int you = p.RivalYou(name), them = p.RivalThem(name);
                bool won = p.RivalSticker(name); float face = won ? Mathf.Min(lineH * .98f, W(2.1f)) : 0f; if (won) StickerPrint(sheet, size, name, bx + m + face * .5f, by + Adv(1.4f) * .5f, face, -6f, 1f);
                PosterFit(sheet, size, new[] { name }, ZineFont.BarlowBold, 1.4f, ZineTheme.PaperShown, bx + m + (won ? face + W(.3f) : 0f), by, iw * .5f - (won ? face + W(.3f) : 0f));
                PosterFit(sheet, size, new[] { you + " : " + them }, ZineFont.Anton, 1.6f, you > them ? ZineTheme.Gold : them > you ? ZineTheme.Enemy : ZineTheme.PaperShown, bx + m + iw * .5f, by, iw * .5f, TextAlignmentOptions.TopRight); by += lineH;
            }
            by += W(.5f); PosterFit(sheet, size, new[] { "HEADLINERS" }, ZineFont.Anton, 1.5f, ZineTheme.Gold, bx + m, by, iw); by += Adv(1.5f) + W(.2f);
            for (int r = 1; r <= 3; r++, by += lineH)
            {
                bool beaten = p.Beaten(HeadlinerId(r));
                PosterFit(sheet, size, new[] { SkyjackCourses.Headliners[r - 1] }, ZineFont.BarlowBold, 1.2f, ZineTheme.PaperShown, bx + m, by, iw * .64f);
                PosterFit(sheet, size, beaten ? new[] { "DOWN" } : new[] { "SOON" }, ZineFont.Marker, 1.1f, beaten ? ZineTheme.Gold : ZineTheme.PaperShown, bx + m + iw * .64f, by, iw * .36f, TextAlignmentOptions.TopRight);
            }
        }

        // ---------------------------------------------------------------- GUNS

        void StatsGuns(Transform sheet, Vector2 size, float pad, float bottom)
        {
            var service = ProgressionRuntime.Service; var list = new List<R26StatsWeapon>();
            foreach (var w in statsLife.Weapons.Values) if (w.Class != "environment") list.Add(w);
            list.Sort(delegate (R26StatsWeapon a, R26StatsWeapon b) { int c = b.Kills.CompareTo(a.Kills); if (c == 0) c = b.Damage.CompareTo(a.Damage); return c != 0 ? c : string.CompareOrdinal(a.Id, b.Id); });
            StatsHeading(sheet, size, pad, new[] { "THE GUNS" }, new[] { list.Count == 0 ? "Not a shot fired" : list.Count + (list.Count == 1 ? " gun has" : " guns have") + " seen the stage" });
            float inner = size.x - pad * 2f, y = StatsTop(pad);
            if (list.Count == 0) { StatsNothing(sheet, size, pad, y, bottom, "Your guns are cold.", "PLAY A MATCH AND THEY SHOW UP HERE"); return; }
            const int perPage = 6; int pages = (list.Count + perPage - 1) / perPage; statsWeaponPage = Mathf.Clamp(statsWeaponPage, 0, pages - 1);
            float headH = Adv(1.1f), rowH = (bottom - y - headH) / perPage; string[] heads = { "KILLS", "ON TARGET", "HEADSHOTS", "DAMAGE" }; float[] cols = { .50f, .62f, .75f, .87f }; float colW = inner * .12f;
            for (int i = 0; i < heads.Length; i++) PosterFit(sheet, size, new[] { heads[i] }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad + inner * cols[i], y, colW, TextAlignmentOptions.TopRight);
            y += headH; double top = 1; foreach (var w in list) top = Math.Max(top, w.Damage);
            for (int slot = 0; slot < perPage; slot++, y += rowH)
            {
                int index = statsWeaponPage * perPage + slot; if (index >= list.Count) break;
                var w = list[index]; float h = rowH - W(.35f), pictureW = W(7.6f), nx = pad + pictureW + W(1.2f), nw = inner * .5f - pictureW - W(1.4f);
                StatsStrip(sheet, size, pad, y, inner, h, 560 + slot, index == 0 ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown);
                Rect uv; var picture = GearIcon(w.Id, out uv);
                if (picture != null) CutOut(sheet, picture, uv, new Vector3(-size.x * .5f + pad + W(.6f) + pictureW * .5f, size.y * .5f - y - h * .5f, -.003f), new Vector2(pictureW * .94f, h * .80f));
                float line = y + Mathf.Max(W(.1f), (h - Adv(1.6f) - W(1.5f)) * .5f);
                PosterFit(sheet, size, new[] { Clean(w.Name, 24) }, ZineFont.Anton, 1.6f, ZineTheme.Toner, nx, line, nw);
                int step = service.MasteryStep(w.Id), need = service.MasteryNeed(step + 1); long points = service.Profile.Mastery(w.Id); float star = W(1.35f), my = line + Adv(1.6f);
                ZineStars.Row(sheet, size, nx, my, star, (1 << Mathf.Clamp(step, 0, 3)) - 1);
                PosterFit(sheet, size, new[] { need > 0 ? "MASTERY " + Thousands(points) + " / " + Thousands(need) : "MASTERED" }, ZineFont.BarlowSemiBold, 1.15f, ZineTheme.Toner, nx + star * 3.6f, my + W(.1f), nw - star * 3.6f);
                float num = y + (h - W(1.7f)) * .5f;
                string[] cells = { Thousands(w.Kills), w.Shots > 0 ? StatsPct(w.Accuracy) : "-", Thousands(w.Headshots), Thousands((long)w.Damage) };
                for (int i = 0; i < cells.Length; i++) PosterFit(sheet, size, new[] { cells[i] }, i == 0 ? ZineFont.Anton : ZineFont.BarlowBold, i == 0 ? 2.0f : 1.5f, ZineTheme.Toner, pad + inner * cols[i], num - (i == 0 ? W(.2f) : 0), colW - W(.4f), TextAlignmentOptions.TopRight);
                float bar = inner * .5f * (float)(w.Damage / top) - W(.8f);
                if (bar > .01f) StatsStrip(sheet, size, pad + inner * .5f, y + h - W(.55f), bar, W(.32f), 570 + slot, index == 0 ? ZineTheme.Toner : ZineTheme.Pink, ZineEdge.Clean, -.0025f, 2);
            }
            StatsPager(sheet, size, pad, pages, statsWeaponPage, "GUNS", delegate (int i) { statsWeaponPage = i; Build(); });
        }

        void StatsPager(Transform sheet, Vector2 size, float pad, int pages, int page, string what, Action<int> turn)
        {
            if (pages <= 1) return;
            var values = new string[pages]; for (int i = 0; i < pages; i++) values[i] = (i + 1) + " / " + pages;
            var lane = Track(ZineLane.Create(sheet, what, new Vector2(.60f, W(TargetDeg)), ZineZone.Wall, values, page, 575, .40f));
            FitCaption(lane, ZineTheme.MenuText, 1.05f); FitValue(lane); lane.Wrap = true; lane.name = "Stats pages"; lane.Changed += turn;
            Place(lane, size, size.x - pad - .60f, size.y - pad - W(BottomDeg) - W(.4f), lane.Size);
        }

        void StatsNothing(Transform sheet, Vector2 size, float pad, float y, float bottom, string marker, string plain)
        {
            float inner = size.x - pad * 2f, mid = (y + bottom) * .5f;
            PosterFit(sheet, size, new[] { marker }, ZineFont.Marker, 2.6f, ZineTheme.Pink, pad, mid - Adv(2.6f), inner, TextAlignmentOptions.Top);
            PosterFit(sheet, size, new[] { plain }, ZineFont.BarlowBold, 1.4f, ZineTheme.Toner, pad, mid + W(.6f), inner, TextAlignmentOptions.Top);
        }

        // ---------------------------------------------------------------- MATCHES

        static string StatsResult(R26StatsMatch m, R26StatsPlayer p)
        {
            if (m.Mode == "waves") return "WAVE " + Math.Max(1, m.Round);
            if (!m.Completed) return "LEFT EARLY";
            if (m.Teams == 0 && p.Placement > 0) return Ordinal(p.Placement);
            return p.Outcome == "win" ? "WIN" : p.Outcome == "draw" ? "DRAW" : "LOSS";
        }
        static bool StatsWon(R26StatsMatch m, R26StatsPlayer p) { return m.Completed && m.Mode != "waves" && (p.Outcome == "win" || m.Teams == 0 && p.Placement == 1); }

        void StatsMatches(Transform sheet, Vector2 size, float pad, float bottom, R26StatsRuntime rt)
        {
            int won = 0; foreach (var m in statsRecent) if (StatsWon(m, m.Players[0])) won++;
            StatsHeading(sheet, size, pad, new[] { "THE MATCHES" }, new[] { rt == null || !rt.Ready ? "Reading the log" : statsRecent.Count + " played, " + won + " won" });
            float inner = size.x - pad * 2f, y = StatsTop(pad);
            if (statsRecent.Count == 0) { StatsNothing(sheet, size, pad, y, bottom, "The stage is still clean.", "EVERY MATCH ON THIS HEADSET IS WRITTEN DOWN HERE"); return; }
            const int perPage = 7; int pages = (statsRecent.Count + perPage - 1) / perPage; statsListPage = Mathf.Clamp(statsListPage, 0, pages - 1);
            float headH = Adv(1.1f), rowH = (bottom - y - headH) / perPage; string[] heads = { "KILLS : DEATHS", "DAMAGE", "ON TARGET" }; float[] cols = { .58f, .74f, .87f }; float[] widths = { .15f, .12f, .12f };
            for (int i = 0; i < heads.Length; i++) PosterFit(sheet, size, new[] { heads[i] }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad + inner * cols[i], y, inner * widths[i], TextAlignmentOptions.TopRight);
            y += headH;
            for (int slot = 0; slot < perPage; slot++, y += rowH)
            {
                int index = statsListPage * perPage + slot; if (index >= statsRecent.Count) break;
                var m = statsRecent[index]; var p = m.Players[0]; float h = rowH - W(.35f), num = y + (h - W(1.5f)) * .5f; string id = m.MatchId; bool win = StatsWon(m, p);
                StatsStrip(sheet, size, pad, y, inner, h, 580 + slot, win ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown);
                PosterFit(sheet, size, new[] { StatsResult(m, p) }, ZineFont.Anton, 1.8f, ZineTheme.Toner, pad + W(.8f), num - W(.15f), inner * .13f);
                float tx = pad + inner * .16f, tw = inner * .41f, top = y + Mathf.Max(W(.1f), (h - Adv(1.45f) - W(1.5f)) * .5f);
                PosterFit(sheet, size, new[] { Clean(m.MapName, 26) }, ZineFont.BarlowBold, 1.45f, ZineTheme.Toner, tx, top, tw);
                var when = R26StatsJson.ParseUtc(m.EndedUtc);
                string date = when == DateTime.MinValue ? "" : when.ToLocalTime().ToString("MMM d HH:mm", StatsInv).ToUpperInvariant(), mode = Clean((m.ModeName ?? "").Replace("Offline ", ""), 26), clock = R26StatsBoards.Clock(m.Duration);
                PosterFit(sheet, size, new[] { mode + " · " + clock + " · " + date, mode + " · " + date, date }, ZineFont.BarlowSemiBold, 1.15f, ZineTheme.Toner, tx, top + Adv(1.45f), tw);
                string[] cells = { p.Kills + " : " + p.Deaths, Thousands((long)p.DamageDealt), p.Shots > 0 ? StatsPct(p.Accuracy) : "-" };
                for (int i = 0; i < cells.Length; i++) PosterFit(sheet, size, new[] { cells[i] }, i == 0 ? ZineFont.Anton : ZineFont.BarlowBold, i == 0 ? 1.8f : 1.5f, ZineTheme.Toner, pad + inner * cols[i], num, inner * widths[i] - W(.4f), TextAlignmentOptions.TopRight);
                var target = PosterTarget(sheet, size, "Match " + slot, pad, y, new Vector2(inner, h), 588 + slot, delegate { if (rt != null) statsDetail = rt.LoadMatch(id); Build(); });
                target.name = "Match row " + slot;
            }
            StatsPager(sheet, size, pad, pages, statsListPage, "PAGE", delegate (int i) { statsListPage = i; Build(); });
        }

        void StatsScoreSheet(Transform sheet, Vector2 size, float pad, float bottom)
        {
            var m = statsDetail; float inner = size.x - pad * 2f, y = StatsTop(pad);
            string self = null; var rt = R26StatsRuntime.Instance; if (rt != null) foreach (var line in rt.Index) if (line.MatchId == m.MatchId && line.Players.Count > 0) self = line.Players[0].Actor;
            var when = R26StatsJson.ParseUtc(m.EndedUtc); string winner = R26StatsBoards.Winner(m);
            StatsHeading(sheet, size, pad, new[] { Clean(m.MapName, 26) }, new[] { (m.ModeName ?? "") + ", " + R26StatsBoards.Clock(m.Duration), R26StatsBoards.Clock(m.Duration) });
            PosterFit(sheet, size, new[] { Clean(winner, 40) + (when == DateTime.MinValue ? "" : " · " + when.ToLocalTime().ToString("MMMM d, HH:mm", StatsInv).ToUpperInvariant()), Clean(winner, 40) }, ZineFont.BarlowBold, 1.4f, ZineTheme.Pink, pad, y, inner); y += Adv(1.4f) + W(.2f);
            string[] heads = { "KILLS", "DEATHS", "DAMAGE", "HIT %", "HEADS", "REVIVES" }; float colX = .46f, step = .09f;
            for (int i = 0; i < heads.Length; i++) PosterFit(sheet, size, new[] { heads[i] }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad + inner * (colX + step * i), y, inner * (step - .006f), TextAlignmentOptions.TopRight);
            y += Adv(1.1f); var notes = R26StatsBoards.Highlights(m); int shown = Math.Min(10, m.Players.Count); float notesH = notes.Count > 0 ? Adv(1.25f) * 2f + W(.6f) : 0f;
            float rowH = Mathf.Min(W(2.6f), (bottom - y - notesH) / Math.Max(1, shown));
            for (int i = 0; i < shown; i++, y += rowH)
            {
                var p = m.Players[i]; bool me = p.Actor == self; float h = rowH - W(.2f), line = y + (h - W(1.3f)) * .5f;
                StatsStrip(sheet, size, pad, y, inner, h, 595 + i, me ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown);
                PosterText(sheet, size, Math.Max(1, p.Placement).ToString(StatsInv), ZineFont.Anton, 1.4f, ZineTheme.Toner, pad + W(.6f), line, W(2f));
                PosterFit(sheet, size, new[] { Clean(p.Name, 22) }, ZineFont.BarlowBold, 1.35f, ZineTheme.Toner, pad + W(3f), line, inner * .40f - W(3f));
                string[] cells = { p.Kills.ToString(StatsInv), p.Deaths.ToString(StatsInv), Thousands((long)p.DamageDealt), p.Shots > 0 ? StatsPct(p.Accuracy) : "-", p.Headshots.ToString(StatsInv), p.RevivesGiven.ToString(StatsInv) };
                for (int c = 0; c < cells.Length; c++) PosterFit(sheet, size, new[] { cells[c] }, c == 0 ? ZineFont.Anton : ZineFont.BarlowSemiBold, 1.35f, ZineTheme.Toner, pad + inner * (colX + step * c), line, inner * (step - .012f), TextAlignmentOptions.TopRight);
            }
            y = Mathf.Max(y + W(.4f), bottom - notesH + W(.3f));
            for (int i = 0; i < notes.Count && i < 4; i++)
                PosterFit(sheet, size, new[] { notes[i].Key.ToUpperInvariant() + ": " + notes[i].Value, notes[i].Value }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Toner, pad + (i % 2) * inner * .5f, y + (i / 2) * Adv(1.25f), inner * .5f - W(1f));
        }

        // ---------------------------------------------------------------- SESSION

        void StatsSession(Transform sheet, Vector2 size, float pad, float bottom, R26StatsRuntime rt)
        {
            float inner = size.x - pad * 2f, y = StatsTop(pad), chipH = W(BottomDeg); var s = rt != null ? rt.ActiveSession : null;
            StatsHeading(sheet, size, pad, new[] { "SESSION" }, new[] { s != null ? "Tape is rolling" : "A whole night on one sheet" });
            StatsStrip(sheet, size, pad, y, inner, W(13f), 611, s != null ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown);
            float m = W(1.4f), ty = y + m;
            if (s == null)
            {
                PosterFit(sheet, size, new[] { "PLAY TOGETHER, THEN PRINT THE CARDS" }, ZineFont.Anton, 2.0f, ZineTheme.Toner, pad + m, ty, inner - m * 2f); ty += Adv(2.0f) + W(.4f);
                PosterWrap(sheet, size, "A session collects every match of the night. End it and this headset draws the cards: best shooter, guns, medic, nemesis, first blood." + (R26StatsRuntime.StoreCopy ? "" : " The host can post them to a Discord channel."), ZineFont.BarlowSemiBold, 1.5f, ZineTheme.Toner, pad + m, ty, inner - m * 2f, W(13f) - (ty - y) - W(.6f));
            }
            else
            {
                PosterFit(sheet, size, new[] { Clean(s.Name, 48) }, ZineFont.Anton, 2.0f, ZineTheme.Toner, pad + m, ty, inner - m * 2f); ty += Adv(2.0f) + W(.4f);
                int n = rt.SessionMatchCount; var started = R26StatsJson.ParseUtc(s.StartedUtc);
                PosterFit(sheet, size, new[] { n + (n == 1 ? " MATCH" : " MATCHES") + " SINCE " + started.ToLocalTime().ToString("HH:mm", StatsInv) }, ZineFont.BarlowBold, 1.6f, ZineTheme.Toner, pad + m, ty, inner - m * 2f);
            }
            y += W(13f) + W(1.2f); float half = (inner - W(1f)) * .5f, tabH = W(5.0f);
            var go = Track(ZineTearTab.Create(sheet, s == null ? "START A SESSION" : "END IT AND PRINT", new Vector2(s == null ? inner : half, tabH), ZineZone.Wall, true, 612)); go.name = "Session main";
            go.Activated += delegate { if (rt == null) return; if (rt.ActiveSession == null) rt.StartSession(null); else rt.EndSession(true); Build(); };
            Place(go, size, pad, y, go.Size);
            if (s != null)
            {
                var quiet = Track(ZineChip.Create(sheet, "END WITHOUT POSTING", new Vector2(half, chipH), ZineZone.Wall, 613)); FitCaption(quiet, ZineTheme.MenuText, 1.1f);
                quiet.Activated += delegate { rt.EndSession(false); Build(); }; Place(quiet, size, pad + half + W(1f), y + (tabH - chipH) * .5f, quiet.Size);
            }
            y += tabH + W(1.2f);
            string discord = rt == null || R26StatsRuntime.StoreCopy ? "" : (rt.DiscordStatus ?? "Discord: not configured") + (rt.DiscordPending > 0 ? ", " + rt.DiscordPending + " waiting" : "");
            PosterFit(sheet, size, new[] { discord.ToUpperInvariant() }, ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, y, inner); y += Adv(1.3f);
            if (rt != null && !string.IsNullOrEmpty(rt.LastSessionExport)) PosterFit(sheet, size, new[] { rt.LastSessionExport.ToUpperInvariant() }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad, y, inner);
        }
    }
}
#endif
