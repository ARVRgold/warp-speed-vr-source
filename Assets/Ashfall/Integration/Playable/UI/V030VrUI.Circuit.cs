#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>THE CIRCUIT (0.3.0 spec 5.4): twelve flyers in four tiers, and the one you are looking at on the right.</summary>
    public sealed partial class R23VrUI
    {
        string gigShown; bool quickShown; // 0.5.1: the same page has QUICK MATCH, too
        const float CircuitWidth = 2.24f, CircuitHeight = SheetHeight;

        /// <summary>For captures and tests.</summary>
        public void OpenCircuit(string gig) { quickShown = gig == "quick"; gigShown = quickShown ? null : gig; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Circuit); }

        Texture GigPicture(SpeedGig g)
        {
            Texture t = g.Boss != null ? WarpArt.Art("bosses", g.Boss) : WarpArt.Art("gigs", g.Id);
            return t != null ? t : WarpArt.Map(g.Map);
        }

        void BuildCircuitSheet()
        {
            title.text = "";
            HangSetlist("V030 circuit", SheetDrop);
            var size = new Vector2(CircuitWidth, CircuitHeight); var profile = ProgressionRuntime.Service.Profile;
            var sheet = Poster("Circuit sheet", new Vector3(0, CircuitHeight * .5f, 0), size, ZineTheme.PaperShown, 401);
            var shown = SpeedGigs.Find(gigShown) ?? SpeedGigs.Next() ?? SpeedGigs.All[0]; gigShown = shown.Id;
            float pad = SetlistPad, y = pad, chipH = W(BottomDeg), gridW = 1.46f, headW = .30f;
            PosterFit(sheet, size, new[] { "THE CIRCUIT" }, ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, gridW * .6f);
            PosterFit(sheet, size, new[] { SpeedGigs.Stars + " / 36" }, ZineFont.Anton, 1.9f, ZineTheme.Pink, pad + gridW * .5f, y + W(.4f), gridW * .5f - W(2.6f), TextAlignmentOptions.TopRight);
            ZineStars.Row(sheet, size, pad + gridW - W(2.1f), y + W(.6f), W(2.0f), 1, 1);
            y += Adv(2.6f) + W(.3f);
            float bottom = size.y - pad - chipH - W(.8f), gap = W(.55f), tierH = (bottom - y + gap) / 4f, cw = (gridW - headW - gap * 2f) / 3f, ch = tierH - gap;
            for (int tier = 1; tier <= 4; tier++)
            {
                bool open = SpeedGigs.TierOpen(tier); float top = y + (tier - 1) * tierH, hw = headW - W(.6f);
                PosterFit(sheet, size, new[] { SpeedGigs.Tiers[tier - 1] }, ZineFont.Anton, 1.6f, open ? ZineTheme.Toner : ZineTheme.OffInk, pad, top + W(.5f), hw);
                if (open)
                {
                    PosterFit(sheet, size, new[] { SpeedGigs.TierStars(tier) + " / 9" }, ZineFont.BarlowBold, 1.5f, ZineTheme.Toner, pad, top + W(.6f) + Adv(1.6f), hw);
                    ZineStars.Row(sheet, size, pad + W(4.2f), top + W(.5f) + Adv(1.6f), W(1.5f), SpeedGigs.TierStars(tier) > 0 ? 1 : 0, 1);
                }
                else
                {
                    int part = 0; foreach (var words in (ProgressionRuntime.LockReason("circuit:" + tier) ?? "LOCKED").Split(new[] { " OR " }, StringSplitOptions.None))
                    { int cut = words.IndexOf(" (", StringComparison.Ordinal); PosterFit(sheet, size, new[] { (part > 0 ? "OR " : "") + (cut > 0 ? words.Substring(0, cut) : words).Replace("GIG STARS", "STARS") }, ZineFont.BarlowBold, 1.35f, ZineTheme.StampRed, pad, top + W(.6f) + Adv(1.6f) + part++ * Adv(1.35f), hw); }
                }
                int col = 0;
                foreach (var g in SpeedGigs.All)
                {
                    if (g.Tier != tier) continue;
                    var gig = g; string why = SpeedGigs.Why(g); int seed = 402 + g.Number;
                    var card = Track(ZinePhotoCard.Create(sheet, g.Title, GigPicture(g), null, new Vector2(cw, ch), ZineZone.Wall, null, seed));
                    card.name = "Gig " + g.Id; FitCaption(card, 1.3f, 1.0f); card.FitPhoto(new Rect(0, 0, 1, 1), false); card.SetRestHalftone(0f);
                    if (why != null) card.SetLocked(true);
                    card.SetChosen(g == shown && !quickShown);
                    card.Activated += delegate { gigShown = gig.Id; quickShown = false; Build(); };
                    float x = pad + headW + col * (cw + gap); Place(card, size, x, top, card.Size);
                    if (profile.GigDone(g.Id)) ZineStars.Row(card.transform, card.Size, card.Size.x - ZineStars.Step(W(1.6f)) * 3f - W(.6f), W(.6f), W(1.6f), profile.GigStarBits(g.Id), 3, true);
                    if (g.Boss != null)
                    {
                        NameScrap(card.transform, card.Size, new[] { "BOSS" }, cw * .18f, W(1.1f), cw * .5f, seed + 20, 7f, ZineFont.Anton, 1.1f, why != null);
                    }
                    col++;
                }
            }
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.37f, chipH), ZineZone.Wall, 430));
            back.Activated += WallHome; Place(back, size, pad, size.y - pad - chipH, back.Size);
            float way = (gridW - .37f - W(1.0f) - W(.6f)) * .5f, wx = pad + .37f + W(1.0f);
            var shows = Track(ZineChip.Create(sheet, "THE SHOWS", new Vector2(way, chipH), ZineZone.Wall, 435)); shows.name = "Chip SHOWS"; FitCaption(shows, 1.7f, 1.2f); shows.SetChosen(!quickShown); shows.Activated += delegate { quickShown = false; Build(); }; Place(shows, size, wx, size.y - pad - chipH, shows.Size);
            var quick = Track(ZineChip.Create(sheet, "QUICK MATCH", new Vector2(way, chipH), ZineZone.Wall, 436)); quick.name = "Chip QUICK MATCH"; FitCaption(quick, 1.7f, 1.2f); quick.SetChosen(quickShown); quick.Activated += delegate { quickShown = true; Build(); }; Place(quick, size, wx + way + W(.6f), size.y - pad - chipH, quick.Size);
            if (quickShown) QuickPanel(sheet, size, pad + gridW + W(1.2f), pad); else GigPanel(sheet, size, shown, pad + gridW + W(1.2f), pad);
            LayerHomeWall();
        }

        /// <summary>QUICK MATCH where a show would stand: the same buttons as on the poster, larger.</summary>
        void QuickPanel(Transform sheet, Vector2 size, float x, float y)
        {
            float w = size.x - x - SetlistPad, h = size.y - y - SetlistPad, m = W(.9f); var paper = TornMesh.Attach(sheet, "Quick panel", TornMesh.Get(new Vector2(w, h), 437, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1); paper.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            QuickHalf(sheet, size, x + m, y + m, w - m * 2f, y + h - m, ZineTheme.PaperShown);
        }

        void GigPanel(Transform sheet, Vector2 size, SpeedGig g, float x, float y)
        {
            float w = size.x - x - SetlistPad, h = size.y - y - SetlistPad, m = W(.7f), inner = w - m * 2f; string why = SpeedGigs.Why(g);
            var panelPaper = TornMesh.Attach(sheet, "Gig panel", TornMesh.Get(new Vector2(w, h), 431, ZineEdge.Torn, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0015f, 1);
            panelPaper.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            var profile = ProgressionRuntime.Service.Profile; float tx = x + m, ty = y + m, art = inner * .66f, tear = W(TearDeg);
            ArtStrip(sheet, size, GigPicture(g), tx, ty, new Vector2(inner, art), g.Title, 432); ty += art + W(.7f);
            PosterFit(sheet, size, new[] { g.JobWord + " · " + SpeedGigs.Tiers[g.Tier - 1], g.JobWord }, ZineFont.BarlowBold, 1.2f, ZineTheme.Pink, tx, ty, inner); ty += Adv(1.2f);
            PosterFit(sheet, size, new[] { g.Title }, ZineFont.Anton, 2.3f, ZineTheme.Gold, tx, ty, inner); ty += Adv(2.3f) + W(.2f);
            int bits = profile.GigStarBits(g.Id); float star = W(1.8f), lineH = y + h - m - tear - W(.6f) - (star + W(.35f)) * 3f - ty - W(.3f);
            PosterWrap(sheet, size, g.Line, ZineFont.Marker, 1.4f, ZineTheme.PaperShown, tx, ty, inner, lineH); ty += lineH + W(.3f);
            for (int i = 0; i < 3; i++)
            {
                ZineStars.Row(sheet, size, tx, ty, star, bits >> i & 1, 1, true);
                PosterFit(sheet, size, new[] { g.Stars[i] }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.PaperShown, tx + star + W(.6f), ty + W(.2f), inner - star - W(.6f)); ty += star + W(.35f);
            }
            float bottom = y + h - m - tear;
            if (why != null)
            {
                PosterFit(sheet, size, new[] { why == "NOT IN THIS BUILD" ? "THIS MAP IS MISSING" : why }, ZineFont.BarlowBold, 1.35f, ZineTheme.StampRed, tx, bottom + W(1.2f), inner);
                return;
            }
            var play = Track(ZineTearTab.Create(sheet, profile.GigDone(g.Id) ? "PLAY IT AGAIN" : "PLAY GIG", new Vector2(inner, tear), ZineZone.Wall, false, 434));
            play.name = "Tear tab PLAY GIG"; play.Activated += delegate { StartGig(g); };
            if (InRoomUi) play.SetInteractable(false, "Gigs are for one");
            Place(play, size, tx, bottom, play.Size);
        }
    }
}
#endif
