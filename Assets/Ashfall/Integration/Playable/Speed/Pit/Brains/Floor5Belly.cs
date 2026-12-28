#if UNITY_6000_0_OR_NEWER
using System.Collections;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>
    /// HUNGER PANG: a dinner gong on legs in the stomach of THE ANGLER. It hits itself, PANG, and a ring runs over the floor: jump. It keeps time with the big heart, four beats after it, so the two rings never come together.
    /// The question: do you let it ring? The answer: hit the gong first, while the drumstick is up. Then the ring rattles inside it, and it stands there with crossed eyes.
    /// </summary>
    internal sealed class HungerPang : SkyBrain
    {
        const float Enough = 14f, Near = 5.6f; static readonly Color Gold = new Color(1f, .74f, .2f); float felt; bool rung; int pangs; internal int Rung; internal override float Shy { get { return 4.6f; } }
        internal override void Setup() { Stagger = 0f; ReelSeconds = 2.8f; Me.Heft = 2.6f; Me.TurnRate = 200f; Guts = PitBit.Star; GutsInk = Gold; GutsCount = 18; On("do_gong", "strike", Pang); }
        bool Raised { get { return Doing("tell_gong"); } }
        protected override IEnumerator Life()
        {
            if (T == null || !T.Standing) { yield return Still(.4f); yield break; } /* to somebody on the rim his ring stands taller (Tall): he need not climb */
            if (Far > Near + 1.2f || !SeesT) yield return Approach(Near, 6f, Far > 9f ? 1.9f : 1.3f); else if (Far < 3.4f) yield return BackOff(4.4f, 1.3f); if (T == null || Far > 9.5f) { yield return null; yield break; } /* out of his ring: come closer, do not waste it */
            felt = 0f; rung = false; double at = Off(1.25f); yield return Till(at, 1.25f); if (T == null || !T.Standing) yield break; Hold(PitMood.Hot, true); yield return StrikeOn("gong", at); Hold(PitMood.Hot, false); pangs++; yield return Circle(Near, Rnd(.6f, 1.2f), .8f); if (Chance(.3f)) yield return Do("taunt");
        }
        /// <summary>The middle between two beats of the big heart (every eighth): their rings and mine come in turns. While it cramps, every fourth.</summary>
        double Off(float away) { bool alone = true; foreach (var f in Run.Foes) if (f.Kind == "heart" && !f.Dead && !f.Is(PitMood.Safe)) alone = false; if (alone) return Next(4, away); double at = Next(8, away); return Until(at - 4.0) > away ? at - 4.0 : at + 4.0; }
        /// <summary>How high the ring stands: up to whoever is on the rim, if nobody is down here who could not jump over that.</summary>
        float Tall(Vector3 foot)
        {
            float low = 99f, up = 0f; foreach (var b in Run.Bodies) { if (!b.Standing || PitNav.Flat(b.Feet - foot).magnitude > 11f) continue; float lift = Run.OnFloor(b.Feet).y - foot.y; low = Mathf.Min(low, lift); up = Mathf.Max(up, lift); }
            return low > .3f && low < 90f && up < 2f ? (low + .3f) / .72f : .42f;
        }
        void Pang()
        {
            var foot = Me.Pos; Run.Hazards.Ring(foot, 5.6f, 11f, 9f, 3f, Gold, PitPain.Noise, Tall(foot)); if (Run.Quiet) return; Me.Say("_do"); var belly = Me.Rig.Point("boss"); Fx.Flat(PitBit.Ring, foot + Vector3.up * .04f, .5f, 3.4f, .4f, new Color(1f, .85f, .4f, .9f)); Fx.Pop(PitBit.Star, belly, .3f, 1.5f, .16f, Color.white); Fx.Pop(PitBit.Ring, belly, .3f, 2.4f, .4f, new Color(1f, .8f, .3f, .8f)); Fx.Burst(PitBit.Note, belly, 5, 3f, .16f, .8f, Gold, -1f); Run.Shake(foot, .3f);
        }
        /// <summary>Bronze: from in front most of it rings off, until the drumstick is up.</summary>
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Stunned) ? 1.6f : Raised ? 1.2f : pain == PitPain.Shot ? .6f : .8f; }
        /// <summary>Host: struck while the drumstick is up. One pellet is not enough, a slap is.</summary>
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Run.Host && Raised && !rung && !Me.Dead) { felt += pain == PitPain.Shot ? amount : amount * 2f; if (felt >= Enough) { rung = true; Rung++; Hold(PitMood.Hot, false); Me.Stun(ReelSeconds); } } return amount; }
        internal override void Began(string clip)
        {
            if (clip == "tell_gong") Me.Say("_tell"); if (clip != "stun" || Run.Quiet) return; Run.Sound.Play("hungerpang_do_gong", Me.Middle, .55f); Run.Sound.Play("hungerpang_hit", Me.Middle, 1f); var c = Me.Rig.Point("boss"); for (int i = 0; i < 3; i++) Fx.Pop(PitBit.Ring, c, .15f + .2f * i, 1.1f + .35f * i, .3f + .12f * i, Color.Lerp(Color.white, Gold, i * .4f)); Fx.Burst(PitBit.Star, c, 9, 3.4f, .14f, .7f, Color.white, 2f);
        }
        float swirl; internal override void Frame(float dt)
        {
            if (Me.Dead || Run.Quiet) return; if (Raised) Beacon(Me.Rig.Point("boss"), .20f, dt); /* the red star: hit here, now */
            if (Me.Is(PitMood.Stunned) && (swirl -= dt) <= 0f) { swirl = .22f; float a = Me.Age * 5f; Fx.Pop(PitBit.Swirl, Me.Pos + Vector3.up * (Me.Tall + .12f) + new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)) * .34f, .16f, .10f, .5f, Gold); }
        }
        internal override void Fell(Vector3 push) { if (Run.Quiet) return; Fx.Pop(PitBit.Ring, Me.Middle, .3f, 2.6f, .4f, Gold); Fx.Burst(PitBit.Note, Me.Middle, 8, 3.5f, .18f, 1f, Gold, -1f); }
    }

    /// <summary>
    /// BUTTERFLIES: seven of them with teeth on their wings, one foe. They hang in the air as a loose cloud, make one big mouth out of themselves, fly at you and snap.
    /// The question: do you have a hand free? The answer: swat them out of the air as they come (a hand, a blade, buckshot). Those that get through sit on a hand and nibble until you shake it. After both they reel about and are easy prey.
    /// With every seventh of their health one butterfly is gone, for all to see.
    /// </summary>
    internal sealed class Butterflies : SkyBrain
    {
        const int WordOn = 10, WordSwat = 12, All = 7; const float High = .72f, Middle_ = .62f; static readonly Color Teal = new Color(.35f, 1f, .82f), Lime = new Color(.78f, 1f, .23f); static readonly string[] Leaves = { "b5", "b3", "b6", "b1", "b4", "b2" };
        PitBody host; bool diving, off; float hurtIn, buzz, sent = -9f; int left = All; internal int Swats, Shakes, Bites; internal override float Shy { get { return 2.6f; } }
        internal override void Setup()
        {
            Me.Flying = true; Me.TurnRate = 420f; Stagger = 0f; ReelSeconds = 3f; Me.Heft = .5f; Linger = .1f; Guts = PitBit.Confetti; GutsInk = Teal; GutsCount = 16;
            On("do_bite", new PitBlow { Damage = 7f, Push = 0f, Point = "mouth", Radius = 1.1f, Pain = PitPain.Cut, Sound = "butterflies_do_bite", Then = Settle });
        }
        Vector3 Heart { get { return Me.Pos + Vector3.up * (Middle_ * Me.Scale); } }
        /// <summary>A big mouth in the air, drawn together as it snaps, and a small bunch while it sits on a hand: it never fills your eyes.</summary>
        float Wide { get { return Me.Rig.Action == "nibble" ? .34f : Doing("do_bite") ? .5f : Me.Is(PitMood.Hot) && !Doing("tell_bite") ? .72f : 1f; } }
        // ---- the host's story
        protected override IEnumerator Life()
        {
            diving = false; host = null; Drives = false; if (T == null || !T.Standing) { yield return Still(.3f); yield break; } yield return Hover(Few ? 3.6f : 4.4f, High, Rnd(1.1f, 2f), .85f);
            Turn = false; for (float t = 0f; t < 4f && !Turn && T != null; t += .3f) { Turn = SeesT && Run.Tokens.Take(Me, Me.Target, true); if (!Turn) yield return Hover(4.4f, High, .3f, .7f); } if (!Turn || T == null) { Free(); yield break; }
            if (Vector3.Distance(Heart, T.Chest) > 5f) yield return FlyTo(() => T == null ? Me.Pos : T.Feet + PitNav.Flat(Me.Pos - T.Feet).normalized * 3.8f + Vector3.up * High, .7f, 1.6f, 1.2f);
            hurtIn = 0f; yield return Tell("tell_bite", true, true, "mouth"); if (T == null) { Free(); yield break; }
            // The mouth comes: straight at the chest, a little slower than a ball that somebody throws to a child.
            diving = true; Hold(PitMood.Hot, true); Me.Say("_dive"); var way = (T.Chest - Heart).normalized; for (float t = 0f; t < 1.15f && T != null && Vector3.Distance(Heart, T.Chest) > 1.15f; t += Dt) { way = Vector3.RotateTowards(way, (T.Chest - Heart).normalized, 1.1f * Dt, 0f); Me.Go(way * 5.4f); Me.Face(Me.Pos + way); yield return null; }
            Me.Go(way * 1.5f); yield return Do("do_bite", 1f, T == null ? Me.Aim : T.Chest); diving = false; Hold(PitMood.Hot, false); Free(); var up = Me.Pos + PitNav.Flat(-way) * 2.6f + Vector3.up * .5f; yield return FlyTo(() => up, .5f, 1.1f, 1.1f);
        }
        void Settle(PitBody b) { Bites++; Run.Grab(b, new PitGrip { By = Me, Point = "mouth", Strength = 70f, Damage = 2f, Every = .75f, Most = 4.5f, Pain = PitPain.Cut }); if (b.Grip != null && b.Grip.By == Me) Send(WordOn, b); }
        void Send(int word, PitBody b) { if (Run.Host) Heard(word, b); else Run.Net?.Word(Me, word); }
        internal override void Heard(int word, PitBody from)
        {
            if (Me.Dead) return; if (word == WordOn) { host = from; Me.Rethink(Nibble(from)); } else if (word == PitRun.WordGripBroken && host != null) { Shakes++; Me.Rethink(Shaken(from ?? host)); } else if (word == WordSwat && host == null && !Me.Is(PitMood.Stunned)) { Swats++; Me.Rethink(Shaken(from)); }
        }
        IEnumerator Nibble(PitBody b) { diving = false; Drives = true; Me.Vel = Me.Want = Vector3.zero; Me.Act("nibble", 1f, true); for (float t = 0f; t < 4.6f && b.Standing && Me.Rig.Action == "nibble"; t += Dt) { Me.Pos = Seat(b) - Vector3.up * (Middle_ * Me.Scale); yield return null; } yield return Shaken(b); }
        /// <summary>Off the hand or out of the air: they tumble away in front of the one who did it and do not know where up is.</summary>
        IEnumerator Shaken(PitBody b) { host = null; diving = false; Drives = false; Hold(PitMood.Hot, false); Run.Tokens.Free(Me); Me.Rest(); Me.Set(PitMood.Stunned, true); var from = Me.Pos; var way = b == null ? -Me.Front : PitNav.Flat(b.Look).normalized; if (b != null && Vector3.Distance(Heart, b.Chest) > 1.6f) way = PitNav.Flat(Me.Pos - b.Feet).normalized; for (float t = 0f; t < ReelSeconds; t += Dt) { Me.Go(t < .55f ? way * 4f * (1f - t / .55f) : new Vector3(Mathf.Sin(t * 3f), -.1f, Mathf.Cos(t * 2.3f)) * .35f); yield return null; } Me.Set(PitMood.Stunned, false); }
        /// <summary>Where they sit: on the free hand, for friends and test players in front of the chest.</summary>
        Vector3 Seat(PitBody b) { var you = b as PitSelf; if (you != null && you.Hands[1 - you.Main].Tracked) return you.Hands[1 - you.Main].At; return b.Chest + b.Look * .42f + Vector3.down * .12f; }
        PitBody Bitten() { foreach (var b in Run.Bodies) if (b.Grip != null && b.Grip.By == Me) return b; return host; }
        // ---- every machine
        internal override float Factor(int shape, PitPain pain, PitBody by) { float k = Me.Is(PitMood.Stunned) ? 1.6f : 1f; return pain == PitPain.Shot ? k * .6f : k * 1.9f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { if (Run.Host && !Me.Dead && by >= 0 && by < Run.Bodies.Count && (diving || Doing("tell_bite")) && amount > 0f) { hurtIn += pain == PitPain.Shot ? amount : 99f; if (hurtIn > 26f) { hurtIn = 0f; Swats++; Me.Rethink(Shaken(Run.Bodies[by])); } } return amount; }
        internal override void Stopped(PitBody by) { Swats++; Me.Rethink(Shaken(by)); }
        internal override void Began(string clip) { if (Run.Quiet) return; if (clip == "stun") { Run.Sound.Play("butterflies_hit", Heart, 1f); Fx.Burst(PitBit.Star, Heart, 7, 3f, .1f, .5f, Lime, 2f); } }
        internal override void Frame(float dt)
        {
            if (Me.Dead) return; Found(dt); Me.Scale = Mathf.MoveTowards(Me.Scale, Wide, dt * (Wide < Me.Scale ? 3.2f : 1.4f)); int now = Mathf.Clamp(Mathf.CeilToInt(Me.Share * All - .02f), 1, All); while (left > now) { left--; string leaf = Leaves[All - 1 - left]; if (!Run.Quiet) { var at = Heart; int bone = System.Array.IndexOf(Me.Model.Bones, leaf); if (bone >= 0) at = Me.Rig.BoneMatrix(bone).GetColumn(3); Fx.Burst(PitBit.Confetti, at, 9, 2.4f, .09f, 1.1f, left % 2 == 0 ? Teal : Lime, 2.5f); Fx.Pop(PitBit.Puff, at, .1f, .5f, .25f, Teal); Run.Sound.Play("butterflies_hit", at, .8f); } Me.Rig.Hide(leaf); }
            var b = Me.Rig.Action == "nibble" ? Bitten() : null; if (b != null) { var seat = Seat(b); Me.Rig.Root.position = seat - Vector3.up * (Middle_ * Me.Scale); }
            foreach (var body in Run.Bodies)
            {
                var you = body as PitSelf; if (you == null || !you.Owned || !you.Standing) continue; bool mine = you.Grip != null && you.Grip.By == Me;
                if (mine) { int h = 1 - you.Main; float v = you.Hands[h].V.magnitude; if (v > 1f) Run.Struggle(you, (v - .8f) * 48f * dt); if ((buzz -= dt) < 0f) { buzz = .09f; PitSelf.Buzz(h, v > 1f ? .55f : .3f, .03f); } }
                else if (!Me.Is(PitMood.Stunned) && Run.Clock - sent > .5f && Me.Is(PitMood.Hot)) for (int i = 0; i < 2; i++) if (you.Hands[i].V.magnitude > 1.5f && Vector3.Distance(you.Hands[i].At, Heart) < .62f) { sent = Run.Clock; PitSelf.Buzz(i, .8f, .08f); if (!Run.Quiet) Fx.Hit(you.Hands[i].At, .5f, Lime); Send(WordSwat, you); break; }
            }
        }
        internal override void Fell(Vector3 push) { if (!Run.Quiet) Fx.Burst(PitBit.Confetti, Heart, 22, 3.4f, .1f, 1.4f, Lime, 2f); }
    }
}
#endif
