#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor6(Dictionary<string, Func<PitScript>> table) { table["space-bar"] = () => new Floors.SpaceBar(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 6, SPACE BAR: in orbit. In space nobody can hear you, because somebody took THE ECHO: SUPER NOVA, the biggest star there is, loves to hear herself twice. Up on a rocket of loudspeakers, through a bar, past the regulars, to the diva; she swells, she shrinks, she takes it badly.
    /// One new thing per room: levers and lift off, floating, gusts, a bar fight, the gravity lever, rings, balls of water, the turret, dogs that fetch, the star, the red giant, the dwarf and the moons one can play.
    /// This file tells the story (host); SpaceBarShow.cs does what every machine sees and feels by itself; SpaceBarRide.cs is the turret and the drums made of moons; SpaceBarCoach.cs knows the hands and the test players.
    /// </summary>
    internal sealed partial class SpaceBar : PitScript
    {
        internal override string Slug { get { return "space-bar"; } } internal override string Song { get { return "take-it-back"; } } internal override string Title { get { return "SPACE BAR"; } } internal override int Number { get { return 7; } } internal override float ParMinutes { get { return 15f; } } internal override string Club { get { return "pan"; } }
        internal override string[] Cast { get { PitBrains.Has("ufo"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "ufo", "cosmonaught", "moonwalker", "cometbro", "masshysteria", "rover", "ringmaster", "supernova", "redgiant", "whitedwarf" }; } }
        internal override string[] Things { get { return new[] { "lever_big", "rocket", "turret", "rail", "drink", "drinkball", "oil", "flare", "moon", "waterball", "ringshot", "bubblering", "rock_a", "rock_b", "rock_c", "orb", "drumoon_a", "drumoon_b", "drumoon_c", "raygun_echo", "record", "records", "lamp_red", "sneaker", "bass", "hicball", "scoop", "mirrorball", "loudspeaker", "songflower", "gramophone", "bumper", "dartboard" }; } }
        /// <summary>Hands hold on everywhere on this floor, with gravity to walls and everything yellow, without it to whatever is in reach (PitFloat). Only the turret wants both of them for itself.</summary>
        protected override string NoClimb(string room) { return room == "08" ? "the turret needs both hands, and the rocks fly at the roof" : null; }
        protected override Beat[] Write()
        {
            return new[] { B("01", "launch party", LaunchParty), B("02", "air lock", AirLock), B("03", "the hull", TheHull), B("04", "space bar", TheBar), B("05", "ups and downs", UpsAndDowns), B("06", "ring toss", RingToss), B("07", "the green room", GreenRoom), B("08", "rock tour", RockTour), B("09", "dressing room", DressingRoom), B("10", "super nova", TheStar), B("11", "white dwarf", TheDwarf), B("01", "falling star", GoingHome) };
        }

        // ---------------------------------------------------------------- what every room needs

        /// <summary>Nothing may stop anybody: after a minute without progress a line and arrows help, after two and a half the crew does it for you.</summary>
        const float Help = 60f, Enough = 150f;
        const PitPowers Air = PitPowers.Swim | PitPowers.Float; /* technically water one cannot see */
        int last = -1, tries; bool Again { get { return tries > 0; } } bool Easy { get { return Run.Level.Melee == 1; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Clean(); }
        /// <summary>No gravity, and everybody can float; or both back.</summary>
        void Zero(bool on) { Weightless(on); Give(on ? Air : PitPowers.None); }
        IEnumerator Come(string room, string cue, bool space, string goal, bool carried = false)
        {
            if (At != last) { tries = 0; foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); } last = At; int to = Index(room); if (carried && !Inside(to)) Tell("move", to, 1);
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } yield return null; } }
            yield return Enter(room); int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Zero(space); Errand = null; Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind at a time in this room. Without gravity it hangs where a hand finds it.</summary>
        void Supply(string what, string mark, bool more = false) { if (!more) foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 45f && Run.Floor.RoomAt(i.At) == RoomNow && i.Had.Count == 0) return; if (!HasMark(mark)) return; Run.Items.Put(what, Mark(mark) + (!Run.Water.Space ? Vector3.zero : Vector3.up * (Mark(mark).y < -2f ? 3.6f : .9f) /* in the theater the marks lie down in the bowl: hang them where one floats */), MarkYaw(mark), false); }
        void Hang(string what, Vector3 at) { Run.Items.Put(what, at, 0f, false); }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Who still fights (a lever or a ball of water does not).</summary>
        int Left { get { return Run.Alive; } }
        void Finish(bool things = true) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && (things || !f.Brain.Thing)) Run.Kill(f, -1, Vector3.up); }
        /// <summary>Everybody gets there. Who has not made it long after the first one is taken along by the crew.</summary>
        IEnumerator Reach(Vector3 goal, float yaw, Func<PitBody, bool> there, string help, float most = Enough)
        {
            Errand = goal; float t = 0f, some = 0f; bool said = false; while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 25f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Tell("lift", b.Index, Mathf.RoundToInt(yaw), goal); yield return .3f; break; } yield return null; } Errand = null; Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, Vector3? mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Mathf.Min(Help, most * .5f)) { said = true; if (help != null) Say(help); if (mark.HasValue) Tell("point", 1, 0, mark.Value); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f)
        {
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Left > left && t < most) { t += Dt; if (Left != had) { had = Left; still = 0f; } else still += Dt; if (!said && still > Help) { said = true; if (Run.Quiet) Lost_(); foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) { Tell("point", 1, 0, f.Middle); break; } } if (still > Enough) { Finish(false); break; } yield return null; } if (said) Tell("point", 0);
        }
        void Lost_() { foreach (var f in Run.Foes) if (!f.Dead) Debug.Log("DEEP left " + Here + " " + f.Kind + " hp " + f.Hp.ToString("0") + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + " clip " + f.Rig.Action + " | " + (Run.Bodies[0] as PitPuppet)?.Pilot.Doing + " at " + (Run.Bodies[0].Feet - PitStage.Home).ToString("0.0")); }
        /// <summary>Something both hands have to do: 1 pulls (THE ECHO), 4 throws a lever. Goes on when it is done (after a while the crew helps).</summary>
        IEnumerator ByHands(int kind, string prop, Vector3 at, float yaw, string goal, string help, float most = 90f) { share = 0f; Goal(goal); Tell("grab", kind, Mathf.RoundToInt(yaw), at, prop); Errand = at; yield return Wait(() => share >= 1f, help, at, null, most); Tell("grab", 0); Errand = null; }
        float share;
        /// <summary>Hoops one floats through, at any marks.</summary>
        IEnumerator Hoops(string marks, float most, string then = null)
        {
            int n = marks.Split(' ').Length; Tell("rings", n, 0, Vector3.zero, marks); bool said = false; for (float t = 0f; through < n && t < most; t += Dt) { if (then != null && through > 0) { Goal(then); then = null; } for (int i = 1; i <= n; i++) if ((ringsHad & 1 << i) == 0) { Errand = Mark(ringMarks[i - 1]); break; } if (!said && t > most * .5f) { said = true; Say("r_f4_arrows"); if (Errand.HasValue) Tell("point", 1, 0, Errand.Value); } yield return null; } Tell("rings", 0); Tell("point", 0); Errand = null;
        }
        /// <summary>One thing the hands learn: everybody does it once (or the first one did and the others had their time).</summary>
        IEnumerator Lesson(int what, string mark, string line, string goal, float most = 45f)
        {
            did = 0; Tale(line); Goal(goal); var at = Mark(mark); Tell("lesson", what, 0, at); Errand = at; float some = 0f; bool said = false; for (float t = 0f; t < most; t += Dt) { if (All(b => (did & 1 << b.Index) != 0)) break; if (did != 0 && (some += Dt) > 10f) break; if (!said && t > most * .5f) { said = true; Tell("point", 1, 0, at); Say(line); } yield return null; } Tell("lesson", 0); Tell("point", 0); Errand = null;
        }
        int did;
        /// <summary>A dark (or white) second that leads over.</summary>
        IEnumerator Bridge(bool white, string line = null) { Goal(""); if (line != null) Say(line); Tell("veil", 100, white ? 1 : 0, new Vector3(.8f, 0f, 0f)); yield return 1f; }
        void Clear_(float seconds = 1.2f, bool white = false) { Tell("veil", 0, white ? 1 : 0, new Vector3(seconds, 0f, 0f)); }

        // ---------------------------------------------------------------- 01: three levers, and up

        IEnumerator LaunchParty()
        {
            Tell("room", Index("01")); Zero(false); Cue("quiet"); Heat(0f); Stand("rocket", "rocket", Mark("rocket"), MarkYaw("rocket")); yield return .4f; Tale("r_f6_01_hello"); Goal("GET INTO THE VAN"); Errand = Mark("yard"); yield return Again ? .3f : 3.4f; Tale("r_f6_01_rocket"); yield return Again ? .3f : 3f; Errand = Mark("exit"); var door = Mark("exit"); yield return Until(() => Some(b => PitNav.Flat(b.Feet - door).magnitude < 2.6f), 14f); Errand = null; yield return Bridge(false); Away("rocket"); foreach (var b in Run.Bodies) Tell("lift", b.Index, 270, Mark("seat" + (b.Index % 4 + 1))); for (int i = 1; i <= 3; i++) Stand("lever" + i, "lever_big", Mark("lever" + i), MarkYaw("lever" + i)); Clear_(); Slippery("in the seat: hands are for the levers"); yield return .8f;
            Tale("r_f6_01_levers"); for (int i = 1; i <= 3; i++) { yield return ByHands(4, "lever" + i, Mark("lever" + i), MarkYaw("lever" + i), i == 1 ? "{grip} THE LEVER, PULL DOWN" : i == 2 ? "THE NEXT LEVER" : "THE LAST LEVER", i == 1 ? "r_f6_01_levers" : null, 40f); Act("lever" + i, "down"); Noise("lever_on", Mark("lever" + i)); if (i < 3) Slam(i == 1 ? "FUEL" : "SPARK", ""); }
            // The third lever starts the drummer: ten strokes, nine, eight ... one, two seconds each, a breath of nothing, and at 20.0 s the rocket burns. Clouds at 28, black at 36, the engine stops at 44.25.
            Cue("launch", true); Goal("LOOK OUT OF THE WINDOW"); Tell("look", 60, 0, Mark("window")); string[] count = { "TEN", "NINE", "EIGHT", "SEVEN", "SIX", "FIVE", "FOUR", "THREE", "TWO", "ONE" }; for (int i = 0; i < 10; i++) { Slam(count[i], ""); if (i == 0) Tale("r_f6_01_burn"); if (i > 3) Tell("rumble", i); int stroke = 4 * (i + 1); yield return Until(() => Run.Score != null && Run.Score.BeatSeconds < .51f && Run.Score.Now == "launch" && Run.Score.Beat >= stroke, i == 0 ? 3f : 2.05f); }
            Tell("launch"); Slam("LIFT OFF", "", false); yield return 5f; Say("r_f6_01_city"); yield return 11f; Slam("THE SKY IS CLOSED", "THIS IS THE LEVEL ABOVE"); yield return 8.3f; Tell("rumble", 0); Slippery(null); Cue("quiet"); yield return Again ? .5f : 2.2f;
        }

        // ---------------------------------------------------------------- 02: the first float

        IEnumerator AirLock()
        {
            yield return Come("02", "quiet", false, "THROUGH THE HATCH"); Heat(0f); string[] things = { "sneaker", "drink", "bass", "hicball", "scoop", "mirrorball", "drink", "loudspeaker" }; for (int i = 1; i <= 8; i++) Tell("drift", i, 0, Mark("float" + i), things[i - 1]); yield return 1f; Tale("r_f6_02_off"); yield return Again ? .3f : 2.4f; Noise("lever_off", Mark("float3")); Zero(true); Tell("rise"); Slam("GRAVITY IS OFF", "YOU FLOAT WHERE YOU LOOK"); yield return 2.2f;
            Tale("r_f6_02_stick"); Goal("PUSH {stick}"); yield return Hoops("float2 float3 float5", 60f, "THROUGH THE HOOPS"); Sting("sting"); yield return .5f; yield return Lesson(1, "rail4", "r_f6_02_rail", "{grip} THE YELLOW RAIL"); yield return Lesson(2, "rail4", "r_f6_02_fling", "PULL, THEN LET GO"); Slam("LIKE A PRO", "{jump}: A LITTLE PUFF UP"); Sting("sting");
            string gun = Pull("mp5", "ump", "mp9"); var at = Mark("gun"); Hang(gun, at); Errand = at; Tale("r_f6_02_gun"); Goal("{grip}: TAKE THE GUN"); yield return Until(() => Everybody(gun), 25f); Errand = null; Supply("ammo", "item3"); yield return .6f; Goal("OUT OF THE HATCH");
        }

        // ---------------------------------------------------------------- 03: outside

        IEnumerator TheHull()
        {
            yield return Come("03", "hull", true, "FOLLOW THE YELLOW RAILS"); Heat(0f); Tell("look", 25, 0, Mark("comet5") + Vector3.down * 14f); Slam("NICE VIEW", "TRY NOT TO LET GO"); Tale("r_f6_03_view"); yield return Again ? .4f : 2.5f; Goal("FOLLOW THE YELLOW RAILS");
            var gusts = new PitThread(); gusts.Start(Gusts()); IEnumerator Leg(string mark, float z) { return Reach(Mark(mark) + Vector3.left * 1.2f, 0f, b => b.Chest.z > z, "r_f4_arrows"); }
            yield return With(gusts, Leg("rail5", 37f)); Tale("r_f6_03_comet"); Supply("ammo", "item2"); Heat(-1f); Cue("fight1", true); Slam("COMET ME BRO", "THREE DASHES, THEN HE PUFFS", false); Goal("HIT THEM WHEN THEY PUFF"); Foe("cometbro", "comet3"); yield return 1.8f; Foe("cometbro", "comet4"); if (Run.Players > 1) Foe("cometbro", "comet8"); yield return With(gusts, Clear()); Supply("soda", "item2"); yield return 1f;
            Cue("hull"); Heat(0f); Goal("ON ALONG THE RAILS"); yield return With(gusts, Leg("rail9", 57f)); Heat(-1f); Cue("fight1", true); Goal("CLEAR THE HULL"); Foe("cometbro", "comet5"); yield return 1.4f; Foe("cometbro", "comet6"); yield return 1.4f; Foe("ufo", "foe7"); if (Run.Players > 1) Foe("cometbro", "comet4"); yield return With(gusts, Clear(1)); Supply("soda", "item3"); Supply("ammo", "item3"); yield return With(gusts, Clear()); Supply("tape", "item4"); yield return 1f; Slam("THE WHOLE TEAM", "THEY HIGH FIVE EACH OTHER", false); Foe("cometbro", "comet7"); yield return 1f; Foe("cometbro", "comet8"); yield return 1f; Foe("cometbro", "comet6"); yield return 3f; Foe("ufo", "foe8"); yield return 3f; Foe("ufo", "foe7"); if (Run.Players > 1) Foe("cometbro", "comet5"); yield return With(gusts, Clear()); Tell("gust", 0); yield return Breath(1.4f, "soda", "item4"); Say("n_f6_03_guest"); Goal("IN THROUGH THE HATCH"); Tell("point", 1, 0, Mark("hatch"));
        }
        /// <summary>One thing goes on while something else is waited for.</summary>
        IEnumerator With(PitThread beside, IEnumerator main) { var t = new PitThread(); t.Start(main); while (t.Alive) { t.Step(Dt); if (beside.Alive) beside.Step(Dt); if (t.Alive) yield return null; } }
        /// <summary>The sun blows: streaks first, then for three and a half seconds. The first one waits until somebody is out there; later ones come with the music.</summary>
        IEnumerator Gusts()
        {
            yield return 6f; bool told = false; while (true)
            {
                if (Run.Score != null && Run.Score.Now == "hull") { for (float t = 0f; t < 14f; t += Dt) { double beat = Run.Score.Beat % 32.0; if (beat > 9.4 && beat < 10.4) break; yield return null; } } if (!told) { told = true; Tale("r_f6_03_gust"); Slam("SOLAR WIND", "GRIP ANYTHING", false); } Tell("gust", 1); yield return 1.4f; Noise("comet_dash", Mark("gust"), .8f); yield return 17f;
            }
        }

        // ---------------------------------------------------------------- 04: the bar fight

        IEnumerator TheBar()
        {
            yield return Come("04", "bar", false, "{grip} A GLASS, THROW IT"); Heat(0f); Slam("SPACE BAR", "GRAVITY INCLUDED"); Tale("r_f6_04_bar"); var glass = Mark("stool3") + Vector3.right * 1.6f; Run.Items.Put("drink", glass, 90f, true); Run.Items.Put("pan", Mark("foe1"), 200f, true); Errand = glass; yield return Until(() => Everybody("drink") || Everybody("pan"), 22f); Errand = null; Supply("ammo", "item1"); Heat(-1f); Cue("bar", true); Say("n_f6_04_regulars"); Slam("COSMO-NAUGHTS", "THEY PAY IN DRINKS", false); Goal("HIT THEM WHEN THEY LAUGH"); Tale("r_f6_04_laugh");
            Foe("cosmonaught", "bar2"); yield return 1.2f; Foe("cosmonaught", "bar4"); yield return 4f; Foe("cosmonaught", "foe5"); if (Run.Players > 1) Foe("cosmonaught", "foe6"); yield return Clear(); Supply("soda", "item3"); yield return .8f; Slam("SECOND ROUND", "ON THE HOUSE", false); Goal("CLEAR THE BAR"); Foe("cosmonaught", "bar1"); yield return .8f; Foe("cosmonaught", "bar5"); yield return .8f; Foe("ufo", "high1"); yield return 3f; Foe("cosmonaught", "foe6"); if (Run.Players > 1) Foe("cosmonaught", "foe7"); yield return Clear(1); Supply("ammo", "item3"); yield return Clear(); Supply("soda", "item1"); yield return .8f;
            Slam("LAST ORDERS", "THEN EVERYBODY OUT", false); Goal("THROW THEM ALL OUT"); Foe("cosmonaught", "bar3"); Foe("cosmonaught", "foe7"); yield return 1.4f; Foe("cosmonaught", "foe5"); yield return 1f; Foe("ufo", "high3"); if (Run.Players > 1) Foe("cosmonaught", "bar2"); yield return Clear(2); Supply("soda", "item2"); Foe("cosmonaught", "bar1"); yield return 1f; Foe("cosmonaught", "bar4"); Foe("ufo", "high2"); yield return Clear(1); Supply("tape", "item4"); yield return Clear(); yield return Breath(1.6f, "soda", "item4"); Goal("OUT THROUGH THE ROUND DOOR");
        }

        // ---------------------------------------------------------------- 05: the lever as a weapon

        /// <summary>Three levers that move together: in the middle of the floor, by the far wall, and one head down on the ceiling. Up: whoever fights is swept off his feet and hangs there helpless. Down: they drop, and the more of them at once, the harder.</summary>
        IEnumerator UpsAndDowns()
        {
            yield return Come("05", "updown", false, "{grip} A LEVER: UP THEY GO"); Heat(0f); pulls = most = 0; StarBrain.By = -1; StarBrain.Slammed = StarBrain.Many = 0; StarBrain.Levers = true; foreach (string at in new[] { "lever", "lever2", "lever3" }) if (HasMark(at)) Foe("lever_big", at, 0, 1f, null, false); GravityLever.Pulled = Pulled;
            Supply("ammo", "item1"); Slam("UPS AND DOWNS", "{grip} A YELLOW LEVER, OR SHOOT IT", false); Tale("r_f6_05_lever"); Cue("updown", true); Errand = Mark("lever"); yield return .8f; Foe("moonwalker", "moon6"); yield return .5f; Foe("moonwalker", "moon5"); if (Run.Players > 1) Foe("moonwalker", "moon4");
            // The first pull: they go up. The second: they come down. Whoever has seen that once knows the whole room.
            yield return Wait(() => pulls > 0 || Left == 0, "r_f6_05_lever", Mark("lever") + Vector3.up * 1.3f, () => Pulled(-1), 40f); Errand = null; if (Left > 0 && Run.Water.Space) { Slam("THERE THEY HANG", "NOW THE SAME LEVER AGAIN"); Tale("r_f6_05_drop"); }
            before = Run.Clock; var words = new PitThread(); words.Start(LeverWords()); int was = StarBrain.Slammed; bool told = false; while (Left > 0) { if (!told && StarBrain.Slammed > was) { told = true; Slam("GRAVITY HURTS", "HIT THEM WHILE THEY SEE STARS"); } yield return With(words, Clear(0, .5f)); } Supply("soda", "item3"); Supply("ammo", "item2"); yield return With(words, Pause(.8f));
            Slam("ORDER UP", "CATCH TWO, THEY FALL HARDER", false); Foe("ufo", "up1"); Foe("moonwalker", "moon5"); yield return With(words, Pause(.7f)); Foe("ufo", "up2"); Foe("moonwalker", "moon2"); yield return With(words, Pause(6f)); Foe("ufo", "up5"); Foe("moonwalker", "moon6"); if (Run.Players > 1) Foe("ufo", "up6"); yield return With(words, Clear(1)); Supply("ammo", "item4"); yield return With(words, Clear()); Supply("soda", "item4"); Supply("ammo", "item1", true); yield return With(words, Pause(.8f));
            Slam("FULL HOUSE", "ONE PULL FOR ALL OF THEM", false); Foe("moonwalker", "moon1"); Foe("moonwalker", "moon6"); yield return With(words, Pause(.8f)); Foe("ufo", "up3"); yield return With(words, Pause(.8f)); Foe("moonwalker", "moon3"); if (Run.Players > 1) Foe("moonwalker", "moon2"); if (Run.Level.Tell > 1f) Supply("soda", "item3"); yield return With(words, Clear(1, 9f)); Supply("ammo", "item2"); Slam("STANDING ROOM ONLY", "THE LAST ROUND OF THEM", false); Foe("ufo", "up4"); Foe("moonwalker", "moon4"); yield return With(words, Pause(.8f)); Foe("ufo", "up2"); Foe("moonwalker", "moon5"); if (Run.Players > 1) Foe("ufo", "up1"); yield return With(words, Clear());
            if (!Run.Water.Space) { int n = pulls; Goal("{grip} A LEVER, FLOAT OUT"); Errand = Nearest(); yield return Wait(() => pulls > n, null, Mark("lever") + Vector3.up * 1.3f, () => Pulled(-1), 40f); Errand = null; } GravityLever.Pulled = null; StarBrain.Levers = false; if (!Run.Water.Space) Zero(true); Heat(1f); if (most > 2) Slam("BAR RECORD", most + " WITH ONE PULL"); yield return Breath(1.2f, "tape", "item1"); Goal("UP TO THE ROUND HATCH"); Tell("point", 1, 0, Mark("hatch"));
        }
        int pulls, most; float before;
        IEnumerator Pause(float seconds) { yield return seconds; }
        Vector3 Nearest() { var at = Mark("lever"); foreach (var b in Run.Bodies) if (b.Standing && HasMark("lever2") && Vector3.Distance(b.Feet, Mark("lever2")) < Vector3.Distance(b.Feet, at)) at = Mark("lever2"); return at; }
        /// <summary>The goal says what the lever would do right now. It changes only when that has changed.</summary>
        IEnumerator LeverWords()
        {
            string said = null; float low = 0f, awake = 0f; while (true)
            {
                // Nobody has to win this in the air: when they are awake again and nobody comes to the lever, it slips back by itself, with a warning.
                bool any = false; if (Run.Water.Space) foreach (var f in Run.Foes) any |= !f.Dead && f.Brain is StarBrain s && !s.Hanging; awake = any ? awake + (Run.Clock - before) : 0f; before = Run.Clock; if (awake > 5f / Mathf.Max(.6f, Run.Level.Tell)) { awake = 0f; Slam("THE LEVER SLIPS", "DOWN THEY COME"); for (int i = 0; i < 4 && Run.Water.Space; i++) { Noise("wheel_turn", Nearest()); yield return .5f; } if (Run.Water.Space && Left > 0) GravityLever.Slip(); before = Run.Clock; }
                int up = 0, dizzy = 0; foreach (var f in Run.Foes) { var s = f.Dead ? null : f.Brain as StarBrain; if (s == null) continue; if (s.High > 1.8f) up++; else if (f.Is(PitMood.Stunned)) dizzy++; } low = Run.Water.Space && up == 0 ? low + .3f : 0f; string g = Left == 0 ? said : !Run.Water.Space ? dizzy > 0 && dizzy * 2 >= Left ? "HIT THEM, THEY SEE STARS" : "{grip} A LEVER: UP THEY GO" : up > 0 ? "{grip} A LEVER: DOWN THEY GO" : low > 1f ? "FLOAT UP, THEY FOLLOW YOU" : said; if (g != said && g != null) { said = g; Goal(g); yield return 1.2f; } yield return .3f;
            }
        }
        /// <summary>Host: somebody threw one of the levers.</summary>
        void Pulled(int by)
        {
            pulls++; StarBrain.By = by; bool up = !Run.Water.Space; int n = 0; if (!up) foreach (var f in Run.Foes) { var s = f.Dead ? null : f.Brain as StarBrain; if (s != null && s.High > .9f) n++; } if (by < 0 && pulls > 1) n = Mathf.Min(n, 1); /* nobody did that */ StarBrain.Many = n; most = Mathf.Max(most, n); Zero(up); Heat(up ? 1f : 0f); Noise(up ? "lever_off" : "lever_on", Nearest()); if (up) Tell("whoosh"); else Tell("thud", n);
            if (n > 1) Slam(n == Left && n > 2 ? "EVERYBODY DOWN" : n == 2 ? "TWO AT ONCE" : n == 3 ? "THREE AT ONCE" : n + " AT ONCE", n == 2 ? "THEY FALL HARDER" : "THEY FALL TWICE AS HARD");
        }

        // ---------------------------------------------------------------- 06: RINGMASTER

        IEnumerator RingToss()
        {
            yield return Come("06", "mini", true, ""); Supply("ammo", "item3"); Supply("tape", "item4"); if (Again) Supply("ammo", "item1", true); Say("n_f6_06_show"); var boss = Foe("ringmaster", "boss", 0, Again ? 1.05f : 1.6f); /* the second try is a little kinder */ var him = boss == null ? null : boss.Brain as RingMaster; Slam("RINGMASTER", "THREE RINGS, NO SAFETY NET", false); yield return Again ? .6f : 2.4f; Tale("r_f6_06_rings"); Goal("FLOAT THROUGH HIS RINGS"); int step = 0; float t = 0f, gift = 26f; bool naked = false;
            while (boss != null && !boss.Dead)
            {
                t += Dt; if (him.Naked != naked) { naked = him.Naked; Goal(naked ? "NO RINGS: SHOOT HIM NOW" : "FLOAT THROUGH HIS RINGS"); } float s = boss.Share; if (step == 0 && s < .62f) { step = 1; Slam("HE LOST A BUTTON", "THE SHOW GOES ON"); Foe("ufo", "orbit3"); Foe("ufo", "orbit8"); Supply("soda", "item1"); } else if (step == 1 && s < .3f) { step = 2; if (!Again) Foe("cometbro", "orbit5"); if (Run.Players > 1) Foe("cometbro", "orbit9"); Supply("soda", "item2"); }
                if (t > gift) { gift = t + 24f; Supply("ammo", "item" + ((int)t % 4 + 1)); Supply("soda", "item4"); } if (t > 150f && (int)(t / 12f) != (int)((t - Dt) / 12f)) boss.Wound(boss.Most * .08f, boss.Middle, Vector3.zero, PitPain.Bash, -1, 0f); /* nobody has to know how */ yield return null;
            }
            Finish(); Sting("win"); Cue("quiet"); Heat(0f); Slam("SOLD OUT", "THE CIRCUS LEAVES TOWN"); yield return 1.8f; Goal("{grip}: TAKE THE ECHO GUN"); var at = Mark("echo"); Run.Items.Put("raygun_echo", at, MarkYaw("echo"), true); Errand = at + Vector3.up * 1.1f; Tale("r_f6_06_gun"); Tell("point", 1, 0, at + Vector3.up); yield return Until(() => Everybody("raygun_echo"), 40f); Tell("point", 0); Errand = null; Slam("ECHO GUN", "EVERY HIT HITS TWICE MORE"); yield return Breath(1.6f, "soda", "item3"); Goal("INTO THE GREEN ROOM");
        }

        // ---------------------------------------------------------------- 07: a room full of toys, somebody asleep in it, and balls of water

        /// <summary>First one plays: lilies, a gramophone, a dart board, bumpers, a mirror ball, drinks that float (Floor6Toys.cs). Every toy makes a noise, and in the middle a choir is asleep. When it wakes, half of the toys turn out to be weapons.</summary>
        IEnumerator GreenRoom()
        {
            yield return Come("07", "green", true, "TOUCH THINGS, QUIETLY"); Heat(0f); noises = score = 0; paid = helped = -99f; tune = 0; Tell("fight", 0); Toy.Played = Rang; for (int i = 1; i <= 8; i++) if (i != 3) Foe("waterball", "ball" + i, 0, 1f, null, false);
            for (int i = 1; i <= 6; i++) Foe("songflower", "plant" + i, i - 1, 1f, null, false); Foe("gramophone", "gramophone", 0, 1f, null, false); Foe("dartboard", "darts", 0, 1f, null, false); Foe("mirrorball", "mirrorball", 0, 1f, null, false); for (int i = 1; HasMark("bumper" + i); i++) Foe("bumper", "bumper" + i, i, 1f, null, false); Glasses(4); Supply("ammo", "item1"); Supply("ammo", "item2");
            // Asleep: it does nothing and nothing chases it, until somebody is too loud, too near or too long here.
            var choir = Foe("masshysteria", "mass1", 0, 1f, null, false); if (choir != null) Tell("sleeps", choir.Id, 1); yield return .6f; Tale("r_f6_07_toys"); Slam("THE GREEN ROOM", "TOUCH, HIT OR SHOOT ANYTHING"); float t = 0f, close = 0f; int said = 0; bool test = Run.Quiet || Fake(First_); var tour = new PitThread(); if (test) tour.Start(Tour());
            while (choir != null && !choir.Dead && choir.Hp >= choir.Most && noises < Loud && close < 1f && t < (Again ? 14f : 55f)) { t += Dt; if (tour.Alive) tour.Step(Dt); else if (test) break; close = Some(b => Vector3.Distance(b.Chest, choir.Pos) < 2.1f) ? close + Dt : 0f; if (said == 0 && noises >= 3) { said = 1; Slam("SHHH", "SOMEBODY SLEEPS IN HERE"); } else if (said == 1 && noises >= 8) { said = 2; Slam("IT TURNED OVER", "NOT ONE MORE SOUND"); } yield return null; }
            Errand = null; if (choir != null) Tell("sleeps", choir.Id, 0); Tell("fight", 1); Slam("MASS HYSTERIA", noises >= Loud ? "YOU WOKE THE CHOIR" : "THE CHOIR IS AWAKE", false); Tale("r_f6_07_mass"); Cue("green", true); Goal("LET IT SWALLOW THE WATER"); Heat(1f); yield return 3f; Foe("ufo", "foe4"); yield return 5f; Foe("ufo", "foe7"); if (Run.Players > 1) Foe("ufo", "foe5"); yield return Clear(); Supply("soda", "item3"); Supply("ammo", "item1"); Glasses(3); yield return 1f; Balls(6);
            Cue("fight2", true); Heat(-1f); Goal("TOYS HELP: HIT A FLOWER"); Slam("ENCORE", "TWO CHOIRS", false); Foe("masshysteria", "mass2"); yield return 2.5f; Foe("masshysteria", "mass3"); Tale("r_f6_07_help"); yield return 3f; Foe("ufo", "foe5"); yield return 3f; Foe("ufo", "foe4"); if (Run.Players > 1) Foe("ufo", "foe7"); yield return Clear(1); Supply("ammo", "item2"); Balls(5); yield return Clear(); Supply("tape", "item3"); Supply("ammo", "item4"); Glasses(3); yield return 1f; Balls(6);
            Goal("SCRATCH THE GRAMOPHONE"); Slam("FULL CHOIR", "THE FLOWERS SING ALONG", false); Foe("masshysteria", "mass1"); yield return 2f; Foe("ufo", "foe4"); yield return 2f; Foe("masshysteria", "mass3"); yield return 5f; Foe("ufo", "foe7"); Foe("masshysteria", "mass2"); if (Run.Players > 1) Foe("masshysteria", "mass1"); yield return Clear(1); Balls(4); Supply("soda", "item2"); Supply("ammo", "item1"); yield return Clear(); Tell("fight", 0); Cue("green"); Heat(0f); Glasses(4); yield return Breath(1.4f, "soda", "item4"); Slam("THE ROOM IS YOURS", "PLAY ON, OR FIND THE HATCH"); Goal("TO THE CLOSED HATCH"); var gate = Mark("exit"); yield return Reach(gate, 0f, b => Vector3.Distance(b.Chest, gate + Vector3.up * .6f) < 3.2f, null, 90f); Toy.Played = null; yield return Bridge(false);
        }
        /// <summary>Test players look at everything once, as a person would.</summary>
        IEnumerator Tour() { foreach (string at in new[] { "glass1", "bumper2", "plant2", "mirrorball", "darts", "gramophone" }) { var to = Mark(at); if (at == "darts") to += Vector3.right * .4f; else if (at == "gramophone" || at == "plant2") to += Vector3.up * 1.6f; int had = noises; Errand = to; for (float t = 0f; t < 5f && (noises == had || t < .8f); t += Dt) yield return null; } Errand = null; }
        const int Loud = 12; int noises, score, tune; float paid, helped, lastNoise; static readonly string[] records = { "bar|SIDE B: LAST ORDERS", "mini|SIDE C: SHOW TUNES", "updown|SIDE D: THE ELEVATOR", "fight2|SIDE E: LOUD", "green|SIDE A: PLANTS" };
        /// <summary>Drinks that hang in the air: hit one, and it falls apart into drops one can drink.</summary>
        void Glasses(int n) { for (int i = 1; HasMark("glass" + i) && Count("drink") < n; i++) { var at = Mark("glass" + i); bool there = false; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "drink" && Vector3.Distance(f.Pos, at) < 1f) there = true; if (!there) Foe("drink", "glass" + i, 0, 1f, null, false); } }
        /// <summary>Host: a toy has made a noise.</summary>
        void Rang(Toy toy, int by, bool strong, int points)
        {
            if (toy.It != Toy.What.Sip && Seconds > lastNoise + .5f) { lastNoise = Seconds; noises++; } bool news = strong && Seconds > helped + 20f; if (news) helped = Seconds; switch (toy.It)
            {
                case Toy.What.Lily: if (news) Slam("LOUD LILY", "SHE BLOWS THEM AWAY"); break; case Toy.What.Mirror: if (strong) Slam("DISCO", "THEY CANNOT LOOK AWAY"); break;
                case Toy.What.Gramophone: { var r = records[tune++ % records.Length].Split('|'); Cue(r[0], true); Slam(strong ? "THEY LISTEN: HIT THEM" : "NEXT RECORD", r[1]); break; }
                case Toy.What.Board: if (points == 0) break; score += points; bool pays = (points == 50 || score >= 100) && Seconds > paid + 12f; Tell("score", by, points, toy.Me.Pos, pays ? "" : score.ToString()); if (score >= 100) score = 0; if (!pays) break; paid = Seconds; Run.Items.Put("ammo", toy.Me.Pos + Quaternion.Euler(0f, toy.Me.Yaw, 0f) * Vector3.forward * 1.3f + Vector3.down * .5f, 0f, false); break;
            }
        }
        void Balls(int n) { for (int i = 1; i <= 8 && Count("waterball") < n; i++) { var at = Mark("ball" + i); bool there = false; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "waterball" && Vector3.Distance(f.Pos, at) < 2.4f) there = true; if (!there) Foe("waterball", "ball" + i, 0, 1f, null, false); } }

        // ---------------------------------------------------------------- 08: the turret

        const float RideFor = 90f;
        IEnumerator RockTour()
        {
            Tell("veil", 100, 0, new Vector3(.1f, 0f, 0f)); yield return Come("08", "chase", false, "", true); Stand("turret", "turret", Mark("turret"), 0f); Tell("roof", 1); Tell("lift", 0, 0, Seat_); Heat(0f); yield return .5f; Clear_(); Tale("r_f6_08_van"); Goal("{grip} BOTH YELLOW HANDLES"); Errand = Mark("turret"); Supply("soda", "item1"); yield return Wait(() => { Aboard(); return gunner >= 0; }, "r_f6_08_van", Mark("turret") + Vector3.up, null, 45f); Errand = null; Slam("ROCK TOUR", "AIM WITH BOTH HANDS, TRIGGER FIRES"); Goal("{trigger}: SHOOT THE ROCKS"); Cue("chase", true); Heat(-1f); SpaceRock.Van = Mark("van"); SpaceRock.Crash = Bumped; SpaceRock.Pace = Easy ? .85f : 1f;
            /* 0.5.3: rocks and nothing else. They come from farther away, out of the part of the sky the turret looks at, and nobody hangs above it any more where it cannot shoot. */ float t = 0f, rock = .5f, gift = 24f; int n = 0; bool more = false, big = false; while (t < RideFor)
            {
                Aboard(); t += Dt; if (t > rock && t < RideFor - 10f) { int rocks = Count("rock_a") + Count("rock_b") + Count("rock_c"); rock = t + (t < 18f ? 2.6f : t < 54f ? 1.95f : 1.7f) * (Easy ? 1.25f : Hard ? .8f : 1f) / (1f + .1f * (Run.Players - 1)); /* one turret, however many friends */ if (rocks < 7 + Run.Players / 2) Hurl(n % 3 == 2 ? "rock_b" : n % 3 == 0 ? "rock_a" : "rock_c", n++); }
                if (!more && t > 54f) { more = true; Slam("MORE OF THEM", "GUITARS, AMPS, STONES", false); Hurl("rock_c", n++); Hurl("rock_a", n++); } if (!big && t > RideFor - 20f) { big = true; Slam("BIG ONES", "ALMOST THERE", false); for (int i = 0; i < 3; i++) Hurl("rock_b", n++); }
                if (t > gift) { gift = t + 26f; Supply(t > 50f ? "tape" : "soda", "item2"); Supply("ammo", "item1"); } yield return null;
            }
            yield return Clear(0, 12f); SpaceRock.Crash = null; Finish(); Sting("win"); Slam("PARKED", smashed + " ROCKS ROLLED"); Say("r_f6_08_park"); yield return 2.4f; yield return Bridge(false);
        }
        /// <summary>A rock out of the front of the sky: twelve lanes, twenty-four degrees to either side, from a little below the turret to a little above it. The next one never comes out of the lane beside the last.</summary>
        void Hurl(string kind, int k) { float yaw = (k * 5 % 12 - 5.5f) * 4.4f, pitch = -5f + k * 7 % 9 * 2.2f; Run.Spawn(kind, Pivot + Quaternion.Euler(-pitch, yaw, 0f) * Vector3.forward * (Easy ? 66f : Hard ? 52f : 59f), 0f, k, RoomNow, 1f, false); }
        /// <summary>Whoever stands anywhere but on the roof of the van (a fall, a push, somebody who got up far away) is set down behind the turret again. Without it nobody could reach the handles, and the ride waited for ever.</summary>
        void Aboard() { if ((aboard -= Dt) > 0f) return; aboard = .5f; var van = Mark("van"); foreach (var b in Run.Bodies) { if (!b.Standing) continue; var d = b.Feet - van; if (Mathf.Abs(d.x) < 2.2f && Mathf.Abs(d.z) < 4f && d.y > -.7f && d.y < 4f) continue; aboard = 1.2f; Tell("lift", b.Index, 0, Seat_ + new Vector3(b.Index % 3 == 1 ? -.7f : b.Index % 3 == 2 ? .7f : 0f, 0f, 0f)); } } float aboard;
        int smashed;
        void Bumped(PitFoe rock) { Tell("bump", 0, 0, rock.Pos); }

        // ---------------------------------------------------------------- 09: her dogs

        IEnumerator DressingRoom()
        {
            Tell("veil", 100, 0, new Vector3(.1f, 0f, 0f)); yield return Come("09", "dressing", false, "", true); Heat(0f); Clear_(); Say("n_f6_09_knock"); Tale("r_f6_09_room"); yield return Again ? .4f : 3f; Goal("{grip}: TAKE THE RECORDS"); Run.Items.Put("records", Mark("foe1"), 180f, true); Supply("ammo", "item1"); Errand = Mark("foe1"); yield return Until(() => Everybody("records"), 20f); Errand = null; Rover.Fetched = 0; Heat(-1f); Slam("ROVER", "GOOD DOG, BAD BREATH", false); Tale("r_f6_09_fetch"); Goal("THROW ONE, HE FETCHES IT"); Foe("rover", "rover1", 0, 1.4f); yield return Clear(); Supply("soda", "item2"); yield return .8f;
            Slam("ROVER AND ROVER", "HIT THE BATTERY ON THE BACK", false); Goal("THROW, THEN HIT HIS BACK"); Foe("rover", "rover1", 0, 1.4f); yield return 1f; Foe("rover", "rover2", 0, 1.4f); if (Run.Players > 1) { yield return 3f; Foe("ufo", "foe4"); } yield return Clear(1); Supply("ammo", "item3"); yield return Clear(); Supply("soda", "item3"); yield return 1f;
            Slam("AUTOGRAPH HOUR", "HER FANS WANT YOURS", false); Goal("CLEAR THE DRESSING ROOM"); Foe("cosmonaught", "foe5"); yield return .8f; Foe("cosmonaught", "foe6"); yield return 1.6f; Foe("rover", "foe2", 0, 1.4f); if (Run.Players > 1) Foe("cosmonaught", "foe4"); yield return Clear(1); Foe("rover", "rover1", 0, 1.4f); yield return 1f; Foe("ufo", "foe4"); yield return Clear(1); Supply("ammo", "item2"); yield return Clear(); Supply("tape", "item4"); yield return Breath(1.6f, "soda", "item3"); Supply("ammo", "item4"); Goal("ONTO HER STAGE");
        }

        // ---------------------------------------------------------------- 10: SUPER NOVA, two bodies

        IEnumerator TheStar()
        {
            yield return Come("10", "quiet", true, ""); Heat(0f); Dim(.35f, 1.5f); Supply("ammo", "item2"); Supply("tape", "item3"); yield return 1.2f; Say("n_f6_10_hello"); Dim(1f, 1.2f); Cue("boss1", true); var star = Foe("supernova", "boss", 0, .45f * Mathf.Max(.4f, 1f - .2f * tries) /* every fall takes a fifth off her */, null, false); var her = star == null ? null : star.Brain as SuperNova; Tell("dancers", 1, 0, Mark("boss")); Slam("SUPER NOVA", "THE BIGGEST STAR THERE IS", false); Heat(-1f); yield return Again ? .6f : 2.6f; Tale("r_f6_10_crown"); Goal("DODGE HER SONG, UP OR DOWN"); bool vain = false, told = false; int step = 0; float t = 0f, gift = 24f;
            while (star != null && !star.Dead && !her.Finished)
            {
                t += Dt; bool now = star.Is(PitMood.Open); if (now != vain) { vain = now; Goal(vain ? "SHOOT HER CROWN" : "DODGE HER SONG, UP OR DOWN"); if (vain && !told) { told = true; Say("n_f6_10_mirror"); } } float s = star.Share; if (step == 0 && s < .66f) { step = 1; Slam("SHE NOTICED YOU", "THAT IS NOT GOOD"); Foe("ufo", "orbit3"); Foe("ufo", "orbit11"); Supply("soda", "item2"); } else if (step == 1 && s < .33f) { step = 2; Say("n_f6_10_light"); Foe("cometbro", "orbit9"); Foe("ufo", "orbit3"); if (Run.Players > 1) Foe("cometbro", "orbit5"); Supply("soda", "item3"); }
                if (t > gift) { gift = t + 22f; Supply("ammo", (int)t % 2 == 0 ? "item2" : "item3"); Supply("tape", "item1"); } if (t > 180f && (int)(t / 12f) != (int)((t - Dt) / 12f)) star.Wound(star.Most * .08f, star.Middle, Vector3.zero, PitPain.Bash, -1, 0f); yield return null;
            }
            // She does not fall. She swells.
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != star) Run.Kill(f, -1, Vector3.zero); Goal(""); Tell("dancers", 0); Cue("quiet"); Heat(0f); Say("n_f6_10_swell"); Noise("nova_swell", Mark("boss")); Slam("OH NO", "SHE TAKES IT BADLY", false); yield return 2.4f; Tell("veil", 100, 1, new Vector3(.7f, 0f, 0f)); yield return .9f; if (star != null && !star.Dead) { Run.Shots.Clear(); star.Brain.Linger = 0f; Run.Kill(star, -1, Vector3.zero); }
            var at = Giant_; var giant = Run.Spawn("redgiant", at, 180f, 0, RoomNow, 1f, false); var sun = giant == null ? null : giant.Brain as RedGiant; foreach (var b in Run.Bodies) if (b.Standing && b.Chest.z > Mark("boss").z - 14f) Tell("lift", b.Index, 0, Mark(b.Index % 2 == 0 ? "hold7" : "hold6") + new Vector3(0f, -.6f, .9f)); for (int i = 2; i <= 7; i++) Foe("moon", "moon" + i, 0, 1f, null, false); /* 1 and 8 lie behind her head */ yield return .3f; Clear_(1.4f, true); Cue("boss2", true); Heat(1f); Slam("RED GIANT", "SHE WANTS EVERYTHING", false); Say("n_f6_10_big"); yield return 1.6f; Tale("r_f6_10_moons"); Goal("SHOOT A MOON LOOSE"); Supply("soda", "item2"); Supply("ammo", "item3"); bool sucks = false, hand = false; int fed = 0; float slow = 0f; t = 0f; gift = 18f;
            while (giant != null && !giant.Dead && !sun.Bursts)
            {
                t += Dt; slow += Dt; if (sun.Sweeps && !hand) { hand = true; Slam("HER HAND", "UP OR DOWN, OUT OF THE RED"); } if (sun.Sucks != sucks) { sucks = sun.Sucks; Goal(sucks ? "{grip} A RAIL, SHOOT MOONS" : "SHOOT A MOON LOOSE"); } if (sun.Eaten != fed) { fed = sun.Eaten; slow = 0f; if (fed < RedGiant.Need) { Slam(fed == 1 ? "SHE ATE A MOON" : (RedGiant.Need - fed) + (RedGiant.Need - fed == 1 ? " MORE MOON" : " MORE MOONS"), "SHOOT HER WHILE SHE BURPS"); } Supply(fed % 2 == 0 ? "tape" : "soda", fed % 2 == 0 ? "item2" : "item3"); }
                if (Count("moon") < 4) for (int i = 2; i <= 7 && Count("moon") < 6; i++) { var m = Mark("moon" + i); bool there = false; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "moon" && Vector3.Distance(f.Pos, m) < 4f) there = true; if (!there) Foe("moon", "moon" + i, 0, 1f, null, false); }
                if (t > gift) { gift = t + 22f; Supply("ammo", (int)t % 2 == 0 ? "item2" : "item3"); Supply("soda", "item3"); } if (slow > 40f) { slow = 24f; Say("r_f6_10_moons"); foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "moon") { f.Brain.Heard(Adrift.WordPush, Run.Bodies[0]); break; } } if (t > 200f && (int)(t / 14f) != (int)((t - Dt) / 14f)) sun.Ease(); yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != giant) Run.Kill(f, -1, Vector3.zero); Goal("STAY AWAY FROM HER"); Cue("quiet"); Heat(0f); Say("n_f6_10_burst"); yield return 3.2f; Noise("nova_burst", at); Tell("burst", 0, 0, at); yield return .9f; Tell("veil", 100, 1, new Vector3(.35f, 0f, 0f)); yield return 1.6f;
        }
        Vector3 Giant_ { get { return PitStage.Home + new Vector3(-6f, 8f, 276f); } }

        // ---------------------------------------------------------------- 11: the dwarf, THE ECHO and the moons

        IEnumerator TheDwarf()
        {
            Tell("veil", 100, 1, new Vector3(.1f, 0f, 0f)); yield return Come("11", "quiet", true, "", true); Heat(0f); yield return .5f; Clear_(2.2f, true); yield return Again ? .3f : 2.4f; Say("n_f6_11_small"); caught = -1; WhiteDwarf.Caught = who => caught = who; var small = Foe("whitedwarf", "boss", 0, 1f, null, false); Cue("boss3", true); Slam("WHITE DWARF", "TWO FEET OF RAGE", false); yield return 1.6f; Tale("r_f6_11_catch"); Goal("{grip} HER WHEN SHE SHOUTS"); float t = 0f; bool said = false; while (caught < 0 && small != null && !small.Dead) { t += Dt; if (!said && t > 28f) { said = true; Say("r_f6_11_catch"); Slam("SHE COMES TO YOU", "THEN CLOSE YOUR HAND"); } if (t > 75f) small.Brain.Heard(WhiteDwarf.WordCaught, First_); yield return null; }
            WhiteDwarf.Caught = null; var by = caught >= 0 && caught < Run.Bodies.Count ? Run.Bodies[caught] : First_; Cue("quiet"); Goal(""); Say("n_f6_11_drop"); Slam("GOT HER", "NOW THE ECHO"); yield return 1.2f; var way = PitNav.Flat(by.Look).normalized; if (way.sqrMagnitude < .1f) way = Vector3.forward; var at = by.Chest + way * .62f; float yaw = Mathf.Atan2(-way.x, -way.z) * Mathf.Rad2Deg; if (small != null) { small.Pos = at + way * .35f + Vector3.down * .12f; small.Face(by.Feet); ((WhiteDwarf)small.Brain).Give(); yield return 1.15f; } Stand("orb", "orb", at, yaw); Tale("r_f6_11_pull"); yield return ByHands(1, "orb", at, yaw, "{grip} THE ORB AND PULL", "r_f6_11_pull", 40f);
            // The floor has been bone dry until now.
            Tell("echo", 60, 0, at); Act("orb", "open"); if (small != null && !small.Dead) Run.Kill(small, -1, way * 6f + Vector3.up * 3f); Slam("THE ECHO IS FREE", "SAY SOMETHING"); yield return 2.4f; Say("r_f6_11_echo"); yield return 3f; Say("n_f6_11_hear"); Cue("echo"); yield return 2f; Tell("veil", 70, 1, new Vector3(.5f, 0f, 0f)); yield return .7f; Away("orb"); Zero(false); Tell("moons", 1); Clear_(1.5f, true); played = 0; Slam("MOON DRUMS", "HIT THEM, THE PLANETS ANSWER"); Goal("HIT THE MOONS LIKE DRUMS"); Tale("r_f6_11_play"); yield return Planets(42f); Goal(""); Say("r_f6_11_home"); yield return 2.6f; Tell("veil", 100, 1, new Vector3(1f, 0f, 0f)); yield return 1.2f; Tell("moons", 0);
        }
        int caught; PitBody First_ { get { foreach (var b in Run.Bodies) if (b.Standing) return b; return Run.Bodies[0]; } }

        // ---------------------------------------------------------------- home, as a falling star

        IEnumerator GoingHome()
        {
            Tell("veil", 100, 1, new Vector3(.1f, 0f, 0f)); int to = Index("01"); Tell("move", to, 1); yield return Enter("01"); Zero(false); Heat(0f); Tell("echo", 60, 1, Mark("yard")); Goal(""); Dim(.8f, .1f); foreach (var b in Run.Bodies) Tell("lift", b.Index, 0, Mark("start" + (b.Index % 4 + 1))); Cue("ride", true); yield return .5f; Tell("veil", 0, 1, new Vector3(2.2f, 0f, 0f)); Tell("fall"); yield return 2.2f; Slam("HOME", "SOMEBODY MADE A WISH"); Say("r_f6_12_star"); yield return 7f; for (int i = 1; i <= 4; i++) { Tell("crowd", i); yield return 1.1f; } Slam("THE ECHO", "THE SONG RINGS OUT AGAIN"); yield return 4f; Tell("fireworks"); yield return 5f;
            Cue("song:end", true); Goal("HIT THE RED BUTTON"); Say("r_f6_12_button"); var at = Button; var button = Run.Spawn("lamp_red", at, 180f, 3, RoomNow, 1f, false); Tell("lesson", 9, 0, at + Vector3.up * .2f); if (Run.Quiet || PitTest.Driving) { yield return 8f; if (button != null && !button.Dead) Run.Kill(button, -1, Vector3.zero); } yield return Until(() => button == null || button.Dead, 90f); Tell("lesson", 0); Sting("win", 3f); Slam("SPACE BAR", "NOVA SAYS IT TWICE: THANKS, THANKS"); Tell("fireworks"); yield return 6f;
        }
        Vector3 Button { get { return Mark("start1") + Vector3.up * 1.05f + Vector3.forward * 1.9f; } }
    }
}
#endif
