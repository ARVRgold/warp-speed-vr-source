#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 5, mockups/05-host-match-rules.png): MATCH RULES is "the setlist", one CUT &amp; PASTE sheet on the wall.
    /// Four mode stickers across the top (the same control as the home poster's MODE sticker), six lanes for the rules people
    /// change (MAP, BOTS, ROUND, DUAL WIELD, FRIENDLY FIRE, TEAMS), six MORE RULES strips that open a sheet of lanes each, and
    /// BACK / RESET / START along the bottom. It renders from the same rule set the LAN host replicates; guests get the same
    /// sheet with every control disabled and a THE HOST PICKS stamp. The nine-tab R23 board (and its FALLKEEPER rows) is gone.
    /// </summary>
    public sealed partial class R23VrUI
    {
        // matchTab: 0 = the setlist, 1..6 = a MORE RULES strip.
        const int ItemsStrip = 3, KitStrip = 6;
        static readonly string[] RuleStripTitles = { "THE SETLIST", "COMBAT", "MOVEMENT", "ITEMS", "BUILDS & AMMO", "RESPAWN & ZONE", "STARTING KIT" };
        // Short labels for the strip chips on the setlist (each sheet keeps its full title).
        static readonly string[] RuleStripChips = { "THE SETLIST", "COMBAT", "MOVING", "ITEMS", "BUILDS", "RESPAWN", "KIT" };
        static readonly string[] RuleStripNotes = { "", "damage, teams, bots", "jet pack, grapple, speed", "what can spawn", "builds, loot, fists", "respawn, revive, zone", "what everyone starts with" };
        static readonly string[][] RuleStripKeys =
        {
            new string[0],
            new[] { "damage", "headshots", "build_damage", "teams", "rounds", "max_players" },
            new[] { "jetpack", "grapple_gun", "grapple_pull", "grapple_pull_friends", "vehicles", "tanks", "helicopters", "walk", "fling" },
            new string[0], // the item stickers
            new[] { "starting_builds", "loot", "catalog", "fists", "parry", "flashbangs", "smoke_grenades" },
            new[] { "respawn_delay", "protection", "downed_seconds", "enemy_revive", R24PlayableMatchRules.ReviveHealthKey, R24PlayableMatchRules.ReviveShieldKey,
                    "health_regen", "shield_regen", "zone_enabled", "zone_damage", "zone_speed", "zone_wait" },
            new[] { "loadout", "start_backpacks" },
        };
        static readonly string[] ModeStickerLabels = { "TEAM REVIVE", "DEATHMATCH", "FREE-FOR-ALL", "BOOTLEG", "ALL-NIGHTER" };
        static readonly string[] ModeStickerNotes = { "pick up your crew", "two crews, most kills", "everyone for themselves", "one tape: hold it and fly to score", "twelve waves, a new power after each" };
        static readonly string[] BotModeIds = { "off", "guns", "move", "zombie" };
        static readonly string[] BotModeLabels = { "OFF", "GUNNERS", "MOVE ONLY", "ZOMBIES" };
        static readonly string[] BotSkillLabels = { "OFF", "AUTO", "EASY", "MEDIUM", "HARD", "NIGHTMARE" };
        static readonly float[] BotSkillValues = { 0f, -1f, .2f, .5f, .85f, 1f };
        const float SetlistWidth = 1.98f, SetlistHeight = 1.29f, SetlistPad = .04f; // 52 x 36 degrees at the board (DESIGN §5 aims for 60 x 35)
        // Targets are sized for the far corners (2.4-2.5 m, not the 2.25 m board centre): lanes and chips 3.3 deg, the bottom row 3.6, tear tabs 4.5.
        const float TargetDeg = 3.3f, BottomDeg = 3.6f, TearDeg = 4.5f, SmallText = 1.2f;
        int itemsPage;
        /// <summary>The zine wall page now showing (home wall, setlist, rules strip or room flyer): captures and tests.</summary>
        public Transform ZineWallRoot { get { return zineWall; } }
        TextMeshPro setlistStatus;

        /// <summary>The sheet hangs centred 4.5 degrees below the eye (or drop) at the board distance, scaled with that distance (no off-axis columns here).</summary>
        Transform HangSetlist(string name, float drop = 4.5f)
        {
            zineWall = Child(panel, name);
            float scale = 1f, lift = 0f;
            if (view != null && panel != null)
            {
                var eye = panel.InverseTransformPoint(view.transform.position);
                float distance = Mathf.Max(.5f, -eye.z);
                scale = Mathf.Clamp(distance / ZineTheme.WallDistance, 1f, 1.5f);
                lift = Mathf.Clamp(eye.y - Mathf.Tan(drop * Mathf.Deg2Rad) * distance, -.3f, 1.1f); // lowest target stays above -22 degrees
            }
            zineWall.localPosition = new Vector3(0, lift, -.01f);
            zineWall.localScale = Vector3.one * scale;
            return zineWall;
        }

        void BuildMatchRules()
        {
            title.text = "";
            matchStatusText = null; matchStartButton = null; setlistStatus = null;
            matchTab = Mathf.Clamp(matchTab, 0, RuleStripTitles.Length - 1);
            HangSetlist(matchTab == 0 ? "V020 setlist" : "V020 rules strip " + RuleStripTitles[matchTab]);
            var size = new Vector2(SetlistWidth, SetlistHeight);
            var sheet = Poster(matchTab == 0 ? "Setlist sheet" : "Rules strip sheet", new Vector3(0, SetlistHeight * .5f, 0), size, ZineTheme.PaperShown, 81 + matchTab);
            if (matchTab == 0) BuildSetlistSheet(sheet, size); else BuildRuleStripSheet(sheet, size, matchTab);
            LayerHomeWall();
        }

        // ---------------------------------------------------------------- the setlist

        void BuildSetlistSheet(Transform sheet, Vector2 size)
        {
            var rules = DisplayMatchRules;
            float pad = SetlistPad, inner = size.x - pad * 2f, y = pad;
            PosterText(sheet, size, "THE SETLIST", ZineFont.Anton, 2.2f, ZineTheme.Toner, pad, y, .62f);
            PosterFit(sheet, size, new[] { InRoomUi ? "WHAT THE NEXT MATCH WILL BE · EVERYONE IN THE ROOM SEES THIS" : "WHAT THE NEXT MATCH WILL BE", "THE NEXT MATCH" },
                ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad + .66f, y + W(.4f), inner - .66f);
            if (RoomGuest)
            {
            }
            y += Adv(2.2f) + W(.4f);

            // Mode stickers: the home MODE sticker and this row are one control (WithGameMode keeps every other rule).
            float gap = .02f, stickerW = (inner - gap * (MatchPresetIds.Length - 1)) / MatchPresetIds.Length, stickerH = W(TargetDeg);
            bool modeLocks = false;
            for (int i = 0; i < MatchPresetIds.Length; i++)
            {
                string id = MatchPresetIds[i];
                bool on = rules.PresetId == id;
                var sticker = Track(ZineSticker.Create(sheet, ModeStickerLabels[i], new Vector2(stickerW, stickerH), ZineZone.Wall, on ? ZineTheme.Gold : ZineTheme.PaperDarkShown, "ON", 90 + i));
                FitCaption(sticker, 1.45f, 1.3f);
                sticker.SetChosen(on);
                sticker.Activated += delegate { ChooseModeSticker(id); };
                if (LanMapHostOnly || MatchRulesLocked) sticker.SetInteractable(false, LanMapHostOnly ? "The host picks the mode" : "A match is running");
                else if (Progression.ProgressionRuntime.LockStamp("mode:" + id) != null)
                {
                    // 0.3.0: a mode progression has not opened: not pickable, and when it opens is written under it in red.
                    sticker.SetInteractable(false, Progression.ProgressionRuntime.LockReason("mode:" + id));
                    PosterFit(sheet, size, new[] { "OPENS AT " + Progression.ProgressionRuntime.LockStamp("mode:" + id), Progression.ProgressionRuntime.LockStamp("mode:" + id) },
                        ZineFont.BarlowBold, 1.0f, ZineTheme.StampRed, pad + i * (stickerW + gap), y + stickerH + W(.3f), stickerW, TextAlignmentOptions.Top);
                    modeLocks = true;
                }
                Place(sticker, size, pad + i * (stickerW + gap), y, sticker.Size);
                sticker.transform.localRotation = Quaternion.Euler(0, 0, (i % 2 == 0 ? 1.2f : -1.4f));
            }
            y += stickerH + W(.6f) + (modeLocks ? Adv(1.0f) : 0f);

            // Six lanes on the left, MORE RULES strips on the right.
            float laneW = 1.06f, laneH = W(TargetDeg), laneStep = laneH + W(ZineTheme.TargetGap), top = y;
            var map = mapSelection.Selected;
            var mapLane = MapLane(sheet, size, pad, y, laneW - .30f, laneH);
            var all = Track(ZineChip.Create(sheet, "ALL MAPS", new Vector2(.28f, laneH), ZineZone.Wall, 101));
            FitCaption(all, ZineTheme.MenuText, 1.15f);
            all.Activated += OpenMaps;
            if (LanMapHostOnly || MatchRulesLocked || mapLane == null) all.SetInteractable(false, LanMapHostOnly ? "The host picks the map" : "A match is running");
            Place(all, size, pad + laneW - .28f, y, all.Size);
            y += laneStep;
            BotsLane(sheet, size, pad, y, laneW, laneH); y += laneStep;
            RoundLane(sheet, size, rules, pad, y, laneW, laneH); y += laneStep;
            // 0.2.0 b3 item 9: the DUAL WIELD lane is gone (general dual wielding removed; uzis/matadors are their own guns).
            if (rules.Bootleg) CrewsLane(sheet, size, rules, pad, y, laneW, laneH); else RuleLane(sheet, size, "friendly_fire", "FRIENDLY FIRE", pad, y, laneW, laneH, 105); y += laneStep;
            TeamsRow(sheet, size, rules, pad, y, laneW, laneH); y += laneStep;

            float rightX = pad + laneW + .05f, rightW = size.x - pad - rightX, ry = top - W(.1f);
            string moreRulesLock = Progression.ProgressionRuntime.LockStamp("feature:more_rules");
            PosterText(sheet, size, moreRulesLock == null ? "MORE RULES" : "MORE RULES · OPENS AT " + moreRulesLock, ZineFont.BarlowBold, 1.1f, moreRulesLock == null ? ZineTheme.Toner : ZineTheme.StampRed, rightX, ry, rightW); ry += Adv(1.1f);
            // Six strips in two columns of three; the status (what START will do) sits under them.
            float stripH = W(TargetDeg), stripStep = stripH + W(ZineTheme.TargetGap), stripGap = .014f, stripW = (rightW - stripGap * 2f) / 3f;
            // While they are locked the line above says so; six crossed-out chips would only be noise.
            for (int s = 1; s < RuleStripTitles.Length && moreRulesLock == null; s++)
            {
                int strip = s;
                var chip = Track(ZineChip.Create(sheet, RuleStripChips[s], new Vector2(stripW, stripH), ZineZone.Wall, 110 + s));
                FitCaption(chip, ZineTheme.MenuText, 1.15f);
                chip.Activated += delegate { matchTab = strip; itemsPage = 0; Build(); };
                Place(chip, size, rightX + ((s - 1) % 3) * (stripW + stripGap), ry + ((s - 1) / 3) * stripStep, chip.Size);
                int changed = ChangedRules(strip, rules);
                if (changed > 0)
                {
                    // Changed rules get a pink dot (mockup 05).
                    var dot = TornMesh.Attach(chip.transform, "Changed dot", TornMesh.Get(new Vector2(W(1.0f), W(1.0f)), 0, ZineEdge.Clean, ZineTheme.Pink), ZineMaterials.World, -.0012f, 4);
                    dot.transform.localPosition = new Vector3(stripW * .5f - W(1.0f), stripH * .5f - W(.2f), -.0012f); // on the top edge, clear of the label
                    dot.transform.localRotation = Quaternion.Euler(0, 0, 45f);
                }
            }

            ry += moreRulesLock == null ? 2 * stripStep + W(.3f) : W(.5f);
            LoudRow(sheet, size, rules, rightX, ref ry, rightW, stripW, stripH, stripGap, stripStep);
            setlistStatus = PosterText(sheet, size, SetlistStatusLine(), ZineFont.Barlow, 1.2f, ZineTheme.Toner, rightX, ry, rightW, TextAlignmentOptions.TopLeft, true, W(StatusDeg));
            if (RoomGuest)
            {
                // Guests see the same sheet, stamped: the host picks.
                var stamp = ZineStamp.Create(sheet, "THE HOST PICKS", ZineZone.Wall, 1.5f, 87, ZineTheme.Pink);
                stamp.transform.localPosition = new Vector3(-size.x * .5f + rightX + rightW * .5f, size.y * .5f - ry - W(StatusDeg) - W(.2f), -.006f);
                stamp.transform.localRotation = Quaternion.Euler(0, 0, 4f);
            }

            // BACK bottom left, RESET beside it, START (or the running match's actions) bottom right.
            float chipH = W(BottomDeg), tabH = W(TearDeg), bottom = size.y - pad;
            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(.30f, chipH), ZineZone.Wall, 120));
            back.Activated += delegate { SetPage(returnPage); };
            Place(back, size, pad, bottom - chipH, back.Size);
            var preset = R27MapHostPreset.Find(SelectedMapId);
            if (preset != null && !LanMapHostOnly && !pauseRoundActive)
            {
                var reset = Track(ZineChip.Create(sheet, "RESET TO MAP DEFAULTS", new Vector2(.78f, chipH), ZineZone.Wall, 121));
                FitCaption(reset, ZineTheme.MenuText, 1.15f);
                reset.Activated += delegate { ResetMapHostPreset(); };
                if (MatchRulesLocked) reset.SetInteractable(false, "A match is running");
                Place(reset, size, pad + .33f, bottom - chipH, reset.Size);
            }
            float tabW = .62f;
            if (RoomGuest)
            {
                var wait = Track(ZineTearTab.Create(sheet, "WAITING FOR HOST", new Vector2(tabW, tabH), ZineZone.Wall, false, 122));
                FitCaption(wait, 2.0f, 1.2f);
                wait.SetInteractable(false, pauseRoundActive ? "The host controls the match" : "The host starts the match");
                Place(wait, size, size.x - pad - tabW, bottom - tabH, wait.Size);
            }
            else if (pauseRoundActive)
            {
                // RESET hides while a match runs (rules are locked); RESTART takes its place.
                var restart = Track(ZineChip.Create(sheet, RestartMatchLabel, new Vector2(.78f, chipH), ZineZone.Wall, 123));
                FitCaption(restart, ZineTheme.MenuText, 1.15f);
                restart.Activated += RequestRestartMatch;
                if (!MayControlMatch) restart.SetInteractable(false, "Wait for the room");
                Place(restart, size, pad + .33f, bottom - chipH, restart.Size);
                var end = Track(ZineTearTab.Create(sheet, EndMatchLabel, new Vector2(tabW, tabH), ZineZone.Wall, true, 124));
                end.Activated += RequestEndMatch;
                if (!MayControlMatch) end.SetInteractable(false, "Wait for the room");
                Place(end, size, size.x - pad - tabW, bottom - tabH, end.Size);
            }
            else
            {
                var start = Track(ZineTearTab.Create(sheet, InRoomUi ? StartActionLabel : "START", new Vector2(tabW, tabH), ZineZone.Wall, false, 125));
                start.Activated += delegate { RequestMatchStart(); };
                if (!(MayControlMatch && CanStartSelectedMatch)) start.SetInteractable(false, SelectedMapId == null ? "Pick a map first" : "Wait for the room");
                Place(start, size, size.x - pad - tabW, bottom - tabH, start.Size);
            }
            if (roomNotice.Length > 0)
                PosterFit(sheet, size, new[] { roomNotice }, ZineFont.BarlowSemiBold, SmallText, ZineTheme.StampRed, pad + .98f, bottom - chipH - Adv(SmallText), size.x - pad * 2f - .98f - tabW);
        }

        const float StatusDeg = 4.4f;

        /// <summary>LOUD RULES: six stickers, one tap each. A second one joins the first once DOUBLE BILL is open.</summary>
        void LoudRow(Transform sheet, Vector2 size, R24PlayableMatchRules rules, float x, ref float y, float w, float stickerW, float stickerH, float gap, float step)
        {
            PosterText(sheet, size, "LOUD RULES", ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, x, y, w); y += Adv(1.1f);
            var all = Speed.LoudRules.All; bool two = Progression.ProgressionRuntime.IsUnlocked(Speed.LoudRules.DoubleBill);
            int shown = 0, locked = 0; string next = null, when = null;
            for (int i = 0; i < all.Length; i++)
            {
                var loud = all[i]; string id = Speed.LoudRules.UnlockPrefix + loud.Id, stamp = Progression.ProgressionRuntime.LockStamp(id); bool on = (rules.Loud & loud.Kind) != 0;
                // One line for what comes next; only rules you have get a sticker.
                if (stamp != null && !on) { locked++; if (next == null) { next = loud.Name; when = stamp; } continue; }
                var sticker = Track(ZineSticker.Create(sheet, loud.Name == "KATANAS ONLY" ? "KATANAS" : loud.Name == "LOW GRAVITY" ? "LOW-G" : loud.Name, new Vector2(stickerW, stickerH), ZineZone.Wall, on ? ZineTheme.Pink : ZineTheme.PaperDarkShown, "LOUD", 140 + i)); sticker.name = "Sticker " + loud.Name; // a third of the column: short names stay readable
                FitCaption(sticker, 1.3f, 1.0f); sticker.SetChosen(on);
                sticker.Activated += delegate
                {
                    Progression.ProgressionRuntime.MarkSeen(id);
                    if (!PublishHostRules(DisplayMatchRules.With("loud", Speed.LoudRules.Format(Speed.LoudRules.Toggle(DisplayMatchRules.Loud, loud.Kind, two))))) Build();
                };
                if (LanMapHostOnly || MatchRulesLocked) sticker.SetInteractable(false, LanMapHostOnly ? "The host sets the rules" : "A match is running");
                else if (stamp != null) sticker.SetInteractable(false, Progression.ProgressionRuntime.LockReason(id));
                Place(sticker, size, x + (shown % 3) * (stickerW + gap), y + (shown / 3) * step, sticker.Size);
                sticker.transform.localRotation = Quaternion.Euler(0, 0, shown % 2 == 0 ? -.8f : .9f); shown++;
            }
            y += (shown + 2) / 3 * step;
            if (next != null) { PosterFit(sheet, size, new[] { next + " OPENS AT " + when + (locked > 1 ? ", " + (locked - 1) + " MORE AFTER THAT" : ""), next + " OPENS AT " + when + (locked > 1 ? ", " + (locked - 1) + " MORE" : ""), next + " OPENS AT " + when }, ZineFont.BarlowBold, 1.0f, ZineTheme.StampRed, x, y, w); y += Adv(1.0f); }
            y += W(.5f);
        }

        string SetlistStatusLine()
        {
            int mode = Array.IndexOf(MatchPresetIds, DisplayMatchRules.PresetId);
            // Plain sentences: what the mode is, whether a match is running, and the session's own line (if any).
            var parts = new List<string>();
            if (mode >= 0 && !pauseRoundActive) parts.Add(char.ToUpperInvariant(ModeStickerNotes[mode][0]) + ModeStickerNotes[mode].Substring(1) + "."); // the mode itself is the yellow sticker
            foreach (var loud in Speed.LoudRules.All) if ((DisplayMatchRules.Loud & loud.Kind) != 0) parts.Add(loud.Name + ": " + loud.Line.ToLowerInvariant() + ".");
            if (pauseRoundActive) parts.Add("Match running: rules locked till it ends.");
            string detail = InRoomUi ? Networking.R26RoomStatus.MatchDetail(localMatchStatus) : localMatchStatus;
            if (!string.IsNullOrEmpty(detail)) parts.Add(Clean(detail, 70));
            return string.Join(" ", parts.ToArray());
        }

        void ChooseModeSticker(string presetId)
        {
            if (LanMapHostOnly || MatchRulesLocked || DisplayMatchRules.PresetId == presetId || !Progression.ProgressionRuntime.IsUnlocked("mode:" + presetId)) { Build(); return; }
            Progression.ProgressionRuntime.MarkSeen("mode:" + presetId);
            var rules = DisplayMatchRules.WithGameMode(presetId);
            rules = R27MapHostPreset.Find(MatchMapId())?.ModeMovementRules(rules) ?? rules;
            if (!PublishHostRules(rules)) Build();
        }

        /// <summary>How many rules on a strip differ from the mode's own defaults on this map (the pink dot).</summary>
        int ChangedRules(int strip, R24PlayableMatchRules rules)
        {
            var baseline = R24PlayableMatchRules.ForPreset(rules.PresetId, MatchMapId());
            var preset = R27MapHostPreset.Find(MatchMapId());
            if (preset != null) baseline = preset.KeepWeaponRules(baseline);
            int changed = 0;
            if (strip == ItemsStrip) { foreach (var id in R24PlayableMatchRules.HostItemIds) if (rules.ItemEnabled(id) != baseline.ItemEnabled(id)) changed++; return changed; }
            foreach (var key in RuleStripKeys[strip])
            {
                if (!availableMatchRules.Contains(key)) continue;
                try { if (rules.Pretty(key) != baseline.Pretty(key)) changed++; } catch (ArgumentException) { }
            }
            if (strip == KitStrip && rules.Pretty("start_items") != baseline.Pretty("start_items")) changed++;
            return changed;
        }

        // ---------------------------------------------------------------- lanes

        string RuleLockReason(string key)
        {
            if (LanMapHostOnly) return "The host sets the rules";
            if (MatchRulesLocked) return "Locked: the match keeps the rules it began with";
            if (!availableMatchRules.Contains(key)) return "Not in this build";
            if (key == "time_limit" && !DisplayMatchRules.HasTimeCap) return "This mode has no time cap";
            if (key == "rounds" && DisplayMatchRules.Mode == "waves") return "A night has no rounds";
            if (key == "teams" && DisplayMatchRules.Teams == 0) return "Free-for-all has no teams";
            return "Not in this mode";
        }

        static readonly HashSet<string> Multipliers = new HashSet<string>(StringComparer.Ordinal) { "damage", "npc_damage", "build_damage", "headshots", "walk", "run", "flight", "fling", "stamina" };

        /// <summary>The values a ◂ value ▸ lane steps through for a rule: on/off, a choice list, or a range on a sensible step.</summary>
        static void RuleLaneValues(string key, R24PlayableMatchRules rules, out object[] raw, out string[] shown, out int index)
        {
            object current = rules.ReadSourceValue(key);
            var values = new List<object>();
            float min, max;
            if (current is bool) { values.Add(false); values.Add(true); }
            else if (R24PlayableMatchRules.Choices(key).Length > 0) foreach (var c in R24PlayableMatchRules.Choices(key)) values.Add(c);
            else if (R24PlayableMatchRules.TryGetRange(key, out min, out max))
            {
                bool integer = current is int;
                float step = key == "time_limit" ? 60f : key == "health_regen" || key == "shield_regen" ? .5f : Multipliers.Contains(key) ? .25f : integer ? 1f : .5f;
                float[] nice = { .5f, 1f, 2f, 5f, 10f, 15f, 30f, 60f, 120f };
                for (int n = 0; (max - min) / step > 40f && n < nice.Length; n++) if (nice[n] > step) step = nice[n];
                for (float v = min; v <= max + step * .01f; v += step) values.Add(integer ? (object)Mathf.RoundToInt(v) : (object)(float)Math.Round(v, 3));
            }
            if (values.Count == 0) values.Add(current);
            raw = values.ToArray();
            shown = new string[raw.Length];
            index = 0; double best = double.MaxValue;
            for (int i = 0; i < raw.Length; i++)
            {
                try { shown[i] = rules.With(key, raw[i]).Pretty(key); } catch (ArgumentException) { shown[i] = Convert.ToString(raw[i], CultureInfo.InvariantCulture).ToUpperInvariant(); }
                double d;
                if (current is bool || current is string) d = Equals(raw[i], current) ? 0 : 1;
                else d = Math.Abs(Convert.ToDouble(raw[i], CultureInfo.InvariantCulture) - Convert.ToDouble(current, CultureInfo.InvariantCulture));
                if (d < best) { best = d; index = i; }
            }
        }

        static string RuleCaption(string key)
        {
            switch (key)
            {
                case R24PlayableMatchRules.ReviveHealthKey: return "REVIVE HEALTH";
                case R24PlayableMatchRules.ReviveShieldKey: return "REVIVE SHIELD";
                case "health_regen": return "HEALTH REGEN";
                case "shield_regen": return "SHIELD REGEN";
                case "start_backpacks": return "EXTRA SLOTS";
                case "grapple_pull_friends": return "PULL TEAMMATES";
                case "grapple_pull": return "GRAPPLE PULL";
                case "loadout": return "START KIT";
                case "jetpack": return "JET PACK";
                case "grapple_gun": return "GRAPPLE GUN";
                case "smoke_grenades": return "SMOKE GRENADES";
                case "catalog": return "CATALOG";
                case "time_limit": return "ROUND";
                case "build_damage": return "BUILD DAMAGE";
                case "max_players": return "MAX PLAYERS";
                case "enemy_revive": return "ENEMY REVIVE";
                case "respawn_delay": return "RESPAWN WAIT";
                case "protection": return "SPAWN SHIELD";
                case "downed_seconds": return "REVIVE TIME";
                case "starting_builds": return "START BUILDS";
                case "zone_enabled": return "ZONE";
                case "zone_damage": return "ZONE DAMAGE";
                case "zone_speed": return "ZONE SPEED";
                case "zone_wait": return "ZONE WAIT";
                case "friendly_fire": return "FRIENDLY FIRE";
                case "walk": return "MOVE SPEED";
                default: return key.Replace('_', ' ').ToUpperInvariant();
            }
        }

        ZineLane RuleLane(Transform sheet, Vector2 size, string key, string caption, float x, float y, float w, float h, int seed)
        {
            object[] raw; string[] shown; int index;
            RuleLaneValues(key, DisplayMatchRules, out raw, out shown, out index);
            var lane = Track(ZineLane.Create(sheet, caption, new Vector2(w, h), ZineZone.Wall, shown, index, seed, .44f));
            FitCaption(lane, ZineTheme.MenuText, 1.15f); FitValue(lane);
            Place(lane, size, x, y, lane.Size);
            if (!IsMatchRuleAvailable(key)) lane.SetInteractable(false, RuleLockReason(key));
            lane.Changed += delegate (int i) { SetMatchRule(key, raw[i]); Build(); };
            return lane;
        }

        ZineLane MapLane(Transform sheet, Vector2 size, float x, float y, float w, float h)
        {
            if (mapSelection.Count == 0) { PosterText(sheet, size, "MAP: none installed", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y + W(1f), w); return null; }
            var ids = new string[mapSelection.Count]; var labels = new string[mapSelection.Count]; int index = 0;
            for (int i = 0; i < ids.Length; i++)
            {
                ids[i] = mapSelection.Option(i).Id; labels[i] = Clean(mapSelection.Option(i).Label, 24).ToUpperInvariant();
                if (ids[i] == SelectedMapId) index = i;
            }
            var lane = Track(ZineLane.Create(sheet, "MAP", new Vector2(w, h), ZineZone.Wall, labels, index, 100, .2f));
            FitValue(lane);
            Place(lane, size, x, y, lane.Size);
            if (LanMapHostOnly || MatchRulesLocked) lane.SetInteractable(false, LanMapHostOnly ? "The host picks the map" : "A match is running");
            lane.Changed += delegate (int i) { SetlistMap(ids[i]); };
            return lane;
        }

        /// <summary>The MAP lane picks what START will load: offline it does not load the map now; a room host's pick goes to the room as from map select.</summary>
        void SetlistMap(string id)
        {
            if (LanMapHostOnly || MatchRulesLocked || !mapSelection.Select(id)) { Build(); return; }
            ApplyMapHostPreset(id);
            if (lanState != Networking.R24LanLobbyState.Offline) { if (MapSelected != null) MapSelected(SelectedMapId, false); }
            else { R23UiPreferences.SaveMap(id); if (MapChoiceChanged != null) MapChoiceChanged(SelectedMapId); }
            Build();
        }

        bool BotsEditable(out string reason)
        {
            var bots = R26BotRuntime.Active;
            reason = bots == null ? "Bots are not running" : bots.DebugOverride ? "The bot launch override is on"
                : !(lanState == Networking.R24LanLobbyState.Offline || lanState == Networking.R24LanLobbyState.Hosting) ? "The host sets the bots"
                : MatchRulesLocked ? "A match is running" : null;
            return reason == null;
        }

        static void SetBotMode(R26BotRuntime bots, string mode)
        {
            for (int guard = 0; guard < BotModeIds.Length && bots.SelectedMode != mode; guard++) bots.CycleMode();
        }

        int BotSkillIndex()
        {
            if (SpeedBotSkill.Auto) return 1;
            int index = 2; float best = float.MaxValue;
            for (int i = 2; i < BotSkillValues.Length; i++) if (Mathf.Abs(BotSkillValues[i] - Settings.BotDifficulty) < best) { best = Mathf.Abs(BotSkillValues[i] - Settings.BotDifficulty); index = i; }
            return index;
        }

        void BotsLane(Transform sheet, Vector2 size, float x, float y, float w, float h)
        {
            var bots = R26BotRuntime.Active;
            int index = bots != null && bots.SelectedMode != "off" ? BotSkillIndex() : 0;
            // NIGHTMARE opens at level 20; until then the lane ends at HARD.
            string[] skills = BotSkillLabels; if (!Progression.ProgressionRuntime.IsUnlocked("feature:nightmare")) { skills = new string[BotSkillLabels.Length - 1]; Array.Copy(BotSkillLabels, skills, skills.Length); index = Mathf.Min(index, skills.Length - 1); }
            var lane = Track(ZineLane.Create(sheet, "BOTS", new Vector2(w, h), ZineZone.Wall, skills, index, 102, .44f));
            Place(lane, size, x, y, lane.Size);
            string reason;
            if (DisplayMatchRules.Mode == "waves") lane.SetInteractable(false, "The night brings its own crowd");
            else if (!BotsEditable(out reason)) lane.SetInteractable(false, reason);
            lane.Changed += delegate (int i)
            {
                var b = R26BotRuntime.Active; if (b == null) return;
                if (i == 0) SetBotMode(b, "off");
                else { if (b.SelectedMode == "off") SetBotMode(b, "guns"); SpeedBotSkill.Auto = BotSkillValues[i] < 0f; if (BotSkillValues[i] >= 0f) SetBotDifficulty(BotSkillValues[i]); FlushPreferences(); }
                Build();
            };
        }

        void RoundLane(Transform sheet, Vector2 size, R24PlayableMatchRules rules, float x, float y, float w, float h)
        {
            if (rules.Mode == "revive") { RuleLane(sheet, size, "downed_seconds", "REVIVE TIME", x, y, w, h, 103); return; }
            if (rules.Mode == "waves")
            {
                // How hard the night is: one more open for every one you got through (0.3.0).
                int open = Speed.AllNighter.SpeedNight.VolumeOpen; var volumes = new string[open]; for (int i = 0; i < open; i++) volumes[i] = i == 10 ? "11" : (i + 1).ToString();
                var lane = Track(ZineLane.Create(sheet, "VOLUME", new Vector2(w, h), ZineZone.Wall, volumes, Mathf.Clamp(Speed.AllNighter.SpeedNight.VolumeChosen - 1, 0, open - 1), 103, .44f));
                lane.Wrap = false; Place(lane, size, x, y, lane.Size);
                if (LanMapHostOnly) lane.SetInteractable(false, "The host sets the volume");
                else if (MatchRulesLocked) lane.SetInteractable(false, "A match is running");
                else if (open == 1) lane.SetInteractable(false, "Get through a night and you can turn it up");
                lane.Changed += delegate (int i) { Speed.AllNighter.SpeedNight.VolumeChosen = i + 1; Build(); };
                return;
            }
            RuleLane(sheet, size, "time_limit", "ROUND", x, y, w, h, 103);
        }

        /// <summary>BOOTLEG: two crews, or everybody after everybody.</summary>
        void CrewsLane(Transform sheet, Vector2 size, R24PlayableMatchRules rules, float x, float y, float w, float h)
        {
            var lane = Track(ZineLane.Create(sheet, "SIDES", new Vector2(w, h), ZineZone.Wall, new[] { "TWO CREWS", "EVERYONE ALONE" }, rules.Teams == 0 ? 1 : 0, 105, .44f)); Place(lane, size, x, y, lane.Size);
            if (LanMapHostOnly || MatchRulesLocked) lane.SetInteractable(false, LanMapHostOnly ? "The host picks the rules" : "A match is running");
            lane.Changed += delegate (int i) { if (!PublishHostRules(DisplayMatchRules.WithCrews(i == 0))) Build(); };
        }

        static string[] CountLabels(string prefix, int max, string unit)
        {
            var labels = new string[max + 1];
            for (int i = 0; i <= max; i++) labels[i] = prefix + i + (i == 1 ? " BOT" : " " + unit);
            return labels;
        }

        void TeamsRow(Transform sheet, Vector2 size, R24PlayableMatchRules rules, float x, float y, float w, float h)
        {
            var bots = R26BotRuntime.Active; string reason;
            bool editable = BotsEditable(out reason) && bots != null && bots.SelectedMode != "off";
            if (bots != null && bots.SelectedMode == "off" && reason == null) reason = "Turn BOTS on first";
            if (rules.Mode == "waves")
            {
                var step = Speed.AllNighter.NightVolume.Step(LanMapHostOnly ? 1 : Speed.AllNighter.SpeedNight.VolumeChosen);
                PosterFit(sheet, size, new[] { step.Name + ": " + step.Rule.ToLowerInvariant() + ", on top of the rest", step.Name + ": " + step.Rule.ToLowerInvariant(), step.Name },
                    ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y + h * .5f - W(.8f), w);
                return;
            }
            if (rules.Teams == 0)
            {
                int count = bots == null ? 0 : bots.SelectedCount;
                var lane = Track(ZineLane.Create(sheet, "BOTS IN MATCH", new Vector2(w, h), ZineZone.Wall, CountLabels("", R26BotRuntime.MaximumBots, "BOTS"), count, 106, .44f));
                Place(lane, size, x, y, lane.Size);
                if (!editable) lane.SetInteractable(false, reason ?? "Bots are off");
                lane.Changed += delegate (int i)
                {
                    var b = R26BotRuntime.Active; if (b == null) return;
                    if (i == 0) SetBotMode(b, "off");
                    else for (int guard = 0; guard < R26BotRuntime.MaximumBots && b.SelectedCount != i; guard++) b.CycleCount();
                    Build();
                };
                return;
            }
            if (rules.Teams > 2)
            {
                int total = bots == null ? 0 : bots.TeamTotal(rules.Teams);
                PosterFit(sheet, size, new[] { "TEAMS: " + rules.Teams + " crews · " + total + " bots · set each crew under COMBAT", rules.Teams + " crews · " + total + " bots · see COMBAT" },
                    ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, y + h * .5f - W(.8f), w);
                return;
            }
            float half = (w - .02f) * .5f;
            for (int team = 0; team < 2; team++)
            {
                int t = team;
                int count = bots == null ? 0 : bots.EffectiveTeamCount(team, 2);
                // Caption names the crew; the value is its bot count ("+2" on your own crew: you plus two bots).
                string caption = InRoomUi ? "TEAM " + (team + 1) + " BOTS" : team == 0 ? "YOUR CREW" : "RIVAL BOTS";
                var counts = new string[R26BotRuntime.MaximumBots + 1];
                for (int c = 0; c < counts.Length; c++) counts[c] = (team == 0 && !InRoomUi ? "+" : "") + c;
                var lane = Track(ZineLane.Create(sheet, caption, new Vector2(half, h), ZineZone.Wall, counts, count, 107 + team, .57f));
                FitCaption(lane, ZineTheme.MenuText, 1.15f);
                Place(lane, size, x + team * (half + .02f), y, lane.Size);
                if (!editable) lane.SetInteractable(false, reason ?? "Bots are off");
                lane.Changed += delegate (int i) { var b = R26BotRuntime.Active; if (b != null) b.SetTeamCount(t, i, 2); Build(); };
            }
        }

        /// <summary>Shrinks a control's caption (down to <paramref name="min"/> degrees) until it fits without an ellipsis.</summary>
        static void FitCaption(ZineControl control, float start, float min) { FitChild(control, "Caption", start, min); }

        /// <summary>Lane values (map names, long rule values) step down to fit rather than end in an ellipsis.</summary>
        static void FitValue(ZineLane lane) { FitChild(lane, "Value", 1.6f, 1.15f); }

        static void FitChild(ZineControl control, string child, float start, float min)
        {
            var caption = FindDeep(control.transform, child);
            var text = caption != null ? caption.GetComponent<TextMeshPro>() : null;
            if (text == null) return;
            float width = text.rectTransform.sizeDelta.x;
            for (float cap = start; cap >= min - .001f; cap -= .1f)
            {
                ZineText.SetCap(text, cap, ZineTheme.WallDistance);
                float line = text.fontSize * .1f * text.font.faceInfo.lineHeight / Mathf.Max(1f, text.font.faceInfo.pointSize) * 1.05f; // a box shorter than its line hides the line
                if (text.textWrappingMode == TextWrappingModes.NoWrap && text.rectTransform.sizeDelta.y < line) text.rectTransform.sizeDelta = new Vector2(width, line);
                text.ForceMeshUpdate();
                if (text.GetPreferredValues(text.text).x <= width) return;
            }
        }

        // ---------------------------------------------------------------- MORE RULES sheets

        void BuildRuleStripSheet(Transform sheet, Vector2 size, int strip)
        {
            float pad = SetlistPad, inner = size.x - pad * 2f, y = pad;
            PosterText(sheet, size, RuleStripTitles[strip], ZineFont.Anton, 2.2f, ZineTheme.Toner, pad, y, .9f);
            PosterFit(sheet, size, new[] { "MORE RULES · " + RuleStripNotes[strip].ToUpperInvariant() + (RoomGuest ? " · THE HOST PICKS" : "") }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad + .94f, y + W(.4f), inner - .94f);
            y += Adv(2.2f) + W(.4f);
            float colW = (inner - .04f) * .5f, laneH = W(TargetDeg), step = laneH + W(ZineTheme.TargetGap);
            int slot = 0;
            Action<Func<float, float, ZineControl>> add = delegate (Func<float, float, ZineControl> make)
            {
                int col = slot / 7, row = slot % 7; slot++;
                make(pad + col * (colW + .04f), y + row * step);
            };
            if (strip == ItemsStrip) BuildItemStickers(sheet, size, y);
            else
            {
                foreach (var key in RuleStripKeys[strip])
                {
                    if (!availableMatchRules.Contains(key)) continue; // rules without a working owner are not shown at all
                    string k = key;
                    add(delegate (float lx, float ly) { return RuleLane(sheet, size, k, RuleCaption(k), lx, ly, colW, laneH, 140 + slot); });
                }
                if (strip == 1) BotStripControls(sheet, size, add, colW, laneH);
                if (strip == KitStrip) KitSlotLanes(sheet, size, add, colW, laneH);
            }
            float chipH = W(BottomDeg), bottom = size.y - pad;
            var back = Track(ZineChip.Create(sheet, "BACK TO SETLIST", new Vector2(.50f, chipH), ZineZone.Wall, 130));
            FitCaption(back, ZineTheme.MenuText, 1.15f);
            back.Activated += delegate { matchTab = 0; Build(); };
            Place(back, size, pad, bottom - chipH, back.Size);
        }

        void BotStripControls(Transform sheet, Vector2 size, Action<Func<float, float, ZineControl>> add, float w, float h)
        {
            var bots = R26BotRuntime.Active; string reason;
            if (bots == null) return;
            bool editable = BotsEditable(out reason);
            int mode = Mathf.Max(0, Array.IndexOf(BotModeIds, bots.SelectedMode));
            add(delegate (float x, float y)
            {
                var lane = Track(ZineLane.Create(sheet, "BOT TYPE", new Vector2(w, h), ZineZone.Wall, BotModeLabels, mode, 160, .44f));
                Place(lane, size, x, y, lane.Size);
                if (!editable) lane.SetInteractable(false, reason);
                lane.Changed += delegate (int i) { var b = R26BotRuntime.Active; if (b != null) SetBotMode(b, BotModeIds[i]); Build(); };
                return lane;
            });
            add(delegate (float x, float y)
            {
                var chip = Track(ZineChip.Create(sheet, "BOT GUN: " + Ashfall.Modules.WeaponHandling.GunNames.Any(bots.SelectedGun), new Vector2(w, h), ZineZone.Wall, 161));
                Place(chip, size, x, y, chip.Size);
                bool guns = bots.SelectedMode == "guns" || DisplayMatchRules.Mode == "waves";
                if (!editable || !guns) chip.SetInteractable(false, !editable ? reason : "Gunners only");
                chip.Activated += delegate { var b = R26BotRuntime.Active; if (b != null) b.CycleGun(); Build(); };
                return chip;
            });
            int teams = DisplayMatchRules.Teams;
            if (teams <= 2 || DisplayMatchRules.Mode == "waves") return;
            for (int t = 0; t < teams; t++)
            {
                int team = t;
                add(delegate (float x, float y)
                {
                    var lane = Track(ZineLane.Create(sheet, "TEAM " + (team + 1) + " BOTS", new Vector2(w, h), ZineZone.Wall, CountLabels("", R26BotRuntime.MaximumBots, "BOTS"),
                        bots.EffectiveTeamCount(team, teams), 162 + team, .44f));
                    Place(lane, size, x, y, lane.Size);
                    if (!editable || bots.SelectedMode == "off") lane.SetInteractable(false, editable ? "Turn BOTS on first" : reason);
                    lane.Changed += delegate (int i) { var b = R26BotRuntime.Active; if (b != null) b.SetTeamCount(team, i, teams); Build(); };
                    return lane;
                });
            }
        }

        void KitSlotLanes(Transform sheet, Vector2 size, Action<Func<float, float, ZineControl>> add, float w, float h)
        {
            var rules = DisplayMatchRules;
            var items = HostStartItems(rules);
            bool editable = !LanMapHostOnly && !MatchRulesLocked && !rules.MagnumMap;
            for (int slot = 0; slot < 6; slot++)
            {
                int s = slot;
                add(delegate (float x, float y)
                {
                    bool open = s < rules.StartingCapacity;
                    string value = !open ? "NEEDS A SLOT" : s < items.Length ? HostItemLabel(items[s]) : "EMPTY";
                    // The lane shows the slot's item; ◂ ▸ step through the start options (CycleStartSlot skips items already in another slot).
                    var lane = Track(ZineLane.Create(sheet, "SLOT " + (s + 1), new Vector2(w, h), ZineZone.Wall, new[] { value, value }, 0, 170 + s, .3f));
                    Place(lane, size, x, y, lane.Size);
                    if (!editable || !open) lane.SetInteractable(false, rules.MagnumMap ? "This map starts everyone with a BIG IRON" : !open ? "Add extra slots first" : LanMapHostOnly ? "The host sets the kit" : "A match is running");
                    lane.Changed += delegate { if (!CycleStartSlot(s, lane.AimedArrow < 0 ? -1 : 1)) Build(); };
                    return lane;
                });
            }
        }

        void BuildItemStickers(Transform sheet, Vector2 size, float top)
        {
            var rules = DisplayMatchRules;
            var ids = R24PlayableMatchRules.HostItemIds;
            bool editable = !LanMapHostOnly && !MatchRulesLocked;
            const int columns = 4, rows = 5, perPage = columns * rows;
            int pages = Mathf.Max(1, (ids.Length + perPage - 1) / perPage);
            itemsPage = Mathf.Clamp(itemsPage, 0, pages - 1);
            // Wide gaps: a chosen chip is ringed in pen (0.9 degrees outside it), and the ring must not run over its neighbours.
            float pad = SetlistPad, gap = W(2.0f), w = (size.x - pad * 2f - gap * (columns - 1)) / columns, h = W(TargetDeg), rowStep = h + W(2.0f);
            int off = 0; foreach (var id in ids) if (!rules.ItemEnabled(id)) off++;
            for (int i = itemsPage * perPage; i < Mathf.Min(ids.Length, (itemsPage + 1) * perPage); i++)
            {
                string id = ids[i]; bool on = rules.ItemEnabled(id);
                int cell = i - itemsPage * perPage;
                var chip = Track(ZineChip.Create(sheet, HostItemLabel(id), new Vector2(w, h), ZineZone.Wall, 200 + i));
                FitCaption(chip, ZineTheme.MenuText, 1.15f);
                chip.SetChosen(on);
                chip.Activated += delegate { if (!SetHostItem(id, !DisplayMatchRules.ItemEnabled(id))) Build(); };
                if (!editable) chip.SetInteractable(false, LanMapHostOnly ? "The host picks the items" : "A match is running");
                Place(chip, size, pad + (cell % columns) * (w + gap), top + W(.9f) + (cell / columns) * rowStep, chip.Size);
            }
            float chipH = W(BottomDeg), bottom = size.y - pad, x = pad + .53f;
            var allOn = Track(ZineChip.Create(sheet, "ALL ON", new Vector2(.26f, chipH), ZineZone.Wall, 190));
            allOn.Activated += delegate { if (!SetAllHostItems(true)) Build(); };
            var allOff = Track(ZineChip.Create(sheet, "ALL OFF", new Vector2(.26f, chipH), ZineZone.Wall, 191));
            allOff.Activated += delegate { if (!SetAllHostItems(false)) Build(); };
            if (!editable) { allOn.SetInteractable(false, "The host picks the items"); allOff.SetInteractable(false, "The host picks the items"); }
            Place(allOn, size, x, bottom - chipH, allOn.Size); x += .29f;
            Place(allOff, size, x, bottom - chipH, allOff.Size); x += .29f;
            PosterFit(sheet, size, new[] { off == 0 ? "Ringed = on. Every item can spawn." : "Ringed = on. " + off + " of " + ids.Length + " items are off: they never spawn.", off == 0 ? "Every item can spawn." : off + " items off" },
                ZineFont.BarlowSemiBold, 1.2f, ZineTheme.Toner, pad + .94f, pad + W(2.0f), size.x - pad * 2f - .94f);
            if (pages > 1 && pages <= 3)
            {
                // A page tab per page, the open one chosen.
                float tabW = .26f, tx = size.x - pad - pages * tabW - (pages - 1) * .02f;
                for (int pg = 0; pg < pages; pg++)
                {
                    int page = pg;
                    var tab = Track(ZineChip.Create(sheet, "PAGE " + (pg + 1), new Vector2(tabW, chipH), ZineZone.Wall, 192 + pg));
                    tab.SetChosen(pg == itemsPage);
                    tab.Activated += delegate { itemsPage = page; Build(); };
                    Place(tab, size, tx + pg * (tabW + .02f), bottom - chipH, tab.Size);
                }
            }
            else if (pages > 3)
            {
                var prev = Track(ZineChip.Create(sheet, "PAGE " + (itemsPage == 0 ? pages : itemsPage), new Vector2(.29f, chipH), ZineZone.Wall, 192));
                prev.Activated += delegate { itemsPage = (itemsPage + pages - 1) % pages; Build(); };
                var next = Track(ZineChip.Create(sheet, "PAGE " + ((itemsPage + 1) % pages + 1), new Vector2(.29f, chipH), ZineZone.Wall, 193));
                next.Activated += delegate { itemsPage = (itemsPage + 1) % pages; Build(); };
                Place(prev, size, size.x - pad - .60f, bottom - chipH, prev.Size);
                Place(next, size, size.x - pad - .29f, bottom - chipH, next.Size);
                PosterText(sheet, size, "page " + (itemsPage + 1) + " of " + pages, ZineFont.Barlow, SmallText, ZineTheme.Toner, size.x - pad - .60f, bottom - chipH - Adv(SmallText), .60f, TextAlignmentOptions.TopRight);
            }
        }
    }
}
#endif
