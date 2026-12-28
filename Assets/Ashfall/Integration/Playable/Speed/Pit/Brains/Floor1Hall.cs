#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>STOMPERS: two boots, nobody in them. The question: when do I jump? The answer: the ring starts where they land; hop over it, then hit them in the open tops while they stick in the floor.</summary>
    internal sealed class Stompers : Floor1Brain
    {
        const float RingSpeed = 6.4f, RingFar = 8f, RingPain = 13f, Stuck = 1.15f; internal override float Shy { get { return 3.4f; } } readonly PitBlow kick = new PitBlow { Damage = 12f, Reach = 1.8f, Arc = 40f, Push = 8f, Lift = .4f };
        internal override void Setup()
        {
            On("do_stomp", new PitBlow { Damage = 14f, Reach = 1.15f, Arc = 180f, Push = 5f, Stoppable = false }); On("do_stomp", "strike", Land); On("do_kick", kick); Me.Heft = 3.5f; Stagger = .5f; Guts = PitBit.Puff; GutsInk = new Color(.55f, .4f, .28f); GutsCount = 16;
        }
        void Land() { Run.Hazards.Ring(Me.Pos, RingSpeed, RingFar, RingPain, 4f, new Color(1f, .62f, .15f)); Run.Shake(Me.Pos, .7f); Run.Sound.Play("thump", Me.Pos, 1f); if (!Run.Quiet) Fx.Dust(Me.Pos, 1.1f, Dusty); }
        protected override IEnumerator Life()
        {
            yield return Approach(6.5f, 5f, 1.5f); yield return Claim(true, 5f, 2.4f); if (!Turn) yield break; if (Far < 1.9f && Chance(.6f)) { yield return Strike("kick"); Free(); yield return Rest(Rnd(.6f, 1f)); yield break; }
            int jumps = Me.Share < .6f ? 3 : 2; for (int i = 0; i < jumps; i++) { yield return Tell("tell_stomp", false); var d = PitNav.Flat(Goal - Me.Pos); var to = Me.Pos + d.normalized * Mathf.Clamp(d.magnitude - 1.9f, 0f, 4.8f); yield return Ride("do_stomp", to, "strike"); }
            Free(); if (Chance(.35f)) { Me.Stun(Stuck + .8f); yield return null; } yield return Still(Stuck); yield return Circle(4.5f, Rnd(.2f, .7f)); // now and then they step on their own laces
        }
        internal override void Stopped(PitBody by) { Free(); Me.Stun(1.3f); }
    }

    /// <summary>MOP TOP: whirls at you and wets the floor. The question: where is it going? The answer: give it room, let it run dry; then it is dizzy, and a dizzy mop is only a mop.</summary>
    internal sealed class MopTop : Floor1Brain
    {
        const float Pace = 4.7f, Whirl = 2.9f, Dizzy = 2.4f, Turning = 105f; float drip; bool dizzy; internal override bool Worth { get { return !Me.Is(PitMood.Safe) && base.Worth; } } internal override float Shy { get { return 5f; } }
        internal override void Setup() { Contact = new PitBlow { Damage = 12f, Radius = .8f, Push = 7f, Lift = .3f, Sound = "moptop_whirl" }; ContactEvery = 1.1f; Me.Heft = 2f; Stagger = 0f; Guts = PitBit.Drop; GutsInk = new Color(.55f, .85f, 1f); GutsCount = 24; }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Safe, false); if (dizzy) { dizzy = false; yield return Drunk(1.4f); } yield return Approach(8.5f, 4f, 1.6f); yield return Claim(true, 6f, 2.4f); if (!Turn) { if (Chance(.3f)) yield return Do("taunt"); yield break; } yield return Tell("tell_whirl", false);
            Hold(PitMood.Safe, true); Me.Set(PitMood.Hot, true); Me.Act("whirl", 1f, true); float yaw = Me.Yaw, most = Whirl + Rnd(-.4f, .5f); Me.Bumped = false; for (float t = 0f; t < most; t += Dt)
            {
                if (T != null) { var d = T.Feet - Me.Pos; yaw = Mathf.MoveTowardsAngle(yaw, Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, Turning * Dt); } if (Me.Bumped) { Me.Bumped = false; yaw += 150f + Rnd(-25f, 25f); } Me.Go(Quaternion.Euler(0, yaw, 0) * Vector3.forward * Pace * Mathf.Min(1f, .4f + t)); yield return null;
            }
            Me.Set(PitMood.Hot, false); Hold(PitMood.Safe, false); Me.Rest(); Free(); yield return Drunk(Dizzy); if (Chance(.4f)) yield return Do("taunt"); yield return Circle(5f, Rnd(.4f, 1f));
        }
        /// <summary>The room turns, the mop does not. It walks where it thinks you are.</summary>
        IEnumerator Drunk(float seconds) { Me.Rest(); Hold(PitMood.Stunned, true); Run.Sound.Play("moptop_dizzy", Me.Middle, .9f); float a = Rnd(0f, 360f), way = Chance(.5f) ? 130f : -130f; for (float t = 0f; t < seconds; t += Dt) { a += way * Dt; Me.Go(Quaternion.Euler(0, a, 0) * Vector3.forward * .55f); yield return null; } Hold(PitMood.Stunned, false); }
        internal override void Stopped(PitBody by) { Hold(PitMood.Safe, false); Me.Set(PitMood.Hot, false); dizzy = true; Me.Rethink(null); }
        internal override void Frame(float dt)
        {
            if (!In("whirl") || (drip += dt) < .5f) return; drip = 0f; Run.Hazards.Pool(PitPatchKind.Ice, Me.Pos, .5f, 2.6f); if (!Run.Quiet) Fx.Burst(PitBit.Drop, Me.Pos + Vector3.up * .8f, 7, 5f, .12f, .6f, new Color(.6f, .9f, 1f), 9f);
        }
    }

    /// <summary>POP STAR: a grinning balloon full of tacks, in love with you. The question: how near may it come? The answer: pop it far away, or bat it back into its own band.</summary>
    internal sealed class PopStar : Floor1Brain
    {
        const float Wide = 2.1f, Tacks = 15f, Near = 1.3f; bool batted; PitPain last; Vector3 fly; float lamp, lost; internal bool Sucked; internal override float Shy { get { return 3.5f; } }
        internal override void Setup() { Me.Flying = true; Me.Heft = .5f; Stagger = 0f; Linger = 0f; Guts = PitBit.Star; GutsInk = new Color(.85f, .9f, 1f); GutsCount = 12; Me.TurnRate = 240f; }
        protected override IEnumerator Enter() { if (Me.Variant == 1) { yield return Hang(); yield break; } yield return base.Enter(); }
        /// <summary>A lamp: hangs there and smiles until somebody comes near, hits its room or the script lets it go.</summary>
        IEnumerator Hang() { var home = Me.Pos; while (Me.Variant == 1) { Me.Go((home + Vector3.up * (.12f * Mathf.Sin(Me.Age * 1.7f + Me.Id)) - Me.Pos) * 2f); foreach (var b in Run.Bodies) if (b.Standing && (b.Chest - Me.Middle).magnitude < 2.4f && Me.Age > 1f) yield break; yield return null; } }
        internal static void Wake(PitRun run, int most = 99) { foreach (var f in run.Foes) if (f.Kind == "popstar" && f.Variant == 1 && most-- > 0) f.Variant = 0; }
        protected override IEnumerator Life()
        {
            for (float t = 0f; T != null; t += Dt)
            {
                if (Sucked) { yield return null; continue; } var d = T.Chest + Vector3.down * .25f - Me.Middle; if (d.magnitude < Near) break; if (SeesT) lost = 0f; else
                {
                    // Something stands between us: round it, as those with feet do. Whoever finds no way at all bursts, so that nobody has to search a room for the last balloon.
                    lost += Dt; float left; var way = Run.Floor.Nav.Way(Me.Pos, Run.OnFloor(T.Feet), false, out left); if (way == Vector3.zero && lost > 6f || lost > 25f) { Run.Kill(Me, -1, Vector3.zero); yield break; } if (way != Vector3.zero) { float up = Run.OnFloor(Me.Pos).y + 1.25f - Me.Middle.y; Me.Go((way + Vector3.up * Mathf.Clamp(up, -.6f, .6f)) * Me.Speed * 1.7f); Me.Face(Me.Pos + way); yield return null; continue; }
                }
                float pace = Me.Speed * (d.magnitude > 7f ? 1.7f : 1f); var side = Vector3.Cross(Vector3.up, d.normalized) * (.45f * Mathf.Sin(Me.Age * 1.1f + Me.Id)); Me.Go((d.normalized + side + Vector3.up * (.2f * Mathf.Sin(Me.Age * 2.1f + Me.Id))) * pace); Me.Face(T.Feet); yield return null;
            }
            if (T == null) { yield return .3f; yield break; } yield return Tell("tell_inflate", false); Me.Run.Kill(Me, -1, Vector3.zero);
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { last = pain; return amount; }
        /// <summary>A flat hand, a pan, an umbrella: it is yours now and goes back.</summary>
        internal override bool LastStand(int by)
        {
            if (batted || by < 0 || by >= Run.Bodies.Count || last != PitPain.Bash) return false; batted = true; Me.Hp = 1f; var b = Run.Bodies[by]; var way = Me.Middle - b.Chest; way.y = Mathf.Max(way.y, .1f); way = way.normalized; PitFoe goal = null; float best = 55f; foreach (var f in Run.Foes) { if (f == Me || !f.Targetable || f.Kind == "popstar") continue; float a = Vector3.Angle(way, f.Middle - Me.Middle); if (a < best) { best = a; goal = f; } } fly = (goal != null ? (goal.Middle - Me.Middle).normalized : way) * 9f; Me.Rethink(Flight(by)); return true;
        }
        IEnumerator Flight(int by) { Me.Act("tell_inflate", 2f, true); Me.Vel = fly; Me.Bumped = false; for (float t = 0f; t < 1.4f && !Me.Bumped; t += Dt) { Me.Go(fly); bool hit = false; foreach (var f in Run.Foes) if (f != Me && f.Targetable && f.Kind != "popstar" && (f.Middle - Me.Middle).magnitude < f.Radius + .75f) hit = true; if (hit) break; yield return null; } Run.Kill(Me, by, fly); }
        internal override void Fell(Vector3 push)
        {
            string prior = Run.Blame; Run.Blame = Me.Kind; var at = Me.Middle; Run.Hazards.Blast(at, Wide, 0f, Tacks, 5f, Pink, PitPain.Shot, false, null, "popstar_die"); Run.Blame = prior; if (!Run.Quiet) Fx.Sparks(at, Vector3.up, 16, new Color(.8f, .85f, 1f), 9f); if (Run.Host) Run.BlastFoes(at, Wide, batted ? 95f : 60f, 7f, batted && Me.LastBy >= 0 && Me.LastBy < Run.Bodies.Count ? Run.Bodies[Me.LastBy] : null);
        }
        internal override void Frame(float dt)
        {
            bool swells = In("tell_inflate"); Me.Rig.Glow = Mathf.MoveTowards(Me.Rig.Glow, swells ? 2.6f : 1.4f, dt * 3f); Me.Rig.Swell = 1f; if (Run.Quiet || Run.Floor.Dim > .7f || (lamp -= dt) > 0f) return; lamp = .22f; var c = Me.Model.Accent; c.a = .16f; Fx.Flat(PitBit.Disc, Run.OnFloor(Me.Pos), 3f, 3.2f, .5f, c); c.a = .12f; Fx.Pop(PitBit.Puff, Me.Middle, 1.7f, 1.9f, .45f, c);
        }
    }

    /// <summary>JACK RATS: two rats, one live cable between their tails. The question: over or under? The answer: low, jump; along the walls, duck; or cut it, by getting rid of one rat.</summary>
    internal sealed class JackRat : Floor1Brain
    {
        const float Burn = 16f, LowAt = .42f, HighAt = 1.36f, Lane = 1.45f, Dash = 7.8f; readonly PitBlow cable = new PitBlow { Damage = Burn, Pain = PitPain.Shock, High = .6f, Stoppable = false, Sound = "jackrat_cable" }, nibble = new PitBlow { Damage = 6f, Reach = 1f, Arc = 60f, High = .9f, Push = 1f };
        JackRat mate; bool leads, widow; int seen = -1; readonly Dictionary<PitBody, float> burnt = new Dictionary<PitBody, float>(); float hum;
        // One pass of the pair, kept by the first of them.
        int stage; Vector3 from, axis, right; float length, along; int mode; // 0 low, 1 high along the walls, 2 one of each
        internal override float Shy { get { return 3f; } } bool Paired { get { return mate != null && !mate.Me.Dead; } }
        internal override void Setup() { On("pull", cable, "never"); On("do_zap", nibble); Me.Heft = .7f; Stagger = .8f; ReelSeconds = .9f; Guts = PitBit.Bolt; GutsInk = new Color(.5f, .95f, 1f); GutsCount = 9; Me.TurnRate = 900f; bool fat = (Me.Id & 1) == 0; Me.Scale = fat ? 1.85f : 1.55f; /* about a meter tall: nobody has to bend down to them */ if (Me.Rig != null && Me.Rig.Renderer != null) Me.Rig.Renderer.sharedMaterial = Me.Model.Look(fat ? 1 : 0); } // always one of each
        void Pair() { if (mate != null || widow) return; JackRat best = null; int least = 99; foreach (var f in Run.Foes) { var o = f.Brain as JackRat; if (o == null || o == this || o.mate != null || o.widow || f.Dead) continue; int d = Mathf.Abs(f.Id - Me.Id); if (d < least) { least = d; best = o; } } if (best == null) return; mate = best; best.mate = this; leads = Me.Id < best.Me.Id; best.leads = !leads; }
        protected override IEnumerator Life()
        {
            Me.Set(PitMood.Air, false); seen = -1; if (!Paired) { for (float t = 0f; t < .4f && !Paired; t += Dt) yield return null; if (!Paired) { widow = true; yield return Widow(); yield break; } }
            if (!leads) { while (Paired) { if (mate.stage == 0 || mate.Me.Is(PitMood.Stunned)) { Me.Set(PitMood.Air, false); if (Me.Rig.Action == "pull") Me.Rest(); Me.Walk(mate.Me.Pos + mate.Me.Front * -.6f, .7f); if (PitNav.Flat(mate.Me.Pos - Me.Pos).magnitude < 1.6f) Me.Go(Vector3.zero); } else Follow(mate, 1f); yield return null; } yield break; }
            stage = 0; yield return Claim(true, 6f, 2.5f); if (!Turn) yield break; if (Far > 11f) { yield return Approach(9.5f, 3f); } yield return Plan(); if (length < 3f) { stage = 0; yield return Circle(5f, .8f); yield break; }
            stage = 1; for (float t = 0f; t < 1.1f && Paired && !(Set(1.6f) && mate.Set(1.6f)); t += Dt) { Follow(this, -1f); yield return null; }
            stage = 2; float tell = Mathf.Max(.5f, .6f * Run.Level.Tell); Run.Glint(Me, null, false); for (float t = 0f; t < tell && Paired; t += Dt) { Follow(this, -1f); yield return null; }
            stage = 3; for (along = 0f; along < length && Paired; along += Dash * Dt)
            {
                Follow(this, -1f); yield return null;
            }
            stage = 4; Free(); if (Chance(.4f) && Paired) { stage = 5; } for (float t = 0f; t < 1.5f && Paired; t += Dt) { Follow(this, -1f); yield return null; } stage = 0; // out of breath, or a high five
        }
        bool Set(float near) { return seen == 1 && PitNav.Flat(spot - Me.Pos).magnitude < near * .35f; } Vector3 spot;
        /// <summary>Which way, how far, and how high the cable runs.</summary>
        IEnumerator Plan()
        {
            var middle = (Me.Pos + mate.Me.Pos) * .5f; if (!Run.Floor.Nav.Walkable(middle)) middle = Me.Pos; axis = PitNav.Flat(Goal - middle); if (axis.magnitude < 1f) axis = Me.Front; axis.Normalize(); right = Vector3.Cross(Vector3.up, axis);
            // In a corridor they keep to its direction and may use the walls.
            bool walls = !Run.Floor.Clear(middle + Vector3.up, middle + Vector3.up + right * 3.4f) && !Run.Floor.Clear(middle + Vector3.up, middle + Vector3.up - right * 3.4f) && Run.Floor.Nav.Line(middle, Goal); if (walls) { var straight = Mathf.Abs(axis.x) > Mathf.Abs(axis.z) ? new Vector3(Mathf.Sign(axis.x), 0, 0) : new Vector3(0, 0, Mathf.Sign(axis.z)); if (Vector3.Angle(straight, axis) < 30f) { axis = straight; right = Vector3.Cross(Vector3.up, axis); } else walls = false; }
            from = middle; if (walls) from += right * (Mid(middle) - 0f); mode = walls ? (Me.Variant > 0 ? Me.Variant - 1 : Pick(3)) : 0; length = 0f; float want = Vector3.Dot(Goal - from, axis) + 6.5f; for (float d = .5f; d < want; d += .5f) { if (!Run.Floor.Nav.Walkable(from + axis * d, 1.6f)) break; length = d; } yield return null;
        }
        /// <summary>How far to the side the middle of the corridor is.</summary>
        float Mid(Vector3 at) { float a = 0f, b = 0f; for (float d = .25f; d < 3.4f; d += .25f) { if (a == 0f && !Run.Floor.Nav.Walkable(at + right * d)) a = d; if (b == 0f && !Run.Floor.Nav.Walkable(at - right * d)) b = d; } return a == 0f || b == 0f ? 0f : (a - b) * .5f; }
        internal override float Due(PitBody b, out bool low)
        {
            low = true; if (!leads || stage != 3 || !Paired) return 99f; var d = b.Feet - from; float gap = Vector3.Dot(d, axis) - along; if (gap < 0f || Mathf.Abs(Vector3.Dot(d, right)) > Lane + .6f) return 99f; low = HeightAt(b.Feet) < .85f; return gap / Dash;
        }
        float Raised(float side) { return mode == 1 || mode == 2 && side > 0f ? 1f : 0f; }
        float HeightAt(Vector3 at) { float u = Mathf.Clamp01(.5f + Vector3.Dot(at - from, right) / (2f * Lane)); return Mathf.Lerp(LowAt + Raised(-1f) * (HighAt - LowAt), LowAt + Raised(1f) * (HighAt - LowAt), u); }
        /// <summary>One step of the pass p for the rat on that side.</summary>
        void Follow(JackRat p, float side)
        {
            float up = p.Raised(side), wide = Lane + up * .35f; var line = p.from + p.right * (side * wide); if (p.stage == 1) { if (seen != 1) { seen = 1; Me.Rest(); } spot = p.from + p.right * (side * Lane); Me.Walk(spot, 1.1f); if (PitNav.Flat(spot - Me.Pos).magnitude < .4f) { Me.Go(Vector3.zero); Me.Face(Me.Pos + p.axis); } return; }
            if (p.stage == 2) { if (seen != 2) { seen = 2; Me.Act("tell_zap", 1f, true); } Me.Go(PitNav.Flat(spot - Me.Pos) * 3f); Me.Face(Me.Pos + p.axis); return; }
            if (p.stage == 3)
            {
                if (seen != 3) { seen = 3; Me.Act("pull", 1f, true); Me.Set(PitMood.Air, true); began = Me.Pos; } var at = line + p.axis * p.along; float y; if (!Run.Floor.Nav.Floor(p.from + p.axis * p.along, out y)) y = Me.Pos.y; float rise = Mathf.Clamp01(p.along / 1.6f) * Mathf.Clamp01((p.length - p.along) / 1.2f); var low = p.from + p.right * (side * Lane) + p.axis * p.along; at = Vector3.Lerp(low, at, rise); at.y = y + up * rise * (HighAt - .15f); Me.Vel = Me.Want = Vector3.zero; Me.Pos = Vector3.Lerp(new Vector3(began.x, y, began.z) + p.axis * p.along, at, Mathf.Clamp01(p.along)); Me.FaceNow(Mathf.Atan2(p.axis.x, p.axis.z) * Mathf.Rad2Deg); return;
            }
            if (seen < 4) { seen = 4; Me.Set(PitMood.Air, false); Me.Rest(); if (p.stage == 5) Me.Act("taunt"); } if (p.mate != null) { Me.Go(Vector3.zero); Me.Face(side < 0f ? p.mate.Me.Pos : p.Me.Pos); }
        }
        Vector3 began;
        /// <summary>One rat, half a cable, no plan.</summary>
        IEnumerator Widow() { Me.Set(PitMood.Air, false); Me.Rest(); yield return Circle(3.4f, Rnd(1f, 2f), .6f); yield return Claim(true, 3f, 2f); if (!Turn) yield break; yield return Approach(.95f, 2.5f, .7f); if (Far < 1.6f) yield return Strike("zap"); Free(); yield return Still(Rnd(.6f, 1.1f)); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (pain == PitPain.Cut && In("pull") && Paired) { var m = mate.Me; if (m.Hp > 30f) m.Wound(30f, m.Middle, Vector3.zero, PitPain.Shock, by, 0f); return amount + 30f; } return amount; }
        internal override void Fell(Vector3 push) { if (mate == null) return; if (!Run.Quiet) Fx.Sparks(Me.Middle, Vector3.up, 18, new Color(.5f, .95f, 1f), 7f); mate.widow = true; var m = mate; mate = null; m.mate = null; if (Run.Host && !m.Me.Dead) { m.stage = 0; m.Me.Set(PitMood.Air, false); m.Me.Stun(1.3f); } }
        internal override void Frame(float dt)
        {
            Pair(); float y, high = Run.Floor.Nav.Floor(new Vector3(Me.Pos.x, Me.Pos.y - (Me.Is(PitMood.Air) ? .6f : 0f), Me.Pos.z), out y) ? Me.Pos.y - y : 0f; float lean = high > .3f && Paired && In("pull") ? (Vector3.Dot(mate.Me.Pos - Me.Pos, Quaternion.Euler(0, Me.Yaw, 0) * Vector3.right) > 0f ? -78f : 78f) : 0f; Roll = Mathf.MoveTowards(Roll, lean, 420f * dt);
            if (!leads || !Paired) return; bool live = In("pull") && mate.In("pull"); Vector3 a = Me.Rig.Point("tail"), b = mate.Me.Rig.Point("tail"); if (!Run.Quiet) Cable(a, b, live, dt); if (!live) return;
            foreach (var body in Run.Bodies) { if (!body.Owned || !body.Standing) continue; float t; if (burnt.TryGetValue(body, out t) && Me.Age - t < .9f) continue; Vector3 on; if (body.Miss(a, b, out on) > PitBody.Thick + .05f) continue; burnt[body] = Me.Age; body.Hurt(Burn, on, PitPain.Shock, Vector3.up * 1.5f); if (!Run.Quiet) { Fx.Sparks(on, Vector3.up, 14, new Color(.6f, 1f, 1f), 6f); Run.Sound.Play("jackrat_cable", on, 1f); } }
        }
        void Cable(Vector3 a, Vector3 b, bool live, float dt)
        {
            float sag = live ? .02f : Mathf.Clamp(2.2f - Vector3.Distance(a, b) * .5f, .1f, .6f); int n = 6; var p = a; bool warm = In("tell_zap"); var ink = live ? new Color(.55f, 1f, 1f) : warm ? Color.Lerp(new Color(1f, .75f, .1f), Color.white, .5f + .5f * Mathf.Sin(Me.Age * 26f)) : new Color(.13f, .12f, .16f); float wide = live ? .2f : warm ? .15f : .07f; for (int i = 1; i <= n; i++) { float k = i / (float)n; var q = Vector3.Lerp(a, b, k) + Vector3.down * (4f * sag * k * (1f - k)); if (live && i < n) q += Fx.Sphere() * .05f; float floor = Mathf.Min(a.y, b.y) - .22f; if (!live && q.y < floor) q.y = floor; Fx.Line(p, q, wide, .075f, live && (i + (int)(Me.Age * 14f)) % 3 == 0 ? Color.white : ink, PitBit.Streak); p = q; } // no dark edge: it was drawn over the light
            if (live && (hum += dt) > .06f) { hum = 0f; Fx.Sparks(Vector3.Lerp(a, b, Fx.R(0, 1)), Vector3.up, 2, new Color(1f, 1f, .6f), 3f); }
        }
        internal override void Gone() { if (mate != null) { mate.mate = null; mate.widow = true; mate = null; } }
    }

    /// <summary>B-SIDE: a snail with a jukebox. While it plays, everybody around it is faster. The question: whom do I hit first? The answer: walk through the crowd and hit the soft neck while it plays; from afar it only hides.</summary>
    internal sealed class BSide : Floor1Brain
    {
        const float Loud = 10f, Shy1 = 42f, Song = 7f; float fright, note, beat; readonly List<PitFoe> fans = new List<PitFoe>(); internal override float Shy { get { return 1.6f; } } internal override bool Worth { get { return !Me.Is(PitMood.Safe); } }
        protected override PitHitKind Closed(PitHitKind kind) { return kind == PitHitKind.Weak ? PitHitKind.Body : kind; }
        internal override void Setup() { On("do_shriek", new PitBlow { Damage = 9f, Reach = 3.2f, Arc = 180f, Push = 9f, Pain = PitPain.Noise, Stoppable = false }); Me.Heft = 6f; Stagger = 0f; Me.TurnRate = 120f; Guts = PitBit.Note; GutsInk = new Color(1f, .8f, .25f); GutsCount = 26; }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); Hold(PitMood.Safe, false); Cheer(false); if (fright > Shy1) { fright = 0f; yield return Do("hide"); Hold(PitMood.Safe, true); Me.Act("hidden", 1f, true); yield return Still(Rnd(1.8f, 2.4f)); Hold(PitMood.Safe, false); yield return Do("out"); }
            if (Far > 8f || !SeesT) yield return Approach(6f, 2.5f, 1.3f); if (Chance(.35f)) yield return Do("taunt"); Me.Act("play", 1f, true); Hold(PitMood.Open, true); float close = 0f, each = 0f;
            for (float t = 0f; t < Song && fright <= Shy1; t += Dt) { if (T != null) Me.Face(T.Feet); if ((each -= Dt) <= 0f) { each = .5f; Cheer(true); } close = Far < 2.6f ? close + Dt : Mathf.Max(0f, close - Dt); if (close > 1.7f) break; yield return null; }
            if (close > 1.7f && fright <= Shy1) { yield return Tell("tell_shriek", false); yield return Do("do_shriek"); } Hold(PitMood.Open, false); Cheer(false); if (fright <= Shy1) { Me.Rest(); yield return Still(Rnd(.7f, 1.1f)); }
        }
        void Cheer(bool on) { if (!on) { foreach (var f in fans) if (!f.Dead) f.Set(PitMood.Fast, false); fans.Clear(); return; } foreach (var f in Run.Foes) if (f != Me && !f.Dead && f.Kind != "bside" && f.Kind != "popstar" && !fans.Contains(f) && (f.Pos - Me.Pos).magnitude < Loud) { f.Set(PitMood.Fast, true); fans.Add(f); } }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (amount <= 0f) return 0f; float far = by >= 0 && by < Run.Bodies.Count ? Vector3.Distance(Run.Bodies[by].Chest, Me.Middle) : 9f; fright += far > 4.2f ? amount : amount * .22f; return Me.Is(PitMood.Open) ? amount : amount * .4f; }
        internal override void Died(int by) { Cheer(false); } internal override void Gone() { fans.Clear(); }
        internal override void Frame(float dt)
        {
            if (Run.Quiet || !In("play")) return; if ((note += dt) > .34f) { note = 0f; Fx.Burst(PitBit.Note, Me.Pos + Vector3.up * (Me.Tall * .9f), 1, 1.2f, .26f, 1.3f, Color.HSVToRGB(Fx.R(0, 1), .6f, 1f), -1.6f); } if ((beat += dt) > .8f) { beat = 0f; var c = Gold; c.a = .3f; Fx.Flat(PitBit.Ring, Run.OnFloor(Me.Pos), 1f, Loud * 1.6f, .7f, c); }
        }
    }
}
#endif
