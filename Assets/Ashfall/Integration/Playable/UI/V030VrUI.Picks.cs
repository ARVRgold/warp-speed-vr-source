#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// Pick one of three (0.3.0 spec 8.1): three cards slapped onto the black tape one after the other, face up. You keep one,
    /// it gets its moment, and the other two go back in the deck.
    /// </summary>
    public sealed partial class R23VrUI
    {
        /// <summary>LATER was pressed (or the game just started): the pick waits on the banner instead of opening by itself.</summary>
        bool picksLater = true;
        ProgressionCatalog.Unlock pickTaken;
        string pickDealtShown;
        const float PickWidth = 2.02f, PickHeight = 1.24f;

        /// <summary>A gun picked on the race's results: the real one waits in the street the next time you are home.</summary>
        public void TryAtHome(ProgressionCatalog.Unlock u) { if (u != null && u.Id.StartsWith("gun:", StringComparison.Ordinal) && KitSlot(u.Item) >= 0 && newGuns.Count < 3) newGuns.Enqueue(u); }
        /// <summary>A match or race paid out: a waiting pick opens by itself the next time the wall comes up.</summary>
        void PickOnAward(ProgressionAward award) { if (award != null && award.LeveledUp) { picksLater = false; pickTaken = null; } if (award != null) foreach (var u in award.Opened) if (KitSlot(u.Item) >= 0 && u.Id.StartsWith("gun:", StringComparison.Ordinal) && newGuns.Count < 3) newGuns.Enqueue(u); }

        // ---- 0.4.1: a new gun is not a picture. It floats in front of you, it is loaded, and there is something to shoot at (Gallery/NewGunRange.cs).
        readonly Queue<ProgressionCatalog.Unlock> newGuns = new Queue<ProgressionCatalog.Unlock>();
        const float GunSheetShift = .52f; static readonly Vector3 NewGunAt = new Vector3(-.50f, .16f, -.62f);
        static int KitSlot(string item) { return Array.IndexOf(SpeedStartingLoadout.Primaries, item) >= 0 ? 0 : Array.IndexOf(SpeedStartingLoadout.Sidearms, item) >= 0 ? 1 : -1; }
        /// <summary>The page with a gun you have just won is open and the street has the real one.</summary>
        bool TryingNewGun { get { return Page == R23UiPage.Ready && pickTaken != null && (wallView == WallView.Picks || wallView == WallView.Wall) && KitSlot(pickTaken.Item) >= 0 && NewGunLoop != null; } }
        R23PlayableLoop NewGunLoop { get { if (hudStartLoop == null) hudStartLoop = GetComponentInParent<R23PlayableLoop>(); return hudStartLoop != null && hudStartLoop.Gallery != null && hudStartLoop.Lobby != null && hudStartLoop.Lobby.Visible ? hudStartLoop : null; } }
        void ShowNewGun(bool on)
        {
            var loop = hudStartLoop != null ? hudStartLoop : GetComponentInParent<R23PlayableLoop>(); if (loop == null || loop.Gallery == null || loop.Lobby == null) return;
            if (!on) { if (loop.Gallery.Floating) loop.Gallery.Float(false); Gallery.NewGunTargets.Show(false, null, Vector3.zero, null); return; }
            loop.Gallery.Float(true, NewGunAt); PublishWeaponViewed(pickTaken.Item);
            Gallery.NewGunTargets.Show(!GearIsBlade(pickTaken.Item), loop.Lobby.MenuAnchor, loop.Lobby.Spawn, loop.Gallery);
        }
        /// <summary>For captures and tests: the page of a gun you have just won.</summary>
        public void ShowNewGunPage(string id) { pickTaken = ProgressionRuntime.Service.Catalog.FindItem(id); if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Picks); }

        /// <summary>For captures and tests.</summary>
        public void OpenPicks() { picksLater = false; pickTaken = null; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Picks); }
        public void TakePick(int index) { var cards = ProgressionRuntime.Deal(); if (index >= 0 && index < cards.Count) TakeCard(cards[index].Id); }

        // A gun wears the family it has in GEAR (the MP9 is dealt with the sidearms, but it is an SMG).
        static string PickKind(ProgressionCatalog.Unlock c)
        {
            string kind = c.Pick; if (c.Id.StartsWith("gun:", StringComparison.Ordinal)) return ZineTheme.FamilyLabel(ZineTheme.FamilyOf(c.Item));
            switch (kind) { case "smg": return "SMG"; case "blade": return "BLADE"; case "grenade": return "GRENADE"; case "heavy": return "HEAVY"; default: return (kind ?? "").ToUpperInvariant(); }
        }

        void BuildPickSheet()
        {
            title.text = "";
            HangSetlist("V030 picks");
            if (TryingNewGun) { BuildNewGun(); return; }
            var size = new Vector2(PickWidth, PickHeight);
            var sheet = Poster("Pick sheet", new Vector3(0, PickHeight * .5f, 0), size, ZineTheme.Lit(ZineTheme.Gaffer), 301);
            if (pickTaken != null) { BuildPickTaken(sheet, size); return; }
            var cards = ProgressionRuntime.Deal(); var service = ProgressionRuntime.Service;
            float pad = W(1.6f), y = pad, inner = size.x - pad * 2f, chipH = W(3.8f);
            PosterFit(sheet, size, new[] { "LEVEL " + service.Level + " · PICK ONE" }, ZineFont.Anton, 3.2f, ZineTheme.Gold, pad, y, inner * .7f);
            PosterFit(sheet, size, new[] { "The other two go back in the deck", "Two go back" }, ZineFont.Marker, 1.4f, ZineTheme.PaperShown, pad + inner * .5f, y + W(1.4f), inner * .5f, TextAlignmentOptions.TopRight);
            y += Adv(3.2f) + W(.6f);
            float gap = W(1.3f), cw = (inner - gap * 2f) / 3f, ch = size.y - y - pad - chipH - W(1.2f), print = ch * .56f;
            string dealt = ""; foreach (var c in cards) dealt += c.Id + " "; bool fresh = dealt != pickDealtShown; pickDealtShown = dealt;
            float x0 = pad + (inner - cards.Count * cw - (cards.Count - 1) * gap) * .5f;
            var slaps = new List<Transform>();
            for (int i = 0; i < cards.Count; i++)
            {
                var c = cards[i]; string id = c.Id;
                var root = Child(sheet, "Pick card " + c.Item);
                root.localPosition = new Vector3(-size.x * .5f + x0 + i * (cw + gap) + cw * .5f, size.y * .5f - y - ch * .5f, -.005f);
                root.localRotation = Quaternion.Euler(0, 0, i == 0 ? 1.6f : i == 1 ? -.7f : -2.1f);
                var box = new Vector2(cw, ch);
                TornMesh.Sheet(root, "Card paper", box, 310 + i, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .003f);
                var tape = TornMesh.Attach(root, "Card tape", TornMesh.Get(new Vector2(W(4.4f), W(1.3f)), 317 + i, ZineEdge.Tape, ZineTheme.MaskTapeShown), ZineMaterials.World, -.006f, 3);
                tape.transform.localPosition = new Vector3(0, ch * .5f, -.006f); tape.transform.localRotation = Quaternion.Euler(0, 0, 3f - 2f * i);
                var target = PosterTarget(root, box, "Pick " + c.Name, 0, 0, box, 314 + i, delegate { TakeCard(id); });
                target.name = "Pick " + c.Item;
                PickPicture(root, id, new Vector3(0, ch * .5f - W(1.1f) - print * .5f, -.003f), new Vector2(cw * .88f, print * .92f), 320 + i);
                float ty = W(1.1f) + print + W(.2f), tw = cw - W(1.6f), tx = W(.8f);
                var kind = PosterFit(root, box, new[] { PickKind(c) }, ZineFont.BarlowBold, 1.15f, ZineTheme.Pink, tx + tw * .55f, ty + W(1.0f), tw * .45f, TextAlignmentOptions.TopRight);
                PosterFit(root, box, new[] { c.Name }, ZineFont.Anton, 2.3f, ZineTheme.Toner, tx, ty, tw - Mathf.Min(tw * .45f, kind.GetPreferredValues(kind.text).x) - W(.6f)); // the name gives way to the kind
                ty += Adv(2.3f) + W(.1f);
                PosterWrap(root, box, c.Line ?? "", ZineFont.Marker, 1.35f, ZineTheme.Toner, tx, ty, tw, ch - ty - W(.4f));
                if (service.Pinned == id)
                {
                    var s = ZineStamp.Create(root, "PINNED", ZineZone.Wall, 1.3f, 330, ZineTheme.Pink);
                    s.transform.localPosition = new Vector3(cw * .27f, ch * .40f, -.007f); s.transform.localRotation = Quaternion.Euler(0, 0, 8f);
                }
                slaps.Add(root);
            }
            var later = Track(ZineChip.Create(sheet, "LATER", new Vector2(.36f, chipH), ZineZone.Wall, 331));
            later.Activated += delegate { picksLater = true; WallHome(); };
            Place(later, size, pad, size.y - pad - chipH, later.Size);
            int more = service.PicksEarned - 1;
            PosterFit(sheet, size, new[] { more > 0 ? (more == 1 ? "ONE MORE IS" : more + " MORE ARE") + " WAITING. ONE PICK FOR EACH THING YOU PLAY" : "PIN SOMETHING IN GEAR AND IT WILL BE ONE OF THE NEXT THREE", "PIN YOUR FAVORITE IN GEAR" }, ZineFont.BarlowSemiBold, 1.25f,
                ZineTheme.PaperShown, pad + .42f, size.y - pad - chipH + W(1.2f), inner - .42f, TextAlignmentOptions.TopRight);
            LayerHomeWall();
            if (fresh) for (int i = 0; i < slaps.Count; i++) ZineSlap.On(slaps[i], .15f + i * .22f, "pick_slap");
        }

        /// <summary>The inventory picture in full color on the card.</summary>
        void PickPicture(Transform parent, string id, Vector3 at, Vector2 box, int seed)
        {
            Rect uv; bool icon; var picture = WarpArt.Of(id, out uv, out icon);
            if (picture == null)
            {
                var block = TornMesh.Attach(parent, "No picture", TornMesh.Get(box, seed, ZineEdge.Clean, ZineTheme.Toner), ZineMaterials.World, at.z, 1); block.transform.localPosition = at; return;
            }
            var r = CutOut(parent, picture, uv, at, box);
            string item = id.Substring(id.IndexOf(':') + 1);
            if (GearIsBlade(item)) r.transform.localRotation = Quaternion.Euler(0, 0, 180f); // blade pictures lie face down in their source
        }

        void TakeCard(string id)
        {
            var card = ProgressionRuntime.Take(id);
            if (card == null) { SpeedModifierBus.RaiseSfx("locked_thunk", Vector3.zero, .7f); return; }
            pickTaken = card; ProgressionRuntime.MarkSeen(id); ProgressionRuntime.Save();
            SpeedModifierBus.RaiseSfx("pick_take", Vector3.zero, .9f);
            Build();
        }

        void BuildPickTaken(Transform sheet, Vector2 size)
        {
            var c = pickTaken; string item = c.Item; float pad = W(1.6f), chipH = W(4.2f), inner = size.x - pad * 2f;
            var box = new Vector2(1.18f, .80f); var root = Child(sheet, "Your card");
            root.localPosition = new Vector3(-size.x * .5f + pad + box.x * .5f, .03f, -.005f); root.localRotation = Quaternion.Euler(0, 0, 1.4f);
            TornMesh.Sheet(root, "Card paper", box, 341, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .003f);
            PickPicture(root, c.Id, new Vector3(0, 0, -.003f), new Vector2(box.x * .9f, box.y * .84f), 342);
            var yours = ZineStamp.Create(root, "YOURS", ZineZone.Wall, 2.6f, 343, ZineTheme.Pink);
            yours.transform.localPosition = new Vector3(box.x * .30f, box.y * .36f, -.007f); yours.transform.localRotation = Quaternion.Euler(0, 0, 9f);
            float x = pad + box.x + W(1.8f), w = size.x - x - pad, y = pad + W(1.2f);
            PosterFit(sheet, size, new[] { PickKind(c) }, ZineFont.BarlowBold, 1.5f, ZineTheme.Pink, x, y, w); y += Adv(1.5f);
            PosterFit(sheet, size, new[] { c.Name }, ZineFont.Anton, 3.0f, ZineTheme.Gold, x, y, w); y += Adv(3.0f) + W(.3f);
            PosterWrap(sheet, size, c.Line ?? "", ZineFont.Marker, 1.6f, ZineTheme.PaperShown, x, y, w, Adv(1.6f) * 3.4f);
            float row = size.y - pad - chipH;
            Action done = PickDone;
            bool more = ProgressionRuntime.PicksOwed > 0;
            var next = Track(ZineChip.Create(sheet, more ? "NEXT PICK" : "DONE", new Vector2(w, chipH), ZineZone.Wall, 345));
            next.Activated += done; Place(next, size, x, row, next.Size); row -= chipH + W(.8f);
            KitButton(sheet, size, item, x, row, w, chipH);
            LayerHomeWall();
            if (!inKitNow) ZineSlap.On(yours.transform, .12f, "sticker_slap");
            inKitNow = false;
        }

        bool inKitNow; // the page is only rebuilt because you pressed PUT IT IN MY KIT
        void PickDone() { inKitNow = false; pickTaken = newGuns.Count > 0 ? newGuns.Dequeue() : null; if (pickTaken == null && ProgressionRuntime.PicksOwed <= 0) WallHome(); else { wallView = WallView.Picks; Build(); } }

        /// <summary>PUT IT IN MY KIT; once it is in there the button is gone and a stamp says so ("pressing it again does nothing").</summary>
        void KitButton(Transform sheet, Vector2 size, string item, float x, float y, float w, float h)
        {
            int slot = KitSlot(item); if (slot < 0) return;
            if ((slot == 0 ? SpeedStartingLoadout.Primary : SpeedStartingLoadout.Sidearm) == item && SpeedStartingLoadout.Enabled)
            {
                var s = ZineStamp.Create(sheet, "IN YOUR KIT", ZineZone.Wall, 1.9f, 347, ZineTheme.Pink); s.name = "Stamp IN YOUR KIT";
                s.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, 3f);
                if (inKitNow) ZineSlap.On(s.transform, 0f, "sticker_slap");
                return;
            }
            var kit = Track(ZineChip.Create(sheet, "PUT IT IN MY KIT", new Vector2(w, h), ZineZone.Wall, 346)); FitCaption(kit, ZineTheme.MenuText, 1.1f);
            kit.Activated += delegate
            {
                if (slot == 0) SpeedStartingLoadout.SetPrimary(item); else SpeedStartingLoadout.SetSidearm(item);
                SpeedStartingLoadout.Enabled = true; inKitNow = true; ProgressionRuntime.MarkWeaponSeen(item); Build();
            };
            Place(kit, size, x, y, kit.Size);
        }

        /// <summary>The new gun's page: the paper stands to the right, the gun itself turns in the air on the left, the targets are down the street behind it.</summary>
        void BuildNewGun()
        {
            var c = pickTaken; bool blade = GearIsBlade(c.Item); float pad = W(1.6f), chipH = W(4.2f); var size = new Vector2(1.06f, PickHeight);
            var sheet = Poster("New gun sheet", new Vector3(GunSheetShift, PickHeight * .5f, 0), size, ZineTheme.Lit(ZineTheme.Gaffer), 301); float inner = size.x - pad * 2f, y = pad + W(.4f);
            var yours = ZineStamp.Create(sheet, "YOURS", ZineZone.Wall, 2.0f, 343, ZineTheme.Pink); yours.transform.localPosition = new Vector3(size.x * .5f - W(4.2f), size.y * .5f - W(3.0f), -.007f); yours.transform.localRotation = Quaternion.Euler(0, 0, 9f);
            PosterFit(sheet, size, new[] { "NEW " + PickKind(c), PickKind(c) }, ZineFont.BarlowBold, 1.5f, ZineTheme.Pink, pad, y, inner * .62f); y += Adv(1.5f);
            PosterFit(sheet, size, new[] { c.Name }, ZineFont.Anton, 3.4f, ZineTheme.Gold, pad, y, inner); y += Adv(3.4f) + W(.3f);
            float line = Adv(1.6f) * 2.4f; PosterWrap(sheet, size, c.Line ?? "", ZineFont.Marker, 1.6f, ZineTheme.PaperShown, pad, y, inner, line); y += line + W(.5f);
            PosterFit(sheet, size, new[] { blade ? "GRAB IT AND SWING" : "GRAB IT AND SHOOT", "GRAB IT" }, ZineFont.Anton, 1.9f, ZineTheme.PaperShown, pad, y, inner); y += Adv(1.9f);
            PosterFit(sheet, size, new[] { blade ? "Hold the grip. Let go and it floats back." : "Hold the grip, pull the trigger. The targets are on the left.", "Hold the grip, pull the trigger" }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.PaperShown, pad, y, inner);
            float row = size.y - pad - chipH; bool more = ProgressionRuntime.PicksOwed > 0 || newGuns.Count > 0;
            bool mine = (KitSlot(c.Item) == 0 ? SpeedStartingLoadout.Primary : SpeedStartingLoadout.Sidearm) == c.Item && SpeedStartingLoadout.Enabled;
            var next = Track(ZineChip.Create(sheet, more ? "NEXT" : mine ? "DONE" : "LEAVE IT", new Vector2(inner, chipH), ZineZone.Wall, 345)); next.Activated += PickDone; Place(next, size, pad, row, next.Size); row -= chipH + W(.8f);
            KitButton(sheet, size, c.Item, pad, row, inner, chipH);
            LayerHomeWall(); if (!inKitNow) ZineSlap.On(yours.transform, .12f, "sticker_slap"); inKitNow = false;
        }
    }
}
#endif
