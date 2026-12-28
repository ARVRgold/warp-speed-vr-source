#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Integration.Playable.UI.Zine;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Warp Speed 0.3.0: what you do not own yet looks the same everywhere. A locked thing is a gray photocopy with a red stamp
    /// (LEVEL 12, PICK, PATCH); tapping it says how to get it, and a card from the pick deck can be PINNED so that it is always one
    /// of your next three. Also here: the gear sheet's index tabs, the GLIDERS page, gun mastery on the skins row and the trail
    /// lanes, which only offer what is yours.
    /// </summary>
    public sealed partial class R23VrUI
    {
        static string OutfitUnlockId(string id) { return "outfit:" + id; }
        static void MarkSeenNow(string id) { if (ProgressionRuntime.IsNew(id)) { ProgressionRuntime.MarkSeen(id); ProgressionRuntime.Save(); } }

        /// <summary>Stamps a card with its lock (and PINNED), or with NEW. True when it is locked.</summary>
        bool StampLock(ZinePhotoCard card, string id, int seed)
        {
            string stamp = ProgressionRuntime.LockStamp(id);
            if (stamp == null)
            {
                if (ProgressionRuntime.IsNew(id)) CornerStamp(card, "NEW", ZineTheme.Pink, 1.0f, seed);
                return false;
            }
            card.SetLocked(true);
            bool pinned = ProgressionRuntime.Service.Pinned == id;
            var s = ZineStamp.CreateScrap(card.transform, stamp, ZineZone.Wall, 1.3f, seed);
            s.transform.localPosition = new Vector3(0, card.Size.y * (pinned ? .02f : .06f), -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, -7f);
            if (pinned) CornerStamp(card, "PINNED", ZineTheme.Pink, 1.0f, seed + 3);
            return true;
        }

        void CornerStamp(ZinePhotoCard card, string text, Color ink, float cap, int seed)
        {
            var s = ZineStamp.CreateScrap(card.transform, text, ZineZone.Wall, cap, seed, ink);
            s.transform.localPosition = new Vector3(card.Size.x * (text.Length > 4 ? .2f : .32f), card.Size.y * .36f, -.0065f); s.transform.localRotation = Quaternion.Euler(0, 0, 6f);
        }

        /// <summary>A tap on something you do not own: pins it when it can be pinned, otherwise a dull thunk.</summary>
        void TapLocked(string id)
        {
            var service = ProgressionRuntime.Service;
            bool pinned = service.Pinned == id;
            if (pinned) ProgressionRuntime.Pin(null);
            else if (!service.CanPin(id) || !ProgressionRuntime.Pin(id)) { SpeedModifierBus.RaiseSfx("locked_thunk", Vector3.zero, .7f); return; }
            SpeedModifierBus.RaiseSfx("sticker_slap", Vector3.zero, .8f);
            Build();
        }

        // ---------------------------------------------------------------- index tabs

        bool gearGliders;
        static readonly string[] GearTabNames = { "KIT", "GLIDERS", "OUTFITS", "PAINT" };

        /// <summary>The four index tabs on the top edge of the gear sheet. A reason closes a tab.</summary>
        void BuildGearTabs(Transform sheet, Vector2 size, int chosen, string outfitsClosed, string paintClosed, string paintWeapon)
        {
            const float left = .27f, gap = .015f; float tabH = W(BottomDeg), tabW = (size.x - left - .03f - gap * 3f) / 4f; // the top edge is 2.5-2.65 m away: 3.6 degrees at the board keeps 3 there
            for (int i = 0; i < GearTabNames.Length; i++)
            {
                int tab = i;
                var t = Track(ZineIndexTab.Create(sheet, GearTabNames[i], new Vector2(tabW, tabH), ZineZone.Wall, 132 + i));
                if (i == chosen) t.SetChosen(true);
                else t.Activated += delegate { OpenGearTab(tab, paintWeapon); };
                string closed = i == 2 ? outfitsClosed : i == 3 ? paintClosed : null;
                if (closed != null && i != chosen) t.SetInteractable(false, closed);
                Place(t, size, left + i * (tabW + gap), -tabH + W(.2f), t.Size);
            }
        }

        void OpenGearTab(int tab, string paintWeapon)
        {
            StopGearPaint();
            bool onSheet = Page == R23UiPage.Weapons || preMatchKitOpen || DeathKitOpen;
            if (tab <= 1)
            {
                if (!onSheet) OpenGear();
                gearGliders = tab == 1; gliderShowRow = tab == 1 ? GliderRowToShow() : -1; Build();
            }
            else if (tab == 2) { gearGliders = false; if (Page == R23UiPage.Appearance) Build(); else OpenAppearance(); }
            else
            {
                gearGliders = false;
                if (Page == R23UiPage.Appearance) OutfitPaint(); else GearPaint(paintWeapon ?? GearViewed());
            }
        }

        // ---------------------------------------------------------------- GLIDERS

        /// <summary>The GLIDERS page (captures and tests open it directly).</summary>
        public void OpenGliders() { if (Page != R23UiPage.Weapons) OpenGear(); gearGliders = true; gliderShowRow = GliderRowToShow(); Build(); }

        void BuildGliderSheet(bool preMatch)
        {
            HangSetlist("V030 gliders");
            zineWall.localPosition += new Vector3(-GearGalleryShift * zineWall.localScale.x, (GearHeight - GearSetlistBottom) * .5f * zineWall.localScale.y, 0);
            var size = new Vector2(GearWidth, GearHeight);
            var sheet = Poster("Gear sheet", new Vector3(0, GearHeight * .5f, 0), size, ZineTheme.PaperShown, 137);
            BuildGearTabs(sheet, size, 1, DeathKitOpen ? "Outfits wait for the lobby" : null, "Pick a gun or an outfit to paint", null);
            float pad = GearPad, inner = size.x - pad * 2f, y = pad;
            PosterText(sheet, size, "PICK YOUR WINGS", ZineFont.Anton, 2.0f, ZineTheme.Toner, pad, y, inner * .6f);
            PosterFit(sheet, size, new[] { "THEY FLY DIFFERENTLY. NONE IS THE BEST ONE.", "NONE IS THE BEST ONE" }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad + inner * .42f, y + W(.6f), inner * .58f, TMPro.TextAlignmentOptions.TopRight);
            y += Adv(2.0f) + W(.6f);
            float chipH = W(BottomDeg + .4f), bottom = size.y - pad - chipH - W(1.0f), gap = GearCardGap, rowGap = W(1.0f);
            // 0.4.0: ten of them in one scroll window, two rows in view, like the outfit wall.
            const float barW = .014f, barGap = .022f;
            var gliders = SpeedGliders.All; string equipped = SpeedGliders.Current.Id; int rows = (gliders.Length + GliderColumns - 1) / GliderColumns;
            float cw = (inner - (rows > GliderRows ? barW + barGap : 0f) - gap * (GliderColumns - 1)) / GliderColumns, rowH = (bottom - y - rowGap) / GliderRows, textH = Adv(1.35f) + Adv(1.15f) * 2f + W(.3f), ch = rowH - textH;
            float pitch = rowH + rowGap, margin = W(.45f), first = y;
            var scroll = TrackScroll(ZineScroll.Create(sheet, "Glider scroll", size.y * .5f - (y - margin), size.y * .5f - (bottom + margin), pitch, rows, GliderRows, gliderScrollY, delegate (int row, Transform parent)
            {
                for (int i = row * GliderColumns; i < Mathf.Min(gliders.Length, (row + 1) * GliderColumns); i++) GliderCard(parent, size, gliders[i], i, equipped, pad + (i % GliderColumns) * (cw + gap), first + row * pitch, new Vector2(cw, ch));
                return true;
            }));
            scroll.Moved += delegate (float v) { gliderScrollY = v; };
            if (gliderShowRow >= 0) { scroll.ShowRow(gliderShowRow); gliderShowRow = -1; }
            gliderScrollY = scroll.Offset;
            scroll.AddBar(size.x * .5f - pad - barW * .5f, barW, 178);
            var back = Track(ZineChip.Create(sheet, preMatch || DeathKitOpen ? "MY KIT" : "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 190));
            back.Activated += delegate { gearGliders = false; if (preMatch || DeathKitOpen) Build(); else SetPage(returnPage); };
            Place(back, size, pad, size.y - pad - chipH, back.Size);
            LayerHomeWall();
        }

        const int GliderColumns = 3, GliderRows = 2;
        float gliderScrollY; int gliderShowRow = -1;

        /// <summary>The row the page opens on: the first glider you have not looked at yet, else the one you fly.</summary>
        static int GliderRowToShow()
        {
            for (int i = 0; i < SpeedGliders.All.Length; i++) if (ProgressionRuntime.IsNew("glider:" + SpeedGliders.All[i].Id)) return i / GliderColumns;
            return SpeedGliders.CurrentIndex / GliderColumns;
        }

        void GliderCard(Transform sheet, Vector2 size, SpeedGliders.Stats g, int i, string equipped, float x, float top, Vector2 photo)
        {
            string id = g.Id, unlock = "glider:" + id; float cw = photo.x;
            var picture = Resources.Load<Texture2D>("Warp030/gliders/" + id);
            var card = Track(ZinePhotoCard.Create(sheet, g.Name, picture, null, photo, ZineZone.Wall, "FLYING", 180 + i));
            card.name = "Glider card " + id;
            if (picture != null) card.FitPhoto(new Rect(0, 0, 1, 1), false);
            card.SetRestHalftone(0f);
            FitCaption(card, 1.4f, 1.15f);
            bool locked = StampLock(card, unlock, 180 + i);
            card.SetChosen(!locked && id == equipped);
            card.Activated += delegate
            {
                if (locked) { TapLocked(unlock); return; }
                MarkSeenNow(unlock); SpeedGliders.Equip(id); SpeedModifierBus.RaiseSfx("glider_open", Vector3.zero, .7f); Build();
            };
            Place(card, size, x, top, card.Size);
            float ty = top + photo.y + W(.25f);
            string reason = locked ? ProgressionRuntime.LockReason(unlock) : null;
            PosterFit(sheet, size, new[] { reason ?? "\"" + g.Feels + "\"", "\"" + g.Feels + "\"" }, ZineFont.Marker, 1.35f, locked ? ZineTheme.StampRed : ZineTheme.Toner, x, ty, cw); ty += Adv(1.35f);
            if (g.Better == "Nothing") { PosterFit(sheet, size, new[] { "Good at everything" }, ZineFont.BarlowSemiBold, 1.15f, ZineTheme.Toner, x, ty, cw); return; }
            PosterFit(sheet, size, GliderWords("+ ", g.Better), ZineFont.BarlowBold, 1.15f, ZineTheme.Toner, x, ty, cw); ty += Adv(1.15f);
            PosterFit(sheet, size, GliderWords("- ", g.Worse), ZineFont.BarlowBold, 1.15f, ZineTheme.StampRed, x, ty, cw);
        }

        static string[] GliderWords(string sign, string text) { int dot = text.IndexOf(". ", System.StringComparison.Ordinal); return dot < 0 ? new[] { sign + text } : new[] { sign + text, sign + text.Substring(0, dot) }; }

        // ---------------------------------------------------------------- guns you do not own, and mastery

        /// <summary>Where the skins would be, a gun you do not own says how to get it.</summary>
        void BuildLockedGun(Transform sheet, Vector2 size, string weapon, string name, float x, float y, float width)
        {
            string id = ProgressionRuntime.WeaponUnlockId(weapon), reason = ProgressionRuntime.LockReason(id) ?? "";
            var service = ProgressionRuntime.Service;
            PosterFit(sheet, size, new[] { "HOW TO GET THE " + name, "HOW TO GET IT" }, ZineFont.Anton, 1.6f, ZineTheme.Toner, x, y + W(.5f), width); y += W(TargetDeg) + W(.5f);
            foreach (string part in reason.Split(new[] { " OR " }, System.StringSplitOptions.None))
            {
                PosterFit(sheet, size, new[] { "· " + part }, ZineFont.BarlowBold, 1.35f, ZineTheme.StampRed, x, y, width); y += Adv(1.35f);
            }
            if (!service.CanPin(id)) return;
            y += W(.5f);
            bool pinned = service.Pinned == id;
            var pin = Track(ZineChip.Create(sheet, pinned ? "UNPIN" : "PIN IT", new Vector2(.34f, W(TargetDeg)), ZineZone.Wall, 176));
            pin.name = "Pin it"; pin.SetChosen(pinned);
            pin.Activated += delegate { TapLocked(id); };
            Place(pin, size, x, y, pin.Size);
            PosterFit(sheet, size, pinned ? new[] { "PINNED: IT WILL BE ONE OF YOUR NEXT THREE CARDS", "ONE OF YOUR NEXT THREE CARDS" } : new[] { "IT WILL BE ONE OF YOUR NEXT THREE CARDS", "ONE OF YOUR NEXT THREE" },
                ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, x + .37f, y + W(.9f), width - .37f);
        }

        /// <summary>"SKINS FOR THE TRIPLET · 62 / 100" while a mastery step is still closed.</summary>
        static string[] SkinHeading(string weapon, string name, int skins)
        {
            var service = ProgressionRuntime.Service; int step = service.MasteryStep(weapon) + 1, need = service.MasteryNeed(step);
            if (need > 0 && !service.UnlockAll)
            {
                string points = service.Profile.Mastery(weapon).ToString("0", CultureInfo.InvariantCulture) + " / " + need.ToString(CultureInfo.InvariantCulture);
                return new[] { "SKINS FOR " + name + " · MASTERY " + points, "SKINS · MASTERY " + points, "MASTERY " + points };
            }
            return new[] { "SKINS FOR " + name + " · TAP TO WEAR", "SKINS FOR " + name, "SKINS · TAP TO WEAR", "SKINS" };
        }

        /// <summary>The mastery step a skin needs: the standard one 0, then 1, 2 and 3 in the order they are listed.</summary>
        static int SkinStep(IList<R26WeaponSkinOption> skins, int index, string standard)
        {
            if (skins[index].Id == standard || skins[index].Free) return 0;
            int step = 0; for (int i = 0; i <= index; i++) if (skins[i].Id != standard && !skins[i].Free) step++;
            return step;
        }

        void StampMastery(ZinePhotoCard card, string weapon, int step, int seed)
        {
            card.SetLocked(true);
            int need = ProgressionRuntime.Service.MasteryNeed(step);
            var s = ZineStamp.CreateScrap(card.transform, need > 0 ? need.ToString(CultureInfo.InvariantCulture) + " POINTS" : "LOCKED", ZineZone.Wall, 1.2f, seed);
            s.transform.localPosition = new Vector3(0, card.Size.y * .06f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, -7f);
        }

        // ---------------------------------------------------------------- trails

        static string TrailId(bool pattern, int i)
        {
            string name = (pattern ? SpeedTrailStyles.PatternNames : SpeedTrailStyles.ColorNames)[i].ToLowerInvariant();
            return (pattern ? "trail-pattern:" : "trail-color:") + name.Replace(" / ", "-").Replace(' ', '-');
        }

        void BuildTrailLane(Transform sheet, Vector2 size, bool pattern, float x, float width, float y, float height)
        {
            var names = pattern ? SpeedTrailStyles.PatternNames : SpeedTrailStyles.ColorNames;
            int worn = pattern ? SpeedTrailStyles.LocalPattern : SpeedTrailStyles.LocalColorChoice, at = 0;
            var open = new List<int>();
            for (int i = 0; i < names.Length; i++) if (i == worn || ProgressionRuntime.IsUnlocked(TrailId(pattern, i))) { if (i == worn) at = open.Count; open.Add(i); }
            string caption = (pattern ? "TRAIL" : "COLOR") + (open.Count < names.Length ? " · " + open.Count + " OF " + names.Length : "");
            var lane = Track(ZineLane.Create(sheet, caption, new Vector2(width, height), ZineZone.Wall, open.ConvertAll(i => names[i]).ToArray(), at, pattern ? 170 : 171, .3f));
            lane.name = pattern ? "Lane TRAIL" : "Lane TRAIL COLOUR";
            FitCaption(lane, ZineTheme.MenuText, 1.15f);
            FitValue(lane);
            lane.Changed += delegate (int i)
            {
                int pick = open[Mathf.Clamp(i, 0, open.Count - 1)];
                MarkSeenNow(TrailId(pattern, pick));
                if (pattern) SpeedTrailStyles.SetLocalPattern(pick); else SpeedTrailStyles.SetLocalColor(pick);
                RefreshOutfitTrailPreview();
            };
            Place(lane, size, x, y, lane.Size);
        }
    }
}
#endif
