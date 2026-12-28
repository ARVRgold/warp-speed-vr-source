#if UNITY_6000_0_OR_NEWER
using UnityEngine;
using Kind = Ashfall.Integration.Playable.Speed.SkyjackNetEventKind;

namespace Ashfall.Integration.Playable.Speed
{
    // 0.5.6: one hit with a sword spins whoever it meets, people too. A rival rolls twice and loses a third of its speed
    // (SkyjackRacers.ApplyHit); a person loses about half, has no jet while it lasts, and cannot be cut again until three seconds after the roll.
    // The view of the one who spins stays level, a rolling view makes people sick: the wings roll around them instead.
    // Everybody else sees the whole pilot roll.
    public sealed partial class SkyjackRun
    {
        internal const float SpinTurn = 720, CutLoss = .55f, CutShield = 4.5f;
        float spin; internal int SpinOuts;
        /// <summary>Degrees left of your own spin (0: flying straight).</summary>
        public float Spinning => spin;
        public int CutsTaken => SpinOuts;

        // Your sword met another pilot: their headset decides (shielded or in WARP: nothing happens), here they roll at once.
        void CutHuman(Remote m, Vector3 push)
        {
            NetSend(Kind.Cut, net.OwnSlot, m.Slot, ++shotSeq, m.Pos, push, 8);
            m.Spin = SpinTurn;
            racers.BurstAt(m.Pos, m.Vel * .6f);
        }

        /// <summary>The friend nearest to you in the race (for the test pilots); false: nobody.</summary>
        internal bool NearestFriend(out Vector3 at, out Vector3 going, out float rolling)
        {
            Remote best = null; float near = float.MaxValue; at = going = Vector3.zero; rolling = 0;
            for (int k = 0; k < remoteCount; k++) { if (!RemoteRacing(k)) continue; float d = (remotes[k].Pos - Eye).sqrMagnitude; if (d < near) { near = d; best = remotes[k]; } }
            if (best == null) return false; at = transform.position + best.Pos; going = best.Vel; rolling = best.Spin; return true;
        }

        // A white name: shielded (just hit, back from a respawn, still on the ground).
        bool Cuttable(Remote m) => (m.Flags & (SkyjackNetFlags.Warp | SkyjackNetFlags.Spin | SkyjackNetFlags.Slow)) == 0 && Mathf.Abs(m.Spin) < 1;

        /// <summary>Someone's sword met you.</summary>
        internal void CutBy(string who, Vector3 push, float speed)
        {
            if (phase != Phase.Race || Complete || !airborne || SpeedHeat.Warping || racers.PlayerShielded) return;
            Vector3 v = loop.Rig.MotionVelocity;
            Hurt(CutLoss); Kick(push, Mathf.Clamp(speed, 4, 12));
            spin = SpinTurn; SpinOuts++; HitsTaken++; if (net != null) HumanHitsTaken++;
            slowUntil = Seconds + CutShield;
            racers.ShieldPlayer(CutShield);
            racers.BurstAt(Eye + loop.Rig.Head.transform.forward * 2.5f, v * .6f);
            SpeedModifierBus.RaiseSfx("pedal_hit", Vector3.zero, 1);
            music.Play(SkyjackVoice.Crash, 60, .5f);
            Buzz(1, .3f);
            Band?.Slam("SPUN OUT", "cut by " + who, Color.yellow, Color.black, 1.2f);
        }

        void SpinStep(float dt)
        {
            spin = phase == Phase.Race && !Complete ? SkyjackRacers.Unwind(spin, dt) : 0;
            if (loop.Gliders != null) loop.Gliders.LocalSpin = spin;
            for (int k = 0; k < remoteCount; k++) remotes[k].Spin = SkyjackRacers.Unwind(remotes[k].Spin, dt);
        }
    }

    internal sealed partial class SkyjackRacers
    {
        /// <summary>How a spin runs out: two turns in a second and a half, quick at first, then slower (0.5.6; until then all at one speed, in one second).</summary>
        internal static float Unwind(float spin, float dt) { return Mathf.MoveTowards(spin, 0, dt * (360 + Mathf.Abs(spin) / 3)); }
    }
}
#endif
