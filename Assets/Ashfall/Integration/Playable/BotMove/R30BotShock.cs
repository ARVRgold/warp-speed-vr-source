#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Core;
using Ashfall.Integration.Playable.Networking;
using Ashfall.Integration.Playable.Speed;
using UnityEngine;

namespace Ashfall.Integration.Playable.BotMove
{
    /// <summary>
    /// 0.3.0: things that shove bots around. A WARP that flies through one, a shock ring, a riff that freezes the room.
    /// Damage goes through the same paths as every other player hit, so kills, scores and numbers agree.
    /// </summary>
    public sealed partial class R26BotRuntime
    {
        sealed partial class Bot { public float RammedAt = -10f, FrozenUntil = -1f, BurnedAt = -10f; public Vector3 Fling; public float FlingUntil = -1f; }

        /// <summary>When a body was last flown through.</summary>
        internal float LastRamAt { get; private set; } = -10f;
        /// <summary>The closest enemy that has not just been flown through, or -1 (PINBALL).</summary>
        internal int NearestUnrammed(Vector3 from, float within)
        {
            int best = -1; float near = within * within; Vector3 feet, chest;
            for (int i = 0; i < bots.Count; i++)
            {
                if (runTime - bots[i].RammedAt < .8f || !ReadEnemy(i, out feet, out chest)) continue;
                float d = (chest - from).sqrMagnitude; if (d < near) { near = d; best = i; }
            }
            return best;
        }

        /// <summary>Hits every hostile bot whose body the moving player passes within radius of. Returns how many.</summary>
        public int RamSweep(Vector3 from, Vector3 to, float radius, float damage, Vector3 throwVelocity)
        {
            if (!HasLiveKillstreakRoster || !(radius > 0f)) return 0;
            int hits = 0;
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (!LiveKillstreakTarget(bot) || Allied(bot) || runTime - bot.RammedAt < .8f) continue;
                Vector3 feet = R26BotWorldUnity.U(bot.Body.Feet), chest = feet + Vector3.up * 1.05f;
                if (SegmentDistance(from, to, chest) > radius) continue;
                bot.RammedAt = runTime;
                bot.Fling = throwVelocity; bot.FlingUntil = runTime + .1f;
                if (!HurtBot(i, damage, chest)) continue;
                Throw(bot, throwVelocity); hits++;
            }
            if (hits > 0) LastRamAt = runTime;
            return hits;
        }

        /// <summary>A blast without fire: damage fades to a third at the rim, push does not. Returns how many it touched.</summary>
        public int Shock(Vector3 centre, float radius, float damage, float push, int except = -1)
        {
            if (!HasLiveKillstreakRoster || !(radius > 0f)) return 0;
            int hits = 0;
            for (int i = 0; i < bots.Count; i++)
            {
                var bot = bots[i];
                if (i == except || !LiveKillstreakTarget(bot) || Allied(bot)) continue;
                Vector3 chest = R26BotWorldUnity.U(bot.Body.Feet) + Vector3.up * 1.05f, away = chest - centre;
                float d = away.magnitude; if (d > radius) continue;
                Vector3 dir = d > .2f ? away / d : Vector3.up;
                Vector3 shove = (dir + Vector3.up * .45f).normalized * push;
                bot.Fling = shove; bot.FlingUntil = runTime + .1f;
                bool hurt = damage <= 0f || HurtBot(i, damage * Mathf.Lerp(1f, .34f, d / radius), chest);
                if (!hurt) continue;
                if (push > 0f) Throw(bot, shove);
                hits++;
            }
            return hits;
        }

        /// <summary>
        /// Damage from the player that is not a bullet (riffs, roads, rams). The number is what it takes off: the match's damage rule
        /// is for guns, except GLASS, where everything breaks.
        /// </summary>
        public bool HurtBot(int index, float damage, Vector3 at)
        {
            if (!(damage > 0f)) return false;
            if (onlineHost) return HurtOnline(index, damage, at);
            var rules = loop.ActualMatchRules;
            if (rules != null && rules.Damage > 0f && !LoudRules.On(LoudRules.Kind.Glass)) damage /= rules.Damage;
            return ApplyKillstreakDamage(index, damage, at, "");
        }

        /// <summary>Holds every hostile bot still. Their bullets keep flying.</summary>
        public void Freeze(float seconds)
        {
            for (int i = 0; i < bots.Count; i++) if (!bots[i].Dead && !Allied(bots[i])) bots[i].FrozenUntil = Mathf.Max(bots[i].FrozenUntil, runTime + seconds);
        }

        bool Frozen(Bot bot) { return runTime < bot.FrozenUntil; }

        void Throw(Bot bot, Vector3 velocity)
        {
            if (bot.Dead || bot.Body == null) return;
            if (float.IsFinite(velocity.sqrMagnitude)) bot.Body.Shove(R26BotWorldUnity.V(Vector3.ClampMagnitude(velocity, 34f)));
        }

        /// <summary>A friend's blow landed on one of the host's bots: the body flies.</summary>
        internal void RoomThrow(string id, Vector3 velocity)
        {
            if (velocity.sqrMagnitude < .01f) return; // a shock from a road hurts and does not move anybody
            foreach (var bot in bots) if (bot.Id == id) { bot.Fling = velocity; bot.FlingUntil = runTime + .1f; bot.RammedAt = runTime; Throw(bot, velocity); return; }
        }

        static float SegmentDistance(Vector3 a, Vector3 b, Vector3 p)
        {
            Vector3 ab = b - a; float l = ab.sqrMagnitude;
            float t = l > 1e-6f ? Mathf.Clamp01(Vector3.Dot(p - a, ab) / l) : 0f;
            return Vector3.Distance(p, a + ab * t);
        }

        // ---- WARP: flying through an enemy
        Vector3 warpFrom; bool warpTracking;
        void StepWarpRam()
        {
            var rig = loop != null ? loop.Rig : null;
            if (rig == null || !SpeedHeat.Warping || loop.Gameplay == null || !(loop.Gameplay.Health > 0f)) { warpTracking = false; return; }
            Vector3 now = rig.FeetWorld + Vector3.up * 1f;
            if (!warpTracking || (now - warpFrom).sqrMagnitude > 400f) { warpTracking = true; warpFrom = now; return; }
            Vector3 v = rig.MotionVelocity;
            int hits = RamSweep(warpFrom, now, 1.55f, SpeedHeat.WarpRamDamage, v * .55f + Vector3.up * 7f);
            warpFrom = now;
            if (hits <= 0) return;
            SpeedModifierBus.RaiseSfx("warp_ram", Vector3.zero, 1f);
            if (SpeedHeat.Active != null) SpeedHeat.Active.Impact(now, v);
        }
    }
}
#endif
