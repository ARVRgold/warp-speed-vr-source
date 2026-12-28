#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll { static partial void AfterParty(Dictionary<string, Func<PitScript>> table) { table[Floors.AfterParty.Name] = () => new Floors.AfterParty(); } }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    /// <summary>
    /// THE AFTERPARTY: the endless room. A round club inside a broken jukebox, a line-up of enemies from all three floors, one question per wave, a new record between the waves,
    /// one gift for everybody at the bar. The host runs the story; AfterPartyShow.cs is what every machine does by itself (tiles, ball, bubbles, light, the arm).
    /// </summary>
    internal sealed partial class AfterParty : PitScript
    {
        internal const string Name = "after-party"; /// <summary>For the laboratory: this line-up, whatever the trip says (-1: ask the trip).</summary>
        internal static int Tonight = -1; internal void Seed(int seed) { Dice = new System.Random(seed); } /// <summary>The wave that was fought last (Wave already counts the next one while the bar is open).</summary>
        internal string LastTitle = "";
        internal override string Slug { get { return Name; } } internal override string Title { get { return "THE AFTERPARTY"; } } internal override int Number { get { return 4; } } internal override float ParMinutes { get { return 12f; } } internal override string Club { get { return "brolly"; } }

        // ---------------------------------------------------------------- who plays tonight

        [Flags] internal enum Role { None = 0, Small = 1, Fast = 2, Mid = 4, High = 8, Shoot = 16, Big = 32, Help = 64 }
        internal sealed class Kind { public float Cost; public Role Role; public bool Pair; public int Variant; }
        static Kind K(float cost, Role role, bool pair = false, int variant = 0) { return new Kind { Cost = cost, Role = role, Pair = pair, Variant = variant }; }
        /// <summary>What one of them is worth out of a wave's purse, and what it can play.</summary>
        internal static readonly Dictionary<string, Kind> Kinds = new Dictionary<string, Kind>(StringComparer.Ordinal)
        {
            { "oddsock", K(1f, Role.Small, false, 2) }, { "icecube", K(1f, Role.Small) }, { "kernel", K(1.1f, Role.Small) }, { "sunnyside", K(1.4f, Role.Small) }, { "popstar", K(1.5f, Role.Small | Role.High) }, { "baggagecase", K(2.6f, Role.Small | Role.Mid) },
            { "jackrat", K(3f, Role.Fast, true) }, { "hotdog", K(3.2f, Role.Fast) }, { "nigiri", K(3.6f, Role.Fast) }, { "staplegator", K(5f, Role.Fast) }, { "copycat", K(5f, Role.Fast) }, { "groupie", K(5f, Role.Fast) }, { "discjockey", K(6.5f, Role.Fast | Role.Mid) },
            { "brollybat", K(3.2f, Role.High, false, 1) }, { "klepto", K(3.4f, Role.High) }, { "icescream", K(3.8f, Role.High | Role.Shoot) }, { "spindoctor", K(4f, Role.High | Role.Help) }, { "talkinghead", K(6.5f, Role.High | Role.Shoot) },
            { "popper", K(3f, Role.Shoot) }, { "binbelly", K(3.2f, Role.Shoot | Role.Mid) }, { "knifeblock", K(4.2f, Role.Shoot | Role.Mid) }, { "yesman", K(4.4f, Role.Shoot | Role.Mid) }, { "bside", K(5f, Role.Help) },
            { "hothead", K(4.6f, Role.Mid) }, { "lockjaw", K(4.6f, Role.Mid) }, { "moptop", K(5f, Role.Mid) }, { "cartblanche", K(6.2f, Role.Mid | Role.Fast) }, { "boxershorts", K(6f, Role.Mid) }, { "stompers", K(7f, Role.Mid) },
            { "silverservice", K(7f, Role.Big | Role.Shoot) }, { "pinch", K(7f, Role.Big) }, { "wobble", K(8f, Role.Big) }, { "baggageclaim", K(8f, Role.Big) }, { "sucker", K(9f, Role.Big) }, { "coatcheck", K(9f, Role.Big) }, { "smoothie", K(10f, Role.Big) }, { "mrtick", K(10f, Role.Big) }, { "colonelkernel", K(10f, Role.Big) }, { "subwoofer", K(10f, Role.Big) }, { "coldsnap", K(11f, Role.Big) },
        };
        internal sealed class LineUp { public string Name, Line, Star, StarName, Say; public string[] Band, Big; public float Health = 1f, Full = 1f; public string Also; }
        /// <summary>Six bands. With what they bring along (socks out of a bag, kernels of the colonel) never more than eleven kinds are loaded.</summary>
        internal static readonly LineUp[] LineUps =
        {
            new LineUp { Name = "KITCHEN PUNKS", Line = "LOUD, GREASY, LATE", Band = new[] { "sunnyside", "popper", "knifeblock", "hotdog", "binbelly", "oddsock", "moptop", "yesman" }, Big = new[] { "smoothie", "silverservice" }, Star = "wokstar", StarName = "WOK STAR", Health = .8f, Full = 1.2f, Say = "b_wokstar_in" },
            new LineUp { Name = "BAD LUGGAGE", Line = "THEY CAME WITH TOO MUCH", Band = new[] { "oddsock", "baggagecase", "klepto", "jackrat", "staplegator", "cartblanche", "popper", "icescream" }, Big = new[] { "baggageclaim", "pinch" }, Star = "coatcheck", StarName = "COAT CHECK", Health = 1.9f, Full = 1.34f, Say = "r_07_coat" },
            new LineUp { Name = "COLD CUTS", Line = "SERVED ON ICE", Band = new[] { "icecube", "icescream", "nigiri", "brollybat", "groupie", "lockjaw", "hotdog", "knifeblock" }, Big = new[] { "wobble", "pinch" }, Star = "coldsnap", StarName = "COLD SNAP", Health = 1.5f, Full = 1.25f, Say = "r_f2_05_fridge" },
            new LineUp { Name = "OFFICE PARTY", Line = "SOMEBODY BROUGHT LAWYERS", Band = new[] { "kernel", "yesman", "staplegator", "copycat", "talkinghead", "klepto", "knifeblock" }, Big = new[] { "silverservice", "coatcheck" }, Star = "cease", Also = "desist", StarName = "CEASE AND DESIST", Health = .6f, Full = 1.3f, Say = "b_cease_in" },
            new LineUp { Name = "LOST TOYS", Line = "NOBODY CAME TO GET THEM", Band = new[] { "oddsock", "popstar", "boxershorts", "stompers", "sunnyside", "spindoctor", "copycat", "discjockey" }, Big = new[] { "sucker", "wobble" }, Star = "sircuddles", StarName = "SIR CUDDLES", Health = 1.5f, Full = 1.16f, Say = "r_09_toys" },
            new LineUp { Name = "HEAVY ROTATION", Line = "THE SAME SONG ALL NIGHT", Band = new[] { "kernel", "jackrat", "bside", "spindoctor", "discjockey", "nigiri", "hothead", "brollybat" }, Big = new[] { "mrtick", "subwoofer" }, Star = "bouncer", StarName = "THE BOUNCER", Health = 1.1f, Full = 1.1f, Say = "r_f3_10_dog" },
        };
        internal int Which { get; private set; } internal LineUp Band { get { return LineUps[Which]; } }
        internal override void Brought(PitTrip trip) { Which = Mathf.Clamp(Tonight >= 0 ? Tonight : trip.Beat, 0, 99) % LineUps.Length; trip.Beat = 0; }
        internal override string[] Cast { get { var l = new List<string>(Band.Band); l.AddRange(Band.Big); l.Add(Band.Star); if (Band.Also != null) l.Add(Band.Also); foreach (string k in l.ToArray()) foreach (string b in PitBrains.Make(k).Brood) if (!l.Contains(b)) l.Add(b); return l.ToArray(); } }
        internal override string[] Things { get { return new[] { "mirrorball", "drumkit", "bassamp", "amp", "party_bill_" + Which }; } }

        // ---------------------------------------------------------------- the questions

        internal sealed class Part { public Role Role; public float Share; public string Doors; public int Kinds = 1; }
        internal sealed class Recipe { public string Title, Line, Tunes; public Part[] Parts; public int From = 1; public float Pace = 1f, Crowd = 1f; public bool Dark, OneDoor, Gifts; }
        static Part P(Role role, float share, string doors, int kinds = 1) { return new Part { Role = role, Share = share, Doors = doors, Kinds = kinds }; }
        internal static readonly Recipe[] Recipes =
        {
            new Recipe { Title = "LITTLE ONES", Line = "THEY COME BY THE DOZEN", Tunes = "f1 f5 f9", Crowd = 1.5f, Pace = .6f, Parts = new[] { P(Role.Small, 1f, "vent gate", 2) } },
            new Recipe { Title = "WATCH YOUR ANKLES", Line = "LOOK AT THE VENTS", Tunes = "f2 f6 f10", Parts = new[] { P(Role.Small, .5f, "vent"), P(Role.Fast, .5f, "vent") } },
            new Recipe { Title = "OPEN HOUSE", Line = "EVERY DOOR IS OPEN", Tunes = "f1 f5 f9", Parts = new[] { P(Role.Mid, .7f, "gate", 2), P(Role.Small, .3f, "gate") } },
            new Recipe { Title = "HEADS UP", Line = "LOOK AT THE CEILING", Tunes = "f3 f7 f11", From = 2, Parts = new[] { P(Role.High, 1f, "high", 2) } },
            new Recipe { Title = "THE BALCONY", Line = "THEY THROW FROM ABOVE", Tunes = "f2 f6 f10", From = 2, Parts = new[] { P(Role.Shoot, .75f, "gal", 2), P(Role.Small, .25f, "gate") } },
            new Recipe { Title = "SPEED DATING", Line = "HIT AND MOVE ON", Tunes = "f4 f8 f12", From = 3, Pace = .8f, Parts = new[] { P(Role.Fast, 1f, "gate up", 2) } },
            new Recipe { Title = "ONE BIG, MANY SMALL", Line = "PICK ONE", Tunes = "f4 f8 f12", From = 4, Parts = new[] { P(Role.Big, .5f, "gate"), P(Role.Small, .5f, "vent gate") } },
            new Recipe { Title = "LIGHTS OUT", Line = "STAY WHERE YOU CAN SEE", Tunes = "f3 f7 f11", From = 4, Dark = true, Parts = new[] { P(Role.Fast, .6f, "gate vent"), P(Role.Small, .4f, "gate vent") } },
            new Recipe { Title = "CROSSFIRE", Line = "NEVER STAND STILL", Tunes = "f2 f6 f10", From = 4, Parts = new[] { P(Role.Shoot, 1f, "gate up", 2) } },
            new Recipe { Title = "THROUGH THE ROOF", Line = "WATCH THE CEILING HOLES", Tunes = "f1 f5 f9", From = 3, Parts = new[] { P(Role.Mid, .6f, "hole"), P(Role.Small, .4f, "hole") } },
            new Recipe { Title = "THE HELPER", Line = "ONE MAKES THEM STRONGER", Tunes = "f4 f8 f12", From = 4, Parts = new[] { P(Role.Help, .3f, "high gate"), P(Role.Mid, .7f, "gate", 2) } },
            new Recipe { Title = "TWO BODYGUARDS", Line = "GET ONE ALONE", Tunes = "f3 f7 f11", From = 6, Parts = new[] { P(Role.Big, .7f, "gate", 2), P(Role.Shoot, .3f, "up gal") } },
            new Recipe { Title = "ONE DOOR", Line = "THEY ALL USE ONE DOOR", Tunes = "f1 f5 f9", From = 3, OneDoor = true, Pace = .8f, Parts = new[] { P(Role.Mid, .5f, "gate"), P(Role.Fast, .5f, "gate") } },
            new Recipe { Title = "UPSTAIRS, DOWNSTAIRS", Line = "TWO FLOORS, ONE OF YOU", Tunes = "f2 f6 f10", From = 5, Parts = new[] { P(Role.Shoot, .4f, "up gal"), P(Role.Mid, .6f, "gate") } },
            new Recipe { Title = "TIP JAR", Line = "THEY ALL BROUGHT A GIFT", Tunes = "f4 f8 f12", From = 6, Gifts = true, Parts = new[] { P(Role.Mid, .6f, "gate"), P(Role.Small, .4f, "vent") } },
        };

        // ---------------------------------------------------------------- numbers to turn in the laboratory

        internal static float Purse0 = 9f, PurseMore = 2.8f, PurseSwell = .05f, Press0 = 9f, PressMore = 1.5f, Tough = .04f, Bite = .07f, BiteSwell = .006f, Crew = 4f, Quick = .012f, FriendsMore = .5f; /// <summary>Alive at once, alone and with one, two, three friends.</summary>
        static readonly int[] AtOnce = { 9, 11, 13, 14 };
        internal static float Purse(int wave) { return Purse0 + PurseMore * (wave - 1) + PurseSwell * (wave - 1) * (wave - 1); }
        /// <summary>The same level, a little meaner with every wave: more of them attack at once, they hit harder and warn a little shorter. Every machine does this by itself, so a friend's body hurts by the same rule.</summary>
        void Meaner(int wave)
        {
            if (usual == null || System.Array.IndexOf(PitLevel.All, Run.Level) >= 0) usual = Run.Level; /* also when somebody chose another one on the pause page */ int w = Mathf.Max(0, wave - 1); Run.Level = w == 0 ? usual : new PitLevel { Name = usual.Name, Health = usual.Health, Lead = usual.Lead, Damage = usual.Damage * (1f + Bite * w + BiteSwell * w * w), Tell = Mathf.Max(usual.Tell * .72f, usual.Tell * (1f - Quick * w)), Melee = usual.Melee + (int)(w / Crew), Ranged = usual.Ranged + (int)(w / (Crew * 1.4f)) };
        }
        PitLevel usual;
        float Friends { get { return 1f + FriendsMore * (Run.Players - 1); } } float Hardness(int wave) { return 1f + Tough * Mathf.Max(0, wave - 8) + .1f * Mathf.Max(0, wave - 15); }

        // ---------------------------------------------------------------- the evening

        protected override Beat[] Write() { return new[] { B("01", "coin slot", Lobby), B("02", "party", Party) }; }

        IEnumerator Lobby()
        {
            Tell("room", Index("01")); Cue("lobby"); Heat(0f); Tell("poster", Which); yield return .6f; Slam("TONIGHT", Band.Name); Goal("TAKE ONE"); Give("brolly", "rack1", true); Give("gun:px4", "rack2", true);
            float t = 0f; while (!Everybody("brolly") && !Everybody("gun:px4") && t < 40f) { t += Dt; yield return null; } yield return 1f; Goal("GO IN");
        }

        internal int Wave, Best; internal bool Over; int last = -1, before = -1, tune, ringer; float quietFor; readonly List<string> lately = new List<string>(); readonly List<int> offered = new List<int>(); readonly List<string> armory = new List<string>(); int lucky; bool sold;
        IEnumerator Party()
        {
            yield return Enter("02"); Tell("open", 1); Wave = 0; Slam(Band.Name, Band.Line); Cue("calm1"); Goal("FIND YOUR SPOT"); yield return 4.5f;
            while (true) { Wave++; if (Wave > 1) yield return Break(); yield return Round(); }
        }

        /// <summary>The record changes, the fallen get up, late friends come in, and the bar gives everybody one thing.</summary>
        IEnumerator Break()
        {
            bool star = (Wave - 1) % 5 == 0; Tell("check", At); Tell("break", Wave, (Wave - 1) % 6); Cue(star ? "mosh" : Wave % 2 == 0 ? "calm1" : "calm2"); Heat(.1f); yield return .9f; Goal("TAKE ONE FROM THE BAR"); Errand = Mark("bar1"); Offer(); if (star) { Give("soda", "item1"); Give("tape", "item4"); }
            bool call = star && Wave > 15, first_ = call && !sold; if (first_) { sold = true; Tell("sold", 1); Slam("SOLD OUT", "LEAVE BY THE DOOR, OR STAY"); Sting("win", 6f); } else if (call) Slam("LAST CALL", "LEAVE BY THE DOOR, OR STAY"); if (call) OpenTo("01");
            for (float t = 0f; t < (call ? 16f : 10.2f); t += Dt) { if (call && Inside(Index("01"))) { Tell("over", Wave - 1, Kills, Vector3.zero, Band.Name); yield return 1f; Tell("done"); yield break; } if (t > (call ? 12f : 7.5f) && Served()) break; yield return null; }
            if (call) { Tell("move", RoomNow, 1); Tell("door", Run.Floor.Doors.IndexOf(Run.Floor.DoorBetween(RoomNow, Index("01"))), 0); } Tell("shut"); Errand = null; yield return .3f;
        }
        bool Served() { foreach (var i in Run.Items.All) if (!i.Gone && AtBar(i.At)) foreach (var b in Run.Bodies) if (b.Standing && b.Owned && !i.Had.Contains(b.Index)) return false; return true; }

        static readonly string[][] Armory = { new[] { "pan", "cleaver", "gun:uzis", "gun:1911", "gun:tec9" }, new[] { "gun:m1014", "gun:mp5", "gun:magnum", "gun:hand50", "gun:lever", "gun:ump", "gun:katana", "axe", "records", "micdrop", "cleaver" }, new[] { "gun:pump12", "gun:p90", "gun:akm", "gun:m60", "shirtgun", "hotsauce", "theremin", "axe" } };
        /// <summary>One sticker for sure, one thing to hit with most of the time, and something that helps whoever is hurt.</summary>
        void Offer()
        {
            int count = Mathf.Min(5, 3 + lucky); var gifts = new List<string>(); int tier = Wave < 4 ? 0 : Wave < 8 ? 1 : 2; bool arm = Wave <= 4 || Dice.NextDouble() < .6; gifts.Add(Sticker(gifts));
            if (arm) { if (armory.Count == 0 || Wave == 4 || Wave == 8) { armory.Clear(); armory.AddRange(Armory[tier]); if (tier == 2) armory.AddRange(Armory[1]); } int i = Dice.Next(armory.Count); gifts.Add(armory[i]); armory.RemoveAt(i); }
            float low = 100f; foreach (var b in Run.Bodies) if (b.Here) low = Mathf.Min(low, b.Down ? 40f : b.Health); if (Wave > 2 && Dice.NextDouble() < (low < 60f ? .8 : .35)) gifts.Add(low < 60f ? "gift_soda" : Dice.Next(2) == 0 ? "gift_ammo" : "gift_tape"); while (gifts.Count < count) gifts.Add(Sticker(gifts)); while (gifts.Count > count) gifts.RemoveAt(gifts.Count - 1);
            for (int i = gifts.Count - 1; i > 0; i--) { int j = Dice.Next(i + 1); string s = gifts[i]; gifts[i] = gifts[j]; gifts[j] = s; } int first = count <= 3 ? 2 : 1; for (int i = 0; i < gifts.Count; i++) { string mark = "gift" + (first + i); var at = Mark(mark); at.y = Center.y + Table; Run.Items.Put(gifts[i], at, MarkYaw(mark), false); }
        }
        const float Table = .77f; // the marks lie on the floor, the gifts on the small tables
        string Sticker(List<string> but)
        {
            if (offered.Count == 0) for (int i = 0; i < PitWear.Kinds; i++) if (i != PitWear.Lucky || lucky < 2) offered.Add(i); for (int tries = 0; ; tries++) { int k = Dice.Next(offered.Count); string name = PitWear.Front + PitWear.Ids[offered[k]]; bool full = true; foreach (var b in Run.Bodies) if (b.Here && (b.Wear == null || !b.Owned || !b.Wear.Full(offered[k]))) full = false; if (tries < 20 && (full || but.Contains(name))) continue; offered.RemoveAt(k); return name; }
        }

        // ---------------------------------------------------------------- one wave

        sealed class Unit { public string What, Doors, Loot; public int Variant; public float Cost, Health = 1f; public bool Pair; }
        bool on; float sinceKill;
        IEnumerator Round()
        {
            if (Wave % 5 == 0) { yield return StarRound(); yield break; }
            var able = new List<int>(); for (int i = 0; i < Recipes.Length; i++) if (i != last && i != before && Recipes[i].From <= Wave && Playable(Recipes[i])) able.Add(i); int pick = able[Dice.Next(able.Count)]; before = last; last = pick; var r = Recipes[pick]; var tunes = r.Tunes.Split(' ');
            var units = Fill(r); int trick = r.Dark ? 3 : Wave >= 3 && Dice.NextDouble() < .6 ? Trick() : 0; Tell("wave", Wave, pick); Cue(tunes[tune++ % tunes.Length]); Heat(-1f); Slam(r.Title, "WAVE " + Wave); Goal(r.Line); yield return NextBeat(4); on = sending = true; yield return Together(Fight(units, r), Tricks(trick)); on = false; Clear();
        }
        void Clear() { Tell("trick", 0); Goal(""); Sting("clear", 1.2f); }
        /// <summary>The headliner has its own light and its own music, and from the tenth wave on it does not come alone.</summary>
        IEnumerator StarRound()
        {
            int nth = Wave / 5; var b = Band; bool big = nth >= 3; Tell("wave", Wave, -1); Cue("big" + ((nth - 1) % 3 + 1)); Heat(-1f); Dim(.55f, 1f); Tell("star", 1); Slam(big ? "THE BIG ONE" : b.StarName, big ? b.StarName + " AND A FRIEND" : "WAVE " + Wave); if (b.Say != null) Say(b.Say); Goal(big ? "BOTH OF THEM" : "THE HEADLINER"); yield return NextBeat(4); on = true;
            float health = b.Health * (.8f + .3f * nth) * (nth > 3 ? 1f + .15f * (nth - 3) : 1f); string door = Far("gate"); Noise("door_open", Mark(door)); Star(b.Star, door, health); if (b.Also != null) { yield return 1f; Star(b.Also, Far("gate", door), health); }
            var units = new List<Unit>(); if (big) units.Add(new Unit { What = b.Big[Dice.Next(b.Big.Length)], Doors = "gate", Cost = 0f, Health = 1.7f }); float purse = nth == 1 ? 5f : Purse(Wave) * .4f; units.AddRange(Some(Role.Small, purse, "vent gate", 1)); if (nth > 1) units.AddRange(Some(nth % 2 == 0 ? Role.Shoot : Role.Fast, purse * .6f, nth % 2 == 0 ? "gal up" : "gate", 1)); Load(units);
            yield return big ? 5f : 12f; yield return Fight(units, new Recipe { Pace = big ? 1.4f : 1.8f }); on = false; Tell("star", 0); Dim(1f, 1f); Clear(); Tell("cheer", Wave);
        }
        void Star(string kind, string door, float health) { var f = Run.Spawn(kind, Mark(door), MarkYaw(door), 0, RoomNow, health); if (f != null) Tell("spot", f.Id); }

        bool Has(Role role) { foreach (string k in Band.Band) if ((Kinds[k].Role & role) != 0) return true; if (role == Role.Big) return true; return false; }
        bool Playable(Recipe r) { foreach (var p in r.Parts) if (!Has(p.Role)) return false; return true; }
        List<Unit> Fill(Recipe r)
        {
            float purse = Purse(Wave) * Band.Full * Friends * (r.Gifts ? .85f : 1f); var parts = new List<List<Unit>>(); float spent = 0f, planned = 0f; foreach (var p in r.Parts) { planned += purse * p.Share; var l = Some(p.Role, planned - spent, p.Doors, p.Kinds); foreach (var u in l) spent += u.Cost * (u.Pair ? 2f : 1f); parts.Add(l); }
            var all = new List<Unit>(); var at = new int[parts.Count]; while (true) { int best = -1; float least = 2f; for (int i = 0; i < parts.Count; i++) if (at[i] < parts[i].Count) { float share = (at[i] + .5f) / parts[i].Count; if (share < least) { least = share; best = i; } } if (best < 0) break; all.Add(parts[best][at[best]++]); }
            float health = Hardness(Wave); foreach (var u in all) u.Health *= health; if (r.Gifts) for (int i = 0; i < all.Count; i += 2) all[i].Loot = i % 6 == 0 ? "soda" : i % 6 == 2 ? "ammo" : "tape"; else Load(all); return all;
        }
        /// <summary>What they carry: rounds first, then something to drink.</summary>
        void Load(List<Unit> all) { int n = 1 + Mathf.Min(3, Wave / 3); for (int i = 0; i < n && all.Count > 0; i++) all[Mathf.Min(all.Count - 1, (int)((i + .6f) * all.Count / n))].Loot = i % 2 == 0 ? "ammo" : i % 4 == 1 ? "soda" : "tape"; }
        List<Unit> Some(Role role, float purse, string doors, int kinds)
        {
            var able = new List<string>(); foreach (string k in role == Role.Big ? Band.Big : Band.Band) if ((Kinds[k].Role & role) != 0) able.Add(k); var chosen = new List<string>(); while (chosen.Count < kinds && able.Count > 0) { string k = able[Dice.Next(able.Count)]; if (able.Count > kinds - chosen.Count && lately.Contains(k)) { able.Remove(k); if (able.Count + chosen.Count >= kinds) continue; able.Add(k); } able.Remove(k); chosen.Add(k); }
            foreach (string k in chosen) { lately.Remove(k); lately.Add(k); } while (lately.Count > 5) lately.RemoveAt(0); var l = new List<Unit>(); if (chosen.Count == 0) return l; for (int i = 0; ; i++) { string what = chosen[i % chosen.Count]; var k = Kinds[what]; float cost = k.Cost * (k.Pair ? 2f : 1f); if (l.Count > 0 && cost * .6f > purse) break; purse -= cost; string from = what == "talkinghead" ? "hang" : (k.Role & Role.High) != 0 && doors != "hole" && doors != "vent" ? "high" : doors; l.Add(new Unit { What = what, Doors = from, Cost = k.Cost, Pair = k.Pair, Variant = k.Variant }); if (purse <= 0f || l.Count > 40) break; } return l;
        }

        IEnumerator Fight(List<Unit> units, Recipe r)
        {
            int most = AtOnce[Mathf.Clamp(Run.Players, 1, 4) - 1]; float press = (Press0 + PressMore * (Wave - 1)) * Friends; string one = r.OneDoor ? Far("gate") : null; if (one != null) Tell("door!", 0, 0, Mark(one)); int next = 0; float began = Run.Clock, moved = Run.Clock; int alive = Run.Alive; float hurt = Hurt();
            while ((sending = next < units.Count) || Run.Alive > 0)
            {
                float now = Hurt(); if (Run.Alive != alive || Mathf.Abs(now - hurt) > .5f) { moved = Run.Clock; alive = Run.Alive; hurt = now; } float stale = Run.Clock - moved, clock = Run.Clock - began; state = "fight " + next + "/" + units.Count + " clock " + clock.ToString("0") + " stale " + stale.ToString("0");
                if (next < units.Count)
                {
                    var u = units[next]; float load = 0f; foreach (var f in Run.Foes) if (!f.Dead) { Kind k; load += Kinds.TryGetValue(f.Kind, out k) ? k.Cost : 6f; } int n = u.Pair ? 2 : 1;
                    if (Run.Alive + n <= most && (Run.Alive <= 1 || load + u.Cost * n <= press * r.Crowd)) { Send(u, one); next++; alive = Run.Alive; moved = Run.Clock; yield return Mathf.Max(.25f, u.Cost * n * .28f) * r.Pace * (.75f + .5f * (float)Dice.NextDouble()); continue; }
                }
                // The last one hides or got lost: the party goes on without it.
                if (next >= units.Count && (Run.Alive <= 2 && stale > 25f || stale > 50f) || clock > 200f) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up * 2f); break; }
                yield return .1f;
            }
            sending = false; state = "fought";
        }
        string state = ""; internal string State { get { return state + " at " + At + " on " + on + " sending " + sending + " done " + Done + " alive " + Run.Alive; } }
        float Hurt() { float sum = 0f; foreach (var f in Run.Foes) if (!f.Dead) sum += f.Hp; return sum; }
        readonly Dictionary<string, int> turn = new Dictionary<string, int>(StringComparer.Ordinal);
        void Send(Unit u, string one)
        {
            var sets = u.Doors.Split(' '); string set = sets[Dice.Next(sets.Length)], mark = one ?? Next(set); var at = Mark(mark); float yaw = MarkYaw(mark); var side = Quaternion.Euler(0, yaw, 0) * Vector3.right; if (set == "gate" || set == "up") Noise("door_open", at, .5f); else if (set == "hole") Noise("whistle_fall", at, .6f); else if (set == "vent") Noise("thump", at, .6f); Tell("in", 0, 0, at, set);
            for (int i = 0; i < (u.Pair ? 2 : 1); i++) { var f = Run.Spawn(u.What, at + side * (u.Pair ? i * 1.1f - .55f : set == "vent" || set == "high" || set == "hang" ? 0f : ((float)Dice.NextDouble() - .5f) * 1.4f), yaw, set == "hole" && u.What == "oddsock" ? 3 : u.Variant, RoomNow, u.Health); if (f != null && set == "hole" && !f.Flying && u.What != "oddsock") { f.Set(PitMood.Air, true); drops.Add(new Drop { Who = f }); } if (f != null && u.Loot != null && i == 0) { f.Loot = u.Loot; Run.Net?.Tell("loot", f.Id, 0, Vector3.zero, u.Loot); } }
        }
        sealed class Drop { public PitFoe Who; public float Speed; } readonly List<Drop> drops = new List<Drop>();
        /// <summary>Host: whoever comes through the ceiling falls down here (their own legs only know the floor), and a suitcase without its BAGGAGE CLAIM shuffles after you by itself.</summary>
        void Falls(float dt)
        {
            if (!Run.Host) return; for (int i = drops.Count - 1; i >= 0; i--)
            {
                var d = drops[i]; if (d.Who.Dead || !Run.Foes.Contains(d.Who)) { drops.RemoveAt(i); continue; } float floor = Run.OnFloor(d.Who.Pos).y; d.Speed += 14f * dt; d.Who.Pos.y = Mathf.Max(floor, d.Who.Pos.y - d.Speed * dt); if (d.Who.Pos.y > floor + .02f) continue;
                d.Who.Set(PitMood.Air, false); drops.RemoveAt(i); Noise("thump", d.Who.Pos, .8f); Tell("in", 0, 0, d.Who.Pos, "land");
            }
            foreach (var f in Run.Foes)
            {
                var suitcase = f.Dead || f.Kind != "baggagecase" ? null : f.Brain as Brains.BaggageCase; if (suitcase == null || suitcase.Head != null || f.Is(PitMood.Air)) continue; PitBody near = null; float least = 99f, left; foreach (var b in Run.Bodies) if (b.Standing) { float d = (b.Feet - f.Pos).magnitude; if (d < least) { least = d; near = b; } }
                if (near == null) continue; f.Face(near.Feet); var step = Run.Apart(f) * dt; if (!f.Is(PitMood.Open | PitMood.Stunned) && least > 1.7f) step += Run.Floor.Nav.Way(f.Pos, near.Feet, false, out left) * (1.9f * dt); step.y = 0f; if (step == Vector3.zero) continue; var nav = Run.Floor.Nav; var to = f.Pos + step; if (!nav.Walkable(to)) to = f.Pos + new Vector3(step.x, 0, 0); if (!nav.Walkable(to)) to = f.Pos + new Vector3(0, 0, step.z); int n; if (!nav.Walkable(to)) { if (nav.Walkable(f.Pos) || (n = nav.Nearest(f.Pos, 3f)) < 0) continue; to = Vector3.MoveTowards(f.Pos, nav.Place(n), 2f * dt); } float y; if (nav.Floor(to, out y)) to.y = y; f.Pos = to;
            }
        }
        /// <summary>One mark of a kind after the other, not the one somebody stands on.</summary>
        string Next(string set) { int n = Marks(set), i; turn.TryGetValue(set, out i); for (int tries = 0; tries < n; tries++) { string mark = set + (i++ % n + 1); if (Nearest(Mark(mark)) > 3.4f || tries == n - 1) { turn[set] = i; return mark; } } return set + "1"; }
        string Far(string set, string but = null) { string best = set + "1"; float most = -1f; for (int i = 1; i <= Marks(set); i++) { string mark = set + i; if (mark == but) continue; float d = Nearest(Mark(mark)) + (float)Dice.NextDouble() * 4f; if (d > most) { most = d; best = mark; } } return best; }
        float Nearest(Vector3 at) { float least = 99f; foreach (var b in Run.Bodies) if (b.Standing) least = Mathf.Min(least, PitNav.Flat(b.Feet - at).magnitude); return least; }

        // ---------------------------------------------------------------- the end of the evening

        internal const int Early = 5; internal const float AgainIn = 5f; internal int Kills { get { int n = 0; foreach (var k in Run.Tally) n += k.Value; return n - killsBefore; } } int killsBefore; /// <summary>The last wave that really began (Wave already counts the next one while the bar is open).</summary>
        internal int Fought; internal int Reached { get { return Mathf.Max(1, Fought); } }
        /// <summary>Everybody is down. Whoever wears ENCORE gets three seconds first. Then the evening is over: early on the party starts again by itself, later the results come.</summary>
        protected override bool AllDown(float t)
        {
            if (At == 0) return base.AllDown(t); float wait = Everybody("sticker_encore") ? 4.2f : Run.Quiet ? .2f : 2.6f; if (t < wait) return false; if (!Over) { Over = true; Tell("over", Reached, Kills, Vector3.zero, Band.Name); }
            if (Run.Quiet) return false; if (Reached < Early) return t > wait + AgainIn; if (t > wait + 1.5f && !Done) Tell("done"); return false;
        }
        internal override void Asked(string word, int a, Vector3 v, string text, PitBody from) { if (word == "lucky") lucky = Mathf.Max(lucky, a); else if (word == "treat") Run.Items.Drop("soda", v + Vector3.up * .3f); else base.Asked(word, a, v, text, from); }
        internal override Vector3? PilotGoal(PitBody b) { return Errand; }
    }
}
#endif
