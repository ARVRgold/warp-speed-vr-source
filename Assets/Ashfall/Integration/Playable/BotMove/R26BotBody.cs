using System;
using Ashfall.Core;
using Ashfall.Integration.Playable.Climbing;
using Ashfall.Integration.Playable.Traversal;
using Ashfall.Modules.Climbing;
using Ashfall.Modules.Flight;
using Ashfall.Modules.Player;

namespace Ashfall.Integration.Playable.BotMove
{
    // The movement rules a bot plays under: the same numbers the local player gets from the match.
    public sealed class R26BotTuning
    {
        // Match rule "walk" times min(1, personal walk setting); "flight"; "fling"; the item rules.
        public float WalkMultiplier = 2f, FlightMultiplier = 1f, FlingPower = 2.5f;
        public bool Jetpack = true;
        public float EyeHeight = 1.7088f;
        public float WalkSpeed { get { return PlayerTuning.WalkSpeed * R26BotMath.Clamp(WalkMultiplier, .25f, 5f); } }
        public float GlideSpeed { get { return WalkSpeed * (12f / 6.5f) * FlightMultiplier; } }
        // ClimbController: Limit(release velocity, 7 m/s) x min(5, fling) x 1.25.
        public float FlingGain { get { return Math.Max(0, Math.Min(5, FlingPower)) * 1.25f; } }
        public float MaxFlingSpeed { get { return 7f * FlingGain; } }
    }
    public enum R26BotMode { Ground, Air, Glide, Dive, Jet, Climb, Mantle }

    // A bot's virtual controller: what a player's headset, hands and thumbsticks would be saying.
    public struct R26BotControls
    {
        // Desired horizontal movement in the world (the left stick after heading); length 0..1.
        public float MoveX, MoveZ;
        // Where the head faces, radians. The body turns toward it at a human rate.
        public float Yaw;
        // Desired 3D flight/jet pitch in radians (+up, -down) so bots can actively look and fly upwards.
        public float Pitch;
        public bool Jump, Jet, GripLeft, GripRight;
        public int Sprint;            // 0 walk, 1 jog, 2 sprint (the two sprint tiers)
        public float Dive;            // 0..1, forward stick in freefall
        public float Crouch;          // metres the head is lowered (ducking to reach a low handhold)
        // Hand targets in the body's frame: origin at the feet, +Z along the facing, +X right.
        public R26Vec HandLeft, HandRight;
    }

    // One bot's body. It obeys the player's own movement rules: the walk and sprint speeds, the jump, the
    // freefall and glide of FlightMachine, the real jetpack (R25JetPack) and, for climbing and flinging,
    // the real ClimbController. A fling therefore needs a hand on a surface and a pull, like a person's.
    public sealed class R26BotBody : IClimbCollision
    {
        public const float HeadRadius = .14f, BodyRadius = .2f, Skin = .02f, StepHeight = .42f, ProbeRadius = .15f;
        public const float ShoulderDrop = .26f, ShoulderHalfWidth = .19f, ArmReach = .78f, TurnRate = 6.2832f, CrouchRate = 3f, HandRate = 14f;
        public const float FloorNormal = .42261826f;   // R23HeadCollision.FloorNormal: 65 degrees
        public static readonly R26Vec RestLeft = new R26Vec(-.24f, 1.02f, .22f), RestRight = new R26Vec(.24f, 1.02f, .22f);

        public readonly R26BotTuning Tuning;
        IR26BotWorld world;
        readonly Func<R26Vec,float> groundSpeedMultiplier;
        readonly R23ClimbState climb;
        readonly R25JetPack jet = new R25JetPack();
        long tick;

