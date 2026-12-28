#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor8(Dictionary<string, Func<PitScript>> table) { table["heavy-medieval"] = () => new Floors.HeavyMedieval(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 8, HEAVY MEDIEVAL: a realm where everything runs on volume, and HOARD ROCK, the oldest dragon there is, has carried off every amplifier and THE POWER CHORD to lie on them. His daughter ASHLEY has stage fright and hiccups.
    /// One new thing per room: the bow, sword and shield, ladders, a rope arrow, a cart, a table that is a record, bees that cast spells, a seat on a dragon, a carpet one only walks while he snores, the dragon, and a chord.
    /// This file tells the story (host); HeavyMedievalShow.cs does what every machine sees and feels by itself, HeavyMedievalRide.cs what rolls and flies; HeavyMedievalCoach.cs knows hands, buttons and the test players.
    /// </summary>
    internal sealed partial class HeavyMedieval : PitScript
    {
        internal override string Slug { get { return "heavy-medieval"; } } internal override string Title { get { return "HEAVY MEDIEVAL"; } } internal override int Number { get { return 9; } } internal override float ParMinutes { get { return 17f; } } internal override string Club { get { return "tuningfork"; } }
        internal override string[] Cast { get { PitBrains.Has("tolltroll"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "tolltroll", "sirrender", "elfesteem", "shortfuse", "catapult", "spellingbee", "treasurejest", "knight_a", "knight_b", "knight_c", "knight_d", "knight_e", "roundtable", "hoardrock", "chain_draw", "points", "mirror", "fuse_amp", "strawman" }; } }
        internal override string[] Things { get { return new[] { "bow", "shield", "arrow", "arrow_fire", "arrow_rope", "potion_chicken", "potion_feather", "potion_tiny", "axeofaxes", "chicken", "ashley", "reins", "ladder", "minecart", "brake", "harp", "harpgrip", "register", "hookring", "zipgrip", "chain_lock" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "the toll", TrollToll), B("02", "the shield", Closed), B("03", "the ladders", Storm), B("04", "three ropes", ElfCare), B("05", "the cart", MinerScale), B("06", "THE ROUND TABLE", Table), B("07", "bees that spell", Bees), B("08", "on ASHLEY", Along), B("09", "not a sound", NotASound), B("10", "HOARD ROCK", Gold), B("10", "in the air", Sky), B("11", "one chord", OneChord), B("08", "ride home", RideHome) };
        }

        // ---------------------------------------------------------------- what every room needs

        /// <summary>Nothing may stop anybody: after a minute without progress a line and arrows help, after two and a half the crew does it for you.</summary>
        const float Help = 60f, Enough = 150f;
        int last = -1, tries; bool Again { get { return tries > 0; } } bool Easy { get { return Run.Level.Melee == 1; } } /// <summary>Test players without real hands: what only hands can do the crew does soon.</summary>
        bool Alone_ { get { return Run.Quiet || PitTest.Driving; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Clean(); }
        IEnumerator Come(string room, string cue, string goal, bool carried = false, string keep = null)
        {
            if (At != last) { tries = 0; Finish(keep); } last = At; int to = Index(room); if (carried && !Inside(to)) Tell("move", to, 1);
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } if (Alone_ && t % 20f < Dt && t > 10f) foreach (var b in Run.Bodies) Debug.Log(Nets(b.Feet) + "REALM8 far from " + room + " after " + Mathf.RoundToInt(t) + " s: " + (b.Feet - PitStage.Home).ToString("0.0") + " box " + Run.Floor.BoxAt(b.Feet) + " net " + Run.Floor.Nav.RoomAt(b.Feet) + (b is PitPuppet p ? " " + p.Pilot.Doing + ", " + p.Pilot.Where : "")); yield return null; } }
            var way = RoomNow >= 0 ? Run.Floor.DoorBetween(RoomNow, to) : null; yield return Enter(room); if (way != null && way.Open) { for (float t = 0f; t < 3f; t += Dt) { bool free = Inside(to); foreach (var b in Run.Bodies) free &= !b.Standing || PitNav.Flat(b.Feet - way.At).magnitude > .9f; if (free) break; yield return null; } Tell("door", Run.Floor.Doors.IndexOf(way), 0); } int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Errand = null; if (cue != "") Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        /// <summary>For the laboratory: which places round somebody count as floor, how high, and in which room.</summary>
        string Nets(Vector3 at) { var nav = Run.Floor.Nav; var s = new System.Text.StringBuilder(); for (float z = 7f; z >= -1.5f; z -= .5f) { s.Append("REALM8 net z " + (at.z + z - PitStage.Home.z).ToString("0.0") + ":"); for (float x = -1.5f; x <= 2.01f; x += .5f) { var p = at + new Vector3(x, 0f, z); int n = nav.Node(p, 2.5f); s.Append(n < 0 ? "    ----" : " " + (nav.Place(n).y - PitStage.Home.y).ToString("0.00").PadLeft(6) + (nav.Walkable(p) ? "+" : "x") + nav.RoomAt(p)); } s.Append("\n"); } return s.ToString(); }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind at a time in this room; what was left behind in another one does not count, nor what nobody fetched for long.</summary>
        /// <summary>In a long fight the box comes to a few steps in front of somebody, by turns: nobody crosses a hall for it who plays sitting down.</summary>
        void Toss(string what, Vector3 not, float wide)
        {
            var up = new List<PitBody>(); foreach (var b in Run.Bodies) if (b.Standing) up.Add(b); if (up.Count == 0) return; foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 40f && i.Had.Count == 0) foreach (var b in up) if (PitNav.Flat(i.At - b.Feet).magnitude < 6f) return;
            var who = up[tossed++ % up.Count]; var look = PitNav.Flat(who.Look); look = look.sqrMagnitude < .01f ? Vector3.forward : look.normalized;
            for (int k = 0; k < 14; k++) { var at = Run.OnFloor(who.Feet + Quaternion.Euler(0f, (k % 2 == 0 ? 1f : -1f) * (30f + 25f * (k / 2)), 0f) * look * 3.4f + Vector3.up * .6f); if (PitNav.Flat(at - not).magnitude < wide || Mathf.Abs(at.y - who.Feet.y) > 1f || Run.Floor.Nav != null && !Run.Floor.Nav.Walkable(at, .5f) || !Run.Floor.Clear(who.Chest, at + Vector3.up * .6f)) continue; Run.Items.Put(what, at, 0f, false); return; }
            Supply(what, "item2");
        }
        int tossed;
        void Supply(string what, string mark) { foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 45f && Run.Floor.RoomAt(i.At) == RoomNow && i.Had.Count == 0) return; if (HasMark(mark)) Give(what, mark); }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Left(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Whoever still has to be beaten: not locks, mirrors and chests that sleep.</summary>
        int Alive_ { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing && !(f.Brain is Catapult)) n++; return n; } }
        void Finish(string but = null) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind != but) Run.Kill(f, -1, Vector3.up); }
        IEnumerator Reach(Vector3 goal, float yaw, Func<PitBody, bool> there, string help, float most = Enough)
        {
            Errand = goal; float t = 0f, some = 0f; bool said = false; while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help * .5f) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 25f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Tell("lift", b.Index, Mathf.RoundToInt(yaw), goal); yield return .3f; break; } yield return null; } Errand = null; Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, string mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Mathf.Min(Help, most * .5f)) { said = true; if (help != null) Say(help); if (mark != null) Tell("point", 1, 0, Mark(mark)); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f)
        {
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Alive_ > left && t < most) { t += Dt; if (Alive_ != had) { had = Alive_; still = 0f; } else still += Dt; if (!said && still > Help * .6f) { said = true; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) { Tell("point", 1, 0, f.Middle); if (Run.Quiet) Debug.Log("REALM8 left in " + Here + ": " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0")); break; } } if (still > Enough * .6f) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing) { if (Run.Quiet) Debug.Log("REALM8 crew takes " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0")); Run.Kill(f, -1, Vector3.up); } break; } yield return null; } if (said) Tell("point", 0);
        }
        /// <summary>Something hands have to do (HeavyMedievalCoach). Goes on when it is done; after a while the crew helps.</summary>
        IEnumerator ByHands(int kind, string prop, string mark, string goal, string help, float most = 60f, float turn = 0f) { var at = Mark(mark); share = 0f; if (goal != null) Goal(goal); Tell("grab", kind, Mathf.RoundToInt(MarkYaw(mark) + turn), at, prop); yield return Wait(() => share >= 1f, help, mark, null, most); Tell("grab", 0); }
        float share;
        /// <summary>A new thing right in front of whoever comes: it stands there and glows until somebody has it.</summary>
        IEnumerator Offer(string what, Vector3 at, float yaw, string line, string goal, float most = 30f, bool stand = true) { Run.Items.Put(what, stand ? Run.OnFloor(at + Vector3.up * .4f) : at, yaw, stand); if (line != null) Tale(line); if (goal != null) Goal(goal); Errand = Run.OnFloor(at + Vector3.up * .4f); float more = 0f; for (float t = 0f; t < most && !(Everybody(what) && (Each(what) || (more += Dt) > 6f)); t += Dt) yield return null; Errand = null; }
        void Look(Vector3 at, float seconds) { Tell("look", Mathf.RoundToInt(seconds * 10f), 0, at); }
        void Veil(float to, float seconds, bool light = false) { Tell("veil", Mathf.RoundToInt(to * 100f), light ? 1 : 0, new Vector3(seconds, 0f, 0f)); }
        int Share_(int n) { return Mathf.Max(1, Mathf.RoundToInt(n * (Easy ? .65f : Hard ? 1.25f : 1f) * (1f + .35f * (Run.Players - 1)))); }
        int Most_(int n) { return Easy ? Mathf.Max(1, n - 1) : n + (Hard ? 1 : 0) + (Run.Players - 1); }
        /// <summary>One of these marks that nobody stands next to.</summary>
        string Far_(string[] from, float least = 5f) { for (int k = 0; k < 8; k++) { string m = from[Dice.Next(from.Length)]; var at = Mark(m); if (All(b => Vector3.Distance(b.Feet, at) > least)) return m; } return from[0]; }
        /// <summary>So many in all, never more than so many at once, out of these marks.</summary>
        IEnumerator Stream(string kinds, int total, int most, float every, params string[] from) { var who = kinds.Split(','); int all = Share_(total), n = 0; while (n < all) { if (Alive_ < Most_(most)) { Foe(who[n % who.Length], Far_(from)); n++; yield return every * (.7f + .6f * (float)Dice.NextDouble()); } else yield return .15f; } }
        static string[] Row(string prefix, int from, int to) { var r = new string[to - from + 1]; for (int i = from; i <= to; i++) r[i - from] = prefix + i; return r; }

        // ---------------------------------------------------------------- 01: the bow, the troll, two red locks

        IEnumerator TrollToll()
        {
            yield return Come("01", "quiet", ""); Heat(0f); Tale("r_f8_01_hello"); yield return Again ? .3f : 3.6f; var man = Mark("bow"); var side = Mark("start2"); yield return Offer("bow", Vector3.MoveTowards(man, side, 1.5f), 180f, "r_f8_01_bow", "{grip}: TAKE THE BOW", 30f); Tale("r_f8_01_draw"); Slam("THE BOW", "{grip}: PULL THE STRING"); Goal("{grip}: PULL THE STRING");
            for (int i = 1; i <= 4; i++) Straw(i); Errand = null; int left = Left("strawman"); for (float t = 0f; Left("strawman") > 0 && t < (Again ? 12f : 45f); t += Dt) { if (Left("strawman") != left) { left = Left("strawman"); if (left == 3) Slam("BULLSEYE", "THREE MORE"); } yield return null; } foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "strawman") Run.Kill(f, -1, Vector3.zero); yield return 1f;
            TollTroll.Asks = true; var troll = Foe("tolltroll", "troll", 0, 1f, null, false); Tale("r_f8_01_troll"); Look(Mark("troll") + Vector3.up * 1.6f, 3f); Goal("SHOOT THE TOLL TROLL"); yield return Again ? .8f : 3.4f; TollTroll.Asks = false; Heat(-1f); Cue("bridge", true); Slam("TOLL TROLL", "YOUR GUN, PLEASE", false); bool till = false; float gift = 22f; for (float t = 0f; troll != null && !troll.Dead; t += Dt) { if (!till && troll.Is(PitMood.Open)) { till = true; Tale("r_f8_01_drawer"); Goal("SHOOT THE OPEN DRAWER"); } if (t > gift) { gift = t + 25f; Supply("soda", "item3"); } if (t > 110f) Run.Kill(troll, -1, Vector3.up); yield return null; }
            Slam("PAID IN FULL", "AND HE GIVES CHANGE"); yield return 1f; yield return Arm(Pull("hand50", "1911", "magnum", "tec9"), "troll", null, "{grip}: TAKE THE GUN", 20f, true); Supply("ammo", "item3"); Tale("r_f8_02_flag"); Slam("SIR RENDER", "HE GIVES UP. HE DOES NOT", false); Goal("SHOOT THE FLAG HAND"); yield return Stream("sirrender", 7, 4, 1.1f, "foe4", "foe5", "foe6", "foe7", "foe8"); yield return Clear();
            Supply("soda", "item4"); Foe("chain_draw", "chain1", 0, 1f, null, false); Foe("chain_draw", "chain2", 0, 1f, null, false); Tale("r_f8_01_chain"); Goal("SHOOT THE TWO RED LOCKS"); yield return Wait(() => Left("chain_draw") == 0, "r_f8_01_chain", "chain1", () => Finish(), 60f); Heat(0f); Stand("ashley", "ashley", Mark("ashley"), MarkYaw("ashley")); Tell("base", 0, 0, Vector3.zero, "ashley|peep"); OpenTo("02"); Look(Mark("ashley") + Vector3.up * 1.5f, 5f); yield return .8f; Act("ashley", "peephic", false); Noise("ashley_hic", Mark("ashley"), 1f); Tale("r_f8_01_ashley"); yield return Breath(Again ? .5f : 2.4f, "ammo", "item4"); Goal("OVER THE BRIDGE");
        }
        /// <summary>Beside the built one, half a step nearer to the bridge: that one is only scenery.</summary>
        void Straw(int i) { var at = Mark("straw" + i); var to = PitNav.Flat(Mark("start2") - at); to.z = 0f; Run.Spawn("strawman", Run.OnFloor(at + to.normalized * 1.7f + Vector3.up), MarkYaw("straw" + i), 0, RoomNow, 1f, false); }

        // ---------------------------------------------------------------- 02: the shield

        IEnumerator Closed()
        {
            yield return Come("02", "quiet", "{grip}: TAKE THE SWORD"); Heat(0f); yield return Offer("gun:excalibur", Mark("shield") + new Vector3(-.3f, 0f, -2.1f), 270f, "r_f8_02_sword", "{grip}: TAKE THE SWORD", 28f); Tale("r_f8_02_shield"); yield return Offer("shield", Mark("shield"), MarkYaw("shield"), null, "{grip}: TAKE THE SHIELD", 28f, false); Slam("SWORD AND SHIELD", "BLOCK, PUSH, SWING"); yield return 1.4f; Heat(-1f); Cue("gate", true); Goal("PUSH WHEN HE HITS");
            yield return Stream("sirrender", Easy ? 6 : 7, Easy ? 3 : 4, Easy ? 1.4f : 1.1f, Row("foe", 2, 8)); yield return Clear(1); Supply("ammo", "item1"); /* a small pistol was empty here on HARD */ Supply("soda", "item2"); Slam("CLOSED FOR REPAIRS", "THEY MEAN YOU", false); yield return Stream("sirrender,sirrender,treasurejest", Easy ? 7 : 9, Easy ? 4 : 5, Easy ? 1f : .8f, Row("foe", 2, 8)); yield return Clear(); yield return Breath(1.6f, "ammo", "item3"); Goal("UP TO THE WALL");
        }

        // ---------------------------------------------------------------- 03: the ladders

        IEnumerator Storm()
        {
            yield return Come("03", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); int n = Marks("ladder"); Tell("f8lads", n); toppled = 0; Say(Again ? "" : "h_f8_03_mine"); yield return Arm(Pull("mp5", "ump", "vec", "p90"), "item1", null, "{grip}: TAKE THE GUN", 18f, true); Supply("ammo", "item1"); Tale("r_f8_03_storm"); Heat(-1f); Cue("siege", true); Goal("PUSH THE LADDERS OVER"); Slam("STORM THE CASTLE", "HANDS ON YELLOW, PUSH", false);
            const float whole = 92f; float t = 0f, nextLad = .8f, nextCat = 14f, gift = 20f; int wave = 0, cats = 0, came = 0; bool ashley = false; var climb = new int[n]; var due = new float[n];
            while (t < whole)
            {
                t += Dt; int now = Mathf.Min(3, 1 + (int)(t / 31f)); if (now != wave) { wave = now; if (wave == 2) { Slam("SECOND WAVE", "", false); Tale("r_f8_03_fire"); } else if (wave == 3) { Slam("LAST WAVE", "ALL LADDERS AT ONCE", false); Tale("r_f8_03_last"); Supply("tape", "item4"); } }
                int up = 0; foreach (var l in lads) if (l.State == 1 || l.State == 2) up++; float lull = t % 31f; bool calm = lull > 25f && wave < 3 || t > whole - 9f; if (!calm && t > nextLad && up < (Easy ? wave : wave == 1 ? 1 : wave + 1) + (Hard ? 1 : 0) + (Run.Players - 1)) { nextLad = t + (Easy ? 5.5f : 3.1f) / Mathf.Max(1f, wave * .7f); int i = NextLadder(came++); if (i >= 0) { Tell("f8lad", i, 1); climb[i] = Easy ? 2 : 2 + wave / 2; due[i] = t + 1.7f; } }
                for (int i = 0; i < n; i++) { var l = lads[i]; if (l.State == 1 && l.Age > 1.5f) Tell("f8lad", i, 2); if (l.State != 2) continue; if (climb[i] > 0 && t > due[i] && Left("sirrender") < Most_(6)) { climb[i]--; due[i] = t + 2.4f; var f = Run.Spawn("sirrender", l.Foot, l.Yaw + 180f, 5, RoomNow, 1f, false); if (f != null) ((SirRender)f.Brain).Climb(l.Foot, l.At + l.Way * .45f, () => l.State == 2); } if (climb[i] == 0 && l.Age > 13f && !Climbing(l)) Tell("f8lad", i, 3); }
                if (cats < 3 && t > nextCat) { nextCat = t + (Easy ? 24f : 17f); cats++; Foe("catapult", "catapult" + cats, 1, 1f, null, false); if (cats == 1) { Slam("CATAPULT", "THAT IS A CAT", false); Goal("SHOOT THE BURNING ROPE"); Errand = null; } } if (cats == 1 && t > 21f && t - Dt <= 21f) Goal("PUSH THE LADDERS OVER"); if (!ashley && t > 66f) { ashley = true; Tell("f8pass", 0, 0, new Vector3(Mark("ashley").x, Mark("ashley").y, Mark("ashley").z - 38f)); }
                if (t > gift) { gift = t + 17f; Supply("ammo", (int)t % 2 == 0 ? "item2" : "item3"); if (wave > 1) Supply("soda", "item" + (1 + wave)); } yield return null;
            }
            for (int i = 0; i < n; i++) if (lads[i].State == 2 || lads[i].State == 1) Tell("f8lad", i, 3); Goal("CLEAR THE WALL"); if (!Again) Say("h_f8_01_mine"); yield return Clear(); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "catapult") { Run.Kill(f, -1, Vector3.up * 3f); yield return .3f; } Slam("THE WALL HOLDS", toppled + " LADDERS DOWN"); yield return Breath(1.8f, "ammo", "item4"); Goal("INTO THE WOODS");
        }
        bool Climbing(Lad l) { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is SirRender s && s.Climbs && PitNav.Flat(f.Pos - l.At).magnitude < 10f && Mathf.Abs(f.Pos.z - l.At.z) < 1.5f) return true; return false; }
        /// <summary>Where the next one comes up: near enough to somebody that he can still get there.</summary>
        int NextLadder(int k) { int best = -1; float least = 999f; for (int i = 0; i < lads.Count; i++) { if (lads[i].State != 0) continue; float d = 99f; foreach (var b in Run.Bodies) if (b.Standing) d = Mathf.Min(d, PitNav.Flat(b.Feet - lads[i].Stone).magnitude); d = Mathf.Abs(d - 8f) + (float)Dice.NextDouble() * 7f; if (d < least) { least = d; best = i; } } return best; }

        // ---------------------------------------------------------------- 04: three decks, three ropes

        IEnumerator ElfCare()
        {
            yield return Come("04", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); if (!Everybody("bow") && Again) Run.Items.Put("bow", Run.OnFloor(Mark("item2") + Vector3.up), 0f, true); Supply("ammo", "item1"); Tale("r_f8_04_elves"); Heat(-1f); Cue("elves", true); Slam("ELF ESTEEM", "BREAK HIS MIRROR", false); Goal("SHOOT THE MIRRORS"); Mirrors();
            for (int i = 1; i <= (Easy ? 2 : 3); i++) Foe("elfesteem", "perch" + i, 1, 1f, null, false); deck = 1; yield return Guard(Clear()); if (!Easy) { yield return .5f; Foe("elfesteem", "perch1", 1, 1f, null, false); Foe("elfesteem", "perch3", 1, 1f, null, false); yield return Guard(Clear()); } yield return Rope(1);
            Goal("SHOOT THE ELVES"); Slam("SECOND FLOOR", "NAILS, HAIR, ARROWS", false); Foe("elfesteem", "foe1"); Foe("elfesteem", "perch4", 1, 1f, null, false); yield return 1.2f; Foe("sirrender", "foe3"); if (!Easy) { Foe("elfesteem", "foe2"); yield return .8f; Foe("sirrender", "foe4"); } yield return Guard(Clear()); Supply("soda", "item2"); yield return Rope(2);
            Mirrors(); Goal("MIRRORS, THEN THE ELVES"); Foe("elfesteem", "perch2", 1, 1f, null, false); Foe("elfesteem", "perch3", 1, 1f, null, false); Foe("shortfuse", "foe5"); if (!Easy) { yield return 2.4f; Foe("shortfuse", "foe5"); } yield return Guard(Clear()); Supply("ammo", "item3"); yield return Rope(3); deck = 0;
            Slam("GROUND FLOOR", "THEY BROUGHT THE MINERS", false); Goal("SHOOT THE BURNING BEARD"); Supply("soda", "item3"); yield return Stream("shortfuse,elfesteem,shortfuse", Easy ? 7 : 9, Easy ? 3 : 4, Easy ? 1.5f : 1.1f, "foe6", "foe7", "foe8"); yield return Clear(2); ElfEsteem.Down = true; yield return Clear(); ElfEsteem.Down = false; yield return Breath(1.6f, "ammo", "item4"); Goal("INTO THE MINE");
        }
        /// <summary>A new mirror wherever one is missing.</summary>
        void Mirrors() { for (int i = 1; i <= Marks("mirror"); i++) { var at = Mark("mirror" + i); bool has = false; foreach (var f in Run.Foes) has |= !f.Dead && f.Kind == "mirror" && (f.Pos - at).sqrMagnitude < 1f; if (!has) Run.Spawn("mirror", at, MarkYaw("mirror" + i), 0, RoomNow, 1f, false); } }
        int deck; /// <summary>While this fight lasts, whoever falls off comes back up to where the others are.</summary>
        IEnumerator Guard(IEnumerator fight) { yield return Together(fight, Fallen_()); } IEnumerator Fallen_() { while (Alive_ > 0) { Up_(); yield return .4f; } }
        void Up_() { if (deck < 1) return; var at = Mark("deck" + deck); foreach (var b in Run.Bodies) if (b.Standing && b.Feet.y < at.y - 2.4f) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw("deck" + deck)), at); }
        /// <summary>The fight on this deck is over: now a ring glows, the arrow takes a rope along, and one slides down it. No foes on the way.</summary>
        IEnumerator Rope(int n)
        {
            if (Run.Alive > 0) foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "elfesteem") Run.Kill(f, -1, Vector3.up); yield return .6f; Heat(.2f); bool there = false; Tell("f8hook", n); Run.Archery.Hooked = h => { if (h.Index != n || there) return; there = true; Tell("zip", n); }; if (n == 1) { Tale("r_f8_04_rope"); Slam("THE GOLD RING", "THE ARROW BRINGS A ROPE"); } Goal("BOW: SHOOT THE GOLD RING"); if (!Some(b => true) || n > 0 && !HasBow) Run.Items.Put("bow", Run.OnFloor(Mark("deck" + n) + Vector3.up + PitNav.Flat(Mark("hook" + n) - Mark("deck" + n)).normalized * -.9f), 0f, true); Errand = Mark("deck" + n);
            for (float t = 0f; !there; t += Dt) { Up_(); if (t > (Alone_ ? 5f : 45f)) { there = true; Tell("zip", n); if (!Alone_) Lift(); } yield return null; } Goal("{grip}: HOLD THE ROPE"); if (n == 1) Tale("r_f8_04_slide"); var land = Mark("land" + n); yield return .8f; float wait = 0f, some = 0f; Func<PitBody, bool> over = b => PitNav.Flat(b.Feet - land).magnitude < 3.4f && Mathf.Abs(b.Feet.y - land.y) < 1.2f; while (!All(over)) { wait += .15f; if (Some(over)) some += .15f; foreach (var b in Run.Bodies) if (b.Standing && !over(b) && (b is PitPuppet && wait > 2f || wait > 40f || some > 14f || b.Feet.y < land.y - 2.4f)) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw("land" + n)), land); yield return .15f; }
            Tell("zip", -1); Tell("f8hook", 0); Run.Archery.Hooked = null; Errand = null; deck = n + 1; Heat(-1f); yield return .4f;
        }
        bool HasBow { get { foreach (var b in Run.Bodies) { var you = b as PitSelf; if (you != null && !you.Tools.Has("bow")) return false; } return true; } }

        // ---------------------------------------------------------------- 05: the cart

        IEnumerator MinerScale()
        {
            yield return Come("05", "quiet", "INTO THE CART"); Heat(0f); const int pieces = 8; Tell("f8cart", 1, pieces); Tell("f8cart", 0); var by = Mark("cart1") + Vector3.right * 1.9f; Supply("ammo", "item1"); Supply("soda", "item2"); if (HasMark("item1")) yield return Arm(Pull("m1014", "drum12", "lever"), "item1", null, "{grip}: TAKE THE GUN", 14f, true); Stand("cart", "minecart", Mark("cart1"), 0f); Goal("INTO THE CART"); yield return Reach(by, 270f, b => PitNav.Flat(b.Feet - by).magnitude < 1.7f, "r_f4_arrows", 40f); Veil(1f, .3f); yield return .4f; Away("cart"); Tell("f8cart", 1, pieces); Stand("brake", "brake", Lever, MarkYaw("brake")); yield return .2f; Veil(0f, .5f); Cue("mine", true); Heat(-1f); Tell("f8cart", 2); Slam("MINER SCALE", "KEEP YOUR HANDS IN", false); Tale("r_f8_05_cart");
            var points = new List<Points>(); foreach (int p in new[] { 2, 4, 6, pieces }) { float s = p * Piece; var there = InPiece(p, pieces, "points1"); var f = Run.Spawn("points", there + new Vector3(0f, 0f, s), MarkYaw("points1"), 0, RoomNow, 1f, false); if (f == null) continue; var sw = (Points)f.Brain; sw.S = s; sw.Off = there; f.Flying = true; sw.Hit = x => { Noise("bell_ring", x.Me.Pos, 1f); Slam("CLICK", "THE SHORT WAY"); }; points.Add(sw); }
            float zero = Mark("cart1").z, lamp = Mark("points1").z - zero; int at = 0, crew = 0; float nextCrew = 3f; bool pointed = false; var stops = new[] { 2.6f, 5.5f }; int stop = 0; int nests = 0; var nestAt = new[] { 1.4f, 3.3f, 5.2f, 6.3f }; float t = 0f;
            while (cart != null && cart.Dist < cart.Total - .4f && t < 120f)
            {
                t += Dt; float d = cart.Dist; if (at < points.Count) { var sw = points[at]; float ahead = sw.S + lamp - d; if (!pointed && ahead < 46f) { pointed = true; if (at == 0) Tale("r_f8_05_points"); Goal("SHOOT THE RED DISK"); } if (sw.Flipped || ahead < 1f) { if (!sw.Flipped) { Slam("THE SCENIC ROUTE", "HEADS DOWN", false); Tell("f8jolt", Easy ? 4 : 8); } at++; pointed = false; Goal(Left("shortfuse") > 0 ? "SHOOT THE BURNING BEARD" : "WATCH THE TRACK"); } }
                // The ones behind: two on a cart that comes closer; whoever lights his beard jumps over.
                if (Left("shortfuse") == 0 && cart.GapTo < 40f) { cart.GapTo = 60f; nextCrew = t + (Easy ? 9f : 5f); } if (Left("shortfuse") == 0 && t > nextCrew && cart.Gap > 45f && d < cart.Total - 130f) { crew++; for (int i = 0; i < (Easy ? 1 : 2) + (Run.Players > 2 ? 1 : 0); i++) { var f = Run.Spawn("shortfuse", cart.At + Vector3.back * cart.Gap, 0f, 1, RoomNow, 1f, false); if (f != null) ((ShortFuse)f.Brain).Seat_ = i == 0 ? -.4f : i == 1 ? .4f : 0f; } cart.GapTo = 5.4f; boards = 0f; if (crew == 1) Goal("SHOOT THE BURNING BEARD"); }
                if (cart.Gap < 7f && (boards += Dt) > (Easy ? 3f : .9f)) { boards = Easy ? -3f : -1f; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is ShortFuse s && s.Aboard) { s.Board(); break; } }
                if (nests < nestAt.Length && d > nestAt[nests] * Piece - 52f) { int p = Mathf.RoundToInt(nestAt[nests]); float s = p * Piece; nests++; for (int i = 0; i < (Easy ? 1 : Hard ? 3 : 2); i++) { var m = InPiece(p, pieces, "nest" + (1 + (nests + i * 2 + i / 2) % 4)); var f = Run.Spawn("elfesteem", m, 180f, 2, RoomNow, .7f, false); if (f != null) ((ElfEsteem)f.Brain).Fly(s + m.z - zero, m.x - cart.At.x, m.y - cart.At.y); } }
                if (stop < stops.Length && d > stops[stop] * Piece) { stop++; yield return Brake(stop); } if (t > 24f && t - Dt <= 24f) Tell("f8feed"); /* a box beside the track went by with the track */ yield return null;
            }
            Finish(); Veil(1f, .35f); Noise("van_bump", Mark("cart1") + Vector3.up, 1f); yield return .45f; Away("brake"); Tell("f8cart", 0); Stand("cart", "minecart", Mark("cart2"), 0f); var out_ = Mark("cart2") + new Vector3(2.7f, .05f, 1.4f); foreach (var b in Run.Bodies) if (b.Standing) Tell("lift", b.Index, 0, out_); yield return .2f; Veil(0f, .6f); Cue("quiet"); Slam("END OF THE LINE", "NOBODY ASKED FOR TICKETS"); yield return Breath(1.6f, "soda", "item4"); Goal("THROUGH THE RED DOOR");
        }
        float boards;
        /// <summary>A bend that is too tight: ROADIE shouts, somebody pulls.</summary>
        IEnumerator Brake(int n) { if (n == 1) Tale("r_f8_05_brake"); Slam("TIGHT BEND", "{grip}: PULL THE LEVER", false); Goal("{grip}: PULL THE LEVER"); share = 0f; Tell("grab", 1, Mathf.RoundToInt(MarkYaw("brake")), Lever, "brake"); float most = Easy ? 8f : Hard ? 5.2f : 6.5f; for (float t = 0f; t < most && share < 1f; t += Dt) yield return null; bool done = share >= 1f; Tell("grab", 0); if (done) { Noise("worm_pull", Lever, 1f); cart.Limit = .45f; Slam("GOOD BRAKES", "THE GOAT SAYS THANKS"); } else { Tell("f8jolt", Easy ? 5 : Hard ? 11 : 8); Slam("TOO FAST", "THAT WAS A WALL", false); } yield return 1.6f; if (cart != null) cart.Limit = 1f; Goal("WATCH THE TRACK"); }

        // ---------------------------------------------------------------- 06: THE ROUND TABLE

        IEnumerator Table()
        {
            yield return Come("06", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); var foe = Foe("roundtable", "boss", 1, 1f, null, false); if (foe == null) yield break; var table = (RoundTable)foe.Brain; for (int i = 1; i <= 5; i++) { var m = Mark("seat" + i); Run.Spawn("knight_" + "abcde"[i - 1], m, MarkYaw("seat" + i), i, RoomNow, 1f, false); } Tale("r_f8_06_table"); Look(Mark("table") + Vector3.up * 1.4f, 3f); Supply("ammo", "item1"); yield return Arm(Pull("m60", "akm", "fal"), "item1", null, "{grip}: TAKE THE GUN", 20f, true); Tale("h_f8_06_table"); yield return Again ? .2f : 1.6f;
            table.Wake(); Heat(-1f); Cue("table", true); Slam("THE ROUND TABLE", "FIVE KNIGHTS, ONE GROOVE", false); yield return 2.6f; Goal("DODGE THE KNIGHTS"); bool asked = false, open = false, told = false; int step = 0; float gift = 18f, t = 0f, free = 0f;
            while (!foe.Dead)
            {
                t += Dt; bool ready = table.Ready; if (ready && !asked) { asked = true; free = 0f; share = 0f; Goal("{grip}: PULL THE LANCE"); if (!told) { told = true; Tale("r_f8_06_lance"); Slam("THE LANCE", "PULL IT DOWN, OR SHOOT IT"); } Vector3 at; Tell("grab", 1, 0, foe.Rig.TryPoint("handle", out at) ? at : Mark("needle"), "lance"); } if (asked && ready && share >= 1f) table.Down(); if (asked && !ready) { asked = false; Tell("grab", 0); } if (asked && (free += Dt) > 32f) table.Down();
                bool now = foe.Is(PitMood.Open); if (now != open) { open = now; Goal(open ? "SHOOT THE RED HOLE" : "DODGE THE KNIGHTS"); if (open) Slam("STUCK", "SHOOT THE RED HOLE"); } float s = foe.Share; if (step == 0 && s < .66f) { step = 1; Supply("soda", "item3"); } else if (step == 1 && s < .33f) { step = 2; Heat(1f); Supply("tape", "item4"); Slam("LAST TRACK", "KEEP GOING"); } if (t > gift) { gift = t + 20f; Toss("ammo", foe.Pos, foe.Radius + 1.5f); if (t > 50f) Supply("soda", "item4"); } if (t > 170f && (int)(t / 12f) != (int)((t - Dt) / 12f)) foe.Wound(foe.Most * .08f, foe.Middle, Vector3.zero, PitPain.Bash, -1, 0f); yield return null;
            }
            Tell("grab", 0); Goal("SHOOT THE LAST KNIGHTS"); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Brain is Knight k && k.Seated) Run.Kill(f, -1, Vector3.up * 5f); yield return Clear(); Sting("win"); Cue("quiet"); Heat(0f); Slam("THE ROUND TABLE", "NOW IT IS ONLY FURNITURE"); yield return 2f; yield return Breath(2.2f, "soda", "item4"); Goal("UP THE TOWER");
        }

        // ---------------------------------------------------------------- 07: bees that can spell

        IEnumerator Bees()
        {
            yield return Come("07", "tower", "{grip}: TAKE A BOTTLE"); Heat(.3f); Tale("r_f8_07_tower"); string[] kinds = { "potion_chicken", "potion_feather", "potion_tiny" }; for (int i = 0; i < 3; i++) Run.Items.Put(kinds[i], Mark("potion" + (i + 1)), MarkYaw("potion" + (i + 1)), false); yield return 1.8f; Heat(-1f); Foe("spellingbee", "high1"); Slam("SPELLING BEE", "DUCK, SHE HITS HER FRIENDS", false); Goal("DUCK, THEN SHOOT THE BEE"); yield return 3f; if (!Easy) Foe("spellingbee", "high2", 1); Foe("sirrender", "foe6"); yield return Clear(1); Tale("r_f8_07_potion"); Goal("SWING A BOTTLE, LET GO");
            for (int i = 0; i < 3; i++) Run.Items.Put(kinds[i], Mark("potion" + (i + 4)), MarkYaw("potion" + (i + 4)), false); yield return Stream("shortfuse,sirrender,elfesteem,sirrender,spellingbee", 7, 4, 1f, "foe3", "foe6", "foe8", "foe4"); yield return Clear(1); Supply("soda", "item2"); Slam("SPELL CHECK", "ONE MORE ROUND", false); Foe("knight_c", "foe3"); if (!Easy) Foe("spellingbee", "high3", 2); yield return Stream("treasurejest,sirrender", 3, 4, .8f, "foe6", "foe8", "foe4"); yield return Clear(); yield return Breath(1.6f, "ammo", "item3"); Goal("OUT TO THE BALCONY");
        }

        // ---------------------------------------------------------------- 08: on ASHLEY

        IEnumerator Along()
        {
            yield return Come("08", "quiet", "TO ASHLEY"); Heat(0f); Stand("ashley", "ashley", Mark("ashley1"), MarkYaw("ashley1")); Tell("base", 0, 0, Vector3.zero, "ashley|shy"); Supply("ammo", "item1"); Supply("soda", "item2"); Tale("r_f8_08_fly"); var edge = Run.OnFloor(new Vector3(Mark("ashley1").x, Mark("start1").y + .5f, Mark("start1").z + 4.6f)); yield return Reach(edge, 0f, b => PitNav.Flat(b.Feet - edge).magnitude < 2.6f, "r_f4_arrows", 30f); Act("ashley", "nuzzle", false); yield return Again ? .3f : 1.8f; Veil(1f, .3f); yield return .4f; Away("ashley"); Tell("f8seat", 1, Easy ? 19 : 22); yield return .3f; Veil(0f, .6f); if (dragon == null) yield break; Cue("flight", true); Goal("{grip}: GRAB THE REINS"); for (float t = 0f; t < 9f && dragon.Pilot < 0; t += Dt) yield return null; dragon.Roll(); Heat(-1f); Slam("DRAGON ALONG", "SHE GOES WHERE YOUR HAND GOES", false); Tale("h_f8_08_daughter"); yield return Fly();
            Finish(); Veil(1f, .5f); yield return .6f; Tell("f8seat", 0); Stand("ashley", "ashley", Mark("ashley2"), 180f); Tell("base", 0, 0, Vector3.zero, "ashley|hover"); foreach (var b in Run.Bodies) if (b.Standing) Tell("lift", b.Index, 0, Mark("land")); yield return .25f; Veil(0f, .7f); Cue("quiet"); Heat(0f); Slam("SOFT LANDING", "SHE HAS NEVER DONE THAT"); yield return Breath(1.8f, "soda", "item4"); Goal("INTO HIS MOUNTAIN");
        }
        /// <summary>A hundred seconds down the canyon: rings, bees beside her, elves on the ledges, and once he himself, high above.</summary>
        IEnumerator Fly()
        {
            float t = 0f, nextRing = 2.5f, nextBee = 13f, nextNest = 20f; bool ringTold = false, hicTold = false, he = false, again = Easy; float x = 0f, y = 0f; int nest = 0; int rings = dragon.Flown; while (dragon != null && FlightLeft > 1f && t < 170f)
            {
                t += Dt; if (t > nextRing && FlightLeft > 130f) { nextRing = t + (Easy ? 6.5f : 5.6f); x = Mathf.Clamp(x + (Dice.Next(2) == 0 ? -1f : 1f) * (3f + 3.5f * (float)Dice.NextDouble()), -7f, 7f); y = Mathf.Clamp(-1f + 6f * ((float)Dice.NextDouble() - .5f), -3.6f, 4.6f); dragon.Ring(88f, x, y); } if (!ringTold && t > 4f) { ringTold = true; Tale("r_f8_08_rings"); Goal("FLY THROUGH GOLD RINGS"); } if (dragon.Flown > rings) { rings = dragon.Flown; if (rings == 1 || rings % 4 == 0) Slam(rings == 1 ? "THREE HICCUPS" : rings + " RINGS", rings == 1 ? "A RING MAKES IT WORSE. GOOD" : ""); } if (!hicTold && t > 12f) { hicTold = true; Tale("r_f8_08_hic"); Goal("LOOK WHERE SHE SHALL SPIT"); }
                if (t > nextBee && Left("spellingbee") < (Easy ? 1 : 3) && FlightLeft > 170f) { nextBee = t + (Easy ? 12f : 6f); int n = t > 40f && !Easy ? 2 : 1; for (int i = 0; i < n; i++) { var f = Run.Spawn("spellingbee", dragon.Place(dragon.Dist + 60f, -8f + 16f * i, 4f), 180f, i, RoomNow, .8f, false); if (f != null) ((SpellingBee)f.Brain).Fly(dragon.Dist + 60f, i == 0 ? -8f : 8f, 4f); } }
                if (t > nextNest && FlightLeft > 170f) { nextNest = t + (Easy ? 15f : 9.5f); int p = Mathf.CeilToInt((dragon.Dist + 60f) / Piece); for (int i = 0; i < (Easy ? 1 : 2); i++) { var m = InPiece(p, 99, "nest" + (1 + nest++ % 6)); var f = Run.Spawn("elfesteem", m, 180f, 2, RoomNow, .7f, false); if (f != null) ((ElfEsteem)f.Brain).Fly(p * Piece + m.z - dragon.Home.z, m.x - dragon.Home.x, m.y - dragon.Home.y); } }
                if (!he && t > 46f) { he = true; Run.Spawn("hoardrock", dragon.Place(dragon.Dist + 110f, 4f, 21f), 180f, 3, RoomNow, 1f, false); Slam("HE IS UP THERE", "STEER OUT OF THE FIRE", false); Goal("STEER OUT OF THE FIRE"); } if (he && t > 57f && t - Dt <= 57f) Goal("FLY THROUGH GOLD RINGS"); if (!again && t > 76f && FlightLeft > 150f && Left("hoardrock") == 0) { again = true; Run.Spawn("hoardrock", dragon.Place(dragon.Dist + 110f, -5f, 20f), 180f, 3, RoomNow, 1f, false); Slam("HE IS BACK", "STEER OUT OF THE FIRE", false); } if (FlightLeft < 60f) dragon.Limit = .6f; yield return null;
            }
        }

        // ---------------------------------------------------------------- 09: not a sound

        IEnumerator NotASound()
        {
            yield return Come("09", "", "WAIT FOR THE GREEN"); Cue("snore", true); Heat(0f); for (int i = 1; i <= Marks("chest"); i++) Foe("treasurejest", "chest" + i, 1, 1f, null, false); Tell("f8carpet", 1); Stand("ashley", "ashley", Mark("eye") + new Vector3(3f, -2.4f, 0f), 270f); Tell("base", 0, 0, Vector3.zero, "ashley|peep"); Tale("r_f8_09_quiet"); Slam("NOT A SOUND", "GREEN: WALK. RED: STAND", false); Goal("GREEN: WALK. RED: STAND"); var end = Mark("exit"); Errand = end; float t = 0f, calm = 0f; int woken = 0; var loud = new float[4]; bool jest = false;
            while (!All(b => PitNav.Flat(b.Feet - end).magnitude < 2.6f))
            {
                t += Dt; calm -= Dt; float left; bool still = Hush(out left); foreach (var b in Run.Bodies) { int k = b.Index & 3; if (!b.Standing || !still || AtRest(b.Feet)) { loud[k] = 0f; continue; } if (PitNav.Flat(b.Velocity).magnitude > .45f) loud[k] += Dt; else loud[k] = Mathf.Max(0f, loud[k] - Dt); if (loud[k] < (Easy ? .6f : .42f) || calm > 0f) continue; loud[k] = 0f; calm = Easy ? 11f : 7.5f; Tell("f8clink", b.Index, 0, b.Feet); if (woken < 4) { woken++; if (!jest) { jest = true; Tale("r_f8_09_jest"); } Slam("CLINK", "THAT CHEST HAS TEETH", false); Wake_(b.Feet); } }
                if (t > 75f && t - Dt <= 75f) Say("r_f4_arrows"); if (t > 150f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - end).magnitude > 2.6f) Tell("lift", b.Index, 0, end); yield return .4f; break; } if (Alive_ > 0 && t > 100f) break; yield return null;
            }
            Tell("f8carpet", 0); Errand = null; if (Alive_ > 0) { Goal("SHUT THE CHEST"); yield return Clear(0, 60f); } Finish(); Slam(woken == 0 ? "LIKE A MOUSE" : "NEARLY QUIET", woken == 0 ? "ON SOCKS" : ""); yield return Breath(1.4f, "tape", "item4"); Supply("ammo", "item3"); Goal("INTO THE HALL");
        }
        void Wake_(Vector3 near) { PitFoe best = null; float least = 999f; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is TreasureJest j && j.Shut) { float d = (f.Pos - near).sqrMagnitude; if (d < least) { least = d; best = f; } } if (best != null) ((TreasureJest)best.Brain).Wake(); }

        // ---------------------------------------------------------------- 10: HOARD ROCK, on his gold

        PitFoe rock; IEnumerator Gold()
        {
            yield return Come("10", "", "{grip}: TAKE THE GUN"); Cue("snore", true); Heat(0f); HoardRock.Asleep = true; rock = Foe("hoardrock", "boss"); if (rock == null) yield break; var him = (HoardRock)rock.Brain; for (int i = 1; i <= Marks("fuse"); i++) Run.Spawn("fuse_amp", Mark("fuse" + i), MarkYaw("fuse" + i), i, RoomNow, 1f, false); Supply("ammo", "item1"); yield return Arm(Pull("m60", "akm", "fal", "drum45"), "item1", null, "{grip}: TAKE THE GUN", 18f, true); yield return Offer("axeofaxes", Mark("start4") + new Vector3(3.2f, 0f, 2.6f), 320f, "r_f8_06_axe", "{grip}: THE AXE OF AXES", 24f); /* 0.5.5: kept for the end */ Slam("THE AXE OF AXES", "SWING IT. TRIGGER: PLAY IT"); Supply("soda", "item1"); Tale("h_f8_10_wake"); yield return Again ? .3f : 2.4f; HoardRock.Asleep = false; Cue("boss1", true); Heat(-1f); Slam("HOARD ROCK", "HE JUST LIKES HAVING IT", false); yield return 3f; Tale("r_f8_10_fuse"); Goal("SHOOT THE RED FUSE");
            int amps = Marks("fuse"), blown = 0; int[] sets = { 1 << 1, 1 << 2 | 1 << 3, 1 << 4 | 1 << 5, 1 << 6 }; int set = 0; Tell("f8live", sets[0]); bool open = false, fire = false; float t = 0f, gift = 16f, since = 0f; int gifts = 0;
            while (!rock.Dead)
            {
                t += Dt; since += Dt; int left = Left("fuse_amp"); if (amps - left > blown) { blown = amps - left; since = 0f; him.Blown(blown); if (blown == 1) { Say("h_f8_10_amp"); } int still = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is FuseAmp && (FuseAmp.Live >> f.Variant & 1) != 0) still++; if (still == 0 && set < sets.Length - 1) { set++; Tell("f8live", sets[set]); } if (blown == 3 || blown == 5) { Foe("sirrender", "foe7"); Foe(blown == 3 ? "treasurejest" : "shortfuse", "foe4"); } }
                bool now = rock.Is(PitMood.Open); if (now != open) { open = now; Goal(open ? "HIS CHIN IS DOWN, SHOOT" : left > 0 ? "SHOOT THE NEXT RED FUSE" : "DODGE, HIS CHIN WILL DROP"); if (open) Slam("GOLD RUSH", "SHOOT HIM NOW"); } if (!fire && t > 11f) { fire = true; Tale("r_f8_10_fire"); }
                if (left == 0 && !open && since > 7.5f || left == 0 && rock.Share <= HoardRock.One + .005f && since > 3.5f) break; if (t > gift) { gift = t + 15f; gifts++; Toss("ammo", rock.Pos, rock.Radius + 1.5f); Supply("soda", gifts % 2 == 0 ? "item3" : "item4"); } if (since > 40f) foreach (var f in Run.Foes) if (!f.Dead && f.Brain is FuseAmp && (FuseAmp.Live >> f.Variant & 1) != 0) { since = 0f; f.Wound(999f, f.Middle, Vector3.zero, PitPain.Bash, -1, 0f); break; } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != rock) Run.Kill(f, -1, Vector3.up); Tell("f8live", 0); Goal(""); Tale("h_f8_10_up"); yield return .4f;
        }

        // ---------------------------------------------------------------- 10: in the air

        IEnumerator Sky()
        {
            bool fresh = rock == null || rock.Dead || !Run.Foes.Contains(rock); if (fresh) Veil(1f, .1f); yield return Come("10", "", "", false, "hoardrock"); Heat(0f); HoardRock.Asleep = false; if (fresh) { rock = Foe("hoardrock", "boss", 1, 1f, null, false); if (rock == null) yield break; rock.Hp = rock.Most * HoardRock.One; } var him = (HoardRock)rock.Brain; if (!fresh) { him.Rises(); Slam("HE CAN FLY", "HE HATES GETTING UP", false); yield return 2.2f; Tale("r_f8_10_fly"); Look(Mark("bell1"), 2f); yield return 2.4f; Veil(1f, .4f); yield return .5f; }
            Tell("f8seat", 2); Supply("ammo", "item1"); yield return .3f; Veil(0f, .6f); Cue("boss2", true); Heat(-1f); Goal("SHOOT HIM FROM THE SADDLE"); Slam("IN THE AIR", "STEER OUT OF THE FIRE", false); if (Him != null && him.Act_ == 1) him.Tell_(2); bool open = false, scale = false; float t = 0f, gift = 20f; bool girl = false;
            while (!rock.Dead && rock.Share > HoardRock.Two + .003f)
            {
                t += Dt; if (!girl && t > 6f) { girl = true; Tale("h_f8_10_girl"); } bool now = rock.Is(PitMood.Open); if (now != open) { open = now; Goal(open ? "SHOOT THE MISSING SCALE" : "STEER OUT OF THE FIRE"); if (open && !scale) { scale = true; Tale("r_f8_10_scale"); Slam("ONE SCALE IS MISSING", "ON HIS CHEST"); } } if (t > gift) { gift = t + (Hard ? 12f : 18f); Tell("f8feed", 0); if (t < 30f) Slam("SADDLE BAG", "AMMO AND SOMETHING TO DRINK", false); } if (t > 120f && (int)(t / 6f) != (int)((t - Dt) / 6f)) rock.Hp = Mathf.Max(rock.Most * HoardRock.Two, rock.Hp - rock.Most * .05f); yield return null;
            }
            him.Falls_(); Run.Hazards.Clear(); Run.Shots.Clear(); Sting("win"); Heat(0f); Goal(""); Slam("HE COMES DOWN", "ALL FORTY METERS OF HIM"); yield return 3.4f; Veil(1f, .8f); yield return 1f; Tell("f8seat", 0); Finish(); yield return .2f;
        }

        // ---------------------------------------------------------------- 11: one chord

        IEnumerator OneChord()
        {
            Veil(1f, .1f); yield return Come("11", "boss3", "", true); Heat(0f); chords = 0; rock = Foe("hoardrock", "boss", 2, 1f, null, false); var him = rock == null ? null : (HoardRock)rock.Brain; Stand("harp", "harp", Mark("harp"), MarkYaw("harp")); Tell("base", 0, 0, Vector3.zero, "harp|hum"); Stand("grip", "harpgrip", Mark("string"), MarkYaw("string")); Tell("f8string", 1); Stand("ashley", "ashley", Mark("ashley"), MarkYaw("ashley")); Tell("base", 0, 0, Vector3.zero, "ashley|shy"); yield return .4f; Veil(0f, 1.2f); Tale("r_f8_11_string"); Slam("THE LAST STRING", "{grip} WITH BOTH HANDS, PULL", false); int tugs_ = 0; Pulled = n => { if (n == tugs_) return; tugs_ = n; if (n % 3 == 1 && him != null) him.Plays("tug", false); }; Errand = Run.OnFloor(Mark("string") + Quaternion.Euler(0f, MarkYaw("string"), 0f) * Vector3.back * .6f); yield return ByHands(3, "grip", "string", "{grip}, BOTH HANDS: PULL", "r_f8_11_string", 45f, 180f); Pulled = null; Errand = null; Goal(""); Say("h_f8_11_string"); him?.Plays("letgo", true); yield return .5f; Tell("f8string", 2); Away("grip"); Act("harp", "strum"); Noise("boom", Mark("harp"), 1f); Slam("TWANG", "THE HARP HAS IT BACK"); yield return 2.4f; him?.Plays("cry", true);
            // She will not come on stage. So one goes to her.
            Cue("breath", true); Tell("base", 0, 0, Vector3.zero, "ashley|breathe"); var nose = Mark("nose"); Tale("r_f8_11_nose"); Look(nose, 3f); Slam("STAGE FRIGHT", "HAND ON HER NOSE. BREATHE", false); Errand = Run.OnFloor(nose + PitNav.Flat(Mark("stage") - nose).normalized * .8f); yield return ByHands(2, "ashley", "nose", "HAND ON NOSE: BREATHE", "r_f8_11_nose", 45f); Errand = null; Tell("base", 0, 0, Vector3.zero, "ashley|proud"); Act("ashley", "nuzzle", false); Slam("SHE IS READY", ""); yield return 1.4f;
            // On four.
            Tell("f8crowd", 1); var axe = Mark("axe"); yield return Offer("axeofaxes", axe, MarkYaw("axe"), "r_f8_11_axe", "{grip}: THE AXE OF AXES", 20f); chords = 0; Goal("TRIGGER: PLAY THE CHORD"); Errand = Mark("stage"); Act("ashley", "count", false); yield return Wait(() => chords > 0, "r_f8_11_axe", null, () => Tell("f8chord", 0, 0, Mark("stage") + Vector3.up * 1.2f), Alone_ ? 5f : 25f); Goal(""); Cue("onechord", true); Tell("f8axe", 1); Act("ashley", "chord", false); Veil(.9f, .06f, true); Tell("f8crowd", 2); Slam("ONE CHORD", "LOUD ENOUGH FOR EVERYBODY"); Dim(1.25f, 3f); yield return .3f; Veil(0f, 2.6f, true); him?.Plays("listen", true); yield return 4.2f; Say("h_f8_11_cry"); him?.Plays("cry", true); yield return 5f; Tell("base", 0, 0, Vector3.zero, "ashley|cheer"); yield return 3.4f; Tell("fireworks"); him?.Plays("again", false); Say("h_f8_11_again"); yield return 3f; him?.Plays("listen", true); Say("r_f8_11_again"); int before = chords; Goal("TRIGGER: ONCE MORE"); yield return Wait(() => chords > before, null, null, () => Tell("f8chord", 0, 0, Mark("stage") + Vector3.up * 1.2f), Alone_ ? 5f : 20f); Goal(""); Act("ashley", "chord", false); Veil(.7f, .06f, true); yield return .2f; Veil(0f, 2f, true); Tell("fireworks"); yield return 5f; him?.Plays("die", true); Sting("win"); Slam("HOARD ROCK", "SLEEPS. WITH MUSIC, THIS TIME"); yield return 5f; Errand = null; Veil(1f, 1f, true); yield return 1.2f;
        }

        // ---------------------------------------------------------------- the way home

        IEnumerator RideHome()
        {
            Veil(1f, .1f, true); yield return Come("08", "ride", "", true); Heat(0f); Tell("f8axe", 1); Tell("f8seat", 3, 31); yield return .3f; dragon?.Roll(9f); Dim(1.2f, .1f); Veil(0f, 2.2f, true); yield return 1.6f; Slam("THE POWER CHORD", "YOU HAVE IT BACK"); Tell("fireworks"); for (int i = 0; i < 4; i++) dragon?.Ring(70f + 45f * i, i % 2 == 0 ? 4f : -4f, i - 1f); yield return 5f; Say("r_f8_12_home"); yield return 7f; Say("h_f8_12_bye"); yield return 6f; Tell("fireworks"); chords = 0; Goal("TRIGGER: ONE LAST CHORD"); yield return Wait(() => chords > 0, null, null, null, Alone_ ? 4f : 14f); Goal(""); Tell("f8chord", 0, 0, dragon == null ? Mark("fly") : dragon.Seat(0) + Vector3.up + Vector3.forward); Sting("win", 3f); Slam("HEAVY MEDIEVAL", "THE REALM SAYS THANKS"); Tell("fireworks"); yield return 6f; Veil(1f, 1f, true); yield return 1f; Tell("f8seat", 0);
        }
    }
}
#endif
