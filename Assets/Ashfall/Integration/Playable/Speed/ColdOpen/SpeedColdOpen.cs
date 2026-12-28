#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using Ashfall.Integration.Playable.Match;
using Ashfall.Integration.Playable.Progression;
using Ashfall.Integration.Playable.Speed.AllNighter;
using Ashfall.Integration.Playable.UI.Zine;
using TMPro;
using UnityEngine;

namespace Ashfall.Integration.Playable.Speed
{
    /// <summary>
    /// The first minute of the game (0.3.0 spec 9.1). Black, wind, one bass note; then you are falling over the pier. ARMS OUT. The way
    /// pulls you through a dive, a groove and the wheel while HEAT fills by itself, and your first WARP takes you through a speaker
    /// cone and out onto the home wall. Hands down or arms out, everybody gets there; squeezing both triggers skips it.
    /// </summary>
    public sealed class SpeedColdOpen : SpeedShow
    {
        public const string MapId = "forge:screamline"; const float Dark = 3.4f, Hoop = 6.2f, SkipSeconds = 1.1f; static readonly int[] Nobody = { 0, 0 };
        public static SpeedColdOpen Active { get { return Current as SpeedColdOpen; } }
        public static bool On { get { return Active != null; } }
        static R24PlayableMatchRules booked;
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] static void Forget() { booked = null; }
        internal static bool Owns(R24PlayableMatchRules r) { return booked != null && ReferenceEquals(booked, r); }
        internal static int[] CrewFor(R24PlayableMatchRules r) { return Owns(r) ? Nobody : null; }
        internal static R24PlayableMatchRules Book() { return booked = World.R23MapCatalog.Find(MapId) == null ? null : R24PlayableMatchRules.ForPreset("team_respawn", MapId).With("time_limit", 0).With("score_limit", 0).With("jetpack", false).With("vehicles", false); }

        enum Part { Black, Fall, Fly, Now, Warp, Out }
        R23PlayableLoop loop; ColdRoute way; Part part; float clock, total, s, skip, landed, armsAt = -1f; bool done, rail, saidArms, opened; ColdStage stage; ColdCurtain curtain; ColdWords words; int nextRing; Vector3 last;
        public string Now { get { return part.ToString(); } } public float Clock { get { return total; } } public float Along { get { return s; } } public int Rings { get { return nextRing; } }

        internal static void Begin(R23PlayableLoop owner)
        {
            var c = Stage<SpeedColdOpen>(owner, "THE COLD OPEN"); c.loop = owner; c.way = new ColdRoute(owner.Map.transform); c.stage = ColdStage.Create(c.transform, c.way, Hoop); c.curtain = ColdCurtain.Create(owner.Rig.Head.transform); c.curtain.Set(Color.black, 1f); c.words = ColdWords.Create(c.transform, owner.Rig.Head.transform);
            SpeedNightFx.Need(owner.Rig.Head.transform, owner.transform); owner.Gameplay.HolsterCurrent(); owner.UI.RefreshHudBand(); c.Hang(); Debug.Log("COLD OPEN starts");
        }
        void Hang() { Vector3 at = way.World(ColdRoute.Drop); loop.Rig.SetSpawn(at, at + Vector3.left * 50f + Vector3.down * 6f); loop.Calibration.NotifyRootPoseReset(); last = at; }

        internal override int Respawns { get { return 99; } }
        internal override bool Over { get { return false; } }
        internal override string Mode { get { return ProgressionEvent.Soundcheck; } }
        internal override bool Won { get { return true; } }
        internal override bool Return() { Hang(); return true; }
        internal override void Closing(bool finished) { }
        /// <summary>The flight pays once, for whoever stayed to the end.</summary>
        internal override void Fill(ProgressionEvent e) { e.Kind = done ? ProgressionEvent.Soundcheck : ProgressionEvent.Match; e.Finished = done; e.ActiveSeconds = 0; }
        internal override string ResultTitle(int cleared) { return ""; }
        internal override string ResultLine(int cleared) { return ""; }
        internal override string HudLabel(int wave, bool breather) { return ""; }
        internal override string HudMain(int left, bool breather, float remaining) { return ""; }
        protected override void Shut() { SpeedModifierBus.RaiseSfx("stop:groove_ride", Vector3.zero, 0f); SpeedHeat.ClearMods(); if (loop != null) { loop.Gameplay.SetWeaponPresentationSuppressed(false); loop.UI.RefreshHudBand(); } if (curtain != null) curtain.Leave(); }

