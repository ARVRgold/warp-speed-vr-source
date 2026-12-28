#if UNITY_6000_0_OR_NEWER && UNITY_EDITOR
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>What the editor smoke needs from a gig (the editor assembly cannot see internals). Never in a build.</summary>
    public static class SpeedGigTest
    {
        /// <summary>map: play it there instead (for a map that is still being built); empty: where it belongs.</summary>
        public static bool Start(R23PlayableLoop loop, string id, string map) { ProgressionRuntime.Service.UnlockAll = true; var g = SpeedGigs.Find(id); if (g != null && !string.IsNullOrEmpty(map)) g.Map = map; if (g == null || SpeedGigs.Why(g) != null) { Debug.LogError("GIG TEST closed: " + (g == null ? "unknown" : SpeedGigs.Why(g))); return false; } loop.StartGig(g); return true; }
        public static bool Running { get { return SpeedGigRun.Active != null; } }
        public static bool Won { get { return SpeedGigRun.Active != null && SpeedGigRun.Active.Job.Won; } }
        public static bool Lost { get { return SpeedGigRun.Active != null && SpeedGigRun.Active.Job.Lost; } }
        public static bool Done { get { return SpeedGigRun.Active != null && SpeedGigRun.Active.Done; } }
        public static float Clock { get { return SpeedGigRun.Active != null ? SpeedGigRun.Active.Clock : 0f; } }
        public static string Hud { get { var r = SpeedGigRun.Active; return r == null ? "-" : r.Job.Label + " | " + r.Job.Main; } }
        public static string Result { get { var r = SpeedShow.Current; return r == null ? "-" : r.ResultTitle(0) + " | " + r.ResultLine(0); } }

        static SpeedBoss Boss { get { return SpeedBoss.Live.Count > 0 ? SpeedBoss.Live[0] : null; } }
        public static string BossId { get { return Boss == null ? "" : Boss.Id; } }
        public static bool HasBoss { get { return Boss != null; } }
        public static string Doing { get { return Boss == null ? "" : Boss.Doing; } }
        public static bool Open { get { return Boss != null && Boss.Open; } }
        public static int Left { get { return Boss == null ? 0 : Boss.Left; } }
        public static int Opened { get { return Boss == null ? 0 : Boss.Opened; } }
        public static float BossClock { get { return Boss == null ? 0f : Boss.Clock; } }
        public static Vector3 BossAt { get { return Boss == null ? Vector3.zero : Boss.Feet; } }
        public static Vector3 BossWay { get { return Boss == null ? Vector3.forward : Quaternion.Euler(0f, Boss.Yaw, 0f) * Vector3.forward; } }
        /// <summary>Your gun, for this much.</summary>
        public static bool Shoot(float amount) { var b = Boss; if (b == null) return false; return b.Runtime.ApplyKillstreakDamage(b.Index, amount, b.Feet + Vector3.up * 1.2f, "test"); }

        /// <summary>VANDAL's road, when there is one.</summary>
        public static Vector3 RoadStart { get { var v = Boss as BossVandal; return v == null ? Vector3.zero : v.RoadStart; } }
        public static Vector3 RoadEnd { get { var v = Boss as BossVandal; return v == null ? Vector3.zero : v.RoadEnd; } }
        public static bool Riding { get { var v = Boss as BossVandal; return v != null && v.Riding_; } }
        static BossHeadliner Star { get { return Boss as BossHeadliner; } }
        public static bool BreakOne() { return Star != null && Star.BreakOne(); }
        public static int Lamps { get { return Star == null ? 0 : Star.LampsLeft; } }
        public static bool NextRing(out Vector3 at, out Vector3 way) { at = way = Vector3.zero; return Star != null && Star.NextRing(out at, out way); }
        public static Vector3 Stage { get { return Star == null ? Vector3.zero : Star.Stage_; } }
        public static void FullHeat() { SpeedHeat.Meter.Set(100f); }
        public static bool Warp(Vector3 way) { return SpeedHeat.Active != null && SpeedHeat.Active.TryWarp(way); }
        public static void Push(Vector3 dir, float delta) { SpeedModifierBus.RaiseVelocityImpulse(dir, delta); }
        public static int Tricks { get { return Boss == null ? 0 : Boss.Tricks; } }
        public static bool Floor(Vector3 near, out Vector3 at) { RaycastHit hit; bool ok = Physics.Raycast(near + Vector3.up * 3f, Vector3.down, out hit, 40f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore); at = ok ? hit.point : near; return ok; }

        // ---- ordinary fights, and LIGHTNING ROD
        /// <summary>The nearest enemy that stands.</summary>
        public static bool Enemy(Vector3 near, out Vector3 at) { at = near; var b = R26BotRuntime.Active; if (b == null) return false; float best = float.MaxValue; for (int i = 0; i < b.BodyCount; i++) { SpeedBootleg.Runner r; if (!b.ReadRunner(i, out r) || !r.Up || b.PuppetFriend(i)) continue; float d = (r.Feet - near).sqrMagnitude; if (d < best) { best = d; at = r.Feet; } } return best < float.MaxValue; }
        /// <summary>Your score goes up by everybody who stands right now.</summary>
        public static int Slay() { int n = 0; var b = R26BotRuntime.Active; if (b == null) return 0; for (int i = 0; i < b.BodyCount; i++) { SpeedBootleg.Runner r; if (b.ReadRunner(i, out r) && r.Up && !b.PuppetFriend(i)) n += b.ApplyKillstreakBlast(r.Feet + Vector3.up, 2f, 1500f, "TEST"); } return n; }
        public static string Score(R23PlayableLoop loop) { var s = loop.OfflineScores; return s == null ? "-" : s.TeamKills(loop.LocalMatchTeam) + " : " + s.TeamKills(1 - loop.LocalMatchTeam); }
        public static string Storm { get { return SpeedStorm.Active == null ? "no storm" : SpeedStorm.Active.State; } }
        public static bool StormOn { get { return SpeedStorm.Active != null; } }
        public static bool StormYours { get { return SpeedStorm.Active != null && SpeedStorm.Active.Yours; } }
        public static int StormStrikes { get { return SpeedStorm.Active == null ? 0 : SpeedStorm.Active.Strikes; } }
        public static int StormLed { get { return SpeedStorm.Active == null ? 0 : SpeedStorm.Active.Led; } }
        public static int StormHits { get { return SpeedStorm.Active == null ? 0 : SpeedStorm.Active.Hits; } }
        public static float StormLeft { get { return SpeedStorm.Active == null ? 0f : SpeedStorm.Active.Left; } }
        public static Vector3 StormSpot { get { return SpeedStorm.Active == null ? Vector3.zero : SpeedStorm.Active.Spot; } }
        public static void SetHeat(float value) { SpeedHeat.Meter.Set(value); }

        // ---- RUNAWAYS
        public static int Thieves { get { int n = 0; foreach (var t in Thief.Live) if (t.Up) n++; return n; } }
        public static bool FirstThief(out Vector3 at, out Vector3 way) { at = way = Vector3.zero; foreach (var t in Thief.Live) if (t.Up) { at = t.At; way = Quaternion.Euler(0f, t.Yaw, 0f) * Vector3.forward; return true; } return false; }
        public static string RoadWhy { get { return SkyRoads.RoadHitch.Why; } }
        public static bool OnRoad { get { var g = SpeedGigRun.Active == null ? null : SpeedGigRun.Active.Job as GigRunaways; return g != null && g.Riding; } }
        /// <summary>A spot on the first thief's own road, about this far behind it.</summary>
        public static bool ThiefRoad(float back, out Vector3 at, out Vector3 way)
        {
            at = way = Vector3.zero; Thief thief = null; foreach (var t in Thief.Live) if (t.Up) { thief = t; break; } if (thief == null) return false; Vector3 fwd = Quaternion.Euler(0f, thief.Yaw, 0f) * Vector3.forward, side = Vector3.Cross(Vector3.up, fwd); float best = 1e9f;
            for (float b = back - 8f; b <= back + 8f; b += 2f) for (float s = -18f; s <= 18f; s += 1.5f) for (float h = -6f; h <= 6f; h += 1.5f) { int bot; Vector3 w, line, p = thief.At - fwd * b + side * s + Vector3.up * h; if (!SkyRoads.SpeedSkyRoads.BotRoadUnder(p, 2f, 1.5f, out bot, out w, out line, thief.Index)) continue; float off = Mathf.Abs(Vector3.Distance(line, thief.At) - back); if (off < best) { best = off; at = line; way = w; } }
            return best < 1e8f;
        }
        public static float Ridden { get { return GigRunaways.Ridden; } }
        // ---- STAGE DIVE: over the head of whoever is nearest, and down on them
        public static int Dives { get { return GigStageDive.Dives; } }
        public static bool Dive(R23PlayableLoop loop, float over, out Vector3 victim) { var b = R26BotRuntime.Active; Vector3 chest; victim = Vector3.zero; int i = b == null ? -1 : b.NearestEnemy(loop.Rig.FeetWorld, 300f); if (i < 0 || !b.ReadEnemy(i, out victim, out chest)) return false; loop.Rig.SetSpawn(victim + Vector3.up * over - Vector3.forward * 1.5f, victim); return b.ApplyKillstreakDamage(i, 900f, victim + Vector3.up * over, "test"); }
        // ---- GRAVITY RUN
        public static float FloodAhead(Vector3 feet) { return GigGravityRun.Water == null ? 99f : GigGravityRun.Water.Ahead(feet); }
        public static float FloodLevel { get { return GigGravityRun.Water == null ? -99f : GigGravityRun.Water.Level; } }
        public static float FloodClock { get { return GigGravityRun.Water == null ? 0f : GigGravityRun.Water.T; } set { if (GigGravityRun.Water != null) GigGravityRun.Water.T = value; } }
        /// <summary>The pad that throws you at the next ring (GRAVITY RUN).</summary>
        public static Vector3 Pad { get { return GigGravityRun.Pad; } }
        public static int GoalRing { get { return GigGravityRun.Next; } }
        public static Vector3 Goal { get { return GigGravityRun.Goal; } }

        // ---- THE HEIST
        static GigHeist Heist { get { return GigHeist.Now; } }
        public static bool HeistTaken { get { return Heist != null && Heist.Taken; } }
        public static int HeistBroken { get { return Heist == null ? 0 : Heist.Broken; } }
        public static int HeistHits { get { return Heist == null ? 0 : Heist.Hits; } }
        public static int HeistNext { get { return Heist == null ? 0 : Heist.Next; } }
        public static int HeistRings { get { return Heist == null ? 0 : Heist.Rings; } }
        public static Vector3 HeistGoal { get { return Heist == null ? Vector3.zero : Heist.Goal; } }
        public static Vector3 HeistCore { get { return Heist == null ? Vector3.zero : Heist.Core; } }
        public static float HeistYou { get { return Heist == null ? 0f : Heist.You; } }
        public static float HeistLength { get { return Heist == null || Heist.Way == null ? 0f : Heist.Way.Length; } }
        public static Vector3 HeistPoint(float s) { return Heist == null || Heist.Way == null ? Vector3.zero : Heist.Way.At(s); }
        public static bool HeistLock(int i, out Vector3 at, out Vector3 face) { Collider c; at = face = Vector3.zero; return Heist != null && Heist.LockAt(i, out at, out face, out c); }
        public static void HitLock(int i, float amount) { Vector3 at, face; Collider c; float loss; if (Heist != null && Heist.LockAt(i, out at, out face, out c)) SpeedTargets.Hit(c, amount, at + Vector3.up * .8f + face * .3f, out loss); }
        public static bool JetUp { get { return Heist != null && Heist.Jet != null; } }
        public static Vector3 JetAt { get { return JetUp ? Heist.Jet.At : Vector3.zero; } }
        public static float JetGap { get { return JetUp ? Heist.You - Heist.Jet.S : 999f; } }
        public static string JetDoing { get { return JetUp ? Heist.Jet.Doing : "-"; } }
        public static bool JetAims { get { return JetUp && Heist.Jet.Aiming; } }
        public static int JetShots { get { return JetUp ? Heist.Jet.Shots : 0; } }

        public static int Stacks { get { return AmpStacks.Active == null ? 0 : AmpStacks.Active.Standing; } }
        /// <summary>Where a player stands who wants the charge to end in an amp: in front of the one that is farthest from the boss's back.</summary>
        public static bool Bait(Vector3 boss, out Vector3 at, out Vector3 stack)
        {
            at = stack = Vector3.zero; if (AmpStacks.Active == null) return false; float best = float.MaxValue;
            foreach (var s in AmpStacks.Active.All)
            {
                if (!s.Standing) continue; Vector3 way = s.Position - boss; way.y = 0f; float d = way.magnitude; if (d < 16f) continue; float score = Mathf.Abs(d - 28f) + Mathf.Abs(s.Position.y - boss.y) * 6f; if (score >= best) continue;
                Vector3 stand = s.Position - way / d * 4.5f; RaycastHit hit; if (!Physics.Raycast(stand + Vector3.up * 2f, Vector3.down, out hit, 6f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) continue; best = score; at = hit.point; stack = s.Position;
            }
            return best < float.MaxValue;
        }
        public static bool HitStack(float amount) { if (AmpStacks.Active == null) return false; foreach (var s in AmpStacks.Active.All) if (s.Standing) { float loss; SpeedTargets.Hit(StackBody(s), amount, s.Position + Vector3.up * 2f, out loss); return true; } return false; }
        static Collider StackBody(AmpStacks.Stack s) { return s.Solid; }
        public static Vector3 FirstStack { get { if (AmpStacks.Active != null) foreach (var s in AmpStacks.Active.All) if (s.Standing) return s.Position; return Vector3.zero; } }
        public static void Move(R23PlayableLoop loop, Vector3 feet, Vector3 look) { loop.Rig.SetSpawn(feet, look); }
    }
}
#endif
