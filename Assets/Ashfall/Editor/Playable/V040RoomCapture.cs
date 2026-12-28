#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;
using Ashfall.Modules.Networking;

namespace Ashfall.Editor.Playable
{
    /// <summary>
    /// 0.4.0: RECORD 4 and every page a room of racing friends sees, on the wall of the menu: a real R24LanLobby with up to eight
    /// members over a transport in memory. The picture is what one of them sees (host, or a guest called KIM).
    /// Run: V030ProgressionCapture.Run -progressionOutput DIR -progressionOnly room
    /// </summary>
    public static partial class V030ProgressionCapture
    {
        sealed class Wire : IPumpedTransport
        {
            internal readonly Dictionary<string, KeyValuePair<Wire, string>> To = new Dictionary<string, KeyValuePair<Wire, string>>(StringComparer.Ordinal); readonly Queue<KeyValuePair<string, byte[]>> inbox = new Queue<KeyValuePair<string, byte[]>>();
            public void Send(string peer, byte[] payload, bool reliable) { KeyValuePair<Wire, string> to; if (To.TryGetValue(peer, out to)) to.Key.inbox.Enqueue(new KeyValuePair<string, byte[]>(to.Value, (byte[])payload.Clone())); }
            public void Pump() { }
            public bool TryReceive(out string peer, out byte[] payload) { if (inbox.Count == 0) { peer = null; payload = null; return false; } var m = inbox.Dequeue(); peer = m.Key; payload = m.Value; return true; }
            public void Dispose() { }
        }
        static readonly List<R24LanLobby> roomLobbies = new List<R24LanLobby>(); static Wire roomHost; static R24LanLobby roomEyes; static R26RoomStatus roomShown;
        static double RoomNow { get { return Time.realtimeSinceStartupAsDouble; } }
        static R24LanLobby RoomLobby(Wire wire) { return new R24LanLobby(wire, delegate { }, delegate { return Guid.NewGuid().ToString("N"); }, R24LanPeer.LobbyContent); }
        static R24LanLobby RoomGuest(string name)
        {
            string id = "c" + roomLobbies.Count; var wire = new Wire(); wire.To["host"] = new KeyValuePair<Wire, string>(roomHost, id); roomHost.To[id] = new KeyValuePair<Wire, string>(wire, "host");
            var l = RoomLobby(wire); roomLobbies[0].TransportConnected(id); l.StartClient("host", name, RoomNow); roomLobbies.Add(l); return l;
        }
        static void RoomTick()
        {
            foreach (var l in roomLobbies) if (l.State != R24LanLobbyState.Offline) l.Tick(RoomNow);
            if (roomEyes == null) return; SkyjackTest.Room(roomEyes); bool host = roomEyes.State == R24LanLobbyState.Hosting; ui.TeamAssignmentLobby = roomEyes;
            var rows = new List<string>(); foreach (var m in roomEyes.Members) rows.Add((m.Host ? "HOST   " : "GUEST   ") + m.Name + (m.Actor == roomEyes.OwnActor ? "   (YOU)" : ""));
            ui.SetLanLobby(roomEyes.State, host ? "Hosting" : "Connected", "THE LOUD ROOM", rows.ToArray(), "");
            if (roomShown == null || roomShown.Host != host || roomShown.Members != rows.Count) ui.SetRoomStatus(roomShown = new R26RoomStatus(R26RoomStage.Lobby, host, "forge:amp-sky", "team_respawn", rows.Count, rows.Count, 8, 0, 0, 0, false));
        }
        static IEnumerator RoomUntil(string what, Func<bool> done, float most = 12) { double until = RoomNow + most; while (!done() && RoomNow < until) yield return null; Need(done(), what); }
        static R24LanLobby RoomMember(string actor) { foreach (var l in roomLobbies) if (l.OwnActor == actor) return l; return null; }
        /// <summary>Everybody on the grid says where they are: spread over the course, the first one furthest.</summary>
        static void RoomFly(string course, float from, float gap)
        {
            var race = roomLobbies[0].Encore; double t = Math.Max(0, RoomNow - race.StartAt); var bots = new List<R28EncoreState>();
            for (int i = 0; i < race.Count; i++)
            {
                float lap, s = from - gap * ((i * 5 + 2) % race.Count); var at = SkyjackTest.PlaceOn(course, s, out lap); var state = new R28EncoreState { Slot = (byte)i, Progress = s, Position = new Float3(at.x, at.y, at.z), Velocity = new Float3(0, 0, 40), Finish = -1, Time = t };
                if (!race[i].Human) bots.Add(state); else RoomMember(race[i].Actor).PublishEncoreState(state);
            }
            roomLobbies[0].PublishEncoreBots(bots.ToArray(), bots.Count);
        }
        static void RoomFinish(float first, float gap, int leaveOut = -1)
        {
            // The longest name wins, always: that is the line that can run out of paper.
            var race = roomLobbies[0].Encore; int won = 0; for (int i = 1; i < race.Count; i++) if (race[i].Human && (!race[won].Human || race[i].Name.Length > race[won].Name.Length)) won = i;
            if (leaveOut == won) leaveOut = (won + 1) % race.Count;
            for (int i = 0; i < race.Count; i++) if (race[i].Human && i != leaveOut) { float s = first + gap * ((i - won + race.Count) % race.Count); RoomMember(race[i].Actor).SendEncoreEvent(new R28EncoreEvent { Kind = 8, Racer = (byte)i, Target = 255, Time = s, Value = s }); }
            if (leaveOut >= 0) RoomMember(race[leaveOut].Actor).QuitEncore();
        }
        static IEnumerator RoomSee(R24LanLobby who) { roomEyes = null; SkyjackTest.Room(null); yield return null; roomShown = null; roomEyes = who; yield return Wait(.6f); }

