#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor4(Dictionary<string, Func<PitScript>> table) { table["on-air"] = () => new Floors.OnAir(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Level 0, ON AIR (0.5.1: the beginning of everything, before LOST AND FOUND). Tonight is your very first show. The tower over the venue can send your song to the whole city: climb it, learn your gear on the way, plug in, play. Then MISTER HUSH, the neighbor who has left three complaints on the answering machine, turns the lights out, takes the song apart and drops it down the trash chute, and you after it.
    /// Every piece of gear is met the same way: one line, a goal that names the button, one safe try that waits until you did it, then it is what the room is about.
    /// This file tells the story (host); OnAirLessons.cs has the lessons, OnAirRace.cs the lap, OnAirEnd.cs posters and blackout; OnAirShow.cs does what every machine sees and feels by itself; OnAirCoach.cs plays for the test players.
    /// </summary>
    internal sealed partial class OnAir : PitScript
    {
        internal override string Slug { get { return "on-air"; } } internal override string Song { get { return "take-it-back"; } } internal override string Title { get { return "ON AIR"; } } internal override int Number { get { return 5; } } internal override float ParMinutes { get { return 22f; } } internal override string Club { get { return "axe"; } }
        internal override string[] Cast { get { PitBrains.Has("pigeon"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "pigeon", "spotter", "dish", "cableguy", "hotair", "headliner", "brollybat", "klepto", "yesman", "staplegator", "spindoctor", "popstar" }; } }
        internal override string[] Things { get { return new[] { "gloves", "jetpack", "wings", "builder", "ring", "balloon", "hailgun", "loudspeaker", "jackplug", "socket", "lamp_red", "paperbag", "hailball", "ringbeam", "sandbag", "drumkit", "paperplane", "staple", "needle", "bottle", "smashbox", "racegate", "roadie_drone", "buttonstand", "poster_pit", "poster_circuit", "poster_records", "redbutton" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "coat check", CoatCheck), B("02", "billboard alley", BillboardAlley), B("03", "water towers", WaterTowers), B("04", "dish farm", DishFarm), B("05", "the long way", LongWay), B("06", "hail room", HailRoom), B("07", "the chase", TheChase), B("08", "cloud nine", CloudNine), B("09", "the plug", ThePlug), B("10", "the headliner", TheHeadliner) };
        }

        // ---------------------------------------------------------------- what every room needs

        /// <summary>Nothing may stop anybody: after a minute without progress a line and arrows help, after two and a half the crew does it for you.</summary>
        const float Help = 60f, Enough = 150f;
        int last = -1, tries; bool Again { get { return tries > 0; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Clean(); }
        IEnumerator Come(string room, string cue, PitPowers powers, string goal)
        {
            if (At != last) { tries = 0; foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); } last = At; int to = Index(room);
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } yield return null; } }
            yield return Enter(room); int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Give(powers); Errand = null; Tell("course", 0); Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>The next step: what ROADIE has not got round to saying about the last one is not said any more.</summary>
        void Next_(string line) { if (Again) return; Tell("unsay"); Say(line); }
        void Supply(string what, string mark) { if (!Run.Items.Waiting(what)) Give(what, mark); }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Everybody gets there: over the course of marks (test players follow it, and so do the arrows). Who has not made it long after the first one is pulled up by the crew.</summary>
        IEnumerator Reach(string course, Func<PitBody, bool> there, string help, float most = Enough)
        {
            var marks = course.Split(' '); string end = marks[marks.Length - 1]; var goal = Mark(end); Tell("course", 1, 0, Vector3.zero, course); Errand = goal; float t = 0f, some = 0f; bool said = false;
            while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 30f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw(end)), goal); yield return .3f; break; } yield return null; }
            Errand = null; Tell("course", 0); Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, string mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Help) { said = true; if (help != null) Say(help); if (mark != null) Tell("point", 1, 0, Mark(mark)); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f) { int had = -1; float still = 0f, t = 0f; bool said = false; while (Run.Alive > left && t < most) { t += Dt; if (Run.Alive != had) { had = Run.Alive; still = 0f; } else still += Dt; if (!said && still > Help) { said = true; if (Run.Quiet) foreach (var f in Run.Foes) if (!f.Dead) Debug.Log("ONAIR left " + f.Kind + " hp " + f.Hp.ToString("0") + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + " clip " + f.Rig.Action + " | " + (Run.Bodies[0] as PitPuppet)?.Pilot?.Doing + " at " + (Run.Bodies[0].Feet - PitStage.Home).ToString("0.0")); foreach (var f in Run.Foes) if (!f.Dead) { Tell("point", 1, 0, f.Middle); break; } } if (still > Enough) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up); break; } yield return null; } if (said) Tell("point", 0); }
        /// <summary>One of your old things on a pedestal: line, goal with the button, everybody has it as soon as one hand touches it.</summary>
        IEnumerator Gift(string prop, string mark, string line, string goal, PitPowers powers, string title, string sub) { var at = Mark(mark); got = false; Stand("gift", prop, at + Vector3.up * .95f, MarkYaw(mark)); Tell("gift", 1, 0, at + Vector3.up * .95f); Errand = at; Tale(line); Goal(goal); Tell("course", 1, 0, Vector3.zero, mark); yield return Wait(() => got, "r_f4_arrows", mark, null, 45f); Tell("gift", 0); Away("gift"); Tell("course", 0); Errand = null; Give(powers); Sting("pickup"); Slam(title, sub); yield return 1.2f; }
        bool got; void Flight(int many, int number) { for (int i = 0; i < many; i++) { string m = "high" + ((number * 2 + i) % 6 + 1); var f = Run.Spawn("pigeon", Mark(m) + new Vector3(i * .7f - many * .35f, i % 2 * .4f, 0f), MarkYaw(m), number + 10, RoomNow); if (f == null) break; } }

        // ---------------------------------------------------------------- 01 is in OnAirLessons.cs, 02: gloves

        IEnumerator BillboardAlley()
        {
            yield return Come("02", "crawl2", PitPowers.Climb, "{grip}, PULL, LET GO: FLY"); Tell("awnings", 1); Tale("r_f4_02_fling"); Supply("ammo", "item1"); yield return Over(1, "r_f4_02_awning"); Slam("NICE THROW", "TWO MORE"); Tale("r_f4_02_pigeons"); Goal("HIT THE FAT PIGEON"); Flight(3, 1); yield return Clear();
            Supply("soda", "item2"); Goal("AGAIN: {grip} AND PULL"); yield return Over(2, "r_f4_02_fling"); Goal("HIT THE FAT PIGEON"); Flight(4, 2); yield return Clear();
            Goal("LAST ONE: {grip} AND PULL"); yield return Over(3, "r_f4_02_fling"); yield return First(Pull("lever", "fal", "spr"), "gun1", "r_l0_02_gun", "{grip}: TAKE THE GUN", 40f); Cue("fight1"); Tale("r_f4_02_cable"); Goal("STEP OFF HIS CABLE"); Foe("cableguy", "gate1"); yield return Clear(); yield return 1f; Flight(3, 3); Foe("cableguy", "foe1"); if (Run.Players > 1) Foe("cableguy", "foe2"); Supply("soda", "item4"); yield return Clear(); yield return Breath(1.6f, "ammo", "item4"); Goal("GO ON");
        }
        IEnumerator Over(int gap, string help) { float edge = Mark("land" + gap).x - 1.3f; yield return Reach("gap" + gap + " land" + gap, b => b.Feet.x > edge && b.Feet.y > Mark("land" + gap).y - .6f, help); }

        // ---------------------------------------------------------------- 03 and 04: jetpack

        IEnumerator WaterTowers()
        {
            yield return Come("03", "crawl", PitPowers.Climb, "TOUCH THE JETPACK"); if (!Again) Say("h_l0_03_height"); yield return Gift("jetpack", "pack", "r_l0_03_pack", "TOUCH THE JETPACK", PitPowers.Climb | PitPowers.Jet, "JETPACK", "{jet}: STRAIGHT UP");
            if (!Taught) yield return Hop_();
            Tale("r_f4_03_balloons"); Goal("FLY AND POP 6 BALLOONS"); for (int i = 1; i <= 6; i++) Foe("balloon", "balloon" + i, 0, 1f, null, false); Tell("course", 1, 0, Vector3.zero, "balloon1 balloon2 balloon4 balloon3 balloon5 balloon6"); yield return Wait(() => Count("balloon") == 0, "r_f4_03_balloons", "balloon5", () => { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "balloon") Run.Kill(f, -1, Vector3.zero); }); Tell("course", 0); Sting("clear"); yield return .8f;
            Cue("fight1"); Goal("HIT THE FAT PIGEON"); Flight(4, 1); yield return 3f; Supply("ammo", "item3"); yield return Clear(); Tale("r_f4_03_spotter"); Goal("BREAK THE LAMP"); Foe("spotter", "high1"); yield return Clear(); Supply("soda", "item2"); yield return .8f;
            Goal("CLEAR THE SKY"); Foe("spotter", "high2"); Foe("spotter", "high3"); Flight(3, 2); yield return Clear(); yield return Breath(1.6f, "soda", "item3"); Goal("GO ON");
        }

        /// <summary>The safe try of the jetpack: straight up onto a roof one can see from the pedestal, and down again. Until 0.5.0 it was a ring over the player's head; nobody found out that the stick steers.</summary>
        IEnumerator Hop_()
        {
            string up = HasMark("tank") ? "tank" : "perch1"; var top = Mark(up); float home = Mark("pack").y; Next_("r_l0_03_tank"); Goal("{jet}: UP ON THE TANK"); Tell("point", 1, 0, top); yield return Reach(up, b => b.Feet.y > top.y - .6f && PitNav.Flat(b.Feet - top).magnitude < 5f, "r_l0_03_steer"); Sting("sting"); Slam("WELL FLOWN", "NOW DROP BACK DOWN TO THE ROOF"); Goal("DROP BACK DOWN TO THE ROOF"); Tell("point", 1, 0, Mark("pack")); yield return Reach("pack", b => b.Feet.y < home + 1.6f, "r_l0_03_down"); Sting("sting"); yield return .5f;
        }

        IEnumerator DishFarm()
        {
            yield return Come("04", "crawl2", PitPowers.Climb | PitPowers.Jet, Taught ? "{grip}: TAKE THE GUN" : "{map}: SEE THE MAP"); yield return Learn(Try.Map, "r_l0_04_map", "{map}: SEE THE MAP"); yield return Arm(Pull("fal", "spr", "lever", "vec"), "item1", Again ? null : "r_f4_04_gun", "{grip}: TAKE THE GUN", 20f); Tale("r_f4_04_dish"); Cue("fight2"); Goal("SHOOT THE RED SPOT BEHIND"); Foe("dish", "dish1"); yield return 1.5f; Foe("dish", "dish2"); yield return Clear(); Supply("soda", "item1"); Supply("ammo", "item2"); yield return 1f;
            Tale("r_f4_04_hot"); Goal("GET BEHIND THEM"); Foe("dish", "dish4"); Foe("dish", "dish6"); if (Run.Players > 1) { yield return 2f; Foe("dish", "dish5"); } yield return 2.5f; Foe("spotter", "high4"); yield return Clear(1); Supply("soda", "item3"); Supply("ammo", "item3"); yield return Clear(); yield return Breath(1.8f, "soda", "item4"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 05: wings

        IEnumerator LongWay()
        {
            yield return Come("05", "quiet", PitPowers.Climb | PitPowers.Jet, "TOUCH THE WINGS"); Supply("ammo", "item1"); if (!Again) Say("h_l0_05_stuff"); yield return Gift("wings", "wings", "r_l0_05_wings", "TOUCH THE WINGS", PitPowers.Climb | PitPowers.Jet | PitPowers.Glide, "WINGS", "{wings}"); for (int i = 1; i <= 7; i++) Stand("ring" + i, "ring", Mark("ring" + i), MarkYaw("ring" + i)); Tell("rings", 7); Tell("updrafts", 1); Cue("glide"); Tale("r_f4_05_jump"); Goal("JUMP. {wings}"); float z = Mark("deck").z, y = Mark("deck").y; bool company = false;
            // The first half is only air. The second one has thieves in it; nobody has to stop for them.
            var fly = new PitThread(); fly.Start(Reach("edge ring1 ring2 ring3 ring4 ring5 ring6 ring7 deck", b => b.Feet.y > y - 1f && b.Feet.z > z - 7f, "r_f4_05_updraft")); float half = Mark("ring4").z; bool told = false;
            while (fly.Step(Dt)) { if (!told && Some(b => b.Feet.z > Mark("ring1").z)) { told = true; Goal("FOLLOW THE RINGS"); Tale("r_f4_05_updraft"); } if (!company && Some(b => b.Feet.z > half)) { company = true; Tale("r_f4_05_company"); Goal("FOLLOW THE RINGS"); Flight(3, 1); } yield return null; }
            Tell("rings", 0); Slam(through >= 7 ? "ALL SEVEN RINGS" : "LANDED", through >= 7 ? "FIRST TIME, TOO" : Mathf.Min(7, through) + " RINGS OF 7"); Cue("fight1"); Goal("HIT THE THIEVES"); Foe("klepto", "foe1"); if (Run.Players > 1) Foe("klepto", "foe2"); if (Count("pigeon") == 0) Flight(3, 2); Supply("soda", "item3"); yield return Clear(); yield return Breath(1.6f, "ammo", "item4"); yield return TheLap(); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 06: the builder

        IEnumerator HailRoom()
        {
            // The jetpack stays on from now on (until 0.5.0 this room took it away without a word).
            var tools = PitPowers.Jet | PitPowers.Glide | PitPowers.Build; yield return Come("06", "quiet", PitPowers.Jet | PitPowers.Glide, Again ? "TOUCH THE BUILDER" : ""); Heat(0f); Stand("hail", "hailgun", Run.OnFloor(Mark("hail") + Vector3.up * .3f), MarkYaw("hail")); Stand("speaker", "loudspeaker", Mark("speaker"), MarkYaw("speaker")); Tell("speaker", 1);
            // He says who he is and what he wants before anything happens: nobody has to guess what the box in the ring is.
            if (!Again) { Goal(""); Tell("point", 1, 0, Mark("speaker")); Say("r_l0_06_hello"); Slam("THE LOUDSPEAKER", "HE SINGS FOR YOU TONIGHT"); yield return 7f; Tell("point", 0); }
            yield return Gift("builder", "builder", "r_l0_06_builder", "TOUCH THE BUILDER", tools, "BUILDER", "{build}, LET GO"); Cue("crawl"); yield return Learn(Try.Bare, "r_l0_06_bare", "{fists}: EMPTY HANDS"); Tell("hail", 1); Tale("r_f4_06_wall"); Goal("{build}: WALL"); Errand = Mark("wall1"); Tell("course", 1, 0, Vector3.zero, "wall1"); float stands = 0f; yield return Wait(() => Walled() && (stands += Dt) > 1.4f, "r_l0_06_builder", "wall1"); Tell("hail", 0); Tell("course", 0); Errand = null; Act("hail", "hit"); Slam("IT JAMMED", "WALLS STOP EVERYTHING"); yield return 1.6f;
            float high = Mark("step").y; Tale("r_f4_06_ramp"); Goal("{jet}: GET ON THE LEDGE"); yield return Reach("ramp1 step", b => b.Feet.y > high - .5f, "r_f4_06_ramp", Enough); Sting("sting"); yield return Arm(Pull("p90", "vec", "m1014"), "item4", Again ? null : "r_f4_06_gun", "{grip}: TAKE THE GUN", 22f);
            // Three quarters of a minute: he sings as long as nobody stands on his stage. Some of them want exactly that.
            Heat(-1f); Cue("arena"); Tale("r_l0_06_guard"); Goal("KEEP THEM OFF THE SPEAKER"); Slam("KEEP THEM OFF HIM", "HE STOPS IF THEY TOUCH HIM", false); Play(1, "verse"); Tell("course", 1, 0, Vector3.zero, "ramp1 speaker"); bool down = false, cried = false; float up = 0f, next = 2f, off = 0f, all = 0f, lure = 6f; int wave = 0, step = -1; bool half = false; var at = Mark("speaker"); while (up < Air && all < 200f)
            {
                all += Dt; if (!down && (all > 12f || All(b => b.Feet.y < at.y + 1.5f && PitNav.Flat(b.Feet - at).magnitude < 5f))) { down = true; Tell("course", 0); } bool taken = false; foreach (var f in Run.Foes) taken |= OnHim(f, at); off = taken ? off + Dt : 0f; bool sings = off < .8f; if (sings) up += Dt; if (!sings && !cried) { cried = true; Say("r_l0_06_help"); } int now = Mathf.FloorToInt(up / Air * 50f) * 2 + (sings ? 1 : 0); if (now != step) { step = now; Tell("upload", now >> 1, now & 1); if (Run.Quiet && (now >> 1) % 10 == 0) Debug.Log("ONAIR upload " + (now >> 1) + " at " + all.ToString("0") + " taken " + taken + " alive " + Run.Alive); }
                if (all > next && Run.Alive < 5 + Run.Players) { next = all + 8.5f; Wave(wave++); } if ((lure -= Dt) <= 0f) { lure = Lured(at) ? 9f : 1f; } if (!half && up > Air * .5f) { half = true; Say("r_l0_06_half"); Play(3); Supply("soda", "item1"); Supply("ammo", "item2"); } yield return null;
            }
            Tell("upload", 50, 1); Goal("FINISH THEM"); Supply("ammo", "item1"); var finish = new PitThread(); finish.Start(Clear()); float call = 0f, calls = 0f; int count = Run.Alive; while (finish.Step(Dt)) { if (Run.Alive != count) { count = Run.Alive; calls = 0f; } calls += Dt; if ((call -= Dt) <= 0f) { call = 7f; foreach (var f in Run.Foes.ToArray()) { if (f.Dead || f.Flying) continue; if (calls > 9f) PitPanels.Break?.Invoke(f.Middle, 6f); /* nobody hides behind a wall forever */ if (f.Pos.y < high - .8f) continue; Vector3 to; if (Below(f, at, high, out to)) f.Rethink(Brains.Floor1Brain.Hop(f, to)); } } yield return null; } /* the throwers come down */ Play(0); Tell("speaker", 0); if (!Again) Say("r_l0_06_done"); Slam("FIRST VERSE IS OUT", "SOMEBODY HUMS IT ALREADY"); yield return Breath(1.8f, "soda", "item4"); Cue("quiet"); Goal("UP THE LEDGE, GO ON"); Tell("course", 1, 0, Vector3.zero, "ramp1 step exit");
        }
        /// <summary>A free place on the roof for one of the throwers, a little away from the loudspeaker and near one of the players.</summary>
        bool Below(PitFoe f, Vector3 at, float high, out Vector3 to)
        {
            PitBody near = null; foreach (var b in Run.Bodies) if (b.Standing && (near == null || (b.Feet - f.Pos).sqrMagnitude < (near.Feet - f.Pos).sqrMagnitude)) near = b; to = f.Pos; if (near == null) return false; for (int i = 0; i < 24; i++) { to = Run.OnFloor(near.Feet + Quaternion.Euler(0, f.Id * 77f + i * 47f, 0) * Vector3.forward * (3f + i * .2f) + Vector3.up * 1.2f); if (to.y < high - 1.5f && PitNav.Flat(to - at).magnitude > Keep + 1f && Run.Floor.Nav.Walkable(to, .9f)) return true; } return false;
        }
        /// <summary>How far round him nobody may stand; the ring on the floor shows just that.</summary>
        internal const float Keep = 2f;
        static bool OnHim(PitFoe f, Vector3 at) { return !f.Dead && !f.Flying && PitNav.Flat(f.Pos - at).magnitude < f.Radius + Keep - .3f && Mathf.Abs(f.Pos.y - at.y) < 1.8f; }
        /// <summary>One of those on foot who is not busy with a player goes for the loudspeaker.</summary>
        bool Lured(Vector3 at)
        {
            foreach (var f in Run.Foes) if (OnHim(f, at)) return true; PitFoe best = null; float least = 16f; foreach (var f in Run.Foes) { if (f.Dead || f.Flying || f.Pos.y > at.y + 1.8f || f.Is(PitMood.Hot) || f.Is(PitMood.Stunned) || f.Is(PitMood.Air)) continue; bool busy = false; foreach (var b in Run.Bodies) busy |= b.Standing && (b.Feet - f.Pos).magnitude < 3.4f; float d = PitNav.Flat(f.Pos - at).magnitude; if (!busy && d < least) { least = d; best = f; } }
            if (best == null) return false; best.Rethink(Bother(best, at)); return true;
        }
        IEnumerator Bother(PitFoe f, Vector3 at) { for (float t = 0f; t < 7f && PitNav.Flat(at - f.Pos).magnitude > f.Radius + 1.1f; t += Dt) { f.Walk(at, 1f); yield return null; } for (float t = 0f; t < 3.2f; t += Dt) { f.Go(Vector3.zero); f.Face(at); yield return null; } }
        const float Air = 45f;
        /// <summary>Biters come over the roof, throwers stand on the high ledge: that is what walls are for.</summary>
        void Wave(int n)
        {
            switch (n % 8) { case 0: Foes("staplegator gate1", "staplegator gate2"); break; case 1: Foes("yesman gate3", "yesman perch2"); break; case 2: Foes("cableguy gate1", "yesman perch3"); break; case 3: Foes("staplegator gate3", "yesman perch1"); break; case 4: Flight(3, 1); break; case 5: Foes("yesman perch2", "staplegator gate1"); break; case 6: Foes("cableguy gate3", "staplegator gate2"); break; default: Foes("yesman gate1", "yesman perch3"); break; }
        }
        /// <summary>Is there something built between the machine and one of the players (or the place where they should stand)?</summary>
        bool Walled() { if (hail > 0 && PitPanels.Stopped - stopped > 4) return true; /* a wall that catches hail is a wall, wherever it stands */ var a = Mark("hail") + Vector3.up * Muzzle; var b = Mark("wall1") + Vector3.up * 1f; if (Physics.Linecast(a, b, 1 << 8, QueryTriggerInteraction.Ignore)) return true; foreach (var who in Run.Bodies) if (who.Standing && Physics.Linecast(a, who.Chest, 1 << 8, QueryTriggerInteraction.Ignore)) return true; return false; }

        // ---------------------------------------------------------------- 07: up

        IEnumerator TheChase()
        {
            yield return Come("07", "quiet", PitPowers.All, "LOOK DOWN"); Heat(0f); Supply("soda", "item1"); if (!Again) Say("h_f4_07_quiet"); float low = Run.Floor.Bottom(RoomNow), speed = Run.Level.Melee == 1 ? .42f : Run.Level.Name == "MEDIUM" ? .56f : Run.Level.Name == "HARD" ? .66f : .74f; yield return Again ? .8f : 2.2f; Tell("fog", 1, Mathf.RoundToInt(speed * 100f), new Vector3(0, low - 1f, 0)); Heat(-1f); Cue("chase", true); Say("r_f4_07_up"); Goal("{jet}: UP, OUT OF THE FOG"); Slam("UP!", "ANY WAY YOU LIKE", false); float top = Mark("goal").y, half = Mathf.Lerp(Mark("start1").y, top, .5f); bool halfway = false;
            var climb = new PitThread(); climb.Start(Reach("up1 up2 up3 up4 up5 up6 up7 up8 up9 up10 up11 up12 goal", b => b.Feet.y > top - .8f, "r_f4_07_up", 170f)); while (climb.Step(Dt)) { if (!halfway && Some(b => b.Feet.y > half)) { halfway = true; Say("r_f4_07_half"); Flight(2 + Run.Players, 1); } yield return null; }
            Tell("fog", 0); foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.down); Sting("clear"); Slam("OUT OF THE QUIET", "LOOK AT THAT SKY"); yield return Breath(1.5f); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 08: HOT AIR

        IEnumerator CloudNine()
        {
            yield return Come("08", "quiet", PitPowers.All, "{grip}: TAKE THE GUN"); Supply("ammo", "item1"); yield return Arm(Pull("p90", "fal", "vec", "m60"), "item1", Again ? null : "r_f4_08_gun", "{grip}: TAKE THE GUN", 20f); Cue("mini", true); Say("b_hotair_in"); var boss = Foe("hotair", "boss"); var him = boss == null ? null : (HotAir)boss.Brain; if (him != null) { him.Home = Middle("orbit", 8); him.HomeSet = true; } Slam("HOT AIR", "FULL OF HIMSELF", false); yield return 2f; Tale("r_f4_08_valves"); Goal("HIT HIS FOUR RED VALVES"); int seen = 0; float gift = 30f, t = 0f, since = 0f;
            while (boss != null && !boss.Dead)
            {
                t += Dt; since += Dt; int open = him.OpenValves; if (open != seen) { seen = open; since = 0f; if (open < 4) { Slam(open == 3 ? "ONE MORE VALVE" : (4 - open) + " VALVES LEFT", ""); Goal(open == 3 ? "HIT THE LAST RED VALVE" : "HIT " + (4 - open) + " MORE RED VALVES"); if (open == 1) Tale("b_hotair_leak"); if (open == 3) Say("r_f4_08_last"); Supply(open % 2 == 1 ? "soda" : "tape", open == 2 ? "item3" : "item2"); Supply("ammo", open == 2 ? "item4" : "item1"); } else { Goal("FINISH HIM"); Say("b_hotair_down"); } }
                if (t > gift) { gift = t + 28f; Supply("ammo", (int)t % 2 == 0 ? "item3" : "item4"); } if (since > (open == 4 ? 12f : 60f)) { since = open == 4 ? 0f : 25f; him.Ease(); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up); Sting("win"); Cue("quiet"); Slam("DEFLATED", "HE WILL NEED A NAP"); yield return Breath(2.4f, "soda", "item4"); Goal("GO ON");
        }
        /// <summary>Which of the marks stem1..n is closest to somebody who stands.</summary>
        string Nearest(string stem, int n) { string best = stem + 1; float least = 1e9f; for (int i = 1; i <= n; i++) if (HasMark(stem + i)) foreach (var b in Run.Bodies) if (b.Standing) { float d = (b.Feet - Mark(stem + i)).sqrMagnitude; if (d < least) { least = d; best = stem + i; } } return best; }
        Vector3 Middle(string stem, int n) { var sum = Vector3.zero; int k = 0; for (int i = 1; i <= n; i++) if (HasMark(stem + i)) { sum += Mark(stem + i); k++; } return k == 0 ? Mark("boss") : sum / k; }

        // ---------------------------------------------------------------- 09: the one quiet room

        IEnumerator ThePlug()
        {
            yield return Come("09", "plug", PitPowers.Climb | PitPowers.Jet | PitPowers.Glide, "{grip}: TAKE THE PLUG"); Heat(0f); Dim(.62f, 2f); carrier = -1; Stand("socket", "socket", Mark("socket"), MarkYaw("socket")); Stand("plug", "jackplug", Mark("plug"), MarkYaw("plug")); Tell("plug", 0, 0); Say("r_f4_09_plug"); Errand = Mark("plug"); Tell("course", 1, 0, Vector3.zero, "plug"); yield return Wait(() => carrier >= 0, "r_f4_09_grip", "plug", () => Handed(0)); Errand = null; Goal("CARRY IT TO THE TOP"); Tale("r_f4_09_up"); if (!Again) Say("h_l0_09_coming"); float floor = Mark("start1").y, top = Mark("mast6").y; float bright = .62f; Tell("course", 1, 0, Vector3.zero, "mast1 mast2 mast3 mast4 mast5 mast6 socket"); Errand = Mark("mast6"); bool there = false, said = false; plugged = false;
            for (float t = 0f; !plugged; t += Dt)
            {
                float best = floor; foreach (var b in Run.Bodies) if (b.Standing) best = Mathf.Max(best, b.Feet.y); float to = Mathf.Lerp(.62f, 1.1f, Mathf.InverseLerp(floor, top, best)); if (to > bright + .06f) { bright = to; Dim(bright, 2.5f); } if (!there && best > top - .6f) { there = true; Goal("PUSH THE PLUG IN"); Tale("r_f4_09_socket"); }
                if (carrier >= 0 && (carrier >= Run.Bodies.Count || !Run.Bodies[carrier].Here)) { for (int i = 0; i < Run.Bodies.Count; i++) if (Run.Bodies[i].Here) { Handed(i); break; } } if (!said && t > Help) { said = true; Tell("point", 1, 0, Mark("socket")); } if (t > Enough + 30f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && b.Feet.y < top - .6f) Tell("lift", b.Index, 180, Mark("mast6")); yield return 3f; Tell("plugged"); plugged = true; } yield return null;
            }
            Tell("course", 0); Tell("point", 0); Errand = null; Goal(""); Tell("plugged"); Act("socket", "lit"); Cue("off"); yield return 1f; Dim(1.25f, 5f); Play(1, "verse"); Slam("ON AIR", ""); Say("r_f4_09_sun"); Tell("sunrise", 1); yield return 5.5f; Play(3); yield return 4f; foreach (var b in Run.Bodies) if (b.Standing && b.Feet.y < top - .8f) Tell("lift", b.Index, 180, Mark("mast6")); Goal("GO ON");
        }
        int carrier = -1; bool plugged; void Handed(int who) { carrier = who; Tell("plug", 1, who); Sting("pickup"); }

        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from)
        {
            base.Asked(word, a, v, text, from); switch (word)
            {
                case "got": got = true; break;
                case "ring": if (a > 0) { through = Mathf.Max(through, a); Tell("ring", a, 0, v); } break;
                case "plug": if (carrier < 0 && from != null) Handed(from.Index); break;
                case "push": plugged = true; break;
                case "stage": onStage = true; break;
                case "did": if (from != null && a == (int)trying && !Learned(from)) { learned |= 1 << from.Index; Tell("did", from.Index); } break;
                case "dry": if (from != null) Box(from); break;
                case "lapped": Finish(from, v.x); break;
                case "poster": About(a); break;
            }
        }

        // ---------------------------------------------------------------- 10: the headliner, and the city

        IEnumerator TheHeadliner()
        {
            yield return Come("10", "off", PitPowers.All, ""); Dim(1f, 1f); Tell("fill", Run.Level.Melee < 3 ? 1 : 0); Supply("soda", "item2"); yield return Arm("gun:m60", "item1", Again ? null : "r_f4_10_gun", "{grip}: TAKE THE BIG GUN", 22f); Tell("fill"); Supply("ammo", "item2"); Cue("off"); var boss = Foe("headliner", "boss"); var him = boss == null ? null : (Headliner)boss.Brain; Tale("r_f4_10_stage"); Slam("THE HEADLINER", "HE NEVER LEFT THE STAGE", false); yield return Again ? 1.5f : 3.6f;
            // Who falls in act two goes on in act two.
            bool one = false; if (Again && act > 1 && boss != null) { him.Skip(act, fuses); } else { act = 1; fuses = 0; } int shown = 0, left = 5, smashed = -1; int fresh = 4; float t = 0f, gift = 18f, since = 0f, dry = 0f, least = boss == null ? 0f : boss.Hp; onStage = false;
            while (boss != null && !boss.Dead)
            {
                t += Dt; act = Mathf.Max(act, him.Act_); fuses = him.Blown;
                if (him.Act_ != shown) { shown = him.Act_; Debug.Log("ONAIR act " + shown + " at " + t.ToString("0") + " s, clock " + Run.Clock.ToString("0") + " hp " + boss.Hp.ToString("0") + "/" + boss.Most.ToString("0")); if (shown == 1) { Play(3, "verse"); Say("r_l0_10_eyes"); Goal("SHOOT HIS GLOWING EYES"); Slam("SHOOT HIS EYES", "THE TWO BIG LAMPS", false); } if (shown == 2) { Play(7); Slam("FOUR FUSES", "SHOULDERS AND BACK"); Say("r_f4_10_fuses"); left = 5; Supply("soda", "item3"); Supply("ammo", "item1"); Flight(2 + Run.Players, 1); } if (shown == 3) { Play(15, "chorus"); Slam("HE IS DOWN", "GET ON HIS STAGE"); Say("r_f4_10_kneel"); Goal("GET ON HIS STAGE"); Supply("soda", "item2"); Supply("ammo", "item4"); if (Run.Level.Melee > 1) Flight(2 + Run.Players, 2); } }
                if (shown == 1 && him.Out != 0 && !one) { one = true; Goal("SHOOT THE OTHER EYE"); Say("r_l0_10_one"); Supply("ammo", Nearest("item", 4)); }
                if (shown == 2 && him.Left != left) { left = him.Left; if (left > 0) Goal(left == 1 ? "SHOOT THE LAST RED FUSE" : "SHOOT " + left + " RED FUSES"); if (left == 2) { Supply("tape", "item4"); Say("r_f4_10_round"); } } if (shown == 3 && him.Smashed != smashed) { smashed = him.Smashed; Goal(onStage || smashed > 0 ? "SMASH THE RED FADER" : "GET ON HIS STAGE"); } if (shown == 3 && onStage && smashed == 0) { smashed = -2; Goal("SMASH THE RED FADER"); }
                if (t > gift) { gift = t + 26f; Supply("soda", shown % 2 == 0 ? "item2" : "item3"); Supply("ammo", shown % 2 == 0 ? "item4" : "item1"); } if (shown == 1) { if (boss.Hp < least - 1f) { least = boss.Hp; dry = 0f; } else if ((dry += Dt) > 25f) { dry = 8f; Supply("ammo", Nearest("item", 4)); him.Ease(); } } /* no bullets left: a box where one stands */ int tally = shown == 3 ? 100 + him.Smashed : him.Left; since = shown > 1 && tally == fresh ? since + Dt : 0f; fresh = tally; if (since > 24f) { since = 0f; him.Ease(); } /* nobody has to know how: every 24 seconds without a fuse or a notch one goes by itself */ yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up); Goal(""); Run.Tokens.Clear(); yield return Encore();
        }
        int act = 1, fuses; bool onStage;

    }
}
#endif
