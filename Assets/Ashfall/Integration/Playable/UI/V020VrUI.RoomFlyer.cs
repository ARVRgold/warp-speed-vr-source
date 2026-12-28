#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Text;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.2.0 (PLAN step 5, mockups/07-lobby.png): the room lobby is a gig flyer on the wall. Left, the flyer: tonight's map and
    /// mode, the host as headliner, the line-up with IN stamps in crew ink (relative to you), bots as "support", RULES / MAP and
    /// the START tear (host only; guests see WAITING FOR the host). Right, a gaffer board: the room code in one plain font, big
    /// enough to read across the room, privacy, GEAR / SETTINGS, and the hazard END ROOM / LEAVE ROOM tear that asks once more.
    /// It renders only from the synced room state (no new messages). Roster pings and countdown ticks update its text in place;
    /// the page is rebuilt only when what it shows changes shape (join, leave, stage, privacy, notice).
    /// </summary>
    public sealed partial class R23VrUI
    {
        string flyerKey;
        TextMeshPro flyerStatus;

        struct FlyerMember { public string Name, Actor; public int Level; public bool Host, You, Loaded; public int Team; }

        /// <summary>The flyer's line-up from the lobby's own members, or from the published roster rows when no lobby is bound (fixtures).</summary>
        List<FlyerMember> FlyerMembers(out int ownTeam)
        {
            var list = new List<FlyerMember>(); ownTeam = -1;
            var lobby = TeamAssignmentLobby;
            var members = lobby != null ? lobby.Members : null;
            if (members != null && members.Length > 0)
            {
                foreach (var m in members)
                {
                    if (Networking.R24LanLobby.IsBotActor(m.Actor)) continue; // bots are the support act, not the line-up
                    bool you = m.Actor == lobby.OwnActor;
                    if (you) ownTeam = m.Team;
                    var card = you ? null : Speed.SpeedRoom.CardOf(m.Actor); list.Add(new FlyerMember { Name = m.Name, Actor = m.Actor, Level = you ? Progression.ProgressionRuntime.Service.Level : card != null && card.Known ? card.Level : 0, Host = m.Host, You = you, Loaded = m.WorldLoaded, Team = m.Team });
                }
                return list;
            }
            if (lanMembers.Length == 0) return list;
            foreach (var row in lanMembers.Split('\n'))
            {
                var parts = row.Split(new[] { "   " }, StringSplitOptions.RemoveEmptyEntries);
                if (parts.Length < 2) continue;
                var m = new FlyerMember { Host = parts[0].Trim() == "HOST", Name = parts[1].Trim(), Team = -1, Loaded = true };
                foreach (var p in parts)
                {
                    var t = p.Trim();
                    if (t == "(YOU)") m.You = true;
                    int team; if (t.Length > 1 && t[0] == 'T' && int.TryParse(t.Substring(1), out team)) m.Team = team - 1;
                }
                if (m.You) ownTeam = m.Team;
                list.Add(m);
            }
            return list;
        }

        /// <summary>What the flyer shows, without the values that tick (pings, countdown, ready counts): equal keys update in place.</summary>
        string FlyerKey()
        {
            int own; var sb = new StringBuilder();
            sb.Append(RoomHost).Append('|').Append(R25FriendsFlow.Normalize(onlineUiCode)).Append('|').Append(roomPrivate).Append('|').Append(room.Stage).Append('|')
              .Append(room.MapId).Append('|').Append(room.Preset).Append('|').Append(roomNotice).Append('|').Append(roomConfirm).Append('|').Append(room.Busy).Append('|')
              .Append(SelectedMatchRules == null ? -1 : SelectedMatchRules.Teams).Append('|').Append(lanAddress).Append('|').Append(CanStartSelectedMatch);
            foreach (var m in FlyerMembers(out own)) sb.Append('|').Append(m.Name).Append(m.Host).Append(m.You).Append(m.Team).Append('/').Append(m.Level);
            sb.Append('|').Append(Speed.SpeedRoomTape.Stamp).Append('|').Append(RaceCardKey);
            return sb.ToString();
        }

        bool FlyerShowing { get { return flyerKey != null && Page == R23UiPage.Ready && zineWall != null; } }

        /// <summary>Room or roster news for the flyer: true when it was handled by updating text in place.</summary>
        bool RefreshFlyerInPlace()
        {
            if (RoomSheetOpen && Page == R23UiPage.Ready) return true; // RECORDS or MIXTAPE lies over the flyer: nothing on it ticks
            if (!FlyerShowing || FlyerKey() != flyerKey) return false;
            if (flyerStatus != null) ZineText.Set(flyerStatus, FlyerStatusLine());
            return true;
        }

        string FlyerStatusLine()
        {
            string head = room.InRoom ? room.Headline() : lanStatus;
            string detail = room.InRoom ? room.Detail() : "";
            return (head + (detail.Length > 0 ? " · " + detail : "")).ToUpperInvariant();
        }

        void BuildRoomFlyer()
        {
            title.text = "";
            HangSetlist("V020 room flyer");
            const float flyerW = 1.15f, boardW = .74f, gap = .05f, height = SetlistHeight;
            float left = -(flyerW + gap + boardW) * .5f;
            var flyerSize = new Vector2(flyerW, height);
            flyerStatus = null; Transform flyer = null;
            if (TapeCardUp) BuildTapeCard(zineWall, left, flyerW, height); else if (RaceCardUp) BuildRaceCard(zineWall, left, flyerW, height); else flyer = Poster("Room flyer", new Vector3(left + flyerW * .5f, height * .5f, 0), flyerSize, ZineTheme.PaperShown, 301);
            var boardSize = new Vector2(boardW, height);
            var board = Poster("Room board", new Vector3(left + flyerW + gap + boardW * .5f, height * .5f, 0), boardSize, ZineTheme.Lit(ZineTheme.Gaffer), 302);
            if (flyer != null) BuildFlyerSheet(flyer, flyerSize);
            BuildRoomBoard(board, boardSize);
            LayerHomeWall();
            flyerKey = FlyerKey();
        }

        void BuildFlyerSheet(Transform p, Vector2 size)
        {
            float pad = SetlistPad, inner = size.x - pad * 2f, y = pad;
            bool host = RoomHost, lobby = room.Stage == R26RoomStage.Lobby || !room.InRoom;
            string notice = roomNotice.Length > 0 ? roomNotice : lobby && InRoomUi ? Speed.SpeedRoomRaces.MyLackLine() ?? "" : ""; // a missing track is said long before a race starts there
            int ownTeam; var members = FlyerMembers(out ownTeam);
            var rules = SelectedMatchRules;
            string mapName = room.MapId.Length > 0 ? MapLabel(room.MapId) : SelectedMapId != null ? MapLabel(SelectedMapId) : "NO MAP YET";
            string mode = room.Preset.Length > 0 ? PresetLabel(room.Preset) : rules != null ? PresetLabel(rules.PresetId) : "";
            string round = rules == null ? "" : rules.HasTimeCap && rules.TimeLimit > 0 ? Mathf.RoundToInt(rules.TimeLimit / 60f) + " MIN" : "";
            var tonight = new List<string> { "TONIGHT", mapName.ToUpperInvariant() };
            if (mode.Length > 0) tonight.Add(mode); if (round.Length > 0) tonight.Add(round);
            PosterFit(p, size, new[] { string.Join(" · ", tonight.ToArray()), "TONIGHT · " + mapName.ToUpperInvariant() }, ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad, y, inner);
            y += Adv(1.1f);

            // The host headlines.
            FlyerMember headliner = default(FlyerMember); bool found = false;
            foreach (var m in members) if (m.Host) { headliner = m; found = true; break; }
            string headName = found ? Clean(headliner.Name, 20).ToUpperInvariant() : RoomName();
            PosterFit(p, size, new[] { headName }, ZineFont.Anton, 3.2f, ZineTheme.Toner, pad, y, inner);
            y += Adv(3.2f);
            string rank = headliner.Level > 0 ? "LEVEL " + headliner.Level + " · " : "";
            PosterText(p, size, rank + (found && headliner.You ? "THAT'S YOU · PICK THE MAP AND START" : "HOST · PICKS THE MAP AND STARTS"), ZineFont.BarlowBold, 1.1f, ZineTheme.Toner, pad, y, inner);
            y += Adv(1.1f);
            flyerStatus = PosterFit(p, size, new[] { FlyerStatusLine() }, ZineFont.BarlowSemiBold, 1.4f, ZineTheme.Pink, pad, y, inner);
            y += Adv(1.4f) + W(.4f);

            // The line-up: everyone else on the bill, IN stamps in crew ink (crew = your team; other crews in enemy ink).
            var bill = new List<FlyerMember>(); foreach (var m in members) if (!m.Host) bill.Add(m);
            bool teams = rules != null && rules.Teams >= 2;
            bool swap = host && teams && TeamAssignmentLobby != null && TeamAssignmentLobby.CanEditRoomTeams;
            float supportY = size.y - pad - W(TearDeg) - W(.8f) - Adv(1.8f) - (notice.Length > 0 ? Adv(SmallText) : 0f); // a notice stands between the bots and the buttons
            int columns = bill.Count > 5 ? 2 : 1;
            float nameCap = columns == 1 ? 2.0f : 1.6f, rowH = Adv(nameCap) + W(.3f), colW = (inner - (columns - 1) * .03f) / columns;
            int perColumn = Mathf.Max(1, Mathf.FloorToInt((supportY - y - W(.4f)) / rowH));
            int shown = Mathf.Min(bill.Count, perColumn * columns);
            if (bill.Count == 0)
                PosterText(p, size, "Nobody else yet. Read them the room code.", ZineFont.Barlow, 1.4f, ZineTheme.Toner, pad, y + W(.4f), inner);
            var lobbyMembers = TeamAssignmentLobby != null ? TeamAssignmentLobby.Members : null;
            for (int i = 0; i < shown; i++)
            {
                var m = bill[i];
                int col = i / perColumn, row = i % perColumn;
                float x = pad + col * (colW + .03f), ry = y + row * rowH;
                bool crew = teams && m.Team >= 0 && m.Team == ownTeam;
                string level = m.Level > 0 ? "level " + m.Level : "", sub = m.You ? "you" : !m.Loaded && room.Stage == R26RoomStage.Loading ? "loading..." : !teams ? "" : crew ? "crew" : m.Team >= 0 ? "crew " + (m.Team + 1) : "";
                float stampW = W(3.4f), swapW = swap ? .24f : 0f;
                var name = PosterFit(p, size, new[] { Clean(m.Name, 18).ToUpperInvariant() }, ZineFont.Anton, nameCap, ZineTheme.Toner, x, ry, colW - stampW - swapW - W(4.5f));
                float nameW = Mathf.Min(name.GetPreferredValues(name.text).x, colW - stampW - swapW - W(4.5f));
                if (level.Length > 0) sub = sub.Length == 0 ? level : columns == 1 ? sub + ", " + level : sub;
                if (sub.Length > 0) PosterText(p, size, sub, ZineFont.Barlow, 1.1f, ZineTheme.Toner, x + nameW + W(.6f), ry + W(nameCap * .35f), Mathf.Max(W(4.4f), colW - nameW - stampW - swapW - W(1.2f)));
                var stamp = ZineStamp.Create(p, "IN", ZineZone.Wall, 1.3f, 310 + i, !teams ? ZineTheme.Toner : crew ? ZineTheme.Crew : ZineTheme.Enemy);
                stamp.transform.localPosition = new Vector3(-size.x * .5f + x + colW - swapW - stampW * .5f, size.y * .5f - ry - W(nameCap * .6f), -.006f);
                stamp.transform.localRotation = Quaternion.Euler(0, 0, row % 2 == 0 ? -4f : 5f);
                if (swap && lobbyMembers != null)
                {
                    string actor = null; int team = 0;
                    foreach (var lm in lobbyMembers) if (lm.Name == m.Name && lm.Team == m.Team && !lm.Host) { actor = lm.Actor; team = (lm.Team + 1) % rules.Teams; break; }
                    if (actor != null)
                    {
                        var move = Track(ZineChip.Create(p, "SWAP", new Vector2(swapW - .02f, Mathf.Min(rowH - .01f, W(3.0f))), ZineZone.Wall, 330 + i));
                        string a = actor; int t = team;
                        move.Activated += delegate { var l = TeamAssignmentLobby; if (l != null) l.HostAssignRoomTeam(a, t); };
                        Place(move, size, x + colW - swapW + .02f, ry, move.Size);
                    }
                }
            }
            if (bill.Count > shown)
                PosterText(p, size, "+ " + (bill.Count - shown) + " more", ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, supportY - Adv(1.3f), inner);

            // Bots are the support act.
            var bots = R26BotRuntime.Active;
            int botCount = bots == null || bots.SelectedMode == "off" ? 0 : rules != null && rules.Teams > 0 ? bots.TeamTotal(rules.Teams) : bots.SelectedCount;
            string skill = BotSkillLabels[BotSkillIndex()];
            PosterFit(p, size, new[] { botCount == 0 ? "+ SUPPORT: NO BOTS" : "+ SUPPORT: " + botCount + (botCount == 1 ? " BOT · " : " BOTS · ") + skill, "+ " + botCount + " BOTS" },
                ZineFont.Anton, 1.8f, ZineTheme.Toner, pad, supportY, inner);

            // RULES ▸ MAP ▸ and START (host) or the host's name on a disabled tear (guests).
            float chipH = W(BottomDeg), tabH = W(TearDeg), bottom = size.y - pad, tabW = .53f;
            var rulesChip = Track(ZineChip.Create(p, "RULES", new Vector2(.24f, chipH), ZineZone.Wall, 340));
            rulesChip.Activated += OpenMatchRules;
            Place(rulesChip, size, pad, bottom - chipH, rulesChip.Size);
            var mapChip = Track(ZineChip.Create(p, "MAP", new Vector2(.24f, chipH), ZineZone.Wall, 341));
            mapChip.Activated += OpenMaps;
            if (!host || !lobby || room.Busy) mapChip.SetInteractable(false, !host ? "The host picks the map" : "Wait for the room");
            Place(mapChip, size, pad + .27f, bottom - chipH, mapChip.Size);
            if (host && lobby)
            {
                var start = Track(ZineTearTab.Create(p, StartActionLabel, new Vector2(tabW, tabH), ZineZone.Wall, false, 342));
                FitCaption(start, 2.0f, 1.3f);
                start.Activated += delegate { RequestMatchStart(); };
                if (room.Busy || !CanStartSelectedMatch) start.SetInteractable(false, room.Busy ? "Wait for the room" : "Pick a map first");
                Place(start, size, size.x - pad - tabW, bottom - tabH, start.Size);
            }
            else if (host)
            {
                // Behind the barrier, or a world the host could not enter: the host can always pull the room back.
                var back = Track(ZineChip.Create(p, room.InTransition || room.Busy ? "CANCEL START" : "BACK TO LOBBY", new Vector2(tabW, chipH), ZineZone.Wall, 343));
                FitCaption(back, ZineTheme.MenuText, 1.15f);
                back.Activated += delegate { if (MainMenuRequested != null) MainMenuRequested(); };
                Place(back, size, size.x - pad - tabW, bottom - chipH, back.Size);
            }
            else
            {
                string who = found ? Clean(headliner.Name, 14).ToUpperInvariant() : "THE HOST";
                var wait = Track(ZineTearTab.Create(p, lobby ? "WAITING FOR " + who : room.Stage == R26RoomStage.Results ? "HOST STARTS NEXT" : "ENTERING WITH THE ROOM", new Vector2(tabW, tabH), ZineZone.Wall, false, 344));
                FitCaption(wait, 2.0f, 1.15f);
                wait.SetInteractable(false, lobby ? "The host starts it" : "Everyone enters together");
                Place(wait, size, size.x - pad - tabW, bottom - tabH, wait.Size);
            }
            if (notice.Length > 0)
                PosterFit(p, size, new[] { notice, Speed.SpeedRoomRaces.Shorter(notice) }, ZineFont.BarlowSemiBold, SmallText, ZineTheme.Enemy, pad, bottom - tabH - Adv(SmallText) - W(.2f), inner);
        }

        Networking.R26ProximityVoice RoomVoice { get { var loop = GetComponentInParent<R23PlayableLoop>(); return loop == null ? null : loop.Voice; } }

        void BuildRoomBoard(Transform p, Vector2 size)
        {
            float pad = .04f, inner = size.x - pad * 2f, y = pad;
            bool host = RoomHost; string code = R25FriendsFlow.Normalize(onlineUiCode);
            var ink = ZineTheme.PaperShown;
            if (code.Length > 0)
            {
                PosterText(p, size, "ROOM CODE · TELL YOUR FRIENDS", ZineFont.BarlowBold, 1.1f, ink, pad, y, inner); y += Adv(1.1f);
                // One plain font for codes (DESIGN §4): Anton letters on pasted paper scraps.
                float tileGap = .012f, tileW = (inner - tileGap * 5f) / 6f, tileH = W(4.2f);
                Color[] papers = { ZineTheme.PaperShown, ZineTheme.Gold, ZineTheme.PaperShown, ZineTheme.Pink, ZineTheme.PaperShown, ZineTheme.Gold };
                for (int i = 0; i < code.Length && i < 6; i++)
                {
                    var tile = TornMesh.Attach(p, "Code letter " + code[i], TornMesh.Get(new Vector2(tileW, tileH), 320 + i, ZineEdge.Torn, papers[i]), ZineMaterials.World, -.002f, 1);
                    tile.transform.localPosition = new Vector3(-size.x * .5f + pad + i * (tileW + tileGap) + tileW * .5f, size.y * .5f - y - tileH * .5f, -.002f);
                    tile.transform.localRotation = Quaternion.Euler(0, 0, (i % 3 - 1) * 2.5f);
                    var letter = ZineText.Create(tile.transform, "Letter", code[i].ToString(), ZineFont.Anton, 3.4f, ZineTheme.WallDistance, ZineTheme.Toner, tileW);
                    letter.transform.localPosition = new Vector3(0, 0, -.002f);
                }
                y += tileH + W(1.0f);
            }
            else
            {
                PosterText(p, size, "LAN ROOM", ZineFont.Anton, 2.6f, ink, pad, y, inner); y += Adv(2.6f);
                // The address friends type on JOIN IP, big; the port is the game's fixed one and is not shown.
                var ips = System.Text.RegularExpressions.Regex.Matches(lanAddress, @"\b\d{1,3}(\.\d{1,3}){3}\b");
                if (ips.Count == 0)
                {
                    PosterText(p, size, "Same Wi-Fi only. Friends type this headset's address, from its Wi-Fi settings.", ZineFont.Barlow, 1.2f, ink, pad, y, inner, TextAlignmentOptions.TopLeft, true, W(6.4f));
                    y += W(6.6f);
                }
                else
                {
                    PosterText(p, size, host ? "SAME WI-FI · FRIENDS TYPE THIS" : "SAME WI-FI · CONNECTED TO", ZineFont.BarlowBold, 1.1f, ink, pad, y, inner); y += Adv(1.1f);
                    for (int i = 0; i < ips.Count && i < 2; i++) { PosterFit(p, size, new[] { ips[i].Value }, ZineFont.Anton, 2.4f, ZineTheme.Gold, pad, y, inner); y += Adv(2.4f); }
                    y += W(.6f);
                }
            }

            float chipH = W(TargetDeg), tabH = W(TearDeg), bottom = size.y - pad;
            if (roomConfirm)
            {
                // Destructive actions always ask once more, on hazard tape, with the consequence in plain words.
                PosterFit(p, size, host ? new[] { "END THE ROOM FOR EVERYONE?", "END THE ROOM?" } : new[] { "LEAVE THE ROOM?" }, ZineFont.Anton, 2.0f, ZineTheme.Gold, pad, y, inner); y += Adv(2.0f);
                PosterText(p, size, host ? "Everyone goes back to their own menu and this code stops working." : "You leave alone and the room carries on. You need the code to come back.",
                    ZineFont.Barlow, 1.3f, ink, pad, y, inner, TextAlignmentOptions.TopLeft, true, W(10.0f));
                var keep = Track(ZineChip.Create(p, host ? "KEEP THE ROOM" : "STAY", new Vector2(inner, chipH), ZineZone.Wall, 350));
                keep.Activated += delegate { roomConfirm = false; Build(); };
                Place(keep, size, pad, bottom - tabH - W(1.0f) - chipH, keep.Size);
                var yes = Track(ZineTearTab.Create(p, host ? "YES, END THE ROOM" : "YES, LEAVE", new Vector2(inner, tabH), ZineZone.Wall, true, 351));
                FitCaption(yes, 2.0f, 1.3f);
                yes.Activated += LeaveRoomNow;
                Place(yes, size, pad, bottom - tabH, yes.Size);
                return;
            }

            if (code.Length > 0)
            {
                bool listed = !roomPrivate;
                PosterText(p, size, listed ? "PUBLIC ROOM" : "PRIVATE ROOM", ZineFont.Anton, 2.0f, ink, pad, y, inner); y += Adv(2.0f);
                PosterText(p, size, listed ? "Anyone can find it under FIND A ROOM." : "Only people with the code can join.", ZineFont.Barlow, 1.2f, ink, pad, y, inner,
                    TextAlignmentOptions.TopLeft, true, W(4.2f));
                y += W(4.4f);
                if (host)
                {
                    var privacy = Track(ZineChip.Create(p, listed ? "MAKE PRIVATE" : "MAKE PUBLIC", new Vector2(inner * .62f, chipH), ZineZone.Wall, 352));
                    privacy.Activated += delegate { if (RoomPrivacyRequested != null) RoomPrivacyRequested(!roomPrivate); };
                    Place(privacy, size, pad, y, privacy.Size);
                }
                var mic = RoomVoice;
                if (mic != null)
                {
                    // 0.5.3: the mic is on by default, so the room says so and turns it off with one tap.
                    float micW = inner * .38f - .024f;
                    var talk = Track(ZineChip.Create(p, mic.PermissionDenied ? "MIC BLOCKED" : mic.MicEnabled ? "MIC ON" : "MIC OFF", new Vector2(micW, chipH), ZineZone.Wall, 360)); talk.name = "Room mic";
                    FitCaption(talk, 1.5f, 1.0f);
                    talk.Activated += delegate { mic.ToggleMic(); Build(); };
                    Place(talk, size, pad + inner - micW, y, talk.Size);
                }
                y += chipH + W(.8f);
            }
            float half = (inner - .03f) * .5f;
            var gear = Track(ZineChip.Create(p, "GEAR", new Vector2(half, chipH), ZineZone.Wall, 353));
            gear.Activated += OpenWeapons;
            Place(gear, size, pad, y, gear.Size);
            var settings = Track(ZineChip.Create(p, "SETTINGS", new Vector2(half, chipH), ZineZone.Wall, 354));
            settings.Activated += OpenSettings;
            Place(settings, size, pad + half + .03f, y, settings.Size);
            y += chipH + W(.45f);
            // 0.4.0: THE PIT, for the host to open and every guest to look at (OUTFITS is a tab in GEAR).
            var pit = Track(ZineChip.Create(p, "THE PIT", new Vector2(half, chipH), ZineZone.Wall, 355)); pit.name = "Room pit";
            pit.Activated += delegate { PitShow(-1); ShowWall(WallView.Pit); };
            Place(pit, size, pad, y, pit.Size);
            // 0.3.0: the host races the whole room on any track (RECORDS) and deals it a MIXTAPE; the pages open over the flyer.
            var races = Track(ZineChip.Create(p, "RACES", new Vector2(half, chipH), ZineZone.Wall, 357)); races.name = "Room races";
            races.Activated += delegate { ShowWall(WallView.Records); };
            Place(races, size, pad + half + .03f, y, races.Size); y += chipH + W(.45f);
            var mix = Track(ZineChip.Create(p, "MIXTAPE", new Vector2(half, chipH), ZineZone.Wall, 358)); mix.name = "Room mixtape";
            mix.Activated += delegate { ShowWall(WallView.Mixtape); };
            Place(mix, size, pad, y, mix.Size);
            // 0.3.1: THE RACK, for the host and every guest; everyone picks for themselves.
            var rack = Track(ZineChip.Create(p, "GUNS", new Vector2(half, chipH), ZineZone.Wall, 359)); rack.name = "Room rack";
            GunBeside(rack, Speed.SpeedStartingLoadout.Primary, half, chipH);
            rack.Activated += delegate { OpenRack(RackFrom.Match); };
            Place(rack, size, pad + half + .03f, y, rack.Size);
            string shut = room.Stage != R26RoomStage.Lobby || room.Busy ? "Wait for the room" : Speed.SpeedRoomTape.On ? "The tape is on" : null;
            if (shut != null) { pit.SetInteractable(false, shut); races.SetInteractable(false, shut); rack.SetInteractable(false, shut); }
            if (shut != null || !host) mix.SetInteractable(false, shut ?? "The host deals the tape");

            var leave = Track(ZineTearTab.Create(p, host ? "END ROOM FOR EVERYONE" : "LEAVE ROOM", new Vector2(inner, tabH), ZineZone.Wall, true, 356));
            FitCaption(leave, 2.0f, 1.3f);
            leave.Activated += RequestRoomLeave;
            Place(leave, size, pad, bottom - tabH, leave.Size);
        }
    }
}
#endif
