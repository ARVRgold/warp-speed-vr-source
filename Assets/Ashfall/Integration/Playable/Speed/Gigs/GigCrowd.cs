#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using Ashfall.Integration.Playable.Speed.SkyRoads;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// RUNAWAYS: three thieves on hoverbikes, each painting a road. Their road carries whoever steps on it, faster than they are:
    /// get on, hold on, run them down.
    /// </summary>
    sealed class GigRunaways : GigJob
    {
        const float Night = 300f, RideSpeed = 47f, Above = 2.7f, Beside = 3.2f; internal static float Ridden;
        readonly Dictionary<Thief, SpeedMark> marks = new Dictionary<Thief, SpeedMark>(); readonly HashSet<Thief> caught = new HashSet<Thief>(); readonly RoadHitch hitch = new RoadHitch();
        int down; float warned = 999f, meters; bool told;
        internal bool Riding { get { return hitch.On; } }
        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("waves", map); }
        internal override NightPlan Plan(int seed) { return new GigPlan(seed, Gig, 3, 3, i => NightRole.Rider, .1f, (r, i) => "tec9") { Thieves = true }; }
        internal override void Begin() { Ridden = 0f; }
        float Left { get { return Night - Clock; } }

        internal override void Step(float dt, bool live)
        {
            if (Run.Done) { Drop(); return; }
            var eye = Loop.Rig.Head.transform;
            foreach (var t in Thief.Live) { SpeedMark m; if (!marks.TryGetValue(t, out m)) marks[t] = m = SpeedMark.Create(Run.transform, "THIEF", t.Ink); if (t.Up) m.Step(t.At + Vector3.up * 2.4f, eye, 8f); else if (caught.Add(t)) Caught(m); }
            if (Left <= 60f && warned > 60f) Slam("ONE MINUTE", "THEY ARE NEARLY OUT OF HERE", false); else if (Left <= 10f && warned > 10f) Slam("10 SECONDS", null, false); warned = Left;
            Carry(dt, live); if (down >= 3) Won = true; else if (Left <= 0f || Falls > Respawns) Lost = true;
        }
        void Caught(SpeedMark m)
        {
            down++; if (m != null) Object.Destroy(m.gameObject); hitch.Off(.7f); SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .9f); if (down < 3) Slam(down == 1 ? "ONE DOWN" : "TWO DOWN", down == 1 ? "TWO LEFT" : "ONE LEFT, AND FAST", true);
        }

        /// <summary>On a thief's road: fast enough to catch them, slower in the last meters so you do not shoot past.</summary>
        void Carry(float dt, bool live)
        {
            float real = hitch.Step(Loop, dt, live && Loop.Gameplay.Health > 0f, Above, Beside, -1, Pace); if (real < 0f) return; if (hitch.Fresh && !told) { told = true; Slam("HOLD ON", "THEIR ROAD CARRIES YOU", true); } if (real > 8f) { meters += real * dt; Ridden = meters; }
        }
        static float Pace(int bot, Vector3 feet) { foreach (var t in Thief.Live) if (t.Up && t.Index == bot) return Mathf.Min(RideSpeed, t.Pace + 9f + Vector3.Distance(t.At, feet) * .5f); return RideSpeed; }
        void Drop() { hitch.Drop(); }
        internal override void Cleared() { if (!Lost) Won = true; }
        internal override void End() { Drop(); }
        internal override bool Second(ProgressionEvent e) { return Clock < 180f; }
        internal override bool Third(ProgressionEvent e) { return meters >= 300f; }
        internal override string Label { get { return hitch.On ? "ON THEIR ROAD  " + Mathf.FloorToInt(meters) + " m" : Gig.Title; } }
        internal override string Main { get { return 3 - down + " LEFT  " + Time_(Left); } }
        internal override string WonTitle { get { return "RUN DOWN"; } }
        internal override string LostTitle { get { return Left <= 0f ? "THEY GOT AWAY" : "THROWN OUT"; } }
    }

    /// <summary>STAGE DIVE: blades and pistols, and a kill from above is worth two.</summary>
    sealed class GigStageDive : GigJob
    {
        const float Over = 3f; internal static int Dives;
        static readonly string[] Allowed = { "px4", "1911", "tec9", "magnum", "hand50", "katana", "excalibur", "cyberblade", "knife", "grapple", "jetpack", "frag", "zone", "flash", "smoke", "banana", "soda", "shaker", "backpack", "shield", "axe" };
        static readonly string[] Guns = { "katana", "1911", "tec9", "knife", "magnum", "px4", "cyberblade" };
        int dives; bool hooked;
        internal override R24PlayableMatchRules Rules(string map)
        {
            var r = R24PlayableMatchRules.ForPreset("team_respawn", map).With("score_limit", 30).With("time_limit", 360).With("loadout", "custom").With("start_items", "1911+katana");
            foreach (string id in R24PlayableMatchRules.HostItemIds) if (System.Array.IndexOf(Allowed, id) < 0) r = r.WithItem(id, false); return r;
        }
        internal override int[] Crew { get { return new[] { 3, 4 }; } }
        internal override string BotGun(int index) { return Guns[Mathf.Abs(index) % Guns.Length]; }
        internal override void Begin() { Dives = 0; }
        internal override void Step(float dt, bool live) { if (!hooked && Loop.OfflineScores != null) { hooked = true; Loop.OfflineScores.Extra = Worth; } }
        int Worth(string killer, string victim, Vector3 fell)
        {
            var bots = R26BotRuntime.Active; Vector3 from; int k = bots == null ? -1 : bots.IndexOf(killer ?? ""); if (killer == "player") from = Loop.Rig.FeetWorld; else if (k >= 0) from = bots.BotFeet(k); else return 1;
            if (victim == "player") fell = Loop.Rig.FeetWorld; if (from.y - fell.y < Over) return 1;
            if (killer == "player") { dives++; Dives = dives; Slam("FROM ABOVE", "COUNTS DOUBLE", true); SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .8f); } return 2;
        }
        internal override void End() { if (hooked && Loop.OfflineScores != null) Loop.OfflineScores.Extra = null; }
        internal override bool Second(ProgressionEvent e) { return dives >= 5; }
        internal override bool Third(ProgressionEvent e) { return Falls <= 2; }
        internal override string WonTitle { get { return "THE CROWD CAUGHT YOU"; } }
        internal override string LostTitle { get { return "NOBODY CAUGHT YOU"; } }
    }

    /// <summary>BOOTLEGGERS: BOOTLEG, four against four, in the car park.</summary>
    sealed class GigBootleggers : GigJob
    {
        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("bootleg", map); }
        internal override int[] Crew { get { return new[] { 3, 4 }; } }
        int carried;
        internal override void Step(float dt, bool live) { if (SpeedBootleg.Active != null) carried = SpeedBootleg.Active.Carried; }
        internal override bool Second(ProgressionEvent e) { return carried >= 40; }
        internal override bool Third(ProgressionEvent e) { var s = Loop.OfflineScores; if (s == null) return false; int mine = Loop.LocalMatchTeam; return s.TeamKills(mine) - s.TeamKills(1 - mine) >= 30; }
        internal override string WonTitle { get { return "MASTER TAPE"; } }
        internal override string LostTitle { get { return "THEY KEPT IT"; } }
    }
}
#endif
