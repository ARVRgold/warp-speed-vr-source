#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Input;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.UI;
using Ashfall.Integration.Playable.UI.Zine;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// Plays a MIXTAPE (0.3.0 spec 6.1): starts every song, reads its result, shows the standings for up to 25 seconds, goes on to the
    /// next one, and crowns somebody at the end. Alone you play it against the five of the band.
    /// </summary>
    public sealed class SpeedMixtape : MonoBehaviour
    {
        public const string You = "player"; const int Band = 5;
        public static SpeedMixtape Active { get; private set; }
        public Mixtape Tape { get; private set; }
        R23PlayableLoop loop; R24PlayableMatchRules rules; SkyjackRun run; SpeedPosters posters; bool seen, waiting; float idle; string quote;
        enum Stage { Cue, Playing, Break }
        Stage stage;

        /// <summary>The standings are up after a match: its own results poster is gone and nothing goes home by itself.</summary>
        internal static bool Holds { get { return Active != null && Active.stage == Stage.Break && Active.run == null; } }
        /// <summary>This match is a song of the tape.</summary>
        internal static void KitChanged(R24PlayableMatchRules old, R24PlayableMatchRules next) { if (Runs(old)) Active.rules = next; }
        internal static bool Runs(R24PlayableMatchRules r) { return Active != null && r != null && ReferenceEquals(Active.rules, r); }
        internal static int Bots { get { return Band; } }
        /// <summary>The standings have the view to themselves: no health, no clock, no START tab under them.</summary>
        internal static bool BoardUp { get { return Active != null && Active.stage == Stage.Break && Active.posters != null; } }
        /// <summary>The standings between two songs are up (tests).</summary>
        public bool Waiting { get { return stage == Stage.Break; } }

        // ---- what can be on it

        /// <summary>Tracks and maps you have; BOOTLEG and the loud rules come with the tape, whatever your level.</summary>
        public static Mixtape Shuffle(int songs, int seed)
        {
            string[] tracks, maps, loud; Shelf(out tracks, out maps, out loud); return Mixtape.Shuffle(seed, songs, tracks, maps, loud);
        }
        public static void Shelf(out string[] tracks, out string[] maps, out string[] loud)
        {
            var t = new List<string>(); foreach (var c in SkyjackCourses.All) if (RaceCareer.Open(c)) t.Add(c.Id); var m = new List<string>(); foreach (var c in R23MapCatalog.AvailableMaps) if (ProgressionRuntime.IsMapUnlocked(c.Id)) m.Add(c.Id); m.Sort(System.StringComparer.Ordinal);
            var l = new List<string>(); foreach (var e in LoudRules.All) if (e.Kind != LoudRules.Kind.TankNight) l.Add(e.Id); tracks = t.ToArray(); maps = m.ToArray(); loud = l.ToArray();
        }
        public static bool Playable(TapeSlot s) { return s != null && (s.Song == TapeSong.Race ? SkyjackCourses.Find(s.Id) != null && SkyjackCourses.Find(s.Id).Installed : R23MapCatalog.Find(s.Id) != null); }
        public static string Kind(TapeSlot s) { if (s.Song == TapeSong.Loud) { var e = LoudRules.Find(s.Loud); return e != null ? e.Name : "LOUD"; } return s.Song == TapeSong.Race ? "RACE" : s.Song == TapeSong.Bootleg ? "BOOTLEG" : "FREE-FOR-ALL"; }
        public static string Place(TapeSlot s, bool brief = false) { if (s.Song == TapeSong.Race) { var c = SkyjackCourses.Find(s.Id); return c == null ? s.Id : !brief || c.Record != 3 ? c.Title : c.Title.Replace("SOUNDHOLE ", "").Replace("GHOST TRAIN ", "").Replace("STATIC ", ""); } var m = R23MapCatalog.Find(s.Id); return m != null ? m.Label.ToUpperInvariant() : s.Id; }
        public static Texture Art(TapeSlot s) { if (s.Song == TapeSong.Race) return WarpArt.Art("tracks", s.Id); if (s.Song == TapeSong.Bootleg) { var b = WarpArt.Art("modes", "bootleg"); if (b != null) return b; } return WarpArt.Map(s.Id); }
        internal static R24PlayableMatchRules RulesFor(TapeSlot s)
        {
            if (s.Song == TapeSong.Bootleg) return R24PlayableMatchRules.ForPreset("bootleg", s.Id).WithCrews(false).With("score_limit", 60).With("time_limit", 240);
            var r = R24PlayableMatchRules.ForPreset("free_for_all", s.Id).With("score_limit", 15).With("time_limit", 240); return s.Song == TapeSong.Loud ? r.With("loud", s.Loud) : r;
        }

        // ---- playing it

        public static bool Play(R23PlayableLoop loop, Mixtape tape)
        {
            if (loop == null || tape == null || tape.Songs.Count == 0 || tape.Done > 0) return false; foreach (var s in tape.Songs) if (!Playable(s)) return false; if (Active != null) Active.Stop();
            var m = new GameObject("MIXTAPE").AddComponent<SpeedMixtape>(); m.transform.SetParent(loop.transform, false); m.loop = loop; m.Tape = tape; tape.Join(You, "YOU", true); for (int i = 0; i < Band; i++) tape.Join("botmove/" + i, R26BotRuntime.BandName(i));
            Active = m; Debug.Log("MIXTAPE " + tape.Write()); SpeedVoice.Say("mc_mixtape_1", SpeedVoice.Call); m.Cue(); return true;
        }
        void Cue()
        {
            var s = Tape.Next; stage = Stage.Playing; seen = false; idle = 0f; run = null; rules = null; if (s.Song == TapeSong.Race) loop.StartRace(Plan(s)); else { rules = RulesFor(s); loop.StartTapeMatch(rules); }
        }
        RacePlan Plan(TapeSlot s) { return new RacePlan { Course = SkyjackCourses.Find(s.Id), Heading = "MIXTAPE   SONG " + (Tape.Done + 1) + " OF " + Tape.Songs.Count + (Tape.Worth(Tape.Done) > 1 ? "   COUNTS DOUBLE" : ""), Done = RaceDone }; }

        void Update()
        {
            if (loop == null) { Stop(); return; } float dt = Time.unscaledDeltaTime;
            if (stage == Stage.Cue) { if (loop.Heist == null && loop.Pit == null && loop.Ready && loop.Lobby.Visible) Cue(); else if ((idle += dt) > 12f) Stop(); return; }
            if (stage == Stage.Break) { if (run == null && !Runs(loop.ActualMatchRules) || !ReferenceEquals(run, null) && run == null) Stop(); return; }
            // Whoever goes home in the middle of a song stops the tape.
            bool on = rules == null ? loop.Heist != null || loop.RaceLoading : loop.TapeMatchOn(rules); if (on) { seen = true; idle = 0f; } else if ((idle += dt) > (seen ? .6f : 15f)) Stop();
        }
        public void Stop() { if (Active == this) Active = null; if (posters != null && SpeedPosters.Current == posters) posters.Close(); posters = null; if (loop != null) loop.UI.RefreshHudBand(); Destroy(gameObject); }
        void OnDestroy() { if (Active == this) Active = null; }

        // ---- results

        void RaceDone(SkyjackRun race)
        {
            if (Active != this || stage != Stage.Playing) return; run = race; var raw = new List<KeyValuePair<string, int>> { new KeyValuePair<string, int>(You, race.Place) }; race.Places(raw); Book(raw);
        }
        /// <summary>A match of the tape showed its own results; the standings take over. False: this was not one of ours.</summary>
        internal static bool MatchDone(R26MatchEndResults results)
        {
            var m = Active; if (m == null || results == null || m.stage != Stage.Playing || m.rules == null || !Runs(m.loop.ActualMatchRules)) return false; var raw = new List<KeyValuePair<string, int>>(); foreach (var r in results.Rows) raw.Add(new KeyValuePair<string, int>(r.Actor, r.Rank)); m.run = null; m.Book(raw); return true;
        }
        /// <summary>Places among the players of the tape: a headliner on the grid takes nobody's points.</summary>
        void Book(List<KeyValuePair<string, int>> raw)
        {
            var known = new List<KeyValuePair<string, int>>(); foreach (var p in raw) { string id = p.Key; if (Tape.Find(id) == null) for (int i = 0; i < Band; i++) if (R26BotRuntime.BandName(i) == id) id = "botmove/" + i; if (Tape.Find(id) != null) known.Add(new KeyValuePair<string, int>(id, p.Value)); }
            var places = new Dictionary<string, int>(); foreach (var p in known) { int at = 1; foreach (var q in known) if (q.Value < p.Value) at++; places[p.Key] = at; }
            var said = new System.Text.StringBuilder(); foreach (var p in places) said.Append(' ').Append(p.Key).Append('=').Append(p.Value); Tape.Book(places); Debug.Log("MIXTAPE song " + Tape.Done + " of " + Tape.Songs.Count + ":" + said); stage = Stage.Break; if (Tape.Over) Crown(); Show();
        }
        void Crown()
        {
            var c = Tape.Champion; var p = ProgressionRuntime.Service.Profile; p.SetNote("champion", c.You ? "you" : c.Name); var me = Tape.Find(You);
            ProgressionRuntime.Award(new ProgressionEvent { Kind = ProgressionEvent.Tape, Mode = "mixtape", Finished = true, Laps = Tape.Songs.Count, Placement = me.Rank, Win = me.Rank == 1 });
        }

        // ---- between two songs

        void Show()
        {
            var cards = new List<SpeedPosters.Card>(); bool over = Tape.Over; string title; var c = Tape.Champion; var me = Tape.Find(You);
            if (!over)
            {
                var s = Tape.Next; bool last = Tape.Worth(Tape.Done) > 1; title = last ? "THE LAST SONG COUNTS DOUBLE" : "SONG " + (Tape.Done + 1) + " OF " + Tape.Songs.Count;
                cards.Add(new SpeedPosters.Card { Title = Kind(s), Kicker = "NEXT SONG", Body = Place(s) + "\n" + Line(s), Tape = ZineTheme.Gold, Art = Art(s), Stamp = last ? "x2" : null });
                cards.Add(new SpeedPosters.Card { Title = "STOP THE TAPE", Body = "Back to the wall. Nobody wins this one", Tape = Color.white });
            }
            else
            {
                title = c.You ? "YOU ARE THE CHAMPION" : c.Name + " TAKES THE TAPE"; cards.Add(new SpeedPosters.Card { Title = "ANOTHER ONE", Body = "A new tape, shuffled\n" + Tape.Songs.Count + " songs", Tape = ZineTheme.Gold, Art = WarpArt.Art("modes", "mixtape") });
                cards.Add(new SpeedPosters.Card { Title = "HOME", Body = c.You ? "Your name is on the wall until the next tape" : c.Name + " is on your wall until the next tape", Tape = Color.white });
            }
            posters = SpeedPosters.Show(loop.Rig, loop.Gameplay, cards, Pick, title, over ? 40f : Mixtape.BreakSeconds, over ? 1 : 0, "sticker_slap", "again");
            loop.UI.RefreshHudBand(); MixtapeBoard.Create(posters.Aside(MixtapeBoard.Width, MixtapeBoard.Height), Tape, Words(Tape)); SpeedModifierBus.RaiseSfx(over ? "crowd_high" : "set_change", Vector3.zero, .8f);
            SpeedVoice.Say(over ? "mc_champion" : Tape.Worth(Tape.Done) > 1 ? "mc_mixtape_3" : "mc_mixtape_2", SpeedVoice.Call); if (over && c.You) SpeedModifierBus.RaiseSfx("night_won", Vector3.zero, 1f);
        }
        /// <summary>What a song is, the long way and (for a race or a loud rule) the short way, in capitals.</summary>
        public static string[] Lines(TapeSlot s) { var e = s.Song == TapeSong.Loud ? LoudRules.Find(s.Loud) : null; string line = Line(s).ToUpperInvariant(); return s.Song == TapeSong.Race ? new[] { line, "THREE LAPS" } : e == null ? new[] { line } : new[] { line, e.Short.ToUpperInvariant() }; }
        public static string Line(TapeSlot s) { if (s.Song == TapeSong.Race) return "Three laps against the band"; if (s.Song == TapeSong.Bootleg) return "One tape. Hold it and fly"; if (s.Song == TapeSong.Loud) { var e = LoudRules.Find(s.Loud); return e != null ? e.Line : ""; } return "First to 15"; }

        /// <summary>Somebody next to you in the table has a word for you.</summary>
        internal static string[] Words(Mixtape tape)
        {
            TapePlayer me = null; foreach (var p in tape.Players) if (p.You) me = p; if (me == null) return null; var table = tape.Table(); int at = table.IndexOf(me); TapePlayer who = null; string line = null;
            foreach (var p in table) if (!p.You && p.Before > me.Before && p.Rank < me.Rank) { who = p; line = "_revenge"; } if (who == null) foreach (var p in table) if (!p.You && p.Before < me.Before && p.Rank > me.Rank) { who = p; line = "_respect"; }
            if (who == null) { who = at > 0 ? table[at - 1] : table.Count > 1 ? table[1] : null; line = at > 0 ? "_grudge" : "_respect"; } if (who == null) return null; string words = SpeedVoice.Words(who.Name.ToLowerInvariant() + line); return words == null ? null : new[] { who.Name, words, who.Name.ToLowerInvariant() + line };
        }
        void Pick(int index)
        {
            if (Active != this || stage != Stage.Break) return; var race = run; bool over = Tape.Over; posters = null; loop.UI.RefreshHudBand();
            if (index == 0 && over) { var again = Shuffle(Tape.Songs.Count, Random.Range(1, 1 << 24)); Tape = again; again.Join(You, "YOU", true); for (int i = 0; i < Band; i++) again.Join("botmove/" + i, R26BotRuntime.BandName(i)); index = 0; over = false; Debug.Log("MIXTAPE " + again.Write()); }
            if (index != 0) { Stop(); if (race != null) race.Leave(null); else loop.ReturnToLobby(); return; }
            if (race == null) { Cue(); return; }
            var s = Tape.Next; run = null; idle = 0f; if (s.Song == TapeSong.Race) { rules = null; seen = false; stage = Stage.Playing; race.Leave(Plan(s)); } else { stage = Stage.Cue; race.Leave(null); }
        }
    }
}
#endif