        static IEnumerator RoomPages()
        {
            for (int r = 1; r <= 4; r++) { int n = r; yield return Page("records-30-" + n, () => ui.OpenRecords(n)); }
            var have = new List<string>(SkyjackTest.InstalledCourses()); Need(have.Contains("star-jar") && have.Contains("windfall"), "STAR JAR and WINDFALL are installed (" + string.Join(" ", have) + ")");
            string far = have.Contains("ceasefire") ? "next-years-tape" : "ceasefire", farTitle = far.Replace('-', ' ').ToUpperInvariant(); // a track this game does not have
            yield return Home(folder, "home-level-30-record-4", 30);

            roomLobbies.Clear(); roomHost = new Wire(); var host = RoomLobby(roomHost); roomLobbies.Add(host);
            host.StartHost("THE LOUD ROOM", "Hosty", Ashfall.Integration.Playable.World.R23MapCatalog.DefaultId, new string('a', 64), 0); host.Tick(RoomNow); EditorApplication.update += RoomTick;
            try
            {
                var kim = RoomGuest("Kim"); var robin = RoomGuest("Robin"); var sam = RoomGuest("Sam");
                yield return RoomUntil("four in the room", () => host.MemberCount == 4 && kim.ClockSynchronized && robin.ClockSynchronized && sam.ClockSynchronized);
                yield return RoomSee(host); SetPage(R23UiPage.Settings); yield return Page("room-flyer-host", () => SetPage(R23UiPage.Ready));

                // KIM's game is older: no STAR JAR there.
                var old = new List<string>(have); old.Remove("star-jar"); SkyjackTest.TellShelf(kim, old.ToArray()); SkyjackTest.TellShelf(robin, have.ToArray()); SkyjackTest.TellShelf(sam, have.ToArray()); yield return Wait(.6f);
                yield return Page("room-records-4", () => ui.OpenRecords(4)); Need(FindText(ui.transform, "KIM DOES NOT HAVE IT"), "the host reads who lacks STAR JAR before the start");
                yield return Page("room-records-1", () => ui.OpenRecords(1));
                SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); SetPage(R23UiPage.Settings);

                // A race that is over, as the host sees it; the next track is the one KIM lacks.
                Need(host.BeginEncore(5, 3, "knight-shift", "TONIGHT"), "a race begins"); yield return RoomUntil("the light is green", () => RoomNow > host.Encore.StartAt + .4); RoomFly("knight-shift", 9000, 300); yield return Wait(.4f); RoomFinish(231.4f, 3.7f); yield return RoomUntil("it ends", () => host.Encore.Ended);
                yield return Page("room-result-host", () => { SetPage(R23UiPage.Ready); SkyjackTest.RoomRaceChanged(ui); }); Need(FindText(ui.transform, "AGAIN") && FindText(ui.transform, "NEXT TRACK"), "one tap for the host: AGAIN and NEXT TRACK");
                yield return RoomSee(robin); yield return Page("room-result-guest", () => { SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); }); Need(!FindText(ui.transform, "NEXT TRACK"), "a guest cannot start a race");

