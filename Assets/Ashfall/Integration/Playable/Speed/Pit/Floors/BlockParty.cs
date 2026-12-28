#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitFloorsAll
    {
        static partial void Floor9(Dictionary<string, Func<PitScript>> table);
        static partial void Floor9(Dictionary<string, Func<PitScript>> table) { table["block-party"] = () => new Floors.BlockParty(); }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Floors
{
    using Brains;

    /// <summary>
    /// Floor 9, BLOCK PARTY: a city at night that has lost THE BEAT, because KING CONGA, a gorilla as tall as an office block, found it, and nobody ever asked him to join a band.
    /// One new thing per room: the grapple, rings up a fire escape, hook to hook over the street, a train that runs, washing machines that are drums, traffic lights as a weapon, a lift that stops at five parties, a window cleaner's lift with two ropes, four plugs, a giant to climb, and one finger to shake.
    /// This file tells the story (host); BlockPartyShow.cs does what every machine sees and feels by itself, BlockPartyRide.cs what rolls, falls and drums; BlockPartyCoach.cs knows hands, buttons and the test players.
    /// </summary>
    internal sealed partial class BlockParty : PitScript
    {
        internal override string Slug { get { return "block-party"; } } internal override string Title { get { return "BLOCK PARTY"; } } internal override int Number { get { return 10; } } internal override float ParMinutes { get { return 18f; } } internal override string Club { get { return "axe"; } } internal override bool Grooves { get { return true; } } internal override bool HooksAnywhere { get { return true; } }
        internal override string[] Cast { get { PitBrains.Has("jaywalker"); /* the borrowed noises have to be known before the sounds are loaded */ TrafficJam.Cars(); return new[] { "jaywalker", "taxidermy", "alleygator", "skyscraper", "watch", "firehydra", "trafficjam", "kingconga", "oddsock", "moptop", "icecube", "klepto", "popper", "yesman" }; } }
        internal override string[] Things { get { return new[] { "grapple", "claw", "hookring", "trafficlight", "washer", "washerdoor", "plug", "outlet", "tank", "rope2", "car1", "car2", "car3", "car4", "jackhammer", "brake", "piano", "ticket", "lamp_red", "drink", "disc", "door_elevator" }; } }
        protected override Beat[] Write()
        {
            return new[] { B("01", "rush hour", RushHour), B("02", "alley gator", Alley), B("03", "over the top", OverTheTop), B("04", "the night train", Express), B("05", "the laundromat", Laundry), B("06", "TRAFFIC JAM", Jam), B("07", "five parties", GoingUp), B("08", "the window seat", WindowSeat), B("09", "four plugs", SoundCheck), B("10", "KING CONGA", Drummer), B("10", "up his back", Climb), B("11", "sit in", SitIn) };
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
            if (!Inside(to)) { OpenTo(room); Tell("bound", to); float t = 0f; bool said = false; while (!Inside(to) && !Any(to)) { t += Dt; if (!said && t > Help) { said = true; Say("r_f4_arrows"); } if (t > Enough) { Lift(); Tell("move", to, 1); break; } if (Alone_ && t % 20f < Dt && t > 10f) foreach (var b in Run.Bodies) Debug.Log("PARTY far from " + room + " after " + Mathf.RoundToInt(t) + " s: " + (b.Feet - PitStage.Home).ToString("0.0") + " box " + Run.Floor.BoxAt(b.Feet) + " net " + Run.Floor.Nav.RoomAt(b.Feet) + (b is PitPuppet p ? " " + p.Pilot.Doing + ", " + p.Pilot.Where : "")); yield return null; } }
            var way = RoomNow >= 0 ? Run.Floor.DoorBetween(RoomNow, to) : null; yield return Enter(room); if (way != null && way.Open) { for (float t = 0f; t < 3f; t += Dt) { bool free = Inside(to); foreach (var b in Run.Bodies) free &= !b.Standing || PitNav.Flat(b.Feet - way.At).magnitude > .9f; if (free) break; yield return null; } Tell("door", Run.Floor.Doors.IndexOf(way), 0); } int here = Index(room); if (!Inside(here)) Tell("move", here, 1); Errand = null; if (cue != "") Cue(cue); Goal(goal); if (tries >= 2) { Supply("tape", "item2"); Supply("soda", "item2"); }
        }
        IEnumerator Breath(float seconds, string gift = null, string mark = null) { Sting("clear"); Goal(""); if (gift != null) Supply(gift, mark); yield return seconds; }
        void Tale(string line) { if (!Again) Say(line); }
        /// <summary>One of a kind near somebody, three in the whole room; what was left behind in another one does not count, nor what nobody fetched for long.</summary>
        /// <summary>As long as somebody fights there is a box of rounds near them (08 and the elevator have their own on board).</summary>
        void Stores(float dt) { if (Here == "07" || Here == "08" || Here == "11" || Alive_ == 0) { stores9 = 0f; return; } if ((stores9 += dt) < 13f) return; stores9 = 0f; if (HasMark("item1")) Supply("ammo", Near_(Row("item", 1, 4), 3f)); } float stores9;
        void Supply(string what, string mark) { int n = 0; foreach (var i in Run.Items.All) { if (i.Gone || i.What != what || i.Age > 45f || i.Had.Count > 0 || Run.Floor.RoomAt(i.At) != RoomNow) continue; if (++n >= 3) return; foreach (var b in Run.Bodies) if (b.Standing && Vector3.Distance(b.Feet, i.At) < 16f) return; if (HasMark(mark) && Vector3.Distance(Mark(mark), i.At) < 2f) return; } if (HasMark(mark)) Give(what, mark); }
        void Lift() { Say("r_f4_lift"); }
        bool All(Func<PitBody, bool> test) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing) { any = true; if (!test(b)) return false; } return any; }
        bool Some(Func<PitBody, bool> test) { foreach (var b in Run.Bodies) if (b.Standing && test(b)) return true; return false; }
        int Left(string kind) { int n = 0; foreach (var f in Run.Foes) if (!f.Dead && f.Kind == kind) n++; return n; }
        /// <summary>Whoever still has to be beaten: not washing machines and traffic lights.</summary>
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
            int had = -1; float still = 0f, t = 0f; bool said = false; while (Alive_ > left && t < most) { t += Dt; Lonely(); if (Alive_ != had) { had = Alive_; still = 0f; } else still += Dt; if (!said && still > Help * .6f) { said = true; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) { Tell("point", 1, 0, f.Middle); if (Run.Quiet) Note("left in " + Here + ": " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0") + " " + f.Rig.Action); break; } } if (still > Enough * .6f) { foreach (var f in Run.Foes.ToArray()) if (!f.Dead && !f.Brain.Thing) { if (Run.Quiet) Debug.Log("PARTY crew takes " + f.Kind + " at " + (f.Pos - PitStage.Home).ToString("0.0")); Run.Kill(f, -1, Vector3.up); } break; } yield return null; } if (said) Tell("point", 0);
        }
        /// <summary>Something hands have to do (BlockPartyCoach). Goes on when it is done; after a while the crew helps.</summary>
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
        IEnumerator Stream(string kinds, int total, int most, float every, params string[] from) { var who = kinds.Split(','); int all = Share_(total), n = 0; while (n < all) { Lonely(); if (Alive_ < Most_(most)) { Foe(who[n % who.Length], Far_(from)); n++; yield return every * (.7f + .6f * (float)Dice.NextDouble()); } else yield return .15f; } }
        float alone9; int late9; /// <summary>Over the roofs one can fly away from everybody: then one of them comes down the nearest rope.</summary>
        void Lonely() { if (Here != "03" || Alive_ == 0) { alone9 = 0f; late9 = 0; return; } PitBody who = null; foreach (var b in Run.Bodies) { if (!b.Standing) continue; float d = 1e9f; foreach (var f in Run.Foes) if (!f.Dead && !f.Brain.Thing) d = Mathf.Min(d, Vector3.Distance(f.Middle, b.Chest)); if (d > 23f) { who = b; break; } } if (who == null) { alone9 = 0f; return; } if (alone9 <= 0f) alone9 = Run.Clock; if (Run.Clock - alone9 < 3.5f || late9 >= 6 || Alive_ >= Most_(6)) return; alone9 = 0f; late9++; string best = null; float least = 1e9f; for (int i = 1; i <= 6; i++) { float d = Vector3.Distance(Mark("rope" + i), who.Chest); if (d < least) { least = d; best = "rope" + i; } } if (best != null) Hang(best); }
        static string[] Row(string prefix, int from, int to) { var r = new string[to - from + 1]; for (int i = from; i <= to; i++) r[i - from] = prefix + i; return r; }
        /// <summary>A gun in sight, ammunition behind it.</summary>
        IEnumerator Gun(string near, params string[] guns) { yield return Arm(Pull(guns), near, null, "{grip}: TAKE THE GUN", 18f, true); }
        /// <summary>A window cleaner at the wall below the edge of a roof.</summary>
        PitFoe Hang(string rope, float down = 2.6f) { var at = Mark(rope); float yaw = MarkYaw(rope); return Run.Spawn("skyscraper", at + Quaternion.Euler(0f, yaw, 0f) * Vector3.forward * .95f + Vector3.down * down, yaw, 0, RoomNow); }
        string[] Free9(params string[] marks) { var free = new List<string>(); foreach (string m in marks) { bool used = false; var at = Mark(m); foreach (var f in Run.Foes) used |= !f.Dead && f.Kind == "skyscraper" && PitNav.Flat(f.Pos - at).magnitude < 5f; if (!used) free.Add(m); } return free.Count > 0 ? free.ToArray() : marks; }
        PitFoe Up9(string mark) { return Run.Spawn("skyscraper", Mark(mark), MarkYaw(mark), 0, RoomNow); }
        /// <summary>Has anybody of us flown on the hook since then?</summary>
        int Flown() { int n = 0; foreach (var b in Run.Bodies) { var h = Hook_(b); if (h != null) n += h.Lands + h.Hangs; } return n + flights; } int flights;
        static PitHook Hook_(PitBody b) { var you = b as PitSelf; if (you != null) return you.Hooks; var p = b as PitPuppet; return p == null || p.Pilot == null ? null : p.Pilot.Rope; }

        // ---------------------------------------------------------------- 01: a jam since Tuesday, and THE GRAPPLE

        IEnumerator RushHour()
        {
            yield return Come("01", "rushhour", ""); Heat(0f); Tale("r_f9_01_hello"); yield return Again ? .3f : 3.4f; Tale("n_f9_01_jam"); yield return Gun("start1", "hand50", "1911", "magnum", "tec9"); Supply("ammo", "item1"); Heat(-1f); Slam("RUSH HOUR", "SINCE TUESDAY", false); Tale("r_f9_01_jay"); Goal("SHOOT THE JAYWALKERS");
            yield return Stream("jaywalker", 8, 4, .9f, "walk1", "walk4", "foe4", "foe3", "walk2", "walk3"); yield return Clear(1); Supply("soda", "item2");
            Slam("TAXIDERMY", "SOMEBODY STUFFED A TAXI", false); Tale("r_f9_01_taxi"); Goal("SIDESTEP, SHOOT HIS METER"); Foe("taxidermy", "taxi3"); yield return 5f; Foe("jaywalker", "walk1"); if (!Easy) Foe("jaywalker", "walk4"); yield return Clear(); Supply("ammo", "item3");
            // The hook hangs under the crane, over the last van.
            var gift = Mark("gift"); Stand("gift", "grapple", gift + Vector3.up * 1.15f, 180f); Tell("f9gift", 1); Sting("sting", 1.5f); Tale("r_f9_01_hook"); Goal("{grip}: TAKE THE HOOK"); Look(gift + Vector3.up * 2f, 2.5f); yield return Reach(gift, 0f, b => PitNav.Flat(b.Feet - gift).magnitude < 1.7f && b.Feet.y > gift.y - 1f, "r_f4_arrows", 60f); Tell("f9gift", 0); Away("gift"); Give(PitPowers.Hook); Noise("pickup_item", gift + Vector3.up, 1f); Slam("THE GRAPPLE", "THE WHEEL PUTS IT AWAY"); Tale("r_f9_01_door"); yield return Again ? .4f : 1.6f;
            Goal("{hook}: HIS DOOR"); Foe("taxidermy", "taxi2"); yield return 4f; if (!Easy) Foe("jaywalker", "walkb1"); Foe("jaywalker", "walkb4"); yield return Clear(); Supply("soda", "item3");
            Rings(1, 2); int had = Flown(); Tale("r_f9_01_any"); Goal("{hook}: ANY WALL, ANY ROOF"); Slam("HOOK ON", "ANY WALL, ANY ROOF, ANY RING"); Errand = Mark("land1"); for (float t = 0f; t < (Alone_ ? 9f : 40f) && Flown() == had; t += Dt) yield return null; Errand = null; if (Flown() > had) yield return 1.5f; yield return Breath(.4f, "ammo", "item4"); Goal("INTO THE ALLEY");
        }

        // ---------------------------------------------------------------- 02: straight up

        IEnumerator Alley()
        {
            yield return Come("02", "alley", ""); Give(PitPowers.Hook); Supply("ammo", "foe2"); for (int i = 1; i <= 3; i++) Give("drink", "steam" + i); Slam("ALLEY GATOR", "THAT LID JUST BLINKED", false); Tale("r_f9_02_gator"); Goal("{grip}: THROW A DRINK IN"); Foe("alleygator", "lid2"); yield return 7f; Foe("jaywalker", "foe4"); yield return Clear(); Tale("n_f9_02_lid"); Supply("drink", "steam1"); Supply("ammo", "foe3"); Goal("FEED THEM ANYTHING"); Foe("alleygator", "lid1"); yield return 2f; Foe("alleygator", "lid4"); if (!Easy) { Foe("skyscraper", "high3"); yield return 3f; Foe("jaywalker", "foe8"); } yield return Clear(); Supply("soda", "item2");
            Rings(1, 5); Supply("ammo", "item2"); Slam("GOING UP", "HOOK TO HOOK"); Tale("r_f9_02_up"); Goal("{hook}: NEXT RING"); Foe("alleygator", "lid5"); Foe("skyscraper", "high4"); yield return 3f; Foe("jaywalker", "foe6"); yield return Together(Clear(), Later(14f, () => Foe("alleygator", "lid6"))); Supply("ammo", "item4"); yield return Breath(.6f, "soda", "item4"); Goal("UP TO THE ROOF");
        }
        IEnumerator Later(float seconds, Action what) { for (float t = 0f; t < seconds && Alive_ > 1; t += Dt) yield return null; what(); yield return Clear(); }

        // ---------------------------------------------------------------- 03: over the roofs

        IEnumerator OverTheTop()
        {
            yield return Come("03", "rooftops", ""); Give(PitPowers.Hook); Rings(1, 9); Tell("f9king", 1, 0, Mark("king"), "druml"); Heat(.2f); Look(Mark("king") + Vector3.up * 34f, 4f); Tale("r_f9_03_king"); Slam("OVER THE TOP", "THAT IS HIM, BACK THERE"); yield return Again ? .5f : 3.4f; yield return Gun("item1", "mp5", "ump", "vec", "p90"); Heat(-1f); Supply("ammo", "item1");
            Slam("SKY SCRAPER", "SHOOT THE KNOT ON HIS ROPE", false); Tale("r_f9_03_rope"); Goal("SHOOT THE KNOTS"); Hang("rope1"); Hang("rope2"); yield return 4f; yield return Stream("jaywalker", 5, 3, 1.4f, "foe1", "foe2", "safe1"); yield return Clear(); Supply("soda", "item3"); yield return Over("land2", "safe4", "HOOK TO THE NEXT ROOF");
            Goal("CLEAR THE ROOFS"); Hang("rope3"); Hang("rope4"); Foe("watch", "foe5"); Slam("NEIGHBORHOOD WATCH", "HIS LIGHT CALLS THEM ALL", false); Tale("r_f9_03_watch"); yield return 3f; yield return Stream("jaywalker,watch", 4, 4, 1.4f, "foe5", "foe6", "foe7", "foe2"); yield return Clear(); Supply("ammo", "item4"); Supply("soda", "item4"); yield return Over("land8", "safe6", "OVER THE STREET");
            Slam("LAST ROOF", "THE STATION IS RIGHT THERE", false); Goal("CLEAR THE ROOFS"); Hang("rope5"); Hang("rope6"); Foe("taxidermy", "foe8"); yield return 2f; yield return Stream("jaywalker,watch,jaywalker", 5, 5, 1.3f, "foe5", "foe6", "foe8", "stand4"); yield return Clear(); yield return Breath(1.2f, "soda", "item4"); Tale("n_f9_03_train"); Goal("CATCH THE NIGHT TRAIN");
        }
        /// <summary>On to the next roof: by ring, or on foot over the planks. Whoever is on one of the two is there; nobody waits long.</summary>
        IEnumerator Over(string ring, string foot, string goal) { Vector3 a = Mark(ring), c = Mark(foot); Goal(goal); Sting("clear"); yield return Reach(c, 0f, b => b.Feet.z > Mathf.Min(a.z, c.z) - 3f, "r_f4_arrows", 45f); }

        // ---------------------------------------------------------------- 04: the night train

        IEnumerator Express()
        {
            yield return Come("04", "express", ""); Heat(.2f); Veil(1f, .2f); yield return .3f; Tell("f9train", 4); Tell("f9run", 2000, 9000, Vector3.zero); yield return .15f; Veil(0f, .6f); Slam("EXPRESS YOURSELF", "NO STOPS", false); Tale("r_f9_04_train"); Supply("ammo", "item1"); yield return 1f; Heat(-1f); Goal("SHOOT ON THE BEAT"); Foe("jaywalker", "foe2"); Foe("watch", "foe3"); yield return 2f; Tale("r_f9_04_beat"); yield return Stream("jaywalker,oddsock,watch,jaywalker", 5, 4, .9f, "foe3", "foe4"); yield return Clear(); Supply("soda", "item2"); Goal("NEXT CAR"); Slam("CAR TWO", "TICKETS, PLEASE", false);
            Foe("watch", "foe5"); yield return .8f; yield return Stream("jaywalker,watch,oddsock,jaywalker,oddsock", 8, 4, .9f, "foe5", "foe6", "foe7"); yield return Clear(); Supply("ammo", "item3"); var lever = Mark("lever2"); Stand("brake", "brake", lever, MarkYaw("lever2")); Goal("TO THE YELLOW BRAKE"); var by = Run.OnFloor(new Vector3(lever.x - .8f, Mark("foe5").y + .6f, lever.z)); yield return Reach(by, 90f, b => b.Feet.z > by.z - 3f, "r_f4_arrows", 30f);
            // Too many of them at once; then somebody pulls the brake, and everybody who has nothing to hold on to flies to the front.
            Slam("END OF THE LINE", "THEY ALL GET ON", false); foreach (string m in new[] { "foe6", "foe7", "foe8" }) Foe("jaywalker", m); if (!Easy) Foe("jaywalker", "item4"); Foe("alleygator", "car3"); yield return 1.4f; Tale("r_f9_04_brake"); share = 0f; Goal("{grip}: PULL THE BRAKE"); Tell("grab", 1, Mathf.RoundToInt(MarkYaw("lever2")), lever, "brake"); for (float t = 0f; t < (Alone_ ? 6f : 22f) && share < 1f && Alive_ > 0; t += Dt) yield return null; bool pulled = share >= 1f || Alone_; Tell("grab", 0);
            if (pulled) { Tell("f9run", 250, 1100, new Vector3(-1f, 0f, 0f)); Noise("brake_squeal", lever, 1f); Slam("EMERGENCY BRAKE", "THEY DID NOT HOLD ON"); foreach (var f in Run.Foes.ToArray()) if (!f.Dead) { f.Stun(3.2f); f.Push(new Vector3(0f, 2f, -7f)); } Goal("NOW, WHILE THEY LIE THERE"); yield return 3f; } yield return Clear(); Tell("f9run", 0, 400, new Vector3(-1f, 0f, 0f)); yield return Breath(.6f, "soda", "item4");
            Veil(1f, .4f); yield return .5f; Away("brake"); Tell("f9train", 0); yield return .15f; Veil(0f, .6f); Tale("n_f9_04_station"); Slam("END OF THE LINE", "OUT AT THE BACK"); Goal("OUT AT THE BACK");
        }

        // ---------------------------------------------------------------- 05: machines that are drums

        IEnumerator Laundry()
        {
            yield return Come("05", "laundromat", ""); Give(PitPowers.Hook); Tell("f9soap", 1); for (int i = 1; i <= 11; i++) Run.Spawn("washer", Washer_(i), MarkYaw("washer" + i), 0, RoomNow, 1f, false); Tell("f9wall", 1); Supply("ammo", "item1"); Heat(.2f); Slam("LAUNDROMAT RUSH", "EVERY MACHINE IS A DRUM"); Tale("r_f9_05_drum"); yield return Again ? .3f : 2f; Heat(-1f); Goal("HIT A MACHINE ON THE BEAT"); yield return Stream("jaywalker,jaywalker,oddsock", 8, 5, .8f, "foe3", "foe4", "foe5", "foe6", "foe7"); yield return Clear(); Machines();
            Slam("SPIN CYCLE", "THEY FOUND THEIR SOCKS", false); yield return Stream("oddsock,jaywalker,oddsock,watch", 12, 6, .6f, "foe3", "foe4", "foe5", "foe6", "foe7", "foe2"); yield return Clear(1); Supply("soda", "item3"); Machines(); yield return Clear();
            Heat(.3f); Noise("pipe_knock", Mark("hole") + Vector3.up, 1f); Goal("LOOK AT THE HOLE"); Look(Mark("hole") + Vector3.up * 1.2f, 2f); yield return NextBeat(4); Tell("f9wall", 0); Heat(-1f); var hydra = Foe("firehydra", "hydra", 0, Easy ? 1.2f : 1.7f); Slam("FIRE HYDRA", "THREE HEADS, NO MANNERS", false); Tale("n_f9_05_hydra"); Goal("{hook}: HIS HEAD"); yield return 4f; Tale("r_f9_05_knot"); if (!Easy) { Foe("oddsock", "foe5"); Foe("jaywalker", "foe6"); } if (Hard) Foe("oddsock", "foe4"); yield return Clear(); Supply("ammo", "item4");
            yield return 1f; Tell("f9soap", 2); yield return ByHands(2, "tap", "tap", "{grip}: TURN THE WHEEL", "r_f9_05_tap", Alone_ ? 8f : 40f); Tell("f9soap", 0); Noise("tap_turn", Mark("tap"), 1f); yield return Breath(1.2f, "soda", "item4"); Goal("OUT TO THE CROSSING");
        }
        Vector3 Washer_(int i) { return Mark("washer" + i); }
        void Machines() { Tell("f9wash"); }

        // ---------------------------------------------------------------- 06: TRAFFIC JAM

        IEnumerator Jam()
        {
            yield return Come("06", "quiet", ""); Give(PitPowers.Hook); GreenLight.Green = null; for (int i = 1; i <= 4; i++) Run.Spawn("trafficlight", Mark("light" + i), MarkYaw("light" + i), i, RoomNow, 1f, false); var foe = Foe("trafficjam", "jar", 0, 1f, null, false); if (foe == null) yield break; var jam = (TrafficJam)foe.Brain; foe.Set(PitMood.Safe, true); jam.Waits = true; Look(Mark("jar") + Vector3.up * 4f, 4f); Tale("n_f9_06_jam"); Supply("ammo", "item1"); yield return Gun("cover5", "m60", "akm", "fal", "drum45"); yield return Again ? .2f : 1.4f;
            Rings(1, 4); jam.Waits = false; foe.Set(PitMood.Safe, false); Heat(-1f); Cue("mini", true); Slam("TRAFFIC JAM", "STRAWBERRY, THIRTY CARS", false); yield return 2.2f; Tale("r_f9_06_light"); int lane = 0; GreenLight.Green = (light, by) => { if (light == null || lane != 0 || jam.Down || foe.Dead) return; lane = Mathf.Clamp(light.Variant, 1, 4); light.Act("green", 1f, true); }; bool ready = false, lid = false, open = false, told = false; float t = 0f, gift = 18f, wait = 4f, idle = 0f; int gifts = 0, runs = 0;
            while (!foe.Dead)
            {
                t += Dt; wait -= Dt; idle += Dt; bool now = wait <= 0f && lane == 0 && !jam.Down && Green_(); if (now != ready) { ready = now; Tell("f9ready", ready ? 1 : 0); if (!jam.Down) Goal(ready ? "SHOOT A TRAFFIC LIGHT" : "DODGE HIS CARS"); } if (idle > (Alone_ ? 24f : 45f) && ready) { idle = 0f; GreenLight.Green(Light(1 + Dice.Next(4)), -1); }
                if (lane != 0) { int which = lane; lane = -1; idle = 0f; ready = false; Tell("f9ready", 0); runs++; if (runs == 1) { Slam("GREEN LIGHT", "STEP OUT OF THE ROAD"); Tale("r_f9_06_green"); } Goal("OUT OF THE ROAD"); yield return Traffic(which, jam); lane = 0; wait = 2.5f; if (!foe.Dead && !jam.Down) Goal("DODGE HIS CARS"); foreach (var f in Run.Foes) if (!f.Dead && f.Brain is GreenLight) f.Rest(); }
                if (jam.Lid && !lid) { lid = true; share = 0f; if (!told) { told = true; Tale("r_f9_06_lid"); Slam("HE LIES ON HIS NOSE", "{grip} THE LID, BOTH HANDS"); } Goal("{grip}: TURN THE LID"); Tell("grab", 2, Mathf.RoundToInt(foe.Yaw), foe.Rig.Point("lid"), "lid"); idle = 0f; } if (lid && (share >= 1f || Alone_ && idle > 5f)) { lid = false; Tell("grab", 0); jam.Open_(); } if (lid && !jam.Lid) { lid = false; Tell("grab", 0); }
                if (jam.Heart != open) { open = jam.Heart; Goal(open ? "SHOOT THE JAM HEART" : "DODGE HIS CARS"); if (open) Slam("LID OFF", "SHOOT THE HEART"); else if (!foe.Dead) { idle = 0f; wait = 3f; int n = jam.Opened; if (n == 1) { Supply("tape", "item3"); Foe("jaywalker", "foe5"); Foe("jaywalker", "foe6"); } else if (n == 2) { Heat(1f); Slam("ALMOST EMPTY", "ONCE MORE", false); Foe("watch", "foe5"); if (!Easy) Foe("jaywalker", "foe6"); } } }
                if (t > gift) { gift = t + 14f; gifts++; Supply("ammo", Near_(Row("item", 1, 4), 3f)); /* nobody stands before the heart with an empty gun */ if (gifts % 2 == 1) Supply("soda", gifts % 4 == 1 ? "item2" : "item4"); } yield return null;
            }
            GreenLight.Green = null; Tell("f9ready", 0); Tell("grab", 0); Finish(); Run.Hazards.Clear(); Sting("win"); Cue("quiet"); Heat(0f); Slam("TRAFFIC MOVES", "FIRST TIME SINCE TUESDAY"); Tale("n_f9_06_moves"); yield return 2.4f; Run.Items.Put("jackhammer", Run.OnFloor(Mark("gift") + Vector3.up * .5f), 180f, true); Tale("r_f9_06_jack"); Goal("{grip}: TAKE THE JACKHAMMER"); Errand = Mark("gift"); float more = 0f; for (float w = 0f; w < 30f && !(Everybody("jackhammer") && (Each("jackhammer") || (more += Dt) > 6f)); w += Dt) yield return null; Errand = null; Slam("THE JACKHAMMER", "BOTH HANDS, TRIGGER"); yield return Breath(1.6f, "soda", "item4"); Goal("INTO THE ELEVATOR");
        }
        PitFoe Light(int i) { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is GreenLight && f.Variant == i) return f; return null; }
        /// <summary>The music says when it is green: two bars red, two bars green.</summary>
        bool Green_() { if (Run.Score == null || Run.Quiet) return true; float t = Run.Score.InLoop; return t > 5.2f && t < 9.6f || t > 15.6f && t < 20.1f || t > 26.0f && t < 30.5f; }
        IEnumerator Traffic(int lane, TrafficJam jam) { Tell("f9lane", lane); yield return LaneSeconds(lane); jam.Ram(-1); yield return 1.6f; }

        // ---------------------------------------------------------------- 07: five floors, five parties

        IEnumerator GoingUp()
        {
            yield return Come("07", "", ""); Cue("goingup", true); Tell("f9train", 7); Stand("lift", "door_elevator", Mark("door"), MarkYaw("door")); Tell("f9stop", 0, 0); Slam("GOING UP", "NOBODY PRESSED THAT", false); Tale("r_f9_07_up"); Supply("ammo", "start2"); float t0 = Seconds; string[] who = { "moptop,jaywalker,moptop", "icecube,icecube,icecube", "klepto,jaywalker,klepto", "popper,popper,jaywalker,popper", "yesman,yesman,watch,yesman" }, names = { "WRONG FLOOR", "ICE BREAKERS", "PRIVATE VIEWING", "POP MUSIC", "HAPPY HOUR" }, under = { "THEY JUST MOPPED", "SOMEBODY LEFT IT OPEN", "WATCH YOUR POCKETS", "MIND THE CORN", "THEY SAY YES TO EVERYTHING" };
            const float Every = 12f; for (int k = 1; k <= 5; k++)
            {
                Tell("f9stop", k, 0, new Vector3(k == 1 ? 11f : 3.8f, 0f, 0f)); if (k == 1) { yield return 3f; Tell("f9king", 2, 0, Mark("eye")); Look(Mark("eye"), 5f); Tale("r_f9_07_eye"); yield return 5f; Tell("f9king", 0); } else if (k == 3) { yield return 1f; Supply("soda", "start1"); } while (Seconds - t0 < k * Every) yield return null;
                Tell("f9stop", k, 1); Slam(names[k - 1], under[k - 1], false); Goal("HOLD THE DOOR"); var kinds = who[k - 1].Split(','); int n = Mathf.Min(6, Share_(kinds.Length)); for (int i = 0; i < n; i++) Foe(kinds[i % kinds.Length], "party" + (i + 1), 0, .7f, null, false); if (k == 2) Tale("n_f9_07_noise"); if (k == 5) Tale("r_f9_07_top");
                float stay = k == 5 ? 30f : 7.6f; for (float t = 0f; t < stay && !(k == 5 && t > 5f && Alive_ == 0); t += Dt) yield return null; if (k == 4) Supply("ammo", "start2"); Goal(""); foreach (var b in Run.Bodies) if (b.Standing && b.Feet.z > Mark("door").z - .5f) Set(b, Mark("start" + (1 + b.Index % 4)), 0f); Tell("f9stop", k, 2); yield return .3f; foreach (var f in Run.Foes.ToArray()) if (!f.Dead) Run.Kill(f, -1, Vector3.up);
            }
            Heat(0f); yield return Breath(.6f, "soda", "start1"); Slam("TOP FLOOR", "FORTY STORIES. DO NOT LOOK DOWN"); Goal("OUT TO THE WINDOW LIFT");
        }

        // ---------------------------------------------------------------- 08: down the front of the house

        IEnumerator WindowSeat()
        {
            yield return Come("08", "quiet", "ONTO THE WINDOW LIFT"); Heat(0f); Tell("f9train", 8); Stand("ropeL", "rope2", Mark("ropeL") + Vector3.up * 1.2f, 0f); Stand("ropeR", "rope2", Mark("ropeR") + Vector3.up * 1.2f, 0f); Supply("ammo", "item2"); var deck = Mark("deck"); yield return Reach(deck, 0f, b => Mathf.Abs(b.Feet.x - deck.x) < 4.6f, "r_f4_arrows", Alone_ ? 6f : 45f); Tell("f9gate", 1); Cue("window", true); Tell("f9run", 120, 60, Vector3.zero); Heat(-1f); Slam("WINDOW SEAT", "FIFTY FLOORS DOWN", false); Tale("r_f9_08_seat"); Supply("ammo", "deck"); yield return 5f; Goal("{grip}: PULL A ROPE"); Tale("r_f9_08_rope");
            float t = 0f, piano = 3f, next = 5f, gift = 24f; bool heli = false; int fell = 0; var spots = new[] { "neighbor1", "neighbor2", "high2", "high5" }; while (t < 92f)
            {
                t += Dt; if (t > piano) { piano = t + (Easy ? 11f : Hard ? 6.5f : 8.5f); fell++; var b = Run.Bodies[Dice.Next(Run.Bodies.Count)]; if (!b.Standing) foreach (var o in Run.Bodies) if (o.Standing) b = o; Tell("f9piano", fell, 3400, new Vector3(b.Feet.x, 0f, Mathf.Clamp(b.Feet.z, deck.z - .6f, deck.z + .6f))); if (fell == 1) { Tale("n_f9_08_piano"); Slam("PIANO", "{grip} A ROPE, OR STEP ASIDE", false); } } if (fell == 2 && t - Dt < 16f && t >= 16f) Goal("SHOOT THE KNOTS");
                if (t > next && t < 84f && Alive_ < Most_(heli && Left("watch") > 0 ? 2 : 3)) { next = t + (Easy ? 8f : 5f); var free = new List<string>(); foreach (string s in spots) { var at = Mark(s); bool used = false; foreach (var f in Run.Foes) used |= !f.Dead && PitNav.Flat(f.Pos - at).magnitude < 3f; if (!used) free.Add(s); } if (free.Count > 0) Foe("skyscraper", free[Dice.Next(free.Count)]); }
                if (!heli && t > 34f) { heli = true; Slam("NEIGHBORHOOD WATCH", "NOW BY HELICOPTER", false); Tale("n_f9_08_heli"); Goal("SHOOT THE HELICOPTER"); var f = Run.Spawn("watch", Mark("heli2"), 90f, 2, RoomNow, 1.4f, false); if (f != null) ((NightWatch)f.Brain).Fly(Way_("heli", 7)); } if (t > gift) { gift = t + 21f; Supply("ammo", "deck"); Supply("soda", "deck"); } if (t > 80f && t - Dt <= 80f) { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is NightWatch w) w.Leave(); Goal("RIDE ON TO THE ROOF"); } yield return null;
            }
            Finish(); Tell("f9run", 150, 60, Vector3.zero); while (train != null && train.Dist < Down_ - .25f && t < 120f) { t += Dt; yield return null; } Tell("f9gate", 0); Noise("thump", deck, .8f); Heat(0f); Sting("clear"); Supply("soda", "item4"); Slam("MIND THE STEP", "SPOTLESS WINDOWS"); Goal("ONTO THE ROOF");
        }
        Vector3[] Way_(string prefix, int n) { var w = new Vector3[n]; for (int i = 0; i < n; i++) w[i] = Mark(prefix + (i + 1)); return w; }

        // ---------------------------------------------------------------- 09: four plugs

        IEnumerator SoundCheck()
        {
            yield return Come("09", "soundcheck", ""); Give(PitPowers.Hook); Heat(.2f); for (int i = 1; i <= 4; i++) { Stand("outlet" + i, "outlet", Mark("outlet" + i), MarkYaw("outlet" + i)); Stand("plug" + i, "plug", Mark("plug" + i), MarkYaw("plug" + i)); } Tell("f9plugs", 4); Tale("r_f9_09_check"); Slam("SOUND CHECK", "FOUR SPEAKERS, FOUR PLUGS"); yield return Gun("cover1", "m60", "akm", "fal", "m1014"); Supply("ammo", "item1"); Heat(-1f); string[] waves = { "jaywalker,watch,jaywalker,jaywalker", "alleygator,jaywalker,jaywalker,watch", "firehydra,oddsock,oddsock,jaywalker", "taxidermy,jaywalker,watch,jaywalker,alleygator" }, names = { "ONE", "TWO", "THREE", "ALL FOUR" }; int[] hang = { 1, 0, 1, 1 };
            for (int k = 1; k <= 4; k++)
            {
                Tell("f9plug", k, 1); Goal("{grip}: CARRY THE PLUG"); if (k == 1) Tale("r_f9_09_plug"); Errand = plugs[k - 1].At; var list = waves[k - 1].Split(','); int sent = 0, all = Share_(list.Length); float t = 0f, next = 1.5f; for (int i = 0; i < hang[k - 1] && i < (Easy ? 1 : 2) + (Hard ? 1 : 0); i++) Up9("high" + (1 + (k * 3 + i * 2) % 8)); while (plugs[k - 1].State != 3 || sent < all) { t += Dt; var p = plugs[k - 1]; if (sent < all && t > next && Alive_ < (Alone_ && p.State == 2 ? 2 : Most_(4))) /* both hands on the plug: nobody shoots then */ { next = t + 1.4f; Foe(list[sent % list.Length], Far_(Row("foe", 1, 8), 7f)); sent++; } Errand = p.State == 1 ? Run.OnFloor(p.At + Vector3.up * .3f) : p.State == 2 ? Mark("outlet" + k) + Vector3.down * 1.1f : (Vector3?)null; if (t > (Alone_ ? 30f : Enough) && p.State < 3) { Lift(); Tell("f9plug", k, 3); } yield return null; }
                Errand = null; Slam(names[k - 1] + (k == 4 ? "" : k == 1 ? " SPEAKER" : " SPEAKERS"), k == 4 ? "THE WHOLE CITY IS IN STEP" : ""); Goal("SHOOT THE REST OF THEM"); yield return .4f; Quake(k); yield return Clear(k < 4 ? 1 : 0); Supply("soda", "item" + k); Supply("ammo", "item" + (1 + k % 4)); if (k == 2) Tale("n_f9_09_step"); if (k == 3) Supply("tape", "item2");
            }
            yield return Breath(1.4f, "soda", "item4"); Tale("r_f9_09_him"); Goal("TO THE BIG ONE");
        }
        /// <summary>A loudspeaker that has power again: whoever stands before it lies down.</summary>
        void Quake(int k) { var at = Mark("speaker" + k); var to = Run.OnFloor(new Vector3(at.x, Mark("plug" + k).y, at.z)); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && Vector3.Distance(f.Pos, to) < 17f) { f.Wound(55f, f.Middle, (f.Pos - to).normalized * 7f + Vector3.up * 3f, PitPain.Noise, -1, 1f); if (!f.Dead) f.Stun(1.8f); } }

        // ---------------------------------------------------------------- 10: KING CONGA, sitting

        PitFoe king; IEnumerator Drummer()
        {
            yield return Come("10", "quiet", ""); Give(PitPowers.Hook); Rings(1, 10); Heat(0f); king = Foe("kingconga", "king1", 0, 1f, null, false); if (king == null) yield break; var him = (KingConga)king.Brain; him.Asleep = true; Thrones(him); Look(Mark("king1") + Vector3.up * 32f, 5f); Tale("r_f9_10_king"); Supply("ammo", "item1"); yield return Gun("item2", "m60", "akm", "fal", "drum45"); yield return Again ? .3f : 1.4f; him.Asleep = false; Cue("boss1", true); Heat(-1f); Slam("KING CONGA", "NOBODY EVER ASKED HIM", false); yield return 2.6f; Goal("{jump}: JUMP THE RING"); Tale("r_f9_10_ring");
            bool open = false, told = false; string says = ""; float t = 0f, gift = 9f, adds = 16f, dry = 0f, share_ = 1f, note = 0f, warned = 0f; int gifts = 0, step = 0;
            while (!king.Dead && him.Act_ == 1)
            {
                t += Dt; dry += Dt; if (king.Share < share_ - .01f) { share_ = king.Share; dry = 0f; } bool now = him.Fingers; if (now != open) { open = now; if (open && !told) { told = true; Slam("HIS FINGERS", "SHOOT THE PINK TAPE"); Tale("r_f9_10_finger"); } }
                /* the tape counts all the time, so the goal says so all the time; only a ring that is nearly there takes its place */ foreach (var b in Run.Bodies) { bool low; if (b.Standing && him.Due(b, out low) < 1.5f) warned = t + 1f; } string say = !told || t < warned ? "{jump}: JUMP THE RING" : "SHOOT THE PINK TAPE"; if (say != says) { says = say; Goal(say); } if (dry > 34f) { dry = 20f; him.Ease(); }
                if (Alone_ && t > note) { note = t + 15f; Note("drums " + Mathf.RoundToInt(t) + " s: he has " + king.Share.ToString("0.00")); }
                if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 17f : 11f); if (step++ % 2 == 0) Up9(Near_(Row("high", 1, 8), 9f)); else Foe(step % 4 == 0 ? "watch" : "jaywalker", Near_(Row("foe", 1, 8), 6f)); }
                if (t > gift) { gift = t + 9f; gifts++; Supply("ammo", Near_(new[] { "item1", "item2", "item3", "item4", "rest1", "rest2", "rest3", "roof1", "roof2", "roof3", "roof4", "roof6", "roof7", "roof8", "street1", "street3", "street6", "street8" }, 0f)); Supply("soda", Near_(new[] { "roof1", "roof2", "roof3", "roof4", "roof6", "roof7", "roof8" }, 0f)); if (gifts == 4) Supply("tape", "item2"); } yield return null;
            }
            foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != king) Run.Kill(f, -1, Vector3.up); Goal(""); Tale("r_f9_10_up"); yield return .3f;
        }
        /// <summary>For the test: what goes on.</summary>
        void Note(string what) { var p = Run.Bodies.Count > 0 ? Run.Bodies[0] as PitPuppet : null; Debug.Log("PARTY " + what + (p == null || p.Pilot == null ? "" : ", pilot " + p.Pilot.Doing + " at " + (p.Feet - PitStage.Home).ToString("0.0") + ", " + p.Pilot.Where + ", " + p.Pilot.Bag)); }
        /// <summary>Whoever hangs up there cannot fetch anything: it comes to them.</summary>
        void Upstairs(KingConga him) { foreach (var b in Run.Bodies) if (b.Standing && On9(him, b.Index)) Run.Items.Put("ammo", b.Chest + Vector3.down * .4f, 180f, false); }
        /// <summary>His careful hand has closed: whoever is in it stands on a roof again.</summary>
        internal override void Fetched9(PitFoe f, Vector3 at, float near) { foreach (var b in Run.Bodies) if (b.Standing && On9(f.Brain, b.Index) && Vector3.Distance(b.Chest, at) < near) { string to = Near_(new[] { "roof4", "roof5", "roof6" }, 0f); Set(b, Mark(to), MarkYaw(to)); Goal("{hook}: UP HIS BACK"); } }
        /// <summary>The round of the helicopter: before his back, never through him.</summary>
        Vector3[] Circle9(KingConga him) { var mid = Mark("king2"); var bow = him.Me.Rig.Point("bow"); var w = new Vector3[8]; for (int i = 0; i < 8; i++) { float a = (i < 5 ? -52f + 26f * i : 39f - 39f * (i - 5)) * Mathf.Deg2Rad; w[i] = new Vector3(mid.x + Mathf.Sin(a) * 21f, bow.y - 3f + (i % 2 == 0 ? 2.5f : -1f), mid.z - Mathf.Cos(a) * 21f); } return w; }
        void Thrones(KingConga him) { him.Wall = Mark("king2"); him.WallYaw = MarkYaw("king2"); }

        // ---------------------------------------------------------------- 10: KING CONGA, climbing

        IEnumerator Climb()
        {
            bool fresh = king == null || king.Dead || !Run.Foes.Contains(king); if (fresh) Veil(1f, .1f); yield return Come("10", "", "", false, "kingconga"); Give(PitPowers.Hook); Rings(1, 10); if (fresh) { king = Foe("kingconga", "king1", 0, 1f, null, false); if (king == null) yield break; king.Hp = king.Most * KingConga.Two; var him_ = (KingConga)king.Brain; Thrones(him_); him_.Act_ = 2; Supply("ammo", "item1"); yield return .3f; Veil(0f, .5f); } var him = (KingConga)king.Brain; Cue("boss2", true); Heat(-1f); Slam("HE CLIMBS", "AND SO DO YOU", false); Tale("r_f9_10_climb"); Goal("TO THE HIGH ROOF"); var foot = Mark("roof5"); Errand = foot;
            float t = 0f, gift = 10f, adds = 12f, dry = 0f, share_ = king.Share, note = 0f, shows = 3f; bool shown = false, on = false, told = false, bow = false, hand = false; int gifts = 0, copters = 0; float copter = 24f; while (!king.Dead && him.Act_ < 3)
            {
                t += Dt; dry += Dt; if (king.Share < share_ - .008f) { share_ = king.Share; dry = 0f; } bool up = him.Bow; if (up && !on) { on = true; dry = 0f; Slam("RINGS IN HIS FUR", "ALL THE WAY TO HIS BOW TIE"); Goal("{hook}: UP HIS BACK"); } if (on && !bow && Among(him)) { bow = true; Tale("r_f9_10_bow"); Goal("SHOOT THE PINK BOW TIE"); Slam("THE BOW TIE", "SHOOT IT LOOSE"); } if (him.Shakes && !told) { told = true; Slam("HE SHAKES", "HOLD THE {hook}", false); } if (him.Hand9.HasValue && !hand) { hand = true; Slam("HIS HAND COMES", "{hook}: NEXT RING", false); }
                if (Alone_ && t > note) { note = t + 15f; Note("climb " + Mathf.RoundToInt(t) + " s: he has " + king.Share.ToString("0.00") + ", on him " + Among(him) + ", " + Run.Floor.Nav.Tell(Run.Bodies[0].Feet, foot)); }
                if (t > shows) { shows = t + 1.5f; var next = Next_9(him); if (next.HasValue) { shown = true; Tell("point", 1, 0, next.Value); } else if (shown) { shown = false; Tell("point", 0); } } Errand = on ? (Vector3?)null : foot; if (dry > 30f || on && t > 75f && dry > 8f) { dry = Mathf.Min(dry, 19f); him.Ease(); } /* nobody hangs there for five minutes */ if (t > adds && Alive_ - 1 < Most_(2)) { adds = t + (Easy ? 16f : 10f); Up9(Near_(Free9("high2", "high8", "high3", "high7", "top2", "top8"), 8f)); /* high1 and top1 lie in his fur now */ if (t > 30f && !Easy) Foe("jaywalker", Near_(Row("foe", 1, 8), 6f)); }
                if (on && !Easy && t > copter && Among(him) && Left("watch") == 0 && copters < 2) { copters++; copter = t + 32f; var from9 = Circle9(him); var c = Run.Spawn("watch", from9[0] + new Vector3(0f, 9f, -26f), 0f, 2, RoomNow, .7f, false); if (c != null) { ((NightWatch)c.Brain).Fly(from9); if (copters == 1) Slam("NEIGHBORHOOD WATCH", "HE FOLLOWED YOU UP", false); } } /* whoever hangs there quietly gets a ticket: hop, or shoot him down */ if (t > gift) { gift = t + 11f; gifts++; Upstairs(him); Supply("ammo", Near_(new[] { "item3", "item4", "roof5", "item1", "item2", "rest2", "rest3" }, 0f)); Supply("soda", Near_(Row("roof", 2, 8), 0f)); if (gifts == 3) Supply("tape", "roof5"); } yield return null;
            }
            Errand = null; Tell("point", 0); foreach (var f in Run.Foes.ToArray()) if (!f.Dead && f != king) Run.Kill(f, -1, Vector3.up); Run.Hazards.Clear(); Run.Shots.Clear(); Give(PitPowers.None); Sting("win"); Cue("quiet"); Heat(0f); Goal(""); Slam("THE BOW TIE", "IT CAME UNDONE"); yield return 4.6f; Tale("r_f9_10_sad"); yield return Again ? .5f : 3f; Veil(1f, .9f, true); yield return 1.1f;
        }

        // ---------------------------------------------------------------- 11: not a fight

        IEnumerator SitIn()
        {
            Veil(1f, .1f, true); yield return Come("11", "quiet", "", true); Heat(0f); king = null; Tell("f9city", 0); Tell("f9king", 3, 0, Mark("king1"), "sadidle"); for (int i = 1; i <= 4; i++) Stand("tank" + i, "tank", Mark("tank" + i), MarkYaw("tank" + i)); yield return .4f; Veil(0f, 1.2f, true); Tale("r_f9_11_sit"); yield return Again ? .5f : 4f; Tell("f9king", 4, 0, Vector3.zero, "offer"); yield return 2.4f; Tell("f9king", 5, 0, Vector3.zero, "finger"); Slam("ONE FINGER", "HE HOLDS IT OUT TO YOU"); Goal("{grip}: SHAKE HIS FINGER"); var tip = Mark("palm"); share = 0f; Tell("grab", 3, 180, tip + Vector3.up * 1f, "finger"); Errand = Run.OnFloor(tip + new Vector3(0f, 1.4f, -3.4f)); yield return Wait(() => share >= 1f, "r_f9_11_finger", null, null, Alone_ ? 9f : 50f); Tell("grab", 0); Errand = null;
            Tell("f9king", 4, 0, Vector3.zero, "yes"); Noise("kingconga_do", tip, .7f); Slam("PLAY WITH HIM", "NOBODY EVER DID"); Tale("r_f9_11_play"); yield return 1.6f; Tell("f9king", 5, 0, Vector3.zero, "listen"); Goal("TO THE DRUMS"); yield return Reach(Mark("start2"), 0f, b => { for (int i = 1; i <= 4; i++) if (PitNav.Flat(b.Feet - Mark("start" + i)).magnitude < 1.5f) return true; return false; }, null, 16f);
            Veil(1f, .2f, true); yield return .3f; Tell("f9drum", 1); yield return .1f; Veil(0f, .5f, true); Slam("SIT IN", "HE PLAYS, THEN YOU PLAY"); Goal("LISTEN, THEN DRUM"); yield return 1.6f; Cue("sitin", true); yield return .2f; int lit = 0; bool all = false; for (float t = 0f; t < 68.2f; t += Dt) { int now = Mathf.Min(6, (int)(t / 8.5714f)); if (now > lit) { lit = now; Tell("f9city", lit * 2); if (lit == 1) Tale("n_f9_11_lights"); if (lit == 3) Slam("HALF THE CITY", "KEEP DRUMMING"); } if (!all && t > 51.2f) { all = true; Slam("TOGETHER", "ALL OF YOU, ALL OF THEM"); Goal("DRUM WITH HIM"); Tell("f9king", 5, 1, Vector3.zero, "dance"); } yield return null; }
            Cue("party", true); Tell("f9city", 12); Tell("f9guests", 1); Tell("fireworks"); Slam("BLOCK PARTY", "EVERYBODY IS HERE"); Goal("DRUM, DANCE, WHATEVER"); Tale("n_f9_11_party"); for (float t = 0f; t < (Alone_ ? 12f : 34f); t += Dt) { if ((int)(t / 9f) != (int)((t - Dt) / 9f)) Tell("fireworks"); yield return null; }
            Tell("f9drum", 0); Sting("beat", 11f); Slam("THE BEAT", "IT IS BACK, RIGHT ON TIME"); Tale("r_f9_11_beat"); yield return Alone_ ? 2f : 8f; Tell("f9king", 5, 0, Vector3.zero, "palm"); Tell("f9palm", 1); Tale("r_f9_11_join"); Goal("STEP ONTO HIS HAND"); Stand("button", "lamp_red", Mark("button"), MarkYaw("button")); yield return Reach(tip, 0f, b => PitNav.Flat(b.Feet - tip).magnitude < 3f, "r_f4_arrows", 45f); Cue("ride"); Slam("HE JOINS THE BAND", "HE BROUGHT HIS OWN HOUSES"); yield return Alone_ ? 1f : 5f; Goal("HIT THE RED BUTTON"); share = 0f; Tell("grab", 4, 180, Mark("button") + Vector3.up * .12f, "button"); yield return Wait(() => share >= 1f, "r_f9_11_button", "button", null, Alone_ ? 6f : 45f); Tell("grab", 0); Sting("win", 8f); Tell("fireworks"); /* his hand stays where it is: somebody stands on it */ Slam("BLOCK PARTY", "SEE YOU ON THE ROOF"); Goal(""); Tale("n_f9_11_bye"); yield return 2.4f; Tell("fireworks"); yield return Alone_ ? .5f : 5f; Veil(1f, 1.2f, true); yield return 1.3f;
        }
    }
}
#endif