        internal override void Step(float dt, bool live)
        {
            if (!live || dt <= 0f) return; clock += dt; total += dt; var rig = loop.Rig; loop.Gameplay.SetWeaponPresentationSuppressed(true); if (loop.Gameplay.Health < 90f) loop.TryApplyGain(100f, 100f, false);
            stage.Step(dt, rig.Head.transform.position, s, part >= Part.Now); words.Step(dt); if (Skipping(dt)) return;
            if (Lost(dt)) return;
            switch (part)
            {
                case Part.Black: Black(dt); break;
                case Part.Fall: Fall(dt); break;
                case Part.Fly: Fly(dt); break;
                case Part.Now: Wait(dt); break;
                case Part.Warp: Through(dt); break;
                default: if (clock > .42f) Leave(true); break;
            }
            last = rig.FeetWorld;
        }
        /// <summary>The first minute of the game may never leave you standing: no way made for three seconds puts you back on it, and it always ends.</summary>
        bool Lost(float dt)
        {
            if (total > 100f && part != Part.Out) { curtain.Set(Color.black, 1f); Debug.Log("COLD OPEN ran long"); Leave(true); return true; }
            if (part != Part.Fly && part != Part.Now) { still = 0f; furthest = -10f; return false; }
            if (s > furthest + 6f) { furthest = s; still = 0f; return false; }
            if ((still += dt) < 3f) return false; still = 0f; s = Mathf.Min(way.Length - 200f, s + 6f); Vector3 at = way.At(s); loop.Rig.SetSpawn(at, at + way.Way(s) * 40f); loop.Calibration.NotifyRootPoseReset(); last = at; flowing = false; furthest = s;
            Debug.Log("COLD OPEN put back on the way at " + s.ToString("0")); return false;
        }
        float still, furthest = -10f;
        void Go(Part next) { part = next; clock = 0f; if (next == Part.Fall) flowing = false; }
        /// <summary>
        /// grip: how fast the flight takes up a new direction. The body then follows the flight itself frame by frame, because spread arms
        /// have a will of their own: the glider would turn every gentle push back to where you look.
        /// </summary>
        void Steer(Vector3 want, float grip, float dt)
        {
            Vector3 have = loop.Rig.MotionVelocity; if (!flowing) { flowing = true; flow = have; } flow = Vector3.Lerp(flow, want, 1f - Mathf.Exp(-grip * dt)); Vector3 push = flow - have; if (push.sqrMagnitude > .0001f) SpeedModifierBus.RaiseVelocityImpulse(push.normalized, push.magnitude);
        }
        Vector3 flow; bool flowing;

        bool Skipping(float dt)
        {
            if (part == Part.Out || total < .5f) return false; var rig = loop.Rig; bool both = rig.LeftInput.Tracked && rig.RightInput.Tracked && rig.LeftInput.Trigger > .7f && rig.RightInput.Trigger > .7f; skip = both ? skip + dt : 0f;
            if (part == Part.Black) curtain.Set(Color.black, 1f); if (skip < SkipSeconds) return false; curtain.Set(Color.black, 1f); Debug.Log("COLD OPEN skipped after " + total.ToString("0.0") + " s"); Leave(false); return true;
        }

        void Black(float dt)
        {
            if (total - dt < .15f && total >= .15f) { SpeedModifierBus.RaiseSfx("cold_wind", Vector3.zero, .8f); words.Say(null, "SQUEEZE BOTH TRIGGERS TO SKIP", ZineTheme.PaperShown, 2.4f); }
            if (clock - dt < 1.25f && clock >= 1.25f) SpeedModifierBus.RaiseSfx("cold_bass", Vector3.zero, 1f);
            Steer(Vector3.zero, 12f, dt); if (clock < Dark) return; Hang(); SpeedModifierBus.RaiseVelocityImpulse(new Vector3(-9f, -7f, 0f).normalized, 11f); curtain.Fade(Color.black, 1f, 0f, 1.3f); Go(Part.Fall);
        }
        void Fall(float dt)
        {
            // The first two seconds belong to the view.
            if (!saidArms && clock > 1.7f) { saidArms = true; armsAt = clock; SpeedVoice.Say("mc_arms_out", SpeedVoice.Call); words.Say("ARMS OUT", "YOUR WINGS OPEN BY THEMSELVES", ZineTheme.Gold, 6f); }
            if (clock > 4f) loop.Rig.RaceWings = true; // whoever does nothing flies as well
            if (loop.Rig.IsGliding && clock > 1.2f) opened = true; if (opened || clock > 5.6f) { if (opened) words.Off(); s = way.Nearest(loop.Rig.FeetWorld, 0f, 160f); Go(Part.Fly); return; }
            Steer(new Vector3(-13f, Mathf.Max(-34f, -9f - clock * 9f), 0f), 2.2f, dt);
        }