                // What KIM sees.
                yield return RoomSee(kim); var more = new List<string>(have) { far }; SkyjackTest.TellShelf(host, more.ToArray()); yield return Wait(.5f); SkyjackTest.RoomRaceChanged(ui);
                var away = GameObject.Find("Race card away"); if (away != null) SkyjackTest.Tap(away); yield return Wait(.3f);
                yield return Page("room-flyer-guest-lacks", () => { SetPage(R23UiPage.Settings); SetPage(R23UiPage.Ready); }); Need(FindText(ui.transform, "YOU DO NOT HAVE " + farTitle + ". ON THAT TRACK YOU WATCH.") || FindText(ui.transform, "NOT HERE: " + farTitle + ". YOU WATCH."), "a guest is told before any race");
                string me = kim.OwnActor;
                Need(host.BeginEncore(6, 3, "soundhole", "", "", a => a == me), "a race without KIM"); yield return RoomUntil("KIM watches", () => kim.EncoreWatching && kim.Encore.Track == "soundhole"); SkyjackTest.RoomRaceChanged(ui); yield return Page("room-watch-countdown", () => { });
                yield return RoomUntil("green", () => RoomNow > host.Encore.StartAt + .4); RoomFly("soundhole", 5200, 260); yield return Wait(1.6f); yield return Page("room-watch-soundhole", () => { });
                host.EndEncore(); yield return Wait(.3f);

                foreach (var n in new[] { "Wolfgang Longname", "Di", "Otto", "Pip" }) RoomGuest(n); yield return RoomUntil("eight in the room", () => { foreach (var l in roomLobbies) if (!l.ClockSynchronized && l != host) return false; return host.MemberCount == 8; }, 20);
                Need(host.BeginEncore(7, 3, "star-jar", "", "", a => a == me), "seven race on STAR JAR"); yield return RoomUntil("KIM watches", () => kim.EncoreWatching && kim.Encore.Track == "star-jar"); SkyjackTest.RoomRaceChanged(ui);
                yield return RoomUntil("green", () => RoomNow > host.Encore.StartAt + .4); RoomFly("star-jar", 7900, 330); yield return Wait(1.6f); yield return Page("room-watch-star-jar", () => { });
                RoomFinish(236.2f, 4.1f, 3); yield return RoomUntil("it ends", () => kim.Encore.Ended); SkyjackTest.RoomRaceChanged(ui); yield return Page("room-result-watched", () => { });
                Need(host.BeginEncore(8, 3, far, "", "", a => a == me), "a race on a track KIM has never heard of"); yield return RoomUntil("KIM watches", () => kim.EncoreWatching && kim.Encore.Track == far); SkyjackTest.RoomRaceChanged(ui);
                yield return RoomUntil("green", () => RoomNow > host.Encore.StartAt + .4); RoomFly("star-jar", 5200, 210); yield return Wait(.8f); yield return Page("room-watch-missing", () => { });
            }
            finally { EditorApplication.update -= RoomTick; }

            // The host has gone.
            roomEyes = null; SkyjackTest.Room(null); ui.TeamAssignmentLobby = null; ui.SetLanLobby(R24LanLobbyState.Offline, "Not connected", "", null, ""); ui.SetRoomStatus(R26RoomStatus.Offline); yield return Wait(.3f);
            yield return Page("room-closed-race", () => SkyjackTest.RoomClosed(ui, "HOSTY", "STAR JAR   AS IT STOOD\n1   ROBIN   LAP 3\n2   YOU   LAP 3\n3   SAM   LAP 3\n4   WOLFGANG LONGN   LAP 2\n5   DI   LAP 2\n6   OTTO   LAP 2\n7   PIP   LAP 1\n8   HOSTY   LEFT"));
            yield return Page("room-closed", () => SkyjackTest.RoomClosed(ui, "HOSTY", null));
            foreach (var l in roomLobbies) l.Dispose(); roomLobbies.Clear();
        }
    }
}
#endif
