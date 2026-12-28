using System;
using System.Collections.Generic;
using Ashfall.Core;
namespace Ashfall.Modules.Flight
{
    internal static class V
    {
        internal static Float3 Add(Float3 a, Float3 b) { return new Float3(a.X+b.X,a.Y+b.Y,a.Z+b.Z); }
        internal static Float3 Sub(Float3 a, Float3 b) { return new Float3(a.X-b.X,a.Y-b.Y,a.Z-b.Z); }
        internal static Float3 Mul(Float3 a, float s) { return new Float3(a.X*s,a.Y*s,a.Z*s); }
        internal static float Dot(Float3 a, Float3 b) { return a.X*b.X+a.Y*b.Y+a.Z*b.Z; }
        internal static float Len(Float3 a) { return (float)Math.Sqrt((double)a.X*a.X+(double)a.Y*a.Y+(double)a.Z*a.Z); }
        internal static Float3 Unit(Float3 a) { float l=Len(a); return l>0.00001f?Mul(a,1/l):new Float3(); }
        internal static float Clamp(float a,float lo,float hi) { return Math.Max(lo,Math.Min(hi,a)); }
        internal static bool Finite(double a) { return !Double.IsNaN(a)&&!Double.IsInfinity(a); }
        internal static bool Bounded(Float3 a,float limit) { return a.IsFinite&&Math.Abs(a.X)<=limit&&Math.Abs(a.Y)<=limit&&Math.Abs(a.Z)<=limit; }
        internal static Float3 Toward(Float3 a,Float3 b,float d)
        {
            double x=(double)b.X-a.X,y=(double)b.Y-a.Y,z=(double)b.Z-a.Z;
            double length=Math.Sqrt(x*x+y*y+z*z);
            if(length<=d)return b;
            double scale=d/length;
            return new Float3((float)(a.X+x*scale),(float)(a.Y+y*scale),(float)(a.Z+z*scale));
        }
    }
    // Session-scoped bounded replay fence. External gate additionally verifies host actor/tick ownership.
    internal sealed class CommandFence
    {
        readonly string session,actor; readonly long epoch; readonly IAuthorityGate gate;
        readonly Dictionary<string,long> seen=new Dictionary<string,long>(4096,StringComparer.Ordinal);
        readonly string[] expired=new string[4096];
        long newest=-1;
        internal bool AllowsTick(long tick) { return tick >= newest; }
        internal bool HasCommand(string id) { return id!=null&&seen.ContainsKey(id); }
        internal void AdvanceFloor(long tick) { newest=Math.Max(newest,tick); }
        internal CommandFence(string session,string actor,long epoch,IAuthorityGate gate)
        { if(String.IsNullOrEmpty(session)||String.IsNullOrEmpty(actor)||gate==null)throw new ArgumentException("authority scope"); this.session=session;this.actor=actor;this.epoch=epoch;this.gate=gate; }
        // Validation never mutates this fence. Host gate must be an authorization/replay
        // decision, not a gameplay commit; its own external bookkeeping is host-owned.
        internal RuleResult Validate(CommandContext c)
        {
            if(!c.IsAuthority||c.SessionId!=session||c.ActorId!=actor||c.AuthorityEpoch!=epoch||c.Tick<0||c.Tick<newest||String.IsNullOrEmpty(c.CommandId))return RuleResult.Reject("authority scope/tick");
            if(seen.ContainsKey(c.CommandId))return RuleResult.Reject("replay");
            long edge=Math.Max(newest,c.Tick)-256;int retained=0;
            foreach(var p in seen)if(p.Value>=edge)retained++;
            if(retained>=4096)return RuleResult.Reject("command window full");
            return gate.Validate(c);
        }
        internal void Commit(CommandContext c)
        {
            long edge=Math.Max(newest,c.Tick)-256;int count=0;
            foreach(var p in seen)if(p.Value<edge)expired[count++]=p.Key;
            for(int i=0;i<count;i++){seen.Remove(expired[i]);expired[i]=null;}
            newest=Math.Max(newest,c.Tick);seen.Add(c.CommandId,c.Tick);
        }
        internal CommandFence Stage(CommandContext c)
        {
            var next=new CommandFence(session,actor,epoch,gate);
            next.newest=newest;foreach(var pair in seen)next.seen.Add(pair.Key,pair.Value);
            next.Commit(c);return next;
        }
        internal RuleResult Take(CommandContext c)
        {RuleResult r=Validate(c);if(r.Accepted)Commit(c);return r;}
    }

