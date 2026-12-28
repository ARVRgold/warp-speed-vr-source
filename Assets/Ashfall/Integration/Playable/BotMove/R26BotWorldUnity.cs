#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.JumpPads;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.World;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    // The loaded map, as the bot core sees it: Unity physics queries against the map and what players have built.
    public sealed class R26BotWorldUnity : IR26BotWorld
    {
        // Map geometry (0), built panels (8) and the map's player-only collision (20). Never the ballistic-only
        // or foot-probe layers, the local player (10) or other actors.
        public const int Mask = (1 << 0) | (1 << 8) | (1 << R23PlayableMap.PlayerOnlyLayer);
        R26BotPad[] pads = new R26BotPad[0]; R26Vec min, max; float floorLimit;
        public int Queries;
        // F2: SPEED's floor boost pads and sky rings (the jump launchers join Pads, so routes use them too).
        public R26BotBoostMap Boosts = R26BotBoostMap.Empty;
        public int AuthoredPadCount { get; private set; }

        public void Bind(R23PlayableMap map, R23JumpPads jumpPads, SpeedBoostPads speed = null)
        {
            Bounds b = map.Bounds; min = V(b.min); max = V(b.max); floorLimit = map.FallFailsafeY;
            var source = jumpPads != null && jumpPads.Ready ? jumpPads.AuthoredPads : null; int authored = source == null ? 0 : source.Length, launchers = speed == null ? 0 : speed.JumpPadCount;
            pads = new R26BotPad[authored + launchers]; AuthoredPadCount = authored;
            for (int i = 0; i < authored; i++)
            {
                var pad = source[i].Pad; var n = new R26Vec(pad.Normal.X, pad.Normal.Y, pad.Normal.Z).Normalized;
                pads[i] = new R26BotPad { Centre = new R26Vec(pad.Center.X, pad.Center.Y, pad.Center.Z), Normal = n, Radius = (float)source[i].Radius, Speed = pad.Speed };
            }
            for (int i = 0; i < launchers; i++)
            {
                Vector3 pos, launch, normal; speed.GetJumpPad(i, out pos, out launch, out normal);
                pads[authored + i] = new R26BotPad { Centre = V(pos), Normal = V(normal).Normalized, Launch = V(launch).Normalized, Radius = SpeedBoostPads.JumpPadRadius + .45f, Speed = SpeedBoostPads.JumpPadSpeed };
            }
            Boosts = speed == null ? R26BotBoostMap.Empty : BoostMap(speed);
        }
        static R26BotBoostMap BoostMap(SpeedBoostPads speed)
        {
            var m = new R26BotBoostMap { Pads = new R26BotBoostPad[speed.PadCount], Rings = new R26BotRing[speed.RingCount] };
            for (int i = 0; i < m.Pads.Length; i++) { Vector3 p, f, r, n; speed.GetPad(i, out p, out f, out r, out n); m.Pads[i] = new R26BotBoostPad { Centre = V(p), Forward = V(f), Right = V(r), Normal = V(n) }; }
            for (int i = 0; i < m.Rings.Length; i++) { Vector3 c, n; speed.GetRing(i, out c, out n); m.Rings[i] = new R26BotRing { Centre = V(c), Normal = V(n) }; }
            m.PadWidth = SpeedBoostPads.PadWidth; m.PadLength = SpeedBoostPads.PadLength; m.PadImpulse = SpeedBoostPads.PadImpulse; m.PadDuration = SpeedBoostPads.PadDuration;
            m.PadSpeedMult = SpeedBoostPads.PadSpeedMult; m.PadThrust = SpeedBoostPads.PadThrust; m.PadMaxSpeed = SpeedBoostPads.PadMaxSpeed; m.PadDrag = SpeedBoostPads.PadDrag; m.PadCooldown = SpeedBoostPads.PadCooldown;
            m.RingRadius = SpeedBoostPads.RingRadius; m.RingImpulse = SpeedBoostPads.RingImpulse; m.RingDuration = SpeedBoostPads.RingDuration; m.RingSpeedMult = SpeedBoostPads.RingSpeedMult;
            m.RingThrust = SpeedBoostPads.RingThrust; m.RingMaxSpeed = SpeedBoostPads.RingMaxSpeed; m.RingDrag = SpeedBoostPads.RingDrag; m.RingCooldown = SpeedBoostPads.RingCooldown;
            m.SurgeSpeedMult = SpeedBoostSystem.TrackSurgeSpeedMult; m.SurgeHold = SpeedBoostSystem.TrackSurgeHold;
            return m;
        }
        public int PadCount { get { return pads.Length; } }
        public R26BotPad[] Pads { get { return pads; } }
        public float FloorLimit { get { return floorLimit; } }
        public void Extent(out R26Vec low, out R26Vec high) { low = min; high = max; }
        public bool Ray(R26Vec from, R26Vec to, out R26BotHit hit)
        {
            hit = new R26BotHit(); Vector3 a = U(from), d = U(to) - a; float length = d.magnitude; if (length < 1e-6f) return false; RaycastHit h; Queries++;
            if (!Physics.Raycast(a, d / length, out h, length, Mask, QueryTriggerInteraction.Ignore)) return false;
            return Fill(h, d, out hit);
        }
        public bool Sphere(R26Vec from, R26Vec to, float radius, out R26BotHit hit)
        {
            hit = new R26BotHit(); Vector3 a = U(from), d = U(to) - a; float length = d.magnitude; if (length < 1e-6f) return false; RaycastHit h; Queries++;
            if (!Physics.SphereCast(a, radius, d / length, out h, length, Mask, QueryTriggerInteraction.Ignore)) return false;
            return Fill(h, d, out hit);
        }
        public bool Capsule(R26Vec low, R26Vec high, float radius, R26Vec delta, out R26BotHit hit)
        {
            hit = new R26BotHit(); Vector3 d = U(delta); float length = d.magnitude; if (length < 1e-6f) return false; RaycastHit h; Queries++;
            if (!Physics.CapsuleCast(U(low), U(high), radius, d / length, out h, length, Mask, QueryTriggerInteraction.Ignore)) return false;
            return Fill(h, d, out hit);
        }
        public bool Touching(R26Vec centre, float radius) { Queries++; return Physics.CheckSphere(U(centre), radius, Mask, QueryTriggerInteraction.Ignore); }
        static bool Fill(RaycastHit h, Vector3 motion, out R26BotHit hit)
        {
            // Thin map sheets collide on both faces; make the normal face the mover whichever face answered.
            Vector3 n = h.normal; if (Vector3.Dot(n, motion) > 0) n = -n;
            hit = new R26BotHit { Distance = h.distance, Point = V(h.point), Normal = V(n) }; return true;
        }
        public static Vector3 U(R26Vec v) { return new Vector3(v.X, v.Y, v.Z); }
        public static R26Vec V(Vector3 v) { return new R26Vec(v.x, v.y, v.z); }
    }
}
#endif
