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
    /// The jacket (0.3.0 spec 8.4 and 17.2): 24 patches on denim. The ones you earned are sewn on where they belong; the others
    /// are stitched outlines you can point at to see what they want. One patch can be pinned to your name tag.
    /// Also here: TOYBOX, one switch per new mechanic, and the one question asked before you ever fly (STEADY or FULL SEND).
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float JacketWidth = 2.12f, JacketHeight = SheetHeight;
        string patchShown;
        [Serializable] sealed class JacketPlace { public string id = ""; public float u = 0, v = 0, sizeUv = 0, tiltZ = 0; }
        [Serializable] sealed class JacketPlaces { public JacketPlace[] places = null; }
        static JacketPlaces jacketPlaces;
        static JacketPlace[] PatchPlaces()
        {
            if (jacketPlaces == null)
            {
                var text = Resources.Load<TextAsset>("Warp030/jacket/jacket");
                try { jacketPlaces = text != null ? JsonUtility.FromJson<JacketPlaces>(text.text) : null; } catch (Exception e) { Debug.LogException(e); }
                if (jacketPlaces == null) jacketPlaces = new JacketPlaces();
                if (jacketPlaces.places == null) jacketPlaces.places = new JacketPlace[0];
            }
            return jacketPlaces.places;
        }

        /// <summary>The picture of a patch; TOP OF THE BILL is plated again every five levels.</summary>
        public static Texture2D PatchPicture(string id) { return PatchPicture(id, ProgressionRuntime.Service.PatchPlate); }
        /// <summary>The same for somebody else's patch, with their plate.</summary>
        public static Texture2D PatchPicture(string id, int plated)
        {
            int plate = id == "top_of_the_bill" ? Mathf.Clamp(plated, 0, 4) : 0;
            return WarpArt.Art("patches", plate > 0 ? id + new[] { "", "_steel", "_brass", "_gold", "_black" }[plate] : id);
        }

        /// <summary>For captures and tests.</summary>
        public void OpenJacket(string patch) { patchShown = patch; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Jacket); }

        void BuildJacketSheet()
        {
            title.text = "";
            HangSetlist("V030 jacket", SheetDrop);
            var size = new Vector2(JacketWidth, JacketHeight); var service = ProgressionRuntime.Service;
            var sheet = Poster("Jacket sheet", new Vector3(0, JacketHeight * .5f, 0), size, ZineTheme.Lit(ZineTheme.Gaffer), 451);
            float pad = SetlistPad, side = size.y - pad * 2f, chipH = W(BottomDeg);
            var denim = WarpArt.Art("jacket", "jacket"); var centre = new Vector3(-size.x * .5f + pad + side * .5f, 0, -.002f);
            if (denim != null) CutOut(sheet, denim, new Rect(0, 0, 1, 1), centre, new Vector2(side, side));
            var patches = service.Catalog.Patches; var shown = service.Catalog.FindPatch(patchShown) ?? NearestPatch();
            foreach (var place in PatchPlaces())
            {
                var patch = service.Catalog.FindPatch(place.id); if (patch == null) continue;
                bool earned = service.PatchEarned(patch.Id); string id = patch.Id; float edge = place.sizeUv * side;
                var at = centre + new Vector3((place.u - .5f) * side, (place.v - .5f) * side, -.001f);
                if (earned)
                {
                    var picture = PatchPicture(id);
                    if (picture != null) { var r = CutOut(sheet, picture, new Rect(0, 0, 1, 1), at, new Vector2(edge, edge)); r.transform.localRotation = Quaternion.Euler(0, 0, place.tiltZ); r.name = "Patch " + id; }
                }
                var target = Track(ZineWallPoster.Create(sheet, "Patch " + id, new Vector2(edge * .86f, edge * .86f), 452));
                target.transform.localPosition = at + new Vector3(0, 0, -.003f); target.SetChosen(patch == shown);
                target.Activated += delegate { patchShown = id; Build(); };
            }

            float x = pad + side + W(1.0f), w = size.x - x - pad, y = pad;
            PosterFit(sheet, size, new[] { "THE JACKET" }, ZineFont.Anton, 2.4f, ZineTheme.Gold, x, y, w * .66f);
            PosterFit(sheet, size, new[] { service.PatchCount + " / " + patches.Count }, ZineFont.Anton, 1.9f, ZineTheme.PaperShown, x + w * .6f, y + W(.4f), w * .4f, TextAlignmentOptions.TopRight);
            y += Adv(2.4f) + W(.5f);
            float bottom = size.y - pad - chipH;
            if (shown != null)
            {
                bool earned = service.PatchEarned(shown.Id); float art = bottom - y - Adv(1.2f) - Adv(2.0f) - Adv(1.35f) - Adv(1.3f) * 2f - chipH - W(4.2f);
                var picture = PatchPicture(shown.Id);
                if (picture != null) CutOut(sheet, picture, new Rect(0, 0, 1, 1), new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - art * .5f, -.003f), new Vector2(w * .9f, art), earned ? 1f : .42f);
                if (!earned) { var s = ZineStamp.CreateScrap(sheet, "NOT YET", ZineZone.Wall, 1.7f, 453); s.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - art * .55f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, -8f); }
                y += art + W(.8f);
                PosterFit(sheet, size, new[] { shown.Group }, ZineFont.BarlowBold, 1.2f, ZineTheme.Pink, x, y, w); y += Adv(1.2f);
                PosterFit(sheet, size, new[] { shown.Name }, ZineFont.Anton, 2.0f, ZineTheme.PaperShown, x, y, w); y += Adv(2.0f);
                PosterFit(sheet, size, new[] { shown.Goal }, ZineFont.BarlowBold, 1.4f, ZineTheme.PaperShown, x, y, w); y += Adv(1.35f) + W(.3f);
                long have = Math.Min(service.PatchProgress(shown), shown.Count);
                if (!earned && shown.Count > 1)
                {
                    float barH = W(1.0f), full = Mathf.Clamp01(have / (float)shown.Count), numberW = W(8.0f), barW = w - numberW;
                    var track = TornMesh.Attach(sheet, "Patch bar", TornMesh.Get(new Vector2(barW, barH), 454, ZineEdge.Tape, ZineTheme.Lit(ZineTheme.Faded)), ZineMaterials.World, -.002f, 1);
                    track.transform.localPosition = new Vector3(-size.x * .5f + x + barW * .5f, size.y * .5f - y - barH * .5f - W(.3f), -.002f);
                    if (full > .01f) { var fill = TornMesh.Attach(sheet, "Patch fill", TornMesh.Get(new Vector2(barW * full, barH * .78f), 455, ZineEdge.Clean, ZineTheme.Gold), ZineMaterials.World, -.0025f, 2); fill.transform.localPosition = new Vector3(-size.x * .5f + x + barW * full * .5f, size.y * .5f - y - barH * .5f - W(.3f), -.0025f); }
                    PosterText(sheet, size, Thousands(have) + " / " + Thousands(shown.Count), ZineFont.BarlowBold, 1.15f, ZineTheme.PaperShown, x + barW, y, numberW, TextAlignmentOptions.TopRight);
                }
                else PosterFit(sheet, size, new[] { earned ? "Sewn on for good" : "Once is enough" }, ZineFont.Marker, 1.3f, earned ? ZineTheme.Gold : ZineTheme.PaperShown, x, y, w);
                y += Adv(1.3f);
                string outfit = OutfitTitle(shown.Opens);
                if (outfit != null) PosterFit(sheet, size, new[] { (earned ? "OPENED THE OUTFIT " : "OPENS THE OUTFIT ") + outfit, "OUTFIT " + outfit }, ZineFont.BarlowSemiBold, 1.2f, ZineTheme.PaperShown, x, y, w);
                if (earned)
                {
                    bool worn = service.Profile.Note("tag_patch") == shown.Id; string id = shown.Id;
                    var pin = Track(ZineChip.Create(sheet, worn ? "ON YOUR NAME TAG" : "WEAR IT ON MY NAME TAG", new Vector2(w, chipH), ZineZone.Wall, 456));
                    pin.name = "Wear patch"; FitCaption(pin, ZineTheme.MenuText, 1.1f); pin.SetChosen(worn);
                    pin.Activated += delegate { service.Profile.SetNote("tag_patch", worn ? null : id); ProgressionRuntime.Save(); SpeedModifierBus.RaiseSfx("patch_stitch", Vector3.zero, .8f); Build(); };
                    Place(pin, size, x, bottom - chipH - W(.8f), pin.Size);
                }
            }
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(w, chipH), ZineZone.Wall, 457));
            back.Activated += WallHome; Place(back, size, x, bottom, back.Size);
            LayerHomeWall();
        }

        /// <summary>The unfinished patch you are closest to.</summary>
        static ProgressionCatalog.Patch NearestPatch()
        {
            var service = ProgressionRuntime.Service; ProgressionCatalog.Patch best = null; double top = -1;
            foreach (var p in service.Catalog.Patches)
            {
                if (service.PatchEarned(p.Id)) continue;
                double k = service.PatchProgress(p) / (double)Math.Max(1, p.Count); if (k > top) { top = k; best = p; }
            }
            return best ?? (service.Catalog.Patches.Count > 0 ? service.Catalog.Patches[0] : null);
        }

        static string OutfitTitle(string unlock) { return string.IsNullOrEmpty(unlock) ? null : unlock.Substring(unlock.IndexOf(':') + 1).Replace('_', ' ').ToUpperInvariant(); }

        // ---------------------------------------------------------------- TOYBOX

        /// <summary>For captures and tests.</summary>
        public void OpenToybox() { if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Toybox); }

        void BuildToyboxSheet()
        {
            title.text = "";
            HangSetlist("V030 toybox");
            var size = new Vector2(1.96f, 1.27f); var sheet = Poster("Toybox sheet", new Vector3(0, size.y * .5f, 0), size, ZineTheme.PaperShown, 471);
            float pad = W(1.4f), y = pad, inner = size.x - pad * 2f, chipH = W(BottomDeg);
            PosterFit(sheet, size, new[] { "TOYBOX" }, ZineFont.Anton, 2.8f, ZineTheme.Toner, pad, y, inner * .4f);
            PosterFit(sheet, size, new[] { "Switch one off, fly, switch it on again. Keep what is fun." }, ZineFont.Marker, 1.3f, ZineTheme.Pink, pad + inner * .3f, y + W(1.2f), inner * .7f, TextAlignmentOptions.TopRight);
            y += Adv(2.8f) + W(.6f);
            float laneW = .74f, laneH = W(TargetDeg), step = (size.y - y - pad - chipH - W(1.0f)) / SpeedToybox.Count;
            for (int i = 0; i < SpeedToybox.Count; i++)
            {
                var toy = (SpeedToybox.Toy)i; float top = y + i * step;
                var lane = Track(ZineLane.Create(sheet, SpeedToybox.Names[i], new Vector2(laneW, laneH), ZineZone.Wall, new[] { "OFF", "ON" }, SpeedToybox.Get(toy) ? 1 : 0, 472 + i, .62f));
                lane.name = "Toy " + SpeedToybox.Names[i]; FitCaption(lane, ZineTheme.MenuText, 1.05f);
                lane.Changed += delegate (int v) { SpeedToybox.Set(toy, v == 1); };
                Place(lane, size, pad, top, lane.Size);
                PosterWrap(sheet, size, SpeedToybox.Notes[i], ZineFont.BarlowSemiBold, 1.25f, ZineTheme.Toner, pad + laneW + W(1.0f), top - W(.2f), inner - laneW - W(1.0f), laneH + W(.4f), TextAlignmentOptions.Left);
            }
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.37f, chipH), ZineZone.Wall, 480));
            back.Activated += WallHome; Place(back, size, pad, size.y - pad - chipH, back.Size);
            LayerHomeWall();
        }

        // ---------------------------------------------------------------- STEADY or FULL SEND

        /// <summary>Raised once, when the comfort question has been answered for the first time (the cold open starts here).</summary>
        public event Action ComfortChosen;

        void BuildComfortSheet()
        {
            title.text = "";
            HangSetlist("V030 comfort");
            var size = new Vector2(1.74f, 1.08f); var sheet = Poster("Comfort sheet", new Vector3(0, size.y * .5f, 0), size, ZineTheme.Lit(ZineTheme.Gaffer), 491);
            float pad = W(1.8f), y = pad, inner = size.x - pad * 2f, gap = W(1.4f), cw = (inner - gap) * .5f, tear = W(5.4f);
            PosterFit(sheet, size, new[] { "HOW DO YOU WANT TO FLY?" }, ZineFont.Anton, 2.9f, ZineTheme.Gold, pad, y, inner, TextAlignmentOptions.Top); y += Adv(2.9f) + W(.9f);
            string[] names = { "STEADY", "FULL SEND" };
            string[] words = { "The edges of the view go dark when you fly fast. Easier on the stomach. Start here if VR is new to you.", "Nothing between you and the wind. The whole view, all the time." };
            float h = size.y - y - pad - Adv(1.2f) - W(.6f);
            for (int i = 0; i < 2; i++)
            {
                bool steady = i == 0; var box = new Vector2(cw, h); var root = Child(sheet, names[i] + " card");
                root.localPosition = new Vector3(-size.x * .5f + pad + i * (cw + gap) + cw * .5f, size.y * .5f - y - h * .5f, -.004f); root.localRotation = Quaternion.Euler(0, 0, steady ? .9f : -1.1f);
                TornMesh.Sheet(root, "Card paper", box, 492 + i, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .003f);
                PosterWrap(root, box, words[i], ZineFont.BarlowSemiBold, 1.5f, ZineTheme.Toner, W(1f), W(1.9f), cw - W(2f), h - tear - W(3.6f), TextAlignmentOptions.Top);
                var tab = Track(ZineTearTab.Create(root, names[i], new Vector2(cw - W(2f), tear), ZineZone.Wall, false, 494 + i));
                tab.transform.localPosition = new Vector3(0, -h * .5f + W(1f) + tear * .5f, -.005f);
                tab.Activated += delegate { SpeedComfort.Choose(steady); wallView = WallView.Wall; if (ComfortChosen != null) ComfortChosen(); if (Page == R23UiPage.Ready) Build(); };
                if (steady) { var s = ZineStamp.Create(root, "FIRST TIME? THIS ONE", ZineZone.Wall, 1.2f, 497, ZineTheme.Pink); s.transform.localPosition = new Vector3(-cw * .06f, h * .5f, -.008f); s.transform.localRotation = Quaternion.Euler(0, 0, 2.5f); }
            }
            PosterFit(sheet, size, new[] { "You can change this in SETTINGS at any time" }, ZineFont.Marker, 1.2f, ZineTheme.PaperShown, pad, size.y - pad - Adv(1.2f) + W(.4f), inner, TextAlignmentOptions.Top);
            LayerHomeWall();
        }
    }
}
#endif
