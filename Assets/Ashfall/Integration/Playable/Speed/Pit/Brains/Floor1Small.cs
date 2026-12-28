#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal static partial class PitBrains
    {
        static partial void Floor1(Dictionary<string, Func<PitBrain>> table)
        {
            table["oddsock"] = () => new Brains.OddSock(); table["binbelly"] = () => new Brains.BinBelly(); table["brollybat"] = () => new Brains.BrollyBat();
            table["lockjaw"] = () => new Brains.Lockjaw(); table["klepto"] = () => new Brains.Klepto(); table["boxershorts"] = () => new Brains.BoxerShorts(); table["cartblanche"] = () => new Brains.CartBlanche(); table["coatcheck"] = () => new Brains.CoatCheck();
            table["stompers"] = () => new Brains.Stompers(); table["moptop"] = () => new Brains.MopTop(); table["popstar"] = () => new Brains.PopStar(); table["jackrat"] = () => new Brains.JackRat(); table["bside"] = () => new Brains.BSide();
            table["sircuddles"] = () => new Brains.SirCuddles(); table["sucker"] = () => new Brains.Sucker(); table["baggageclaim"] = () => new Brains.BaggageClaim(); table["baggagecase"] = () => new Brains.BaggageCase(); PitSound.Like["mamahoard_tell"] = "mamahoard_tell_sweep"; PitSound.Like["mamahoard_do"] = "mamahoard_do_sweep"; table["mamahoard"] = () => new Brains.MamaHoard();
        }
    }
}

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>ODD SOCK: hops up, crouches, jumps at your face. The question: when do I punch? The answer: when it crouches or while it lies there. Variant 1 sleeps until somebody is near or hits it, variant 2 is thrown out of a dryer, variant 3 comes down the chute, variant 4 is a fan who jumps over the barrier and means well.</summary>
    internal sealed class OddSock : Floor1Brain
    {
        internal const float Pain = 6f; bool asleep; float snore; internal override bool Tumbles { get { return true; } }
        /// <summary>So high that it comes at the chest of whoever it means, standing or in a chair: a punch goes straight ahead, nobody bends down.</summary>
        float High { get { return T == null ? 1.1f : Mathf.Clamp((T.Chest.y - Me.Pos.y) * 1.08f, .95f, 1.5f); } }
        internal override void Setup() { Contact = new PitBlow { Damage = Pain, Radius = .33f, Push = 1.5f, Sound = "thump" }; Me.Heft = .4f; Stagger = .9f; Guts = PitBit.Fluff; GutsCount = 9; asleep = Me.Variant == 1; if (Me.Variant == 4) Contact.Damage = 2.5f; }
        protected override IEnumerator Enter()
        {
            if (Me.Variant == 2 || Me.Variant == 4) { Me.Set(PitMood.Hot, true); yield return Out(Along(Me.Yaw, 2.1f), .45f, .5f, "do_leap"); Me.Set(PitMood.Hot, false); yield return Still(.45f); yield break; }
            if (Me.Variant == 3) { Me.Set(PitMood.Air, true); yield return Rnd(0f, .5f); yield return Out(Run.OnFloor(Me.Pos), 0f, .75f, "do_leap"); if (!Run.Quiet) Fx.Dust(Me.Pos, .4f, Dusty); yield return Still(.5f); yield break; }
            if (!asleep) { yield return base.Enter(); yield break; }
            Me.Act(Me.Model.Has("sleep") ? "sleep" : "idle", 1f, true); float near = 0f, most = Me.Hp; for (float t = 0f; near < 3.2f && Me.Hp >= most; t += Dt) { bool any = false; foreach (var b in Run.Bodies) if (b.Standing && PitNav.Flat(b.Feet - Me.Pos).magnitude < 2.6f) any = true; near = any ? near + Dt : 0f; Me.Go(Vector3.zero); yield return null; } asleep = false; Me.Rest(); yield return Do("taunt");
        }
        protected override IEnumerator Life()
        {
            yield return Approach(2.6f, 5f, 1.1f); yield return Claim(true, 2.8f, 2f); if (!Turn) yield break; if (Far > 3.4f) yield return Approach(2.6f, 1.5f, 1.4f); yield return Tell("tell_leap");
            var to = T == null ? Me.Pos + Me.Front * 2.5f : Goal + PitNav.Flat(T.Velocity) * .3f + PitNav.Flat(Goal - Me.Pos).normalized * .5f; if (PitNav.Flat(to - Me.Pos).magnitude > 3.8f) to = Me.Pos + PitNav.Flat(to - Me.Pos).normalized * 3.8f; float high = High; yield return Leap(to, high, .4f + high * .16f, true, "do_leap"); Free(); yield return Still(Rnd(.55f, .8f)); yield return Circle(2.8f, Rnd(.3f, .9f), 1f);
        }
        internal override void Frame(float dt) { if (Run.Quiet || !In("sleep") || (snore += dt) < 1.6f) return; snore = 0f; Fx.Pop(PitBit.Note, Me.Middle + Vector3.up * .25f, .16f, .4f, 1.2f, new Color(.7f, .85f, 1f, .8f)); }
    }

    /// <summary>BIN BELLY: coughs three bottle caps in an arc, waddles, bumps whoever comes close. Bursts into two odd socks.</summary>
    internal sealed class BinBelly : PitBrain
    {
        static readonly PitShotKind Cap = new PitShotKind("cap") { Speed = 9.5f, Fall = 7f, Damage = 7f, Radius = .13f, Push = 1.2f, Ink = new Color(1f, .76f, .12f), Spin = 900f };
        internal override string[] Brood { get { return new[] { "oddsock" }; } } internal override float Shy { get { return 2f; } }
        internal override void Setup() { On("do_lob", Cap, "mouth"); On("do_belly", new PitBlow { Damage = 9f, Reach = 1.75f, Arc = 60f, Push = 6f }); Me.Heft = 1.2f; Guts = PitBit.Confetti; GutsCount = 18; }
        protected override IEnumerator Life()
        {
            if (Far < 2f) { yield return Claim(true, 2f, 1.2f); if (Turn && Far < 2.1f) yield return Strike("belly"); Free(); yield return Rest(Rnd(.5f, .9f)); yield break; }
            if (Far > 13f || !SeesT) { yield return Approach(11f, 4f); yield break; } yield return Claim(false, Mathf.Clamp(Far, 5f, 9f), 3f);
            if (Turn && SeesT) { yield return Tell("tell_lob"); yield return Do("do_lob", 1f, Ahead(9.5f, .8f)); } Free(); if (Chance(.35f)) yield return Approach(3f, 2.2f); else yield return Rest(Rnd(.6f, 1.2f));
        }
        internal override void Died(int by) { if (Me.Fire > 0f) return; for (int i = 0; i < 2; i++) { var way = Quaternion.Euler(0, Me.Yaw + 90f + 180f * i, 0) * Vector3.forward; Vector3 at = Me.Pos + way * .6f; if (!Run.Floor.Nav.Walkable(at)) at = Me.Pos; Bring("oddsock", at, Me.Yaw, i == 0 ? 0 : 5); /* 1 would be a sleeper */ } }
    }

    /// <summary>BROLLY BAT: sleeps under the ceiling, opens (nothing gets through the canopy), then folds and spears down. Hit it folded: in the dive, or low and tired after it.</summary>
    internal sealed class BrollyBat : PitBrain
    {
        internal const float Pain = 11f; internal override bool Roosts { get { return true; } } bool awake, shy; /// <summary>Before this age nobody below wakes it (the script holds back the other families).</summary>
        internal float Doze; internal bool Awake { get { return awake; } } internal override bool Dozes { get { return !awake; } } internal void Rouse() { Doze = 0f; awake = true; }
        internal override float Shy { get { return 3.5f; } } internal override bool Worth { get { return awake && !Me.Is(PitMood.Open) && base.Worth; } }
        internal override void Setup() { Me.Flying = true; Me.Heft = .5f; Contact = new PitBlow { Damage = Pain, Radius = .36f, Push = 3f }; Guts = PitBit.Streak; GutsCount = 8; Stagger = .6f; }
        /// <summary>Hangs until somebody walks below, hits it, or a neighbor wakes. Not at all when the script drops it in the air.</summary>
        protected override IEnumerator Enter()
        {
            RaycastHit roof; if (Me.Variant == 1 || !Physics.Raycast(Me.Pos, Vector3.up, out roof, 3f, Run.Floor.Mask)) { awake = true; yield return base.Enter(); yield break; }
            Me.Act("hang", 1f, true); float most = Me.Hp; for (float t = 0f; !awake; t += Dt) { bool may = Me.Age >= Doze; foreach (var b in Run.Bodies) if (may && b.Standing && PitNav.Flat(b.Feet - Me.Pos).magnitude < 4.2f && t > .6f) awake = true; if (Me.Hp < most) awake = true; bool loud = false; if (may && t > 1f) foreach (var f in Run.Foes) { var o = f.Brain as BrollyBat; loud |= o != null && o != this && o.awake && Vector3.Distance(f.Pos, Me.Pos) < 3.4f; } if (loud && !awake) { yield return Rnd(.2f, .7f); awake = true; } /* never wait inside the list: somebody may die meanwhile */ Me.Go(Vector3.zero); yield return null; }
            yield return Do("wake"); yield return FlyTo(() => Me.Pos + Vector3.down, .2f, .5f);
        }
        protected override IEnumerator Life()
        {
            yield return Hover(3.8f, 2.1f, Rnd(.5f, 1.2f), .9f); if (shy || Chance(.6f)) { shy = false; Hold(PitMood.Open, true); Me.Act("open", 1f, true); yield return Hover(3.2f, 1.9f, Rnd(1.2f, 2f), .5f); Hold(PitMood.Open, false); Me.Rest(); }
            yield return Claim(true, 3.8f, 3f); if (!Turn) yield break; yield return FlyTo(() => Goal + PitNav.Flat(Me.Pos - Goal).normalized * 3.4f + Vector3.up * 2f, .5f, 1.2f, 1.2f); yield return Tell("tell_swoop"); if (T == null) { Free(); yield break; }
            var from = Me.Pos; var way = (T.Chest + Vector3.up * .1f - from).normalized; Me.Act("do_swoop", 1f, true, T.Chest); Me.Set(PitMood.Hot, true); for (float t = 0f; t < .62f; t += Dt) { Me.Go((way + Vector3.up * Mathf.Max(0f, t - .4f) * 2.4f) * 9.5f); Me.Face(Me.Pos + way); if (Me.Bumped) { Me.Bumped = false; break; } yield return null; }
            Me.Set(PitMood.Hot, false); Me.Rest(); Free(); for (float t = 0f; t < 1.1f; t += Dt) { Me.Go(new Vector3(0, (Run.OnFloor(Me.Pos).y + 1f - Me.Pos.y) * 2f, 0)); if (T != null) Me.Face(T.Feet); yield return null; }
        }
        /// <summary>A hit from afar while it hovers: up goes the umbrella.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (awake && amount > 0f && pain == PitPain.Shot && !shy && !Me.Is(PitMood.Hot) && !Me.Is(PitMood.Open) && !Me.Is(PitMood.Stunned) && Far > 2.8f && Me.Rig.Action != "tell_swoop") { shy = true; Me.Rethink(null); } return amount; }
        internal override void Stopped(PitBody by) { Free(); Me.Set(PitMood.Hot, false); Me.Stun(1.6f); } // tangled in somebody else's umbrella
    }
}
#endif
