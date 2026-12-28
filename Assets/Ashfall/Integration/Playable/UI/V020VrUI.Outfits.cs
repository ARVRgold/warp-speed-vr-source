#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 6, mockups/06-outfits.png): OUTFITS is the gear sheet's second index tab, a polaroid wall. It replaces
    /// the R26 outfit board (scroll grid, PREV/NEXT that stepped and wore, floating TRAIL/COLOR buttons). The worn outfit is the
    /// big polaroid on the left (pink ring, WEARING stamp); the right holds the outfits as portrait polaroids three by two, ◂ PAGE ▸
    /// only turns pages, and tapping a polaroid wears it (the same PickAppearance path and save as before). TRAIL and TRAIL
    /// COLOUR are lanes under the polaroids. FIND swaps the polaroids for a key sheet; DONE shows the results. A missing
    /// picture prints a NO PHOTO YET card. The live body is the avatar on the stand right of the sheet.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const int OutfitColumns = 3, OutfitRows = 2, OutfitsPerPage = OutfitColumns * OutfitRows;
        static readonly string[] OutfitKeys = { "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z" };
        int outfitWallPage = -1;
        float outfitScrollY; int outfitShowRow = -1; // 0.2.0 b3: the polaroids scroll (ZineScroll); outfitWallPage is the top row
        V020OutfitTrailPreview outfitTrailPreview;

        /// <summary>Outfit wall state for captures and tests: page, page count, polaroids on the page, live trail preview.</summary>
        public int OutfitWallPage { get { return zineScroll != null && Page == R23UiPage.Appearance ? zineScroll.TopRow : Mathf.Max(0, outfitWallPage); } }
        public int OutfitWallPages { get; private set; }
        public bool OutfitFindOpen { get { return outfitKeyboardOpen; } }
        public int OutfitTrailPreviewPattern { get { return outfitTrailPreview != null ? outfitTrailPreview.PatternId : -1; } }
        public int OutfitTrailPreviewColor { get { return outfitTrailPreview != null ? outfitTrailPreview.ColorChoice : -1; } }

        void BuildOutfitWall()
        {
            title.text = "";
            outfitStatusText = outfitPageText = outfitTitleText = null;
            outfitStatusLayout = outfitPageLayout = outfitTitleLayout = null;
            outfitScroll = null; outfitCardSlots.Clear(); outfitTrailPreview = null;
            RebuildFilteredOutfits(false);
            string worn = WornAppearanceId;
            int pages = Mathf.Max(1, (filteredOutfits.Count + OutfitColumns - 1) / OutfitColumns); // rows: the wall scrolls
            if (outfitWallPage < 0) { int at = IndexInFiltered(worn); outfitWallPage = 0; outfitScrollY = 0f; outfitShowRow = at < 0 ? -1 : at / OutfitColumns; }
            outfitWallPage = Mathf.Clamp(outfitWallPage, 0, pages - 1);
            OutfitWallPages = pages;

            // Same sheet, size and place as KIT (V020VrUI.Gear.cs): left of the anchor so the body on the stand stays in view.
            HangSetlist("V020 outfits");
            zineWall.localPosition += new Vector3(-GearGalleryShift * zineWall.localScale.x, (GearHeight - GearSetlistBottom) * .5f * zineWall.localScale.y, 0);
            var size = new Vector2(GearWidth, GearHeight);
            var sheet = Poster("Gear sheet", new Vector3(0, GearHeight * .5f, 0), size, ZineTheme.PaperShown, 135);
            float pad = GearPad;

            BuildGearTabs(sheet, size, 2, null, null, null);

            float chipH = W(BottomDeg + .4f), bottom = size.y - pad;
            BuildOutfitWorn(sheet, size, worn, bottom - chipH - W(1.0f));
            float rx = pad + GearLeftWidth + GearColumnGap, rw = size.x - pad - rx;
            if (outfitKeyboardOpen) BuildOutfitKeys(sheet, size, rx, rw);
            else BuildOutfitPolaroids(sheet, size, rx, rw, worn, pages, bottom - chipH - W(1.0f));

            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 160));
            back.Activated += delegate { SetPage(returnPage); };
            Place(back, size, pad, bottom - chipH, back.Size);
            LayerHomeWall();
            PublishAppearanceViewed(appearanceOptions.Count == 0 ? null : appearanceOptions[Mathf.Clamp(appearancePage, 0, appearanceOptions.Count - 1)].Id);
        }

        void OutfitPaint() { OpenGearPaint(R26PaintMode.Outfit, null); }

        /// <summary>Right stick flick (R26VrUI.Outfits.cs ScrollOutfits): one page of the outfit wall or of the KIT grid per push.</summary>
        void FlickGearPage(int step)
        {
            // 0.2.0 b3: the KIT grid and the outfit wall scroll with the stick (ZineScroll, R26VrUI.Outfits.cs ScrollOutfits); no pages to flick.
        }

        R23AppearanceOption OutfitOption(string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            foreach (var o in appearanceOptions) if (o.Id == id) return o;
            return null;
        }

        /// <summary>An outfit polaroid: its thumbnail in full colour (missing: NO PHOTO YET), the name under it, WEARING when chosen.</summary>
        ZinePhotoCard OutfitPolaroid(Transform sheet, R23AppearanceOption option, string fallback, Vector2 size, int seed)
        {
            var texture = option != null && option.SourceIndex >= 0 ? Resources.Load<Texture2D>("R24OutfitThumbnails/" + option.SourceIndex.ToString("D3")) : null;
            string label = option != null ? option.Label.ToUpperInvariant() : fallback;
            var card = Track(ZinePhotoCard.Create(sheet, label, texture, null, size, ZineZone.Wall, "WEARING", seed));
            if (texture != null) card.FitPhoto(new Rect(0, 0, 1, 1), false, false, true);
            card.SetRestHalftone(0f); // outfits are about colour: full photo at rest
            FitCaption(card, 1.25f, 1.15f);
            var caption = FindDeep(card.transform, "Caption");
            Squeeze(card, caption != null ? caption.GetComponent<TextMeshPro>() : null);
            return card;
        }

        /// <summary>A long name is printed narrower (down to 72%); one that still does not fit keeps its first word rather than end in an ellipsis.</summary>
        void Squeeze(ZinePhotoCard card, TextMeshPro text)
        {
            if (text == null) return;
            text.ForceMeshUpdate();
            float room = text.rectTransform.sizeDelta.x, need = text.GetPreferredValues(text.text).x * 1.01f;
            if (need <= room) return;
            if (room / need >= .72f)
            {
                text.rectTransform.sizeDelta = new Vector2(need, text.rectTransform.sizeDelta.y);
                text.transform.localScale = new Vector3(text.transform.localScale.x * room / need, text.transform.localScale.y, text.transform.localScale.z);
                text.ForceMeshUpdate();
                return;
            }
            int space = text.text.IndexOf(' ');
            if (space > 0) ZineText.Set(text, text.text.Substring(0, space));
            FitCaption(card, ZineTheme.MenuText, 1.15f);
        }

        void BuildOutfitWorn(Transform sheet, Vector2 size, string worn, float limit)
        {
            float pad = GearPad, w = GearLeftWidth, y = pad;
            PosterText(sheet, size, "WEARING", ZineFont.Anton, 2.0f, ZineTheme.Toner, pad, y, w); y += Adv(2.0f);
            PosterFit(sheet, size, new[] { "ON YOU NOW · THE BODY ON THE STAND", "ON YOU NOW" }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, y, w);
            y += Adv(1.3f) + W(1.4f); // clear of the card's ring
            var option = OutfitOption(worn);
            float trailGap = W(1.4f), trailHeadingH = Adv(1.3f) + W(.2f), trailCardH = .28f;
            float trailTotal = trailGap + trailHeadingH + trailCardH;
            float h = Mathf.Min(.72f, limit - y - trailTotal);
            var card = OutfitPolaroid(sheet, option, "NONE YET", new Vector2(w, h), 140);
            card.name = "Worn outfit card";
            // The pink ring crosses the bottom corners: the name stays inside it (narrower line, shrinks or keeps its first word).
            var caption = FindDeep(card.transform, "Caption");
            var text = caption != null ? caption.GetComponent<TextMeshPro>() : null;
            if (text != null)
            {
                text.transform.localScale = Vector3.one; text.rectTransform.sizeDelta = new Vector2(card.Size.x * .76f, text.rectTransform.sizeDelta.y);
                if (option != null) ZineText.Set(text, option.Label.ToUpperInvariant());
                FitCaption(card, ZineTheme.MenuText, 1.15f); // far left corner (2.6 m): 1.15 at the board stays above 1 degree there
                Squeeze(card, text);
            }
            card.SetChosen(option != null);
            // The ring's ellipse narrows at the name line: a slightly wider, taller ring keeps the name inside it.
            var ring = FindDeep(card.transform, "Marker ring");
            if (ring != null) ring.localScale = new Vector3(1.08f, 1.04f, 1f);
            // Tapping the worn polaroid scrolls the wall to it.
            card.Activated += delegate { int at = IndexInFiltered(worn); if (at >= 0) outfitShowRow = at / OutfitColumns; Build(); };
            Place(card, size, pad, y, card.Size);

            // Live trail preview below the worn outfit card, driven by TRAIL and TRAIL COLOUR lanes.
            float ty = y + h + trailGap;
            PosterText(sheet, size, "TRAIL PREVIEW", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, ty, w);
            ty += trailHeadingH;
            float previewH = Mathf.Min(trailCardH, Mathf.Max(.22f, limit - ty));
            BuildOutfitTrailPreview(sheet, size, pad, ty, new Vector2(w, previewH));
        }

        void BuildOutfitTrailPreview(Transform sheet, Vector2 sheetSize, float x, float y, Vector2 cardSize)
        {
            var host = Child(sheet, "Outfit trail preview");
            host.localPosition = new Vector3(-sheetSize.x * .5f + x + cardSize.x * .5f, sheetSize.y * .5f - y - cardSize.y * .5f, -.004f);
            outfitTrailPreview = host.gameObject.AddComponent<V020OutfitTrailPreview>();
            outfitTrailPreview.Initialize(cardSize, 146);
            RefreshOutfitTrailPreview();
        }

        void RefreshOutfitTrailPreview()
        {
            if (outfitTrailPreview == null) return;
            outfitTrailPreview.Apply(SpeedTrailStyles.LocalPattern, SpeedTrailStyles.LocalColorChoice, SpeedModifierBus.LocalTeam);
        }

        void BuildOutfitPolaroids(Transform sheet, Vector2 size, float rx, float rw, string worn, int pages, float limit)
        {
            float y = GearPad;
            PosterFit(sheet, size, new[] { "OUTFITS · TAP ONE TO WEAR IT", "OUTFITS" }, ZineFont.Anton, 2.0f, ZineTheme.Toner, rx, y, rw);
            y += Adv(2.0f);

            float laneH = W(BottomDeg), findW = .26f, // the top row is the far corner (2.5 m): 3.6 degrees at the board keeps 3 there
            clearW = .30f, x = rx;
            var find = Track(ZineChip.Create(sheet, "FIND", new Vector2(findW, laneH), ZineZone.Wall, 150));
            find.Activated += ToggleOutfitKeyboard;
            Place(find, size, x, y, find.Size); x += findW + .02f;
            if (outfitSearch.Length > 0)
            {
                var clear = Track(ZineChip.Create(sheet, "SHOW ALL", new Vector2(clearW, laneH), ZineZone.Wall, 151));
                FitCaption(clear, ZineTheme.MenuText, 1.15f);
                clear.Activated += delegate { outfitWallPage = 0; outfitScrollY = 0f; EditOutfitSearch("CLEAR"); };
                Place(clear, size, x, y, clear.Size); x += clearW + .02f;
            }
            float noteW = rx + rw - x;
            string count = filteredOutfits.Count + (filteredOutfits.Count == 1 ? " OUTFIT" : " OUTFITS");
            if (noteW > .1f) PosterFit(sheet, size, outfitSearch.Length > 0 ? new[] { "\"" + outfitSearch.ToUpperInvariant() + "\" · " + count, count } : new[] { count }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, x, y + W(.9f), noteW);
            y += laneH + W(.9f);

            // TRAIL and TRAIL COLOUR sit under the polaroids: they belong to the look.
            float trailH = W(TargetDeg), laneStep = trailH + W(ZineTheme.TargetGap);
            float trailTop = limit - laneStep * 2f + W(ZineTheme.TargetGap);
            float rowGap = W(1.0f), cw = (rw - GearCardGap * (OutfitColumns - 1)) / OutfitColumns;
            float ch = (trailTop - W(1.0f) - y - rowGap * (OutfitRows - 1)) / OutfitRows;
            if (filteredOutfits.Count == 0)
                PosterFit(sheet, size, new[] { "NO OUTFITS FOUND · TRY ANOTHER NAME OR SHOW ALL", "NO OUTFITS FOUND" }, ZineFont.BarlowBold, 1.4f, ZineTheme.Enemy, rx, y + W(1f), rw);
            // 0.2.0 b3 (author: "reinstate the nice scrolling"): every outfit in one scroll window, two rows in view.
            const float barW = .014f, barGap = .022f;
            if (pages > OutfitRows) { cw = (rw - barW - barGap - GearCardGap * (OutfitColumns - 1)) / OutfitColumns; }
            float pitch = ch + rowGap, margin = W(.8f), top = y;
            float winTop = size.y * .5f - (y - margin), winBottom = size.y * .5f - (y + OutfitRows * ch + (OutfitRows - 1) * rowGap + margin);
            var shown = filteredOutfits;
            var scroll = TrackScroll(ZineScroll.Create(sheet, "Outfit wall scroll", winTop, winBottom, pitch, pages, OutfitRows, outfitScrollY, delegate (int row, Transform parent)
            {
                bool any = false;
                for (int col = 0; col < OutfitColumns; col++)
                {
                    int i = row * OutfitColumns + col;
                    if (i >= shown.Count) break;
                    any = true;
                    var option = shown[i];
                    var card = OutfitPolaroid(parent, option, null, new Vector2(cw, ch), 153 + i % 48);
                    card.name = "Outfit card " + option.Id;
                    card.SetChosen(option.Id == worn);
                    string id = option.Id;
                    if (StampLock(card, OutfitUnlockId(id), 153 + i % 48)) card.Activated += delegate { TapLocked(OutfitUnlockId(id)); };
                    else card.Activated += delegate { MarkSeenNow(OutfitUnlockId(id)); PickAppearance(id); };
                    if (!option.Available) card.SetInteractable(false, "Not available");
                    Place(card, size, rx + col * (cw + GearCardGap), top + row * pitch, card.Size);
                    card.transform.localRotation = Quaternion.Euler(0, 0, i % 2 == 0 ? .9f : -1.1f); // taped up by hand
                }
                return any;
            }));
            scroll.Moved += delegate (float v) { outfitScrollY = v; outfitWallPage = scroll.TopRow; };
            if (outfitShowRow >= 0) { scroll.ShowRow(outfitShowRow); outfitShowRow = -1; }
            outfitScrollY = scroll.Offset; outfitWallPage = scroll.TopRow;
            scroll.AddBar(-size.x * .5f + rx + rw - barW * .5f, barW, 159);

            BuildTrailLane(sheet, size, true, rx, rw, trailTop, trailH);
            BuildTrailLane(sheet, size, false, rx, rw, trailTop + laneStep, trailH);
        }

        /// <summary>FIND: the right side becomes a key sheet (four keys a row, every key a full-size target); DONE shows the results.</summary>
        void BuildOutfitKeys(Transform sheet, Vector2 size, float rx, float rw)
        {
            float y = GearPad;
            PosterFit(sheet, size, new[] { "FIND AN OUTFIT" }, ZineFont.Anton, 2.0f, ZineTheme.Toner, rx, y, rw);
            y += Adv(2.0f);
            PosterFit(sheet, size, new[] { outfitSearch.Length == 0 ? "TYPE A NAME" : outfitSearch.ToUpperInvariant() + "_" }, ZineFont.Anton, 1.8f, outfitSearch.Length == 0 ? ZineTheme.Toner : ZineTheme.Pink, rx, y, rw);
            y += Adv(1.8f) + W(.3f);
            const int perRow = 4;
            float gap = .02f, kw = (rw - gap * (perRow - 1)) / perRow, kh = W(TargetDeg), step = kh + W(ZineTheme.TargetGap);
            var keys = new List<string>(OutfitKeys) { "SPACE", "DEL", "CLEAR", "DONE" };
            for (int i = 0; i < keys.Count; i++)
            {
                string key = keys[i];
                var chip = Track(ZineChip.Create(sheet, key, new Vector2(kw, kh), ZineZone.Wall, 180 + i));
                chip.name = "Key " + key;
                chip.Activated += delegate
                {
                    if (key == "DONE") { ToggleOutfitKeyboard(); return; }
                    outfitWallPage = 0; outfitScrollY = 0f;
                    EditOutfitSearch(key == "SPACE" ? " " : key == "DEL" || key == "CLEAR" ? key : key.ToLowerInvariant());
                };
                if ((key == "DEL" || key == "CLEAR") && outfitSearch.Length == 0) chip.SetInteractable(false, "Nothing typed yet");
                Place(chip, size, rx + (i % perRow) * (kw + gap), y + (i / perRow) * step, chip.Size);
            }
        }
    }

    /// <summary>
    /// Live preview card on the OUTFITS wall rendering the player's selected flight trail (pattern + palette) directly with
    /// the production Ashfall/SPEED/Sky Road shader so every TRAIL / TRAIL COLOUR pick shows immediately below the worn skin.
    /// </summary>
    sealed class V020OutfitTrailPreview : MonoBehaviour
    {
        static readonly int ClockId = Shader.PropertyToID("_RoadClock");
        const int Segments = 12;
        const float PreviewRoadLength = 4.6f;

        Mesh ribbonMesh;
        Material ribbonMaterial;
        TextMeshPro caption;
        float captionWidth;
        Vector3[] vertices;
        Color[] primaryColors;
        readonly List<Vector4> coords = new List<Vector4>();
        readonly List<Vector4> styleData = new List<Vector4>();
        readonly List<Vector4> timing = new List<Vector4>();

        public int PatternId { get; private set; } = -1;
        public int ColorChoice { get; private set; } = -1;
        public Color PrimaryColor { get; private set; }
        public Color AccentColor { get; private set; }

        public void Initialize(Vector2 cardSize, int seed)
        {
            TornMesh.Sheet(transform, "Trail preview card", cardSize, seed, ZineEdge.Torn, ZineTheme.PaperShown, ZineMaterials.World, .006f, 0);
            float padX = cardSize.x * .05f, padY = .014f, innerW = cardSize.x - padX * 2f;
            float captionH = ZineTheme.Deg(ZineTheme.MenuText, ZineZone.Wall) * 1.4f;
            float stripH = Mathf.Max(.06f, cardSize.y - captionH - padY * 2.5f);
            float stripY = cardSize.y * .5f - padY - stripH * .5f;
            float captionY = -cardSize.y * .5f + padY + captionH * .5f;

            BuildRibbonMesh(innerW, stripH);
            var shader = Resources.Load<Shader>("SpeedSkyRoad");
            if (shader != null)
            {
                ribbonMaterial = new Material(shader) { name = "Outfit trail preview shader", renderQueue = 3000 };
                ribbonMaterial.SetVector(ClockId, new Vector4(5f, .85f, 0f, 0f));
            }
            else
            {
                var fallback = Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default");
                ribbonMaterial = new Material(fallback) { name = "Outfit trail preview fallback", renderQueue = 3000 };
            }
            var strip = new GameObject("Trail preview ribbon");
            strip.layer = gameObject.layer;
            strip.transform.SetParent(transform, false);
            strip.transform.localPosition = new Vector3(0f, stripY, -.0012f);
            strip.AddComponent<MeshFilter>().sharedMesh = ribbonMesh;
            var renderer = strip.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = ribbonMaterial;
            renderer.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            renderer.receiveShadows = false;
            renderer.lightProbeUsage = UnityEngine.Rendering.LightProbeUsage.Off;
            renderer.reflectionProbeUsage = UnityEngine.Rendering.ReflectionProbeUsage.Off;
            renderer.sortingOrder = 2;

            captionWidth = innerW;
            caption = ZineText.Create(transform, "Trail preview caption", "", ZineFont.BarlowBold, ZineTheme.MenuText, ZineTheme.WallDistance, ZineTheme.Toner, captionWidth, TextAlignmentOptions.Center);
            caption.transform.localPosition = new Vector3(0f, captionY, -.0012f);
        }

        void BuildRibbonMesh(float width, float height)
        {
            // Three horizontal bands across the preview window: top curb (surface 1), patterned deck (surface 0), bottom curb (surface 1).
            float[] bandY = { .5f, .41f, .41f, -.41f, -.41f, -.5f };
            float[] bandAcross = { 1f, .92f, 1f, 0f, .08f, 0f };
            float[] bandSurface = { 1f, 1f, 0f, 0f, 1f, 1f };
            const int bands = 3;
            int vertsPerBand = (Segments + 1) * 2;
            int totalVerts = bands * vertsPerBand;
            vertices = new Vector3[totalVerts];
            primaryColors = new Color[totalVerts];
            coords.Clear(); styleData.Clear(); timing.Clear();
            var indices = new int[bands * Segments * 6];
            int v = 0, idx = 0;
            for (int b = 0; b < bands; b++)
            {
                float yTop = bandY[b * 2] * height, yBot = bandY[b * 2 + 1] * height;
                float aTop = bandAcross[b * 2], aBot = bandAcross[b * 2 + 1];
                float surf = bandSurface[b * 2];
                int bandStart = v;
                for (int s = 0; s <= Segments; s++)
                {
                    float t = (float)s / Segments;
                    float x = (t - .5f) * width;
                    float along = t * PreviewRoadLength;
                    vertices[v] = new Vector3(x, yBot, 0f);
                    primaryColors[v] = Color.white;
                    coords.Add(new Vector4(0f, aBot, surf, along));
                    styleData.Add(Vector4.zero);
                    timing.Add(new Vector4(0f, .001f, 1e6f, 0f));
                    v++;

                    vertices[v] = new Vector3(x, yTop, 0f);
                    primaryColors[v] = Color.white;
                    coords.Add(new Vector4(0f, aTop, surf, along));
                    styleData.Add(Vector4.zero);
                    timing.Add(new Vector4(0f, .001f, 1e6f, 0f));
                    v++;

                    if (s < Segments)
                    {
                        int col = bandStart + s * 2;
                        indices[idx++] = col; indices[idx++] = col + 1; indices[idx++] = col + 2;
                        indices[idx++] = col + 2; indices[idx++] = col + 1; indices[idx++] = col + 3;
                    }
                }
            }
            ribbonMesh = new Mesh { name = "Outfit trail preview mesh" };
            ribbonMesh.vertices = vertices;
            ribbonMesh.colors = primaryColors;
            ribbonMesh.SetUVs(0, coords);
            ribbonMesh.SetUVs(1, styleData);
            ribbonMesh.SetUVs(2, timing);
            ribbonMesh.triangles = indices;
            ribbonMesh.RecalculateBounds();
        }

        public void Apply(int patternId, int colorChoice, int team)
        {
            PatternId = Mathf.Clamp(patternId, 0, SpeedTrailStyles.PatternCount - 1);
            ColorChoice = Mathf.Clamp(colorChoice, 0, SpeedTrailStyles.ColorNames.Length - 1);
            var resolved = SpeedTrailStyles.ResolveLocalPlayer(team);
            PrimaryColor = new Color(resolved.Primary.r, resolved.Primary.g, resolved.Primary.b, 1f);
            AccentColor = new Color(resolved.Accent.r, resolved.Accent.g, resolved.Accent.b, 1f);
            var style = new Vector4(AccentColor.r, AccentColor.g, AccentColor.b, resolved.PatternId);
            for (int i = 0; i < primaryColors.Length; i++)
            {
                primaryColors[i] = PrimaryColor;
                styleData[i] = style;
            }
            if (ribbonMesh != null)
            {
                ribbonMesh.colors = primaryColors;
                ribbonMesh.SetUVs(1, styleData);
            }
            if (ribbonMaterial != null && ribbonMaterial.HasProperty("_BaseColor"))
                ribbonMaterial.SetColor("_BaseColor", PrimaryColor);
            if (caption != null)
            {
                string patName = SpeedTrailStyles.PatternNames[PatternId];
                string colName = SpeedTrailStyles.ColorNames[ColorChoice];
                string[] candidates = { patName + " · " + colName, patName };
                ZineText.SetCap(caption, ZineTheme.MenuText, ZineTheme.WallDistance);
                ZineText.Set(caption, candidates[0]);
                caption.ForceMeshUpdate();
                for (float cap = ZineTheme.MenuText; cap >= 1.15f - .001f; cap -= .05f)
                {
                    ZineText.SetCap(caption, cap, ZineTheme.WallDistance);
                    caption.ForceMeshUpdate();
                    if (caption.GetPreferredValues(caption.text).x <= captionWidth) break;
                }
                if (caption.GetPreferredValues(caption.text).x > captionWidth)
                {
                    ZineText.Set(caption, candidates[1]);
                    for (float cap = ZineTheme.MenuText; cap >= 1.15f - .001f; cap -= .05f)
                    {
                        ZineText.SetCap(caption, cap, ZineTheme.WallDistance);
                        caption.ForceMeshUpdate();
                        if (caption.GetPreferredValues(caption.text).x <= captionWidth) break;
                    }
                }
            }
        }

        void Update()
        {
            if (ribbonMaterial == null || !ribbonMaterial.HasProperty(ClockId)) return;
            float clock = ZineFeedback.ReduceMotion ? 5f : 5f + Time.unscaledTime * .65f;
            ribbonMaterial.SetVector(ClockId, new Vector4(clock, .85f, 0f, 0f));
        }

        void OnDestroy()
        {
            if (ribbonMesh != null) Destroy(ribbonMesh);
            if (ribbonMaterial != null) Destroy(ribbonMaterial);
        }
    }
}
#endif
