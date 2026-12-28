#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit.Tools
{
    /// <summary>What is thrown leaves the hand when whatever held it lets go: the trigger or the grip, whichever was squeezed.</summary>
    internal sealed class LetGo
    {
        bool first = true, trigger, grip, triggerIn, gripIn; // squeezed for a throw; squeezed at all
        internal void Forget() { first = true; }
        /// <summary>True in the moment of letting go. A squeeze that is older than the thing in the hand does not count.</summary>
        internal bool Step(PitHand h)
        {
            if (first) { first = trigger = grip = false; triggerIn = h.Trigger > .35f; gripIn = h.Grip > .35f; } if (!triggerIn && h.Trigger > .5f) triggerIn = trigger = true; if (!gripIn && h.Grip > .5f) gripIn = grip = true;
            bool go = false; if (triggerIn && h.Trigger < .35f) { go |= trigger; triggerIn = trigger = false; } if (gripIn && h.Grip < .35f) { go |= grip; gripIn = grip = false; } return go;
        }
        /// <summary>It is on its way: the other finger, a moment later, throws nothing.</summary>
        internal void Thrown() { trigger = grip = false; }
        /// <summary>Caught with a closed hand: letting go throws it again.</summary>
        internal void Caught(PitHand h) { first = false; trigger = triggerIn = h.Trigger > .35f; grip = gripIn = h.Grip > .35f; }
    }

    /// <summary>The air along a thing that is swung: one breath per stroke, soft for a slow one, another cue for a hard one.</summary>
    internal sealed class Swish
    {
        Vector3 was; bool had, low = true; float last = -9f; internal float Speed; internal void Forget() { had = false; Speed = 0f; low = true; }
        internal void Step(PitRun run, PitSelf me, Vector3 tip, float dt, float clock, string cue, string hard, float least, float full)
        {
            float s = had ? ((tip - was) / Mathf.Max(.001f, dt) - me.Velocity).magnitude : 0f; if (s > 45f) s = 0f; was = tip; had = true; Speed = Mathf.Lerp(Speed, s, 1f - Mathf.Exp(-45f * dt)); if (Speed < least * .6f) low = true;
            if (Speed < least || !low && clock - last < .45f || clock - last < .24f) return; low = false; last = clock; float k = Mathf.InverseLerp(least, full, Speed); run.Sound.Play(k > .55f ? hard : cue, tip, Mathf.Lerp(.3f, 1f, k));
        }
    }

    /// <summary>Two hands and nothing in them. Hold a hand closed or open, it does not matter: a fast hand is a punch.</summary>
    internal sealed class Fists : PitTool
    {
        readonly Dictionary<PitFoe, float> last = new Dictionary<PitFoe, float>(); readonly float[] whoosh = new float[2];
        protected override void Use(float dt)
        {
            for (int i = 0; i < 2; i++)
            {
                var h = Me.Hands[i]; if (!h.Tracked) continue; bool full = i == Hand && Bag.Held != null; float speed = h.V.magnitude, least = full ? 2.4f : 1.4f; if (speed < least) continue; if (speed > 3.2f && Clock - whoosh[i] > .35f) { whoosh[i] = Clock; Run.Sound.Play("fists_swing", h.At, .35f); }
                var knuckles = h.At + h.Forward * .06f; foreach (var f in Run.Foes) { if (!f.Targetable) continue; float t; if (last.TryGetValue(f, out t) && Clock - t < .22f || f.Gap(h.Was, knuckles) > .14f) continue; Vector3 at; int shape = f.ShapeOnWay(h.Was, knuckles, .1f, out at); if (Vector3.Distance(at, knuckles) > .2f && Vector3.Distance(at, h.At) > .2f) continue; last[f] = Clock; Me.Bare = true; Run.Strike(f, shape, Grade(speed, 1.4f, 5f, 18f, 30f), at, h.V.normalized, Me, 4.5f, PitPain.Bash, f.Model.Size < 1.4f ? .8f : .1f); Me.Bare = false; PitSelf.Buzz(i, .7f, .06f); break; }
            }
        }
    }

    /// <summary>LOST BROLLY: whack with it closed; hold the trigger and it opens and stops whatever comes from the front.</summary>
    internal sealed class Brolly : PitTool
    {
        internal bool Open; float canopy = 60f, torn; readonly Swish air = new Swish(); internal override string Label { get { return "BROLLY"; } } internal override string Detail { get { return "TRIGGER: OPEN"; } }
        protected override void Use(float dt)
        {
            bool want = H.Trigger > .4f && torn <= 0f; if (want != Open) { Open = want; Rig?.Play(want ? "open" : "shut", 1f, true); Run.Sound.Play(want ? "brolly_open" : "brolly_shut", At(0, .6f, 0), .8f); if (want) for (int i = 0, n = Run.Foes.Count; i < n && i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (f.Targetable && f.Model.Size < 1.5f && Vector3.Distance(f.Middle, At(0, .9f, 0)) < 1f) Run.Strike(f, -1, 6f, f.Middle, H.Up, Me, 9f); } }
            torn = Mathf.Max(0f, torn - dt); if (!Open) canopy = Mathf.Min(60f, canopy + dt * 14f); if (!Open && Sweep(At(0, .12f, 0), At(0, .92f, 0), .1f, 2.6f, s => Grade(s, 2.6f, 9f, 26f, 48f), 6f) > 0) Run.Sound.Play("brolly_whack", At(0, .7f, 0), .8f); if (Open) air.Forget(); else air.Step(Run, Me, At(0, .85f, 0), dt, Clock, "brolly_swing", "brolly_swing_hard", 4f, 12f);
            if (Rig != null) Rig.Flash = Mathf.Max(Rig.Flash, 0f);
        }
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back)
        {
            back = -way; if (!Open) return PitGuard.None; var dome = At(0, .72f, 0); if (Vector3.Angle(H.Up, -way) > 62f) return PitGuard.None; if (Vector3.Dot(dome - Me.Chest, -way.normalized) < .05f) return PitGuard.None; var off = Vector3.ProjectOnPlane(at - dome, way.normalized); if (off.magnitude > .95f + size) return PitGuard.None;
            canopy -= damage * Run.Level.Damage; if (Rig != null) Rig.Flash = 1f; PitSelf.Buzz(Hand, .8f, .09f); if (canopy <= 0f) { torn = 2.2f; canopy = 24f; Open = false; Rig?.Play("shut", 1f, true); Run.Sound.Play("brolly_torn", dome, 1f); } return PitGuard.Block;
        }
        internal override void Show(bool on) { base.Show(on); Open = false; }
    }

    /// <summary>THE AXE: a solid-body guitar by the neck. The edge of its body leads, like the blade of an axe; its face looks inward, at its owner. Both hands on it hit harder; a full swing into something rings a chord.</summary>
    internal sealed class Axe : PitTool
    {
        float rung = -9f, tip; Vector3 was; bool had; readonly Swish air = new Swish(); internal override string Detail { get { return "BOTH HANDS: HARDER"; } }
        bool Two { get { return Other.Grip > .5f && Vector3.Distance(Other.At, At(0, -.22f, 0)) < .32f; } }
        protected override void Use(float dt)
        {
            bool two = Two; if (Rig != null) Rig.Root.rotation = Hold(two);
            var up = Rig != null ? Rig.Root.up : H.Up; Vector3 low = H.At + up * .28f, high = H.At + up * .98f; float s = had ? (high - was).magnitude / Mathf.Max(.001f, dt) : 0f; tip = Mathf.Lerp(tip, s, .6f); had = true; float strong = two ? 1f : .62f; air.Step(Run, Me, high, dt, Clock, "axe_swing", "axe_swing_hard", 4.5f, 13f);
            int n = Sweep(low, high, .17f, 2.6f, v => Grade(v, 2.6f, 10f, 60f, 160f) * strong, 8f, .4f, PitPain.Bash, 1f); if (n > 0) Run.Sound.Play("axe_hit", high, Mathf.Lerp(.55f, 1f, Mathf.InverseLerp(3f, 9f, tip))); if (Clock - rung > .9f && tip > 5.5f) { RaycastHit hit; if (n > 0) Chord(high); else if (Physics.Linecast(low, high + (high - was).normalized * .12f, out hit, Run.Floor.Mask, QueryTriggerInteraction.Ignore) && hit.normal.y > .5f) Chord(hit.point); }
            was = high;
        }
        /// <summary>The neck in the fist (between the fists, if there are two), the edge where the knuckles point. The face is turned a quarter to the inside: to the left in a right hand, to the right in a left one.</summary>
        protected override void Seat() { Stick(Rig, Hand, Two); }
        Quaternion Hold(bool two)
        {
            var along = H.Up; var lead = H.Forward; if (two) { var a = (H.At - Other.At).normalized; if (Vector3.Dot(a, H.Up) > .4f) { along = a; if (Vector3.Dot(H.Forward, Other.Forward) > .2f) lead += Other.Forward * .6f; } }
            lead = Vector3.ProjectOnPlane(lead, along); return (lead.sqrMagnitude > .01f ? Quaternion.LookRotation(lead, along) : H.Turn) * Quaternion.Euler(0, Hand == 1 ? 90f : -90f, 0);
        }
        internal override void Show(bool on) { base.Show(on); had = false; tip = 0f; air.Forget(); }
        void Chord(Vector3 at) { rung = Clock; Run.Sound.Play("axe_slam", at, 1f); Run.Fx.Flat(PitBit.Ring, Run.OnFloor(at), .6f, 6f, .35f, new Color(1f, .3f, .7f)); Run.Fx.Burst(PitBit.Note, at + Vector3.up * .3f, 7, 3f, .22f, .9f, new Color(1f, .85f, .2f), -.5f); Run.BlastFoes(at + Vector3.up * .3f, 3f, 34f, 9f, Me); PitSelf.Buzz(0, 1f, .16f); PitSelf.Buzz(1, 1f, .16f); }
    }

    /// <summary>T-SHIRT CANNON: rolled shirts in an arc that burst on landing.</summary>
    internal sealed class Shirtgun : PitTool
    {
        static readonly PitShotKind Shirt = new PitShotKind("shirt") { Speed = 19f, Fall = 9f, Damage = 40f, Splash = 2.6f, SplashDamage = 95f, Push = 6f, Radius = .16f, Ink = new Color(1f, .4f, .75f), Life = 4f, Sound = "shirtgun_burst" };
        const float Stroke = .115f, Fore = .42f; static int shown; // the arrow comes along the first three times
        int loaded = 6; float pumped = 1f, reload, slide, grabbed; bool held, back; float remind; /* ready: pumped is 1; else pull it back, then push it out */ PitRig shell; Vector3 shellV, shellTwist; float shellFor; int bone = -1, gun = -1; readonly List<Vector4> rows = new List<Vector4>(); MaterialPropertyBlock block; static readonly int Bones = Shader.PropertyToID("_Bones");
        internal override string Label { get { return "T-SHIRT CANNON"; } } internal override string Detail { get { return pumped < 1f && loaded > 0 ? "PUMP IT" : loaded + " / 6"; } } internal override int Count { get { return loaded; } }
        protected override void Ready() { if (Rig == null) return; bone = System.Array.IndexOf(Rig.Model.Bones, "pump"); gun = System.Array.IndexOf(Rig.Model.Bones, "gun"); block = new MaterialPropertyBlock(); var m = Run.Prop("shirt"); if (m != null) { shell = new PitRig(m, Run.Stage, "Shirt shell"); shell.Root.localScale = Vector3.one * .5f; shell.Root.gameObject.SetActive(false); } }
        protected override void Use(float dt)
        {
            Shell(dt); remind -= dt; float along = Vector3.Dot(Other.At - H.At, H.Forward); var grip = At(0, .02f, Fore - slide); bool near = Other.Tracked && Other.Grip > .5f && Vector3.Distance(Other.At, grip) < (held ? .45f : .34f); if (near && !held) grabbed = along + slide; held = near;
            // The front grip is where the other hand is, this very frame. Without that hand the cannon takes its time and does it by itself.
            if (pumped < 1f)
            {
                pumped += dt * .75f; if (held) { slide = grabbed - along; if (slide < 0f) { slide = 0f; grabbed = along; } if (slide > Stroke) { slide = Stroke; grabbed = along + Stroke; } if (!back) pumped = Mathf.Min(pumped, .97f); }
                else slide = Mathf.MoveTowards(slide, !back && pumped > .74f ? Stroke : 0f, dt * .5f); if (!back && slide > Stroke * .8f) Out(); if (back && slide < Stroke * .12f || pumped >= 1f && back && !held) Shut();
            }
            else { slide = held ? 0f : Mathf.MoveTowards(slide, 0f, dt * 1.4f); grabbed = along; }
            if (loaded < 6 && (reload += dt) > 2.6f) { reload = 0f; loaded++; } if (!H.TriggerDown) return; if (loaded <= 0 || pumped < 1f) { Run.Sound.Play("dry", H.At, .6f); if (loaded > 0) remind = 1.6f; return; }
            loaded--; pumped = 0f; back = false; grabbed = along; reload = 0f; var from = At(0, .05f, .55f); Run.Shots.Throw(Shirt, from, H.Forward * Shirt.Speed, Me); Run.Net?.ShotReturned(Run.Shots.Live[Run.Shots.Live.Count - 1]); Rig?.Play("fire"); Run.Sound.Play("shirtgun_fire", from, 1f); Run.Fx.Burst(PitBit.Puff, from, 4, 1.6f, .16f, .26f, new Color(1f, 1f, 1f, .8f), 0f, H.Forward * 5f); PitSelf.Buzz(Hand, 1f, .12f);
        }
        void Out()
        {
            back = true; var at = At(Hand == 1 ? .06f : -.06f, .09f, .2f); Run.Sound.Play("shirtgun_back", at, .9f); PitSelf.Buzz(1 - Hand, .8f, .05f); PitSelf.Buzz(Hand, .3f, .04f); var side = H.Turn * new Vector3(Hand == 1 ? 1f : -1f, 0, 0); if (Run.Quiet) return; Run.Fx.Burst(PitBit.Fluff, at, 5, 1.4f, .07f, .5f, Shirt.Ink, 2f, side * 1.5f); if (shell == null) return;
            shellFor = 1.1f; shellV = side * 2.1f + Vector3.up * 1.9f - H.Forward * .4f + Me.Velocity; shellTwist = new Vector3(520f, 130f, 260f); shell.Root.SetPositionAndRotation(at, H.Turn); shell.Root.gameObject.SetActive(true);
        }
        void Shut() { back = false; pumped = 1f; slide = 0f; shown++; Run.Sound.Play("shirtgun_shut", H.At, .9f); PitSelf.Buzz(1 - Hand, 1f, .06f); PitSelf.Buzz(Hand, .5f, .05f); }
        /// <summary>The empty sleeve of the last shirt: out at the side, a few turns, gone.</summary>
        void Shell(float dt)
        {
            if (shell == null || shellFor <= 0f) return; shellFor -= dt; if (shellFor <= 0f) { shell.Root.gameObject.SetActive(false); return; } shellV += Vector3.down * 9f * dt; shell.Root.position += shellV * dt; shell.Root.rotation *= Quaternion.Euler(shellTwist * dt); shell.Root.localScale = Vector3.one * .5f * Mathf.Clamp01(shellFor * 4f); shell.Light = Run.Floor.LightAt(shell.Root.position); shell.Step(dt);
        }
        internal override void Draw(PitFx fx)
        {
            if (Rig == null || bone < 0) return; if (slide > .0005f || moved)
            {
                // The sleeve moves on top of whatever clip plays: always from the clip's own pose, so nothing adds up.
                Rig.Renderer.GetPropertyBlock(block); block.GetVectorArray(Bones, rows); if (rows.Count > bone * 3 + 2) { var root = Rig.Root.worldToLocalMatrix; var m = Matrix4x4.Translate(-(Vector3)(root * Rig.BoneMatrix(gun)).GetColumn(2) * slide) * root * Rig.BoneMatrix(bone) * Rig.Model.Unbind[bone]; for (int i = 0; i < 3; i++) rows[bone * 3 + i] = m.GetRow(i); block.SetVectorArray(Bones, rows); Rig.Renderer.SetPropertyBlock(block); } moved = slide > .0005f;
            }
            if (pumped >= 1f || shown >= 3 && remind <= 0f || !Rig.Root.gameObject.activeSelf) return; // three small arrows run the way the grip wants to go
            var way = back ? H.Forward : -H.Forward; var from = At(0, .135f, Fore - Stroke * .5f) - way * .10f; from += (Run.Eye - from).normalized * .05f; /* over the barrel: under it the cannon hides them */ var wide = Vector3.Cross(way, (Run.Eye - from).normalized).normalized * .042f; float along = 1f / Mathf.Max(.45f, Vector3.Cross(way, (Run.Eye - from).normalized).magnitude); /* seen along the barrel they are drawn longer */ for (int i = 0; i < 3; i++) { float lit = Mathf.Clamp01(1f - Mathf.Repeat(Clock * 2.6f - i * .28f, 1f) * 1.5f); var at = from + way * (.055f + i * .065f * Mathf.Sqrt(along)); var d = way * .042f * along; fx.Quad(at - wide - d, at - wide + d, at + wide + d, at + wide - d, PitBit.Chevron, Color.Lerp(new Color(1f, .3f, .72f, .6f), new Color(1f, .95f, .3f, 1f), lit)); }
        }
        bool moved; internal override void Show(bool on) { base.Show(on); held = false; if (!on && shell != null) { shellFor = 0f; shell.Root.gameObject.SetActive(false); } }
        internal override void Dispose() { base.Dispose(); shell?.Dispose(); shell = null; }
        internal override bool Refill() { if (loaded >= 6) return false; loaded = 6; return true; }
    }

    /// <summary>FRYING PAN: whatever flies at you flies back, twice as angry.</summary>
    internal sealed class Pan : PitTool
    {
        internal override string Label { get { return "PAN"; } } internal override string Detail { get { return "BAT IT BACK"; } }
        protected override void Use(float dt) { if (Sweep(At(0, .18f, 0), At(0, .55f, 0), .16f, 2.2f, s => Grade(s, 2.2f, 8f, 32f, 60f), 7f, .3f, PitPain.Bash, .7f) > 0) Run.Sound.Play("pan_hit", At(0, .4f, 0), .9f); }
        internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back)
        {
            back = Homeward(Run, at, way, 1.5f); var face = At(0, .42f, 0); float near = Near(at - way.normalized * .35f, at + way.normalized * .55f, face, face); if (near > .34f + size) return PitGuard.None; Rig?.Play("clang"); Run.Sound.Play("pan_return", face, 1f); bool swung = H.V.magnitude > .9f; return swung ? PitGuard.Bat : PitGuard.Block;
        }
    }

    /// <summary>CLEAVER: squeeze trigger or grip, swing, let go: it flies and sticks. Squeeze again and it comes home, cutting on the way.</summary>
    internal sealed class Cleaver : PitTool
    {
        static readonly PitShotKind Blade = new PitShotKind("cleaver") { Speed = 15f, Fall = 3f, Damage = 70f, Push = 3f, Radius = .16f, Pierce = true, Life = 60f, Spin = 1100f, Ink = new Color(.85f, .95f, 1f), Pain = PitPain.Cut, Sound = "cleaver_stick" };
        PitShot out_; float away, caught = -9f; readonly LetGo hold = new LetGo(); readonly Swish air = new Swish(); internal override string Detail { get { return out_ != null ? "SQUEEZE: COMES BACK" : "SQUEEZE, SWING, LET GO"; } }
        protected override void Use(float dt)
        {
            if (out_ != null)
            {
                away += dt; Rig?.Root.gameObject.SetActive(false); bool home = H.GripDown && away > .15f || H.TriggerDown && away > .15f || away > 6f; if (home && !back) { back = true; out_.Recall(); out_.Hit.Clear(); Run.Sound.Play("cleaver_return", out_.At, .8f); }
                if (back) { var to = H.At - out_.At; if (to.magnitude < .45f || out_.Gone) { Caught(); return; } out_.Age = 0f; out_.V = to.normalized * Mathf.Min(24f, 9f + backFor * 22f); backFor += dt; } else if (out_.Gone) { back = true; out_ = Run.Shots.Throw(Blade, out_.At, Vector3.up, Me); out_.Recall(); } return;
            }
            if (hold.Step(H) && Clock - caught > .2f && H.V.magnitude > 1.7f) { hold.Thrown(); var way = H.V.normalized; var f = Run.NearestFoe(H.At, 16f, way, 13f); if (f != null) way = (f.Middle - H.At).normalized; out_ = Run.Shots.Throw(Blade, H.At, way * Mathf.Clamp(H.V.magnitude * 3.4f, 9f, 19f), Me); away = backFor = 0f; back = false; Run.Net?.ShotReturned(out_); Run.Sound.Play("cleaver_throw", H.At, .8f); return; }
            air.Step(Run, Me, At(0, .34f, .04f), dt, Clock, "cleaver_swing", "cleaver_swing_hard", 3f, 8f);
            Sweep(At(0, .1f, .02f), At(0, .34f, .04f), .09f, 1.8f, s => Grade(s, 1.8f, 7f, 34f, 62f), 3f, .28f, PitPain.Cut);
        }
        bool back; float backFor; void Caught() { if (out_ != null) { Run.Shots.End(out_, false); Run.Net?.ShotEnded(out_); } out_ = null; back = false; caught = Clock; hold.Caught(H); air.Forget(); Rig?.Root.gameObject.SetActive(true); Run.Sound.Play("cleaver_catch", H.At, .8f); PitSelf.Buzz(Hand, .8f, .08f); }
        internal override void Show(bool on) { if (out_ != null) { Run.Shots.End(out_, false); out_ = null; } base.Show(on); hold.Forget(); air.Forget(); }
        static Cleaver() { Blade.Sticks = true; }
    }

    /// <summary>TUNING FORK (0.5.0): stab with it, or throw it like the cleaver; squeeze and it comes back. Whatever it meets rings, and small ones beside it get dizzy.</summary>
    internal sealed class Tuningfork : PitTool
    {
        static readonly PitShotKind Prongs = new PitShotKind("tuningfork") { Speed = 16f, Fall = 1.5f, Damage = 75f, Push = 4f, Radius = .2f, Pierce = true, Sticks = true, Life = 60f, Spin = 0f, Tumble = false, Nose = .9f, Ink = new Color(.45f, .95f, 1f), Pain = PitPain.Shock, Sound = "fork_ring" };
        PitShot out_; float away, caught = -9f, rung = -9f, backFor; int met; bool back; readonly LetGo hold = new LetGo(); readonly Swish air = new Swish(); static readonly Quaternion Lean = Quaternion.Euler(34f, 0f, 0f); /* forward, as a spear is held: a straight punch is a stab */
        internal override string Label { get { return "TUNING FORK"; } } internal override string Detail { get { return out_ != null ? "SQUEEZE: COMES BACK" : "STAB, OR SWING AND LET GO"; } }
        protected override void Use(float dt)
        {
            if (out_ != null)
            {
                away += dt; Rig?.Root.gameObject.SetActive(false); if (out_.Hit.Count > met) { met = out_.Hit.Count; Ring(out_.At); } bool home = (H.GripDown || H.TriggerDown) && away > .15f || away > 6f; if (home && !back) { back = true; out_.Recall(); out_.Hit.Clear(); met = 0; Run.Sound.Play("cleaver_return", out_.At, .8f); }
                if (back) { var to = H.At - out_.At; if (to.magnitude < .5f || out_.Gone) { Caught(); return; } out_.Age = 0f; out_.V = to.normalized * Mathf.Min(24f, 9f + backFor * 22f); backFor += dt; } else if (out_.Gone) { back = true; out_ = Run.Shots.Throw(Prongs, out_.At, Vector3.up, Me); out_.Recall(); met = 0; } return;
            }
            var pose = H.Turn * Lean; Rig?.Root.SetPositionAndRotation(H.At, pose); Vector3 up = pose * Vector3.up, low = H.At + up * .4f, tip = H.At + up * .98f;
            if (hold.Step(H) && Clock - caught > .2f && H.V.magnitude > 1.7f) { hold.Thrown(); var way = H.V.normalized; var f = Run.NearestFoe(H.At, 18f, way, 14f); if (f != null) way = (f.Middle - H.At).normalized; out_ = Run.Shots.Throw(Prongs, H.At, way * Mathf.Clamp(H.V.magnitude * 3.6f, 10f, 20f), Me); away = backFor = 0f; met = 0; back = false; Run.Net?.ShotReturned(out_); Run.Sound.Play("cleaver_throw", H.At, .8f); return; }
            air.Step(Run, Me, tip, dt, Clock, "cleaver_swing", "cleaver_swing_hard", 2.6f, 7f); if (Sweep(low, tip, .13f, 1.5f, s => Grade(s, 1.5f, 5f, 34f, 75f), 4f, .3f, PitPain.Shock) > 0) Ring(tip);
        }
        /// <summary>The note: rings around it, and whoever is small and near loses the beat for a moment.</summary>
        void Ring(Vector3 at)
        {
            if (Clock - rung < .12f) return; rung = Clock; Run.Sound.Play("fork_ring", at, 1f); Run.Fx.Pop(PitBit.Ring, at, .3f, 2.5f, .4f, Prongs.Ink); Run.Fx.Pop(PitBit.Ring, at, .1f, 1.6f, .55f, new Color(1f, 1f, 1f, .7f)); Run.Fx.Burst(PitBit.Note, at, 5, 2.4f, .18f, .8f, new Color(.6f, 1f, 1f), -.6f); PitSelf.Buzz(Hand, 1f, .14f); for (int i = 0; i < Run.Foes.Count; i++) { var f = Run.Foes[i]; if (f.Targetable && f.Model.Size < 2f && f.Gap(at, at) < 2.5f) Run.Strike(f, -1, 7f, f.Middle, (f.Middle - at).normalized, Me, 1.5f, PitPain.Shock, 8.5f); }
        }
        void Caught() { if (out_ != null) { Run.Shots.End(out_, false); Run.Net?.ShotEnded(out_); } out_ = null; back = false; caught = Clock; hold.Caught(H); air.Forget(); Rig?.Root.gameObject.SetActive(true); Run.Sound.Play("cleaver_catch", H.At, .8f); PitSelf.Buzz(Hand, .8f, .08f); }
        internal override void Show(bool on) { if (out_ != null) { Run.Shots.End(out_, false); out_ = null; } base.Show(on); hold.Forget(); air.Forget(); }
    }

    /// <summary>HOT SAUCE: squeeze, and a short stream sets things on fire.</summary>
    internal sealed class Hotsauce : PitTool
    {
        static readonly PitShotKind Sauce = new PitShotKind("sauce") { Prop = "", Speed = 11f, Fall = 7f, Damage = 5f, Radius = .2f, Life = .75f, Ink = new Color(1f, .35f, .05f), Pain = PitPain.Fire, HasTrail = false, Push = .3f, Sound = "hotsauce_splash", Landed = (run, s, b) => { if (s.Thrower != null && (run.Host || s.Thrower.Owned) && s.Id % 5 == 0) run.Hazards.Pool(PitPatchKind.Fire, s.At, .7f, 2.6f, 14f, true); } };
        float tank = 100f, wait, drip; bool on; internal override bool Using { get { return on; } }
        internal static void Stream(PitRun run, PitBody who, Vector3 from, Vector3 way) { var fx = run.Fx; var v = (way + fx.Sphere() * .07f).normalized * Sauce.Speed; run.Shots.Throw(Sauce, from, v, who); fx.Burst(PitBit.Drop, from, 2, .5f, .2f, .55f, fx.R(0, 1) < .6f ? new Color(1f, .4f, .05f) : new Color(1f, .8f, .1f), 4f, v * .9f, 1f, 1.9f); }
        internal override string Label { get { return "HOT SAUCE"; } } internal override string Detail { get { return Mathf.RoundToInt(tank) + " %"; } } internal override int Count { get { return Mathf.RoundToInt(tank); } }
        protected override void Use(float dt)
        {
            bool pour = H.Trigger > .4f && tank > 1f; if (pour != on) { on = pour; if (pour) Run.Sound.Play("hotsauce_fire", H.At, .8f); Rig?.Play(pour ? "squeeze" : "ease", 1f, true); } if (!pour) { wait += dt; if (wait > .8f) tank = Mathf.Min(100f, tank + dt * 26f); return; }
            wait = 0f; tank -= dt * 24f; drip += dt; while (drip > .06f) { drip -= .06f; var from = At(0, .26f, .02f); var fx = Run.Fx; var v = (H.Forward + fx.Sphere() * .07f).normalized * Sauce.Speed; Run.Shots.Throw(Sauce, from, v, Me); fx.Burst(PitBit.Drop, from, 1, .5f, .2f, .55f, fx.R(0, 1) < .6f ? new Color(1f, .4f, .05f) : new Color(1f, .8f, .1f), 4f, v * .9f, 1f, 1.9f); } PitSelf.Buzz(Hand, .25f, .03f);
        }
        internal override bool Refill() { if (tank > 95f) return false; tank = 100f; return true; }
    }

    /// <summary>RECORD CRATE: squeeze trigger or grip, swing, let go. Held like a frisbee: flat, the thumb on top, the edge toward whoever gets it. A record bounces from foe to foe.</summary>
    internal sealed class Records : PitTool
    {
        static readonly PitShotKind Disc = new PitShotKind("record") { Speed = 17f, Fall = 0f, Damage = 55f, Radius = .2f, Bounces = 3, Life = 4f, Spin = 1400f, Tumble = false, Ink = new Color(.7f, .4f, 1f), Pain = PitPain.Cut, Push = 2f, Sound = "record_hit" };
        static readonly Quaternion Flat = Quaternion.LookRotation(Vector3.down, Vector3.forward); const float Under = .038f; // its face up, its far edge where the knuckles point; it lies between thumb and finger
        readonly LetGo hold = new LetGo(); float next; internal override string Label { get { return "RECORDS"; } } internal override string Detail { get { return "SQUEEZE, SWING, LET GO"; } }
        protected override void Use(float dt)
        {
            next -= dt; if (Rig != null) { Rig.Root.SetPositionAndRotation(At(0, Under, -.012f), H.Turn * Flat); if (Rig.Root.gameObject.activeSelf != next <= 0f) Rig.Root.gameObject.SetActive(next <= 0f); } bool go = hold.Step(H); if (next > 0f) return;
            if (go && H.V.magnitude >= 1.4f) { hold.Thrown(); var way = H.V.normalized; var f = Run.NearestFoe(H.At, 18f, way, 14f); if (f != null) way = (f.Middle - H.At).normalized; var s = Run.Shots.Throw(Disc, H.At, way * Disc.Speed, Me); Run.Net?.ShotReturned(s); next = .3f; Run.Sound.Play("record_throw", H.At, .9f); PitSelf.Buzz(Hand, .5f, .05f); return; }
            Sweep(At(0, Under, .05f), At(0, Under, .3f), .1f, 2.2f, v => 30f, 3f, .3f, PitPain.Cut);
        }
        internal override void Show(bool on) { base.Show(on); hold.Forget(); }
    }

    /// <summary>THEREMIN GLOVES: one on each hand, both triggers. Hands apart: wide and mild. Hands together: one thin strong arc.</summary>
    internal sealed class Theremin : PitTool
    {
        float sang = -9f;
        float charge = 100f, tick, calm; bool on, flat; PitRig second; // the other hand's
        protected override void Ready() { var m = Run.Quiet ? null : Run.Prop(Id); if (m != null) { second = new PitRig(m, Run.Stage, "Tool " + Id + " 2") { Stiff = true }; second.Root.gameObject.SetActive(false); } }
        internal override void Show(bool show) { base.Show(show); if (second != null) second.Root.gameObject.SetActive(show); if (!show) on = false; }
        internal override void Dispose() { base.Dispose(); second?.Dispose(); second = null; }
        protected override void Seat() { base.Seat(); Stick(second, 1 - Hand); }
        static Vector3 Tip(PitRig glove, PitHand hand) { return glove != null ? glove.Point("tip") : hand.At + hand.Up * .25f; }
        internal override bool BothHands { get { return true; } } internal override bool Using { get { return on; } }
        /// <summary>A friend plays: from both gloves, as far as this machine knows where they are.</summary>
        internal static void Song(PitRun run, Vector3 from, Vector3 way)
        {
            var ink = new Color(.6f, 1f, 1f); PitMirror who = null; foreach (var b in run.Bodies) { var m = b as PitMirror; if (m != null && m.Held == "theremin" && (m.NetTool - from).sqrMagnitude < 1f && (who == null || (m.NetTool - from).sqrMagnitude < (who.NetTool - from).sqrMagnitude)) who = m; } Vector3 one = from + Vector3.up * .22f, two = one; if (who != null) { Vector3 at; Quaternion turn; Twin(who, from, who.NetToolTurn, out at, out turn); one = from + who.NetToolTurn * new Vector3(0, .25f, 0); two = at + turn * new Vector3(0, .25f, 0); }
            var f = run.NearestFoe(from, 10f, way, 30f); var to = f != null ? f.Middle : from + way * 4f; Bolt(run, one, to, ink, .07f); if (who != null) { Bolt(run, two, to, ink, .07f); Bolt(run, one, two, ink, .04f); } if (f != null) { var done = new List<object> { f }; var g = run.NearestFoe(to, 4.5f, way, 360f, done); if (g != null) Bolt(run, to, g.Middle, ink, .06f); }
        }
        /// <summary>Only one hand of a friend comes over the line; the other plays its mirror image, on the other side of the body.</summary>
        internal static void Twin(PitMirror m, Vector3 at, Quaternion turn, out Vector3 other, out Quaternion otherTurn)
        {
            var right = Quaternion.Euler(0, m.NetYaw, 0) * Vector3.right; float side = Vector3.Dot(at - m.Feet, right); if (Mathf.Abs(side) < .09f) side = side < 0f ? -.09f : .09f; other = at - right * (2f * side); otherTurn = Quaternion.LookRotation(Vector3.Reflect(turn * Vector3.forward, right), Vector3.Reflect(turn * Vector3.up, right));
        }
        /// <summary>The second glove of a friend (PitMirror.Tool). on: they hold the gloves.</summary>
        internal static void Friend(PitMirror m, PitRig one, ref PitRig two, bool on, float dt)
        {
            if (!on || one == null) { two?.Dispose(); two = null; return; } if (two == null) two = new PitRig(one.Model, m.Run.Stage, "Friend's second glove"); Vector3 at; Quaternion turn; Twin(m, one.Root.position, one.Root.rotation, out at, out turn); two.Root.SetPositionAndRotation(at, turn); two.Light = one.Light; two.Step(dt);
        }
        internal override string Label { get { return "THEREMIN"; } } internal override string Detail { get { return flat ? "TUNING " + Mathf.RoundToInt(charge) + " %" : Mathf.RoundToInt(charge) + " %"; } } internal override int Count { get { return Mathf.RoundToInt(charge); } }
        protected override void Use(float dt)
        {
            if (second != null) { second.Root.SetPositionAndRotation(Other.At, Other.Turn); second.Light = Color.Lerp(Run.Floor.LightAt(Other.At), Color.white, .25f); second.Step(dt); }
            if (charge <= 2f && !flat) { flat = true; Run.Sound.Play("theremin_zap", H.At, .25f); } if (flat && charge >= 45f) flat = false; bool play = H.Trigger > .4f && Other.Trigger > .4f && !flat; if (play != on) { on = play; if (play) Run.Sound.Play("theremin_zap", H.At, .8f); } if (!play) { calm += dt; if (calm > .6f) charge = Mathf.Min(100f, charge + dt * 30f); return; }
            calm = 0f; charge -= dt * 19f; tick += dt; if (tick < .1f) return; tick = 0f; float apart = Vector3.Distance(H.At, Other.At), wide = Mathf.InverseLerp(.18f, 1.1f, apart); var from = (H.At + Other.At) * .5f + Me.Look * .2f; var way = (H.Forward + Other.Forward).normalized; float reach = Mathf.Lerp(13f, 7f, wide), cone = Mathf.Lerp(9f, 38f, wide), damage = Mathf.Lerp(15f, 6.5f, wide); int most = wide > .5f ? 5 : 3;
            var ink = Color.Lerp(new Color(.6f, 1f, 1f), new Color(.8f, .5f, 1f), wide); Vector3 one = Tip(Rig, H), two = Tip(second, Other); Arc(one, two, ink, .04f); var done = new List<object>(); Vector3 at = from, end = from + way * reach; PitFoe f = Run.FoeOnWay(from, end, .3f, done); Vector3 meets = Vector3.zero; if (f != null) f.ShapeOnWay(from, end, .3f, out meets); if (f == null || !Run.Floor.Clear(from, meets)) { f = Run.NearestFoe(at, reach, way, cone, done); if (f != null) end = f.Middle; } /* first whom the gloves point at, and where; then whoever is near */ if (f == null) { var off = from + way * reach * .6f + Run.Fx.Sphere() * .5f; Arc(one, off, ink, .05f); Arc(two, off, ink, .05f); return; }
            if (f != null && Clock - sang > .4f) { sang = Clock; Run.Sound.Play("theremin_hit", meets, .7f); }
            for (int i = 0; i < most && f != null; i++) { done.Add(f); Vector3 on; int shape = f.ShapeOnWay(at, i == 0 ? end : f.Middle, .3f, out on); if (i == 0) { Arc(one, on, ink, .065f); Arc(two, on, ink, .065f); } else Arc(at, on, ink, .08f); if (f.KindOf(shape) == PitHitKind.Armor && !f.Is(PitMood.Safe)) shape = -1; Run.Strike(f, shape, damage * (i == 0 ? 1f : .7f), on, (on - at).normalized, Me, .6f, PitPain.Shock, .3f); at = on; f = Run.NearestFoe(at, 4.5f, way, 360f, done); }
            PitSelf.Buzz(0, .35f, .06f); PitSelf.Buzz(1, .35f, .06f);
        }
        void Arc(Vector3 a, Vector3 b, Color ink, float width) { Bolt(Run, a, b, ink, width); }
        /// <summary>Lightning: printed zigzags one behind the other, short at the glove and longer out there. Another path every time.</summary>
        static void Bolt(PitRun run, Vector3 a, Vector3 b, Color ink, float width) { float far = Vector3.Distance(a, b); int n = Mathf.Clamp((int)(far * 3f), 2, 12); var p = a; for (int i = 1; i <= n; i++) { float t = i / (float)n; var q = Vector3.Lerp(a, b, Mathf.Pow(t, 1.4f)) + (i < n ? run.Fx.Sphere() * Mathf.Min(.13f, far * .06f) : Vector3.zero); var over = (q - p) * .06f; run.Fx.Line(p - over, q + over, Vector3.Distance(p, q) * width * 6f, .12f, ink, PitBit.Bolt); p = q; } }
    }

    /// <summary>MIC DROP: a microphone on its cable. Swing it round, let it fly low, drop it.</summary>
    internal sealed class Micdrop : PitTool
    {
        Vector3 ball, v; bool live; float dropped = -9f, hummed = -9f; PitRig head; internal override string Label { get { return "MIC DROP"; } } internal override string Detail { get { return "TRIGGER: DROP IT"; } }
        protected override void Ready() { var m = Run.Quiet ? null : Run.Prop("michead"); if (m != null) { head = new PitRig(m, Run.Stage, "Mic head"); head.Root.gameObject.SetActive(false); } }
        protected override void Use(float dt)
        {
            const float Long = 1.05f; var top = At(0, .12f, 0); if (!live) { live = true; ball = top + Vector3.down * Long; v = Vector3.zero; } var was = ball; float g = H.Trigger > .5f ? 42f : 9.8f; v += Vector3.down * g * dt; v *= Mathf.Exp(-.35f * dt); ball += v * dt; var d = ball - top; float far = d.magnitude; if (far > Long) { ball = top + d / far * Long; } v = (ball - was) / Mathf.Max(.001f, dt); v = Vector3.ClampMagnitude(v, 22f);
            RaycastHit hit; if (Physics.Linecast(was, ball, out hit, Run.Floor.Mask, QueryTriggerInteraction.Ignore)) { bool hard = v.magnitude > 6f && hit.normal.y > .5f && Clock - dropped > 1.1f; ball = hit.point + hit.normal * .06f; v = Vector3.Reflect(v, hit.normal) * .3f; if (hard) { dropped = Clock; Run.Sound.Play("micdrop_slam", ball, 1f); Run.Fx.Flat(PitBit.Ring, ball, .6f, 7f, .4f, new Color(.7f, 1f, .2f)); Run.BlastFoes(ball + Vector3.up * .3f, 3.4f, 55f, 10f, Me); PitSelf.Buzz(0, 1f, .2f); PitSelf.Buzz(1, 1f, .2f); } }
            float speed = (v - Me.Velocity).magnitude; if (Sweep(Vector3.Lerp(was, ball, .5f), ball, .16f, 3.2f, s => Grade(s, 3.2f, 11f, 38f, 95f), 7f, .35f, PitPain.Bash, .8f) > 0) Run.Sound.Play("micdrop_hit", ball, .9f); else if (speed > 6f && Clock - hummed > .7f) { hummed = Clock; Run.Sound.Play("micdrop_swing", ball, Mathf.Lerp(.25f, .6f, Mathf.InverseLerp(6f, 12f, speed))); } if (head != null) { head.Root.gameObject.SetActive(true); head.Root.SetPositionAndRotation(ball, Quaternion.LookRotation(Vector3.Cross(ball - top, Vector3.right), top - ball)); head.Light = Run.Floor.LightAt(ball); head.Step(dt); } slack = Mathf.Clamp01(1.2f - speed * .1f);
        }
        float slack; internal override void Draw(PitFx fx) { if (!live) return; var top = At(0, .12f, 0); var p = top; for (int i = 1; i <= 5; i++) { var q = Vector3.Lerp(top, ball, i / 5f) + Vector3.down * (.05f * Mathf.Sin(i / 5f * Mathf.PI)) * slack; fx.Cord(p, q, .012f, new Color32(30, 25, 36, 255), Run.Eye); p = q; } }
        internal override void Show(bool on) { base.Show(on); live = false; if (head != null) head.Root.gameObject.SetActive(on); }
        internal override void Dispose() { base.Dispose(); head?.Dispose(); head = null; }
    }
}
#endif
