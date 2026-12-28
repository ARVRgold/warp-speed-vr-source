#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    [Flags] internal enum PitMood : byte { None = 0, Open = 1, Safe = 2, Hot = 4, Stunned = 8, Fast = 16, Hidden = 32, Air = 64, Frozen = 128 }

    /// <summary>
    /// One foe on the stage. The host thinks for it and moves it; every machine plays the same clips, and the clips' own events make the blows,
    /// so what you see is what hits you.
    /// </summary>
    internal sealed partial class PitFoe
    {
        internal readonly PitRun Run; internal readonly PitModel Model; internal readonly PitRig Rig; internal readonly PitBrain Brain; internal readonly int Id; internal string Kind { get { return Model.Id; } }
        internal Vector3 Pos, Vel, Want, Aim, Shoved; internal float Yaw, Hp, Most, Scale = 1f, Age, DeadFor, Heft = 1f, TurnRate = 420f, Pace = 1f; internal bool Dead, Flying, Wanted; internal PitMood Mood; internal int Target = -1, Variant, Room; internal string Loot;
        internal float Speed { get { return Model.Speed * (Is(PitMood.Fast) ? 1.45f : 1f) * (Cold > 0f ? .5f : 1f); } }
        internal float Tempo { get { return (Is(PitMood.Fast) ? 1.3f : 1f) * (Cold > 0f ? .6f : 1f); } }
        internal float Cold, Fire, Poise, Lit; float fireTick, idleSound, stepped, faceYaw; bool facing; int shots; Color light = new Color(.8f, .8f, .8f); float lightAge = 9f;
        readonly bool herd; readonly Collider[] shapes; readonly PitThread mind = new PitThread(); readonly GameObject solids; internal float SinceHurt = 99f; internal int LastBy = -1;
        // A friend's machine only follows: where the host says it is.
        /// <summary>What hit it last, and whether it was in the air then (a guest learns both with the news of its death).</summary>
        internal PitPain LastPain; internal bool LastAir;
        internal Vector3 NetPos, NetVel; internal float NetYaw, NetAge;

        internal PitFoe(PitRun run, PitModel model, PitBrain brain, int id, Vector3 at, float yaw, float hp, int variant)
        {
            Run = run; Model = model; Brain = brain; Id = id; Pos = NetPos = at; Yaw = NetYaw = faceYaw = yaw; Hp = Most = hp; Variant = variant; Room = run.Floor.RoomAt(at);
            Rig = new PitRig(model, run.Stage, "Foe " + model.Id + " " + id, variant > 0 ? variant : id); Rig.Root.SetPositionAndRotation(at, Quaternion.Euler(0, yaw, 0)); Rig.Happened = Happened;
            solids = new GameObject("Solids"); solids.transform.SetParent(Rig.Root, false); var body = solids.AddComponent<Rigidbody>(); body.isKinematic = true; body.useGravity = false;
            shapes = new Collider[model.Hits.Length]; for (int i = 0; i < shapes.Length; i++)
            {
                var h = model.Hits[i]; var go = new GameObject("Hit " + i); go.layer = Bots.R24CombatLayers.Combat; go.transform.SetParent(solids.transform, false);
                if (h.Shape == 0) { var c = go.AddComponent<SphereCollider>(); c.radius = h.Size.x; shapes[i] = c; } else if (h.Shape == 1) { var c = go.AddComponent<CapsuleCollider>(); c.radius = h.Size.x; c.height = Mathf.Max(h.Size.y, h.Size.x * 2f); c.direction = 1; shapes[i] = c; } else { var c = go.AddComponent<BoxCollider>(); c.size = h.Size; shapes[i] = c; }
                run.Owners[shapes[i]] = new PitRun.Shape { Foe = this, Index = i }; if (run.PlayerBody != null) Physics.IgnoreCollision(run.PlayerBody, shapes[i]);
            }
            idleSound = 1f + (id * 37 % 50) * .06f; Heft = Mathf.Clamp(hp / 90f, .3f, 12f); herd = brain is IPitFan; brain.Bind(this); brain.Setup(); Settle(); Rig.Light = light = run.Floor.LightAt(at + Vector3.up * .5f);
        }

        internal bool Is(PitMood m) { return (Mood & m) != 0; }
        internal void Set(PitMood m, bool on) { Mood = on ? Mood | m : Mood & ~m; }
        internal Vector3 Middle { get { return Keel ? Pos : Pos + Vector3.up * (Model.Height * .55f * Scale); } } /// <summary>A swimmer: its place is the middle of its body, not its feet (floor 5). Set in Setup, on every machine.</summary>
        internal bool Keel; Vector3 Under { get { return Keel ? Pos - Vector3.up * (Tall * .5f) : Pos; } }
        internal Vector3 Front { get { return Quaternion.Euler(0, Yaw, 0) * Vector3.forward; } }
        internal float Radius { get { return Model.Radius * Scale; } }
        internal float Tall { get { return Model.Height * Scale; } }
        internal float Share { get { return Most > 0f ? Mathf.Clamp01(Hp / Most) : 0f; } }
        internal int NextShot() { return Id << 12 | (++shots & 0xfff); } /// <summary>Goes along with every clip, so a shot has the same number on every machine.</summary>
        internal int ShotCount { get { return shots & 0xfff; } set { shots = value & 0xfff; } }
        /// <summary>Somebody else hit it: the same flinch and noise as when you do.</summary>
        internal void Struck(float amount, Vector3 at) { if (!Run.Quiet) { Rig.Hurt(.3f + amount / Mathf.Max(20f, Most) * 1.4f); Run.Fx.Hit(at, .3f, new Color(1f, .9f, .3f)); Run.Fx.Burst(Brain.Guts, at, 2, 2.4f, .08f, .5f, Brain.GutsInk, 7f); if (SinceHurt > .2f) { Say("_hurt", .6f); Run.Sound.Play("hit", at, .5f); } } SinceHurt = 0f; }
        internal bool Targetable { get { return !Dead && !Is(PitMood.Hidden); } }

        // ---------------------------------------------------------------- the host's side

        internal void Begin() { mind.Start(Brain.Whole()); }
        internal void Rethink(IEnumerator first) { Run.Tokens.Free(this); Want = Vector3.zero; Set(PitMood.Hot, false); mind.Start(Brain.Resume(first)); }
        /// <summary>Plays a clip on every machine. aim: where its shot or leap goes.</summary>
        internal void Act(string clip, float rate = 1f, bool hold = false, Vector3? aim = null) { int c = Model.Clip(clip); if (c < 0) { Debug.LogWarning("PIT " + Kind + " has no clip " + clip); return; } if (aim.HasValue) Aim = aim.Value; Perform(c, rate, hold, Aim, Target); Run.Net?.Act(this, c, rate, hold); }
        internal void Rest() { Rig.Release(); Run.Net?.Act(this, 255, 1f, false); }
        internal void Perform(int clip, float rate, bool hold, Vector3 aim, int target)
        {
            if (clip == 255) { Rig.Release(); return; } if (clip < 0 || clip >= Model.Clips.Length) return; Aim = aim; Target = target; string name = Model.Clips[clip].Name; var was = Run.Blame; Run.Blame = Kind; Brain.Began(name); Run.Blame = was; Rig.Play(clip, rate, hold, 0f, Brain.Blend);
            if (name.StartsWith("tell_", StringComparison.Ordinal)) Say("_tell", 1f, name.Substring(4)); else if (name.StartsWith("do_", StringComparison.Ordinal)) Say("_do", 1f, name.Substring(2));
        }
        /// <summary>This foe's own noise; a clip with its own sound (oddsock_leap) goes first.</summary>
        internal void Say(string what, float gain = 1f, string own = null) { if (own != null && Run.Sound.Has(Kind + what + own)) what += own; Run.Sound.Play(Kind + what, Middle, gain, Rig.Root); }

        internal void Walk(Vector3 goal, float pace = 1f) { float left; var way = Run.Floor.Nav.Way(Pos, goal, Radius > .55f, out left); Go(way * Speed * pace); }
        internal void Go(Vector3 velocity) { Want = velocity; Wanted = true; if (!facing && velocity.sqrMagnitude > .04f && !Flying) faceYaw = Mathf.Atan2(velocity.x, velocity.z) * Mathf.Rad2Deg; }
        internal void Face(Vector3 at) { var d = at - Pos; if (d.x * d.x + d.z * d.z < .0025f) return; faceYaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; facing = true; }
        internal void FaceNow(float yaw) { Yaw = faceYaw = yaw; facing = true; }
        internal void Push(Vector3 v) { if (Brain.Rooted) return; Shoved += v / Mathf.Max(.35f, Heft); Shoved = Vector3.ClampMagnitude(Shoved, 14f); }
        internal void Burn(float damage, float seconds) { if (Brain.Fireproof || Dead) return; if (Fire <= 0f && !Run.Quiet) Say("_hurt", .6f); Fire = Mathf.Max(Fire, seconds); if (damage > 0f && Run.Host) Wound(damage, Middle, Vector3.zero, PitPain.Fire, -1, 0f); }

        internal void Think(float dt)
        {
            facing = false; Wanted = false; Brain.Dt = dt; Cold = Mathf.Max(0f, Cold - dt); Set(PitMood.Frozen, Cold > 0f); SinceHurt += dt; lead = Mathf.Max(0f, lead - dt * Lead * Most); if (Clad && lead < Lead * Most * 6f) Clad = false; Poise = Mathf.Max(0f, Poise - dt * Most * .12f);
            if (Fire > 0f) { Fire -= dt; fireTick += dt; if (fireTick >= .5f) { fireTick = 0f; Wound(9f, Middle, Vector3.zero, PitPain.Fire, LastBy, 0f); if (Dead) return; } }
            if (Target < 0 || Target >= Run.Bodies.Count || !Run.Bodies[Target].Standing || (Brain.Retarget -= dt) <= 0f) { Brain.Retarget = 3f + Id % 5 * .4f; Target = Run.Choose(this); }
            Brain.Reckon(dt); /* PitAnswer.cs */ bool goesOn; try { goesOn = mind.Step(dt * Mathf.Max(.2f, Tempo)); } catch (System.NullReferenceException) when (Target < 0) { goesOn = false; } /* 0.5.3: everybody went down in the middle of its blow, there is nobody to look at: it thinks anew */ if (!goesOn) mind.Start(Brain.Resume(null)); if (Dead) return; if (!Wanted) Want = Vector3.zero; Move(dt);
        }
        void Move(float dt)
        {
            if (Brain.Drives) { Brain.Drive(dt); Vel = (Pos - lastPos) / Mathf.Max(.001f, dt); lastPos = Pos; Turn(dt); return; }
            float k = Flying ? 5f : 11f; var flat = Flying ? Want : PitNav.Flat(Want); Vel = Vector3.Lerp(Vel, flat, 1f - Mathf.Exp(-k * dt)); var step = (Vel + Shoved) * dt; Shoved *= Mathf.Exp(-6f * dt); if (Shoved.sqrMagnitude < .01f) Shoved = Vector3.zero;
            if (!Brain.Rooted) step += Run.Apart(this) * dt;
            if (Is(PitMood.Air)) { Pos += step; } // a leap: the brain moves it
            else if (Flying) { var at = Pos + step; RaycastHit hit; if (step.sqrMagnitude > 1e-6f && Physics.SphereCast(Under + Vector3.up * Tall * .5f, Mathf.Min(.45f, Radius), step.normalized, out hit, step.magnitude + .1f, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { var slide = Vector3.ProjectOnPlane(step, hit.normal); at = Pos + slide + hit.normal * .02f; Vel = Vector3.ProjectOnPlane(Vel, hit.normal); Bumped = true; } var half = Pos - Under; Pos = Run.Floor.Inside(at - half, Room, Radius, Tall) + half; if (Keel && Run.Water.On) Pos.y = Mathf.Min(Pos.y, Run.Water.Top - .3f * Tall - .1f); }
            else
            {
                if (Run.Walled != null && Run.Walled(this, step)) { step = Vector3.zero; Vel *= .5f; Bumped = true; }
                var nav = Run.Floor.Nav; var at = Pos + step; if (nav.Walkable(at)) { Pos = at; jam = 0f; } else { var x = new Vector3(Pos.x + step.x, Pos.y, Pos.z); var z = new Vector3(Pos.x, Pos.y, Pos.z + step.z); if (nav.Walkable(x)) Pos = x; else if (nav.Walkable(z)) Pos = z; else { Bumped = true; int n; if (!nav.Walkable(Pos) && (n = nav.Nearest(Pos, 3f)) >= 0) Pos = Vector3.MoveTowards(Pos, nav.Place(n), 3f * dt); else if (Wanted && !Big && (jam += dt) > .5f) StepOff(); } }
                float y; if (nav.Floor(Pos, out y)) { if (Pos.y > y + .05f) { fall += 14f * dt; Pos.y = Mathf.Max(y, Pos.y - fall * dt); } else { fall = 0f; Pos.y = Mathf.Lerp(Pos.y, y, 1f - Mathf.Exp(-16f * dt)); } }
            }
            Turn(dt); lastPos = Pos;
        }
        internal bool Bumped; internal float Knocks, Hops; float fall, jam; Vector3 lastPos;
        /// <summary>0.5.3: it stands on something too high to walk off (a windowsill, a crate) and wants down: down it steps, if there is floor right below and nothing between.</summary>
        void StepOff()
        {
            var way = PitNav.Flat(Want).normalized; if (way == Vector3.zero) return; for (float far = .45f; far < 1.3f; far += .2f) { var at = Pos + way * far; int n = Run.Floor.Nav.Node(new Vector3(at.x, Pos.y - 1.2f, at.z), .75f); if (n < 0) continue; if (!Run.Floor.Clear(Pos + Vector3.up * .7f, at + Vector3.up * .7f)) return; jam = 0f; Hops++; Pos = at; fall = 0f; return; }
        }
        void Turn(float dt) { Yaw = Mathf.MoveTowardsAngle(Yaw, faceYaw, TurnRate * Tempo * dt); }

        /// <summary>Bosses and mini bosses cannot simply be shot to pieces: too much lead in a short time and they are BULLETPROOF, a quarter is all that comes through. A few hits with anything
        /// you swing cut the skin open and guns work again; it also goes by itself after a while. What only guns can reach (THE SKY, the shark in his tank) has no such skin, nor have the lawyers: CEASE objects to bullets anyway, and DESIST can only be shot.</summary>
        float Lead { get { switch (Model.Id) { case "mamahoard": case "cordonbleugh": return .012f; case "hush": return .015f; case "wokstar": case "coldsnap": case "bouncer": case "colonelkernel": case "sircuddles": case "coatcheck": case "smoothie": case "subwoofer": case "mrtick": return .03f; default: return 0f; } } }
        internal bool Clad; bool cladSeen; float lead; float Thick(float amount)
        {
            float rate = Lead * Most; if (rate <= 0f) return amount; if (Clad) { lead = Mathf.Min(lead + amount * .25f, rate * 11f); return amount * .25f; } float full = Mathf.Min(amount, Mathf.Max(0f, rate * 9f - lead)); lead += full; if (full >= amount * .5f) return full + (amount - full) * .25f;
            Clad = true; lead = rate * 11f; if (!Run.Quiet && Run.Script != null && Run.Clads++ < 3) Run.Script.Tell("slam", 0, 0, Vector3.zero, "BULLETPROOF|CUT IT OPEN"); return full + (amount - full) * .25f;
        }
        /// <summary>A blade, a club or a fist on the thick skin: four or five of them and it is open.</summary>
        void Peel(float amount) { if (Clad) { lead -= Lead * Most * Mathf.Clamp(amount / 40f, .6f, 1.6f); if (lead < Lead * Most * 6f) Clad = false; } }
        /// <summary>Takes the hit where the host is. amount: after weak spots and armor.</summary>
        internal void Wound(float amount, Vector3 at, Vector3 push, PitPain pain, int by, float stagger)
        {
            if (Dead || amount <= 0f) return; if (by >= 0) LastBy = by; LastPain = pain; LastAir = Is(PitMood.Air); SinceHurt = 0f; amount = Brain.Taken(amount, pain, by, at); if (by >= 0) { if (pain == PitPain.Shot) amount = Thick(amount); else Peel(amount); } if (amount <= 0f) return; Hp -= amount; Run.Dealt(this, amount, by); if (pain == PitPain.Fire && amount > 12f) Burn(0f, 2.5f); if (pain == PitPain.Ice) Cold = Mathf.Max(Cold, 2.5f);
            if (Hp <= 0f && !Brain.LastStand(by)) { Hp = 0f; Run.Kill(this, by, push); return; }
            if (push != Vector3.zero) Push(push); Poise += amount * (1f + stagger); if (Brain.Stagger > 0f && Poise >= Most * Brain.Stagger && !Is(PitMood.Stunned | PitMood.Safe)) { Poise = 0f; Rethink(Brain.Reel(Brain.ReelSeconds)); }
        }
        internal void Stun(float seconds) { if (!Dead && Run.Host) { Poise = 0f; Rethink(Brain.Reel(seconds)); } }

        // ---------------------------------------------------------------- every machine

        void Happened(string e)
        {
            if (e == "step") { Say("_move", .55f); if (Model.Size > 2.2f && !Run.Quiet) { Run.Fx.Dust(Pos + Front * .3f, .5f, new Color(.8f, .75f, .7f, .7f)); Run.Shake(Pos, Model.Size * .06f); } }
            var blame = Run.Blame; Run.Blame = Kind; Brain.Happened(Rig.Action ?? "", e); Run.Blame = blame;
        }
        internal void Follow(float dt)
        {
            NetAge += dt; var goal = NetPos + NetVel * Mathf.Min(NetAge, .25f); if ((goal - Pos).sqrMagnitude > 9f) Pos = goal; else Pos = Vector3.Lerp(Pos, goal, 1f - Mathf.Exp(-14f * dt)); Vel = NetVel; Yaw = Mathf.LerpAngle(Yaw, NetYaw, 1f - Mathf.Exp(-14f * dt));
        }
        /// <summary>The big ones show what they have taken: torn skin with fire behind it (PitFoe.shader), smoke from half on, sparks at the end. No bar over anybody's head.</summary>
        bool Big { get { return Most >= 260f || Kind == "baggagecase"; } } float leak;
        void Worn(float dt)
        {
            if (Run.Quiet || !Big) return; float hurt = 1f - Share; Rig.Wear = Mathf.MoveTowards(Rig.Wear, Dead ? 1f : Mathf.Pow(hurt, .85f), dt * .6f); if (Dead || hurt < .45f || Is(PitMood.Hidden) || !Run.Near(Pos) || (leak -= dt) > 0f) return; leak = Mathf.Lerp(.55f, .14f, (hurt - .45f) / .55f);
            var at = Middle + Run.Fx.Sphere() * Radius * .75f; Run.Fx.Burst(PitBit.Puff, at, 1, .5f, .16f + Radius * .18f, 1.1f, new Color(.16f, .12f, .2f, .75f), -1.6f); if (hurt > .7f) Run.Fx.Sparks(at, Vector3.up, 4, new Color(1f, .7f, .25f), 4f); if (hurt > .8f) Run.Fx.Burst(Brain.Guts, at, 1, 2.4f, .1f, .7f, Brain.GutsInk, 7f);
        }
        int cracked; float skin; internal void Step(float dt)
        { Worn(dt); if (Model.Cracks.Count > 0 && Rig.Renderer != null) { int crack = Mathf.Min(Mathf.FloorToInt((1f - Share) * (Model.Cracks.Count + 1)), Model.Cracks.Count); if (crack != cracked) { cracked = crack; Rig.Renderer.sharedMaterial = crack == 0 ? Model.Look(Variant) : Model.Cracks[crack - 1]; } }
            Age += dt; if (Dead) DeadFor += dt; var before = Rig.Root.position; if (tossed >= 0f) { Tumble(dt); var mid = Vector3.up * (Tall * .5f); Rig.Root.SetPositionAndRotation(Pos + mid - tossTilt * mid, tossTilt * Quaternion.Euler(0, Yaw, 0)); } else Rig.Root.SetPositionAndRotation(Pos, Quaternion.Euler(Brain.Lean, Yaw, Brain.Roll)); if (Rig.Root.localScale.x != Scale) Rig.Root.localScale = Vector3.one * Scale;
            float ground = PitNav.Flat(Pos - before).magnitude; if (!Dead) { bool moving = Vel.sqrMagnitude > .12f; Rig.SetBase(Is(PitMood.Stunned) ? "stun" : moving || Flying ? "move" : "idle"); if (Flying) ground = Mathf.Max(ground, dt * Model.StrideLength); }
            var body = Target >= 0 && Target < Run.Bodies.Count ? Run.Bodies[Target] : null; Rig.LookAt = Dead || Is(PitMood.Stunned) || body == null ? (Vector3?)null : body.Head;
            if ((lightAge += dt) > .2f) { lightAge = 0f; light = Run.Floor.LightAt(Pos + Vector3.up * .6f); } Rig.Light = Color.Lerp(Rig.Light, light * (Lit > 0f ? 1f + Lit : 1f), 1f - Mathf.Exp(-8f * dt)); Rig.Freeze = Mathf.MoveTowards(Rig.Freeze, Is(PitMood.Frozen) ? 1f : 0f, dt * 4f); Rig.Burn = Mathf.MoveTowards(Rig.Burn, Fire > 0f ? 1f : 0f, dt * 5f); skin = Mathf.MoveTowards(skin, Clad && !Dead ? 1f : 0f, dt * 4f); Rig.Steel = skin; Rig.Tint = Color.Lerp(Color.white, new Color(1.25f, 1.05f, .8f), Is(PitMood.Fast) ? .5f + .5f * Mathf.Sin(Age * 14f) : 0f); if (Clad != cladSeen) { cladSeen = Clad; if (!Dead && !Run.Quiet) { if (Clad) { Run.Sound.Play("shot_blocked", Middle, 1f); Run.Fx.Sparks(Middle, Vector3.up, 10, new Color(.75f, .85f, 1f)); } else { Run.Sound.Play("weak_ping", Middle, 1f); Run.Fx.Pop(PitBit.Star, Middle, .3f, 1.6f, .35f, new Color(1f, .9f, .3f)); } } }
            Run.Blame = Kind; Brain.Frame(dt); if (!Dead) Brain.Show_(dt); Rig.Step(dt, ground / Mathf.Max(.2f, Scale), Run.Quiet == false && Run.Near(Pos)); if (!Dead) { if (!herd || Rig.Fresh || Run.Quiet) Settle(); if (Is(PitMood.Hot)) Touch(); } Run.Blame = null;
            if (!Dead && (idleSound -= dt) <= 0f) { idleSound = 3.5f + (Id * 13 % 40) * .1f; if (!Rig.Busy && !Is(PitMood.Hidden) && (!herd || Id % 4 == 0 && Run.Near(Pos))) Say("_idle", .5f); }
            if (Fire > 0f && !Run.Quiet && (stepped += dt) > .08f) { stepped = 0f; Run.Fx.Burst(PitBit.Drop, Middle + Run.Fx.Sphere() * Radius * .7f, 1, .3f, .3f, .45f, new Color(1f, .5f, .1f), -3f, default(Vector3), 1f, .2f); }
            if (Loot != null && !Dead && !Run.Quiet && (stepped += dt) > .22f) { stepped = 0f; Run.Fx.Pop(PitBit.Star, Middle + Run.Fx.Sphere() * Radius * 1.2f, .02f, .16f, .5f, new Color(1f, .85f, .25f)); }
        }
        void Settle()
        {
            for (int i = 0; i < shapes.Length; i++)
            {
                var h = Model.Hits[i]; bool on = !Is(PitMood.Hidden) && (!h.WhenOpen || Is(PitMood.Open)); if (shapes[i].enabled != on) shapes[i].enabled = on; if (!on) continue;
                var m = Rig.BoneMatrix(h.Bone); shapes[i].transform.SetPositionAndRotation(m.MultiplyPoint3x4(h.At), m.rotation);
            }
        }
        readonly Dictionary<PitBody, float> touched = new Dictionary<PitBody, float>();
        void Touch()
        {
            var blow = Brain.Contact; if (blow == null) return; foreach (var b in Run.Bodies)
            {
                if (!b.Owned || !b.Standing) continue; float last; if (touched.TryGetValue(b, out last) && Age - last < Brain.ContactEvery) continue; Vector3 on; float reach = Mathf.Max(Radius, blow.Radius) + PitBody.Thick; if (b.Miss(Middle, Middle, out on) > reach + (Tall * .2f)) continue; if (blow.High > 0f && b.Feet.y - Pos.y > blow.High) { Run.Dodged(b); touched[b] = Age; continue; }
                touched[b] = Age; Brain.Land(blow, b, Middle); Brain.Touched(b);
            }
        }
        /// <summary>Which hit shape a ball flying from a to b meets first; -1 body in general.</summary>
        internal int ShapeOnWay(Vector3 a, Vector3 b, float radius, out Vector3 at)
        {
            int best = -1; float least = float.PositiveInfinity; at = Vector3.Lerp(a, b, .5f); for (int i = 0; i < shapes.Length; i++) { if (!shapes[i].enabled) continue; for (int k = 0; k <= 4; k++) { var p = Vector3.Lerp(a, b, k * .25f); var c = shapes[i].ClosestPoint(p); float d = (c - p).sqrMagnitude; if (d < least - 1e-6f) { least = d; best = i; at = c; } } } return best;
        }
        internal float Gap(Vector3 a, Vector3 b) { Vector3 low = Under + Vector3.up * Mathf.Min(Radius, Tall * .4f), high = Under + Vector3.up * Mathf.Max(Radius, Tall - Radius); float best = float.PositiveInfinity; for (int k = 0; k <= 4; k++) { var p = Vector3.Lerp(a, b, k * .25f); float t = Mathf.Clamp01(Vector3.Dot(p - low, high - low) / Mathf.Max(1e-4f, (high - low).sqrMagnitude)); best = Mathf.Min(best, Vector3.Distance(p, low + (high - low) * t)); } return best - Radius; }
        internal PitHitKind KindOf(int shape) { return shape >= 0 && shape < Model.Hits.Length ? Brain.Skin(shape, Model.Hits[shape].Kind) : PitHitKind.Body; }
        internal Collider ShapeCollider(int i) { return i >= 0 && i < shapes.Length ? shapes[i] : null; }

        internal void Fall(Vector3 push) { Dead = true; Brain.DropHeld(); mind.Clear(); Run.Tokens.Free(this); Set(PitMood.Hot | PitMood.Stunned | PitMood.Open, false); foreach (var c in shapes) { c.enabled = false; Run.Owners.Remove(c); } Rig.Happened = null; if (Brain.Tumbles && !Run.Quiet) Toss(push); else Rig.Play("die", 1f, true); Say("_die", 1f); Brain.Fell(push); }
        // ---- a light body goes where the blow sends it: it flies, turns over, bounces off the walls and the floor, and only then lies flat
        Vector3 toss, tossAxis; float tossed = -1f, tossTurn, tossSpin, tossLay; int bounces; Quaternion tossTilt = Quaternion.identity;
        void Toss(Vector3 push)
        {
            var way = PitNav.Flat(push); float hard = Mathf.Clamp(push.magnitude, 1.5f, 7f); way = way.sqrMagnitude > .01f ? way.normalized : -Front; toss = way * (1.6f + hard * .85f) + Vector3.up * (2.4f + hard * .35f); tossAxis = Vector3.Cross(Vector3.up, way); tossSpin = 420f + hard * 90f; tossed = 0f; tossTurn = tossLay = 0f; bounces = 0; Rig.Release(); Rig.SetBase("stun"); if (Run.Water.Space) Adrift(push);
        }
        void Tumble(float dt)
        {
            tossed += dt; float half = Tall * .5f; if (tossLay > 0f) { tossLay += dt; float left = Mathf.DeltaAngle(tossTurn, 0f); tossTurn += left * (1f - Mathf.Exp(-18f * dt)); tossTilt = Quaternion.AngleAxis(tossTurn, tossAxis); return; }
            if (Run.Water.Space) { Drift(dt); return; } /* floor 6, PitFloat.cs */ toss.y -= 13f * dt; var step = toss * dt; var middle = Pos + Vector3.up * half; RaycastHit hit; if (Physics.SphereCast(middle, Mathf.Min(.14f, Radius), step.normalized, out hit, step.magnitude + .04f, Run.Floor.Mask, QueryTriggerInteraction.Ignore))
            {
                if (hit.normal.y > .5f) { Pos.y = hit.point.y; if (++bounces > 1 || toss.y > -2.2f || tossed > 1.6f) { tossLay = dt; tossTurn = Mathf.DeltaAngle(0f, tossTurn); Rig.Play("die", 1f, true); Run.Sound.Play("thump", Pos, .7f); Run.Fx.Dust(Pos, .35f, new Color(.8f, .75f, .7f, .7f)); return; } toss = new Vector3(toss.x * .55f, -toss.y * .42f, toss.z * .55f); tossSpin *= .7f; Run.Sound.Play("thump", Pos, .5f); Pos.y += .02f; }
                else { toss = Vector3.Reflect(toss, hit.normal) * .45f; tossSpin *= -.6f; Run.Sound.Play("thump", middle, .5f); }
            }
            else Pos += step; tossTurn += tossSpin * dt; tossTilt = Quaternion.AngleAxis(tossTurn, tossAxis); if (tossed > 3f) { tossLay = dt; tossTurn = 0f; Rig.Play("die", 1f, true); }
        }
        internal float DieSeconds { get { int c = Model.Clip("die"); float s = c < 0 ? .1f : Model.Clips[c].Seconds + Brain.Linger; /* tossed goes on counting while it lies there: without "- tossLay" its time never came and the bodies piled up */ return tossed < 0f ? s : tossLay > 0f ? tossed - tossLay + s + .5f : drifted ? 9f : tossed + 9f; } }
        internal void Remove() { Brain.DropHeld(); foreach (var c in shapes) Run.Owners.Remove(c); mind.Clear(); Run.Tokens.Free(this); Brain.Gone(); Rig.Dispose(); }
    }

    /// <summary>Runs nested iterators: a brain or a room script reads like a story. yield null: next frame; a number: wait; another iterator: do that first.</summary>
    internal sealed class PitThread
    {
        readonly Stack<IEnumerator> stack = new Stack<IEnumerator>(); float wait; internal bool Alive { get { return stack.Count > 0; } } bool walking;
        internal void Start(IEnumerator e) { Clear(); if (e != null) stack.Push(e); }
        internal void Clear() { wait = 0f; version++; while (stack.Count > 0) { var top = stack.Pop() as IDisposable; try { top?.Dispose(); } catch (NotSupportedException) { } } }
        int version;
        internal bool Step(float dt)
        {
            if (walking) return true; if (wait > 0f) { wait -= dt; if (wait > 0f) return true; }
            walking = true; int mine = version; try
            {
                for (int guard = 0; stack.Count > 0 && guard < 400; guard++)
                {
                    var top = stack.Peek(); bool more = top.MoveNext(); if (version != mine) return stack.Count > 0; if (!more) { stack.Pop(); continue; }
                    var c = top.Current; if (c == null) return true; if (c is float) { wait = (float)c; if (wait <= 0f) continue; return true; } var sub = c as IEnumerator; if (sub != null) { stack.Push(sub); continue; } return true;
                }
            }
            finally { walking = false; }
            return stack.Count > 0;
        }
    }

    /// <summary>Who may attack whom right now: a crowd takes turns.</summary>
    internal sealed class PitTokens
    {
        struct Claim { public PitFoe By; public int On; public bool Melee; } readonly List<Claim> claims = new List<Claim>(); internal PitRun Run;
        internal bool Take(PitFoe by, int on, bool melee)
        {
            int n = 0; foreach (var c in claims) { if (ReferenceEquals(c.By, by)) return true; if (c.On == on && c.Melee == melee) n++; } if (n >= (melee ? Run.Level.Melee : Run.Level.Ranged)) return false; claims.Add(new Claim { By = by, On = on, Melee = melee }); return true;
        }
        internal void Free(PitFoe by) { for (int i = claims.Count - 1; i >= 0; i--) if (ReferenceEquals(claims[i].By, by)) claims.RemoveAt(i); }
        internal void Clear() { claims.Clear(); }
    }
}
#endif
