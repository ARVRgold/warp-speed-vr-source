#if UNITY_6000_0_OR_NEWER
using UnityEngine;

namespace Ashfall.Integration.Playable.HandsWeapons
{
    // 1.0.4 motion damping: a speed-adaptive (One Euro) orientation filter.
    // The old filter was a fixed one-pole low-pass (96 ms at 100%), so every steady
    // swing lagged by speed x 96 ms. This one smooths heavily only while the hand is
    // nearly still (tremor and tracking jitter) and opens up as the aim moves, so
    // tracking and flicks keep ~0.2 degrees of lag or less.
    // damping is the MOTION DAMPING slider (0..2): 0 is raw, higher smooths more.
    internal struct R27AimFilter
    {
        internal const float MinCutoffHz = 1.6f, BetaHzPerDegree = .8f, VelocityCutoffHz = 4f, ScopedScale = 1.5f;
        Quaternion value, previous;
        Vector3 velocity;
        bool ready;

        public bool Ready { get { return ready; } }
        public Quaternion Value { get { return value; } }
        // Filtered angular speed, degrees per second.
        public float Speed { get { return velocity.magnitude; } }

        public void Reset() { ready = false; velocity = Vector3.zero; }

        // Carries the filter through a whole-body turn (snap or smooth locomotion yaw).
        public void Rebase(Quaternion turn)
        {
            if (!ready) return;
            value = turn * value;
            previous = turn * previous;
        }

        public Quaternion Step(Quaternion target, float dt, float damping, bool scoped)
        {
            if (!ready || damping <= 0)
            {
                value = previous = target;
                velocity = Vector3.zero;
                ready = true;
                return value;
            }
            if (!(dt > 0)) return value;
            Quaternion delta = target * Quaternion.Inverse(previous);
            previous = target;
            delta.ToAngleAxis(out float angle, out Vector3 axis);
            if (angle > 180f) angle -= 360f;
            Vector3 omega = float.IsNaN(axis.x) || float.IsInfinity(axis.x) || float.IsNaN(angle) ? Vector3.zero : axis * (angle / dt);
            velocity = Vector3.Lerp(velocity, omega, Alpha(dt, VelocityCutoffHz));
            float cutoff = CutoffHz(velocity.magnitude, damping, scoped);
            value = Quaternion.Slerp(value, target, Alpha(dt, cutoff));
            return value;
        }

        internal static float CutoffHz(float degreesPerSecond, float damping, bool scoped)
        {
            float d = Mathf.Max(.001f, damping * (scoped ? ScopedScale : 1f));
            return (MinCutoffHz + BetaHzPerDegree * Mathf.Max(0, degreesPerSecond)) / d;
        }

        // Steady-state lag in degrees while turning at a constant rate.
        internal static float SteadyLagDegrees(float degreesPerSecond, float damping, bool scoped)
        {
            if (damping <= 0) return 0;
            return degreesPerSecond / (2f * Mathf.PI * CutoffHz(degreesPerSecond, damping, scoped));
        }

        static float Alpha(float dt, float hz)
        {
            float tau = 1f / (2f * Mathf.PI * hz);
            return 1f / (1f + tau / dt);
        }
    }
}
#endif