    public enum FlightMode { Ground, Air, Glide, Dive, Launch, Suspended }
    public struct FlightFrame
    {
        public float DeltaSeconds;
        public bool CeilingBlocked, Supported, InputEnabled, Tracked, Paused, InventoryOpen, Climbing, Mantling, DesktopGlide, XR, HandsReady, DiveForward;
        public Float3 Velocity, Forward, MoveDirection, WalkTarget, LeftHand, RightHand;
        // Analog forward stick (-1..1) for dive pitch; 0 means DiveForward alone requests a full dive.
        public float DiveAxis;
        public float HeadPitchRadians, FlightThrustBonus, FlightMaxSpeedBonus;
        // v0.2.1 boost release: the jetpack afterburner's share of FlightThrustBonus (m/s^2). Only this feeds the boost wake,
        // so pad, ring and kill boosts and speed already carried into the burn (a dive) keep the ordinary coast and cap.
        public float JetThrust;
        public float? FlightDragScale; // Unset uses the baseline coefficient.
        // NearGround is the legacy desktop step-down hint. DownhillRun comes from a directional support query.
        public bool NearGround, DownhillRun;
        // SPEED Y-to-fly: the off-hand secondary button requests airplane glide while airborne (hold or latched tap).
        public bool ButtonGlide;
        // The heading and stick direction already include this frame's player turn.
        public bool PlayerTurned;
        // 0.3.0 gliders and WARP steering help. 0 means 1 (unset), so every older caller and record keeps its flight.
        public float TurnScale, TopScale, DiveScale, ClimbScale;
        internal static float Scale(float v){return v>0f?v:1f;}
        public Float3? BallisticVelocity; // Optional input velocity for a caller that supplies its own ballistic model.
    }
    public sealed partial class FlightMachine
    {
        FlightSettingsSnapshot settings=FlightSettingsSnapshot.Default;
        long settingsRevision;
        public FlightSettingsSnapshot Settings {get{return settings;}}
        public long SettingsRevision {get{return settingsRevision;}}
        // Privileged host publication: the actual actor/epoch gate and replay fence
        // authorize replacement. No callback occurs after the final revision check.
        public RuleResult PublishSettings(CommandContext c,long expectedGeneration,long revision,FlightSettingsSnapshot snapshot)
        {
            if(snapshot==null||inactive||expectedGeneration!=generation||revision<=settingsRevision||revision==long.MaxValue||
                c.Tick<=lifecycleTick||lifecycleCommands.HasCommand(c.CommandId))return RuleResult.Reject("settings scope/revision");
            long before=stateRevision;
            var result=commands.Validate(c);if(!result.Accepted)return result;
            if(before!=stateRevision)return RuleResult.Reject("Flight changed during settings publication");
            commands.Commit(c);settings=snapshot;settingsRevision=revision;stateRevision++;return result;
        }
        // Flight has no complete owner checkpoint codec. New private state MUST NOT
        // be silently omitted from a historical capture or global quiescence claim.
        public RuleResult SettingsCheckpointReady()
        {return RuleResult.Reject("Flight settings v1 snapshot/revision and owner reservations require a versioned owner codec");}
        CommandFence commands;
        readonly CommandFence lifecycleCommands;
        long generation, lifecycleTick=-1, motionRevision;
        public FlightMotionReceipt PendingMotion { get; private set; }
        bool inactive;
        float fallTime, clearance, divePitch; bool ascent;
        float armsHold;
        // v0.2.1 flight: the glide-entry speed floor is granted once per airborne spell; ground, climb/mantle,
        // pad launch and respawn re-arm it, so toggling Y or flapping arms cannot pump speed.
        bool entryFloorSpent;
        // v0.2.1 boost release: speed above CoastKnee that the jetpack afterburner's thrust supplied. It fades a little faster than
        // ordinary coasting once the boost ends, and lets the boosted top speed bleed off instead of clipping.
        float boostWake;
        public FlightMode Mode { get; private set; }
        public Float3 Velocity { get; private set; }
        public float GlideSpeed { get; private set; }
        public float AirSpeedMps => V.Len(Velocity);
        public float PitchAngleRadians => FlightPathPitch(Velocity);

        const float RadiansPerDegree = (float)(Math.PI / 180);
        const float EntrySpeed = 12f, StallSpeed = 10.5f, CruiseLiftSpeed = 13.5f, BaseMaxSpeed = 58f; // 72 until the 2026-12-09 playtest ("decrease max speed")
        // SPEED wave 3A: sleek low-drag glider that conserves momentum.
        const float ParasiticDrag = .00032f, InducedDragCoeff = .055f;
        const float TrimPitch = -4.5f * RadiansPerDegree, RecoveryPitch = -18f * RadiansPerDegree;
        // v0.2.3 (author: "lose speed faster when not using jetpack"): unpowered glide, coast and horizontal freefall shed
        // half their speed above CoastKnee in ~0.87 s (was 1.5 s above 38). 58 -> ~36 m/s in 2 s level; a steep unpowered
        // dive settles near 40 m/s. Jetpack afterburner or boost thrust >= CoastPoweredThrust switches it off.
        public const float CoastKnee = 30f, CoastDecay = .8f, CoastPoweredThrust = 8f;
        // v0.2.1 boost release (assignment 9): the boost-supplied excess decays at CoastDecay*(1+BoostWakeGain), and
        // speed above the lowered cap bleeds at BoostCapBleed per second instead of clipping in one frame.
        public const float BoostWakeGain = .5f, BoostCapBleed = 6f;
        public static float CoastDrag(float speed, float thrust)
        {
            float unpowered = 1f - V.Clamp(thrust / CoastPoweredThrust, 0f, 1f);
            return unpowered * CoastDecay * Math.Max(0f, speed - CoastKnee);
        }

