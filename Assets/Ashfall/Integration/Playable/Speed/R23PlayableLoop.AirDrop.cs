#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable
{
    public sealed partial class R23VRRig
    {
        Vector3? airSpawn; float airSpawnWait;
        // The wings an air spawn opens are not a latch you set, so your first press must not fold them: holding the button
        // flies on, a quick tap keeps them open. Only a tap after AirGlideTapSeconds folds them, like any later tap.
        const float AirGlideTapSeconds = 1.5f;
        bool airGlide, airGlideFold; float airGlideAge;

        /// <summary>0.3.0: a spawn in the air, already gliding. The push lands on the first frame the rig may fly, so a
        /// headset that takes a moment to report its hands does not lose it.</summary>
        public void SetAirSpawn(Vector3 location, Vector3 velocity)
        {
            SetSpawn(location, location + velocity);
            airSpawn = velocity; airSpawnWait = 0f;
        }

        void StepAirSpawn(bool eligible, bool xr, float seconds)
        {
            if (!airSpawn.HasValue) return;
            airSpawnWait += seconds;
            if (eligible || !xr && !grounded)
            {
                flightImpulse += airSpawn.Value; airSpawn = null;
                if (eligible)
                {
                    buttonGlideLatched = airGlide = true; airGlideAge = 0f;
                    // A race puts you back in the air: the wings are open, and Y pressed out of habit in the first second flies on (0.5.5). Before, it folded them, the boost went up instead of forward, and one missed ring became ten.
                    raceAir = RaceWingsAfter; raceFoldHeld = 0f; raceFoldFree = RaceFolded = false;
                    // The jet lights again under a thumb that never let go. Triggers still have to be released first.
                    if (RaceWings || LeftInput.Trigger <= .2f && RightInput.Trigger <= .2f) traversalRearm = false; // no guns in a race (0.5.5): a held trigger must not keep the boost off
                }
            }
            else if (airSpawnWait > 2f || grounded) airSpawn = null;
        }
    }

    public sealed partial class R23PlayableLoop
    {
        readonly List<SpeedTargetInfo> airDropTargets = new List<SpeedTargetInfo>(16);
        const float AirDropSpeed = 25f;

        /// <summary>Lifts a checked standing spawn into open air above it and aims it at the fight. False where there is
        /// no headroom at all (then the ordinary spawn stands).</summary>
        bool TryAirDrop(Vector3 feet, out Vector3 start, out Vector3 velocity)
        {
            start = feet; velocity = Vector3.zero;
            if (!SpeedToybox.AirDrop || ActualMatchRules == null || ActualMatchRules.Mode == "revive" || Heist != null || Pit != null || Rig == null || Map == null) return false;
            const int mask = 1 << 0 | 1 << 8;
            RaycastHit hit;
            float ceiling = Physics.SphereCast(feet + Vector3.up * 1.2f, .5f, Vector3.up, out hit, 40f, mask, QueryTriggerInteraction.Ignore) ? hit.distance + 1.2f : 41f;
            float rise = Mathf.Min(26f, ceiling - 3.4f);
            if (rise < 2.5f) return false;
            start = feet + Vector3.up * rise;

            // The fight: the nearest live enemy, else the middle of the map.
            Vector3 goal = Map.Bounds.center;
            var bots = R26BotRuntime.Active;
            if (bots != null)
            {
                bots.CollectLiveTargets(airDropTargets); float best = float.MaxValue;
                for (int i = 0; i < airDropTargets.Count; i++)
                {
                    float d = (airDropTargets[i].Position - start).sqrMagnitude;
                    if (d < best) { best = d; goal = airDropTargets[i].Position; }
                }
            }
            Vector3 toward = goal - start; toward.y = 0f; toward = toward.sqrMagnitude > 1f ? toward.normalized : Vector3.forward;
            float bestScore = float.NegativeInfinity; Vector3 way = toward; float clear = 0f;
            for (int i = 0; i < 12; i++)
            {
                Vector3 dir = Quaternion.Euler(0f, i * 30f, 0f) * toward;
                float open = Physics.SphereCast(start + Vector3.up, .8f, dir, out hit, 60f, mask, QueryTriggerInteraction.Ignore) ? hit.distance : 60f;
                float score = open + 24f * Vector3.Dot(dir, toward);
                if (score > bestScore) { bestScore = score; way = dir; clear = open; }
            }
            // Shorter rooms get a gentler push, so the first thing you do is steer, not brake.
            velocity = way * Mathf.Clamp(clear * .9f, 9f, AirDropSpeed) + Vector3.down * 1.5f;
            return true;
        }

        void PlaceRespawn(Vector3 feet)
        {
            if (SpeedShow.Current != null && SpeedShow.Current.Return()) return;
            Vector3 start, velocity;
            if (TryAirDrop(feet, out start, out velocity))
            {
                Rig.SetAirSpawn(start, velocity);
                SpeedModifierBus.RaiseSfx("respawn_drop", Vector3.zero, .7f);
            }
            else Rig.SetSpawn(feet, Map.Bounds.center);
        }
    }
}
#endif
