#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.BotMove;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// A bot whose body somebody else moves: the bosses, and whoever rides a hoverbike. It keeps the bot's avatar, hit boxes, health and
    /// score, and leaves out its brain and its legs. In a room only the host runs one; everybody else sees the bot it moves.
    /// </summary>
    public abstract class BotPuppet
    {
        internal R26BotRuntime Runtime; internal R23PlayableLoop Loop; internal int Index = -1;

        /// <summary>World pose of this frame. Yaw in degrees.</summary>
        internal Vector3 Feet, Velocity; internal float Yaw, Crouch;
        internal bool Grounded = true, Gliding, Riding, Diving;
        /// <summary>Hands in the body's own frame (feet, facing +Z).</summary>
        internal Vector3 LeftHand = new Vector3(-.24f, 1.02f, .22f), RightHand = new Vector3(.24f, 1.02f, .22f);
        /// <summary>Where the gun or blade in the right hand points; zero: carried low.</summary>
        internal Vector3 Aim;

        /// <summary>It lays a road behind it that everybody can ride (hoverbikes), in this color.</summary>
        internal virtual bool Paints { get { return false; } }
        internal virtual Color RoadInk { get { return Color.white; } }
        internal virtual Color RoadEdge { get { return Color.black; } }

        /// <summary>Once a frame while it lives: move the pose, attack, telegraph.</summary>
        internal abstract void Step(float dt);
        /// <summary>What a hit takes off. It arrives after the match's damage rule.</summary>
        internal virtual float Filter(float amount, bool head, string killer) { return amount; }
        /// <summary>Its script is over (thrown off the bike): when the bot stands up again it walks on its own legs.</summary>
        internal virtual bool Spent { get { return false; } }
        /// <summary>It died (the body stays a moment) or was taken off the map.</summary>
        internal virtual void Fell() { }
        internal virtual void Gone() { }

        // ---- what they see of the world

        internal const int World = R26BotWorldUnity.Mask;
        protected float Hard { get { return Runtime.PuppetHard; } }
        protected Vector3 Chest { get { return Feet + Vector3.up * 1.2f; } }
        // "The player" is you; for a room's host it is whoever is hostile and nearest, picked once a frame.
        R26BotRuntime.Prey prey; int preyFrame = -1;
        R26BotRuntime.Prey Prey { get { if (preyFrame != Time.frameCount) { preyFrame = Time.frameCount; prey = Runtime.PreyOf(Index); } return prey; } }
        protected Vector3 PlayerFeet { get { return Runtime.Online ? Prey.Feet : Loop.Rig.FeetWorld; } }
        protected Vector3 PlayerHead { get { return Runtime.Online ? Prey.Head : Loop.Rig.Head.transform.position; } }
        protected Vector3 PlayerChest { get { return PlayerHead + Vector3.down * .42f; } }
        protected Vector3 PlayerVelocity { get { return Runtime.Online ? Prey.Velocity : Loop.Rig.MotionVelocity; } }
        protected bool PlayerUp { get { return Runtime.PuppetsMayHurt && (Runtime.Online ? Prey.Up && Prey.Foe : Loop.Gameplay != null && Loop.Gameplay.Health > 0f); } }
        /// <summary>Nobody it could go for: offline a bot on your team, in a room one without a hostile human.</summary>
        protected bool Friendly { get { return Runtime.Online ? !Prey.Foe : Runtime.PuppetFriend(Index); } }
        /// <summary>They cannot see you while a riff hides you.</summary>
        protected bool Hidden { get { return Runtime.Online ? AllNighter.SpeedNight.CannotSee(Prey.Actor, Prey.Local) : AllNighter.RiffMods.Unseen; } }
        /// <summary>The one it goes for sits at this headset.</summary>
        protected bool PreyIsYou { get { return !Runtime.Online || Prey.Local; } }

        // Who landed the hit that is being looked at: you, or for a room's host whoever it was.
        string by; Vector3 byFeet, byHead, byVelocity; bool byWarp, byLocal = true;
        internal void HitFrom(string actor, Vector3 feet, Vector3 head, Vector3 velocity, bool warp, bool local) { by = actor; byFeet = feet; byHead = head; byVelocity = velocity; byWarp = warp; byLocal = local; }
        bool ByFriend { get { return Runtime.Online && by != null && !byLocal; } }
        protected Vector3 HitterFeet { get { return ByFriend ? byFeet : Loop.Rig.FeetWorld; } }
        protected Vector3 HitterHead { get { return ByFriend ? byHead : Loop.Rig.Head.transform.position; } }
        protected Vector3 HitterChest { get { return HitterHead + Vector3.down * .42f; } }
        protected Vector3 HitterVelocity { get { return ByFriend ? byVelocity : Loop.Rig.MotionVelocity; } }
        protected bool HitterWarps { get { return ByFriend ? byWarp : SpeedHeat.Warping; } }
        /// <summary>Whoever landed the hit is thrown the way you would be.</summary>
        protected void TossHitter(Vector3 way, float speed) { if (ByFriend) SpeedRoomPlay.Toss(by, way.normalized * speed); else SpeedModifierBus.RaiseVelocityImpulse(way.normalized, speed); }
        /// <summary>The one it goes for is thrown.</summary>
        protected void TossPrey(Vector3 way, float speed) { if (PreyIsYou) SpeedModifierBus.RaiseVelocityImpulse(way.normalized, speed); else SpeedRoomPlay.Toss(Prey.Actor, way.normalized * speed); }
        protected string PreyActor { get { return Prey.Actor; } }
        /// <summary>The thud in your own ears when it was you it hit (a friend hears their own).</summary>
        protected void Thud(string sound, float volume) { if (PreyIsYou) SpeedModifierBus.RaiseSfx(sound, Vector3.zero, volume); }

        protected static Vector3 Flat(Vector3 v) { v.y = 0f; return v; }
        protected static float HeadingOf(Vector3 v) { return Mathf.Atan2(v.x, v.z) * Mathf.Rad2Deg; }
        protected static Vector3 Way(float heading) { float a = heading * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)); }

        internal static bool Floor(Vector3 at, float up, float down, out RaycastHit hit)
        {
            return Physics.Raycast(at + Vector3.up * up, Vector3.down, out hit, up + down, World, QueryTriggerInteraction.Ignore) && hit.normal.y > .45f;
        }
        internal static bool Clear(Vector3 from, Vector3 to, float radius = 0f)
        {
            Vector3 d = to - from; float l = d.magnitude; if (l < .01f) return true; RaycastHit hit;
            return radius > 0f ? !Physics.SphereCast(from, radius, d / l, out hit, l, World, QueryTriggerInteraction.Ignore) : !Physics.Raycast(from, d / l, l, World, QueryTriggerInteraction.Ignore);
        }
        internal bool Lost(Vector3 at) { var map = Loop.Map; return !float.IsFinite(at.sqrMagnitude) || map.IsBelowFallFailsafe(at.y) || at.y > map.Bounds.max.y + 120f; }

        /// <summary>A place with floor and headroom at a distance from a point, on about the level of near. More open places win.</summary>
        internal bool Place(Vector3 round, float near, float far, float towards, out Vector3 at, float headroom = 3f, float radius = .5f) { return Spot(Loop, round, near, far, towards, out at, headroom, radius); }
        internal static bool Spot(R23PlayableLoop loop, Vector3 round, float near, float far, float towards, out Vector3 at, float headroom = 3f, float radius = .5f)
        {
            at = Vector3.zero; float best = float.NegativeInfinity; var bounds = loop.Map.Bounds;
            for (int i = 0; i < 14; i++)
            {
                float turn = towards + (i % 2 == 0 ? 1f : -1f) * (i / 2) * 26f + Random.Range(-9f, 9f), r = Random.Range(near, far); Vector3 over = round + Way(turn) * r; RaycastHit hit;
                if (!bounds.Contains(new Vector3(over.x, bounds.center.y, over.z))) continue;
                // From high up for roofs and hills; every other try from eye level, so a room is not lost to the floor above it.
                bool low = i % 2 == 1 && Clear(round + Vector3.up * 1.4f, over + Vector3.up * 1.6f); if (!Floor(over, low ? 1.6f : 9f, 26f, out hit) || hit.normal.y < .7f) continue;
                Vector3 p = hit.point; if (loop.Map.IsBelowFallFailsafe(p.y) || Physics.CheckSphere(p + Vector3.up * (radius + .35f), radius, World, QueryTriggerInteraction.Ignore)) continue;
                if (Physics.Raycast(p + Vector3.up * .2f, Vector3.up, headroom, World, QueryTriggerInteraction.Ignore)) continue;
                float score = -i * .35f - Mathf.Abs(p.y - round.y) * .5f + (Clear(p + Vector3.up * 1.4f, round + Vector3.up * 1.4f) ? 4f : 0f);
                if (score > best) { best = score; at = p; }
            }
            return best > float.NegativeInfinity;
        }

        /// <summary>Hurts you if you stand there, and always sends you up and away: a hit from a boss is also a ride.</summary>
        protected bool Strike(float amount, Vector3 from, Vector3 fling, float speed)
        {
            if (!PlayerUp) return false;
            if (Runtime.Online) return SpeedRoomPlay.Strike("botmove/" + Index, Prey.Actor, amount, from, fling.sqrMagnitude > .01f ? fling.normalized * speed : Vector3.zero);
            float before = Loop.Gameplay.Health + Loop.Gameplay.Shield; Runtime.PuppetHit(Index, amount, from);
            if (fling.sqrMagnitude > .01f && Loop.Gameplay.Health > 0f) { SpeedModifierBus.RaiseVelocityImpulse(fling.normalized, speed); Loop.Rig.TopUpSkyjackPack(.6f); }
            return Loop.Gameplay.Health + Loop.Gameplay.Shield < before;
        }
    }
}
#endif