        static float FlightPathPitch(Float3 velocity)
        {
            float speed = V.Len(velocity);
            return speed > .001f ? (float)Math.Asin(V.Clamp(velocity.Y / speed, -1f, 1f)) : 0f;
        }

        static bool ValidAirplaneInput(FlightFrame frame)
        {
            return V.Finite(frame.HeadPitchRadians) && Math.Abs(frame.HeadPitchRadians) <= Math.PI &&
                V.Finite(frame.FlightThrustBonus) && Math.Abs(frame.FlightThrustBonus) <= 1000f &&
                V.Finite(frame.FlightMaxSpeedBonus) && Math.Abs(frame.FlightMaxSpeedBonus) <= 1000f &&
                V.Finite(frame.JetThrust) && frame.JetThrust >= 0f && frame.JetThrust <= 1000f &&
                (!frame.FlightDragScale.HasValue || (V.Finite(frame.FlightDragScale.Value) &&
                    frame.FlightDragScale.Value >= 0f && frame.FlightDragScale.Value <= 100f)) &&
                ValidScale(frame.TurnScale) && ValidScale(frame.TopScale) && ValidScale(frame.DiveScale) && ValidScale(frame.ClimbScale);
        }
        static bool ValidScale(float v)
        {
            return V.Finite(v) && v >= 0f && v <= 4f;
        }
        public FlightMachine(string session,string actor,long epoch,IAuthorityGate gate,float effectiveWalkSpeed,float networkFlightMultiplier)
        {
            if(!V.Finite(effectiveWalkSpeed)||effectiveWalkSpeed<=0||!V.Finite(networkFlightMultiplier)||networkFlightMultiplier<=0)throw new ArgumentException("flight speed");
            GlideSpeed=effectiveWalkSpeed*(12f/6.5f)*networkFlightMultiplier;
            if(!V.Finite(GlideSpeed)||GlideSpeed>1000)throw new ArgumentException("flight speed overflow");
            commands=new CommandFence(session,actor,epoch,gate);
            lifecycleCommands=new CommandFence(session,actor,epoch,gate);
        }
        public RuleResult ResetActor(CommandContext c,long nextGeneration,FlightLifecycle reason,IFlightLifecycleAuthorization authorization)
        {
            if(authorization==null||nextGeneration<=generation||!Enum.IsDefined(typeof(FlightLifecycle),reason)||!commands.AllowsTick(c.Tick)||commands.HasCommand(c.CommandId))return RuleResult.Reject("lifecycle generation/tick");
            RuleResult r=lifecycleCommands.Validate(c);if(!r.Accepted)return r;
            r=authorization.ValidateTransition(c,nextGeneration,reason);if(!r.Accepted)return r;
            lifecycleCommands.Commit(c);commands.AdvanceFloor(c.Tick);generation=nextGeneration;lifecycleTick=c.Tick;
            stateRevision++;PendingMotion=null;
            inactive=reason!=FlightLifecycle.Respawn;
            Velocity=new Float3();Mode=FlightMode.Ground;fallTime=clearance=divePitch=0;ascent=false;armsHold=0;entryFloorSpent=false;boostWake=0;
            return r;
        }
        // r2 public numeric envelope: SI per-component limits, inclusive.
        // Velocity 10000m/s, walk target 1000m/s, direction 2, root-relative hands 10m.
        public RuleResult Step(CommandContext c, FlightFrame f)
        {
            if(inactive||c.Tick<=lifecycleTick||lifecycleCommands.HasCommand(c.CommandId))return RuleResult.Reject("inactive lifecycle/replay");
            if(!ValidAirplaneInput(f)||!V.Finite(f.DeltaSeconds)||f.DeltaSeconds<=0||f.DeltaSeconds>1||!V.Finite(f.DiveAxis)||Math.Abs(f.DiveAxis)>2||!V.Bounded(f.Velocity,10000)||!V.Bounded(f.Forward,2)||!V.Bounded(f.MoveDirection,2)||!V.Bounded(f.WalkTarget,1000)||!V.Bounded(f.LeftHand,10)||!V.Bounded(f.RightHand,10))return RuleResult.Reject("invalid frame");
            long before=stateRevision;
            Float3 velocity;FlightMode mode=Mode;float fall=fallTime,clear=clearance,pitch=divePitch;bool rising=ascent,spent=entryFloorSpent;float wake=boostWake;
            Calculate(f,out velocity,ref mode,ref fall,ref clear,ref rising,ref pitch,ref spent,ref wake);
            if(f.CeilingBlocked&&velocity.Y>0){velocity=new Float3(velocity.X,0,velocity.Z);clear=0;rising=false;if(mode!=FlightMode.Suspended)mode=f.Supported?FlightMode.Ground:FlightMode.Air;}
            if(!V.Bounded(velocity,10000)||!V.Finite(fall)||!V.Finite(clear)||!V.Finite(pitch))return RuleResult.Reject("invalid derived frame");
            RuleResult r=commands.Validate(c);if(!r.Accepted)return r;
            if(before!=stateRevision)return RuleResult.Reject("Flight changed during step");
            commands.Commit(c);
            Velocity=velocity;Mode=mode;fallTime=fall;clearance=clear;ascent=rising;divePitch=pitch;armsHold=NextArmsHold(f);entryFloorSpent=spent;boostWake=wake;
            stateRevision++;PendingMotion=new FlightMotionReceipt(c,generation,++motionRevision,velocity);return r;
        }
        // Arm span is horizontal and root-relative, so seated height, calibration and yaw drop out.
        // Prime on the ground as well. Only committed frames consume the grace interval.
        float NextArmsHold(FlightFrame f)
        {
            if(f.BallisticVelocity.HasValue||!f.XR||!f.InputEnabled||!f.Tracked||f.Paused||f.InventoryOpen||f.Climbing||f.Mantling)return 0;
            if(f.HandsReady)return HorizontalDistance(f.LeftHand,f.RightHand)>=R26FreefallTuning.GlideSpread?R26FreefallTuning.GlidePoseGrace:0;
            // Bridge missing tracking only. A measured fold releases on this frame.
            return Math.Max(0,armsHold-f.DeltaSeconds);
        }
        // Bound course changes from tracked poses and movement input between player turns.
        static Float3 SteerGlide(Float3 heading,Float3 velocity,float dt)
        {
            Float3 prior=V.Unit(new Float3(velocity.X,0,velocity.Z));
            if(V.Len(prior)<.1f)return heading;
            double angle=Math.Atan2(prior.Z*heading.X-prior.X*heading.Z,V.Dot(prior,heading));
            double limit=Math.PI*dt, step=Math.Max(-limit,Math.Min(limit,angle));
            float c=(float)Math.Cos(step),s=(float)Math.Sin(step);
            return new Float3(prior.X*c+prior.Z*s,0,prior.Z*c-prior.X*s);
        }
        void Calculate(FlightFrame f,out Float3 velocity,ref FlightMode mode,ref float fall,ref float clear,ref bool rising,ref float pitch,ref bool spent,ref float wake)
        {
            velocity=f.Velocity;
            float wakeIn=wake;wake=0; // the boost wake only carries across consecutive glide frames

            if(f.Climbing||f.Mantling)spent=false;
            if(!f.InputEnabled||!f.Tracked||f.Paused||f.Climbing||f.Mantling){mode=FlightMode.Suspended;fall=0;clear=0;rising=false;pitch=0;return;}
            if(f.BallisticVelocity.HasValue){bool pad=clear>0||rising&&velocity.Y>0;clear=Math.Max(0,clear-f.DeltaSeconds);rising=pad&&rising;fall=pitch=0;mode=pad?FlightMode.Launch:f.Supported?FlightMode.Ground:FlightMode.Air;if(mode!=FlightMode.Ground)velocity=f.BallisticVelocity.Value;return;}
            bool button=f.ButtonGlide&&!f.Supported&&!f.InventoryOpen;
            bool wants=f.XR?NextArmsHold(f)>0||button:!f.InventoryOpen&&(f.DesktopGlide||button);
            if(!f.XR&&R26GlideEntry.StepDownRule&&f.NearGround&&mode!=FlightMode.Glide&&velocity.Y<=0)wants=false;
            bool launched=(rising&&velocity.Y>0)||clear>0;
            clear=Math.Max(0,clear-f.DeltaSeconds);
            if(launched&&wants&&clear<=0){rising=false;launched=false;}
            if(launched){wants=false;spent=false;}else rising=false;
            bool slopeTakeoff=f.XR&&f.Supported&&f.DownhillRun&&wants;
            bool ground=f.Supported&&!launched&&!slopeTakeoff;
            float requested=!f.InventoryOpen?R26Freefall.DiveCommand(f.DiveAxis,f.DiveForward):0;
            bool controlledGlide=wants&&!ground;
            fall=!ground&&!launched&&!controlledGlide&&velocity.Y<-.5f?Math.Min(R26FreefallTuning.DiveGateSeconds,fall+f.DeltaSeconds):0;
            // Tucking reduces drag during sustained freefall.
            float command=!controlledGlide&&fall>=R26FreefallTuning.DiveGateSeconds?requested:0;
            bool dive=command>0;
            if(dive)wants=false;
            if(ground){mode=FlightMode.Ground;fall=0;pitch=0;spent=false;return;}
            if(wants)
            {
                Float3 heading=V.Unit(new Float3(f.Forward.X,0,f.Forward.Z));
                if(V.Len(heading)<.1f)heading=new Float3(0,0,1);
                float bank=0f;
                if(f.XR&&f.HandsReady)
                {
                    float diff=f.LeftHand.Y-f.RightHand.Y;
                    bank=Math.Sign(diff)*V.Clamp((Math.Abs(diff)-.06f)/.34f,0,1);
                }
                Float3 move=new Float3(f.MoveDirection.X,0,f.MoveDirection.Z);
                if(slopeTakeoff && V.Len(move)>.1f) heading=V.Unit(move);
                else if(V.Len(move)>.1f) heading=V.Unit(V.Add(heading,V.Mul(move,.28f)));
                wake = mode == FlightMode.Glide ? wakeIn : 0f;
                velocity = FlyAirplane(f, heading, bank, velocity, mode == FlightMode.Glide, ref spent, ref wake);
                mode=FlightMode.Glide;pitch=0;return;
            }
            if(clear>0){mode=FlightMode.Launch;pitch=0;return;}
            float average;
            pitch=R26Freefall.StepPitch(pitch,command,f.DeltaSeconds,out average);
            float y=R26Freefall.Fall(velocity.Y,average,f.DeltaSeconds);
            Float3 horizontal = new Float3(velocity.X, 0, velocity.Z);
            if (V.Len(f.MoveDirection) > .00001f)
            {
                Float3 walk = new Float3(f.WalkTarget.X, 0, f.WalkTarget.Z);
                float curSpeed = V.Len(horizontal), walkSpeed = V.Len(walk);
                if (curSpeed <= walkSpeed)
                    horizontal = V.Toward(horizontal, walk, 6f * f.DeltaSeconds);
                else if (walkSpeed > .001f)
                    horizontal = V.Toward(horizontal, V.Mul(V.Unit(walk), curSpeed), 6f * f.DeltaSeconds);
            }
            float flat = V.Len(horizontal), coast = CoastDrag(flat, f.FlightThrustBonus) * f.DeltaSeconds;
            if (coast > 0f) horizontal = V.Mul(horizontal, Math.Max(CoastKnee, flat - coast) / flat);
            velocity=new Float3(horizontal.X,y,horizontal.Z);mode=dive?FlightMode.Dive:(launched?FlightMode.Launch:FlightMode.Air);return;
        }

