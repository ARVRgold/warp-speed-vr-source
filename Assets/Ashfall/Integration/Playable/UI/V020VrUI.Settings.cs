#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.World;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 7, mockups/04-settings.png): SETTINGS is one zine sheet with index tabs, in the order players use them:
    /// SOUND, MOVE, AIM &amp; GUNS, LOOK, BUTTONS, YOU, and since 0.3.2 PLAYERS (R32VrUI.Players.cs). It replaces the R23 settings root and its LOCOMOTION / GENERAL / WEAPONS /
    /// AWP / GRAPHICS / CONTROLS popups. Every row is a ◂ value ▸ lane (amounts step in fixed increments and stop at the ends;
    /// choices wrap) or a chip for an action. Each lane writes the same preference the old page wrote (R23UiSettings through
    /// Publish / ApplyNumeric, voice, map visuals, controller mapping, health drops). The help for the row you point at is
    /// written on a note in the margin. The name keyboard stays its own page; CREDITS and STATS open from YOU.
    /// </summary>
    public sealed partial class R23VrUI
    {
        const float SetWidth = 1.40f, SetHeight = 1.50f, SetPad = .04f, SetNoteWidth = .40f, SetNoteGap = .04f, SetTabWidth = .40f;
        static readonly string[] SettingsTabs = { "SOUND", "MOVE", "AIM & GUNS", "LOOK", "BUTTONS", "YOU", "PLAYERS" };
        static readonly string[] SettingsTabLines =
        {
            "VOLUMES, CHATTER AND VOICE CHAT", "HOW YOU WALK, TURN AND FLING", "HANDS, AIM AND THE SOLOIST",
            "SHADOWS, REFLECTIONS, SUN SPOT", "FLIGHT, DRONE AND KILLSTREAK", "YOUR NAME, STATS AND CREDITS",
            "WHO YOU MET AND WHO YOU BLOCKED"
        };
        int settingsTab, settingsLanePage;
        float respawnArmedUntil = -1f;
        TextMeshPro settingsNoteText;
        readonly Dictionary<ZineControl, string> settingsZineHelp = new Dictionary<ZineControl, string>();
        readonly Dictionary<string, Func<string>> settingsProbes = new Dictionary<string, Func<string>>();
        readonly Dictionary<string, Action<string>> settingsRestores = new Dictionary<string, Action<string>>();

        /// <summary>The open settings tab (0 SOUND .. 5 YOU, 6 PLAYERS), for captures and tests.</summary>
        public int SettingsTab { get { return settingsTab; } }
        /// <summary>The stored preference behind a settings lane, by lane label (captures and tests).</summary>
        public string SettingsProbe(string label) { Func<string> read; return settingsProbes.TryGetValue(label, out read) ? read() : null; }
        /// <summary>Tests only: puts an amount back exactly when its saved value sat between two lane steps.</summary>
        public bool SettingsRestore(string label, string probe) { Action<string> put; if (!settingsRestores.TryGetValue(label, out put)) return false; put(probe); FlushPreferences(); Build(); return true; }

        sealed class SetRow
        {
            public string Label, Help;
            public string[] Values;
            public Func<int> Get;
            public Action<int> Set;
            public Func<string> Probe;
            public Action<string> Restore;
            public bool Wrap = true, Locked;
            public Action Tap; // a chip instead of a lane
        }

        /// <summary>The old settings page ids open their tab here (OpenWeaponSettings, OpenGraphicsFromMaps, captures).</summary>
        void SettingsTabFromPage()
        {
            if (settingsPage < 0 || settingsPage == NameKeyboardSettingsPage) return;
            settingsTab = settingsPage == 0 ? 1 : settingsPage == 2 || settingsPage == AwpSettingsPage ? 2 : settingsPage == 5 ? 3 : settingsPage == ControlsSettingsPage ? 4 : 0;
            settingsPage = -1; settingsLanePage = 0;
        }

        void BuildSettingsSheet()
        {
            SettingsTabFromPage();
            title.text = "";
            settingsZineHelp.Clear(); settingsProbes.Clear(); settingsRestores.Clear(); settingsNoteText = null;
            settingsTab = Mathf.Clamp(settingsTab, 0, SettingsTabs.Length - 1);
            HangSetlist("V020 settings " + SettingsTabs[settingsTab]);
            // Tabs (left), sheet and margin note (right) are centred together; the sheet grows up from the setlist's bottom edge
            // like GEAR, a little higher so the bottom row stays above -22 degrees.
            zineWall.localPosition += new Vector3(-(SetNoteWidth + SetNoteGap - SetTabWidth) * .5f * zineWall.localScale.x, ((SetHeight - GearSetlistBottom) * .5f + .10f) * zineWall.localScale.y, 0);
            var size = new Vector2(SetWidth, SetHeight);
            var sheet = Poster("Settings sheet", new Vector3(0, SetHeight * .5f, 0), size, ZineTheme.PaperShown, 211 + settingsTab);
            float pad = SetPad, inner = size.x - pad * 2f;
            float laneH = W(TargetDeg), rowStep = laneH + W(.45f);

            // Index tabs down the left edge (mockup 04): the open one is marked.
            float tabH = W(BottomDeg), tabGap = .014f;
            for (int i = 0; i < SettingsTabs.Length; i++)
            {
                int tab = i;
                var t = Track(ZineIndexTab.Create(sheet, SettingsTabs[i], new Vector2(SetTabWidth, tabH), ZineZone.Wall, 220 + i));
                FitCaption(t, ZineTheme.MenuText, 1.0f);
                t.SetChosen(i == settingsTab);
                t.Activated += delegate { settingsTab = tab; settingsLanePage = 0; respawnArmedUntil = -1f; playersStep = PlayersStep.List; playersPage = 0; Build(); };
                Place(t, size, -SetTabWidth + .01f, pad + .10f + i * (tabH + tabGap), t.Size);
            }

            var rows = SettingsRows(settingsTab);
            var lanes = rows.FindAll(r => r.Tap == null);
            var chips = rows.FindAll(r => r.Tap != null && !r.Label.StartsWith("RESET", StringComparison.Ordinal));
            var resets = rows.FindAll(r => r.Tap != null && r.Label.StartsWith("RESET", StringComparison.Ordinal));
            int perPage = settingsTab == 4 ? 6 : 7, pages = Mathf.Max(1, (lanes.Count + perPage - 1) / perPage);
            settingsLanePage = Mathf.Clamp(settingsLanePage, 0, pages - 1);

            float y = pad, pageW = .47f, headW = pages > 1 ? inner - pageW - .03f : inner;
            PosterText(sheet, size, SettingsTabs[settingsTab], ZineFont.Anton, 2.6f, ZineTheme.Toner, pad, y, headW); y += Adv(2.6f);
            PosterFit(sheet, size, new[] { SettingsTabLines[settingsTab] }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, y, headW);
            if (pages > 1)
            {
                var values = new string[pages];
                for (int i = 0; i < pages; i++) values[i] = (i + 1) + " / " + pages;
                var page = Track(ZineLane.Create(sheet, "PAGE", new Vector2(pageW, laneH), ZineZone.Wall, values, settingsLanePage, 239, .36f));
                FitValue(page);
                page.Changed += delegate (int i) { settingsLanePage = i; Build(); };
                settingsZineHelp[page] = "More rows on the next page.";
                Place(page, size, size.x - pad - pageW, pad + W(.6f), page.Size);
            }
            y += Adv(1.3f) + W(.6f);

            if (settingsTab == 4)
            {
                // BUTTONS: the four one-tap presets across the top.
                string[] presets = { "DEFAULT", "1-HAND", "STICK PILOT", "PRO WING" };
                float pw = (inner - .02f * 3) / 4f;
                for (int i = 0; i < presets.Length; i++)
                {
                    int preset = i;
                    var chip = Track(ZineChip.Create(sheet, presets[i], new Vector2(pw, laneH), ZineZone.Wall, 230 + i));
                    FitCaption(chip, ZineTheme.MenuText, 1.15f);
                    chip.Activated += delegate { SpeedControlsConfig.ApplyPreset(preset); Build(); };
                    settingsZineHelp[chip] = "Sets every flight and drone button at once.\nYou can still change single rows below.";
                    Place(chip, size, pad + i * (pw + .02f), y, chip.Size);
                }
                y += rowStep + W(.3f);
            }
            for (int i = settingsLanePage * perPage; i < Mathf.Min(lanes.Count, (settingsLanePage + 1) * perPage); i++)
            {
                BuildSettingsLane(sheet, size, lanes[i], pad, y, inner, 240 + i);
                y += rowStep;
            }
            string extra = SettingsExtraLine();
            if (extra.Length > 0) { PosterFit(sheet, size, new[] { extra }, ZineFont.BarlowBold, 1.2f, settingsTab == 4 && SpeedControlsConfig.ConflictSummary(Settings.GripSprint).Length > 0 ? ZineTheme.Enemy : ZineTheme.Toner, pad, y + W(.2f), inner); y += Adv(1.2f) + W(.4f); }
            // Chips (actions) two to a row under the lanes.
            float half = (inner - .02f) * .5f;
            for (int c = 0; c < chips.Count; c++) SettingsChip(sheet, size, chips[c], pad + (c % 2) * (half + .02f), y + (c / 2) * rowStep, half, laneH, 260 + c);

            if (settingsTab == 5)
            {
                // YOU: the rest of the sheet is your backstage pass.
                float passY = y + (chips.Count + 1) / 2 * rowStep + W(.6f), passH = Mathf.Min(size.y - pad - W(BottomDeg + .4f) - W(1.2f) - passY, .78f);
                if (passH > .40f) BuildBackstagePass(sheet, size, pad, passY, new Vector2(inner, passH));
            }

            if (settingsTab == PlayersTab) BuildPlayers(sheet, size, y);

            // BACK bottom left (the far corner: 3.6 degrees there); a tab's RESET bottom right.
            float chipH = W(BottomDeg + .4f), bottom = size.y - pad;
            var back = Track(ZineChip.Create(sheet, graphicsReturnToMaps ? "BACK TO MAPS" : "BACK", new Vector2(graphicsReturnToMaps ? .40f : .30f, chipH), ZineZone.Wall, 270));
            FitCaption(back, ZineTheme.MenuText, 1.15f);
            back.Activated += delegate
            {
                if (PlayersBack()) return;
                FlushPreferences();
                if (graphicsReturnToMaps) { graphicsReturnToMaps = false; settingsPage = -1; SetPage(R23UiPage.Maps); }
                else SetPage(returnPage);
            };
            Place(back, size, pad, bottom - chipH, back.Size);
            foreach (var reset in resets) SettingsChip(sheet, size, reset, size.x - pad - .42f, bottom - chipH, .42f, chipH, 271);

            BuildSettingsNote(size);
            LayerHomeWall();
        }

        void SettingsChip(Transform sheet, Vector2 size, SetRow row, float x, float y, float w, float h, int seed)
        {
            var r = row;
            var chip = Track(ZineChip.Create(sheet, row.Label, new Vector2(w, h), ZineZone.Wall, seed));
            chip.name = "Chip " + row.Label;
            FitCaption(chip, ZineTheme.MenuText, 1.15f);
            chip.Activated += delegate { r.Tap(); };
            if (row.Locked) chip.SetInteractable(false, row.Help);
            if (!string.IsNullOrEmpty(row.Help)) settingsZineHelp[chip] = row.Help;
            Place(chip, size, x, y, chip.Size);
        }

        void BuildSettingsLane(Transform sheet, Vector2 size, SetRow row, float x, float y, float w, int seed)
        {
            var lane = Track(ZineLane.Create(sheet, row.Label, new Vector2(w, W(TargetDeg)), ZineZone.Wall, row.Values, Mathf.Clamp(row.Get(), 0, row.Values.Length - 1), seed, .34f));
            lane.Wrap = row.Wrap;
            FitCaption(lane, ZineTheme.MenuText, 1.0f);
            FitValue(lane);
            var r = row;
            lane.Changed += delegate (int i) { r.Set(i); FlushPreferences(); Build(); };
            if (row.Locked) lane.SetInteractable(false, "Not connected yet");
            if (!string.IsNullOrEmpty(row.Help)) settingsZineHelp[lane] = row.Help;
            if (row.Probe != null) settingsProbes[row.Label] = row.Probe;
            if (row.Restore != null) settingsRestores[row.Label] = row.Restore;
            Place(lane, size, x, y, lane.Size);
        }

        /// <summary>The help note in the margin right of the sheet: hover a row and its help is written here.</summary>
        void BuildSettingsNote(Vector2 sheetSize)
        {
            settingsHelpDefault = "Point at a setting to read what it does.";
            for (int i = 0; i < settingsNotes.Length; i++) // 0.5.1: three sizes, the smallest that holds the words hangs there; before, everything after the third line was cut off
            {
                var noteSize = new Vector2(SetNoteWidth, .46f + .27f * i);
                var note = Poster("Settings help note", new Vector3(sheetSize.x * .5f + SetNoteGap + noteSize.x * .5f, SetHeight * .5f - .10f, 0), noteSize, ZineTheme.Lit(ZineTheme.Gold), 280);
                PosterText(note, noteSize, "HELP", ZineFont.Anton, 1.8f, ZineTheme.Toner, .03f, .03f, noteSize.x - .06f);
                var says = PosterText(note, noteSize, settingsHelpDefault, ZineFont.Barlow, 1.2f, ZineTheme.Toner, .03f, .03f + Adv(1.8f), noteSize.x - .06f,
                    TextAlignmentOptions.TopLeft, true, noteSize.y - .06f - Adv(1.8f));
                says.name = "Settings help text"; settingsNotes[i] = says; note.gameObject.SetActive(i == 0);
            }
            settingsNoteText = settingsNotes[0];
        }
        readonly TextMeshPro[] settingsNotes = new TextMeshPro[3];
        void SayInNote(string copy)
        {
            int fits = 0; while (fits < settingsNotes.Length - 1 && settingsNotes[fits].GetPreferredValues(copy, SetNoteWidth - .06f, 0f).y > settingsNotes[fits].rectTransform.rect.height) fits++;
            for (int i = 0; i < settingsNotes.Length; i++) settingsNotes[i].transform.parent.gameObject.SetActive(i == fits);
            settingsNoteText = settingsNotes[fits]; ZineText.Set(settingsNoteText, copy); settingsNoteText.ForceMeshUpdate();
        }

        /// <summary>Writes the hovered row's help on the margin note. False when the zine settings sheet is not showing.</summary>
        bool RefreshZineSettingsHelp()
        {
            if (settingsNoteText == null) return false;
            string copy = null;
            for (int hand = 1; hand >= 0 && copy == null; hand--)
                if (zineHovered[hand] != null) settingsZineHelp.TryGetValue(zineHovered[hand], out copy);
            copy = copy ?? settingsHelpDefault;
            if (settingsNoteText.text != copy) SayInNote(copy);
            return true;
        }

        string SettingsExtraLine()
        {
            if (settingsTab == 4)
            {
                string conflicts = SpeedControlsConfig.ConflictSummary(Settings.GripSprint);
                return conflicts.Length > 0 ? conflicts.Replace('\n', ' ').ToUpperInvariant() : "NO BUTTON CONFLICTS";
            }
            return "";
        }

        // ---------------------------------------------------------------- rows per tab

        const string JetHelp = "What fires the jetpack. X is the jump button: hold it in the air.\nA click of the left stick keeps it burning until you let the stick go.";
        List<SetRow> SettingsRows(int tab)
        {
            var rows = new List<SetRow>();
            switch (tab)
            {
                case 0: // SOUND
                    rows.Add(Amount("MASTER", 0, 1, .1f, () => Settings.MasterVolume, v => ApplyNumeric(3, v), Percent, R24SettingsHelpCopy.Personal(3)));
                    rows.Add(Amount("EFFECTS", 0, 1, .1f, () => Settings.SfxVolume, v => ApplyNumeric(4, v), Percent, R24SettingsHelpCopy.Personal(4)));
                    rows.Add(Amount("MUSIC", 0, 1, .1f, () => Settings.MusicVolume, v => ApplyNumeric(5, v), Percent, R24SettingsHelpCopy.Personal(5)));
                    var voice = Amount("VOICES", 0, 1, .1f, () => Settings.VoiceVolume, v => ApplyNumeric(6, v), Percent, R24SettingsHelpCopy.Personal(6));
                    if (R24SettingsHelpCopy.PersonalAvailable(6)) rows.Add(voice);
                    rows.Add(Amount("AMBIENCE", 0, 1, .1f, () => Settings.AmbienceVolume, v => ApplyNumeric(7, v), Percent, R24SettingsHelpCopy.Personal(7)));
                    rows.Add(OnOff("CHATTER", () => SpeedVoice.Enabled, b => SpeedVoice.Enabled = b,
                        "The MC, the bosses and the band talk out loud.\nOFF: you still read every line on the card."));
                    var modes = (R26VoiceChatMode[])Enum.GetValues(typeof(R26VoiceChatMode));
                    var modeLabels = new string[modes.Length];
                    for (int i = 0; i < modes.Length; i++) modeLabels[i] = R26VoiceSettings.Label(modes[i]);
                    var mic = RoomVoice;
                    if (mic != null) rows.Add(OnOff("MICROPHONE", () => mic.MicEnabled, b => { if (mic.MicEnabled != b) mic.ToggleMic(); },
                        "In a room your friends hear you.\nOFF: nobody hears you, you still hear them."));
                    rows.Add(new SetRow
                    {
                        Label = "VOICE CHAT", Values = modeLabels, Get = () => Array.IndexOf(modes, R26VoiceSettings.Mode),
                        Set = i => R26VoiceSettings.SetMode(modes[i]), Probe = () => R26VoiceSettings.Mode.ToString(),
                        Help = "Who hears you and who you hear.\nEVERYONE: the whole room. PROXIMITY: players near you."
                    });
                    rows.Add(OnOff("QUIET FOR VOICES", () => Networking.VoiceDuck.On, b => Networking.VoiceDuck.On = b,
                        "The game gets quieter by itself while a friend talks."));
                    rows.Add(Amount("VOICE RANGE", R26VoiceSettings.MinRange, R26VoiceSettings.MaxRange, 10, () => R26VoiceSettings.ProximityRange,
                        v => R26VoiceSettings.SetRange(v, true), v => Mathf.RoundToInt(v) + " M", "How far away you still hear a player\nwhen VOICE CHAT uses proximity."));
                    break;
                case 1: // MOVE
                    rows.Add(new SetRow
                    {
                        Label = "FLYING VIEW", Values = new[] { "STEADY", "FULL SEND" }, Get = () => SpeedComfort.Steady ? 0 : 1,
                        Set = i => SpeedComfort.Choose(i == 0), Probe = () => SpeedComfort.Steady ? "steady" : "full",
                        Help = "STEADY darkens the edges of your view when you fly fast.\nFULL SEND leaves the whole view open."
                    });
                    rows.Add(new SetRow
                    {
                        Label = "FORWARD", Values = new[] { "HEAD", "LEFT HAND" }, Get = () => Settings.Forward == R23Forward.Head ? 0 : 1,
                        Set = i => Publish(Settings.With(forward: i == 0 ? R23Forward.Head : R23Forward.LeftController)), Probe = () => Settings.Forward.ToString(),
                        Help = R24SettingsHelpCopy.PersonalChoice("forward")
                    });
                    rows.Add(new SetRow
                    {
                        Label = "TURNING", Values = new[] { "SNAP", "SMOOTH" }, Get = () => Settings.Turning == R23Turning.Snap ? 0 : 1,
                        Set = i => Publish(Settings.With(turning: i == 0 ? R23Turning.Snap : R23Turning.Smooth)), Probe = () => Settings.Turning.ToString(),
                        Help = R24SettingsHelpCopy.PersonalChoice("turning")
                    });
                    if (Settings.Turning == R23Turning.Snap) rows.Add(Amount("SNAP ANGLE", 15, 180, 15, () => Settings.SnapDegrees, v => ApplyNumeric(0, v), v => Mathf.RoundToInt(v) + "°", R24SettingsHelpCopy.Personal(0)));
                    else rows.Add(Amount("SMOOTH TURN", 30, 720, 30, () => Settings.SmoothDegreesPerSecond, v => ApplyNumeric(1, v), v => Mathf.RoundToInt(v) + "°/S", R24SettingsHelpCopy.Personal(1)));
                    rows.Add(Amount("FLING POWER", 0, 5, .25f, () => Settings.FlingPower, v => ApplyNumeric(8, v), Percent, R24SettingsHelpCopy.Personal(8)));
                    rows.Add(Amount("WALK SPEED", .25f, 5, .25f, () => Settings.WalkMultiplier, v => ApplyNumeric(2, v), v => v.ToString("0.00") + "X", R24SettingsHelpCopy.Personal(2)));
                    rows.Add(Amount("PIT WALK SPEED", PitWalk.Least, PitWalk.Most, .25f, () => PitWalk.Value, v => PitWalk.Value = v, v => v.ToString("0.00") + "X", "How fast you walk in THE PIT.\nSlower is easier on your stomach."));
                    rows.Add(PitHard());
                    rows.Add(new SetRow
                    {
                        Label = "SPRINT", Values = new[] { "LEFT GRIP", "STICK CLICK" }, Get = () => Settings.GripSprint && SpeedControlsConfig.JetpackTrigger != SpeedJetpackTrigger.HoldOffHandGrip ? 0 : 1, /* the jetpack on that grip: sprint sits on the stick */
                        Set = i => Publish(Settings.With(gripSprint: i == 0)), Probe = () => Settings.GripSprint.ToString(),
                        Help = "Squeeze the left grip, or click the left stick, to sprint.\nOnce more: faster still. Let the stick go to walk."
                    });
                    rows.Add(Cycle("JETPACK", () => SpeedControlsConfig.JetpackTriggerLabel(Settings.DominantHand != 0), d => SpeedControlsConfig.CycleJetpackTrigger(d), JetHelp));
                    rows.Add(new SetRow { Label = "SET HEIGHT", Help = R24SettingsHelpCopy.PersonalMenu("settings_1"), Tap = delegate { if (RecalibrationRequested != null) RecalibrationRequested(); } });
                    break;
                case 2: // AIM & GUNS
                    rows.Add(new SetRow
                    {
                        Label = "MAIN HAND", Values = new[] { "LEFT", "RIGHT" }, Get = () => Settings.DominantHand,
                        Set = i => Publish(Settings.With(dominantHand: i)), Probe = () => Settings.DominantHand.ToString(),
                        Help = R24SettingsHelpCopy.PersonalChoice("dominant_hand")
                    });
                    rows.Add(OnOff("GRIP TOGGLE", () => Settings.GripToggle, b => Publish(Settings.With(gripToggle: b)), R24SettingsHelpCopy.PersonalChoice("grip_toggle")));
                    rows.Add(OnOff("RELOAD ARROWS", () => Settings.ReloadArrows, b => Publish(Settings.With(reloadArrows: b)), R24SettingsHelpCopy.PersonalChoice("reload_arrows")));
                    rows.Add(Amount("AIM DAMPING", 0, 2, .1f, () => Settings.MotionDamping, v => ApplyNumeric(9, v), Percent, R24SettingsHelpCopy.Personal(9)));
                    rows.Add(Amount("OFFHAND AIM", 0, 1, .1f, () => Settings.OffhandInfluence, v => ApplyNumeric(10, v), Percent, R24SettingsHelpCopy.Personal(10)));
                    rows.Add(OnOff("HEALTH DROPS", () => SpeedHealthDrops.Enabled, b => SpeedHealthDrops.Enabled = b,
                        "Players and bots drop a glowing stitch roll when they die.\nTouch it to heal 50, or grab it to use later.\nIn LAN the host's setting decides."));
                    rows.Add(Amount("SOLOIST DAMPING", 0, R23UiSettings.MaxAwpMotionDamping, .25f, () => Settings.AwpMotionDamping, v => ApplyNumeric(11, v), Percent, R24SettingsHelpCopy.Personal(11)));
                    rows.Add(Amount("SOLOIST TURN", R23UiSettings.MinAwpRotationSensitivity, R23UiSettings.MaxAwpRotationSensitivity, .05f, () => Settings.AwpRotationSensitivity, v => ApplyNumeric(13, v), Percent, R24SettingsHelpCopy.Personal(13)));
                    rows.Add(Amount("SOLOIST SHIFT", R23UiSettings.MinAwpTranslationSensitivity, R23UiSettings.MaxAwpTranslationSensitivity, .05f, () => Settings.AwpTranslationSensitivity, v => ApplyNumeric(14, v), Percent, R24SettingsHelpCopy.Personal(14)));
                    rows.Add(Amount("SOLOIST ZOOM", R23UiSettings.MinAwpZoom, R23UiSettings.MaxAwpZoom, .1f, () => Settings.AwpZoom, v => ApplyNumeric(12, v), Percent, R24SettingsHelpCopy.Personal(12)));
                    break;
                case 3: // LOOK
                    rows.Add(Amount("SHADOWS", 0, R26MapVisualSettings.MaxShadowAmount, .1f, () => R26MapVisualSettings.ShadowAmount, v => R26MapVisualSettings.Set(shadows: v, deferSave: true), FormatVisualPercent, "Map shadow strength. 100% is the default; OFF removes them."));
                    rows.Add(Amount("REFLECTIONS", 0, R26MapVisualSettings.MaxReflectionAmount, .25f, () => R26MapVisualSettings.ReflectionAmount, v => R26MapVisualSettings.Set(reflections: v, deferSave: true), FormatVisualPercent, "How strongly map surfaces reflect the sky."));
                    rows.Add(Amount("SUN SPOT", 0, R26MapVisualSettings.MaxSunGlintAmount, .25f, () => R26MapVisualSettings.SunGlintAmount, v => R26MapVisualSettings.Set(sunGlint: v, deferSave: true), FormatVisualPercent, "The bright sun or moon spot on shiny surfaces."));
                    rows.Add(Amount("AMBIENT SHINE", 0, R26MapVisualSettings.MaxAmbientReflectionAmount, .1f, () => R26MapVisualSettings.AmbientReflectionAmount, v => R26MapVisualSettings.Set(ambientReflection: v, deferSave: true), FormatVisualPercent, "Soft reflections of the surroundings."));
                    rows.Add(Amount("SHINE FOCUS", 0, R26MapVisualSettings.MaxReflectionFocus, .1f, () => R26MapVisualSettings.ReflectionFocus, v => R26MapVisualSettings.Set(reflectionFocusValue: v, deferSave: true), v => Mathf.RoundToInt(v * 100f) + "%", "How sharp reflections are. Higher is tighter and glossier."));
                    rows.Add(FoveationRow());
                    rows.Add(new SetRow { Label = "RESET LOOK", Help = "Every LOOK row back to 100%, FOVEATION to AUTO.", Tap = delegate { R26MapVisualSettings.ResetDefaults(); Diagnostics.Foveation.Mode = Diagnostics.Foveation.Auto; FlushPreferences(); Build(); } });
                    break;
                case 4: // BUTTONS
                    rows.Add(Cycle("FLY TRIGGER", SpeedControlsConfig.FlightTriggerLabel, d => SpeedControlsConfig.CycleFlightTrigger(d), "Which button starts a glide in a match.\nIn a race your wings open by themselves. Hold Y to drop."));
                    rows.Add(Cycle("GLIDE ANGLE", SpeedControlsConfig.PitchSourceLabel, d => SpeedControlsConfig.CyclePitchSource(d), "What tilts your glide up and down."));
                    rows.Add(OnOff("INVERT GLIDE", () => SpeedControlsConfig.InvertPitch, b => SpeedControlsConfig.InvertPitch = b,
                        "OFF: look, tilt or push the stick up to climb.\nON: flipped, like a flight sim. Also flips the ULTRALIGHT."));
                    rows.Add(Cycle("GLIDE STEER", SpeedControlsConfig.BankSourceLabel, d => SpeedControlsConfig.CycleBankSource(d), "What banks and steers your glide."));
                    rows.Add(OnOff("AIM HOLD", () => SpeedControlsConfig.AimLockFlight, b => SpeedControlsConfig.AimLockFlight = b,
                        "While a trigger is held in a glide, looking around\nno longer turns your flight path."));
                    rows.Add(Cycle("JETPACK", () => SpeedControlsConfig.JetpackTriggerLabel(Settings.DominantHand != 0), d => SpeedControlsConfig.CycleJetpackTrigger(d), JetHelp));
                    rows.Add(Cycle("KILLSTREAK", SpeedControlsConfig.KillstreakTriggerLabel, d => SpeedControlsConfig.CycleKillstreakTrigger(d), "How you call in a killstreak.\nDefault: empty hand to your ear, squeeze grip."));
                    rows.Add(Cycle("WARP", SpeedControlsConfig.BoostChargeTriggerLabel, d => SpeedControlsConfig.CycleBoostChargeTrigger(d), "What sets off a WARP when the meter is full.\nDefault: hold both grips. A flick of the right stick works too."));
                    rows.Add(Cycle("DRONE MODE", SpeedControlsConfig.DroneFlightModeLabel, d => SpeedControlsConfig.CycleDroneFlightMode(), "FPV drone: ANGLE levels itself, ACRO does not."));
                    rows.Add(Cycle("DRONE HANDS", SpeedControlsConfig.DroneControlModeLabel, d => SpeedControlsConfig.CycleDroneControlMode(d), "FPV drone: thumbsticks, both grips tilted, or both."));
                    rows.Add(Amount("ANGLE SENS", .5f, 2, .1f, () => SpeedControlsConfig.PitchSensitivity, v => SpeedControlsConfig.PitchSensitivity = v, Percent, "How fast the glide angle follows you."));
                    rows.Add(Amount("TURN SENS", .5f, 2, .1f, () => SpeedControlsConfig.BankSensitivity, v => SpeedControlsConfig.BankSensitivity = v, Percent, "How fast the glide banks and turns."));
                    rows.Add(new SetRow { Label = "RESET BUTTONS", Help = "Every BUTTONS row back to the default preset.", Tap = delegate { SpeedControlsConfig.ApplyPreset(0); Build(); } });
                    break;
                case PlayersTab: break; // no lanes: BuildPlayers
                default: // YOU
                    rows.Add(new SetRow { Label = "NAME · " + R26PlayerName.Current.ToUpperInvariant(), Help = R24SettingsHelpCopy.PersonalChoice("player_name"), Tap = OpenNameKeyboard });
                    rows.Add(new SetRow { Label = "STATS", Help = "Your kills, matches and weapons.", Tap = OpenStats });
                    if (OpenerRequested != null && !InRoomUi) rows.Add(new SetRow { Label = "FIRST FLIGHT", Help = "The first minute of the game again: the fall, the pier, your first WARP.", Tap = delegate { wallView = WallView.Wall; OpenerRequested(); } });
                    rows.Add(new SetRow { Label = "CREDITS", Help = "Who made Warp Speed VR.", Tap = OpenCredits });
                    var loop = GetComponentInParent<R23PlayableLoop>();
                    if (loop != null && loop.CanRequestPlayerRecovery)
                    {
                        bool armed = Time.unscaledTime < respawnArmedUntil;
                        rows.Add(new SetRow
                        {
                            Label = armed ? "TAP AGAIN: RESPAWN" : "RESPAWN", Help = "Stuck? Respawn at a safe spot. Tap twice.",
                            Tap = delegate
                            {
                                if (Time.unscaledTime < respawnArmedUntil) { respawnArmedUntil = -1f; if (loop.RequestPlayerRecovery()) SetPlaying(); else Build(); }
                                else { respawnArmedUntil = Time.unscaledTime + 3f; Build(); }
                            }
                        });
                    }
                    break;
            }
            return rows;
        }

        static string Percent(float v) { return Mathf.RoundToInt(v * 100f) + "%"; }

        /// <summary>An amount in fixed steps from min to max; it stops at the ends instead of wrapping.</summary>
        static SetRow Amount(string label, float min, float max, float step, Func<float> get, Action<float> set, Func<float, string> format, string help)
        {
            int count = Mathf.Max(1, Mathf.RoundToInt((max - min) / step)) + 1;
            var values = new string[count];
            for (int i = 0; i < count; i++) values[i] = format(Mathf.Min(max, min + i * step));
            return new SetRow
            {
                Label = label, Values = values, Wrap = false, Help = help,
                Get = () => Mathf.Clamp(Mathf.RoundToInt((get() - min) / step), 0, count - 1),
                Set = i => set(Mathf.Min(max, min + i * step)),
                Probe = () => get().ToString("0.###", System.Globalization.CultureInfo.InvariantCulture),
                Restore = v => set(float.Parse(v, System.Globalization.CultureInfo.InvariantCulture))
            };
        }

        static SetRow OnOff(string label, Func<bool> get, Action<bool> set, string help)
        {
            return new SetRow { Label = label, Values = new[] { "OFF", "ON" }, Get = () => get() ? 1 : 0, Set = i => set(i == 1), Probe = () => get().ToString(), Help = help };
        }

        /// <summary>A choice that only knows "next" and "previous": the lane holds the current label three times and reports the step.</summary>
        static SetRow Cycle(string label, Func<string> current, Action<int> step, string help)
        {
            string now = current().ToUpperInvariant();
            return new SetRow { Label = label, Values = new[] { now, now, now }, Get = () => 1, Set = i => step(i < 1 ? -1 : 1), Probe = current, Help = help };
        }
    }
}
#endif
