#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Pit
{
    internal enum PitPain : byte { Bash, Cut, Shot, Fire, Ice, Shock, Ink, Goo, Noise, Fall }
    internal enum PitGuard : byte { None, Block, Bat }

    /// <summary>Somebody foes can go for: you, the mirror of a friend, or a stand-in in a test. Hits are judged where the body is owned.</summary>
    internal abstract class PitBody
    {
        internal const float Thick = .22f;
        internal PitRun Run; internal int Index; internal string Name = "PLAYER"; internal bool Owned, Here = true, Down;
        internal Vector3 Feet, Head, Velocity, Look = Vector3.forward; internal float Health = 100f, Armor, DownFor, SafeFor, HelpFor;
        // What sits on you: slowed (goo, ice, tape), blind (ink), held by a foe.
        internal float SlowFor, SlowTo = 1f, InkFor, SlideFor, SlideGrip = 1f; internal PitGrip Grip;
        internal bool Standing { get { return Here && !Down; } }
        internal Vector3 Chest { get { return Vector3.Lerp(Feet, Head, .74f); } }
        internal float Pace { get { return (SlowFor > 0f ? SlowTo : 1f) * (Wear == null ? 1f : Wear.Pace); } }
        /// <summary>The stickers of THE AFTERPARTY (null on every other floor). Bare: this very hit comes from a fist.</summary>
        internal PitWear Wear; internal bool Bare;
        internal bool Sees(Vector3 at, float degrees = 52f) { return Vector3.Angle(Look, at - Head) < degrees; }

        /// <summary>Takes the hit (owned bodies). Returns what it cost.</summary>
        internal abstract float Hurt(float damage, Vector3 from, PitPain pain, Vector3 push);
        /// <summary>Is there an umbrella, a pan or a blade in the way? way: where the thing flies to (length: its speed).</summary>
        internal virtual PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { back = -way; return PitGuard.None; }
        internal virtual void Heal(float health, float armor) { Health = Mathf.Min(100f, Health + health); Armor = Mathf.Min(50f, Armor + armor); }
        // Carrying things: what a checkpoint remembers, what a hand can reach.
        internal virtual void Place(Vector3 feet, float yaw) { Feet = feet; Head = feet + Vector3.up * 1.65f; Look = Quaternion.Euler(0, yaw, 0) * Vector3.forward; Velocity = Vector3.zero; }
        internal virtual void Save() { } internal virtual void Restore() { } /// <summary>Nobody could get at this body for a long time: down to where the fight is (PitRun.Unmet).</summary>
        internal virtual void Fetch(Vector3 at) { Place(at, Mathf.Atan2(Look.x, Look.z) * Mathf.Rad2Deg); }
        internal virtual void Rise(float health) { Down = false; Health = Mathf.Max(Health, health); SafeFor = 2f; Grip = null; SlowFor = InkFor = 0f; }
        /// <summary>wide: walking into it is enough; else a hand must close on it.</summary>
        /// <summary>Does a hand point at this thing (from up to two meters)? Then it wears a ring, and a squeeze takes it: take false only asks for the ring.</summary>
        internal virtual bool Points(PitItem i, Vector3 at, bool take) { return false; }
        internal virtual bool Reaches(Vector3 at, bool wide) { return PitNav.Flat(at - Feet).magnitude < 1f && Mathf.Abs(at.y - Feet.y) < 2f; }
        /// <summary>Takes an item (owned bodies); false: no use for it now.</summary>
        internal virtual bool Take(string what, PitItem item) { if (what == "soda") { float gives = Wear == null ? 35f : Wear.Soda, spare = Mathf.Max(0f, gives - Mathf.Max(35f, 100f - Health)); if (Health >= 99f && (spare <= 0f || Armor >= 49f)) return false; Heal(gives, spare); } else if (what == "tape") { if (Armor >= 49f) return false; Heal(0f, 25f); } return true; }
        /// <summary>A thief: takes what is in the hand, or the last gun out of the bag (owned bodies). Returns "gun:px4", null when there is nothing worth taking.</summary>
        internal virtual string Lose() { return null; }
        internal void Slow(float seconds, float to) { if (SlowFor <= 0f || to <= SlowTo) SlowTo = to; SlowFor = Mathf.Max(SlowFor, seconds); }
        internal virtual void Step(float dt) { SlowFor = Mathf.Max(0f, SlowFor - dt); InkFor = Mathf.Max(0f, InkFor - dt); SlideFor = Mathf.Max(0f, SlideFor - dt); SafeFor = Mathf.Max(0f, SafeFor - dt); if (Down) DownFor += dt; else DownFor = 0f; if (Down && DownFor > 3f && Owned && Here && Wear != null && Wear.CanRise) { float again = Wear.RiseAgain(); Health = 1f; Rise(again); if (!Run.Quiet) { Run.Sound.Play("revive", Chest, 1f); Run.Fx.Pop(PitBit.Star, Chest, .4f, 3f, .3f, new Color(1f, .3f, .7f)); } } }

        /// <summary>How far a ball that moves from a to b stays from this body's middle line.</summary>
        internal float Miss(Vector3 a, Vector3 b, out Vector3 on)
        {
            Vector3 p = Feet + Vector3.up * Thick, q = Head + Vector3.up * .02f; float s, t; Vector3 u = b - a, v = q - p, w = a - p; float A = Vector3.Dot(u, u), B = Vector3.Dot(u, v), C = Mathf.Max(1e-5f, Vector3.Dot(v, v)), D = Vector3.Dot(u, w), E = Vector3.Dot(v, w), den = A * C - B * B;
            s = A < 1e-8f ? 0f : den > 1e-7f ? Mathf.Clamp01((B * E - C * D) / den) : 0f; t = Mathf.Clamp01((B * s + E) / C); s = A < 1e-8f ? 0f : Mathf.Clamp01((B * t - D) / A); on = a + u * s; return Vector3.Distance(on, p + v * t);
        }
    }

    /// <summary>A foe has you: pulls, hugs, ties. Punches and friends break it.</summary>
    internal sealed class PitGrip
    {
        internal PitFoe By; internal string Point; internal float Strength, Pull, Near, Damage, Every = 1f, Tick, Most = 6f, Age, Seen = -1f, Own; /* 0.5.5: his health as last seen, and what the held one's own blows took of it (PitRun.Freed) */ internal PitPain Pain = PitPain.Bash; internal bool Hands = true;
        internal Vector3 At { get { return By == null ? Vector3.zero : By.Rig.Point(Point); } }
    }

    /// <summary>A stand-in for tests: moves, shoots and dodges by a few honest numbers (PitPilot drives it).</summary>
    internal sealed class PitPuppet : PitBody
    {
        internal PitPilot Pilot; internal override PitGuard Guard(Vector3 at, Vector3 way, float size, float damage, out Vector3 back) { back = -way; return Pilot == null ? PitGuard.None : Pilot.Guard(at, way, size, out back); }
        internal override void Save() { Pilot?.Save(); } internal override void Restore() { Pilot?.Restore(); } internal override bool Take(string what, PitItem item) { return what == "soda" || what == "tape" ? base.Take(what, item) : Pilot == null || Pilot.Take(what); }
        float calm = 9f; internal override string Lose() { return Pilot == null ? null : Pilot.Lose(); }
        internal override void Step(float dt) { base.Step(dt); calm += dt; if (!Down && calm > 4f) { float top = Mathf.Min(100f, (Mathf.Floor((Health - .5f) / 33.4f) + 1f) * 33.4f); if (Health < top) Health = Mathf.Min(top, Health + 12f * dt); } Pilot?.Step(dt); }
        internal float Taken; internal int Falls; internal Vector3 Push; internal string Last = "";
        internal PitPuppet() { Owned = true; }
        internal System.Collections.Generic.Dictionary<string, float> By = new System.Collections.Generic.Dictionary<string, float>();
        internal override float Hurt(float damage, Vector3 from, PitPain pain, Vector3 push)
        {
            if (!Standing || SafeFor > 0f) return 0f; damage *= Run.Level.Damage * (Wear == null ? 1f : Wear.Skin); float soak = Mathf.Min(Armor, damage * .6f); Armor -= soak; Health -= damage - soak; Taken += damage; if (damage > 0f) calm = 0f; Push += push; if (damage >= 3f) SafeFor = .35f;
            string who = Run.Blame ?? "?"; float sum; Last = who; who += "/" + Mathf.RoundToInt(damage / (Run.Level.Damage * (Wear == null ? 1f : Wear.Skin))); /* which of its blows */ By.TryGetValue(who, out sum); By[who] = sum + damage; if (Health <= 0f) { Health = 0f; Down = true; Falls++; } return damage;
        }
    }
}
#endif
