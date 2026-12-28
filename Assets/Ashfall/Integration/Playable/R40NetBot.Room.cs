#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using System.Globalization;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    /// <summary>
    /// The scripted players' evening of racing (0.4.0), for tools/encore-mp.sh --routine room: the host taps RACE on WINDFALL in RECORD 4 when one guest is there (-ashfallNetBotTrack: another track); the
    /// second guest comes in the middle and watches; from the results the host taps AGAIN, then NEXT TRACK (everybody flies along), and
    /// in the third race they fly together for 75 seconds, take pictures of each other, and the host goes home. The laps of the first two are cut
    /// short: everybody reports a finish after some seconds of flying.
    /// </summary>
    public sealed partial class R25NetBot
    {
        /// <summary>-ashfallNetBotRooms: every ten seconds the real list of open rooms goes into the log, as FIND A ROOM would show it, and whether the own room is in it.</summary>
        float roomsLogged = Array.IndexOf(Environment.GetCommandLineArgs(), "-ashfallNetBotRooms") >= 0 ? 0f : -1f;
        void LogRooms(float now)
        {
            var session = root.LanSession; if (session == null || now < roomsLogged) return; roomsLogged = now + 10f; var said = new System.Text.StringBuilder(); foreach (var r in session.PublicRooms) said.Append(r.Name).Append(' ').Append(r.MapId).Append(' ').Append(r.Players).Append('/').Append(r.MaxPlayers).Append(r.MatchRunning ? " LIVE" : " OPEN").Append(r.Code == session.OnlineCode ? " OWN; " : "; ");
            Write("room-list", "listed=" + session.RoomListed + " state=" + session.PublicRoomsState + " rooms: " + said); session.RefreshPublicRooms();
        }
        int roomLeg, roomId, roomPosters, roomMarks, roomShots; float roomTick, roomReady = -1, roomThree = -1, roomPosterAt = -1, roomGone = -1, roomShut = -1; bool roomLate, roomReported, roomNamed, roomBoard, roomFlying;
        readonly List<string> roomTracks = new List<string>(); readonly HashSet<int> roomRaced = new HashSet<int>(), roomWatched = new HashSet<int>();

        static Transform RoomFind(Transform t, string name) { if (t == null || !t.gameObject.activeInHierarchy) return null; if (t.name == name) return t; for (int i = 0; i < t.childCount; i++) { var f = RoomFind(t.GetChild(i), name); if (f != null) return f; } return null; }

        /// <summary>What a finger on the poster does.</summary>
        static void RoomTap(Transform t) { typeof(UI.Zine.ZineControl).GetMethod("Fire", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic).Invoke(t.GetComponent<UI.Zine.ZineControl>(), null); }

        void TickRoom(float now, float dt)
        {
            if (!roomNamed) { roomNamed = true; if (!SpeedComfort.Asked) SpeedComfort.Choose(false); /* FULL SEND: the comfort edge of STEADY follows the head, not a camera that turns for a picture; */ /* nobody is in a room before the first question is answered */ if (mode == "host") Progression.ProgressionRuntime.Service.UnlockAll = true; /* a new career has no NEXT TRACK yet */ string name = Arg("-ashfallNetBotName"); if (name.Length > 0) R26PlayerName.Set(name); }
            var session = root.LanSession; var lobby = session == null ? null : session.Lobby; bool live = lobby != null && (lobby.State == R24LanLobbyState.Hosting || lobby.State == R24LanLobbyState.Connected); int humans = 0; if (live) foreach (var m in lobby.Members) if (!R24LanLobby.IsBotActor(m.Actor)) humans++; /* the band stands in the list too */
            if (humans > 1) { connected = true; presence |= SpeedRoom.Friends > 0; } var race = live ? lobby.Encore : null; var run = root.Heist;
            if (humans < 3) roomThree = -1; else if (roomThree < 0) roomThree = now;

            if (mode == "host" && live && race == null)
            {
                if (humans < 2 || session.Room.Stage != R26RoomStage.Lobby) roomReady = -1; else if (roomReady < 0) roomReady = now;
                else if (now - roomReady > 4f && !clubSeen.Contains("records")) { clubSeen.Add("records"); root.UI.OpenRecords(4); ClubPicture("record-4", 2f); }
                else if (now - roomReady > 8f) { roomReady = now; string track = Arg("-ashfallNetBotTrack"); if (track.Length == 0) track = "windfall"; var row = RoomFind(root.UI.transform, "Race " + track); if (row != null) RoomTap(row); Write("room-start", "tapped RACE on the row of " + track + "=" + (row != null) + " " + root.UI.RoomNotice); }
            }
            if (race != null)
            {
                double t = SpeedRoom.Clock - race.StartAt;
                if (race.Id != roomId) { roomId = race.Id; roomLeg++; roomReported = roomFlying = false; roomPosterAt = -1; roomTracks.Add(race.Track); Write("room-race", "leg=" + roomLeg + " track=" + race.Track + " humans=" + race.Humans + " heading=" + race.Heading + " racing=" + race.Racing); if (roomLeg == 1) roomLate = !race.Racing; }
                if (!race.Racing && !race.Ended)
                {
                    var card = RoomFind(root.UI.transform, "Room race card"); int marks = 0; if (card != null) { var map = RoomFind(card, "Race map"); if (map != null) foreach (Transform m in map) if (m.name.StartsWith("Mark ", StringComparison.Ordinal) && m.gameObject.activeSelf) marks++; }
                    if (marks > 0 && roomWatched.Add(roomLeg)) { Write("room-watch", "leg=" + roomLeg + " marks=" + marks + " notice=" + root.UI.RoomNotice); ClubPicture("watching", 5f); } roomMarks = Mathf.Max(roomMarks, marks);
                }
                if (race.Racing && run != null && !race.Ended && t > 1 && !roomFlying) { roomFlying = true; roomRaced.Add(roomLeg); Write("room-flying", "leg=" + roomLeg + " slot=" + race.OwnSlot); }
                bool home = roomLeg == 1 ? roomThree > 0 && now - roomThree > 16f && t > 12 : t > 13 + race.OwnSlot;
                if (race.Racing && !race.Ended && !roomReported && roomLeg < 3 && home && roomFlying) { roomReported = true; run.TestFinish(); Write("room-home", "leg=" + roomLeg + " t=" + t.ToString("0.0", CultureInfo.InvariantCulture)); }
                if (race.Ended && !race.Racing && clubSeen.Add("result-card" + roomLeg)) ClubPicture("result-card", 2.5f);
                if (mode != "host" && race.Racing && race.Ended && run != null && clubSeen.Add("results" + roomLeg)) ClubPicture("results", 3f);
                if (mode == "host" && race.Ended && roomLeg < 3 && SpeedPosters.Open)
                {
                    if (roomPosterAt < 0) { roomPosterAt = now; roomPosters++; ClubPicture("rematch" + roomLeg, 2.5f); }
                    else if (now - roomPosterAt > 4.5f) { roomPosterAt = now + 60; Write("room-tap", roomLeg == 1 ? "AGAIN" : "NEXT TRACK"); SpeedPosters.Current.Take(roomLeg == 1 ? 0 : 1); }
                }
                if (roomLeg == 3 && race.Racing && run != null && !race.Ended && t > 1)
                {
                    if (now >= roomTick) { roomTick = now + 1f; LogEncoreTick(run, encoreNet); }
                    if (roomShots < 3 && t > 18 + roomShots * 21 && clubPicture <= 0) { ClubPicture("friend-flies-" + roomShots, .1f); roomShots++; }
                }
                if (mode == "host" && roomLeg == 3 && t > 75) { Write("room-host-leaves", "t=" + t.ToString("0.0", CultureInfo.InvariantCulture)); Finish(null); return; }
            }
            if (connected && !live && mode != "host")
            {
                if (roomGone < 0) { roomGone = now; Write("room-gone", "flying=" + (run != null) + " board=" + (run == null ? "-" : run.ResultsText.Replace('\n', '/'))); roomBoard = run != null && run.ResultsText.Contains("AS IT STOOD"); if (run != null) ClubPicture("as-it-stood", 4f); }
                if (run != null && !roomBoard && run.ResultsText.Contains("AS IT STOOD")) { roomBoard = true; Write("room-board", run.ResultsText.Replace('\n', '/')); }
                if (roomShut < 0 && RoomFind(root.UI.transform, "Room closed") != null) { roomShut = now; Write("room-shut", "after=" + (now - roomGone).ToString("0.0", CultureInfo.InvariantCulture) + " notice=" + root.UI.RoomNotice); ClubPicture("room-closed", 2.5f); }
                if (roomShut > 0 && now - roomShut > 5f) { Finish(null); return; } if (roomShut < 0 && now - roomGone > 30f && clubSeen.Add("no-page")) ClubPicture("no-page", .1f); if (now - roomGone > 40f) { Finish("room-closed-page-missing"); return; }
            }
            if (run != null) { if (!ReferenceEquals(run, encoreRun)) BindEncoreRun(run, now); if (!run.Complete && live) DriveEncorePilot(run, encoreNet, now, dt); else ClubStand(dt); } else ClubStand(dt);
            if (clubPicture > 0 && now >= clubPicture) { clubPicture = 0; ClubShoot(clubName); }
            if (now - began >= duration) Finish("room-timeout");
        }

        void FinishRoomChecks(List<string> pass, List<string> fail)
        {
            Check(pass, fail, "second-member", connected); Check(pass, fail, "friends-known", presence); Check(pass, fail, "three-races", roomLeg == 3); Check(pass, fail, "same-track-again-then-the-next", roomTracks.Count == 3 && roomTracks[0] == roomTracks[1] && roomTracks[1] != roomTracks[2]);
            if (roomLate) { Check(pass, fail, "watched-the-first", roomWatched.Contains(1) && roomMarks >= 4); Check(pass, fail, "flew-the-next-two", roomRaced.Contains(2) && roomRaced.Contains(3)); } else Check(pass, fail, "flew-all-three", roomRaced.Count == 3);
            if (mode == "host") Check(pass, fail, "one-tap-rematch", roomPosters == 2); else { Check(pass, fail, "board-as-it-stood", roomBoard); Check(pass, fail, "room-closed-page", roomShut > 0); }
        }
    }
}

namespace Ashfall.Integration.Playable.Speed
{
    public sealed partial class SkyjackRun
    {
        /// <summary>For scripted players: over the line now, as if the last lap were done. The laps are thirds of the time flown.</summary>
        /// <summary>For the pictures: where the nearest other person flies, as this game sees them.</summary>
        internal bool TestFriend(Vector3 eye, out Vector3 at)
        {
            at = Vector3.zero; float best = float.MaxValue; if (net == null) return false;
            for (int k = 0; k < remoteCount; k++) { var m = remotes[k]; if (!m.Seen || m.Gone) continue; bool human = false; foreach (var r in net.Roster) if (r.Slot == m.Slot) human = r.Human; var there = transform.position + m.Pos; float d = (there - eye).sqrMagnitude; if (human && d < best) { best = d; at = there; } }
            return best < float.MaxValue;
        }
        internal void TestFinish() { if (Complete) return; LapTimes.Clear(); for (int i = 0; i < Laps; i++) LapTimes.Add(Seconds / Laps); Finish(false); }
    }
}
#endif
