#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor1(Dictionary<string, Func<PitScript>> table) { table["lost-and-found"] = () => new Floors.LostAndFound(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>
    /// Floor 1, LOST AND FOUND: down the trash chute with empty hands, through dryers, lockers, a pawn shop and the sorting hall to a hermit crab who sits on your drums.
    /// Each room is one idea; the first five teach the mode without a word that has to be read.
    /// </summary>
    internal sealed class LostAndFound : PitScript
    {
        internal override string Slug { get { return "lost-and-found"; } } internal override string Song { get { return "take-it-back"; } } internal override string Title { get { return "LOST AND FOUND"; } } internal override int Number { get { return 1; } } internal override float ParMinutes { get { return 14f; } }
        internal override string[] Cast { get { return new[] { "oddsock", "binbelly", "brollybat", "lockjaw", "klepto", "boxershorts", "cartblanche", "coatcheck", "stompers", "moptop", "popstar", "sircuddles", "jackrat", "baggageclaim", "baggagecase", "bside", "sucker", "mamahoard" }; } }
        internal override string[] Things { get { return new[] { "dryer_door", "locker", "bell", "drumkit", "radio", "liftdoor", "cap", "sneaker", "ball", "brush", "junk", "tack" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "chute", Chute), B("02", "dryers", Dryers), B("03", "cap alley", CapAlley), B("04", "the roost", Roost), B("05", "locker row", LockerRow), B("06", "pawn shop", PawnShop), B("07", "cart run", CartRun), B("08", "sorting hall", SortingHall), B("09", "toy grave", ToyGrave), B("10", "cable crawl", CableCrawl), B("11", "baggage hall", BaggageHall), B("12", "mosh", Mosh), B("13", "dust room", DustRoom), B("14", "the hoard", Hoard) };
        }

        // ---------------------------------------------------------------- what every room needs

        int last = -1, tries; readonly HashSet<string> picked = new HashSet<string>(); bool Again { get { return tries > 0; } }
        protected override void Fresh(int room) { base.Fresh(room); if (room == last) tries++; else tries = last < 0 ? 0 : 1; last = room; Errand = null; belts = 0; dimTo = 1f; dimBy = 9f; Array.Clear(knock, 0, knock.Length); lonely.Clear(); }
        /// <summary>The first line of a beat: in, saved, and a little help for whoever has fallen here twice.</summary>
        IEnumerator Come(string room, string cue, string goal, string help) { bool here = Again && RoomNow == Index(room); if (Run.Quiet) Litter(); yield return Enter(room); if (!here) tries = 0; last = RoomNow; Errand = null; Cue(cue); Goal(goal); if (tries >= 1) Give("tape", help); if (tries >= 2) Give("soda", help); }
        /// <summary>Test players only: nobody walks back three rooms for a can, or stands in front of one that lies out of reach.</summary>
        void Litter() { foreach (var i in Run.Items.All) { bool near = false; float m; foreach (var b in Run.Bodies) near |= (b.Feet - i.At).magnitude < 14f && Run.Floor.Nav.Way(b.Feet, i.At, false, out m) != Vector3.zero; if (!near && !i.Gun) i.Gone = true; } }
        /// <summary>A fight is over: the music says so, and there is a moment to breathe.</summary>
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Give(gift, mark); yield return seconds; }
        /// <summary>For tuning: how long each part of a room takes the test players.</summary>
        void Mile(string what) { if (Run.Quiet) Debug.Log("PIT MILE " + Here + " " + BeatSeconds.ToString("0") + " " + what); }
        new void Goal(string text) { base.Goal(text); Mile(text); }
        void Tale(string line) { if (!Again) Say(line); }
        internal override void Found(string what) { if (what == "pick") { if (!picked.Add(Here)) return; Say("r_pick"); } base.Found(what); }
        void HidePick() { if (!Run.Quiet && !picked.Contains(Here)) Give("pick", "pick"); }
        PitFoe FoeAt(string kind, Vector3 at, float yaw, int variant = 0) { return Run.Spawn(kind, at, yaw, variant, RoomNow); }
        bool Near(Vector3 at, float reach) { foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - at).magnitude < reach) return true; return false; }
        bool All(Vector3 at, float reach) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (PitNav.Flat(b.Feet - at).magnitude > reach) return false; } return any; }
        int More(int n) { return Mathf.RoundToInt(n * (1f + .3f * (Run.Players - 1))); }
        /// <summary>Something for empty pockets, but never a heap of it.</summary>
        void Supply(string what, string mark) { if (!Run.Items.Waiting(what)) Give(what, mark); }

        // ---------------------------------------------------------------- 01 to 05: the school

        IEnumerator Chute()
        {
            Tell("room", Index("01")); Cue("quiet"); Heat(0f); Goal("GET UP"); Stand("radio", "radio", Mark("radio"), MarkYaw("radio")); if (!Again) { Say("h_01_welcome"); yield return 3.2f; Act("radio", "talk"); Say("r_01_hello"); yield return 3f; }
            // One sock, asleep in the light. Nothing happens until you do something.
            Foe("oddsock", "foe5", 1); Goal("PUNCH THE SOCK"); Tale("r_01_hands"); yield return Beaten(); Sting("sting"); yield return 1.4f;
            Heat(-1f); Cue("crawl"); Goal("PUNCH THEM ALL"); Fall(new[] { "foe1", "foe2" }); yield return Beaten(); Tale("r_01_who"); yield return 2.2f;
            Fall(new[] { "foe3", "foe4", "foe1" }); yield return 5f; yield return Beaten(1); Fall(new[] { "foe2", "foe6", "foe5", "foe4" }); yield return Beaten();
            yield return Breath(2f, "soda", "item3"); Tale("r_01_story"); yield return 2.5f; Goal("THROUGH THE DOOR");
        }
        /// <summary>They come down the same chute you came down.</summary>
        void Fall(string[] marks) { Noise("whistle_fall", Mark("foe5") + Vector3.up * 6f, .8f); int n = More(marks.Length); for (int i = 0; i < n; i++) { var at = Mark(marks[i % marks.Length]); if (i >= marks.Length) at += new Vector3(.5f, 0, .3f); FoeAt("oddsock", at + Vector3.up * (5f + i * 1.1f), MarkYaw(marks[i % marks.Length]), 3); } }

        IEnumerator Dryers()
        {
            yield return Come("02", "crawl2", "WATCH THE DOORS", "item1"); for (int i = 0; i < 12; i++) Stand("dryer" + i, "dryer_door", Mark(Dryer(i)), MarkYaw(Dryer(i))); Tale("r_02_dryers"); yield return 2.4f;
            // left, right, then both: the thump comes first, on the beat.
            yield return Thump(1, 0); yield return Beaten(); yield return Thump(1, 1); yield return Beaten(); yield return Thump(2, 0); yield return Beaten(1); Give("soda", "item2");
            yield return Thump(3, 1); yield return Beaten(2); yield return Thump(4, 0); yield return Beaten();
            yield return Breath(1.5f); Goal("{grip}: TAKE THE UMBRELLA"); yield return Present("brolly", "nook", "r_02_brolly"); Goal("{trigger}: OPEN IT"); yield return 2f; Knock(9); Knock(10); yield return 1f; Out(9); Out(10); yield return 2f; Knock(8); yield return 1f; Out(8); yield return Beaten(); yield return Breath(2f); Goal("GO ON");
        }
        static string Dryer(int i) { return (i % 2 == 0 ? "dryerL" : "dryerR") + (i / 2 + 1); }
        void Knock(int i) { Tell("thump", i, 0, Mark(Dryer(i))); } void Out(int i) { Act("dryer" + i, "open"); FoeAt("oddsock", Mark(Dryer(i)), MarkYaw(Dryer(i)), 2); }
        /// <summary>So many drums ahead of the first player bang three times; then they open.</summary>
        IEnumerator Thump(int count, int side)
        {
            float z = -99f; foreach (var b in Run.Bodies) if (b.Standing) z = Mathf.Max(z, b.Feet.z); int row = 0; while (row < 5 && Mark(Dryer(row * 2)).z < z + 2.2f) row++; count = Mathf.Min(More(count), 6); var who = new int[count]; for (int i = 0; i < count; i++) who[i] = Mathf.Clamp(row * 2 + (i + side) % 2 + i / 2 * 2, 0, 11) - (row * 2 + i > 11 ? 4 : 0);
            for (int k = 0; k < 3; k++) { yield return NextBeat(1); foreach (int i in who) Knock(i); } yield return NextBeat(1); foreach (int i in who) Out(i); yield return .8f; foreach (int i in who) Act("dryer" + i, "shut");
        }

        /// <summary>The first gun of the game is found empty: loading it is the lesson, and the room waits for it.</summary>
        internal override bool Unloaded(string gun) { return gun == "gun:px4" && !Again && !Run.Quiet && RoomNow == Index("03"); }
        IEnumerator CapAlley()
        {
            yield return Come("03", "fight1", "OPEN IT, WALK IN", "item1"); Tale("r_03_caps"); Foe("binbelly", "foe1"); yield return Beaten(2); yield return Beaten(0, 12f); yield return 1f;
            yield return Arm("gun:px4", "item1", Again ? null : "r_03_pistol", "{grip}: TAKE THE PISTOL"); if (!Again && !Run.Quiet) { Errand = null; yield return Until(() => Each("loaded"), 150f); yield return 1.6f; } Goal("{trigger}: SHOOT THE BAGS"); Foes("binbelly foe2", "binbelly foe3 soda"); yield return 6f; yield return Beaten(3); yield return 1.5f; Supply("ammo", "item2"); Goal("BEAT THEM ALL"); Foes("binbelly foe1 tape", "binbelly foe2", "oddsock foe4", "oddsock foe5"); yield return Beaten(); yield return Breath(2f, "soda", "item3"); Goal("UP THE STAIRS");
        }

        IEnumerator Roost()
        {
            // Nine umbrellas hang there from the start, in three families; one family at a time minds you.
            yield return Come("04", "crawl", "LOOK UP", "item3"); HidePick(); Heat(.1f); var bats = new List<PitFoe>(); for (int i = 1; i <= 9; i++) bats.Add(Foe("brollybat", "high" + i)); for (int i = 0; i < 9; i++) Doze(bats, new[] { i + 1 }, 999f); Doze(bats, new[] { 1, 5, 8 }, 4.5f); Tale("r_04_roost"); yield return 3.5f; Goal("HIT THEM FOLDED"); Heat(-1f); yield return Flown(bats, 1, new[] { 1, 5, 8 });
            Supply("soda", "item1"); Supply("ammo", "item2"); yield return 1.5f; Doze(bats, new[] { 2, 6, 7 }, 0f); Errand = Mark("item1"); yield return Until(() => Awake(bats, 2, 6, 7), 8f); Errand = null; Rouse(bats, 2, 6, 7); yield return Flown(bats, 1, new[] { 2, 6, 7 });
            Foe("binbelly", "foe1", 0, 1f, "soda"); Foe("binbelly", "foe4"); yield return 1f; Rouse(bats, 3, 4, 9); yield return Beaten(); yield return Breath(2f, "tape", "item3"); Goal("NEXT DOOR");
        }
        static void Doze(List<PitFoe> bats, int[] who, float from) { foreach (int i in who) { var b = bats[i - 1]?.Brain as Brains.BrollyBat; if (b != null) b.Doze = b.Me.Age + from; } }
        static void Rouse(List<PitFoe> bats, params int[] who) { foreach (int i in who) { var b = bats[i - 1]?.Brain as Brains.BrollyBat; if (b != null) b.Rouse(); } }
        static bool Awake(List<PitFoe> bats, params int[] who) { foreach (int i in who) { var b = bats[i - 1]?.Brain as Brains.BrollyBat; if (b != null && b.Awake) return true; } return false; }
        IEnumerator Flown(List<PitFoe> bats, int left, int[] who) { while (true) { int n = 0; foreach (int i in who) { var f = bats[i - 1]; if (f != null && !f.Dead) n++; } if (n <= left) yield break; yield return null; } }

        IEnumerator LockerRow()
        {
            yield return Come("05", "crawl2", "HIT A LOCKER THAT MOVES", "item2"); Heat(.15f); for (int i = 1; i <= 8; i++) if (i != 2 && i != 4) Stand("locker" + i, "locker", Mark("locker" + i), MarkYaw("locker" + i)); Tale("r_05_lockers");
            var first = Foe("lockjaw", "locker2"); yield return Beaten(first); Heat(-1f); Sting("sting"); yield return 2f; Supply("soda", "item2"); var second = Foe("lockjaw", "locker4"); Goal("HIT THE NEXT THAT MOVES"); yield return Until(() => second.Dead || second.Share < .5f, 14f); Away("locker6"); Foe("lockjaw", "locker6"); /* the one you leaned on */ yield return Beaten(); yield return Breath(2f);
            string spare = Again ? Pull("hand50", "1911", "magnum") : Pull("hand50"); /* 0.5.5: "I don't see the 1911 ever ... it has a rhinoceros on it": that one is the .50, and no level ever gave it out */ Goal("{grip}: TAKE THE GUN"); Act("locker8", "open"); Say("r_05_locker"); Give(spare, "item1"); Errand = Run.OnFloor(Mark("item1") + Quaternion.Euler(0, MarkYaw("item1"), 0) * Vector3.forward * .7f); yield return Until(() => Everybody(spare), 45f); Errand = null; yield return 1f; Goal("SHOOT THE TONGUE"); Away("locker7"); Foe("lockjaw", "locker7", 1); yield return 1f; Foe("oddsock", "foe2"); Foe("oddsock", "foe3"); yield return Beaten(); yield return Breath(2f, "ammo", "item3"); Goal("GO ON");
        }

        // ---------------------------------------------------------------- 06 to 10: tricks

        IEnumerator PawnShop()
        {
            yield return Come("06", "fight2", "WATCH OUT FOR THE THIEF", "item3"); Stand("bell", "bell", Mark("counter") + Vector3.up * 1.05f, MarkYaw("counter")); Tale("h_06_price"); Heat(.2f); yield return 1.5f; var thief = Foe("klepto", "high1"); bool told = false;
            for (float t = 0f; !thief.Dead; t += Dt) { if (t > 150f) Sweep(thief); if (!told && thief.Loot != null) { told = true; Tale("r_06_thief"); Goal("SHOOT THE BIRD"); } yield return null; } Heat(-1f); yield return 2f; Goal("SHOOT THE BIRDS"); Foes("klepto high2 ammo", "klepto high3", "klepto high4 soda", "oddsock foe5", "oddsock foe6", "binbelly foe3"); yield return Beaten(); yield return Breath(2f, "ammo", "item1"); Give("ammo", "item3");
            Goal("RING THE BELL"); var bell = Mark("counter"); Errand = bell + Quaternion.Euler(0, MarkYaw("counter"), 0) * Vector3.forward * .9f; yield return Until(() => Near(bell, 1.7f), 60f); Errand = null; Tell("bell", 0, 0, bell); yield return 1.4f;
            Slam("BOXER SHORTS", "ROUND ONE"); Foe("boxershorts", "foe1"); Tale("r_06_shorts"); Goal("WAIT FOR THE GLOVES"); yield return Beaten(); Tell("bell", 1, 0, bell); Slam("KNOCKOUT", "PICK YOUR PRIZE"); yield return Breath(1.5f, "ammo", "item2"); Give("soda", "item3"); yield return Arm(Pull("lever", "mp9", "ump"), "item1", "r_06_prize", "{grip}: TAKE YOUR PRIZE", 45f, true); Goal("SHOOT THEM ALL"); Foes("klepto high2", "klepto high3", "binbelly foe3 ammo"); yield return Beaten(); yield return Breath(1.5f); Goal("TAKE THE EXIT");
        }

        IEnumerator CartRun()
        {
            yield return Come("07", "fight1", "STEP ASIDE", "item1"); Tale("r_07_cart"); var bull = Foe("cartblanche", "cart1"); yield return Beaten(bull); yield return Breath(2.5f, "ammo", "item1");
            Goal("TWO CARTS: STEP ASIDE"); Foe("cartblanche", "cart2", 0, .65f); yield return 2.5f; Foe("cartblanche", "cart1", 0, .65f, "soda"); yield return 2.5f; Foe("oddsock", "foe3"); Foe("oddsock", "foe4"); yield return Beaten(1); Supply("ammo", "item2"); yield return 1.5f;
            Goal("SHOOT ITS HAT OFF"); Tale("r_07_coat"); Foe("coatcheck", "coatcheck", 0, .8f); yield return Beaten(); yield return Breath(2f, "soda", "item3"); Goal("GO ON");
        }

        int wave, reached = 1, locked = 3; // of the four in 08, and the act of the boss: who falls goes on with the one he had reached
        IEnumerator SortingHall()
        {
            yield return Come("08", "arena", "{grip}: TAKE THE SHOTGUN", "item3"); if (!Again) wave = 0; HidePick(); Tell("belt", 1); Tale("r_08_hall"); Heat(.2f); Foe("oddsock", "foe1"); Foe("oddsock", "foe2"); yield return Present("gun:m1014", "desk", null, 40f); if (!Again) Slam("SORTING HALL", "FOUR WAVES"); Tale("h_08_staff"); yield return 1.5f; Heat(-1f);
            // One: the floor itself hits you.
            if (wave < 1) { Goal("{jump}: JUMP THE RING"); Tale("r_08_ring"); Foe("stompers", "gate2"); yield return 6f; Foes("stompers gate4 ammo", "oddsock foe3", "oddsock foe4"); yield return Beaten(1); wave = 1; yield return Rest("ammo", "item1"); Give("ammo", "item3"); }
            // Two: wait for it.
            if (wave < 2) { Goal("LET THEM GET DIZZY"); Tale("r_08_mop"); Foe("moptop", "gate3"); yield return 4f; Foes("moptop gate1 soda", "popstar high1", "popstar high2"); yield return 4f; Foes("popstar gate2", "popstar gate4"); yield return Beaten(1); wave = 2; yield return Rest("ammo", "item2"); Give("ammo", "item4"); }
            // Three: from afar.
            if (wave < 3) { Goal("KEEP YOUR DISTANCE"); Foe("coatcheck", "gate1", 0, .8f); yield return 4f; Foes("binbelly gate2 tape", "binbelly gate3 ammo"); yield return Beaten(1); wave = 3; yield return Rest("soda", "item4"); Supply("ammo", "item3"); }
            // Four: everybody.
            Slam("LAST CALL", "EVERYBODY OUT"); Goal("CLEAR THE HALL"); Foes("stompers gate1", "binbelly gate2 ammo", "oddsock foe5", "oddsock foe6"); yield return 5f; Foes("popstar high1", "popstar high2", "klepto high2 soda", "oddsock foe1"); yield return Beaten();
            Tell("belt", 0); Slam("HALL CLEARED", "NOBODY CAME TO CLAIM IT"); yield return Breath(2f, "soda", "item1"); Give("ammo", "item2"); Goal("FOLLOW THE TOYS");
        }
        IEnumerator Rest(string gift, string mark) { Sting("sting"); Goal(""); Supply(gift, mark); yield return 2f; }

        static readonly string[] Lamps = { "high1", "high2", "high3", "foe2", "foe3", "foe4" };
        IEnumerator ToyGrave()
        {
            yield return Come("09", "toys", "WALK IN, QUIETLY", "item1"); Heat(0f); Tell("dim", 34, 0, new Vector3(1.2f, 0, 0)); for (int i = 0; i < Lamps.Length; i++) FoeAt("popstar", HasMark("lamp" + (i + 1)) ? Mark("lamp" + (i + 1)) : Mark(Lamps[i]) + Vector3.up * (i < 3 ? -.9f : 2f), i * 60f, 1); Tale("h_09_sleep");
            var bed = Mark("bear"); Errand = bed; yield return Until(() => Near(bed, 6.2f), 9f); Errand = null; Sting("sting"); yield return 1f; Tell("dim", 72, 0, new Vector3(2f, 0, 0)); Slam("SIR CUDDLES", "HE ONLY WANTS A HUG"); Foe("sircuddles", "bear"); Heat(-1f); Goal("SHOOT THE SEAM"); yield return 2f; Tale("r_09_toys");
            int size = 0; for (float t = 0f; Big() && t < 200f; t += Dt) { int now = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "sircuddles") now = Mathf.Max(now, f.Variant); if (now > size) { size = now; Goal(size == 1 ? "SHOOT THE NEXT SEAM" : "ONE MORE: SHOOT THE SEAM"); Supply(size == 1 ? "ammo" : "soda", size == 1 ? "item2" : "item3"); Brains.PopStar.Wake(Run, size == 1 ? 3 : 9); } yield return null; }
            if (Big()) Sweep(null); Brains.PopStar.Wake(Run); Goal("POP THE LAMPS"); yield return Beaten(0, 25f); Tell("dim", 100, 0, new Vector3(2f, 0, 0)); yield return Breath(2f, "soda", "item1"); Give("ammo", "item2"); Goal("INTO THE CRAWL");
        }
        bool Big() { foreach (var f in Run.Foes) if (!f.Dead && f.Kind == "sircuddles") return true; return false; }

        IEnumerator CableCrawl()
        {
            yield return Come("10", "crawl2", "{jump}: JUMP THE CABLE", "item1"); Tale("r_10_cable"); yield return 1.2f; yield return Pair("foe", 1, 11f); Goal("CROUCH UNDER THE CABLE"); yield return Pair("foe", 2, 11f); Supply("ammo", "item1"); yield return .8f; Goal("BEAT ONE SIDE FIRST"); yield return Pair("foe", 3, 9f);
            Goal("WATCH BOTH ENDS"); yield return Pair("rat", 1, 2.6f, 3); yield return Pair("rat", 3, 3f, 1); yield return Beaten(0, 35f); if (Run.Alive > 0) Sweep(null); // one of them may have run behind the door
            yield return Breath(2f, "soda", "item2"); Give("ammo", "item3"); Goal("GO ON");
        }
        /// <summary>Two rats and what they carry: how 1 low, 2 high, 3 crossed. Marks come in twos.</summary>
        IEnumerator Pair(string mark, int how, float most, int first = 1) { string a = mark + first, b = mark + (first + 1); Foe("jackrat", a, how); Foe("jackrat", b, how); if (Run.Players > 2) { yield return 1.6f; Foe("jackrat", a, how); Foe("jackrat", b, how); } yield return Beaten(0, most); }

        // ---------------------------------------------------------------- 11 to 14: the big ones

        IEnumerator BaggageHall()
        {
            yield return Come("11", "mini", "LOOK AT THE CASES", "item1"); yield return Arm(Pull("akm", "mk18", "cx4"), "start1", Again ? null : "r_11_rifle", "{grip}: TAKE THE RIFLE"); Supply("ammo", "item1"); Tell("carousel", 1, 0, Run.Floor.Rooms[RoomNow].Middle); yield return 1.5f; var worm = Foe("baggageclaim", HasMark("rail0") ? "rail0" : "foe1"); Slam("BAGGAGE CLAIM", "NOW ARRIVING"); Tale("r_11_bags"); Goal("SHOOT 8 OPEN CASES"); var head = worm.Brain as Brains.BaggageClaim; float hungry = 0f, dry = 0f; int told = 8; bool hinted = Again;
            while (!worm.Dead)
            {
                hungry += Dt; dry += Dt; if (!hinted && worm.Age > 9f) { hinted = true; Say("r_11_open"); } if (dry > 30f) { dry = 0f; Say(head.Left > 0 ? "r_11_open" : "r_11_head"); } if (hungry > 22f) { hungry = 0f; Supply("ammo", Dice.Next(2) == 0 ? "item1" : "item2"); if (Dice.Next(2) == 0) Supply("soda", "item3"); } int left = head.Left; if (left != told) { dry = 0f; if (left > 0) Goal(left == 1 ? "ONE CASE LEFT" : left + " CASES LEFT"); if (left > 0 && left != 4) Slam(left == 1 ? "ONE CASE LEFT" : left + " CASES LEFT", "SHOOT THEM OPEN"); if (left == 4) { Slam("IT LEFT THE BELT", "MIND YOUR FEET", false); Tell("carousel", 0, 0, Run.Floor.Rooms[RoomNow].Middle); } if (left == 0) { Goal("SHOOT THE HEAD"); Say("r_11_head"); Supply("soda", "item3"); } told = left; } yield return null;
            }
            foreach (var f in new List<PitFoe>(Run.Foes)) if (!f.Dead) Run.Kill(f, -1, Vector3.up * 2f); Tell("carousel", 0, 0, Run.Floor.Rooms[RoomNow].Middle); Slam("BAGGAGE CLAIMED", "KEEP THE RECEIPT"); yield return Breath(2f, "soda", "item1");
            Goal("{grip}: TAKE THE AXE"); yield return Present("axe", "nook", "r_11_axe", 60f); Goal("SWING IT HARD"); yield return 2f; Foes("oddsock foe5", "oddsock foe6", "oddsock foe8", "binbelly foe3"); yield return Beaten(); yield return Breath(2f); Goal("GO ON, TO THE CROWD");
        }

        int fans; // sent home so far
        IEnumerator Mosh()
        {
            // The socks are the crowd; every seventh fan is somebody. Guests come one at a time, so the room keeps asking something new.
            yield return Come("12", "mosh", "SWING AT THE CROWD", "item1"); HidePick(); Heat(1f); NoGuns("PIT RULES", "NO GUNS IN THE CROWD"); Tale("r_12_mosh"); Foe("bside", "bside"); yield return 1f; Noise("crowd_roar", Mark("bside"), .8f); if (!Again) fans = 0; int total = More(84), sent = Mathf.Min(fans, total - 12), gifts = sent > total / 4 ? 1 : 0; bool shushed = sent >= total / 2; /* who falls plays on from the same song */ int crowd = Marks("crowd"); PitFoe star = null;
            while (sent < total)
            {
                yield return NextBeat(1); fans = Mathf.Max(fans, sent - Run.Alive); int most = (shushed ? 11 : 9) + Mathf.Min(5, (Run.Players - 1) * 2); if (sent >= total * (gifts * 2 + 1) / 4 && gifts < 2) { gifts++; Supply(gifts == 1 ? "ammo" : "soda", "item1"); } if (sent >= total / 2 && !shushed) { shushed = true; Tale("h_12_stop"); Slam("HALFWAY", "THEY LOVE YOU"); Supply("soda", "item2"); Supply("ammo", "item3"); }
                if (Run.Alive > most) continue; Vector3 at; float yaw; if (!Barrier(crowd, out at, out yaw)) continue; sent++; bool guest = sent % 7 == 5 && (star == null || star.Dead || Run.Players > 1 || sent > total * 5 / 6); string kind = guest ? Guests[sent / 7 % Guests.Length] : sent % 4 == 3 ? "jackrat" : "oddsock"; var f = FoeAt(kind, at, yaw, kind == "oddsock" ? 4 : 0); if (guest) { star = f; Noise("crowd_roar", at, .6f); }
            }
            yield return Beaten(0, 40f); Slam("ENCORE", "SOLD OUT SHOW, ONE GUITAR"); Noise("crowd_roar", Mark("bside")); yield return Breath(2f, "soda", "item3"); Goal("LEAVE THE STAGE");
        }
        static readonly string[] Guests = { "binbelly", "boxershorts", "moptop", "binbelly", "stompers" };
        /// <summary>A place at the barrier that is near somebody, but not in their back pocket.</summary>
        bool Barrier(int crowd, out Vector3 at, out float yaw)
        {
            at = default(Vector3); yaw = 0f; int start = Dice.Next(crowd); for (int k = 0; k < crowd; k++) { int i = 1 + (start + k) % crowd; if (!Run.Floor.Mark(RoomNow, "crowd" + i, out at, out yaw)) continue; float near = 99f; foreach (var b in Run.Bodies) if (b.Standing) near = Mathf.Min(near, PitNav.Flat(b.Feet - at).magnitude); if (near > 2.6f && near < 11f) return true; } return true;
        }

        IEnumerator DustRoom()
        {
            yield return Come("13", "fight2", "FEED IT A BALLOON", "item1"); Supply("ammo", "item2"); var beast = Foe("sucker", "sucker"); Slam("SUCKER", "IT NEVER FORGETS A CRUMB"); Tale("r_13_dust"); float wait = 1f, hungry = 0f; int n = 0;
            while (!beast.Dead) { wait -= Dt; hungry += Dt; if (wait <= 0f && Kind("popstar") < 2 + (Run.Players - 1)) { wait = 4.5f; n++; string from = HasMark("vent1") ? "vent" + (1 + n % 2) : "high" + (1 + n % 2); Foe("popstar", from); if (n % 4 == 0) Foe("oddsock", "foe" + (1 + n / 4 % 3)); } if (hungry > 26f) { hungry = 0f; Supply(Dice.Next(2) == 0 ? "ammo" : "soda", "item2"); } yield return null; }
            foreach (var f in new List<PitFoe>(Run.Foes)) if (!f.Dead) Run.Kill(f, -1, Vector3.zero); Slam("BAG CHANGED", "NICE AND CLEAN"); yield return Breath(2f, "soda", "item1"); Goal("{grip}: TAKE THE CANNON"); yield return Present("shirtgun", "nook", "r_13_shirts", 60f); Goal("{trigger}: SHIRTS FOR ALL"); yield return 1.5f; Foes("binbelly foe1", "binbelly foe3", "oddsock foe5", "oddsock foe2"); yield return 4f; Foe("stompers", "foe1", 0, .6f); Foes("binbelly foe6 ammo", "oddsock foe3"); yield return Beaten();
            yield return Breath(2f, "ammo", "item3"); Give("tape", "item2"); Say("r_safe"); Goal("GET YOUR DRUMS");
        }
        int Kind(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }

        IEnumerator Hoard()
        {
            yield return Come("14", "boss1", "GET YOUR DRUMS", "item2"); if (!Again) { reached = 1; locked = 3; } Heat(.3f); Give("ammo", "item2"); yield return 1f; Say("b_mamahoard_in"); var mama = Foe("mamahoard", "boss"); var she = (Brains.MamaHoard)mama.Brain; she.Skip(reached, locked); Slam("MAMA HOARD", "SHE KEEPS EVERYTHING", false); yield return reached > 1 ? 1.5f : 3f; Heat(-1f); if (reached < 2) Goal(locked == 3 ? "BREAK THREE LOCKS" : locked == 2 ? "TWO MORE LOCKS" : "ONE MORE LOCK"); Tale("r_14_hoard"); int act = 1, locks = she.Locks; float ammo = 0f, soda = 0f, talk = 0f; int gift = 0;
            while (!mama.Dead)
            {
                Heat(Mathf.Lerp(.55f, 1f, 1f - mama.Share)); ammo += Dt; soda += Dt; talk += Dt; if (ammo > 20f) { ammo = 0f; Supply("ammo", gift++ % 2 == 0 ? "item1" : "item3"); } if (soda > 36f) { soda = 0f; Supply("soda", gift++ % 2 == 0 ? "item3" : "item1"); } if (talk > 34f && act < 3) { talk = 0f; Say(act == 1 ? "b_mamahoard_taunt_1" : "b_mamahoard_taunt_2"); }
                if (she.Locks != locks) { locks = locked = she.Locks; if (locks > 0) { Say(locks == 2 ? "b_mamahoard_hurt" : "b_mamahoard_taunt_1"); talk = 0f; Goal(locks == 2 ? "TWO MORE LOCKS" : "ONE MORE LOCK"); } }
                if (she.Act != act) { act = reached = she.Act; talk = 0f; if (act == 2) { Cue("boss2", true); Slam("THE LOCKS ARE OFF", "THE VAN IS NOT", false); Say("b_mamahoard_taunt_2"); Goal("WAIT TILL SHE'S DIZZY"); Supply("tape", "item2"); } else { Cue("boss3", true); Say("b_mamahoard_turn"); Say("r_14_shell"); Goal("HIT THE BELLY"); Supply("soda", "item1"); Supply("ammo", "item3"); Vector3 big; if (!Run.Floor.Nav.Spot(Mark("item2"), .9f, 2.2f, 3, out big)) big = Mark("item2"); Run.Items.Put("gun:m60", big, MarkYaw("item2"), true); Say("r_14_big"); } }
                yield return null;
            }
            foreach (var f in new List<PitFoe>(Run.Foes)) if (!f.Dead) Run.Kill(f, -1, Vector3.up * 2f); Tell("hush", 1); Goal(""); Say("b_mamahoard_die"); yield return 3.5f; Tell("hush", 0);
            // The first real drums of the game.
            var kit = Mark("kit"); Stand("drumkit", "drumkit", kit, MarkYaw("kit")); Act("drumkit", "rise"); Noise("drum_rise", kit); Tell("drums", 0, 0, kit); yield return 1.6f; Cue("win", true); Act("drumkit", "play"); Slam("THE DRUMS ARE BACK", "ONE SONG, THREE FLOORS"); Say("r_14_drums"); Say("h_14_drums"); yield return 4f;
            var lift = Mark("lift"); Stand("liftdoor", "liftdoor", lift, MarkYaw("lift")); Noise("lift", lift); Act("liftdoor", "open");
            // They are yours: play them, with the rest of the song as your band. The lift stands open all the while.
            if (!Run.Quiet)
            {
                Playable("drumkit"); Goal("DRUM! {trigger}: THE KICK"); Say("r_14_play"); Errand = Run.OnFloor(kit + Quaternion.Euler(0, MarkYaw("kit"), 0) * Vector3.forward * 1.3f); bool band = false, bowed = false; float idle = 0f;
                for (float t = 0f; t < 260f && !All(lift, 1.9f); t += Dt)
                {
                    bool plays = beats > 0 && Run.Clock - beatAt < 6f; idle = plays ? 0f : idle + Dt; if (plays && !band) { band = true; Errand = null; Play(14, "intro"); } if (!bowed && beats > 60) { bowed = true; Slam("NOT BAD", "FOR SOMEBODY IN THE TRASH"); Noise("crowd_roar", kit, .7f); }
                    if (idle > (beats > 0 ? 9f : 28f) || t > 150f) break; yield return null;
                }
                if (!All(lift, 1.9f)) Say("r_14_lift");
            }
            Goal("TAKE THE LIFT"); Errand = lift; yield return Gathered(b => PitNav.Flat(b.Feet - lift).magnitude <= 1.9f, 90f); if (!Run.Quiet) Play(0); Errand = null; Act("liftdoor", "shut"); Noise("lift", lift); Sting("sting"); yield return 3f;
        }

        // ---------------------------------------------------------------- gadgets, on every machine

        readonly float[] knock = new float[12]; int belts; float dimTo = 1f, dimBy = 9f, beltPuff; static readonly float[] BeltZ = { -36.4f, -47.6f }; const float BeltFrom = 33.2f, BeltTo = 43.2f, BeltTop = .1f, BeltPace = 2.2f;
        internal override void Perform(string word, int a, int b, Vector3 v, string text)
        {
            base.Perform(word, a, b, v, text); switch (word)
            {
                case "thump": Act2("dryer" + a, "thump"); Run.Sound?.Play("dryer_bang", v, 1f); knock[a] = .16f; if (!Run.Quiet) { Run.Fx.Glint(v + Vector3.up * .45f, true, .5f); Run.Fx.Burst(PitBit.Puff, v + Vector3.up * .4f, 4, 1.4f, .22f, .5f, new Color(.95f, .97f, 1f, .7f), -.4f); Run.Shake(v, .12f); } break;
                case "bell": Act2("bell", "ring"); Run.Sound?.Play("counter_bell", v + Vector3.up, 1f); if (!Run.Quiet) Run.Fx.Pop(PitBit.Ring, v + Vector3.up * 1.2f, .1f, 1.6f, .5f, new Color(1f, .85f, .3f)); break;
                case "drum": beats++; beatAt = Run.Clock; break;
                case "belt": belts = a; Run.Sound?.Play("conveyor", new Vector3(38f, 0, -42f) + PitStage.Home, .8f); break;
                case "carousel": Run.Sound?.Play("carousel", v, a != 0 ? 1f : .5f); break;
                case "drums": if (!Run.Quiet) { Run.Fx.Dust(v, 2.4f, new Color(.8f, .74f, .62f, .8f)); for (int i = 0; i < 6; i++) Run.Fx.Burst(PitBit.Confetti, v + Vector3.up * 2f + Quaternion.Euler(0, i * 60f, 0) * Vector3.forward * 1.5f, 10, 5f, .14f, 2.6f, Color.HSVToRGB(i / 6f, .75f, 1f), 3f); Run.Shake(v, 1.2f); } break;
            }
        }
        int beats; float beatAt; // on the drums, by anybody
        void Act2(string name, string clip) { Prop p; if (props.TryGetValue(name, out p)) p.Rig?.Play(clip, 1f, true); }
        protected override void Dim(float to, float seconds) { dimTo = to; dimBy = 1f / Mathf.Max(.1f, seconds); }
        readonly Dictionary<int, float> lonely = new Dictionary<int, float>(); readonly Dictionary<int, Vector4> perch = new Dictionary<int, Vector4>(), tread = new Dictionary<int, Vector4>(); float asked;
        /// <summary>Host: nobody stays on a crate where the others cannot get to it, and a player on top of a shelf gets company.</summary>
        void Fetch(float dt)
        {
            if ((asked += dt) < .5f) return; asked = 0f; for (int i = 0; i < Run.Foes.Count; i++)
            {
                var f = Run.Foes[i]; if (f.Dead || f.Flying || f.Brain.Drives || f.Brain.Rooted || f.Is(PitMood.Air) || f.Is(PitMood.Hidden) || f.Is(PitMood.Stunned) || f.Is(PitMood.Safe) || f.Target < 0 || f.Target >= Run.Bodies.Count) continue; var to = Run.Bodies[f.Target].Feet;
                Vector4 w; perch.TryGetValue(f.Id, out w); if (Mathf.Abs(to.y - f.Pos.y) < .5f || (f.Pos - (Vector3)w).magnitude > .7f) perch[f.Id] = w = new Vector4(f.Pos.x, f.Pos.y, f.Pos.z, 0f); else { w.w += .5f; perch[f.Id] = w; } bool stuck = w.w >= 6f; // it has a way, but its feet do not find it
                Vector4 g; tread.TryGetValue(f.Id, out g); if ((f.Pos - (Vector3)g).magnitude > .7f || PitNav.Flat(to - f.Pos).magnitude < f.Radius + 2f) tread[f.Id] = new Vector4(f.Pos.x, f.Pos.y, f.Pos.z, 0f); else if (f.Want.sqrMagnitude > .2f) { g.w += .5f; tread[f.Id] = g; stuck |= g.w >= 2.5f; } // it walks and walks in a hole between the junk
                if (!stuck && Reaches(f.Pos, to)) { lonely.Remove(f.Id); continue; } float sum; lonely.TryGetValue(f.Id, out sum); lonely[f.Id] = sum += .5f; if (sum < 3f && !stuck) continue; lonely.Remove(f.Id); perch.Remove(f.Id); tread.Remove(f.Id); Vector3 spot; if (!Landing(f, to, out spot)) continue; Mile("HOP " + f.Kind); f.Rethink(Brains.Floor1Brain.Hop(f, spot));
            }
        }
        bool Reaches(Vector3 from, Vector3 to) { float m; return PitNav.Flat(to - from).magnitude < 1.8f && Mathf.Abs(to.y - from.y) < .5f || Run.Floor.Nav.Way(from, to, false, out m) != Vector3.zero; }
        /// <summary>First a place next to the player, then the floor under the foe's own crate.</summary>
        bool Landing(PitFoe f, Vector3 to, out Vector3 spot)
        {
            spot = f.Pos; if (Run.Floor.RoomAt(to) == f.Room) for (int k = 0; k < 24; k++) { var p = Run.OnFloor(to + Quaternion.Euler(0, k * 135f, 0) * Vector3.forward * (f.Radius + .8f + k / 8 * .7f)); if (Mathf.Abs(p.y - to.y) < .5f && Run.Floor.Nav.Walkable(p, .3f) && Run.Floor.RoomAt(p) == f.Room) { spot = p; return true; } }
            for (int k = 0; k < 24; k++) { var p = Run.OnFloor(f.Pos + Quaternion.Euler(0, k * 135f, 0) * Vector3.forward * (1f + k / 8 * .8f)); if (p.y < f.Pos.y - .3f && Run.Floor.Nav.Walkable(p, .3f) && Run.Floor.RoomAt(p) == f.Room) { spot = p; return true; } }
            float least = 99f; for (int i = 1; i <= 8; i++) { Vector3 p; float yaw; if (Run.Floor.Mark(f.Room, "foe" + i, out p, out yaw) && (p - to).magnitude < least && (p - f.Pos).magnitude > 1f) { least = (p - to).magnitude; spot = p; } } return least < 90f;
        }
        /// <summary>As the core's, and the test players know where to go.</summary>
        new IEnumerator Present(string what, string mark, string line, float most = 45f) { Errand = Mark(mark); yield return base.Present(what, mark, line, most); Errand = null; }
        /// <summary>As the core's, but whoever is left when the time is up goes too: no room starts with the last one's guests.</summary>
        new IEnumerator Beaten(int left = 0, float most = 240f) { yield return base.Beaten(left, most); if (left == 0 && most > 200f && Run.Alive > 0) Sweep(null); }
        new IEnumerator Beaten(PitFoe f, float share = 0f) { for (float t = 0f; f != null && !f.Dead && f.Share > share && t < 240f; t += Dt) yield return null; if (f != null && !f.Dead && f.Share > share && share <= 0f) Sweep(f); }
        void Sweep(PitFoe only) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && (only == null || f == only)) { Mile("SWEPT " + f.Kind); Run.Kill(f, -1, Vector3.up * 2f); } }
        int hurtAt = -1; readonly Dictionary<string, float> hurt = new Dictionary<string, float>(); float slow; readonly Dictionary<PitBody, Vector4> still = new Dictionary<PitBody, Vector4>();
        /// <summary>Lab only: a test player that hopped onto a crate does not know how to get down.</summary>
        void Unstick(float dt) { foreach (var b in Run.Bodies) { Vector4 s; still.TryGetValue(b, out s); if (b.Down || b.Grip != null || (b.Feet - (Vector3)s).magnitude > 1.1f) { still[b] = new Vector4(b.Feet.x, b.Feet.y, b.Feet.z, 0f); continue; } s.w += dt; if (s.w > 6f && (Bound >= 0 || Run.Alive > 0)) { s.w = 0f; Vector3 best = b.Feet, at; float least = 99f, yaw; int room = Run.Floor.RoomAt(b.Feet); if (room >= 0) foreach (string kind in new[] { "start", "foe" }) for (int i = 1; i <= 8; i++) if (Run.Floor.Mark(room, kind + i, out at, out yaw) && (at - b.Feet).magnitude < least) { least = (at - b.Feet).magnitude; best = at; } float way; if (least < 90f && (Mathf.Abs(best.y - b.Feet.y) > .3f || least > 1f && Run.Floor.Nav.Way(b.Feet, best, false, out way) == Vector3.zero)) { Mile("DOWN from " + (b.Feet - PitStage.Home).ToString("0.0")); b.Place(best, 0f); } } still[b] = s; } }
        internal override void Frame(float dt)
        {
            base.Frame(dt); if (Run.Host) Fetch(dt); if (Run.Quiet) Unstick(dt); if (Run.Quiet && BeatSeconds > 75f && (slow += dt) > 25f) { slow = 0f; string left = ""; foreach (var f in Run.Foes) if (!f.Dead) left += f.Kind + f.Variant + " hp" + f.Hp.ToString("0") + " " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Mood + " " + f.Rig.Action + "; "; Mile("SLOW " + left + (Run.Bodies.Count > 0 ? " body at " + (Run.Bodies[0].Feet - PitStage.Home).ToString("0.0") : "")); }
            if (Run.Quiet && At != hurtAt) { string by = ""; foreach (var b in Run.Bodies) if (b is PitPuppet) foreach (var k in ((PitPuppet)b).By) { float was; string key = b.Index + k.Key; hurt.TryGetValue(key, out was); if (k.Value > was + .5f) by += k.Key + " " + (k.Value - was).ToString("0") + ", "; hurt[key] = k.Value; } if (hurtAt >= 0) UnityEngine.Debug.Log("PIT HURT " + (hurtAt + 1).ToString("00") + " " + by); hurtAt = At; }
            if (Run.Floor.Dim != dimTo) Run.Floor.Dim = Mathf.MoveTowards(Run.Floor.Dim, dimTo, dimBy * dt); if (belts == 0) return;
            // The two red belts carry whoever stands on them.
            foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing) continue; var at = body.Feet - PitStage.Home; if (OnBelt(at)) Brains.Floor1Brain.Shove(body, new Vector3(-BeltPace * 5f * dt, 0, 0)); } if (Run.Host) foreach (var f in Run.Foes) if (!f.Dead && !f.Flying && f.Heft < 5f && OnBelt(f.Pos - PitStage.Home)) f.Shoved += new Vector3(-BeltPace * 5f * dt, 0, 0);
            if (Run.Quiet || (beltPuff += dt) < .12f) return; beltPuff = 0f; foreach (float z in BeltZ) { var p = PitStage.Home + new Vector3(Run.Fx.R(BeltFrom, BeltTo), BeltTop + .03f, z + Run.Fx.R(-.4f, .4f)); Run.Fx.Burst(PitBit.Chevron, p, 1, 0f, .3f, .8f, new Color(1f, .82f, .2f, .6f), 0f, new Vector3(-BeltPace, 0, 0), 0f); }
        }
        static bool OnBelt(Vector3 at) { return at.y > BeltTop - .25f && at.y < BeltTop + .5f && at.x > BeltFrom && at.x < BeltTo && (Mathf.Abs(at.z - BeltZ[0]) < .7f || Mathf.Abs(at.z - BeltZ[1]) < .7f); }
    }
}
#endif
