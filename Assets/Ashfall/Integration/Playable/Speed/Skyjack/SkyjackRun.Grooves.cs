#if UNITY_6000_0_OR_NEWER
using System.Collections.Generic;
using UnityEngine;
using T = Ashfall.Integration.Playable.Speed.SkyjackTrack;

namespace Ashfall.Integration.Playable.Speed
{
    // Grooves for you (0.3.0 spec 4.1): stay within 1.6 m of a line somebody flew and it carries you. Your own from the
    // last lap is worth 5 m/s, anyone else's 8. The line helps you hold it, and lets go when you steer away.
    public sealed partial class SkyjackRun
    {
        SkyjackGrooves grooves;
        int rideOwner = -1, rideShown = -1; float rideGain, rideLost, rideFor, rideFlash = -99;
        internal float GrooveSeconds, RivalGrooveSeconds, RivalGrooveMetres;
        public string TrickSummary => "smashes=" + Smashes + " rams=" + Rams + " near=" + NearPasses + " groove=" + GrooveSeconds.ToString("0.0") + "s rivalGroove=" + RivalGrooveSeconds.ToString("0.0") +
            "s/" + RivalGrooveMetres.ToString("0") + "m pedals=" + PedalsUsed + " rivalPedals=" + racers.RivalPedals + " rivalWarps=" + racers.RivalWarps + " echoesPopped=" + racers.EchoesPopped + " blade=" + BladeParries + " heatWarps=" + SpeedHeat.Meter.Warps;

        // Rivals first, then the humans in roster order.
        int MyGroove => racers.All.Count + racers.LocalHuman;

        void GroovesBuild()
        {
            if (!SpeedToybox.Grooves || plan.Trial) return;
            var inks = new List<Color>();
            foreach (var r in racers.All) inks.Add(r.Ink);
            for (int k = 0; k < racers.HumanCount; k++) inks.Add(k == racers.LocalHuman ? new Color(1, .86f, .45f) : HumanInk(k));
            grooves = new SkyjackGrooves(transform, inks, MyGroove) { Wires = SpeedToybox.LiveWires };
            WiresBuild(inks.Count);
        }

        string HumanName(int human)
        {
            if (human == racers.LocalHuman) return "YOU";
            for (int k = 0; k < remoteCount; k++) if (remotes[k].Human == human) return remotes[k].Name;
            return "A PILOT";
        }
        Color HumanInk(int human)
        {
            for (int k = 0; k < remoteCount; k++) if (remotes[k].Human == human) return remotes[k].Ink;
            return Color.white;
        }

        /// <summary>You were knocked off your line or put somewhere else: the groove you are drawing starts a new stroke.</summary>
        void Lift() { grooves?.Lift(MyGroove); rideOwner = -1; rideFor = 0; }

        void GroovesStep(float dt, Vector3 eye, bool flying)
        {
            if (grooves == null) { SpeedBoostSystem.RideThrust = SpeedBoostSystem.RideTop = 0; return; }
            if (phase == Phase.Race)
            {
                for (int i = 0; i < racers.All.Count; i++) { var r = racers.All[i]; if (r.Finish < 0) grooves.Write(i, r.Progress, r.Lat, r.Vert); }
                for (int k = 0; k < racers.HumanCount; k++)
                {
                    ref var h = ref racers.Humans[k];
                    if (h.Active && h.Flying) grooves.Write(racers.All.Count + k, h.Progress, h.Lat, h.Vert);
                }
            }
            if (grooves.Wires && phase == Phase.Race) WiresStep(dt, flying);
            bool on = false; float pull = SpeedGliders.Current.Pull * (plan.Twisted("groove_night") ? 2f : 1f), wantTop = 0, wantThrust = 0;
            if (flying)
            {
                ref var me = ref racers.Humans[racers.LocalHuman];
                float hold = rideOwner >= 0 ? SkyjackGrooves.Hold * 1.3f : SkyjackGrooves.Hold; // easier to keep than to find
                if (grooves.Find(MyGroove, Progress, me.Lat, me.Vert, hold, out int owner, out float la, out float ve))
                {
                    on = true;
                    bool rival = owner != MyGroove;
                    rideFor += dt;
                    if (owner != rideOwner)
                    {
                        rideFor = 0;
                        if (rideOwner < 0 && rideLost > .5f)
                        {
                            SpeedModifierBus.RaiseSfx(rival ? "groove_rival" : "groove_lock", Vector3.zero, .55f);
                            Buzz(.3f, .05f);
                        }
                        rideOwner = owner;
                        if (owner != rideShown || Seconds - rideFlash > 8) { rideShown = owner; rideFlash = Seconds; }
                    }
                    rideLost = 0;
                    float gain = (rival ? SkyjackGrooves.RivalBoost : SkyjackGrooves.OwnBoost) * pull;
                    Vector3 v = loop.Rig.MotionVelocity;
                    // The step up in speed comes in over half a second; after that the thrust below holds it.
                    if (rideGain < gain) { float add = Mathf.Min(gain - rideGain, dt * 16); if (v.magnitude < 72) Kick(v, add); rideGain += add; }
                    // Unpowered these thrusts settle 5 and 8 m/s above ordinary gliding (FlightMachine.CoastDrag).
                    wantTop = gain; wantThrust = (rival ? 3.7f : 2.8f) * pull;
                    // Only sideways, and gently: you can always steer out.
                    Vector3 toward = T.Right(Progress) * (la - me.Lat) + T.Up(Progress) * (ve - me.Vert);
                    Vector3 drift = Vector3.ProjectOnPlane(v, T.Forward(Progress));
                    Vector3 fix = Vector3.ClampMagnitude(toward * 2.2f - drift * .35f, 5) * dt;
                    if (fix.sqrMagnitude > 1e-8f) Kick(fix, fix.magnitude);
                    SpeedHeat.Flow(HeatFlow.Groove, dt);
                    GrooveSeconds += dt;
                    if (rival) { RivalGrooveSeconds += dt; RivalGrooveMetres += v.magnitude * dt; }
                }
            }
            if (!on)
            {
                rideLost += dt;
                if (rideLost > .3f) { rideOwner = -1; rideFor = 0; }
                rideGain = Mathf.MoveTowards(rideGain, 0, dt * 6);
            }
            SpeedBoostSystem.RideThrust = Mathf.MoveTowards(SpeedBoostSystem.RideThrust, wantThrust, dt * 12);
            SpeedBoostSystem.RideTop = Mathf.MoveTowards(SpeedBoostSystem.RideTop, wantTop, dt * 14);
            grooves.Tick(dt, Progress, rideOwner);
        }

        string GrooveLabel => rideOwner < 0 ? null : rideOwner == MyGroove ? "YOUR GROOVE" : (rideOwner < racers.All.Count ? racers.All[rideOwner].Name : HumanName(rideOwner - racers.All.Count)) + "'S GROOVE";
    }
}
#endif