        /// <summary>Along the way: loose in the open, tight on the rail and through the wheel.</summary>
        void Follow(float speed, float dt)
        {
            Vector3 feet = loop.Rig.FeetWorld; s = way.Nearest(feet, s, 26f); Vector3 line = way.At(s), dir = way.Way(s + 2f), off = line - feet; off -= dir * Vector3.Dot(off, dir); float slack = way.Slack(s); Vector3 flat = new Vector3(off.x, 0f, off.z); float side = flat.magnitude; if (side > .01f) flat *= Mathf.Max(0f, side - slack) / side;
            // In the open you lean where you look, a few meters to each side.
            Vector3 look = loop.Rig.Head.transform.forward, right = Vector3.Cross(Vector3.up, dir).normalized; float lean = slack < .6f ? 0f : Mathf.Clamp(Vector3.Dot(look, right) * 2.2f, -1f, 1f) * Mathf.Min(7f, slack * 2.4f);
            Steer(dir * speed + right * lean + Vector3.ClampMagnitude(new Vector3(flat.x, off.y, flat.z) * (slack < .6f ? 4.5f : 2.2f), 15f), slack < .6f ? 7f : 3.4f, dt);
        }
        void Fly(float dt)
        {
            if (clock > 1.5f && loop.Rig.IsGliding) words.Off(); Follow(Mathf.Min(way.Speed(s), 16f + clock * 14f + Mathf.Max(0f, loop.Rig.MotionVelocity.magnitude - 10f) * .4f), dt); Take();
            bool on = s > way.Of(ColdRoute.RailFrom) && s < way.Of(ColdRoute.RailTo); if (on != rail) { rail = on; SpeedModifierBus.RaiseSfx(on ? "groove_lock" : "stop:groove_ride", loop.Rig.FeetWorld, 1f); } if (rail) SpeedModifierBus.RaiseSfx("loop:groove_ride", loop.Rig.FeetWorld, .8f);
            // HEAT comes with the way, never full before its moment.
            float end = way.Of(ColdRoute.Gate), k = Mathf.Clamp01(s / end); SpeedHeat.FloorMod = 95f * k; SpeedHeat.Meter.Set(Mathf.Clamp(SpeedHeat.Meter.Value, 95f * k, 97f)); if (s < end - 6f) return;
            SpeedHeat.FloorMod = 100f; SpeedHeat.NoDrain = true; SpeedHeat.Meter.Set(100f); SpeedVoice.Say("mc_now", SpeedVoice.Call); words.Say("NOW", SpeedControlsConfig.WarpMove(), ZineTheme.Gold, 30f); SpeedModifierBus.RaiseSfx("cold_bass", Vector3.zero, .9f); Go(Part.Now);
        }
        void Take()
        {
            int ring = stage.Pass(last, loop.Rig.FeetWorld + Vector3.up * .9f, s, way); if (ring < 0) return; nextRing = ring + 1; Vector3 at = loop.Rig.FeetWorld + Vector3.up; SpeedModifierBus.RaiseSfx("boost_ring", at, 1f); SpeedNightFx.Active?.Star(at + loop.Rig.MotionVelocity * .05f, 2.6f, new Color(1f, .76f, .12f), .3f);
        }
        void Wait(float dt)
        {
            Take(); SpeedHeat.FloorMod = 100f; bool near = s > way.Length - 190f; Follow(way.Speed(s), dt); if (!SpeedHeat.Warping && (clock > 6.5f || near) && SpeedHeat.Active != null) SpeedHeat.Active.TryWarp(way.Way(s)); if (SpeedHeat.Warping || clock > 9f) { words.Off(); SpeedHeat.FloorMod = 0f; stage.Open = true; Go(Part.Warp); }
        }
        void Through(float dt)
        {
            Vector3 cone = way.World(ColdRoute.Speaker) + Vector3.down * 1f, feet = loop.Rig.FeetWorld, to = cone - feet; Steer(to.normalized * Mathf.Min(88f, 46f + clock * 60f), 6f, dt); float left = feet.x - cone.x; if (left > 30f && clock < 8f) { curtain.Set(new Color(1f, .93f, .84f), Mathf.Clamp01(1f - (left - 30f) / 60f) * .55f); return; }
            curtain.Fade(new Color(1f, .95f, .88f), .6f, 1f, .10f); SpeedModifierBus.RaiseSfx("warp_smash", Vector3.zero, 1f); SpeedModifierBus.RaiseSfx("crowd_high", Vector3.zero, .7f); Go(Part.Out);
        }

        void Leave(bool finished)
        {
            loop.Rig.RaceWings = false; done = finished; Debug.Log("COLD OPEN ends after " + total.ToString("0.0") + " s, finished=" + finished); var c = curtain; curtain = null; var ui = loop.UI; loop.ReturnToLobby(); if (c != null) c.Leave(finished ? 1.1f : .6f); ui.FirstWall();
        }
    }
}
#endif
