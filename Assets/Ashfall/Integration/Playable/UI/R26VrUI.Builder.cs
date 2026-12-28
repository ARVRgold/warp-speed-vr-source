#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Builder;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Integration.Playable.UI
{
    // r24 BUILDER menus. Two hooks in R23VrUI.BuildReady call into this file:
    //   BuildBuilderPage()   first: draws a Builder page instead of the start screen when one is open;
    //   BuildBuilderEntry()  last: the BUILDER button on the start screen.
    // The Builder hub (start screen > BUILDER) has three tabs: MAPS (creations: new, edit, play, switch on),
    // OUTFIT (colour) and WEAPONS (skin and colour per weapon). While editing, the same panel is the Builder menu
    // (off-hand secondary button): SHAPES, PAINT, SNAP, MAP, HELP. The page stays R23UiPage.Ready throughout, so
    // the rest of the game treats Builder like the menu: no weapons, no match, no pickups.
    public sealed partial class R23VrUI
    {
        const int BuilderMapsPerPage = 5;
        bool builderHub, builderRenaming, builderConfirmClear, builderConfirmExit; int builderHubTab, builderMapPage, builderBaseIndex = -1, builderWeaponIndex, builderStampPage = -1;
        string builderConfirmDelete, builderNameDraft = ""; TextMesh builderNameDisplay;

        internal Font BuilderFont { get { return font; } }
        internal Material BuilderFontMaterial { get { return fontMaterial; } }
        internal bool BuilderOffline { get { return lanState == Networking.R24LanLobbyState.Offline; } }
        // True while a Builder page or the editor has the start screen: the title wordmark stays out of the way.
        bool BuilderOwnsStartScreen { get { return builderHub || R26Builder.Instance != null && R26Builder.Instance.Phase != R26BuilderPhase.Off; } }
        internal void BuilderRefresh() { if (initialized && Page == R23UiPage.Ready) Build(); }
        // Leaving the editor lands on the hub (SAVE AND EXIT) or directly on the start screen (MAIN MENU).
        // The editor's menu floats in the map; put the panel back on the menu city's anchor before drawing there.
        internal void BuilderShowHub() { builderHub = true; builderConfirmDelete = null; BuilderHome(); BuilderRefresh(); }
        internal void BuilderShowMainMenu() { builderHub = false; builderConfirmDelete = null; BuilderHome(); BuilderRefresh(); }
        internal void CloseBuilderHub() { if (!builderHub) return; builderHub = false; builderConfirmDelete = null; BuilderRefresh(); }
        internal void BuilderHome() { if (initialized && Page == R23UiPage.Ready) Recenter(); }
        internal Vector3 BuilderPanelPosition { get { return panel.position; } }
        // The editor draws its own pointer; the menu's two beams are only wanted while a Builder panel is open.
        internal void BuilderHidePointers() { for (int i = 0; i < 2; i++) { if (beams[i] != null) beams[i].enabled = false; if (dots[i] != null) dots[i].gameObject.SetActive(false); } }
        // Same path as choosing a map in MAP SELECT offline: the loop reloads the map and enters its lobby.
        internal bool BuilderPlay(string mapId)
        {
            if (!initialized || Page != R23UiPage.Ready || !BuilderOffline || MapSelected == null || !mapSelection.Select(mapId)) return false;
            builderHub = false; returnPage = R23UiPage.Ready; if (MapChoiceChanged != null) MapChoiceChanged(mapId); MapSelected(mapId, false); return true;
        }
        public void OpenBuilderHub() { Require(); if (Page != R23UiPage.Ready) return; builderHub = true; builderConfirmDelete = null; Build(); }
        public bool BuilderHubOpen { get { return builderHub && Page == R23UiPage.Ready; } }
        // Evidence hooks for the desktop demo.
        internal string BuilderHubWeapon { get { return options.Count == 0 ? null : options[(builderWeaponIndex % options.Count + options.Count) % options.Count].Id; } }
        internal void BuilderShowStamps(int page) { builderStampPage = page; BuilderRefresh(); }
        public void SetBuilderHubTab(int tab) { builderHubTab = Mathf.Clamp(tab, 0, 2); builderConfirmDelete = null; if (BuilderHubOpen) Build(); }

        bool BuildBuilderPage()
        {
            var builder = R26Builder.Ensure(this); if (builder == null) return false;
            if (builder.Phase == R26BuilderPhase.Edit)
            {
                title.text = ""; if (!builder.MenuOpen) { builderRenaming = builderConfirmClear = builderConfirmExit = false; panel.gameObject.SetActive(false); return true; }
                if (builder.ExitMenuOpen) { builderRenaming = false; BuildBuilderExitMenu(builder); }
                else if (builderRenaming) BuildBuilderRename(builder);
                else BuildBuilderEditMenu(builder);
                panel.SetPositionAndRotation(builder.MenuPosition, builder.MenuRotation); return true;
            }
            builderRenaming = builderConfirmClear = builderConfirmExit = false;
            if (builder.Phase == R26BuilderPhase.Loading) { title.text = ""; FrontText("OPENING THE BUILDER...", 640, 400, 30, 900); return true; }
            if (friendsOpen || InRoomUi) { builderHub = false; return false; }
            if (!builderHub) return false;
            BuildBuilderHub(builder); return true;
        }
        void BuildBuilderEntry()
        {
            if (R26Builder.Instance == null) return;
            FrontButton("BUILDER", 40, 655, 270, 64, OpenBuilderHub, Hex(R25Theme.Raised), Hex(R25Theme.Text), 22);
        }

        // ---- shared pieces ----
        // 0.2.0 PLAN step 10 (DESIGN: "Builder, stock builder, PAINT: toolbox tray of stickers; colours as paint-chip swatches"): tabs and
        // choices are paper stickers with toner type, the chosen one pink; hover lightens the paper instead of turning it navy.
        Button BuilderTab(string caption, float x, float y, float width, bool selected, Action action)
        { return BuilderSticker(FrontButton(caption, x, y, width, 48, action, selected ? Zine.ZineTheme.Pink : Zine.ZineTheme.PaperDarkShown, Zine.ZineTheme.Toner, 20)); }
        Button BuilderChoice(string caption, float x, float y, float width, float height, bool selected, Action action, float fontPixels = 20)
        { return BuilderSticker(FrontButton(caption, x, y, width, height, action, selected ? Zine.ZineTheme.Pink : Zine.ZineTheme.PaperDarkShown, Zine.ZineTheme.Toner, fontPixels)); }
        Button BuilderSticker(Button button) { button.Hover = Color.Lerp(button.Normal, Color.white, .25f); SetHovered(button, false); return button; }
        // A paint chip: the colour on top, a paper strip along the bottom (toner when chosen) and a pink marker ring round the chosen one.
        void BuilderSwatch(int color, float x, float y, float width, float height, bool selected, Action action)
        {
            Color fill = R26BuilderRules.PaletteColor(color);
            if (selected) Quad(panel, "Swatch ring", FrontPoint(x + width * .5f, y + height * .5f), new Vector2((width + 12) * 2.2f / 1280, (height + 12) * 1.375f / 800), Zine.ZineTheme.Pink);
            var button = FrontButton("", x, y, width, height, action, fill, Hex(R25Theme.Text), 17);
            button.Hover = Color.Lerp(fill, Color.white, .3f); button.Edge.gameObject.SetActive(false); button.Edge = null; SetHovered(button, false);
            float strip = Mathf.Max(6f, height * .24f);
            var paper = Quad(panel, "Paint chip strip", FrontPoint(x + width * .5f, y + height - strip * .5f) + new Vector3(0, 0, -.002f), new Vector2(width * 2.2f / 1280, strip * 1.375f / 800), selected ? Zine.ZineTheme.Toner : Zine.ZineTheme.PaperShown);
            paper.GetComponent<MeshRenderer>().sortingOrder = 12;
        }
        void BuilderSwatches(float x, float y, float cell, float height, float gapX, float gapY, int selected, Action<int> choose)
        {
            for (int i = 0; i < R26BuilderRules.PaletteCount; i++)
            { int color = i; BuilderSwatch(color, x + (i % 6) * (cell + gapX), y + (i / 6) * (height + gapY), cell, height, color == selected, delegate { choose(color); }); }
        }
        static string BuilderMapLabel(string id) { var choice = World.R23MapCatalog.Find(id); return choice == null ? "MISSING MAP" : choice.Label; }

        // ---- hub: start screen > BUILDER ----
        void BuildBuilderHub(R26Builder builder)
        {
            title.text = "";
            if(R26PaintStudio.Instance.Mode==R26PaintMode.Panel){ PaintControls(false); R26PaintStudio.Instance.SetPanel(panel,FrontPoint(945,380)+new Vector3(0,0,-.09f)); return; }
            bool wide = builderHubTab == 0;
            if (wide) Quad(panel, "Builder backdrop", Vector3.zero, new Vector2(2.2f, 1.375f), Hex(R25Theme.Panel));
            else Quad(panel, "Builder backdrop", new Vector3(-.55f, 0, 0), new Vector2(1.1f, 1.375f), Hex(R25Theme.Panel));
            var heading = FrontText("BUILDER", 96, 50, 28, 170); heading.color = Hex(R25Theme.EmberHot);
            BuilderTab("MAPS", 190, 26, 130, builderHubTab == 0, delegate { SetBuilderHubTab(0); });
            BuilderTab("OUTFIT", 330, 26, 140, builderHubTab == 1, delegate { SetBuilderHubTab(1); });
            BuilderTab("WEAPONS", 480, 26, 150, builderHubTab == 2, delegate { SetBuilderHubTab(2); });
            if(builderHubTab==0)BuilderChoice("PAINT MATCH BUILDS",860,26,345,48,false,delegate { R26PaintStudio.Instance.Open(R26PaintMode.Panel);Build(); });
            if (builderHubTab == 0) BuildBuilderMaps(builder); else if (builderHubTab == 1) BuildBuilderOutfit(); else BuildBuilderWeapons();
            FrontButton("BACK", 40, 726, 170, 54, delegate { builderHub = false; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 22);
        }
        void BuildBuilderMaps(R26Builder builder)
        {
            var bases = World.R23MapCatalog.AvailableMaps; int defaultIndex = 0;
            for (int i = 0; i < bases.Length; i++) if (bases[i].Id == R26BuilderRules.DefaultBaseMap) defaultIndex = i;
            if (builderBaseIndex < 0 || builderBaseIndex >= bases.Length) builderBaseIndex = defaultIndex;
            FrontText("NEW MAP ON", 130, 128, 20, 200);
            FrontButton("<", 240, 104, 54, 48, delegate { if(bases.Length==0)return;builderBaseIndex = (builderBaseIndex + bases.Length - 1) % bases.Length; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 26);
            FrontText(bases.Length == 0 ? "NO MAPS" : Clean(bases[builderBaseIndex].Label, 30), 520, 128, 22, 430).color = Hex(R25Theme.Teal);
            FrontButton(">", 746, 104, 54, 48, delegate { if(bases.Length==0)return;builderBaseIndex = (builderBaseIndex + 1) % bases.Length; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 26);
            var create = FrontButton("CREATE", 830, 98, 230, 60, delegate { if (bases.Length > 0 && builder.NewMap(bases[builderBaseIndex].Id)) builderHub = true; else Build(); }, Hex(R25Theme.Primary), Hex(R25Theme.TextOnEmber), 26);
            create.Enabled = bases.Length > 0 && builder.CanEdit; if (!create.Enabled) SetButtonStyle(create, Hex(R25Theme.Disabled), Hex(R25Theme.TextDisabled));
            if (builderBaseIndex != defaultIndex) FrontButton("DEFAULT MAP", 1080, 104, 160, 48, delegate { builderBaseIndex = defaultIndex; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 18);

            var maps = R26BuilderStore.Maps; int pages = Mathf.Max(1, (maps.Count + BuilderMapsPerPage - 1) / BuilderMapsPerPage); builderMapPage = Mathf.Clamp(builderMapPage, 0, pages - 1);
            FrontText("YOUR MAPS", 110, 196, 18, 160).color = Hex(R25Theme.TextDim); FrontText("BUILT ON", 470, 196, 18, 200).color = Hex(R25Theme.TextDim); FrontText("PIECES", 660, 196, 18, 100).color = Hex(R25Theme.TextDim);
            if (maps.Count == 0) FrontText("NOTHING BUILT YET.  CREATE A MAP TO START.", 640, 380, 24, 1000).color = Hex(R25Theme.TextDim);
            for (int slot = 0; slot < BuilderMapsPerPage; slot++)
            {
                int index = builderMapPage * BuilderMapsPerPage + slot; if (index >= maps.Count) break; var map = maps[index]; float y = 218 + slot * 86; string name = map.Name;
                Quad(panel, "Builder row backdrop", FrontPoint(640, y + 38), new Vector2(1200 * 2.2f / 1280, 76 * 1.375f / 800), Hex(R25Theme.Header));
                var label = FrontText(Clean(name, 24), 190, y + 38, 24, 330); if (builder.ActiveMap == name) label.color = Hex(R25Theme.EmberHot);
                FrontText(Clean(BuilderMapLabel(map.BaseMap), 22), 470, y + 38, 18, 250); FrontText(map.Pieces.ToString(), 660, y + 38, 20, 90);
                if (builderConfirmDelete == name)
                {
                    FrontText("DELETE THIS MAP?", 850, y + 38, 20, 220).color = Hex(R25Theme.DangerText);
                    FrontButton("DELETE", 980, y + 10, 120, 56, delegate { R26BuilderStore.Delete(name); builderConfirmDelete = null; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 20);
                    FrontButton("KEEP", 1110, y + 10, 120, 56, delegate { builderConfirmDelete = null; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
                    continue;
                }
                var edit = FrontButton("EDIT", 720, y + 10, 110, 56, delegate { if (!builder.EditMap(name)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
                var play = FrontButton("PLAY", 840, y + 10, 110, 56, delegate { if (!builder.PlayMap(name)) Build(); }, Hex(R25Theme.Primary), Hex(R25Theme.TextOnEmber), 20);
                edit.Enabled = play.Enabled = builder.CanEdit; if (!builder.CanEdit) { SetButtonStyle(edit, Hex(R25Theme.Disabled), Hex(R25Theme.TextDisabled)); SetButtonStyle(play, Hex(R25Theme.Disabled), Hex(R25Theme.TextDisabled)); }
                bool on = builder.ActiveMap == name;
                BuilderChoice(on ? "ON MAP" : "OFF", 960, y + 10, 130, 56, on, delegate { builder.SetActiveMap(on ? "" : name); Build(); });
                FrontButton("DELETE", 1100, y + 10, 130, 56, delegate { builderConfirmDelete = name; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.TextDim), 18);
            }
            if (pages > 1)
            {
                FrontButton("<", 520, 660, 60, 46, delegate { builderMapPage = (builderMapPage + pages - 1) % pages; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 24);
                FrontText((builderMapPage + 1) + " / " + pages, 640, 683, 18, 100);
                FrontButton(">", 700, 660, 60, 46, delegate { builderMapPage = (builderMapPage + 1) % pages; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 24);
            }
            string note = !String.IsNullOrEmpty(builder.Status) ? builder.Status : "A built map sits on its base map.  ON MAP: its pieces are there whenever you play that map offline.";
            FrontText(Clean(note, 110), 740, 752, 17, 1000).color = Hex(R25Theme.TextDim);
        }
        void BuildBuilderOutfit()
        {
            int chosen = R26BuilderCosmetics.OutfitColor; float strength = R26BuilderCosmetics.OutfitStrength;
            FrontText("OUTFIT COLOR", 320, 112, 24, 560);
            BuilderSwatches(60, 144, 80, 58, 9, 10, chosen, delegate (int color) { R26BuilderCosmetics.SetOutfit(color, R26BuilderCosmetics.OutfitStrength < .05f ? .6f : R26BuilderCosmetics.OutfitStrength); Build(); });
            BuilderChoice("ORIGINAL COLORS", 60, 428, 280, 52, chosen < 0, delegate { R26BuilderCosmetics.SetOutfit(-1, R26BuilderCosmetics.OutfitStrength); Build(); });
            FrontText("STRENGTH", 130, 524, 20, 160);
            float[] steps = { .3f, .6f, .85f, 1f }; string[] names = { "LIGHT", "MEDIUM", "STRONG", "FULL" };
            for (int i = 0; i < steps.Length; i++)
            { float value = steps[i]; var step = BuilderChoice(names[i], 210 + i * 104, 498, 98, 52, chosen >= 0 && Mathf.Abs(strength - value) < .01f, delegate { R26BuilderCosmetics.SetOutfit(R26BuilderCosmetics.OutfitColor, value); Build(); }, 17); step.Enabled = chosen >= 0; if (chosen < 0) SetButtonStyle(step, Hex(R25Theme.Disabled), Hex(R25Theme.TextDisabled)); }
            BuilderChoice("FREEHAND BRUSH",360,584,245,56,false,delegate { builderHub=false; OpenAppearance(); R26PaintStudio.Instance.Open(R26PaintMode.Outfit); Build(); });
            FrontButton("CHANGE OUTFIT", 60, 584, 280, 56, OpenAppearance, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            FrontText("The color washes over the outfit you wear.\nOther players see it in rooms.", 330, 678, 17, 580).color = Hex(R25Theme.TextDim);
        }
        void BuildBuilderWeapons()
        {
            if (options.Count == 0) { FrontText("NO WEAPONS AVAILABLE", 320, 300, 22, 560); return; }
            builderWeaponIndex = (builderWeaponIndex % options.Count + options.Count) % options.Count; var option = options[builderWeaponIndex]; string weapon = option.Id;
            FrontButton("<", 50, 96, 70, 60, delegate { builderWeaponIndex--; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 34);
            FrontText(Clean(option.Label, 26), 320, 126, 28, 380).color = Hex(R25Theme.Teal);
            FrontButton(">", 520, 96, 70, 60, delegate { builderWeaponIndex++; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 34);
            if (R26WeaponSkins.IsSkinnable(weapon))
            {
                var skins = R26WeaponSkins.Options(weapon); string worn = R26WeaponSkins.Effective(weapon); int current = 0; for (int i = 0; i < skins.Count; i++) if (skins[i].Id == worn) current = i;
                FrontText("SKIN", 80, 206, 18, 80).color = Hex(R25Theme.TextDim);
                var previous = FrontButton("<", 130, 180, 56, 52, delegate { R26WeaponSkins.Select(weapon, skins[(current + skins.Count - 1) % skins.Count].Id); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 26);
                FrontText(Clean(R26WeaponSkins.Label(worn), 22), 340, 206, 20, 290);
                var next = FrontButton(">", 494, 180, 56, 52, delegate { R26WeaponSkins.Select(weapon, skins[(current + 1) % skins.Count].Id); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 26);
                previous.Enabled = next.Enabled = skins.Count > 1;
            }
            else FrontText("THIS WEAPON HAS ONE LOOK", 320, 206, 18, 520).color = Hex(R25Theme.TextDim);
            int chosen = R26BuilderCosmetics.WeaponColor(weapon);
            FrontText("COLOR", 320, 270, 20, 560);
            BuilderSwatches(60, 294, 80, 50, 9, 9, chosen, delegate (int color) { R26BuilderCosmetics.SetWeaponColor(weapon, color); Build(); });
            BuilderChoice("ORIGINAL COLORS", 60, 540, 280, 52, chosen < 0, delegate { R26BuilderCosmetics.SetWeaponColor(weapon, -1); Build(); });
            BuilderChoice("FREEHAND BRUSH",60,610,280,55,false,delegate { builderHub=false; OpenWeapons(); BrowseWeapon(weapon); R26PaintStudio.Instance.Open(R26PaintMode.Weapon,weapon); Build(); });
            FrontButton("SKIN BOARD", 360, 540, 230, 52, delegate { builderHub = false; OpenWeapons(); BrowseWeapon(weapon); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            FrontText("Skin and color are kept for each weapon on this headset.", 330, 686, 17, 580).color = Hex(R25Theme.TextDim);
            PublishWeaponViewed(weapon);   // the lobby gallery shows the gun beside the panel, as on the WEAPONS page
        }

        // ---- the Builder pause / exit menu (left menu button, or EXIT in the tools header) ----
        void BuildBuilderExitMenu(R26Builder builder)
        {
            Quad(panel, "Builder backdrop", Vector3.zero, new Vector2(2.2f, 1.375f), Hex(R25Theme.Panel));
            var scene = builder.Scene; bool unsaved = builder.HasUnsavedChanges;
            FrontText("EXIT BUILDER", 640, 62, 34, 600).color = Hex(R25Theme.EmberHot);
            string summary = Clean(scene.Name.Length == 0 ? "NEW MAP" : scene.Name, 24) + "   |   " + scene.Count + " / " + R26BuilderRules.MaxPieces + " PIECES" + (unsaved ? "   |   UNSAVED CHANGES" : "   |   SAVED");
            FrontText(summary, 640, 114, 19, 1080).color = Hex(unsaved ? R25Theme.EmberHot : R25Theme.Teal);

            FrontButton("RESUME BUILDING", 340, 162, 600, 74, delegate { builderConfirmExit = false; builder.CloseMenu(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 26);
            FrontButton("SAVE AND EXIT", 340, 254, 600, 84, delegate { builderConfirmExit = false; if (!builder.ExitEdit(true)) Build(); }, Hex(R25Theme.Primary), Hex(R25Theme.TextOnEmber), 28);
            FrontButton("SAVE AND PLAY", 340, 356, 290, 68, delegate { builderConfirmExit = false; if (!builder.ExitEdit(true, true)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Teal), 22);
            FrontButton(unsaved ? "SAVE & MAIN MENU" : "MAIN MENU", 650, 356, 290, 68, delegate { builderConfirmExit = false; if (!builder.ExitEdit(unsaved, false, true)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 21);

            if (builderConfirmExit)
            {
                FrontText("LOSE UNSAVED CHANGES?", 640, 462, 22, 600).color = Hex(R25Theme.DangerText);
                FrontButton("DISCARD AND EXIT", 340, 492, 290, 66, delegate { builderConfirmExit = false; if (!builder.ExitEdit(false)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 21);
                FrontButton("KEEP EDITING", 650, 492, 290, 66, delegate { builderConfirmExit = false; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 21);
            }
            else
            {
                FrontButton(unsaved ? "EXIT WITHOUT SAVING" : "EXIT TO BUILDER HUB", 340, 444, 600, 68, delegate { if (builder.HasUnsavedChanges) { builderConfirmExit = true; Build(); } else if (!builder.ExitEdit(false)) Build(); }, Hex(R25Theme.Raised), Hex(unsaved ? R25Theme.DangerText : R25Theme.TextDim), 22);
                FrontButton("BUILDER TOOLS (" + builder.OffSecondaryName + ")", 340, 536, 290, 58, delegate { builderConfirmExit = false; builder.OpenMenu(builder.MenuTab); }, Hex(R25Theme.Raised), Hex(R25Theme.TextDim), 19);
                FrontButton("SAVE", 650, 536, 290, 58, delegate { builder.Save(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.TextDim), 20);
            }

            FrontText("LEFT MENU: PAUSE / EXIT   |   " + builder.OffSecondaryName + ": BUILDER TOOLS   |   " + builder.ToolPrimaryName + ": SHAPES", 640, 662, 17, 1140).color = Hex(R25Theme.TextDim);
            if (!String.IsNullOrEmpty(builder.Status)) FrontText(Clean(builder.Status, 70), 640, 738, 19, 1100).color = Hex(R25Theme.Teal);
        }

        // ---- the Builder menu while editing ----
        void BuildBuilderEditMenu(R26Builder builder)
        {
            Quad(panel, "Builder backdrop", Vector3.zero, new Vector2(2.2f, 1.375f), Hex(R25Theme.Panel));
            var scene = builder.Scene; int tab = builder.MenuTab;
            FrontText(Clean(scene.Name.Length == 0 ? "NEW MAP" : scene.Name, 18), 140, 38, 22, 240).color = Hex(R25Theme.EmberHot);
            FrontText(scene.Count + " / " + R26BuilderRules.MaxPieces + " PIECES" + (builder.HasUnsavedChanges ? "  *" : ""), 140, 70, 16, 240).color = Hex(scene.Full ? R25Theme.DangerText : R25Theme.TextDim);
            string[] tabs = { "SHAPES", "PAINT", "SNAP", "MAP", "HELP" };
            for (int i = 0; i < tabs.Length; i++) { int index = i; FrontButton(tabs[i], 280 + i * 132, 26, 124, 48, delegate { builderConfirmClear = builderConfirmExit = false; builder.SetMenuTab(index); }, Hex(tab == i ? R25Theme.RaisedSelected : R25Theme.Raised), Hex(R25Theme.Text), 19); }
            FrontButton("EXIT", 956, 26, 134, 48, delegate { builderConfirmClear = builderConfirmExit = false; builder.OpenExitMenu(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 20);
            FrontButton("CLOSE", 1100, 26, 140, 48, builder.CloseMenu, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            if (tab == 0) BuildBuilderShapes(builder); else if (tab == 1) BuildBuilderPaint(builder); else if (tab == 2) BuildBuilderSnap(builder); else if (tab == 3) BuildBuilderMapTab(builder); else BuildBuilderHelp(builder);
            if (!String.IsNullOrEmpty(builder.Status) && tab != 4) FrontText(Clean(builder.Status, 70), 640, 762, 18, 1100).color = Hex(R25Theme.Teal);
        }
        void BuildBuilderShapes(R26Builder builder)
        {
            if (stockPiecesOpen) { BuildStockCatalog(builder,false); return; }
            int stampPages = (R26BuilderStamps.Count + 7) / 8; if (builderStampPage >= stampPages) builderStampPage = stampPages - 1;
            if (builderStampPage >= 0)
            {
                for (int slot = 0; slot < 8; slot++)
                {
                    int index = builderStampPage * 8 + slot; if (index >= R26BuilderStamps.Count) break; float x = 70 + (slot % 4) * 290, y = 104 + (slot / 4) * 236;
                    var button = FrontButton(Clean(R26BuilderStamps.Name(index), 18), x, y, 270, 216, delegate { builder.ChooseStamp(index); }, Hex(builder.PlaceStamp == index ? R25Theme.RaisedSelected : R25Theme.Raised), Hex(R25Theme.Text), 20);
                    button.Caption.transform.localPosition = new Vector3(0, -button.Size.y * .5f + .032f, -.004f);
                    var thumbnail = builder.World.MakeStampThumbnail(R26BuilderStamps.Build(index, builder.BrushColor, builder.BrushFinish), .2f, 5); thumbnail.transform.SetParent(button.Surface, false);
                    thumbnail.transform.localPosition = new Vector3(0, .028f, -.16f); thumbnail.transform.localRotation = Quaternion.Euler(-24, 32, 0);
                }
                if (stampPages > 1)
                {
                    FrontButton("<", 520, 580, 60, 46, delegate { builderStampPage = (builderStampPage + stampPages - 1) % stampPages; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 24);
                    FrontText((builderStampPage + 1) + " / " + stampPages, 640, 603, 18, 100);
                    FrontButton(">", 700, 580, 60, 46, delegate { builderStampPage = (builderStampPage + 1) % stampPages; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 24);
                }
                else FrontText("A STAMP IS PLACED AS ONE GROUP.  PULL THE TRIGGER TO PLACE IT.", 400, 608, 18, 660).color = Hex(R25Theme.TextDim);
            }
            else
            {
            for (int i = 0; i < R26BuilderRules.ShapeCount; i++)
            {
                int shape = i; float x = 70 + (i % 4) * 290, y = 104 + (i / 4) * 236;
                var button = FrontButton(R26BuilderRules.ShapeNames[i], x, y, 270, 216, delegate { builder.ChooseShape(shape); }, Hex(builder.Tool == R26BuilderTool.Place && builder.PlaceStock == 0 && builder.PlaceShape == i ? R25Theme.RaisedSelected : R25Theme.Raised), Hex(R25Theme.Text), 22);
                button.Caption.transform.localPosition = new Vector3(0, -button.Size.y * .5f + .032f, -.004f);
                // A real, lit copy of the shape in the current paint, turned so three faces show.
                var thumbnail = builder.World.MakeThumbnail((R26BuilderShape)i, builder.BrushColor, builder.BrushFinish, 5); thumbnail.transform.SetParent(button.Surface, false);
                Vector3 size = R26BuilderMeshes.DefaultSize((R26BuilderShape)i); float fit = .135f / Mathf.Max(size.x, Mathf.Max(size.y, size.z));
                thumbnail.transform.localPosition = new Vector3(0, .028f, -.14f); thumbnail.transform.localRotation = Quaternion.Euler(-24, 32, 0); thumbnail.transform.localScale = size * fit;
            }
            FrontText("PICK A SHAPE, THEN PULL THE TRIGGER TO PLACE IT.", 400, 608, 18, 660).color = Hex(R25Theme.TextDim);
            }
            BuilderChoice("HAND", 70, 650, 180, 60, builder.Tool == R26BuilderTool.Hand, delegate { builder.SetTool(R26BuilderTool.Hand); builder.CloseMenu(); });
            BuilderChoice("PAINT TOOL", 260, 650, 210, 60, builder.Tool == R26BuilderTool.Paint, delegate { builder.SetTool(R26BuilderTool.Paint); builder.CloseMenu(); });
            BuilderChoice(builderStampPage >= 0 ? "SHAPES" : "STAMPS", 480, 650, 200, 60, false, delegate { builderStampPage = builderStampPage >= 0 ? -1 : 0; Build(); });
            BuilderChoice("STOCK", 690, 650, 160, 60, false, delegate { stockPiecesOpen = true; stockCategory = null; stockPage = 0; Build(); });
            var undo = FrontButton("UNDO", 860, 650, 170, 60, delegate { builder.Undo(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); undo.Enabled = builder.Scene.CanUndo;
            var redo = FrontButton("REDO", 1040, 650, 170, 60, delegate { builder.Redo(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); redo.Enabled = builder.Scene.CanRedo;
        }
        void BuildBuilderPaint(R26Builder builder)
        {
            if (stockSurfacesOpen) { BuildStockCatalog(builder,true); return; }
            if(builder.Tool==R26BuilderTool.Brush){PaintControls(true);return;}
            BuilderChoice("FREEHAND BRUSH",70,686,300,60,false,delegate { builder.SetTool(R26BuilderTool.Brush); Build(); });
            BuilderChoice("STOCK MATERIALS",390,686,360,60,false,delegate { stockSurfacesOpen = true; stockCategory = null; stockPage = 0; Build(); });
            FrontText("COLOR", 420, 112, 20, 700);
            BuilderSwatches(70, 136, 112, 78, 12, 12, builder.BrushColor, delegate (int color) { builder.SetBrush(color, builder.BrushFinish); Build(); });
            FrontText("FINISH", 1010, 112, 20, 380);
            for (int i = 0; i < R26BuilderRules.FinishCount; i++) { int finish = i; BuilderChoice(R26BuilderRules.FinishNames[i], 850, 136 + i * 90, 330, 78, builder.BrushFinish == i, delegate { builder.SetBrush(builder.BrushColor, finish); Build(); }, 22); }
            var sample = builder.World.MakeThumbnail(R26BuilderShape.Sphere, builder.BrushColor, builder.BrushFinish, 5); sample.transform.SetParent(panel, false);
            sample.transform.localPosition = FrontPoint(1010, 590) + new Vector3(0, 0, -.14f); sample.transform.localScale = Vector3.one * .16f;
            BuilderChoice("PAINT TOOL", 70, 520, 300, 64, builder.Tool == R26BuilderTool.Paint, delegate { builder.SetTool(R26BuilderTool.Paint); builder.CloseMenu(); });
            BuilderChoice(builder.BrushGhost ? "COLLISION  OFF" : "COLLISION  ON", 390, 520, 360, 64, builder.BrushGhost, delegate { builder.SetBrushGhost(!builder.BrushGhost); Build(); });
            string note = builder.SelectionCount > 0 ? "COLOR, FINISH AND COLLISION APPLY TO THE " + builder.SelectionCount + " SELECTED" : "NEW PIECES USE THIS PAINT.  PAINT TOOL: TRIGGER PAINTS A PIECE, GRIP PICKS ITS COLOUR.";
            FrontText(note, 410, 630, 18, 700).color = Hex(R25Theme.TextDim);
        }
        void BuildBuilderSnap(R26Builder builder)
        {
            var settings = R26BuilderStore.Settings;
            FrontText("GRID", 130, 150, 22, 160);
            for (int i = 0; i < R26BuilderRules.GridSteps.Length; i++) { int index = i; BuilderChoice(R26BuilderRules.GridSteps[i].ToString("0.##") + " M", 220 + i * 150, 118, 140, 64, settings.snap && settings.gridIndex == i, delegate { builder.SetGridIndex(index); Build(); }); }
            FrontText("ANGLE", 130, 256, 22, 160);
            for (int i = 0; i < R26BuilderRules.AngleSteps.Length; i++) { int index = i; BuilderChoice(R26BuilderRules.AngleSteps[i].ToString("0") + " DEG", 220 + i * 150, 224, 140, 64, settings.snap && settings.angleIndex == i, delegate { builder.SetAngleIndex(index); Build(); }); }
            BuilderChoice(settings.snap ? "SNAPPING  ON" : "SNAPPING  OFF", 220, 340, 340, 68, settings.snap, delegate { builder.SetSnap(!builder.SnapOn); Build(); }, 22);
            FrontText("CLICK THE " + builder.OffSideName + " STICK TO SWITCH SNAPPING WHILE YOU BUILD", 880, 374, 17, 560).color = Hex(R25Theme.TextDim);
            BuilderChoice(builder.Fly ? "MOVING  FLY" : "MOVING  WALK", 220, 440, 340, 68, builder.Fly, delegate { builder.SetFly(!builder.Fly); Build(); }, 22);
            FrontText("CLICK THE " + builder.ToolSideName + " STICK TO SWITCH.  WALK USES FLOORS AND WALLS.", 880, 474, 17, 560).color = Hex(R25Theme.TextDim);
            BuilderChoice(builder.Hints ? "BUTTON CARD  ON" : "BUTTON CARD  OFF", 220, 540, 340, 68, builder.Hints, delegate { builder.SetHints(!builder.Hints); Build(); }, 22);
            FrontText("THE CARD ON YOUR " + builder.OffSideName + " HAND SHOWS WHAT EACH BUTTON DOES", 880, 574, 17, 560).color = Hex(R25Theme.TextDim);
        }
        void BuildBuilderMapTab(R26Builder builder)
        {
            var scene = builder.Scene;
            FrontText(Clean(scene.Name, 24), 330, 138, 30, 500); FrontText("ON " + Clean(BuilderMapLabel(scene.BaseMap), 28), 330, 178, 18, 500).color = Hex(R25Theme.TextDim);
            FrontButton("RENAME", 620, 112, 180, 60, delegate { builderRenaming = true; builderNameDraft = builder.Scene.Name; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            FrontButton("SAVE", 830, 112, 180, 60, delegate { builder.Save(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 22);
            FrontButton("PLAY", 1030, 112, 190, 60, delegate { if (!builder.ExitEdit(true, true)) Build(); }, Hex(R25Theme.Primary), Hex(R25Theme.TextOnEmber), 26);
            var undo = FrontButton(scene.CanUndo ? "UNDO " + Clean(scene.UndoLabel, 10) : "UNDO", 70, 250, 270, 64, delegate { builder.Undo(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); undo.Enabled = scene.CanUndo;
            var redo = FrontButton(scene.CanRedo ? "REDO " + Clean(scene.RedoLabel, 10) : "REDO", 360, 250, 270, 64, delegate { builder.Redo(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); redo.Enabled = scene.CanRedo;
            FrontText(builder.SelectionCount + " SELECTED", 940, 282, 20, 520).color = Hex(R25Theme.TextDim);
            FrontButton("SELECT ALL", 70, 340, 270, 64, delegate { builder.SelectAll(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            FrontButton("SELECT NONE", 360, 340, 270, 64, delegate { builder.ClearSelection(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            var group = FrontButton("GROUP", 650, 340, 180, 64, delegate { builder.GroupSelection(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); group.Enabled = builder.SelectionCount > 1;
            var ungroup = FrontButton("UNGROUP", 840, 340, 180, 64, delegate { builder.UngroupSelection(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); ungroup.Enabled = builder.SelectionCount > 0;
            var copy = FrontButton("COPY SELECTED", 70, 430, 270, 64, delegate { builder.DuplicateSelection(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20); copy.Enabled = builder.SelectionCount > 0;
            var delete = FrontButton("DELETE SELECTED", 360, 430, 270, 64, delegate { builder.DeleteSelection(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 20); delete.Enabled = builder.SelectionCount > 0;
            if (builderConfirmClear)
            {
                FrontText("REMOVE EVERY PIECE?", 780, 462, 20, 280).color = Hex(R25Theme.DangerText);
                FrontButton("REMOVE ALL", 930, 430, 150, 64, delegate { builderConfirmClear = false; builder.ClearAll(); Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 18);
                FrontButton("KEEP", 1090, 430, 130, 64, delegate { builderConfirmClear = false; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 18);
            }
            else { var clear = FrontButton("CLEAR ALL", 1040, 430, 180, 64, delegate { builderConfirmClear = true; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.TextDim), 20); clear.Enabled = scene.Count > 0; }
            FrontButton("SAVE AND EXIT", 70, 600, 360, 76, delegate { if (!builder.ExitEdit(true)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 24);
            if (builderConfirmExit)
            {
                FrontText("LOSE UNSAVED CHANGES?", 700, 638, 20, 300).color = Hex(R25Theme.DangerText);
                FrontButton("EXIT", 870, 606, 150, 64, delegate { builderConfirmExit = false; if (!builder.ExitEdit(false)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.DangerText), 20);
                FrontButton("STAY", 1030, 606, 150, 64, delegate { builderConfirmExit = false; Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.Text), 20);
            }
            else FrontButton("EXIT WITHOUT SAVING", 460, 606, 330, 64, delegate { if (builder.HasUnsavedChanges) { builderConfirmExit = true; Build(); } else if (!builder.ExitEdit(false)) Build(); }, Hex(R25Theme.Raised), Hex(R25Theme.TextDim), 20);
        }
        void BuildBuilderHelp(R26Builder builder)
        {
            string t = builder.ToolSideName, o = builder.OffSideName;
            string[] keys = { t + " TRIGGER", o + " TRIGGER + " + t + " TRIGGER", o + " GRIP + " + t + " TRIGGER", "BOTH " + o + " + " + t + " TRIGGER", t + " GRIP", builder.ToolSecondaryName, builder.OffPrimaryName + " HELD + " + t + " TRIGGER", builder.ToolPrimaryName, builder.OffSecondaryName, "LEFT MENU BUTTON", builder.OffSecondaryName + " HELD + " + t + " STICK", o + " STICK / " + t + " STICK", "STICK CLICKS" };
            string[] values = { "MOVE THE PIECE YOU POINT AT.  STICK: PUSH / PULL", "ROTATE WITH YOUR WRIST.  STICK: ONE STEP", "SCALE: DRAG AN EDGE (1 AXIS) OR CORNER (2 AXES) ALONG THE FACE", "RESIZE THE WHOLE PIECE OR GROUP", "COPY, CARRY THE COPY, RELEASE TO DROP", "DELETE  (CANCELS A DRAG)", "ADD OR REMOVE FROM THE SELECTION", "SHAPES", "BUILDER TOOLS MENU  (SHAPES, PAINT, SNAP, MAP)", "PAUSE / EXIT BUILDER  (SAVE, PLAY, LEAVE)", "LEFT: UNDO    RIGHT: REDO", "FLY WHERE YOU LOOK / TURN, UP AND DOWN", o + ": SNAP ON-OFF    " + t + ": FLY-WALK" };
            for (int i = 0; i < keys.Length; i++)
            {
                float y = 114 + i * 44; var key = FrontText(keys[i], 250, y, 17, 420); key.color = Hex(R25Theme.EmberHot); key.anchor = TextAnchor.MiddleRight; key.alignment = TextAlignment.Right; key.transform.localPosition = FrontPoint(470, y);
                var value = FrontText(values[i], 800, y, 17, 740); value.anchor = TextAnchor.MiddleLeft; value.alignment = TextAlignment.Left; value.transform.localPosition = FrontPoint(500, y);
            }
            FrontText("WHILE PLACING A SHAPE:  " + o + " TRIGGER + STICK TURNS IT,  " + o + " GRIP + STICK CHANGES ITS SIZE,  " + t + " GRIP MATCHES A PIECE.", 640, 720, 17, 1180).color = Hex(R25Theme.TextDim);
        }
        void BuildBuilderRename(R26Builder builder)
        {
            Quad(panel, "Builder backdrop", Vector3.zero, new Vector2(2.2f, 1.375f), Hex(R25Theme.Panel));
            FrontText("NAME THIS MAP", 640, 70, 26, 600);
            builderNameDisplay = Text(panel, "", new Vector3(0, .475f, -.025f), .058f, 1.4f, Hex(R25Theme.Teal));
            BuildKeyboardCharacters((caption, column, row, action) => NameKeyButton(caption, column, .29f - row * .115f, 1, action), key => BuilderType(key.ToString()));
            NameKeyButton("DEL", 8.5f, -.055f, 2, delegate { BuilderType("DEL"); });
            NameKeyButton("SPACE", 4.5f, -.17f, 6, delegate { BuilderType(" "); });
            NameKeyButton("CLEAR", 8.5f, -.17f, 2, delegate { BuilderType("CLEAR"); });
            AddButton(panel, "CANCEL", -.30f, -.33f, .50f, .11f, delegate { builderRenaming = false; Build(); }, .032f);
            var done = AddButton(panel, "DONE", .30f, -.33f, .50f, .11f, delegate { if (builder.Rename(builderNameDraft)) builderRenaming = false; Build(); }, .032f); SetButtonStyle(done, Hex(R25Theme.Primary), Hex(R25Theme.TextOnEmber));
            if (!String.IsNullOrEmpty(builder.Status)) Text(panel, Clean(builder.Status, 60), new Vector3(0, -.46f, -.025f), .019f, 1.16f, Hex(R25Theme.TextDim));
            BuilderType("");
        }
        // Typing changes the caption in place, so the pointer keeps its key.
        void BuilderType(string key)
        {
            if (key == "DEL") { if (builderNameDraft.Length > 0) builderNameDraft = builderNameDraft.Substring(0, builderNameDraft.Length - 1); }
            else if (key == "CLEAR") builderNameDraft = "";
            else if (key.Length > 0 && builderNameDraft.Length < 24) builderNameDraft += key == "_" ? "_" : key.ToUpperInvariant();
            if (builderNameDisplay != null) builderNameDisplay.text = builderNameDraft.Length == 0 ? "_" : builderNameDraft + "_";
        }
    }
}
#endif
