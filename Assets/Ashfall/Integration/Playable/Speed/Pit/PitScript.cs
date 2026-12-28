#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What a room gives back to the player. Floors 1 to 3 have none of it before the finale; floor 4 hands them out one by one.</summary>
    [Flags] internal enum PitPowers { None = 0, Climb = 1, Jet = 2, Glide = 4, Build = 8, All = 15, /* the world tour */ Swim = 16, Float = 32, Dragon = 128 /* floor 8 */, Hook = 256 /* floor 9 */, Every = 511 }

    /// <summary>
    /// What happens on a floor, room by room, written as a story. The host runs it; whatever it says or changes goes through Tell, which does the same on every machine.
    /// A room is a beat: when everybody is down, its beat starts again with what each player carried when it began.
    /// </summary>
    internal abstract partial class PitScript
    {
        internal PitRun Run; internal abstract string Slug { get; } /// <summary>Whose rooms (the test yard borrows them).</summary>
        internal virtual string Floor { get { return Slug; } } internal virtual string Tunes { get { return Floor; } } /// <summary>A song in four parts beside the floor's own music ("take-it-back").</summary>
        internal virtual string Song { get { return ""; } } internal abstract string Title { get; } internal abstract string[] Cast { get; } internal virtual string[] Things { get { return Array.Empty<string>(); } } internal virtual float ParMinutes { get { return 12f; } } internal virtual int Number { get { return 1; } }
        internal sealed class Beat { public string Room, Name; public Func<IEnumerator> Play; public bool Runs; } // Runs: goes on from the beat before, no checkpoint of its own
        protected abstract Beat[] Write(); Beat[] beats; internal Beat[] Beats { get { return beats ?? (beats = Write()); } }
        protected static Beat B(string room, string name, Func<IEnumerator> play, bool runs = false) { return new Beat { Room = room, Name = name, Play = play, Runs = runs }; }

        internal int At, Check, RoomNow = -1, Deaths, DeathsHere, Picks; internal float Seconds, BeatSeconds; internal int Bound = -1; internal bool Done, Wiped, Started; /// <summary>Everybody should go there now (-1: nowhere).</summary>
        float wipe; readonly PitThread thread = new PitThread(); protected float Dt; float heatHeld = -1f; internal readonly List<string> Log = new List<string>(); internal Action<int> Checked; internal Action Finished; internal Action<string, int, int, Vector3, string> Performed;
        protected System.Random Dice = new System.Random(5);

        /// <summary>Before anything is loaded: what the trip says about tonight (THE AFTERPARTY reads its line-up out of it).</summary>
        internal virtual void Brought(PitTrip trip) { }
        /// <summary>Host: everybody has been down for so many seconds. true: the room starts again (every floor); false: the script has an end of its own.</summary>
        protected virtual bool AllDown(float seconds) { return seconds > (Run.Quiet ? .2f : 2.6f); }

        // ---------------------------------------------------------------- the host's clock

        internal void Begin(int beat) { Started = true; Check = At = Mathf.Clamp(beat, 0, Beats.Length - 1); while (Check > 0 && Beats[Check].Runs) { Check--; } At = Check; Tell("back", At); thread.Start(Main()); }
        /// <summary>A friend's machine: only the clock runs; the story comes from the host.</summary>
        internal void Follow(float dt) { if (Started && !Done) Seconds += dt; }
        /// <summary>Everybody waits in front of the first room of a beat until the story begins.</summary>
        internal void Wait(int beat) { At = Mathf.Clamp(beat, 0, Beats.Length - 1); int room = Index(Beats[At].Room); RoomNow = room; foreach (var body in Run.Bodies) if (body.Owned) PlaceAtStart(body, room); }
        /// <summary>Tests that bring their own foes: the script stands still.</summary>
        internal void Hold() { thread.Clear(); wipe = 0f; }
        /// <summary>The pause menu's RESTART: this room again.</summary>
        internal void Restart() { if (!Started || Done) return; At = Check; Tell("back", At); thread.Start(Main()); }
        IEnumerator Main()
        {
            for (; At < Beats.Length; At++) { BeatSeconds = 0f; heatHeld = -1f; Note("beat " + Beats[At].Room + " " + Beats[At].Name); yield return Beats[At].Play(); Note("done " + Beats[At].Room + " in " + BeatSeconds.ToString("0")); }
            Tell("done");
        }
        internal void Step(float dt)
        {
            if (!Started || Done) return; Dt = dt; Seconds += dt; BeatSeconds += dt; bool any = false, up = false; foreach (var b in Run.Bodies) if (b.Here) { any = true; up |= !b.Down; }
            if (any && !up) { wipe += dt; if (AllDown(wipe)) { wipe = 0f; Deaths++; DeathsHere++; At = Check; Tell("back", At); thread.Start(Main()); } return; } wipe = 0f; thread.Step(dt); StepWaits(dt);
            float hot = heatHeld >= 0f ? heatHeld : Mathf.Clamp01(Run.Alive * .16f); if (Run.Score != null) Run.Score.Heat = hot;
        }
        /// <summary>Every machine, every frame: things a room does by itself.</summary>
        internal virtual void Frame(float dt) { Drums?.Step(Me, dt); foreach (var p in props.Values) { if (p.Rig == null) continue; p.Rig.Step(dt, 0f, false); } }
        /// <summary>Who hurt you how much: for tuning.</summary>
        internal readonly Dictionary<string, float> Pain = new Dictionary<string, float>(StringComparer.Ordinal); internal void Blamed(string who, float damage) { who = who ?? "room"; float sum; Pain.TryGetValue(who, out sum); Pain[who] = sum + damage; }
        /// <summary>For the test pilot: a place it should walk to now (a switch, a seat, a way through).</summary>
        internal virtual Vector3? PilotGoal(PitBody b) { return Errand; }
        /// <summary>For the test players: this one before everything else that lies around.</summary>
        internal virtual bool First(PitItem i) { return false; }
        /// <summary>Where to go in this room now (host sets it, every machine knows it): the test players walk there, and arrows on the floor lead whoever is still looking after a while.</summary>
        protected internal Vector3? Errand { get { return errand; } protected set { if (value.HasValue == errand.HasValue && (!value.HasValue || (value.Value - errand.Value).sqrMagnitude < .09f)) return; if (Run.Net == null || Run.Host) Tell("errand", value.HasValue ? 1 : 0, 0, value ?? Vector3.zero); } } Vector3? errand; internal float ErrandAt;
        /// <summary>For the test pilot: go there although a foe is alive (up on the desk when the shark comes). null: as you like.</summary>
        internal virtual Vector3? PilotMust(PitBody b) { return null; } /// <summary>For the test pilot: keep your eyes on this.</summary>
        internal virtual Vector3? PilotLook(PitBody b) { return null; }
        void Note(string s) { Log.Add(Seconds.ToString("0") + " " + s); }

        // ---------------------------------------------------------------- words that go round

        protected internal void Tell(string word, int a = 0, int b = 0, Vector3 v = default(Vector3), string text = "") { Perform(word, a, b, v, text); Run.Net?.Tell(word, a, b, v, text); }
        /// <summary>Runs on every machine.</summary>
        internal virtual void Perform(string word, int a, int b, Vector3 v, string text)
        {
            switch (word)
            {
                case "back": Started = true; Reset(a); break;
                case "check": if (a > 0 && a != Check) DeathsHere = 0; Check = At = a; foreach (var body in Run.Bodies) if (body.Owned) { if (body.Down) { body.Rise(60f); if (RoomNow >= 0 && Run.Floor.RoomAt(body.Feet) != RoomNow) PlaceAtStart(body, RoomNow); /* the door is shut: not left behind it */ } body.Save(); } Checked?.Invoke(a); break;
                case "room": RoomNow = a; Bound = -1; Run.GunsRest = false; if (Slick != null) Debug.Log("PIT no climbing in " + Here + ": " + Slick); break;
                case "rule": Run.GunsRest = a != 0; break;
                case "bound": Bound = a; break;
                case "errand": errand = a != 0 ? v : (Vector3?)null; ErrandAt = Run.Clock; break;
                case "door": Run.Floor.SetDoor(Run.Floor.Doors[a], b != 0, Run); break;
                case "cue": Run.Score?.Cue(text, a != 0); break;
                case "song": Run.Score?.Song(a, b); break;
                case "sting": Run.Score?.Sting(text, Run.Sound, v.x > 0f ? v.x : 1.6f); break;
                case "sound": Run.Sound?.Play(text, v, a > 0 ? a / 100f : 1f); break;
                case "hush": if (Run.Score != null) Run.Score.Quiet = a != 0; if (Run.Sound != null) Run.Sound.Muffled = b != 0; break;
                case "item": { int cut = text.LastIndexOf('|'); Run.Items.Make(a, text.Substring(0, cut), v, float.Parse(text.Substring(cut + 1), System.Globalization.CultureInfo.InvariantCulture), b == 1, b == 2); break; }
                case "put": Put(text, v, a); break;
                case "act": { Prop p; int cut = text.IndexOf('|'); if (props.TryGetValue(text.Substring(0, cut), out p)) { p.Rig?.Play(text.Substring(cut + 1), a > 0 ? a / 100f : 1f, b != 0); p.Acted?.Invoke(text.Substring(cut + 1)); } break; }
                case "take": Remove(text); break;
                case "kit": { Prop p; Unplay(); if (a != 0 && props.TryGetValue(text, out p)) { p.Rig?.Release(); Drums = new PitDrums(Run, p.Rig, p.At, p.Yaw); kitName = text; Drums.Hit = (i, hard) => Request("drum", i, new Vector3(hard, Me == null ? 0 : Me.Index, 0f), "", Me); } break; }
                case "drum": if (Me == null || b != Me.Index) Drums?.Sound(a, v.x); break;
                case "dim": Dim(a / 100f, v.x); break;
                case "move": foreach (var body in Run.Bodies) if (body.Owned && !body.Down && (b != 1 || Run.Floor.RoomAt(body.Feet) != a)) PlaceAtStart(body, a); break; // b 1: only who is still outside
                case "wings": Given = a != 0 ? PitPowers.Jet | PitPowers.Glide : PitPowers.None; break;
                case "powers": Given = (PitPowers)a & PitPowers.Every; break; case "slick": slick = a != 0 ? text : null; break;
                case "raise": { var f = Run.Find(a); if (f != null && !f.Dead) f.Brain.RaisesIt(b != 0); break; } /* PitAnswer.cs: something is about to be thrown at somebody on a wall */
                case "fetch": if (a >= 0 && a < Run.Bodies.Count && Run.Bodies[a].Owned) Run.Bodies[a].Fetch(v); break;
                case "lob": { var f = Run.Find(a); if (f != null && !f.Dead) { var was = Run.Blame; Run.Blame = f.Kind; f.Brain.Lobbed(b, v); Run.Blame = was; } break; }
                case "weightless": Run.Weightless(a != 0); break; /* floor 6 */
                case "flood": if (a == 0) Run.Water.Dry(); else Run.Water.Flood(b / 100f, new Color(v.x, v.y, v.z), a / 10000f); break;
                case "spell": Run.Spells.Cast(a & 0xffff, (PitSpell)(a >> 16)); break; /* floor 8 */
                case "shield": { var m = a >= 0 && a < Run.Bodies.Count ? Run.Bodies[a] as PitMirror : null; if (m != null) m.Shielded = b == 0; /* 1: put away (0.5.3) */ break; }
                case "push": { var m = a >= 0 && a < Run.Bodies.Count ? Run.Bodies[a] as PitMirror : null; if (m != null) { m.Pushed = 0f; Run.Sound?.Play("shield_" + Mathf.Clamp(b, 1, 3), v, .8f); } break; }
                case "done": Done = true; Finished?.Invoke(); break;
            }
            Hooks(word, a, b, v); /* floor 9, PitHook.cs */ Performed?.Invoke(word, a, b, v, text);
        }
        void Reset(int beat)
        {
            At = beat; NoWaits(); Given = PitPowers.None; slick = null; Run.Water.Dry(); Run.GunsRest = false; errand = null; Forget(); Run.ClearFoes(); Run.Shots.Clear(); Run.Hazards.Clear(); Run.Items.Clear(); if (!Run.Quiet) Run.Fx.Clear(); foreach (var name in new List<string>(props.Keys)) Remove(name); Run.Floor.Dim = 1f; if (Run.Score != null) Run.Score.Quiet = false; if (Run.Sound != null) Run.Sound.Muffled = false;
            int room = Index(Beats[beat].Room); RoomNow = room; Bound = -1; foreach (var d in Run.Floor.Doors) Run.Floor.SetDoor(d, false, Run, true); Fresh(room); foreach (var body in Run.Bodies) if (body.Owned) { body.Grip = null; body.Restore(); body.Rise(100f); PlaceAtStart(body, room); }
        }
        /// <summary>Every machine: the room was set back (also at the very start).</summary>
        protected virtual void Fresh(int room) { }
        void PlaceAtStart(PitBody body, int room) { Vector3 at; float yaw; if (Run.Floor.Mark(room, "start" + (body.Index % 4 + 1), out at, out yaw) || Run.Floor.Mark(room, "start1", out at, out yaw)) body.Place(at, yaw); else body.Place(Run.OnFloor(Run.Floor.Rooms[room].Middle), 0f); }

        // ---------------------------------------------------------------- words for rooms (host)

        protected int Index(string room) { var r = Run.Floor.Find(room); if (r == null) throw new InvalidOperationException("no room " + room); return r.Index; }
        protected string Here { get { return Run.Floor.Rooms[RoomNow].Id; } }
        protected bool Inside(int room) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (Run.Floor.RoomAt(b.Feet) != room) return false; } return any; }
        protected bool Any(int room) { foreach (var b in Run.Bodies) if (b.Standing && Run.Floor.RoomAt(b.Feet) == room) return true; return false; }
        /// <summary>Opens the way into a room, waits until everybody is in, shuts the door behind them and saves. After a restart everybody is in already.</summary>
        protected IEnumerator Enter(string id, bool save = true, bool shut = true)
        {
            int room = Index(id); if (!Inside(room))
            {
                Tell("bound", room);
                var door = RoomNow >= 0 ? Run.Floor.DoorBetween(RoomNow, room) : null; if (door != null && !door.Open) { Tell("door", Run.Floor.Doors.IndexOf(door), 1); Open("door"); }
                float late = 0f; while (!Inside(room)) { if (late > 0f || Any(room)) late += Dt; /* from the first one in, also if he steps out again (two players could wait forever, Dec 25, 2026) */ if (late > 10f) { Tell("move", room, 1); break; } yield return null; }
                if (door != null) { for (float t = 0f; t < 3f && Doorway(door); t += Dt) yield return null; if (shut) Tell("door", Run.Floor.Doors.IndexOf(door), 0); }
                if (shut && !Inside(room)) Tell("move", room, 1); // stepped in and out again: nobody is left behind a shut door
            }
            else if (shut && RoomNow >= 0 && RoomNow != room)
            {
                // Somebody alone is in before anybody asks (the floors wait for the first one themselves): the door behind them stood open for good, and the old rooms were drawn on.
                var door = Run.Floor.DoorBetween(RoomNow, room); if (door != null && door.Open) { for (float t = 0f; t < 3f && (Doorway(door) || !Inside(room)); t += Dt) yield return null; Tell("door", Run.Floor.Doors.IndexOf(door), 0); if (!Inside(room)) Tell("move", room, 1); }
            }
            Tell("room", room); if (save) Tell("check", At); yield return .1f;
        }
        bool Doorway(PitFloor.Door d) { foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - d.At).magnitude < .9f) return true; return false; }
        protected virtual void Open(string what) { }
        /// <summary>The finale: jetpack and wings work, and the tank fills three times as fast. Off again by itself when a room starts over.</summary>
        protected void Wings(bool on) { Tell("wings", on ? 1 : 0); }
        /// <summary>What everybody can do from now on besides climbing (always on, see NoClimb): Jet, Glide, Build (the free hand's trigger puts up panels). Off again when a room starts over: say it in the beat itself.
        /// While a power is on, whoever falls out of the room is set back to where they last stood (PitSelf.Fallen).</summary>
        protected void Give(PitPowers what) { Tell("powers", (int)what); }
        /// <summary>Water in this room up to `top` (height as in the marks: world y). deep: the color far things sink into; haze: .03 clear, .06 sea, .12 murky. Swimming needs Give(PitPowers.Swim) too; with Jet beside it the jump button is the scooter. Off again when a room starts over; Unflood() lets it out.</summary>
        protected void Flood(float top, Color deep, float haze) { Tell("flood", Mathf.Max(1, Mathf.RoundToInt(haze * 10000f)), Mathf.RoundToInt(top * 100f), new Vector3(deep.r, deep.g, deep.b)); }
        protected void Unflood() { Tell("flood"); }
        /// <summary>Floor 6: no gravity (PitFloat.cs). Together with Give(PitPowers.Swim | PitPowers.Float); false: everybody sinks softly, foes and things fall.</summary>
        protected void Weightless(bool on) { Tell("weightless", on ? 1 : 0); }
        // ---- 0.5.1: hands hold on to every wall of every room, and letting go flings. A room that cannot have it says why (NoClimb); a scene switches it off for a while (Slippery).
        /// <summary>What the story has handed out here: jetpack, wings, builder, fins ... (Climb only where it was named by hand).</summary>
        internal PitPowers Given { get; private set; } string slick;
        /// <summary>Why walls do not hold here; null: they do. Whoever was given Climb by hand keeps it.</summary>
        internal string Slick { get { return (Given & PitPowers.Climb) != 0 ? null : slick ?? (RoomNow < 0 ? null : NoClimb(Here)); } }
        /// <summary>Rooms where climbing would break something: the reason in a few words. null: climb.</summary>
        protected virtual string NoClimb(string room) { return null; }
        /// <summary>Host: walls do not hold for a while, and why; null: they do again. Off by itself when the room starts over.</summary>
        protected void Slippery(string why) { Tell("slick", why == null ? 0 : 1, 0, Vector3.zero, why ?? ""); }
        /// <summary>Everything one can do right now: what was given, and climbing.</summary>
        /// <summary>The land goes past the players (a van, a cart, a train): the map is printed anew each time it is opened.</summary>
        internal virtual bool LandMoves { get { return false; } }
        internal PitPowers Powers { get { return Slick == null ? Given | PitPowers.Climb : Given; } } internal bool Has(PitPowers what) { return (Powers & what) != 0; } internal bool Winged { get { return (Powers & (PitPowers.Jet | PitPowers.Glide)) == (PitPowers.Jet | PitPowers.Glide); } }
        protected void OpenTo(string id) { var d = Run.Floor.DoorBetween(RoomNow, Index(id)); if (d != null) Tell("door", Run.Floor.Doors.IndexOf(d), 1); }

        /// <summary>A spoken line (lines.json); the text stands on the radio strip.</summary>
        protected void Say(string line) { Tell("say", 0, 0, Vector3.zero, line); }
        protected void Goal(string text) { Tell("goal", 0, 0, Vector3.zero, text); }
        protected void Slam(string title, string sub = "", bool good = true) { Tell("slam", good ? 1 : 0, 0, Vector3.zero, title + "|" + sub); }
        /// <summary>A house rule for this room: guns stay in the bag. Off by itself in the next room and when the room starts over.</summary>
        protected void NoGuns(string title, string sub) { Tell("rule", 1); Slam(title, sub); }
        protected void GunsAgain() { Tell("rule", 0); }
        protected void Cue(string cue, bool sharp = false) { Tell("cue", sharp ? 1 : 0, 0, Vector3.zero, cue); }
        /// <summary>The stolen song: 1 drums, 2 bass, 4 guitar, 8 voice, together 15; 0 stops it. section ("verse", "chorus", "last chorus" ...): starts there; without one a new part joins the others where they are.</summary>
        protected void Play(int parts, string section = null) { Tell("song", parts, section == null || Run.Score == null ? -1 : Run.Score.Section(section)); }
        protected void Sting(string name, float seconds = 1.6f) { Tell("sting", 0, 0, new Vector3(seconds, 0, 0), name); }
        protected void Heat(float share) { heatHeld = share; }
        protected void Noise(string name, Vector3 at, float gain = 1f) { Tell("sound", Mathf.RoundToInt(gain * 100f), 0, at, name); }
        protected Vector3 Mark(string name) { Vector3 at; float yaw; if (!Run.Floor.Mark(RoomNow, name, out at, out yaw)) { Debug.LogWarning("PIT no mark " + name + " in " + Here); return Run.OnFloor(Run.Floor.Rooms[RoomNow].Middle); } return at; }
        protected float MarkYaw(string name) { Vector3 at; float yaw; Run.Floor.Mark(RoomNow, name, out at, out yaw); return yaw; }
        protected bool HasMark(string name) { return Run.Floor.Rooms[RoomNow].Marks.ContainsKey(name); }
        protected int Marks(string prefix) { return Run.Floor.Marks(RoomNow, prefix); }

        protected PitFoe Foe(string kind, string mark, int variant = 0, float health = 1f, string loot = null, bool enter = true) { var f = Run.Spawn(kind, Mark(mark), MarkYaw(mark), variant, RoomNow, health, enter); if (f != null && loot != null) { f.Loot = loot; Run.Net?.Tell("loot", f.Id, 0, Vector3.zero, loot); } return f; }
        /// <summary>"oddsock foe1", "binbelly foe3 soda": kind, mark, what it carries. With friends some of them come twice.</summary>
        protected List<PitFoe> Foes(params string[] list)
        {
            var all = new List<PitFoe>(); foreach (var row in list) { var w = row.Split(' '); var f = Foe(w[0], w[1], 0, 1f, w.Length > 2 ? w[2] : null); if (f != null) all.Add(f); }
            int extra = Mathf.RoundToInt(list.Length * .3f * (Run.Players - 1)); for (int i = 0; i < extra; i++) { var w = list[(i * 2 + 1) % list.Length].Split(' '); Vector3 at; if (!Run.Floor.Nav.Spot(Mark(w[1]), .8f, 2.2f, i + 11, out at)) at = Mark(w[1]); var f = Run.Spawn(w[0], at, MarkYaw(w[1]), 0, RoomNow); if (f != null) all.Add(f); }
            return all;
        }
        /// <summary>Until at most so many are left.</summary>
        protected IEnumerator Beaten(int left = 0, float most = 240f) { for (float t = 0f; Run.Alive > left && t < most; t += Dt) yield return null; if (Run.Alive > left) Note("gave up waiting for " + Run.Alive); }
        protected IEnumerator Beaten(PitFoe f, float share = 0f) { while (f != null && !f.Dead && f.Share > share) yield return null; }
        /// <summary>One after the other out of the given marks: never more than so many at once.</summary>
        protected IEnumerator Trickle(string kind, string marks, int total, int alive, float every, string loot = null, int lootEach = 0)
        {
            var from = marks.Split(' '); total = Mathf.RoundToInt(total * (1f + .3f * (Run.Players - 1))); alive += Run.Players - 1; for (int i = 0; i < total; ) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; if (n < alive) { Foe(kind, from[Dice.Next(from.Length)], 0, 1f, lootEach > 0 && i % lootEach == lootEach - 1 ? loot : null); i++; yield return every * (.7f + .6f * (float)Dice.NextDouble()); } else yield return .1f; }
        }
        protected IEnumerator Together(params IEnumerator[] parts) { var threads = new PitThread[parts.Length]; for (int i = 0; i < parts.Length; i++) { threads[i] = new PitThread(); threads[i].Start(parts[i]); } while (true) { bool any = false; foreach (var t in threads) if (t.Alive) any |= t.Step(Dt); if (!any) yield break; yield return null; } }
        protected IEnumerator Until(Func<bool> ready, float most = 9999f) { for (float t = 0f; !ready() && t < most; t += Dt) yield return null; }
        /// <summary>Waits until a crossing of so many beats of the music has passed.</summary>
        protected IEnumerator NextBeat(int every = 1) { if (Run.Score == null) { yield return .5f; yield break; } double b = Math.Floor(Run.Score.Beat / every); while (Math.Floor(Run.Score.Beat / every) == b) yield return null; /* not <=: a new cue starts counting at 0 */ }

        protected void Give(string what, string mark, bool stand = false) { Run.Items.Put(what, Mark(mark), MarkYaw(mark), stand); }
        /// <summary>The way every new thing is met: pedestal, light, one line, then hands on. Goes on when somebody has it (or after a while).</summary>
        protected IEnumerator Present(string what, string mark, string line, float most = 45f) { Give(what, mark, true); Errand = Mark(mark); if (line != null) Say(line); Func<PitBody, bool> has = b => had.Contains(what + "|" + b.Index); float t = 0f, more = 0f; while (t < most && !(Everybody(what) && (Each(what) || (more += Dt) > 8f))) { t += Dt; if (Everybody(what)) Waits(has); yield return null; } Errand = null; }
        readonly Dictionary<string, string> pulled = new Dictionary<string, string>(); System.Random barrel;
        /// <summary>One gun out of a few: another one every evening, none twice on a floor, and the same one when the room starts over.</summary>
        protected string Pull(params string[] guns)
        {
            string key = Here, got; if (pulled.TryGetValue(key, out got)) return got; if (barrel == null) barrel = new System.Random(Run.Quiet ? 5 : Environment.TickCount); var free = new List<string>(); foreach (string g in guns) if (!pulled.ContainsValue("gun:" + g)) free.Add(g); if (free.Count == 0) free.AddRange(guns); return pulled[key] = "gun:" + free[barrel.Next(free.Count)];
        }
        /// <summary>A free place on the floor that somebody is looking at right now.</summary>
        bool Before(float far, out Vector3 at)
        {
            foreach (var b in Run.Bodies) { if (!b.Standing) continue; var way = PitNav.Flat(b.Look); if (way.sqrMagnitude < .01f) continue; way.Normalize(); for (int k = 0; k < 5; k++) { var p = Run.OnFloor(b.Feet + Quaternion.Euler(0, (k + 1) / 2 * (k % 2 == 0 ? 24f : -24f), 0) * way * far + Vector3.up * .3f); if (Mathf.Abs(p.y - b.Feet.y) < .3f && Run.Floor.RoomAt(p) == RoomNow && Run.Floor.Nav.Walkable(p, .5f) && Run.Floor.Clear(b.Chest, p + Vector3.up)) { at = p; return true; } } }
            at = default(Vector3); return false;
        }
        /// <summary>0.5.1: in open water there is no floor to look for a free place on; a step ahead of the place where one starts, or he starts with his head in the stand (level 5, room 10).</summary>
        Vector3 Off(Vector3 at, float yaw, float far) { var to = at + Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * far; return Run.Floor.RoomAt(to + Vector3.up * .5f) == RoomNow && Run.Floor.Clear(at + Vector3.up, to + Vector3.up) ? to : at; }
        /// <summary>A gun on a stand, a step beside a mark (the mark itself is for cans and boxes): what the room is about from now on. Waits until somebody has it.</summary>
        protected IEnumerator Arm(string gun, string mark, string line, string goal, float most = 30f, bool ahead = false)
        {
            Vector3 at; if (!(ahead && Before(2.2f, out at)) && !Run.Floor.Nav.Spot(Mark(mark), .9f, 2.2f, 3, out at)) at = Run.OnFloor(ahead ? Off(Mark(mark), MarkYaw(mark), 2.1f) : Mark(mark)); Run.Items.Put(gun, at, MarkYaw(mark), true); if (line != null) Say(line); if (goal != null) Goal(goal); Errand = at; Func<PitBody, bool> has = b => had.Contains(gun + "|" + b.Index); float more = 0f; for (float t = 0f; t < most && !(Everybody(gun) && (Each(gun) || (more += Dt) > 6f)); t += Dt) { if (Everybody(gun)) Waits(has); yield return null; } Errand = null;
        }
        readonly HashSet<string> had = new HashSet<string>(); internal void Had(string what, int who) { if (what == "shield") Tell("shield", who); had.Add(what); had.Add(what + "|" + who); } /// <summary>At least one of us has it.</summary>
        protected bool Everybody(string what) { return had.Contains(what); } /// <summary>All who stand have it: nobody meets the first guest of a room without the thing the room is about.</summary>
        protected bool Each(string what) { foreach (var b in Run.Bodies) if (b.Standing && !had.Contains(what + "|" + b.Index)) return false; return true; }
        /// <summary>Every machine: does this gun come without a round in it, so that its new owner has to load it first (PitTools.Lesson)? They all have had "loaded" then.</summary>
        internal virtual bool Unloaded(string gun) { return false; }
        internal void Forget() { had.Clear(); } /// <summary>Host: a hidden guitar pick was found (once for everybody).</summary>
        internal virtual void Found(string what) { if (what == "pick") Picks++; }
        /// <summary>Host: a friend's machine asked for something only this floor knows (Net.Ask with a word of its own). Alone, call it yourself through Request.</summary>
        internal virtual void Asked(string word, int a, Vector3 v, string text, PitBody from) { if (word == "f9hook" && from != null) Tell(word, from.Index, a, v); if (word == "drum") Tell("drum", a, Mathf.RoundToInt(v.y), v); if (word == "spell") Run.Spells.Asked(a); if (word == "push" && from != null) Tell("push", from.Index, a, v); if (word == "arm" && from != null) Tell("shield", from.Index, a); if (word == "bare") { if (a == 2) Run.Items.Put("ammo", v, 0f, false); /* PitRescue.cs */ else Run.Items.Drop(a != 0 ? "ammo" : Club, v); } }
        /// <summary>What drops at the feet of somebody with empty hands (PitSelf.Bare).</summary>
        internal virtual string Club { get { return Number == 1 ? "brolly" : Number == 2 ? "pan" : "micdrop"; } }
        /// <summary>From any machine: ask the host for something this floor knows.</summary>
        internal void Request(string word, int a, Vector3 v, string text, PitBody from) { if (Run.Host) Asked(word, a, v, text, from); else Run.Net.Ask(word, a, v, text); }
        protected bool Hard { get { return Run.Level.Melee >= 3; } }
        /// <summary>Help for whoever keeps failing here: no words about it.</summary>
        protected void Mercy(string mark) { if (DeathsHere >= 3) { Give("tape", mark); Give("soda", mark); } }

        // ---------------------------------------------------------------- scenery that moves

        internal sealed class Prop { public PitRig Rig; public Vector3 At; public float Yaw; public Action<string> Acted; }
        protected readonly Dictionary<string, Prop> props = new Dictionary<string, Prop>(StringComparer.Ordinal);
        /// <summary>name|model: stands at a place on every machine.</summary>
        protected void Put(string text, Vector3 at, int yaw) { int cut = text.IndexOf('|'); string name = text.Substring(0, cut); Remove(name); var p = new Prop { At = at, Yaw = yaw }; props[name] = p; var model = Run.Prop(text.Substring(cut + 1)); if (model == null || Run.Quiet) return; p.Rig = new PitRig(model, Run.Stage, "Prop " + name); p.Rig.Root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); p.Rig.Light = Run.Floor.LightAt(at + Vector3.up * .7f); p.Rig.Step(0f); }
        internal void Sight(PitFloor floor, bool all, int turn) { int n = 0; foreach (var p in props) if ((all || (n++ & 7) == turn) && p.Value.Rig != null) p.Value.Rig.Sight(floor); }
        /// <summary>A kit the players may play (every machine). Playable("drumkit") makes one of a prop that stands here; it is gone with the prop.</summary>
        internal PitDrums Drums { get; private set; } string kitName; protected void Playable(string prop) { Tell("kit", 1, 0, Vector3.zero, prop); } void Unplay() { Drums?.Dispose(Me); Drums = null; kitName = null; }
        /// <summary>The player of this machine; null in the lab.</summary>
        protected PitSelf Me { get { foreach (var b in Run.Bodies) { var s = b as PitSelf; if (s != null) return s; } return null; } }
        void Remove(string name) { if (name == kitName) Unplay(); Prop p; if (props.TryGetValue(name, out p)) { p.Rig?.Dispose(); props.Remove(name); } }
        protected void Stand(string name, string model, Vector3 at, float yaw) { Tell("put", Mathf.RoundToInt(yaw), 0, at, name + "|" + model); }
        protected void Act(string name, string clip, bool hold = true, float rate = 1f) { Tell("act", Mathf.RoundToInt(rate * 100f), hold ? 1 : 0, Vector3.zero, name + "|" + clip); }
        protected void Away(string name) { Tell("take", 0, 0, Vector3.zero, name); }
        protected virtual void Dim(float to, float seconds) { Run.Floor.Dim = to; }
    }
}
#endif
