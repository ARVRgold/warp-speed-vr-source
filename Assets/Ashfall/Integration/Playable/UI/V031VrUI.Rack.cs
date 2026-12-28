#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.HandsWeapons;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.3.1, from the first playtest ("there's gotta be an easier way to switch your guns before the match"): THE RACK. Every gun you
    /// own on one sheet; one tap and it is yours. Since 0.4.1 it opens from one place on the wall (SWAP GUN), from the pause menu and from
    /// the race results, and while you play the gun changes in your hands at once. GEAR is still there for skins, the
    /// third slot and paint.
    /// </summary>
    public sealed partial class R23VrUI
    {
        enum RackFrom { Home, Match, Pause }
        RackFrom rackFrom; bool rackOpen; string rackSaid, rackTook; int rackSlot;

        /// <summary>Set by the loop: a gun was taken from the rack. Returns what happens to it now, in capitals, or "" on the wall.</summary>
        public Func<string, string> RackTaken;

        /// <summary>The rack hangs in front of the player (tests and captures).</summary>
        public bool RackOpen { get { return Page == R23UiPage.Pause ? rackOpen : Page == R23UiPage.Ready && wallView == WallView.Rack; } }

        /// <summary>The race this headset is flying, or null.</summary>
        SkyjackRun RaceNow
        {
            get
            {
                if (hudStartLoop == null) hudStartLoop = GetComponentInParent<R23PlayableLoop>();
                return hudStartLoop != null ? hudStartLoop.Heist : null;
            }
        }

        void OpenRack(RackFrom from) { rackFrom = from; rackSaid = rackTook = null; rackSlot = 0; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Rack); }

        /// <summary>From play: pauses, with the rack on the pause page.</summary>
        public void OpenRackNow()
        {
            if (Page == R23UiPage.Playing) SetPage(R23UiPage.Pause);
            if (Page != R23UiPage.Pause) { OpenRack(RackFrom.Home); return; }
            rackFrom = RackFrom.Pause; rackSaid = rackTook = null; rackSlot = 0; rackOpen = true; Build();
        }

        /// <summary>The pause menu may change guns: alone, or in a room that is not in a round.</summary>
        bool RackInPause { get { return !InRoomUi && !LanMapHostOnly && RaceNow == null && (DisplayMatchRules == null || !DisplayMatchRules.MagnumMap); } }

        static List<string> Owned(string[] ids)
        {
            var mine = new List<string>();
            foreach (var id in ids) if (SpeedStartingLoadout.Unlocked(id)) mine.Add(id);
            return mine;
        }

        // ---- a gun in the skin you gave it: its photo from the menu's skin sheets (192 x 90 each), or null while it wears its standard one
        sealed class SkinSheet { public Texture2D Photos; public int Columns, Rows; public readonly Dictionary<string, int> At = new Dictionary<string, int>(StringComparer.Ordinal); }
        static readonly Dictionary<string, SkinSheet> skinSheets = new Dictionary<string, SkinSheet>(StringComparer.Ordinal);
        static Texture2D WornPhoto(string id, out Rect uv)
        {
            uv = default(Rect);
            if (!R26WeaponSkins.IsSkinnable(id)) return null;
            string worn = R26WeaponSkins.Effective(id); if (worn == R26WeaponSkins.Standard(id)) return null;
            if (!skinSheets.TryGetValue(id, out var sheet))
            {
                skinSheets[id] = sheet = new SkinSheet(); var list = Resources.Load<TextAsset>("R243SkinPreviews/" + id);
                if (list != null)
                {
                    var lines = list.text.Split('\n');
                    if (lines.Length > 1 && int.TryParse(lines[0], out sheet.Columns) && sheet.Columns > 0)
                    {
                        for (int i = 1; i < lines.Length; i++) if (lines[i].Trim().Length > 0) sheet.At[lines[i].Trim()] = i - 1;
                        sheet.Rows = (sheet.At.Count + sheet.Columns - 1) / sheet.Columns; sheet.Photos = Resources.Load<Texture2D>("R243SkinPreviews/" + id + "-sheet");
                    }
                    Resources.UnloadAsset(list);
                }
            }
            if (sheet.Photos == null || !sheet.At.TryGetValue(worn, out int at)) return null;
            float w = 1f / sheet.Columns, h = 1f / sheet.Rows; uv = new Rect(at % sheet.Columns * w, 1f - (at / sheet.Columns + 1) * h, w, h); return sheet.Photos;
        }

        /// <summary>The gun's picture on the right half of a wide chip, its words on the left.</summary>
        void GunBeside(ZineChip chip, string id, float width, float height)
        {
            var photo = WornPhoto(id, out var uv); var texture = photo != null ? photo : GearIcon(id, out uv); if (texture == null || uv.width <= 0f || uv.height <= 0f) return;
            var area = new Vector2(width * .40f, height * .80f); var m = ZineMaterials.Photo(texture, 0f);
            float have = uv.width * texture.width / (uv.height * texture.height), want = area.x / area.y, sx = uv.width, sy = uv.height;
            if (photo != null) { if (have > want) area.y = area.x / have; else area.x = area.y * have; } // a photo is shown whole, a cut-out is fitted
            else if (have > want) sy *= have / want; else sx *= want / have;
            m.mainTextureScale = new Vector2(sx, sy); m.mainTextureOffset = new Vector2(uv.center.x - sx * .5f, uv.center.y - sy * .5f); m.SetFloat("_Silhouette", photo == null ? 1f : 0f);
            var quad = TornMesh.Attach(chip.transform.Find("Face") ?? chip.transform, "Gun picture " + id, TornMesh.Get(area, 0, ZineEdge.Clean, Color.white), m, -.0006f, 2);
            quad.transform.localPosition = new Vector3(width * .27f, 0, -.0006f); TornMesh.Owns(quad, m);
            chip.ShiftCaption(-width * .20f);
        }

        void BuildRackSheet()
        {
            title.text = "";
            HangSetlist("V031 rack");
            bool paused = Page == R23UiPage.Pause;
            if (paused) zineWall.localScale *= .84f;
            var guns = Owned(SpeedStartingLoadout.Primaries); var sides = Owned(SpeedStartingLoadout.Sidearms);
            // As few rows as fit: big pictures while you own six guns, small ones when you own them all. More than four rows never hang at
            // once: then the two slots take turns.
            int columns = guns.Count <= 6 ? Mathf.Max(4, guns.Count) : guns.Count <= 14 ? Mathf.Clamp((guns.Count + 1) / 2, 5, 7) : 8, rows = Mathf.Max(1, (guns.Count + columns - 1) / columns);
            int sideColumns = Mathf.Clamp(sides.Count, columns, 8), sideRows = (sides.Count + sideColumns - 1) / sideColumns;
            bool turns = rows + sideRows > 4; if (!turns) rackSlot = 0;
            var size = new Vector2(guns.Count > 14 ? 2.50f : guns.Count > 6 ? 2.20f : 1.96f, 1.40f); var sheet = Poster("Rack sheet", new Vector3(0, size.y * .5f + .03f, 0), size, ZineTheme.PaperShown, 501);
            float pad = W(1.4f), inner = size.x - pad * 2f, y = pad, tabH = W(TearDeg), gap = W(.7f);
            PosterText(sheet, size, "THE RACK", ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, inner * .4f);
            string note = !string.IsNullOrEmpty(rackSaid) ? rackSaid : "Tap a gun. That's it.";
            PosterFit(sheet, size, new[] { note }, ZineFont.Marker, 1.5f, ZineTheme.Pink, pad + inner * .36f, y + W(.9f), inner * .64f, TextAlignmentOptions.TopRight);
            y += Adv(2.6f) + W(.2f);

            float head = Adv(1.25f) + W(.2f), room = size.y - y - pad - tabH - W(1.0f); int left = Array.FindAll(SpeedStartingLoadout.Primaries, g => !SpeedStartingLoadout.Unlocked(g)).Length;
            if (turns)
            {
                float tab = W(3.4f); string[] names = { "SLOT 1", "SLOT 2" };
                for (int s = 0; s < 2; s++)
                {
                    int slot = s; var pick = Track(ZineChip.Create(sheet, names[s], new Vector2(.40f, tab), ZineZone.Wall, 590 + s)); pick.SetChosen(s == rackSlot);
                    pick.Activated += delegate { rackSlot = slot; Build(); }; Place(pick, size, pad + s * (.40f + gap), y, pick.Size);
                }
                if (left > 0) PosterText(sheet, size, left + " MORE OUT THERE", ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad + inner * .5f, y + W(1f), inner * .5f, TextAlignmentOptions.TopRight);
                y += tab + W(.9f); room -= tab + W(.9f);
                int lines = rackSlot == 0 ? rows : sideRows;
                RackRow(sheet, size, rackSlot == 0 ? guns : sides, rackSlot, rackSlot == 0 ? columns : sideColumns, pad, y, inner, Mathf.Min(.29f, (room - gap * lines) / lines), gap);
                sideRows = 0;
            }
            float cell = Mathf.Min(.27f, (room - head * (sideRows > 0 ? 2 : 1) - gap * (rows + sideRows)) / (rows + sideRows));
            if (!turns)
            {
                PosterText(sheet, size, "SLOT 1", ZineFont.BarlowBold, 1.25f, ZineTheme.Toner, pad, y, inner * .4f);
                if (left > 0) PosterText(sheet, size, left + " MORE OUT THERE", ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad + inner * .5f, y, inner * .5f, TextAlignmentOptions.TopRight);
                y += head;
                y = RackRow(sheet, size, guns, 0, columns, pad, y, inner, cell, gap);
            }
            if (sideRows > 0)
            {
                PosterText(sheet, size, "SLOT 2", ZineFont.BarlowBold, 1.25f, ZineTheme.Toner, pad, y, inner); y += head;
                RackRow(sheet, size, sides, 1, sideColumns, pad, y, inner, cell, gap);
            }

            float bottom = size.y - pad, chipH = W(BottomDeg), x = pad;
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 580));
            back.Activated += delegate { if (Page == R23UiPage.Pause) { rackOpen = false; Build(); } else WallHome(); };
            Place(back, size, x, bottom - chipH, back.Size); x += .30f + gap;
            var random = Track(ZineChip.Create(sheet, "SURPRISE ME", new Vector2(.40f, chipH), ZineZone.Wall, 581)); FitCaption(random, ZineTheme.MenuText, 1.1f);
            random.Activated += delegate { var others = guns.FindAll(g => g != SpeedStartingLoadout.Primary); if (others.Count > 0) RackTake(others[UnityEngine.Random.Range(0, others.Count)], 0); };
            if (guns.Count < 2) random.SetInteractable(false, "One gun, no surprise");
            Place(random, size, x, bottom - chipH, random.Size); x += .40f + gap;
            if (!paused)
            {
                var kit = Track(ZineChip.Create(sheet, "SKINS AND GEAR", new Vector2(.46f, chipH), ZineZone.Wall, 582)); FitCaption(kit, ZineTheme.MenuText, 1.1f);
                kit.Activated += OpenWeapons; Place(kit, size, x, bottom - chipH, kit.Size);
            }
            if (!paused && InRoomUi) { LayerHomeWall(); return; } // a room starts its matches from the flyer
            string go = paused ? "RESUME" : "DONE";
            var tear = Track(ZineTearTab.Create(sheet, go, new Vector2(.52f, tabH), ZineZone.Wall, false, 583));
            tear.Activated += RackGo;
            Place(tear, size, size.x - pad - .52f, bottom - tabH, tear.Size);
            LayerHomeWall();
        }

        float RackRow(Transform sheet, Vector2 size, List<string> ids, int slot, int columns, float x, float y, float width, float cell, float gap)
        {
            float cw = Mathf.Min((width - gap * (columns - 1)) / columns, cell * 1.75f); string worn = slot == 0 ? SpeedStartingLoadout.Primary : SpeedStartingLoadout.Sidearm;
            for (int i = 0; i < ids.Count; i++)
            {
                string id = ids[i]; int col = i % columns;
                if (col == 0 && i > 0) y += cell + gap;
                var photo = WornPhoto(id, out var uv); var picture = photo != null ? photo : GearIcon(id, out uv); // no family chip and no NEW stamp here: the picture and the name are the whole card
                var card = Track(ZinePhotoCard.Create(sheet, GearLabel(id), picture, null, new Vector2(cw, cell), ZineZone.Wall, null, 510 + slot * 30 + i)); card.name = "Rack " + id;
                if (photo != null) card.FitPrint(uv); else if (picture != null) card.FitPhoto(uv, true, GearIsBlade(id));
                if (picture != null) card.SetRestHalftone(0f);
                FitCaption(card, ZineTheme.MenuText, 1f);
                card.SetChosen(id == worn && SpeedStartingLoadout.Enabled);
                card.Activated += delegate { RackTake(id, slot); };
                if (id == rackTook) // it says so on the gun itself
                {
                    var s = ZineStamp.Create(card.transform, rackHeld ? "IN YOUR HANDS" : "YOURS", ZineZone.Wall, rackHeld ? 1.0f : 1.3f, 598, ZineTheme.Pink); s.transform.localPosition = new Vector3(0, cell * .10f, -.012f); s.transform.localRotation = Quaternion.Euler(0, 0, 7f);
                    if (rackFresh) ZineSlap.On(s.transform, 0f, "sticker_slap"); rackFresh = false;
                }
                Place(card, size, x + col * (cw + gap), y, card.Size);
            }
            return y + cell + gap;
        }

        bool rackFresh, rackHeld;
        /// <summary>One tap: it is in the kit, saved, and in your hands if you are flying (also for tests).</summary>
        public void RackTake(string id, int slot)
        {
            if (!SpeedStartingLoadout.Unlocked(id)) return;
            Progression.ProgressionRuntime.MarkWeaponSeen(id);
            if (DeathKitAllowed != null) DeathKitAllowed(); // remembers that this match runs on your own kit, before the kit changes
            SpeedStartingLoadout.Enabled = true;
            if (slot == 0) SpeedStartingLoadout.SetPrimary(id); else SpeedStartingLoadout.SetSidearm(id);
            SpeedModifierBus.RaiseSfx("sticker_slap", Vector3.zero, .8f);
            string now = RackTaken != null && !(InRoomUi && Page == R23UiPage.Ready) ? RackTaken(id) : ""; rackTook = id; rackFresh = true; rackHeld = now == R23PlayableLoop.RackInHands; rackSaid = SpeedStartingLoadout.Label(id) + (string.IsNullOrEmpty(now) ? ". Good choice." : ". " + now);
            if (RackOpen) Build();
        }

        void RackGo()
        {
            if (Page == R23UiPage.Pause) { SetPlaying(); return; }
            WallHome();
        }
    }
}
#endif
