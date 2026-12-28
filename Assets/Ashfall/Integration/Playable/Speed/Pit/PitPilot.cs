#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    /// <summary>
    /// A stand-in player for tests: walks, aims, misses, dodges late or not at all, picks things up and forgets to duck, by one number (skill 0 to 1).
    /// It knows only what a player can see. Hundreds of its runs tune the fights.
    /// </summary>
    internal sealed partial class PitPilot
    {
        internal sealed class Arm { public string Id; public float Damage, Every, Reach, Push = 2f, Splash, Hit = 1f; public bool Melee, Sweep; public PitPain Pain = PitPain.Shot; public PitGuard Guard; public int Mag, Pocket; public float Reload = 2f; public int Bounce; }
        static readonly Arm[] arms =
        {
            new Arm { Id = "fists", Damage = 23, Every = .42f, Reach = 1.05f, Melee = true, Pain = PitPain.Bash, Push = 4.5f }, new Arm { Id = "brolly", Damage = 37, Every = .7f, Reach = 1.45f, Melee = true, Pain = PitPain.Bash, Push = 6f, Guard = PitGuard.Block },
            new Arm { Id = "axe", Damage = 115, Every = 1.05f, Reach = 1.6f, Melee = true, Sweep = true, Pain = PitPain.Bash, Push = 8f }, new Arm { Id = "pan", Damage = 46, Every = .72f, Reach = 1.25f, Melee = true, Pain = PitPain.Bash, Push = 7f, Guard = PitGuard.Bat },
            new Arm { Id = "cleaver", Damage = 62, Every = 1.25f, Reach = 9f, Pain = PitPain.Cut, Hit = .8f }, new Arm { Id = "tuningfork", Damage = 75, Every = 1.3f, Reach = 8f, Pain = PitPain.Shock, Hit = .8f }, new Arm { Id = "hotsauce", Damage = 9, Every = .1f, Reach = 5.2f, Pain = PitPain.Fire, Mag = 42, Pocket = 9999, Reload = 3f, Hit = .8f },
            new Arm { Id = "records", Damage = 55, Every = .6f, Reach = 15f, Pain = PitPain.Cut, Bounce = 2, Hit = .8f }, new Arm { Id = "theremin", Damage = 11, Every = .1f, Reach = 8f, Pain = PitPain.Shock, Mag = 50, Pocket = 9999, Reload = 2.6f, Bounce = 2 },
            new Arm { Id = "micdrop", Damage = 72, Every = .85f, Reach = 1.75f, Melee = true, Sweep = true, Pain = PitPain.Bash, Push = 7f }, new Arm { Id = "shirtgun", Damage = 60, Every = 1.3f, Reach = 22f, Splash = 2.4f, Mag = 6, Pocket = 9999, Reload = 5f }, new Arm { Id = "raygun_echo", Damage = 45, Every = .34f, Reach = 26f, Mag = 24, Pocket = 24, Reload = 1.5f, Bounce = 2 }, new Arm { Id = "drink", Damage = 52, Every = .75f, Reach = 12f, Pain = PitPain.Bash, Hit = .8f },
            new Arm { Id = "shovel", Damage = 68, Every = .8f, Reach = 1.45f, Melee = true, Sweep = true, Pain = PitPain.Bash, Push = 11f, Guard = PitGuard.Bat }, new Arm { Id = "chainguitar", Damage = 20, Every = .1f, Reach = 1.6f, Melee = true, Sweep = true, Pain = PitPain.Cut, Push = 1.6f }, new Arm { Id = "jackhammer", Damage = 74, Every = .5f, Reach = 1.35f, Melee = true, Pain = PitPain.Bash, Push = .6f }, // floors 7, 9
            new Arm { Id = "bow", Damage = 88, Every = 1.45f, Reach = 30f, Pain = PitPain.Cut, Hit = 1.05f }, // floor 8
            new Arm { Id = "gun:px4", Damage = 30, Every = .34f, Reach = 26f, Mag = 15, Pocket = 60 }, new Arm { Id = "gun:m1014", Damage = 72, Every = .75f, Reach = 9f, Mag = 7, Pocket = 28, Reload = 3.2f, Push = 5f }, new Arm { Id = "gun:katana", Damage = 52, Every = .62f, Reach = 1.6f, Melee = true, Sweep = true, Pain = PitPain.Cut, Guard = PitGuard.Bat }, new Arm { Id = "gun:excalibur", Damage = 52, Every = .62f, Reach = 1.6f, Melee = true, Sweep = true, Pain = PitPain.Cut, Guard = PitGuard.Bat },
            // Damage per hit as measured in the real game (tour), Hit: what a person lands of a burst.
            new Arm { Id = "gun:pump12", Damage = 80, Every = .95f, Reach = 12f, Mag = 6, Pocket = 24, Reload = 3f, Push = 6f }, new Arm { Id = "gun:mp5", Damage = 22, Every = .1f, Reach = 22f, Mag = 30, Pocket = 120, Reload = 2.2f, Hit = .6f }, new Arm { Id = "gun:uzis", Damage = 14, Every = .07f, Reach = 18f, Mag = 40, Pocket = 160, Reload = 3f, Hit = .55f },
            new Arm { Id = "gun:p90", Damage = 20, Every = .08f, Reach = 24f, Mag = 50, Pocket = 150, Reload = 2.6f, Hit = .55f }, new Arm { Id = "gun:vec", Damage = 17, Every = .065f, Reach = 20f, Mag = 25, Pocket = 125, Reload = 2.2f, Hit = .55f },
            new Arm { Id = "gun:1911", Damage = 44, Every = .34f, Reach = 26f, Mag = 8, Pocket = 48, Reload = 2f }, new Arm { Id = "gun:tec9", Damage = 25, Every = .11f, Reach = 18f, Mag = 12, Pocket = 96, Reload = 2f, Hit = .6f }, new Arm { Id = "gun:magnum", Damage = 63, Every = .5f, Reach = 28f, Mag = 6, Pocket = 36, Reload = 3f, Push = 4f }, new Arm { Id = "gun:hand50", Damage = 58, Every = .5f, Reach = 28f, Mag = 7, Pocket = 35, Reload = 2.2f, Push = 4f }, new Arm { Id = "gun:lever", Damage = 48, Every = .55f, Reach = 30f, Mag = 7, Pocket = 42, Reload = 3f },
            new Arm { Id = "gun:mp9", Damage = 21, Every = .1f, Reach = 20f, Mag = 30, Pocket = 120, Reload = 2.2f, Hit = .58f }, new Arm { Id = "gun:ump", Damage = 19, Every = .1f, Reach = 22f, Mag = 25, Pocket = 120, Reload = 2.2f, Hit = .62f }, new Arm { Id = "gun:drum45", Damage = 26, Every = .12f, Reach = 20f, Mag = 50, Pocket = 120, Reload = 3f, Hit = .58f }, new Arm { Id = "gun:m60", Damage = 27, Every = .14f, Reach = 28f, Mag = 100, Pocket = 200, Reload = 5f, Hit = .6f },
            new Arm { Id = "gun:fal", Damage = 33, Every = .22f, Reach = 32f, Mag = 15, Pocket = 75, Reload = 2.4f }, new Arm { Id = "gun:dt11", Damage = 82, Every = .4f, Reach = 9f, Mag = 2, Pocket = 24, Reload = 2.6f, Push = 6f }, new Arm { Id = "gun:drum12", Damage = 52, Every = .35f, Reach = 9f, Mag = 12, Pocket = 36, Reload = 3f, Push = 5f }, new Arm { Id = "gun:matadors", Damage = 22, Every = .32f, Reach = 8f, Mag = 10, Pocket = 40, Reload = 2.6f, Push = 4f },
            new Arm { Id = "gun:*", Damage = 26, Every = .14f, Reach = 30f, Mag = 30, Pocket = 120, Reload = 2.2f },
        };
        static Arm Find(string id) { foreach (var a in arms) if (a.Id == id) return a; return id.StartsWith("gun:", StringComparison.Ordinal) ? arms[arms.Length - 1] : null; }
        sealed class Kit { public string What; public Arm Arm; public int Loaded, Left; }
        readonly PitPuppet me; internal readonly float Skill; readonly System.Random dice; readonly List<Kit> bag = new List<Kit>(); List<Kit> saved = new List<Kit>(); Kit now; float next, reload, react, dodge, jump, duck, guardFor, side = 1f, sideFor, struggle, stuck, air; Vector3 dodgeWay, before; PitFoe watch; string watchClip; PitFoe target;
        readonly HashSet<int> skip = new HashSet<int>(); float fetching; internal string Doing = ""; internal float Fired, Landed, Idle; internal bool Pacifist; /// <summary>The style of the playtest of Dec 24 for the laboratory: keeps that many meters away and shoots (0: as ever), walks that much faster, and flies this high round a giant in the sky (0: stays on the roof).</summary>
        internal static float Kite, Brisk = 1f, Fly;
        internal PitPilot(PitPuppet body, float skill, int seed) { me = body; Skill = skill; dice = new System.Random(seed); body.Pilot = this; bag.Add(new Kit { What = "fists", Arm = Find("fists") }); now = bag[0]; }
        PitRun Run { get { return me.Run; } } float R(float a, float b) { return a + (b - a) * (float)dice.NextDouble(); }
        internal bool Take(string what)
        {
            if (what == "ammo") { bool any = false; foreach (var k in bag) if (k.Arm.Mag > 0 && k.Left < k.Arm.Pocket * PitTools.More * (me.Wear == null ? 2f : 1f + me.Wear.Boxes)) { k.Left += (int)(k.Arm.Pocket / 2 * PitTools.More * (me.Wear == null ? 1f : me.Wear.Boxes)); any = true; } return any; } var arm = Find(what); if (arm == null) return true; var have = bag.Find(k => k.What == what); if (have != null) { have.Left = Mathf.Min(arm.Pocket * 2, have.Left + arm.Pocket); return true; }
            bool shoots = PitTools.Shoots(what); var same = bag.FindAll(k => k.What != "fists" && PitTools.Shoots(k.What) == shoots); if (same.Count >= PitTools.Room) bag.Remove(same.Contains(now) ? now : same[0]); if (!bag.Contains(now)) now = bag[0]; bag.Add(new Kit { What = what, Arm = arm, Loaded = arm.Mag, Left = (int)(arm.Pocket * PitTools.More) }); return true;
        }
        internal void Save() { saved = new List<Kit>(); foreach (var k in bag) saved.Add(new Kit { What = k.What, Arm = k.Arm, Loaded = k.Loaded, Left = k.Left }); }
        internal void Restore() { if (saved.Count == 0) return; bag.Clear(); foreach (var k in saved) bag.Add(new Kit { What = k.What, Arm = k.Arm, Loaded = k.Arm.Mag, Left = Mathf.Max(k.Left, k.Arm.Pocket / 2) }); now = bag[0]; }
        /// <summary>Only this one thing from now on (a party that starts over).</summary>
        internal void Only(string what) { bag.RemoveRange(1, bag.Count - 1); now = bag[0]; reload = 0f; skip.Clear(); if (!string.IsNullOrEmpty(what)) Take(what); Save(); }
        internal string Lose() { var k = now != bag[0] ? now : bag.Count > 1 ? bag[bag.Count - 1] : null; if (k == null) return null; bag.Remove(k); now = bag[0]; reload = 0f; return k.What; }
        internal string Bag { get { var s = ""; foreach (var k in bag) s += (k == now ? "*" : "") + k.What + (k.Arm.Mag > 0 ? "(" + k.Loaded + "/" + k.Left + ")" : "") + " "; return s; } }
        internal string Held { get { return now == bag[0] ? "" : now.What; } } internal bool Holds(string what) { return bag.Exists(k => k.What == what); }

        internal PitGuard Guard(Vector3 at, Vector3 way, float size, out Vector3 back)
        {
            back = -way; if (guardFor <= 0f || now.Arm.Guard == PitGuard.None || Vector3.Angle(me.Look, -way) > 70f) return PitGuard.None; back = PitTool.Homeward(Run, at, way, 1.5f); return now.Arm.Guard;
        }

        internal void Step(float dt)
        {
            if (!me.Here) return; if (me.Down) { Doing = "down"; if (Wet()) Swim(Vector3.down * .4f, dt); return; } if (HookStep(dt)) return; /* floor 9 */ wet = Wet(); next -= dt; dodge -= dt; jump -= dt; duck -= dt; guardFor -= dt; sideFor -= dt; me.Push *= Mathf.Exp(-5f * dt); if (reload > 0f && (reload -= dt) <= 0f) { int n = Mathf.Min(now.Arm.Mag - now.Loaded, now.Left); now.Loaded += n; now.Left -= n; }
            target = Needs() ? null : Choose(); var want = Vector3.zero; if (me.Grip != null) { Doing = "held"; struggle += dt; if (struggle > .38f / (.6f + Skill * .6f)) { struggle = 0f; Run.Struggle(me, 24f); } var g = me.Grip; if (g != null && g.Pull > 0f) { var to = PitNav.Flat(g.At - me.Feet); if (to.magnitude > g.Near) want = to.normalized * Mathf.Min(g.Pull, 6f); } Move(want, dt, true); return; }
            Watch(dt); if (FlyStep(dt)) return; if (target != null) want = Fight(dt); else want = Wander(dt);
            // A friend on the floor comes first unless something stands right beside you; what a room demands comes before both.
            wet = Wet(); var must = Run.Script == null ? null : Run.Script.PilotMust(me); if (must == null) { PitBody low = null; float near = 14f; foreach (var b in Run.Bodies) { if (b == me || !b.Here || !b.Down) continue; float d = Vector3.Distance(b.Feet, me.Feet); if (d < near) { near = d; low = b; } } if (low != null && (target == null || Vector3.Distance(target.Middle, me.Chest) - target.Radius > (near < 1.1f ? 1.6f : 2.6f) || Skill < .3f && near < 3f)) { Doing = "helps"; if (near < 1f) want = Vector3.zero; else { float left; want = Way(low.Feet, out left) * 4.4f; } } }
            else { float left; Doing = "has to"; var way = Way(must.Value, out left); want = left < .3f ? Vector3.zero : way * 4.4f; }
            Vector3 hot; float wide; if (Run.Hazards.Hot(me.Feet, out hot, out wide) && dice.NextDouble() < Skill * 6f * dt + .02f) { var away = PitNav.Flat(me.Feet - hot); if (away.sqrMagnitude < .01f) away = Side(); Dodge(away.normalized, .4f); }
            float ring = Run.Hazards.RingIn(me); foreach (var f in Run.Foes) { if (f.Dead) continue; bool low; float due = f.Brain.Due(me, out low); if (due > .3f) continue; if (low) ring = Mathf.Min(ring, due); else if (due < .16f && duck < -.4f) duck = dice.NextDouble() < .45f + .5f * Skill ? .6f : -.05f; } if (ring < .12f && jump < -.3f) { jump = dice.NextDouble() < .45f + .5f * Skill ? .5f : -.05f; } if (dodge > 0f) want = dodgeWay * 5.2f; Move(want * me.Pace * Brisk, dt, false); var eye = Run.Script == null ? null : Run.Script.PilotLook(me); if (eye != null) Look(eye.Value, 1f - Mathf.Exp(-10f * dt));
        }
        PitFoe Choose()
        {
            PitFoe best = null; float least = 99f; foreach (var f in Run.Foes) { if (f.Dead || f.Is(PitMood.Hidden) || f.Brain.Thing && !f.Brain.Worth) continue; float d = Vector3.Distance(f.Middle, me.Chest); if (!Run.Floor.Clear(me.Chest, f.Middle)) d += 8f; if (!f.Brain.Worth) d += 6f; if (f.Target == me.Index && f.Rig.Busy) d -= 1.5f; if (f == target) d -= 1.2f; if (d < least) { least = d; best = f; } } return best;
        }
        /// <summary>Sees a warning, needs a moment, then does the right thing or not.</summary>
        void Watch(float dt)
        {
            PitFoe danger = null; float near = wet ? 11f : 6.5f; foreach (var f in Run.Foes) { if (f.Dead || f.Target != me.Index || !f.Rig.Busy || f.Rig.Action == null || !f.Rig.Action.StartsWith("tell_", StringComparison.Ordinal) && !f.Is(PitMood.Hot)) continue; float d = Vector3.Distance(f.Pos, me.Feet) - f.Radius; if (d < near) { near = d; danger = f; } }
            if (danger == null) { watch = null; } else if (watch != danger || watchClip != danger.Rig.Action) { watch = danger; watchClip = danger.Rig.Action; react = R(.2f, .34f) + (1f - Skill) * R(.05f, .35f) + (me.Sees(danger.Middle) ? 0f : .25f); if (dice.NextDouble() > .4f + .55f * Skill) react = 99f; }
            if (watch != null && react > 0f && react < 50f && (react -= dt) <= 0f) Answer(watch);
            // Shots on their way.
            foreach (var s in Run.Shots.Live)
            {
                if (s.Friendly || s.Stuck || s.Gone) continue; var to = me.Chest - s.At; float time = to.magnitude / Mathf.Max(1f, s.V.magnitude); if (time > .55f || time < .08f) continue; Vector3 on; if (me.Miss(s.At, s.At + s.V * (time + .15f) + Vector3.down * (.5f * s.Kind.Fall * time * time), out on) > .55f + s.Kind.Radius) continue; if (dodge > 0f || guardFor > 0f || dice.NextDouble() > (.6f + 3.4f * Skill) * dt * 2f) continue;
                if (now.Arm.Guard != PitGuard.None && s.Kind.Stoppable) { Look(s.At, 1f); guardFor = .35f; } else Dodge(Vector3.Cross(Vector3.up, s.V).normalized * (dice.Next(2) * 2 - 1), .3f);
            }
        }
        void Answer(PitFoe f)
        {
            string clip = f.Rig.Action ?? "", name = clip.StartsWith("tell_", StringComparison.Ordinal) ? "do_" + clip.Substring(5) : clip; var blow = f.Brain.BlowOf(name) ?? f.Brain.Contact; var away = PitNav.Flat(me.Feet - f.Pos); if (away.sqrMagnitude < .01f) away = Side(); away.Normalize();
            if (blow != null && blow.Stoppable && now.Arm.Guard != PitGuard.None) { Look(f.Middle, 1f); guardFor = .9f; return; } if (blow != null && blow.High > 0f && blow.High < .75f) { jump = .55f; return; } if (blow != null && blow.Low > 1f) { duck = .8f; return; }
            if (f.Is(PitMood.Hot) || f.Model.Speed > 5f || dice.NextDouble() < .5) Dodge(Vector3.Cross(Vector3.up, away) * (dice.Next(2) * 2 - 1), .45f); else Dodge(away, .45f);
        }
        Vector3 Side() { float a = R(0f, 6.28f); return new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a)); }
        void Dodge(Vector3 way, float seconds) { if (!wet) if (!Run.Floor.Nav.Walkable(me.Feet + way * .8f)) { way = Vector3.Cross(Vector3.up, way); if (!Run.Floor.Nav.Walkable(me.Feet + way * .8f)) way = -way; } dodgeWay = way; dodge = seconds; }
        void Look(Vector3 at, float share) { var d = at - me.Head; if (d.sqrMagnitude > .01f) me.Look = Vector3.Slerp(me.Look, d.normalized, share); }

        Vector3 Fight(float dt)
        {
            var f = target; var near = f.Pos; near.y = Mathf.Clamp(me.Chest.y, f.Pos.y, Mathf.Max(f.Pos.y, f.Pos.y + f.Tall)); float far = Vector3.Distance(near, me.Chest) - f.Radius; bool clear = Run.Floor.Clear(me.Chest, f.Middle); Look(f.Middle, 1f - Mathf.Exp(-9f * dt)); Pick(f, far, clear); var arm = now.Arm; bool worth = f.Brain.Worth; Doing = now.What + " > " + f.Kind;
            float stand = !worth ? Mathf.Max(f.Brain.Shy, arm.Melee ? 0f : 4f) : arm.Melee ? arm.Reach * .7f : Mathf.Min(arm.Reach * .55f, 7f); if (Kite > 0f && !arm.Melee) stand = Mathf.Max(stand, Mathf.Min(Kite, arm.Reach * .95f)); if (sideFor <= 0f) { sideFor = R(.7f, 1.8f); side = dice.Next(2) * 2 - 1; } var to = PitNav.Flat(f.Pos - me.Feet); var flat = to.normalized; Vector3 want;
            float gap = wet ? far : to.magnitude - f.Radius; float left; if (!clear || gap > stand + .4f) want = wet ? Way(f.Middle, out left) * 3.1f : Way(f.Flying ? Run.OnFloor(f.Pos) : f.Pos, out left) * 3.8f; else if (gap < stand - .5f) want = -flat * (Kite > 0f ? 3.8f : 2.6f) + Vector3.Cross(Vector3.up, flat) * side; else want = Vector3.Cross(Vector3.up, flat) * side * 1.5f; if (me.Health < 35f && worth && !arm.Melee) want -= flat * 1.2f;
            if (!Pacifist && worth && clear && next <= 0f && reload <= 0f && guardFor <= 0f && me.Sees(f.Middle, 40f) && far <= arm.Reach + (arm.Melee ? .15f : 0f)) Attack(f, far); return want;
        }
        void Pick(PitFoe f, float far, bool clear)
        {
            Kit best = bag[0]; float most = -1f; foreach (var k in bag) { var a = k.Arm; float v = a.Damage / a.Every * (a.Sweep ? 1.3f : 1f); if (a.Mag > 0 && k.Loaded + k.Left <= 0) continue; if (a.Melee && f.Flying && f.Pos.y - me.Feet.y > 2f) v *= .1f; if (a.Melee && far > a.Reach + 2.5f) v *= .55f; if (!a.Melee && far > a.Reach) v *= .4f; if (k.What == "fists") v *= .8f; if (Kite > 0f && a.Melee && far > 1.5f) v *= .3f; if (k == now) v *= 1.25f; if (v > most) { most = v; best = k; } } if (best != now) { now = best; next = Mathf.Max(next, .45f); reload = 0f; }
        }
        void Attack(PitFoe f, float far)
        {
            var arm = now.Arm; next = arm.Every * R(.9f, 1.35f - .25f * Skill); if (arm.Mag > 0) { if (now.Loaded <= 0) { reload = arm.Reload * (1.3f - .3f * Skill); return; } now.Loaded--; if (now.Loaded == 0) reload = arm.Reload * (1.3f - .3f * Skill); }
            float hit = arm.Melee ? .72f + .22f * Skill : Mathf.Clamp01((.42f + .42f * Skill) * arm.Hit * Mathf.Clamp(1.25f - far / Mathf.Max(10f, arm.Reach) * .6f, .4f, 1f) * Mathf.Clamp(.72f + f.Model.Size * .22f, .55f, 1.25f) * (f.Vel.magnitude > 4f ? .72f : 1f)); Fired++; if (dice.NextDouble() > hit) return; Landed++;
            if (arm.Splash > 0f) { Run.BlastFoes(f.Middle, arm.Splash, arm.Damage + 35f, 6f, me); return; }
            int shape = -1; Vector3 at = f.Middle; if (dice.NextDouble() < .12f + .45f * Skill) for (int i = 0; i < f.Model.Hits.Length; i++) { var h = f.Model.Hits[i]; if ((h.Kind == PitHitKind.Weak || h.Kind == PitHitKind.Soft) && (!h.WhenOpen || f.Is(PitMood.Open))) shape = i; } if (shape < 0) shape = f.ShapeOnWay(me.Chest, f.Middle, .1f, out at);
            me.Bare = arm.Id == "fists"; Run.Strike(f, shape, arm.Damage * (arm.Id.StartsWith("gun:", StringComparison.Ordinal) && arm.Mag > 0 ? Run.Level.Guns : 1f) * R(.85f, 1.15f), at, (at - me.Chest).normalized, me, arm.Push, arm.Pain, arm.Melee ? .4f : 0f); int more = arm.Sweep ? 2 : arm.Bounce; if (more > 0) foreach (var o in Run.Foes.ToArray()) { if (more <= 0) break; if (o == f || o.Dead || o.Is(PitMood.Hidden) || Vector3.Distance(o.Middle, f.Middle) > (arm.Sweep ? 1.3f : 4f)) continue; more--; Run.Strike(o, -1, arm.Damage * .8f, o.Middle, (o.Middle - me.Chest).normalized, me, arm.Push, arm.Pain); } me.Bare = false;
        }
        internal string Where = "";
        Vector3 Wander(float dt)
        {
            Doing = "walks"; Vector3? goal = null; float least = 99f; PitItem fetch = null; foreach (var i in Run.Items.All) { if (i.Gone || skip.Contains(i.Id) || i.Had.Contains(me.Index) || i.What == "soda" && me.Health > 85f || i.What == "tape" && me.Armor > 40f || i.What == "ammo" && !bag.Exists(k => k.Arm.Mag > 0 && k.Arm.Pocket < 999 && k.Left < k.Arm.Pocket * 2)) continue; float d = Vector3.Distance(i.At, me.Feet) * (wet && i.At.y > Run.Water.Top + 1f ? 9f : 1f) * (Run.Script != null && Run.Script.First(i) ? .05f : 1f); if (d < least) { least = d; goal = i.At; fetch = i; } }
            // Out of reach, or it has no use for it: after a while it leaves it alone, as anybody would.
            if (fetch == null) fetching = 0f; else if ((fetching += dt) > (wet ? 15f : 7f)) { fetching = 0f; skip.Add(fetch.Id); }
            if (goal == null && Run.Script != null) { goal = Run.Script.PilotGoal(me); if (goal == null && Run.Script.Bound >= 0) { Vector3 at; float yaw; var room = Run.Floor.Rooms[Run.Script.Bound]; goal = Run.Floor.Mark(Run.Script.Bound, "start" + (me.Index % 4 + 1), out at, out yaw) ? at : Run.OnFloor(room.Middle); } }
            if (goal == null) { Idle += dt; Doing = "waits"; return Vector3.zero; } float left; var way = Way(goal.Value, out left); Where = "goes to " + (goal.Value - PitStage.Home).ToString("0.0") + (fetch != null ? " for " + fetch.What : "") + ", " + left.ToString("0.0") + " m left, way " + way.ToString("0.00"); if (left < .5f) return Vector3.zero; if (way.sqrMagnitude > .01f) me.Look = Vector3.Slerp(me.Look, way, 1f - Mathf.Exp(-5f * dt)); return way * 4.2f;
        }
        float turnFor, turnTo = 1f, high = 9f, wide = 26f, alarmIn; Vector3 going; object alarm;
        /// <summary>With the jetpack round a giant: a wide circle, higher and lower, now and then the other way round, shooting all the while. Nothing up there is jumped or stepped away from; a warning makes it swerve.</summary>
        bool FlyStep(float dt)
        {
            if (Fly <= 0f || target == null || Run.Script == null || !Run.Script.Winged) return false; var f = target; Doing = "flies"; if ((turnFor -= dt) <= 0f) { turnFor = R(2.5f, 6f); turnTo = dice.Next(3) == 0 ? -turnTo : turnTo; high = R(.35f, 1.6f) * Fly; wide = R(19f, 36f); } var mid = new Vector3(f.Pos.x, 0f, f.Pos.z); var d = PitNav.Flat(me.Feet) - mid; float far = d.magnitude; d = far > .1f ? d / far : Vector3.forward; float deck = f.Pos.y; { Vector3 on; float yaw; if (Run.Floor.Mark(Run.Script.RoomNow, "start1", out on, out yaw)) deck = on.y; }
            var want = Vector3.Cross(Vector3.up, d) * turnTo * 9f + d * Mathf.Clamp((wide - far) * .8f, -6f, 6f) + Vector3.up * Mathf.Clamp((deck + high - me.Feet.y) * .9f, -5f, 5f); // What a person sees up there: the closing ring, the beam, the slice of air. It takes a moment, and not everything is seen.
            Vector3 clear = Vector3.zero; var seen = Run.Hazards.BurstFor(me, going, out clear); if (seen == null) seen = (f.Brain as IAirFoe)?.Threat(me, going, out clear); if (seen == null) alarm = null; else if (!seen.Equals(alarm)) { alarm = seen; alarmIn = R(.22f, .38f) + (1f - Skill) * R(.05f, .35f) + (dice.NextDouble() > .45f + .5f * Skill ? 9f : 0f); } if (seen != null && (alarmIn -= dt) <= 0f) want = clear * 11f + going * .3f; else if (dodge > 0f) want += dodgeWay * 6f + Vector3.up * 3f; going = Vector3.MoveTowards(going, Vector3.ClampMagnitude(want, 11f), 16f * dt); me.Feet += (going + me.Push) * dt; me.Velocity = going; before = me.Feet; me.Head = me.Feet + Vector3.up * 1.65f; Look(f.Middle, 1f - Mathf.Exp(-9f * dt)); float gap = Vector3.Distance(f.Middle, me.Chest) - f.Radius; Pick(f, 8f, true); if (!Pacifist && f.Brain.Worth && next <= 0f && reload <= 0f && Run.Floor.Clear(me.Chest, f.Middle)) Attack(f, Mathf.Min(gap, now.Arm.Reach)); return true;
        }
        float wedged;
        void Move(Vector3 want, float dt, bool pulled)
        {
            if (wet) { Swim(want, dt); return; } var nav = Run.Floor.Nav; int home = Run.Floor.RoomAt(me.Feet + Vector3.up * .3f); if (home < 0) home = nav.RoomAt(me.Feet); /* the room as the game counts it: the strip beyond a shut door is the new room, and nobody is freed through that door */ var step = (want + PitNav.Flat(me.Push)) * dt; var at = me.Feet + step; if (!nav.Walkable(at)) { var x = new Vector3(at.x, me.Feet.y, me.Feet.z); var z = new Vector3(me.Feet.x, me.Feet.y, at.z); at = nav.Walkable(x) ? x : nav.Walkable(z) ? z : me.Feet; } int n; if (!nav.Walkable(at) && (n = nav.NearestHere(at, 3f, false, home)) >= 0) at = Vector3.MoveTowards(at, nav.Place(n), 4f * dt);
            // Wedged on a crate or behind a table (the real player is freed after 1.2 s, too).
            if (want.magnitude > .8f && PitNav.Flat(at - me.Feet).magnitude < .1f * dt) { if ((wedged += dt) > 1.2f && (n = nav.NearestHere(me.Feet, 2.5f, true, home)) >= 0) { wedged = 0f; at = nav.Place(n); me.Feet.y = at.y + air; } } else wedged = 0f;
            float y; float floor = nav.Floor(new Vector3(at.x, me.Feet.y - air, at.z), out y) ? y : me.Feet.y - air; air = jump > 0f ? .75f * Mathf.Sin(Mathf.Clamp01(jump / .5f) * Mathf.PI) : 0f; var feet = new Vector3(at.x, floor + air, at.z); me.Velocity = (feet - before) / Mathf.Max(.001f, dt); before = feet; me.Feet = feet; me.Head = feet + Vector3.up * (duck > 0f ? 1.05f : 1.65f);
        }
    }
}
#endif
