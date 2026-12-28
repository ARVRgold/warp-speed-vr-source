#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Warp Speed 0.3.0 progression on the zine wall:
    /// - the TOUR banner across the top of the home wall (level, XP bar, the next unlock or a waiting pick, TONIGHT, a rival);
    /// - the tally on the match results sheet (the XP lines, the new level, what opened).
    /// The numbers come from Progression.ProgressionRuntime; this file only draws them.
    /// </summary>
    public sealed partial class R23VrUI
    {
        static string Thousands(long n) { return n.ToString("#,0", CultureInfo.InvariantCulture); }
        static readonly string[] BandNames = { "TREBLE", "BASS", "ALTO", "TENOR", "REED" };

        void BuildTourBanner(Vector3 top, Vector2 size)
        {
            var service = ProgressionRuntime.Service;
            var p = Poster("Tour banner", top, size, ZineTheme.Lit(ZineTheme.Gaffer), 21);
            float pad = W(.9f), y = pad, flyerW = .57f, flyerH = size.y - pad * 1.5f, main = size.x - pad * 2f - flyerW * 2f - W(1.4f);

            // Top row: the level, the bar, the numbers.
            float leftW = .53f, midX = pad + leftW + W(.4f), midW = (main - leftW - W(1.2f)) * (Speed.Pit.PitCareer.Newcomer ? .50f : 1f);
            PosterFit(p, size, new[] { "TOUR · LEVEL " + service.Level, "LEVEL " + service.Level }, ZineFont.Anton, 2.0f, ZineTheme.Gold, pad, y, leftW);
            long into = service.XpIntoLevel, need = Math.Max(1, service.XpForNextLevel);
            float barH = W(1.0f), fraction = Mathf.Clamp01((float)into / need);
            var track = TornMesh.Attach(p, "XP bar track", TornMesh.Get(new Vector2(midW, barH), 23, ZineEdge.Tape, ZineTheme.Lit(ZineTheme.Faded)), ZineMaterials.World, -.002f, 1);
            track.transform.localPosition = new Vector3(-size.x * .5f + midX + midW * .5f, size.y * .5f - y - W(.4f) - barH * .5f, -.002f);
            if (fraction > .01f)
            {
                float fillW = midW * fraction;
                var fill = TornMesh.Attach(p, "XP bar fill", TornMesh.Get(new Vector2(fillW, barH * .78f), 24, ZineEdge.Clean, ZineTheme.Gold), ZineMaterials.World, -.0025f, 2);
                fill.transform.localPosition = new Vector3(-size.x * .5f + midX + fillW * .5f, size.y * .5f - y - W(.4f) - barH * .5f, -.0025f);
            }
            string numbers = Thousands(into) + " / " + Thousands(need) + " XP";
            string note = ProgressionRuntime.LoadError != null ? "PROGRESS OFF: CATALOG DID NOT LOAD"
                : ProgressionRuntime.Store.LoadedFrom == "recovered" ? "SAVE WAS DAMAGED: NEW PROFILE"
                : service.UnlockAll ? numbers + " · DEV: ALL OPEN"
                : service.XpScale > 1 ? numbers + " · DEV: XP x" + service.XpScale.ToString("0", CultureInfo.InvariantCulture)
                : numbers;
            PosterFit(p, size, new[] { note, numbers }, ZineFont.BarlowSemiBold, 1.1f,
                note == numbers || note.StartsWith(numbers, StringComparison.Ordinal) ? ZineTheme.PaperShown : ZineTheme.Enemy, midX, y + W(1.7f), midW);

            // Bottom row: a pick that is waiting, or what the next level opens with its picture.
            float rowY = pad + Adv(2.0f) + W(.5f), rowH = size.y - rowY - pad * .7f;
            if (service.PicksOwed > 0)
            {
                var pick = Track(ZineTearTab.Create(p, "PICK ONE OF THREE", new Vector2(main, rowH), ZineZone.Wall, false, 22));
                pick.name = "Tour pick"; pick.Activated += delegate { picksLater = false; ShowWall(WallView.Picks); };
                Place(pick, size, pad, rowY, pick.Size);
            }
            else
            {
                var group = service.NextGroup();
                if (group.Count == 0)
                {
                    PosterFit(p, size, new[] { "EVERYTHING IS OPEN" }, ZineFont.BarlowBold, 1.4f, ZineTheme.Gold, pad, rowY + W(.2f), main);
                    PosterFit(p, size, new[] { "VOLUME 11, gold times and rivals are still out there", "Now play for the gold" }, ZineFont.Marker, 1.2f, ZineTheme.PaperShown, pad, rowY + Adv(1.4f) + W(.2f), main);
                }
                else
                {
                    float shot = 0f; var big = group[0]; foreach (var u in group) if (u.Big) { big = u; break; }
                    Rect uv; bool icon; var picture = WarpArt.Of(big.Id, out uv, out icon);
                    if (picture != null) { shot = rowH * 1.45f; NextPicture(p, size, picture, uv, icon, pad, rowY, new Vector2(shot, rowH)); shot += W(.5f); }
                    PosterFit(p, size, new[] { "NEXT · LEVEL " + group[0].Level, "LEVEL " + group[0].Level }, ZineFont.BarlowBold, 1.2f, ZineTheme.Gold, pad + shot, rowY + W(.1f), main - shot);
                    var names = new List<string> { service.Catalog.NameOf(big.Id) }; foreach (var u in group) if (u != big) names.Add(service.Catalog.NameOf(u.Id));
                    names.Add("ONE PICK");
                    var wordings = new List<string> { string.Join(" · ", names.ToArray()) };
                    for (int keep = names.Count - 1; keep >= 1; keep--) wordings.Add(string.Join(" · ", names.GetRange(0, keep).ToArray()) + " +" + (names.Count - keep));
                    PosterFit(p, size, wordings.ToArray(), ZineFont.Anton, 1.45f, ZineTheme.PaperShown, pad + shot, rowY + W(.1f) + Adv(1.2f), main - shot);
                }
            }
            if (!Speed.Pit.PitCareer.Newcomer) BuildTonightFlyer(p, size, size.x - pad - flyerW * 2f - W(.7f), pad * .7f, new Vector2(flyerW, flyerH)); // on the first start START HERE hangs there
            BuildRivalFlyer(p, size, size.x - pad - flyerW, pad * .7f, new Vector2(flyerW, flyerH));
        }

        /// <summary>A small picture on the dark tape: prints fill their frame, cut-outs sit on a scrap of paper.</summary>
        void NextPicture(Transform poster, Vector2 size, Texture picture, Rect uv, bool icon, float x, float y, Vector2 box)
        {
            if (!icon) { ArtStrip(poster, size, picture, x, y, box, "next", 25); return; }
            var at = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.002f);
            TornMesh.Attach(poster, "Scrap", TornMesh.Get(box, 26, ZineEdge.Torn, ZineTheme.PaperShown), ZineMaterials.World, -.002f, 1).transform.localPosition = at;
            CutOut(poster, picture, uv, at + new Vector3(0, 0, -.0006f), new Vector2(box.x * .9f, box.y * .8f));
        }

        /// <summary>A cut-out picture (clear background) fitted into a box, drawn over whatever paper is there.</summary>
        MeshRenderer CutOut(Transform parent, Texture picture, Rect uv, Vector3 at, Vector2 box, float dim = 1f)
        {
            var m = ZineMaterials.Photo(picture, 0f);
            m.SetFloat("_Backdrop", 0f); m.SetFloat("_ZWrite", 0f); m.renderQueue = 3000;
            m.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha); m.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            float b = ZineTheme.PaperBrightness * dim; m.color = new Color(b, b, b, 1f);
            m.mainTextureScale = uv.size; m.mainTextureOffset = uv.position;
            float aspect = uv.width * picture.width / Mathf.Max(1e-4f, uv.height * picture.height), area = box.x / box.y;
            var fit = aspect > area ? new Vector2(box.x, box.x / aspect) : new Vector2(box.y * aspect, box.y);
            var r = TornMesh.Attach(parent, "Cut-out " + picture.name, TornMesh.Get(fit, 0, ZineEdge.Clean, Color.white), m, at.z, 2);
            r.transform.localPosition = at; TornMesh.Owns(r, m); return r;
        }

        /// <summary>A small flyer taped on a poster: paper, one target, room to print on. Coordinates run from its own top left.</summary>
        Transform Flyer(Transform poster, Vector2 size, string name, float x, float y, Vector2 box, Color paper, int seed, float tilt, Action tap)
        {
            var root = Child(poster, name);
            root.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.004f); root.localRotation = Quaternion.Euler(0, 0, tilt);
            TornMesh.Sheet(root, name + " paper", box, seed, ZineEdge.Torn, paper, ZineMaterials.World, .0015f);
            if (tap != null) PosterTarget(root, box, name, 0, 0, box, seed + 1, tap);
            return root;
        }

        /// <summary>The loop answers this: start tonight's event.</summary>
        public event Action<TonightEvent> TonightRequested;

        void BuildTonightFlyer(Transform poster, Vector2 size, float x, float y, Vector2 box)
        {
            var e = SpeedTonight.Now; float pad = W(.6f), art = box.y - pad * 2f, artW = art * .84f, tx = pad + artW + W(.6f), tw = box.x - tx - pad;
            Action go = null; if (TonightRequested != null && !InRoomUi) go = delegate { TonightRequested(e); };
            var f = Flyer(poster, size, "Tonight flyer", x, y, box, ZineTheme.PaperShown, 27, .8f, go);
            ArtStrip(f, box, WarpArt.Art("modes", "tonight"), pad, pad, new Vector2(artW, art), "TONIGHT", 28);
            float ty = pad;
            PosterFit(f, box, new[] { "TONIGHT · " + e.Verb, "TONIGHT" }, ZineFont.BarlowBold, 1.15f, ZineTheme.Pink, tx, ty, tw); ty += Adv(1.15f);
            PosterFit(f, box, new[] { e.Title, e.Title.Replace("SOUNDHOLE ", "").Replace("GHOST TRAIN ", "").Replace("STATIC ", "") }, ZineFont.Anton, 1.6f, ZineTheme.Toner, tx, ty, tw); ty += Adv(1.6f);
            PosterFit(f, box, e.TwistShort == null ? new[] { e.Twist } : new[] { e.Twist, e.TwistShort }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Toner, tx, ty, tw);
            double best = SpeedTonight.Best; SpeedTapes.Score friend;
            if (SpeedTapes.TonightBest(out friend) && friend.Points > best) { ty += Adv(1.25f); PosterFit(f, box, new[] { friend.Name.ToUpperInvariant() + " HAS " + Thousands((long)friend.Points), Thousands((long)friend.Points) + " TO BEAT" }, ZineFont.BarlowBold, 1.15f, ZineTheme.Enemy, tx, ty, tw); }
            NameScrap(f, box, new[] { best > 0 ? "BEST " + Thousands((long)best) : "+400 XP" }, pad + artW * .5f, pad + art - W(.7f), artW + W(.6f), 30, 4f, ZineFont.Anton, 1.15f);
        }

        void BuildRivalFlyer(Transform poster, Vector2 size, float x, float y, Vector2 box)
        {
            var profile = ProgressionRuntime.Service.Profile; string caller = null; int most = 0; string top = null;
            foreach (var n in BandNames)
            {
                if (caller == null && profile.RivalChallenge(n)) caller = n;
                int met = profile.RivalYou(n) + profile.RivalThem(n); if (met > most) { most = met; top = n; }
            }
            float pad = W(.6f), tw = box.x - pad * 2f; string who = caller ?? top;
            Action go = null;
            if (caller != null && !InRoomUi) { string name = caller; go = delegate { StartRacePlan(DuelPlan(name)); }; }
            var f = Flyer(poster, size, "Rival flyer", x, y, box, caller != null ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperShown, 29, -1.1f, go);
            if (who == null)
            {
                float down = pad + Adv(1.7f) + Adv(1.0f) + W(.2f) + Adv(1.4f), high = box.y - down - pad * .6f, each = Mathf.Min(high, tw / BandNames.Length);
                if (each > W(1.6f)) for (int i = 0; i < BandNames.Length; i++) StickerPrint(f, box, BandNames[i], pad + tw * (i + .5f) / BandNames.Length, down + high * .5f, each * .96f, (i & 1) == 0 ? -7f : 6f, 1f);
                PosterFit(f, box, new[] { "THE BAND" }, ZineFont.Anton, 1.7f, ZineTheme.Toner, pad, pad, tw);
                PosterFit(f, box, new[] { "TREBLE BASS ALTO TENOR REED", "FIVE RIVALS" }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad, pad + Adv(1.7f), tw);
                PosterFit(f, box, new[] { "\"Never heard of you.\"" }, ZineFont.Marker, 1.4f, ZineTheme.Pink, pad, pad + Adv(1.7f) + Adv(1.0f) + W(.2f), tw);
                return;
            }
            int you = profile.RivalYou(who), them = profile.RivalThem(who);
            // Their sticker: bright once it is on your glider, a ghost of it until then.
            float face = Mathf.Min(box.y * .5f, tw * .3f); bool won = profile.RivalSticker(who);
            StickerPrint(f, box, who, box.x - pad - face * .5f, caller != null ? box.y - pad - face * .5f : pad + face * .5f, face, 7f, won || caller != null ? 1f : .42f); tw -= face + W(.4f);
            PosterFit(f, box, new[] { who }, ZineFont.Anton, 1.8f, ZineTheme.Toner, pad, pad, tw);
            PosterFit(f, box, new[] { "YOU " + you + " · " + who + " " + them }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, pad, pad + Adv(1.8f), tw);
            string say = caller != null ? "WANTS YOU ALONE" : profile.RivalSticker(who) ? "\"Keep the sticker.\"" : you > them ? "\"That was luck.\"" : you < them ? "\"Still following me?\"" : "\"Who's counting?\"";
            PosterFit(f, box, caller != null ? new[] { say, "COME ALONE" } : new[] { say }, ZineFont.Marker, 1.35f, caller != null ? ZineTheme.Toner : ZineTheme.Pink, pad, pad + Adv(1.8f) + Adv(1.2f), tw);
            if (caller != null) { var s = ZineStamp.Create(f, "1 ON 1", ZineZone.Wall, 1.25f, 30, ZineTheme.Pink); s.transform.localPosition = new Vector3(box.x * .3f, box.y * .27f, -.004f); s.transform.localRotation = Quaternion.Euler(0, 0, 9f); }
        }

        /// <summary>A rival's die-cut sticker on a flyer, by its middle.</summary>
        void StickerPrint(Transform flyer, Vector2 box, string rival, float x, float y, float size, float tilt, float bright)
        {
            var picture = WarpArt.Art("icons", rival.ToLowerInvariant()); if (picture == null) return;
            CutOut(flyer, picture, new Rect(0, 0, 1, 1), new Vector3(-box.x * .5f + x, box.y * .5f - y, -.0022f), new Vector2(size, size), bright).transform.localRotation = Quaternion.Euler(0, 0, tilt);
        }

        /// <summary>One on one, on the track the rival likes best of those you have open.</summary>
        static RacePlan DuelPlan(string name)
        {
            int k = Array.IndexOf(BandNames, name); var open = new List<SkyjackCourse>(); foreach (var c in SkyjackCourses.All) if (RaceCareer.Open(c)) open.Add(c);
            return new RacePlan { Course = open.Count > 0 ? open[k * 2 % open.Count] : SkyjackCourses.All[0], Duel = Mathf.Max(0, k), Heading = name + " WANTS YOU ALONE" };
        }

        // ---- the tally on the results sheet

        ProgressionAward resultsTally;
        /// <summary>The loop hands over the award of the match that just ended (null when a new match starts or ends unscored).</summary>
        public void SetResultsTally(ProgressionAward award) { resultsTally = award; }
        const int TallyRows = 6;

        /// <summary>Extra sheet height the tally needs (0 without one).</summary>
        float TallyHeight()
        {
            var a = resultsTally; if (a == null) return 0f;
            int rows = Mathf.Min(a.Lines.Count, TallyRows);
            return W(.6f) + Adv(2.0f) + rows * Adv(1.15f) + Adv(1.3f) + (a.Opened.Count > 0 ? Adv(1.25f) : 0f) + TallyExtras(a, ProgressionRuntime.Service, false).Count * Adv(1.25f) + W(.6f);
        }

        /// <summary>The rest of what a match brought: a pick to take, new coats for your guns, patches. On the ticket (short) also what opened.</summary>
        internal static List<string> TallyExtras(ProgressionAward a, ProgressionService service, bool ticket)
        {
            var lines = new List<string>(); if (a == null || service == null) return lines;
            if (service.PicksOwed > 0) lines.Add(ticket ? "PICK ONE OF THREE" : "A REWARD IS WAITING AT HOME");
            for (int i = 0; i < a.Mastery.Count && i < 2; i++)
            {
                var m = a.Mastery[i];
                lines.Add(Stats.R26StatsNames.Weapon(m.Weapon).ToUpperInvariant() + (m.Skin ? ": NEW COAT" : ": MASTERY " + m.Step));
            }
            for (int i = 0; i < a.Patches.Count && i < 2; i++) lines.Add("PATCH: " + a.Patches[i].Name.ToUpperInvariant());
            if (ticket) for (int i = 0; i < a.Opened.Count && i < 2; i++) lines.Add("NEW: " + (service.Catalog.NameOf(a.Opened[i].Id) ?? "").ToUpperInvariant());
            return lines;
        }

        /// <summary>Draws the tally from <paramref name="y"/> down; returns the new y.</summary>
        float BuildTally(Transform sheet, Vector2 size, float pad, float y, float inner)
        {
            var a = resultsTally; if (a == null) return y;
            y += W(.6f);
            PosterText(sheet, size, "+" + Thousands(a.Total) + " XP", ZineFont.Anton, 2.0f, ZineTheme.Pink, pad, y, inner); y += Adv(2.0f);
            // The biggest lines first; the rest fold into one.
            var lines = new List<ProgressionLine>(a.Lines);
            lines.Sort(delegate (ProgressionLine l, ProgressionLine r) { return r.Xp.CompareTo(l.Xp); });
            if (lines.Count > TallyRows)
            {
                long rest = 0; for (int i = TallyRows - 1; i < lines.Count; i++) rest += lines[i].Xp;
                int more = lines.Count - (TallyRows - 1);
                lines.RemoveRange(TallyRows - 1, lines.Count - (TallyRows - 1));
                lines.Add(new ProgressionLine(more + " MORE", rest));
            }
            float valueW = W(5.0f);
            foreach (var line in lines)
            {
                PosterFit(sheet, size, new[] { line.Label }, ZineFont.Barlow, 1.15f, ZineTheme.Toner, pad, y, inner - valueW);
                PosterText(sheet, size, (line.Xp >= 0 ? "+" : "") + Thousands(line.Xp), ZineFont.BarlowBold, 1.15f, ZineTheme.Toner, pad + inner - valueW, y, valueW, TextAlignmentOptions.TopRight);
                y += Adv(1.15f);
            }
            var service = ProgressionRuntime.Service;
            string level = (a.LeveledUp ? "LEVEL UP · " : "") + "TOUR LEVEL " + a.LevelAfter + " · " + Thousands(service.XpIntoLevel) + " / " + Thousands(service.XpForNextLevel) + " XP";
            PosterFit(sheet, size, new[] { level, "TOUR LEVEL " + a.LevelAfter }, ZineFont.BarlowBold, 1.3f, a.LeveledUp ? ZineTheme.Pink : ZineTheme.Toner, pad, y, inner); y += Adv(1.3f);
            if (a.Opened.Count > 0)
            {
                var names = new List<string>(); foreach (var u in a.Opened) names.Add(service.Catalog.NameOf(u.Id));
                var wordings = new List<string> { "OPENED: " + string.Join(", ", names.ToArray()) };
                for (int keep = names.Count - 1; keep >= 1; keep--) wordings.Add("OPENED: " + string.Join(", ", names.GetRange(0, keep).ToArray()) + " +" + (names.Count - keep));
                wordings.Add(names.Count + " NEW UNLOCKS");
                PosterFit(sheet, size, wordings.ToArray(), ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Pink, pad, y, inner); y += Adv(1.25f);
            }
            foreach (string line in TallyExtras(a, service, false)) { PosterFit(sheet, size, new[] { line, line }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Toner, pad, y, inner); y += Adv(1.25f); }
            return y + W(.6f);
        }
    }
}
#endif
