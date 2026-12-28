#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.World;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.1 (assignment 7, UI style audit): MAP SELECT (home Quick Match photo, pause MAP SELECT) is one zine sheet in place of
    /// the R25 picker (R26VrUI.MapSearch.cs keeps its state and actions: mapSearch, EditMapSearch, ToggleMapKeyboard, ChooseMap).
    /// Map photos sit three to a row in a ZineScroll window (right stick glides, laser drags, settles on a row); the picked map
    /// wears PICKED. SEARCH swaps the grid for a key sheet (letters, SPACE, DEL, CLEAR, DONE) that matches map names and
    /// creators; the header counts what matches. TUNE (map visuals) and BACK are chips. A LAN guest sees the cards greyed:
    /// the host opens the shared map.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float MapSheetWidth = 1.70f, MapSheetPad = .04f, MapCardGap = .03f;
        const int MapSheetColumns = 3, MapSheetRows = 2;
        static readonly string[] MapKeys = { "A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T", "U", "V", "W", "X", "Y", "Z", "SPACE", "DEL", "CLEAR", "DONE" };
        float mapScrollY; bool mapShowPicked = true;

        void BuildMapSheet()
        {
            title.text = "";
            var results = new List<R23MapOption>(); string query = mapSearch.Trim();
            for (int index = 0; index < mapSelection.Count; index++)
            {
                var choice = mapSelection.Option(index);
                if (query.Length == 0 || choice.Label.IndexOf(query, System.StringComparison.OrdinalIgnoreCase) >= 0 || R24ArchiveCatalog.Creator(choice.Id).IndexOf(query, System.StringComparison.OrdinalIgnoreCase) >= 0) results.Add(choice);
            }
            float pad = MapSheetPad, inner = MapSheetWidth - pad * 2f;
            float chipH = W(TargetDeg), lowH = W(BottomDeg);
            float cw = (inner - .036f - MapCardGap * (MapSheetColumns - 1)) / MapSheetColumns, ch = cw * .62f + W(ZineTheme.MenuText) * 1.6f;
            float rowGap = W(1.0f), windowH = MapSheetRows * ch + (MapSheetRows - 1) * rowGap;
            float height = pad + Adv(2.6f) + W(.4f) + Adv(1.3f) + W(.9f) + windowH + W(1.6f) + lowH + pad;
            HangSetlist("V021 map select");
            var size = new Vector2(MapSheetWidth, height);
            var sheet = Poster("Map sheet", new Vector3(0, height * .5f, 0), size, ZineTheme.PaperShown, 231);
            float y = pad;

            // Header: SELECT MAP, then SEARCH / TUNE chips at the right.
            float chipW = .30f;
            PosterText(sheet, size, "SELECT MAP", ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, inner - chipW * 2f - .04f);
            var search = Track(ZineChip.Create(sheet, mapKeyboardOpen ? "DONE" : query.Length == 0 ? "SEARCH" : "EDIT SEARCH", new Vector2(chipW, chipH), ZineZone.Wall, 232));
            FitCaption(search, ZineTheme.MenuText, 1.15f);
            search.Activated += ToggleMapKeyboard;
            Place(search, size, MapSheetWidth - pad - chipW * 2f - .02f, y, search.Size);
            var tune = Track(ZineChip.Create(sheet, "TUNE", new Vector2(chipW, chipH), ZineZone.Wall, 233));
            tune.Activated += OpenGraphicsFromMaps;
            Place(tune, size, MapSheetWidth - pad - chipW, y, tune.Size);
            y += Mathf.Max(Adv(2.6f), chipH) + W(.4f);

            // Status line: what the search holds and how many maps match.
            string count = results.Count == 0 ? "NO MAPS FOUND" : results.Count + (query.Length == 0 ? " MAPS" : " FOUND");
            string line = query.Length > 0 ? "SEARCH: " + query.ToUpperInvariant() + (mapKeyboardOpen ? "_" : "") + " · " + count
                : mapKeyboardOpen ? "TYPE A MAP OR CREATOR NAME · " + count : LanMapHostOnly ? "THE HOST OPENS THE SHARED MAP · " + count : count;
            PosterFit(sheet, size, new[] { line, count }, ZineFont.BarlowBold, 1.3f, results.Count == 0 || LanMapHostOnly ? ZineTheme.Enemy : ZineTheme.Toner, pad, y, inner - (query.Length > 0 ? chipW + .02f : 0f));
            if (query.Length > 0)
            {
                var clear = Track(ZineChip.Create(sheet, "CLEAR", new Vector2(chipW, chipH), ZineZone.Wall, 234));
                clear.Activated += delegate { mapScrollY = 0f; EditMapSearch("CLEAR"); };
                Place(clear, size, MapSheetWidth - pad - chipW, y - W(.6f), clear.Size);
            }
            y += Adv(1.3f) + W(.9f);

            if (mapKeyboardOpen) BuildMapKeySheet(sheet, size, pad, y, inner);
            else if (results.Count > 0)
            {
                int rows = (results.Count + MapSheetColumns - 1) / MapSheetColumns;
                const float barW = .014f;
                float margin = W(.8f), top = y, pitch = ch + rowGap;
                float winTop = size.y * .5f - (y - margin), winBottom = size.y * .5f - (y + windowH + margin);
                int selectedRow = -1;
                for (int i = 0; i < results.Count; i++) if (results[i].Id == SelectedMapId) { selectedRow = i / MapSheetColumns; break; }
                var scroll = TrackScroll(ZineScroll.Create(sheet, "Map scroll", winTop, winBottom, pitch, rows, MapSheetRows, mapScrollY, delegate (int row, Transform parent)
                {
                    bool any = false;
                    for (int col = 0; col < MapSheetColumns; col++)
                    {
                        int i = row * MapSheetColumns + col;
                        if (i >= results.Count) break;
                        any = true;
                        var option = results[i];
                        var card = MapPhotoCard(parent, option, new Vector2(cw, ch), 240 + i % 48);
                        string id = option.Id;
                        card.Activated += delegate { ChooseMap(id); };
                        Place(card, size, pad + col * (cw + MapCardGap), top + row * pitch, card.Size);
                    }
                    return any;
                }));
                scroll.Moved += delegate (float v) { mapScrollY = v; };
                if (mapShowPicked && selectedRow >= 0) scroll.ShowRow(selectedRow);
                mapShowPicked = false;
                mapScrollY = scroll.Offset;
                scroll.AddBar(-size.x * .5f + pad + inner - barW * .5f, barW, 238);
                if (rows > MapSheetRows)
                    PosterText(sheet, size, "STICK OR DRAG TO SCROLL", ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, pad + .36f, size.y - pad - lowH * .5f - W(.7f), inner - .36f, TextAlignmentOptions.TopRight);
            }

            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, lowH), ZineZone.Wall, 239));
            back.Activated += delegate { SetPage(returnPage); };
            Place(back, size, pad, size.y - pad - lowH, back.Size);
            LayerHomeWall();
        }

        /// <summary>A map postcard: in color once the map is yours, a coarse newspaper photo of it until then.</summary>
        ZinePhotoCard MapPhotoCard(Transform parent, R23MapOption option, Vector2 size, int seed)
        {
            Texture photo = string.IsNullOrEmpty(option.ThumbnailResource) ? WarpArt.Map(option.Id) : Resources.Load<Texture2D>(option.ThumbnailResource);
            string label = Clean(option.Label, 40).ToUpperInvariant();
            var card = Track(ZinePhotoCard.Create(parent, label, photo, null, size, ZineZone.Wall, "PICKED", seed));
            card.name = "Map card " + option.Id;
            if (photo != null) { card.FitPhoto(new Rect(0, 0, 1, 1), false); card.SetRestHalftone(0f); card.SetScreen(.22f); }
            card.SetChosen(option.Id == SelectedMapId);
            if (LanMapHostOnly) card.SetInteractable(false, "The host opens the shared map");
            else MapProgressStamp(card, option.Id, seed + 400);
            return card;
        }

        /// <summary>0.3.0 progression on a map card: locked maps show a red LEVEL stamp and cannot be picked; new ones a pink NEW.</summary>
        void MapProgressStamp(ZinePhotoCard card, string mapId, int seed)
        {
            string unlock = Progression.ProgressionRuntime.MapUnlockId(mapId);
            string stamp = Progression.ProgressionRuntime.LockStamp(unlock);
            if (stamp != null)
            {
                card.SetInteractable(false, Progression.ProgressionRuntime.LockReason(unlock));
                var s = ZineStamp.CreateScrap(card.transform, stamp, ZineZone.Wall, 1.4f, seed);
                s.transform.localPosition = new Vector3(0, 0, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, -7f);
            }
            else if (unlock != null && Progression.ProgressionRuntime.IsNew(unlock))
            {
                var s = ZineStamp.CreateScrap(card.transform, "NEW", ZineZone.Wall, 1.2f, seed, ZineTheme.Pink);
                s.transform.localPosition = new Vector3(card.Size.x * .34f, card.Size.y * .32f, -.006f); s.transform.localRotation = Quaternion.Euler(0, 0, 6f);
            }
        }

        void BuildMapKeySheet(Transform sheet, Vector2 size, float x, float y, float inner)
        {
            const int perRow = 6; // 7 a row was 5.8 deg wide (gear1); 6 keeps 5 rows
            float gap = .02f, kw = (inner - gap * (perRow - 1)) / perRow, kh = W(TargetDeg), step = kh + W(ZineTheme.TargetGap);
            for (int i = 0; i < MapKeys.Length; i++)
            {
                string key = MapKeys[i];
                var chip = Track(ZineChip.Create(sheet, key, new Vector2(kw, kh), ZineZone.Wall, 250 + i));
                chip.name = "Key " + key;
                chip.Activated += delegate
                {
                    if (key == "DONE") { ToggleMapKeyboard(); return; }
                    mapScrollY = 0f;
                    EditMapSearch(key == "SPACE" ? " " : key == "DEL" || key == "CLEAR" ? key : key.ToLowerInvariant());
                };
                if ((key == "DEL" || key == "CLEAR") && mapSearch.Length == 0) chip.SetInteractable(false, "Nothing typed yet");
                Place(chip, size, x + (i % perRow) * (kw + gap), y + (i / perRow) * step, chip.Size);
            }
        }
    }
}
#endif
