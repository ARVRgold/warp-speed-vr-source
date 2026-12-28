#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>
    /// The room and the pages behind the posters (0.3.0 spec 6): the host opens RECORDS and MIXTAPE from the room's board, and while a
    /// tape is on, its inlay card hangs where the flyer was, with the clock to the next song under it.
    /// </summary>
    public sealed partial class R23VrUI
    {
        /// <summary>RECORDS, MIXTAPE, THE RACK or THE PIT is open on the wall of a room. Only while it stands in the lobby, and never over a tape.</summary>
        bool RoomSheetOpen { get { return InRoomUi && room.Stage == R26RoomStage.Lobby && (wallView == WallView.Records || wallView == WallView.Mixtape || wallView == WallView.Rack || PitViews) && !SpeedRoomTape.On; } }
        bool TapeCardUp { get { return SpeedRoomTape.On && InRoomUi && room.Stage == R26RoomStage.Lobby; } }

        /// <summary>The wall, for the scripted player's pictures.</summary>
        internal Transform WallForPictures { get { return zineWall; } }

        /// <summary>The sheet of the room's tape changed, or there is no tape any more.</summary>
        internal void RoomTapeChanged() { wallView = WallView.Wall; if (Page == R23UiPage.Ready && InRoomUi) Build(); }

        void BuildTapeCard(Transform wall, float left, float width, float height)
        {
            var tape = SpeedRoomTape.Tape; float scale = width / MixtapeBoard.Width, cardH = MixtapeBoard.Height * scale, stripH = height - cardH - .02f;
            var card = Child(wall, "Room tape card"); card.localPosition = new Vector3(left + width * .5f, height - cardH * .5f, -.002f); card.localScale = Vector3.one * scale; card.localRotation = Quaternion.Euler(0f, 0f, .5f);
            MixtapeBoard.Create(card, tape, tape.Done > 0 ? SpeedMixtape.Words(tape) : null, true);

            var size = new Vector2(width, stripH); bool host = RoomHost, over = tape.Over; var step = SpeedRoomTape.Now; var strip = Poster("Room tape strip", new Vector3(left + width * .5f, stripH * .5f, 0), size, over ? ZineTheme.Lit(ZineTheme.Pink) : ZineTheme.Lit(ZineTheme.Gold), 303);
            float pad = W(.7f), tabH = Mathf.Min(W(TearDeg), stripH - pad * 2f), tabW = host ? .31f : 0f, chipW = host ? .17f : 0f, right = host ? tabW + chipW + W(1.2f) : 0f, x = pad, clockW = 0f, mid = stripH * .5f;
            if (!over && step == SpeedRoomTape.Step.Break && !SpeedRoomTape.Paused)
            {
                clockW = .15f; var clock = PosterText(strip, size, SpeedRoomTape.Seconds.ToString(), ZineFont.Anton, 4.2f, ZineTheme.Toner, x, mid - Adv(4.2f) * .5f, clockW, TextAlignmentOptions.Top); clock.name = "Tape clock"; clock.gameObject.AddComponent<TapeClock>(); clockW += W(.7f);
            }
            string top, line;
            if (over) { var c = tape.Champion; top = c != null && c.You ? "YOU ARE THE CHAMPION" : (c == null ? "NOBODY" : c.Name) + " TAKES THE TAPE"; line = host ? "SAME ROOM, NEW TAPE?" : "THE HOST DEALS THE NEXT ONE"; }
            else
            {
                var s = tape.Next; bool last = tape.Worth(tape.Done) > 1; top = SpeedMixtape.Kind(s) + ", " + SpeedMixtape.Place(s, true);
                line = step == SpeedRoomTape.Step.Cue ? "SONG " + (tape.Done + 1) + " STARTS" : step == SpeedRoomTape.Step.Playing ? "SONG " + (tape.Done + 1) + " IS ON. YOU ARE IN THE NEXT ONE" : SpeedRoomTape.Paused ? "THE TAPE IS PAUSED" : last ? "THE LAST SONG COUNTS DOUBLE" : tape.Done == 0 ? "FIRST SONG" : "NEXT SONG";
            }
            float tw = size.x - x - clockW - right - pad; PosterFit(strip, size, new[] { line }, ZineFont.BarlowBold, 1.2f, ZineTheme.Toner, x + clockW, mid - (Adv(1.2f) + Adv(2.1f)) * .5f, tw); PosterFit(strip, size, new[] { top }, ZineFont.Anton, 2.1f, ZineTheme.Toner, x + clockW, mid - (Adv(1.2f) + Adv(2.1f)) * .5f + Adv(1.2f), tw);
            if (!host) return; bool rest = step == SpeedRoomTape.Step.Break;
            var stop = Track(ZineChip.Create(strip, over ? "DONE" : "STOP", new Vector2(chipW, tabH), ZineZone.Wall, 360)); stop.name = "Tape stop"; FitCaption(stop, 1.7f, 1.2f); stop.Activated += SpeedRoomTape.Stop; if (!rest) stop.SetInteractable(false, "The song is on"); Place(stop, size, size.x - pad - tabW - W(.7f) - chipW, mid - tabH * .5f, stop.Size);
            var go = Track(ZineTearTab.Create(strip, over ? "ANOTHER ONE" : "PLAY NOW", new Vector2(tabW, tabH), ZineZone.Wall, false, 361)); go.name = "Tape go"; FitCaption(go, 1.9f, 1.2f); go.Activated += delegate { if (over) SpeedRoomTape.Another(); else SpeedRoomTape.PlayNow(); }; if (!rest) go.SetInteractable(false, "The song is on"); Place(go, size, size.x - pad - tabW, mid - tabH * .5f, go.Size);
        }

        /// <summary>The seconds to the next song, on every headset the same.</summary>
        sealed class TapeClock : MonoBehaviour
        {
            TextMeshPro text; int shown = -1;
            void Update() { if (text == null) text = GetComponent<TextMeshPro>(); int s = SpeedRoomTape.Seconds; if (s == shown || s < 0) return; bool tick = shown >= 0 && s <= 3; shown = s; ZineText.Set(text, s.ToString()); if (tick) SpeedModifierBus.RaiseSfx("sticker_slap", Vector3.zero, .35f); }
        }
    }
}
#endif
