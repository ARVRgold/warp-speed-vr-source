#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;
using Ashfall.Integration.Playable.HandsWeapons;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>What your hands hold down here: fists always, two things to swing or throw, and two guns: a sword never pushes out a gun, and no gun a sword. Real guns stay the game's own; the odd things are made here.</summary>
    internal sealed class PitTools
    {
        internal sealed class Carried { public string What, Gun; public PitTool Tool; public int Loaded = -1, Reserve; internal bool IsGun { get { return What.StartsWith("gun:", StringComparison.Ordinal); } } internal string Name { get { return IsGun ? What.Substring(4) : What; } } }
        internal readonly PitSelf Me; internal readonly List<Carried> Bag = new List<Carried>(); internal const int Room = 2; /* of each kind */ internal Carried Held; List<Carried> saved = new List<Carried>(); string savedHeld; PitTool fists; int supplies; internal bool Awake = true; internal Action<string> Changed;
        internal PitTools(PitSelf me) { Me = me; }
        /// <summary>Does it shoot? A sword is a gun to the game's own weapon list and a blade to everybody else.</summary>
        internal static bool Shoots(string what) { return what == "shirtgun" || what == "raygun_echo" || what == "bow" || what.StartsWith("gun:", StringComparison.Ordinal) && !Sword(what); }
        /// <summary>A sword of the game's own weapon list: the katana, and since 0.5.5 the broadsword of level 7.</summary>
        internal static bool Sword(string what) { return what == "gun:katana" || what == "gun:excalibur"; }
        /// <summary>Bow, shield and bottles have their own place on the body: they push nothing out of the bag, and nothing pushes them out (floor 8).</summary>
        internal static bool Worn(string what) { return what == "bow" || what == "shield" || what.StartsWith("potion_", StringComparison.Ordinal); }
        internal bool Full(string what) { if (Worn(what)) return false; bool gun = Shoots(what); int n = 0; foreach (var c in Bag) if (Shoots(c.What) == gun && !Worn(c.What)) n++; return n >= Room; }
        /// <summary>Would taking this push something else out of the bag?</summary>
        internal bool Swaps(string what) { return !Has(what) && Full(what); }
        /// <summary>What makes room for a third of its kind: the one in the hand, or else the one you found first.</summary>
        Carried Leaves(string what) { bool gun = Shoots(what); return Held != null && Bag.Contains(Held) && Shoots(Held.What) == gun && !Worn(Held.What) ? Held : Bag.Find(c => Shoots(c.What) == gun && !Worn(c.What)); }
        PitRun Run { get { return Me.Run; } } R23HandsWeapons Guns { get { return Me.Loop.Gameplay; } }
        internal PitTool Tool { get { return Held != null ? Held.Tool : null; } } /// <summary>The shield on the arm: works beside whatever the hands hold, is never held itself (floor 8).</summary>
        internal Tools.Shield Arm { get { return armAway ? null : Owned; } } Tools.Shield Owned { get { foreach (var c in Bag) if (c.Tool is Tools.Shield s) return s; return null; } } Carried last;
        /// <summary>0.5.3: put away on the wheel (Slung), or out of the way by itself as long as both hands are needed: the bow, one thing or one gun in both hands, a gun in each.</summary>
        internal bool Slung { get; private set; } bool armAway; float armFor; static bool armSaid; bool TwoHands { get { return Tool != null ? Tool.BothHands : Held != null && Held.IsGun && Guns.SupportHandOccupied; } }
        void Shoulder(float dt)
        {
            var s = Owned; if (s == null) { armAway = false; armFor = 0f; return; } bool away = Slung || TwoHands; if (away == armAway) { armFor = 0f; return; } armFor += dt; if (armFor < (Slung ? 0f : away ? .1f : .3f)) return; armFor = 0f; armAway = away; s.Show(!away); if (!Run.Quiet) Run.Sound.Play("fists_swing", Me.Hands[1 - Me.Main].At, .45f);
            if (Slung || Tool is Tools.Bow || !away) Run.Script?.Request("arm", away ? 1 : 0, Me.Chest, "", Me); if (away && !Slung && !armSaid) { armSaid = true; Word("SHIELD PUT AWAY", "BACK WHEN A HAND IS FREE", true); }
        }
        /// <summary>The last bottle is thrown: back to what the hand held before.</summary>
        internal void Spent(string what) { var c = Bag.Find(x => x.What == what); if (c == null) return; bool held = Held == c; string gone = Title(c); Drop(c); if (held) Hold(last != null && Bag.Contains(last) ? last : Blade); Word(gone + " IS USED UP", Held != null ? "BACK TO " + Title(Held) : "", true); Changed?.Invoke(what); }
        /// <summary>Is this hand busy with one of our things (then the game's guns, climbing and pick-ups leave it alone)?</summary>
        internal bool InHand(int hand) { return Awake && Tool != null && (hand == Me.Main || Tool.BothHands); }

        internal void Step(float dt)
        {
            if (fists == null) { fists = PitTool.Make("fists"); fists.Bind(this, Run); } if (!Awake) return;
            if (next != null) { if (Held != null || !Bag.Contains(next) || (nextFor -= dt) < 0f) next = null; else if (Guns.EquipOwned(next.Gun, Me.Main)) { Held = next; next = null; } }
            // The game's own wheel or grip may have changed the gun in the hand.
            if (Held != null && Held.IsGun && !Guns.HasWeapon) Held = null; if (Guns.HasWeapon && (Held == null || !Held.IsGun || Held.Gun != Guns.ActiveWeaponActionId)) { var now = Bag.Find(c => c.Gun == Guns.ActiveWeaponActionId); if (now != null) { Put(Tool); Held = now; } }
            Sort(); Missing(dt); Lesson(dt); refused -= dt; if (Run.GunsRest && Held != null && Shoots(Held.What)) Hold(Blade); Owing(dt); Reloads(dt); fists.Step(dt); Shoulder(dt); Tool?.Step(dt); foreach (var c in Bag) if (c.Tool != null && c != Held && !(c.Tool is Tools.Shield)) c.Tool.Rest(dt); Arm?.Step(dt);
        }
        // ---- a quick reload: the magazine that follows hits harder
        const float Louder = 1.3f; int loud, before, shown; float loudFor, reloading = -1f; string loading; bool taught; internal int Loud { get { return loud; } } internal int Reloaded, Quick;
        /// <summary>What a bullet of the gun in the hand is worth right now.</summary>
        internal float Loudness { get { return loud > 0 || loudFor > 0f ? Louder : 1f; } }
        static float Breath(string gun) { switch (gun) { case "m60": return 6f; case "m1014": case "pump12": case "drum12": case "dt11": case "magnum": case "lever": case "spr": case "s85": case "awp": return 4.5f; default: return 3.4f; } }
        void Reloads(float dt)
        {
            loudFor -= dt; if (Held == null || Held.Gun == null || !Shoots(Held.What) || !Guns.HasWeapon) { reloading = -1f; loading = null; loud = 0; return; } int now = Guns.Ammo; if (loading != Held.Gun) { loading = Held.Gun; before = now; reloading = -1f; loud = 0; }
            if (Guns.ReloadStage != Ashfall.Modules.WeaponHandling.ReloadPhase.Ready) { if (reloading < 0f) reloading = 0f; reloading += dt; if (!taught && reloading > .5f) { taught = true; if (Run.Script != null && !Run.Quiet) Run.Script.Perform("say", 0, 0, Vector3.zero, "r_gun_reload"); } return; }
            if (reloading >= 0f) { float took = reloading; reloading = -1f; if (now > before + 1) { Reloaded++; if (took < Breath(Held.Name) && Run.Alive > 0) { Quick++; loud = now; if (!Run.Quiet) { var at = Me.Hands[Me.Main].At; Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Star, at, .1f, .7f, .3f, new Color(1f, .35f, .75f)); PitSelf.Buzz(Me.Main, 1f, .14f); if (shown++ < 3) Run.Script?.Perform("slam", 1, 0, Vector3.zero, "LOUD RELOAD|THIS MAGAZINE HITS HARDER"); if (shown == 1) Run.Script?.Perform("say", 0, 0, Vector3.zero, "r_gun_loud"); } } } }
            else if (now < before && loud > 0) { loud = Mathf.Max(0, loud - (before - now)); loudFor = .5f; } before = now;
        }
        // ---- the first gun of all comes empty: Roadie says what to do, step by step, and nobody attacks before it is loaded (PitScript.Unloaded)
        string blank; int stepAt; float stepFor; internal bool Learning { get { return blank != null; } }
        void Blank(Carried c) { if (!c.IsGun || Run.Script == null || !Run.Script.Unloaded(c.What)) return; if (Guns.PitUnload(c.Gun)) { blank = c.Gun; stepAt = -1; stepFor = 0f; taught = true; } }
        void Lesson(float dt)
        {
            if (blank == null) return; if (!Bag.Exists(c => c.Gun == blank)) { blank = null; return; } var s = Guns.ReadWeaponState(blank); int now;
            switch (s.Phase) { case Ashfall.Modules.WeaponHandling.ReloadPhase.NeedsMagazine: now = 0; break; case Ashfall.Modules.WeaponHandling.ReloadPhase.HeldMagazine: now = 1; break; case Ashfall.Modules.WeaponHandling.ReloadPhase.NeedsRack: now = 2; break; default: now = s.Loaded > 0 ? 3 : 0; break; }
            stepFor += dt; bool fresh = now != stepAt; if (!fresh && stepFor < 13f) return; int before = stepAt; stepAt = now; stepFor = 0f;
            if (now == 3) { blank = null; Run.Script.Perform("goal", 0, 0, Vector3.zero, "LOADED"); Run.Script.Perform("say", 0, 0, Vector3.zero, "r_03_loaded"); if (!Run.Quiet) { var at = Me.Hands[Me.Main].At; Run.Sound.Play("weak_ping", at, 1f); Run.Fx.Pop(PitBit.Star, at, .1f, .8f, .35f, new Color(1f, .85f, .25f)); PitSelf.Buzz(0, .9f, .15f); PitSelf.Buzz(1, .9f, .15f); } if (Run.Host) Run.Script.Had("loaded", Me.Index); else Run.Net.Ask("had", Me.Index, Me.Feet, "loaded"); return; }
            Run.Script.Perform("goal", 0, 0, Vector3.zero, now == 0 ? "FREE HAND: GRIP THE MAGAZINE" : now == 1 ? "PUSH IT UP INTO THE GUN" : "GRIP THE SLIDE, PULL BACK"); if (now < before) return; /* let go of it: the text is enough */ Run.Script.Perform("say", 0, 0, Vector3.zero, now == 0 ? "r_03_empty" : now == 1 ? "r_03_push" : "r_03_rack");
        }
        /// <summary>A gun the game would not hand over at that moment (the first frame of a floor, a hand still busy): asked for again until it comes.</summary>
        internal void Owe(string what) { if (!owed.Contains(what)) owed.Add(what); owedFor = 0f; } readonly List<string> owed = new List<string>(); float owedFor;
        void Owing(float dt)
        {
            if (owed.Count == 0) return; string what = owed[0]; if (Has(what)) owed.RemoveAt(0); else if (Full(what)) { owed.RemoveAt(0); Lay(what, -1, null, null); } else if (Take(what, null)) { owed.RemoveAt(0); Save(); } else if ((owedFor += dt) > 6f) { owedFor = 5f; owed.RemoveAt(0); owed.Add(what); Debug.LogWarning("PIT could not hand over " + what + " yet"); } /* asked for again and again: nothing is ever written off */
        }
        /// <summary>The bag and the game's own list of guns always say the same. A gun taken the game's own way (reach and grip, from a distance, with the other hand) counts as found; one that fell out of a hand goes back into the bag; a launcher the game threw away when it was empty is gone, with a word.</summary>
        void Sort()
        {
            int n = 0; bool strange = false; foreach (var c in Bag) if (c.Gun != null) { n++; strange |= !Guns.OwnsWeapon(c.Gun); } if (n == Guns.PitOwned && !strange) return;
            for (int k = Bag.Count - 1; k >= 0; k--)
            {
                var c = Bag[k]; if (c.Gun == null || Guns.OwnsWeapon(c.Gun)) continue; if (Guns.PitReturn(c.Gun)) { Fell++; Word(Title(c), "BACK IN YOUR BAG", true); Changed?.Invoke(c.What); continue; }
                Bag.Remove(c); if (Held == c) Held = null; Word(Title(c), "IS EMPTY AND GONE", false); Changed?.Invoke("fists");
            }
            foreach (string id in Guns.OwnedWeaponActionIds) if (!Bag.Exists(c => c.Gun == id)) Adopt(id);
        }
        internal int Fell;
        void Adopt(string id)
        {
            PitItem from = null; foreach (var i in Run.Items.All) if (i.World == id) from = i; string what = from != null ? from.What : "gun:" + Guns.ResolveWeaponProfile(id); /* a gun from anywhere else still belongs into the bag, or the wheel could not hold it */ bool drawn = Guns.HasWeapon && Guns.ActiveWeaponActionId == id; var same = Bag.Find(c => c.What == what); var old = same == null && Full(what) ? Leaves(what) : null;
            var now = new Carried { What = what, Gun = id }; if (same != null) { Pour(same); Drop(same); } Bag.Add(now); if (from != null && !from.Used) Fill(now, 1f); if (from != null) Blank(now); if (drawn) { Put(Tool); Held = now; } if (from != null) Run.Items.Claim(from, Me); if (old != null) Leave(old, from); Changed?.Invoke(what);
        }
        // ---- a third gun, a third thing to swing: what makes room for it stays right there, with the rounds that are in it, until the room is over
        internal int Lefts; int explained; internal static string Title(string what) { var t = what.StartsWith("gun:", StringComparison.Ordinal) ? null : PitTool.Make(what); return t != null ? t.Label : R23HandsWeapons.WeaponDisplayName(what.StartsWith("gun:", StringComparison.Ordinal) ? what.Substring(4) : what); } static string Title(Carried c) { return c.Tool != null ? c.Tool.Label : Title(c.What); }
        internal readonly List<string> Said = new List<string>(); void Word(string title, string sub, bool good) { if (Said.Count > 40) Said.RemoveAt(0); Said.Add(title + "|" + sub); if (!Run.Quiet) Run.Script?.Perform("slam", good ? 1 : 0, 0, Vector3.zero, title + "|" + sub); }
        void Leave(Carried c, PitItem beside)
        {
            int loaded = c.IsGun && c.Gun != null ? Guns.ReadWeaponState(c.Gun).Loaded : -1; Drop(c); Lefts++; Lay(c.What, loaded, beside, null); Word(Title(c.What) + " LEFT HERE", explained++ > 3 ? "" : Shoots(c.What) ? "YOU CARRY TWO GUNS" : "YOU CARRY TWO OF THESE", true);
        }
        /// <summary>For this player alone: on the stand the new thing came from, or on the floor right beside it (beside: null: beside the player).</summary>
        PitItem Lay(string what, int loaded, PitItem beside, string word)
        {
            bool stand = beside != null && beside.Stand; Vector3 at = beside != null ? beside.At : Run.Water.Wet(Me.Chest) ? Me.Chest + Vector3.down * .35f : Run.OnFloor(Me.Feet + Vector3.up * .3f); if (!stand) at = Beside(at, beside == null ? .8f : .55f); var left = Run.Items.Keep(what, at, beside != null ? beside.Yaw : Mathf.Atan2(Me.Look.x, Me.Look.z) * Mathf.Rad2Deg, stand ? 1.12f : 0f, loaded, Me);
            if (word != null) Word(Title(what), word, true); if (!Run.Quiet) Run.Sound.Play("pickup_item", Run.Items.Center(left), .5f); return left;
        }
        Vector3 Beside(Vector3 at, float far)
        {
            var ahead = PitNav.Flat(Me.Look).normalized; if (ahead.sqrMagnitude < .5f) ahead = Vector3.forward; bool wet = Run.Water.Wet(at + Vector3.up * .3f);
            for (int k = 0; k < 7; k++) { var p = at + Quaternion.Euler(0, k == 0 ? 90f : k == 1 ? -90f : k == 2 ? 45f : k == 3 ? -45f : k == 4 ? 0f : k == 5 ? 135f : -135f, 0) * ahead * far; if (!Run.Floor.Clear(at + Vector3.up * .5f, p + Vector3.up * .5f)) continue; if (wet) return p; var q = Run.OnFloor(p + Vector3.up * .3f); if (Mathf.Abs(q.y - at.y) < .5f && (Run.Floor.Nav == null || Run.Floor.Nav.Walkable(q, .4f))) return q; } return at;
        }
        /// <summary>The rounds still in a gun that is given up for another of its kind go into the pocket.</summary>
        void Pour(Carried c) { if (c.Gun == null) return; int loaded = Guns.ReadWeaponState(c.Gun).Loaded; Pocketed(c.Name, loaded); }
        void Pocketed(string gun, int rounds) { string family = Networking.R24LanLoadout.Family(gun); if (family != null && rounds > 0) Guns.ApplyReserveSupply("pit-pour/" + ++supplies + "/" + Run.Clock.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), family, rounds); }
        // ---- stolen: a thief has it, or it lies where he fell. If neither is true any more, or we went on without it, it is back
        sealed class Stolen { public string What; public int Room; public float Gone; } readonly List<Stolen> stolen = new List<Stolen>(); float lookFor; internal int Robberies, Returned;
        internal string Rob(Predicate<string> can)
        {
            Predicate<Carried> fits = x => !Worn(x.What) && x.What != "shield" && can(x.What); var c = Held != null && Bag.Contains(Held) && fits(Held) ? Held : Bag.FindLast(x => x.IsGun && fits(x)) ?? Bag.FindLast(fits); if (c == null) return null; Drop(c); Robberies++; stolen.Add(new Stolen { What = c.What, Room = Run.Script == null ? -1 : Run.Script.RoomNow }); Word(Title(c) + " STOLEN", "HIT THE THIEF, IT DROPS IT", false); Changed?.Invoke("fists"); return c.What;
        }
        void Missing(float dt)
        {
            if (stolen.Count == 0 || (lookFor -= dt) > 0f) return; lookFor = .5f; int room = Run.Script == null ? -1 : Run.Script.RoomNow; for (int k = stolen.Count - 1; k >= 0; k--)
            {
                var s = stolen[k]; if (Has(s.What)) { stolen.RemoveAt(k); continue; } bool there = false; foreach (var f in Run.Foes) there |= !f.Dead && f.Loot == s.What; foreach (var i in Run.Items.All) there |= !i.Gone && i.What == s.What && !i.Had.Contains(Me.Index); if (there && s.Room == room) { s.Gone = 0f; continue; } if ((s.Gone += .5f) < 3f || Me.Down) continue; stolen.RemoveAt(k); Returned++; Lay(s.What, -1, null, "IS BACK. TAKE IT");
            }
        }
        /// <summary>Is there anything in the bag that still hurts somebody? A blade always does, a gun only with rounds.</summary>
        internal bool Armed { get { foreach (var c in Bag) { if (c.What == "shield") continue; if (!c.IsGun) { if (c.Tool != null && c.Tool.Count != 0) return true; continue; } if (c.Gun != null && Guns.ReadWeaponState(c.Gun).Loaded + Guns.ReadReserve(c.Gun) > 0) return true; } return owed.Count > 0; } }
        internal bool AnyGun { get { return Bag.Exists(c => c.IsGun); } }
        void Put(PitTool t) { t?.Show(false); }
        /// <summary>A gun drawn while one of our things was still in the hand: the game gives the hand free one frame later.</summary>
        Carried next; float nextFor;

        /// <summary>Takes a new thing in the hand that reached for it. A third gun swaps places with a gun, a third thing to swing with a thing to swing.</summary>
        internal bool Take(string what, PitItem item)
        {
            var same = Bag.Find(c => c.What == what); if (same != null) { if (same.IsGun) { bool any = false; if (item != null && item.Used) { any = item.Loaded > 0; Pocketed(same.Name, item.Loaded); } else any = Fill(same, 1f); if (Held != same) Hold(same); return any || item != null && (item.Stand || item.Kept); } if (Held != same) Hold(same); (same.Tool as Tools.Potion)?.More(); return true; }
            var old = Full(what) ? Leaves(what) : null; if (what == "shield") Slung = false; var c2 = new Carried { What = what }; if (!Equip(c2, item)) return false; Bag.Add(c2); if (old != null) Leave(old, item); /* only when the new one is really there */ if (c2.IsGun && (item == null || !item.Used)) Fill(c2, 1f); Blank(c2); Hold(c2); Changed?.Invoke(what); return true;
        }
        bool Equip(Carried c, PitItem item = null)
        {
            if (!c.IsGun) { c.Tool = PitTool.Make(c.What); if (c.Tool == null) return false; c.Tool.Bind(this, Run); if (c.What == "shield") { armAway = Slung; armFor = 0f; c.Tool.Show(!Slung); } return true; }
            if (Held != null && Held.Tool != null) { Put(Held.Tool); Held = null; } Me.Loop.PitHandsFree(); string id; var at = Me.Hands[Me.Main].At; if (item != null && item.World != null) { if (!Guns.CollectCatalogWorldWeapon(item.World, Me.Main)) return false; c.Gun = item.World; return true; } if (!Guns.SpawnWorldWeapon(c.Name, 1, at, Me.Hands[Me.Main].Turn, out id)) return false; if (!Guns.CollectCatalogWorldWeapon(id, Me.Main)) { Guns.DespawnWorldWeapon(id); return false; } c.Gun = id; return true;
        }
        void Drop(Carried c)
        {
            Bag.Remove(c); if (Held == c) Held = null; if (c.Tool != null) { c.Tool.Dispose(); return; } if (c.Gun == null) return; if (Guns.HasWeapon && Guns.ActiveWeaponActionId == c.Gun) Guns.HolsterCurrent(); if (Guns.DropOwned(c.Gun, Me.Feet + Vector3.down * 40f, Quaternion.identity)) Guns.DespawnWorldWeapon(c.Gun);
        }
        /// <summary>Everything, one after the other: a coat check, a scanner. Thieves use Rob.</summary>
        internal string Lose() { var c = Held != null && Bag.Contains(Held) ? Held : Bag.FindLast(x => x.IsGun) ?? (Bag.Count > 0 ? Bag[Bag.Count - 1] : null); if (c == null) return null; Drop(c); Changed?.Invoke("fists"); return c.What; }
        /// <summary>The newest thing in the bag that is swung or thrown; null: fists.</summary>
        internal Carried Blade { get { return Bag.FindLast(c => !Shoots(c.What) && c.What != "shield" && (c.IsGun || c.Tool != null && c.Tool.Count != 0)); } }
        float refused;
        /// <summary>null: fists.</summary>
        internal void Hold(Carried c)
        {
            if (c != null && c.What == "shield") return; if (Held != null && !(Held.Tool is Tools.Potion)) last = Held;
            if (Run.GunsRest && c != null && Shoots(c.What)) { if (refused <= 0f && !Run.Quiet) { refused = 5f; Run.Sound.Play("armor_tink", Me.Hands[Me.Main].At, 1f); Run.Script?.Perform("slam", 0, 0, Vector3.zero, "NO GUNS HERE|USE SOMETHING YOU SWING"); } if (Held != null && !Shoots(Held.What)) return; c = Blade; }
            next = null; if (Held == c) return; Put(Tool); if (c == null || !c.IsGun) { if (Guns.HasWeapon) Guns.HolsterCurrent(); Held = c; c?.Tool.Show(true); } else { Held = c; Me.Loop.PitHandsFree(); if (!Guns.HasWeapon || Guns.ActiveWeaponActionId != c.Gun) if (!Guns.EquipOwned(c.Gun, Me.Main)) { Held = null; next = c; nextFor = 1f; } } if (!Run.Quiet) Run.Sound.Play("fists_swing", Me.Hands[Me.Main].At, .6f); Changed?.Invoke(c == null ? "fists" : c.What);
        }
        /// <summary>The wheel's button, only tapped: bare hands; once more, and what they held last is back.</summary>
        internal void Tap() { if (!Awake) return; if (Held != null || Guns.HasWeapon) { Hold(null); return; } var c = last != null && Bag.Contains(last) ? last : Bag.FindLast(x => x.What != "shield" && (x.Tool == null || x.Tool.Count != 0)); if (c != null) Hold(c); }
        internal void Tell9(string title, string sub) { Word(title, sub, true); }
        internal bool Pick(string id) { if (id == "pit:fists") { Hold(null); return true; } if (id == "pit:grapple") { if (!Me.HasHook) return false; Me.PutHook(); return true; } if (id == "pit:shield" && Owned != null) { Slung = !Slung; Word(Slung ? "SHIELD PUT AWAY" : "SHIELD ON YOUR ARM", Slung ? "THE WHEEL BRINGS IT BACK" : "", true); PitSelf.Buzz(1 - Me.Main, .6f, .06f); return true; } foreach (var c in Bag) if (id == "pit:" + c.What || id == c.Gun) { Hold(c); return true; } return false; }

        // ---- ammunition: a found gun comes loaded, with three more magazines
        /// <summary>0.5.1: guns hit a little softer down here (PitLevel.Guns), and every box and every found gun brings this much more.</summary>
        internal static float More = 1.15f;
        /// <summary>How many magazines there are in all guns together, pockets included (-1: no gun that needs any).</summary>
        internal float Magazines
        {
            get
            {
                float sum = -1f; counted.Clear(); foreach (var c in Bag)
                {
                    if (!c.IsGun || c.Gun == null) continue; string family = Networking.R24LanLoadout.Family(c.Name); int most = R23HandsWeapons.WeaponCapacity(c.Name); if (family == null || most <= 0) continue; if (sum < 0f) sum = 0f;
                    sum += (Guns.ReadWeaponState(c.Gun).Loaded + (counted.Contains(family) ? 0 : Guns.ReadReserve(c.Gun))) / (float)most; if (!counted.Contains(family)) counted.Add(family);
                }
                return sum;
            }
        }
        readonly List<string> counted = new List<string>(4);
        internal static int Pocket(string gun) { switch (gun) { case "m1014": case "pump12": return 40; case "px4": return 60; case "1911": return 48; case "magnum": return 60; case "hand50": return 35; case "tec9": return 96; case "lever": return 56; case "dt11": return 24; case "drum12": return 36; case "matadors": return 40; case "fal": return 75; case "spr": return 40; case "s85": return 20; case "xbow": return 14; case "m60": return 75; case "gl40": return 12; case "smaw": return 2; case "awp": return 15; default: return 100; } }
        bool Fill(Carried c, float share)
        {
            var info = Guns.ReadWeaponState(c.Gun); int have = Guns.ReadReserve(c.Gun), want = Mathf.Min(Mathf.CeilToInt(Pocket(c.Name) * More * (Me.Wear == null ? 2f : 1f + Me.Wear.Boxes)), have + Mathf.CeilToInt(Pocket(c.Name) * More * share)); string family = Networking.R24LanLoadout.Family(c.Name); if (family == null || want <= have) return false; Guns.ApplyReserveSupply("pit/" + ++supplies + "/" + Run.Clock.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), family, want - have); return true;
        }
        internal bool Ammo(float share) { bool any = false; foreach (var c in Bag) if (c.IsGun) any |= Fill(c, share * .5f * (Me.Wear == null ? 1f : Me.Wear.Boxes)); else if (c.Tool.Refill()) any = true; return any; }
        internal bool Has(string what) { return Bag.Exists(c => c.What == what); }

        // ---- checkpoints, sections with a rule ("blades only")
        internal void Save() { saved = new List<Carried>(); foreach (var c in Bag) saved.Add(new Carried { What = c.What, Loaded = c.IsGun ? Guns.ReadWeaponState(c.Gun).Loaded : -1, Reserve = c.IsGun ? Guns.ReadReserve(c.Gun) : 0 }); foreach (var s in stolen) if (!saved.Exists(c => c.What == s.What) && !Full(s.What)) saved.Add(new Carried { What = s.What }); /* what a thief has right now is ours all the same */ savedHeld = Held == null ? null : Held.What; }
        internal void Restore()
        {
            var want = new List<Carried>(saved); string held = savedHeld; Clear(); Awake = true; foreach (var s in want) { var c = new Carried { What = s.What }; if (!Equip(c)) { if (c.IsGun) Owe(c.What); continue; } Bag.Add(c); if (c.IsGun) { int need = Mathf.Max(s.Reserve + s.Loaded, Pocket(c.Name) / 2), have = Guns.ReadReserve(c.Gun); string family = Networking.R24LanLoadout.Family(c.Name); if (family != null && need > have) Guns.ApplyReserveSupply("pit-back/" + ++supplies + "/" + Run.Clock.ToString("0.00", System.Globalization.CultureInfo.InvariantCulture), family, need - have); Held = c; } } Hold(Bag.Find(c => c.What == held));
        }
        internal void Clear() { owed.Clear(); stolen.Clear(); foreach (var c in new List<Carried>(Bag)) Drop(c); Bag.Clear(); Held = null; if (Guns.Ready) { Guns.ConfigureLocalMatchLoadout(new int[0]); EmptyPockets(Guns); } }
        /// <summary>No ammunition but what you find.</summary>
        internal static void EmptyPockets(R23HandsWeapons guns) { foreach (var family in Networking.R24LanLoadout.StartingReserves().Keys) guns.ReconcileNetworkReserve(family, 0); }
        internal void Stow() { Awake = false; Put(Tool); Arm?.Show(false); if (Guns.HasWeapon) Guns.HolsterCurrent(); }
        internal void Wake() { if (Awake) return; Awake = true; Arm?.Show(true); var h = Held; Held = null; if (h != null && Bag.Contains(h)) Hold(h); }

        internal PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back)
        {
            back = -way; if (!Awake) return PitGuard.None; { var arm = Arm; if (arm != null) { var g = arm.Guard(at, way, size, damage, out back); if (g != PitGuard.None) return g; } } if (Tool != null) { var g = Tool.Guard(at, way, size, damage, out back); if (g != PitGuard.None) { PitSelf.Buzz(Me.Main, .8f, .08f); return g; } }
            // A sword held across the way of a blow stops it; moving, it sends small things back.
            Vector3 low, tip; if (Held != null && Held.IsGun && Guns.PitBlade(out low, out tip)) { float near = PitTool.Near(at - way.normalized * .2f, at + way.normalized * .5f, low, tip); if (near < (size > .29f && size < .31f ? .14f : .3f) + size) { /* a blow (.3) wants the blade really in its way, a bullet is forgiving */ PitSelf.Buzz(Me.Main, .9f, .08f); bool quick = Me.Hands[Me.Main].V.magnitude > 1.1f; back = PitTool.Homeward(Run, at, way, 1.4f); return quick ? PitGuard.Bat : PitGuard.Block; } }
            return PitGuard.None;
        }
        /// <summary>Right before the picture: what the hands hold is where the hands are now.</summary>
        internal void Late() { if (!Awake) return; (Held != null ? Held.Tool : null)?.Late(); Arm?.Late(); }
        internal void Dispose() { foreach (var c in Bag) c.Tool?.Dispose(); fists?.Dispose(); Bag.Clear(); }
    }

    /// <summary>One odd thing for the hand. +Y is where the thumb points (the shaft), +Z where the knuckles point.</summary>
    internal abstract class PitTool
    {
        protected PitTools Bag; protected PitRun Run; protected PitRig Rig; internal string Id; internal virtual bool BothHands { get { return false; } } internal virtual string Label { get { return Id.ToUpperInvariant(); } } internal virtual string Detail { get { return ""; } } /// <summary>What is left in it, -1: nothing to count.</summary>
        internal virtual int Count { get { return -1; } } internal static readonly string[] Kinds = { "brolly", "axe", "shirtgun", "pan", "cleaver", "hotsauce", "records", "theremin", "micdrop", "tuningfork", "raygun_echo", "drink", "bow", "shield", "potion_chicken", "potion_feather", "potion_tiny", "axeofaxes", "shovel", "chainguitar", "jackhammer" };
        protected PitSelf Me { get { return Bag.Me; } } protected int Hand { get { return Bag.Me.Main; } }
        protected PitHand H { get { return Me.Hands[Hand]; } } protected PitHand Other { get { return Me.Hands[1 - Hand]; } }
        readonly Dictionary<PitFoe, float> struck = new Dictionary<PitFoe, float>(); protected float Clock; Vector3 a0, b0; bool swept;
        internal void Bind(PitTools bag, PitRun run) { Bag = bag; Run = run; var model = run.Quiet ? null : run.Prop(Id); if (model != null) { Rig = new PitRig(model, run.Stage, "Tool " + Id) { Stiff = true }; Rig.Root.gameObject.SetActive(false); } Ready(); }
        protected virtual void Ready() { }
        internal virtual void Show(bool on) { if (Rig != null) Rig.Root.gameObject.SetActive(on); swept = false; }
        internal void Step(float dt) { Clock += dt; if (Rig != null) { Rig.Root.SetPositionAndRotation(H.At, H.Turn); Rig.Light = Color.Lerp(Run.Floor.LightAt(H.At), Color.white, .25f); } Use(dt); Rig?.Step(dt); parts.Clear(); Seat(); }
        // Every part of a held thing sits in its hand. The controllers are read once more right before the picture is drawn, and the gloves with them: the parts go along, or the thing trails one picture behind the hand (0.5.1).
        struct Part { public Transform What; public int Hand; public bool Two; public Vector3 At, From, To; public Quaternion Turn; } readonly List<Part> parts = new List<Part>(4);
        /// <summary>Which rigs hang on which hand. two: it lies along the line between both hands.</summary>
        protected virtual void Seat() { Stick(Rig, Hand); }
        protected void Stick(PitRig rig, int hand, bool two = false)
        {
            if (rig == null || !rig.Root.gameObject.activeSelf) return; var h = Me.Hands[hand]; var back = two ? Quaternion.identity : Quaternion.Inverse(h.Turn); parts.Add(new Part { What = rig.Root, Hand = hand, Two = two, At = back * (rig.Root.position - h.At), Turn = back * rig.Root.rotation, From = h.At, To = Me.Hands[1 - hand].At });
        }
        internal void Late()
        {
            for (int i = 0; i < parts.Count; i++)
            {
                var p = parts[i]; if (p.What == null) continue; Vector3 at; Quaternion turn; Me.Now(p.Hand, out at, out turn); if (p.Two) { Vector3 other; Quaternion none; Me.Now(1 - p.Hand, out other, out none); turn = Quaternion.FromToRotation(p.To - p.From, other - at); } p.What.SetPositionAndRotation(at + turn * p.At, turn * p.Turn);
            }
        }
        protected abstract void Use(float dt);
        internal virtual void Rest(float dt) { Clock += dt; }
        /// <summary>Cords and the like: drawn once per picture.</summary>
        internal virtual void Draw(PitFx fx) { }
        internal virtual bool Refill() { return false; }
        internal virtual PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { back = -way; return PitGuard.None; }
        internal virtual void Dispose() { Rig?.Dispose(); Rig = null; }
        /// <summary>For friends: where the thing is, and whether it is being used (open, pouring, singing).</summary>
        internal bool Where(out Vector3 at, out Quaternion turn) { at = H.At; turn = H.Turn; if (Rig != null && Rig.Root.gameObject.activeSelf) { at = Rig.Root.position; turn = Rig.Root.rotation; } return Rig == null || Rig.Root.gameObject.activeSelf; }
        internal virtual bool Using { get { return false; } }
        /// <summary>What a friend's tool does, ten times a second while it is used: to look at only.</summary>
        internal static void FriendUses(PitRun run, PitBody who, string what, Vector3 at, Quaternion turn) { if (what == "hotsauce") Tools.Hotsauce.Stream(run, who, at + turn * new Vector3(0, .26f, .02f), turn * Vector3.forward); else if (what == "theremin") Tools.Theremin.Song(run, at, turn * Vector3.forward); else if (what == "raygun_echo") Tools.EchoGun.Friend(run, at, turn); }
        protected Vector3 At(float x, float y, float z) { return H.At + H.Turn * new Vector3(x, y, z); }

        /// <summary>A shaft moved through the air: everything it met and had not met just now takes the blow.</summary>
        protected int Sweep(Vector3 a, Vector3 b, float thick, float least, Func<float, float> damage, float push, float again = .3f, PitPain pain = PitPain.Bash, float stagger = .4f)
        {
            float dt = Mathf.Max(.001f, Time.deltaTime > 0f ? Time.deltaTime : .011f); if (!swept) { a0 = a; b0 = b; swept = true; return 0; } var move = b - b0 - Me.Velocity * dt * .8f; float speed = move.magnitude / dt; int n = 0;
            if (speed >= least && speed < 40f) for (int i = 0; i < Run.Foes.Count; i++)
                {
                    var f = Run.Foes[i]; if (!f.Targetable) continue; float last; if (struck.TryGetValue(f, out last) && Clock - last < again) continue; if (Mathf.Min(f.Gap(a, b), f.Gap(a0, b0)) > thick + .25f + speed * dt) continue; Vector3 at; int shape = -1; float best = float.PositiveInfinity; Vector3 on = f.Middle;
                    for (int k = 0; k <= 3; k++) { var p = Vector3.Lerp(a, b, k / 3f); var q = Vector3.Lerp(a0, b0, k / 3f); int s = f.ShapeOnWay(q, p, thick, out at); float d = float.PositiveInfinity; for (int m = 0; m <= 4; m++) d = Mathf.Min(d, Vector3.Distance(Vector3.Lerp(q, p, m * .25f), at)); if (d < best) { best = d; shape = s; on = at; } }
                    if (best > thick) continue; struck[f] = Clock; n++; Run.Strike(f, shape, damage(speed), on, move.normalized, Me, push, pain, stagger); PitSelf.Buzz(Hand, .75f, .07f);
                }
            a0 = a; b0 = b; return n;
        }
        protected static float Grade(float speed, float slow, float fast, float low, float high) { return Mathf.Lerp(low, high, Mathf.InverseLerp(slow, fast, speed)); }
        internal static float Near(Vector3 a, Vector3 b, Vector3 c, Vector3 d) { float best = float.PositiveInfinity; for (int i = 0; i <= 8; i++) { var p = Vector3.Lerp(a, b, i / 8f); var u = d - c; float t = Mathf.Clamp01(Vector3.Dot(p - c, u) / Mathf.Max(1e-5f, u.sqrMagnitude)); best = Mathf.Min(best, Vector3.Distance(p, c + u * t)); } return best; }
        /// <summary>Back to whoever threw it (or whoever stands that way).</summary>
        internal static Vector3 Homeward(PitRun run, Vector3 at, Vector3 way, float faster) { var f = run.NearestFoe(at, 24f, -way, 32f); var d = f != null ? (f.Middle - at).normalized : -way.normalized; return d * Mathf.Max(11f, way.magnitude * faster); }

        internal static PitTool Make(string id)
        {
            PitTool t; switch (id)
            {
                case "jackhammer": t = new Tools.Jackhammer(); break; /* floor 9 */ case "fists": t = new Tools.Fists(); break; case "brolly": t = new Tools.Brolly(); break; case "axe": t = new Tools.Axe(); break; case "shirtgun": t = new Tools.Shirtgun(); break; case "pan": t = new Tools.Pan(); break; case "cleaver": t = new Tools.Cleaver(); break; case "hotsauce": t = new Tools.Hotsauce(); break; case "records": t = new Tools.Records(); break; case "theremin": t = new Tools.Theremin(); break; case "micdrop": t = new Tools.Micdrop(); break; case "tuningfork": t = new Tools.Tuningfork(); break; case "raygun_echo": t = new Tools.EchoGun(); break; case "drink": t = new Tools.Drinks(); break; case "bow": t = new Tools.Bow(); break; case "shield": t = new Tools.Shield(); break; case "potion_chicken": case "potion_feather": case "potion_tiny": t = new Tools.Potion(); break; case "axeofaxes": t = new Tools.AxeOfAxes(); break; case "shovel": t = new Tools.Shovel(); break; case "chainguitar": t = new Tools.ChainGuitar(); break; default: return null;
            }
            t.Id = id; return t;
        }
    }
}
#endif