        public R26Vec Feet, Velocity, GroundNormal = R26Vec.Up;
        public float Yaw, Crouch, Stamina = 6, FallTime, DivePitch, AirTime, GroundTime;
        public int SprintTier;
        public bool Grounded, Ceiling, JumpHeld;
        public R26BotMode Mode = R26BotMode.Air;
        public R26Vec HandLeft = RestLeft, HandRight = RestRight;
        public bool GripLeft, GripRight;
        float armsHold, perchTime; bool bodySuspect = true, sweepCeiling;
        // A pad launch: no glide and no gravity for the first moments (FlightMachine clearance), then a normal rise.
        float launchClear; bool launchRising; int lastPad = -1; float padCooldown;
        public int PadLaunches; public bool JustPadded;
        public bool Launching { get { return launchClear > 0 || launchRising && Velocity.Y > 0; } }
        // Diagnostics and planner feedback.
        public int Flings, Jumps, Landings, Mantles;
        public R26Vec LastLaunch;
        public bool JustLaunched, JustLanded, JustMantled, Blocked;
        public float DistanceMoved;
        // F2 (SPEED): floor boost pads, sky rings and sky roads, with the player's tuning, and the momentum glider.
        public R26BotBoostMap Boosts; public IR26BotRoads Roads;
        public float GlideMaxSpeed = R26BotGlider.BaseMaxSpeed, JetCruise = 36f;   // the pilot sets both from its skill
        public bool OnRoad; public R26BotDeck Road;
        public int PadBoosts, RingBoosts, RoadSurges, BoostKind, BoostIndex; public bool JustBoosted; public float RoadSeconds;
        float padBoost, ringBoost, surgeBoost, padCool, ringCool; R26Vec groundCarry;
        static float Fade(float remaining) { return remaining <= 0 ? 0 : remaining >= .4f ? 1 : remaining / .4f; }
        // SpeedBoostSystem.Combine: the strongest of the live boosts, each fading out over its last 0.4 s.
        public float BoostSpeedMult
        {
            get
            {
                R26BotBoostMap m = Boosts; if (m == null) return 1;
                float a = 1 + (m.PadSpeedMult - 1) * Fade(padBoost), b = 1 + (m.RingSpeedMult - 1) * Fade(ringBoost), c = 1 + (m.SurgeSpeedMult - 1) * Fade(surgeBoost);
                return Math.Min(m.MaxSpeedMult, Math.Max(a, Math.Max(b, c)));
            }
        }
        float BoostThrust { get { R26BotBoostMap m = Boosts; return m == null ? 0 : Math.Max(m.PadThrust * Fade(padBoost), m.RingThrust * Fade(ringBoost)); } }
        float BoostMaxSpeed { get { R26BotBoostMap m = Boosts; return m == null ? 0 : Math.Max(m.PadMaxSpeed * Fade(padBoost), m.RingMaxSpeed * Fade(ringBoost)); } }
        float BoostDrag { get { R26BotBoostMap m = Boosts; return m == null ? 1 : Math.Min(1 + (m.PadDrag - 1) * Fade(padBoost), 1 + (m.RingDrag - 1) * Fade(ringBoost)); } }
        public bool Boosted { get { return padBoost > 0 || ringBoost > 0 || surgeBoost > 0; } }
        public int LastPadIndex { get { return lastPad; } }

        public R26BotBody(R26BotTuning tuning, IR26BotWorld world, Func<R26Vec,float> groundSpeedMultiplier = null)
        {
            if (tuning == null || world == null) throw new ArgumentNullException("bot body");
            this.groundSpeedMultiplier = groundSpeedMultiplier;
            Tuning = tuning; this.world = world; climb = new R23ClimbState(this);
        }
        public void SetWorld(IR26BotWorld value) { if (value == null) throw new ArgumentNullException("world"); world = value; }
        public float EyeHeight { get { return Tuning.EyeHeight - Crouch; } }
        public R26Vec Head { get { return Feet + new R26Vec(0, EyeHeight, 0); } }
        public R26Vec Shoulder(int hand) { return new R26Vec(hand == 0 ? -ShoulderHalfWidth : ShoulderHalfWidth, EyeHeight - ShoulderDrop, 0); }
        public R26Vec HandWorld(int hand) { return Feet + R26Vec.RotateYaw(hand == 0 ? HandLeft : HandRight, Yaw); }
        public R26Vec ToLocal(R26Vec worldPoint) { return R26Vec.RotateYaw(worldPoint - Feet, -Yaw); }
        public bool LeftAnchored { get { return climb.LeftAnchored; } }
        public bool RightAnchored { get { return climb.RightAnchored; } }
        public bool Anchored { get { return climb.LeftAnchored || climb.RightAnchored; } }
        public bool Mantling { get { return climb.Mantling; } }
        public R26Vec LeftAnchor { get { return R26Vec.From(climb.LeftAnchor); } }
        public R26Vec RightAnchor { get { return R26Vec.From(climb.RightAnchor); } }
        public float JetFuel { get { return jet.Fuel; } }
        public void RefillGhostFuel(float dt) { if (dt > 0) jet.Fuel = Math.Min(1f, jet.Fuel + dt * .45f); }
        public bool Jetting { get { return jet.Power > 0; } }
        public bool Gliding { get { return Mode == R26BotMode.Glide; } }
        public float HandSpread { get { return (HandLeft - HandRight).FlatLength; } }

