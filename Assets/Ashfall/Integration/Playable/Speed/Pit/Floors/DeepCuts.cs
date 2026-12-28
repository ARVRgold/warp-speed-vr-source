#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor5(Dictionary<string, Func<PitScript>> table) { table["deep-cuts"] = () => new Floors.DeepCuts(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 5, DEEP CUTS: under water. The lowest note in the world belonged to BIG WALTER, a blue whale; THE ANGLER, talent agent of DEAD AIR, chained him to the sea floor. Down, free him, get swallowed, break out, ride home on a whale.
    /// One new thing per room: fins, puffer pinball, holes that hum, rising water, a light show, the scooter, dancing in the dark, a window that bursts, Walter, the trench, the belly.
    /// This file tells the story (host); DeepCutsShow.cs does what every machine sees and feels by itself; DeepCutsCoach.cs knows the buttons, the hands and the test players.
    /// </summary>
    internal sealed partial class DeepCuts : PitScript
    {
        internal override string Slug { get { return "deep-cuts"; } } internal override string Song { get { return "take-it-back"; } } internal override string Title { get { return "DEEP CUTS"; } } internal override int Number { get { return 6; } } internal override float ParMinutes { get { return 16f; } } internal override string Club { get { return "axe"; } }
        internal override string[] Cast { get { PitBrains.Has("pufferpunk"); /* the borrowed noises have to be known before the sounds are loaded */ return new[] { "pufferpunk", "moray", "bottombouncer", "hammerhead", "jellyroll", "school", "pearl", "angler", "yesman", "staplegator", "oddsock", "popper", "klepto", "popstar", "hungerpang", "butterflies" }; } }
        internal override string[] Things { get { return new[] { "fins", "scooter", "hoop", "oyster", "wheel", "mine", "chain_lock", "sock", "heart", "whale", "window", "tuningfork", "lamp_red", "spike", "harpoon", "pearlball", "bubblering", "staple", "paperplane", "eelcork", "maw" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "pier pressure", PierPressure), B("02", "tape forest", TapeForest), B("03", "the long corridor", LongCorridor), B("04", "boiler room", BoilerRoom), B("05", "the ballroom", TheBallroom), B("06", "the drop", TheDrop), B("07", "jelly disco", JellyDisco), B("08", "head office", HeadOffice), B("09", "big walter", BigWalter), B("10", "the trench", TheTrench), B("11", "the belly", TheBelly), B("ride", "sunrise", TheRide) };
        }

        // ---------------------------------------------------------------- what every room needs

        /// <summary>Nothing may stop anybody: after a minute without progress a line and arrows help, after two and a half the crew does it for you.</summary>
        const float Help = 60f, Enough = 150f;
        const PitPowers Fins = PitPowers.Swim, Scoot = PitPowers.Swim | PitPowers.Jet; /* climbing comes from the core in every room; in the water hands only swim */
        int last = -1, tries; bool Again { get { return tries > 0; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Clean(); }
        static readonly Dictionary<string, float[]> seas = new Dictionary<string, float[]> { { "01", new[] { .02f, .17f, .18f, .05f } }, { "02", new[] { .09f, .15f, .06f, .045f } }, { "03", new[] { .01f, .1f, .13f, .07f } }, { "04", new[] { .13f, .11f, .05f, .07f } }, { "05", new[] { .03f, .16f, .42f, .055f } }, { "06", new[] { .02f, .2f, .32f, .03f } }, { "07", new[] { .05f, .02f, .12f, .06f } }, { "08", new[] { .015f, .06f, .17f, .05f } }, { "09", new[] { .02f, .09f, .26f, .025f } }, { "10", new[] { .004f, .008f, .02f, .05f } }, { "11", new[] { .16f, .30f, .03f, .30f } }, { "ride", new[] { .10f, .16f, .30f, .02f } }, /* act one of the last fight: one sees the lure, and what is near */ { "10 dark", new[] { .008f, .014f, .060f, .020f } } };
        /// <summary>The colors come from pit.json, where the painter of the rooms keeps them; the table only fills what he left out.</summary>
        float[] Tint(string room) { var w = Run.Floor.Seas == null ? null : Run.Floor.Seas[room]; if (w == null || !w["deep"].Exists) return seas[room]; var d = w["deep"].V3(); return new[] { d.x, d.y, d.z, w["haze"].F(.05f) }; }
        /// <summary>The water of a room. top: height in the room's own numbers (pit.json), 999: up to the ceiling.</summary>
        void Sea(string room, float top = 999f) { var s = Tint(room); Flood(top > 900f ? 999f : PitStage.Home.y + top, new Color(s[0], s[1], s[2]), s[3]); }
        /// <summary>The water goes to another height, slowly, the same on every machine.</summary>
        void Level(float top, float seconds) { Tell("level", Mathf.RoundToInt(seconds * 10f), 0, new Vector3(0f, PitStage.Home.y + top, 0f)); }
        IEnumerator Come(string room, string cue, PitPowers powers, string goal, float top = 999f, bool carried = false)
        {
            if (At != last) { tries = 0; foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); } last = At; int to = Index(room); if (carried && !Inside(to)) Tell("move", to, 1);
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } yield return null; } }
            yield return Enter(room); int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Sea(room, top); Give(powers); Errand = null; Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind at a time in this room; what was left behind in another one does not count, nor what nobody fetched for long.</summary>
        void Supply(string what, string mark) { foreach (var i in Run.Items.All) if (!i.Gone && i.What == what && i.Age < 45f && Run.Floor.RoomAt(i.At) == RoomNow && i.Had.Count == 0) return; Give(what, mark); }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        void Finish(string but = null) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind != but) Run.Kill(f, -1, Vector3.up); }
        /// <summary>Everybody gets there. Who has not made it long after the first one is taken along by the crew.</summary>
        IEnumerator Reach(string mark, Func<PitBody, bool> there, string help, float most = Enough)
        {
            var goal = Mark(mark); Errand = goal; float t = 0f, some = 0f; bool said = false; while (!All(there)) { t += Dt; if (Some(there)) { some += Dt; Waits(there); } if (!said && t > Help) { said = true; if (help != null) Say(help); Tell("point", 1, 0, goal); } if (t > most || some > 25f) { Lift(); foreach (var b in Run.Bodies) if (b.Standing && !there(b)) Tell("lift", b.Index, Mathf.RoundToInt(MarkYaw(mark)), goal); yield return .3f; break; } yield return null; } Errand = null; Tell("point", 0);
        }
        /// <summary>Until something has happened that only the players can do; the crew does it after a while.</summary>
        IEnumerator Wait(Func<bool> done, string help, string mark, Action crew = null, float most = Enough) { bool said = false; for (float t = 0f; !done(); t += Dt) { if (!said && t > Mathf.Min(Help, most * .5f)) { said = true; if (help != null) Say(help); if (mark != null) Tell("point", 1, 0, Mark(mark)); } if (t > most) { crew?.Invoke(); break; } yield return null; } Tell("point", 0); }
        /// <summary>A fight is over when nobody is left. Counts from the last one that fell: nobody has to look for a hidden one.</summary>
        IEnumerator Clear(int left = 0, float most = 9999f)
        {
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Run.Alive > left && t < most) { t += Dt; if (Run.Alive != had) { had = Run.Alive; still = 0f; } else still += Dt; if (!said && still > Help) { said = true; if (Run.Quiet) Lost_(); foreach (var f in Run.Foes) if (!f.Dead) { Tell("point", 1, 0, f.Middle); break; } } if (still > Enough) { Finish(); break; } yield return null; } if (said) Tell("point", 0);
        }
        void Lost_() { foreach (var f in Run.Foes) if (!f.Dead) Debug.Log("DEEP left " + Here + " " + f.Kind + " hp " + f.Hp.ToString("0") + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + " clip " + f.Rig.Action + " | " + (Run.Bodies[0] as PitPuppet)?.Pilot.Doing + " at " + (Run.Bodies[0].Feet - PitStage.Home).ToString("0.0")); }
        /// <summary>One new thing on a pedestal: line, goal, everybody has it as soon as one hand touches it.</summary>
        IEnumerator Gift(string prop, string mark, string line, string goal, PitPowers powers, string title, string sub) { var at = Mark(mark); got = false; Stand("gift", prop, at + Vector3.up * .95f, MarkYaw(mark)); Tell("gift", 1, 0, at + Vector3.up * .95f); Errand = at; Tale(line); Goal(goal); yield return Wait(() => got, "r_f4_arrows", mark, null, 45f); Tell("gift", 0); Away("gift"); Errand = null; Give(powers); Sting("pickup"); Slam(title, sub); yield return 1.2f; }
        bool got;
        /// <summary>Something both hands have to do: kind 1 pulls, 2 turns, 3 pulls three times. Goes on when it is done (after a while the crew helps).</summary>
        IEnumerator ByHands(int kind, string prop, string mark, string goal, string help) { var at = Mark(mark); share = 0f; Goal(goal); Tell("grab", kind, Mathf.RoundToInt(MarkYaw(mark)), at, prop); Errand = at + Quaternion.Euler(0f, MarkYaw(mark), 0f) * Vector3.forward * .9f; yield return Wait(() => share >= 1f, help, mark, null, 90f); Tell("grab", 0); Errand = null; }
        float share;
        /// <summary>Hoops one swims through; the test players take them in order.</summary>
        IEnumerator Hoops(int n, float most, string then = null) { for (int i = 1; i <= n; i++) Stand("ring" + i, "hoop", Mark("ring" + i), MarkYaw("ring" + i)); Tell("rings", n); bool said = false; for (float t = 0f; through < n && t < most; t += Dt) { if (then != null && through > 0) { Goal(then); then = null; } for (int i = 1; i <= n; i++) if ((ringsHad & 1 << i) == 0) { Errand = Mark("ring" + i); break; } if (!said && t > most * .5f) { said = true; Say("r_f4_arrows"); if (Errand.HasValue) Tell("point", 1, 0, Errand.Value); } yield return null; } Tell("rings", 0); Tell("point", 0); Errand = null; for (int i = 1; i <= n; i++) Away("ring" + i); }

        // ---------------------------------------------------------------- 01: fins, hoops, hands

        IEnumerator PierPressure()
        {
            Tell("room", Index("01")); Sea("01", 0f); Cue("harbor"); Heat(0f); Stand("oyster", "oyster", Mark("oyster"), MarkYaw("oyster")); yield return .4f; Tale("r_f5_01_hello"); yield return Again ? .1f : 3.2f;
            yield return Gift("fins", "fins", "r_f5_01_fins", "TAKE THE FINS", Fins, "FINS", "THEY FIT EVERYBODY"); Tale("r_f5_01_jump"); Goal("INTO THE HOLE: {jump}"); float top = PitStage.Home.y; yield return Reach("hole", b => b.Chest.y < top - .5f, "r_f5_01_jump", 75f);
            Tale("r_f5_01_swim"); Goal("PUSH {stick}"); yield return Hoops(3, 100f, "THROUGH THE HOOPS"); Sting("sting"); Slam("LIKE A FISH", "YOU GO WHERE YOU LOOK"); yield return .8f;
            Tale("r_f5_01_oyster"); yield return ByHands(1, "oyster", "oyster", "{grip} THE HANDLE, PULL", "r_f5_01_oyster"); Act("oyster", "open"); Noise("oyster_open", Mark("oyster")); yield return .7f; Put_("gun:px4", Mark("oyster") + Quaternion.Euler(0f, MarkYaw("oyster"), 0f) * Vector3.forward * .55f + Vector3.up * .15f); Goal("TAKE THE GUN"); yield return Until(() => Everybody("gun:px4"), 25f); Errand = null; Slam("YOUR ARMS SWIM, TOO", "PUSH BACK, YOU GO FORWARD"); Tale("r_f5_01_arms"); yield return .8f; Goal("DOWN THROUGH THE GATE");
        }
        void Put_(string what, Vector3 at) { Errand = at; Run.Items.Put(what, at, 0f, false); }

        // ---------------------------------------------------------------- 02: puffer pinball

        IEnumerator TapeForest()
        {
            yield return Come("02", "crawl", Fins, "TAKE THE GUN"); Tale("r_f5_02_forest"); yield return Arm(Pull("mp5", "uzis", "mp9"), "item1", null, "TAKE THE GUN", 20f); Supply("ammo", "item1"); Heat(-1f); int had = PufferPunk.Batted; bool slam = false;
            Tale("r_f5_02_puff"); Goal("HIT THE ROUND ONES"); Foe("pufferpunk", "puff1"); yield return 1.6f; Foe("pufferpunk", "puff2"); while (Run.Alive > 0) { if (!slam && PufferPunk.Batted > had) { slam = true; Slam("PINBALL", "HIT THEM INTO EACH OTHER"); } yield return Clear(0, .5f); } yield return .8f;
            Cue("fight1"); Goal("KNOCK THEM TOGETHER"); Foes("pufferpunk puff3", "pufferpunk puff4", "pufferpunk puff5"); yield return Clear(1); Supply("soda", "item3"); yield return Clear(); yield return .8f; Goal("ONE MORE BUNCH"); Foes("pufferpunk puff6", "pufferpunk puff7", "pufferpunk puff8"); if (Run.Players > 1) Foe("pufferpunk", "puff5"); yield return Clear(); Supply("ammo", "item4"); yield return Breath(1.6f, "soda", "item4"); Goal("INTO THE SHIP");
        }

        // ---------------------------------------------------------------- 03: holes that hum

        IEnumerator LongCorridor()
        {
            yield return Come("03", "crawl2", Fins, "WATCH THE HOLES"); MorayMi.Corked.Clear(); Tale("r_f5_03_hum"); yield return Again ? .2f : 1.6f; yield return Eels(); Errand = null;
            // Something looks in at the window.
            yield return Breath(.8f, "soda", "item1"); Cue("quiet"); Goal("LOOK OUT OF THE WINDOW"); Heat(0f); var room = Mark("window"); Errand = Mark("foe5"); yield return Until(() => Some(b => Vector3.Distance(b.Chest, room) < 8f), 25f); Errand = null; Tell("pass", 90, 20, Vector3.zero, "outside1 outside2 outside3"); Look(room, 7f); yield return 2.4f; Say("a_f5_03_hello"); yield return Again ? 1f : 5.4f; Tale("r_f5_03_who"); Heat(-1f); Goal("ON THROUGH THE HATCH");
        }

        /// <summary>So many eels live here and no more: the goal counts them down, and the hole of a dead one gets a cork, for everybody to see. Nobody has to beat them: who has swum through to the cabin is through.</summary>
        IEnumerator Eels()
        {
            int all = Run.Level.Melee == 1 ? 4 : Hard || Run.Players > 1 ? 6 : 5, sent = 0, dead = 0, shown = -1; float cabin = Mark("hole12").z + 1.8f, rest = 0f, still = 0f; bool help = false, past = false; var live = new List<PitFoe>(); var corks = new List<KeyValuePair<float, int>>();
            while (dead < all)
            {
                for (int i = live.Count - 1; i >= 0; i--) { if (!live[i].Dead) continue; corks.Add(new KeyValuePair<float, int>(Run.Clock + 1.1f, ((MorayMi)live[i].Brain).Lair)); MorayMi.Corked.Add(((MorayMi)live[i].Brain).Lair); live.RemoveAt(i); dead++; rest = .9f; still = 0f; if (dead == 2) Cue("fight1"); if (dead % 2 == 1) Supply(dead == 1 ? "soda" : "ammo", dead == 1 ? "foe1" : "foe2"); }
                Plug(corks); if (dead >= all) break; if (All(b => b.Chest.z > cabin)) { past = true; break; } int left = all - dead; if (left != shown) { shown = left; Goal(left == 1 ? "1 EEL LEFT" : left + " EELS LEFT"); Errand = Mark(dead == 0 ? "hole2b" : dead < 3 ? "hole6b" : "hole10b"); }
                if ((rest -= Dt) <= 0f && sent < all && live.Count < (dead == 0 ? 1 : all > 5 ? 3 : 2)) { var f = Foe("moray", "hole" + new[] { 1, 5, 8, 10, 11, 6 }[sent]); sent++; if (f != null) live.Add(f); else dead++; rest = 1.4f; }
                still += Dt; if (!help && still > Help) { help = true; Say("r_f5_03_hum"); foreach (var f in live) { Tell("point", 1, 0, f.Pos); break; } } if (still > Enough) break; yield return null;
            }
            Tell("point", 0); foreach (var f in live) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); while (corks.Count > 0) { Plug(corks); yield return null; } if (past) { Goal("THROUGH. LEAVE THEM"); Tale("r_f5_03_past"); yield return 1.2f; } else { Slam("NO EELS LEFT", "EVERY HOLE HAS A CORK"); yield return 1f; }
        }
        void Plug(List<KeyValuePair<float, int>> corks) { for (int i = corks.Count - 1; i >= 0; i--) if (Run.Clock >= corks[i].Key && corks[i].Value > 0) { bool first = MorayMi.Corked.Count == 1; Tell("cork", corks[i].Value); corks.RemoveAt(i); if (first) Tale("r_f5_03_cork"); } else if (corks[i].Value <= 0) corks.RemoveAt(i); }

        // ---------------------------------------------------------------- 04: the water rises

        const float Ground = -17.4f, One = -10.1f, Two = -4.6f, Three = -1f; /* each time over the next landing, so high that one swims straight to its wheel */
        IEnumerator BoilerRoom()
        {
            yield return Come("04", "boiler", Fins, "SHOOT THE RED HOSE", -12.5f); Level(Ground, 4f); Noise("flood_loop", Mark("level1"), .8f); for (int i = 1; i <= 3; i++) Stand("wheel" + i, "wheel", Mark("wheel" + i), MarkYaw("wheel" + i)); Tale("r_f5_04_dry"); yield return Again ? 2f : 4f;
            Tale("r_f5_04_hose"); Foe("bottombouncer", "foe1"); yield return Clear(); Supply("soda", "item1"); Supply("ammo", "item1"); if (Run.Players > 1) { Goal("ONE MORE RED HOSE"); Foe("bottombouncer", "foe2"); yield return Clear(); } yield return .6f;
            yield return Rise(1, One, "r_f5_04_wheel"); Goal("CLEAR THE WATER"); Foe("bottombouncer", "foe4"); Foe("pufferpunk", "foe6"); yield return 1.5f; Foe("pufferpunk", "foe5"); yield return Clear(1); Supply("ammo", "item2"); yield return Clear(); Supply("soda", "item3"); yield return .6f;
            yield return Rise(2, Two, null); Goal("KEEP SWIMMING, SHOOT"); Foe("hammerhead", "level1"); yield return 2.5f; Foe("pufferpunk", "foe7"); Foe("pufferpunk", "foe8"); if (Run.Players > 1) Foe("hammerhead", "foe4"); yield return Clear(); Supply("soda", "item4"); yield return .6f;
            yield return Rise(3, Three, null); Say("a_f5_04_huge"); yield return Breath(1.4f); Goal("OUT THROUGH THE FUNNEL"); Tell("point", 1, 0, Mark("funnel"));
        }
        /// <summary>A yellow wheel, and the water comes up a floor.</summary>
        IEnumerator Rise(int n, float top, string line) { if (line != null) Say(line); yield return ByHands(2, "wheel" + n, "wheel" + n, "GRIP THE WHEEL, TURN", "r_f5_04_turn"); Cue(n == 3 ? "quiet" : "boiler"); Noise("flood_loop", Mark("level1"), 1f); Slam("WATER RISING", n == 1 ? "IT LIFTS YOU, LET IT" : "", false); Goal("RISE WITH THE WATER"); Level(top, 7f); yield return 7.4f; }

        // ---------------------------------------------------------------- 05: PEARL CLUTCHER

        IEnumerator TheBallroom()
        {
            yield return Come("05", "disco", Fins, "TAKE THE GUN"); Heat(0f); Tell("pass", 220, 14, Vector3.zero, "outside1 outside2 outside3"); yield return Arm(Pull("lever", "fal", "spr"), "item1", null, "TAKE THE GUN", 20f); Supply("ammo", "item1"); Supply("tape", "item2"); Heat(-1f); Cue("mini", true); Say("a_f5_05_client"); var boss = Foe("pearl", "boss"); var her = boss == null ? null : (PearlClutcher)boss.Brain; if (her != null) her.Curtains = Run.Level.Melee == 1 ? 1 : 2; Slam("PEARL CLUTCHER", "SHE DOES NOT DO REQUESTS", false); yield return 1.4f; Tale("r_f5_05_light"); Goal("GOLD: DOWN. PINK: UP"); int step = 0; float t = 0f, gift = 32f; bool hot = false, told = false;
            while (boss != null && !boss.Dead)
            {
                t += Dt; if (her.Hot_ != hot) { hot = her.Hot_; Goal(hot ? "SHOOT THE PEARL" : "GOLD: DOWN. PINK: UP"); if (hot && !told) { told = true; Tale("r_f5_05_pearl"); } } float s = boss.Share; if (step == 0 && s < .66f) { step = 1; Slam("SHE SWEATS", "KEEP AT THE PEARL"); Foe("pufferpunk", "orbit3"); Foe("pufferpunk", "orbit7"); Supply("soda", "item3"); } else if (step == 1 && s < .33f) { step = 2; Foe("pufferpunk", "orbit4"); Foe("pufferpunk", "orbit6"); Supply("tape", "item4"); }
                if (t > gift) { gift = t + 26f; Supply("ammo", (int)t % 2 == 0 ? "item1" : "item2"); Supply("soda", "item4"); } if (t > 200f && (int)(t / 12f) != (int)((t - Dt) / 12f)) boss.Wound(boss.Most * .08f, boss.Middle, Vector3.zero, PitPain.Bash, -1, 0f); /* nobody has to know how */ yield return null;
            }
            Finish(); Sting("win"); Cue("quiet"); Slam("LIGHTS OUT", "THE PEARL WAS PLASTIC"); yield return 1.6f; Goal("TAKE THE FORK"); yield return Present("tuningfork", "fork", "r_f5_05_fork", 30f); Slam("TUNING FORK", "STAB IT. {grip} CALLS IT BACK"); yield return Breath(1.6f, "soda", "item4"); Goal("OVER THE EDGE");
        }

        // ---------------------------------------------------------------- 06: scooter and hammers

        IEnumerator TheDrop()
        {
            yield return Come("06", "quiet", Fins, "TAKE THE SCOOTER"); Heat(0f); for (int g = 1; g <= 3; g++) Tell("gate", g, 1, Mark("gate" + g)); broken = 0; Supply("ammo", "item1"); yield return Gift("scooter", "scooter", "r_f5_06_scooter", "TAKE THE SCOOTER", Scoot, "{scoot}", "IT PULLS WHERE YOU LOOK"); Tell("scooter", 1);
            Heat(-1f); Cue("chase", true); Goal("{scoot}: TRY IT"); Errand = Mark("ring1"); for (float s = 0f, m = 0f; s < (Again ? 4f : 18f) && !All(b => (scooted & 1 << b.Index) != 0); s += Dt) { if ((m += Dt) > 6f) { m = 0f; Slam("{scoot}", "THE SCOOTER PULLS YOU"); } if (Some(b => b.Chest.z > Mark("ring3").z)) break; yield return null; } Goal("{scoot}, RIDE THE HOOPS"); for (int i = 1; i <= 12; i++) Stand("ring" + i, "hoop", Mark("ring" + i), MarkYaw("ring" + i)); Tell("rings", 12); Hammerhead.Crash = Crashed;
            for (int g = 1; g <= 3; g++)
            {
                var at = Mark("gate" + g); var way = Quaternion.Euler(0f, MarkYaw("gate" + g), 0f) * Vector3.forward; float edge = at.z - 13f; Errand = at - way * 7f; PitFoe shark = null; float t = 0f; bool said = false, called = false, tale = false;
                while ((broken & 1 << g) == 0)
                {
                    t += Dt; Follow(at - way * 7f); Herd(g); bool near = Some(b => b.Chest.z > edge); if (shark == null || shark.Dead) { shark = null; if (t > 1.2f || g > 1) { string m = "hunt" + (g * 2 - 1 + (g + (int)t) % 2); shark = Foe("hammerhead", m); if (shark != null) { ((Hammerhead)shark.Brain).Rides = true; if (!tale && g == 1) { tale = true; Tale("r_f5_06_shark"); } } } }
                    if (near && !called && shark != null) { called = true; Goal("LET THE SHARK BREAK IT"); if (g == 1) Tale("r_f5_06_gate"); Slam("STAY CLEAR OF THE GATE", "HE CANNOT STEER", false); } if (near && shark != null && shark.Brain is Hammerhead h && !rams.Contains(shark.Id)) { rams.Add(shark.Id); shark.Rethink(RamGate(shark, h, at, way)); }
                    if (!said && t > 45f) { said = true; Say("r_f5_06_gate"); Tell("point", 1, 0, at); } if (t > (near ? 60f : 110f)) Tell("gate", g, 0, at); if ((broken & 1 << g) != 0) break; yield return null;
                }
                Tell("point", 0); if (g < 3) { Goal("{scoot}, RIDE THE HOOPS"); Slam("GATE " + g + " OF 3", through + " HOOPS SO FAR"); if (Run.Players > 1 || Hard) { var f = Foe("hammerhead", "hunt" + (g * 2 + 2)); if (f != null) ((Hammerhead)f.Brain).Rides = true; } } if (g == 2) Say("a_f5_06_talent"); rams.Clear();
            }
            Hammerhead.Crash = null; Finish(); Slam("ROCK AND ROLL", "THE LAST GATE IS OPEN"); Goal("DOWN TO THE SAND"); var land = Mark("land"); yield return Reach("land", b => b.Chest.z > land.z - 7f, "r_f4_arrows", 70f); int hoops = through; Tell("rings", 0); Slam(hoops >= 12 ? "ALL TWELVE HOOPS" : "DOWN HERE", hoops >= 12 ? "THE FISH APPLAUD" : hoops + " HOOPS OF 12"); yield return Breath(1.6f, "soda", "item4"); Goal("INTO THE CAVE");
        }
        readonly HashSet<int> rams = new HashSet<int>(); int broken; float lost;
        /// <summary>Sharks swim straight and find no hole in a wall. Once everybody is through a gate, one left behind comes out of the next cave, moved while nobody sees it: no last shark that nobody can find.</summary>
        void Herd(int g)
        {
            if (g < 2) return; float wall = Mark("gate" + (g - 1)).z; if (Some(b => b.Chest.z < wall + 1.5f)) { lost = 0f; return; }
            foreach (var f in Run.Foes)
            {
                if (f.Dead || f.Pos.z > wall + .5f || f.Is(PitMood.Hot | PitMood.Open | PitMood.Stunned) || Some(b => Run.Floor.Clear(b.Head, f.Middle))) continue; if ((lost += Dt) < 2.5f) return; lost = 0f; Vector3 best = Vector3.zero; float most = -1f;
                for (int i = g * 2 - 1; i <= g * 2; i++) { var m = Mark("hunt" + i); float far = 999f; foreach (var b in Run.Bodies) if (b.Standing) far = Mathf.Min(far, Vector3.Distance(b.Head, m)); if (!Some(b => Run.Floor.Clear(b.Head, m))) far += 100f; if (far > most) { most = far; best = m; } } f.Pos = best; f.Vel = Vector3.zero; return;
            }
        }
        /// <summary>The next hoop that is still ahead of the slowest one, else the gate.</summary>
        void Follow(Vector3 gate) { float z = 1e9f; foreach (var b in Run.Bodies) if (b.Standing) z = Mathf.Min(z, b.Chest.z); for (int i = 1; i <= 12; i++) { if ((ringsHad & 1 << i) != 0) continue; var m = Mark("ring" + i); if (m.z > z + .5f && m.z < gate.z) { Errand = m; return; } } Errand = gate; }
        void Crashed(PitFoe f, Vector3 head) { for (int g = 1; g <= 3; g++) if ((broken & 1 << g) == 0 && Vector3.Distance(head, Mark("gate" + g)) < 4.6f) { Tell("gate", g, 0, Mark("gate" + g)); return; } }
        IEnumerator RamGate(PitFoe f, Hammerhead h, Vector3 gate, Vector3 way)
        {
            // Up over the heads of the players, then down the line of the gate. Whoever is in the line has a second to leave it.
            var from = gate - way * 12.5f + Vector3.up * 2.4f; for (float t = 0f; t < 7f && Vector3.Distance(f.Pos, from) > 2f; t += Dt) { f.Go(Vector3.ClampMagnitude((from - f.Pos) * 1.6f, 8.5f)); f.Face(t < 1f ? from : gate); yield return null; } yield return h.Dash(gate, 12f); rams.Remove(f.Id);
        }

        // ---------------------------------------------------------------- 07: jellies and the school

        IEnumerator JellyDisco()
        {
            yield return Come("07", "disco", Fins, "SWIM WHEN THEY ARE DARK"); Tell("scooter", 0); if (!Again) Slam("SCOOTER IS EMPTY", "{stick} OR YOUR ARMS", false); Tale("r_f5_07_empty"); Heat(.3f); Tell("dance", 1); for (int i = 1; i <= 14; i++) Foe("jellyroll", "jelly" + i, i, 1f, null, false); Tale("r_f5_07_dark"); var mid = Mark("middle"); yield return Reach("middle", b => Vector3.Distance(b.Chest, mid) < 5f, "r_f5_07_dark", 90f);
            // All at once.
            Tell("dance", 0); Heat(-1f); Cue("fight2", true); Slam("LAST DANCE", "ALL TOGETHER NOW", false); Goal("HIT THEM IN THE DARK"); int keep = 7 + 2 * Run.Players; var near = new List<PitFoe>(); foreach (var f in Run.Foes) if (!f.Dead) near.Add(f); near.Sort((a, b) => Vector3.Distance(a.Pos, mid).CompareTo(Vector3.Distance(b.Pos, mid))); for (int i = keep; i < near.Count; i++) Run.Kill(near[i], -1, Vector3.zero); Supply("ammo", "item1"); Supply("ammo", "item2"); yield return Clear(1); Supply("soda", "item3"); yield return Clear(0, 20f); yield return .8f;
            Tale("r_f5_07_school"); Slam("SCHOOL OF ROCK", "FORTY FISH, ONE FIST", false); Goal("HIT THE GOLDEN FISH"); Supply("ammo", "item3"); Foe("school", "school"); if (Run.Players > 1) { yield return 4f; Foe("jellyroll", "jelly7"); Foe("jellyroll", "jelly8"); } yield return Clear(); yield return Breath(1.8f, "soda", "item4"); Cue("quiet"); Goal("UP INTO THE STATION");
        }

        // ---------------------------------------------------------------- 08: head office, dry until it is not

        const float Pool = -66.25f;
        IEnumerator HeadOffice()
        {
            yield return Come("08", "office", Fins, "OUT OF THE POOL", Pool); Tell("panes", 1); Stand("whale", "whale", Mark("whale"), MarkYaw("whale")); Tell("base", 0, 0, Vector3.zero, "whale|chained"); Tale("r_f5_08_hop"); Goal("{jump} AT THE EDGE"); float dry = Mark("desk").y - .3f; yield return Reach("item1", b => b.Feet.y > dry, "r_f5_08_hop", 60f);
            yield return Arm(Pull("m60", "drum12", "p90", "akm"), "item1", null, "TAKE THE GUN", 22f); Supply("ammo", "item1"); Goal("FIRE THE STAFF"); Foes("yesman foe3", "yesman foe4", "staplegator foe7"); yield return 1f; Say("a_f5_08_office"); yield return Clear(1); Supply("ammo", "item2"); yield return Clear(0, 15f); Tale("r_f5_08_walter"); Goal("SHOOT HIS RED HOSE"); Foe("bottombouncer", "foe1"); Foe("yesman", "foe6"); yield return Clear(); Supply("soda", "item3"); Tell("pass", 130, 8, Vector3.zero, "pane1 pane2 pane3");
            Cue("arena"); Goal("CLEAR THE OFFICE"); Foes("staplegator foe1", "staplegator foe2", "yesman foe5"); yield return Clear(1); Supply("soda", "item4"); Foe("bottombouncer", "foe7"); if (Run.Players > 1) Foe("bottombouncer", "foe8"); yield return Clear(); yield return Breath(.8f, "tape", "item3");
            // He bites the window. First a crack, then another one, then the sea.
            Heat(0f); Cue("quiet"); Say("a_f5_08_window"); Goal("AWAY FROM THE GLASS"); Look(Mark("window2"), 12f); Tell("bite", 1); yield return 2.6f; Tell("crack", 1); yield return 2.2f; Tell("crack", 2); Slam("THE GLASS", "IT WILL NOT HOLD", false); yield return 2.4f; Tell("crack", 3); Cue("chase", true); Heat(1f); Say("r_f5_08_flood"); Level(-56f, 20f); Goal("WAIT, THEN SWIM OUT"); yield return 9f; Goal("OUT THROUGH THE WINDOW");
        }

        // ---------------------------------------------------------------- 09: BIG WALTER

        IEnumerator BigWalter()
        {
            yield return Come("09", "arena", Fins, "SHOOT THE FOUR RED LOCKS"); Tell("panes", 0); Stand("whale", "whale", Mark("whale"), MarkYaw("whale")); Tell("base", 0, 0, Vector3.zero, "whale|chained"); Tell("whale", 1); Stand("sock", "sock", Mark("sock"), MarkYaw("sock")); Tell("base", 0, 0, Vector3.zero, "sock|stuck"); Tale("r_f5_09_walter"); for (int i = 1; i <= 4; i++) Foe("chain_lock", "lock" + i, 0, 1f, null, false); Tell("chains", 15); Supply("ammo", "item1"); Supply("soda", "item3"); int had = 4; float t = 0f, next = 9f, since = 0f; int wave = 0;
            while (Count("chain_lock") > 0)
            {
                t += Dt; since += Dt; int left = Count("chain_lock"); if (left != had) { had = left; since = 0f; next = Mathf.Min(next, t + 4f); Act("whale", "struggle", false); Noise("whale_low", Mark("whale")); int bits = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "chain_lock") for (int i = 1; i <= 4; i++) if (Vector3.Distance(f.Pos, Mark("lock" + i)) < 3f) bits |= 1 << (i - 1); Tell("chains", bits); if (left > 0) { Slam(left == 1 ? "ONE MORE LOCK" : left + " LOCKS LEFT", ""); Goal(left == 1 ? "SHOOT THE LAST RED LOCK" : "SHOOT " + left + " MORE RED LOCKS"); Supply(left % 2 == 1 ? "soda" : "ammo", left == 2 ? "item2" : "item4"); } if (left == 2) Say("a_f5_09_mine"); }
                int guards = Run.Alive - left; if (t > next && guards < Run.Players + (Hard ? 1 : 0)) { next = t + (Run.Level.Melee == 1 ? 45f : 32f); wave++; /* one guard for every lock, and quiet water to aim in between */ if (wave % 3 == 0 && Count("school") == 0) Foe("school", "orbit" + (wave % 8 + 1)); else Foe("hammerhead", "orbit" + (wave * 3 % 8 + 1)); } if (since > Help && (int)(since / 20f) != (int)((since - Dt) / 20f)) foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "chain_lock") { Tell("point", 1, 0, f.Middle); f.Wound(f.Most * .4f, f.Middle, Vector3.zero, PitPain.Bash, -1, 0f); break; } yield return null;
            }
            Tell("chains", 0); Tell("point", 0); Tale("r_f5_09_sock"); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f.Kind == "school") Run.Kill(f, -1, Vector3.up); yield return ByHands(3, "sock", "sock", "{grip} THE SOCK, PULL", "r_f5_09_sock"); Tell("base", 0, 0, Vector3.zero, "sock|out"); Tell("sockout");
            Cue("clear"); Heat(0f); Act("whale", "breath", false); Goal(""); yield return 2.5f; Tell("base", 0, 0, Vector3.zero, "whale|sing"); Noise("whale_sing", Mark("whale"), 1f); Tell("bass"); Finish(); Slam("THE LOW END", "BIG WALTER IS BACK"); yield return 3.4f;
            // And then nothing at all, for once: he looks at you.
            Tell("base", 0, 0, Vector3.zero, "whale|idle"); Cue("harbor"); Goal("SWIM TO HIS EYE"); var eye = Mark("eye"); Errand = eye; yield return Until(() => Some(b => Vector3.Distance(b.Chest, eye) < 3.2f), 22f); Errand = null; Goal(""); Act("whale", "look", false); Look(Mark("eye") + Vector3.forward * 2.2f, 7f); yield return Again ? 2.5f : 6.8f; Tale("r_f5_09_thanks"); yield return 2.6f; Goal("WATCH HIM GO HOME"); if (Some(InHisWay)) { Slam("HE NEEDS ROOM", "SWIM ASIDE"); yield return Until(() => !Some(InHisWay), 8f); }
            // The big moment: a run-up, a blow that cracks the wall, a second one that bursts it, and he goes out through the hole. The hole stays.
            Tell("base", 0, 0, Vector3.zero, "whale|swim"); Tell("leave", 1); yield return SecondBlow; Sting("sting"); yield return 1.2f; Slam("OUT TO SEA", "THROUGH THE WALL. TYPICAL", false); yield return 4.2f; Say("a_f5_09_contract"); Goal("AFTER THE ANGLER"); if (!Again) yield return 1.5f;
        }

        // ---------------------------------------------------------------- 10: THE ANGLER

        IEnumerator TheTrench()
        {
            yield return Come("10", "quiet", Fins, "TAKE THE GUN"); Heat(0f); Dim(.6f, 2f); Sea("10 dark"); Supply("soda", "item2"); Supply("tape", "item3"); yield return Arm(Pull("m60", "fal", "akm", "drum45"), "start1", null, "TAKE THE GUN", 16f, true); Supply("ammo", "item1"); var boss = Foe("angler", "boss"); if (boss == null) yield break; var him = (Angler)boss.Brain; him.Post = Mark("boss"); Cue("boss1", true); Heat(-1f); Say("a_f5_10_closer"); Slam("THE ANGLER", "TALENT AGENT OF DEAD AIR", false); yield return 2f; Tale("r_f5_10_lure"); Goal("SHOOT THE GLOWING MIC"); float t = 0f, since = 0f, gift = 26f; bool bit = false;
            while (him.Act_ == 1 && !boss.Dead) { t += Dt; since += Dt; if (!bit && boss.Is(PitMood.Hot)) { bit = true; Goal("TEETH: SWIM ASIDE"); Tale("r_f5_10_teeth"); } else if (bit && !boss.Is(PitMood.Hot)) { bit = false; Goal("SHOOT THE GLOWING MIC"); } if (t > gift) { gift = t + 26f; Supply("ammo", "item" + ((int)t % 4 + 1)); Supply("soda", "item3"); } if (t > 100f && since > 12f) { since = 0f; him.Ease(); } yield return null; }
            // Act two: he breathes in.
            Dim(1f, 2f); Sea("10"); Cue("boss2", true); Slam("HE IS HUNGRY", "FEED HIM THE MINES", false); Say("a_f5_10_big"); Mines(8); Tale("r_f5_10_mines"); Goal("SHOOT A RED MINE LOOSE"); int had = 0; float slow = 0f; bool sucks = false; t = 0f; gift = 20f;
            while (him.Act_ == 2 && !boss.Dead)
            {
                t += Dt; slow += Dt; if (him.Sucks != sucks) { sucks = him.Sucks; Goal(sucks ? "SWIM AGAINST IT" : "SHOOT A RED MINE LOOSE"); } if (him.Chokes != had) { had = him.Chokes; slow = 0f; if (had < 3) { Slam(had == 1 ? "ONE DOWN THE HATCH" : "TWO. ONE MORE", "SHOOT HIM WHILE HE CHOKES"); Goal("SHOOT HIM NOW"); if (had == 1) Say("a_f5_10_cough"); } Supply(had == 1 ? "soda" : "tape", "item" + (had + 1)); Mines(5); } if (t > gift) { gift = t + 24f; Supply("ammo", "item" + ((int)t % 4 + 1)); Supply("soda", "item4"); } if (Count("mine") < 3) Mines(6); if (slow > 45f) { slow = 28f; Say("r_f5_10_mines"); foreach (var f in Run.Foes) if (!f.Dead && f.Brain is SeaMine m && !m.Loose) { m.Release(); break; } } yield return null;
            }
            // Act three begins in the dark.
            him.Asleep = true; foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != boss) Run.Kill(f, -1, Vector3.zero); Goal("OH NO"); Cue("quiet"); Say("a_f5_10_swallow"); yield return 2f; /* he coughs */ Tell("swallow", boss.Id); yield return Rounds + Comes + Blink_ + .7f; Goal("LOOK OUT PAST HIS TEETH"); Say("r_f5_10_mouth"); yield return Mouthful - .7f; Goal("");
        }
        /// <summary>So many mines on their chains; the ones that are gone grow back.</summary>
        void Mines(int n) { for (int i = 1; i <= 8 && Count("mine") < n; i++) { var at = Mark("mine" + i); bool there = false; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "mine" && Vector3.Distance(f.Pos, at) < 3f) there = true; if (!there) Foe("mine", "mine" + i, 0, 1f, null, false); } }

        // ---------------------------------------------------------------- 11: inside

        IEnumerator TheBelly()
        {
            Tell("veil", 100, 0, new Vector3(.1f, 0f, 0f)); yield return Come("11", "belly", PitPowers.None, "", -90.12f, true); Heat(0f); Dim(1f, .1f); yield return .8f; Tell("veil", 0, 0, new Vector3(1.6f, 0f, 0f)); Tale("r_f5_11_where"); Supply("soda", "item2"); Supply("tape", "item3"); yield return Again ? .5f : 3f; yield return Arm(Pull("m1014", "vec", "ump", "drum12"), "item1", null, "TAKE THE GUN", 20f); Supply("ammo", "item1"); Heat(-1f); Cue("belly", true); var heart = Foe("heart", "heart", 0, 1f, null, false); Slam("HIS HEART", "RINGS COME: {jump}, JUMP OVER", false); Tale("r_f5_11_heart"); Goal("SHOOT THE RED CONE"); int step = 0; float t = 0f, gift = 24f, cramp = -1f, next = 1e9f; bool more = false; var h = heart == null ? null : (BassHeart)heart.Brain; if (h != null) h.Gate = .66f;
            // Three times the heart; in between it cramps, small and hard, and one of those who live in here has the floor. So everybody meets both of them, and one at a time.
            while (heart != null && !heart.Dead)
            {
                t += Dt; float s = heart.Share; if (cramp < 0f && step < 2 && s <= h.Gate + .004f) { step++; cramp = 0f; more = false; h.Cramp(true); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != heart) Run.Kill(f, -1, Vector3.zero); if (step == 1) { Say("a_f5_11_heartburn"); Supply("soda", "item3"); } else Supply("tape", "item4"); Supply("ammo", "item" + step); Tenants(step, false); }
                else if (cramp >= 0f)
                {
                    cramp += Dt; if (cramp > 5.5f && step == 1 && !heard_) { heard_ = true; Tale("r_f5_11_new"); } int left = Run.Alive - 1; if (!more && (left <= 0 && cramp > 1.5f || cramp > 14f)) { more = Tenants(step, true); if (!more) { more = true; left = 0; } else left = 1; }
                    if (more && left <= 0 || cramp > 70f) { cramp = -1f; h.Gate = step == 1 ? .33f : 0f; h.Cramp(false); Supply("ammo", "item" + (step + 2)); Slam(step == 1 ? "THE HEART IS OPEN" : "ONE MORE TIME", "SHOOT THE RED CONE"); Goal("SHOOT THE RED CONE"); next = t + 9f; }
                }
                else if (step == 2 && t > next && Run.Alive < (Hard ? 3 : 1) + Run.Players) { next = t + (Hard ? 9f : 16f); Foes((int)t % 2 == 0 ? "butterflies foe5" : "butterflies foe2"); if (Hard) Foes("hungerpang foe6"); } // the last third is not lonely
                if (t > gift) { gift = t + 22f; Supply("ammo", "item" + ((int)t % 4 + 1)); Supply("soda", "item2"); } if (t > 210f && cramp < 0f && (int)(t / 12f) != (int)((t - Dt) / 12f)) heart.Wound(heart.Most * .1f, heart.Middle, Vector3.zero, PitPain.Bash, -1, 0f); yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero);
            Finish(); Cue("quiet"); Say("a_f5_11_burp"); Slam("HE IS GOING TO", "BURP", false); Goal("HOLD ON"); yield return 2.6f; Noise("angler_burp", Run.Bodies[0].Chest); Tell("veil", 100, 1, new Vector3(.7f, 0f, 0f)); yield return 1.6f;
        }

        bool heard_;
        /// <summary>Who lives in there: nobody one has met before. First cramp: butterflies, then more of them. Second: the gong alone, then both together. False: there is no second helping (EASY).</summary>
        bool Tenants(int cramp, bool again)
        {
            bool easy = Run.Level.Melee == 1, crowd = Run.Players > 1; if (again && easy && !crowd) return false;
            int used = 0; string At() { int best = 1; float least = 1e9f; for (int i = 1; i <= 6; i++) { if ((used & 1 << i) != 0) continue; float near = 1e9f; foreach (var b in Run.Bodies) if (b.Standing) near = Mathf.Min(near, PitNav.Flat(Mark("foe" + i) - b.Feet).magnitude); float off = Mathf.Abs(near - 10f); if (off < least) { least = off; best = i; } } used |= 1 << best; return " foe" + best; } /* ten meters from somebody: seen to arrive, and here soon */
            if (cramp == 1) { Foes("butterflies" + At()); if (again || crowd) Foes("butterflies" + At()); if (Hard || Run.Players > 2) Foes("butterflies" + At()); if (!again) { heard_ = false; Slam("BUTTERFLIES", "SWAT THEM. SHAKE THEM OFF", false); Tale("r_f5_11_flies"); Goal("SWAT THE BUTTERFLIES"); } return true; }
            Foes("hungerpang" + At()); if (again) Foes("butterflies" + At()); if (crowd || Hard) Foes("hungerpang" + At()); if (!again) { Slam("HUNGER PANG", "HIT THE GONG BEFORE HE DOES", false); Tale("r_f5_11_pang"); Goal("HIT HIM: DRUMSTICK UP"); } return true;
        }

        // ---------------------------------------------------------------- the way home

        const float RideFor = 40f;
        IEnumerator TheRide()
        {
            Tell("veil", 100, 1, new Vector3(.1f, 0f, 0f)); int to = Index("ride"); if (!Inside(to)) Tell("move", to, 1); yield return Enter("ride"); Unflood(); Give(PitPowers.None); Heat(0f); Dim(.5f, .1f); Stand("whale", "whale", Seat_, 0f); Tell("base", 0, 0, Vector3.zero, "whale|ride"); Tell("seat", 1); Goal(""); yield return .6f; Cue("ride", true); Tell("ride", 1); Dim(1f, 16f); /* the sun comes up */ Tell("veil", 0, 1, new Vector3(2.4f, 0f, 0f)); yield return 2.5f; Slam("SUNRISE", "SIT BACK. HE KNOWS THE WAY"); Say("r_f5_12_ride"); yield return 9f; Say("r_f5_12_band"); yield return 9f; Slam("THE LOW END", "THE SONG HAS ITS BASS BACK"); yield return 10f; for (int i = 1; i <= 4; i++) { Tell("crowd", i); yield return 1.1f; } yield return 5f; Tell("fireworks");
            // Home. The button ends the evening, as every evening.
            Cue("song:end", true); Goal("HIT THE RED BUTTON"); Say("r_f5_12_button"); var at = Button; var button = Run.Spawn("lamp_red", at, 180f, 0, RoomNow, 1f, false); if (Run.Quiet || PitTest.Driving) { yield return 8f; if (button != null && !button.Dead) Run.Kill(button, -1, Vector3.zero); } yield return Until(() => button == null || button.Dead, 90f); Sting("win", 3f); Slam("DEEP CUTS", "BIG WALTER SAYS THANKS"); Tell("fireworks"); yield return 6f;
        }
    }
}
#endif
