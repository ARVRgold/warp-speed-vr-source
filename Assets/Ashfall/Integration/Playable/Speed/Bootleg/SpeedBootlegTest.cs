#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the editor smokes may see and do in a BOOTLEG.</summary>
    public static class SpeedBootlegTest
    {
        static SpeedBootleg B { get { return SpeedBootleg.Active; } }
        public static bool On { get { return B != null; } }
        public static string State { get { return B == null ? "no tape" : B.State; } }
        public static bool Yours { get { return SpeedBootleg.Yours; } }
        public static bool Loose { get { return B != null && B.Loose; } }
        public static bool Home { get { return B != null && B.AtHome; } }
        public static Vector3 At { get { return B == null ? Vector3.zero : B.At; } }
        public static Vector3 Velocity { get { return B == null ? Vector3.zero : B.HolderVelocity; } }
        public static string Holder { get { return B == null ? null : B.Holder; } }
        public static int Points { get { return B == null ? 0 : B.Carried; } }
        public static int Steals { get { return SpeedBootleg.Steals; } set { SpeedBootleg.Steals = SpeedBootleg.Knocks = SpeedBootleg.Throws = value; } }
        public static int Knocks { get { return SpeedBootleg.Knocks; } }
        public static bool Riding { get { return B != null && B.OnTheirRoad; } }
        public static int Team(R23PlayableLoop loop, bool mine) { return loop.OfflineScores == null ? 0 : loop.OfflineScores.TeamKills(mine ? loop.LocalMatchTeam : 1 - loop.LocalMatchTeam); }
        /// <summary>The chaser that is on your road (or the nearest one that comes).</summary>
        public static bool Chaser(out Vector3 at, out bool road)
        {
            at = Vector3.zero; road = false; var b = R26BotRuntime.Active; if (b == null) return false; bool any = false; for (int i = 0; i < b.BodyCount; i++) { var c = b.PuppetOf(i) as Chaser; if (c == null || any && !c.OnRoad) continue; any = true; at = c.Feet; road = c.OnRoad; if (road) return true; } return any;
        }
        public static bool Courier(out Vector3 at, out Vector3 way) { at = way = Vector3.zero; var b = R26BotRuntime.Active; if (b == null) return false; for (int i = 0; i < b.BodyCount; i++) { var c = b.PuppetOf(i) as Courier; if (c == null || b.PuppetFriend(i)) continue; at = c.Feet; way = Quaternion.Euler(0f, c.Yaw, 0f) * Vector3.forward; return true; } return false; }
        /// <summary>Puts it in somebody's hands: the first bot against you, or the first one with you.</summary>
        public static bool GiveBot(bool friend) { var b = R26BotRuntime.Active; if (B == null || b == null) return false; for (int i = 0; i < b.BodyCount; i++) { SpeedBootleg.Runner r; if (!b.ReadRunner(i, out r) || !r.Up || b.PuppetFriend(i) != friend) continue; B.Give(i); return true; } return false; }
        public static void GiveYou() { if (B != null) B.Give(-1); }
        public static bool FriendAt(out Vector3 at) { Vector3 going; return FriendAt(out at, out going); }
        public static bool FriendAt(out Vector3 at, out Vector3 going) { at = going = Vector3.zero; var b = R26BotRuntime.Active; if (b == null) return false; for (int i = 0; i < b.BodyCount; i++) { SpeedBootleg.Runner r; if (b.ReadRunner(i, out r) && r.Up && b.PuppetFriend(i)) { at = r.Feet; going = r.Velocity; return true; } } return false; }
        public static void Throw(Vector3 velocity) { if (Yours) B.Throw(velocity); }
        /// <summary>A place on the gold road, so far behind whoever has the tape.</summary>
        public static bool RoadBehind(float back, out Vector3 at, out Vector3 way) { at = way = Vector3.zero; if (B == null) return false; int dot = B.TrailNear(B.At, 90f, back); return dot >= 0 && B.TrailAt(dot + .5f, out at, out way); }
        public static string Riders { get { var b = R26BotRuntime.Active; string s = ""; if (b != null) for (int i = 0; i < b.BodyCount; i++) { var p = b.PuppetOf(i); if (p != null) s += p.GetType().Name + i + (b.PuppetFriend(i) ? "(us) " : "(them) "); } return s; } }
    }
}
#endif