        public void Teleport(R26Vec feet, float yaw)
        {
            Feet = feet; Yaw = yaw; Velocity = R26Vec.Zero; Grounded = false; Ceiling = false; Mode = R26BotMode.Air; FallTime = DivePitch = AirTime = GroundTime = 0; Crouch = 0;
            HandLeft = RestLeft; HandRight = RestRight; GripLeft = GripRight = false; armsHold = 0; bodySuspect = true; JumpHeld = false; SprintTier = 0;
            climb.Reset(); jet.Cancel(); jet.Fuel = 1; Stamina = 6; JustLaunched = JustLanded = JustMantled = Blocked = JustPadded = false; launchClear = 0; launchRising = false; lastPad = -1; padCooldown = 0;
            OnRoad = JustBoosted = false; padBoost = ringBoost = surgeBoost = padCool = ringCool = 0; groundCarry = R26Vec.Zero;
        }

        public void Step(float dt, ref R26BotControls c)
        {
            if (float.IsNaN(dt) || dt <= 0) return; if (dt > .1f) dt = .1f;
            JustLaunched = JustLanded = JustMantled = JustPadded = false; Blocked = false; padCooldown = Math.Max(0, padCooldown - dt);
            JustBoosted = false; padBoost = Math.Max(0, padBoost - dt); ringBoost = Math.Max(0, ringBoost - dt); surgeBoost = Math.Max(0, surgeBoost - dt); padCool = Math.Max(0, padCool - dt); ringCool = Math.Max(0, ringCool - dt);
            R26Vec before = Feet; bool wasGrounded = Grounded;
            Yaw = R26BotMath.WrapAngle(Yaw + R26BotMath.Clamp(R26BotMath.AngleDelta(Yaw, c.Yaw), -TurnRate * dt, TurnRate * dt));
            Crouch = R26BotMath.Approach(Crouch, R26BotMath.Clamp(c.Crouch, 0, .95f), CrouchRate * dt);
            HandLeft = Reach(0, R26Vec.Toward(HandLeft, c.HandLeft, HandRate * dt)); HandRight = Reach(1, R26Vec.Toward(HandRight, c.HandRight, HandRate * dt));
            GripLeft = c.GripLeft; GripRight = c.GripRight;

            if (GripLeft || GripRight || climb.LeftAnchored || climb.RightAnchored || climb.Mantling)
            {
                if (StepClimb(dt)) { Finish(before, dt, wasGrounded); return; }
            }
            // Jetpack first (it owns the motion while it burns), then the ground or the air.
            R26Vec move = new R26Vec(c.MoveX, 0, c.MoveZ); float amount = move.Length; if (amount > 1) { move = move / amount; amount = 1; }
            if (amount < .15f) { move = R26Vec.Zero; amount = 0; }
            R26Vec forward = R26Vec.FromYaw(Yaw); bool spread = HandSpread >= R26FreefallTuning.GlideSpread;
            armsHold = spread ? R26FreefallTuning.GlidePoseGrace : Math.Max(0, armsHold - dt);
            bool jetGlide = HandSpread > .95890625f;
            Float3 jetVelocity = jet.Step(dt, Tuning.Jetpack, Grounded, false, c.Jet, jetGlide, Velocity.F, (jetGlide ? forward : move).F, Tuning.GlideSpeed);
            R26Vec velocity;
            if (jet.Power > 0)
            {
                if (jet.GlideAfterburner)
                {
                    // F2: the player's afterburner (R23VRActivities: the glider with GlideThrust x power along the look
                    // pitch, momentum kept). A bot's jet pushes only up to its cruise speed (36 m/s at least) and never
                    // brakes faster flight; the old jet-glide held every bot at a flat 22-36 m/s. When and how long bots
                    // burn is unchanged.
                    float pitch = Velocity.Length > .5f ? (float)Math.Atan2(Velocity.Y, Velocity.FlatLength) : 0, speed = Velocity.Length;
                    float target = R26BotMath.Clamp(c.Pitch, -1.0f, 1.05f), cap = Math.Max(36f, JetCruise) + BoostMaxSpeed;
                    R26Vec heading = SteerGlide(forward, Velocity, dt);
                    float thrust = speed < cap ? R25JetPack.GlideThrust * jet.Power + BoostThrust : BoostThrust;
                    R26BotGlider.Fly(ref speed, ref pitch, target, dt, Math.Max(cap, speed), thrust, BoostDrag);
                    float along = speed * (float)Math.Cos(pitch);
                    velocity = new R26Vec(heading.X * along, speed * (float)Math.Sin(pitch), heading.Z * along);
                    Mode = R26BotMode.Jet;
                }
                else
                {
                    velocity = R26Vec.From(jetVelocity);
                    Mode = R26BotMode.Jet;
                }
                FallTime = DivePitch = 0; Grounded = false; SprintTier = 0; launchClear = 0; launchRising = false;
            }
            else if (Grounded)
            {
                velocity = GroundVelocity(dt, ref c, move, amount);
                // A boost pad's kick, carried while walking and decaying (the player's ground carry, 0.45 s).
                if (groundCarry.SqrLength > 1e-4f) { groundCarry = groundCarry * (float)Math.Exp(-dt / .45f); velocity = velocity + groundCarry; }
            }
            else velocity = AirVelocity(dt, ref c, move, amount, forward);
            if (!Grounded) groundCarry = R26Vec.Zero;
            // Move: sideways and upward first, then the floor (step up, land, or follow a kerb down while
            // walking). Fast ground movement is cut into short pieces so a slope is never stepped over.
            R26Vec wanted = velocity * dt, lateral = new R26Vec(wanted.X, Math.Max(0, wanted.Y), wanted.Z); float down = Math.Min(0, wanted.Y);
            int pieces = wasGrounded ? Math.Max(1, Math.Min(8, (int)Math.Ceiling(lateral.FlatLength / .2f))) : 1; float flatWanted = lateral.FlatLength, flatMoved = 0;
            bool ceiling = false; Grounded = false;
            for (int piece = 0; piece < pieces; piece++)
            {
                R26Vec step = MoveBody(lateral / pieces); Feet += step; flatMoved += step.FlatLength; ceiling |= Ceiling;
                if (JumpedThisStep || lateral.Y > .0001f) continue;
                bool walking = wasGrounded && (piece == 0 || Grounded);
                if (Probe(-down / pieces + (walking ? .35f : 0))) continue;
                Grounded = false; if (down < 0) Feet += MoveBody(new R26Vec(0, down / pieces, 0));
            }
            Ceiling = ceiling;
            // F2: a sky road is never a wall. Coming down onto its top, the bot stands on it (the player's foot probe).
            OnRoad = false;
            if (!Grounded && Roads != null && !JumpedThisStep && lateral.Y <= .0001f)
            {
                R26BotDeck deck;
                if (Roads.Deck(Feet, .06f, Math.Max(.3f, before.Y - Feet.Y + .12f), out deck) && before.Y >= deck.Point.Y - .15f - (Feet - before).FlatLength * .5f)
                { Feet.Y = deck.Point.Y; Grounded = true; GroundNormal = deck.Normal; OnRoad = true; Road = deck; }
            }
            // Held up in the air by something the floor probe cannot stand on (a rim, a beam, a steep edge) and
            // going nowhere: that is a perch. Count it as ground, so the bot can step, jump or fling off it.
            if (!Grounded && down < -.0005f && !JumpedThisStep && (Feet - before).SqrLength < (.02f * .02f)) { perchTime += dt; if (perchTime > .12f) { Grounded = true; GroundNormal = R26Vec.Up; } }
            else perchTime = 0;
            R26Vec accepted = (Feet - before) / dt;
            if (Grounded || Ceiling && accepted.Y > 0) accepted.Y = 0;
            Velocity = accepted;
            if (flatWanted > .002f && flatMoved < flatWanted * .3f) Blocked = true;
            if (Grounded || Ceiling) { launchClear = 0; launchRising = false; }
            TouchPads(before);
            TouchBoosts(before, dt);
            Finish(before, dt, wasGrounded);
        }
        // F2: SpeedBoostPads.Step for a bot: floor pads kick along their lane, sky rings through their plane, and
        // running along a road is a track surge. The same impulses, durations and bonuses as the player's.
        void TouchBoosts(R26Vec before, float dt)
        {
            if (OnRoad && Velocity.FlatLength > .5f && Math.Abs(R26Vec.Dot(Velocity.Flat, Road.Forward.Flat.Normalized)) >= .5f * Velocity.FlatLength)
            {
                if (surgeBoost <= 0) RoadSurges++;
                surgeBoost = Boosts != null ? Boosts.SurgeHold : 1.05f; RoadSeconds += dt;
            }
            R26BotBoostMap map = Boosts; if (map == null) return;
            if (padCool <= 0)
            {
                R26Vec middle = (before + Feet) * .5f;
                for (int i = 0; i < map.Pads.Length; i++)
                {
                    if (!map.OnPad(i, Feet) && !map.OnPad(i, middle)) continue;
                    padBoost = map.PadDuration; padCool = map.PadCooldown; Kick(map.Pads[i].Forward * map.PadImpulse);
                    PadBoosts++; JustBoosted = true; BoostKind = 1; BoostIndex = i; break;
                }
            }
            if (ringCool <= 0)
            {
                R26Vec chest0 = before + new R26Vec(0, 1, 0), chest1 = Feet + new R26Vec(0, 1, 0);
                for (int i = 0; i < map.Rings.Length; i++)
                {
                    if (!map.Passed(i, chest0, chest1)) continue;
                    R26Vec n = map.Rings[i].Normal, v = Velocity; float sign = R26Vec.Dot(v, n) >= 0 ? 1 : -1;
                    R26Vec dir = v.SqrLength > 1 ? (n * (sign * .6f) + v.Normalized * .4f).Normalized : n * sign;
                    ringBoost = map.RingDuration; ringCool = map.RingCooldown; Kick(dir * map.RingImpulse);
                    RingBoosts++; JustBoosted = true; BoostKind = 2; BoostIndex = i; break;
                }
            }
        }
        // SpeedModifierBus.RaiseVelocityImpulse: added to the motion; on the ground it is carried and decays.
        /// <summary>0.3.0: thrown by a WARP, a shock or a riff. Leaves the ground, lets go of walls.</summary>
        public void Shove(R26Vec impulse)
        {
            if (Mode == R26BotMode.Mantle) return;
            if (Mode == R26BotMode.Climb) Mode = R26BotMode.Air;
            Kick(impulse); if (impulse.Y > 1f) Grounded = false;
        }
        void Kick(R26Vec impulse) { Velocity = Velocity + impulse; if (Grounded) groundCarry = groundCarry + impulse.Flat; }
        bool JumpedThisStep;
        void Finish(R26Vec before, float dt, bool wasGrounded)
        {
            DistanceMoved += R26Vec.Distance(before, Feet);
            if (Grounded) { if (!wasGrounded) { JustLanded = true; Landings++; } GroundTime += dt; AirTime = 0; if (Mode != R26BotMode.Climb && Mode != R26BotMode.Mantle) Mode = R26BotMode.Ground; FallTime = DivePitch = 0; }
            else { AirTime += dt; GroundTime = 0; }
            JumpedThisStep = false;
        }
        R26Vec Reach(int hand, R26Vec target)
        {
            R26Vec shoulder = Shoulder(hand), offset = target - shoulder; float length = offset.Length;
            return length > ArmReach ? shoulder + offset * (ArmReach / length) : target;
        }
        // Locomotion.CalculateStep, grounded branch: the stick sets the velocity outright.
        R26Vec GroundVelocity(float dt, ref R26BotControls c, R26Vec move, float amount)
        {
            const float capacity = 6, recovery = 4;
            bool moving = amount > .3f; int want = moving ? Math.Max(0, Math.Min(2, c.Sprint)) : 0;
            if (want > 0 && SprintTier == 0 && Stamina < capacity * .25f) want = 0;
            SprintTier = want; bool sprint = SprintTier != 0;
            Stamina = sprint ? Math.Max(0, Stamina - dt) : Math.Min(capacity, Stamina + dt * capacity / recovery);
            if (Stamina == 0) { SprintTier = 0; sprint = false; }
            float gain = sprint ? (SprintTier == 2 ? 9.5f / 6.5f : 7.5f / 6.5f) : 1, speed = Tuning.WalkSpeed * PlayerTuning.GroundSpeedScale * gain * (groundSpeedMultiplier?.Invoke(Feet) ?? 1f);
            float vy = -16.2f * dt;
            speed *= BoostSpeedMult;   // F2: SpeedModifierBus.SpeedMultiplier on the ground (pads, rings, track surge)
            bool jump = c.Jump && !JumpHeld && !Ceiling; JumpHeld = c.Jump;
            if (jump) { vy = 6 * PlayerTuning.JumpGain; JumpedThisStep = true; Jumps++; }
            Mode = R26BotMode.Ground;
            return new R26Vec(move.X * speed, vy, move.Z * speed);
        }
        // FlightMachine.Calculate, XR branch, for an actor that is not on the ground.
        R26Vec AirVelocity(float dt, ref R26BotControls c, R26Vec move, float amount, R26Vec forward)
        {
            JumpHeld = c.Jump; SprintTier = 0;
            Stamina = Math.Min(6, Stamina + dt * 6 / 4);
            bool launched = launchRising && Velocity.Y > 0 || launchClear > 0, wants = armsHold > 0;
            launchClear = Math.Max(0, launchClear - dt);
            if (launched && wants && launchClear <= 0) { launchRising = false; launched = false; }
            if (launched) wants = false; else launchRising = false;
            if (wants)
            {
                // Bank: the hand that is higher turns the course away from it.
                float diff = HandLeft.Y - HandRight.Y, bank = Math.Sign(diff) * R26BotMath.Clamp((Math.Abs(diff) - .08f) / .32f, 0, 1);
                R26Vec heading = (forward + new R26Vec(forward.Z, 0, -forward.X) * (bank * .715f)).Normalized;
                heading = (heading + move * .35f).Normalized;
                if (Mode == R26BotMode.Glide) heading = SteerGlide(heading, Velocity, dt);
                // F2: the player's glider (FlightMachine.FlyAirplane): dive to gain speed, pull up to climb, stall
                // when slow. Replaces a glide that kept |v| and added a sink, so speed ran away (130-320 m/s).
                bool already = Mode == R26BotMode.Glide;
                Mode = R26BotMode.Glide; FallTime = DivePitch = 0;
                float speed = Velocity.Length, pitch = speed > .5f ? (float)Math.Atan2(Velocity.Y, Velocity.FlatLength) : R26BotGlider.TrimPitch;
                float target = R26BotMath.Clamp(c.Pitch, -1.15f, 1.0f);
                if (!already && speed < R26BotGlider.EntrySpeed && target <= 10 * R26BotMath.Deg)
                { float blend = speed / R26BotGlider.EntrySpeed; pitch = target + (pitch - target) * blend * blend; speed = R26BotGlider.EntrySpeed; }
                R26BotGlider.Fly(ref speed, ref pitch, target, dt, Math.Max(R26BotGlider.EntrySpeed, GlideMaxSpeed + BoostMaxSpeed), BoostThrust, BoostDrag);
                float along = speed * (float)Math.Cos(pitch);
                return new R26Vec(heading.X * along, speed * (float)Math.Sin(pitch), heading.Z * along);
            }
            if (launchClear > 0) { Mode = R26BotMode.Air; DivePitch = 0; return Velocity; }
            FallTime = !launched && Velocity.Y < -.5f ? Math.Min(R26FreefallTuning.DiveGateSeconds, FallTime + dt) : 0;
            float command = FallTime >= R26FreefallTuning.DiveGateSeconds ? R26Freefall.DiveCommand(R26BotMath.Clamp(c.Dive, 0, 1), false) : 0, average;
            DivePitch = R26Freefall.StepPitch(DivePitch, command, dt, out average);
            float y = R26Freefall.Fall(Velocity.Y, average, dt);
            float walk = Tuning.WalkSpeed * PlayerTuning.GroundSpeedScale;
            R26Vec horizontal = R26Vec.Toward(Velocity.Flat, new R26Vec(move.X * walk, 0, move.Z * walk), (amount <= 0 ? .8f : 6f) * dt);
            Mode = command > 0 ? R26BotMode.Dive : R26BotMode.Air;
            return new R26Vec(horizontal.X, y, horizontal.Z);
        }
        // PadContacts.TryLaunch / FlightMachine.Launch: a pad throws whoever touches it, with a 1.2 s cooldown.
        void TouchPads(R26Vec before)
        {
            if (padCooldown > 0 || climb.LeftAnchored || climb.RightAnchored || climb.Mantling) return;
            R26BotPad[] pads = world.Pads; if (pads == null) return; R26Vec middle = (before + Feet) * .5f;
            for (int i = 0; i < pads.Length; i++)
            {
                if (Math.Abs(pads[i].Centre.X - Feet.X) > pads[i].Radius + 2 || Math.Abs(pads[i].Centre.Z - Feet.Z) > pads[i].Radius + 2) continue;
                if (!pads[i].Contains(Feet) && !pads[i].Contains(middle)) continue;
                Velocity = pads[i].LaunchDir * pads[i].Speed; Grounded = false; Ceiling = false; OnRoad = false; launchClear = .3f; launchRising = pads[i].LaunchDir.Y > .05f; FallTime = DivePitch = 0; Mode = R26BotMode.Air;
                padCooldown = 1.2f; lastPad = i; PadLaunches++; JustPadded = true; return;
            }
        }
        // FlightMachine.SteerGlide: a glide's course turns at most 180 degrees a second.
        public static R26Vec SteerGlide(R26Vec heading, R26Vec velocity, float dt)
        {
            R26Vec prior = velocity.Flat.Normalized; if (prior.SqrLength < .01f) return heading;
            double angle = Math.Atan2(prior.Z * heading.X - prior.X * heading.Z, R26Vec.Dot(prior, heading)), limit = Math.PI * dt, step = Math.Max(-limit, Math.Min(limit, angle));
            float cos = (float)Math.Cos(step), sin = (float)Math.Sin(step);
            return new R26Vec(prior.X * cos + prior.Z * sin, 0, prior.Z * cos - prior.X * sin);
        }

