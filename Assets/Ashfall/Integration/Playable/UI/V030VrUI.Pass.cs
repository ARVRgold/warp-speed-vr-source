#if UNITY_6000_0_OR_NEWER
using System;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// SETTINGS, YOU: your backstage pass, laminated. The outfit you wear, your name, your level and the patch on your name tag.
    /// Only to look at: every number has its own page (STATS, the jacket), nothing here takes a tap.
    /// </summary>
    public sealed partial class R23VrUI
    {
        void BuildBackstagePass(Transform sheet, Vector2 size, float x, float y, Vector2 box)
        {
            var service = ProgressionRuntime.Service; var p = service.Profile;
            var card = Child(sheet, "Backstage pass");
            card.localPosition = new Vector3(-size.x * .5f + x + box.x * .5f, size.y * .5f - y - box.y * .5f, -.004f); card.localRotation = Quaternion.Euler(0, 0, -1.2f);
            float rim = .010f, pad = .032f, head = Adv(2.0f) + W(.8f);
            // The plastic, the black card in it, the pink band across the top with the hole for the strap.
            TornMesh.Sheet(card, "Pass plastic", box, 291, ZineEdge.Clean, ZineTheme.PaperShown, ZineMaterials.World, .002f);
            TornMesh.Attach(card, "Pass card", TornMesh.Get(box - Vector2.one * rim * 2f, 292, ZineEdge.Clean, ZineTheme.Lit(ZineTheme.Gaffer)), ZineMaterials.World, -.0006f, 1);
            var band = TornMesh.Attach(card, "Pass band", TornMesh.Get(new Vector2(box.x - rim * 2f, head), 293, ZineEdge.Clean, ZineTheme.Pink), ZineMaterials.World, -.0010f, 2);
            band.transform.localPosition = new Vector3(0, box.y * .5f - rim - head * .5f, -.0010f);
            PosterFit(card, box, new[] { "BACKSTAGE PASS" }, ZineFont.Anton, 2.0f, ZineTheme.Toner, pad, rim + W(.5f), box.x * .48f);
            PosterFit(card, box, new[] { "all areas, all night", "all areas" }, ZineFont.Marker, 1.3f, ZineTheme.Toner, box.x * .60f, rim + W(.9f), box.x * .40f - pad, TextAlignmentOptions.TopRight);
            var hole = TornMesh.Attach(card, "Pass hole", TornMesh.Get(new Vector2(.11f, .026f), 294, ZineEdge.Clean, ZineTheme.PaperShown), ZineMaterials.World, -.0014f, 3);
            hole.transform.localPosition = new Vector3(0, box.y * .5f - rim - .024f, -.0014f);

            // The photo.
            float top = rim + head + pad * .8f, side = box.y - top - pad - rim;
            var worn = OutfitOption(WornAppearanceId); string outfit = worn != null ? worn.Label : null;
            var photo = worn != null && worn.SourceIndex >= 0 ? Resources.Load<Texture2D>("R24OutfitThumbnails/" + worn.SourceIndex.ToString("D3")) : null;
            StatsStrip(card, box, pad, top, side, side, 295, ZineTheme.PaperShown, ZineEdge.Clean);
            float edge = .010f; var portrait = Child(card, "Pass photo"); portrait.localPosition = new Vector3(0, 0, -.0012f);
            ArtStrip(portrait, box, photo, pad + edge, top + edge, Vector2.one * (side - edge * 2f), "no photo yet", 296);

            // Who, how loud, how far to the next level.
            float tx = pad + side + W(1.3f), tw = box.x - tx - pad, ty = top - W(.2f);
            PosterFit(card, box, new[] { Clean(R26PlayerName.Current, 24) }, ZineFont.Anton, 2.2f, ZineTheme.PaperShown, tx, ty, tw); ty += Adv(2.2f);
            PosterFit(card, box, new[] { "LEVEL " + service.Level }, ZineFont.Anton, 1.8f, ZineTheme.Gold, tx, ty, tw * .5f);
            if (outfit != null) PosterFit(card, box, new[] { outfit.ToUpperInvariant() }, ZineFont.BarlowBold, 1.25f, ZineTheme.PaperShown, tx + tw * .46f, ty + W(.5f), tw * .54f, TextAlignmentOptions.TopRight);
            ty += Adv(1.8f) + W(.1f);
            long into = service.XpIntoLevel, need = Math.Max(1, service.XpForNextLevel); float full = Mathf.Clamp01(into / (float)need), barH = W(1.0f);
            StatsStrip(card, box, tx, ty, tw, barH, 297, ZineTheme.Lit(ZineTheme.Faded), ZineEdge.Tape, -.0014f, 2);
            if (full > .02f) StatsStrip(card, box, tx, ty + barH * .12f, tw * full, barH * .76f, 298, ZineTheme.Gold, ZineEdge.Clean, -.0018f, 3);
            ty += barH + W(.6f);

            // Four lines of the career, and the patch from the name tag stuck over the corner.
            string pinned = p.Note("tag_patch"); var patch = string.IsNullOrEmpty(pinned) || !service.PatchEarned(pinned) ? null : PatchPicture(pinned);
            float room = box.y - ty - pad - rim, patchSide = patch != null ? Mathf.Min(room * 1.15f, tw * .40f) : 0f, cw = tw - (patch != null ? patchSide * .92f : 0f);
            string[] names = { "KILLS", "RACES WON", "PATCHES", "ON STAGE" };
            string[] values = { Thousands(p.Counter("kills")), Thousands(p.Counter("race_wins")), service.PatchCount + " / " + service.Catalog.Patches.Count, PlayTime(p.Counter("active_seconds")) };
            float step = Mathf.Min(room / names.Length, Adv(1.45f));
            for (int i = 0; i < names.Length; i++, ty += step)
            {
                PosterFit(card, box, new[] { names[i] }, ZineFont.BarlowSemiBold, 1.25f, ZineTheme.PaperShown, tx, ty, cw * .5f);
                PosterFit(card, box, new[] { values[i] }, ZineFont.BarlowBold, 1.35f, ZineTheme.Gold, tx + cw * .5f, ty, cw * .5f - W(.4f), TextAlignmentOptions.TopRight);
            }
            if (patch != null)
            {
                var r = CutOut(card, patch, new Rect(0, 0, 1, 1), new Vector3(box.x * .5f - pad * .5f - patchSide * .5f, -box.y * .5f + rim + patchSide * .5f, -.0030f), new Vector2(patchSide, patchSide));
                r.name = "Pass patch"; r.transform.localRotation = Quaternion.Euler(0, 0, 9f);
            }
        }
    }
}
#endif
