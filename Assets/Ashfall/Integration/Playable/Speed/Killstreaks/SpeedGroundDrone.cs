#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed class SpeedGroundDrone
    {
        const float Duration = 35f, Speed = 14f, Range = 38f, BlastRadius = 7.5f;
        const float WheelRadius = .27f, HullClearance = .31f;
        const int TerrainMask = R26BotWorldUnity.Mask;
        static readonly float[] SteeringAngles = { 0, 28, -28, 57, -57, 93, -93, 150, -150 };
        static readonly float[] SpawnOffsets = { 0, -.9f, .9f };
        internal const float Kerb = .52f, StuckSeconds = 1.5f;
        const float AxleReach = .61f, StuckReach = 1.1f, HopSeconds = .5f;
        static readonly float[] HopReach = { 2.2f, 3.5f, 5f, 7f, 9f }, HopAngles = { 0, 35, -35, 70, -70, 110, -110, 150, -150 };
        Vector3 stuckAt, awayWay, hopFrom, hopTo;
        Quaternion hopTurnFrom, hopTurnTo;
        float stuckFor, away, hop;
        int turns;
        readonly SpeedDroneVisuals visuals;
        readonly Transform root, turret;
        readonly Transform[] wheels = new Transform[4];
        readonly Transform[] muzzles = new Transform[2];
        readonly Renderer tail;
        readonly LineRenderer laser, tracer;
        float health = 220f, age, shotDelay, tracerTime;
        float wheelAngle;
        int barrel;
        bool disposed;

        internal static SpeedGroundDrone Active { get; private set; }
        internal bool Alive => health > 0f && !disposed;
        internal Vector3 Position => root.position;
        internal Vector3 AimPoint => root.TransformPoint(0, .14f, 0);

        internal static bool TrySpawn(SpeedDroneVisuals visuals, Transform head, out SpeedGroundDrone drone)
        {
            Vector3 forward = Vector3.ProjectOnPlane(head.forward, Vector3.up);
            if (forward.sqrMagnitude < .01f) forward = Vector3.ProjectOnPlane(head.up, Vector3.up);
            forward.Normalize();
            var right = Vector3.Cross(Vector3.up, forward);
            foreach (float offset in SpawnOffsets)
            {
                var probe = head.position + forward * 2.5f + right * offset;
                if (!FindGround(probe + Vector3.up * .3f, 32f, out var ground)) continue;
                var at = ground.point + Vector3.up * HullClearance;
                var rotation = GroundRotation(forward, ground.normal);
                if (Physics.Linecast(head.position, at, TerrainMask, QueryTriggerInteraction.Ignore) ||
                    Physics.CheckBox(at + ground.normal * .30f, new Vector3(.67f, .28f, .92f), rotation,
                        TerrainMask, QueryTriggerInteraction.Ignore)) continue;
                drone = new SpeedGroundDrone(visuals, at, rotation);
                return true;
            }
            drone = null;
            return false;
        }

        SpeedGroundDrone(SpeedDroneVisuals visuals, Vector3 at, Quaternion rotation)
        {
            this.visuals = visuals;
            root = visuals.Node("Hunter-killer rover");
            root.SetPositionAndRotation(at, rotation);
            stuckAt = at;
            visuals.Part(root, "Blackened-steel chassis", PrimitiveType.Cube, visuals.Armor,
                new Vector3(0, .07f, 0), new Vector3(1.11f, .32f, 1.76f));
            visuals.Part(root, "Front impact wedge", PrimitiveType.Cube, visuals.Steel,
                new Vector3(0, .05f, .83f), new Vector3(1.08f, .25f, .44f), new Vector3(17f, 0, 0));
            visuals.Part(root, "Power pack", PrimitiveType.Cube, visuals.Steel,
                new Vector3(0, .22f, -.66f), new Vector3(.87f, .25f, .49f));
            tail = visuals.Part(root, "Volt tail lamp", PrimitiveType.Cube, visuals.Green,
                new Vector3(0, .26f, -.916f), new Vector3(.57f, .065f, .035f)).GetComponent<Renderer>();
            for (int i = 0; i < wheels.Length; i++) BuildWheel(i);

            turret = visuals.Node("Tracking turret", root);
            turret.localPosition = new Vector3(0, .39f, .15f);
            visuals.Part(turret, "Armored turret", PrimitiveType.Cube, visuals.Steel,
                Vector3.zero, new Vector3(.58f, .26f, .51f));
            for (int i = 0; i < muzzles.Length; i++)
            {
                float x = (i == 0 ? -1f : 1f) * .16f;
                visuals.Part(turret, "Barrel", PrimitiveType.Cylinder, visuals.Armor,
                    new Vector3(x, .045f, .38f), new Vector3(.095f, .29f, .095f), new Vector3(90, 0, 0));
                visuals.Part(turret, "Crimson brake", PrimitiveType.Cylinder, visuals.Red,
                    new Vector3(x, .045f, .66f), new Vector3(.112f, .035f, .112f), new Vector3(90, 0, 0));
                muzzles[i] = visuals.Node("Muzzle", turret);
                muzzles[i].localPosition = new Vector3(x, .045f, .70f);
            }
            laser = visuals.Line(turret, "Laser sight", visuals.Effects, .018f, 2);
            visuals.Tint(laser, SpeedDroneVisuals.Crimson, .68f);
            laser.enabled = false;
            tracer = visuals.Line(root, "Volt tracer", visuals.Effects, .055f, 2);
            tracer.useWorldSpace = true;
            tracer.enabled = false;
            Active = this;
        }

        void BuildWheel(int index)
        {
            int side = index % 2 == 0 ? -1 : 1;
            var wheel = wheels[index] = visuals.Node("Wheel", root);
            wheel.localPosition = new Vector3(.62f * side, -.035f, index < 2 ? .61f : -.61f);
            var axle = new Vector3(0, 0, 90);
            visuals.Part(wheel, "Rugged tire", PrimitiveType.Cylinder, visuals.Rubber,
                Vector3.zero, new Vector3(WheelRadius * 2, .14f, WheelRadius * 2), axle);
            visuals.Part(wheel, "Crimson rim", PrimitiveType.Cylinder, visuals.Red,
                new Vector3(.141f * side, 0, 0), new Vector3(.37f, .012f, .37f), axle);
            visuals.Part(wheel, "Steel hub", PrimitiveType.Cylinder, visuals.Steel,
                new Vector3(.157f * side, 0, 0), new Vector3(.25f, .014f, .25f), axle);
            for (int i = 0; i < 8; i++)
            {
                var tread = Quaternion.AngleAxis(45f * i, Vector3.right);
                visuals.Part(wheel, "Tread", PrimitiveType.Cube, visuals.Armor,
                    tread * (Vector3.up * WheelRadius), new Vector3(.26f, .048f, .105f), tread.eulerAngles);
            }
        }

        internal void TakeDamage(float amount) => health -= Mathf.Max(0f, amount);

        internal bool Step(float dt, R26BotRuntime bots, List<SpeedTargetInfo> targets)
        {
            age += dt;
            if (bots != null) bots.CollectLiveTargets(targets);
            else targets.Clear();
            bool hasTarget = TryNearest(targets, out var target, out float distance);
            if (!Alive || age >= Duration || distance <= 2.4f)
            {
                if (Alive && distance < BlastRadius)
                    bots?.ApplyKillstreakBlast(AimPoint, BlastRadius, 160f, "GROUND DRONE");
                if (!Alive || distance < BlastRadius) visuals.Explosion(AimPoint, BlastRadius);
                return false;
            }

            visuals.Tint(tail, SpeedDroneVisuals.Volt * (1.3f + .55f * Mathf.Sin(age * 9f)));
            if (hasTarget) DriveToward(target.Position - Position, dt);
            shotDelay -= dt;
            tracerTime -= dt;
            tracer.enabled = tracerTime > 0;
            laser.enabled = false;
            if (hasTarget) AimAndFire(target, dt, bots);
            return true;
        }

        bool TryNearest(List<SpeedTargetInfo> targets, out SpeedTargetInfo nearest, out float distance)
        {
            nearest = default;
            float closest = float.PositiveInfinity;
            foreach (var target in targets)
            {
                float squared = (AimPoint - TargetChest(target)).sqrMagnitude;
                if (squared >= closest) continue;
                closest = squared;
                nearest = target;
            }
            distance = Mathf.Sqrt(closest);
            return nearest.Alive;
        }

        static Vector3 TargetChest(SpeedTargetInfo info) => Vector3.Lerp(info.Position, info.HeadPosition, .64f);

        void AimAndFire(SpeedTargetInfo target, float dt, R26BotRuntime bots)
        {
            Vector3 point = TargetChest(target);
            Vector3 aim = point - turret.position;
            turret.rotation = Quaternion.RotateTowards(turret.rotation, Quaternion.LookRotation(aim, root.up), 510f * dt);
            var muzzle = muzzles[barrel].position;
            if ((point - muzzle).sqrMagnitude > Range * Range ||
                Physics.Linecast(muzzle, point, TerrainMask, QueryTriggerInteraction.Ignore) ||
                SkyRoads.SpeedSkyRoads.LineBlocked(muzzle, point)) return;   // item 13: trails are bulletproof

            laser.enabled = true;
            laser.SetPosition(0, turret.InverseTransformPoint(muzzle));
            laser.SetPosition(1, turret.InverseTransformPoint(point));
            if (shotDelay > 0 || Vector3.Angle(turret.forward, aim) > 8f) return;
            shotDelay = .2f;
            barrel = 1 - barrel;
            tracer.SetPosition(0, muzzle);
            tracer.SetPosition(1, point);
            visuals.Tint(tracer, (barrel == 0 ? SpeedDroneVisuals.Crimson : SpeedDroneVisuals.Volt) * 1.7f);
            tracer.enabled = true;
            tracerTime = .085f;
            bots.ApplyKillstreakDamage(target.BotIndex, 34f, point, "GROUND DRONE");
            SpeedModifierBus.RaiseSfx("ground_drone_fire", muzzle, .7f);
        }

        void DriveToward(Vector3 desired, float dt)
        {
            desired.y = 0;
            if (hop > 0) { Hop(dt); return; }
            if (away > 0) { away -= dt; desired = awayWay; }
            else if (desired.sqrMagnitude < .04f) return;
            var current = Vector3.ProjectOnPlane(root.forward, Vector3.up).normalized;
            var steering = Vector3.RotateTowards(current, desired.normalized, 4.2f * dt, 0);
            float step = Speed * dt;
            bool rolled = false;
            foreach (float steer in SteeringAngles)
            {
                var heading = Quaternion.AngleAxis(steer, Vector3.up) * steering;
                if (!Roll(heading, step, out var following, out var nextRotation)) continue;
                root.SetPositionAndRotation(following, Quaternion.RotateTowards(root.rotation, nextRotation, 500f * dt));
                wheelAngle = Mathf.Repeat(wheelAngle + step * Mathf.Rad2Deg / WheelRadius, 360f);
                foreach (var wheel in wheels) wheel.localRotation = Quaternion.Euler(wheelAngle, 0, 0);
                rolled = true;
                break;
            }
            if (!rolled) root.Rotate(Vector3.up, 125f * dt, Space.World);

            // 0.4.1 ("ground drone got stuck", between a rock and the arena wall): a second and a half without getting anywhere, and it
            // jumps round to open ground and drives off that way, longer every time, before it goes for its target again.
            if ((Position - stuckAt).sqrMagnitude > StuckReach * StuckReach) { stuckAt = Position; stuckFor = 0; return; }
            stuckFor += dt;
            if (stuckFor < StuckSeconds) return;
            stuckFor = 0;
            TurnRound(desired);
        }

        /// <summary>One step along a heading: over kerbs up to half a meter, never up a wall, off an edge or into a gap too tight for the hull.</summary>
        bool Roll(Vector3 heading, float step, out Vector3 following, out Quaternion rotation)
        {
            following = default; rotation = default;
            var probe = Position + heading * Mathf.Max(.9f, step);
            if (!FindGround(probe + Vector3.up * .8f, 2.15f, out var ahead)) return false;
            var next = Position + heading * step;
            if (!FindGround(next + Vector3.up * .8f, 2.15f, out var ground)) return false;
            if (ahead.point.y > Position.y + .48f) return false;

            // The wheels stand on what is under them: with the front axle up on a kerb the whole hull tilts over its edge.
            float floor = Position.y - HullClearance, height = ground.point.y;
            var normal = ground.normal;
            if (FindGround(next + heading * AxleReach + Vector3.up * .8f, 2.15f, out var front) &&
                FindGround(next - heading * AxleReach + Vector3.up * .8f, 2.15f, out var rear) && front.point.y - floor < Kerb + .3f)
            {
                float middle = (front.point.y + rear.point.y) * .5f;
                if (Mathf.Abs(middle - height) > .06f)
                {
                    height = Mathf.Max(height, middle);
                    normal = Vector3.Cross(front.point - rear.point, Vector3.Cross(Vector3.up, heading)).normalized;
                }
            }
            following = new Vector3(next.x, height + HullClearance, next.z);
            // Raise the chassis cast over short lips, then check the landing footprint. A tall face or a missing floor forces a turn.
            float rise = Mathf.Max(0, following.y - Position.y, Mathf.Min(ahead.point.y - floor, Kerb));
            var sweepOrigin = Position + Vector3.up * (.31f + rise);
            var sweepEnd = new Vector3(following.x, Mathf.Max(following.y, Position.y + rise) + .31f, following.z);
            if (Physics.SphereCast(sweepOrigin, .36f, (sweepEnd - sweepOrigin).normalized, out _,
                (sweepEnd - sweepOrigin).magnitude + .31f, TerrainMask, QueryTriggerInteraction.Ignore)) return false;
            rotation = GroundRotation(heading, normal);
            return Fits(following, normal, rotation);
        }

        static bool Fits(Vector3 at, Vector3 normal, Quaternion rotation) => !Physics.CheckBox(at + normal * .24f,
            new Vector3(.60f, .20f, .73f), rotation, TerrainMask, QueryTriggerInteraction.Ignore);

        void TurnRound(Vector3 wanted)
        {
            turns++;
            var back = Vector3.ProjectOnPlane(-(wanted.sqrMagnitude > .04f ? wanted : root.forward), Vector3.up).normalized;
            for (int wide = 0; wide < 2; wide++)
                foreach (float far in HopReach)
                    foreach (float turn in HopAngles)
                    {
                        // Every other time the other way round first, so it does not run into the same corner again.
                        var way = Quaternion.AngleAxis((turns & 1) == 0 ? turn : -turn, Vector3.up) * back;
                        if (!FindGround(Position + way * far + Vector3.up * (1.2f + far * .35f), 6f + far, out var ground) || ground.normal.y < .7f) continue;
                        var at = ground.point + Vector3.up * HullClearance;
                        var facing = GroundRotation(way, ground.normal);
                        if (!Fits(at, ground.normal, facing) || Room(at) < (wide == 0 ? 5 : 3)) continue;
                        // First only where it can jump in the open, later anywhere near.
                        if (wide == 0 && turns < 3 && Physics.Linecast(Position + Vector3.up * (1f + far * .2f), at + Vector3.up * .6f, TerrainMask, QueryTriggerInteraction.Ignore)) continue;
                        hopFrom = Position; hopTo = at; hopTurnFrom = root.rotation; hopTurnTo = facing; hop = HopSeconds;
                        awayWay = way; away = Mathf.Min(1.1f * turns, 4f);
                        return;
                    }
            // Nowhere to jump to: it backs off as well as it can.
            awayWay = back; away = 1f;
        }

        /// <summary>In how many of eight directions there is floor and no wall for the next meter and a half.</summary>
        static int Room(Vector3 at)
        {
            int open = 0;
            for (int i = 0; i < 8; i++)
            {
                var way = Quaternion.AngleAxis(i * 45f, Vector3.up) * Vector3.forward;
                if (!Physics.SphereCast(at + Vector3.up * .5f, .3f, way, out _, 1.5f, TerrainMask, QueryTriggerInteraction.Ignore) &&
                    FindGround(at + way * 1.5f + Vector3.up * .8f, 2.4f, out _)) open++;
            }
            return open;
        }

        void Hop(float dt)
        {
            hop -= dt;
            float t = 1f - Mathf.Clamp01(hop / HopSeconds);
            var at = Vector3.Lerp(hopFrom, hopTo, t) + Vector3.up * (Mathf.Sin(t * Mathf.PI) * (.7f + Vector3.Distance(hopFrom, hopTo) * .12f));
            root.SetPositionAndRotation(at, Quaternion.Slerp(hopTurnFrom, hopTurnTo, Mathf.SmoothStep(0, 1, t)));
            if (hop <= 0) { root.SetPositionAndRotation(hopTo, hopTurnTo); stuckAt = hopTo; }
        }

        /// <summary>You call it off (the killstreak gesture again): it goes up where it stands.</summary>
        internal void CallOff(R26BotRuntime bots)
        {
            if (!Alive) return;
            bots?.ApplyKillstreakBlast(AimPoint, BlastRadius, 160f, "GROUND DRONE");
            visuals.Explosion(AimPoint, BlastRadius);
            health = 0f;
        }

        static bool FindGround(Vector3 high, float depth, out RaycastHit ground)
        {
            return Physics.Raycast(high, Vector3.down, out ground, depth, TerrainMask, QueryTriggerInteraction.Ignore)
                && ground.normal.y >= .52f;
        }

        static Quaternion GroundRotation(Vector3 forward, Vector3 normal)
        {
            return Quaternion.LookRotation(Vector3.ProjectOnPlane(forward, normal), normal);
        }

        internal void Dispose()
        {
            disposed = true;
            if (Active == this) Active = null;
            root.gameObject.SetActive(false);
            Object.Destroy(root.gameObject);
        }
    }
}
#endif
