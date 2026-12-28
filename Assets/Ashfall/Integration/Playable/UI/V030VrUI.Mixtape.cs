#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.UI
{
    /// <summary>MIXTAPE (0.3.0 spec 6.1): the inlay on the left, the songs on the right. Shuffle it, or tap a song to swap it.</summary>
    public sealed partial class R23VrUI
    {
        Mixtape tapeShown;
        public event Action<Mixtape> TapeRequested;
        /// <summary>The tape on the table (captures and tests).</summary>
        public Mixtape TapeShown { get { return tapeShown; } }
        public void OpenMixtape(Mixtape tape = null) { if (tape != null) tapeShown = tape; if (Page != R23UiPage.Ready) SetPage(R23UiPage.Ready); ShowWall(WallView.Mixtape); }

        /// <summary>The last tape you played, if every song on it is still there; otherwise a fresh one.</summary>
        void PickUpTape()
        {
            string note = ProgressionRuntime.Service.Profile.Note("tape"); var kept = tapeShown ?? Mixtape.Read(note); if (kept != null && kept.Done == 0 && TapePlays(kept)) { tapeShown = kept; return; } tapeShown = SpeedMixtape.Shuffle(kept != null && kept.Songs.Count >= 5 ? 5 : 3, TapeSeed());
        }
        static int TapeSeed() { return UnityEngine.Random.Range(1, 1 << 24); }
        static bool TapePlays(Mixtape t) { foreach (var s in t.Songs) if (!SpeedMixtape.Playable(s)) return false; return true; }

        void BuildMixtapeSheet()
        {
            title.text = ""; HangSetlist("V030 mixtape", SheetDrop); PickUpTape();
            var size = new Vector2(RecordsWidth, RecordsHeight); var sheet = Poster("Mixtape sheet", new Vector3(0, RecordsHeight * .5f, 0), size, ZineTheme.PaperShown, 551); int songs = tapeShown.Songs.Count;
            float pad = SetlistPad, y = pad, left = .60f, chipH = W(BottomDeg), gap = W(.6f), bottom = size.y - pad - chipH;

            // The inlay.
            PosterText(sheet, size, "MIXTAPE", ZineFont.Anton, 2.9f, ZineTheme.Toner, pad, y, left); y += Adv(2.9f) + W(.2f);
            float under = Adv(1.3f) * 3f + chipH * 2f + gap + W(3.8f), art = bottom - W(1.0f) - y - under; ArtStrip(sheet, size, WarpArt.Art("modes", "mixtape"), pad, y, new Vector2(left, art), "MIXTAPE", 552);
            string champion = ProgressionRuntime.Service.Profile.Note("champion"); if (!string.IsNullOrEmpty(champion)) NameScrap(sheet, size, new[] { champion == "you" ? "Champion: you" : "Champion: " + champion }, pad + left * .5f, y + art - W(.3f), left - W(.6f), 553, -1.8f, ZineFont.Marker); y += art + W(1.3f);
            foreach (var line in new[] { "RACES AND FIGHTS ON ONE TAPE", "10 POINTS FOR 1ST, 8 FOR 2ND", "THE LAST SONG COUNTS DOUBLE" }) { PosterFit(sheet, size, new[] { line }, ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, pad, y, left); y += Adv(1.3f); } y += W(1.4f);
            float half = (left - gap) * .5f;
            for (int k = 0; k < 2; k++) { int n = k == 0 ? 3 : 5; var c = Track(ZineChip.Create(sheet, n + " SONGS", new Vector2(half, chipH), ZineZone.Wall, 554 + k)); FitCaption(c); c.SetChosen(songs == n); c.Activated += delegate { SetTape(SpeedMixtape.Shuffle(n, TapeSeed())); }; Place(c, size, pad + k * (half + gap), y, c.Size); } y += chipH + gap;
            var mix = Track(ZineTearTab.Create(sheet, "SHUFFLE", new Vector2(left, chipH), ZineZone.Wall, false, 556)); mix.Activated += delegate { SetTape(SpeedMixtape.Shuffle(songs, TapeSeed())); }; Place(mix, size, pad, y, mix.Size);

            // The songs.
            float x = pad + left + W(1.5f), w = size.x - x - pad, top = pad + W(.2f), rowGap = W(.6f), room = bottom - W(1.0f) - top, rowH = Mathf.Min(.36f, (room - rowGap * (songs - 1)) / songs); top += (room - rowH * songs - rowGap * (songs - 1)) * .5f;
            for (int i = 0; i < songs; i++) SongRow(sheet, size, i, x, top + i * (rowH + rowGap), w, rowH);

            var back = Track(ZineChip.Create(sheet, "BACK", new Vector2(half, chipH), ZineZone.Wall, 557)); back.Activated += WallHome; Place(back, size, pad, bottom, back.Size);
            var play = Track(ZineTearTab.Create(sheet, "PLAY THE TAPE", new Vector2(.74f, chipH), ZineZone.Wall, false, 558)); play.name = "Tear tab PLAY TAPE"; FitCaption(play, 1.7f, 1.2f);
            play.Activated += delegate { var tape = Mixtape.Read(tapeShown.Write()); if (tape == null || TapeRequested == null) return; ProgressionRuntime.Service.Profile.SetNote("tape", tape.Write()); ProgressionRuntime.Save(); tapeShown = null; wallView = WallView.Wall; TapeRequested(tape); };
            if (TapeRequested == null || InRoomUi && !RoomHost) play.SetInteractable(false, InRoomUi ? "The host deals the tape" : ""); Place(play, size, size.x - pad - .74f, bottom, play.Size);
            PosterFit(sheet, size, InRoomUi ? new[] { "THE WHOLE ROOM PLAYS IT, ABOUT " + (songs == 3 ? 14 : 23) + " MINUTES", "THE WHOLE ROOM PLAYS IT" } : new[] { "YOU AGAINST THE BAND, ABOUT " + (songs == 3 ? 12 : 20) + " MINUTES", "YOU AND THE BAND, " + (songs == 3 ? 12 : 20) + " MIN" }, ZineFont.BarlowBold, 1.3f, ZineTheme.Toner, x, bottom + W(1.1f), w - .80f);
            LayerHomeWall();
        }
        void SetTape(Mixtape t) { tapeShown = t; Build(); }

        void SongRow(Transform sheet, Vector2 size, int index, float x, float y, float w, float h)
        {
            var s = tapeShown.Songs[index]; bool last = tapeShown.Worth(index) > 1; float m = W(.45f), number = W(2.6f), artH = h - m * 2f, artW = Mathf.Min(artH * 1.5f, .42f), chip = Mathf.Max(W(3.1f), Mathf.Min(artH * .56f, W(3.8f)));
            var strip = TornMesh.Attach(sheet, "Song strip", TornMesh.Get(new Vector2(w, h), 561 + index, ZineEdge.Torn, last ? ZineTheme.Lit(ZineTheme.Gold) : ZineTheme.PaperDarkShown), ZineMaterials.World, -.0015f, 1); strip.transform.localPosition = new Vector3(-size.x * .5f + x + w * .5f, size.y * .5f - y - h * .5f, -.0015f);
            PosterText(sheet, size, (index + 1).ToString(), ZineFont.Anton, 2.4f, ZineTheme.Toner, x + W(.7f), y + h * .5f - W(1.3f), number); float ax = x + number, tx = ax + artW + W(.9f), tw = x + w - m - tx;
            ArtStrip(sheet, size, SpeedMixtape.Art(s), ax, y + m, new Vector2(artW, artH), SpeedMixtape.Kind(s), 566 + index);
            float each = (tw - W(.6f)) * .5f, cy = y + h - m - chip, text = cy - y - m;
            var what = Track(ZineChip.Create(sheet, SpeedMixtape.Kind(s), new Vector2(each, chip), ZineZone.Wall, 571 + index)); what.name = "Song kind " + index; FitCaption(what, 1.5f, 1.05f); what.Activated += delegate { Swap(index, true); }; Place(what, size, tx, cy, what.Size);
            var where = Track(ZineChip.Create(sheet, SpeedMixtape.Place(s, true), new Vector2(each, chip), ZineZone.Wall, 576 + index)); where.name = "Song place " + index; FitCaption(where, 1.5f, 1.05f); where.Activated += delegate { Swap(index, false); }; Place(where, size, tx + each + W(.6f), cy, where.Size);
            float cap = Mathf.Min(1.45f, text / ZineTheme.Deg(1.35f, ZineTheme.WallDistance)); if (cap >= .95f) PosterFit(sheet, size, SpeedMixtape.Lines(s), ZineFont.BarlowBold, cap, ZineTheme.Toner, tx, y + m, last ? tw - W(7.4f) : tw);
            if (last) { var stamp = ZineStamp.Create(sheet, "DOUBLE", ZineZone.Wall, 1.35f, 581, ZineTheme.Enemy); stamp.transform.localPosition = new Vector3(-size.x * .5f + x + w - W(3.9f), size.y * .5f - y - m - W(.9f), -.008f); stamp.transform.localRotation = Quaternion.Euler(0, 0, -5f); }
        }

        /// <summary>Tap the song: race, bootleg, every loud rule, a plain free for all. Tap the place: the next one you have.</summary>
        void Swap(int index, bool kind)
        {
            string[] tracks, maps, loud; SpeedMixtape.Shelf(out tracks, out maps, out loud); var s = tapeShown.Songs[index]; TapeSlot next;
            if (!kind) { var from = s.Match ? maps : tracks; if (from.Length == 0) return; next = new TapeSlot(s.Song, from[(Array.IndexOf(from, s.Id) + 1) % from.Length], s.Loud); }
            else
            {
                var all = new List<TapeSlot>(); if (tracks.Length > 0) all.Add(new TapeSlot(TapeSong.Race, s.Match ? tracks[index % tracks.Length] : s.Id)); if (maps.Length > 0) { string map = s.Match ? s.Id : maps[index % maps.Length]; all.Add(new TapeSlot(TapeSong.Bootleg, map)); foreach (var l in loud) all.Add(new TapeSlot(TapeSong.Loud, map, l)); all.Add(new TapeSlot(TapeSong.Fight, map)); }
                int at = all.FindIndex(o => o.Song == s.Song && o.Loud == s.Loud); if (all.Count == 0) return; next = all[(at + 1) % all.Count];
            }
            tapeShown.Songs[index] = next; Build();
        }
    }
}
#endif
