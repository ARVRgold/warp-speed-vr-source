#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Progression;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// What your flying did during one race, match or night: top speed, the longest glide without the jetpack, the lowest pass,
    /// the biggest climb, metres of road laid, WARPs. The jacket's flight patches and the WARP XP read it (0.3.0 spec 8.3, 17.2).
    /// </summary>
    public static class FlightLog
    {
        public static float TopSpeed { get; private set; }
        public static float LongestGlide { get; private set; }
        public static float LowPass { get; private set; }
        public static float BiggestClimb { get; private set; }
        public static float RoadMetres { get; private set; }
        public static int Warps { get; private set; }
        public static int Ultralights { get; private set; }
        /// <summary>Everybody you brought back, and how many of them were people.</summary>
        public static int Revives { get; private set; }
        public static int FriendRevives { get; private set; }

        const float LowHeight = 2f, LowSpeed = 50f, FastestReal = 140f;
        static float glide, low, lowest, probe; static bool gliding, isLow, hooked;

        public static void Begin()
        {
            TopSpeed = LongestGlide = LowPass = BiggestClimb = RoadMetres = 0f; Warps = Ultralights = Revives = FriendRevives = 0;
            glide = low = probe = 0f; gliding = isLow = false;
            if (!hooked) { hooked = true; SpeedHeat.WarpStarted += delegate { Warps++; }; }
        }
        public static void NoteUltralight() { Ultralights++; }
        public static void NoteRevive() { Revives++; }
        public static void NoteFriendRevive() { FriendRevives++; }
        /// <summary>You were put somewhere else (respawn, back on the course): nothing carries over the jump.</summary>
        public static void Cut() { gliding = false; glide = low = 0f; isLow = false; }

        public static void Step(float dt, R23VRRig rig)
        {
            if (rig == null || !(dt > 0f)) return;
            Vector3 v = rig.MotionVelocity; float speed = v.magnitude;
            if (!float.IsFinite(speed) || speed > FastestReal || rig.PilotSeated) { Cut(); return; }
            bool air = !rig.Supported;
            if (speed > TopSpeed) TopSpeed = speed;
            if (air && (rig.IsGliding || rig.Jetting || rig.FlightArmsSpread && speed > 6f)) RoadMetres += speed * dt;
            // One glide: from leaving the ground (or letting go of the jet) to touching something or using the jet again.
            float height = rig.FeetWorld.y;
            if (air && !rig.Jetting && speed > 4f)
            {
                if (!gliding) { gliding = true; glide = 0f; lowest = height; }
                glide += dt; if (height < lowest) lowest = height;
                if (glide > LongestGlide) LongestGlide = glide;
                if (height - lowest > BiggestClimb) BiggestClimb = height - lowest;
            }
            else gliding = false;
            probe -= dt;
            if (probe <= 0f)
            {
                probe = .05f; RaycastHit hit;
                isLow = air && speed >= LowSpeed && Physics.Raycast(rig.FeetWorld + Vector3.up * .2f, Vector3.down, out hit, LowHeight + .2f, 1 << 0 | 1 << 8, QueryTriggerInteraction.Ignore);
            }
            low = isLow ? low + dt : 0f;
            if (low > LowPass) LowPass = low;
        }

        public static void Fill(ProgressionEvent e)
        {
            e.Warps = Warps;
            e.Max("top_speed", TopSpeed); e.Max("longest_glide", LongestGlide); e.Max("low_pass", LowPass); e.Max("biggest_climb", BiggestClimb);
            e.Sum("road_m", RoadMetres); e.Sum("ultralights", Ultralights);
            if (Revives > e.Revives) e.Revives = Revives; e.Sum("friend_revives", FriendRevives);
        }
    }
}
#endif
