#if UNITY_6000_0_OR_NEWER
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Speed;
using Ashfall.Integration.Playable.UI;

namespace Ashfall.Integration.Playable
{
    /// <summary>What the home wall can start that is not an ordinary match or race (0.3.0): TONIGHT, gigs, a MIXTAPE.</summary>
    public sealed partial class R23PlayableLoop
    {
        void BindHomeWall()
        {
            if (Explosives != null) { Explosives.Blast -= BlastTargets; Explosives.Blast += BlastTargets; } if (Gameplay != null) { Gameplay.SmawDetonated -= BlastTargets; Gameplay.SmawDetonated += BlastTargets; Gameplay.Gl40Burst -= BlastTargets; Gameplay.Gl40Burst += BlastTargets; }
            UI.TonightRequested -= StartTonight; UI.TonightRequested += StartTonight; UI.GigRequested -= StartGig; UI.GigRequested += StartGig; UI.TapeRequested -= StartTape; UI.TapeRequested += StartTape; UI.ComfortChosen -= FirstFlight; UI.ComfortChosen += FirstFlight; UI.OpenerRequested -= FlyAgain; UI.OpenerRequested += FlyAgain;
        }

        /// <summary>Grenades and rockets reach what is not alive: amps, locks, stage lights, a boss's bike.</summary>
        void BlastTargets(Explosives.R23GrenadeBlast b)
        {
            if (b == null || b.Kind == "shield" || !(b.Power > 0f) || !(b.Radius > 0f) || !MatchActive) return; float scale = Explosives == null ? 1f : UnityEngine.Mathf.Max(0f, Explosives.TargetDamageMultiplier);
            Speed.Boss.SpeedTargets.Blast(new UnityEngine.Vector3(b.Center.X, b.Center.Y, b.Center.Z), b.Radius, b.Power * scale);
        }

        /// <summary>A gig lends you its map, whether you own it or not.</summary>
        public void StartGig(SpeedGig gig)
        {
            if (gig == null || !Ready || LanSession != null && LanSession.Lobby != null || SpeedGigs.Why(gig) != null) return;
            var rules = SpeedGigRun.Book(gig); if (rules != null) RequestLocalMatch(rules);
        }

        /// <summary>The very first flight, right after the one question. Whoever has flown it (or raced) is not asked again.</summary>
        void FlyAgain() { StartColdOpen(); }
        void FirstFlight() { var p = Progression.ProgressionRuntime.Service.Profile; if (p.Counter("soundcheck") == 0 && p.Counter("events") == 0) StartColdOpen(); }
        public bool StartColdOpen() { if (!Ready || LanSession != null && LanSession.Lobby != null) return false; var rules = SpeedColdOpen.Book(); if (rules == null) return false; RequestLocalMatch(rules); return true; }
        /// <summary>A MIXTAPE against the band. Rooms get theirs from the host.</summary>
        void StartTape(Mixtape tape) { if (SpeedRoom.Live) { SpeedRoomTape.Begin(tape); return; } if (Ready && (LanSession == null || LanSession.Lobby == null)) SpeedMixtape.Play(this, tape); }
        /// <summary>One song of it, from the wall, from a race or straight from another match.</summary>
        internal void StartTapeMatch(R24PlayableMatchRules rules) { if (!Ready) return; if (Heist != null || Pit != null) ReturnToLobby(); RequestLocalMatch(rules); }
        internal bool TapeMatchOn(R24PlayableMatchRules rules) { return ReferenceEquals(ActualMatchRules, rules) || ReferenceEquals(pendingMatch, rules) || matchStartRoutine != null || switchingMap; }

        public void StartTonight(TonightEvent e)
        {
            if (e == null || !Ready || LanSession != null && LanSession.InEncoreRoom) return;
            var course = SkyjackCourses.Find(e.Id);
            if (e.What == TonightEvent.Kind.Race && course != null) StartRace(new RacePlan { Course = course, Tonight = e, Heading = "TONIGHT   " + e.Twist });
            else if (e.What == TonightEvent.Kind.Trial && course != null) StartRace(new RacePlan { Course = course, Trial = true, Tonight = e, Heading = "TONIGHT" });
            else if (e.What == TonightEvent.Kind.Gig)
            {
                var gig = SpeedGigs.Find(e.Id); if (gig == null || !SpeedGigs.Installed(gig)) return; var rules = SpeedGigRun.Book(gig, e); if (rules != null) RequestLocalMatch(rules);
            }
            else if (e.What == TonightEvent.Kind.Night)
            {
                // The same map, the same seed, the same twist for everybody today. TONIGHT lends all three.
                var maps = World.R27ForgeCatalog.Ids; if (maps.Length == 0) return; System.Array.Sort(maps, System.StringComparer.Ordinal);
                Speed.AllNighter.SpeedNight.NextTonight = e;
                RequestLocalMatch(R24PlayableMatchRules.ForPreset("waves", maps[e.Seed % maps.Length]).With("loud", e.TwistId));
            }
        }
    }
}
#endif
