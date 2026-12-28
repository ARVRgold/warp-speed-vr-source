#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.BotMove;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.Speed.Boss;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>FIRST NIGHT: a team deathmatch, and one WARP in it.</summary>
    sealed class GigFirstNight : GigJob
    {
        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("team_respawn", map).With("score_limit", 25).With("time_limit", 300); }
        internal override int[] Crew { get { return new[] { 3, 4 }; } }
        internal override void Step(float dt, bool live) { }
        internal override bool Second(ProgressionEvent e) { return e.Warps > 0; }
        internal override bool Third(ProgressionEvent e) { var s = Loop.OfflineScores; if (s == null) return false; int mine = Loop.LocalMatchTeam, best = 0; for (int t = 0; t < 2; t++) if (t != mine) best = Mathf.Max(best, s.TeamKills(t)); return s.TeamKills(mine) - best >= 10; }
        internal override string WonTitle { get { return "THE CROWD IS YOURS"; } }
        internal override string LostTitle { get { return "TOUGH CROWD"; } }
    }

    /// <summary>A boss, and nobody else on stage.</summary>
    sealed class GigBoss : GigJob
    {
        SpeedBoss boss; internal static float LastSeconds;
        /// <summary>SPLITLIP lends you a blade: the parry is half the fight.</summary>
        internal override R24PlayableMatchRules Rules(string map) { var r = R24PlayableMatchRules.ForPreset("waves", map); return Gig.Id == "splitlip" ? r.With("loadout", "custom").With("start_items", "katana+ump") : r; }
        internal override NightPlan Plan(int seed) { return new GigPlan(seed, Gig, 0, 0, null, .08f); }
        /// <summary>On a map with a stage of its own the show is up there: you start in front of it, and come back to it.</summary>
        internal override void Begin() { Front(); }
        internal override bool Return() { return Front(); }
        bool Front()
        {
            var g = Gig.Boss != "headliner" || Loop.Map.ForgeGameplay == null ? null : Loop.Map.ForgeGameplay.gig; if (g == null || !g.Stage) return false; var map = Loop.Map.transform; Vector3 stage = map.TransformPoint(new Vector3(g.stage.x, g.stage.y, g.stage.z)), way = map.rotation * Quaternion.Euler(0f, g.stage.yaw, 0f) * Vector3.forward; RaycastHit hit;
            for (float far = Mathf.Min(g.stage_size[0], g.stage_size[1]) * .5f + 6f; far > 4f; far -= 3f) if (BotPuppet.Floor(stage + way * far, 3f, 6f, out hit) && !Physics.CheckSphere(hit.point + Vector3.up * 1.1f, .5f, R26BotWorldUnity.Mask, QueryTriggerInteraction.Ignore)) { Loop.Rig.SetSpawn(hit.point + Vector3.up * .06f, stage); Loop.Calibration.NotifyRootPoseReset(); return true; } return false;
        }
        internal override void Step(float dt, bool live)
        {
            if (Run.Done) return;
            if (boss == null) { foreach (var b in SpeedBoss.Live) if (b.Id == Gig.Boss) { boss = b; Run.Clock = 0f; } return; }
            if (boss.Beaten) { LastSeconds = Clock; Won = true; } else if (Falls > Respawns) { Lost = true; SpeedVoice.Say(Gig.Boss + "_win", SpeedVoice.Call); }
        }
        internal override void Cleared() { if (boss != null && boss.Beaten) Won = true; }
        internal override bool Second(ProgressionEvent e) { return Gig.Id == "vandal" ? boss != null && boss.Tricks >= 3 : Gig.Id == "splitlip" ? boss != null && boss.Tricks >= 2 : Clock < (Gig.Id == "the_headliner" ? 360f : 180f); }
        internal override bool Third(ProgressionEvent e) { return Gig.Id == "vandal" ? Clock < 240f : Gig.Id == "splitlip" ? Clock < 180f : Gig.Id == "the_headliner" ? boss != null && boss.Tricks > 0 : Falls <= 1; }
        internal override string Main { get { return boss == null ? "HERE IT COMES" : boss.Left + (boss.Left == 1 ? " MORE OPENING" : " OPENINGS"); } }
        internal override string WonTitle { get { return SpeedBoss.NameOf(Gig.Boss) + " IS DOWN"; } }
        internal override string LostTitle { get { return SpeedBoss.NameOf(Gig.Boss) + " STANDS"; } }
    }

    /// <summary>NOISE COMPLAINT: five amps around the map, guards without end, and a song that is running out.</summary>
    sealed class GigNoise : GigJob
    {
        const int Amps = 5; const float Song = 240f, Tough = 1100f;
        sealed class Eyes : BotPuppet { internal Eyes(R23PlayableLoop loop) { Loop = loop; } internal override void Step(float dt) { } }
        AmpStacks stacks; readonly Dictionary<AmpStacks.Stack, SpeedMark> marks = new Dictionary<AmpStacks.Stack, SpeedMark>(); int broken, total; float warned = 999f;
        internal override R24PlayableMatchRules Rules(string map) { return R24PlayableMatchRules.ForPreset("waves", map); }
        internal override NightPlan Plan(int seed) { return new GigPlan(seed, Gig, 9000, 5, i => i % 5 == 3 ? NightRole.Flyer : i % 5 == 4 ? NightRole.Rusher : NightRole.Regular); }
        internal override void Begin()
        {
            stacks = AmpStacks.Raise(Loop); stacks.Toughness = Tough; stacks.RestockSeconds = 0f; stacks.Broke += Broke; var eyes = new Eyes(Loop); var bounds = Loop.Map.Bounds; Vector3 me = Loop.Rig.FeetWorld; float reach = Mathf.Clamp(Mathf.Min(bounds.extents.x, bounds.extents.z) * .8f, 28f, 95f);
            // One in sight of the start, the rest around the map: a round trip, not a walk.
            for (int i = 0; i < Amps; i++)
            {
                Vector3 at; bool found = false; for (int t = 0; t < 5 && !found; t++) { Vector3 round = i == 0 ? me : new Vector3(bounds.center.x, me.y, bounds.center.z); found = eyes.Place(round, i == 0 ? 24f : reach * (.45f - t * .06f), i == 0 ? 40f : reach * (1f - t * .1f), i == 0 ? Loop.Rig.Head.transform.eulerAngles.y : i * 90f + t * 21f, out at, AmpStacks.Tall + .5f, .95f); if (found) { foreach (var s in stacks.All) if ((s.Position - at).sqrMagnitude < 400f) found = false; if (found) { var stack = stacks.Stand(at, me, .3f + i * .5f); marks[stack] = SpeedMark.Create(Run.transform, "AMP", new Color32(0xFF, 0xC2, 0x1F, 0xFF)); } } }
            }
            total = Mathf.Max(1, stacks.All.Count); Debug.Log("GIG amps=" + stacks.All.Count);
        }
        void Broke(AmpStacks.Stack s, bool yours)
        {
            broken++; SpeedMark m; if (marks.TryGetValue(s, out m)) { Object.Destroy(m.gameObject); marks.Remove(s); } SpeedModifierBus.RaiseSfx("crowd_cheer", Vector3.zero, .8f);
            if (broken >= total) { Won = true; return; } if (SpeedHeat.Live && !SpeedHeat.Warping) SpeedHeat.Meter.Add(HeatMeter.Full); // what an amp is good for
            Slam(broken == total - 1 ? "ONE AMP LEFT" : total - broken + " AMPS LEFT", "YOUR WARP IS FULL", true);
        }
        float Left { get { return Song - Clock; } }
        internal override void Step(float dt, bool live)
        {
            if (stacks == null || Run.Done) return;
            var eye = Loop.Rig.Head.transform; foreach (var pair in marks)
            {
                // 0.4.1 ("what do the amps do, why are they marked?"): the tape says what to do with it, then how much of it is left.
                float whole = pair.Key.HealthLeft; pair.Value.Say(whole > .995f ? "SHOOT IT" : Mathf.Max(1, Mathf.CeilToInt(whole * 100f)) + "%");
                pair.Value.Step(pair.Key.Position + Vector3.up * (AmpStacks.Tall + .4f), eye, 3f);
            }
            if (Left <= 60f && warned > 60f) Slam("LAST VERSE", "ONE MINUTE", false); else if (Left <= 10f && warned > 10f) Slam("10 SECONDS", null, false); warned = Left;
            if (Left <= 0f || Falls > Respawns) Lost = true;
        }
        internal override void End() { AmpStacks.Clear(); }
        internal override bool Second(ProgressionEvent e) { return Left >= 60f; }
        internal override bool Third(ProgressionEvent e) { return Falls == 0; }
        internal override string Label { get { return "SHOOT THE AMPS"; } }
        internal override string Main { get { return (total == 0 ? "" : total - broken + " LEFT  ") + Time_(Left); } }
        internal override string WonTitle { get { return "SILENCE"; } }
        internal override string LostTitle { get { return Left <= 0f ? "THEY FINISHED THE SONG" : "THROWN OUT"; } }
    }
}
#endif
