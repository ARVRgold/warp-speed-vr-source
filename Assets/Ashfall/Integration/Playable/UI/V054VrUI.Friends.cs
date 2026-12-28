#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Online;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// 0.5.4: everything between the wall and the room flyer hangs on the wall as paper too (playtest of Dec 27, 2026: "a loading window that came up with
    /// the styling from old Open Pop"): PLAY TOGETHER, OPEN ROOMS, the code, the wait, what went wrong, and the same Wi-Fi. The flow behind it is unchanged.
    /// </summary>
    public sealed partial class R23VrUI
    {
        static readonly Color[] CodePapers = { ZineTheme.PaperShown, ZineTheme.Gold, ZineTheme.PaperShown, ZineTheme.Pink, ZineTheme.PaperShown, ZineTheme.Gold };
        readonly List<TextMeshPro> waitLetters = new List<TextMeshPro>(); TextMeshPro waitDots; float waitTurn; int waitAt;

        Transform FriendsPoster(string name, float width, float height, int seed, string heading, string line, out Vector2 size, out float pad, out float inner, out float y)
        {
            title.text = ""; HangSetlist("V054 " + name); size = new Vector2(width, height); pad = W(1.6f); inner = width - pad * 2f; y = pad;
            var p = Poster(name, new Vector3(0, SetlistHeight * .5f + height * .5f, 0), size, ZineTheme.PaperShown, seed);
            PosterFit(p, size, new[] { heading }, ZineFont.Anton, 3.4f, ZineTheme.Toner, pad, y, inner); y += Adv(3.4f);
            if (!string.IsNullOrEmpty(line)) { PosterFit(p, size, new[] { line }, ZineFont.Marker, 1.6f, ZineTheme.Pink, pad, y, inner); y += Adv(1.6f); }
            y += W(.6f); return p;
        }
        ZineChip FriendsChip(Transform p, Vector2 size, string caption, string name, float x, float y, float width, float height, int seed, Action tap, float cap = 1.7f)
        {
            var c = Track(ZineChip.Create(p, caption, new Vector2(width, height), ZineZone.Wall, seed)); c.name = name; FitCaption(c, cap, 1.15f); c.Activated += tap; Place(c, size, x, y, c.Size); return c;
        }
        ZineTearTab FriendsTear(Transform p, Vector2 size, string caption, string name, float x, float y, float width, float height, int seed, Action tap, float cap = 2.2f)
        {
            var c = Track(ZineTearTab.Create(p, caption, new Vector2(width, height), ZineZone.Wall, false, seed)); c.name = name; FitCaption(c, cap, 1.3f); c.Activated += tap; Place(c, size, x, y, c.Size); return c;
        }
        /// <summary>Six scraps of paper with one letter each, as on the room flyer.</summary>
        void CodeScraps(Transform p, Vector2 size, string code, float y, float tileW, float tileH, List<TextMeshPro> keep)
        {
            float gap = W(.5f), left = (size.x - tileW * 6f - gap * 5f) * .5f;
            for (int i = 0; i < 6; i++)
            {
                bool there = i < code.Length; var tile = TornMesh.Attach(p, "Code scrap " + i, TornMesh.Get(new Vector2(tileW, tileH), 520 + i, ZineEdge.Torn, there || keep != null ? CodePapers[i] : ZineTheme.PaperDarkShown), ZineMaterials.World, -.002f, 1);
                tile.transform.localPosition = new Vector3(-size.x * .5f + left + i * (tileW + gap) + tileW * .5f, size.y * .5f - y - tileH * .5f, -.002f); tile.transform.localRotation = Quaternion.Euler(0, 0, (i % 3 - 1) * 2.5f);
                var letter = ZineText.Create(tile.transform, "Letter", there ? code[i].ToString() : keep != null ? "?" : "", ZineFont.Anton, 3.6f, ZineTheme.WallDistance, ZineTheme.Toner, tileW); letter.transform.localPosition = new Vector3(0, 0, -.002f); if (keep != null && !there) keep.Add(letter);
            }
        }

        void BuildFriendsChoice()
        {
            Vector2 size; float pad, inner, y; float big = W(5.4f), low = W(BottomDeg), note = Adv(1.3f), step = big + note + W(1.1f);
            var p = FriendsPoster("Friends", 1.30f, W(1.6f) * 2f + Adv(3.4f) + Adv(1.6f) + W(.6f) + step * 3f + W(.5f) + low, 501, "PLAY TOGETHER", "everybody brings their own headset", out size, out pad, out inner, out y);
            Action<string> say = words => PosterFit(p, size, new[] { words }, ZineFont.BarlowSemiBold, 1.3f, ZineTheme.Toner, pad, y + big + W(.15f), inner);
            FriendsTear(p, size, "MAKE A ROOM", "Friends host", pad, y, inner, big, 502, MakeFriendRoom, 2.6f); say("You pick what the room plays. Friends find you on the list."); y += step;
            FriendsChip(p, size, "FIND A ROOM", "Friends find", pad, y, inner, big, 503, OpenPublicRooms, 2.4f); say("Every room that is open right now. No code needed."); y += step;
            FriendsChip(p, size, "JOIN WITH A CODE", "Friends code", pad, y, inner, big, 504, delegate { friendsKeypad = true; friendCode = ""; Build(); }, 2.4f); say("Six letters from your friend, for private rooms."); y += step + W(.5f);
            FriendsChip(p, size, "BACK", "Friends back", pad, y, inner * .34f, low, 505, delegate { friendsOpen = false; Build(); });
            FriendsChip(p, size, "SAME WI-FI, NO INTERNET", "Friends other", pad + inner * .38f, y, inner * .62f, low, 506, delegate { friendsOther = true; Build(); }, 1.4f);
        }

        void BuildFriendsKeypad()
        {
            Vector2 size; float pad, inner, y; var p = FriendsPoster("Friends code", 1.44f, SetlistHeight, 511, "TYPE THE CODE", "", out size, out pad, out inner, out y);
            string typed = R25FriendsFlow.Normalize(friendCode); float tileH = W(4.6f); CodeScraps(p, size, typed, y, W(4.6f), tileH, null); y += tileH + W(1.0f);
            float low = W(BottomDeg), gap = W(.5f), keyW = (inner - gap * 4f) / 5f, keyH = (size.y - pad - low - W(1.0f) - y - gap * 3f) / 4f;
            for (int i = 0; i < R25FriendsFlow.Keys.Length; i++) { string key = R25FriendsFlow.Keys.Substring(i, 1); FriendsChip(p, size, key, "Key " + key, pad + i % 5 * (keyW + gap), y + i / 5 * (keyH + gap), keyW, keyH, 530 + i, delegate { FriendKey(key); }, 2.6f); }
            y = size.y - pad - low; float third = (inner - gap * 2f) / 3f;
            FriendsChip(p, size, "BACK", "Friends back", pad, y, third, low, 512, FriendsBack); var clear = FriendsChip(p, size, "START OVER", "Key CLEAR", pad + third + gap, y, third, low, 513, delegate { FriendKey("CLEAR"); }); var del = FriendsChip(p, size, "ONE BACK", "Key DEL", pad + (third + gap) * 2f, y, third, low, 514, delegate { FriendKey("DEL"); });
            if (typed.Length == 0) { clear.SetInteractable(false); del.SetInteractable(false); }
        }

        /// <summary>The wait: the six letters of the room are still being drawn; whoever joins sees the code they typed.</summary>
        void BuildFriendsWaiting(string heading, string line, string code, Action cancel)
        {
            waitLetters.Clear(); waitTurn = 0f; waitAt = 0; Vector2 size; float pad, inner, y; float tile = W(5.4f), low = W(TearDeg);
            var p = FriendsPoster("Friends wait", 1.24f, W(1.6f) * 2f + Adv(3.4f) + Adv(1.6f) + W(.6f) + tile + W(1.4f) + Adv(1.5f) + W(1.0f) + low, 541, heading, line, out size, out pad, out inner, out y);
            CodeScraps(p, size, code, y, W(4.9f), tile, waitLetters); y += tile + W(1.4f);
            waitDots = PosterText(p, size, "One moment...", ZineFont.BarlowSemiBold, 1.5f, ZineTheme.Toner, pad, y, inner); y += Adv(1.5f) + W(1.0f);
            FriendsChip(p, size, "CANCEL", "Friends cancel", pad + inner * .25f, y, inner * .5f, low, 542, cancel);
        }
        void StepFriendsWaiting()
        {
            if (waitDots == null) return; float now = Time.unscaledTime; ZineText.Set(waitDots, "One moment" + new string('.', 1 + (int)(now * 2f) % 3)); if (now < waitTurn || waitLetters.Count == 0) return; waitTurn = now + .11f; waitAt = (waitAt + 1) % waitLetters.Count;
            var t = waitLetters[waitAt]; if (t != null) ZineText.Set(t, R25FriendsFlow.Keys[UnityEngine.Random.Range(0, R25FriendsFlow.Keys.Length)].ToString());
        }

        void BuildFriendsError()
        {
            string words = R25FriendsFlow.Error(onlineUiReason).Replace('\n', ' '); bool final = words.Contains("not set up") || words.Contains("newest version"); Vector2 size; float pad, inner, y; float text = W(6.4f), low = W(TearDeg);
            var p = FriendsPoster("Friends error", 1.24f, W(1.6f) * 2f + Adv(3.4f) + Adv(1.6f) + W(.6f) + text + W(1.0f) + low, 551, "THAT DID NOT WORK", "nothing is broken, promise", out size, out pad, out inner, out y);
            PosterWrap(p, size, words, ZineFont.BarlowSemiBold, 1.8f, ZineTheme.Toner, pad, y, inner, text); y += text + W(1.0f);
            FriendsChip(p, size, "BACK", "Friends back", pad, y, final ? inner : inner * .34f, low, 552, FriendsBack); if (final) return;
            FriendsTear(p, size, "TRY AGAIN", "Friends again", pad + inner * .38f, y, inner * .62f, low, 553, delegate { RequestLanLeave(); if (friendHost) MakeFriendRoom(); else { friendsKeypad = true; friendCode = ""; Build(); } });
        }

        void BuildFriendsRooms()
        {
            const int rows = 4; int pages = Math.Max(1, (publicRooms.Length + rows - 1) / rows); publicRoomPage = Mathf.Clamp(publicRoomPage, 0, pages - 1); Vector2 size; float pad, inner, y;
            var p = FriendsPoster("Friends rooms", 1.70f, SetlistHeight, 561, "OPEN ROOMS", publicRooms.Length == 0 ? "" : "tap JOIN, no code needed", out size, out pad, out inner, out y); float low = W(BottomDeg), bottom = size.y - pad - low;
            if (publicRooms.Length == 0)
            {
                bool failed = publicRoomsState == RoomListState.Failed, ready = publicRoomsState == RoomListState.Ready; PosterWrap(p, size, failed ? publicRoomsError.Length > 0 ? publicRoomsError : "The room list does not answer. Is the headset online?" : ready ? "Nobody is playing right now." : "Looking for rooms...", ZineFont.BarlowSemiBold, 2.0f, failed ? ZineTheme.Enemy : ZineTheme.Toner, pad, y + W(2f), inner, W(6f));
                if (ready) PosterFit(p, size, new[] { "Make one, and your friends find it here." }, ZineFont.Marker, 1.7f, ZineTheme.Pink, pad, y + W(8.4f), inner);
            }
            else
            {
                float gap = W(.6f), rowH = (bottom - W(1.0f) - y - gap * (rows - 1)) / rows, joinW = W(8.6f), mapX = inner * .365f, countX = inner * .615f, chipH = Mathf.Min(rowH - W(.6f), W(TargetDeg + .4f));
                for (int slot = 0; slot < rows; slot++)
                {
                    int index = publicRoomPage * rows + slot; if (index >= publicRooms.Length) break; var room = publicRooms[index]; float ry = y + slot * (rowH + gap), mid = ry + rowH * .5f; var ink = room.Full ? ZineTheme.Gaffer : ZineTheme.Toner;
                    var strip = TornMesh.Attach(p, "Room strip " + slot, TornMesh.Get(new Vector2(inner, rowH), 562 + slot, ZineEdge.Tape, ZineTheme.PaperDarkShown), ZineMaterials.World, -.0015f, 1); strip.transform.localPosition = new Vector3(0, size.y * .5f - mid, -.0015f);
                    PosterFit(p, size, new[] { Clean(room.Name, 24).ToUpperInvariant() }, ZineFont.Anton, 2.1f, ink, pad + W(1f), mid - W(1.26f), mapX - W(1.6f)); PosterFit(p, size, new[] { PlaceLabel(room.MapId).ToUpperInvariant() }, ZineFont.BarlowBold, 1.5f, ink, pad + mapX, mid - W(.9f), countX - mapX - W(.6f));
                    PosterFit(p, size, new[] { room.Players + " / " + room.MaxPlayers + (room.MatchRunning ? " · LIVE" : "") }, ZineFont.BarlowBold, 1.5f, room.MatchRunning ? ZineTheme.Pink : ink, pad + countX, mid - W(.9f), inner - countX - joinW - W(1.2f));
                    var join = FriendsChip(p, size, room.Full ? "FULL" : "JOIN", "Join room " + slot, pad + inner - joinW - W(.5f), mid - chipH * .5f, joinW, chipH, 570 + slot, delegate { JoinPublicRoom(room); }, 1.9f); if (room.Full) join.SetInteractable(false);
                }
            }
            float quarter = (inner - W(.6f) * 3f) / 4f, stepX = quarter + W(.6f); FriendsChip(p, size, "BACK", "Friends back", pad, bottom, quarter, low, 580, delegate { friendsBrowse = false; Build(); });
            if (pages > 1) { var before = FriendsChip(p, size, "BEFORE", "Rooms before", pad + stepX, bottom, quarter, low, 581, delegate { publicRoomPage--; Build(); }); if (publicRoomPage == 0) before.SetInteractable(false); var after = FriendsChip(p, size, "MORE", "Rooms more", pad + stepX * 2f, bottom, quarter, low, 582, delegate { publicRoomPage++; Build(); }); if (publicRoomPage >= pages - 1) after.SetInteractable(false); }
            if (publicRooms.Length == 0) FriendsTear(p, size, "MAKE A ROOM", "Friends host", pad + stepX, bottom, quarter * 2f + W(.6f), low, 583, delegate { friendsBrowse = false; MakeFriendRoom(); }, 1.9f);
            FriendsChip(p, size, "LOOK AGAIN", "Rooms refresh", pad + stepX * 3f, bottom, quarter, low, 584, RequestPublicRooms);
        }

        void BuildFriendsWifi()
        {
            if (lanState == R24LanLobbyState.Connecting) { BuildFriendsWaiting("CONNECTING", "same Wi-Fi", "", FriendsBack); return; } Vector2 size; float pad, inner, y; float low = W(BottomDeg);
            if (enteringLanAddress)
            {
                var a = FriendsPoster("Friends address", 1.10f, SetlistHeight, 591, "WHERE IS THE HOST?", "it is on the host's room page", out size, out pad, out inner, out y); PosterFit(a, size, new[] { joinAddress.Length == 0 ? "192.168. ..." : joinAddress }, ZineFont.Anton, 2.8f, joinAddress.Length == 0 ? ZineTheme.Silver : ZineTheme.Toner, pad, y, inner); y += Adv(2.8f) + W(.5f);
                string[] keys = { "1", "2", "3", "4", "5", "6", "7", "8", "9", ".", "0", "DEL" }; float gap = W(.5f), keyW = (inner - gap * 2f) / 3f, keyH = (size.y - pad - low - W(1.0f) - y - gap * 3f) / 4f;
                for (int i = 0; i < keys.Length; i++) { string key = keys[i]; FriendsChip(a, size, key == "DEL" ? "ONE BACK" : key, "Key " + key, pad + i % 3 * (keyW + gap), y + i / 3 * (keyH + gap), keyW, keyH, 592 + i, delegate { if (key == "DEL") { if (joinAddress.Length > 0) joinAddress = joinAddress.Substring(0, joinAddress.Length - 1); } else if (joinAddress.Length < 15) joinAddress += key; Build(); }, key == "DEL" ? 1.6f : 2.4f); }
                y = size.y - pad - low; FriendsChip(a, size, "BACK", "Friends back", pad, y, inner * .36f, low, 605, delegate { enteringLanAddress = false; Build(); }); var go = FriendsTear(a, size, "CONNECT", "Friends connect", pad + inner * .4f, y, inner * .6f, low, 606, delegate { enteringLanAddress = false; RequestLanJoin(joinAddress); Build(); }, 1.9f); if (!R24LanPeer.IsAddress(joinAddress)) go.SetInteractable(false); return;
            }
            float big = W(5.4f), text = W(5.2f); string news = lanStatus.Length > 0 && lanStatus != "Not connected" ? lanStatus : ""; var p = FriendsPoster("Friends wifi", 1.24f, W(1.6f) * 2f + Adv(3.4f) + Adv(1.6f) + W(.6f) + text + (big + W(1f)) * 2f + low, 611, "SAME WI-FI", "no internet, no codes", out size, out pad, out inner, out y);
            PosterWrap(p, size, news.Length > 0 ? news : "All headsets on one Wi-Fi. One of you hosts, the others type the number from the host's room page.", ZineFont.BarlowSemiBold, 1.5f, news.Length > 0 ? ZineTheme.Enemy : ZineTheme.Toner, pad, y, inner, text - W(.6f)); y += text;
            FriendsTear(p, size, "HOST HERE", "Friends host wifi", pad, y, inner, big, 612, RequestLanHost, 2.4f); y += big + W(1f); FriendsChip(p, size, "TYPE THE NUMBER", "Friends address", pad, y, inner, big, 613, delegate { enteringLanAddress = true; Build(); }, 2.2f); y += big + W(1f); FriendsChip(p, size, "BACK", "Friends back", pad, y, inner * .4f, low, 614, FriendsBack);
        }
    }
}
#endif
