#if UNITY_6000_0_OR_NEWER
using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Brains
{
    /// <summary>MISTER HUSH: nothing touches him while the room is silent. The question: what hurts a man who took the sound away? The answer: give it back. Every amplifier that wakes throws him on his knees with his hands over his ears; that is when you hit the head.</summary>
    internal sealed class Hush : DeadBrain
    {
        /// <summary>How many amplifiers play. The script counts them; -1: there are none here (test yard), then one wakes by itself now and then.</summary>
        internal int Amps = -1; internal float Mute; internal bool Kneels { get { return knees > 0f; } } float knees, alone; int turn; Action after; internal override float Shy { get { return 6f; } }
        internal override bool Worth { get { return !Me.Is(PitMood.Safe) && !Me.Is(PitMood.Hidden); } }
        /// <summary>One quarter of him for each amplifier.</summary>
        float Least { get { int a = Amps < 0 ? played : Amps; return a >= 4 ? 0f : 1f - a * .25f; } } int played;
        internal override void Setup()
        {
            On("do_shush", "strike", () => { Mute = 3f; Run.Hazards.Ring(Me.Pos, 6.4f, 9.5f, 6f, 4f, Color.white, PitPain.Noise); }); On("do_palm", new PitBlow { Damage = 12f, Reach = 4.4f, Arc = 48f, Low = 1.22f, High = 3.4f, Push = 8f, Stoppable = false }); On("do_foam", "strike", Foam); Contact = new PitBlow { Damage = 11f, Radius = .85f, Push = 6f, Stoppable = false }; On("do_glide", Contact, "none"); Stagger = 0f; Me.Heft = 9f; Me.TurnRate = 260f; Guts = PitBit.Fluff; GutsInk = new Color(.2f, .2f, .24f); GutsCount = 50; Linger = 1.2f;
        }
        /// <summary>Foam wedges shoot out of the floor, one after another, toward where you stood.</summary>
        void Foam() { var way = PitNav.Flat(Me.Aim - Me.Pos); way = way.sqrMagnitude > .1f ? way.normalized : Me.Front; int rows = Me.Share < .8f && Run.Level.Melee > 1 ? 3 : 1; /* three rows once he is angry: between them it is safe */ for (int k = 0; k < rows; k++) for (int i = 0; i < 7; i++) { var row = Quaternion.Euler(0, (k == 0 ? 0f : k == 1 ? 27f : -27f), 0) * way; var at = Run.OnFloor(Me.Pos + row * (1.8f + i * 1.75f) + Vector3.up); if (k > 0 && !Run.Floor.Clear(Me.Middle, at + Vector3.up * .8f)) break; Run.Hazards.Blast(at, 1.1f, .35f + .13f * i, 9f, 6f, new Color(.35f, .35f, .42f), PitPain.Bash, true, Wedge, "hush_foam"); } }
        void Wedge(Vector3 at) { if (!Run.Quiet) for (int i = 0; i < 3; i++) Fx.Line(at + Quaternion.Euler(0, i * 120f, 0) * Vector3.forward * .4f, at + Vector3.up * (1.5f + .3f * i), .7f, .35f, new Color(.16f, .16f, .2f), PitBit.Band); }
        /// <summary>The script: an amplifier plays.</summary>
        internal void Wake(int amps) { Amps = amps; if (!Me.Dead) Me.Rethink(Knees(amps >= 4 ? 8f : 7f)); }
        IEnumerator Knees(float seconds) { Hold(PitMood.Safe, false); Hold(PitMood.Air, false); Hold(PitMood.Open, true); knees = seconds; Me.Act("kneel", 1f, true); if (!Run.Quiet) Me.Say("_kneel"); while (knees > 0f) { knees -= Dt; if (Spent) knees = Mathf.Min(knees, .8f); yield return null; } Hold(PitMood.Open, false); Me.Rest(); yield return Strike("shush", false); }
        bool Spent { get { return Run.Host && Least > 0f && Me.Share <= Least + .004f; } }
        protected override IEnumerator Life()
        {
            Hold(PitMood.Open, false); Hold(PitMood.Safe, Spent); if (T == null) { yield return .3f; yield break; } if (Amps < 0 && Spent && (alone += 1f) > 3f) { alone = 0f; played++; yield return Knees(7f); yield break; }
            int most = Amps < 0 ? played : Amps; float calm = (most == 0 ? 1.7f : most == 1 ? 1.35f : most == 2 ? 1.05f : .8f) * Mathf.Max(.85f, Run.Level.Tell); int next = turn++ % 4; if (next == 3 && Far > 7f) next = 2;
            if (next == 0) { yield return Slide(3.4f); yield return Strike("palm", false); if (most >= 2 && Far < 5f) yield return Strike("palm", false, 1.15f); }
            else if (next == 1) { yield return Away(6f); yield return Strike("foam", false); if (most >= 3) yield return Strike("foam", false, 1.1f); }
            else if (next == 2) { yield return Glide(); if (most >= 1 && Far > 3f) yield return Glide(); }
            else { yield return Slide(5f); yield return Strike("shush", false); }
            yield return Rest(calm * Rnd(.8f, 1.2f)); if (Amps < 0) alone += .5f;
        }
        /// <summary>He does not walk. He is simply nearer.</summary>
        IEnumerator Slide(float near) { for (float t = 0f; t < 3f && T != null && Far > near; t += Dt) { Me.Walk(Goal, 1.25f); yield return null; } }
        IEnumerator Away(float far) { yield return BackOff(far, 1.2f, 1f); }
        IEnumerator Glide() { if (T == null) yield break; yield return Tell("tell_glide", false); yield return Charge(12.5f, 1.1f, 0f, "do_glide", 3.2f); yield return Still(.35f); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { return Me.Is(PitMood.Safe) || Spent ? 0f : Me.Is(PitMood.Open) ? 1f : .4f; }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { float room = Me.Hp - Me.Most * Least; if (Least <= 0f) return amount; if (room <= 0f) return 0f; return Mathf.Min(amount, room); }
        internal override void Frame(float dt)
        {
            KeepIn(); Mute = Mathf.Max(0f, Mute - dt); if (Run.Quiet) return; if (Doing("tell_glide")) { if ((trail += dt) > .3f) { trail = 0f; Fx.Lane(Run.OnFloor(Me.Pos), Me.Yaw, 1.8f, 9f, .32f, new Color(1f, .25f, .15f)); } } else trail = 1f; if (Me.Is(PitMood.Hot) && (ghost += dt) > .05f) { ghost = 0f; Fx.Pop(PitBit.Puff, Me.Middle, 1.6f, .6f, .3f, new Color(.06f, .06f, .08f, .7f)); } Me.Rig.Glow = Me.Is(PitMood.Safe) ? .5f : 1.3f;
        }
        float trail, ghost;
    }

    /// <summary>THE BIG HUSH: twenty-five meters of him, out through the roof. No question any more: you have your jetpack, your weapons and the whole song. He fights in time with it, he opens his mouth in the solo, and he falls on the last chord.
    /// Since 0.5.0 nowhere is out of his reach (playtest of Dec 24: whoever flew lost 16 health in the whole fight). His arm comes round at the height you fly at, he claps where you are going to be, the beam keeps up with a jetpack, and out of the open mouth come records that turn after you. Every one of them is shown first and can be got away from: up or down, another way, a sharp turn, a blade.</summary>
    internal sealed class BigHush : DeadBrain, IAirFoe
    {
        internal const float Verse = 12f, Chorus = 36f, Riff = 60f, Verse2 = 66f, Chorus2 = 78f, Bridge = 90f, Build = 102f, Last = 114f, Outro = 138f; const float Inner = 9f, Outer = 25f, Half = 62f, SweepTime = 1.5f, Arm = .55f, Beat0 = .375f;
        /// <summary>In the air: from here on somebody flies (above the roof), how far out the air he pushes still hits, half the height of it, how long a clap takes to go off and how wide it is.</summary>
        const float Up = 2.4f, Wide = 52f, Slab = 1.25f, Fuse = .8f, FuseAir = .95f, ClapRoof = 2.8f, ClapAir = 3.3f;
        internal static readonly PitShotKind Stolen = new PitShotKind("stolenrecord") { Prop = "record", Size = 4.5f, Speed = 13f, Homing = 62f, Radius = .5f, Damage = 13f, Push = 4f, Life = 6.5f, Spin = 900f, Tumble = false, Ink = DeadShots.Violet, Pain = PitPain.Noise, Sound = "shot_wall" };
        /// <summary>Seconds into the song; the script gives it on every machine. None: his own clock.</summary>
        internal Func<float> Song; internal float Now { get { return Song != null ? Song() : Me.Age; } } internal float Deck = float.NaN; internal override float Shy { get { return 12f; } } internal bool Swallows { get { return Doing("do_swallow"); } }
        struct Sweep { public bool On, Air; public float Age, Yaw, Side, Y; public int Hit; } Sweep sweep; float burn, beamYaw, beamPitch, draw; bool beams; readonly Action<PitFx> show; internal BigHush() { show = Show; }
        internal override void Setup()
        {
            Rooted = true; Stagger = 0f; Fireproof = true; Me.Heft = 99f; Me.TurnRate = 38f; Linger = 6f; GutsCount = 60; Guts = PitBit.Fluff; GutsInk = new Color(.2f, .2f, .26f); On("do_swipeL", "strike", () => Swipe(-1f)); On("do_swipeR", "strike", () => Swipe(1f)); On("do_clap", "strike", () => Clap(Me.Aim)); On("do_swallow", "strike", Spit); On("do_beam", "strike", () => { }); if (!Run.Quiet) Run.Fx.Extra += show;
        }
        internal override void Gone() { if (!Run.Quiet) Run.Fx.Extra -= show; }
        float Roof { get { return float.IsNaN(Deck) ? Run.OnFloor(Goal + Vector3.up).y : Deck; } } bool Flies(Vector3 feet) { return feet.y - Roof > Up; }
        /// <summary>The arm always comes across the roof. Whoever is up in the air has it at his own height as well: get higher or lower.</summary>
        void Swipe(float side) { var d = PitNav.Flat(Me.Aim - Me.Pos); sweep = new Sweep { On = true, Yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, Side = side, Air = Flies(Me.Aim), Y = Me.Aim.y + .9f }; if (!Run.Quiet) Run.Shake(Me.Aim, .8f); }
        float ArmYaw { get { return sweep.Yaw + sweep.Side * Mathf.Lerp(-Half, Half, sweep.Age / SweepTime); } }
        void Clap(Vector3 at) { bool air = Flies(at); float r = air ? ClapAir : ClapRoof; if (air) Run.Hazards.Burst(at, r, FuseAir, 15f, 7f, PitPain.Noise, DeadShots.Violet, "bighush_do_clap"); else Run.Hazards.Blast(at, r, Fuse, 15f, 7f, DeadShots.Violet, PitPain.Noise, true, null, "bighush_do_clap"); }
        /// <summary>Everything he ever took: out of the open mouth, to both sides, and then they turn after you. A pan, a blade or an umbrella stops one.</summary>
        void Spit()
        {
            var mouth = Mouth; int n = Run.Level.Melee + (Now > Last ? 1 : 0), all = Run.Bodies.Count; for (int i = 0; i < n; i++) { int who = Me.Target; for (int k = 0; k < i && all > 1; k++) { int next = who; for (int q = 1; q <= all; q++) { next = (who + q) % all; if (Run.Bodies[next].Standing) break; } who = next; } var to = (who >= 0 && who < all ? Run.Bodies[who].Chest : Me.Aim) - mouth; float a = n < 2 ? 0f : Mathf.Lerp(-34f, 34f, i / (n - 1f)); Run.Shots.Fire(Stolen, mouth, Quaternion.Euler(0, a, 0) * (to.normalized + Vector3.up * .25f).normalized * Stolen.Speed, Me, who); }
            if (!Run.Quiet) { Fx.Pop(PitBit.Star, mouth, 1f, 5f, .25f, DeadShots.Violet); Run.Sound.Play("bighush_do_swallow", mouth, 1f); }
        }
        /// <summary>What his health should be by now, so the fight ends with the song whoever plays it.</summary>
        float Line { get { return Should(Now); } } internal static float Should(float now) { return Mathf.Clamp01(1f - (now - Verse * .5f) / (Outro - 2f - Verse * .5f)); }
        internal override float Factor(int shape, PitPain pain, PitBody by) { float off = Me.Share - Line; return Now > Outro - 1f ? 6f : (Me.Is(PitMood.Open) ? 1.5f : 1f) * (off > 0f ? 1f + off * 14f : Mathf.Max(.12f, 1f + off * 9f)); }
        internal override float Taken(float amount, PitPain pain, int by, Vector3 at) { return Now < Outro - .5f ? Mathf.Min(amount, Mathf.Max(0f, Me.Hp - Me.Most * .01f)) : amount; }
        protected override IEnumerator Enter() { yield return Do("spawn"); }
        IEnumerator On4() { float beat = Now / Beat0, next = (Mathf.Floor(beat / 4f) + 1f) * 4f * Beat0; for (float t = 0f; t < 1.7f && Now < next; t += Dt) { Look(); yield return null; } }
        void Look() { if (T != null) Me.Face(T.Feet); }
        /// <summary>Breath between two blows: long in the first verse, hardly any in the last chorus.</summary>
        float Breath { get { float now = Now; return (now > Last ? .4f : now > Verse2 ? .8f : now > Chorus ? 1.1f : 1.6f) * Mathf.Max(.7f, Run.Level.Tell); } }
        protected override IEnumerator Life()
        {
            float now = Now; if (now >= Outro) { Hold(PitMood.Open, true); Me.Act("open", 1f, true); for (float t = 0f; Now < Outro + 3.4f && t < 6f; t += Dt) yield return null; Run.Kill(Me, T != null ? T.Index : -1, Vector3.zero); yield break; }
            yield return On4(); now = Now; if (now < Verse - 3f || T == null) yield break;
            if (now >= Riff - .6f && now < Verse2 || now >= Chorus2 + 5f && now < Bridge || now >= Last + 9f && now < Outro - 2f || now >= Chorus + 11f && now < Chorus + 19f) { yield return Swallow(now < Verse2 && now >= Riff - .6f ? Verse2 - now : 5.2f); yield return Look2(.5f); yield break; }
            if (now >= Bridge && now < Build) { yield return Clapping(3, .75f); yield return Look2(1.2f); yield break; }
            if (now >= Build && now < Last) { yield return Clapping(5, .5f); yield return Look2(.9f); yield break; }
            // Too far out for his arm: then the clap and the beam.
            bool out_ = PitNav.Flat(T.Feet - Me.Pos).magnitude > (Flies(T.Feet) ? Wide : Outer) - 1f; int pick = turn++ % (now > Chorus ? 4 : 3); if (pick == 3 || pick == 2 && out_ && now > Chorus) yield return Beam(); else if (pick == 1 || out_) yield return Clapping(now > Verse2 ? 3 : 2, .7f); else yield return Sway(pick == 0); yield return Look2(Breath);
        }
        /// <summary>Whoever falls again and again in this song gets longer pauses: 1 is the fight as it is meant (the floor sets it, on the host, which leads the fight).</summary>
        internal float Ease = 1f;
        int turn; IEnumerator Look2(float seconds) { for (float t = 0f; t < seconds * Ease; t += Dt) { Look(); yield return null; } }
        IEnumerator Sway(bool left) { string s = left ? "swipeL" : "swipeR"; yield return Tell("tell_" + s, false); yield return Do("do_" + s, 1f, T != null ? T.Feet : Me.Aim); yield return Still(SweepTime * .6f); }
        /// <summary>One where you will be if you go on like this, one where you are.</summary>
        IEnumerator Clapping(int count, float apart)
        {
            yield return Tell("tell_clap", false); for (int i = 0; i < count && T != null; i++) { bool air = Flies(T.Feet); var v = air ? Vector3.ClampMagnitude(T.Velocity, 14f) : PitNav.Flat(T.Velocity); var at = T.Feet + Vector3.up * (air ? .9f : .5f) + v * (i % 2 == 0 ? (air ? FuseAir + .16f : .5f) * Mathf.Lerp(.55f, 1f, Run.Level.Lead) : .1f); if (at.y < Roof + .5f) at.y = Roof + .5f; Me.Act("do_clap", 1f, false, at); for (float t = 0f; t < apart * Ease; t += Dt) { Look(); yield return null; } if (Players2 > 1) Me.Target = Run.Choose(Me); }
        }
        int Players2 { get { return Run.Players; } }
        IEnumerator Swallow(float seconds) { yield return Tell("tell_swallow", false); Hold(PitMood.Open, true); for (float t = 0f, spit = 0f; t < seconds; t += Dt) { Look(); if (t >= spit && seconds - t > 1f || !Doing("do_swallow")) { spit = t + 2.4f * Mathf.Max(.8f, Run.Level.Tell) * Ease; if (Players2 > 1) Me.Target = Run.Choose(Me); Me.Act("do_swallow", .15f, true, T != null ? T.Chest : Me.Aim); } yield return null; } Me.Rest(); Hold(PitMood.Open, false); }
        IEnumerator Beam() { yield return Tell("tell_beam", false); Me.Act("do_beam", .22f, true, T != null ? T.Chest : Me.Aim); for (float t = 0f; t < 3f; t += Dt) { Look(); yield return null; } Me.Rest(); }
        Vector3 Mouth { get { return Me.Rig.Point("mouth"); } }
        internal override void Frame(float dt)
        {
            if (Me.Dead) { sweep.On = false; beams = false; return; }
            if (sweep.On)
            {
                float before = ArmYaw; sweep.Age += dt; float yaw = ArmYaw; if (sweep.Age > SweepTime) sweep.On = false; foreach (var b in Run.Bodies)
                {
                    if (!b.Owned || !b.Standing || (sweep.Hit & 1 << b.Index) != 0) continue; bool air = sweep.Air && Flies(b.Feet); var d = PitNav.Flat(b.Feet - Me.Pos); float far = d.magnitude; if (far < (air ? 2.5f : Inner - 3f) || far > (air ? Wide : Outer)) continue; float at = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg; if (Mathf.DeltaAngle(before, at) * sweep.Side < -4f || Mathf.DeltaAngle(yaw, at) * sweep.Side > 4f) continue; sweep.Hit |= 1 << b.Index;
                    if (air ? b.Feet.y > sweep.Y + Slab || b.Head.y < sweep.Y - Slab : b.Feet.y - Roof > Arm) { if (!air || Mathf.Abs(b.Chest.y - sweep.Y) < 6f) Run.Dodged(b); continue; } b.Hurt(14f, Me.Pos + d.normalized * (far - 1f), PitPain.Bash, (Quaternion.Euler(0, 90f * sweep.Side, 0) * d.normalized + Vector3.up * .8f) * 9f);
                }
                if (!Run.Quiet && (draw += dt) > .03f) { draw = 0f; var way = Quaternion.Euler(0, yaw, 0) * Vector3.forward; Fx.Dust(Me.Pos + PitNav.Flat(way) * Fx.R(12f, 23f) + Vector3.up * (Roof - Me.Pos.y), 1.4f, new Color(.5f, .45f, .7f, .7f)); if (sweep.Air) Fx.Burst(PitBit.Puff, Me.Pos + PitNav.Flat(way) * Fx.R(14f, 40f) + Vector3.up * (sweep.Y - Me.Pos.y), 2, 2f, 1.3f, .5f, new Color(.62f, .45f, 1f, .6f), 0f); }
            }
            bool on = Doing("do_beam"); if (on)
            {
                // On the roof it crawls after you. After somebody who flies it comes as fast as a jetpack at the edge of the roof: turn back, dive, or lose it.
                var who = Me.Target >= 0 && Me.Target < Run.Bodies.Count ? Run.Bodies[Me.Target] : null; bool air = who != null && Flies(who.Feet); var to = who != null ? who.Chest : Me.Aim; var d = to - Mouth; float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, pitch = Mathf.Atan2(d.y, PitNav.Flat(d).magnitude) * Mathf.Rad2Deg; if (!beams) { beamYaw = yaw - (air ? 22f : 14f); beamPitch = pitch; burn = 0f; } float quick = Mathf.Lerp(.75f, 1.15f, Run.Level.Lead); beamYaw = Mathf.MoveTowardsAngle(beamYaw, yaw, (air ? 27f : 12f) * quick * dt); beamPitch = Mathf.MoveTowards(beamPitch, pitch, (air ? 19f : 9f) * quick * dt); burn -= dt; var a = Mouth; var way = Quaternion.Euler(-beamPitch, beamYaw, 0) * Vector3.forward;
                if (burn <= 0f) foreach (var b in Run.Bodies) { if (!b.Owned || !b.Standing) continue; Vector3 at; if (b.Miss(a, a + way * Long, out at) > .95f + PitBody.Thick) continue; burn = .6f; b.Hurt(7f, a, PitPain.Noise, way * 3f); }
            }
            beams = on;
            // He breathes in the whole night: it pulls a little.
            if (Swallows) foreach (var b in Run.Bodies) if (b is PitSelf && b.Standing && (pull += dt) > .2f) { pull = 0f; SpeedModifierBus.RaiseVelocityImpulse((Mouth - b.Chest).normalized, .45f); }
        }
        /// <summary>For simulated players who fly: what they could see coming, and which way it goes past. Null: nothing.</summary>
        public object Threat(PitBody b, Vector3 going, out Vector3 away)
        {
            away = Vector3.zero;
            if (beams) { var way = Quaternion.Euler(-beamPitch, beamYaw, 0) * Vector3.forward; var d = b.Chest - Mouth; var off = d - Vector3.Project(d, way); if (off.magnitude < 5f) { away = (off.normalized + Vector3.up * .4f).normalized; return "beam"; } }
            if (Flies(b.Feet) && (sweep.On && sweep.Air || Doing("do_swipeL") || Doing("do_swipeR"))) { float y = sweep.On ? sweep.Y : Me.Aim.y + .9f; if (Mathf.Abs(b.Chest.y - y) < 2.8f) { away = b.Chest.y < y && b.Feet.y - Roof > 5f ? Vector3.down : Vector3.up; return "sweep"; } } return null;
        }
        const float Long = 90f; float pull; internal override float Due(PitBody b, out bool low)
        {
            low = true; if (!sweep.On || (sweep.Hit & 1 << b.Index) != 0 || Flies(b.Feet)) return 99f; var d = PitNav.Flat(b.Feet - Me.Pos); float at = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, left = Mathf.DeltaAngle(ArmYaw, at) * sweep.Side; return left < 0f || left > 130f ? 99f : left / (2f * Half / SweepTime);
        }
        static readonly Color Purple = new Color(.62f, .4f, 1f), Hot = new Color(1f, .3f, .25f);
        void Show(PitFx fx)
        {
            if (Me.Dead) return; if (sweep.On) { Blade(fx, Roof, 1.5f, Inner, Outer); if (sweep.Air) Blade(fx, sweep.Y - Slab, 2f * Slab, Inner - 3f, Wide); }
            // While he draws back his arm you see the slice of air he is going to hit: at your height, and it follows you until he strikes.
            else if (Doing("tell_swipeL") || Doing("tell_swipeR"))
            {
                var who = Me.Target >= 0 && Me.Target < Run.Bodies.Count ? Run.Bodies[Me.Target] : null; if (who != null && Flies(who.Feet)) { var d = PitNav.Flat(who.Feet - Me.Pos); float yaw = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, y = who.Feet.y + .9f, glow = .10f + .10f * Mathf.Sin(Me.Age * 22f); var mid = new Vector3(Me.Pos.x, y, Me.Pos.z); Vector3 pa = Vector3.zero, pb = pa; for (int i = 0; i <= 14; i++) { var way = Quaternion.Euler(0, yaw + Mathf.Lerp(-Half, Half, i / 14f), 0) * Vector3.forward; Vector3 a = mid + way * 14f, b = mid + way * Wide; if (i > 0) { fx.Quad(pa, pb, b, a, PitBit.Streak, new Color(Hot.r, Hot.g, Hot.b, glow)); Edge(fx, pb, b, .16f, new Color(Hot.r, Hot.g, Hot.b, .75f)); Edge(fx, pa, a, .1f, new Color(Hot.r, Hot.g, Hot.b, .5f)); } pa = a; pb = b; } }
            }
            if (beams) { var a = Mouth; var way = Quaternion.Euler(-beamPitch, beamYaw, 0) * Vector3.forward; var side = Vector3.Cross(way, Run.Gaze * Vector3.forward).normalized * (.8f + .12f * Mathf.Sin(Me.Age * 50f)); fx.Quad(a - side, a + way * Long - side, a + way * Long + side, a + side, PitBit.Band, new Color(.35f, .15f, .7f, .7f)); side *= .45f; fx.Quad(a - side, a + way * Long - side, a + way * Long + side, a + side, PitBit.Band, new Color(.03f, .02f, .06f, .95f)); }
        }
        static void Edge(PitFx fx, Vector3 a, Vector3 b, float half, Color ink) { var up = Vector3.up * half; fx.Quad(a - up, a + up, b + up, b - up, PitBit.Band, ink); }
        void Blade(PitFx fx, float y, float high, float inner, float outer)
        {
            float fade = Mathf.Clamp01(Mathf.Min(sweep.Age * 6f, (SweepTime - sweep.Age) * 5f)); var way = Quaternion.Euler(0, ArmYaw, 0) * Vector3.forward; var at = new Vector3(Me.Pos.x, y, Me.Pos.z); var a = at + way * inner; var b = at + way * outer; var up = Vector3.up * high; fx.Quad(a + Vector3.up * .05f, a + up * .3f, b + up * .25f, b + Vector3.up * .05f, PitBit.Band, new Color(Purple.r, Purple.g, Purple.b, fade)); if (high > 2f) fx.Quad(a, a + up, b + up, b, PitBit.Streak, new Color(Purple.r, Purple.g, Purple.b, .7f * fade)); var back = Quaternion.Euler(0, ArmYaw - sweep.Side * 13f, 0) * Vector3.forward; fx.Quad(a, a + up * .5f, at + back * outer + up * .3f, at + back * inner, PitBit.Streak, new Color(Purple.r, Purple.g, Purple.b, .4f * fade));
        }
    }
}
#endif