        // ---- climbing and flinging: the player's ClimbController, fed by this body's head and hands ----
        bool StepClimb(float dt)
        {
            tick++;
            var frame = new InputFrame { Tick = tick, Sequence = tick, Tracked = true, GripLeft = GripLeft, GripRight = GripRight, HeadPosition = Head.F, LeftHandPosition = HandWorld(0).F, RightHandPosition = HandWorld(1).F };
            var options = ClimbOptions.Default; options.FlingPower = Tuning.FlingPower; options.StandingEyeHeight = R26BotMath.Clamp(EyeHeight, .55f, 2.2f); options.FloorNormalY = FloorNormal;
            options.LeftContact = frame.LeftHandPosition; options.RightContact = frame.RightHandPosition;
            sweepCeiling = false; bool wasMantling = climb.Mantling;
            ClimbStep step = climb.Evaluate(frame, Feet.F, dt, options);
            R26Vec displacement = step.OwnsMotion ? R26Vec.From(step.RootDisplacement) : R26Vec.Zero;
            bool grounded; R26Vec velocity = R26Vec.From(climb.AcceptMotion(displacement.F, dt, false, sweepCeiling, out grounded));
            if (!step.OwnsMotion) return false;
            Feet += displacement; Velocity = velocity; Grounded = false; Ceiling = sweepCeiling; bodySuspect = true; armsHold = 0; FallTime = DivePitch = 0;
            Mode = step.Mantling ? R26BotMode.Mantle : step.Climbing ? R26BotMode.Climb : R26BotMode.Air;
            if (step.Mantling && !wasMantling) { JustMantled = true; Mantles++; }
            if (step.Released && step.Launch) { JustLaunched = true; Flings++; LastLaunch = velocity; }
            jet.Step(dt, Tuning.Jetpack, false, step.Climbing || step.Mantling, false, false, Velocity.F, new Float3(), Tuning.GlideSpeed);
            return true;
        }
        public bool TryGrab(Float3 point, float radius, out SurfaceHit hit)
        {
            hit = new SurfaceHit(); if (!world.Touching(R26Vec.From(point), radius)) return false;
            hit = new SurfaceHit { Point = point, Normal = new Float3(0, 1, 0), AuthoredClimbable = true }; return true;
        }
        public bool Raycast(Float3 from, Float3 to, QueryKind kind, out SurfaceHit hit)
        {
            hit = new SurfaceHit(); R26BotHit found; if (!world.Ray(R26Vec.From(from), R26Vec.From(to), out found)) return false;
            hit = new SurfaceHit { Point = found.Point.F, Normal = found.Normal.F, AuthoredClimbable = true }; return true;
        }
        public bool HeadMotionClear(Float3 head, Float3 motion)
        {
            R26Vec from = R26Vec.From(head), delta = R26Vec.From(motion); R26BotHit hit;
            if (world.Touching(from, HeadRadius - Skin)) return false;
            return delta.SqrLength < 1e-10f || !world.Sphere(from, from + delta, HeadRadius - Skin * .5f, out hit);
        }
        public MotionResult SweepHead(Float3 head, Float3 motion, float seconds, bool slide)
        {
            bool ceiling; R26Vec total = SweepSphere(R26Vec.From(head), R26Vec.From(motion), HeadRadius, slide ? 4 : 1, out ceiling); sweepCeiling |= ceiling;
            return new MotionResult(total.F, (total / Math.Max(.001f, seconds)).F);
        }
        R26Vec SweepSphere(R26Vec from, R26Vec delta, float radius, int passes, out bool ceiling)
        {
            ceiling = false; R26Vec total = R26Vec.Zero, remaining = delta;
            for (int pass = 0; pass < passes; pass++)
            {
                float length = remaining.Length; if (length < 1e-6f) break;
                R26BotHit hit; if (!world.Sphere(from + total, from + total + remaining, radius - Skin, out hit)) { total += remaining; break; }
                float safe = Math.Max(0, hit.Distance - Skin); total += remaining * (safe / length); remaining = remaining * (1 - safe / length);
                if (hit.Normal.Y < -.3f && remaining.Y > 0) ceiling = true;
                if (R26Vec.Dot(remaining, hit.Normal) >= 0) break;
                remaining = R26Vec.Slide(remaining, hit.Normal);
            }
            return total;
        }

