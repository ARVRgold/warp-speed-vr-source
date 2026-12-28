#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 6): PAINT is the gear sheet's third index tab. It reskins the R26 freehand brush controls
    /// (R26PaintBindings.PaintControls, which the Builder map brush and the panel brush still use) onto the same paper:
    /// the subject (gun photo or worn outfit polaroid) on the left, SIZE / OPACITY / EDGE lanes and MIRROR, ERASER,
    /// CLEAR PART, UNDO, REDO chips on the right, the 24 paint chips as swatch stickers across the sheet, BACK bottom left.
    /// The painter, its strokes and its save path (R26PaintStudio) are unchanged. The tab replaces the floating
    /// FREEHAND BRUSH button that sat under the gallery stand.
    /// </summary>
    public sealed partial class R23VrUI
    {
        static readonly string[] PaintSizeValues = { "1 / 4", "2 / 4", "3 / 4", "4 / 4" };
        static readonly string[] PaintOpacityValues = { "25%", "55%", "100%" };
        static readonly string[] PaintEdgeValues = { "SOFT", "MEDIUM", "FIRM" };
        /// <summary>The PAINT tab without a paint studio (the editor sheet harness has no playable loop): the sheet still opens.</summary>
        R26PaintMode gearPaintFallback;

        /// <summary>The PAINT tab is open for this subject (captures and tests read it as <see cref="GearPaintOpen"/>).</summary>
        bool GearPainting(R26PaintMode mode)
        {
            var s = R26PaintStudio.Instance;
            return s != null ? s.Mode == mode : gearPaintFallback == mode;
        }
        public bool GearPaintOpen { get { return GearPainting(R26PaintMode.Weapon) || GearPainting(R26PaintMode.Outfit); } }

        void OpenGearPaint(R26PaintMode mode, string profile)
        {
            if (R26Builder.Ensure(this) != null && R26PaintStudio.Instance != null) R26PaintStudio.Instance.Open(mode, profile);
            else gearPaintFallback = mode;
            Build();
        }

        void StopGearPaint()
        {
            var s = R26PaintStudio.Instance;
            if (s != null && (s.Mode == R26PaintMode.Weapon || s.Mode == R26PaintMode.Outfit)) s.Close();
            gearPaintFallback = R26PaintMode.Off;
        }

        void BuildPaintSheet(R26PaintMode mode, string weapon)
        {
            title.text = "";
            var s = R26PaintStudio.Instance;
            HangSetlist("V020 paint");
            zineWall.localPosition += new Vector3(-GearGalleryShift * zineWall.localScale.x, (GearHeight - GearSetlistBottom) * .5f * zineWall.localScale.y, 0);
            var size = new Vector2(GearWidth, GearHeight);
            var sheet = Poster("Gear sheet", new Vector3(0, GearHeight * .5f, 0), size, ZineTheme.PaperShown, 136);
            float pad = GearPad;

            BuildGearTabs(sheet, size, 3, null, null, null);

            // Left: what you are painting, and how.
            float lw = GearLeftWidth, y = pad;
            PosterText(sheet, size, "PAINTING", ZineFont.Anton, 2.0f, ZineTheme.Toner, pad, y, lw); y += Adv(2.0f) + W(.4f);
            float cardH = .34f;
            ZinePhotoCard subject;
            if (mode == R26PaintMode.Weapon) subject = GearPhotoCard(sheet, weapon, new Vector2(lw, cardH), "", 141);
            else
            {
                subject = OutfitPolaroid(sheet, OutfitOption(WornAppearanceId), "NONE YET", new Vector2(lw, cardH), 141);
                subject.Activated += PaintTurnOutfit; // tap the polaroid: the body on the stand turns
            }
            subject.name = "Paint subject card";
            Place(subject, size, pad, y, subject.Size);
            y += cardH + W(.8f);
            string hint = s != null && s.ClearNext ? "TAP A PART WITH THE BRUSH TO CLEAR IT"
                : s != null && !string.IsNullOrEmpty(s.Notice) ? s.Notice.ToUpperInvariant()
                : mode == R26PaintMode.Outfit ? "AIM AT THE BODY, HOLD THE TRIGGER TO DRAW" : "AIM AT THE GUN, HOLD THE TRIGGER TO DRAW";
            PosterText(sheet, size, hint, ZineFont.BarlowSemiBold, 1.2f, s != null && s.ClearNext ? ZineTheme.Pink : ZineTheme.Toner, pad, y, lw, TextAlignmentOptions.TopLeft, true, .22f);
            float leftBottom = y + .22f;

            // Right: the brush.
            float rx = pad + lw + GearColumnGap, rw = size.x - pad - rx, ry = pad;
            PosterFit(sheet, size, new[] { "FREEHAND BRUSH · PAINT STAYS ON THIS HEADSET", "FREEHAND BRUSH" }, ZineFont.Anton, 2.0f, ZineTheme.Toner, rx, ry, rw);
            ry += Adv(2.0f);
            float laneH = W(TargetDeg), step = laneH + W(ZineTheme.TargetGap), half = (rw - .02f) * .5f;
            var sizeLane = Track(ZineLane.Create(sheet, "SIZE", new Vector2(half, laneH), ZineZone.Wall, PaintSizeValues, R26PaintStudio.SizeIndex, 142, .36f));
            FitValue(sizeLane);
            sizeLane.Changed += delegate (int i) { R26PaintStudio.SizeIndex = i; };
            Place(sizeLane, size, rx, ry, sizeLane.Size);
            var opacity = Track(ZineLane.Create(sheet, "OPACITY", new Vector2(half, laneH), ZineZone.Wall, PaintOpacityValues, R26PaintStudio.OpacityIndex, 143, .42f));
            FitCaption(opacity, ZineTheme.MenuText, 1.15f); FitValue(opacity);
            opacity.Changed += delegate (int i) { R26PaintStudio.OpacityIndex = i; };
            Place(opacity, size, rx + half + .02f, ry, opacity.Size);
            ry += step;
            var edge = Track(ZineLane.Create(sheet, "EDGE", new Vector2(half, laneH), ZineZone.Wall, PaintEdgeValues, R26PaintStudio.HardnessIndex, 144, .30f));
            FitValue(edge);
            edge.Changed += delegate (int i) { R26PaintStudio.HardnessIndex = i; };
            Place(edge, size, rx, ry, edge.Size);
            var mirror = PaintChip(sheet, size, R26PaintStudio.Mirror ? "MIRROR ON" : "MIRROR OFF", rx + half + .02f, ry, half, laneH, 145);
            mirror.SetChosen(R26PaintStudio.Mirror);
            mirror.Activated += delegate { R26PaintStudio.Mirror = !R26PaintStudio.Mirror; Build(); };
            ry += step;
            float third = (rw - .04f) / 3f;
            var eraser = PaintChip(sheet, size, "ERASER", rx, ry, third, laneH, 146);
            eraser.SetChosen(R26PaintStudio.Erase);
            eraser.Activated += delegate { if (s != null) { s.ClearNext = false; s.Notice = ""; } R26PaintStudio.Erase = !R26PaintStudio.Erase; Build(); };
            var undo = PaintChip(sheet, size, "UNDO", rx + (third + .02f), ry, third, laneH, 148);
            undo.Activated += delegate { if (s != null) s.History(false); Build(); };
            var redo = PaintChip(sheet, size, "REDO", rx + (third + .02f) * 2f, ry, third, laneH, 149);
            redo.Activated += delegate { if (s != null) s.History(true); Build(); };
            ry += step;
            var clear = PaintChip(sheet, size, "CLEAR PART", rx, ry, half, laneH, 147);
            clear.SetChosen(s != null && s.ClearNext);
            clear.Activated += delegate { if (s != null) { s.ClearNext = !s.ClearNext; s.Notice = ""; } Build(); };
            if (mode == R26PaintMode.Outfit)
            {
                var turn = PaintChip(sheet, size, "TURN OUTFIT", rx + half + .02f, ry, half, laneH, 150);
                turn.Activated += PaintTurnOutfit;
            }
            ry += step;

            // The paint chips: the 24 palette colours as swatch stickers across the sheet (ERASER off when one is tapped).
            float sy = Mathf.Max(leftBottom, ry) + W(.9f), inner = size.x - pad * 2f;
            PosterFit(sheet, size, new[] { "PAINT CHIPS · TAP A COLOR", "PAINT CHIPS" }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, pad, sy, inner);
            sy += Adv(1.2f) + W(.3f);
            const int perRow = 6;
            float sw = (inner - .02f * (perRow - 1)) / perRow, swH = W(BottomDeg), swStep = swH + W(ZineTheme.TargetGap); // the bottom-left chips are 2.65 m away
            for (int i = 0; i < R26BuilderRules.PaletteCount; i++)
            {
                int colour = i;
                var swatch = Track(ZineSticker.Create(sheet, "", new Vector2(sw, swH), ZineZone.Wall, R26BuilderRules.PaletteColor(i), "ON", 200 + i));
                swatch.name = "Paint chip " + i;
                // The chosen chip wears a thick pink ring (a stamp straddled two chips and vanished on dark colours).
                if (i == R26PaintStudio.ColorIndex && !R26PaintStudio.Erase)
                {
                    var mark = new ZineMarkerRing(swatch.transform, new Vector2(sw * .5f + W(.9f), swH * .5f + W(.9f)), W(.6f), -.002f, 300 + i, ZineTheme.Pink);
                    mark.Draw(1f);
                    mark.Transform.name = "Chosen paint chip";
                }
                swatch.Activated += delegate { if (s != null) { s.ClearNext = false; s.Notice = ""; } R26PaintStudio.ColorIndex = colour; R26PaintStudio.Erase = false; Build(); };
                Place(swatch, size, pad + (i % perRow) * (sw + .02f), sy + (i / perRow) * swStep, swatch.Size);
            }

            float chipH = W(BottomDeg + .4f), bottom = size.y - pad;
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 160));
            back.Activated += delegate { StopGearPaint(); Build(); };
            Place(back, size, pad, bottom - chipH, back.Size);
            LayerHomeWall();
        }

        ZineChip PaintChip(Transform sheet, Vector2 size, string label, float x, float y, float w, float h, int seed)
        {
            var chip = Track(ZineChip.Create(sheet, label, new Vector2(w, h), ZineZone.Wall, seed));
            FitCaption(chip, ZineTheme.MenuText, 1.05f);
            Place(chip, size, x, y, chip.Size);
            return chip;
        }

        void PaintTurnOutfit()
        {
            var loop = GetComponentInParent<R23PlayableLoop>();
            if (loop != null && loop.Preview != null) loop.Preview.TurnPaint(45);
        }
    }
}
#endif
