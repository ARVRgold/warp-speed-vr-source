#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor8(Dictionary<string, Func<PitBrain>> table)
        {
            table["tolltroll"] = () => new Brains.TollTroll(); table["sirrender"] = () => new Brains.SirRender(); table["elfesteem"] = () => new Brains.ElfEsteem(); table["shortfuse"] = () => new Brains.ShortFuse(); table["catapult"] = () => new Brains.Catapult(); table["spellingbee"] = () => new Brains.SpellingBee(); table["treasurejest"] = () => new Brains.TreasureJest(); foreach (string k in new[] { "a", "b", "c", "d", "e" }) { string which = k; table["knight_" + k] = () => new Brains.Knight(which[0]); } table["roundtable"] = () => new Brains.RoundTable(); table["hoardrock"] = () => new Brains.HoardRock();
            table["chain_draw"] = () => new Brains.RedLock(); table["points"] = () => new Brains.Points(); table["mirror"] = () => new Brains.BigMirror(); table["fuse_amp"] = () => new Brains.FuseAmp(); table["strawman"] = () => new Brains.StrawMan(); var shots = Brains.RealmShots.Furball;
            // Noises: borrowed from whoever sounds most like them; what is new is in Sound/sounds.json (group f8).
            Lend("tolltroll", "bouncer", "bouncer_tell_slam", "axe_swing_hard"); Lend("sirrender", "silverservice", "glint", "cleaver_swing"); Lend("elfesteem", "popstar", "glint", "bow_shot"); Lend("shortfuse", "oddsock", "bow_lit", "cleaver_swing"); Lend("catapult", "copycat", "copycat_tell_pounce", "shirtgun_fire"); Lend("spellingbee", "wobble", "glint", "record_throw"); Lend("treasurejest", "baggagecase", "bell_ring", "baggagecase_do_chomp"); foreach (string k in new[] { "a", "b", "c", "d", "e" }) Lend("knight_" + k, "silverservice", "glint", "cleaver_swing_hard"); Lend("roundtable", "wobble", "glint", "boom"); Lend("hoardrock", "mamahoard", "worm_hum", "worm_strike"); PitSound.Like["hoardrock_idle"] = "worm_hum"; PitSound.Like["hoardrock_move"] = ""; /* two that others own, loaded with him */ PitSound.Like["hoardrock_laugh"] = "deadhead_laugh"; PitSound.Like["hoardrock_rock"] = "copycat_do_pounce";
            foreach (string thing in new[] { "chain_draw", "points", "mirror", "fuse_amp", "strawman" }) foreach (string what in new[] { "_idle", "_move", "_spawn", "_hurt", "_die", "_tell", "_do" }) PitSound.Like[thing + what] = ""; PitSound.Like["strawman_hurt"] = "bow_hit";
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>What HEAVY MEDIEVAL throws. Everything but fire bombs under one's feet can be sent back with the shield.</summary>
    internal static class RealmShots
    {
        internal static readonly Color Gold = new Color(1f, .82f, .25f), Rune = new Color(1f, .25f, .3f), Ember = new Color(1f, .52f, .12f), Silver = new Color(.85f, .92f, 1f), Leaf = new Color(.35f, .95f, .85f);
        internal static readonly PitShotKind Furball = new PitShotKind("furball") { Speed = 13f, Fall = 7f, Damage = 12f, Splash = 1.3f, SplashDamage = 7f, Radius = .26f, Push = 3f, Life = 6f, Spin = 300f, Ink = new Color(1f, .7f, .45f), Pain = PitPain.Bash, Sound = "thump" }, Catball = new PitShotKind("catball") { Speed = 12f, Fall = 6f, Damage = 16f, Radius = .4f, Push = 5f, Life = 6f, Spin = 420f, Ink = new Color(1f, .7f, .45f), Pain = PitPain.Bash, Sound = "copycat_do_pounce" };
        internal static readonly PitShotKind Coin = new PitShotKind("disc") { Id = "tollcoin", Speed = 10.5f, Damage = 8f, Radius = .16f, Push = 1.5f, Life = 3f, Spin = 900f, Size = .5f, Ink = Gold, Pain = PitPain.Bash, Sound = "counter_bell" }, Halo = new PitShotKind("halo") { Speed = 9.5f, Damage = 10f, Radius = .24f, Push = 2f, Life = 2.8f, Spin = 700f, Returns = true, Ink = Gold, Pain = PitPain.Cut, Sound = "bell_ring" }, Spare = new PitShotKind("sparepart") { Speed = 12f, Fall = 5f, Damage = 10f, Radius = .16f, Life = 4f, Ink = Silver, Pain = PitPain.Bash, Sound = "armor_tink" }, Elf = new PitShotKind("elfarrow") { Speed = 13.5f, Fall = 1.5f, Damage = 13f, Radius = .1f, Life = 4f, Spin = 0f, Tumble = false, Ink = Leaf, Pain = PitPain.Cut, Sound = "bow_hit" };
        /// <summary>What the round table sings: one long wrong note after another.</summary>
        internal static readonly PitShotKind Wrong = new PitShotKind("record") { Id = "wrongnote", Speed = 10f, Damage = 10f, Radius = .28f, Push = 2f, Life = 4f, Spin = 600f, Ink = new Color(1f, .35f, .54f), Pain = PitPain.Noise, Sound = "record_throw" };
        internal static readonly PitShotKind[] Runes = { Spell("rune_chicken", 0), Spell("rune_feather", 1), Spell("rune_tiny", 2) };
        static PitShotKind Spell(string id, int kind) { return new PitShotKind(id) { Speed = 8.5f, Damage = 5f, Radius = .2f, Push = 1f, Life = 4f, Spin = 200f, Ink = PitSpells.Inks[kind], Pain = PitPain.Shock, Sound = "spell_off", Landed = (run, s, body) => { if (run.Quiet) return; run.Fx.Burst(PitBit.Puff, s.At, 8, 2.2f, .4f, .5f, s.Kind.Ink, 0f); if (body == null || !body.Owned) return; run.Sound.Play(kind == 0 ? "chicken_cluck" : kind == 1 ? "spell_feather" : "spell_tiny", body.Chest, 1f); run.Fx.Burst(PitBit.Feather, body.Chest + body.Look * .5f, 10, 1.4f, .12f, 1.2f, kind == 0 ? Color.white : s.Kind.Ink, .8f); } }; }
        /// <summary>HOARD ROCK's: slow, large, red round it. The shield sends it home.</summary>
        internal static readonly PitShotKind Blob = new PitShotKind("fireblob") { Speed = 12f, Fall = 2.5f, Damage = 18f, Splash = 2f, SplashDamage = 10f, Radius = .5f, Push = 5f, Life = 7f, Spin = 160f, Ink = Ember, Pain = PitPain.Fire, Sound = "boom" }, Far = new PitShotKind("fireblob") { Id = "farblob", Speed = 13.5f, Damage = 10f, Splash = 1.6f, SplashDamage = 4f, Radius = .8f, Push = 2f, Life = 7f, Spin = 160f, Size = 1.6f, Ink = Ember, Pain = PitPain.Fire, Sound = "boom" };
    }

    /// <summary>What everybody of this floor shares: from TourBrain, plus a place on a wall, a ladder, a passing cliff.</summary>
    internal abstract class RealmBrain : TourBrain
    {
        protected Vector3 Place(string mark, Vector3 or) { Vector3 at; float yaw; return Run.Floor.Mark(Me.Room, mark, out at, out yaw) ? at : or; }
        protected bool HasMark(string mark) { Vector3 at; float yaw; return Run.Floor.Mark(Me.Room, mark, out at, out yaw); }
        /// <summary>A foe in the air beside ASHLEY: so far down the canyon, beside and above her home (host).</summary>
        internal bool Rides; internal float S, X, Y; internal void Fly(float s, float x, float y) { Rides = true; Drives = Rooted = true; Me.Flying = true; S = s; X = x; Y = y; Put(); } /// <summary>A ride that is no flight (the cart of 05): where a place that far down the way is now, and how far we are.</summary>
        internal static Func<float, float, float, Vector3> Path; internal static Func<float> Went; protected static float Went_ { get { return Went != null ? Went() : PitDragon.Now != null ? PitDragon.Now.Dist : 0f; } } void Put() { var d = PitDragon.Now; if (Path != null) Me.Pos = Path(S, X, Y); else if (d != null) Me.Pos = d.Place(S, X, Y); }
        internal override void Drive(float dt) { if (PitDragon.Now == null && Path == null) return; Put(); if (T != null) Me.Face(T.Feet); if (S - Went_ < -9f && Run.Host) Run.Kill(Me, -1, Vector3.zero); }
        /// <summary>The words of the shield: it was pushed into me.</summary>
        internal override void Heard(int word, PitBody from) { if (word == PitRun.WordPushed && !Me.Dead) Shoved(from); } protected virtual void Shoved(PitBody by) { }
        /// <summary>To the mark nearest to where the target can be seen from.</summary>
        protected Vector3 Nearest(string prefix, Vector3 to, float least = 0f) { Vector3 best = Me.Pos; float far = float.PositiveInfinity; int n = Run.Floor.Marks(Me.Room, prefix); for (int i = 1; i <= n; i++) { var at = Place(prefix + i, Me.Pos); float d = Vector3.Distance(at, to); if (d < least || d >= far) continue; bool free = true; foreach (var f in Run.Foes) if (f != Me && !f.Dead && (f.Pos - at).sqrMagnitude < 1.5f) free = false; if (free) { far = d; best = at; } } return best; }
    }

    /// <summary>TOLL TROLL: a till for a belly, a barrier for a club. The question: what does he pay with? The answer: when the drawer springs open, shoot the money.</summary>
    internal sealed class TollTroll : RealmBrain
    {
        internal static bool Asks; /* host: he still only holds his hand out */ int turn; float till; internal override float Shy { get { return 4.4f; } } internal override bool Worth { get { return !Asks; } }
        internal override void Setup()
        {
            Stagger = 0f; Me.Heft = 9f; Me.TurnRate = 200f; Guts = PitBit.Star; GutsInk = RealmShots.Gold; GutsCount = 30; On("do_sweep", new PitBlow { Damage = 16f, Reach = 3.4f, Arc = 75f, Low = 1.15f, High = 1.9f, Push = 5f, Sound = "axe_hit" }); On("do_grab", new PitBlow { Damage = 14f, Reach = 2.5f, Arc = 40f, High = 2.6f, Push = 4f });
            On("ring", "open", () => { Shoot(RealmShots.Coin, "drawer", Me.Aim, 2 + Run.Level.Ranged, 24f); if (Run.Quiet) return; Run.Sound.Play("counter_bell", Me.Rig.Point("drawer"), 1f); Fx.Burst(PitBit.Star, Me.Rig.Point("drawer"), 8, 3f, .16f, .7f, RealmShots.Gold, 5f); });
        }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Asks) { Loop("toll"); if (T != null) Me.Face(T.Feet); yield return .1f; yield break; } if (Doing("toll")) Me.Rest(); turn++; yield return Approach(3.6f, 2.2f, 1.15f); if (Far > 4.4f) { Run.Glint(Me, "drawer", true); yield return Still(.4f * Run.Level.Tell); yield return Money(); yield break; } yield return Claim(true, 4f, 2.5f); if (!Turn) { Free(); yield break; } yield return Approach(2.9f, 1.6f, 1.3f); if (Far < 2.6f && turn % 2 == 0) yield return Strike("grab"); else yield return Strike("sweep"); Free(); yield return Money();
        }
        /// <summary>Every blow opens the till: that is his whole trouble.</summary>
        IEnumerator Money() { yield return Do("ring", 1f, T == null ? Me.Aim : Ahead(RealmShots.Coin.Speed, .5f)); yield return Lies("open", 2.9f); yield return Do("shut"); yield return Rest(Rnd(.4f, .9f)); }
        protected override void Shoved(PitBody by) { if (!Me.Is(PitMood.Open)) Me.Rethink(Money()); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { if (Asks) return 0f; return Me.Is(PitMood.Open) ? WeakShape(shape) ? 1.35f : .8f : .4f; }
        internal override void Frame(float dt) { if (!Me.Dead && Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("drawer"), .8f, dt, RealmShots.Gold); }
        internal override void Fell(Vector3 push) { Linger = 1.6f; if (!Run.Quiet) { Fx.Confetti(Me.Middle, 30, 6f); Run.Sound.Play("counter_bell", Me.Middle, 1f); } }
    }

    /// <summary>SIR RENDER gives up. Then he does not. The question: do you believe him? The answer: hit the hand with the flag and he runs; push the shield and he rings like a bell.</summary>
    internal sealed class SirRender : RealmBrain
    {
        float hand; bool gaveUp; /* once one believes him, twice nobody does */ Vector3 foot, top; Func<bool> stands; bool climbs; float up; internal override float Shy { get { return 2.6f; } } internal bool Climbs { get { return climbs; } } internal static int Reached;
        internal override void Setup() { Stagger = .5f; GutsInk = RealmShots.Silver; Guts = PitBit.Star; On("do_lunge", new PitBlow { Damage = 15f, Reach = 2.2f, Arc = 38f, Push = 4f, Sound = "axe_hit" }); On("do_lunge", "strike", () => { if ((Me.Aim - Me.Middle).magnitude > 3.7f) Shoot(RealmShots.Spare, "hand", Me.Aim); }); if (Me.Variant == 5) { climbs = true; Drives = Rooted = true; Me.Flying = true; } }
        /// <summary>Host: up this ladder, as long as it stands.</summary>
        internal void Climb(Vector3 from, Vector3 to, Func<bool> still) { foot = from; top = to; stands = still; climbs = true; Drives = Rooted = true; Me.Flying = true; up = 0f; Me.Pos = from; Me.FaceNow(Mathf.Atan2(to.x - from.x, to.z - from.z) * Mathf.Rad2Deg); }
        internal override void Drive(float dt)
        {
            if (Rides) { base.Drive(dt); return; } if (!climbs) return; if (stands != null && !stands()) { climbs = false; Me.LastBy = Mathf.Max(Me.LastBy, 0); Run.Kill(Me, Me.LastBy, (Quaternion.Euler(0f, Me.Yaw + 180f, 0f) * Vector3.forward + Vector3.up) * 6f); return; } up = Mathf.Min(1f, up + dt * 1.75f / Mathf.Max(1f, Vector3.Distance(foot, top))); Me.Pos = Vector3.Lerp(foot, top, up); if (up < 1f) return; climbs = false; Drives = Rooted = false; Me.Flying = false; Reached++; var land = Run.OnFloor(top + Quaternion.Euler(0f, Me.Yaw, 0f) * Vector3.forward * 1.5f + Vector3.up * .5f); int n = Run.Floor.Nav.Nearest(land, 3f); Me.Rethink(Over(n >= 0 ? Run.Floor.Nav.Place(n) : land));
        }
        /// <summary>From the battlement down to the walk. Not the shared Leap: that one looks for a free line first, finds the stone he stands on, and leaves him up there for good.</summary>
        IEnumerator Over(Vector3 to) { var from = Me.Pos; Hold(PitMood.Air, true); for (float t = 0f; t < .55f; t += Dt) { float k = t / .55f; var p = Vector3.Lerp(from, to, k); p.y += .7f * 4f * k * (1f - k); Me.Vel = Me.Want = Vector3.zero; Me.Pos = p; Me.Face(to + (to - from) * .1f); yield return null; } Me.Pos = to; Hold(PitMood.Air, false); }
        /// <summary>A hit in the middle of that step may leave him where nobody can walk: down to the nearest place where one can.</summary>
        bool Astray(out Vector3 to) { to = Me.Pos; if (climbs || Rides || Me.Flying || Run.Floor.Nav == null) return false; int n = Run.Floor.Nav.Nearest(Me.Pos, 4f); if (n < 0) return false; to = Run.Floor.Nav.Place(n); return Vector3.Distance(to, Me.Pos) > .8f; }
        protected override IEnumerator Enter() { if (climbs) yield break; if (Me.Model.Has("spawn")) yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (climbs) { yield return .1f; yield break; } Vector3 back; if (Astray(out back)) yield return Over(back); else if (Me.Is(PitMood.Air)) Hold(PitMood.Air, false); if (T == null) { yield return .3f; yield break; } yield return Approach(3.4f, 2.4f, 1.1f); if (Far > 4.6f && SeesT) { yield return Claim(false, 5f, 1.6f); if (Turn) { yield return Tell("tell_lunge"); yield return Do("do_lunge", 1f, Ahead(RealmShots.Spare.Speed, .5f)); } Free(); yield return Approach(3.4f, 2f, 1.25f); if (Far > 4.6f) yield break; } if (Chance(gaveUp ? .2f : .6f)) { gaveUp = true; Loop("giveup"); yield return Rest(Rnd(.9f, 1.6f)); Me.Rest(); }
            yield return Claim(true, 3.2f, 2.5f); if (!Turn) { Free(); yield break; } yield return Approach(2.8f, 1.5f, 1.3f); if (Far < 3.6f) { yield return Tell("tell_lunge"); Me.Act("do_lunge", 1f, false, T != null ? T.Chest : Me.Aim); for (float t = 0f; t < .3f; t += Dt) { if (Far > 1.1f) Me.Go(Me.Front * 5.5f); yield return null; } yield return Still(.7f); } Free(); yield return Circle(3.4f, Rnd(.4f, 1f));
        }
        IEnumerator Rings() { Hold(PitMood.Open, true); if (!Run.Quiet) Run.Sound.Play("bell_ring", Me.Middle, 1f); yield return Do("clang"); Hold(PitMood.Open, false); } IEnumerator Panics() { yield return Do("dropflag"); Hold(PitMood.Open, true); Loop("panic"); var way = Quaternion.Euler(0f, Rnd(0f, 360f), 0f) * Vector3.forward; float t = 0f, turn = 0f; while (t < 3.2f) { t += Dt; if ((turn -= Dt) < 0f || !Run.Floor.Nav.Walkable(Me.Pos + way * .7f)) { turn = Rnd(.4f, .8f); way = Quaternion.Euler(0f, Rnd(60f, 300f), 0f) * way; } Me.Go(way * Me.Speed * 1.5f); yield return null; } Hold(PitMood.Open, false); Me.Rest(); }
        protected override void Shoved(PitBody by) { if (!climbs && !Rides) Me.Rethink(Rings()); } internal override void Stopped(PitBody by) { if (!climbs && !Rides) Me.Rethink(Rings()); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!climbs && !Rides && !Doing("panic") && !Doing("dropflag") && At(at, "hand", .3f)) { hand += amount; if (hand > 32f) { hand = 0f; Me.Rethink(Panics()); } } return amount; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.7f : climbs ? 1.5f : 1f; }
        internal override void Frame(float dt) { if (!Me.Dead && !climbs && (Doing("giveup") || Doing("tell_lunge"))) Beacon(Me.Rig.Point("hand"), .3f, dt, RealmShots.Rune); }
    }

    /// <summary>ELF ESTEEM, an archer who only shoots while the mirror says yes. The question: what does he look at? The answer: break the mirror on his bow, or the big one beside him; then he sits down and sulks.</summary>
    internal sealed class ElfEsteem : RealmBrain
    {
        float glass; int shots, blind; bool perch; internal override float Shy { get { return 7f; } } internal override bool Roosts { get { return Me != null && Me.Variant == 1; } } internal static bool Down; /* host: two are left, they come down */
        internal override void Setup() { Stagger = .5f; Guts = PitBit.Star; GutsInk = RealmShots.Leaf; perch = Me.Variant == 1; if (perch) { Rooted = true; Me.Flying = true; } On("do_shoot", RealmShots.Elf, "arrow"); On("shatter", "break", () => { if (Run.Quiet) return; var at = Me.Rig.Point("mirror"); Run.Sound.Play("glass_burst", at, .8f); Fx.Burst(PitBit.Star, at, 16, 4f, .14f, .9f, RealmShots.Silver, 7f); }); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Rides) { yield return Rest(Rnd(.5f, 1.3f)); if (S - Went_ > 9f && (shots++ < (Run.Level.Damage > 1.05f ? 2 : 1) || shots == 2 && Run.Level.Ranged > 1 && Chance(.8f))) yield return Shoot_(); yield break; } if (perch && Down) { yield return ComeDown(); yield break; } blind = perch && !SeesT ? blind + 1 : 0; if (blind > 2) { blind = 0; yield return ComeDown(); yield break; } /* nobody has to look for one who cannot see him either */
            if (!perch) { if (Far > 11f || !SeesT) yield return Approach(9f, 3f); yield return Circle(7.5f, Rnd(.6f, 1.2f)); } Loop("admire"); yield return Rest(Run.Level.Ranged > 1 ? Rnd(.4f, .8f) : Rnd(.7f, 1.3f)); Me.Rest(); yield return Claim2(); if (Turn) yield return Shoot_(); Free(); if (perch && ++shots % 3 == 0 && Chance(.7f)) yield return Vault(Nearest("perch", Me.Pos, 1.5f));
        }
        IEnumerator Claim2() { Turn = false; for (float t = 0f; t < 4f && T != null; t += .4f) { if (Run.Tokens.Take(Me, Me.Target, false)) { Turn = true; yield break; } yield return Rest(.4f); } }
        IEnumerator Shoot_() { if (T == null || !SeesT) { yield return .4f; yield break; } yield return Tell("tell_shoot", true, true, "arrow"); int n = Rides || Run.Level.Ranged < 2 ? 1 : 2; for (int i = 0; i < n && T != null; i++) yield return Do("do_shoot", n > 1 ? 1.25f : 1f, i == 1 ? T.Chest : Ahead(RealmShots.Elf.Speed, Run.Level.Ranged > 1 ? 1f : .8f)); /* the second one goes where you came from: standing still after the first is no answer */ }
        IEnumerator Vault(Vector3 to) { if ((to - Me.Pos).sqrMagnitude < 1f || Vector3.Distance(to, Me.Pos) > 26f) yield break; var from = Me.Pos; Me.Act("vault", 1f, true); Hold(PitMood.Air, true); for (float t = 0f; t < .9f; t += Dt) { float k = Mathf.Clamp01((t - .2f) / .55f); Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (2.6f * k * (1f - k) * 4f * .5f); Me.Face(to); yield return null; } Me.Pos = to; Hold(PitMood.Air, false); Me.Rest(); }
        /// <summary>The last two do not hide: down to where the players are.</summary>
        IEnumerator ComeDown() { var to = Goal + PitNav.Flat(Me.Pos - Goal).normalized * 4.5f; int n = Run.Floor.Nav.Nearest(to, 6f); if (n < 0) { perch = false; yield break; } yield return Vault(Run.Floor.Nav.Place(n)); perch = false; Rooted = false; Me.Flying = false; }
        /// <summary>His mirror broke, or the large one next to him did.</summary>
        internal void Broken() { if (Me.Dead || Doing("shatter") || Doing("sulk")) return; glass = 0f; Free(); Me.Rethink(Sulks()); } IEnumerator Sulks() { yield return Do("shatter"); Hold(PitMood.Open, true); Loop("sulk"); yield return Still(4.2f); Hold(PitMood.Open, false); yield return Do("getup"); }
        protected override void Shoved(PitBody by) { Broken(); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (!Doing("sulk") && !Doing("shatter") && At(at, "mirror", .34f)) { glass += amount; if (glass > 14f) Broken(); } return amount; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.8f : Admired ? .3f : 1f; } /// <summary>Beside his great mirror nothing gets through to him: the mirror first, then he sulks.</summary>
        bool Admired { get { if (!perch) return false; foreach (var f in Run.Foes) if (!f.Dead && f.Brain is BigMirror && (f.Pos - Me.Pos).sqrMagnitude < 12f) return true; return false; } }
        internal override void Frame(float dt) { if (!Me.Dead && (Doing("admire") || Doing("tell_shoot"))) Beacon(Me.Rig.Point("mirror"), .4f, dt, RealmShots.Rune); }
    }

    /// <summary>SHORT FUSE lights his own beard and runs. The question: who is close when it is over? The answer: shoot the burning end early, or bat him back: then it is his friends. Variant 1 rides on the cart behind yours.</summary>
    internal sealed class ShortFuse : RealmBrain
    {
        bool lit; int by_ = -1; internal static Func<Vector3> Cart; /* host, room 05: where the cart behind stands now; null: walks */ internal static Vector3 Goal_; internal override float Shy { get { return 5f; } } bool rides; internal bool Aboard { get { return rides; } } internal float Seat_;
        internal override void Setup() { Stagger = 0f; Fireproof = true; GutsInk = RealmShots.Ember; Guts = PitBit.Spark; rides = Me.Variant == 1; if (rides) { Drives = Rooted = true; Me.Flying = true; } On("burst", "burst", Bang); On("leap", "strike", () => { if (Run.Host) Me.Rethink(Bursts()); }); }
        void Bang()
        {
            var at = Me.Middle; Run.Boom(at, 2.4f, RealmShots.Ember, "boom"); Run.Shake(at, .8f); foreach (var b in Run.Bodies) if (b.Owned && b.Standing && Vector3.Distance(b.Chest, at) < 2.5f) { Vector3 back; var way = (b.Chest - at).normalized; if (b.Guard(b.Chest - way * .35f, way * 6f, .4f, 17f, out back) != PitGuard.None) { Run.Blocked(b, b.Chest - way * .5f); continue; } b.Hurt(17f * Me.Might, at, PitPain.Fire, way * 6f + Vector3.up); }
            if (!Run.Host) return; var who = by_ >= 0 && by_ < Run.Bodies.Count ? Run.Bodies[by_] : null; if (who != null) Run.BlastFoes(at, 3f, 110f, 8f, who, PitPain.Fire); Run.Kill(Me, by_, Vector3.zero);
        }
        IEnumerator Bursts() { Hold(PitMood.Open, false); yield return Do("burst"); if (!Me.Dead) Run.Kill(Me, by_, Vector3.zero); }
        protected override IEnumerator Enter() { if (rides) yield break; if (Me.Model.Has("spawn")) yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (rides) { Loop("ride"); yield return .1f; yield break; } yield return Approach(6.5f, 6f, 1.1f); yield return Claim(true, 6.5f, 3f); if (!Turn) { Free(); yield break; } yield return Burn_(); for (float t = 0f; t < 5f && T != null && Far > 1.7f; t += Dt) { Loop("run"); Me.Walk(Goal, 1.75f); yield return null; } yield return Jump();
        }
        IEnumerator Burn_() { Me.Act("light", 1f, true); yield return Still(.75f * Mathf.Max(.8f, Run.Level.Tell)); lit = true; Hold(PitMood.Open, true); if (!Run.Quiet) Run.Sound.Play("bow_lit", Me.Middle, 1f); }
        IEnumerator Jump() { Run.Glint(Me, "fuse", true); var from = Me.Pos; var to = T == null ? from + Me.Front : T.Feet + PitNav.Flat(from - T.Feet).normalized * .8f; to.y = rides ? T == null ? from.y : T.Feet.y : from.y; Me.Act("leap", 1f, true); Hold(PitMood.Air, true); for (float t = 0f; t < .45f; t += Dt) { float k = t / .45f; Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(from, to, k) + Vector3.up * (2.2f * k * (1f - k)); yield return null; } Free(); yield return Bursts(); }
        /// <summary>Host, room 05: now he lights it and jumps over.</summary>
        internal void Board() { if (rides && !lit) Me.Rethink(Boards()); } IEnumerator Boards() { yield return Burn_(); for (float t = 0f; t < 1.5f * Mathf.Max(1f, Run.Level.Tell); t += Dt) yield return null; Drives = false; yield return Jump(); }
        internal override void Drive(float dt) { if (Rides) { base.Drive(dt); return; } if (Cart == null) return; Me.Pos = Cart() + new Vector3(Seat_, .55f, 0f); Me.FaceNow(0f); }
        /// <summary>Batted back: he rolls like a barrel, away from whoever did it, and goes off there.</summary>
        IEnumerator Rolls(Vector3 way) { Free(); Hold(PitMood.Open, false); if (rides) { rides = false; Drives = false; yield return Bursts(); yield break; } Me.Act("roll", 1f, true); for (float t = 0f; t < .85f; t += Dt) { Me.Go(way * 9f); yield return null; if (t > .15f && Run.Floor.Nav.Walkable(Me.Pos)) foreach (var f in Run.Foes) if (f != Me && !f.Dead && (f.Pos - Me.Pos).sqrMagnitude < 1.4f) t = 9f; } yield return Bursts(); }
        protected override void Shoved(PitBody by) { by_ = by.Index; Me.Rethink(Rolls(PitNav.Flat(Me.Pos - by.Feet).normalized)); } internal override void Stopped(PitBody by) { Shoved(by); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at)
        {
            if (by >= 0) by_ = by; if (Doing("burst") || Doing("roll")) return 0f; if (lit && pain == PitPain.Bash && amount > 14f && by >= 0) { Me.Rethink(Rolls(PitNav.Flat(Me.Pos - Run.Bodies[by].Feet).normalized)); return amount * .2f; } if (lit && At(at, "fuse", .4f) && Me.Hp - amount > 0f && !rides) { lit = false; Me.Rethink(Fizzles()); } return amount;
        }
        IEnumerator Fizzles() { Free(); Hold(PitMood.Open, true); yield return Do("fizzle"); Hold(PitMood.Open, false); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return lit ? WeakShape(shape) ? 1.6f : 1.2f : Doing("fizzle") ? 1.6f : 1f; }
        internal override void Fell(Vector3 push) { if (lit && Me.Rig.Action != "burst" && !Run.Quiet) Run.Boom(Me.Middle, 1.2f, RealmShots.Ember, "boom"); }
        internal override void Frame(float dt) { if (Me.Dead) return; bool burns = Doing("run") || Doing("light") || Doing("leap"); if (!burns) return; Beacon(Me.Rig.Point("fuse"), .35f, dt, RealmShots.Rune); if (!Run.Quiet && (int)(Me.Age * 20f) != (int)((Me.Age - dt) * 20f)) Fx.Burst(PitBit.Spark, Me.Rig.Point("fuse"), 2, 2f, .07f, .35f, RealmShots.Ember, 3f); }
    }

    /// <summary>CATAPULT: a cat with a spoon. Fur balls first, then herself. The question: what holds it together? The answer: a rope, and rope burns.</summary>
    internal sealed class Catapult : RealmBrain
    {
        int turn; internal static int Burned; bool post; internal override float Shy { get { return 6f; } }
        internal override void Setup() { Stagger = 0f; Me.Heft = 8f; GutsInk = new Color(1f, .72f, .5f); Guts = PitBit.Fluff; GutsCount = 26; post = Me.Variant == 1; if (post) Rooted = true; On("do_lob", RealmShots.Furball, "spoon"); On("do_fling", RealmShots.Catball, "spoon"); On("snapped", "crack", () => { if (Run.Quiet) return; Run.Sound.Play("axe_hit", Me.Rig.Point("rope"), 1f); Fx.Burst(PitBit.Spark, Me.Rig.Point("rope"), 18, 5f, .1f, .8f, RealmShots.Ember, 5f); }); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (!post) { if (Far > 12f || !SeesT) yield return Approach(10f, 4f); else yield return Circle(9.5f, Rnd(.8f, 1.4f)); } else yield return Rest(Rnd(1.4f, 2.8f)); turn++; Turn = false; for (float t = 0f; t < 4f && !Turn; t += .4f) { if (Run.Tokens.Take(Me, Me.Target, false)) Turn = true; else yield return Rest(.4f); } if (!Turn) { Free(); yield break; }
            if (turn % 3 != 0) { yield return Tell("tell_lob", true, true, "spoon"); yield return Do("do_lob", 1f, Ahead(RealmShots.Furball.Speed, .5f)); } else { yield return Tell("tell_fling", true, true, "spoon"); yield return Do("do_fling", 1f, Ahead(RealmShots.Catball.Speed, .5f)); Loop("empty"); yield return Still(1.6f); yield return Do("back"); } Free();
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Doing("snapped") || Doing("broken")) return amount; if (pain == PitPain.Fire && amount > 25f || At(at, "rope", .5f) && amount > 60f) { Burned++; Free(); Me.Rethink(Snaps(by)); return Mathf.Min(amount, Me.Hp * .4f); } return amount; }
        IEnumerator Snaps(int by) { yield return Do("snapped"); Hold(PitMood.Open, true); Loop("broken"); yield return Still(1.1f); Run.Kill(Me, by, Vector3.up * 3f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Open) ? 1.5f : WeakShape(shape) ? 1.3f : .55f; }
        internal override void Frame(float dt) { if (!Me.Dead && !Doing("broken")) Beacon(Me.Rig.Point("rope"), post ? 1.1f : .5f, dt, RealmShots.Rune); }
    }

    /// <summary>SPELLING BEE. She spells: CHICKEN, FEATHER, TINY; at anybody. The question: who stands behind you? The answer: duck, and it is one of hers. Hit her while she thinks and she gets it herself.</summary>
    internal sealed class SpellingBee : RealmBrain
    {
        int word; internal override float Shy { get { return 3f; } }
        internal override void Setup() { Stagger = .6f; Me.Flying = true; GutsInk = new Color(1f, .85f, .2f); Guts = PitBit.Star; word = (Me.Id + Me.Variant) % 3; for (int i = 0; i < 3; i++) { int k = i; } On("do_spell", "fire", () => { Shoot(RealmShots.Runes[word % 3], "wand", Me.Aim); if (!Run.Quiet) Fx.Burst(PitBit.Star, Me.Rig.Point("wand"), 6, 2f, .12f, .5f, PitSpells.Inks[word % 3], 0f); word++; }); On("backfire", "puff", () => { if (!Run.Quiet) Fx.Burst(PitBit.Puff, Me.Middle, 10, 2f, .4f, .6f, PitSpells.Inks[word % 3], 0f); }); }
        protected override IEnumerator Life()
        {
            if (T == null) { yield return .3f; yield break; } if (Rides) { yield return Rest(Rnd(1.2f, 2.2f)); if (T != null && S - Went_ > 8f) { yield return Tell("tell_spell", true, true, "wand"); yield return Do("do_spell", 1f, Ahead(8.5f, .4f)); } yield break; }
            yield return Hover(4.6f, Rnd(1.3f, 2.3f), Rnd(1.2f, 2.4f)); Turn = false; for (float t = 0f; t < 3f && !Turn; t += .4f) { if (Run.Tokens.Take(Me, Me.Target, false)) Turn = true; else yield return Hover(5.2f, 1.9f, .4f); } if (Turn && SeesT) { yield return Tell("tell_spell", true, true, "wand"); yield return Do("do_spell", 1f, Ahead(8.5f, .4f)); } Free();
        }
        internal override void Drive(float dt) { if (Rides) { var d = PitDragon.Now; if (d != null) { S = Mathf.MoveTowards(S, d.Dist + 17f + 2f * Mathf.Sin(Me.Age * .9f + Me.Id), dt * (d.Speed + 7f)); X += Mathf.Cos(Me.Age * 1.3f + Me.Id * 2f) * 3.2f * dt; Y += Mathf.Cos(Me.Age * 2.6f + Me.Id) * 2.4f * dt; X = Mathf.Lerp(X, d.Off.x + ((Me.Id % 3) - 1) * 5f, dt * .5f); Y = Mathf.Lerp(Y, d.Off.y + 3f, dt * .5f); } } base.Drive(dt); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Doing("tell_spell") && amount > 6f && Me.Hp - amount > 0f && !Rides) { Free(); int k = word % 3; Me.Rethink(Oops(k)); } return amount; } IEnumerator Oops(int kind) { yield return Do("backfire"); Run.Spells.Asked(Me.Id | kind << 16); yield return .2f; }
        internal override void Frame(float dt) { if (!Me.Dead && Doing("tell_spell")) Beacon(Me.Rig.Point("wand"), .4f, dt, PitSpells.Inks[word % 3]); }
    }

    /// <summary>TREASURE JEST: a chest one should not open. The question: is it one? The answer: the bells. When the lid flies up the jester laughs on his spring, and that is the moment. Variant 1 waits shut beside the way until somebody is loud.</summary>
    internal sealed class TreasureJest : RealmBrain
    {
        internal bool Shut; internal override bool Worth { get { return !Shut; } } internal override bool Thing { get { return Shut; } } internal override float Shy { get { return 2.8f; } }
        internal override void Setup() { Stagger = 0f; Me.Heft = 2f; GutsInk = RealmShots.Gold; Guts = PitBit.Star; Shut = Me.Variant == 1; if (Shut) Hold(PitMood.Safe, true); On("do_bite", new PitBlow { Damage = 14f, Reach = 1.9f, Arc = 55f, Push = 4f, Sound = "baggagecase_do_chomp" }); On("out", "open", () => { if (!Run.Quiet) { Run.Sound.Play("deadhead_laugh", Me.Middle, 1f); Fx.Confetti(Me.Middle + Vector3.up * .5f, 14, 4f); } }); }
        /// <summary>Host: somebody was loud.</summary>
        internal void Wake() { if (!Shut) return; Shut = false; Hold(PitMood.Safe, false); Me.Rethink(Up()); } IEnumerator Up() { yield return Do("taunt"); }
        protected override IEnumerator Enter() { if (Shut) yield break; if (Me.Model.Has("spawn")) yield return Do("spawn"); }
        protected override IEnumerator Life()
        {
            if (Shut) { Loop("closed"); if (T != null && Far < 1.1f) Wake(); yield return .2f; yield break; } if (T == null) { yield return .3f; yield break; } yield return Approach(2.4f, 1.6f, 1.15f); for (int i = 0; i < 3 && Far > 3f; i++) { var to = Goal + PitNav.Flat(Me.Pos - Goal).normalized * 1.2f; yield return Leap(Vector3.MoveTowards(Me.Pos, to, 4.2f), 1.2f, .5f, false); if (!Run.Quiet) Run.Sound.Play("bell_ring", Me.Pos, .5f); yield return Still(.22f); } yield return Claim(true, 3f, 2.5f); if (!Turn) { Free(); yield break; } yield return Approach(1.8f, 1.5f, 1.3f); if (Far < 2.6f) { yield return Strike("bite"); Free(); yield return Laughs(); } else Free(); yield return Circle(3f, Rnd(.5f, 1.1f));
        }
        IEnumerator Laughs() { yield return Do("out"); yield return Lies("laugh", 2.4f); yield return Do("in"); } protected override void Shoved(PitBody by) { if (!Shut && !Me.Is(PitMood.Open)) Me.Rethink(Laughs()); } internal override void Stopped(PitBody by) { Shoved(by); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Shut ? 0f : Me.Is(PitMood.Open) ? WeakShape(shape) ? 1.5f : 1.1f : .6f; } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Shut) { Wake(); return 0f; } return amount; }
        internal override void Frame(float dt) { if (!Me.Dead && Me.Is(PitMood.Open)) Beacon(Me.Rig.Point("jester"), .6f, dt, RealmShots.Rune); }
    }

    // ---------------------------------------------------------------- what stands around and has to be hit

    /// <summary>A thing with a job: a red mark one shoots once, then it does what it does.</summary>
    internal abstract class RealmThing : RoadThing { protected Vector3 Point_(string name) { Vector3 at; return Me.Rig.TryPoint(name, out at) ? at : Me.Middle; } internal override bool Thing { get { return true; } } protected static readonly Color Rune = RealmShots.Rune; }
    /// <summary>The red lock on the chain of the drawbridge.</summary>
    internal sealed class RedLock : RealmThing { protected override void Made() { Me.Hp = Me.Most = 24f; Linger = 1.6f; GutsInk = Rune; GutsCount = 16; } internal override bool Worth { get { return true; } } protected override IEnumerator Life() { Loop("swing"); yield return 5f; } internal override void Fell(Vector3 push) { Me.Rig.Play("snap", 1f, true); if (!Run.Quiet) Run.Sound.Play("chain_break", Me.Middle, 1f); } internal override void Frame(float dt) { if (!Me.Dead) Beacon(Point_("lock"), .9f, dt, Rune); } }
    /// <summary>The red disk at a switch of the mine: hit it and the way is free.</summary>
    internal sealed class Points : RealmThing
    {
        internal bool Flipped; internal Action<Points> Hit; internal float S; internal override bool Worth { get { return !Flipped && Me.Age > .5f; } } protected override void Made() { Me.Hp = Me.Most = 9999f; GutsInk = Rune; } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Flipped) return 0f; Flipped = true; Me.Act("flip", 1f, true); Hit?.Invoke(this); return 0f; } internal override void Frame(float dt) { if (Run.Host ? !Flipped : !Doing("flip")) Beacon(Point_("target"), 1f, dt, Rune); }
        internal static Func<float, Vector3> Track; internal override void Drive(float dt) { if (Track != null) Me.Pos = Track(S) + Off; } internal Vector3 Off;
    }
    /// <summary>The big mirror beside an archer: without it he cannot stand himself.</summary>
    internal sealed class BigMirror : RealmThing
    {
        protected override void Made() { Me.Hp = Me.Most = 20f; Linger = 1.2f; GutsInk = RealmShots.Silver; GutsCount = 24; } internal override bool Worth { get { foreach (var f in Run.Foes) if (!f.Dead && f.Brain is ElfEsteem && (f.Pos - Me.Pos).sqrMagnitude < 9f) return true; return false; } }
        internal override void Died(int by) { foreach (var f in Run.Foes.ToArray()) { var e = f.Dead ? null : f.Brain as ElfEsteem; if (e != null && (f.Pos - Me.Pos).sqrMagnitude < 12f) e.Broken(); } } internal override void Fell(Vector3 push) { Me.Rig.Play("burst", 1f, true); if (!Run.Quiet) Run.Sound.Play("glass_burst", Me.Middle, 1f); } internal override void Frame(float dt) { if (!Me.Dead && Worth) Beacon(Point_("glass"), .9f, dt, Rune); }
    }
    /// <summary>One of HOARD ROCK's stolen amplifiers with a fuse at the back: it blows, and the gold under him slides.</summary>
    internal sealed class FuseAmp : RealmThing
    {
        internal static int Live; /* every machine (word f8live): bit n for amp n */ bool On_ { get { return (Live >> Me.Variant & 1) != 0; } } protected override void Made() { Me.Hp = Me.Most = 110f; Linger = 2.2f; GutsInk = RealmShots.Ember; GutsCount = 24; } internal override bool Worth { get { return On_; } } protected override IEnumerator Life() { Loop("hum"); yield return 5f; } internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return On_ ? amount : 0f; }
        internal override void Fell(Vector3 push) { Me.Rig.Play("blow", 1f, true); Run.Boom(Me.Middle, 3f, RealmShots.Ember, "boom"); Run.Shake(Me.Pos, 1.2f); if (!Run.Quiet) { Fx.Burst(PitBit.Note, Me.Middle, 14, 6f, .4f, 1.3f, RealmShots.Gold, 2f); Fx.Sparks(Me.Middle, Vector3.up, 16, Color.white, 6f); } } internal override void Frame(float dt) { if (!Me.Dead && On_) Beacon(Point_("fuse"), 1.2f, dt, Rune); }
    }
    /// <summary>A man of straw for the first arrows.</summary>
    internal sealed class StrawMan : RealmThing { internal override bool Worth { get { return true; } } protected override void Made() { Me.Hp = Me.Most = 30f; Linger = 1.1f; Guts = PitBit.Fluff; GutsInk = new Color(1f, .85f, .4f); GutsCount = 20; } internal override void Fell(Vector3 push) { Me.Rig.Play("fall", 1f, true); if (!Run.Quiet) Run.Sound.Play("thump", Me.Middle, .8f); } internal override void Frame(float dt) { if (!Me.Dead) Beacon(Me.Middle, .8f, dt, Rune); } }
}
#endif
