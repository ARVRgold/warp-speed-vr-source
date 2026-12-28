#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor7(Dictionary<string, Func<PitScript>> table) { table["dead-on-tour"] = () => new Floors.DeadOnTour(); table["yard7"] = () => new Floors.DeadOnTour(true); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 7, DEAD ON TOUR: THE EARWORM stole THE HOOK, crawled into the ears of a graveyard town and hums two bars that never end. The dead are his fans; hit the plug in the ear and they go home. The night ends when somebody plays the third bar.
    /// One new thing per room: the ear, the shovel, boards, the horde, a braid, a rink, the chain guitar, a van that drives, heads that come back, the worm, his tail.
    /// This file tells the story (host); DeadOnTourShow.cs does what every machine sees and feels by itself; DeadOnTourCoach.cs knows hands, buttons and the test players.
    /// </summary>
    internal sealed partial class DeadOnTour : PitScript
    {
        readonly bool yard; internal DeadOnTour(bool yard = false) { this.yard = yard; }
        internal override string Slug { get { return yard ? "yard7" : "dead-on-tour"; } } internal override string Floor { get { return yard ? "" : "dead-on-tour"; } } internal override string Tunes { get { return "dead-on-tour"; } } internal override string Title { get { return yard ? "THE YARD" : "DEAD ON TOUR"; } } internal override int Number { get { return 8; } } internal override float ParMinutes { get { return 18f; } } internal override string Club { get { return "shovel"; } }
        internal override string[] Cast { get { PitBrains.Has("fan"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "fan", "bellhop", "splitends", "pallbearer", "deadhead", "gravedancer", "misterblister", "earworm", "earring" }; } }
        internal override string[] Things { get { return new[] { "shovel", "chainguitar", "board", "boardframe", "nail", "vanwheel", "hornhearse", "piano", "barrel", "dryer", "tollbell", "ticket", "turnstile", "hook", "bones", "wormtail", "gravehand", "coffin", "loosehead", "braid", "lamp_pumpkin", "lamp_street", "lamp_red", "doug" }; } }
        protected override Beat[] Write()
        {
            if (yard) return new[] { B("yard", "boards", YardBoards), B("yard", "drive", YardDrive), B("yard", "horde", YardHorde) }; return new[] { B("01", "out of gas", OutOfGas), B("02", "the shovel", GraveShift), B("03", "board up", Hotel), B("04", "the horde", DeadEnd), B("05", "two brides", EmbalmingBar), B("06", "a foot", Mall), B("07", "the pipe", Undertaking), B("08", "the drive", HearseHearse), B("09", "three things", GateCrash), B("10", "THE EARWORM", Encore), B("11", "the third bar", OutOfMyHead), B("08", "ride home", RideHome) };
        }

        // ---------------------------------------------------------------- what every room needs

        /// <summary>Nothing may stop anybody: after a minute without progress a line and arrows help, after two and a half the crew does it for you.</summary>
        const float Help = 60f, Enough = 150f;
        int last = -1, tries; bool Again { get { return tries > 0; } } bool Easy { get { return Run.Level.Melee == 1; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Clean(); }
        IEnumerator Come(string room, string cue, string goal, bool carried = false)
        {
            if (At != last) { tries = 0; Finish(); } last = At; int to = Index(room); Fan.Arms = room == "05" || room == "07" || room == "09" ? 2.6f : room == "04" ? 3.6f : 4.5f; Fan.Dives = room == "07" || room == "09" ? 5f : 8f; /* small crowds hurry more */ if (carried && !Inside(to)) Tell("move", to, 1);
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } yield return null; } }
            /* whoever was in already before Enter looked left the door open behind them: shut it here */ var way = RoomNow >= 0 ? Run.Floor.DoorBetween(RoomNow, to) : null; yield return Enter(room); if (way != null && way.Open) { for (float t = 0f; t < 3f; t += Dt) { bool free = Inside(to); foreach (var b in Run.Bodies) free &= !b.Standing || PitNav.Flat(b.Feet - way.At).magnitude > .9f; if (free) break; yield return null; } Tell("door", Run.Floor.Doors.IndexOf(way), 0); } int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Errand = null; Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind at a time in this room; what was left behind in another one does not count, nor what nobody fetched for long.</summary>
        void Supply(string what, string mark) { foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 45f && Run.Floor.RoomAt(i.At) == RoomNow && i.Had.Count == 0) return; Give(what, mark); }
        /// <summary>A box in the middle of a fight falls where somebody can get it: seven to ten meters away, in front of whoever's turn it is.</summary>
        void Box(string what) { foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 25f && Run.Floor.RoomAt(i.At) == RoomNow && i.Had.Count == 0) return; var up = Run.Bodies.FindAll(b => b.Standing); if (up.Count == 0) return; var who = up[boxes++ % up.Count]; float best = -9f; var to = Vector3.zero; Vector3 at; for (int k = 1; k <= 8; k++) if (Run.Floor.Nav.Spot(who.Feet, 7f, 10f, boxes * 31 + k, out at) && Vector3.Dot(PitNav.Flat(at - who.Feet).normalized, PitNav.Flat(who.Look).normalized) > best) { best = Vector3.Dot(PitNav.Flat(at - who.Feet).normalized, PitNav.Flat(who.Look).normalized); to = at; } if (best > -9f) Run.Items.Put(what, to, 0f, false); } int boxes;
        /// <summary>Whoever fell here meets a boss who is a bit more tired each time.</summary>
        float Tired { get { return 1f - .15f * Mathf.Min(tries, 3); } }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Left(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Whoever still has to be beaten: not the cars, barrels and bells one may shoot, too.</summary>
        int Alive_ { get { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && !(f.Brain is RoadThing)) n++; return n; } }
        void Finish(string but = null) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind != but) Run.Kill(f, -1, Vector3.up); }
        IEnumerator Reach(string mark, Func<PitBody, bool> there, string help, float most = Enough)
        {
            var goal = Mark(mark); Errand = goal; float t = 0f, some = 0f; bool said = false; while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 25f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw(mark)), goal); yield return .3f; break; } yield return null; } Errand = null; Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, string mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Mathf.Min(Help, most * .5f)) { said = true; if (help != null) Say(help); if (mark != null) Tell("point", 1, 0, Mark(mark)); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f)
        {
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Alive_ > left && t < most) { t += Dt; if (Alive_ != had) { had = Alive_; still = 0f; } else still += Dt; if (!said && still > Help * .6f) { said = true; if (Run.Quiet) Debug.Log("TOUR7 left in " + Here + ": " + Alive_); foreach (var f in Run.Foes) if (!f.Dead && !(f.Brain is RoadThing)) { Tell("point", 1, 0, f.Middle); break; } } if (still > Enough * .6f) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !(f.Brain is RoadThing)) { if (Run.Quiet) Debug.Log("TOUR7 crew takes " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0")); Run.Kill(f, -1, Vector3.up); } break; } yield return null; } if (said) Tell("point", 0);
        }
        /// <summary>Something both hands have to do (DeadOnTourCoach). Goes on when it is done; after a while the crew helps.</summary>
        IEnumerator ByHands(int kind, string prop, string mark, string goal, string help, float most = 90f) { var at = Mark(mark); share = 0f; Goal(goal); Tell("grab", kind, Mathf.RoundToInt(MarkYaw(mark)), at, prop); Errand = at + Quaternion.Euler(0f, MarkYaw(mark), 0f) * (kind == 3 ? Vector3.right * 1.15f : Vector3.forward * .9f); yield return Wait(() => share >= 1f, help, mark, null, most); Tell("grab", 0); Errand = null; }
        float share;
        /// <summary>A fan out of the ground, or walking in.</summary>
        Fan Fan_(string mark, bool climbs = true) { var f = Foe("fan", mark, 0, 1f, null, climbs); return f == null ? null : (Fan)f.Brain; }
        /// <summary>Never more than so many fans at once, out of these marks, the ones nobody looks at from near first.</summary>
        string Far_(string prefix, float least = 9f) { int n = Marks(prefix); for (int k = 0; k < 8; k++) { string m = prefix + (1 + Dice.Next(Mathf.Max(1, n))); var at = Mark(m); if (All(b => Vector3.Distance(b.Feet, at) > least)) return m; } return prefix + "1"; }

        // ---------------------------------------------------------------- boards, the van, the horde: alone in the plain yard

        IEnumerator YardBoards()
        {
            Tell("room", Index("yard")); Cue("quiet"); Tell("frames", 3); yield return .3f; Goal("HAND ON YELLOW, {grip}"); yield return Until(() => boards != null && boards.Total >= 5, 60f); Goal("HOLD THE WINDOWS"); for (int i = 0; i < 14; i++) { Besiege(); yield return 3.5f; } yield return Clear(); Goal("DONE"); yield return 1f;
        }
        IEnumerator YardDrive() { Tell("room", Index("yard")); Cue("quiet"); Goal("{grip}: GRAB THE WHEEL"); yield return Drive(60f, 6); }
        IEnumerator YardHorde() { Tell("room", Index("yard")); Goal("HOLD THE STREET"); for (int i = 0; i < 24; i++) { Fan_("foe" + (1 + i % 8)); if (i % 8 == 7) yield return 4f; } yield return Clear(); }

        /// <summary>One more fan at the window that is weakest.</summary>
        bool Besiege(int busy = 2) { if (boards == null) return false; int i = boards.Weakest(busy); if (i < 0) return false; string m = "outside" + (i + 1), n = "outside" + (i + 1 + boards.Count); var out_ = HasMark(m) ? Mark(m) : boards.At(i) - boards.In(i) * 2.6f; var f = Run.Spawn("fan", HasMark(n) ? Mark(n) : out_, Mathf.Atan2(boards.In(i).x, boards.In(i).z) * Mathf.Rad2Deg, 0, RoomNow, 1f, false); if (f == null) return false; ((Fan)f.Brain).Plan(fan => boards.Siege(fan, i, out_, Ripped)); return true; }
        void Ripped(int i) { if (boards != null && boards.On(i) > 0) Tell("f7board", i, boards.On(i) - 1); }

        /// <summary>A hundred seconds on the road: what lies there, who stands there, who drives there.</summary>
        IEnumerator Drive(float seconds, int hearses)
        {
            Tell("van", 1); yield return .2f; if (van == null) yield break; Pallbearer.Van = van; van.Roll(); bool fanTold = false, hearseTold = false, gate = false; int wipes = 0; float t = 0f, nextStone = 5f, nextFan = 9f, nextHearse = 26f; int came = 0, lane = 2; bool told = false; while (t < seconds + 8f)
            {
                t += Dt; if (!fanTold && Array.Exists(van.Hood, f => f != null && !f.Dead)) { fanTold = true; Tale("r_f7_08_wiper"); Goal("TAP THE YELLOW STALK"); } if (fanTold && wipes == 0 && van.Wipes > 0) { wipes = 1; Slam("SQUEAKY CLEAN", ""); Goal("MISS WHAT LIES THERE"); } if (!hearseTold && Left("pallbearer") > 0) { hearseTold = true; Tale("r_f7_08_hearse"); Goal("SHOOT HIS COFFIN"); } if (came == 2 && !gate && t > 45f && !Again && Left("pallbearer") > 0 && t - Dt <= 45f) Say("d_f7_08_polite");
                if (!gate && t > seconds - 11f) { gate = true; Tell("f7gate", Mathf.CeilToInt((van.Dist + 150f) / 60f) * 60); Goal("THROUGH THE GATE"); Slam("THE STADIUM", "{grip}: STEER. {trigger}: GAS", false); } if (gate && gateAt - van.Dist < 30f) break;
                if (van.Driver < 0 && t > 6f && !told) { told = true; Goal("{grip}: GRAB THE WHEEL"); } else if (told && van.Driver >= 0) { told = false; Goal("MISS WHAT LIES THERE"); }
                if (t > nextStone && t < seconds - 5f) { nextStone = t + (Easy ? 3.6f : Hard ? 2f : 2.7f) * (.8f + .4f * (float)Dice.NextDouble()); lane = 1 + (lane + Dice.Next(2)) % 3; int what = Dice.Next(3); van.Put(what == 0 ? "coffin" : what == 1 ? "barrel" : "lamp_pumpkin", van.Dist + 78f, van.Lane(lane) + ((float)Dice.NextDouble() - .5f) * .8f, 90f * Dice.Next(3) + 20f, .7f); }
                if (t > nextFan && t < seconds - 8f && Left("fan") < 5) { nextFan = t + (Easy ? 7f : 4.5f); float x = van.Lane(1 + Dice.Next(3)), s = van.Dist + 66f; var f = Run.Spawn("fan", van.Place(s, x), 180f, 0, RoomNow, 1f, false); if (f != null) ((Fan)f.Brain).Plan(fan => fan.Road(van, s, x)); }
                if (t > nextHearse && came < hearses && Left("pallbearer") == 0 && t < seconds - 14f) { nextHearse = t + (Easy ? 22f : 15f); came++; HearseIn(van.Lane(came % 2 == 0 ? 1 : 3)); } yield return null;
            }
            van.Limit = .3f; Finish(); if (!yard) { Veil(1f, .8f); Noise("van_bump", van.Origin + Vector3.up, 1f); Slam("GATE CRASH", "NOBODY SAW THAT"); } yield return 1.3f; Pallbearer.Van = null; Tell("van", 0);
        }
        /// <summary>A hearse comes up from behind and stays before the van: he loads, you shoot the coffin.</summary>
        void HearseIn(float x) { var f = Run.Spawn("pallbearer", van.Place(van.Dist - 26f, x, 1.72f), 180f, 7, RoomNow, 1f, false); if (f == null) return; var p = (Pallbearer)f.Brain; p.X = x; p.S = -26f; p.Ahead_ = 11.5f; }
        static Vector3 Low(Vector3 at, float up = 0f) { at.y = PitStage.Home.y + up; return at; }
        void Look(Vector3 at, float seconds) { Tell("look", Mathf.RoundToInt(seconds * 10f), 0, at); }
        int Share_(int n) { return Mathf.Max(1, Mathf.RoundToInt(n * (Easy ? .6f : Hard ? 1.2f : 1f) * (1f + .3f * (Run.Players - 1)))); }
        int Most_(int n) { return Mathf.Clamp(Easy ? Mathf.Min(18, Mathf.CeilToInt(n * .6f)) : n + 2 * (Run.Players - 1), 1, PitCrowd.Most); }
        /// <summary>So many fans in all, never more than so many at once, out of these marks and never nearer than that.</summary>
        IEnumerator Stream(int total, int most, float every, float least, params string[] from) { int all = Share_(total), n = 0; while (n < all) { Arms_(); if (Left("fan") < Most_(most)) { Fan_(Far_(from[n % from.Length], least)); n++; yield return every * (.7f + .6f * (float)Dice.NextDouble()); } else yield return .15f; } }
        bool armsTold; /// <summary>The first volley of arms gets a name.</summary>
        void Arms_() { if (!armsTold && Fan.Volleys > 0) { armsTold = true; Slam("HANDS UP", "THEY THROW THEM, STEP ASIDE", false); } else if (!diveTold && Fan.Divers > 0) { diveTold = true; Slam("STAGE DIVER", "STEP ASIDE WHEN HE JUMPS", false); } } bool diveTold; /* and so does the first who jumps */
        /// <summary>Rows across the street, all of them at once: the horde.</summary>
        void Rows(int n, float z, float deep, float half) { float x = Mark("way1").x; const int wide = 6; for (int i = 0; i < n; i++) { var at = new Vector3(x + ((i % wide) - (wide - 1) * .5f) * (2f * half / (wide - 1)) + (float)(Dice.NextDouble() - .5) * .7f, PitStage.Home.y, z + i / wide * deep + (i % 2) * .7f); int p = Run.Floor.Nav.Nearest(at, 2f); if (p >= 0) Run.Spawn("fan", Run.Floor.Nav.Place(p), 180f, 0, RoomNow); } }
        void Veil(float to, float seconds, bool white = false) { Tell("veil", Mathf.RoundToInt(to * 100f), white ? 1 : 0, new Vector3(seconds, 0f, 0f)); }

        // ---------------------------------------------------------------- 01: out of gas

        IEnumerator OutOfGas()
        {
            yield return Come("01", "outofgas", ""); Heat(0f); Stand("hand", "gravehand", Mark("thumb1"), MarkYaw("thumb1")); Tell("base", 0, 0, Vector3.zero, "hand|hidden"); var digs = Run.OnFloor(Mark("sign1") + new Vector3(-1.9f, .6f, 1.6f)); /* beside the billboard: his mark lies behind it, nobody saw him */ Tell("f7doug", 1, 207, digs, "dig"); Tale("r_f7_01_gas"); yield return Again ? .3f : 3.4f; Look(digs + Vector3.up * 1.4f, 4f); Tale("d_f7_01_hello"); Tell("f7doug", 2, 0, Vector3.zero, "talk"); yield return Again ? .3f : 3f;
            yield return Arm(Pull("mp5", "ump", "vec"), "item1", "r_f7_01_gun", "{grip}: TAKE THE GUN", 25f, true); Supply("ammo", "item1"); Tell("base", 0, 0, Vector3.zero, "hand|wave"); Act("hand", "up", false); Look(Mark("thumb1") + Vector3.up * .5f, 3f); yield return 1.1f; Act("hand", "thumbsup", false); yield return 1.5f; Heat(-1f);
            // One after another: the lesson of the whole night.
            Fan.Held = true; Goal("SHOOT THE GREEN EAR"); Tale("r_f7_01_ear"); for (int i = 1; i <= 3; i++) { Fan_("grave" + i); yield return Clear(); if (i == 1) { Slam("RIGHT IN THE EAR", "THE WORM IS OUT, HE WAKES UP"); Tale("r_f7_01_home"); } yield return i == 1 ? 1.6f : .7f; }
            Fan.Held = false; Tale("d_f7_01_worm"); Goal("GREEN EARS, ALL OF THEM"); yield return Stream(6, 5, 1.1f, 6f, "grave"); yield return Clear(1); Supply("soda", "item3"); Slam("THEY BROUGHT FRIENDS", "", false); yield return Stream(10, 8, .7f, 6f, "grave"); yield return Clear(); Say("d_f7_01_bye"); yield return Breath(1.6f, "ammo", "item4"); Goal("INTO THE HUT");
        }

        // ---------------------------------------------------------------- 02: the shovel

        IEnumerator GraveShift()
        {
            yield return Come("02", "quiet", "{grip}: TAKE THE SHOVEL"); Heat(0f); Tale("d_f7_02_shop"); yield return Again ? .2f : 1.6f; Tale("r_f7_02_shovel"); { var wall = Mark("shovel1"); Run.Items.Put("shovel", wall + Vector3.down * .35f, MarkYaw("shovel1"), false); /* it hangs there */ Errand = Run.OnFloor(wall + Quaternion.Euler(0f, MarkYaw("shovel1"), 0f) * Vector3.forward * .55f); yield return Wait(() => Everybody("shovel"), null, "shovel1", null, 25f); Errand = null; } Slam("THE SHOVEL", "SWING IT, OR HOLD IT UP TO BLOCK"); yield return 1.6f; Heat(-1f); Cue("graveshift", true); Goal("SWAT THEM AT THE DOOR"); Noise("board_knock", Mark("guard1") + Vector3.up, 1f); yield return 1f;
            int all = Share_(14), n = 0; while (n < all) { if (Left("fan") < (Easy ? 2 : 3)) { Fan_(n < 6 || n % 2 == 0 ? "guard1" : "foe5"); n++; if (n == 6) { Slam("BOTH SIDES", "SWAT, TURN, SWAT", false); Supply("soda", "item2"); } yield return n < 4 ? 2.2f : 1.4f; } else yield return .1f; }
            yield return Clear(); yield return Breath(1.4f, "soda", "item3"); Goal("OUT THE BACK DOOR");
        }

        // ---------------------------------------------------------------- 03: board up

        IEnumerator Hotel()
        {
            yield return Come("03", "quiet", "HAND ON YELLOW, {grip}"); Heat(0f); int frames = Marks("frame"); Tell("frames", frames); yield return .3f; Bellhop.Rang = at => { int k = 0; for (int i = 0; i < 2; i++) if (Left("fan") < Most_(6) && Besiege(3)) k++; return k; }; Tale("r_f7_03_boards"); Errand = Mark("boards2"); yield return Until(() => boards != null && boards.Total >= 3, 30f); Errand = null; Slam("BOARD UP", "THREE BOARDS A WINDOW"); Besiege(); Besiege(); /* the first two knock while you still look for the gun: nobody stands about */ yield return Arm(Pull("m1014", "drum12", "lever"), "item1", null, "{grip}: TAKE THE GUN", 9f); Supply("ammo", "item1"); Heat(-1f); Cue("hotel", true); Goal("KEEP THEM OUT"); float t = 0f, next = .5f; int wave = 0; const float whole = 78f;
            while (t < whole)
            {
                t += Dt; int now = Mathf.Min(3, 1 + (int)(t / 30f)); if (now != wave) { wave = now; Slam(wave == 1 ? "GUESTS" : wave == 2 ? "MORE GUESTS" : "THE WHOLE TOUR BUS", wave == 1 ? "BOARDS AND BULLETS" : "", false); if (wave == 2) { Tale("d_f7_03_bell"); Lobby(1); Goal("SHOOT THE COFFIN LID"); } else if (wave == 3) { Lobby(2); if (!Easy) Lobby(3); Supply("tape", "item3"); } }
                float k = t % 30f; if (k < 24f && t > next && Left("fan") < Most_(3 + wave)) { next = t + (Easy ? 3.2f : Run.Level.Melee >= 3 ? 3.8f : 3.2f) - .25f * wave; /* 0.5.3: fewer at a time, for none waits on the sill any more */ Besiege(2); } if (k > 24f && k - Dt <= 24f) { Goal("{grip} YELLOW: NEW BOARDS"); Supply("ammo", "item2"); if (wave > 1) Supply("soda", "item4"); if (wave == 1 && boards.Total < 8) Tale("r_f7_03_more"); } else if (k < Dt * 1.5f && wave > 1) Goal(wave == 2 ? "SHOOT THE COFFIN LID" : "HOLD ON, LAST WAVE"); yield return null;
            }
            Goal("CLEAR THE LOBBY"); Tell("f7hurry", 160); yield return Clear(5); Tell("shutup", 1); /* no more nailing: or the last fan rips and you nail until morning */ yield return Clear(); Tell("f7hurry", 100); Bellhop.Rang = null; Slam("CHECKOUT", "NO COMPLAINTS FROM THE GUESTS"); yield return Breath(1.8f, "ammo", "item4"); Goal("OUT INTO THE STREET");
        }
        /// <summary>One bellhop out of the elevator, coffin first.</summary>
        void Lobby(int i) { Noise("bell_ring", Mark("lift1") + Vector3.up * 1.5f, 1f); Foe("bellhop", "bellhop" + i); }

        // ---------------------------------------------------------------- 04: the horde

        IEnumerator DeadEnd()
        {
            yield return Come("04", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); for (int i = 1; i <= 3; i++) Run.Spawn("hornhearse", Low(Mark("hearse" + i)), MarkYaw("hearse" + i), 0, RoomNow, 1f, false); for (int i = 1; i <= Marks("barrel"); i++) Run.Spawn("barrel", Mark("barrel" + i), MarkYaw("barrel" + i), 0, RoomNow, 1f, false); Run.Spawn("piano", Mark("piano1"), MarkYaw("piano1"), 0, RoomNow, 1f, false);
            yield return Arm(Pull("akm", "m60", "fal"), "item1", null, "{grip}: TAKE THE GUN", 20f, true); Supply("ammo", "item1"); Heat(-1f); Cue("street", true); int horns = HornHearse.Honks, gifts = 0; bool honked = false;
            for (int part = 1; part <= 3; part++)
            {
                float z = 0f; foreach (var b in Run.Bodies) if (b.Standing) z = Mathf.Max(z, b.Feet.z); if (part > 1) { var on = Mark(part == 2 ? "way2" : "way4"); Goal("UP THE STREET"); if (z < on.z - 6f) yield return Reach(part == 2 ? "way2" : "way4", b => b.Feet.z > on.z - 6f, "r_f4_arrows", 60f); z = on.z; }
                int n = Easy ? new[] { 8, 12, 18 }[part - 1] : new[] { 15, 22, 32 }[part - 1]; float far = Mathf.Min(z + 15f, Mark("way6").z - 9f); int more = part == 1 ? 0 : Share_(part == 2 ? 4 : 8); Tell("f7hurry", 130 + 15 * part); float nextOne = 6f; Rows(n, far, 2.1f, 6f); Slam(part == 1 ? "ROW NINE" : part == 2 ? "ROWS TEN TO TWENTY" : "THE WHOLE TOWN", part == 3 ? "THEY ONLY WANT AN ENCORE" : "THEY WALK TO THE BEAT", false); Goal(part == 1 ? "HOLD THE STREET" : part == 2 ? "SHOOT A HORN" : "SEND THEM ALL HOME"); Tale(part == 1 ? "r_f7_04_horde" : part == 2 ? "r_f7_04_horn" : "d_f7_04_row"); Heat(part == 1 ? -1f : .8f);
                if (part > 1) { string roof = part == 2 ? "tap2" : "tap1"; Run.Spawn("gravedancer", Low(Mark(roof), 2.6f), MarkYaw(roof), 1, RoomNow, 1f, false); } float t = 0f, gift = 16f; bool piano = false; while ((more > 0 || Alive_ > (part == 3 ? 0 : 3)) && t < 100f) { t += Dt; if (part > 1 || t > 8f) Arms_(); if (more > 0 && t > nextOne && Left("fan") < Most_(34)) { nextOne = t + 1.1f; more--; Fan_(Far_("climb", 14f)); /* out of the doorways, on all sides */ } if (!honked && HornHearse.Honks > horns) { honked = true; Slam("THEY LOVE THAT HORN", "NOW SHOOT THEM"); Goal("SEND THEM ALL HOME"); } if (part == 3 && !piano && t > 9f) { piano = true; Tale("r_f7_04_piano"); } if (t > gift) { gift = t + 12f; Supply(++gifts % 3 == 0 ? "soda" : "ammo", "item" + (1 + part)); } if (part == 3 && t > 34f && Alive_ < 6) { yield return Clear(); break; } yield return null; }
                Supply("soda", "item" + (1 + part)); if (part < 3) Supply("ammo", "item" + (1 + part)); yield return .8f;
            }
            yield return Clear(); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "piano" && All(b => PitNav.Flat(b.Feet - f.Pos).magnitude > 4f)) { yield return .8f; Run.Kill(f, -1, Vector3.zero); yield return 1.6f; break; } /* nobody shot the rope: then it comes down by itself */ Tell("f7hurry", 100); Cue("quiet"); Slam("SOLD OUT", "THE TOWN IS ASLEEP"); yield return Breath(1.8f, "tape", "item4"); Goal("TO THE HAIR SALON");
        }

        // ---------------------------------------------------------------- 05: two brides, one hairdo

        IEnumerator EmbalmingBar()
        {
            yield return Come("05", "quiet", "LOOK IN THE MIRROR"); Heat(0f); Tell("f7twin", 2); Look(Mark("mirror2") + Vector3.up * .8f, 5f); yield return Again ? .4f : 1.4f; Tale("r_f7_05_brides"); yield return Again ? .6f : 2.6f; Tell("f7twin", 1); Heat(-1f); Cue("salon", true); Foe("splitends", "split1", 0, 4.2f * Tired, null, false); Foe("splitends", "split2", 1, 4.2f * Tired, null, false); Slam("SPLIT ENDS", "TWO BRIDES, ONE HAIRDO", false); Goal("SHOOT THE GOLDEN BOW"); yield return 2.4f; Tale("d_f7_05_hair"); int cut = Left("braid"); bool told = false; float t = 0f;
            while (Alive_ > 0 && t < 90f) { t += Dt; if (cut > 0 && Left("braid") == 0 && !told) { told = true; Slam("SNIP", "NOW SHOOT THE BRIDES"); Goal("SHOOT THEM ON THE FLOOR"); } cut = Mathf.Max(cut, Left("braid")); if (t > 30f && t - Dt <= 30f) Supply("ammo", "item1"); yield return null; } yield return Clear();
            Supply("soda", "item2"); yield return .8f; Goal("SHOOT THE WALK-INS"); Slam("WALK-INS", "NO APPOINTMENT", false); Tell("f7hurry", 150); yield return Stream(16, 9, .5f, 3f, "foe"); yield return Clear(); Tell("f7hurry", 100); yield return Breath(1.4f, "ammo", "item3"); Goal("TO THE MALL");
        }

        // ---------------------------------------------------------------- 06: a foot on skates

        IEnumerator Mall()
        {
            yield return Come("06", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); Tell("f7pane", 0, Marks("pane")); for (int i = 0; i < cracks.Length; i++) cracks[i] = 0; Tale("d_f7_06_mall"); yield return Arm(Pull("p90", "m60", "akm", "drum45"), "item1", null, "{grip}: TAKE THE GUN", 20f, true); Supply("ammo", "item1"); Supply("tape", "item2"); Heat(-1f); Cue("mall", true); MisterBlister.Crash = Glass; MisterBlister.Window = Window; var boss = Foe("misterblister", "boss", 0, 1.05f * Tired); Slam("MISTER BLISTER", "THE FOOT OF THE MALL", false); yield return 1.2f; Tale("r_f7_06_foot"); Goal("STAND AT A WINDOW"); bool open = false, zip = false, window = false; int step = 0; float t = 0f, gift = 24f; var him = boss == null ? null : (MisterBlister)boss.Brain;
            while (boss != null && !boss.Dead)
            {
                t += Dt; if (!window && t > 6f) { window = true; Tale("r_f7_06_window"); } bool now = boss.Is(PitMood.Open); if (now != open) { open = now; Goal(open ? "SHOOT THE ZIP" : him.Crashes == 0 ? "STAND AT A WINDOW" : "LET HIM HIT A WINDOW"); if (open && !zip) { zip = true; Tale("r_f7_06_zip"); Slam("CRASH", "HIS ZIP IS OPEN"); } }
                float s = boss.Share; if (step == 0 && s < .66f) { step = 1; Supply("soda", "item3"); Slam("HE HAS A HOLE IN HIS SOCK", "KEEP GOING"); } else if (step == 1 && s < .33f) { step = 2; Heat(1f); Slam("ON HIS LAST TOE", "KEEP GOING"); Supply("tape", "item4"); } if (t > gift) { gift = t + 22f; Box("ammo"); Supply("soda", "item4"); } if (t > 130f && (int)(t / 12f) != (int)((t - Dt) / 12f)) boss.Wound(boss.Most * .08f, boss.Middle, Vector3.zero, PitPain.Bash, -1, 0f); yield return null;
            }
            MisterBlister.Crash = null; MisterBlister.Window = null; Finish(); Sting("win"); Cue("quiet"); Slam("DEFEATED", "GET IT? THE FOOT"); yield return 2f; Goal("{grip}: TAKE THE GUITAR"); yield return Present("chainguitar", "guitar1", "r_f7_06_guitar", 30f); Slam("THE CHAIN GUITAR", "HOLD THE TRIGGER, IT CUTS"); yield return Breath(1.6f, "soda", "item4"); Goal("DOWN THE DRAIN");
        }
        readonly int[] cracks = new int[16];
        /// <summary>This place at a wall, or the one before the window next to it: never half in the wall beside it.</summary>
        Vector3 Window(Vector3 at) { float least = 4.8f; var to = at; for (int i = 1; i <= Marks("pane"); i++) { var q = Quaternion.Euler(0f, MarkYaw("pane" + i), 0f); var d = PitNav.Flat(at - Mark("pane" + i)); float side = Vector3.Dot(d, q * Vector3.right), deep = Vector3.Dot(d, q * Vector3.forward); if (Mathf.Abs(side) >= least || deep > 4.5f || deep < -1f) continue; least = Mathf.Abs(side); to = Mark("pane" + i) + q * new Vector3(Mathf.Clamp(side, -1.2f, 1.2f), 0f, deep); to.y = at.y; } return to; }
        /// <summary>He slid into the wall here. Which window was that? The third crack lets the shoppers out.</summary>
        int Glass(Vector3 at)
        {
            int best = -1; float least = 3.4f; for (int i = 1; i <= Marks("pane"); i++) { float d = PitNav.Flat(Mark("pane" + i) - at).magnitude; if (d < least) { least = d; best = i; } } if (best < 0) return 0; if (cracks[best] >= 3) return 1; cracks[best] += Easy ? 1 : 2; if (cracks[best] < 3) { Tell("f7pane", best, cracks[best]); return cracks[best]; }
            Tell("f7pane", best, 3); for (int k = 0; k < 3 && Left("fan") < Most_(7); k++) { var f = Foe("fan", "shop" + (best * 3 - 2 + k), 0, 1f, null, false); if (f == null) continue; var to = Mark("pane" + best) + Quaternion.Euler(0f, MarkYaw("pane" + best), 0f) * new Vector3((k - 1) * 1.3f, 0f, 1.4f); ((Fan)f.Brain).Plan(fan => fan.Straight(to, .5f, 6f)); } return 3;
        }

        // ---------------------------------------------------------------- 07: a pipe full of fans

        IEnumerator Undertaking()
        {
            yield return Come("07", "chain", "HOLD THE TRIGGER, WALK"); Heat(.7f); Supply("chainguitar", "item1"); Tale("r_f7_07_pipe"); Tell("f7hurry", 150); var end = Mark("exit"); Errand = end; float t = 0f, next = .4f; int all = Share_(30), n = 0, back = 0; float nextBack = 11f; while (n < all || Alive_ > 0 && !All(b => PitNav.Flat(b.Feet - end).magnitude < 3f))
            {
                t += Dt; if (n < all && t > next && Left("fan") < Most_(10)) { next = t + (Easy ? 1.6f : .85f); n++; Ahead_(); } if (t > nextBack && back < (Easy ? 1 : 3)) { nextBack = t + 8f; if (Behind_(Easy ? 2 : 4) > 0 && back++ == 0) { Slam("BEHIND YOU", "TURN ROUND, THEN ON", false); } } if (t > 40f && t - Dt <= 40f) Supply("soda", "item3"); if (t > 100f) break; yield return null;
            }
            Errand = null; Goal("CLEAR THE PIPE"); yield return Clear(); Tell("f7hurry", 100); Slam("BEST GIG IN YEARS", "UP THE LADDER"); yield return Reach("exit", b => PitNav.Flat(b.Feet - end).magnitude < 3f, "r_f4_arrows", 45f); Sting("clear"); Veil(1f, .7f); yield return 1f;
        }
        /// <summary>And a few behind you, so that nobody just walks backward and saws.</summary>
        int Behind_(int n) { float z = 1e9f; foreach (var b in Run.Bodies) if (b.Standing) z = Mathf.Min(z, b.Feet.z); int made = 0; for (int i = Marks("climb"); i >= 1 && made < n; i--) { float d = z - Mark("climb" + i).z; if (d > 4.5f && d < 16f) { Fan_("climb" + i); made++; } } if (made == 0) return 0; for (; made < n; made++) for (int i = 1; i <= Marks("climb"); i++) { float d = z - Mark("climb" + i).z; if (d > 4.5f && d < 16f) { Fan_("climb" + i); break; } } Noise("fan_moan", new Vector3(Mark("climb1").x, Mark("climb1").y + 1f, z - 5f), 1f); return made; }
        /// <summary>In the pipe they come out of the side pipes and from the far end, always before you.</summary>
        void Ahead_() { float z = 0f; foreach (var b in Run.Bodies) if (b.Standing) z = Mathf.Max(z, b.Feet.z); string best = null; float least = 1e9f; for (int i = 1; i <= Marks("climb"); i++) { float d = Mark("climb" + i).z - z; if (d > 6.5f && d < least) { least = d; best = "climb" + i; } } if (best == null || Dice.Next(3) == 0) best = "foe" + (5 + Dice.Next(4)); if (PitNav.Flat(Mark(best)).z < z + 5f) best = "foe8"; Fan_(best); }

        // ---------------------------------------------------------------- 08: the drive

        IEnumerator HearseHearse() { Veil(1f, .1f); yield return Come("08", "hearse", "{grip}: GRAB THE WHEEL", true); Heat(0f); Supply("soda", "item1"); Supply("ammo", "item2"); Supply(Pull("hand50"), "item4"); /* for the hand that does not steer */ yield return .4f; Veil(0f, 1.2f); Tale("r_f7_08_wheel"); yield return Drive(Easy ? 78f : 86f, Easy ? 2 : 4); }

        // ---------------------------------------------------------------- 09: ticket, hook, bell

        IEnumerator GateCrash()
        {
            Veil(1f, .1f); yield return Come("09", "gate", "{grip}: CATCH HIS HEAD", true); Heat(0f); Stand("turnstile", "turnstile", Mark("turnstile1"), MarkYaw("turnstile1")); Stand("ticket", "ticket", Mark("ticket1") + Vector3.up * .15f, MarkYaw("ticket1")); Stand("hook", "hook", Mark("hook1") + Vector3.down * .6f, MarkYaw("hook1")); Tell("f7watch", 2, PitCrowd.Sway, new Vector3(1f, 0f, 0f), "queue"); Veil(0f, 1f); Tale("r_f7_09_gate"); yield return Again ? .4f : 2.6f; Heat(-1f); Supply("ammo", "item1"); Supply(Pull("magnum", "1911", "hand50"), "item2"); int caught = Deadhead.Caught; Foe("deadhead", "deadhead1"); Slam("DEADHEAD", "{grip} IT, SWING, LET GO", false); Tale("r_f7_09_head"); yield return Clear(); if (Deadhead.Caught > caught) Slam("GOOD CATCH", "HE STILL LOOKS FOR IT"); yield return .8f;
            yield return ByHands(1, "ticket", "ticket1", "{grip}: TAKE THE TICKET", "r_f7_09_gate", 60f); Away("ticket"); Click(1); Foe("deadhead", "deadhead2"); if (!Easy) Foe("pallbearer", "foe3"); yield return Stream(12, 8, .5f, 7f, "foe"); yield return Clear(1); Supply("soda", "item3"); yield return Clear();
            yield return ByHands(1, "hook", "hook1", "{grip}: PULL THE HOOK", "r_f7_09_gate", 60f); Away("hook"); Say("d_f7_09_hook"); Click(2); Foe("deadhead", "deadhead1"); Foe("deadhead", "deadhead3"); yield return Stream(Easy ? 4 : 8, 6, .7f, 7f, "foe"); if (!Easy) Foe("pallbearer", "foe5"); yield return Clear(1); Supply("ammo", "item2"); yield return Clear(); Supply("tape", "item4");
            Goal("SHOOT THE BELL"); var bell = Run.Spawn("tollbell", Mark("bell1"), MarkYaw("bell1"), 0, RoomNow, 1f, false); var it = bell == null ? null : (TollBell)bell.Brain; Tell("point", 1, 0, Mark("bell1")); yield return Until(() => it == null || it.Rings > 0, 45f); Tell("point", 0); Click(3); yield return 1f; yield return Breath(1.8f, "soda", "item3"); Goal("THROUGH THE GATE");
        }
        void Click(int n) { Act("turnstile", "turn", false); Noise("bell_ring", Mark("turnstile1") + Vector3.up, .5f); Slam(n == 1 ? "TICKET, PLEASE" : n == 2 ? "A HOOK. FINE" : "DING DONG", n == 3 ? "THE GATE IS OPEN" : n + " OF 3"); }

        // ---------------------------------------------------------------- 10: THE EARWORM

        PitFoe worm; int popped; string Plugs { get { return popped == 0 ? "SHOOT THE FIVE PLUGS" : popped == 4 ? "SHOOT THE LAST PLUG" : "SHOOT " + (5 - popped) + " MORE PLUGS"; } }
        IEnumerator Encore()
        {
            yield return Come("10", "quiet", "{grip}: TAKE THE GUN"); Heat(0f); Tell("f7watch", 1, PitCrowd.Sway, new Vector3(1f, 0f, 0f), "wave"); Supply("soda", "item2"); Supply("tape", "item3"); yield return Arm(Pull("m60", "akm", "fal", "drum45"), "start1", null, "{grip}: TAKE THE GUN", 16f, true); Supply("ammo", "item1"); if (!Again) { Say("d_f7_10_hole"); yield return 2.4f; } worm = Foe("earworm", "boss", 0, Tired); if (worm == null) yield break; var him = (Earworm)worm.Brain; popped = 0; Earring.Loose = false; Tell("f7loose", 0); Earring.Popped = f => { popped++; him.Loses(.07f); Goal(popped < 5 ? Plugs : "SHOOT HIM WHEN HE STICKS"); }; Earworm.Swallowed = Swallow; for (int i = 1; i <= 5; i++) { var at = Mark("ring" + i); at.y = Mark("stage").y; Run.Spawn("earring", Run.OnFloor(at + Vector3.up), MarkYaw("ring" + i), 0, RoomNow, .82f); }
            Cue("boss1", true); Heat(-1f); Slam("THE EARWORM", "YOU KNOW THE TUNE", false); yield return 2f; Tale("r_f7_10_worm"); Goal("SHOOT THE FIVE PLUGS"); float t = 0f, gift = 15f; int struck = 0, gifts = 0; bool open = false, wave = false, big = false; int fans = 0;
            while (!him.Spent && !worm.Dead)
            {
                t += Dt; if (!wave && waveFor > 0f) { wave = true; Tale("r_f7_10_wave"); Slam("THE WAVE", "HE BITES WHERE IT ENDS", false); } bool now = worm.Is(PitMood.Open); if (now != open) { open = now; Goal(open ? "HE IS STUCK, SHOOT HIM" : popped < 5 ? Plugs : "STEP ASIDE WHEN HE BITES"); } if (him.Strikes != struck) { struck = him.Strikes; if ((!Easy || struck % 2 == 0) && Left("fan") < Most_(6)) { fans++; for (int i = 0; i < (Easy ? 2 : 4); i++) Fan_(Far_("orbit", 12f)); } }
                if (!big && him.Claps > 0) { big = true; Slam("A BIG HAND", "THE STANDS THROW THEIRS", false); } if (t > gift) { gift = t + 14f; Box("ammo"); if (++gifts % 2 == 0) Box("soda"); } if (t > 95f && (int)(t / 12f) != (int)((t - Dt) / 12f)) { him.Loses(.08f); foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Earring e && !e.Bare) { f.Wound(f.Most * .5f, f.Rig.Point("plug"), Vector3.zero, PitPain.Bash, -1, 0f); break; } } yield return null;
            }
            // Act two: he is hungry.
            foreach (var f in Run.Foes) if (!f.Dead && f.Brain is Earring e && !e.Bare) f.Wound(f.Most * .9f, f.Rig.Point("plug"), Vector3.zero, PitPain.Bash, -1, 0f); yield return 1f; him.Act_ = 2; Tell("f7act", worm.Id, 2); Earring.Popped = null; Earring.Loose = true; Tell("f7loose", 1); Cue("boss2", true); Slam("HE IS HUNGRY", "HE EATS THE LIGHT TOWERS", false); Tale("r_f7_10_swallow"); Goal("CUT A LOOP OFF THE WORM"); Supply("chainguitar", "item1"); int loops = Left("earring"); t = 0f; gift = 16f; bool saw = false, coughs = worm.Is(PitMood.Open);
            while (!him.Spent && !worm.Dead)
            {
                t += Dt; if (!saw && t > 9f) { saw = true; Tale("r_f7_10_saw"); } int left = Left("earring"); if (left < loops) { for (; loops > left; loops--) him.Loses(.03f); Slam(left == 0 ? "NO LOOPS LEFT" : "IT WALKS AWAY", left == 0 ? "NOW HIM" : left + " LOOPS LEFT"); Goal(left == 0 ? "SHOOT HIM WHEN HE COUGHS" : "CUT THE NEXT LOOP"); } bool now = worm.Is(PitMood.Open); if (now != coughs) { coughs = now; if (now) Goal("HE COUGHS, SHOOT HIM"); else Goal(left == 0 ? "DODGE, THEN SHOOT HIM" : "CUT A LOOP OFF THE WORM"); }
                if (t > gift) { gift = t + 22f; Box("ammo"); Box("soda"); if ((int)t % 3 == 0) Supply("tape", "item4"); } if (t > 85f && (int)(t / 12f) != (int)((t - Dt) / 12f)) him.Loses(.08f); yield return null;
            }
            him.Asleep = true; Earworm.Swallowed = null; foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != worm) Run.Kill(f, -1, Vector3.up); Cue("quiet"); Heat(0f); worm.Rethink(Leaves(worm)); Goal(""); Slam("HE RUNS AWAY", "INTO THE BIGGEST EAR IN TOWN", false); Look(Mark("ear1"), 4f); yield return 2.4f; Say("r_f7_11_ear"); yield return 2.6f; Veil(1f, .9f); yield return 1.2f;
        }
        IEnumerator Leaves(PitFoe f) { f.Act("sink", 1f, true); yield return 1.4f; f.Act("hidden", 1f, true); yield return 60f; }
        void Swallow(int n) { string[] parts = { "t2", "t1", "st", "t4", "t3" }; if (n < 1 || n > parts.Length) return; Tell("f7part", worm == null ? -1 : worm.Id, 0, worm == null ? Vector3.zero : worm.Pos + Vector3.up * 7f, parts[n - 1]); }

        // ---------------------------------------------------------------- 11: the third bar

        internal static int Bones; /* how many of the three were hit in the right order */
        IEnumerator OutOfMyHead()
        {
            Veil(1f, .1f); yield return Come("11", "boss3", "{grip}: PULL HIS TAIL", true); Heat(0f); Stand("tail", "wormtail", Mark("tail"), MarkYaw("tail")); Tell("base", 0, 0, Vector3.zero, "tail|stuck"); Tell("f7rope", 60); yield return .5f; Veil(0f, 1.4f); Tale("r_f7_11_tail"); yield return ByHands(3, "tail", "tail1", "{grip}: HAND OVER HAND", "r_f7_11_tail", 60f); Act("tail", "out"); Noise("worm_rise", Mark("tail1"), 1f); Goal(""); Tell("f7hook", 1, 0, Mark("tail1") + Vector3.up * 1.2f); Slam("POP", "HE LETS GO OF THE HOOK"); yield return 2.4f; Away("tail"); Sting("pickup");
            // Two bars everybody knows. The third one was never written.
            Cue("bones", true); var bench = Mark("bench1"); Goal("UP TO THE BONES"); yield return Reach("bench1", b => PitNav.Flat(b.Feet - bench).magnitude < 2.4f && b.Feet.y > bench.y - .5f, "r_f4_arrows", 45f); Tale("r_f7_11_bar"); Bones = 0; Tell("f7bone", 0); var at = (Mark("bone1") + Mark("bone3")) * .5f; at.y = bench.y; var three = Run.Spawn("bones", at, MarkYaw("bone2"), 0, RoomNow, 1f, false); var play = three == null ? null : (EarBones)three.Brain; Goal("HIT THE GLOWING BONES"); if (play != null) play.Hit = n => { Tell("f7bone", n); if (n == 3) Slam("AGAIN", "ALL THREE, LEFT TO RIGHT"); }; yield return Wait(() => play == null || play.Played >= 6, "r_f7_11_bar", "bone2", null, 70f);
            // Everybody wakes up.
            Tell("f7bone", 9); Cue("hookfound", true); Tell("f7watch", 4, PitCrowd.Cheer, new Vector3(1.3f, 0f, 0f), "crowd"); Tell("f7doug", 1, Mathf.RoundToInt(MarkYaw("doug1")), Mark("doug1"), "dig"); Veil(.85f, .5f, true); Slam("THE THIRD BAR", "THE WHOLE TOWN IS AWAKE"); Goal("WALK UP TO THE HOLE"); yield return .7f; Dim(1.25f, 5f); Veil(0f, 2.4f, true); Look(Mark("doug1") + Vector3.up * 14f, 18f); Noise("crowd_roar", Mark("exit"), 1f); var rim = Mark("exit"); { int edge = Run.Floor.Nav.Nearest(rim + Vector3.forward * 1.9f, 2f); if (edge >= 0) rim = Run.Floor.Nav.Place(edge); /* right at the rim, or one sees only the far stands */ } Errand = rim; yield return Until(() => All(b => PitNav.Flat(b.Feet - rim).magnitude < 1.3f), 11f); Goal(""); yield return .8f; Say("r_f7_12_awake"); yield return 5f; Say("d_f7_12_full"); yield return 5.4f; Errand = null; Veil(1f, 1f, true); yield return 1.2f;
        }

        // ---------------------------------------------------------------- the way home

        IEnumerator RideHome()
        {
            Veil(1f, .1f, true); yield return Come("08", "ride", "", true); Heat(0f); Tell("van", 1); Tell("f7home", 1); yield return .3f; if (van != null) { van.Limit = .75f; van.Roll(); } Dim(1.3f, .1f); Veil(0f, 2.4f, true); yield return 1.4f; Slam("THE HOOK", "YOU HAVE IT BACK"); yield return 8f; Say("d_f7_12_bye"); yield return 6f; Tell("fireworks"); Say("r_f7_12_button"); Goal("HIT THE RED BUTTON"); var at = Mark("hood2") + new Vector3(.42f, .4f, -1.4f); var button = Run.Spawn("lamp_red", at, 180f, 0, RoomNow, 1f, false); if (Run.Quiet || PitTest.Driving) { yield return 6f; if (button != null && !button.Dead) Run.Kill(button, -1, Vector3.zero); } yield return Until(() => button == null || button.Dead, 90f); Sting("win", 3f); Slam("DEAD ON TOUR", "THE DEAD SAY THANKS"); Tell("fireworks"); yield return 6f; Tell("van", 0);
        }
    }
}
#endif
