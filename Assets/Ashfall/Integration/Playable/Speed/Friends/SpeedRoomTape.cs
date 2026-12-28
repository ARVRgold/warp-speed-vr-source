#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using System.IO;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Progression;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// MIXTAPE for a room (0.3.0 spec 6.1): the host's headset plays the tape, song after song, and keeps the sheet; everybody has a
    /// copy of it. Between two songs the whole room stands in the lobby in front of the standings while the clock runs down.
    /// </summary>
    public static class SpeedRoomTape
    {
        public enum Step : byte { Off, Break, Cue, Playing }
        const byte Sheet = 1, Off = 2; const double Patience = 90; const int Line_Up = 6;
        static R24LanSession session; static R23PlayableLoop loop; static bool awake;
        static Mixtape tape; static Step step; static double nextAt, cueAt, tryAt, warmAt, homeAt; static int raceId, slammed = -1; static bool booked, paused, going; static R24PlayableMatchRules rules; static string crowned;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { session = null; loop = null; awake = false; tape = null; step = Step.Off; rules = null; crowned = null; slammed = -1; }

        /// <summary>The room is in the middle of a tape (or looks at the last standings).</summary>
        public static bool On { get { return tape != null && SpeedRoom.Live; } }
        public static Mixtape Tape { get { return On ? tape : null; } }
        public static Step Now { get { return On ? step : Step.Off; } }
        public static bool Paused { get { return On && step == Step.Break && paused; } }
        /// <summary>Goes up whenever the sheet changes: the wall draws it again.</summary>
        public static int Stamp { get; private set; }
        /// <summary>Whole seconds until the next song; -1 when nothing counts down.</summary>
        public static int Seconds { get { return !On || step != Step.Break || paused || tape.Over ? -1 : Mathf.Clamp(Mathf.CeilToInt((float)(nextAt - SpeedRoom.Clock)), 0, 99); } }
        static bool SongOn { get { return On && SpeedRoom.Host && (step == Step.Cue || step == Step.Playing) && tape.Next != null && tape.Next.Match; } }
        /// <summary>How many of the band play this match, or -1 when it is no song of a tape. People take their places first.</summary>
        internal static int Band { get { return SongOn ? Mathf.Max(0, Line_Up - 1 - SpeedRoom.Friends) : -1; } }

        internal static void Wake() { if (awake) return; awake = true; SpeedRoom.Heard += Hear; SpeedRoom.Arrived += Welcome; SpeedRoom.Opened += open => { if (!open) Drop(); }; }

        // ---------------------------------------------------------------- the host

        public static bool Begin(Mixtape t)
        {
            if (!SpeedRoom.Live || !SpeedRoom.Host || t == null || t.Songs.Count == 0 || t.Done > 0) return false; foreach (var s in t.Songs) if (!SpeedMixtape.Playable(s)) return false;
            tape = t; t.Alone = false; LineUp(); paused = false; booked = false; rules = null; step = Step.Break; nextAt = SpeedRoom.Clock + 8; Debug.Log("ROOM TAPE " + t.Write()); Tell(); return true;
        }
        /// <summary>Everybody who is here, and the band for the places that are left.</summary>
        static void LineUp()
        {
            var lobby = SpeedRoom.Lobby; for (int i = 0; i < lobby.MemberCount; i++) { var m = lobby.RosterAt(i); if (m != null && !R24LanLobby.IsBotActor(m.Actor) && (tape.Find(m.Actor) != null || tape.Players.Count < Mixtape.MostPlayers)) tape.Join(m.Actor, SpeedRoom.Clean(m.RealName, 14).ToUpperInvariant(), m.Actor == lobby.OwnActor); }
            for (int i = 0; i < Line_Up - 1 - SpeedRoom.Friends; i++) if (tape.Players.Count < Mixtape.MostPlayers) tape.Join(R24LanLobby.BotActorPrefix + i, R26BotRuntime.BandName(i));
        }
        public static void PlayNow() { if (!On || !SpeedRoom.Host || step != Step.Break || tape.Over) return; paused = false; nextAt = SpeedRoom.Clock; }
        public static void Another() { if (On && SpeedRoom.Host && tape.Over) Begin(SpeedMixtape.Shuffle(tape.Songs.Count, Random.Range(1, 1 << 24))); }
        public static void Stop()
        {
            if (!On || !SpeedRoom.Host) return; Debug.Log("ROOM TAPE stopped at song " + (tape.Done + 1)); SpeedRoom.Say(RoomWord.Tour, new[] { Off }); Drop();
        }
        /// <summary>The song did not come to an end: it waits for the host to press play again.</summary>
        static void Pause(string why) { Debug.Log("ROOM TAPE paused: " + why); step = Step.Break; paused = true; rules = null; Tell(); if (why != null && loop != null) loop.UI.SetRoomNotice(why); }

        /// <summary>Once a frame from the session, in a room or not.</summary>
        internal static void Tick(R24LanSession owner, R23PlayableLoop root)
        {
            session = owner; loop = root; if (!On || root == null || !root.Ready) return; var stage = owner.Room.Stage; var lobby = SpeedRoom.Lobby;
            if (step == Step.Playing && tape.Next != null && tape.Next.Match && stage == R26RoomStage.Match && slammed != Stamp) { slammed = Stamp; root.UI.GigSlam("SONG " + (tape.Done + 1) + " OF " + tape.Songs.Count, SpeedMixtape.Kind(tape.Next) + (tape.Worth(tape.Done) > 1 ? ", COUNTS DOUBLE" : ""), true); }
            if (!SpeedRoom.Host || lobby == null) return; double now = SpeedRoom.Clock; bool idle = !owner.Room.Busy && !owner.Room.InTransition;
            if (step == Step.Break) { if (!tape.Over && !paused && now >= nextAt && stage == R26RoomStage.Lobby && idle && !owner.EncoreInProgress && root.Heist == null && root.Pit == null) Cue(now); }
            else if (step == Step.Cue) Start(lobby, stage, idle, now);
            else if (step == Step.Playing) { if (tape.Next.Match) Match(lobby, stage); else Race(lobby); }
            GoHome(lobby, stage);
        }
        static void Cue(double now) { LineUp(); var s = tape.Next; step = Step.Cue; cueAt = now; tryAt = 0; warmAt = -1; booked = going = false; homeAt = -1; rules = s.Match ? SpeedMixtape.RulesFor(s) : null; if (rules != null && SongSeconds > 0f) rules = rules.With("time_limit", SongSeconds); Tell(); }
        static void Start(R24LanLobby lobby, R26RoomStage stage, bool idle, double now)
        {
            if (now - cueAt > Patience) { Pause("The song would not start. Try again"); return; } var s = tape.Next;
            if (!s.Match)
            {
                if (stage != R26RoomStage.Lobby || !idle || now < tryAt) return; tryAt = now + 2; string heading = "MIXTAPE   SONG " + (tape.Done + 1) + " OF " + tape.Songs.Count + (tape.Worth(tape.Done) > 1 ? "   COUNTS DOUBLE" : "");
                if (session.StartEncoreForRoom(SkyjackCourses.Find(s.Id), heading)) { raceId = lobby.Encore.Id; step = Step.Playing; Tell(); } return;
            }
            var map = lobby.SelectedMap; if (stage == R26RoomStage.Starting || stage == R26RoomStage.Match) { if (map != null && map.Rules != null && map.MapId == rules.MapId) { step = Step.Playing; Tell(); } return; }
            if (!idle || now < tryAt) return; if (stage == R26RoomStage.Lobby) { tryAt = now + 3; warmAt = -1; session.RouteRoundRequest(rules); return; }
            // The map is up and everybody is walking around in it: a breath, then the match.
            if (stage == R26RoomStage.FreeRoam && map != null && map.MapId == rules.MapId && lobby.WarmupPlayersPlaced) { if (warmAt < 0) warmAt = now + 1.5; if (now >= warmAt) { tryAt = now + 3; warmAt = -1; session.RouteRoundRequest(rules); } }
        }
        static void Race(R24LanLobby lobby)
        {
            var race = lobby.Encore; if (race == null || race.Id != raceId || race.Aborted) { Pause("The race was stopped"); return; }
            if (race.Ended)
            {
                var raw = new List<KeyValuePair<string, int>>(); foreach (var r in race.Results) { string who = r.Human ? race[r.Slot].Actor : null; if (!r.Human) for (int i = 0; i < Line_Up; i++) if (R26BotRuntime.BandName(i) == r.Name) who = R24LanLobby.BotActorPrefix + i; if (who != null && !r.Departed && r.Place > 0) raw.Add(new KeyValuePair<string, int>(who, r.Place)); }
                homeAt = race.ReturnAt; Book(raw);
            }
        }
        static void Match(R24LanLobby lobby, R26RoomStage stage)
        {
            if (stage == R26RoomStage.Results) { var r = lobby.MatchEndResults; if (r == null) return; var raw = new List<KeyValuePair<string, int>>(); foreach (var row in r.Rows) raw.Add(new KeyValuePair<string, int>(row.Actor, row.Rank)); homeAt = r.EndsAt; Book(raw); } else if (stage == R26RoomStage.Lobby || stage == R26RoomStage.FreeRoam) Pause("The song was stopped");
        }
        static void Book(List<KeyValuePair<string, int>> raw)
        {
            booked = true; var places = new Dictionary<string, int>(); foreach (var p in raw) { if (tape.Find(p.Key) == null) continue; int at = 1; foreach (var q in raw) if (q.Value < p.Value && tape.Find(q.Key) != null) at++; places[p.Key] = at; }
            bool match = tape.Next.Match; tape.Book(places); var said = new System.Text.StringBuilder(); foreach (var p in tape.Table()) said.Append("  ").Append(p.Name).Append(' ').Append(p.Total).Append(" (+").Append(p.Gain).Append(')'); Debug.Log("ROOM TAPE song " + tape.Done + " of " + tape.Songs.Count + ":" + said);
            step = Step.Break; paused = false; nextAt = homeAt + Mixtape.BreakSeconds; if (match) going = true; Tell();
        }
        /// <summary>The results of a match have had their ten seconds: everybody back to the wall, where the sheet hangs.</summary>
        static void GoHome(R24LanLobby lobby, R26RoomStage stage) { if (!going || lobby.EstimatedHostTime < homeAt - .5) return; going = false; if (stage != R26RoomStage.Lobby) session.RouteRoomLobby(); }

        // ---------------------------------------------------------------- everybody

        static byte[] Page() { return SpeedRoom.Pack(w => { w.Write(Sheet); w.Write((byte)step); w.Write(paused); w.Write(nextAt); tape.Save(w); }); }
        static void Tell() { SpeedRoom.Say(RoomWord.Tour, Page()); Show(); }
        static void Welcome(string actor) { if (On && SpeedRoom.Host) { if (step == Step.Break && !tape.Over) { LineUp(); Tell(); } else SpeedRoom.Say(RoomWord.Tour, Page(), actor); } }

        static void Hear(RoomWord word, string from, byte[] data)
        {
            if (word != RoomWord.Tour || SpeedRoom.Host || from != SpeedRoomPlay.HostActor() || data.Length == 0) return; if (data[0] == Off) { Drop(); return; }
            Mixtape t = null; Step s = Step.Off; bool halt = false; double at = 0; bool whole = SpeedRoom.Read(data, r => { if (r.ReadByte() != Sheet) return; s = (Step)r.ReadByte(); halt = r.ReadBoolean(); at = r.ReadDouble(); t = Mixtape.Load(r, SpeedRoom.Me); });
            if (!whole || t == null || s < Step.Break || s > Step.Playing || double.IsNaN(at) || double.IsInfinity(at)) return; foreach (var p in t.Players) p.Name = SpeedRoom.Blocked(p.Id) ? Safety.SafetyRules.BlockedName : SpeedRoom.Clean(p.Name, 14); foreach (var song in t.Songs) if (!SpeedMixtape.Playable(song)) return;
            tape = t; step = s; paused = halt; nextAt = at; Show();
        }

        static int shownDone = -1; static string shownTape;
        /// <summary>What everybody hears and gets when the sheet changes.</summary>
        static void Show()
        {
            Stamp++; string id = tape.Write(); bool fresh = id != shownTape, news = !fresh && tape.Done > shownDone; shownTape = id; shownDone = tape.Done;
            if (fresh && tape.Done == 0) { crowned = null; SpeedVoice.Say("mc_mixtape_1", SpeedVoice.Call); SpeedModifierBus.RaiseSfx("set_change", Vector3.zero, .8f); }
            else if (news && tape.Over && crowned != id) { crowned = id; Crown(); }
            else if (news) { SpeedModifierBus.RaiseSfx("set_change", Vector3.zero, .8f); SpeedVoice.Say(tape.Worth(tape.Done) > 1 ? "mc_mixtape_3" : "mc_mixtape_2", SpeedVoice.Call); }
            if (loop != null) loop.UI.RoomTapeChanged();
        }
        static void Crown()
        {
            var c = tape.Champion; if (c == null) return; ProgressionRuntime.Service.Profile.SetNote("champion", c.You ? "you" : c.Name); TapePlayer me = null; foreach (var p in tape.Players) if (p.You) me = p; bool played = false; if (me != null) foreach (int at in me.Places) played |= at > 0;
            if (played) ProgressionRuntime.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Mode = "mixtape", Finished = true, Laps = tape.Songs.Count, Placement = me.Rank, Win = me.Rank == 1 }); else ProgressionRuntime.Save();
            SpeedVoice.Say("mc_champion", SpeedVoice.Call); SpeedModifierBus.RaiseSfx(c.You ? "night_won" : "crowd_high", Vector3.zero, .9f);
        }
        static void Drop() { bool was = tape != null; tape = null; step = Step.Off; paused = booked = going = false; rules = null; shownTape = null; shownDone = -1; Stamp++; if (was && loop != null) loop.UI.RoomTapeChanged(); }

        /// <summary>Tests: a match of the tape lasts this long instead of four minutes.</summary>
        internal static float SongSeconds;
        /// <summary>One line for logs and tests.</summary>
        public static string State { get { if (!On) return "no tape"; string s = step + (paused ? " paused" : "") + " song " + tape.Done + "/" + tape.Songs.Count + " next " + Seconds + " |"; foreach (var p in tape.Table()) s += " " + p.Name + (p.You ? "*" : "") + "=" + p.Total; return s; } }
    }
}
#endif
