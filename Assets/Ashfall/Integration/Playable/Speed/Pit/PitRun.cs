#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal sealed class PitLevel
    {
        internal string Name; internal float Damage, Tell, Lead, Health; internal int Melee, Ranged; /// <summary>What the player's guns do here compared with upstairs (0.5.1: "a little bit overpowered"; blades and fists as ever).</summary>
        internal float Guns = .88f;
        internal static readonly PitLevel[] All =
        {
            new PitLevel { Name = "EASY", Damage = .62f, Tell = 1.35f, Lead = .35f, Health = .8f, Melee = 1, Ranged = 1, Guns = 1f }, new PitLevel { Name = "MEDIUM", Damage = 1f, Tell = 1f, Lead = .7f, Health = 1f, Melee = 2, Ranged = 2 },
            new PitLevel { Name = "HARD", Damage = 1.3f, Tell = .84f, Lead = .9f, Health = 1.12f, Melee = 3, Ranged = 2 }, new PitLevel { Name = "NIGHTMARE", Damage = 1.6f, Tell = .7f, Lead = 1f, Health = 1.25f, Melee = 3, Ranged = 3 },
        };
    }

    /// <summary>What a room of friends has to tell each other (null: alone). The host's words arrive on every machine and call the same methods there.</summary>
    internal interface IPitNet
    {
        bool Host { get; } int Own { get; } /// <summary>Before a step: what came in. After it: what goes out.</summary>
        void Pump(float dt); void Flush(float dt);
        void Act(PitFoe foe, int clip, float rate, bool hold); void Spawned(PitFoe foe, bool enter); void Died(PitFoe foe, int by, Vector3 push); void Claim(PitFoe foe, float amount, Vector3 at, Vector3 push, PitPain pain, float stagger);
        void Word(PitFoe foe, int word); void ShotReturned(PitShot s); void ShotEnded(PitShot s); void Tell(string word, int a, int b, Vector3 v, string text); void Ask(string word, int a, Vector3 v, string text);
    }

    /// <summary>Everything that is alive on a floor right now, and the rules between it. Knows nothing about headsets or menus, so tests run it on its own.</summary>
    internal sealed partial class PitRun
    {
        internal struct Shape { public PitFoe Foe; public int Index; }
        internal const int WordStopped = 1, WordGripBroken = 2, WordTaken = 3, WordTink = 4;
        internal PitLevel Level = PitLevel.All[1]; internal Transform Stage; internal PitFloor Floor; internal PitFx Fx; internal PitSound Sound; internal PitScore Score; internal PitHazards Hazards; internal PitShots Shots; internal PitTokens Tokens; internal IPitNet Net; internal readonly PitWater Water = new PitWater(); internal PitScript Script; internal Collider PlayerBody; internal PitItems Items;
        internal readonly List<PitBody> Bodies = new List<PitBody>(); internal readonly List<PitFoe> Foes = new List<PitFoe>(); internal readonly Dictionary<Collider, Shape> Owners = new Dictionary<Collider, Shape>();
        internal readonly Dictionary<string, PitModel> FoeModels = new Dictionary<string, PitModel>(StringComparer.Ordinal), PropModels = new Dictionary<string, PitModel>(StringComparer.Ordinal);
        internal bool Quiet; internal string Blame; internal float Clock; int nextFoe = 1; internal Vector3 Eye; internal Quaternion Gaze = Quaternion.identity; internal float Rattle;
        internal bool Host { get { return Net == null || Net.Host; } }
        internal int Clads; /// <summary>A house rule: guns stay in the bag in this room.</summary>
        internal bool GunsRest; internal int Players { get { int n = 0; foreach (var b in Bodies) if (b.Here) n++; return Mathf.Max(1, n); } }
        // What happened, for the score, the bestiary, tests.
        internal Action<Vector3, float, bool> Shown; internal Action<PitFoe, int> Killed; internal Action<PitFoe, float, int> Damaged; internal Action<string, string> Announced; internal readonly Dictionary<string, int> Tally = new Dictionary<string, int>(StringComparer.Ordinal); internal int Falls, Hits, Dodges, Blocks, Bats;

        internal PitRun(Transform stage, bool quiet) { Stage = stage; Quiet = quiet; Hazards = new PitHazards(this); Shots = new PitShots(this); Tokens = new PitTokens { Run = this }; Items = new PitItems(this); Archery = new PitArchery(this); Spells = new PitSpells(this); }
        internal PitModel Prop(string id) { PitModel m; return PropModels.TryGetValue(id, out m) ? m : null; }
        internal void Add(PitBody body) { body.Run = this; body.Index = Bodies.Count; Bodies.Add(body); }

        // ---------------------------------------------------------------- time

        internal void Step(float dt)
        {
            Net?.Pump(dt); Clock += dt; Rattle = Mathf.MoveTowards(Rattle, 0f, dt * 1.6f); foreach (var b in Bodies) b.Step(dt); Floor.Step(dt); if (Host) Script?.Step(dt); else Script?.Follow(dt); Rescue(dt); if (Host) Unmet(dt); /* PitAnswer.cs */
            for (int i = 0; i < Foes.Count; i++) { var f = Foes[i]; if (f.Dead) continue; if (Host) f.Think(dt); else f.Follow(dt); }
            for (int i = 0; i < Foes.Count; i++) Foes[i].Step(dt); Physics.SyncTransforms(); Shots.Step(dt); Hazards.Step(dt); Grips(dt); Items.Step(dt); Archery.Step(dt); Spells.Step(dt); rings?.Step(dt); Script?.Frame(dt);
            for (int i = Foes.Count - 1; i >= 0; i--) { var f = Foes[i]; if (!f.Dead || f.DeadFor < f.DieSeconds) continue; if (!Quiet) { Fx.Burst(f.Brain.Guts, f.Middle, f.Brain.GutsCount, 3.2f + f.Model.Size, Mathf.Clamp(f.Model.Size * .16f, .08f, .4f), .9f, f.Brain.GutsInk, 5f); Fx.Burst(PitBit.Puff, f.Middle, 5, 1.4f, Mathf.Clamp(f.Model.Size * .4f, .2f, 1f), .45f, new Color(1f, .97f, .9f), 0f); } f.Remove(); Foes.RemoveAt(i); }
            Sound?.Step(dt); Score?.Step(dt); if (Quiet) Fx.Forget(); Net?.Flush(dt);
        }
        internal void Draw(float dt) { if (Quiet) return; Wads(); Water.Draw(dt); Surface?.Draw(this); if (Water.Wet(Eye)) Water.Specks(Fx, Eye, dt); Crowd?.Draw(); Fx.Step(dt, Eye, Gaze); } internal PitSurface Surface; /// <summary>Who draws the fans of floor 7 (null: each draws itself).</summary>
        internal PitCrowd Crowd; /// <summary>Flames, hooks and lines for the bow (floor 8).</summary>
        internal readonly PitArchery Archery; /// <summary>Who is a chicken right now (floor 8).</summary>
        internal readonly PitSpells Spells;

        // ---------------------------------------------------------------- foes

        /// <summary>Host: a foe walks on. Health grows with friends and difficulty.</summary>
        internal PitFoe Spawn(string kind, Vector3 at, float yaw, int variant = 0, int room = -1, float health = 1f, bool enter = true)
        {
            if (!Host) return null; var f = Make(nextFoe++, kind, at, yaw, variant, room, health * Level.Health * (1f + .55f * (Players - 1))); if (f == null) return null; Net?.Spawned(f, enter); if (enter) f.Begin(); else f.Rethink(null); return f;
        }
        internal PitFoe Make(int id, string kind, Vector3 at, float yaw, int variant, int room, float health)
        {
            PitModel model; if (!FoeModels.TryGetValue(kind, out model)) { Debug.LogWarning("PIT no foe " + kind); return null; } var f = new PitFoe(this, model, PitBrains.Make(kind), id, at, yaw, model.Hp * health, variant); if (room >= 0) f.Room = room; Foes.Add(f); if (id >= nextFoe) nextFoe = id + 1; if (!Quiet) f.Say("_spawn", .9f); return f;
        }
        internal PitFoe Find(int id) { foreach (var f in Foes) if (f.Id == id) return f; return null; }
        internal int Alive { get { int n = 0; foreach (var f in Foes) if (!f.Dead && !f.Brain.Thing) n++; return n; } }
        internal void ClearFoes() { foreach (var f in Foes) f.Remove(); Foes.Clear(); Tokens.Clear(); foreach (var b in Bodies) b.Grip = null; }

        internal void Kill(PitFoe f, int by, Vector3 push) { if (f.Dead) return; f.Fall(push); int n; Tally.TryGetValue(f.Kind, out n); Tally[f.Kind] = n + 1; Net?.Died(f, by, push); f.Brain.Died(by); if (f.Loot != null && Host) Items.Drop(f.Loot, f.Pos + Vector3.up * .3f); Killed?.Invoke(f, by); }
        internal void Dealt(PitFoe f, float amount, int by) { Damaged?.Invoke(f, amount, by); }

        float tinked; /// <summary>What the players of this machine did to the foes, by what they held.</summary>
        internal readonly Dictionary<string, float> DealtWith = new Dictionary<string, float>();
        /// <summary>An owned body's weapon met a foe. Returns the damage it did (as far as this machine can tell).</summary>
        internal float Strike(PitFoe f, int shape, float damage, Vector3 at, Vector3 way, PitBody by, float push = 0f, PitPain pain = PitPain.Bash, float stagger = 0f)
        {
            if (f.Dead || damage <= 0f) return 0f; if (by != null && by.Wear != null) damage = by.Wear.Deal(damage, pain); damage *= Beaten9(by, pain, at); /* on the beat: PitBeat.cs */ var kind = f.KindOf(shape); float amount = damage * (kind == PitHitKind.Weak ? 2f : kind == PitHitKind.Soft ? 1.5f : kind == PitHitKind.Armor ? 0f : 1f); amount *= f.Brain.Factor(shape, pain, by); int who = by == null ? -1 : by.Index; if (by != null && by.Grip != null && by.Grip.By == f && by.Owned) { by.Grip.Own += Mathf.Max(0f, amount); Struggle(by, damage); }
            if (amount <= 0f) { if (!Quiet) { Fx.Sparks(at, -way, 6, new Color(1f, .95f, .7f)); Sound.Play("armor_tink", at, .8f); } f.Brain.Taken(0f, pain, who, at); if (!Host && Clock - tinked > .25f) { tinked = Clock; Net?.Word(f, WordTink); } return 0f; }
            Hits++; bool dull = pain == PitPain.Shot && by != null && f.Clad; float seen = dull ? amount * .25f : amount, health = f.Hp; if (by != null && by.Owned) Shown?.Invoke(at + Vector3.up * .15f, seen, kind == PitHitKind.Weak && !dull); if (dull) { if (!Quiet) { Fx.Sparks(at, -way, 5, new Color(.75f, .85f, 1f)); Sound.Play("armor_tink", at, .7f); } } else if (!Quiet) { f.Rig.Hurt(.35f + amount / Mathf.Max(20f, f.Most) * 1.6f); Fx.Hit(at, kind == PitHitKind.Weak ? .7f : .38f, kind == PitHitKind.Weak ? new Color(1f, .35f, .6f) : new Color(1f, .9f, .3f)); Fx.Burst(f.Brain.Guts, at, kind == PitHitKind.Weak ? 5 : 2, 2.6f, .09f, .6f, f.Brain.GutsInk, 7f); if (f.SinceHurt > .12f) f.Say("_hurt", .8f); Sound.Play(kind == PitHitKind.Weak ? "weak_ping" : "hit", at, .8f); }
            if (Host) f.Wound(amount, at, way * push, pain, who, stagger); else { f.SinceHurt = 0f; Net.Claim(f, amount, at, way * push, pain, stagger); } if (by is PitSelf you) { string with = you.Tools.Held == null ? "fists" : you.Tools.Held.What; float sum; DealtWith.TryGetValue(with, out sum); DealtWith[with] = sum + (Host ? Mathf.Max(0f, health - Mathf.Max(0f, f.Hp)) : Mathf.Min(seen, health)); } if (by != null && by.Wear != null) by.Wear.Landed(f, at); return amount;
        }
        internal void BlastFoes(Vector3 at, float radius, float damage, float push, PitBody by, PitPain pain = PitPain.Bash)
        {
            for (int i = 0; i < Foes.Count; i++) { var f = Foes[i]; if (!f.Targetable) continue; float d = Mathf.Max(0f, f.Gap(at, at)); if (d > radius || !Floor.Clear(at + Vector3.up * .15f, f.Middle)) continue; Vector3 on; int shape = f.ShapeOnWay(at, f.Middle, .3f, out on); if (f.KindOf(shape) == PitHitKind.Armor && !f.Is(PitMood.Safe)) shape = -1; var way = (f.Middle - at).normalized; Strike(f, shape, damage * Mathf.Lerp(1f, .5f, d / radius), on, way + Vector3.up * .3f, by, push, pain, .6f); }
        }
        internal PitFoe NearestFoe(Vector3 at, float reach, Vector3 way, float degrees, ICollection<object> but = null)
        {
            PitFoe best = null; float least = reach; foreach (var f in Foes) { if (!f.Targetable || but != null && but.Contains(f)) continue; var d = f.Middle - at; float far = d.magnitude; if (degrees < 180f && Vector3.Angle(way, d) - Mathf.Atan2(Mathf.Max(f.Radius, f.Tall * .4f), Mathf.Max(.1f, far)) * Mathf.Rad2Deg > degrees) continue; /* a big one is met wherever you point at him, not only at his navel */ if (far < least && Floor.Clear(at, f.Middle)) { least = far; best = f; } } return best;
        }
        internal PitFoe FoeOnWay(Vector3 a, Vector3 b, float radius, ICollection<object> but) { PitFoe best = null; float least = radius + .06f; foreach (var f in Foes) { if (!f.Targetable || but != null && but.Contains(f)) continue; float gap = f.Gap(a, b); if (gap < least) { least = gap; best = f; } } return best; }

        /// <summary>Foes keep off each other: a push away from neighbors that stand too close.</summary>
        internal Vector3 Apart(PitFoe f) { var sum = Vector3.zero; foreach (var o in Foes) { if (o == f || o.Dead || o.Flying != f.Flying) continue; var d = f.Pos - o.Pos; if (!f.Flying) d.y = 0f; float near = (f.Radius + o.Radius) * .95f, far = d.magnitude; if (far >= near) continue; if (far < .01f) d = new Vector3(Mathf.Sin(f.Id), 0, Mathf.Cos(f.Id)) * .1f; sum += d.normalized * ((near - far) / near) * 4f * Mathf.Clamp(o.Heft / Mathf.Max(.1f, f.Heft), .2f, 2f); } return Vector3.ClampMagnitude(sum, 4f); }
        /// <summary>Whom a foe goes for: near, in sight, not already busy with others.</summary>
        internal int Choose(PitFoe f) { int best = -1; float least = float.PositiveInfinity; foreach (var b in Bodies) { if (!b.Standing) continue; float d = Vector3.Distance(b.Feet, f.Pos); if (b.Index == f.Target) d *= .8f; if (!Floor.Clear(f.Middle, b.Chest)) d += 5f; foreach (var o in Foes) if (o != f && !o.Dead && o.Target == b.Index) d += .7f; if (d < least) { least = d; best = b.Index; } } return best; }

        // ---------------------------------------------------------------- players

        /// <summary>Down for 25 seconds and nobody came: the crew drags you back to whoever still stands. (Alone, the room starts again instead.)</summary>
        void Rescue(float dt)
        {
            foreach (var b in Bodies)
            {
                if (!b.Owned || !b.Here || !b.Down) continue; PitBody near = null; float least = float.PositiveInfinity; foreach (var o in Bodies) { if (o == b || !o.Standing) continue; float d = (o.Feet - b.Feet).sqrMagnitude; if (d < least) { least = d; near = o; } } if (near == null) continue;
                if (b is PitPuppet && least < 1.4f) { b.HelpFor += dt; if (b.HelpFor > 2.5f) { b.HelpFor = 0f; b.Rise(50f); Helped++; } continue; }
                if (b.DownFor > 25f) { Vector3 at; if (Water.Wet(near.Chest)) at = near.Feet; else if (!Floor.Nav.Spot(near.Feet, .5f, 1.6f, b.Index + 3, out at)) at = near.Feet; b.Place(at, Mathf.Atan2(near.Look.x, near.Look.z) * Mathf.Rad2Deg); b.Rise(34f); Dragged++; if (!Quiet) Sound.Play("revive", at, 1f); }
            }
        }
        internal int Helped, Dragged;
        internal void Dodged(PitBody b) { Dodges++; }
        internal void Blocked(PitBody b, Vector3 at) { Blocks++; if (!Quiet) { Fx.Sparks(at, b.Look, 8, new Color(1f, .95f, .6f)); Sound.Play("shot_blocked", at, 1f); } }
        internal void Batted(PitBody b, PitShot s) { Bats++; }
        internal bool Near(Vector3 at) { return (at - Eye).sqrMagnitude < 100f; }
        internal Vector3 OnFloor(Vector3 at) { RaycastHit hit; if (Physics.Raycast(at + Vector3.up * .4f, Vector3.down, out hit, 12f, Floor.Mask, QueryTriggerInteraction.Ignore)) return hit.point; return at; }
        /// <summary>Ice and grease: what you walk on carries you on.</summary>
        internal void Slide(PitBody b, float dt, float grip) { b.SlideFor = .15f; b.SlideGrip = grip; }
        internal void Shake(Vector3 at, float size) { float d = Vector3.Distance(at, Eye); Rattle = Mathf.Max(Rattle, size * Mathf.Clamp01(1f - d / 14f)); }
        internal void Boom(Vector3 at, float radius, Color ink, string sound) { if (Quiet) return; Fx.Pop(PitBit.Star, at, radius * .5f, radius * 2.1f, .2f, ink); Fx.Pop(PitBit.Star, at, radius * .3f, radius * 1.3f, .16f, Color.white); Fx.Burst(PitBit.Puff, at, 8, radius * 2.6f, Mathf.Min(.75f, radius * .34f), .42f, new Color(.98f, .95f, .88f, .85f), -.3f, default(Vector3), 1f, 1.3f); Fx.Sparks(at, Vector3.up, 14, ink, radius * 5f); Fx.Flat(PitBit.Ring, OnFloor(at), radius * .4f, radius * 2.6f, .3f, ink); Shake(at, .5f + radius * .2f); Sound.Play(sound ?? "boom", at, 1f); }
        internal void Glint(PitFoe f, string point, bool stoppable) { if (Quiet) return; Vector3 at; if (point == null || !f.Rig.TryPoint(point, out at)) if (!f.Rig.TryPoint("glint", out at)) at = f.Pos + Vector3.up * f.Tall * .95f; Fx.Glint(at, stoppable, Mathf.Clamp(f.Model.Size * .35f, .3f, 1.1f)); Sound.Play(stoppable ? "glint" : "glint_red", at, .6f); }

        /// <summary>Every machine: a foe takes hold of an owned body.</summary>
        internal void Grab(PitBody b, PitGrip grip) { if (!b.Owned || !b.Standing || b.Grip != null || b.SafeFor > .8f) return; b.Grip = grip; if (!Quiet) Sound.Play("grab", b.Chest, 1f); Grabbed?.Invoke(b, grip); } internal Action<PitBody, PitGrip> Grabbed;
        /// <summary>What players built (PitPanels): a foe's shot hit something solid; does it stand in this foe's way; a test player builds.</summary>
        internal Action<Collider, float> WallHit; internal Func<PitFoe, Vector3, bool> Walled; internal Func<Vector3, Vector3, bool> Build;
        internal void Struggle(PitBody b, float force) { var g = b.Grip; if (g == null) return; g.Strength -= force; if (!Quiet) Fx.Hit(b.Chest + b.Look * .3f, .3f, Color.white); if (g.Strength <= 0f) LetGo(b, true); }
        internal void LetGo(PitBody b, bool broken) { var g = b.Grip; if (g == null) return; b.Grip = null; b.SafeFor = Mathf.Max(b.SafeFor, 1f); if (g.By != null && !g.By.Dead) { if (Host) { if (broken) g.By.Brain.Heard(WordGripBroken, b); } else if (broken) Net?.Word(g.By, WordGripBroken); } if (!Quiet) Sound.Play("grab_off", b.Chest, .9f); }
        /// <summary>0.5.5: whoever has a friend of yours lets go when you hit him: what others take of his health loosens the grip, about three good blows for the big bear. (Before, only the held one's own blows did.)</summary>
        bool Freed(PitBody b, PitGrip g)
        {
            float lost = g.Seen < 0f ? 0f : g.Seen - g.By.Hp; g.Seen = g.By.Hp; if (lost <= 0f) return false; float own = Mathf.Min(lost, g.Own); g.Own -= own; lost -= own; if (lost < .5f) return false;
            Struggle(b, lost * 1.5f); if (b.Grip != null) return false; Freeings++; return true;
        }
        internal int Freeings; /// <summary>For the tests.</summary>
        void Grips(float dt)
        {
            foreach (var b in Bodies) { var g = b.Grip; if (!b.Owned || g == null) continue; g.Age += dt; if (!b.Standing || g.By == null || g.By.Dead || g.By.Is(PitMood.Stunned) || g.Age > g.Most) { LetGo(b, false); continue; } if (Freed(b, g)) continue; if (g.Damage > 0f && (g.Tick += dt) >= g.Every) { g.Tick = 0f; Blame = g.By.Kind; float safe = b.SafeFor; b.SafeFor = 0f; b.Hurt(g.Damage, g.At, g.Pain, Vector3.zero); b.SafeFor = safe; Blame = null; } }
        }
        internal void Say(string line) { Announced?.Invoke("say", line); }

        internal void Dispose() { ClearFoes(); Archery.Clear(); Spells.Clear(); Shots.Dispose(); Hazards.Clear(); Items.Dispose(); Crowd?.Dispose(); Crowd = null; Fx?.Dispose(); Sound?.Dispose(); Score?.Dispose(); Floor?.Dispose(); foreach (var m in FoeModels.Values) m.Dispose(); foreach (var m in PropModels.Values) m.Dispose(); FoeModels.Clear(); PropModels.Clear(); }
    }
}
#endif
