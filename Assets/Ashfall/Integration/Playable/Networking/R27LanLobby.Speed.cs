using System;
using Ashfall.Core;
namespace Ashfall.Integration.Playable.Networking
{
    // SPEED F1 fix pass (LAN kill loop).
    //  - Momentum damage: the host scales a human attacker's bullet and melee damage by the same curve the
    //    headset shows (1x at 6 m/s rising to 2x at 34 m/s, R23VRRig.PublishFlightTelemetry). Speed is
    //    measured from the attacker's host-validated raw tracking (root motion over ~0.2 s around the
    //    launch time), so the host stays authoritative and the client never sends a multiplier.
    //  - Killstreak damage: a host killstreak hurts host bots through ApplyCombatDamageAt, so health,
    //    kills, scores and hit confirms replicate like any other hit. Guests have no request message for
    //    this yet; SpeedKillstreakManager stays off for guests (see campaign/speed/fixes/LOG.md).
    // The hook is a partial call declared in R24LanLobby.Combat.cs, so a harness without this file
    // compiles it out.
    public sealed partial class R24LanLobby
    {
        // Samples carry host arrival time, so Wi-Fi jitter can shrink one gap; two windows, smaller estimate wins.
        const double SpeedMomentumWindow = .2, SpeedMomentumWindowLong = .4, SpeedMomentumMinGap = .15, SpeedMomentumStale = .5;
        const float SpeedMomentumFloor = 6f, SpeedMomentumSpan = 28f;
        public int SpeedMomentumScaledHits { get; private set; }
        public int SpeedKillstreakHits { get; private set; }

        partial void SpeedMomentumScale(string attacker, string target, double at, ref float amount)
        {
            if (!(amount > 0) || float.IsInfinity(amount)) return;
            float multiplier = HostMomentumMultiplier(attacker, target, at);
            if (multiplier > 1f) { amount *= multiplier; SpeedMomentumScaledHits++; }
        }

        float HostMomentumMultiplier(string attacker, string target, double at)
        {
            if (attacker == null || attacker == target || IsBotActor(attacker) || Double.IsNaN(at) || Double.IsInfinity(at)) return 1f;
            R24LanRawTrackingHistory history;
            if (!rawTracking.TryGetValue(attacker, out history) || history.Count < 2) return 1f;
            R24LanRawTrackingSample late;
            if (!history.TryNearest(at, out late) || Math.Abs(late.Time - at) > SpeedMomentumStale) return 1f;
            double shortSpeed = WindowSpeed(history, late, SpeedMomentumWindow), longSpeed = WindowSpeed(history, late, SpeedMomentumWindowLong);
            double speed = Math.Min(shortSpeed, longSpeed);
            if (Double.IsNaN(speed) || Double.IsInfinity(speed)) return 1f;
            return 1f + (float)Math.Max(0, Math.Min(1, (speed - SpeedMomentumFloor) / SpeedMomentumSpan));
        }

        static double WindowSpeed(R24LanRawTrackingHistory history, R24LanRawTrackingSample late, double window)
        {
            R24LanRawTrackingSample early;
            if (!history.TryNearest(late.Time - window, out early)) return Double.NaN;
            double dt = late.Time - early.Time;
            if (dt < SpeedMomentumMinGap) return Double.NaN;
            Float3 a = early.Pose.Root.Position, b = late.Pose.Root.Position;
            double x = (double)b.X - a.X, y = (double)b.Y - a.Y, z = (double)b.Z - a.Z;
            return Math.Sqrt(x * x + y * y + z * z) / dt;
        }

        /// <summary>Host only: a host killstreak (ground drone gun, drone blast) damaging a live host bot.</summary>
        public bool ApplyHostKillstreakDamage(string botActor, float amount, Float3 point)
        {
            Check();
            if (State != R24LanLobbyState.Hosting || !CombatLive || OwnActor == null || botActor == null ||
                !hostBotByActor.ContainsKey(botActor) || !(amount > 0) || float.IsInfinity(amount) || !point.IsFinite) return false;
            StatsBefore(botActor);
            bool applied = ApplyCombatDamageAt(OwnActor, botActor, amount, false, int.MinValue, 1, point, null, point);
            StatsAfter(OwnActor, botActor, "killstreak", 0, clock.Now, false, 1, int.MinValue, applied);
            if (applied) SpeedKillstreakHits++;
            return applied;
        }
    }
}
