#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.Speed.Pit.Brains;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor2(Dictionary<string, Func<PitScript>> table)
        {
            table["death-by-catering"] = () => new Floors.DeathByCatering();
#if UNITY_EDITOR
            table["dbc-gray"] = () => new Floors.CateringGray();
#endif
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>
    /// Floor 2, DEATH BY CATERING: in through the staff door with empty hands, along everything a kitchen can throw, to an octopus who sits on your bass.
    /// Every room asks one question; the lane log and floors/death-by-catering-marks.md say which mark is what.
    /// </summary>
    internal partial class DeathByCatering : PitScript
    {
        internal override string Slug { get { return "death-by-catering"; } } internal override string Title { get { return "DEATH BY CATERING"; } } internal override int Number { get { return 2; } } internal override float ParMinutes { get { return 14f; } }
        internal override string[] Cast { get { return new[] { "coatcheck", "sunnyside", "popper", "knifeblock", "hotdog", "icescream", "icecube", "coldsnap", "nigiri", "wokstar", "calamari", "tentacle", "silverservice", "discjockey", "colonelkernel", "kernel", "pinch", "hothead", "wobble", "smoothie", "cordonbleugh", "cb_arm_a", "cb_arm_b", "cb_arm_c", "cb_arm_d", "cb_arm" }; } }
        internal override string[] Things { get { return new[] { "shutter", "table_round", "chandelier", "gong", "burner", "bell", "bass", "plate", "toast", "knife", "scoop", "pudding", "slice", "olive", "popcorn", "inkblob", "fruit", "wok", "meatball" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "staff entrance", StaffEntrance), B("02", "hatches", Hatches), B("03", "the pass", ThePass), B("04", "meat locker", MeatLocker), B("05", "walk-in", WalkIn), B("06", "sushi line", SushiLine), B("07", "the dojo", Dojo), B("08", "dish pit", DishPit), B("09", "dining hall", DiningHall), B("10", "dumbwaiter", Dumbwaiter), B("11", "hot line", HotLine), B("12", "prep lab", PrepLab), B("13", "the pot", ThePot) };
        }

        // ---------------------------------------------------------------- what every room needs

        int last = -1, tries; readonly HashSet<string> picked = new HashSet<string>(); bool Again { get { return tries > 0; } }
        protected override void Fresh(int room) { base.Fresh(room); tries = room == last ? tries + 1 : last < 0 ? 0 : 1; last = room; Errand = null; Clean(); }
        /// <summary>In, saved, music, goal; and something to drink for whoever has fallen here twice.</summary>
        IEnumerator Come(string room, string cue, string goal, string help) { bool here = Again && RoomNow == Index(room); yield return Enter(room); if (!here) tries = 0; last = RoomNow; Errand = null; Cue(cue); Goal(goal); if (tries >= 2) { Give("tape", help); Give("soda", help); } }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Give(gift, mark); yield return seconds; }
        /// <summary>Nobody is taken along into the next room: whoever is left when the wait runs out is knocked out.</summary>
        new IEnumerator Beaten(int left = 0, float most = 240f) { yield return base.Beaten(left, most); if (left == 0 && most > 200f && Run.Alive > 0) foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up * 2f); }
        void Tale(string line) { if (!Again) Say(line); }
        internal override void Found(string what) { if (what == "pick") { if (!picked.Add(Here)) return; Say("r_pick"); } base.Found(what); }
        void HidePick() { if (!picked.Contains(Here) && HasMark("pick")) Give("pick", "pick"); }
        /// <summary>Saved in the middle of a room. Whoever joins the crawl is let in at this word and has not heard what stands here: so it is said once more.</summary>
        void Save(Action furniture) { Tell("check", At); if (Run.Players > 1 || Run.Net != null) furniture(); }
        void SushiThings() { Tell("belts", 1); Stand("gong", "gong", Mark("gong"), MarkYaw("gong")); }
        void DinnerThings() { for (int i = 1; i <= Marks("table"); i++) Stand("table" + i, "table_round", Mark("table" + i), 0f); Tell("tables", 1); Stand("chandelier", "chandelier", Mark("chandelier"), 0f); }
        void HotThings() { for (int i = 1; i <= Marks("burner"); i++) Stand("burner" + i, "burner", Mark("burner" + i), 0f); Tell("burn", 1); }
        void Supply(string what, string mark) { if (!Run.Items.Waiting(what)) Give(what, mark); }
        bool Near(Vector3 at, float reach) { foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - at).magnitude < reach) return true; return false; }
        int More(int n) { return Mathf.RoundToInt(n * (1f + .3f * (Run.Players - 1))); }
        int Count(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Until somebody has come within reach of a mark. The way there is the errand.</summary>
        IEnumerator Reached(string mark, float reach = 3f, float most = 60f) { var at = mark.StartsWith("hatch", StringComparison.Ordinal) ? Floorward(mark) : Run.OnFloor(Mark(mark) + Vector3.up * .3f); Errand = at; for (float t = 0f; t < most && !Near(at, reach); t += Dt) yield return null; Errand = null; }
        /// <summary>A new order: the bell, the ticket, the foes.</summary>
        void Order(string goal) { Noise("counter_bell", Mark("bell")); Act("bell", "hit", false); Goal(goal); }

        // ---------------------------------------------------------------- 01 STAFF ENTRANCE: everything you have is taken, and a pan is given

        /// <summary>Not on EASY: the first rooms were empty too soon for somebody who shoots well (playtest of Dec 24: nothing lost in rooms 1 to 6).</summary>
        bool Full { get { return Run.Level.Melee > 1; } }
        IEnumerator StaffEntrance()
        {
            Tell("room", Index("01")); Cue("quiet"); Heat(0f); Tell("clerk", MarkYawInt("clerk"), 0, Mark("clerk")); yield return .3f; if (!Again) { Say("h_f2_01_hungry"); yield return 2.6f; }
            Goal("HAND IN YOUR WEAPONS"); Tell("strip"); yield return Again ? .6f : 2.4f; Goal("{grip}: TAKE THE PAN"); yield return Present("pan", "nook", "r_f2_01_pan"); Tell("check", At); yield return .8f;
            // One egg alone, so that everybody has seen what it wants: your face.
            Cue("crawl"); Goal("BAT THE EGG"); Heat(-1f); Foe("sunnyside", "stove2"); yield return Beaten(0, 60f); Tale("r_f2_01_kitchen"); yield return 1.6f;
            Goal("BAT ALL THE EGGS"); Foe("sunnyside", "stove1"); yield return .7f; Foe("sunnyside", "stove4"); yield return .9f; Foe("sunnyside", "stove3"); yield return Beaten(1);
            yield return Trickle("sunnyside", "stove1 stove2 stove3 stove4", Full ? 8 : 6, Full ? 5 : 4, Full ? .6f : .8f); yield return Beaten(); yield return Breath(1.2f, "soda", "item1"); Goal("INTO THE KITCHEN");
        }
        int MarkYawInt(string mark) { return Mathf.RoundToInt(MarkYaw(mark)); }

        // ---------------------------------------------------------------- 02 SERVING HATCHES: a click, then toast

        IEnumerator Hatches()
        {
            yield return Come("02", "crawl", "BAT THE TOAST", "start1"); Tale("r_f2_02_toast"); Foe("popper", "hatch1", 1); yield return Reached("hatch1", 6.5f, 20f); Errand = Floorward("hatch1"); yield return Beaten();
            Foe("popper", "hatch2", 1); Errand = Floorward("hatch2"); yield return Beaten(); yield return Arm(Pull("px4", "1911", "hand50", "mp9"), "item3", Again ? null : "r_f2_02_gun", "{grip}: TAKE THE GUN"); Goal("SHOOT THE TOASTERS"); Foe("popper", "hatch3", 1); yield return .9f; Foe("popper", "hatch4", 1); Errand = Floorward("hatch3"); yield return Beaten();
            Give("soda", "item2"); Give("ammo", "item1"); Foe("popper", "hatch5", 1); yield return .7f; Foe("popper", "hatch6", 1); Errand = Floorward("hatch5"); yield return Beaten(1); Foes("sunnyside foe2", "sunnyside foe3"); if (Full) { yield return .8f; Foe("popper", "hatch4", 1); } Errand = null; yield return Beaten(); yield return Breath(.8f); Goal("THROUGH THE DOOR");
        }
        Vector3 Floorward(string mark) { var at = Mark(mark); int n = Run.Floor.Nav.Nearest(Run.OnFloor(at + Quaternion.Euler(0, MarkYaw(mark), 0) * Vector3.forward * 1.6f), 2.5f); return n < 0 ? at : Run.Floor.Nav.Place(n); }

        // ---------------------------------------------------------------- 03 THE PASS: every order is a fight

        IEnumerator ThePass()
        {
            yield return Come("03", "fight1", "BEAT EVERY ORDER", "item3"); Stand("bell", "bell", Mark("bell"), 180f); HidePick(); yield return .8f; Order("ORDER UP: ONE BLOCK"); Tale("r_f2_03_knives"); Foe("knifeblock", "foe1"); yield return Beaten(); yield return 1f;
            Goal("{grip}: TAKE THE CLEAVER"); yield return Present("cleaver", "nook", "r_f2_03_cleaver"); yield return .6f;
            Order("ORDER UP: TWO, WITH EGGS"); Foes("knifeblock foe2", "popper foe3"); yield return 1.5f; Foe("sunnyside", "chute1"); if (Full) { yield return .8f; Foe("sunnyside", "chute2"); } yield return Beaten(1); Give("soda", "item3"); Supply("ammo", "item2");
            Order("ORDER UP: EVERYTHING"); Foes("knifeblock foe1", "knifeblock foe4"); yield return Trickle("sunnyside", "chute1 chute2", Full ? 6 : 4, Full ? 3 : 2, Full ? 1.2f : 1.6f); yield return Beaten(); yield return Breath(1.5f, "tape", "item1"); Goal("NEXT ROOM");
        }

        // ---------------------------------------------------------------- 04 MEAT LOCKER: which sausage is a dog?

        IEnumerator MeatLocker()
        {
            yield return Come("04", "crawl2", "SHOOT HOT DOGS THAT MOVE", "start2"); Dim(.7f, 1.5f); Noise("steam", Mark("hang2"), .5f); yield return Arm(Pull("dt11", "drum12", "matadors"), "start2", Again ? null : "r_f2_04_gun", "{grip}: TAKE THE SHOTGUN"); Goal("SHOOT HOT DOGS THAT MOVE"); Tale("r_f2_04_dogs"); Foe("hotdog", "hang1", 2); Foe("hotdog", "hang3", 2); Foe("hotdog", "hang6", 2); if (Run.Players > 1) Foe("hotdog", "hang4", 2);
            yield return Reached("hang1", 3f, 25f); Errand = Run.OnFloor(Mark("foe1")); yield return Until(() => Run.Alive <= 3, 40f); Foe("icescream", "wall1", 1); Errand = Run.OnFloor(Mark("item2")); yield return Until(() => Count("icescream") == 0 && Run.Alive <= 2, 90f); Give("soda", "item2"); Supply("ammo", "item1");
            Foe("icescream", "wall2", 1); Errand = Run.OnFloor(Mark("foe2")); yield return Until(() => Run.Alive <= 1, 90f); if (Run.Players > 1) Foe("icescream", "wall4", 1); Foes("hotdog foe3"); if (Full) Foe("hotdog", "foe2"); Errand = Run.OnFloor(Mark("foe3")); yield return Beaten(); Errand = null; Dim(1f, 1.5f); yield return Breath(1f); Goal("INTO THE COLD");
        }

        // ---------------------------------------------------------------- 05 WALK-IN: a present in the ice, and somebody who minds

        float chill = 1f; // what was left of the fridge when everybody fell: it does not get all of it back
        IEnumerator WalkIn()
        {
            yield return Come("05", "quiet", "BREAK THE ICE", "item2"); Tell("rink", 0, 0, Run.OnFloor(Mark("block"))); var cold = Foe("coldsnap", "fridge", 1); if (!Again) chill = 1f; else if (cold != null) cold.Hp = cold.Most * Mathf.Min(1f, chill + .15f); float full = cold == null ? 0f : cold.Hp; var ice = Foe("icecube", "block", 2, 6f); Tale("h_f2_05_cold"); yield return Beaten(ice); Tell("sound", 100, 0, Mark("block"), "weak_ping");
            Goal("{grip}: TAKE THE GUN"); Heat(.1f); yield return .5f; Give("gun:uzis", "block", true); var snap = cold == null ? null : cold.Brain as ColdSnap; for (float t = 0f; t < 8f && !Everybody("gun:uzis"); t += Dt) { if (cold != null && cold.Hp < full) break; yield return null; }
            yield return .8f; Cue("fight2", true); Heat(-1f); Slam("COLD SNAP", "THE FRIDGE IS OPEN"); if (snap != null) snap.Called = true; Goal("SHOOT THE LAMP"); Tale("r_f2_05_fridge"); yield return Beaten(cold, .6f); chill = .6f; Give("ammo", "item1"); Foe("icescream", "foe3"); yield return Beaten(cold, .28f); chill = .28f; Give("soda", "item3"); Foes("icecube foe1", "icecube foe2"); yield return Beaten(); yield return Breath(1.5f, "tape", "item2"); Say("r_safe"); Goal("OUT OF THE COLD");
        }

        // ---------------------------------------------------------------- 06 SUSHI LINE: a corridor in time

        IEnumerator SushiLine()
        {
            yield return Come("06", "sushi", "{grip}: TAKE THE SWORD", "start2"); SushiThings(); Tale("r_f2_06_sushi"); Run.Items.Put("gun:katana", Floorward("nook"), MarkYaw("nook"), true); /* the mark itself is on the belt, over everybody's head */ yield return Until(() => Everybody("gun:katana"), 40f); Save(SushiThings); Goal("BLOCK, THEN CUT"); Foe("nigiri", "foe1"); Errand = Mark("foe1"); yield return Beaten();
            Errand = Mark("foe2"); yield return Until(() => Near(Mark("foe2"), 8f), 20f); Foes("nigiri foe2", "nigiri foe3"); yield return Beaten(); Give("soda", "item1");
            Errand = Mark("foe4"); Foe("popper", "toast1", 1); yield return .4f; Foe("popper", "toast2", 1); Foe("nigiri", "foe4"); yield return Beaten(); Give("soda", "item2"); Errand = Mark("foe5"); yield return Until(() => Near(Mark("foe5"), 9f), 20f);
            Foes("nigiri foe5", "nigiri foe6"); yield return Beaten(1); Foe("nigiri", "foe7"); yield return Beaten(); Errand = null; Act("gong", "hit", false); Noise("record_hit", Mark("gong")); yield return Breath(.8f); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 07 THE DOJO: a duel

        IEnumerator Dojo()
        {
            yield return Come("07", "quiet", "WAIT FOR THE COOK", "item2"); Heat(0f); NoGuns("DOJO RULES", "GUNS SLEEP AT THE DOOR"); yield return 2.2f; var wok = Foe("wokstar", "boss"); Say("b_wokstar_in"); yield return 1.6f; Slam("WOK STAR", "HE BRINGS HIS OWN KITCHEN"); Cue("mini", true); Heat(-1f); Tale("h_f2_07_bow"); Goal("BLOCK THREE CUTS"); yield return 4f; Tale("r_f2_07_wok");
            yield return Beaten(wok, .8f); Say("b_wokstar_taunt_1"); yield return Beaten(wok, .62f); Say("b_wokstar_hurt"); Give("soda", "item1"); yield return Beaten(wok, .32f); Say("b_wokstar_taunt_2"); Give("soda", "item3"); yield return Beaten(wok); Say("b_wokstar_die"); Slam("WELL CUT", ""); Give("ammo", "item1"); yield return Breath(2.4f, "tape", "item2"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 08 DISH PIT: arms in the drains, an eye in the sink

        IEnumerator DishPit()
        {
            yield return Come("08", "crawl2", "{grip}: TAKE THE SHOTGUN", "item1"); HidePick(); Noise("water_step", Mark("drain5")); yield return Present("gun:pump12", "nook", null); Tale("r_f2_08_drain"); Goal("SHOOT THE ARMS"); Cue("fight1"); Dim(.6f, 1.2f); Noise("lamp_out", Mark("sink1"));
            var eye = Foe("calamari", "sink1"); yield return Beaten(eye, .6f); Goal("SHOOT THE EYE"); Dim(.4f, .5f); Noise("lamp_out", Mark("sink2")); Give("ammo", "item2"); yield return Beaten(eye, .3f); Foes("sunnyside foe1", "sunnyside foe2"); Give("soda", "item3"); yield return Beaten(); Dim(1f, 1f); Noise("lamp_on", Mark("sink1")); yield return Breath(1.2f, "tape", "item1"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 09 DINING HALL: four courses

        int course; // eaten so far: whoever falls goes on with the next dish
        IEnumerator DiningHall()
        {
            yield return Come("09", "quiet", "{grip}: TAKE THE GUN", "item5"); if (!Again) course = 0; DinnerThings(); Tale("h_f2_09_dinner"); yield return Present("gun:mp5", "item1", null, 20f); Save(DinnerThings); Cue("arena");
            if (course < 1) { Slam("FIRST COURSE", "SOMETHING SILVER"); Tale("r_f2_09_dining"); Goal("WAIT FOR THE LID"); Foe("silverservice", "kitchen1"); yield return 5f; Foes("silverservice kitchen2", "sunnyside foe1"); yield return Beaten(1); course = 1; }
            if (course < 2) { Slam("SECOND COURSE", "SOMETHING ROUND"); Goal("DUCK THE SLICE"); Foes("discjockey foe2", "discjockey foe3", "popper foe9"); Supply("ammo", "item2"); yield return Beaten(1, 60f); course = 2; }
            if (course < 3) { Supply("soda", "item3"); Supply("ammo", "item1"); Slam("THIRD COURSE", "SOMETHING LOUD"); Say("b_colonelkernel_in"); var boss = Foe("colonelkernel", "foe8"); Goal("SHOOT THE COLONEL"); Tale("r_f2_09_corn"); yield return 7f; Foe("discjockey", "foe5"); Tell("crash", 0, 0, Mark("crash")); yield return 1.6f; Run.BlastFoes(Mark("crash") + Vector3.up * .4f, 3f, 320f, 6f, null); if (boss != null && !boss.Dead) Say("b_colonelkernel_taunt_2"); yield return Beaten(boss); Say("b_colonelkernel_die"); yield return Beaten(1); course = 3; }
            Slam("LAST COURSE", "SOMETHING BLUE"); Goal("GET BEHIND THE LOBSTER"); Supply("ammo", "item1"); Supply("soda", "item4"); Foe("pinch", "foe1", 0, .8f); Tale("r_f2_09_lobster"); yield return 4f; Foes("sunnyside foe2", "sunnyside foe3", "sunnyside kitchen1"); yield return Beaten(); Slam("THE BILL, PLEASE", ""); yield return Breath(2f, "tape", "item2"); Supply("soda", "item5"); Supply("ammo", "item1"); yield return 2f; Goal("TAKE THE LIFT");
        }

        // ---------------------------------------------------------------- 10 DUMBWAITER: four stops, four jokes

        IEnumerator Dumbwaiter()
        {
            yield return Come("10", "lift", "GOING DOWN", "item1"); Heat(0f); Tell("shutter", 0, 0, Mark("shutter")); Tale("r_f2_10_lift"); yield return Ride(2.2f);
            // One egg.
            Tell("shutter", 1, 0, Mark("shutter")); Foe("sunnyside", "stop1"); Goal("BEAT THE EGG"); yield return Beaten(); yield return .8f; Tell("shutter", 0, 0, Mark("shutter")); Tale("h_f2_10_lift"); yield return Ride(2.2f);
            // Forty kernels, a few at a time.
            Tell("shutter", 1, 0, Mark("shutter")); Heat(.8f); Goal("BEAT FORTY KERNELS"); yield return Trickle("kernel", "stop1 stop2 stop3 stop4", 40, 8, .16f); yield return Beaten(); Heat(0f); yield return .8f; Tell("shutter", 0, 0, Mark("shutter")); Give("soda", "item1"); Supply("ammo", "start2"); yield return Ride(2.2f);
            // A penguin. It looks at you. That is all.
            Tell("penguin", MarkYawInt("stop1"), 0, Mark("stop1")); Goal("WAVE AT THE PENGUIN"); Tell("shutter", 1, 0, Mark("shutter")); yield return 3.4f; Tell("shutter", 0, 0, Mark("shutter")); yield return .6f; Tell("penguin", 0, 1); Say("r_f2_10_penguin"); yield return Ride(2.6f);
            // A fire. No, thank you. Oh, it has legs.
            Tell("blaze", 0, 0, Mark("stop1")); Goal("SHOOT THE FIRE"); Tell("shutter", 1, 0, Mark("shutter")); yield return 1.6f; Heat(-1f); Foe("hothead", "stop4"); yield return Beaten(); yield return 1.4f; yield return Breath(.6f); Goal("GO ON");
        }
        IEnumerator Ride(float seconds) { Goal("GOING DOWN"); Noise("lift", Mark("start1"), .8f); yield return seconds; Noise("counter_bell", Mark("shutter")); yield return .5f; }

        // ---------------------------------------------------------------- 11 HOT LINE: flames keep time

        IEnumerator HotLine()
        {
            yield return Come("11", "fight2", "WALK BETWEEN THE BEATS", "start2"); Tale("r_f2_11_hot"); HotThings(); HidePick(); /* fire feeds him and bullets melt: a blade by the door for whoever has none */ Give("cleaver", "item3", true); if (Again) Goal("{trigger}, SWING, LET GO"); Foe("hothead", "foe1"); Errand = Run.OnFloor(Mark("foe1")); yield return Beaten(); yield return .4f;
            Goal("{grip}: TAKE THE HOT SAUCE"); yield return Present("hotsauce", "nook", "r_f2_11_sauce"); Save(HotThings); Goal("FOLLOW THE FLAMES"); Foes("popper foe2", "popper foe3"); Errand = Run.OnFloor(Mark("foe4")); yield return Beaten(1); Give("ammo", "item1"); Foes("sunnyside foe4", "sunnyside foe5"); if (Run.Players > 1) Foe("sunnyside", "foe6"); yield return Beaten();
            Goal("{trigger}: BURN THE JELLY"); Foe("wobble", "plug"); Tale("r_f2_11_jelly"); Errand = Run.OnFloor(Mark("plug")); yield return Beaten(); Give("soda", "item2"); Give("ammo", "item2"); yield return 1.2f; Goal("{wheel}: TAKE THE BLADE"); Foe("hothead", "foe6"); yield return Beaten(); Errand = null; yield return Breath(1f, "soda", "item1"); Goal("OUT OF THE HEAT");
        }

        // ---------------------------------------------------------------- 12 PREP LAB: two pulls against each other

        IEnumerator PrepLab()
        {
            yield return Come("12", "quiet", "GO INTO THE LAB", "item3"); Heat(0f); Tale("h_f2_12_night"); yield return Again ? .4f : 2.5f; yield return Arm(Pull("fal", "rfb", "akm"), "start1", Again ? null : "r_f2_12_gun", "{grip}: TAKE THE RIFLE"); Cue("fight2", true); Heat(-1f); Goal("SHOOT THE JAR"); Tale("r_f2_12_blender"); var a = Foe("smoothie", "smoothie1"); yield return Beaten(a, .55f); Supply("ammo", "item1"); Goal("STAY BETWEEN THEM"); var b = Foe("smoothie", "smoothie2");
            yield return 5f; Foes("icecube foe1", "icecube foe4"); yield return Until(() => Count("smoothie") < 2, 90f); Give("soda", "item2"); Foe("pinch", "foe1", 0, .6f); yield return Until(() => Count("smoothie") < 1, 90f); Goal("GET BEHIND IT"); yield return Beaten(); yield return Breath(2f, "tape", "item1"); Give("soda", "item3"); Give("ammo", "item2"); Say("r_safe"); yield return 2.5f; Goal("MEET THE CHEF");
        }

        // ---------------------------------------------------------------- 13 THE POT: eight arms, one hat, your bass

        int act = 1, supplies; internal int Gentle; /// <summary>How far the chef was down (host): what is cut off stays cut off, also after a fall.</summary>
        internal float Lowest = 1f;
        /// <summary>Every second arm: shells for whoever shoots.</summary>
        internal void Supply() { if (!Run.Items.Waiting("ammo")) Give("ammo", supplies++ % 2 == 0 ? "item4" : "item2"); }
        IEnumerator ThePot()
        {
            yield return Come("13", "quiet", "", "item1"); if (!Again) { act = 1; Lowest = 1f; } Tell("gentle", tries); Heat(0f); if (!Again) { Say("h_f2_13_lid"); yield return 2.8f; } var chef = Foe("cordonbleugh", "boss"); if (!Again) Say("b_cordonbleugh_in"); yield return 1.5f; Slam("CORDON BLEUGH", Again ? "WHERE WERE WE" : "TODAY: YOU"); Cue("boss1", true); Heat(.6f); Goal("HIT ARMS THAT ARE STUCK"); { Vector3 by; if (!Run.Floor.Nav.Spot(Mark("item1"), 1.4f, 2.6f, 3, out by)) by = Mark("item1"); Run.Items.Put("gun:mp5", by, 0f, true); } /* whatever you carry: something that reaches is by the door */
            // Whoever fell in a later act goes on in that act: the soup does not cool down.
            var him = chef == null ? null : chef.Brain as CordonBleugh; int skip = Again ? act : 1; for (int k = 2; k <= skip && him != null; k++) { yield return .8f; chef.Wound(chef.Most, chef.Middle, Vector3.zero, PitPain.Fall, -1, 0f); yield return Until(() => chef.Dead || him.Part >= k, 14f); }
            if (Again && him != null && Lowest < 1f) { yield return 1f; float to = Mathf.Max(Lowest, (act == 1 ? .77f : act == 2 ? .44f : .15f) - .03f * Mathf.Clamp(tries - 1, 0, 3)); /* 0.5.1 W: from the second fall on he gets less and less back, so nobody runs against a wall here */ if (chef.Share > to) chef.Wound((chef.Share - to) * chef.Most, chef.Middle, Vector3.zero, PitPain.Fall, -1, 0f); }
            if (skip == 1) { yield return 3f; Tale("r_f2_13_chef"); }
            yield return Beaten(chef, .84f); Give("ammo", "item2"); if (skip == 1) Say("b_cordonbleugh_taunt_1"); yield return Beaten(chef, .675f); act = Mathf.Max(act, 2); if (skip == 1) Say("b_cordonbleugh_hurt"); Give("soda", "item1"); Give("tape", "item3"); yield return Beaten(chef, .52f); if (skip <= 2) Say("b_cordonbleugh_taunt_2"); Give("ammo", "item4"); yield return Beaten(chef, .345f); act = 3; Give("soda", "item3"); if (!Run.Items.Waiting("ammo")) Give("ammo", "item2"); if (skip <= 2) { Say("b_cordonbleugh_turn"); yield return 4f; } Say("r_f2_13_bass");
            yield return Beaten(chef, .18f); Say("h_f2_13_bass"); Give("soda", "item2"); yield return Beaten(chef); Cue("win", true); Heat(0f); Say("b_cordonbleugh_die"); Slam("THE BASS IS BACK", "TIP NOT INCLUDED"); yield return 4.5f;
            // Somebody has been waiting for you by the lift. Nobody mentions it.
            Tell("penguin", 180, 0, Mark("penguin")); Give("soda", "penguin"); Goal("TAKE THE LIFT"); Errand = Run.OnFloor(Mark("lift")); yield return 1.5f; for (float t = 0f; t < 40f && !Near(Mark("lift"), 2.2f); t += Dt) yield return null; Noise("lift", Mark("lift")); yield return 1.5f;
        }
    }
}
#endif
