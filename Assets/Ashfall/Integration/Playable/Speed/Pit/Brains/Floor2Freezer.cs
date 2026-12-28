#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>HOT DOG: the pack runs rings round you, one after the other goes for your heels. The question: do you hear which one comes? Jump, then hit it while it skids; the head is soft. Cut across and you have two dogs. It fetches whatever you throw. Variant 1 is a half, variant 2 hangs among honest sausages.</summary>
    internal sealed class HotDog : Cook
    {
        PitPain last; bool half, along, headed; Vector3 cut;
        internal override float Shy { get { return 2.2f; } }
        internal override void Setup() { half = Me.Variant == 1 || Me.Variant == 3; if (half) Me.Scale = .7f; if (Me.Variant == 3) Linger = .3f; Contact = new PitBlow { Damage = half ? 5f : 9f, Radius = .3f, High = .5f, Push = 2f, Stoppable = true, Sound = "hotdog_do_bite" }; Me.Heft = half ? .4f : .8f; Me.TurnRate = 620f; Stagger = .6f; ReelSeconds = .9f; Guts = PitBit.Confetti; GutsInk = new Color(.9f, .35f, .2f); GutsCount = 10; }
        protected override IEnumerator Enter()
        {
            if (Me.Variant == 3) yield break; if (half) { yield return Do(OrElse("half_spawn", "spawn"), 1.4f); yield break; } if (Me.Variant != 2) { yield return base.Enter(); yield break; } Drives = true; float most = Me.Hp; bool drop = false; while (!drop) { foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - Me.Pos).magnitude < 2.6f) drop = true; if (Me.Hp < most) drop = true; yield return null; }
            yield return Rnd(.1f, .5f); yield return Leap(Stand(Me.Pos + Vector3.down * 1.7f, 2f), .1f, .38f, false); Drives = false; yield return Do("taunt", 1.4f);
        }
        protected override IEnumerator Turns()
        {
            Drives = false; Hold(PitMood.Stunned, false); if (Me.Variant == 3) { yield return Headless(); yield break; } if (half) { yield return Panic(); yield break; } bool fetched = false; float side = Chance(.5f) ? 1f : -1f, run = Rnd(.4f, 1f);
            for (float t = 0f; t < run && T != null; t += Dt)
            {
                var toy = Toy(); if (toy != null) { fetched = true; yield return Fetch(toy); break; } var d = PitNav.Flat(Me.Pos - Goal); var way = Vector3.Cross(Vector3.up, d.normalized) * side + d.normalized * Mathf.Clamp((3.2f - d.magnitude) * .7f, -1f, 1f); if (d.magnitude > 6f || !Run.Floor.Nav.Walkable(Me.Pos + way.normalized * .9f)) { side = -side; Me.Walk(Goal, 1f); } else Me.Go(way.normalized * Me.Speed * .8f); yield return null;
            }
            if (fetched) yield break; if (Chance(.1f)) { yield return Tail(); yield break; } yield return Claim(true, 4.2f, 2.5f); if (!Turn) yield break; yield return Approach(2.9f, 1.5f); yield return Tell("tell_bite", true, true); var over = PitNav.Flat(Goal - Me.Pos); yield return Leap(Me.Pos + Vector3.ClampMagnitude(over.normalized * (over.magnitude + .9f), 4f), .22f, .42f, true, "do_bite"); Free();
            Me.Act("stun", 1f, true); yield return Still(Rnd(1.1f, 1.5f)); Me.Rest(); /* a real arm needs a moment to reach down */
        }
        IEnumerator Panic() { yield return Circle(2.4f, Rnd(.8f, 1.6f), .95f); yield return Claim(true, 2.4f, 1.2f); if (!Turn) yield break; yield return Approach(1.8f, 1f); yield return Tell(OrElse("half_tell_bite", "tell_bite")); var over = PitNav.Flat(Goal - Me.Pos); yield return Leap(Me.Pos + Vector3.ClampMagnitude(over, 2.4f), .18f, .34f, true, OrElse("half_do_bite", "do_bite")); Free(); yield return Still(Rnd(.8f, 1.2f)); }
        /// <summary>The half without a head has not heard yet. It runs until it has.</summary>
        IEnumerator Headless()
        {
            float yaw = Me.Yaw, most = Rnd(3.5f, 5f), lean = Rnd(-160f, 160f); Me.Act("rear_move", 1f, true); for (float t = 0f; t < most; t += Dt) { yaw += (lean + 120f * Mathf.Sin(t * 5f)) * Dt; var way = Quaternion.Euler(0, yaw, 0) * Vector3.forward; if (!Run.Floor.Nav.Walkable(Me.Pos + way * .8f)) { yaw += 130f; lean = -lean; } Me.FaceNow(yaw); Me.Go(way * Me.Speed * .75f); yield return null; }
            Loud("hotdog_hurt"); yield return Still(.35f); Me.Wound(9999f, Me.Middle, Vector3.zero, PitPain.Fall, -1, 0f);
        }
        IEnumerator Tail() { float yaw = Me.Yaw; for (float t = 0f; t < 1.1f; t += Dt) { yaw += 760f * Dt; Me.FaceNow(yaw); Me.Go(Quaternion.Euler(0, yaw, 0) * Vector3.forward * 1.6f); yield return null; } yield return Still(.5f); }
        PitShot Toy() { foreach (var s in Run.Shots.Live) if (s.Friendly && !s.Gone && s.Age < 2.5f && (s.Kind.Id == "cleaver" || s.Kind.Id == "shirt" || s.Kind.Id == "record") && Vector3.Distance(s.At, Me.Pos) < 8f && Vector3.Distance(s.At, s.Thrower.Chest) > 2f) return s; return null; }
        IEnumerator Fetch(PitShot s) { for (float t = 0f; t < 1.7f && !s.Gone && PitNav.Flat(s.At - Me.Pos).magnitude > .5f; t += Dt) { Me.Walk(Run.OnFloor(s.At), 1.1f); yield return null; } yield return Do("taunt", 1.3f); yield return Still(.4f); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { last = pain; headed = Near(at, "head", .3f); return amount; }
        internal override void Frame(float dt) { if (Me.Variant == 1) Wear(true, "half_"); /* the blue light of the locker turns an orange dog gray: he keeps his own colors, like the sausages he hangs among */ var l = Me.Rig.Light; Me.Rig.Tint = new Color(Lift(.95f, l.r), Lift(.78f, l.g), Lift(.7f, l.b)); }
        static float Lift(float want, float have) { return Mathf.Clamp(want / Mathf.Max(.05f, have), 1f, 3.5f); }
        internal override void Fell(Vector3 push) { if (Me.Variant == 1 && Me.Model.Has("half_die")) Me.Rig.Play("half_die", 1f, true); along = PitNav.Flat(push).sqrMagnitude > .01f && Mathf.Abs(Vector3.Dot(PitNav.Flat(push).normalized, Me.Front)) > .8f; }
        internal override void Died(int by) { if (!Run.Host || half || last != PitPain.Cut || along || headed || Me.Fire > 0f) return; Loud("hotdog_split"); for (int i = 0; i < 2; i++) { var way = Me.Front * (i == 0 ? .45f : -.45f); Run.Spawn("hotdog", Stand(Me.Pos + way, 1f), Me.Yaw + 180f * i, i == 1 && Me.Model.Has("rear_move") ? 3 : 1, Me.Room, .3f); } }
    }

    /// <summary>ICE SCREAM: glides through walls and shelves, thin as mist, spits slow frozen scoops and howls when it is near. The question: when is it really there? Hit it while it howls, mouth open. Fire melts it at once. Variant 1 comes out of the wall it stands in.</summary>
    internal sealed class IceScream : Cook
    {
        const float Mist = .7f, Heat = 5f, Low = .45f; bool melted;
        internal override float Shy { get { return 4.6f; } } 
        internal override void Setup() { Me.Flying = true; Me.Heft = .7f; On("do_scoop", Dish.Scoop, "mouth"); On("do_howl", new PitBlow { Damage = 10f, Reach = 4.1f, Arc = 34f, Push = 4f, Pain = PitPain.Ice, Stoppable = false, Then = b => b.Slow(2f, .5f), Sound = "icescream_do_howl" }); Stagger = .45f; ReelSeconds = 1.6f; Guts = PitBit.Puff; GutsInk = new Color(1f, .8f, .85f); GutsCount = 10; }
        internal override float Taste(PitShotKind kind) { return kind == Dish.Scoop ? .4f : 1f; }
        protected override IEnumerator Enter() { if (Me.Variant != 1) { yield return base.Enter(); yield break; } Me.Act("phase", 1f, true); yield return Glide(Me.Pos + Me.Front * 2.2f, 1.1f, true); Me.Rest(); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Safe | PitMood.Stunned, false); Drives = false; int scoops = 1 + Pick(2); for (int i = 0; i < scoops; i++)
            {
                yield return Away(Rnd(4.4f, 6.2f)); yield return Claim(false, 5.2f, 2.5f); if (Turn && T != null) { yield return Tell("tell_scoop"); yield return Do("do_scoop", 1f, T != null ? T.Chest : Me.Aim); } Free(); yield return Hover(5f, Low, Rnd(.5f, .9f), .5f);
            }
            yield return Away(3.1f); yield return Claim(true, 3.2f, 2.5f); if (!Turn) yield break; Hold(PitMood.Open, true); yield return Tell("tell_howl", false); yield return Do("do_howl"); Free(); for (float t = 0f; t < 2f; t += Dt) { Me.Go(new Vector3(0, (Run.OnFloor(Me.Pos).y + .1f - Me.Pos.y) * 2f, 0)); yield return null; } Hold(PitMood.Open, false);
        }
        /// <summary>Thin as mist to another place round the target, straight through whatever is in between.</summary>
        IEnumerator Away(float far)
        {
            Vector3 to = Me.Pos; for (int i = 0; i < 8; i++) { var p = Goal + Quaternion.Euler(0, Rnd(0f, 360f), 0) * Vector3.forward * far; int n = Run.Floor.Nav.Node(p, 1.5f); if (n < 0 || !Run.Floor.Clear(Run.Floor.Nav.Place(n) + Vector3.up, T != null ? T.Chest : p + Vector3.up) || Run.Floor.Nav.RoomAt(p) != Me.Room && Me.Room >= 0) continue; to = Run.Floor.Nav.Place(n) + Vector3.up * Low; if (Vector3.Distance(to, Me.Pos) < 7f) break; }
            Me.Act("phase", 1f, true); yield return Glide(to, Mathf.Clamp(Vector3.Distance(to, Me.Pos) / 5.5f, .5f, 1.5f), true); Me.Rest();
        }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return pain == PitPain.Fire ? Heat : Me.Is(PitMood.Open | PitMood.Stunned) ? 1.25f : Mist; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { melted = pain == PitPain.Fire; return amount; }
        internal override void Fell(Vector3 push) { if (Me.Fire > 0f || melted) Me.Rig.Play("melt", 1f, true); else Run.Hazards.Pool(PitPatchKind.Ice, Me.Pos, .9f, 5f); }
    }

    /// <summary>COLD SNAP: a fridge that walks. Shut, it hardly feels anything. The question: will you stand in the wind? Its door opens for cold and for cubes, and then the lamp inside is bare. Below a third the door no longer shuts well. Variant 1 waits among honest fridges until somebody wakes it.</summary>
    internal sealed class ColdSnap : Cook
    {
        const float Shut = .3f, Steel = .12f, Wind = 2.6f, Far_ = 11.5f, Half = 27f, Bite = 4f; internal bool Called; float tick, puff; int turn; bool hinge;
        internal override string[] Brood { get { return new[] { "icecube" }; } }
        internal override float Shy { get { return 4.5f; } } internal override bool Worth { get { return base.Worth && Me.Is(PitMood.Open | PitMood.Stunned); } }
        internal override void Setup()
        {
            On("do_slam", new PitBlow { Damage = 19f, Reach = 3f, Arc = 55f, Push = 7f, Stoppable = false, Sound = "coldsnap_do_slam" }); On("do_slam", "strike", () => { Run.Hazards.Pool(PitPatchKind.Ice, Me.Pos + Me.Front * 1.9f, 1.3f, 6f); Run.Shake(Me.Pos, .7f); }); On("do_cubes", "fire", Cube); Me.Heft = 9f; Me.TurnRate = 130f; Stagger = .3f; ReelSeconds = 2.4f; Guts = PitBit.Puff; GutsInk = new Color(.7f, .95f, 1f); GutsCount = 26;
        }
        int cubes; void Cube() { if (!Run.Host || Mates("icecube") >= 4) return; float a = (cubes++ % 3 - 1) * 42f; Run.Spawn("icecube", Stand(Me.Pos + Quaternion.Euler(0, Me.Yaw + a, 0) * Vector3.forward * 1.5f, 1.5f), Me.Yaw + a, 0, Me.Room); }
        protected override IEnumerator Enter() { if (Me.Variant != 1) { yield return base.Enter(); yield break; } Hold(PitMood.Safe, true); Drives = true; if (Me.Model.Has("sleep")) Me.Act("sleep", 1f, true); while (!Called) yield return null; Drives = false; Me.Rest(); yield return Do("taunt"); Hold(PitMood.Safe, false); }
        protected override IEnumerator Turns()
        {
            Hold(PitMood.Open | PitMood.Safe | PitMood.Stunned, false); Me.Rest(); hinge = Me.Share < .35f; if (Far < 3.2f) { yield return Tell("tell_slam", false); yield return Do("do_slam"); yield return Still(Rnd(.7f, 1.1f)); if (Far < 3f && Chance(.4f)) yield break; }
            yield return Approach(turn == 0 ? 6.5f : 3.6f, Rnd(2f, 3.4f), Far > 7f ? 1.5f : 1f); if (T == null) yield break; turn++;
            if (turn % 2 == 1 || Mates("icecube") >= 3) { yield return Tell("tell_gust", false); Hold(PitMood.Open, true); Me.Act("do_gust", .4f, true); for (float t = 0f; t < Wind; t += Dt) { if (T != null) Me.Face(T.Feet); yield return null; } }
            else { yield return Tell("tell_cubes", false); Hold(PitMood.Open, true); yield return Do("do_cubes"); }
            Me.Act("opened", 1f, true); yield return Still(hinge ? 2.4f : 1.6f); Me.Rest(); Hold(PitMood.Open, false); yield return Still(.4f);
        }
        internal override void Frame(float dt)
        {
            if (Me.Dead || Me.Rig.Action != "do_gust") return; Vector3 from = Me.Middle, way = Me.Front; tick -= dt; bool bite = tick <= 0f; if (bite) tick = .7f;
            foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; var d = PitNav.Flat(b.Feet - Me.Pos); float far = d.magnitude; if (far > Far_ || far > 1f && Vector3.Angle(d, way) > Half || !Run.Floor.Clear(from, b.Chest)) continue; Blow(b, d.normalized * Mathf.Lerp(3.4f, 1.6f, far / Far_), dt); b.Slow(.3f, .7f); if (bite) b.Hurt(Bite, from, PitPain.Ice, Vector3.zero); }
            if (Run.Quiet || (puff += dt) < .05f) return; puff = 0f; var v = (way + Fx.Sphere() * .35f).normalized * 12.5f; Fx.Burst(PitBit.Puff, from + way * .5f, 1, .4f, .3f, .8f, new Color(.8f, .97f, 1f, .7f), 0f, v, 1f, 2.6f); Fx.Line(from + v * .12f, from + v * .24f, .05f, .2f, new Color(.9f, 1f, 1f, .7f));
        }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { Called = true; return amount; }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return (pain == PitPain.Fire ? 1.4f : 1f) * (Me.Is(PitMood.Open | PitMood.Stunned) ? Me.Rig.Action == "do_gust" && pain == PitPain.Shot ? .55f : 1f : pain == PitPain.Shot ? Steel : Shut); }
    }

    /// <summary>ICE CUBE: tiptoes up on small legs and lets itself slide at your feet. Kick it, or jump. Melts after a while. Variant 2 is a big block with something in it: it only sleeps.</summary>
    internal sealed class IceCube : Cook
    {
        const float Lasts = 15f; internal override float Shy { get { return 1.2f; } } bool block;
        internal override void Setup() { block = Me.Variant == 2; if (block) { Me.Scale = 3.1f; Rooted = Drives = true; Stagger = 0f; } Contact = new PitBlow { Damage = 5f, Radius = .16f, High = .3f, Push = 1.5f, Pain = PitPain.Ice }; Me.Heft = block ? 20f : .3f; Guts = PitBit.Spark; GutsInk = new Color(.75f, .97f, 1f); GutsCount = block ? 40 : 8; }
        protected override IEnumerator Turns()
        {
            if (block) { yield return null; yield break; } Hold(PitMood.Stunned, false); if (Me.Age > Lasts) { Me.Wound(99f, Me.Middle, Vector3.zero, PitPain.Fall, -1, 0f); yield return null; yield break; }
            yield return Approach(2.6f, 3f); yield return Claim(true, 2.8f, 1.5f); if (!Turn) yield break; yield return Tell("tell_leap"); Me.Act("do_leap", 1f, true); yield return Charge(7f, .75f, 0f, null, 1.4f); Me.Rest(); Free(); yield return Dazed(null, Rnd(.8f, 1.2f));
        }
        internal override void Fell(Vector3 push) { if (block) Run.Sound.Play("weak_ping", Me.Middle, 1f); }
    }
}
#endif
