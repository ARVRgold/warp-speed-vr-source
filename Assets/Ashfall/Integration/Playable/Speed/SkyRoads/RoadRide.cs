#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.SkyRoads
{
    /// <summary>
    /// Being carried along somebody's road: you stay on its line and go where it goes, over whatever is parked on it. VANDAL's gold
    /// roads and the thieves' roads of RUNAWAYS both move you with this.
    /// </summary>
    public sealed class RoadRide
    {
        float hop = -9f;
        /// <summary>Being lifted over something, or just coming down from it: still on the road.</summary>
        internal bool Hopping { get { return hop > -.9f; } }
        /// <summary>Once a frame while it lasts. line: the point of the road to hold, a little over its surface; way: a unit vector. Returns how fast you really go that way.</summary>
        internal float Carry(R23PlayableLoop loop, Vector3 line, Vector3 way, float speed, float grip, float dt)
        {
            Vector3 feet = loop.Rig.FeetWorld, have = loop.Rig.MotionVelocity, want = way * speed + Vector3.ClampMagnitude((line - feet) * 5f, 16f); RaycastHit block;
            // A car on the road is a jump, not the end of the ride. Looked for early, so the jump is a gentle one; far away only what stands on the road itself counts, not the wall behind the next bend.
            float going = Mathf.Max(9f, Vector3.Dot(have, way)), look = Mathf.Clamp(going * .55f, 9f, 24f);
            bool ahead = Physics.SphereCast(feet + Vector3.up * .75f - way * .4f, .42f, way, out block, look, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore) && block.normal.y < .6f, inside = Physics.CheckSphere(feet + Vector3.up * .85f + way * .5f, .5f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore);
            if (ahead && block.distance > 9f) { int b; Vector3 f, c; ahead = SpeedSkyRoads.BotRoadUnder(block.point, 4f, .8f, out b, out f, out c); }
            if (ahead || inside)
            {
                // As high as it is, by the time you are there: a jump over a car must not end on a roof.
                float far = ahead && !inside ? block.distance : .5f, time = Mathf.Max(.07f, far / going), high = 3f; Vector3 spot = ahead ? block.point : feet + way * .8f; RaycastHit top;
                if (Physics.Raycast(new Vector3(spot.x, feet.y + 9f, spot.z) + way * .35f, Vector3.down, out top, 9.5f, BotMove.R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) high = top.point.y - feet.y;
                float rise = Mathf.Clamp((Mathf.Clamp(high, 0f, 8f) + .45f) / time + 6f * time, 4f, 24f); if (have.y < rise) { SpeedModifierBus.RaiseVelocityImpulse(Vector3.up, rise - have.y); have.y = rise; } want.y = Mathf.Max(want.y, have.y); hop = .16f;
            }
            else
            {
                // Over it: the rest of the lift is taken back, or a jump over a car would end on a roof.
                if (hop > 0f && have.y > 4f) { float less = (have.y - 4f) * (1f - Mathf.Exp(-22f * dt)); SpeedModifierBus.RaiseVelocityImpulse(Vector3.down, less); have.y -= less; }
                if ((hop -= dt) > 0f) want.y = Mathf.Max(want.y, 0f);
            }
            Vector3 push = (want - have) * (1f - Mathf.Exp(-grip * dt)); if (push.sqrMagnitude > .0001f) SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude); return Vector3.Dot(have, way);
        }
        internal void Let() { hop = -9f; }
    }
}
#endif
