#if UNITY_6000_0_OR_NEWER
using System;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed.AllNighter
{
    /// <summary>
    /// The few numbers the riffs change inside the game's own code (guns, damage, pickups, sight). Neutral outside an
    /// ALL-NIGHTER: <see cref="SpeedNight"/> writes them every frame while a night is on and clears them when it ends.
    /// </summary>
    public static class RiffMods
    {
        /// <summary>REDLINE: how far speed damage goes up (2 = the normal top).</summary>
        public static float MomentumCap = 2f;
        /// <summary>DOUBLE TIME: guns run this much faster.</summary>
        public static float FireRate = 1f;
        /// <summary>MERCH TABLE: seconds until a pickup is back.</summary>
        public static float PickupSeconds = SpeedBoostPickups.RespawnSeconds;
        /// <summary>GHOST NOTE: they cannot see you.</summary>
        public static bool Unseen;
        /// <summary>Share of the kills that leave health behind (1 = all, as in a match).</summary>
        public static float DropShare = 1f;
        /// <summary>DOWNSTROKE: multiplies the damage of a player shot (volley id, or 0 for a blade) that hit a bot.</summary>
        public static Func<long, float> ShotScale;
        /// <summary>SECOND ENCORE: true when this hit would have been the last one and the night says no.</summary>
        public static Func<float, bool> CheatDeath;
        /// <summary>One of your bullets hit something: volley, where, and whether it was your own road.</summary>
        public static Action<long, Vector3, bool> BulletLanded;
        /// <summary>You hurt a bot: index, damage dealt, headshot, killed, where.</summary>
        public static Action<int, float, bool, bool, Vector3> Hurt;

        public static void Clear()
        {
            MomentumCap = 2f; FireRate = 1f; PickupSeconds = SpeedBoostPickups.RespawnSeconds; Unseen = false; DropShare = 1f;
            ShotScale = null; CheatDeath = null; BulletLanded = null; Hurt = null;
        }
    }
}
#endif
