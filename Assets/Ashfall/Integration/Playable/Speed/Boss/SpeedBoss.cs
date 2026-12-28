#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.AllNighter;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// A boss (0.3.0 spec 5.4). It shrugs everything off until you make it open up, and then you have a few seconds. It takes two to
    /// four openings and no more: what you do in one stays done, and an opening you used at least a third of counts as a whole one.
    /// Difficulty makes it faster and trickier. It never adds health.
    /// </summary>
    public abstract class SpeedBoss : BotPuppet
    {
        /// <summary>One opening is worth this much: about one magazine with every third shot on target.</summary>
        public const float Pip = 600f;
        const float Enough = .3f, HitCap = .34f, IntroSeconds = 2.4f;

        internal static readonly List<SpeedBoss> Live = new List<SpeedBoss>();
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { Live.Clear(); }

        internal string Id; internal bool Guest;
        internal int Openings, Left; internal bool Open, Beaten; internal float OpenFor, Clock;
        /// <summary>Openings it gave you, and hits it shrugged off since the last one (it starts to tell you what to do).</summary>
        internal int Opened, Shrugged;
        /// <summary>What the second star of a boss gig counts: parries, gold roads, the WARP in the last song.</summary>
        internal int Tricks;
        protected float Best { get { return Mathf.Clamp01(1f - (float)Left / Mathf.Max(1, Openings)); } }
        protected bool SecondHalf { get { return Left * 2 <= Openings; } }
        protected Vector3 Head { get { return Feet + Vector3.up * (1.7088f - Crouch); } }

        BossSign sign; bool popped, started, clean; float shrugAt = -9f, sayAt, throwAt = -9f, signUp;
        protected SpeedNightFx Fx { get { return SpeedNightFx.Need(Loop.Rig.Head.transform, Loop.transform); } }

        public static int StyleOf(string id) { return R26BotOutfits.FirstBossStyle + (id == "riot" ? 0 : id == "splitlip" ? 1 : id == "vandal" ? 2 : 3); }
        public static string NameOf(string id) { return NightPlan.GuestName(id); }
        internal static Color InkOf(string id) { return id == "riot" ? new Color32(0xFF, 0x2F, 0x24, 0xFF) : id == "splitlip" ? new Color32(0xE8, 0x2C, 0x86, 0xFF) : id == "vandal" ? new Color32(0x9D, 0xF0, 0x1A, 0xFF) : new Color32(0x9A, 0x5C, 0xFF, 0xFF); }

        /// <summary>Puts a boss into a body. guest: the short version that turns up in an ALL-NIGHTER.</summary>
        internal static SpeedBoss Take(R26BotRuntime bots, int index, string id, bool guest)
        {
            SpeedBoss b; switch (id) { case "riot": b = new BossRiot(); break; case "splitlip": b = new BossSplitlip(); break; case "vandal": b = new BossVandal(); break; case "headliner": b = new BossHeadliner(); break; default: return null; }
            b.Id = id; b.Guest = guest; b.Openings = b.Left = Mathf.Max(1, guest ? b.GuestOpenings : b.FullOpenings);
            bots.Attach(index, b); bots.PuppetHealth(index, b.Openings * Pip); Live.Add(b); b.Begin(); return b;
        }

        // ---- what each boss brings
        protected abstract int FullOpenings { get; } protected abstract int GuestOpenings { get; }
        /// <summary>It is on the map: build what it needs.</summary>
        protected abstract void Begin();
        /// <summary>While it shows off at the start.</summary>
        protected virtual void Introduce(float dt, float share) { Guard(dt); }
        protected abstract void Guard(float dt);
        /// <summary>While it can be hurt.</summary>
        protected abstract void Opened_(float dt);
        /// <summary>The opening is over; used: it lost a piece.</summary>
        protected abstract void Closed(bool used);
        /// <summary>A hit that makes it open up by itself.</summary>
        protected virtual bool Cracks(float amount) { return false; }
        protected abstract string Hint { get; }
        /// <summary>For the log and the tests.</summary>
        internal abstract string Doing { get; }
        protected virtual void Clean() { }

        // ---- the shape of every fight
        internal sealed override void Step(float dt)
        {
            Clock += dt;
            if (!started) { started = true; SpeedModifierBus.RaiseSfx("sting_" + Id, Vector3.zero, 1f); SpeedVoice.Say(Id + "_intro", SpeedVoice.Call, 1f, Voice); sayAt = Clock + 9f; sign = BossSign.Create(Loop.transform, NameOf(Id), Openings, InkOf(Id)); }
            if (popped) { popped = false; Pop(); if (Beaten) return; }
            if (Clock < IntroSeconds) Introduce(dt, Clock / IntroSeconds);
            else if (Open)
            {
                OpenFor -= dt; Opened_(dt);
                if (Open && OpenFor <= 0f) Shut();
            }
            else
            {
                Guard(dt);
                if (Clock > sayAt && PlayerUp && !SpeedVoice.Talking) { SpeedVoice.Say(Id + "_taunt", SpeedVoice.Banter, 1f, Voice); sayAt = Clock + Random.Range(8f, 13f); }
            }
            if (sign != null && !Beaten)
            {
                // A faint light of its own color, so you find it in the dark.
                var ink = InkOf(Id); ink.a = Open ? .16f : .30f; Fx.Glow(Chest, 2.6f, ink);
                signUp = Mathf.MoveTowards(signUp, 1f, dt * 3f);
                float have = Runtime.ReadHealth(Index) - (Left - 1) * Pip; string line = Open ? "NOW!" : Clock < IntroSeconds ? "" : Hint; sign.Step(Head + Vector3.up * (.35f + (1f - signUp) * 3f), Loop.Rig.Head.transform, Left, have / Pip, Open, line);
                SpeedRoomStage.Boss(Id, Openings, Left, have / Pip, Open, line);
            }
        }
        protected Transform Voice { get { var a = Runtime.ReadBotAvatar(Index); return a != null ? a.transform : null; } }

        internal override float Filter(float amount, bool head, string killer)
        {
            if (Beaten || Clock < IntroSeconds || !(amount > 0f)) return 0f;
            if (!Open && !(killer == "player" && Cracks(amount))) { Shrug(); return 0f; }
            if (popped) return 0f;
            // One lucky rocket is not a fight.
            amount = Mathf.Min(amount, Pip * HitCap); float have = Runtime.ReadHealth(Index) - (Left - 1) * Pip;
            if (amount >= have - .01f) { popped = true; return Mathf.Max(.01f, have + (Left == 1 ? 1f : 0f)); }
            return amount;
        }
        void Shrug()
        {
            Shrugged++; if (Clock - shrugAt < .11f) return; shrugAt = Clock; Vector3 eye = HitterHead, at = Chest + (eye - Chest).normalized * .45f + Random.insideUnitSphere * .25f;
            Fx.Star(at, .55f, new Color(.80f, .86f, 1f), .16f); SpeedModifierBus.RaiseSfx("locked_thunk", at, .55f);
        }

        /// <summary>You did it: it is open for this long.</summary>
        protected void OpenUp(float seconds)
        {
            if (Open || Beaten) return; Open = true; OpenFor = seconds; Opened++; Shrugged = 0; Vector3 at = Chest;
            Fx.Star(at, 3.2f, new Color(1f, .78f, .20f), .4f); Fx.Ring(Feet + Vector3.up * .15f, Vector3.up, 4.5f, new Color(1f, .78f, .20f), .45f);
            SpeedModifierBus.RaiseSfx("boss_open", at, 1f); SpeedVoice.Say(Id + "_open", SpeedVoice.Line, 1f, Voice); sayAt = Clock + 9f;
            Debug.Log("BOSS " + Id + " open #" + Opened + " left=" + Left);
        }
        void Shut()
        {
            float have = Runtime.ReadHealth(Index) - (Left - 1) * Pip;
            // Most of the work was done: it counts.
            if (1f - have / Pip >= Enough) { Runtime.PuppetLose(Index, have + (Left == 1 ? 1f : 0f)); if (Beaten) return; Pop(); return; }
            Open = false; Closed(false);
        }
        void Pop()
        {
            if (Beaten) return; Open = false; Left--; Vector3 at = Chest;
            if (Left <= 0) return;
            SpeedModifierBus.RaiseSfx("boss_hurt", at, 1f); SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .7f); SpeedVoice.Say(Id + "_hurt", SpeedVoice.Line, 1f, Voice); sayAt = Clock + 9f;
            Fx.Star(at, 4.5f, InkOf(Id), .4f); Fx.Star(at, 2.4f, Color.white, .2f); Lift(16f, 13f);
            Debug.Log("BOSS " + Id + " lost a piece, left=" + Left); Closed(true);
        }
        /// <summary>A shock from the boss that hurts nobody: it throws you back into the air.</summary>
        protected void Lift(float radius, float speed)
        {
            Fx.Ring(Feet + Vector3.up * .3f, Vector3.up, radius, InkOf(Id), .55f); if (Clock - throwAt < .8f) return;
            if (Runtime.Online) { throwAt = Clock; Runtime.TossNear(Feet, radius, speed); return; } if (!PlayerUp) return;
            Vector3 away = PlayerFeet - Feet; if (away.magnitude > radius) return; throwAt = Clock; away.y = 0f; away = away.sqrMagnitude > .1f ? away.normalized : Way(Yaw);
            SpeedModifierBus.RaiseVelocityImpulse((Vector3.up * 1.7f + away).normalized, speed); Loop.Rig.TopUpSkyjackPack(.6f);
        }

        internal sealed override void Fell()
        {
            if (Beaten) return; Beaten = true; Open = false; Left = 0; Vector3 at = Chest;
            SpeedModifierBus.RaiseSfx("boss_down", at, 1f); SpeedModifierBus.RaiseSfx("crowd_high", Vector3.zero, .9f); SpeedVoice.Say(Id + "_beaten", SpeedVoice.Call, 1f, Voice);
            for (int i = 0; i < 3; i++) Fx.Ring(at + Vector3.up * i * .8f, i == 0 ? Vector3.up : Random.onUnitSphere, 8f + i * 5f, i == 1 ? Color.white : InkOf(Id), .5f + i * .2f);
            Fx.Star(at, 6.5f, new Color(1f, .82f, .3f), .55f); Fx.Star(at, 3.2f, Color.white, .22f); for (int i = 0; i < 7; i++) Fx.Zap(at, at + Random.onUnitSphere * 7f, InkOf(Id), .5f, .06f);
            Debug.Log("BOSS " + Id + " beaten after " + Opened + " openings, " + Clock.ToString("0.0") + " s"); Ended?.Invoke(this); Sweep();
        }
        internal event System.Action<SpeedBoss> Ended;
        internal sealed override void Gone() { Sweep(); }
        void Sweep() { if (clean) return; clean = true; Live.Remove(this); if (sign != null) Object.Destroy(sign.gameObject); sign = null; Clean(); }

        /// <summary>Lights of a boss: a cone of additive light, one meter long and one wide at the end, scaled to fit.</summary>
        internal static Mesh LightCone()
        {
            if (cone != null) return cone; var b = new SpeedMeshBuilder { Shade = false }; Color near = Color.white, far = Color.white; near.a = .85f; far.a = 0f; const int n = 28;
            for (int k = 0; k < n; k++)
            {
                float p = k / (float)n * 6.28318f, q = (k + 1) / (float)n * 6.28318f; Vector3 a = new Vector3(Mathf.Cos(p), Mathf.Sin(p), 0f), c = new Vector3(Mathf.Cos(q), Mathf.Sin(q), 0f);
                b.QuadColors(a * .12f, c * .12f, c + Vector3.forward, a + Vector3.forward, near, near, far, far);
            }
            return cone = b.Build("Light cone");
        }
        static Mesh cone;
    }
}
#endif
