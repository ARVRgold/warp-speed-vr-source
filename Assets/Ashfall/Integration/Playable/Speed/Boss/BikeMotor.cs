#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.Boss
{
    /// <summary>
    /// A hoverbike without a rigidbody: it holds its height over whatever is under it, leans into turns, jumps ledges, drops off
    /// edges and scrapes along walls. RIOT, the night's riders and the thieves of RUNAWAYS all drive this.
    /// </summary>
    public sealed class BikeMotor
    {
        const float Hover = .42f, Gravity = 21f, Chest = .85f, Radius = .5f;
        public Vector3 At, Velocity; public float Heading, Speed, Lean; public bool Air;
        /// <summary>What it ran into this frame, and how fast it was going.</summary>
        public bool HitWall; public RaycastHit Wall; public float HitSpeed;
        /// <summary>No floor for this long.</summary>
        public float Falling; /// <summary>The map, for its water.</summary>
        public World.R23PlayableMap Map; public bool Wet; float lift; Vector3 up = Vector3.up;
        public Vector3 Forward { get { float a = Heading * Mathf.Deg2Rad; return new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)); } }
        /// <summary>The bike's own pose: nose with the slope, banked into the turn.</summary>
        public Quaternion Pose { get { Vector3 f = Vector3.ProjectOnPlane(Forward, up); return Quaternion.LookRotation(f.sqrMagnitude > .01f ? f : Forward, up) * Quaternion.Euler(0f, 0f, Lean); } }

        public void Set(Vector3 feet, float heading) { At = feet + Vector3.up * Hover; Heading = heading; Speed = 0f; lift = 0f; Falling = 0f; Air = false; Velocity = Vector3.zero; up = Vector3.up; HitWall = false; }

        /// <summary>heading and speed are what the rider wants. turn in degrees a second, accel in m/s each second, ledge: how high it may jump.</summary>
        public void Step(float dt, float heading, float speed, float turn, float accel, float ledge)
        {
            HitWall = false; if (!(dt > 0f)) return;
            float want = Mathf.DeltaAngle(Heading, heading), took = Mathf.Clamp(want, -turn * dt, turn * dt); Heading = Mathf.Repeat(Heading + took, 360f);
            Lean = Mathf.Lerp(Lean, Mathf.Clamp(-took / dt * .32f * Mathf.Clamp01(Speed / 14f), -38f, 38f), 1f - Mathf.Exp(-7f * dt));
            Speed = Mathf.MoveTowards(Speed, speed, (speed < Speed ? accel * 1.6f : accel) * dt);
            Vector3 before = At, f = Forward; float run = Speed * dt; RaycastHit hit;
            if (run > .0001f)
            {
                // Along the ground, not into it: a slope ahead is a road, a wall is a wall.
                Vector3 way = Vector3.ProjectOnPlane(f, up).normalized; if (way.sqrMagnitude < .5f) way = f;
                if (Physics.SphereCast(At + Vector3.up * Chest - way * .2f, Radius, way, out hit, run + .55f, BotPuppet.World, QueryTriggerInteraction.Ignore) && hit.normal.y < .5f && hit.distance > 0f)
                {
                    RaycastHit top; Vector3 over = At + f * 1.7f;
                    bool jump = ledge > 0f && Physics.Raycast(over + Vector3.up * (ledge + 1.2f), Vector3.down, out top, ledge + 1.2f, BotPuppet.World, QueryTriggerInteraction.Ignore) && top.normal.y > .6f && !Physics.CheckSphere(top.point + Vector3.up * 1.3f, .6f, BotPuppet.World, QueryTriggerInteraction.Ignore);
                    if (jump && !Air) { Physics.Raycast(over + Vector3.up * (ledge + 1.2f), Vector3.down, out top, ledge + 1.2f, BotPuppet.World, QueryTriggerInteraction.Ignore); float h = Mathf.Max(.4f, top.point.y - At.y + 1.1f); lift = Mathf.Max(lift, Mathf.Sqrt(2f * Gravity * h)); Air = true; }
                    if (!jump)
                    {
                        HitWall = true; Wall = hit; HitSpeed = Speed;
                        Vector3 n = hit.normal; n.y = 0f; n = n.sqrMagnitude > .001f ? n.normalized : -f; Vector3 slide = Vector3.ProjectOnPlane(way * run, n);
                        float free = Mathf.Max(0f, hit.distance - .25f); At += way * Mathf.Min(run, free); float l = slide.magnitude;
                        if (l > .001f && !Physics.SphereCast(At + Vector3.up * Chest, Radius * .8f, slide / l, out hit, l + .2f, BotPuppet.World, QueryTriggerInteraction.Ignore)) At += slide;
                        Speed *= Mathf.Exp(-5f * dt);
                    }
                }
                else At += way * run;
            }
            // Height: a spring over the floor, a fall where there is none.
            bool ground = Physics.Raycast(At + Vector3.up * 1.1f, Vector3.down, out hit, 60f, BotPuppet.World, QueryTriggerInteraction.Ignore) && hit.normal.y > .35f; float floor = ground ? hit.point.y : float.NegativeInfinity, pool; Vector3 normal = ground ? hit.normal : Vector3.up;
            Wet = Map != null && Map.WaterAt(At, 1.6f, out pool) && pool > floor; if (Wet) { Map.WaterAt(At, 1.6f, out pool); floor = pool; normal = Vector3.up; }
            if (ground || Wet)
            {
                float gap = At.y - (floor + Hover);
                if (lift <= 0f && gap < .9f + Speed * .02f) { Air = false; lift = 0f; At.y = Mathf.Lerp(At.y, floor + Hover, 1f - Mathf.Exp(-(gap < 0f ? 22f : 12f) * dt)); up = Vector3.Slerp(up, normal, 1f - Mathf.Exp(-9f * dt)); }
                else { Fall(dt); if (At.y < floor + Hover) { At.y = floor + Hover; lift = 0f; Air = false; } }
                Falling = gap > 25f ? Falling + dt : 0f;
            }
            else { Falling += dt; Fall(dt); }
            Velocity = (At - before) / dt; BikeVoice.Hear(At, Speed);
        }
        void Fall(float dt) { Air = true; lift = Mathf.Max(-32f, lift - Gravity * dt); RaycastHit roof; if (lift > 0f && Physics.Raycast(At + Vector3.up * 1.4f, Vector3.up, out roof, lift * dt + .4f, BotPuppet.World, QueryTriggerInteraction.Ignore)) lift = 0f; At.y += lift * dt; up = Vector3.Slerp(up, Vector3.up, 1f - Mathf.Exp(-2.5f * dt)); }
        /// <summary>Taken along: somebody else says where it is now (a leap, a road in the sky).</summary>
        public void Ride(Vector3 at, float dt)
        {
            Vector3 go = (at - At) / Mathf.Max(dt, .001f); At = at; Velocity = go; Air = true; lift = Mathf.Clamp(go.y, -20f, 12f); Falling = 0f; HitWall = false; float l = go.magnitude; BikeVoice.Hear(at, l); if (l < 2f) return;
            Speed = Mathf.Min(l, 60f); Vector3 flat = new Vector3(go.x, 0f, go.z); if (flat.sqrMagnitude < 1f) return; float to = Mathf.Atan2(go.x, go.z) * Mathf.Rad2Deg, turn = Mathf.DeltaAngle(Heading, to); Heading = Mathf.Repeat(Heading + turn * (1f - Mathf.Exp(-14f * dt)), 360f);
            Lean = Mathf.Lerp(Lean, Mathf.Clamp(-turn * 1.6f, -40f, 40f), 1f - Mathf.Exp(-7f * dt)); Vector3 right = Vector3.Cross(Vector3.up, flat).normalized; up = Vector3.Slerp(up, Vector3.Cross(go / l, right).normalized, 1f - Mathf.Exp(-10f * dt));
        }
        public void Hop(float speed) { lift = Mathf.Max(lift, speed); Air = true; }

        float steerAt = -1f, steer;
        /// <summary>The heading closest to a goal that has room ahead. Looks again ten times a second.</summary>
        public float Steer(Vector3 goal, float now)
        {
            Vector3 d = goal - At; d.y = 0f; float ideal = d.sqrMagnitude > .04f ? Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg : Heading;
            if (now < steerAt) return steer; steerAt = now + .1f; float look = Mathf.Clamp(Speed * .7f, 6f, 24f), best = float.NegativeInfinity; Vector3 from = At + Vector3.up * Chest; float dist = d.magnitude; if (dist < look) look = Mathf.Max(2.5f, dist);
            for (int i = 0; i < 9; i++)
            {
                float turn = (i % 2 == 0 ? 1f : -1f) * ((i + 1) / 2) * 24f, a = (ideal + turn) * Mathf.Deg2Rad; var way = new Vector3(Mathf.Sin(a), 0f, Mathf.Cos(a)); RaycastHit hit;
                float room = Physics.SphereCast(from, Radius, way, out hit, look, BotPuppet.World, QueryTriggerInteraction.Ignore) && hit.normal.y < .5f ? hit.distance : look;
                // An edge with nothing below is a wall too.
                if (room > 4f && !Physics.Raycast(from + way * Mathf.Min(room, 9f), Vector3.down, 30f, BotPuppet.World, QueryTriggerInteraction.Ignore)) room = Mathf.Min(room, 2f);
                float score = room / look * 100f - Mathf.Abs(turn) * .45f - Mathf.Abs(Mathf.DeltaAngle(Heading, ideal + turn)) * .12f;
                if (score > best) { best = score; steer = ideal + turn; }
                if (room >= look && i == 0) break;
            }
            return steer;
        }
    }
}
#endif
