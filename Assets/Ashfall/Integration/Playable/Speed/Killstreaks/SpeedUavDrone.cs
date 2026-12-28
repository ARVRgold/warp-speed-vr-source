#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    internal sealed class SpeedUavDrone
    {
        const float Duration = 25f, PingInterval = 2.5f;
        readonly SpeedDroneVisuals visuals;
        readonly Transform root, aircraft;
        readonly Renderer leftStrobe, rightStrobe, scanner;
        readonly LineRenderer pulse;
        readonly LineRenderer[] markers = new LineRenderer[R26BotRuntime.MaximumBots];
        readonly Vector3 center;
        readonly float orbitRadius, pulseRadius;
        float age, pulseAge = PingInterval;
        // Warp Speed playtest 1: "you should be able to grab the UAV and ride it". A tow bar on two chains hangs under
        // the wing; its collider is a rideable R26CyberCar under the map root, so the existing climbing grab carries a
        // hand anchored on it along the orbit and keeps the UAV's velocity when you let go. Local only: the UAV is not
        // networked (killstreaks run offline and for a LAN host), so other players see the rider fly but not the drone.
        readonly World.R26CyberCar ride;
        readonly Renderer towBar;
        static readonly Vector3 BarCenter = new Vector3(0f, -1.85f, .15f);
        const float BarHalfSpan = .85f, ChainX = .72f;

        internal float Remaining => Mathf.Max(0, Duration - age);

        internal SpeedUavDrone(SpeedDroneVisuals visuals, Bounds arena, Transform mapRoot = null)
        {
            this.visuals = visuals;
            center = new Vector3(arena.center.x, arena.center.y, arena.center.z);
            pulseRadius = Mathf.Max(35f, new Vector2(arena.extents.x, arena.extents.z).magnitude);
            orbitRadius = Mathf.Clamp(pulseRadius * .45f, 24f, 90f);
            root = visuals.Node("Recon UAV and beacons");
            aircraft = visuals.Node("Stealth flying wing", root);
            BuildWing(visuals, aircraft);
            visuals.Part(aircraft, "Dorsal armor spine", PrimitiveType.Cube, visuals.Steel,
                new Vector3(0, .24f, .12f), new Vector3(1.05f, .24f, 3.2f));
            visuals.Part(aircraft, "Scanner gimbal", PrimitiveType.Sphere, visuals.Steel,
                new Vector3(0, -.34f, .78f), new Vector3(.78f, .53f, 1.02f));
            scanner = visuals.Part(aircraft, "SpeedDroneVisuals.Crimson scanner lens", PrimitiveType.Sphere, visuals.Red,
                new Vector3(0, -.54f, .93f), new Vector3(.48f, .23f, .55f)).GetComponent<Renderer>();
            leftStrobe = Wingtip(-1, visuals.Red);
            rightStrobe = Wingtip(1, visuals.Green);
            towBar = BuildTowBar(visuals, aircraft);
            if (mapRoot != null)
            {
                var body = new GameObject("UAV tow bar (rideable)");
                body.layer = 0;
                body.transform.SetParent(mapRoot, false);
                ride = body.AddComponent<World.R26CyberCar>();
                ride.InitializeRide(
                    new[] { BarCenter, new Vector3(-ChainX, -1.05f, .15f), new Vector3(ChainX, -1.05f, .15f) },
                    new[] { new Vector3(BarHalfSpan * 2f + .1f, .17f, .17f), new Vector3(.12f, 1.5f, .12f), new Vector3(.12f, 1.5f, .12f) });
            }
            pulse = visuals.Ring(root, "Radar sweep", visuals.Effects, .2f);
            pulse.transform.position = center + Vector3.up * .3f;
            pulse.enabled = false;
            MoveAircraft();
        }

        static Renderer BuildTowBar(SpeedDroneVisuals visuals, Transform aircraft)
        {
            for (int side = -1; side <= 1; side += 2)
                visuals.Part(aircraft, "Tow chain", PrimitiveType.Cylinder, visuals.Rubber,
                    new Vector3(side * ChainX, -1.05f, .15f), new Vector3(.045f, .78f, .045f));
            visuals.Part(aircraft, "Chain hardpoint", PrimitiveType.Cube, visuals.Steel,
                new Vector3(0f, -.27f, .15f), new Vector3(1.7f, .1f, .16f));
            for (int side = -1; side <= 1; side += 2)
                visuals.Part(aircraft, "Bar end cap", PrimitiveType.Cylinder, visuals.Steel,
                    new Vector3(side * (BarHalfSpan + .02f), BarCenter.y, BarCenter.z), new Vector3(.14f, .05f, .14f), new Vector3(0f, 0f, 90f));
            // The grab bar itself glows volt (pulsing in Step) so it reads as something to catch.
            return visuals.Part(aircraft, "Rideable tow bar", PrimitiveType.Cylinder, visuals.Green,
                BarCenter, new Vector3(.085f, BarHalfSpan, .085f), new Vector3(0f, 0f, 90f)).GetComponent<Renderer>();
        }

        Renderer Wingtip(int side, Material material)
        {
            return visuals.Part(aircraft, "Wingtip strobe", PrimitiveType.Cube, material,
                new Vector3(side * 4.5f, .02f, -1.12f), new Vector3(.55f, .20f, .48f),
                new Vector3(0, side * 35f, 0)).GetComponent<Renderer>();
        }

        static void BuildWing(SpeedDroneVisuals visuals, Transform aircraft)
        {
            var outline = new[]
            {
                new Vector3(0, 0, 2.6f), new Vector3(-4.8f, 0, -1.20f), new Vector3(-3.7f, 0, -1.65f),
                new Vector3(-2.55f, 0, -1.45f), new Vector3(-1.15f, 0, -2.16f), new Vector3(0, 0, -1.65f),
                new Vector3(1.15f, 0, -2.16f), new Vector3(2.55f, 0, -1.45f),
                new Vector3(3.7f, 0, -1.65f), new Vector3(4.8f, 0, -1.20f),
            };
            int count = outline.Length;
            var vertices = new Vector3[2 * count + 2];
            int top = 2 * count, underside = top + 1;
            vertices[top] = new Vector3(0, .31f, -.62f);
            vertices[underside] = new Vector3(0, -.24f, -.62f);
            var triangles = new int[count * 12];
            for (int i = 0; i < count; i++)
            {
                vertices[i] = outline[i] + Vector3.up * .08f;
                vertices[count + i] = outline[i] - Vector3.up * .08f;
                int next = (i + 1) % count, t = i * 12;
                triangles[t] = top; triangles[t + 1] = next; triangles[t + 2] = i;
                triangles[t + 3] = underside; triangles[t + 4] = count + i; triangles[t + 5] = count + next;
                triangles[t + 6] = i; triangles[t + 7] = next; triangles[t + 8] = count + next;
                triangles[t + 9] = i; triangles[t + 10] = count + next; triangles[t + 11] = count + i;
            }
            visuals.Mesh(aircraft, "Faceted carbon delta wing", visuals.Armor, vertices, triangles);
        }

        internal bool Step(float dt, R23VRRig rig, R26BotRuntime bots, List<SpeedTargetInfo> targets)
        {
            float previousAge = age;
            age += dt;
            if (Remaining <= 0f) return false;
            MoveAircraft();
            var eye = rig.Head.transform;
            if ((int)(age / PingInterval) > (int)(previousAge / PingInterval))
            {
                pulseAge = 0;
                SpeedModifierBus.RaiseSfx("uav_ping", eye.position, .55f);
            }
            pulseAge += dt;
            float progress = Mathf.Clamp01(pulseAge / PingInterval);
            pulse.enabled = progress < 1;
            pulse.transform.localScale = Vector3.one * Mathf.Lerp(1, pulseRadius, progress);
            visuals.Tint(pulse, SpeedDroneVisuals.Crimson, .75f * (1 - progress));

            bots?.CollectLiveTargets(targets);
            int count = bots != null ? targets.Count : 0;
            float breathe = .5f + .5f * Mathf.Sin(age * 7f);
            for (int i = 0; i < count; i++)
            {
                var target = targets[i];
                var marker = markers[i] ?? (markers[i] = CreateMarker());
                marker.enabled = true;
                var anchor = marker.transform;
                anchor.position = target.HeadPosition + Vector3.up * .62f;
                var fromEye = anchor.position - eye.position;
                if (fromEye.sqrMagnitude > .01f) anchor.rotation = Quaternion.LookRotation(fromEye);
                anchor.localScale = Vector3.one * Mathf.Clamp(fromEye.magnitude * .015f, .55f, 3f);
                visuals.Tint(marker, SpeedDroneVisuals.Crimson * (1.1f + .7f * breathe), .70f + .30f * breathe);
            }
            for (int i = count; i < markers.Length; i++)
                if (markers[i] != null) markers[i].enabled = false;
            return true;
        }

        void MoveAircraft()
        {
            float angle = age * .29f;
            aircraft.position = center + new Vector3(Mathf.Cos(angle) * orbitRadius,
                55f + 10f * Mathf.Sin(angle * 1.5f), Mathf.Sin(angle) * orbitRadius);
            aircraft.rotation = Quaternion.LookRotation(new Vector3(-Mathf.Sin(angle), 0, Mathf.Cos(angle))) *
                Quaternion.Euler(3f, 0, -18f);
            visuals.Tint(leftStrobe, SpeedDroneVisuals.Crimson * (Mathf.Repeat(age * 2f, 1) < .24f ? 3f : .65f));
            visuals.Tint(rightStrobe, SpeedDroneVisuals.Volt * (Mathf.Repeat(age * 2f + .5f, 1) < .24f ? 3f : .65f));
            visuals.Tint(scanner, SpeedDroneVisuals.Crimson * (1.4f + .6f * Mathf.Sin(age * 5f)));
            if (towBar != null) visuals.Tint(towBar, SpeedDroneVisuals.Volt * (1.2f + .8f * Mathf.Sin(age * 6f)));
            if (ride != null) ride.Ride(aircraft.position, aircraft.rotation);
        }

        LineRenderer CreateMarker()
        {
            var diamond = visuals.Line(root, "Through-wall recon diamond", visuals.Overlay, .055f, 12);
            var top = new Vector3(0, .57f, 0);
            var bottom = new Vector3(0, -.57f, 0);
            var left = new Vector3(-.43f, 0, 0);
            var right = new Vector3(.43f, 0, 0);
            var near = new Vector3(.13f, 0, -.21f);
            var far = new Vector3(-.13f, 0, .21f);
            diamond.SetPositions(new[] { top, right, bottom, left, top, near, bottom, far, top, far, left, near });
            return diamond;
        }

        internal void Dispose()
        {
            if (ride != null)
            {
                ride.EndRide();
                ride.gameObject.SetActive(false);
                Object.Destroy(ride.gameObject);
            }
            root.gameObject.SetActive(false);
            Object.Destroy(root.gameObject);
        }
    }
}
#endif
