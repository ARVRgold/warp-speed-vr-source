#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 6, mockups/03-gear-loadout-weapons.png): GEAR is one CUT &amp; PASTE clipboard sheet. It replaces the
    /// R23 Weapons page (drag grid + skin list) and the pre-match "CHOOSE YOUR STARTING LOADOUT" page with the same sheet:
    /// index tabs KIT / OUTFITS / PAINT, YOUR KIT (three slot photo cards) on the left, the open slot's catalogue on the right
    /// (FAMILY filter, photo cards three by two, ◂ PAGE ▸ for any number of guns), the viewed gun's skins as photo cards
    /// (tap = wear; ◂ ▸ only pages), RANDOM KIT and MAP'S OWN KIT (they set the kit, never start a match), BACK bottom left and,
    /// before a match, the DROP IN tear bottom right. Tapping a gun puts it in the open slot (same SpeedStartingLoadout save)
    /// and shows it on the gallery stand. Guns, skins and items without a photo print a NO PHOTO YET card (never blank).
    /// Until the STAND zone exists (PLAN step 7) the sheet hangs on the wall; on the Weapons page it sits left of the menu
    /// anchor so the gallery stand on the right stays in view.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float GearWidth = 1.70f, GearHeight = 1.66f, GearPad = .04f, GearLeftWidth = .46f, GearColumnGap = .05f;
        const float GearSlotCardHeight = .29f, GearCardHeight = .30f, GearSkinHeight = .27f, GearCardGap = .04f;
        const int GearColumns = 3, GearRows = 2, GearPerPage = GearColumns * GearRows, GearSkinsPerPage = 3;
        /// <summary>The gear sheet moves this far left of the anchor (the gallery / avatar stand is .45-1.2 m right of it).</summary>
        const float GearGalleryShift = .54f;
        /// <summary>The sheet grows upward from the setlist's bottom edge (its bottom row stays above -22 degrees).</summary>
        const float GearSetlistBottom = 1.29f;
        static readonly string[] GearSlotNames = { "PRIMARY", "SIDEARM", "ITEM" };
        int gearSlot, gearPage, gearSkinPage, gearFamily, gearShowRow = -1;
        float gearScrollY; // 0.2.0 b3: the catalogue scrolls (ZineScroll) instead of paging; gearPage is its top row
        string gearViewedId, gearOptionSeen, gearLastViewed;

        /// <summary>Gear sheet state for captures and tests: open slot, the catalogue's top row and row count (it scrolls).</summary>
        public int GearSlot { get { return gearSlot; } }
        public int GearPage { get { return zineScroll != null && Page != R23UiPage.Appearance ? zineScroll.TopRow : gearPage; } }
        public int GearPages { get; private set; }
        public int GearCatalogueCount { get; private set; }
        public string GearViewedWeapon { get { return GearViewed(); } }

        static string[] GearSlotItems(int slot) { return slot == 0 ? SpeedStartingLoadout.Primaries : slot == 1 ? SpeedStartingLoadout.Sidearms : SpeedStartingLoadout.Consumables; }
        static string GearSlotItem(int slot) { return slot == 0 ? SpeedStartingLoadout.Primary : slot == 1 ? SpeedStartingLoadout.Sidearm : SpeedStartingLoadout.Item; }
        static bool GearIsBlade(string id) { return id == "knife" || id == "katana" || id == "excalibur" || id == "cyberblade"; }

        void ResetGearSheet()
        {
            gearSlot = 0; gearPage = 0; gearSkinPage = 0; gearFamily = 0; gearScrollY = 0f; gearShowRow = -1; gearGliders = false;
            gearViewedId = null; gearOptionSeen = null; gearLastViewed = null;
        }

        /// <summary>Opens GEAR on slot 1 with the kit's primary on the gallery stand.</summary>
        void OpenGear()
        {
            ResetGearSheet();
            GearView(SpeedStartingLoadout.Primary);
            OpenSubpage(R23UiPage.Weapons);
        }

        string GearViewed()
        {
            if (ViewingGearStand && options.Count > 0)
            {
                // The Weapons page's own viewed gun (BrowseWeapon, the rig, NetBot) wins when it changes underneath the sheet.
                string option = options[Mathf.Clamp(weaponChoice, 0, options.Count - 1)].Id;
                if (option != gearOptionSeen) { gearOptionSeen = option; gearViewedId = option; }
            }
            return gearViewedId ?? GearSlotItem(gearSlot);
        }

        void GearView(string id)
        {
            gearViewedId = id;
            bool matched = false;
            for (int i = 0; i < options.Count; i++)
                if (options[i].Id == id) { weaponChoice = i; gearOptionSeen = id; matched = true; break; }
            if (!matched && options.Count > 0)
                gearOptionSeen = options[Mathf.Clamp(weaponChoice, 0, options.Count - 1)].Id;
        }

        /// <summary>The open slot's catalogue. On the Weapons page slot 1 also lists any gallery gun that is not a kit choice (skins only).</summary>
        List<string> GearCatalogue(int slot)
        {
            var list = new List<string>(GearSlotItems(slot));
            if (slot == 0 && Page == R23UiPage.Weapons)
                foreach (var option in options)
                    if (Array.IndexOf(SpeedStartingLoadout.Primaries, option.Id) < 0 && Array.IndexOf(SpeedStartingLoadout.Sidearms, option.Id) < 0
                        && Array.IndexOf(SpeedStartingLoadout.Consumables, option.Id) < 0 && !list.Contains(option.Id)) list.Add(option.Id);
            return list;
        }

        static List<ZineFamily> GearFamilies(List<string> ids)
        {
            var found = new List<ZineFamily>();
            foreach (ZineFamily f in Enum.GetValues(typeof(ZineFamily)))
                foreach (var id in ids) if (ZineTheme.FamilyOf(id) == f) { found.Add(f); break; }
            return found;
        }

        string GearLabel(string id)
        {
            foreach (var o in options) if (o.Id == id && Array.IndexOf(SpeedStartingLoadout.Primaries, id) < 0 && Array.IndexOf(SpeedStartingLoadout.Sidearms, id) < 0) return Clean(o.Label, 20).ToUpperInvariant();
            return SpeedStartingLoadout.Label(id);
        }

        /// <summary>The GEAR sheet (Weapons page) or, with <paramref name="preMatch"/>, the same sheet before a match with DROP IN.</summary>
        void BuildGearSheet(bool preMatch)
        {
            title.text = "";
            string viewed = GearViewed();
            if (!preMatch && GearPainting(R26PaintMode.Weapon))
            {
                // PAINT tab: the freehand brush controls on the same sheet (V020VrUI.Paint.cs).
                var studio = R26PaintStudio.Instance;
                BuildPaintSheet(R26PaintMode.Weapon, studio != null && !string.IsNullOrEmpty(studio.Profile) ? studio.Profile : viewed);
                return;
            }
            BindWeaponSkinEvents(); weaponPickerRefresh = false;
            if (gearGliders) { BuildGliderSheet(preMatch); return; } // V030VrUI.Locks.cs
            bool deathKit = DeathKitOpen; // FEEDBACK-b3 item 4: the death screen's KIT card (V020VrUI.DeathKit.cs)
            bool kitEditable = deathKit || ShouldShowPreMatchKit();
            string kitLocked = LanMapHostOnly ? "The host sets the kit" : MatchRulesLocked ? "A match is running" : "This map sets the kit";

            // The viewed gun moved (tap, BrowseWeapon): open the slot that holds it and the page it is on.
            if (viewed != gearLastViewed)
            {
                gearLastViewed = viewed;
                if (!GearCatalogue(gearSlot).Contains(viewed))
                    for (int s = 0; s < 3; s++) if (GearCatalogue(s).Contains(viewed)) { gearSlot = s; gearFamily = 0; break; }
                gearSkinPage = -1;
                var shown = GearFiltered(GearCatalogue(gearSlot));
                int at = shown.IndexOf(viewed);
                if (at < 0 && gearFamily != 0) { gearFamily = 0; shown = GearFiltered(GearCatalogue(gearSlot)); at = shown.IndexOf(viewed); }
                if (at >= 0) gearShowRow = at / GearColumns; // scroll it into view
            }

            HangSetlist(preMatch || deathKit ? "V020 gear kit" : "V020 gear");
            zineWall.localPosition += new Vector3(-GearGalleryShift * zineWall.localScale.x, (GearHeight - GearSetlistBottom) * .5f * zineWall.localScale.y, 0);
            var size = new Vector2(GearWidth, GearHeight);
            var sheet = Poster("Gear sheet", new Vector3(0, GearHeight * .5f, 0), size, ZineTheme.PaperShown, 131);
            float pad = GearPad;

            // Index tabs above the top edge: KIT (front), GLIDERS, OUTFITS, PAINT.
            bool paintable = !preMatch && !deathKit && R26WeaponSkins.IsSkinnable(viewed) && !GearLocked(viewed);
            BuildGearTabs(sheet, size, 0, deathKit ? "Outfits wait for the lobby" : null,
                paintable ? null : preMatch || deathKit ? "Paint from GEAR on the home wall" : GearLocked(viewed) ? "Not yours yet" : "This one cannot be painted", viewed);

            BuildGearKit(sheet, size, kitEditable, kitLocked);
            BuildGearCatalogue(sheet, size, viewed, kitEditable);
            BuildGearSkins(sheet, size, viewed);

            // BACK bottom left, RANDOM KIT and MAP'S OWN KIT beside it, DROP IN bottom right before a match.
            float chipH = W(BottomDeg + .4f), bottom = size.y - pad, x = pad; // BACK is the far corner (2.75 m on the Weapons page)
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 160));
            back.Activated += delegate { if (deathKit) CloseDeathKit(); else if (preMatch) ClosePreMatchLoadout(); else SetPage(returnPage); };
            Place(back, size, x, bottom - chipH, back.Size); x += .33f;
            var random = Track(ZineChip.Create(sheet, "RANDOM KIT", new Vector2(.32f, chipH), ZineZone.Wall, 161));
            FitCaption(random, ZineTheme.MenuText, 1.15f);
            random.Activated += delegate { SpeedStartingLoadout.Randomize(); SpeedStartingLoadout.Enabled = true; GearView(GearSlotItem(gearSlot)); Build(); };
            Place(random, size, x, bottom - chipH, random.Size); x += .35f;
            var mapKit = Track(ZineChip.Create(sheet, "MAP'S OWN KIT", new Vector2(.40f, chipH), ZineZone.Wall, 162));
            FitCaption(mapKit, ZineTheme.MenuText, 1.15f);
            mapKit.SetChosen(!SpeedStartingLoadout.Enabled);
            mapKit.Activated += delegate { SpeedStartingLoadout.Enabled = !SpeedStartingLoadout.Enabled; Build(); };
            Place(mapKit, size, x, bottom - chipH, mapKit.Size);
            if (!kitEditable) { random.SetInteractable(false, kitLocked); mapKit.SetInteractable(false, kitLocked); }
            if (deathKit) mapKit.SetInteractable(false, "Your next life uses your own kit");
            if (preMatch)
            {
                float dropW = .40f, dropH = W(TearDeg);
                var drop = Track(ZineTearTab.Create(sheet, "DROP IN", new Vector2(dropW, dropH), ZineZone.Wall, false, 163));
                drop.Activated += delegate { LaunchWithSelectedLoadout(SpeedStartingLoadout.Enabled); };
                if (!CanStartSelectedMatch) drop.SetInteractable(false, SelectedMapId == null ? "Pick a map first" : "Wait for the room");
                Place(drop, size, size.x - pad - dropW, bottom - dropH, drop.Size);
            }
            LayerHomeWall();
        }

        List<string> GearFiltered(List<string> all)
        {
            var families = GearFamilies(all);
            gearFamily = Mathf.Clamp(gearFamily, 0, families.Count);
            // 0.3.0: what you own first, the photocopies after it.
            var mine = all.FindAll(id => !GearLocked(id)); mine.AddRange(all.FindAll(GearLocked));
            if (gearFamily == 0) return mine;
            var f = families[gearFamily - 1];
            return mine.FindAll(id => ZineTheme.FamilyOf(id) == f);
        }

        void GearOpenSlot(int slot)
        {
            gearSlot = slot; gearFamily = 0; gearPage = 0; gearScrollY = 0f;
            GearView(GearSlotItem(slot));
            Build();
        }

        /// <summary>0.3.0 progression on a GEAR card: a gray photocopy with its stamp while locked, a pink NEW until first picked.</summary>
        void GearProgressStamp(ZinePhotoCard card, string id, int seed) { StampLock(card, Progression.ProgressionRuntime.WeaponUnlockId(id), seed); }
        static bool GearLocked(string id) { return !Progression.ProgressionRuntime.IsWeaponUnlocked(id); }

        void GearPick(string id, bool kitEditable)
        {
            if (GearLocked(id))
            {
                // The first tap puts it on the stand and says how to get it; a second tap pins it.
                if (GearViewed() == id) TapLocked(Progression.ProgressionRuntime.WeaponUnlockId(id));
                else { SpeedModifierBus.RaiseSfx("locked_thunk", Vector3.zero, .7f); GearView(id); gearLastViewed = id; gearSkinPage = 0; }
                Build(); return;
            }
            var items = GearSlotItems(gearSlot);
            Progression.ProgressionRuntime.MarkWeaponSeen(id);
            if (kitEditable && Array.IndexOf(items, id) >= 0)
            {
                SpeedStartingLoadout.Enabled = true;
                if (gearSlot == 0) SpeedStartingLoadout.SetPrimary(id);
                else if (gearSlot == 1) SpeedStartingLoadout.SetSidearm(id);
                else SpeedStartingLoadout.SetItem(id);
            }
            GearView(id);
            gearLastViewed = id; // stay on this page and slot
            gearSkinPage = -1;
            Build();
        }

        void GearPaint(string weapon)
        {
            GearView(weapon);
            OpenGearPaint(R26PaintMode.Weapon, weapon);
        }

        ZinePhotoCard GearPhotoCard(Transform sheet, string id, Vector2 size, string stamp, int seed)
        {
            var worn = WornPhoto(id, out var uv); var texture = worn != null ? worn : GearIcon(id, out uv); // in the skin you gave it
            var family = ZineTheme.FamilyOf(id);
            var card = Track(ZinePhotoCard.Create(sheet, GearLabel(id), texture, family == ZineFamily.Other ? (ZineFamily?)null : family, size, ZineZone.Wall, stamp, seed));
            card.name = "Gear card " + id;
            if (worn != null) card.FitPrint(uv); else if (texture != null) card.FitPhoto(uv, true, GearIsBlade(id));
            if (texture != null) card.SetRestHalftone(0f); // the guns are painted: show it
            FitCaption(card, ZineTheme.MenuText, 1.05f);
            return card;
        }

        /// <summary>Mounts a clean, aspect-fitted toner silhouette of a kit item (gun, grenade or heal) onto a HomeWall kit chip.</summary>
        bool AttachKitSilhouette(ZineChip chip, string id, Vector2 chipSize)
        {
            if (chip == null || string.IsNullOrEmpty(id)) return false;
            var texture = GearIcon(id, out var uv);
            if (texture == null || uv.width <= 0f || uv.height <= 0f) return false;
            var face = chip.transform.Find("Face") ?? chip.transform;
            var iconArea = new Vector2(chipSize.x * .86f, chipSize.y * .78f);
            var m = ZineMaterials.Photo(texture, 1f);
            m.SetColor("_HalftonePaper", ZineTheme.PaperDarkShown);
            m.SetColor("_HalftoneInk", ZineTheme.Toner);
            m.SetFloat("_Silhouette", 1f);
            float texAspect = uv.width * texture.width / (uv.height * texture.height), area = iconArea.x / iconArea.y;
            float sx = uv.width, sy = uv.height;
            if (texAspect > area) sy = uv.height * texAspect / area; else sx = uv.width * area / texAspect;
            float ox = uv.center.x - sx * .5f, oy = uv.center.y - sy * .5f;
            if (GearIsBlade(id)) { ox += sx; oy += sy; sx = -sx; sy = -sy; }
            m.mainTextureScale = new Vector2(sx, sy);
            m.mainTextureOffset = new Vector2(ox, oy);
            var quad = TornMesh.Attach(face, "Kit silhouette " + id, TornMesh.Get(iconArea, 0, ZineEdge.Clean, Color.white), m, -.0006f, 2);
            quad.transform.localPosition = new Vector3(0, 0, -.0006f); TornMesh.Owns(quad, m);
            return true;
        }

        /// <summary>The gun's inventory picture and its inked area (cached with the old weapon grid's icons), or null: NO PHOTO YET.</summary>
        Texture2D GearIcon(string id, out Rect uv)
        {
            bool cached = inventoryTextures.TryGetValue(id, out var texture);
            if (!weaponIconUv.TryGetValue(id, out uv))
            {
                uv = new Rect(0, 0, 1, 1);
                var bytes = Ashfall.Integration.Playable.Input.R23WeaponWheelIcons.Read(id);
                if (bytes != null)
                {
                    var readable = new Texture2D(2, 2, TextureFormat.RGBA32, false, false);
                    if (readable.LoadImage(bytes))
                    {
                        uv = WeaponInkBounds(readable);
                        if (!cached || texture == null)
                        {
                            texture = readable; texture.filterMode = FilterMode.Bilinear; texture.wrapMode = TextureWrapMode.Clamp; texture.Apply(false, true);
                            inventoryTextures[id] = texture; cached = true;
                        }
                    }
                    if (readable != texture) Destroy(readable);
                }
                weaponIconUv[id] = uv;
            }
            if (!cached) inventoryTextures[id] = texture;
            return texture;
        }

        void BuildGearKit(Transform sheet, Vector2 size, bool kitEditable, string kitLocked)
        {
            float pad = GearPad, w = GearLeftWidth, y = pad;
            PosterText(sheet, size, "YOUR KIT", ZineFont.Anton, 2.0f, ZineTheme.Toner, pad, y, w); y += Adv(2.0f);
            // The left column is the far side of the sheet (up to 2.7 m on the Weapons page): its text is 1.3 degrees at the board.
            string note = !kitEditable ? kitLocked.ToUpperInvariant() : DeathKitOpen ? "YOU RESPAWN WITH THIS KIT" : SpeedStartingLoadout.Enabled ? "TAP A SLOT TO CHANGE IT" : "THE MAP PICKS YOUR KIT";
            PosterFit(sheet, size, new[] { note, DeathKitOpen ? "NEXT LIFE" : SpeedStartingLoadout.Enabled ? "TAP A SLOT" : "MAP'S KIT" }, ZineFont.BarlowSemiBold, 1.3f, kitEditable ? ZineTheme.Toner : ZineTheme.Enemy, pad, y, w);
            y += Adv(1.3f) + W(.3f);
            for (int s = 0; s < 3; s++)
            {
                int slot = s;
                PosterText(sheet, size, "SLOT " + (s + 1) + " · " + GearSlotNames[s], ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, y, w); y += Adv(1.3f) + W(1.4f); // clear of the open card's ring
                var card = GearPhotoCard(sheet, GearSlotItem(s), new Vector2(w, GearSlotCardHeight), "OPEN", 140 + s);
                card.name = "Slot card " + s;
                card.SetChosen(s == gearSlot);
                card.Activated += delegate { GearOpenSlot(slot); };
                Place(card, size, pad, y, card.Size);
                y += GearSlotCardHeight + W(.6f);
            }
        }

        void BuildGearCatalogue(Transform sheet, Vector2 size, string viewed, bool kitEditable)
        {
            float pad = GearPad, rx = pad + GearLeftWidth + GearColumnGap, rw = size.x - pad - rx, y = pad;
            PosterFit(sheet, size, new[] { "SLOT " + (gearSlot + 1) + " · " + GearSlotNames[gearSlot], GearSlotNames[gearSlot] }, ZineFont.Anton, 2.0f, ZineTheme.Toner, rx, y, rw);
            y += Adv(2.0f);

            var all = GearCatalogue(gearSlot);
            var families = GearFamilies(all);
            var shown = GearFiltered(all);
            int rows = Mathf.Max(1, (shown.Count + GearColumns - 1) / GearColumns);
            GearPages = rows; GearCatalogueCount = shown.Count;
            float laneH = W(TargetDeg), familyW = .48f;
            if (families.Count > 1)
            {
                var values = new string[families.Count + 1];
                values[0] = "ALL";
                for (int i = 0; i < families.Count; i++) values[i + 1] = ZineTheme.FamilyLabel(families[i]);
                var lane = Track(ZineLane.Create(sheet, "FAMILY", new Vector2(familyW, laneH), ZineZone.Wall, values, gearFamily, 150, .38f));
                FitValue(lane);
                lane.Changed += delegate (int i) { gearFamily = i; gearPage = 0; gearScrollY = 0f; Build(); };
                Place(lane, size, rx, y, lane.Size);
            }
            else PosterText(sheet, size, shown.Count + (gearSlot == 2 ? " ITEMS" : " TO PICK"), ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, rx, y + W(.9f), familyW);
            if (rows > GearRows)
                PosterText(sheet, size, "STICK OR DRAG TO SCROLL", ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, rx + familyW + .03f, y + W(.9f), rw - familyW - .03f, TMPro.TextAlignmentOptions.TopRight);
            y += laneH + W(.9f);

            // 0.2.0 b3 (author: "reinstate the nice scrolling"): every gun of the slot in one scroll window, two rows in view.
            const float barW = .014f, barGap = .022f;
            float gridW = rows > GearRows ? rw - barW - barGap : rw;
            float cw = (gridW - GearCardGap * (GearColumns - 1)) / GearColumns, rowGap = W(1.0f), pitch = GearCardHeight + rowGap, margin = W(.8f);
            float winTop = size.y * .5f - (y - margin), winBottom = size.y * .5f - (y + GearRows * GearCardHeight + (GearRows - 1) * rowGap + margin);
            string inSlot = GearSlotItem(gearSlot);
            float top = y;
            var scroll = TrackScroll(ZineScroll.Create(sheet, "Gear catalogue scroll", winTop, winBottom, pitch, rows, GearRows, gearScrollY, delegate (int row, Transform parent)
            {
                bool any = false;
                for (int col = 0; col < GearColumns; col++)
                {
                    int i = row * GearColumns + col;
                    if (i >= shown.Count) break;
                    any = true;
                    string id = shown[i];
                    var card = GearPhotoCard(parent, id, new Vector2(cw, GearCardHeight), "IN KIT", 152 + i % 48);
                    card.SetChosen(id == inSlot && SpeedStartingLoadout.Enabled);
                    card.Activated += delegate { GearPick(id, kitEditable); };
                    GearProgressStamp(card, id, 300 + i % 48);
                    Place(card, size, rx + col * (cw + GearCardGap), top + row * pitch, card.Size);
                }
                return any;
            }));
            scroll.Moved += delegate (float v) { gearScrollY = v; gearPage = scroll.TopRow; };
            if (gearShowRow >= 0) { scroll.ShowRow(gearShowRow); gearShowRow = -1; }
            gearScrollY = scroll.Offset; gearPage = scroll.TopRow;
            scroll.AddBar(-size.x * .5f + rx + rw - barW * .5f, barW, 158);
        }

        void BuildGearSkins(Transform sheet, Vector2 size, string viewed)
        {
            float pad = GearPad, rx = pad + GearLeftWidth + GearColumnGap, rw = size.x - pad - rx;
            float y = pad + Adv(2.0f) + W(TargetDeg) + W(.9f) + GearRows * GearCardHeight + (GearRows - 1) * W(1.0f) + W(1.2f);
            float laneH = W(TargetDeg), paintW = .27f, pageW = .32f;
            var skins = R26WeaponSkins.Options(viewed);
            string worn = R26WeaponSkins.Effective(viewed), defaultSkin = R26WeaponSkins.Standard(viewed);
            int finish = R26WeaponSkins.FinishAvailable(viewed) ? 1 : 0; // the mastery finish is one more card after the skins
            int pages = Mathf.Max(1, (skins.Count + finish + GearSkinsPerPage - 1) / GearSkinsPerPage);
            if (gearSkinPage < 0) { gearSkinPage = 0; for (int i = 0; i < skins.Count; i++) if (skins[i].Id == worn) gearSkinPage = i / GearSkinsPerPage; }
            gearSkinPage = Mathf.Clamp(gearSkinPage, 0, pages - 1);
            string name = GearLabel(viewed);
            if (GearLocked(viewed)) { BuildLockedGun(sheet, size, viewed, name, rx, y, rw); return; } // how to get it, not skins
            float textW = rw - (pages > 1 ? pageW + .02f : 0f) - (R26WeaponSkins.IsSkinnable(viewed) ? paintW + .02f : 0f);
            PosterFit(sheet, size, skins.Count == 0 ? new[] { "NO SKINS FOR " + name, "NO SKINS" } : SkinHeading(viewed, name, skins.Count),
                ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, rx, y + W(.9f), textW);
            if (pages > 1)
            {
                var values = new string[pages];
                for (int i = 0; i < pages; i++) values[i] = (i + 1) + " / " + pages;
                var lane = Track(ZineLane.Create(sheet, "", new Vector2(pageW, laneH), ZineZone.Wall, values, gearSkinPage, 170, .1f)); lane.name = "Lane SKINS"; // the heading beside it says SKINS
                FitValue(lane);
                lane.Changed += delegate (int i) { gearSkinPage = i; Build(); };
                Place(lane, size, rx + textW + .02f, y, lane.Size);
            }
            if (R26WeaponSkins.IsSkinnable(viewed) && Page == R23UiPage.Weapons)
            {
                var paint = Track(ZineChip.Create(sheet, "+ PAINT", new Vector2(paintW, laneH), ZineZone.Wall, 171));
                paint.Activated += delegate { GearPaint(viewed); };
                Place(paint, size, size.x - pad - paintW, y, paint.Size);
            }
            y += laneH + W(.9f);
            if (skins.Count == 0) return;
            LoadSkinPhotos(viewed);
            float cw = (rw - GearCardGap * (GearColumns - 1)) / GearColumns;
            for (int i = gearSkinPage * GearSkinsPerPage; i < Mathf.Min(skins.Count, (gearSkinPage + 1) * GearSkinsPerPage); i++)
            {
                var look = skins[i]; int cell = i - gearSkinPage * GearSkinsPerPage;
                string label = look.Label; int cut = label.IndexOf(" • ", StringComparison.Ordinal); if (cut > 0) label = label.Substring(0, cut);
                bool photo = GearSkinRect(look.Id, out var rect);
                Texture picture = photo ? skinPhotoSheet : null;
                // The skin sheets list only the extra skins; the gun's default skin is its inventory icon (that render is the default look).
                bool icon = false;
                if (!photo && look.Id == defaultSkin) { var t = GearIcon(viewed, out rect); if (t != null) { picture = t; icon = true; } }
                var card = Track(ZinePhotoCard.Create(sheet, label.ToUpperInvariant(), picture, null, new Vector2(cw, GearSkinHeight), ZineZone.Wall, "WEARING", 172 + cell));
                card.name = "Skin card " + look.Id;
                if (photo) card.FitPrint(rect); else if (icon) card.FitPhoto(rect, true, GearIsBlade(viewed));
                card.SetRestHalftone(0f); // skins are about colour: full photo at rest
                FitCaption(card, ZineTheme.MenuText, 1.05f);
                // Long skin names (PLAGUE DOCTOR, SHATTERGLASS) keep their first word rather than end in an ellipsis.
                var caption = FindDeep(card.transform, "Caption");
                var text = caption != null ? caption.GetComponent<TextMeshPro>() : null;
                if (text != null) { text.ForceMeshUpdate(); if (text.GetPreferredValues(text.text).x > text.rectTransform.sizeDelta.x) { int space = text.text.IndexOf(' '); if (space > 0) ZineText.Set(text, text.text.Substring(0, space)); FitCaption(card, ZineTheme.MenuText, 1.05f); } }
                card.SetChosen(look.Id == worn);
                string weapon = viewed, skin = look.Id; int step = SkinStep(skins, i, defaultSkin);
                bool open = Progression.ProgressionRuntime.Service.SkinOpen(viewed, step);
                if (!open) StampMastery(card, viewed, step, 172 + cell);
                card.Activated += delegate { if (!open) { SpeedModifierBus.RaiseSfx("locked_thunk", Vector3.zero, .7f); return; } if (R26WeaponSkins.Select(weapon, skin) && Page == R23UiPage.Weapons) return; Build(); };
                Place(card, size, rx + cell * (cw + GearCardGap), y, card.Size);
            }
            int last = skins.Count - gearSkinPage * GearSkinsPerPage;
            if (finish == 0 || last < 0 || last >= GearSkinsPerPage) return;
            var lacquerPhoto = R26WeaponSkins.FinishPhoto(viewed, out var lacquerRect);
            var lacquer = Track(ZinePhotoCard.Create(sheet, R26WeaponSkins.FinishLabel, lacquerPhoto, null, new Vector2(cw, GearSkinHeight), ZineZone.Wall, "WEARING", 172 + last));
            lacquer.name = "Skin card finish";
            if (lacquerPhoto != null) lacquer.FitPrint(lacquerRect);
            lacquer.SetRestHalftone(0f); FitCaption(lacquer, ZineTheme.MenuText, 1.05f);
            bool earned = Progression.ProgressionRuntime.Service.FinishOpen(viewed), on = earned && R26WeaponSkins.FinishWorn(viewed);
            lacquer.SetChosen(on);
            if (!earned) StampMastery(lacquer, viewed, Progression.ProgressionRuntime.Service.Catalog.MasterySteps.Length, 172 + last);
            lacquer.Activated += delegate { if (!earned) { SpeedModifierBus.RaiseSfx("locked_thunk", Vector3.zero, .7f); return; } if (R26WeaponSkins.WearFinish(viewed, !on) && Page == R23UiPage.Weapons) return; Build(); }; // tap again to take it off
            Place(lacquer, size, rx + last * (cw + GearCardGap), y, lacquer.Size);
        }

        /// <summary>The skin's cell in the viewed gun's photo sheet (R243SkinPreviews), as a texture rect.</summary>
        bool GearSkinRect(string id, out Rect rect)
        {
            rect = default(Rect);
            if (skinPhotoSheet == null || !skinPhotoIndices.TryGetValue(id, out int index)) return false;
            int rows = (skinPhotoIndices.Count + skinPhotoColumns - 1) / skinPhotoColumns;
            int column = index % skinPhotoColumns, row = index / skinPhotoColumns;
            float cellW = 1f / skinPhotoColumns, cellH = 1f / rows;
            rect = new Rect(column * cellW, 1f - (row + 1) * cellH, cellW, cellH);
            return true;
        }
    }
}
#endif