        // ---- walking, falling and gliding collision: a standing capsule above step height, plus a floor probe ----
        R26Vec CapsuleLow { get { return Feet + new R26Vec(0, StepHeight + BodyRadius, 0); } }
        R26Vec CapsuleHigh { get { return Feet + new R26Vec(0, Math.Max(StepHeight + BodyRadius + .05f, EyeHeight + .12f - BodyRadius), 0); } }
        R26Vec MoveBody(R26Vec delta)
        {
            Ceiling = false;
            if (bodySuspect)
            {
                // After a climb only the head was swept, so the torso may be inside something. Until it
                // is clear again, move on the head alone, as the player's own body does.
                R26Vec low = CapsuleLow, high = CapsuleHigh, middle = (low + high) * .5f; float r = BodyRadius - Skin;
                if (world.Touching(low, r) || world.Touching(middle, r) || world.Touching(high, r)) { bool headCeiling; R26Vec only = SweepSphere(Head, delta, HeadRadius, 3, out headCeiling); Ceiling = headCeiling; return only; }
                bodySuspect = false;
            }
            R26Vec total = R26Vec.Zero, remaining = delta;
            for (int pass = 0; pass < 3; pass++)
            {
                float length = remaining.Length; if (length < 1e-6f) break;
                R26BotHit hit; if (!SweepCapsule(total, remaining, out hit)) { total += remaining; break; }
                float safe = Math.Max(0, hit.Distance - Skin); total += remaining * (safe / length); remaining = remaining * (1 - safe / length);
                if (hit.Normal.Y < -.3f && remaining.Y > 0) Ceiling = true;
                if (R26Vec.Dot(remaining, hit.Normal) >= 0) break;
                remaining = R26Vec.Slide(remaining, hit.Normal);
            }
            return total;
        }
        bool SweepCapsule(R26Vec offset, R26Vec delta, out R26BotHit best)
        { return world.Capsule(CapsuleLow + offset, CapsuleHigh + offset, BodyRadius - Skin, delta, out best); }
        // Looks for standable floor from step height above the feet to `reach` below them, and stands on it.
        bool Probe(float reach)
        {
            R26Vec from = Feet + new R26Vec(0, StepHeight + ProbeRadius, 0), to = Feet + new R26Vec(0, ProbeRadius - reach - .01f, 0); R26BotHit hit;
            if (!world.Sphere(from, to, ProbeRadius, out hit) || hit.Normal.Y < FloorNormal) return false;   // nothing, or too steep to stand on
            Feet.Y = from.Y - hit.Distance - ProbeRadius; Grounded = true; GroundNormal = hit.Normal; return true;
        }
        // The surface under the feet, however far below (for planning and recovery).
        public bool GroundBelow(float depth, out R26BotHit hit) { return world.Ray(Feet + new R26Vec(0, .5f, 0), Feet - new R26Vec(0, depth, 0), out hit); }
    }
}
