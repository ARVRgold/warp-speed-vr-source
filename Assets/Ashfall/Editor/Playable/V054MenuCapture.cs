#if UNITY_EDITOR && UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using UnityEngine;
using Ashfall.Integration.Playable;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;

namespace Ashfall.Editor.Playable
{
    /// <summary>0.5.4, one more part for tools/speed-pit/menu.sh. friends: the pages between the wall and the room, and the settings rows that came with them.</summary>
    public static partial class V040PitMenuCapture
    {
        static PublicRoom[] Rooms(int n)
        {
            var names = new[] { "CORVID_77", "PIXELRAT", "SIXTEEN LETTERS!", "MOTHMOUTH", "WWWWWWWWWWWWWWWW", "Z", "NIGHTBUS" }; var maps = new[] { "forge:amp-sky", "pit:dead-air", "track:ceasefire", "forge:backstage" }; var rooms = new PublicRoom[n];
            for (int i = 0; i < n; i++) rooms[i] = new PublicRoom("id" + i, names[i % names.Length], "KW7H" + "BCDFGHJ"[i % 7] + "9", maps[i % 4], i % 4 == 3 ? 8 : 1 + i % 5, 8, i % 4 == 1 || i % 4 == 2); return rooms;
        }
        static IEnumerator Friends()
        {
            Fresh("friends", 1); Room(false, false); ui.PitFixtureWall(); Home(); yield return Wait(.3f); int hosts = 0, leaves = 0, asked = 0, wifi = 0; string code = "", address = "";
            Action host = delegate { hosts++; }, refresh = delegate { asked++; }, leave = delegate { leaves++; }, lan = delegate { wifi++; }; Action<string> join = c => code = c, go = a => address = a;
            ui.OnlineHostRequested += host; ui.OnlineJoinRequested += join; ui.PublicRoomsRequested += refresh; ui.LanLeaveRequested += leave; ui.LanHostRequested += lan; ui.LanJoinRequested += go;
            yield return Page("friends-choice", () => ui.OpenFriends()); Need(Says("PLAY TOGETHER") && !Says("PLAY WITH FRIENDS"), "PLAY TOGETHER is paper on the wall");
            // the wait, as host: this is the window that still looked like the old game
            yield return Hold("Friends host"); Need(hosts == 1, "MAKE A ROOM asks once"); ui.SetOnlineRoom(OnlineRoomState.SigningIn, "", ""); yield return Page("friends-wait-signin", () => { }); ui.SetOnlineRoom(OnlineRoomState.CreatingRoom, "", ""); yield return Page("friends-wait-host", () => { }); Need(Says("MAKING YOUR ROOM"), "the wait says what it does");
            string was = Letters(), now = was; for (int i = 0; i < 20 && now == was; i++) { yield return Wait(.1f); now = Letters(); } Need(was != now, "its letters are still being drawn (" + was + ", " + now + ")"); yield return Tap("Friends cancel"); Need(leaves == 1, "CANCEL leaves"); ui.SetOnlineRoom(OnlineRoomState.Idle, "", ""); yield return Wait(.2f);
            // the list
            yield return Tap("Friends find"); Need(asked >= 1, "FIND A ROOM asks for the list"); ui.SetPublicRooms(null, RoomListState.Loading, ""); yield return Page("friends-rooms-looking", () => { }); ui.SetPublicRooms(Rooms(0), RoomListState.Ready, ""); yield return Page("friends-rooms-none", () => { }); ui.SetPublicRooms(null, RoomListState.Failed, "The room list does not answer. Is the headset online?"); yield return Page("friends-rooms-failed", () => { });
            ui.SetPublicRooms(Rooms(2), RoomListState.Ready, ""); yield return Page("friends-rooms-two", () => { }); var kept = Find<ZineControl>("Join room 0"); ui.SetPublicRooms(Rooms(2), RoomListState.Loading, ""); ui.SetPublicRooms(Rooms(2), RoomListState.Ready, ""); yield return Wait(.2f); Need(kept != null && Find<ZineControl>("Join room 0") == kept, "the same list again does not hang the page anew");
            ui.SetPublicRooms(Rooms(7), RoomListState.Ready, ""); yield return Page("friends-rooms-seven", () => { }); Need(Off<ZineChip>("Join room 3"), "a full room cannot be joined"); yield return Tap("Rooms more"); yield return Page("friends-rooms-more", () => { }); Need(Find<ZineControl>("Join room 2") != null && Find<ZineControl>("Join room 3") == null, "three on the second page"); yield return Tap("Rooms before");
            yield return Tap("Join room 0"); Need(code == "KW7HB9", "JOIN joins that room (" + code + ")"); ui.SetOnlineRoom(OnlineRoomState.Joining, "", ""); yield return Page("friends-wait-join", () => { }); ui.SetOnlineRoom(OnlineRoomState.Failed, "", "Connecting timed out"); yield return Page("friends-error", () => { }); Need(Find<ZineControl>("Friends again") != null, "one may try again"); yield return Hold("Friends again"); ui.SetOnlineRoom(OnlineRoomState.Idle, "", ""); yield return Wait(.2f); Need(Find<ZineControl>("Key B") != null, "TRY AGAIN leads to the code"); yield return Tap("Friends back"); ui.SetOnlineRoom(OnlineRoomState.Idle, "", ""); yield return Wait(.2f);
            // the code
            yield return Tap("Friends code"); yield return Page("friends-code-empty", () => { }); code = ""; foreach (char k in "KW7HT") yield return Tap("Key " + k); yield return Page("friends-code-five", () => { }); yield return Tap("Key DEL"); yield return Tap("Key T"); Need(code == "", "five letters do nothing yet"); yield return Tap("Key 9"); Need(code == "KW7HT9", "the sixth letter joins (" + code + ")");
            ui.SetOnlineRoom(OnlineRoomState.Joining, "", ""); yield return Page("friends-wait-code", () => { }); Need(Letters().Length == 0, "whoever joins sees the code they typed, still"); ui.SetOnlineRoom(OnlineRoomState.Failed, "", "Room not found"); yield return Page("friends-error-code", () => { }); yield return Tap("Friends back"); ui.SetOnlineRoom(OnlineRoomState.Idle, "", ""); yield return Wait(.2f);
            foreach (string why in new[] { "Online play is not set up", "Version", "Room full", "No internet", "" }) { string at = R25FriendsFlow.Error(why).Replace('\n', ' '); report.AppendLine("     error " + why + ": " + at); }
            // the same Wi-Fi
            yield return Tap("Friends other"); yield return Page("friends-wifi", () => { }); yield return Tap("Friends address"); yield return Page("friends-address-empty", () => { }); Need(Off<ZineTearTab>("Friends connect"), "no number, no CONNECT"); foreach (string k in "192.168.1.20".ToCharArray().Select1()) yield return Tap("Key " + k); yield return Page("friends-address", () => { }); yield return Hold("Friends connect"); Need(address == "192.168.1.20", "CONNECT goes there (" + address + ")");
            ui.SetLanLobby(R24LanLobbyState.Connecting, "Connecting", "", new string[0], ""); yield return Page("friends-wifi-wait", () => { }); ui.SetLanLobby(R24LanLobbyState.Offline, "Nobody answers there.", "", new string[0], ""); yield return Page("friends-wifi-news", () => { }); yield return Hold("Friends host wifi"); Need(wifi == 1, "HOST HERE hosts"); yield return Tap("Friends back"); ui.SetLanLobby(R24LanLobbyState.Offline, "", "", new string[0], ""); yield return Wait(.2f); yield return Tap("Friends back"); yield return Page("friends-home-again", () => { }); Need(ui.HomeWall != null, "BACK leads to the wall");
            ui.OnlineHostRequested -= host; ui.OnlineJoinRequested -= join; ui.PublicRoomsRequested -= refresh; ui.LanLeaveRequested -= leave; ui.LanHostRequested -= lan; ui.LanJoinRequested -= go;
            // the settings that came with 0.5.4
            bool jet = false, quiet = false; for (int page = 0; page < 3; page++) { SettingsTab(1, page); yield return Wait(.2f); jet |= Says("JETPACK"); yield return Page("friends-settings-move-" + page, () => { }); } Need(jet, "MOVEMENT has the JETPACK row");
            for (int tab = 0; tab < 7 && !quiet; tab++) for (int page = 0; page < 3 && !quiet; page++) { SettingsTab(tab, page); yield return Wait(.15f); if (Says("QUIET FOR VOICES")) { quiet = true; yield return Page("friends-settings-sound", () => { }); } } Need(quiet, "SOUND has QUIET FOR VOICES"); ui.PitFixtureWall(); Home();
        }
        /// <summary>A strip that is torn off: held for a third of a second.</summary>
        static IEnumerator Hold(string name) { var c = Find<ZineControl>(name); Need(c != null, "there is " + name); if (c == null) yield break; yield return Aim(c, false, .06f); yield return Aim(c, true, .8f); yield return Aim(c, false, .06f); yield return Wait(.4f); }
        static System.Collections.Generic.IEnumerable<string> Select1(this char[] all) { foreach (char c in all) yield return c.ToString(); }
        /// <summary>The letters of the wait that are not known yet, as they stand this moment.</summary>
        static string Letters() { var list = (System.Collections.Generic.List<TMPro.TextMeshPro>)typeof(R23VrUI).GetField("waitLetters", Hidden).GetValue(ui); string s = ""; foreach (var t in list) if (t != null) s += t.text; return s; }
    }
}
#endif
