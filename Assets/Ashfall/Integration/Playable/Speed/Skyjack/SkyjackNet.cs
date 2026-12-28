#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    // ENCORE online: the only seam between the race (SkyjackRun, SkyjackRacers) and the room (R24LanLobby/R24LanSession).
    // Contract written by the lead (campaign/speed/encore-online/BRIEF.md). An offline race passes null and must behave
    // exactly as 0.2.6. Change a signature here only with a note in both agents' LOG.md files.
    //
    // Space: every Vector3 here is race-root-local metres (SkyjackRun.transform space), so each member's race root may sit
    // anywhere in its own world. Time: race seconds on the shared clock (RaceTime), never local Time.
    //
    // Authority:
    //   own racer      every member publishes its own state and judges hits ON ITSELF (shots, mines, hazards);
    //   bots           the host simulates them, publishes their states, decides their shots, mines and chatter;
    //   shots by you   the shooter's member judges its bullets against remote racers and sends Hit;
    //                  a Hit on a human is applied by that human's member when it arrives; a Hit on a bot by the host.

    internal enum SkyjackNetEventKind : byte
    {
        Fire = 1,    // Racer launches a sour note at Target from At along Dir. Id unique per sender. Value = charge seconds.
        Mine = 2,    // bot Racer drops mine Id at At.
        Hit = 3,     // shot Id from Racer hit Target. Value = speed fraction lost (e.g. .4).
        MineHit = 4, // Target ran into mine Id (owner removes it everywhere).
        Bonk = 5,    // Racer hit a hazard (presentation + stats). Id = hazard site index.
        Gold = 6,    // Racer took gold ring Id (presentation).
        Clang = 7,   // Racer clanged the hi-hat (presentation).
        Finish = 8,  // Racer finished at Value race seconds. Sent by the racer's owner (host for bots).
        Chat = 9,    // bot Racer says line Id (index into its persona lines) to Target (255 = everyone).
        Bump = 10,   // Racer shoved Target: Dir is the push direction, Value the m/s. Applied by Target's owner.
        Pedal = 11,  // Racer used pedal Id (SkyjackPedal) at Target (255 = nobody) from At. Every member runs the effect itself.
        Warp = 12,   // Racer's WARP rammed Target: Dir is the push. Applied by Target's owner.
        Cut = 13,    // human Racer's sword hit human Target: Dir is the push, Value the m/s. Target's owner spins out (0.5.6).
    }

    internal struct SkyjackNetEvent
    {
        public SkyjackNetEventKind Kind;
        public byte Racer, Target;  // roster slots; 255 = none
        public ushort Id;
        public double Time;         // race seconds
        public Vector3 At, Dir;
        public float Value;
    }

    internal static class SkyjackNetFlags
    {
        public const byte Slow = 1, Boost = 2, Spin = 4, Finished = 8, Draft = 16, Surge = 32, Jet = 64, Warp = 128;
    }

    internal struct SkyjackNetRacerState
    {
        public byte Slot;
        public float Progress;      // absolute arc length including laps (metres), as SkyjackRun.Progress / Racer progress
        public float Lat, Vert;     // offset from the track line at Progress (T.Right / T.Up)
        public Vector3 Position;    // race-root-local (head for humans, craft for bots)
        public Vector3 Velocity;
        public byte Flags;          // SkyjackNetFlags
        public float Finish;        // race seconds, -1 while racing
        public double Time;         // race seconds when sampled
    }

    internal struct SkyjackNetSlot
    {
        public byte Slot;
        public bool Human;
        public string Actor;        // lobby actor id (humans); null for bots
        public string Name;         // player name, or the bot persona name (TREBLE, BASS, ...)
        public int Look;            // bots: roster row (persona); humans: colour index 0..7
    }

    internal interface ISkyjackNet
    {
        bool IsHost { get; }
        byte OwnSlot { get; }
        IReadOnlyList<SkyjackNetSlot> Roster { get; }   // fixed for the race: humans first (host first), then bots
        int Seed { get; }
        // Shared race clock: seconds since the green light, negative during intro/countdown. Same on every member
        // within the lobby's clock-sync error (tens of ms). Hazards, music and the countdown all run from it.
        double RaceTime { get; }
        void PublishOwn(in SkyjackNetRacerState state);            // every member, ~10 Hz (unreliable, latest wins)
        void PublishBots(SkyjackNetRacerState[] bots, int count);  // host only, ~10 Hz
        bool TryReadRacer(byte slot, out SkyjackNetRacerState state, out double age); // latest remote state, age in s
        void Send(in SkyjackNetEvent e);                           // reliable + ordered to every member
        bool TryReceive(out SkyjackNetEvent e);                    // events from others (never echoes own)
        bool Departed(byte slot);                                  // a human left the room mid-race
        void ReportResult(byte slot, float finishSeconds);         // feeds the room's results board (host decides end)
        bool Ended { get; }                                        // host closed the race: show results, then go home
    }
}
#endif
