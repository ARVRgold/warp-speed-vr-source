#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor3(Dictionary<string, Func<PitScript>> table) { table["dead-air"] = () => new Floors.DeadAir(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 3, DEAD AIR: the label that owns silence. A scanner takes everything you have, the office agrees with itself, the dolls come when you look away, and at the bottom four sleeping amplifiers are waiting for you.
    /// Sound is the story: it gets quieter from room to room until room 12 has none at all; the boss gives it back part by part; the last fight is the whole song.
    /// This file tells the story (host); DeadAirShow.cs does what every machine sees and feels by itself.
    /// </summary>
    internal sealed partial class DeadAir : PitScript
    {
        internal override string Slug { get { return "dead-air"; } } internal override string Tunes { get { return Slug; } } internal override string Song { get { return "take-it-back"; } } internal override string Title { get { return "DEAD AIR"; } } internal override int Number { get { return 3; } } internal override float ParMinutes { get { return 15f; } }
        internal override string[] Cast { get { return new[] { "yesman", "staplegator", "copycat", "groupie", "spindoctor", "talkinghead", "tapeworm", "loanshark", "boybanned", "mrtick", "subwoofer", "bouncer", "levels", "ghostwriter", "cease", "desist", "hush", "bighush" }; } }
        internal override string[] Things { get { return new[] { "scanner", "amp", "pendulum", "mirrorball", "disc", "micstand", "door_glass", "paperplane", "staple", "needle", "tapeball", "pointbeam", "equalizer", "legalpaper" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "reception", Reception), B("02", "open plan", OpenPlan), B("03", "showroom", Showroom), B("04", "glass bridge", Bridge), B("05", "server row", ServerRow), B("06", "tape vault", TapeVault), B("07", "tank floor", TankFloor), B("08", "studio b", StudioB), B("09", "clockwork", Clockwork), B("10", "mixing desk", MixingDesk), B("10", "the bouncer", ListedOnly), B("11", "legal", Legal), B("12", "the mute", TheMute), B("13", "mister hush", Anechoic), B("14", "the sky", Sky) };
        }

        // ---------------------------------------------------------------- what every room needs

        int last = -1, tries; readonly HashSet<string> picked = new HashSet<string>(); bool Again { get { return tries > 0; } }
        protected override void Fresh(int room) { base.Fresh(room); if (At == last) tries++; else tries = 0; last = At; Errand = null; Clean(); }
        /// <summary>The first line of a beat: in, saved, and a little help for whoever fell here twice.</summary>
        IEnumerator Come(string room, string cue, string goal, string help) { if (At != last) { tries = 0; foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); } last = At; yield return Enter(room); Fetch(room); Errand = null; Cue(cue); Goal(goal); if (tries >= 2) { Give("tape", help); Give("soda", help); } }
        /// <summary>Whoever went in and stepped out again while the door was closing would stand outside for the rest of the floor.</summary>
        void Fetch(string room) { int i = Index(room); if (Inside(i)) return; Debug.Log("PIT brought in to " + room + " by the script"); Tell("move", i, 1); }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        void Supply(string what, string mark) { if (!Run.Items.Waiting(what)) Give(what, mark); }
        internal override void Found(string what) { if (what == "pick") { if (!picked.Add(Here)) return; Say("r_pick"); } base.Found(what); }
        void HidePick() { if (!picked.Contains(Here)) Give("pick", "pick"); }
        int More(int n) { return Mathf.RoundToInt(n * (1f + .3f * (Run.Players - 1))); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }

        // ---------------------------------------------------------------- 01 to 03: the office, still polite

        IEnumerator Reception()
        {
            Tell("room", Index("01")); Cue("quiet"); Heat(0f); Goal("WALK THROUGH THE GATE"); Stand("scanner", "scanner", Mark("scanner"), MarkYaw("scanner")); Tell("scan", 1); var clerk = Foe("yesman", "foe1"); if (clerk != null) ((YesMan)clerk.Brain).Greets = true;
            Tale("h_f3_01_feet"); Errand = Mark("nook"); float gate = Mark("scanner").z; yield return Gathered(b => b.Feet.z > gate + .5f, 90f); yield return 1f; Tale("r_f3_01_office"); Goal("{grip}: TAKE THE RECORDS"); yield return 2.4f;
            yield return Present("records", "nook", "r_f3_01_records"); Errand = null; Heat(-1f); Cue("crawl"); Goal("{trigger}, SWING, LET GO"); Sting("sting"); if (clerk != null) ((YesMan)clerk.Brain).Greets = false; Foe("yesman", "foe2"); yield return Beaten(); yield return 1f;
            Goal("KNOCK THEIR HEADS OFF"); Foes("yesman foe3", "yesman foe4"); yield return 3.5f; Foes("yesman foe5", "yesman foe6 soda", "yesman foe2"); yield return Beaten(); yield return Breath(1.5f); Goal("GO ON");
        }

        IEnumerator OpenPlan()
        {
            yield return Come("02", "crawl2", "LISTEN FOR THE CLICKS", "item1"); HidePick(); Heat(.1f); var cat = Foe("copycat", "copier", 0, 1f, null, false); if (cat != null) ((CopyCat)cat.Brain).Sleeps = true;
            Tale("r_f3_02_stapler"); yield return 1.2f; Foe("staplegator", "foe1"); yield return Beaten(1); yield return Arm(Pull("ump", "mk18", "tec9"), "item1", Again ? null : "r_f3_02_gun", "{grip}: TAKE THE GUN"); Heat(-1f); yield return .6f; Goal("BEAT THE OFFICE"); Foes("staplegator foe2", "staplegator foe3"); yield return 1.5f; Foe("yesman", "foe4"); Foe("yesman", "foe5"); yield return Beaten(2); Supply("soda", "item2"); Supply("ammo", "item3");
            // The copier in the middle of the room was never a copier.
            Sting("sting"); if (cat != null) ((CopyCat)cat.Brain).Sleeps = false; Tale("r_f3_02_cat"); Goal("HIT THE CAT IN WARM LIGHT"); yield return 4.5f; Foes("staplegator foe6", "staplegator foe7 tape"); yield return Beaten(); yield return Breath(1.8f, "soda", "item3"); Goal("GO ON");
        }

        IEnumerator Showroom()
        {
            // Nearly no music, eight dolls; seven of them would like to be near you.
            yield return Come("03", "showroom", "KEEP LOOKING AT THEM", "start1"); Heat(0f); for (int i = 1; i <= 8; i++) { var f = Foe("groupie", "doll" + i, 0, 1f, null, false); if (f != null) ((Groupie)f.Brain).Doll = i == 5; }
            Tale("h_f3_03_audience"); yield return .5f; Tale("r_f3_03_dolls"); Errand = null; float began = Run.Clock, next = began + 1.4f;
            // Half a minute on show. The tubes give up now and then; in the dark nobody looks, so all of them come. Records break them, but in the dark somebody puts them together again; eyes stop them; running helps nobody: the door opens after the act.
            while (Run.Clock - began < 27f)
            {
                if (Run.Clock < next) { yield return null; continue; }
                Tell("blink", 1); yield return Warn; Mend(5); Night(true); yield return Unlit; Night(false); Tell("blink", 0); next = Run.Clock + 2.6f;
            }
            // They clap after all. Then they fall over, all of them.
            Sting("clear"); Goal("TAKE A BOW"); foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g != null) g.Clap = true; } yield return Beaten(0, 6f); foreach (var f in Run.Foes.ToArray()) Run.Kill(f, -1, Vector3.zero); yield return 1f; Goal("GO ON");
        }

        int Movers() { int n = 0; foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g != null && !f.Dead && !g.Doll) n++; } return n; }
        /// <summary>In the dark the broken ones stand up again, on the marks farthest from everybody.</summary>
        void Mend(int most)
        {
            for (int n = Movers(); n < most; n++) { int best = 0; float far = 4f; for (int i = 1; i <= 8; i++) { if (i == 5) continue; var at = Mark("doll" + i); float near = 99f; foreach (var b in Run.Bodies) if (b.Standing) near = Mathf.Min(near, PitNav.Flat(b.Feet - at).magnitude); foreach (var f in Run.Foes) if (!f.Dead && PitNav.Flat(f.Pos - at).magnitude < 1f) near = 0f; if (near > far) { far = near; best = i; } } if (best == 0) return; Foe("groupie", "doll" + best, 0, 1f, null, false); }
        }
        void Night(bool on) { foreach (var f in Run.Foes) { var g = f.Brain as Groupie; if (g != null) g.Dark = on; } }

        // ---------------------------------------------------------------- 04 to 06: the machine

        IEnumerator Bridge()
        {
            yield return Come("04", "crawl2", "{grip}: TAKE THE GUN", "item1"); Tale("h_f3_04_machine"); yield return Present("gun:vec", "nook", null); Tale("r_f3_04_bridge"); Cue("fight2"); Goal("SHOOT THE DOCTOR FIRST"); Foe("spindoctor", "high1"); Foes("yesman foe1", "yesman foe2", "yesman foe3"); yield return Beaten(1); yield return Beaten(0, 8f); Supply("ammo", "item1"); yield return 1f;
            Foe("spindoctor", "high2"); Foe("spindoctor", "high3"); Foes("yesman foe2", "staplegator foe4", "yesman foe5 soda"); yield return Beaten(2, 25f); yield return Beaten(); yield return Breath(1.8f, "soda", "item2"); Goal("GO ON");
        }

        IEnumerator ServerRow()
        {
            yield return Come("05", "crawl", "HIGH: DUCK. LOW: {jump}", "item1"); Tale("r_f3_05_lasers"); Supply("ammo", "item1"); Foe("talkinghead", "head1"); yield return Beaten(); Supply("soda", "item2"); yield return 1f; Cue("fight1"); Tale("r_f3_05_gun"); Goal("SHOOT THE NEWS"); Foe("talkinghead", "head2"); yield return 1.4f; Foe("talkinghead", "head3"); yield return Beaten(); yield return Breath(1.5f, "ammo", "item3"); Goal("GO ON");
        }

        IEnumerator TapeVault()
        {
            yield return Come("06", "quiet", "{grip}: TAKE THE GLOVES", "item1"); HidePick(); Dim(.9f, .5f); Tale("h_f3_06_vault"); yield return Present("theremin", "nook", "r_f3_06_gloves"); NoGuns("DO NOT SHOOT THE TAPES", "GLOVES ONLY"); Cue("crawl2"); Goal("LOOK UP"); Foe("tapeworm", "high1"); yield return Beaten(); Tale("r_f3_06_close"); yield return 1f; Supply("soda", "item2"); Supply("ammo", "item1");
            Foe("tapeworm", "high2"); yield return Until(() => Run.Alive == 0, Run.Level.Melee > 1 ? 4f : 10f); Foe("tapeworm", "high3"); yield return 3f; Foe("copycat", "foe1"); yield return Beaten(1); Supply("ammo", "item3"); Foe("tapeworm", "high4"); Foe("spindoctor", "high5"); if (Run.Level.Melee > 1) { yield return 2.5f; Foe("tapeworm", "high2"); } yield return Beaten(); yield return Breath(1.8f, "tape", "item3"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 07 to 09: teeth, teeth and a clock

        IEnumerator TankFloor()
        {
            yield return Come("07", "crawl", "WATCH THE FLOOR", "item1"); yield return Arm(Pull("drum12", "m1014", "pump12"), "start1", Again ? null : "r_f3_07_gun", "{grip}: TAKE THE SHOTGUN"); yield return .6f; Foe("loanshark", "foe1", 0, .8f); Tale("r_f3_07_shark"); yield return 2f; Cue("fight2"); Goal("{jump}: GET ON A DESK"); yield return Beaten(); Supply("soda", "item1"); Supply("ammo", "item2"); yield return 1.6f;
            Goal("STAY ON THE DESKS"); Foe("loanshark", "foe2", 0, .55f); yield return 1.2f; Foe("loanshark", "foe4", 0, .55f); if (Run.Players > 2) Foe("loanshark", "foe3", 0, .55f); yield return Beaten(); yield return Breath(1.8f, "tape", "item3"); Goal("GO ON");
        }

        IEnumerator StudioB()
        {
            yield return Come("08", "quiet", "{grip}: TAKE THE GUN", "item1"); Stand("ball", "mirrorball", Mark("ball"), 0f); Tale("h_f3_08_boys"); yield return Present("gun:p90", "nook", null); Tell("disco", 1); Cue("dance"); Goal("SHOOT THE SINGERS"); for (int i = 1; i <= 4; i++) Foe("boybanned", "band" + i, i); Tale("b_boybanned_in"); yield return 3f; Tale("r_f3_08_band");
            yield return Until(() => Count("boybanned") == 0 || Lying() > 0, 60f); Slam("ALL FOUR TOGETHER", "WITHIN SIX SECONDS"); Goal("ALL FOUR TOGETHER"); Tale("b_boybanned_taunt_1"); Supply("soda", "item2"); yield return Until(() => Count("boybanned") == 0, 45f); if (Count("boybanned") > 0) { Say("b_boybanned_taunt_2"); Supply("ammo", "item3"); Supply("tape", "item1"); } yield return Beaten(); Tell("disco", 0); Say("b_boybanned_die"); yield return Breath(2.2f, "ammo", "item3"); Goal("GO ON");
        }
        int Lying() { int n = 0; foreach (var f in Run.Foes) { var b = f.Brain as BoyBanned; if (b != null && !f.Dead && !b.Up) n++; } return n; }

        IEnumerator Clockwork()
        {
            yield return Come("09", "clock", "GO BETWEEN THE BEATS", "item1"); for (int i = 1; i <= 3; i++) Stand("pend" + i, "pendulum", Mark("pend" + i), MarkYaw("pend" + i)); Tell("pend", 1); Tale("h_f3_09_clock"); Give("gun:katana", "nook", true); float hall = Mark("item1").x; Errand = Mark("item1"); yield return Gathered(b => b.Feet.x > hall - 1f, 90f); Errand = null; yield return Arm("gun:magnum", "item1", Again ? null : "r_f3_09_gun", "{grip}: TAKE THE REVOLVER");
            Tale("r_f3_09_clock"); Goal("DODGE ON FOUR, THEN HIT"); var tick = Foe("mrtick", "tick1"); yield return Beaten(tick, .5f); if (tick != null && !tick.Dead) { Supply("soda", "item1"); Goal("DODGE TWICE, THEN HIT"); } yield return Beaten(); Tell("pend", 0); yield return Breath(2.2f, "soda", "item2"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 10: the arena

        IEnumerator MixingDesk()
        {
            yield return Come("10", "crawl2", "{grip}: TAKE THE MICROPHONE", "item1"); HidePick(); Supply("soda", "item2"); yield return Present("micdrop", "nook", "r_f3_10_mic"); Cue("arena"); Goal("FOLLOW THE WAVE"); for (int i = 1; i <= 5; i++) Foe("levels", "bar" + i, i); yield return 4f; Foes("yesman foe1", "yesman foe2"); yield return Together(Until(() => Count("levels") <= 2, 15f), Trickle("yesman", "foe1 foe6 foe7", 3, 3, 5f, "soda", 3)); yield return Until(() => Count("yesman") <= 1, 15f); Supply("ammo", "item1"); Supply("soda", "item2"); yield return 1f;
            // The shutter goes up; it breathes in.
            Sting("sting"); Noise("door_open", Mark("gate1"), 1f); Tale("r_f3_10_dog"); Goal("HIT ITS OPEN CHEST"); var dog = Foe("subwoofer", "gate1"); yield return Beaten(dog, .3f); Noise("door_open", Mark("gate4"), 1f); Foe("subwoofer", "gate4", 0, .6f); Foe("staplegator", "foe4"); yield return Until(() => Count("subwoofer") + Count("staplegator") == 0, 45f); yield return 1f;
            // The desk goes dark: what is left of the bars drops into the floor.
            Sting("clear"); foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); yield return 2.5f;
        }
        /// <summary>The second half of the arena, with a checkpoint of its own.</summary>
        /// <summary>His door eats bullets: there are always some more, and something to drink.</summary>
        IEnumerator Feed(PitFoe f, float share) { float help = 12f; for (float t = 0f; f != null && !f.Dead && f.Share > share; t += Dt) { if (t > help) { help = t + 20f; Supply("ammo", "item2"); if (t > 30f) Supply("soda", "item4"); } yield return null; } }
        IEnumerator ListedOnly()
        {
            yield return Come("10", "arena", "WATCH THE GATE", "item1"); Supply("tape", "item1"); Supply("soda", "item3"); yield return Arm(Pull("m60", "drum45"), "item2", Again ? null : "r_f3_10_gun", "{grip}: TAKE THE BIG GUN"); yield return 1f; Noise("door_open", Mark("gate2"), 1f); Goal("GET BEHIND HIM"); Sting("sting"); var big = Foe("bouncer", "gate2"); yield return Feed(big, .5f); Supply("soda", "item4"); Foe("talkinghead", "high1", 0, .7f); yield return Feed(big, 0f); Supply("ammo", "item2");
            // The office sends whoever is left.
            Sting("sting"); Goal("BEAT THEM ALL"); Foes("spindoctor foe1", "staplegator foe2", "copycat foe3"); yield return Until(() => Run.Alive <= 2, 25f); Foe("staplegator", "foe6", 0, 1f, "soda"); yield return Beaten(); yield return Breath(3f, "soda", "item1"); Supply("ammo", "item2"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 11 and 12: the law, and then nothing

        IEnumerator Legal()
        {
            yield return Come("11", "quiet", "{grip}: TAKE GUN AND BLADE", "item3"); Give(Pull("p90", "fal", "akm"), "item1", true); Give("gun:katana", "item2", true); Tale("h_f3_11_lawyers"); yield return 3f; Tale("b_cease_in"); yield return 1.4f; Tale("b_desist_in"); Cue("mini"); var blue = Foe("cease", "cease"); var red = Foe("desist", "desist"); yield return 1.6f; Say("r_f3_11_legal"); Goal("BLADES: BLUE. GUNS: RED.");
            int said = 0; float next = 14f, help = 26f; for (float t = 0f; Run.Alive > 0; t += Dt)
            {
                if (t > next) { next = t + 17f; string who = said % 2 == 0 && blue != null && !blue.Dead || red == null || red.Dead ? "b_cease_" : "b_desist_"; Say(who + (said < 2 ? "taunt_1" : said < 4 ? "taunt_2" : "hurt")); said++; } if (t > help) { help = t + 26f; Supply(said % 2 == 0 ? "soda" : "tape", said % 4 < 2 ? "item3" : "item4"); Supply("ammo", "item1"); }
                if (blue != null && blue.Dead) { Say("b_cease_die"); blue = null; } if (red != null && red.Dead) { Say("b_desist_die"); red = null; } yield return null;
            }
            yield return Breath(3f, "soda", "item3"); Goal("GO ON");
        }

        IEnumerator TheMute()
        {
            yield return Come("12", "off", "", "item1"); Tale("h_f3_12_nothing"); yield return Again ? .5f : 4.2f; Tale("r_f3_12_mute"); yield return Again ? .5f : 3.4f; Noise("silence_in", Mark("start1"), 1f); yield return .8f;
            // From here to the end of the corridor: not one sound. A lamp shows where to go, your hands feel where they are.
            Tell("hush", 1, 1); Tell("mute", 1); Goal("FOLLOW THE LAMPS"); int lamps = Marks("lamp"); Tell("lamp", 1); Errand = Mark("lamp2"); yield return 1.5f; Foe("ghostwriter", "ghost1", 0, .8f); yield return Lit(2); yield return Beaten(); Tell("lamp", 3); Supply("soda", "item1"); yield return Lit(3); Foe("ghostwriter", "ghost2"); yield return 2f; Foe("ghostwriter", "ghost3", 0, .8f); Tell("lamp", 4); yield return Beaten(); Supply("tape", "item2"); Tell("lamp", 5); yield return Lit(5); Foe("ghostwriter", "ghost4"); Foe("ghostwriter", "ghost5"); yield return Beaten(); Tell("lamp", lamps); yield return Lit(lamps); Errand = null;
            Tell("mute", 0); Tell("hush", 0, 0); Noise("silence_out", Mark("exit"), 1f); Sting("clear"); yield return 1.5f; Supply("soda", "item3"); Supply("ammo", "item2"); Goal("GO ON");
        }
        /// <summary>Until somebody stands under that lamp.</summary>
        IEnumerator Lit(int lamp) { Tell("lamp", lamp); var at = Mark("lamp" + lamp); Errand = Run.OnFloor(at + Vector3.down); yield return Until(() => Some(b => PitNav.Flat(b.Feet - at).magnitude < 2.4f), 30f); }

        // ---------------------------------------------------------------- 13: MISTER HUSH

        internal readonly bool[] Awake = new bool[4]; int awake; float[] warm = new float[4]; readonly bool[] kept = new bool[4];
        IEnumerator Anechoic()
        {
            yield return Come("13", "off", "", "item1"); for (int i = 1; i <= 4; i++) Stand("amp" + i, "amp", Mark("amp" + i), MarkYaw("amp" + i)); Tell("amps", 0); Give("ammo", "item1"); var boss = Foe("hush", "boss"); var him = boss == null ? null : (Hush)boss.Brain; if (him != null) him.Amps = 0;
            // What you have woken stays awake, and what you took from him stays taken: whoever falls here goes on where it was.
            if (!Again) for (int i = 0; i < 4; i++) kept[i] = false; else if (him != null) { for (int i = 0; i < 4; i++) if (kept[i]) { awake++; Tell("amp", i, awake); yield return .25f; } him.Amps = awake; if (awake > 0) { boss.Hp = boss.Most * (awake >= 4 ? .25f : 1f - awake * .25f); Play((1 << awake) - 1, null); } }
            Tale("h_f3_13_us"); yield return Again ? .8f : 3f; Tale("h_f3_13_plan"); yield return Again ? .5f : 4f; if (awake < 4) yield return Arm(Pull("rfb", "cx4", "mp5"), "start1", Again ? null : "r_f3_13_gun", "{grip}: TAKE THE GUN", 14f); Say("r_f3_13_amps"); Goal(awake >= 4 ? "FINISH IT" : "STAND BY AN AMP"); int helped = awake; float next = 30f, t = 0f, cold = 0f;
            while (boss != null && !boss.Dead)
            {
                t += Dt; if (him.Kneels) cold = t + 4f; /* he has just got up: for a moment nothing hums */ for (int i = 0; i < 4; i++)
                {
                    if (Awake[i] || t < cold) continue; var at = Mark("amp" + (i + 1)); float near = 0f; foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - at).magnitude < 2.3f) near = 1f; warm[i] = Mathf.Clamp01(warm[i] + (near > 0f ? Dt / 4f : -Dt / 14f)); int show = Mathf.RoundToInt(warm[i] * 20f); if (show != shown[i]) Tell("warm", i, show);
                    if (warm[i] < 1f) continue; awake++; kept[i] = true; Tell("amp", i, awake); Play((1 << awake) - 1, awake == 1 ? "chorus" : null); him.Wake(awake); if (awake == 1) Say("h_f3_13_amp"); if (awake == 3) Say("h_f3_13_small"); Goal(awake < 4 ? "HE KNEELS: HIT HIM" : "FINISH IT"); break;
                }
                if (awake > 0 && awake < 4 && !him.Kneels && boss.Is(PitMood.Safe) && goalFor != awake) { goalFor = awake; Goal((4 - awake) + (awake == 3 ? " AMP LEFT" : " AMPS LEFT")); }
                if (awake > helped && !him.Kneels) { helped = awake; if (awake == 1) { Supply("soda", "item2"); } if (awake == 2) { Foes("yesman foe1", "yesman foe3"); Supply("ammo", "item3"); Supply("tape", "item4"); } if (awake == 3) { Foe("staplegator", "foe2"); Supply("soda", "item1"); } }
                if (t > next) { next = t + 24f; Supply("soda", awake % 2 == 0 ? "item4" : "item2"); Supply("ammo", awake % 2 == 0 ? "item1" : "item3"); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up); Goal(""); Tell("amps", -1); Play(0); Noise("silence_in", Mark("boss"), 1f); yield return 2.2f; Say("h_f3_13_suit"); Tell("roof", 1); yield return 4.5f;
        }
        int goalFor;

        // ---------------------------------------------------------------- 14: the whole song

        IEnumerator Sky()
        {
            Tell("move", Index("14")); yield return .1f; yield return Enter("14"); if (At != last) tries = 0; last = At; Cue("off"); Goal(""); Tell("sky", 1); for (int i = 1; i <= 8; i++) Stand(Disc[i], "disc", Mark(Disc[i]), MarkYaw(Disc[i])); Stand("mic", "micstand", Mark("mic"), MarkYaw("mic")); Wings(true); Forget(); Give("gun:vec", "item1", true); Give("gun:p90", "item2", true); Give("ammo", "item3"); Give("ammo", "item4"); var boss = Foe("bighush", "boss"); var big = boss == null ? null : boss.Brain as BigHush; if (big != null) big.Ease = 1f + .35f * Mathf.Clamp(tries - 1, 0, 4); /* from the third try on he takes more breath */ Say("h_f3_14_sky"); yield return 1.2f; int gifts = 0; float heard = 0f;
            // Who fell in the chorus goes on in the chorus: this is a party, not an exam.
            string from = "intro"; float at = 0f; if (Again) for (int i = 0; i < verses.Length; i++) if (reached > starts[i] + 4f) { from = verses[i]; at = starts[i]; } Play(15, from); if (at > 0f) { step = at >= 66f ? 3 : at >= 12f ? 1 : 0; gifts = Mathf.Max(0, (int)((at - 16f) / 14f)); if (boss != null) boss.Hp = boss.Most * BigHush.Should(at); Goal(step >= 3 ? "SHOOT HIM, KEEP MOVING" : "{jet}: FLY, SHOOT HIM"); } else { Say("r_f3_14_sky"); Goal("{grip}: TAKE A GUN"); } bool armed = at > 0f;
            while (boss != null && !boss.Dead)
            {
                float s = SongTime; if (s < 0f || s < heard - 20f) { if (heard > 100f) Run.Kill(boss, 0, Vector3.zero); yield return null; continue; } heard = reached = s; if (!armed && (Everybody("gun:vec") || Everybody("gun:p90") || s > 20f)) { armed = true; Goal("{jet}: FLY, SHOOT HIM"); } if (s > 12f && step < 1) step = 1; if (s > 60f && step < 2) { step = 2; Goal("INTO HIS MOUTH"); Say("h_f3_14_loud"); } if (s > 66f && step < 3) { step = 3; Goal("SHOOT HIM, KEEP MOVING"); } if (s > 114f && step < 4) { step = 4; Slam("LAST CHORUS", "EVERYTHING YOU HAVE"); Goal("SHOOT WITH ALL YOU HAVE"); } if (s > 137f && step < 5) { step = 5; Goal("FINISH HIM"); }
                if (s > 16f + gifts * 14f) { string perch = "perch" + (gifts * 5 % 6 + 1); Supply(gifts % 3 == 2 ? "tape" : "soda", perch); Supply("ammo", "item" + (3 + gifts % 2)); gifts++; } yield return null;
            }
            // The last chord; he falls; and then you hear them.
            Tell("fall", 1); Cue("song:end", true); Goal(""); Say("h_f3_14_end"); yield return 5.5f; Wings(false); Tell("crowd", 1); Tell("move", Index("14")); yield return 1.4f; Say("r_f3_14_crowd"); Slam("TAKE IT BACK", "THE SONG IS YOURS"); yield return 5f; Say("r_f3_14_bye"); yield return 6f;
        }
        int step; float reached; static readonly string[] verses = { "verse", "chorus", "riff", "verse2", "chorus2", "bridge", "build", "last chorus" }; static readonly float[] starts = { 12f, 36f, 60f, 66f, 78f, 90f, 102f, 114f };
    }
}
#endif
