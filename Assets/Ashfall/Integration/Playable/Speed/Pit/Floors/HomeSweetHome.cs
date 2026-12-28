#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor10(Dictionary<string, Func<PitScript>> table);
        static partial void Floor10(Dictionary<string, Func<PitScript>> table) { table["home-sweet-home"] = () => new Floors.HomeSweetHome(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 10, HOME SWEET HOME: the band comes home with all five parts, plugs in, plays the biggest chord there is, and shrinks to three centimeters. The last enemy was on the wall all the time: THE OFF SWITCH, who turns the music down at ten.
    /// One new thing per room: a cable to plug in, four pedals to jump on, a ride along a guitar cable, a whale to hold on to, trophies that fire, a robot to tame, the click and the dark, cymbals to bounce on, nine old enemies at your side, a boss who dims, one who mutes, and five cables that make him hum along.
    /// This file tells the story (host); HomeSweetHomeShow.cs does what every machine sees and feels by itself, HomeSweetHomeRide.cs what rolls, swims and bounces, HomeSweetHomeBand.cs the friends and the instruments; HomeSweetHomeCoach.cs knows hands, buttons and the test players.
    /// </summary>
    internal sealed partial class HomeSweetHome : PitScript
    {
        internal override string Slug { get { return "home-sweet-home"; } } internal override string Title { get { return "HOME SWEET HOME"; } } internal override int Number { get { return 11; } } internal override float ParMinutes { get { return 18f; } } internal override string Club { get { return "axe"; } } internal override bool Grooves { get { return true; } }
        internal override string[] Cast { get { PitBrains.Has("dustbunny"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "dustbunny", "termite", "sparkplug", "moth", "remote", "clip", "vacuumtube", "offswitch", "offopen", "offlamp", "pufferpunk", "oddsock", "baggageclaim", "colonelkernel", "subwoofer", "headliner", "angler", "supernova", "earworm", "hoardrock", "kingconga" }; } }
        internal override string[] Things { get { return new[] { "drumkit", "playbass", "playguitar", "playkeys", "micstand", "walkie", "stomp_fuzz", "stomp_wah", "stomp_echo", "stomp_trem", "pedallamp", "whale", "trophystand", "shirtgun", "hailgun", "raygun_echo", "chainguitar", "bow", "grapple", "fuse", "fusebox", "greenlamp", "cymbal", "cable_low", "cable_echo", "cable_hook", "cable_power", "cable_beat", "jackhole", "playpedal_a", "playpedal_b", "playpedal_c", "lamp_red" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "plug in", PlugIn), B("01b", "three centimeters", Small), B("02", "pedal town", PedalTown), B("03", "cable car", CableCar), B("04", "fish tank", FishTank), B("05", "the shelf", TheShelf), B("06", "VACUUM TUBE", MouseTrap), B("07", "ten o'clock", TenOClock), B("08", "drum kit mountains", DrumMountains), B("09", "everybody", Everybody_), B("10", "THE OFF SWITCH", Polite), B("10", "the silence", Silence), B("11", "loud", Loud), B("11b", "home", HomeAgain) };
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
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > (Run.Quiet && Here == "08" ? 9f : Enough)) /* the puppets of the lab have no wings */ { Lift(); Tell("move", to, 1); break; } if (Alone_ && t % 20f < Dt && t > 10f) foreach (var b in Run.Bodies) Debug.Log("HOME far from " + room + " after " + Mathf.RoundToInt(t) + " s: " + (b.Feet - PitStage.Home).ToString("0.0") + " box " + Run.Floor.BoxAt(b.Feet) + " net " + Run.Floor.Nav.RoomAt(b.Feet) + (b is PitPuppet p ? " " + p.Pilot.Doing + ", " + p.Pilot.Where : "")); yield return null; } }
            if (room == "10" || room == "11") Net9(room == "10" ? 258f : 158f); var way = RoomNow >= 0 ? Run.Floor.DoorBetween(RoomNow, to) : null; yield return Enter(room); if (way != null && way.Open) { for (float t = 0f; t < 3f; t += Dt) { bool free = Inside(to); foreach (var b in Run.Bodies) free &= !b.Standing || PitNav.Flat(b.Feet - way.At).magnitude > .9f; if (free) break; yield return null; } Tell("door", Run.Floor.Doors.IndexOf(way), 0); } int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Errand = null; if (cue != "") Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        /// <summary>Behind the net the table goes on, but it is only there to be looked at: nobody walks there and nothing is put there.</summary>
        void Net9(float z) { if (net9 == z) return; net9 = z; var at = PitStage.Home + new Vector3(59f, 27.5f, 0f); for (float s = z - 28f; s < z - .2f; s += .5f) Run.Floor.Nav.Shut(at + Vector3.forward * s, 0f, 100f, true); } float net9;
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind near somebody, three in the whole room; what was left behind in another one does not count, nor what nobody fetched for long.</summary>
        void Supply(string what, string mark) { int n = 0; foreach (var i in Run.Items.All) { if (i.Gone || i.What != what || i.Age > 45f || i.Had.Count > 0 || Run.Floor.RoomAt(i.At) != RoomNow) continue; if (++n >= 3) return; foreach (var b in Run.Bodies) if (b.Standing && Vector3.Distance(b.Feet, i.At) < 16f) return; if (HasMark(mark) && Vector3.Distance(Mark(mark), i.At) < 2f) return; } if (HasMark(mark)) Give(what, mark); }
        /// <summary>On the big table: it lands some steps in front of whoever needs it most, never far away in a corner.</summary>
        void Drop_(string what) { int n = 0; foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 40f && i.Had.Count == 0) n++; if (n >= 2 + Run.Players) return; PitBody who = null; foreach (var b in Run.Bodies) if (b.Standing && (who == null || b.Health < who.Health)) who = b; if (who == null) return; var way = PitNav.Flat(who.Look).normalized; for (int k = 0; k < 9; k++) { var p = who.Feet + Quaternion.Euler(0f, (k + 1) / 2 * (k % 2 == 0 ? 35f : -35f), 0f) * way * 5f; int at = Run.Floor.Nav.NearestHere(p, 1.5f, false, RoomNow); if (at < 0) continue; var to = Run.Floor.Nav.Place(at); if (HasMark("boss2") && Mark("boss2").z - to.z < (him != null && him.Kind == "offswitch" ? 15f : 27f)) continue; /* never where its arms reach */ Run.Items.Put(what, to, 0f, false); return; } }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Left(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Whoever still has to be beaten: not things.</summary>
        int Alive_ { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) n++; return n; } }
        void Finish(string but = null) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind != but) Run.Kill(f, -1, Vector3.up); }
        void Set(PitBody b, Vector3 at, float yaw) { Tell("lift", b.Index, Mathf.RoundToInt(yaw), at); }
        IEnumerator Reach(Vector3 goal, float yaw, Func<PitBody, bool> there, string help, float most = Enough)
        {
            Errand = goal; float t = 0f, some = 0f; bool said = false; while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help * .5f) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 25f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Set(b, goal, yaw); yield return .3f; break; } yield return null; } Errand = null; Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, string mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Mathf.Min(Help, most * .5f)) { said = true; if (help != null) Say(help); if (mark != null) Tell("point", 1, 0, Mark(mark)); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f)
        {
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Alive_ > left && t < most) { t += Dt; if (Alive_ != had) { had = Alive_; still = 0f; } else still += Dt; if (!said && still > Help * .6f) { said = true; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) { Tell("point", 1, 0, f.Middle); if (Run.Quiet) Note("left in " + Here + ": " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Rig.Action); break; } } if (still > Enough * .6f) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing) { if (Run.Quiet) Debug.Log("HOME crew takes " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0")); Run.Kill(f, -1, Vector3.up); } break; } yield return null; } if (said) Tell("point", 0);
        }
        /// <summary>Something hands have to do (HomeSweetHomeCoach). Goes on when it is done; after a while the crew helps.</summary>
        IEnumerator ByHands(int kind, string prop, string mark, string goal, string help, float most = 60f) { var at = Mark(mark); share = 0f; if (goal != null) Goal(goal); Tell("grab", kind, Mathf.RoundToInt(MarkYaw(mark)), at, prop); yield return Wait(() => share >= 1f, help, mark, null, most); Tell("grab", 0); }
        float share;
        void Look(Vector3 at, float seconds) { Tell("look", Mathf.RoundToInt(seconds * 10f), 0, at); }
        void Veil(float to, float seconds, bool light = false) { Tell("veil", Mathf.RoundToInt(to * 100f), light ? 1 : 0, new Vector3(seconds, 0f, 0f)); }
        int Share_(int n) { return Mathf.Max(1, Mathf.RoundToInt(n * (Easy ? .65f : Hard ? 1.25f : 1f) * (1f + .35f * (Run.Players - 1)))); }
        int Most_(int n) { return Easy ? Mathf.Max(1, n - 1) : n + (Hard ? 1 : 0) + (Run.Players - 1); }
        /// <summary>One of these marks that nobody stands next to.</summary>
        string Far_(string[] from, float least = 5f) { for (int k = 0; k < 8; k++) { string m = from[Dice.Next(from.Length)]; var at = Mark(m); if (All(b => Vector3.Distance(b.Feet, at) > least)) return m; } return from[0]; }
        /// <summary>The mark of these that is nearest to somebody, but not next to them: what comes, comes to where the players are.</summary>
        string Near_(string[] from, float least = 7f) { string best = from[0]; float most = 1e9f; foreach (string m in from) { var at = Mark(m); float d = 1e9f; foreach (var b in Run.Bodies) if (b.Standing) d = Mathf.Min(d, Vector3.Distance(b.Feet, at)); if (d < least) d += 60f; d += 9f * (float)Dice.NextDouble(); if (d < most) { most = d; best = m; } } return best; }
        /// <summary>So many in all, never more than so many at once, out of these marks.</summary>
        IEnumerator Stream(string kinds, int total, int most, float every, params string[] from) { var who = kinds.Split(','); int all = Share_(total), n = 0; while (n < all) { if (Alive_ < Most_(most)) { Foe(who[n % who.Length], Far_(from)); n++; yield return every * (.7f + .6f * (float)Dice.NextDouble()); } else yield return .15f; } }
        static string[] Row(string prefix, int from, int to) { var r = new string[to - from + 1]; for (int i = from; i <= to; i++) r[i - from] = prefix + i; return r; }
        /// <summary>A gun in sight, ammunition behind it.</summary>
        IEnumerator Gun(string near, params string[] guns) { armed9 = true; yield return Arm(Pull(guns), near, null, "{grip}: TAKE THE GUN", 18f, true); } bool armed9; /* whoever begins the night in the middle of it has none yet */ IEnumerator Gun9() { if (!armed9) yield return Gun("start1", "m60", "fal", "akm", "drum45"); }


        /// <summary>For the test: what goes on.</summary>
        void Note(string what) { var p = Run.Bodies.Count > 0 ? Run.Bodies[0] as PitPuppet : null; Debug.Log("HOME " + what + (p == null || p.Pilot == null ? "" : ", pilot " + p.Pilot.Doing + " at " + (p.Feet - PitStage.Home).ToString("0.0") + ", " + p.Pilot.Where + ", " + p.Pilot.Bag)); }
        /// <summary>A line, but not into the silence: what would be cut off is said when the sound is back.</summary>
        void Speak(string line) { if (Again) return; if (clicks && (HomeWorld.Hole || toClick < 2.8f)) waiting.Add(line); else Say(line); } readonly List<string> waiting = new List<string>();
        /// <summary>Until the music is so far in this cue; without music the same time by the clock.</summary>
        IEnumerator Music(string cue, float second) { float t = 0f; while (true) { t += Dt; var s = Run.Score; bool on = s != null && !Run.Quiet && s.Now == cue; if (on ? s.InLoop >= second : s == null || Run.Quiet ? musicAt >= second : t > 3f) break; if (!on) musicAt += Dt; if (t > second + 6f) break; yield return null; } musicAt = Mathf.Max(musicAt, second); }
        float musicAt; void Play_(string cue) { musicAt = 0f; Cue(cue, true); }
        static bool Does(PitFoe f, string clip) { return f != null && !f.Dead && f.Rig != null && f.Rig.Action == clip; }

        // ---------------------------------------------------------------- 01: everything is where it was

        static readonly string[] partName = { "THE LOW END", "THE ECHO", "THE HOOK", "THE POWER CHORD", "THE BEAT" }, partSays = { "WALTER SENT IT BACK", "ALL THE WAY FROM SPACE", "NOBODY FORGETS THIS ONE", "HEAVY, AND WORTH IT", "RIGHT ON TIME" };
        IEnumerator PlugIn()
        {
            yield return Come("01", "r01", ""); Heat(0f); NoGuns("HOME", "NO GUNS IN THE BAND ROOM"); Tale("r_f10_01_home"); yield return Again || Alone_ ? .8f : 5.4f; Tell("f10leads", 1, 1); Tell("f10lead", 1, 1, Mark("exit") + Vector3.up * 1.02f); Goal("{grip}: PLUG THE CABLE IN"); Tale("r_f10_01_plug"); Errand = Mark("exit"); yield return Wait(() => In_(1), "r_f10_01_plug", null, () => Tell("f10lead", 1, 3), Alone_ ? 40f : 90f); Errand = null; Goal("");
            Play_("plug"); for (int k = 0; k < 5; k++) { yield return Music("plug", k * 2.2222f); Tell("f10part", k + 1); Slam(partName[k], partSays[k]); } yield return Music("plug", 11.05f); Tell("f10part", 6); Slam("ALL FIVE", "THAT IS A BIG CHORD"); yield return Music("plug", 12.1f); Tale("r_f10_01_big"); yield return Music("plug", 14.2f); Veil(1f, 1f, true); yield return 1.15f;
        }

        // ---------------------------------------------------------------- 01b: the same room, a little bigger

        IEnumerator Small()
        {
            Veil(1f, .1f, true); yield return Come("01b", Again ? "quiet" : "", "", true); Heat(0f); yield return .5f; Veil(0f, 2f, true); yield return 1.4f; Slam("WE SHRANK", "YOU ARE THREE CENTIMETERS TALL", false); yield return Again ? .4f : 2.4f; Look(Mark("mouth1"), 5f); Tell("f10talk", 60); Tale("r_f10_01b_where"); yield return Again || Alone_ ? .4f : 5.2f; if (!Again) Cue("quiet"); yield return Gun("start1", "hand50", "1911", "magnum", "tec9"); Supply("ammo", "item1");
            if (!Again) { Dim(.38f, .5f); Noise("lamp_out", Mark("high1"), 1f); Tale("o_f10_01b_hello"); yield return Alone_ ? 1f : 4.6f; Dim(1f, 1.2f); }
            Cue("r02"); Heat(-1f); Slam("DUST BUNNIES", "TICKLE ONE, GET TWO", false); Tale("r_f10_01b_dust"); Goal("SHOOT THE DUST BUNNIES"); yield return Stream("dustbunny", 7, 4, .8f, "foe1", "foe2", "foe3", "foe5", "foe7", "foe8"); yield return Clear(1); Supply("soda", "item2"); yield return Stream("dustbunny,dustbunny,termite", 5, 5, .7f, "foe3", "foe4", "foe6", "foe8", "foe1"); yield return Clear(); yield return Breath(.6f, "ammo", "item3"); Goal("TO PEDAL TOWN");
        }

        // ---------------------------------------------------------------- 02: four switches, four tricks

        static readonly string[] pedal = { "FUZZ", "WAH", "ECHO", "TREMOLO" }, pedalSays = { "YOU HIT MUCH HARDER", "THEY SWAY, AND THEY MISS", "EVERY HIT COMES TWICE", "THEY MOVE IN SLICES" }, pedalGoal = { "{jump}: ON THE ORANGE ONE", "{jump}: ON THE GREEN ONE", "{jump}: ON THE BLUE ONE", "{jump}: ON THE VIOLET ONE" };
        IEnumerator PedalTown()
        {
            yield return Come("02", "r02", ""); foreach (int k in new[] { 1, 2, 3, 4 }) { var m = Mark("stomp" + k) - PitStage.Home; Run.Floor.Nav.Blot(PitStage.Home + new Vector3(m.x - 4.2f, -1f, m.z - 9.1f), PitStage.Home + new Vector3(m.x + 4.2f, .3f, m.z + 2f)); } /* the hollow under each pedal: who leapt in there was hit by nobody and came out no more */ Heat(-1f); Supply("ammo", "item1"); yield return Gun("start1", "mp9", "cx4", "uzis", "mk18"); Slam("PEDAL TOWN", "FOUR SWITCHES, FOUR TRICKS"); Tale("r_f10_02_town"); string[] waves = { "dustbunny,termite,dustbunny,termite,dustbunny,termite", "termite,dustbunny,termite,dustbunny,termite,sparkplug", "sparkplug,dustbunny,termite,dustbunny,sparkplug", "termite,remote,termite,dustbunny,dustbunny" };
            for (int k = 1; k <= 4; k++)
            {
                Tell("f10live", 1 << k); Goal(pedalGoal[k - 1]); Errand = Step_(k); string[] from = Nearest_("foe", 8, Mark("stomp" + k), 4); int was = stamped; bool said = false; var list = waves[k - 1].Split(','); int all = Share_(list.Length), sent = 0; float t = 0f, next = 1.2f, done = 0f; while (true)
                {
                    t += Dt; if (stamped != was && !said) { said = true; Errand = null; Slam(pedal[k - 1], pedalSays[k - 1]); if (k == 1) Tale("r_f10_02_fuzz"); Goal("NOW SHOOT THEM"); } if (t > next && sent < (said || t > 40f ? all : Mathf.Min(2, all)) && Alive_ < Most_(4)) /* the rest waits for the pedal: one wants to see what it does */ { next = t + 1.1f; Foe(list[sent % list.Length], Far_(from, 6f)); sent++; } if (!said && t > (Alone_ ? 26f : Help)) { if (t - Dt <= (Alone_ ? 26f : Help)) { Say("r_f10_02_town"); Tell("point", 1, 0, Mark("stomp" + k) + Vector3.up); } if (Alone_ || t > Enough) Tell("f10stomp", k, 1); }
                    if (sent >= all && Alive_ == 0 && (said || (done += Dt) > 14f)) break; if (sent >= all && t > 80f) { yield return Clear(0, 20f); break; } yield return null;
                }
                Errand = null; Tell("point", 0); Sting("clear"); Supply(k % 2 == 1 ? "soda" : "ammo", Near_(Row("item", 1, 4), 0f)); yield return .9f;
            }
            Tell("f10live", 30); Tale("r_f10_02_all"); Slam("ALL FOUR", "THE WHOLE TOWN IS YOURS"); Goal("USE ALL FOUR PEDALS"); Tale("o_f10_02_noise"); yield return Stream("remote,sparkplug,dustbunny,termite,dustbunny,termite,sparkplug", 8, 5, .8f, Row("foe", 1, 8)); yield return Clear(); Tell("f10live", 0); yield return Breath(.8f, "soda", "item4"); Goal("UP THE LONG PEDAL");
        }
        /// <summary>Where one stands beside a switch.</summary>
        Vector3 Step_(int k) { return Run.OnFloor(Mark("stomp" + k) + Vector3.up * .3f); }
        /// <summary>The marks of a kind that are nearest to a place.</summary>
        string[] Nearest_(string prefix, int many, Vector3 to, int n) { var list = new List<string>(Row(prefix, 1, many)); list.Sort((a, b) => (Mark(a) - to).sqrMagnitude.CompareTo((Mark(b) - to).sqrMagnitude)); return list.GetRange(0, Mathf.Min(n, list.Count)).ToArray(); }

        // ---------------------------------------------------------------- 03: along the guitar cable

        const float Way9 = 500f; IEnumerator CableCar()
        {
            yield return Come("03", "quiet", "ONTO THE CABLE CAR"); Heat(0f); Tell("f10train", 1); var deck = Mark("deck1"); Supply("ammo", "item1"); float in_ = Mark("gate1").x - .2f; yield return Reach(deck, 270f, b => b.Feet.x < in_, "r_f4_arrows", Alone_ ? 16f : 45f); Tell("f10gate", 1); Slam("CABLE CAR", "OVER THE PIZZA AND FAR AWAY"); Tale("r_f10_03_car"); Goal("{grip}: HOLD THE STRAPS"); Tell("grab", 5, 270, Mark("hand1"), "straps"); yield return Wait(() => share >= 1f, "r_f10_03_car", null, null, Alone_ ? 12f : 45f); Tell("grab", 0);
            Cue("r03", true); Heat(-1f); Tell("f10run", 680, 80); Slam("HOLD ON", "NO BRAKES, NO DRIVER", false); Goal("SHOOT WHAT CLIMBS IN"); float t = 0f, next = 3.5f, wave = 7f, had = -1f, still = 0f; int sock = 0, n = 0;
            while (train != null && train.Dist < Way9 - .4f && t < 140f)
            {
                t += Dt; float left = Way9 - train.Dist; if (train.Dist > had + .01f) { had = train.Dist; still = 0f; } else if ((still += Dt) > 6f && t > 10f) break;
                if (t > wave && sock < 6 && left > 90f) { sock++; wave = t + 10.5f; Tell("f10sock", sock); if (sock == 1) { Tale("r_f10_03_socks"); Slam("LOST SOCKS", "THIS IS WHERE THEY GO", false); } if (sock == 3) Supply("soda", "deck1"); if (sock == 5) Supply("ammo", "item3"); }
                if (t > next && left > 75f && Alive_ < Most_(5)) { next = t + (Easy ? 5.2f : Hard ? 2f : 2.6f); n++; if (!Easy && n % 5 != 3) Foe(n % 4 == 2 ? "termite" : "moth", Far_(n % 4 == 2 ? Row("foe", 1, 8) : Row("high", 1, 8), 3f)); if (n % 5 == 3) { Foe("dustbunny", Far_(Row("foe", 1, 8), 2.4f)); Foe("dustbunny", Far_(Row("foe", 1, 8), 2.4f)); } else if (n % 5 == 0) Foe("termite", Far_(Row("foe", 1, 8), 2.4f)); else Foe("moth", Far_(Row("high", 1, 8), 3f)); } yield return null;
            }
            Finish(); Tell("f10gate", 0); Heat(0f); Noise("thump", deck, .8f); yield return Breath(1f, "soda", "item4"); Slam("END OF THE LINE", "MIND THE GAP"); Goal("TO THE FISH TANK");
        }

        // ---------------------------------------------------------------- 04: somebody you know

        IEnumerator FishTank()
        {
            yield return Come("04", "r04", ""); Flood(PitStage.Home.y + 5.4f, new Color(.03f, .20f, .28f), .022f); Give(PitPowers.Swim); Supply("ammo", "item1"); yield return Gun("start1", "mp5", "ump", "p90", "vec"); Slam("FISH TANK", "JUMP IN, IT IS WARM"); Tale("r_f10_04_tank"); Goal("SWIM, SHOOT THE PUFFERS"); bath9 = true; yield return Together(Tank9(), Dry_()); Supply("soda", "item4"); yield return Breath(.8f, "ammo", "item4"); Goal("OUT AT THE FAR END");
        }
        bool bath9; IEnumerator Tank9()
        {
            yield return Puffers(8, 5, "high1", "high7", "high8", "high4", "high6"); yield return Clear(1); Supply("soda", "item2");
            Tell("f10walter", 1); Sting("sting", 1.5f); Slam("BIG WALTER", "NOW IN BATH SIZE"); Look(Mark("swim1"), 3f); Tale("r_f10_04_walter"); Goal("{grip} WALTER ONCE: HE CARRIES YOU"); Supply("ammo", "item3"); yield return 3f; yield return Puffers(16, 8, Row("high", 1, 8)); yield return Clear(); bath9 = false;
        }
        IEnumerator Puffers(int total, int most, params string[] from) { int all = Share_(total), n = 0; while (n < all) { if (Alive_ < Most_(most)) { var f = Foe("pufferpunk", Far_(from, 5f), 0, Easy ? .7f : 1.2f); if (f != null) Tell("f10small", f.Id, 50); n++; yield return Easy ? .8f : .5f; } else yield return .15f; } }
        /// <summary>Whoever stays dry for long has company up there, until he jumps in.</summary>
        IEnumerator Dry_() { float dry = 0f; int n = 0; while (bath9) { bool any = false; foreach (var b in Run.Bodies) any |= b.Standing && b.Feet.y > Run.Water.Top - .5f; dry = any ? dry + Dt : Mathf.Max(0f, dry - 2f * Dt); int up = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "moth") up++; if (dry > (n == 0 ? 7f : 9f) && up < 2 && n < (Easy ? 4 : 8)) { dry = 0f; n++; Foe("moth", Near_(Row("over", 1, 4), 3f)); if (n == 2) Goal("INTO THE WATER"); } yield return null; } }

        // ---------------------------------------------------------------- 05: what we won

        IEnumerator TheShelf()
        {
            yield return Come("05", "r05", ""); Unflood(); Give(PitPowers.None); Heat(-1f); Supply("ammo", "item1"); Tell("f10ready", 126); Slam("THE SHELF", "SIX TROPHIES, ONE SHOT EACH"); Tale("r_f10_05_shelf"); Goal("{jump}: ON A YELLOW PAD"); string[] waves = { "termite,termite,dustbunny,termite,dustbunny", "dustbunny,termite,dustbunny,clip,termite", "sparkplug,termite,termite,sparkplug,termite", "clip,dustbunny,termite,clip,dustbunny,termite", "remote,termite,termite,sparkplug,dustbunny", "remote,clip,sparkplug,termite,termite,dustbunny,dustbunny" };
            for (int k = 1; k <= 6; k++)
            {
                var from = Nearest_("foe", 8, Mark("trophy" + k) + Vector3.forward * 5f, 3); int was = fired_; var list = waves[k - 1].Split(','); int all = Share_(list.Length); for (int i = 0; i < all; i++) { while (Alive_ >= Most_(6)) yield return .2f; Foe(list[i % list.Length], from[i % from.Length]); yield return .35f; } if (k == 2) Tale("o_f10_05_terms"); if (k == 2) Goal("LURE THEM TO A TROPHY"); if (k == 3) Slam("HALFWAY", "THEY ALL STILL WORK"); yield return Clear(k == 6 ? 0 : Easy ? 1 : 2); Supply(k % 2 == 1 ? "soda" : "ammo", "item" + Mathf.Clamp((k + 1) / 2 + (k % 2 == 0 ? 1 : 0), 1, 4)); if (k == 4) Goal("ON ALONG THE SHELF");
            }
            Tell("f10ready", 0); yield return Breath(.8f, "soda", "item4"); Goal("INTO THE CURTAIN");
        }

        // ---------------------------------------------------------------- 06: it only wants to clean

        PitFoe tube; IEnumerator MouseTrap()
        {
            yield return Come("06", "quiet", ""); Give(PitPowers.None); Heat(0f); tube = Foe("vacuumtube", "boss", 0, Easy ? 1.15f : 1.6f, null, false); if (tube == null) yield break; var him = (VacuumTube)tube.Brain; him.Asleep = true; Look(tube.Pos + Vector3.up * 3f, 4f); Tale("r_f10_06_vac"); Supply("ammo", "item1"); yield return Gun("start1", "m1014", "fal", "akm", "drum45"); yield return Again ? .3f : 1.4f; Tale("o_f10_06_clean"); yield return Again ? .1f : 2.2f; him.Asleep = false; Play_("r06"); Heat(-1f); Slam("VACUUM TUBE", "FIVE TUBES, NO PATIENCE", false); Goal("LET IT HIT THE WALL, THEN SHOOT THE TUBES"); Supply("soda", "item2");
            float t = 0f, gift = 12f, adds = 15f, note = 0f; bool open = false, told = false; int gifts = 0; while (!tube.Dead && !him.Tamed)
            {
                t += Dt; bool now = Does(tube, "tellbolt") || Does(tube, "bolt") || Does(tube, "over") || Does(tube, "crash") || Does(tube, "stuck"); if (now != open) { open = now; Goal(open ? "SHOOT THE GLOWING TUBES" : him.Broken < 2 ? "LET IT HIT THE WALL, THEN SHOOT THE TUBES" : "{jump}: OVER THE BRUSHES"); if (open && !told) { told = true; Slam("THE TUBES", "THEY GLOW, YOU SHOOT"); } } if (Alone_ && t > note) { note = t + 15f; Note("tube " + Mathf.RoundToInt(t) + " s: he has " + tube.Share.ToString("0.00") + ", broken " + him.Broken); }
                if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 15f : 9f); Foe(gifts % 3 == 2 ? "sparkplug" : "dustbunny", Near_(Row("foe", 1, 8), 8f)); } if (t > gift) { gift = t + 13f; gifts++; Supply(gifts % 2 == 1 ? "ammo" : "soda", Near_(Row("item", 1, 4), 0f)); if (gifts == 4) Supply("tape", "item3"); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != tube && f.Kind != "dustbunny") Run.Kill(f, -1, Vector3.up); Run.Hazards.Clear(); Run.Shots.Clear(); Sting("win"); Goal(""); Slam("TAMED", "IT WAS ONLY LONELY"); yield return 3f; Tale("r_f10_06_ride"); Veil(1f, .3f); yield return .4f;
            him.Ride(true); Tell("f10ride", tube.Id); yield return .25f; Veil(0f, .4f); Slam("ROUND WE GO", "IT CLEANS, YOU SHOOT"); for (int i = 0; i < 5; i++) Foe("dustbunny", "ride" + (3 + i * 2)); tube.Rig?.Play("ride", 1f, true); float along = 0f, all_ = 0f; for (int i = 1; i <= 12; i++) all_ += Vector3.Distance(Mark("ride" + i), Mark("ride" + (i % 12 + 1))); float speed = 0f, stop = all_ * 10f / 12f; /* not in front of the door: whoever gets off there would stand inside it */ yield return .3f;
            for (float s = 0f; along < stop && s < 30f; s += Dt) { speed = Mathf.MoveTowards(speed, along > stop - 6f ? 1f : 5.2f, 2.4f * Dt); along += speed * Dt; Vector3 way; var at = Circle(along / all_, out way); him.Rolls(Vector3.ClampMagnitude((at - tube.Pos) * 3f + way * speed, 7f), Mathf.Atan2(way.x, way.z) * Mathf.Rad2Deg); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "dustbunny" && PitNav.Flat(f.Pos - (tube.Pos + way * 5.4f)).magnitude < 3.4f) { Noise("popstar_do_inflate", f.Pos, .8f); Run.Kill(f, -1, Vector3.up); } yield return null; }
            him.Rolls(Vector3.zero, tube.Yaw); Finish("vacuumtube"); yield return .4f; Veil(1f, .3f); yield return .4f; Tell("f10ride", 0); for (int i = 0; i < Run.Bodies.Count; i++) if (Run.Bodies[i].Standing) Set(Run.Bodies[i], Mark("exit") + new Vector3(-2.2f + 1.4f * i, 0f, -3.2f), 0f); him.Ride(false); yield return .3f; Veil(0f, .4f); yield return Breath(.6f, "soda", "item4"); Supply("ammo", "exit"); Goal("INTO THE WALL");
        }
        /// <summary>A place on the round it drives, 0 to 1, and which way.</summary>
        Vector3 Circle(float k, out Vector3 way) { float s = Mathf.Repeat(k, 1f) * 12f; int i = (int)s; Vector3 a = Mark("ride" + (i % 12 + 1)), b = Mark("ride" + ((i + 1) % 12 + 1)); way = PitNav.Flat(b - a).normalized; return Vector3.Lerp(a, b, s - i); }

        // ---------------------------------------------------------------- 07: the click

        static readonly string[] fuseAt = { "foe1", "item4", "item1", "foe8", "foe7" };
        IEnumerator TenOClock()
        {
            yield return Come("07", "r07", ""); tube = null; Heat(-1f); Dim(.14f, 1.2f); Tell("f10leads", 5, 2); Slam("TEN O'CLOCK", "LIGHTS OUT, EVERYBODY", false); Tale("o_f10_07_dark"); Supply("ammo", "start1"); yield return Again ? .5f : 3f; Speak("r_f10_07_dark"); string[] waves = { "termite,termite", "sparkplug,termite", "moth,sparkplug,moth", "sparkplug,remote,termite", "sparkplug,moth,sparkplug,termite" }; bool told = false;
            for (int k = 1; k <= 5; k++)
            {
                Tell("f10lead", k, 1, Mark(fuseAt[k - 1]) + Vector3.up * 1f); Goal(k == 1 ? "{grip}: CARRY THE FUSE" : k == 5 ? "{grip}: THE LAST FUSE" : "{grip}: THE NEXT FUSE"); var list = waves[k - 1].Split(','); int all = Share_(list.Length), sent = 0; float t = 0f, next = 1.4f; while (!In_(k) || sent < all || Alive_ > (k == 5 ? 0 : 1))
                {
                    t += Dt; if (sent < all && t > next && Alive_ < Most_(3)) { next = t + 1.6f; string kind = list[sent % list.Length]; Foe(kind, Far_(kind == "moth" ? Row("high", 1, 8) : Row("foe", 1, 8), 3.4f)); sent++; } if (!told && HomeWorld.Hole) { told = true; Slam("THE CLICK", "NO POWER, FOR THEM TOO"); Speak("r_f10_07_click"); } if (t > (Alone_ ? 30f : Enough) && !In_(k)) { Lift(); Tell("f10lead", k, 3); } if (t > 100f && Alive_ > 0) { yield return Clear(0, 15f); break; } yield return null;
                }
                if (k == 2) Supply("soda", "item1"); if (k == 3) Supply("ammo", "item2"); yield return .4f;
            }
            Slam("LIGHTS ON", "SOMEBODY WILL NOT LIKE THAT"); Dim(1f, 1f); yield return Breath(1f, "soda", "item4"); Goal("OUT TO THE DRUMS");
        }

        // ---------------------------------------------------------------- 08: the mountains

        IEnumerator DrumMountains()
        {
            Run.Floor.Nav.Blot(PitStage.Home + new Vector3(-84.3f, -1f, 299.3f), PitStage.Home + new Vector3(-71.7f, 2.6f, 314.7f)); /* under the big drum */ yield return Come("08", "r08", ""); Dim(1f, .3f); Heat(-1f); Supply("ammo", "item2"); yield return Gun("start1", "lever", "fal", "spr", "m60"); Slam("THE MOUNTAINS", "SOMEBODY SET THEM UP WRONG"); Tale("r_f10_08_kit"); Goal("CLEAR THE CARPET"); yield return Stream("dustbunny,moth,termite,sparkplug", 9, 5, .7f, "foe1", "foe2", "foe3", "foe4"); yield return Clear(1); Supply("soda", "item1");
            Tale("r_f10_08_wings"); Goal("LOOK UP"); Tell("f10plane"); yield return 2.7f; Wings(true); Sting("sting", 1.5f); Slam("YOU CAN FLY", "{jet} TO FLY UP"); Goal("{jet}: FLY UP"); float up9 = 0f; for (float s = 0f, say = 6f; s < (Alone_ ? 5f : 24f) && up9 < .7f; s += Dt) { bool all_ = true; foreach (var b in Run.Bodies) all_ &= !b.Standing || b.Feet.y - Run.OnFloor(b.Feet + Vector3.up * .3f).y > 1.5f; up9 = all_ ? up9 + Dt : up9; if (s > say) { say = s + 7f; Slam("YOU CAN FLY", "{jet} TO FLY UP"); } yield return null; }
            Tell("f10cymbals", 1); Goal("LAND ON ALL CYMBALS"); Slam("SIX CYMBALS", "FLY AND LAND ON THEM"); float t = 0f, next = 4f, gift = 14f; int n = 0, had = 0, all = Share_(18); var who = new[] { "moth", "moth", "sparkplug", "moth", "remote", "moth", "sparkplug" };
            while (Rung < 6 || n < all)
            {
                t += Dt; if (Rung != had) { had = Rung; Slam(had == 6 ? "ALL SIX" : had + " OF SIX", had == 6 ? "WHAT A SOLO" : ""); } if (t > next && n < all && Alive_ < Most_(6)) { next = t + 1.7f; string kind = who[n % who.Length]; n++; Foe(kind, kind == "moth" ? Near_(Row("high", 1, 8), 9f) : Near_(Row("foe", 1, 6), 8f)); /* 7 and 8 are up on the drums: nobody walks down from there in time */ } if (t > gift) { gift = t + 15f; Supply(n % 2 == 0 ? "ammo" : "soda", Near_(Row("item", 1, 4), 0f)); } Errand = Rung < 6 && Alive_ < 2 ? NextCymbal() : null;
                if (Rung < 6 && t > (Alone_ ? 60f : Enough)) { Lift(); for (int i = 1; i <= 6; i++) if ((rung & 1 << i) == 0) Tell("f10ring", i); } if (n >= all && t > Help && Rung < 6 && t % 12f < Dt) { var c = NextCymbal(); if (c.HasValue) Tell("point", 1, 0, c.Value + Vector3.up); } yield return null;
            }
            Errand = null; Tell("point", 0); yield return Clear(); yield return Breath(.8f, "soda", "exit"); Goal("UP TO THE YELLOW DOOR");
        }

        // ---------------------------------------------------------------- 09: nine old friends

        IEnumerator Everybody_()
        {
            yield return Come("09", "r09", ""); Give(PitPowers.None); Tell("f10cymbals", 0); Heat(-1f); Supply("ammo", "item4"); yield return Gun("start1", "m60", "akm", "m1014", "drum12"); Goal("STAY ON, SHOOT THEM ALL"); Tale("o_f10_09_guests"); string[] low = { "dustbunny,termite,dustbunny,termite", "termite,sparkplug,clip,dustbunny,termite", "remote,clip,sparkplug,termite,moth,moth" }; float t = 0f, next = 1f, strike = 5f, gift = 15f; int joined = 0, sent = 0, all = Share_(38); bool everybody = false; string[] ways = { "foe1", "foe2", "foe3", "foe4", "foe5", "foe6", "foe7", "foe8" };
            while (sent < all || Alive_ > 0 || joined < 9)
            {
                t += Dt; if (joined < 9 && t > 2f + joined * 3.6364f) { joined++; Tell("f10ally", joined, 1); Slam(friend[joined - 1], friendSays[joined - 1]); if (joined == 1) Tale("r_f10_09_all"); } if (joined == 9 && !everybody && t > 35.5f) { everybody = true; Slam("EVERYBODY", "ON YOUR SIDE FOR ONCE"); Goal("FINISH THEM TOGETHER"); }
                if (sent < all && t > next && Alive_ < Most_(everybody ? 9 : 7)) { next = t + (everybody ? .6f : .9f); var list = low[sent < all / 3 ? 0 : sent < all * 2 / 3 ? 1 : 2].Split(','); string kind = list[sent % list.Length]; Foe(kind, Far_(kind == "moth" ? Row("high", 1, 8) : ways, 7f)); sent++; } if (t > strike && joined > 0) { strike = t + (Trouble() ? 1.3f : everybody ? 2.2f : 3.4f); Help_(joined); }
                if (t > gift) { gift = t + 13f; Supply((int)(t / 13f) % 2 == 0 ? "ammo" : "soda", Near_(Row("item", 1, 4), 0f)); } if (sent >= all && t > 130f) { yield return Clear(0, 20f); break; } yield return null;
            }
            Heat(0f); Goal(""); Sting("win"); Tell("f10ally", 0, 3); Slam("THANK YOU", "THEY WERE NEVER ANGRY"); Tale("r_f10_09_bow"); yield return Alone_ ? 3f : 7.5f; Tell("f10ally", 0, 4); yield return Breath(.4f, "soda", "item2"); Supply("ammo", "exit"); Goal("TO THE WALL");
        }
        bool Trouble() { foreach (var b in Run.Bodies) if (b.Standing && b.Health < 45f) return true; return false; }
        /// <summary>Host: one of those who stand near strikes whoever is closest to somebody in trouble.</summary>
        void Help_(int joined)
        {
            PitBody who = null; foreach (var b in Run.Bodies) if (b.Standing && (who == null || b.Health < who.Health)) who = b; if (who == null) return; PitFoe best = null; float least = 26f; foreach (var f in Run.Foes) { if (f.Dead || f.Brain.Thing || !f.Targetable || f.Flying) continue; float d = Vector3.Distance(f.Pos, who.Feet); if (d < least) { least = d; best = f; } } if (best == null) return; int from = Mathf.Max(1, joined - 2), ally = from; float near = 1e9f; for (int i = from; i <= joined; i++) { float d = PitNav.Flat(Mark("ally" + i) - best.Pos).magnitude + (i == lastAlly ? 30f : 0f); if (d < near) { near = d; ally = i; } } lastAlly = ally; Tell("f10ally", ally, 2, best.Pos);
        }
        int lastAlly;

        // ---------------------------------------------------------------- 10: THE OFF SWITCH, very polite

        PitFoe him; /* it gets tired, too, when everybody had to begin again */ float Tired_ { get { return Mathf.Max(.55f, 1f - .15f * tries); } } float FloorY { get { return Mark("boss2").y; } }
        PitFoe Big_(float share, int act) { him = Run.Spawn("offopen", Mark("boss2"), 180f, 0, RoomNow, .7f * Tired_, act == 1); if (him == null) return null; var b = (OffOpen)him.Brain; b.Floor_ = FloorY; him.Hp = him.Most * share; if (act != 1) b.Act9(act); return him; }
        IEnumerator Polite()
        {
            yield return Come("10", "quiet", ""); Heat(0f); Tell("f10ally", 0, 4); Tell("f10dim", 0); Tell("f10act", 1); him = Run.Spawn("offswitch", Mark("boss") + Vector3.up * .3f, 180f, 0, RoomNow, .6f * Tired_, false); if (him == null) yield break; var small = (OffSwitch)him.Brain; small.Floor_ = FloorY; small.Asleep = true; Look(him.Pos + Vector3.up * 3f, 6f); Supply("ammo", "item4"); Tale("r_f10_10_him"); yield return Again ? .2f : Alone_ ? 1f : 4.6f; small.Says("talk"); Tale("o_f10_10_hello"); yield return Gun("start1", "m60", "fal", "akm", "drum45"); yield return Again ? .3f : 1.8f;
            small.Asleep = false; Play_("boss1"); Heat(-1f); Slam("THE OFF SWITCH", "IT ONLY WANTS YOU TO SLEEP", false); Goal("SHOOT ITS PINK FACE"); float t = 0f, gift = 13f, adds = 11f, note = 0f; int dims = 0, gifts = 0, step = 0; OffOpen big = null; float opens = -1f; bool shield = false, told = false;
            while (true)
            {
                t += Dt; int n = big != null ? big.Dims : small.Dims; if (n != dims) { dims = n; Tell("f10dim", n); if (n == 1) { Speak("o_f10_10_dim1"); Slam("IT TURNS YOU DOWN", "PART BY PART", false); } }
                if (big == null && small.Unfolds) { if (opens < 0f) { opens = 0f; Goal("STEP BACK"); Speak("o_f10_10_unfold"); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != him) Run.Kill(f, -1, Vector3.up); } if ((opens += Dt) >= 4.2f) { var old = him; if (Big_(1f, 1) == null) yield break; big = (OffOpen)him.Brain; big.Dims = small.Dims; Run.Kill(old, -1, Vector3.zero); Slam("THE FULL VERSION", "WITH ALL TERMS AND CONDITIONS", false); yield return 2.4f; big.Asleep = false; Goal("SHOOT ITS PINK FACE"); t = 0f; gift = 8f; adds = 10f; } }
                if (big != null) { bool now = Does(him, "shield"); if (now != shield) { shield = now; Goal(now ? "BREAK THE GREEN RING" : "SHOOT ITS PINK FACE"); if (now && !told) { told = true; Slam("LOADING", "BREAK THE RING", false); } } if (him.Share <= OffOpen.Two) break; } if (him.Dead && big != null) break;
                if (Alone_ && t > note) { note = t + 15f; Note("switch " + Mathf.RoundToInt(t) + " s: " + him.Kind + " has " + him.Share.ToString("0.00") + ", dims " + dims); }
                if (opens < 0f || big != null) { if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 17f : 12f); Adds(step++); } } if (t > gift) { gift = t + 11f; gifts++; Drop_(gifts % 2 == 1 ? "ammo" : "soda"); if (gifts == 5) Drop_("tape"); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != him) Run.Kill(f, -1, Vector3.up); Run.Hazards.Clear(); Run.Shots.Clear(); Goal(""); Sting("clear"); if (big != null) big.Asleep = true;
        }
        static readonly string[] small_ = { "termite", "moth", "clip", "termite", "moth", "sparkplug", "dustbunny" };
        void Adds(int step) { string kind = small_[step % small_.Length]; string at = Near_(kind == "moth" ? Row("high", 1, 8) : Row("foe", 1, 8), 9f); Foe(kind, at); }

        // ---------------------------------------------------------------- 10: four beats of nothing

        IEnumerator Silence()
        {
            bool fresh = him == null || him.Dead || !Run.Foes.Contains(him) || him.Kind != "offopen"; if (fresh) Veil(1f, .1f); yield return Come("10", "", "", false, "offopen"); Tell("f10dim", 5); if (fresh) { if (Big_(OffOpen.Two, 2) == null) yield break; Supply("ammo", "item4"); yield return .3f; Veil(0f, .5f); } var big = (OffOpen)him.Brain; big.Act9(2); big.Asleep = true; yield return Gun9(); Tell("f10act", 2); yield return Again ? .6f : 1.8f; Tale("o_f10_10_mute"); yield return Again ? .1f : 3f; Play_("boss2"); Heat(-1f); big.Asleep = false; Slam("MUTE", "WHEN IT IS SILENT, IT IS DEAF", false); Tale("r_f10_10_mute"); Goal("WAIT FOR THE GREEN LAMP");
            float t = 0f, gift = 9f, adds = 9f, note = 0f; bool hole = false; int gifts = 0, step = 2; while (!him.Dead && !big.Done9)
            {
                t += Dt; bool now = him.Is(PitMood.Open); if (now != hole) { hole = now; Goal(now ? "NOW, ITS PINK FACE" : "WAIT FOR THE GREEN LAMP"); } if (Alone_ && t > note) { note = t + 15f; Note("silence " + Mathf.RoundToInt(t) + " s: it has " + him.Share.ToString("0.00")); }
                if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 17f : 12f); Adds(step++); } if (t > gift) { gift = t + 10f; gifts++; Drop_(gifts % 2 == 1 ? "ammo" : "soda"); if (gifts == 4) Drop_("tape"); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != him) Run.Kill(f, -1, Vector3.up); Run.Hazards.Clear(); Run.Shots.Clear(); Tell("f10act", 0); Cue("quiet"); Heat(0f); Goal(""); Sting("win"); Slam("IT SAYS SORRY", "IT DOES NOT MEAN IT", false); yield return 3.4f; Veil(1f, .8f); yield return 1f;
        }

        // ---------------------------------------------------------------- 11: LOUD

        static readonly string[] cables = { "BASS CABLE", "ECHO CABLE", "HOOK CABLE", "CHORD CABLE", "BEAT CABLE" };
        IEnumerator Loud()
        {
            Veil(1f, .1f); yield return Come("11", "boss3", "", true); Heat(-1f); Tell("f10act", 3); Tell("f10leads", 5, 3); if (Big_(1f, 3) == null) yield break; var big = (OffOpen)him.Brain; yield return .4f; Veil(0f, .8f); Slam("LOUD", "FIVE CABLES, FIVE HOLES"); Tale("r_f10_11_loud"); Supply("ammo", "item1"); Supply("soda", "item2"); yield return Gun9(); yield return Again ? .5f : 3f; big.Asleep = false; Tale("o_f10_11_sure"); float gift = 12f, t0 = 0f, adds = 8f; int step = 0, gifts = 0; if (!Again) kept9 = 0; if (kept9 > 0) { for (int j = 1; j <= kept9; j++) Tell("f10lead", j, 3); big.Kept(kept9); Slam(kept9 + " STILL IN", "GOOD CABLES HOLD"); yield return 1.2f; }
            for (int k = kept9 + 1; k <= 5; k++)
            {
                var from = Mark("plug" + k); bool help = Run.Players == 1 && k > 1; if (help) { from = Vector3.Lerp(from, new Vector3(Mark("hole" + k).x, from.y, Mark("hole" + k).z), .52f); Tell("f10ally", HelperOf[k - 1], 5, from + new Vector3(1.7f, 0f, .3f)); if (k == 2) { Tale("r_f10_11_help"); } } Tell("f10lead", k, 1, from + Vector3.up * 1.05f); Goal(k == 1 ? "{grip}: CARRY THE CABLE" : k == 5 ? "{grip}: THE LAST CABLE" : "{grip}: THE NEXT CABLE"); if (help) Slam(friend[HelperOf[k - 1] - 1], "CARRIED IT HALFWAY"); float t = 0f;
                while (!In_(k)) { t += Dt; t0 += Dt; Loud_(ref gift, ref adds, ref step, ref gifts, t0); if (t > (Alone_ ? 60f : Enough)) { Lift(); Tell("f10lead", k, 3); } yield return null; }
                kept9 = Mathf.Min(k, 4); big.Plugged(k); if (help) Tell("f10ally", HelperOf[k - 1], 6); Slam(partName[k - 1], k == 5 ? "ALL FIVE ARE IN" : (5 - k) + " TO GO"); if (k == 1) Speak("o_f10_11_plug"); if (k == 3) Speak("o_f10_11_sure2"); for (float w = 0f; w < 1.6f; w += Dt) { t0 += Dt; yield return null; }
            }
            Finish("offopen"); Run.Hazards.Clear(); Run.Shots.Clear(); big.Full(); Tell("f10act", 4); Heat(0f); Goal(""); yield return 1.2f; Vector3 pad = Ahead_(3.4f); Tell("f10pad", 1, 0, pad); Errand = pad; Slam("NOW", "JUMP ON THE BIG RED ONE"); Goal("{jump}: JUMP ON IT"); yield return Wait(() => padHit, null, null, null, Alone_ ? 9f : 40f); Errand = null; Tell("f10pad", 0); Goal("");
            Play_("chord"); big.Chord(); Tell("f10part", 7); Slam("LOUD", "THE WHOLE STREET CAN HEAR IT"); yield return Music("chord", 6.6f); Tale("r_f10_11_chord"); yield return Music("chord", 9f); Tale("o_f10_11_hum"); big.Folds(); yield return Music("chord", 12.2f); Veil(1f, .7f, true); yield return Music("chord", 13.1f);
        }
        int kept9; static readonly int[] HelperOf = { 0, 3, 7, 8, 9 };
        void Loud_(ref float gift, ref float adds, ref int step, ref int gifts, float t) { if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 17f : Hard ? 10f : 13f); Adds(step++); } if (t > gift) { gift = t + 10f; gifts++; Drop_(gifts % 2 == 1 ? "soda" : "ammo"); if (gifts == 3) Drop_("tape"); } }
        /// <summary>A free place in front of the first one who stands.</summary>
        Vector3 Ahead_(float far) { foreach (var b in Run.Bodies) { if (!b.Standing) continue; var way = PitNav.Flat(b.Look).normalized; for (int k = 0; k < 9; k++) { var p = b.Feet + Quaternion.Euler(0f, (k + 1) / 2 * (k % 2 == 0 ? 30f : -30f), 0f) * way * far; int n = Run.Floor.Nav.NearestHere(p, 1.2f, false, RoomNow); if (n >= 0) return Run.Floor.Nav.Place(n); } return b.Feet; } return Mark("start1"); }

        // ---------------------------------------------------------------- 11b: home

        IEnumerator HomeAgain()
        {
            Veil(1f, .1f, true); yield return Come("11b", Again ? "band1" : "", "", true); him = null; Heat(0f); NoGuns("HOME", "NORMAL SIZE AGAIN"); Tell("f10guests", 1); yield return .4f; Veil(0f, 2.2f, true); Slam("HOME SWEET HOME", "NORMAL SIZE, ALL OF YOU"); Tale("r_f10_11b_big"); Playable("drums11b"); yield return 1.2f; Cue("home", true); Goal("PLAY ANYTHING YOU LIKE"); Stand("button", "lamp_red", Mark("exit") + Vector3.up * 1.05f, 180f); share = 0f; Tell("grab", 4, 180, Mark("exit") + Vector3.up * 1.14f, "button"); yield return Alone_ ? 2f : 7f; Tale("r_f10_11b_play"); Slam("STAYS OPEN", "THE RED BUTTON ENDS THE NIGHT");
            float t = 0f; int song = 0; bool lamp = false; while (share < 1f) { t += Dt; var s = Run.Score; if (!lamp && s != null && s.Now == "home" && s.InLoop > 176.5f) { lamp = true; Say("o_f10_11b_lamp"); } if (song == 0 && (s == null || s.Now != "home" || s.InLoop > 187.6f) && t > 8f && (s != null || t > 20f)) { song = 1; Cue("band1"); t = 0f; } else if (song > 0 && t > 150f) { song = song % 3 + 1; Cue("band" + song); t = 0f; } if (t % 20f < Dt && song == 0) Tell("fireworks"); if (Alone_ && t > 22f) break; yield return null; }
            Tell("grab", 0); Sting("win", 8f); Tell("fireworks"); Slam("GOOD NIGHT", "LEAVE IT LOUD"); Goal(""); Tale("r_f10_11b_bye"); yield return Alone_ ? 1f : 6f; Veil(1f, 1.4f, true); yield return 1.6f;
        }
    }
}
#endif