        Float3 FlyAirplane(FlightFrame frame, Float3 desiredHeading, float bankInput, Float3 accepted, bool alreadyGliding, ref bool floorSpent, ref float wake)
        {
            // Plane flight simulator aerodynamics: conserve specific energy E = 0.5*v^2 + g*h,
            // carve coordinated banked turns from controller tilt, and arc smoothly over low-speed apexes.
            float speed = V.Len(accepted);
            float turnScale = FlightFrame.Scale(frame.TurnScale), diveScale = FlightFrame.Scale(frame.DiveScale), climbScale = FlightFrame.Scale(frame.ClimbScale);
            float maxSpeed = Math.Max(EntrySpeed, BaseMaxSpeed * FlightFrame.Scale(frame.TopScale) + frame.FlightMaxSpeedBonus);
            // v0.2.2 clearance: a glider with no airspeed (stopped against a wall or lintel) has no lift and falls. Restarting
            // it at trim every frame sent nearly all regained speed into the wall again, so it hung (about 5 cm/s sink).
            // The wall still takes the horizontal part; the rest is a fall along it. Glide entry keeps its own launch pitch.
            float pitch = speed > .5f ? FlightPathPitch(accepted) : alreadyGliding ? -72f * RadiansPerDegree : TrimPitch;
            float headPitch = frame.HeadPitchRadians;
            float trim = TrimPitch * (1f - V.Clamp(Math.Abs(headPitch) / .20f, 0f, 1f));
            float targetPitch = V.Clamp(headPitch + trim, -68f * RadiansPerDegree, 62f * RadiansPerDegree);

            // Current horizontal flight heading (preserved smoothly across ticks for real momentum inertia)
            Float3 curFlat = V.Unit(new Float3(accepted.X, 0, accepted.Z));
            Float3 heading = V.Len(curFlat) > .15f ? curFlat : desiredHeading;

            if (!alreadyGliding)
            {
                // v0.2.1: entry (Y or arms out) always launches along the player's facing, even from rest or while
                // moving backward or sideways. Jump-pad / climb-fling / dive speed carries over in magnitude.
                // The wing-catch floor is granted once per airborne spell and never pitches the launch above 10 deg.
                heading = desiredHeading;
                if (speed < EntrySpeed && !floorSpent)
                {
                    float blend = speed / EntrySpeed;
                    float launchPitch = Math.Min(targetPitch, 10f * RadiansPerDegree);
                    pitch = launchPitch + (pitch - launchPitch) * blend * blend;
                    speed = EntrySpeed;
                }
                floorSpent = true;
            }

            // Coordinated airplane banking: roll angle creates centripetal turn rate omega = g * tan(bank) / v
            float bankRad = bankInput * 50f * RadiansPerDegree * settings.GlideSteeringGain;
            float bankTan = (float)Math.Tan(V.Clamp(bankRad, -60f * RadiansPerDegree, 60f * RadiansPerDegree));
            float gLoad = 1f / Math.Max(.45f, (float)Math.Cos(V.Clamp(bankRad, -60f * RadiansPerDegree, 60f * RadiansPerDegree)));

            // Integrate in small sub-steps for crisp energy conservation
            int steps = (int)Math.Ceiling(frame.DeltaSeconds / .0125f);
            float dt = frame.DeltaSeconds / steps;
            float dragScale = frame.FlightDragScale ?? 1f;
            float parasitic = ParasiticDrag * dragScale;
            float unpowered = 1f - V.Clamp(frame.FlightThrustBonus / CoastPoweredThrust, 0f, 1f);
            float jet = frame.JetThrust;

            for (int i = 0; i < steps; i++)
            {
                // 1. Coordinated banked turn + gentle gaze/stick steering authority
                if (!frame.PlayerTurned)
                {
                    float turnSpeed = V.Clamp(speed, 11f, 38f);
                    float bankOmega = (R26FreefallTuning.Gravity * bankTan) / turnSpeed;
                    // Blend gently toward head/move heading so you can also steer smoothly by looking
                    double gazeAngle = Math.Atan2(heading.Z * desiredHeading.X - heading.X * desiredHeading.Z, V.Dot(heading, desiredHeading));
                    double gazeRate = V.Clamp((float)gazeAngle * 2.2f, -1.65f, 1.65f);
                    double totalStep = (bankOmega + gazeRate * (1f - Math.Abs(bankInput) * .55f)) * turnScale * dt;
                    double maxStep = 2.6 * turnScale * dt;
                    totalStep = Math.Max(-maxStep, Math.Min(maxStep, totalStep));
                    float cs = (float)Math.Cos(totalStep), sn = (float)Math.Sin(totalStep);
                    heading = V.Unit(new Float3(heading.X * cs + heading.Z * sn, 0, heading.Z * cs - heading.X * sn));
                }
                else
                {
                    heading = desiredHeading;
                }

                // 2. Aerodynamic lift vs gravity: high speed = crisp elevator authority;
                //    below CruiseLiftSpeed, lift drops smoothly so you arc over climb apexes like a real glider!
                float q = V.Clamp(speed / CruiseLiftSpeed, 0f, 1.5f);
                float liftFactor = Math.Min(1f, q * q);
                float authority = V.Clamp(speed / 28f, 0f, 1f);
                float maxPitchRate = (38f + 98f * authority) * RadiansPerDegree;

                float pitchCmd = targetPitch;
                if (speed < StallSpeed)
                {
                    // Smooth natural nose-over stall arc instead of rigid snapping
                    float stallBlend = 1f - V.Clamp((speed - 5f) / (StallSpeed - 5f), 0f, 1f);
                    pitchCmd = targetPitch + (RecoveryPitch - targetPitch) * stallBlend;
                }

                float desiredPitchDelta = V.Clamp(pitchCmd - pitch, -maxPitchRate * dt, maxPitchRate * dt);
                // Natural gravity arc when wing lift < weight (weightless parabola at climb apex)
                float gravityDrop = (1f - liftFactor) * (R26FreefallTuning.Gravity * (float)Math.Cos(pitch) / Math.Max(speed, 5.5f)) * dt;
                float prevPitch = pitch;
                pitch = V.Clamp(pitch + desiredPitchDelta - gravityDrop, -72f * RadiansPerDegree, 65f * RadiansPerDegree);

                // 3. Specific energy conservation: dv/dt = -g*sin(pitch) - parasitic*v^2 - inducedDrag + boostThrust
                float pullRate = Math.Abs(pitch - prevPitch) / Math.Max(dt, .0001f);
                float liftLoad = Math.Max(.15f, (float)Math.Cos(pitch) * gLoad + pullRate * speed / R26FreefallTuning.Gravity * .45f);
                float induced = (InducedDragCoeff * dragScale * liftLoad * liftLoad) / Math.Max(speed, 8.5f);
                float acceleration = -R26FreefallTuning.Gravity * (float)Math.Sin(pitch) * (pitch < 0f ? diveScale : climbScale * R26FreefallTuning.Pull) -
                    parasitic * speed * speed - induced + frame.FlightThrustBonus - CoastDrag(speed, frame.FlightThrustBonus);
                // v0.2.1 boost release: extra coast decay and cap bleed apply only to the jet-supplied excess (wake);
                // unboosted glides, dives and pad/ring/kill boosts are unchanged.
                acceleration -= unpowered * CoastDecay * BoostWakeGain * Math.Min(wake, Math.Max(0f, speed - CoastKnee));
                float cap = speed > maxSpeed ? maxSpeed + Math.Min(speed - maxSpeed, wake) * Math.Max(0f, 1f - BoostCapBleed * dt) : maxSpeed;
                speed = V.Clamp(speed + acceleration * dt, 0f, cap);
                float excess = Math.Max(0f, speed - CoastKnee);
                // The wake grows by the jet's own thrust impulse and never exceeds the actual excess; it decays only while unpowered.
                wake = Math.Min(wake * Math.Max(0f, 1f - unpowered * CoastDecay * (1f + BoostWakeGain) * dt) + jet * dt, excess);
            }

            float forward = speed * (float)Math.Cos(pitch);
            return new Float3(heading.X * forward, speed * (float)Math.Sin(pitch), heading.Z * forward);
        }
        public RuleResult Launch(CommandContext c,Float3 normal,float speed,bool inputReady,bool climbing,bool mantling)
        {return Launch(c,normal,speed,inputReady,climbing,mantling,.3f);}
        public RuleResult Launch(CommandContext c,Float3 normal,float speed,bool inputReady,bool climbing,bool mantling,float linkedFlightSeconds)
        {
            if(inactive||c.Tick<=lifecycleTick||lifecycleCommands.HasCommand(c.CommandId))return RuleResult.Reject("inactive lifecycle/replay");
            if(!V.Finite(linkedFlightSeconds)||linkedFlightSeconds<.3f||linkedFlightSeconds>1.25f||!inputReady||climbing||mantling||!V.Bounded(normal,10000)||(!V.Finite(V.Dot(normal,normal))||V.Dot(normal,normal)<.1f)||!V.Finite(speed)||speed<=0||speed>1000)return RuleResult.Reject("launch eligibility");
            Float3 n=V.Unit(normal),velocity=V.Mul(n,speed);
            if(!velocity.IsFinite)return RuleResult.Reject("invalid launch velocity");
            RuleResult r=commands.Take(c);if(!r.Accepted)return r;
            stateRevision++;PendingMotion=null;Velocity=velocity;clearance=linkedFlightSeconds;ascent=n.Y>.05f;fallTime=divePitch=0;entryFloorSpent=false;boostWake=0;Mode=FlightMode.Launch;return r;
        }
        public RuleResult ApplyCollisionResult(CommandContext c,FlightMotionReceipt receipt,FlightCollisionResult result,IFlightCollisionAuthorization authorization)
        {
            if(inactive||lifecycleCommands.HasCommand(c.CommandId)||receipt==null||!Object.ReferenceEquals(receipt,PendingMotion)||receipt.Generation!=generation||
                receipt.Tick!=c.Tick||receipt.SessionId!=c.SessionId||receipt.ActorId!=c.ActorId||receipt.AuthorityEpoch!=c.AuthorityEpoch||
                authorization==null||!V.Bounded(result.Velocity,10000)||((result.Grounded||result.CeilingBlocked)&&result.Velocity.Y>0))
                return RuleResult.Reject("collision receipt/result");
            RuleResult r=commands.Validate(c);if(!r.Accepted)return r;
            r=authorization.ValidateCollision(c,receipt,result);if(!r.Accepted)return r;
            // Pure host authorization may not reenter; fail closed if it nevertheless invalidated the proposal.
            if(!Object.ReferenceEquals(receipt,PendingMotion))return RuleResult.Reject("collision proposal changed");
            // Ordinary fence publication; no mover/gravity/lifecycle reset.
            commands.Commit(c);stateRevision++;PendingMotion=null;Velocity=result.Velocity;
            if(result.Grounded||result.CeilingBlocked||result.ExternalMotionOwner){clearance=0;ascent=false;}
            else if(Velocity.Y<=0)ascent=false; // Horizontal/tilted pads retain their authored .3s clearance.
            if(result.Grounded){Mode=FlightMode.Ground;fallTime=divePitch=0;}
            else if(result.ExternalMotionOwner){Mode=FlightMode.Suspended;fallTime=divePitch=0;}
            else if(result.CeilingBlocked&&Mode!=FlightMode.Glide){Mode=FlightMode.Air;fallTime=divePitch=0;}
            return r;
        }
        static float HorizontalDistance(Float3 a,Float3 b){return V.Len(new Float3(a.X-b.X,0,a.Z-b.Z));}
    }
    public sealed class LaunchPad
    {
        public readonly string Id; public readonly Float3 Center,Normal;public readonly float Radius,Speed;
        public LaunchPad(string id,Float3 center,Float3 normal,float radius,float speed)
        {
            if(String.IsNullOrEmpty(id)||!V.Bounded(center,1000000)||!V.Bounded(normal,10000)||(!V.Finite(V.Len(normal))||V.Len(normal)<.31623f)||!V.Finite(radius)||radius<=0||radius>10000||!V.Finite(speed)||speed<=0||speed>1000)throw new ArgumentException("pad");
            Id=id;Center=center;Normal=V.Unit(normal);Radius=radius;Speed=speed;
        }
        public bool Contains(Float3 p)
        { if(!V.Bounded(p,1000000))return false;Float3 d=V.Sub(p,Center);float s=V.Dot(d,Normal);return s>=-.28f&&s<=.75f&&V.Dot(V.Sub(d,V.Mul(Normal,s)),V.Sub(d,V.Mul(Normal,s)))<=Radius*Radius; }
    }
    // One pad-contact tracker per actor. Stable pad IDs prevent duplicate colliders from double launching.
    public sealed partial class PadContacts
    {
        Dictionary<string,double> cooldown=new Dictionary<string,double>(StringComparer.Ordinal);
        double clock=-1;
        static RuleResult FindContact(LaunchPad pad,Float3 feet,Float3 previous,bool hasPrevious,out Float3 contact)
        {
            contact=feet;
            if(!pad.Contains(contact))
            {
                Float3 segment=V.Sub(feet,previous);float length2=V.Dot(segment,segment);
                if(!hasPrevious||length2>225||length2<.000001f)return RuleResult.Reject("no pad contact");
                contact=V.Add(previous,V.Mul(segment,V.Clamp(V.Dot(V.Sub(pad.Center,previous),segment)/length2,0,1)));
                if(!pad.Contains(contact))return RuleResult.Reject("no swept pad contact");
            }
            return RuleResult.Accept();
        }
        public RuleResult TryLaunch(CommandContext c,FlightMachine flight,LaunchPad pad,IFlightWorld world,Float3 feet,Float3 previous,bool hasPrevious,double now,bool ready,bool climbing,bool mantling,bool ghost)
        {
            if(flight==null||pad==null||world==null||!V.Bounded(feet,1000000)||!V.Bounded(previous,1000000)||!V.Finite(now)||now<0||now>1e12||now<clock||ghost)return RuleResult.Reject("pad observation");
            double until;if(cooldown.TryGetValue(pad.Id,out until)&&now<until)return RuleResult.Reject("pad cooldown");
            Float3 contact;RuleResult contactResult=FindContact(pad,feet,previous,hasPrevious,out contact);
            if(!contactResult.Accepted)return contactResult;
            if(!world.ClearPadContact(pad.Id,V.Add(pad.Center,V.Mul(pad.Normal,.2f)),V.Add(contact,V.Mul(pad.Normal,.12f))))return RuleResult.Reject("pad occluded");
            RuleResult r=flight.Launch(c,pad.Normal,pad.Speed,ready,climbing,mantling);
            if(r.Accepted){cooldown[pad.Id]=now+1.2;clock=now;padRevision++;}return r;
        }
    }
    // FLIGHT-DIVE (playtest 2026-11-15): the single home of every freefall/dive tuning number.
    // Pop1-style skydive: gravity is opposed by quadratic air drag, so speed settles at a
    // tunable terminal velocity. Tucking reduces drag while preserving current momentum.
    // Kept in this file because Tools/ CPU source lists name Flight files explicitly.
    public static class R26FreefallTuning
    {
        public const float Gravity=9.8f, AscentGravity=Gravity;
        // LOW GRAVITY (0.3.0 loud rule): the share of the pull left in a fall, a climb and a jump. A dive keeps all of its speed.
        public static float Pull=1f;
        // Full stick reduces drag, raising the sustained descent speed.
        // 95 m/s belly terminal: ordinary 10-70 m drops read as clean 9.8 m/s^2 gravity.
        public const float BellyTerminalSpeed=95f, DiveMultiplier=2.5f, DiveTerminalSpeed=BellyTerminalSpeed*DiveMultiplier;
        // Forward stick below the dead zone keeps belly pitch; at Full it commands head-down.
        public const float DiveStickDeadZone=.35f, DiveStickFull=.9f;
        // Root-relative horizontal hand separation in metres, for both entry and release.
        public const float GlideSpread=.9f+.1016f;
        public const float GlidePoseGrace=.15f;
        // Pitch ramp times for the full 0..1 range: tuck into the dive, and arch back out.
        public const float DiveTuckSeconds=.8f, DiveRecoverSeconds=1f;
        // Source rule: a dive is available only after this much uncontrolled freefall.
        public const float DiveGateSeconds=1f;
    }
    // FLY4 evidence controls only (scripted before/after runs); always true in play.
    public static class R26GlideEntry
    {
        // The archived FLY4 test harness sets CarriedStickRule. XR pose ownership is unconditional.
        public static bool CarriedStickRule=true, StepDownRule=true, InferredPoseRule=true;
    }
    // Pure frame-rate-independent freefall mechanics, with drag acting on descent.
    public static class R26Freefall
    {
        static float Clamp01(float a){return a<0?0:a>1?1:a;}
        public static float DescentScale(float pitch){return 1+(R26FreefallTuning.DiveMultiplier-1)*Clamp01(pitch); }
        public static float TerminalSpeed(float pitch)
        {
            return R26FreefallTuning.BellyTerminalSpeed*DescentScale(pitch);
        }
        // Analog forward stick wins; callers that only know the boolean dive request get full pitch.
        public static float DiveCommand(float forwardAxis,bool diveForward)
        {
            if(forwardAxis>0)return Clamp01((forwardAxis-R26FreefallTuning.DiveStickDeadZone)/(R26FreefallTuning.DiveStickFull-R26FreefallTuning.DiveStickDeadZone));
            return diveForward?1:0;
        }
        // Constant-rate pitch ramp toward the command; average is the exact time-average over the step.
        public static float StepPitch(float pitch,float command,float dt,out float average)
        {
            pitch=Clamp01(pitch);command=Clamp01(command);
            float rate=command>pitch?1/R26FreefallTuning.DiveTuckSeconds:1/R26FreefallTuning.DiveRecoverSeconds,travel=Math.Abs(command-pitch),reach=rate*dt;
            if(travel<=reach){float settle=travel/rate;average=dt>0?((pitch+command)*.5f*settle+command*(dt-settle))/dt:command;return command;}
            float next=pitch+(command>pitch?reach:-reach);average=(pitch+next)*.5f;return next;
        }
        // Exact solution of dv/dt=-g+k v^2 (descent) over dt at the step's average pitch.
        public static float Fall(float vy,float pitch,float dt)
        {
            float g=R26FreefallTuning.Gravity*R26FreefallTuning.Pull,up=R26FreefallTuning.AscentGravity*R26FreefallTuning.Pull,rise=vy-up*dt;
            if(vy>0&&rise>=0)return rise;
            double t=dt,s=-(double)vy,vt=TerminalSpeed(pitch);
            if(vy>0){t-=vy/(double)up;s=0;}
            double x=t*g/vt;
            if(s<vt){double u=s/vt;s=vt*Math.Tanh(.5*Math.Log((1+u)/(1-u))+x);}
            else if(s>vt){double u=vt/s;s=vt/Math.Tanh(.5*Math.Log((1+u)/(1-u))+x);}
            return (float)-s;
        }
    }
}


